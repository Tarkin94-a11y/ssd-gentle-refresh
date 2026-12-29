import ctypes
import re
import struct
import threading
import time
from ctypes import wintypes as wt
from typing import List, Optional, Tuple
from app.core.paths import check_pause_and_stop
from app.core.windows import (
    BITMAP_WINDOW_BYTES, BY_HANDLE_FILE_INFORMATION, DEFAULT_LANG, ERROR_ACCESS_DENIED,
    ERROR_ALREADY_EXISTS, ERROR_DISK_FULL, ERROR_HANDLE_DISK_FULL, ERROR_HANDLE_EOF,
    ERROR_INVALID_FUNCTION, ERROR_INVALID_PARAMETER, ERROR_LOCK_VIOLATION, ERROR_MORE_DATA,
    ERROR_NOT_SUPPORTED, ERROR_SHARING_VIOLATION, FILE_ATTRIBUTE_REPARSE_POINT,
    FILE_FLAG_BACKUP_SEMANTICS, FILE_FLAG_OPEN_NO_RECALL, FILE_READ_ATTRIBUTES,
    FILE_SHARE_DELETE, FILE_SHARE_READ, FILE_SHARE_WRITE, FSCTL_GET_RETRIEVAL_POINTERS,
    FSCTL_GET_VOLUME_BITMAP, FSCTL_MOVE_FILE, GENERIC_READ, INVALID_HANDLE_VALUE,
    ImmovableFileError, MOVE_FILE_DATA, MoveSafetyStop, OPEN_EXISTING, SYNCHRONIZE,
    SourceModifiedError, _tr, is_valid_handle, kernel32, normalize_lang,
)

