"""15.0.4 — no physical volumes, external downloads or changes to the process token."""
import os
import sqlite3
import unittest
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import Mock, patch
import test_v4 as v

m = v.m


class SafetyBoundary(unittest.TestCase):
    setUp = v.Safe.setUp
    worker = v.Safe.worker
    prepare = v.Safe.prepare
    apply = v.Safe.apply

    def test_flag_types(self):
        for flag in m._JOB_FLAGS:
            for bad in ("false", "0", 0, 1, None, [], {}):
                with self.subTest(flag=flag, bad=bad):
                    result = self.api.start_job({flag: bad})
                    self.assertFalse(result['ok'])
                    self.assertIn(flag, result['error'])
                    self.assertFalse(self.api._starting)
        m.threading.Thread.assert_not_called()

    def test_preview_and_scheduled_writes(self):
        self.assertIn("full4", self.api.v4_preview(dict(full4="false"))['error'])
        self.assertIn("auto_trim", self.api._launch20(dict(auto_trim="0"),'SCHEDULE',[])['error'])
        m.threading.Thread.assert_not_called()

    def _map_error(self):
        self.prepare()
        self.cfg['auto_trim'] = True
        def move(*args, audit, **kwargs):
            audit['map_error'] = 'simulated mapping failure'
            return v.N, False
        self.move.side_effect = move

    def test_mapping_csv_failure_keeps_hold(self):
        self._map_error()
        with patch.object(m.WorkerJournal, 'write_csv_row', side_effect=OSError('full CSV')):
            self.apply()
        self.assertEqual(self.move.call_count, 1)
        self.assertEqual(self.api._stats['refreshed_files'], 0)
        self.assertIn('full CSV', self.api._status)
        with closing(m.x_db(self.api)) as db:
            self.assertEqual(m.active_hold(db,self.cfg['disk20'])['reason'],'Mapping error / manual verification required')
            self.assertEqual(db.execute("select count(*) from journal where stage='PENDING_VERIFY' and closed=0").fetchone()[0],1)
        m.threading.Thread.assert_not_called()

    def test_storage_and_report_failure_block_writes(self):
        self._map_error()
        with patch.object(m, 'v4_hold', side_effect=sqlite3.OperationalError('journal full')), \
             patch.object(m.WorkerJournal, 'write_jsonl_record', side_effect=OSError('log fail')):
            self.apply()
        self.assertEqual(self.move.call_count, 1)
        self.assertTrue(self.api._integrity_storage_failed)
        self.assertIn('journal full', self.api._status)
        self.assertIn('log fail', self.api._status)
        self.assertIn('blocked', self.api.start_job(dict(apply=True,method='replace'))['error'])
        m.threading.Thread.assert_not_called()

    def test_report_faults_after_incident(self):
        for reason in ('SHA-256 mismatch', 'Mapping error / manual verification required'):
            for fault in (OSError('flush'), RuntimeError('emit'), sqlite3.Error('phase')):
                run=m.RefreshRun(self.api,{})
                run.session=SimpleNamespace(db=None,disk='mock',data={})
                run.stats={}
                calls=[]
                def record():
                    calls.append('report')
                    raise fault
                with patch.object(m,'v4_hold',side_effect=lambda *a:calls.append('hold')):
                    with self.assertRaisesRegex(m.MoveSafetyStop,'report'):
                        run._stop_integrity(reason,'alert',{},record)
                self.assertEqual(calls,['hold','report'])
                self.assertIsNone(run.launch_auto_trim_drive)
                self.assertEqual(run.safety_reason,'alert')

    def test_privilege_lifetime(self):
        a=Mock()
        a.OpenThreadToken.return_value=False
        self.api._admin_mode=True
        with patch.object(m,'advapi32',a), patch.object(m.ctypes,'get_last_error',return_value=1008), \
             patch.object(m,'enable_privileges',return_value={}) as enable:
            with self.assertRaisesRegex(ValueError,'test'):
                with m.worker_privileges(self.api,True):
                    enable.assert_called_once_with(['SeBackupPrivilege','SeManageVolumePrivilege'])
                    raise ValueError('test')
            a.RevertToSelf.assert_called_once()
            with m.worker_privileges(self.api):
                enable.assert_called_with(['SeBackupPrivilege'])
            a.OpenThreadToken.return_value=True
            with m.worker_privileges(self.api) as privs:
                self.assertFalse(privs)
            self.assertEqual(a.ImpersonateSelf.call_count,2)
            a.OpenProcessToken.assert_not_called()

    def test_child_environment(self):
        with patch.object(m,'system32_113',return_value=r'C:\Windows\System32'), \
             patch.dict(os.environ, {'SGR_TEST_SECRET':'private','PSModulePath':'external','PATH':'external'}):
            env=m._system_env132()
        self.assertNotIn('SGR_TEST_SECRET',env)
        self.assertNotIn('external',env['PATH'])
        self.assertEqual(env['PSModulePath'],r'C:\Windows\System32\WindowsPowerShell\v1.0\Modules')

    def test_navigation(self):
        import base64
        class Hook:
            def __iadd__(self, func):
                self.handler=func
                return self
        view=SimpleNamespace(NavigationStarting=Hook())
        window=SimpleNamespace(native=SimpleNamespace(webview=view),html='<p>UI</p>',events=SimpleNamespace(before_show=Hook()))
        m.protect_webview(window,window.html)
        window.events.before_show.handler()
        allowed='data:text/html;charset=utf-8;base64,'+base64.b64encode(window.html.encode()).decode()
        for uri in (allowed,'https://example.invalid','file:///C:/test','about:blank',allowed+'A'):
            args=SimpleNamespace(Uri=uri,Cancel=False)
            view.NavigationStarting.handler(None,args)
            self.assertEqual(args.Cancel,uri!=allowed)
