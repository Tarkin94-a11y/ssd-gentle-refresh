import ctypes
import json
import math
import os
import re
import threading
from typing import Any, Dict, List, Set, Tuple
from app.core.windows import (
    CLOUD_FILE_MASK, FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT,
    IO_REPARSE_TAG_CLOUD, IO_REPARSE_TAG_CLOUD_MASK, MAX_GRAPH_ERRORS, MoveSafetyStop,
    SYSTEM_DRIVE_PREFIX, SYSTEM_MOVE_PATH_PREFIXES, StopRequested, kernel32,
    resolve_volume_info,
)

def to_win32_path(path: str) -> str:
    if path.startswith("\\\\.\\"):
        return path
    if path.startswith("\\\\?\\"):
        return path.replace("/", "\\")
    abs_path = os.path.abspath(path.replace("/", "\\"))
    if abs_path.startswith("\\\\"):
        return "\\\\?\\UNC\\" + abs_path[2:]
    return "\\\\?\\" + abs_path


def display_path(path: str) -> str:
    if path.lower().startswith("\\\\?\\volume{"):return path
    if path[:8].lower() == "\\\\?\\unc\\":
        return "\\\\" + path[8:]
    if path.startswith("\\\\?\\"):
        return path[4:]
    return path


def _path_key(path):
    return os.path.normcase(os.path.normpath(display_path(str(path).replace('/','\\'))))


def _legacy_other_volume(path,target,disk):
    # For older log entries the path is the only scope available.
    from app.core.safety import x_disk_id
    drive=os.path.splitdrive(_path_key(path))[0]
    target_drive=os.path.splitdrive(_path_key(target))[0]
    if not all(re.fullmatch('[a-zA-Z]:',d) for d in (drive,target_drive)):return False
    if drive==target_drive:return False
    root=drive+'\\'
    if not disk or kernel32.GetDriveTypeW(root) not in (2,3):return True
    # Prefer the resolved file (possibly inside a mounted volume). For a
    # missing file, inspect the drive root before excluding a SUBST alias.
    try:volume=resolve_volume_info(path)
    except (ValueError,OSError):volume={}
    expected=str(disk).upper()
    if volume.get('is_ready') and volume.get('vol_guid'):
        if x_disk_id(volume)==expected:return False
        if volume.get('final_path'):return True
    try:base=resolve_volume_info(root)
    except (ValueError,OSError):return False
    return bool(base.get('is_ready') and base.get('vol_guid') and x_disk_id(base)!=expected)


def is_cloud_reparse_tag(tag: int) -> bool:
    return (tag & ~IO_REPARSE_TAG_CLOUD_MASK) == IO_REPARSE_TAG_CLOUD


def is_cloud_entry(attrs: int, reparse_tag: int) -> bool:
    if attrs & (FILE_ATTRIBUTE_OFFLINE | CLOUD_FILE_MASK):
        return True
    if not (attrs & FILE_ATTRIBUTE_REPARSE_POINT):
        return False
    if reparse_tag in (0x80000021, 0x8000001E, 0x9000001C, 0x80000018, 0x80000013):
        return True
    return is_cloud_reparse_tag(reparse_tag)


def get_onedrive_env_paths() -> Set[str]:
    roots: Set[str] = set()
    for var in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer"):
        val = os.environ.get(var)
        if val:
            roots.add(os.path.normpath(val).rstrip("\\").lower())
    return roots


def is_onedrive_dir(name_lower: str, clean_entry_path: str, env_roots: Set[str]) -> bool:
    if (
        name_lower in ("onedrive", "dropbox", "icloud drive", "iclouddrive", "google drive", "my drive", "nextcloud", "owncloud", "pcloud")
        or name_lower.startswith("onedrive - ")
        or name_lower.startswith("onedrive_")
    ):
        return True
    norm_p = os.path.normpath(display_path(clean_entry_path)).rstrip("\\").lower()
    if env_roots and norm_p in env_roots:
        return True
    return False


