import ctypes
import hashlib
import os
import shutil
import threading
import time
import uuid
from ctypes import wintypes as wt
from typing import NamedTuple, List, Optional, Tuple
from app.core.integrity import (
    _restore_verified_metadata, _verified_refresh_handle, get_file_times,
    recover_verified_copy, set_file_times,
)
from app.core.launcher import watch_games12
from app.core.locking import x_guard, x_locked, x_stage_paths
from app.core.paths import check_pause_and_stop, display_path
from app.core.policy import check_write_location
from app.core.safety import queue_volume, _X, x_fingerprint, x_phase, x_throttle
from app.core.windows import (
    MoveSafetyStop, resolve_volume_info, AlignedBuffer, CLOUD_FILE_MASK, CREATE_NEW, DEFAULT_LANG, ERROR_ACCESS_DENIED,
    ERROR_ALREADY_EXISTS, ERROR_DISK_FULL, ERROR_FILE_EXISTS, ERROR_HANDLE_DISK_FULL,
    ERROR_LOCK_VIOLATION, ERROR_SHARING_VIOLATION, ERROR_UNABLE_TO_MOVE_REPLACEMENT,
    ERROR_UNABLE_TO_MOVE_REPLACEMENT_2, ERROR_UNABLE_TO_REMOVE_REPLACED,
    FILE_ATTRIBUTE_NORMAL, FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_READONLY,
    FILE_ATTRIBUTE_REPARSE_POINT, FILE_BEGIN, FILE_DISPOSITION_INFO,
    FILE_FLAG_BACKUP_SEMANTICS, FILE_FLAG_NO_BUFFERING, FILE_FLAG_OPEN_NO_RECALL,
    FILE_FLAG_OPEN_REPARSE_POINT, FILE_FLAG_SEQUENTIAL_SCAN, FILE_SHARE_READ,
    FREE_SPACE_RESERVE, FileDispositionInfo, GENERIC_READ, GENERIC_WRITE,
    INVALID_FILE_ATTRIBUTES, INVALID_HANDLE_VALUE, InsufficientSpaceError, OPEN_EXISTING,
    ReplaceConflictError, SourceModifiedError, UNSUPPORTED_ATTR_MASK, _tr,
    _win32_path_state, is_valid_handle, kernel32, restore_file_attrs_preserving_extra,
)
from app.diagnostics.latency import lat_add
from app.core.ntfs import check_move_handle

