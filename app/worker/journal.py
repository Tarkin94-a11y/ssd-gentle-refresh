import json
import time
from typing import Any, Dict, Optional
from app.core.windows import _tr


class WorkerJournal:
    def write_jsonl_record(self, record: Dict[str, Any]) -> None:
        record.setdefault("disk",self.cfg.get("disk20"))
        line = json.dumps(record, ensure_ascii=False) + "\n"
        try:
            if self.log_file is None:
                self.log_file = open(self.api._log_path, "a", encoding="utf-8")
            self.log_file.write(line)
            self.log_unflushed += 1
            now_l = time.perf_counter()
            if self.log_unflushed >= 32 or (now_l - self.last_log_flush) >= 1.0:
                self.log_file.flush()
                self.log_unflushed = 0
                self.last_log_flush = now_l
        except OSError as e_log:
            if not self.log_write_warned:
                self.log_write_warned = True
                self.emit(
                    _tr(
                        self.lang,
                        f"[VAROVÁNÍ LOG] Nelze zapisovat historii do {self.api._log_path} ({e_log}). "
                        f"Průběh běhu se nebude ukládat pro navázání.\n",
                        f"[LOG WARNING] Cannot write history to {self.api._log_path} ({e_log}). "
                        f"Progress will not be saved for resuming.\n",
                    ),
                    "warn",
                )
            if record.get('sha_status') in ('final_identity_check','final_identity_unverified'):
                raise

    def write_csv_row(self,
        idx_num: int,
        cum_gib_v: float,
        size_mib_v: float,
        avg_v: Optional[float],
        p5_v: Optional[float],
        after_v: Optional[float],
        status_v: str,
        engine_v: str,
        path_v: str,
    ) -> None:
        if self.csv_writer is None or self.csv_file is None:
            return
        with self.api._csv_lock:
            self.csv_writer.writerow([
                idx_num,
                f"{cum_gib_v:.4f}",
                f"{size_mib_v:.2f}",
                f"{avg_v:.1f}" if avg_v is not None else "",
                f"{p5_v:.1f}" if p5_v is not None else "",
                f"{after_v:.1f}" if after_v is not None else "",
                status_v,
                engine_v,
                path_v,
            ])
            self.api._csv_row_count += 1
            self.csv_unflushed += 1
            now_t = time.perf_counter()
            if self.csv_unflushed >= 32 or (now_t - self.last_csv_flush) >= 1.0:
                try:
                    self.csv_file.flush()
                except OSError:
                    pass
                self.csv_unflushed = 0
                self.last_csv_flush = now_t