def is_path_under_onedrive(clean_path: str, base_target: str, env_roots: Set[str]) -> bool:
    clean_path = display_path(clean_path).replace("/", "\\")
    dir_path = os.path.dirname(clean_path)
    if not dir_path:
        return False
    drive, rest = os.path.splitdrive(dir_path)
    acc = drive
    for part in (p for p in rest.split("\\") if p):
        acc = f"{acc}\\{part}" if acc else part
        if is_onedrive_dir(part.lower(), acc, env_roots):
            return True
    return False


def is_system_move_path(clean_path: str) -> bool:
    return system_area(clean_path) != 'data'


def system_area(path):
    """Classify a canonical Windows path, including the directory itself."""
    p = _path_key(path)
    if not p.startswith(SYSTEM_DRIVE_PREFIX):
        return 'data'
    parts = p[len(SYSTEM_DRIVE_PREFIX):].split('\\')
    top = parts[0]
    if top in ('boot','efi','bootmgr','bootmgr.efi','bootnxt','bootsect.bak','ntldr','ntdetect.com','boot.ini'):
        return 'boot'
    if top == 'recovery':
        return 'recovery'
    if top == 'users' and len(parts) >= 3 and parts[2] == 'appdata':
        return 'move'
    if (p+'\\').startswith(SYSTEM_MOVE_PATH_PREFIXES):
        return 'move'
    return 'data'


def policy_path(path, policy):
    """Project a SUBST or mounted target onto the resolved system volume."""
    if not policy:
        return path
    if not policy['system']:
        return path
    p = _path_key(path)
    root = policy['root'].rstrip('\\')
    if p == root or p.startswith(root+'\\'):
        return os.path.join(SYSTEM_DRIVE_PREFIX,policy['relative'],p[len(root):].lstrip('\\'))
    return p


def blocked_area(area, method):
    return (area == 'boot' or (area == 'recovery' and method != 'safe')
            or (area == 'move' and method == 'replace'))


def check_write_location(handle, policy, replacing):
    """Use the opened file's normalized volume-relative name, independent of drive letters."""
    from app.core.safety import x_excluded
    if not policy:
        return
    buf = ctypes.create_unicode_buffer(32768)
    n = kernel32.GetFinalPathNameByHandleW(handle,buf,len(buf),1)  # VOLUME_NAME_GUID
    prefix = policy['guid'].rstrip('\\').lower()+'\\'
    if not 0 < n < len(buf) or not buf.value.lower().startswith(prefix):
        raise MoveSafetyStop('Cannot verify file volume / Nelze ověřit svazek souboru')
    if policy['system']:
        actual = SYSTEM_DRIVE_PREFIX + buf.value[len(prefix):]
        area = system_area(actual)
        if blocked_area(area,'replace' if replacing else policy['method']) or x_excluded(actual,policy['filters']):
            raise MoveSafetyStop('Protected system path / Chráněná systémová cesta')


def compute_p5(speeds: List[float]) -> float:
    if not speeds:
        return 0.0
    ordered = sorted(speeds)
    idx = int(0.05 * (len(ordered) - 1))
    return ordered[idx]


