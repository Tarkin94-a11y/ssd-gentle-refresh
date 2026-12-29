import datetime
import sqlite3
import threading
from contextlib import closing
from typing import Optional
from app.backup.windows import windows113
from app.core.games import game_settings
from app.core.launcher import watch_games12
from app.core.safety import x_db, x_disk_id, x_health, x_json
from app.core.scanner import scan_summary
from app.core.policy import _trim_volume1322
from app.core.windows import _tr, resolve_volume_info
from app.methods.v2_hybrid import hybrid_report
from app.methods.v4_system import active_hold


class WorkerCompletion:
    def summarize(self) -> None:
        self.emit("\n" + "=" * 86 + "\n", "header")
        if self.use_dry_queue:
            rem_preview = len(self.dry_snapshot) - len(self.done_dry_indices)
            self.emit(_tr(self.lang, f"Zdroj fronty DRY-RUN:  {len(self.dry_snapshot)} položek (zbývá ve frontě: {max(0, rem_preview)})\n", f"DRY-RUN queue source:  {len(self.dry_snapshot)} items (remaining in queue: {max(0, rem_preview)})\n"), "info")
        else:
            self.emit(_tr(self.lang, f"Proskenováno:          {self.stats['scanned_files']} souborů ({self.stats['scanned_bytes'] / (1024**3):.2f} GiB)\n", f"Scanned:               {self.stats['scanned_files']} files ({self.stats['scanned_bytes'] / (1024**3):.2f} GiB)\n"), "info")
        if not self.full_refresh and not self.use_dry_queue:
            self.emit(
                _tr(
                    self.lang,
                    f"Odfiltrovaný jitter:   {self.stats['jitter_files']} souborů "
                    f"({self.stats['jitter_bytes'] / (1024**3):.2f} GiB ušetřeno TBW)\n",
                    f"Filtered jitter:       {self.stats['jitter_files']} files "
                    f"({self.stats['jitter_bytes'] / (1024**3):.2f} GiB TBW saved)\n",
                ),
                "info",
            )
        self.emit(_tr(self.lang, f"Cílové (studené/Full): {self.stats['cold_files']} souborů ({self.stats['cold_bytes'] / (1024**3):.2f} GiB)\n", f"Target (cold/Full):    {self.stats['cold_files']} files ({self.stats['cold_bytes'] / (1024**3):.2f} GiB)\n"), "cold")
        if self.apply_mode:
            self.emit(
                _tr(
                    self.lang,
                    f"Dokončeno:             {self.stats['refreshed_files']} souborů (celkové zápisy {self.stats['refreshed_bytes'] / (1024**3):.2f} GiB) "
                    f"[V1 Replace: {self.stats['replaced_files']}, NTFS Move: {self.stats['moved_files']}]\n",
                    f"Completed:             {self.stats['refreshed_files']} files (total writes {self.stats['refreshed_bytes'] / (1024**3):.2f} GiB) "
                    f"[V1 Replace: {self.stats['replaced_files']}, NTFS Move: {self.stats['moved_files']}]\n",
                ),
                "ok",
            )
            if self.move_mode:
                for label,count,gib in hybrid_report(self.stats,self.lang):
                    self.emit(f"{label}: {count} · {gib:.3f} GiB\n","info")
                if self.stats["integrity_errors"]:
                    self.emit(f"SHA-256 · {self.stats['integrity_errors']}\n","err")
            if self.stats["moved_unverified"]:
                self.emit(_tr(self.lang, f"NTFS Move bez potvrzené SHA:     {self.stats['moved_unverified']} souborů\n", f"NTFS Move (SHA unverified):    {self.stats['moved_unverified']} files\n"), "warn")
            if self.stats["partial_moves"]:
                self.emit(_tr(self.lang, f"Částečné NTFS Move:    {self.stats['partial_moves']} přerušených přesunů\n", f"Partial NTFS Moves:    {self.stats['partial_moves']} interrupted moves\n"), "warn")
            if self.stats["recovered_replace_warnings"]:
                self.emit(_tr(self.lang, f"Recovery ReplaceFileW: {self.stats['recovered_replace_warnings']} souborů (zkontroluj ACL/ADS/~RF*.tmp)\n", f"ReplaceFileW recovery: {self.stats['recovered_replace_warnings']} files (check ACL/ADS/~RF*.tmp)\n"), "warn")
            if self.stats["modified_skipped"]:
                self.emit(_tr(self.lang, f"Změněno za běhu:       {self.stats['modified_skipped']} souborů bezpečně přeskočeno\n", f"Modified mid-run:      {self.stats['modified_skipped']} files safely skipped\n"), "warn")
            if self.stats["skipped_missing"]:
                self.emit(_tr(self.lang, f"Chybějící soubory:     {self.stats['skipped_missing']} souborů od DRY-RUN zmizelo\n", f"Missing files:         {self.stats['skipped_missing']} files gone since DRY-RUN\n"), "warn")
            if self.stats["skipped_avg_only"]:
                self.emit(_tr(self.lang, f"Přeskočeno (avg-only): {self.stats['skipped_avg_only']} souborů s avg nad prahem\n", f"Skipped (avg-only):    {self.stats['skipped_avg_only']} files with avg above threshold\n"), "info")
            if self.stats["resident_skipped"]:
                self.emit(_tr(self.lang, f"Residentní v $MFT:     {self.stats['resident_skipped']} malých souborů\n", f"Resident in $MFT:      {self.stats['resident_skipped']} tiny files\n"), "info")
            if self.stats["immovable_skipped"]:
                self.emit(_tr(self.lang, f"Nepřesunutelné jádrem: {self.stats['immovable_skipped']} souborů (zamčeno OS)\n", f"Immovable by kernel:   {self.stats['immovable_skipped']} files (locked by OS)\n"), "warn")
            if self.stats["tbw_skipped"]:
                self.emit(_tr(self.lang, f"Přeskočeno (zbýv. TBW):{self.stats['tbw_skipped']} souborů\n", f"Skipped (rem. TBW):    {self.stats['tbw_skipped']} files\n"), "warn")
            if self.stats["tbw_oversized_skipped"]:
                self.emit(_tr(self.lang, f"Přeskočeno (nad limit):{self.stats['tbw_oversized_skipped']} souborů > {self.cfg['max_write_gb']:.1f} GiB\n", f"Skipped (over limit):  {self.stats['tbw_oversized_skipped']} files > {self.cfg['max_write_gb']:.1f} GiB\n"), "warn")
            if self.stats["log_skipped"]:
                self.emit(_tr(self.lang, f"Přeskočeno z logu:     {self.stats['log_skipped']} souborů\n", f"Skipped from log:      {self.stats['log_skipped']} files\n"), "info")
            if self.stats["cloud_apply_skipped"]:
                self.emit(_tr(self.lang, f"Cloud-sync (bez zp):   {self.stats['cloud_apply_skipped']} souborů\n", f"Cloud-sync (no write): {self.stats['cloud_apply_skipped']} files\n"), "warn")
        elif not self.full_refresh:
            can_publish_dry_sum = (not (self.strict_move and (not self.scan_completed_ok or self.stopped_by_user or self.safety_reason or self.stats["errors"])) and not self.cfg.get("xmode") and not self.root_blocked_onedrive and not self.unreadable_dirs and (self.scan_completed_ok or self.stopped_by_user))
            if not can_publish_dry_sum:
                self.emit(
                    _tr(
                        self.lang,
                        "Fronta pro APPLY:      Uložená fronta zůstala zachována (neúplný nebo přeskočený sken).\n",
                        "Queue for APPLY:       Saved queue preserved (incomplete or skipped scan).\n",
                    ),
                    "warn",
                )
            elif self.dry_candidates:
                q_gib = sum(int(c["size"]) for c in self.dry_candidates) / (1024 ** 3)
                tag_stop = _tr(self.lang, " (z přerušeného DRY-RUN)", " (from incomplete DRY-RUN)") if self.stopped_by_user else ""
                self.emit(
                    _tr(
                        self.lang,
                        f"Fronta pro APPLY:      Uloženo {len(self.dry_candidates)} studených souborů "
                        f"({q_gib:.2f} GiB){tag_stop} — při APPLY nebude nutné znovu skenovat disk.\n",
                        f"Queue for APPLY:       Saved {len(self.dry_candidates)} cold files "
                        f"({q_gib:.2f} GiB){tag_stop} — APPLY will not need to re-scan the drive.\n",
                    ),
                    "ok",
                )
            elif not self.stopped_by_user:
                self.emit(_tr(self.lang, "Fronta pro APPLY:      0 studených souborů.\n", "Queue for APPLY:       0 cold files.\n"), "info")
            else:
                self.emit(_tr(self.lang, "Fronta pro APPLY:      Uložená fronta zůstala zachována (DRY-RUN zastaven bez nálezů).\n", "Queue for APPLY:       Saved queue preserved (DRY-RUN stopped with no hits).\n"), "info")
        if self.stats["hardlink_dedup"]:
            self.emit(_tr(self.lang, f"Deduplikace hardlinků: {self.stats['hardlink_dedup']} odkazů přeskočeno\n", f"Hardlink dedup:        {self.stats['hardlink_dedup']} links skipped\n"), "info")
        if self.file_pass and not self.full_refresh:
            if self.unreadable_dirs:
                self.emit(_tr(self.lang,'Nepřístupné cesty','Inaccessible paths')+f' · {len(self.unreadable_dirs)}\n','warn')
            self.stats['used_snapshot_bytes']=self.used_snapshot
            self.emit(scan_summary(self.stats,self.used_snapshot,self.lang),'info')
        if self.stats["locked_read_skipped"]:
            self.emit(_tr(self.lang, f"Zamčeno pro měření:    {self.stats['locked_read_skipped']} souborů\n", f"Locked for reading:    {self.stats['locked_read_skipped']} files\n"), "warn")
        self.emit(_tr(self.lang, f"Cloud-only přeskočeno: {self.stats['cloud_skipped']} položek (bez stahování)\n", f"Cloud-only skipped:    {self.stats['cloud_skipped']} items (no download)\n"), "info")
        self.emit(_tr(self.lang, f"Chyby:                 {self.stats['errors']}\n", f"Errors:                {self.stats['errors']}\n"), "err" if self.stats["errors"] else "info")
        if self.tbw_limit_reached:
            self.emit(_tr(self.lang, "Poznámka:              Byl dosažen nastavený TBW limit (dalším spuštěním navážeš).\n", "Note:                  TBW limit reached (next run will resume).\n"), "warn")
        if self.stats["tbw_oversized_skipped"]:
            self.emit(_tr(self.lang, "Poznámka:              Některé soubory jsou větší než celý nastavený TBW limit.\n", "Note:                  Some files exceed the entire TBW limit.\n"), "warn")

        if self.slowest_heap:
            top_slowest = sorted((item[3] for item in self.slowest_heap), key=lambda r: (r["p5"], r["avg"]))
            self.emit(_tr(self.lang, "\n15 nejpomalejších změřených souborů (dle P5):\n", "\n15 slowest measured files (by P5):\n"), "header")
            for rec in top_slowest:
                self.emit(
                    f"  P5 {rec['p5']:6.0f} | avg {rec['avg']:6.0f} MB/s | "
                    f"{rec['size_mib']:8.1f} MiB | {rec['path']}\n",
                    "info",
                )

        self.final_msg = _tr(self.lang, "Běh zastaven uživatelem." if self.stopped_by_user else "Hotovo.", "Run stopped by user." if self.stopped_by_user else "Done.")
        if self.safety_reason:
            self.final_msg = self.safety_reason
        elif not self.move_mode and not self.stopped_by_user and self.stats["errors"]:
            self.final_msg=_tr(self.lang,"Dokončeno s chybami. Zkontroluj výstup.","Completed with errors. Check the log.")
        elif self.apply_mode and not self.stopped_by_user and (self.stats["waiting_move"] or self.stats["pending_verify"]):
            self.final_msg = _tr(self.lang,"NTFS · část souborů čeká na Move nebo ověření.","NTFS · some files await Move or verification.")
        elif self.move_mode and not self.stopped_by_user and (self.stats["errors"] or self.stats["still_locked"] or self.stats["partial_moves"] or self.stats["modified_skipped"] or self.stats["immovable_skipped"]):
            self.final_msg = _tr(self.lang,"NTFS · zkontroluj chyby a zamčené soubory.","NTFS · check errors and locked files.")
        if not self.safety_reason and not self.stopped_by_user and not self.tbw_limit_reached and not self.root_blocked_onedrive:
            if self.file_pass:
                self.update_progress(cur_phase=_tr(self.lang,'Dokončeno','Done'))
                with self.api._lock:self.api._progress['finished']=bool(self.scan_completed_ok and not self.stats['errors'] and not self.unreadable_dirs)
            elif self.prog_mode == "exact":
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase=_tr(self.lang, "Dokončeno", "Done"), force_pct=100.0)
            else:
                self.prog_mode = "done"
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase=_tr(self.lang, "Dokončeno", "Done"), force_pct=100.0)
        else:
            self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

        self.launch_auto_trim_drive = None
        if (
            self.auto_trim and not self.safety_reason and not self.stats["errors"]
            and not self.stats["pending_verify"] and not (self.move_mode and (self.stats["errors"] or self.stats["partial_moves"]))
            and not (self.session and self.session.data.get("stop_low"))
            and not (self.session and self.session.strict and (self.stats['errors'] or self.api._stop_event.is_set() or self.tbw_limit_reached))
            and self.apply_mode
            and not self.stopped_by_user
            and not self.api._closing
            and self.stats["refreshed_files"] > 0
        ):
            if self.target_drive_letter and self.api._admin_mode and str(self.cfg.get("fs_type")).upper() == "NTFS":
                self.launch_auto_trim_drive = self.target_drive_letter
                self.emit(_tr(self.lang, f"[AUTO-TRIM] Po dokončení APPLY automaticky spouštím defrag {self.target_drive_letter} /L...\n", f"[AUTO-TRIM] Automatically running defrag {self.target_drive_letter} /L after APPLY...\n"), "header")
            elif not self.api._admin_mode:
                self.emit(_tr(self.lang, "[AUTO-TRIM] Vyžaduje spuštění jako Správce — přeskočeno.\n", "[AUTO-TRIM] Requires Administrator privileges — skipped.\n"), "warn")
            else:
                self.emit(_tr(self.lang, "[AUTO-TRIM] Cíl není lokální oddíl — přeskočeno.\n", "[AUTO-TRIM] Target is not a local volume — skipped.\n"), "warn")

    def finalize(self) -> None:
        def report_fault(exc):
            self.stats["errors"] += 1
            self.launch_auto_trim_drive = None
            try:
                self.api._emit_log(f"[Report] {exc}\n", "err")
            except Exception:
                pass

        try:
            if self.session and self.session.opt.get('game_root') and self.apply_mode and hasattr(self.session,'game_snapshot'):
                try:watch_games12(self.session,True)
                except Exception as exc:
                    self.launch_auto_trim_drive=None
                    self.session.data['launcher_warning12']=str(exc)
                    self.final_msg+=' · '+_tr(self.lang,'Ověř integritu hry v klientovi.','Verify the game in its launcher.')
            if self.session:
                self.session.data['complete12']=bool(not self.apply_mode and self.scan_completed_ok and not self.stopped_by_user and not self.safety_reason and not self.stats['errors'] and not self.root_blocked_onedrive and not self.unreadable_dirs)
                if self.session.opt['safe']:
                    self.session.data['clean_scan4']=bool(not self.apply_mode and not self.cfg.get('xmode') and self.scan_completed_ok and not self.stopped_by_user and not self.safety_reason and not self.stats['errors'] and not self.root_blocked_onedrive and not self.unreadable_dirs)
                if self.win_started:
                    verified=False
                    try:
                        if not self.safety_reason and not self.api._stop_event.is_set() and not self.api._closing:
                            verified=windows113(self.session,self.win_plan,True,self.win_step,self.lang)
                    except Exception:pass
                    if not verified:
                        self.final_msg+=_tr(self.lang,' · Zkontroluj Windows, ověření po obnově neúplné nebo s nálezem.',' · Check Windows, post-check incomplete or flagged.')
                        self.launch_auto_trim_drive=None
                    if self.session.data.get('windows113'):
                        self.emit('Windows · '+x_json(self.session.data['windows113'])+'\n','info' if verified else 'warn')
                if self.session.data.get('protected_paths'):
                    self.emit(_tr(self.lang,'Ochrana systému · vynecháno: ','System protection · skipped: ')+str(self.session.data['protected_paths'])+'\n','info')
        except Exception as exc:
            report_fault(exc)
        finished_scan = False
        if self.session:
            try:
                self.session.finish(self.stats,self.final_msg)
                finished_scan = True
                if self.session.strict and self.session.data.get('warning'):
                    self.safety_reason=self.final_msg=self.session.data['status']
                    self.launch_auto_trim_drive=None
                    if not self.apply_mode:
                        self.api._review=dict(mode="DRY-RUN",id=self.session.id,stats=self.stats,warning=True)
            except Exception as exc:
                report_fault(exc)
                if self.session.strict:
                    self.safety_reason=self.final_msg=_tr(self.lang,"Neúplný závěrečný report.","Incomplete final report.")

        def close_resource(resource):
            if resource is not None:
                try:
                    resource.close()  # File.close also flushes buffered data.
                except Exception as exc:
                    report_fault(exc)

        close_resource(self.log_file)
        with self.api._csv_lock:
            self.api._active_csv_file = None
        close_resource(self.csv_file)
        close_resource(self.vol_ctx)
        if self.api._closing:
            self.api._cleanup_temp()
        with self.api._lock:
            if self.apply_mode and getattr(self.api,'_diag_files',None):
                self.api._diag_files = dict(self.api._diag_files, stale15=True)
            if self.use_dry_queue and self.dry_queue_started:
                remaining = [
                    cand for idx, cand in enumerate(self.dry_all_snapshot)
                    if idx not in self.done_dry_indices
                ]
                if remaining and self.dry_meta_in is not None:
                    updated_meta = dict(self.dry_meta_in)
                    updated_meta["count"] = len(remaining)
                    updated_meta["total_bytes"] = sum(int(c.get("size", 0)) for c in remaining)
                    updated_meta["stopped"] = bool((self.strict_move and not self.scan_completed_ok) or self.safety_reason or self.stopped_by_user or self.tbw_limit_reached or self.dry_meta_in.get("stopped"))
                    self.api._last_dry_candidates = remaining
                    self.api._last_dry_meta = updated_meta
                else:
                    self.api._last_dry_candidates = []
                    self.api._last_dry_meta = None
                self.api._save_dry_queue_locked()
                self.api._dry_queue_ver += 1
            elif not self.apply_mode and not self.full_refresh and not self.cfg.get("xmode"):
                can_publish_dry = (not self.root_blocked_onedrive and not self.unreadable_dirs and (self.scan_completed_ok or self.stopped_by_user))
                if self.strict_move and (not can_publish_dry or not self.scan_completed_ok or self.stopped_by_user or self.safety_reason or self.stats["errors"]):
                    can_publish_dry=False
                    if self.api._last_dry_meta and self.api._last_dry_meta.get("protected"):
                        self.api._last_dry_meta["stopped"]=True
                        self.api._save_dry_queue_locked()
                        self.api._dry_queue_ver+=1
                    if not self.safety_reason:
                        self.final_msg=_tr(self.lang,"Neúplný chráněný Scan. Zopakuj měření.","Incomplete protected Scan. Scan again.")
                scan_id = None
                if (can_publish_dry and finished_scan and self.scan_completed_ok and not self.stopped_by_user
                        and not self.safety_reason and not self.stats["errors"] and not self.session.data.get("warning")
                        and getattr(self.session, "diag", None)):
                    scan_id = self.session.id
                    self.api._diag_files = dict(self.session.diag, run_id=scan_id, complete=True)
                if can_publish_dry:
                    if self.session and self.scan_completed_ok and not self.stopped_by_user:
                        self.api._review=dict(mode='DRY-RUN',id=self.session.id,stats=self.stats,warning=bool(x_health(self.session.data['before']) or self.session.data.get('warning') or self.session.data.get('alarm')))
                    if self.dry_candidates:
                        self.api._last_dry_candidates = self.dry_candidates
                        self.api._last_dry_meta = {
                            "scan_run_id": scan_id,
                            "min_age":self.cfg['x20'].get('min_age',0) if self.cfg.get('x20') else 0,
                            **(game_settings(self.session.opt) if self.session and self.session.opt.get('game_root') else {}),
                            "full4":bool(self.cfg.get('full4')),
                            "analysis4":{k:v for k,v in self.stats.items() if k.startswith('skip_') or k=='used_snapshot_bytes'} if self.cfg.get('full4') else {},
                             "v4_scan":1,"disk":self.cfg.get('disk20'),"protected":bool(self.session and self.session.strict),"safe":bool(self.session and self.session.opt['safe']),
                            "selective":bool(self.session and self.session.opt['selective']),"block_mb":self.cfg['block_mb'],
                            "target": self.target_path,
                            "threshold": self.threshold,
                            "min_size_mb": self.cfg["min_size_mb"],
                            "method": self.method,
                            "include_system": self.include_system,
                            "skip_onedrive": self.skip_onedrive,
                            "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                            "stopped": bool(self.stopped_by_user),
                            "count": len(self.dry_candidates),
                            "total_bytes": sum(int(c.get("size", 0)) for c in self.dry_candidates),
                        }
                        self.api._save_dry_queue_locked()
                        self.api._dry_queue_ver += 1
                    elif not self.stopped_by_user:
                        self.api._last_dry_candidates = []
                        self.api._last_dry_meta = None
                        self.api._save_dry_queue_locked()
                        self.api._dry_queue_ver += 1

        if self.api._queue_error and ((self.use_dry_queue and self.dry_queue_started) or (not self.apply_mode and not self.full_refresh and not self.cfg.get("xmode"))):
            self.emit(self.api._queue_error+"\n","err")
            self.final_msg=self.api._queue_error
            self.launch_auto_trim_drive=None

    def finish_trim(self) -> None:
        do_auto_trim = False
        if self.launch_auto_trim_drive:
            try:
                current=resolve_volume_info(self.launch_auto_trim_drive+'\\')
                with closing(x_db(self.api)) as db:
                    if (not _trim_volume1322(current,self.cfg.get('trim_volume',{}),self.launch_auto_trim_drive) or (self.cfg.get('disk20') and x_disk_id(current)!=self.cfg['disk20']) or
                        active_hold(db,x_disk_id(current))):
                        raise ValueError('Volume changed or blocked')
            except (OSError,ValueError,sqlite3.Error) as err:
                self.emit('[Auto-TRIM] '+str(err)+'\n','warn')
                self.launch_auto_trim_drive=None
        if self.launch_auto_trim_drive:
            with self.api._lock:
                if not self.api._closing and not self.api._stop_event.is_set():
                    do_auto_trim = True
        auto_trim_started = False
        auto_trim_err: Optional[Exception] = None
        if do_auto_trim:
            with self.api._lock:
                if not self.api._closing and not self.api._stop_event.is_set():
                    self.api._stats = dict(self.stats)
                    self.api._running = True
                    self.api._job_kind = "trim"
                    self.api._status = _tr(self.lang, f"Auto-TRIM na {self.launch_auto_trim_drive}...", f"Auto-TRIM on {self.launch_auto_trim_drive}...")
                    self.api._current_file = f"defrag {self.launch_auto_trim_drive} /L /U /V"
                    prev_tbw_used = self.api._progress.get("tbw_used_bytes", 0)
                    prev_tbw_lim = self.api._progress.get("tbw_limit_bytes", 0)
                    prev_done = self.api._progress.get("done_bytes", 0)
                    self.api._progress = self.api._empty_progress()
                    self.api._progress["mode"] = "indeterminate"
                    self.api._progress["apply_mode"] = True
                    self.api._progress["done_bytes"] = prev_done
                    self.api._progress["tbw_used_bytes"] = prev_tbw_used
                    self.api._progress["tbw_limit_bytes"] = prev_tbw_lim
                    self.api._progress["cur_phase"] = "Auto-TRIM"
                    self.api._pause_event.clear()
                    try:
                        t_trim = threading.Thread(target=self.api._worker_trim, args=(self.launch_auto_trim_drive,self.cfg["trim_volume"]), daemon=True)
                        self.api._worker_thread = t_trim
                        t_trim.start()
                        auto_trim_started = True
                    except BaseException as e_auto:
                        auto_trim_err = e_auto
                        self.api._worker_thread = None
        if not auto_trim_started:
            if auto_trim_err is not None:
                self.emit(
                    _tr(
                        self.lang,
                        f"[AUTO-TRIM CHYBA] Nepodařilo se spustit vlákno TRIM: {auto_trim_err}\n",
                        f"[AUTO-TRIM ERROR] Failed to start TRIM thread: {auto_trim_err}\n",
                    ),
                    "err",
                )
                self.final_msg = _tr(
                    self.lang,
                    f"{self.final_msg} (Auto-TRIM selhal: {auto_trim_err})",
                    f"{self.final_msg} (Auto-TRIM failed: {auto_trim_err})",
                )

            self.api._release_active_disk_mutex()
            with self.api._lock:
                self.api._running = False
                self.api._worker_thread = None
                self.api._job_kind = ""
                self.api._status = self.final_msg
                self.api._progress['finished']=bool(self.scan_completed_ok and not self.stopped_by_user and not self.safety_reason and not self.tbw_limit_reached and not self.stats['errors'] and not self.unreadable_dirs and not self.root_blocked_onedrive)
                self.api._current_file = ""
                self.api._stats = dict(self.stats)
                self.api._pause_started_at = None
                self.api._paused_accum_s = 0.0
                if self.api._progress.get("mode") == "indeterminate":
                    self.api._progress["mode"] = "done"
                self.api._progress["cur_file_pct"] = None
                self.api._progress["eta_s"] = None
            self.api._pause_event.clear()
