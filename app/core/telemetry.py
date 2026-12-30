import ctypes
import os
import shutil
import struct
import subprocess
import threading
import time
from ctypes import wintypes as wt
from typing import Any, Dict, List, Optional, Set, Tuple
from app.core.windows import (
    ATA_FLAGS_DATA_IN, CREATE_NO_WINDOW, DRIVE_FIXED, FILE_SHARE_READ, FILE_SHARE_WRITE,
    GENERIC_READ, GENERIC_WRITE, IOCTL_ATA_PASS_THROUGH, IOCTL_SCSI_PASS_THROUGH,
    IOCTL_STORAGE_GET_DEVICE_NUMBER, IOCTL_STORAGE_QUERY_PROPERTY, OPEN_EXISTING,
    SCSI_IOCTL_DATA_IN, SMART_RCV_DRIVE_DATA, STORAGE_BUS_TYPE_MAP, STORAGE_DEVICE_NUMBER,
    STORAGE_PROPERTY_QUERY, get_physical_drive_number, is_admin, is_valid_handle, kernel32,
    volume_locked_error,
)

def _read_cstr_at(raw: bytes, off: int) -> str:
    if off <= 0 or off >= len(raw):
        return ""
    end = raw.find(b"\x00", off)
    seg = raw[off:] if end == -1 else raw[off:end]
    return seg.decode("ascii", errors="ignore").strip()


PCIE_SPEED_GTS = {
    1: "2.5 GT/s",
    2: "5 GT/s",
    3: "8 GT/s",
    4: "16 GT/s",
    5: "32 GT/s",
    6: "64 GT/s",
}

_WMI_TEMP_CACHE: Dict[int, Tuple[float, Optional[int], Optional[int]]] = {}
_WMI_TEMP_LOCK = threading.Lock()


def _normalize_temp_c(raw_val: int, allow_kelvin: bool = True) -> Optional[int]:
    if 1 <= raw_val <= 115:
        return int(raw_val)
    # Defensive fallback for firmware reporting Kelvin instead of Celsius
    if allow_kelvin and 278 <= raw_val <= 388:
        return int(raw_val - 273)
    return None


def _normalize_limit_c(raw_val: int, allow_kelvin: bool = True) -> Optional[int]:
    if 40 <= raw_val <= 125:
        return int(raw_val)
    if allow_kelvin and 313 <= raw_val <= 398:
        return int(raw_val - 273)
    return None


