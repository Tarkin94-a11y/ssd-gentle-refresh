import ctypes
import hashlib
from contextlib import contextmanager
from ctypes import wintypes as wt
from typing import Optional, Tuple
from app.core.paths import check_pause_and_stop, display_path
from app.core.safety import _X, x_throttle
from app.core.windows import (
    BY_HANDLE_FILE_INFORMATION, CLOUD_FILE_MASK, DELETE, FILETIME, FILE_ATTRIBUTE_NORMAL,
    FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT, FILE_FLAG_BACKUP_SEMANTICS,
    FILE_FLAG_OPEN_NO_RECALL, FILE_FLAG_OPEN_REPARSE_POINT, FILE_FLAG_SEQUENTIAL_SCAN,
    FILE_SHARE_DELETE, FILE_SHARE_READ, FILE_SHARE_WRITE, FILE_WRITE_ATTRIBUTES,
    GENERIC_READ, OPEN_EXISTING, PRESERVED_EXTRA_ATTR_MASK, RESTORABLE_ATTR_MASK,
    ReplaceConflictError, UNSUPPORTED_ATTR_MASK, _tr, is_valid_handle, kernel32,
)

def get_file_times(win_path: str) -> Tuple[FILETIME, FILETIME, FILETIME]:
    h = kernel32.CreateFileW(
        win_path,
        GENERIC_READ,
        FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
        None,
        OPEN_EXISTING,
        FILE_FLAG_OPEN_NO_RECALL | FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_BACKUP_SEMANTICS,
        None,
    )
    if not is_valid_handle(h):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        ct, at, mt = FILETIME(), FILETIME(), FILETIME()
        if not kernel32.GetFileTime(h, ctypes.byref(ct), ctypes.byref(at), ctypes.byref(mt)):
            raise ctypes.WinError(ctypes.get_last_error())
        return (ct, at, mt)
    finally:
        kernel32.CloseHandle(h)


