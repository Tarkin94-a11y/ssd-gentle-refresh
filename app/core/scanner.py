import ctypes
import hashlib
import os
import threading
import time
from ctypes import wintypes as wt
from typing import Dict, Iterator, List, Optional, Set, Tuple
from app.core.paths import (
    _path_key, check_pause_and_stop, compute_p5, display_path, get_onedrive_env_paths,
    is_cloud_entry, is_onedrive_dir, to_win32_path,
)
from app.core.windows import (
    ALWAYS_SKIP_DIR_NAMES, AlignedBuffer, DEFAULT_LANG, ERROR_HANDLE_EOF,
    FILE_ATTRIBUTE_REPARSE_POINT, FILE_BEGIN, FILE_FLAG_BACKUP_SEMANTICS,
    FILE_FLAG_NO_BUFFERING, FILE_FLAG_OPEN_NO_RECALL, FILE_FLAG_OPEN_REPARSE_POINT,
    FILE_FLAG_SEQUENTIAL_SCAN, FILE_SHARE_DELETE, FILE_SHARE_READ, FILE_SHARE_WRITE,
    GENERIC_READ, MIN_P5_BLOCK_BYTES, NON_SYSTEM_SKIP_DIR_NAMES, OPEN_EXISTING,
    SKIP_FILE_NAMES, SourceModifiedError, UNSUPPORTED_ATTR_MASK, _tr, is_valid_handle,
    kernel32,
)
from app.core.ntfs import _REFRESH_BACKUP_DIR, check_move_handle, get_file_extents

def _inside_refresh_backup(path: str) -> bool:
    parts = os.path.normpath(display_path(path)).split(os.sep)
    return any(_REFRESH_BACKUP_DIR.fullmatch(part) for part in parts)


def scan_skip(stats,reason,size=0):
    for suffix,value in (('_items',1),('_bytes',size)):
        key='skip_'+reason+suffix
        stats[key]=stats.get(key,0)+value

def scan_summary(stats,used,lang):
    measured=stats['scanned_bytes']
    lines=[_tr(lang,'Změřeno','Measured')+f" {measured/2**30:.2f} GiB"]
    if used:
        lines[0]+=_tr(lang,' · obsazeno',' · used')+f" {used/2**30:.2f} GiB · {100*measured/used:.2f} %"
    for k,cs,en in [('system','Systémové složky','System folders'),('onedrive','Složky OneDrive','OneDrive folders'),
            ('links','Přesměrované složky','Redirected folders'),('reserved','Rezervované soubory','Reserved files'),
            ('small','Pod minimem','Below minimum'),('cloud','Cloud / offline','Cloud / offline'),
            ('unsupported','Nepodporované atributy','Unsupported attributes'),('hard','Hardlinky','Hard links'),
            ('filter','Filtry nebo odložené','Filtered or deferred'),('locked','Neúspěšná čtení','Failed read attempts')]:
        n=stats.get('skip_'+k+'_items',0)
        if n:
            val=_tr(lang,cs,en)+f" · {n}"
            if k not in ('system','onedrive','links'):val+=f" · {stats['skip_'+k+'_bytes']/2**30:.3f} GiB"
            lines.append(val)
    lines.append(_tr(lang,'Velikosti přeskočených složek nejsou známé. Poměr velikostí není pokrytí sektorů.','Skipped folder sizes are unknown. Size ratio is not sector coverage.'))
    return '\n'.join(lines)+'\n'

