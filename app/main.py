import ctypes
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path
from app.core.backend import RefreshBackendAPI
from app.core.locks import apply_win11_frame_theme
from app.core.windows import SEM_FAILCRITICALERRORS, SEM_NOOPENFILEERRORBOX, kernel32, user32
from app.ui.document import HTML_UI
from app.updater.install import STABLE_EXE, _app_binary, _prune_updates, _update_worker

def protect_webview(window, document):
    """The privileged bridge belongs only to the initial NavigateToString document."""
    import base64
    expected = 'data:text/html;charset=utf-8;base64,' + base64.b64encode(document.encode('utf8')).decode('ascii')
    def install_guard():
        def navigating(sender, args):
            if str(args.Uri) != expected:
                args.Cancel = True
        try:
            window.native.webview.NavigationStarting += navigating
        except Exception:
            # No privileged page without its navigation boundary.
            window.native.Close()
            raise
    window.events.before_show += install_guard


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
            cand = tempfile.mkdtemp(prefix="SSDGentleRefresh_WebView2_",dir=_base)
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
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SSDGentleRefresh.v15.0.4")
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
    protect_webview(window, HTML_UI)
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
        try:
            if wv2_dir:
                webview.start(gui="edgechromium", storage_path=wv2_dir, private_mode=False)
            else:
                webview.start(gui="edgechromium")
        except TypeError:
            if wv2_dir:
                os.environ["WEBVIEW2_USER_DATA_FOLDER"] = wv2_dir
            webview.start(gui="edgechromium")
    except Exception as exc:
        if not probe and user32 is not None:
            title = "Python.NET" if "python.runtime" in str(exc).casefold() else "Windows UI"
            user32.MessageBoxW(None, f"{title} initialization failed.\n{exc}",
                               "SSD Gentle Refresh v15.0.4", 0x10)
        sys.exit(1)
    finally:
        if api._tray is not None:
            try:
                api._tray.dispose()
            except Exception:
                pass
        api._shutdown_graceful(timeout_s=4.0)
        try:
            api._after_exit()
        except Exception as exc:
            if not probe and user32 is not None:user32.MessageBoxW(None,str(exc),"SSD Gentle Refresh · Update",0x10)
        if wv2_dir and os.path.isdir(wv2_dir):
            shutil.rmtree(wv2_dir, ignore_errors=True)


def entrypoint() -> None:
    if sys.argv[1:2]==['--sgr-apply']:
        try:
            _update_worker(*sys.argv[2:])
        except Exception as exc:
            if user32 is not None:user32.MessageBoxW(None,'Aktualizace se nezdařila / Update failed.\n'+str(exc)+'\n'+sys.executable,
                               "SSD Gentle Refresh",0x10)
            sys.exit(1)
    else:
        main()


if __name__ == "__main__":
    entrypoint()
