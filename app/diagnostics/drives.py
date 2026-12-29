import ctypes
import os
import re
import time
from ctypes import wintypes as wt
from typing import Any, Dict, List, Tuple
from app.core.locks import (
    acquire_physical_disk_mutexes, get_local_drives_info, release_physical_disk_mutex,
)
from app.core.paths import is_cloud_entry, to_win32_path
from app.core.scanner import _inside_refresh_backup
from app.core.telemetry import get_pcie_link_map, query_drive_telemetry
from app.core.windows import (
    ALWAYS_SKIP_DIR_NAMES, AlignedBuffer, DRIVE_FIXED, DRIVE_REMOVABLE,
    FILE_ATTRIBUTE_REPARSE_POINT, FILE_FLAG_BACKUP_SEMANTICS, FILE_FLAG_NO_BUFFERING,
    FILE_FLAG_OPEN_NO_RECALL, FILE_FLAG_OPEN_REPARSE_POINT, FILE_FLAG_SEQUENTIAL_SCAN,
    FILE_SHARE_DELETE, FILE_SHARE_READ, FILE_SHARE_WRITE, GENERIC_READ, MAX_BLOCK_MB,
    OPEN_EXISTING, SKIP_FILE_NAMES, UNSUPPORTED_ATTR_MASK, VERSION, WINDOWS_ROOT, _tr,
    get_local_drive_letter, is_valid_handle, kernel32, resolve_volume_info,
)
from app.diagnostics.latency import diag_block
from app.diagnostics.profiles import profile12
from app.core.ntfs import _REFRESH_BACKUP_DIR


