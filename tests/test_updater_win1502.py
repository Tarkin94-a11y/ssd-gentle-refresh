"""Regression tests for Issue #10: updater rollback, MOTW filesystem guard, and Windows checks."""
import ctypes
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import test_v100 as base

m = base.m


class UpdaterAndWindowsChecks1502(unittest.TestCase):
    def test_hung_restart_is_terminated_and_confirmed_is_detached(self):
        with tempfile.TemporaryDirectory() as d:
            stage = Path(d) / ('sgr20.update-' + 'a' * 32)
            stage.mkdir()
            exe = Path(d) / m.STABLE_EXE
            exe.write_bytes(b'exe')
            child = Mock()
            child.poll.return_value = None
            with patch.object(m, '_spawn_app', return_value=child), \
                 patch.object(m, '_finish_group') as finish, \
                 patch.object(m, '_detach_group') as detach:
                self.assertFalse(m._launch_checked(exe, stage, 'v15.2', True, timeout=0.05))
                finish.assert_called_once_with(child)
                detach.assert_not_called()
            (stage / 'ready').write_text('v15.2', 'ascii')
            child2 = Mock()
            child2.poll.return_value = None
            with patch.object(m, '_spawn_app', return_value=child2), \
                 patch.object(m, '_finish_group') as finish, \
                 patch.object(m, '_detach_group') as detach, \
                 patch.object(m.time, 'sleep'):
                self.assertTrue(m._launch_checked(exe, stage, 'v15.2', True, timeout=1))
                detach.assert_called_once_with(child2)
                finish.assert_not_called()

    def test_spawn_app_uses_managed_child_for_restart(self):
        exe = Path(r'C:\Temp\SSDGentleRefresh.exe')
        with patch.object(m, '_managed_child') as managed, patch.object(m.subprocess, 'Popen') as popen:
            m._spawn_app(exe, '--sgr-restart', 'stage')
            managed.assert_called_once()
            popen.assert_not_called()
            m._spawn_app(exe, '--sgr-apply', 'v15.2', '0' * 64, 'restart', 'keep')
            popen.assert_called_once()

    def test_preswap_failure_removes_next_and_prunes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            exe = root / m.STABLE_EXE
            exe.write_bytes(b'old')
            stage = root / ('sgr20.update-' + 'b' * 32)
            stage.mkdir()
            worker = stage / 'Previous.exe'
            worker.write_bytes(b'old')
            nxt = stage / 'Next.exe'
            nxt.write_bytes(b'new')
            with patch.object(m, '_app_binary', return_value=worker), \
                 patch.object(m, 'latest_release', side_effect=OSError('network')):
                with self.assertRaises(OSError):
                    m._update_worker('v15.2', '0' * 64, 'restart', 'discard')
            self.assertFalse(nxt.exists())
            self.assertTrue((stage / 'failed.json').is_file())
            m._prune_updates(exe)
            self.assertFalse(stage.exists())

    def test_update_directory_requires_named_streams(self):
        with tempfile.TemporaryDirectory() as d:
            def fake_vol(root, *args):
                ctypes.cast(args[4], ctypes.POINTER(ctypes.c_uint32))[0] = 0
                return 1
            with patch.dict(m.os.environ, LOCALAPPDATA=d), \
                 patch.object(m.kernel32, 'GetVolumeInformationW', side_effect=fake_vol):
                with self.assertRaises(OSError) as ctx:
                    m.update_directory()
            self.assertNotIsInstance(ctx.exception, (FileNotFoundError, PermissionError))
            self.assertIn('Zone.Identifier', str(ctx.exception))

    def test_authenticode_motw_error_not_file_not_found(self):
        with tempfile.TemporaryDirectory() as d:
            payload = b'test'
            import hashlib
            sha = hashlib.sha256(payload).hexdigest()
            info = dict(tag='v99.0', name='SSDGentleRefresh_v99.0.exe', size=len(payload),
                        sha256=sha, url='https://example.invalid/x.exe', newer=True)
            class Resp:
                status = 200
                def __init__(self, data): self._b = bytearray(data)
                def __enter__(self): return self
                def __exit__(self, *a): pass
                def read(self, n=-1):
                    out = bytes(self._b[:n]); del self._b[:n]; return out
            real_open = open
            def patched_open(path, *a, **kw):
                if str(path).endswith(':Zone.Identifier'):
                    raise FileNotFoundError('no ADS')
                return real_open(path, *a, **kw)
            with patch.object(m, 'latest_release', return_value=info), \
                 patch.object(m, 'update_open', return_value=Resp(payload)), \
                 patch('builtins.open', side_effect=patched_open):
                with self.assertRaises(OSError) as ctx:
                    m.verified_download('v99.0', d, sha)
            self.assertNotIsInstance(ctx.exception, FileNotFoundError)

    def test_sfc_czech_naruseni_and_mixed_streams(self):
        msg = 'Ochrana prostředků systému Windows našla narušení integrity.'.encode('utf-16-le')
        with patch.object(m, 'run113', return_value=(1, msg)):
            self.assertEqual(m.sfc113(), 'ISSUE')
        out_u16 = 'Ochrana prostředků systému Windows našla narušení integrity.'.encode('utf-16-le')
        err_oem = 'Chyba přístupu'.encode('oem', 'replace')
        def launch(cmd, **params):
            params['stdout'].write(out_u16)
            params['stderr'].write(err_oem)
            c = Mock()
            c.wait.return_value = 1
            return c
        with patch.object(m, '_managed_child', side_effect=launch), \
             patch.object(m, '_finish_group'), \
             patch.object(m, '_system_env132', return_value={}):
            rc, raw = m.run113('sfc.exe', ['/verifyonly'], 5)
        self.assertEqual(rc, 1)
        self.assertIn('naruseni integrity', m.text113(raw))
        self.assertIn('chyba pristupu', m.text113(raw))

    def test_info113_preserves_null_defaults(self):
        with patch.object(m, 'ps113', return_value={}) as ps:
            m.info113()
        script = ps.call_args.args[0]
        self.assertIn('policy=$null;disabled=$null', script)
        self.assertIn('$null -ne $vol.FreeSpace', script)
        self.assertIn('$null -ne $s.MaxSpace', script)


if __name__ == '__main__':
    unittest.main()
