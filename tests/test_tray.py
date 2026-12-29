"""Notification-area behaviour without Explorer, a display or a disk operation."""
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from test_v100 import m


class TrayTests(unittest.TestCase):
    def setUp(self):
        t=self.tray=m.WindowsTray.__new__(m.WindowsTray)
        t.api=SimpleNamespace(_lang='en',_running=True,_job_kind='apply_queue',
            _pause_event=threading.Event(),_stop_event=threading.Event(),_lock=threading.Lock(),
            _progress={'pct':43},_starting=False,_probing=False,_closing=False,
            _windows_cancel=None,_checking_start=False,toggle_pause=Mock())
        t.disposed=t.was_running=False
        t.form=Mock(Visible=False,WindowState=0)
        t.states=SimpleNamespace(Maximized=2,Normal=0)
        t.visible_before=0
        t.shell_available=Mock(return_value=True)
        for field in ('status','icon','timer','image','menu','exit_item','pause_item','open_item'):
            setattr(t,field,Mock())

    def test_completion_once(self):
        t=self.tray
        t.tick()
        self.assertIn('43.0 %',t.icon.Text)
        t.api._running=False
        t.tick()
        t.tick()
        t.icon.ShowBalloonTip.assert_called_once()
        self.assertTrue(t.exit_item.Enabled)

    def test_no_shell(self):
        t=self.tray
        t.shell_available.return_value=False
        self.assertFalse(t.hide())
        t.form.Hide.assert_not_called()
        t.tick()
        t.form.Show.assert_called_once()
        self.assertFalse(t.icon.Visible)

    def test_no_exit_during_job(self):
        t=self.tray
        t.refresh()
        t.exit()
        self.assertFalse(t.exit_item.Enabled)
        t.form.BeginInvoke.assert_not_called()

    def test_no_pause_during_trim_or_termination(self):
        t=self.tray
        t.api._job_kind='trim'
        t.pause()
        t.api._job_kind='dry'
        t.api._stop_event.set()
        t.pause()
        t.api.toggle_pause.assert_not_called()

    def test_busy_lock_does_not_block_form(self):
        t=self.tray
        with t.api._lock:
            t.refresh()
            self.assertFalse(t.pause_item.Enabled or t.exit_item.Enabled)

    def test_release_once(self):
        t=self.tray
        t.dispose()
        t.dispose()
        for obj in (t.icon,t.timer,t.menu,t.image):
            obj.Dispose.assert_called_once()
