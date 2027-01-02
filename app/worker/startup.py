import csv
import os
import shutil
import time
from typing import Any, Dict, List, Optional, Set, Tuple
from app.backup.windows import windows113, x_smart
from app.core.paths import _path_key, check_pause_and_stop, display_path, load_done_log
from app.core.safety import _db_object1322, smart_warning, warn_read113, x_disk_id, x_health
from app.core.session import XRun
from app.core.telemetry import query_drive_telemetry
from app.core.windows import (
    METHOD_LABELS_I18N, MoveSafetyStop, THERMAL_DEFAULT_MAX_C, THERMAL_HYSTERESIS_C,
    VERSION, _tr, get_local_drive_letter, resolve_volume_info, set_prevent_sleep,
)
from app.core.ntfs import VolumeMoveContext
from app.methods.dispatch import refresh_strategy
from app.methods.v4_system import active_hold, v4_maintenance


class WorkerStartup:
    def prepare(self) -> None:
        set_prevent_sleep(True)
        self.lang = self.api._lang
        self.target_path = self.cfg["target"]
        self.apply_mode = self.cfg["apply"]
        self.use_dry_queue = bool(self.apply_mode and self.cfg.get("use_dry_queue", False))
        self.dry_all_snapshot: List[Dict[str, Any]] = list(self.cfg.get("dry_all_candidates") or []) if self.use_dry_queue else []
        self.dry_run_order: List[int] = list(self.cfg.get("dry_run_order") or []) if self.use_dry_queue else []
        self.dry_snapshot: List[Dict[str, Any]] = [self.dry_all_snapshot[i] for i in self.dry_run_order] if self.use_dry_queue else []
        self.dry_meta_in: Optional[Dict[str, Any]] = dict(self.cfg["dry_meta"]) if (self.use_dry_queue and self.cfg.get("dry_meta")) else None
        self.auto_trim = bool(self.cfg.get("auto_trim", False))
        self.thermal_guard = bool(self.cfg.get("thermal_guard", True) or (self.cfg.get("x20") or {}).get("selective"))
        self.thermal_max_c = int(self.cfg.get("thermal_max_c", THERMAL_DEFAULT_MAX_C))
        self.thermal_resume_c = max(30, self.thermal_max_c - THERMAL_HYSTERESIS_C)
        self.last_thermal_check_t = 0.0
        real_r_cfg = str(self.cfg.get("real_root") or "")
        effective_vol_root = real_r_cfg or str(self.cfg.get("final_target") or self.target_path)
        _drv_cand = get_local_drive_letter(effective_vol_root)
        if _drv_cand and real_r_cfg and os.path.normpath(real_r_cfg).rstrip("\\").upper() != _drv_cand.upper():
            # Volume mounted into a subfolder (e.g. C:\mnt\ssd\): NEVER bind Move/thermal/Auto-TRIM to host C:!
            self.target_drive_letter = None
        else:
            self.target_drive_letter = _drv_cand
        self.method = self.cfg["method"]
        self.strategy = refresh_strategy(self.cfg)
        self.threshold = self.cfg["threshold"]
        self.p5_threshold = self.threshold * 0.6
        self.min_size_bytes = int(self.cfg["min_size_mb"] * 1024 * 1024)
        self.max_write_bytes = int(self.cfg["max_write_gb"] * (1024 ** 3))
        self.block_size = self.cfg["block_mb"] * 1024 * 1024
        self.include_system = self.cfg["include_system"]
        self.full_refresh = False if self.use_dry_queue else self.cfg["full_refresh"]
        self.avg_only = bool(self.cfg.get("avg_only", False))
        self.verify_move_sha = self.cfg["verify_move_sha"]
        self.no_jitter = self.cfg["no_jitter"]
        self.skip_onedrive = self.cfg["skip_onedrive"]
        self.ignore_log = self.cfg["ignore_log"]

        self.allow_hardlinks = self.strategy.supports_move
        self.use_backup_semantics = bool(getattr(self, "worker_privs", {}).get("SeBackupPrivilege"))
        self.log_thresh = float(self.dry_meta_in.get("threshold", self.threshold)) if self.dry_meta_in else self.threshold
        self.trig_thresh = self.log_thresh if self.use_dry_queue else self.threshold
        self.trig_p5_thresh = self.trig_thresh * 0.6

        self.done_set: Set[Tuple[str, int, int]] = set()
        self.hybrid = self.strategy.hybrid and self.apply_mode
        self.move_mode = self.apply_mode and self.strategy.supports_move
        self.strict_move = bool(self.cfg.get("x20",{}).get("safe") or self.cfg.get("x20",{}).get("selective"))
        self.partial = {}
        self.pending = {}
        self.outside=set()
        if self.apply_mode:
            self.done_set = load_done_log(self.api._log_path, self.log_thresh, self.full_refresh or self.cfg.get("full4"),
                                     self.pending, self.move_mode and self.verify_move_sha, self.partial if self.move_mode else None, disk=self.cfg.get("disk20"),target=self.target_path,outside=self.outside if self.use_dry_queue else None)
            if self.ignore_log:self.done_set.clear()
        self.safety_reason = ""
        self.retry_items = []
        self.retrying = False
        self.job_start_t = time.perf_counter()
        if self.use_dry_queue:
            self.prog_mode = "exact"
            self.prog_total_bytes = sum(int(c.get("size", 0)) for c in self.dry_snapshot)
            self.prog_files_total = len(self.dry_snapshot)
        else:
            drive_l = get_local_drive_letter(self.target_path)
            is_drive_root = bool(drive_l) and os.path.normpath(self.target_path).rstrip("\\").upper() == drive_l.upper()
            self.prog_total_bytes = 0
            self.prog_files_total = 0
            self.prog_mode = "indeterminate"
            if is_drive_root:
                try:
                    used_b = shutil.disk_usage(self.target_path).used
                    if used_b > 0:
                        self.prog_mode = "approx"
                        self.prog_total_bytes = int(used_b)
                except OSError:
                    pass

        self.file_pass = not self.use_dry_queue
        self.used_snapshot = self.prog_total_bytes if self.prog_mode=='approx' else 0
        if self.file_pass:
            self.prog_mode='inventory' if self.full_refresh else 'file_scan'
            self.prog_total_bytes=0
        self.prog_done_bytes = 0
        self.prog_files_done = 0
        self.next_maintenance_check=0
        if self.use_dry_queue:
            q_bytes = sum(int(c.get("size", 0)) for c in self.dry_snapshot)
            mode_str = _tr(self.lang, "APPLY Z FRONTY DRY-RUN (BEZ OPAKOVANÉHO SKENU)", "APPLY FROM DRY-RUN QUEUE (NO RE-SCAN)")
            sel_str = _tr(
                self.lang,
                f"FRONTA Z DRY-RUN ({len(self.dry_snapshot)} souborů, {q_bytes / (1024**3):.2f} GiB)",
                f"DRY-RUN QUEUE ({len(self.dry_snapshot)} files, {q_bytes / (1024**3):.2f} GiB)",
            )
            if self.avg_only:
                sel_str += _tr(self.lang, f" | JEN AVG (< {self.trig_thresh:.0f} MB/s)", f" | AVG ONLY (< {self.trig_thresh:.0f} MB/s)")
        else:
            mode_str = _tr(self.lang, "APPLY (REÁLNÁ OBNOVA)", "APPLY (LIVE REFRESH)") if self.apply_mode else _tr(self.lang, "DRY-RUN (POUZE TEST / ČTENÍ)", "DRY-RUN (READ-ONLY TEST)")
            if self.full_refresh:
                sel_str = _tr(self.lang, "FULL REFRESH (vše bez měření rychlosti)", "FULL REFRESH (all files without speed check)")
            elif self.avg_only:
                sel_str = _tr(self.lang, f"CHYTRÝ — JEN PRŮMĚR (avg < {self.threshold:.0f} MB/s, P5 ignorováno)", f"SMART — AVG ONLY (avg < {self.threshold:.0f} MB/s, P5 ignored)")
            else:
                sel_str = _tr(self.lang, f"CHYTRÝ (avg < {self.threshold:.0f} MB/s nebo P5 < {self.p5_threshold:.0f} MB/s)", f"SMART (avg < {self.threshold:.0f} MB/s or P5 < {self.p5_threshold:.0f} MB/s)")

        yes_no = lambda b: _tr(self.lang, "ANO" if b else "NE", "YES" if b else "NO")
        self.emit("=" * 86 + "\n", "header")
        self.emit(_tr(self.lang, f"SSD Gentle Refresh v{VERSION} (ověření výsledného souboru)\n", f"SSD Gentle Refresh v{VERSION} (final file verification)\n"), "header")
        self.emit(_tr(self.lang, f"Režim:           {mode_str}\n", f"Mode:            {mode_str}\n"), "header")
        self.emit(_tr(self.lang, f"Metoda:          {METHOD_LABELS_I18N[self.lang][self.method]}\n", f"Method:          {METHOD_LABELS_I18N[self.lang][self.method]}\n"), "header")
        self.emit(_tr(self.lang, f"Cíl:             {self.target_path}\n", f"Target:          {self.target_path}\n"), "header")
        self.emit(_tr(self.lang, f"Výběr souborů:   {sel_str}\n", f"Selection:       {sel_str}\n"), "header")
        if self.use_dry_queue and self.dry_meta_in:
            if self.dry_meta_in.get("stopped"):
                self.emit(_tr(self.lang, "Poznámka fronty: Předchozí běh/DRY-RUN nebyl dokončen — obnovují se zachycené zbývající položky.\n", "Queue note: Previous run/DRY-RUN was incomplete — refreshing captured remaining items.\n"), "warn")
            if self.dry_meta_in.get("method") and self.dry_meta_in["method"] != self.method:
                self.emit(
                    _tr(
                        self.lang,
                        f"Poznámka metody: DRY-RUN běžel s '{self.dry_meta_in['method']}', nyní APPLY s '{self.method}'.\n",
                        f"Method note: DRY-RUN ran with '{self.dry_meta_in['method']}', now APPLY uses '{self.method}'.\n",
                    ),
                    "warn",
                )
        self.emit(_tr(self.lang, f"Systémové složky:{yes_no(self.include_system)} | Hardlinky: {'ANO (NTFS Move)' if self.allow_hardlinks else 'NE (chráněno)'}\n", f"System folders:  {yes_no(self.include_system)} | Hardlinks: {'YES (NTFS Move)' if self.allow_hardlinks else 'NO (protected)'}\n"), "header")
        self.emit(_tr(self.lang, f"Min. velikost:   {self.cfg['min_size_mb']:.1f} MiB | Blok: {self.cfg['block_mb']} MiB\n", f"Min size:        {self.cfg['min_size_mb']:.1f} MiB | Block: {self.cfg['block_mb']} MiB\n"), "header")
        if self.apply_mode and self.target_drive_letter:
            try:
                sm_drv = query_drive_telemetry(self.target_drive_letter + "\\")
                sm_msgs: List[str] = []
                sm_hp = sm_drv.get("health_pct")
                if sm_hp is None and sm_drv.get("pct_used") is not None:
                    sm_hp = max(0, 100 - int(sm_drv["pct_used"]))
                if sm_drv.get("crit_warning"):
                    sm_msgs.append(_tr(self.lang, f"Critical Warning 0x{int(sm_drv['crit_warning']):02X}", f"Critical Warning 0x{int(sm_drv['crit_warning']):02X}"))
                if sm_drv.get("media_errors") and int(sm_drv["media_errors"]) > 0:
                    sm_msgs.append(_tr(self.lang, f"chyby médií / realokované sektory: {sm_drv['media_errors']}", f"media errors / reallocated sectors: {sm_drv['media_errors']}"))
                sp, spt = sm_drv.get("avail_spare"), sm_drv.get("avail_spare_thresh")
                if sp is not None and spt is not None and int(sp) <= int(spt):
                    sm_msgs.append(_tr(self.lang, f"nízká rezerva bloků {sp}% (limit {spt}%)", f"low spare blocks {sp}% (threshold {spt}%)"))
                if sm_hp is not None and int(sm_hp) < 70:
                    sm_msgs.append(_tr(self.lang, f"nízké zdraví SSD {sm_hp}%", f"low SSD health {sm_hp}%"))
                if sm_msgs:
                    self.emit(_tr(self.lang, f"[S.M.A.R.T. VAROVÁNÍ] Disk {self.target_drive_letter}\\: {' · '.join(sm_msgs)}\n", f"[S.M.A.R.T. WARNING] Drive {self.target_drive_letter}\\: {' · '.join(sm_msgs)}\n"), "warn")
            except Exception:
                pass
        if self.apply_mode:
            self.emit(_tr(self.lang, f"TBW pojistka:    {self.cfg['max_write_gb']:.1f} GiB | Log záznamů: {len(self.done_set)}\n", f"TBW cap:         {self.cfg['max_write_gb']:.1f} GiB | Log entries: {len(self.done_set)}\n"), "header")
        self.emit("=" * 86 + "\n", "header")

        self.stats = self.api._empty_stats()
        self.launch_auto_trim_drive: Optional[str] = None
        self.dry_candidates: List[Dict[str, Any]] = []
        self.unreadable_dirs: List[str] = []
        self.scan_completed_ok = False
        self.root_blocked_onedrive = False
        self.done_dry_indices: Set[int] = set()
        self.dry_queue_started = False
        self.slowest_heap: List[Tuple[float, float, int, Dict[str, Any]]] = []
        self.slowest_seq = 0
        self.bytes_since_cooldown = 0
        self.tbw_limit_reached = False
        self.stopped_by_user = False
        self.last_ui_push = 0.0
        self.final_msg = _tr(self.lang, "Hotovo.", "Done.")
        self.next_pt_id = 1

        self.vol_ctx: Optional[VolumeMoveContext] = None
        self.csv_file = None
        self.csv_writer = None
        self.csv_unflushed = 0
        self.last_csv_flush = time.perf_counter()
        self.log_file = None
        self.log_unflushed = 0
        self.last_log_flush = time.perf_counter()
        self.log_write_warned = False
        self.win_plan=self.cfg.get('windows113') if self.apply_mode else None
        self.win_started=False

    def start_session(self) -> None:
        for other in sorted(self.outside):
            self.emit(_tr(self.lang,'Starý záznam na jiné jednotce: ','Legacy record on another drive: ')+other+'\n','info')
        if self.cfg.get('x20'):
            self.api._live20={}
            self.api._review={}
            self.session=XRun(self.api,self.cfg,self.target_drive_letter)
            self.session.worker_privs = getattr(self, 'worker_privs', {})
            self.session.verify_guard=self.check_thermal_guard
            self.session.guard12=self.check_thermal_guard
            self.session.retest_progress=self.update_progress
            sm=self.session.data['before']
            if self.apply_mode and active_hold(self.session.db,self.session.disk):
                raise RuntimeError('SMART · Scan V4')
            warn_read113(self.api,sm,self.session.data)
            self.check_sample(sm)
            if not self.apply_mode and self.thermal_guard:
                self.check_thermal_guard(self.target_path, force_now=True, sample=sm)
            if x_health(sm):
                self.emit(smart_warning(self.lang)+'\n','warn')
            if self.win_plan:
                if (sm.get('temp_c') or 0)>=self.thermal_max_c:raise MoveSafetyStop('Windows · '+str(self.thermal_max_c)+' °C')
                if x_disk_id(resolve_volume_info(self.target_path))!=self.win_plan['guid']:raise MoveSafetyStop('Windows · volume')
                windows113(self.session,self.win_plan,False,self.win_step,self.lang)
                check_pause_and_stop(self.api._stop_event,self.api._pause_event)
                if x_disk_id(resolve_volume_info(self.target_path))!=self.win_plan['guid']:raise MoveSafetyStop('Windows · volume')
                fresh=x_smart(self.target_drive_letter)
                self.check_sample(fresh)
                if (fresh.get('temp_c') or 0)>=self.thermal_max_c:raise MoveSafetyStop('Windows · '+str(self.thermal_max_c)+' °C')
                if self.session.opt['safe'] and not self.cfg.get('data_only4') and v4_maintenance():
                    raise MoveSafetyStop(_tr(self.lang,'Po kontrole probíhá údržba Windows. Vyčkej a zopakuj kontrolu.','Windows maintenance after check. Wait and review again.'))
                self.win_started=True
            if self.session.opt['adaptive']:
                self.session.log('Adaptivní práh podle velikosti souboru','Adaptive threshold by file size')
        try:
            with self.api._csv_lock:
                self.csv_file = open(self.api._tmp_csv_path, "w", encoding="utf-8-sig", newline="")
                self.api._active_csv_file = self.csv_file
                self.csv_writer = csv.writer(self.csv_file, delimiter=";")
                self.csv_writer.writerow([
                    "index", "cum_gib", "size_mib", "avg_mb_s", "p5_mb_s",
                    "after_avg_mb_s", "status", "engine", "path",
                ])
                self.csv_file.flush()
        except OSError:
            with self.api._csv_lock:
                self.api._active_csv_file = None
            self.csv_file = None
            self.csv_writer = None

        if self.move_mode:
            self.stats["move_mode"] = "NTFS Move" if self.strict_move else self.strategy.label
            if self.session:
                for row in self.session.db.execute("select id,path,data from journal where stage='PARTIAL_MOVE' and closed=0 order by id desc"):
                    meta=_db_object1322(row["data"])
                    if meta.get("disk")!=self.session.disk or not meta.get("identity"):
                        continue
                    k=(_path_key(row["path"]),int(meta["size"]),int(meta["mtime"]))
                    if k not in self.done_set and k not in self.pending:
                        self.partial.setdefault(k,dict(meta,jid=row["id"],pre_sha=meta.get("sha")))
        if self.apply_mode and self.session:
            for row in self.session.db.execute("select id,path,data from journal where stage='PENDING_VERIFY' and closed=0 order by id"):
                meta=_db_object1322(row['data'])
                if meta.get('disk')!=self.session.disk or not meta.get('identity') or not meta.get('sha'):
                    continue
                k = (_path_key(row['path']),int(meta['size']),int(meta['mtime']))
                self.partial.pop(k,None)
                if self.pending.get(k,{}).get('status')=='sha_mismatch' or self.pending.get(k,{}).get('sha_status')=='sha_mismatch':continue
                self.pending[k]=dict(jid=row['id'],identity=meta['identity'],pre_sha=meta['sha'],
                        disk=self.session.disk,safe=meta.get('safe'),data_only4=meta.get('data_only4'),sha_status=meta.get('reason'),first_mismatch=meta.get('first_mismatch'),retry_sha=meta.get('retry_sha'),
                    size=k[1],mtime_ns=k[2],path=row['path'],engine='ntfs_move')
        if self.use_dry_queue and self.pending:
            selected={(_path_key(c['path']),int(c['size']),int(c['mtime_ns'])) for c in self.dry_snapshot}
            unchecked={(_path_key(c['path']),int(c['size']),int(c['mtime_ns'])) for c in self.dry_all_snapshot if not c.get('enabled',True)}-selected
            for key,rec in self.pending.items():
                path=display_path(rec['path'])
                mismatch=rec.get('status')=='sha_mismatch' or rec.get('sha_status')=='sha_mismatch'
                if key in unchecked and not mismatch and rec.get('sha_status')!='mapping_error':
                    self.emit(_tr(self.lang,'Nevybráno, čeká na ověření: ','Unselected, pending verification: ')+path+'\n','warn')
                    continue
                if rec.get('sha_status')=='mapping_error':
                    raise MoveSafetyStop('APPLY blocked · NTFS mapping · '+path)
                if mismatch or key not in selected:
                    why=_tr(self.lang,'Neshoda SHA-256','SHA-256 mismatch') if mismatch else _tr(self.lang,'Čeká na ověření mimo výběr','Pending outside selection')
                    raise MoveSafetyStop('APPLY blocked · '+why+' · '+path)
        if self.hybrid and (self.cfg.get("move_unavailable") or not self.target_drive_letter):
            self.emit(_tr(self.lang,"[NTFS] Move nedostupný. Pouze běžná data. Pro systémové soubory spusť jako správce na místním NTFS.\n",
                          "[NTFS] Move unavailable. Regular data only. For system files run as administrator on local NTFS.\n"),"warn")
        elif self.apply_mode and self.strategy.supports_move:
            drive = self.target_drive_letter
            if not drive:
                raise RuntimeError(_tr(self.lang, "Metoda NTFS Move vyžaduje lokální oddíl s písmenem jednotky (např. C:\\).", "NTFS Move requires a local volume with a drive letter (e.g. C:\\)."))
            try:
                self.vol_ctx = VolumeMoveContext(drive, self.block_size, lang=self.lang)
                self.vol_ctx.prefer_contiguous = self.cfg.get("prefer_contiguous",True)
                self.emit(
                    _tr(
                        self.lang,
                        f"[NTFS API] Oddíl {drive} otevřen: cluster {self.vol_ctx.cluster_size} B, "
                        f"celkem {self.vol_ctx.total_clusters:,} clusterů.\n",
                        f"[NTFS API] Volume {drive} opened: cluster {self.vol_ctx.cluster_size} B, "
                        f"{self.vol_ctx.total_clusters:,} clusters total.\n",
                    ),
                    "ok",
                )
            except (OSError, RuntimeError) as ve:
                if self.strategy.hybrid:
                    self.emit(_tr(self.lang,f"[NTFS] Move nedostupný ({ve}). Obnovím jen běžná data.\n",
                                  f"[NTFS] Move unavailable ({ve}). Regular data only.\n"),"warn")
                    self.vol_ctx = None
                else:
                    raise
        self.moved_here = set()
        self.pending_here = set()