def move_write_bytes(size, volume):
    """Round the logical move budget up to a complete NTFS cluster."""
    cluster = max(1, int(getattr(volume, 'cluster_size', 4096) or 4096))
    return ((size + cluster - 1) // cluster) * cluster


class VolumeMoveContext:
    def __init__(self, drive: str, chunk_bytes: int, lang: str = DEFAULT_LANG):
        self.drive = drive.rstrip("\\")
        self.lang = normalize_lang(lang)
        self.root = self.drive + "\\"

        spc = wt.DWORD(0)
        bps = wt.DWORD(0)
        free_c = wt.DWORD(0)
        tot_c = wt.DWORD(0)
        if not kernel32.GetDiskFreeSpaceW(
            self.root, ctypes.byref(spc), ctypes.byref(bps), ctypes.byref(free_c), ctypes.byref(tot_c)
        ):
            raise ctypes.WinError(ctypes.get_last_error())

        self.cluster_size = spc.value * bps.value
        if self.cluster_size <= 0:
            raise RuntimeError(_tr(self.lang, "Nepodařilo se určit velikost NTFS clusteru.", "Failed to determine NTFS cluster size."))

        self.max_chunk_clusters = max(16, chunk_bytes // self.cluster_size)
        self.max_chunk_clusters = (self.max_chunk_clusters // 16) * 16

        vol_path = f"\\\\.\\{self.drive}"
        self.h_vol = kernel32.CreateFileW(
            vol_path,
            GENERIC_READ,
            FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
            None,
            OPEN_EXISTING,
            0,
            None,
        )
        if not is_valid_handle(self.h_vol):
            raise ctypes.WinError(ctypes.get_last_error())

        try:
            self.raw_buf = ctypes.create_string_buffer(16 + BITMAP_WINDOW_BYTES)
            self.total_clusters = 0
            self.win_start_lcn = -1
            self.win_clusters = 0
            self.win_data = bytearray()
            self.cursor_lcn = 0

            self._query_total_clusters()
            self._load_window(0)
        except BaseException:
            self.close()
            raise

    def _query_total_clusters(self) -> None:
        in_buf = struct.pack("<q", 0)
        probe = ctypes.create_string_buffer(32)
        bytes_ret = wt.DWORD(0)
        ok = kernel32.DeviceIoControl(
            self.h_vol,
            FSCTL_GET_VOLUME_BITMAP,
            in_buf,
            len(in_buf),
            probe,
            len(probe),
            ctypes.byref(bytes_ret),
            None,
        )
        if not ok:
            err = ctypes.get_last_error()
            if err != ERROR_MORE_DATA:
                raise ctypes.WinError(err)
        if bytes_ret.value < 16:
            raise RuntimeError("FSCTL_GET_VOLUME_BITMAP returned truncated header.")
        _start_lcn, bitmap_size = struct.unpack_from("<qq", probe, 0)
        if bitmap_size <= 0:
            raise RuntimeError(_tr(self.lang, f"Oddíl {self.drive} nevrátil platnou bitmapu (není NTFS?).", f"Volume {self.drive} did not return a valid bitmap (not NTFS?)."))
        self.total_clusters = bitmap_size

    def _load_window(self, start_lcn: int) -> None:
        aligned = (max(0, start_lcn) // 8) * 8
        if aligned >= self.total_clusters:
            aligned = 0

        in_buf = struct.pack("<q", aligned)
        bytes_ret = wt.DWORD(0)
        ok = kernel32.DeviceIoControl(
            self.h_vol,
            FSCTL_GET_VOLUME_BITMAP,
            in_buf,
            len(in_buf),
            self.raw_buf,
            len(self.raw_buf),
            ctypes.byref(bytes_ret),
            None,
        )
        if not ok:
            err = ctypes.get_last_error()
            if err != ERROR_MORE_DATA:
                raise ctypes.WinError(err)
        if bytes_ret.value < 16:
            raise RuntimeError("FSCTL_GET_VOLUME_BITMAP window returned truncated header.")

        actual_start, rem_clusters = struct.unpack_from("<qq", self.raw_buf, 0)
        avail_bytes = max(0, bytes_ret.value - 16)
        if actual_start < 0 or rem_clusters <= 0 or not avail_bytes:
            raise OSError("Invalid NTFS bitmap")
        whole_bytes = min(avail_bytes, (rem_clusters + 7) // 8)
        self.win_start_lcn = actual_start
        self.win_data = bytearray(memoryview(self.raw_buf)[16 : 16 + whole_bytes])
        self.win_clusters = min(rem_clusters, whole_bytes * 8)
        if self.win_clusters % 8:
            self.win_data[-1] |= (0xff << (self.win_clusters % 8)) & 0xff

    def invalidate_and_skip(self, skip_to_lcn: int) -> None:
        self.cursor_lcn = skip_to_lcn % max(1, self.total_clusters)
        self.win_start_lcn = -1
        self.win_clusters = 0
        self.win_data = bytearray()

    def _overlaps(self, lcn: int, length: int, avoid_start: int, avoid_len: int) -> bool:
        if avoid_start < 0 or avoid_len <= 0:
            return False
        return lcn < (avoid_start + avoid_len) and (lcn + length) > avoid_start

    def _mark_bits_used(self, rel_bit_start: int, count: int) -> None:
        for k in range(count):
            bit_pos = rel_bit_start + k
            self.win_data[bit_pos >> 3] |= 1 << (bit_pos & 7)

    def _search_in_window(
        self, want_clusters: int, start_byte: int, avoid_start: int, avoid_len: int
    ) -> Optional[int]:
        if want_clusters <= 0 or not self.win_data:
            return None

        need_bytes = (want_clusters + 7) // 8
        if need_bytes > len(self.win_data):
            return None

        if want_clusters >= 8:
            needle = b"\x00" * need_bytes
            pos = max(0, start_byte)
            while True:
                idx = self.win_data.find(needle, pos)
                if idx == -1:
                    break
                cand_lcn = self.win_start_lcn + idx * 8
                if cand_lcn + want_clusters > self.total_clusters:
                    break
                if not self._overlaps(cand_lcn, want_clusters, avoid_start, avoid_len):
                    full_bytes = want_clusters // 8
                    rem_bits = want_clusters & 7
                    if full_bytes:
                        self.win_data[idx : idx + full_bytes] = b"\xff" * full_bytes
                    if rem_bits:
                        self.win_data[idx + full_bytes] |= (1 << rem_bits) - 1
                    self.cursor_lcn = cand_lcn + want_clusters
                    return cand_lcn
                pos = idx + 1
            if not getattr(self,"prefer_contiguous",True):
                return None
            # A run can start inside a byte. Search the aligned interior first.
            data = self.win_data
            interior = (want_clusters-8)//8
            anchor = b"\0"*interior
            pos = max(0,start_byte)+1
            while pos < len(data):
                idx = data.find(anchor,pos) if interior else pos
                if idx < 0:
                    break
                pos = idx+1
                left = 8-data[idx-1].bit_length()
                if not left:
                    continue
                start = idx*8-left
                remaining = want_clusters-left
                end = idx+remaining//8
                if end >= len(data) and (remaining % 8 or end>len(data)):
                    continue
                if remaining//8 > interior and data[end-1]:
                    continue
                if remaining%8 and data[end] & ((1 << (remaining%8))-1):
                    continue
                lcn = self.win_start_lcn+start
                if lcn+want_clusters>self.total_clusters or self._overlaps(lcn,want_clusters,avoid_start,avoid_len):
                    continue
                self._mark_bits_used(start,want_clusters)
                self.cursor_lcn=lcn+want_clusters
                return lcn
            return None

        run_start = -1
        run_len = 0
        win_len_bytes = len(self.win_data)
        for idx in range(max(0, start_byte), win_len_bytes):
            b = self.win_data[idx]
            if b == 0xFF:
                run_start = -1
                run_len = 0
                continue
            for bit in range(8):
                if not (b & (1 << bit)):
                    rel_bit = (idx << 3) + bit
                    if run_len == 0:
                        run_start = rel_bit
                    run_len += 1
                    if run_len >= want_clusters:
                        cand_lcn = self.win_start_lcn + run_start
                        if cand_lcn + want_clusters > self.total_clusters:
                            return None
                        if not self._overlaps(cand_lcn, want_clusters, avoid_start, avoid_len):
                            self._mark_bits_used(run_start, want_clusters)
                            self.cursor_lcn = cand_lcn + want_clusters
                            return cand_lcn
                        run_start += 1
                        run_len -= 1
                else:
                    run_start = -1
                    run_len = 0
        return None

    def find_free_run(
        self, want_clusters: int, avoid_start: int, avoid_len: int,
        stop_event: Optional[threading.Event] = None, pause_event: Optional[threading.Event] = None,
    ) -> Tuple[int, int]:
        req = min(want_clusters, self.max_chunk_clusters)
        candidates: List[int] = []
        for sz in (req, req // 2, 1024, 256, 64, 16, 8, 1):
            if 0 < sz <= req and sz not in candidates:
                candidates.append(sz)

        window_span = BITMAP_WINDOW_BYTES * 8
        max_windows = min((self.total_clusters // window_span) + 2, 64)

        for try_clusters in candidates:
            if stop_event is not None and pause_event is not None:
                check_pause_and_stop(stop_event, pause_event)
            first_win_start: Optional[int] = None
            first_start_byte = 0
            for step in range(max_windows):
                if (
                    self.win_start_lcn < 0
                    or self.cursor_lcn < self.win_start_lcn
                    or self.cursor_lcn >= self.win_start_lcn + self.win_clusters
                ):
                    self._load_window(self.cursor_lcn)

                start_byte = max(0, (self.cursor_lcn - self.win_start_lcn) // 8)
                if step == 0:
                    first_win_start = self.win_start_lcn
                    first_start_byte = start_byte
                elif self.win_start_lcn == first_win_start and start_byte == 0 and first_start_byte > 0:
                    found = self._search_in_window(try_clusters, 0, avoid_start, avoid_len)
                    if found is not None:
                        return (found, try_clusters)
                    break

                found = self._search_in_window(try_clusters, start_byte, avoid_start, avoid_len)
                if found is not None:
                    return (found, try_clusters)

                next_lcn = self.win_start_lcn + self.win_clusters
                if next_lcn >= self.total_clusters or self.win_clusters == 0:
                    next_lcn = 0
                self.cursor_lcn = next_lcn
                if first_start_byte == 0 and next_lcn == first_win_start:
                    break
                if step > 0 and self.win_start_lcn == first_win_start:
                    break

        raise RuntimeError(_tr(self.lang, f"Na oddílu {self.drive} nebyl nalezen volný NTFS blok pro přesun.", f"No free NTFS cluster run found on volume {self.drive}."))

    def close(self) -> None:
        if is_valid_handle(self.h_vol):
            kernel32.CloseHandle(self.h_vol)
            self.h_vol = INVALID_HANDLE_VALUE

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def _read_file_extents(h_file: wt.HANDLE) -> List[Tuple[int, int, int]]:
    extents: List[Tuple[int, int, int]] = []
    out_buf = ctypes.create_string_buffer(65536)
    starting_vcn = 0
    bytes_ret = wt.DWORD(0)

    while True:
        in_buf = struct.pack("<q", starting_vcn)
        ok = kernel32.DeviceIoControl(
            h_file,
            FSCTL_GET_RETRIEVAL_POINTERS,
            in_buf,
            len(in_buf),
            out_buf,
            len(out_buf),
            ctypes.byref(bytes_ret),
            None,
        )
        more_data = False
        if not ok:
            err = ctypes.get_last_error()
            if err == ERROR_HANDLE_EOF:
                if starting_vcn:raise InvalidExtentMap("Truncated retrieval pointers")
                break
            if err == ERROR_MORE_DATA:
                more_data = True
            else:
                raise ctypes.WinError(err)

        if not 16 <= bytes_ret.value <= len(out_buf):
            raise InvalidExtentMap("Truncated retrieval pointers header")
        extent_count, start_vcn = struct.unpack_from("<I4xq", out_buf, 0)
        if (extent_count < 1 or 16+16*extent_count > bytes_ret.value
                or start_vcn < 0 or start_vcn > starting_vcn):
            raise InvalidExtentMap("Invalid extent count or VCN gap")
        cur_vcn = start_vcn
        for i in range(extent_count):
            next_vcn, lcn = struct.unpack_from("<qq", out_buf, 16+16*i)
            if next_vcn <= cur_vcn or lcn < -1:
                raise InvalidExtentMap("Invalid retrieval pointers")
            # Windows may round down to the beginning of the first extent.
            first = max(cur_vcn,starting_vcn)
            if lcn >= 0 and next_vcn > first:
                extents.append((first,next_vcn-first,lcn+first-cur_vcn))
            cur_vcn=next_vcn
        if cur_vcn <= starting_vcn:
            raise InvalidExtentMap("No forward progress in retrieval pointers")
        if not more_data:
            return extents
        starting_vcn=cur_vcn
    return extents


class InvalidExtentMap(OSError):
    pass


def get_file_extents(h_file: wt.HANDLE) -> List[Tuple[int,int,int]]:
    try:
        return _read_file_extents(h_file)
    except InvalidExtentMap:
        return _read_file_extents(h_file)


def check_move_handle(handle,snapshot):
    info=BY_HANDLE_FILE_INFORMATION()
    if not kernel32.GetFileInformationByHandle(handle,ctypes.byref(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    ft=info.ftLastWriteTime
    actual=[info.dwVolumeSerialNumber, (info.nFileIndexHigh<<32)|info.nFileIndexLow,
            (info.nFileSizeHigh<<32)|info.nFileSizeLow,
            (((ft.dwHighDateTime<<32)|ft.dwLowDateTime)-116444736000000000)*100]
    # CPython may expose a 64-bit volume serial. The legacy Win32 field is a DWORD.
    # The full volume ID is checked independently by x_guard and the drive-root check.
    expected=[int(v) for v in snapshot]
    expected[0] &= 0xffffffff
    if actual!=expected or info.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT:
        raise SourceModifiedError("NTFS file identity changed")
    return info.nNumberOfLinks


def span_matches(mapping, spans):
    """Count clusters for which a VCN still points at the expected LCN."""
    idx=matched=0
    for v,n,l in spans:
        while idx<len(mapping) and mapping[idx][0]+mapping[idx][1]<=v:
            idx+=1
        j=idx
        while j<len(mapping) and mapping[j][0]<v+n:
            start,count,lcn=mapping[j]
            if lcn-start==l-v:
                matched+=max(0,min(v+n,start+count)-max(v,start))
            j+=1
    return matched


def remaining_extents(mapping, previous, capacity):
    """Only subtract completed VCNs whose current allocation still matches."""
    cursor=0
    for v,n,l in previous:
        if v<cursor or n<=0 or l<0 or l+n>capacity:
            raise SourceModifiedError("Invalid partial move")
        cursor=v+n
    if span_matches(mapping,previous)!=sum(n for v,n,l in previous):
        raise SourceModifiedError("Partial move mapping changed")
    result=[]
    i=0
    for v,n,l in mapping:
        pos=v
        while i<len(previous) and previous[i][0]+previous[i][1]<=v:
            i+=1
        j=i
        while j<len(previous) and previous[j][0]<v+n:
            a,b,_=previous[j]
            if pos<a:result.append((pos,a-pos,l+pos-v))
            pos=max(pos,a+b)
            j+=1
        if pos<v+n:result.append((pos,v+n-pos,l+pos-v))
    return result


def format_trigger_tag(
    avg_mb: Optional[float],
    p5_mb: Optional[float],
    thresh: float,
    p5_thresh: float,
    full_refresh: bool = False,
    avg_only: bool = False,
) -> Tuple[str, str]:
    if full_refresh:
        return ("Full", "Full")
    if avg_mb is None and p5_mb is None:
        return ("", "")
    slow_a = avg_mb is not None and avg_mb < thresh
    slow_p = (not avg_only) and p5_mb is not None and p5_mb < p5_thresh
    if slow_a and slow_p:
        return (f"avg+P5 {p5_mb:.0f}", "avg+P5")
    if slow_p:
        return (f"P5 {p5_mb:.0f}", "P5")
    if slow_a:
        if p5_mb is not None:
            return (f"avg | P5 {p5_mb:.0f}", "avg")
        return ("avg", "avg")
    return ("", "")


class MoveBudgetExceeded(MoveSafetyStop):
    """The exact remaining extents exceed the budget before the first move."""


def move_file_via_ntfs(
    win_path: str,
    vol_ctx: VolumeMoveContext,
    stop_event: threading.Event,
    pause_event: threading.Event,
    moved_bytes_out: Optional[List[int]] = None,
    progress_cb=None,
    lang: str = DEFAULT_LANG,
    chunk_cb=None,
    spans=None, *, locked_handle=None, budget_bytes=None, audit=None,
) -> Tuple[int, bool]:
    from app.core.safety import x_clip, x_throttle
    if audit is not None:
        audit["io_attempted"] = False
    h_file = locked_handle if locked_handle is not None else kernel32.CreateFileW(
        win_path,
        FILE_READ_ATTRIBUTES | SYNCHRONIZE,
        FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
        None,
        OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_NO_RECALL,
        None,
    )
    if not is_valid_handle(h_file):
        err = ctypes.get_last_error()
        if err in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
            raise ImmovableFileError(_tr(lang, f"Soubor nelze otevřít pro přesun (WinError {err})", f"Cannot open file for move (WinError {err})"))
        raise ctypes.WinError(err)

    try:
        extents = get_file_extents(h_file)
        if not extents:
            if audit and audit["previous"]:
                raise SourceModifiedError("Missing mapping for partial move")
            return (0, True)

        if audit is not None:
            cursor=0
            for v,n,l in extents:
                if v!=cursor or n<=0 or l<0:raise InvalidExtentMap("Non-contiguous VCN map")
                cursor=v+n
            if cursor*vol_ctx.cluster_size<audit["size"]:
                raise InvalidExtentMap("Incomplete NTFS allocation")
            audit["before"]=len(extents)
            if any(l+n>vol_ctx.total_clusters for _,n,l in extents):
                raise InvalidExtentMap("LCN outside volume")
        if spans is not None: extents=x_clip(extents,spans)
        if audit is not None and audit["previous"]:
            extents=remaining_extents(extents,audit["previous"],vol_ctx.total_clusters)
        total_clusters = sum(ext_len for _, ext_len, _ in extents)
        if budget_bytes is not None and total_clusters * vol_ctx.cluster_size > budget_bytes:
            raise MoveBudgetExceeded(_tr(lang,"Rozsahy přesahují zbývající limit TBW.","Extents exceed remaining write budget."))
        moved_clusters = 0
        bytes_ret = wt.DWORD(0)
        last_cb_t = 0.0

        for vcn_start, ext_len, lcn_start in extents:
            cur_vcn = vcn_start
            cur_orig_lcn = lcn_start
            rem = ext_len
            # Look ahead in the current bitmap window, keeping each IOCTL chunk bounded.
            planned_lcn = None
            if (getattr(vol_ctx,'prefer_contiguous',False) is True and rem>vol_ctx.max_chunk_clusters
                    and isinstance(vol_ctx.win_clusters,int) and rem<=vol_ctx.win_clusters and vol_ctx.win_start_lcn>=0):
                check_pause_and_stop(stop_event,pause_event)
                start=max(0,(vol_ctx.cursor_lcn-vol_ctx.win_start_lcn)//8)
                planned_lcn=vol_ctx._search_in_window(rem,start,cur_orig_lcn,rem)
                if planned_lcn is None and start:
                    planned_lcn=vol_ctx._search_in_window(rem,0,cur_orig_lcn,rem)

            while rem > 0:
                check_pause_and_stop(stop_event, pause_event)

                chunk_req = min(rem, vol_ctx.max_chunk_clusters)
                initial_large = chunk_req >= 256
                moved_this_step = False
                last_err = 0

                for attempt in range(4):
                    if planned_lcn is not None:
                        target_lcn,got_clusters=planned_lcn,chunk_req
                    else:
                        target_lcn, got_clusters = vol_ctx.find_free_run(
                            chunk_req, cur_orig_lcn, rem, stop_event, pause_event
                        )

                    if audit is not None and (target_lcn<0 or target_lcn+got_clusters>vol_ctx.total_clusters or
                            (target_lcn < cur_orig_lcn+rem and target_lcn+got_clusters > cur_orig_lcn)):
                        raise InvalidExtentMap("Invalid target LCN")
                    if budget_bytes is not None and (not 0 < got_clusters <= chunk_req or
                            (moved_clusters + got_clusters) * vol_ctx.cluster_size > budget_bytes):
                        raise MoveSafetyStop(_tr(lang,"Překročení limitu TBW zabráněno.","Write budget protected."))
                    # Do not start a large relocation one cluster at a time. Never
                    # interrupt an already committed or resumed move for this reason.
                    if (getattr(vol_ctx,'prefer_contiguous',False) is True and not moved_clusters
                            and not (audit and audit.get('previous')) and initial_large
                            and got_clusters<8):
                        raise ImmovableFileError(_tr(lang,'Příliš malé volné úseky NTFS. Uvolni místo.',
                                                     'Free NTFS runs are too small. Free up space.'))
                    mfd = MOVE_FILE_DATA()
                    mfd.FileHandle = h_file
                    mfd.StartingVcn = cur_vcn
                    mfd.StartingLcn = target_lcn
                    mfd.ClusterCount = got_clusters

                    if audit is not None:
                        audit["io_attempted"] = True
                    ok = kernel32.DeviceIoControl(
                        vol_ctx.h_vol,
                        FSCTL_MOVE_FILE,
                        ctypes.byref(mfd),
                        ctypes.sizeof(mfd),
                        None,
                        0,
                        ctypes.byref(bytes_ret),
                        None,
                    )
                    if ok:
                        if audit is not None:
                            audit["done"].append((cur_vcn,got_clusters,target_lcn))
                        moved_clusters += got_clusters
                        delta_b = got_clusters * vol_ctx.cluster_size
                        if moved_bytes_out is not None:
                            moved_bytes_out[0] = moved_clusters * vol_ctx.cluster_size
                        if chunk_cb is not None and delta_b > 0:
                            chunk_cb(delta_b)
                        x_throttle(delta_b)
                        if progress_cb is not None and total_clusters > 0:
                            now_cb = time.perf_counter()
                            if moved_clusters >= total_clusters or (now_cb - last_cb_t) >= 0.1:
                                progress_cb(min(1.0, moved_clusters / total_clusters), "NTFS Move")
                                last_cb_t = now_cb
                        if planned_lcn is not None:planned_lcn+=got_clusters
                        cur_vcn += got_clusters
                        cur_orig_lcn += got_clusters
                        rem -= got_clusters
                        moved_this_step = True
                        break

                    last_err = ctypes.get_last_error()
                    if last_err in (ERROR_INVALID_FUNCTION, ERROR_NOT_SUPPORTED):
                        raise ImmovableFileError(_tr(lang, f"FSCTL_MOVE_FILE nepodporováno na tomto disku (WinError {last_err})", f"FSCTL_MOVE_FILE not supported on this volume (WinError {last_err})"))
                    if last_err in (
                        ERROR_INVALID_PARAMETER,
                        ERROR_ALREADY_EXISTS,
                        ERROR_DISK_FULL,
                        ERROR_HANDLE_DISK_FULL,
                    ):
                        planned_lcn=None
                        vol_ctx.invalidate_and_skip(target_lcn + got_clusters)
                        chunk_req = max(1, got_clusters // 2)
                        continue
                    if last_err in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
                        if attempt == 0:
                            planned_lcn=None
                            vol_ctx.invalidate_and_skip(target_lcn + got_clusters)
                            continue
                        raise ImmovableFileError(
                            _tr(
                                lang,
                                f"Jádro NTFS odmítlo přesun (WinError {last_err} – zamčený/chráněný systémový soubor)",
                                f"NTFS kernel refused move (WinError {last_err} – locked/protected system file)",
                            )
                        )
                    raise ctypes.WinError(last_err)

                if not moved_this_step:
                    raise ImmovableFileError(
                        _tr(
                            lang,
                            f"Nepodařilo se najít volné cílové LCN po 4 pokusech (WinError {last_err})",
                            f"Failed to find free target LCN after 4 attempts (WinError {last_err})",
                        )
                    )

        if audit is not None and audit["verify"]:
            try:
                after=get_file_extents(h_file)
                expected=sorted(audit["previous"]+audit["done"])
                audit["after"]=len(after)
                audit["checked"]=sum(n for v,n,l in expected)
                audit["matched"]=span_matches(after,expected)
                if audit["matched"]!=audit["checked"]:
                    audit["map_error"]="NTFS VCN/LCN mismatch"
            except OSError as err:
                audit["map_error"]=str(err)
        return (moved_clusters * vol_ctx.cluster_size, False)
    finally:
        if locked_handle is None:
            kernel32.CloseHandle(h_file)


# ======================================================================================
# Prochazeni souboru a Win32 cteni / V1 prepis (auditováno z v8.6: B1, B2, B3, B9, B11)
# ======================================================================================

_REFRESH_BACKUP_DIR = re.compile(r"\.ssdrefresh\.bak\.[0-9]+\.[0-9a-f]{8}", re.I)