def get_pcie_link_map() -> Dict[int, Dict[str, Optional[int]]]:
    """Maps physical disk index -> {cur_gen, cur_width, max_gen, max_width} via SetupAPI/CfgMgr32 (no Admin)."""
    result: Dict[int, Dict[str, Optional[int]]] = {}
    if os.name != "nt" or kernel32 is None:
        return result
    try:
        setupapi = ctypes.WinDLL("setupapi", use_last_error=True)
        cfgmgr32 = ctypes.WinDLL("cfgmgr32", use_last_error=True)
    except OSError:
        return result

    class _GUID(ctypes.Structure):
        _fields_ = [("Data1", wt.DWORD), ("Data2", wt.WORD), ("Data3", wt.WORD), ("Data4", ctypes.c_ubyte * 8)]

    class _DEVPROPKEY(ctypes.Structure):
        _fields_ = [("fmtid", _GUID), ("pid", wt.ULONG)]

    class _SP_DEVINFO_DATA(ctypes.Structure):
        _fields_ = [("cbSize", wt.DWORD), ("ClassGuid", _GUID), ("DevInst", wt.DWORD), ("Reserved", ctypes.c_size_t)]

    class _SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
        _fields_ = [("cbSize", wt.DWORD), ("InterfaceClassGuid", _GUID), ("Flags", wt.DWORD), ("Reserved", ctypes.c_size_t)]

    guid_disk = _GUID(0x53F56307, 0xB6BF, 0x11D0, (ctypes.c_ubyte * 8)(0x94, 0xF2, 0x00, 0xA0, 0xC9, 0x1E, 0xFB, 0x8B))
    guid_pci = _GUID(0x3AB22E31, 0x8264, 0x4B4E, (ctypes.c_ubyte * 8)(0x9A, 0xF5, 0xA8, 0xD2, 0xD8, 0xE3, 0x3E, 0x62))
    k_cur_spd = _DEVPROPKEY(guid_pci, 9)
    k_cur_wid = _DEVPROPKEY(guid_pci, 10)
    k_max_spd = _DEVPROPKEY(guid_pci, 11)
    k_max_wid = _DEVPROPKEY(guid_pci, 12)

    setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(_GUID), wt.LPCWSTR, wt.HWND, wt.DWORD]
    setupapi.SetupDiGetClassDevsW.restype = wt.HANDLE
    setupapi.SetupDiEnumDeviceInterfaces.argtypes = [wt.HANDLE, ctypes.POINTER(_SP_DEVINFO_DATA), ctypes.POINTER(_GUID), wt.DWORD, ctypes.POINTER(_SP_DEVICE_INTERFACE_DATA)]
    setupapi.SetupDiEnumDeviceInterfaces.restype = wt.BOOL
    setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [wt.HANDLE, ctypes.POINTER(_SP_DEVICE_INTERFACE_DATA), ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.POINTER(_SP_DEVINFO_DATA)]
    setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wt.BOOL
    setupapi.SetupDiDestroyDeviceInfoList.argtypes = [wt.HANDLE]
    setupapi.SetupDiDestroyDeviceInfoList.restype = wt.BOOL
    cfgmgr32.CM_Get_Parent.argtypes = [ctypes.POINTER(wt.DWORD), wt.DWORD, wt.ULONG]
    cfgmgr32.CM_Get_Parent.restype = wt.DWORD
    cfgmgr32.CM_Get_DevNode_PropertyW.argtypes = [wt.DWORD, ctypes.POINTER(_DEVPROPKEY), ctypes.POINTER(wt.ULONG), ctypes.c_void_p, ctypes.POINTER(wt.ULONG), wt.ULONG]
    cfgmgr32.CM_Get_DevNode_PropertyW.restype = wt.DWORD
    cfgmgr32.CM_Get_Device_IDW.argtypes = [wt.DWORD, wt.LPWSTR, wt.ULONG, wt.ULONG]
    cfgmgr32.CM_Get_Device_IDW.restype = wt.DWORD

    def _get_u32(devinst: int, key: _DEVPROPKEY) -> Optional[int]:
        ptype = wt.ULONG(0)
        val = wt.DWORD(0)
        sz = wt.ULONG(ctypes.sizeof(val))
        rc = cfgmgr32.CM_Get_DevNode_PropertyW(devinst, ctypes.byref(key), ctypes.byref(ptype), ctypes.byref(val), ctypes.byref(sz), 0)
        if rc == 0 and ptype.value == 7 and sz.value == 4:
            return int(val.value)
        return None

    DIGCF_PRESENT = 0x02
    DIGCF_DEVICEINTERFACE = 0x10
    hdev = setupapi.SetupDiGetClassDevsW(ctypes.byref(guid_disk), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE)
    if not is_valid_handle(hdev):
        return result
    try:
        idx = 0
        detail_hdr = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
        while True:
            ifd = _SP_DEVICE_INTERFACE_DATA()
            ifd.cbSize = ctypes.sizeof(ifd)
            if not setupapi.SetupDiEnumDeviceInterfaces(hdev, None, ctypes.byref(guid_disk), idx, ctypes.byref(ifd)):
                break
            idx += 1
            try:
                req = wt.DWORD(0)
                setupapi.SetupDiGetDeviceInterfaceDetailW(hdev, ctypes.byref(ifd), None, 0, ctypes.byref(req), None)
                if req.value < detail_hdr or req.value > 16384:
                    continue
                buf = ctypes.create_string_buffer(req.value)
                struct.pack_into("<I", buf, 0, detail_hdr)
                devinfo = _SP_DEVINFO_DATA()
                devinfo.cbSize = ctypes.sizeof(devinfo)
                if not setupapi.SetupDiGetDeviceInterfaceDetailW(hdev, ctypes.byref(ifd), buf, req.value, None, ctypes.byref(devinfo)):
                    continue
                dev_path = buf.raw[4:req.value].decode("utf-16-le", errors="ignore").split("\x00", 1)[0]
                if not dev_path:
                    continue
                h_d = kernel32.CreateFileW(dev_path, 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None)
                if not is_valid_handle(h_d):
                    continue
                try:
                    sdn = STORAGE_DEVICE_NUMBER()
                    ret = wt.DWORD(0)
                    ok = kernel32.DeviceIoControl(
                        h_d, IOCTL_STORAGE_GET_DEVICE_NUMBER, None, 0, ctypes.byref(sdn), ctypes.sizeof(sdn), ctypes.byref(ret), None
                    )
                finally:
                    kernel32.CloseHandle(h_d)
                if not ok or ret.value < ctypes.sizeof(sdn) or sdn.DeviceType != 7 or sdn.DeviceNumber == 0xFFFFFFFF:
                    continue
                phys = int(sdn.DeviceNumber)
            except Exception:
                continue
            if phys in result:
                continue
            cur_node = devinfo.DevInst
            for _hop in range(4):
                parent = wt.DWORD(0)
                if cfgmgr32.CM_Get_Parent(ctypes.byref(parent), cur_node, 0) != 0:
                    break
                cur_node = int(parent.value)
                id_buf = ctypes.create_unicode_buffer(512)
                if cfgmgr32.CM_Get_Device_IDW(cur_node, id_buf, 512, 0) != 0:
                    continue
                if not id_buf.value.upper().startswith("PCI\\"):
                    continue
                cs = _get_u32(cur_node, k_cur_spd)
                cw = _get_u32(cur_node, k_cur_wid)
                ms = _get_u32(cur_node, k_max_spd)
                mw = _get_u32(cur_node, k_max_wid)
                if (cs is not None and 1 <= cs <= 6) or (ms is not None and 1 <= ms <= 6):
                    result[phys] = {
                        "cur_gen": cs if (cs is not None and 1 <= cs <= 6) else None,
                        "cur_width": cw if (cw is not None and 1 <= cw <= 32) else None,
                        "max_gen": ms if (ms is not None and 1 <= ms <= 6) else None,
                        "max_width": mw if (mw is not None and 1 <= mw <= 32) else None,
                    }
                    break
    except Exception:
        pass
    finally:
        setupapi.SetupDiDestroyDeviceInfoList(hdev)
    return result



class _IDEREGS(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("bFeaturesReg", ctypes.c_ubyte),
        ("bSectorCountReg", ctypes.c_ubyte),
        ("bSectorNumberReg", ctypes.c_ubyte),
        ("bCylLowReg", ctypes.c_ubyte),
        ("bCylHighReg", ctypes.c_ubyte),
        ("bDriveHeadReg", ctypes.c_ubyte),
        ("bCommandReg", ctypes.c_ubyte),
        ("bReserved", ctypes.c_ubyte),
    ]


class _SENDCMDINPARAMS(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("cBufferSize", wt.DWORD),
        ("irDriveRegs", _IDEREGS),
        ("bDriveNumber", ctypes.c_ubyte),
        ("bReserved", ctypes.c_ubyte * 3),
        ("dwReserved", wt.DWORD * 4),
        ("bBuffer", ctypes.c_ubyte * 1),
    ]


