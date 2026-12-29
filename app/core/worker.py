import csv
import datetime
import heapq
import json
import math
import os
import shutil
import sqlite3
import threading
import time
from contextlib import closing
from typing import Any, Dict, List, Optional, Set, Tuple
from app.analytics.budget import GAME_VETO
from app.analytics.outcomes import region_details
from app.backup.windows import telemetry_message, windows113, x_smart
from app.core.games import game_settings
from app.core.launcher import watch_games12
from app.core.locking import x_guard, x_locked
from app.core.paths import (
    _path_key, check_pause_and_stop, check_write_location, display_path,
    get_onedrive_env_paths, is_cloud_entry, is_onedrive_dir, is_path_under_onedrive,
    load_done_log,
)
from app.core.safety import (
    _db_object1322, queue_volume, smart_warning, warn_read113, write_gate113, x_clusters,
    x_db, x_disk_id, x_excluded, x_fingerprint, x_health, x_json, x_phase, x_unsafe,
)
from app.core.scanner import (
    _inside_refresh_backup, confirm_slow_zone, iter_eligible_files, scan_file_blocks,
    scan_skip, scan_summary,
)
from app.core.selection import x_verified_ranges
from app.core.session import XRun
from app.core.telemetry import query_drive_telemetry
from app.core.windows import (
    AlignedBuffer, COOLDOWN_BYTES, COOLDOWN_SECONDS, DRIVE_FIXED, ERROR_ACCESS_DENIED,
    ERROR_FILENAME_EXCED_RANGE, ERROR_INVALID_NAME, ERROR_LOCK_VIOLATION,
    ERROR_SHARING_VIOLATION, FILE_ATTRIBUTE_REPARSE_POINT, ImmovableFileError,
    InsufficientSpaceError, METHOD_LABELS_I18N, MoveSafetyStop, ReplaceConflictError,
    SKIP_FILE_NAMES, SourceModifiedError, StopRequested, THERMAL_CHECK_INTERVAL_S,
    THERMAL_DEFAULT_MAX_C, THERMAL_HYSTERESIS_C, THERMAL_POLL_SLEEP_S,
    UNSUPPORTED_ATTR_MASK, VERSION, _tr, get_local_drive_letter, resolve_volume_info,
    set_prevent_sleep,
)
from app.diagnostics.latency import age_allowed
from app.methods.v1_replace import refresh_single_file_replace
from app.methods.v2_hybrid import hybrid_report, route_move12
from app.methods.v3_move import (
    VolumeMoveContext, check_move_handle, format_trigger_tag, move_file_via_ntfs,
)
from app.methods.v4_system import (
    V4Fast, active_hold, v4_age, v4_alarm, v4_data, v4_excluded, v4_hold, v4_maintenance,
    v4_peak,
)

def _trim_volume1322(current,expected,drive):
    return bool(expected.get('vol_guid') and expected.get('phys_nums') and current.get('is_ready')
                and current.get('final_path') and not current.get('is_subst')
                and current.get('drive_type')==DRIVE_FIXED and current.get('fs_type')=='NTFS'
                and (current.get('real_root') or '').upper()==drive.upper()+'\\'
                and all(current.get(k)==expected.get(k) for k in ('vol_guid','vol_serial','phys_nums','real_root','drive_type','fs_type')))

def _guard_worker1322(fn):
    from functools import wraps
    @wraps(fn)
    def protected(self,*args,**kwargs):
        try:
            return fn(self,*args,**kwargs)
        except BaseException as exc:
            with self._lock:
                owner=self._worker_thread in (None,threading.current_thread())
            if owner:
                try:self._release_active_disk_mutex()
                finally:
                    with self._lock:
                        self._worker_thread=None
                        self._running=False
                        self._job_kind=self._current_file=''
                        self._status='Error / Chyba: '+str(exc)
                        self._progress['finished']=False
                        self._pause_event.clear()
            raise
        finally:
            set_prevent_sleep(False)
    return protected

