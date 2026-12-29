"""Windows desktop integration smoke. No disk jobs or settings changes."""
import sys, tempfile, threading, traceback
from pathlib import Path
import webview

root=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from app.core import backend as m


class Fixture:
    _tray=None
    _lock=threading.Lock()
    _pause_event=threading.Event()
    _stop_event=threading.Event()
    _lang='cs'
    _running=True
    _job_kind='dry'
    _progress={'pct':32.5}
    _starting=_closing=_probing=_checking_start=False
    _windows_cancel=None
    _pause_started_at=None
    _paused_accum_s=0
    toggle_pause=m.RefreshBackendAPI.toggle_pause
    minimize_to_tray=m.RefreshBackendAPI.minimize_to_tray
    def _append_log_locked(self,*args):
        pass


api=Fixture()
win=api._window=webview.create_window('SSD Gentle Refresh · Tray test',html='<p>Tray test</p>',
                                     width=360,height=160,js_api=api)
passed=False
def test():
    global passed
    try:
        from System import Action
        win.events.loaded.wait(12)
        form=win.native
        assert api.minimize_to_tray()['ok'], 'NotifyIcon unavailable'
        tray=api._tray
        def verify():
            assert tray.icon.Visible and not form.Visible
            assert '32.5' in tray.icon.Text and not tray.exit_item.Enabled
            tray.pause_item.PerformClick()
            assert api._pause_event.is_set() and 'Pokračovat'==tray.pause_item.Text
            tray.pause_item.PerformClick()
            assert not api._pause_event.is_set()
            tray.open_item.PerformClick()
            assert form.Visible and not tray.icon.Visible and not tray.timer.Enabled
        form.Invoke(Action(verify))
        api._lang='en'
        api._running=False
        assert api.minimize_to_tray()['ok'] and tray is api._tray
        def close():
            assert tray.exit_item.Enabled and tray.open_item.Text=='Show window'
            tray.exit_item.PerformClick()
        form.Invoke(Action(close))
        passed=True
    except Exception:
        traceback.print_exc()
        win.destroy()


with tempfile.TemporaryDirectory() as folder:
    webview.start(test,gui='edgechromium',storage_path=folder)
assert passed and api._tray.disposed
print('PASS: native tray hide, progress, pause/resume, restore, reopen, exit and disposal')