def refresh_single_file_replace(
    win_orig: str,
    file_size: int,
    orig_attrs: int,
    buf: AlignedBuffer,
    block_size: int,
    stop_event: threading.Event,
    pause_event: threading.Event,
    use_backup_semantics: bool = False,
    progress_cb=None,
    lang: str = DEFAULT_LANG,
    fs_type: str = "NTFS",
    written_out: Optional[List[int]] = None,
    chunk_cb=None,
    expected_mtime_ns: Optional[int] = None,
    expected_identity=None,
    write_policy=None,
) -> Tuple[float, str, Optional[str]]:
    run=getattr(_X,'run',None)
    parent_dir = os.path.dirname(win_orig)
    base_name = os.path.basename(win_orig)

    free_bytes = shutil.disk_usage(parent_dir).free
    if free_bytes < file_size + FREE_SPACE_RESERVE:
        raise InsufficientSpaceError(
            _tr(
                lang,
                f"Nedostatek volného místa pro .tmp (volno {free_bytes / (1024**3):.2f} GiB, "
                f"potřeba {(file_size + FREE_SPACE_RESERVE) / (1024**3):.2f} GiB)",
                f"Insufficient free space for .tmp (free {free_bytes / (1024**3):.2f} GiB, "
                f"needed {(file_size + FREE_SPACE_RESERVE) / (1024**3):.2f} GiB)",
            )
        )

    def _make_unique_tmp_path(ext: str = ".ssdrefresh.tmp") -> str:
        suffix = f".{os.getpid()}.{uuid.uuid4().hex[:8]}{ext}"
        max_base_u16 = max(16, 250 - len(suffix))
        if len(base_name.encode("utf-16-le")) // 2 + 1 > max_base_u16:
            short_hash = hashlib.sha1(base_name.encode("utf-8", errors="surrogatepass")).hexdigest()[:16]
            tname = f".{short_hash}{suffix}"
        else:
            tname = f".{base_name}{suffix}"
        return os.path.join(parent_dir, tname)

    win_tmp = _make_unique_tmp_path(".ssdrefresh.tmp")
    tmp_created_by_us = False
    keep_tmp_on_error = False
    bak_dir: Optional[str] = None
    win_bak: Optional[str] = None
    orig_st = os.lstat(win_orig)
    if not expected_identity:expected_identity=x_fingerprint(orig_st)
    x_guard(win_orig,expected_identity)
    if x_fingerprint(orig_st)!=expected_identity:
        raise SourceModifiedError('File ID')
    if expected_mtime_ns is not None and orig_st.st_mtime_ns != expected_mtime_ns:
        raise SourceModifiedError(_tr(lang, "Změnil se čas zdroje.", "Source timestamp changed."))
    if orig_st.st_size != file_size:
        raise SourceModifiedError(
            _tr(
                lang,
                f"Soubor se změnil ještě před čtením ({orig_st.st_size} != {file_size} B) — přeskakuji.",
                f"File changed before reading ({orig_st.st_size} != {file_size} B) — skipping.",
            )
        )
    orig_times = get_file_times(win_orig)
    if expected_mtime_ns is not None:
        saved_write = orig_times[2]
        saved_ticks = (saved_write.dwHighDateTime << 32) | saved_write.dwLowDateTime
        if (saved_ticks - 116444736000000000) * 100 != expected_mtime_ns:
            raise SourceModifiedError(_tr(lang, "Změnil se čas zdroje.", "Source timestamp changed."))
    readonly_cleared = False
    recovery_warning: Optional[str] = None

    try:
        src_hasher = hashlib.sha256()
        src_flags = FILE_FLAG_NO_BUFFERING | FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_NO_RECALL | FILE_FLAG_OPEN_REPARSE_POINT
        if use_backup_semantics:
            src_flags |= FILE_FLAG_BACKUP_SEMANTICS
        h_src = kernel32.CreateFileW(
            win_orig,
            GENERIC_READ,
            FILE_SHARE_READ,
            None,
            OPEN_EXISTING,
            src_flags,
            None,
        )
        if not is_valid_handle(h_src):
            raise ctypes.WinError(ctypes.get_last_error())

        h_tmp = INVALID_HANDLE_VALUE
        try:
            links = check_move_handle(h_src,expected_identity)
            if links != 1:
                raise SourceModifiedError("NTFS links changed before copy")
            check_write_location(h_src,write_policy,True,links)
            if expected_identity:
                x_guard(win_orig,expected_identity)
            live_attrs = kernel32.GetFileAttributesW(win_orig)
            if live_attrs != INVALID_FILE_ATTRIBUTES:
                if (live_attrs & FILE_ATTRIBUTE_REPARSE_POINT) or (live_attrs & UNSUPPORTED_ATTR_MASK) or (live_attrs & (FILE_ATTRIBUTE_OFFLINE | CLOUD_FILE_MASK)):
                    raise SourceModifiedError(_tr(lang, "Atributy souboru se změnily na nepodporovaný/cloud/reparse typ.", "File attributes changed to unsupported/cloud/reparse type."))
                orig_attrs = live_attrs
            # Never touch/unlink/chmod any pre-existing .tmp file; always allocate a brand-new unique file via CREATE_NEW.
            last_create_err = 0
            for _c_try in range(4):
                h_tmp = kernel32.CreateFileW(
                    win_tmp,
                    GENERIC_WRITE,
                    0,
                    None,
                    CREATE_NEW,
                    FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_REPARSE_POINT,
                    None,
                )
                if is_valid_handle(h_tmp):
                    tmp_created_by_us = True
                    x_phase('COPYING',tmp=win_tmp)
                    break
                last_create_err = ctypes.get_last_error()
                if last_create_err in (ERROR_FILE_EXISTS, ERROR_ALREADY_EXISTS):
                    win_tmp = _make_unique_tmp_path()
                    continue
                break
            if not is_valid_handle(h_tmp):
                raise ctypes.WinError(last_create_err)

            # Skip SetEndOfFile pre-alloc on exFAT/FAT32 (avoids synchronous zero-fill doubling SSD wear!)
            if (fs_type or "").upper() == "NTFS":
                if not kernel32.SetFilePointerEx(h_tmp, ctypes.c_int64(file_size), None, FILE_BEGIN):
                    raise ctypes.WinError(ctypes.get_last_error())
                if not kernel32.SetEndOfFile(h_tmp):
                    err_e = ctypes.get_last_error()
                    if err_e in (ERROR_DISK_FULL, ERROR_HANDLE_DISK_FULL):
                        raise InsufficientSpaceError(_tr(lang, "Nedostatek místa na disku při alokaci .tmp.", "Insufficient disk space while allocating .tmp."))
                    raise ctypes.WinError(err_e)
                if not kernel32.SetFilePointerEx(h_tmp, ctypes.c_int64(0), None, FILE_BEGIN):
                    raise ctypes.WinError(ctypes.get_last_error())

            bytes_read = wt.DWORD(0)
            bytes_written = wt.DWORD(0)
            copied_total = 0
            last_cb_t = 0.0

            while True:
                check_pause_and_stop(stop_event, pause_event)

                read_start=time.perf_counter()
                if not kernel32.ReadFile(h_src, buf.ptr, block_size, ctypes.byref(bytes_read), None):
                    raise ctypes.WinError(ctypes.get_last_error())
                n = bytes_read.value
                if n == 0:
                    break


                source_run=getattr(_X,'run',None)
                if source_run:lat_add(source_run.pre_bins,1000*(time.perf_counter()-read_start))
                src_hasher.update(buf.as_ctypes_view(n))

                if not kernel32.WriteFile(h_tmp, buf.ptr, n, ctypes.byref(bytes_written), None):
                    err_w = ctypes.get_last_error()
                    if err_w in (ERROR_DISK_FULL, ERROR_HANDLE_DISK_FULL):
                        raise InsufficientSpaceError(_tr(lang, "Nedostatek místa na disku při zápisu .tmp.", "Insufficient disk space while writing .tmp."))
                    raise ctypes.WinError(err_w)
                # Account bytes confirmed by WriteFile even when the block is short.
                committed = bytes_written.value
                copied_total += committed
                if written_out is not None:
                    written_out[0] = copied_total
                if chunk_cb is not None and committed:
                    chunk_cb(committed)
                x_throttle(committed*2)
                if committed != n:
                    raise IOError(_tr(lang, f"Neúplný zápis ({committed}/{n} B)", f"Incomplete write ({committed}/{n} B)"))
                if progress_cb is not None and file_size > 0:
                    now_cb = time.perf_counter()
                    if copied_total >= file_size or (now_cb - last_cb_t) >= 0.1:
                        progress_cb(0.5 * min(1.0, copied_total / file_size), _tr(lang, "Kopie .tmp", "Copy .tmp"))
                        last_cb_t = now_cb
                if n < block_size:
                    break

            if copied_total != file_size:
                raise SourceModifiedError(_tr(lang, f"Velikost souboru se změnila ({copied_total} != {file_size})", f"File size changed ({copied_total} != {file_size})"))

            if not kernel32.FlushFileBuffers(h_tmp):
                raise ctypes.WinError(ctypes.get_last_error())
        finally:
            if is_valid_handle(h_tmp):
                kernel32.CloseHandle(h_tmp)
            kernel32.CloseHandle(h_src)

        src_digest = src_hasher.hexdigest()

        dst_hasher = hashlib.sha256()
        h_verify = kernel32.CreateFileW(
            win_tmp,
            GENERIC_READ,
            FILE_SHARE_READ,
            None,
            OPEN_EXISTING,
            FILE_FLAG_NO_BUFFERING | FILE_FLAG_SEQUENTIAL_SCAN,
            None,
        )
        if not is_valid_handle(h_verify):
            raise ctypes.WinError(ctypes.get_last_error())

        try:
            bytes_read = wt.DWORD(0)
            verify_bytes = 0
            verify_time = 0.0
            last_cb_t = 0.0

            while True:
                check_pause_and_stop(stop_event, pause_event)

                t0 = time.perf_counter()
                ok = kernel32.ReadFile(h_verify, buf.ptr, block_size, ctypes.byref(bytes_read), None)
                dt = time.perf_counter() - t0
                if not ok:
                    raise ctypes.WinError(ctypes.get_last_error())
                n = bytes_read.value
                if n == 0:
                    break

                if run:run.after_blocks.append((verify_bytes,n,n/1e6/max(dt,1e-9)))
                verify_bytes += n
                x_throttle(n)
                verify_time += max(dt, 1e-9)
                dst_hasher.update(buf.as_ctypes_view(n))
                if progress_cb is not None and file_size > 0:
                    now_cb = time.perf_counter()
                    if verify_bytes >= file_size or (now_cb - last_cb_t) >= 0.1:
                        progress_cb(0.5 + 0.5 * min(1.0, verify_bytes / file_size), "SHA-256 read-back")
                        last_cb_t = now_cb

                if n < block_size:
                    break
        finally:
            kernel32.CloseHandle(h_verify)

        dst_digest = dst_hasher.hexdigest()
        if verify_bytes != file_size or dst_digest != src_digest:
            raise RuntimeError(_tr(lang, "SHA-256 read-back NESOUHLASÍ! Originál zůstal nedotčen.", "SHA-256 read-back MISMATCH! Original left untouched."))

        after_avg_mb_s = (verify_bytes / 1_000_000.0) / max(verify_time, 1e-9)

        x_phase('VERIFIED',tmp=win_tmp,sha=src_digest)
        set_file_times(win_tmp, orig_times)

        cur_st = os.lstat(win_orig)
        x_guard(win_orig,expected_identity)
        if (
            cur_st.st_size != orig_st.st_size
            or cur_st.st_mtime_ns != orig_st.st_mtime_ns
            or (orig_st.st_ino and cur_st.st_ino != orig_st.st_ino)
        ):
            raise SourceModifiedError(
                _tr(
                    lang,
                    "Soubor se změnil jiným procesem během ověřování — přeskakuji (originál zůstal nedotčen).",
                    "File modified by another process during verification — skipping (original left untouched).",
                )
            )

        if orig_attrs & FILE_ATTRIBUTE_READONLY:
            cur_before = kernel32.GetFileAttributesW(win_orig)
            base_attrs = cur_before if cur_before != INVALID_FILE_ATTRIBUTES else orig_attrs
            clean_attrs = base_attrs & ~FILE_ATTRIBUTE_READONLY
            if clean_attrs == 0:
                clean_attrs = FILE_ATTRIBUTE_NORMAL
            if not kernel32.SetFileAttributesW(win_orig, clean_attrs):
                raise ctypes.WinError(ctypes.get_last_error())
            readonly_cleared = True

        # Create an exclusive per-operation backup directory on the same volume so
        # ReplaceFileW can never collide with or overwrite a backup from an earlier run.
        last_dir_err: Optional[OSError] = None
        for _d_try in range(8):
            cand_dir = os.path.join(parent_dir, f".ssdrefresh.bak.{os.getpid()}.{uuid.uuid4().hex[:8]}")
            try:
                os.mkdir(cand_dir)
                bak_dir = cand_dir
                win_bak = os.path.join(bak_dir, "backup.ssdrefresh.bak")
                last_dir_err = None
                break
            except FileExistsError as e_de:
                last_dir_err = e_de
                continue
        if bak_dir is None or win_bak is None:
            raise last_dir_err if last_dir_err is not None else RuntimeError(
                _tr(lang, "Nelze vytvořit exkluzivní adresář pro zálohu ReplaceFileW.", "Cannot create exclusive ReplaceFileW backup directory.")
            )

        x_stage_paths(win_orig,win_tmp,win_bak)
        last_err = None
        for attempt in range(5):
            check_pause_and_stop(stop_event, pause_event)
            if expected_identity:x_guard(win_orig,expected_identity)
            cur_st_try = os.lstat(win_orig)
            if (
                cur_st_try.st_size != orig_st.st_size
                or cur_st_try.st_mtime_ns != orig_st.st_mtime_ns
                or (orig_st.st_ino and cur_st_try.st_ino != orig_st.st_ino)
                or getattr(cur_st_try, "st_nlink", 0) != 1
            ):
                raise SourceModifiedError(
                    _tr(
                        lang,
                        "Soubor se změnil jiným procesem před výměnou — přeskakuji (originál/novější úprava zachována).",
                        "File modified by another process before replacement — skipping (original/newer edit preserved).",
                    )
                )
            if run and getattr(run,'opt',{}).get('game_root'):watch_games12(run,True)
            with x_locked(win_orig,expected_identity) as current:
                links = check_move_handle(current,expected_identity)
                if links != 1:
                    raise SourceModifiedError("NTFS links changed before replacement")
                check_write_location(current,write_policy,True,links)
            ok = kernel32.ReplaceFileW(
                win_orig, win_tmp, win_bak, 0, None, None
            )
            if ok:
                last_err = None
                readonly_cleared = False  # Never retarget cleanup to a new file at the old name.
                tmp_created_by_us = False  # ReplaceFileW consumed the temporary name.
                x_phase('REPLACED',bak=win_bak)
                # The input may have changed after the initial read-back or during a retry.
                # No fallback to Move is safe after the swap has committed.
                bak_state = _win32_path_state(win_bak)
                if bak_state != "exists":
                    raise ReplaceConflictError(
                        _tr(
                            lang,
                            f"NEOVĚŘENÁ ZÁLOHA ({bak_state}): ReplaceFileW proběhl, ale stav zálohy nelze ověřit. "
                            f"Ponechány všechny dostupné kopie, zkontroluj: {display_path(win_bak)}",
                            f"UNVERIFIED BACKUP ({bak_state}): ReplaceFileW succeeded, but backup state could not be verified. "
                            f"All available copies kept, inspect: {display_path(win_bak)}",
                        )
                    )
                with _verified_refresh_handle(win_orig, file_size, src_digest, block_size, win_bak, lang, restore_metadata=True) as result:
                    with _verified_refresh_handle(win_bak, file_size, src_digest, block_size, win_bak, lang,
                                                  backup_mtime_ns=orig_st.st_mtime_ns) as h_bak:
                        _restore_verified_metadata(result, orig_times, orig_attrs, win_bak, lang)
                        disp = FILE_DISPOSITION_INFO(DeleteFile=1)
                        if not kernel32.SetFileInformationByHandle(
                            h_bak, FileDispositionInfo, ctypes.byref(disp), ctypes.sizeof(disp)
                        ):
                            err_del = ctypes.get_last_error()
                            recovery_warning = _tr(
                                lang,
                                f"Ověřenou zálohu nelze smazat (WinError {err_del}). Ponechána v {display_path(win_bak)}",
                                f"Verified backup could not be deleted (WinError {err_del}). Kept at {display_path(win_bak)}",
                            )
                try:
                    os.rmdir(bak_dir)
                except OSError:
                    pass
                bak_dir = None
                break
            last_err = ctypes.get_last_error()

            if last_err in (ERROR_UNABLE_TO_MOVE_REPLACEMENT, ERROR_UNABLE_TO_MOVE_REPLACEMENT_2):
                keep_tmp_on_error = True
                if _win32_path_state(win_orig) == "missing" and _win32_path_state(win_tmp) == "exists":
                    recovered = False
                    rec_err: Optional[OSError] = None
                    for rec_try in range(3):
                        try:
                            recover_verified_copy(win_tmp,win_orig,file_size,src_digest,block_size,win_bak,lang)
                            readonly_cleared = False
                            tmp_created_by_us = False
                            x_phase('REPLACED',bak=win_bak)
                            recovered = True
                            break
                        except FileExistsError as collision:
                            raise ReplaceConflictError(
                                _tr(
                                    lang,
                                    f"KOLIZE OBNOVY: pod původním názvem se mezitím objevil jiný soubor. "
                                    f"OBĚ kopie byly ponechány nedotčené — cíl: {display_path(win_orig)} | "
                                    f"ověřená kopie: {display_path(win_tmp)}",
                                    f"RECOVERY COLLISION: another file appeared at the original path. "
                                    f"BOTH copies were left untouched — target: {display_path(win_orig)} | "
                                    f"verified copy: {display_path(win_tmp)}",
                                )
                            ) from collision
                        except ReplaceConflictError as conflict:
                            if getattr(conflict.__cause__,'winerror',None) not in (5,32,33):raise
                            rec_err=conflict
                            time.sleep(.25*(rec_try+1))
                        except OSError as e_rec:
                            rec_err = e_rec
                            time.sleep(0.25 * (rec_try + 1))
                    if recovered:
                        with _verified_refresh_handle(win_orig, file_size, src_digest, block_size, win_bak, lang, restore_metadata=True) as result:
                            _restore_verified_metadata(result, orig_times, orig_attrs, win_bak, lang)
                        if last_err == ERROR_UNABLE_TO_MOVE_REPLACEMENT:
                            recovery_warning = _tr(
                                lang,
                                "ReplaceFileW vrátil 1176 — data zachráněna přes FileRenameInfo "
                                "(zkontroluj ACL / ADS / Object ID)",
                                "ReplaceFileW returned 1176 — data recovered via FileRenameInfo "
                                "(check ACL / ADS / Object ID)",
                            )
                        else:
                            recovery_warning = _tr(
                                lang,
                                "ReplaceFileW vrátil 1177 — data zachráněna přes FileRenameInfo "
                                "(zkontroluj ACL / ADS / Object ID a případný ~RF*.tmp)",
                                "ReplaceFileW returned 1177 — data recovered via FileRenameInfo "
                                "(check ACL / ADS / Object ID and stray ~RF*.tmp)",
                            )
                        backup_state=_win32_path_state(win_bak)
                        if backup_state not in ('missing','exists'):
                            recovery_warning+=_tr(lang," · Neověřená záloha "," · Unverified backup ")+display_path(win_bak)
                        if backup_state=="exists":
                            try:
                                with _verified_refresh_handle(win_bak,file_size,src_digest,block_size,win_bak,lang,
                                                              backup_mtime_ns=orig_st.st_mtime_ns) as h_bak:
                                    disp=FILE_DISPOSITION_INFO(DeleteFile=1)
                                    if not kernel32.SetFileInformationByHandle(h_bak,FileDispositionInfo,ctypes.byref(disp),ctypes.sizeof(disp)):
                                        raise ctypes.WinError(ctypes.get_last_error())
                            except (OSError,ReplaceConflictError):
                                recovery_warning+=_tr(lang," · Ponechaná záloha "," · Backup retained ")+display_path(win_bak)
                        last_err = None
                        break
                    raise ReplaceConflictError(
                        _tr(
                            lang,
                            f"KRITICKÉ VAROVÁNÍ: ReplaceFileW selhalo (WinError {last_err}) a originál už neexistuje. "
                            f"Obnova přes FileRenameInfo selhala ({rec_err}). "
                            f"Ověřená kopie dat byla PONECHÁNA na disku (nesmazána): {display_path(win_tmp)}",
                            f"CRITICAL WARNING: ReplaceFileW failed (WinError {last_err}) and the original no longer exists. "
                            f"Recovery via FileRenameInfo failed ({rec_err}). "
                            f"Verified copy was KEPT on disk (not deleted): {display_path(win_tmp)}",
                        )
                    )
                raise ReplaceConflictError(_tr(
                    lang,
                    f"Obnova pozastavena (WinError {last_err}). Zkontroluj cíl {display_path(win_orig)}, kopii {display_path(win_tmp)} a zálohu {display_path(win_bak)}.",
                    f"Recovery stopped (WinError {last_err}). Inspect target {display_path(win_orig)}, copy {display_path(win_tmp)} and backup {display_path(win_bak)}.",
                ))

            if (
                last_err in (
                    ERROR_ACCESS_DENIED,
                    ERROR_SHARING_VIOLATION,
                    ERROR_LOCK_VIOLATION,
                    ERROR_UNABLE_TO_REMOVE_REPLACED,
                )
                and _win32_path_state(win_orig) == "exists"
                and _win32_path_state(win_tmp) == "exists"
            ):
                time.sleep(0.3 * (attempt + 1))
                continue
            break

        if last_err is not None:
            if _win32_path_state(win_orig) == "missing" and _win32_path_state(win_tmp) == "exists":
                keep_tmp_on_error = True
                raise RuntimeError(
                    _tr(
                        lang,
                        f"KRITICKÉ VAROVÁNÍ: ReplaceFileW selhalo (WinError {last_err}) a originál už neexistuje. "
                        f"Ověřená kopie dat byla PONECHÁNA na disku (nesmazána): {display_path(win_tmp)}",
                        f"CRITICAL WARNING: ReplaceFileW failed (WinError {last_err}) and the original no longer exists. "
                        f"Verified copy was KEPT on disk (not deleted): {display_path(win_tmp)}",
                    )
                )
            raise ctypes.WinError(last_err)

        readonly_cleared = False

        if bak_dir is not None:
            try:
                os.rmdir(bak_dir)
            except OSError:
                pass
            bak_dir = None

        return (after_avg_mb_s, dst_digest, recovery_warning)

    except BaseException:
        if bak_dir is not None:
            try:
                os.rmdir(bak_dir)
            except OSError:
                pass
        if readonly_cleared and _win32_path_state(win_orig) == "exists":
            try:
                restore_file_attrs_preserving_extra(win_orig, orig_attrs)
            except OSError:
                pass
        try:
            if (
                tmp_created_by_us
                and not keep_tmp_on_error
                and _win32_path_state(win_tmp) == "exists"
                and _win32_path_state(win_orig) == "exists"
            ):
                os.remove(win_tmp)
        except OSError:
            pass
        raise