class _ATA_PASS_THROUGH_EX(ctypes.Structure):
    _fields_ = [
        ("Length", wt.USHORT),
        ("AtaFlags", wt.USHORT),
        ("PathId", ctypes.c_ubyte),
        ("TargetId", ctypes.c_ubyte),
        ("Lun", ctypes.c_ubyte),
        ("ReservedAsUchar", ctypes.c_ubyte),
        ("DataTransferLength", wt.ULONG),
        ("TimeOutValue", wt.ULONG),
        ("ReservedAsUlong", wt.ULONG),
        ("DataBufferOffset", ctypes.c_size_t),
        ("PreviousTaskFile", ctypes.c_ubyte * 8),
        ("CurrentTaskFile", ctypes.c_ubyte * 8),
    ]


class _SCSI_PASS_THROUGH(ctypes.Structure):
    _fields_ = [
        ("Length", wt.USHORT),
        ("ScsiStatus", ctypes.c_ubyte),
        ("PathId", ctypes.c_ubyte),
        ("TargetId", ctypes.c_ubyte),
        ("Lun", ctypes.c_ubyte),
        ("CdbLength", ctypes.c_ubyte),
        ("SenseInfoLength", ctypes.c_ubyte),
        ("DataIn", ctypes.c_ubyte),
        ("DataTransferLength", wt.ULONG),
        ("TimeOutValue", wt.ULONG),
        ("DataBufferOffset", ctypes.c_size_t),
        ("SenseInfoOffset", wt.ULONG),
        ("Cdb", ctypes.c_ubyte * 16),
    ]


def _parse_ata_smart_sector(smart_512: bytes, info: Dict[str, Any], source: str) -> bool:
    if len(smart_512) < 362:
        return False
    sample = smart_512[:362]
    if sample == b"\x00" * 362 or sample == b"\xff" * 362:
        return False
    temp_194: Optional[int] = None
    temp_190: Optional[int] = None
    poh: Optional[int] = None
    cycles: Optional[int] = None
    realloc: Optional[int] = None
    ssd_life: Optional[int] = None
    for i in range(30):
        off = 2 + i * 12
        attr_id = smart_512[off]
        if attr_id == 0:
            continue
        norm_val = smart_512[off + 3]
        raw = smart_512[off + 5 : off + 11]
        if attr_id == 194 and temp_194 is None:
            temp_194 = _normalize_temp_c(raw[0])
        elif attr_id == 190 and temp_190 is None:
            temp_190 = _normalize_temp_c(raw[0])
        elif attr_id == 9 and poh is None:
            val = int.from_bytes(raw[:4], "little")
            if 0 < val < 250000:
                poh = val
        elif attr_id == 12 and cycles is None:
            val = int.from_bytes(raw[:4], "little")
            if 0 <= val < 10_000_000:
                cycles = val
        elif attr_id == 5 and realloc is None:
            rv = int.from_bytes(raw[:4], "little")
            if 0 <= rv < 10_000_000:
                realloc = rv
        elif attr_id == 231 and ssd_life is None and info.get("media_type") == "SSD":
            if norm_val==0:
                info['wear_uncertain']=True
            if 1 <= norm_val <= 100:
                ssd_life = int(norm_val)
    found_temp = temp_194 if temp_194 is not None else temp_190
    if found_temp is not None and info["temp_c"] is None:
        info["temp_c"] = found_temp
        info["sensors_c"] = [found_temp]
        info["temp_source"] = source
    if poh is not None and info.get("power_on_hours") is None:
        info["power_on_hours"] = poh
    if cycles is not None and info.get("power_cycles") is None:
        info["power_cycles"] = cycles
    if realloc is not None and info.get("media_errors") is None:
        info["media_errors"] = realloc
    if ssd_life is not None and info.get("health_pct") is None:
        info["health_pct"] = ssd_life
    return found_temp is not None


def _query_ata_smart_rcv(
    h_dev: int, phys_num: Optional[int], info: Dict[str, Any], diag: Optional[List[str]] = None
) -> bool:
    in_sz = ctypes.sizeof(_SENDCMDINPARAMS) - 1
    in_buf = _SENDCMDINPARAMS()
    in_buf.cBufferSize = 512
    in_buf.irDriveRegs.bFeaturesReg = 0xD0  # SMART READ DATA
    in_buf.irDriveRegs.bSectorCountReg = 1
    in_buf.irDriveRegs.bSectorNumberReg = 1
    in_buf.irDriveRegs.bCylLowReg = 0x4F
    in_buf.irDriveRegs.bCylHighReg = 0xC2
    in_buf.irDriveRegs.bDriveHeadReg = 0xA0
    in_buf.irDriveRegs.bCommandReg = 0xB0  # SMART
    if type(phys_num) is not int or not 0<=phys_num<=255:return False
    in_buf.bDriveNumber = phys_num
    out_buf = ctypes.create_string_buffer(16 + 512)
    ret = wt.DWORD(0)
    ok = kernel32.DeviceIoControl(
        h_dev, SMART_RCV_DRIVE_DATA, ctypes.byref(in_buf), in_sz, out_buf, len(out_buf), ctypes.byref(ret), None
    )
    err = ctypes.get_last_error() if not ok else 0
    if ok and ret.value >= 16 + 362 and out_buf.raw[4] == 0 and (out_buf.raw[5] & 0x21) == 0:
        got = _parse_ata_smart_sector(out_buf.raw[16 : 16 + 512], info, "smart_ata")
        if diag is not None:
            diag.append(f"SMART_RCV: ok (ret={ret.value}, temp={'hit' if got else 'none'})")
        return got
    if diag is not None:
        diag.append(f"SMART_RCV: fail (WinError {err}, ret={ret.value})")
    return False


