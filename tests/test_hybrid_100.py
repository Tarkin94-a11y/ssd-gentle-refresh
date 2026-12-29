"""V2 behavioral probes, Windows. No real volume, replace, move or disk scan."""
import runpy,unittest,ctypes,json
from pathlib import Path
from unittest.mock import patch
suite=runpy.run_path(str(Path(__file__).resolve().parents[1]/'tests/test_v100.py'))
m,N,A=suite['m'],suite['N'],suite['Audit']
sysfile=m.SYSTEM_DRIVE_PREFIX+r'Windows\sample.dll'
data=r'C:\test\game.pak'
ok=(500,300,0,N,'sha')
class Probe(unittest.TestCase):
    worker=A.worker
    def setUp(self):
        suite['Audit'].setUp(self)
        self.st.st_size=N
        self.k.CreateFileW.return_value=5
    def check_route(self,path,replace,move,links=1,**opts):
        self.files.return_value=[(path,N,1,0,0,links)]
        self.worker(verify_move_sha=True,**opts)
        self.assertFalse(self.api._status.startswith('Error:'),self.api._status)
        self.assertEqual((self.replace.call_count,self.move.call_count),(replace,move))
    def test_normal(self):self.check_route(data,1,0,full_refresh=False)
    def test_completed_replace_is_not_retried_on_report_error(self):
        for error in (32, 33):
            with self.subTest(error=error):
                self.replace.reset_mock()
                self.files.return_value=[(data,N,1,0,0,1)]
                with patch.object(m.WorkerApply, 'record_replace', side_effect=ctypes.WinError(error)):
                    self.worker(max_write_gb=4)
                self.replace.assert_called_once()
                self.move.assert_not_called()
                self.assertEqual(self.api._stats['refreshed_bytes'],N)
                self.assertEqual(self.api._stats['retry_queued'],0)
                self.assertEqual(self.api._stats['errors'],1)
    def test_system(self):self.check_route(sysfile,0,1,full_refresh=False)
    def test_hardlink(self):self.check_route(data,0,1,links=2)
    def test_system_without_volume(self):
        self.ctx.side_effect=OSError('simulated unavailable')
        self.check_route(sysfile,0,0,hybrid_fallback=False,full_refresh=False)
    def test_fallback_enabled(self):
        self.replace.side_effect=ctypes.WinError(32)
        self.check_route(data,1,1)
    def test_fallback_disabled(self):
        self.replace.side_effect=ctypes.WinError(32)
        self.check_route(data,1,0,hybrid_fallback=False,retry_locked=False)
    def test_conflict(self):
        self.replace.side_effect=m.ReplaceConflictError('metadata')
        self.check_route(data,1,0)
    def test_limit(self):
        def fail(*a,written_out,**kw):
            written_out[0]=N
            raise ctypes.WinError(32)
        self.replace.side_effect=fail
        self.check_route(data,1,0)
        self.assertEqual(self.api._stats['refreshed_bytes'],N)
    def test_pre_read_error(self):
        self.scan.side_effect=[ok,ctypes.WinError(23)]
        self.check_route(sysfile,0,0,full_refresh=False)
    def test_post_error_history(self):
        self.scan.side_effect=[ok,ctypes.WinError(32)]
        self.check_route(sysfile,0,1,retry_locked=False)
        log=self.api._log_path
        print(Path(log).read_text(encoding="utf-8-sig")[-450:])
        self.assertFalse(m.load_done_log(log,1000,True))
    def test_modified_history(self):
        def change(*args,**kw):
            if self.scan.call_count==2:self.st.st_mtime_ns=2
            return ok if self.scan.call_count==1 else (1500,300,0,N,'other')
        self.scan.side_effect=change
        self.check_route(sysfile,0,1,retry_locked=False)
        log=self.api._log_path
        print(Path(log).read_text(encoding="utf-8-sig")[-450:])
        self.assertFalse(m.load_done_log(log,1000,False))
    def test_locked_at_scan(self):
        self.scan.side_effect=ctypes.WinError(32)
        self.check_route(data,0,0,full_refresh=False,retry_locked=False)
        self.assertEqual(self.api._stats['locked_read_skipped'],1)
    def test_mismatch_then_next(self):
        self.files.return_value=[(sysfile,N,1,0,0,1),(data,N,1,0,0,1)]
        self.scan.side_effect=[ok,(500,300,0,N,'other'),(500,300,0,N,'other')]
        self.worker(verify_move_sha=True,max_write_gb=3)
        self.assertEqual(self.api._stats['errors'],1)
        self.replace.assert_not_called()
    def test_no_admin(self):
        result=self.api.start_job(dict(target='.',apply=True,method='hybrid',include_system=True))
        if result.get('ok'):
            cfg=m.threading.Thread.call_args.kwargs['args'][0]
            print('Dispatched:',cfg['method'],'include_system=',cfg['include_system'])
            self.assertNotEqual(cfg['method'],'replace')
    def test_pre_error_fallback(self):
        self.replace.side_effect=ctypes.WinError(32)
        self.scan.side_effect=[ok,ctypes.WinError(23)]
        self.check_route(data,1,0,full_refresh=False)
    def test_data_without_volume(self):
        self.ctx.side_effect=OSError('simulated unavailable')
        self.check_route(data,1,0)
    def test_changed_before_move(self):
        self.st.st_size=N*2
        self.scan.return_value=(500,300,0,N*2,'different')
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=16384
        ctx.h_vol=3
        ctx.find_free_run.side_effect=lambda n,*args:(700000+args[0],n)
        self.k.CreateFileW.return_value=5
        self.k.DeviceIoControl.return_value=True
        self.move.side_effect=real_move
        with unittest.mock.patch.object(m,'get_file_extents',return_value=[(0,2*N//4096,0)]):
            self.files.return_value=[(sysfile,N,1,0,0,1)]
            self.worker(verify_move_sha=True,max_write_gb=1)
        print('simulated FSCTL calls',self.k.DeviceIoControl.call_count)
        self.assertLessEqual(self.api._stats['refreshed_bytes'],N)
    def test_retry_after_read_lock(self):
        self.scan.side_effect=[ctypes.WinError(32),ok]
        self.check_route(data,1,0,full_refresh=False)
        self.assertEqual(self.api._stats["retry_success"],1)
    def test_retry_verify_only(self):
        self.scan.side_effect=[ok,ctypes.WinError(32),ok]
        self.check_route(sysfile,0,1)
        self.assertEqual(self.api._stats["verify_only"],1)
        self.assertEqual(self.api._stats["pending_verify"],0)
        self.assertEqual(self.api._stats["refreshed_bytes"],N)
        self.assertTrue(m.load_done_log(self.api._log_path,1000,True))
    def test_persistent_wait(self):
        self.scan.side_effect=[ok,ctypes.WinError(32),ok]
        self.check_route(sysfile,0,1,retry_locked=False)
        self.worker(verify_move_sha=True)
        self.assertEqual(self.api._stats["verify_only"],1)
        self.assertEqual(self.move.call_count,1)
        self.assertEqual(self.api._stats["refreshed_bytes"],0)
        self.assertEqual(self.api._status,'Done.')
    def test_hard_error_halts(self):
        self.files.return_value=[(sysfile,N,1,0,0,1),(data,N,1,0,0,1)]
        self.scan.side_effect=ctypes.WinError(1117)
        self.worker(verify_move_sha=True,max_write_gb=3)
        self.move.assert_not_called()
        self.replace.assert_not_called()
        self.assertIn('stopped to protect',self.api._status)
    def test_allocation_limit(self):
        self.move.side_effect=real_move
        with unittest.mock.patch.object(m,'get_file_extents',return_value=[(0,N//4096+1,0)]):
            self.check_route(sysfile,0,1)
        self.k.DeviceIoControl.assert_not_called()
        self.assertIn('stopped to protect',self.api._status)
    def test_per_chunk_limit(self):
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=16
        ctx.h_vol=3
        ctx.find_free_run.side_effect=lambda n,*args:(700000,n+1)
        self.move.side_effect=real_move
        with unittest.mock.patch.object(m,'get_file_extents',return_value=[(0,N//4096,0)]):
            self.check_route(sysfile,0,1)
        self.k.DeviceIoControl.assert_not_called()
        self.assertIn('stopped to protect',self.api._status)
    def test_transient_hash(self):
        self.scan.side_effect=[ok,(123,45,0,N,'other'),ok]
        self.check_route(sysfile,0,1)
        self.assertEqual(self.api._stats['verified_moves'],1)
        self.assertEqual(self.scan.call_count,3)
    def test_post_move_unchanged_no_rewrite(self):
        self.scan.side_effect=[ok,ctypes.WinError(32),ctypes.WinError(32)]
        self.check_route(sysfile,0,1)
        self.assertEqual(self.api._stats["pending_verify"],1)
        self.assertEqual(self.scan.call_count,3)
    def test_v2_history(self):
        path=Path(self.api._log_path)
        rec=dict(status="refreshed",path=sysfile,size=N,mtime_ns=1,engine="ntfs_move",sha_verified=False,sha_status="locked_verify")
        path.write_text(json.dumps(rec),encoding="utf-8")
        self.assertFalse(m.load_done_log(str(path),1000,True))
    def test_no_sha_selected(self):
        self.files.return_value=[(sysfile,N,1,0,0,1)]
        self.worker(verify_move_sha=False)
        self.move.assert_called_once()
        self.scan.assert_not_called()
        self.assertEqual(self.api._stats["unchecked_moves"],1)
    def test_lab_report(self):
        cfg=suite["LabWorker"].setup20(self)
        cfg["method"]="hybrid"
        self.files.return_value=[(sysfile,N,1,0,0,1)]
        self.worker(**cfg,verify_move_sha=True)
        self.assertEqual(self.api._stats["verified_moves"],1,self.api._status)
        run=self.api.lab_view()["run"]
        self.assertIn("hybrid_rows",run["data"])
        report=Path(self.api.lab_export(run['id']))
        self.assertIn("Move + SHA",report.read_text("utf-8-sig"))
    def test_queue_without_move(self):
        self.files.return_value=[(sysfile,N,1,0,0,1)]
        self.worker(apply=False,full_refresh=False)
        self.assertTrue(self.api._last_dry_candidates)
        self.ctx.side_effect=OSError("unavailable")
        self.worker(apply=True,full_refresh=False,use_dry_queue=True,
            dry_all_candidates=self.api._last_dry_candidates,dry_run_order=[0],dry_meta=self.api._last_dry_meta)
        self.assertTrue(self.api._last_dry_candidates)
        self.replace.assert_not_called()
        self.assertEqual(self.api._stats["waiting_move"],1,self.api._status)
    def test_lab_pending_retry(self):
        m.resolve_volume_info.return_value=dict(real_root='C:'+m.os.sep)
        cfg=suite["LabWorker"].setup20(self)
        cfg.update(method="hybrid",target=m.SYSTEM_DRIVE_PREFIX)
        self.files.return_value=[(sysfile,N,1,0,0,1)]
        self.scan.side_effect=[ok,ctypes.WinError(32),ok]
        self.worker(**cfg,verify_move_sha=True)
        self.assertEqual(self.api._status,'Done.')
        self.assertEqual(self.api._stats["verified_moves"],1)
        self.assertEqual(self.api._stats["refreshed_files"],1)
        self.assertEqual(self.api._stats["refreshed_bytes"],N)
        self.assertFalse(self.api.lab_view()['journal'])
        self.move.assert_called_once()
real_move=m.move_file_via_ntfs
del A
if __name__=='__main__':unittest.main(verbosity=2)