def iter_eligible_files(
    root_dir: str,
    min_size_bytes: int,
    skip_onedrive: bool,
    include_system: bool,
    allow_hardlinks: bool,
    stats: Dict[str, int],
    stop_event: threading.Event,
    pause_event: threading.Event,
    unreadable_dirs: Optional[List[str]] = None,
    selected_roots=None, verify_keys=None,
) -> Iterator[Tuple[str, int, int, int, int, int]]:
    if _inside_refresh_backup(root_dir):
        if unreadable_dirs is not None:
            unreadable_dirs.append(display_path(root_dir))
        return
    skip_dirs = set(ALWAYS_SKIP_DIR_NAMES)
    if not include_system:
        skip_dirs.update(NON_SYSTEM_SKIP_DIR_NAMES)
    onedrive_env_roots = get_onedrive_env_paths() if skip_onedrive else set()

    seen_inodes: Set[Tuple[int, int]] = set()
    root_win = to_win32_path(root_dir)
    # Shared inode tracking spans all selected trees. Never walk their common parent.
    stack = [to_win32_path(r) for r in reversed(selected_roots)] if selected_roots is not None else [root_win]
    starts=set(stack)

    while stack:
        check_pause_and_stop(stop_event, pause_event)

        current_dir = stack.pop()

        try:
            dir_st = os.lstat(current_dir)
            dir_attrs = getattr(dir_st, "st_file_attributes", 0)
            dir_reparse = getattr(dir_st, "st_reparse_tag", 0)
            if selected_roots is not None and dir_attrs & FILE_ATTRIBUTE_REPARSE_POINT:
                raise OSError('Redirected game folder')
            if is_cloud_entry(dir_attrs, dir_reparse):
                stats["cloud_skipped"] += 1
                continue
        except OSError:
            if current_dir in starts:
                raise
            if unreadable_dirs is not None:
                unreadable_dirs.append(display_path(current_dir))
            continue

        dir_items: List[Tuple[str, bool]] = []
        try:
            with os.scandir(current_dir) as it:
                for entry in it:
                    check_pause_and_stop(stop_event, pause_event)
                    try:
                        is_d = entry.is_dir(follow_symlinks=False)
                    except FileNotFoundError:
                        continue
                    except OSError:
                        if unreadable_dirs is not None:
                            unreadable_dirs.append(display_path(os.path.join(current_dir, entry.name)))
                        continue
                    dir_items.append((entry.name, is_d))
        except OSError:
            if current_dir in starts:
                raise
            if unreadable_dirs is not None:
                unreadable_dirs.append(display_path(current_dir))
            continue

        for entry_name, is_dir in dir_items:
            check_pause_and_stop(stop_event, pause_event)

            name_lower = entry_name.lower()
            if name_lower.endswith(".ssdrefresh.tmp") or (is_dir and _REFRESH_BACKUP_DIR.fullmatch(name_lower)):
                continue

            entry_path = os.path.join(current_dir, entry_name)

            try:
                st = os.lstat(entry_path)
            except FileNotFoundError:
                continue
            except OSError:
                if unreadable_dirs is not None:
                    unreadable_dirs.append(display_path(entry_path))
                continue

            attrs = getattr(st, "st_file_attributes", 0)
            reparse_tag = getattr(st, "st_reparse_tag", 0)

            if is_dir:
                if name_lower in skip_dirs:
                    scan_skip(stats,'system')
                    continue
                if skip_onedrive and is_onedrive_dir(name_lower, display_path(entry_path), onedrive_env_roots):
                    scan_skip(stats,'onedrive')
                    continue
                if is_cloud_entry(attrs, reparse_tag):
                    stats["cloud_skipped"] += 1
                    continue
                if attrs & FILE_ATTRIBUTE_REPARSE_POINT:
                    scan_skip(stats,'links')
                    continue
                stack.append(entry_path)
                continue

            if name_lower in SKIP_FILE_NAMES:
                scan_skip(stats,'reserved',st.st_size)
                continue
            pending_read=verify_keys and (_path_key(entry_path),st.st_size,st.st_mtime_ns) in verify_keys
            if st.st_size == 0 or (st.st_size < min_size_bytes and not pending_read):
                scan_skip(stats,'small',st.st_size)
                continue
            if is_cloud_entry(attrs, reparse_tag):
                scan_skip(stats,"cloud",st.st_size)
                stats["cloud_skipped"] += 1
                continue
            if attrs & UNSUPPORTED_ATTR_MASK:
                scan_skip(stats,'unsupported',st.st_size)
                continue
            if attrs & FILE_ATTRIBUTE_REPARSE_POINT:
                scan_skip(stats,'unsupported',st.st_size)
                continue

            if st.st_nlink > 1:
                if not allow_hardlinks and (not verify_keys or
                        (_path_key(entry_path),st.st_size,st.st_mtime_ns) not in verify_keys):
                    scan_skip(stats,'hard',st.st_size)
                    continue
                if st.st_ino:
                    ino_key = (st.st_dev, st.st_ino)
                    if ino_key in seen_inodes:
                        stats["hardlink_dedup"] += 1
                        continue
                    seen_inodes.add(ino_key)

            stats["enumerated_bytes"]=stats.get("enumerated_bytes",0)+st.st_size
            yield (entry_path, st.st_size, st.st_mtime_ns, attrs, reparse_tag, st.st_nlink)