def _query_ata_pass_through(
    h_dev: int, info: Dict[str, Any], diag: Optional[List[str]] = None
) -> bool:
    hdr_sz = ctypes.sizeof(_ATA_PASS_THROUGH_EX)
    total = hdr_sz + 512
    buf = ctypes.create_string_buffer(total)
    apt = _ATA_PASS_THROUGH_EX.from_buffer(buf)
    apt.Length = hdr_sz
    apt.AtaFlags = ATA_FLAGS_DATA_IN
    apt.DataTransferLength = 512
    apt.TimeOutValue = 6
    apt.DataBufferOffset = hdr_sz
    apt.CurrentTaskFile[0] = 0xD0  # Features = SMART READ DATA
    apt.CurrentTaskFile[1] = 1     # Sector count
    apt.CurrentTaskFile[2] = 1     # LBA Low
    apt.CurrentTaskFile[3] = 0x4F  # LBA Mid
    apt.CurrentTaskFile[4] = 0xC2  # LBA High
    apt.CurrentTaskFile[5] = 0xA0  # Device
    apt.CurrentTaskFile[6] = 0xB0  # Command = SMART
    ret = wt.DWORD(0)
    ok = kernel32.DeviceIoControl(
        h_dev, IOCTL_ATA_PASS_THROUGH, buf, total, buf, total, ctypes.byref(ret), None
    )
    err = ctypes.get_last_error() if not ok else 0
    if ok and ret.value >= hdr_sz + 362 and (apt.CurrentTaskFile[6] & 0x21) == 0:
        got = _parse_ata_smart_sector(buf.raw[hdr_sz : hdr_sz + 512], info, "ata_pt")
        if diag is not None:
            diag.append(f"ATA_PT: ok (ret={ret.value}, temp={'hit' if got else 'none'})")
        return got
    if diag is not None:
        diag.append(f"ATA_PT: fail (WinError {err}, ret={ret.value})")
    return False


def _query_sat16_smart(
    h_dev: int, info: Dict[str, Any], diag: Optional[List[str]] = None
) -> bool:
    """Standard T10 SAT-16 (0x85) read-only ATA PASS-THROUGH (16) SMART READ DATA (USB/SATA/SCSI bridges)."""
    hdr_sz = ctypes.sizeof(_SCSI_PASS_THROUGH)
    sense_sz = 32
    sense_off = hdr_sz
    data_off = hdr_sz + sense_sz
    total = data_off + 512
    buf = ctypes.create_string_buffer(total)
    spt = _SCSI_PASS_THROUGH.from_buffer(buf)
    spt.Length = hdr_sz
    spt.CdbLength = 16
    spt.SenseInfoLength = sense_sz
    spt.DataIn = SCSI_IOCTL_DATA_IN
    spt.DataTransferLength = 512
    spt.TimeOutValue = 6
    spt.DataBufferOffset = data_off
    spt.SenseInfoOffset = sense_off
    cdb = [0x85, 0x08, 0x0E, 0x00, 0xD0, 0x00, 0x01, 0x00, 0x00, 0x00, 0x4F, 0x00, 0xC2, 0xA0, 0xB0, 0x00]
    for i, b in enumerate(cdb):
        spt.Cdb[i] = b
    ret = wt.DWORD(0)
    ok = kernel32.DeviceIoControl(
        h_dev, IOCTL_SCSI_PASS_THROUGH, buf, total, buf, total, ctypes.byref(ret), None
    )
    err = ctypes.get_last_error() if not ok else 0
    if ok and spt.ScsiStatus == 0 and ret.value >= data_off + 362:
        got = _parse_ata_smart_sector(buf.raw[data_off : data_off + 512], info, "sat16")
        if diag is not None:
            diag.append(f"SAT16: ok (ret={ret.value}, temp={'hit' if got else 'none'})")
        return got
    if diag is not None:
        diag.append(f"SAT16: fail (WinError {err}, scsi={spt.ScsiStatus}, ret={ret.value})")
    return False


