import ctypes
import json
import os
import re
import shutil
import sys
import threading
import time
import uuid
from ctypes import wintypes as wt
from typing import Any, Dict, List, Optional, Tuple
from app.core.telemetry import (
    _DISK_MUTEX_LOCK, _HELD_DISK_MUTEXES, get_pcie_link_map, query_drive_telemetry,
)
from app.core.windows import (
    DRIVE_FIXED, DRIVE_REMOVABLE, DWMWA_CAPTION_COLOR, DWMWA_TEXT_COLOR,
    DWMWA_USE_IMMERSIVE_DARK_MODE, DWMWA_WINDOW_CORNER_PREFERENCE, ERROR_ACCESS_DENIED,
    ICON_FILENAME, SEM_FAILCRITICALERRORS, SEM_NOOPENFILEERRORBOX, WAIT_ABANDONED,
    WAIT_OBJECT_0, advapi32, dwmapi, get_physical_drive_number, get_resource_path, kernel32,
    user32, volume_locked_error,
)

class _SECURITY_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("nLength", wt.DWORD),
        ("lpSecurityDescriptor", wt.LPVOID),
        ("bInheritHandle", wt.BOOL),
    ]


class _DiskMutexToken:
    """Owns one Global\\ Win32 mutex on a dedicated holder thread."""

    def __init__(self, phys_num: int, name_used: str, release_ev: threading.Event, thread: threading.Thread):
        self.phys_num = phys_num
        self.name_used = name_used
        self._release_ev = release_ev
        self._thread = thread
        self._rel_lock = threading.Lock()
        self._released = False

    def release(self) -> None:
        with self._rel_lock:
            if self._released:
                return
            self._released = True
            self._release_ev.set()
            try:
                self._thread.join(timeout=2.0)
            except Exception:
                pass


class _MultiDiskMutexToken:
    def __init__(self, tokens: List[Any]):
        self.tokens = tokens

    def release(self) -> None:
        for tk in reversed(self.tokens):
            release_physical_disk_mutex(tk)


def _create_global_mutex_with_au_dacl(name: str) -> Tuple[Optional[int], int]:
    """Create a mutex allowing Authenticated Users SYNCHRONIZE | MUTEX_MODIFY_STATE (Admin <-> non-Admin)."""
    sd_ptr = wt.LPVOID(None)
    sa_ref = None
    try:
        if advapi32 is not None and advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            "D:(A;;0x001F0001;;;SY)(A;;0x001F0001;;;BA)(A;;0x00120001;;;AU)", 1, ctypes.byref(sd_ptr), None
        ) and sd_ptr.value:
            sa = _SECURITY_ATTRIBUTES()
            sa.nLength = ctypes.sizeof(_SECURITY_ATTRIBUTES)
            sa.lpSecurityDescriptor = sd_ptr.value
            sa.bInheritHandle = False
            sa_ref = ctypes.byref(sa)
        h = kernel32.CreateMutexW(sa_ref, False, name)
        err = ctypes.get_last_error() if not h else 0
        return (h if h else None, err)
    finally:
        if sd_ptr.value:
            kernel32.LocalFree(sd_ptr.value)


def acquire_physical_disk_mutex(phys_num: Optional[int]) -> Tuple[Optional[Any], bool]:
    if kernel32 is None or type(phys_num) is not int or phys_num < 0:
        return (None, False)
    pnum = int(phys_num)
    with _DISK_MUTEX_LOCK:
        if pnum in _HELD_DISK_MUTEXES:
            return (None, False)
        _HELD_DISK_MUTEXES.add(pnum)

    ready_ev = threading.Event()
    release_ev = threading.Event()
    state_lock = threading.Lock()
    outcome: Dict[str, Any] = {"ok": False, "name": "", "cancelled": False}

    def _holder() -> None:
        h_mut = None
        name_used = ""
        owns = False
        try:
            # Never switch namespaces: an inaccessible mutex may already be held.
            name_used = f"Global\\SSDGentleRefresh_Disk_{pnum}"
            h_mut, err = _create_global_mutex_with_au_dacl(name_used)
            if not h_mut and err == ERROR_ACCESS_DENIED:
                h_mut = kernel32.OpenMutexW(0x00100001, False, name_used)
            if not h_mut:
                ready_ev.set()
                return
            w = kernel32.WaitForSingleObject(h_mut, 0)
            if w in (WAIT_OBJECT_0, WAIT_ABANDONED):
                owns = True
                with state_lock:
                    if outcome["cancelled"]:
                        return
                    outcome["ok"] = True
                    outcome["name"] = name_used
                ready_ev.set()
                release_ev.wait()
            else:
                ready_ev.set()
        except Exception:
            ready_ev.set()
        finally:
            if h_mut:
                if owns:
                    try:
                        kernel32.ReleaseMutex(h_mut)
                    except Exception:
                        pass
                kernel32.CloseHandle(h_mut)
            with _DISK_MUTEX_LOCK:
                _HELD_DISK_MUTEXES.discard(pnum)

    th = threading.Thread(target=_holder, name=f"DiskMutex-{pnum}", daemon=True)
    try:
        th.start()
    except BaseException as exc:
        release_ev.set()
        with _DISK_MUTEX_LOCK:_HELD_DISK_MUTEXES.discard(pnum)
        if not isinstance(exc,Exception):raise
        return None,False
    if not ready_ev.wait(timeout=3.0):
        with state_lock:
            outcome["cancelled"] = True
            release_ev.set()
        th.join(timeout=1.0)
        return (None, False)
    with state_lock:
        ok = bool(outcome["ok"])
        nm = str(outcome["name"])
    if not ok:
        th.join(timeout=1.0)
        return (None, False)
    return (_DiskMutexToken(pnum, nm, release_ev, th), True)