class ReplaceOutcome(NamedTuple):
    after_mb: float
    sha_hex: str
    warning: Optional[str]


class V1Replace:
    label = 'V1'
    supports_move = False
    hybrid = False

    @staticmethod
    def prefers_move(links, path, policy=None):
        return False

    @staticmethod
    def apply(run, progress):
        V1Replace.prepare_copy(run)
        return V1Replace.copy(run, progress)

    @staticmethod
    def prepare_copy(run):
        file = run.current_file
        run.set_status(_tr(run.lang, "Přepisuji + SHA-256 (V1)", "Rewriting + SHA-256 (V1)"),
                       file.clean_path, run.stats)
        expected = run.cfg.get('queue_volume')
        if expected and queue_volume(resolve_volume_info(file.clean_path)) != expected:
            raise MoveSafetyStop('Volume ID')

    @staticmethod
    def copy(run, progress):
        file = run.current_file
        written = [0]
        chunks = [0]
        complete = False
        try:
            result = refresh_single_file_replace(
                file.win_path, file.file_size, file.attrs, run.buf, run.block_size,
                run.api._stop_event, run.api._pause_event,
                use_backup_semantics=run.use_backup_semantics, progress_cb=progress,
                lang=run.lang, fs_type=run.cfg.get('fs_type', ''),
                expected_mtime_ns=file.mtime_ns, expected_identity=file.identity,
                written_out=written, write_policy=run.cfg.get('write_policy'),
                chunk_cb=run.make_write_chunk_cb(file.clean_path, chunks),
            )
            complete = True
            return ReplaceOutcome(*result)
        finally:
            # Charge partial copies before V2 considers a fallback.
            charged = file.file_size if complete else written[0]
            if charged > 0:
                run.stats['refreshed_bytes'] += charged
                run.bytes_since_cooldown += max(0, charged - chunks[0])
