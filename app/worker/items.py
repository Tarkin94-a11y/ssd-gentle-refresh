import json
import os
from typing import Any, Set, Tuple
from app.analytics.budget import GAME_VETO
from app.core.launcher import watch_games12
from app.core.paths import (
    _path_key, check_pause_and_stop, display_path, get_onedrive_env_paths, is_onedrive_dir,
    is_path_under_onedrive,
)
from app.core.safety import x_disk_id, x_excluded, x_fingerprint
from app.core.scanner import iter_eligible_files
from app.core.windows import MoveSafetyStop, _tr, resolve_volume_info
from app.methods.v4_system import v4_alarm, v4_data, v4_excluded


class WorkerFile:
    """One fresh record per iteration, including retries. Fields are set as checks pass."""
    __slots__ = (
        'attrs', 'avg_mb', 'cand', 'clean_path', 'confirmed', 'cum_gib', 'cur_pt_id',
        'file_csv_written', 'file_size', 'identity', 'item', 'item_idx', 'move_spans',
        'move_started', 'mtime_ns', 'nlink', 'p5_mb', 'prefer_move', 'q_pos', 'reparse_tag',
        'size_mib', 'win_path',
    )

    def __init__(self, q_pos, item_idx, item):
        self.q_pos = q_pos
        self.item_idx = item_idx
        self.item = item
        self.cum_gib = self.size_mib = 0.0
        self.move_spans = None
        self.confirmed = []
        self.identity = []
        self.file_csv_written = False
        self.move_started = False