def scan_file_blocks(
    win_path: str,
    buf: AlignedBuffer,
    block_size: int,
    stop_event: threading.Event,
    pause_event: threading.Event,
    use_backup_semantics: bool = False,
    compute_sha: bool = False,
    file_size_hint: int = 0,
    progress_cb=None,
    lang: str = DEFAULT_LANG,
    scan_identity=None,
    pre_bins=None,
    wide_read=False,
) -> Tuple[float, float, int, int, Optional[str]]:
    from app.core.safety import _X, x_throttle
    from app.diagnostics.latency import lat_add
    flags = FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_NO_BUFFERING | FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_NO_RECALL
    if wide_read:flags |= FILE_FLAG_OPEN_REPARSE_POINT
    if use_backup_semantics:
        flags |= FILE_FLAG_BACKUP_SEMANTICS
    share = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
    h = kernel32.CreateFileW(win_path, GENERIC_READ, share, None, OPEN_EXISTING, flags, None)
    if not is_valid_handle(h):
        raise ctypes.WinError(ctypes.get_last_error())

    try:
        if scan_identity:check_move_handle(h,scan_identity)
        session=getattr(_X,'run',None)
        if session and session.capture and session.cs:
            try:session.ext=get_file_extents(h)
            except OSError:session.ext=[]
        bytes_read = wt.DWORD(0)
        total_bytes = 0
        total_time = 0.0
        offset = 0
        last_cb_t = 0.0
        hasher = hashlib.sha256() if compute_sha else None

        block_speeds: List[float] = []
        all_speeds: List[float] = []
        slowest_speed = float("inf")
        slowest_offset = 0

        while True:
            check_pause_and_stop(stop_event, pause_event)

            t0 = time.perf_counter()
            ok = kernel32.ReadFile(h, buf.ptr, block_size, ctypes.byref(bytes_read), None)
            dt = time.perf_counter() - t0

            if not ok:
                err_r = ctypes.get_last_error()
                if err_r == ERROR_HANDLE_EOF:
                    break
                raise ctypes.WinError(err_r)

            n = bytes_read.value
            if n == 0:
                break

            if wide_read and total_bytes+n>file_size_hint:raise SourceModifiedError('Grew during scan')
            if hasher is not None:
                hasher.update(buf.as_ctypes_view(n))

            dt = max(dt, 1e-9)
            speed_mb_s = (n / 1_000_000.0) / dt
            if (session and session.capture and not compute_sha and session.opt.get('repeat_blocks')
                    and not session.opt['selective'] and speed_mb_s<session.cfg['threshold']
                    and n==block_size):
                trial=[speed_mb_s]
                for _ in range(2):
                    check_pause_and_stop(stop_event,pause_event)
                    if getattr(session,'guard12',None):session.guard12(display_path(win_path))
                    if not kernel32.SetFilePointerEx(h,ctypes.c_int64(offset),None,FILE_BEGIN):
                        raise ctypes.WinError(ctypes.get_last_error())
                    t0=time.perf_counter()
                    if not kernel32.ReadFile(h,buf.ptr,n,ctypes.byref(bytes_read),None):
                        raise ctypes.WinError(ctypes.get_last_error())
                    latency=max(time.perf_counter()-t0,1e-9)
                    if bytes_read.value!=n:raise SourceModifiedError('Short reread')
                    trial.append(n/1e6/latency)
                    x_throttle(n)
                if len(session.trials)<4096:session.trials[offset]=[round(v,2) for v in trial]
                speed_mb_s=sorted(trial)[1]
                dt=n/1e6/speed_mb_s
                session.diag['retests']+=1
                session.diag['recovered']+=int(speed_mb_s>=session.cfg['threshold'])

            if pre_bins is not None:lat_add(pre_bins,dt*1000)
            if session and session.capture:session.blocks.append((offset,n,speed_mb_s))
            x_throttle(n)
            total_bytes += n
            total_time += dt
            if progress_cb is not None and file_size_hint > 0:
                now_cb = time.perf_counter()
                if total_bytes >= file_size_hint or (now_cb - last_cb_t) >= 0.1:
                    phase_lbl = "SHA-256" if compute_sha else _tr(lang, "Čtení", "Reading")
                    progress_cb(min(1.0, total_bytes / file_size_hint), phase_lbl)
                    last_cb_t = now_cb
            all_speeds.append(speed_mb_s)

            if n >= min(MIN_P5_BLOCK_BYTES, block_size):
                block_speeds.append(speed_mb_s)
                if speed_mb_s < slowest_speed:
                    slowest_speed = speed_mb_s
                    slowest_offset = offset

            offset += n
            if n < block_size:
                break

        if wide_read:check_move_handle(h,scan_identity)
        if total_bytes == 0:
            return (0.0, 0.0, 0, 0, hasher.hexdigest() if hasher else None)

        avg_mb_s = (total_bytes / 1_000_000.0) / max(total_time, 1e-9)
        p5_mb_s = compute_p5(block_speeds if block_speeds else all_speeds)
        return (avg_mb_s, p5_mb_s, slowest_offset, total_bytes, hasher.hexdigest() if hasher else None)
    finally:
        kernel32.CloseHandle(h)