def decimate_points_preserve_dips(
    points: List[Dict[str, Any]], max_buckets: int, max_errors: int = MAX_GRAPH_ERRORS
) -> List[Dict[str, Any]]:
    n = len(points)
    if n <= max_buckets or max_buckets < 10:
        return points

    err_indices = [i for i, p in enumerate(points) if p.get("status") == "error"]
    if len(err_indices) <= max_errors:
        keep_err_ids: Set[int] = {points[i]["id"] for i in err_indices}
    else:
        keep_err_ids = set()
        if max_errors > 0:
            last_idx = len(err_indices) - 1
            for k in range(max_errors):
                pos = 0 if max_errors == 1 else int(round(k * last_idx / (max_errors - 1)))
                keep_err_ids.add(points[err_indices[pos]]["id"])

    step = n / max_buckets
    out: List[Dict[str, Any]] = []
    for b in range(max_buckets):
        i0 = int(b * step)
        i1 = n if b == max_buckets - 1 else int((b + 1) * step)
        if i1 <= i0:
            i1 = min(n, i0 + 1)
        chunk = points[i0:i1]
        if not chunk:
            continue
        if len(chunk) == 1:
            out.append(chunk[0])
            continue

        def key_min(p: Dict[str, Any]) -> float:
            vals = [v for v in (p.get("p5"), p.get("avg"), p.get("after_avg")) if v is not None]
            return min(vals) if vals else 1e12

        def key_max(p: Dict[str, Any]) -> float:
            vals = [v for v in (p.get("avg"), p.get("after_avg"), p.get("p5")) if v is not None]
            return max(vals) if vals else 0.0

        p_min = min(chunk, key=key_min)
        p_max = max(chunk, key=key_max)
        chosen: Dict[int, Dict[str, Any]] = {p_min["id"]: p_min, p_max["id"]: p_max}
        for p_item in chunk:
            if p_item["id"] in keep_err_ids:
                chosen[p_item["id"]] = p_item
        for p_item in sorted(chosen.values(), key=lambda x: x["id"]):
            out.append(p_item)
    return out


def load_done_log(log_path: str, min_after_avg: float, full_refresh: bool, pending=None, require_sha=False, partial=None, disk=None, target=None, outside=None) -> Set[Tuple[str, int, int]]:
    done: Set[Tuple[str, int, int]] = set()
    if not os.path.exists(log_path):
        return done
    try:
        with open(log_path, "r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    if not isinstance(rec, dict) or 'path' not in rec:
                        continue
                    key = (_path_key(rec["path"]),
                           int(rec["size"]), int(rec["mtime_ns"]))
                    status = rec.get("status")
                    if disk and str(rec.get('disk') or '').upper()!=str(disk).upper():
                        # Old pending records remain visible but may never authorize a write.
                        if rec.get("disk") or status not in ("pending_verify","sha_mismatch","moved_verify_stopped","modified_during_move"):
                            continue
                    if (target and not rec.get('disk') and status in ('pending_verify','sha_mismatch','moved_verify_stopped','modified_during_move')
                            and _legacy_other_volume(key[0],target,disk)):
                        if outside is not None:outside.add(key[0])
                        continue
                    if status=="mapping_error":
                        if partial is not None:partial.pop(key,None)
                        done.discard(key)
                        continue
                    if status=="partial_move":
                        done.discard(key)
                        if partial is not None:partial[key]=rec
                        continue
                    if partial is not None and status in ("pending_verify","sha_mismatch","moved_verify_stopped","refreshed"):
                        partial.pop(key,None)
                    if status in ("pending_verify","sha_mismatch","moved_verify_stopped","modified_during_move"):
                        done.discard(key)
                        if pending is not None and rec.get("pre_sha") and rec.get("identity"):
                            pending[key] = rec
                        continue
                    if status != "refreshed":
                        continue
                    done.discard(key)
                    if pending is not None:
                        pending.pop(key,None)
                    if rec.get("engine") == "ntfs_move" and not rec.get("sha_verified"):
                        if require_sha or rec.get("sha_status") != "disabled":
                            continue
                    if not full_refresh and not (rec.get("verified_only") and rec.get("sha_verified")):
                        after_val = rec.get("after_avg")
                        if after_val is None:
                            continue
                        af = float(after_val)
                        if not math.isfinite(af) or af < min_after_avg:
                            continue
                    done.add(key)
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        pass
    return done


def check_pause_and_stop(stop_event: threading.Event, pause_event: threading.Event) -> None:
    from app.core.safety import x_check
    x_check(stop_event,pause_event)
    while pause_event.is_set():
        if stop_event.wait(0.1):
            raise StopRequested()
    if stop_event.is_set():
        raise StopRequested()


# ======================================================================================
# NTFS Defrag API engine (auditovaný z v8.6: opravy B4, B11)
# ======================================================================================
