from contextlib import contextmanager
import datetime
import os
import time
from typing import Any, Dict, Optional
from app.core.launcher import watch_games12
from app.core.locking import x_guard, x_locked
from app.core.policy import check_write_location
from app.core.paths import _path_key, check_pause_and_stop
from app.core.safety import queue_volume, x_fingerprint, x_phase
from app.core.scanner import confirm_slow_zone, scan_file_blocks
from app.core.windows import (
    MoveSafetyStop, SourceModifiedError, StopRequested, _tr, resolve_volume_info,
)
from app.core.ntfs import MoveBudgetExceeded, check_move_handle, format_trigger_tag, move_file_via_ntfs
from app.methods.v4_system import v4_data, v4_hold


class WorkerMove:
    def _stop_integrity(self, reason, message, sample, report=None):
        # A diagnostic failure must never downgrade an integrity stop to a file error.
        self.launch_auto_trim_drive = None
        self.safety_reason = message
        failures = []
        try:
            if self.session is None:
                raise RuntimeError("No integrity journal")
            self.session.data['alarm'] = v4_hold(self.session.db, self.session.disk, sample, reason)
        except Exception as exc:
            self.api._integrity_storage_failed = True
            failures.append(f"integrity journal: {exc}")
        if report is not None:
            try:
                report()
            except Exception as exc:
                self.stats['report_errors'] = self.stats.get('report_errors', 0) + 1
                failures.append(f"report: {exc}")
        raise MoveSafetyStop(" · ".join([message, *failures]))

    @contextmanager
    def move_report(self, path, *, journal=False):
        """A committed move must never be treated as a failed write or a sharing violation."""
        try:
            yield
        except (MoveSafetyStop, StopRequested):
            raise
        except Exception as exc:
            self.stats["errors"] += 1
            self.stats["report_errors"] = self.stats.get("report_errors", 0) + 1
            message = _tr(self.lang, "Přesun dokončen, chyba reportu", "Move complete, reporting failed")
            try:
                self.api._emit_log(f"[NTFS] {message} · {path} · {exc}\n", "err")
            except Exception:
                pass
            if journal:
                raise MoveSafetyStop(f"{message} · {path} · {exc}") from exc

    def verify_pending(self):
        file = self.current_file
        key = (_path_key(file.clean_path),file.file_size,file.mtime_ns)
        rec = self.pending.get(key)
        if not rec:
            return False
        try:
            if key not in self.pending_here:
                self.pending_here.add(key)
                self.stats["pending_verify"] += 1
                self.stats["pending_bytes"] += file.file_size
                self.stats["moved_unverified"] += 1
            if rec.get('sha_status')=='sha_mismatch' or rec.get('status')=='sha_mismatch':
                self._stop_integrity('SHA-256 mismatch', 'SHA-256 · '+file.clean_path,
                    dict(path=file.clean_path, expected=rec.get('pre_sha'),
                         first_mismatch=rec.get('first_mismatch'), retry_sha=rec.get('retry_sha')))
            if rec.get('sha_status')=='mapping_error':
                self._stop_integrity('Mapping error / manual verification required',
                    'NTFS mapping · '+file.clean_path, dict(path=file.clean_path, expected=rec.get('pre_sha')))
            with x_locked(file.win_path,rec["identity"]):
                speed,_,_,n,digest = scan_file_blocks(
                    file.win_path,self.buf,self.block_size,self.api._stop_event,self.api._pause_event,
                    use_backup_semantics=self.use_backup_semantics,compute_sha=True,file_size_hint=file.file_size,
                    scan_identity=rec["identity"],progress_cb=self.make_file_cb(file.file_size,file.clean_path))
                if digest != rec["pre_sha"] or n != file.file_size:
                    self.stats["integrity_errors"] += 1
                    self.stats["integrity_bytes"] += file.file_size
                    if n==file.file_size and digest:
                        self._stop_integrity('SHA-256 mismatch', 'SHA-256 · '+file.clean_path,
                            dict(path=file.clean_path, expected=rec['pre_sha'], retry_sha=digest))
                    raise MoveSafetyStop(f"SHA-256 · {file.clean_path} · {rec['pre_sha']} / {digest}")
                x_guard(file.win_path,rec["identity"])
                result = dict(rec,disk=self.session.disk if self.session else self.cfg.get('disk20'),status="refreshed",sha_status="ok",sha_verified=True,sha256=digest,
                              after_avg=speed,ts=datetime.datetime.now().isoformat(timespec="seconds"),detail="")
                self.write_jsonl_record(result)
                if self.log_file: self.log_file.flush()
                if self.session:
                    self.session.measure=dict(sha='ok',verified_only=True)
                    self.session.save(file.clean_path,file.file_size,file.mtime_ns,rec.get("before_avg"),rec.get("before_p5"),speed,"verified_only")
                    if rec.get('jid'):
                        self.session.db.execute("update journal set closed=1,stage='COMPLETED' where id=? and path=? and stage='PENDING_VERIFY'",(rec['jid'],file.clean_path))
                        self.session.db.commit()
                self.stats["verify_only"] += 1
                self.stats["verify_bytes"] += file.file_size
                self.stats["pending_verify"] -= 1
                self.stats["pending_bytes"] -= file.file_size
                self.stats["moved_unverified"] -= 1
                if key in self.moved_here:
                    self.stats["refreshed_files"] += 1
                    self.stats["moved_files"] += 1
                    self.stats["verified_moves"] += 1
                    self.stats["verified_move_bytes"] += rec["moved_bytes"]
                if self.retrying:
                    self.stats["retry_success"] += 1
                    self.stats["retry_bytes"] += file.file_size
                self.pending.pop(key,None)
                if self.use_dry_queue:self.done_dry_indices.add(file.item_idx)
        except (OSError,SourceModifiedError) as err:
            self.check_media(err,file.clean_path)
            if not self.defer_locked(err):
                self.stats["errors"] += 1
                self.emit(f"[NTFS SHA] {file.clean_path} · {err}\n","warn")
        else:
            with self.move_report(file.clean_path):
                self.write_csv_row(self.alloc_pt_id(),self.prog_done_bytes/2**30,file.file_size/2**20,None,None,speed,"verified_only","NTFS SHA",file.clean_path)
                self.emit(f"[NTFS SHA OK] {file.clean_path}\n","ok")
        return True

    def move_candidate(self, progress):
        file = self.current_file
        return self.guarded_move(
            file.win_path, file.clean_path, file.file_size, file.mtime_ns, file.avg_mb,
            file.p5_mb, file.cur_pt_id, file.cum_gib, progress_cb=progress,
        )

    def guarded_move(self, win_p, clean_p, fsize, orig_mtime_ns, *args, **kwargs):
        file = self.current_file
        if self.cfg.get('queue_volume') and queue_volume(resolve_volume_info(clean_p))!=self.cfg['queue_volume']:
            raise MoveSafetyStop('Volume ID')
        st = os.lstat(win_p)
        if (st.st_size,st.st_mtime_ns) != (fsize,orig_mtime_ns):
            raise SourceModifiedError(_tr(self.lang,"Změna před Move, zopakuj měření.","Changed before Move, scan again."))
        if self.cfg.get('data_only4') and not v4_data(clean_p,st.st_nlink):raise SourceModifiedError('V4 Users')
        snap = x_fingerprint(st)
        if file.identity and file.identity != snap:
            raise SourceModifiedError("File ID")
        if st.st_dev != os.stat(self.target_drive_letter + "\\").st_dev:
            raise SourceModifiedError("Volume ID")
        with x_locked(win_p,snap) as handle:
            links = check_move_handle(handle,snap)
            check_write_location(handle,self.cfg.get('write_policy'),False, max(st.st_nlink, links or 0))
            return self.execute_ntfs_move(win_p,clean_p,fsize,orig_mtime_ns,*args,
                                     locked_handle=handle,snapshot=snap,**kwargs)

    def execute_ntfs_move(self,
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
        file = self.current_file
        assert self.vol_ctx is not None

        trig_lbl, trig_short = format_trigger_tag(
            before_avg, before_p5, self.trig_thresh, self.trig_p5_thresh, self.full_refresh, self.avg_only
        )
        if self.use_dry_queue and file.cand.get("trigger") == "ISO":
            trig_lbl = trig_short = "ISO"
        trig_suffix = f" | {trig_lbl}" if trig_lbl else ""

        def _sub_cb(lo: float, hi: float, label: str):
            if progress_cb is None:
                return None
            def _inner(frac: float, _ph: str) -> None:
                progress_cb(lo + (hi - lo) * max(0.0, min(1.0, frac)), label)
            return _inner

        pre_sha: Optional[str] = None
        if self.verify_move_sha:
            try:
                pre_avg, pre_p5, _, pre_bytes, pre_sha = scan_file_blocks(
                    win_p, self.buf, self.block_size, self.api._stop_event, self.api._pause_event,
                    use_backup_semantics=self.use_backup_semantics,
                    compute_sha=True,
                    file_size_hint=fsize,scan_identity=snapshot,
                    progress_cb=_sub_cb(0.0, 0.25, "Pre-SHA"),pre_bins=self.session.pre_bins if self.session else None,
                )
            except StopRequested:
                raise
            except OSError as err:
                self.check_media(err,clean_p)
                raise
            if not pre_sha or pre_bytes != fsize:
                raise SourceModifiedError(_tr(self.lang,"Neúplné čtení před Move.","Incomplete pre-move read."))

        if self.session and self.session.strict:
            if not pre_sha:raise SourceModifiedError(_tr(self.lang,'Chybí SHA před přesunem','Missing pre-move SHA'))
            x_guard(win_p,file.identity)
            if self.session.opt['safe']:
                before_avg, before_p5 = self.strategy.recheck(
                    self, pre_sha, pre_avg, pre_p5, before_avg, before_p5,
                )
            if self.session.opt['selective']:
                # Every selected block must still be slow just before moving.
                for start,end in file.cand['ranges']:
                    for offset in range(start,end,self.block_size):
                        check_pause_and_stop(self.api._stop_event,self.api._pause_event)
                        if confirm_slow_zone(win_p,offset,self.buf,self.block_size,use_backup_semantics=self.use_backup_semantics)>=(self.threshold if file.cand['avg']<self.threshold else self.threshold*.6):
                            raise SourceModifiedError(_tr(self.lang,'Pomalý rozsah se nepotvrdil.','Slow range not confirmed.'))
            self.check_thermal_guard(clean_p,force_now=True)
        x_guard(win_p,snapshot)
        check_move_handle(locked_handle,snapshot)
        entry_key=(_path_key(clean_p),fsize,orig_mtime_ns)
        old=self.partial.get(entry_key)
        previous=[]
        # A freshly measured and explicitly confirmed queue may start from scratch
        # if a prior checkpoint cannot be authenticated.
        superseded = None
        if old and self.use_dry_queue and self.ignore_log and int(file.cand.get("scan_ns",0)) > int(old.get("checkpoint_ns",0)):
            superseded=old.get("jid")
            old=None
        if old:
            if (not pre_sha or old.get("pre_sha")!=pre_sha or old.get("identity")!=snapshot
                    or old.get("cluster_size")!=self.vol_ctx.cluster_size or old.get("spans")!=file.move_spans):
                raise SourceModifiedError(_tr(self.lang,"Nelze ověřit částečný přesun. Zopakuj Scan.",
                                              "Cannot verify partial move. Scan again."))
            previous=[tuple(x) for x in old.get("completed",[])]
            if not previous:
                raise SourceModifiedError("Missing VCN checkpoint")
        audit=dict(size=fsize,previous=previous,done=[],verify=self.cfg.get("verify_clusters",True))
        if self.session:watch_games12(self.session,True)
        x_phase('MOVING',sha=pre_sha,spans=file.move_spans)
        self.set_status(_tr(self.lang, "NTFS Move (jádro)", "NTFS Move (kernel)"), clean_p, self.stats)
        size_mib = fsize / (1024 * 1024)
        moved_acc = [0]
        mv_chunk_acc = [0]
        try:
            mv_lo = 0.25 if (self.verify_move_sha and pre_sha is not None) else 0.0
            mv_hi = 0.75 if (self.verify_move_sha and pre_sha is not None) else 1.0
            file.move_started = True
            moved_bytes, is_resident = move_file_via_ntfs(
                win_p, self.vol_ctx, self.api._stop_event, self.api._pause_event, moved_acc,
                progress_cb=_sub_cb(mv_lo, mv_hi, "NTFS Move"),
                lang=self.lang,
                chunk_cb=self.make_write_chunk_cb(clean_p, mv_chunk_acc),
                locked_handle=locked_handle,budget_bytes=self.max_write_bytes-self.stats['refreshed_bytes'],audit=audit,
                **({'spans':file.move_spans} if file.move_spans is not None else {}),
            )
        except BaseException as exc:
            partial_bytes = moved_acc[0]
            if not partial_bytes and audit.get("io_attempted") is False:
                if self.session:
                    self.session.settle_attempt132(clean_p, before_move=True)
                if previous and isinstance(exc, MoveBudgetExceeded):
                    self.tbw_limit_reached = True
                    self.stats["tbw_skipped"] += 1
                    self.write_csv_row(pt_id if pt_id is not None else self.alloc_pt_id(), cum_gib,
                                       size_mib, before_avg, before_p5, None, "skipped_tbw", "NTFS Move", clean_p)
                    file.file_csv_written = True
                    self.emit(f"[TBW] {exc} · {clean_p}\n", "warn")
                    return False
            if partial_bytes > 0:
                self.stats["partial_moves"] += 1
                self.stats["refreshed_bytes"] += partial_bytes
                self.bytes_since_cooldown += max(0, partial_bytes - mv_chunk_acc[0])
                self.write_jsonl_record({
                    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                    "status": "partial_move",
                    "identity":snapshot,"pre_sha":pre_sha,"spans":file.move_spans,
                    "jid":self.session.jid if self.session else None, "checkpoint_ns":time.time_ns(),
                    "cluster_size":self.vol_ctx.cluster_size,"completed":sorted(previous+audit["done"]),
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
                if self.log_file: self.log_file.flush()
                if self.session:
                    self.session.phase("PARTIAL_MOVE",completed=sorted(previous+audit["done"]),
                                  identity=snapshot,cluster_size=self.vol_ctx.cluster_size,
                                  checkpoint_ns=time.time_ns())
                    if previous and old.get("jid"):
                        self.session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                           (old["jid"],clean_p))
                        self.session.db.commit()
                part_id = pt_id if pt_id is not None else self.alloc_pt_id()
                self.write_csv_row(
                    part_id, cum_gib, size_mib,
                    before_avg, before_p5, None, "partial_move", "NTFS Move", clean_p,
                )
                file.file_csv_written = True
                self.emit(
                    _tr(
                        self.lang,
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
            if self.session and audit.get("io_attempted") is False:
                self.session.settle_attempt132(clean_p, before_move=True)
            self.stats["resident_skipped"] += 1
            res_id = pt_id if pt_id is not None else self.alloc_pt_id()
            self.write_csv_row(
                res_id, cum_gib, size_mib,
                before_avg, before_p5, None, "skipped_resident", "NTFS Move", clean_p,
            )
            file.file_csv_written = True
            return False

        after_avg: Optional[float] = None
        sha_note = ""
        final_sha = ""
        sha_verified = False
        sha_status = "disabled"

        effective_bytes = moved_bytes
        self.stats["refreshed_bytes"] += effective_bytes
        rem_mv_cd = max(0, effective_bytes - mv_chunk_acc[0])
        self.bytes_since_cooldown += rem_mv_cd

        if self.hybrid and not file.prefer_move:
            self.stats["fallback_files"] += 1
            self.stats["fallback_bytes"] += effective_bytes
        first_mismatch=None
        def pending_record(reason,detail=""):
            rec=dict(ts=datetime.datetime.now().isoformat(timespec="seconds"),status={"verify_stopped":"moved_verify_stopped","sha_mismatch":"sha_mismatch"}.get(reason,"pending_verify"),
                     engine="ntfs_move",path=clean_p,size=fsize,mtime_ns=orig_mtime_ns,sha_verified=False,
                     disk=self.session.disk if self.session else self.cfg.get('disk20'),safe=bool(self.session and self.session.opt['safe']),
                     first_mismatch=first_mismatch,retry_sha=post_sha if reason=='sha_mismatch' else None,data_only4=bool(self.cfg.get('data_only4')),identity=snapshot,pre_sha=pre_sha,sha_status=reason,detail=str(detail),
                     before_avg=before_avg,before_p5=before_p5,moved_bytes=effective_bytes)
            if self.session:
                if old and old.get("jid"):
                    self.session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                       (old["jid"],clean_p))
                rec["jid"] = self.session.jid
                self.session.capture=False
                self.session.phase("UNVERIFIED_IDENTITY" if reason=="final_identity_unverified" else "PENDING_VERIFY",first_mismatch=first_mismatch,retry_sha=post_sha if reason=='sha_mismatch' else None,data_only4=bool(self.cfg.get("data_only4")),sha=pre_sha,identity=snapshot,reason=reason,detail=str(detail))
            self.write_jsonl_record(rec)
            if self.log_file: self.log_file.flush()
            self.stats["pending_verify"] += 1
            self.stats["pending_bytes"] += fsize
            self.stats["moved_unverified"] += 1
            if self.use_dry_queue and reason != "final_identity_unverified":
                self.done_dry_indices.discard(file.item_idx)
            self.write_csv_row(pt_id if pt_id is not None else self.alloc_pt_id(),cum_gib,size_mib,before_avg,before_p5,None,reason,"NTFS Move",clean_p)
            self.emit(_tr(self.lang,"[NTFS] Čeká na ověření","[NTFS] Pending verification")+f" · {clean_p} · {detail}\n","warn")
            self.moved_here.add(entry_key)
            if pre_sha:
                self.pending_here.add(entry_key)
                self.pending[entry_key] = rec

        if audit.get("map_error"):
            self.stats["map_errors"]+=1
            self.partial.pop((_path_key(clean_p),fsize,orig_mtime_ns),None)
            self._stop_integrity("Mapping error / manual verification required",
                f"{clean_p} · {audit['map_error']}", dict(path=clean_p, expected=pre_sha),
                lambda: pending_record("mapping_error", audit["map_error"]))
        if self.verify_move_sha and pre_sha is not None:
            try:
                if self.session:self.session.start_capture()
                after_avg, _, _, post_bytes, post_sha = scan_file_blocks(
                    win_p, self.buf, self.block_size, self.api._stop_event, self.api._pause_event,
                    use_backup_semantics=self.use_backup_semantics,
                    compute_sha=True,
                    file_size_hint=fsize,scan_identity=snapshot,
                    progress_cb=_sub_cb(0.75, 1.0, "Post-SHA"),
                )
                if self.session:
                    self.session.capture=False
                    self.session.after_blocks=self.session.blocks
                if x_fingerprint(os.lstat(win_p)) != snapshot or post_bytes != fsize:
                    pending_record("modified_during_move")
                    raise MoveSafetyStop(_tr(self.lang,"Soubor se změnil, zopakuj Scan.","File changed, scan again.")+" "+clean_p)
                if post_sha != pre_sha:
                    first_mismatch=post_sha
                    if self.session:
                        self.session.phase("PENDING_VERIFY",sha=pre_sha,identity=snapshot,first_mismatch=first_mismatch,
                                      reason="retry_sha",data_only4=bool(self.cfg.get("data_only4")))
                    if self.session:
                        self.session.after_blocks=[]
                        self.session.start_capture()
                    try:
                        after_avg,_,_,post_bytes,post_sha = scan_file_blocks(
                        win_p,self.buf,self.block_size,self.api._stop_event,self.api._pause_event,
                        use_backup_semantics=self.use_backup_semantics,compute_sha=True,file_size_hint=fsize,
                        scan_identity=snapshot,progress_cb=_sub_cb(0.75,1.0,"Retry SHA"))
                    finally:
                        if self.session:self.session.capture=False
                    if self.session:self.session.after_blocks=self.session.blocks
                    if post_bytes!=fsize or not post_sha:
                        pending_record("incomplete_retry",f"{post_bytes}/{fsize}")
                        raise MoveSafetyStop("Incomplete SHA-256 retry · "+clean_p)
                    if x_fingerprint(os.lstat(win_p))!=snapshot:
                        pending_record("modified_during_move")
                        raise MoveSafetyStop("File changed during verification · "+clean_p)
                    if post_sha != pre_sha:
                        self.stats["integrity_errors"] += 1
                        self.stats["integrity_bytes"] += fsize
                        self._stop_integrity("SHA-256 mismatch", "SHA-256 · "+clean_p,
                            dict(path=clean_p, expected=pre_sha, first_mismatch=first_mismatch, retry_sha=post_sha),
                            lambda: pending_record("sha_mismatch", f"{pre_sha} / {post_sha}"))
                sha_note = "SHA-256 OK"
                final_sha = post_sha
                sha_verified = True
                sha_status = "ok"
            except SourceModifiedError:
                pending_record("modified_during_move")
                raise MoveSafetyStop("File changed during verification · "+clean_p)
            except (MoveSafetyStop,StopRequested):
                if not self.safety_reason and (_path_key(clean_p),fsize,orig_mtime_ns) not in self.moved_here:
                    pending_record("verify_stopped")
                raise
            except OSError as err:
                pending_record("locked_verify",err)
                self.check_media(err,clean_p)
                if not self.defer_locked(err):
                    self.stats["errors"] += 1
                return False
        else:
            sha_note = _tr(self.lang, "bez SHA kontroly", "no SHA check")
        try:
            check_move_handle(locked_handle,snapshot)
            x_guard(win_p,snapshot)
        except (OSError, SourceModifiedError, MoveSafetyStop, StopRequested) as exc:
            reason = "final_identity_check" if pre_sha else "final_identity_unverified"
            try:
                pending_record(reason, exc)
            except Exception as report_error:
                raise MoveSafetyStop(f"NTFS · {clean_p} · {exc} · journal: {report_error}") from report_error
            if not pre_sha and self.use_dry_queue:
                self.done_dry_indices.add(file.item_idx)
            if isinstance(exc, StopRequested):
                raise
            raise MoveSafetyStop(f"NTFS · {clean_p} · {exc}") from exc
        # No reporting or database calls before retiring this verified queue entry.
        if self.use_dry_queue:
            self.done_dry_indices.add(file.item_idx)
        self.partial.pop(entry_key,None)
        new_mtime=orig_mtime_ns
        self.stats["refreshed_files"] += 1
        self.stats["moved_files"] += 1
        self.stats["verified_moves" if sha_verified else "unchecked_moves"] += 1
        self.stats["verified_move_bytes" if sha_verified else "unchecked_bytes"] += effective_bytes
        if self.verify_move_sha and not sha_verified:
            self.stats["moved_unverified"] += 1

        with self.move_report(clean_p, journal=True):
            if previous:
                self.stats["resumed_files"]+=1
                if self.session and old.get("jid"):
                    self.session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                       (old['jid'],clean_p))
            if superseded and self.session:
                self.session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                   (superseded,clean_p))
        if self.cfg.get('full4') and not self.cfg.get('measure4'):
            after_avg=None
            self.session.after_blocks=[]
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
        if self.session:
            self.session.measure.pop("allocation",None)
            self.session.measure.pop("resumed",None)
        if "matched" in audit:
            mapping={k:audit[k] for k in ("before","after","matched","checked")}
            move_rec["allocation"]=mapping
            self.stats["verified_clusters"]+=mapping["matched"]
            self.stats["fragments_before"]+=mapping["before"]
            self.stats["fragments_after"]+=mapping["after"]
            if mapping["after"]>mapping["before"]:
                self.stats["more_fragments"]=self.stats.get("more_fragments",0)+1
                with self.move_report(clean_p):
                    self.emit(_tr(self.lang,"[NTFS] Více fragmentů","[NTFS] More fragments")+f" · {clean_p}\n","warn")
            if self.session:self.session.measure["allocation"]=mapping
            with self.move_report(clean_p):
                self.emit(f"[NTFS] {mapping['matched']}/{mapping['checked']} · {mapping['before']} → {mapping['after']} · {clean_p}\n","info")
        move_rec['identity']=snapshot
        move_rec['selective']=file.move_spans is not None
        if self.session:
            if previous:self.session.measure["resumed"]=True
            with self.move_report(clean_p, journal=True):
                self.session.complete(move_rec)
        with self.move_report(clean_p):
            self.write_jsonl_record(move_rec)

        with self.move_report(clean_p):
            csv_status = "refreshed" if (sha_verified or not self.verify_move_sha) else f"refreshed_{sha_status}"
            if pt_id is not None:
                self.api._patch_graph_point(pt_id, {
                    "after_avg": after_avg,
                    "status": "refreshed",
                    "engine": "NTFS Move",
                })
                self.write_csv_row(
                    pt_id, cum_gib, size_mib,
                    before_avg, before_p5, after_avg, csv_status, "NTFS Move", clean_p,
                )
            elif after_avg is not None:
                pid = self.alloc_pt_id()
                self.api._add_graph_point({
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
                self.write_csv_row(
                    pid, cum_gib, size_mib,
                    None, None, after_avg, csv_status, "NTFS Move", clean_p,
                )
            else:
                pid = self.alloc_pt_id()
                self.write_csv_row(
                    pid, cum_gib, size_mib,
                    None, None, None, csv_status, "NTFS Move", clean_p,
                )
            file.file_csv_written = True

            if before_avg is not None and after_avg is not None:
                speed_txt = f"{before_avg:5.0f} -> {after_avg:5.0f} MB/s"
            elif after_avg is not None:
                speed_txt = _tr(self.lang, f"po přesunu {after_avg:5.0f} MB/s", f"after move {after_avg:5.0f} MB/s")
            else:
                speed_txt = _tr(self.lang, f"přesunuto {moved_bytes / (1024 * 1024):6.1f} MiB", f"moved {moved_bytes / (1024 * 1024):6.1f} MiB")

            self.emit(
                f"[NTFS MOVE{trig_suffix}] {speed_txt} ({sha_note}) | {size_mib:7.1f} MiB | {clean_p}\n",
                "move",
            )
        return True