def confirm_slow_zone(
    win_path: str,
    offset: int,
    buf: AlignedBuffer,
    block_size: int,
    use_backup_semantics: bool = False,
    *, scan_identity=None,
) -> float:
    from app.core.safety import x_throttle
    if scan_identity is None:
        time.sleep(0.05)
    flags = FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_NO_BUFFERING | FILE_FLAG_OPEN_NO_RECALL
    if use_backup_semantics:
        flags |= FILE_FLAG_BACKUP_SEMANTICS
    share = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
    h = kernel32.CreateFileW(win_path, GENERIC_READ, share, None, OPEN_EXISTING, flags, None)
    if not is_valid_handle(h):
        raise ctypes.WinError(ctypes.get_last_error())

    try:
        if scan_identity is not None:
            check_move_handle(h, scan_identity)
        if offset > 0:
            if not kernel32.SetFilePointerEx(h, ctypes.c_int64(offset), None, FILE_BEGIN):
                raise ctypes.WinError(ctypes.get_last_error())

        bytes_read = wt.DWORD(0)
        t0 = time.perf_counter()
        ok = kernel32.ReadFile(h, buf.ptr, block_size, ctypes.byref(bytes_read), None)
        dt = time.perf_counter() - t0
        if not ok:
            raise ctypes.WinError(ctypes.get_last_error())

        n = bytes_read.value
        if scan_identity is not None and n != block_size:
            raise SourceModifiedError("Short ISO block during retest")
        if n == 0:
            raise SourceModifiedError("File shrank below slowest block offset during retest.")
        x_throttle(n)
        return (n / 1_000_000.0) / max(dt, 1e-9)
    finally:
        kernel32.CloseHandle(h)
