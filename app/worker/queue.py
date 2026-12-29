import os
import time
from app.core.locking import x_guard
from app.core.paths import _path_key, display_path, is_cloud_entry, is_path_under_onedrive
from app.core.safety import queue_volume, x_clusters, x_disk_id, x_fingerprint
from app.core.scanner import _inside_refresh_backup
from app.core.windows import (
    ERROR_ACCESS_DENIED, ERROR_LOCK_VIOLATION, ERROR_SHARING_VIOLATION,
    FILE_ATTRIBUTE_REPARSE_POINT, MoveSafetyStop, SKIP_FILE_NAMES, SourceModifiedError,
    UNSUPPORTED_ATTR_MASK, _tr, resolve_volume_info,
)
from app.methods.v2_hybrid import route_move12


class WorkerQueue:
    def from_queue(self) -> bool:
        """Validate a queued file. Return True only when ready for the write checks."""
        file = self.current_file
        file.cand = file.item
        file.win_path = str(file.cand["win_path"])
        file.clean_path = os.path.normpath(display_path(str(file.cand.get("path") or file.win_path)))
        expected_size = int(file.cand["size"])
        expected_mtime_ns = int(file.cand["mtime_ns"])
        file.avg_mb = file.cand.get("avg")
        file.p5_mb = file.cand.get("p5")
        file.cur_pt_id = None
        file.size_mib = expected_size / (1024 * 1024)

        def _finish_queue_item(expected_size=expected_size) -> None:
            if not self.retrying:
                self.prog_done_bytes += expected_size
                self.prog_files_done += 1
            self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

        if self.cfg.get('queue_volume'):
            if (_path_key(file.win_path)!=_path_key(file.clean_path) or
                    queue_volume(resolve_volume_info(file.clean_path))!=self.cfg['queue_volume']):
                raise MoveSafetyStop(_tr(self.lang,'Změna cílového svazku. Zopakuj Scan.','Target volume changed. Repeat Scan.'))
            try:
                if os.path.normcase(os.path.commonpath([self.target_path,file.clean_path]))!=os.path.normcase(os.path.normpath(self.target_path)):
                    raise ValueError()
            except ValueError:
                raise MoveSafetyStop('Queue target changed') from None
        if self.session:
            if not self.session.before_file(file.clean_path,expected_size) or self.session.skip_low(file.clean_path,expected_size,expected_mtime_ns):
                _finish_queue_item()
                return False
            self.session.measure=dict(file.cand.get('metrics',{}))
            self.threshold=self.session.measure.get('threshold',self.log_thresh)
            self.trig_thresh=self.threshold
            self.trig_p5_thresh=self.p5_threshold=self.threshold*.6
            file.identity=file.cand.get('identity',[])
            if self.session.strict:
                try:
                    if _path_key(file.win_path)!=_path_key(file.clean_path):raise ValueError()
                    if os.path.normcase(os.path.commonpath([self.target_path,file.clean_path]))!=os.path.normcase(os.path.normpath(self.target_path)):raise ValueError()
                    if x_disk_id(resolve_volume_info(file.clean_path))!=self.session.disk:raise ValueError()
                    x_guard(file.win_path,file.identity)
                    if self.session.opt['selective']:
                        file.move_spans=x_clusters(file.cand.get('ranges'),expected_size,self.vol_ctx.cluster_size)
                except (ValueError,TypeError,OSError,SourceModifiedError) as err:
                    self.check_media(err,file.clean_path)
                    if getattr(err,'winerror',None) in (5,32,33):
                        self.defer_locked(err)
                        _finish_queue_item()
                        return False
                    self.stats['modified_skipped']+=1
                    _finish_queue_item()
                    return False
        if self.avg_only and file.avg_mb is not None and file.avg_mb >= self.trig_thresh:
            self.stats["skipped_avg_only"] += 1
            row_id = self.alloc_pt_id()
            self.write_csv_row(
                row_id, self.queued_cum_bytes / (1024 ** 3), file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_avg_only", "", file.clean_path,
            )
            p5_note = (_tr(self.lang, f", P5 {file.p5_mb:.0f} ignorováno", f", P5 {file.p5_mb:.0f} ignored")) if file.p5_mb is not None else ""
            self.emit(
                _tr(
                    self.lang,
                    f"[AVG-ONLY - PŘESKOČENO] avg {file.avg_mb:.0f} >= {self.trig_thresh:.0f} MB/s"
                    f"{p5_note} (ponecháno ve frontě) | {file.clean_path}\n",
                    f"[AVG-ONLY - SKIPPED] avg {file.avg_mb:.0f} >= {self.trig_thresh:.0f} MB/s"
                    f"{p5_note} (kept in queue) | {file.clean_path}\n",
                ),
                "info",
            )
            _finish_queue_item()
            return False

        if self.skip_onedrive and is_path_under_onedrive(file.clean_path, self.root_clean, self.onedrive_env_roots):
            self.emit(_tr(self.lang, f"[ONEDRIVE - PŘESKOČENO] {file.clean_path}\n", f"[ONEDRIVE - SKIPPED] {file.clean_path}\n"), "warn")
            _finish_queue_item()
            return False

        name_lower = os.path.basename(file.clean_path).lower()
        if (name_lower in SKIP_FILE_NAMES or name_lower.endswith(".ssdrefresh.tmp")
                or _inside_refresh_backup(file.win_path) or _inside_refresh_backup(file.clean_path)):
            self.done_dry_indices.add(file.item_idx)
            _finish_queue_item()
            return False

        try:
            st = os.lstat(file.win_path)
        except FileNotFoundError:
            self.stats["skipped_missing"] += 1
            row_id = self.alloc_pt_id()
            self.write_csv_row(
                row_id, self.queued_cum_bytes / (1024 ** 3), file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_missing", "", file.clean_path,
            )
            self.emit(_tr(self.lang, f"[CHYBÍ - PŘESKOČENO] Soubor už neexistuje: {file.clean_path}\n", f"[MISSING - SKIPPED] File no longer exists: {file.clean_path}\n"), "warn")
            self.done_dry_indices.add(file.item_idx)
            _finish_queue_item()
            return False
        except OSError as e:
            self.check_media(e,file.clean_path)
            winerr = getattr(e, "winerror", None)
            if winerr in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
                if not self.defer_locked(e,reading=True):self.stats["locked_read_skipped"] += 1
                self.emit(_tr(self.lang, f"[ZAMČENO - PONECHÁNO VE FRONTĚ] {file.clean_path} ({e})\n", f"[LOCKED - KEPT IN QUEUE] {file.clean_path} ({e})\n"), "warn")
            else:
                self.stats["errors"] += 1
                self.emit(_tr(self.lang, f"[CHYBA STAT] {file.clean_path} ({e})\n", f"[STAT ERROR] {file.clean_path} ({e})\n"), "err")
            _finish_queue_item()
            return False

        file.file_size = st.st_size
        file.mtime_ns = st.st_mtime_ns
        file.attrs = getattr(st, "st_file_attributes", 0)
        file.reparse_tag = getattr(st, "st_reparse_tag", 0)
        file.nlink = st.st_nlink
        if self.use_dry_queue:
            file.identity=file.cand.get("identity")
            if not file.identity or file.identity!=x_fingerprint(st):
                self.stats["modified_skipped"] += 1
                self.emit(_tr(self.lang,"Změna identity nebo stará fronta. Zopakuj Scan. ","Identity changed or old queue. Scan again. ")+file.clean_path+"\n","warn")
                _finish_queue_item()
                return False
        file.size_mib = file.file_size / (1024 * 1024)

        if file.file_size != expected_size or file.mtime_ns != expected_mtime_ns:
            self.stats["modified_skipped"] += 1
            row_id = self.alloc_pt_id()
            self.write_csv_row(
                row_id, self.queued_cum_bytes / (1024 ** 3), file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_modified", "", file.clean_path,
            )
            self.emit(
                _tr(
                    self.lang,
                    f"[ZMĚNĚNO OD DRY-RUN - PŘESKOČENO] {file.clean_path} "
                    f"(jiná velikost nebo mtime)\n",
                    f"[MODIFIED SINCE DRY-RUN - SKIPPED] {file.clean_path} "
                    f"(size or mtime changed)\n",
                ),
                "warn",
            )
            self.done_dry_indices.add(file.item_idx)
            _finish_queue_item()
            return False

        if is_cloud_entry(file.attrs, file.reparse_tag):
            self.stats["cloud_apply_skipped"] += 1
            row_id = self.alloc_pt_id()
            self.write_csv_row(
                row_id, self.queued_cum_bytes / (1024 ** 3), file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_cloud", "", file.clean_path,
            )
            self.emit(_tr(self.lang, f"[CLOUD-SYNC - PŘESKOČENO] {file.clean_path}\n", f"[CLOUD-SYNC - SKIPPED] {file.clean_path}\n"), "warn")
            self.done_dry_indices.add(file.item_idx)
            _finish_queue_item()
            return False

        if file.file_size == 0 or (file.attrs & UNSUPPORTED_ATTR_MASK) or (file.attrs & FILE_ATTRIBUTE_REPARSE_POINT):
            row_id = self.alloc_pt_id()
            self.write_csv_row(
                row_id, self.queued_cum_bytes / (1024 ** 3), file.size_mib,
                file.avg_mb, file.p5_mb, None, "skipped_unsupported", "", file.clean_path,
            )
            self.emit(_tr(self.lang, f"[NEPODPOROVÁNO - PŘESKOČENO] {file.clean_path}\n", f"[UNSUPPORTED - SKIPPED] {file.clean_path}\n"), "warn")
            self.done_dry_indices.add(file.item_idx)
            _finish_queue_item()
            return False

        if file.nlink > 1:
            if not self.allow_hardlinks:
                row_id = self.alloc_pt_id()
                self.write_csv_row(
                    row_id, self.queued_cum_bytes / (1024 ** 3), file.size_mib,
                    file.avg_mb, file.p5_mb, None, "skipped_hardlink", "", file.clean_path,
                )
                self.emit(_tr(self.lang, f"[HARDLINK - PŘESKOČENO V1] {file.clean_path} (ponecháno pro hybrid/move)\n", f"[HARDLINK - SKIPPED V1] {file.clean_path} (kept for hybrid/move)\n"), "warn")
                _finish_queue_item()
                return False
            if st.st_ino:
                ino_key = (st.st_dev, st.st_ino)
                if not self.retrying and ino_key in self.seen_queue_inodes:
                    self.stats["hardlink_dedup"] += 1
                    self.done_dry_indices.add(file.item_idx)
                    _finish_queue_item()
                    return False
                self.seen_queue_inodes.add(ino_key)

        if not self.ignore_log:
            key = (_path_key(file.clean_path), file.file_size, file.mtime_ns)
            if key in self.done_set:
                self.stats["log_skipped"] += 1
                self.done_dry_indices.add(file.item_idx)
                _finish_queue_item()
                return False

        self.queued_cum_bytes += file.file_size
        file.cum_gib = self.queued_cum_bytes / (1024 ** 3)
        file.prefer_move = route_move12(self.method,file.nlink,file.clean_path,self.cfg.get('write_policy'))
        now = time.perf_counter()
        if now - self.last_ui_push >= 0.12:
            self.set_status(
                _tr(self.lang, f"Obnovuji z fronty DRY-RUN ({file.q_pos}/{len(self.dry_snapshot)})...", f"Refreshing from DRY-RUN queue ({file.q_pos}/{len(self.dry_snapshot)})..."),
                file.clean_path,
                self.stats,
            )
            self.last_ui_push = now

        self.stats["cold_files"] += 1
        self.stats["cold_bytes"] += file.file_size
        file.cur_pt_id = self.alloc_pt_id()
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
        return True