class DriveAPI:
    def probe_drive_threshold(self, target_path: str, block_mb: int = 16) -> Dict[str, Any]:
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:
                return dict(ok=False,error='Busy')
            self._probing=True
        token=None
        try:
            target=str(target_path or '').strip()
            if re.fullmatch(r'[A-Za-z]:',target):target+='\\'
            if not re.match(r'^[A-Za-z]:[\\/]',target) or _inside_refresh_backup(target) or not os.path.isdir(target):
                return dict(ok=False,error='Local folder required')
            vol=resolve_volume_info(target)
            real=vol.get('final_path')
            if not real or not vol.get('vol_guid') or not re.fullmatch(r'[A-Za-z]:\\',vol.get('real_root') or ''):
                return dict(ok=False,error='Unknown volume')
            token,ok,_=acquire_physical_disk_mutexes(vol.get('phys_nums'))
            if not ok:return dict(ok=False,error='Disk busy or unidentified')
            current=resolve_volume_info(real)
            if any(current.get(k)!=vol.get(k) for k in ('vol_guid','phys_nums','real_root','final_path')):
                return dict(ok=False,error='Volume changed')
            return self._probe_threshold(real,block_mb)
        finally:
            release_physical_disk_mutex(token)
            with self._lock:self._probing=False

    def _probe_threshold(self, target_path, block_mb):
        with self._lock:
            if self._running:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze měřit práh.", "Cannot probe threshold while a job is running.")}
        target = str(target_path or "").strip()
        if not target or not os.path.exists(target):
            return {"ok": False, "error": _tr(self._lang, f"Cesta neexistuje: {target}", f"Path does not exist: {target}")}
        if _inside_refresh_backup(target):
            return {"ok": False, "error": _tr(self._lang, "Záložní složka je chráněná.", "Backup directory is protected.")}
        try:
            blk_mb = max(1, min(MAX_BLOCK_MB, int(str(block_mb).strip())))
        except ValueError:
            blk_mb = 16
        blk_sz = blk_mb * 1024 * 1024
        letter = get_local_drive_letter(target)
        bus_type = ""
        if letter:
            tel = query_drive_telemetry(letter + "\\")
            bus_type = str(tel.get("bus_type", ""))

        candidates: List[Tuple[int, str]] = []
        skip_dirs = set(ALWAYS_SKIP_DIR_NAMES) | {"onedrive"}
        stack = [(to_win32_path(target), 0)]
        visited = 0
        while stack and visited < 400 and len(candidates) < 20:
            if self._closing:return dict(ok=False,error='Closing')
            cur, depth = stack.pop()
            try:
                with os.scandir(cur) as it:
                    for entry in it:
                        visited += 1
                        if visited > 450:
                            break
                        nl = entry.name.lower()
                        if _REFRESH_BACKUP_DIR.fullmatch(nl):
                            continue
                        try:
                            if getattr(entry.stat(follow_symlinks=False),'st_file_attributes',0) & FILE_ATTRIBUTE_REPARSE_POINT:continue
                            if entry.is_dir(follow_symlinks=False):
                                if depth < 2 and nl not in skip_dirs and not nl.startswith("onedrive - "):
                                    stack.append((entry.path, depth + 1))
                                continue
                            st = entry.stat(follow_symlinks=False)
                            attrs = getattr(st, "st_file_attributes", 0)
                            rtag = getattr(st, "st_reparse_tag", 0)
                            if is_cloud_entry(attrs, rtag) or (attrs & UNSUPPORTED_ATTR_MASK) or (attrs & FILE_ATTRIBUTE_REPARSE_POINT):
                                continue
                            if nl in SKIP_FILE_NAMES or nl.endswith(".ssdrefresh.tmp"):
                                continue
                            if 16 * 1024 * 1024 <= st.st_size <= 512 * 1024 * 1024:
                                candidates.append((st.st_size, entry.path))
                        except OSError:
                            continue
            except OSError:
                continue

        candidates.sort(key=lambda x: -x[0])
        chosen = candidates[:3]
        speeds: List[float] = []
        if chosen:
            try:
                with AlignedBuffer(blk_sz) as buf:
                    for fsz, wp in chosen:
                        flags = FILE_FLAG_NO_BUFFERING | FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_NO_RECALL | FILE_FLAG_OPEN_REPARSE_POINT
                        if self._privs.get("SeBackupPrivilege"):
                            flags |= FILE_FLAG_BACKUP_SEMANTICS
                        h = kernel32.CreateFileW(wp, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, None, OPEN_EXISTING, flags, None)
                        if not is_valid_handle(h):
                            continue
                        try:
                            max_read = min(fsz, 128 * 1024 * 1024)
                            got = 0
                            t_sum = 0.0
                            br = wt.DWORD(0)
                            while got < max_read:
                                t0 = time.perf_counter()
                                ok = kernel32.ReadFile(h, buf.ptr, blk_sz, ctypes.byref(br), None)
                                dt = max(time.perf_counter() - t0, 1e-9)
                                if not ok or br.value == 0:
                                    break
                                got += br.value
                                t_sum += dt
                                if br.value < blk_sz:
                                    break
                            if got >= 8 * 1024 * 1024 and t_sum > 0:
                                speeds.append((got / 1_000_000.0) / t_sum)
                        finally:
                            kernel32.CloseHandle(h)
            except Exception:
                pass

        if speeds:
            speeds.sort()
            med = speeds[len(speeds) // 2]
            suggested = max(150, int(round((med * 0.45) / 100.0) * 100))
            return {
                "ok": True,
                "measured_mb_s": round(med, 0),
                "suggested_mb_s": suggested, "block_hint":diag_block(suggested)//1048576,
                "files_used": len(speeds),
                "bus_type": bus_type,
                "estimated": False,
            }
        fallback = 2000 if bus_type == "NVMe" else (250 if bus_type == "SATA" else 300)
        return {
            "ok": True,
            "measured_mb_s": None,
            "suggested_mb_s": fallback, "block_hint":diag_block(fallback)//1048576,
            "files_used": 0,
            "bus_type": bus_type,
            "estimated": True,
        }

    def get_drive_diagnostics(self) -> Dict[str, Any]:
        lang = self._lang
        pcie_map = get_pcie_link_map()
        drives: List[Dict[str, Any]] = []
        if kernel32 is not None:
            mask = kernel32.GetLogicalDrives()
            for i in range(26):
                if mask & (1 << i):
                    letter = f"{chr(65 + i)}:\\"
                    if kernel32.GetDriveTypeW(letter) in (DRIVE_FIXED, DRIVE_REMOVABLE):
                        drives.append(query_drive_telemetry(letter, pcie_map=pcie_map, collect_diag=True))
        lines = [
            f"SSD Gentle Refresh v{VERSION} — " + _tr(lang, "Diagnostika disků", "Drive Diagnostics"),
            _tr(lang, f"Práva: {'Správce' if self._admin_mode else 'Standardní uživatel'}", f"Privileges: {'Administrator' if self._admin_mode else 'Standard user'}"),
            "=" * 64,
        ]
        for d in drives:
            if d.get("pcie_cur_gen") or d.get("pcie_max_gen"):
                cur_g = f"Gen{d['pcie_cur_gen'] or d['pcie_max_gen']}" + (f" x{d['pcie_cur_width']}" if d.get("pcie_cur_width") else "")
                max_g = f"Gen{d['pcie_max_gen']}" + (f" x{d['pcie_max_width']}" if d.get("pcie_max_width") else "") if d.get("pcie_max_gen") else ""
                pcie_s = f"{cur_g} (max {max_g})" if max_g else cur_g
            else:
                pcie_s = "—"
            lines.append(f"[{d['drive']}] {d['model'] or '?'} | Disk {d['phys_num']} | {d['bus_type'] or '?'} | {d['media_type'] or '?'} | {d['sector_fmt'] or '?'}")
            lines.append(f"  PCIe: {pcie_s} | Temp: {d['temp_c']} C (src={d['temp_source'] or 'none'}, sensors={d['sensors_c']}, warn={d['warn_temp_c']}, crit={d['crit_temp_c']})")
            if any(d.get(k) is not None for k in ("health_pct", "pct_used", "tb_read", "tb_written", "power_on_hours", "power_cycles")):
                lines.append(
                    f"  Health: {d['health_pct']}% | used={d['pct_used']}% | spare={d['avail_spare']}% (thr={d['avail_spare_thresh']}%) | TBR={d['tb_read']} TB | TBW={d['tb_written']} TB | cycles={d['power_cycles']} | unsafe={d['unsafe_shutdowns']} | media_err={d['media_errors']} | err_log={d['error_log_entries']} | POH={d['power_on_hours']} h | crit_warn={d['crit_warning']}"
                )
            for pl in d.get("diag_probes", []):
                lines.append(f"    - {pl}")
            lines.append("-" * 64)
        return {"ok": True, "report": "\n".join(lines), "drives": drives}

    def refresh_telemetry(self, path_or_drive: str) -> Dict[str, Any]:
        drives = get_local_drives_info()
        active = None
        letter = get_local_drive_letter(path_or_drive) if path_or_drive else None
        if letter:
            target_root = letter + "\\"
            target_root=(resolve_volume_info(path_or_drive).get('real_root') or '').upper()
            for d in drives:
                if d["drive"].upper() == target_root:
                    active = d
                    break
        if active is None and drives and not path_or_drive:
            active = drives[0]
        return {"drives": drives, "active": active}

    def ez_volume(self, target):
        path = str(target or '').strip()
        if re.fullmatch(r'[A-Za-z]:', path):
            path += '\\'
        if not path or not os.path.isdir(path):
            return {'error': _tr(self._lang,'Vyber existující složku.','Select an existing folder.')}
        volume=resolve_volume_info(os.path.abspath(path))
        info=self._ez_volume_info(volume)
        if not info.get('error'):
            info['calibration']=profile12(self,volume,16)
        return info

    def _ez_volume_info(self, volume):
        windows = resolve_volume_info(WINDOWS_ROOT) if WINDOWS_ROOT else {}
        guid = str(volume.get('vol_guid') or '').upper()
        system_guid = str(windows.get('vol_guid') or '').upper()
        if not guid or not system_guid:
            return {'error': _tr(self._lang,'EZ nedokáže určit svazek. Zkontroluj cíl v Pro.',
                                 'EZ cannot identify this volume. Check the target in Pro.')}
        return {'system': guid == system_guid, 'guid': guid, 'root': volume.get('real_root','')}