def _query_nvme_smart_log02(
    h_dev: int, info: Dict[str, Any], diag: Optional[List[str]] = None
) -> None:
    """NVMe Get Log Page 0x02 (SMART/Health) via StorageDevice/AdapterProtocolSpecificProperty (50/49)."""
    total = 8 + 40 + 512
    got_any = False
    for pid, subval in ((50, 0), (49, 0), (49, 0xFFFFFFFF), (50, 0xFFFFFFFF)):
        buf = ctypes.create_string_buffer(total)
        struct.pack_into("<IIIIIIIIIIII", buf, 0, pid, 0, 3, 2, 2, subval, 40, 512, 0, 0, 0, 0)
        ret = wt.DWORD(0)
        ok = kernel32.DeviceIoControl(
            h_dev, IOCTL_STORAGE_QUERY_PROPERTY, buf, total, buf, total, ctypes.byref(ret), None
        )
        err = ctypes.get_last_error() if not ok else 0
        if not ok or ret.value < 8 + 40 + 4:
            if diag is not None:
                diag.append(f"NVMeLog02(pid={pid},sub={subval:#x}): fail (WinError {err}, ret={ret.value})")
            continue
        p_type, p_dtype, _req_v, _sub_v, p_off, p_len = struct.unpack_from("<IIIIII", buf.raw, 8 + 0)
        log_start = 8 + p_off
        if p_type != 3 or p_dtype != 2 or p_off < 40 or p_len < 4 or log_start + 4 > ret.value:
            if diag is not None:
                diag.append(f"NVMeLog02(pid={pid},sub={subval:#x}): bad descriptor (t={p_type},dt={p_dtype},off={p_off},len={p_len},ret={ret.value})")
            continue
        log = buf.raw[log_start : min(ret.value, log_start + p_len)]
        if len(log) < 3:
            continue
        got_any = True

        # Parse standardized NVMe Health fields without clobbering already-populated valid fields
        if len(log) >= 176 and info.get("pct_used") is None:
            info["crit_warning"] = int(log[0])
            sp = int(log[3])
            spt = int(log[4])
            info["avail_spare"] = sp if 0 <= sp <= 100 else None
            info["avail_spare_thresh"] = spt if 0 <= spt <= 100 else None
            pct_used = int(log[5])
            info["pct_used"] = pct_used
            info["health_pct"] = max(0, 100 - pct_used)
            dur = int.from_bytes(log[32:48], "little")
            duw = int.from_bytes(log[48:64], "little")
            info["tb_read"] = round((dur * 512000.0) / (1000.0 ** 4), 7)
            info["tb_written"] = round((duw * 512000.0) / (1000.0 ** 4), 7)
            info["power_cycles"] = min(int.from_bytes(log[112:128], "little"), 10**12)
            info["power_on_hours"] = min(int.from_bytes(log[128:144], "little"), 10**9)
            info["unsafe_shutdowns"] = min(int.from_bytes(log[144:160], "little"), 10**12)
            info["media_errors"] = min(int.from_bytes(log[160:176], "little"), 10**12)
        if len(log) >= 192 and info.get("error_log_entries") is None:
            info["error_log_entries"] = min(int.from_bytes(log[176:192], "little"), 10**12)

        sensors: List[int] = []
        comp_k = struct.unpack_from("<H", log, 1)[0]
        comp_c = _normalize_temp_c(comp_k - 273, allow_kelvin=False) if comp_k > 0 else None
        if comp_c is not None:
            sensors.append(comp_c)
        if len(log) >= 216:
            for s_i in range(8):
                sk = struct.unpack_from("<H", log, 200 + s_i * 2)[0]
                if sk > 0:
                    sc = _normalize_temp_c(sk - 273, allow_kelvin=False)
                    if sc is not None:
                        sensors.append(sc)
        if sensors and info["temp_c"] is None:
            info["temp_c"] = sensors[0]
            info["sensors_c"] = sensors
            info["temp_source"] = "nvme_log02"
        if diag is not None:
            diag.append(f"NVMeLog02(pid={pid},sub={subval:#x}): ok (temp={info['temp_c']}, health={info['health_pct']}%, used={info['pct_used']}%, spare={info['avail_spare']}%, read={info['tb_read']}TB, write={info['tb_written']}TB)")
        if got_any and info["temp_c"] is not None and info["pct_used"] is not None:
            break
        if got_any and info["pct_used"] is not None and len(sensors) == 0:
            continue


def _query_nvme_identify_temp_limits(h_dev: int, info: Dict[str, Any]) -> None:
    if info["warn_temp_c"] is not None and info["crit_temp_c"] is not None:
        return
    total = 8 + 40 + 4096
    for pid in (49, 50):
        buf = ctypes.create_string_buffer(total)
        struct.pack_into("<IIIIIIIIIIII", buf, 0, pid, 0, 3, 1, 1, 0, 40, 4096, 0, 0, 0, 0)
        ret = wt.DWORD(0)
        if not kernel32.DeviceIoControl(
            h_dev, IOCTL_STORAGE_QUERY_PROPERTY, buf, total, buf, total, ctypes.byref(ret), None
        ):
            continue
        if ret.value < 8 + 40 + 270:
            continue
        if struct.unpack_from('<II',buf.raw,8)!=(3,1):continue
        p_off, p_len = struct.unpack_from("<II", buf.raw, 8 + 16)
        start = 8 + p_off
        if p_off < 40 or p_len < 270 or start + 270 > ret.value:
            continue
        id_ctrl = buf.raw[start : min(ret.value, start + p_len)]
        if len(id_ctrl) < 270:
            continue
        wctemp, cctemp = struct.unpack_from("<HH", id_ctrl, 266)
        wc = _normalize_limit_c(wctemp - 273, allow_kelvin=False) if wctemp > 0 else None
        cc = _normalize_limit_c(cctemp - 273, allow_kelvin=False) if cctemp > 0 else None
        if info["warn_temp_c"] is None and wc is not None:
            info["warn_temp_c"] = wc
            if info["max_temp_c"] is None:
                info["max_temp_c"] = wc
        if info["crit_temp_c"] is None and cc is not None:
            info["crit_temp_c"] = cc
            if info["max_temp_c"] is None:
                info["max_temp_c"] = cc
        if info["warn_temp_c"] is not None or info["crit_temp_c"] is not None:
            break


def _query_wmi_temp_cached(
    phys_num: int, diag: Optional[List[str]] = None, device_key=None
) -> Tuple[Optional[int], Optional[int]]:
    from app.backup.windows import _system_env132, system32_113
    now = time.monotonic()
    with _WMI_TEMP_LOCK:
        cached = _WMI_TEMP_CACHE.get(phys_num)
        if cached and (len(cached)<4 or cached[3]!=device_key):cached=None
        if diag is None and cached is not None and now < cached[0]:
            return (cached[1], cached[2])
    temp_c: Optional[int] = None
    max_c: Optional[int] = None
    try:
        ps_cmd = (
            f"$rc = Get-Disk -Number {int(phys_num)} -ErrorAction SilentlyContinue "
            "| Get-StorageReliabilityCounter -ErrorAction SilentlyContinue; "
            "if ($rc -and $null -ne $rc.Temperature) { Write-Output \"$($rc.Temperature),$($rc.TemperatureMax)\" }"
        )
        ps_exe = os.path.join(system32_113(), "WindowsPowerShell", "v1.0", "powershell.exe")
        kw: Dict[str, Any] = {
            "capture_output": True, "text": True, "errors": "replace",
            "stdin": subprocess.DEVNULL, "timeout": 6.0,
        }
        if os.name == "nt":
            kw["creationflags"] = CREATE_NO_WINDOW
        proc = subprocess.run([ps_exe, "-NoProfile", "-NonInteractive", "-Command", ps_cmd], env=_system_env132(), **kw)
        if type(proc.returncode) is int and proc.returncode:raise OSError("Storage reliability query failed: "+str(proc.stderr or "")[:256])
        out = (proc.stdout or "").strip()
        if out and "," in out:
            t_s, m_s = out.splitlines()[0].split(",", 1)
            try:
                temp_c = _normalize_temp_c(int(t_s.strip()), allow_kelvin=False)
            except ValueError:
                pass
            try:
                max_c = _normalize_limit_c(int(m_s.strip()), allow_kelvin=False)
            except ValueError:
                pass
        if diag is not None:
            diag.append(f"WMI_Reliability: temp={temp_c}, max={max_c}, rc={proc.returncode}")
    except Exception as e:
        if diag is not None:
            diag.append(f"WMI_Reliability: err ({e})")
    ttl = 12.0 if temp_c is not None else 30.0
    with _WMI_TEMP_LOCK:
        _WMI_TEMP_CACHE[phys_num] = (now + ttl, temp_c, max_c, device_key)
    return (temp_c, max_c)


