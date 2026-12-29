import heapq
import time
from typing import Any, Dict, Optional
from app.core.paths import check_pause_and_stop


class WorkerProgress:
    def emit(self, msg: str, level: str = "info") -> None:
        self.api._emit_log(msg, level)

    def set_status(self, status: str, cur_file: str, st: Dict[str, Any]) -> None:
        with self.api._lock:
            self.api._status = status
            self.api._current_file = cur_file
            self.api._stats = dict(st)

    def update_progress(self,
        in_flight_bytes: int = 0,
        cur_file_pct: Optional[float] = None,
        cur_phase: str = "",
        force_pct: Optional[float] = None,
    ) -> None:
        now_p = time.perf_counter()
        done_eff = int(self.stats.get('scanned_bytes',0)) if self.file_pass else max(0, self.prog_done_bytes + in_flight_bytes)
        with self.api._lock:
            if "current_c" in self.stats:self.api._stats["current_c"]=self.stats["current_c"]
            paused_extra = (now_p - self.api._pause_started_at) if self.api._pause_started_at is not None else 0.0
            elapsed_s = max(0.0, (now_p - self.job_start_t) - self.api._paused_accum_s - paused_extra)
            speed_mb: Optional[float] = None
            eta_s: Optional[float] = None
            pct_val: Optional[float] = force_pct
            if elapsed_s >= 1.0 and done_eff > 0:
                bps = done_eff / elapsed_s
                speed_mb = bps / 1_000_000.0
                if self.prog_mode in ("exact", "approx") and self.prog_total_bytes > 0 and elapsed_s >= 1.5 and done_eff >= 8 * 1024 * 1024:
                    eta_s = max(0.0, (self.prog_total_bytes - done_eff) / max(bps, 1.0))
            if pct_val is None and self.prog_mode in ("exact", "approx") and self.prog_total_bytes > 0:
                raw_pct = (done_eff / self.prog_total_bytes) * 100.0
                cap = 100.0 if self.prog_mode == "exact" else 99.5
                pct_val = max(0.0, min(cap, raw_pct))
            self.api._progress = {
                "mode": self.prog_mode,
                "used_bytes": self.used_snapshot,
                "pct": round(pct_val, 2) if pct_val is not None else None,
                "done_bytes": int(done_eff),
                "total_bytes": int(self.prog_total_bytes),
                "files_done": int(self.prog_files_done),
                "files_total": int(self.prog_files_total),
                "cur_file_pct": round(cur_file_pct, 1) if cur_file_pct is not None else None,
                "cur_phase": cur_phase,
                "eta_s": round(eta_s, 1) if eta_s is not None else None,
                "speed_mb_s": round(speed_mb, 1) if speed_mb is not None else None,
                "tbw_used_bytes": int(self.stats["refreshed_bytes"]),
                "tbw_limit_bytes": int(self.max_write_bytes) if self.apply_mode else 0,
                "apply_mode": self.apply_mode,
                "avg_only": self.avg_only,
            }

    def make_file_cb(self, cur_size: int, read_path=None):
        def _cb(frac: float, phase: str) -> None:
            if read_path:self.check_thermal_guard(read_path)
            f_clamped = max(0.0, min(1.0, float(frac)))
            self.update_progress(
                in_flight_bytes=int(f_clamped * cur_size),
                cur_file_pct=f_clamped * 100.0,
                cur_phase=phase,
            )
        return _cb

    def record_slowest(self, rec: Dict[str, Any]) -> None:
        self.slowest_seq += 1
        item = (-rec["p5"], -rec["avg"], self.slowest_seq, rec)
        if len(self.slowest_heap) < 15:
            heapq.heappush(self.slowest_heap, item)
        elif item > self.slowest_heap[0]:
            heapq.heapreplace(self.slowest_heap, item)

    def alloc_pt_id(self) -> int:
        pid = self.next_pt_id
        self.next_pt_id += 1
        return pid

    def win_step(self, label):
        check_pause_and_stop(self.api._stop_event,self.api._pause_event)
        title='Windows · '+label
        self.set_status(title,'',self.stats)
        self.emit(title+'\n','info')
