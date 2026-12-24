#!/usr/bin/env python3
# SSD Gentle Refresh v13.0.1 WebView
# Auditovany Win32 engine z v8.6 + fronta DRY-RUN -> APPLY (perzistentni JSON + interaktivni tabulka + razeni)
# + tepelna pojistka NVMe + zamek fyzickeho disku (Win32 mutex) + porovnani dvou DRY-RUN CSV
# + zoom v grafu & klik -> Pruzkumnik + profily/config.json + Auto-TRIM + navrh prahu + teploty & 4Kn/512e.

import atexit
import codecs
from collections import deque
from contextlib import contextmanager
import re
import uuid
import base64
import csv
import ctypes
from ctypes import wintypes as wt
import datetime
import hashlib
import heapq
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

VERSION = "13.0.1 WebView"
ICON_FILENAME = "ssd_felcar.ico"
MAX_GRAPH_POINTS = 4000
MAX_GRAPH_ERRORS = 1000
MAX_BLOCK_MB = 256
MAX_UI_LOG_BUFFER = 4000

# ======================================================================================
# Win32 konstanty a API (kernel32.dll + advapi32.dll + user32.dll + dwmapi.dll)
# ======================================================================================

if os.name == "nt":
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    try:
        dwmapi = ctypes.WinDLL("dwmapi", use_last_error=True)
    except OSError:
        dwmapi = None
else:
    kernel32 = None
    advapi32 = None
    user32 = None
    dwmapi = None

INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
INVALID_FILE_ATTRIBUTES = 0xFFFFFFFF

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_READ_ATTRIBUTES = 0x00000080
FILE_WRITE_ATTRIBUTES = 0x00000100
SYNCHRONIZE = 0x00100000
DELETE = 0x00010000
FileDispositionInfo = 4

FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
FILE_SHARE_DELETE = 0x00000004

CREATE_NEW = 1
CREATE_ALWAYS = 2
OPEN_EXISTING = 3

FILE_ATTRIBUTE_READONLY = 0x00000001
FILE_ATTRIBUTE_HIDDEN = 0x00000002
FILE_ATTRIBUTE_SYSTEM = 0x00000004
FILE_ATTRIBUTE_ARCHIVE = 0x00000020
FILE_ATTRIBUTE_NORMAL = 0x00000080
FILE_ATTRIBUTE_TEMPORARY = 0x00000100
FILE_ATTRIBUTE_SPARSE_FILE = 0x00000200
FILE_ATTRIBUTE_REPARSE_POINT = 0x00000400
FILE_ATTRIBUTE_COMPRESSED = 0x00000800
FILE_ATTRIBUTE_OFFLINE = 0x00001000
FILE_ATTRIBUTE_NOT_CONTENT_INDEXED = 0x00002000
FILE_ATTRIBUTE_ENCRYPTED = 0x00004000
FILE_ATTRIBUTE_INTEGRITY_STREAM = 0x00008000
FILE_ATTRIBUTE_NO_SCRUB_DATA = 0x00020000
FILE_ATTRIBUTE_RECALL_ON_OPEN = 0x00040000
FILE_ATTRIBUTE_PINNED = 0x00080000
FILE_ATTRIBUTE_UNPINNED = 0x00100000
FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS = 0x00400000

CLOUD_FILE_MASK = (
    FILE_ATTRIBUTE_RECALL_ON_OPEN
    | FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS
)
UNSUPPORTED_ATTR_MASK = (
    FILE_ATTRIBUTE_SPARSE_FILE
    | FILE_ATTRIBUTE_COMPRESSED
    | FILE_ATTRIBUTE_ENCRYPTED
    | FILE_ATTRIBUTE_INTEGRITY_STREAM
)
RESTORABLE_ATTR_MASK = (
    FILE_ATTRIBUTE_READONLY
    | FILE_ATTRIBUTE_HIDDEN
    | FILE_ATTRIBUTE_SYSTEM
    | FILE_ATTRIBUTE_ARCHIVE
)
PRESERVED_EXTRA_ATTR_MASK = (
    FILE_ATTRIBUTE_TEMPORARY
    | FILE_ATTRIBUTE_NOT_CONTENT_INDEXED
    | FILE_ATTRIBUTE_NO_SCRUB_DATA
    | FILE_ATTRIBUTE_PINNED
    | FILE_ATTRIBUTE_UNPINNED
)

IO_REPARSE_TAG_SYMLINK = 0xA000000C
IO_REPARSE_TAG_MOUNT_POINT = 0xA0000003
IO_REPARSE_TAG_CLOUD = 0x9000001A
IO_REPARSE_TAG_CLOUD_MASK = 0x0000F000

FILE_FLAG_WRITE_THROUGH = 0x80000000
FILE_FLAG_NO_BUFFERING = 0x20000000
FILE_FLAG_SEQUENTIAL_SCAN = 0x08000000
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_FLAG_OPEN_NO_RECALL = 0x00100000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000

FILE_BEGIN = 0

# NTFS Defragmentation API & Storage Telemetry IOCTLs
FSCTL_GET_VOLUME_BITMAP = 0x0009006F
FSCTL_GET_RETRIEVAL_POINTERS = 0x00090073
FSCTL_MOVE_FILE = 0x00090074
IOCTL_STORAGE_QUERY_PROPERTY = 0x002D1400
IOCTL_STORAGE_GET_DEVICE_NUMBER = 0x002D1080
SMART_RCV_DRIVE_DATA = 0x0007C088
IOCTL_ATA_PASS_THROUGH = 0x0004D02C
IOCTL_SCSI_PASS_THROUGH = 0x0004D004
ATA_FLAGS_DATA_IN = 0x0002
SCSI_IOCTL_DATA_IN = 1

ERROR_ACCESS_DENIED = 5
ERROR_SHARING_VIOLATION = 32
ERROR_LOCK_VIOLATION = 33
ERROR_HANDLE_EOF = 38
ERROR_INVALID_PARAMETER = 87
ERROR_HANDLE_DISK_FULL = 39
ERROR_DISK_FULL = 112
ERROR_FILE_NOT_FOUND = 2
ERROR_PATH_NOT_FOUND = 3
ERROR_INVALID_FUNCTION = 1
ERROR_NOT_SUPPORTED = 50
IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS = 0x00560000
SEM_FAILCRITICALERRORS = 0x0001
SEM_NOOPENFILEERRORBOX = 0x8000
ERROR_INVALID_NAME = 123
ERROR_FILE_EXISTS = 80
ERROR_ALREADY_EXISTS = 183
WAIT_OBJECT_0 = 0x00000000
WAIT_ABANDONED = 0x00000080
WAIT_TIMEOUT = 0x00000102
ERROR_FILENAME_EXCED_RANGE = 206
ERROR_MORE_DATA = 234
ERROR_UNABLE_TO_REMOVE_REPLACED = 1175
ERROR_UNABLE_TO_MOVE_REPLACEMENT = 1176
ERROR_UNABLE_TO_MOVE_REPLACEMENT_2 = 1177

TOKEN_ADJUST_PRIVILEGES = 0x0020
TOKEN_QUERY = 0x0008
SE_PRIVILEGE_ENABLED = 0x00000002

MEM_COMMIT = 0x00001000
MEM_RESERVE = 0x00002000
MEM_RELEASE = 0x00008000
PAGE_READWRITE = 0x04

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001

DRIVE_REMOVABLE = 2
DRIVE_FIXED = 3
CREATE_NO_WINDOW = 0x08000000

WAIT_OBJECT_0 = 0x00000000
WAIT_ABANDONED = 0x00000080
WAIT_TIMEOUT = 0x00000102

THERMAL_DEFAULT_MAX_C = 70
THERMAL_HYSTERESIS_C = 10
THERMAL_CHECK_INTERVAL_S = 10.0
THERMAL_POLL_SLEEP_S = 3.0

DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWA_CAPTION_COLOR = 35
DWMWA_TEXT_COLOR = 36

ALWAYS_SKIP_DIR_NAMES = {
    "system volume information",
    "$recycle.bin",
}

NON_SYSTEM_SKIP_DIR_NAMES = {
    "windows",
    "windowsapps",
    "recovery",
    "config.msi",
    "msocache",
    "perflogs",
}

SKIP_FILE_NAMES = {
    "pagefile.sys",
    "hiberfil.sys",
    "swapfile.sys",
    "dumpstack.log.tmp",
    "dumpstack.log",
}

SYSTEM_DRIVE_PREFIX = ((os.environ.get("SystemDrive") or "C:").rstrip("\\") + "\\").lower()
SYSTEM_MOVE_PATH_PREFIXES = (
    SYSTEM_DRIVE_PREFIX + "windows\\",
    SYSTEM_DRIVE_PREFIX + "windowsapps\\",
    SYSTEM_DRIVE_PREFIX + "program files\\",
    SYSTEM_DRIVE_PREFIX + "program files (x86)\\",
    SYSTEM_DRIVE_PREFIX + "programdata\\",
)

COOLDOWN_BYTES = 32 * 1024 * 1024 * 1024  # 32 GiB
COOLDOWN_SECONDS = 10
FREE_SPACE_RESERVE = 512 * 1024 * 1024    # 512 MiB
MIN_P5_BLOCK_BYTES = 4 * 1024 * 1024      # 4 MiB
BITMAP_WINDOW_BYTES = 4 * 1024 * 1024     # 4 MiB = 33.5M clusteru (~128 GiB pri 4 KiB clusteru)

SUPPORTED_LANGS = ("cs", "en")
DEFAULT_LANG = "cs"


def normalize_lang(raw: Any) -> str:
    s = str(raw or "").strip().lower()
    return "en" if s.startswith("en") else "cs"


def _tr(lang: str, cs: str, en: str) -> str:
    return en if lang == "en" else cs


METHOD_LABELS_I18N = {
    "cs": {
        "replace": "v1 Bezpečný přepis (kopie + SHA-256 — hry/data)",
        "hybrid": "v2 Systémový hybrid (Windows/WinSxS/zamčené přes Move, zbytek v1)",
        "move": "v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše — bez .tmp)",
        "safe": "v4 System Safe (pro C:\\ — jen Move + SHA-256 + SMART + výluky)",
    },
    "en": {
        "replace": "v1 Safe Replace (temp copy + SHA-256 — games/data)",
        "hybrid": "v2 System Hybrid (Windows/WinSxS/locked via Move, rest via v1)",
        "move": "v3 Pure NTFS Move (FSCTL_MOVE_FILE for all — no .tmp)",
        "safe": "v4 System Safe (for C:\\ — Move only + SHA-256 + SMART + exclusions)",
    },
}
METHOD_LABELS = METHOD_LABELS_I18N["cs"]


class FILETIME(ctypes.Structure):
    _fields_ = [
        ("dwLowDateTime", wt.DWORD),
        ("dwHighDateTime", wt.DWORD),
    ]


class BY_HANDLE_FILE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("dwFileAttributes", wt.DWORD),
        ("ftCreationTime", FILETIME),
        ("ftLastAccessTime", FILETIME),
        ("ftLastWriteTime", FILETIME),
        ("dwVolumeSerialNumber", wt.DWORD),
        ("nFileSizeHigh", wt.DWORD),
        ("nFileSizeLow", wt.DWORD),
        ("nNumberOfLinks", wt.DWORD),
        ("nFileIndexHigh", wt.DWORD),
        ("nFileIndexLow", wt.DWORD),
    ]


class FILE_DISPOSITION_INFO(ctypes.Structure):
    _fields_ = [
        ("DeleteFile", ctypes.c_ubyte),
    ]


class LUID(ctypes.Structure):
    _fields_ = [
        ("LowPart", wt.DWORD),
        ("HighPart", wt.LONG),
    ]


class LUID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Luid", LUID),
        ("Attributes", wt.DWORD),
    ]


class TOKEN_PRIVILEGES(ctypes.Structure):
    _fields_ = [
        ("PrivilegeCount", wt.DWORD),
        ("Privileges", LUID_AND_ATTRIBUTES * 1),
    ]


class MOVE_FILE_DATA(ctypes.Structure):
    _fields_ = [
        ("FileHandle", wt.HANDLE),
        ("StartingVcn", ctypes.c_int64),
        ("StartingLcn", ctypes.c_int64),
        ("ClusterCount", wt.DWORD),
    ]


class STORAGE_DEVICE_NUMBER(ctypes.Structure):
    _fields_ = [
        ("DeviceType", wt.DWORD),
        ("DeviceNumber", wt.DWORD),
        ("PartitionNumber", wt.DWORD),
    ]


class STORAGE_PROPERTY_QUERY(ctypes.Structure):
    _fields_ = [
        ("PropertyId", wt.DWORD),
        ("QueryType", wt.DWORD),
        ("AdditionalParameters", ctypes.c_ubyte * 1),
    ]


if kernel32 is not None and advapi32 is not None:
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = wt.HANDLE

    kernel32.CreateFileW.argtypes = [
        wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE
    ]
    kernel32.CreateFileW.restype = wt.HANDLE

    kernel32.ReadFile.argtypes = [
        wt.HANDLE, wt.LPVOID, wt.DWORD, ctypes.POINTER(wt.DWORD), wt.LPVOID
    ]
    kernel32.ReadFile.restype = wt.BOOL

    kernel32.WriteFile.argtypes = [
        wt.HANDLE, wt.LPCVOID, wt.DWORD, ctypes.POINTER(wt.DWORD), wt.LPVOID
    ]
    kernel32.WriteFile.restype = wt.BOOL

    kernel32.SetFilePointerEx.argtypes = [
        wt.HANDLE, ctypes.c_int64, ctypes.POINTER(ctypes.c_int64), wt.DWORD
    ]
    kernel32.SetFilePointerEx.restype = wt.BOOL

    kernel32.SetEndOfFile.argtypes = [wt.HANDLE]
    kernel32.SetEndOfFile.restype = wt.BOOL

    kernel32.FlushFileBuffers.argtypes = [wt.HANDLE]
    kernel32.FlushFileBuffers.restype = wt.BOOL

    kernel32.CloseHandle.argtypes = [wt.HANDLE]
    kernel32.CloseHandle.restype = wt.BOOL

    kernel32.DeviceIoControl.argtypes = [
        wt.HANDLE, wt.DWORD, wt.LPVOID, wt.DWORD,
        wt.LPVOID, wt.DWORD, ctypes.POINTER(wt.DWORD), wt.LPVOID
    ]
    kernel32.DeviceIoControl.restype = wt.BOOL

    kernel32.GetDiskFreeSpaceW.argtypes = [
        wt.LPCWSTR,
        ctypes.POINTER(wt.DWORD),
        ctypes.POINTER(wt.DWORD),
        ctypes.POINTER(wt.DWORD),
        ctypes.POINTER(wt.DWORD),
    ]
    kernel32.GetDiskFreeSpaceW.restype = wt.BOOL

    kernel32.ReplaceFileW.argtypes = [
        wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, wt.LPVOID, wt.LPVOID
    ]
    kernel32.ReplaceFileW.restype = wt.BOOL

    kernel32.GetFileInformationByHandle.argtypes = [
        wt.HANDLE, ctypes.POINTER(BY_HANDLE_FILE_INFORMATION)
    ]
    kernel32.GetFileInformationByHandle.restype = wt.BOOL

    kernel32.SetFileInformationByHandle.argtypes = [
        wt.HANDLE, wt.INT, wt.LPVOID, wt.DWORD
    ]
    kernel32.SetFileInformationByHandle.restype = wt.BOOL

    kernel32.GetFileAttributesW.argtypes = [wt.LPCWSTR]
    kernel32.GetFileAttributesW.restype = wt.DWORD

    kernel32.SetFileAttributesW.argtypes = [wt.LPCWSTR, wt.DWORD]
    kernel32.SetFileAttributesW.restype = wt.BOOL

    kernel32.CreateMutexW.argtypes = [wt.LPVOID, wt.BOOL, wt.LPCWSTR]
    kernel32.CreateMutexW.restype = wt.HANDLE
    kernel32.OpenMutexW.argtypes = [wt.DWORD, wt.BOOL, wt.LPCWSTR]
    kernel32.OpenMutexW.restype = wt.HANDLE

    kernel32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
    kernel32.WaitForSingleObject.restype = wt.DWORD

    kernel32.ReleaseMutex.argtypes = [wt.HANDLE]
    kernel32.ReleaseMutex.restype = wt.BOOL

    kernel32.GetFileTime.argtypes = [
        wt.HANDLE, ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME)
    ]
    kernel32.GetFileTime.restype = wt.BOOL

    kernel32.SetFileTime.argtypes = [
        wt.HANDLE, ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME)
    ]
    kernel32.SetFileTime.restype = wt.BOOL

    kernel32.VirtualAlloc.argtypes = [wt.LPVOID, ctypes.c_size_t, wt.DWORD, wt.DWORD]
    kernel32.VirtualAlloc.restype = wt.LPVOID

    kernel32.VirtualFree.argtypes = [wt.LPVOID, ctypes.c_size_t, wt.DWORD]
    kernel32.VirtualFree.restype = wt.BOOL

    kernel32.GetLogicalDrives.argtypes = []
    kernel32.GetLogicalDrives.restype = wt.DWORD

    kernel32.GetDriveTypeW.argtypes = [wt.LPCWSTR]
    kernel32.GetDriveTypeW.restype = wt.UINT

    kernel32.GetOEMCP.argtypes = []
    kernel32.GetOEMCP.restype = wt.UINT

    kernel32.SetThreadExecutionState.argtypes = [wt.DWORD]
    kernel32.SetThreadExecutionState.restype = wt.DWORD

    kernel32.CreateMutexW.argtypes = [wt.LPVOID, wt.BOOL, wt.LPCWSTR]
    kernel32.CreateMutexW.restype = wt.HANDLE
    kernel32.OpenMutexW.argtypes = [wt.DWORD, wt.BOOL, wt.LPCWSTR]
    kernel32.OpenMutexW.restype = wt.HANDLE

    kernel32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
    kernel32.WaitForSingleObject.restype = wt.DWORD

    kernel32.ReleaseMutex.argtypes = [wt.HANDLE]
    kernel32.ReleaseMutex.restype = wt.BOOL

    advapi32.OpenProcessToken.argtypes = [wt.HANDLE, wt.DWORD, ctypes.POINTER(wt.HANDLE)]
    advapi32.OpenProcessToken.restype = wt.BOOL

    advapi32.LookupPrivilegeValueW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, ctypes.POINTER(LUID)]
    advapi32.LookupPrivilegeValueW.restype = wt.BOOL

    advapi32.AdjustTokenPrivileges.argtypes = [
        wt.HANDLE, wt.BOOL, ctypes.POINTER(TOKEN_PRIVILEGES), wt.DWORD, wt.LPVOID, wt.LPVOID
    ]
    advapi32.AdjustTokenPrivileges.restype = wt.BOOL

    if user32 is not None:
        user32.FindWindowW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
        user32.FindWindowW.restype = wt.HWND

        user32.LoadImageW.argtypes = [wt.HINSTANCE, wt.LPCWSTR, wt.UINT, ctypes.c_int, ctypes.c_int, wt.UINT]
        user32.LoadImageW.restype = wt.HANDLE

        user32.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
        user32.SendMessageW.restype = wt.LPARAM

        user32.SetWindowTextW.argtypes = [wt.HWND, wt.LPCWSTR]
        user32.SetWindowTextW.restype = wt.BOOL

        user32.OpenClipboard.argtypes = [wt.HWND]
        user32.OpenClipboard.restype = wt.BOOL

        user32.EmptyClipboard.argtypes = []
        user32.EmptyClipboard.restype = wt.BOOL

        user32.SetClipboardData.argtypes = [wt.UINT, wt.HANDLE]
        user32.SetClipboardData.restype = wt.HANDLE

        user32.CloseClipboard.argtypes = []
        user32.CloseClipboard.restype = wt.BOOL

        kernel32.GlobalAlloc.argtypes = [wt.UINT, ctypes.c_size_t]
        kernel32.GlobalAlloc.restype = wt.HANDLE

        kernel32.GlobalLock.argtypes = [wt.HANDLE]
        kernel32.GlobalLock.restype = ctypes.c_void_p

        kernel32.GlobalUnlock.argtypes = [wt.HANDLE]
        kernel32.GlobalUnlock.restype = wt.BOOL

        kernel32.GlobalFree.argtypes = [wt.HANDLE]
        kernel32.GlobalFree.restype = wt.HANDLE

        kernel32.SetErrorMode.argtypes = [wt.UINT]
        kernel32.SetErrorMode.restype = wt.UINT

        kernel32.GetVolumeInformationW.argtypes = [
            wt.LPCWSTR, wt.LPWSTR, wt.DWORD,
            ctypes.POINTER(wt.DWORD), ctypes.POINTER(wt.DWORD),
            ctypes.POINTER(wt.DWORD), wt.LPWSTR, wt.DWORD,
        ]
        kernel32.GetVolumeInformationW.restype = wt.BOOL

        kernel32.GetVolumePathNameW.argtypes = [wt.LPCWSTR, wt.LPWSTR, wt.DWORD]
        kernel32.GetVolumePathNameW.restype = wt.BOOL

        kernel32.GetVolumeNameForVolumeMountPointW.argtypes = [wt.LPCWSTR, wt.LPWSTR, wt.DWORD]
        kernel32.GetVolumeNameForVolumeMountPointW.restype = wt.BOOL

        kernel32.QueryDosDeviceW.argtypes = [wt.LPCWSTR, wt.LPWSTR, wt.DWORD]
        kernel32.QueryDosDeviceW.restype = wt.DWORD

        kernel32.GetFinalPathNameByHandleW.argtypes = [wt.HANDLE, wt.LPWSTR, wt.DWORD, wt.DWORD]
        kernel32.GetFinalPathNameByHandleW.restype = wt.DWORD

        kernel32.LocalFree.argtypes = [wt.HLOCAL]
        kernel32.LocalFree.restype = wt.HLOCAL

    if advapi32 is not None:
        advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [
            wt.LPCWSTR, wt.DWORD, ctypes.POINTER(wt.LPVOID), ctypes.POINTER(wt.ULONG)
        ]
        advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW.restype = wt.BOOL

    if user32 is not None:
        _WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
        user32.EnumWindows.argtypes = [_WNDENUMPROC, wt.LPARAM]
        user32.EnumWindows.restype = wt.BOOL
        user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
        user32.GetWindowThreadProcessId.restype = wt.DWORD
        user32.IsWindowVisible.argtypes = [wt.HWND]
        user32.IsWindowVisible.restype = wt.BOOL
        user32.MessageBoxW.argtypes = [wt.HWND, wt.LPCWSTR, wt.LPCWSTR, wt.UINT]
        user32.MessageBoxW.restype = ctypes.c_int
        user32.SystemParametersInfoW.argtypes = [wt.UINT, wt.UINT, wt.LPVOID, wt.UINT]
        user32.SystemParametersInfoW.restype = wt.BOOL

    if dwmapi is not None:
        dwmapi.DwmSetWindowAttribute.argtypes = [wt.HWND, wt.DWORD, wt.LPVOID, wt.DWORD]
        dwmapi.DwmSetWindowAttribute.restype = ctypes.c_long


class MoveSafetyStop(Exception):
    """Stop this volume without marking any unverified file as complete."""


class StopRequested(Exception):
    pass


class ImmovableFileError(Exception):
    pass


class SourceModifiedError(Exception):
    pass


class ReplaceConflictError(SourceModifiedError):
    """Replacement or recovery conflict. Keep all available copies for review."""


class InsufficientSpaceError(RuntimeError):
    pass


# ======================================================================================
# Win32 pomocne funkce, privilegia, telemetrie a DWM motiv
# ======================================================================================

class AlignedBuffer:
    def __init__(self, size: int):
        if size <= 0 or (size % 4096) != 0:
            raise ValueError(f"AlignedBuffer size must be a positive multiple of 4096 B, got {size}")
        self.size = size
        self.ptr = kernel32.VirtualAlloc(None, size, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE)
        if not self.ptr:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            self._arr = (ctypes.c_char * size).from_address(self.ptr)
            self._mv = memoryview(self._arr)
        except BaseException:
            kernel32.VirtualFree(self.ptr, 0, MEM_RELEASE)
            self.ptr = None
            raise

    def as_ctypes_view(self, length: int):
        if length < 0 or length > self.size:
            raise ValueError(f"AlignedBuffer view out of range: {length} / {self.size}")
        return self._mv[:length]

    def close(self):
        if getattr(self, "_mv", None) is not None:
            try:
                self._mv.release()
            except Exception:
                pass
            self._mv = None
        self._arr = None
        if self.ptr:
            kernel32.VirtualFree(self.ptr, 0, MEM_RELEASE)
            self.ptr = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def is_valid_handle(h) -> bool:
    return h not in (None, 0, INVALID_HANDLE_VALUE, -1)


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def enable_privileges(names: List[str]) -> Dict[str, bool]:
    results = {n: False for n in names}
    if kernel32 is None or advapi32 is None:
        return results
    h_token = wt.HANDLE()
    if not advapi32.OpenProcessToken(
        kernel32.GetCurrentProcess(), TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, ctypes.byref(h_token)
    ):
        return results

    try:
        for name in names:
            luid = LUID()
            if not advapi32.LookupPrivilegeValueW(None, name, ctypes.byref(luid)):
                continue
            tp = TOKEN_PRIVILEGES()
            tp.PrivilegeCount = 1
            tp.Privileges[0].Luid = luid
            tp.Privileges[0].Attributes = SE_PRIVILEGE_ENABLED
            ctypes.set_last_error(0)
            ok = advapi32.AdjustTokenPrivileges(h_token, False, ctypes.byref(tp), 0, None, None)
            err = ctypes.get_last_error()
            results[name] = bool(ok and err == 0)
    finally:
        kernel32.CloseHandle(h_token)
    return results


def set_prevent_sleep(prevent: bool) -> None:
    if kernel32 is None:
        return
    try:
        flags = (ES_CONTINUOUS | ES_SYSTEM_REQUIRED) if prevent else ES_CONTINUOUS
        kernel32.SetThreadExecutionState(flags)
    except Exception:
        pass


def get_app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_resource_path(filename: str) -> str:
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidate = os.path.join(meipass, filename)
        if os.path.exists(candidate):
            return candidate
    return os.path.join(get_app_dir(), filename)


def get_local_drive_letter(path: str) -> Optional[str]:
    if not path or not str(path).strip():
        return None
    drive, _ = os.path.splitdrive(os.path.abspath(str(path).strip()))
    if len(drive) == 2 and drive[1] == ":" and drive[0].isascii() and drive[0].isalpha():
        return drive.upper()
    return None


def _safe_finite_float(raw: Any, default: float = 0.0) -> float:
    try:
        v = float(raw)
        return v if math.isfinite(v) else default
    except (ValueError, TypeError):
        return default


def parse_float_field(raw: Any, lang: str = DEFAULT_LANG) -> float:
    val = float(str(raw).strip().replace(",", "."))
    if not math.isfinite(val):
        raise ValueError(_tr(lang, "Hodnota musí být konečné číslo.", "Value must be a finite number."))
    return val


def _win32_path_state(win_path: str) -> str:
    """Return 'exists', 'missing', or 'unknown' (never confuse AV/access errors with missing!)."""
    if kernel32 is None:
        return "exists" if os.path.exists(win_path) else "missing"
    attrs = kernel32.GetFileAttributesW(win_path)
    if attrs != INVALID_FILE_ATTRIBUTES:
        return "exists"
    err = ctypes.get_last_error()
    if err in (ERROR_FILE_NOT_FOUND, ERROR_PATH_NOT_FOUND):
        return "missing"
    return "unknown"


def restore_file_attrs_preserving_extra(win_path: str, orig_attrs: int) -> None:
    if kernel32 is None:
        return
    managed_mask = RESTORABLE_ATTR_MASK | PRESERVED_EXTRA_ATTR_MASK
    cur = kernel32.GetFileAttributesW(win_path)
    if cur != INVALID_FILE_ATTRIBUTES:
        desired = (cur & ~managed_mask) | (orig_attrs & managed_mask)
        if desired == 0:
            desired = FILE_ATTRIBUTE_NORMAL
        if desired != cur:
            if not kernel32.SetFileAttributesW(win_path, desired):
                raise ctypes.WinError(ctypes.get_last_error())
    else:
        restored = orig_attrs & managed_mask
        if restored:
            if not kernel32.SetFileAttributesW(win_path, restored):
                raise ctypes.WinError(ctypes.get_last_error())


def get_physical_drive_numbers(volume_path: str) -> List[int]:
    """Return sorted backing PhysicalDrive indices via GET_DEVICE_NUMBER or VOLUME_DISK_EXTENTS."""
    if kernel32 is None or not volume_path:
        return []
    dev = volume_path.rstrip("\\")
    if not dev.startswith("\\\\.\\") and not dev.startswith("\\\\?\\"):
        dev = f"\\\\.\\{dev}"
    h = kernel32.CreateFileW(
        dev, 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None
    )
    if not is_valid_handle(h):
        return []
    try:
        sdn = STORAGE_DEVICE_NUMBER()
        ret = wt.DWORD(0)
        ok = kernel32.DeviceIoControl(
            h, IOCTL_STORAGE_GET_DEVICE_NUMBER, None, 0,
            ctypes.byref(sdn), ctypes.sizeof(sdn), ctypes.byref(ret), None,
        )
        if ok and ret.value >= ctypes.sizeof(sdn) and sdn.DeviceType == 7 and sdn.DeviceNumber != 0xFFFFFFFF:
            return [int(sdn.DeviceNumber)]
        # Fallback for Storage Spaces / spanned / striped / RAID-5 dynamic volumes
        ext_buf = ctypes.create_string_buffer(8 + 64 * 24)
        ret_e = wt.DWORD(0)
        ok_e = kernel32.DeviceIoControl(
            h, IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS, None, 0,
            ext_buf, len(ext_buf), ctypes.byref(ret_e), None,
        )
        if ok_e and ret_e.value >= 32:
            cnt = struct.unpack_from("<I", ext_buf.raw, 0)[0]
            max_cnt = min(cnt, (ret_e.value - 8) // 24)
            nums = sorted({
                int(struct.unpack_from("<I", ext_buf.raw, 8 + i * 24)[0])
                for i in range(max_cnt)
            })
            return [n for n in nums if n != 0xFFFFFFFF]
        return []
    finally:
        kernel32.CloseHandle(h)


def get_physical_drive_number(drive_root: str) -> Optional[int]:
    nums = get_physical_drive_numbers(drive_root)
    return nums[0] if nums else None


def resolve_volume_info(path: str) -> Dict[str, Any]:
    """Resolve mount point / subst / real volume GUID / filesystem type / drive type safely."""
    out: Dict[str, Any] = {
        "real_root": "",
        "vol_guid": "",
        "fs_type": "",
        "vol_serial": None,
        "drive_type": 0,
        "is_subst": False,
        "is_locked": False,
        "is_ready": True,
        "usage_error": "",
        "final_path": path,
        "phys_nums": [],
    }
    if kernel32 is None or not path:
        return out
    clean = display_path(path)
    if re.match(r"^[A-Za-z]:$", clean):
        clean += "\\"
    # Detect subst drive via QueryDosDeviceW
    m_drv = re.match(r"^([A-Za-z]:)", clean)
    if m_drv:
        qbuf = ctypes.create_unicode_buffer(1024)
        if kernel32.QueryDosDeviceW(m_drv.group(1), qbuf, 1024) > 0:
            dos_tgt = qbuf.value
            if dos_tgt.startswith("\\??\\"):
                out["is_subst"] = True
                mapped = dos_tgt[4:]
                rest = clean[2:].lstrip("\\")
                clean = os.path.join(mapped, rest) if rest else mapped
    # Resolve final path if directory exists (handles junctions & mount points!)
    try:
        wpath = to_win32_path(clean)
        hf = kernel32.CreateFileW(
            wpath, 0, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
            None, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS, None,
        )
        if is_valid_handle(hf):
            try:
                fbuf = ctypes.create_unicode_buffer(1024)
                fl = kernel32.GetFinalPathNameByHandleW(hf, fbuf, 1024, 0)
                if 0 < fl < 1024:
                    out["final_path"] = display_path(fbuf.value)
            finally:
                kernel32.CloseHandle(hf)
    except Exception:
        pass
    # GetVolumePathNameW on final_path
    vbuf = ctypes.create_unicode_buffer(512)
    probe_p = out["final_path"] or clean
    if kernel32.GetVolumePathNameW(probe_p, vbuf, 512):
        out["real_root"] = vbuf.value
    elif m_drv and not out["is_subst"]:
        out["real_root"] = m_drv.group(1).upper() + "\\"
    if out["real_root"]:
        out["drive_type"] = int(kernel32.GetDriveTypeW(out["real_root"]))
        gbuf = ctypes.create_unicode_buffer(128)
        if kernel32.GetVolumeNameForVolumeMountPointW(out["real_root"], gbuf, 128):
            out["vol_guid"] = gbuf.value
        fs_buf = ctypes.create_unicode_buffer(64)
        serial = wt.DWORD(0)
        max_comp = wt.DWORD(0)
        flags = wt.DWORD(0)
        if kernel32.GetVolumeInformationW(
            out["real_root"], None, 0, ctypes.byref(serial),
            ctypes.byref(max_comp), ctypes.byref(flags), fs_buf, 64,
        ):
            out["fs_type"] = fs_buf.value
            out["vol_serial"] = int(serial.value)
            out["is_ready"] = True
        else:
            err = ctypes.get_last_error()
            out["is_ready"] = False
            out["usage_error"] = f"WinError {err}"
            if err in (ERROR_ACCESS_DENIED, 32, 33, -2144272384):
                out["is_locked"] = True
        vol_dev = out["vol_guid"].rstrip("\\") if out["vol_guid"] else out["real_root"].rstrip("\\")
        out["phys_nums"] = get_physical_drive_numbers(vol_dev)
    return out


STORAGE_BUS_TYPE_MAP = {
    1: "SCSI",
    2: "ATAPI",
    3: "ATA",
    7: "USB",
    8: "RAID",
    9: "iSCSI",
    10: "SAS",
    11: "SATA",
    12: "SD",
    13: "MMC",
    14: "Virt",
    15: "VHD",
    16: "Spaces",
    17: "NVMe",
    18: "SCM",
    19: "UFS",
    20: "NVMe-oF",
}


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
    if 0 <= raw_val <= 115:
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
    in_buf.bDriveNumber = 0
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
        if got_any and info["temp_c"] is not None:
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
    phys_num: int, diag: Optional[List[str]] = None
) -> Tuple[Optional[int], Optional[int]]:
    now = time.monotonic()
    with _WMI_TEMP_LOCK:
        cached = _WMI_TEMP_CACHE.get(phys_num)
        if diag is None and cached is not None and now < cached[0]:
            return (cached[1], cached[2])
    temp_c: Optional[int] = None
    max_c: Optional[int] = None
    try:
        ps_cmd = (
            f"$rc = Get-PhysicalDisk -DeviceNumber {int(phys_num)} -ErrorAction SilentlyContinue "
            "| Get-StorageReliabilityCounter -ErrorAction SilentlyContinue; "
            "if ($rc -and $null -ne $rc.Temperature) { Write-Output \"$($rc.Temperature),$($rc.TemperatureMax)\" }"
        )
        ps_exe = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
        if not os.path.exists(ps_exe):
            ps_exe = "powershell"
        kw: Dict[str, Any] = {
            "capture_output": True, "text": True, "errors": "replace",
            "stdin": subprocess.DEVNULL, "timeout": 6.0,
        }
        if os.name == "nt":
            kw["creationflags"] = CREATE_NO_WINDOW
        proc = subprocess.run([ps_exe, "-NoProfile", "-NonInteractive", "-Command", ps_cmd], **kw)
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
        _WMI_TEMP_CACHE[phys_num] = (now + ttl, temp_c, max_c)
    return (temp_c, max_c)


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
    if info.get("media_type") == "HDD" and info.get("pct_used") is None and info.get("health_pct") is not None:
        info["health_pct"] = None

    # Stage 3: SATA / ATA SMART (never send ATA opcodes to ATAPI/RAID/unknown/NVMe)
    if bus in ("SATA", "ATA") and (info["temp_c"] is None or diag is not None):
        _query_ata_smart_rcv(h_dev, phys_num, info, diag=diag)
        if info["temp_c"] is None or diag is not None:
            _query_ata_pass_through(h_dev, info, diag=diag)

    # Stage 4: T10 SAT-16 (0x85) only for fixed USB/SAS bridges (skip removable flash sticks/card readers)
    if bus in ("USB", "SAS") and info.get("drive_type", DRIVE_FIXED) == DRIVE_FIXED and (info["temp_c"] is None or diag is not None):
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
        if kernel32.GetVolumeInformationW(d_root, None, 0, None, None, None, fs_buf, 64):
            info["fs_type"] = fs_buf.value
            info["is_ready"] = True
        else:
            ev_fs = ctypes.get_last_error()
            info["is_ready"] = False
            if ev_fs in (ERROR_ACCESS_DENIED, 32, 33):
                info["is_locked"] = True

    phys_num = get_physical_drive_number(d_root)
    info["phys_num"] = phys_num

    candidates: List[Tuple[str, int]] = [(f"\\\\.\\{d_dev}", 0), (f"\\\\.\\{d_dev}", GENERIC_READ)]
    if phys_num is not None:
        candidates.append((f"\\\\.\\PhysicalDrive{phys_num}", 0))
        candidates.append((f"\\\\.\\PhysicalDrive{phys_num}", GENERIC_READ))
        if is_admin():
            candidates.append((f"\\\\.\\PhysicalDrive{phys_num}", GENERIC_READ | GENERIC_WRITE))

    for dev_path, access in candidates:
        if access == (GENERIC_READ | GENERIC_WRITE) and (info["temp_c"] is not None or info["bus_type"] not in ("SATA", "ATA", "USB", "SAS")):
            continue
        if not collect_diag and info["model"] and info["bus_type"] and info["sector_fmt"] and info["media_type"] and info["temp_c"] is not None:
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
        if collect_diag and info["temp_c"] is not None and info["model"] and info["sector_fmt"]:
            break

    # Stage 5: Admin-only cached WMI fallback (Intel VMD / AMD RAID / proprietary vendor stacks)
    if (info["temp_c"] is None or collect_diag) and phys_num is not None and is_admin():
        w_t, w_m = _query_wmi_temp_cached(phys_num, diag=diag_lines)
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


class _SECURITY_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("nLength", wt.DWORD),
        ("lpSecurityDescriptor", wt.LPVOID),
        ("bInheritHandle", wt.BOOL),
    ]


class _DiskMutexToken:
    """Owns one Global\\ (or Local\\ fallback) Win32 mutex on a dedicated holder thread."""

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
    if kernel32 is None or phys_num is None:
        return (None, True)
    pnum = int(phys_num)
    with _DISK_MUTEX_LOCK:
        if pnum in _HELD_DISK_MUTEXES:
            return (None, False)
        _HELD_DISK_MUTEXES.add(pnum)

    ready_ev = threading.Event()
    release_ev = threading.Event()
    state_lock = threading.Lock()
    outcome: Dict[str, Any] = {"ok": False, "name": "", "cancelled": False, "no_handle": False}

    def _holder() -> None:
        h_mut = None
        name_used = ""
        owns = False
        try:
            for prefix in ("Global\\", "Local\\"):
                cand = f"{prefix}SSDGentleRefresh_Disk_{pnum}"
                h_try, err = _create_global_mutex_with_au_dacl(cand) if prefix == "Global\\" else (kernel32.CreateMutexW(None, False, cand), ctypes.get_last_error())
                if h_try:
                    h_mut = h_try
                    name_used = cand
                    break
                if prefix == "Global\\" and err == ERROR_ACCESS_DENIED:
                    # Existing Global\ mutex owned with stricter DACL: open with SYNCHRONIZE|MUTEX_MODIFY_STATE
                    h_open = kernel32.OpenMutexW(0x00100001, False, cand)
                    if h_open:
                        h_mut = h_open
                        name_used = cand
                        break
                    continue
                break
            if not h_mut:
                with state_lock:
                    outcome["ok"] = True
                    outcome["no_handle"] = True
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
            elif w == WAIT_TIMEOUT:
                with state_lock:
                    outcome["ok"] = False
                ready_ev.set()
            else:
                with state_lock:
                    outcome["ok"] = True
                    outcome["no_handle"] = True
                ready_ev.set()
        except Exception:
            with state_lock:
                outcome["ok"] = True
                outcome["no_handle"] = True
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
    th.start()
    if not ready_ev.wait(timeout=3.0):
        with state_lock:
            outcome["cancelled"] = True
            release_ev.set()
        th.join(timeout=1.0)
        return (None, False)
    with state_lock:
        ok = bool(outcome["ok"])
        no_h = bool(outcome["no_handle"])
        nm = str(outcome["name"])
    if not ok:
        th.join(timeout=1.0)
        return (None, False)
    if no_h:
        th.join(timeout=0.5)
        return (None, True)
    return (_DiskMutexToken(pnum, nm, release_ev, th), True)


def acquire_physical_disk_mutexes(phys_nums: List[int]) -> Tuple[Optional[Any], bool, Optional[int]]:
    tokens: List[Any] = []
    for pnum in sorted(set(phys_nums)):
        tk, ok = acquire_physical_disk_mutex(pnum)
        if not ok:
            for prev in reversed(tokens):
                release_physical_disk_mutex(prev)
            return (None, False, pnum)
        if tk is not None:
            tokens.append(tk)
    if not tokens:
        return (None, True, None)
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
    tmp_path = f"{path}.{os.getpid()}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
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
                # Skip empty removable card readers / floppies
                if dtype == DRIVE_REMOVABLE:
                    fs_chk = ctypes.create_unicode_buffer(32)
                    if not kernel32.GetVolumeInformationW(letter, None, 0, None, None, None, fs_chk, 32):
                        continue
                pnum = get_physical_drive_number(letter)
                if pnum is not None and pnum in disk_cache:
                    # Reuse physical-disk telemetry for sibling partitions (e.g. C:\ & D:\ on Disk 0)
                    tel = dict(disk_cache[pnum])
                    tel["drive"] = letter
                    tel["is_system"] = letter.upper() == sys_drive
                    fs_buf = ctypes.create_unicode_buffer(64)
                    if kernel32.GetVolumeInformationW(letter, None, 0, None, None, None, fs_buf, 64):
                        tel["fs_type"] = fs_buf.value
                        tel["is_ready"] = True
                        tel["is_locked"] = False
                    else:
                        ev_s = ctypes.get_last_error()
                        tel["fs_type"] = ""
                        tel["is_ready"] = False
                        tel["is_locked"] = ev_s in (ERROR_ACCESS_DENIED, 32, 33)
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
    if path[:8].lower() == "\\\\?\\unc\\":
        return "\\\\" + path[8:]
    if path.startswith("\\\\?\\"):
        return path[4:]
    return path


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
    p = clean_path.lower()
    return any(p.startswith(prefix) for prefix in SYSTEM_MOVE_PATH_PREFIXES)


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


def load_done_log(log_path: str, min_after_avg: float, full_refresh: bool, pending=None, require_sha=False, partial=None) -> Set[Tuple[str, int, int]]:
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
                    key = (os.path.normcase(os.path.normpath(display_path(str(rec["path"])))),
                           int(rec["size"]), int(rec["mtime_ns"]))
                    status = rec.get("status")
                    if status=="mapping_error":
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
    x_check(stop_event,pause_event)
    while pause_event.is_set():
        if stop_event.wait(0.1):
            raise StopRequested()
    if stop_event.is_set():
        raise StopRequested()


# ======================================================================================
# NTFS Defrag API engine (auditovaný z v8.6: opravy B4, B11)
# ======================================================================================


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
            raise MoveSafetyStop(_tr(lang,"Rozsahy přesahují zbývající limit TBW.","Extents exceed remaining write budget."))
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
                    mfd = MOVE_FILE_DATA()
                    mfd.FileHandle = h_file
                    mfd.StartingVcn = cur_vcn
                    mfd.StartingLcn = target_lcn
                    mfd.ClusterCount = got_clusters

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
    selected_roots=None,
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
            if st.st_size == 0 or st.st_size < min_size_bytes:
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
                if not allow_hardlinks:
                    scan_skip(stats,'hard',st.st_size)
                    continue
                if st.st_ino:
                    ino_key = (st.st_dev, st.st_ino)
                    if ino_key in seen_inodes:
                        stats["hardlink_dedup"] += 1
                        continue
                    seen_inodes.add(ino_key)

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
    flags = FILE_FLAG_NO_BUFFERING | FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_NO_RECALL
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
) -> float:
    time.sleep(0.05)
    flags = FILE_FLAG_NO_BUFFERING | FILE_FLAG_OPEN_NO_RECALL
    if use_backup_semantics:
        flags |= FILE_FLAG_BACKUP_SEMANTICS
    share = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
    h = kernel32.CreateFileW(win_path, GENERIC_READ, share, None, OPEN_EXISTING, flags, None)
    if not is_valid_handle(h):
        raise ctypes.WinError(ctypes.get_last_error())

    try:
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
        if n == 0:
            raise SourceModifiedError("File shrank below slowest block offset during retest.")
        x_throttle(n)
        return (n / 1_000_000.0) / max(dt, 1e-9)
    finally:
        kernel32.CloseHandle(h)


def get_file_times(win_path: str) -> Tuple[FILETIME, FILETIME, FILETIME]:
    h = kernel32.CreateFileW(
        win_path,
        GENERIC_READ,
        FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
        None,
        OPEN_EXISTING,
        FILE_FLAG_OPEN_NO_RECALL,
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
        FILE_FLAG_OPEN_NO_RECALL,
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
                             restore_metadata: bool = False):
    """Keep the exact verified stream locked through the caller's commit decision."""
    backup = backup_mtime_ns is not None
    h = kernel32.CreateFileW(
        path, GENERIC_READ | (DELETE if backup else 0) | (FILE_WRITE_ATTRIBUTES if restore_metadata else 0), FILE_SHARE_READ, None,
        OPEN_EXISTING, FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_REPARSE_POINT, None,
    )
    try:
        try:
            if not is_valid_handle(h):
                raise ctypes.WinError(ctypes.get_last_error())
            info = BY_HANDLE_FILE_INFORMATION()
            if not kernel32.GetFileInformationByHandle(h, ctypes.byref(info)):
                raise ctypes.WinError(ctypes.get_last_error())
            size = (info.nFileSizeHigh << 32) | info.nFileSizeLow
            if (info.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT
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
) -> Tuple[float, str, Optional[str]]:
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
    if expected_identity and x_fingerprint(orig_st)!=expected_identity:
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
            if expected_identity:
                check_move_handle(h_src,expected_identity)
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
            if (fs_type or "NTFS").upper() == "NTFS":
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

                run=getattr(_X,'run',None)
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
                or getattr(cur_st_try, "st_nlink", 1) > 1
            ):
                raise SourceModifiedError(
                    _tr(
                        lang,
                        "Soubor se změnil jiným procesem před výměnou — přeskakuji (originál/novější úprava zachována).",
                        "File modified by another process before replacement — skipping (original/newer edit preserved).",
                    )
                )
            if run and getattr(run,'opt',{}).get('game_root'):watch_games12(run,True)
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
                        with _verified_refresh_handle(win_tmp, file_size, src_digest, block_size, win_bak, lang):
                            pass
                        try:
                            # Use os.rename (MoveFileW) so recovery FAILS atomically instead of overwriting
                            # a newly arrived file at win_orig!
                            os.rename(win_tmp, win_orig)
                            readonly_cleared = False
                            tmp_created_by_us = False
                            x_phase('REPLACED',bak=win_bak)
                            recovered = True
                            break
                        except FileExistsError as collision:
                            raise RuntimeError(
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
                        except OSError as e_rec:
                            rec_err = e_rec
                            time.sleep(0.25 * (rec_try + 1))
                    if recovered:
                        with _verified_refresh_handle(win_orig, file_size, src_digest, block_size, win_bak, lang, restore_metadata=True) as result:
                            _restore_verified_metadata(result, orig_times, orig_attrs, win_bak, lang)
                        if last_err == ERROR_UNABLE_TO_MOVE_REPLACEMENT:
                            recovery_warning = _tr(
                                lang,
                                "ReplaceFileW vrátil 1176 — data zachráněna přes os.rename "
                                "(zkontroluj ACL / ADS / Object ID)",
                                "ReplaceFileW returned 1176 — data recovered via os.rename "
                                "(check ACL / ADS / Object ID)",
                            )
                        else:
                            recovery_warning = _tr(
                                lang,
                                "ReplaceFileW vrátil 1177 — data zachráněna přes os.rename "
                                "(zkontroluj ACL / ADS / Object ID a případný ~RF*.tmp)",
                                "ReplaceFileW returned 1177 — data recovered via os.rename "
                                "(check ACL / ADS / Object ID and stray ~RF*.tmp)",
                            )
                        last_err = None
                        break
                    raise RuntimeError(
                        _tr(
                            lang,
                            f"KRITICKÉ VAROVÁNÍ: ReplaceFileW selhalo (WinError {last_err}) a originál už neexistuje. "
                            f"Obnova přes os.rename selhala ({rec_err}). "
                            f"Ověřená kopie dat byla PONECHÁNA na disku (nesmazána): {display_path(win_tmp)}",
                            f"CRITICAL WARNING: ReplaceFileW failed (WinError {last_err}) and the original no longer exists. "
                            f"Recovery via os.rename failed ({rec_err}). "
                            f"Verified copy was KEPT on disk (not deleted): {display_path(win_tmp)}",
                        )
                    )
                raise RuntimeError(_tr(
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


# 9.19 – local diagnostics and protected operations
import sqlite3, fnmatch, html, statistics
from contextlib import closing

_X = threading.local()
METHOD_SWITCHES = {'replace': {'include_system': False, 'full_refresh': False, 'verify_move_sha': False, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': False, 'system_exclusions': False, 'hybrid_fallback': False, 'retry_locked': False, 'prefer_contiguous': False, 'verify_clusters': False}, 'hybrid': {'include_system': True, 'full_refresh': False, 'verify_move_sha': True, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': False, 'system_exclusions': False, 'hybrid_fallback': True, 'retry_locked': True, 'prefer_contiguous': True, 'verify_clusters': True}, 'move': {'include_system': True, 'full_refresh': False, 'verify_move_sha': True, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': False, 'system_exclusions': False, 'hybrid_fallback': False, 'retry_locked': True, 'prefer_contiguous': True, 'verify_clusters': True}, 'safe': {'include_system': True, 'full_refresh': False, 'verify_move_sha': True, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': True, 'system_exclusions': True, 'hybrid_fallback': False, 'retry_locked': True, 'prefer_contiguous': True, 'verify_clusters': True}}

X_DEFAULTS = dict(calibrate12=True, pause12=False, auto_profile=True,min_age=0,long_term=False,auto_block=False, repeat_blocks=False, check_updates=False, auto_download=False, install_exit=False, skipped_release="", adaptive=False, selective=False, safe=False, diagnostic=False,
                  load=False, battery=True, low=False, delay=False, reboot=False,
                  schedule=False, rate=0, interval=0, hours=168, exclude="",
                  target="", auto=False, due=0, history=True, skip_low=False, stop_low=False)
EXCLUSION_GROUPS = {
    "db": [
        "*.edb",
        "*.sqlite*",
        "*.db",
        "*.db-*",
        "*.mdf",
        "*.ndf",
        "*.ldf",
        "*.mdb",
        "*.accdb",
        "*.db3",
        "*.wal",
        "*.sdf",
        "*.ibd",
        "*.dbf",
        "*.frm",
        "*.myd",
        "*.myi",
        "*.db3-*",
        "*.sqlite3-*"
    ],
    "vhd": [
        "*.vhd",
        "*.vhdx",
        "*.avhd",
        "*.avhdx",
        "*.vhds",
        "*.rct",
        "*.mrt"
    ],
    "vm": [
        "*.vmdk",
        "*.vdi",
        "*.vmem",
        "*.vmsn",
        "*.vmss",
        "*.vmx",
        "*.nvram",
        "*.vmsd",
        "*.vmrs",
        "*.vmcx",
        "*.vmgs",
        "*.vbox",
        "*.sav",
        "*.qcow",
        "*.qcow2",
        "*.vsv"
    ],
    "mail": [
        "*.pst",
        "*.ost"
    ],
    "browser": [
        "*\\appdata\\*\\mozilla\\*",
        "*\\appdata\\*\\google\\chrome\\*",
        "*\\microsoft\\edge\\user data\\*",
        "*\\bravesoftware\\*",
        "*\\opera software\\*",
        "*\\vivaldi\\user data\\*",
        "*\\chromium\\user data\\*"
    ],
    "registry": [
        "*.log",
        "*.log1",
        "*.log2",
        "ntuser.*",
        "usrclass.*",
        "*.regtrans-ms",
        "*.blf",
        "*.hiv",
        "*\\windows\\system32\\config\\*"
    ],
    "updates": [
        "*\\windows\\softwaredistribution\\*",
        "*\\windows\\winsxs\\temp\\*",
        "*\\windows\\system32\\catroot2\\*",
        "*\\microsoft\\windows\\deliveryoptimization\\cache\\*"
    ]
}

def selected_exclusions(config, safe=False):
    if safe or config.get('system_exclusions'):
        return list(EXCLUSION_GROUPS)
    selected=config.get('excluded_groups', [])
    if not isinstance(selected,list):
        return []
    return [key for key in EXCLUSION_GROUPS if key in selected]





X_STAGES = ('DISCOVERED','SCANNED','COPYING','VERIFIED','REPLACING','REPLACED','MOVING','FINAL_VERIFIED','COMPLETED')

def x_options(data):
    opt = dict(X_DEFAULTS)
    for k,v in opt.items():
        raw=data.get(k,v)
        if isinstance(v,bool):
            opt[k] = raw is True
        elif isinstance(v,int):
            opt[k] = max(0,int(raw))
        else:
            opt[k] = str(raw)[:16384]
    if opt['min_age']>36500:raise ValueError('0–36500 d')
    if opt['hours']<1 or opt['hours']>8760 or opt['rate']>100000 or opt['interval']>3650:
        raise ValueError('1–8760 h / 0–100000 MB/s / 0–3650 d')
    return opt

def x_excluded(path,opt):
    p=os.path.normcase(os.path.normpath(display_path(path))).lower()
    name=os.path.basename(p)
    if any(part.startswith('sgr20.update-') for part in Path(p).parts):
        return True
    if name.startswith(('sgr20.', 'ssd_gentle_refresh_', 'sgr-report-')) or _inside_refresh_backup(p):
        return True
    if opt.get('game_root'):
        if game_private(p,opt) or game_sensitive12(p):return True
        if not any(p.startswith(os.path.normcase(root).rstrip('\\')+'\\')
                   for root in opt.get('game_roots',[opt['game_root']])):return True
        if opt.get('game_archives') and not p.endswith(('.pak','.zip','.vpk','.ucas','.utoc','.ba2','.bsa','.rpf','.bundle','.arc','.big','.mpq','.forge','.dat','.bin','.assets')):return True
    patterns=[x.strip().lower().replace('/','\\') for x in opt['exclude'].replace(';','\n').splitlines() if x.strip()]
    for group in selected_exclusions(opt,opt['safe']):
        patterns.extend(EXCLUSION_GROUPS[group])
    for pat in patterns:
        if pat.startswith('.') and '\\' not in pat: pat='*'+pat
        if fnmatch.fnmatchcase(p,pat) or fnmatch.fnmatchcase(name,pat) or p.startswith(pat.rstrip('\\')+'\\'):
            return True
    return False

def x_bucket(n):
    return sum(n>=m*1048576 for m in (16,64,256,1024))

def x_reference(samples,manual):
    good=sorted(v for v in samples if v>0 and math.isfinite(v))
    return max(.01,round(good[int((len(good)-1)*.75)]*.50,2)) if len(good)>=5 else manual

def x_score(avg,p5,speeds,threshold,previous,repeated,busy):
    v=[s for s in speeds if s>=0] or [avg]
    def deficit(s,t): return max(0,min(1,1-s/max(.01,t)))
    score=30*deficit(avg,threshold)+20*deficit(p5,.6*threshold)+10*deficit(min(v),.6*threshold)
    score+=15*sum(s<threshold for s in v)/len(v)+15*deficit(avg,previous or avg)
    return min(100,max(0,round(score+10*bool(repeated)-10*bool(busy))))

def x_ranges(rows,limit,size,block):
    ranges=[]
    for offset,n,speed in rows:
        if n<min(block,MIN_P5_BLOCK_BYTES) or speed>=limit: continue
        if offset<0 or offset+n>size: raise ValueError('Invalid offset')
        if ranges and ranges[-1][1]==offset: ranges[-1][1]+=n
        else: ranges.append([offset,offset+n])
    return ranges

def x_clusters(ranges,size,cs):
    if not ranges or cs<=0: raise ValueError('No verified ranges')
    spans=[]
    for lo,hi in ranges:
        if type(lo)!=int or type(hi)!=int or not 0<=lo<hi<=size:
            raise ValueError('Invalid range')
        a,b=lo//cs,(hi+cs-1)//cs
        if spans and a<spans[-1][0]: raise ValueError('Invalid order')
        if spans and a<=spans[-1][1]: spans[-1][1]=max(b,spans[-1][1])
        else: spans.append([a,b])
    return spans

def x_clip(extents,spans):
    result=[]
    cursor=0
    for v,n,l in extents:
        if n<=0 or v<cursor or l<0: raise ValueError('Invalid extent')
        cursor=v+n
        for a,b in spans:
            if b<=v: continue
            if a>=cursor: break
            lo,hi=max(a,v),min(b,cursor)
            if hi>lo: result.append((lo,hi-lo,l+lo-v))
    if sum(n for v,n,l in result)!=sum(b-a for a,b in spans):
        raise SourceModifiedError('NTFS extents changed')
    return result

def x_disk_id(info):
    return str(info.get('vol_guid') or info.get('vol_serial') or info.get('real_root') or '').upper()

def queue_volume(info):
    # A drive letter alone is not a stable volume identity.
    if not (info.get('vol_guid') or info.get('vol_serial')):
        return ''
    return x_disk_id(info)

def queue_identity(c):
    fp=c.get('identity')
    return (isinstance(fp,list) and len(fp)==4 and all(isinstance(v,str) and v.isdecimal() for v in fp)
            and fp[1].strip('0')!='' and fp[2]==str(c.get('size')) and fp[3]==str(c.get('mtime_ns')))

def x_fingerprint(st):
    return [str(st.st_dev),str(st.st_ino),str(st.st_size),str(st.st_mtime_ns)]

def smart_warning(lang):
    return _tr(lang, 'SMART hlásí vážný problém. Před obnovou nejprve zálohuj data na jiný disk a proveď diagnostiku disku.',
               'SMART reports a serious problem. Back up your data to another drive and run drive diagnostics before refreshing.')

def x_health(d):
    return bool(d.get('crit_warning') or (d.get('media_errors') or 0)>0 or
                (d.get('avail_spare') is not None and d.get('avail_spare_thresh') is not None and
                 d['avail_spare']<=d['avail_spare_thresh']))

def wear113(d):
    # Prefer the lower estimate when a device reports both.
    values=[]
    for field in ('health_pct','pct_used'):
        v=d.get(field)
        if type(v) in (float,int) and math.isfinite(v):
            values.append(v if field=='health_pct' else 100-v)
    return max(0,min(values)) if values else None

def wear_note113(d,lang):
    h=wear113(d)
    if h is None or h>=70:return ''
    return _tr(lang,f'SMART · zbývající životnost {h:g} %. Odhad opotřebení. Ověř zálohu.',
               f'SMART · {h:g}% estimated life remaining. Check your backup.')

def warn_read113(api,sample,record):
    note=wear_note113(sample,getattr(api,'_lang','en'))
    if note and not record.get('wear_warning'):
        record['wear_warning']=note
        api._emit_log(note+'\n','warn')

def write_gate113(sample,confirmed,lang):
    if x_health(sample):raise MoveSafetyStop(smart_warning(lang))
    h=wear113(sample)
    if h is not None and h<10:
        raise MoveSafetyStop(_tr(lang,'Pod 10 % životnosti je obnova zablokována.','Refresh is blocked below 10% remaining life.'))
    if h is not None and h<30 and confirmed is not True:
        raise MoveSafetyStop(_tr(lang,'Zbývá méně než 30 % životnosti. Znovu potvrď riziko.','Less than 30% remaining life. Confirm the risk again.'))

def x_unsafe(d):
    for k in ("temp_c","health_pct","pct_used","avail_spare","avail_spare_thresh","crit_warning","media_errors"):
        v=d.get(k)
        if v is not None and (type(v) not in (int,float) or not math.isfinite(v)):
            return True
    return x_health(d) or d.get('temp_c') is None or all(d.get(k) is None for k in ('crit_warning','media_errors','health_pct'))

def x_power():
    data=ctypes.create_string_buffer(12)
    return bool(kernel32.GetSystemPowerStatus(data) and data.raw[0]==0)

def x_cluster_size(root):
    values=[wt.DWORD() for _ in range(4)]
    if not root or not kernel32.GetDiskFreeSpaceW(root,*(ctypes.byref(v) for v in values)): return 0
    return values[0].value*values[1].value

class XCounter(ctypes.Structure):
    _fields_=[('status',wt.DWORD),('value',ctypes.c_double)]
class XItem(ctypes.Structure):
    _fields_=[('name',wt.LPWSTR),('data',XCounter)]
class XLoad:
    def __init__(self,num):
        self.p=None
        self.q=ctypes.c_void_p()
        self.c={}
        self.num=str(num)
        self.at=0
        self.last={}
        if num is None:return
        try:
            self.p=ctypes.WinDLL('pdh')
            if self.p.PdhOpenQueryW(None,0,ctypes.byref(self.q)):return
            for key,metric in [('busy','% Idle Time'),('queue','Current Disk Queue Length'),
                               ('read_ms','Avg. Disk sec/Read'),('write_ms','Avg. Disk sec/Write'),
                               ('writes','Disk Write Bytes/sec'),('reads','Disk Read Bytes/sec')]:
                c=ctypes.c_void_p()
                if not self.p.PdhAddEnglishCounterW(self.q,'\\PhysicalDisk(*)\\'+metric,0,ctypes.byref(c)): self.c[key]=c
            self.p.PdhCollectQueryData(self.q)
        except (OSError,AttributeError):self.close()
    def sample(self):
        if not self.q.value or time.monotonic()-self.at<1:return self.last
        self.at=time.monotonic()
        result={}
        if self.p.PdhCollectQueryData(self.q):return {}
        for key,c in self.c.items():
            n,size=wt.DWORD(),wt.DWORD()
            args=(c,0x200,ctypes.byref(size),ctypes.byref(n))
            self.p.PdhGetFormattedCounterArrayW(*args,None)
            if not 0<size.value<8*1024**2:continue
            buf=ctypes.create_string_buffer(size.value)
            if self.p.PdhGetFormattedCounterArrayW(*args,buf):continue
            arr=ctypes.cast(buf,ctypes.POINTER(XItem))
            for i in range(min(n.value,len(buf)//ctypes.sizeof(XItem))):
                item=arr[i]
                if (item.name or '').split(' ')[0]!=self.num or item.data.status>1:continue
                v=item.data.value
                if math.isfinite(v):
                    result[key]=round(100-v if key=='busy' else v*(1000 if key.endswith('_ms') else 1),2)
                break
        self.last=result
        return result
    def close(self):
        if self.q.value:self.p.PdhCloseQuery(self.q)
        self.q=ctypes.c_void_p()

def x_busy(d):
    return d.get('queue',0)>=3 or (d.get('busy',0)>=90 and
        (max(d.get('read_ms',0),d.get('write_ms',0))>=15 or d.get('writes',0)>10**7))

def x_thread_priority(begin):
    return kernel32.SetThreadPriority(ctypes.c_void_p(-2),0x10000 if begin else 0x20000)

def x_check(stop,pause):
    run=getattr(_X,'run',None)
    if run and run.opt['battery'] and time.monotonic()>=run.power_at:
        run.power_at=time.monotonic()+2
        if x_power():
            run.log('Baterie • čekám na napájení','Battery • waiting for AC','warn')
            while x_power():
                if stop.wait(.5):raise StopRequested()

def x_throttle(n):
    r=getattr(_X,'run',None)
    if r and r.opt['rate']:
        r.deadline=max(time.monotonic()-.2,r.deadline)+n/(r.opt['rate']*1e6)
        while r.deadline>time.monotonic():
            check_pause_and_stop(r.api._stop_event,r.api._pause_event)
            if r.api._stop_event.wait(max(0,min(.1,r.deadline-time.monotonic()))):raise StopRequested()

def x_phase(stage,**extra):
    r=getattr(_X,'run',None)
    if r and r.current:r.phase(stage,**extra)

def x_json(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,default=str)

def x_db(api):
    db=sqlite3.connect(os.path.join(api._data_dir,'sgr20.sqlite'),timeout=8)
    db.row_factory=sqlite3.Row
    db.execute('pragma journal_mode=WAL')
    db.executescript("""
    CREATE TABLE IF NOT EXISTS calibration12(disk TEXT,block INTEGER,data TEXT,PRIMARY KEY(disk,block));
    CREATE TABLE IF NOT EXISTS v4hold(disk TEXT PRIMARY KEY,stamp TEXT,reason TEXT,sample TEXT);
    CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, ts INTEGER, disk TEXT, target TEXT, mode TEXT, data TEXT);
    CREATE TABLE IF NOT EXISTS files(id INTEGER PRIMARY KEY,run TEXT,ts INTEGER,disk TEXT,path TEXT,size INTEGER,mtime TEXT,avg REAL,p5 REAL,score INTEGER,lim REAL,after REAL,status TEXT,extra TEXT);
    CREATE INDEX IF NOT EXISTS by_path ON files(disk,path,ts);
    CREATE INDEX IF NOT EXISTS by_run ON files(run);
    CREATE TABLE IF NOT EXISTS journal(id INTEGER PRIMARY KEY,run TEXT,path TEXT,ts INTEGER,stage TEXT,data TEXT,closed INTEGER DEFAULT 0);
    CREATE INDEX IF NOT EXISTS j_open ON journal(closed,ts);
    CREATE TABLE IF NOT EXISTS due(id INTEGER PRIMARY KEY,disk TEXT,path TEXT,due INTEGER,boot TEXT,data TEXT,done INTEGER DEFAULT 0);
    CREATE INDEX IF NOT EXISTS by_due_file ON due(disk,path,done);
    CREATE TABLE IF NOT EXISTS surveys(device TEXT,stamp INTEGER,updated INTEGER,body TEXT,PRIMARY KEY(device,stamp));
    CREATE TABLE IF NOT EXISTS plan(id INTEGER PRIMARY KEY,epoch INTEGER,config TEXT);
    """)
    return db

def x_boot():
    kernel32.GetTickCount64.restype=ctypes.c_ulonglong
    return str(int(time.time()-kernel32.GetTickCount64()/1000))


# Windows integrity checks intentionally have no repair or restore action.
def system32_113():
    name=ctypes.create_unicode_buffer(32768)
    if not 0<ctypes.windll.kernel32.GetSystemDirectoryW(name,len(name))<len(name):
        raise OSError('System32')
    return name.value

def run113(exe,args,timeout):
    root=system32_113()
    env=os.environ.copy()
    env['PSModulePath']=os.path.join(root,r'WindowsPowerShell\v1.0\Modules')
    p=subprocess.run([os.path.join(root,exe),*args],cwd=root,env=env,stdin=subprocess.DEVNULL,
                     stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,creationflags=CREATE_NO_WINDOW)
    return p.returncode,p.stdout

def ps113(code,timeout=60):
    script="$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';$WarningPreference='SilentlyContinue';[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);"+code
    rc,raw=run113(r'WindowsPowerShell\v1.0\powershell.exe',['-NoProfile','-NonInteractive','-NoLogo','-Command',script],timeout)
    if rc:raise OSError('PowerShell')
    return json.loads(raw.decode('utf-8-sig').strip())

def text113(raw):
    import unicodedata
    text=raw.decode('utf-16-le' if raw.startswith(b'\xff\xfe') or b'\x00' in raw else 'oem','replace')
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(c)).split())

def sfc113():
    rc,raw=run113('sfc.exe',['/verifyonly'],7200)
    text=text113(raw)
    if rc==0 and ('windows resource protection did not find any integrity violations' in text or
        re.search(r'ochrana (?:prostredku|zdroju)(?: systemu)? windows (?:nenasla|nezjistila|nenalezla) zadne (?:poruseni|naruseni) (?:integrity|celistvosti)',text)):return 'OK'
    if 'found integrity violations' in text or 'found corrupt files' in text or re.search(r'windows (?:nasla|zjistila|nalezla) (?:poruseni integrity|poskozene)',text):return 'ISSUE'
    return 'UNKNOWN'

def dism113(deep):
    switch='ScanHealth' if deep else 'CheckHealth'
    result=ps113('$v=Repair-WindowsImage -Online -'+switch+';@{state=[string]$v.ImageHealthState;restart=[bool]$v.RestartNeeded}|ConvertTo-Json -Compress',7200)
    if result.get('restart'):return 'RESTART'
    return {'Healthy':'OK','Repairable':'ISSUE','NonRepairable':'ISSUE'}.get(result.get('state'),'UNKNOWN')

def re113():
    rc,raw=run113('reagentc.exe',['/info'],40)
    if rc:return 'UNKNOWN'
    result=re.search(r'windows re(?: status)?\s*:\s*(enabled|disabled|povoleno|zakazano|aktivni|neaktivni|povolen|zakazan)\b',text113(raw))
    if not result:return 'UNKNOWN'
    return 'OK' if result[1] in ('enabled','povoleno','aktivni','povolen') else 'OFF'

def info113():
    # Shadow storage is evidence of allocation, not proof of enabled System Restore.
    return ps113(r"""
$r=@{points=$null;vss=$null;free=$null;policy=$false;disabled=$false}
try{
 $p=@(Get-ComputerRestorePoint|Sort-Object SequenceNumber -Descending)
 $r.points=$p.Count
 if($p.Count){$r.id=[int]$p[0].SequenceNumber;$r.last=[string]$p[0].CreationTime}
}catch{}
try{
 $r.policy=((Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore' -Name DisableSR -ErrorAction SilentlyContinue).DisableSR -eq 1)
 $r.disabled=((Get-Service VSS).StartType -eq 'Disabled')
}catch{}
try{
 $vol=Get-WmiObject Win32_Volume -Filter ("DriveLetter='"+$env:SystemDrive+"'")
 $r.free=[math]::Round($vol.FreeSpace/1GB,2)
 $shadow=@(Get-WmiObject Win32_ShadowStorage|Where-Object {([wmi]$_.Volume).DeviceID -eq $vol.DeviceID})
 if($shadow.Count){
  $s=$shadow[0]
  $r.vss=[math]::Round($s.UsedSpace/1GB,2)
  if($s.MaxSpace -lt [int64]::MaxValue){$r.max=[math]::Round($s.MaxSpace/1GB,2)}
  $r.storageFree=[math]::Round(([wmi]$s.DiffVolume).FreeSpace/1GB,2)
 }
}catch{}
$r|ConvertTo-Json -Compress
""")

def point113():
    # No user-controlled text is interpolated into PowerShell.
    marker='SSD Gentle Refresh 11.3 '+os.urandom(8).hex()
    result=ps113(r"""
$label='"""+marker+r"""'
$old=@(Get-ComputerRestorePoint|ForEach-Object {$_.SequenceNumber})
Checkpoint-Computer -Description $label -RestorePointType MODIFY_SETTINGS
$p=@(Get-ComputerRestorePoint|Where-Object {$_.Description -eq $label -and $old -notcontains $_.SequenceNumber})
if($p.Count -ne 1){throw 'Restore point not verified'}
@{id=[int]$p[0].SequenceNumber;label=$label}|ConvertTo-Json -Compress
""",600)
    if result.get('label')!=marker or type(result.get('id'))!=int or result['id']<=0:raise ValueError('Restore point')
    return result

def exists113(point):
    if type(point.get('id'))!=int or not re.fullmatch(r'SSD Gentle Refresh 11\.3 [0-9a-f]{16}',point.get('label','')):return False
    result=ps113("$p=Get-ComputerRestorePoint -RestorePoint "+str(point['id'])+";@{id=[int]$p.SequenceNumber;label=[string]$p.Description}|ConvertTo-Json -Compress")
    return point==result

def safe113(fn,*args):
    try:return fn(*args)
    except Exception:return 'UNKNOWN'

def checks113(opt,step,record):
    for key,fn in [('SFC',sfc113),('DISM /'+('ScanHealth' if opt.get('deep') else 'CheckHealth'),lambda:dism113(opt.get('deep')))]:
        step(key)
        record[key]=safe113(fn)
    return all(v=='OK' for v in record.values())

def windows113(session,plan,post,step,lang):
    tr=lambda a,b:_tr(lang,a,b)
    data=session.data.setdefault('windows113',{})
    row=data['after' if post else 'before']={}
    if plan.get('after' if post else 'before'):
        if not checks113(plan,step,row) and not post:
            raise MoveSafetyStop(tr('Kontrola Windows není v pořádku nebo výsledek nelze ověřit. Zkontroluj SFC a DISM.','Windows checks failed or are inconclusive. Check SFC and DISM.'))
    if plan.get('winre'):
        step('WinRE')
        row['WinRE']=safe113(re113)
        if row['WinRE']!='OK':session.log('WinRE není ověřeno.','WinRE is not confirmed.','warn')
    if plan.get('point'):
        key=tr('Bod obnovení','Restore point')
        if post and not data.get('point'):return all(v=='OK' for v in row.values())
        step(key)
        if post:
            point=data.get('point')
            row[key]=('#'+str(point['id'])+' OK') if point and safe113(exists113,point) is True else 'UNKNOWN'
        else:
            point=safe113(point113)
            if not isinstance(point,dict):
                row[key]='UNKNOWN'
                if session.api._allow_without_point113():
                    row[key]=tr('Neověřen · pokračování potvrzeno','Unverified · continuation confirmed')
                    return False
                raise MoveSafetyStop(tr('Nový bod nebyl ověřen. Zkontroluj ochranu systému a limit 24 hodin.','New restore point unverified. Check System Protection and the 24-hour limit.'))
            data['point']=point
            row[key]='#'+str(point['id'])+' OK'
    return all(v=='OK' or v.endswith(' OK') for v in row.values())



def x_bitlocker(letter):
    if not letter or not re.fullmatch('[A-Z]:',letter):return ''
    try:
        p=subprocess.run([os.path.join(os.environ['SystemRoot'],'System32','manage-bde.exe'),'-status',letter],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=8,creationflags=CREATE_NO_WINDOW)
        return p.stdout.decode('oem','replace').strip()[:2500]
    except Exception:return ''

def x_smart(letter):
    if not letter:return {}
    try:
        d=query_drive_telemetry(letter+'\\')
        return {k:d.get(k) for k in ('model','serial','temp_c','crit_warning','avail_spare','avail_spare_thresh','pct_used',
              'health_pct','tb_read','tb_written','power_on_hours','media_errors','unsafe_shutdowns','nand_writes')}
    except Exception:return {}

def telemetry_fault(sample):
    # Missing readings alone must not create a persistent hardware alarm.
    valid={k:v for k,v in sample.items() if type(v) in (float,int) and math.isfinite(v)}
    return x_health(valid)

def telemetry_message(sample,lang):
    if telemetry_fault(sample):return smart_warning(lang)
    return _tr(lang,'SMART nebo teplota nejsou dostupné. Chráněná operace zastavena. Ověř podporu telemetrie.',
                    'SMART or temperature unavailable. Protected operation stopped. Check telemetry support.')


def active_hold(db,disk):
    row=db.execute('select * from v4hold where disk=?',(disk,)).fetchone()
    if row and row['reason']=='SMART / temperature':
        # 9.19.10 stored the same reason for missing data and measured alarms.
        try:
            raw=json.loads(row['sample'])
            if not isinstance(raw,dict):return row
            sample={k:float(v) for k,v in raw.items() if v!='None'}
            if all(math.isfinite(v) for v in sample.values()) and x_unsafe(sample) and not telemetry_fault(sample) and (wear113(sample) is None or wear113(sample)>=70):
                return None
        except (ValueError,TypeError,OverflowError):pass
    return row

def v4_hold(db,disk,sample,reason):
    stamp=datetime.datetime.now().isoformat(timespec='seconds')
    clean={k:str(v) for k,v in sample.items() if k in ('temp_c','crit_warning','media_errors','health_pct','pct_used','avail_spare','avail_spare_thresh')}
    db.execute('insert or replace into v4hold values(?,?,?,?)',(disk,stamp,reason,x_json(clean)))
    db.commit()
    return dict(time=stamp,reason=reason,last=clean)

def v4_alarm(session,sample,reason):
    if session and session.opt['safe']:
        if reason=='SMART / temperature':
            if not telemetry_fault(sample):
                session.data['missing_telemetry']=True
                return
            reason='SMART'
        session.data['alarm']=v4_hold(session.db,session.disk,sample,reason)

class V4Fast(Exception):
    pass

def v4_excluded(p,opt):
    return x_excluded(p,dict(opt,safe=True)) or is_path_under_onedrive(p,os.path.splitdrive(p)[0],get_onedrive_env_paths())

def v4_age(meta,lang):
    try:
        dt=datetime.datetime.fromisoformat(meta['ts'])
        age=(datetime.datetime.now(dt.tzinfo)-dt).total_seconds()
        if 0<=age<=72*3600:return age
    except (ValueError,TypeError,KeyError,OverflowError):pass
    raise ValueError(_tr(lang,'Neplatný čas nebo Scan starší než 72 h. Zopakuj Scan V4.','Invalid time or Scan older than 72 h. Repeat V4 Scan.'))

def v4_maintenance():
    import csv,subprocess
    try:
        exe=os.path.join(os.environ['SystemRoot'],'System32','tasklist.exe')
        out=subprocess.run([exe,'/fo','csv','/nh'],capture_output=True,timeout=5,
                           creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        names={r[0].lower() for r in csv.reader(out.stdout.decode(errors='replace').splitlines()) if len(r)>=5}
        if names:
            return sorted(names & set('tiworker.exe trustedinstaller.exe mousocoreworker.exe setuphost.exe drvinst.exe dism.exe dismhost.exe pnputil.exe msiexec.exe'.split()))
    except (OSError,KeyError,subprocess.SubprocessError,csv.Error):pass
    return ['?']

def v4_data(path,links):
    parts=os.path.normpath(display_path(path)).lower().split('\\')
    return (links==1 and len(parts)>=4 and parts[1]=='users' and 'appdata' not in parts
            and not is_system_move_path(display_path(path)))

def v4_peak(session,sample):
    value=sample.get('temp_c')
    if session and type(value) in (float,int) and math.isfinite(value):
        session.data['peak_c']=max(value,session.data.get('peak_c',value))

def v4_summary(data,lang):
    st=data['stats']
    def change(k):
        a,b=[data[t].get(k) for t in ('before','after')]
        return f"{a} → {b} ({b-a:+g})" if all(type(v) in (float,int) for v in (a,b)) else '—'
    labels=_tr(lang,['Soubory Move + SHA / bajty','Shodné clustery / chyby mapy','Max. naměřeno °C','Chyby média','Zdraví %','Čeká na SHA / chyby integrity','Částečné přesuny / čeká na Move','Po přeměření rychlé / odloženo při údržbě'],
                    ['Move + SHA files / bytes','Matched clusters / map failures','Peak sampled °C','Media errors','Health %','Pending SHA / integrity failures','Partial moves / waiting for Move','Fast on retest / deferred for maintenance'])
    def pair(a,b):return f"{st.get(a,0)} / {st.get(b,0)}"
    return list(zip(labels,[pair('verified_moves','verified_move_bytes'),pair('verified_clusters','map_errors'),data.get('peak_c','—'),change('media_errors'),change('health_pct'),pair('pending_verify','integrity_errors'),pair('partial_moves','waiting_move'),pair('fast4','deferred4')],strict=True))

def x_preflight(opt,raw,meta,vol,lang):
    apply=bool(raw.get('apply'))
    if apply and bool((meta or {}).get('full4'))!=bool(raw.get('full4')):
        raise ValueError(_tr(lang,'Rozsah V4 nesouhlasí s frontou. Opakuj analýzu.','V4 scope differs from queue. Repeat analysis.'))
    if apply and opt['diagnostic']:raise ValueError(_tr(lang,'Jen diagnostika. APPLY je vypnuté.','Diagnostics only. APPLY disabled.'))
    strict=opt['safe'] or opt['selective']
    if apply and meta and not strict and (meta.get('protected') or meta.get('safe') or meta.get('selective')):
        raise ValueError(_tr(lang,'Chráněná fronta vyžaduje původní režim.','Protected queue requires its original mode.'))
    if not strict:return
    if raw.get('full_refresh'):raise ValueError(_tr(lang,'Vypni Full Refresh.','Turn off Full Refresh.'))
    if apply and (not raw.get('use_dry_queue') or not meta or meta.get('stopped') or not meta.get('protected')
                 or meta.get('disk')!=x_disk_id(vol) or bool(meta.get('selective'))!=opt['selective']
                 or meta.get('block_mb')!=int(raw.get('block_mb',16)) or bool(meta.get('safe'))!=opt['safe']):
        raise ValueError(_tr(lang,'Je nutná dokončená fronta Scanu stejného disku a režimu.','Complete a Scan on this volume with the same protection settings.'))
    if vol.get('fs_type','').upper()!='NTFS' or vol.get('drive_type')!=3 or not vol.get('vol_guid') or len(vol.get('phys_nums',[]))!=1 or not re.fullmatch(r'[A-Za-z]:\\',vol.get('real_root','')):
        raise ValueError(_tr(lang,'Vyžadován místní NTFS s písmenem a jediným identifikovaným diskem.','Requires local NTFS with a drive letter and one identified physical disk.'))
    if apply and opt['safe'] and not meta.get('safe'):raise ValueError(_tr(lang,'Je nutný dokončený Scan v režimu v4 System Safe.','Complete a Scan in v4 System Safe mode first.'))
    raw.update(method='move',anti_jitter=True,verify_move_sha=True,thermal_guard=True,full_refresh=False,skip_onedrive=True)


def x_blocks_to_map(rows,extent,cs,capacity):
    if not rows or not cs or not capacity:return []
    cells={}
    idx=0
    for v,n,l in extent:
        lo,hi=v*cs,(v+n)*cs
        while idx<len(rows) and rows[idx][0]+rows[idx][1]<=lo:idx+=1
        for i in range(idx,len(rows)):
            off,length,speed=rows[i]
            if off>=hi:break
            left=max(lo,off); right=min(hi,off+length)
            if right<=left:continue
            first=(l*cs+left-lo)*512//capacity
            last=(l*cs+right-lo-1)*512//capacity
            for slot in range(max(first,0),min(512,last+1)):
                cells[slot]=min(cells.get(slot,speed),speed)
    return [[k,round(v,1)] for k,v in cells.items()]

def x_stage_paths(path,tmp,bak):
    x_phase('REPLACING',tmp=tmp,bak=bak)

def x_guard(path,identity):
    st=os.lstat(path)
    if (x_fingerprint(st)!=identity or not st.st_ino or
        st.st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|UNSUPPORTED_ATTR_MASK|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK)):
        raise SourceModifiedError('File identity changed')

@contextmanager
def x_locked(path,identity):
    h=kernel32.CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,None,OPEN_EXISTING,
                FILE_FLAG_OPEN_REPARSE_POINT|FILE_FLAG_OPEN_NO_RECALL|FILE_FLAG_BACKUP_SEMANTICS,None)
    if not is_valid_handle(h):raise ctypes.WinError(ctypes.get_last_error())
    try:
        x_guard(path,identity)
        yield h
    finally:kernel32.CloseHandle(h)


RELEASE_REPO = "Tarkin94-a11y/ssd-gentle-refresh"

import urllib.request
import urllib.parse
import urllib.error

RELEASE_API='https://api.github.com/repos/'+RELEASE_REPO+'/releases/latest'
MAX_UPDATE=256*1024*1024

def release_version(tag):
    if not isinstance(tag,str) or not re.fullmatch(r'v[0-9]{1,6}\.[0-9]{1,6}(?:\.[0-9]{1,6})?',tag):
        raise ValueError("Invalid version")
    parts=tuple(map(int,tag[1:].split('.')))
    return parts+(0,)*(3-len(parts))

class UpdateRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        dest=urllib.parse.urlsplit(newurl)
        if (req.full_url==RELEASE_API or dest.scheme!='https' or
                dest.netloc not in ('release-assets.githubusercontent.com','objects.githubusercontent.com')):
            raise ValueError('Unexpected update redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def update_open(url):
    headers={'User-Agent':'SSD-Gentle-Refresh/'+VERSION.split()[0],
             'Accept':'application/vnd.github+json' if url==RELEASE_API else 'application/octet-stream'}
    req=urllib.request.Request(url,headers=headers)
    return urllib.request.build_opener(UpdateRedirect()).open(req,timeout=15)

def latest_release():
    with update_open(RELEASE_API) as response:
        if response.status!=200:raise ValueError('HTTP')
        raw=response.read(1048577)
    if len(raw)>1048576:raise ValueError('Response too large')
    data=json.loads(raw)
    tag=data['tag_name']
    newer=release_version(tag)>release_version('v'+VERSION.split()[0])
    if data.get('draft') is not False or data.get('prerelease') is not False:
        raise ValueError('Not a stable release')
    result=dict(tag=tag,notes=str(data.get('body') or '')[:32000],newer=newer)
    if not newer:return result
    name='SSDGentleRefresh_'+tag+'.exe'
    url='https://github.com/'+RELEASE_REPO+'/releases/download/'+tag+'/'+name
    assets=[a for a in data['assets'] if a.get('name')==name]
    if data.get('immutable') is not True or len(assets)!=1:raise ValueError('Invalid release')
    asset=assets[0]
    size=asset.get('size')
    digest=asset.get('digest') or ''
    if (asset.get('browser_download_url')!=url or asset.get('state')!='uploaded' or
            type(size)!=int or not 0<size<=MAX_UPDATE or not re.fullmatch('sha256:[0-9a-f]{64}',digest)):
        raise ValueError('Invalid download metadata')
    return dict(result,name=name,url=url,size=size,sha256=digest[7:])

def update_directory():
    local=os.environ.get('LOCALAPPDATA','')
    if not os.path.isabs(local):
        raise PermissionError('Missing local application data directory')
    path=os.path.join(local,'SSDGentleRefresh','Updates')
    os.makedirs(path,exist_ok=True)
    return path


# SHA-256 fingerprints of approved DER signing certificates. Empty until enrollment.
SIGNERS12 = frozenset()


def check_publisher12(path):
    if not SIGNERS12:
        return
    literal = os.path.abspath(path).replace("'", "''")
    code = ("$s=Get-AuthenticodeSignature -LiteralPath '" + literal + "';"
            "if($s.Status -ne 'Valid' -or !$s.SignerCertificate){throw 'Signature'};"
            "$h=[Security.Cryptography.SHA256]::Create();"
            "[BitConverter]::ToString($h.ComputeHash($s.SignerCertificate.RawData)).Replace('-','')|ConvertTo-Json")
    try:
        fingerprint = ps113(code, 45)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise ValueError("Authenticode verification unavailable") from exc
    if not isinstance(fingerprint, str) or not re.fullmatch('[A-F0-9]{64}',fingerprint) or fingerprint not in SIGNERS12:
        raise ValueError("Unexpected update signer")


def verify_saved_update(path,info):
    st=os.lstat(path)
    if getattr(st,'st_file_attributes',0)&0x400 or st.st_size!=info['size']:
        raise ValueError('Unexpected update file')
    with open(path,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=info['sha256']:
            raise ValueError('SHA-256 on disk')
    if info.get('tag'):
        check_publisher12(path)

def verified_download(tag,folder,expected=None):
    if release_version(tag)<=release_version('v'+VERSION.split()[0]):raise ValueError('Version')
    info=latest_release()
    if tag!=info['tag'] or (expected is not None and expected!=info['sha256']):
        raise ValueError('Version changed')
    dest=os.path.join(folder,info['name'])
    if os.path.lexists(dest):raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        candidate=os.path.join(temp,'download.part')
        digest=hashlib.sha256()
        left=info['size']
        deadline=time.monotonic()+180
        with update_open(info['url']) as response,open(candidate,'xb') as f:
            if response.status!=200:raise ValueError('HTTP')
            while left:
                if time.monotonic()>deadline:raise TimeoutError()
                block=response.read(min(left,262144))
                if not block:raise ValueError('Incomplete download')
                f.write(block)
                digest.update(block)
                left-=len(block)
            if response.read(1) or digest.hexdigest()!=info['sha256']:
                raise ValueError('SHA-256')
        # Keep Windows Internet zone checks when opening the downloaded executable.
        with open(candidate+':Zone.Identifier','w',encoding='ascii') as zone:
            zone.write('[ZoneTransfer]\nZoneId=3\n')
        if SIGNERS12:
            signed = os.path.join(temp,'candidate.exe')
            os.rename(candidate,signed)
            candidate = signed
            verify_saved_update(candidate,info)
        os.rename(candidate,dest)  # Windows refuses to overwrite an existing destination.
        verify_saved_update(dest,info)
    return dest


# Windows self-update. Only an explicitly initialized stable copy is replaceable.
from pathlib import Path
STABLE_EXE = 'SSDGentleRefresh.exe'
UPDATE_TAG = 'v' + VERSION.split()[0]


def _app_binary():
    if not getattr(sys, 'frozen', False) or os.name != 'nt':
        raise ValueError('EXE only / Pouze v EXE')
    if is_admin():
        raise PermissionError('Restart as a standard user / Spusť jako běžný uživatel')
    exe = Path(sys.executable)
    if exe.resolve() != exe or not exe.is_absolute() or exe.drive.startswith('\\') or not exe.is_file():
        raise ValueError('Local executable required / Vyžaduje místní EXE')
    return exe


def _binary_info(file):
    st = os.lstat(file)
    if st.st_nlink != 1 or getattr(st, 'st_file_attributes', 0) & 0x400 or not 0 < st.st_size <= MAX_UPDATE:
        raise ValueError('Invalid executable / Neplatný soubor EXE')
    with open(file, 'rb') as f:
        return dict(size=st.st_size, sha256=hashlib.file_digest(f, 'sha256').hexdigest())


def _copy_binary(source, dest, info):
    verify_saved_update(source, info)
    # CopyFileW retains alternate streams including Zone.Identifier. Never overwrite.
    if not kernel32.CopyFileW(str(source), str(dest), True):
        raise ctypes.WinError(ctypes.get_last_error())
    verify_saved_update(dest, info)


def _cached_release(info):
    if not info.get('newer') or release_version(info['tag']) <= release_version(UPDATE_TAG):
        raise ValueError('Version')
    folder = Path(update_directory())
    file = folder / info['name']
    if not os.path.lexists(file):
        verified_download(info['tag'], str(folder), info['sha256'])
    verify_saved_update(file, info)
    return file


def _spawn_app(exe, *args):
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT='1')
    return subprocess.Popen([str(exe), *args], cwd=str(exe.parent), env=env,
                            close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW)


def _make_links(exe, desktop, menu):
    if not (desktop or menu):
        return
    # Paths are passed as data, never interpolated into PowerShell code.
    code = r"""
$ErrorActionPreference='Stop'
$ws=New-Object -ComObject WScript.Shell
foreach($name in @('Desktop','Programs')){
 if(($name -eq 'Desktop' -and $env:SGR_DESKTOP -ne '1') -or
    ($name -eq 'Programs' -and $env:SGR_MENU -ne '1')){continue}
 $dir=$ws.SpecialFolders.Item($name)
 if(-not $dir){throw 'Missing Windows special folder'}
 $file=Join-Path $dir 'SSD Gentle Refresh.lnk'
 if(Test-Path -LiteralPath $file){
  if((Get-Item -LiteralPath $file -Force).Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked shortcut'}
  $old=$ws.CreateShortcut($file)
  if([IO.Path]::GetFileName($old.TargetPath) -notmatch '^SSDGentleRefresh(_v[0-9.]+)?\.exe$'){throw 'Shortcut name in use'}
 }
 $tmp=Join-Path $dir ([guid]::NewGuid().ToString()+'.lnk')
 $link=$ws.CreateShortcut($tmp)
 $link.TargetPath=$env:SGR_EXE
 $link.WorkingDirectory=[IO.Path]::GetDirectoryName($env:SGR_EXE)
 $link.IconLocation=$env:SGR_EXE+',0'
 $link.Save()
 if(Test-Path -LiteralPath $file){[IO.File]::Replace($tmp,$file,[System.Management.Automation.Language.NullString]::Value)}
 else{[IO.File]::Move($tmp,$file)}
}
"""
    powershell = Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
    env = dict(os.environ, SGR_EXE=str(exe), SGR_DESKTOP=str(int(desktop)), SGR_MENU=str(int(menu)))
    result = subprocess.run([str(powershell), '-NoProfile', '-NonInteractive', '-Command', code],
                            env=env, capture_output=True, timeout=30, creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise OSError('Shortcut not saved. Check existing links. / Zkontroluj existující zástupce.')


def _stable_copy(source):
    target = source.with_name(STABLE_EXE)
    info = _binary_info(source)
    if not os.path.lexists(target):
        with tempfile.TemporaryDirectory(dir=source.parent) as temp:
            temp_exe = Path(temp)/STABLE_EXE
            _copy_binary(source, temp_exe, info)
            os.rename(temp_exe, target)
    if _binary_info(target) != info:
        raise FileExistsError('Different SSDGentleRefresh.exe exists / Ve složce už je jiná stálá verze')
    return target


def _swap_binary(source, target, old, new, timeout=25):
    deadline = time.monotonic() + timeout
    verify_saved_update(source, new)
    while True:
        if _binary_info(target) != old:
            raise ValueError('Target changed / Cíl se změnil')
        try:
            os.replace(source, target)
            return
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(.35)


def _stage_update(exe, info, cached):
    if exe.name.lower() != STABLE_EXE.lower():
        raise ValueError('Use the stable copy / Spusť stálou kopii')
    token = uuid.uuid4().hex
    stage = exe.parent / ('sgr20.update-' + token)
    stage.mkdir()
    try:
        _copy_binary(exe, stage/'Previous.exe', _binary_info(exe))
        _copy_binary(cached, stage/'Next.exe', info)
        return stage
    except Exception:
        for name in ('Next.exe','Previous.exe'):
            (stage/name).unlink(missing_ok=True)
        stage.rmdir()
        raise


def _start_worker(exe, stage, info, restart, keep):
    worker = stage/'Previous.exe'
    verify_saved_update(worker, _binary_info(exe))
    verify_saved_update(stage/'Next.exe', info)
    _spawn_app(worker, '--sgr-apply', info['tag'], info['sha256'],
               'restart' if restart else 'probe', 'keep' if keep else 'discard')


def _launch_checked(exe, stage, tag, restart, timeout=90):
    mode = '--sgr-restart' if restart else '--sgr-probe'
    child = _spawn_app(exe, mode, stage.name)
    ready = stage/'ready'
    deadline = time.monotonic()+timeout
    while time.monotonic() < deadline:
        if ready.is_file() and ready.read_text('ascii') == tag:
            if restart:
                time.sleep(1)
                return child.poll() is None
            return child.wait(timeout=20) == 0
        if child.poll() is not None:
            return not restart and child.returncode == 0 and ready.is_file() and ready.read_text('ascii') == tag
        time.sleep(.2)
    # Never terminate a process that might be handling a user's files.
    return False


def _replace_and_test(exe, stage, info, restart):
    backup = stage/'Previous.exe'
    old = _binary_info(backup)
    _swap_binary(stage/'Next.exe', exe, old, info)
    try:
        verify_saved_update(exe, info)
        if not _launch_checked(exe, stage, info['tag'], restart):
            raise RuntimeError('WebView2 startup failed / Spuštění WebView2 selhalo')
    except Exception:
        restore = stage/'Restore.exe'
        _copy_binary(backup, restore, old)
        try:
            if os.path.lexists(exe):
                _swap_binary(restore, exe, dict(size=info['size'],sha256=info['sha256']), old)
            else:
                os.rename(restore,exe)  # No overwrite on Windows.
            verify_saved_update(exe, old)
        except Exception as exc:
            raise RuntimeError('Manual recovery required / Ruční obnova: '+str(backup)) from exc
        raise


def _update_worker(tag, digest, mode, retention):
    worker = _app_binary()
    stage = worker.parent
    if (worker.name != 'Previous.exe' or not re.fullmatch(r'sgr20\.update-[a-f0-9]{32}',stage.name)
            or mode not in ('restart','probe') or retention not in ('keep','discard')):
        raise ValueError('Invalid update context')
    exe = stage.parent/STABLE_EXE
    if stage.resolve()!=stage or _binary_info(exe) != _binary_info(worker):
        raise ValueError('Different installation')
    # Never trust a file path or release digest supplied on the command line alone.
    info = latest_release()
    if not info['newer'] or info['tag'] != tag or info['sha256'] != digest:
        raise ValueError('Release changed / Vydání se změnilo')
    verify_saved_update(stage/'Next.exe',info)
    if (stage/'ready').exists():
        raise ValueError('Already used')
    _replace_and_test(exe, stage, info, mode=='restart')
    _atomic_write_json(str(stage/'success.json'),dict(previous=_binary_info(worker), keep=retention=='keep'))


def _prune_updates(exe):
    # Only remove a verified disposable backup of a successful transaction.
    for stage in exe.parent.glob('sgr20.update-*'):
        try:
            if not re.fullmatch(r'sgr20\.update-[a-f0-9]{32}',stage.name) or stage.resolve()!=stage:
                continue
            marker=stage/'success.json'
            if not marker.is_file() or marker.stat().st_size>512:
                continue
            data=json.loads(marker.read_text('utf8'))
            if data.get('keep') is not False or _binary_info(stage/'Previous.exe')!=data['previous']:
                continue
            (stage/'Previous.exe').unlink()
            (stage/'ready').unlink(missing_ok=True)
            marker.unlink()
            stage.rmdir()
        except (OSError,ValueError,TypeError,KeyError):
            continue


def recommend_file(candidate):
    metrics = candidate.get("metrics") or {}
    limit = metrics.get("threshold") or 0
    if candidate.get('avg') is None or candidate.get('p5') is None:return False
    if not limit or not metrics.get("repeat") or metrics.get("busy") or metrics.get("low_gain") or metrics.get('retry12'):
        return False
    return (candidate.get("avg",limit) < .6*limit or candidate.get("p5",limit) < .36*limit)

def low_gain_history(db,disk,path,size,mtime):
    rows = db.execute("""SELECT avg,after FROM files WHERE disk=? AND path=? AND size=?
        AND mtime=? AND status='refreshed' AND avg>0 AND after>0
        ORDER BY id DESC LIMIT 2""",(disk,path,size,str(mtime))).fetchall()
    return len(rows)==2 and all(after < avg*1.10 for avg,after in rows)

def outcome(rows):
    pairs=[r for r in rows if r['avg'] and r['after']]
    result=dict(paired=len(pairs),improved=0,flat=0,slower=0,unpaired=len(rows)-len(pairs))
    for row in pairs:
        ratio=row['after']/row['avg']
        key='improved' if ratio>1.05 else 'slower' if ratio<.95 else 'flat'
        result[key]+=row['size']
    for key in ('avg','p5','slow'):
        values=[(r[key],r['after_'+key]) for r in pairs if r.get(key)!=None and r.get('after_'+key)!=None]
        if values:
            reducer=sum if key=='slow' else statistics.mean
            result[key]=[round(reducer(series),1) for series in zip(*values,strict=True)]
    return result

def region_details(rows,extents,cluster,capacity,threshold):
    if not capacity or not cluster or not rows:return []
    cells={}
    index=0
    for vcn,length,lcn in extents:
        lo,hi=vcn*cluster,(vcn+length)*cluster
        while index<len(rows) and sum(rows[index][:2])<=lo:index+=1
        for i in range(index,len(rows)):
            offset,n,speed=rows[i]
            if offset>=hi:break
            start=max(lo,offset)
            end=min(hi,offset+n)
            if start>=end:continue
            base=lcn*cluster-lo
            first=(base+start)*8192//capacity
            last=(base+end-1)*8192//capacity
            for slot in range(max(first,0),min(8192,last+1)):
                item=cells.setdefault(slot,[speed,0,0,0])
                item[0]=min(item[0],speed)
                item[1]=max(item[1],n/max(.001,speed)/1000)
                item[2]+=int(speed<threshold)
                item[3]+=1
    return [[slot,round(v,1),round(ms,3),slow,total] for slot,(v,ms,slow,total) in cells.items()]

def project_regions(row,extra,resolution,metric):
    detail=extra.get('regions')
    if not detail:
        if resolution!=512 or metric!='speed':return
        for slot,speed in extra.get('cells',[]):yield slot,speed
        return
    for slot,speed,ms,slow,total in detail:
        if row['status']=='read_error' and metric!='errors':continue
        if metric=='speed':value=speed
        elif metric=='latency':value=ms
        elif metric=='age':value=max(0,(row['ts']-int(row['mtime'])/1e9)/86400)
        elif metric=='slow':value=100*slow/max(1,total)
        elif metric=='refresh' and row['status']=='refreshed':value=1
        elif metric=='errors' and row['status']=='read_error':value=1
        elif metric=='gain' and row['avg'] and row['after']:value=100*(row['after']/row['avg']-1)
        else:continue
        yield slot*resolution//8192,round(value,2)


# Read-only diagnostics. Byte ranges are half-open until displayed as LBAs.
LAT_MS=(.25,.5,1,2,4,8,16,32,64,128,256)
MAP_N=512
def lat_add(bins,ms):
    for i,edge in enumerate(LAT_MS):
        if ms<=edge:
            bins[i]+=1
            return
    bins[-1]+=1

def diag_block(mbs):
    # Choose one fixed request size per pass, aiming for ~4 ms per request.
    return min((1,2,4,8,16),key=lambda mb:abs(mb*1048576-max(0,mbs)*4000))*1048576

def diag_ioctl(handle,code,minimum):
    raw=ctypes.create_string_buffer(65536 if code==0x70050 else 1024)
    got=wt.DWORD()
    if not kernel32.DeviceIoControl(handle,code,None,0,raw,len(raw),ctypes.byref(got),None):
        raise ctypes.WinError(ctypes.get_last_error())
    if got.value<minimum:raise OSError("Incomplete disk metadata")
    return raw.raw[:got.value]

def diag_open(name,access,flags=0):
    h=kernel32.CreateFileW(name,access,FILE_SHARE_READ|FILE_SHARE_WRITE,None,OPEN_EXISTING,flags,None)
    if not is_valid_handle(h):raise ctypes.WinError(ctypes.get_last_error())
    return h

def diag_layout(root):
    v=resolve_volume_info(root)
    if v.get('is_subst') or not v.get('vol_guid') or len(v.get('phys_nums',[]))!=1 or v.get('drive_type') not in (2,3):
        raise ValueError("Vyžadován místní svazek na jednom disku / Single local disk required")
    h=diag_open(v['vol_guid'].rstrip('\\'),0)
    try:
        raw=diag_ioctl(h,IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS,32)
        count,num,start,length=struct.unpack_from('<I4xI4xqq',raw)
    finally:kernel32.CloseHandle(h)
    if count!=1 or [num]!=v['phys_nums'] or start<0 or length<=0:
        raise ValueError("Unsupported volume layout")
    return dict(disk=num,base=start,length=length,guid=v['vol_guid'],fs=v['fs_type'],vol_serial=v.get('vol_serial'))

def diag_geometry(h):
    sector,total=struct.unpack_from('<Iq',diag_ioctl(h,0x700A0,32),20)
    if sector not in (512,1024,2048,4096) or total<=0 or total%sector:
        raise ValueError("Invalid sector geometry")
    return sector,total

def diag_info(root):
    layout=diag_layout(root)
    h=diag_open(r"\\.\PhysicalDrive"+str(layout['disk']),0)
    try:
        sector,total=diag_geometry(h)
        try:
            # Hash only partition geometry and disk identifier, not padding or partition names.
            raw=diag_ioctl(h,0x70050,48)
            style,count=struct.unpack_from('<II',raw)
            if style not in (0,1) or not 1<=count<=512 or len(raw)<48+144*count:raise ValueError('layout')
            parts=[struct.unpack_from('<qq',raw,48+144*i+8) for i in range(count)]
            layout['layout_id']=hashlib.sha256(raw[:24 if style else 12]+x_json(parts).encode()).hexdigest()
        except (ValueError,OSError):layout['layout_id']=''

    finally:kernel32.CloseHandle(h)
    if layout['base']%sector or layout['base']+layout['length']>total:
        raise ValueError("Invalid disk extent")
    return dict(layout,sector=sector,total=total)

def diag_new():
    return dict(bins=[0]*(len(LAT_MS)+1),cells=[None]*MAP_N,retests=0,recovered=0,done=0,block=0)

def diag_slots(start,end,total):
    return range(start*MAP_N//total,(end-1)*MAP_N//total+1)

def diag_mark(data,start,end,ms):
    if not 0<=start<end<=data['total']:return
    for slot in diag_slots(start,end,data['total']):
        data['cells'][slot]=max(data['cells'][slot] or 0,round(ms,4))

def diag_index(data,path,rows,ext,cs):
    # Only ordinary single-extent NTFS volumes. Never infer a disk offset for sparse runs.
    if not cs or data.get('fs')!='NTFS' or not rows:return
    i=0
    for vcn,n,lcn in ext:
        if lcn<0 or vcn<0 or n<=0 or (lcn+n)*cs>data['length']:continue
        lo=vcn*cs
        hi=lo+n*cs
        while i<len(rows) and sum(rows[i][:2])<=lo:i+=1
        base=data['base']+lcn*cs-lo
        for j in range(i,len(rows)):
            off,size,speed=rows[j]
            if off>=hi:break
            if speed>0:
                diag_mark(data,base+max(lo,off),base+min(hi,off+size),size/1000/speed)
        if data['indexed']<100000:
            data['ranges'].append((base+lo,base+hi,path,lo))
            data['indexed']+=1
        else:data['truncated']=True

def diag_file_start(run):
    data=dict(diag_new(),ranges=[],indexed=0,truncated=False,block=run.cfg['block_mb']*1048576,
              target=run.cfg['target'],paired=0,pre=[0]*12,post=[0]*12)
    try:data.update(diag_info(run.root))
    except (OSError,ValueError,KeyError,TypeError):pass
    return data


AGE_EDGES=(30,90,180,365,730)
def data_age(stamp,mtime_ns):
    try:
        n=int(mtime_ns)
        if n>0 and n<=int(stamp*1e9):return int((stamp-n/1e9)//86400)
    except (ValueError,TypeError,OverflowError):pass
    return None

def age_allowed(stamp,mtime,minimum):
    days=data_age(stamp,mtime)
    return not minimum or (days is not None and days>=minimum)

def age_group(age):
    if age is None:return 6
    return sum(age>=d for d in AGE_EDGES)

def age_summary(rows):
    buckets=[[0,0,0,0,0,0] for _ in range(7)]
    for row in rows:
        a=age_group(data_age(row['ts'],row['mtime']))
        if not row['avg'] or row['avg']<=0:continue
        r=buckets[a]
        size=row['size']
        r[0]+=1
        r[1]+=size
        r[2]+=size/row['avg']
        r[3]+=size if row['lim'] and row['avg']<row['lim'] else 0
        if row['p5'] is not None:
            r[4]+=row['p5']
            r[5]+=1
    return [dict(count=n,size=size,avg=size/t if t else None,slow=100*slow/size if size else None,
                 p5=p5/c if c else None) for n,size,t,slow,p5,c in buckets]


def saved_seconds(size,before,after):
    if not before or not after or min(before,after)<=0:return None
    return size/1e6*(1/before-1/after)

def budget_plan(items,limit,mode,selective):
    if mode not in ('gain','small','balance') or not math.isfinite(limit) or limit<=0:raise ValueError('GiB')
    choices=[]
    for i,c in enumerate(items):
        m=c.get('metrics') or {}
        size=int(c['size'])
        if not c.get('enabled',True) or m.get('busy') or m.get('low_gain') or size<=0:continue
        cost=size
        if selective:
            cost=sum(b-a for a,b in c.get('ranges',[]) if 0<=a<b<=size)
            if not 0<cost<=size:continue
        if m.get('retry12'):continue
        if selective and m.get('cluster12'):
            cs=m['cluster12']
            cost=sum((hi-lo)*cs for lo,hi in x_clusters(c['ranges'],size,cs))
        gain=saved_seconds(size,c.get('avg'),m.get('threshold'))
        if not gain or gain<=0:continue
        key={'gain':-gain,'small':cost,'balance':-gain/cost}[mode]
        choices.append((key,-gain,i,cost))
    rows=[]
    total=0
    seconds=0
    for _,negative,i,cost in sorted(choices):
        if total+cost>limit:continue
        total+=cost
        seconds-=negative
        rows.append(dict(path=items[i]['path'],cost=cost,seconds=-negative,
                         source=items[i]['size'],ranges=len(items[i].get('ranges',[]))))
    return dict(rows=rows,bytes=total,seconds=seconds,considered=len(choices))

def detail_map(run):
    rows=run.blocks
    if not rows:return {}
    times=[n/1000/max(v,1e-9) for _,n,v in rows]
    ordered=sorted(times)
    # Keep a bounded sample of worst reads plus an overview spanning the entire file.
    step=max(1,(len(rows)+95)//96)
    tiles=[round(max(times[i:i+step]),4) for i in range(0,len(rows),step)]
    detail=[]
    for i in sorted(range(len(times)),key=times.__getitem__,reverse=True)[:32]:
        off,n,rate=rows[i]
        lba=None
        if run.cs and run.diag.get('fs')=='NTFS' and run.diag.get('sector'):
            for vcn,length,lcn in run.ext:
                if lcn>=0 and vcn*run.cs<=off<(vcn+length)*run.cs and (lcn+length)*run.cs<=run.diag['length']:
                    lba=(run.diag['base']+(lcn-vcn)*run.cs+off)//run.diag['sector']
                    break
        detail.append([off,n,round(rate,2),round(times[i],4),lba,run.trials.get(off,[])])
    return dict(step=step,tiles=tiles,worst=detail,fragments=len(run.ext) or None,
                p99=ordered[math.ceil(.99*len(times))-1] if len(times)>=100 else None,maximum=ordered[-1])


def matched_methods(db,disk):
    # Compare equal-size cohorts of distinct files with similar starting speeds.
    groups={}
    seen=set()
    sql="""select f.path,f.avg,f.after,f.size,f.extra,r.data from files f join runs r on f.run=r.id
           where f.disk=? and f.status='refreshed' and f.avg>0 and f.after>0 order by f.id desc"""
    for row in db.execute(sql,(disk,)):
        path=os.path.normcase(row['path'])
        if path in seen:continue
        meta=json.loads(row['extra'])
        if not meta.get('verified12'):continue
        seen.add(path)
        d=json.loads(row['data'])
        key='V4' if d['policy'].get('safe') else {'move':'V3','hybrid':'V2','replace':'V1'}.get(d['method'],'?')
        mb=d['block']
        size=x_bucket(row['size'])
        speed=int(row['avg']//250)*250
        cohort=groups.setdefault((mb,size,speed),{})
        cohort.setdefault(key,[]).append((row['after']/row['avg'],meta.get('cost',row['size'])))
    out=[]
    for (block,size,speed),methods in sorted(groups.items()):
        if len(methods)<2:continue
        count=min(len(group) for group in methods.values())
        for method,group in sorted(methods.items()):
            out.append(dict(block=block,band=size,mbs=speed,n=count,method=method,
                            gain=round((statistics.median(v[0] for v in group[:count])-1)*100,1),
                            written=sum(v[1] for v in group[:count])))
    return out

def retention_summary(db,disk):
    groups={}
    for row in db.execute('select data from due where disk=? and done=1',(disk,)):
        meta=json.loads(row['data'])
        if not meta.get('after') or not meta.get('measured') or not meta.get('before'):continue
        if not meta.get('created') or not meta.get('checked'):continue
        days=max(0,(meta['checked']-meta['created'])/86400)
        if days<.75:continue
        at=min((1,7,30,90,180),key=lambda d:abs(days-d))
        key=(at,meta.get('method12','?'),meta.get('block'))
        groups.setdefault(key,[]).append((days,meta['before'],meta['after'],meta['measured']))
    return [dict(days=k[0],method=k[1],block=k[2],n=len(v),values=[statistics.median(z) for z in zip(*v,strict=True)]) for k,v in sorted(groups.items())]


def method_stats(db,disk):
    result={}
    sql="""select f.avg,f.after,f.size,f.extra,r.data from files f join runs r on f.run=r.id
           where f.disk=? and f.status='refreshed' and f.avg>0 and f.after>0"""
    for row in db.execute(sql,(disk,)):
        meta=json.loads(row['extra'])
        if not meta.get('verified12'):continue
        d=json.loads(row['data'])
        key=('V4' if d['policy'].get('safe') else {'move':'V3','hybrid':'V2','replace':'V1'}.get(d['method'],'?'))
        group=result.setdefault((key,d['block']),dict(method=key,block=d['block'],count=0,size=0,cost=0,before=0,after=0))
        group['cost']+=meta.get('cost',row['size'])
        group['count']+=1
        group['size']+=row['size']
        for field in ('avg','after'):
            group['before' if field=='avg' else 'after']+=row['size']/1e6/row[field]
    return list(result.values())

def explain_run(d,ages):
    signs=[]
    samples=[d.get(k) or {} for k in ('before','after')]
    if any(x_health(s) for s in samples) or d.get('stats',{}).get('errors'):
        signs.append('health')
    if max(s.get('temp_c') or 0 for s in samples)>=65:signs.append('hot')
    if d.get('busy_skips') or d.get('busy12'):signs.append('busy')
    if d.get('recovered12') or d.get('stats',{}).get('jitter_files'):signs.append('jitter')
    if d.get('repeat12'):signs.append('persistent')
    young=[v for v in ages[:2] if v['count']>=3]
    old=[v for v in ages[4:6] if v['count']>=3]
    if young and old and statistics.mean(x['avg'] for x in old)<.65*statistics.mean(x['avg'] for x in young):
        signs.append('age')
    return signs or ['unknown']

GAME_SCOPE_KEYS=('game_root','game_roots','game_archives','game_saves','game_mods','game_check')
GAME_VETO='Herní výběr se změnil. Zopakuj Scan. / Game selection changed. Scan again.'


def game_selection(paths):
    """Return disjoint local roots and a common target for volume-bound operations."""
    if not isinstance(paths,list) or not paths:
        raise ValueError('Vyber složku / Select a folder')
    roots={}
    disk=None
    for raw in paths:
        if not isinstance(raw,str) or not re.match(r'^[A-Za-z]:[\\/]',raw) or ':' in raw[2:]:
            raise ValueError('Pouze místní složky / Local folders only')
        path=os.path.normpath(raw)
        key=os.path.normcase(path)
        if key in roots:continue
        if not os.path.isdir(path) or _inside_refresh_backup(path) or os.path.normcase(os.path.realpath(path))!=key:
            raise ValueError('Nedostupná nebo přesměrovaná složka / Missing or redirected folder: '+path)
        v=resolve_volume_info(path)
        guid=str(v.get('vol_guid') or '').upper()
        if not guid or v.get('is_subst') or v.get('drive_type') not in (2,3) or len(v.get('phys_nums',[]))!=1:
            raise ValueError('Pouze místní svazek / Local volume only')
        identity=(key[:2],guid,v['phys_nums'][0])
        if disk is not None and disk!=identity:
            raise ValueError('Vyber složky na jednom svazku. / Select folders on one volume.')
        disk=identity
        roots[key]=path
    kept=[]
    for key in sorted(roots,key=lambda k:(len(k),k)):
        if not any(key.startswith(parent.rstrip('\\')+'\\') for parent in kept):
            kept.append(key)
    paths=[roots[k] for k in kept]
    return dict(game_root=os.path.commonpath(paths),game_roots=paths)

def game_settings(cfg):
    root=cfg.get('game_root')
    return dict(game_root=root,game_roots=cfg.get('game_roots',[root] if root else []),
                **{k:bool(cfg.get(k,k!='game_archives')) for k in GAME_SCOPE_KEYS[2:]})

def game_options(cfg,target,apply=False):
    settings=game_settings(cfg)
    selection=game_selection(settings['game_roots'])
    if any(os.path.normcase(os.path.normpath(p))!=os.path.normcase(selection['game_root'])
           for p in (target,settings['game_root'] or '')):
        raise ValueError(GAME_VETO)
    settings.update(selection)
    if any(not os.path.basename(p) for p in settings['game_roots']) and not settings['game_archives']:
        raise ValueError('Celý disk vyžaduje filtr archivů. / Whole drive requires archive filter.')
    if (apply or settings['game_check']) and not game_guard(settings['game_roots']):
        raise ValueError('Zavři hry, klienty a aktualizace / Close games, launchers and updates')
    return settings

def game_private(path,opt=None):
    opt=opt or {}
    parts=set(os.path.normcase(path).replace('/','\\').lower().split('\\'))
    if parts & {'screenshots','cloud','shadercache'} or path.lower().endswith(('.log','.tmp','.part','.acf','.manifest')):
        return True
    if (opt.get('game_mods',True) or opt.get('safe')) and parts & {'mods','mod','workshop','plugins'}:
        return True
    return bool((opt.get('game_saves',True) or opt.get('safe')) and
                (parts & {'saves','savegames','savegame','saved','config','configs','settings','userdata','user data','profiles'}
                 or path.lower().endswith(('.sav','.save','.ini','.cfg','.json','.xml','.yaml','.db','.sqlite'))))

def game_dirs(root):
    if not root or not os.path.isabs(root) or root.startswith('\\\\'):return []
    try:
        if os.lstat(root).st_file_attributes & FILE_ATTRIBUTE_REPARSE_POINT:return []
        with os.scandir(root) as entries:
            return [e.path for e in entries if e.is_dir(follow_symlinks=False) and not e.stat(follow_symlinks=False).st_file_attributes&FILE_ATTRIBUTE_REPARSE_POINT][:1000]
    except OSError:return []

def game_library(extra=''):
    import winreg
    found={}
    def add(brand,path):
        if not isinstance(path,str) or not path or not re.match(r'^[a-zA-Z]:[\\/]',path) or not os.path.isdir(path):return
        path=os.path.normpath(path)
        if os.path.basename(path).lower() in ('launcher','directx','steamworks shared','redist','__installer','battle.net','ubisoft game launcher'):return
        if os.path.basename(path):found.setdefault(os.path.normcase(path),dict(name=os.path.basename(path),path=path,source=brand))
    def children(brand,folder):
        for p in game_dirs(folder):add(brand,p)
    def registry(hive,key,name):
        try:
            with winreg.OpenKey(hive,key) as k:return winreg.QueryValueEx(k,name)[0]
        except OSError:return ''
    def textfile(p):
        try:
            with open(p,encoding='utf-8-sig',errors='replace') as f:return f.read(2**20)
        except OSError:return ''
    pf=os.environ.get('ProgramFiles',r'C:\Program Files')
    pf86=os.environ.get('ProgramFiles(x86)',pf)
    steam=registry(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam','SteamPath') or os.path.join(pf86,'Steam')
    vdf=textfile(os.path.join(steam,'steamapps','libraryfolders.vdf'))
    for lib in [steam]+[s.replace('\\\\','\\') for s in re.findall(r'"path"\s+"([^"]+)"',vdf)]:
        children('Steam',os.path.join(lib,'steamapps','common'))
    epic=os.path.join(os.environ.get('ProgramData',r'C:\ProgramData'),r'Epic\EpicGamesLauncher\Data\Manifests')
    try:
        for name in os.listdir(epic)[:2000]:
            if name.endswith('.item'):
                try:add('Epic',json.loads(textfile(os.path.join(epic,name))).get('InstallLocation'))
                except (ValueError,TypeError,AttributeError):pass
    except OSError:pass
    for brand,folder in [('GOG','GOG Galaxy\\Games'),('Ubisoft','Ubisoft\\Ubisoft Game Launcher\\games'),('EA','EA Games'),
                         ('EA','Origin Games'),('Epic','Epic Games')]:
        for parent in (pf,pf86):children(brand,os.path.join(parent,folder))
    for base in (pf,pf86):
        for path in game_dirs(base):
            if os.path.isfile(os.path.join(path,'.build.info')):add('Battle.net',path)
    for sub,brand in [('GOG.com\\Games','GOG'),('Ubisoft\\Launcher\\Installs','Ubisoft')]:
        try:
            key='SOFTWARE\\WOW6432Node\\'+sub
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,key) as k:
                for i in range(min(winreg.QueryInfoKey(k)[0],1000)):
                    add(brand,registry(winreg.HKEY_LOCAL_MACHINE,key+'\\'+winreg.EnumKey(k,i),'path' if brand=='GOG' else 'InstallDir'))
        except OSError:pass
    if extra:
        if os.path.dirname(extra.rstrip('\\/')):add('+',extra)
        children('+',extra)
    return sorted(found.values(),key=lambda g:g['name'].lower())

def game_guard(root):
    # Best-effort process detection. Process query never includes user paths in the command.
    import subprocess
    try:
        exe=os.path.join(os.environ['SystemRoot'],r'System32\WindowsPowerShell\v1.0\powershell.exe')
        cmd="[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Process -ErrorAction SilentlyContinue | ForEach-Object {$_.Path}"
        r=subprocess.run([exe,'-NoProfile','-NonInteractive','-Command',cmd],timeout=10,capture_output=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        paths=r.stdout.decode('utf-8-sig',errors='replace').lower().splitlines()
        roots=[root] if isinstance(root,str) else root
        if not paths or any(p.startswith(os.path.normcase(folder).rstrip('\\')+'\\')
                            for folder in roots for p in paths):return False
        if any(os.path.basename(p) in ('steam.exe','epicgameslauncher.exe','eadesktop.exe','battle.net.exe','galaxyclient.exe','upc.exe','ubisoftconnect.exe','steamwebhelper.exe','xboxpcapp.exe','ealauncher.exe','rockstargameslauncher.exe','riotclientservices.exe') for p in paths):return False
        for folder in roots:
            steamapps=folder
            while os.path.basename(steamapps) and os.path.basename(steamapps).lower()!='steamapps':
                steamapps=os.path.dirname(steamapps)
            if not os.path.basename(steamapps):steamapps=os.path.join(folder,'steamapps')
            for name in ('downloading','temp'):
                if game_dirs(os.path.join(steamapps,name)):return False
        return True
    except (OSError,subprocess.SubprocessError,KeyError):return False



# Fixed, disjoint stripes. Store the exact byte counts, never infer coverage from a coloured cell.
def survey_plan(total,sector,depth):
    if depth not in (25,200,1000,10000) or total<=0 or sector<=0 or total%sector:
        raise ValueError("Invalid survey geometry")
    if depth==10000:return [(0,total)]
    units=total//sector
    want=max(1,units*depth//10000)
    count=min(512,max(1,want*sector//1048576))
    result=[]
    for i in range(count):
        lo=i*units//count
        hi=(i+1)*units//count
        n=(i+1)*want//count-i*want//count
        start=lo+(hi-lo-n)//2
        result.append((start*sector,(start+n)*sector))
    return result


def survey_key(d):
    return x_json([d.get(k) for k in ('disk','guid','base','length','sector','total','vol_serial','layout_id')])

def survey_snapshot(api,d):
    fields=('disk','guid','base','length','sector','total','vol_serial','layout_id','bins','cells','done',
            'goal','block','limit','retry','depth','retests','recovered','stamp','status','elapsed_ms',
            'counts','slow','first_hits','max_ms','last_seen','temp','model')
    item={k:d[k] for k in fields if k in d}
    item['updated']=int(time.time())
    with closing(x_db(api)) as db:
        db.execute('insert or replace into surveys values(?,?,?,?)',(survey_key(d),d['stamp'],item['updated'],x_json(item)))
        db.execute('delete from surveys where device=? and stamp not in (select stamp from surveys where device=? order by stamp desc limit 30)',(survey_key(d),survey_key(d)))
        db.commit()

def survey_history(api,info):
    with closing(x_db(api)) as db:
        return [json.loads(row[0]) for row in db.execute('select body from surveys where device=? order by stamp desc limit 30',(survey_key(info),))]

def survey_restore(api,info,stamp):
    rows=survey_history(api,info)
    d=next((x for x in rows if x['stamp']==stamp),None)
    if not d or survey_key(d)!=survey_key(info) or not info.get('layout_id') or d['depth']!=10000 or not 0<d['done']<info['total'] or d['status'] not in ('Stop','Running'):
        raise ValueError('Resume unavailable')
    if d['block'] not in [1048576*i for i in (1,2,4,8,16)] or d['done']%d['block'] or d['goal']!=info['total']:
        raise ValueError('Invalid checkpoint')
    if not (len(d['cells'])==len(d['counts'])==len(d['last_seen'])==MAP_N and sum(d['counts'])==d['done']):
        raise ValueError('Invalid coverage')
    return d

def survey_mark(d,lo,hi,ms):
    total=d['total']
    now=int(time.time())
    for slot in diag_slots(lo,hi,total):
        a=(slot*total+MAP_N-1)//MAP_N
        b=((slot+1)*total+MAP_N-1)//MAP_N
        d['counts'][slot]+=min(b,hi)-max(a,lo)
        d['last_seen'][slot]=now
    d['elapsed_ms']+=ms
    d['max_ms']=max(d['max_ms'],ms)
    d['slow']+=int(ms>d['limit'])

def diag_pass(data,read,check,report,adaptive,retry,limit):
    total=data['total']
    ranges=survey_plan(total,data.get('sector',512),data.get('depth',10000))
    data.update(goal=sum(end-start for start,end in ranges),limit=limit)
    for k in ('elapsed_ms','max_ms','slow','first_hits'):data.setdefault(k,0)
    for k in ('counts','last_seen'):data.setdefault(k,[0]*MAP_N)
    if adaptive:
        probe=min(4*1048576,total)
        times=[]
        for _ in range(3):
            check()
            times.append(read(0,probe))
        data['block']=diag_block(probe/1000/max(sorted(times)[1],.000001))
    skip=data['done']
    for start,end in ranges:
        pos=start+min(end-start,skip)
        skip-=pos-start
        while pos<end:
            check()
            n=min(data['block'],end-pos)
            data['at']=pos
            ms=read(pos,n)
            data['first_hits']+=int(ms>limit)
            if retry and ms>limit:
                data['retests']+=1
                samples=[ms]
                for _ in range(2):
                    check()
                    samples.append(read(pos,n))
                ms=sorted(samples)[1]
                data['recovered']+=int(ms<=limit)
            lat_add(data['bins'],ms)
            diag_mark(data,pos,pos+n,ms)
            survey_mark(data,pos,pos+n,ms)
            pos+=n
            data['done']+=n
            report(data)



def partition_offset(info,offset,n):
    start,size,sector=info['base'],info['length'],info['sector']
    if (start<0 or size<=0 or start+size>info['total'] or offset<0 or n<=0 or offset+n>size
            or any(v%sector for v in (start,size,offset,n))):
        raise ValueError('Invalid partition range')
    return start+offset

def diag_worker(api,root,info,block,limit,retry,depth=10000,resume=0,partition=False):
    data=dict(diag_new(),**info)
    data.update(block=block,limit=limit,retry=retry,depth=depth,status='Running',stamp=time.time_ns()//1000000)
    saved=thermal=0
    checkpoint=False
    h=buf=token=None
    last=0
    try:
        token,ok=acquire_physical_disk_mutex(info['disk'])
        if not ok or not token:raise ValueError("Disk busy")
        h=diag_open(r"\\.\PhysicalDrive"+str(info['disk']),GENERIC_READ,FILE_FLAG_NO_BUFFERING)
        if diag_geometry(h)!=(info['sector'],info['total']) or diag_info(root)!=info:
            raise ValueError("Disk changed")
        if partition:
            partition_offset(info,0,info['length'])
            if resume or depth!=10000:raise ValueError('Full partition only')
            data.update(total=info['length'],partition=True,target=root)
        initial=x_smart(root[:2])
        warn_read113(api,initial,data)
        if (initial.get('temp_c') or 0)>=70 or x_health(initial):raise ValueError('SMART / temperature')
        if resume:
            data=survey_restore(api,info,resume)
            block,limit,retry=data['block'],data['limit'],data['retry']
            data['status']='Running'
        checkpoint=not partition
        buf=AlignedBuffer(16*1048576)
        def read(off,n):
            if partition:off=partition_offset(info,off,n)
            count=wt.DWORD()
            if not kernel32.SetFilePointerEx(h,ctypes.c_int64(off),None,FILE_BEGIN):
                raise ctypes.WinError(ctypes.get_last_error())
            t=time.perf_counter()
            if not kernel32.ReadFile(h,buf.ptr,n,ctypes.byref(count),None):
                raise ctypes.WinError(ctypes.get_last_error())
            ms=(time.perf_counter()-t)*1000
            if count.value!=n:raise OSError("Short read at LBA "+str(off//info['sector']))
            return ms
        def report(d):
            nonlocal last,saved,thermal
            if time.monotonic()-last<.35:return
            if time.monotonic()-thermal>10:
                thermal=time.monotonic()
                if partition:
                    if diag_info(root)!=info:raise OSError('Partition changed')
                elif diag_layout(root)['guid']!=info['guid']:raise OSError('Volume changed')
                tel=x_smart(root[:2])
                d['temp']=tel.get('temp_c')
                d['model']=tel.get('model')
                warn_read113(api,tel,d)
                if (d['temp'] or 0)>=70 or x_health(tel):raise ValueError('SMART / temperature')
            if checkpoint and time.monotonic()-saved>=10:
                survey_snapshot(api,d)
                saved=time.monotonic()
            last=time.monotonic()
            with api._lock:
                api._diag_raw={k:v[:] if isinstance(v,list) else v for k,v in d.items()}
                api._progress.update(pct=d['done']*100/d['goal'],total_bytes=d['goal'],done_bytes=d['done'])
        diag_pass(data,read,lambda:check_pause_and_stop(api._stop_event,api._pause_event),report,not block,retry,limit)
        data['status']="OK"
    except StopRequested:data['status']="Stop"
    except Exception as exc:data['status']=f"Error · LBA {data.get('at',0)//info['sector']} · {exc}"
    finally:
        if h is not None:kernel32.CloseHandle(h)
        if buf:buf.close()
        if token:release_physical_disk_mutex(token)
        if checkpoint and data['done']:
            try:survey_snapshot(api,data)
            except Exception:data['status']+=' · history unavailable'
        with api._lock:
            api._diag_raw=data
            api._status='LBA · '+data['status']
            api._progress.update(pct=data['done']*100/data.get('goal',data['total']),total_bytes=data.get('goal',data['total']),done_bytes=data['done'])
            api._running=False
            api._worker_thread=None
            api._job_kind=''
            api._pause_event.clear()


"""Read-only SSD calibration. Reuse complete scans, never create benchmark files."""
import math
import statistics
import time


def link_key(d):
    return [str(d.get(k) or "").strip().upper() for k in
            ("model", "serial", "bus_type", "pcie_cur_gen", "pcie_cur_width")]


def calibrated(samples, block, device, peak, loaded=False):
    """Use one sample per file. Cap unusually fast medians by active PCIe lanes."""
    if loaded or (peak is not None and peak >= 60) or (device.get('temp_c') or 0)>=60 or not 1 <= block <= 256:
        return None
    speeds = sorted(v for n, v in samples if n >= max(32, block * 3) * 2**20
                    and isinstance(v, (int, float)) and math.isfinite(v) and 5 < v < 100000)
    if len(speeds) < 7:
        return None
    med = statistics.median(speeds)
    mad = statistics.median(abs(v - med) for v in speeds)
    if mad > med * .25 or speeds[len(speeds) * 3 // 4] > 1.65 * med:
        return None
    reference = speeds[int(.9 * (len(speeds) - 1))]
    avg = med * .5
    bus = str(device.get("bus_type", "")).upper()
    if bus in ("SATA", "ATA"):
        avg = min(avg, 280)
    gen, width = device.get("pcie_cur_gen"), device.get("pcie_cur_width")
    if bus not in ("USB", "ATA", "SATA") and gen in range(1, 7) and width in (1, 2, 4, 8, 12, 16, 32):
        avg = min(avg, (0, 100, 200, 400, 800, 1600, 3200)[int(gen)] * width)
    avg = max(1, round(avg))
    return dict(avg=avg, p5=round(.6 * avg, 1), reference=round(reference),
                median=round(med), count=len(speeds), block=block, key=link_key(device),
                peak=peak, ts=int(time.time()))


def valid_profile(profile, device, block, now):
    if not isinstance(profile,dict) or not all(isinstance(profile.get(k),(float,int)) and math.isfinite(profile[k])
        for k in ('block','count','median','avg','p5','ts','reference')) or not 0 <= now - profile["ts"] <= 30 * 86400:
        return False
    if profile["block"] != block or profile.get("key") != link_key(device) or profile["p5"]!=round(profile["avg"]*.6,1):
        return False
    return (any(profile["key"][:2]) and profile["count"] >= 7 and
            0 < profile["avg"] <= 50000 and (device.get("temp_c") or 0) < 60)


"""Paired measurements use file offsets projected onto the original allocation."""
import math
import statistics


def byte_map(rows, extents, cluster, capacity, threshold):
    if not cluster or not capacity or not threshold or not rows or not extents:
        return []
    cells = {}
    i = 0
    for vcn, length, lcn in extents:
        if lcn < 0:
            continue
        lo, hi = vcn*cluster, (vcn+length)*cluster
        while i < len(rows) and rows[i][0]+rows[i][1] <= lo:
            i += 1
        for j in range(i, len(rows)):
            offset, n, speed = rows[j]
            if offset >= hi:
                break
            if speed <= 0 or not math.isfinite(speed):
                continue
            shift = lcn*cluster-lo
            pos = max(offset, lo)+shift
            end = min(capacity, min(offset+n, hi)+shift)
            while pos < end:
                k = pos * 8192 // capacity
                stop = min(end, ((k+1)*capacity+8191)//8192)
                b = stop-pos
                cell = cells.setdefault(k, [0, 0, 0.0])
                cell[0] += b
                cell[1] += b * (speed < threshold)
                cell[2] += b/speed
                pos = stop
    return [[k, *vals] for k, vals in cells.items()]


def aggregate(result, extra, resolution, metric):
    pre = extra.get('bytes12') or []
    post = {r[0]: r[1:] for r in extra.get('post12', [])}
    for k, n, slow, duration in pre:
        if metric in ('after12', 'delta12') and (k not in post or post[k][0] != n):
            continue
        slot = k * resolution // 8192
        total = result.setdefault(slot, [0, 0, 0., 0])
        total[0] += n
        total[1] += slow
        total[2] += duration
        if k in post:
            total[3] += post[k][1]
        yield slot


def map_values(result, resolution, metric):
    cells = [None] * resolution
    for k, (n, slow, duration, post) in result.items():
        value = {'share12': slow*100/n, 'after12': post*100/n,
                 'delta12': (slow-post)*100/n, 'avg12': n/max(duration, 1e-10)}[metric]
        cells[k] = [round(value, 2), 0, n]
    return cells


def classify(before, avg, p5, limit, avg_only=False):
    if not before or not avg or not limit or (p5 is None and not avg_only):
        return 'unknown'
    if avg >= limit and (avg_only or p5 >= .6 * limit):
        return 'recovered'
    if avg > before*1.05:
        return 'improved'
    return 'regressed' if avg < before*.95 else 'slow'


def trend12(rows):
    if not rows:
        return None
    first = rows[0]
    if not first.get('identity') or not first.get('block') or not first.get('avg') or first.get('busy'):
        return None
    match = [r for r in rows[1:] if r.get('identity') == first['identity']
             and r.get('block') == first.get('block') and not r.get('busy')
             and r.get('avg') and first['ts'] > r['ts']]
    if not match:
        return None
    base = max(match, key=lambda row: row['avg'])
    pct = round((1 - first['avg']/base['avg'])*100, 1)
    return dict(pct=pct, days=(first['ts']-base['ts'])//86400, reference=base['avg'],
                current=first['avg'], repeated=bool(pct>=30 and len(match)>1
                    and match[0]['avg'] <= base['avg']*.7 and first['ts']-match[0]['ts'] >= 3600))


def response12(ratios):
    valid = [v for v in ratios if math.isfinite(v) and v > 0]
    if len(valid) < 3:
        return None
    median = statistics.median(valid[-10:])
    return {'samples': min(len(valid), 10), 'gain': round((median-1)*100, 1),
            'action': 'pause' if median < 1.1 else 'continue'}


def device12(root):
    try:
        if not root or not re.fullmatch(r'[A-Za-z]:\\',root):
            return {}
        d=query_drive_telemetry(root)
        if str(d.get('bus_type','')).upper()=='NVME':
            d=query_drive_telemetry(root,get_pcie_link_map())
        return d
    except Exception:
        return {}


def learn12(run):
    if (run.mode!='DRY-RUN' or run.cfg.get('full4') or not run.opt.get('history')
            or not run.opt.get('calibrate12') or not run.data.get('complete12')
            or run.data.get('warning') or run.opt.get('rate') or run.opt.get('repeat_blocks')):
        return
    try:
        vol=resolve_volume_info(run.root)
        if not vol.get('vol_guid') or queue_volume(vol)!=run.disk or len(vol.get('phys_nums',[]))!=1:
            return
        d=device12(run.root)
        if not d or x_health(d) or any(x_health(run.data[k]) for k in ('before','after')):
            return
        samples=run.db.execute("select size,avg from files where run=? and status='scan' and avg>0 order by size desc limit 512",(run.id,))
        result=calibrated(samples,run.cfg['block_mb'],d,run.data.get('peak_c'),
                          bool(run.data.get('busy12') or run.data.get('busy_skips') or any(x_busy(x) for x in run.data['io'])))
        if result and valid_profile(result,d,result['block'],time.time()):
            previous=run.db.execute('select data from calibration12 where disk=? and block=?',(run.disk,result['block'])).fetchone()
            if previous:
                past=json.loads(previous[0])
                if valid_profile(past,d,result['block'],time.time()) and result['median']<past['median']*.7:
                    run.log('Pokles mediánu přes 30 %. Ponechána původní kalibrace.','Median dropped over 30%. Keeping previous calibration.','warn')
                    return
            run.db.execute('insert or replace into calibration12 values(?,?,?)',(run.disk,result['block'],x_json(result)))
            run.data['calibration12']={k:v for k,v in result.items() if k!='key'}
    except Exception as exc:
        run.log('Kalibrace nedostupná · '+str(exc),'Calibration unavailable · '+str(exc),'warn')


def profile12(api,volume,block):
    if not getattr(api,'_opt20',{}).get('calibrate12') or not volume.get('vol_guid') or len(volume.get('phys_nums',[]))!=1:
        return None
    try:
        with closing(x_db(api)) as db:
            row=db.execute('select data from calibration12 where disk=? and block=?',(queue_volume(volume),int(block))).fetchone()
        if row:
            profile=json.loads(row[0])
            d=device12(volume.get('real_root'))
            if not x_health(d) and valid_profile(profile,d,int(block),time.time()):
                return {k:v for k,v in profile.items() if k!='key'}
    except Exception:
        pass
    return None


def game_sensitive12(path):
    parts=set(Path(os.path.normcase(path)).parts)
    return bool(parts & {'downloading','depotcache','appcache','compatdata','shadercache','userdata',
                         'webcache','manifests','.egstore','.battle.net','steamapps_temp','crashdumps'}
                or path.lower().endswith(('.acf','.manifest','.item','.vdf','.patch','.part','.resume',
                                         '.chunk','.mancpn','.egstore','.progress','.state','.torrent')))


def game_snapshot12(roots):
    # Compare launcher markers without modifying them or parsing user configuration.
    result={}
    for root in roots:
        for folder in (Path(root)/'steamapps',Path(root),*Path(root).parents):
            if folder.name.lower()=='steamapps' and folder.is_dir():
                for p in folder.glob('appmanifest_*.acf'):
                    st=p.lstat()
                    result[str(p)]=(st.st_size,st.st_mtime_ns,st.st_ino)
                break
        for name in ('.egstore','game.info','.build.info'):
            marker=Path(root)/name
            try:st=marker.lstat()
            except FileNotFoundError:continue
            result[str(marker)]=(st.st_size,st.st_mtime_ns,st.st_ino)
    return result


def watch_games12(run,force=False):
    if not getattr(run,'opt',{}).get('game_root') or not run.cfg['apply']:
        return
    roots=run.opt['game_roots']
    now=time.monotonic()
    try:
        if force or now>=getattr(run,'next_guard',0):
            if not game_guard(roots):
                raise MoveSafetyStop('Game / launcher · Steam, Epic, EA, Battle.net, GOG, Xbox, Ubisoft')
            run.next_guard=time.monotonic()+5
        if force or now>=getattr(run,'next_manifest',0):
            current=game_snapshot12(roots)
            if current!=getattr(run,'game_snapshot',current):
                raise MoveSafetyStop('Game manifest changed / Změna manifestu hry')
            run.game_snapshot=current
            run.data['launcher12']=dict(markers=len(current),checked=int(time.time()))
            run.next_manifest=time.monotonic()+1
    except OSError as exc:
        raise MoveSafetyStop('Game manifest · '+str(exc)) from exc


def paired12(run,rec):
    extra=run.measure
    extra['block12']=run.cfg['block_mb']
    extra['engine12']=rec.get('engine')
    extra['avg_only12']=run.cfg.get('avg_only',False)
    if not rec.get('sha_verified'):
        extra.pop('layout12',None)
        return
    try:
        st=os.lstat(to_win32_path(rec['path']))
        if st.st_size==rec['size'] and st.st_mtime_ns==rec['mtime_ns']:
            rec['identity']=x_fingerprint(st)
    except OSError:
        pass
    extra['id_after12']=rec.get('identity')
    extra['digest12']=rec.get('sha256')
    layout=extra.get('layout12')
    if layout and run.after_blocks and sum(b[1] for b in run.after_blocks)==rec['size']:
        extra['post12']=byte_map(run.after_blocks,layout,run.cs,run.capacity,extra.get('threshold'))
    if run.opt.get('game_root'):
        run.data['game_verified12']=run.data.get('game_verified12',0)+1


def recheck_maps12(db,rid):
    maps={}
    for path,done,data in db.execute("select path,done,data from due where json_extract(data,'$.origin')=? and json_extract(data,'$.manual12')=1 order by id",(rid,)):
        maps[path]=json.loads(data).get('post12',[]) if done==1 else []
    return maps


def effectiveness12(db,rid):
    summary=dict(total=0,sha=0,allocation=0,mapped=0,paired=0,unknown=0,recovered=0,improved=0,
                 slow=0,regressed=0,changed_id=0,eligible=0,verified=0,longterm=0,failed=0,bytes=0)
    checks={}
    for row in db.execute("select path,data,done from due where json_extract(data,'$.origin')=? order by id",(rid,)):
        meta=json.loads(row['data'])
        if row['done']==1 and meta.get('days',0)>=30:summary['longterm']+=1
        if meta.get('manual12'):checks[row['path']]=(row['done'],meta)
    before=after=0
    details=[]
    for f in db.execute("select * from files where run=? and status='refreshed'",(rid,)):
        extra=json.loads(f['extra'])
        summary['total']+=1
        alloc=extra.get('allocation') or {}
        if alloc.get('checked'):
            summary['mapped']+=1
            summary['allocation']+=int(alloc['matched']==alloc['checked'])
        if extra.get('verified12'):
            summary['sha']+=1
            if extra.get('id_after12') and extra.get('digest12'):
                summary['eligible']+=1
                summary['bytes']+=f['size']
            if f['avg'] and f['after']:
                summary['paired']+=1
                before+=f['size']/f['avg']
                after+=f['size']/f['after']
        if extra.get('id_before12') and extra.get('id_after12') and extra['id_before12']!=extra['id_after12']:
            summary['changed_id']+=1
        status='unknown'
        done,meta=checks.get(f['path'],(0,{}))
        if done==1:
            summary['verified']+=1
            status=classify(f['avg'],meta.get('measured'),meta.get('p5'),f['lim'],extra.get('avg_only12'))
        elif done==-1:
            summary['failed']+=1
        summary[status]+=1
        if len(details)<200 and (meta or extra.get('verified12')):
            details.append([f['path'],f['avg'],f['after'],meta.get('measured'),status])
    summary['gain']=round((before/after-1)*100,1) if after else None
    summary['details']=details
    return summary


def repeat_warning12(db,disk,path,size,mtime,identity):
    row=db.execute("""select data from due where disk=? and path=? and done=1
        and json_extract(data,'$.manual12')=1 order by id desc limit 1""",(disk,path)).fetchone()
    if not row:return False
    m=json.loads(row[0])
    return (m.get('identity') and m['identity']==identity and m.get('size')==size and m.get('mtime')==str(mtime) and
            classify(m.get('before'),m.get('measured'),m.get('p5'),m.get('limit'),m.get('avg_only')) in ('slow','regressed'))


class XRun:
    def __init__(self,api,cfg,drive):
        self.api,self.cfg,self.opt,self.drive=api,cfg,cfg['x20'],drive
        self.id=uuid.uuid4().hex
        self.db=x_db(api)
        self.disk=cfg['disk20']
        self.root=cfg['real_root']
        self.trials={}
        self.pre_bins=[0]*12
        self.diag=diag_file_start(self)
        self.cs=x_cluster_size(self.root)
        try:self.capacity=shutil.disk_usage(self.root).total
        except OSError:self.capacity=0
        self.power_at=self.deadline=0
        self.current=None
        self.low=False
        self.start=time.time()
        self.samples=[deque(maxlen=200) for _ in range(5)]
        self.last={}
        self.blocks=[]
        self.ext=[]
        self.capture=False
        self.measure={}
        self.comparisons=[]
        self.after_blocks=[]
        self.strict=self.opt['safe'] or self.opt['selective']
        self.load=XLoad(api._active_disk_phys if self.opt['load'] or (self.opt.get('calibrate12') and not cfg['apply']) else None)
        self.mode=cfg.get('xmode') or ('APPLY' if cfg['apply'] else 'DRY-RUN')
        self.data={'before':x_smart(drive),'bitlocker':x_bitlocker(drive),'cluster':self.cs,'capacity':self.capacity,
                   'status':'RUNNING','policy':self.opt,'block':cfg['block_mb'],'method':cfg['method'],'io':[]}
        self.db.execute('insert into runs values(?,?,?,?,?,?)',(self.id,int(self.start),self.disk,cfg['target'],self.mode,x_json(self.data)))
        self.db.commit()
        for row in self.db.execute('select avg,size from files where disk=? and avg>0 order by id desc limit 2000',(self.disk,)):
            b=self.samples[x_bucket(row['size'])]
            if len(b)<200:b.append(row['avg'])
        if self.opt['low']:self.low=bool(x_thread_priority(True))
        _X.run=self
    def log(self,cs,en,kind='info'):
        self.api._emit_log(_tr(self.api._lang,cs,en)+'\n',kind)
    def finish(self,stats,status):
        try:
            self.data.update(after=x_smart(self.drive),stats=stats,status=status,seconds=round(time.time()-self.start,1))
            for sample in (self.data['before'],self.data['after']):v4_peak(self,sample)
            if self.data.get('peak_c') is not None:stats['peak_c']=self.data['peak_c']
            if stats.get("move_mode"):
                self.data["hybrid_rows"]=hybrid_report(stats,self.api._lang)
            if self.opt['safe']:
                if x_unsafe(self.data['after']) and not self.data.get('alarm'):
                    v4_alarm(self,self.data['after'],'SMART / temperature')
                    self.api._emit_log(telemetry_message(self.data['after'],self.api._lang)+'\n','err')
                if self.data.get("alarm") or self.data.get("missing_telemetry"):
                    self.data["clean_scan4"]=False
                    self.data["warning"]=True
                    status=self.data["status"]=(status+' · ' if self.cfg['apply'] else '')+_tr(self.api._lang,"Varování V4. Zkontroluj SMART a opakuj Scan.",
                                                   "V4 warning. Check SMART and repeat Scan.")+" "+telemetry_message(self.data["after"],self.api._lang)
                if self.data.get('clean_scan4') and not self.data.get('alarm') and not self.data.get('missing_telemetry') and self.data['after']['temp_c']<70:
                    self.db.execute('delete from v4hold where disk=?',(self.disk,))
                self.data['v4_rows']=v4_summary(self.data,self.api._lang)
                for key in ('before','after'):
                    self.data[key]={k:v if not isinstance(v,float) or math.isfinite(v) else None for k,v in self.data[key].items()}
                if self.data.get('missing_telemetry'):
                    self.data['v4_rows'].append(('SMART',_tr(self.api._lang,'Neúplná telemetrie','Incomplete telemetry')))
                if self.data.get('alarm'):self.data['v4_rows'].append(('SMART',x_json(self.data['alarm'])))
                self.data['data_only4']=bool(self.cfg.get('data_only4'))
            learn12(self)
            self.data['thresholds']=[x_reference(s,self.cfg['threshold']) for s in self.samples]
            self.data['delta']={k:round(self.data['after'][k]-v,6) for k,v in self.data['before'].items()
                if isinstance(v,(float,int)) and isinstance(self.data['after'].get(k),(float,int))}
            self.data['program_gib']=round(stats.get('refreshed_bytes',0)/2**30,5)
            if self.cfg['apply']:
                pairs=[]
                for row in self.db.execute("select * from files where run=? and status='refreshed'",(self.id,)):
                    details=json.loads(row['extra'])
                    pairs.append(dict(size=row['size'],avg=row['avg'],p5=row['p5'],slow=details.get('slow'),
                                      after=row['after'],after_avg=row['after'],after_p5=details.get('after_p5'),
                                      after_slow=details.get('after_slow')))
                self.data['outcome']=outcome(pairs)
            if 'tb_written' in self.data['delta']:
                self.data['device_gib']=round(self.data['delta']['tb_written']*1e12/2**30,5)
            self.db.execute('update runs set data=? where id=?',(x_json(self.data),self.id))
            if self.cfg['apply']:
                self.api._review=dict(mode='APPLY',id=self.id,data=self.data)
            self.db.commit()
            if self.cfg['apply']:self.log('SMART po obnově • ','SMART after refresh • ')
            if self.cfg['apply']:self.api._emit_log('Δ '+x_json(self.data['delta'])+'\n','info')
        finally:
            self.diag['status']=status
            if self.cfg['apply']:
                self.api._diag_pair={k:self.diag[k] for k in ('paired','pre','post','target','block')}
            elif not self.cfg.get('xmode'):
                self.api._diag_files=self.diag
            _X.run=None
            if self.low:x_thread_priority(False)
            self.load.close()
            self.db.close()
    def low_gain(self,path,size,mtime):
        if not self.opt.get('skip_low'):return False
        return low_gain_history(self.db,self.disk,path,size,mtime)

    def skip_low(self,path,size,mtime):
        if not self.cfg['apply'] or not self.low_gain(path,size,mtime):return False
        self.data['low_gain_skipped']=self.data.get('low_gain_skipped',0)+1
        self.log('Malý přínos ve dvou obnovách • '+path,'Low gain in two refreshes • '+path,'warn')
        return True

    def before_file(self,p,size):
        self.current=None
        self.measure={}
        self.ext=[]
        self.pre_bins=[0]*12
        self.after_blocks=[]
        self.blocks=[]
        self.busy=False
        if x_excluded(p,self.opt):
            self.data['excluded']=self.data.get('excluded',0)+1
            return False
        if self.cfg['apply'] and self.opt['interval']:
            hit=self.db.execute("select 1 from files where disk=? and path=? collate nocase and status like 'refreshed%' and ts>? limit 1",
                (self.disk,p,int(time.time())-86400*self.opt['interval'])).fetchone()
            if hit:
                self.data['interval_skips']=self.data.get('interval_skips',0)+1
                return False
        d=self.load.sample()
        if d:
            if len(self.data['io'])<500 and (not self.data['io'] or self.data['io'][-1]!=d):self.data['io'].append(d)
            self.api._live20=d
        self.busy=x_busy(d)
        if self.busy and not self.opt.get('load'):
            self.data['busy12']=self.data.get('busy12',0)+1
            return True
        if self.busy:
            self.log('Disk je vytížený, měření odkládám.','Busy disk, delaying measurement.','warn')
            for _ in range(10):
                if self.api._stop_event.wait(1):raise StopRequested()
                check_pause_and_stop(self.api._stop_event,self.api._pause_event)
                if not x_busy(self.load.sample()):break
            else:
                self.data['busy_skips']=self.data.get('busy_skips',0)+1
                return False
        return True
    def limit(self,size):
        return x_reference(self.samples[x_bucket(size)],self.cfg['threshold']) if self.opt['adaptive'] else self.cfg['threshold']
    def start_capture(self):
        self.blocks=[]
        self.trials={}
        self.ext=[]
        self.capture=True
    def result(self,p,size,mtime,avg,p5,threshold,repeat=False,spans=None):
        self.capture=False
        for _,n,v in self.blocks:
            if v>0:lat_add(self.diag['bins'],n/1000/v)
        if self.opt['history'] and self.diag.get('total'):
            diag_index(self.diag,p,self.blocks,self.ext,self.cs)
        old=self.db.execute('select avg from files where disk=? and path=? and size=? and avg>0 order by id desc limit 1',(self.disk,p,size)).fetchone()
        speeds=[r[2] for r in self.blocks]
        score=x_score(avg,p5,speeds,threshold,old[0] if old else None,repeat,self.busy)
        if (self.data['before'].get('temp_c') or 0)>=60:score=max(0,score-5)

        if not self.busy:self.samples[x_bucket(size)].append(avg)
        self.measure=dict(threshold=threshold,score=score,slow=sum(v<threshold for v in speeds),count=len(speeds),
            worst=round(min(speeds),2) if speeds else None,repeat=repeat,busy=self.busy,ranges=spans or [],
            cells=x_blocks_to_map(self.blocks,self.ext,self.cs,self.capacity))
        self.measure['regions']=region_details(self.blocks,self.ext,self.cs,self.capacity,threshold)
        self.measure.update(id_before12=getattr(self,'scan_id',None),block12=self.cfg['block_mb'],cluster12=self.cs,
                            bytes12=byte_map(self.blocks,self.ext,self.cs,self.capacity,threshold))
        if self.ext and len(self.ext)<=16384:self.measure['layout12']=self.ext
        self.measure['retry12']=bool(repeat_warning12(self.db,self.disk,p,size,mtime,getattr(self,'scan_id',None)))
        self.measure['low_gain']=self.low_gain(p,size,mtime)
        if self.opt['history'] and self.blocks and self.mode!='VERIFY':
            self.measure['detail12']=detail_map(self)
            self.measure['detail12']['identity']=getattr(self,'scan_id',None)
        self.data['busy12']=self.data.get('busy12',0)+int(self.busy)
        self.data['repeat12']=self.data.get('repeat12',0)+int(bool(repeat))
        self.data['recovered12']=self.diag['recovered']
        self.save(p,size,mtime,avg,p5,None,'scan')
    def save(self,path,size,mtime,avg,p5,after,status):
        if not self.opt['history'] and status in ('scan','read_error'):return
        self.db.execute('insert into files(run,ts,disk,path,size,mtime,avg,p5,score,lim,after,status,extra) values(?,?,?,?,?,?,?,?,?,?,?,?,?)',
           (self.id,int(time.time()),self.disk,path,size,str(mtime),avg,p5,self.measure.get('score'),self.measure.get('threshold'),after,status,x_json(self.measure)))
        if self.db.total_changes%32==0:self.db.commit()
    def phase(self,stage,**extra):
        self.current.update(extra)
        self.current['events'].append([stage,int(time.time())])
        self.db.execute('update journal set stage=?,data=?,closed=? where id=?',
                        (stage,x_json(self.current),int(stage=='COMPLETED'),self.jid))
        self.db.commit()
    def begin(self,p,method,size,mtime):
        self.current={'events':[],'safe':self.opt['safe'],'disk':self.disk,'size':size,'mtime':str(mtime),'method':method,'target':self.cfg['target']}
        self.jid=self.db.execute('insert into journal(run,path,ts,stage,data) values(?,?,?,?,?)',
            (self.id,p,int(time.time()),'DISCOVERED','{}')).lastrowid
        self.phase('DISCOVERED')
        self.phase('SCANNED')
    def complete(self,rec):
        if not self.current:return
        p=rec['path']
        self.measure['sha']=rec.get('sha_status')
        if rec.get('after_avg') is not None and rec.get('before_avg') and rec['after_avg']<=rec['before_avg']:
            self.data['no_gain']=self.data.get('no_gain',0)+1
            self.log('Bez zlepšení • '+p,'No improvement • '+p,'warn')
        if rec.get('sha_verified') and self.after_blocks:
            if sum(self.pre_bins)==len(self.after_blocks) and sum(r[1] for r in self.after_blocks)==rec['size']:
                self.diag['paired']+=1
                for i,count in enumerate(self.pre_bins):self.diag['pre'][i]+=count
                for _,n,v in self.after_blocks:
                    if v>0:lat_add(self.diag['post'],n/1000/v)
            speeds=[v for _,n,v in self.after_blocks if n>=min(MIN_P5_BLOCK_BYTES,self.cfg['block_mb']*2**20)]
            self.measure['after_p5']=compute_p5(speeds or [v for _,_,v in self.after_blocks])
            self.measure['after_slow']=sum(v<self.measure.get('threshold',self.cfg['threshold']) for _,_,v in self.after_blocks)
        if rec.get('sha_verified') and rec.get('before_avg') and rec.get('after_avg'):
            self.comparisons.append(rec['after_avg']/rec['before_avg'])
        paired12(self,rec)
        adaptive=response12(self.comparisons)
        if adaptive:
            self.data['adaptive12']=adaptive
            self.api._live20=dict(self.api._live20 or {},adaptive12=adaptive)
            if len(self.comparisons)==3 or len(self.comparisons)%10==0:
                self.log(f"Zisk {adaptive['gain']} % · "+("zvaž pauzu" if adaptive['action']=='pause' else "pokračovat"),
                         f"Gain {adaptive['gain']}% · "+("consider pausing" if adaptive['action']=='pause' else "continue"))
            if self.opt.get('pause12') and adaptive['action']=='pause' and not self.data.get('paused12'):
                self.data['paused12']=True
                self.pause_requested12=True
        self.measure.update(verified12=bool(rec.get('sha_verified')),cost=rec.get('moved_bytes',rec['size']))
        delta=saved_seconds(rec['size'],rec['before_avg'],rec.get('after_avg'))
        if rec.get('sha_verified') and delta is not None:
            self.data['saved_seconds']=self.data.get('saved_seconds',0)+delta
        self.save(p,rec['size'],rec['mtime_ns'],rec['before_avg'],rec.get('before_p5'),rec.get('after_avg'),'refreshed')
        if rec.get('sha_verified'):self.phase('FINAL_VERIFIED',sha=rec.get('sha256',''))
        if (self.opt['delay'] or self.opt['reboot'] or self.opt.get('long_term')) and rec.get('sha_verified'):
            check=dict(identity=rec.get('identity'),safe=self.opt['safe'],size=rec['size'],mtime=str(rec['mtime_ns']),sha=rec['sha256'],target=self.cfg['target'],
                       origin=self.id,block=self.cfg['block_mb'],before=rec['before_avg'],after=rec.get('after_avg'))
            days=([1,7] if self.opt['delay'] else [])+([30,90,180] if self.opt.get('long_term') else [])+([0] if self.opt['reboot'] else [])
            for day in days:
                delta=day*86400
                check.update(days=day,created=int(time.time()),method12='V4' if self.opt['safe'] else {'replace':'V1','hybrid':'V2','move':'V3'}.get(self.cfg['method'],'?'))
                self.db.execute('insert into due(disk,path,due,boot,data) values(?,?,?,?,?)',
                    (self.disk,p,int(time.time())+delta,x_boot() if not delta else '',x_json(check)))
        self.phase('COMPLETED')
        if self.opt.get('stop_low') and len(self.comparisons)>=10 and statistics.median(self.comparisons[-10:])<1.10:
            self.data['stop_low']=True
            self.api._stop_event.set()
            self.log('Zastavuji • medián přínosu 10 obnov pod 10 %','Stopping • median gain below 10% over 10 refreshes','warn')
        self.current=None
    def recheck(self,items,buf,block):
        for row in items:
            p=row['path']; meta=json.loads(row['data'])
            check_pause_and_stop(self.api._stop_event,self.api._pause_event)
            if not self.before_file(p,meta['size']):
                if meta.get('manual12'):self.db.execute('update due set done=-1 where id=?',(row['id'],))
                else:self.db.execute('update due set due=? where id=?',(int(time.time())+3600,row['id']))
                self.db.commit()
                continue
            try:
                win=to_win32_path(p)
                st=os.lstat(win)
                if meta.get('identity') and meta['identity']!=x_fingerprint(st):raise ValueError('File ID')
                if meta.get('safe') and v4_excluded(p,self.opt):raise ValueError('V4')
                if str(st.st_mtime_ns)!=meta['mtime'] or st.st_size!=meta['size'] or x_disk_id(resolve_volume_info(p))!=self.disk:
                    raise ValueError('Changed')
                if is_cloud_entry(getattr(st,'st_file_attributes',0),getattr(st,'st_reparse_tag',0)) or getattr(st,'st_file_attributes',0)&FILE_ATTRIBUTE_REPARSE_POINT:
                    raise ValueError('Cloud or redirected')
                if getattr(self,'guard12',None):self.guard12(p)
                with x_locked(win,x_fingerprint(st)):
                    self.start_capture()
                    avg,p5,_,total,digest=scan_file_blocks(win,buf,block,self.api._stop_event,self.api._pause_event,compute_sha=True,
                        file_size_hint=st.st_size,scan_identity=x_fingerprint(st),progress_cb=lambda frac,phase:self.guard12(p) if getattr(self,'guard12',None) else None)
                    if total!=st.st_size or not digest:raise ValueError('Incomplete read')
                    if digest!=meta['sha']:
                        self.data['recheck_mismatch']=self.data.get('recheck_mismatch',0)+1
                        self.log('Neshoda SHA-256 • '+p,'SHA-256 mismatch • '+p,'err')
                        raise ValueError('SHA-256')
                    if meta.get('manual12') and meta.get('origin'):
                        original=self.db.execute("select extra from files where run=? and path=? and status='refreshed' order by id desc limit 1",(meta['origin'],p)).fetchone()
                        if original:
                            e=json.loads(original[0])
                            volume=x_disk_report(self.db,meta['origin'])
                            if e.get('layout12') and meta.get('identity')==e.get('id_after12') and sum(b[1] for b in self.blocks)==st.st_size:
                                meta['post12']=byte_map(self.blocks,e['layout12'],e.get('cluster12'),volume['data'].get('capacity'),meta.get('limit'))
                    if meta.get('origin'):
                        self.db.execute("update due set data=? where id=?",(x_json(dict(meta,measured=round(avg,1),p5=p5,checked=int(time.time()))),row['id']))
                    self.scan_id=x_fingerprint(st)
                    self.result(p,st.st_size,st.st_mtime_ns,avg,p5,meta.get('limit') or self.limit(st.st_size))
                    self.db.execute("update files set status='verified' where id=last_insert_rowid() and run=?",(self.id,))
                    gain=round((avg/meta['after']-1)*100,1) if meta.get('after') else None
                    self.log(f'Kontrola {avg:.0f} MB/s • Δ {gain}% • {p}',f'Recheck {avg:.0f} MB/s • Δ {gain}% • {p}')
                    self.db.execute('update due set done=1 where id=?',(row['id'],))
                    self.data['verified12']=self.data.get('verified12',0)+1
                    if getattr(self,'verified_progress12',None):self.verified_progress12(p,total)
            except (OSError,ValueError,SourceModifiedError) as e:
                self.log(f'Kontrola přeskočena {e} • {p}',f'Recheck skipped {e} • {p}','warn')
                self.db.execute('update due set done=-1 where id=?',(row['id'],))
            self.db.commit()


def x_manifest(api):
    path=os.path.join(api._data_dir,'sgr20.options.json')
    if not os.path.isfile(path):return dict(X_DEFAULTS)
    try:
        with open(path,encoding='utf8') as f:return x_options(json.load(f))
    except Exception:return dict(X_DEFAULTS,diagnostic=True)

def x_verified_ranges(run,win,buf,block,threshold):
    slow=x_ranges(run.blocks,threshold,sum(x[1] for x in run.blocks),block)
    confirmed=[]
    for a,b in slow:
        for i in range(a,b,block):
            check_pause_and_stop(run.api._stop_event,run.api._pause_event)
            val=confirm_slow_zone(win,i,buf,block)
            if val<threshold and run.opt.get('repeat_blocks'):
                check_pause_and_stop(run.api._stop_event,run.api._pause_event)
                val=max(val,confirm_slow_zone(win,i,buf,block))
            if 0<val<threshold:
                if confirmed and confirmed[-1][1]==i:confirmed[-1][1]=min(b,i+block)
                else:confirmed.append([i,min(b,i+block)])
    return confirmed

def x_file_hash(p):
    digest=hashlib.sha256()
    with open(p,'rb') as f:
        for data in iter(lambda:f.read(2**20),b''):digest.update(data)
    return digest.hexdigest()

def x_disk_report(db,rid):
    row=db.execute('select * from runs where id=?',(rid,)).fetchone()
    if not row:return None
    r=dict(row);r['data']=json.loads(r['data'])
    return r

def x_files(db,rid,limit=500):
    return [dict(row) for row in db.execute('select * from files where run=? order by score desc,id desc limit ?',(rid,limit))]


def route_move12(method,links,path):
    return method == "move" or (method == "hybrid" and (links > 1 or is_system_move_path(path)))


def hybrid_report(stats,lang):
    fields = [
        ("V1 Replace + SHA","V1 Replace + SHA","replaced_files","replace_bytes"),
        ("Move + SHA","Move + SHA","verified_moves","verified_move_bytes"),
        ("Move bez SHA","Move without SHA","unchecked_moves","unchecked_bytes"),
        ("Náhradní Move (včetně čekajících)","Fallback Move incl. pending","fallback_files","fallback_bytes"),
        ("Dokončeno ve druhém průchodu","Completed in second pass","retry_success","retry_bytes"),
        ("Ověřeno bez zápisu","Verified without writing","verify_only","verify_bytes"),
        ("Čeká na SHA","Awaiting SHA","pending_verify","pending_bytes"),
        ("Čeká na Move","Waiting for Move","waiting_move","waiting_bytes"),
        ("Nedostupné po pokusech","Still locked","still_locked","locked_bytes"),
        ("Neshoda SHA","SHA mismatch","integrity_errors","integrity_bytes"),
    ]
    return [(_tr(lang,cs,en),stats.get(c,0),stats.get(b,0)/2**30) for cs,en,c,b in fields
            if stats.get("move_mode")=="V2" or c not in ("replaced_files","fallback_files","waiting_move")]


def x_report_html(db,rid,lang):
    r=x_disk_report(db,rid)
    def esc(s):return html.escape(str(s if s is not None else '—'))
    def tr(a,b):return _tr(lang,a,b)
    def table(labels,rows):
        return '<table><tr>'+''.join('<th>'+esc(x)+'</th>' for x in labels)+'</tr>'+''.join('<tr>'+''.join('<td>'+esc(y)+'</td>' for y in row)+'</tr>' for row in rows)+'</table>'
    d=r['data']
    content='<!doctype html><meta charset=utf-8><title>SSD Gentle Refresh 12.0</title><style>body{font:15px Segoe UI,sans-serif;color:#142838;margin:4%}table{border-collapse:collapse;width:100%}td,th{padding:7px;border-bottom:1px solid #ccd7df;text-align:left;overflow-wrap:anywhere}th{background:#e2f2fa}h2{color:#036481}</style>'
    content+='<h1>SSD Gentle Refresh 12.0 · '+esc(r['mode'])+'</h1><p>'+esc(datetime.datetime.fromtimestamp(r['ts']))+' · '+esc(r['target'])+' · '+esc(d.get('status'))+'</p>'
    content+=table(['SSD Lab',tr('Hodnota','Value')],[(k,d.get(k,0)) for k in ('seconds','excluded','interval_skips','busy_skips','no_gain','program_gib')])
    if d.get("stats",{}).get("move_mode"):
        content+=table([d["stats"]["move_mode"],tr("Počet","Count"),"GiB"],[(name,count,f"{amount:.3f}") for name,count,amount in hybrid_report(d["stats"],lang)])
        st=d["stats"]
        content+='<p>'+tr("Ověřené clustery","Verified clusters")+' · '+esc(st.get("verified_clusters",0))+' · '+tr("Fragmenty před a po","Fragments before and after")+' · '+esc(st.get("fragments_before",0))+' → '+esc(st.get("fragments_after",0))+'</p>'
    if r['mode']=='APPLY':
        summary=effectiveness12(db,rid)
        content+='<h3>'+tr('Účinnost obnovy','Refresh effectiveness')+'</h3>'+table(
            [tr('Ukazatel','Metric'),tr('Výsledek','Result')],[(k,v) for k,v in summary.items() if k!='details'])
        content+=table([tr('Soubor','File'),tr('Před','Before'),tr('Po','After'),tr('Přeměření','Recheck'),tr('Stav','Status')],summary['details'])
    if d.get('windows113'):
        win=d['windows113']
        pre,post=win.get('before',{}),win.get('after',{})
        content+='<h3>Windows</h3>'+table(['Windows',tr('Před','Before'),tr('Po','After')],[(k,pre.get(k),post.get(k)) for k in sorted(set(pre)|set(post))])
    if d.get('v4_rows'):
        content+='<h3>V4 System Safe</h3>'+''.join('<p>'+esc(k)+' · '+esc(v)+'</p>' for k,v in d['v4_rows'])
    content+='<p>Device GiB · '+esc(d.get('device_gib'))+'</p>'
    content+='<h2>SMART</h2>'+table(['SMART',tr('Před','Before'),tr('Po','After'),'Δ'],[[k,d['before'].get(k),d.get('after',{}).get(k),d.get('delta',{}).get(k)] for k in sorted(set(d['before'])|set(d.get('after',{})))])
    content+='<pre>'+esc(d.get('bitlocker',''))+'</pre>'+table([tr('Statistika','Statistic'),tr('Hodnota','Value')],d.get('stats',{}).items())
    content+='<p>'+tr('Host Writes zahrnuje i jiné procesy. Zápisy NAND a životnost jsou uvedeny jen při dostupném měření.','Host Writes includes other processes. NAND writes and wear require device support.')+'</p>'
    content+=table([tr('Cesta','Path'),'MiB','AVG MB/s','P5','Score',tr('Práh','Limit'),tr('Po','After'),tr('Změna','Change'),'Status'],
        ([f['path'],round(f['size']/2**20,2),f['avg'],f['p5'],f['score'],f['lim'],f['after'],('%+.1f%%'%((f['after']/f['avg']-1)*100)) if f['avg'] and f['after'] else None,f['status']] for f in db.execute('select * from files where run=?',(rid,))))
    if d.get("stats",{}).get("move_mode"):
        allocations=[]
        for f in db.execute("select path,extra from files where run=? and status='refreshed'",(rid,)):
            extra=json.loads(f["extra"])
            loc=extra.get("allocation")
            if loc:
                allocations.append([f["path"],loc["before"],loc["after"],loc["matched"],loc["checked"],extra.get("sha")])
        if allocations:
            content+='<h2>NTFS</h2>'+table([tr("Cesta","Path"),tr("Fragmenty před","Fragments before"),
                tr("Fragmenty po","Fragments after"),tr("Potvrzené clustery","Confirmed clusters"),
                tr("Požadované clustery","Requested clusters"),"SHA-256"],allocations)
    if d.get('outcome'):
        content+='<h2>'+tr('Přínos obnovy','Refresh results')+'</h2>'+table(['Metric','Value'],d['outcome'].items())
    return content
# ======================================================================================
# Backend API pro pywebview (Edge WebView2)
# ======================================================================================


def file_sampler(api,root,volume,depth,threshold,options):
    # A bounded, reproducible sample per age/size stratum. Never feed an Apply queue.
    import random
    rnd=random.Random(102)
    share=depth/10000
    token=buf=None
    data=dict(root=root,state='Index',eligible=0,read=0,skipped=0,slow=0,bytes=0,rows=[],depth=depth)
    start=time.time()
    buckets={}
    stats=api._empty_stats()
    try:
        token,ok=acquire_physical_disk_mutex(volume['phys_nums'][0])
        if not ok or not token:raise ValueError('Disk busy')
        scope={'selected_roots':options['game_roots']} if options.get('game_roots') else {}
        for path,size,mtime,*_ in iter_eligible_files(root,4*2**20,True,False,False,stats,
                                                      api._stop_event,api._pause_event,**scope):
            if x_excluded(path,options) or not age_allowed(start,mtime,options['min_age']):continue
            key=(age_group(data_age(start,mtime)),x_bucket(size))
            group=buckets.setdefault(key,[0,[]])
            group[0]+=1
            data['eligible']+=1
            pool=group[1]
            if len(pool)<512:pool.append((path,size,mtime))
            else:
                j=rnd.randrange(group[0])
                if j<512:pool[j]=(path,size,mtime)
            if data['eligible']%500==0:
                with api._lock:api._sample=dict(data)
        sample=[]
        for (age,_),(count,pool) in sorted(buckets.items()):
            rnd.shuffle(pool)
            sample.extend((age,*item) for item in pool[:math.ceil(count*share)])
        block=4*2**20
        buf=AlignedBuffer(block)
        data['state']='Scan'
        guard_at=0
        for i,(age,path,size,mtime) in enumerate(sample):
            check_pause_and_stop(api._stop_event,api._pause_event)
            if time.monotonic()>=guard_at:
                guard_at=time.monotonic()+10
                tel=x_smart(get_local_drive_letter(volume.get('real_root') or root))
                warn_read113(api,tel,data)
                if (tel.get('temp_c') or 0)>=70 or x_health(tel):raise ValueError('SMART / temperature')
            if x_disk_id(resolve_volume_info(root))!=x_disk_id(volume):raise ValueError('Disk changed')
            offset=rnd.randrange(size//block)*block
            try:
                st=os.lstat(path)
                identity=x_fingerprint(st)
                if st.st_size!=size or st.st_mtime_ns!=mtime:raise ValueError('Changed')
                with x_locked(path,identity):
                    first=confirm_slow_zone(path,offset,buf,block)
                    values=[first]
                    if first<threshold:
                        for _retry in range(2):
                            check_pause_and_stop(api._stop_event,api._pause_event)
                            values.append(confirm_slow_zone(path,offset,buf,block))
                    speed=statistics.median(values)
            except (ValueError,SourceModifiedError,PermissionError,FileNotFoundError):
                data['skipped']+=1
                continue
            data['read']+=1
            data['bytes']+=block*len(values)
            data['slow']+=int(speed<threshold)
            data['rows'].append([display_path(path),age,offset,round(first,2),round(speed,2)])
            data['rows']=sorted(data['rows'],key=lambda x:x[4])[:100]
            with api._lock:
                api._sample=dict(data,rows=data['rows'][:])
                api._progress.update(pct=100*(i+1)/len(sample),files_done=i+1,files_total=len(sample))
        data['state']='OK'
    except StopRequested:data['state']='Stop'
    except Exception as exc:data['state']='Error · '+str(exc)
    finally:
        if buf:buf.close()
        if token:release_physical_disk_mutex(token)
        with api._lock:
            api._sample=data
            api._running=False
            api._worker_thread=None
            api._job_kind=''
            api._status='Quick · '+data['state']
            api._pause_event.clear()




# Read-only file survey. Never feeds the write queue or an APPLY session.


def wide_tree(root,check,seen):
    stack=[to_win32_path(root)]
    while stack:
        folder=stack.pop()
        check(folder)
        try:
            attrs=os.lstat(folder).st_file_attributes
            if attrs & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
                yield folder,None,'redirect_dir'
                continue
            with os.scandir(folder) as entries:
                for e in entries:
                    check(e.path)
                    try:
                        st=e.stat(follow_symlinks=False)
                        flags=st.st_file_attributes
                        directory=bool(flags & 0x10)
                        if flags & (FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
                            yield e.path,st,'cloud_dir' if directory else 'cloud'
                        elif flags & FILE_ATTRIBUTE_REPARSE_POINT:
                            yield e.path,st,'redirect_dir' if directory else 'redirect'
                        elif directory:
                            stack.append(e.path)
                        elif not st.st_size:
                            yield e.path,st,'empty'
                        else:
                            st=os.lstat(e.path)
                            key=(st.st_dev,st.st_ino)
                            if st.st_nlink>1 and st.st_ino and key in seen:
                                yield e.path,st,'duplicate'
                            else:
                                yield e.path,st,''
                    except OSError:
                        yield e.path,None,'metadata'
        except OSError:
            yield folder,None,'directory'

def wide_worker(api,root,volume,threshold,block,thermal):
    lang=api._lang
    tr=lambda cs,en:_tr(lang,cs,en)
    stats=api._empty_stats()
    counts={}
    token=buf=stream=None
    last=guard_at=0
    used=0
    status=tr('Nedokončeno','Incomplete')
    path=root
    def tick(current):
        nonlocal last,guard_at
        check_pause_and_stop(api._stop_event,api._pause_event)
        now=time.monotonic()
        if now>=guard_at:
            guard_at=now+8
            v=resolve_volume_info(root)
            if queue_volume(v)!=queue_volume(volume) or v['phys_nums']!=volume['phys_nums']:
                raise RuntimeError(tr('Svazek se změnil','Volume changed'))
            d=x_smart(root[:2])
            warn_read113(api,d,stats)
            if x_health(d) or (d.get('temp_c') or 0)>=thermal:
                raise RuntimeError('SMART / '+str(thermal)+' °C')
        if now-last>=.25:
            last=now
            with api._lock:
                api._current_file=display_path(current)
                api._stats=dict(stats)
                api._progress.update(skipped=sum(n for n,_ in counts.values()),done_bytes=stats['scanned_bytes'],used_bytes=used,files_done=stats['scanned_files'])
    try:
        token,ok=acquire_physical_disk_mutex(volume['phys_nums'][0])
        if not ok or not token:raise RuntimeError('Disk busy')
        tick(root)
        api._reset_graph(threshold,root)
        with api._lock:
            api._diag_files={}
        if os.path.dirname(root)==root:
            used=shutil.disk_usage(root).used
        buf=AlignedBuffer(block)
        api._emit_log(tr('Všechny dostupné soubory · pouze čtení · beze změny fronty','All accessible files · read only · queue unchanged')+' · '+root+'\n')
        with api._csv_lock:
            stream=open(api._tmp_csv_path,'w',encoding='utf-8-sig',errors='replace',newline='')
            api._active_csv_file=stream
            writer=csv.writer(stream,delimiter=';')
            writer.writerow('index cum_gib size_mib avg_mb_s p5_mb_s after_avg_mb_s status engine path'.split())
        seen=set()
        for path,st,reason in wide_tree(root,tick,seen):
            name=display_path(path)
            size=st.st_size if st else 0
            avg=p5=None
            if not reason:
                if os.path.normcase(name)==os.path.normcase(api._tmp_csv_path):
                    reason='report'
                else:
                    try:
                        fp=x_fingerprint(st)
                        avg,p5,_,n,_=scan_file_blocks(path,buf,block,api._stop_event,api._pause_event,
                            use_backup_semantics=bool(api._privs.get('SeBackupPrivilege')),
                            file_size_hint=size,progress_cb=lambda *_:tick(path),lang=lang,scan_identity=fp,wide_read=True)
                        if n!=size or x_fingerprint(os.lstat(path))!=fp:
                            raise SourceModifiedError('Changed')
                    except SourceModifiedError:reason='changed'
                    except OSError as exc:
                        code=getattr(exc,'winerror',None)
                        if code in (23,1117,1167,1392,1393):raise RuntimeError(str(exc)) from exc
                        if code in (5,32,33):reason='locked'
                        else:
                            reason='read_error'
                            stats['errors']+=1
            if reason:
                avg=p5=None
                count,amount=counts.get(reason,(0,0))
                counts[reason]=(count+1,amount+size)
                if reason.startswith('cloud'):stats['cloud_skipped']+=1
                if reason=='locked':stats['locked_read_skipped']+=1
                if reason=='duplicate':stats['hardlink_dedup']+=1
            else:
                if st.st_nlink>1 and st.st_ino:seen.add((st.st_dev,st.st_ino))
                stats['scanned_files']+=1
                stats['scanned_bytes']+=size
                # Avoid classifying tiny files as refresh candidates based on open latency.
                cold=size>=block and (avg<threshold or p5<threshold*.6)
                if cold:
                    stats['cold_files']+=1
                    stats['cold_bytes']+=size
                reason='cold' if cold else 'ok'
                api._add_graph_point(dict(id=stats['scanned_files'],path=name,size_mib=size/2**20,
                    cum_gib=stats['scanned_bytes']/2**30,avg=avg,p5=p5,after_avg=None,status=reason,engine='Scan'))
            with api._csv_lock:
                api._csv_row_count+=1
                writer.writerow([api._csv_row_count,round(stats['scanned_bytes']/2**30,6),round(size/2**20,6),
                    avg,p5,None,reason,'Scan',name])
        status=tr('Průchod dokončen','Traversal finished') if not counts else tr('Dokončeno s výlukami','Finished with exclusions')
    except StopRequested:status=tr('Zastaveno','Stopped')
    except Exception as exc:
        stats['errors']+=1
        status=tr('Nedokončeno · ','Incomplete · ')+str(exc)
    finally:
        if stream is not None:
            with api._csv_lock:
                api._active_csv_file=None
                try:stream.close()
                except OSError:status+=' · CSV error'
        if buf:buf.close()
        if token:release_physical_disk_mutex(token)
        labels=dict(directory=('Nepřístupné složky','Inaccessible folders'),metadata=('Nedostupná metadata','Unavailable metadata'),
            cloud=('Offline soubory','Offline files'),cloud_dir=('Offline složky','Offline folders'),
            redirect=('Odkazy / řízené soubory','Reparse files'),redirect_dir=('Odkazy / řízené složky','Reparse folders'),
            empty=('Prázdné soubory','Empty files'),duplicate=('Další pevné odkazy','Extra hard links'),
            report=('Aktivní CSV','Active CSV'),locked=('Zamčeno / odepřeno','Locked / access denied'),
            changed=('Změněno','Changed'),read_error=('Chyba čtení','Read error'))
        inaccessible=sum(counts.get(k,(0,0))[0] for k in ('directory','cloud_dir','redirect_dir','metadata'))
        for key,(num,n) in sorted(counts.items()):
            val='' if key in ('directory','metadata','cloud_dir','redirect_dir','duplicate') else f' · {n/2**30:.3f} GiB'
            api._emit_log(tr(*labels[key])+f' · {num}'+val+'\n','warn')
        omitted=sum(n for k,(_,n) in counts.items() if k not in ('duplicate','directory','metadata','cloud_dir','redirect_dir'))
        summary=tr('Přečteno','Read')+f" {stats['scanned_files']} · {stats['scanned_bytes']/2**30:.2f} GiB"
        api._emit_log(status+' · '+summary+'\n'+tr('Nezměřené soubory se známou velikostí','Unmeasured files of known size')+f' · {omitted/2**30:.3f} GiB\n'+
            tr('Složky a položky neznámé velikosti','Folders and entries of unknown size')+f' · {inaccessible}\n'+
            tr('Podrobnosti v Export CSV. Fronta obnovy se nezměnila.','See Export CSV for details. Refresh queue unchanged.')+'\n','info')
        with api._lock:
            api._progress.update(mode='all_files',done_bytes=stats['scanned_bytes'],used_bytes=used,files_done=stats['scanned_files'],
                                 skipped=sum(n for n,_ in counts.values()),unknown=inaccessible,pct=None)
            api._stats=stats
            api._status=status+' · '+summary
            api._current_file=''
            api._running=False
            api._worker_thread=None
            api._job_kind=''
            api._pause_event.clear()


class DiagnosticAPI:
    def scan_all_files(self,root,threshold,block,thermal):
        try:
            if not isinstance(root,str) or not re.match(r'^[A-Za-z]:[\\/]',root) or ':' in root[2:]:
                raise ValueError('Local folder / Místní složka')
            root=os.path.abspath(root)
            if not os.path.isdir(root):raise ValueError('Folder / Složka')
            for p in (Path(root),*Path(root).parents):
                if os.lstat(p).st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
                    raise ValueError('Redirected or offline folder / Přesměrovaná nebo offline složka')
            v=resolve_volume_info(root)
            if v.get('is_subst') or not v.get('vol_guid') or len(v.get('phys_nums',[]))!=1 or v.get('drive_type') not in (2,3):
                raise ValueError('Local volume / Místní svazek')
            if type(block)!=int or not 1<=block<=256 or not 0<float(threshold)<1e6 or not 45<=int(thermal)<=95:
                raise ValueError('MB/s · MiB · °C')
            with self._lock:
                if self._running or self._starting or self._closing or self._probing:raise ValueError('Busy')
                self._stop_event.clear()
                self._pause_event.clear()
                self._pause_started_at=None
                self._paused_accum_s=0
                self._started_at=time.perf_counter()
                self._progress=dict(self._empty_progress(),mode='all_files')
                self._stats=self._empty_stats()
                self._running=True
                self._job_kind='all_files'
                self._status=_tr(self._lang,'Všechny dostupné soubory · pouze čtení','All accessible files · read only')
                self._current_file=root
                self._review={}
                try:
                    self._worker_thread=threading.Thread(target=wide_worker,args=(self,root,v,float(threshold),block*2**20,min(70,int(thermal))),daemon=True)
                    self._worker_thread.start()
                except Exception:
                    self._running=False
                    self._job_kind=''
                    self._worker_thread=None
                    raise
            return dict(ok=True)
        except Exception as exc:return dict(ok=False,error=str(exc))

    def quick_files(self,root='',depth=25,threshold=1000,game='',archives=False,selection=None):
        with self._lock:
            if not root:return dict(info=getattr(self,'_sample',{}),running=self._running and self._job_kind=='sample')
            if self._running or self._starting or self._closing or self._probing:return dict(error='Busy')
            if depth not in (25,200,1000) or not 0<threshold<1e6:return dict(error='Quick / MB/s')
            if not re.match(r'^[A-Za-z]:[\\/]',root) or not os.path.isdir(root):return dict(error='Local folder / Místní složka')
            v=resolve_volume_info(root)
            if v.get('is_subst') or not v.get('vol_guid') or len(v.get('phys_nums',[]))!=1 or v.get('drive_type') not in (2,3):
                return dict(error='Local volume / Místní svazek')
            opts=dict(self._opt20)
            if game:
                try:opts.update(game_options(dict(selection or {},game_root=game,game_archives=archives),root))
                except (ValueError,OSError) as exc:return dict(error=str(exc))
            self._pause_event.clear()
            self._stop_event.clear()
            self._pause_started_at=None
            self._paused_accum_s=0
            self._progress=self._empty_progress()
            self._stats=self._empty_stats()
            self._sample={}
            self._running=True
            self._job_kind='sample'
            self._status='Quick · '+root
            self._current_file=root
            try:
                self._worker_thread=threading.Thread(target=file_sampler,args=(self,root,v,depth,threshold,opts),daemon=True)
                self._worker_thread.start()
            except Exception:
                self._running=False
                self._job_kind=''
                self._worker_thread=None
                raise
            return dict(ok=True)


    def survey_view(self,root,stamp=0):
        v=self.diag_preview(root)
        if not v['ok']:return v
        rows=survey_history(self,v['info'])
        item=next((x for x in rows if x['stamp']==stamp),None) if stamp else (rows[0] if rows else None)
        visits=[0]*MAP_N
        slow=[0]*MAP_N
        last=[0]*MAP_N
        for row in rows:
            for i,ms in enumerate(row['cells']):
                if ms is not None:
                    visits[i]+=1
                    slow[i]+=int(ms>row['limit'])
                    last[i]=max(last[i],row['last_seen'][i])
        return dict(ok=True,rows=[[r[k] for k in ('stamp','updated','depth','done','total','status')] for r in rows],
                    item=item,visits=visits,slow=slow,last=last)

    def insight_view(self,target,rid='',query='',age=-1):
        vol=resolve_volume_info(target)
        disk=x_disk_id(vol)
        if not disk:return dict(error='Disk?')
        with closing(x_db(self)) as db:
            runs=[dict(row) for row in db.execute("select id,ts,mode,target from runs where disk=? and mode not in ('APPLY','VERIFY') order by rowid desc limit 100",(disk,))]
            chosen=next((r for r in runs if r['id']==rid),None) if rid else (runs[0] if runs else None)
            files=[]
            stats=[]
            signs=[]
            if chosen:
                rid=chosen['id']
                stats=age_summary(db.execute("select ts,size,mtime,avg,p5,lim from files where run=? and status='scan'",(rid,)))
                data=json.loads(db.execute("select data from runs where id=?",(rid,)).fetchone()[0])
                signs=explain_run(data,stats)
                for row in db.execute("select id,ts,path,size,mtime,avg,p5,score,lim from files where run=? and status='scan' order by score desc,id desc",(rid,)):
                    days=data_age(row['ts'],row['mtime'])
                    if (age!=-1 and age_group(days)!=age) or query.lower() not in row['path'].lower():continue
                    recent=db.execute("select max(ts) from files where disk=? and path=? and size=? and mtime=? and status='refreshed' and ts<=?",(disk,row['path'],row['size'],row['mtime'],row['ts'])).fetchone()[0]
                    files.append(dict(row,days=days,last=recent))
                    if len(files)>=200:break
            delays=[]
            for row in db.execute("select path,due,done,data from due where disk=? order by id desc limit 1000",(disk,)):
                x=json.loads(row['data'])
                if query.lower() not in row['path'].lower():continue
                delays.append(dict(path=row['path'],days=x.get('days'),due=row['due'],done=row['done'],measured=x.get('measured'),before=x.get('before'),after=x.get('after'),origin=x.get('origin','')[:8],ts=x.get('checked')))
                if len(delays)>=200:break
            return dict(runs=runs,chosen=chosen,ages=stats,files=files,signs=signs,delays=delays,methods=method_stats(db,disk),matched=matched_methods(db,disk),retention=retention_summary(db,disk))

    def insight_file(self,fid,index=-1):
        with closing(x_db(self)) as db:
            row=db.execute('select * from files where id=? and status=?',(int(fid),'scan')).fetchone()
            if not row:return dict(error='Scan?')
            details=json.loads(row['extra']).get('detail12')
            trend=[dict(r) for r in db.execute('select ts,status,avg,p5,after from files where disk=? and path=? order by id desc limit 20',(row['disk'],row['path']))]
        if index==-1:return dict(path=row['path'],detail=details,trend=trend)
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return dict(error='Busy')
            self._starting=True
        try:
            if not details or not 0<=index<len(details['worst']):return dict(error='Block?')
            win=to_win32_path(row['path'])
            st=os.lstat(win)
            if (not details.get('identity') or x_fingerprint(st)!=details['identity'] or x_disk_id(resolve_volume_info(row['path']))!=row['disk']
                    or st.st_file_attributes&(FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK|UNSUPPORTED_ATTR_MASK)):
                return dict(error='File changed / Soubor se změnil')
            off,n=details['worst'][index][:2]
            if not 0<n<=256*2**20 or off%4096 or off<0 or off+n>st.st_size:return dict(error='Range')
            block=((n+4095)//4096)*4096
            with x_locked(win,details['identity']):
                buf=AlignedBuffer(block)
                try:return dict(readings=[round(confirm_slow_zone(win,off,buf,block),2) for _ in range(3)])
                finally:buf.close()
        except Exception as exc:return dict(error=str(exc))
        finally:
            with self._lock:self._starting=False

    def plan_budget(self,limit,mode,commit=-1):
        with self._lock:
            if self._running or self._starting or self._closing:return dict(error='Busy')
            if commit!=-1 and self._dry_queue_ver!=commit:return dict(error='Změna fronty / Queue changed')
            plan=budget_plan(self._last_dry_candidates,float(limit)*2**30,mode,self._opt20['selective'])
            if commit!=-1 and plan['rows']:
                selected={r['path'] for r in plan['rows']}
                for c in self._last_dry_candidates:c['enabled']=bool(c.get('enabled',True) and c['path'] in selected)
                self._dry_queue_ver+=1
                if not self._save_dry_queue_locked():return dict(error=self._queue_error)
            return dict(plan,version=self._dry_queue_ver,summary=self._dry_queue_summary_locked())

    def game_selection(self,paths):
        try:return game_selection(paths)
        except (ValueError,OSError) as exc:return {'error':str(exc)}

    def library_view(self,extra=''):
        games=game_library(extra)
        with closing(x_db(self)) as db:
            for game in games:
                target=game['path']
                run=db.execute("select id,ts from runs where target=? collate nocase and mode='DRY-RUN' order by rowid desc limit 1",(target,)).fetchone()
                if not run:continue
                rows=db.execute("select size,avg,lim from files where run=? and status='scan' and avg>0",(run['id'],))
                size=seconds=slow=0
                for n,v,t in rows:
                    size+=n
                    seconds+=n/1e6/v
                    if t and v<t:slow+=n
                game.update(size=size,slow=slow,avg=size/1e6/seconds if seconds else None,ts=run['ts'])
                game['last']=db.execute("select max(f.ts) from files f join runs r on f.run=r.id where r.target=? collate nocase and f.status='refreshed'",(target,)).fetchone()[0]
        return games

    def link_view(self,target):
        vol=resolve_volume_info(target)
        root=vol.get('real_root','')
        if not root or not re.fullmatch(r'[a-zA-Z]:\\',root):return dict(error='Drive root / Kořen jednotky')
        d=query_drive_telemetry(root,pcie_map=get_pcie_link_map())
        d['fs_type']=vol.get('fs_type') or d.get('fs_type')
        d['cluster']=x_cluster_size(root)
        d['bitlocker']=x_bitlocker(root[:2])
        return {k:d.get(k) for k in ('model','drive','bus_type','firmware','pcie_cur_gen','pcie_cur_width','pcie_max_gen','pcie_max_width','logical_sector_b','physical_sector_b','cluster','bitlocker','fs_type','trim','temp_c','health_pct')}



    def diag_preview(self,root):
        try:
            if not self._admin_mode:raise ValueError("Vyžaduje správce / Administrator required")
            if not re.fullmatch(r'[A-Za-z]:\\',root):raise ValueError("Vyber kořen jednotky / Select a drive root")
            return dict(ok=True,info=diag_info(root))
        except Exception as exc:return dict(ok=False,error=str(exc))

    def diag_start(self,root,expected,mib,limit,retry,depth=10000,resume=0,partition=False):
        if type(partition)!=bool or (partition and (resume or depth!=10000)):
            return dict(ok=False,error='Full partition only')
        preview=self.diag_preview(root)
        if not preview['ok']:return preview
        if type(depth) is not int or depth not in (25,200,1000,10000) or type(resume) is not int or (resume and depth!=10000):
            return dict(ok=False,error='Depth')
        if expected!=preview['info'] or type(mib) is not int or mib not in (0,1,2,4,8,16) or type(limit) not in (int,float) or not .1<=limit<=60000:
            return dict(ok=False,error="Disk / parameters")
        with self._lock:
            if self._running or self._starting or self._probing or self._closing:
                return dict(ok=False,error="Busy")
            self._stop_event.clear()
            self._pause_event.clear()
            self._pause_started_at=None
            self._paused_accum_s=0
            self._started_at=time.perf_counter()
            self._progress=self._empty_progress()
            self._progress.update(mode='exact',pct=0,total_bytes=expected['length'] if partition else expected['total'])
            self._stats=self._empty_stats()
            self._job_kind='lba'
            self._current_file=root
            self._status='LBA · '+_tr(self._lang,'Pouze čtení','Read only')
            self._running=True
            self._diag_raw={}
            try:
                self._worker_thread=threading.Thread(target=diag_worker,args=(self,root,preview['info'],mib*1048576,limit,retry is True,depth,resume,partition),daemon=True)
                self._worker_thread.start()
            except Exception as exc:
                self._running=False
                self._worker_thread=None
                self._job_kind=''
                self._status=str(exc)
                return dict(ok=False,error=str(exc))
        return dict(ok=True)

    def diag_view(self,raw=False,slot=-1,lba=''):
        with self._lock:
            files=self._diag_files
            d=self._diag_raw if raw else files
            active=self._running and self._job_kind=='lba'
            paired=self._diag_pair
        res=dict(data={k:v for k,v in d.items() if k!='ranges'},active=active,edges=LAT_MS,pair=paired,paths=[])
        if not d.get('total'):return res
        sector,total=d['sector'],d['total']
        if lba!='':
            if not str(lba).isascii() or not str(lba).isdigit() or len(str(lba))>18 or int(lba)>=total//sector:return dict(res,error='LBA')
            a=int(lba)*sector
            b=a+sector
        elif type(slot) is int and 0<=slot<MAP_N:
            a=(slot*total+MAP_N-1)//MAP_N
            b=((slot+1)*total+MAP_N-1)//MAP_N
        else:return res
        res.update(first=a//sector,last=(b-1)//sector)
        if d.get('partition'):return res
        if any(d[k]!=files.get(k) for k in ('disk','guid','total','base','sector')):return res
        for start,end,path,offset in files['ranges']:
            if start<b and end>a:
                res['paths'].append([max(a,start)//sector,(min(b,end)-1)//sector,path,offset+max(0,a-start)])
                if len(res['paths'])>=100:
                    res['more']=True
                    break
        return res


class UpdaterAPI:
    def _install_allowed(self):
        if (self._running or self._starting or self._closing or getattr(self,'_probing',False)
                or self._opt20['diagnostic'] or getattr(self,'_checking_start',False)):
            raise ValueError(_tr(self._lang,'Probíhá úloha nebo je aktivní diagnostika.','Busy or diagnostics only.'))
        exe=_app_binary()
        if not self._portable_mode:
            raise PermissionError('Use a writable folder / Použij složku s právem zápisu')
        return exe

    def setup_stable(self, desktop=False, menu=False, portable=False):
        reserved=False
        try:
            with self._lock:
                if portable is True:
                    self._config_data['setup111']=True
                    self._save_config_file_locked()
                    return dict(ok=True)
                exe=self._install_allowed()
                self._starting=reserved=True
            target=_stable_copy(exe)
            _make_links(target, desktop is True, menu is True)
            with self._lock:
                self._config_data['setup111']=True
                self._save_config_file_locked()
            if target!=exe:
                with self._lock:
                    self._setup_plan=(target,_binary_info(exe))
                    self._closing=True
                threading.Timer(.4,self._window.destroy).start()
            return dict(ok=True,path=str(target),active=target==exe)
        except Exception as exc:
            return dict(error=str(exc))
        finally:
            if reserved:
                with self._lock:self._starting=False

    def update_ready(self):
        stage=getattr(self,'_update_stage',None)
        if stage is not None and self._checking_start:
            with (stage/'ready').open('x',encoding='ascii') as f:
                f.write(UPDATE_TAG)
            self._checking_start=False
        return True

    def install_update(self, tag, digest, restart=True, keep=True, on_exit=False):
        reserved=False
        try:
            with self._lock:
                exe=self._install_allowed()
                if exe.name.lower()!=STABLE_EXE.lower():
                    raise ValueError('Use SSDGentleRefresh.exe / Spusť SSDGentleRefresh.exe')
                if on_exit and not (self._opt20['install_exit'] and self._opt20['auto_download']
                                    and self._opt20['check_updates'] and tag!=self._opt20['skipped_release']):
                    raise ValueError('Automatic installation disabled')
                self._starting=reserved=True
            info=latest_release()
            if not info.get('newer') or info['tag']!=tag or info['sha256']!=digest:
                raise ValueError('Release changed / Vydání se změnilo')
            cached=_cached_release(info)
            with self._lock:
                if self._closing:raise ValueError('Closing')
                if on_exit:
                    self._exit_release=(info,cached)
                    return dict(ok=True,queued=True)
                _atomic_write_json(self._config_path,self._config_data)
                stage=_stage_update(exe,info,cached)
                self._exit_release=None
                self._install_plan=(exe,stage,info,restart is True,keep is True)
                self._closing=True
            # Close via the normal WebView path so worker and disk locks are released.
            try:
                threading.Timer(.4,self._window.destroy).start()
            except Exception:
                with self._lock:
                    self._closing=False
                    self._install_plan=None
                raise
            return dict(ok=True)
        except Exception as exc:return dict(error=str(exc))
        finally:
            if reserved:
                with self._lock:self._starting=False

    def _before_exit(self):
        with self._lock:
            if (self._starting or self._probing) and not self._closing:
                return False
            if self._running or self._probing or self._opt20['diagnostic']:
                self._exit_release=None
            self._closing=True
        return self._shutdown_graceful(timeout_s=8.0)

    def _after_exit(self):
        if not self._shutdown_done:return
        if self._setup_plan:
            target,expected=self._setup_plan
            verify_saved_update(target,expected)
            _spawn_app(target)
        elif self._install_plan:
            _start_worker(*self._install_plan)
        elif self._exit_release and not self._opt20['diagnostic']:
            info,cached=self._exit_release
            if (self._opt20['install_exit'] and self._opt20['auto_download'] and self._opt20['check_updates']
                    and self._opt20['skipped_release']!=info['tag']):
                exe=_app_binary()
                stage=_stage_update(exe,info,cached)
                _start_worker(exe,stage,info,False,True)



    def update_preferences(self,enabled,skip='',download=False,install=False):
        try:
            if skip:release_version(skip)
            with self._lock:
                if self._starting or self._running or self._closing:raise ValueError('Busy')
                auto=enabled is True and download is True and not self._opt20['diagnostic']
                opt=dict(self._opt20,check_updates=enabled is True,skipped_release=skip,
                         auto_download=auto,install_exit=auto and install is True)
                _atomic_write_json(os.path.join(self._data_dir,'sgr20.options.json'),opt)
                self._opt20=opt
                if not opt['install_exit'] or skip:self._exit_release=None
                return dict(ok=True)
        except Exception as exc:return dict(error=str(exc))

    def release_info(self,download='',expected=''):
        lang=self._lang
        if download:
            with self._lock:
                if self._running or self._starting or self._closing or getattr(self,'_probing',False) or self._opt20['diagnostic']:
                    return dict(error=_tr(lang,'Probíhá úloha nebo je aktivní diagnostika.','Busy or diagnostics only.'))
                self._starting=True
        try:
            if download:
                info=latest_release()
                if not info.get('newer') or info['tag']!=download or expected!=info['sha256']:
                    raise ValueError('Release changed')
                return dict(path=str(_cached_release(info)))
            return latest_release()
        except urllib.error.HTTPError as e:
            if e.code==404:return dict(error=_tr(lang,'Veřejné vydání není dostupné. Repozitář může být soukromý.','No public release available. The repository may be private.'))
            if e.code in (403,429):return dict(error=_tr(lang,'GitHub omezil přístup. Zkus to později.','GitHub access limited. Try again later.'))
            return dict(error='GitHub HTTP '+str(e.code))
        except FileExistsError as e:
            return dict(error=_tr(lang,'Soubor již existuje. Nebyl přepsán ani ověřen. ','File exists. It was neither replaced nor verified. ')+str(e))
        except PermissionError:return dict(error=_tr(lang,'Windows odepřel přístup. Zkontroluj oprávnění a historii ochrany Windows.','Access denied. Check permissions and Windows Protection History.'))
        except FileNotFoundError:return dict(error=_tr(lang,'Soubor není dostupný. Zkontroluj historii ochrany Windows.','File unavailable. Check Windows Protection History.'))
        except (OSError,urllib.error.URLError) as e:
            return dict(error=_tr(lang,'Zkontroluj připojení, volné místo a oprávnění. ','Check network, free space and permissions. ')+str(e))
        except Exception:return dict(error=_tr(lang,'Vydání nebo SHA-256 nelze ověřit. Zopakuj kontrolu.','Cannot verify release or SHA-256. Check again.'))
        finally:
            if download:
                with self._lock:self._starting=False


class AnalyticsAPI:
    def review_result(self, choice='', version=-1):
        with self._lock:
            if self._running or self._starting or self._closing:return {}
            report=dict(self._review)
            if report.get('mode')!='DRY-RUN':return report
            if choice:
                if version!=self._dry_queue_ver or choice not in ('recommended','all'):
                    return dict(error='Scan changed')
                for item in self._last_dry_candidates:
                    item['enabled']=choice=='all' or recommend_file(item)
                self._dry_queue_ver+=1
                if not self._save_dry_queue_locked():return dict(error=self._queue_error)
            candidates=self._last_dry_candidates
            best=[c for c in candidates if recommend_file(c)]
            def budget(items):
                if self._opt20['selective']:
                    return sum(end-start for c in items for start,end in c.get('ranges',[]))
                return sum(c['size'] for c in items)
            report.update(count=len(candidates),recommended=len(best),budget=budget(best),
                          total=budget(candidates),version=self._dry_queue_ver,queue=self._dry_queue_summary_locked())
            return report


    def lab_view(self,rid='',query='',cell=-1,resolution=512,metric='speed',rechecked=False):
        with closing(x_db(self)) as db:
            runs=[dict(row) for row in db.execute('select id,ts,disk,target,mode,data from runs order by rowid desc limit 100')]
            for row in runs:
                d=json.loads(row.pop('data')); sm=d.get('after') or d.get('before',{})
                row.update(model=sm.get('model'),temp=sm.get('temp_c'),wear=sm.get('pct_used'),writes=sm.get('tb_written'),
                           avg=db.execute('select avg(avg) from files where run=?',(row['id'],)).fetchone()[0])
            rid=rid or (runs[0]['id'] if runs else '')
            run=x_disk_report(db,rid)
            if resolution not in (512,2048,8192):raise ValueError('Resolution')
            cells=[None]*resolution
            byte_cells={}
            verified_maps=recheck_maps12(db,rid) if rechecked else {}
            items=[]
            if run:
                for r in db.execute('select * from files where run=? order by score desc,id desc',(rid,)):
                    extra=json.loads(r['extra'])
                    hit=False
                    if rechecked and metric in ('share12','after12','delta12'):
                        extra['post12']=verified_maps.get(r['path'],[])
                        if not extra['post12']:continue
                    if metric in ('share12','after12','delta12','avg12'):
                        if r['status']!='read_error':
                            for slot in aggregate(byte_cells,extra,resolution,metric):
                                if slot==int(cell):hit=True
                    elif metric=='p512' and r['p5'] is not None:
                        for slot,_,_,_,_ in extra.get('regions',[]):
                            key=slot*resolution//8192
                            if key==int(cell):hit=True
                            if cells[key] is None or r['p5']<cells[key][0]:cells[key]=[r['p5'],r['lim'] or 1]
                    for slot,v in project_regions(r,extra,resolution,metric):
                        if slot==int(cell):hit=True
                        if cells[slot] is None or (v<cells[slot][0] if metric in ('speed','gain') else v>cells[slot][0]):cells[slot]=[v,r['lim']]
                    if (cell<0 or hit) and query.lower() in r['path'].lower() and len(items)<300:
                        item=dict(r)
                        item.pop('extra')
                        item.update({k:v for k,v in extra.items() if k not in ('cells','ranges','regions','bytes12','post12','layout12','digest12')})
                        item['ranges']=len(extra.get('ranges',[]))
                        items.append(item)
            if byte_cells:cells=map_values(byte_cells,resolution,metric)
            journal=[dict(row) for row in db.execute('select * from journal where closed=0 order by id desc limit 100')]
            for row in journal:row['data']=json.loads(row['data'])
            due=[dict(r) for r in db.execute('select id,due,boot,path,done from due order by done=0 desc,due limit 100')]
            plan=db.execute('select epoch from plan').fetchone()
            if run and run['mode']=='APPLY':
                checks=[]
                for check in db.execute("select path,due,done,data from due where disk=? order by id desc",(run['disk'],)):
                    info=json.loads(check['data'])
                    if info.get('origin')==rid:
                        checks.append([check['path'],check['due'],check['done'],info.get('measured'),info.get('after')])
                    if len(checks)>=100:break
                run['data']['checks']=checks
        return dict(runs=runs,run=run,cells=cells,items=items,journal=journal,due=due,plan=plan[0] if plan else None,live=self._live20)

    def calibration(self,target,block=16):
        if self._running or self._starting or self._closing or not os.path.isdir(target):
            return {}
        return profile12(self,resolve_volume_info(os.path.abspath(target)),int(block)) or {}

    def verify_refresh(self,rid):
        with self._lock:
            if self._starting or self._running or self._closing:return dict(error='Busy')
            self._starting=True
        try:
            with closing(x_db(self)) as db:
                run=x_disk_report(db,rid)
                if not run or run['mode']!='APPLY':return dict(error='Refresh')
                block=run['data']['block']
                target=run['target']
                if not queue_volume(resolve_volume_info(target))==run['disk'] or not run['disk']:
                    return dict(error='Volume changed / Svazek se změnil')
                tasks=[]
                for f in db.execute("select * from files where run=? and status='refreshed'",(rid,)):
                    extra=json.loads(f['extra'])
                    if not (extra.get('verified12') and extra.get('id_after12') and extra.get('digest12')):continue
                    meta=dict(identity=extra['id_after12'],size=f['size'],mtime=f['mtime'],
                              safe=run['data']['policy'].get('safe',False),sha=extra['digest12'],
                              target=target,origin=rid,block=block,before=f['avg'],after=f['after'],
                              limit=f['lim'],avg_only=extra.get('avg_only12'),manual12=True,days=-1)
                    payload=x_json(meta)
                    key=db.execute("insert into due(disk,path,due,boot,data,done) values(?,?,?,'',?,-2)",
                                   (run['disk'],f['path'],int(time.time()),payload)).lastrowid
                    tasks.append(dict(id=key,path=f['path'],disk=run['disk'],data=payload))
                if not tasks:return dict(error='No SHA-verified files / Bez ověřených souborů')
                db.commit()
                cfg=dict(target=target,method='replace',apply=False,auto_trim=False,full_refresh=False,
                         block_mb=block,planned_volume=run['disk'],thermal_guard=True)
                result=self._start_job_inner(cfg,'VERIFY',tasks)
                if not result.get('ok'):
                    db.executemany("delete from due where id=? and done=-2",[(r['id'],) for r in tasks])
                    db.commit()
                return result
        except (ValueError,OSError,KeyError,sqlite3.Error) as exc:
            return dict(error=str(exc))
        finally:
            with self._lock:self._starting=False

    def comparison12(self,rid,other='',resolution=512,rechecked=False):
        if resolution not in (512,2048,8192):raise ValueError('Resolution')
        with closing(x_db(self)) as db:
            run=x_disk_report(db,rid)
            if not run:return {}
            result={}
            if run['mode']=='APPLY':
                result['effect']=effectiveness12(db,rid)
                lookup={}
                for metric in ('share12','after12','delta12'):
                    lookup[metric]={}
                verified_maps=recheck_maps12(db,rid) if rechecked else {}
                for row in db.execute("select extra,path from files where run=? and status='refreshed'",(rid,)):
                    e=json.loads(row[0])
                    if rechecked:e['post12']=verified_maps.get(row[1],[])
                    if not e.get('post12'):continue
                    post={k:n for k,n,*_ in e['post12']}
                    e['bytes12']=[b for b in e.get('bytes12',[]) if post.get(b[0])==b[1]]
                    for metric,cells in lookup.items():
                        for _ in aggregate(cells,e,resolution,metric):pass
                result['panels']=[map_values(c,resolution,k) for k,c in lookup.items()]
            if other:
                old=x_disk_report(db,other)
                if (not old or not run['disk'] or old['disk']!=run['disk'] or not old['data'].get('block')
                        or old['data']['block']!=run['data'].get('block') or old['mode']!='DRY-RUN' or run['mode']!='DRY-RUN'):
                    return dict(error='Volume / block mismatch')
                changed=[]
                sql="""select a.path,a.avg,b.avg,a.extra,b.extra from files a join files b
                       on a.disk=b.disk and a.path=b.path and a.size=b.size and a.mtime=b.mtime
                       where a.run=? and b.run=? and a.status='scan' and b.status='scan' and a.avg>0 and b.avg>0"""
                for path,now,then,ne,oe in db.execute(sql,(rid,other)):
                    aa,bb=json.loads(ne),json.loads(oe)
                    if aa.get('busy') or bb.get('busy') or not aa.get('id_before12') or aa['id_before12']!=bb.get('id_before12'):continue
                    changed.append([path,then,now,round(100*(now/then-1),1)])
                result.update(matched=len(changed),changes=sorted(changed,key=lambda r:r[3])[:100])
            return result


    def lab_trend(self,fid):
        with closing(x_db(self)) as db:
            return [dict(row) for row in db.execute("select ts,avg,p5,after,score,status,size,mtime,json_extract(extra,'$.block12') as block,json_extract(extra,'$.busy') as busy,json_extract(extra,'$.id_before12') as identity from files where (disk,path)=(select disk,path from files where id=?) order by id desc limit 100",(int(fid),))]

    def decline12(self,fid):
        return trend12([r for r in self.lab_trend(fid) if r['status'] in ('scan','verified')])

    def lab_export(self,rid):
        with closing(x_db(self)) as db: content=x_report_html(db,str(rid),self._lang)
        path=os.path.join(self._data_dir,'sgr-report-'+uuid.uuid4().hex[:12]+'.html')
        with open(path,'x',encoding='utf-8') as f:f.write(content)
        return path


class QueueAPI:
    def _save_dry_queue_locked(self) -> bool:
        try:
            if not self._last_dry_candidates or not self._last_dry_meta:
                try:os.remove(self._queue_path)
                except FileNotFoundError:pass
                self._queue_persisted=False
            else:
                _atomic_write_json(self._queue_path,dict(version=2,meta=self._last_dry_meta,candidates=self._last_dry_candidates))
                self._queue_persisted=True
            self._queue_reloaded=False
            self._queue_error=''
            return True
        except (OSError,ValueError,TypeError):
            self._queue_persisted=False
            self._queue_error=_tr(self._lang,'Frontu nelze uložit. Zkontroluj oprávnění a volné místo. Zopakuj Scan.',
                                  'Could not save queue. Check permissions and free space. Repeat Scan.')
            # Quarantine stale data if the filesystem still allows a rename.
            try:os.replace(self._queue_path,self._queue_path+'.stale')
            except FileNotFoundError:pass
            except OSError:
                self._queue_error+=_tr(self._lang,' Na disku zůstala stará fronta.',' An older queue remains on disk.')
            if self._last_dry_meta:self._last_dry_meta['stopped']=True
            return False

    def _load_dry_queue_from_disk(self) -> None:
        if not os.path.exists(self._queue_path):
            return
        try:
            with open(self._queue_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if not isinstance(raw, dict):
                return
            cands_raw = raw.get("candidates")
            meta_raw = raw.get("meta")
            if not isinstance(cands_raw, list) or not isinstance(meta_raw, dict) or not cands_raw:
                return
            clean_cands: List[Dict[str, Any]] = []
            for c in cands_raw:
                if not isinstance(c, dict) or not c.get("win_path") or not c.get("path"):
                    continue
                clean_cands.append({
                    "path": str(c["path"]),
                    "win_path": str(c["win_path"]),
                    "size": int(c.get("size", 0)),
                    "mtime_ns": int(c.get("mtime_ns", 0)),
                    "avg": _safe_finite_float(c["avg"], None) if c.get("avg") is not None else None,
                    "p5": _safe_finite_float(c["p5"], None) if c.get("p5") is not None else None,
                    "trigger": str(c.get("trigger", "")),
                    "scan_ns":c['scan_ns'] if type(c.get('scan_ns')) is int and 0<c['scan_ns']<=time.time_ns() else 0,
                    **{k:c[k] for k in ('identity','ranges','metrics') if k in c},
                    "enabled": bool(c.get("enabled", True)),
                })
            if clean_cands:
                try:
                    t_val = float(meta_raw.get("threshold", 0.0))
                    meta_raw["threshold"] = t_val if math.isfinite(t_val) else 0.0
                except (ValueError, TypeError):
                    meta_raw["threshold"] = 0.0
                self._last_dry_candidates = clean_cands
                meta_raw["count"] = len(clean_cands)
                meta_raw["total_bytes"] = sum(int(c["size"]) for c in clean_cands)
                self._last_dry_meta = meta_raw
                self._queue_persisted = True
                self._queue_reloaded = True
                self._dry_queue_ver = 1
        except (OSError, ValueError, TypeError):
            pass

    def _empty_progress(self) -> Dict[str, Any]:
        return {
            "mode": "none",
            "pct": None,
            "done_bytes": 0,
            "total_bytes": 0,
            "files_done": 0,
            "files_total": 0,
            "cur_file_pct": None,
            "cur_phase": "",
            "eta_s": None,
            "speed_mb_s": None,
            "tbw_used_bytes": 0,
            "tbw_limit_bytes": 0,
            "apply_mode": False,
            "avg_only": False,
        }

    def _dry_queue_summary_locked(self) -> Dict[str, Any]:
        if not self._last_dry_candidates or not self._last_dry_meta:
            return {
                "count": 0,
                "selected_count": 0,
                "total_bytes": 0,
                "selected_bytes": 0,
                "target": "",
                "threshold": 0.0,
                "method": "",
                "ts": "",
                "stopped": False,
                "include_system": True,
                "skip_onedrive": True,
                "safe": False,
                "persisted": False,
                "save_error": self._queue_error, "reloaded": self._queue_reloaded,
            }
        sel = [c for c in self._last_dry_candidates if c.get("enabled", True)]
        return {
            "count": len(self._last_dry_candidates),
            "selected_count": len(sel),
            "total_bytes": sum(int(c.get("size", 0)) for c in self._last_dry_candidates),
            "selected_bytes": sum(int(c.get("size", 0)) for c in sel),
            **(game_settings(self._last_dry_meta) if self._last_dry_meta.get("game_root") else {}),
            "target": str(self._last_dry_meta.get("target", "")),
            "threshold": _safe_finite_float(self._last_dry_meta.get("threshold", 0.0), 0.0),
            "method": str(self._last_dry_meta.get("method", "")),
            "ts": str(self._last_dry_meta.get("ts", "")),
            "stopped": bool(self._last_dry_meta.get("stopped", False)),
            "retry12": sum(1 for c in self._last_dry_candidates if c.get('enabled',True) and (c.get('metrics') or {}).get('retry12')),
            "min_size_mb": self._last_dry_meta.get("min_size_mb"),
            "include_system": bool(self._last_dry_meta.get("include_system", True)),
            "skip_onedrive": bool(self._last_dry_meta.get("skip_onedrive", True)),
            "full4": bool(self._last_dry_meta.get("full4")),
            "analysis4": self._last_dry_meta.get("analysis4",{}),
            "safe": bool(self._last_dry_meta.get("safe")),
            "persisted": self._queue_persisted,
            "save_error": self._queue_error, "reloaded": self._queue_reloaded,
        }

    def get_dry_queue_items(self) -> Dict[str, Any]:
        with self._lock:
            items = [
                {
                    "path": str(c.get("path", "")),
                    "size": int(c.get("size", 0)),
                    "avg": round(float(c["avg"]), 1) if c.get("avg") is not None else None,
                    "p5": round(float(c["p5"]), 1) if c.get("p5") is not None else None,
                    "trigger": str(c.get("trigger", "")),
                    "enabled": bool(c.get("enabled", True)),
                }
                for c in self._last_dry_candidates
            ]
            meta = dict(self._last_dry_meta) if self._last_dry_meta else {}
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        return {"ok": True, "items": items, "meta": meta, "dry_queue": q, "dry_queue_ver": ver}

    def update_dry_queue_selection(self, disabled_paths: List[str], sort_mode: str = "keep", expected_version=None) -> Dict[str, Any]:
        with self._lock:
            if expected_version != self._dry_queue_ver:
                return dict(ok=False,error=_tr(self._lang,"Fronta se změnila. Zkontroluj výběr.","Queue changed. Review selection."),
                            dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            if self._running or self._starting or self._closing:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze frontu měnit.", "Cannot modify queue while a job is running.")}
            if not isinstance(disabled_paths, (list, tuple, set)):
                disabled_paths = []
            dis_set = {os.path.normcase(str(p)) for p in disabled_paths}
            for c in self._last_dry_candidates:
                c["enabled"] = os.path.normcase(str(c.get("path", ""))) not in dis_set
            if sort_mode and sort_mode != "keep":
                self._last_dry_candidates = sort_dry_candidates(self._last_dry_candidates, sort_mode)
            self._dry_queue_ver += 1
            if not self._save_dry_queue_locked():
                return dict(ok=False,error=self._queue_error,dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        return {"ok": True, "dry_queue": q, "dry_queue_ver": ver}

    def remove_dry_queue_items(self, paths: List[str], expected_version=None) -> Dict[str, Any]:
        with self._lock:
            if expected_version != self._dry_queue_ver:
                return dict(ok=False,error=_tr(self._lang,"Fronta se změnila. Zkontroluj výběr.","Queue changed. Review selection."),
                            dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            if self._running or self._starting or self._closing:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze z fronty mazat.", "Cannot remove queue items while a job is running.")}
            if not isinstance(paths, (list, tuple, set)):
                paths = []
            rem_set = {os.path.normcase(str(p)) for p in paths}
            if not rem_set:
                return {"ok": True, "dry_queue": self._dry_queue_summary_locked(), "dry_queue_ver": self._dry_queue_ver}
            self._last_dry_candidates = [
                c for c in self._last_dry_candidates
                if os.path.normcase(str(c.get("path", ""))) not in rem_set
            ]
            if not self._last_dry_candidates:
                self._last_dry_meta = None
            elif self._last_dry_meta is not None:
                self._last_dry_meta["count"] = len(self._last_dry_candidates)
                self._last_dry_meta["total_bytes"] = sum(int(c.get("size", 0)) for c in self._last_dry_candidates)
            self._dry_queue_ver += 1
            if not self._save_dry_queue_locked():
                return dict(ok=False,error=self._queue_error,dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        return {"ok": True, "dry_queue": q, "dry_queue_ver": ver}

    def clear_dry_queue(self, expected_version=None) -> Dict[str, Any]:
        with self._lock:
            if expected_version != self._dry_queue_ver:
                return dict(ok=False,error=_tr(self._lang,"Fronta se změnila. Zkontroluj výběr.","Queue changed. Review selection."),
                            dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            if self._running or self._starting or self._closing:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze frontu vyčistit.", "Cannot clear queue while a job is running.")}
            self._last_dry_candidates = []
            self._last_dry_meta = None
            self._dry_queue_ver += 1
            if not self._save_dry_queue_locked():
                return dict(ok=False,error=self._queue_error,dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        self._emit_log(_tr(self._lang, "[FRONTA DRY-RUN] Fronta studených souborů (i soubor na disku) byla vyčištěna.\n", "[DRY-RUN QUEUE] Cold-file queue (including disk file) cleared.\n"), "info")
        return {"ok": True, "dry_queue": q, "dry_queue_ver": ver}


class JobAPI:
    def start_job(self, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(raw_cfg, dict):
            return {"ok": False, "error": _tr(self._lang, "Neplatné parametry úlohy.", "Invalid job parameters.")}
        with self._lock:
            if self._running or self._starting or self._closing:
                return {"ok": False, "error": _tr(self._lang, "Jiná operace už běží nebo se spouští.", "Another operation is already running or starting.")}
            self._starting = True
        try:
            return self._start_job_inner(raw_cfg)
        finally:
            with self._lock:
                self._starting = False

    def v4_preview(self,raw_cfg):
        if self._running or self._starting or self._closing:return dict(ok=False,error="Busy")
        try:return self._start_job_inner(raw_cfg,preview=True)
        except Exception as exc:return dict(ok=False,error=str(exc))

    def _start_job_inner(self, raw_cfg: Dict[str, Any], xmode="", items20=None,preview=False) -> Dict[str, Any]:

        raw_cfg=dict(raw_cfg)
        opts=dict(self._opt20)
        req_method = str(raw_cfg.get("method", "" if raw_cfg.get('apply') else "hybrid"))
        full4=bool(raw_cfg.get('full4'))
        measure4=bool(raw_cfg.get('measure4',True))
        if full4:
            if req_method!='safe' or opts['selective'] or xmode or raw_cfg.get('ez_defaults') or raw_cfg.get('full_refresh') or raw_cfg.get('data_only4'):
                return dict(ok=False,error=_tr(self._lang,'V4 Full vyžaduje V4 bez výběru bloků v SSD Lab.','V4 Full requires V4 without SSD Lab selective blocks.'))
            if not self._admin_mode:
                return dict(ok=False,error=_tr(self._lang,'Pro V4 Full spusť aplikaci jako správce.','Run as administrator for V4 Full.'))
            raw_cfg['threshold']=1000  # Full never selects by speed.
        if req_method not in METHOD_LABELS:
            return dict(ok=False,error=_tr(self._lang,'Neznámá metoda. Vyber V1–V4.','Unknown method. Select V1–V4.'))
        if xmode=='VERIFY':
            opts.update(selective=False,safe=False,history=True)
        else:
            opts['safe'] = (req_method == 'safe')
            if opts['safe']:
                raw_cfg.update(METHOD_SWITCHES['safe'],thermal_max_c=70)
            opts['system_exclusions']=bool(raw_cfg.get('system_exclusions'))
            opts['excluded_groups']=selected_exclusions(raw_cfg, opts['safe'])
            opts['smart_guard']=bool(raw_cfg.get('smart_guard')) or opts['selective']
            if opts['selective'] or opts['safe']:
                raw_cfg.update(auto_trim=opts['auto'] and not opts['safe'],method='move',anti_jitter=True,verify_move_sha=True,thermal_guard=True,skip_onedrive=True)
        if raw_cfg.get('apply') and opts['diagnostic']:
            return {'ok':False,'error':_tr(self._lang,'Jen diagnostika','Diagnostics only')}
        method = str(raw_cfg.get("method", "hybrid"))
        if method not in METHOD_LABELS:
            return dict(ok=False,error=_tr(self._lang,'Neznámá metoda.','Unknown method.'))
        apply_mode = bool(raw_cfg.get("apply", False))
        use_dry_queue = bool(apply_mode and raw_cfg.get("use_dry_queue", False))

        if apply_mode and opts.get('min_age') and not use_dry_queue:
            return dict(ok=False,error='Věkový filtr vyžaduje frontu / Age filter requires a queue')
        dry_all_snapshot: List[Dict[str, Any]] = []
        dry_run_order: List[int] = []
        dry_meta_snapshot: Optional[Dict[str, Any]] = None
        queue_order = str(raw_cfg.get("queue_order", "avg_asc")).lower()
        if use_dry_queue:
            with self._lock:
                if not self._last_dry_candidates or not self._last_dry_meta:
                    return {
                        "ok": False,
                        "error": _tr(self._lang, "Fronta z posledního DRY-RUN je prázdná. Nejdřív spusť chytrý DRY-RUN.", "Queue from the last DRY-RUN is empty. Run a smart DRY-RUN first."),
                    }
                dry_all_snapshot = [dict(c) for c in self._last_dry_candidates]
                queue_version=self._dry_queue_ver
                if self._queue_error:
                    return dict(ok=False,error=self._queue_error)
                if raw_cfg.get('queue_version',queue_version)!=queue_version:
                    return dict(ok=False,error=_tr(self._lang,'Výběr se změnil. Potvrď frontu znovu.','Selection changed. Confirm queue again.'))
                dry_meta_snapshot = dict(self._last_dry_meta)
            if opts.get('min_age',0)!=dry_meta_snapshot.get('min_age',0):
                return dict(ok=False,error='Změna stáří / Age filter changed. Scan again.')
            if (raw_cfg.get('game_root') or dry_meta_snapshot.get('game_root')) and game_settings(raw_cfg)!=game_settings(dry_meta_snapshot):
                return dict(ok=False,error=GAME_VETO)
            if dry_meta_snapshot.get('game_root') and method in ('move','hybrid'):
                raw_cfg.update(verify_move_sha=True,verify_clusters=True)
            if dry_meta_snapshot.get('game_root'):
                raw_cfg.update(game_settings(dry_meta_snapshot))
            enabled_pairs = [
                (i, c) for i, c in enumerate(dry_all_snapshot) if c.get("enabled", True)
            ]
            if not enabled_pairs:
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Ve frontě nejsou zaškrtnuty žádné soubory. Zaškrtni je v záložce Fronta.", "No files are checked in the queue. Check items in the Queue tab."),
                }
            if queue_order == "avg_asc":
                enabled_pairs.sort(key=lambda ic: (float(ic[1]["avg"]) if ic[1].get("avg") is not None else 1e12, float(ic[1]["p5"]) if ic[1].get("p5") is not None else 1e12))
            elif queue_order == "p5_asc":
                enabled_pairs.sort(key=lambda ic: (float(ic[1]["p5"]) if ic[1].get("p5") is not None else 1e12, float(ic[1]["avg"]) if ic[1].get("avg") is not None else 1e12))
            elif queue_order == "size_desc":
                enabled_pairs.sort(key=lambda ic: -int(ic[1].get("size", 0)))
            elif queue_order == "size_asc":
                enabled_pairs.sort(key=lambda ic: int(ic[1].get("size", 0)))
            elif queue_order == "path_asc":
                enabled_pairs.sort(key=lambda ic: str(ic[1].get("path", "")).lower())
            dry_run_order = [i for i, _ in enabled_pairs]
            target = str(dry_meta_snapshot.get("target", "")).strip()
        else:
            target = str(raw_cfg.get("target", "")).strip()

        if not target or not os.path.exists(target):
            return {"ok": False, "error": _tr(self._lang, f"Zadaná cesta neexistuje:\n{target}", f"Target path does not exist:\n{target}")}

        try:
            threshold = parse_float_field(raw_cfg.get("threshold", 1000), self._lang)
            min_size_mb = parse_float_field(raw_cfg.get("min_size_mb", 4), self._lang)
            max_write_gb = parse_float_field(raw_cfg.get("max_write_gb", 120), self._lang)
            block_mb = int(str(raw_cfg.get("block_mb", 16)).strip())
            thermal_max_c = int(round(parse_float_field(raw_cfg.get("thermal_max_c", THERMAL_DEFAULT_MAX_C), self._lang)))
            if threshold <= 0 or min_size_mb < 0 or max_write_gb <= 0:
                raise ValueError(_tr(self._lang, "Záporné nebo nulové hodnoty nejsou povoleny.", "Negative or zero values are not allowed."))
            if not (1 <= block_mb <= MAX_BLOCK_MB):
                return {
                    "ok": False,
                    "error": _tr(self._lang, f"Velikost bloku musí být celé číslo v rozsahu 1–{MAX_BLOCK_MB} MiB.", f"Block size must be an integer between 1 and {MAX_BLOCK_MB} MiB."),
                }
            if not (45 <= thermal_max_c <= 95):
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Teplotní pojistka musí být celé číslo v rozsahu 45–95 °C.", "Thermal guard must be an integer between 45 and 95 °C."),
                }
            max_write_bytes_chk = max_write_gb * (1024 ** 3)
            min_size_bytes_chk = min_size_mb * (1024 * 1024)
            if not (math.isfinite(max_write_bytes_chk) and math.isfinite(min_size_bytes_chk)):
                raise OverflowError("numeric overflow")
            if max_write_gb > 1_000_000 or min_size_mb > 1_000_000_000:
                raise OverflowError("numeric limit exceeded")
            _ = int(max_write_bytes_chk)
            _ = int(min_size_bytes_chk)
        except (ValueError, OverflowError):
            return {
                "ok": False,
                "error": _tr(self._lang, "Zkontroluj číselné hodnoty (práh, min. velikost, TBW limit, blok, teplota — nesmí být NaN/Inf ani záporné).", "Check numeric inputs (threshold, min size, TBW limit, block, temp — no NaN/Inf or negative values)."),
            }

        if use_dry_queue:
            meta=dry_meta_snapshot
            if (("include_system" in meta and meta["include_system"] != bool(raw_cfg.get("include_system",True)))
                    or ("min_size_mb" in meta and meta["min_size_mb"] != min_size_mb)):
                return dict(ok=False,error=_tr(self._lang,
                    "Změnil se rozsah systémových složek nebo minimální velikost. Opakuj Scan nebo vrať původní volby.",
                    "System folder scope or minimum size changed. Scan again or restore the original settings."))
        if re.match(r"^[A-Za-z]:$", target):
            target = target + "\\"
        abs_target = os.path.abspath(target)
        if (raw_cfg.get('game_root') or raw_cfg.get('game_roots')) and xmode!='VERIFY':
            if apply_mode and not use_dry_queue:
                return dict(ok=False,error=GAME_VETO)
            try:opts.update(game_options(raw_cfg,abs_target,apply_mode))
            except (ValueError,OSError) as exc:return dict(ok=False,error=str(exc))
        if not os.path.isdir(abs_target):
            return {"ok": False, "error": _tr(self._lang, f"Cíl není složka nebo neexistuje: {abs_target}", f"Target is not a folder or does not exist: {abs_target}")}
        vol_info = resolve_volume_info(abs_target)
        if raw_cfg.get('ez_defaults') and not xmode:
            detected = self._ez_volume_info(vol_info)
            if not apply_mode and raw_cfg.get('calibrated12'):
                profile=profile12(self,vol_info,block_mb)
                if not profile or profile['avg']!=threshold:
                    return dict(ok=False,error=_tr(self._lang,'Kalibrace se změnila. Znovu vyber disk.','Calibration changed. Select drive again.'))
                opts['adaptive']=False
            if detected.get('error'):
                return {'ok':False, 'error':detected['error']}
            if (detected['guid'] != raw_cfg.get('ez_guid')
                    or (detected['system'] and not opts['safe'])
                    or (use_dry_queue and os.path.normcase(os.path.abspath(raw_cfg.get('target',''))) != os.path.normcase(abs_target))):
                return {'ok':False,'error':_tr(self._lang,'Cíl se změnil. Zopakuj Scan.','Target changed. Repeat Scan.')}
        if _inside_refresh_backup(abs_target) or _inside_refresh_backup(vol_info.get("final_path") or abs_target):
            return {"ok": False, "error": _tr(self._lang, "Záložní složka je chráněná.", "Backup directory is protected.")}
        drive_letter = get_local_drive_letter(vol_info["real_root"] or abs_target)
        fs_type = (vol_info.get("fs_type") or "").upper()
        is_remote = (vol_info.get("drive_type") == 4)  # DRIVE_REMOTE

        if use_dry_queue:
            if not queue_volume(vol_info) or dry_meta_snapshot.get('disk')!=queue_volume(vol_info):
                return dict(ok=False,error=_tr(self._lang,'Svazek se změnil nebo chybí jeho ID. Zopakuj Scan.','Volume changed or ID missing. Repeat Scan.'))
            if any(not queue_identity(c) for _,c in enabled_pairs):
                return dict(ok=False,error=_tr(self._lang,'Výběr obsahuje položku bez ověřitelného ID. Zopakuj Scan.','A selected file has no verifiable ID. Repeat Scan.'))
        if xmode and raw_cfg.get('planned_volume')!=x_disk_id(vol_info):
            return {'ok':False,'error':_tr(self._lang,'Změna svazku','Volume changed')}
        try:x_preflight(opts,raw_cfg,dry_meta_snapshot,vol_info,self._lang)
        except ValueError as exc:return {'ok':False,'error':str(exc)}
        if apply_mode and opts['safe'] and os.path.normcase(os.path.abspath(raw_cfg.get('target') or abs_target))!=os.path.normcase(abs_target):
            return dict(ok=False,error=_tr(self._lang,'Cíl fronty se liší. Spusť nový Scan v4.','Queue target differs. Run a new v4 Scan.'))
        if opts['safe'] or opts['selective']:
            if apply_mode and any(not c.get('identity') or (opts['selective'] and not c.get('ranges')) for _,c in enabled_pairs):
                return {'ok':False,'error':_tr(self._lang,'Opakuj chráněný DRY-RUN.','Repeat protected DRY-RUN.')}
        windows_plan={}
        if apply_mode and not xmode and 'windows113' in raw_cfg:
            choice=raw_cfg['windows113']
            current=self._ez_volume_info(vol_info)
            if not isinstance(choice,dict) or not current.get('guid') or current.get('guid')!=choice.get('guid') or current.get('system')!=choice.get('system'):
                return dict(ok=False,error=_tr(self._lang,'Cílový svazek se změnil.','Target volume changed.'))
            if current.get('system'):
                windows_plan={k:choice.get(k) is True for k in ('before','after','deep','point','winre')}
                if any(windows_plan.values()) and not self._admin_mode:return dict(ok=False,error='Windows · Admin')
                if any(windows_plan.values()):windows_plan['guid']=current['guid']
                else:windows_plan={}
        if apply_mode and method == "move":
            if drive_letter is None or is_remote:
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Metoda NTFS Move (FSCTL_MOVE_FILE) funguje jen na lokálním NTFS oddílu (např. C:\\).", "NTFS Move (FSCTL_MOVE_FILE) only works on a local NTFS volume (e.g. C:\\)."),
                }
            if not fs_type:
                retry_info=resolve_volume_info(abs_target)
                if x_disk_id(retry_info)==x_disk_id(vol_info):
                    fs_type=str(retry_info.get("fs_type") or "").upper()
            if fs_type != "NTFS":
                return {
                    "ok": False,
                    "error": _tr(self._lang, f"Metoda NTFS Move vyžaduje souborový systém NTFS (zjištěno {fs_type}). Zvol v1 Bezpečný přepis.", f"NTFS Move requires NTFS filesystem (detected {fs_type}). Choose v1 Safe Replace."),
                }
            if not self._admin_mode:
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Metoda NTFS Move vyžaduje spuštění programu jako Správce.", "NTFS Move requires running the program as Administrator."),
                }
        move_unavailable = (method == "hybrid" and (not drive_letter or is_remote or
                            fs_type != "NTFS" or not self._admin_mode))

        if apply_mode:
            with closing(x_db(self)) as db:
                held=active_hold(db,x_disk_id(vol_info))
            if held:
                return dict(ok=False,error=_tr(self._lang,'Po alarmu zkontroluj disk a dokonči nový Scan V4. ','After an alert check the disk and complete a new V4 Scan. ')+held['stamp']+' '+held['reason'])
        retest4=data_only4=False
        if opts['safe'] and apply_mode:
            if dry_meta_snapshot.get('v4_scan')!=1:
                return dict(ok=False,error=_tr(self._lang,'Po aktualizaci zopakuj Scan V4.','Repeat V4 Scan after upgrading.'))
            try:age=v4_age(dry_meta_snapshot,self._lang)
            except ValueError as exc:return dict(ok=False,error=str(exc))
            retest4=age>=86400
            smart=x_smart(drive_letter)
            if x_unsafe(smart):
                if telemetry_fault(smart):
                    with closing(x_db(self)) as db:v4_hold(db,x_disk_id(vol_info),smart,'SMART')
                return dict(ok=False,error=telemetry_message(smart,self._lang))
            try:write_gate113(smart,raw_cfg.get('wearConfirmed'),self._lang)
            except MoveSafetyStop as exc:return dict(ok=False,error=str(exc))
            if smart['temp_c']>=70:
                return dict(ok=False,error=smart_warning(self._lang) if x_health(smart) else _tr(self._lang,'Ověř SMART a teplotu pod 70 °C.','Check SMART and temperature below 70 °C.'))
            extra4={}
            if full4:
                if dry_meta_snapshot.get('min_size_mb')!=min_size_mb or any(not c.get('metrics',{}).get('analysis_sha') for _,c in enabled_pairs):
                    return dict(ok=False,error=_tr(self._lang,'Opakuj analýzu V4 Full se stejnou minimální velikostí.','Repeat V4 Full analysis with matching minimum size.'))
                cs=x_cluster_size(vol_info['real_root'])
                if not cs:return dict(ok=False,error='NTFS cluster size unavailable')
                estimate=sum(((c['size']+cs-1)//cs)*cs for _,c in enabled_pairs)
                over=estimate>max_write_bytes_chk
                key=(queue_version,x_disk_id(vol_info),abs_target,estimate,max_write_gb,measure4,block_mb,queue_order)
                with self._lock:
                    if preview:
                        token=os.urandom(24).hex()
                        self._full4_confirmation=(token,key,time.monotonic())
                        extra4=dict(token=token,estimate=estimate,over=over,analysis=dry_meta_snapshot.get('analysis4',{}))
                    else:
                        token,original,stamp=getattr(self,'_full4_confirmation',('',None,0))
                        self._full4_confirmation=('',None,0)
                        if over or not token or raw_cfg.get('token4')!=token or original!=key or time.monotonic()-stamp>300 or raw_cfg.get('backup4') is not True:
                            return dict(ok=False,error=_tr(self._lang,'Zkontroluj limit a znovu potvrď V4 Full a zálohu.','Review the budget and confirm V4 Full and backup again.'))
            tasks=[] if not full4 and self._ez_volume_info(vol_info).get('system') is False else v4_maintenance()
            data_only4=raw_cfg.get('data_only4') is True
            if preview:
                return dict(**extra4,ok=True,version=queue_version,guid=x_disk_id(vol_info),disk=vol_info['phys_nums'][0],
                            temp=smart['temp_c'],tasks=tasks,age=round(age/3600,2),retest=retest4,
                            count=len(enabled_pairs),gib=sum(c['size'] for _,c in enabled_pairs)/2**30,limit=max_write_gb)
            if raw_cfg.get('version4')!=queue_version or (tasks and not data_only4):
                return dict(ok=False,error=_tr(self._lang,'Zopakuj potvrzení V4. Zkontroluj frontu a údržbu.','Repeat V4 confirmation. Check queue and maintenance.'))
        if preview:return dict(ok=False,error="V4 APPLY")
        phys_nums = vol_info.get("phys_nums") or ([get_physical_drive_number(drive_letter + "\\")] if drive_letter else [])
        phys_nums = [p for p in phys_nums if p is not None]
        phys_num = phys_nums[0] if phys_nums else None
        h_disk_mutex, lock_ok, _busy_p = acquire_physical_disk_mutexes(phys_nums)
        if not lock_ok:
            return {
                "ok": False,
                "error": _tr(self._lang, f"Na fyzickém disku Disk {phys_num} (kam patří i {drive_letter}\\) už běží jiná instance SSD Gentle Refresh! Souběžný přístup ke stejnému SSD je zablokován.", f"Another SSD Gentle Refresh instance is already running on physical Disk {phys_num} (which also hosts {drive_letter}\\)! Concurrent access to the same SSD is blocked."),
            }

        cfg: Dict[str, Any] = {
             "windows113":windows_plan,"wearConfirmed":raw_cfg.get("wearConfirmed") is True,
             "full4":full4,"measure4":measure4,"retest4":retest4,"data_only4":data_only4,
             "x20":opts,"disk20":x_disk_id(vol_info) or os.path.splitdrive(abs_target)[0],"xmode":xmode,"tasks20":items20 or [],
            "target": abs_target,
            "apply": apply_mode,
            "use_dry_queue": use_dry_queue,
            "queue_volume": queue_volume(vol_info) if use_dry_queue else '',
            "dry_all_candidates": dry_all_snapshot,
            "dry_run_order": dry_run_order,
            "dry_meta": dry_meta_snapshot,
            "queue_order": queue_order,
            "method": method,
            "threshold": threshold,
            "hybrid_fallback":bool(raw_cfg.get("hybrid_fallback",True)),
            "move_unavailable":move_unavailable,
            "retry_locked":bool(raw_cfg.get("retry_locked",True)),
            "prefer_contiguous":bool(raw_cfg.get("prefer_contiguous",True)),
            "verify_clusters":bool(raw_cfg.get("verify_clusters",True)) or opts["safe"] or opts["selective"],
            "min_size_mb": min_size_mb,
            "max_write_gb": max_write_gb,
            "block_mb": block_mb,
            "include_system": bool(raw_cfg.get("include_system", True)),
            "full_refresh": False if use_dry_queue else bool(raw_cfg.get("full_refresh", False)),
            "avg_only": bool(raw_cfg.get("avg_only", False)),
            "verify_move_sha": bool(raw_cfg.get("verify_move_sha", True)),
            "no_jitter": full4 or not bool(raw_cfg.get("anti_jitter", True)),
            "skip_onedrive": bool(raw_cfg.get("skip_onedrive", True)),
            "ignore_log": bool(raw_cfg.get("ignore_log", False)),
            "auto_trim": bool(raw_cfg.get("auto_trim", False)),
            "thermal_guard": bool(raw_cfg.get("thermal_guard", True)),
            "thermal_max_c": thermal_max_c,
            "fs_type": fs_type or "NTFS",
            "vol_guid": vol_info.get("vol_guid", ""),
            "real_root": vol_info.get("real_root", ""),
            "final_target": vol_info.get("final_path", abs_target),
        }

        with self._lock:
            if use_dry_queue and (queue_version!=self._dry_queue_ver or self._queue_error):
                release_physical_disk_mutex(h_disk_mutex)
                return dict(ok=False,error=_tr(self._lang,'Fronta se změnila. Potvrď ji znovu.','Queue changed. Confirm again.'))
            if self._closing:
                release_physical_disk_mutex(h_disk_mutex)
                return {"ok": False, "error": _tr(self._lang, "Aplikace se právě ukončuje.", "Application is shutting down.")}
            self._running = True
            self._active_disk_mutex = h_disk_mutex
            self._active_disk_phys = phys_num
            self._job_kind = "apply_queue" if use_dry_queue else ("apply" if apply_mode else "dry")
            self._stats = self._empty_stats()
            self._pending_logs.clear()
            self._status = _tr(self._lang, "Spouštím obnovu z fronty DRY-RUN..." if use_dry_queue else "Spouštím operaci...", "Starting refresh from DRY-RUN queue..." if use_dry_queue else "Starting operation...")
            self._current_file = abs_target
            self._pause_started_at = None
            self._paused_accum_s = 0.0
            self._avg_only = bool(cfg["avg_only"])
            self._progress = self._empty_progress()
            self._progress["apply_mode"] = apply_mode
            self._progress["avg_only"] = bool(cfg["avg_only"])
            self._progress["tbw_limit_bytes"] = int(max_write_gb * (1024 ** 3)) if apply_mode else 0
            if use_dry_queue:
                self._progress["mode"] = "exact"
                self._progress["pct"] = 0.0
                self._progress["total_bytes"] = sum(int(dry_all_snapshot[i].get("size", 0)) for i in dry_run_order)
                self._progress["files_total"] = len(dry_run_order)
            else:
                is_root_start = bool(drive_letter) and os.path.normpath(abs_target).rstrip("\\").upper() == drive_letter.upper()
                self._progress["mode"] = "indeterminate"
                self._progress["pct"] = 0.0 if is_root_start else None
            if xmode:pass
            elif not raw_cfg.get("ez_defaults"):
                _last_upd = {
                    k: raw_cfg.get(k) for k in (
                        *GAME_SCOPE_KEYS, "target", "method", "threshold", "min_size_mb", "max_write_gb", "block_mb",
                        "include_system", "full_refresh", "avg_only", "verify_move_sha",
                        "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
                        "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
                    ) if k in raw_cfg
                }
                _last_upd["method"] = req_method
                self._config_data.setdefault("last", {}).update(_last_upd)
            elif "target" in raw_cfg:
                self._config_data.setdefault("last", {}).update({k:raw_cfg[k] for k in ("target",*GAME_SCOPE_KEYS) if k in raw_cfg})
            self._save_config_file_locked()
        graph_thresh = (
            float(dry_meta_snapshot.get("threshold", threshold))
            if (use_dry_queue and dry_meta_snapshot)
            else threshold
        )
        self._reset_graph(graph_thresh, abs_target)

        try:
            aborted_closing = False
            with self._lock:
                if self._closing:
                    self._running = False
                    self._job_kind = ""
                    self._active_disk_mutex = None
                    aborted_closing = True
                else:
                    self._stop_event.clear()
                    self._pause_event.clear()
                    t = threading.Thread(target=self._worker_run, args=(cfg,), daemon=True)
                    self._worker_thread = t
                    t.start()
            if aborted_closing:
                release_physical_disk_mutex(h_disk_mutex)
                return {"ok": False, "error": _tr(self._lang, "Aplikace se právě ukončuje.", "Application is shutting down.")}
        except Exception as e:
            with self._lock:
                self._worker_thread = None
                self._running = False
                self._job_kind = ""
            set_prevent_sleep(False)
            self._release_active_disk_mutex()
            return {"ok": False, "error": str(e)}
        return {"ok": True}


class WorkerAPI:
    def _worker_run(self, cfg: Dict[str, Any]) -> None:
        set_prevent_sleep(True)
        lang = self._lang
        target_path = cfg["target"]
        apply_mode = cfg["apply"]
        use_dry_queue = bool(apply_mode and cfg.get("use_dry_queue", False))
        dry_all_snapshot: List[Dict[str, Any]] = list(cfg.get("dry_all_candidates") or []) if use_dry_queue else []
        dry_run_order: List[int] = list(cfg.get("dry_run_order") or []) if use_dry_queue else []
        dry_snapshot: List[Dict[str, Any]] = [dry_all_snapshot[i] for i in dry_run_order] if use_dry_queue else []
        dry_meta_in: Optional[Dict[str, Any]] = dict(cfg["dry_meta"]) if (use_dry_queue and cfg.get("dry_meta")) else None
        auto_trim = bool(cfg.get("auto_trim", False))
        thermal_guard = bool(cfg.get("thermal_guard", True))
        thermal_max_c = int(cfg.get("thermal_max_c", THERMAL_DEFAULT_MAX_C))
        thermal_resume_c = max(30, thermal_max_c - THERMAL_HYSTERESIS_C)
        last_thermal_check_t = 0.0
        real_r_cfg = str(cfg.get("real_root") or "")
        effective_vol_root = real_r_cfg or str(cfg.get("final_target") or target_path)
        _drv_cand = get_local_drive_letter(effective_vol_root)
        if _drv_cand and real_r_cfg and os.path.normpath(real_r_cfg).rstrip("\\").upper() != _drv_cand.upper():
            # Volume mounted into a subfolder (e.g. C:\mnt\ssd\): NEVER bind Move/thermal/Auto-TRIM to host C:!
            target_drive_letter = None
        else:
            target_drive_letter = _drv_cand
        method = cfg["method"]
        threshold = cfg["threshold"]
        p5_threshold = threshold * 0.6
        min_size_bytes = int(cfg["min_size_mb"] * 1024 * 1024)
        max_write_bytes = int(cfg["max_write_gb"] * (1024 ** 3))
        block_size = cfg["block_mb"] * 1024 * 1024
        include_system = cfg["include_system"]
        full_refresh = False if use_dry_queue else cfg["full_refresh"]
        avg_only = bool(cfg.get("avg_only", False))
        verify_move_sha = cfg["verify_move_sha"]
        no_jitter = cfg["no_jitter"]
        skip_onedrive = cfg["skip_onedrive"]
        ignore_log = cfg["ignore_log"]

        allow_hardlinks = method in ("hybrid", "move")
        use_backup_semantics = bool(self._privs.get("SeBackupPrivilege"))
        log_thresh = float(dry_meta_in.get("threshold", threshold)) if dry_meta_in else threshold
        trig_thresh = log_thresh if use_dry_queue else threshold
        trig_p5_thresh = trig_thresh * 0.6

        done_set: Set[Tuple[str, int, int]] = set()
        hybrid = method == "hybrid" and apply_mode
        move_mode = apply_mode and method in ("move","hybrid")
        strict_move = bool(cfg.get("x20",{}).get("safe") or cfg.get("x20",{}).get("selective"))
        v3 = method=="move" and not strict_move
        partial = {}
        pending = {}
        if apply_mode and (move_mode or not ignore_log):
            done_set = load_done_log(self._log_path, log_thresh, full_refresh or cfg.get("full4"),
                                     pending if move_mode else None, move_mode and verify_move_sha, partial if move_mode else None)
        safety_reason = ""
        retry_items = []
        retrying = False
        def second_pass(items):
            nonlocal retrying
            yield from items
            if retry_items:
                retrying = True
                emit(_tr(lang,"[NTFS] Druhý průchod","[NTFS] Second pass")+f" · {len(retry_items)}\n","info")
                yield from retry_items

        def defer_locked(exc,reading=False):
            code = getattr(exc,"winerror",None)
            if move_mode and code == 5:
                emit(_tr(lang,"[NTFS] Přístup odepřen. Zkontroluj oprávnění.","[NTFS] Access denied. Check permissions.")+f" · {clean_path}\n","warn")
            if (move_mode or strict_move) and (code == 5 or ((retrying or not cfg.get("retry_locked", True)) and code in (32,33))):
                if reading and code in (32,33):
                    stats["locked_read_skipped"] += 1
                    return True
                stats["still_locked"] += 1
                stats["locked_bytes"] += int(item["size"] if use_dry_queue else item[1])
                if code in (32,33):
                    emit(_tr(lang,"[NTFS] Čeká na uvolnění","[NTFS] Waiting for unlock")+f" · {clean_path}\n","warn")
                    return True
            if not (move_mode or strict_move) or retrying or not cfg.get("retry_locked", True):
                return False
            if code not in (32,33):
                return False
            retry_items.append((item_idx,item))
            stats["retry_queued"] += 1
            emit(_tr(lang,"[NTFS] Zkusím znovu","[NTFS] Will retry")+f" · {clean_path}\n","warn")
            return True

        def check_media(exc,path):
            if (move_mode or strict_move) and getattr(exc,"winerror",None) in (21,23,27,29,30,31,1117,1167,1392,1393):
                v4_alarm(session,{},str(exc))
                raise MoveSafetyStop(f"{path} · {exc}") from exc


        job_start_t = time.perf_counter()
        if use_dry_queue:
            prog_mode = "exact"
            prog_total_bytes = sum(int(c.get("size", 0)) for c in dry_snapshot)
            prog_files_total = len(dry_snapshot)
        else:
            drive_l = get_local_drive_letter(target_path)
            is_drive_root = bool(drive_l) and os.path.normpath(target_path).rstrip("\\").upper() == drive_l.upper()
            prog_total_bytes = 0
            prog_files_total = 0
            prog_mode = "indeterminate"
            if is_drive_root:
                try:
                    used_b = shutil.disk_usage(target_path).used
                    if used_b > 0:
                        prog_mode = "approx"
                        prog_total_bytes = int(used_b)
                except OSError:
                    pass

        file_pass = not use_dry_queue
        used_snapshot = prog_total_bytes if prog_mode=='approx' else 0
        if file_pass:
            prog_mode='inventory' if full_refresh else 'file_scan'
            prog_total_bytes=0
        prog_done_bytes = 0
        prog_files_done = 0

        def emit(msg: str, level: str = "info") -> None:
            self._emit_log(msg, level)

        def set_status(status: str, cur_file: str, st: Dict[str, Any]) -> None:
            with self._lock:
                self._status = status
                self._current_file = cur_file
                self._stats = dict(st)

        def update_progress(
            in_flight_bytes: int = 0,
            cur_file_pct: Optional[float] = None,
            cur_phase: str = "",
            force_pct: Optional[float] = None,
        ) -> None:
            now_p = time.perf_counter()
            done_eff = int(stats.get('scanned_bytes',0)) if file_pass else max(0, prog_done_bytes + in_flight_bytes)
            with self._lock:
                paused_extra = (now_p - self._pause_started_at) if self._pause_started_at is not None else 0.0
                elapsed_s = max(0.0, (now_p - job_start_t) - self._paused_accum_s - paused_extra)
                speed_mb: Optional[float] = None
                eta_s: Optional[float] = None
                pct_val: Optional[float] = force_pct
                if elapsed_s >= 1.0 and done_eff > 0:
                    bps = done_eff / elapsed_s
                    speed_mb = bps / 1_000_000.0
                    if prog_mode in ("exact", "approx") and prog_total_bytes > 0 and elapsed_s >= 1.5 and done_eff >= 8 * 1024 * 1024:
                        eta_s = max(0.0, (prog_total_bytes - done_eff) / max(bps, 1.0))
                if pct_val is None and prog_mode in ("exact", "approx") and prog_total_bytes > 0:
                    raw_pct = (done_eff / prog_total_bytes) * 100.0
                    cap = 100.0 if prog_mode == "exact" else 99.5
                    pct_val = max(0.0, min(cap, raw_pct))
                self._progress = {
                    "mode": prog_mode,
                    "used_bytes": used_snapshot,
                    "pct": round(pct_val, 2) if pct_val is not None else None,
                    "done_bytes": int(done_eff),
                    "total_bytes": int(prog_total_bytes),
                    "files_done": int(prog_files_done),
                    "files_total": int(prog_files_total),
                    "cur_file_pct": round(cur_file_pct, 1) if cur_file_pct is not None else None,
                    "cur_phase": cur_phase,
                    "eta_s": round(eta_s, 1) if eta_s is not None else None,
                    "speed_mb_s": round(speed_mb, 1) if speed_mb is not None else None,
                    "tbw_used_bytes": int(stats["refreshed_bytes"]),
                    "tbw_limit_bytes": int(max_write_bytes) if apply_mode else 0,
                    "apply_mode": apply_mode,
                    "avg_only": avg_only,
                }

        def make_file_cb(cur_size: int, read_path=None):
            def _cb(frac: float, phase: str) -> None:
                if read_path and not apply_mode:check_thermal_guard(read_path)
                f_clamped = max(0.0, min(1.0, float(frac)))
                update_progress(
                    in_flight_bytes=int(f_clamped * cur_size),
                    cur_file_pct=f_clamped * 100.0,
                    cur_phase=phase,
                )
            return _cb

        next_maintenance_check=0
        def check_thermal_guard(cur_file: str, force_now: bool = False, sample=None) -> None:
            nonlocal last_thermal_check_t
            if not target_drive_letter or (not apply_mode and not thermal_guard):
                return
            nonlocal next_maintenance_check
            now_th = time.perf_counter()
            if apply_mode and cfg.get('full4') and now_th>=next_maintenance_check:
                if v4_maintenance():
                    raise MoveSafetyStop(_tr(lang,'Nelze vyloučit údržbu Windows.','Possible Windows maintenance.'))
                next_maintenance_check=now_th+10
            if not force_now and last_thermal_check_t and (now_th - last_thermal_check_t) < THERMAL_CHECK_INTERVAL_S:
                return
            last_thermal_check_t = now_th
            tel = sample if sample is not None else query_drive_telemetry(target_drive_letter + "\\")
            temp_c = tel.get("temp_c")
            v4_peak(session,tel)
            if session and (session.strict or (apply_mode and session.opt.get('smart_guard'))) and x_unsafe(tel):
                v4_alarm(session,tel,'SMART / temperature')
                raise MoveSafetyStop(telemetry_message(tel,lang))
            if apply_mode:write_gate113(tel,cfg.get('wearConfirmed'),lang)
            if not thermal_guard:return
            if temp_c is None or temp_c < thermal_max_c:
                return
            cool_start = time.perf_counter()
            emit(
                _tr(
                    lang,
                    f"[TEPELNÁ POJISTKA] Disk {target_drive_letter}\\ dosáhl {temp_c} °C "
                    f"(limit {thermal_max_c} °C) — čekám na vychladnutí na ≤ {thermal_resume_c} °C...\n",
                    f"[THERMAL GUARD] Drive {target_drive_letter}\\ reached {temp_c} °C "
                    f"(limit {thermal_max_c} °C) — waiting to cool to ≤ {thermal_resume_c} °C...\n",
                ),
                "warn",
            )
            with self._lock:
                cool_prev_paused = self._paused_accum_s
                self._progress["cur_file_pct"] = None
                self._progress["cur_phase"] = _tr(lang, "Chlazení", "Cooling")
            set_status(_tr(lang, f"Chlazení SSD ({temp_c} °C → ≤ {thermal_resume_c} °C)...", f"Cooling SSD ({temp_c} °C → ≤ {thermal_resume_c} °C)..."), cur_file, stats)
            cool_deadline = time.perf_counter() + 900.0
            none_streak = 0
            try:
                while True:
                    for _ in range(int(THERMAL_POLL_SLEEP_S * 5)):
                        check_pause_and_stop(self._stop_event, self._pause_event)
                        time.sleep(0.2)
                    tel2 = query_drive_telemetry(target_drive_letter + "\\")
                    v4_peak(session,tel2)
                    t2 = tel2.get("temp_c")
                    if session and (session.strict or (apply_mode and session.opt.get("smart_guard"))) and x_unsafe(tel2):
                        v4_alarm(session,tel2,'SMART / temperature')
                        raise MoveSafetyStop(telemetry_message(tel2,lang))
                    if apply_mode:write_gate113(tel2,cfg.get('wearConfirmed'),lang)
                    if t2 is None:
                        none_streak += 1
                        if none_streak < 3:
                            continue
                        raise MoveSafetyStop(_tr(lang,"Při chlazení zmizel údaj o teplotě.","Temperature unavailable during cooling."))
                    none_streak = 0
                    if t2 <= thermal_resume_c:
                        emit(
                            _tr(
                                lang,
                                f"[TEPELNÁ POJISTKA] SSD vychladlo na {t2} °C — pokračuji.\n",
                                f"[THERMAL GUARD] SSD cooled to {t2} °C — resuming.\n",
                            ),
                            "ok",
                        )
                        last_thermal_check_t = time.perf_counter()
                        return
                    if time.perf_counter() >= cool_deadline:
                        raise MoveSafetyStop(_tr(lang,"SSD nevychladlo do 15 minut.","SSD did not cool within 15 minutes."))
                    set_status(_tr(lang, f"Chlazení SSD ({t2} °C → ≤ {thermal_resume_c} °C)...", f"Cooling SSD ({t2} °C → ≤ {thermal_resume_c} °C)..."), cur_file, stats)
            finally:
                with self._lock:
                    user_paused_during = max(0.0, self._paused_accum_s - cool_prev_paused)
                    self._paused_accum_s += max(0.0, (time.perf_counter() - cool_start) - user_paused_during)

        if use_dry_queue:
            q_bytes = sum(int(c.get("size", 0)) for c in dry_snapshot)
            mode_str = _tr(lang, "APPLY Z FRONTY DRY-RUN (BEZ OPAKOVANÉHO SKENU)", "APPLY FROM DRY-RUN QUEUE (NO RE-SCAN)")
            sel_str = _tr(
                lang,
                f"FRONTA Z DRY-RUN ({len(dry_snapshot)} souborů, {q_bytes / (1024**3):.2f} GiB)",
                f"DRY-RUN QUEUE ({len(dry_snapshot)} files, {q_bytes / (1024**3):.2f} GiB)",
            )
            if avg_only:
                sel_str += _tr(lang, f" | JEN AVG (< {trig_thresh:.0f} MB/s)", f" | AVG ONLY (< {trig_thresh:.0f} MB/s)")
        else:
            mode_str = _tr(lang, "APPLY (REÁLNÁ OBNOVA)", "APPLY (LIVE REFRESH)") if apply_mode else _tr(lang, "DRY-RUN (POUZE TEST / ČTENÍ)", "DRY-RUN (READ-ONLY TEST)")
            if full_refresh:
                sel_str = _tr(lang, "FULL REFRESH (vše bez měření rychlosti)", "FULL REFRESH (all files without speed check)")
            elif avg_only:
                sel_str = _tr(lang, f"CHYTRÝ — JEN PRŮMĚR (avg < {threshold:.0f} MB/s, P5 ignorováno)", f"SMART — AVG ONLY (avg < {threshold:.0f} MB/s, P5 ignored)")
            else:
                sel_str = _tr(lang, f"CHYTRÝ (avg < {threshold:.0f} MB/s nebo P5 < {p5_threshold:.0f} MB/s)", f"SMART (avg < {threshold:.0f} MB/s or P5 < {p5_threshold:.0f} MB/s)")

        yes_no = lambda b: _tr(lang, "ANO" if b else "NE", "YES" if b else "NO")
        emit("=" * 86 + "\n", "header")
        emit(_tr(lang, f"SSD Gentle Refresh v{VERSION} (ověření výsledného souboru)\n", f"SSD Gentle Refresh v{VERSION} (final file verification)\n"), "header")
        emit(_tr(lang, f"Režim:           {mode_str}\n", f"Mode:            {mode_str}\n"), "header")
        emit(_tr(lang, f"Metoda:          {METHOD_LABELS_I18N[lang][method]}\n", f"Method:          {METHOD_LABELS_I18N[lang][method]}\n"), "header")
        emit(_tr(lang, f"Cíl:             {target_path}\n", f"Target:          {target_path}\n"), "header")
        emit(_tr(lang, f"Výběr souborů:   {sel_str}\n", f"Selection:       {sel_str}\n"), "header")
        if use_dry_queue and dry_meta_in:
            if dry_meta_in.get("stopped"):
                emit(_tr(lang, "Poznámka fronty: Předchozí běh/DRY-RUN nebyl dokončen — obnovují se zachycené zbývající položky.\n", "Queue note: Previous run/DRY-RUN was incomplete — refreshing captured remaining items.\n"), "warn")
            if dry_meta_in.get("method") and dry_meta_in["method"] != method:
                emit(
                    _tr(
                        lang,
                        f"Poznámka metody: DRY-RUN běžel s '{dry_meta_in['method']}', nyní APPLY s '{method}'.\n",
                        f"Method note: DRY-RUN ran with '{dry_meta_in['method']}', now APPLY uses '{method}'.\n",
                    ),
                    "warn",
                )
        emit(_tr(lang, f"Systémové složky:{yes_no(include_system)} | Hardlinky: {'ANO (NTFS Move)' if allow_hardlinks else 'NE (chráněno)'}\n", f"System folders:  {yes_no(include_system)} | Hardlinks: {'YES (NTFS Move)' if allow_hardlinks else 'NO (protected)'}\n"), "header")
        emit(_tr(lang, f"Min. velikost:   {cfg['min_size_mb']:.1f} MiB | Blok: {cfg['block_mb']} MiB\n", f"Min size:        {cfg['min_size_mb']:.1f} MiB | Block: {cfg['block_mb']} MiB\n"), "header")
        if apply_mode and target_drive_letter:
            try:
                sm_drv = query_drive_telemetry(target_drive_letter + "\\")
                sm_msgs: List[str] = []
                sm_hp = sm_drv.get("health_pct")
                if sm_hp is None and sm_drv.get("pct_used") is not None:
                    sm_hp = max(0, 100 - int(sm_drv["pct_used"]))
                if sm_drv.get("crit_warning"):
                    sm_msgs.append(_tr(lang, f"Critical Warning 0x{int(sm_drv['crit_warning']):02X}", f"Critical Warning 0x{int(sm_drv['crit_warning']):02X}"))
                if sm_drv.get("media_errors") and int(sm_drv["media_errors"]) > 0:
                    sm_msgs.append(_tr(lang, f"chyby médií / realokované sektory: {sm_drv['media_errors']}", f"media errors / reallocated sectors: {sm_drv['media_errors']}"))
                sp, spt = sm_drv.get("avail_spare"), sm_drv.get("avail_spare_thresh")
                if sp is not None and spt is not None and int(sp) <= int(spt):
                    sm_msgs.append(_tr(lang, f"nízká rezerva bloků {sp}% (limit {spt}%)", f"low spare blocks {sp}% (threshold {spt}%)"))
                if sm_hp is not None and int(sm_hp) < 70:
                    sm_msgs.append(_tr(lang, f"nízké zdraví SSD {sm_hp}%", f"low SSD health {sm_hp}%"))
                if sm_msgs:
                    emit(_tr(lang, f"[S.M.A.R.T. VAROVÁNÍ] Disk {target_drive_letter}\\: {' · '.join(sm_msgs)}\n", f"[S.M.A.R.T. WARNING] Drive {target_drive_letter}\\: {' · '.join(sm_msgs)}\n"), "warn")
            except Exception:
                pass
        if apply_mode:
            emit(_tr(lang, f"TBW pojistka:    {cfg['max_write_gb']:.1f} GiB | Log záznamů: {len(done_set)}\n", f"TBW cap:         {cfg['max_write_gb']:.1f} GiB | Log entries: {len(done_set)}\n"), "header")
        emit("=" * 86 + "\n", "header")

        stats = self._empty_stats()
        launch_auto_trim_drive: Optional[str] = None
        dry_candidates: List[Dict[str, Any]] = []
        unreadable_dirs: List[str] = []
        scan_completed_ok = False
        root_blocked_onedrive = False
        done_dry_indices: Set[int] = set()
        dry_queue_started = False
        slowest_heap: List[Tuple[float, float, int, Dict[str, Any]]] = []
        slowest_seq = 0
        bytes_since_cooldown = 0
        tbw_limit_reached = False
        stopped_by_user = False
        last_ui_push = 0.0
        final_msg = _tr(lang, "Hotovo.", "Done.")
        next_pt_id = 1

        vol_ctx: Optional[VolumeMoveContext] = None
        csv_file = None
        csv_writer = None
        csv_unflushed = 0
        last_csv_flush = time.perf_counter()
        log_file = None
        log_unflushed = 0
        last_log_flush = time.perf_counter()
        log_write_warned = False

        def record_slowest(rec: Dict[str, Any]) -> None:
            nonlocal slowest_seq
            slowest_seq += 1
            item = (-rec["p5"], -rec["avg"], slowest_seq, rec)
            if len(slowest_heap) < 15:
                heapq.heappush(slowest_heap, item)
            elif item > slowest_heap[0]:
                heapq.heapreplace(slowest_heap, item)

        def alloc_pt_id() -> int:
            nonlocal next_pt_id
            pid = next_pt_id
            next_pt_id += 1
            return pid

        def write_jsonl_record(record: Dict[str, Any]) -> None:
            nonlocal log_file, log_unflushed, last_log_flush, log_write_warned
            line = json.dumps(record, ensure_ascii=False) + "\n"
            try:
                if log_file is None:
                    log_file = open(self._log_path, "a", encoding="utf-8")
                log_file.write(line)
                log_unflushed += 1
                now_l = time.perf_counter()
                if log_unflushed >= 32 or (now_l - last_log_flush) >= 1.0:
                    log_file.flush()
                    log_unflushed = 0
                    last_log_flush = now_l
            except OSError as e_log:
                if not log_write_warned:
                    log_write_warned = True
                    emit(
                        _tr(
                            lang,
                            f"[VAROVÁNÍ LOG] Nelze zapisovat historii do {self._log_path} ({e_log}). "
                            f"Průběh běhu se nebude ukládat pro navázání.\n",
                            f"[LOG WARNING] Cannot write history to {self._log_path} ({e_log}). "
                            f"Progress will not be saved for resuming.\n",
                        ),
                        "warn",
                    )

        def write_csv_row(
            idx_num: int,
            cum_gib_v: float,
            size_mib_v: float,
            avg_v: Optional[float],
            p5_v: Optional[float],
            after_v: Optional[float],
            status_v: str,
            engine_v: str,
            path_v: str,
        ) -> None:
            nonlocal csv_unflushed, last_csv_flush
            if csv_writer is None or csv_file is None:
                return
            with self._csv_lock:
                csv_writer.writerow([
                    idx_num,
                    f"{cum_gib_v:.4f}",
                    f"{size_mib_v:.2f}",
                    f"{avg_v:.1f}" if avg_v is not None else "",
                    f"{p5_v:.1f}" if p5_v is not None else "",
                    f"{after_v:.1f}" if after_v is not None else "",
                    status_v,
                    engine_v,
                    path_v,
                ])
                self._csv_row_count += 1
                csv_unflushed += 1
                now_t = time.perf_counter()
                if csv_unflushed >= 32 or (now_t - last_csv_flush) >= 1.0:
                    try:
                        csv_file.flush()
                    except OSError:
                        pass
                    csv_unflushed = 0
                    last_csv_flush = now_t

        session=None
        win_plan=cfg.get('windows113') if apply_mode else None
        win_started=False
        def win_step(label):
            check_pause_and_stop(self._stop_event,self._pause_event)
            title='Windows · '+label
            set_status(title,'',stats)
            emit(title+'\n','info')
        try:
            if cfg.get('x20'):
                self._live20={}
                self._review={}
                session=XRun(self,cfg,target_drive_letter)
                sm=session.data['before']
                if apply_mode and active_hold(session.db,session.disk):
                    raise RuntimeError('SMART · Scan V4')
                warn_read113(self,sm,session.data)
                if session.opt['safe'] and x_unsafe(sm):
                    v4_alarm(session,sm,'SMART / temperature')
                    raise MoveSafetyStop(telemetry_message(sm,lang))
                if not apply_mode and thermal_guard:
                    check_thermal_guard(target_path,force_now=True,sample=sm)
                if apply_mode:write_gate113(sm,cfg.get('wearConfirmed'),lang)
                if x_health(sm):
                    if apply_mode and (session.strict or session.opt.get('smart_guard')):
                        raise RuntimeError(smart_warning(lang))
                    emit(smart_warning(lang)+'\\n','warn')
                if apply_mode and (session.strict or session.opt.get('smart_guard')) and x_unsafe(sm):

                    raise RuntimeError(_tr(lang,'SMART nebo teplota chybí, případně disk hlásí problém. Zápis zablokován.','SMART or temperature unavailable or drive warning. Writes blocked.'))
                if win_plan:
                    if (sm.get('temp_c') or 0)>=thermal_max_c:raise MoveSafetyStop('Windows · '+str(thermal_max_c)+' °C')
                    if x_disk_id(resolve_volume_info(target_path))!=win_plan['guid']:raise MoveSafetyStop('Windows · volume')
                    windows113(session,win_plan,False,win_step,lang)
                    check_pause_and_stop(self._stop_event,self._pause_event)
                    if x_disk_id(resolve_volume_info(target_path))!=win_plan['guid']:raise MoveSafetyStop('Windows · volume')
                    fresh=x_smart(target_drive_letter)
                    write_gate113(fresh,cfg.get('wearConfirmed'),lang)
                    if (session.strict or session.opt.get('smart_guard')) and x_unsafe(fresh):
                        raise MoveSafetyStop(telemetry_message(fresh,lang))
                    if (fresh.get('temp_c') or 0)>=thermal_max_c:raise MoveSafetyStop('Windows · '+str(thermal_max_c)+' °C')
                    if session.opt['safe'] and not cfg.get('data_only4') and v4_maintenance():
                        raise MoveSafetyStop(_tr(lang,'Po kontrole probíhá údržba Windows. Vyčkej a zopakuj kontrolu.','Windows maintenance after check. Wait and review again.'))
                    win_started=True
                if session.opt['adaptive']:
                    session.log('Adaptivní práh podle velikosti souboru','Adaptive threshold by file size')
            try:
                with self._csv_lock:
                    csv_file = open(self._tmp_csv_path, "w", encoding="utf-8-sig", newline="")
                    self._active_csv_file = csv_file
                    csv_writer = csv.writer(csv_file, delimiter=";")
                    csv_writer.writerow([
                        "index", "cum_gib", "size_mib", "avg_mb_s", "p5_mb_s",
                        "after_avg_mb_s", "status", "engine", "path",
                    ])
                    csv_file.flush()
            except OSError:
                with self._csv_lock:
                    self._active_csv_file = None
                csv_file = None
                csv_writer = None

            if move_mode:
                stats["move_mode"] = "V2" if hybrid else ("V3" if v3 else "NTFS Move")
                if session:
                    for row in session.db.execute("select id,path,data from journal where stage='PARTIAL_MOVE' and closed=0 order by id desc"):
                        meta=json.loads(row["data"])
                        if meta.get("disk")!=session.disk or not meta.get("identity"):
                            continue
                        k=(os.path.normcase(row["path"]),int(meta["size"]),int(meta["mtime"]))
                        if k not in done_set and k not in pending:
                            partial.setdefault(k,dict(meta,jid=row["id"],pre_sha=meta.get("sha")))
                    for row in session.db.execute("select id,path,data from journal where stage='PENDING_VERIFY' and closed=0 order by id"):
                        meta=json.loads(row['data'])
                        if meta.get('disk')!=session.disk or not meta.get('identity') or not meta.get('sha'):
                            continue
                        k = (os.path.normcase(row['path']),int(meta['size']),int(meta['mtime']))
                        pending.setdefault(k,dict(jid=row['id'],identity=meta['identity'],pre_sha=meta['sha'],
                            size=k[1],mtime_ns=k[2],path=row['path'],engine='ntfs_move'))
            if hybrid and (cfg.get("move_unavailable") or not target_drive_letter):
                emit(_tr(lang,"[NTFS] Move nedostupný. Pouze běžná data. Pro systémové soubory spusť jako správce na místním NTFS.\n",
                              "[NTFS] Move unavailable. Regular data only. For system files run as administrator on local NTFS.\n"),"warn")
            elif apply_mode and method in ("hybrid", "move"):
                drive = target_drive_letter
                if not drive:
                    raise RuntimeError(_tr(lang, "Metoda NTFS Move vyžaduje lokální oddíl s písmenem jednotky (např. C:\\).", "NTFS Move requires a local volume with a drive letter (e.g. C:\\)."))
                try:
                    vol_ctx = VolumeMoveContext(drive, block_size, lang=lang)
                    vol_ctx.prefer_contiguous = cfg.get("prefer_contiguous",True)
                    emit(
                        _tr(
                            lang,
                            f"[NTFS API] Oddíl {drive} otevřen: cluster {vol_ctx.cluster_size} B, "
                            f"celkem {vol_ctx.total_clusters:,} clusterů.\n",
                            f"[NTFS API] Volume {drive} opened: cluster {vol_ctx.cluster_size} B, "
                            f"{vol_ctx.total_clusters:,} clusters total.\n",
                        ),
                        "ok",
                    )
                except (OSError, RuntimeError) as ve:
                    if method == "hybrid":
                        emit(_tr(lang,f"[NTFS] Move nedostupný ({ve}). Obnovím jen běžná data.\n",
                                      f"[NTFS] Move unavailable ({ve}). Regular data only.\n"),"warn")
                        vol_ctx = None
                    else:
                        raise

            def run_slc_pause_and_thermal(cur_p: str) -> None:
                nonlocal bytes_since_cooldown
                while bytes_since_cooldown >= COOLDOWN_BYTES:
                    emit(
                        _tr(
                            lang,
                            f"[PAUZA SLC] Zapsáno/přesunuto {bytes_since_cooldown / (1024**3):.1f} GiB "
                            f"- {COOLDOWN_SECONDS}s pauza pro SLC cache a chlazení...\n",
                            f"[SLC PAUSE] Written/moved {bytes_since_cooldown / (1024**3):.1f} GiB "
                            f"- {COOLDOWN_SECONDS}s pause for SLC cache and cooling...\n",
                        ),
                        "warn",
                    )
                    slc_start = time.perf_counter()
                    with self._lock:
                        slc_prev_paused = self._paused_accum_s
                        self._progress["cur_file_pct"] = None
                        self._progress["cur_phase"] = _tr(lang, "SLC pauza", "SLC pause")
                    slc_lbl = _tr(lang, f"SLC / teplotní pauza ({COOLDOWN_SECONDS} s)...", f"SLC / thermal pause ({COOLDOWN_SECONDS} s)...") if thermal_guard else _tr(lang, f"SLC pauza ({COOLDOWN_SECONDS} s)...", f"SLC pause ({COOLDOWN_SECONDS} s)...")
                    set_status(slc_lbl, cur_p, stats)
                    try:
                        for _ in range(COOLDOWN_SECONDS * 10):
                            check_pause_and_stop(self._stop_event, self._pause_event)
                            time.sleep(0.1)
                    finally:
                        with self._lock:
                            up_slc = max(0.0, self._paused_accum_s - slc_prev_paused)
                            self._paused_accum_s += max(0.0, (time.perf_counter() - slc_start) - up_slc)
                    check_thermal_guard(cur_p, force_now=True)
                    bytes_since_cooldown -= COOLDOWN_BYTES

            def make_write_chunk_cb(cur_p: str, acc_ref: List[int]):
                def _on_chunk(delta_b: int) -> None:
                    nonlocal bytes_since_cooldown
                    acc_ref[0] += delta_b
                    bytes_since_cooldown += delta_b
                    if bytes_since_cooldown >= COOLDOWN_BYTES:
                        run_slc_pause_and_thermal(cur_p)
                    else:
                        check_thermal_guard(cur_p)
                return _on_chunk

            moved_here = set()
            pending_here = set()

            def verify_pending():
                key = (os.path.normcase(clean_path),file_size,mtime_ns)
                rec = pending.get(key)
                if not rec:
                    return False
                try:
                    if key not in pending_here:
                        pending_here.add(key)
                        stats["pending_verify"] += 1
                        stats["pending_bytes"] += file_size
                        stats["moved_unverified"] += 1
                    with x_locked(win_path,rec["identity"]):
                        speed,_,_,n,digest = scan_file_blocks(
                            win_path,buf,block_size,self._stop_event,self._pause_event,
                            use_backup_semantics=use_backup_semantics,compute_sha=True,file_size_hint=file_size)
                        if digest != rec["pre_sha"] or n != file_size:
                            stats["integrity_errors"] += 1
                            stats["integrity_bytes"] += file_size
                            raise MoveSafetyStop(f"SHA-256 · {clean_path} · {rec['pre_sha']} / {digest}")
                        x_guard(win_path,rec["identity"])
                        result = dict(rec,status="refreshed",sha_status="ok",sha_verified=True,sha256=digest,
                                      after_avg=speed,ts=datetime.datetime.now().isoformat(timespec="seconds"),detail="")
                        write_jsonl_record(result)
                        if log_file: log_file.flush()
                        if session:
                            session.save(clean_path,file_size,mtime_ns,rec.get("before_avg"),rec.get("before_p5"),speed,"verified_only")
                            if rec.get('jid'):
                                session.db.execute("update journal set closed=1,stage='COMPLETED' where id=? and path=? and stage='PENDING_VERIFY'",(rec['jid'],clean_path))
                                session.db.commit()
                        stats["verify_only"] += 1
                        stats["verify_bytes"] += file_size
                        stats["pending_verify"] -= 1
                        stats["pending_bytes"] -= file_size
                        stats["moved_unverified"] -= 1
                        if key in moved_here:
                            stats["refreshed_files"] += 1
                            stats["moved_files"] += 1
                            stats["verified_moves"] += 1
                            stats["verified_move_bytes"] += rec["moved_bytes"]
                        if retrying:
                            stats["retry_success"] += 1
                            stats["retry_bytes"] += file_size
                        pending.pop(key,None)
                        if use_dry_queue:done_dry_indices.add(item_idx)
                        write_csv_row(alloc_pt_id(),prog_done_bytes/2**30,file_size/2**20,None,None,speed,"verified_only","V2 SHA",clean_path)
                        emit(f"[NTFS SHA OK] {clean_path}\n","ok")
                except (OSError,SourceModifiedError) as err:
                    check_media(err,clean_path)
                    if not defer_locked(err):
                        stats["errors"] += 1
                        emit(f"[NTFS SHA] {clean_path} · {err}\n","warn")
                return True

            def guarded_move(win_p, clean_p, fsize, orig_mtime_ns, *args, **kwargs):
                if cfg.get('queue_volume') and queue_volume(resolve_volume_info(clean_p))!=cfg['queue_volume']:
                    raise MoveSafetyStop('Volume ID')
                st = os.lstat(win_p)
                if (st.st_size,st.st_mtime_ns) != (fsize,orig_mtime_ns):
                    raise SourceModifiedError(_tr(lang,"Změna před Move, zopakuj měření.","Changed before Move, scan again."))
                if cfg.get('data_only4') and not v4_data(clean_p,st.st_nlink):raise SourceModifiedError('V4 Users')
                snap = x_fingerprint(st)
                if identity and identity != snap:
                    raise SourceModifiedError("File ID")
                if st.st_dev != os.stat(target_drive_letter + "\\").st_dev:
                    raise SourceModifiedError("Volume ID")
                with x_locked(win_p,snap) as handle:
                    check_move_handle(handle,snap)
                    return execute_ntfs_move(win_p,clean_p,fsize,orig_mtime_ns,*args,
                                             locked_handle=handle,snapshot=snap,**kwargs)

            def execute_ntfs_move(
                win_p: str,
                clean_p: str,
                fsize: int,
                orig_mtime_ns: int,
                before_avg: Optional[float],
                before_p5: Optional[float],
                pt_id: Optional[int],
                cum_gib: float,
                progress_cb=None, locked_handle=None, snapshot=None,
            ) -> bool:
                nonlocal bytes_since_cooldown, file_csv_written, move_started
                assert vol_ctx is not None

                trig_lbl, trig_short = format_trigger_tag(
                    before_avg, before_p5, trig_thresh, trig_p5_thresh, full_refresh, avg_only
                )
                trig_suffix = f" | {trig_lbl}" if trig_lbl else ""

                def _sub_cb(lo: float, hi: float, label: str):
                    if progress_cb is None:
                        return None
                    def _inner(frac: float, _ph: str) -> None:
                        progress_cb(lo + (hi - lo) * max(0.0, min(1.0, frac)), label)
                    return _inner

                pre_sha: Optional[str] = None
                if verify_move_sha:
                    try:
                        pre_avg, pre_p5, _, pre_bytes, pre_sha = scan_file_blocks(
                            win_p, buf, block_size, self._stop_event, self._pause_event,
                            use_backup_semantics=use_backup_semantics,
                            compute_sha=True,
                            file_size_hint=fsize,
                            progress_cb=_sub_cb(0.0, 0.25, "Pre-SHA"),pre_bins=session.pre_bins if session else None,
                        )
                    except StopRequested:
                        raise
                    except OSError as err:
                        check_media(err,clean_p)
                        raise
                    if not pre_sha or pre_bytes != fsize:
                        raise SourceModifiedError(_tr(lang,"Neúplné čtení před Move.","Incomplete pre-move read."))

                if session and session.strict:
                    if not pre_sha:raise SourceModifiedError(_tr(lang,'Chybí SHA před přesunem','Missing pre-move SHA'))
                    x_guard(win_p,identity)
                    if cfg.get('full4'):
                        if cand.get('metrics',{}).get('analysis_sha')!=pre_sha:
                            raise SourceModifiedError(_tr(lang,'Obsah se od analýzy změnil.','Content changed since analysis.'))
                        before_avg,before_p5=(pre_avg,pre_p5) if cfg.get('measure4') else (None,None)
                    expired_day=cfg.get('retest4')
                    if session.opt['safe'] and dry_meta_in.get('ts'):
                        try:expired_day=v4_age(dry_meta_in,lang)>=86400
                        except ValueError as exc:raise MoveSafetyStop(str(exc)) from exc
                    if expired_day and not cfg.get('full4') and not session.opt['selective'] and not partial.get((os.path.normcase(clean_p),fsize,orig_mtime_ns)):
                        if not (math.isfinite(pre_avg) and pre_avg>0 and pre_p5 is not None and math.isfinite(pre_p5) and pre_p5>=0):
                            raise SourceModifiedError('V4 retest')
                        if pre_avg>=threshold and (avg_only or pre_p5>=threshold*.6):
                            stats['fast4']=stats.get('fast4',0)+1
                            raise V4Fast(_tr(lang,'Při přeměření již rychlý.','Fast on retest.'))
                    if session.opt['selective']:
                        # Every selected block must still be slow just before moving.
                        for start,end in cand['ranges']:
                            for offset in range(start,end,block_size):
                                check_pause_and_stop(self._stop_event,self._pause_event)
                                if confirm_slow_zone(win_p,offset,buf,block_size)>=(threshold if cand['avg']<threshold else threshold*.6):
                                    raise SourceModifiedError(_tr(lang,'Pomalý rozsah se nepotvrdil.','Slow range not confirmed.'))
                    check_thermal_guard(clean_p,force_now=True)
                x_guard(win_p,snapshot)
                check_move_handle(locked_handle,snapshot)
                entry_key=(os.path.normcase(clean_p),fsize,orig_mtime_ns)
                old=partial.get(entry_key)
                previous=[]
                # A freshly measured and explicitly confirmed queue may start from scratch
                # if a prior checkpoint cannot be authenticated.
                superseded = None
                if old and use_dry_queue and ignore_log and int(cand.get("scan_ns",0)) > int(old.get("checkpoint_ns",0)):
                    superseded=old.get("jid")
                    old=None
                if old:
                    if (not pre_sha or old.get("pre_sha")!=pre_sha or old.get("identity")!=snapshot
                            or old.get("cluster_size")!=vol_ctx.cluster_size or old.get("spans")!=move_spans):
                        raise SourceModifiedError(_tr(lang,"Nelze ověřit částečný přesun. Zopakuj Scan.",
                                                      "Cannot verify partial move. Scan again."))
                    previous=[tuple(x) for x in old.get("completed",[])]
                    if not previous:
                        raise SourceModifiedError("Missing VCN checkpoint")
                audit=dict(size=fsize,previous=previous,done=[],verify=cfg.get("verify_clusters",True))
                if session:watch_games12(session,True)
                x_phase('MOVING',sha=pre_sha,spans=move_spans)
                set_status(_tr(lang, "NTFS Move (jádro)", "NTFS Move (kernel)"), clean_p, stats)
                size_mib = fsize / (1024 * 1024)
                moved_acc = [0]
                mv_chunk_acc = [0]
                try:
                    mv_lo = 0.25 if (verify_move_sha and pre_sha is not None) else 0.0
                    mv_hi = 0.75 if (verify_move_sha and pre_sha is not None) else 1.0
                    move_started = True
                    moved_bytes, is_resident = move_file_via_ntfs(
                        win_p, vol_ctx, self._stop_event, self._pause_event, moved_acc,
                        progress_cb=_sub_cb(mv_lo, mv_hi, "NTFS Move"),
                        lang=lang,
                        chunk_cb=make_write_chunk_cb(clean_p, mv_chunk_acc),
                        locked_handle=locked_handle,budget_bytes=max_write_bytes-stats['refreshed_bytes'],audit=audit,
                        **({'spans':move_spans} if move_spans is not None else {}),
                    )
                except BaseException:
                    partial_bytes = moved_acc[0]
                    if partial_bytes > 0:
                        stats["partial_moves"] += 1
                        stats["refreshed_bytes"] += partial_bytes
                        bytes_since_cooldown += max(0, partial_bytes - mv_chunk_acc[0])
                        write_jsonl_record({
                            "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                            "status": "partial_move",
                            "identity":snapshot,"pre_sha":pre_sha,"spans":move_spans,
                            "jid":session.jid if session else None, "checkpoint_ns":time.time_ns(),
                            "cluster_size":vol_ctx.cluster_size,"completed":sorted(previous+audit["done"]),
                            "engine": "ntfs_move",
                            "path": clean_p,
                            "size": fsize,
                            "moved_bytes": partial_bytes,
                            "mtime_ns": orig_mtime_ns,
                            "before_avg": round(before_avg, 1) if before_avg is not None else None,
                            "before_p5": round(before_p5, 1) if before_p5 is not None else None,
                            "after_avg": None,
                            "sha256": "",
                            "sha_verified": False,
                            "sha_status": "partial",
                        })
                        if log_file: log_file.flush()
                        if session:
                            session.phase("PARTIAL_MOVE",completed=sorted(previous+audit["done"]),
                                          identity=snapshot,cluster_size=vol_ctx.cluster_size,
                                          checkpoint_ns=time.time_ns())
                            if previous and old.get("jid"):
                                session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                                   (old["jid"],clean_p))
                                session.db.commit()
                        part_id = pt_id if pt_id is not None else alloc_pt_id()
                        write_csv_row(
                            part_id, cum_gib, size_mib,
                            before_avg, before_p5, None, "partial_move", "NTFS Move", clean_p,
                        )
                        file_csv_written = True
                        emit(
                            _tr(
                                lang,
                                f"[ČÁSTEČNÝ NTFS MOVE] Před přerušením přesunuto "
                                f"{partial_bytes / (1024 * 1024):.1f} / {size_mib:.1f} MiB "
                                f"(započítáno do TBW) | {clean_p}\n",
                                f"[PARTIAL NTFS MOVE] Moved "
                                f"{partial_bytes / (1024 * 1024):.1f} / {size_mib:.1f} MiB "
                                f"before interruption (counted toward TBW) | {clean_p}\n",
                            ),
                            "warn",
                        )
                    raise

                if is_resident:
                    stats["resident_skipped"] += 1
                    res_id = pt_id if pt_id is not None else alloc_pt_id()
                    write_csv_row(
                        res_id, cum_gib, size_mib,
                        before_avg, before_p5, None, "skipped_resident", "NTFS Move", clean_p,
                    )
                    file_csv_written = True
                    return False

                after_avg: Optional[float] = None
                sha_note = ""
                final_sha = ""
                sha_verified = False
                sha_status = "disabled"

                effective_bytes = moved_bytes
                stats["refreshed_bytes"] += effective_bytes
                rem_mv_cd = max(0, effective_bytes - mv_chunk_acc[0])
                bytes_since_cooldown += rem_mv_cd

                if hybrid and not prefer_move:
                    stats["fallback_files"] += 1
                    stats["fallback_bytes"] += effective_bytes
                if audit.get("map_error"):
                    stats["map_errors"]+=1
                    if session:session.phase("MAPPING_ERROR",detail=audit["map_error"])
                    write_jsonl_record(dict(status="mapping_error",path=clean_p,size=fsize,mtime_ns=orig_mtime_ns,
                                            detail=audit["map_error"],moved_bytes=moved_bytes,sha_verified=False))
                    raise MoveSafetyStop(clean_p+" · "+audit["map_error"])
                def pending_record(reason,detail=""):
                    rec=dict(ts=datetime.datetime.now().isoformat(timespec="seconds"),status={"verify_stopped":"moved_verify_stopped","sha_mismatch":"sha_mismatch"}.get(reason,"pending_verify"),
                             engine="ntfs_move",path=clean_p,size=fsize,mtime_ns=orig_mtime_ns,sha_verified=False,
                             identity=snapshot,pre_sha=pre_sha,sha_status=reason,detail=str(detail),
                             before_avg=before_avg,before_p5=before_p5,moved_bytes=effective_bytes)
                    if session:
                        if old and old.get("jid"):
                            session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                               (old["jid"],clean_p))
                        rec["jid"] = session.jid
                        session.capture=False
                        session.phase("PENDING_VERIFY",sha=pre_sha,identity=snapshot,reason=reason,detail=str(detail))
                    moved_here.add((os.path.normcase(clean_p),fsize,orig_mtime_ns))
                    pending_here.add((os.path.normcase(clean_p),fsize,orig_mtime_ns))
                    write_jsonl_record(rec)
                    if log_file: log_file.flush()
                    stats["pending_verify"] += 1
                    stats["pending_bytes"] += fsize
                    stats["moved_unverified"] += 1
                    if use_dry_queue:
                        done_dry_indices.discard(item_idx)
                    write_csv_row(pt_id or alloc_pt_id(),cum_gib,size_mib,before_avg,before_p5,None,reason,"NTFS Move",clean_p)
                    emit(_tr(lang,"[NTFS] Čeká na ověření","[NTFS] Pending verification")+f" · {clean_p} · {detail}\n","warn")
                    pending[(os.path.normcase(clean_p),fsize,orig_mtime_ns)] = rec

                if verify_move_sha and pre_sha is not None:
                    try:
                        if session:session.start_capture()
                        after_avg, _, _, post_bytes, post_sha = scan_file_blocks(
                            win_p, buf, block_size, self._stop_event, self._pause_event,
                            use_backup_semantics=use_backup_semantics,
                            compute_sha=True,
                            file_size_hint=fsize,
                            progress_cb=_sub_cb(0.75, 1.0, "Post-SHA"),
                        )
                        if session:
                            session.capture=False
                            session.after_blocks=session.blocks
                        if x_fingerprint(os.lstat(win_p)) != snapshot or post_bytes != fsize:
                            pending_record("modified_during_move")
                            raise MoveSafetyStop(_tr(lang,"Soubor se změnil, zopakuj Scan.","File changed, scan again.")+" "+clean_p)
                        if post_sha != pre_sha:
                            after_avg,_,_,post_bytes,post_sha = scan_file_blocks(
                                win_p,buf,block_size,self._stop_event,self._pause_event,
                                use_backup_semantics=use_backup_semantics,compute_sha=True,file_size_hint=fsize)
                            if post_sha != pre_sha or post_bytes != fsize or x_fingerprint(os.lstat(win_p)) != snapshot:
                                pending_record("sha_mismatch",f"{pre_sha} / {post_sha}")
                                stats["integrity_errors"] += 1
                                stats["integrity_bytes"] += fsize
                                raise MoveSafetyStop("SHA-256 · "+clean_p)
                        sha_note = "SHA-256 OK"
                        final_sha = post_sha
                        sha_verified = True
                        sha_status = "ok"
                    except StopRequested:
                        pending_record("verify_stopped")
                        raise
                    except OSError as err:
                        pending_record("locked_verify",err)
                        check_media(err,clean_p)
                        if not defer_locked(err):
                            stats["errors"] += 1
                        return False
                else:
                    sha_note = _tr(lang, "bez SHA kontroly", "no SHA check")
                check_move_handle(locked_handle,snapshot)
                x_guard(win_p,snapshot)
                new_mtime=orig_mtime_ns
                if previous:
                    stats["resumed_files"]+=1
                    if session and old.get("jid"):
                        session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                           (old['jid'],clean_p))
                if superseded and session:
                    session.db.execute("update journal set closed=1 where id=? and path=? and stage='PARTIAL_MOVE'",
                                       (superseded,clean_p))
                partial.pop(entry_key,None)
                stats["refreshed_files"] += 1
                stats["moved_files"] += 1
                stats["verified_moves" if sha_verified else "unchecked_moves"] += 1
                stats["verified_move_bytes" if sha_verified else "unchecked_bytes"] += effective_bytes
                if verify_move_sha and not sha_verified:
                    stats["moved_unverified"] += 1

                if cfg.get('full4') and not cfg.get('measure4'):
                    after_avg=None
                    session.after_blocks=[]
                move_rec: Dict[str, Any] = {
                    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                    "status": "refreshed",
                    "engine": "ntfs_move",
                    "path": clean_p,
                    "size": fsize,
                    "mtime_ns": new_mtime,
                    "before_avg": round(before_avg, 1) if before_avg is not None else None,
                    "before_p5": round(before_p5, 1) if before_p5 is not None else None,
                    "after_avg": round(after_avg, 1) if after_avg is not None else None,
                    "sha256": final_sha,
                    "sha_verified": sha_verified,
                    "sha_status": sha_status,
                }
                if trig_short:
                    move_rec["trigger"] = trig_short
                move_rec['moved_bytes']=effective_bytes
                if session:
                    session.measure.pop("allocation",None)
                    session.measure.pop("resumed",None)
                if "matched" in audit:
                    mapping={k:audit[k] for k in ("before","after","matched","checked")}
                    move_rec["allocation"]=mapping
                    stats["verified_clusters"]+=mapping["matched"]
                    stats["fragments_before"]+=mapping["before"]
                    stats["fragments_after"]+=mapping["after"]
                    if mapping["after"]>mapping["before"]:
                        stats["more_fragments"]=stats.get("more_fragments",0)+1
                        emit(_tr(lang,"[NTFS] Více fragmentů","[NTFS] More fragments")+f" · {clean_p}\n","warn")
                    if session:session.measure["allocation"]=mapping
                    emit(f"[NTFS] {mapping['matched']}/{mapping['checked']} · {mapping['before']} → {mapping['after']} · {clean_p}\n","info")
                move_rec['identity']=snapshot
                move_rec['selective']=move_spans is not None
                if session:
                    if previous:session.measure["resumed"]=True
                    session.complete(move_rec)
                write_jsonl_record(move_rec)

                csv_status = "refreshed" if (sha_verified or not verify_move_sha) else f"refreshed_{sha_status}"
                if pt_id is not None:
                    self._patch_graph_point(pt_id, {
                        "after_avg": after_avg,
                        "status": "refreshed",
                        "engine": "NTFS Move",
                    })
                    write_csv_row(
                        pt_id, cum_gib, size_mib,
                        before_avg, before_p5, after_avg, csv_status, "NTFS Move", clean_p,
                    )
                elif after_avg is not None:
                    pid = alloc_pt_id()
                    self._add_graph_point({
                        "id": pid,
                        "path": clean_p,
                        "size_mib": size_mib,
                        "cum_gib": cum_gib,
                        "avg": None,
                        "p5": None,
                        "after_avg": after_avg,
                        "status": "refreshed",
                        "engine": "NTFS Move",
                    })
                    write_csv_row(
                        pid, cum_gib, size_mib,
                        None, None, after_avg, csv_status, "NTFS Move", clean_p,
                    )
                else:
                    pid = alloc_pt_id()
                    write_csv_row(
                        pid, cum_gib, size_mib,
                        None, None, None, csv_status, "NTFS Move", clean_p,
                    )
                file_csv_written = True

                if before_avg is not None and after_avg is not None:
                    speed_txt = f"{before_avg:5.0f} -> {after_avg:5.0f} MB/s"
                elif after_avg is not None:
                    speed_txt = _tr(lang, f"po přesunu {after_avg:5.0f} MB/s", f"after move {after_avg:5.0f} MB/s")
                else:
                    speed_txt = _tr(lang, f"přesunuto {moved_bytes / (1024 * 1024):6.1f} MiB", f"moved {moved_bytes / (1024 * 1024):6.1f} MiB")

                emit(
                    f"[NTFS MOVE{trig_suffix}] {speed_txt} ({sha_note}) | {size_mib:7.1f} MiB | {clean_p}\n",
                    "move",
                )
                return True

            with AlignedBuffer(block_size) as buf:
                try:
                    onedrive_env_roots = get_onedrive_env_paths() if skip_onedrive else set()
                    root_clean = target_path.rstrip("\\")
                    def _target_in_onedrive(path_s: str) -> bool:
                        dr, rs = os.path.splitdrive(path_s.rstrip("\\"))
                        ac = dr
                        for pt in (x for x in rs.split("\\") if x):
                            ac = f"{ac}\\{pt}" if ac else pt
                            if is_onedrive_dir(pt.lower(), ac, onedrive_env_roots):
                                return True
                        return False

                    if skip_onedrive and _target_in_onedrive(root_clean):
                        emit(
                            _tr(
                                lang,
                                f"[ONEDRIVE - PŘESKOČENO] Cílová složka '{target_path}' je OneDrive a máš zapnuté "
                                f"'Přeskočit celé OneDrive'.\n",
                                f"[ONEDRIVE - SKIPPED] Target folder '{target_path}' is inside OneDrive and "
                                f"'Skip entire OneDrive' is enabled.\n",
                            ),
                            "warn",
                        )
                        root_blocked_onedrive = True
                    else:
                        root_blocked_onedrive = False

                    seen_queue_inodes: Set[Tuple[int, int]] = set()
                    queued_cum_bytes = 0
                    scan_completed_ok = False
                    if root_blocked_onedrive:
                        work_items: Any = ()
                    elif session and cfg.get('xmode')=='VERIFY':
                        def progress12(path,n):
                            stats['scanned_files']+=1
                            stats['scanned_bytes']+=n
                            set_status(_tr(lang,'Kontrolní čtení','Verification Scan'),path,stats)
                            update_progress(force_pct=100*stats['scanned_files']/max(1,len(cfg['tasks20'])))
                        session.verified_progress12=progress12
                        session.guard12=check_thermal_guard
                        session.recheck(cfg['tasks20'],buf,block_size)
                        if cfg['tasks20'] and json.loads(cfg['tasks20'][0]['data']).get('manual12'):
                            self._review=dict(mode='CHECK12',id=session.id,origin=json.loads(cfg['tasks20'][0]['data'])['origin'])
                        work_items=()
                    elif use_dry_queue:
                        dry_queue_started = True
                        work_items = zip(dry_run_order, dry_snapshot, strict=True)
                    else:
                        work_items = enumerate(iter_eligible_files(
                            target_path,
                            min_size_bytes,
                            skip_onedrive,
                            include_system,
                            allow_hardlinks,
                            stats,
                            self._stop_event,
                            self._pause_event,
                            unreadable_dirs=unreadable_dirs,
                            **({'selected_roots':session.opt['game_roots']} if session and session.opt.get('game_roots') else {}),
                        ))

                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

                    for q_pos, (item_idx, item) in enumerate(second_pass(work_items), 1):
                        if session and getattr(session,'pause_requested12',False):
                            session.pause_requested12=False
                            if not self._pause_event.is_set() and not self._stop_event.is_set():
                                self.toggle_pause()
                                set_status(_tr(lang,'Pauza · nízký přínos. Pokračovat nebo Stop.','Paused · low gain. Resume or Stop.'),'',stats)
                        check_pause_and_stop(self._stop_event, self._pause_event)

                        if session and session.opt.get('game_root') and apply_mode:
                            watch_games12(session)
                            if x_excluded(display_path(item['win_path']),session.opt):
                                raise MoveSafetyStop(GAME_VETO)
                        move_spans=None
                        if move_mode and pending:
                            if use_dry_queue:
                                win_path, file_size, mtime_ns = str(item["win_path"]),int(item["size"]),int(item["mtime_ns"])
                            else:
                                win_path, file_size, mtime_ns = item[:3]
                            clean_path = display_path(win_path)
                            if strict_move and (os.path.normcase(clean_path),file_size,mtime_ns) in pending:
                                if (x_excluded(clean_path,session.opt) or is_path_under_onedrive(clean_path,root_clean,onedrive_env_roots) or
                                    (cfg.get('data_only4') and not v4_data(clean_path,1)) or
                                    (use_dry_queue and item.get("identity")!=pending[(os.path.normcase(clean_path),file_size,mtime_ns)].get("identity")) or
                                    os.path.normcase(os.path.commonpath([target_path,clean_path]))!=os.path.normcase(os.path.normpath(target_path)) or
                                    x_disk_id(resolve_volume_info(clean_path))!=session.disk):
                                    stats["modified_skipped"]+=1
                                    continue
                            if verify_pending():
                                if not retrying:
                                    prog_files_done += 1
                                    prog_done_bytes += file_size
                                continue
                        confirmed=[]
                        identity=[]
                        if session:
                            threshold=cfg['threshold']
                            p5_threshold=threshold*.6
                        if use_dry_queue:
                            cand = item
                            win_path = str(cand["win_path"])
                            clean_path = str(cand.get("path") or display_path(win_path))
                            expected_size = int(cand["size"])
                            expected_mtime_ns = int(cand["mtime_ns"])
                            avg_mb = cand.get("avg")
                            p5_mb = cand.get("p5")
                            cur_pt_id = None
                            file_csv_written = False
                            size_mib = expected_size / (1024 * 1024)

                            def _finish_queue_item(expected_size=expected_size) -> None:
                                nonlocal prog_done_bytes, prog_files_done
                                if not retrying:
                                    prog_done_bytes += expected_size
                                    prog_files_done += 1
                                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

                            if cfg.get('queue_volume'):
                                if (os.path.normcase(display_path(win_path))!=os.path.normcase(clean_path) or
                                        queue_volume(resolve_volume_info(clean_path))!=cfg['queue_volume']):
                                    raise MoveSafetyStop(_tr(lang,'Změna cílového svazku. Zopakuj Scan.','Target volume changed. Repeat Scan.'))
                                try:
                                    if os.path.normcase(os.path.commonpath([target_path,clean_path]))!=os.path.normcase(os.path.normpath(target_path)):
                                        raise ValueError()
                                except ValueError:
                                    raise MoveSafetyStop('Queue target changed') from None
                            if session:
                                if not session.before_file(clean_path,expected_size) or session.skip_low(clean_path,expected_size,expected_mtime_ns):
                                    _finish_queue_item()
                                    continue
                                session.measure=dict(cand.get('metrics',{}))
                                threshold=session.measure.get('threshold',log_thresh)
                                log_thresh=trig_thresh=threshold
                                trig_p5_thresh=p5_threshold=threshold*.6
                                identity=cand.get('identity',[])
                                if session.strict:
                                    try:
                                        if os.path.normcase(display_path(win_path))!=os.path.normcase(clean_path):raise ValueError()
                                        if os.path.normcase(os.path.commonpath([target_path,clean_path]))!=os.path.normcase(os.path.normpath(target_path)):raise ValueError()
                                        if x_disk_id(resolve_volume_info(clean_path))!=session.disk:raise ValueError()
                                        x_guard(win_path,identity)
                                        if session.opt['selective']:
                                            move_spans=x_clusters(cand.get('ranges'),expected_size,vol_ctx.cluster_size)
                                    except (ValueError,TypeError,OSError,SourceModifiedError) as err:
                                        check_media(err,clean_path)
                                        if getattr(err,'winerror',None) in (5,32,33):
                                            defer_locked(err)
                                            _finish_queue_item()
                                            continue
                                        stats['modified_skipped']+=1
                                        _finish_queue_item()
                                        continue
                            if avg_only and avg_mb is not None and avg_mb >= log_thresh:
                                stats["skipped_avg_only"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_avg_only", "", clean_path,
                                )
                                p5_note = (_tr(lang, f", P5 {p5_mb:.0f} ignorováno", f", P5 {p5_mb:.0f} ignored")) if p5_mb is not None else ""
                                emit(
                                    _tr(
                                        lang,
                                        f"[AVG-ONLY - PŘESKOČENO] avg {avg_mb:.0f} >= {log_thresh:.0f} MB/s"
                                        f"{p5_note} (ponecháno ve frontě) | {clean_path}\n",
                                        f"[AVG-ONLY - SKIPPED] avg {avg_mb:.0f} >= {log_thresh:.0f} MB/s"
                                        f"{p5_note} (kept in queue) | {clean_path}\n",
                                    ),
                                    "info",
                                )
                                _finish_queue_item()
                                continue

                            if skip_onedrive and is_path_under_onedrive(clean_path, root_clean, onedrive_env_roots):
                                emit(_tr(lang, f"[ONEDRIVE - PŘESKOČENO] {clean_path}\n", f"[ONEDRIVE - SKIPPED] {clean_path}\n"), "warn")
                                _finish_queue_item()
                                continue

                            name_lower = os.path.basename(clean_path).lower()
                            if (name_lower in SKIP_FILE_NAMES or name_lower.endswith(".ssdrefresh.tmp")
                                    or _inside_refresh_backup(win_path) or _inside_refresh_backup(clean_path)):
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            try:
                                st = os.lstat(win_path)
                            except FileNotFoundError:
                                stats["skipped_missing"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_missing", "", clean_path,
                                )
                                emit(_tr(lang, f"[CHYBÍ - PŘESKOČENO] Soubor už neexistuje: {clean_path}\n", f"[MISSING - SKIPPED] File no longer exists: {clean_path}\n"), "warn")
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue
                            except OSError as e:
                                check_media(e,clean_path)
                                winerr = getattr(e, "winerror", None)
                                if winerr in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
                                    if not defer_locked(e,reading=True):stats["locked_read_skipped"] += 1
                                    emit(_tr(lang, f"[ZAMČENO - PONECHÁNO VE FRONTĚ] {clean_path} ({e})\n", f"[LOCKED - KEPT IN QUEUE] {clean_path} ({e})\n"), "warn")
                                else:
                                    stats["errors"] += 1
                                    emit(_tr(lang, f"[CHYBA STAT] {clean_path} ({e})\n", f"[STAT ERROR] {clean_path} ({e})\n"), "err")
                                _finish_queue_item()
                                continue

                            file_size = st.st_size
                            mtime_ns = st.st_mtime_ns
                            attrs = getattr(st, "st_file_attributes", 0)
                            reparse_tag = getattr(st, "st_reparse_tag", 0)
                            nlink = st.st_nlink
                            if use_dry_queue:
                                identity=cand.get("identity")
                                if not identity or identity!=x_fingerprint(st):
                                    stats["modified_skipped"] += 1
                                    emit(_tr(lang,"Změna identity nebo stará fronta. Zopakuj Scan. ","Identity changed or old queue. Scan again. ")+clean_path+"\n","warn")
                                    _finish_queue_item()
                                    continue
                            size_mib = file_size / (1024 * 1024)

                            if file_size != expected_size or mtime_ns != expected_mtime_ns:
                                stats["modified_skipped"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_modified", "", clean_path,
                                )
                                emit(
                                    _tr(
                                        lang,
                                        f"[ZMĚNĚNO OD DRY-RUN - PŘESKOČENO] {clean_path} "
                                        f"(jiná velikost nebo mtime)\n",
                                        f"[MODIFIED SINCE DRY-RUN - SKIPPED] {clean_path} "
                                        f"(size or mtime changed)\n",
                                    ),
                                    "warn",
                                )
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            if is_cloud_entry(attrs, reparse_tag):
                                stats["cloud_apply_skipped"] += 1
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_cloud", "", clean_path,
                                )
                                emit(_tr(lang, f"[CLOUD-SYNC - PŘESKOČENO] {clean_path}\n", f"[CLOUD-SYNC - SKIPPED] {clean_path}\n"), "warn")
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            if file_size == 0 or (attrs & UNSUPPORTED_ATTR_MASK) or (attrs & FILE_ATTRIBUTE_REPARSE_POINT):
                                row_id = alloc_pt_id()
                                write_csv_row(
                                    row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                    avg_mb, p5_mb, None, "skipped_unsupported", "", clean_path,
                                )
                                emit(_tr(lang, f"[NEPODPOROVÁNO - PŘESKOČENO] {clean_path}\n", f"[UNSUPPORTED - SKIPPED] {clean_path}\n"), "warn")
                                done_dry_indices.add(item_idx)
                                _finish_queue_item()
                                continue

                            if nlink > 1:
                                if not allow_hardlinks:
                                    row_id = alloc_pt_id()
                                    write_csv_row(
                                        row_id, queued_cum_bytes / (1024 ** 3), size_mib,
                                        avg_mb, p5_mb, None, "skipped_hardlink", "", clean_path,
                                    )
                                    emit(_tr(lang, f"[HARDLINK - PŘESKOČENO V1] {clean_path} (ponecháno pro hybrid/move)\n", f"[HARDLINK - SKIPPED V1] {clean_path} (kept for hybrid/move)\n"), "warn")
                                    _finish_queue_item()
                                    continue
                                if st.st_ino:
                                    ino_key = (st.st_dev, st.st_ino)
                                    if not retrying and ino_key in seen_queue_inodes:
                                        stats["hardlink_dedup"] += 1
                                        done_dry_indices.add(item_idx)
                                        _finish_queue_item()
                                        continue
                                    seen_queue_inodes.add(ino_key)

                            if not ignore_log:
                                key = (os.path.normcase(clean_path), file_size, mtime_ns)
                                if key in done_set:
                                    stats["log_skipped"] += 1
                                    done_dry_indices.add(item_idx)
                                    _finish_queue_item()
                                    continue

                            queued_cum_bytes += file_size
                            cum_gib = queued_cum_bytes / (1024 ** 3)
                            prefer_move = route_move12(method,nlink,clean_path)
                            now = time.perf_counter()
                            if now - last_ui_push >= 0.12:
                                set_status(
                                    _tr(lang, f"Obnovuji z fronty DRY-RUN ({q_pos}/{len(dry_snapshot)})...", f"Refreshing from DRY-RUN queue ({q_pos}/{len(dry_snapshot)})..."),
                                    clean_path,
                                    stats,
                                )
                                last_ui_push = now

                            stats["cold_files"] += 1
                            stats["cold_bytes"] += file_size
                            cur_pt_id = alloc_pt_id()
                            self._add_graph_point({
                                "id": cur_pt_id,
                                "path": clean_path,
                                "size_mib": size_mib,
                                "cum_gib": cum_gib,
                                "avg": avg_mb,
                                "p5": p5_mb,
                                "after_avg": None,
                                "status": "cold",
                                "engine": "",
                            })
                        else:
                            win_path, file_size, mtime_ns, attrs, reparse_tag, nlink = item
                            clean_path = display_path(win_path)

                            if route_move12(method,nlink,clean_path):
                                try:
                                    live = os.lstat(win_path)
                                    identity=x_fingerprint(live)
                                    if (live.st_size,live.st_mtime_ns) != (file_size,mtime_ns) and not full_refresh:
                                        x_guard(win_path,identity)
                                        if live.st_size < min_size_bytes or not live.st_size:
                                            continue
                                        file_size,mtime_ns = live.st_size,live.st_mtime_ns
                                        nlink = live.st_nlink
                                        attrs = live.st_file_attributes
                                        emit(_tr(lang,"[NTFS] Nové měření","[NTFS] Remeasuring")+f" · {clean_path}\n","info")
                                except SourceModifiedError:
                                    stats["modified_skipped"] += 1
                                    continue
                                except OSError as err:
                                    check_media(err,clean_path)
                                    if not defer_locked(err):
                                        stats["errors"] += 1
                                        emit(f"[NTFS] {clean_path} · {err}\n","warn")
                                    continue
                            if session:
                                if (not age_allowed(session.start,mtime_ns,session.opt.get('min_age',0)) or not session.before_file(clean_path,file_size) or session.skip_low(clean_path,file_size,mtime_ns)):
                                    scan_skip(stats,'filter',file_size)
                                    prog_files_done+=1
                                    prog_done_bytes+=file_size
                                    continue
                                threshold=trig_thresh=session.limit(file_size)
                                trig_p5_thresh=p5_threshold=threshold*.6
                                if session.strict:
                                    try:identity=x_fingerprint(os.lstat(win_path))
                                    except OSError:continue
                            if apply_mode and not ignore_log:
                                key = (os.path.normcase(clean_path), file_size, mtime_ns)
                                if key in done_set:
                                    stats["log_skipped"] += 1
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                            now = time.perf_counter()
                            if now - last_ui_push >= 0.12:
                                set_status(_tr(lang, "Skenuji a měřím..." if not full_refresh else "Zpracovávám soubory...", "Scanning & measuring..." if not full_refresh else "Processing files..."), clean_path, stats)
                                last_ui_push = now

                            prefer_move = route_move12(method,nlink,clean_path)
                            avg_mb = None
                            p5_mb = None
                            cur_pt_id = None
                            file_csv_written = False
                            size_mib = file_size / (1024 * 1024)

                            if full_refresh:
                                stats["scanned_files"] += 1
                                stats["scanned_bytes"] += file_size
                                stats["cold_files"] += 1
                                stats["cold_bytes"] += file_size
                                cum_gib = stats["scanned_bytes"] / (1024 ** 3)
                                if not apply_mode:
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue
                            else:
                                try:
                                    if not apply_mode:
                                        check_thermal_guard(clean_path)
                                    if not apply_mode and not identity:
                                        identity=x_fingerprint(os.lstat(win_path))
                                    if session:
                                        session.start_capture()
                                        session.scan_id=identity
                                    avg_mb, p5_mb, slowest_off, read_bytes, analysis_sha = scan_file_blocks(
                                        win_path, buf, block_size, self._stop_event, self._pause_event,
                                        use_backup_semantics=use_backup_semantics,
                                        compute_sha=bool(cfg.get("full4")),
                                        file_size_hint=file_size,
                                        progress_cb=make_file_cb(file_size,clean_path),
                                        lang=lang,scan_identity=identity if not apply_mode else None,
                                    )
                                    if not apply_mode:x_guard(win_path,identity)
                                except SourceModifiedError:
                                    stats["modified_skipped"]+=1
                                    prog_done_bytes+=file_size
                                    prog_files_done+=1
                                    continue
                                except StopRequested:
                                    raise
                                except OSError as e:
                                    scan_skip(stats,'locked',file_size)
                                    check_media(e,clean_path)
                                    winerr = getattr(e, "winerror", None)
                                    if winerr in (ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION):
                                        deferred=defer_locked(e,reading=True)
                                        if not deferred:stats["locked_read_skipped"] += 1
                                    else:
                                        stats["errors"] += 1
                                        emit(_tr(lang, f"[CHYBA ČTENÍ] {clean_path} ({e})\n", f"[READ ERROR] {clean_path} ({e})\n"), "err")
                                        if session and session.ext:
                                            offset=sum(n for _,n,_ in session.blocks)
                                            failure=[(offset,min(block_size,file_size-offset),0)]
                                            session.measure={'regions':region_details(failure,session.ext,session.cs,session.capacity,threshold)}
                                            session.save(clean_path,file_size,mtime_ns,None,None,None,'read_error')
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                                if strict_move and read_bytes != file_size:
                                    raise MoveSafetyStop(_tr(lang,"Neúplné čtení. Zopakuj Scan. ","Incomplete read. Scan again. ")+clean_path)
                                if read_bytes == 0:
                                    prog_done_bytes += file_size
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                                if session:
                                    session.capture=False
                                    limit=threshold if avg_mb<threshold else p5_threshold
                                    if session.opt['selective'] and (avg_mb<threshold or (not avg_only and p5_mb<p5_threshold)):
                                        try:confirmed=x_verified_ranges(session,win_path,buf,block_size,limit)
                                        except (OSError,SourceModifiedError) as err:
                                            check_media(err,clean_path)
                                            confirmed=[]
                                    if not cfg.get('full4') or cfg.get('measure4'):
                                        session.result(clean_path,file_size,mtime_ns,avg_mb,p5_mb,threshold,bool(confirmed),confirmed)
                                    if session.opt['selective'] and not confirmed:
                                        if avg_mb<threshold or (not avg_only and p5_mb<p5_threshold):
                                            stats['jitter_files']+=1
                                            prog_done_bytes+=read_bytes
                                            prog_files_done+=1
                                            continue
                                stats["scanned_files"] += 1
                                stats["scanned_bytes"] += read_bytes
                                cum_gib = stats["scanned_bytes"] / (1024 ** 3)
                                size_mib = read_bytes / (1024 * 1024)
                                if cfg.get('full4'):
                                    if apply_mode or not session or not session.opt['safe'] or not analysis_sha or read_bytes!=file_size:
                                        raise MoveSafetyStop('V4 Full / SHA-256')
                                    pid=alloc_pt_id()
                                    if cfg.get('measure4'):
                                        self._add_graph_point(dict(id=pid,path=clean_path,size_mib=size_mib,cum_gib=cum_gib,
                                                                   avg=avg_mb,p5=p5_mb,after_avg=None,status='ok',engine='V4 Full'))
                                    else:avg_mb=p5_mb=None
                                    dry_candidates.append(dict(identity=identity,scan_ns=time.time_ns(),ranges=[],
                                        metrics=dict(analysis_sha=analysis_sha,threshold=threshold),path=clean_path,
                                        win_path=win_path,size=file_size,mtime_ns=mtime_ns,avg=avg_mb,p5=p5_mb,trigger='V4 Full',enabled=True))
                                    write_csv_row(pid,cum_gib,size_mib,avg_mb,p5_mb,None,'eligible','V4 Full',clean_path)
                                    prog_done_bytes+=read_bytes
                                    prog_files_done+=1
                                    update_progress()
                                    continue
                                is_slow_avg = avg_mb < threshold
                                is_slow_p5 = (not avg_only) and (p5_mb < p5_threshold)

                                cur_pt_id = alloc_pt_id()

                                if not (is_slow_avg or is_slow_p5):
                                    record_slowest({
                                        "path": clean_path, "p5": p5_mb, "avg": avg_mb, "size_mib": size_mib
                                    })
                                    self._add_graph_point({
                                        "id": cur_pt_id,
                                        "path": clean_path,
                                        "size_mib": size_mib,
                                        "cum_gib": cum_gib,
                                        "avg": avg_mb,
                                        "p5": p5_mb,
                                        "after_avg": None,
                                        "status": "ok",
                                        "engine": "",
                                    })
                                    write_csv_row(
                                        cur_pt_id, cum_gib, size_mib,
                                        avg_mb, p5_mb, None, "ok", "", clean_path,
                                    )
                                    prog_done_bytes += read_bytes
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                                if no_jitter:
                                    confirm_tag = "bez jitter filtru"
                                elif is_slow_avg:
                                    try:
                                        retest_mb = confirm_slow_zone(
                                            win_path, slowest_off, buf, block_size,
                                            use_backup_semantics=use_backup_semantics,
                                        )
                                    except OSError as e:
                                        check_media(e,clean_path)
                                        stats["errors"] += 1
                                        emit(_tr(lang, f"[CHYBA RETEST] {clean_path} ({e})\n", f"[RETEST ERROR] {clean_path} ({e})\n"), "err")
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue

                                    is_jitter_hit = False
                                    if retest_mb >= threshold:
                                        full_retest_limit = max(64 * 1024 * 1024, block_size * 2)
                                        if read_bytes <= full_retest_limit:
                                            try:
                                                avg2, p5_2, _, _, _ = scan_file_blocks(
                                                    win_path, buf, block_size, self._stop_event, self._pause_event,
                                                    use_backup_semantics=use_backup_semantics,
                                                    compute_sha=False,file_size_hint=file_size,
                                                    progress_cb=make_file_cb(file_size,clean_path),
                                                )
                                                if avg2 >= threshold and (avg_only or p5_2 >= p5_threshold):
                                                    is_jitter_hit = True
                                                    retest_mb = avg2
                                                else:
                                                    avg_mb, p5_mb = avg2, p5_2
                                            except StopRequested:
                                                raise
                                            except OSError as err:
                                                check_media(err,clean_path)
                                                if session and session.strict:is_jitter_hit=True
                                                pass
                                        else:
                                            max_aligned_off = ((max(0, read_bytes - block_size)) // block_size) * block_size
                                            cand_offsets = []
                                            for frac in (0.25, 0.75, 0.50, 0.0, 1.0):
                                                off_c = int((read_bytes * frac) // block_size) * block_size
                                                off_c = min(off_c, max_aligned_off)
                                                if off_c != slowest_off and off_c not in cand_offsets:
                                                    cand_offsets.append(off_c)
                                                if len(cand_offsets) >= 2:
                                                    break
                                            probe_speeds = [retest_mb]
                                            all_fast = bool(cand_offsets)
                                            for p_off in cand_offsets:
                                                check_pause_and_stop(self._stop_event, self._pause_event)
                                                try:
                                                    sp = confirm_slow_zone(
                                                        win_path, p_off, buf, block_size,
                                                        use_backup_semantics=use_backup_semantics,
                                                    )
                                                    probe_speeds.append(sp)
                                                    if sp < threshold:
                                                        all_fast = False
                                                        break
                                                except OSError as err:
                                                    check_media(err,clean_path)
                                                    if session and session.strict:is_jitter_hit=True
                                                    all_fast = False
                                                    break
                                            if all_fast:
                                                is_jitter_hit = True
                                                retest_mb = min(probe_speeds)

                                    if is_jitter_hit:
                                        stats["jitter_files"] += 1
                                        stats["jitter_bytes"] += read_bytes
                                        self._add_graph_point({
                                            "id": cur_pt_id,
                                            "path": clean_path,
                                            "size_mib": size_mib,
                                            "cum_gib": cum_gib,
                                            "avg": avg_mb,
                                            "p5": p5_mb,
                                            "after_avg": None,
                                            "status": "jitter",
                                            "engine": "",
                                        })
                                        write_csv_row(
                                            cur_pt_id, cum_gib, size_mib,
                                            avg_mb, p5_mb, None, "jitter", "", clean_path,
                                        )
                                        emit(
                                            _tr(
                                                lang,
                                                f"[JITTER - PŘESKOČENO] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                                f"[JITTER - SKIPPED] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                            ),
                                            "jitter",
                                        )
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue
                                    confirm_tag = _tr(lang, f"avg pod prahem, retest {retest_mb:.0f} MB/s", f"avg below threshold, retest {retest_mb:.0f} MB/s")
                                else:
                                    try:
                                        retest_mb = confirm_slow_zone(
                                            win_path, slowest_off, buf, block_size,
                                            use_backup_semantics=use_backup_semantics,
                                        )
                                    except OSError as e:
                                        check_media(e,clean_path)
                                        stats["errors"] += 1
                                        emit(_tr(lang, f"[CHYBA RETEST] {clean_path} ({e})\n", f"[RETEST ERROR] {clean_path} ({e})\n"), "err")
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue

                                    if retest_mb >= p5_threshold:
                                        stats["jitter_files"] += 1
                                        stats["jitter_bytes"] += read_bytes
                                        self._add_graph_point({
                                            "id": cur_pt_id,
                                            "path": clean_path,
                                            "size_mib": size_mib,
                                            "cum_gib": cum_gib,
                                            "avg": avg_mb,
                                            "p5": p5_mb,
                                            "after_avg": None,
                                            "status": "jitter",
                                            "engine": "",
                                        })
                                        write_csv_row(
                                            cur_pt_id, cum_gib, size_mib,
                                            avg_mb, p5_mb, None, "jitter", "", clean_path,
                                        )
                                        emit(
                                            _tr(
                                                lang,
                                                f"[JITTER - PŘESKOČENO] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                                f"[JITTER - SKIPPED] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                                f"-> retest {retest_mb:5.0f} MB/s | {size_mib:7.1f} MiB | {clean_path}\n",
                                            ),
                                            "jitter",
                                        )
                                        prog_done_bytes += read_bytes
                                        prog_files_done += 1
                                        update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                        continue
                                    confirm_tag = f"retest {retest_mb:.0f} MB/s"

                                if session and not no_jitter and not session.measure.get('repeat'):
                                    session.data['repeat12']=session.data.get('repeat12',0)+1
                                    session.measure['repeat']=True
                                    session.measure['score']=min(100,session.measure['score']+10)
                                    session.db.execute('update files set score=?,extra=? where id=last_insert_rowid() and run=?',(session.measure['score'],x_json(session.measure),session.id))
                                record_slowest({
                                    "path": clean_path, "p5": p5_mb, "avg": avg_mb, "size_mib": size_mib
                                })
                                stats["cold_files"] += 1
                                stats["cold_bytes"] += read_bytes
                                self._add_graph_point({
                                    "id": cur_pt_id,
                                    "path": clean_path,
                                    "size_mib": size_mib,
                                    "cum_gib": cum_gib,
                                    "avg": avg_mb,
                                    "p5": p5_mb,
                                    "after_avg": None,
                                    "status": "cold",
                                    "engine": "",
                                })

                                if not apply_mode:
                                    dry_trig_lbl, dry_trig_short = format_trigger_tag(
                                        avg_mb, p5_mb, threshold, p5_threshold, False, avg_only
                                    )
                                    dry_candidates.append({
                                         "identity":identity,"scan_ns":time.time_ns(),"ranges":confirmed,"metrics":{k:v for k,v in session.measure.items() if k!="detail12"} if session else {},
                                        "path": clean_path,
                                        "win_path": win_path,
                                        "size": file_size,
                                        "mtime_ns": mtime_ns,
                                        "avg": avg_mb,
                                        "p5": p5_mb,
                                        "trigger": dry_trig_short,
                                        "enabled": True,
                                    })
                                    write_csv_row(
                                        cur_pt_id, cum_gib, size_mib,
                                        avg_mb, p5_mb, None, "cold", "", clean_path,
                                    )
                                    preset = 'V4' if cfg.get('x20',{}).get('safe') else {'replace':'V1','hybrid':'V2','move':'V3'}.get(method,'')
                                    eng_hint = preset + (' NTFS Move' if prefer_move else ' Replace')
                                    trig_part = f" | {dry_trig_lbl}" if dry_trig_lbl else ""
                                    emit(
                                        _tr(
                                            lang,
                                            f"[STUDENÝ | {eng_hint}{trig_part}] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                            f"({confirm_tag}) | {size_mib:7.1f} MiB | {clean_path}\n",
                                            f"[COLD | {eng_hint}{trig_part}] P5 {p5_mb:5.0f} | avg {avg_mb:5.0f} "
                                            f"({confirm_tag}) | {size_mib:7.1f} MiB | {clean_path}\n",
                                        ),
                                        "cold",
                                    )
                                    set_status(_tr(lang, "Nalezen studený soubor", "Cold file found"), clean_path, stats)
                                    prog_done_bytes += read_bytes
                                    prog_files_done += 1
                                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                    continue

                        if cfg.get('data_only4') and not v4_data(clean_path,nlink):
                            stats['deferred4']=stats.get('deferred4',0)+1
                            prog_done_bytes+=file_size
                            prog_files_done+=1
                            continue
                        # --- APPLY větev ---
                        if hybrid and prefer_move and vol_ctx is None:
                            stats["waiting_move"] += 1
                            stats["waiting_bytes"] += file_size
                            write_csv_row(cur_pt_id or alloc_pt_id(),cum_gib,size_mib,avg_mb,p5_mb,None,"waiting_move","V2",clean_path)
                            emit(f"[V2 / Move] {clean_path} · "+_tr(lang,"čeká na Move","waiting for Move")+"\n","warn")
                            prog_done_bytes += file_size
                            prog_files_done += 1
                            continue
                        check_thermal_guard(clean_path)
                        apply_file_cb = make_file_cb(file_size)
                        trig_lbl, trig_short = format_trigger_tag(
                            avg_mb, p5_mb, trig_thresh, trig_p5_thresh, full_refresh, avg_only
                        )
                        trig_suffix = f" | {trig_lbl}" if trig_lbl else ""

                        if is_cloud_entry(attrs, reparse_tag):
                            stats["cloud_apply_skipped"] += 1
                            row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                            write_csv_row(
                                row_id, cum_gib, size_mib,
                                avg_mb, p5_mb, None, "skipped_cloud", "", clean_path,
                            )
                            emit(_tr(lang, f"[CLOUD-SYNC - PŘESKOČENO] {clean_path}\n", f"[CLOUD-SYNC - SKIPPED] {clean_path}\n"), "warn")
                            if use_dry_queue:
                                done_dry_indices.add(item_idx)
                            prog_done_bytes += file_size
                            prog_files_done += 1
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                            continue

                        if not prefer_move and nlink > 1:
                            row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                            write_csv_row(
                                row_id, cum_gib, size_mib,
                                avg_mb, p5_mb, None, "skipped_hardlink", "", clean_path,
                            )
                            emit(_tr(lang, f"[HARDLINK - PŘESKOČENO V1] {clean_path}\n", f"[HARDLINK - SKIPPED V1] {clean_path}\n"), "warn")
                            prog_done_bytes += file_size
                            prog_files_done += 1
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                            continue

                        remaining_tbw = max_write_bytes - stats["refreshed_bytes"]
                        if prefer_move and vol_ctx is not None:
                            _cl_sz = max(1, int(getattr(vol_ctx, "cluster_size", 4096) or 4096))
                            need_tbw_bytes = ((file_size + _cl_sz - 1) // _cl_sz) * _cl_sz
                        else:
                            need_tbw_bytes = file_size
                        if move_spans is not None:
                            need_tbw_bytes=sum(b-a for a,b in move_spans)*vol_ctx.cluster_size
                        resume=partial.get((os.path.normcase(clean_path),file_size,mtime_ns))
                        if resume and prefer_move and vol_ctx is not None:
                            # Exact budget is enforced against fresh extents under the lock.
                            need_tbw_bytes=0
                        if need_tbw_bytes > remaining_tbw:
                            if need_tbw_bytes > max_write_bytes:
                                stats["tbw_oversized_skipped"] += 1
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "skipped_tbw_oversized", "", clean_path,
                                )
                                emit(
                                    _tr(
                                        lang,
                                        f"[TBW LIMIT - MOC VELKÝ] {file_size / (1024**3):.2f} GiB > "
                                        f"limit {cfg['max_write_gb']:.1f} GiB (přeskakuji) | {clean_path}\n",
                                        f"[TBW LIMIT - TOO LARGE] {file_size / (1024**3):.2f} GiB > "
                                        f"limit {cfg['max_write_gb']:.1f} GiB (skipping) | {clean_path}\n",
                                    ),
                                    "warn",
                                )
                                prog_done_bytes += file_size
                                prog_files_done += 1
                                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                continue

                            tbw_limit_reached = True
                            stats["tbw_skipped"] += 1
                            row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                            write_csv_row(
                                row_id, cum_gib, size_mib,
                                avg_mb, p5_mb, None, "skipped_tbw", "", clean_path,
                            )
                            min_useful_rem = max(min_size_bytes, 16 * 1024 * 1024)
                            if remaining_tbw < min_useful_rem:
                                emit(
                                    _tr(
                                        lang,
                                        f"\n[TBW LIMIT] Dosažen limit {cfg['max_write_gb']:.1f} GiB "
                                        f"(zbývá {remaining_tbw / (1024**2):.0f} MiB). Přerušuji další zápisy.\n",
                                        f"\n[TBW LIMIT] Reached limit {cfg['max_write_gb']:.1f} GiB "
                                        f"({remaining_tbw / (1024**2):.0f} MiB left). Stopping further writes.\n",
                                    ),
                                    "warn",
                                )
                                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                                break
                            emit(
                                _tr(
                                    lang,
                                    f"[TBW LIMIT - PŘESKOČENO] {file_size / (1024**3):.2f} GiB se nevejde "
                                    f"do zbývajících {remaining_tbw / (1024**3):.2f} GiB | {clean_path}\n",
                                    f"[TBW LIMIT - SKIPPED] {file_size / (1024**3):.2f} GiB does not fit "
                                    f"in remaining {remaining_tbw / (1024**3):.2f} GiB | {clean_path}\n",
                                ),
                                "warn",
                            )
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")
                            continue

                        item_accounted = False
                        try:
                            did_write = False
                            move_started = False
                            errors_before_apply = stats["errors"]
                            if session:watch_games12(session)
                            if session:session.begin(clean_path,'move' if prefer_move else 'replace',file_size,mtime_ns)
                            if prefer_move:
                                did_write = guarded_move(
                                    win_path, clean_path, file_size, mtime_ns, avg_mb, p5_mb, cur_pt_id, cum_gib,
                                    progress_cb=apply_file_cb,
                                )
                                if use_dry_queue and stats["errors"] == errors_before_apply and did_write:
                                    done_dry_indices.add(item_idx)
                            else:
                                set_status(_tr(lang, "Přepisuji + SHA-256 (V1)", "Rewriting + SHA-256 (V1)"), clean_path, stats)
                                written_acc = [0]
                                rep_chunk_acc = [0]
                                replace_succeeded = False
                                after_mb = 0.0
                                sha_hex = ""
                                rec_warn = None
                                try:
                                    # Account copied bytes in ONE finally block covering every exit path
                                    # (success, ReplaceConflictError, SourceModifiedError, OSError, RuntimeError, StopRequested).
                                    try:
                                        if cfg.get('queue_volume') and queue_volume(resolve_volume_info(clean_path))!=cfg['queue_volume']:
                                            raise MoveSafetyStop('Volume ID')
                                        after_mb, sha_hex, rec_warn = refresh_single_file_replace(
                                            win_path,
                                            file_size,
                                            attrs,
                                            buf,
                                            block_size,
                                            self._stop_event,
                                            self._pause_event,
                                            use_backup_semantics=use_backup_semantics,
                                            progress_cb=apply_file_cb,
                                            lang=lang,
                                            fs_type=cfg.get("fs_type", "NTFS"),
                                            expected_mtime_ns=mtime_ns,
                                            expected_identity=identity if use_dry_queue else None,
                                            written_out=written_acc,
                                            chunk_cb=make_write_chunk_cb(clean_path, rep_chunk_acc),
                                        )
                                        replace_succeeded = True
                                    finally:
                                        acct_b = file_size if replace_succeeded else written_acc[0]
                                        if acct_b > 0:
                                            stats["refreshed_bytes"] += acct_b
                                            bytes_since_cooldown += max(0, acct_b - rep_chunk_acc[0])
                                except (OSError, RuntimeError, StopRequested) as e:
                                    if isinstance(e, StopRequested):
                                        raise
                                    can_fallback = (
                                        method == "hybrid"
                                        and cfg.get("hybrid_fallback",True)
                                        and vol_ctx is not None
                                        and (
                                            getattr(e, "winerror", None)
                                            in (
                                                ERROR_ACCESS_DENIED,
                                                ERROR_SHARING_VIOLATION,
                                                ERROR_LOCK_VIOLATION,
                                                ERROR_INVALID_NAME,
                                                ERROR_FILENAME_EXCED_RANGE,
                                            )
                                            or isinstance(e, InsufficientSpaceError)
                                            or "Nedostatek volného místa" in str(e)
                                            or "Insufficient free space" in str(e)
                                        )
                                    )
                                    if can_fallback:
                                        cl_sz = max(1, int(getattr(vol_ctx, "cluster_size", 4096) or 4096))
                                        move_need_bytes = ((file_size + cl_sz - 1) // cl_sz) * cl_sz
                                        remaining_tbw_fb = max_write_bytes - stats["refreshed_bytes"]
                                        if move_need_bytes > remaining_tbw_fb:
                                            tbw_limit_reached = True
                                            stats["tbw_skipped"] += 1
                                            emit(
                                                _tr(
                                                    lang,
                                                    f"[TBW LIMIT - FALLBACK PŘESKOČEN] {move_need_bytes / (1024**3):.2f} GiB pro NTFS Move se nevejde do zbývajících {max(0, remaining_tbw_fb) / (1024**3):.2f} GiB (ponecháno ve frontě) | {clean_path}\n",
                                                    f"[TBW LIMIT - FALLBACK SKIPPED] {move_need_bytes / (1024**3):.2f} GiB for NTFS Move does not fit in remaining {max(0, remaining_tbw_fb) / (1024**3):.2f} GiB (kept in queue) | {clean_path}\n",
                                                ),
                                                "warn",
                                            )
                                            did_write = False
                                        else:
                                            did_write = guarded_move(
                                                win_path, clean_path, file_size, mtime_ns, avg_mb, p5_mb, cur_pt_id, cum_gib,
                                                progress_cb=apply_file_cb,
                                            )
                                            if use_dry_queue and stats["errors"] == errors_before_apply and did_write:
                                                done_dry_indices.add(item_idx)
                                    else:
                                        raise

                                if replace_succeeded:
                                    stats["refreshed_files"] += 1
                                    stats["replaced_files"] += 1
                                    stats["replace_bytes"] += file_size
                                    did_write = True
                                    if use_dry_queue:
                                        done_dry_indices.add(item_idx)
                                    if rec_warn:
                                        stats["recovered_replace_warnings"] += 1

                                    log_rec: Dict[str, Any] = {
                                        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                                        "status": "refreshed",
                                        "engine": "replace_v1",
                                        "path": clean_path,
                                        "size": file_size,
                                        "mtime_ns": mtime_ns,
                                        "before_avg": round(avg_mb, 1) if avg_mb is not None else None,
                                        "before_p5": round(p5_mb, 1) if p5_mb is not None else None,
                                        "after_avg": round(after_mb, 1),
                                        "sha256": sha_hex,
                                        "sha_verified": True,
                                        "sha_status": "ok",
                                    }
                                    if rec_warn:
                                        log_rec["warning"] = rec_warn
                                    if trig_short:
                                        log_rec["trigger"] = trig_short
                                    if session:session.complete(log_rec)
                                    write_jsonl_record(log_rec)

                                    replace_csv_status = "refreshed_recovered" if rec_warn else "refreshed"
                                    eng_label = "V1 Replace (recovery)" if rec_warn else "V1 Replace"
                                    if cur_pt_id is not None:
                                        self._patch_graph_point(cur_pt_id, {
                                            "after_avg": after_mb,
                                            "status": "refreshed",
                                            "engine": eng_label,
                                        })
                                        write_csv_row(
                                            cur_pt_id, cum_gib, size_mib,
                                            avg_mb, p5_mb, after_mb, replace_csv_status, "V1 Replace", clean_path,
                                        )
                                    else:
                                        pid = alloc_pt_id()
                                        self._add_graph_point({
                                            "id": pid,
                                            "path": clean_path,
                                            "size_mib": size_mib,
                                            "cum_gib": cum_gib,
                                            "avg": None,
                                            "p5": None,
                                            "after_avg": after_mb,
                                            "status": "refreshed",
                                            "engine": eng_label,
                                        })
                                        write_csv_row(
                                            pid, cum_gib, size_mib,
                                            None, None, after_mb, replace_csv_status, "V1 Replace", clean_path,
                                        )
                                    file_csv_written = True

                                    before_str = f"{avg_mb:5.0f}" if avg_mb is not None else " Full"
                                    if rec_warn:
                                        emit(
                                            _tr(
                                                lang,
                                                f"[VAROVÁNÍ OBNOVY V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {rec_warn} | {clean_path}\n",
                                                f"[REFRESH WARNING V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {rec_warn} | {clean_path}\n",
                                            ),
                                            "warn",
                                        )
                                    else:
                                        emit(
                                            _tr(
                                                lang,
                                                f"[OBNOVENO V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {clean_path}\n",
                                                f"[REFRESHED V1{trig_suffix}] {before_str} -> {after_mb:5.0f} MB/s "
                                                f"| {size_mib:7.1f} MiB | {clean_path}\n",
                                            ),
                                            "ok",
                                        )
                            if did_write and retrying:
                                stats["retry_success"] += 1
                                stats["retry_bytes"] += file_size
                            if did_write and bytes_since_cooldown >= COOLDOWN_BYTES:
                                run_slc_pause_and_thermal(clean_path)
                            item_accounted = True

                        except StopRequested:
                            item_accounted = False
                            raise
                        except ReplaceConflictError as e:
                            stats["errors"] += 1
                            if cur_pt_id is not None:
                                self._patch_graph_point(cur_pt_id, {"status": "error", "engine": _tr(lang, "Konflikt zálohy", "Backup conflict")})
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "conflict_post_replace", "V1 Replace", clean_path,
                                )
                            emit(_tr(lang, f"[KONFLIKT PO VÝMĚNĚ] {clean_path} ({e})\n", f"[POST-REPLACE CONFLICT] {clean_path} ({e})\n"), "err")
                        except V4Fast as e:
                            if session and session.current:
                                session.phase('COMPLETED',skipped='fast')
                                session.current=None
                            done_dry_indices.add(item_idx)
                            write_csv_row(cur_pt_id or alloc_pt_id(),cum_gib,size_mib,avg_mb,p5_mb,None,'fast_retest','V4',clean_path)
                            emit(f"[V4] {e} · {clean_path}\n","info")
                        except SourceModifiedError as e:
                            stats["modified_skipped"] += 1
                            if use_dry_queue and not prefer_move:
                                done_dry_indices.add(item_idx)
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "skipped_modified", "NTFS Move" if prefer_move else "V1 Replace", clean_path,
                                )
                            emit(_tr(lang, f"[ZMĚNĚNO OS - PŘESKOČENO] {clean_path} ({e})\n", f"[MODIFIED BY OS - SKIPPED] {clean_path} ({e})\n"), "warn")
                        except ImmovableFileError as e:
                            stats["immovable_skipped"] += 1
                            # Keep incomplete operations in the queue, including partial moves.
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "skipped_immovable", "NTFS Move", clean_path,
                                )
                            emit(_tr(lang, f"[NEPŘESUNUTELNÉ] {clean_path} ({e})\n", f"[IMMOVABLE] {clean_path} ({e})\n"), "warn")
                        except OSError as e:
                            check_media(e,clean_path)
                            if not move_started and defer_locked(e):
                                if session and session.current:
                                    session.phase("COMPLETED",deferred=True)
                                    session.current=None
                                continue
                            stats["errors"] += 1
                            if cur_pt_id is not None:
                                self._patch_graph_point(cur_pt_id, {"status": "error", "engine": _tr(lang, "Chyba obnovy", "Refresh error")})
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "error_refresh", "", clean_path,
                                )
                            emit(_tr(lang, f"[CHYBA OBNOVY] {clean_path} ({e})\n", f"[REFRESH ERROR] {clean_path} ({e})\n"), "err")
                        except RuntimeError as e:
                            stats["errors"] += 1
                            if cur_pt_id is not None:
                                self._patch_graph_point(cur_pt_id, {"status": "error", "engine": _tr(lang, "Chyba obnovy", "Refresh error")})
                            if not file_csv_written:
                                row_id = cur_pt_id if cur_pt_id is not None else alloc_pt_id()
                                write_csv_row(
                                    row_id, cum_gib, size_mib,
                                    avg_mb, p5_mb, None, "error_refresh", "", clean_path,
                                )
                            emit(f"[ZASTAVENO/CHYBA] {clean_path} ({e})\n", "err")
                        finally:
                            if not retrying and (not self._stop_event.is_set() or item_accounted):
                                prog_done_bytes += file_size
                                prog_files_done += 1
                            update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

                    if unreadable_dirs:
                        sample_u = ", ".join(unreadable_dirs[:10])
                        more_u = f" (+{len(unreadable_dirs) - 10})" if len(unreadable_dirs) > 10 else ""
                        emit(_tr(lang, f"[VAROVÁNÍ SKENU] Nečitelné položky ({len(unreadable_dirs)}): {sample_u}{more_u} — uložená fronta zůstane zachována.\n", f"[SCAN WARNING] Unreadable entries ({len(unreadable_dirs)}): {sample_u}{more_u} — saved queue preserved.\n"), "warn")
                    if not root_blocked_onedrive and not unreadable_dirs:
                        scan_completed_ok = True
                except MoveSafetyStop as exc:
                    safety_reason = _tr(lang,"Operace zastavena pro ochranu dat. ","Operation stopped to protect data. ")+str(exc)
                    stats["errors"] += 1
                    emit(safety_reason+"\n","err")
                except StopRequested:
                    stopped_by_user = True
                    emit(_tr(lang, "\n[ZASTAVENO UŽIVATELEM] Bezpečné ukončení (data jsou konzistentní).\n", "\n[STOPPED BY USER] Safe shutdown (data is consistent).\n"), "warn")

            emit("\n" + "=" * 86 + "\n", "header")
            if use_dry_queue:
                rem_preview = len(dry_snapshot) - len(done_dry_indices)
                emit(_tr(lang, f"Zdroj fronty DRY-RUN:  {len(dry_snapshot)} položek (zbývá ve frontě: {max(0, rem_preview)})\n", f"DRY-RUN queue source:  {len(dry_snapshot)} items (remaining in queue: {max(0, rem_preview)})\n"), "info")
            else:
                emit(_tr(lang, f"Proskenováno:          {stats['scanned_files']} souborů ({stats['scanned_bytes'] / (1024**3):.2f} GiB)\n", f"Scanned:               {stats['scanned_files']} files ({stats['scanned_bytes'] / (1024**3):.2f} GiB)\n"), "info")
            if not full_refresh and not use_dry_queue:
                emit(
                    _tr(
                        lang,
                        f"Odfiltrovaný jitter:   {stats['jitter_files']} souborů "
                        f"({stats['jitter_bytes'] / (1024**3):.2f} GiB ušetřeno TBW)\n",
                        f"Filtered jitter:       {stats['jitter_files']} files "
                        f"({stats['jitter_bytes'] / (1024**3):.2f} GiB TBW saved)\n",
                    ),
                    "info",
                )
            emit(_tr(lang, f"Cílové (studené/Full): {stats['cold_files']} souborů ({stats['cold_bytes'] / (1024**3):.2f} GiB)\n", f"Target (cold/Full):    {stats['cold_files']} files ({stats['cold_bytes'] / (1024**3):.2f} GiB)\n"), "cold")
            if apply_mode:
                emit(
                    _tr(
                        lang,
                        f"Dokončeno:             {stats['refreshed_files']} souborů (celkové zápisy {stats['refreshed_bytes'] / (1024**3):.2f} GiB) "
                        f"[V1 Replace: {stats['replaced_files']}, NTFS Move: {stats['moved_files']}]\n",
                        f"Completed:             {stats['refreshed_files']} files (total writes {stats['refreshed_bytes'] / (1024**3):.2f} GiB) "
                        f"[V1 Replace: {stats['replaced_files']}, NTFS Move: {stats['moved_files']}]\n",
                    ),
                    "ok",
                )
                if move_mode:
                    for label,count,gib in hybrid_report(stats,lang):
                        emit(f"{label}: {count} · {gib:.3f} GiB\n","info")
                    if stats["integrity_errors"]:
                        emit(f"SHA-256 · {stats['integrity_errors']}\n","err")
                if stats["moved_unverified"]:
                    emit(_tr(lang, f"NTFS Move bez SHA:     {stats['moved_unverified']} souborů\n", f"NTFS Move (no SHA):    {stats['moved_unverified']} files\n"), "warn")
                if stats["partial_moves"]:
                    emit(_tr(lang, f"Částečné NTFS Move:    {stats['partial_moves']} přerušených přesunů\n", f"Partial NTFS Moves:    {stats['partial_moves']} interrupted moves\n"), "warn")
                if stats["recovered_replace_warnings"]:
                    emit(_tr(lang, f"Recovery ReplaceFileW: {stats['recovered_replace_warnings']} souborů (zkontroluj ACL/ADS/~RF*.tmp)\n", f"ReplaceFileW recovery: {stats['recovered_replace_warnings']} files (check ACL/ADS/~RF*.tmp)\n"), "warn")
                if stats["modified_skipped"]:
                    emit(_tr(lang, f"Změněno za běhu:       {stats['modified_skipped']} souborů bezpečně přeskočeno\n", f"Modified mid-run:      {stats['modified_skipped']} files safely skipped\n"), "warn")
                if stats["skipped_missing"]:
                    emit(_tr(lang, f"Chybějící soubory:     {stats['skipped_missing']} souborů od DRY-RUN zmizelo\n", f"Missing files:         {stats['skipped_missing']} files gone since DRY-RUN\n"), "warn")
                if stats["skipped_avg_only"]:
                    emit(_tr(lang, f"Přeskočeno (avg-only): {stats['skipped_avg_only']} souborů s avg nad prahem\n", f"Skipped (avg-only):    {stats['skipped_avg_only']} files with avg above threshold\n"), "info")
                if stats["resident_skipped"]:
                    emit(_tr(lang, f"Residentní v $MFT:     {stats['resident_skipped']} malých souborů\n", f"Resident in $MFT:      {stats['resident_skipped']} tiny files\n"), "info")
                if stats["immovable_skipped"]:
                    emit(_tr(lang, f"Nepřesunutelné jádrem: {stats['immovable_skipped']} souborů (zamčeno OS)\n", f"Immovable by kernel:   {stats['immovable_skipped']} files (locked by OS)\n"), "warn")
                if stats["tbw_skipped"]:
                    emit(_tr(lang, f"Přeskočeno (zbýv. TBW):{stats['tbw_skipped']} souborů\n", f"Skipped (rem. TBW):    {stats['tbw_skipped']} files\n"), "warn")
                if stats["tbw_oversized_skipped"]:
                    emit(_tr(lang, f"Přeskočeno (nad limit):{stats['tbw_oversized_skipped']} souborů > {cfg['max_write_gb']:.1f} GiB\n", f"Skipped (over limit):  {stats['tbw_oversized_skipped']} files > {cfg['max_write_gb']:.1f} GiB\n"), "warn")
                if stats["log_skipped"]:
                    emit(_tr(lang, f"Přeskočeno z logu:     {stats['log_skipped']} souborů\n", f"Skipped from log:      {stats['log_skipped']} files\n"), "info")
                if stats["cloud_apply_skipped"]:
                    emit(_tr(lang, f"Cloud-sync (bez zp):   {stats['cloud_apply_skipped']} souborů\n", f"Cloud-sync (no write): {stats['cloud_apply_skipped']} files\n"), "warn")
            elif not full_refresh:
                can_publish_dry_sum = (not cfg.get("xmode") and not root_blocked_onedrive and not unreadable_dirs and (scan_completed_ok or stopped_by_user))
                if not can_publish_dry_sum:
                    emit(
                        _tr(
                            lang,
                            "Fronta pro APPLY:      Uložená fronta zůstala zachována (neúplný nebo přeskočený sken).\n",
                            "Queue for APPLY:       Saved queue preserved (incomplete or skipped scan).\n",
                        ),
                        "warn",
                    )
                elif dry_candidates:
                    q_gib = sum(int(c["size"]) for c in dry_candidates) / (1024 ** 3)
                    tag_stop = _tr(lang, " (z přerušeného DRY-RUN)", " (from incomplete DRY-RUN)") if stopped_by_user else ""
                    emit(
                        _tr(
                            lang,
                            f"Fronta pro APPLY:      Uloženo {len(dry_candidates)} studených souborů "
                            f"({q_gib:.2f} GiB){tag_stop} — při APPLY nebude nutné znovu skenovat disk.\n",
                            f"Queue for APPLY:       Saved {len(dry_candidates)} cold files "
                            f"({q_gib:.2f} GiB){tag_stop} — APPLY will not need to re-scan the drive.\n",
                        ),
                        "ok",
                    )
                elif not stopped_by_user:
                    emit(_tr(lang, "Fronta pro APPLY:      0 studených souborů (fronta vyčištěna).\n", "Queue for APPLY:       0 cold files (queue cleared).\n"), "info")
                else:
                    emit(_tr(lang, "Fronta pro APPLY:      Uložená fronta zůstala zachována (DRY-RUN zastaven bez nálezů).\n", "Queue for APPLY:       Saved queue preserved (DRY-RUN stopped with no hits).\n"), "info")
            if stats["hardlink_dedup"]:
                emit(_tr(lang, f"Deduplikace hardlinků: {stats['hardlink_dedup']} odkazů přeskočeno\n", f"Hardlink dedup:        {stats['hardlink_dedup']} links skipped\n"), "info")
            if file_pass and not full_refresh:
                if unreadable_dirs:
                    emit(_tr(lang,'Nepřístupné cesty','Inaccessible paths')+f' · {len(unreadable_dirs)}\n','warn')
                stats['used_snapshot_bytes']=used_snapshot
                emit(scan_summary(stats,used_snapshot,lang),'info')
            if stats["locked_read_skipped"]:
                emit(_tr(lang, f"Zamčeno pro měření:    {stats['locked_read_skipped']} souborů\n", f"Locked for reading:    {stats['locked_read_skipped']} files\n"), "warn")
            emit(_tr(lang, f"Cloud-only přeskočeno: {stats['cloud_skipped']} položek (bez stahování)\n", f"Cloud-only skipped:    {stats['cloud_skipped']} items (no download)\n"), "info")
            emit(_tr(lang, f"Chyby:                 {stats['errors']}\n", f"Errors:                {stats['errors']}\n"), "err" if stats["errors"] else "info")
            if tbw_limit_reached:
                emit(_tr(lang, "Poznámka:              Byl dosažen nastavený TBW limit (dalším spuštěním navážeš).\n", "Note:                  TBW limit reached (next run will resume).\n"), "warn")
            if stats["tbw_oversized_skipped"]:
                emit(_tr(lang, "Poznámka:              Některé soubory jsou větší než celý nastavený TBW limit.\n", "Note:                  Some files exceed the entire TBW limit.\n"), "warn")

            if slowest_heap:
                top_slowest = sorted((item[3] for item in slowest_heap), key=lambda r: (r["p5"], r["avg"]))
                emit(_tr(lang, "\n15 nejpomalejších změřených souborů (dle P5):\n", "\n15 slowest measured files (by P5):\n"), "header")
                for rec in top_slowest:
                    emit(
                        f"  P5 {rec['p5']:6.0f} | avg {rec['avg']:6.0f} MB/s | "
                        f"{rec['size_mib']:8.1f} MiB | {rec['path']}\n",
                        "info",
                    )

            final_msg = _tr(lang, "Běh zastaven uživatelem." if stopped_by_user else "Hotovo.", "Run stopped by user." if stopped_by_user else "Done.")
            if safety_reason:
                final_msg = safety_reason
            elif not move_mode and not stopped_by_user and stats["errors"]:
                final_msg=_tr(lang,"Dokončeno s chybami. Zkontroluj výstup.","Completed with errors. Check the log.")
            elif move_mode and not stopped_by_user and (stats["waiting_move"] or stats["pending_verify"]):
                final_msg = _tr(lang,"NTFS · část souborů čeká na Move nebo ověření.","NTFS · some files await Move or verification.")
            elif move_mode and not stopped_by_user and (stats["errors"] or stats["still_locked"] or stats["partial_moves"] or stats["modified_skipped"] or stats["immovable_skipped"]):
                final_msg = _tr(lang,"NTFS · zkontroluj chyby a zamčené soubory.","NTFS · check errors and locked files.")
            if not safety_reason and not stopped_by_user and not tbw_limit_reached and not root_blocked_onedrive:
                if file_pass:
                    update_progress(cur_phase=_tr(lang,'Dokončeno','Done'))
                elif prog_mode == "exact":
                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase=_tr(lang, "Dokončeno", "Done"), force_pct=100.0)
                else:
                    prog_mode = "done"
                    update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase=_tr(lang, "Dokončeno", "Done"), force_pct=100.0)
            else:
                update_progress(in_flight_bytes=0, cur_file_pct=None, cur_phase="")

            launch_auto_trim_drive = None
            if (
                auto_trim and not safety_reason and not stats["errors"]
                and not (move_mode and (stats["errors"] or stats["pending_verify"] or stats["partial_moves"]))
                and not (session and session.data.get("stop_low"))
                and not (session and session.strict and (stats['errors'] or self._stop_event.is_set() or tbw_limit_reached))
                and apply_mode
                and not stopped_by_user
                and not self._closing
                and stats["refreshed_files"] > 0
            ):
                if target_drive_letter and self._admin_mode and (not cfg.get("fs_type") or str(cfg.get("fs_type")).upper() == "NTFS"):
                    launch_auto_trim_drive = target_drive_letter
                    emit(_tr(lang, f"[AUTO-TRIM] Po dokončení APPLY automaticky spouštím defrag {target_drive_letter} /L...\n", f"[AUTO-TRIM] Automatically running defrag {target_drive_letter} /L after APPLY...\n"), "header")
                elif not self._admin_mode:
                    emit(_tr(lang, "[AUTO-TRIM] Vyžaduje spuštění jako Správce — přeskočeno.\n", "[AUTO-TRIM] Requires Administrator privileges — skipped.\n"), "warn")
                else:
                    emit(_tr(lang, "[AUTO-TRIM] Cíl není lokální oddíl — přeskočeno.\n", "[AUTO-TRIM] Target is not a local volume — skipped.\n"), "warn")

        except MoveSafetyStop as exc:
            final_msg=safety_reason=str(exc)
            emit(final_msg+'\n','err')
            launch_auto_trim_drive=None
        except Exception as e:
            emit(_tr(lang, f"\n[NEOČEKÁVANÁ CHYBA] {e}\n", f"\n[UNEXPECTED ERROR] {e}\n"), "err")
            final_msg = _tr(lang, f"Chyba: {e}", f"Error: {e}")
            launch_auto_trim_drive = None
        finally:
            if session and session.opt.get('game_root') and apply_mode and hasattr(session,'game_snapshot'):
                try:watch_games12(session,True)
                except Exception as exc:
                    launch_auto_trim_drive=None
                    session.data['launcher_warning12']=str(exc)
                    final_msg+=' · '+_tr(lang,'Ověř integritu hry v klientovi.','Verify the game in its launcher.')
            if session:
                session.data['complete12']=bool(not apply_mode and scan_completed_ok and not stopped_by_user and not safety_reason and not stats['errors'] and not root_blocked_onedrive and not unreadable_dirs)
                if session.opt['safe']:
                    session.data['clean_scan4']=bool(not apply_mode and not cfg.get('xmode') and scan_completed_ok and not stopped_by_user and not safety_reason and not stats['errors'] and not root_blocked_onedrive and not unreadable_dirs)
                if win_started:
                    verified=False
                    try:
                        if not safety_reason and not self._stop_event.is_set() and not self._closing:
                            verified=windows113(session,win_plan,True,win_step,lang)
                    except Exception:pass
                    if not verified:
                        final_msg+=_tr(lang,' · Zkontroluj Windows, ověření po obnově neúplné nebo s nálezem.',' · Check Windows, post-check incomplete or flagged.')
                        launch_auto_trim_drive=None
                    if session.data.get('windows113'):
                        emit('Windows · '+x_json(session.data['windows113'])+'\n','info' if verified else 'warn')
                try:
                    session.finish(stats,final_msg)
                    if session.opt['safe'] and session.data.get('warning'):
                        safety_reason=final_msg=session.data['status']
                        launch_auto_trim_drive=None
                        if not apply_mode:
                            self._review=dict(mode="DRY-RUN",id=session.id,stats=stats,warning=True)
                except Exception as xerr:
                    if session.opt['safe']:
                        safety_reason=final_msg=_tr(lang,"Neúplný závěrečný report V4.","Incomplete V4 final report.")
                    emit(str(xerr)+'\n','err')
                    launch_auto_trim_drive=None
            if log_file is not None:
                try:
                    log_file.flush()
                    log_file.close()
                except OSError:
                    pass
            with self._csv_lock:
                self._active_csv_file = None
                if csv_file is not None:
                    try:
                        csv_file.flush()
                        csv_file.close()
                    except OSError:
                        pass
            if vol_ctx is not None:
                vol_ctx.close()
            if self._closing:
                self._cleanup_temp()
            with self._lock:
                if use_dry_queue and dry_queue_started:
                    remaining = [
                        cand for idx, cand in enumerate(dry_all_snapshot)
                        if idx not in done_dry_indices
                    ]
                    if remaining and dry_meta_in is not None:
                        updated_meta = dict(dry_meta_in)
                        updated_meta["count"] = len(remaining)
                        updated_meta["total_bytes"] = sum(int(c.get("size", 0)) for c in remaining)
                        updated_meta["stopped"] = bool((strict_move and not scan_completed_ok) or safety_reason or stopped_by_user or tbw_limit_reached or dry_meta_in.get("stopped"))
                        self._last_dry_candidates = remaining
                        self._last_dry_meta = updated_meta
                    else:
                        self._last_dry_candidates = []
                        self._last_dry_meta = None
                    self._save_dry_queue_locked()
                    self._dry_queue_ver += 1
                elif not apply_mode and not full_refresh and not cfg.get("xmode"):
                    can_publish_dry = (not root_blocked_onedrive and not unreadable_dirs and (scan_completed_ok or stopped_by_user))
                    if strict_move and (not can_publish_dry or not scan_completed_ok or stopped_by_user or safety_reason or stats["errors"]):
                        can_publish_dry=False
                        if self._last_dry_meta and self._last_dry_meta.get("protected"):
                            self._last_dry_meta["stopped"]=True
                            self._save_dry_queue_locked()
                            self._dry_queue_ver+=1
                        if not safety_reason:
                            final_msg=_tr(lang,"Neúplný chráněný Scan. Zopakuj měření.","Incomplete protected Scan. Scan again.")
                    if can_publish_dry:
                        if session and scan_completed_ok and not stopped_by_user:
                            self._review=dict(mode='DRY-RUN',id=session.id,stats=stats,warning=x_health(session.data['before']))
                        if dry_candidates:
                            self._last_dry_candidates = dry_candidates
                            self._last_dry_meta = {
                                "min_age":cfg['x20'].get('min_age',0) if cfg.get('x20') else 0,
                                **(game_settings(session.opt) if session and session.opt.get('game_root') else {}),
                                "full4":bool(cfg.get('full4')),
                                "analysis4":{k:v for k,v in stats.items() if k.startswith('skip_') or k=='used_snapshot_bytes'} if cfg.get('full4') else {},
                                 "v4_scan":1,"disk":cfg.get('disk20'),"protected":bool(session and session.strict),"safe":bool(session and session.opt['safe']),
                                "selective":bool(session and session.opt['selective']),"block_mb":cfg['block_mb'],
                                "target": target_path,
                                "threshold": threshold,
                                "min_size_mb": cfg["min_size_mb"],
                                "method": method,
                                "include_system": include_system,
                                "skip_onedrive": skip_onedrive,
                                "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                                "stopped": bool(stopped_by_user),
                                "count": len(dry_candidates),
                                "total_bytes": sum(int(c.get("size", 0)) for c in dry_candidates),
                            }
                            self._save_dry_queue_locked()
                            self._dry_queue_ver += 1
                        elif not stopped_by_user:
                            self._last_dry_candidates = []
                            self._last_dry_meta = None
                            self._save_dry_queue_locked()
                            self._dry_queue_ver += 1

            if self._queue_error and ((use_dry_queue and dry_queue_started) or (not apply_mode and not full_refresh and not cfg.get("xmode"))):
                emit(self._queue_error+"\n","err")
                final_msg=self._queue_error
                launch_auto_trim_drive=None
            do_auto_trim = False
            if launch_auto_trim_drive:
                with self._lock:
                    if not self._closing and not self._stop_event.is_set():
                        do_auto_trim = True
            auto_trim_started = False
            auto_trim_err: Optional[Exception] = None
            if do_auto_trim:
                with self._lock:
                    if not self._closing and not self._stop_event.is_set():
                        self._stats = dict(stats)
                        self._running = True
                        self._job_kind = "trim"
                        self._status = _tr(lang, f"Auto-TRIM na {launch_auto_trim_drive}...", f"Auto-TRIM on {launch_auto_trim_drive}...")
                        self._current_file = f"defrag {launch_auto_trim_drive} /L /U /V"
                        prev_tbw_used = self._progress.get("tbw_used_bytes", 0)
                        prev_tbw_lim = self._progress.get("tbw_limit_bytes", 0)
                        prev_done = self._progress.get("done_bytes", 0)
                        self._progress = self._empty_progress()
                        self._progress["mode"] = "indeterminate"
                        self._progress["apply_mode"] = True
                        self._progress["done_bytes"] = prev_done
                        self._progress["tbw_used_bytes"] = prev_tbw_used
                        self._progress["tbw_limit_bytes"] = prev_tbw_lim
                        self._progress["cur_phase"] = "Auto-TRIM"
                        self._pause_event.clear()
                        try:
                            t_trim = threading.Thread(target=self._worker_trim, args=(launch_auto_trim_drive,), daemon=True)
                            self._worker_thread = t_trim
                            t_trim.start()
                            auto_trim_started = True
                        except Exception as e_auto:
                            auto_trim_err = e_auto
                            self._worker_thread = None
            if not auto_trim_started:
                if auto_trim_err is not None:
                    emit(
                        _tr(
                            lang,
                            f"[AUTO-TRIM CHYBA] Nepodařilo se spustit vlákno TRIM: {auto_trim_err}\n",
                            f"[AUTO-TRIM ERROR] Failed to start TRIM thread: {auto_trim_err}\n",
                        ),
                        "err",
                    )
                    final_msg = _tr(
                        lang,
                        f"{final_msg} (Auto-TRIM selhal: {auto_trim_err})",
                        f"{final_msg} (Auto-TRIM failed: {auto_trim_err})",
                    )
                set_prevent_sleep(False)
                self._release_active_disk_mutex()
                with self._lock:
                    self._running = False
                    self._job_kind = ""
                    self._status = final_msg
                    self._current_file = ""
                    self._stats = dict(stats)
                    self._pause_started_at = None
                    self._paused_accum_s = 0.0
                    if self._progress.get("mode") == "indeterminate":
                        self._progress["mode"] = "done"
                    self._progress["cur_file_pct"] = None
                    self._progress["eta_s"] = None
                self._pause_event.clear()


class RefreshBackendAPI(DiagnosticAPI, UpdaterAPI, AnalyticsAPI, QueueAPI, JobAPI, WorkerAPI):
    def __init__(self):
        self._window = None
        self._win_title = ""
        self._admin_mode = is_admin()
        self._privs = (
            enable_privileges(["SeBackupPrivilege", "SeManageVolumePrivilege", "SeRestorePrivilege", "SeSecurityPrivilege"])
            if self._admin_mode
            else {}
        )
        base_dir = get_app_dir()
        self._portable_mode = True
        try:
            probe_p = os.path.join(base_dir, f".ssdgr_write_probe_{os.getpid()}")
            with open(probe_p, "w", encoding="utf-8") as _pf:
                _pf.write("ok")
            os.remove(probe_p)
        except OSError:
            local_app = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
            base_dir = os.path.join(local_app, "SSDGentleRefresh")
            try:
                os.makedirs(base_dir, exist_ok=True)
            except OSError:
                base_dir = tempfile.gettempdir()
            self._portable_mode = False
        self._data_dir = base_dir
        self._log_path = os.path.join(base_dir, "ssd_gentle_refresh_log.jsonl")
        self._queue_reloaded = False
        self._queue_error = ''
        self._queue_path = os.path.join(base_dir, "ssd_gentle_refresh_queue.json")
        self._config_path = os.path.join(base_dir, "ssd_gentle_refresh_config.json")
        self._queue_persisted = False
        self._tmp_csv_path = os.path.join(
            tempfile.gettempdir(), f"ssd_gentle_refresh_v919_scan_{os.getpid()}.csv"
        )
        self._active_disk_mutex: Optional[Any] = None
        self._active_disk_phys: Optional[int] = None
        self._lock = threading.Lock()
        self._csv_lock = threading.Lock()
        self._trim_lock = threading.Lock()
        self._active_csv_file = None
        self._active_trim_proc: Optional[subprocess.Popen] = None
        self._worker_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._closing = False

        self._running = False
        self._starting = False
        self._probing = False
        self._shutdown_done = False
        self._exit_release = self._install_plan = self._setup_plan = None
        self._checking_start = False
        self._update_stage = None
        self._status = "Připraveno."
        self._current_file = ""
        self._job_kind = ""
        self._threshold = 1000.0
        self._target_label = ""
        self._stats = self._empty_stats()
        self._pending_logs: List[Dict[str, str]] = []
        self._graph_points: List[Dict[str, Any]] = []
        self._id_to_index: Dict[int, int] = {}
        self._graph_ver = 0
        self._csv_row_count = 0
        self._stat_total_pts = 0
        self._stat_avg_cnt = 0
        self._stat_avg_sum = 0.0
        self._stat_avg_min: Optional[float] = None
        self._stat_avg_max: Optional[float] = None
        self._stat_p5_min: Optional[float] = None
        self._stat_after_cnt = 0
        self._stat_after_sum = 0.0
        self._last_dry_candidates: List[Dict[str, Any]] = []
        self._last_dry_meta: Optional[Dict[str, Any]] = None
        self._dry_queue_ver = 0
        self._pause_started_at: Optional[float] = None
        self._paused_accum_s = 0.0
        self._avg_only = False
        self._progress: Dict[str, Any] = self._empty_progress()
        self._config_data: Dict[str, Any] = self._load_config_file()
        self._lang: str = normalize_lang(self._config_data.get("lang", DEFAULT_LANG))
        self._theme: str = "light" if self._config_data.get("theme") == "light" else "dark"
        self._ui_mode: str = "ez" if self._config_data.get("ui_mode") == "ez" else "advanced"
        self._status = _tr(self._lang, "Připraveno.", "Ready.")
        self._opt20=x_manifest(self)
        self._diag_files={}
        self._diag_pair={}
        self._diag_raw={}
        self._live20={}
        self._review={}
        self._load_dry_queue_from_disk()
        atexit.register(self._cleanup_temp)




    def lab_pending(self):
        if not os.path.isfile(os.path.join(self._data_dir,'sgr20.sqlite')):return 0
        with closing(x_db(self)) as db:return db.execute('select count(*) from journal where closed=0').fetchone()[0]

    def reset_defaults(self):
        with self._lock:
            if self._running or self._starting or self._closing:
                return dict(ok=False,error=_tr(self._lang,'Probíhá úloha','Busy'))
            config=self._default_config_data()['last']
            options=dict(X_DEFAULTS,diagnostic=self._opt20['diagnostic'])
            updated=dict(self._config_data,last=config,ui_mode='advanced')
            options_path=os.path.join(self._data_dir,'sgr20.options.json')
            try:
                _atomic_write_json(options_path,options)
                try:
                    _atomic_write_json(self._config_path,updated)
                except OSError:
                    _atomic_write_json(options_path,self._opt20)
                    raise
            except OSError as exc:
                return dict(ok=False,error=str(exc))
            self._config_data=updated
            self._opt20=options
            self._exit_release=None
            self._ui_mode='advanced'
            return dict(ok=True,options=options,config=config)

    def lab_options(self):
        return dict(self._opt20)

    def lab_save(self,values,base):
        try:
            opt=x_options(values)
            if opt['diagnostic']:
                opt['auto']=False
                opt['auto_download']=opt['install_exit']=False
            if not opt['schedule']:opt['target']=''
            target=os.path.abspath(str(base.get('target','')).strip())
            plan=None
            if opt['schedule']:
                if base.get("full4"):
                    raise ValueError(_tr(self._lang,"V4 Full vyžaduje ruční analýzu. Pro plánování zvol selektivní Scan.",
                                         "V4 Full requires manual analysis. Choose selective Scan for scheduling."))
                if not base.get('target') or not os.path.isdir(target):raise ValueError('Target / Cíl')
                vol=resolve_volume_info(target)
                if vol.get('drive_type')!=3 or not vol.get('vol_guid'):raise ValueError('Local volume / Místní svazek')
                opt['target']=target
                plan=dict(base,target=target,apply=False,use_dry_queue=False,full_refresh=False,auto_trim=False,
                          planned_volume=x_disk_id(vol))
            with self._lock:
                if self._running or self._starting or self._closing:raise ValueError('Busy / Probíhá úloha')
                with closing(x_db(self)) as db:
                    db.execute('delete from plan')
                    if plan:db.execute('insert into plan values(1,?,?)',(int(time.time()+opt['hours']*3600),x_json(plan)))
                    db.commit()
                _atomic_write_json(os.path.join(self._data_dir,'sgr20.options.json'),opt)
                self._opt20=opt
                if opt['diagnostic']:self._exit_release=None
            return {'ok':True,'options':opt}
        except Exception as e:return {'ok':False,'error':str(e)}

    def lab_tick(self,force=False):
        if self._running or self._starting or self._closing:return {}
        if not (self._opt20['delay'] or self._opt20.get('long_term') or self._opt20['reboot'] or self._opt20['schedule'] or force):return {}
        now=int(time.time())
        with closing(x_db(self)) as db:
            if self._opt20['delay'] or self._opt20.get('long_term') or self._opt20['reboot'] or force:
                rows=list(map(dict,db.execute("""select * from due where done=0 and
                    ((? and coalesce(json_extract(data,'$.days'),0)<30) or (due<=? and ((boot='' and case when coalesce(json_extract(data,'$.days'),0)>=30 then ? else ? end) or (boot<>'' and ? and abs(cast(boot as integer)-?)>120))))
                    order by due limit 1000""",(int(force),now,int(bool(self._opt20.get('long_term'))),int(self._opt20['delay']),int(self._opt20['reboot']),int(x_boot())))))
                if rows:
                    first=rows[0];meta=json.loads(first['data'])
                    cfg=dict(target=meta['target'],apply=False,method='replace',auto_trim=False,full_refresh=False,
                             block_mb=meta['block'],planned_volume=first['disk'])
                    items=[r for r in rows if r['disk']==first['disk'] and json.loads(r['data'])['block']==meta['block'] and json.loads(r['data'])['target']==meta['target']]
                    res=self._launch20(cfg,'VERIFY',items)
                    if res.get('error') and not force:
                        db.executemany('update due set due=? where id=?',[(now+3600,r['id']) for r in items]);db.commit()
                    return res
            if force:return {'ok':False,'error':_tr(self._lang,'Žádná čekající kontrola.','No pending check.')}
            if self._opt20['schedule']:
                row=db.execute('select * from plan where epoch<=?',(now,)).fetchone()
                if row:
                    cfg=json.loads(row['config'])
                    cfg.update(apply=False,auto_trim=False,full_refresh=False,use_dry_queue=False)
                    if cfg.get('full4'):
                        return dict(ok=False,error=_tr(self._lang,'Uprav plán. V4 Full nelze naplánovat.','Edit schedule. V4 Full cannot be scheduled.'))
                    result=self._launch20(cfg,'SCHEDULE',[])
                    if result.get('ok'):
                        db.execute('update plan set epoch=? where epoch=? and config=?',
                                   (now+self._opt20['hours']*3600,row['epoch'],row['config']))
                        db.commit()
                    return result
        return {}

    def _launch20(self,cfg,mode,items):
        with self._lock:
            if self._starting or self._running or self._closing:return {}
            self._starting=True
        try:
            return self._start_job_inner(cfg,mode,items)
        finally:
            with self._lock:self._starting=False

    def lab_recover(self,jid,action,which=''):
        with self._lock:
            if self._running or self._starting or self._closing:return {'error':'Busy'}
            self._starting=True
        try:return self._recover20(jid,action,which)
        finally:
            with self._lock:self._starting=False

    def _recover20(self,jid,action,which):
        with closing(x_db(self)) as db:
            row=db.execute('select * from journal where id=? and closed=0',(int(jid),)).fetchone()
            if not row:return {'error':'No record'}
            d=json.loads(row['data'])
            p=row['path']
            if action=='verify_v2':
                if d.get('safe') and v4_excluded(p,self._opt20):return dict(error='V4 · exclusion')
                if row["stage"] != "PENDING_VERIFY" or not d.get("sha") or not d.get("identity"):
                    return {"error":"Missing SHA-256"}
                win=to_win32_path(p)
                if x_disk_id(resolve_volume_info(p)) != d["disk"]:
                    return {"error":_tr(self._lang,"Jiný svazek.","Different volume.")}
                with x_locked(win,d["identity"]):
                    digest=x_file_hash(win)
                    x_guard(win,d["identity"])
                    if digest!=d["sha"]:return {"error":f"SHA-256 · {digest} ≠ {d['sha']}"}
                    rec=dict(ts=datetime.datetime.now().isoformat(timespec="seconds"),path=p,size=d["size"],
                             mtime_ns=int(d["mtime"]),engine="ntfs_move",status="refreshed",sha_status="ok",
                             sha_verified=True,sha256=digest,verified_only=True,identity=d["identity"])
                    with open(self._log_path,"a",encoding="utf-8") as log:
                        log.write(x_json(rec)+"\n")
                    db.execute("update journal set stage='COMPLETED',closed=1 where id=?",(row['id'],))
                    db.commit()
                return {"ok":True,"out":"SHA-256 OK · "+p}
            if action=='dismiss':
                db.execute('update journal set closed=1 where id=?',(row['id'],));db.commit()
                return {'ok':True}
            if action=='resume':
                return {'target':d['target'],'method':d['method'],'path':p,'queue':bool(self._last_dry_meta and self._last_dry_meta.get('target')==d['target'])}
            if action=='compare':
                result={}
                for k,v in [('file',p),('tmp',d.get('tmp')),('bak',d.get('bak'))]:
                    if v and os.path.isfile(v):
                        try:result[k]=[display_path(v),x_file_hash(v)]
                        except OSError as e:result[k]=[display_path(v),str(e)]
                return {'copies':result}
            if action=='restore' and which in ('tmp','bak') and not self._opt20['diagnostic']:
                source=d.get(which)
                if not source or not os.path.isfile(source):return {'error':'Missing copy'}
                st=os.lstat(source)
                out=p+'.recovered-'+uuid.uuid4().hex[:8]
                with x_locked(source,x_fingerprint(st)):
                    with open(source,'rb') as src,open(out,'xb') as dest:
                        shutil.copyfileobj(src,dest,1024*1024)
                        dest.flush();os.fsync(dest.fileno())
                    if x_file_hash(source)!=x_file_hash(out):return {'error':'SHA-256 mismatch '+out}
                return {'ok':True,'out':out}
            return {'error':'Read only / Jen čtení'}

    def lab_estimate(self):
        with self._lock:
            files=[c for c in self._last_dry_candidates if c.get('enabled',True)]
            total=sum(c['size'] for c in files)
            selected=sum(sum(b-a for a,b in c.get('ranges',[])) for c in files) if self._opt20['selective'] else total
            rate=self._opt20['rate'] or (statistics.median(c['avg'] for c in files if c.get('avg')) if any(c.get('avg') for c in files) else 0)
        return dict(bytes=selected,seconds=(2*total+selected)/max(1,rate*1e6) if rate else None)


    def lab_find(self,path):
        root=os.path.abspath(str(path))
        if not path or not os.path.isdir(root):raise ValueError('Target / Cíl')
        pending=[root];hits=[];seen=0;errors=0
        while pending and len(hits)<200 and seen<50000:
            p=pending.pop()
            try:
                if os.lstat(p).st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):continue
                with os.scandir(p) as entries:
                    for e in entries:
                        seen+=1
                        if seen>50000 or len(hits)>=200:break
                        if e.stat(follow_symlinks=False).st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):continue
                        if e.is_dir(follow_symlinks=False):pending.append(e.path)
                        elif e.name.lower().endswith(('.ssdrefresh.tmp','.ssdrefresh.bak')):hits.append(e.path)
            except OSError:errors+=1
        return dict(matches=hits,entries=seen,errors=errors,limit=seen>=50000 or len(hits)>=200)
    def _default_config_data(self) -> Dict[str, Any]:
        return {
            "version": 1,
            "lang": DEFAULT_LANG,
            "theme": "dark",
            "ui_mode": "ez",
            "last": {
                "target": "C:\\",
                "method": "safe",
                "threshold": "1000",
                "min_size_mb": "4",
                "max_write_gb": "120",
                "block_mb": "16",
                "include_system": True,
                "full_refresh": False,
                "avg_only": False,
                "verify_move_sha": True,
                "anti_jitter": True,
                "skip_onedrive": True,
                "ignore_log": False,
                "auto_trim": False,
                "thermal_guard": True,
                "thermal_max_c": str(THERMAL_DEFAULT_MAX_C),
                "queue_order": "avg_asc",
                **METHOD_SWITCHES["safe"],
            },
            "profiles": {},
        }

    def _load_config_file(self) -> Dict[str, Any]:
        data = self._default_config_data()
        if not os.path.exists(self._config_path):
            return data
        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                if raw.get("lang") in SUPPORTED_LANGS:
                    data["lang"] = str(raw["lang"])
                if raw.get("theme") in ("dark", "light"):
                    data["theme"] = str(raw["theme"])
                if raw.get("ui_mode") in ("ez", "advanced"):
                    data["ui_mode"] = str(raw["ui_mode"])
                data["setup111"] = raw.get("setup111") is True
                if isinstance(raw.get("layout11"), dict):
                    data["layout11"] = raw["layout11"]
                if isinstance(raw.get("last"), dict):
                    data["last"].update(METHOD_SWITCHES.get(raw["last"].get("method"), {}))
                    data["last"].update(raw["last"])
                if isinstance(raw.get("profiles"), dict):
                    data["profiles"] = {
                        str(k): dict(v) for k, v in raw["profiles"].items() if isinstance(v, dict)
                    }
        except (OSError, ValueError, TypeError):
            pass
        return data

    def _save_config_file_locked(self) -> None:
        try:
            _atomic_write_json(self._config_path, self._config_data)
        except OSError:
            pass

    def _release_active_disk_mutex(self) -> None:
        with self._lock:
            h = self._active_disk_mutex
            self._active_disk_mutex = None
            self._active_disk_phys = None
        if h is not None:
            release_physical_disk_mutex(h)

    def _empty_stats(self) -> Dict[str, Any]:
        return {
            "scanned_files": 0,
            "scanned_bytes": 0,
            "jitter_files": 0,
            "jitter_bytes": 0,
            "cold_files": 0,
            "cold_bytes": 0,
            "refreshed_files": 0,
            "refreshed_bytes": 0,
            "moved_files": 0,
            "moved_unverified": 0,
            "resumed_files":0,"map_errors":0,"verified_clusters":0,"fragments_before":0,"fragments_after":0,
            "still_locked": 0, "locked_bytes": 0, "verify_bytes": 0,
            "retry_queued": 0, "retry_success": 0, "retry_bytes": 0,
            "waiting_move": 0, "waiting_bytes": 0, "pending_verify": 0, "pending_bytes": 0,
            "fallback_files": 0, "fallback_bytes": 0, "verified_moves": 0,
            "verified_move_bytes": 0, "replace_bytes": 0, "integrity_errors": 0, "integrity_bytes": 0,
            "verify_only": 0, "unchecked_moves": 0, "unchecked_bytes": 0,
            "partial_moves": 0,
            "recovered_replace_warnings": 0,
            "modified_skipped": 0,
            "skipped_missing": 0,
            "skipped_avg_only": 0,
            "replaced_files": 0,
            "resident_skipped": 0,
            "immovable_skipped": 0,
            "locked_read_skipped": 0,
            "hardlink_dedup": 0,
            "cloud_skipped": 0,
            "cloud_apply_skipped": 0,
            "tbw_skipped": 0,
            "tbw_oversized_skipped": 0,
            "log_skipped": 0,
            "errors": 0,
        }

    def _cleanup_temp(self) -> None:
        try:
            if os.path.exists(self._tmp_csv_path):
                os.remove(self._tmp_csv_path)
        except OSError:
            pass

    def _emit_log(self, msg: str, level: str = "info") -> None:
        with self._lock:
            self._pending_logs.append({"t": msg, "l": level})
            if len(self._pending_logs) > MAX_UI_LOG_BUFFER:
                del self._pending_logs[: len(self._pending_logs) - MAX_UI_LOG_BUFFER]

    def _reset_graph(self, threshold: float, target_label: str) -> None:
        with self._lock:
            self._threshold = threshold
            self._target_label = target_label
            self._graph_points = []
            self._id_to_index = {}
            self._csv_row_count = 0
            self._stat_total_pts = 0
            self._stat_avg_cnt = 0
            self._stat_avg_sum = 0.0
            self._stat_avg_min = None
            self._stat_avg_max = None
            self._stat_p5_min = None
            self._stat_after_cnt = 0
            self._stat_after_sum = 0.0
            self._graph_ver += 1

    def _compress_graph_locked(self) -> None:
        if len(self._graph_points) >= MAX_GRAPH_POINTS + 800:
            keep_tail = 32
            head = decimate_points_preserve_dips(
                self._graph_points[:-keep_tail], (MAX_GRAPH_POINTS - keep_tail) // 2
            )
            self._graph_points = head + self._graph_points[-keep_tail:]
            self._id_to_index = {p["id"]: i for i, p in enumerate(self._graph_points)}

    def _add_graph_point(self, pt: Dict[str, Any]) -> None:
        with self._lock:
            self._stat_total_pts += 1
            avg = pt.get("avg")
            if avg is not None:
                self._stat_avg_cnt += 1
                self._stat_avg_sum += avg
                self._stat_avg_min = avg if self._stat_avg_min is None else min(self._stat_avg_min, avg)
                self._stat_avg_max = avg if self._stat_avg_max is None else max(self._stat_avg_max, avg)
            p5 = pt.get("p5")
            if p5 is not None:
                self._stat_p5_min = p5 if self._stat_p5_min is None else min(self._stat_p5_min, p5)
            after = pt.get("after_avg")
            if after is not None and pt.get("status") != "error":
                self._stat_after_cnt += 1
                self._stat_after_sum += after

            idx = len(self._graph_points)
            self._graph_points.append(pt)
            self._id_to_index[pt["id"]] = idx
            self._compress_graph_locked()
            self._graph_ver += 1

    def _patch_graph_point(self, rec_id: int, updates: Dict[str, Any]) -> None:
        with self._lock:
            new_after = updates.get("after_avg")
            new_status = updates.get("status")
            idx = self._id_to_index.get(rec_id)
            if idx is not None:
                old_after = self._graph_points[idx].get("after_avg")
                effective_status = new_status if new_status is not None else self._graph_points[idx].get("status")
                if new_after is not None and old_after is None and effective_status != "error":
                    self._stat_after_cnt += 1
                    self._stat_after_sum += new_after
                self._graph_points[idx].update(updates)
            elif new_after is not None and new_status != "error":
                self._stat_after_cnt += 1
                self._stat_after_sum += new_after
            self._graph_ver += 1

    def _terminate_active_trim(self, force_kill: bool = False) -> None:
        with self._trim_lock:
            proc = self._active_trim_proc
        if proc is not None and proc.poll() is None:
            try:
                if force_kill:
                    proc.kill()
                else:
                    proc.terminate()
            except OSError:
                pass

    def _shutdown_graceful(self, timeout_s: float = 8.0) -> bool:
        with self._lock:
            if self._shutdown_done:
                return True
            self._closing = True
        self._stop_event.set()
        self._pause_event.clear()
        self._terminate_active_trim(force_kill=False)
        deadline = time.perf_counter() + timeout_s
        killed_trim = False
        while True:
            with self._lock:
                t = self._worker_thread
                starting_now = self._starting
            if (t is None or not t.is_alive()) and not starting_now:
                break
            if time.perf_counter() >= deadline:
                break
            if not killed_trim and (deadline - time.perf_counter()) < (timeout_s - 3.0):
                self._terminate_active_trim(force_kill=True)
                killed_trim = True
            time.sleep(0.08)
        set_prevent_sleep(False)
        with self._lock:
            still_alive = self._worker_thread is not None and self._worker_thread.is_alive()
            still_starting = self._starting
            can_finalize = (not still_alive) and (not still_starting)
            if can_finalize:
                self._shutdown_done = True
        if can_finalize:
            self._release_active_disk_mutex()
            self._cleanup_temp()
        return can_finalize

    # ---------------- Veřejné JS API metody ----------------

    def get_init_info(self) -> Dict[str, Any]:
        drives = get_local_drives_info()
        with self._lock:
            dq = self._dry_queue_summary_locked()
            dq_ver = self._dry_queue_ver
            cfg_last = dict(self._config_data.get("last", {}))
            profiles = {k: dict(v) for k, v in (self._config_data.get("profiles") or {}).items()}
        return {
            "version": VERSION,
            "admin": self._admin_mode,
            "privileges": {
                "SeBackupPrivilege": bool(self._privs.get("SeBackupPrivilege")),
                "SeManageVolumePrivilege": bool(self._privs.get("SeManageVolumePrivilege")),
            },
            "drives": drives,
            "log_path": self._log_path,
            "queue_path": self._queue_path,
            "config_path": self._config_path,
            "app_dir": get_app_dir(),
            "stable": Path(sys.executable).name.lower()==STABLE_EXE.lower(),
            "can_install": bool(getattr(sys,'frozen',False) and self._portable_mode and not self._admin_mode),
            "offer_setup": bool(getattr(sys,'frozen',False) and self._portable_mode and not self._admin_mode
                               and not self._opt20['diagnostic'] and not self._config_data.get('setup111')
                               and not self._checking_start),
            "update_check": self._checking_start,
            "probe_only": '--sgr-probe' in sys.argv,
            "dry_queue": dq,
            "dry_queue_ver": dq_ver,
            "last_config": cfg_last,
            "custom_profiles": profiles,
            "lang": self._lang,
            "theme": self._theme,
            "ui_mode": self._ui_mode,
            "layout11": self._config_data.get("layout11", {}),
        }

    def _compute_window_title(self) -> str:
        admin_tag = _tr(self._lang, "Správce", "Administrator") if self._admin_mode else _tr(self._lang, "Standardní uživatel", "Standard user")
        return f"SSD Gentle Refresh v{VERSION} [{admin_tag}]"

    def set_language(self, lang: str) -> Dict[str, Any]:
        norm = normalize_lang(lang)
        old_title = self._win_title
        with self._lock:
            self._lang = norm
            self._config_data["lang"] = norm
            self._save_config_file_locked()
            if not self._running and self._status in ("Připraveno.", "Ready."):
                self._status = _tr(norm, "Připraveno.", "Ready.")
            new_title = self._compute_window_title()
            self._win_title = new_title
        if self._window is not None:
            try:
                if hasattr(self._window, "set_title"):
                    self._window.set_title(new_title)
            except Exception:
                pass
        if user32 is not None and old_title and old_title != new_title:
            try:
                hwnd = _find_own_hwnd(old_title)
                if hwnd:
                    user32.SetWindowTextW(wt.HWND(hwnd), new_title)
            except Exception:
                pass
        return {"ok": True, "lang": norm, "title": new_title}

    def save_config(self, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(raw_cfg, dict):
            return {"ok": False}
        allowed = (
            *GAME_SCOPE_KEYS, "target", "method", "threshold", "min_size_mb", "max_write_gb", "block_mb",
            "include_system", "full_refresh", "avg_only", "verify_move_sha",
            "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
            "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
        )
        with self._lock:
            last = self._config_data.setdefault("last", {})
            for k in allowed:
                if k in raw_cfg:
                    last[k] = raw_cfg[k]
            self._save_config_file_locked()
        return {"ok": True}

    def save_custom_profile(self, name: str, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        clean_name = str(name or "").strip()[:36]
        if not clean_name or clean_name in ("__proto__", "constructor", "prototype", "toString", "valueOf"):
            return {"ok": False, "error": _tr(self._lang, "Zadej platný název profilu.", "Enter a valid profile name.")}
        keys = (
            *GAME_SCOPE_KEYS, "target", "method", "threshold", "min_size_mb", "max_write_gb", "block_mb",
            "include_system", "full_refresh", "avg_only", "verify_move_sha",
            "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
            "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
        )
        if not isinstance(raw_cfg, dict):
            return {"ok": False, "error": _tr(self._lang, "Neplatná konfigurace profilu.", "Invalid profile configuration.")}
        prof = {k: raw_cfg.get(k) for k in keys if k in raw_cfg}
        with self._lock:
            profs = self._config_data.setdefault("profiles", {})
            profs[clean_name] = prof
            self._save_config_file_locked()
            out_profs = {k: dict(v) for k, v in profs.items()}
        return {"ok": True, "profiles": out_profs, "name": clean_name}

    def delete_custom_profile(self, name: str) -> Dict[str, Any]:
        clean_name = str(name or "").strip()[:36]
        with self._lock:
            profs = self._config_data.setdefault("profiles", {})
            if clean_name in profs:
                del profs[clean_name]
                self._save_config_file_locked()
            out_profs = {k: dict(v) for k, v in profs.items()}
        return {"ok": True, "profiles": out_profs}

    def reveal_in_explorer(self, path: str) -> Dict[str, Any]:
        clean = display_path(str(path or "").strip())
        if not clean:
            return {"ok": False, "error": _tr(self._lang, "Prázdná cesta.", "Empty path.")}
        win_p = to_win32_path(clean)
        try:
            if os.path.exists(win_p):
                subprocess.Popen(["explorer.exe", f"/select,{clean}"])
                return {"ok": True}
            parent = os.path.dirname(clean)
            if parent and os.path.isdir(to_win32_path(parent)):
                os.startfile(parent)
                return {"ok": True}
            return {"ok": False, "error": _tr(self._lang, "Soubor ani jeho složka už neexistují.", "Neither the file nor its folder exists anymore.")}
        except OSError as e:
            return {"ok": False, "error": str(e)}

    def probe_drive_threshold(self, target_path: str, block_mb: int = 16) -> Dict[str, Any]:
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:
                return dict(ok=False,error='Busy')
            self._probing=True
        try:
            return self._probe_threshold(target_path,block_mb)
        finally:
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

    def load_compare_csv(self, csv_path_override: str = "") -> Dict[str, Any]:
        dest = str(csv_path_override or "").strip()
        if not dest:
            if self._window is None:
                return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
            try:
                import webview
                dlg_type = getattr(webview, "FileDialog", None)
                open_const = dlg_type.OPEN if dlg_type is not None else webview.OPEN_DIALOG
                res = self._window.create_file_dialog(
                    open_const,
                    file_types=(_tr(self._lang, "CSV tabulka (*.csv)", "CSV spreadsheet (*.csv)"), _tr(self._lang, "Všechny soubory (*.*)", "All files (*.*)")),
                )
                if not res:
                    return {"ok": False, "cancelled": True}
                dest = res if isinstance(res, str) else res[0]
            except Exception as e:
                return {"ok": False, "error": str(e)}

        if not os.path.exists(dest):
            return {"ok": False, "error": _tr(self._lang, f"CSV soubor neexistuje: {dest}", f"CSV file does not exist: {dest}")}

        base_pts: List[Dict[str, Any]] = []
        base_map: Dict[str, float] = {}
        try:
            with open(dest, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f, delimiter=";")
                pid = 1
                for row in reader:
                    p = (row.get("path") or "").strip()
                    raw_avg = (row.get("avg_mb_s") or "").strip().replace(",", ".")
                    raw_gib = (row.get("cum_gib") or "0").strip().replace(",", ".")
                    if not p or not raw_avg:
                        continue
                    try:
                        avg_v = float(raw_avg)
                        gib_v = float(raw_gib)
                        if not (math.isfinite(avg_v) and math.isfinite(gib_v)):
                            continue
                    except ValueError:
                        continue
                    key = os.path.normcase(p)
                    base_map[key] = avg_v
                    base_pts.append({"id": pid, "cum_gib": gib_v, "avg": avg_v, "p5": None, "status": "ok", "path": p})
                    pid += 1
        except (OSError, UnicodeDecodeError, csv.Error) as e:
            return {"ok": False, "error": str(e)}

        if not base_pts:
            return {"ok": False, "error": _tr(self._lang, "Vybraný CSV neobsahuje žádné platné řádky s avg_mb_s.", "Selected CSV contains no valid rows with avg_mb_s.")}

        if len(base_pts) > MAX_GRAPH_POINTS:
            base_pts = decimate_points_preserve_dips(base_pts, MAX_GRAPH_POINTS // 2)

        with self._lock:
            cur_pts = [dict(p) for p in self._graph_points]

        deltas: List[float] = []
        sum_base = 0.0
        sum_cur = 0.0
        improved = 0
        regressed = 0
        for cp in cur_pts:
            c_avg = cp.get("avg")
            if c_avg is None:
                continue
            b_avg = base_map.get(os.path.normcase(str(cp.get("path", ""))))
            if b_avg is None or b_avg <= 0:
                continue
            sum_base += b_avg
            sum_cur += float(c_avg)
            d = float(c_avg) - b_avg
            deltas.append(d)
            if d > 25.0:
                improved += 1
            elif d < -25.0:
                regressed += 1

        matched = len(deltas)
        mean_b = round(sum_base / matched, 0) if matched else None
        mean_c = round(sum_cur / matched, 0) if matched else None
        mean_d = round((sum_cur - sum_base) / matched, 0) if matched else None
        mean_pct = round(((sum_cur - sum_base) / sum_base) * 100.0, 1) if matched and sum_base > 0 else None

        return {
            "ok": True,
            "file_name": os.path.basename(dest),
            "total_base_rows": len(base_map),
            "points": base_pts,
            "matched": matched,
            "mean_base_avg": mean_b,
            "mean_cur_avg": mean_c,
            "mean_delta_mb": mean_d,
            "mean_delta_pct": mean_pct,
            "improved": improved,
            "regressed": regressed,
        }

    def save_layout(self, expanded):
        allowed = ("measure", "refresh", "protect", "exclude", "extra", "groups")
        if not isinstance(expanded, list):
            return False
        with self._lock:
            self._config_data["layout11"] = {"open": [k for k in allowed if k in expanded]}
            self._save_config_file_locked()
        return True

    def set_ui_mode(self, mode: str) -> Dict[str, Any]:
        m = "ez" if str(mode or "").strip().lower() == "ez" else "advanced"
        with self._lock:
            self._ui_mode = m
            self._config_data["ui_mode"] = m
            self._save_config_file_locked()
        return {"ok": True, "ui_mode": m}

    def set_theme(self, theme: str) -> Dict[str, Any]:
        t = "light" if theme == "light" else "dark"
        with self._lock:
            self._theme = t
            self._config_data["theme"] = t
            self._save_config_file_locked()
        threading.Thread(
            target=apply_win11_frame_theme, args=(self._win_title, t, False), daemon=True
        ).start()
        return {"ok": True, "theme": t}

    def copy_to_clipboard(self, text: str) -> Dict[str, Any]:
        """Native Win32 Unicode clipboard write (works on opaque WebView2 about:blank origin)."""
        if os.name != "nt" or user32 is None or kernel32 is None:
            return {"ok": False, "error": _tr(self._lang, "Schránka je podporována jen ve Windows.", "Clipboard is only supported on Windows.")}
        payload = str(text or "").encode("utf-16-le", errors="replace") + b"\x00\x00"
        CF_UNICODETEXT = 13
        GMEM_MOVEABLE = 0x0002
        opened = False
        for _ in range(5):
            if user32.OpenClipboard(None):
                opened = True
                break
            time.sleep(0.03)
        if not opened:
            return {"ok": False, "error": _tr(self._lang, "Schránka je dočasně obsazena jinou aplikací.", "Clipboard is temporarily locked by another app.")}
        h_mem = None
        try:
            if not user32.EmptyClipboard():
                return {"ok": False, "error": _tr(self._lang, "Nepodařilo se vyprázdnit schránku.", "Failed to empty clipboard.")}
            h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(payload))
            if not h_mem:
                return {"ok": False, "error": _tr(self._lang, "Nedostatek paměti pro schránku.", "Out of memory for clipboard.")}
            ptr = kernel32.GlobalLock(h_mem)
            if not ptr:
                kernel32.GlobalFree(h_mem)
                h_mem = None
                return {"ok": False, "error": _tr(self._lang, "Nelze uzamknout paměť schránky.", "Failed to lock clipboard memory.")}
            try:
                ctypes.memmove(ptr, payload, len(payload))
            finally:
                kernel32.GlobalUnlock(h_mem)
            if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
                kernel32.GlobalFree(h_mem)
                h_mem = None
                return {"ok": False, "error": _tr(self._lang, "Zápis do schránky selhal.", "Failed to set clipboard data.")}
            h_mem = None  # ownership transferred to OS
            return {"ok": True}
        except Exception as e:
            if h_mem:
                kernel32.GlobalFree(h_mem)
            return {"ok": False, "error": str(e)}
        finally:
            user32.CloseClipboard()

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
            for d in drives:
                if d["drive"].upper() == target_root:
                    active = d
                    break
        if active is None and drives:
            active = drives[0]
        return {"drives": drives, "active": active}

    def browse_folder(self, current_path: str) -> Optional[str]:
        if self._window is None:
            return None
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            folder_const = dlg_type.FOLDER if dlg_type is not None else webview.FOLDER_DIALOG
            init_dir = current_path if (current_path and os.path.exists(current_path)) else "C:\\"
            res = self._window.create_file_dialog(folder_const, directory=init_dir)
            if res and len(res) > 0:
                return os.path.normpath(res if isinstance(res, str) else res[0])
        except Exception:
            pass
        return None

    def open_app_folder(self) -> Dict[str, Any]:
        try:
            os.startfile(self._data_dir)
            return {"ok": True}
        except OSError as e:
            return {"ok": False, "error": str(e)}

    def _allow_without_point113(self):
        token=os.urandom(16).hex()
        with self._lock:
            self._point_question=token
            self._point_answer=None
        deadline=time.monotonic()+300
        try:
            while not self._stop_event.wait(.2) and time.monotonic()<deadline:
                with self._lock:
                    if self._closing:return False
                    if self._point_answer is not None:return self._point_answer
            return False
        finally:
            with self._lock:self._point_question=None

    def point_decision(self,token,proceed):
        with self._lock:
            if not token or token!=getattr(self,'_point_question',None) or self._point_answer is not None:return False
            self._point_answer=proceed is True
            return True

    def protection_target(self,target):
        try:
            if not os.path.isdir(target):raise ValueError('Target')
            vol=resolve_volume_info(os.path.abspath(target))
            info=self._ez_volume_info(vol)
            letter=get_local_drive_letter(vol.get('real_root') or target)
            sample=x_smart(letter)
            return dict(info,admin=self._admin_mode,health=wear113(sample),critical=x_health(sample))
        except Exception:return dict(error='Windows / SMART')

    def windows_check(self,mode='info',deep=False):
        if mode not in ('info','check','properties','restore'):return dict(error='Mode')
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return dict(error='Busy')
            if mode in ('properties','restore') and self._opt20['diagnostic']:return dict(error='Diagnostics only')
            if not self._admin_mode:return dict(error=_tr(self._lang,'Spusť jako správce.','Run as administrator.'))
            self._starting=True
        try:
            if mode in ('properties','restore'):
                name='SystemPropertiesProtection.exe' if mode=='properties' else 'rstrui.exe'
                root=system32_113()
                subprocess.Popen([os.path.join(root,name)],cwd=root)
                return dict(opened=True)
            out={}
            if mode=='check':
                checks113(dict(deep=deep is True),lambda k:None,out)
            else:
                meta=safe113(info113)
                if isinstance(meta,dict):out.update(meta)
                else:out['points']=None
            out['WinRE']=safe113(re113)
            return out
        except Exception as exc:return dict(error=str(exc))
        finally:
            with self._lock:self._starting=False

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
        windows = resolve_volume_info(os.environ.get('SystemRoot', 'C:\\Windows'))
        guid = str(volume.get('vol_guid') or '').upper()
        system_guid = str(windows.get('vol_guid') or '').upper()
        if not guid or not system_guid:
            return {'error': _tr(self._lang,'EZ nedokáže určit svazek. Zkontroluj cíl v Pro.',
                                 'EZ cannot identify this volume. Check the target in Pro.')}
        return {'system': guid == system_guid, 'guid': guid, 'root': volume.get('real_root','')}

    def toggle_pause(self,lba_only=False) -> Dict[str, Any]:
        with self._lock:
            if lba_only and self._job_kind!=("sample" if lba_only=="sample" else "lba"):return dict(ok=False)
            if not self._running or self._job_kind == "trim":
                return {"ok": False, "paused": False}
            if self._pause_event.is_set():
                self._pause_event.clear()
                if self._pause_started_at is not None:
                    self._paused_accum_s += max(0.0, time.perf_counter() - self._pause_started_at)
                    self._pause_started_at = None
                self._status = _tr(self._lang, "Pokračuji v operaci...", "Resuming operation...")
                paused_now = False
            else:
                self._pause_event.set()
                self._pause_started_at = time.perf_counter()
                self._status = _tr(self._lang, "Pozastaveno uživatelem...", "Paused by user...")
                paused_now = True
        if paused_now:
            self._emit_log(_tr(self._lang, "[PAUZA] Operace pozastavena (stiskni Pokračovat).\n", "[PAUSED] Operation paused (click Resume).\n"), "warn")
        else:
            self._emit_log(_tr(self._lang, "[POKRAČOVÁNÍ] Operace obnovena.\n", "[RESUMED] Operation resumed.\n"), "info")
        return {"ok": True, "paused": paused_now}

    def stop_job(self,lba_only=False) -> Dict[str, Any]:
        with self._lock:
            if lba_only and self._job_kind!=("sample" if lba_only=="sample" else "lba"):return dict(ok=False)
            if not self._running:
                return {"ok": False}
            if self._pause_started_at is not None:
                self._paused_accum_s += max(0.0, time.perf_counter() - self._pause_started_at)
                self._pause_started_at = None
            if self._job_kind == "trim":
                self._status = _tr(self._lang, "Zastavuji TRIM (čekám na odpověď systému)...", "Stopping TRIM (waiting for OS response)...")
            else:
                self._status = _tr(self._lang, "Zastavuji bezpečně po dokončení aktuální operace...", "Stopping safely after current operation...")
        self._stop_event.set()
        self._pause_event.clear()
        self._terminate_active_trim(force_kill=False)
        return {"ok": True}

    def run_trim(self, target_path: str) -> Dict[str, Any]:
        if self._opt20['diagnostic']:return {'ok':False,'error':_tr(self._lang,'Jen diagnostika','Diagnostics only')}
        with self._lock:
            if self._opt20['diagnostic']:return {'ok':False,'error':'Diagnostics only'}
            if self._running or self._starting or self._closing:
                return {"ok": False, "error": _tr(self._lang, "Jiná operace už běží.", "Another operation is already running.")}
            self._starting = True
        try:
            return self._run_trim_inner(target_path)
        finally:
            with self._lock:
                self._starting = False

    def _run_trim_inner(self, target_path: str) -> Dict[str, Any]:
        clean_t = str(target_path or "").strip()
        if re.match(r"^[A-Za-z]:$", clean_t):
            clean_t += "\\"
        vol_info = resolve_volume_info(clean_t) if clean_t else {}
        real_r_t = str(vol_info.get("real_root") or "")
        drive = get_local_drive_letter(real_r_t or clean_t) if clean_t else None
        if drive and real_r_t and os.path.normpath(real_r_t).rstrip("\\").upper() != drive.upper():
            drive = None
        if not drive or vol_info.get("drive_type") == 4:
            return {
                "ok": False,
                "error": _tr(self._lang, "TRIM (defrag /L) vyžaduje lokální oddíl s písmenem disku (např. C:\\, nikoli UNC cestu).", "TRIM (defrag /L) requires a local volume with a drive letter (e.g. C:\\, not a UNC path)."),
            }
        fs_t = (vol_info.get("fs_type") or "").upper()
        if fs_t and fs_t != "NTFS":
            return {
                "ok": False,
                "error": _tr(self._lang, f"TRIM (defrag /L) vyžaduje souborový systém NTFS (zjištěno {fs_t}).", f"TRIM (defrag /L) requires NTFS filesystem (detected {fs_t})."),
            }
        if not self._admin_mode:
            return {
                "ok": False,
                "error": _tr(self._lang, "Příkaz defrag /L vyžaduje spuštění programu jako Správce.", "defrag /L requires running the program as Administrator."),
            }
        phys_nums = vol_info.get("phys_nums") or ([get_physical_drive_number(drive + "\\")] if drive else [])
        phys_nums = [p for p in phys_nums if p is not None]
        phys_num = phys_nums[0] if phys_nums else None
        h_disk_mutex, lock_ok, _busy_p = acquire_physical_disk_mutexes(phys_nums)
        if not lock_ok:
            return {
                "ok": False,
                "error": _tr(self._lang, f"Na fyzickém disku Disk {phys_num} ({drive}\\) už běží jiná instance SSD Gentle Refresh.", f"Another SSD Gentle Refresh instance is already running on physical Disk {phys_num} ({drive}\\)."),
            }
        aborted_closing = False
        trim_start_err: Optional[BaseException] = None
        with self._lock:
            if self._closing:
                aborted_closing = True
            else:
                self._running = True
                self._active_disk_mutex = h_disk_mutex
                self._active_disk_phys = phys_num
                self._job_kind = "trim"
                self._status = _tr(self._lang, f"Spouštím TRIM na jednotce {drive}...", f"Starting TRIM on volume {drive}...")
                self._current_file = f"defrag {drive} /L /U /V"
                self._progress = self._empty_progress()
                self._progress["mode"] = "indeterminate"
                self._stop_event.clear()
                self._pause_event.clear()
                try:
                    t = threading.Thread(target=self._worker_trim, args=(drive,), daemon=True)
                    self._worker_thread = t
                    t.start()
                except BaseException as e_trim:
                    trim_start_err = e_trim
                    self._worker_thread = None
                    self._running = False
                    self._job_kind = ""
                    self._current_file = ""
                    self._active_disk_mutex = None
                    self._active_disk_phys = None
                    self._status = _tr(self._lang, f"Chyba spuštění TRIM: {e_trim}", f"Failed to start TRIM: {e_trim}")
        if aborted_closing:
            release_physical_disk_mutex(h_disk_mutex)
            return {"ok": False, "error": _tr(self._lang, "Aplikace se právě ukončuje.", "Application is shutting down.")}
        if trim_start_err is not None:
            release_physical_disk_mutex(h_disk_mutex)
            set_prevent_sleep(False)
            if not isinstance(trim_start_err, Exception):
                raise trim_start_err
            return {
                "ok": False,
                "error": _tr(
                    self._lang,
                    f"Nepodařilo se spustit vlákno TRIM: {trim_start_err}",
                    f"Failed to start TRIM thread: {trim_start_err}",
                ),
            }
        return {"ok": True, "drive": drive}

    def poll_state(self, last_graph_ver: int = -1) -> Dict[str, Any]:
        with self._lock:
            logs = self._pending_logs
            self._pending_logs = []
            send_graph = self._graph_ver != last_graph_ver
            summary = {
                "total_pts": self._stat_total_pts,
                "in_graph": len(self._graph_points),
                "min_avg": round(self._stat_avg_min, 0) if self._stat_avg_min is not None else None,
                "mean_avg": round(self._stat_avg_sum / self._stat_avg_cnt, 0) if self._stat_avg_cnt > 0 else None,
                "max_avg": round(self._stat_avg_max, 0) if self._stat_avg_max is not None else None,
                "min_p5": round(self._stat_p5_min, 0) if self._stat_p5_min is not None else None,
                "mean_after": round(self._stat_after_sum / self._stat_after_cnt, 0) if self._stat_after_cnt > 0 else None,
                "after_cnt": self._stat_after_cnt,
            }
            payload: Dict[str, Any] = {
                "running": self._running,
                "paused": self._pause_event.is_set(),
                "point_question":getattr(self,'_point_question',None),
                "job_kind": self._job_kind,
                "status": self._status,
                "current_file": self._current_file,
                "stats": dict(self._stats),
                "logs": logs,
                "graph_ver": self._graph_ver,
                "threshold": self._threshold,
                "target_label": self._target_label,
                "summary": summary,
                "csv_rows": self._csv_row_count,
                "dry_queue": self._dry_queue_summary_locked(),
                "dry_queue_ver": self._dry_queue_ver,
                "avg_only": self._avg_only,
                "progress": dict(self._progress),
            }
            if send_graph:
                payload["points"] = [dict(p) for p in self._graph_points]
        return payload

    def get_history(self, limit: int = 400) -> Dict[str, Any]:
        total = 0
        if not os.path.exists(self._log_path):
            return {"ok": True, "rows": [], "total": 0, "exists": False}
        try:
            lim = max(1, min(5000, int(limit)))
        except (ValueError, TypeError):
            lim = 400
        tail: "deque[Dict[str, Any]]" = deque(maxlen=lim)
        try:
            with open(self._log_path, "r", encoding="utf-8-sig") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                        if not isinstance(rec, dict):
                            continue
                        total += 1
                        tail.append(rec)
                    except (ValueError, TypeError):
                        continue
            rows = list(tail)
            rows.reverse()
            return {"ok": True, "rows": rows, "total": total, "exists": True}
        except OSError as e:
            return {"ok": False, "error": str(e), "rows": [], "total": 0, "exists": True}

    def delete_history(self) -> Dict[str, Any]:
        with self._lock:
            if self._running or self._starting:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze smazat historii.", "Cannot delete history while a job is running.")}
            if not os.path.exists(self._log_path):
                return {"ok": True, "message": _tr(self._lang, "Žádný .jsonl log neexistuje.", "No .jsonl log file exists.")}
            try:
                os.remove(self._log_path)
            except OSError as e:
                return {"ok": False, "error": str(e)}
        self._emit_log(_tr(self._lang, f"[LOG] Smazán soubor historie: {self._log_path}\n", f"[LOG] Deleted history file: {self._log_path}\n"), "warn")
        return {"ok": True, "message": _tr(self._lang, "Historie obnovy byla smazána.", "Refresh history deleted.")}

    def export_csv(self) -> Dict[str, Any]:
        with self._csv_lock:
            has_stream = os.path.exists(self._tmp_csv_path) and self._csv_row_count > 0
        if not has_stream:
            return {"ok": False, "error": _tr(self._lang, "Zatím nejsou k dispozici žádná naměřená data.", "No measurement data available yet.")}
        if self._window is None:
            return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            save_const = dlg_type.SAVE if dlg_type is not None else webview.SAVE_DIALOG
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            res = self._window.create_file_dialog(
                save_const,
                save_filename=f"ssd_mereni_{ts}.csv",
                file_types=(_tr(self._lang, "CSV tabulka (*.csv)", "CSV spreadsheet (*.csv)"), _tr(self._lang, "Všechny soubory (*.*)", "All files (*.*)")),
            )
            if not res:
                return {"ok": False, "cancelled": True}
            dest = res if isinstance(res, str) else res[0]
            if not dest.lower().endswith(".csv"):
                dest += ".csv"
            with self._csv_lock:
                if self._active_csv_file is not None:
                    try:
                        self._active_csv_file.flush()
                    except OSError:
                        pass
                shutil.copyfile(self._tmp_csv_path, dest)
            return {"ok": True, "path": dest}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def save_png_data(self, data_url: str) -> Dict[str, Any]:
        if not isinstance(data_url, str) or len(data_url) > 50 * 1024 * 1024 or not data_url.startswith("data:image/png;base64,"):
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        try:
            png_bytes = base64.b64decode(data_url.split(",", 1)[1], validate=True)
        except Exception:
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        if len(png_bytes) < 8 or png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        if self._window is None:
            return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            save_const = dlg_type.SAVE if dlg_type is not None else webview.SAVE_DIALOG
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            res = self._window.create_file_dialog(
                save_const,
                save_filename=f"ssd_graf_{ts}.png",
                file_types=(_tr(self._lang, "PNG obrázek (*.png)", "PNG image (*.png)"),),
            )
            if not res:
                return {"ok": False, "cancelled": True}
            dest = res if isinstance(res, str) else res[0]
            if not dest.lower().endswith(".png"):
                dest += ".png"
            with open(dest, "wb") as f:
                f.write(png_bytes)
            return {"ok": True, "path": dest}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # ---------------- Worker vlákna ----------------

    def _worker_trim(self, drive: str) -> None:
        self._emit_log("\n" + "=" * 86 + "\n", "header")
        lang = self._lang
        final_txt = ""
        rc: Optional[int] = None
        proc: Optional[subprocess.Popen] = None
        if self._stop_event.is_set() or self._closing:
            with self._lock:
                self._running = False
                self._job_kind = ""
                self._status = _tr(lang, "TRIM přerušen.", "TRIM cancelled.")
            self._release_active_disk_mutex()
            return
        sys_root = os.environ.get("SystemRoot", "C:\\Windows")
        defrag_exe = os.path.join(sys_root, "Sysnative", "defrag.exe")
        if not os.path.exists(defrag_exe):
            defrag_exe = os.path.join(sys_root, "System32", "defrag.exe")
        if not os.path.exists(defrag_exe):
            defrag_exe = shutil.which("defrag") or "defrag"
        self._emit_log(_tr(lang, f"Spouštím TRIM: {defrag_exe} {drive} /L /U /V\n", f"Running TRIM: {defrag_exe} {drive} /L /U /V\n"), "header")
        set_prevent_sleep(True)
        try:
            oem_cp_num = kernel32.GetOEMCP() if kernel32 is not None else 65001
            oem_cp = "utf-8" if oem_cp_num == 65001 else f"cp{oem_cp_num}"
            try:
                codecs.lookup(oem_cp)
            except LookupError:
                oem_cp = "utf-8"
            proc = subprocess.Popen(
                [defrag_exe, drive, "/L", "/U", "/V"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
            )
            with self._trim_lock:
                self._active_trim_proc = proc
            if self._stop_event.is_set():
                self._terminate_active_trim()
            assert proc.stdout is not None
            for raw_line in proc.stdout:
                line = raw_line.decode(oem_cp, errors="replace")
                self._emit_log(line, "info")
            rc = proc.wait()
            if self._stop_event.is_set():
                self._emit_log(_tr(lang, f"[TRIM PŘERUŠEN] defrag na {drive} byl ukončen uživatelem.\n", f"[TRIM CANCELLED] defrag on {drive} was terminated by user.\n"), "warn")
                final_txt = _tr(lang, f"TRIM na {drive} přerušen.", f"TRIM on {drive} cancelled.")
            elif rc == 0:
                self._emit_log(_tr(lang, f"[TRIM DOKONČEN] Jednotka {drive} byla úspěšně oříznuta.\n", f"[TRIM COMPLETE] Volume {drive} trimmed successfully.\n"), "ok")
                final_txt = _tr(lang, f"TRIM na {drive} dokončen.", f"TRIM on {drive} complete.")
            else:
                self._emit_log(_tr(lang, f"[TRIM CHYBA] defrag skončil s kódem {rc}.\n", f"[TRIM ERROR] defrag exited with code {rc}.\n"), "err")
                final_txt = _tr(lang, f"TRIM na {drive} skončil s chybou ({rc}).", f"TRIM on {drive} failed ({rc}).")
        except Exception as e:
            self._emit_log(_tr(lang, f"[TRIM CHYBA] {e}\n", f"[TRIM ERROR] {e}\n"), "err")
            final_txt = _tr(lang, f"Chyba TRIM: {e}", f"TRIM error: {e}")
        finally:
            if proc is not None:
                try:
                    if proc.poll() is None:
                        proc.terminate()
                        proc.wait(timeout=2.0)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
                try:
                    if proc.stdout is not None:
                        proc.stdout.close()
                except Exception:
                    pass
            with self._trim_lock:
                self._active_trim_proc = None
            set_prevent_sleep(False)
            self._release_active_disk_mutex()
            with self._lock:
                self._running = False
                self._job_kind = ""
                self._status = final_txt
                self._current_file = ""
                if (not self._stop_event.is_set()) and (('rc' in locals()) and rc == 0):
                    self._progress["mode"] = "done"
                    self._progress["pct"] = 100.0
                    self._progress["cur_phase"] = _tr(lang, "Dokončeno", "Done")
                else:
                    self._progress["mode"] = "done"
                    self._progress["pct"] = 0.0
                    self._progress["cur_phase"] = _tr(lang, "Přerušeno", "Stopped")
                self._progress["cur_file_pct"] = None
                self._progress["eta_s"] = None



# ======================================================================================
# Moderní Windows 11 Fluent WebView2 rozhraní (Dark / Light režim, 100 % offline)
# ======================================================================================


HTML_UI = r"""<!DOCTYPE html>
<html lang="cs" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SSD Gentle Refresh v13.0.1 WebView</title>
<style>
  :root {
    --font-ui: "Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, sans-serif;
    --font-mono: "Cascadia Code", "Consolas", ui-monospace, monospace;
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --accent: #38bdf8;
    --accent-strong: #0ea5e9;
    --accent-soft: rgba(56, 189, 248, 0.14);
    --green: #34d399;
    --green-soft: rgba(52, 211, 153, 0.14);
    --amber: #fbbf24;
    --amber-soft: rgba(251, 191, 36, 0.15);
    --red: #f87171;
    --red-strong: #ef4444;
    --red-soft: rgba(248, 113, 113, 0.16);
    --purple: #c084fc;
    --transition: 160ms cubic-bezier(.2,.8,.2,1);
  }

  html[data-theme="dark"] {
    --bg: #0c111b;
    --bg-grad: radial-gradient(circle at 12% 0%, rgba(56,189,248,0.10), transparent 42%),
               radial-gradient(circle at 92% 100%, rgba(52,211,153,0.07), transparent 40%),
               #0c111b;
    --surface: #131a27;
    --surface-2: #182132;
    --surface-hover: #1f2a40;
    --border: rgba(148, 163, 184, 0.14);
    --border-strong: rgba(148, 163, 184, 0.25);
    --text: #e6ecf5;
    --text-muted: #93a2b8;
    --text-dim: #66758c;
    --console-bg: #090d14;
    --plot-bg: #0e1420;
    --grid: #1e293b;
    --shadow: 0 12px 32px rgba(0, 0, 0, 0.36);
    --modal-bg: rgba(4, 7, 13, 0.72);
    --input-bg: #0f1623;
  }

  html[data-theme="light"] {
    --bg: #f3f6fb;
    --bg-grad: radial-gradient(circle at 10% 0%, rgba(14,165,233,0.09), transparent 45%),
               radial-gradient(circle at 90% 100%, rgba(16,185,129,0.07), transparent 42%),
               #f3f6fb;
    --surface: #ffffff;
    --surface-2: #f4f7fc;
    --surface-hover: #e9eff8;
    --border: rgba(15, 23, 42, 0.10);
    --border-strong: rgba(15, 23, 42, 0.18);
    --text: #141923;
    --text-muted: #526074;
    --text-dim: #7b889c;
    --console-bg: #f8fafd;
    --plot-bg: #fafcff;
    --grid: #e3e9f2;
    --shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
    --modal-bg: rgba(15, 23, 42, 0.35);
    --input-bg: #ffffff;
    --accent: #0284c7;
    --accent-strong: #0369a1;
    --accent-soft: rgba(2, 132, 199, 0.10);
    --green: #059669;
    --green-soft: rgba(5, 150, 105, 0.11);
    --amber: #d97706;
    --scope-warning: #894600;
    --amber-soft: rgba(217, 119, 6, 0.12);
    --red: #dc2626;
    --red-strong: #dc2626;
    --red-soft: rgba(220, 38, 38, 0.10);
    --purple: #7c3aed;
  }

  * { box-sizing: border-box; }
  html.theme-switching *, html.theme-switching *::before, html.theme-switching *::after { transition: none !important; }
  html, body {
    margin: 0; padding: 0; height: 100%; overflow: hidden;
    font-family: var(--font-ui); font-size: 13px; color: var(--text);
    background: var(--bg-grad);
    user-select: none;
  }

  ::-webkit-scrollbar { width: 8px; height: 8px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 99px; }
  ::-webkit-scrollbar-thumb:hover { background: var(--text-dim); }

  .app {
    display: flex; flex-direction: column; height: 100vh; padding: 7px 11px; gap: 6px;
  }

  /* Header */
  .topbar {
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px 12px;
    padding: 5px 12px; border-radius: var(--radius-md);
    background: var(--surface); border: 1px solid var(--border);
    box-shadow: var(--shadow);
  }
  .brand { display: flex; align-items: center; gap: 11px; }
  .brand-mark {
    width: 34px; height: 34px; border-radius: 10px;
    background: linear-gradient(135deg, #0ea5e9, #10b981);
    display: grid; place-items: center; color: #fff; font-weight: 700;
    box-shadow: 0 4px 14px rgba(14, 165, 233, 0.35);
    flex-shrink: 0;
  }
  .brand-title { font-size: 15px; font-weight: 700; letter-spacing: -0.01em; line-height: 1.15; }
  .brand-sub { font-size: 11px; color: var(--text-muted); margin-top: 1px; }
  .top-actions { display: flex; align-items: center; gap: 8px; }

  .badge {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 600;
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-muted);
  }
  .badge.ok { color: var(--green); background: var(--green-soft); border-color: rgba(52,211,153,0.28); }
  .badge.warn { color: var(--amber); background: var(--amber-soft); border-color: rgba(251,191,36,0.32); }
  .dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }

  /* Buttons */
  .btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    padding: 7px 13px; border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong); background: var(--surface-2);
    color: var(--text); font-family: inherit; font-size: 12.5px; font-weight: 600;
    cursor: pointer; transition: all var(--transition); white-space: nowrap;
  }
  .btn:hover:not(:disabled) { background: var(--surface-hover); border-color: var(--accent); }
  .btn:active:not(:disabled) { transform: translateY(1px); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-sm { padding: 5px 10px; font-size: 11.5px; }
  .btn-primary {
    background: linear-gradient(135deg, #0284c7, #0ea5e9);
    color: #fff; border-color: transparent;
    box-shadow: 0 4px 14px rgba(14, 165, 233, 0.28);
  }
  .btn-primary:hover:not(:disabled) { filter: brightness(1.08); background: linear-gradient(135deg, #0284c7, #38bdf8); border-color: transparent; }
  .btn-danger { color: var(--red); border-color: rgba(248,113,113,0.32); background: var(--red-soft); }
  .btn-danger:hover:not(:disabled) { background: rgba(248,113,113,0.25); border-color: var(--red); }
  .btn-accent { color: var(--accent); border-color: rgba(56,189,248,0.32); background: var(--accent-soft); }
  .btn-icon { width: 34px; height: 32px; padding: 0; }
  .lang-switch {
    display: inline-flex; align-items: center; padding: 2px; gap: 2px;
    border-radius: var(--radius-sm); border: 1px solid var(--border-strong);
    background: var(--surface-2); height: 32px;
  }
  .lang-btn {
    border: none; background: transparent; color: var(--text-muted);
    font-family: var(--font-mono); font-size: 11px; font-weight: 700;
    padding: 0 7px; height: 26px; border-radius: 5px; cursor: pointer;
    line-height: 1; transition: background var(--transition), color var(--transition);
  }
  .lang-btn:hover { color: var(--text); }
  .lang-btn.active { background: var(--accent-soft); color: var(--accent); }
  body.ui-ez .adv-only { display: none !important; }
  .ez-only { display: none; }
  body.ui-ez .ez-only { display: block; }
  body.ui-ez .num-grid { grid-template-columns: 1fr; }
  .ez-summary-box {
    padding: 8px 10px; border-radius: var(--radius-sm);
    background: var(--surface-2); border: 1px solid var(--border);
    font-size: 10.5px; line-height: 1.42; color: var(--text-muted);
  }
  .ez-summary-title {
    font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;
    color: var(--green); margin-bottom: 4px;
  }
  .ez-summary-list { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 5px; }
  .ez-pill {
    font-family: var(--font-mono); font-size: 9.5px; font-weight: 600;
    padding: 1.5px 6px; border-radius: 99px;
    background: var(--green-soft); color: var(--green); border: 1px solid rgba(52,211,153,0.25);
  }
  .drive-tip {
    position: fixed; z-index: 40; pointer-events: none; display: none;
    min-width: 260px; max-width: min(360px, calc(100vw - 20px)); max-height: calc(100vh - 20px); overflow: auto; padding: 10px 12px;
    border-radius: var(--radius-md); background: var(--surface);
    border: 1px solid var(--border-strong); box-shadow: 0 14px 36px rgba(0,0,0,0.42);
    font-size: 11px; color: var(--text); line-height: 1.38;
  }
  .drive-tip.open { display: block; }
  .dt-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
  .dt-title { font-weight: 700; font-size: 12px; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .dt-grid { display: grid; grid-template-columns: auto 1fr; gap: 2.5px 12px; font-size: 10.5px; }
  .dt-k { color: var(--text-dim); white-space: nowrap; }
  .dt-v { color: var(--text); font-family: var(--font-mono); text-align: right; white-space: nowrap; }
  .dt-v.good { color: var(--green); font-weight: 700; }
  .dt-v.warn { color: var(--amber); font-weight: 700; }
  .dt-v.bad { color: var(--red); font-weight: 700; }
  .dt-sep { height: 1px; background: var(--border); margin: 6px 0; }
  .dt-sec { font-size: 9.5px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: var(--accent); margin-bottom: 3px; }
  .dt-warn { margin-top: 5px; padding: 3px 6px; border-radius: 6px; background: var(--red-soft); color: var(--red); font-size: 10px; font-weight: 700; }

  /* Drive strip */
  .drives-strip {
    display: flex; gap: 8px; overflow-x: auto; padding-bottom: 2px; flex-shrink: 0;
  }
  .drive-card {
    flex: 1 0 235px; max-width: 380px;
    padding: 5px 10px; border-radius: var(--radius-md);
    background: var(--surface); border: 1px solid var(--border);
    cursor: pointer; transition: all var(--transition);
    display: flex; flex-direction: column; gap: 2px;
  }
  .drive-card:hover { background: var(--surface-hover); border-color: var(--border-strong); }
  .drive-card.active {
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent) inset, 0 6px 18px rgba(14,165,233,0.14);
  }
  .drive-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .drive-letter { font-weight: 700; font-size: 13px; display: flex; align-items: center; gap: 4px; flex-wrap: wrap; min-width: 0; overflow: hidden; }
  .drive-tag {
    font-size: 9px; font-weight: 700; padding: 1px 5px; border-radius: 99px;
    background: var(--accent-soft); color: var(--accent); letter-spacing: 0.02em; white-space: nowrap;
  }
  .drive-tag.bus { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
  .drive-tag.fmt4kn { background: rgba(167,139,250,0.16); color: var(--purple); }
  .drive-tag.fmt512 { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
  .drive-tag.gen5 { background: var(--accent-soft); color: var(--accent); }
  .drive-tag.gen4 { background: var(--green-soft); color: var(--green); }
  .drive-tag.gen3 { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
  .drive-tag.hdd { background: var(--amber-soft); color: var(--amber); border: 1px solid rgba(251,191,36,0.35); }
  .drive-tag.warn { background: var(--amber-soft); color: var(--amber); }
  .drive-temp-wrap { display: flex; align-items: center; gap: 4px; flex-shrink: 0; }
  .drive-temp-sub { font-family: var(--font-mono); font-size: 9.5px; color: var(--text-dim); }
  .drive-temp {
    font-family: var(--font-mono); font-size: 11px; font-weight: 700;
    padding: 2px 7px; border-radius: 99px; background: var(--surface-2); color: var(--text-muted); white-space: nowrap;
  }
  .drive-temp.cool { color: var(--green); background: var(--green-soft); }
  .drive-temp.warm { color: var(--amber); background: var(--amber-soft); }
  .drive-temp.hot { color: var(--red); background: var(--red-soft); }
  .drive-model { font-size: 10.5px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .drive-model-name { overflow: hidden; text-overflow: ellipsis; min-width: 0; }
  .drive-model-right { display: flex; align-items: center; gap: 5px; flex-shrink: 0; }
  .drive-health {
    display: inline-flex; align-items: center; gap: 3px;
    font-family: var(--font-mono); font-size: 9.6px; font-weight: 700;
    padding: 0.5px 5px; border-radius: 99px; line-height: 1.35;
    background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border);
  }
  .drive-health svg { width: 9px; height: 9px; flex-shrink: 0; }
  .drive-health.good { color: var(--green); background: var(--green-soft); border-color: rgba(52,211,153,0.28); }
  .drive-health.warn { color: var(--amber); background: var(--amber-soft); border-color: rgba(251,191,36,0.34); }
  .drive-health.bad { color: var(--red); background: var(--red-soft); border-color: rgba(248,113,113,0.38); }
  .drive-phys { color: var(--text-dim); font-family: var(--font-mono); font-size: 9.8px; flex-shrink: 0; }
  .bar { height: 5px; border-radius: 99px; background: var(--surface-2); overflow: hidden; }
  .bar > span { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, var(--accent), var(--green)); transition: width 300ms ease; }
  .drive-cap { display: flex; justify-content: space-between; font-size: 10.5px; color: var(--text-dim); font-family: var(--font-mono); }

  /* Main layout */
  .workspace {
    flex: 1; min-height: 0; display: grid; grid-template-columns: 348px 1fr; gap: 10px;
  }
  .panel {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-md); box-shadow: var(--shadow);
    display: flex; flex-direction: column; min-height: 0; overflow: hidden;
  }

  /* Left Config Sidebar */
  .sidebar-scroll {
    flex: 1; overflow-y: auto; padding: 5px 10px; display: flex; flex-direction: column; gap: 3.5px;
  }
  .mini-link {
    background: none; border: none; padding: 0; color: var(--accent); font: inherit;
    font-size: 9.5px; font-weight: 700; cursor: pointer; text-decoration: underline;
  }
  .mini-link:hover:not(:disabled) { filter: brightness(1.18); }
  .mini-link:disabled { opacity: 0.45; cursor: not-allowed; }
  .inline-temp {
    width: 44px; padding: 1px 4px; border-radius: 5px;
    border: 1px solid var(--border-strong); background: var(--input-bg);
    color: var(--text); font-family: var(--font-mono); font-size: 10.5px; text-align: center;
  }
  .toggle-row.thermal-off .inline-temp { opacity: 0.45; }
  .prof-bar { display: flex; gap: 4px; align-items: center; margin-top: 3px; }
  .prof-bar .select { padding: 2px 6px; font-size: 11px; }
  .prof-mini-btn {
    padding: 2px 6px; border-radius: 5px; border: 1px solid var(--border-strong);
    background: var(--surface-2); color: var(--text-muted); font-size: 10.5px; font-weight: 700;
    cursor: pointer; white-space: nowrap;
  }
  .prof-mini-btn:hover:not(:disabled) { border-color: var(--accent); color: var(--text); }
  .prof-mini-btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .compare-line {
    display: none; padding: 4px 12px; background: rgba(167,139,250,0.12);
    border-bottom: 1px solid var(--border); font-family: var(--font-mono); font-size: 10.5px;
    color: var(--purple); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex-shrink: 0;
  }
  .compare-line.visible { display: block; }
  .queue-link { color: var(--text); cursor: pointer; }
  .queue-link:hover { color: var(--accent); text-decoration: underline; }
  .sec-title {
    font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
    color: var(--text-dim); margin-bottom: 2px; display: flex; align-items: center; justify-content: space-between;
  }
  .row-inline { display: flex; gap: 6px; align-items: center; }
  .input, .select {
    width: 100%; padding: 4px 8px; border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong); background: var(--input-bg);
    color: var(--text); font-family: inherit; font-size: 12px;
    outline: none; transition: border-color var(--transition);
  }
  .input:focus, .select:focus { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-soft); }
  .input:disabled, .select:disabled { opacity: 0.5; }
  .input-mono { font-family: var(--font-mono); }

  /* Segmented control */
  .segmented {
    display: grid; grid-template-columns: 1fr 1fr; padding: 2px;
    border-radius: var(--radius-sm); background: var(--input-bg);
    border: 1px solid var(--border);
  }
  .seg-btn {
    border: none; background: transparent; color: var(--text-muted);
    padding: 4px 7px; border-radius: 6px; font-family: inherit; font-size: 11.5px; font-weight: 600;
    cursor: pointer; transition: none;
  }
  .seg-btn.active { background: var(--accent-soft); color: var(--accent); box-shadow: 0 1px 4px rgba(0,0,0,0.12); }
  .seg-btn.apply.active { background: var(--amber-soft); color: var(--amber); }
  .seg-btn:disabled { opacity: 0.38; cursor: not-allowed; filter: grayscale(0.4); }

  /* DRY-RUN queue card */
  .queue-card {
    display: none; align-items: center; justify-content: space-between; gap: 5px;
    margin-top: 4px; padding: 3px 6px; border-radius: var(--radius-sm);
    background: var(--amber-soft); border: 1px solid rgba(251,191,36,0.34);
  }
  .queue-card.visible { display: flex; }
  .queue-card.armed { border-color: var(--amber); box-shadow: 0 0 0 1px rgba(251,191,36,0.25) inset; }
  .queue-main { display: flex; align-items: center; gap: 6px; min-width: 0; flex: 1; cursor: pointer; }
  .queue-main input { accent-color: var(--amber); cursor: pointer; flex-shrink: 0; margin: 0; }
  .queue-info { min-width: 0; flex: 1; line-height: 1.18; }
  .queue-title { font-size: 10.5px; font-weight: 700; color: var(--amber); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .queue-sub { font-size: 9.5px; color: var(--text-muted); font-family: var(--font-mono); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .queue-clear {
    width: 20px; height: 20px; border-radius: 5px; border: 1px solid transparent;
    background: transparent; color: var(--text-muted); font-size: 13px; line-height: 1;
    cursor: pointer; flex-shrink: 0; display: inline-flex; align-items: center; justify-content: center;
  }
  .queue-clear:hover:not(:disabled) { background: var(--red-soft); color: var(--red); border-color: rgba(248,113,113,0.35); }
  .queue-clear:disabled { opacity: 0.4; cursor: not-allowed; }

  /* Presets */
  .preset-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; }
  .preset-chip {
    padding: 4px 4px; border-radius: 7px; border: 1px solid var(--border);
    background: var(--surface-2); color: var(--text-muted);
    font-family: inherit; font-size: 11px; font-weight: 600; cursor: pointer;
    transition: all var(--transition); text-align: center;
  }
  .preset-chip:hover:not(:disabled) { border-color: var(--accent); color: var(--text); background: var(--surface-hover); }
  .preset-chip:disabled { opacity: 0.45; cursor: not-allowed; }

  /* Numeric grid */
  .num-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 5px 7px; }
  .field label { display: flex; justify-content: space-between; font-size: 10.5px; color: var(--text-muted); margin-bottom: 2px; font-weight: 600; }
  .p5-hint { color: var(--accent); font-family: var(--font-mono); font-size: 10px; }

  /* Toggle switches */
  .toggles { display: flex; flex-direction: column; gap: 2px; }
  .sidebar-scroll > * { min-width:0; flex-shrink:0; }
  .toggles .toggle-row { min-width:0; }
  .toggles .toggle-text { min-width:0; overflow-wrap:anywhere; }
  #groupDetails { margin:0 0 2px 6px; border-left:2px solid var(--border); padding-left:6px; }
  #groupDetails summary { cursor:pointer; padding:4px; font-size:11px; color:var(--accent); }
  #groupCount { float:right; }
  #groupDetails p { margin:4px; line-height:1.35; }
  .switch input:indeterminate + .slider {background:var(--accent-strong);}
  .switch input:indeterminate + .slider::before {transform:translateX(7px);}

  .toggle-row {
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
    padding: 2px 7px; border-radius: var(--radius-sm);
    background: var(--surface-2); border: 1px solid transparent;
    cursor: pointer; transition: all var(--transition);
  }
  .toggle-row:hover { border-color: var(--border-strong); background: var(--surface-hover); }
  .toggle-text { font-size: 11px; font-weight: 500; line-height: 1.15; }
  .toggle-sub { font-size: 10px; color: var(--text-dim); margin-top: 1px; }
  .switch { position: relative; width: 32px; height: 17px; flex-shrink: 0; }
  .switch input { opacity: 0; width: 0; height: 0; }
  .slider {
    position: absolute; inset: 0; border-radius: 99px;
    background: var(--border-strong); transition: all var(--transition);
  }
  .slider::before {
    content: ""; position: absolute; width: 11px; height: 11px; left: 3px; top: 3px;
    border-radius: 50%; background: #fff; transition: transform var(--transition);
    box-shadow: 0 1px 3px rgba(0,0,0,0.3);
  }
  .switch input:checked + .slider { background: var(--accent-strong); }
  .switch input:checked + .slider::before { transform: translateX(15px); }
  .method-choices {display:flex;gap:5px;margin:4px 0}
  .method-choices button {flex:1;padding:3px 4px;min-height:23px}
  .method-choices button[aria-pressed=true] {border-color:var(--accent);color:var(--accent);background:var(--surface-2)}
  #methodNotice {font-size:11px;color:var(--text-muted);line-height:1.35}
  .switch input:disabled:checked + .slider {opacity:.85}
  .switch input:disabled + .slider {cursor:not-allowed}
  .switch input:disabled + .slider { opacity: 0.45; }

  /* Info hint bar */
  .hint-box {
    padding: 3px 7px; border-radius: var(--radius-sm);
    background: var(--accent-soft); border: 1px solid rgba(56,189,248,0.22);
    color: var(--text); font-size: 9.5px; line-height: 1.22; min-height: 24px;
  }

  /* Sidebar footer actions */
  .sidebar-footer {
    padding: 6px 10px; border-top: 1px solid var(--border);
    background: var(--surface-2); display: flex; flex-direction: column; gap: 4px;
  }
  #btnStart.full4wide{grid-column:1/-1;min-width:0;white-space:normal;padding:5px}
  .action-main:has(.full4wide){grid-template-columns:1fr 1fr}
  .action-main { display: grid; grid-template-columns: 1fr auto auto; gap: 6px; }
  .action-sec { display: grid; grid-template-columns: 1fr auto; gap: 6px; }

  /* Right Main Area */
  .right-col { display: flex; flex-direction: column; gap: 10px; min-height: 0; }

  /* KPI Strip + Progress */
  .kpi-panel { padding: 9px 12px; display: flex; flex-direction: column; gap: 6px; flex-shrink: 0; }
  .kpi-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; }
  .kpi {
    padding: 7px 10px; border-radius: var(--radius-sm);
    background: var(--surface-2); border: 1px solid var(--border);
    min-width: 0;
  }
  .kpi-lbl { font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-dim); font-weight: 700; }
  .kpi-val { font-size: 15px; font-weight: 700; font-family: var(--font-mono); margin-top: 1px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .kpi-sub { font-size: 10.5px; color: var(--text-muted); font-family: var(--font-mono); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .kpi.ok .kpi-val { color: var(--green); }
  .kpi.cold .kpi-val { color: var(--amber); }
  .kpi.err .kpi-val { color: var(--red); }
  .kpi.acc .kpi-val { color: var(--accent); }

  .status-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px; font-size: 11.5px; }
  .status-msg { font-weight: 600; white-space: nowrap; }
  .status-file { color: var(--text-dim); font-family: var(--font-mono); font-size: 11px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex: 1; text-align: right; }
  .prog-meta {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    font-family: var(--font-mono); font-size: 10.5px; color: var(--text-muted);
    min-height: 14px;
  }
  .prog-meta strong { color: var(--text); }
  .prog-pct { color: var(--accent); font-weight: 700; }
  .prog-tbw.warn { color: var(--amber); font-weight: 700; }
  .prog-tbw.hot { color: var(--red); font-weight: 700; }
  .prog-track { height: 8px; border-radius: 99px; background: var(--surface-2); overflow: hidden; position: relative; border: 1px solid var(--border); }
  .prog-bar { height: 100%; width: 0%; border-radius: 99px; background: linear-gradient(90deg, var(--accent), var(--green)); transition: width 180ms ease; }
  .prog-track.indeterminate .prog-bar {
    position: absolute; width: 32%;
    animation: slideInd 1.35s infinite ease-in-out;
  }
  .tbw-track { height: 3px; border-radius: 99px; background: var(--surface-2); overflow: hidden; display: none; }
  .tbw-track.visible { display: block; }
  .tbw-bar { height: 100%; width: 0%; border-radius: 99px; background: var(--amber); transition: width 220ms ease; }
  .tbw-bar.hot { background: var(--red); }
  @keyframes slideInd {
    0% { left: -34%; }
    100% { left: 102%; }
  }

  /* Tabs */
  .tab-header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 6px 10px; border-bottom: 1px solid var(--border);
    background: var(--surface-2); gap: 8px; flex-shrink: 0;
  }
  .tabs { display: flex; gap: 4px; flex-wrap: wrap; }
  .tab-btn {
    border: none; background: transparent; color: var(--text-muted);
    padding: 6px 10px; border-radius: 7px; font-family: inherit; font-size: 12px; font-weight: 600; white-space: nowrap;
    cursor: pointer; transition: all var(--transition);
  }
  .tab-btn:hover { background: var(--surface-hover); color: var(--text); }
  .tab-btn.active { background: var(--surface); color: var(--accent); box-shadow: 0 1px 4px rgba(0,0,0,0.16); border: 1px solid var(--border); }

  .tab-body { flex: 1; min-height: 0; display: none; flex-direction: column; overflow: hidden; }
  .tab-body.active { display: flex; }

  /* Graph Tab */
  .graph-toolbar {
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px;
    padding: 7px 10px; border-bottom: 1px solid var(--border); font-size: 11.5px;
  }
  .graph-controls { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .chk-pill { display: inline-flex; align-items: center; gap: 5px; cursor: pointer; color: var(--text-muted); font-weight: 500; }
  .chk-pill input { accent-color: var(--accent-strong); cursor: pointer; }
  .summary-line {
    padding: 5px 12px; background: var(--input-bg); border-bottom: 1px solid var(--border);
    font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex-shrink: 0;
  }
  .canvas-wrap { flex: 1; min-height: 0; position: relative; padding: 6px; background: var(--plot-bg); }
  #speedCanvas { width: 100%; height: 100%; display: block; cursor: crosshair; }

  .chart-tip {
    position: absolute; pointer-events: none; display: none; z-index: 20;
    background: var(--surface); border: 1px solid var(--accent);
    border-radius: 9px; padding: 8px 10px; box-shadow: var(--shadow);
    font-size: 11px; font-family: var(--font-mono); max-width: 440px; line-height: 1.45;
  }
  .chart-tip-path { font-weight: 700; color: var(--text); word-break: break-all; margin-bottom: 2px; }

  /* Console Tab */
  .console-toolbar {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 6px 10px; border-bottom: 1px solid var(--border);
  }
  .filter-pills { display: flex; gap: 4px; }
  .pill {
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-muted);
    padding: 4px 9px; border-radius: 99px; font-size: 11px; font-weight: 600; cursor: pointer;
    font-family: inherit;
  }
  .pill.active { background: var(--accent-soft); color: var(--accent); border-color: rgba(56,189,248,0.35); }
  .console-box {
    flex: 1; overflow: auto; padding: 8px 12px;
    background: var(--console-bg); font-family: var(--font-mono); font-size: 11.5px;
    line-height: 1.48; user-select: text;
  }
  .log-line { white-space: pre-wrap; word-break: break-word; }
  .log-header { color: var(--accent); font-weight: 600; }
  .log-ok { color: var(--green); }
  .log-move { color: var(--purple); }
  .log-cold { color: var(--amber); }
  .log-jitter { color: #38bdf8; }
  .log-warn { color: #f59e0b; }
  .log-err { color: var(--red); font-weight: 600; }
  .log-info { color: var(--text); opacity: 0.88; }

  /* History Tab */
  .hist-toolbar {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 7px 10px; border-bottom: 1px solid var(--border);
  }
  .table-wrap { flex: 1; overflow: auto; user-select: text; }
  table { width: 100%; border-collapse: collapse; font-size: 11.5px; }
  th {
    position: sticky; top: 0; background: var(--surface-2); z-index: 2;
    text-align: left; padding: 7px 10px; font-size: 10.5px; text-transform: uppercase;
    letter-spacing: 0.04em; color: var(--text-dim); border-bottom: 1px solid var(--border);
  }
  td { padding: 6px 10px; border-bottom: 1px solid var(--border); vertical-align: middle; }
  tr:hover td { background: var(--surface-hover); }
  .mono { font-family: var(--font-mono); }
  .st-pill {
    display: inline-block; padding: 2px 7px; border-radius: 99px; font-size: 10px; font-weight: 700;
  }
  .st-ok { background: var(--green-soft); color: var(--green); }
  .st-warn { background: var(--amber-soft); color: var(--amber); }
  .st-err { background: var(--red-soft); color: var(--red); }

  /* Help Tab */
  .help-scroll { flex: 1; overflow-y: auto; padding: 14px 18px; line-height: 1.55; user-select: text; }
  .help-card {
    background: var(--surface-2); border: 1px solid var(--border);
    border-radius: var(--radius-md); padding: 12px 14px; margin-bottom: 10px;
  }
  .help-card h3 { margin: 0 0 6px 0; font-size: 13.5px; color: var(--accent); }
  .help-card p, .help-card li { margin: 4px 0; color: var(--text); font-size: 12.5px; }
  .help-card ul { margin: 4px 0 0 18px; padding: 0; }
  .help-note {
    background: var(--amber-soft); border: 1px solid rgba(251,191,36,0.35);
    border-radius: var(--radius-md); padding: 11px 14px; margin-bottom: 10px; font-size: 12px;
  }

  /* Modal & Toast */
  .modal-backdrop {
    position: fixed; inset: 0; background: var(--modal-bg); backdrop-filter: blur(4px);
    display: none; align-items: center; justify-content: center; z-index: 50;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    width: 470px; max-width: calc(100vw - 32px);
    background: var(--surface); border: 1px solid var(--border-strong);
    border-radius: var(--radius-lg); padding: 18px 20px; box-shadow: 0 24px 60px rgba(0,0,0,0.45);
  }
  .modal h2 { margin: 0 0 8px 0; font-size: 16px; }
  .modal-body { font-size: 12.5px; color: var(--text-muted); line-height: 1.5; white-space: pre-wrap; margin-bottom: 16px; max-height: 55vh; overflow: auto; }
  .modal-body.mono { font-family: var(--font-mono); font-size: 11px; background: var(--console-bg); border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 10px; }
  .modal-actions { display: flex; justify-content: flex-end; gap: 8px; }

  .toast {
    position: fixed; right: 18px; bottom: 18px; z-index: 60;
    padding: 10px 14px; border-radius: var(--radius-sm);
    background: var(--surface); border: 1px solid var(--border-strong);
    box-shadow: var(--shadow); font-size: 12px; font-weight: 600;
    opacity: 0; transform: translateY(8px); pointer-events: none; transition: all 180ms ease;
  }
  .toast.show { opacity: 1; transform: translateY(0); }

  .toast.ok { border-color: var(--green); color: var(--green); }
  .toast.err { border-color: var(--red); color: var(--red); }

  @media (max-width: 1120px) {
    .workspace { grid-template-columns: 315px 1fr; }
    .kpi-grid { grid-template-columns: repeat(3, 1fr); }
  }
  body.ui-ez :is(#drivesStrip,.num-grid,.action-sec,.hint-box,.tab-header,.console-toolbar,
    .kpi-grid,.tbw-track,#queueCard,.top-actions > :not(.ui-mode-switch),.tab-body:not(#tab-console)) {
    display:none !important;
  }
  body.ui-ez .workspace { display:flex; flex-direction:column; }
  body.ui-ez .workspace > aside {display:grid; grid-template-columns:1fr auto; align-items:center; padding:14px; gap:18px}
  body.ui-ez .sidebar-scroll {display:grid; grid-template-columns:minmax(230px,1fr) 250px; gap:4px 16px; padding:0}
  body.ui-ez .sidebar-scroll > div:nth-child(3) {display:none}
  body.ui-ez .sidebar-footer {border:0; padding:0; background:transparent}
  body.ui-ez .right-col { flex:1 }
  body.ui-ez #tab-console {display:flex;flex-direction:column;min-height:0;flex:1}
  body.ui-ez .console-box {padding:16px; font-size:12px; line-height:1.6}
  body.ui-ez .log-info, body.ui-ez .log-header, body.ui-ez .log-jitter {display:none}
  body.ui-ez #ezMethod {grid-column:1/-1;color:var(--text-muted);font-size:12px;margin-top:6px}
  body.ui-ez #ezStats {padding:10px 14px;font-weight:600;border-bottom:1px solid var(--border)}
  body.ui-ez #ezDrive {width:75px;flex:none}
  @media(max-width:980px){
    body.ui-ez .workspace > aside {grid-template-columns:1fr;gap:8px}
  }
  @media(max-width:600px){body.ui-ez .sidebar-scroll{grid-template-columns:1fr}}
#cal12{font-size:11px;color:var(--text-dim);margin:3px 0}
#cal12:empty{display:none}
.effect12{margin:10px 0;padding:13px;border:1px solid #6f92ac55;border-radius:10px;background:#4898ca09}
.score12,#paired12{display:grid;grid-template-columns:repeat(auto-fit,minmax(106px,1fr));gap:7px;margin:10px 0}
.score12>div{padding:9px;background:#6896bb17;border-radius:7px;font-size:12px}
.score12 b{display:block;font-size:16px;margin-top:6px;font-variant-numeric:tabular-nums}
.strip12{display:flex;height:7px;overflow:hidden;border-radius:8px;margin:9px 0}
#paired12{grid-template-columns:repeat(auto-fit,minmax(185px,1fr))}
#paired12 canvas{width:100%;display:block;cursor:crosshair;margin-top:6px}
.effect12 details{overflow:auto;max-height:250px}
#guide13,body.ui-ez .workspace{display:none!important}
body.ui-ez #guide13{display:block!important;overflow:auto;flex:1;min-height:0;padding:4px 1.5% 22px}
body.ui-ez .top-actions>:is(.lang-switch,#btnTheme,#btnRefreshDrives){display:flex!important}
body.ui-ez .top-actions{flex-wrap:wrap}
body.ui-ez #modeEz{width:auto;padding-inline:12px}
#guide13>div{max-width:1180px;margin:auto}
#guide13 .wSteps{display:flex;gap:6px;margin:6px 0 20px}
.wSteps button{display:flex;align-items:center;justify-content:center;gap:9px;flex:1;font:inherit;color:var(--text-muted);background:var(--surface);border:1px solid var(--border);border-radius:9px;padding:12px 4px;cursor:pointer}
.wSteps button:disabled{opacity:.64;cursor:default}
.wSteps button.now,.wDrive.now{color:var(--accent);border-color:var(--accent);background:var(--accent-soft)}
.wSteps b{border-radius:50%;border:1px solid;padding:3px;min-width:24px}
.wSteps .now b{background:var(--accent);color:var(--bg);border-color:transparent}
.wTitle{font-size:clamp(20px,2vw,27px);letter-spacing:-.6px;font-weight:700}
.wFlex{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.wSplit{display:grid;grid-template-columns:1.55fr 1fr;gap:16px;margin-top:16px}
.wCard,.wDrive{padding:18px;border:1px solid var(--border);background:var(--surface);border-radius:13px;min-width:0;line-height:1.5;overflow-wrap:anywhere}
.wCard h3{margin:0 0 10px;font-size:16px}
.wCard p,.wDesc{color:var(--text-muted);font-size:13px;line-height:1.55;margin:6px 0 13px}
.wDrives,.wStats{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:10px 0 18px}
.wDrive{cursor:pointer;padding:12px;text-align:left;color:var(--text);background:var(--surface-2);font:inherit}
.wDrive:hover,.wSteps button:enabled:hover{border-color:var(--accent)}
.wDrive b,.wStats b{font-size:19px;display:block;color:var(--text);margin-bottom:5px}
.wStats>div{background:var(--surface-2);color:var(--text-muted);padding:11px;border-radius:9px}
.wDrive small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:5px 0}
.wLine{height:5px;background:var(--border);border-radius:10px;overflow:hidden;margin:10px 0}
.wLine i{height:100%;display:block;background:var(--accent)}
.wNote{padding:13px 15px;border-radius:9px;background:var(--accent-soft);margin:12px 0;line-height:1.6}
.wAlert{background:var(--amber-soft);border-left:3px solid var(--amber)}
.wTools{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0}
#guide13 .btn{font-size:13px;min-height:34px;padding:7px 12px;white-space:normal}
#guide13 .btn-primary{padding:10px 18px}
#guide13 .wPath{user-select:text;font-family:Consolas,monospace;font-size:14px;overflow-wrap:anywhere;margin:12px 0}
.wLive{width:100%;height:182px;display:block}
.wTiles{display:grid;grid-template-columns:repeat(40,1fr);gap:3px;margin:13px 0}
.wTiles i{height:12px;border-radius:2px}
#guide13 .wLog{font:12px/1.6 Consolas,monospace;white-space:pre-wrap;max-height:140px;overflow:auto;user-select:text}
#guide13 label{display:block;margin:14px 0}
#guide13 .wCard .effect12{max-height:none;overflow:auto}
@media(max-width:900px){.wSplit{grid-template-columns:1fr}.wSteps button{flex-direction:column;font-size:11px;gap:4px}.wCard{padding:13px}}
.wExtras{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:12px}.wExtras button{background:var(--surface)}.wExtras strong{color:var(--accent);display:block;margin-bottom:6px}.wExtras span{color:var(--text-muted);line-height:1.45;font-size:12px}.wSteps button.now b{color:#fff;background:var(--accent-strong)}body.ui-ez .lang-switch.ui-mode-switch{flex:none}



body.ui-ez .top-actions>#holiday13{display:inline-flex!important}
#holiday13[aria-pressed=true]{color:#fff;background:#a12940;border-color:#e98591}
.festive13 .topbar{background:linear-gradient(112deg,#123d3c,#102437 65%,#402137);border-color:#957449}
.festive13 .brand-title{color:#fff}
.festive13 .brand-sub{color:#c4e6df}
.festive13 .brand-mark{background:linear-gradient(150deg,#d63347,#94203b);box-shadow:0 0 0 1px #eebf75;position:relative}
.festive13 .brand-mark:before{content:'';position:absolute;top:-3px;left:-2px;right:-2px;height:7px;background:white;border-radius:8px;transform:rotate(-5deg)}
.festive13 .brand-mark:after{content:'✦';position:absolute;right:-6px;top:-9px;color:#ffdc86;font-size:16px}
.festive13 .brand #verLabel{color:#ffdc86!important}
.festive13 .wTitle{display:flex;align-items:center;gap:14px}
.festive13 .wTitle:after{content:'';height:42px;flex:1;background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22237%22%20height%3D%2242%22%3E%3Cg%20transform%3D%22translate%2845%2026%29%20scale%280.4%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23578989%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%2878%2016%29%20scale%280.65%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%2324756b%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28101%2025%29%20scale%280.425%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%2357958b%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28138%2010%29%20scale%280.8%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23267568%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28165%2021%29%20scale%280.525%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%234e9187%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28204%203%29%20scale%280.975%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23146457%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28225%2026%29%20scale%280.4%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23468579%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Ccircle%20cx%3D%220%22%20cy%3D%224%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2253%22%20cy%3D%2221%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22106%22%20cy%3D%226%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22159%22%20cy%3D%2223%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22212%22%20cy%3D%228%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2230%22%20cy%3D%2225%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2283%22%20cy%3D%2210%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22136%22%20cy%3D%2227%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22189%22%20cy%3D%2212%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%227%22%20cy%3D%2229%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2260%22%20cy%3D%2214%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22113%22%20cy%3D%2231%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22166%22%20cy%3D%2216%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22219%22%20cy%3D%2233%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2237%22%20cy%3D%2218%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2290%22%20cy%3D%2235%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22143%22%20cy%3D%2220%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22196%22%20cy%3D%225%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2214%22%20cy%3D%2222%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2267%22%20cy%3D%227%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22120%22%20cy%3D%2224%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22173%22%20cy%3D%229%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22226%22%20cy%3D%2226%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2244%22%20cy%3D%2211%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2297%22%20cy%3D%2228%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3C/svg%3E") right bottom / auto 42px no-repeat}
.festive13 #guide13 .wCard{border-top:2px solid #cba564}
.festive13 .wSteps button.now{box-shadow:inset 0 -3px #d4ae68}
.festive13 #guide13{background:radial-gradient(ellipse at 87% 90%,#16846817,transparent 58%)}
#garland13{display:none;pointer-events:none}
.festive13 #garland13{display:block;position:relative;flex:1 1 0;min-width:0;height:32px;background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22126%22%20height%3D%2232%22%3E%3Cpath%20d%3D%22M0%203Q63%2030%20126%203%22%20stroke%3D%22%2371948b%22%20fill%3D%22none%22/%3E%3Cpath%20d%3D%22M10%207v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M35%2014v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M63%2016v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M91%2014v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M116%207v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3C/svg%3E") left top repeat-x}
/* Two five-bulb spans keep the alternating circuits aligned across seams. */
#garland13::before,#garland13::after{content:"";position:absolute;inset:0}
#garland13::before{background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22252%22%20height%3D%2232%22%3E%3Ccircle%20cx%3D%2210%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffb346%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2210%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffb346%22/%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%2222%22%20r%3D%228%22%20fill%3D%22%23ffe9a8%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2263%22%20cy%3D%2222%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffe9a8%22/%3E%3Ccircle%20cx%3D%22116%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffc361%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%22116%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffc361%22/%3E%3Cg%20transform%3D%22translate%28126%200%29%22%3E%3Ccircle%20cx%3D%2235%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%23ff7585%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2235%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ff7585%22/%3E%3Ccircle%20cx%3D%2291%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%236be8ca%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2291%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%236be8ca%22/%3E%3C/g%3E%3C/svg%3E") left top repeat-x}
#garland13::after{background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22252%22%20height%3D%2232%22%3E%3Ccircle%20cx%3D%2235%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%23ff7585%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2235%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ff7585%22/%3E%3Ccircle%20cx%3D%2291%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%236be8ca%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2291%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%236be8ca%22/%3E%3Cg%20transform%3D%22translate%28126%200%29%22%3E%3Ccircle%20cx%3D%2210%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffb346%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2210%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffb346%22/%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%2222%22%20r%3D%228%22%20fill%3D%22%23ffe9a8%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2263%22%20cy%3D%2222%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffe9a8%22/%3E%3Ccircle%20cx%3D%22116%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffc361%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%22116%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffc361%22/%3E%3C/g%3E%3C/svg%3E") left top repeat-x}
@keyframes bulbs13{0%,43%{opacity:1}50%,93%{opacity:.22}100%{opacity:1}}
@media(prefers-reduced-motion:no-preference){
 .festive13 #garland13::before,.festive13 #garland13::after{animation:bulbs13 1.6s ease-in-out infinite}
 .festive13 #garland13::after{animation-delay:-.8s}
}
@media(max-width:1050px){.festive13 #garland13,.festive13 .wTitle:after{display:none}}
</style>
</head>
<body>
<div class="app">
  <!-- Top Bar -->

  <header class="topbar">
    <div class="brand">
      <div class="brand-mark">
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 15h4"/><circle cx="16.5" cy="12" r="2"/>
        </svg>
      </div>
      <div>
        <div class="brand-title">SSD Gentle Refresh <span id="verLabel" style="color:var(--accent);font-weight:600;font-size:12.5px;">v13.0.1</span></div>
        <div id="brandSub" class="brand-sub" data-i18n="brandSub">Auditováno GPT-6.3 Astra</div>
      </div>
    </div>
    <div id="garland13" aria-hidden="true"></div><div class="top-actions">
<button class="btn btn-sm" id="resetDefaults" onclick="resetDefaults()" data-i18n="resetLabel">Výchozí</button>
<button class="btn btn-sm" id="updateNow11" onclick="updateNow11()">Aktualizace</button>
<button class="btn btn-sm" id="labBtn" onclick="labOpen()" style="color:var(--accent)">SSD Lab</button>
      <span id="adminBadge" class="badge"><span class="dot"></span><span id="adminBadgeText" data-i18n="checkingRights">Kontroluji práva...</span></span>
      <span id="privBadge" class="badge" style="display:none;"></span>
      <div class="lang-switch ui-mode-switch" role="group" aria-label="Mode">
        <button id="modeEz" class="lang-btn" onclick="setUiMode('ez')" data-i18n="modeEz" data-i18n-title="modeEzTitle" title="Jednoduchý režim">EZ</button>
        <button id="modeAdv" class="lang-btn active" onclick="setUiMode('advanced')" data-i18n="modeAdv" data-i18n-title="modeAdvTitle" title="Pokročilý režim">Pro</button>
      </div>
      <div class="lang-switch" role="group" aria-label="Language">
        <button id="langCs" class="lang-btn active" onclick="setLanguage('cs')" title="Čeština">CS</button>
        <button id="langEn" class="lang-btn" onclick="setLanguage('en')" title="English">EN</button>
      </div>
      <button type="button" class="btn btn-icon" id="holiday13" aria-pressed="false" onclick="holiday13Toggle()"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 2L5 10H8L3 16H7L2 20H22L17 16H21L16 10H19Z M12 20V23"/></svg></button>
      <button id="btnTheme"  class="btn btn-icon" data-i18n-title="themeTitle" title="Přepnout světlý / tmavý motiv" onclick="toggleTheme()"></button>
      <button id="btnDiag" class="btn btn-sm" data-i18n="btnDiag" data-i18n-title="btnDiagTitle" title="Diagnostika disků" onclick="openDiagnostics()">Diag</button>
      <button id="btnRefreshDrives" class="btn btn-sm" data-i18n="btnDrives" data-i18n-title="btnDrivesTitle" title="Obnovit teplotu a kapacitu disků" onclick="refreshDrives()">↻ Disky</button>
    </div>
  </header>

  <!-- Live NVMe Drive Cards -->
  <section id="drivesStrip" class="drives-strip"></section>

  <!-- Main Workspace -->
  <section id="guide13"></section>
  <div class="workspace">
    <!-- Left Sidebar: Controls -->
    <aside class="panel">
      <div class="sidebar-scroll">
        <div>
          <div class="sec-title"><span data-i18n="secTarget">Cílový disk / složka</span></div>
          <div class="row-inline">
            <select id="ezDrive" class="select ez-only" aria-label="Disk" onchange="if(this.value)selectDrive(this.value)"></select>
            <input id="targetInput" class="input input-mono" value="C:\" data-i18n-placeholder="targetPlaceholder" placeholder="C:\ nebo cesta ke složce"
              data-i18n-hint="hintTarget" data-hint="">
            <button id="btnBrowse" class="btn btn-sm" onclick="browseFolder()" data-i18n="btnBrowse" data-i18n-hint="hintBrowse" data-hint="">Vybrat</button>
          </div>
        <div id="gameBar" style="min-width:0;margin-top:5px">
          <div class="row-inline">
            <button type="button" class="btn btn-sm" id="gameEdit" onclick="openGames()">Herní režim…</button>
            <label style="display:flex;align-items:center;gap:4px;cursor:pointer;font-size:12px"><input type="checkbox" id="gameOnly" onchange="toggleArchives(this.checked)"><span id="gameOnlyLabel">Jen archivy</span></label>
            <button type="button" class="btn btn-sm" id="gameOff" onclick="clearGames()">×</button>
          </div>
          <div id="gameInfo" aria-live="polite" style="font-size:11px;color:var(--accent);overflow-wrap:anywhere"></div>
        </div>
        </div>

        <div>
          <div class="sec-title"><span data-i18n="secMode">Režim běhu</span></div>
          <div class="segmented">
            <button id="segDry" class="seg-btn active" onclick="setMode(false)" data-i18n="segDry" data-i18n-hint="hintSegDry" data-hint="">Scan (čtení)</button>
            <button id="segApply" class="seg-btn apply" onclick="setMode(true)" data-i18n="segApply" data-i18n-hint="hintSegApply" data-hint="">Refresh (obnova)</button>
          </div>
          <button type="button" class="btn btn-sm adv-only" style="width:100%;margin-top:5px;color:var(--accent)" id="scanAllFiles" onclick="scanAllAvailable()">Scan všech souborů</button>
          <div id="queueCard"  class="queue-card" data-i18n-hint="hintQueueCard" data-hint="">
            <label class="queue-main">
              <input id="chkUseDryQueue" type="checkbox" onchange="onQueueToggle()">
              <div class="queue-info">
                <div id="queueTitle" class="queue-title">Jen ze Scanu: 0 soub.</div>
                <div id="queueSub" class="queue-sub"></div>
              </div>
            </label>
            <button id="btnClearQueue" class="queue-clear" data-i18n-title="btnClearQueueTitle" title="Vyčistit frontu Scanu" onclick="clearDryQueue()">×</button>
          </div>
        </div>

        <div>
          <div class="sec-title adv-only"><span data-i18n="secPresets">Rychlé profily</span><button id="btnSaveProfile" class="mini-link adv-only" onclick="saveCurrentProfile()" data-i18n="btnSaveProf" data-i18n-hint="hintSaveProf" data-hint="">+ Uložit</button></div>
          <div class="preset-grid adv-only">
            <button class="preset-chip" id="preG5" onclick="applyPreset(3500,8,'replace',false,false,null,null)" data-i18n-hint="hintPreG5" data-hint="">Gen5</button>
            <button class="preset-chip" id="preG4" onclick="applyPreset(2500,8,'replace',false,false,null,null)" data-i18n-hint="hintPreG4" data-hint="">Gen4</button>
            <button class="preset-chip" id="preG3" onclick="applyPreset(1500,8,'replace',false,false,null,null)" data-i18n-hint="hintPreG3" data-hint="">Gen3</button>
            <button class="preset-chip" id="preSata" onclick="applyPreset(250,4,'replace',false,false,null,null)" data-i18n-hint="hintPreSata" data-hint="">SATA</button>
            <button class="preset-chip" id="preOS" onclick="applyPreset(1000,4,'safe',true,false,'C:\\',true)" data-i18n-hint="hintPreOS" data-hint="">OS C:</button>
            <button class="preset-chip" id="preFull" onclick="applyPreset(1000,0,'move',true,true,'C:\\',true)" data-i18n-hint="hintPreFull" data-hint="">Full C:</button>
          </div>
          <div id="customProfBar" class="prof-bar adv-only" style="display:none;">
            <select id="customProfSelect" class="select" onchange="loadSelectedCustomProfile()"></select>
            <button id="btnDelProfile" class="prof-mini-btn" data-i18n-title="btnDelProfTitle" title="Smazat vybraný vlastní profil" onclick="deleteSelectedCustomProfile()">×</button>
          </div>
        </div>

        <div class="adv-only">
          <div class="sec-title"><span data-i18n="secMethod">Metoda obnovy</span></div>
          <select id="methodSelect" class="select" data-i18n-hint="hintMethod" data-hint="">
            <option value="replace" data-i18n="optReplace">v1 Bezpečný přepis (kopie + SHA-256 — hry/data)</option>
            <option value="hybrid" data-i18n="optHybrid">v2 Systémový hybrid (Windows/WinSxS + v1 pro data)</option>
            <option value="move" data-i18n="optMove">v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše)</option>
            <option value="safe" data-i18n="optSafe">v4 System Safe (pro C:\ — jen Move + přísné ochrany)</option>
          </select>
<div class="method-choices"><button class="btn" type="button" data-method-choice="replace" onclick="chooseMethod('replace')" aria-pressed="false">v1</button><button class="btn" type="button" data-method-choice="hybrid" onclick="chooseMethod('hybrid')" aria-pressed="false">v2</button><button class="btn" type="button" data-method-choice="move" onclick="chooseMethod('move')" aria-pressed="false">v3</button><button class="btn" type="button" data-method-choice="safe" onclick="chooseMethod('safe')" aria-pressed="false">v4</button></div><div id="methodNotice"></div>
        </div>

        <div class="num-grid">
          <div class="field">
            <label><span data-i18n="lblThresh">Práh avg (MB/s)</span> <span style="display:inline-flex;gap:5px;align-items:center;"><span id="p5Preview" class="p5-hint">P5: 600</span><button id="btnProbeThresh" class="mini-link" onclick="probeThreshold()" data-i18n-hint="hintProbe" data-hint="">Auto</button></span></label>
            <input id="thresholdInput" class="input input-mono" value="1000" oninput="updateP5();scheduleSaveConfig()" data-i18n-hint="hintThresh" data-hint="">
          </div>
          <div class="field adv-only">
            <label data-i18n="lblMinSize">Min. velikost (MiB)</label>
            <input id="minSizeInput" class="input input-mono" value="4" data-i18n-hint="hintMinSize" data-hint="">
          </div>
          <div class="field adv-only">
            <label data-i18n="lblTbw">TBW limit (GiB)</label>
            <input id="maxWriteInput" class="input input-mono" value="120" data-i18n-hint="hintTbw" data-hint="">
          </div>
          <div class="field adv-only">
            <label data-i18n="lblBlock">Blok (1–256 MiB)</label>
            <input id="blockMbInput" class="input input-mono" value="16" data-i18n-hint="hintBlock" data-hint="">
          </div>
        </div>

        <button class="btn ez-only" id="quick12" onclick="quickOpen()">Quick Scan</button>
        <div class="adv-only" id="scope12" style="font-size:11px;color:var(--accent);overflow-wrap:anywhere"></div>
        <div id="ezMethod"  class="ez-only" aria-live="polite"></div>












        <div class="adv-only">
          <div class="sec-title"><span data-i18n="secWhat">Co a jak obnovovat</span></div>
          <div class="toggles">
            <label class="toggle-row" data-i18n-hint="hintSystem" data-hint="">
              <div><div class="toggle-text" data-i18n="togSystem">Systémové složky (Windows, WinSxS)</div></div>
              <span class="switch"><input id="chkSystem" type="checkbox" checked><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintFull" data-hint="">
              <div><div class="toggle-text" data-i18n="togFull">Full Refresh (bez měření rychlosti)</div></div>
              <span class="switch"><input id="chkFull" type="checkbox"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintVerifySha" data-hint="">
              <div><div class="toggle-text" data-i18n="togVerifySha">Ověřovat SHA-256 i u NTFS Move</div></div>
              <span class="switch"><input id="chkVerifySha" type="checkbox" checked><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintAvgOnly" data-hint="">
              <div><div class="toggle-text" data-i18n="togAvgOnly">Jen průměr (avg), ignorovat P5</div></div>
              <span class="switch"><input id="chkAvgOnly" type="checkbox" onchange="updateP5();scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintAutoTrim" data-hint="">
              <div><div class="toggle-text" data-i18n="togAutoTrim">Auto-TRIM po dokončení Refresh</div></div>
              <span class="switch"><input id="chkAutoTrim" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
          </div>
        </div>

        <div class="adv-only">
          <div class="sec-title"><span data-i18n="secFilters">Filtry a ochrana TBW</span></div>
          <div class="toggles">

            <label class="toggle-row" data-i18n-hint="hintMapping">
              <span class="toggle-text" data-i18n="togMapping"></span>
              <span class="switch"><input id="chkMapping" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintContiguous">
              <span class="toggle-text" data-i18n="togContiguous"></span>
              <span class="switch"><input id="chkContiguous" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintRetryLocked">
          <span class="toggle-text" data-i18n="togRetryLocked"></span>
          <span class="switch"><input id="chkRetryLocked" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
        </label>
        <label class="toggle-row" data-i18n-hint="hintFallback">
              <span class="toggle-text" data-i18n="togFallback"></span>
              <span class="switch"><input id="chkFallback" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintExclude">
              <span class="toggle-text" data-i18n="togExclude"></span>
              <span class="switch"><input id="chkExclude" type="checkbox" onchange="selectAllGroups(this.checked);scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <details id="groupDetails">
              <summary><span data-i18n="groupTitle"></span> <b id="groupCount"></b></summary>
              <div class="toggles">              <label class="toggle-row"><span class="toggle-text" data-i18n="group_db"></span>
                <span class="switch"><input type="checkbox" data-exclusion="db" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_vhd"></span>
                <span class="switch"><input type="checkbox" data-exclusion="vhd" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_vm"></span>
                <span class="switch"><input type="checkbox" data-exclusion="vm" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_mail"></span>
                <span class="switch"><input type="checkbox" data-exclusion="mail" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_browser"></span>
                <span class="switch"><input type="checkbox" data-exclusion="browser" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_registry"></span>
                <span class="switch"><input type="checkbox" data-exclusion="registry" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_updates"></span>
                <span class="switch"><input type="checkbox" data-exclusion="updates" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label></div>
              <p class="toggle-sub" data-i18n="groupNote"></p>
            </details>
            <label class="toggle-row" data-i18n-hint="hintSmart">
              <span class="toggle-text" data-i18n="togSmart"></span>
              <span class="switch"><input id="chkSmart" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintJitter" data-hint="">
              <div><div class="toggle-text" data-i18n="togJitter">Filtr falešných propadů (Anti-jitter)</div></div>
              <span class="switch"><input id="chkJitter" type="checkbox" checked onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <div class="toggle-row" data-i18n-hint="hintThermal" data-hint="">
              <div style="display:flex;align-items:center;gap:6px;flex:1;min-width:0;"><label class="toggle-text" for="chkThermal" data-i18n="togThermal" style="cursor:pointer;">Tepelná pojistka</label><input id="thermalMaxInput" class="inline-temp" value="70" data-i18n-title="thermalInputTitle" title="Strop teploty °C (45–95)" onchange="scheduleSaveConfig()"><label for="chkThermal" style="flex:1;font-size:10px;color:var(--text-dim);cursor:pointer;">°C</label></div>
              <label class="switch" for="chkThermal" style="cursor:pointer;"><input id="chkThermal" type="checkbox" checked onchange="scheduleSaveConfig()"><span class="slider"></span></label>
            </div>
            <label class="toggle-row" data-i18n-hint="hintOneDrive" data-hint="">
              <div><div class="toggle-text" data-i18n="togOneDrive">Přeskočit celé OneDrive</div></div>
              <span class="switch"><input id="chkOneDrive" type="checkbox" checked onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintIgnoreLog" data-hint="">
              <div><div class="toggle-text" data-i18n="togIgnoreLog">Ignorovat historii (.jsonl)</div></div>
              <span class="switch"><input id="chkIgnoreLog" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
          </div>
        </div>

        <div id="hintBox" class="hint-box"></div>
      </div>

      <div class="sidebar-footer">
        <div class="action-main">
          <button id="btnStart" class="btn btn-primary" onclick="onStartClick()">▶ Spustit</button>
          <button id="btnPause" class="btn" disabled onclick="togglePause()">⏸ Pauza</button>
          <button id="btnStop" class="btn btn-danger" disabled onclick="stopJob()" data-i18n="btnStop">■ Stop</button>
        </div>
        <div class="action-sec">
          <button id="btnTrim" class="btn btn-accent btn-sm" onclick="runTrim()">TRIM (defrag /L)</button>
          <button id="btnOpenFolder" class="btn btn-sm" onclick="openAppFolder()" data-i18n="btnFolder" data-i18n-title="btnFolderTitle" title="Otevřít složku aplikace a logu">📂 Složka</button>
        </div>
      </div>
    </aside>

    <!-- Right Content -->
    <main class="right-col">
      <!-- KPI + Progress -->
      <section class="panel kpi-panel">
        <div class="kpi-grid">
          <div class="kpi acc">
            <div class="kpi-lbl" data-i18n="kpiScanned">Proskenováno</div>
            <div id="kpiScanned" class="kpi-val">0</div>
            <div id="kpiScannedBytes" class="kpi-sub">0.00 GiB</div>
          </div>
          <div class="kpi cold">
            <div class="kpi-lbl" data-i18n="kpiCold">Cílové / studené</div>
            <div id="kpiCold" class="kpi-val">0</div>
            <div id="kpiColdBytes" class="kpi-sub">0.00 GiB</div>
          </div>
          <div class="kpi ok">
            <div class="kpi-lbl" data-i18n="kpiRefreshed">Obnoveno</div>
            <div id="kpiRefreshed" class="kpi-val">0</div>
            <div id="kpiRefreshedSub" class="kpi-sub">0.00 GiB · Move 0</div>
          </div>
          <div class="kpi">
            <div class="kpi-lbl" data-i18n="kpiJitter">Jitter ušetřeno</div>
            <div id="kpiJitter" class="kpi-val">0</div>
            <div id="kpiJitterBytes" class="kpi-sub">0.00 GiB</div>
          </div>
          <div class="kpi">
            <div class="kpi-lbl" data-i18n="kpiSkipped">Nepřesun. / přeskoč.</div>
            <div id="kpiSkipped" class="kpi-val">0</div>
            <div id="kpiSkippedSub" class="kpi-sub">TBW 0 · Cloud 0</div>
          </div>
          <div id="kpiErrCard" class="kpi">
            <div class="kpi-lbl" data-i18n="kpiErrors">Chyby</div>
            <div id="kpiErrors" class="kpi-val">0</div>
            <div id="kpiErrSub" class="kpi-sub">SHA ok</div>
          </div>
        </div>

        <div class="status-bar">
          <span id="statusMsg" class="status-msg">Připraveno.</span>
          <span id="statusFile" class="status-file"></span>
        </div>
        <div id="progMeta" class="prog-meta">
          <span id="progLeft">Připraveno ke spuštění</span>
          <span id="progRight"></span>
        </div>
        <div id="progTrack" class="prog-track"><div id="progBar" class="prog-bar"></div></div>
        <div id="tbwTrack" class="tbw-track"><div id="tbwBar" class="tbw-bar"></div></div>
      </section>

      <!-- Tabs Panel -->
      <section class="panel" style="flex:1;">
        <div class="tab-header">
          <div class="tabs">
            <button class="tab-btn active" data-tab="graph" onclick="switchTab('graph')" data-i18n="tabGraph">📈 Graf měření</button>
            <button id="tabBtnHeatmap" class="tab-btn" data-tab="heatmap" onclick="switchTab('heatmap')" data-i18n="tabHeatmap">🗺 Heatmapa</button>
            <button id="tabBtnQueue" class="tab-btn" data-tab="queue" onclick="switchTab('queue')">🗂 Fronta (0)</button>
            <button class="tab-btn" data-tab="console" onclick="switchTab('console')" data-i18n="tabConsole">📋 Výstup operací</button>
            <button class="tab-btn" data-tab="history" onclick="switchTab('history')" data-i18n="tabHistory">🕒 Historie (.jsonl)</button>
            <button class="tab-btn" data-tab="help" onclick="switchTab('help')" data-i18n="tabHelp">? Nápověda</button>
          </div>
          <div id="tabRightInfo" style="font-size:11px;color:var(--text-dim);font-family:var(--font-mono);"></div>
        </div>

        <!-- TAB: GRAPH -->
        <div id="tab-graph" class="tab-body active">
          <div class="graph-toolbar">
            <div class="graph-controls">
              <label class="chk-pill"><input type="radio" name="xAxis" value="gib" checked onchange="drawGraph()"> <span data-i18n="gAxisGib">Osa X: GiB</span></label>
              <label class="chk-pill"><input type="radio" name="xAxis" value="idx" onchange="drawGraph()"> <span data-i18n="gAxisIdx">Pořadí (#)</span></label>
              <span style="width:1px;height:14px;background:var(--border-strong);"></span>
              <label class="chk-pill"><input id="gAvg" type="checkbox" checked onchange="drawGraph()"> Avg</label>
              <label class="chk-pill"><input id="gP5" type="checkbox" checked onchange="drawGraph()"> P5</label>
              <label class="chk-pill"><input id="gAfter" type="checkbox" checked onchange="drawGraph()"> <span data-i18n="gAfter">Po obnově</span></label>
              <label class="chk-pill"><input id="gThresh" type="checkbox" checked onchange="drawGraph()"> <span data-i18n="gThresh">Prahy</span></label>
              <label class="chk-pill"><input id="gOnlyCold" type="checkbox" onchange="drawGraph()"> <span data-i18n="gOnlyCold">Jen studené/obnovené/chyby</span></label>
            </div>
            <div class="row-inline">
              <button id="btnResetZoom" class="btn btn-sm" style="display:none;" onclick="resetGraphZoom()" data-i18n="btnResetZoom">Reset zoom</button>
              <button id="btnCompareCsv" class="btn btn-sm" onclick="loadCompareCsv()" data-i18n="btnCompareCsv" data-i18n-title="btnCompareCsvTitle" title="Načte CSV z předchozího Scanu a vykreslí ho jako baseline">Porovnat CSV</button>
              <button id="btnClearCompare" class="btn btn-sm" style="display:none;" data-i18n-title="btnClearCompareTitle" title="Skrýt porovnání CSV" onclick="clearCompareCsv()">×</button>
              <button class="btn btn-sm" onclick="exportCsv()" data-i18n="btnExportCsv">Export CSV</button>
              <button class="btn btn-sm" onclick="exportPng()" data-i18n="btnSavePng">Uložit PNG</button>
            </div>
          </div>
          <div id="graphSummary" class="summary-line"></div>
          <div id="compareSummary" class="compare-line"></div>
          <div class="canvas-wrap">
            <canvas id="speedCanvas"></canvas>
            <div id="chartTip" class="chart-tip"></div>
          </div>
        </div>

        <!-- TAB: HEATMAP (moved from SSD Lab) -->
        <div id="tab-heatmap" class="tab-body">
          <div id="hmBody" class="hm-body"></div>
          <div id="hmNote" class="hm-note" role="status"></div>
        </div>

        <!-- TAB: QUEUE -->
        <div id="tab-queue" class="tab-body">
          <div class="hist-toolbar" style="flex-wrap:wrap;">
            <div class="row-inline" style="flex:1;min-width:200px;max-width:340px;">
              <input id="queueSearch" class="input" data-i18n-placeholder="queueSearchPh" placeholder="Filtrovat frontu podle cesty..." oninput="renderQueueTable()">
            </div>
            <div class="row-inline" style="flex-wrap:wrap;">
              <select id="queueSortSelect" class="select" style="width:auto;padding:4px 8px;font-size:11.5px;" onchange="onQueueSortChange()">
                <option value="avg_asc" data-i18n="qSortAvg">Řadit: Nejpomalejší avg</option>
                <option value="p5_asc" data-i18n="qSortP5">Řadit: Nejpomalejší P5</option>
                <option value="size_desc" data-i18n="qSortSizeDesc">Řadit: Největší</option>
                <option value="size_asc" data-i18n="qSortSizeAsc">Řadit: Nejmenší</option>
                <option value="path_asc" data-i18n="qSortPath">Řadit: Cesta A–Z</option>
              </select>
              <button id="btnQAll" class="btn btn-sm" onclick="queueSelectAll(true)" data-i18n="qBtnAll">Vše</button>
              <button id="btnQNone" class="btn btn-sm" onclick="queueSelectAll(false)" data-i18n="qBtnNone">Nic</button>
              <button id="btnQInv" class="btn btn-sm" onclick="queueInvertSelection()" data-i18n="qBtnInvert">Invertovat</button>
              <button id="btnQRem" class="btn btn-sm btn-danger" onclick="queueRemoveUnchecked()" data-i18n="qBtnRemoveUnchecked">Odstranit nezaškrtl.</button>
            </div>
          </div>
          <div id="queueMetaLine" class="summary-line"></div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th style="width:34px;">✓</th>
                  <th>Avg</th>
                  <th>P5</th>
                  <th data-i18n="qColTrigger">Spouštěč</th>
                  <th data-i18n="qColSize">Velikost</th>
                  <th data-i18n="qColPath">Cesta (klik = Průzkumník)</th>
                </tr>
              </thead>
              <tbody id="queueBody"></tbody>
            </table>
          </div>
        </div>

        <!-- TAB: CONSOLE -->
        <div id="tab-console" class="tab-body">
          <div class="ez-only" id="ezStats"></div>
          <div class="console-toolbar">
            <div class="filter-pills">
              <button class="pill active" data-filter="all" onclick="setLogFilter('all')" data-i18n="logAll">Vše</button>
              <button class="pill" data-filter="ok" onclick="setLogFilter('ok')" data-i18n="logOk">Obnoveno</button>
              <button class="pill" data-filter="warn" onclick="setLogFilter('warn')" data-i18n="logWarn">Varování</button>
              <button class="pill" data-filter="err" onclick="setLogFilter('err')" data-i18n="logErr">Chyby</button>
            </div>
            <div class="row-inline">
              <label class="chk-pill" style="font-size:11px;"><input id="chkAutoScroll" type="checkbox" checked> Auto-scroll</label>
              <button class="btn btn-sm" onclick="copyConsole()" data-i18n="btnCopy">Kopírovat</button>
              <button class="btn btn-sm" onclick="clearConsole()" data-i18n="btnClear">Vyčistit</button>
            </div>
          </div>
          <div id="consoleBox" class="console-box"></div>
        </div>

        <!-- TAB: HISTORY -->
        <div id="tab-history" class="tab-body">
          <div class="hist-toolbar">
            <div class="row-inline" style="flex:1;max-width:440px;">
              <input id="histSearch" class="input" data-i18n-placeholder="histSearchPh" placeholder="Filtrovat podle cesty nebo stavu..." oninput="renderHistory()">
            </div>
            <div class="row-inline">
              <span id="histCount" style="font-size:11px;color:var(--text-dim);font-family:var(--font-mono);"></span>
              <button class="btn btn-sm" onclick="loadHistory()" data-i18n="btnHistRefresh">↻ Obnovit</button>
              <button id="btnDelHistory" class="btn btn-sm btn-danger" onclick="confirmDeleteHistory()" data-i18n="btnHistDelete">Smazat .jsonl</button>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th data-i18n="hColTime">Čas</th>
                  <th data-i18n="hColStatus">Stav</th>
                  <th>Engine</th>
                  <th data-i18n="hColSize">Velikost</th>
                  <th data-i18n="hColSpeed">Před → Po</th>
                  <th>SHA-256</th>
                  <th data-i18n="hColPath">Cesta</th>
                </tr>
              </thead>
              <tbody id="histBody"></tbody>
            </table>
          </div>
        </div>

        <!-- TAB: HELP -->
        <div id="tab-help" class="tab-body">
          <div id="helpContent" class="help-scroll"></div>
        </div>
      </section>
    </main>
  </div>
</div>

<style>
#lab20{width:min(1060px,95vw);height:86vh;margin:auto;border:1px solid var(--border);border-radius:16px;background:var(--surface,var(--bg));color:var(--text);padding:20px;box-shadow:0 12px 64px #0005;font-size:13px;line-height:1.55}
#lab20::backdrop{background:#0714259c}
#lab20[open]{display:flex;flex-direction:column;gap:14px}
#lab20 nav,.xline{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
#lab20 button{cursor:pointer}
.preset-chip.picked12{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent);color:var(--accent)}
.preset-chip.picked12::before{content:'✓ '}
#lab20 nav{max-height:22vh;overflow:auto}
#lab20 nav .chosen{color:var(--accent);border-color:currentColor}
#xbody{overflow:auto;flex:1;padding-right:6px;overflow-wrap:anywhere}
#lab20 pre,#xnote{white-space:pre-wrap;overflow-wrap:anywhere;max-height:24vh;overflow:auto}
#lab20 pre{padding:10px;background:var(--bg)}
#lab20 table{width:100%;font-size:12px;border-collapse:collapse;table-layout:auto;margin:10px 0}
#lab20 td,#lab20 th{text-align:left;padding:7px;border-bottom:1px solid var(--border);white-space:normal;max-width:380px;overflow-wrap:anywhere}
#lab20 h3{margin:16px 0 6px;color:var(--accent)}
#lab20 .input{width:auto;max-width:100%;color:inherit;background:var(--bg)}
#lab20 textarea.input{width:100%;height:64px}
#xfields{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:9px}
#xfields label{border:1px solid var(--border);border-radius:9px;padding:10px;display:block;cursor:pointer}
#xfields input{vertical-align:middle;accent-color:var(--accent);margin-right:7px}
#xfields small{display:block;opacity:.82;font-size:12px;margin:4px 0 0 20px}
.hm-body{flex:1;min-height:0;overflow:auto;padding:10px 12px;font-size:12.5px;line-height:1.5;overflow-wrap:anywhere}
.hm-body .xline{margin-bottom:8px}
.hm-body .input{width:auto;max-width:100%;color:inherit;background:var(--input-bg)}
.hm-body #xquery{width:240px;min-width:140px}
.hm-body .hm-legend{font-size:11.5px;color:var(--text-muted);margin:6px 0}
.hm-body .hm-status{font-size:11.5px;color:var(--text-muted);margin:2px 0 8px;font-family:var(--font-mono)}
.hm-body table{width:100%;font-size:12px;border-collapse:collapse;table-layout:auto;margin:8px 0}
.hm-body td,.hm-body th{text-align:left;padding:6px 7px;border-bottom:1px solid var(--border);white-space:normal;max-width:420px;overflow-wrap:anywhere}
.hm-body th{position:sticky;top:-10px;background:var(--surface-2);color:var(--text-muted);font-size:11px;font-weight:600;z-index:2}
.hm-body .xlink,#lab20 .xlink{border:none;background:none;text-align:left;color:var(--accent);word-break:break-all;font:inherit;cursor:pointer;padding:0}
.hm-body .xlink:hover,#lab20 .xlink:hover{text-decoration:underline}
.hm-note{padding:6px 12px;border-top:1px solid var(--border);background:var(--surface-2);color:var(--accent);font-size:11.5px;font-family:var(--font-mono);white-space:pre-wrap;overflow-wrap:anywhere;max-height:12vh;overflow:auto}
.hm-note:empty{display:none}
.hm-empty{padding:24px 12px;color:var(--text-dim);text-align:center;font-size:12.5px}
.hm-legend-dots{display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;margin-left:8px}
.hm-dot{display:inline-flex;align-items:center;gap:4px}
.hm-dot i{display:inline-block;width:10px;height:10px;border-radius:2px}
#xgrid{display:grid;grid-template-columns:repeat(32,1fr);gap:2px;margin:8px 0 10px}
#xgrid button{height:10px;border:none;border-radius:2px;cursor:pointer}
#xgrid button:disabled{cursor:default}
#xgrid button:enabled:hover{outline:2px solid var(--text)}
#xtrend{margin-bottom:6px}
#xnote{color:var(--accent)}
.upOpt{display:flex;align-items:center;gap:8px;margin:9px 0;font-size:13px}
.upOpt input{accent-color:var(--accent)}
#stable111{border-top:1px solid var(--border);margin-top:16px}
#releaseResult:not(:empty){border:1px solid var(--accent);border-radius:10px;padding:12px;margin:2px 2px 16px}
#lab20 #releaseResult h3{margin:0 0 6px}
#releaseResult summary{cursor:pointer;color:var(--accent);padding:7px 0}
#releaseResult button{margin:6px 6px 2px 0}
#setup111::backdrop{background:#071425ad}
#setup111 .xline{margin-top:16px}
#setup111 p,#upHint111,#setupMsg{margin:9px 0;color:var(--text-muted)}
/* Pro sidebar */
#methodSelect,.pro-hidden{display:none!important}
body:not(.ui-ez) .workspace{grid-template-columns:clamp(314px,26vw,366px) minmax(0,1fr)}
body:not(.ui-ez) .sidebar-scroll{padding:10px 12px;gap:7px;overflow-x:hidden}
body:not(.ui-ez) .sec-title{font-size:10.5px;margin-bottom:4px}
body:not(.ui-ez) .toggle-row{background:transparent;padding:5px 2px}
body:not(.ui-ez) .toggle-text,.fold11 summary{font-size:12px}
body:not(.ui-ez) .toggle-row:hover{background:var(--surface-2)}
body:not(.ui-ez) .top-actions{flex-wrap:wrap;gap:5px}
body:not(.ui-ez) .method-choices button{text-transform:uppercase;padding:6px}
#methodCard{border-left:3px solid var(--accent);padding:7px 10px;background:var(--surface-2);border-radius:5px;font-size:12px;line-height:1.45}
#methodCard .mini-link{float:right;font-size:11px;margin-left:6px}
#methodNotice,#methodDesc,#profile11{font-size:11px;color:var(--text-muted);line-height:1.45}
#profile11:not(:empty){margin-top:4px;color:var(--accent)}
.fold11{border-top:1px solid var(--border)}
.fold11>summary{cursor:pointer;font-weight:600;padding:7px 0 2px}
.fold11[open]>summary{color:var(--accent);padding-bottom:8px}
.fold11 output{float:right;color:var(--text-muted);font:11px var(--font-mono)}
.lock11 .toggle-text:after{content:" 🔒";font-size:10px}

.num-grid{align-items:end;grid-template-columns:repeat(2,minmax(0,1fr))}
.num-grid label{flex-wrap:wrap;gap:2px;align-items:center}
#foldrefresh.warn11>summary{color:var(--amber)}
body.writing11:not(.ui-ez) #btnStart{background:#ffb454;color:#291805;border-color:transparent}
body.writing11 #methodCard{border-left-color:var(--amber)}
@media(max-width:1180px){.top-actions .btn-sm{padding-inline:6px}.top-actions{min-width:0}}
</style>
<dialog id="review6" style="max-height:85vh;overflow:auto;color:var(--text);background:var(--surface);margin:auto;width:min(640px,92vw);border:1px solid var(--border);padding:24px;border-radius:16px;line-height:1.75"></dialog><dialog id="lab20" aria-label="SSD Lab"><div class="xline"><strong style="font-size:20px">SSD Lab</strong><span id="xstate" style="flex:1"></span><button class="btn" onclick="$('lab20').close()" aria-label="Close">✕</button></div><nav id="xnav"></nav><div id="xbody"></div><div id="xnote" role="status"></div><div id="xfoot" class="xline"></div></dialog>
<!-- Confirm Modal -->
<div id="modalBg" class="modal-backdrop">
  <div class="modal">
    <h2 id="modalTitle">Potvrzení</h2>
    <div id="modalBody" class="modal-body"></div>
    <input id="modalInput" class="input" style="display:none;margin-bottom:14px;" placeholder="">
    <div class="modal-actions">
      <button id="modalCancelBtn" class="btn" onclick="closeModal(false)" data-i18n="modalCancel">Zrušit</button>
      <button id="modalConfirmBtn" class="btn btn-primary" onclick="closeModal(true)">Pokračovat</button>
    </div>
  </div>
</div>

<div id="driveTip" class="drive-tip" aria-hidden="true"></div>
<div id="toast" class="toast"></div>

<script>
const I18N = {
  cs: {
    brandSub: "Auditováno GPT-6.3 Astra",
    checkingRights: "Kontroluji práva...",
    admin: "Správce",
    stdUser: "Standardní uživatel",
    noShort: "NE",
    themeTitle: "Přepnout světlý / tmavý motiv",
    btnDiag: "Diag",
    btnDiagTitle: "Read-only diagnostika všech disků a SMART sond (kopírovatelný report)",
    diagTitle: "Diagnostika disků (read-only)",
    diagCopy: "Kopírovat report",
    diagLoading: "Spouštím čtecí diagnostiku...",
    diagErr: "Diagnostika selhala.",
    btnDrives: "↻ Disky",
    btnDrivesTitle: "Obnovit teplotu a kapacitu disků",
    secTarget: "Cílový disk / složka",
    targetPlaceholder: "C:\\ nebo cesta ke složce",
    hintTarget: "Vyber celý lokální oddíl (např. C:\\) nebo konkrétní složku. Kliknutím na kartu disku nahoře se cesta vyplní automaticky.",
    btnBrowse: "Vybrat",
    hintBrowse: "Otevře výběr konkrétní složky pro cílený sken nebo obnovu.",
    secMode: "Režim běhu",
    segDry: "Scan (čtení)",
    hintSegDry: "Scan: Bezpečná analýza bez jediného zápisu. Změří čtení mimo RAM cache Windows, vykreslí graf a uloží studené soubory do fronty pro Refresh.",
    segApply: "Refresh (obnova)",
    hintSegApply: "Refresh: Reálná obnova zpomalených souborů do čerstvých buněk NAND (vyžaduje potvrzení). Při aktivní frontě přeskočí druhý sken.",
    hintQueueCard: "Použije jen studené soubory uložené z posledního chytrého Scanu bez opakovaného skenu disku. Nedokončené nebo TBW limitem zastavené položky zůstanou ve frontě.",
    btnClearQueueTitle: "Vyčistit frontu Scanu",
    secPresets: "Rychlé profily",
    btnSaveProf: "+ Uložit",
    hintSaveProf: "Uloží aktuální nastavení jako vlastní pojmenovaný profil do ssd_gentle_refresh_config.json.",
    hintPreG5: "Gen5 datové/herní SSD (např. Crucial T700): práh 3500 MB/s, min. 8 MiB, metoda v1.",
    hintPreG4: "Gen4 / HMB datové SSD (např. Lexar NM790, KC3000): práh 2500 MB/s, min. 8 MiB, metoda v1.",
    hintPreG3: "Gen3 NVMe SSD: práh 1500 MB/s, min. 8 MiB, metoda v1.",
    hintPreSata: "SATA SSD (2.5\" / M.2 SATA): práh 250 MB/s, min. 4 MiB, metoda v1.",
    resetLabel: "Výchozí",
    togSmart: "Povinná kontrola SMART",
    togExclude: "Všechny systémové výluky",
    togMapping: "Ověřit přesun clusterů",
    hintMapping: "Po přesunu porovná logické umístění clusterů NTFS s cílem. Neurčuje umístění v NAND.",
    togContiguous: "Preferovat souvislé přesuny",
    hintContiguous: "Před zmenšením požadavku hledá i souvislé volné místo přes hranice bajtů bitmapy.",
    togRetryLocked: "Zopakovat zamčené soubory",
    hintRetryLocked: "Na konci obnovy zopakuje dočasně zamčené položky jednou. Po dokončeném přesunu opakuje jen kontrolu SHA.",
    togFallback: "v2 · Při chybě přejít na Move",
    hintSmart: "Blokuje obnovu při varování SMART nebo chybějících údajích o zdraví a teplotě.",
    hintExclude: "Vynechá vybrané databáze, virtuální disky, poštu, registry, aktualizace a profily prohlížečů.",
    hintFallback: "Povolí náhradní Move při vybraných chybách přepisu v2. Systémové soubory v2 přesouvá přímo.",
    group_db: "Databáze a jejich žurnály",
    group_vhd: "Virtuální disky VHD / VHDX",
    group_vm: "Virtuální stroje a snímky",
    group_mail: "Outlook PST / OST",
    group_browser: "Profily prohlížečů",
    group_registry: "Registr a transakční logy",
    group_updates: "Mezipaměť Windows Update",
    groupTitle: "Vybrat skupiny výluk",
    groupNote: "Filtr podle názvu a cesty zahrne i zavřené soubory. Registr zahrnuje také *.log, *.log1 a *.log2. Vlastní masky přidej v SSD Lab.",
    hintPreOS: "Profil OS C: zapne v4 System Safe s povinnými ochranami.",
    hintPreFull: "Plošná obnova v3 bez měření, se zapnutým ověřením SHA-256.",
    hintVerifySha: "Ověří obsah před a po Move. Přepis v1 vždy kontroluje SHA-256.",

    btnDelProfTitle: "Smazat vybraný vlastní profil",
    customProfOpt: "Vlastní profily...",
    secMethod: "Metoda obnovy",
    hintMethod: "v1 = kopie .tmp + SHA-256 + ReplaceFileW (hry/data). v2 = v1 pro data + NTFS Move pro Windows/WinSxS/zamčené. v3 = čistý NTFS Move bez .tmp. v4 System Safe = jen NTFS Move + povinné SHA-256, Anti-jitter, SMART, teplota a systémové výluky (vyžaduje dokončený Scan v režimu v4 a Správce).",
    optReplace: "v1 Bezpečný přepis (kopie + SHA-256 — hry/data)",
    optHybrid: "v2 Systémový hybrid (Windows/WinSxS + v1 pro data)",
    optMove: "v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše)",
    optSafe: "v4 System Safe (pro C:\\ — jen Move + přísné ochrany)",
    lblThresh: "Práh avg (MB/s)",
    hintProbe: "Provede krátký bezpečný test čtení (NO_BUFFERING, max. 3 soubory) a navrhne práh ~45 % typické rychlosti SSD.",
    hintThresh: "Soubory pomalejší než tento průměr (nebo s P5 pod 60 %) se označí jako studené. Doporučeno 40–50 % běžné rychlosti SSD.",
    lblMinSize: "Min. velikost (MiB)",
    hintMinSize: "Pro chytrý sken nech 4–8 MiB (malé soubory zkresluje režie NTFS). Pro Full Refresh zadej 0.",
    lblTbw: "TBW limit (GiB)",
    hintTbw: "Bezpečnostní strop zápisu na jeden běh. Příště program plynule naváže přes .jsonl log.",
    lblBlock: "Blok (1–256 MiB)",
    hintBlock: "Velikost zarovnaného přenosového bloku (NO_BUFFERING) i přesunu v NTFS Move. 16 MiB je ideál pro NVMe.",
    secWhat: "Co a jak obnovovat",
    togSystem: "Systémové složky (Windows, WinSxS)",
    hintSystem: "Do Scanu zahrne Windows, WindowsApps, Recovery, Config.Msi, MSOCache a PerfLogs. Program Files se prochází i při vypnuté volbě. Změna vyžaduje nový Scan.",
    togFull: "Full Refresh (bez měření rychlosti)",
    hintFull: "Přeskočí měření rychlosti a obnoví všechny nalezené soubory. Nepřepisuje volné místo ani neničí TRIM.",
    togVerifySha: "Ověřovat SHA-256 i u NTFS Move",

    togAvgOnly: "Jen průměr (avg), ignorovat P5",
    hintAvgOnly: "Hlídat jen průměrnou rychlost (avg < práh) a ignorovat propady jednotlivých P5 bloků. Vhodné, když nechceš přepisovat rychlé soubory kvůli jednomu pomalému bloku.",
    togAutoTrim: "Auto-TRIM po dokončení Refresh",
    hintAutoTrim: "Po úspěšném dokončení Refresh (při právech Správce a lokálním disku) automaticky spustí TRIM (defrag /L).",
    secFilters: "Filtry a ochrana TBW",
    togJitter: "Filtr falešných propadů (Anti-jitter)",
    hintJitter: "Při propadu P5 nebo Avg si program pomalá místa přeměří znovu (u velkých souborů i více zón), aby šetřil TBW.",
    togThermal: "Tepelná pojistka",
    thermalInputTitle: "Strop teploty °C (45–95)",
    hintThermal: "Při dosažení limitu běžný Scan i obnova čekají na ochlazení o 10 °C pod limit. Stop funguje i při chlazení. Po 15 minutách nebo ztrátě senzoru během chlazení běh skončí.",
    togOneDrive: "Přeskočit celé OneDrive",
    hintOneDrive: "Online-only a offline soubory se nestahují nikdy. Tato volba vynechá i lokální složky OneDrive vč. 'OneDrive - ...' a kořenového výběru.",
    togIgnoreLog: "Ignorovat historii (.jsonl)",
    hintIgnoreLog: "Vypne přeskakování dříve obnovených souborů ze souboru ssd_gentle_refresh_log.jsonl.",
    defaultHint: "Najeď myší na libovolné nastavení nebo volbu pro srozumitelné vysvětlení.",
    btnStartDry: "▶ Spustit Scan",
    btnStartQueue: "▶ Obnovit ze Scanu",
    btnStartApply: "▶ Spustit Refresh",
    btnPause: "⏸ Pauza",
    btnResume: "▶ Pokračovat",
    btnStop: "■ Stop",
    btnFolder: "📂 Složka",
    btnFolderTitle: "Otevřít složku aplikace a logu",
    kpiScanned: "Proskenováno",
    kpiCold: "Cílové / studené",
    kpiRefreshed: "Obnoveno",
    kpiJitter: "Jitter ušetřeno",
    kpiSkipped: "Nepřesun. / přeskoč.",
    kpiErrors: "Chyby",
    kpiErrNoSha: "Bez SHA: {n}",
    kpiErrSeeLog: "Viz výstup / graf",
    readyDot: "Připraveno.",
    readyToRun: "Připraveno ke spuštění",
    processing: "Zpracovávám...",
    processedGib: "Zpracováno {g} GiB",
    doneGib: "Hotovo · {g} GiB",
    filesShort: "soub.",
    etaPaused: "ETA: pauza",
    tabGraph: "📈 Graf měření",
    tabHeatmap: "🗺 Heatmapa",
    tabQueueFmt: "🗂 Fronta ({n})",
    tabConsole: "📋 Výstup operací",
    tabHistory: "🕒 Historie (.jsonl)",
    tabHelp: "? Nápověda",
    gAxisGib: "Osa X: GiB",
    gAxisIdx: "Pořadí (#)",
    gAfter: "Po obnově",
    gThresh: "Prahy",
    gOnlyCold: "Jen studené/obnovené/chyby",
    btnResetZoom: "Reset zoom",
    btnCompareCsv: "Porovnat CSV",
    btnCompareCsvTitle: "Načte CSV z předchozího Scanu a vykreslí ho jako baseline",
    btnClearCompareTitle: "Skrýt porovnání CSV",
    btnExportCsv: "Export CSV",
    btnSavePng: "Uložit PNG",
    graphSummaryFmt: "Min avg: {minA}  |  Průměr avg: {meanA}  |  Max avg: {maxA}  |  Min P5: {minP5}  |  Po obnově: {after}  |  Bodů: {pts}",
    ptsInGraph: "{tot} (v grafu {inG})",
    chartEmpty: "Zatím žádná naměřená data. Spusť Scan nebo Refresh — graf se vykreslí živě.",
    chartFilterEmpty: "Filtr 'Jen studené/obnovené/chyby' neobsahuje žádné body (nebo běží Full Refresh bez měření).",
    axisXGib: "Objem proskenovaných dat (GiB)",
    axisXIdx: "Pořadí změřených souborů (#)",
    threshAvgLbl: "Práh avg {v} MB/s",
    threshP5Lbl: "Práh P5 {v} MB/s",
    legAvg: "Avg rychlost",
    legP5: "P5 bloky",
    legCold: "Studený",
    legAfter: "Po obnově",
    legBaseline: "Baseline CSV",
    legErr: "Chyba",
    targetLbl: "Cíl: {p}",
    tipOk: "OK (rychlý)",
    tipCold: "STUDENÝ",
    tipJitter: "JITTER (přeskočeno)",
    tipRefreshed: "OBNOVENO ({e})",
    tipErr: "CHYBA ({e})",
    tipAfter: "Po obnově: {v} MB/s{g}",
    tipFooter: "Klik = Průzkumník · Kolečko/tažení = zoom",
    queueCardTitle: "Jen ze Scanu: {cnt} soub. ({gib} GiB)",
    queueStopTag: " · neúplný",
    queueDiskTag: " · uloženo",
    queueSearchPh: "Filtrovat frontu podle cesty...",
    qSortAvg: "Řadit: Nejpomalejší avg",
    qSortP5: "Řadit: Nejpomalejší P5",
    qSortSizeDesc: "Řadit: Největší",
    qSortSizeAsc: "Řadit: Nejmenší",
    qSortPath: "Řadit: Cesta A–Z",
    qBtnAll: "Vše",
    qBtnNone: "Nic",
    qBtnInvert: "Invertovat",
    qBtnRemoveUnchecked: "Odstranit nezaškrtl.",
    qEmpty: "Fronta je prázdná. Spusť chytrý Scan — uloží se do ssd_gentle_refresh_queue.json.",
    qMetaFmt: "Vybráno: {sel} / {tot} soub. ({selG} / {totG} GiB)  |  Cíl: {tgt}  |  Práh: {thr} MB/s  |  Uloženo na disku",
    qColTrigger: "Spouštěč",
    qColSize: "Velikost",
    qColPath: "Cesta (klik = Průzkumník)",
    qRevealTitle: "Kliknutím zobrazíš soubor v Průzkumníku",
    logAll: "Vše",
    logOk: "Obnoveno",
    logWarn: "Varování",
    logErr: "Chyby",
    btnCopy: "Kopírovat",
    btnClear: "Vyčistit",
    histSearchPh: "Filtrovat podle cesty nebo stavu...",
    btnHistRefresh: "↻ Obnovit",
    btnHistDelete: "Smazat .jsonl",
    histCountFmt: "Zobrazeno {shown} / {tot}",
    hColTime: "Čas",
    hColStatus: "Stav",
    hColSize: "Velikost",
    hColSpeed: "Před → Po",
    hColPath: "Cesta",
    modalCancel: "Zrušit",
    modalContinue: "Pokračovat",
    modalSave: "Uložit",
    saveProfTitle: "Uložit vlastní profil",
    saveProfBody: "Aktuální nastavení (metoda, práh, TBW, pojistky) se uloží do ssd_gentle_refresh_config.json.",
    saveProfPh: "Např. Hry D: ticho",
    delHistTitle: "Smazat historii (.jsonl)?",
    delHistBody: "Trvale smaže soubor ssd_gentle_refresh_log.jsonl. Příští běh začne úplně načisto.",
    delHistBtn: "Smazat log",
    applyTitle: "Potvrzení reálné obnovy (Refresh)",
    applyQueueTitle: "Potvrzení obnovy z fronty Scanu",
    applyBtn: "Spustit Refresh",
    applyQueueBtn: "Obnovit ze Scanu",
    spaceWarn: "Upozornění na místo: Na {d} zbývá jen {f} GiB volného místa (v1 Bezpečný přepis potřebuje místo pro dočasnou .tmp kopii).",
    yes: "ANO",
    no: "NE",
    extraLineFmt: "Tepelná pojistka: {th} | Auto-TRIM: {at}",
    qWarnStopped: "Upozornění: Předchozí běh/Scan nebyl dokončen — fronta obsahuje jen zachycené/zbývající položky.",
    qWarnMethod: 'Upozornění: Scan běžel s metodou "{a}", nyní je zvolena "{b}".',
    qWarnTarget: "Upozornění: Zpracuje se cíl z fronty ({a}), nikoli aktuální pole ({b}).",
    qWarnAvgOnly: "Režim JEN PRŮMĚR: soubory z fronty s avg >= původního prahu budou přeskočeny (zůstanou ve frontě).",
    qApplyBody: "Zdroj: Fronta ze Scanu ({sel} / {tot} vybraných souborů, {gib} GiB)\nCíl: {tgt}\nMetoda: {method} | Řazení: {order}\nTBW limit: {tbw} GiB | Blok: {blk} MiB\n{extra}\n\nKaždý soubor se před zápisem znovu ověří (existence, velikost, mtime, cloud, hardlinky).{warns}\n\nPřed spuštěním ulož rozdělanou práci a zavři aplikace intenzivně zapisující na disk.",
    applyModeFull: "FULL REFRESH (obnoví všechny nalezené soubory)",
    applyModeAvg: "CHYTRÝ — jen průměr (avg < {t} MB/s, P5 ignorováno)",
    applyModeSmart: "CHYTRÝ (avg < {t} MB/s nebo P5 < 60 %)",
    applyBody: "Cíl: {tgt}\nMetoda: {method}\nVýběr: {mode}\nSystémové složky: {sys}\nMin. velikost: {min} MiB | TBW limit: {tbw} GiB\n{extra}{space}\n\nPřed spuštěním ulož rozdělanou práci a zavři aplikace intenzivně zapisující na disk.",
    p5Off: "P5: vyp.",
    p5Invalid: "neplatné",
    csvRowsFmt: "CSV: {n} řádků",
    cmpMatchedFmt: "Porovnání ({name}): shoda {m} soub.  |  Baseline Ø {ba} → Aktuální Ø {ca} MB/s ({s}{dm} MB/s, {s}{dp} %)  |  Zlepšeno: {imp} · Zhoršeno: {reg}",
    cmpNoMatchFmt: "Porovnání ({name}): {tot} bodů baseline (žádné shodné cesty s aktuálním grafem).",
    drvLocal: "Lokální disk",
    drvDisk: "Disk {n}",
    drvAlignWarn: "⚠ Zarovn.",
    drvAlignWarnTitle: "Oddíl není zarovnán na fyzický sektor",
    drvTipBus: "Rozhraní: {b}",
    drvTipPcie: "PCIe: {cur} (max. {max} · {gts})",
    drvTipPcieSimple: "PCIe: {cur} ({gts})",
    drvTipUnaligned: "NEZAROVNÁNO (offset {o} B)",
    drvTipAligned: "zarovnáno (offset {o} B)",
    drvTipSectors: "Sektory: {l} B log. / {p} B fyz. ({f}) · {a}",
    drvTipSensors: " · Senzory: {s}",
    drvTipWarn: "varování {v}°C",
    drvTipCrit: "kritická {v}°C",
    drvTipTemp: "Teplota: {t}°C{lim}{sens}",
    drvTipTempNA: "Teplota: nedostupná (řadič neposkytl senzor; klikni na Diag nebo zkus Správce)",
    drvTipType: "Typ média: {m}",
    drvTipHealth: "S.M.A.R.T. zdraví: {h}%{extra}",
    drvTipHealthNvmeMeta: " (opotřebení {u}% · rezerva {s}%{thr})",
    drvTipSpareThr: ", limit {t}%",
    drvTipRead: "Celkem přečteno: {tb} TB",
    drvTipWrite: "Celkem zapsáno: {tb} TB",
    drvTipPoh: "Provoz: {h} h",
    drvTipCycles: "Zapnutí: {c}×",
    drvTipUnsafe: "Nečekaná vypnutí: {u}×",
    drvTipErr: "Chyby médií: {e}",
    drvTipErrLog: "Záznamy chyb: {n}",
    drvTipCritWarn: "⚠ Kritické varování NVMe: {w}",
    drvTipSmartNA: "S.M.A.R.T.: nedostupné (zkus Diag nebo Správce)",
    drvHealthTitle: "S.M.A.R.T. zdraví: {h}%",
    modeEz: "Průvodce",
    modeAdv: "Pro",
    modeEzTitle: "Jednoduchý režim (bezpečné výchozí volby)",
    modeAdvTitle: "Pokročilý režim (všechna nastavení)",
    ezSafeTitle: "Bezpečné automatické nastavení",
    ezSafeDesc: "Klikni na kartu disku nahoře — EZ režim sám zvolí vhodný profil. Nastavení v Pro režimu zůstává beze změny.",
    ezPillTherm: "70 °C pojistka",
    ezPillBlk: "Blok 16 MiB",
    toastEzAutoProf: "EZ: disk {d} → profil {p} ({s} MB/s).",
    toastEzHdd: "EZ: {d} je HDD — profil nebyl automaticky změněn.",
    dtSecDev: "Zařízení",
    dtSecSmart: "S.M.A.R.T. údaje",
    dtLblType: "Typ média",
    dtLblBus: "Rozhraní",
    dtLblPcie: "PCIe linka",
    dtLblSec: "Sektory",
    dtLblAlign: "Zarovnání",
    dtLblTemp: "Teplota",
    dtLblSens: "Senzory",
    dtLblLim: "Limity",
    dtLblHealth: "Zdraví",
    dtLblWear: "Opotřebení",
    dtLblSpare: "Rezerva",
    dtLblRead: "Celkem přečteno",
    dtLblWrite: "Celkem zapsáno",
    dtLblPoh: "Provozní doba",
    dtLblCycles: "Počet zapnutí",
    dtLblUnsafe: "Nečekaná vypnutí",
    dtLblErr: "Chyby médií",
    dtLblErrLog: "Záznamy chyb",
    smartWarnCrit: "S.M.A.R.T. VAROVÁNÍ: Kritický příznak NVMe {w} na disku {d} — před Refresh zálohuj data!",
    smartWarnErr: "S.M.A.R.T. VAROVÁNÍ: Disk {d} hlásí chyby médií / realokované sektory ({e}) — před Refresh zálohuj data!",
    smartWarnSpare: "S.M.A.R.T. VAROVÁNÍ: Disk {d} má nízkou rezervu náhradních bloků ({s}%, limit {t}%).",
    smartWarnHealth: "S.M.A.R.T. VAROVÁNÍ: Disk {d} má snížené zdraví ({h}%) — zvaž zálohu před intenzivním zápisem!",
    hddWarn: "VAROVÁNÍ HDD: Disk {d} hlásí rotační zpoždění (plotnový HDD) — tento nástroj je určen pro flash SSD!",
    usbWarn: "Poznámka USB: Externí USB SSD {d} — doporučeno v1 Bezpečný přepis; TRIM přes některé USB můstky nemusí fungovat.",
    drvUsed: "Obsazeno {u} GiB ({p}%)",
    drvFree: "Volno {f} GiB",
    toastPreset: "Profil byl aplikován.",
    toastProfSaved: 'Profil "{n}" uložen.',
    toastProfLoaded: 'Profil "{n}" načten.',
    toastProfPick: "Vyber profil ke smazání.",
    toastProfDeleted: 'Profil "{n}" smazán.',
    toastProbeEst: "Odhad dle {b}: práh {s} MB/s (nenalezen vhodný vzorek).",
    toastProbeOk: "Změřeno Ø {m} MB/s ({n} soub.) → navržen práh {s} MB/s.",
    toastProbeErr: "Test prahu selhal.",
    toastOpenFolderErr: "Nepodařilo se otevřít složku: {e}",
    toastRevealErr: "Soubor nelze otevřít v Průzkumníku.",
    toastNoUnchecked: "Nejsou žádné nezaškrtnuté položky.",
    toastRemovedQ: "Odstraněno {n} položek z fronty.",
    toastClearedQ: "Fronta ze Scanu byla vyčištěna.",
    toastStartErr: "Nelze spustit operaci.",
    toastStartedQueue: "Spuštěna obnova z fronty Scanu (bez skenu).",
    toastStartedApply: "Spuštěna obnova (Refresh).",
    toastStartedDry: "Spuštěn test (Scan).",
    toastTrimErr: "TRIM nelze spustit.",
    toastTrimStarted: "Spuštěn TRIM na {d}",
    toastCopied: "Výpis zkopírován do schránky.",
    toastCopyErr: "Kopírování selhalo.",
    toastCopyEmpty: "Není co zkopírovat.",
    qTruncFmt: "  |  (zobrazeno prvních {shown} / {tot})",
    toastCsvLoadErr: "Načtení CSV selhalo.",
    toastCsvLoaded: "Baseline CSV načten: {n}",
    toastCsvSaved: "CSV uloženo: {p}",
    toastCsvErr: "Export CSV selhal.",
    toastPngNoData: "V grafu nejsou žádná data.",
    toastPngSaved: "PNG uloženo: {p}",
    toastPngErr: "Uložení PNG selhalo.",
    toastHistErr: "Nelze načíst historii: {e}",
    toastHistDelErr: "Chyba mazání logu.",
    toastLang: "Jazyk přepnut na češtinu.",
    helpHtml: `
      <div class="help-note">
        <strong>Poznámka k rychlosti po obnově (SLC / DRAM cache):</strong>
        Číslo zobrazené bezprostředně po přepisu/přesunu často těží z toho, že čerstvá data ještě leží v rychlé SLC nebo DRAM cache řadiče SSD. Data jsou přesto reálně přepsána do čerstvých NAND buněk a TRIM uvolní staré stránky. Skutečný ustálený stav ověříš dalším DRY-RUN měřením s odstupem (po TRIMu a restartu PC) a porovnáním přes <strong>Porovnat CSV</strong>.
      </div>
      <div class="help-card">
        <h3>Doporučený postup</h3>
        <ul>
          <li>Pro systémový disk <code>C:\\</code> a <code>TRIM</code> spusť program jako Správce (vpravo nahoře zelený štítek <strong>Správce</strong> a <code>Backup/Volume OK</code>).</li>
          <li>Nejprve vždy spusť <strong>Scan</strong> a podívej se na <strong>Graf měření</strong>. Studené soubory se uloží trvale do <code>ssd_gentle_refresh_queue.json</code> a zobrazí v záložce <strong>Fronta</strong>.</li>
          <li>V záložce <strong>Fronta</strong> můžeš položky filtrovat, řadit (např. nejpomalejší první) a odškrtnout to, co teď nechceš obnovovat.</li>
          <li>Přepni na <strong>Refresh</strong> a nech zapnutou volbu <strong>Jen ze Scanu</strong> — program obnoví jen vybrané soubory bez opakovaného skenu disku.</li>
          <li>Před <strong>Refresh</strong> zavři herní launchery, prohlížeče a aplikace zapisující na disk. Zámek fyzického disku navíc hlídá, aby neběžely dvě instance nad stejným SSD (např. <code>C:\\</code> a <code>D:\\</code> na <code>Disk 0</code>).</li>
<li>v9.19 · Heatmapa (512 oblastí NTFS + soubory a vývoj) je v záložce <strong>Heatmapa</strong> hned vedle Grafu měření. SSD Lab v horní liště obsahuje nastavení, historii/SMART, plánovač, obnovu a nápovědu. <strong>v4 System Safe</strong> je přímo v seznamu metod; spolu s experimentálním výběrem bloků vyžaduje nový Scan. Před obnovou zálohuj data.</li>
<li>Volba v1–v3 načte upravitelné přepínače. v4 uzamkne ochrany včetně SMART a výluk, vypne Full Refresh, Auto-TRIM a ignorování historie. Výchozí vrátí nastavení do režimu Scan a vypne plánování.</li>
          <li>Pro herní/datové disky nech <strong>v1 Bezpečný přepis</strong>, pro běžný systémový <code>C:\\</code> zvol <strong>v2 Systémový hybrid</strong>, pro přímý přesun <strong>v3 Čistý NTFS Move</strong> a pro maximální ochranu OS <strong>v4 System Safe</strong>. Po dokončení použij <strong>TRIM (defrag /L)</strong> nebo přepínač <strong>Auto-TRIM</strong>.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>Scan všech souborů · jen čtení</h3><p>V Pro pod režimem běhu zvol samostatné tlačítko. Čte dostupné soubory bez běžných filtrů. Pevné odkazy měří jednou. Přeskočené položky najdeš v Export CSV. Stav dokončení neznamená úplné pokrytí. Nepřepisuje frontu. Pro obnovu spusť běžný Scan.</p><h3>Scan a rozsah měření</h3><p>Scan měří soubory po filtrech. Poměr porovnává změřené bajty s obsazeným místem při startu. Nejde o procento dokončení. V SSD Lab → Latence a LBA vyber Celý oddíl pro čtení všech logických bloků zvolené jednotky včetně volného místa. Celý disk zahrne i jiné oddíly. Oba testy vyžadují správce a nevytvářejí frontu obnovy.</p><h3>Pro v12.0</h3><p>V Aktualizacích můžeš vytvořit stálou kopii a zástupce. Před instalací zavři ostatní instance a spusť bez oprávnění správce. Záloha se ukládá do sgr20.update-… vedle EXE. Vlevo vyber metodu V1–V4. Pro V4 ji zvol už před Scanem. Rozbalovací skupiny si pamatují stav, zámky označují pevné volby. Tlačítko Aktualizace vedle Výchozí otevře SSD Lab a ověří dostupnost nové verze na GitHubu. Stažení potvrzuješ zvlášť.</p>
<h3>Novinky v9.6–v13.0.1 WebView</h3>
        <ul>
          <li><strong>10.3</strong> EZ používá aktuální generaci a šířku PCIe i pro systémový svazek s V4. Scan i Quick Scan rozpoznají disk podle složky. Gen1–5 ×4 mají základ 400, 800, 1500, 2500 a 3500 MB/s. Užší linky mohou práh snížit. SATA, ATA a USB mají 250 MB/s. Bez generace se použije 1500 MB/s, bez šířky základ generace. Náhradní práh ověř v Pro.</li>
          <li><strong>10.2</strong> SSD Lab → Latence a LBA. Test celého zařízení je pouze pro čtení.</li>
          <li><strong>10.0.1</strong> V1–V4 kontrolují identitu souborů a svazku fronty. Po aktualizaci zopakuj Scan u položek bez ID.</li>
          <li><strong>10.0</strong> Aktualizace bez přihlášení v SSD Lab. Kontrola při spuštění je volitelná a výchozí stav je vypnuto.</li>
          <li><strong>9.19.11</strong> Rozlišení chyb SMART a chybějících údajů, samostatné vykázání zámků a hledání souvislého prostoru před přesunem.</li>
          <li><strong>9.19.10</strong> V4 kontroluje stáří fronty, SMART a údržbu před potvrzením. Kontrolu po restartu lze zapnout samostatně.</li>
          <li><strong>9.19.9</strong> V3 používá pouze NTFS Move. V2, V3 a V4 sdílejí kontrolu identity souboru a svazku, zámek během přesunu a kontrolu zbývajícího limitu před každým požadavkem. Při zapnutém SHA je před přesunem nutné úplné čtení. Po potvrzené neshodě SHA nebo závažné chybě čtení se další zápisy i Auto-TRIM zastaví. Ve V3 jsou standardně zapnuté volby Zopakovat zamčené soubory, Preferovat souvislé přesuny a Ověřit přesun clusterů. Druhý průchod zopakuje dočasný konflikt sdílení jen jednou. Při chybě výstupní kontroly lze v SSD Lab dokončit SHA bez dalšího přesunu. Kontrola clusterů porovnává umístění v NTFS, fyzické rozložení v NAND nezná. Přednost souvislých rozsahů nezaručuje snížení fragmentace. Pro starší frontu bez ID souborů spusť nový Scan. Při přerušeném přesunu se ukládají dokončené logické rozsahy. Při dalším spuštění V3 se pokračuje po ověření identity, SHA, rozsahů a aktuální mapy NTFS. Pokud údaje nejsou důvěryhodné, spusť nový Scan a prověř soubor. Volba Ignorovat historii u nově změřené fronty dovolí začít danou operaci znovu od začátku a může zvýšit zápisy. Čekající kontrola SHA má stále přednost.</li>
          <li><strong>9.19.8</strong> V2 používá V1 Replace pro běžná data a NTFS Move pro systémové cesty a pevné odkazy. Bez dostupného Move pokračuje jen s běžnými daty. Položky ze stávající fronty čekají na další pokus. Pro Move spusť program jako správce na místním NTFS. Volba „Zopakovat zamčené soubory“ je ve V2 výchozí. Na konci obnovy zopakuje jednou dočasné konflikty sdílení. Po dokončeném přesunu se opakuje pouze čtení a SHA-256. Nedokončenou kontrolu lze také spustit v SSD Lab v přehledu nedokončených operací tlačítkem „Dokončit ověření“. Tato kontrola nemění obsah cílového souboru. Při změně identity souboru zopakuj Scan. V2 kontroluje identitu, čas, velikost, skutečné rozsahy a zbývající limit před každým požadavkem Move. Pokud je SHA zapnuté, bez úplného vstupního otisku Move nezačne. Při chybě CRC, závažné chybě I/O nebo potvrzené neshodě SHA se běh ukončí bez Auto-TRIM. Před novým během prověř disk a zálohu. Výsledky a HTML report rozlišují metody a soubory čekající na kontrolu. Náhradní Move a druhý průchod se s ostatními řádky překrývají. Limit sleduje logický objem operací programu.</li>
          <li><strong>9.19.7</strong> V1 obnoví časy a atributy pod zámkem a před odstraněním zálohy zkontroluje čas změny, vytvoření a spravované atributy. Při chybě ohlásí konflikt a ponechá dostupné kopie. Historie používá ověřený čas změny. ReplaceFileW už neignoruje chyby přenosu oprávnění. Platí také pro výměnu souboru v hybridním režimu.</li>
          <li><strong>v9.19.2</strong> Metody obnovy přečíslovány intuitivně na <code>v1–v4</code> a režim <strong>System Safe</strong> přesunut z <em>SSD Lab</em> přímo do seznamu metod jako <strong>v4 System Safe</strong>.</li>
      <li><strong>v9.19.1</strong> Režim <em>Jen diagnostika</em> nyní rovnou zamyká a zašedí tlačítka <code>Refresh</code>, <code>TRIM</code>, <code>Auto-TRIM</code> i <code>+ TMP / + BAK</code>. Popisky rozhraní přejmenovány z <code>DRY-RUN</code> / <code>APPLY</code> na <code>Scan</code> / <code>Refresh</code>.</li>
      <li><strong>v9.19</strong> Po výměně se ověřuje i výsledný soubor. Při konfliktu zkontrolujte cesty v logu. Záložní složky se vynechávají.</li>
          <li><strong>Izolovaná záloha a atomický úklid (v9.18):</strong> záloha <code>ReplaceFileW</code> se ukládá do exkluzivního podadresáře vytvořeného přes <code>os.mkdir</code>, ověřuje se (<code>GetFileInformationByHandle</code> + <code>SHA-256</code>) a maže přes tentýž handle (<code>FILE_SHARE_READ</code> + <code>SetFileInformationByHandle(FileDispositionInfo)</code>) bez okna mezi zavřením a smazáním; při kolizi obnovy <code>1176</code>/<code>1177</code> zůstává ověřený <code>.tmp</code> zachován; zápisy z konfliktů se započítávají do <code>TBW</code> limitu na jednom místě; neúplný sken nepřepíše uloženou frontu ani s novými nálezy; chyba startu vlákna ručního/auto <code>TRIM</code> uvolní zámek i stav běhu.</li>
      <li><strong>Kryptografická uzávěrka auditu (v9.17):</strong> před smazáním zálohy <code>.ssdrefresh.bak</code> po <code>ReplaceFileW</code> se její obsah ověří přes <code>SHA-256</code> proti originálu (při zamčeném <code>FILE_SHARE_READ</code>); stav <code>unknown</code>/<code>missing</code> či nesoulad zachová obě verze a ohlásí <code>ReplaceConflictError</code> (CSV <code>conflict_post_replace</code>); recovery pro chyby <code>1176</code>/<code>1177</code> používá <code>os.rename</code> (nepřepíše mezitím vzniklý soubor); publikace a start workeru i <code>TRIM</code> probíhají pod jedním zámkem s kontrolou <code>_closing</code> (a <code>_shutdown_graceful</code> čeká i na <code>_starting</code>); nečitelné podsložky se evidují a chrání uloženou frontu před vymazáním.</li>
          <li><strong>Finální uzávěrka auditu (v9.16):</strong> přidána konstanta <code>ERROR_FILE_EXISTS = 80</code>, unikátní záloha <code>lpBackupFileName</code> v <code>ReplaceFileW</code> (zachová i úpravu z posledního okna před výměnou a při konfliktu ji ponechá na disku), zarovnání TBW rozpočtu na velikost clusteru i pro přímý <code>NTFS Move</code>, ochrana před spuštěním <code>Move</code>/<code>TRIM</code>/teploty na hostitelském disku při připojení svazku do složky, opětovná kontrola <code>_closing</code> pod zámkem před startem workeru (zavření okna se odloží při živém vlákně), oprava dvojitého započtení SLC pauzy u částečného <code>Move</code> a propagace chyby <code>os.scandir</code> kořene pro ochranu uložené fronty.</li>
          <li><strong>Regresní audit P0–P2 (v9.15):</strong> unikátní <code>.tmp</code> s <code>CREATE_NEW</code> (nikdy nepřepíše ani nesmaže cizí <code>.tmp</code>), opětovná kontrola identity/velikosti/odkazů zdroje před každým pokusem <code>ReplaceFileW</code>, přepočet TBW před hybridním fallbackem, oddělení post-Replace <code>lstat</code> od výměny, jednotné písmeno disku z <code>real_root</code> pro Move/teplotu/Auto-TRIM, oprava <code>_shutdown_done</code> při živém workeru, průběžné SLC/tepelné pauzy uvnitř velkých souborů, zachování uložené cesty v UI, oprava <code>vol_ctx=None</code> logu, ochrana fronty při OneDrive skipu či chybě skenu, účtování přesunutých bajtů při Stop během post-Move SHA, ochrana <code>OverflowError</code> u TBW limitu a přesnější text u <code>ReplaceFileW 1177</code> i stopnutí <code>TRIM</code>.</li>
          <li><strong>Kompletní audit stability a kompatibility (v9.14):</strong> detekce souborového systému (<code>NTFS</code>/<code>ReFS</code>/<code>exFAT</code>/<code>FAT32</code>), bezpečné <code>hybrid</code> → <code>replace</code> bez Správce/na ne-NTFS, <code>SetErrorMode</code>, zpřísněné IOCTL sondy řadičů + ATA status a <code>GENERIC_READ|WRITE</code> pro SATA/USB SMART jako Správce, oprava <code>Global\</code> mutex DACL a timeoutu, fallback do <code>%LOCALAPPDATA%</code> při read-only složce, izolovaná WebView2 složka pro více instancí, <code>MessageBoxW</code> při chybějícím WebView2, <code>EnumWindows</code> dle PID, odstranění <code>WRITE_THROUGH</code> bouří na USB, ochrana proti symlink TOCTOU, cloudovým souborům a <code>Infinity</code> smyčce v grafu.</li>
          <li><strong>EZ / Pro režim + vylepšení (v9.13):</strong> přepínač <code>EZ | Pro</code> v horní liště (uložen v <code>config.json</code>), automatický návrh profilu po kliknutí na kartu disku v režimu <code>EZ</code>, instantní stylovaný S.M.A.R.T. tooltip místo pomalého Windows <code>title</code>, skutečný jádrový mutex <code>Global\\SSDGentleRefresh_Disk_&lt;N&gt;</code> (<code>CreateMutexW</code> s fallbackem <code>Local\\</code>) a varování při S.M.A.R.T. problémech před <code>APPLY</code>.</li>
          <li><strong>Oprava vypnutí tepelné pojistky (v9.12):</strong> opraven HTML5 bug v řádku <em>Tepelná pojistka</em> (dva <code>&lt;input&gt;</code> elementy uvnitř jednoho <code>&lt;label&gt;</code> způsobovaly, že kliknutí na přepínač i text vždy přesměrovalo fokus do políčka teploty <code>70</code> místo přepnutí pojistky). Při vypnuté pojistce teď log a status ukazují čistě <code>SLC pauza</code>.</li>
          <li><strong>S.M.A.R.T. zdraví a statistiky (v9.11):</strong> na každé kartě disku je zobrazen barevný štítek zdraví (<code>♥ %</code>) a po najetí myši přehled celkového čtení/zápisu (<code>TB</code>), provozních hodin, zapnutí, nečekaných vypnutí, rezervy a chyb médií (NVMe Log <code>0x02</code> + vybrané SATA/USB atributy).</li>
          <li><strong>Opravy v9.10:</strong> nativní Win32 kopírování do schránky (funguje i v WebView2), progress bar na <code>100 %</code> u <code>approx</code>/<code>indeterminate</code>/<code>TRIM</code>, ukládání světlého/tmavého motivu do <code>config.json</code>, oprava OneDrive podsložek, validace PNG/CSV/<code>.jsonl</code> a uzamčení tlačítek fronty/historie za běhu.</li>
          <li><strong>Balíček podpory pro všechna SSD (v9.9):</strong> NVMe Gen3/4/5, SATA/AHCI (<code>SMART_RCV_DRIVE_DATA</code> + <code>ATA_PASS_THROUGH</code>), USB/externí SSD (<code>SAT-16</code>), detekce <code>SSD</code> vs <code>HDD</code>, zdraví NVMe (opotřebení %, rezerva %, TBW, chyby), profily <code>Gen3</code>/<code>SATA</code> a tlačítko <strong>Diag</strong> pro kopírovatelný report.</li>
          <li><strong>CS / EN přepínač jazyků</strong> v horní liště — přeloží rozhraní, nápovědu, graf, dialogy i výstup operací (volba se ukládá do <code>ssd_gentle_refresh_config.json</code>).</li>
          <li><strong>Tepelná pojistka NVMe</strong> (výchozí 70 °C, hystereze 10 °C) — běží navíc k pravidelné 10s SLC pauze po každých 32 GiB (ta zůstává aktivní vždy).</li>
          <li><strong>Perzistentní fronta, vlastní profily, Porovnat CSV, zoom grafu (kolečko/tažení) &amp; klik na bod → Průzkumník, návrh prahu Auto, Auto-TRIM</strong>.</li>
          <li><strong>Auditovaný engine v8.6:</strong> zachování rozšířených atributů NTFS, záchrana <code>ReplaceFileW 1175/1176/1177</code>, striktní ochrana hardlinků ve <code>V1</code>, cesty &gt; 260 znaků, okamžité přerušení <code>defrag /L</code>.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>Co na živém C:\\ nepřesune ani v12.0</h3>
        <ul>
          <li><code>pagefile.sys</code>, <code>hiberfil.sys</code>, <code>swapfile.sys</code> a pevná metadata NTFS (<code>$MFT</code>, <code>$Boot</code>, <code>$LogFile</code>, VSS).</li>
          <li>Residentní mini-soubory (&lt; ~700 B uvnitř <code>$MFT</code>), NTFS komprimované, sparse a EFS šifrované soubory.</li>
          <li>Skrytý oddíl EFI (FAT32 mimo C:\\).</li>
        </ul>
      </div>`,
  },
  en: {
    brandSub: "Auditováno GPT-6.3 Astra",
    checkingRights: "Checking rights...",
    admin: "Administrator",
    stdUser: "Standard user",
    noShort: "NO",
    themeTitle: "Switch light / dark theme",
    btnDiag: "Diag",
    btnDiagTitle: "Read-only diagnostics for all drives and SMART probes (copyable report)",
    diagTitle: "Drive Diagnostics (read-only)",
    diagCopy: "Copy report",
    diagLoading: "Running read-only diagnostics...",
    diagErr: "Diagnostics failed.",
    btnDrives: "↻ Drives",
    btnDrivesTitle: "Refresh drive temperatures and capacity",
    secTarget: "Target drive / folder",
    targetPlaceholder: "C:\\ or folder path",
    hintTarget: "Choose an entire local volume (e.g. C:\\) or a specific folder. Clicking a drive card above fills the path automatically.",
    btnBrowse: "Browse",
    hintBrowse: "Opens a folder picker for a targeted scan or refresh.",
    secMode: "Run mode",
    segDry: "Scan (read)",
    hintSegDry: "Scan: Safe read-only benchmark with zero writes. Bypasses Windows RAM cache, plots the graph, and saves cold files to the queue for Refresh.",
    segApply: "Refresh (write)",
    hintSegApply: "Refresh: Actually refreshes slow files into fresh NAND cells (requires confirmation). Skips re-scanning when the queue is active.",
    hintQueueCard: "Uses only cold files captured by the last smart Scan without re-scanning the drive. Unfinished or TBW-capped items stay in the queue.",
    btnClearQueueTitle: "Clear Scan queue",
    secPresets: "Quick profiles",
    btnSaveProf: "+ Save",
    hintSaveProf: "Saves current settings as a custom named profile in ssd_gentle_refresh_config.json.",
    hintPreG5: "Gen5 data/game SSD (e.g. Crucial T700): 3500 MB/s threshold, min 8 MiB, v1 Safe Replace.",
    hintPreG4: "Gen4 / HMB data SSD (e.g. Lexar NM790, KC3000): 2500 MB/s threshold, min 8 MiB, v1 Safe Replace.",
    hintPreG3: "Gen3 NVMe SSD: 1500 MB/s threshold, min 8 MiB, v1 Safe Replace.",
    hintPreSata: "SATA SSD (2.5\" / M.2 SATA): 250 MB/s threshold, min 4 MiB, v1 Safe Replace.",
    resetLabel: "Defaults",
    togSmart: "Require SMART checks",
    togExclude: "System exclusions",
    togMapping: "Verify cluster relocation",
    hintMapping: "Check NTFS cluster locations against the requested targets. This does not measure NAND placement.",
    togContiguous: "Prefer contiguous moves",
    hintContiguous: "Look for free runs across bitmap byte boundaries before reducing the request.",
    togRetryLocked: "Retry locked files",
    hintRetryLocked: "Retry temporary sharing locks once at the end of Refresh. After a completed move only SHA verification is retried.",
    togFallback: "v2 · Fall back to Move",
    hintSmart: "Blocks refresh on SMART warnings or missing health and temperature readings.",
    hintExclude: "Skips selected databases, VM disks, mail, registry, update and browser files.",
    hintFallback: "Allows Move on selected v2 Replace errors. System files use Move directly.",
    group_db: "Databases and journals",
    group_vhd: "VHD / VHDX disks",
    group_vm: "Virtual machines and snapshots",
    group_mail: "Outlook PST / OST",
    group_browser: "Browser profiles",
    group_registry: "Registry and transaction logs",
    group_updates: "Windows Update cache",
    groupTitle: "Select exclusion groups",
    groupNote: "Name and path filters include closed files. Registry also covers *.log, *.log1 and *.log2. Add custom patterns in SSD Lab.",
    hintPreOS: "OS C: uses v4 System Safe with mandatory safeguards.",
    hintPreFull: "Full v3 refresh with SHA-256 verification and no benchmark.",
    hintVerifySha: "Checks content before and after Move. Replace always verifies SHA-256.",

    btnDelProfTitle: "Delete selected custom profile",
    customProfOpt: "Custom profiles...",
    secMethod: "Refresh method",
    hintMethod: "v1 = .tmp copy + SHA-256 + ReplaceFileW (games/data). v2 = v1 for data + NTFS Move for Windows/WinSxS/locked. v3 = pure NTFS Move without .tmp. v4 System Safe = Move only + mandatory SHA-256, Anti-jitter, SMART, thermal & system exclusions (requires completed v4 Scan and Admin).",
    optReplace: "v1 Safe Replace (.tmp copy + SHA-256 — games/data)",
    optHybrid: "v2 System Hybrid (Windows/WinSxS + v1 for data)",
    optMove: "v3 Pure NTFS Move (FSCTL_MOVE_FILE for all)",
    optSafe: "v4 System Safe (for C:\\ — Move only + strict guards)",
    lblThresh: "Avg (MB/s)",
    hintProbe: "Runs a quick read-only probe (NO_BUFFERING, max 3 files) and suggests ~45% of typical SSD speed.",
    hintThresh: "Files slower than this average (or with P5 below 60%) are marked cold. Recommended: 40–50% of typical SSD speed.",
    lblMinSize: "Min size (MiB)",
    hintMinSize: "Keep 4–8 MiB for smart scans (small files are skewed by NTFS overhead). Set 0 for Full Refresh.",
    lblTbw: "TBW limit (GiB)",
    hintTbw: "Safety write cap per run. Next run resumes seamlessly via the .jsonl log.",
    lblBlock: "Block (1–256 MiB)",
    hintBlock: "Aligned transfer block size (NO_BUFFERING) and NTFS Move chunk. 16 MiB is ideal for NVMe.",
    secWhat: "What & how to refresh",
    togSystem: "System folders (Windows, WinSxS)",
    hintSystem: "Include Windows, WindowsApps, Recovery, Config.Msi, MSOCache and PerfLogs. Program Files remains included when off. Scan again after changing scope.",
    togFull: "Full Refresh (skip speed test)",
    hintFull: "Skips benchmarking and refreshes all matching files without rewriting free space or breaking TRIM.",
    togVerifySha: "Verify SHA-256 on NTFS Move",

    togAvgOnly: "Average only (avg), ignore P5",
    hintAvgOnly: "Checks only avg < threshold and ignores single P5 block dips. Useful to avoid rewriting fast files for one slow block.",
    togAutoTrim: "Auto-TRIM after Refresh completes",
    hintAutoTrim: "Automatically runs TRIM (defrag /L) after Refresh completes successfully (requires Admin and local volume).",
    secFilters: "Filters & TBW protection",
    togJitter: "False-dip filter (Anti-jitter)",
    hintJitter: "Re-tests slow zones (multiple zones for large files) on P5 or Avg dips to avoid wasting TBW on background spikes.",
    togThermal: "Thermal guard",
    thermalInputTitle: "Max temp °C (45–95)",
    hintThermal: "At the limit, regular Scan and Refresh pause until 10 °C below it. Stop also works during cooling. After 15 minutes or loss of the sensor during cooling, the run stops.",
    togOneDrive: "Skip entire OneDrive",
    hintOneDrive: "Online-only and offline files are never downloaded. This also skips local OneDrive folders incl. 'OneDrive - ...' and root selection.",
    togIgnoreLog: "Ignore history (.jsonl)",
    hintIgnoreLog: "Disables skipping previously refreshed files recorded in ssd_gentle_refresh_log.jsonl.",
    defaultHint: "Hover over any setting or toggle for a clear explanation.",
    btnStartDry: "▶ Start Scan",
    btnStartQueue: "▶ Refresh from Scan",
    btnStartApply: "▶ Start Refresh",
    btnPause: "⏸ Pause",
    btnResume: "▶ Resume",
    btnStop: "■ Stop",
    btnFolder: "📂 Folder",
    btnFolderTitle: "Open application and log folder",
    kpiScanned: "Scanned",
    kpiCold: "Target / cold",
    kpiRefreshed: "Refreshed",
    kpiJitter: "Jitter saved",
    kpiSkipped: "Unmoved / skipped",
    kpiErrors: "Errors",
    kpiErrNoSha: "No SHA: {n}",
    kpiErrSeeLog: "See log / graph",
    readyDot: "Ready.",
    readyToRun: "Ready to run",
    processing: "Processing...",
    processedGib: "Processed {g} GiB",
    doneGib: "Done · {g} GiB",
    filesShort: "files",
    etaPaused: "ETA: paused",
    tabGraph: "📈 Measurement Graph",
    tabHeatmap: "🗺 Heatmap",
    tabQueueFmt: "🗂 Queue ({n})",
    tabConsole: "📋 Operation Log",
    tabHistory: "🕒 History (.jsonl)",
    tabHelp: "? Help",
    gAxisGib: "X-axis: GiB",
    gAxisIdx: "Order (#)",
    gAfter: "After refresh",
    gThresh: "Thresholds",
    gOnlyCold: "Only cold/refreshed/errors",
    btnResetZoom: "Reset zoom",
    btnCompareCsv: "Compare CSV",
    btnCompareCsvTitle: "Loads a previous Scan CSV and draws it as baseline",
    btnClearCompareTitle: "Hide CSV comparison",
    btnExportCsv: "Export CSV",
    btnSavePng: "Save PNG",
    graphSummaryFmt: "Min avg: {minA}  |  Mean avg: {meanA}  |  Max avg: {maxA}  |  Min P5: {minP5}  |  After refresh: {after}  |  Points: {pts}",
    ptsInGraph: "{tot} ({inG} plotted)",
    chartEmpty: "No measurement data yet. Start Scan or Refresh — the graph plots live.",
    chartFilterEmpty: "Filter 'Only cold/refreshed/errors' matched no points (or Full Refresh is running without measurements).",
    axisXGib: "Scanned data volume (GiB)",
    axisXIdx: "Measured file order (#)",
    threshAvgLbl: "Avg threshold {v} MB/s",
    threshP5Lbl: "P5 threshold {v} MB/s",
    legAvg: "Avg speed",
    legP5: "P5 blocks",
    legCold: "Cold",
    legAfter: "After refresh",
    legBaseline: "Baseline CSV",
    legErr: "Error",
    targetLbl: "Target: {p}",
    tipOk: "OK (fast)",
    tipCold: "COLD",
    tipJitter: "JITTER (skipped)",
    tipRefreshed: "REFRESHED ({e})",
    tipErr: "ERROR ({e})",
    tipAfter: "After refresh: {v} MB/s{g}",
    tipFooter: "Click = Explorer · Wheel/drag = zoom",
    queueCardTitle: "From Scan: {cnt} files ({gib} GiB)",
    queueStopTag: " · incomplete",
    queueDiskTag: " · saved",
    queueSearchPh: "Filter queue by path...",
    qSortAvg: "Sort: Slowest avg",
    qSortP5: "Sort: Slowest P5",
    qSortSizeDesc: "Sort: Largest",
    qSortSizeAsc: "Sort: Smallest",
    qSortPath: "Sort: Path A–Z",
    qBtnAll: "All",
    qBtnNone: "None",
    qBtnInvert: "Invert",
    qBtnRemoveUnchecked: "Remove unchecked",
    qEmpty: "Queue is empty. Run a smart Scan — it saves to ssd_gentle_refresh_queue.json.",
    qMetaFmt: "Selected: {sel} / {tot} files ({selG} / {totG} GiB)  |  Target: {tgt}  |  Threshold: {thr} MB/s  |  Saved on disk",
    qColTrigger: "Trigger",
    qColSize: "Size",
    qColPath: "Path (click = Explorer)",
    qRevealTitle: "Click to reveal file in Explorer",
    logAll: "All",
    logOk: "Refreshed",
    logWarn: "Warnings",
    logErr: "Errors",
    btnCopy: "Copy",
    btnClear: "Clear",
    histSearchPh: "Filter by path or status...",
    btnHistRefresh: "↻ Refresh",
    btnHistDelete: "Delete .jsonl",
    histCountFmt: "Shown {shown} / {tot}",
    hColTime: "Time",
    hColStatus: "Status",
    hColSize: "Size",
    hColSpeed: "Before → After",
    hColPath: "Path",
    modalCancel: "Cancel",
    modalContinue: "Continue",
    modalSave: "Save",
    saveProfTitle: "Save custom profile",
    saveProfBody: "Current settings (method, threshold, TBW, guards) will be saved to ssd_gentle_refresh_config.json.",
    saveProfPh: "e.g. Games D: quiet",
    delHistTitle: "Delete history (.jsonl)?",
    delHistBody: "Permanently deletes ssd_gentle_refresh_log.jsonl. The next run starts fresh.",
    delHistBtn: "Delete log",
    applyTitle: "Confirm live refresh (Refresh)",
    applyQueueTitle: "Confirm refresh from Scan queue",
    applyBtn: "Start Refresh",
    applyQueueBtn: "Refresh from Scan",
    spaceWarn: "Free-space warning: Only {f} GiB free on {d} (v1 Safe Replace needs space for a temporary .tmp copy).",
    yes: "YES",
    no: "NO",
    extraLineFmt: "Thermal guard: {th} | Auto-TRIM: {at}",
    qWarnStopped: "Note: Previous run/Scan did not finish — queue contains only captured/remaining items.",
    qWarnMethod: 'Note: Scan used method "{a}", Refresh is now set to "{b}".',
    qWarnTarget: "Note: The queue target ({a}) will be processed, not the current input ({b}).",
    qWarnAvgOnly: "AVG-ONLY mode: queued files with avg >= original threshold will be skipped (kept in queue).",
    qApplyBody: "Source: Scan queue ({sel} / {tot} selected files, {gib} GiB)\nTarget: {tgt}\nMethod: {method} | Order: {order}\nTBW limit: {tbw} GiB | Block: {blk} MiB\n{extra}\n\nEach file is re-verified before writing (existence, size, mtime, cloud, hardlinks).{warns}\n\nSave your work and close disk-heavy apps before starting.",
    applyModeFull: "FULL REFRESH (refreshes all matching files)",
    applyModeAvg: "SMART — average only (avg < {t} MB/s, P5 ignored)",
    applyModeSmart: "SMART (avg < {t} MB/s or P5 < 60%)",
    applyBody: "Target: {tgt}\nMethod: {method}\nSelection: {mode}\nSystem folders: {sys}\nMin size: {min} MiB | TBW limit: {tbw} GiB\n{extra}{space}\n\nSave your work and close disk-heavy apps before starting.",
    p5Off: "P5: off",
    p5Invalid: "invalid",
    csvRowsFmt: "CSV: {n} rows",
    cmpMatchedFmt: "Compare ({name}): matched {m} files  |  Baseline avg {ba} → Current avg {ca} MB/s ({s}{dm} MB/s, {s}{dp}%)  |  Improved: {imp} · Regressed: {reg}",
    cmpNoMatchFmt: "Compare ({name}): {tot} baseline points (no matching paths in current graph).",
    drvLocal: "Local drive",
    drvDisk: "Disk {n}",
    drvAlignWarn: "⚠ Align.",
    drvAlignWarnTitle: "Partition is not aligned to the physical sector boundary",
    drvTipBus: "Interface: {b}",
    drvTipPcie: "PCIe: {cur} (max {max} · {gts})",
    drvTipPcieSimple: "PCIe: {cur} ({gts})",
    drvTipUnaligned: "MISALIGNED (offset {o} B)",
    drvTipAligned: "aligned (offset {o} B)",
    drvTipSectors: "Sectors: {l} B log. / {p} B phys. ({f}) · {a}",
    drvTipSensors: " · Sensors: {s}",
    drvTipWarn: "warn {v}°C",
    drvTipCrit: "crit {v}°C",
    drvTipTemp: "Temp: {t}°C{lim}{sens}",
    drvTipTempNA: "Temp: unavailable (controller did not report a sensor; click Diag or try Admin)",
    drvTipType: "Media type: {m}",
    drvTipHealth: "S.M.A.R.T. health: {h}%{extra}",
    drvTipHealthNvmeMeta: " (wear {u}% · spare {s}%{thr})",
    drvTipSpareThr: ", threshold {t}%",
    drvTipRead: "Total read: {tb} TB",
    drvTipWrite: "Total written: {tb} TB",
    drvTipPoh: "Power-on: {h} h",
    drvTipCycles: "Power cycles: {c}",
    drvTipUnsafe: "Unsafe shutdowns: {u}",
    drvTipErr: "Media errors: {e}",
    drvTipErrLog: "Error log entries: {n}",
    drvTipCritWarn: "⚠ NVMe Critical Warning: {w}",
    drvTipSmartNA: "S.M.A.R.T.: unavailable (try Diag or Admin)",
    drvHealthTitle: "S.M.A.R.T. health: {h}%",
    modeEz: "Wizard",
    modeAdv: "Pro",
    modeEzTitle: "Simple mode (safe defaults)",
    modeAdvTitle: "Advanced mode (all controls)",
    ezSafeTitle: "Safe automatic defaults",
    ezSafeDesc: "Click a drive card above — EZ mode picks a matching profile automatically. Your Pro settings stay untouched.",
    ezPillTherm: "70 °C guard",
    ezPillBlk: "16 MiB block",
    toastEzAutoProf: "EZ: drive {d} → {p} profile ({s} MB/s).",
    toastEzHdd: "EZ: {d} is an HDD — profile was not auto-changed.",
    dtSecDev: "Device",
    dtSecSmart: "S.M.A.R.T. data",
    dtLblType: "Media type",
    dtLblBus: "Interface",
    dtLblPcie: "PCIe link",
    dtLblSec: "Sectors",
    dtLblAlign: "Alignment",
    dtLblTemp: "Temperature",
    dtLblSens: "Sensors",
    dtLblLim: "Limits",
    dtLblHealth: "Health",
    dtLblWear: "Wear used",
    dtLblSpare: "Spare",
    dtLblRead: "Total read",
    dtLblWrite: "Total written",
    dtLblPoh: "Power-on time",
    dtLblCycles: "Power cycles",
    dtLblUnsafe: "Unsafe shutdowns",
    dtLblErr: "Media errors",
    dtLblErrLog: "Error log entries",
    smartWarnCrit: "S.M.A.R.T. WARNING: NVMe Critical Warning {w} on {d} — back up data before Refresh!",
    smartWarnErr: "S.M.A.R.T. WARNING: Drive {d} reports media errors / reallocated sectors ({e}) — back up before Refresh!",
    smartWarnSpare: "S.M.A.R.T. WARNING: Drive {d} has low spare blocks ({s}%, threshold {t}%).",
    smartWarnHealth: "S.M.A.R.T. WARNING: Drive {d} has reduced health ({h}%) — consider backing up before heavy writes!",
    hddWarn: "HDD WARNING: Drive {d} reports rotational seek penalty (mechanical HDD) — this tool is designed for flash SSDs!",
    usbWarn: "USB note: External USB SSD {d} — v1 Safe Replace is recommended; TRIM may not pass through some USB bridges.",
    drvUsed: "Used {u} GiB ({p}%)",
    drvFree: "Free {f} GiB",
    toastPreset: "Profile applied.",
    toastProfSaved: 'Profile "{n}" saved.',
    toastProfLoaded: 'Profile "{n}" loaded.',
    toastProfPick: "Select a profile to delete.",
    toastProfDeleted: 'Profile "{n}" deleted.',
    toastProbeEst: "Estimate for {b}: threshold {s} MB/s (no suitable sample file found).",
    toastProbeOk: "Measured avg {m} MB/s ({n} files) → suggested threshold {s} MB/s.",
    toastProbeErr: "Threshold probe failed.",
    toastOpenFolderErr: "Could not open folder: {e}",
    toastRevealErr: "Cannot open file in Explorer.",
    toastNoUnchecked: "There are no unchecked items.",
    toastRemovedQ: "Removed {n} items from queue.",
    toastClearedQ: "Scan queue cleared.",
    toastStartErr: "Cannot start operation.",
    toastStartedQueue: "Started Refresh from Scan queue (no re-scan).",
    toastStartedApply: "Started Refresh.",
    toastStartedDry: "Started Scan.",
    toastTrimErr: "Cannot start TRIM.",
    toastTrimStarted: "Started TRIM on {d}",
    toastCopied: "Log copied to clipboard.",
    toastCopyErr: "Copy failed.",
    toastCopyEmpty: "Nothing to copy.",
    qTruncFmt: "  |  (showing first {shown} / {tot})",
    toastCsvLoadErr: "Failed to load CSV.",
    toastCsvLoaded: "Baseline CSV loaded: {n}",
    toastCsvSaved: "CSV saved: {p}",
    toastCsvErr: "CSV export failed.",
    toastPngNoData: "No data in graph.",
    toastPngSaved: "PNG saved: {p}",
    toastPngErr: "PNG save failed.",
    toastHistErr: "Cannot load history: {e}",
    toastHistDelErr: "Failed to delete log.",
    toastLang: "Language switched to English.",
    helpHtml: `
      <div class="help-note">
        <strong>Note on post-refresh speeds (SLC / DRAM cache):</strong>
        Numbers shown immediately after rewriting/moving often benefit from freshly written data still sitting in the SSD's fast SLC or DRAM cache. The data is still genuinely rewritten into fresh NAND cells and TRIM frees old pages. Verify steady-state speed with a later DRY-RUN (after TRIM and a reboot) using <strong>Compare CSV</strong>.
      </div>
      <div class="help-card">
        <h3>Recommended workflow</h3>
        <ul>
          <li>For system drive <code>C:\\</code> and <code>TRIM</code>, run the app as Administrator (green <strong>Administrator</strong> badge and <code>Backup/Volume OK</code> in the top bar).</li>
          <li>Always run <strong>Scan</strong> first and review the <strong>Measurement Graph</strong>. Cold files are saved persistently to <code>ssd_gentle_refresh_queue.json</code> and shown in the <strong>Queue</strong> tab.</li>
          <li>In the <strong>Queue</strong> tab, filter, sort (e.g. slowest first), and uncheck any files you do not want to refresh right now.</li>
          <li>Switch to <strong>Refresh</strong> and keep <strong>From Scan</strong> enabled — only selected cold files will be refreshed without re-scanning the drive.</li>
          <li>Close game launchers, browsers, and disk-heavy apps before <strong>Refresh</strong>. The physical-disk lock also blocks running two instances on the same SSD (e.g. <code>C:\\</code> and <code>D:\\</code> on <code>Disk 0</code>).</li>
<li>v9.19 · The 512-region NTFS heatmap (plus files &amp; trends) lives in the <strong>Heatmap</strong> tab right next to Measurement Graph. Open SSD Lab in the header for settings, history/SMART, schedules, recovery and help. <strong>v4 System Safe</strong> is now directly in the Method dropdown; together with experimental block selection it requires a new Scan. Back up your files before Refresh.</li>
<li>v1–v3 load editable switches. v4 locks safeguards including SMART and exclusions and disables Full Refresh, Auto-TRIM and bypassing history. Defaults resets settings to Scan and disables scheduling.</li>
          <li>Use <strong>v1 Safe Replace</strong> for game/data drives, <strong>v2 System Hybrid</strong> for general <code>C:\\</code>, <strong>v3 Pure NTFS Move</strong> for direct cluster move, or <strong>v4 System Safe</strong> for strict OS protection. Run <strong>TRIM (defrag /L)</strong> (or enable <strong>Auto-TRIM</strong>) afterwards.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>Scan all files · read only</h3><p>Use the separate button under Run mode in Pro. It reads accessible files without regular filters. Hard links are counted once. Export CSV lists skipped entries. Finishing does not guarantee full coverage. The queue stays unchanged. Run a regular Scan before Refresh.</p><h3>Scan scope</h3><p>Scan measures eligible files. The ratio compares measured bytes with space used at startup, not job progress. SSD Lab → Latency and LBA → Whole partition reads all logical blocks in the selected partition including free space. Whole disk also includes other partitions. Both require administrator rights and leave the refresh queue untouched.</p><h3>Pro v12.0</h3><p>Updates can create a stable copy and shortcuts. Close other instances and run without elevation before installing. Backups are stored under sgr20.update-… next to the EXE. Select V1–V4 on the left. Choose V4 before scanning. Sections remember their state and locks mark fixed settings. Updates next to Defaults opens SSD Lab and checks GitHub. Downloading requires a separate click.</p>
<h3>New in v9.6–v13.0.1 WebView</h3>
        <ul>
          <li><strong>10.3</strong> The wizard uses active PCIe generation and width even on the V4 system volume. Scan and Quick Scan resolve folders to volumes. Gen1–5 ×4 thresholds are 400, 800, 1500, 2500 and 3500 MB/s. Narrow links may lower them. SATA, ATA and USB use 250 MB/s. Missing generation uses 1500 MB/s, missing width uses the generation default. Review fallback values in Pro.</li>
          <li><strong>10.2</strong> SSD Lab → Latency and LBA. Whole-device testing is read only.</li>
          <li><strong>10.0.1</strong> V1–V4 check queued file and volume identity. Scan again for entries without an ID.</li>
          <li><strong>10.0</strong> Account-free updates in SSD Lab. Startup checks are optional and off by default.</li>
          <li><strong>9.19.11</strong> Separate SMART faults from missing readings, count locked files separately and look ahead for contiguous space.</li>
          <li><strong>9.19.10</strong> V4 checks queue age, SMART and maintenance before confirmation. Reboot checks work independently.</li>
          <li><strong>9.19.9</strong> V3 uses NTFS Move only. V2, V3 and V4 share file and volume identity checks, file locking and per-request write budget enforcement. Enabling SHA requires a complete read before relocation. Confirmed hash mismatches and serious read errors stop further writes and Auto-TRIM. Retry locked files, Prefer contiguous moves and Verify cluster relocation default to on in V3. Temporary sharing violations are retried once. Pending SHA checks can be completed in SSD Lab without rewriting data. Verification checks NTFS locations only. It cannot determine NAND placement. Preferring contiguous runs does not guarantee fewer fragments. Rescan legacy queues without file identities. Interrupted moves record completed logical ranges. On a subsequent V3 run the application checks identity, SHA, ranges and the current NTFS mapping before resuming. If the checkpoint is unverifiable, rescan and inspect the file. Ignore history with a newly scanned queue allows restarting the operation from scratch, potentially increasing writes. Pending SHA verification still takes priority.</li>
          <li><strong>9.19.8</strong> V2 keeps V1 Replace for regular data and NTFS Move for system paths and hard links. If Move is unavailable only ordinary data is processed. Existing queue entries requiring Move are retained. Run as administrator on local NTFS for Move. “Retry locked files” defaults to on in V2. Temporary sharing conflicts get one more attempt at the end of Refresh. After a successful move only reading and SHA-256 are retried. Use “Finish verification” in the SSD Lab recovery list to check pending files without rewriting them. Run Scan again if file identity changes. V2 checks file identity, timestamp, size, actual extents and remaining write budget before issuing moves. With SHA enabled a complete input hash is required. CRC errors, serious I/O errors or confirmed hash mismatches stop the run and prevent Auto-TRIM. Check disk health and backups before another run. Results and HTML reports distinguish methods and pending checks. Fallback and second-pass counts overlap other rows. The budget tracks logical operations requested by the program.</li>
          <li><strong>9.19.7</strong> V1 restores timestamps and attributes under the verification lock and checks creation time, modification time and managed attributes before deleting the backup. On failure it reports a conflict and keeps available copies. History uses the verified modification time. ReplaceFileW no longer ignores permission merge errors. This also applies to the replace step in hybrid mode.</li>
          <li><strong>v9.19.2</strong> Refresh methods renumbered intuitively to <code>v1–v4</code> and <strong>System Safe</strong> moved from <em>SSD Lab</em> into the Method dropdown as <strong>v4 System Safe</strong>.</li>
      <li><strong>v9.19.1</strong> <em>Diagnostics only</em> mode now visibly disables <code>Refresh</code>, <code>TRIM</code>, <code>Auto-TRIM</code>, and <code>+ TMP / + BAK</code>. UI labels renamed from <code>DRY-RUN</code> / <code>APPLY</code> to <code>Scan</code> / <code>Refresh</code>.</li>
      <li><strong>v9.19</strong> The destination is verified after replacement. Check the logged paths if a conflict occurs. Backup directories are excluded.</li>
          <li><strong>Isolated backup &amp; handle-bound cleanup (v9.18):</strong> <code>ReplaceFileW</code> backup lives in an exclusive per-operation directory created with <code>os.mkdir</code>, is verified (<code>GetFileInformationByHandle</code> + <code>SHA-256</code>) and deleted on the very same handle (<code>FILE_SHARE_READ</code> + <code>SetFileInformationByHandle(FileDispositionInfo)</code>) with no close-then-delete window; <code>1176</code>/<code>1177</code> recovery collisions keep the verified <code>.tmp</code> intact; bytes written before any conflict/error count toward the <code>TBW</code> budget in one place; incomplete scans preserve the saved queue even when partial hits exist; manual/auto <code>TRIM</code> thread-start failures cleanly reset running state and release locks.</li>
      <li><strong>Cryptographic audit closure (v9.17):</strong> before deleting the <code>.ssdrefresh.bak</code> backup after <code>ReplaceFileW</code>, its contents are verified via <code>SHA-256</code> under a <code>FILE_SHARE_READ</code> handle; <code>unknown</code>/<code>missing</code> backup state or mismatch keeps both versions and raises <code>ReplaceConflictError</code> (CSV <code>conflict_post_replace</code>); <code>1176</code>/<code>1177</code> recovery uses <code>os.rename</code> (never overwrites a newly created target); worker &amp; <code>TRIM</code> publication/start execute under a single lock checking <code>_closing</code> (while <code>_shutdown_graceful</code> also waits on <code>_starting</code>); unreadable child folders are tracked to prevent wiping saved queues.</li>
          <li><strong>Audit closure (v9.16):</strong> defined <code>ERROR_FILE_EXISTS = 80</code>, unique <code>lpBackupFileName</code> passed to <code>ReplaceFileW</code> (preserves even last-window concurrent edits on disk and reports conflict), cluster-aligned TBW budget check on direct <code>NTFS Move</code>, folder-mount volume guard preventing host-drive <code>Move</code>/<code>TRIM</code>/telemetry, <code>_closing</code> re-check under lock before spawning worker (and deferred close while worker alive), fixed double-counted cooldown on partial <code>Move</code>, and propagated root <code>os.scandir</code> errors so saved queues are never wiped.</li>
          <li><strong>Regression audit P0–P2 (v9.15):</strong> unique <code>.tmp</code> with <code>CREATE_NEW</code> (never overwrites or deletes foreign <code>.tmp</code>), re-check source identity/size/links before every <code>ReplaceFileW</code> attempt, recompute TBW before hybrid fallback, separate post-Replace <code>lstat</code> from replacement, unified drive letter from <code>real_root</code> for Move/thermal/Auto-TRIM, keep <code>_shutdown_done</code> false while worker is alive, mid-file SLC/thermal pauses on huge files, preserve saved target path on startup, fix <code>vol_ctx=None</code> log crash, guard queue against OneDrive skip / scan errors, count moved bytes on Stop during post-Move SHA, guard <code>OverflowError</code> on TBW limits, and refine <code>ReplaceFileW 1177</code> / <code>TRIM</code> stop messages.</li>
          <li><strong>Full stability &amp; compatibility audit (v9.14):</strong> filesystem detection (<code>NTFS</code>/<code>ReFS</code>/<code>exFAT</code>/<code>FAT32</code>), safe <code>hybrid</code> → <code>replace</code> fallback without Admin/on non-NTFS, <code>SetErrorMode</code>, stricter controller IOCTL probes + ATA status checks + Admin <code>GENERIC_READ|WRITE</code> for SATA/USB SMART, <code>Global\</code> mutex DACL &amp; timeout fix, read-only install fallback to <code>%LOCALAPPDATA%</code>, per-instance WebView2 folder, <code>MessageBoxW</code> if WebView2 Runtime is missing, PID-scoped <code>EnumWindows</code>, dropped per-chunk <code>WRITE_THROUGH</code> FUA storms, symlink TOCTOU/cloud/ReFS guards, and graph <code>Infinity</code> loop protection.</li>
          <li><strong>EZ / Pro mode &amp; upgrades (v9.13):</strong> top-bar <code>EZ | Pro</code> switcher (persisted in <code>config.json</code>), auto-profile on drive-card click in <code>EZ</code> mode, instant styled S.M.A.R.T. hover popover replacing slow native Windows <code>title</code>, true kernel <code>Global\\SSDGentleRefresh_Disk_&lt;N&gt;</code> mutex (<code>CreateMutexW</code> with <code>Local\\</code> fallback), and S.M.A.R.T. health warnings before <code>APPLY</code>.</li>
          <li><strong>Thermal guard toggle fix (v9.12):</strong> fixed an HTML5 bug on the <em>Thermal guard</em> row (two <code>&lt;input&gt;</code> elements inside one implicit <code>&lt;label&gt;</code> routed clicks on the switch and text to the <code>70</code> °C box instead of toggling the switch). When turned off, status now reads purely <code>SLC pause</code>.</li>
          <li><strong>S.M.A.R.T. health &amp; stats (v9.11):</strong> each drive card shows a color-coded health pill (<code>♥ %</code>) and hovering displays total read/written (<code>TB</code>), power-on hours, power cycles, unsafe shutdowns, spare %, and media errors (NVMe Log <code>0x02</code> + selected SATA/USB attributes).</li>
          <li><strong>v9.10 fixes:</strong> native Win32 clipboard copy (works in WebView2), <code>100%</code> progress bar completion for <code>approx</code>/<code>indeterminate</code>/<code>TRIM</code>, theme persistence in <code>config.json</code>, OneDrive subfolder check, PNG/CSV/<code>.jsonl</code> validation, and disabling queue/history actions while running.</li>
          <li><strong>Universal SSD Support Pack (v9.9):</strong> NVMe Gen3/4/5, SATA/AHCI (<code>SMART_RCV_DRIVE_DATA</code> + <code>ATA_PASS_THROUGH</code>), USB/external SSDs (<code>SAT-16</code>), <code>SSD</code> vs <code>HDD</code> detection, NVMe health (wear %, spare %, TBW, media errors), <code>Gen3</code>/<code>SATA</code> presets, and the <strong>Diag</strong> copyable report button.</li>
          <li><strong>CS / EN language switcher</strong> in the top bar — translates the UI, help, graph, dialogs, and operation log (persisted in <code>ssd_gentle_refresh_config.json</code>).</li>
          <li><strong>NVMe Thermal guard</strong> (default 70 °C, 10 °C hysteresis) — runs in addition to the regular 10s SLC pause every 32 GiB (which always remains active).</li>
          <li><strong>Persistent queue, custom profiles, Compare CSV, graph X-zoom (wheel/drag) &amp; click point → Explorer, Auto threshold probe, Auto-TRIM</strong>.</li>
          <li><strong>Audited v8.6 engine:</strong> preserves extended NTFS attributes, safe <code>ReplaceFileW 1175/1176/1177</code> recovery, strict hardlink blocking in pure <code>V1</code>, long paths &gt; 260 chars, and cancellable <code>defrag /L</code>.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>What even v12.0 cannot move on live C:\\</h3>
        <ul>
          <li><code>pagefile.sys</code>, <code>hiberfil.sys</code>, <code>swapfile.sys</code> and fixed NTFS metadata (<code>$MFT</code>, <code>$Boot</code>, <code>$LogFile</code>, VSS).</li>
          <li>Resident mini-files (&lt; ~700 B inside <code>$MFT</code>), NTFS-compressed, sparse, and EFS-encrypted files.</li>
          <li>The hidden EFI boot partition (FAT32 outside C:\\).</li>
        </ul>
      </div>`,
  },
};

const state = {
  ready: false,
  lang: "cs",
  applyMode: false,
  useDryQueue: false,
  dryQueue: { count: 0, selected_count: 0, total_bytes: 0, selected_bytes: 0, target: "", threshold: 0, method: "", ts: "", stopped: false, persisted: false },
  dryQueueVer: -1,
  queueItems: [],
  customProfiles: {},
  compareData: null,
  lastDrives: [],
  lastInitInfo: null,
  lastStats: null,
  lastProgress: null,
  lastCsvRows: 0,
  zoom: null,
  dragZoom: null,
  saveCfgTimer: null,
  running: false,
  paused: false,
  theme: "dark",
  uiMode: "advanced",
  graphVer: -1,
  points: [],
  threshold: 1000,
  avgOnly: false,
  targetLabel: "",
  summary: {},
  renderedPts: [],
  plotBox: { x0: 70, y0: 26, x1: 600, y1: 300 },
  logFilter: "all",
  logs: [],
  historyRows: [],
  historyTotal: 0,
  historyLoaded: false,
  prevJobKind: "",
  modalResolve: null,
  pollTimer: null,
  telemetryTimer: null,
};

function t(key, vars = null) {
  const dict = I18N[state.lang] || I18N.cs;
  let s = (dict[key] !== undefined ? dict[key] : I18N.cs[key]) ?? key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      s = s.replaceAll(`{${k}}`, String(v));
    }
  }
  return s;
}

function numLoc() { return state.lang === "en" ? "en-US" : "cs-CZ"; }
function $(id) { return document.getElementById(id); }

function escapeHtml(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function shortenPath(p, maxLen = 56) {
  if (!p || p.length <= maxLen) return p || "";
  return p.slice(0, 22) + "..." + p.slice(-(maxLen - 25));
}

function niceStep(maxVal, targetTicks = 6) {
  if (!Number.isFinite(maxVal) || maxVal <= 0) return 100;
  const raw = maxVal / Math.max(1, targetTicks);
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / mag;
  let nice = 10;
  if (norm <= 1) nice = 1;
  else if (norm <= 2) nice = 2;
  else if (norm <= 2.5) nice = 2.5;
  else if (norm <= 5) nice = 5;
  return nice * mag;
}

function renderAdminBadge() {
  const info = state.lastInitInfo;
  if (!info) return;
  const adm = $("adminBadge");
  if (info.admin) {
    adm.className = "badge ok";
    adm.innerHTML = `<span class="dot"></span>${escapeHtml(t("admin"))}`;
    const bkp = info.privileges.SeBackupPrivilege ? "OK" : t("noShort");
    const vol = info.privileges.SeManageVolumePrivilege ? "OK" : t("noShort");
    const pb = $("privBadge");
    pb.style.display = "inline-flex";
    pb.className = (bkp === "OK" && vol === "OK") ? "badge ok" : "badge warn";
    pb.textContent = `Backup:${bkp} · Volume:${vol}`;
  } else {
    adm.className = "badge warn";
    adm.innerHTML = `<span class="dot"></span>${escapeHtml(t("stdUser"))}`;
  }
}

function renderHelp() {
  const el = $("helpContent");
  if (el) el.innerHTML = t("helpHtml");
}

// The guide presents the existing EZ policy. Only onStartClick can submit a job.
const wiz={step:0,busy:false,scan:null,result:null,approved:false,scope:'',version:-1,stamp:'',estimate:null};
function wScope(){return JSON.stringify([$('targetInput').value.trim(),gameState(),!!xo.selective])}
function wPage(n){wiz.step=n;wiz.approved=false;wiz.stamp='';wPaint();$('guide13').scrollTop=0}
function wPro(tab){setUiMode('advanced');switchTab(tab)}
function wLab(n){if(!$('lab20').open)$('lab20').showModal();xrender(n)}
function wMethod(v){
 const c=collectConfig();labPolicy(c);
 const m=c.method;
 const reasons={
 safe:lx('Na systémovém svazku průvodce používá jen chráněný přesun NTFS. Obnova vyžaduje správce, SMART a kontrolu SHA-256.','The system volume uses protected NTFS moves only. Refresh needs administrator rights, SMART and SHA-256.'),
 replace:lx('Datový svazek. Kopie se ověří pomocí SHA-256 před nahrazením původního souboru. Počítej s místem pro kopii.','Data volume. The copy is checked with SHA-256 before replacement. Allow space for the copy.'),
 move:lx('Přesun clusterů NTFS vyžaduje správce. Při blokové obnově se přesouvají jen potvrzené pomalé úseky.','NTFS cluster moves require administrator rights. Block refresh moves only confirmed slow ranges.'),
 hybrid:lx('Hybrid vychází z metody uložené ve frontě.','Hybrid follows the saved queue method.')};
 return [({safe:'V4 · System Safe',replace:'V1 · Replace',move:'V3 · NTFS Move',hybrid:'V2 · Hybrid'})[m],reasons[m],m]
}
function wBlock(){
 const r=wiz.scan,v=state.ezVolume,q=state.dryQueue;
 if(!r||!v?.guid||v.error||v.target!==$('targetInput').value.trim()||wiz.scope!==wScope()||wiz.guid!==v.guid||wiz.version!==state.dryQueueVer)
 return lx('Cíl nebo fronta se změnily. Spusť nový Scan.','Target or queue changed. Run a fresh scan.');
 if(xo.diagnostic)return lx('Jen diagnostika · zápis je vypnutý.','Diagnostics only · writes disabled.');
 if(r.warning||r.stats?.errors||q?.stopped||q?.save_error)return lx('Varování, chyba nebo přerušený Scan. Zkontroluj protokol a stav disku před další prací.','Warning, error or incomplete scan. Review the log and drive health first.');
 if(r.count===0&&!r.stats?.scanned_files)return lx('Bez změřených souborů. Zkontroluj výluky a minimální velikost.','No files measured. Check exclusions and minimum file size.');
 if(!r.count)return lx('Žádný kandidát. Obnova není potřeba.','No candidates. No refresh needed.');
 if(!ezQueueMatches(v.target)||q.full4)return lx('Žádná vhodná fronta pro obnovu.','No eligible refresh queue.');
 if((v.system||xo.selective||q.safe||q.method==='move')&&!state.lastInitInfo?.admin)return lx('Pro NTFS Move je potřeba spustit aplikaci jako správce a zopakovat Scan.','Restart as administrator and repeat Scan for NTFS Move.');
 return ''
}
async function wChoose(choice){
 if(wiz.busy||state.running||wBlock()||queueBusy())return;
 wiz.busy=true;wiz.estimate=null;wPaint();
 try{
 const r=await api12().review_result(choice,wiz.version);
 if(!r.queue||r.id!==wiz.scan.id)throw Error(r.error||'Scan changed');
 syncDryQueue(r.queue,r.version);wiz.version=r.version;
 if(wBlock()||!r.queue.selected_count)throw Error(wBlock()||lx('Prázdný výběr','Empty selection'));
 const estimate=await api12().lab_estimate();
 const plan=await api12().plan_budget(120,'balance');
 if(wBlock()||plan.version!==wiz.version||!Number.isFinite(estimate.bytes))throw Error(wBlock()||'Queue changed');
 wiz.estimate={...estimate,saved:plan.seconds,files:plan.rows.length};wiz.choice=choice;wPage(3)
 }catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wPaint()}
}
function wCanWrite(){return !wBlock()&&wiz.step===3&&wiz.approved&&wiz.estimate&&wiz.estimate.bytes<=120*2**30&&state.dryQueue?.selected_count>0}
async function wStart(write){
 if(wiz.busy||state.running||queueBusy()||state.uiMode!=='ez'||!state.ready)return;
 const v=state.ezVolume;
 if(!v?.guid||v.target!==$('targetInput').value.trim()||v.error||write&&!wCanWrite())return;
 wiz.busy=true;wPaint();
 try{
 setMode(write);
 if(state.applyMode!==write)return;
 await onStartClick();
 }catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wiz.approved=false;if(write&&!state.running)setMode(false);wPaint()}
}
function wBegan(c){
 wiz.scan=null;wiz.result=null;wiz.approved=false;wiz.scope=wScope();wiz.guid=c.ez_guid;wiz.started=c.ez_defaults?'guide':'pro';wiz.threshold=c.threshold;wiz.step=c.apply?3:1;wiz.estimate=null;wiz.stamp=''
}
function wGraph(){
 const pts=state.points||[],bins=Array(160).fill(null),threshold=+wiz.threshold||+state.threshold||1;
 for(let i=0;i<pts.length;i++){
 const a=pts[i].avg;if(!Number.isFinite(a))continue;
 const j=Math.floor(i*160/pts.length);bins[j]=Math.min(bins[j]??Infinity,a)
 }
 const peak=Math.max(1,threshold,...bins),y=a=>140-a/peak*125;
 return '<svg class="wLive" viewBox="0 0 640 150" preserveAspectRatio="none">'+[15,46,77,108,140].map(h=>'<path stroke="var(--border)" d="M0 '+h+'H640"/>').join('')+
 '<path stroke="var(--amber)" stroke-dasharray="6 4" d="M0 '+y(threshold)+'H640"/>'+bins.map((a,i)=>a===null?'':'<rect x="'+(4*i)+'" y="'+y(a)+'" width="3" height="'+Math.max(1,140-y(a))+'" fill="'+(a<threshold?'var(--amber)':'var(--accent)')+'"><title>'+Math.round(a)+' MB/s</title></rect>').join('')+'</svg><div class="wTiles">'+bins.map(a=>'<i style="background:'+(a===null?'var(--border)':a<threshold?'var(--amber)':'var(--green)')+'"></i>').join('')+'</div><p>'+lx('Minimum AVG po skupinách v pořadí měření. Oranžová pod prahem, šedá bez vzorku.','Minimum AVG per group in scan order. Amber below threshold, grey without a sample.')+' · '+threshold+' MB/s</p>'
}
function wPaint(){
 if(state.uiMode!=='ez')return;
 const L=lx,v=state.ezVolume,target=$('targetInput').value.trim(),valid=v?.guid&&!v.error&&v.target===target;
 const ds=state.lastDrives||[],d=ds.find(x=>v?.root&&normDriveVal(x.drive)===normDriveVal(v.root))||{};
 const r=wiz.scan,q=state.dryQueue,st=state.lastStats||{},active=state.running;
 const step=active?(state.applyMode?3:1):wiz.step;
 const stamp=JSON.stringify([step,state.lang,valid,v?.error,target,ds.map(x=>[x.drive,x.temp_c,x.health_pct,x.free_gb]),v?.calibration,gameState(),xo.diagnostic,xo.selective,xo.adaptive,xo.calibrate12,state.dryQueueVer,wiz.busy,active,state.ready,state.paused,wiz.approved,active&&state.graphVer,active&&[st.scanned_bytes,st.refreshed_bytes,$('progLeft').textContent,$('statusMsg').textContent,$('statusFile').textContent,$('progRight').textContent],wiz.result?.id,r?.id]);
 if(stamp===wiz.stamp)return;
 const B=(label,action,primary=false,off=false)=>xbtn(label,action,primary?'btn btn-primary':'btn',off||wiz.busy);
 const lab=(n,l)=>B(l,'wLab('+n+')'),pro=(n,l)=>B(l,"wPro('"+n+"')");
 const card=(h,s)=>'<div class="wCard"><h3>'+h+'</h3>'+s+'</div>';
 const note=(s,w=false)=>'<div class="wNote '+(w?'wAlert':'')+'">'+s+'</div>';
 const stats=rows=>'<div class="wStats">'+rows.map(([k,a])=>'<div><b>'+xe(a)+'</b>'+k+'</div>').join('')+'</div>';
 const gib=a=>((a||0)/2**30).toFixed(2)+' GiB',tools=(...a)=>'<div class="wTools">'+a.join('')+'</div>';
 const names=[L('Cíl','Target'),L('Měření','Scan'),L('Doporučení','Advice'),L('Obnova','Refresh'),L('Výsledek','Result')];
 const path='<div class="wPath">'+xe(target)+'</div>';
 const again=B(L('Nový Scan','New scan'),'wPage(0)');
 const steps='<div class="wSteps">'+names.map((n,i)=>'<button class="'+(step===i?'now':'')+'" '+(active||wiz.busy||i===step||![true,false,!!r,!!wiz.estimate&&!!r,!!wiz.result][i]?'disabled':'')+' onclick="wPage('+i+')"><b>'+(i+1)+'</b>'+n+'</button>').join('')+'</div>';
 let body='',title='',side='';
 if(active){
 title=xe($('statusMsg').textContent||names[step]);
 const w=$('progBar').style.width;
 body=card(L('Průběh operace','Operation progress'),stats([[L('Přečteno','Read'),gib(st.scanned_bytes)],[L('Pomalé','Slow'),st.cold_files||0],[L('Obnoveno','Refreshed'),gib(st.refreshed_bytes)],[L('Chyby','Errors'),st.errors||0]])+
 '<div class="wLine"><i style="width:'+(/^[\d.]+%$/.test(w)?w:'0%')+'"></i></div>'+xe($('progLeft').textContent)+' · '+xe($('progRight').textContent)+'<div class="wPath">'+xe($('statusFile').textContent)+'</div>'+tools(B($('btnPause').textContent,"$('btnPause').click()",false,$('btnPause').disabled),B(t('btnStop'),"$('btnStop').click()",false,$('btnStop').disabled),pro('console',L('Protokol v Pro','Log in Pro'))));
 side=card(L('Čtení · MB/s','Read · MB/s'),wGraph())
 }else if(step===0){
 title=L('Co chceš zkontrolovat?','What would you like to check?');
 const disks=ds.map((x,i)=>'<button class="wDrive '+(x===d?'now':'')+'" '+(wiz.busy?'disabled':'')+' onclick="selectDrive(state.lastDrives['+i+'].drive)"><b>'+xe(x.drive)+'　'+xe(x.temp_c??'–')+' °C</b><small>'+xe(x.model)+'</small><div class="wLine"><i style="width:'+Math.min(100,Math.max(0,+x.used_pct||0))+'%"></i></div>'+L('Volno','Free')+' '+xe(x.free_gb)+' GiB<br>'+L('Zdraví','Health')+' '+xe(x.health_pct??'–')+' %</button>').join('');
 body=card(L('Disk nebo složka','Drive or folder'),'<div class="wDrives">'+disks+'</div>'+tools(B(L('Vybrat složku','Choose folder'),'browseFolder()'),B(L('Herní knihovna','Game library'),'openGames()'),B(L('Aktualizovat disky','Reload drives'),'refreshDrives()'))+path+
 (gameRoot?note(L('Herní režim · složek ','Game mode · folders ')+gameRoots.length+(gameArchives?L(' · jen archivy',' · archives only'):'')+tools(B(L('Zrušit herní výběr','Clear game selection'),'clearGames()'))):'')+
 tools(B(L('Spustit Scan →','Start Scan →'),'wStart(false)',true,!valid||!state.ready),B('Quick Scan','quickOpen()',false,!valid))+
 '<p>'+L('Scan změří způsobilé soubory a připraví frontu. Quick Scan čte jen vzorek. Ani jeden nepřepisuje cílová data.','Scan measures eligible files and builds a queue. Quick Scan samples files. Neither rewrites target data.')+'</p>');
 const profile=valid?ezProfile(v):null;
 if(valid){let cfg=collectConfig();cfg.apply=false;cfg.method=v.system?'safe':'replace';labPolicy(cfg);
 const why=cfg.method==='safe'?L('Systémový svazek → V4 s pevnými ochranami.','Windows volume → V4 with fixed safeguards.'):cfg.method==='move'?L('Selektivní bloková obnova je aktivní → V3.','Selective block refresh is enabled → V3.'):L('Datový svazek → V1 s ověřením kopie.','Data volume → V1 with copy verification.');
 side=card(L('Proč právě toto nastavení?','Why these settings?'),note(why)+stats([['AVG',profile.threshold+' MB/s'],['P5',Math.round(profile.threshold*.6)+' MB/s']])+'<p>'+xe(profile.label)+(xo.adaptive?L(' · adaptivní základ',' · adaptive baseline'):'')+' · '+L('blok','block')+' 16 MiB · min. '+cfg.min_size_mb+' MiB</p>'+
 (xo.diagnostic?note(L('Jen diagnostika. Obnova je vypnutá.','Diagnostics only. Refresh disabled.'),true):'')+
 (d.temp_c>=60?note(L('Disk je horký. Pro spolehlivou kalibraci jej nech vychladnout.','Let the drive cool before calibrating.'),true):'')+
 (v.system&&!state.lastInitInfo?.admin?note(L('Scan je dostupný. Obnova V4 vyžaduje správce.','Scan is available. V4 refresh requires elevation.'),true):'')+
 tools(lab(1,'SMART'),lab(12,L('Připojení','Connection')),lab(0,L('Kalibrace a volby','Calibration and settings'))))
 }else side=note(xe(v?.error||L('Ověřuji cílový svazek…','Checking target volume…')),!!v?.error);
 body+='<div class="wExtras">'+[
 [6,L('Latence a LBA','Latency and LBA'),L('Kde se čtení zadrhává?','Where do reads stall?')],
 [7,L('Stáří souborů','File age'),L('Zpomalují starší data?','Are older files slower?')],
 [10,L('Účinnost V1–V4','V1–V4 results'),L('Co přinesly minulé obnovy?','Did earlier refreshes help?')]
 ].map(([n,h,p])=>'<button class="wDrive" onclick="wLab('+n+')"><strong>'+h+' ↗</strong><span>'+p+'</span></button>').join('')+'</div>';
 if(q?.count)side+=note(L('Uložená fronta','Saved queue')+' · '+xe(q.count)+' · '+xe(q.target)+tools(pro('queue',L('Prohlédnout v Pro','Review in Pro'))))

 }else if(step===2&&r){
 const stop=wBlock(),a=r.stats||{};
 title=stop&&!r.count&&!r.warning&&!a.errors&&a.scanned_files?L('Žádné pomalé soubory ve výběru','No slow files in scope'):stop?L('Nejdřív prověř výsledek','Review the results first'):r.recommended?L('Zaměř se na opakované propady','Focus on repeated slow reads'):L('Další zápis zatím nedoporučuji','No further writes suggested');
 body=card(L('Výsledek Scanu','Scan results'),path+stats([[L('Přečteno','Read'),gib(a.scanned_bytes)],[L('Pomalé soubory','Slow files'),r.count],[L('Doporučené','Recommended'),r.recommended],[L('Odhad zápisu','Estimated write'),gib(r.budget)]])+wGraph());
 side=card(L('Další krok','Next step'),(stop?note(xe(stop),!!r.count):note(L('Přednost mají opakovaně pomalé soubory bez známek vytížení nebo nízkého přínosu. Volba pouze připraví plán.','Priority goes to repeatedly slow files without load or low benefit flags. Selecting only prepares a plan.'))+
 tools(r.recommended?B(L('Doporučené','Recommended')+' · '+gib(r.budget),"wChoose('recommended')",true):'',B(L('Všechny pomalé','All slow')+' · '+gib(r.total),"wChoose('all')")))+
 tools(again,pro('queue',L('Ruční výběr v Pro','Manual selection in Pro')),lab(7,L('Stáří a soubory','Age and files')),lab(8,L('Pokrytí','Coverage')),pro('console',L('Protokol','Log'))))
 }else if(step===3&&wiz.estimate){
 title=L('Zkontroluj plán před zápisem','Review before writing');
 const e=wiz.estimate,block=wBlock(),[method,why]=wMethod(v);
 body=card(xe(method),path+note(xe(why))+stats([[L('Vybráno','Selected'),q.selected_count],[L('Odhad zápisu','Estimated write'),gib(e.bytes)],[L('Limit zápisu','Write cap'),'120 GiB'],[L('Odhad trvání','Estimated time'),e.seconds?Math.ceil(e.seconds/60)+' min':'—']])+
 (e.files?note(L('Možná úspora na jedno přečtení při dosažení prahu','Possible saving per read if the threshold is reached')+' · '+e.saved.toFixed(1)+' s · '+e.files+' / '+q.selected_count):'')+
 tools(B(L('Zpět na doporučení','Back to advice'),'wPage(2)'),lab(9,L('Rozpočet zápisů','Write budget')),pro('queue',L('Fronta v Pro','Queue in Pro'))));
 side=card(L('Ochrana dat','Protect your data'),'<p>'+L('Kontrola SHA-256 · teplotní limit 70 °C · OneDrive se vynechá. Zavři aplikace pracující se soubory.','SHA-256 verification · 70 °C thermal limit · OneDrive excluded. Close applications using the files.')+'</p>'+
 (v?.system?note(L('V dalším kroku můžeš spustit kontroly Windows a volitelně vytvořit bod obnovení. Ten nenahrazuje zálohu.','Windows checks and an optional restore point follow. A restore point cannot replace a backup.')):'')+
 (d.free_gb!=null?'<p>'+L('Volné místo','Free space')+' · '+xe(d.free_gb)+' GiB</p>':'')+
 (block||e.bytes>120*2**30?note(xe(block||L('Nad limitem. Zmenši výběr v Pro nebo spusť Scan menší složky.','Above limit. Reduce the selection in Pro or scan a smaller folder.')),true)+again:
 '<label><input id="wBackup" type="checkbox" '+(wiz.approved?'checked':'')+' onchange="wiz.approved=this.checked;wPaint()"> '+L('Mám zálohu důležitých dat a zkontroloval jsem cíl.','I backed up important data and checked the target.')+'</label>'+B(L('Pokračovat k potvrzení →','Continue to confirmation →'),'wStart(true)',true,!wCanWrite())+tools(lab(1,'SMART'))))
 }else if(step===4&&wiz.result){
 title=L('Výsledek obnovy','Refresh result');
 const a=wiz.result.data?.stats||{};
 body=card(xe(wiz.result.data?.status||names[4]),stats([[L('Obnoveno','Refreshed'),gib(a.refreshed_bytes)],[L('Chyby','Errors'),a.errors||0]])+(wiz.effect?panel12({...wiz.effect,id:wiz.result.id}):note(L('Srovnání není dostupné. Zkontroluj protokol.','Comparison unavailable. Check the log.'))));
 side=card(L('Ověř přínos','Confirm the gain'),'<p>'+L('Okamžité měření může ovlivnit cache. Kontrolní čtení ověří obsah a znovu změří způsobilé soubory.','Caching can affect immediate results. Rechecking verifies and measures eligible files again.')+'</p>'+tools(B(L('Porovnat mapy','Compare maps'),'openMaps12(wiz.result.id,false)',true),lab(10,L('Výsledky V1–V4','Results V1–V4')),pro('console',L('Protokol','Log')),again))
 }else{title=L('Operace skončila','Operation finished');body=note(xe($('statusMsg').textContent))+tools(again,pro('console',L('Protokol','Log')))}
 $('guide13').innerHTML='<div>'+steps+'<div class="wTitle">'+title+'</div><div class="wSplit"><div>'+body+'</div><div>'+side+'</div></div></div>';wiz.stamp=stamp
}


function updateEzDrives() {
  const box=$('ezDrive');
  const drives=(state.lastDrives || []).map(d=>d.drive).filter(Boolean);
  if (box.dataset.keys!==JSON.stringify(drives)) {
    box.dataset.keys=JSON.stringify(drives);
    box.replaceChildren(new Option('—',''),...drives.map(path=>new Option(path,path)));
  }
  box.value=drives.find(path=>normDriveVal(path)===normDriveVal($('targetInput').value)) || '';
  box.disabled=!!state.running;
}
function ezQueueMatches(target) {
  const normalize=p=>normDriveVal(p).replace(/\\+$/,'');
  return !!state.dryQueue?.count && normalize(state.dryQueue.target)===normalize(target);
}
function scheduleEzVolume() {
  if(state.uiMode!=='ez')return;
  clearTimeout(state.ezTimer);
  const target=$('targetInput').value.trim();
  updateEzDrives();
  state.ezVolume=null;
  updateEzSummary();
  state.ezTimer=setTimeout(async()=>{
    try {
      const result=await window.pywebview.api.ez_volume(target);
      if (target===$('targetInput').value.trim()) {
        state.ezVolume={...result,target};
        updateEzSummary();
      }
    } catch(e) {showToast(String(e),'err')}
  },220);
}
function updateEzSummary() {
  if(state.uiMode!=='ez')return;
  wPaint();
  const st=state.lastStats || {};
  $('ezStats').textContent=[
    [lx('Zkontrolováno','Scanned'),st.scanned_files],
    [lx('Pomalé','Slow'),st.cold_files],
    [lx('Obnoveno','Refreshed'),st.refreshed_files],
    [lx('Chyby','Errors'),st.errors]
  ].map(([label,count])=>label+' '+(count||0).toLocaleString(numLoc())).join('   ·   ');
  const volume=state.ezVolume;
  if (!volume || volume.error) {
    $('ezMethod').textContent=volume?.error || lx('Ověřuji cíl…','Checking target…');
    return;
  }
  const cfg=collectConfig();
  labPolicy(cfg);
  const names={safe:'v4 System Safe',move:'v3 NTFS Move',hybrid:'v2 Hybrid',replace:'v1 Replace'};
  $('ezMethod').textContent=[
    volume.system?lx('Systémový svazek','System volume'):lx('Datový svazek','Data volume'),
    names[cfg.method],ezProfile(volume).label,
    (xo.adaptive?lx('adaptivní, základ ','adaptive, base '):'')+cfg.threshold+' MB/s',xo.selective?'Selective':'',
    cfg.use_dry_queue?lx('Ze Scanu','Scan queue'):'',
    xo.diagnostic?lx('Jen diagnostika','Diagnostics only'):''
  ].filter(Boolean).join(' · ');
}
// The wizard uses the resolved volume even when the target is a folder.
async function updateEzDrives12(){
 const target=$('targetInput').value.trim();
 try{const info=await api12().ez_volume(target);if($('targetInput').value.trim()===target){state.ezVolume={...info,target};updateEzSummary()}}catch{}
}
function ezProfile(volume){
 if(xo.calibrate12&&volume?.calibration?.avg)return {threshold:volume.calibration.avg,label:lx('Kalibrace','Calibrated')+' · P5 '+volume.calibration.p5};
 const drive=(state.lastDrives||[]).find(d=>volume?.root&&normDriveVal(d.drive)===normDriveVal(volume.root));
 const bus=drive?.bus_type;
 if(['SATA','ATA','USB'].includes(bus))return {threshold:250,label:bus};
 const gen=Number(drive?.pcie_cur_gen),width=Number(drive?.pcie_cur_width);
 const known=Number.isInteger(gen)&&gen>0;
 const lanes=[1,2,4,8,12,16,32].includes(width)?width:0;
 const fallback=lx('náhradní práh','fallback');
 if(!known)return {threshold:1500,label:(bus||'?')+' · '+fallback};
 // Conservative MB/s per lane. Never substitute maximum capability for a slower active link.
 const i=Math.min(gen,5),base=[0,400,800,1500,2500,3500][i];
 const threshold=lanes?Math.min(base,[0,100,200,400,800,1600][i]*lanes):base;
 const label=(bus||'PCIe')+' Gen'+gen+(lanes?' ×'+lanes:' ×? · '+fallback);
 return {threshold,label}
}
function applyUiMode(mode, notifyBackend = false) {
  const m = mode === "ez" ? "ez" : "advanced";
  if (state.proTab && m==='ez' && state.uiMode==='ez') return;
  if(m!==state.uiMode){wiz.approved=false;wiz.stamp=''}
  state.uiMode = m;
  if(m==='advanced'&&state.ready&&xo.auto_profile&&!manualProfile)autoProfile();
  document.body.classList.toggle("ui-ez", m === "ez");
  if (m==='ez') {
    state.proTab=document.querySelector('.tab-btn.active')?.dataset.tab || 'graph';
    state.proFilter=state.logFilter;
    state.proScroll=$('chkAutoScroll').checked;
    $('chkAutoScroll').checked=true;
    switchTab('console');
    setLogFilter('all');
    updateEzDrives();
    updateEzSummary();
    scheduleEzVolume();
  } else if (state.proTab) {
    $('chkAutoScroll').checked=state.proScroll;
    switchTab(state.proTab);
    setLogFilter(state.proFilter || 'all');
    state.proTab=null;
  }
  if ($("modeEz")) $("modeEz").classList.toggle("active", m === "ez");
  if ($("modeAdv")) $("modeAdv").classList.toggle("active", m === "advanced");
  if(m==='ez')wPaint();
  if (notifyBackend && window.pywebview?.api?.set_ui_mode) {
    window.pywebview.api.set_ui_mode(m);
  }
}

function setUiMode(mode) {
  applyUiMode(mode, true);
}

function holiday13Toggle(){
  const enabled=document.body.classList.toggle('festive13');
  $('holiday13').setAttribute('aria-pressed',String(enabled));
  try{localStorage.setItem('sgr_festive13',JSON.stringify(enabled))}catch{}
}
function holiday13Init(){
  let on=new Date().getMonth()===11;
  try{const saved=localStorage.getItem('sgr_festive13');if(saved!==null)on=saved==='true'}catch{}
  document.body.classList.toggle('festive13',on);
  $('holiday13').setAttribute('aria-pressed',String(on))
}
function applyStaticI18n() {
  $('holiday13').title=lx('Vánoční motiv','Christmas theme');
  $('holiday13').setAttribute('aria-label',$('holiday13').title);
  $('scanAllFiles').textContent=lx('Scan všech souborů · jen čtení','Scan all files · read only');
  $('scanAllFiles').title=lx('Včetně Windows a malých souborů. Bez změny fronty. Podrobnosti v CSV.','Includes Windows and small files. Queue unchanged. See CSV for details.');
  $('updateNow11').textContent=lx('Aktualizace','Updates');
  $('updateNow11').title=lx('Zkontrolovat aktualizace na GitHubu','Check GitHub for updates');
  labLabel();
  document.documentElement.lang = state.lang;
  $("langCs").classList.toggle("active", state.lang === "cs");
  $("langEn").classList.toggle("active", state.lang === "en");
  if ($("modeEz")) $("modeEz").classList.toggle("active", state.uiMode === "ez");
  if ($("modeAdv")) $("modeAdv").classList.toggle("active", state.uiMode === "advanced");

  document.querySelectorAll("[data-i18n]").forEach(el => {
    const k = el.getAttribute("data-i18n");
    if (k) el.textContent = t(k);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    const k = el.getAttribute("data-i18n-placeholder");
    if (k) el.placeholder = t(k);
  });
  document.querySelectorAll("[data-i18n-title]").forEach(el => {
    const k = el.getAttribute("data-i18n-title");
    if (k) el.title = t(k);
  });
  document.querySelectorAll("[data-i18n-hint]").forEach(el => {
    const k = el.getAttribute("data-i18n-hint");
    if (k) el.setAttribute("data-hint", t(k));
  });

  if ($("hintBox")) $("hintBox").textContent = t("defaultHint");
  renderAdminBadge();
  renderHelp();
  renderDrives(state.lastDrives);
  renderCustomProfiles(state.customProfiles);
  renderDryQueue(state.dryQueue);
  renderQueueTable();
  updateStartButton();
  updateP5();
  if (state.paused) $("btnPause").textContent = t("btnResume");
  else $("btnPause").textContent = t("btnPause");
  const sm = $("statusMsg").textContent;
  if (sm === "Připraveno." || sm === "Ready.") $("statusMsg").textContent = t("readyDot");
  else if (sm === "Hotovo." || sm === "Done.") $("statusMsg").textContent = state.lang === "en" ? "Done." : "Hotovo.";
  else if (sm === "Běh zastaven uživatelem." || sm === "Run stopped by user.") $("statusMsg").textContent = state.lang === "en" ? "Run stopped by user." : "Běh zastaven uživatelem.";
  else if (sm === "Zastaveno." || sm === "Stopped.") $("statusMsg").textContent = state.lang === "en" ? "Stopped." : "Zastaveno.";
  else if (sm === "Pozastaveno uživatelem..." || sm === "Paused by user...") $("statusMsg").textContent = state.lang === "en" ? "Paused by user..." : "Pozastaveno uživatelem...";
  updateStatsUI(state.lastStats);
  updateProgressUI(state.lastProgress, state.running, state.paused);
  updateGraphSummary(state.summary || {});
  renderCompareSummary();
  $("tabRightInfo").textContent = state.lastCsvRows ? t("csvRowsFmt", { n: state.lastCsvRows.toLocaleString(numLoc()) }) : "";
  if (state.historyLoaded) $("histCount").textContent = t("histCountFmt", { shown: state.historyRows.length, tot: state.historyTotal || 0 });
  drawGraph();
  if ($("tab-heatmap")?.classList.contains("active")) loadHeatmapTab();
  if ($("lab20")?.open) xrender(xt);
}

async function setLanguage(lang, notifyBackend = true) {
  state.lang = lang === "en" ? "en" : "cs";
  try { localStorage.setItem("ssd_gr_lang", state.lang); } catch (_) {}
  applyStaticI18n();
  if (notifyBackend && state.ready && window.pywebview?.api?.set_language) {
    const res = await window.pywebview.api.set_language(state.lang);
    if (res && res.title) document.title = res.title;
    showToast(t("toastLang"), "ok");
  }
}

function showToast(msg, kind = "ok") {
  const el = $("toast");
  el.textContent = msg;
  el.className = "toast show " + kind;
  clearTimeout(el._t);
  el._t = setTimeout(() => { el.className = "toast"; }, 3200);
}

function openModal(title, body, confirmText = null, danger = false) {
  hideDriveTip();
  if (state.modalResolve) { const prev = state.modalResolve; state.modalResolve = null; prev(false); }
  return new Promise(resolve => {
    state.modalResolve = resolve;
    $("modalTitle").textContent = title;
    $("modalBody").textContent = body;
    $("modalInput").style.display = "none";
    const btn = $("modalConfirmBtn");
    btn.textContent = confirmText || t("modalContinue");
    btn.className = danger ? "btn btn-danger" : "btn btn-primary";
    $("modalBg").classList.add("open");
  });
}

function openInputModal(title, body, placeholder = "") {
  hideDriveTip();
  if (state.modalResolve) { const prev = state.modalResolve; state.modalResolve = null; prev(null); }
  return new Promise(resolve => {
    state.modalResolve = ok => resolve(ok ? $("modalInput").value.trim() : null);
    $("modalTitle").textContent = title;
    $("modalBody").textContent = body;
    const inp = $("modalInput");
    inp.value = "";
    inp.placeholder = placeholder;
    inp.style.display = "block";
    const btn = $("modalConfirmBtn");
    btn.textContent = t("modalSave");
    btn.className = "btn btn-primary";
    $("modalBg").classList.add("open");
    setTimeout(() => inp.focus(), 30);
  });
}

function closeModal(result) {
  $("modalBg").classList.remove("open");
  $("modalBody").classList.remove("mono");
  if (state.modalResolve) {
    const r = state.modalResolve;
    state.modalResolve = null;
    r(result);
  }
}

const ICON_SUN = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>';
const ICON_MOON = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.31 3 7 7 0 0 0 21 12.79z"/></svg>';

function applyTheme(theme, notifyBackend = true) {
  state.theme = theme === "light" ? "light" : "dark";
  const rootEl = document.documentElement;
  rootEl.classList.add("theme-switching");
  rootEl.setAttribute("data-theme", state.theme);
  $("btnTheme").innerHTML = state.theme === "dark" ? ICON_SUN : ICON_MOON;
  void rootEl.offsetHeight;
  requestAnimationFrame(() => rootEl.classList.remove("theme-switching"));
  try { localStorage.setItem("ssd_gr_theme", state.theme); } catch (_) {}
  if (notifyBackend && state.ready && window.pywebview?.api?.set_theme) {
    window.pywebview.api.set_theme(state.theme);
  }
  drawGraph();
}

function toggleTheme() {
  applyTheme(state.theme === "dark" ? "light" : "dark", true);
}

function updateStartButton() {
  options11();
  showGames();updateEzSummary();
  if (!state.applyMode) {
    $("btnStart").textContent = gameRoot?lx('▶ Herní Scan','▶ Game Scan')+' ('+gameRoots.length+')':t("btnStartDry");
  } else if (state.uiMode==="ez" ? ezQueueMatches($("targetInput").value.trim()) : state.useDryQueue && (state.dryQueue?.count || 0) > 0) {
    $("btnStart").textContent = t("btnStartQueue");
  } else {
    $("btnStart").textContent = t("btnStartApply");
  }
  syncScope4();
}

function renderDryQueue(q) {
  const card = $("queueCard");
  const tabBtn = $("tabBtnQueue");
  const count = (q && q.count) || 0;
  const selCount = (q && q.selected_count !== undefined) ? q.selected_count : count;
  const selBytes = (q && q.selected_bytes !== undefined) ? q.selected_bytes : ((q && q.total_bytes) || 0);
  if (tabBtn) tabBtn.textContent = t("tabQueueFmt", { n: selCount !== count ? `${selCount}/${count}` : count });
  if (!card) return;
  if (count <= 0) {
    card.classList.remove("visible", "armed");
    $("chkUseDryQueue").checked = false;
    return;
  }
  const gib = (selBytes / (1024 ** 3)).toFixed(2);
  const stopTag = q.stopped ? t("queueStopTag") : "";
  const diskTag = q.persisted ? t("queueDiskTag") : "";
  const cntTxt = selCount !== count ? `${selCount}/${count}` : count.toLocaleString(numLoc());
  $("queueTitle").textContent = (q.full4?"V4 Full · ":"")+t("queueCardTitle", { cnt: cntTxt, gib });
  $("queueSub").textContent = (q.game_root?lx('Hry','Games')+' ('+(q.game_roots?.length||1)+') · ':'')+`${shortenPath(q.target || "", 26)}${stopTag}${diskTag}`;
  $("chkUseDryQueue").checked = !!state.useDryQueue;
  card.classList.add("visible");
  card.classList.toggle("armed", state.applyMode && state.useDryQueue);
}

let queueTail=Promise.resolve(), queueWrites=0, queueRead=0, queueEpoch=0, itemVersion=-1;
function syncDryQueue(q, ver) {
  if(queueWrites || (ver!=null && ver<state.dryQueueVer))return;
  const nextQ = q || { count: 0, selected_count: 0, total_bytes: 0, selected_bytes: 0, target: "", threshold: 0, method: "", ts: "", stopped: false, persisted: false };
  const changed = ver !== undefined && ver !== null && ver !== state.dryQueueVer;
  if(changed && q?.save_error)showToast(q.save_error,'err');
  const hadVer = state.dryQueueVer >= 0;
  const prevCount = (state.dryQueue && state.dryQueue.count) || 0;
  state.dryQueue = nextQ;
  if (nextQ.count <= 0) {
    state.useDryQueue = false;
    state.queueItems = [];
  } else if (changed && (!hadVer || nextQ.count > 0) && (prevCount === 0 || ver > state.dryQueueVer)) {
    state.useDryQueue = true;
  }
  if (ver !== undefined && ver !== null) state.dryQueueVer = ver;
  renderDryQueue(nextQ);
  updateStartButton();
  if(changed){itemVersion=-1;queueRead++;state.queueItems=[];renderQueueTable()}
  if (changed && $("tab-queue")?.classList.contains("active")) loadQueueTab();
}

async function loadQueueTab() {
  if (!state.ready || !window.pywebview?.api?.get_dry_queue_items) return;
  if(queueWrites)return;
  const read=++queueRead;
  const res = await window.pywebview.api.get_dry_queue_items();
  if(queueWrites||read!==queueRead||!res?.ok||res.dry_queue_ver<state.dryQueueVer)return;
  if(res.dry_queue_ver>state.dryQueueVer)syncDryQueue(res.dry_queue,res.dry_queue_ver);
  itemVersion=res.dry_queue_ver;
  if (!res || !res.ok) return;
  state.queueItems = res.items || [];
  renderQueueTable();
}

function renderQueueTable() {
  const body = $("queueBody");
  const metaEl = $("queueMetaLine");
  if (!body || !metaEl) return;
  const items = state.queueItems || [];
  if (!items.length) {
    metaEl.textContent = t("qEmpty");
    body.innerHTML = "";
    return;
  }
  const sortMode = $("queueSortSelect")?.value || "avg_asc";
  const q = ($("queueSearch")?.value || "").trim().toLowerCase();
  const filtered = items.filter(it => !q || String(it.path || "").toLowerCase().includes(q));
  filtered.sort((a, b) => {
    if (sortMode === "avg_asc") return (a.avg ?? 1e12) - (b.avg ?? 1e12);
    if (sortMode === "p5_asc") return (a.p5 ?? 1e12) - (b.p5 ?? 1e12);
    if (sortMode === "size_desc") return (b.size || 0) - (a.size || 0);
    if (sortMode === "size_asc") return (a.size || 0) - (b.size || 0);
    return String(a.path || "").localeCompare(String(b.path || ""));
  });
  const selItems = items.filter(it => it.enabled);
  const totB = items.reduce((s, it) => s + (it.size || 0), 0);
  const selB = selItems.reduce((s, it) => s + (it.size || 0), 0);
  const truncNote = filtered.length > 1500 ? t("qTruncFmt", { shown: 1500, tot: filtered.length }) : "";
  metaEl.textContent = t("qMetaFmt", {
    sel: selItems.length, tot: items.length,
    selG: (selB / (1024 ** 3)).toFixed(2), totG: (totB / (1024 ** 3)).toFixed(2),
    tgt: state.dryQueue?.target || "", thr: Math.round(state.dryQueue?.threshold || 0),
  }) + truncNote;
  const revTitle = escapeHtml(t("qRevealTitle"));
  body.innerHTML = filtered.slice(0, 1500).map(it => {
    const sz = ((it.size || 0) / (1024 * 1024)).toFixed(1) + " MiB";
    const avgT = it.avg !== null && it.avg !== undefined ? `${Math.round(it.avg)}` : "—";
    const p5T = it.p5 !== null && it.p5 !== undefined ? `${Math.round(it.p5)}` : "—";
    const trigCls = it.trigger === "P5" ? "st-warn" : "st-err";
    return `
      <tr>
        <td><input type="checkbox" data-qpath="${escapeHtml(it.path)}" ${it.enabled ? "checked" : ""} onchange="onQueueItemCheck(this.dataset.qpath, this.checked)" ${state.running ? "disabled" : ""}></td>
        <td class="mono" style="white-space:nowrap;">${avgT}</td>
        <td class="mono" style="white-space:nowrap;">${p5T}</td>
        <td><span class="st-pill ${trigCls}">${escapeHtml(it.trigger || "—")}</span></td>
        <td class="mono" style="white-space:nowrap;">${sz}</td>
        <td class="mono queue-link" style="word-break:break-all;" data-qpath="${escapeHtml(it.path)}" onclick="revealFile(this.dataset.qpath)" title="${revTitle}">${escapeHtml(it.path)}</td>
      </tr>`;
  }).join("");
}

function queueBusy(){
  if(!queueWrites)return false;
  showToast(lx("Ukládám výběr. Zkus to znovu za okamžik.","Saving selection. Please retry shortly."),"warn");
  return true;
}
function persistQueueSelection(sortMode = "keep") {
  if(itemVersion!==state.dryQueueVer){
    showToast(lx("Zkontroluj aktualizovanou frontu.","Review the updated queue."),"warn");
    return loadQueueTab();
  }
  const disabled=state.queueItems.filter(it=>!it.enabled).map(it=>it.path);
  const epoch=queueEpoch;
  queueWrites++;queueRead++;
  queueTail=queueTail.then(async()=>{
    if(epoch!==queueEpoch)return;
    const res=await window.pywebview.api.update_dry_queue_selection(disabled,sortMode,itemVersion);
    if(!res?.ok)throw new Error(res?.error||"Queue");
    itemVersion=state.dryQueueVer=res.dry_queue_ver;
    state.dryQueue=res.dry_queue;
    renderDryQueue(res.dry_queue);
    updateStartButton();
  }).catch(e=>{
    queueEpoch++;itemVersion=-1;
    showToast(String(e),"err");
  }).finally(async()=>{
    queueWrites--;
    if(!queueWrites && itemVersion===-1){
      try{await loadQueueTab()}catch(e){showToast(String(e),"err")}
    }
  });
  return queueTail;
}

async function onQueueItemCheck(path, checked) {
  if (state.running) { renderQueueTable(); return; }
  const it = state.queueItems.find(x => x.path === path);
  if (it) it.enabled = !!checked;
  renderQueueTable();
  await persistQueueSelection("keep");
}

async function queueSelectAll(val) {
  if (state.running) return;
  const q = ($("queueSearch")?.value || "").trim().toLowerCase();
  state.queueItems.forEach(it => {
    if (!q || String(it.path || "").toLowerCase().includes(q)) it.enabled = !!val;
  });
  renderQueueTable();
  await persistQueueSelection("keep");
}

async function queueInvertSelection() {
  if (state.running) return;
  const q = ($("queueSearch")?.value || "").trim().toLowerCase();
  state.queueItems.forEach(it => {
    if (!q || String(it.path || "").toLowerCase().includes(q)) it.enabled = !it.enabled;
  });
  renderQueueTable();
  await persistQueueSelection("keep");
}

async function queueRemoveUnchecked() {
  if (state.running) return;
  const rem = state.queueItems.filter(it => !it.enabled).map(it => it.path);
  if (!rem.length) { showToast(t("toastNoUnchecked"), "ok"); return; }
  if(queueBusy())return;
  const res = await window.pywebview.api.remove_dry_queue_items(rem,itemVersion);
  if (res && res.ok) {
    state.queueItems = state.queueItems.filter(it => it.enabled);
    syncDryQueue(res.dry_queue, res.dry_queue_ver);
    renderQueueTable();
    showToast(t("toastRemovedQ", { n: rem.length }), "ok");
  } else if (res && res.error) showToast(res.error, "err");
}

async function onQueueSortChange() {
  if (state.running) return;
  renderQueueTable();
  scheduleSaveConfig();
  if (!state.running && state.queueItems.length) {
    await persistQueueSelection($("queueSortSelect").value);
  }
}

async function revealFile(path) {
  const res = await window.pywebview.api.reveal_in_explorer(path);
  if (!res.ok) showToast(res.error || t("toastRevealErr"), "err");
}

function onQueueToggle() {
  state.useDryQueue = $("chkUseDryQueue").checked && (state.dryQueue?.count || 0) > 0;
  renderDryQueue(state.dryQueue);
  updateStartButton();
}

async function clearDryQueue() {
  if (state.running) return;
  if(queueBusy())return;
  const res = await window.pywebview.api.clear_dry_queue(state.dryQueueVer);
  if (res && res.ok) {
    state.useDryQueue = false;
    syncDryQueue(res.dry_queue, res.dry_queue_ver);
    showToast(t("toastClearedQ"), "ok");
  } else if (res && res.error) {
    showToast(res.error, "err");
  }
}

async function scanAllAvailable(){
  if(state.running)return;
  const root=$('targetInput').value.trim();
  if(!root)return showToast(lx('Vyber cíl','Choose target'),'err');
  const msg=root+'\n\n'+lx('Pouze čtení včetně systémových a malých souborů. Ignoruje filtry včetně herních. Nepřístupné položky, přesměrování a offline data budou uvedeny v CSV. Nepřipraví soubory k obnově. Původní fronta zůstane beze změny. Může trvat dlouho.','Includes system and small files. Ignores filters including games. Unavailable entries, redirects and offline data are listed in CSV. Read only, no refresh selection. The existing queue stays unchanged. This may take a long time.');
  if(!await openModal($('scanAllFiles').textContent,msg,lx('Spustit čtení','Start reading'))||state.running)return;
  setMode(false);
  switchTab('console');
  try{
    const r=await window.pywebview.api.scan_all_files(root,+$('thresholdInput').value,+$('blockMbInput').value,$('chkThermal').checked?+$('thermalMaxInput').value:70);
    if(!r.ok)showToast(r.error,'err')
  }catch(e){showToast(String(e),'err')}
}
function setMode(apply) {
  if (state.running) return;
  if (apply && xo.diagnostic) { showToast(lx('Jen diagnostika — Refresh je zablokován.', 'Diagnostics only — Refresh is blocked.'), 'err'); return; }
  state.applyMode = !!apply;
  $("segDry").classList.toggle("active", !state.applyMode);
  $("segApply").classList.toggle("active", state.applyMode);
  renderDryQueue(state.dryQueue);
  updateStartButton();
}

function updateP5() {
  showProfile();
  if ($("chkAvgOnly")?.checked) {
    $("p5Preview").textContent = t("p5Off");
    return;
  }
  const raw = $("thresholdInput").value.trim().replace(",", ".");
  const v = Number(raw);
  $("p5Preview").textContent = Number.isFinite(v) && v > 0 ? `P5: ${Math.round(v * 0.6)}` : t("p5Invalid");
}

function formatEta(sec) {
  if (sec === null || sec === undefined || !Number.isFinite(sec) || sec < 0) return "";
  const s = Math.round(sec);
  if (s < 60) return `~${s} s`;
  const m = Math.floor(s / 60);
  const r = s % 60;
  if (m < 60) return `~${m} min ${r} s`;
  const h = Math.floor(m / 60);
  const rm = m % 60;
  return `~${h} h ${rm} min`;
}

function updateProgressUI(prog, running, paused) {
  state.lastProgress = prog;
  const track = $("progTrack");
  const bar = $("progBar");
  const tbwTrack = $("tbwTrack");
  const tbwBar = $("tbwBar");
  const leftEl = $("progLeft");
  const rightEl = $("progRight");
  if (!track || !bar || !leftEl || !rightEl) return;

  if (!prog || prog.mode === "none") {
    track.classList.remove("indeterminate");
    bar.style.width = "0%";
    tbwTrack.classList.remove("visible");
    leftEl.textContent = running ? t("processing") : t("readyToRun");
    rightEl.textContent = "";
    return;
  }

  const gib = b => ((b || 0) / (1024 ** 3)).toFixed(2);
  const leftParts = [];
  if (prog.mode === 'all_files') {
    track.classList.toggle('indeterminate',!!running);
    bar.style.width='0%';
    leftParts.push(lx('Přečteno','Read')+' '+gib(prog.done_bytes)+' GiB');
    if(prog.used_bytes>0)leftParts.push(lx('Obsazeno','Used')+' '+gib(prog.used_bytes)+' GiB');
    leftParts.push(lx('Vynecháno','Skipped')+' '+(prog.skipped||0));
    if(prog.unknown)leftParts.push(lx('Neznámá velikost','Size unknown')+' '+prog.unknown);
  } else if (prog.mode === 'file_scan' || prog.mode === 'inventory') {
    const measured=prog.mode==='file_scan';
    track.classList.toggle('indeterminate',!!running);
    bar.style.width='0%';
    leftParts.push((measured?lx('Změřeno','Measured'):lx('Bez měření','Unmeasured'))+' '+gib(prog.done_bytes)+' GiB');
    if(measured && prog.used_bytes>0){
      const ratio=100*prog.done_bytes/prog.used_bytes;
      leftParts.push(lx('Obsazeno','Used')+' '+gib(prog.used_bytes)+' GiB');
      leftParts.push(lx('Poměr','Ratio')+' '+ratio.toFixed(2)+' %');
      if(!running)bar.style.width=Math.min(100,ratio)+'%';
    }
    if(!running&&prog.cur_phase)leftParts.push(escapeHtml(prog.cur_phase));
  } else if (prog.mode === "exact") {
    const pctVal = (prog.pct !== null && prog.pct !== undefined) ? prog.pct : 0;
    track.classList.remove("indeterminate");
    bar.style.width = `${Math.max(0, Math.min(100, pctVal)).toFixed(1)}%`;
    leftParts.push(`<span class="prog-pct">${pctVal.toFixed(1)} %</span>`);
    leftParts.push(`${gib(prog.done_bytes)} / ${gib(prog.total_bytes)} GiB`);
    if (prog.files_total > 0) leftParts.push(`${prog.files_done} / ${prog.files_total} ${t("filesShort")}`);
  } else if (prog.mode === "approx" && prog.pct !== null && prog.pct !== undefined) {
    track.classList.remove("indeterminate");
    bar.style.width = `${Math.max(0, Math.min(100, prog.pct)).toFixed(1)}%`;
    const prefix = running || prog.pct < 100 ? "~" : "";
    leftParts.push(`<span class="prog-pct">${prefix}${prog.pct.toFixed(1)} %</span>`);
    leftParts.push(`${gib(prog.done_bytes)} / ~${gib(prog.total_bytes)} GiB`);
  } else if (prog.mode === "done") {
    track.classList.remove("indeterminate");
    const pctVal = (prog.pct !== null && prog.pct !== undefined) ? prog.pct : 100;
    bar.style.width = `${Math.max(0, Math.min(100, pctVal)).toFixed(1)}%`;
    if (pctVal >= 100) leftParts.push(`<span class="prog-pct">100.0 %</span>`);
    leftParts.push(t("doneGib", { g: gib(prog.done_bytes) }));
  } else if (running) {
    track.classList.add("indeterminate");
    leftParts.push(t("processedGib", { g: gib(prog.done_bytes) }));
  } else {
    track.classList.remove("indeterminate");
    bar.style.width = "0%";
    leftParts.push(t("readyToRun"));
  }

  if (running && prog.cur_file_pct !== null && prog.cur_file_pct !== undefined) {
    const ph = prog.cur_phase ? `${prog.cur_phase} ` : "";
    leftParts.push(`${escapeHtml(ph)}${Math.round(prog.cur_file_pct)} %`);
  } else if (prog.cur_phase && (prog.mode === "done" || prog.pct >= 100 || running)) {
    leftParts.push(escapeHtml(prog.cur_phase));
  }
  leftEl.innerHTML = leftParts.join("  ·  ");

  const rightParts = [];
  if (running && paused) {
    rightParts.push(t("etaPaused"));
  } else if (running && prog.eta_s !== null && prog.eta_s !== undefined) {
    rightParts.push(`ETA: ${formatEta(prog.eta_s)}`);
  }
  if (prog.speed_mb_s !== null && prog.speed_mb_s !== undefined && prog.speed_mb_s > 0) {
    rightParts.push(`${Math.round(prog.speed_mb_s)} MB/s`);
  }
  if (prog.apply_mode && prog.tbw_limit_bytes > 0) {
    const tbwPct = Math.min(100, (prog.tbw_used_bytes / prog.tbw_limit_bytes) * 100);
    const cls = tbwPct >= 95 ? "hot" : (tbwPct >= 80 ? "warn" : "");
    rightParts.push(`<span class="prog-tbw ${cls}">TBW ${gib(prog.tbw_used_bytes)} / ${gib(prog.tbw_limit_bytes)} GiB (${Math.round(tbwPct)} %)</span>`);
    tbwTrack.classList.add("visible");
    tbwBar.style.width = `${tbwPct.toFixed(1)}%`;
    tbwBar.classList.toggle("hot", tbwPct >= 95);
  } else {
    tbwTrack.classList.remove("visible");
  }
  rightEl.innerHTML = rightParts.join("  |  ");
}

function applyPreset(thresh, minMb, method, incSys, full, target, verifySha) {
  if (state.running) return;
  if (target) {restoreGames();$("targetInput").value = target;}
  manualProfile=true;
  $("thresholdInput").value = String(thresh);
  $("minSizeInput").value = String(minMb);
  chooseMethod(method);
  $("chkSystem").checked = incSys;
  $("chkFull").checked = full;
  if (verifySha !== null && verifySha !== undefined) {
    $("chkVerifySha").checked = verifySha;
  }
  syncMethodLocks();
  updateP5();
  highlightActiveDrive();
  scheduleSaveConfig();
  showToast(t("toastPreset"), "ok");
}

function setControlsDisabled(disabled) {
  const ids = [
    "targetInput", "btnBrowse", "segDry", "segApply", "scanAllFiles",
    "preG5", "preG4", "preG3", "preSata", "preOS", "preFull", "methodSelect",
    "thresholdInput", "minSizeInput", "maxWriteInput", "blockMbInput",
    "chkSystem", "chkFull", "chkVerifySha", "chkAvgOnly", "chkAutoTrim", "chkJitter", "chkThermal", "thermalMaxInput", "chkOneDrive", "chkIgnoreLog",
    "chkUseDryQueue", "btnClearQueue", "btnProbeThresh", "btnSaveProfile", "customProfSelect", "btnDelProfile",
    "queueSortSelect", "btnQAll", "btnQNone", "btnQInv", "btnQRem", "btnDelHistory",
    "btnStart", "btnTrim", "gameEdit", "gameOff", "gameOnly"
  ];
  ids.forEach(id => { const el = $(id); if (el) el.disabled = disabled; });
  document.querySelectorAll("#queueBody input[type=checkbox]").forEach(cb => { cb.disabled = disabled; });
  $("btnStop").disabled = !disabled;
  $("btnPause").disabled = !disabled;
  $("ezDrive").disabled=disabled;
  $("resetDefaults").disabled=disabled;
  if (!disabled) applyDiagnosticLock();
  syncMethodLocks();
}

function renderDrives(drives) {
  state.lastDrives = drives || [];
  if(!manualProfile&&!state.running)autoProfile();
  if (state.uiMode==='ez') {updateEzDrives();updateEzSummary()}
  const strip = $("drivesStrip");
  if (!drives || !drives.length) {
    strip.innerHTML = `<div style="padding:10px 14px;color:var(--text-dim);font-size:12px;">${escapeHtml(state.lang === "en" ? "No local fixed drives detected." : "Žádné lokální pevné disky nebyly nalezeny.")}</div>`;
    return;
  }
  const activeVal = normDriveVal($("targetInput").value);
  strip.innerHTML = drives.map((d, dIdx) => {
    const isAct = normDriveVal(activeVal).startsWith(d.drive.toUpperCase());
    let tempCls = "";
    let tempTxt = "— °C";
    if (d.temp_c !== null && d.temp_c !== undefined) {
      tempTxt = `${d.temp_c} °C`;
      if (d.temp_c >= 65) tempCls = "hot";
      else if (d.temp_c >= 52) tempCls = "warm";
      else tempCls = "cool";
    }
    const sensors = Array.isArray(d.sensors_c) ? d.sensors_c : [];
    const extraSensors = sensors.length > 1 ? sensors.slice(1).join("/") + "°" : "";
    const model = d.model || t("drvLocal");
    const physTxt = (d.phys_num !== null && d.phys_num !== undefined) ? t("drvDisk", { n: d.phys_num }) : "";
    const busTag = d.bus_type ? `<span class="drive-tag bus">${escapeHtml(d.bus_type)}</span>` : "";
    const curGen = d.pcie_cur_gen || null;
    const maxGen = d.pcie_max_gen || null;
    const dispGen = curGen || maxGen;
    const gtsMap = { 1: "2.5 GT/s", 2: "5 GT/s", 3: "8 GT/s", 4: "16 GT/s", 5: "32 GT/s", 6: "64 GT/s" };
    let genTag = "";
    if (dispGen) {
      const lowered = curGen && maxGen && curGen < maxGen;
      const gCls = lowered ? "warn" : (dispGen >= 5 ? "gen5" : (dispGen === 4 ? "gen4" : "gen3"));
      const gTxt = lowered ? `Gen${curGen}/${maxGen}` : `Gen${dispGen}`;
      genTag = `<span class="drive-tag ${gCls}">${escapeHtml(gTxt)}</span>`;
    }
    const fmtTag = d.sector_fmt
      ? `<span class="drive-tag ${d.sector_fmt === "4Kn" ? "fmt4kn" : "fmt512"}">${escapeHtml(d.sector_fmt)}</span>`
      : "";
    const hddTag = d.media_type === "HDD" ? '<span class="drive-tag hdd">HDD</span>' : "";
    const fsTag = (d.fs_type && d.fs_type.toUpperCase() !== "NTFS") ? `<span class="drive-tag warn">${escapeHtml(d.fs_type)}</span>` : "";
    const healthPct = (d.health_pct !== null && d.health_pct !== undefined)
      ? Math.max(0, Math.min(100, Math.round(Number(d.health_pct))))
      : ((d.pct_used !== null && d.pct_used !== undefined) ? Math.max(0, Math.min(100, 100 - Math.round(Number(d.pct_used)))) : null);
    const hasCrit = !!(d.crit_warning && d.crit_warning !== 0);
    const hasNvmeErr = !!(d.media_errors && d.media_errors > 0);
    const healthWarn = ((healthPct !== null && healthPct < 30) || hasNvmeErr || hasCrit) ? '<span class="drive-tag warn">⚠</span>' : "";
    let healthPill = "";
    if (healthPct !== null) {
      const hCls = (healthPct < 30 || hasCrit) ? "bad" : ((healthPct < 70 || hasNvmeErr) ? "warn" : "good");
      const heartSvg = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 14.2s-5.7-3.5-6.9-7.1C.3 4.7 1.8 2.5 4.2 2.5c1.5 0 2.9.8 3.8 2.1.9-1.3 2.3-2.1 3.8-2.1 2.4 0 3.9 2.2 3.1 4.6-1.2 3.6-6.9 7.1-6.9 7.1z"/></svg>';
      healthPill = `<span class="drive-health ${hCls}" title="${escapeHtml(t("drvHealthTitle", { h: healthPct }))}">${heartSvg}${healthPct}%</span>`;
    }
    const alignWarn = d.aligned === false ? `<span class="drive-tag warn" title="${escapeHtml(t("drvAlignWarnTitle"))}">${escapeHtml(t("drvAlignWarn"))}</span>` : "";

    return `
      <div class="drive-card ${isAct ? "active" : ""}" tabindex="0" role="button" data-drive="${escapeHtml(d.drive)}" data-didx="${dIdx}" onmouseenter="showDriveTip(event,Number(this.dataset.didx))" onmousemove="moveDriveTip(event)" onmouseleave="hideDriveTip()" onfocus="showDriveTipEl(this,Number(this.dataset.didx))" onblur="hideDriveTip()" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();selectDrive(this.dataset.drive);}" onclick="selectDrive(this.dataset.drive)">
        <div class="drive-top">
          <div class="drive-letter">${escapeHtml(d.drive)}${d.is_system ? '<span class="drive-tag">OS</span>' : ""}${hddTag}${fsTag}${busTag}${genTag}${fmtTag}${healthWarn}${alignWarn}</div>
          <div class="drive-temp-wrap">
            ${extraSensors ? `<span class="drive-temp-sub">${escapeHtml(extraSensors)}</span>` : ""}
            <span class="drive-temp ${tempCls}">${tempTxt}</span>
          </div>
        </div>
        <div class="drive-model"><span class="drive-model-name">${escapeHtml(model)}</span><span class="drive-model-right">${healthPill}${physTxt ? `<span class="drive-phys">${escapeHtml(physTxt)}</span>` : ""}</span></div>
        <div class="bar"><span style="width:${Math.min(100, Math.max(0, d.used_pct || 0))}%"></span></div>
        <div class="drive-cap"><span>${escapeHtml(t("drvUsed", { u: d.used_gb, p: d.used_pct }))}</span><span>${escapeHtml(t("drvFree", { f: d.free_gb }))}</span></div>
      </div>`;
  }).join("");
  hideDriveTip();
}

function buildDriveTipHtml(d) {
  const loc = numLoc();
  const fmtNum = v => Number(v).toLocaleString(loc);
  const fmtTb = v => Number(v).toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const row = (k, v, cls = "") => `<span class="dt-k">${escapeHtml(k)}</span><span class="dt-v ${cls}">${escapeHtml(v)}</span>`;
  const model = d.model || t("drvLocal");
  const physTxt = (d.phys_num !== null && d.phys_num !== undefined) ? t("drvDisk", { n: d.phys_num }) : "";
  const sensors = Array.isArray(d.sensors_c) ? d.sensors_c : [];
  const curGen = d.pcie_cur_gen || null;
  const maxGen = d.pcie_max_gen || null;
  const dispGen = curGen || maxGen;
  const gtsMap = { 1: "2.5 GT/s", 2: "5 GT/s", 3: "8 GT/s", 4: "16 GT/s", 5: "32 GT/s", 6: "64 GT/s" };
  const healthPct = (d.health_pct !== null && d.health_pct !== undefined)
    ? Math.max(0, Math.min(100, Math.round(Number(d.health_pct))))
    : ((d.pct_used !== null && d.pct_used !== undefined) ? Math.max(0, Math.min(100, 100 - Math.round(Number(d.pct_used)))) : null);
  const hasCrit = !!(d.crit_warning && d.crit_warning !== 0);
  const hasErr = !!(d.media_errors && d.media_errors > 0);
  const hCls = (healthPct !== null && (healthPct < 30 || hasCrit)) ? "bad" : ((healthPct !== null && (healthPct < 70 || hasErr)) ? "warn" : "good");
  const hBadge = healthPct !== null ? `<span class="drive-health ${hCls}">${healthPct}%</span>` : "";

  const devRows = [];
  if (d.media_type) devRows.push(row(t("dtLblType"), d.media_type, d.media_type === "HDD" ? "warn" : ""));
  if (d.bus_type) devRows.push(row(t("dtLblBus"), d.bus_type));
  if (dispGen) {
    const curStr = `Gen${curGen || maxGen}${d.pcie_cur_width ? " x" + d.pcie_cur_width : ""}`;
    const maxStr = maxGen ? `Gen${maxGen}${d.pcie_max_width ? " x" + d.pcie_max_width : ""}` : "";
    const gts = gtsMap[curGen || maxGen] || "";
    const linkVal = (maxStr && maxStr !== curStr) ? `${curStr} (max ${maxStr})` : `${curStr}${gts ? " · " + gts : ""}`;
    devRows.push(row(t("dtLblPcie"), linkVal, (curGen && maxGen && curGen < maxGen) ? "warn" : ""));
  }
  if (d.logical_sector_b && d.physical_sector_b) {
    devRows.push(row(t("dtLblSec"), `${d.logical_sector_b}/${d.physical_sector_b} B (${d.sector_fmt})`));
    devRows.push(row(t("dtLblAlign"), d.aligned === false ? t("drvTipUnaligned", { o: d.sector_offset_b }) : t("drvTipAligned", { o: d.sector_offset_b || 0 }), d.aligned === false ? "warn" : "good"));
  }
  if (d.temp_c !== null && d.temp_c !== undefined) {
    const tCls = d.temp_c >= 65 ? "bad" : (d.temp_c >= 52 ? "warn" : "good");
    devRows.push(row(t("dtLblTemp"), `${d.temp_c} °C`, tCls));
    if (sensors.length > 1) devRows.push(row(t("dtLblSens"), sensors.map((v, i) => `S${i}:${v}°`).join(" ")));
    const lims = [];
    if (d.warn_temp_c) lims.push(`${d.warn_temp_c}°`);
    if (d.crit_temp_c) lims.push(`${d.crit_temp_c}°`);
    if (lims.length) devRows.push(row(t("dtLblLim"), lims.join(" / ")));
  } else {
    devRows.push(row(t("dtLblTemp"), "—"));
  }

  const smRows = [];
  if (healthPct !== null) smRows.push(row(t("dtLblHealth"), `${healthPct} %`, hCls));
  if (d.pct_used !== null && d.pct_used !== undefined) smRows.push(row(t("dtLblWear"), `${d.pct_used} %`, d.pct_used >= 80 ? "warn" : ""));
  if (d.avail_spare !== null && d.avail_spare !== undefined) {
    const thrS = (d.avail_spare_thresh !== null && d.avail_spare_thresh !== undefined) ? ` (min ${d.avail_spare_thresh}%)` : "";
    const spBad = (d.avail_spare_thresh !== null && d.avail_spare_thresh !== undefined && d.avail_spare <= d.avail_spare_thresh);
    smRows.push(row(t("dtLblSpare"), `${d.avail_spare} %${thrS}`, spBad ? "bad" : ""));
  }
  if (d.tb_read !== null && d.tb_read !== undefined) smRows.push(row(t("dtLblRead"), `${fmtTb(d.tb_read)} TB`));
  if (d.tb_written !== null && d.tb_written !== undefined) smRows.push(row(t("dtLblWrite"), `${fmtTb(d.tb_written)} TB`));
  if (d.power_on_hours !== null && d.power_on_hours !== undefined) smRows.push(row(t("dtLblPoh"), `${fmtNum(d.power_on_hours)} h`));
  if (d.power_cycles !== null && d.power_cycles !== undefined) smRows.push(row(t("dtLblCycles"), `${fmtNum(d.power_cycles)}×`));
  if (d.unsafe_shutdowns !== null && d.unsafe_shutdowns !== undefined) smRows.push(row(t("dtLblUnsafe"), `${fmtNum(d.unsafe_shutdowns)}×`));
  if (d.media_errors !== null && d.media_errors !== undefined) smRows.push(row(t("dtLblErr"), fmtNum(d.media_errors), hasErr ? "bad" : "good"));
  if (d.error_log_entries !== null && d.error_log_entries !== undefined) smRows.push(row(t("dtLblErrLog"), fmtNum(d.error_log_entries)));

  const warnHtml = hasCrit
    ? `<div class="dt-warn">${escapeHtml(t("drvTipCritWarn", { w: "0x" + Number(d.crit_warning).toString(16).toUpperCase().padStart(2, "0") }))}</div>`
    : "";
  const smartBlock = smRows.length
    ? `<div class="dt-sep"></div><div class="dt-sec">${escapeHtml(t("dtSecSmart"))}</div><div class="dt-grid">${smRows.join("")}</div>${warnHtml}`
    : `<div class="dt-sep"></div><div class="dt-k">${escapeHtml(t("drvTipSmartNA"))}</div>`;

  return `<div class="dt-head"><span class="dt-title">${escapeHtml(d.drive)} ${escapeHtml(model)}${physTxt ? " · " + escapeHtml(physTxt) : ""}</span>${hBadge}</div><div class="dt-sec">${escapeHtml(t("dtSecDev"))}</div><div class="dt-grid">${devRows.join("")}</div>${smartBlock}`;
}

function positionDriveTip(ev) {
  const tip = $("driveTip");
  if (!tip || !tip.classList.contains("open")) return;
  const pad = 10;
  const tw = tip.offsetWidth || 300;
  const th = tip.offsetHeight || 220;
  let x = ev.clientX + 14;
  let y = ev.clientY + 16;
  if (x + tw + pad > window.innerWidth) x = Math.max(pad, ev.clientX - tw - 14);
  if (y + th + pad > window.innerHeight) y = Math.max(pad, ev.clientY - th - 12);
  tip.style.left = x + "px";
  tip.style.top = y + "px";
}

function showDriveTip(ev, idx) {
  const d = (state.lastDrives || [])[idx];
  const tip = $("driveTip");
  if (!d || !tip) return;
  tip.innerHTML = buildDriveTipHtml(d);
  tip.classList.add("open");
  tip.setAttribute("aria-hidden", "false");
  positionDriveTip(ev);
}

function moveDriveTip(ev) {
  positionDriveTip(ev);
}

function showDriveTipEl(el, idx) {
  if (!el) return;
  const r = el.getBoundingClientRect();
  showDriveTip({ clientX: r.left + 40, clientY: r.bottom }, idx);
}

function hideDriveTip() {
  const tip = $("driveTip");
  if (!tip) return;
  tip.classList.remove("open");
  tip.setAttribute("aria-hidden", "true");
}

function normDriveVal(v) {
  const s = String(v || "").trim().replace(/\//g, "\\").toUpperCase();
  return /^[A-Z]:$/.test(s) ? (s + "\\") : s;
}

function highlightActiveDrive() {
  if(normDriveVal(gameRoot)!==normDriveVal($('targetInput').value))restoreGames();
  updateStartButton();
  $('scope12').textContent=xo.min_age?lx('Min. stáří ','Min. age ')+xo.min_age+' d':'';
  scheduleEzVolume();
  schedule113();
  const activeVal = normDriveVal($("targetInput").value);
  document.querySelectorAll(".drive-card").forEach(card => {
    const d = (card.getAttribute("data-drive") || "").toUpperCase();
    card.classList.toggle("active", activeVal.startsWith(d));
  });
}

function selectDrive(drive) {
  if (state.running) return;
  restoreGames();$("targetInput").value = drive;
  manualProfile=false;autoProfile(true);
  highlightActiveDrive();
  scheduleSaveConfig();
}

async function copyTextSafe(txt) {
  if (window.pywebview?.api?.copy_to_clipboard) {
    try {
      const r = await window.pywebview.api.copy_to_clipboard(txt);
      if (r && r.ok) return true;
    } catch (_) {}
  }
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(txt);
      return true;
    }
  } catch (_) {}
  try {
    const ta = document.createElement("textarea");
    ta.value = txt;
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(ta);
    return !!ok;
  } catch (_) {
    return false;
  }
}

async function openDiagnostics() {
  if (!window.pywebview?.api?.get_drive_diagnostics) return;
  showToast(t("diagLoading"), "ok");
  let res;
  try { res = await window.pywebview.api.get_drive_diagnostics(); }
  catch (_) { showToast(t("diagErr"), "err"); return; }
  if (!res || !res.ok) { showToast(t("diagErr"), "err"); return; }
  let copyIt = false;
  $("modalBody").classList.add("mono");
  try {
    copyIt = await openModal(t("diagTitle"), res.report || "", t("diagCopy"), false);
  } finally {
    $("modalBody").classList.remove("mono");
  }
  if (copyIt && res.report) {
    const ok = await copyTextSafe(res.report);
    showToast(ok ? t("toastCopied") : t("toastCopyErr"), ok ? "ok" : "err");
  }
}

async function refreshDrives() {
  if (!state.ready || state.telemetryInFlight || !window.pywebview?.api?.refresh_telemetry) return;
  state.telemetryInFlight = true;
  try {
    const res = await window.pywebview.api.refresh_telemetry($("targetInput").value);
    if (res && res.drives) renderDrives(res.drives);
  } catch (_) {
  } finally {
    state.telemetryInFlight = false;
  }
}

async function browseFolder() {
  const chosen = await window.pywebview.api.browse_folder($("targetInput").value);
  if (chosen) {
    restoreGames();$("targetInput").value = chosen;manualProfile=false;autoProfile(true);
    highlightActiveDrive();
    scheduleSaveConfig();
  }
}

async function openAppFolder() {
  const res = await window.pywebview.api.open_app_folder();
  if (!res.ok) showToast(t("toastOpenFolderErr", { e: res.error }), "err");
}

function syncThermalRowState() {
  const chk = $("chkThermal");
  const row = chk ? chk.closest(".toggle-row") : null;
  if (row) row.classList.toggle("thermal-off", !chk.checked);
}

function scheduleSaveConfig() {
  syncThermalRowState();
  if (!state.ready || state.uiMode === "ez" || !window.pywebview?.api?.save_config) return;
  clearTimeout(state.saveCfgTimer);
  state.saveCfgTimer = setTimeout(() => {
    window.pywebview.api.save_config(collectConfig(true));
  }, 400);
}

function applySavedConfig(cfg) {
  if (!cfg || typeof cfg !== "object") return;
  if(cfg.target){restoreGames(cfg);$("targetInput").value=cfg.target}
  if (cfg.method && ["replace", "hybrid", "move", "safe"].includes(cfg.method)) $("methodSelect").value = cfg.method;
  const preset = methodDefaults[$("methodSelect").value];
  cfg = {...preset,...cfg};
  selectAllGroups(cfg.system_exclusions,cfg.excluded_groups);
  if (cfg.threshold !== undefined) $("thresholdInput").value = String(cfg.threshold);
  if (cfg.min_size_mb !== undefined) $("minSizeInput").value = String(cfg.min_size_mb);
  if (cfg.max_write_gb !== undefined) $("maxWriteInput").value = String(cfg.max_write_gb);
  if (cfg.block_mb !== undefined) $("blockMbInput").value = String(cfg.block_mb);
  if (cfg.include_system !== undefined) $("chkSystem").checked = !!cfg.include_system;
  if (cfg.full_refresh !== undefined) $("chkFull").checked = !!cfg.full_refresh;
  if (cfg.avg_only !== undefined) $("chkAvgOnly").checked = !!cfg.avg_only;
  if (cfg.verify_move_sha !== undefined) $("chkVerifySha").checked = !!cfg.verify_move_sha;
  if (cfg.anti_jitter !== undefined) $("chkJitter").checked = !!cfg.anti_jitter;
  if (cfg.skip_onedrive !== undefined) $("chkOneDrive").checked = !!cfg.skip_onedrive;
  if (cfg.ignore_log !== undefined) $("chkIgnoreLog").checked = !!cfg.ignore_log;
  if (cfg.auto_trim !== undefined) $("chkAutoTrim").checked = !!cfg.auto_trim;
  if (cfg.thermal_guard !== undefined) $("chkThermal").checked = !!cfg.thermal_guard;
  if (cfg.thermal_max_c !== undefined) $("thermalMaxInput").value = String(cfg.thermal_max_c);
  for(const [id,key] of Object.entries(methodSwitches)) $(id).checked=!!cfg[key];
  labLabel();
  if (cfg.queue_order && $("queueSortSelect")) $("queueSortSelect").value = cfg.queue_order;
  updateP5();
  highlightActiveDrive();
}

function renderCustomProfiles(profs) {
  state.customProfiles = profs || {};
  const bar = $("customProfBar");
  const sel = $("customProfSelect");
  const prevVal = sel.value;
  const names = Object.keys(state.customProfiles);
  if (!names.length) {
    bar.style.display = "none";
    sel.innerHTML = "";
    return;
  }
  bar.style.display = "flex";
  sel.innerHTML = `<option value="">${escapeHtml(t("customProfOpt"))}</option>` + names.map(n => `<option value="${escapeHtml(n)}">${escapeHtml(n)}</option>`).join("");
  if (prevVal && names.includes(prevVal)) sel.value = prevVal;
}

async function saveCurrentProfile() {
  if (state.running) return;
  const name = await openInputModal(t("saveProfTitle"), t("saveProfBody"), t("saveProfPh"));
  if (!name) return;
  const res = await window.pywebview.api.save_custom_profile(name, collectConfig());
  if (res && res.ok) {
    renderCustomProfiles(res.profiles);
    showToast(t("toastProfSaved", { n: res.name }), "ok");
  } else if (res && res.error) showToast(res.error, "err");
}

function loadSelectedCustomProfile() {
  if (state.running) return;
  const name = $("customProfSelect").value;
  if (!name || !state.customProfiles[name]) return;
  applySavedConfig(state.customProfiles[name]);manualProfile=true;showProfile();
  scheduleSaveConfig();
  showToast(t("toastProfLoaded", { n: name }), "ok");
}

async function deleteSelectedCustomProfile() {
  if (state.running) return;
  const name = $("customProfSelect").value;
  if (!name) { showToast(t("toastProfPick"), "err"); return; }
  const res = await window.pywebview.api.delete_custom_profile(name);
  if (res && res.ok) {
    renderCustomProfiles(res.profiles);
    showToast(t("toastProfDeleted", { n: name }), "ok");
  }
}

async function probeThreshold() {
  if (state.running) return;
  const btn = $("btnProbeThresh");
  btn.disabled = true;
  btn.textContent = "...";
  try {
    const res = await window.pywebview.api.probe_drive_threshold($("targetInput").value.trim(), $("blockMbInput").value);
    if (res && res.ok) {
      manualProfile=true;$("thresholdInput").value = String(res.suggested_mb_s);
      if(xo.auto_block&&res.block_hint)$("blockMbInput").value=String(res.block_hint);
      updateP5();
      scheduleSaveConfig();
      if (res.estimated) {
        showToast(t("toastProbeEst", { b: res.bus_type || t("drvLocal"), s: res.suggested_mb_s }), "ok");
      } else {
        showToast(t("toastProbeOk", { m: res.measured_mb_s, n: res.files_used, s: res.suggested_mb_s }), "ok");
      }
    } else showToast(res?.error || t("toastProbeErr"), "err");
  } finally {
    btn.disabled = state.running;
    btn.textContent = "Auto";
  }
}

function collectConfig(forSave = false) {
  const base = {
    target: $("targetInput").value.trim(),
    apply: state.applyMode,
    ...gameState(),
    queue_version: state.dryQueueVer,
    use_dry_queue: !!(state.applyMode && state.useDryQueue && (state.dryQueue?.count || 0) > 0),
    queue_order: $("queueSortSelect")?.value || "avg_asc",
    method: $("methodSelect").value,
    smart_guard:$("chkSmart").checked, system_exclusions:$("chkExclude").checked, hybrid_fallback:$("chkFallback").checked, retry_locked:$("chkRetryLocked").checked, prefer_contiguous:$("chkContiguous").checked, verify_clusters:$("chkMapping").checked,
    excluded_groups:exclusionInputs().filter(el=>el.checked).map(el=>el.dataset.exclusion),
    threshold: $("thresholdInput").value,
    min_size_mb: $("minSizeInput").value,
    max_write_gb: $("maxWriteInput").value,
    block_mb: $("blockMbInput").value,
    include_system: $("chkSystem").checked,
    full_refresh: $("chkFull").checked,
    avg_only: $("chkAvgOnly").checked,
    verify_move_sha: $("chkVerifySha").checked,
    anti_jitter: $("chkJitter").checked,
    skip_onedrive: $("chkOneDrive").checked,
    ignore_log: $("chkIgnoreLog").checked,
    auto_trim: $("chkAutoTrim").checked,
    thermal_guard: $("chkThermal").checked,
    thermal_max_c: $("thermalMaxInput").value,
  };
  if (!forSave && state.uiMode === "ez") {
    base.use_dry_queue = base.apply && ezQueueMatches(base.target);
    const volume=state.ezVolume;
    const isOs=!!volume?.system;
    const qMethod=base.use_dry_queue ? (state.dryQueue.safe?'safe':state.dryQueue.method) : null;


    return {
      ...base,
      ez_defaults: true,
      ez_guid:volume?.guid,
      threshold:ezProfile(volume).threshold,
      calibrated12:!!(xo.calibrate12&&volume?.calibration?.avg),
      smart_guard:isOs || qMethod==='safe' || !!xo.selective,
      method: isOs || qMethod==="safe" ? "safe" : (qMethod || "replace"),
      min_size_mb: isOs ? "4" : "8",
      max_write_gb: "120",
      block_mb: "16",
      include_system: isOs,
      full_refresh: false,
      avg_only: false,
      verify_move_sha: true,
      anti_jitter: true,
      skip_onedrive: true,
      ignore_log: false,
      auto_trim: false,
      thermal_guard: true,
      thermal_max_c: "70",
    };
  }
  if(!forSave&&full4Active())Object.assign(base,{full4:true,measure4:$('measure4').checked,anti_jitter:false});
  return base;
}

async function onStartClick() {
  if (state.running || queueBusy()) return;
  if (state.uiMode==='ez') {
    const volume=state.ezVolume;
    if (!volume || volume.error || volume.target!==$('targetInput').value.trim()) {
      showToast(volume?.error || lx('Počkej na ověření cíle.','Wait for the target check.'),'err');
      return;
    }
    if (state.applyMode && state.dryQueue?.count && !ezQueueMatches(volume.target)) {
      showToast(lx('Fronta patří jinému cíli. Spusť Scan.','Queue target differs. Run Scan.'),'err');
      return;
    }
  }
  const cfg = collectConfig();
  if(cfg.apply&&cfg.game_root&&!cfg.use_dry_queue){
    showToast(lx('Pro herní výběr nejprve spusť Scan a použij frontu.','Run Game Scan first and use its queue.'),'err');return
  }
  if (cfg.apply && xo.diagnostic) {showToast(lx('Jen diagnostika','Diagnostics only'),'err');return;} labPolicy(cfg);
  if (cfg.apply) {
    let modalTitle = t("applyTitle");
    let modalBody = "";
    let btnText = t("applyBtn");
    const effTarget = (cfg.use_dry_queue && state.dryQueue?.target) ? state.dryQueue.target : cfg.target;
    if(cfg.use_dry_queue){
      const q=state.dryQueue;
      if((q.include_system!=null&&q.include_system!==cfg.include_system) ||
          (q.min_size_mb!=null&&Number(String(cfg.min_size_mb).replace(',','.'))!==Number(q.min_size_mb))){
        showToast(lx("Změnil se rozsah. Zopakuj Scan nebo vrať volby.","Scope changed. Scan again or restore settings.")+
          " · "+q.min_size_mb+" MiB · "+lx("Systémové složky","System folders")+" "+t(q.include_system?'yes':'no'),"err");
        return;
      }
    }
    if(!await prepare113(cfg,effTarget))return;
    const normEff = normDriveVal(effTarget);
    const drvInfo = (state.lastDrives || []).find(d => d.drive && normEff.startsWith(String(d.drive).toUpperCase()));
    const devWarns = [];
    if (drvInfo && drvInfo.media_type === "HDD") devWarns.push(t("hddWarn", { d: drvInfo.drive }));
    if (drvInfo && drvInfo.bus_type === "USB") devWarns.push(t("usbWarn", { d: drvInfo.drive }));
    if (drvInfo && drvInfo.fs_type && drvInfo.fs_type.toUpperCase() !== "NTFS") {
      devWarns.push(state.lang === "en" ? `Filesystem note: ${drvInfo.drive} uses ${drvInfo.fs_type} (NTFS Move/TRIM disabled; safe v1 Replace only).` : `Poznámka k FS: ${drvInfo.drive} používá ${drvInfo.fs_type} (NTFS Move/TRIM nedostupné; jen bezpečný V1 Replace).`);
    }
    if (drvInfo) {
      const hPct = (drvInfo.health_pct !== null && drvInfo.health_pct !== undefined)
        ? Number(drvInfo.health_pct)
        : ((drvInfo.pct_used !== null && drvInfo.pct_used !== undefined) ? Math.max(0, 100 - Number(drvInfo.pct_used)) : null);
      if (drvInfo.crit_warning && drvInfo.crit_warning !== 0) {
        devWarns.push(t("smartWarnCrit", { d: drvInfo.drive, w: "0x" + Number(drvInfo.crit_warning).toString(16).toUpperCase().padStart(2, "0") }));
      }
      if (drvInfo.media_errors && drvInfo.media_errors > 0) {
        devWarns.push(t("smartWarnErr", { d: drvInfo.drive, e: drvInfo.media_errors }));
      }
      if (drvInfo.avail_spare !== null && drvInfo.avail_spare !== undefined && drvInfo.avail_spare_thresh !== null && drvInfo.avail_spare_thresh !== undefined && Number(drvInfo.avail_spare) <= Number(drvInfo.avail_spare_thresh)) {
        devWarns.push(t("smartWarnSpare", { d: drvInfo.drive, s: drvInfo.avail_spare, t: drvInfo.avail_spare_thresh }));
      }
      if (hPct !== null && hPct < 70) {
        devWarns.push(t("smartWarnHealth", { d: drvInfo.drive, h: Math.round(hPct) }));
      }
    }
    if (drvInfo && (cfg.method === "replace" || cfg.method === "hybrid") && (drvInfo.free_gb < 10 || (drvInfo.total_gb > 0 && drvInfo.free_gb / drvInfo.total_gb < 0.05))) {
      devWarns.push(t("spaceWarn", { d: drvInfo.drive, f: drvInfo.free_gb }));
    }
    const spaceWarn = devWarns.join("\n");
    const extraLine = t("extraLineFmt", {
      th: cfg.thermal_guard ? `${t("yes")} (≥ ${cfg.thermal_max_c} °C)` : t("no"),
      at: cfg.auto_trim ? t("yes") : t("no"),
    });

    if (cfg.use_dry_queue && (state.dryQueue?.count || 0) > 0) {
      const q = state.dryQueue;
      const selCnt = q.selected_count !== undefined ? q.selected_count : q.count;
      const selBytes = q.selected_bytes !== undefined ? q.selected_bytes : q.total_bytes;
      const gib = (selBytes / (1024 ** 3)).toFixed(2);
      const warns = [];
      if(q.retry12)warns.push(lx('Bez potvrzeného zrychlení při poslední kontrole. Zvaž vyřazení souborů','No confirmed improvement in last check. Consider deselecting files')+' · '+q.retry12);

      if (q.reloaded) warns.push(lx("Fronta byla načtena z disku. Ověř uložený výběr. Pokud se poslední uložení nezdařilo, zruš obnovu a zopakuj Scan.", "Queue loaded from disk. Check the saved selection. If the last save failed, cancel and repeat Scan."));
      if (q.stopped) warns.push(t("qWarnStopped"));
      const qMethodNorm = q.safe ? "safe" : q.method;
      if (qMethodNorm && qMethodNorm !== cfg.method) warns.push(t("qWarnMethod", { a: qMethodNorm, b: cfg.method }));
      if (q.target && q.target.toLowerCase() !== cfg.target.toLowerCase()) warns.push(t("qWarnTarget", { a: q.target, b: cfg.target }));
      if (cfg.avg_only) warns.push(t("qWarnAvgOnly"));
      if (spaceWarn) warns.push(spaceWarn);
      modalTitle = t("applyQueueTitle");
      modalBody = t("qApplyBody", {
        sel: selCnt.toLocaleString(numLoc()), tot: q.count.toLocaleString(numLoc()), gib,
        tgt: q.target, method: cfg.method, order: cfg.queue_order,
        tbw: cfg.max_write_gb, blk: cfg.block_mb, extra: extraLine,
        warns: warns.length ? "\n\n" + warns.join("\n") : "",
      });
      btnText = t("applyQueueBtn");
    } else {
      const modeDesc = cfg.full_refresh
        ? t("applyModeFull")
        : (cfg.avg_only ? t("applyModeAvg", { t: cfg.threshold }) : t("applyModeSmart", { t: cfg.threshold }));
      modalBody = t("applyBody", {
        tgt: cfg.target, method: cfg.method, mode: modeDesc,
        sys: cfg.include_system ? t("yes") : t("no"),
        min: cfg.min_size_mb, tbw: cfg.max_write_gb, extra: extraLine,
        space: spaceWarn ? "\n\n" + spaceWarn : "",
      });
    }
    if(cfg.method==='hybrid' && state.lastInitInfo?.admin===false)
    modalBody += lx("\n\nV2 bez správce obnoví pouze běžná data. Pro systémové soubory zruš spuštění a otevři aplikaci jako správce.","\n\nWithout administrator rights V2 refreshes regular data only. Cancel and run as administrator for system files.");
  if(cfg.method==='safe'){
    for(;;){
      let p;
      try{p=await window.pywebview.api.v4_preview(cfg)}
      catch(e){showToast(String(e),'err');return}
      if(!p?.ok){showToast(p?.error||t('toastStartErr'),'err');return}
      if(cfg.full4){
        if(!await review4(state.dryQueue,p,cfg,[spaceWarn,state.dryQueue.reloaded?lx('Fronta načtená z disku. Ověř výběr.','Reloaded queue. Verify selection.'):''].filter(Boolean).join('\n')+'\n'))return;
        Object.assign(cfg,{version4:p.version,token4:p.token,backup4:true});break;
      }
      if(p.tasks.length){
        const decision=await new Promise(resolve=>{
          const dlg=document.createElement('dialog');
          dlg.style.cssText='max-width:480px;background:#151e30;color:white;padding:22px;border-radius:12px';
          const msg=document.createElement('p');
          msg.textContent=lx('Možná údržba Windows nebo nelze zjistit stav. Doporučuji počkat. Jen data zahrnuje běžné soubory v Users mimo AppData bez pevných odkazů. ','Possible Windows maintenance or unknown status. Waiting is recommended. Data only includes regular single-link files under Users outside AppData. ')+p.tasks.join(', ');
          dlg.append(msg);
          for(const [id,title] of [['wait',lx('Odložit','Defer')],['retry',lx('Zkontrolovat znovu','Check again')],['data',lx('Jen data','Data only')]]){
            const b=document.createElement('button');b.textContent=title;b.className='btn';b.onclick=()=>{dlg.close(id);dlg.remove();resolve(id)};dlg.append(b)
          }
          dlg.oncancel=()=>{dlg.remove();resolve('wait')};
          document.body.append(dlg);dlg.showModal();
        });
        if(decision==='retry')continue;
        if(decision!=='data')return;
        cfg.data_only4=true;
      }
      cfg.version4=p.version;
      modalBody='V4 System Safe · Admin ✓ · '+lx('místní NTFS','local NTFS')+' ✓ · Disk '+p.disk+'\n'+p.guid+
        '\nSMART ✓ · '+p.temp+' °C / 70 °C · SHA-256 ✓ · '+lx('mapa clusterů a výluky','cluster map and exclusions')+' ✓'+
        '\n'+lx('Dokončený chráněný Scan','Completed protected Scan')+' · '+p.age+' h'+(p.retest?lx(' · přeměřit',' · retest'):'')+
        '\n'+lx('Vybráno','Selected')+' '+p.count+' · ≤ '+p.gib.toFixed(3)+' GiB / '+p.limit+' GiB'+(p.gib>p.limit?lx(' · nad limitem',' · over budget'):'')+
        (cfg.data_only4?'\n'+lx('Jen data v Users mimo AppData','Only data under Users outside AppData'):'')+'\n\n'+modalBody;
      break;
    }
  }
  if(cfg.use_dry_queue&&state.dryQueue?.game_root){
    const q=state.dryQueue;
    modalBody+='\n\n'+lx('Herní fronta','Game queue')+(q.game_archives?lx(' · jen archivy',' · archives only'):'')+'\n'+(q.game_roots||[q.game_root]).join('\n')
  }
  if(!cfg.full4){modalBody += await labEstimate(cfg);
    const ok = await openModal(modalTitle, modalBody, btnText, true);
    if (!ok) return;}
  }
  if(cfg.ez_defaults&&cfg.apply&&(!cfg.use_dry_queue||!wCanWrite()||cfg.queue_version!==wiz.version||state.uiMode!=='ez')){
    showToast(lx('Plán se změnil. Zopakuj Scan.','Plan changed. Repeat Scan.'),'err');return
  }
  const res = await window.pywebview.api.start_job(cfg);
  if (!res.ok) {
    showToast(res.error || t("toastStartErr"), "err");
    return;
  }
  state.running = true;
  wBegan(cfg);
  if (state.uiMode==='ez') rebuildConsole();
  state.paused = false;
  clearTimeout(state.saveCfgTimer);
  state.zoom = null;
  state.dragZoom = null;
  state.renderedPts = [];
  if ($("chartTip")) $("chartTip").style.display = "none";
  state.graphVer = -1;
  state.points = [];
  setControlsDisabled(true);
  $("progTrack").classList.toggle("indeterminate", !cfg.use_dry_queue);
  if (cfg.use_dry_queue) $("progBar").style.width = "0%";
  $("btnPause").textContent = t("btnPause");
  showToast(cfg.use_dry_queue ? t("toastStartedQueue") : (cfg.apply ? t("toastStartedApply") : t("toastStartedDry")), "ok");
}

async function togglePause() {
  const res = await window.pywebview.api.toggle_pause();
  if (res.ok) {
    state.paused = res.paused;
    $("btnPause").textContent = res.paused ? t("btnResume") : t("btnPause");
  }
}

async function stopJob() {
  await window.pywebview.api.stop_job();
  $("btnStop").disabled = true;
  $("btnPause").disabled = true;
}

async function runTrim() {
  if (state.running) return;
  const target = $("targetInput").value.trim();
  const res = await window.pywebview.api.run_trim(target);
  if (!res.ok) {
    showToast(res.error || t("toastTrimErr"), "err");
    return;
  }
  state.running = true;
  setControlsDisabled(true);
  $("btnPause").disabled = true;
  $("progTrack").classList.add("indeterminate");
  switchTab("console");
  showToast(t("toastTrimStarted", { d: res.drive }), "ok");
}

function switchTab(name) {
  hideDriveTip();
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === name));
  document.querySelectorAll(".tab-body").forEach(t => t.classList.toggle("active", t.id === "tab-" + name));
  if (name === "graph") {
    requestAnimationFrame(drawGraph);
  } else if (name === "heatmap") {
    loadHeatmapTab();
  } else if (name === "queue") {
    loadQueueTab();
  } else if (name === "history") {
    loadHistory();
  }
}

function setLogFilter(f) {
  state.logFilter = f;
  document.querySelectorAll(".filter-pills .pill").forEach(p => p.classList.toggle("active", p.dataset.filter === f));
  rebuildConsole();
}

function logMatchesFilter(lvl) {
  if (state.uiMode==="ez" || state.logFilter === "all") return true;
  if (state.logFilter === "ok") return lvl === "ok" || lvl === "move";
  if (state.logFilter === "warn") return lvl === "warn" || lvl === "cold";
  if (state.logFilter === "err") return lvl === "err";
  return true;
}

function appendLogs(entries) {
  if (!entries || !entries.length) return;
  const box = $("consoleBox");
  const frag = document.createDocumentFragment();
  for (const e of entries) {
    state.logs.push(e);
    if (logMatchesFilter(e.l)) {
      const safeLvl = ["header","ok","move","cold","jitter","warn","err","info"].includes(e.l) ? e.l : "info";
      const div = document.createElement("div");
      div.className = "log-line log-" + safeLvl;
      div.textContent = String(e.t ?? "").replace(/\n$/, "");
      frag.appendChild(div);
    }
  }
  if (state.logs.length > 5500) {
    state.logs.splice(0, state.logs.length - 4500);
    if ($("tab-console").classList.contains("active")) rebuildConsole();
    return;
  }
  box.appendChild(frag);
  while (box.childNodes.length > 5000) box.removeChild(box.firstChild);
  if ($("chkAutoScroll").checked) box.scrollTop = box.scrollHeight;
}

function rebuildConsole() {
  const box = $("consoleBox");
  box.innerHTML = "";
  const frag = document.createDocumentFragment();
  for (const e of state.logs) {
    if (logMatchesFilter(e.l)) {
      const safeLvl = ["header","ok","move","cold","jitter","warn","err","info"].includes(e.l) ? e.l : "info";
      const div = document.createElement("div");
      div.className = "log-line log-" + safeLvl;
      div.textContent = String(e.t ?? "").replace(/\n$/, "");
      frag.appendChild(div);
    }
  }
  box.appendChild(frag);
  if ($("chkAutoScroll").checked) box.scrollTop = box.scrollHeight;
}

function clearConsole() {
  state.logs = [];
  $("consoleBox").innerHTML = "";
}

async function copyConsole() {
  const txt = state.logs.map(e => e.t).join("");
  if (!txt.trim()) { showToast(t("toastCopyEmpty"), "ok"); return; }
  const ok = await copyTextSafe(txt);
  showToast(ok ? t("toastCopied") : t("toastCopyErr"), ok ? "ok" : "err");
}

function updateStatsUI(st) {
  if (!st) return;
  state.lastStats = st;
  if(state.uiMode==='ez')updateEzSummary();
  const gib = b => (b / (1024 ** 3)).toFixed(2) + " GiB";
  const loc = numLoc();
  $("kpiScanned").textContent = st.scanned_files.toLocaleString(loc);
  $("kpiScannedBytes").textContent = gib(st.scanned_bytes);
  $("kpiCold").textContent = st.cold_files.toLocaleString(loc);
  $("kpiColdBytes").textContent = gib(st.cold_bytes);
  $("kpiRefreshed").textContent = st.refreshed_files.toLocaleString(loc);
  $("kpiRefreshedSub").textContent = `${gib(st.refreshed_bytes)} · Move ${st.moved_files}`;
  $("kpiJitter").textContent = st.jitter_files.toLocaleString(loc);
  $("kpiJitterBytes").textContent = gib(st.jitter_bytes);
  const skipped = (st.immovable_skipped || 0) + (st.tbw_skipped || 0) + (st.tbw_oversized_skipped || 0) + (st.cloud_apply_skipped || 0) + (st.modified_skipped || 0) + (st.skipped_missing || 0) + (st.skipped_avg_only || 0);
  $("kpiSkipped").textContent = skipped.toLocaleString(loc);
  $("kpiSkippedSub").textContent = `TBW ${(st.tbw_skipped||0)+(st.tbw_oversized_skipped||0)} · Cloud ${st.cloud_skipped||0}`;
  $("kpiErrors").textContent = (st.errors || 0).toLocaleString(loc);
  const errCard = $("kpiErrCard");
  errCard.classList.toggle("err", (st.errors || 0) > 0);
  $("kpiErrSub").textContent = st.moved_unverified ? t("kpiErrNoSha", { n: st.moved_unverified }) : (st.recovered_replace_warnings ? `Rec: ${st.recovered_replace_warnings}` : ((st.errors || 0) > 0 ? t("kpiErrSeeLog") : "SHA ok"));
}

function updateGraphSummary(s) {
  const f = v => (v === null || v === undefined) ? "—" : Math.round(v);
  const afterTxt = (s.after_cnt || 0) > 0 ? `${f(s.mean_after)} MB/s (${s.after_cnt}×)` : "—";
  const ptsTxt = s.total_pts > s.in_graph ? t("ptsInGraph", { tot: s.total_pts, inG: s.in_graph }) : `${s.total_pts || 0}`;
  const line = t("graphSummaryFmt", {
    minA: (s.min_avg === null || s.min_avg === undefined) ? "—" : `${f(s.min_avg)} MB/s`,
    meanA: (s.mean_avg === null || s.mean_avg === undefined) ? "—" : `${f(s.mean_avg)} MB/s`,
    maxA: (s.max_avg === null || s.max_avg === undefined) ? "—" : `${f(s.max_avg)} MB/s`,
    minP5: (s.min_p5 === null || s.min_p5 === undefined) ? "—" : `${f(s.min_p5)} MB/s`,
    after: afterTxt,
    pts: ptsTxt,
  });
  $("graphSummary").textContent = line;
  return line;
}

function getFilteredPoints() {
  const onlyCold = $("gOnlyCold").checked;
  return state.points.filter(p => {
    const hasVal = p.avg !== null || p.p5 !== null || p.after_avg !== null;
    if (!hasVal) return false;
    if (onlyCold) return ["cold", "refreshed", "jitter", "error"].includes(p.status);
    return true;
  });
}

function chartPalette() {
  if (state.theme === "light") {
    return {
      bg: "#fafcff", plot: "#ffffff", grid: "#e3e9f2", axis: "#526074", text: "#141923",
      avg: "#0284c7", p5: "#d97706", p5Line: "rgba(217,119,6,0.55)",
      cold: "#ea580c", after: "#059669", err: "#dc2626", thresh: "#dc2626", p5Thresh: "#b45309",
      errOutline: "#141923", afterOutline: "#ecfdf5",
    };
  }
  return {
    bg: "#0e1420", plot: "#131b2b", grid: "#1f2a3e", axis: "#8fa1ba", text: "#e6ecf5",
    avg: "#38bdf8", p5: "#fbbf24", p5Line: "rgba(251,191,36,0.48)",
    cold: "#fb923c", after: "#34d399", err: "#ff453a", thresh: "#f87171", p5Thresh: "#d99b72",
    errOutline: "#ffffff", afterOutline: "#062016",
  };
}

function renderChartToContext(ctx, w, h, opts = { forExport: false }) {
  const pal = chartPalette();
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, w, h);

  const padL = opts.forExport ? 80 : 66;
  const padR = 24;
  const padT = opts.forExport ? 84 : 30;
  const padB = opts.forExport ? 50 : 42;
  const x0 = padL, y0 = padT, x1 = Math.max(x0 + 60, w - padR), y1 = Math.max(y0 + 60, h - padB);
  const pw = x1 - x0, ph = y1 - y0;

  ctx.fillStyle = pal.plot;
  ctx.fillRect(x0, y0, pw, ph);
  ctx.strokeStyle = pal.grid;
  ctx.lineWidth = 1;
  ctx.strokeRect(x0, y0, pw, ph);

  const pts = getFilteredPoints();
  if (!opts.forExport) {
    state.renderedPts = [];
    state.plotBox = { x0, y0, x1, y1 };
  }

  if (!pts.length) {
    ctx.fillStyle = pal.axis;
    ctx.font = '13px "Segoe UI", system-ui, sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(state.points.length ? t("chartFilterEmpty") : t("chartEmpty"), (x0 + x1) / 2, (y0 + y1) / 2);
    return;
  }

  const showAvg = $("gAvg").checked;
  const showP5 = $("gP5").checked;
  const showAfter = $("gAfter").checked;
  const showThresh = $("gThresh").checked;
  const useGib = document.querySelector('input[name="xAxis"]:checked')?.value === "gib";

  const ys = [];
  for (const p of pts) {
    if (showAvg && Number.isFinite(p.avg)) ys.push(p.avg);
    if (showP5 && Number.isFinite(p.p5)) ys.push(p.p5);
    if (showAfter && Number.isFinite(p.after_avg)) ys.push(p.after_avg);
  }
  if (state.compareData?.points) {
    for (const bp of state.compareData.points) {
      if (Number.isFinite(bp.avg)) ys.push(bp.avg);
    }
  }
  if (showThresh && Number.isFinite(state.threshold) && state.threshold > 0) ys.push(state.threshold * 1.15);
  const rawMaxY = ys.length ? Math.max(...ys) : 1000;
  const yStep = niceStep(rawMaxY * 1.08, 5);
  const yMax = Math.max(yStep, Math.ceil((rawMaxY * 1.06) / yStep) * yStep);

  let xMin = 0, xMax = 1;
  if (useGib) {
    const xs = pts.map(p => p.cum_gib || 0);
    xMin = Math.min(0, ...xs);
    xMax = Math.max(...xs);
  } else {
    xMin = pts.length > 1 ? 1 : 0;
    xMax = pts.length;
  }
  if (!opts.forExport && state.zoom && state.zoom.max > state.zoom.min) {
    xMin = state.zoom.min;
    xMax = state.zoom.max;
  }
  const xSpan = Math.max(xMax - xMin, 1e-6);
  const mapX = v => x0 + ((v - xMin) / xSpan) * pw;
  const mapY = v => y1 - (Math.max(0, Math.min(v, yMax)) / yMax) * ph;

  // Grid Y
  ctx.font = '11px "Cascadia Code", Consolas, monospace';
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  let yTicks = 0;
  for (let yv = 0; yv <= yMax + 1e-6 && yTicks++ < 60; yv += yStep) {
    const py = mapY(yv);
    ctx.strokeStyle = pal.grid;
    ctx.beginPath(); ctx.moveTo(x0, py); ctx.lineTo(x1, py); ctx.stroke();
    ctx.fillStyle = pal.axis;
    ctx.fillText(String(Math.round(yv)), x0 - 8, py);
  }
  ctx.fillStyle = pal.text;
  ctx.font = '600 11px "Segoe UI", system-ui, sans-serif';
  ctx.fillText("MB/s", x0 - 8, y0 - 11);

  // Grid X
  const xStep = niceStep(xSpan, 7);
  const xDec = xStep < 0.1 ? 2 : (xStep < 1 ? 1 : 0);
  let xv = Math.ceil(xMin / xStep) * xStep;
  if (xv > xMax) xv = xMin;
  ctx.font = '11px "Cascadia Code", Consolas, monospace';
  ctx.textAlign = "center";
  ctx.textBaseline = "top";
  let xTicks = 0;
  for (; xv <= xMax + 1e-9 && xTicks++ < 60; xv += xStep) {
    const px = mapX(xv);
    ctx.strokeStyle = pal.grid;
    ctx.beginPath(); ctx.moveTo(px, y0); ctx.lineTo(px, y1); ctx.stroke();
    ctx.fillStyle = pal.axis;
    ctx.fillText(xv.toFixed(xDec), px, y1 + 8);
  }
  ctx.fillStyle = pal.axis;
  ctx.font = '11.5px "Segoe UI", system-ui, sans-serif';
  ctx.fillText(useGib ? t("axisXGib") : t("axisXIdx"), (x0 + x1) / 2, y1 + 25);

  // Threshold lines
  if (showThresh && state.threshold > 0) {
    ctx.save();
    ctx.font = '600 11px "Segoe UI", system-ui, sans-serif';
    ctx.textAlign = "right";
    ctx.textBaseline = "bottom";
    if (state.threshold <= yMax) {
      const pyT = mapY(state.threshold);
      ctx.setLineDash([7, 5]);
      ctx.strokeStyle = pal.thresh;
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(x0, pyT); ctx.lineTo(x1, pyT); ctx.stroke();
      ctx.fillStyle = pal.thresh;
      ctx.fillText(t("threshAvgLbl", { v: Math.round(state.threshold) }), x1 - 6, pyT - 4);
    }
    const p5T = state.threshold * 0.6;
    if (!state.avgOnly && p5T <= yMax) {
      const pyP = mapY(p5T);
      ctx.setLineDash([3, 4]);
      ctx.strokeStyle = pal.p5Thresh;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(x0, pyP); ctx.lineTo(x1, pyP); ctx.stroke();
      ctx.fillStyle = pal.p5Thresh;
      ctx.fillText(t("threshP5Lbl", { v: Math.round(p5T) }), x1 - 6, pyP - 3);
    }
    ctx.restore();
  }

  // Curves
  ctx.save();
  ctx.beginPath(); ctx.rect(x0, y0, pw, ph); ctx.clip();
  const drawPts = pts;
  const idxMap = new Map();
  pts.forEach((p, i) => idxMap.set(p.id, i + 1));
  const dotR = drawPts.length <= 220 ? 3.2 : 2.1;

  if (showP5) {
    ctx.strokeStyle = pal.p5Line;
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    let started = false;
    for (const p of drawPts) {
      if (p.p5 === null || p.p5 === undefined) continue;
      const px = mapX(useGib ? p.cum_gib : idxMap.get(p.id));
      const py = mapY(p.p5);
      if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
    }
    if (started) ctx.stroke();
  }

  if (showAvg) {
    ctx.strokeStyle = pal.avg;
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    let started = false;
    for (const p of drawPts) {
      if (p.avg === null || p.avg === undefined) continue;
      const px = mapX(useGib ? p.cum_gib : idxMap.get(p.id));
      const py = mapY(p.avg);
      if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
    }
    if (started) ctx.stroke();
  }

  // Markers
  let hasErr = false;
  for (const p of drawPts) {
    const px = mapX(useGib ? p.cum_gib : idxMap.get(p.id));
    const st = p.status || "ok";
    if (st === "error") hasErr = true;
    const refVal = p.avg !== null && p.avg !== undefined ? p.avg : p.after_avg;
    const refPy = refVal !== null && refVal !== undefined ? mapY(refVal) : y1;
    if (!opts.forExport) state.renderedPts.push({ px, py: refPy, p });

    if (showP5 && p.p5 !== null && p.p5 !== undefined && (drawPts.length <= 450 || ["cold", "refreshed", "jitter", "error"].includes(st))) {
      ctx.fillStyle = pal.p5;
      ctx.beginPath(); ctx.arc(px, mapY(p.p5), dotR, 0, Math.PI * 2); ctx.fill();
    }
    if (showAvg && p.avg !== null && p.avg !== undefined && (["cold", "refreshed", "error"].includes(st) || drawPts.length <= 180)) {
      const pyA = mapY(p.avg);
      ctx.beginPath();
      if (st === "error") {
        ctx.arc(px, pyA, dotR + 1.4, 0, Math.PI * 2);
        ctx.fillStyle = pal.err;
        ctx.fill();
        ctx.lineWidth = 1.2;
        ctx.strokeStyle = pal.errOutline;
        ctx.stroke();
      } else {
        ctx.arc(px, pyA, dotR, 0, Math.PI * 2);
        ctx.fillStyle = ["cold", "refreshed"].includes(st) ? pal.cold : pal.avg;
        ctx.fill();
      }
    }
    if (showAfter && p.after_avg !== null && p.after_avg !== undefined) {
      const pyAfter = mapY(p.after_avg);
      const col = st === "error" ? pal.err : pal.after;
      if (p.avg !== null && p.avg !== undefined) {
        ctx.save();
        ctx.setLineDash([2, 2]);
        ctx.strokeStyle = col;
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(px, mapY(p.avg)); ctx.lineTo(px, pyAfter); ctx.stroke();
        ctx.restore();
      }
      ctx.beginPath();
      ctx.arc(px, pyAfter, dotR + 1.4, 0, Math.PI * 2);
      ctx.fillStyle = col;
      ctx.fill();
      ctx.lineWidth = 1.1;
      ctx.strokeStyle = st === "error" ? pal.errOutline : pal.afterOutline;
      ctx.stroke();
    }
  }

  // Baseline CSV comparison curve
  if (state.compareData && state.compareData.points && state.compareData.points.length) {
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = state.theme === "light" ? "#7c3aed" : "#a78bfa";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    let startedB = false;
    state.compareData.points.forEach((bp, i) => {
      const px = mapX(useGib ? bp.cum_gib : (i + 1));
      const py = mapY(bp.avg);
      if (!startedB) { ctx.moveTo(px, py); startedB = true; } else ctx.lineTo(px, py);
    });
    if (startedB) ctx.stroke();
    ctx.restore();
  }

  ctx.restore(); // end plot clip

  if (!opts.forExport && state.dragZoom) {
    const dx0 = Math.max(x0, Math.min(state.dragZoom.xStart, state.dragZoom.xCur));
    const dx1 = Math.min(x1, Math.max(state.dragZoom.xStart, state.dragZoom.xCur));
    ctx.save();
    ctx.fillStyle = "rgba(56,189,248,0.18)";
    ctx.strokeStyle = pal.avg;
    ctx.lineWidth = 1;
    ctx.fillRect(dx0, y0, dx1 - dx0, ph);
    ctx.strokeRect(dx0, y0, dx1 - dx0, ph);
    ctx.restore();
  }

  // Legend
  const legend = [
    [pal.avg, t("legAvg")],
    [pal.p5, t("legP5")],
    [pal.cold, t("legCold")],
    [pal.after, t("legAfter")],
  ];
  if (state.compareData && state.compareData.points?.length) {
    legend.push([state.theme === "light" ? "#7c3aed" : "#a78bfa", t("legBaseline")]);
  }
  if (hasErr) legend.push([pal.err, t("legErr")]);
  let lx = x0 + (opts.forExport ? 0 : 4);
  const ly = opts.forExport ? 62 : 14;
  ctx.font = '11.5px "Segoe UI", system-ui, sans-serif';
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  for (const [col, txt] of legend) {
    ctx.fillStyle = col;
    ctx.fillRect(lx, ly - 5, 11, 10);
    ctx.fillStyle = pal.text;
    ctx.fillText(txt, lx + 15, ly);
    lx += 15 + ctx.measureText(txt).width + 18;
  }

  if (opts.forExport) {
    ctx.fillStyle = pal.text;
    ctx.font = '700 16px "Segoe UI", system-ui, sans-serif';
    ctx.fillText(`SSD Gentle Refresh v${state.lastInitInfo?.version || "13.0.1 WebView"}  |  ${t("targetLbl", { p: shortenPath(state.targetLabel, 56) })}`, x0, 22);
    ctx.fillStyle = pal.avg;
    ctx.font = '12.5px "Cascadia Code", Consolas, monospace';
    ctx.fillText($("graphSummary").textContent, x0, 42);
  } else if (state.targetLabel) {
    ctx.fillStyle = pal.axis;
    ctx.font = '11px "Segoe UI", system-ui, sans-serif';
    ctx.textAlign = "right";
    ctx.fillText(t("targetLbl", { p: shortenPath(state.targetLabel, 44) }), x1, ly);
  }
}

function drawGraph() {
  const canvas = $("speedCanvas");
  const wrap = canvas.parentElement;
  if (!wrap) return;
  const rect = wrap.getBoundingClientRect();
  const w = Math.max(120, Math.floor(rect.width - 12));
  const h = Math.max(100, Math.floor(rect.height - 12));
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  renderChartToContext(ctx, w, h, { forExport: false });
}

function resetGraphZoom() {
  state.zoom = null;
  if ($("btnResetZoom")) $("btnResetZoom").style.display = "none";
  drawGraph();
}

function getPlotXBounds() {
  const pts = getFilteredPoints();
  const useGib = document.querySelector('input[name="xAxis"]:checked')?.value === "gib";
  if (state.zoom && state.zoom.max > state.zoom.min) return { xMin: state.zoom.min, xMax: state.zoom.max, useGib };
  if (useGib) {
    const xs = pts.map(p => p.cum_gib || 0);
    return { xMin: Math.min(0, ...xs), xMax: Math.max(1e-6, ...xs), useGib };
  }
  return { xMin: pts.length > 1 ? 1 : 0, xMax: Math.max(1, pts.length), useGib };
}

function renderCompareSummary() {
  const cs = $("compareSummary");
  const res = state.compareData;
  if (!cs || !res) return;
  if (res.matched > 0) {
    const sign = res.mean_delta_mb >= 0 ? "+" : "";
    cs.textContent = t("cmpMatchedFmt", {
      name: res.file_name, m: res.matched, ba: res.mean_base_avg, ca: res.mean_cur_avg,
      s: sign, dm: res.mean_delta_mb, dp: res.mean_delta_pct, imp: res.improved, reg: res.regressed,
    });
  } else {
    cs.textContent = t("cmpNoMatchFmt", { name: res.file_name, tot: res.total_base_rows });
  }
  cs.classList.add("visible");
}

async function loadCompareCsv() {
  const res = await window.pywebview.api.load_compare_csv("");
  if (!res || res.cancelled) return;
  if (!res.ok) { showToast(res.error || t("toastCsvLoadErr"), "err"); return; }
  state.compareData = res;
  $("btnClearCompare").style.display = "inline-flex";
  renderCompareSummary();
  drawGraph();
  showToast(t("toastCsvLoaded", { n: res.file_name }), "ok");
}

function clearCompareCsv() {
  state.compareData = null;
  $("btnClearCompare").style.display = "none";
  $("compareSummary").classList.remove("visible");
  drawGraph();
}

function setupHover() {
  const canvas = $("speedCanvas");
  const tip = $("chartTip");
  let downPos = null;

  function nearestPt(mx, my) {
    if (!state.renderedPts.length) return null;
    let best = state.renderedPts[0];
    let bestDx = Math.abs(best.px - mx), bestDy = Math.abs(best.py - my);
    for (let i = 1; i < state.renderedPts.length; i++) {
      const it = state.renderedPts[i];
      const dx = Math.abs(it.px - mx), dy = Math.abs(it.py - my);
      if (dx < bestDx || (dx === bestDx && dy < bestDy)) { best = it; bestDx = dx; bestDy = dy; }
    }
    return best;
  }

  canvas.addEventListener("mousedown", ev => {
    if (ev.button !== 0 || !state.renderedPts.length) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
    const b = state.plotBox;
    if (mx < b.x0 || mx > b.x1 || my < b.y0 || my > b.y1) return;
    downPos = { mx, my };
    state.dragZoom = { xStart: mx, xCur: mx };
  });

  window.addEventListener("mouseup", ev => {
    if (!downPos || !state.dragZoom) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
    const b = state.plotBox;
    const spanPx = Math.abs(mx - downPos.mx);
    const prevDown = downPos;
    downPos = null;
    state.dragZoom = null;

    if (spanPx > 14) {
      const { xMin, xMax } = getPlotXBounds();
      const pw = Math.max(1, b.x1 - b.x0);
      const px0 = Math.max(b.x0, Math.min(prevDown.mx, mx));
      const px1 = Math.min(b.x1, Math.max(prevDown.mx, mx));
      const nMin = xMin + ((px0 - b.x0) / pw) * (xMax - xMin);
      const nMax = xMin + ((px1 - b.x0) / pw) * (xMax - xMin);
      if (nMax > nMin) {
        state.zoom = { min: nMin, max: nMax };
        $("btnResetZoom").style.display = "inline-flex";
      }
      drawGraph();
    } else if (Math.abs(mx - prevDown.mx) <= 6 && Math.abs(my - prevDown.my) <= 6) {
      const hit = nearestPt(mx, my);
      if (hit && hit.p && hit.p.path && Math.hypot(hit.px - mx, hit.py - my) <= 32) {
        revealFile(hit.p.path);
      }
      drawGraph();
    } else {
      drawGraph();
    }
  });

  canvas.addEventListener("wheel", ev => {
    if (!state.renderedPts.length) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left;
    const b = state.plotBox;
    if (mx < b.x0 || mx > b.x1) return;
    ev.preventDefault();
    const { xMin, xMax } = getPlotXBounds();
    const span = xMax - xMin;
    if (span <= 1e-6) return;
    const frac = (mx - b.x0) / Math.max(1, b.x1 - b.x0);
    const pivot = xMin + frac * span;
    const factor = ev.deltaY < 0 ? 0.72 : 1.38;
    const fullPts = getFilteredPoints();
    const useGib = document.querySelector('input[name="xAxis"]:checked')?.value === "gib";
    const fMin = useGib ? Math.min(0, ...fullPts.map(p => p.cum_gib || 0)) : (fullPts.length > 1 ? 1 : 0);
    const fMax = useGib ? Math.max(1e-6, ...fullPts.map(p => p.cum_gib || 0)) : Math.max(1, fullPts.length);
    const newSpan = Math.min(fMax - fMin, Math.max((fMax - fMin) * 0.01, span * factor));
    let nMin = pivot - frac * newSpan;
    let nMax = nMin + newSpan;
    if (nMin < fMin) { nMin = fMin; nMax = fMin + newSpan; }
    if (nMax > fMax) { nMax = fMax; nMin = Math.max(fMin, fMax - newSpan); }
    if (newSpan >= (fMax - fMin) * 0.99) {
      resetGraphZoom();
    } else {
      state.zoom = { min: nMin, max: nMax };
      $("btnResetZoom").style.display = "inline-flex";
      drawGraph();
    }
  }, { passive: false });

  canvas.addEventListener("dblclick", resetGraphZoom);

  canvas.addEventListener("mousemove", ev => {
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left;
    const my = ev.clientY - rect.top;
    if (state.dragZoom) {
      state.dragZoom.xCur = mx;
      tip.style.display = "none";
      drawGraph();
      return;
    }
    if (!state.renderedPts.length) { tip.style.display = "none"; return; }
    const b = state.plotBox;
    if (mx < b.x0 || mx > b.x1 || my < b.y0 || my > b.y1) { tip.style.display = "none"; return; }

    const best = nearestPt(mx, my);
    if (!best) { tip.style.display = "none"; return; }
    const p = best.p;
    const stMap = {
      ok: t("tipOk"),
      cold: t("tipCold"),
      jitter: t("tipJitter"),
      refreshed: t("tipRefreshed", { e: p.engine || "" }),
      error: t("tipErr", { e: p.engine || "SHA-256" }),
    };
    const parts = [];
    if (p.avg !== null && p.avg !== undefined) parts.push(`Avg: ${Math.round(p.avg)} MB/s`);
    if (p.p5 !== null && p.p5 !== undefined) parts.push(`P5: ${Math.round(p.p5)} MB/s`);
    if (p.after_avg !== null && p.after_avg !== undefined) {
      let gain = "";
      if (p.avg && p.avg > 0) {
        const pct = ((p.after_avg - p.avg) / p.avg) * 100;
        gain = ` (${pct >= 0 ? "+" : ""}${Math.round(pct)} %)`;
      }
      parts.push(t("tipAfter", { v: Math.round(p.after_avg), g: gain }));
    }
    tip.innerHTML = `
      <div class="chart-tip-path">${escapeHtml(shortenPath(p.path, 62))}</div>
      <div>${(p.size_mib || 0).toFixed(1)} MiB · ${(p.cum_gib || 0).toFixed(2)} GiB · ${escapeHtml(stMap[p.status] || p.status)}</div>
      <div style="color:var(--accent);font-weight:600;">${escapeHtml(parts.join("  |  "))}</div>
      <div style="color:var(--text-dim);font-size:10px;margin-top:2px;">${escapeHtml(t("tipFooter"))}</div>
    `;
    tip.style.display = "block";
    const tw = tip.offsetWidth || 300, th = tip.offsetHeight || 70;
    const left = (mx + 18 + tw < rect.width) ? mx + 18 : Math.max(8, mx - tw - 12);
    const top = Math.max(8, Math.min(my - th / 2, rect.height - th - 8));
    tip.style.left = left + "px";
    tip.style.top = top + "px";
  });
  canvas.addEventListener("mouseleave", () => { tip.style.display = "none"; });
}

async function exportCsv() {
  const res = await window.pywebview.api.export_csv();
  if (res.ok) showToast(t("toastCsvSaved", { p: res.path }), "ok");
  else if (!res.cancelled) showToast(res.error || t("toastCsvErr"), "err");
}

async function exportPng() {
  if (!getFilteredPoints().length) { showToast(t("toastPngNoData"), "err"); return; }
  const off = document.createElement("canvas");
  off.width = 1600;
  off.height = 860;
  const ctx = off.getContext("2d");
  renderChartToContext(ctx, off.width, off.height, { forExport: true });
  const res = await window.pywebview.api.save_png_data(off.toDataURL("image/png"));
  if (res.ok) showToast(t("toastPngSaved", { p: res.path }), "ok");
  else if (!res.cancelled) showToast(res.error || t("toastPngErr"), "err");
}

async function loadHistory() {
  const res = await window.pywebview.api.get_history(400);
  if (!res.ok) { showToast(t("toastHistErr", { e: res.error }), "err"); return; }
  state.historyLoaded = true;
  state.historyRows = res.rows || [];
  state.historyTotal = res.total || 0;
  $("histCount").textContent = t("histCountFmt", { shown: state.historyRows.length, tot: state.historyTotal });
  renderHistory();
}

function renderHistory() {
  const q = $("histSearch").value.trim().toLowerCase();
  const tbody = $("histBody");
  const filtered = state.historyRows.filter(r => {
    if (!q) return true;
    return String(r.path || "").toLowerCase().includes(q) || String(r.status || "").toLowerCase().includes(q) || String(r.sha_status || "").toLowerCase().includes(q);
  });
  tbody.innerHTML = filtered.map(r => {
    const st = r.status || "";
    const cls = st === "refreshed" ? (r.warning ? "st-warn" : "st-ok") : (st === "sha_mismatch" ? "st-err" : "st-warn");
    const size = r.size ? (r.size / (1024 * 1024)).toFixed(1) + " MiB" : "—";
    const sp = (r.before_avg != null || r.after_avg != null)
      ? `${r.before_avg != null ? Math.round(r.before_avg) : "Full"} → ${r.after_avg != null ? Math.round(r.after_avg) : "—"} MB/s`
      : "—";
    const sha = r.sha_status || (r.sha256 ? "ok" : "—");
    return `
      <tr>
        <td class="mono" style="white-space:nowrap;">${escapeHtml(r.ts || "")}</td>
        <td><span class="st-pill ${cls}">${escapeHtml(st)}</span></td>
        <td class="mono">${escapeHtml(String(r.engine || "").replace(/^replace_v6$/i,"V1 Replace").replace(/^v6 Replace/i,"V1 Replace"))}</td>
        <td class="mono" style="white-space:nowrap;">${escapeHtml(size)}</td>
        <td class="mono" style="white-space:nowrap;">${escapeHtml(sp)}</td>
        <td class="mono">${escapeHtml(sha)}</td>
        <td class="mono" style="word-break:break-all;">${escapeHtml(r.path || "")}</td>
      </tr>`;
  }).join("");
}

async function confirmDeleteHistory() {
  if (state.running) return;
  const ok = await openModal(t("delHistTitle"), t("delHistBody"), t("delHistBtn"), true);
  if (!ok) return;
  const res = await window.pywebview.api.delete_history();
  if (res.ok) { showToast(res.message, "ok"); loadHistory(); }
  else showToast(res.error || t("toastHistDelErr"), "err");
}

function setupHints() {
  const hintBox = $("hintBox");
  document.querySelectorAll("[data-hint]").forEach(el => {
    el.addEventListener("mouseenter", () => {
      const txt = el.getAttribute("data-hint");
      if (txt) hintBox.textContent = txt;
    });
    el.addEventListener("mouseleave", () => { hintBox.textContent = t("defaultHint"); });
  });
}

async function pollLoop() {
  if (!state.ready) return;
  try {
    const data = await window.pywebview.api.poll_state(state.graphVer);
    if(!data?.point_question&&state.pendingPoint113&&state.modalResolve===state.pendingPoint113){
      closeModal(false);state.pendingPoint113=null
    }
    if(data?.point_question&&state.pointAsked!==data.point_question){
      state.pointAsked=data.point_question;
      openModal(lx('Bod obnovení nebyl ověřen','Restore point unverified'),
        lx('Windows nepotvrdily nový bod. Ověř ochranu systému a limit jednoho bodu za 24 hodin. Pokračovat bez ověřeného bodu? Po 5 minutách se operace zruší.','Windows did not confirm a new point. Check System Protection and the 24-hour limit. Continue without a verified point? This operation cancels after 5 minutes.'),
        lx('Pokračovat bez bodu','Continue without a point'),true).then(ok=>window.pywebview.api.point_decision(data.point_question,ok===true));state.pendingPoint113=state.modalResolve
    }
    if (data) {
      $("statusMsg").textContent = data.status || "";
      $("statusFile").textContent = data.current_file || "";
      updateStatsUI(data.stats);
      if (data.logs && data.logs.length) appendLogs(data.logs);
      if (data.summary) { state.summary = data.summary; updateGraphSummary(data.summary); }
      if (!queueWrites && data.dry_queue !== undefined) syncDryQueue(data.dry_queue, data.dry_queue_ver);
      if (data.avg_only !== undefined) state.avgOnly = !!data.avg_only;
      updateProgressUI(data.progress, data.running, data.paused);
      state.lastCsvRows = data.csv_rows || 0;
      $("tabRightInfo").textContent = state.lastCsvRows ? t("csvRowsFmt", { n: state.lastCsvRows.toLocaleString(numLoc()) }) : "";

      if (data.graph_ver !== state.graphVer && data.points) {
        state.graphVer = data.graph_ver;
        state.points = data.points;
        state.threshold = data.threshold || state.threshold;
        state.targetLabel = data.target_label || state.targetLabel;
        if ($("tab-graph").classList.contains("active")) drawGraph();
      }

      if(state.running && !data.running)showReview();
      if (state.running !== data.running) {
        state.running = data.running;
        state.paused = data.paused;
        setControlsDisabled(state.running);
        if (state.running && (!data.progress || ['indeterminate','inventory','file_scan','all_files'].includes(data.progress.mode))) {
          $("progTrack").classList.add("indeterminate");
        } else if (!state.running) {
          $("progTrack").classList.remove("indeterminate");
        }
        if (!state.running) {
          $("btnPause").textContent = t("btnPause");
          drawGraph();
          refreshDrives();
          if ($("tab-heatmap")?.classList.contains("active")) loadHeatmapTab();
        }
      } else if (state.running) {
        state.paused = !!data.paused;
        $("btnPause").disabled = data.job_kind === "trim";
        $("btnPause").textContent = state.paused ? t("btnResume") : t("btnPause");
        if (data.job_kind === "trim" && state.prevJobKind !== "trim") {
          switchTab("console");
        }
      }
      state.prevJobKind = data.job_kind || "";
    }
    wPaint();
    state.pollErrCount = 0;
  } catch (_) {
    state.pollErrCount = (state.pollErrCount || 0) + 1;
  }
  const errBackoff = state.pollErrCount ? Math.min(3000, 450 * Math.pow(1.5, Math.min(state.pollErrCount, 5))) : 0;
  state.pollTimer = setTimeout(pollLoop, errBackoff || (state.running ? 160 : 450));
}

async function initApp() {
  if (state.ready) return;
  state.ready = true;holiday13Init();wPaint();
  try {
    const savedTheme = localStorage.getItem("ssd_gr_theme");
    applyTheme(savedTheme === "light" ? "light" : "dark", false);
  } catch (_) {
    applyTheme("dark", false);
  }
  try {
    const savedLang = localStorage.getItem("ssd_gr_lang");
    if (savedLang === "en" || savedLang === "cs") state.lang = savedLang;
  } catch (_) {}

  let info = null;
  try {
    info = await window.pywebview.api.get_init_info();
  } catch (e) {
    showToast((state.lang === "en" ? "Init error: " : "Chyba startu: ") + e, "err");
    info = { version: "13.0.1 WebView", drives: [], dry_queue: {}, dry_queue_ver: 0, last_config: {}, custom_profiles: {} };
  }
  state.lastInitInfo = info;
  restore11(info.layout11);
  if (info.lang === "en" || info.lang === "cs") state.lang = info.lang;
  if (info.theme === "light" || info.theme === "dark") applyTheme(info.theme, false);
  applyUiMode(info.ui_mode === "ez" ? "ez" : "advanced", false);
  $("verLabel").textContent = "v" + info.version;
  window.pywebview.api.set_theme(state.theme);
  state.lastDrives = info.drives || [];
  applySavedConfig(info.last_config);
  state.customProfiles = info.custom_profiles || {};
  applyStaticI18n();
  syncDryQueue(info.dry_queue, info.dry_queue_ver);
  if (info.drives && info.drives.length && !$("targetInput").value.trim()) {
    $("targetInput").value = info.drives[0].drive;
  }
  highlightActiveDrive();
  setupHints();
  setupHover();
  window.addEventListener("resize", () => { hideDriveTip(); if ($("tab-graph").classList.contains("active")) drawGraph(); });
  window.addEventListener("blur", hideDriveTip);
  $("drivesStrip").addEventListener("scroll", hideDriveTip, { passive: true });
  $("targetInput").addEventListener("input", () => { highlightActiveDrive(); scheduleSaveConfig(); });
  ["minSizeInput", "maxWriteInput", "blockMbInput", "methodSelect", "chkSystem", "chkFull", "chkVerifySha", "chkOneDrive", "chkIgnoreLog"].forEach(id => {
    const el = $(id);
    if (el) el.addEventListener("change", scheduleSaveConfig);
  });
  $("methodSelect").addEventListener("change", () => chooseMethod($("methodSelect").value));
  document.querySelectorAll('input[name="xAxis"]').forEach(r => r.addEventListener("change", resetGraphZoom));
  updateP5();
  drawGraph();
  if(info.update_check){
    await window.pywebview.api.update_ready();
  }
  await labInit();
  if(info.offer_setup&&!document.querySelector('dialog[open]'))firstSetup111();
  highlightActiveDrive();autoProfile(true);
  for(const id of ['thresholdInput','minSizeInput'])$(id).addEventListener('input',()=>{manualProfile=true;showProfile()});
  $('targetInput').addEventListener('change',()=>{manualProfile=false;autoProfile(true)});
  $('blockMbInput').addEventListener('change',calibratedHint12);
  pollLoop();
  state.telemetryTimer = setInterval(refreshDrives, 6000);
}

let xo={},xr='',xc=-1,xq='',xt=0,xgen=0,hmGen=0;
const methodSwitches = {
  chkSystem: 'include_system', chkFull: 'full_refresh', chkVerifySha: 'verify_move_sha',
  chkAvgOnly: 'avg_only', chkAutoTrim: 'auto_trim', chkJitter: 'anti_jitter',
  chkThermal: 'thermal_guard', chkOneDrive: 'skip_onedrive', chkIgnoreLog: 'ignore_log',
  chkSmart: 'smart_guard', chkExclude: 'system_exclusions', chkFallback: 'hybrid_fallback', chkRetryLocked: 'retry_locked', chkContiguous:'prefer_contiguous', chkMapping:'verify_clusters'
};
const methodDefaults = {
  "replace": {
    "include_system": false,
    "full_refresh": false,
    "verify_move_sha": false,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": false,
    "retry_locked": false,
    "prefer_contiguous": false,
    "verify_clusters": false
  },
  "hybrid": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": true,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  },
  "move": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": false,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  },
  "safe": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": true,
    "system_exclusions": true,
    "hybrid_fallback": false,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  }
};

function exclusionInputs() {
  return [...document.querySelectorAll('[data-exclusion]')];
}
function syncGroupCount() {
  const inputs = exclusionInputs();
  const count = inputs.filter(input=>input.checked).length;
  $('chkExclude').checked = count === inputs.length;
  $('chkExclude').indeterminate = count > 0 && count < inputs.length;
  $('groupCount').textContent = count + ' / ' + inputs.length;
}
function selectAllGroups(all, selected=[]) {
  for (const input of exclusionInputs()) {
    input.checked = all || (Array.isArray(selected) && selected.includes(input.dataset.exclusion));
  }
  syncGroupCount();
}
function syncMethodLocks() {
  const method = effective11();
  const safe = method === 'safe';
  const selective = !!xo.selective;
  const forced = safe ? methodDefaults.safe : selective ?
    {verify_move_sha:true,anti_jitter:true,thermal_guard:true,smart_guard:true,
     skip_onedrive:true,full_refresh:false,auto_trim:!!xo.auto,hybrid_fallback:false,retry_locked:false,verify_clusters:true,prefer_contiguous:true} : {};
  for (const [id,key] of Object.entries(methodSwitches)) {
    const input = $(id);
    const fixed = Object.hasOwn(forced,key);
    if (fixed) input.checked = forced[key];
    input.disabled = state.running || fixed || (id==='chkAutoTrim' && xo.diagnostic)
      || ((id==='chkFallback' && method!=='hybrid') || (['chkRetryLocked','chkContiguous','chkMapping'].includes(id) && method==='replace'));
    if ((id==='chkFallback' && method!=='hybrid') || (['chkRetryLocked','chkContiguous','chkMapping'].includes(id) && method==='replace')) input.checked=false;
  }
  for (const input of exclusionInputs()) {
    input.disabled = safe || state.running;
    if (safe) input.checked=true;
  }
  syncGroupCount();
  if (safe) $('thermalMaxInput').value = '70';
  $('thermalMaxInput').disabled = state.running || safe;
  $('chkUseDryQueue').disabled = state.running || safe || selective;
  if ((safe || selective) && state.dryQueue?.count) {
    state.useDryQueue = true;
    renderDryQueue(state.dryQueue);
  }
  for(const button of document.querySelectorAll('[data-method-choice]')) {
    button.setAttribute('aria-pressed',String(button.dataset.methodChoice===effective11()));
    button.disabled=state.running;
  }
  $('methodNotice').textContent = safe
    ? lx('v4 · Pevné ochrany, 70 °C. Refresh vyžaduje dokončený Scan v4.','v4 · Fixed safeguards, 70 °C. Refresh requires a completed v4 Scan.')
    : selective ? lx('SSD Lab · Výběr bloků vynucuje Move a ochrany.','SSD Lab · Selective forces Move and safeguards.')
    : lx('Vlastní volby platí do další volby metody.','Custom settings apply until you select a method again.');
  syncThermalRowState();
  options11();
  updateP5();
}
function chooseMethod(method) {
  if (state.running) return;
  $('methodSelect').value = method;
  for (const [id,key] of Object.entries(methodSwitches)) $(id).checked = methodDefaults[method][key];
  selectAllGroups(methodDefaults[method].system_exclusions);
  $('customProfSelect').value='';
  labLabel();
  scheduleSaveConfig();
}
async function resetDefaults() {
  if (state.running) return;
  const title=lx('Výchozí nastavení','Reset defaults');
  const message=lx('Vrátit nastavení obnovy a SSD Lab na výchozí hodnoty? Aktivní plán se vypne. Profily, historie, fronta a režim Jen diagnostika zůstanou zachovány.',
    'Reset refresh and SSD Lab settings and disable the active schedule? Profiles, history, queue and diagnostics mode are retained.');
  if (!await openModal(title,message,lx('Obnovit','Reset'),false) || state.running) return;
  state.wp113=null;$('slow4').checked=true;
  clearTimeout(state.saveCfgTimer);
  try {
    const result=await window.pywebview.api.reset_defaults();
    if (!result.ok) throw Error(result.error);
    xo=result.options;
    restoreGames();applyUiMode("advanced");
    setMode(false);
    $('customProfSelect').value='';
    applySavedConfig(result.config);
    showToast(title,'ok');
  } catch(error) { showToast(String(error),'err'); }
}


function lx(c,e){return state.lang==='en'?e:c}
function xe(v){return escapeHtml(String(v??'—'))}
function xd(t){return t?new Date(t*1000).toLocaleString():'—'}
function xn(v){return typeof v==='number'?+v.toFixed(2):'—'}
function xbtn(label,action,cl='btn btn-sm',disabled=false,title=''){return '<button type="button" class="'+cl+'" onclick="'+action+'"'+(disabled?' disabled':'')+(title?' title="'+xe(title)+'"':'')+'>'+xe(label)+'</button>'}
function xnote(s){const el=$('xnote');if(el)el.textContent=String(s||'')}
function hmNote(s){const el=$('hmNote');if(el)el.textContent=String(s||'')}
function applyDiagnosticLock(){
 const diag=!!xo.diagnostic;
 const running=!!state.running;
 const lockMsg=lx('Blokováno režimem Jen diagnostika (SSD Lab → Nastavení).','Blocked by Diagnostics-only mode (SSD Lab → Settings).');
 if(diag&&state.applyMode&&!running){
  state.applyMode=false;
  $('segDry')?.classList.add('active');
  $('segApply')?.classList.remove('active');
  renderDryQueue(state.dryQueue);
 }
 const segApply=$('segApply');
 if(segApply){
  segApply.disabled=running||diag;
  segApply.setAttribute('data-hint',diag?lockMsg:t('hintSegApply'));
  segApply.title=diag?lockMsg:'';
 }
 const btnTrim=$('btnTrim');
 if(btnTrim){
  btnTrim.disabled=running||diag;
  btnTrim.title=diag?lockMsg:'';
 }
 const chkAuto=$('chkAutoTrim');
 if(chkAuto){
  chkAuto.disabled=running||diag;
  if(diag)chkAuto.checked=false;
 }
 const btnStart=$('btnStart');
 if(btnStart&&!running){
  btnStart.disabled=!!(diag&&state.applyMode);
  btnStart.title=(diag&&state.applyMode)?lockMsg:'';
 }
 updateStartButton();
}
function isSafeMethod(){return $('methodSelect')?.value==='safe';}
function labLabel(){
 const btn=$('labBtn');
 if(btn){
  btn.textContent='SSD Lab'+(xo.diagnostic?' · '+lx('Jen čtení','Read only'):'')+(isSafeMethod()?' · v4 Safe':'')+(xo.selective?' · Select':'')+(xo.adaptive?' · Auto':'');
  btn.style.color=xo.diagnostic?'var(--amber)':'var(--accent)';
  btn.style.borderColor=xo.diagnostic?'rgba(251,191,36,0.5)':'';
 }
 applyDiagnosticLock();
 syncMethodLocks();
}
async function labInit(){
 try{xo=await window.pywebview.api.lab_options();labLabel();
 if(state.lastInitInfo?.update_check&&state.lastInitInfo?.probe_only)return;
 if(xo.check_updates===true)setTimeout(startupUpdate,1500);
 const tick=async()=>{try{const r=await window.pywebview.api.lab_tick(false);if(r.error)showToast(r.error,'err')}catch(e){showToast(String(e),'err')}};
 setInterval(tick,60000);
 const pending=await window.pywebview.api.lab_pending();
 if(pending)showToast(lx('SSD Lab → Obnova · neuzavřené operace ','SSD Lab → Recovery · pending operations ')+pending,'warn');
 tick()
 }catch(e){showToast(String(e),'err')}
}
function labPolicy(c){
 if(c.method==='safe'||xo.selective){
  const nextMethod=(c.method==='safe')?'safe':'move';
  Object.assign(c,{method:nextMethod,anti_jitter:true,verify_move_sha:true,thermal_guard:true,skip_onedrive:true,full_refresh:false,auto_trim:nextMethod!=='safe' && !!xo.auto});
 }
}
async function labEstimate(c){
 let s='\n\nSSD Lab · '+[(c.method==='safe')&&'v4 System Safe',xo.selective&&'Selective',xo.adaptive&&lx('adaptivní','adaptive'),c.method,c.auto_trim?'TRIM':''].filter(Boolean).join(' · ');
 if(!c.use_dry_queue)return s+'\n'+lx('Pro odhad zápisu a času použij frontu Scanu.','Use a Scan queue for write and time estimates.');
 const r=await window.pywebview.api.lab_estimate();
 return s+'\n'+lx('Odhad zápisu','Estimated writes')+' ≈ '+(r.bytes/1073741824).toFixed(3)+' GiB · '+lx('čas','time')+' ≈ '+(r.seconds?Math.ceil(r.seconds/60)+' min':'—')
}
let mapKind='share12',mapSize=512,mapZoom=1;
let calSeq12=0, verifiedRun12='';
function openMaps12(id,checked){
 xr=id; mapKind='share12';xc=-1;xq='';verifiedRun12=checked?id:'';
 if(state.uiMode==='ez')setUiMode('advanced');
 switchTab('heatmap');
}
$('blockMbInput').addEventListener('change',calibratedHint12);
function shareColor12(v){
 return ['#36c995','#81c868','#e2c34b','#ed8e44','#e45058','#a672e2'][[1,5,15,40,75].filter(x=>v>=x).length]
}
function diffColor12(v){return v>0?'#35bf97':v<0?'#f06770':'#8c99aa'}
function calibratedHint12(){
 const box=$('cal12'),api=window.pywebview?.api,seq=++calSeq12;
 if(!box)return;
 box.replaceChildren();
 if(!xo.calibrate12||!api?.calibration||state.running||full4Active())return;
 const target=$('targetInput').value.trim(),block=+$('blockMbInput').value;
 api.calibration(target,block).then(p=>{
   if(seq!==calSeq12||target!==$('targetInput').value.trim()||block!==+$('blockMbInput').value)return;
   if(!p?.avg){
     box.textContent=lx('Kalibrace · čeká na stabilní Scan','Calibration · awaiting stable Scan');
     return
   }
   const btn=document.createElement('button');btn.className='btn btn-sm';
   btn.textContent=lx('Použít','Apply')+' '+p.avg+' MB/s';
   btn.title='P90 '+p.reference+' · '+lx('Medián','Median')+' '+p.median+' MB/s · n='+p.count;
   btn.onclick=()=>{
     if(state.running||target!==$('targetInput').value.trim()||block!==+$('blockMbInput').value||full4Active())return;
     manualProfile=true;$('thresholdInput').value=String(p.avg);updateP5();scheduleSaveConfig();showProfile()
   };
   box.append(btn,document.createTextNode('  P5 '+p.p5+' · '+p.count+' '+lx('vzorků','samples')))
 }).catch(()=>{})
}
function panel12(e){
 if(!e)return '';
 const counts=[['recovered','Splněno','Recovered','#36c995'],['improved','Zrychleno','Improved','#dfbc4c'],
 ['slow','Stále pomalé','Still slow','#f06770'],['regressed','Zhoršení','Regressed','#b698e7'],['unknown','Neověřeno','Unknown','#8998ac']];
 const rows=e.details||[];
 const yes=e.verified>0;
 return '<section class="effect12"><div class="xline"><strong>'+lx('Účinnost obnovy','Refresh effectiveness')+'</strong> '+
 (e.eligible?xbtn(lx('Přeměřit obnovené','Verify refreshed files')+' · '+gib12(e.bytes)+' GiB','startVerification12(this.dataset.run)','btn btn-primary btn-sm',state.running).replace('<button ','<button data-run="'+xe(e.id)+'" '):'')+'</div>'+
 '<div class="score12">'+[[lx('Obnoveno','Refreshed'),e.total],['SHA-256',e.sha+' / '+e.total],[lx('Alokace','Allocation'),e.mapped?e.allocation+' / '+e.mapped:'—'],
 [lx('Ihned po','Immediate'),e.gain==null?'—':(e.gain>0?'+':'')+e.gain+' %'],[lx('Přeměřeno','Rechecked'),e.verified+' / '+e.total],
 [lx('Kontroly ≥30 dní','Checks ≥30 days'),e.longterm||'—']].map(([name,value])=>'<div>'+name+'<b>'+value+'</b></div>').join('')+'</div>'+
 (yes?'<div class="strip12">'+counts.map(([k,a,b,col])=>'<i style="background:'+col+';flex:'+e[k]+'"></i>').join('')+'</div>':'<p>'+lx('Trvalé zrychlení zatím nebylo potvrzeno.','Lasting improvement has not yet been confirmed.')+'</p>')+
 '<div class="xline">'+counts.map(([k,a,b,c])=>'<span><i style="color:'+c+'">●</i> '+lx(a,b)+' '+e[k]+'</span>').join(' · ')+'</div>'+
 (e.failed?'<p style="color:#ed955d">'+lx('Neúspěšné kontroly, zkontroluj log','Failed checks, inspect log')+' · '+e.failed+'</p>':'')+
 (e.changed_id?'<p>'+lx('Nové ID po výměně','New ID after replacement')+' · '+e.changed_id+'</p>':'')+
 (rows.length?'<details><summary>'+lx('Výsledky souborů · prvních 200','File results · first 200')+'</summary>'+xtable([lx('Soubor','File'),lx('Před','Before'),lx('Po','After'),lx('Kontrola','Recheck'),lx('Stav','Status')],rows.map(r=>[xe(r[0]),...r.slice(1,4).map(n=>n==null?'—':xn(n)),lx(...counts.find(x=>x[0]===r[4]).slice(1,3))]))+'</details>':'')+'</section>'
}
async function startVerification12(id){
 if(state.running||!id)return;
 if(!confirm(lx('Přečíst a znovu ověřit SHA-256 obnovených souborů? Tato kontrola nezapisuje do hry.','Read refreshed files and verify SHA-256 again? This check will not write to the game.')))return;
 try{
  const r=await api12().verify_refresh(id);
  if(!r.ok)return showToast(r.error||'Busy','err');
  if($('review6').open)$('review6').close();
  showToast(lx('Kontrolní čtení spuštěno','Verification started'),'ok')
 }catch(e){showToast(String(e),'err')}
}
function mapCanvas12(canvas,cells,delta,selected){
 const cols=Math.sqrt(cells.length*2), rows=cols/2, step=Math.max(6,Math.floor(896/cols));
 canvas.width=cols*step;canvas.height=rows*step;
 const g=canvas.getContext('2d');
 cells.forEach((v,i)=>{
   const x=i%cols*step,y=Math.floor(i/cols)*step;
   g.fillStyle=v?(delta?diffColor12(v[0]):shareColor12(v[0])):'#52617645';g.fillRect(x,y,step-1,step-1);
   if(i===selected){g.strokeStyle='white';g.strokeRect(x,y,step-1,step-1)}
 })
}
function drawPanels12(v){
 const canvases=document.querySelectorAll('#paired12 canvas');
 canvases.forEach((c,j)=>{
   const a=v.panels[j],cols=Math.sqrt(a.length*2);
   mapCanvas12(c,a,j===2,xc);
   const pick=e=>Math.floor(e.offsetY/c.clientHeight*cols/2)*cols+Math.floor(e.offsetX/c.clientWidth*cols);
   c.onmousemove=e=>{
     const i=pick(e);
     c.title='#'+i+' · '+v.panels.map((p,k)=>p[i]?p[i][0]+(k===2?' pp':' %'):'—').join(' / ')
   };
   c.onclick=e=>{const i=pick(e);if(a[i]){mapKind=['share12','after12','delta12'][j];xfilter(i)}}
 })
}
function exportPanels12(){
 const list=[...document.querySelectorAll('#paired12 canvas')];
 if(!list.length)return;
 const out=document.createElement('canvas'),g=out.getContext('2d');
 out.width=1980;out.height=460;g.fillStyle='#101926';g.fillRect(0,0,out.width,out.height);
 g.fillStyle='#ecf4ff';g.font='bold 22px Segoe UI';g.fillText('SSD Gentle Refresh 13.0.1   /   '+lx('Pomalá data podle původního umístění','Slow data by original position'),24,34);
 list.forEach((c,i)=>{g.fillText(c.previousElementSibling.textContent,24+655*i,76);g.drawImage(c,24+655*i,90,630,315)});
 g.font='18px Segoe UI';g.fillText(lx('Změna v procentních bodech · zelená zlepšení · červená zhoršení · tmavá bez měření','Percentage points · green improved · red regressed · dark unmeasured'),24,440);
 api12().save_png_data(out.toDataURL('image/png')).then(r=>hmNote(r.error||r.path||'PNG'))
}
async function historical12(other){
 const rid=xr;
 if(!other){$('history12').replaceChildren();return}
 const v=await api12().comparison12(rid,other,mapSize);
 if(xr!==rid||!$('history12')||$('other12').value!==other)return;
 $('history12').innerHTML=v.error?xe(v.error):'<p>'+lx('Shodné soubory','Comparable files')+' · '+v.matched+'</p>'+xtable([lx('Soubor','File'),lx('Dříve','Earlier'),lx('Vybráno','Selected'),'Δ %'],v.changes.map(r=>r.map(xe)))
}
function comparisonHtml12(v,d){
 const e=d?.effect;
 const history=v.runs.filter(r=>r.id!==xr&&r.disk===v.run.disk&&r.mode==='DRY-RUN'&&r.ts<v.run.ts);
 let html=e?panel12({...e,id:xr}):'';
 if(e?.verified)html+='<p>'+xbtn(lx('Ihned po obnově','Immediately after'),"openMaps12(xr,false)",'btn btn-sm',verifiedRun12!==xr)+' '+xbtn(lx('Po kontrolním čtení','After recheck'),"openMaps12(xr,true)",'btn btn-sm',verifiedRun12===xr)+'</p>';
 if(d?.panels?.[2].some(Boolean)){
   html+='<div class="xline"><b>'+lx('Pomalá data · původní poloha souborů','Slow data · original file positions')+'</b>'+xbtn('PNG','exportPanels12()')+'</div><div id="paired12">'+[lx('Před','Before')+' %',(verifiedRun12===xr?lx('Kontrola','Recheck'):lx('Po','After'))+' %',lx('Změna','Change')+' · pp'].map(label=>'<div><b>'+label+'</b><canvas></canvas></div>').join('')+'</div><p>'+lx('Pouze spárovaná data. Zelená značí pokles podílu pomalých dat, červená nárůst.','Matched data only. Green means a lower share of slow bytes, red means a higher share.')+'</p>'
 }
 if(!e&&v.run.mode==='DRY-RUN'&&history.length)html+='<select class="input" id="other12" onchange="historical12(this.value)"><option value="">'+lx('Porovnat s dřívějším Scanem…','Compare with an earlier Scan…')+'</option>'+history.map(r=>'<option value="'+xe(r.id)+'">'+xd(r.ts)+' · '+xe(r.target)+'</option>').join('')+'</select><div id="history12"></div>';
 return html
}


function mapHtml(cells) {
 const modes={share12:['Pomalá data','Slow bytes','%'],after12:['Po obnově','After refresh','%'],delta12:['Změna','Change','pp'],avg12:['Průměr','Average','MB/s'],p512:['P5 souborů','File P5','MB/s'],speed:['Minimum','Minimum','MB/s'],latency:['Latence','Latency','ms'],
 age:['Stáří souboru','File age',lx('dní','days')],slow:['Pomalé bloky','Slow blocks','%'],
 refresh:['Obnovené','Refreshed',''],errors:['Chyby čtení','Read errors',''],gain:['Změna AVG','AVG change','%']};
 const menu=Object.entries(modes).map(([k,v])=>'<option value="'+k+'" '+(mapKind===k?'selected':'')+'>'+lx(v[0],v[1])+'</option>').join('');
 const sizes=[512,2048,8192].map(n=>'<option '+(mapSize===n?'selected':'')+'>'+n+'</option>').join('');
 const band=[0,1,5,15,40,75].map(k=>'<span style="color:'+shareColor12(k)+'">■ '+k+'%</span>').join(' ');
 const legend={share12:band,after12:band,delta12:lx('zelená zlepšení · červená zhoršení','green improved · red regressed'),avg12:'MB/s',p512:lx('Nejnižší P5 souboru','Lowest file P5'),speed:'<60% · <100% · ≥100%',latency:'≥20 · ≥5 · <5 ms',age:'≥365 · ≥90 · <90 d',slow:'≥50 · ≥10 · <10 %',gain:'<−5 · ±5 · >5 %',errors:lx('Chyba','Error'),refresh:lx('Obnoveno','Refreshed')};
 const cols=Math.sqrt(mapSize*2);
 const buttons=cells.map((c,i)=>{
   let color='#8193a338';
   if(c){
     const [value,limit]=c;
     const rating={speed:value<limit*.6?0:value<limit?1:2,latency:value>=20?0:value>=5?1:2,
       age:value>=365?0:value>=90?1:2,slow:value>=50?0:value>=10?1:2,
       gain:value< -5?0:value<=5?1:2,errors:0,refresh:2};
     color=mapKind==='delta12'?diffColor12(value):['share12','after12'].includes(mapKind)?shareColor12(value):
       mapKind==='avg12'?'hsl(199 72% '+(24+Math.min(49,Math.log2(1+value)*3.3))+'%)':
       mapKind==='p512'?(value<limit*.6?'#ed775c':'#20b99a'):['#ef675c','#e6ac46','#22ae93'][rating[mapKind]];
   }
   return '<button title="#'+i+' · '+(c?c[0]+' '+modes[mapKind][2]+(c[2]?' · '+(c[2]/1048576).toFixed(2)+' MiB':''):'—')+'" style="background:'+color+';height:'+Math.max(6,Math.round(430/cols*mapZoom))+'px;'+(i===xc?'outline:2px solid currentColor':'')+'" '+(c?'onclick="xfilter('+i+')"':'disabled')+'></button>';
 }).join('');
 return '<div class="xline"><select class="input" style="width:auto" onchange="mapKind=this.value;xfilter(-1)">'+menu+'</select><select class="input" style="width:auto" onchange="mapSize=Number(this.value);xfilter(-1)">'+sizes+'</select>'+xbtn('−','zoomMap(-1)')+Math.round(mapZoom*100)+'%'+xbtn('+','zoomMap(1)')+' · '+legend[mapKind]+' · '+lx('šedá bez dat','grey unknown')+'</div><div id="mapViewport" style="overflow:auto;max-height:42vh"><div id="xgrid" style="width:'+mapZoom*100+'%;grid-template-columns:repeat('+cols+',minmax(0,1fr));gap:2px">'+buttons+'</div></div>';
}
function zoomMap(delta){
 mapZoom=Math.min(4,Math.max(1,mapZoom+delta*.5));
 const grid=$('xgrid');
 grid.style.width=mapZoom*100+'%';
 for(const b of grid.children)b.style.height=Math.max(6,Math.round(430/Math.sqrt(mapSize*2)*mapZoom))+'px';
 const bar=$('mapViewport').previousElementSibling;
 for(const node of bar.childNodes)if(node.nodeType===3&&/^\d+%$/.test(node.textContent))node.textContent=mapZoom*100+'%';
}
function bindMap(){
 $('mapViewport').addEventListener('wheel',e=>{
   if(e.ctrlKey||e.shiftKey)return;
   e.preventDefault();zoomMap(Math.sign(-e.deltaY));
 },{passive:false});
}
function outcomeHtml(d){
 const o=d.outcome;
 if(!o)return '';
 const size=n=>(n/2**30).toFixed(2)+' GiB';
 const metrics=[['avg','AVG MB/s'],['p5','P5 MB/s'],['slow',lx('Pomalé bloky','Slow blocks')]];
 const rows=metrics.filter(([k])=>o[k]).map(([k,name])=>[name,...o[k],o[k][0]?((o[k][1]/o[k][0]-1)*100).toFixed(1)+'%':'—']);
 let html='<h3>'+lx('Přínos obnovy','Refresh results')+'</h3>';
 if(rows.length)html+=xtable(['',lx('Před','Before'),lx('Po','After'),'Δ'],rows);
 html+='<p>'+lx('Zrychlení','Faster')+' '+size(o.improved)+' · ±5 % '+size(o.flat)+' · '+lx('Zpomalení','Slower')+' '+size(o.slower)+'</p><p>'+lx('Zapsáno','Written')+' '+size(d.stats?.refreshed_bytes||0)+' · '+lx('Bez porovnání','Unpaired')+' '+o.unpaired+' · '+xe(d.before?.temp_c)+' → '+xe(d.after?.temp_c)+' °C</p>';
 if(d.stop_low)html+='<b>'+lx('Zastaveno kvůli malému přínosu','Stopped for low gain')+'</b>';
 if(d.saved_seconds!=null)html+='<p>'+lx('Odhad úspory při jednom čtení','Estimated savings for one read')+' · '+xn(d.saved_seconds)+' s</p>';
 if(d.checks?.length)html+=xtable([lx('Kontrola','Check'),lx('Cesta','Path'),'Refresh','MB/s'],d.checks.map(([p,t,status,avg,orig])=>[xd(t),xe(p),xn(orig),status===1?xn(avg):status?'⚠':'…']));
 return html;
}
async function showReview(){
 const r=await window.pywebview.api.review_result();
 if(!r.mode||state.lastReview===r.id)return;
 state.lastReview=r.id;
 if(r.mode==='CHECK12'){openMaps12(r.origin,true);return}
 if(r.mode==='DRY-RUN'){calibratedHint12();if(state.uiMode==='ez')updateEzDrives12()}

 if(r.mode==='DRY-RUN'&&wiz.started==='guide'&&wiz.scope===wScope()){
   wiz.scan=r;wiz.version=r.version;wiz.estimate=null;wiz.started='';wPage(2);
   if(state.uiMode==='ez')return;
 }
 if(r.mode==='APPLY'){wiz.result=r;wiz.effect=null;wiz.scan=null;wPage(4)}
 if(r.mode==='DRY-RUN'&&full4Active()&&r.queue?.full4&&!r.queue.stopped)return review4(r.queue,null,null,r.warning?lx('Varování SMART. Prověř disk.','SMART warning. Check the drive.'):'');
 const box=$('review6');
 let html='';
 if(r.mode==='APPLY'){
   html='<p>'+xe(r.data.status)+'</p>'+outcomeHtml(r.data);
   if(api12().comparison12){
     const result=await api12().comparison12(r.id,'',512);
     if(result.effect){wiz.effect=result.effect;wiz.stamp='';wPaint();
       xr=r.id;mapKind='share12';xc=-1;
       html+=panel12({...result.effect,id:r.id})+xbtn(lx('Porovnat mapy','Compare maps'),"$('review6').close();openMaps12(xr,false)");
     }
   }
   if(r.data.adaptive12)html+='<p>'+lx('Medián zisku','Median gain')+' '+r.data.adaptive12.gain+' % · '+(r.data.adaptive12.action==='pause'?lx('Před dalším zápisem přeměřit','Recheck before further writes'):lx('Přínos nad limitem','Gain above limit'))+'</p>';
   if(r.data.launcher_warning12)html+='<p>'+xe(r.data.launcher_warning12)+'</p>';
   if(r.data.launcher12)html+='<p>'+lx('Ochrana her · kontrolované manifesty','Game guard · checked markers')+' '+r.data.launcher12.markers+' · SHA-256 '+(r.data.game_verified12||0)+'</p>';

   if(r.data.windows113){
    const pre=r.data.windows113.before||{},post=r.data.windows113.after||{};
    html+=xtable(['Windows',lx('Před','Before'),lx('Po','After')],[...new Set([...Object.keys(pre),...Object.keys(post)])].map(k=>[xe(k),xe(pre[k]),xe(post[k])]));
   }
   if(r.data.v4_rows)html+='<h4>V4 System Safe</h4>'+r.data.v4_rows.map(([k,v])=>xe(k)+' · '+xe(String(v))).join('<br>');
   if(r.data.hybrid_rows)html+=xtable([xe(r.data.stats?.move_mode||'V2'),lx('Počet','Count'),'GiB'],r.data.hybrid_rows.map(([name,count,gb])=>[xe(name),xe(count),Number(gb).toFixed(3)]));
   if(r.data.stats?.move_mode) {
     const f=r.data.stats;
     html+='<p>'+lx('Ověřené clustery','Verified clusters')+' · '+xe(f.verified_clusters)+' · '+lx('Fragmenty','Fragments')+' · '+xe(f.fragments_before)+' → '+xe(f.fragments_after)+' · '+lx('Navázáno','Resumed')+' · '+xe(f.resumed_files)+'</p>';
   }
 }else{
   const gib=n=>(n/2**30).toFixed(2)+' GiB';
   html='<h3>'+lx('Výsledek Scanu','Scan results')+'</h3><p>'+lx('Přečteno','Read')+' '+gib(r.stats.scanned_bytes)+' · '+lx('Pomalé soubory','Slow files')+' '+r.count+'</p>';
   if(r.stats.peak_c!=null)html+='<p>'+lx('Nejvyšší naměřená teplota','Peak sampled temperature')+' · '+xe(r.stats.peak_c)+' °C</p>';
   if(r.stats.errors)html+=lx('Scan zaznamenal chyby. Zkontroluj protokol.','Scan encountered errors. Check the log.');
   else if(r.warning)html+=lx('Varování SMART. Zálohuj data a zkontroluj disk.','SMART warning. Back up and check the drive.');
   else if(!r.count||!r.recommended)html+=lx('Doporučení · ponechat data beze změny.','Recommendation · keep data unchanged.');
   else html+=lx('Opakovaně výrazně pomalé','Confirmed severe slowdown')+' · '+r.recommended+' · '+lx('odhad zápisu','estimated writes')+' '+gib(r.budget);
   if(!xo.diagnostic&&!r.warning&&r.count&&!r.stats.errors){
     html+='<p>'+lx('Vyber soubory pro následné potvrzení Refresh.','Choose files before confirming Refresh.')+'</p>';
     if(r.recommended)html+=xbtn(lx('Doporučené','Recommended'),"chooseReview('recommended',"+r.version+")",'btn btn-primary');
     html+=' '+xbtn(lx('Všechny pomalé','All slow')+' · '+gib(r.total),"chooseReview('all',"+r.version+")");
   }
 }
 box.innerHTML=html+' '+xbtn(lx('Zavřít','Close'),"$('review6').close()");
 if(!box.open)box.showModal();
}
async function chooseReview(choice,version){
 const r=await window.pywebview.api.review_result(choice,version);
 $('review6').close();
 if(!r.queue)return showToast(r.error||'Busy','err');
 restoreGames(r.queue);$('targetInput').value=r.queue.target;
 syncDryQueue(r.queue,r.version);
 state.useDryQueue=true;
 highlightActiveDrive();
 setMode(true);
}
let queued111='';
function updateOption(id,label,checked,disabled=false){
 return '<label class="upOpt"><input type="checkbox" id="'+id+'" '+(checked?'checked ':'')+(disabled?'disabled':'')+'>'+xe(label)+'</label>'
}
async function updatePrefs(enabled,skip,download=xo.auto_download,exit=xo.install_exit){
 const auto=!!(enabled&&download&&!xo.diagnostic),install=!!(auto&&exit);
 const r=await window.pywebview.api.update_preferences(enabled,skip,auto,install);
 if(r.error){showToast(r.error,'err');return false}
 Object.assign(xo,{check_updates:enabled,skipped_release:skip,auto_download:auto,install_exit:install});
 if(!install||skip===queued111)queued111='';
 return true
}
function setupPanel(box,first){
 const info=state.lastInitInfo;
 const blocked=!!(xo.diagnostic||state.running||!info?.can_install);
 box.innerHTML='<h3>'+lx('Stálý název a zástupci','Stable name and shortcuts')+'</h3><p>'+
 lx('Stálá kopie SSDGentleRefresh.exe ve stejné složce umožní příští aktualizace na místě. Původní EXE zůstane. Pro zachování dat spusť tuto verzi nejdřív ze složky staré aplikace.','A stable SSDGentleRefresh.exe in this folder enables in-place updates. The original EXE stays. To keep existing data, run this version from the old application folder first.')+'</p><p style="overflow-wrap:anywhere;user-select:text">'+xe(info?.app_dir||'')+'</p>'+
 updateOption('shortcutDesk',lx('Vytvořit nebo aktualizovat zástupce na ploše','Create or update desktop shortcut'),false,blocked)+
 updateOption('shortcutMenu',lx('Přidat nebo aktualizovat v nabídce Start','Add or update Start menu shortcut'),false,blocked)+
 '<div class="xline"><button class="btn btn-primary" id="makeStable" '+(blocked?'disabled':'')+'>'+
 (info?.stable?lx('Uložit zástupce','Save shortcuts'):lx('Vytvořit a spustit stálou kopii','Create and launch stable copy'))+'</button>'+
 (first?'<button class="btn" id="portable111">'+lx('Ponechat přenosnou verzi','Stay portable')+'</button>':'')+'</div><p id="setupMsg" role="status"></p>';
 const act=async portable=>{
  const msg=$('setupMsg'),button=$('makeStable');
  button.disabled=true;
  try{
   if(!portable&&state.uiMode!=='ez')await window.pywebview.api.save_config(collectConfig(true));
   const r=await window.pywebview.api.setup_stable($('shortcutDesk').checked,$('shortcutMenu').checked,portable);
   if(r.error){msg.textContent=r.error;return}
   if(portable||r.active){showToast(lx('Uloženo','Saved'),'ok');if(first)$('setup111').close()}
   else msg.textContent=lx('Spouštím stálou kopii…','Starting stable copy…')
  }catch(e){msg.textContent=String(e)}finally{button.disabled=blocked}
 };
 $('makeStable').onclick=()=>act(false);
 if(first)$('portable111').onclick=()=>act(true)
}
function firstSetup111(){
 const dlg=document.createElement('dialog');dlg.id='setup111';
 dlg.style.cssText='max-width:min(530px,94vw);padding:24px;border-radius:14px;border:1px solid var(--border);margin:auto;color:var(--text);background:var(--surface);line-height:1.55';
 document.body.append(dlg);setupPanel(dlg,true);
 dlg.onclose=()=>dlg.remove();dlg.showModal()
}
function renderUpdates(b){
 const info=state.lastInitInfo,stable=!!(info?.stable&&info?.can_install);
 b.innerHTML='<h3>GitHub Releases · v'+xe(info?.version||'13.0.1')+'</h3><p>'+
 lx('Bez účtu. Kontrola načte údaje z GitHubu. Stažení i instalace ověří SHA-256. Instalace vyžaduje internet i při ukončení.','No account needed. Checks read GitHub metadata. Download and installation verify SHA-256. Installation requires internet even on exit.')+'</p>'+
 updateOption('checkStartup',lx('Kontrolovat při spuštění','Check at startup'),xo.check_updates)+
 updateOption('autoDownload111',lx('Automaticky stáhnout po kontrole při spuštění','Automatically download after the startup check'),xo.auto_download)+
 updateOption('installExit111',lx('Nainstalovat při běžném ukončení bez restartu a zachovat zálohu','Install on normal exit without restarting and retain backup'),xo.install_exit)+
 '<p id="upHint111"></p>'+xbtn(lx('Zkontrolovat verzi','Check version'),'checkRelease()')+'<div id="stable111"></div>';
 b.insertAdjacentHTML('afterbegin','<div id="releaseResult" role="status"></div>');
 b.scrollTop=0;
 $('xstate').textContent=lx('Volby se ukládají ihned.','Changes are saved immediately.');
 const c=$('checkStartup'),d=$('autoDownload111'),i=$('installExit111');
 const draw=()=>{
  c.checked=!!xo.check_updates;d.checked=!!xo.auto_download;i.checked=!!xo.install_exit;
  c.disabled=state.running;d.disabled=state.running||xo.diagnostic||!c.checked;
  i.disabled=d.disabled||!d.checked||!stable;
  $('upHint111').textContent=queued111?queued111+lx(' čeká na ukončení.',' queued for exit.'):
   !stable?lx('Pro instalaci použij stálou kopii v zapisovatelné složce bez práv správce.','Use a stable copy in a writable directory as a standard user to install.'):
   lx('Automatické volby platí od dalšího spuštění. Vypnutí zruší čekající instalaci.','Automation starts on the next launch. Disabling it cancels pending installation.')
 };
 c.onchange=d.onchange=i.onchange=async()=>{
  c.disabled=d.disabled=i.disabled=true;
  try{await updatePrefs(c.checked,xo.skipped_release||'',d.checked,i.checked)}finally{if(c.isConnected)draw()}
 };
 draw();setupPanel($('stable111'),false)
}
function displayRelease(box,r){
 box.replaceChildren();
 const h=document.createElement('h3');h.textContent=r.tag+(r.size?' · '+(r.size/1048576).toFixed(1)+' MiB':'');box.append(h);
 const pre=document.createElement('pre');pre.style.cssText='max-height:24vh;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere';
 const details=document.createElement('details'),summary=document.createElement('summary');
 summary.textContent=lx('Novinky ve verzi ','Release notes for ')+r.tag;
 pre.textContent=r.notes||'';details.append(summary,pre);
 if(r.notes)box.append(details);
 $('xbody').scrollTop=0;
 if(!r.newer){box.insertBefore(document.createTextNode(lx('Používáš aktuální nebo novější verzi.','Your version is current or newer.')),details.parentNode?details:null);return}
 function button(label,fn){const b=document.createElement('button');b.className='btn btn-sm';b.textContent=label;b.onclick=fn;box.insertBefore(b,details.parentNode?details:null);return b}
 if(!xo.diagnostic){
  if(state.lastInitInfo?.stable&&state.lastInitInfo?.can_install){
   const options=document.createElement('div');
   options.innerHTML=updateOption('restart111',lx('Po aktualizaci restartovat','Restart after updating'),true)+
    updateOption('keep111',lx('Zachovat zálohu předchozí verze','Retain backup of previous version'),true);
   box.insertBefore(options,details.parentNode?details:null);
   button(lx('Aktualizovat nyní','Update now'),async()=>{
    const restart=$('restart111').checked,keep=$('keep111').checked;
    box.textContent=lx('Ověřuji aktualizaci…','Verifying update…');
    try{
     clearTimeout(state.saveCfgTimer);
     if(state.uiMode!=='ez')await window.pywebview.api.save_config(collectConfig(true));
     const res=await window.pywebview.api.install_update(r.tag,r.sha256,restart,keep,false);
     box.textContent=res.error||lx('Zavírám aplikaci…','Closing application…')
    }catch(e){box.textContent=String(e)}
   }).classList.add('btn-primary')
  }
  button(lx('Pouze stáhnout a ověřit','Download and verify only'),()=>checkRelease(r.tag,r.sha256)).classList.add('btn-accent')
 }else box.insertBefore(document.createTextNode(lx('Stahování vypnuto v diagnostice.','Downloads disabled in diagnostics mode.')),details.parentNode?details:null);
 button(lx('Nyní ne','Not now'),()=>$('lab20').close());
 button(lx('Přeskočit verzi','Skip version'),async()=>{if(await updatePrefs(!!xo.check_updates,r.tag))$('lab20').close()});
}
async function startupUpdate(){
 try{
  if(!xo.check_updates||state.running)return;
  const r=await window.pywebview.api.release_info();
  if(!r.newer||!xo.check_updates||xo.skipped_release===r.tag||state.running)return;
  if(xo.auto_download&&!xo.diagnostic){
   const queue=xo.install_exit&&state.lastInitInfo?.stable&&state.lastInitInfo?.can_install;
   const result=queue?await window.pywebview.api.install_update(r.tag,r.sha256,false,true,true):
                      await window.pywebview.api.release_info(r.tag,r.sha256);
   if(result.error)showToast(result.error,'err');
   else if(result.queued){queued111=r.tag;showToast(r.tag+lx(' · instalace při ukončení',' · installing on exit'),'ok');return}
   else showToast(r.tag+lx(' · staženo a ověřeno',' · downloaded and verified'),'ok')
  }
  if(!state.running&&!document.querySelector('dialog[open],#modalBg.open')){
   $('lab20').showModal();await xrender(5);displayRelease($('releaseResult'),r)
  }
 }catch(e){/* Offline startup stays quiet. */}
}


async function checkRelease(tag='',digest=''){
 const box=$('releaseResult');
 $('xbody').scrollTop=0;
 box.textContent=tag?lx('Stahuji a ověřuji…','Downloading and verifying…'):'…';
 try{
   const r=await window.pywebview.api.release_info(tag,digest);
   if(r.error||r.path){box.style.cssText='overflow-wrap:anywhere;user-select:text';box.textContent=r.error||(lx('SHA-256 ověřeno. Soubor uložen do ','SHA-256 verified. Saved to ')+r.path+lx(' · Při odmítnutí spuštění zkontroluj historii ochrany Windows.',' · If launch is blocked, check Windows Protection History.'));return}
   displayRelease(box,r)
 }catch(e){box.textContent=String(e)}
}

function xfields(){return [
 ['calibrate12',lx('Kalibrace SSD','SSD calibration'),lx('Po dokončeném Scanu s historií použije průvodce polovinu stabilního mediánu. Pro nabídne doporučení. Stejný svazek a blok, alespoň 7 větších souborů.','After a complete Scan with history, The wizard uses half the stable median. Pro suggests it. Same volume and block, at least 7 large files.')],
 ['pause12',lx('Pauza při malém zrychlení','Pause on low gain'),lx('Jednou mezi soubory při mediánu zisku pod 10 % od třetí ověřené obnovy.','Pause once between files below 10% median gain after at least three verified results.')],
 ['auto_profile',lx('Profil podle generace','Profile by generation'),lx('Po výběru disku v Pro nastaví práh a minimum. Metoda a ochrany zůstávají.','Selecting a drive in Pro sets threshold and minimum size. Preserves method and safeguards.')],
 ['auto_block',lx('Adaptivní velikost bloku','Adaptive block size'),lx('Tlačítko Auto u prahu nastaví i blok 1–16 MiB podle rychlosti. Po změně bloku zopakuj Scan.','Auto next to the threshold also selects a 1–16 MiB block based on speed. Rescan after changing it.')],
 ['repeat_blocks',lx('Opakovat pomalé bloky','Retest slow blocks'),lx('Pod ručním prahem MB/s čte celý blok ještě dvakrát a použije medián. Selektivní režim má vlastní kontrolu.','Below the manual MB/s threshold a full block is read twice more and the median is used. Selective mode uses its own checks.')],
 ['skip_low',lx('Vynechat opakovaně malý přínos','Skip repeated low gains'),lx('Dvě obnovy stejného souboru pod +10 %.','Two refreshes of the same file below +10%.')],
 ['stop_low',lx('Zastavit při malém přínosu','Stop on low gain'),lx('Medián posledních 10 ověřených obnov pod +10 %.','Median below +10% for the last 10 verified refreshes.')],
 ['adaptive',lx('Adaptivní práh','Adaptive threshold'),lx('Po pěti vzorcích použije polovinu 75. percentilu v dané velikostní třídě.','After five samples uses half the 75th percentile in each size class.')],
 ['selective','Selective Block Refresh · '+lx('experimentální','experimental'),lx('Pouze potvrzené pomalé clustery. Vyžaduje novou frontu a zálohu.','Confirmed slow clusters only. Requires a new queue and backup.')],
 ['diagnostic',lx('Jen diagnostika','Diagnostics only'),lx('Blokuje Refresh, obnovu kopie i TRIM (tlačítka se zamknou). Výsledky se ukládají.','Blocks Refresh, restoring copies and TRIM (buttons are locked). Results are saved.')],
 ['history',lx('Historie a mapa','History and map'),lx('Ukládat cesty a měření Scanu lokálně. Obnovy se evidují vždy.','Store Scan paths and measurements locally. Refreshes always logged.')],
 ['auto',lx('Auto-TRIM výběru bloků mimo v4','Selective Auto-TRIM outside v4'),lx('Pouze po Refresh. Při diagnostice vypnuto.','Only after Refresh. Off for diagnostics.')],
 ['load',lx('Hlídat vytížení','Watch disk load'),lx('Při vysoké frontě či latenci počká až 10 s, poté soubor přeskočí.','Wait up to 10 s for queue or latency to settle, then skip.')],
 ['low',lx('Nízká priorita','Low priority'),lx('Pracovní vlákno poběží na pozadí.','Use background mode for the worker.')],
 ['battery',lx('Pauza na baterii','Pause on battery'),lx('Pokračuje po připojení napájení.','Resume on AC power.')]
]}
function xplans(){return [
 ['long_term',lx('Ověřit po 30, 90 a 180 dnech','Verify after 30, 90 and 180 days'),lx('Nové obnovy se SHA. Aplikace musí běžet.','New SHA-verified refreshes. The app must be running.')],
 ['delay',lx('Ověřit po 24 h a 7 dnech','Verify after 24 h and 7 days'),lx('Pro nové obnovy s ověřeným SHA. Vypnutí pozastaví čekající kontroly.','New SHA-verified refreshes. Disabling pauses pending checks.')],
 ['reboot',lx('Ověřit po restartu','Verify after reboot'),lx('Samostatně po restartu při otevřené aplikaci. Jen čtení, rychlost a SHA-256.','Independent read-only speed and SHA-256 check when the app is open after reboot.')],
 ['schedule',lx('Periodický Scan','Periodic Scan'),lx('Uloží aktuální cíl a parametry. Každé uložení posune začátek.','Saves current target and settings. Saving resets next start.')]
]}
function xform(rows){return '<div id="xfields">'+rows.map(([k,t,d])=>'<label><input id="xx'+k+'" type="checkbox" '+(xo[k]?'checked':'')+'><b>'+t+'</b><small>'+d+'</small></label>').join('')+'</div>'}
function xnum(k,t){return '<label>'+t+' <input class="input" type="number" style="width:92px" min="0" id="xx'+k+'" value="'+xo[k]+'"></label>'}
async function xsave(){
 const opt={...xo};
 for(const k in opt){let el=$('xx'+k);if(el)opt[k]=el.type==='checkbox'?el.checked:el.value}
 opt.safe=false;
 try{const res=await window.pywebview.api.lab_save(opt,collectConfig());if(!res.ok)return xnote(res.error);
 const enabled=!xo.auto_profile&&res.options.auto_profile;xo=res.options;calibratedHint12();updateEzDrives12();labLabel();highlightActiveDrive();if(enabled)autoProfile(true);await xrender(xt);xnote(lx('Uloženo','Saved'))}catch(e){xnote(e)}
}
function xtable(h,rows){return '<table><thead><tr>'+h.map(v=>'<th>'+xe(v)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
function labOpen(){xr='';xc=-1;xq='';$('lab20').showModal();xrender(0)}
function xchoose(id){
 xr=id;xc=-1;
 if($('tab-heatmap')?.classList.contains('active'))loadHeatmapTab();
 if($('lab20')?.open)xrender(xt);
}
function xfilter(n){
 xc=n;
 const qEl=$('xquery');
 if(qEl)xq=qEl.value;
 if(!$('tab-heatmap')?.classList.contains('active')){switchTab('heatmap');return;}
 loadHeatmapTab();
}
function xrunToolbar(v,d,refreshExpr,noteTarget){
 return '<div class="xline"><select class="input" style="max-width:65%" onchange="xchoose(this.value)">'+v.runs.map(r=>'<option value="'+xe(r.id)+'" '+(r.id===xr?'selected':'')+'>'+xd(r.ts)+' · '+xe(r.mode)+' · '+xe(r.target)+'</option>').join('')+'</select>'+xbtn('HTML',"xexport('"+noteTarget+"')")+xbtn('↻',refreshExpr)+'</div><div class="hm-status">'+xe(d.status)+'</div>';
}
async function loadHeatmapTab(){
 const b=$('hmBody');if(!b)return;
 const gen=++hmGen;hmNote('');
 if(!b.innerHTML.trim())b.innerHTML='<div class="hm-empty">…</div>';
 try{
 const v=await window.pywebview.api.lab_view(xr,xq,xc,mapSize,mapKind,!!xr&&xr===verifiedRun12);if(gen!==hmGen)return;
 if(!v.run){b.innerHTML='<div class="hm-empty">'+lx('Nejprve spusť Scan se zapnutou historií (SSD Lab → Nastavení → Historie a mapa).','Run Scan with history enabled first (SSD Lab → Settings → History and map).')+'</div>';return}
 xr=v.run.id;const d=v.run.data;
 let s=xrunToolbar(v,d,'loadHeatmapTab()','hmNote');


 const more=api12().comparison12?await api12().comparison12(xr,'',mapSize,xr===verifiedRun12):null;
 if(gen!==hmGen)return;
 s+=comparisonHtml12(v,more);
 if(!v.cells.some(Boolean))s+='<p>'+lx('Bez srovnatelných oblastí. Pro historické záznamy zvol Minimum.','No comparable regions. Select Minimum for legacy records.')+'</p>';
 s+=mapHtml(v.cells);
 s+='<div class="xline"><input class="input" id="xquery" value="'+xe(xq)+'" placeholder="'+xe(lx('Filtrovat soubory podle cesty...','Filter files by path...'))+'" onkeydown="if(event.key===&quot;Enter&quot;)xfilter(xc)">'+xbtn(lx('Filtrovat','Filter')+(xc>=0?' #'+xc:''),'xfilter(xc)')+xbtn(lx('Všechny oblasti','All regions'),'xfilter(-1)')+'<span style="font-size:11.5px;color:var(--text-dim);">· max. 300</span></div><div id="xtrend"></div>';
 s+=xtable([lx('Soubor → vývoj','File → trend'),'AVG','P5','Min',lx('Práh','Limit'),lx('Pomalé','Slow'),'Score',lx('Po','After'),'Δ %'],v.items.map(f=>[xbtn(f.path,'xtrend('+f.id+')','xlink')+'<br><span style="color:var(--text-dim);font-size:11px;">'+xe(f.status)+(f.retry12?' ⚠':'')+'</span>',xn(f.avg),xn(f.p5),xn(f.worst),xn(f.lim),(f.slow??'—')+'/'+(f.count??'—'),xn(f.score),xn(f.after),f.avg&&f.after?xn((f.after/f.avg-1)*100)+(f.after<=f.avg?' ⚠':''):'—']));
 b.innerHTML=s;
 bindMap();if(more?.panels)drawPanels12(more);
 }catch(e){if(gen===hmGen)hmNote(e)}
}


let gameRoot='',gameArchives=false,autoKey='',applied12='',manualProfile=false;
let gameRoots=[],gameSaves=true,gameMods=true,gameCheck=true;
function gameState(){
 return {game_root:gameRoot,game_archives:gameArchives,game_roots:gameRoots.slice(),
         game_saves:gameSaves,game_mods:gameMods,game_check:gameCheck}
}
function restoreGames(c={}){
 gameRoot=c.game_root||'';
 gameRoots=gameRoot?(Array.isArray(c.game_roots)?c.game_roots.slice():[gameRoot]):[];
 gameArchives=!!gameRoot&&!!c.game_archives;
 gameSaves=c.game_saves!==false;gameMods=c.game_mods!==false;gameCheck=c.game_check!==false
}
function showGames(){
 const on=!!gameRoot;
 $('gameEdit').textContent=on?lx('Hry','Games')+' ('+gameRoots.length+')…':lx('Herní režim…','Game mode…');
 $('gameOnlyLabel').textContent=lx('Jen archivy','Archives only');
 $('gameOnly').checked=on&&gameArchives;
 $('gameOff').style.display=on?'':'none';
 $('gameOff').title=lx('Ukončit herní režim','Exit game mode');
 $('gameInfo').textContent=on?lx('Herní výběr · ','Game selection · ')+gameRoots.slice(0,2).map(p=>p.split('\\').filter(Boolean).pop()).join(', ')+(gameRoots.length>2?' +'+(gameRoots.length-2):''):'';
 $('gameInfo').title=gameRoots.join('\n');
 $('targetInput').readOnly=gameRoots.length>1;
 $('targetInput').title=gameRoots.length>1?lx('Společná cesta. Scan projde pouze vybrané složky.','Common path. Only selected folders are scanned.'):''
}
function openGames(){
 if(state.running)return;
 if(!$('lab20').open)$('lab20').showModal();
 xrender(11)
}
function clearGames(){
 if(state.running)return;
 if(gameRoots.length>1)$('targetInput').value=gameRoots[0];
 restoreGames();highlightActiveDrive();setMode(false);scheduleSaveConfig()
}
function toggleArchives(on){
 if(state.running)return;
 const target=$('targetInput').value.trim();
 if(!gameRoot){
  if(!on||!target){showGames();return}
  gameRoot=normDriveVal(target).length===3?normDriveVal(target):target;
  $('targetInput').value=gameRoot;gameRoots=[gameRoot]
 }
 if(!on&&gameRoots.some(p=>normDriveVal(p).length===3)){
  showGames();showToast(lx('Pro celý disk ponech filtr, nebo ukonči herní režim pomocí ×.','Keep the drive filter or exit game mode with ×.'),'err');return
 }
 gameArchives=on;
 highlightActiveDrive();setMode(false);scheduleSaveConfig()
}

function matchProfile(d){
 if(!d)return null;
 if(['SATA','ATA'].includes(d.bus_type))return ['preSata',250,4];
 if(d.bus_type!=='NVMe')return null;
 const n=Number(d.pcie_cur_gen||d.pcie_max_gen);
 return n>=5?['preG5',3500,8]:n===4?['preG4',2500,8]:n===3?['preG3',1500,8]:null
}
function showProfile(){
 const d=(state.lastDrives||[]).find(d=>normDriveVal($('targetInput').value).startsWith(normDriveVal(d.drive)));
 const p=matchProfile(d);
 $('profile11').textContent=p&&xo.auto_profile&&!manualProfile&&applied12===autoKey&&!!applied12&&+$('thresholdInput').value===p[1]&&+$('minSizeInput').value===p[2]?
  lx('Automatický profil · ','Auto profile · ')+$(p[0]).textContent+(d.pcie_cur_width?' ×'+d.pcie_cur_width:''):'';
 const speed=+$('thresholdInput').value,min=+$('minSizeInput').value;
 for(const [id,n,m] of [['preSata',250,4],['preG3',1500,8],['preG4',2500,8],['preG5',3500,8]]){
  const on=speed===n&&min===m;$(id).classList.toggle('picked12',on);$(id).setAttribute('aria-pressed',String(on))
 }
}
function autoProfile(force=false,resolved=''){
 if(force)setTimeout(calibratedHint12,120);
 const target=normDriveVal($('targetInput').value);
 const d=(state.lastDrives||[]).find(x=>normDriveVal(x.drive)===(resolved||target));
 if(!d&&!resolved&&target.length>3&&xo.auto_profile&&!state.running&&!manualProfile&&force){
  api12().ez_volume(target).then(v=>{if(v.root&&normDriveVal(v.root).length===3&&normDriveVal($('targetInput').value)===target&&!manualProfile)autoProfile(true,normDriveVal(v.root))}).catch(()=>{})
 }
 if(target.length>3&&!resolved&&!force)return;
 const key=target+'|'+(d?.phys_num??'')+'|'+(d?.model||'');
 if(key!==autoKey){manualProfile=false;autoKey=key;applied12=''}
 const p=matchProfile(d);
 if(p&&xo.auto_profile&&!state.running&&state.uiMode!=='ez'&&(!manualProfile||force)&&(!applied12||applied12!==key||force)){
  applied12=key;$('thresholdInput').value=p[1];$('minSizeInput').value=p[2];updateP5()
 }
 showProfile()
}
const api12=()=>window.pywebview.api;
const gib12=n=>n==null?'—':(n/2**30).toFixed(3);
const ages12=['0–29','30–89','90–179','180–364','365–729','730+','?'];

function quickOpen(){if(!$('lab20').open)$('lab20').showModal();xrender(13)}
function advice12(key){
 return ({
 health:lx('SMART nebo chyba I/O. Před obnovou zálohuj a prověř disk.','SMART warning or I/O error. Back up and check the drive first.'),
 busy:lx('Souběžná zátěž. Zopakuj Scan v klidu.','Concurrent load. Repeat Scan while idle.'),
 hot:lx('Alespoň 65 °C. Po vychladnutí měření zopakuj.','At least 65 °C. Repeat after cooling.'),
 jitter:lx('Některá čtení se při opakování zrychlila.','Some reads recovered on retry.'),
 age:lx('Soubory staré rok a více jsou výrazně pomalejší. Porovnej podobné velikosti souborů.','Files a year or older are much slower. Compare similar file sizes.'),
 persistent:lx('Propad se při kontrole opakoval. Porovnej více měření.','Slow reads persisted on retry. Compare multiple scans.'),
 unknown:lx('Příčina neurčena. Prověř připojení a opakuj Scan bez zátěže.','Inconclusive. Check the link and rescan at idle.')
 })[key]
}
async function inspect12(id,index=-1){
 const box=$('detail12');if(!box)return;
 try{
 const f=await api12().insight_file(id,index);
 if(f.error)return xnote(f.error);
 if(f.readings){$('reads12').textContent=f.readings.join(' / ')+' MB/s';return}
 const d=f.detail;
 box.innerHTML='<h3>'+xe(f.path)+'</h3>'+(!d?lx('Pro podrobnosti zopakuj Scan s historií.','Repeat Scan with history for details.'):
 '<p>'+lx('Fragmenty','Extents')+' '+xn(d.fragments)+' · MAX '+xn(d.maximum)+' ms · P99 '+xn(d.p99)+' ms</p>'+
 '<div style="display:flex;gap:1px">'+d.tiles.map((ms,i)=>'<div title="#'+i*d.step+' · '+ms+' ms" style="flex:1;height:24px;background:'+(ms<=2?'#43bfad':ms<=8?'#58aafa':ms<=20?'#f3bf52':'#f27070')+'"></div>').join('')+'</div>'+
 '<p>'+lx('Nejpomalejší čtení. Kliknutím na offset zopakuješ čtení třikrát.','Slowest reads. Click an offset for three new reads.')+'</p><b id="reads12"></b>'+
 xtable(['Offset B','MiB','MB/s','ms','LBA',lx('První a opakovaná čtení MB/s','Initial and retry MB/s')],d.worst.map(([off,n,v,t,lba,tr],i)=>[xbtn(off+'','inspect12('+id+','+i+')'),xn(n/1048576),v,t,lba??'—',tr.join(' / ')||'—'])))+
 xtable([lx('Kdy','Date'),lx('Stav','Status'),'AVG','P5',lx('Po','After')],f.trend.map(r=>[xd(r.ts),xe(r.status),xn(r.avg),xn(r.p5),xn(r.after)]));
 box.scrollIntoView({block:'start'})
 }catch(e){xnote(e)}
}
async function insights12(b,gen,rid='',age=-1,q=''){
 const r=await api12().insight_view($('targetInput').value.trim(),rid,q,age);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 const pick='<select id="irun" class="input" style="max-width:70%">'+r.runs.map(v=>'<option value="'+xe(v.id)+'" '+(r.chosen?.id===v.id?'selected':'')+'>'+xe(xd(v.ts)+' · '+v.target)+'</option>').join('')+'</select>';
 let s='<div class="xline">'+pick+'<input class="input" id="iq" value="'+xe(q)+'" placeholder="'+lx('Část cesty','Path contains')+'"><button class="btn" id="isearch">'+lx('Hledat','Search')+'</button></div>';
 s+='<h3>'+lx('Stáří souborů podle poslední změny','Age since file modification')+'</h3>';
 if(!r.files.length)s+='<p>'+lx('Žádná shoda. Zkontroluj filtr a spusť Scan s historií.','No match. Check filters and run Scan with history enabled.')+'</p>';
 s+=r.signs.map(v=>'<p>• '+xe(advice12(v))+'</p>').join('');
 if(r.ages.length)s+='<div style="display:flex;gap:4px;flex-wrap:wrap">'+r.ages.map((v,i)=>'<button data-age="'+i+'" style="border:1px solid var(--border);border-radius:5px;flex:1;padding:8px;color:inherit;background:'+(v.count?'hsla('+Math.round(135-1.35*v.slow)+',75%,45%,.32)':'transparent')+'">'+ages12[i]+' d<br>'+xn(v.avg)+'</button>').join('')+'</div>';
 if(r.ages.length)s+=xtable([lx('Dny','Days'),'#','GiB','AVG MB/s','P5 MB/s',lx('Pomalé GiB (%)','Slow GiB (%)')],r.ages.map((v,i)=>['<button class="xlink" data-age="'+i+'">'+(i===age?'✓ ':'')+ages12[i]+'</button>',v.count,gib12(v.size),xn(v.avg),xn(v.p5),xn(v.slow)]));
 s+='<button class="btn" data-age="-1">'+lx('Všechna stáří','All ages')+'</button><div id="detail12"></div>';
 s+=xtable([lx('Soubor · detail','File · details'),'GiB',lx('Dny','Days'),'AVG','P5',lx('Poslední známá obnova','Last known refresh')],r.files.map(v=>[xbtn(v.path,'inspect12('+v.id+')','xlink'),gib12(v.size),v.days??'?',xn(v.avg),xn(v.p5),xd(v.last)]));
 s+='<p>'+lx('Až 200 souborů podle skóre. AVG je rychlost celého přečteného objemu, P5 je průměr souborových P5. Zjištění jsou orientační.','Up to 200 files by score. AVG uses total bytes over read time. P5 is the mean file P5. Findings are indicative.')+'</p>';
 b.innerHTML=s;
 const refresh=a=>insights12(b,++xgen,$('irun').value,a,$('iq').value).catch(xnote);
 $('irun').onchange=()=>refresh(-1);$('isearch').onclick=()=>refresh(age);
 b.querySelectorAll('[data-age]').forEach(v=>v.onclick=()=>refresh(+v.dataset.age))
}
async function outcomes12(b,gen,q=''){
 const r=await api12().insight_view($('targetInput').value.trim(),'',q);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 b.innerHTML='<h3>'+lx('Metody na vybraném svazku','Methods on this volume')+'</h3><p>'+lx('Skutečné ověřené obnovy od verze 10.2. Rozdílné soubory a cache mohou ovlivnit výsledek. Záporná úspora znamená zpomalení.','Verified refreshes from 10.2 onwards. Different files and caching can bias results. Negative savings mean slower reads.')+'</p>'+
 xtable([lx('Metoda','Method'),lx('Blok MiB','Block MiB'),'#','GiB',lx('Zápis GiB','Written GiB'),lx('Před (s)','Before (s)'),lx('Po (s)','After (s)'),lx('Úspora (s)','Saved (s)'), 's/GiB'],r.methods.map(v=>[xe(v.method),v.block,v.count,gib12(v.size),gib12(v.cost),xn(v.before),xn(v.after),xn(v.before-v.after),v.cost?xn((v.before-v.after)*2**30/v.cost):'—']))+
 '<h3>'+lx('Srovnatelné skupiny · experiment','Matched groups · experimental')+'</h3><p>'+lx('Poslední ověřená obnova každé cesty. Stejná velikost bloku, třída velikosti souborů a pásmo původní rychlosti. Alespoň dvě metody.','Latest verified refresh per path. Same block size, file size class and initial speed band. At least two methods.')+'</p>'+
 xtable(['MiB',lx('Soubor MiB','File MiB'),'MB/s','V','#','Δ %','GiB'],(r.matched||[]).map(v=>[v.block,['<16','16–64','64–256','256–1024','1024+'][v.band],v.mbs+'–'+(v.mbs+250),xe(v.method),v.n,v.gain,gib12(v.written)]))+
 '<h3>'+lx('Dlouhodobý vývoj · mediány','Retention · medians')+'</h3>'+
 xtable([lx('Dny','Days'),'V','MiB','#',lx('Před','Before'),lx('Po','After'),lx('Později MB/s','Later MB/s'),lx('Vůči stavu po obnově','Relative to post-refresh')],(r.retention||[]).map(v=>[xn(v.values[0]),xe(v.method),v.block,v.n,...v.values.slice(1).map(xn),'<meter max="150" value="'+(v.values[3]*100/v.values[2])+'"></meter> '+xn(v.values[3]*100/v.values[2])+'%']))+
 '<h3>'+lx('Jak dlouho vydrželo zrychlení','How long the gain lasted')+'</h3><input class="input" id="oq" value="'+xe(q)+'"><button class="btn" id="osearch">'+lx('Filtrovat cesty','Filter paths')+'</button>'+
 xtable([lx('Soubor / běh','File / run'),lx('Dny','Days'),lx('Termín / měřeno','Due / measured'),lx('Před','Before'),lx('Po','After'),lx('Kontrola','Recheck'),'Δ %'],r.delays.map(v=>[xe(v.path)+'<br>'+xe(v.origin),v.days??'—',xd(v.due)+'<br>'+xd(v.ts),xn(v.before),xn(v.after),v.done===1?xn(v.measured):v.done===-1?'⚠': '…',v.measured&&v.after?xn((v.measured/v.after-1)*100):'—']))+
 '<p>'+lx('Zapni kontroly v Plánování. Úspora je odhad pro jedno sekvenční čtení.','Enable checks under Schedule. Savings estimate one sequential read.')+'</p>';
 $('osearch').onclick=()=>outcomes12(b,++xgen,$('oq').value).catch(xnote)
}
function budget12(b){
 b.innerHTML='<h3>'+lx('Plán obnovy v limitu zápisu','Refresh within a write budget')+'</h3><p>'+lx('Pouze již označené soubory ve frontě. Odhad předpokládá dosažení prahu AVG při jednom přečtení. Návrh nic nezapisuje na cílové soubory.','Only selected queue entries. Estimated savings assume reaching the AVG threshold on one read. Planning never writes to the target files.')+'</p>'+
 '<div class="xline"><input class="input" id="limit12" type="number" min=".001" step=".1" value="'+(+$('maxWriteInput').value||50)+'"> GiB<select id="order12" class="input"><option value="balance">'+lx('Sekundy / GiB','Seconds / GiB')+'</option><option value="gain">'+lx('Největší úspora času','Largest time saving')+'</option><option value="small">'+lx('Nejmenší zápis','Smallest write')+'</option></select><button class="btn" id="preview12">'+lx('Spočítat návrh','Preview plan')+'</button></div><div id="proposal12"></div>';
 let previous;
 async function plan(commit=-1){
  const limit=+$('limit12').value,order=$('order12').value;
  if(!Number.isFinite(limit)||limit<=0)return xnote('GiB > 0');
  if(commit!==-1&&previous!==JSON.stringify([limit,order]))return;
  const r=await api12().plan_budget(limit,order,commit);
  if(commit===-1&&(limit!==+$('limit12')?.value||order!==$('order12')?.value))return;
  if(!b.querySelector('#proposal12'))return;
  if(r.error){$('proposal12').textContent=r.error;return}
  if(commit!==-1){syncDryQueue(r.summary,r.version);await loadQueueTab();updateStartButton();xnote(lx('Výběr uložen. Zkontroluj frontu před obnovou.','Selection saved. Review queue before Refresh.'))}
  previous=JSON.stringify([limit,order]);
  $('proposal12').innerHTML='<p>'+r.rows.length+' / '+r.considered+' · '+gib12(r.bytes)+' GiB · ≈ '+xn(r.seconds)+' s</p>'+
   (r.rows.length>200?'<p>'+lx('Zobrazeno prvních 200. Potvrzení zahrne celý návrh.','First 200 shown. Confirming selects the full proposal.')+'</p>':'')+
   (commit===-1&&r.rows.length?'<button class="btn primary" id="commit12">'+lx('Ponechat zaškrtnutý jen tento výběr','Keep only these files selected')+'</button>':'')+
   xtable([lx('Soubor','File'),'GiB','≈ s','s/GiB'],r.rows.slice(0,200).map(v=>[xe(v.path),gib12(v.cost),xn(v.seconds),xn(v.seconds*2**30/v.cost)]));
  if($('commit12'))$('commit12').onclick=()=>{if(confirm(lx('Upravit výběr ve frontě? Počet souborů ','Change queue selection? File count ')+r.rows.length))plan(r.version).catch(xnote)}
 }
 $('preview12').onclick=()=>plan().catch(xnote);
 $('order12').onchange=$('limit12').oninput=()=>{$('proposal12').textContent=''}
}
async function games12(b,gen){
 const games=await api12().library_view();
 if(gen!==xgen)return;
 const selected=new Map(gameRoots.map(p=>[normDriveVal(p),p]));
 const options=[
  ['packs12',!gameRoot||gameArchives,lx('Jen herní archivy','Game archives only')],
  ['gameSaves',gameSaves,lx('Vynechat uložené pozice a konfigurace','Skip saves and settings')],
  ['gameMods',gameMods,lx('Vynechat modifikace','Skip mods')],
  ['gameCheck',gameCheck,lx('Kontrolovat hry a klienty i před Scanem','Check games and launchers before Scan too')]
 ];
 b.innerHTML='<h3>'+lx('Herní režim','Game mode')+'</h3><p>'+lx(
 'Vyber hry nebo přidej vlastní složky na jednom svazku. Vnořené složky se načtou jen jednou. Před obnovou je kontrola běžících her a klientů povinná. V4 vždy chrání uložené pozice, konfigurace a mody.',
 'Select games or add folders on one volume. Nested paths are scanned once. Running games and launchers are always checked before refresh. V4 always protects saves, settings and mods.')+'</p>'+
 '<div class="xline">'+options.map(([id,on,name])=>'<label><input id="'+id+'" type="checkbox" '+(on?'checked':'')+'> '+name+'</label>').join('')+'</div>'+
 '<p>'+lx('Filtr podle přípony zahrnuje i .dat a .bin. Před obnovou zkontroluj frontu. Pro celý disk musí být filtr aktivní.','The extension filter includes .dat and .bin. Review the queue before refreshing. Whole drives require the filter.')+'</p>'+
 '<div class="xline"><button class="btn" id="add12">'+lx('Přidat složku','Add folder')+'</button><button class="btn" id="addTarget">'+lx('Přidat aktuální cíl','Add current target')+'</button><button class="btn" id="emptyGames">'+lx('Zrušit výběr','Clear selection')+'</button></div>'+
 '<div id="pickedGames" style="margin:10px 0;max-height:150px;overflow:auto"></div>'+
 '<h3>'+lx('Nalezené instalace','Detected installations')+'</h3>'+
 xtable([lx('Hra','Game'),lx('Zdroj','Source'),lx('Změřeno GiB','Measured GiB'),'AVG',lx('Pomalé GiB','Slow GiB'),lx('Obnova','Refreshed')],games.map((g,i)=>['<label style="cursor:pointer"><input type="checkbox" data-game="'+i+'">'+xe(g.name)+'</label><br>'+xe(g.path),xe(g.source),gib12(g.size),xn(g.avg),gib12(g.slow),xd(g.last)]));

 $('xstate').textContent=lx('Výběr potvrď a spusť z hlavního okna.','Apply the selection, then start from the main window.');
 $('xfoot').innerHTML='<button class="btn primary" id="useGames"></button>';
 const use=$('useGames');
 function draw(){
  const list=$('pickedGames');list.replaceChildren();
  for(const [k,path] of selected){
   const row=document.createElement('div'),remove=document.createElement('button');
   row.style.overflowWrap='anywhere';remove.className='btn btn-sm';remove.textContent='×';remove.title=lx('Odebrat ','Remove ')+path;
   remove.onclick=()=>{selected.delete(k);draw()};
   row.append(remove,' '+path);list.append(row)
  }
  b.querySelectorAll('[data-game]').forEach(el=>{el.checked=selected.has(normDriveVal(games[+el.dataset.game].path))});
  use.disabled=state.running||!selected.size;
  use.textContent=lx('Použít výběr','Apply selection')+' ('+selected.size+')'
 }
 function add(path){
  if(!path)return;
  selected.set(normDriveVal(path),path);draw()
 }
 $('add12').onclick=async()=>{const p=await api12().browse_folder($('targetInput').value);if(p&&gen===xgen)add(p)};
 $('addTarget').textContent+=' · '+$('targetInput').value.trim();
 $('addTarget').style.cssText='max-width:100%;overflow:hidden;text-overflow:ellipsis';
 $('addTarget').title=$('targetInput').value.trim();
 $('addTarget').onclick=()=>add($('targetInput').value.trim());
 $('emptyGames').onclick=()=>{selected.clear();draw()};
 b.querySelectorAll('[data-game]').forEach(el=>el.onchange=()=>{
  const path=games[+el.dataset.game].path;
  if(el.checked)add(path);else{selected.delete(normDriveVal(path));draw()}
 });
 use.onclick=async()=>{
  if(state.running||use.disabled)return;
  const paths=[...selected.values()];
  use.disabled=true;
  try{
   const r=await api12().game_selection(paths);
   if(gen!==xgen||!$('lab20').open||state.running)return;
   if(r.error)return xnote(r.error);
   if(JSON.stringify(paths)!==JSON.stringify([...selected.values()]))return;
   if(!$('packs12').checked&&r.game_roots.some(p=>normDriveVal(p).length===3))return xnote(lx('Pro celý disk zapni Jen herní archivy.','Enable the archive filter for an entire drive.'));
   gameRoot=r.game_root;gameRoots=r.game_roots;gameArchives=$('packs12').checked;
   gameSaves=$('gameSaves').checked;gameMods=$('gameMods').checked;gameCheck=$('gameCheck').checked;
   $('lab20').close();$('targetInput').value=gameRoot;setMode(false);manualProfile=false;
   autoProfile(true);highlightActiveDrive();scheduleSaveConfig()
  }catch(e){xnote(String(e))}finally{draw()}
 };
 draw()
}
async function link12(b,gen){
 const d=await api12().link_view($('targetInput').value.trim());
 if(gen!==xgen)return;
 if(d.error){b.textContent=d.error;return}
 const link=(g,w)=>g?'Gen'+g+' ×'+(w||'?'):'—';
 const slow=['gen','width'].some(k=>d['pcie_cur_'+k]&&d['pcie_cur_'+k]<d['pcie_max_'+k]);
 b.innerHTML='<h3>'+xe(d.model||d.drive)+'</h3>'+xtable([lx('Připojení','Connection'),lx('Zjištěná hodnota','Detected value')],
 [['Bus',d.bus_type],['Firmware',d.firmware],['PCIe',link(d.pcie_cur_gen,d.pcie_cur_width)],['PCIe max',link(d.pcie_max_gen,d.pcie_max_width)],['FS',d.fs_type],['Cluster B',d.cluster],[lx('Sektor logický / fyzický','Logical / physical sector'),(d.logical_sector_b||'?')+' / '+(d.physical_sector_b||'?')],['TRIM',d.trim==null?'—':d.trim?'✓':'×'],['°C',d.temp_c],['SMART %',d.health_pct]].map(([k,v])=>[xe(k),xe(String(v??'—'))]))+
 (slow?'<p>⚠ '+lx('Aktuální linka je pod hlášeným maximem. Prověř slot a sdílení linek.','Current link below reported maximum. Check slot and shared lanes.')+'</p>':'')+
 '<p>'+lx('Pomlčka znamená nedostupný údaj. Připojení přes USB může omezit výkon a dostupnost údajů.','A dash means unavailable. USB bridges may limit throughput and telemetry.')+'</p><details><summary>BitLocker</summary><pre>'+xe(d.bitlocker||'—')+'</pre></details>'
}


async function coverage12(b,gen,stamp=0){
 const root=normDriveVal($('targetInput').value);
 const r=await api12().survey_view(root,stamp);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 const d=r.item;
 if(!d){b.textContent=lx('Nejprve spusť Quick Scan nebo celý disk v Latence a LBA.','Run Quick Scan or Whole disk in Latency and LBA first.');return}
 b.innerHTML='<select id="survey12" class="input">'+r.rows.map(([id,t,z,n,total,status])=>'<option value="'+id+'" '+(d.stamp===id?'selected':'')+'>'+xe(xd(t)+' · '+z/100+'% · '+gib12(n)+' GiB · '+status)+'</option>').join('')+'</select>'+
 '<p>'+lx('Skutečné pokrytí průchodu','Pass coverage')+' · '+(100*d.done/d.total).toFixed(3)+' % · '+gib12(d.done)+' / '+gib12(d.total)+' GiB · '+d.block/1048576+' MiB · '+xn(d.done/1000/d.elapsed_ms)+' MB/s</p>'+
 '<p>'+lx('Šedá bez dat, modrá částečně, zelená celé, oranžová nad limitem, červená opakovaně nad limitem. Klikni pro podrobnosti.','Grey unmeasured, blue partial, green complete, orange above limit, red repeatedly above limit. Click for details.')+'</p>'+
 '<div style="display:grid;grid-template-columns:repeat(32,1fr);gap:2px">'+d.counts.map((n,i)=>{
 const full=Math.ceil((i+1)*d.total/512)-Math.ceil(i*d.total/512);
 return '<button data-region="'+i+'" title="'+(100*n/full).toFixed(2)+'%" style="cursor:pointer;height:14px;border:0;background:'+(!n?'#526078':d.cells[i]>d.limit?(r.slow[i]>1?'#e96168':'#ffb74d'):n<full?'#58aafa':'#43bfad')+'"></button>'
 }).join('')+'</div><p id="sector12"></p>'+
 (d.depth===10000&&d.layout_id&&d.done<d.total&&['Stop','Running'].includes(d.status)?'<button id="resume12" class="btn primary">'+lx('Pokračovat v celém Scanu','Resume full read')+'</button>':'');
 $('survey12').onchange=()=>coverage12(b,++xgen,+$('survey12').value).catch(xnote);
 b.querySelectorAll('[data-region]').forEach(el=>el.onclick=()=>{
  const i=+el.dataset.region;
  $('sector12').textContent='LBA '+Math.floor(i*d.total/512/d.sector)+' – '+Math.floor((Math.ceil((i+1)*d.total/512)-1)/d.sector)+' · '+d.counts[i]+' B · MAX '+xn(d.cells[i])+' ms · '+lx('naposledy','last')+' '+xd(r.last[i])+' · '+lx('nad limitem','above limit')+' '+r.slow[i]+'/'+r.visits[i];
 });
 if($('resume12'))$('resume12').onclick=async()=>{
  const v=await api12().diag_preview(root);
  if(!v.ok)return xnote(v.error);
  if(!confirm(lx('Pokračovat od posledního uloženého bloku?','Resume from the last saved block?')+' Disk '+d.disk+' · '+root))return;
  const z=await api12().diag_start(root,v.info,d.block/1048576,d.limit,d.retry,10000,d.stamp);
  if(z.ok)await xrender(6);else xnote(z.error)
 }
}


async function sample12(b,gen){
 const target=$('targetInput').value.trim(),api=api12();
 const ez=state.uiMode==='ez';
 const valid=()=>gen===xgen&&$('lab20').open;
 let profile;
 if(ez){
  b.textContent=lx('Ověřuji cíl…','Checking target…');
  const volume=await api.ez_volume(target);
  if(!valid())return;
  if(volume.error||!volume.root||target!==$('targetInput').value.trim()){
   b.textContent=volume.error||lx('Zkontroluj cíl.','Check target.');return
  }
  profile=ezProfile(volume)
 }
 const threshold=ez?profile.threshold:Number($('thresholdInput').value.replace(',','.'));
 b.innerHTML='<h3>Quick Scan · '+xe(target)+'</h3><p>'+lx('Vzorek souborů podle velikosti a stáří. Pouze čtení, bez změny fronty. Práh','Samples by file size and age. Read only, queue unchanged. Threshold')+' '+xn(threshold)+' MB/s'+(profile?' · '+xe(profile.label):'')+'</p>'+
 '<div class="xline"><select id="qdepth" class="input"><option value="25">Quick 0.25%</option><option value="200">Standard 2%</option><option value="1000">Extended 10%</option></select><button class="btn primary" id="qstart">Quick Scan</button><button class="btn" id="qpause">⏯</button><button class="btn" id="qstop">Stop</button></div><div id="qresults"></div>';
 async function poll(){
  if(!valid())return;
  const r=await api.quick_files('',25,threshold||1000);if(!valid())return;
  $('qstart').disabled=r.running;$('qstop').disabled=$('qpause').disabled=!r.running;
  const d=r.info;
  if(d.state)$('qresults').innerHTML='<p>'+xe(d.root)+' · '+xe(d.state)+' · '+d.read+' / '+d.eligible+' · '+gib12(d.bytes)+' GiB · '+lx('Pomalé vzorky','Slow samples')+' '+d.slow+' · '+lx('Vynecháno','Skipped')+' '+d.skipped+'</p>'+
   (d.slow?lx('Zopakuj běžný Scan této složky před obnovou.','Run a regular Scan on this folder before refresh.'):'')+
   xtable([lx('Soubor','File'),lx('Dny','Days'),'Offset B',lx('První MB/s','First MB/s'),'MB/s'],d.rows.map(v=>[xe(v[0]),ages12[v[1]],v[2],v[3],v[4]]));
  if(r.running)setTimeout(()=>poll().catch(xnote),600)
 }
 $('qstart').onclick=async()=>{if(!target||!valid())return;if(target!==$('targetInput').value.trim())return xrender(13);const r=await api.quick_files(target,+$('qdepth').value,threshold,gameRoot,gameArchives,gameState());if(r.error)xnote(r.error);else poll().catch(xnote)};
 $('qpause').onclick=()=>api.toggle_pause('sample');$('qstop').onclick=()=>api.stop_job('sample');
 await poll()
}


function latencyChart(edges,series){
 const counts=series.map(([label,arr])=>arr.reduce((a,b)=>a+b,0));
 if(!counts.some(Boolean))return lx('Bez měření','No measurements');
 const colors=['#48b9ff','#48d6a1'];
 let html=series.map(([title],i)=>'<b style="color:'+colors[i]+'">'+xe(title)+' · '+counts[i]+'</b>').join(' &nbsp; ');
 return html+'<div style="display:grid;grid-template-columns:88px 1fr;gap:4px;padding-top:10px">'+
 [...edges,null].map((edge,j)=>'<span>'+(edge?'≤ '+edge:'> '+edges.at(-1))+' ms</span><div>'+series.map(([,arr],i)=>{
 const pct=100*arr[j]/(counts[i]||1);
 return '<div style="background:linear-gradient(to right,'+colors[i]+'55 '+pct+'%,transparent '+pct+'%);padding:0 6px">'+arr[j]+' · '+pct.toFixed(1)+'%</div>'
 }).join('')+'</div>').join('')+'</div>'
}
function diagPanel(b,gen){
 const api=window.pywebview.api;
 const root=$('targetInput').value.trim().replace(/^([a-z]:)$/i,'$1\\');
 let raw=false,partition=false,timer,seq=0;
 b.innerHTML='<h3>'+lx('Latence čtení a mapa LBA','Read latency and LBA map')+'</h3>'+
 '<p>'+lx('Nejprve spusť běžný Scan. Mapa je snímek před přesuny a pokrývá jen měřené soubory. Šedá znamená bez měření. LBA jsou logické adresy, nikoli poloha v NAND.','Run a regular Scan first. The snapshot precedes moves and only covers measured files. Grey means unmeasured. LBAs are logical addresses, not NAND locations.')+'</p>'+
 '<div class="xline"><button class="btn" id="dfiles">'+lx('Soubory','Files')+'</button><button class="btn" id="dpart">'+lx('Celý oddíl','Whole partition')+'</button><button class="btn" id="draw">'+lx('Celý disk','Whole disk')+'</button></div>'+
 '<div id="dopts" hidden><p id="dpartInfo" hidden>'+lx('Pouze vybraný oddíl včetně volného místa. Bez zápisu a fronty. LBA jsou relativní k oddílu. Vyžaduje správce a kořen jednotky.','Selected partition including free space. No writes or queue. Partition-relative LBAs. Requires administrator and a drive root.')+'</p><p id="dwholeInfo">'+lx('Pouze čtení všech oddílů i volného místa. Vyžaduje správce a kořen jednotky. Může trvat hodiny. Při chybě čtení test skončí.','Reads all partitions and free space. Requires administrator and a drive root. May take hours. Stops on a read error.')+'</p>'+
 '<div class="xline"><b>'+xe(root)+'</b><select id="depth12" class="input"><option value="25">Quick 0.25%</option><option value="200">Standard 2%</option><option value="1000">Extended 10%</option><option value="10000">Full 100%</option></select><select class="input" style="width:auto" id="dblock">'+[0,1,2,4,8,16].map(n=>'<option value="'+n+'">'+(n?n+' MiB':'Auto')+'</option>').join('')+'</select><label><input id="dretry" type="checkbox" checked> '+lx('2× opakovat nad','Retry twice above')+'</label><input class="input" style="width:76px" type="number" step="0.1" min="0.1" id="dlimit" value="20"> ms <button id="dstart" class="btn primary">'+lx('Číst zařízení','Read device')+'</button><button id="dpause" class="btn">'+lx('Pauza / dál','Pause / resume')+'</button><button id="dstop" class="btn">Stop</button></div></div>'+
 '<p id="dmsg"></p><div id="dmap" style="display:grid;grid-template-columns:repeat(32,1fr);gap:2px"></div><div class="xline">LBA <input class="input" id="dlba" inputmode="numeric" style="width:160px"><button class="btn" id="dlookup">'+lx('Najít soubor','Find file')+'</button></div><div id="dpaths"></div><div id="dchart"></div>';
 const valid=()=>gen===xgen&&$('lab20').open;
 async function show(slot=-1,lba=''){
  clearTimeout(timer);
  const id=++seq,r=await api.diag_view(raw,slot,lba);
  if(!valid()||id!==seq)return;
  const d=raw&&(!!r.data.partition!==partition||(partition&&r.data.target!==root))?{}:r.data,p=r.pair;
  $('dopts').hidden=!raw;
  $('dpart').title=lx('Celý rozsah oddílu, bez ostatních oddílů a bez fronty obnovy','All partition sectors, no other partitions or refresh queue');
  $('dpartInfo').hidden=!partition;$('dwholeInfo').hidden=partition;
  $('depth12').disabled=partition||r.active;
  $('draw').disabled=$('dpart').disabled=r.active;
  $('dpart').classList.toggle('chosen',raw&&partition);
  $('dstart').textContent=partition?lx('Číst oddíl','Read partition'):lx('Číst zařízení','Read device');
  $('dstart').disabled=r.active;
  $('dpause').disabled=$('dstop').disabled=!r.active;
  $('dfiles').classList.toggle('chosen',!raw);$('draw').classList.toggle('chosen',raw&&!partition);
  $('dmsg').textContent=(raw&&d.total?(d.partition?lx('Oddíl · ','Partition · '):lx('Disk · ','Disk · ')):'')+(d.target||'')+' '+(d.status||'')+(d.total?' · Disk '+d.disk+' · '+d.sector+' B/LBA':'')+(d.block?' · '+d.block/1048576+' MiB · '+lx('opakováno','retested')+' '+d.retests+' · '+lx('zrychlilo','recovered')+' '+d.recovered:'')+(raw&&d.total?' · '+(100*d.done/(d.goal||d.total)).toFixed(2)+'%':'')+(d.truncated?' · '+lx('Index zkrácen','Index truncated'):'');
  if(raw&&d.done&&d.elapsed_ms)$('dmsg').textContent+=' · '+xn(d.done/1000/d.elapsed_ms)+' MB/s · '+lx('pokrytí','coverage')+' '+(100*d.done/d.total).toFixed(3)+'% · '+d.slow+'/'+d.bins.reduce((a,b)=>a+b,0)+' > '+d.limit+' ms'+(d.slow?' · '+lx('Prověř pomalé oblasti souborovým Scanem.','Check slow areas using a file Scan.'):'');
  $('dmap').innerHTML=d.total?d.cells.map((ms,i)=>'<button data-slot="'+i+'" title="LBA '+Math.floor(i*d.total/d.cells.length/d.sector)+' · '+(ms===null?'—':ms+' ms')+'" style="height:12px;border:0;cursor:pointer;background:'+(ms===null?'#526078':ms<=2?'#43bfad':ms<=8?'#58aafa':ms<=20?'#f3bf52':'#f27070')+'"></button>').join(''):'';
  if(slot>=0||lba!=='')$('dpaths').innerHTML=r.error?'LBA ?':'LBA '+r.first+' – '+r.last+(r.paths.length?xtable(['LBA','LBA',lx('Soubor','File'),'Offset B'],r.paths.map(row=>row.map(v=>xe(String(v)))))+(r.more?' …':''):' · '+lx('Bez známého souboru','No indexed file'));
  $('dchart').innerHTML=(d.total?'<p>'+lx('Maximum v buňce','Cell maximum')+' · 🟩 ≤2 · 🟦 ≤8 · 🟨 ≤20 · 🟥 >20 ms</p>':lx('Mapa vyžaduje dostupné rozložení disku.','Disk layout required for map.'))+
   '<h3>'+lx('Počet čtení podle latence','Read latency distribution')+'</h3>'+(d.bins?latencyChart(r.edges,[['Scan',d.bins]]):'—')+
   (!raw&&p.paired?'<h3>'+lx('Poslední obnova','Last refresh')+' · '+xe(p.target)+' · '+p.paired+' × SHA · '+p.block/1048576+' MiB</h3>'+latencyChart(r.edges,[[lx('Před','Before'),p.pre],[lx('Po','After'),p.post]]):'');
  if(r.active&&raw)timer=setTimeout(()=>{if(valid())show()},800)
 }
 function mode(value){raw=value;$('dpaths').textContent='';show()}
 $('dfiles').onclick=()=>mode(false);
 $('draw').onclick=()=>{if(partition)$('depth12').value='25';partition=false;mode(true)};
 $('dpart').onclick=()=>{partition=true;$('depth12').value='10000';mode(true)};
 $('dlookup').onclick=()=>show(-1,$('dlba').value.trim());
 $('dmap').onclick=e=>{if(e.target.dataset.slot!==undefined)show(+e.target.dataset.slot)};
 $('dpause').onclick=()=>api.toggle_pause(true);$('dstop').onclick=()=>api.stop_job(true);
 $('dstart').onclick=async()=>{
  const scope=partition;
  const v=await api.diag_preview(root);
  if(scope!==partition||!raw)return;
  if(!valid())return;
  if(!v.ok)return xnote(v.error);
  if(partition){
   if(!confirm(lx('Číst pouze oddíl ','Read only partition ')+root+' · '+(v.info.length/2**30).toFixed(2)+' GiB · Disk '+v.info.disk+' · 100 %'))return;
  }else if(!confirm(lx('Číst vzorky napříč zařízením včetně jiných oddílů?','Read across the device including other partitions?')+' '+$('depth12').value/100+'%'+'\nDisk '+v.info.disk+' · '+(v.info.total/2**30).toFixed(1)+' GiB · '+root))return;
  const result=await api.diag_start(root,v.info,+$('dblock').value,+$('dlimit').value,$('dretry').checked,partition?10000:+$('depth12').value,0,partition);
  if(!valid())return;
  if(!result.ok)xnote(result.error);else {partition=scope;mode(true)}
 };
 api.diag_view(true).then(r=>{if(valid()&&!seq){partition=!!(r.active&&r.data?.partition);if(partition)$('depth12').value='10000';mode(r.active)}})
}


async function xrender(tab){
 const gen=++xgen;xt=tab;xnote('');
 const tabs=[lx('Nastavení','Settings'),lx('Historie a SMART','History and SMART'),lx('Plánování','Schedule'),lx('Obnova','Recovery'),lx('Nápověda','Help'),lx('Aktualizace','Updates'),lx('Latence a LBA','Latency and LBA'),lx('Stáří a soubory','Age and files'),lx('Pokrytí','Coverage'),lx('Rozpočet','Budget'),lx('Výsledky V1–V4','Results V1–V4'),lx('Hry','Games'),lx('Připojení','Connection'),'Quick Scan'];
 $('xnav').innerHTML=tabs.map((v,i)=>xbtn(v,'xrender('+i+')','btn btn-sm '+(tab===i?'chosen':''))).join('');
 $('xstate').textContent=lx('Změny ulož před přepnutím záložky.','Save changes before switching tabs.');
 $('xfoot').innerHTML=[0,2].includes(tab)?xbtn(lx('Uložit nastavení','Save settings'),'xsave()','btn primary'):'';
 const b=$('xbody');b.scrollTop=0;b.textContent='…';
 if(tab===0){b.innerHTML=xform(xfields())+xnum('min_age',lx('Min. stáří souboru při Scanu ve dnech (0 = vše)','Minimum file age in days for Scan (0 = all)'))+'<h3>'+lx('Limity · 0 vypíná omezení','Limits · 0 disables the limit')+'</h3><div class="xline">'+xnum('rate','MB/s')+xnum('interval',lx('Min. odstup obnovy ve dnech','Days between refreshes'))+'</div><h3>'+lx('Výluky · jedna cesta nebo maska na řádek','Exclusions · one path or pattern per line')+'</h3><textarea class="input" id="xxexclude" placeholder="*.vhdx&#10;D:\\Archive">'+xe(xo.exclude)+'</textarea>';return}
 if(tab>=7){try{await [insights12,coverage12,budget12,outcomes12,games12,link12,sample12][tab-7](b,gen)}catch(e){if(gen===xgen)b.textContent=String(e)}return}
 if(tab===6){diagPanel(b,gen);return}
 if(tab===5){renderUpdates(b);return}
 if(tab===4){b.innerHTML=help12()+xhelp();return}
 try{
 const v=await window.pywebview.api.lab_view(xr,xq,xc);if(gen!==xgen)return;
 if(tab===2){b.innerHTML=xform(xplans())+'<p>'+xnum('hours',lx('Interval Scanu v hodinách','Scan interval in hours'))+'</p>'+lx('Jen při otevřené aplikaci. Žádný automatický Refresh.','Only while app is open. No automatic Refresh.')+'<p>'+xe(xo.target)+' · '+xd(v.plan)+'</p>'+xbtn(lx('Spustit čekající kontroly hned','Run pending checks now'),'xnow()')+xtable([lx('Kdy','When'),lx('Soubor','File'),'Status'],v.due.map(d=>[d.boot?'Restart':xd(d.due),xe(d.path),d.done===1?'SHA ✓':d.done?'⚠':'…']));return}
 if(tab===3){const dMsg=xo.diagnostic?lx('Blokováno režimem Jen diagnostika (SSD Lab → Nastavení).','Blocked by Diagnostics-only mode (SSD Lab → Settings).'):'';b.innerHTML=xbtn(lx('Najít TMP / BAK v aktuálním cíli','Find TMP / BAK in current target'),'xfind()')+'<p>'+lx('Nedokončené operace. Obnova vytvoří novou kopii vedle originálu. Porovnej nejdřív SHA-256.','Unfinished operations. Recovery creates a new copy beside the original. Compare SHA-256 first.')+(xo.diagnostic?'<p style="color:var(--amber);font-weight:600;">'+xe(dMsg)+'</p>':'')+xtable(['Status',lx('Cesta','Path'),''],v.journal.map(j=>[xe(j.stage)+'<br>'+xd(j.ts),xe(j.path)+'<br>'+xe(j.data.tmp)+'<br>'+xe(j.data.bak),(j.stage==='PENDING_VERIFY'?['compare','verify_v2','dismiss']:['compare','resume','tmp','bak','dismiss']).map((a,i)=>{const dis=xo.diagnostic&&['tmp','bak'].includes(a);return xbtn(a==='verify_v2'?lx('Dokončit ověření','Finish verification'):a==='dismiss'?lx('Uzavřít','Dismiss'):[lx('Porovnat','Compare'),'Scan','+ TMP','+ BAK',lx('Uzavřít','Dismiss')][i],"xrecover("+j.id+",'"+a+"')",'btn btn-sm',dis,dis?dMsg:'')}).join(' ')]));return}
 if(!v.run){b.textContent=lx('Nejprve spusť Scan se zapnutou historií.','Run Scan with history enabled first.');return}
 xr=v.run.id;const d=v.run.data;
 let s=xrunToolbar(v,d,'xrender(xt)','xnote');
 s+=outcomeHtml(d);
 s+='<h3>SMART · '+xe(v.run.disk)+'</h3>'+xtable(['SMART',lx('Před','Before'),lx('Po','After'),'Δ'],Object.keys(d.before).map(k=>[xe(k),xe(d.before[k]),xe(d.after?.[k]),xe(d.delta?.[k])]));
 s+='<p>'+lx('Zápisy programu v bajtech','Program writes in bytes')+' · '+xe(d.stats?.refreshed_bytes)+' · '+xe(d.program_gib)+' GiB / '+lx('zařízení','device')+' '+xe(d.device_gib)+' GiB · '+lx('bez zlepšení','no gain')+' '+(d.no_gain||0)+'</p><details><summary>BitLocker · I/O</summary><pre>'+xe(d.bitlocker||'—')+'\n'+xe(JSON.stringify(v.live||{},null,2))+'\n'+xe(JSON.stringify(d.io?.slice(-10)))+'</pre></details>';
 s+='<h3>'+lx('Porovnání běhů a disků','Compare runs and disks')+'</h3>'+xtable([lx('Čas','Time'),'SSD','AVG MB/s','°C','Used %','TB'],v.runs.map((r,i)=>[xbtn(xd(r.ts),"xchoose(this.dataset.id)",'xlink').replace('<button','<button data-id="'+xe(r.id)+'"')+' '+xe(r.mode),xe(r.model||r.disk)+'<br>'+xe(r.target),'<meter min="0" max="'+Math.max(1,...v.runs.map(v=>v.avg||0))+'" value="'+(r.avg||0)+'"></meter> '+xn(r.avg),xn(r.temp),xn(r.wear),xe(r.writes)]))
 b.innerHTML=s
 }catch(e){xnote(e)}
}
async function xtrend(id){
 const trend=api12().decline12?await api12().decline12(id):null;
 const a=await window.pywebview.api.lab_trend(id),max=Math.max(1,...a.map(f=>f.avg||0));
 const t=$('xtrend');if(!t)return;
 t.innerHTML=(trend?'<p>'+trend.reference+' → '+trend.current+' MB/s · '+trend.days+' d · Δ '+(-trend.pct)+' % '+(trend.repeated?lx('Opakovaný pokles','Repeated decline'):trend.pct>=30?lx('Zopakuj měření','Repeat Scan'):'')+'</p>':'')+xtable([lx('Čas','Time'),'AVG MB/s','P5','Score',lx('Po','After'),'Status'],a.map(f=>[xd(f.ts),'<meter max="'+max+'" value="'+(f.avg||0)+'"></meter> '+xn(f.avg),xn(f.p5),xn(f.score),xn(f.after),xe(f.status)]));t.scrollIntoView()
}
async function xexport(noteTarget='xnote'){
 const out=(noteTarget==='hmNote'?hmNote:xnote);
 try{out(await window.pywebview.api.lab_export(xr))}catch(e){out(e)}
}
async function xnow(){const r=await window.pywebview.api.lab_tick(true);if(r.ok)$('lab20').close();else xnote(r.error||'Busy')}
async function xfind(){try{xnote('…');const r=await window.pywebview.api.lab_find($('targetInput').value.trim());xnote(JSON.stringify(r,null,2))}catch(e){xnote(e)}}
async function xrecover(id,a){
 const restore=['tmp','bak'].includes(a);
 if(restore&&xo.diagnostic){xnote(lx('Blokováno režimem Jen diagnostika.','Blocked by Diagnostics-only mode.'));return}
 if((restore||a==='dismiss')&&arguments[2]!==true){
 xnote(restore?lx('Vytvořit samostatnou kopii? Může být neúplná.','Create separate copy? It may be incomplete.'):lx('Skrýt záznam bez smazání souborů?','Dismiss entry without deleting files?'));
 $('xfoot').innerHTML=xbtn(lx('Potvrdit','Confirm')+' '+a+' #'+id,"xrecover("+id+",'"+a+"',true)")+xbtn(lx('Zrušit','Cancel'),'xrender(3)');return}
 $('xfoot').innerHTML='';
 try{const r=await window.pywebview.api.lab_recover(id,restore?'restore':a,a);
 if(r.target){$('lab20').close();setMode(false);restoreGames();$('targetInput').value=r.target;highlightActiveDrive();return}
 if(a==='dismiss'||(a==='verify_v2'&&r.ok))await xrender(3);
 xnote(r.error||r.out||(r.copies?JSON.stringify(r.copies,null,2):'OK'))}catch(e){xnote(e)}
}
function help12(){return '<h3>'+lx('Jak číst výsledky','Reading results')+'</h3><p>'+lx(
 'V Heatmapě zvol běh Refresh. Před a Po zobrazují podíl pomalých bajtů ve stejné původní oblasti. Po kontrolním čtení můžeš přepnout zdroj z okamžitého výsledku na přeměření. Zelená v rozdílu znamená zlepšení. Klikni na dlaždici pro soubory nebo na PNG pro obrázek. Při prohlížení Scanu lze porovnat starší Scan shodného svazku a velikosti bloku.',
 'Select a Refresh in Heatmap. Before and After show slow byte shares at the same original locations. After verification, switch between the immediate reading and the recheck. Green in Change means improvement. Click a tile for files or PNG for an image. While viewing a Scan you can compare earlier scans on the same volume with the same block size.')+'</p><p>'+lx(
 'Splněno znamená překročení prahu AVG a případně P5. Zrychleno je zisk přes 5 % pod limitem. Zhoršení značí propad přes 5 % pod limitem. Bez ověření dat zůstane stav neověřený. Plánovač v Rozpočtu navrhuje výběr podle úspory času na GiB. Volitelná pauza při nízkém přínosu se aktivuje nejdříve po třech párech mezi soubory. Nepřidává další soubory.',
 'Recovered meets AVG and, where required, P5. Improved gains over 5% below target. Regressed loses over 5% below target. Insufficient evidence stays unknown. Budget can rank estimated seconds saved per GiB. Optional low-gain pause works between files after at least three measured pairs. It never expands your selection.')+'</p>'+'<h3>12.0 · '+lx('Kalibrace a kontrola','Calibration and verification')+'</h3><p>'+lx(
 'Průvodce využije stabilní měření stejného svazku s blokem 16 MiB po dobu 30 dní. Při změně připojení nebo nestabilním měření platí původní profil. V Pro klikni na doporučený práh pro jeho převzetí. Obojí lze vypnout v SSD Lab. U her zavři klienty a vyber herní režim. Po Refresh zvol Přeměřit obnovené. Původní ID se po V1 může změnit, ověřujeme obsah pomocí SHA-256. Kontrola nemůže potvrdit shodu se servery hry. V mapě je změna podílu pomalých bajtů podle původní polohy v procentních bodech. Šedá znamená bez měření. Klikni na oblast a potom na soubor pro historii.',
 'The wizard reuses a stable 16 MiB Scan of the same volume for 30 days. Link changes or unstable readings retain the drive profile. Pro offers a recommendation. Turn calibration off in SSD Lab. Close clients and use Game mode. After Refresh choose Verify refreshed files. V1 can change file IDs. SHA-256 confirms content against the original, not the game server. Maps show changes in slow bytes by original position in percentage points. Grey is unmeasured. Select a region and click a file for history.')+'</p>'+'<h3>Windows · 12.0</h3><p>'+lx('Na systémovém svazku nabízí Pro kontroly SFC a DISM bez opravy. Bod obnovení je dobrovolný a nechrání osobní soubory. Před obnovou ověř zálohu. Výsledek UNKNOWN znamená neověřeno. Při hlášení ISSUE prověř Windows před obnovou. Samotné opotřebení neblokuje čtení. Pod 30 % vyžaduje zápis další potvrzení, pod 10 % je obnova zablokovaná.','On the system volume Pro offers SFC and DISM without repair. A restore point is optional and does not protect personal files. Verify your backup first. UNKNOWN means unverified. Investigate ISSUE before refresh. Wear alone does not block reading. Refresh requires confirmation below 30% and is blocked below 10%.')+'</p>'+'<div style="white-space:pre-wrap">'+xe(lx("SSD Gentle Refresh 12.0 \u2013 pr\u016fvodce\n\nHern\u00ed re\u017eim: Hry \u2192 P\u0159idat slo\u017eku nebo za\u0161krtni instalace na stejn\u00e9m svazku \u2192 Pou\u017e\u00edt v\u00fdb\u011br. Hern\u00ed Scan spus\u0165 v hlavn\u00edm okn\u011b. Po zm\u011bn\u011b filtr\u016f zopakuj Scan. Obnova pou\u017e\u00edv\u00e1 pouze odpov\u00eddaj\u00edc\u00ed frontu. \u00d7 ukon\u010d\u00ed re\u017eim.\n\nEZ pou\u017e\u00edv\u00e1 aktu\u00e1ln\u00ed generaci a \u0161\u00ed\u0159ku PCIe i pro syst\u00e9mov\u00fd svazek s V4. Scan i Quick Scan rozpoznaj\u00ed disk podle slo\u017eky. Gen1\u20135 \u00d74 maj\u00ed z\u00e1klad 400, 800, 1500, 2500 a 3500 MB/s. U\u017e\u0161\u00ed linky mohou pr\u00e1h sn\u00ed\u017eit. SATA, ATA a USB maj\u00ed 250 MB/s. Bez generace se pou\u017eije 1500 MB/s, bez \u0161\u00ed\u0159ky z\u00e1klad generace. N\u00e1hradn\u00ed pr\u00e1h ov\u011b\u0159 v Pro.\n\nNejd\u0159\u00edv vyber za\u0159\u00edzen\u00ed. Na d\u016fle\u017eit\u00fdch datech m\u011bj aktu\u00e1ln\u00ed z\u00e1lohu. Pokud se objev\u00ed chyby \u010dten\u00ed nebo varov\u00e1n\u00ed SMART, ukon\u010di z\u00e1t\u011b\u017e a dej p\u0159ednost z\u00e1chran\u011b dat. Quick Scan ani \u017e\u00e1dn\u00e1 mapa nepotvrzuj\u00ed bezvadnost cel\u00e9ho SSD.\n\nAutomatick\u00fd profil\nV Pro re\u017eimu klikni na kartu disku. Zna\u010dka \u2713 ukazuje shodu prahu a minima s p\u0159edvolbou. Gen5 pou\u017e\u00edv\u00e1 3 500 MB/s, Gen4 2 500, Gen3 1 500, v\u017edy s minimem 8 MiB. SATA/ATA m\u00e1 250 MB/s a 4 MiB. P\u0159ednost m\u00e1 aktu\u00e1ln\u00ed generace NVMe. Pokud ji syst\u00e9m nehl\u00e1s\u00ed, pou\u017eije se maxim\u00e1ln\u00ed. U nezn\u00e1m\u00e9 generace nebo USB se p\u0159edvolba nenastav\u00ed. Zkontroluj hodnoty ru\u010dn\u011b. Velikost linky \u00d72 \u010di \u00d74 automatika nem\u011bn\u00ed.\nVolba disku nem\u011bn\u00ed metodu V1\u2013V4 ani jej\u00ed ochrany. Ru\u010dn\u00ed hodnoty plat\u00ed do nov\u00e9ho v\u00fdb\u011bru za\u0159\u00edzen\u00ed. Pokud je chce\u0161 zachovat i po restartu, vypni Profil podle generace v Nastaven\u00ed a ulo\u017e. Kliknut\u00ed na samotn\u00fd rychl\u00fd profil st\u00e1le nastavuje i metodu. EZ m\u00e1 samostatn\u00e1 pravidla v\u010detn\u011b V4 pro syst\u00e9m.\n\n1. St\u00e1\u0159\u00ed a soubory\nZapni Historii a mapu, ulo\u017e a spus\u0165 b\u011b\u017en\u00fd Scan. V SSD Lab vyber St\u00e1\u0159\u00ed a soubory a po\u017eadovan\u00fd b\u011bh. Klikni na v\u011bkovou skupinu nebo hledej \u010d\u00e1st cesty. Barva odpov\u00edd\u00e1 pod\u00edlu bajt\u016f v souborech pod prahem AVG. \u0160ed\u00e1 znamen\u00e1 bez m\u011b\u0159en\u00ed. Souhrn pou\u017e\u00edv\u00e1 \u0161est v\u011bkov\u00fdch t\u0159\u00edd a zvl\u00e1\u0161tn\u00ed skupinu pro nezn\u00e1m\u00e9 st\u00e1\u0159\u00ed. AVG vych\u00e1z\u00ed z celkov\u00e9ho objemu a doby \u010dten\u00ed, P5 je pr\u016fm\u011br souborov\u00fdch P5.\nSt\u00e1\u0159\u00ed po\u010d\u00edt\u00e1me od posledn\u00ed zm\u011bny souboru, skute\u010dn\u00fd okam\u017eik z\u00e1pisu do NAND nezn\u00e1me. Posledn\u00ed zn\u00e1m\u00e1 obnova vych\u00e1z\u00ed z historie stejn\u00e9 cesty, velikosti a \u010dasu zm\u011bny. V Nastaven\u00ed m\u016f\u017ee\u0161 zadat minim\u00e1ln\u00ed st\u00e1\u0159\u00ed ve dnech. Nula filtr vyp\u00edn\u00e1. Po zm\u011bn\u011b ulo\u017e a zopakuj Scan. Aktivn\u00ed filtr vy\u017eaduje obnovu z odpov\u00eddaj\u00edc\u00ed fronty. Pouh\u00e9 st\u00e1\u0159\u00ed nevyvol\u00e1 z\u00e1pis.\n\n2. Quick Scan\nV EZ nebo SSD Lab otev\u0159i Quick Scan a vyber 0,25 %, 2 % nebo 10 %. Aplikace projde seznam zp\u016fsobil\u00fdch soubor\u016f od 4 MiB a odebere vzorek z ka\u017ed\u00e9 skupiny st\u00e1\u0159\u00ed a velikosti. Zaokrouhluje nahoru, nejv\u00fd\u0161e 512 soubor\u016f na skupinu. V ka\u017ed\u00e9m p\u0159e\u010dte jeden 4MiB blok. Pokud je pomal\u00fd, zm\u011b\u0159\u00ed jej je\u0161t\u011b dvakr\u00e1t a pou\u017eije medi\u00e1n. Uvid\u00ed\u0161 a\u017e 100 nejpomalej\u0161\u00edch vzork\u016f. Procento zde ozna\u010duje pod\u00edl soubor\u016f ve skupin\u011b. Zobrazen\u00fd objem zahrnuje opakov\u00e1n\u00ed. Quick Scan nevytv\u00e1\u0159\u00ed ani nem\u011bn\u00ed frontu. Pro obnovu spus\u0165 b\u011b\u017en\u00fd Scan.\nPro kontrolu cel\u00e9ho za\u0159\u00edzen\u00ed vyber ko\u0159en jednotky a otev\u0159i Latence a LBA \u2192 Cel\u00fd disk. Vy\u017eaduje spr\u00e1vce. Zvol 0,25 %, 2 %, 10 % nebo Full. Tady jde o pod\u00edl adresn\u00edho prostoru cel\u00e9ho za\u0159\u00edzen\u00ed v\u010detn\u011b ostatn\u00edch odd\u00edl\u016f. Vzorky jsou rovnom\u011brn\u011b rozlo\u017een\u00e9 a zaokrouhlen\u00e9 na sektory. Zkontroluj \u010d\u00edslo disku a kapacitu. Kalibra\u010dn\u00ed a opakovan\u00e1 \u010dten\u00ed se do pokryt\u00ed nepo\u010d\u00edtaj\u00ed. Test neprov\u00e1d\u00ed p\u0159\u00edm\u00fd z\u00e1pis do sektor\u016f.\n\n3. Pokryt\u00ed a pokra\u010dov\u00e1n\u00ed\nV Pokryt\u00ed vyber pr\u016fchod a klikni na jednu z 512 oblast\u00ed. Procento vych\u00e1z\u00ed z po\u010dtu skute\u010dn\u011b zm\u011b\u0159en\u00fdch bajt\u016f. Modr\u00e1 ozna\u010duje \u010d\u00e1ste\u010dn\u00e9 pokryt\u00ed, zelen\u00e1 cel\u00e9, oran\u017eov\u00e1 p\u0159ekro\u010den\u00ed limitu, \u010derven\u00e1 opakovan\u00e9 p\u0159ekro\u010den\u00ed v historii. Barva zachycuje i velikost m\u011b\u0159ic\u00edho bloku a zvolen\u00fd \u010dasov\u00fd limit. Porovn\u00e1vej podobn\u00e9 podm\u00ednky. Kliknut\u00ed uk\u00e1\u017ee rozsah LBA, maximum, datum a po\u010det n\u00e1v\u0161t\u011bv. Mapa je logick\u00e1, polohu v NAND neur\u010duje.\nUkl\u00e1d\u00e1 se posledn\u00edch 30 pr\u016fchod\u016f pro shodn\u00e9 za\u0159\u00edzen\u00ed a rozlo\u017een\u00ed v m\u00edstn\u00ed datab\u00e1zi, i p\u0159i vypnut\u00e9 historii soubor\u016f. P\u0159i \u0159\u00e1dn\u00e9m zastaven\u00ed Full vyber p\u0159eru\u0161en\u00fd z\u00e1znam a Pokra\u010dovat. Po p\u00e1du m\u016f\u017ee b\u00fdt pot\u0159eba zopakovat posledn\u00edch p\u0159ibli\u017en\u011b 10 sekund. P\u0159i chyb\u011b \u010dten\u00ed, zm\u011bn\u011b identity nebo nedostupn\u00e9m identifik\u00e1toru rozlo\u017een\u00ed se pokra\u010dov\u00e1n\u00ed nenab\u00edz\u00ed. Po p\u0159esunu soubor\u016f obnov jejich mapu nov\u00fdm Scanem.\n\n4. P\u0159\u00ed\u010diny zpomalen\u00ed\nV \u010d\u00e1sti St\u00e1\u0159\u00ed a soubory sleduj upozorn\u011bn\u00ed na chyby, teplotu od 65 \u00b0C, soub\u011b\u017enou z\u00e1t\u011b\u017e a zm\u011bny p\u0159i opakov\u00e1n\u00ed. Srovn\u00e1n\u00ed mlad\u00fdch a star\u0161\u00edch t\u0159\u00edd vy\u017eaduje aspo\u0148 t\u0159i soubory v pou\u017eit\u00e9 t\u0159\u00edd\u011b. Zobraz\u00ed se, pokud star\u0161\u00ed t\u0159\u00eddy dosahuj\u00ed m\u00e9n\u011b ne\u017e 65 % rychlosti mlad\u00fdch. Jde o indicie. Pokud v\u0161e zpomalilo, zkontroluj P\u0159ipojen\u00ed. P\u0159i \u0161pi\u010dk\u00e1ch zopakuj Scan po vychladnut\u00ed a v klidu.\n\n5. Rozpo\u010det\nPo Scanu si ve front\u011b vyber kandid\u00e1ty a otev\u0159i Rozpo\u010det. Zadej GiB. \u0158adit lze podle sekund na GiB, nejv\u011bt\u0161\u00ed \u010dasov\u00e9 \u00faspory nebo nejmen\u0161\u00edho z\u00e1pisu. Odhad p\u0159edpokl\u00e1d\u00e1, \u017ee se rychlost dostane na pr\u00e1h dan\u00e9ho souboru. Vynech\u00e1 zanepr\u00e1zdn\u011bn\u00e9 polo\u017eky, mal\u00fd historick\u00fd p\u0159\u00ednos a polo\u017eky bez kladn\u00e9ho odhadu. U selektivn\u00edho re\u017eimu vych\u00e1z\u00ed cena z d\u00e9lek potvrzen\u00fdch rozsah\u016f. Zobrazuje se prvn\u00edch 200 n\u00e1vrh\u016f, celkov\u00fd po\u010det a sou\u010det zahrnuje v\u0161echny.\nPonechat za\u0161krtnut\u00fd jen tento v\u00fdb\u011br uprav\u00ed aktu\u00e1ln\u00ed frontu. Samotn\u00e9 pl\u00e1nov\u00e1n\u00ed obnovu nespust\u00ed. V\u00fdb\u011br je postupn\u00fd od nejlep\u0161\u00ed polo\u017eky, nemus\u00ed b\u00fdt matematicky optim\u00e1ln\u00ed. Samostatn\u00fd limit TBW p\u0159i z\u00e1pisu plat\u00ed d\u00e1l. Odhad z\u00e1pis\u016f programu se m\u016f\u017ee li\u0161it od intern\u00edch z\u00e1pis\u016f NAND.\n\n6. Dlouhodob\u00e9 v\u00fdsledky\nV Pl\u00e1nov\u00e1n\u00ed zapni kontroly po 30, 90 a 180 dnech. Nez\u00e1visle lze zapnout 24 hodin, 7 dn\u00ed a ov\u011b\u0159en\u00ed po restartu. Term\u00edny se p\u0159idaj\u00ed budouc\u00edm obnov\u00e1m s ov\u011b\u0159en\u00fdm SHA-256. Aplikace mus\u00ed b\u011b\u017eet a disk mus\u00ed b\u00fdt p\u0159ipojen. Zpo\u017ed\u011bn\u00fd v\u00fdsledek m\u00e1 skute\u010dn\u00e9 datum m\u011b\u0159en\u00ed. Zm\u011bn\u011bn\u00fd nebo nedostupn\u00fd soubor se nepo\u010d\u00edt\u00e1 jako \u00fasp\u011b\u0161n\u011b ov\u011b\u0159en\u00fd. V\u00fdsledky V1\u2013V4 zobraz\u00ed medi\u00e1ny i konkr\u00e9tn\u00ed z\u00e1znamy. T\u0159i te\u010dky znamenaj\u00ed \u010dek\u00e1n\u00ed a v\u00fdstraha ne\u00fasp\u011b\u0161nou kontrolu.\n\n7. Hry\nV hlavn\u00edm okn\u011b klikni na Hern\u00ed re\u017eim nebo otev\u0159i SSD Lab \u2192 Hry. Za\u0161krtni instalace, p\u0159idej dal\u0161\u00ed slo\u017eky nebo aktu\u00e1ln\u00ed c\u00edl a klikni na Pou\u017e\u00edt v\u00fdb\u011br. Hledaj\u00ed se obvykl\u00e9 cesty Steam, Epic, GOG, Ubisoft, EA a Battle.net. Seznam nemus\u00ed b\u00fdt \u00fapln\u00fd.\nJeden v\u00fdb\u011br mus\u00ed b\u00fdt na stejn\u00e9m svazku. U v\u00edce slo\u017eek se v c\u00edli zobrazuje spole\u010dn\u00e1 cesta. Hern\u00ed Scan i Quick Scan \u010dtou jen vybran\u00e9 v\u011btve. Nad\u0159azen\u00e1 slo\u017eka zahrnuje podslo\u017eky. V\u00fdb\u011br se ukl\u00e1d\u00e1 lok\u00e1ln\u011b. Zav\u0159en\u00edm dialogu bez potvrzen\u00ed zm\u011bny zahod\u00ed\u0161. Tla\u010d\u00edtko \u00d7 v hlavn\u00edm okn\u011b ukon\u010d\u00ed hern\u00ed re\u017eim.\nPro jednu slo\u017eku nebo disk m\u016f\u017ee\u0161 rovnou zapnout Jen archivy. Filtr pracuje podle p\u0159\u00edpony v\u010detn\u011b .bin a .dat. Pro cel\u00fd disk je povinn\u00fd. M\u00edsto syst\u00e9mov\u00e9ho disku vyber adres\u00e1\u0159 hry. Zn\u00e1m\u00e9 cesty ulo\u017een\u00fdch pozic, nastaven\u00ed a mod\u016f se ve v\u00fdchoz\u00edm stavu vynech\u00e1vaj\u00ed. V4 v\u00fdluky zachov\u00e1 v\u017edy. Nestandardn\u00ed cesty zkontroluj ru\u010dn\u011b.\nZav\u0159i hry, klienty a aktualizace. Spus\u0165 Hern\u00ed Scan v hlavn\u00edm okn\u011b. Kontrolu proces\u016f lze vypnout pro m\u011b\u0159en\u00ed. P\u0159ed obnovou je v\u017edy povinn\u00e1 a dostupn\u00e9 \u00fadaje nemus\u00ed b\u00fdt \u00fapln\u00e9. Po zm\u011bn\u011b v\u00fdb\u011bru zopakuj b\u011b\u017en\u00fd Scan. Pro Refresh zkontroluj frontu a zvol Obnovit ze Scanu. Quick Scan tuto frontu nevytvo\u0159\u00ed.\n\n8. Detail souboru\nVe St\u00e1\u0159\u00ed a soubory klikni na soubor. Pruh ukazuje maxima latence podle pozice. Tabulka obsahuje a\u017e 32 nejpomalej\u0161\u00edch blok\u016f s offsetem, rychlost\u00ed, latenc\u00ed a p\u0159\u00edpadn\u011b LBA za\u010d\u00e1tku bloku. P99 se uk\u00e1\u017ee od 100 \u010dten\u00ed. P\u0159i zapnut\u00e9m opakov\u00e1n\u00ed mohou b\u00fdt dostupn\u00e9 hodnoty jednotliv\u00fdch pokus\u016f. Klikni na offset pro t\u0159i nov\u00e1 \u010dten\u00ed. Vy\u017eaduje nezm\u011bn\u011bnou identitu souboru a svazku. Opakov\u00e1n\u00ed neupravuje frontu.\n\n9. P\u0159ipojen\u00ed\nPorovnej sou\u010dasnou a maxim\u00e1ln\u00ed generaci PCIe a \u0161\u00ed\u0159ku linky. Hodnoty poch\u00e1zej\u00ed z \u00fadaj\u016f Windows. Uvid\u00ed\u0161 dostupn\u00fd model, revizi firmwaru, typ sb\u011brnice, sektor, cluster, podporu TRIM a v\u00fdstup BitLockeru. Most USB a ovlada\u010de mohou n\u011bkter\u00e9 \u00fadaje skr\u00fdt. Nezn\u00e1m\u00e1 hodnota neznamen\u00e1 chybu. Stav TRIM nepotvrzuje proveden\u00ed posledn\u00edho p\u0159\u00edkazu.\n\n10. V\u00fdsledky V1\u2013V4 a \u010das\nVyber svazek a otev\u0159i V\u00fdsledky V1\u2013V4. Porovn\u00e1n\u00ed vyu\u017e\u00edv\u00e1 \u00fasp\u011b\u0161n\u00e9 skute\u010dn\u00e9 obnovy od 10.2 s ov\u011b\u0159en\u00edm SHA a m\u011b\u0159en\u00edm p\u0159ed i po. Pro f\u00e9rov\u011bj\u0161\u00ed srovn\u00e1n\u00ed pou\u017eij r\u016fzn\u00e9 podobn\u00e9 soubory p\u0159i stejn\u00e9 z\u00e1t\u011b\u017ei. Experiment\u00e1ln\u00ed tabulka bere posledn\u00ed obnovu ka\u017ed\u00e9 cesty, stejn\u00fd blok, t\u0159\u00eddu velikosti a p\u00e1smo p\u016fvodn\u00ed rychlosti po 250 MB/s. V r\u00e1mci skupiny vezme shodn\u00fd po\u010det z\u00e1znam\u016f pro dostupn\u00e9 metody. Nep\u0159episuje soubory pro \u00fa\u010dely benchmarku. V4 m\u00e1 st\u00e1le vlastn\u00ed povinn\u00e9 kontroly.\n\u010cas v sekund\u00e1ch odhadujeme jako sou\u010det velikost\u00ed v desetinn\u00fdch MB d\u011blen\u00fdch p\u0159\u00edslu\u0161nou rychlost\u00ed MB/s. Rozd\u00edl p\u0159ed a po odpov\u00edd\u00e1 jednomu sekven\u010dn\u00edmu \u010dten\u00ed. Z\u00e1porn\u00e1 \u00faspora znamen\u00e1 zpomalen\u00ed. V\u00fdsledek mohou ovlivnit cache a rozd\u00edly v datech. Re\u00e1ln\u00fd \u010das na\u010d\u00edt\u00e1n\u00ed hry z\u00e1vis\u00ed tak\u00e9 na CPU a dekompresi.\n","SSD Gentle Refresh 12.0 \u2013 user guide\n\nGame mode: Games \u2192 Add folder or check installations on one volume \u2192 Apply selection. Start Game Scan from the main window. Rescan after filter changes. Refresh requires the matching queue. \u00d7 exits game mode.\n\nThe wizard uses active PCIe generation and width even on the V4 system volume. Scan and Quick Scan resolve folders to volumes. Gen1\u20135 \u00d74 thresholds are 400, 800, 1500, 2500 and 3500 MB/s. Narrow links may lower them. SATA, ATA and USB use 250 MB/s. Missing generation uses 1500 MB/s, missing width uses the generation default. Review fallback values in Pro.\n\nBack up important data first. Stop testing a drive with read errors or critical SMART warnings and prioritize data recovery. Neither a sample nor a completed scan proves that an SSD is healthy.\n\nAutomatic profile\nSelect a drive card in Pro. The check mark shows a matching speed threshold and minimum file size. Gen5 uses 3500 MB/s, Gen4 2500, Gen3 1500, each with 8 MiB minimum. SATA/ATA uses 250 MB/s and 4 MiB. Current NVMe generation takes precedence over the maximum. Unknown generations and USB leave settings unchanged. Check the threshold manually for a narrower link or USB bridge.\nDrive selection preserves the method and safeguards. Manual edits stay until another drive selection. Disable Profile by generation in Settings and save to keep manual settings across restarts. Clicking an actual preset still changes the method. The wizard uses its own defaults, including V4 for Windows.\n\n1. Age and files\nEnable History and map, save and run a regular Scan. Open Age and files in SSD Lab, choose a run and click a bucket or search by path. Colour represents the share of bytes in files below their AVG threshold. Grey means unmeasured. AVG divides total bytes by estimated read time. P5 is the average file P5.\nAge uses modification time. It cannot date physical NAND writes. Last known refresh matches path, size and timestamp. Set a minimum age in days under Settings, save and rescan. Zero disables the filter. With filtering enabled, Refresh requires a matching queue. Age alone never triggers writes.\n\n2. Quick Scan\nOpen Quick Scan in EZ or SSD Lab. Choose 0.25%, 2% or 10%. The sampler enumerates eligible files of 4 MiB or more. It samples each age and size class, rounding up to at most 512 files per class. It reads a 4 MiB block per sampled file and repeats slow reads twice, using the median. Up to 100 slowest samples are displayed. Percentages refer to file counts. Byte totals include rereads. A regular Scan is required to build a refresh queue.\nFor device sampling, choose a drive root and open Latency and LBA \u2192 Whole disk as administrator. Select 0.25%, 2%, 10% or Full. Confirm the disk number and size. The percentage now applies to the whole device, including other partitions. Samples are evenly distributed and sector aligned. Calibration and retries do not increase coverage. This test never writes raw sectors.\n\n3. Coverage and resume\nChoose a pass under Coverage. Each of the 512 cells tracks measured bytes. Blue indicates partial coverage, green complete, orange a latency over the limit and red repeated exceedances in the retained history. Click a cell for LBAs, peak latency, last time and visit count. Compare like block sizes and time limits. LBAs do not show physical NAND placement.\nThe local database retains 30 passes per device and layout, independently of file history. After stopping a Full read, select that pass and Resume. A crash may require rereading about ten seconds of work. Resume requires matching device and layout information and is unavailable for read errors. Rescan files after moves to rebuild file mappings.\n\n4. Interpreting slowdowns\nAge and files flags I/O or health problems, temperatures of at least 65 \u00b0C, concurrent load, transient and persistent slow reads. For age comparisons we require three files per included bucket. The age hint appears when older buckets achieve less than 65% of the speed of younger ones. These are clues. Recheck under low load after cooling. If everything is slower, check Connection.\n\n5. Budget\nSelect files in the queue, open Budget and set GiB. Rank by seconds saved per GiB, largest time saving or smallest write. Savings assume reaching each file's AVG threshold. Busy files, repeated low gains and non-positive estimates are omitted. Selective mode uses confirmed ranges to estimate cost. Only the first 200 suggestions are displayed. Totals and selection include all proposals.\nKeep only these files selected changes the queue without starting Refresh. The greedy plan is approximate. The separate write cap still applies. Logical write volume differs from physical NAND activity.\n\n6. Long-term results\nEnable checks after 30, 90 and 180 days in Schedule. Checks after 24 hours, seven days and reboot remain separate. Only future SHA-verified refreshes are scheduled. The app must be running with the drive connected. Results use actual measurement dates. Changed or unavailable files do not count as successful checks. Results V1\u2013V4 lists medians and individual records. Dots indicate pending work and a warning indicates a failed check.\n\n7. Games\nOpen Game mode or SSD Lab \u2192 Games. Check detected installations, add folders or the current target, then Apply selection. Detection looks for Steam, Epic, GOG, Ubisoft, EA and Battle.net. Some locations may require manual selection.\nChoose folders on one volume. The target shows their common path. Game Scan and Quick Scan only visit selected trees. Parents include nested folders. Your selection is saved locally. Close the dialog without applying to discard changes. \u00d7 exits game mode.\nFor one folder or drive enable Archives only on the main screen. This extension filter includes .bin and .dat and is mandatory for whole drives. Choose a game folder instead of an entire system volume. Known saves, settings and mods are excluded by default and always in V4. Review custom locations manually.\nClose games, launchers and updates. Start Game Scan from the main window. Process checks are optional for scans and mandatory for refresh. Detection is best effort. Rescan after changes and review the queue before refreshing. Quick Scan does not create a queue.\n\n8. File explorer\nClick a file under Age and files. The strip shows peak latency by position. Up to 32 slowest blocks include offset, throughput, latency, starting LBA when available and captured retry speeds. P99 requires 100 reads. Click an offset for three new reads. File and volume identity must still match. This does not change the queue.\n\n9. Connection\nCompare active and maximum PCIe generation and width. Windows may expose model, firmware revision, bus, sector and cluster sizes, device TRIM support and BitLocker status. Drivers and USB bridges can hide information. Missing values are inconclusive. Device support does not prove a specific TRIM ran.\n\n10. Comparing methods and estimating time\nSelect a volume and open Results V1\u2013V4. The comparison uses successful SHA-verified refreshes from 10.2 onward with measured before and after speeds. Compare different similar files under similar load. Experimental groups take the latest refresh per path, using the same read block size, file size class and 250 MB/s starting speed band. Equal sample counts are used across represented methods in a group. No benchmark writes are performed. V4 still requires its protected workflow.\nThe estimated time is the sum of each file's decimal MB divided by its measured MB/s. Savings compare one sequential read before and after. Negative values mean slower reads. Caching, CPU and decompression can affect actual game loading times.\n"))+'</div>'}
function xhelp(){
 return [['safe','v4 System Safe',lx('Nyní přímo v hlavním seznamu Metoda obnovy jako v4 System Safe. Pro systémový disk: jen Move, povinné SHA-256, SMART, teplota, Anti-jitter a systémové výluky.','Now directly in the main Refresh method dropdown as v4 System Safe. For OS drives: Move only, mandatory SHA-256, SMART, temperature, Anti-jitter and system exclusions.')],...xfields(),...xplans(),['','Scan → Refresh',lx('Zálohuj. Ulož volby, vypni Full Refresh a spusť Scan. Pro System Safe a Selective použij jeho dokončenou frontu na témže místním NTFS se stejnou velikostí bloku. Přepínače mají přednost před hlavním panelem. Při chybějícím SMART se chráněný zápis zablokuje.','Back up first. Save settings, turn off Full Refresh and run Scan. Protected modes require its complete queue on the same local NTFS with identical block size. Switches override main settings. Missing SMART blocks protected writes.')],
 ['','Score · 0–100',lx('Vyšší skóre značí větší zpomalení. Zohledňuje AVG, P5, nejhorší blok, podíl pomalých bloků, historii, teplotu, zátěž a opakování. O zápisu rozhodují prahy. Velikostní hranice jsou 16, 64, 256 a 1024 MiB.','Higher scores mean more slowdown. Uses AVG, P5, worst block, slow fraction, history, temperature, load and retest. Thresholds control writes. Size boundaries are 16, 64, 256 and 1024 MiB.')],
 ['','NTFS',lx('Mapa ukazuje logické clustery při měření. Přesun nezaručuje konkrétní umístění v NAND. Selektivní režim čte SHA celého souboru a přesouvá jen opakovaně pomalé rozsahy.','Map shows logical clusters at scan time. Placement in NAND is unknown. Selective mode hashes the entire file and moves only repeatedly slow ranges.')],
 ['','MB/s · I/O',lx('Orientační limit mezi bloky. Nula vypne omezení. Čítače a SMART zahrnují i jiné procesy. ⚠ označuje nulové či záporné zlepšení.','Approximate limit between blocks. Zero disables it. Counters and SMART include other processes. ⚠ indicates no improvement.')]].map(([k,t,d])=>'<h3>'+t+'</h3>'+d).join('')
}
$("modalBg").addEventListener("click", ev => { if (ev.target === $("modalBg")) closeModal(false); });
$("modalInput").addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); closeModal(true); } });
document.addEventListener("keydown", ev => { hideDriveTip(); if (ev.key === "Escape" && $("modalBg").classList.contains("open")) closeModal(false); });
// Pro layout. Keep the original inputs and event handlers as the single source of settings.
const folds11=[
 ['measure','Parametry měření','Measurement',[]],
 ['refresh','Nastavení obnovy','Refresh options',['Full','VerifySha','Fallback','AutoTrim']],
 ['protect','Bezpečnost a ochrana','Safeguards',['Smart','Thermal','Mapping']],
 ['exclude','Výluky souborů','Exclusions',['System','OneDrive','Exclude']],
 ['extra','Pokročilé nastavení','Advanced',['AvgOnly','Jitter','IgnoreLog','Contiguous','RetryLocked']]
];
let layoutTimer11,ready11=false;
async function updateNow11(){
 if($('lab20').open)return;
 $('lab20').showModal();
 await xrender(5);
 if($('lab20').open && xt===5)await checkRelease();
}

function defaults113(){return {before:true,after:true,deep:false,point:false,winre:true}}
function choices113(node,p,admin){
 const checks=[
 ['before','SFC a DISM před obnovou','SFC and DISM before'],
 ['after','SFC a DISM po obnově','SFC and DISM afterwards'],
 ['deep','Podrobný DISM /ScanHealth','In-depth DISM /ScanHealth'],
 ['winre','Ověřit prostředí WinRE','Check Windows RE'],
 ['point','Vytvořit bod obnovení (volitelné)','Create restore point (optional)']];
 for(const [key,cs,en] of checks){
  const label=document.createElement('label'),input=document.createElement('input');
  label.style.cssText='display:block;margin:4px 0;cursor:pointer';input.type='checkbox';input.dataset.wkey=key;
  input.disabled=!admin||state.running;input.checked=admin&&p[key];
  input.onchange=()=>p[key]=input.checked;label.append(input,' '+lx(cs,en));node.append(label)
 }
}
function schedule113(){
 clearTimeout(state.winTimer113);
 const path=$('targetInput').value.trim();
 if(state.winPath113!==path){state.winVolume113=null;state.winPath113=path;state.winInfo113=null;render113()}
 if(!path||state.running)return;
 state.winTimer113=setTimeout(async()=>{
  try{
   const v=await window.pywebview.api.ez_volume(path);
   if(path===$('targetInput').value.trim()){state.winVolume113=v;render113()}
  }catch{}
 },320)
}
function winText113(r){
 const unk=lx('nezjištěno','unknown');
 if(r.error)return r.error;
 if(r.SFC)return 'SFC · '+r.SFC+'\nDISM · '+(r['DISM /ScanHealth']||r['DISM /CheckHealth'])+'\nWinRE · '+r.WinRE+'\n'+lx('ISSUE = nález, UNKNOWN = neověřeno, RESTART = restart. Žádné automatické opravy.','ISSUE = problem, UNKNOWN = unverified, RESTART = restart required. No automatic repairs.');
 const date=(r.last||'').replace(/^(\d{4})(\d\d)(\d\d)(\d\d)(\d\d).*$/,'$1-$2-$3 $4:$5');
 return [lx('Ochrana systému','System Protection')+' · '+(r.policy||r.disabled?lx('zásada nebo vypnutá VSS','policy or disabled VSS'):lx('ověř v nastavení','verify in settings')),
 lx('Poslední bod','Latest point')+' · '+(date?'#'+r.id+' · '+date:r.points===0?lx('žádný','none'):unk),
 'VSS · '+(r.vss==null?unk:r.vss+' / '+(r.max??'—')+' GiB'),
 lx('Volno pro VSS','VSS volume free')+' · '+(r.storageFree==null?unk:r.storageFree+' GiB'),
 lx('Volno na OS','OS free')+' · '+(r.free==null?unk:r.free+' GiB'),
 'WinRE · '+(r.WinRE||unk)].join('\n')
}
async function winAction113(mode){
 if(state.running||state.winBusy113)return;
 if(mode==='restore'&&!await openModal(lx('Obnovení systému','System Restore'),lx('Otevře se průvodce Windows. Obnovení se samo nespustí.','Open the Windows wizard. No automatic restore.'),lx('Otevřít','Open'),false))return;
 state.winBusy113=true;state.winInfo113=lx('Probíhá kontrola Windows. Vyčkej na dokončení.','Checking Windows. Wait for completion.');render113();
 try{
  const result=await window.pywebview.api.windows_check(mode,!!state.wp113?.deep);
  state.winInfo113=result.opened?lx('Otevřeno ve Windows.','Opened in Windows.'):winText113(result);
 }catch(e){state.winInfo113=String(e)}
 finally{state.winBusy113=false;render113()}
}
function render113(){
 const panel=$('winPanel113');if(!panel)return;
 const visible=!!state.winVolume113?.system&&state.uiMode!=='ez';
 panel.hidden=!visible;panel.style.display=visible?'':'none';
 if(!visible)return;
 const admin=!!state.lastInitInfo?.admin;
 const key=[state.lang,state.running,admin,!!xo.diagnostic,state.winBusy113,state.winInfo113].join('|');
 if(panel.dataset.key===key&&state.wp113)return;
 panel.dataset.key=key;
 panel.querySelector('summary span').textContent=lx('Ochrana systému Windows','Windows protection');
 const b=$('winBody113');b.replaceChildren();
 choices113(b,state.wp113??=defaults113(),admin);
 const info=document.createElement('div');info.style.whiteSpace='pre-line';info.style.color='var(--text)';
 info.textContent=state.winInfo113||(admin?lx('Kontroly bez opravy. Bod nenahrazuje zálohu.','Checks only. A point cannot replace a backup.'):lx('Vyžaduje správce.','Administrator required.'));b.append(info);
 for(const [id,cs,en] of [['info','Stav ochrany a VSS','Protection and VSS'],['check','Ověřit integritu','Verify integrity'],['properties','Nastavení ochrany','Protection settings'],['restore','Průvodce obnovením','Restore wizard']]){
  const el=document.createElement('button');el.className='btn btn-sm';el.style.margin='4px 4px 0 0';el.textContent=lx(cs,en);
  el.disabled=state.running||!admin||!!state.winBusy113||(xo.diagnostic&&['restore','properties'].includes(id));
  el.onclick=()=>winAction113(id);b.append(el)
 }
}
async function prepare113(cfg,target){
 let v;
 try{v=await window.pywebview.api.protection_target(target)}
 catch(e){showToast(String(e),'err');return false}
 if(v.critical){showToast(lx('SMART hlásí závadu. Nejdřív zálohuj data.','SMART fault. Back up first.'),'err');return false}
 if(v.health!=null&&v.health<10){showToast(lx('Zbývá méně než 10 % životnosti. Obnova zablokována.','Below 10% remaining life. Refresh blocked.'),'err');return false}
 if(v.health!=null&&v.health<30){
   cfg.wearConfirmed=await openModal('SMART · '+v.health+' %',lx('Vysoké opotřebení. Mám ověřenou zálohu a přijímám riziko dalších zápisů.','High wear. I have a verified backup and accept further writes.'),lx('Potvrdit riziko','Accept risk'),true);
   if(!cfg.wearConfirmed)return false
 }else if(v.health!=null&&v.health<70)showToast('SMART · '+v.health+' % · '+lx('Ověř zálohu','Check your backup'),'warn');
 if(v.error||!v.guid){
   return await openModal('Windows',lx('Nelze určit systémový svazek. Pokračovat bez kontrol Windows?','Cannot identify the system volume. Continue without Windows checks?'),lx('Pokračovat','Continue'),true)
 }
 cfg.windows113={system:v.system,guid:v.guid};
 if(!v.system)return true;
 const opts=v.admin?{...(state.uiMode==='ez'?defaults113():state.wp113||defaults113())}:{before:false,after:false,winre:false,point:false,deep:false};
 return new Promise(resolve=>{
  const d=document.createElement('dialog');d.id='protection113';
  d.style.cssText='width:min(485px,91vw);max-height:90vh;overflow:auto;background:#141d2c;color:#ecf4ff;border:1px solid #426486;border-radius:14px;padding:22px;font:14px/1.5 Segoe UI';
  d.innerHTML='<b style="color:#58c6ff;font-size:18px">'+lx('Ochrana systému Windows','Windows protection')+'</b><p style="overflow-wrap:anywhere">'+xe(target)+'</p>';
  choices113(d,opts,!!v.admin);
  const msg=document.createElement('p');msg.style.color='#ffca73';
  msg.textContent=(v.admin?lx('Kontroly mohou trvat desítky minut. SFC a DISM nic neopravují. Neověřený výsledek před obnovou zastaví zápis. ','Checks can take many minutes. SFC and DISM do not repair files. Unverified pre-checks block refresh. '):lx('Kontroly a vytvoření bodu vyžadují správce. ','Checks and restore point creation require administrator rights. '))+lx('Bod obnovení je dobrovolný. Osobní soubory nechrání. Ověř zálohu a u šifrovaného disku dostupnost klíče BitLocker.','A restore point is optional. It does not cover personal files. Verify your backup and have your BitLocker recovery key available if encrypted.');
  d.append(msg);
  for(const [key,cs,en] of [['cancel','Zrušit','Cancel'],['ok','Pokračovat k potvrzení','Continue to review']]){
   const b=document.createElement('button');b.className='btn';b.style.marginRight='8px';b.textContent=lx(cs,en);b.onclick=()=>d.close(key);d.append(b)
  }
  d.onclose=()=>{d.remove();Object.assign(cfg.windows113,opts);resolve(d.returnValue==='ok')};document.body.append(d);d.showModal()
 })
}


function full4Active(){return state.uiMode!=='ez'&&$('methodSelect').value==='safe'&&!!$('full4')?.checked}
function syncScope4(){
 if($('cal12'))$('cal12').hidden=full4Active();
 if(!$('scope4'))return;
 const safe=state.uiMode!=='ez'&&$('methodSelect').value==='safe';
 if(!safe)$('slow4').checked=true;
 const full=full4Active();
 $('btnStart').classList.toggle('full4wide',full);
 $('scope4').hidden=!safe;
 $('extra4').hidden=!full;
 $('scopeTitle4').textContent=lx('Rozsah obnovy V4','V4 refresh scope');
 $('slowLabel4').textContent=lx('Selektivní · pouze pomalé soubory','Selective · slow files only');
 $('fullLabel4').textContent=lx('Kompletní · všechny způsobilé soubory','Full · all eligible files');
 $('measureLabel4').textContent=lx('Měřit rychlost i při Full Refresh','Measure speed during Full Refresh');
 $('risk4').textContent=lx('Více zápisů. Platí minimum velikosti, výluky a historie. SHA-256 zůstává povinné.','More writes. Minimum size, exclusions and history apply. SHA-256 remains mandatory.');
 for(const id of ['slow4','full4','measure4'])$(id).disabled=state.running;
 for(const id of ['thresholdInput','btnProbeThresh'])$(id).disabled=state.running||full;
 $('p5Preview').hidden=full;
 $('thresholdInput').closest('div').style.opacity=full?'.45':'';
 if(safe)$('chkJitter').checked=!full;
 if(full){
  $('methodNotice').textContent=lx('Nejprve analyzuj. Zápis vyžaduje potvrzení.','Analyze first. Writes require confirmation.');
  $('btnStart').textContent=state.applyMode?lx('▶ Zkontrolovat V4 Full','▶ Review V4 Full'):lx('▶ Analyzovat kompletní obnovu','▶ Analyze full refresh');
 }
}
function review4(q,p,cfg,warning=''){
 return new Promise(resolve=>{
 const d=document.createElement('dialog');d.id='reviewFull4';
 d.style.cssText='width:min(540px,90vw);border-radius:14px;border:1px solid #426486;padding:22px;background:#141d2c;color:#ecf4ff;font:14px/1.5 Segoe UI;max-height:90vh;overflow:auto';
 const a=p?.analysis||q.analysis4||{},g=n=>n==null?'—':(n/2**30).toFixed(3)+' GiB';
 const row=(k,v)=>'<div style="display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid #29384e;padding:5px 0"><span>'+xe(k)+'</span><b>'+xe(String(v))+'</b></div>';
 const blocked=p&&(p.over||p.tasks.length);
 d.innerHTML='<b style="color:#58c6ff;font-size:18px">V4 Full · '+(p?lx('Potvrzení obnovy','Confirm refresh'):lx('Výsledek analýzy','Analysis results'))+'</b>'+
 '<div style="overflow-wrap:anywhere;margin:7px 0">'+xe(q.target)+'</div>'+
 row(lx('Obsazeno na svazku','Used on volume'),g(a.used_snapshot_bytes||null))+
 row(lx('Ve frontě','Queued'),q.count+' · '+g(q.total_bytes))+
 row(lx('Vybráno','Selected'),(p?.count??q.selected_count??q.count)+' · '+g(q.selected_bytes??q.total_bytes))+
 row(lx('Zamčené při čtení','Locked on read'),g(a.skip_locked_bytes||0))+
 row(lx('Pod minimem','Below minimum'),g(a.skip_small_bytes||0))+
 row(lx('Systémové a vyhrazené položky','System and reserved items'),(a.skip_reserved_items||0)+(a.skip_system_items||0))+
 row(lx('Filtry a výluky','Filters and exclusions'),g(a.skip_filter_bytes||0))+
 (p?row(lx('Odhad přesunu / limit','Estimated move / limit'),g(p.estimate)+' / '+p.limit+' GiB')+
 row('Disk '+p.disk+' · NTFS · Admin ✓','SMART ✓ · '+p.temp+' °C / 70 °C')+
 row(lx('Údržba Windows','Windows maintenance'),p.tasks.join(', ')||lx('Nezjištěna','None detected')):'')+
 '<p>'+lx('Velikosti jsou uvedeny jen u známých souborů. Fronta nepokrývá celý svazek.','Sizes cover known files only. The queue does not cover the entire volume.')+'</p>'+
 '<div style="white-space:pre-line;color:#ffca73">'+xe(warning)+(blocked?lx(' Start blokován. Zkontroluj limit a údržbu.',' Start blocked. Check budget and maintenance.'):p?lx('Přesunou se i rychlé soubory. Vyšší objem zápisů.','Includes fast files. Increased writes.'):lx('Zatím se nic nepřesunulo.','No files have been moved.'))+'</div>'+
 (p?'<p><label><input type="checkbox" id="backup4"> '+lx('Mám aktuální zálohu důležitých dat.','I have a current backup of important data.')+'</label></p>':'');
 const bar=document.createElement('div');bar.style.cssText='display:flex;flex-wrap:wrap;gap:8px;margin-top:16px';
 function add(label,id){const el=document.createElement('button');el.className='btn';el.textContent=label;el.onclick=()=>d.close(id);bar.append(el);return el}
 add(lx('Zrušit','Cancel'),'cancel');add(lx('Zobrazit soubory','View files'),'files');add(lx('Upravit limit','Edit limit'),'limit');
 const go=add(p?lx('Spustit V4 Full','Start V4 Full'):lx('Přejít na Refresh','Go to Refresh'),'ok');
 go.style.background='#186aa3';go.disabled=!!p;
 if(p)d.querySelector('#backup4').onchange=e=>go.disabled=!!blocked||!e.target.checked;
 d.append(bar);document.body.append(d);
 d.onclose=()=>{
  const action=d.returnValue;d.remove();
  if(action==='files')switchTab('queue');
  if(action==='limit'){$('foldmeasure').open=true;$('maxWriteInput').focus();$('maxWriteInput').select()}
  if(action==='ok'&&!p)setMode(true);
  resolve(action==='ok'&&!go.disabled);
 };d.showModal();
 });
}
function build11(){
 $('methodNotice').insertAdjacentHTML('beforebegin','<div id="methodCard"><button class="mini-link" id="learn11" onclick="methodHelp11()"></button><b id="methodName"></b><div id="methodDesc"></div></div>');
 $('methodCard').append($('methodNotice'));
 $('methodCard').insertAdjacentHTML('afterend',`<div id="scope4" hidden style="background:var(--surface-2);color:var(--text);border:1px solid var(--border-strong);padding:8px;border-radius:7px;line-height:1.55;font-size:12px">
 <b id="scopeTitle4"></b>
 <label style="display:block"><input type="radio" name="scope4" id="slow4" checked> <span id="slowLabel4"></span></label>
 <label style="display:block"><input type="radio" name="scope4" id="full4"> <span id="fullLabel4"></span></label>
 <div id="extra4"><label><input id="measure4" type="checkbox" checked> <span id="measureLabel4"></span></label>
 <div id="risk4" style="color:var(--scope-warning,#ffca73)"></div></div></div>`);
 $('scope4').onchange=()=>{syncMethodLocks();updateStartButton()};
 $('customProfBar').insertAdjacentHTML('afterend','<div class="adv-only" id="profile11"></div><div class="adv-only" id="cal12"></div>');
 const old=['secWhat','secFilters'].map(k=>document.querySelector('[data-i18n="'+k+'"]').parentElement.parentElement);
 for(const [id,cs,en,keys] of folds11){
  const fold=document.createElement('details');fold.id='fold'+id;fold.className='adv-only fold11';
  fold.innerHTML='<summary><span></span><output></output></summary><div class="toggles"></div>';
  $('hintBox').before(fold);
  const items=fold.lastChild;
  if(id==='measure')items.append(document.querySelector('.num-grid'));
  for(const key of keys)items.append($('chk'+key).closest('.toggle-row'));
  if(id==='exclude')items.append($('groupDetails'));
  fold.ontoggle=()=>save11();
 }
 $('foldmeasure').insertAdjacentHTML('afterend','<details class="adv-only fold11" id="winPanel113" hidden><summary><span>Windows</span></summary><div style="font-size:12px;padding:7px;line-height:1.55;overflow-wrap:anywhere" id="winBody113"></div></details>');
 for(const el of old)el.remove();
 $('groupDetails').ontoggle=()=>save11();
 document.querySelector('.sidebar-scroll').addEventListener('change',options11);
 }
function save11(){
 if(!ready11)return;
 clearTimeout(layoutTimer11);
 layoutTimer11=setTimeout(()=>{
  const api=window.pywebview?.api;
  if(!api?.save_layout)return;
  const open=folds11.filter(([k])=>$('fold'+k).open).map(([k])=>k);
  if($('groupDetails').open)open.push('groups');
  api.save_layout(open).catch(e=>showToast(String(e),'err'))
 },220)
}
function restore11(value){
 const open=Array.isArray(value?.open)?value.open:['measure'];
 for(const [id] of folds11)$('fold'+id).open=open.includes(id);
 $('groupDetails').open=open.includes('groups');
 ready11=true
}
function method11(m){
 return {
 replace:['V1 · '+lx('Bezpečný přepis','Verified copy'),lx('Hry a data. Kopie, záloha a kontrola SHA-256. Vyžaduje právo zápisu.','Games and data. Copy, backup and SHA-256 verification. Write access required.')],
 hybrid:['V2 · Hybrid',lx('Kopie pro běžná data, NTFS Move pro systém a pevné odkazy. Přesun vyžaduje správce.','Copy for regular data, NTFS Move for system files and hard links. Moves require admin.')],
 move:['V3 · NTFS Move',lx('Přesun clusterů na NTFS. Vyžaduje správce.','Relocate clusters on NTFS. Requires admin.')],
 safe:['V4 · System Safe',lx('Systémový disk. NTFS Move, SHA-256 a SMART. Vyžaduje správce.','System drive. NTFS Move, SHA-256 and SMART. Requires admin.')]
 }[m]
}
function effective11(){return xo.selective&&!isSafeMethod()?'move':$('methodSelect').value}
function methodHelp11(){
 const m=effective11(),[name,desc]=method11(m);
 if(m==='safe')return openModal(name,desc+'\n\n'+lx(
 'Selektivní obnova vybírá pomalé soubory podle AVG a P5. Kompletní obnova zahrne i rychlé soubory. Platí minimální velikost, filtry, historie a výluky. V SSD Lab vypni výběr bloků.\n\nV režimu Scan spusť analýzu. Ve Frontě ověř výběr. Přepni na Refresh, zkontroluj limit zápisů a potvrď zálohu. I při vypnutém měření se soubory čtou kvůli SHA-256. Volba Scan všech souborů frontu nevytvoří.',
 'Selective uses AVG and P5. Full includes fast files. Minimum size, filters, history and exclusions still apply. Disable selective blocks in SSD Lab.\n\nAnalyze in Scan mode, check the Queue and switch to Refresh. Review the budget and confirm your backup. SHA-256 still requires reads with measurement off. Scan all files does not create a queue.'));
 openModal(name,desc+'\n\n'+$('methodNotice').textContent+'\n\n'+t('hintMethod')+'\n\n'+lx('Pro V4 vyber metodu už před Scanem. Přepnutí metody nastaví její výchozí volby. Podrobnosti jsou v Nápovědě.','Choose V4 before scanning. Selecting a method restores its defaults. See Help for details.'))
}
function options11(){
 const m=effective11(),write=state.applyMode,move=m!=='replace';
 document.body.classList.toggle('writing11',!!write);
 const [name,desc]=method11(m);
 $('methodName').textContent=name;$('methodDesc').textContent=desc;
 $('learn11').textContent=lx('Jak funguje?','How it works');
 for(const [k,cs,en,keys] of folds11){
  const fold=$('fold'+k);
  fold.querySelector('summary span').textContent=lx(cs,en);
  let on=0,total=0;
  for(const key of keys){
   const el=$('chk'+key),row=el.closest('.toggle-row');
   const visible=({Full:m!=='safe'&&(write||el.checked),AutoTrim:write,Fallback:write&&m==='hybrid',Mapping:write&&move,VerifySha:write&&move,Contiguous:write&&move,RetryLocked:write&&move})[key]??true;
   row.classList.toggle('pro-hidden',!visible);
   row.classList.toggle('lock11',el.disabled&&!state.running);
   if(visible){total++;if(el.checked)on++}
  }
  fold.classList.toggle('pro-hidden',keys.length>0&&total===0);
  fold.querySelector('output').textContent=k==='exclude'?exclusionInputs().filter(el=>el.checked).length+'/7 '+lx('skupin','groups'):total?on+'/'+total:'';
 }
 $('foldrefresh').querySelector('summary span').textContent=$('chkFull').checked?'Full Refresh · '+lx('bez měření','no measurements'):lx('Nastavení obnovy','Refresh options');
 $('foldrefresh').classList.toggle('warn11',$('chkFull').checked);
 $('foldmeasure').querySelector('summary span').textContent=lx('Měření a limit zápisů','Measurement and write limit');
 syncScope4();render113();
}
build11();
if (window.pywebview && window.pywebview.api) initApp();
window.addEventListener("pywebviewready", initApp);
</script>
</body>
</html>
"""


def main() -> None:
    if os.name != "nt":
        print("Tento program je určen výhradně pro Windows. / This program runs on Windows only.")
        sys.exit(1)

    try:
        kernel32.SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOOPENFILEERRORBOX)
    except Exception:
        pass

    wv2_dir = ""
    for _base in (tempfile.gettempdir(), os.environ.get("LOCALAPPDATA") or ""):
        if not _base:
            continue
        try:
            cand = os.path.join(_base, "SSDGentleRefresh_WebView2_v919", f"pid_{os.getpid()}")
            os.makedirs(cand, exist_ok=True)
            wv2_dir = cand
            break
        except OSError:
            continue
    if not wv2_dir:
        try:
            wv2_dir = tempfile.mkdtemp(prefix="SSDGentleRefresh_wv2_")
        except OSError:
            wv2_dir = ""

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SSDGentleRefresh.v13.0.1")
    except Exception:
        pass

    try:
        import webview
    except ImportError:
        print("Chybí knihovna pywebview! / Missing pywebview! Install: pip install pywebview")
        sys.exit(1)

    api = RefreshBackendAPI()
    checking=len(sys.argv)==3 and sys.argv[1] in ('--sgr-restart','--sgr-probe')
    probe=checking and sys.argv[1]=='--sgr-probe'
    if checking:
        if not re.fullmatch(r'sgr20\.update-[a-f0-9]{32}',sys.argv[2]):
            raise ValueError('Update stage')
        exe=_app_binary()
        stage=exe.parent/sys.argv[2]
        if exe.name.lower()!=STABLE_EXE.lower() or not stage.is_dir() or stage.resolve()!=stage:
            raise ValueError('Invalid update destination')
        api._checking_start=True
        api._update_stage=stage
    win_title = api._compute_window_title()
    api._win_title = win_title

    win_w, win_h = 1280, 860
    if user32 is not None:
        try:
            wa = (ctypes.c_long * 4)()
            if user32.SystemParametersInfoW(0x0030, 0, wa, 0):  # SPI_GETWORKAREA
                avail_w = max(800, int(wa[2] - wa[0]))
                avail_h = max(600, int(wa[3] - wa[1]))
                win_w = min(win_w, max(1020, avail_w - 24))
                win_h = min(win_h, max(640, avail_h - 24))
        except Exception:
            pass
    start_bg = "#f3f6fb" if api._theme == "light" else "#0c111b"
    window = webview.create_window(
        win_title,
        html=HTML_UI,
        js_api=api,
        width=win_w,
        height=win_h,
        min_size=(min(1020, win_w), min(640, win_h)),
        background_color=start_bg,
        hidden=probe,
    )
    api._window = window

    def _watch_start():
        if checking:
            deadline=time.monotonic()+70
            while api._checking_start and time.monotonic()<deadline:
                time.sleep(.25)
            if probe or api._checking_start:
                window.destroy()
                return
            time.sleep(6)
        if getattr(sys,'frozen',False) and not api._admin_mode and not api._opt20['diagnostic']:
            if Path(sys.executable).name.lower()==STABLE_EXE.lower():
                _prune_updates(Path(sys.executable))
    threading.Thread(target=_watch_start,daemon=True).start()

    def _on_closing():
        if not api._before_exit():
            return False

    try:
        window.events.closing += _on_closing
    except Exception:
        pass

    threading.Thread(
        target=apply_win11_frame_theme, args=(win_title, api._theme, True), daemon=True
    ).start()

    try:
        if wv2_dir:
            webview.start(gui="edgechromium", storage_path=wv2_dir, private_mode=False)
        else:
            webview.start(gui="edgechromium")
    except TypeError:
        try:
            if wv2_dir:
                os.environ["WEBVIEW2_USER_DATA_FOLDER"] = wv2_dir
            webview.start(gui="edgechromium")
        except Exception as e2:
            if user32 is not None:
                user32.MessageBoxW(
                    None,
                    f"WebView2 Runtime initialization failed:\n{e2}\n\nPlease install Microsoft Edge WebView2 Evergreen Runtime:\nhttps://go.microsoft.com/fwlink/p/?LinkId=2124703",
                    "SSD Gentle Refresh v13.0.1",
                    0x10,
                )
            sys.exit(1)
    except Exception as e:
        if user32 is not None:
            user32.MessageBoxW(
                None,
                f"WebView2 Runtime initialization failed:\n{e}\n\nPlease install Microsoft Edge WebView2 Evergreen Runtime:\nhttps://go.microsoft.com/fwlink/p/?LinkId=2124703",
                "SSD Gentle Refresh v13.0.1",
                0x10,
            )
        sys.exit(1)
    finally:
        api._shutdown_graceful(timeout_s=4.0)
        try:
            api._after_exit()
        except Exception as exc:
            user32.MessageBoxW(None,str(exc),"SSD Gentle Refresh · Update",0x10)
        if wv2_dir and os.path.isdir(wv2_dir):
            shutil.rmtree(wv2_dir, ignore_errors=True)


if __name__ == "__main__":
    if sys.argv[1:2]==['--sgr-apply']:
        try:
            _update_worker(*sys.argv[2:])
        except Exception as exc:
            user32.MessageBoxW(None,'Aktualizace se nezdařila / Update failed.\\n'+str(exc)+'\\n'+sys.executable,
                               "SSD Gentle Refresh",0x10)
            sys.exit(1)
    else:
        main()