def set_file_times(win_path: str, times: Tuple[FILETIME, FILETIME, FILETIME]) -> None:
    ct, at, mt = times
    h = kernel32.CreateFileW(
        win_path,
        FILE_WRITE_ATTRIBUTES,
        FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
        None,
        OPEN_EXISTING,
        FILE_FLAG_OPEN_NO_RECALL | FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_BACKUP_SEMANTICS,
        None,
    )
    if not is_valid_handle(h):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if not kernel32.SetFileTime(h, ctypes.byref(ct), ctypes.byref(at), ctypes.byref(mt)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        kernel32.CloseHandle(h)


class FILE_BASIC_INFO(ctypes.Structure):
    _fields_ = [(name, ctypes.c_longlong) for name in
                ("CreationTime", "LastAccessTime", "LastWriteTime", "ChangeTime")] + [
                    ("FileAttributes", wt.DWORD)]


def _restore_verified_metadata(handle, times, attrs, backup_path, lang):
    """Update the verified object before releasing either lock or deleting the backup."""
    def ticks(ft):
        return (ft.dwHighDateTime << 32) | ft.dwLowDateTime

    mask = RESTORABLE_ATTR_MASK | PRESERVED_EXTRA_ATTR_MASK
    ct, at, mt = map(ticks, times)
    basic = FILE_BASIC_INFO(ct, at, mt, 0, (attrs & mask) or FILE_ATTRIBUTE_NORMAL)
    try:
        # FileBasicInfo = 0. ChangeTime = 0 leaves NTFS change tracking to Windows.
        if not kernel32.SetFileInformationByHandle(
                handle, 0, ctypes.byref(basic), ctypes.sizeof(basic)):
            raise ctypes.WinError(ctypes.get_last_error())
        actual = BY_HANDLE_FILE_INFORMATION()
        if not kernel32.GetFileInformationByHandle(handle, ctypes.byref(actual)):
            raise ctypes.WinError(ctypes.get_last_error())
        if ((actual.dwFileAttributes ^ attrs) & mask
                or ticks(actual.ftCreationTime) != ct or ticks(actual.ftLastWriteTime) != mt):
            raise OSError(_tr(lang, "Nesouhlasí atributy nebo časy.", "Attributes or timestamps differ."))
    except OSError as err:
        raise ReplaceConflictError(_tr(
            lang, f"Obsah ověřen, chyba metadat ({err}). Zkontroluj dostupné kopie a cestu zálohy {display_path(backup_path)}.",
            f"Content verified, metadata error ({err}). Inspect available copies and backup path {display_path(backup_path)}.",
        )) from err


@contextmanager
def _verified_refresh_handle(path: str, expected_size: int, digest: str, block_size: int,
                             backup_path: str, lang: str, *, backup_mtime_ns: Optional[int] = None,
                             restore_metadata: bool = False, rename_source: bool = False):
    """Keep the exact verified stream locked through the caller's commit decision."""
    backup = backup_mtime_ns is not None
    h = kernel32.CreateFileW(
        path, GENERIC_READ | (DELETE if backup or rename_source else 0) | (FILE_WRITE_ATTRIBUTES if restore_metadata else 0), FILE_SHARE_READ, None,
        OPEN_EXISTING, FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_OPEN_NO_RECALL | FILE_FLAG_BACKUP_SEMANTICS, None,
    )
    try:
        try:
            if not is_valid_handle(h):
                raise ctypes.WinError(ctypes.get_last_error())
            info = BY_HANDLE_FILE_INFORMATION()
            if not kernel32.GetFileInformationByHandle(h, ctypes.byref(info)):
                raise ctypes.WinError(ctypes.get_last_error())
            size = (info.nFileSizeHigh << 32) | info.nFileSizeLow
            if (info.dwFileAttributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK|UNSUPPORTED_ATTR_MASK)
                    or info.nNumberOfLinks != 1 or size != expected_size):
                raise OSError(_tr(lang, "Nesouhlasí typ, odkazy nebo velikost.", "Type, links or size mismatch."))
            if backup:
                ft = info.ftLastWriteTime
                ticks = (ft.dwHighDateTime << 32) | ft.dwLowDateTime
                if (ticks - 116444736000000000) * 100 != backup_mtime_ns:
                    raise OSError(_tr(lang, "Čas změny zálohy nesouhlasí.", "Backup modification time mismatch."))
            buf = ctypes.create_string_buffer(min(max(65536, block_size), 4 * 1024 * 1024))
            count = wt.DWORD()
            sha = hashlib.sha256()
            remaining = expected_size
            while remaining:
                run=getattr(_X,'run',None)
                if run and hasattr(run,'api'):
                    check_pause_and_stop(run.api._stop_event,run.api._pause_event)
                    if getattr(run,'verify_guard',None):run.verify_guard(display_path(path))
                requested = min(remaining, len(buf))
                if not kernel32.ReadFile(h, buf, requested, ctypes.byref(count), None):
                    raise ctypes.WinError(ctypes.get_last_error())
                if not 0 < count.value <= requested:
                    raise OSError(_tr(lang, "Neúplné čtení.", "Incomplete read."))
                sha.update(memoryview(buf)[:count.value])
                remaining -= count.value
                x_throttle(count.value)
            if sha.hexdigest() != digest:
                raise OSError(_tr(lang, "SHA-256 nesouhlasí.", "SHA-256 mismatch."))
        except (OSError, MemoryError) as err:
            raise ReplaceConflictError(_tr(
                lang,
                f"Nelze ověřit {display_path(path)} ({err}). Zkontroluj dostupné kopie a cestu zálohy {display_path(backup_path)}.",
                f"Cannot verify {display_path(path)} ({err}). Inspect available copies and backup path {display_path(backup_path)}.",
            )) from err
        yield h
    finally:
        if is_valid_handle(h):
            kernel32.CloseHandle(h)

def recover_verified_copy(source,destination,size,digest,block,backup,lang):
    # FileRenameInfo with ReplaceIfExists=FALSE. Hold the verified object across rename.
    class RenameInfo(ctypes.Structure):
        _fields_=[('Flags',wt.DWORD),('RootDirectory',wt.HANDLE),
                  ('FileNameLength',wt.DWORD),('FileName',wt.WCHAR)]
    name=destination.encode('utf-16-le',errors='surrogatepass')
    raw=ctypes.create_string_buffer(ctypes.sizeof(RenameInfo)+len(name))
    record=RenameInfo.from_buffer(raw)
    record.FileNameLength=len(name)
    ctypes.memmove(ctypes.addressof(raw)+RenameInfo.FileName.offset,name,len(name))
    with _verified_refresh_handle(source,size,digest,block,backup,lang,rename_source=True) as handle:
        if not kernel32.SetFileInformationByHandle(handle,3,raw,len(raw)):
            err=ctypes.get_last_error()
            if err in (80,183):raise FileExistsError(destination)
            raise ctypes.WinError(err)