class WorkerAPI:
    @_guard_worker1322
    def _worker_run(self, cfg: Dict[str, Any]) -> None:
        set_prevent_sleep(True)
        lang = self._lang
        target_path = cfg["target"]
        apply_mode = cfg["apply"]
        use_dry_queue = bool(apply_mode and cfg.get("use_dry_queue", False))
        dry_all_snapshot: List[Dict[str, Any]] = list(cfg.get("dry_all_candidates") or []) if use_dry_queue else []
        dry_run_order: List[int] = list(cfg.get("dry_run_order") or []) if use_dry_queue else []
        dry_snapshot: List[Dict[str, Any]] = [dry_all_snapshot[i] for i in dry_run_order] if use_dry_queue else []
        dry_meta_in: Optional[Dict[str, Any]] = dict(cfg["dry_meta"]) if (use_dry_queue and cfg.get("dry_meta")) else None
        auto_trim = bool(cfg.get("auto_trim", False))
        thermal_guard = bool(cfg.get("thermal_guard", True))
        thermal_max_c = int(cfg.get("thermal_max_c", THERMAL_DEFAULT_MAX_C))
        thermal_resume_c = max(30, thermal_max_c - THERMAL_HYSTERESIS_C)
        last_thermal_check_t = 0.0
        real_r_cfg = str(cfg.get("real_root") or "")
        effective_vol_root = real_r_cfg or str(cfg.get("final_target") or target_path)
        _drv_cand = get_local_drive_letter(effective_vol_root)
        if _drv_cand and real_r_cfg and os.path.normpath(real_r_cfg).rstrip("\\").upper() != _drv_cand.upper():
            # Volume mounted into a subfolder (e.g. C:\mnt\ssd\): NEVER bind Move/thermal/Auto-TRIM to host C:!
            target_drive_letter = None
        else:
            target_drive_letter = _drv_cand
        method = cfg["method"]
        threshold = cfg["threshold"]
        p5_threshold = threshold * 0.6
        min_size_bytes = int(cfg["min_size_mb"] * 1024 * 1024)
        max_write_bytes = int(cfg["max_write_gb"] * (1024 ** 3))
        block_size = cfg["block_mb"] * 1024 * 1024
        include_system = cfg["include_system"]
        full_refresh = False if use_dry_queue else cfg["full_refresh"]
        avg_only = bool(cfg.get("avg_only", False))
        verify_move_sha = cfg["verify_move_sha"]
        no_jitter = cfg["no_jitter"]
        skip_onedrive = cfg["skip_onedrive"]
        ignore_log = cfg["ignore_log"]

        allow_hardlinks = method in ("hybrid", "move")
        use_backup_semantics = bool(self._privs.get("SeBackupPrivilege"))
        log_thresh = float(dry_meta_in.get("threshold", threshold)) if dry_meta_in else threshold
        trig_thresh = log_thresh if use_dry_queue else threshold
        trig_p5_thresh = trig_thresh * 0.6

        done_set: Set[Tuple[str, int, int]] = set()
        hybrid = method == "hybrid" and apply_mode
        move_mode = apply_mode and method in ("move","hybrid")
        strict_move = bool(cfg.get("x20",{}).get("safe") or cfg.get("x20",{}).get("selective"))
        v3 = method=="move" and not strict_move
        partial = {}
        pending = {}
        outside=set()
        if apply_mode:
            done_set = load_done_log(self._log_path, log_thresh, full_refresh or cfg.get("full4"),
                                     pending, move_mode and verify_move_sha, partial if move_mode else None, disk=cfg.get("disk20"),target=target_path,outside=outside if use_dry_queue else None)
            if ignore_log:done_set.clear()
        safety_reason = ""
        retry_items = []
        retrying = False
        def second_pass(items):
            nonlocal retrying
            yield from items
            if retry_items:
                retrying = True
                emit(_tr(lang,"[NTFS] Druhý průchod","[NTFS] Second pass")+f" · {len(retry_items)}\n","info")
                yield from retry_items

        def defer_locked(exc,reading=False):
            code = getattr(exc,"winerror",None)
            if strict_move and reading and code in (5,32,33) and (code==5 or retrying or not cfg.get('retry_locked',True)):
                stats['errors']+=1
                emit(_tr(lang,'[NEÚPLNÝ SCAN] ','[INCOMPLETE SCAN] ')+str(exc)+' · '+clean_path+'\n','err')
            if move_mode and code == 5:
                emit(_tr(lang,"[NTFS] Přístup odepřen. Zkontroluj oprávnění.","[NTFS] Access denied. Check permissions.")+f" · {clean_path}\n","warn")
            if (move_mode or strict_move) and (code == 5 or ((retrying or not cfg.get("retry_locked", True)) and code in (32,33))):
                if reading and code in (32,33):
                    stats["locked_read_skipped"] += 1
                    return True
                stats["still_locked"] += 1
                stats["locked_bytes"] += int(item["size"] if use_dry_queue else item[1])
                if code in (32,33):
                    emit(_tr(lang,"[NTFS] Čeká na uvolnění","[NTFS] Waiting for unlock")+f" · {clean_path}\n","warn")
                    return True
            if not (move_mode or strict_move) or retrying or not cfg.get("retry_locked", True):
                return False
            if code not in (32,33):
                return False
            retry_items.append((item_idx,item))
            stats["retry_queued"] += 1
            emit(_tr(lang,"[NTFS] Zkusím znovu","[NTFS] Will retry")+f" · {clean_path}\n","warn")
            return True

        def check_media(exc,path):
            if (move_mode or strict_move) and getattr(exc,"winerror",None) in (21,23,27,29,30,31,1117,1167,1392,1393):
                v4_alarm(session,{},str(exc))
                raise MoveSafetyStop(f"{path} · {exc}") from exc


        job_start_t = time.perf_counter()
        if use_dry_queue:
            prog_mode = "exact"
            prog_total_bytes = sum(int(c.get("size", 0)) for c in dry_snapshot)
            prog_files_total = len(dry_snapshot)
        else:
            drive_l = get_local_drive_letter(target_path)
            is_drive_root = bool(drive_l) and os.path.normpath(target_path).rstrip("\\").upper() == drive_l.upper()
            prog_total_bytes = 0
            prog_files_total = 0
            prog_mode = "indeterminate"
            if is_drive_root:
                try:
                    used_b = shutil.disk_usage(target_path).used
                    if used_b > 0:
                        prog_mode = "approx"
                        prog_total_bytes = int(used_b)
                except OSError:
                    pass

        file_pass = not use_dry_queue
        used_snapshot = prog_total_bytes if prog_mode=='approx' else 0
        if file_pass:
            prog_mode='inventory' if full_refresh else 'file_scan'
            prog_total_bytes=0
        prog_done_bytes = 0
        prog_files_done = 0

        def emit(msg: str, level: str = "info") -> None:
            self._emit_log(msg, level)

        def set_status(status: str, cur_file: str, st: Dict[str, Any]) -> None:
            with self._lock:
                self._status = status
                self._current_file = cur_file
                self._stats = dict(st)

        def update_progress(
            in_flight_bytes: int = 0,
            cur_file_pct: Optional[float] = None,
            cur_phase: str = "",
            force_pct: Optional[float] = None,
        ) -> None:
            now_p = time.perf_counter()
            done_eff = int(stats.get('scanned_bytes',0)) if file_pass else max(0, prog_done_bytes + in_flight_bytes)
            with self._lock:
                if "current_c" in stats:self._stats["current_c"]=stats["current_c"]
                paused_extra = (now_p - self._pause_started_at) if self._pause_started_at is not None else 0.0
                elapsed_s = max(0.0, (now_p - job_start_t) - self._paused_accum_s - paused_extra)
                speed_mb: Optional[float] = None
                eta_s: Optional[float] = None
                pct_val: Optional[float] = force_pct
                if elapsed_s >= 1.0 and done_eff > 0:
                    bps = done_eff / elapsed_s
                    speed_mb = bps / 1_000_000.0
                    if prog_mode in ("exact", "approx") and prog_total_bytes > 0 and elapsed_s >= 1.5 and done_eff >= 8 * 1024 * 1024:
                        eta_s = max(0.0, (prog_total_bytes - done_eff) / max(bps, 1.0))
                if pct_val is None and prog_mode in ("exact", "approx") and prog_total_bytes > 0:
                    raw_pct = (done_eff / prog_total_bytes) * 100.0
                    cap = 100.0 if prog_mode == "exact" else 99.5
                    pct_val = max(0.0, min(cap, raw_pct))
                self._progress = {
                    "mode": prog_mode,
                    "used_bytes": used_snapshot,
                    "pct": round(pct_val, 2) if pct_val is not None else None,
                    "done_bytes": int(done_eff),
                    "total_bytes": int(prog_total_bytes),
                    "files_done": int(prog_files_done),
                    "files_total": int(prog_files_total),
                    "cur_file_pct": round(cur_file_pct, 1) if cur_file_pct is not None else None,
                    "cur_phase": cur_phase,
                    "eta_s": round(eta_s, 1) if eta_s is not None else None,
                    "speed_mb_s": round(speed_mb, 1) if speed_mb is not None else None,
                    "tbw_used_bytes": int(stats["refreshed_bytes"]),
                    "tbw_limit_bytes": int(max_write_bytes) if apply_mode else 0,
                    "apply_mode": apply_mode,
                    "avg_only": avg_only,
                }

        def make_file_cb(cur_size: int, read_path=None):
            def _cb(frac: float, phase: str) -> None:
                if read_path:check_thermal_guard(read_path)
                f_clamped = max(0.0, min(1.0, float(frac)))
                update_progress(
                    in_flight_bytes=int(f_clamped * cur_size),
                    cur_file_pct=f_clamped * 100.0,
                    cur_phase=phase,
                )
            return _cb

        next_maintenance_check=0
        def check_thermal_guard(cur_file: str, force_now: bool = False, sample=None) -> None:
            nonlocal last_thermal_check_t
            if not target_drive_letter or (not apply_mode and not thermal_guard):
                return
            nonlocal next_maintenance_check
            now_th = time.perf_counter()
            if apply_mode and (cfg.get('full4') or (session and session.opt['safe'] and not cfg.get('data_only4'))) and now_th>=next_maintenance_check:
                if v4_maintenance():
                    raise MoveSafetyStop(_tr(lang,'Nelze vyloučit údržbu Windows.','Possible Windows maintenance.'))
                next_maintenance_check=now_th+10
            if not force_now and last_thermal_check_t and (now_th - last_thermal_check_t) < THERMAL_CHECK_INTERVAL_S:
                return
            last_thermal_check_t = now_th
            tel = sample if sample is not None else query_drive_telemetry(target_drive_letter + "\\")
            temp_c = tel.get("temp_c")
            stats["current_c"]=temp_c
            if temp_c:stats["peak_c"]=max(stats.get("peak_c") or 0,temp_c)
            v4_peak(session,tel)
            if session and (session.strict or (apply_mode and session.opt.get('smart_guard'))) and x_unsafe(tel):
                v4_alarm(session,tel,'SMART / temperature')
                raise MoveSafetyStop(telemetry_message(tel,lang))
            if apply_mode:write_gate113(tel,cfg.get('wearConfirmed'),lang)
            if not thermal_guard:return
            if temp_c is None or temp_c < thermal_max_c:
                return
            cool_start = time.perf_counter()
            emit(
                _tr(
                    lang,
                    f"[TEPELNÁ POJISTKA] Disk {target_drive_letter}\\ dosáhl {temp_c} °C "
                    f"(limit {thermal_max_c} °C) — čekám na vychladnutí na ≤ {thermal_resume_c} °C...\n",
                    f"[THERMAL GUARD] Drive {target_drive_letter}\\ reached {temp_c} °C "
                    f"(limit {thermal_max_c} °C) — waiting to cool to ≤ {thermal_resume_c} °C...\n",
                ),
                "warn",
            )
            with self._lock:
                cool_prev_paused = self._paused_accum_s
                self._progress["cur_file_pct"] = None
                self._progress["cur_phase"] = _tr(lang, "Chlazení", "Cooling")
            set_status(_tr(lang, f"Chlazení SSD ({temp_c} °C → ≤ {thermal_resume_c} °C)...", f"Cooling SSD ({temp_c} °C → ≤ {thermal_resume_c} °C)..."), cur_file, stats)
            cool_deadline = time.perf_counter() + 900.0
            none_streak = 0
            try:
                while True:
                    for _ in range(int(THERMAL_POLL_SLEEP_S * 5)):
                        check_pause_and_stop(self._stop_event, self._pause_event)
                        time.sleep(0.2)
                    tel2 = query_drive_telemetry(target_drive_letter + "\\")
                    v4_peak(session,tel2)
                    t2 = tel2.get("temp_c")
                    stats["current_c"]=t2
                    if session and (session.strict or (apply_mode and session.opt.get("smart_guard"))) and x_unsafe(tel2):
                        v4_alarm(session,tel2,'SMART / temperature')
                        raise MoveSafetyStop(telemetry_message(tel2,lang))
                    if apply_mode:write_gate113(tel2,cfg.get('wearConfirmed'),lang)
                    if t2 is None:
                        none_streak += 1
                        if none_streak < 3:
                            continue
                        raise MoveSafetyStop(_tr(lang,"Při chlazení zmizel údaj o teplotě.","Temperature unavailable during cooling."))
                    none_streak = 0
                    if t2 <= thermal_resume_c:
                        emit(
                            _tr(
                                lang,
                                f"[TEPELNÁ POJISTKA] SSD vychladlo na {t2} °C — pokračuji.\n",
                                f"[THERMAL GUARD] SSD cooled to {t2} °C — resuming.\n",
                            ),
                            "ok",
                        )
                        last_thermal_check_t = time.perf_counter()
                        return
                    if time.perf_counter() >= cool_deadline:
                        raise MoveSafetyStop(_tr(lang,"SSD nevychladlo do 15 minut.","SSD did not cool within 15 minutes."))
                    set_status(_tr(lang, f"Chlazení SSD ({t2} °C → ≤ {thermal_resume_c} °C)...", f"Cooling SSD ({t2} °C → ≤ {thermal_resume_c} °C)..."), cur_file, stats)
            finally:
                with self._lock:
                    user_paused_during = max(0.0, self._paused_accum_s - cool_prev_paused)
                    self._paused_accum_s += max(0.0, (time.perf_counter() - cool_start) - user_paused_during)

        if use_dry_queue:
            q_bytes = sum(int(c.get("size", 0)) for c in dry_snapshot)
            mode_str = _tr(lang, "APPLY Z FRONTY DRY-RUN (BEZ OPAKOVANÉHO SKENU)", "APPLY FROM DRY-RUN QUEUE (NO RE-SCAN)")
            sel_str = _tr(
                lang,
                f"FRONTA Z DRY-RUN ({len(dry_snapshot)} souborů, {q_bytes / (1024**3):.2f} GiB)",
                f"DRY-RUN QUEUE ({len(dry_snapshot)} files, {q_bytes / (1024**3):.2f} GiB)",
            )
            if avg_only:
                sel_str += _tr(lang, f" | JEN AVG (< {trig_thresh:.0f} MB/s)", f" | AVG ONLY (< {trig_thresh:.0f} MB/s)")
        else:
            mode_str = _tr(lang, "APPLY (REÁLNÁ OBNOVA)", "APPLY (LIVE REFRESH)") if apply_mode else _tr(lang, "DRY-RUN (POUZE TEST / ČTENÍ)", "DRY-RUN (READ-ONLY TEST)")
            if full_refresh:
                sel_str = _tr(lang, "FULL REFRESH (vše bez měření rychlosti)", "FULL REFRESH (all files without speed check)")
            elif avg_only:
                sel_str = _tr(lang, f"CHYTRÝ — JEN PRŮMĚR (avg < {threshold:.0f} MB/s, P5 ignorováno)", f"SMART — AVG ONLY (avg < {threshold:.0f} MB/s, P5 ignored)")
            else:
                sel_str = _tr(lang, f"CHYTRÝ (avg < {threshold:.0f} MB/s nebo P5 < {p5_threshold:.0f} MB/s)", f"SMART (avg < {threshold:.0f} MB/s or P5 < {p5_threshold:.0f} MB/s)")

        yes_no = lambda b: _tr(lang, "ANO" if b else "NE", "YES" if b else "NO")
        emit("=" * 86 + "\n", "header")
        emit(_tr(lang, f"SSD Gentle Refresh v{VERSION} (ověření výsledného souboru)\n", f"SSD Gentle Refresh v{VERSION} (final file verification)\n"), "header")
        emit(_tr(lang, f"Režim:           {mode_str}\n", f"Mode:            {mode_str}\n"), "header")
        emit(_tr(lang, f"Metoda:          {METHOD_LABELS_I18N[lang][method]}\n", f"Method:          {METHOD_LABELS_I18N[lang][method]}\n"), "header")
        emit(_tr(lang, f"Cíl:             {target_path}\n", f"Target:          {target_path}\n"), "header")
        emit(_tr(lang, f"Výběr souborů:   {sel_str}\n", f"Selection:       {sel_str}\n"), "header")
        if use_dry_queue and dry_meta_in:
            if dry_meta_in.get("stopped"):
                emit(_tr(lang, "Poznámka fronty: Předchozí běh/DRY-RUN nebyl dokončen — obnovují se zachycené zbývající položky.\n", "Queue note: Previous run/DRY-RUN was incomplete — refreshing captured remaining items.\n"), "warn")
            if dry_meta_in.get("method") and dry_meta_in["method"] != method:
                emit(
                    _tr(
                        lang,
                        f"Poznámka metody: DRY-RUN běžel s '{dry_meta_in['method']}', nyní APPLY s '{method}'.\n",
                        f"Method note: DRY-RUN ran with '{dry_meta_in['method']}', now APPLY uses '{method}'.\n",
                    ),
                    "warn",
                )
        emit(_tr(lang, f"Systémové složky:{yes_no(include_system)} | Hardlinky: {'ANO (NTFS Move)' if allow_hardlinks else 'NE (chráněno)'}\n", f"System folders:  {yes_no(include_system)} | Hardlinks: {'YES (NTFS Move)' if allow_hardlinks else 'NO (protected)'}\n"), "header")
        emit(_tr(lang, f"Min. velikost:   {cfg['min_size_mb']:.1f} MiB | Blok: {cfg['block_mb']} MiB\n", f"Min size:        {cfg['min_size_mb']:.1f} MiB | Block: {cfg['block_mb']} MiB\n"), "header")
        if apply_mode and target_drive_letter:
            try:
                sm_drv = query_drive_telemetry(target_drive_letter + "\\")
                sm_msgs: List[str] = []
                sm_hp = sm_drv.get("health_pct")
                if sm_hp is None and sm_drv.get("pct_used") is not None:
                    sm_hp = max(0, 100 - int(sm_drv["pct_used"]))
                if sm_drv.get("crit_warning"):
                    sm_msgs.append(_tr(lang, f"Critical Warning 0x{int(sm_drv['crit_warning']):02X}", f"Critical Warning 0x{int(sm_drv['crit_warning']):02X}"))
                if sm_drv.get("media_errors") and int(sm_drv["media_errors"]) > 0:
                    sm_msgs.append(_tr(lang, f"chyby médií / realokované sektory: {sm_drv['media_errors']}", f"media errors / reallocated sectors: {sm_drv['media_errors']}"))
                sp, spt = sm_drv.get("avail_spare"), sm_drv.get("avail_spare_thresh")
                if sp is not None and spt is not None and int(sp) <= int(spt):
                    sm_msgs.append(_tr(lang, f"nízká rezerva bloků {sp}% (limit {spt}%)", f"low spare blocks {sp}% (threshold {spt}%)"))
                if sm_hp is not None and int(sm_hp) < 70:
                    sm_msgs.append(_tr(lang, f"nízké zdraví SSD {sm_hp}%", f"low SSD health {sm_hp}%"))
                if sm_msgs:
                    emit(_tr(lang, f"[S.M.A.R.T. VAROVÁNÍ] Disk {target_drive_letter}\\: {' · '.join(sm_msgs)}\n", f"[S.M.A.R.T. WARNING] Drive {target_drive_letter}\\: {' · '.join(sm_msgs)}\n"), "warn")
            except Exception:
                pass
        if apply_mode:
            emit(_tr(lang, f"TBW pojistka:    {cfg['max_write_gb']:.1f} GiB | Log záznamů: {len(done_set)}\n", f"TBW cap:         {cfg['max_write_gb']:.1f} GiB | Log entries: {len(done_set)}\n"), "header")
        emit("=" * 86 + "\n", "header")

        stats = self._empty_stats()
        launch_auto_trim_drive: Optional[str] = None
        dry_candidates: List[Dict[str, Any]] = []
        unreadable_dirs: List[str] = []
        scan_completed_ok = False
        root_blocked_onedrive = False
        done_dry_indices: Set[int] = set()
        dry_queue_started = False
        slowest_heap: List[Tuple[float, float, int, Dict[str, Any]]] = []
        slowest_seq = 0
        bytes_since_cooldown = 0
        tbw_limit_reached = False
        stopped_by_user = False
        last_ui_push = 0.0
        final_msg = _tr(lang, "Hotovo.", "Done.")
        next_pt_id = 1

        vol_ctx: Optional[VolumeMoveContext] = None
        csv_file = None
        csv_writer = None
        csv_unflushed = 0
        last_csv_flush = time.perf_counter()
        log_file = None
        log_unflushed = 0
        last_log_flush = time.perf_counter()
        log_write_warned = False

        def record_slowest(rec: Dict[str, Any]) -> None:
            nonlocal slowest_seq
            slowest_seq += 1
            item = (-rec["p5"], -rec["avg"], slowest_seq, rec)
            if len(slowest_heap) < 15:
                heapq.heappush(slowest_heap, item)
            elif item > slowest_heap[0]:
                heapq.heapreplace(slowest_heap, item)

        def alloc_pt_id() -> int:
            nonlocal next_pt_id
            pid = next_pt_id
            next_pt_id += 1
            return pid

        def write_jsonl_record(record: Dict[str, Any]) -> None:
            nonlocal log_file, log_unflushed, last_log_flush, log_write_warned
            record.setdefault("disk",cfg.get("disk20"))
            line = json.dumps(record, ensure_ascii=False) + "\n"
            try:
                if log_file is None:
                    log_file = open(self._log_path, "a", encoding="utf-8")
                log_file.write(line)
                log_unflushed += 1
                now_l = time.perf_counter()
                if log_unflushed >= 32 or (now_l - last_log_flush) >= 1.0:
                    log_file.flush()
                    log_unflushed = 0
                    last_log_flush = now_l
            except OSError as e_log:
                if not log_write_warned:
                    log_write_warned = True
                    emit(
                        _tr(
                            lang,
                            f"[VAROVÁNÍ LOG] Nelze zapisovat historii do {self._log_path} ({e_log}). "
                            f"Průběh běhu se nebude ukládat pro navázání.\n",
                            f"[LOG WARNING] Cannot write history to {self._log_path} ({e_log}). "
                            f"Progress will not be saved for resuming.\n",
                        ),
                        "warn",
                    )

        def write_csv_row(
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
            nonlocal csv_unflushed, last_csv_flush
            if csv_writer is None or csv_file is None:
                return
            with self._csv_lock:
                csv_writer.writerow([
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
                self._csv_row_count += 1
                csv_unflushed += 1
                now_t = time.perf_counter()
                if csv_unflushed >= 32 or (now_t - last_csv_flush) >= 1.0:
                    try:
                        csv_file.flush()
                    except OSError:
                        pass
                    csv_unflushed = 0
                    last_csv_flush = now_t

        session=None
        win_plan=cfg.get('windows113') if apply_mode else None
        win_started=False
        def win_step(label):
            check_pause_and_stop(self._stop_event,self._pause_event)
            title='Windows · '+label
            set_status(title,'',stats)
            emit(title+'\n','info')
        try:
            for other in sorted(outside):
                emit(_tr(lang,'Starý záznam na jiné jednotce: ','Legacy record on another drive: ')+other+'\n','info')
            if cfg.get('x20'):
                self._live20={}
                self._review={}
                session=XRun(self,cfg,target_drive_letter)
                session.verify_guard=check_thermal_guard
                sm=session.data['before']
                if apply_mode and active_hold(session.db,session.disk):
                    raise RuntimeError('SMART · Scan V4')
                warn_read113(self,sm,session.data)
                if session.opt['safe'] and x_unsafe(sm):
                    v4_alarm(session,sm,'SMART / temperature')
                    raise MoveSafetyStop(telemetry_message(sm,lang))
                if not apply_mode and thermal_guard:
                    check_thermal_guard(target_path,force_now=True,sample=sm)
                if apply_mode:write_gate113(sm,cfg.get('wearConfirmed'),lang)
                if x_health(sm):
                    if apply_mode and (session.strict or session.opt.get('smart_guard')):
                        raise RuntimeError(smart_warning(lang))
                    emit(smart_warning(lang)+'\n','warn')
                if apply_mode and (session.strict or session.opt.get('smart_guard')) and x_unsafe(sm):

                    raise RuntimeError(_tr(lang,'SMART nebo teplota chybí, případně disk hlásí problém. Zápis zablokován.','SMART or temperature unavailable or drive warning. Writes blocked.'))
                if win_plan:
                    if (sm.get('temp_c') or 0)>=thermal_max_c:raise MoveSafetyStop('Windows · '+str(thermal_max_c)+' °C')
                    if x_disk_id(resolve_volume_info(target_path))!=win_plan['guid']:raise MoveSafetyStop('Windows · volume')
                    windows113(session,win_plan,False,win_step,lang)
                    check_pause_and_stop(self._stop_event,self._pause_event)
                    if x_disk_id(resolve_volume_info(target_path))!=win_plan['guid']:raise MoveSafetyStop('Windows · volume')
                    fresh=x_smart(target_drive_letter)
                    write_gate113(fresh,cfg.get('wearConfirmed'),lang)
                    if (session.strict or session.opt.get('smart_guard')) and x_unsafe(fresh):
                        raise MoveSafetyStop(telemetry_message(fresh,lang))
                    if (fresh.get('temp_c') or 0)>=thermal_max_c:raise MoveSafetyStop('Windows · '+str(thermal_max_c)+' °C')
                    if session.opt['safe'] and not cfg.get('data_only4') and v4_maintenance():
                        raise MoveSafetyStop(_tr(lang,'Po kontrole probíhá údržba Windows. Vyčkej a zopakuj kontrolu.','Windows maintenance after check. Wait and review again.'))
                    win_started=True
                if session.opt['adaptive']:
                    session.log('Adaptivní práh podle velikosti souboru','Adaptive threshold by file size')
            try:
                with self._csv_lock:
                    csv_file = open(self._tmp_csv_path, "w", encoding="utf-8-sig", newline="")
                    self._active_csv_file = csv_file
                    csv_writer = csv.writer(csv_file, delimiter=";")
                    csv_writer.writerow([
                        "index", "cum_gib", "size_mib", "avg_mb_s", "p5_mb_s",
                        "after_avg_mb_s", "status", "engine", "path",
                    ])
                    csv_file.flush()
            except OSError:
                with self._csv_lock:
                    self._active_csv_file = None
                csv_file = None
                csv_writer = None

            if move_mode:
                stats["move_mode"] = "V2" if hybrid else ("V3" if v3 else "NTFS Move")
                if session:
                    for row in session.db.execute("select id,path,data from journal where stage='PARTIAL_MOVE' and closed=0 order by id desc"):
                        meta=_db_object1322(row["data"])
                        if meta.get("disk")!=session.disk or not meta.get("identity"):
                            continue
                        k=(_path_key(row["path"]),int(meta["size"]),int(meta["mtime"]))
                        if k not in done_set and k not in pending:
                            partial.setdefault(k,dict(meta,jid=row["id"],pre_sha=meta.get("sha")))
            if apply_mode and session:
                for row in session.db.execute("select id,path,data from journal where stage='PENDING_VERIFY' and closed=0 order by id"):
                    meta=_db_object1322(row['data'])
                    if meta.get('disk')!=session.disk or not meta.get('identity') or not meta.get('sha'):
                        continue
                    k = (_path_key(row['path']),int(meta['size']),int(meta['mtime']))
                    partial.pop(k,None)
                    if pending.get(k,{}).get('status')=='sha_mismatch' or pending.get(k,{}).get('sha_status')=='sha_mismatch':continue
                    pending[k]=dict(jid=row['id'],identity=meta['identity'],pre_sha=meta['sha'],
                            disk=session.disk,safe=meta.get('safe'),data_only4=meta.get('data_only4'),sha_status=meta.get('reason'),first_mismatch=meta.get('first_mismatch'),retry_sha=meta.get('retry_sha'),
                        size=k[1],mtime_ns=k[2],path=row['path'],engine='ntfs_move')
            if use_dry_queue and pending:
                selected={(_path_key(c['path']),int(c['size']),int(c['mtime_ns'])) for c in dry_snapshot}
                unchecked={(_path_key(c['path']),int(c['size']),int(c['mtime_ns'])) for c in dry_all_snapshot if not c.get('enabled',True)}-selected
                for key,rec in pending.items():
                    path=display_path(rec['path'])
                    mismatch=rec.get('status')=='sha_mismatch' or rec.get('sha_status')=='sha_mismatch'
                    if key in unchecked and not mismatch and rec.get('sha_status')!='mapping_error':
                        emit(_tr(lang,'Nevybráno, čeká na ověření: ','Unselected, pending verification: ')+path+'\n','warn')
                        continue
                    if rec.get('sha_status')=='mapping_error':
                        raise MoveSafetyStop('APPLY blocked · NTFS mapping · '+path)
                    if mismatch or key not in selected:
                        why=_tr(lang,'Neshoda SHA-256','SHA-256 mismatch') if mismatch else _tr(lang,'Čeká na ověření mimo výběr','Pending outside selection')
                        raise MoveSafetyStop('APPLY blocked · '+why+' · '+path)
            if hybrid and (cfg.get("move_unavailable") or not target_drive_letter):
                emit(_tr(lang,"[NTFS] Move nedostupný. Pouze běžná data. Pro systémové soubory spusť jako správce na místním NTFS.\n",
                              "[NTFS] Move unavailable. Regular data only. For system files run as administrator on local NTFS.\n"),"warn")
            elif apply_mode and method in ("hybrid", "move"):
                drive = target_drive_letter
                if not drive:
                    raise RuntimeError(_tr(lang, "Metoda NTFS Move vyžaduje lokální oddíl s písmenem jednotky (např. C:\\).", "NTFS Move requires a local volume with a drive letter (e.g. C:\\)."))
                try:
                    vol_ctx = VolumeMoveContext(drive, block_size, lang=lang)
                    vol_ctx.prefer_contiguous = cfg.get("prefer_contiguous",True)
                    emit(
                        _tr(
                            lang,
                            f"[NTFS API] Oddíl {drive} otevřen: cluster {vol_ctx.cluster_size} B, "
                            f"celkem {vol_ctx.total_clusters:,} clusterů.\n",
                            f"[NTFS API] Volume {drive} opened: cluster {vol_ctx.cluster_size} B, "
                            f"{vol_ctx.total_clusters:,} clusters total.\n",
                        ),
                        "ok",
                    )
                except (OSError, RuntimeError) as ve:
                    if method == "hybrid":
                        emit(_tr(lang,f"[NTFS] Move nedostupný ({ve}). Obnovím jen běžná data.\n",
                                      f"[NTFS] Move unavailable ({ve}). Regular data only.\n"),"warn")
                        vol_ctx = None
                    else:
                        raise

            def run_slc_pause_and_thermal(cur_p: str) -> None:
                nonlocal bytes_since_cooldown
                while bytes_since_cooldown >= COOLDOWN_BYTES:
                    emit(
                        _tr(
                            lang,
                            f"[PAUZA SLC] Zapsáno/přesunuto {bytes_since_cooldown / (1024**3):.1f} GiB "
                            f"- {COOLDOWN_SECONDS}s pauza pro SLC cache a chlazení...\n",
                            f"[SLC PAUSE] Written/moved {bytes_since_cooldown / (1024**3):.1f} GiB "
                            f"- {COOLDOWN_SECONDS}s pause for SLC cache and cooling...\n",
                        ),
                        "warn",
                    )
                    slc_start = time.perf_counter()
                    with self._lock:
                        slc_prev_paused = self._paused_accum_s
                        self._progress["cur_file_pct"] = None
                        self._progress["cur_phase"] = _tr(lang, "SLC pauza", "SLC pause")
                    slc_lbl = _tr(lang, f"SLC / teplotní pauza ({COOLDOWN_SECONDS} s)...", f"SLC / thermal pause ({COOLDOWN_SECONDS} s)...") if thermal_guard else _tr(lang, f"SLC pauza ({COOLDOWN_SECONDS} s)...", f"SLC pause ({COOLDOWN_SECONDS} s)...")
                    set_status(slc_lbl, cur_p, stats)
                    try:
                        for _ in range(COOLDOWN_SECONDS * 10):
                            check_pause_and_stop(self._stop_event, self._pause_event)
                            time.sleep(0.1)
                    finally:
                        with self._lock:
                            up_slc = max(0.0, self._paused_accum_s - slc_prev_paused)
                            self._paused_accum_s += max(0.0, (time.perf_counter() - slc_start) - up_slc)
                    check_thermal_guard(cur_p, force_now=True)
                    bytes_since_cooldown -= COOLDOWN_BYTES

            def make_write_chunk_cb(cur_p: str, acc_ref: List[int]):
                def _on_chunk(delta_b: int) -> None:
                    nonlocal bytes_since_cooldown
                    acc_ref[0] += delta_b
                    bytes_since_cooldown += delta_b
                    if bytes_since_cooldown >= COOLDOWN_BYTES:
                        run_slc_pause_and_thermal(cur_p)
                    else:
                        check_thermal_guard(cur_p)
                return _on_chunk

            moved_here = set()
            pending_here = set()

            def verify_pending():
                key = (_path_key(clean_path),file_size,mtime_ns)
                rec = pending.get(key)
                if not rec:
                    return False
                try:
                    if key not in pending_here:
                        pending_here.add(key)
                        stats["pending_verify"] += 1
                        stats["pending_bytes"] += file_size
                        stats["moved_unverified"] += 1
                    if rec.get('sha_status')=='sha_mismatch' or rec.get('status')=='sha_mismatch':
                        if session:
                            session.data['alarm']=v4_hold(session.db,session.disk,dict(path=clean_path,expected=rec['pre_sha'],first_mismatch=rec.get('first_mismatch'),retry_sha=rec.get('retry_sha')),'SHA-256 mismatch')
                        raise MoveSafetyStop('SHA-256 · '+clean_path)
                    if rec.get('sha_status')=='mapping_error':
                        if session:session.data['alarm']=v4_hold(session.db,session.disk,dict(path=clean_path,expected=rec['pre_sha']),'Mapping error / manual verification required')
                        raise MoveSafetyStop('NTFS mapping · '+clean_path)
                    with x_locked(win_path,rec["identity"]):
                        speed,_,_,n,digest = scan_file_blocks(
                            win_path,buf,block_size,self._stop_event,self._pause_event,
                            use_backup_semantics=use_backup_semantics,compute_sha=True,file_size_hint=file_size,
                            scan_identity=rec["identity"],progress_cb=make_file_cb(file_size,clean_path))
                        if digest != rec["pre_sha"] or n != file_size:
                            stats["integrity_errors"] += 1
                            stats["integrity_bytes"] += file_size
                            if session and n==file_size and digest:
                                session.data['alarm']=v4_hold(session.db,session.disk,dict(path=clean_path,expected=rec['pre_sha']),'SHA-256 mismatch')
                            raise MoveSafetyStop(f"SHA-256 · {clean_path} · {rec['pre_sha']} / {digest}")
                        x_guard(win_path,rec["identity"])
                        result = dict(rec,disk=session.disk if session else cfg.get('disk20'),status="refreshed",sha_status="ok",sha_verified=True,sha256=digest,
                                      after_avg=speed,ts=datetime.datetime.now().isoformat(timespec="seconds"),detail="")
                        write_jsonl_record(result)
                        if log_file: log_file.flush()
                        if session:
                            session.measure=dict(sha='ok',verified_only=True)
                            session.save(clean_path,file_size,mtime_ns,rec.get("before_avg"),rec.get("before_p5"),speed,"verified_only")
                            if rec.get('jid'):
                                session.db.execute("update journal set closed=1,stage='COMPLETED' where id=? and path=? and stage='PENDING_VERIFY'",(rec['jid'],clean_path))
                                session.db.commit()
                        stats["verify_only"] += 1
                        stats["verify_bytes"] += file_size
                        stats["pending_verify"] -= 1
                        stats["pending_bytes"] -= file_size
                        stats["moved_unverified"] -= 1
                        if key in moved_here:
                            stats["refreshed_files"] += 1
                            stats["moved_files"] += 1
                            stats["verified_moves"] += 1
                            stats["verified_move_bytes"] += rec["moved_bytes"]
                        if retrying:
                            stats["retry_success"] += 1
                            stats["retry_bytes"] += file_size
                        pending.pop(key,None)
                        if use_dry_queue:done_dry_indices.add(item_idx)
                        write_csv_row(alloc_pt_id(),prog_done_bytes/2**30,file_size/2**20,None,None,speed,"verified_only","NTFS SHA",clean_path)
                        emit(f"[NTFS SHA OK] {clean_path}\n","ok")
                except (OSError,SourceModifiedError) as err:
                    check_media(err,clean_path)
                    if not defer_locked(err):
                        stats["errors"] += 1
                        emit(f"[NTFS SHA] {clean_path} · {err}\n","warn")
                return True

            def guarded_move(win_p, clean_p, fsize, orig_mtime_ns, *args, **kwargs):
                if cfg.get('queue_volume') and queue_volume(resolve_volume_info(clean_p))!=cfg['queue_volume']:
                    raise MoveSafetyStop('Volume ID')
                st = os.lstat(win_p)
                if (st.st_size,st.st_mtime_ns) != (fsize,orig_mtime_ns):
                    raise SourceModifiedError(_tr(lang,"Změna před Move, zopakuj měření.","Changed before Move, scan again."))
                if cfg.get('data_only4') and not v4_data(clean_p,st.st_nlink):raise SourceModifiedError('V4 Users')
                snap = x_fingerprint(st)
                if identity and identity != snap:
                    raise SourceModifiedError("File ID")
                if st.st_dev != os.stat(target_drive_letter + "\\").st_dev:
                    raise SourceModifiedError("Volume ID")
                with x_locked(win_p,snap) as handle:
                    check_move_handle(handle,snap)
                    check_write_location(handle,cfg.get('write_policy'),False)
                    return execute_ntfs_move(win_p,clean_p,fsize,orig_mtime_ns,*args,
                                             locked_handle=handle,snapshot=snap,**kwargs)

            def execute_ntfs_move(
                win_p: str,
                clean_p: str,
                fsize: int,
                orig_mtime_ns: int,
                before_avg: Optional[float],
                before_p5: Optional[float],
                pt_id: Optional[int],
                cum_gib: float,
                progress_cb=None, locked_handle=None, snapshot=None,
            ) -> bool:
                nonlocal bytes_since_cooldown, file_csv_written, move_started
                assert vol_ctx is not None

                trig_lbl, trig_short = format_trigger_tag(
                    before_avg, before_p5, trig_thresh, trig_p5_thresh, full_refresh, avg_only
                )
                trig_suffix = f" | {trig_lbl}" if trig_lbl else ""

                def _sub_cb(lo: float, hi: float, label: str):
                    if progress_cb is None:
                        return None
                    def _inner(frac: float, _ph: str) -> None:
                        progress_cb(lo + (hi - lo) * max(0.0, min(1.0, frac)), label)
                    return _inner

                pre_sha: Optional[str] = None
                if verify_move_sha:
                    try:
                        pre_avg, pre_p5, _, pre_bytes, pre_sha = scan_file_blocks(
                            win_p, buf, block_size, self._stop_event, self._pause_event,
                            use_backup_semantics=use_backup_semantics,
                            compute_sha=True,
                            file_size_hint=fsize,scan_identity=snapshot,
                            progress_cb=_sub_cb(0.0, 0.25, "Pre-SHA"),pre_bins=session.pre_bins if session else None,
                        )
                    except StopRequested:
                        raise
                    except OSError as err:
                        check_media(err,clean_p)
                        raise
                    if not pre_sha or pre_bytes != fsize:
                        raise SourceModifiedError(_tr(lang,"Neúplné čtení před Move.","Incomplete pre-move read."))

                if session and session.strict:
                    if not pre_sha:raise SourceModifiedError(_tr(lang,'Chybí SHA před přesunem','Missing pre-move SHA'))
                    x_guard(win_p,identity)
                    if cfg.get('full4'):
                        if cand.get('metrics',{}).get('analysis_sha')!=pre_sha:
                            raise SourceModifiedError(_tr(lang,'Obsah se od analýzy změnil.','Content changed since analysis.'))
                        before_avg,before_p5=(pre_avg,pre_p5) if cfg.get('measure4') else (None,None)
                    expired_day=cfg.get('retest4')
                    if session.opt['safe'] and dry_meta_in.get('ts'):
                        try:expired_day=v4_age(dry_meta_in,lang)>=86400
                        except ValueError as exc:raise MoveSafetyStop(str(exc)) from exc
                    if expired_day and not cfg.get('full4') and not session.opt['selective'] and not partial.get((_path_key(clean_p),fsize,orig_mtime_ns)):
                        if not (math.isfinite(pre_avg) and pre_avg>0 and pre_p5 is not None and math.isfinite(pre_p5) and pre_p5>=0):
                            raise SourceModifiedError('V4 retest')
                        if pre_avg>=threshold and (avg_only or pre_p5>=threshold*.6):
                            stats['fast4']=stats.get('fast4',0)+1
                            raise V4Fast(_tr(lang,'Při přeměření již rychlý.','Fast on retest.'))
                    if session.opt['selective']:
                        # Every selected block must still be slow just before moving.
                        for start,end in cand['ranges']:
                            for offset in range(start,end,block_size):
                                check_pause_and_stop(self._stop_event,self._pause_event)
                                if confirm_slow_zone(win_p,offset,buf,block_size,use_backup_semantics=use_backup_semantics)>=(threshold if cand['avg']<threshold else threshold*.6):
                                    raise SourceModifiedError(_tr(lang,'Pomalý rozsah se nepotvrdil.','Slow range not confirmed.'))
                    check_thermal_guard(clean_p,force_now=True)
                x_guard(win_p,snapshot)
                check_move_handle(locked_handle,snapshot)
                entry_key=(_path_key(clean_p),fsize,orig_mtime_ns)
                old=partial.get(entry_key)
                previous=[]
                # A freshly measured and explicitly confirmed queue may start from scratch
                # if a prior checkpoint cannot be authenticated.
                superseded = None
                if old and use_dry_queue and ignore_log and int(cand.get("scan_ns",0)) > int(old.get("checkpoint_ns",0)):
                    superseded=old.get("jid")
                    old=None
                if old:
                    if (not pre_sha or old.get("pre_sha")!=pre_sha or old.get("identity")!=snapshot
                            or old.get("cluster_size")!=vol_ctx.cluster_size or old.get("spans")!=move_spans):
                        raise SourceModifiedError(_tr(lang,"Nelze ověřit částečný přesun. Zopakuj Scan.",
                                                      "Cannot verify partial move. Scan again."))
                    previous=[tuple(x) for x in old.get("completed",[])]
                    if not previous:
                        raise SourceModifiedError("Missing VCN checkpoint")
                audit=dict(size=fsize,previous=previous,done=[],verify=cfg.get("verify_clusters",True))
                if session:watch_games12(session,True)
                x_phase('MOVING',sha=pre_sha,spans=move_spans)
                set_status(_tr(lang, "NTFS Move (jádro)", "NTFS Move (kernel)"), clean_p, stats)
                size_mib = fsize / (1024 * 1024)
                moved_acc = [0]
                mv_chunk_acc = [0]
                try:
                    mv_lo = 0.25 if (verify_move_sha and pre_sha is not None) else 0.0
                    mv_hi = 0.75 if (verify_move_sha and pre_sha is not None) else 1.0
                    move_started = True
                    moved_bytes, is_resident = move_file_via_ntfs(
                        win_p, vol_ctx, self._stop_event, self._pause_event, moved_acc,
                        progress_cb=_sub_cb(mv_lo, mv_hi, "NTFS Move"),
                        lang=lang,
                        chunk_cb=make_write_chunk_cb(clean_p, mv_chunk_acc),
                        locked_handle=locked_handle,budget_bytes=max_write_bytes-stats['refreshed_bytes'],audit=audit,
                        **({'spans':move_spans} if move_spans is not None else {}),
                    )
                except BaseException:
                    partial_bytes = moved_acc[0]
                    if partial_bytes > 0:
                        stats["partial_moves"] += 1
                        stats["refreshed_bytes"] += partial_bytes
                        bytes_since_cooldown += max(0, partial_bytes - mv_chunk_acc[0])
                        write_jsonl_record({
                            "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                            "status": "partial_move",
                            "identity":snapshot,"pre_sha":pre_sha,"spans":move_spans,
                            "jid":session.jid if session else None, "checkpoint_ns":time.time_ns(),
                            "cluster_size":vol_ctx.cluster_size,"completed":sorted(previous+audit["done"]),
                            "engine": "ntfs_move",
                            "path": clean_p,
                            "size": fsize,
                            "moved_bytes": partial_bytes,
                            "mtime_ns": orig_mtime_ns,
                            "before_avg": round(before_avg, 1) if before_avg is not None else None,
                            "before_p5": round(before_p5, 1) if before_p5 is not None else None,
                            "after_avg": None,
                            "sha256": "",
                            "sha_verified": False,
                            "sha_status": "partial",
                        })
                        if log_file: log_file.flush()
                        if session:
                            session.phase("PARTIAL_MOVE",completed=sorted(previous+audit["done"]),
                                          identity=snapshot,cluster_size=vol_ctx.cluster_size,
                                          checkpoint_ns=time.time_ns())
                            if previous and old.get("jid"):
                                session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                                   (old["jid"],clean_p))
                                session.db.commit()
                        part_id = pt_id if pt_id is not None else alloc_pt_id()
                        write_csv_row(
                            part_id, cum_gib, size_mib,
                            before_avg, before_p5, None, "partial_move", "NTFS Move", clean_p,
                        )
                        file_csv_written = True
                        emit(
                            _tr(
                                lang,
                                f"[ČÁSTEČNÝ NTFS MOVE] Před přerušením přesunuto "
                                f"{partial_bytes / (1024 * 1024):.1f} / {size_mib:.1f} MiB "
                                f"(započítáno do TBW) | {clean_p}\n",
                                f"[PARTIAL NTFS MOVE] Moved "
                                f"{partial_bytes / (1024 * 1024):.1f} / {size_mib:.1f} MiB "
                                f"before interruption (counted toward TBW) | {clean_p}\n",
                            ),
                            "warn",
                        )
                    raise

                if is_resident:
                    stats["resident_skipped"] += 1
                    res_id = pt_id if pt_id is not None else alloc_pt_id()
                    write_csv_row(
                        res_id, cum_gib, size_mib,
                        before_avg, before_p5, None, "skipped_resident", "NTFS Move", clean_p,
                    )
                    file_csv_written = True
                    return False

                after_avg: Optional[float] = None
                sha_note = ""
                final_sha = ""
                sha_verified = False
                sha_status = "disabled"

                effective_bytes = moved_bytes
                stats["refreshed_bytes"] += effective_bytes
                rem_mv_cd = max(0, effective_bytes - mv_chunk_acc[0])
                bytes_since_cooldown += rem_mv_cd

                if hybrid and not prefer_move:
                    stats["fallback_files"] += 1
                    stats["fallback_bytes"] += effective_bytes
                first_mismatch=None
                def pending_record(reason,detail=""):
                    rec=dict(ts=datetime.datetime.now().isoformat(timespec="seconds"),status={"verify_stopped":"moved_verify_stopped","sha_mismatch":"sha_mismatch"}.get(reason,"pending_verify"),
                             engine="ntfs_move",path=clean_p,size=fsize,mtime_ns=orig_mtime_ns,sha_verified=False,
                             disk=session.disk if session else cfg.get('disk20'),safe=bool(session and session.opt['safe']),
                             first_mismatch=first_mismatch,retry_sha=post_sha if reason=='sha_mismatch' else None,data_only4=bool(cfg.get('data_only4')),identity=snapshot,pre_sha=pre_sha,sha_status=reason,detail=str(detail),
                             before_avg=before_avg,before_p5=before_p5,moved_bytes=effective_bytes)
                    if session:
                        if old and old.get("jid"):
                            session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                               (old["jid"],clean_p))
                        rec["jid"] = session.jid
                        session.capture=False
                        session.phase("PENDING_VERIFY",first_mismatch=first_mismatch,retry_sha=post_sha if reason=='sha_mismatch' else None,data_only4=bool(cfg.get("data_only4")),sha=pre_sha,identity=snapshot,reason=reason,detail=str(detail))
                    moved_here.add((_path_key(clean_p),fsize,orig_mtime_ns))
                    pending_here.add((_path_key(clean_p),fsize,orig_mtime_ns))
                    write_jsonl_record(rec)
                    if log_file: log_file.flush()
                    stats["pending_verify"] += 1
                    stats["pending_bytes"] += fsize
                    stats["moved_unverified"] += 1
                    if use_dry_queue:
                        done_dry_indices.discard(item_idx)
                    write_csv_row(pt_id or alloc_pt_id(),cum_gib,size_mib,before_avg,before_p5,None,reason,"NTFS Move",clean_p)
                    emit(_tr(lang,"[NTFS] Čeká na ověření","[NTFS] Pending verification")+f" · {clean_p} · {detail}\n","warn")
                    pending[(_path_key(clean_p),fsize,orig_mtime_ns)] = rec

                if audit.get("map_error"):
                    stats["map_errors"]+=1
                    partial.pop((_path_key(clean_p),fsize,orig_mtime_ns),None)
                    pending_record("mapping_error",audit["map_error"])
                    if session:
                        session.data['alarm']=v4_hold(session.db,session.disk,dict(path=clean_p,expected=pre_sha),"Mapping error / manual verification required")
                    raise MoveSafetyStop(clean_p+" · "+audit["map_error"])
                if verify_move_sha and pre_sha is not None:
                    try:
                        if session:session.start_capture()
                        after_avg, _, _, post_bytes, post_sha = scan_file_blocks(
                            win_p, buf, block_size, self._stop_event, self._pause_event,
                            use_backup_semantics=use_backup_semantics,
                            compute_sha=True,
                            file_size_hint=fsize,scan_identity=snapshot,
                            progress_cb=_sub_cb(0.75, 1.0, "Post-SHA"),
                        )
                        if session:
                            session.capture=False
                            session.after_blocks=session.blocks
                        if x_fingerprint(os.lstat(win_p)) != snapshot or post_bytes != fsize:
                            pending_record("modified_during_move")
                            raise MoveSafetyStop(_tr(lang,"Soubor se změnil, zopakuj Scan.","File changed, scan again.")+" "+clean_p)
                        if post_sha != pre_sha:
                            first_mismatch=post_sha
                            if session:
                                session.phase("PENDING_VERIFY",sha=pre_sha,identity=snapshot,first_mismatch=first_mismatch,
                                              reason="retry_sha",data_only4=bool(cfg.get("data_only4")))
                            if session:
                                session.after_blocks=[]
                                session.start_capture()
                            try:
                                after_avg,_,_,post_bytes,post_sha = scan_file_blocks(
                                win_p,buf,block_size,self._stop_event,self._pause_event,
                                use_backup_semantics=use_backup_semantics,compute_sha=True,file_size_hint=fsize,
                                scan_identity=snapshot,progress_cb=_sub_cb(0.75,1.0,"Retry SHA"))
                            finally:
                                if session:session.capture=False
                            if session:session.after_blocks=session.blocks
                            if post_bytes!=fsize or not post_sha:
                                pending_record("incomplete_retry",f"{post_bytes}/{fsize}")
                                raise MoveSafetyStop("Incomplete SHA-256 retry · "+clean_p)
                            if x_fingerprint(os.lstat(win_p))!=snapshot:
                                pending_record("modified_during_move")
                                raise MoveSafetyStop("File changed during verification · "+clean_p)
                            if post_sha != pre_sha:
                                if session:session.data['alarm']=v4_hold(session.db,session.disk,dict(path=clean_p,expected=pre_sha,first_mismatch=first_mismatch,retry_sha=post_sha),'SHA-256 mismatch')
                                pending_record("sha_mismatch",f"{pre_sha} / {post_sha}")
                                stats["integrity_errors"] += 1
                                stats["integrity_bytes"] += fsize
                                raise MoveSafetyStop("SHA-256 · "+clean_p)
                        sha_note = "SHA-256 OK"
                        final_sha = post_sha
                        sha_verified = True
                        sha_status = "ok"
                    except SourceModifiedError:
                        pending_record("modified_during_move")
                        raise MoveSafetyStop("File changed during verification · "+clean_p)
                    except (MoveSafetyStop,StopRequested):
                        if (_path_key(clean_p),fsize,orig_mtime_ns) not in moved_here:
                            pending_record("verify_stopped")
                        raise
                    except OSError as err:
                        pending_record("locked_verify",err)
                        check_media(err,clean_p)
                        if not defer_locked(err):
                            stats["errors"] += 1
                        return False
                else:
                    sha_note = _tr(lang, "bez SHA kontroly", "no SHA check")
                check_move_handle(locked_handle,snapshot)
                x_guard(win_p,snapshot)
                new_mtime=orig_mtime_ns
                if previous:
                    stats["resumed_files"]+=1
                    if session and old.get("jid"):
                        session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                           (old['jid'],clean_p))
                if superseded and session:
                    session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                       (superseded,clean_p))
                partial.pop(entry_key,None)
                stats["refreshed_files"] += 1
                stats["moved_files"] += 1
                stats["verified_moves" if sha_verified else "unchecked_moves"] += 1
                stats["verified_move_bytes" if sha_verified else "unchecked_bytes"] += effective_bytes
                if verify_move_sha and not sha_verified:
                    stats["moved_unverified"] += 1

                if cfg.get('full4') and not cfg.get('measure4'):
                    after_avg=None
                    session.after_blocks=[]
                move_rec: Dict[str, Any] = {
                    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                    "status": "refreshed",
                    "engine": "ntfs_move",
                    "path": clean_p,
                    "size": fsize,
                    "mtime_ns": new_mtime,
                    "before_avg": round(before_avg, 1) if before_avg is not None else None,
                    "before_p5": round(before_p5, 1) if before_p5 is not None else None,
                    "after_avg": round(after_avg, 1) if after_avg is not None else None,
                    "sha256": final_sha,
                    "sha_verified": sha_verified,
                    "sha_status": sha_status,
                }
                if trig_short:
                    move_rec["trigger"] = trig_short
                move_rec['moved_bytes']=effective_bytes
                if session:
                    session.measure.pop("allocation",None)
                    session.measure.pop("resumed",None)
                if "matched" in audit:
                    mapping={k:audit[k] for k in ("before","after","matched","checked")}
                    move_rec["allocation"]=mapping
                    stats["verified_clusters"]+=mapping["matched"]
                    stats["fragments_before"]+=mapping["before"]
                    stats["fragments_after"]+=mapping["after"]
                    if mapping["after"]>mapping["before"]:
                        stats["more_fragments"]=stats.get("more_fragments",0)+1
                        emit(_tr(lang,"[NTFS] Více fragmentů","[NTFS] More fragments")+f" · {clean_p}\n","warn")
                    if session:session.measure["allocation"]=mapping
                    emit(f"[NTFS] {mapping['matched']}/{mapping['checked']} · {mapping['before']} → {mapping['after']} · {clean_p}\n","info")
                move_rec['identity']=snapshot
                move_rec['selective']=move_spans is not None
                if session:
                    if previous:session.measure["resumed"]=True
                    session.complete(move_rec)
                write_jsonl_record(move_rec)

                csv_status = "refreshed" if (sha_verified or not verify_move_sha) else f"refreshed_{sha_status}"
                if pt_id is not None:
                    self._patch_graph_point(pt_id, {
                        "after_avg": after_avg,
                        "status": "refreshed",
                        "engine": "NTFS Move",
                    })
                    write_csv_row(
                        pt_id, cum_gib, size_mib,
                        before_avg, before_p5, after_avg, csv_status, "NTFS Move", clean_p,
                    )
                elif after_avg is not None:
                    pid = alloc_pt_id()
                    self._add_graph_point({
                        "id": pid,
                        "path": clean_p,
                        "size_mib": size_mib,
                        "cum_gib": cum_gib,
                        "avg": None,
                        "p5": None,
                        "after_avg": after_avg,
                        "status": "refreshed",
                        "engine": "NTFS Move",
                    })
                    write_csv_row(
                        pid, cum_gib, size_mib,
                        None, None, after_avg, csv_status, "NTFS Move", clean_p,
                    )
                else:
                    pid = alloc_pt_id()
                    write_csv_row(
                        pid, cum_gib, size_mib,
                        None, None, None, csv_status, "NTFS Move", clean_p,
                    )
                file_csv_written = True

                if before_avg is not None and after_avg is not None:
                    speed_txt = f"{before_avg:5.0f} -> {after_avg:5.0f} MB/s"
                elif after_avg is not None:
                    speed_txt = _tr(lang, f"po přesunu {after_avg:5.0f} MB/s", f"after move {after_avg:5.0f} MB/s")
                else:
                    speed_txt = _tr(lang, f"přesunuto {moved_bytes / (1024 * 1024):6.1f} MiB", f"moved {moved_bytes / (1024 * 1024):6.1f} MiB")

                emit(
                    f"[NTFS MOVE{trig_suffix}] {speed_txt} ({sha_note}) | {size_mib:7.1f} MiB | {clean_p}\n",
                    "move",
                )
                return True

            with AlignedBuffer(block_size) as buf:
                try:
                    onedrive_env_roots = get_onedrive_env_paths() if skip_onedrive or pending else set()
                    root_clean = target_path.rstrip("\\")
                    def _target_in_onedrive(path_s: str) -> bool:
                        dr, rs = os.path.splitdrive(path_s.rstrip("\\"))
                        ac = dr
                        for pt in (x for x in rs.split("\\") if x):
                            ac = f"{ac}\\{pt}" if ac else pt
                            if is_onedrive_dir(pt.lower(), ac, onedrive_env_roots):
                                return True
                        return False

                    if skip_onedrive and _target_in_onedrive(root_clean):
                        emit(
                            _tr(
                                lang,
                                f"[ONEDRIVE - PŘESKOČENO] Cílová složka '{target_path}' je OneDrive a máš zapnuté "
                                f"'Přeskočit celé OneDrive'.\n",
                                f"[ONEDRIVE - SKIPPED] Target folder '{target_path}' is inside OneDrive and "
                                f"'Skip entire OneDrive' is enabled.\n",
                            ),
                            "warn",
                        )
                        root_blocked_onedrive = True
                    else:
                        root_blocked_onedrive = False

                    seen_queue_inodes: Set[Tuple[int, int]] = set()
                    queued_cum_bytes = 0
                    scan_completed_ok = False
                    if root_blocked_onedrive:
                        work_items: Any = ()
                    elif session and cfg.get('xmode')=='VERIFY':
                        def progress12(path,n):
                            stats['scanned_files']+=1
                            stats['scanned_bytes']+=n
                            set_status(_tr(lang,'Kontrolní čtení','Verification Scan'),path,stats)
                            update_progress(force_pct=100*stats['scanned_files']/max(1,len(cfg['tasks20'])))
                        session.verified_progress12=progress12
                        session.guard12=check_thermal_guard
                        session.verify_stats=stats
                        session.recheck(cfg['tasks20'],buf,block_size)
                        if cfg['tasks20'] and json.loads(cfg['tasks20'][0]['data']).get('manual12'):
                            self._review=dict(mode='CHECK12',id=session.id,origin=json.loads(cfg['tasks20'][0]['data'])['origin'])
                        work_items=()
                    elif use_dry_queue:
                        dry_queue_started = True
                        work_items = zip(dry_run_order, dry_snapshot, strict=True)
                    else:
                        work_items = enumerate(iter_eligible_files(
                            target_path,
                            min_size_bytes,
                            skip_onedrive,
                            include_system,
                            allow_hardlinks,
                            stats,
                            self._stop_event,
                            self._pause_event,
                            unreadable_dirs=unreadable_dirs,
                            **({'verify_keys':pending} if pending else {}),
                            **({'selected_roots':session.opt['game_roots']} if session and session.opt.get('game_roots') else {}),
                        ))

                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

                    for q_pos, (item_idx, item) in enumerate(second_pass(work_items), 1):
                        if session and getattr(session,'pause_requested12',False):
                            session.pause_requested12=False
                            if not self._pause_event.is_set() and not self._stop_event.is_set():
                                self.toggle_pause()
                                set_status(_tr(lang,'Pauza · nízký přínos. Pokračovat nebo Stop.','Paused · low gain. Resume or Stop.'),'',stats)
                        check_pause_and_stop(self._stop_event, self._pause_event)

                        if session and session.opt.get('game_root') and apply_mode:
                            watch_games12(session)
                            if x_excluded(display_path(item['win_path']),session.opt):
                                raise MoveSafetyStop(GAME_VETO)
                        move_spans=None
                        if apply_mode and pending:
                            if use_dry_queue:
                                win_path, file_size, mtime_ns = str(item["win_path"]),int(item["size"]),int(item["mtime_ns"])
                            else:
                                win_path, file_size, mtime_ns = item[:3]
                            clean_path = display_path(win_path)
                            rec_pending=pending.get((_path_key(clean_path),file_size,mtime_ns))
                            if rec_pending and session:
                                try:
                                    normalized=_path_key(clean_path)
                                    denied=(os.path.normcase(clean_path)!=normalized or
                                        (use_dry_queue and _path_key(item.get('path',''))!=normalized) or
                                        (str(rec_pending.get('disk') or '').upper()!=session.disk and
                                         (rec_pending.get('disk') or not session.disk or not rec_pending.get('pre_sha') or
                                          rec_pending.get('identity')!=x_fingerprint(os.lstat(win_path)))) or
                                        x_excluded(clean_path,session.opt) or
                                        (rec_pending.get('safe') and v4_excluded(clean_path,session.opt)) or
                                        is_path_under_onedrive(clean_path,root_clean,onedrive_env_roots) or
                                        ((cfg.get('data_only4') or rec_pending.get('data_only4')) and not v4_data(clean_path,os.lstat(win_path).st_nlink)) or
                                        (use_dry_queue and item.get("identity")!=rec_pending.get("identity")) or
                                        os.path.normcase(os.path.commonpath([target_path,clean_path]))!=os.path.normcase(os.path.normpath(target_path)) or
                                        x_disk_id(resolve_volume_info(clean_path))!=session.disk)
                                except (ValueError,OSError):denied=True
                                if denied:
                                    stats["modified_skipped"]+=1
                                    stats["pending_verify"]+=1
                                    stats["pending_bytes"]+=file_size
                                    emit('[NTFS SHA] '+_tr(lang,'Kontrola odložena','Verification deferred')+' · '+clean_path+'\n','warn')
                                    continue
                            if verify_pending():
                                if not retrying:
                                    prog_files_done += 1
                                    prog_done_bytes += file_size
                                continue
                        confirmed=[]
                        identity=[]
                        if session:
                            threshold=cfg['threshold']
                            p5_threshold=threshold*.6
                        if use_dry_queue:
                            cand = item
                            win_path = str(cand["win_path"])
                            clean_path = os.path.normpath(display_path(str(cand.get("path") or win_path)))
                            expected_size = int(cand["size"])
                            expected_mtime_ns = int(cand["mtime_ns"])
                            avg_mb = cand.get("avg")
                            p5_mb = cand.get("p5")
                            cur_pt_id = None
                            file_csv_written = False
                            size_mib = expected_size / (1024 * 1024)

                            def _finish_queue_item(expected_size=expected_size) -> None:
                                nonlocal prog_done_bytes, prog_files_done
                                if not retrying:
                                    prog_done_bytes += expected_size
                                    prog_files_done += 1
                                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

                            if cfg.get('queue_volume'):
                                if (_path_key(win_path)!=_path_key(clean_path) or
                                        queue_volume(resolve_volume_info(clean_path))!=cfg['queue_volume']):
                                    raise MoveSafetyStop(_tr(lang,'Změna cílového svazku. Zopakuj Scan.','Target volume changed. Repeat Scan.'))
                                try:
                                    if os.path.normcase(os.path.commonpath([target_path,clean_path]))!=os.path.normcase(os.path.normpath(target_path)):
                                        raise ValueError()
                                except ValueError:
                                    raise MoveSafetyStop('Queue target changed') from None
                            if session:
                                if not session.before_file(clean_path,expected_size) or session.skip_low(clean_path,expected_size,expected_mtime_ns):
                                    _finish_queue_item()
                                    continue
                                session.measure=dict(cand.get('metrics',{}))
                                threshold=session.measure.get('threshold',log_thresh)
                                trig_thresh=threshold
                                trig_p5_thresh=p5_threshold=threshold*.6
                                identity=cand.get('identity',[])
                                if session.strict:
                                    try:
                                        if _path_key(win_path)!=_path_key(clean_path):raise ValueError()
                                        if os.path.normcase(os.path.commonpath([target_path,clean_path]))!=os.path.normcase(os.path.normpath(target_path)):raise ValueError()
                                        if x_disk_id(resolve_volume_info(clean_path))!=session.disk:raise ValueError()
                                        x_guard(win_path,identity)
                                        if session.opt['selective']:
                                            move_spans=x_clusters(cand.get('ranges'),expected_size,vol_ctx.cluster_size)
                                    except (ValueError,TypeError,OSError,SourceModifiedError) as err:
                                        check_media(err,clean_path)
                                        if getattr(err,'winerror',None) in (5,32,33):
                                            defer_locked(err)
                                            _finish_queue_item()
                                            continue
                                        stats['modified_skipped']+=1
                                        _finish_queue_item()
                                        continue
                            if avg_only and avg_mb is not None and avg_mb >= trig_thresh:
                                stats["skipped_avg_only"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_avg_only", "", clean_path,
                                )
                                p5_note = (_tr(lang, f", P5 {p5_mb:.0f} ignorováno", f", P5 {p5_mb:.0f} ignored")) if p5_mb is not None else ""
                                emit(
                                    _tr(
                                        lang,
                                        f"[AVG-ONLY - PŘESKOČENO] avg {avg_mb:.0f} >= {trig_thresh:.0f} MB/s"
                                        f"{p5_note} (ponecháno ve frontě) | {clean_path}\n",
                                        f"[AVG-ONLY - SKIPPED] avg {avg_mb:.0f} >= {trig_thresh:.0f} MB/s"
                                        f"{p5_note} (kept in queue) | {clean_path}\n",
                                    ),
                                    "info",
                                )
                                _finish_queue_item()
                                continue

                            if skip_onedrive and is_path_under_onedrive(clean_path, root_clean, onedrive_env_roots):
                                emit(_tr(lang, f"[ONEDRIVE - PŘESKOČENO] {clean_path}\n", f"[ONEDRIVE - SKIPPED] {clean_path}\n"), "warn")
                                _finish_queue_item()
                                continue

                            name_lower = os.path.basename(clean_path).lower()
                            if (name_lower in SKIP_FILE_NAMES or name_lower.endswith(".ssdrefresh.tmp")
                                    or _inside_refresh_backup(win_path) or _inside_refresh_backup(clean_path)):
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            try:
                                st = os.lstat(win_path)
                            except FileNotFoundError:
                                stats["skipped_missing"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_missing", "", clean_path,
                                )
                                emit(_tr(lang, f"[CHYBÍ - PŘESKOČENO] Soubor už neexistuje: {clean_path}\n", f"[MISSING - SKIPPED] File no longer exists: {clean_path}\n"), "warn")
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue
                            except OSError as e:
                                check_media(e,clean_path)
                                winerr = getattr(e, "winerror", None)
                                if winerr in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
                                    if not defer_locked(e,reading=True):stats["locked_read_skipped"] += 1
                                    emit(_tr(lang, f"[ZAMČENO - PONECHÁNO VE FRONTĚ] {clean_path} ({e})\n", f"[LOCKED - KEPT IN QUEUE] {clean_path} ({e})\n"), "warn")
                                else:
                                    stats["errors"] += 1
                                    emit(_tr(lang, f"[CHYBA STAT] {clean_path} ({e})\n", f"[STAT ERROR] {clean_path} ({e})\n"), "err")
                                _finish_queue_item()
                                continue

                            file_size = st.st_size
                            mtime_ns = st.st_mtime_ns
                            attrs = getattr(st, "st_file_attributes", 0)
                            reparse_tag = getattr(st, "st_reparse_tag", 0)
                            nlink = st.st_nlink
                            if use_dry_queue:
                                identity=cand.get("identity")
                                if not identity or identity!=x_fingerprint(st):
                                    stats["modified_skipped"] += 1
                                    emit(_tr(lang,"Změna identity nebo stará fronta. Zopakuj Scan. ","Identity changed or old queue. Scan again. ")+clean_path+"\n","warn")
                                    _finish_queue_item()
                                    continue
                            size_mib = file_size / (1024 * 1024)

                            if file_size != expected_size or mtime_ns != expected_mtime_ns:
                                stats["modified_skipped"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_modified", "", clean_path,
                                )
                                emit(
                                    _tr(
                                        lang,
                                        f"[ZMĚNĚNO OD DRY-RUN - PŘESKOČENO] {clean_path} "
                                        f"(jiná velikost nebo mtime)\n",
                                        f"[MODIFIED SINCE DRY-RUN - SKIPPED] {clean_path} "
                                        f"(size or mtime changed)\n",
                                    ),
                                    "warn",
                                )
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            if is_cloud_entry(attrs, reparse_tag):
                                stats["cloud_apply_skipped"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_cloud", "", clean_path,
                                )
                                emit(_tr(lang, f"[CLOUD-SYNC - PŘESKOČENO] {clean_path}\n", f"[CLOUD-SYNC - SKIPPED] {clean_path}\n"), "warn")
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            if file_size == 0 or (attrs & UNSUPPORTED_ATTR_MASK) or (attrs & FILE_ATTRIBUTE_REPARSE_POINT):
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_unsupported", "", clean_path,
                                )
                                emit(_tr(lang, f"[NEPODPOROVÁNO - PŘESKOČENO] {clean_path}\n", f"[UNSUPPORTED - SKIPPED] {clean_path}\n"), "warn")
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            if nlink > 1:
                                if not allow_hardlinks:
                                    row_id = alloc_pt_id()
                                    write_csv_row(
                                        row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                        avg_mb, p5_mb, None, "skipped_hardlink", "", clean_path,
                                    )
                                    emit(_tr(lang, f"[HARDLINK - PŘESKOČENO V1] {clean_path} (ponecháno pro hybrid/move)\n", f"[HARDLINK - SKIPPED V1] {clean_path} (kept for hybrid/move)\n"), "warn")
                                    _finish_queue_item()
                                    continue
                                if st.st_ino:
                                    ino_key = (st.st_dev, st.st_ino)
                                    if not retrying and ino_key in seen_queue_inodes:
                                        stats["hardlink_dedup"] += 1
                                        done_dry_indices.add(item_idx)
                                        _finish_queue_item()
                                        continue
                                    seen_queue_inodes.add(ino_key)

                            if not ignore_log:
                                key = (_path_key(clean_path), file_size, mtime_ns)
                                if key in done_set:
                                    stats["log_skipped"] += 1
                                    done_dry_indices.add(item_idx)
                                    _finish_queue_item()
                                    continue

                            queued_cum_bytes += file_size
                            cum_gib = queued_cum_bytes / (1024 ** 3)
                            prefer_move = route_move12(method,nlink,clean_path,cfg.get('write_policy'))
                            now = time.perf_counter()
                            if now - last_ui_push >= 0.12:
                                set_status(
                                    _tr(lang, f"Obnovuji z fronty DRY-RUN ({q_pos}/{len(dry_snapshot)})...", f"Refreshing from DRY-RUN queue ({q_pos}/{len(dry_snapshot)})..."),
                                    clean_path,
                                    stats,
                                )
                                last_ui_push = now

                            stats["cold_files"] += 1
                            stats["cold_bytes"] += file_size
                            cur_pt_id = alloc_pt_id()
                            self._add_graph_point({
                                "id": cur_pt_id,
                                "path": clean_path,
                                "size_mib": size_mib,
                                "cum_gib": cum_gib,
                                "avg": avg_mb,
                                "p5": p5_mb,
                                "after_avg": None,
                                "status": "cold",
                                "engine": "",
                            })
                        else:
                            win_path, file_size, mtime_ns, attrs, reparse_tag, nlink = item
                            clean_path = display_path(win_path)

                            if route_move12(method,nlink,clean_path,cfg.get('write_policy')):
                                try:
                                    live = os.lstat(win_path)
                                    identity=x_fingerprint(live)
                                    if (live.st_size,live.st_mtime_ns) != (file_size,mtime_ns) and not full_refresh:
                                        x_guard(win_path,identity)
                                        if live.st_size < min_size_bytes or not live.st_size:
                                            continue
                                        file_size,mtime_ns = live.st_size,live.st_mtime_ns
                                        nlink = live.st_nlink
                                        attrs = live.st_file_attributes
                                        emit(_tr(lang,"[NTFS] Nové měření","[NTFS] Remeasuring")+f" · {clean_path}\n","info")
                                except SourceModifiedError:
                                    stats["modified_skipped"] += 1
                                    continue
                                except OSError as err:
                                    check_media(err,clean_path)
                                    if not defer_locked(err,reading=True):
                                        if not strict_move or getattr(err,'winerror',None)!=5:stats["errors"] += 1
                                        emit(f"[NTFS] {clean_path} · {err}\n","warn")
                                    continue
                            if session:
                                if (not age_allowed(session.start,mtime_ns,session.opt.get('min_age',0)) or not session.before_file(clean_path,file_size) or session.skip_low(clean_path,file_size,mtime_ns)):
                                    scan_skip(stats,'filter',file_size)
                                    prog_files_done+=1
                                    prog_done_bytes+=file_size
                                    continue
                                threshold=trig_thresh=session.limit(file_size)
                                trig_p5_thresh=p5_threshold=threshold*.6
                                if session.strict:
                                    try:identity=x_fingerprint(os.lstat(win_path))
                                    except OSError as err:
                                        check_media(err,clean_path)
                                        stats['errors']+=1
                                        unreadable_dirs.append(clean_path)
                                        emit(f"[Stat] {clean_path} · {err}\n","err")
                                        continue
                            if apply_mode and not identity:
                                try:identity=x_fingerprint(os.lstat(win_path))
                                except OSError as err:
                                    check_media(err,clean_path)
                                    stats['errors']+=1
                                    unreadable_dirs.append(clean_path)
                                    emit(f"[Stat] {clean_path} · {err}\n","err")
                                    continue
                            if apply_mode and not ignore_log:
                                key = (_path_key(clean_path), file_size, mtime_ns)
                                if key in done_set:
                                    stats["log_skipped"] += 1
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                            now = time.perf_counter()
                            if now - last_ui_push >= 0.12:
                                set_status(_tr(lang, "Skenuji a měřím..." if not full_refresh else "Zpracovávám soubory...", "Scanning & measuring..." if not full_refresh else "Processing files..."), clean_path, stats)
                                last_ui_push = now

                            prefer_move = route_move12(method,nlink,clean_path,cfg.get('write_policy'))
                            avg_mb = None
                            p5_mb = None
                            cur_pt_id = None
                            file_csv_written = False
                            size_mib = file_size / (1024 * 1024)

                            if full_refresh:
                                stats["scanned_files"] += 1
                                stats["scanned_bytes"] += file_size
                                stats["cold_files"] += 1
                                stats["cold_bytes"] += file_size
                                cum_gib = stats["scanned_bytes"] / (1024 ** 3)
                                if not apply_mode:
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue
                            else:
                                try:
                                    if not apply_mode:
                                        check_thermal_guard(clean_path)
                                    if not apply_mode and not identity:
                                        identity=x_fingerprint(os.lstat(win_path))
                                    if session:
                                        session.start_capture()
                                        session.scan_id=identity
                                    avg_mb, p5_mb, slowest_off, read_bytes, analysis_sha = scan_file_blocks(
                                        win_path, buf, block_size, self._stop_event, self._pause_event,
                                        use_backup_semantics=use_backup_semantics,
                                        compute_sha=bool(cfg.get("full4")),
                                        file_size_hint=file_size,
                                        progress_cb=make_file_cb(file_size,clean_path),
                                        lang=lang,scan_identity=identity,
                                    )
                                    if not apply_mode:x_guard(win_path,identity)
                                except SourceModifiedError:
                                    stats["modified_skipped"]+=1
                                    prog_done_bytes+=file_size
                                    prog_files_done+=1
                                    continue
                                except StopRequested:
                                    raise
                                except OSError as e:
                                    scan_skip(stats,'locked',file_size)
                                    check_media(e,clean_path)
                                    winerr = getattr(e, "winerror", None)
                                    if winerr in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
                                        deferred=defer_locked(e,reading=True)
                                        if not deferred:stats["locked_read_skipped"] += 1
                                    else:
                                        stats["errors"] += 1
                                        emit(_tr(lang, f"[CHYBA ČTENÍ] {clean_path} ({e})\n", f"[READ ERROR] {clean_path} ({e})\n"), "err")
                                        if session and session.ext:
                                            offset=sum(n for _,n,_ in session.blocks)
                                            failure=[(offset,min(block_size,file_size-offset),0)]
                                            session.measure={'regions':region_details(failure,session.ext,session.cs,session.capacity,threshold)}
                                            session.save(clean_path,file_size,mtime_ns,None,None,None,'read_error')
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                                if strict_move and read_bytes != file_size:
                                    raise MoveSafetyStop(_tr(lang,"Neúplné čtení. Zopakuj Scan. ","Incomplete read. Scan again. ")+clean_path)
                                if read_bytes == 0:
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                                if session:
                                    session.capture=False
                                    limit=threshold if avg_mb<threshold else p5_threshold
                                    if session.opt['selective'] and (avg_mb<threshold or (not avg_only and p5_mb<p5_threshold)):
                                        try:confirmed=x_verified_ranges(session,win_path,buf,block_size,limit)
                                        except (OSError,SourceModifiedError) as err:
                                            check_media(err,clean_path)
                                            modified=isinstance(err,SourceModifiedError)
                                            stats['modified_skipped' if modified else 'errors']+=1
                                            if session.strict:unreadable_dirs.append(clean_path)
                                            emit(f"[Retest] {clean_path} · {err}\n","warn" if modified else "err")
                                            write_csv_row(alloc_pt_id(),cum_gib,size_mib,avg_mb,p5_mb,None,
                                                          "retest_changed" if modified else "retest_error","",clean_path)
                                            prog_done_bytes+=read_bytes
                                            prog_files_done+=1
                                            update_progress(in_flight_bytes=0,cur_file_pct=None,cur_phase="")
                                            continue
                                    if not cfg.get('full4') or cfg.get('measure4'):
                                        session.result(clean_path,file_size,mtime_ns,avg_mb,p5_mb,threshold,bool(confirmed),confirmed)






                                stats["scanned_files"] += 1
                                stats["scanned_bytes"] += read_bytes
                                cum_gib = stats["scanned_bytes"] / (1024 ** 3)
                                size_mib = read_bytes / (1024 * 1024)
                                if cfg.get('full4'):
                                    if apply_mode or not session or not session.opt['safe'] or not analysis_sha or read_bytes!=file_size:
                                        raise MoveSafetyStop('V4 Full / SHA-256')
                                    pid=alloc_pt_id()
                                    if cfg.get('measure4'):
                                        self._add_graph_point(dict(id=pid,path=clean_path,size_mib=size_mib,cum_gib=cum_gib,
                                                                   avg=avg_mb,p5=p5_mb,after_avg=None,status='ok',engine='V4 Full'))
                                    else:avg_mb=p5_mb=None
                                    dry_candidates.append(dict(identity=identity,scan_ns=time.time_ns(),ranges=[],
                                        metrics=dict(analysis_sha=analysis_sha,threshold=threshold),path=clean_path,
                                        win_path=win_path,size=file_size,mtime_ns=mtime_ns,avg=avg_mb,p5=p5_mb,trigger='V4 Full',enabled=True))
                                    write_csv_row(pid,cum_gib,size_mib,avg_mb,p5_mb,None,'eligible','V4 Full',clean_path)
                                    prog_done_bytes+=read_bytes
                                    prog_files_done+=1
                                    update_progress()
                                    continue
                                is_slow_avg = avg_mb < threshold
                                is_slow_p5 = (not avg_only) and (p5_mb < p5_threshold)

                                cur_pt_id = alloc_pt_id()

                                if not (is_slow_avg or is_slow_p5):
                                    record_slowest({
                                        "path": clean_path, "p5": p5_mb, "avg": avg_mb, "size_mib": size_mib
                                    })
                                    self._add_graph_point({
                                        "id": cur_pt_id,
                                        "path": clean_path,
                                        "size_mib": size_mib,
                                        "cum_gib": cum_gib,
                                        "avg": avg_mb,
                                        "p5": p5_mb,
                                        "after_avg": None,
                                        "status": "ok",
                                        "engine": "",
                                    })
                                    write_csv_row(
                                        cur_pt_id, cum_gib, size_mib,
                                        avg_mb, p5_mb, None, "ok", "", clean_path,
                                    )
                                    prog_done_bytes += read_bytes
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                                if session and session.opt['selective'] and not confirmed:
                                    stats['jitter_files']+=1
                                    stats['jitter_bytes']+=read_bytes
                                    self._add_graph_point(dict(id=cur_pt_id,path=clean_path,size_mib=size_mib,cum_gib=cum_gib,avg=avg_mb,p5=p5_mb,after_avg=None,status='jitter',engine=''))
                                    write_csv_row(cur_pt_id,cum_gib,size_mib,avg_mb,p5_mb,None,'jitter','',clean_path)
                                    prog_done_bytes+=read_bytes
                                    prog_files_done+=1
                                    update_progress(in_flight_bytes=0,cur_file_pct=None,cur_phase='')
                                    continue
                                if session and session.opt['selective'] and confirmed:
                                    confirm_tag='Selective · confirmed'
                                elif no_jitter:
                                    confirm_tag = "bez jitter filtru"
                                elif is_slow_avg:
                                    try:
                                        retest_mb = confirm_slow_zone(
                                            win_path, slowest_off, buf, block_size,
                                            use_backup_semantics=use_backup_semantics,
                                        )
                                    except SourceModifiedError:
                                        stats['modified_skipped']+=1
                                        prog_done_bytes+=read_bytes
                                        prog_files_done+=1
                                        continue
                                    except OSError as e:
                                        check_media(e,clean_path)
                                        stats["errors"] += 1
                                        emit(_tr(lang, f"[CHYBA RETEST] {clean_path} ({e})\n", f"[RETEST ERROR] {clean_path} ({e})\n"), "err")
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue

                                    is_jitter_hit = False
                                    if retest_mb >= threshold:
                                        full_retest_limit = max(64 * 1024 * 1024, block_size * 2)
                                        if read_bytes <= full_retest_limit:
                                            try:
                                                avg2, p5_2, _, retested_bytes, _ = scan_file_blocks(
                                                    win_path, buf, block_size, self._stop_event, self._pause_event,
                                                    use_backup_semantics=use_backup_semantics,
                                                    compute_sha=False,file_size_hint=file_size,
                                                    progress_cb=make_file_cb(file_size,clean_path),
                                                )
                                                if strict_move and retested_bytes!=file_size:raise MoveSafetyStop('Incomplete retest · '+clean_path)
                                                if avg2 >= threshold and (avg_only or p5_2 >= p5_threshold):
                                                    is_jitter_hit = True
                                                    retest_mb = avg2
                                                else:
                                                    avg_mb, p5_mb = avg2, p5_2
                                            except StopRequested:
                                                raise
                                            except OSError as err:
                                                check_media(err,clean_path)
                                                if session and session.strict:
                                                    raise MoveSafetyStop(_tr(lang,'Neúspěšný retest','Retest failed')+' · '+clean_path+' · '+str(err)) from err
                                                pass
                                        else:
                                            max_aligned_off = ((max(0, read_bytes - block_size)) // block_size) * block_size
                                            cand_offsets = []
                                            for frac in (0.25, 0.75, 0.50, 0.0, 1.0):
                                                off_c = int((read_bytes * frac) // block_size) * block_size
                                                off_c = min(off_c, max_aligned_off)
                                                if off_c != slowest_off and off_c not in cand_offsets:
                                                    cand_offsets.append(off_c)
                                                if len(cand_offsets) >= 2:
                                                    break
                                            probe_speeds = [retest_mb]
                                            changed_probe=False
                                            all_fast = bool(cand_offsets)
                                            for p_off in cand_offsets:
                                                check_pause_and_stop(self._stop_event, self._pause_event)
                                                try:
                                                    sp = confirm_slow_zone(
                                                        win_path, p_off, buf, block_size,
                                                        use_backup_semantics=use_backup_semantics,
                                                    )
                                                    probe_speeds.append(sp)
                                                    if sp < threshold:
                                                        all_fast = False
                                                        break
                                                except SourceModifiedError:
                                                    changed_probe=True
                                                    break
                                                except OSError as err:
                                                    check_media(err,clean_path)
                                                    if session and session.strict:
                                                        raise MoveSafetyStop(_tr(lang,'Neúspěšný retest','Retest failed')+' · '+clean_path+' · '+str(err)) from err
                                                    all_fast = False
                                                    break
                                            if changed_probe:
                                                stats['modified_skipped']+=1
                                                prog_done_bytes+=read_bytes
                                                prog_files_done+=1
                                                continue
                                            if all_fast:
                                                is_jitter_hit = True
                                                retest_mb = min(probe_speeds)

                                    if is_jitter_hit:
                                        stats["jitter_files"] += 1
                                        stats["jitter_bytes"] += read_bytes
                                        self._add_graph_point({
                                            "id": cur_pt_id,
                                            "path": clean_path,
                                            "size_mib": size_mib,
                                            "cum_gib": cum_gib,
                                            "avg": avg_mb,
                                            "p5": p5_mb,
                                            "after_avg": None,
                                            "status": "jitter",
                                            "engine": "",
                                        })
                                        write_csv_row(
                                            cur_pt_id, cum_gib, size_mib,
                                            avg_mb, p5_mb, None, "jitter", "", clean_path,
                                        )
                                        emit(
                                            _tr(
                                                lang,
                                                f"[JITTER - PŘESKOČENO] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                                f"[JITTER - SKIPPED] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                            ),
                                            "jitter",
                                        )
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue
                                    confirm_tag = _tr(lang, f"avg pod prahem, retest {retest_mb:.0f} MB/s", f"avg below threshold, retest {retest_mb:.0f} MB/s")
                                else:
                                    try:
                                        retest_mb = confirm_slow_zone(
                                            win_path, slowest_off, buf, block_size,
                                            use_backup_semantics=use_backup_semantics,
                                        )
                                    except SourceModifiedError:
                                        stats['modified_skipped']+=1
                                        prog_done_bytes+=read_bytes
                                        prog_files_done+=1
                                        continue
                                    except OSError as e:
                                        check_media(e,clean_path)
                                        stats["errors"] += 1
                                        emit(_tr(lang, f"[CHYBA RETEST] {clean_path} ({e})\n", f"[RETEST ERROR] {clean_path} ({e})\n"), "err")
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue

                                    if retest_mb >= p5_threshold:
                                        stats["jitter_files"] += 1
                                        stats["jitter_bytes"] += read_bytes
                                        self._add_graph_point({
                                            "id": cur_pt_id,
                                            "path": clean_path,
                                            "size_mib": size_mib,
                                            "cum_gib": cum_gib,
                                            "avg": avg_mb,
                                            "p5": p5_mb,
                                            "after_avg": None,
                                            "status": "jitter",
                                            "engine": "",
                                        })
                                        write_csv_row(
                                            cur_pt_id, cum_gib, size_mib,
                                            avg_mb, p5_mb, None, "jitter", "", clean_path,
                                        )
                                        emit(
                                            _tr(
                                                lang,
                                                f"[JITTER - PŘESKOČENO] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                                f"[JITTER - SKIPPED] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                            ),
                                            "jitter",
                                        )
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue
                                    confirm_tag = f"retest {retest_mb:.0f} MB/s"

                                if session and not no_jitter and not session.measure.get('repeat'):
                                    session.data['repeat12']=session.data.get('repeat12',0)+1
                                    session.measure['repeat']=True
                                    session.measure['score']=min(100,session.measure['score']+10)
                                    session.db.execute('update files set score=?,extra=? where id=last_insert_rowid() and run=?',(session.measure['score'],x_json(session.measure),session.id))
                                record_slowest({
                                    "path": clean_path, "p5": p5_mb, "avg": avg_mb, "size_mib": size_mib
                                })
                                stats["cold_files"] += 1
                                stats["cold_bytes"] += read_bytes
                                self._add_graph_point({
                                    "id": cur_pt_id,
                                    "path": clean_path,
                                    "size_mib": size_mib,
                                    "cum_gib": cum_gib,
                                    "avg": avg_mb,
                                    "p5": p5_mb,
                                    "after_avg": None,
                                    "status": "cold",
                                    "engine": "",
                                })

                                if not apply_mode:
                                    dry_trig_lbl, dry_trig_short = format_trigger_tag(
                                        avg_mb, p5_mb, threshold, p5_threshold, False, avg_only
                                    )
                                    dry_candidates.append({
                                         "identity":identity,"scan_ns":time.time_ns(),"ranges":confirmed,"metrics":{k:v for k,v in session.measure.items() if k!="detail12"} if session else {},
                                        "path": clean_path,
                                        "win_path": win_path,
                                        "size": file_size,
                                        "mtime_ns": mtime_ns,
                                        "avg": avg_mb,
                                        "p5": p5_mb,
                                        "trigger": dry_trig_short,
                                        "enabled": True,
                                    })
                                    write_csv_row(
                                        cur_pt_id, cum_gib, size_mib,
                                        avg_mb, p5_mb, None, "cold", "", clean_path,
                                    )
                                    preset = 'V4' if cfg.get('x20',{}).get('safe') else {'replace':'V1','hybrid':'V2','move':'V3'}.get(method,'')
                                    eng_hint = preset + (' NTFS Move' if prefer_move else ' Replace')
                                    trig_part = f" | {dry_trig_lbl}" if dry_trig_lbl else ""
                                    emit(
                                        _tr(
                                            lang,
                                            f"[STUDENÝ | {eng_hint}{trig_part}] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                            f"({confirm_tag}) | {size_mib:7.1f} MiB | {clean_path}\n",
                                            f"[COLD | {eng_hint}{trig_part}] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                            f"({confirm_tag}) | {size_mib:7.1f} MiB | {clean_path}\n",
                                        ),
                                        "cold",
                                    )
                                    set_status(_tr(lang, "Nalezen studený soubor", "Cold file found"), clean_path, stats)
                                    prog_done_bytes += read_bytes
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                        if cfg.get('data_only4') and not v4_data(clean_path,nlink):
                            stats['deferred4']=stats.get('deferred4',0)+1
                            prog_done_bytes+=file_size
                            prog_files_done+=1
                            continue
                        # --- APPLY větev ---
                        if hybrid and prefer_move and vol_ctx is None:
                            stats["waiting_move"] += 1
                            stats["waiting_bytes"] += file_size
                            write_csv_row(cur_pt_id or alloc_pt_id(),cum_gib,size_mib,avg_mb,p5_mb,None,"waiting_move","V2",clean_path)
                            emit(f"[V2 / Move] {clean_path} · "+_tr(lang,"čeká na Move","waiting for Move")+"\n","warn")
                            prog_done_bytes += file_size
                            prog_files_done += 1
                            continue
                        check_thermal_guard(clean_path)
                        apply_file_cb = make_file_cb(file_size,clean_path)
                        trig_lbl, trig_short = format_trigger_tag(
                            avg_mb, p5_mb, trig_thresh, trig_p5_thresh, full_refresh, avg_only
                        )
                        trig_suffix = f" | {trig_lbl}" if trig_lbl else ""

                        if is_cloud_entry(attrs, reparse_tag):
                            stats["cloud_apply_skipped"] += 1
                            row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                            write_csv_row(
                                row_id, cum_gib, size_mib,
                                avg_mb, p5_mb, None, "skipped_cloud", "", clean_path,
                            )
                            emit(_tr(lang, f"[CLOUD-SYNC - PŘESKOČENO] {clean_path}\n", f"[CLOUD-SYNC - SKIPPED] {clean_path}\n"), "warn")
                            if use_dry_queue:
                                done_dry_indices.add(item_idx)
                            prog_done_bytes += file_size
                            prog_files_done += 1
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                            continue

                        if not prefer_move and nlink > 1:
                            row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                            write_csv_row(
                                row_id, cum_gib, size_mib,
                                avg_mb, p5_mb, None, "skipped_hardlink", "", clean_path,
                            )
                            emit(_tr(lang, f"[HARDLINK - PŘESKOČENO V1] {clean_path}\n", f"[HARDLINK - SKIPPED V1] {clean_path}\n"), "warn")
                            prog_done_bytes += file_size
                            prog_files_done += 1
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                            continue

                        remaining_tbw = max_write_bytes - stats["refreshed_bytes"]
                        if prefer_move and vol_ctx is not None:
                            _cl_sz = max(1, int(getattr(vol_ctx, "cluster_size", 4096) or 4096))
                            need_tbw_bytes = ((file_size + _cl_sz - 1) // _cl_sz) * _cl_sz
                        else:
                            need_tbw_bytes = file_size
                        if move_spans is not None:
                            need_tbw_bytes=sum(b-a for a,b in move_spans)*vol_ctx.cluster_size
                        resume=partial.get((_path_key(clean_path),file_size,mtime_ns))
                        if resume and prefer_move and vol_ctx is not None:
                            # Exact budget is enforced against fresh extents under the lock.
                            need_tbw_bytes=0
                        if need_tbw_bytes > remaining_tbw:
                            if need_tbw_bytes > max_write_bytes:
                                stats["tbw_oversized_skipped"] += 1
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "skipped_tbw_oversized", "", clean_path,
                                )
                                emit(
                                    _tr(
                                        lang,
                                        f"[TBW LIMIT - MOC VELKÝ] {file_size / (1024**3):.2f} GiB > "
                                        f"limit {cfg['max_write_gb']:.1f} GiB (přeskakuji) | {clean_path}\n",
                                        f"[TBW LIMIT - TOO LARGE] {file_size / (1024**3):.2f} GiB > "
                                        f"limit {cfg['max_write_gb']:.1f} GiB (skipping) | {clean_path}\n",
                                    ),
                                    "warn",
                                )
                                prog_done_bytes += file_size
                                prog_files_done += 1
                                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                continue

                            tbw_limit_reached = True
                            stats["tbw_skipped"] += 1
                            row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                            write_csv_row(
                                row_id, cum_gib, size_mib,
                                avg_mb, p5_mb, None, "skipped_tbw", "", clean_path,
                            )
                            min_useful_rem = max(min_size_bytes, 16 * 1024 * 1024)
                            if remaining_tbw < min_useful_rem:
                                emit(
                                    _tr(
                                        lang,
                                        f"\n[TBW LIMIT] Dosažen limit {cfg['max_write_gb']:.1f} GiB "
                                        f"(zbývá {remaining_tbw / (1024**2):.0f} MiB). Přerušuji další zápisy.\n",
                                        f"\n[TBW LIMIT] Reached limit {cfg['max_write_gb']:.1f} GiB "
                                        f"({remaining_tbw / (1024**2):.0f} MiB left). Stopping further writes.\n",
                                    ),
                                    "warn",
                                )
                                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                break
                            emit(
                                _tr(
                                    lang,
                                    f"[TBW LIMIT - PŘESKOČENO] {file_size / (1024**3):.2f} GiB se nevejde "
                                    f"do zbývajících {remaining_tbw / (1024**3):.2f} GiB | {clean_path}\n",
                                    f"[TBW LIMIT - SKIPPED] {file_size / (1024**3):.2f} GiB does not fit "
                                    f"in remaining {remaining_tbw / (1024**3):.2f} GiB | {clean_path}\n",
                                ),
                                "warn",
                            )
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                            continue

                        item_accounted = False
                        attempt_started=False
                        try:
                            did_write = False
                            move_started = False
                            errors_before_apply = stats["errors"]
                            if session:watch_games12(session)
                            if session:
                                session.begin(clean_path,'move' if prefer_move else 'replace',file_size,mtime_ns)
                                attempt_started=True
                            if prefer_move:
                                did_write = guarded_move(
                                    win_path, clean_path, file_size, mtime_ns, avg_mb, p5_mb, cur_pt_id, cum_gib,
                                    progress_cb=apply_file_cb,
                                )
                                if use_dry_queue and stats["errors"] == errors_before_apply and did_write:
                                    done_dry_indices.add(item_idx)
                            else:
                                set_status(_tr(lang, "Přepisuji + SHA-256 (V1)", "Rewriting + SHA-256 (V1)"), clean_path, stats)
                                written_acc = [0]
                                rep_chunk_acc = [0]
                                replace_succeeded = False
                                after_mb = 0.0
                                sha_hex = ""
                                rec_warn = None
                                try:
                                    # Account copied bytes in ONE finally block covering every exit path
                                    # (success, ReplaceConflictError, SourceModifiedError, OSError, RuntimeError, StopRequested).
                                    try:
                                        if cfg.get('queue_volume') and queue_volume(resolve_volume_info(clean_path))!=cfg['queue_volume']:
                                            raise MoveSafetyStop('Volume ID')
                                        after_mb, sha_hex, rec_warn = refresh_single_file_replace(
                                            win_path,
                                            file_size,
                                            attrs,
                                            buf,
                                            block_size,
                                            self._stop_event,
                                            self._pause_event,
                                            use_backup_semantics=use_backup_semantics,
                                            progress_cb=apply_file_cb,
                                            lang=lang,
                                            fs_type=cfg.get("fs_type", ""),
                                            expected_mtime_ns=mtime_ns,
                                            expected_identity=identity,
                                            written_out=written_acc,
                                            write_policy=cfg.get('write_policy'),
                                            chunk_cb=make_write_chunk_cb(clean_path, rep_chunk_acc),
                                        )
                                        replace_succeeded = True
                                    finally:
                                        acct_b = file_size if replace_succeeded else written_acc[0]
                                        if acct_b > 0:
                                            stats["refreshed_bytes"] += acct_b
                                            bytes_since_cooldown += max(0, acct_b - rep_chunk_acc[0])
                                except (OSError, RuntimeError, StopRequested) as e:
                                    if isinstance(e, StopRequested):
                                        raise
                                    can_fallback = (
                                        method == "hybrid"
                                        and cfg.get("hybrid_fallback",True)
                                        and vol_ctx is not None
                                        and (
                                            getattr(e, "winerror", None)
                                            in (
                                                ERROR_ACCESS_DENIED,
                                                ERROR_SHARING_VIOLATION,
                                                ERROR_LOCK_VIOLATION,
                                                ERROR_INVALID_NAME,
                                                ERROR_FILENAME_EXCED_RANGE,
                                            )
                                            or isinstance(e, InsufficientSpaceError)
                                        )
                                    )
                                    if can_fallback:
                                        cl_sz = max(1, int(getattr(vol_ctx, "cluster_size", 4096) or 4096))
                                        move_need_bytes = ((file_size + cl_sz - 1) // cl_sz) * cl_sz
                                        remaining_tbw_fb = max_write_bytes - stats["refreshed_bytes"]
                                        if move_need_bytes > remaining_tbw_fb:
                                            tbw_limit_reached = True
                                            stats["tbw_skipped"] += 1
                                            emit(
                                                _tr(
                                                    lang,
                                                    f"[TBW LIMIT - FALLBACK PŘESKOČEN] {move_need_bytes / (1024**3):.2f} GiB pro NTFS Move se nevejde do zbývajících {max(0, remaining_tbw_fb) / (1024**3):.2f} GiB (ponecháno ve frontě) | {clean_path}\n",
                                                    f"[TBW LIMIT - FALLBACK SKIPPED] {move_need_bytes / (1024**3):.2f} GiB for NTFS Move does not fit in remaining {max(0, remaining_tbw_fb) / (1024**3):.2f} GiB (kept in queue) | {clean_path}\n",
                                                ),
                                                "warn",
                                            )
                                            did_write = False
                                        else:
                                            did_write = guarded_move(
                                                win_path, clean_path, file_size, mtime_ns, avg_mb, p5_mb, cur_pt_id, cum_gib,
                                                progress_cb=apply_file_cb,
                                            )
                                            if use_dry_queue and stats["errors"] == errors_before_apply and did_write:
                                                done_dry_indices.add(item_idx)
                                    else:
                                        raise

                                if replace_succeeded:
                                    stats["refreshed_files"] += 1
                                    stats["replaced_files"] += 1
                                    stats["replace_bytes"] += file_size
                                    did_write = True
                                    if use_dry_queue:
                                        done_dry_indices.add(item_idx)
                                    if rec_warn:
                                        stats["recovered_replace_warnings"] += 1

                                    log_rec: Dict[str, Any] = {
                                        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                                        "status": "refreshed",
                                        "engine": "replace_v1",
                                        "path": clean_path,
                                        "size": file_size,
                                        "mtime_ns": mtime_ns,
                                        "before_avg": round(avg_mb, 1) if avg_mb is not None else None,
                                        "before_p5": round(p5_mb, 1) if p5_mb is not None else None,
                                        "after_avg": round(after_mb, 1),
                                        "sha256": sha_hex,
                                        "sha_verified": True,
                                        "sha_status": "ok",
                                    }
                                    if rec_warn:
                                        log_rec["warning"] = rec_warn
                                    if trig_short:
                                        log_rec["trigger"] = trig_short
                                    if session:session.complete(log_rec)
                                    write_jsonl_record(log_rec)

                                    replace_csv_status = "refreshed_recovered" if rec_warn else "refreshed"
                                    eng_label = "V1 Replace (recovery)" if rec_warn else "V1 Replace"
                                    if cur_pt_id is not None:
                                        self._patch_graph_point(cur_pt_id, {
                                            "after_avg": after_mb,
                                            "status": "refreshed",
                                            "engine": eng_label,
                                        })
                                        write_csv_row(
                                            cur_pt_id, cum_gib, size_mib,
                                            avg_mb, p5_mb, after_mb, replace_csv_status, "V1 Replace", clean_path,
                                        )
                                    else:
                                        pid = alloc_pt_id()
                                        self._add_graph_point({
                                            "id": pid,
                                            "path": clean_path,
                                            "size_mib": size_mib,
                                            "cum_gib": cum_gib,
                                            "avg": None,
                                            "p5": None,
                                            "after_avg": after_mb,
                                            "status": "refreshed",
                                            "engine": eng_label,
                                        })
                                        write_csv_row(
                                            pid, cum_gib, size_mib,
                                            None, None, after_mb, replace_csv_status, "V1 Replace", clean_path,
                                        )
                                    file_csv_written = True

                                    before_str = f"{avg_mb:5.0f}" if avg_mb is not None else " Full"
                                    if rec_warn:
                                        emit(
                                            _tr(
                                                lang,
                                                f"[VAROVÁNÍ OBNOVY V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {rec_warn} | {clean_path}\n",
                                                f"[REFRESH WARNING V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {rec_warn} | {clean_path}\n",
                                            ),
                                            "warn",
                                        )
                                    else:
                                        emit(
                                            _tr(
                                                lang,
                                                f"[OBNOVENO V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {clean_path}\n",
                                                f"[REFRESHED V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {clean_path}\n",
                                            ),
                                            "ok",
                                        )
                            if did_write and retrying:
                                stats["retry_success"] += 1
                                stats["retry_bytes"] += file_size
                            if did_write and bytes_since_cooldown >= COOLDOWN_BYTES:
                                run_slc_pause_and_thermal(clean_path)
                            item_accounted = True

                        except StopRequested:
                            item_accounted = False
                            raise
                        except ReplaceConflictError as e:
                            stats["errors"] += 1
                            if cur_pt_id is not None:
                                self._patch_graph_point(cur_pt_id, {"status": "error", "engine": _tr(lang, "Konflikt zálohy", "Backup conflict")})
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "conflict_post_replace", "V1 Replace", clean_path,
                                )
                            emit(_tr(lang, f"[KONFLIKT PO VÝMĚNĚ] {clean_path} ({e})\n", f"[POST-REPLACE CONFLICT] {clean_path} ({e})\n"), "err")
                        except V4Fast as e:
                            if session and session.current:
                                session.phase('COMPLETED',skipped='fast')
                                session.current=None
                            done_dry_indices.add(item_idx)
                            write_csv_row(cur_pt_id or alloc_pt_id(),cum_gib,size_mib,avg_mb,p5_mb,None,'fast_retest','V4',clean_path)
                            emit(f"[V4] {e} · {clean_path}\n","info")
                        except SourceModifiedError as e:
                            stats["modified_skipped"] += 1
                            if use_dry_queue and not prefer_move:
                                done_dry_indices.add(item_idx)
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "skipped_modified", "NTFS Move" if prefer_move else "V1 Replace", clean_path,
                                )
                            emit(_tr(lang, f"[ZMĚNĚNO OS - PŘESKOČENO] {clean_path} ({e})\n", f"[MODIFIED BY OS - SKIPPED] {clean_path} ({e})\n"), "warn")
                        except ImmovableFileError as e:
                            stats["immovable_skipped"] += 1
                            # Keep incomplete operations in the queue, including partial moves.
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "skipped_immovable", "NTFS Move", clean_path,
                                )
                            emit(_tr(lang, f"[NEPŘESUNUTELNÉ] {clean_path} ({e})\n", f"[IMMOVABLE] {clean_path} ({e})\n"), "warn")
                        except OSError as e:
                            check_media(e,clean_path)
                            if not move_started and defer_locked(e):
                                continue
                            stats["errors"] += 1
                            if cur_pt_id is not None:
                                self._patch_graph_point(cur_pt_id, {"status": "error", "engine": _tr(lang, "Chyba obnovy", "Refresh error")})
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "error_refresh", "", clean_path,
                                )
                            emit(_tr(lang, f"[CHYBA OBNOVY] {clean_path} ({e})\n", f"[REFRESH ERROR] {clean_path} ({e})\n"), "err")
                        except RuntimeError as e:
                            stats["errors"] += 1
                            if cur_pt_id is not None:
                                self._patch_graph_point(cur_pt_id, {"status": "error", "engine": _tr(lang, "Chyba obnovy", "Refresh error")})
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "error_refresh", "", clean_path,
                                )
                            emit(f"[ZASTAVENO/CHYBA] {clean_path} ({e})\n", "err")
                        finally:
                            if attempt_started:session.settle_attempt132(clean_path)
                            if not retrying and (not self._stop_event.is_set() or item_accounted):
                                prog_done_bytes += file_size
                                prog_files_done += 1
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

                    if unreadable_dirs:
                        sample_u = ", ".join(unreadable_dirs[:10])
                        more_u = f" (+{len(unreadable_dirs) - 10})" if len(unreadable_dirs) > 10 else ""
                        emit(_tr(lang, f"[VAROVÁNÍ SKENU] Nečitelné položky ({len(unreadable_dirs)}): {sample_u}{more_u} — uložená fronta zůstane zachována.\n", f"[SCAN WARNING] Unreadable entries ({len(unreadable_dirs)}): {sample_u}{more_u} — saved queue preserved.\n"), "warn")
                    if not root_blocked_onedrive and not unreadable_dirs:
                        incomplete = strict_move and not apply_mode and (
                            stats['modified_skipped'] or stats['still_locked'] or stats['locked_read_skipped'])
                        scan_completed_ok = not incomplete
                        if incomplete:
                            emit(_tr(lang,"Neúplný Scan. Soubor se změnil nebo zůstal zamčený.\n",
                                     "Incomplete Scan. A file changed or remained locked.\n"),"err")
                except MoveSafetyStop as exc:
                    safety_reason = _tr(lang,"Operace zastavena pro ochranu dat. ","Operation stopped to protect data. ")+str(exc)
                    stats["errors"] += 1
                    emit(safety_reason+"\n","err")
                except StopRequested:
                    stopped_by_user = True
                    emit(_tr(lang, "\n[ZASTAVENO UŽIVATELEM] Bezpečné ukončení (data jsou konzistentní).\n", "\n[STOPPED BY USER] Safe shutdown (data is consistent).\n"), "warn")

            emit("\n" + "=" * 86 + "\n", "header")
            if use_dry_queue:
                rem_preview = len(dry_snapshot) - len(done_dry_indices)
                emit(_tr(lang, f"Zdroj fronty DRY-RUN:  {len(dry_snapshot)} položek (zbývá ve frontě: {max(0, rem_preview)})\n", f"DRY-RUN queue source:  {len(dry_snapshot)} items (remaining in queue: {max(0, rem_preview)})\n"), "info")
            else:
                emit(_tr(lang, f"Proskenováno:          {stats['scanned_files']} souborů ({stats['scanned_bytes'] / (1024**3):.2f} GiB)\n", f"Scanned:               {stats['scanned_files']} files ({stats['scanned_bytes'] / (1024**3):.2f} GiB)\n"), "info")
            if not full_refresh and not use_dry_queue:
                emit(
                    _tr(
                        lang,
                        f"Odfiltrovaný jitter:   {stats['jitter_files']} souborů "
                        f"({stats['jitter_bytes'] / (1024**3):.2f} GiB ušetřeno TBW)\n",
                        f"Filtered jitter:       {stats['jitter_files']} files "
                        f"({stats['jitter_bytes'] / (1024**3):.2f} GiB TBW saved)\n",
                    ),
                    "info",
                )
            emit(_tr(lang, f"Cílové (studené/Full): {stats['cold_files']} souborů ({stats['cold_bytes'] / (1024**3):.2f} GiB)\n", f"Target (cold/Full):    {stats['cold_files']} files ({stats['cold_bytes'] / (1024**3):.2f} GiB)\n"), "cold")
            if apply_mode:
                emit(
                    _tr(
                        lang,
                        f"Dokončeno:             {stats['refreshed_files']} souborů (celkové zápisy {stats['refreshed_bytes'] / (1024**3):.2f} GiB) "
                        f"[V1 Replace: {stats['replaced_files']}, NTFS Move: {stats['moved_files']}]\n",
                        f"Completed:             {stats['refreshed_files']} files (total writes {stats['refreshed_bytes'] / (1024**3):.2f} GiB) "
                        f"[V1 Replace: {stats['replaced_files']}, NTFS Move: {stats['moved_files']}]\n",
                    ),
                    "ok",
                )
                if move_mode:
                    for label,count,gib in hybrid_report(stats,lang):
                        emit(f"{label}: {count} · {gib:.3f} GiB\n","info")
                    if stats["integrity_errors"]:
                        emit(f"SHA-256 · {stats['integrity_errors']}\n","err")
                if stats["moved_unverified"]:
                    emit(_tr(lang, f"NTFS Move bez potvrzené SHA:     {stats['moved_unverified']} souborů\n", f"NTFS Move (SHA unverified):    {stats['moved_unverified']} files\n"), "warn")
                if stats["partial_moves"]:
                    emit(_tr(lang, f"Částečné NTFS Move:    {stats['partial_moves']} přerušených přesunů\n", f"Partial NTFS Moves:    {stats['partial_moves']} interrupted moves\n"), "warn")
                if stats["recovered_replace_warnings"]:
                    emit(_tr(lang, f"Recovery ReplaceFileW: {stats['recovered_replace_warnings']} souborů (zkontroluj ACL/ADS/~RF*.tmp)\n", f"ReplaceFileW recovery: {stats['recovered_replace_warnings']} files (check ACL/ADS/~RF*.tmp)\n"), "warn")
                if stats["modified_skipped"]:
                    emit(_tr(lang, f"Změněno za běhu:       {stats['modified_skipped']} souborů bezpečně přeskočeno\n", f"Modified mid-run:      {stats['modified_skipped']} files safely skipped\n"), "warn")
                if stats["skipped_missing"]:
                    emit(_tr(lang, f"Chybějící soubory:     {stats['skipped_missing']} souborů od DRY-RUN zmizelo\n", f"Missing files:         {stats['skipped_missing']} files gone since DRY-RUN\n"), "warn")
                if stats["skipped_avg_only"]:
                    emit(_tr(lang, f"Přeskočeno (avg-only): {stats['skipped_avg_only']} souborů s avg nad prahem\n", f"Skipped (avg-only):    {stats['skipped_avg_only']} files with avg above threshold\n"), "info")
                if stats["resident_skipped"]:
                    emit(_tr(lang, f"Residentní v $MFT:     {stats['resident_skipped']} malých souborů\n", f"Resident in $MFT:      {stats['resident_skipped']} tiny files\n"), "info")
                if stats["immovable_skipped"]:
                    emit(_tr(lang, f"Nepřesunutelné jádrem: {stats['immovable_skipped']} souborů (zamčeno OS)\n", f"Immovable by kernel:   {stats['immovable_skipped']} files (locked by OS)\n"), "warn")
                if stats["tbw_skipped"]:
                    emit(_tr(lang, f"Přeskočeno (zbýv. TBW):{stats['tbw_skipped']} souborů\n", f"Skipped (rem. TBW):    {stats['tbw_skipped']} files\n"), "warn")
                if stats["tbw_oversized_skipped"]:
                    emit(_tr(lang, f"Přeskočeno (nad limit):{stats['tbw_oversized_skipped']} souborů > {cfg['max_write_gb']:.1f} GiB\n", f"Skipped (over limit):  {stats['tbw_oversized_skipped']} files > {cfg['max_write_gb']:.1f} GiB\n"), "warn")
                if stats["log_skipped"]:
                    emit(_tr(lang, f"Přeskočeno z logu:     {stats['log_skipped']} souborů\n", f"Skipped from log:      {stats['log_skipped']} files\n"), "info")
                if stats["cloud_apply_skipped"]:
                    emit(_tr(lang, f"Cloud-sync (bez zp):   {stats['cloud_apply_skipped']} souborů\n", f"Cloud-sync (no write): {stats['cloud_apply_skipped']} files\n"), "warn")
            elif not full_refresh:
                can_publish_dry_sum = (not (strict_move and (not scan_completed_ok or stopped_by_user or safety_reason or stats["errors"])) and not cfg.get("xmode") and not root_blocked_onedrive and not unreadable_dirs and (scan_completed_ok or stopped_by_user))
                if not can_publish_dry_sum:
                    emit(
                        _tr(
                            lang,
                            "Fronta pro APPLY:      Uložená fronta zůstala zachována (neúplný nebo přeskočený sken).\n",
                            "Queue for APPLY:       Saved queue preserved (incomplete or skipped scan).\n",
                        ),
                        "warn",
                    )
                elif dry_candidates:
                    q_gib = sum(int(c["size"]) for c in dry_candidates) / (1024 ** 3)
                    tag_stop = _tr(lang, " (z přerušeného DRY-RUN)", " (from incomplete DRY-RUN)") if stopped_by_user else ""
                    emit(
                        _tr(
                            lang,
                            f"Fronta pro APPLY:      Uloženo {len(dry_candidates)} studených souborů "
                            f"({q_gib:.2f} GiB){tag_stop} — při APPLY nebude nutné znovu skenovat disk.\n",
                            f"Queue for APPLY:       Saved {len(dry_candidates)} cold files "
                            f"({q_gib:.2f} GiB){tag_stop} — APPLY will not need to re-scan the drive.\n",
                        ),
                        "ok",
                    )
                elif not stopped_by_user:
                    emit(_tr(lang, "Fronta pro APPLY:      0 studených souborů.\n", "Queue for APPLY:       0 cold files.\n"), "info")
                else:
                    emit(_tr(lang, "Fronta pro APPLY:      Uložená fronta zůstala zachována (DRY-RUN zastaven bez nálezů).\n", "Queue for APPLY:       Saved queue preserved (DRY-RUN stopped with no hits).\n"), "info")
            if stats["hardlink_dedup"]:
                emit(_tr(lang, f"Deduplikace hardlinků: {stats['hardlink_dedup']} odkazů přeskočeno\n", f"Hardlink dedup:        {stats['hardlink_dedup']} links skipped\n"), "info")
            if file_pass and not full_refresh:
                if unreadable_dirs:
                    emit(_tr(lang,'Nepřístupné cesty','Inaccessible paths')+f' · {len(unreadable_dirs)}\n','warn')
                stats['used_snapshot_bytes']=used_snapshot
                emit(scan_summary(stats,used_snapshot,lang),'info')
            if stats["locked_read_skipped"]:
                emit(_tr(lang, f"Zamčeno pro měření:    {stats['locked_read_skipped']} souborů\n", f"Locked for reading:    {stats['locked_read_skipped']} files\n"), "warn")
            emit(_tr(lang, f"Cloud-only přeskočeno: {stats['cloud_skipped']} položek (bez stahování)\n", f"Cloud-only skipped:    {stats['cloud_skipped']} items (no download)\n"), "info")
            emit(_tr(lang, f"Chyby:                 {stats['errors']}\n", f"Errors:                {stats['errors']}\n"), "err" if stats["errors"] else "info")
            if tbw_limit_reached:
                emit(_tr(lang, "Poznámka:              Byl dosažen nastavený TBW limit (dalším spuštěním navážeš).\n", "Note:                  TBW limit reached (next run will resume).\n"), "warn")
            if stats["tbw_oversized_skipped"]:
                emit(_tr(lang, "Poznámka:              Některé soubory jsou větší než celý nastavený TBW limit.\n", "Note:                  Some files exceed the entire TBW limit.\n"), "warn")

            if slowest_heap:
                top_slowest = sorted((item[3] for item in slowest_heap), key=lambda r: (r["p5"], r["avg"]))
                emit(_tr(lang, "\n15 nejpomalejších změřených souborů (dle P5):\n", "\n15 slowest measured files (by P5):\n"), "header")
                for rec in top_slowest:
                    emit(
                        f"  P5 {rec['p5']:6.0f} | avg {rec['avg']:6.0f} MB/s | "
                        f"{rec['size_mib']:8.1f} MiB | {rec['path']}\n",
                        "info",
                    )

            final_msg = _tr(lang, "Běh zastaven uživatelem." if stopped_by_user else "Hotovo.", "Run stopped by user." if stopped_by_user else "Done.")
            if safety_reason:
                final_msg = safety_reason
            elif not move_mode and not stopped_by_user and stats["errors"]:
                final_msg=_tr(lang,"Dokončeno s chybami. Zkontroluj výstup.","Completed with errors. Check the log.")
            elif apply_mode and not stopped_by_user and (stats["waiting_move"] or stats["pending_verify"]):
                final_msg = _tr(lang,"NTFS · část souborů čeká na Move nebo ověření.","NTFS · some files await Move or verification.")
            elif move_mode and not stopped_by_user and (stats["errors"] or stats["still_locked"] or stats["partial_moves"] or stats["modified_skipped"] or stats["immovable_skipped"]):
                final_msg = _tr(lang,"NTFS · zkontroluj chyby a zamčené soubory.","NTFS · check errors and locked files.")
            if not safety_reason and not stopped_by_user and not tbw_limit_reached and not root_blocked_onedrive:
                if file_pass:
                    update_progress(cur_phase=_tr(lang,'Dokončeno','Done'))
                    with self._lock:self._progress['finished']=bool(scan_completed_ok and not stats['errors'] and not unreadable_dirs)
                elif prog_mode == "exact":
                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase=_tr(lang, "Dokončeno", "Done"), force_pct=100.0)
                else:
                    prog_mode = "done"
                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase=_tr(lang, "Dokončeno", "Done"), force_pct=100.0)
            else:
                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

            launch_auto_trim_drive = None
            if (
                auto_trim and not safety_reason and not stats["errors"]
                and not stats["pending_verify"] and not (move_mode and (stats["errors"] or stats["partial_moves"]))
                and not (session and session.data.get("stop_low"))
                and not (session and session.strict and (stats['errors'] or self._stop_event.is_set() or tbw_limit_reached))
                and apply_mode
                and not stopped_by_user
                and not self._closing
                and stats["refreshed_files"] > 0
            ):
                if target_drive_letter and self._admin_mode and str(cfg.get("fs_type")).upper() == "NTFS":
                    launch_auto_trim_drive = target_drive_letter
                    emit(_tr(lang, f"[AUTO-TRIM] Po dokončení APPLY automaticky spouštím defrag {target_drive_letter} /L...\n", f"[AUTO-TRIM] Automatically running defrag {target_drive_letter} /L after APPLY...\n"), "header")
                elif not self._admin_mode:
                    emit(_tr(lang, "[AUTO-TRIM] Vyžaduje spuštění jako Správce — přeskočeno.\n", "[AUTO-TRIM] Requires Administrator privileges — skipped.\n"), "warn")
                else:
                    emit(_tr(lang, "[AUTO-TRIM] Cíl není lokální oddíl — přeskočeno.\n", "[AUTO-TRIM] Target is not a local volume — skipped.\n"), "warn")

        except MoveSafetyStop as exc:
            final_msg=safety_reason=str(exc)
            emit(final_msg+'\n','err')
            launch_auto_trim_drive=None
        except Exception as e:
            emit(_tr(lang, f"\n[NEOČEKÁVANÁ CHYBA] {e}\n", f"\n[UNEXPECTED ERROR] {e}\n"), "err")
            final_msg = _tr(lang, f"Chyba: {e}", f"Error: {e}")
            launch_auto_trim_drive = None
        finally:
            if session and session.opt.get('game_root') and apply_mode and hasattr(session,'game_snapshot'):
                try:watch_games12(session,True)
                except Exception as exc:
                    launch_auto_trim_drive=None
                    session.data['launcher_warning12']=str(exc)
                    final_msg+=' · '+_tr(lang,'Ověř integritu hry v klientovi.','Verify the game in its launcher.')
            if session:
                session.data['complete12']=bool(not apply_mode and scan_completed_ok and not stopped_by_user and not safety_reason and not stats['errors'] and not root_blocked_onedrive and not unreadable_dirs)
                if session.opt['safe']:
                    session.data['clean_scan4']=bool(not apply_mode and not cfg.get('xmode') and scan_completed_ok and not stopped_by_user and not safety_reason and not stats['errors'] and not root_blocked_onedrive and not unreadable_dirs)
                if win_started:
                    verified=False
                    try:
                        if not safety_reason and not self._stop_event.is_set() and not self._closing:
                            verified=windows113(session,win_plan,True,win_step,lang)
                    except Exception:pass
                    if not verified:
                        final_msg+=_tr(lang,' · Zkontroluj Windows, ověření po obnově neúplné nebo s nálezem.',' · Check Windows, post-check incomplete or flagged.')
                        launch_auto_trim_drive=None
                    if session.data.get('windows113'):
                        emit('Windows · '+x_json(session.data['windows113'])+'\n','info' if verified else 'warn')
                try:
                    if session.data.get('protected_paths'):
                        emit(_tr(lang,'Ochrana systému · vynecháno: ','System protection · skipped: ')+str(session.data['protected_paths'])+'\n','info')
                    session.finish(stats,final_msg)
                    if session.opt['safe'] and session.data.get('warning'):
                        safety_reason=final_msg=session.data['status']
                        launch_auto_trim_drive=None
                        if not apply_mode:
                            self._review=dict(mode="DRY-RUN",id=session.id,stats=stats,warning=True)
                except Exception as xerr:
                    if session.opt['safe']:
                        safety_reason=final_msg=_tr(lang,"Neúplný závěrečný report V4.","Incomplete V4 final report.")
                    emit(str(xerr)+'\n','err')
                    launch_auto_trim_drive=None
            if log_file is not None:
                try:
                    log_file.flush()
                    log_file.close()
                except OSError:
                    pass
            with self._csv_lock:
                self._active_csv_file = None
                if csv_file is not None:
                    try:
                        csv_file.flush()
                        csv_file.close()
                    except OSError:
                        pass
            if vol_ctx is not None:
                vol_ctx.close()
            if self._closing:
                self._cleanup_temp()
            with self._lock:
                if use_dry_queue and dry_queue_started:
                    remaining = [
                        cand for idx, cand in enumerate(dry_all_snapshot)
                        if idx not in done_dry_indices
                    ]
                    if remaining and dry_meta_in is not None:
                        updated_meta = dict(dry_meta_in)
                        updated_meta["count"] = len(remaining)
                        updated_meta["total_bytes"] = sum(int(c.get("size", 0)) for c in remaining)
                        updated_meta["stopped"] = bool((strict_move and not scan_completed_ok) or safety_reason or stopped_by_user or tbw_limit_reached or dry_meta_in.get("stopped"))
                        self._last_dry_candidates = remaining
                        self._last_dry_meta = updated_meta
                    else:
                        self._last_dry_candidates = []
                        self._last_dry_meta = None
                    self._save_dry_queue_locked()
                    self._dry_queue_ver += 1
                elif not apply_mode and not full_refresh and not cfg.get("xmode"):
                    can_publish_dry = (not root_blocked_onedrive and not unreadable_dirs and (scan_completed_ok or stopped_by_user))
                    if strict_move and (not can_publish_dry or not scan_completed_ok or stopped_by_user or safety_reason or stats["errors"]):
                        can_publish_dry=False
                        if self._last_dry_meta and self._last_dry_meta.get("protected"):
                            self._last_dry_meta["stopped"]=True
                            self._save_dry_queue_locked()
                            self._dry_queue_ver+=1
                        if not safety_reason:
                            final_msg=_tr(lang,"Neúplný chráněný Scan. Zopakuj měření.","Incomplete protected Scan. Scan again.")
                    if can_publish_dry:
                        if session and scan_completed_ok and not stopped_by_user:
                            self._review=dict(mode='DRY-RUN',id=session.id,stats=stats,warning=bool(x_health(session.data['before']) or session.data.get('warning') or session.data.get('alarm')))
                        if dry_candidates:
                            self._last_dry_candidates = dry_candidates
                            self._last_dry_meta = {
                                "min_age":cfg['x20'].get('min_age',0) if cfg.get('x20') else 0,
                                **(game_settings(session.opt) if session and session.opt.get('game_root') else {}),
                                "full4":bool(cfg.get('full4')),
                                "analysis4":{k:v for k,v in stats.items() if k.startswith('skip_') or k=='used_snapshot_bytes'} if cfg.get('full4') else {},
                                 "v4_scan":1,"disk":cfg.get('disk20'),"protected":bool(session and session.strict),"safe":bool(session and session.opt['safe']),
                                "selective":bool(session and session.opt['selective']),"block_mb":cfg['block_mb'],
                                "target": target_path,
                                "threshold": threshold,
                                "min_size_mb": cfg["min_size_mb"],
                                "method": method,
                                "include_system": include_system,
                                "skip_onedrive": skip_onedrive,
                                "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                                "stopped": bool(stopped_by_user),
                                "count": len(dry_candidates),
                                "total_bytes": sum(int(c.get("size", 0)) for c in dry_candidates),
                            }
                            self._save_dry_queue_locked()
                            self._dry_queue_ver += 1
                        elif not stopped_by_user:
                            self._last_dry_candidates = []
                            self._last_dry_meta = None
                            self._save_dry_queue_locked()
                            self._dry_queue_ver += 1

            if self._queue_error and ((use_dry_queue and dry_queue_started) or (not apply_mode and not full_refresh and not cfg.get("xmode"))):
                emit(self._queue_error+"\n","err")
                final_msg=self._queue_error
                launch_auto_trim_drive=None
            do_auto_trim = False
            if launch_auto_trim_drive:
                try:
                    current=resolve_volume_info(launch_auto_trim_drive+'\\')
                    with closing(x_db(self)) as db:
                        if (not _trim_volume1322(current,cfg.get('trim_volume',{}),launch_auto_trim_drive) or (cfg.get('disk20') and x_disk_id(current)!=cfg['disk20']) or
                            active_hold(db,x_disk_id(current))):
                            raise ValueError('Volume changed or blocked')
                except (OSError,ValueError,sqlite3.Error) as err:
                    emit('[Auto-TRIM] '+str(err)+'\n','warn')
                    launch_auto_trim_drive=None
            if launch_auto_trim_drive:
                with self._lock:
                    if not self._closing and not self._stop_event.is_set():
                        do_auto_trim = True
            auto_trim_started = False
            auto_trim_err: Optional[Exception] = None
            if do_auto_trim:
                with self._lock:
                    if not self._closing and not self._stop_event.is_set():
                        self._stats = dict(stats)
                        self._running = True
                        self._job_kind = "trim"
                        self._status = _tr(lang, f"Auto-TRIM na {launch_auto_trim_drive}...", f"Auto-TRIM on {launch_auto_trim_drive}...")
                        self._current_file = f"defrag {launch_auto_trim_drive} /L /U /V"
                        prev_tbw_used = self._progress.get("tbw_used_bytes", 0)
                        prev_tbw_lim = self._progress.get("tbw_limit_bytes", 0)
                        prev_done = self._progress.get("done_bytes", 0)
                        self._progress = self._empty_progress()
                        self._progress["mode"] = "indeterminate"
                        self._progress["apply_mode"] = True
                        self._progress["done_bytes"] = prev_done
                        self._progress["tbw_used_bytes"] = prev_tbw_used
                        self._progress["tbw_limit_bytes"] = prev_tbw_lim
                        self._progress["cur_phase"] = "Auto-TRIM"
                        self._pause_event.clear()
                        try:
                            t_trim = threading.Thread(target=self._worker_trim, args=(launch_auto_trim_drive,cfg["trim_volume"]), daemon=True)
                            self._worker_thread = t_trim
                            t_trim.start()
                            auto_trim_started = True
                        except BaseException as e_auto:
                            auto_trim_err = e_auto
                            self._worker_thread = None
            if not auto_trim_started:
                if auto_trim_err is not None:
                    emit(
                        _tr(
                            lang,
                            f"[AUTO-TRIM CHYBA] Nepodařilo se spustit vlákno TRIM: {auto_trim_err}\n",
                            f"[AUTO-TRIM ERROR] Failed to start TRIM thread: {auto_trim_err}\n",
                        ),
                        "err",
                    )
                    final_msg = _tr(
                        lang,
                        f"{final_msg} (Auto-TRIM selhal: {auto_trim_err})",
                        f"{final_msg} (Auto-TRIM failed: {auto_trim_err})",
                    )

                self._release_active_disk_mutex()
                with self._lock:
                    self._running = False
                    self._worker_thread = None
                    self._job_kind = ""
                    self._status = final_msg
                    self._progress['finished']=bool(scan_completed_ok and not stopped_by_user and not safety_reason and not tbw_limit_reached and not stats['errors'] and not unreadable_dirs and not root_blocked_onedrive)
                    self._current_file = ""
                    self._stats = dict(stats)
                    self._pause_started_at = None
                    self._paused_accum_s = 0.0
                    if self._progress.get("mode") == "indeterminate":
                        self._progress["mode"] = "done"
                    self._progress["cur_file_pct"] = None
                    self._progress["eta_s"] = None
                self._pause_event.clear()