class WorkerItems:
    def second_pass(self, items):
        yield from items
        if self.retry_items:
            self.retrying = True
            self.emit(_tr(self.lang,"[NTFS] Druhý průchod","[NTFS] Second pass")+f" · {len(self.retry_items)}\n","info")
            yield from self.retry_items

    def defer_locked(self, exc,reading=False):
        file = self.current_file
        code = getattr(exc,"winerror",None)
        if self.strict_move and reading and code in (5,32,33) and (code==5 or self.retrying or not self.cfg.get('retry_locked',True)):
            self.stats['errors']+=1
            self.emit(_tr(self.lang,'[NEÚPLNÝ SCAN] ','[INCOMPLETE SCAN] ')+str(exc)+' · '+file.clean_path+'\n','err')
        if self.move_mode and code == 5:
            self.emit(_tr(self.lang,"[NTFS] Přístup odepřen. Zkontroluj oprávnění.","[NTFS] Access denied. Check permissions.")+f" · {file.clean_path}\n","warn")
        if (self.move_mode or self.strict_move) and (code == 5 or ((self.retrying or not self.cfg.get("retry_locked", True)) and code in (32,33))):
            if reading and code in (32,33):
                self.stats["locked_read_skipped"] += 1
                return True
            self.stats["still_locked"] += 1
            self.stats["locked_bytes"] += int(file.item["size"] if self.use_dry_queue else file.item[1])
            if code in (32,33):
                self.emit(_tr(self.lang,"[NTFS] Čeká na uvolnění","[NTFS] Waiting for unlock")+f" · {file.clean_path}\n","warn")
                return True
        if not (self.move_mode or self.strict_move) or self.retrying or not self.cfg.get("retry_locked", True):
            return False
        if code not in (32,33):
            return False
        self.retry_items.append((file.item_idx,file.item))
        self.stats["retry_queued"] += 1
        self.emit(_tr(self.lang,"[NTFS] Zkusím znovu","[NTFS] Will retry")+f" · {file.clean_path}\n","warn")
        return True

    def check_media(self, exc,path):
        if (self.move_mode or self.strict_move) and getattr(exc,"winerror",None) in (21,23,27,29,30,31,1117,1167,1392,1393):
            v4_alarm(self.session,{},str(exc))
            raise MoveSafetyStop(f"{path} · {exc}") from exc

    def process_items(self) -> None:
        self.onedrive_env_roots = get_onedrive_env_paths() if self.skip_onedrive or self.pending else set()
        self.root_clean = self.target_path.rstrip("\\")
        def _target_in_onedrive(path_s: str) -> bool:
            dr, rs = os.path.splitdrive(path_s.rstrip("\\"))
            ac = dr
            for pt in (x for x in rs.split("\\") if x):
                ac = f"{ac}\\{pt}" if ac else pt
                if is_onedrive_dir(pt.lower(), ac, self.onedrive_env_roots):
                    return True
            return False

        if self.skip_onedrive and _target_in_onedrive(self.root_clean):
            self.emit(
                _tr(
                    self.lang,
                    f"[ONEDRIVE - PŘESKOČENO] Cílová složka '{self.target_path}' je OneDrive a máš zapnuté "
                    f"'Přeskočit celé OneDrive'.\n",
                    f"[ONEDRIVE - SKIPPED] Target folder '{self.target_path}' is inside OneDrive and "
                    f"'Skip entire OneDrive' is enabled.\n",
                ),
                "warn",
            )
            self.root_blocked_onedrive = True
        else:
            self.root_blocked_onedrive = False

        self.seen_queue_inodes: Set[Tuple[int, int]] = set()
        self.queued_cum_bytes = 0
        self.scan_completed_ok = False
        if self.root_blocked_onedrive:
            work_items: Any = ()
        elif self.session and self.cfg.get('xmode')=='VERIFY':
            def progress12(path,n):
                self.stats['scanned_files']+=1
                self.stats['scanned_bytes']+=n
                self.set_status(_tr(self.lang,'Kontrolní čtení','Verification Scan'),path,self.stats)
                self.update_progress(force_pct=100*self.stats['scanned_files']/max(1,len(self.cfg['tasks20'])))
            self.session.verified_progress12=progress12
            self.session.guard12=self.check_thermal_guard
            self.session.verify_stats=self.stats
            self.session.recheck(self.cfg['tasks20'],self.buf,self.block_size)
            if self.cfg['tasks20'] and json.loads(self.cfg['tasks20'][0]['data']).get('manual12'):
                self.api._review=dict(mode='CHECK12',id=self.session.id,origin=json.loads(self.cfg['tasks20'][0]['data'])['origin'])
            work_items=()
        elif self.use_dry_queue:
            self.dry_queue_started = True
            work_items = zip(self.dry_run_order, self.dry_snapshot, strict=True)
        else:
            work_items = enumerate(iter_eligible_files(
                self.target_path,
                self.min_size_bytes,
                self.skip_onedrive,
                self.include_system,
                self.allow_hardlinks,
                self.stats,
                self.api._stop_event,
                self.api._pause_event,
                unreadable_dirs=self.unreadable_dirs,
                **({'verify_keys':self.pending} if self.pending else {}),
                **({'selected_roots':self.session.opt['game_roots']} if self.session and self.session.opt.get('game_roots') else {}),
            ))

        self.update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

        for q_pos, (item_idx, item) in enumerate(self.second_pass(work_items), 1):
            file = self.current_file = WorkerFile(q_pos, item_idx, item)
            if self.session and getattr(self.session,'pause_requested12',False):
                self.session.pause_requested12=False
                if not self.api._pause_event.is_set() and not self.api._stop_event.is_set():
                    self.api.toggle_pause()
                    self.set_status(_tr(self.lang,'Pauza · nízký přínos. Pokračovat nebo Stop.','Paused · low gain. Resume or Stop.'),'',self.stats)
            check_pause_and_stop(self.api._stop_event, self.api._pause_event)

            if self.session and self.session.opt.get('game_root') and self.apply_mode:
                watch_games12(self.session)
                if x_excluded(display_path(file.item['win_path']),self.session.opt):
                    raise MoveSafetyStop(GAME_VETO)
            if self.apply_mode and self.pending:
                if self.use_dry_queue:
                    file.win_path, file.file_size, file.mtime_ns = str(file.item["win_path"]),int(file.item["size"]),int(file.item["mtime_ns"])
                else:
                    file.win_path, file.file_size, file.mtime_ns = file.item[:3]
                file.clean_path = display_path(file.win_path)
                rec_pending=self.pending.get((_path_key(file.clean_path),file.file_size,file.mtime_ns))
                if rec_pending and self.session:
                    try:
                        normalized=_path_key(file.clean_path)
                        denied=(os.path.normcase(file.clean_path)!=normalized or
                            (self.use_dry_queue and _path_key(file.item.get('path',''))!=normalized) or
                            (str(rec_pending.get('disk') or '').upper()!=self.session.disk and
                             (rec_pending.get('disk') or not self.session.disk or not rec_pending.get('pre_sha') or
                              rec_pending.get('identity')!=x_fingerprint(os.lstat(file.win_path)))) or
                            x_excluded(file.clean_path,self.session.opt) or
                            (rec_pending.get('safe') and v4_excluded(file.clean_path,self.session.opt)) or
                            is_path_under_onedrive(file.clean_path,self.root_clean,self.onedrive_env_roots) or
                            ((self.cfg.get('data_only4') or rec_pending.get('data_only4')) and not v4_data(file.clean_path,os.lstat(file.win_path).st_nlink)) or
                            (self.use_dry_queue and file.item.get("identity")!=rec_pending.get("identity")) or
                            os.path.normcase(os.path.commonpath([self.target_path,file.clean_path]))!=os.path.normcase(os.path.normpath(self.target_path)) or
                            x_disk_id(resolve_volume_info(file.clean_path))!=self.session.disk)
                    except (ValueError,OSError):denied=True
                    if denied:
                        self.stats["modified_skipped"]+=1
                        self.stats["pending_verify"]+=1
                        self.stats["pending_bytes"]+=file.file_size
                        self.emit('[NTFS SHA] '+_tr(self.lang,'Kontrola odložena','Verification deferred')+' · '+file.clean_path+'\n','warn')
                        continue
                if self.verify_pending():
                    if not self.retrying:
                        self.prog_files_done += 1
                        self.prog_done_bytes += file.file_size
                    continue
            if self.session:
                self.threshold=self.cfg['threshold']
                self.p5_threshold=self.threshold*.6
            if self.use_dry_queue:
                if not self.from_queue():
                    continue
            elif not self.from_scan():
                continue
            if not self.apply_mode:
                raise MoveSafetyStop(_tr(self.lang, 'Scan nepovoluje zápis.', 'Scan cannot write files.'))
            stop_pass = self.apply_file()
            if stop_pass:
                break

        if self.unreadable_dirs:
            sample_u = ", ".join(self.unreadable_dirs[:10])
            more_u = f" (+{len(self.unreadable_dirs) - 10})" if len(self.unreadable_dirs) > 10 else ""
            self.emit(_tr(self.lang, f"[VAROVÁNÍ SKENU] Nečitelné položky ({len(self.unreadable_dirs)}): {sample_u}{more_u} — uložená fronta zůstane zachována.\n", f"[SCAN WARNING] Unreadable entries ({len(self.unreadable_dirs)}): {sample_u}{more_u} — saved queue preserved.\n"), "warn")
        if not self.root_blocked_onedrive and not self.unreadable_dirs:
            incomplete = self.strict_move and not self.apply_mode and (
                self.stats['modified_skipped'] or self.stats['still_locked'] or self.stats['locked_read_skipped'])
            self.scan_completed_ok = not incomplete
            if incomplete:
                self.emit(_tr(self.lang,"Neúplný Scan. Soubor se změnil nebo zůstal zamčený.\n",
                         "Incomplete Scan. A file changed or remained locked.\n"),"err")
