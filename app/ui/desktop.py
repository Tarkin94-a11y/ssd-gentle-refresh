import ctypes
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional
from app.core.locks import get_local_drives_info
from app.core.paths import display_path, to_win32_path
from app.core.windows import (
    ICON_FILENAME, VERSION, _tr, get_app_dir, get_resource_path, kernel32, user32,
)
from app.ui.tray import hide_in_tray
from app.updater.authenticode import SIGNERS12
from app.updater.install import STABLE_EXE


class DesktopAPI:
    def open_community(self, key):
        routes = {'scan': '/discussions/2', 'refresh': '/discussions/3',
                  'ideas': '/discussions/4', 'faq': '/discussions/5',
                  'poll': '/discussions/7', 'issues': '/issues/new/choose',
                  'community': '/discussions', 'project': ''}
        if not isinstance(key, str) or key not in routes:
            return dict(ok=False)
        try:
            os.startfile('https://github.com/Tarkin94-a11y/ssd-gentle-refresh' + routes[key])
            return dict(ok=True)
        except OSError:
            return dict(ok=False)

    def minimize_to_tray(self):
        if self._closing or self._checking_start or '--sgr-probe' in sys.argv:
            return dict(ok=False)
        try:
            icon=get_resource_path(ICON_FILENAME)
            if not os.path.isfile(icon):
                icon=Path(get_app_dir()).parent/'assets'/ICON_FILENAME
            return hide_in_tray(self,self._window.native,str(icon) if os.path.isfile(icon) else None)
        except Exception:
            return dict(ok=False)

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
            "workerPrivileges": True,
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
            "publisher_ready":bool(SIGNERS12),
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

    def reveal_in_explorer(self, path: str) -> Dict[str, Any]:
        clean = display_path(str(path or "").strip())
        if not clean:
            return {"ok": False, "error": _tr(self._lang, "Prázdná cesta.", "Empty path.")}
        if (not re.fullmatch(r'[A-Za-z]:[\\/][^":\x00-\x1f]*',clean)
                or kernel32.GetDriveTypeW(clean[:2]+'\\') not in (2,3,5,6)):
            return dict(ok=False,error=_tr(self._lang,'Vyber místní cestu.','Select a local path.'))
        clean=os.path.normpath(clean)
        win_p = to_win32_path(clean)
        try:
            if os.path.exists(win_p):
                root=ctypes.create_unicode_buffer(32768)
                if not 0<kernel32.GetWindowsDirectoryW(root,len(root))<len(root):
                    raise OSError("Windows directory")
                exe=os.path.join(root.value,'explorer.exe')
                args=[exe,clean] if os.path.isdir(win_p) else f'"{exe}" /select,"{clean}"'
                subprocess.Popen(args,executable=exe,cwd=root.value)
                return {"ok": True}
            parent = os.path.dirname(clean)
            if parent and os.path.isdir(to_win32_path(parent)):
                os.startfile(parent)
                return {"ok": True}
            return {"ok": False, "error": _tr(self._lang, "Soubor ani jeho složka už neexistují.", "Neither the file nor its folder exists anymore.")}
        except OSError as e:
            return {"ok": False, "error": str(e)}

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