_ata_retry={}
_ata_retry_lock=threading.Lock()

def _device_key132(info):
    return tuple(info.get(k) for k in ('bus_type','model','serial','firmware','media_type','total_gb','drive_type','volume_serial132'))

def _ata_deferred(info):
    # Back off optional missing attributes only. Never supply cached temperatures.
    if info.get('temp_c') is None or info.get('phys_num') is None:return False
    key=_device_key132(info)
    with _ata_retry_lock:
        prev,until,uncertain=_ata_retry.get(info['phys_num'],(None,0,False))
    deferred=key==prev and time.monotonic()<until
    if deferred and uncertain and info.get('media_type')!='HDD':info['wear_uncertain']=True
    return deferred

def ata_incomplete(info):
    return info.get('drive_type',DRIVE_FIXED)==DRIVE_FIXED and info.get('bus_type') in ('SATA','ATA','USB','SAS') and (
        info.get('media_errors') is None or
        (info.get('media_type')=='SSD' and info.get('health_pct') is None and info.get('pct_used') is None))

def _query_ioctl_props(
    h_dev: int,
    info: Dict[str, Any],
    phys_num: Optional[int] = None,
    diag: Optional[List[str]] = None,
) -> None:
    if info.get('trim') is None:
        query=STORAGE_PROPERTY_QUERY(8,0)
        trim=ctypes.create_string_buffer(32)
        count=wt.DWORD()
        if kernel32.DeviceIoControl(h_dev,IOCTL_STORAGE_QUERY_PROPERTY,ctypes.byref(query),ctypes.sizeof(query),
                                    trim,len(trim),ctypes.byref(count),None) and count.value>=9:
            info['trim']=bool(trim.raw[8])
    # 0 = StorageDeviceProperty (model + BusType)
    if not info["model"] or not info["bus_type"]:
        q_dev = STORAGE_PROPERTY_QUERY(0, 0)
        buf = ctypes.create_string_buffer(1024)
        ret = wt.DWORD(0)
        if kernel32.DeviceIoControl(
            h_dev, IOCTL_STORAGE_QUERY_PROPERTY,
            ctypes.byref(q_dev), ctypes.sizeof(q_dev),
            buf, len(buf), ctypes.byref(ret), None,
        ) and ret.value >= 32:
            raw = buf.raw[:ret.value]
            ser=_read_cstr_at(raw,struct.unpack_from('<I',raw,24)[0])[:128]
            if ser and not info.get('serial'):
                info['serial']=ser
            if not info["model"]:
                vendor_off, product_off = struct.unpack_from("<II", raw, 12)
                if len(raw)>=24:info['firmware']=_read_cstr_at(raw,struct.unpack_from('<I',raw,20)[0])
                vendor = _read_cstr_at(raw, vendor_off)
                product = _read_cstr_at(raw, product_off)
                if vendor and product and vendor.lower() not in product.lower():
                    info["model"] = f"{vendor} {product}".strip()
                else:
                    info["model"] = (product or vendor).strip()
            if not info["bus_type"]:
                bus_id = struct.unpack_from("<I", raw, 28)[0]
                if bus_id in STORAGE_BUS_TYPE_MAP:
                    info["bus_type"] = STORAGE_BUS_TYPE_MAP[bus_id]

    # 6 = StorageAccessAlignmentProperty (4Kn / 512e / 512n + alignment offset)
    if not info["sector_fmt"]:
        q_al = STORAGE_PROPERTY_QUERY(6, 0)
        abuf = ctypes.create_string_buffer(128)
        ret_a = wt.DWORD(0)
        if kernel32.DeviceIoControl(
            h_dev, IOCTL_STORAGE_QUERY_PROPERTY,
            ctypes.byref(q_al), ctypes.sizeof(q_al),
            abuf, len(abuf), ctypes.byref(ret_a), None,
        ) and ret_a.value >= 28:
            _ver, _sz, _bcl, _oca, bls, bps, osa = struct.unpack_from("<7I", abuf.raw, 0)
            if bls > 0 and bps > 0:
                info["logical_sector_b"] = int(bls)
                info["physical_sector_b"] = int(bps)
                info["sector_offset_b"] = int(osa)
                info["aligned"] = (osa == 0)
                if bls == 4096 and bps == 4096:
                    info["sector_fmt"] = "4Kn"
                elif bls == 512 and bps == 4096:
                    info["sector_fmt"] = "512e"
                elif bls == 512 and bps == 512:
                    info["sector_fmt"] = "512n"
                else:
                    info["sector_fmt"] = f"{bls}/{bps}"

    # 7 = StorageDeviceSeekPenaltyProperty (SSD vs rotational HDD detection)
    if info["incurs_seek_penalty"] is None:
        q_sp = STORAGE_PROPERTY_QUERY(7, 0)
        sp_buf = ctypes.create_string_buffer(32)
        ret_sp = wt.DWORD(0)
        ok_sp = kernel32.DeviceIoControl(
            h_dev, IOCTL_STORAGE_QUERY_PROPERTY,
            ctypes.byref(q_sp), ctypes.sizeof(q_sp),
            sp_buf, len(sp_buf), ctypes.byref(ret_sp), None,
        )
        if ok_sp and ret_sp.value >= 9:
            sp_flag = bool(sp_buf.raw[8])
            info["incurs_seek_penalty"] = sp_flag
            info["media_type"] = "HDD" if sp_flag else "SSD"
            if diag is not None:
                diag.append(f"SeekPenalty(7): {info['media_type']} (raw={sp_buf.raw[8]})")
        elif diag is not None:
            diag.append(f"SeekPenalty(7): fail (WinError {ctypes.get_last_error()})")

    # Stage 1: 52 = StorageDeviceTemperatureProperty, 51 = StorageAdapterTemperatureProperty
    if info["temp_c"] is None or diag is not None:
        for prop_id in (52, 51):
            q_tmp = STORAGE_PROPERTY_QUERY(prop_id, 0)
            tbuf = ctypes.create_string_buffer(512)
            ret2 = wt.DWORD(0)
            ok_t = kernel32.DeviceIoControl(
                h_dev, IOCTL_STORAGE_QUERY_PROPERTY,
                ctypes.byref(q_tmp), ctypes.sizeof(q_tmp),
                tbuf, len(tbuf), ctypes.byref(ret2), None,
            )
            err_t = ctypes.get_last_error() if not ok_t else 0
            if ok_t and ret2.value >= 24:
                raw_t = tbuf.raw[:ret2.value]
                crit_t, warn_t, info_cnt = struct.unpack_from("<hhH", raw_t, 8)
                if info["warn_temp_c"] is None:
                    wn = _normalize_limit_c(warn_t)
                    if wn is not None:
                        info["warn_temp_c"] = wn
                        info["max_temp_c"] = wn
                if info["crit_temp_c"] is None:
                    cr = _normalize_limit_c(crit_t)
                    if cr is not None:
                        info["crit_temp_c"] = cr
                        if info["max_temp_c"] is None:
                            info["max_temp_c"] = cr
                sensors: List[int] = []
                if ret2.value >= 40:
                    max_sensors = min(int(info_cnt), (len(raw_t) - 24) // 16, 16)
                    for s_i in range(max_sensors):
                        _idx, cur_t = struct.unpack_from("<Hh", raw_t, 24 + s_i * 16)
                        nc = _normalize_temp_c(cur_t)
                        if nc is not None:
                            sensors.append(nc)
                if diag is not None:
                    diag.append(f"TempProp({prop_id}): ok (ret={ret2.value}, cnt={info_cnt}, sensors={sensors})")
                if sensors and info["temp_c"] is None:
                    info["temp_c"] = sensors[0]
                    info["sensors_c"] = sensors
                    info["temp_source"] = "ioctl_temp"
                    if diag is None:
                        break
            elif diag is not None:
                diag.append(f"TempProp({prop_id}): fail (WinError {err_t}, ret={ret2.value})")

    # Stage 2: NVMe SMART/Health Log Page 0x02 (strictly NVMe/NVMe-oF so USB/SD/VirtIO aren't hammered)
    bus = info["bus_type"]
    if bus in ("NVMe", "NVMe-oF"):
        if info["temp_c"] is None or info["pct_used"] is None or diag is not None:
            _query_nvme_smart_log02(h_dev, info, diag=diag)
        if info["warn_temp_c"] is None or info["crit_temp_c"] is None:
            _query_nvme_identify_temp_limits(h_dev, info)

    # Clear speculative SATA Attr 231 if a later handle proves the device is actually an HDD
    if info.get("media_type")=="HDD":info.pop("wear_uncertain",None)
    if info.get("media_type") == "HDD" and info.get("pct_used") is None and info.get("health_pct") is not None:
        info["health_pct"] = None

    if info.get('drive_type',DRIVE_FIXED)!=DRIVE_FIXED:return
    if diag is None and _ata_deferred(info):return
    # Stage 3: SATA / ATA SMART (never send ATA opcodes to ATAPI/RAID/unknown/NVMe)
    if bus in ("SATA", "ATA") and (info["temp_c"] is None or diag is not None or ata_incomplete(info)):
        _query_ata_smart_rcv(h_dev, phys_num, info, diag=diag)
        if info["temp_c"] is None or diag is not None or ata_incomplete(info):
            _query_ata_pass_through(h_dev, info, diag=diag)

    # Stage 4: T10 SAT-16 (0x85) only for fixed USB/SAS bridges (skip removable flash sticks/card readers)
    if bus in ("USB", "SAS") and info.get("drive_type", DRIVE_FIXED) == DRIVE_FIXED and (info["temp_c"] is None or diag is not None or ata_incomplete(info)):
        _query_sat16_smart(h_dev, info, diag=diag)


def query_drive_telemetry(
    drive_letter: str,
    pcie_map: Optional[Dict[int, Dict[str, Optional[int]]]] = None,
    collect_diag: bool = False,
) -> Dict[str, Any]:
    d_root = drive_letter.rstrip("\\") + "\\"
    d_dev = d_root.rstrip("\\")
    diag_lines: Optional[List[str]] = [] if collect_diag else None
    info: Dict[str, Any] = {
        "drive": d_root,
        "model": "",
        "bus_type": "",
        "media_type": "",
        "incurs_seek_penalty": None,
        "phys_num": None,
        "pcie_cur_gen": None,
        "pcie_cur_width": None,
        "pcie_max_gen": None,
        "pcie_max_width": None,
        "logical_sector_b": None,
        "physical_sector_b": None,
        "sector_offset_b": None,
        "sector_fmt": "",
        "aligned": None,
        "temp_c": None,
        "temp_source": "",
        "warn_temp_c": None,
        "crit_temp_c": None,
        "max_temp_c": None,
        "sensors_c": [],
        "crit_warning": None,
        "avail_spare": None,
        "avail_spare_thresh": None,
        "pct_used": None,
        "health_pct": None,
        "tb_read": None,
        "tb_written": None,
        "power_cycles": None,
        "power_on_hours": None,
        "unsafe_shutdowns": None,
        "media_errors": None,
        "error_log_entries": None,
        "fs_type": "",
        "drive_type": DRIVE_FIXED,
        "is_ready": True,
        "is_locked": False,
        "total_gb": 0.0,
        "free_gb": 0.0,
        "used_gb": 0.0,
        "used_pct": 0.0,
    }
    try:
        usage = shutil.disk_usage(d_root)
        info["total_gb"] = round(usage.total / (1024 ** 3), 1)
        info["free_gb"] = round(usage.free / (1024 ** 3), 1)
        info["used_gb"] = round(usage.used / (1024 ** 3), 1)
        info["used_pct"] = round((usage.used / max(1, usage.total)) * 100.0, 1)
    except OSError:
        pass

    if kernel32 is None:
        return info

    if kernel32 is not None:
        info["drive_type"] = int(kernel32.GetDriveTypeW(d_root))
        fs_buf = ctypes.create_unicode_buffer(64)
        ctypes.set_last_error(0)
        serial132=wt.DWORD()
        if kernel32.GetVolumeInformationW(d_root, None, 0, ctypes.byref(serial132), None, None, fs_buf, 64):
            info['volume_serial132']=serial132.value
            info["fs_type"] = fs_buf.value
            info["is_ready"] = True
        else:
            ev_fs = ctypes.get_last_error()
            info["is_ready"] = False
            if volume_locked_error(ev_fs):
                info["is_locked"] = True

    phys_num = get_physical_drive_number(d_root)
    info["phys_num"] = phys_num
    if collect_diag:
        with _ata_retry_lock:_ata_retry.pop(phys_num,None)

    candidates: List[Tuple[str, int]] = [(f"\\\\.\\{d_dev}", 0), (f"\\\\.\\{d_dev}", GENERIC_READ)]
    if phys_num is not None:
        candidates.append((f"\\\\.\\PhysicalDrive{phys_num}", 0))
        candidates.append((f"\\\\.\\PhysicalDrive{phys_num}", GENERIC_READ))
        if info["drive_type"]==DRIVE_FIXED and is_admin():
            candidates.append((f"\\\\.\\PhysicalDrive{phys_num}", GENERIC_READ | GENERIC_WRITE))

    for dev_path, access in candidates:
        if access == (GENERIC_READ | GENERIC_WRITE) and not collect_diag and _ata_deferred(info):continue
        if access == (GENERIC_READ | GENERIC_WRITE) and ((info["temp_c"] is not None and not ata_incomplete(info)) or info["bus_type"] not in ("SATA", "ATA", "USB", "SAS")):
            continue
        if not collect_diag and not ata_incomplete(info) and info["model"] and info["bus_type"] and info["sector_fmt"] and info["media_type"] and info["temp_c"] is not None:
            if info["bus_type"] not in ("NVMe", "NVMe-oF") or info["pct_used"] is not None:
                break
        h = kernel32.CreateFileW(
            dev_path, access, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None
        )
        if not is_valid_handle(h):
            if diag_lines is not None:
                diag_lines.append(f"OPEN {dev_path} (acc={access:#x}): fail (WinError {ctypes.get_last_error()})")
            continue
        if diag_lines is not None:
            diag_lines.append(f"OPEN {dev_path} (acc={access:#x}): ok")
        try:
            _query_ioctl_props(h, info, phys_num=phys_num, diag=diag_lines)
        except Exception as e:
            if diag_lines is not None:
                diag_lines.append(f"IOCTL exception: {e}")
        finally:
            kernel32.CloseHandle(h)
        # Explicit diagnostics visit the remaining compatible handles as well.

    if phys_num is not None and info['drive_type']==DRIVE_FIXED and not _ata_deferred(info):
        with _ata_retry_lock:
            if ata_incomplete(info) and info.get('temp_c') is not None:
                key=_device_key132(info)
                _ata_retry[phys_num]=(key,time.monotonic()+120,bool(info.get('wear_uncertain')))
            else:_ata_retry.pop(phys_num,None)
    # Stage 5: Admin-only cached WMI fallback (Intel VMD / AMD RAID / proprietary vendor stacks)
    if (info["temp_c"] is None or collect_diag) and phys_num is not None and is_admin():
        w_t, w_m = _query_wmi_temp_cached(phys_num,diag=diag_lines,device_key=_device_key132(info))
        if info["temp_c"] is None and w_t is not None:
            info["temp_c"] = w_t
            info["sensors_c"] = [w_t]
            info["temp_source"] = "wmi"
        if w_m is not None and info["max_temp_c"] is None:
            info["max_temp_c"] = w_m

    # Attach PCIe Gen link speed only for NVMe drives
    if pcie_map is not None and phys_num is not None and info["bus_type"] == "NVMe":
        pm = pcie_map.get(phys_num)
        if pm:
            info["pcie_cur_gen"] = pm.get("cur_gen")
            info["pcie_cur_width"] = pm.get("cur_width")
            info["pcie_max_gen"] = pm.get("max_gen")
            info["pcie_max_width"] = pm.get("max_width")

    if diag_lines is not None:
        info["diag_probes"] = diag_lines
    return info

_DISK_MUTEX_LOCK = threading.Lock()
_HELD_DISK_MUTEXES: Set[int] = set()
