"""Offline update transactions in isolated temporary directories. No user shortcuts."""
import os
from pathlib import Path
import runpy
import tempfile
import threading
import unittest
from unittest.mock import patch

m = runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']


class UpdateTransaction(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(m,'check_publisher12',return_value=None))  # synthetic signed-update fixture
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.exe = self.root / m.STABLE_EXE
        self.exe.write_bytes(b'old')
        self.next = self.root / 'SSDGentleRefresh_v15.1.exe'
        self.next.write_bytes(b'new')
        self.info = dict(m._binary_info(self.next), tag='v15.1', name=self.next.name, newer=True)
        a = self.api = object.__new__(m.RefreshBackendAPI)
        a._data_dir = str(self.root)
        a._config_path = str(self.root/'settings.json')
        a._config_data = {}
        a._lock = threading.Lock()
        a._lang = 'en'
        a._opt20 = dict(m.X_DEFAULTS)
        a._closing = a._running = a._starting = a._probing = False
        a._portable_mode = True
        a._exit_release = a._install_plan = a._setup_plan = None
        a._shutdown_done = True
        self.enterContext(patch.object(m, '_app_binary', return_value=self.exe))
        self.enterContext(patch.object(m, 'update_directory', return_value=str(self.root)))
        self.online = self.enterContext(patch.object(m, 'latest_release', return_value=self.info))

    def stage(self):
        return m._stage_update(self.exe, self.info, self.next)

    def test_bad_cache(self):
        self.next.write_bytes(b'BAD')
        with self.assertRaises(ValueError):
            m._cached_release(self.info)

    def test_same_version(self):
        with self.assertRaises(ValueError):
            m._cached_release(dict(self.info, tag=m.UPDATE_TAG))

    def test_existing_stable(self):
        with self.assertRaises(FileExistsError):
            m._stable_copy(self.next)
        self.assertEqual(self.exe.read_bytes(), b'old')

    def test_versioned_source(self):
        with self.assertRaises(ValueError):
            m._stage_update(self.next,self.info,self.next)

    def test_replace(self):
        stage = self.stage()
        with patch.object(m, '_launch_checked', return_value=True):
            m._replace_and_test(self.exe, stage, self.info, True)
        self.assertEqual(self.exe.read_bytes(), b'new')
        self.assertEqual((stage/'Previous.exe').read_bytes(), b'old')

    def test_rollback(self):
        stage = self.stage()
        with patch.object(m, '_launch_checked', return_value=False), self.assertRaises(RuntimeError):
            m._replace_and_test(self.exe, stage, self.info, False)
        self.assertEqual(self.exe.read_bytes(), b'old')

    def test_launch_error(self):
        stage = self.stage()
        with patch.object(m, '_launch_checked', side_effect=OSError()), self.assertRaises(OSError):
            m._replace_and_test(self.exe, stage, self.info, True)
        self.assertEqual(self.exe.read_bytes(), b'old')

    def test_changed_binary(self):
        stage = self.stage()
        self.exe.write_bytes(b'NEW')
        with self.assertRaises(ValueError):
            m._replace_and_test(self.exe, stage, self.info, True)
        self.assertEqual(self.exe.read_bytes(), b'NEW')

    def test_tamper(self):
        stage = self.stage()
        (stage/'Next.exe').write_bytes(b'BAD')
        with self.assertRaises(ValueError):
            m._replace_and_test(self.exe, stage, self.info, True)
        self.assertEqual(self.exe.read_bytes(), b'old')

    def test_busy_and_diagnostic(self):
        for attr in ('_running','_starting','_probing','_closing'):
            setattr(self.api,attr,True)
            self.assertIn('error',self.api.install_update('v15.1',self.info['sha256']))
            setattr(self.api,attr,False)
        self.api._opt20['diagnostic']=True
        self.assertIn('error',self.api.install_update('v15.1',self.info['sha256']))
        self.assertIn('error',self.api.setup_stable())
        self.online.assert_not_called()

    def test_offline_defaults(self):
        self.assertFalse(any(self.api._opt20[k] for k in ('check_updates','auto_download','install_exit')))
        self.assertIn('error',self.api.install_update('v15.1',self.info['sha256'],on_exit=True))
        self.online.assert_not_called()

    def test_queue_and_cancel(self):
        self.api.update_preferences(True,'',True,True)
        self.assertTrue(self.api.install_update('v15.1',self.info['sha256'],on_exit=True)['queued'])
        self.api.update_preferences(False,'',True,True)
        self.assertFalse(m.x_manifest(self.api)['install_exit'])
        self.assertIsNone(self.api._exit_release)

    def test_skip(self):
        self.api.update_preferences(True,'v15.1',True,True)
        self.assertIn('error',self.api.install_update('v15.1',self.info['sha256'],on_exit=True))
        self.online.assert_not_called()

    def test_auto_exit(self):
        self.api.update_preferences(True,'',True,True)
        self.api.install_update('v15.1',self.info['sha256'],on_exit=True)
        with patch.object(m,'_start_worker') as start:
            self.api._after_exit()
            self.assertEqual(start.call_args.args[-2:], (False,True))

    def test_changed_release(self):
        self.assertIn('error',self.api.install_update('v15.1','0'*64))
        self.assertFalse(self.api._starting)
        self.assertFalse(self.api._closing)

    def test_keep_or_discard(self):
        stage=self.stage()
        for keep in (True,False):
            m._atomic_write_json(str(stage/'success.json'),dict(previous=m._binary_info(self.exe),keep=keep))
            m._prune_updates(self.exe)
            self.assertEqual((stage/'Previous.exe').exists(),keep)

    def test_backup_filter(self):
        self.assertTrue(m.x_excluded(str(self.stage()/'Previous.exe'),m.X_DEFAULTS))


if __name__ == '__main__':
    unittest.main()