def acquire_physical_disk_mutexes(phys_nums: List[int]) -> Tuple[Optional[Any], bool, Optional[int]]:
    if not phys_nums or any(type(n) is not int or n<0 for n in phys_nums):
        return None,False,None
    tokens: List[Any] = []
    for pnum in sorted(set(phys_nums)):
        tk, ok = acquire_physical_disk_mutex(pnum)
        if not ok or not tk:
            for prev in reversed(tokens):
                release_physical_disk_mutex(prev)
            return (None, False, pnum)
        if tk is not None:
            tokens.append(tk)
    if not tokens:
        return (None, False, None)
    if len(tokens) == 1:
        return (tokens[0], True, None)
    return (_MultiDiskMutexToken(tokens), True, None)


def release_physical_disk_mutex(h_mutex: Optional[Any]) -> None:
    if h_mutex is None:
        return
    if isinstance(h_mutex, (_DiskMutexToken, _MultiDiskMutexToken)):
        h_mutex.release()
        return
    if kernel32 is not None:
        try:
            kernel32.CloseHandle(h_mutex)
        except Exception:
            pass


def sort_dry_candidates(items: List[Dict[str, Any]], sort_mode: str) -> List[Dict[str, Any]]:
    mode = str(sort_mode or "keep").lower()
    if mode == "avg_asc":
        return sorted(items, key=lambda c: (float(c["avg"]) if c.get("avg") is not None else 1e12, float(c["p5"]) if c.get("p5") is not None else 1e12))
    if mode == "p5_asc":
        return sorted(items, key=lambda c: (float(c["p5"]) if c.get("p5") is not None else 1e12, float(c["avg"]) if c.get("avg") is not None else 1e12))
    if mode == "size_desc":
        return sorted(items, key=lambda c: -int(c.get("size", 0)))
    if mode == "size_asc":
        return sorted(items, key=lambda c: int(c.get("size", 0)))
    if mode == "path_asc":
        return sorted(items, key=lambda c: str(c.get("path", "")).lower())
    return list(items)


def _atomic_write_json(path: str, payload: Any) -> None:
    parent = os.path.dirname(path) or "."
    os.makedirs(parent, exist_ok=True)
    tmp_path = f"{path}.{uuid.uuid4().hex}.tmp"
    try:
        with open(tmp_path, "x", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except Exception:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except OSError:
            pass
        raise


def get_local_drives_info() -> List[Dict[str, Any]]:
    drives: List[Dict[str, Any]] = []
    if kernel32 is None:
        return drives
    try:
        kernel32.SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOOPENFILEERRORBOX)
    except Exception:
        pass
    mask = kernel32.GetLogicalDrives()
    sys_drive = (os.environ.get("SystemDrive") or "C:").upper().rstrip("\\") + "\\"
    pcie_map = get_pcie_link_map()
    disk_cache: Dict[int, Dict[str, Any]] = {}
    for i in range(26):
        if mask & (1 << i):
            letter = f"{chr(65 + i)}:\\"
            dtype = kernel32.GetDriveTypeW(letter)
            if dtype in (DRIVE_FIXED, DRIVE_REMOVABLE):
                dos=ctypes.create_unicode_buffer(32768)
                if kernel32.QueryDosDeviceW(letter[:2],dos,len(dos)) and re.match(r"^\\\?\?\\[A-Za-z]:\\",dos.value):continue
                locked_removable=False
                # Skip empty removable card readers / floppies
                if dtype == DRIVE_REMOVABLE:
                    fs_chk = ctypes.create_unicode_buffer(32)
                    ctypes.set_last_error(0)
                    if not kernel32.GetVolumeInformationW(letter, None, 0, None, None, None, fs_chk, 32):
                        if not volume_locked_error(ctypes.get_last_error()):continue
                        locked_removable=True
                pnum = get_physical_drive_number(letter)
                if pnum is not None and pnum in disk_cache:
                    # Reuse physical-disk telemetry for sibling partitions (e.g. C:\ & D:\ on Disk 0)
                    tel = dict(disk_cache[pnum])
                    tel["drive"] = letter
                    tel["is_system"] = letter.upper() == sys_drive
                    fs_buf = ctypes.create_unicode_buffer(64)
                    ctypes.set_last_error(0)
                    if kernel32.GetVolumeInformationW(letter, None, 0, None, None, None, fs_buf, 64):
                        tel["fs_type"] = fs_buf.value
                        tel["is_ready"] = True
                        tel["is_locked"] = False
                    else:
                        ev_s = ctypes.get_last_error()
                        tel["fs_type"] = ""
                        tel["is_ready"] = False
                        tel["is_locked"] = volume_locked_error(ev_s)
                    tel["drive_type"] = int(dtype)
                    tel["total_gb"] = tel["free_gb"] = tel["used_gb"] = tel["used_pct"] = 0.0
                    try:
                        usage = shutil.disk_usage(letter)
                        tel["total_gb"] = round(usage.total / (1024 ** 3), 1)
                        tel["free_gb"] = round(usage.free / (1024 ** 3), 1)
                        tel["used_gb"] = round(usage.used / (1024 ** 3), 1)
                        tel["used_pct"] = round((usage.used / max(1, usage.total)) * 100.0, 1)
                    except OSError:
                        pass
                else:
                    tel = query_drive_telemetry(letter, pcie_map=pcie_map)
                    if pnum is not None and tel.get("model"):
                        disk_cache[pnum] = dict(tel)
                if locked_removable:tel.update(is_locked=True,is_ready=False)
                tel["is_system"] = letter.upper() == sys_drive
                drives.append(tel)
    return drives


