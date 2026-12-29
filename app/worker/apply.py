import datetime
from typing import Any, Dict
from app.core.launcher import watch_games12
from app.core.paths import _path_key, is_cloud_entry
from app.core.safety import queue_volume
from app.core.windows import (
    COOLDOWN_BYTES, ERROR_ACCESS_DENIED, ERROR_FILENAME_EXCED_RANGE, ERROR_INVALID_NAME,
    ERROR_LOCK_VIOLATION, ERROR_SHARING_VIOLATION, ImmovableFileError,
    InsufficientSpaceError, MoveSafetyStop, ReplaceConflictError, SourceModifiedError,
    StopRequested, _tr, resolve_volume_info,
)
from app.methods.v1_replace import refresh_single_file_replace
from app.methods.v3_move import format_trigger_tag
from app.methods.v4_system import V4Fast, v4_data


class WorkerApply:
    def apply_file(self) -> bool:
        """Apply one candidate. Return True to end the pass at the write limit."""
        file = self.current_file
        if self.cfg.get('data_only4') and not v4_data(file.clean_path,file.nlink):
            self.stats['deferred4']=self.stats.get('deferred4',0)+1
            self.prog_done_bytes+=file.file_size
            self.prog_files_done+=1
            return False
        # --- APPLY větev ---
        if self.hybrid and file.prefer_move and self.vol_ctx is None:
            self.stats["waiting_move"] += 1
            self.stats["waiting_bytes"] += file.file_size
            self.write_csv_row(file.cur_pt_id or self.alloc_pt_id(),file.cum_gib,file.size_mib,file.avg_mb,file.p5_mb,None,"waiting_move","V2",file.clean_path)
            self.emit(f"[V2 / Move] {file.clean_path} · "+_tr(self.lang,"čeká na Move","waiting for Move")+"\n","warn")
            self.prog_done_bytes += file.file_size
            self.prog_files_done += 1
            return False
        self.check_thermal_guard(file.clean_path)
        apply_file_cb = self.make_file_cb(file.file_size,file.clean_path)
        trig_lbl, trig_short = format_trigger_tag(
            file.avg_mb, file.p5_mb, self.trig_thresh, self.trig_p5_thresh, self.full_refresh, self.avg_only
        )
        trig_suffix = f" | {trig_lbl}" if trig_lbl else ""

        if is_cloud_entry(file.attrs, file.reparse_tag):
            self.stats["cloud_apply_skipped"] += 1
            row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
            self.write_csv_row(
                row_id, file.cum_gib, file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_cloud", "", file.clean_path,
            )
            self.emit(_tr(self.lang, f"[CLOUD-SYNC - PŘESKOČENO] {file.clean_path}\n", f"[CLOUD-SYNC - SKIPPED] {file.clean_path}\n"), "warn")
            if self.use_dry_queue:
                self.done_dry_indices.add(file.item_idx)
            self.prog_done_bytes += file.file_size
            self.prog_files_done += 1
            self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
            return False

        if not file.prefer_move and file.nlink > 1:
            row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
            self.write_csv_row(
                row_id, file.cum_gib, file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_hardlink", "", file.clean_path,
            )
            self.emit(_tr(self.lang, f"[HARDLINK - PŘESKOČENO V1] {file.clean_path}\n", f"[HARDLINK - SKIPPED V1] {file.clean_path}\n"), "warn")
            self.prog_done_bytes += file.file_size
            self.prog_files_done += 1
            self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
            return False

        remaining_tbw = self.max_write_bytes - self.stats["refreshed_bytes"]
        if file.prefer_move and self.vol_ctx is not None:
            _cl_sz = max(1, int(getattr(self.vol_ctx, "cluster_size", 4096) or 4096))
            need_tbw_bytes = ((file.file_size + _cl_sz - 1) // _cl_sz) * _cl_sz
        else:
            need_tbw_bytes = file.file_size
        if file.move_spans is not None:
            need_tbw_bytes=sum(b-a for a,b in file.move_spans)*self.vol_ctx.cluster_size
        resume=self.partial.get((_path_key(file.clean_path),file.file_size,file.mtime_ns))
        if resume and file.prefer_move and self.vol_ctx is not None:
            # Exact budget is enforced against fresh extents under the lock.
            need_tbw_bytes=0
        if need_tbw_bytes > remaining_tbw:
            if need_tbw_bytes > self.max_write_bytes:
                self.stats["tbw_oversized_skipped"] += 1
                row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
                self.write_csv_row(
                    row_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "skipped_tbw_oversized", "", file.clean_path,
                )
                self.emit(
                    _tr(
                        self.lang,
                        f"[TBW LIMIT - MOC VELKÝ] {file.file_size / (1024**3):.2f} GiB > "
                        f"limit {self.cfg['max_write_gb']:.1f} GiB (přeskakuji) | {file.clean_path}\n",
                        f"[TBW LIMIT - TOO LARGE] {file.file_size / (1024**3):.2f} GiB > "
                        f"limit {self.cfg['max_write_gb']:.1f} GiB (skipping) | {file.clean_path}\n",
                    ),
                    "warn",
                )
                self.prog_done_bytes += file.file_size
                self.prog_files_done += 1
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return False

            self.tbw_limit_reached = True
            self.stats["tbw_skipped"] += 1
            row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
            self.write_csv_row(
                row_id, file.cum_gib, file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_tbw", "", file.clean_path,
            )
            min_useful_rem = max(self.min_size_bytes, 16 * 1024 * 1024)
            if remaining_tbw < min_useful_rem:
                self.emit(
                    _tr(
                        self.lang,
                        f"\n[TBW LIMIT] Dosažen limit {self.cfg['max_write_gb']:.1f} GiB "
                        f"(zbývá {remaining_tbw / (1024**2):.0f} MiB). Přerušuji další zápisy.\n",
                        f"\n[TBW LIMIT] Reached limit {self.cfg['max_write_gb']:.1f} GiB "
                        f"({remaining_tbw / (1024**2):.0f} MiB left). Stopping further writes.\n",
                    ),
                    "warn",
                )
                self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                return True
            self.emit(
                _tr(
                    self.lang,
                    f"[TBW LIMIT - PŘESKOČENO] {file.file_size / (1024**3):.2f} GiB se nevejde "
                    f"do zbývajících {remaining_tbw / (1024**3):.2f} GiB | {file.clean_path}\n",
                    f"[TBW LIMIT - SKIPPED] {file.file_size / (1024**3):.2f} GiB does not fit "
                    f"in remaining {remaining_tbw / (1024**3):.2f} GiB | {file.clean_path}\n",
                ),
                "warn",
            )
            self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
            return False

        item_accounted = False
        attempt_started=False
        try:
            did_write = False
            file.move_started = False
            errors_before_apply = self.stats["errors"]
            if self.session:watch_games12(self.session)
            if self.session:
                self.session.begin(file.clean_path,'move' if file.prefer_move else 'replace',file.file_size,file.mtime_ns)
                attempt_started=True
            if file.prefer_move:
                did_write = self.guarded_move(
                    file.win_path, file.clean_path, file.file_size, file.mtime_ns, file.avg_mb, file.p5_mb, file.cur_pt_id, file.cum_gib,
                    progress_cb=apply_file_cb,
                )
                if self.use_dry_queue and self.stats["errors"] == errors_before_apply and did_write:
                    self.done_dry_indices.add(file.item_idx)
            else:
                self.set_status(_tr(self.lang, "Přepisuji + SHA-256 (V1)", "Rewriting + SHA-256 (V1)"), file.clean_path, self.stats)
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
                        if self.cfg.get('queue_volume') and queue_volume(resolve_volume_info(file.clean_path))!=self.cfg['queue_volume']:
                            raise MoveSafetyStop('Volume ID')
                        after_mb, sha_hex, rec_warn = refresh_single_file_replace(
                            file.win_path,
                            file.file_size,
                            file.attrs,
                            self.buf,
                            self.block_size,
                            self.api._stop_event,
                            self.api._pause_event,
                            use_backup_semantics=self.use_backup_semantics,
                            progress_cb=apply_file_cb,
                            lang=self.lang,
                            fs_type=self.cfg.get("fs_type", ""),
                            expected_mtime_ns=file.mtime_ns,
                            expected_identity=file.identity,
                            written_out=written_acc,
                            write_policy=self.cfg.get('write_policy'),
                            chunk_cb=self.make_write_chunk_cb(file.clean_path, rep_chunk_acc),
                        )
                        replace_succeeded = True
                    finally:
                        acct_b = file.file_size if replace_succeeded else written_acc[0]
                        if acct_b > 0:
                            self.stats["refreshed_bytes"] += acct_b
                            self.bytes_since_cooldown += max(0, acct_b - rep_chunk_acc[0])
                except (OSError, RuntimeError, StopRequested) as e:
                    if isinstance(e, StopRequested):
                        raise
                    can_fallback = (
                        self.method == "hybrid"
                        and self.cfg.get("hybrid_fallback",True)
                        and self.vol_ctx is not None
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
                        cl_sz = max(1, int(getattr(self.vol_ctx, "cluster_size", 4096) or 4096))
                        move_need_bytes = ((file.file_size + cl_sz - 1) // cl_sz) * cl_sz
                        remaining_tbw_fb = self.max_write_bytes - self.stats["refreshed_bytes"]
                        if move_need_bytes > remaining_tbw_fb:
                            self.tbw_limit_reached = True
                            self.stats["tbw_skipped"] += 1
                            self.emit(
                                _tr(
                                    self.lang,
                                    f"[TBW LIMIT - FALLBACK PŘESKOČEN] {move_need_bytes / (1024**3):.2f} GiB pro NTFS Move se nevejde do zbývajících {max(0, remaining_tbw_fb) / (1024**3):.2f} GiB (ponecháno ve frontě) | {file.clean_path}\n",
                                    f"[TBW LIMIT - FALLBACK SKIPPED] {move_need_bytes / (1024**3):.2f} GiB for NTFS Move does not fit in remaining {max(0, remaining_tbw_fb) / (1024**3):.2f} GiB (kept in queue) | {file.clean_path}\n",
                                ),
                                "warn",
                            )
                            did_write = False
                        else:
                            did_write = self.guarded_move(
                                file.win_path, file.clean_path, file.file_size, file.mtime_ns, file.avg_mb, file.p5_mb, file.cur_pt_id, file.cum_gib,
                                progress_cb=apply_file_cb,
                            )
                            if self.use_dry_queue and self.stats["errors"] == errors_before_apply and did_write:
                                self.done_dry_indices.add(file.item_idx)
                    else:
                        raise

                if replace_succeeded:
                    self.stats["refreshed_files"] += 1
                    self.stats["replaced_files"] += 1
                    self.stats["replace_bytes"] += file.file_size
                    did_write = True
                    if self.use_dry_queue:
                        self.done_dry_indices.add(file.item_idx)
                    if rec_warn:
                        self.stats["recovered_replace_warnings"] += 1

                    log_rec: Dict[str, Any] = {
                        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                        "status": "refreshed",
                        "engine": "replace_v1",
                        "path": file.clean_path,
                        "size": file.file_size,
                        "mtime_ns": file.mtime_ns,
                        "before_avg": round(file.avg_mb, 1) if file.avg_mb is not None else None,
                        "before_p5": round(file.p5_mb, 1) if file.p5_mb is not None else None,
                        "after_avg": round(after_mb, 1),
                        "sha256": sha_hex,
                        "sha_verified": True,
                        "sha_status": "ok",
                    }
                    if rec_warn:
                        log_rec["warning"] = rec_warn
                    if trig_short:
                        log_rec["trigger"] = trig_short
                    if self.session:self.session.complete(log_rec)
                    self.write_jsonl_record(log_rec)

                    replace_csv_status = "refreshed_recovered" if rec_warn else "refreshed"
                    eng_label = "V1 Replace (recovery)" if rec_warn else "V1 Replace"
                    if file.cur_pt_id is not None:
                        self.api._patch_graph_point(file.cur_pt_id, {
                            "after_avg": after_mb,
                            "status": "refreshed",
                            "engine": eng_label,
                        })
                        self.write_csv_row(
                            file.cur_pt_id, file.cum_gib, file.size_mib,
                            file.avg_mb, file.p5_mb, after_mb, replace_csv_status, "V1 Replace", file.clean_path,
                        )
                    else:
                        pid = self.alloc_pt_id()
                        self.api._add_graph_point({
                            "id": pid,
                            "path": file.clean_path,
                            "size_mib": file.size_mib,
                            "cum_gib": file.cum_gib,
                            "avg": None,
                            "p5": None,
                            "after_avg": after_mb,
                            "status": "refreshed",
                            "engine": eng_label,
                        })
                        self.write_csv_row(
                            pid, file.cum_gib, file.size_mib,
                            None, None, after_mb, replace_csv_status, "V1 Replace", file.clean_path,
                        )
                    file.file_csv_written = True

                    before_str = f"{file.avg_mb:5.0f}" if file.avg_mb is not None else " Full"
                    if rec_warn:
                        self.emit(
                            _tr(
                                self.lang,
                                f"[VAROVÁNÍ OBNOVY V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                f"| {file.size_mib:7.1f} MiB | {rec_warn} | {file.clean_path}\n",
                                f"[REFRESH WARNING V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                f"| {file.size_mib:7.1f} MiB | {rec_warn} | {file.clean_path}\n",
                            ),
                            "warn",
                        )
                    else:
                        self.emit(
                            _tr(
                                self.lang,
                                f"[OBNOVENO V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                f"| {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                                f"[REFRESHED V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                f"| {file.size_mib:7.1f} MiB | {file.clean_path}\n",
                            ),
                            "ok",
                        )
            if did_write and self.retrying:
                self.stats["retry_success"] += 1
                self.stats["retry_bytes"] += file.file_size
            if did_write and self.bytes_since_cooldown >= COOLDOWN_BYTES:
                self.run_slc_pause_and_thermal(file.clean_path)
            item_accounted = True

        except StopRequested:
            item_accounted = False
            raise
        except ReplaceConflictError as e:
            self.stats["errors"] += 1
            if file.cur_pt_id is not None:
                self.api._patch_graph_point(file.cur_pt_id, {"status": "error", "engine": _tr(self.lang, "Konflikt zálohy", "Backup conflict")})
            if not file.file_csv_written:
                row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
                self.write_csv_row(
                    row_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "conflict_post_replace", "V1 Replace", file.clean_path,
                )
            self.emit(_tr(self.lang, f"[KONFLIKT PO VÝMĚNĚ] {file.clean_path} ({e})\n", f"[POST-REPLACE CONFLICT] {file.clean_path} ({e})\n"), "err")
        except V4Fast as e:
            if self.session and self.session.current:
                self.session.phase('COMPLETED',skipped='fast')
                self.session.current=None
            self.done_dry_indices.add(file.item_idx)
            self.write_csv_row(file.cur_pt_id or self.alloc_pt_id(),file.cum_gib,file.size_mib,file.avg_mb,file.p5_mb,None,'fast_retest','V4',file.clean_path)
            self.emit(f"[V4] {e} · {file.clean_path}\n","info")
        except SourceModifiedError as e:
            self.stats["modified_skipped"] += 1
            if self.use_dry_queue and not file.prefer_move:
                self.done_dry_indices.add(file.item_idx)
            if not file.file_csv_written:
                row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
                self.write_csv_row(
                    row_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "skipped_modified", "NTFS Move" if file.prefer_move else "V1 Replace", file.clean_path,
                )
            self.emit(_tr(self.lang, f"[ZMĚNĚNO OS - PŘESKOČENO] {file.clean_path} ({e})\n", f"[MODIFIED BY OS - SKIPPED] {file.clean_path} ({e})\n"), "warn")
        except ImmovableFileError as e:
            self.stats["immovable_skipped"] += 1
            # Keep incomplete operations in the queue, including partial moves.
            if not file.file_csv_written:
                row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
                self.write_csv_row(
                    row_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "skipped_immovable", "NTFS Move", file.clean_path,
                )
            self.emit(_tr(self.lang, f"[NEPŘESUNUTELNÉ] {file.clean_path} ({e})\n", f"[IMMOVABLE] {file.clean_path} ({e})\n"), "warn")
        except OSError as e:
            self.check_media(e,file.clean_path)
            if not file.move_started and self.defer_locked(e):
                return False
            self.stats["errors"] += 1
            if file.cur_pt_id is not None:
                self.api._patch_graph_point(file.cur_pt_id, {"status": "error", "engine": _tr(self.lang, "Chyba obnovy", "Refresh error")})
            if not file.file_csv_written:
                row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
                self.write_csv_row(
                    row_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "error_refresh", "", file.clean_path,
                )
            self.emit(_tr(self.lang, f"[CHYBA OBNOVY] {file.clean_path} ({e})\n", f"[REFRESH ERROR] {file.clean_path} ({e})\n"), "err")
        except RuntimeError as e:
            self.stats["errors"] += 1
            if file.cur_pt_id is not None:
                self.api._patch_graph_point(file.cur_pt_id, {"status": "error", "engine": _tr(self.lang, "Chyba obnovy", "Refresh error")})
            if not file.file_csv_written:
                row_id = file.cur_pt_id if file.cur_pt_id is not None else self.alloc_pt_id()
                self.write_csv_row(
                    row_id, file.cum_gib, file.size_mib,
                    file.avg_mb, file.p5_mb, None, "error_refresh", "", file.clean_path,
                )
            self.emit(f"[ZASTAVENO/CHYBA] {file.clean_path} ({e})\n", "err")
        finally:
            if attempt_started:self.session.settle_attempt132(file.clean_path)
            if not self.retrying and (not self.api._stop_event.is_set() or item_accounted):
                self.prog_done_bytes += file.file_size
                self.prog_files_done += 1
            self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
        return False
