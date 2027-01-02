import os
import time
from app.analytics.outcomes import region_details
from app.core.locking import x_guard
from app.core.paths import _path_key, check_pause_and_stop, display_path
from app.core.safety import x_fingerprint, x_json
from app.core.scanner import confirm_slow_zone, scan_file_blocks, scan_skip
from app.core.selection import x_verified_ranges
from app.core.windows import (
    ERROR_ACCESS_DENIED, ERROR_LOCK_VIOLATION, ERROR_SHARING_VIOLATION, MoveSafetyStop,
    SourceModifiedError, StopRequested, _tr,
)
from app.diagnostics.latency import age_allowed
from app.core.ntfs import format_trigger_tag


class WorkerScan:
    def from_scan(self) -> bool:
        """Measure one file. Return True only when it needs the write checks."""
        file = self.current_file
        file.win_path, file.file_size, file.mtime_ns, file.attrs, file.reparse_tag, file.nlink = file.item
        file.clean_path = display_path(file.win_path)

        if self.strategy.prefers_move(file.nlink, file.clean_path, self.cfg.get('write_policy')):
            try:
                live = os.lstat(file.win_path)
                file.identity=x_fingerprint(live)
                if (live.st_size,live.st_mtime_ns) != (file.file_size,file.mtime_ns) and not self.full_refresh:
                    x_guard(file.win_path,file.identity)
                    if live.st_size < self.min_size_bytes or not live.st_size:
                        return False
                    file.file_size,file.mtime_ns = live.st_size,live.st_mtime_ns
                    file.nlink = live.st_nlink
                    file.attrs = live.st_file_attributes
                    self.emit(_tr(self.lang,"[NTFS] Nové měření","[NTFS] Remeasuring")+f" · {file.clean_path}\n","info")
            except SourceModifiedError:
                self.stats["modified_skipped"] += 1
                return False
            except OSError as err:
                self.check_media(err,file.clean_path)
                if not self.defer_locked(err,reading=True):
                    if not self.strict_move or getattr(err,'winerror',None)!=5:self.stats["errors"] += 1
                    self.emit(f"[NTFS] {file.clean_path} · {err}\n","warn")
                return False
        if self.session:
            if (not age_allowed(self.session.start,file.mtime_ns,self.session.opt.get('min_age',0)) or not self.session.before_file(file.clean_path,file.file_size) or self.session.skip_low(file.clean_path,file.file_size,file.mtime_ns)):
                scan_skip(self.stats,'filter',file.file_size)
                self.prog_files_done+=1
                self.prog_done_bytes+=file.file_size
                return False
            self.threshold=self.trig_thresh=self.session.limit(file.file_size)
            self.trig_p5_thresh=self.p5_threshold=self.threshold*.6
            if self.session.strict:
                try:file.identity=x_fingerprint(os.lstat(file.win_path))
                except OSError as err:
                    self.check_media(err,file.clean_path)
                    self.stats['errors']+=1
                    self.unreadable_dirs.append(file.clean_path)
                    self.emit(f"[Stat] {file.clean_path} · {err}\n","err")
                    return False
        if self.apply_mode and not file.identity:
            try:file.identity=x_fingerprint(os.lstat(file.win_path))
            except OSError as err:
                self.check_media(err,file.clean_path)
                self.stats['errors']+=1
                self.unreadable_dirs.append(file.clean_path)
                self.emit(f"[Stat] {file.clean_path} · {err}\n","err")
                return False
        if self.apply_mode and not self.ignore_log:
            key = (_path_key(file.clean_path), file.file_size, file.mtime_ns)
            if key in self.done_set:
                self.stats["log_skipped"] += 1
                self.prog_done_bytes += file.file_size
                self.prog_files_done += 1
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return False

        now = time.perf_counter()
        if now - self.last_ui_push >= 0.12:
            self.set_status(_tr(self.lang, "Skenuji a měřím..." if not self.full_refresh else "Zpracovávám soubory...", "Scanning & measuring..." if not self.full_refresh else "Processing files..."), file.clean_path, self.stats)
            self.last_ui_push = now

        file.prefer_move = self.strategy.prefers_move(file.nlink, file.clean_path, self.cfg.get('write_policy'))
        file.avg_mb = None
        file.p5_mb = None
        file.cur_pt_id = None
        file.size_mib = file.file_size / (1024 * 1024)

        if self.full_refresh:
            self.stats["scanned_files"] += 1
            self.stats["scanned_bytes"] += file.file_size
            self.stats["cold_files"] += 1
            self.stats["cold_bytes"] += file.file_size
            file.cum_gib = self.stats["scanned_bytes"] / (1024 ** 3)
            if not self.apply_mode:
                self.prog_done_bytes += file.file_size
                self.prog_files_done += 1
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return False
        else:
            try:
                if not self.apply_mode:
                    self.check_thermal_guard(file.clean_path)
                if not self.apply_mode and not file.identity:
                    file.identity=x_fingerprint(os.lstat(file.win_path))
                if self.session:
                    self.session.start_capture()
                    self.session.scan_id=file.identity
                file.avg_mb, file.p5_mb, slowest_off, read_bytes, analysis_sha = scan_file_blocks(
                    file.win_path, self.buf, self.block_size, self.api._stop_event, self.api._pause_event,
                    use_backup_semantics=self.use_backup_semantics,
                    compute_sha=bool(self.cfg.get("full4")),
                    file_size_hint=file.file_size,
                    progress_cb=self.make_file_cb(file.file_size,file.clean_path),
                    lang=self.lang,scan_identity=file.identity,
                )
                if not self.apply_mode:x_guard(file.win_path,file.identity)
            except SourceModifiedError:
                self.stats["modified_skipped"]+=1
                self.prog_done_bytes+=file.file_size
                self.prog_files_done+=1
                return False
            except StopRequested:
                raise
            except OSError as e:
                scan_skip(self.stats,'locked',file.file_size)
                self.check_media(e,file.clean_path)
                winerr = getattr(e, "winerror", None)
                if winerr in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
                    deferred=self.defer_locked(e,reading=True)
                    if not deferred:self.stats["locked_read_skipped"] += 1
                else:
                    self.stats["errors"] += 1
                    self.emit(_tr(self.lang, f"[CHYBA ČTENÍ] {file.clean_path} ({e})\n", f"[READ ERROR] {file.clean_path} ({e})\n"), "err")
                    if self.session and self.session.ext:
                        offset=sum(n for _,n,_ in self.session.blocks)
                        failure=[(offset,min(self.block_size,file.file_size-offset),0)]
                        self.session.measure={'regions':region_details(failure,self.session.ext,self.session.cs,self.session.capacity,self.threshold)}
                        self.session.save(file.clean_path,file.file_size,file.mtime_ns,None,None,None,'read_error')
                self.prog_done_bytes += file.file_size
                self.prog_files_done += 1
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return False

            if self.strict_move and read_bytes != file.file_size:
                raise MoveSafetyStop(_tr(self.lang,"Neúplné čtení. Zopakuj Scan. ","Incomplete read. Scan again. ")+file.clean_path)
            if read_bytes == 0:
                self.prog_done_bytes += file.file_size
                self.prog_files_done += 1
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return False

            file.cum_gib = (self.stats["scanned_bytes"] + read_bytes) / (1024 ** 3)
            file.size_mib = read_bytes / (1024 * 1024)
            is_slow_avg = file.avg_mb < self.threshold
            is_slow_p5 = (not self.avg_only) and (file.p5_mb < self.p5_threshold)
            iso_spans = []
            if self.session:
                self.session.capture = False
                selective = self.session.opt['selective']
                # This extra criterion only proposes candidates in a read-only scan.
                iso_check = (not self.apply_mode and not self.cfg.get('full4')
                             and not self.avg_only and not (is_slow_avg or is_slow_p5)
                             and read_bytes == file.file_size and read_bytes >= 2**30
                             and file.clean_path.lower().endswith('.iso'))
                if iso_check or (selective and (is_slow_avg or is_slow_p5)):
                    try:
                        limit = self.threshold if is_slow_avg else self.p5_threshold
                        if iso_check:
                            iso_spans = x_verified_ranges(self.session, file.win_path, self.buf,
                                                          self.block_size, limit, iso_identity=file.identity)
                            x_guard(file.win_path, file.identity)
                            if selective:
                                file.confirmed = iso_spans
                        else:
                            file.confirmed = x_verified_ranges(self.session, file.win_path, self.buf,
                                                               self.block_size, limit)
                    except (OSError,SourceModifiedError) as err:
                        self.check_media(err,file.clean_path)
                        modified=isinstance(err,SourceModifiedError)
                        self.stats['modified_skipped' if modified else 'errors']+=1
                        if self.session.strict:self.unreadable_dirs.append(file.clean_path)
                        self.emit(f"[Retest] {file.clean_path} · {err}\n","warn" if modified else "err")
                        self.write_csv_row(self.alloc_pt_id(),file.cum_gib,file.size_mib,file.avg_mb,file.p5_mb,None,
                                      "retest_changed" if modified else "retest_error","",file.clean_path)
                        self.prog_done_bytes+=read_bytes
                        self.prog_files_done+=1
                        self.update_progress(in_flight_bytes=0,cur_file_pct=None,cur_phase="")
                        return False
                if not self.cfg.get('full4') or self.cfg.get('measure4'):
                    self.session.result(file.clean_path,file.file_size,file.mtime_ns,file.avg_mb,file.p5_mb,self.threshold,bool(file.confirmed or iso_spans),file.confirmed)






            self.stats["scanned_files"] += 1
            self.stats["scanned_bytes"] += read_bytes
            if self.cfg.get('full4'):
                if self.apply_mode or not self.session or not self.session.opt['safe'] or not analysis_sha or read_bytes!=file.file_size:
                    raise MoveSafetyStop('V4 Full / SHA-256')
                pid=self.alloc_pt_id()
                if self.cfg.get('measure4'):
                    self.api._add_graph_point(dict(id=pid,path=file.clean_path,size_mib=file.size_mib,cum_gib=file.cum_gib,
                                               avg=file.avg_mb,p5=file.p5_mb,after_avg=None,status='ok',engine='V4 Full'))
                else:file.avg_mb=file.p5_mb=None
                self.dry_candidates.append(dict(identity=file.identity,scan_ns=time.time_ns(),ranges=[],
                    metrics=dict(analysis_sha=analysis_sha,threshold=self.threshold),path=file.clean_path,
                    win_path=file.win_path,size=file.file_size,mtime_ns=file.mtime_ns,avg=file.avg_mb,p5=file.p5_mb,trigger='V4 Full',enabled=True))
                self.write_csv_row(pid,file.cum_gib,file.size_mib,file.avg_mb,file.p5_mb,None,'eligible','V4 Full',file.clean_path)
                self.prog_done_bytes+=read_bytes
                self.prog_files_done+=1
                self.update_progress()
                return False
            file.cur_pt_id = self.alloc_pt_id()

            if not (is_slow_avg or is_slow_p5 or iso_spans):
                self.record_slowest({
                    "path": file.clean_path, "p5": file.p5_mb, "avg": file.avg_mb, "size_mib": file.size_mib
                })
                self.api._add_graph_point({
                    "id": file.cur_pt_id,
                    "path": file.clean_path,
                    "size_mib": file.size_mib,
                    "cum_gib": file.cum_gib,
                    "avg": file.avg_mb,
                    "p5": file.p5_mb,
                    "after_avg": None,
                    "status": "ok",
                    "engine": "",
                })
                self.write_csv_row(
                    file.cur_pt_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "ok", "", file.clean_path,
                )
                self.prog_done_bytes += read_bytes
                self.prog_files_done += 1
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return False

            if self.session and self.session.opt['selective'] and not file.confirmed:
                self.stats['jitter_files']+=1
                self.stats['jitter_bytes']+=read_bytes
                self.api._add_graph_point(dict(id=file.cur_pt_id,path=file.clean_path,size_mib=file.size_mib,cum_gib=file.cum_gib,avg=file.avg_mb,p5=file.p5_mb,after_avg=None,status='jitter',engine=''))
                self.write_csv_row(file.cur_pt_id,file.cum_gib,file.size_mib,file.avg_mb,file.p5_mb,None,'jitter','',file.clean_path)
                self.prog_done_bytes+=read_bytes
                self.prog_files_done+=1
                self.update_progress(in_flight_bytes=0,cur_file_pct=None,cur_phase='')
                return False
            if iso_spans:
                slow_mib = sum(b - a for a, b in iso_spans) // 2**20
                confirm_tag = _tr(self.lang, "potvrzeno", "confirmed") + f" · {slow_mib} MiB < {self.p5_threshold:g} MB/s"
            elif self.session and self.session.opt['selective'] and file.confirmed:
                confirm_tag='Selective · confirmed'
            elif self.no_jitter:
                confirm_tag = "bez jitter filtru"
            elif is_slow_avg:
                try:
                    check_pause_and_stop(self.api._stop_event,self.api._pause_event)
                    self.check_thermal_guard(file.clean_path)
                    retest_mb = confirm_slow_zone(
                        file.win_path, slowest_off, self.buf, self.block_size,
                        use_backup_semantics=self.use_backup_semantics,
                    )
                except SourceModifiedError:
                    self.stats['modified_skipped']+=1
                    self.prog_done_bytes+=read_bytes
                    self.prog_files_done+=1
                    return False
                except OSError as e:
                    self.check_media(e,file.clean_path)
                    self.stats["errors"] += 1
                    self.emit(_tr(self.lang, f"[CHYBA RETEST] {file.clean_path} ({e})\n", f"[RETEST ERROR] {file.clean_path} ({e})\n"), "err")
                    self.prog_done_bytes += read_bytes
                    self.prog_files_done += 1
                    self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                    return False

                is_jitter_hit = False
                if retest_mb >= self.threshold:
                    full_retest_limit = max(64 * 1024 * 1024, self.block_size * 2)
                    if read_bytes <= full_retest_limit:
                        try:
                            avg2, p5_2, _, retested_bytes, _ = scan_file_blocks(
                                file.win_path, self.buf, self.block_size, self.api._stop_event, self.api._pause_event,
                                use_backup_semantics=self.use_backup_semantics,
                                compute_sha=False,file_size_hint=file.file_size,
                                progress_cb=self.make_file_cb(file.file_size,file.clean_path),
                            )
                            if self.strict_move and retested_bytes!=file.file_size:raise MoveSafetyStop('Incomplete retest · '+file.clean_path)
                            if avg2 >= self.threshold and (self.avg_only or p5_2 >= self.p5_threshold):
                                is_jitter_hit = True
                                retest_mb = avg2
                            else:
                                file.avg_mb, file.p5_mb = avg2, p5_2
                        except StopRequested:
                            raise
                        except OSError as err:
                            self.check_media(err,file.clean_path)
                            if self.session and self.session.strict:
                                raise MoveSafetyStop(_tr(self.lang,'Neúspěšný retest','Retest failed')+' · '+file.clean_path+' · '+str(err)) from err
                            pass
                    else:
                        max_aligned_off = ((max(0, read_bytes - self.block_size)) // self.block_size) * self.block_size
                        cand_offsets = []
                        for frac in (0.25, 0.75, 0.50, 0.0, 1.0):
                            off_c = int((read_bytes * frac) // self.block_size) * self.block_size
                            off_c = min(off_c, max_aligned_off)
                            if off_c != slowest_off and off_c not in cand_offsets:
                                cand_offsets.append(off_c)
                            if len(cand_offsets) >= 2:
                                break
                        probe_speeds = [retest_mb]
                        changed_probe=False
                        all_fast = bool(cand_offsets)
                        for p_off in cand_offsets:
                            check_pause_and_stop(self.api._stop_event, self.api._pause_event)
                            try:
                                self.check_thermal_guard(file.clean_path)
                                sp = confirm_slow_zone(
                                    file.win_path, p_off, self.buf, self.block_size,
                                    use_backup_semantics=self.use_backup_semantics,
                                )
                                probe_speeds.append(sp)
                                if sp < self.threshold:
                                    all_fast = False
                                    break
                            except SourceModifiedError:
                                changed_probe=True
                                break
                            except OSError as err:
                                self.check_media(err,file.clean_path)
                                if self.session and self.session.strict:
                                    raise MoveSafetyStop(_tr(self.lang,'Neúspěšný retest','Retest failed')+' · '+file.clean_path+' · '+str(err)) from err
                                all_fast = False
                                break
                        if changed_probe:
                            self.stats['modified_skipped']+=1
                            self.prog_done_bytes+=read_bytes
                            self.prog_files_done+=1
                            return False
                        if all_fast:
                            is_jitter_hit = True
                            retest_mb = min(probe_speeds)

                if is_jitter_hit:
                    self.stats["jitter_files"] += 1
                    self.stats["jitter_bytes"] += read_bytes
                    self.api._add_graph_point({
                        "id": file.cur_pt_id,
                        "path": file.clean_path,
                        "size_mib": file.size_mib,
                        "cum_gib": file.cum_gib,
                        "avg": file.avg_mb,
                        "p5": file.p5_mb,
                        "after_avg": None,
                        "status": "jitter",
                        "engine": "",
                    })
                    self.write_csv_row(
                        file.cur_pt_id, file.cum_gib, file.size_mib,
                        file.avg_mb, file.p5_mb, None, "jitter", "", file.clean_path,
                    )
                    self.emit(
                        _tr(
                            self.lang,
                            f"[JITTER - PŘESKOČENO] P5 {file.p5_mb:5.0f} | avg {file.avg_mb:5.0f} "
                            f"-> retest {retest_mb:5.0f} MB/s | {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                            f"[JITTER - SKIPPED] P5 {file.p5_mb:5.0f} | avg {file.avg_mb:5.0f} "
                            f"-> retest {retest_mb:5.0f} MB/s | {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                        ),
                        "jitter",
                    )
                    self.prog_done_bytes += read_bytes
                    self.prog_files_done += 1
                    self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                    return False
                confirm_tag = _tr(self.lang, f"avg pod prahem, retest {retest_mb:.0f} MB/s", f"avg below threshold, retest {retest_mb:.0f} MB/s")
            else:
                try:
                    check_pause_and_stop(self.api._stop_event,self.api._pause_event)
                    self.check_thermal_guard(file.clean_path)
                    retest_mb = confirm_slow_zone(
                        file.win_path, slowest_off, self.buf, self.block_size,
                        use_backup_semantics=self.use_backup_semantics,
                    )
                except SourceModifiedError:
                    self.stats['modified_skipped']+=1
                    self.prog_done_bytes+=read_bytes
                    self.prog_files_done+=1
                    return False
                except OSError as e:
                    self.check_media(e,file.clean_path)
                    self.stats["errors"] += 1
                    self.emit(_tr(self.lang, f"[CHYBA RETEST] {file.clean_path} ({e})\n", f"[RETEST ERROR] {file.clean_path} ({e})\n"), "err")
                    self.prog_done_bytes += read_bytes
                    self.prog_files_done += 1
                    self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                    return False

                if retest_mb >= self.p5_threshold:
                    self.stats["jitter_files"] += 1
                    self.stats["jitter_bytes"] += read_bytes
                    self.api._add_graph_point({
                        "id": file.cur_pt_id,
                        "path": file.clean_path,
                        "size_mib": file.size_mib,
                        "cum_gib": file.cum_gib,
                        "avg": file.avg_mb,
                        "p5": file.p5_mb,
                        "after_avg": None,
                        "status": "jitter",
                        "engine": "",
                    })
                    self.write_csv_row(
                        file.cur_pt_id, file.cum_gib, file.size_mib,
                        file.avg_mb, file.p5_mb, None, "jitter", "", file.clean_path,
                    )
                    self.emit(
                        _tr(
                            self.lang,
                            f"[JITTER - PŘESKOČENO] P5 {file.p5_mb:5.0f} | avg {file.avg_mb:5.0f} "
                            f"-> retest {retest_mb:5.0f} MB/s | {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                            f"[JITTER - SKIPPED] P5 {file.p5_mb:5.0f} | avg {file.avg_mb:5.0f} "
                            f"-> retest {retest_mb:5.0f} MB/s | {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                        ),
                        "jitter",
                    )
                    self.prog_done_bytes += read_bytes
                    self.prog_files_done += 1
                    self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                    return False
                confirm_tag = f"retest {retest_mb:.0f} MB/s"

            if self.session and not self.no_jitter and not self.session.measure.get('repeat'):
                self.session.data['repeat12']=self.session.data.get('repeat12',0)+1
                self.session.measure['repeat']=True
                self.session.measure['score']=min(100,self.session.measure['score']+10)
                self.session.db.execute('update files set score=?,extra=? where id=last_insert_rowid() and run=?',(self.session.measure['score'],x_json(self.session.measure),self.session.id))
            self.record_slowest({
                "path": file.clean_path, "p5": file.p5_mb, "avg": file.avg_mb, "size_mib": file.size_mib
            })
            self.stats["cold_files"] += 1
            self.stats["cold_bytes"] += read_bytes
            self.api._add_graph_point({
                "id": file.cur_pt_id,
                "path": file.clean_path,
                "size_mib": file.size_mib,
                "cum_gib": file.cum_gib,
                "avg": file.avg_mb,
                "p5": file.p5_mb,
                "after_avg": None,
                "status": "cold",
                "engine": "",
            })

            if not self.apply_mode:
                dry_trig_lbl, dry_trig_short = format_trigger_tag(
                    file.avg_mb, file.p5_mb, self.threshold, self.p5_threshold, False, self.avg_only
                )
                if iso_spans:
                    dry_trig_lbl = dry_trig_short = "ISO"
                self.dry_candidates.append({
                     "identity":file.identity,"scan_ns":time.time_ns(),"ranges":file.confirmed,"metrics":{k:v for k,v in self.session.measure.items() if k!="detail12"} if self.session else {},
                    "path": file.clean_path,
                    "win_path": file.win_path,
                    "size": file.file_size,
                    "mtime_ns": file.mtime_ns,
                    "avg": file.avg_mb,
                    "p5": file.p5_mb,
                    "trigger": dry_trig_short,
                    "enabled": True,
                })
                self.write_csv_row(
                    file.cur_pt_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "cold", "", file.clean_path,
                )
                preset = self.strategy.label
                eng_hint = preset + (' NTFS Move' if file.prefer_move else ' Replace')
                trig_part = f" | {dry_trig_lbl}" if dry_trig_lbl else ""
                self.emit(
                    _tr(
                        self.lang,
                        f"[STUDENÝ | {eng_hint}{trig_part}] P5 {file.p5_mb:5.0f} | avg {file.avg_mb:5.0f} "
                        f"({confirm_tag}) | {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                        f"[COLD | {eng_hint}{trig_part}] P5 {file.p5_mb:5.0f} | avg {file.avg_mb:5.0f} "
                        f"({confirm_tag}) | {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                    ),
                    "cold",
                )
                self.set_status(_tr(self.lang, "Nalezen studený soubor", "Cold file found"), file.clean_path, self.stats)
                self.prog_done_bytes += read_bytes
                self.prog_files_done += 1
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return False
        return True