def _find_own_hwnd(window_title: str = "") -> Optional[int]:
    if user32 is None:
        return None
    my_pid = os.getpid()
    found: List[int] = []
    cb_type = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd: int, _lp: int) -> bool:
        pid = wt.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == my_pid and user32.IsWindowVisible(hwnd):
            found.append(hwnd)
        return True

    user32.EnumWindows(cb_type(_cb), 0)
    if found:
        return found[0]
    return None


def apply_win11_frame_theme(window_title: str, theme: str = "dark", set_icon: bool = False) -> None:
    if user32 is None or dwmapi is None:
        return
    try:
        hwnd = None
        for _ in range(100 if set_icon else 10):
            hwnd = _find_own_hwnd(window_title)
            if hwnd:
                break
            time.sleep(0.08)
        if not hwnd:
            return

        win_build = getattr(sys.getwindowsversion(), "build", 0) if hasattr(sys, "getwindowsversion") else 0
        is_dark = theme != "light"
        if win_build >= 18985:
            dark_val = ctypes.c_int(1 if is_dark else 0)
            dwmapi.DwmSetWindowAttribute(
                wt.HWND(hwnd), DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(dark_val), ctypes.sizeof(dark_val)
            )
        elif win_build >= 17763:
            dark_val = ctypes.c_int(1 if is_dark else 0)
            dwmapi.DwmSetWindowAttribute(
                wt.HWND(hwnd), 19, ctypes.byref(dark_val), ctypes.sizeof(dark_val)
            )
        if win_build >= 22000:
            # COLORREF = 0x00BBGGRR (Windows 11 only)
            cap_color = ctypes.c_uint32(0x001B110C if is_dark else 0x00FBF6F3)
            dwmapi.DwmSetWindowAttribute(
                wt.HWND(hwnd), DWMWA_CAPTION_COLOR, ctypes.byref(cap_color), ctypes.sizeof(cap_color)
            )
            txt_color = ctypes.c_uint32(0x00F5ECE6 if is_dark else 0x00231914)
            dwmapi.DwmSetWindowAttribute(
                wt.HWND(hwnd), DWMWA_TEXT_COLOR, ctypes.byref(txt_color), ctypes.sizeof(txt_color)
            )
            corner_pref = ctypes.c_int(2)
            dwmapi.DwmSetWindowAttribute(
                wt.HWND(hwnd), DWMWA_WINDOW_CORNER_PREFERENCE, ctypes.byref(corner_pref), ctypes.sizeof(corner_pref)
            )

        if set_icon:
            ico_path = get_resource_path(ICON_FILENAME)
            if os.path.exists(ico_path):
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x0010
                WM_SETICON = 0x0080
                h_ico_big = user32.LoadImageW(None, ico_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
                h_ico_sm = user32.LoadImageW(None, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                if h_ico_big:
                    user32.SendMessageW(wt.HWND(hwnd), WM_SETICON, 1, h_ico_big)
                if h_ico_sm:
                    user32.SendMessageW(wt.HWND(hwnd), WM_SETICON, 0, h_ico_sm)
    except Exception:
        pass
