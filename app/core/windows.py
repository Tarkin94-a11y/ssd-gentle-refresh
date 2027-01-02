#!/usr/bin/env python3
# SSD Gentle Refresh v16.2.3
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

VERSION = "16.2.3"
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
def volume_locked_error(code):
    return (code & 0xFFFFFFFF) in (ERROR_ACCESS_DENIED,32,33,0x80310000)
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
    "boot",
    "efi",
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

def _windows_root():
    if kernel32 is None:
        return ''
    get_root=kernel32.GetSystemWindowsDirectoryW
    get_root.argtypes=[wt.LPWSTR,wt.UINT]
    get_root.restype=wt.UINT
    buf=ctypes.create_unicode_buffer(32768)
    if 0 < get_root(buf,len(buf)) < len(buf) and re.match(r'^[A-Za-z]:\\',buf.value):
        return buf.value
    return ''


WINDOWS_ROOT = _windows_root()
SYSTEM_DRIVE_PREFIX = (os.path.splitdrive(WINDOWS_ROOT)[0] or 'C:').lower()+'\\'
SYSTEM_MOVE_PATH_PREFIXES = (
    (WINDOWS_ROOT or 'C:\\Windows').lower().rstrip('\\')+'\\',
    SYSTEM_DRIVE_PREFIX + "windows\\",
    SYSTEM_DRIVE_PREFIX + "windowsapps\\",
    SYSTEM_DRIVE_PREFIX + "program files\\",
    SYSTEM_DRIVE_PREFIX + "program files (x86)\\",
    SYSTEM_DRIVE_PREFIX + "programdata\\",
    SYSTEM_DRIVE_PREFIX + "recovery\\",
    SYSTEM_DRIVE_PREFIX + "boot\\",
    SYSTEM_DRIVE_PREFIX + "efi\\",
    SYSTEM_DRIVE_PREFIX + "config.msi\\",
    SYSTEM_DRIVE_PREFIX + "perflogs\\",
    SYSTEM_DRIVE_PREFIX + "msocache\\",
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
        "hybrid": "v2 Hybrid (data přes V1, systém a pevné odkazy přes NTFS Move)",
        "move": "v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše — bez .tmp)",
        "safe": "v4 System Safe (pro C:\\ — jen Move + SHA-256 + SMART + výluky)",
    },
    "en": {
        "replace": "v1 Safe Replace (temp copy + SHA-256 — games/data)",
        "hybrid": "v2 Hybrid (V1 for data, NTFS Move for system files and hard links)",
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

    kernel32.GetCurrentThread.argtypes = []
    kernel32.GetCurrentThread.restype = wt.HANDLE
    advapi32.OpenThreadToken.argtypes = [wt.HANDLE, wt.DWORD, wt.BOOL, ctypes.POINTER(wt.HANDLE)]
    advapi32.OpenThreadToken.restype = wt.BOOL
    advapi32.ImpersonateSelf.argtypes = [wt.DWORD]
    advapi32.ImpersonateSelf.restype = wt.BOOL
    advapi32.RevertToSelf.argtypes = []
    advapi32.RevertToSelf.restype = wt.BOOL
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

    kernel32.CopyFileW.argtypes=[wt.LPCWSTR,wt.LPCWSTR,wt.BOOL]
    kernel32.CopyFileW.restype=wt.BOOL
    kernel32.GetWindowsDirectoryW.argtypes=kernel32.GetSystemDirectoryW.argtypes=[wt.LPWSTR,wt.UINT]
    kernel32.GetWindowsDirectoryW.restype=kernel32.GetSystemDirectoryW.restype=wt.UINT
    kernel32.GetSystemPowerStatus.argtypes=[wt.LPVOID]
    kernel32.GetSystemPowerStatus.restype=wt.BOOL
    kernel32.SetThreadPriority.argtypes=[wt.HANDLE,ctypes.c_int]
    kernel32.SetThreadPriority.restype=wt.BOOL
    kernel32.GetTickCount64.argtypes=[]
    kernel32.GetTickCount64.restype=ctypes.c_ulonglong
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
    if not advapi32.OpenThreadToken(
        kernel32.GetCurrentThread(), TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, True, ctypes.byref(h_token)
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


@contextmanager
def worker_privileges(api, move=False):
    """Use a private worker-thread token. Never adjust the process or a caller's token."""
    if not getattr(api, '_admin_mode', False) or advapi32 is None or kernel32 is None:
        yield {}
        return
    token = wt.HANDLE()
    if advapi32.OpenThreadToken(kernel32.GetCurrentThread(), TOKEN_QUERY, True, ctypes.byref(token)):
        kernel32.CloseHandle(token)
        yield {}
        return
    if ctypes.get_last_error() != 1008 or not advapi32.ImpersonateSelf(2):  # ERROR_NO_TOKEN, SecurityImpersonation
        yield {}
        return
    try:
        names = ['SeBackupPrivilege']
        if move:
            names.append('SeManageVolumePrivilege')
        yield enable_privileges(names)
    finally:
        if not advapi32.RevertToSelf():
            raise ctypes.WinError(ctypes.get_last_error())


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
    if __package__ == "app.core":
        return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "src"))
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
        capacity=64
        while capacity<=65536:
            ext_buf=ctypes.create_string_buffer(8+capacity*24)
            ret_e=wt.DWORD()
            ctypes.set_last_error(0)
            ok_e=kernel32.DeviceIoControl(h,IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS,None,0,
                                          ext_buf,len(ext_buf),ctypes.byref(ret_e),None)
            err=ctypes.get_last_error()
            cnt=struct.unpack_from("<I",ext_buf,0)[0]
            if not ok_e:
                if err!=ERROR_MORE_DATA:return []
                capacity=max(capacity*2,cnt)
                continue
            if not cnt or cnt>capacity or ret_e.value<8+cnt*24:return []
            max_cnt=cnt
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
    from app.core.paths import display_path, to_win32_path
    out: Dict[str, Any] = {
        "real_root": "",
        "vol_guid": "",
        "fs_type": "",
        "vol_serial": None,
        "drive_type": 0,
        "is_subst": False,
        "is_locked": False,
        "is_ready": False,
        "usage_error": "",
        "final_path": "",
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
        qbuf = ctypes.create_unicode_buffer(32768)
        if kernel32.QueryDosDeviceW(m_drv.group(1), qbuf, 32768) > 0:
            dos_tgt = qbuf.value
            if dos_tgt.startswith("\\??\\") and not re.fullmatch(r"\\\?\?\\Volume\{[0-9a-fA-F-]{36}\}\\?",dos_tgt,re.I):
                mapped = dos_tgt[4:]
                if not re.match(r'^[A-Za-z]:\\', mapped):
                    out['is_ready']=False
                    return out
                out["is_subst"] = True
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
                fbuf = ctypes.create_unicode_buffer(32768)
                fl = kernel32.GetFinalPathNameByHandleW(hf, fbuf, 32768, 0)
                if 0 < fl < 32768:
                    out["final_path"] = display_path(fbuf.value)
            finally:
                kernel32.CloseHandle(hf)
    except Exception:
        pass
    # GetVolumePathNameW on final_path
    vbuf = ctypes.create_unicode_buffer(32768)
    probe_p = out["final_path"] or clean
    if kernel32.GetVolumePathNameW(probe_p, vbuf, len(vbuf)):
        out["real_root"] = vbuf.value
    elif re.fullmatch(r'[A-Za-z]:\\',probe_p) and m_drv and not out["is_subst"]:
        out["real_root"] = probe_p[:2].upper() + "\\"
    if out["real_root"]:
        out["drive_type"] = int(kernel32.GetDriveTypeW(out["real_root"]))
        gbuf = ctypes.create_unicode_buffer(128)
        if kernel32.GetVolumeNameForVolumeMountPointW(out["real_root"], gbuf, 128):
            out["vol_guid"] = gbuf.value
        fs_buf = ctypes.create_unicode_buffer(64)
        serial = wt.DWORD(0)
        max_comp = wt.DWORD(0)
        flags = wt.DWORD(0)
        ctypes.set_last_error(0)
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
            if volume_locked_error(err):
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
