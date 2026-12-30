"""V3, 9.19.8. No actual volume or NTFS move. Assertions express proposed acceptance criteria."""
import runpy,unittest,ctypes,json,struct
from pathlib import Path
from unittest.mock import patch
suite=runpy.run_path(str(Path(__file__).resolve().parents[1]/'tests/test_v100.py'))
m,N=suite['m'],suite['N']
real_move=m.move_file_via_ntfs
Volume=m.VolumeMoveContext
ok=(1600,1300,0,N,'a'*64)
bad=(*ok[:4],'b'*64)
path=r'C:\test\a'
class V3(unittest.TestCase):
    def setUp(self):
        suite['Audit'].setUp(self)
        self.st.st_size=N
        self.k.CreateFileW.return_value=5
        self.k.DeviceIoControl.return_value=True
        self.scan.return_value=ok
    def job(self,**changes):
        settings=dict(method='move',verify_move_sha=True)
        settings.update(changes)
        suite['Audit'].worker(self,**settings)
        self.replace.assert_not_called()
    def logs(self):
        return [json.loads(x) for x in Path(self.api._log_path).read_text('utf-8-sig').splitlines() if x.strip()]
    def test_old_pending_outside_queue(self):
        for status in ('sha_mismatch','pending_verify'):
            rec=dict(path=r'C:\test\other',size=N,mtime_ns=1,status=status,pre_sha='hash',identity=[1])
            Path(self.api._log_path).write_text(json.dumps(rec)+'\n',encoding='utf8')
            self.job(use_dry_queue=True,full_refresh=False,dry_all_candidates=[dict(path=path,win_path=path,size=N,mtime_ns=1)],dry_run_order=[0])
            self.assertIn('APPLY blocked',self.api._status)
            self.move.assert_not_called()
    def test_unselected_pending(self):
        other=dict(path=r'C:\test\other',win_path=r'C:\test\other',size=N,mtime_ns=1,enabled=False)
        selected=dict(path=r'\\?\C:\test\a',win_path=path,size=N,mtime_ns=1,enabled=True)
        for status in ('pending_verify','sha_mismatch'):
            rec=dict(other,status=status,pre_sha='hash',identity=[1])
            Path(self.api._log_path).write_text(json.dumps(rec)+'\n',encoding='utf8')
            self.job(use_dry_queue=True,full_refresh=False,dry_all_candidates=[selected,other],dry_run_order=[0])
            self.assertEqual('APPLY blocked' in self.api._status,status=='sha_mismatch')
            if status=='sha_mismatch':self.assertIn(other['path'],self.api._status)

    def test_unverified_failure_stops_on_journal_error(self):
        guard=m.check_move_handle
        def fail_final(*args):
            if self.move.called:raise OSError('final identity')
            return guard(*args)
        candidates=[dict(path=p,win_path=p,size=N,mtime_ns=1,enabled=True,avg=10,p5=10,identity=m.x_fingerprint(self.st)) for p in (path,r'C:\test\b')]
        with patch.object(m,'check_move_handle',side_effect=fail_final),patch.object(m.WorkerJournal,'write_jsonl_record',side_effect=OSError('journal full')):
            self.job(verify_move_sha=False,use_dry_queue=True,full_refresh=False,dry_all_candidates=candidates,
                     dry_run_order=[0,1],max_write_gb=4,dry_meta=dict(target=r'C:\test'))
        self.assertEqual(self.move.call_count,1)
        self.assertIn('journal full',self.api._status)
        self.assertEqual(len(self.api._last_dry_candidates),2)

    def test_final_stop_remains_stop(self):
        guard=m.check_move_handle
        def fail_final(*args):
            if self.move.called:raise m.StopRequested()
            return guard(*args)
        with patch.object(m,'check_move_handle',side_effect=fail_final):
            self.job(verify_move_sha=False)
        self.assertEqual(self.move.call_count,1)
        self.assertEqual(self.api._stats['errors'],0)
        self.assertEqual(self.logs()[-1]['sha_status'],'final_identity_unverified')

    def test_normal(self):
        self.job()
        self.assertEqual(self.move.call_count,1)
        self.assertEqual(self.scan.call_count,2)
        self.assertTrue(self.logs()[-1]['sha_verified'])
    def test_nonadmin(self):
        self.assertFalse(self.api.start_job(dict(target='.',apply=True,method='move'))['ok'])
        m.threading.Thread.assert_not_called()
    def test_otherfs(self):
        self.api._admin_mode=True
        m.resolve_volume_info.return_value.update(fs_type='exFAT')
        self.assertFalse(self.api.start_job(dict(target='.',apply=True,method='move'))['ok'])
    def test_unknownfs(self):
        self.api._admin_mode=True
        m.resolve_volume_info.return_value.update(fs_type='')
        self.assertFalse(self.api.start_job(dict(target='.',apply=True,method='move'))['ok'])
    def test_no_replace(self):
        self.ctx.side_effect=OSError('unavailable')
        self.job()
        self.move.assert_not_called()
    def test_pre_crc(self):
        self.scan.side_effect=[(150,80,0,N,None),ctypes.WinError(23)]
        self.job(full_refresh=False)
        self.move.assert_not_called()
    def test_pre_short(self):
        self.scan.return_value=(150,80,0,N//2,'partial')
        self.job()
        self.move.assert_not_called()
    def test_pre_lock(self):
        self.scan.side_effect=ctypes.WinError(32)
        self.job()
        self.move.assert_not_called()
    def test_post_lock(self):
        self.scan.side_effect=[ok,ctypes.WinError(32),ctypes.WinError(32)]
        self.job()
        self.assertFalse(self.api._status.startswith('Error:'))
        print(self.logs()[-1])
        self.assertFalse(m.load_done_log(self.api._log_path,1000,True))
        self.assertNotEqual(self.logs()[-1]['status'],'refreshed')
    def test_modified(self):
        def scan(*a,**kw):
            if self.scan.call_count==1:return ok
            self.st.st_mtime_ns=2
            return bad
        self.scan.side_effect=scan
        self.job()
        print(self.logs()[-1])
        self.assertEqual(self.api._stats['refreshed_files'],0)
    def test_mismatch_then_trim(self):
        self.api._admin_mode=True
        self.files.return_value=[(path+x,N,1,0,0,1) for x in '123']
        self.scan.side_effect=[ok,ok,ok,bad,bad,bad]
        self.job(max_write_gb=4,auto_trim=True)
        print('Move',self.move.call_count,'errors',self.api._stats['errors'],'TRIM thread',m.threading.Thread.call_args)
        self.assertEqual(self.move.call_count,2)
        m.threading.Thread.assert_not_called()
    def test_no_sha_history(self):
        self.job(verify_move_sha=False)
        self.job(ignore_log=False)
        self.assertGreater(self.scan.call_count,0)
    def test_stopped(self):
        self.scan.side_effect=[ok,m.StopRequested()]
        self.job()
        self.assertEqual(self.logs()[-1]['status'],'moved_verify_stopped')
        self.assertEqual(self.api._stats['refreshed_bytes'],N)
    def test_before_limit(self):
        self.files.return_value=[(path,N+1,1,0,0,1)]
        self.job(max_write_gb=(N+1)/N)
        self.move.assert_not_called()
    def test_growth(self):
        self.st.st_size=N*2
        self.st.st_mtime_ns=2
        self.scan.return_value=(500,300,0,N*2,'different')
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=16384
        ctx.h_vol=3
        ctx.find_free_run.side_effect=lambda n,*args:(700000+args[0],n)
        self.move.side_effect=real_move
        with patch.object(m,'get_file_extents',return_value=[(0,2*N//4096,0)]):
            self.job(max_write_gb=1)
        self.k.DeviceIoControl.assert_not_called()
        self.assertLessEqual(self.api._stats['refreshed_bytes'],N)
    def test_partial_queue(self):
        self.scan.return_value=(100,50,0,N,'sha')
        self.job(apply=False,full_refresh=False)
        self.assertEqual(len(self.api._last_dry_candidates),1)
        def partial(p,c,s,t,acc,**kw):
            acc[0]=N//2
            raise m.ImmovableFileError('sharing violation')
        self.move.side_effect=partial
        self.job(use_dry_queue=True,full_refresh=False,dry_all_candidates=self.api._last_dry_candidates,
                 dry_run_order=[0],dry_meta=self.api._last_dry_meta)
        self.assertEqual(self.api._stats['refreshed_bytes'],N//2)
        self.assertEqual(self.logs()[-1]['status'],'partial_move')
        print('partial',self.logs()[-1],len(self.api._last_dry_candidates))
        self.assertTrue(self.api._last_dry_candidates)
    def test_truncated_map(self):
        def response(h,cmd,b,n,out,cap,count,over):
            struct.pack_into('<I4xqqq',out,0,2,0,100,200)
            count._obj.value=32
            return True
        self.k.DeviceIoControl.side_effect=response
        with self.assertRaises((OSError,ValueError,RuntimeError)): m.get_file_extents(5)
    def test_unaligned_gap(self):
        c=Volume.__new__(Volume)
        c.win_data=bytearray([1,254])
        c.total_clusters=16
        c.win_start_lcn=0
        self.assertEqual(c._search_in_window(8,0,-1,0),1)
    def test_pending_survives_switch_to_replace(self):
        for result in (ok,bad):
            with self.subTest(digest=result[-1]):
                self.scan.side_effect=[ok,ctypes.WinError(32)]
                self.job(retry_locked=False)
                self.assertEqual(self.logs()[-1]['status'],'pending_verify')
                self.scan.side_effect=[result]
                self.job(method='replace',ignore_log=True,verify_move_sha=False)
                self.assertEqual(self.api._stats['verify_only'],int(result==ok))
                self.assertEqual(self.api._stats['integrity_errors'],int(result==bad))

    def test_existing_pending(self):
        self.scan.side_effect=[ok,ctypes.WinError(32),ok,ok]
        self.files.return_value=[(m.SYSTEM_DRIVE_PREFIX+r'Windows\sample.dll',N,1,0,0,1)]
        suite['Audit'].worker(self,method='hybrid',verify_move_sha=True,retry_locked=False)
        self.assertEqual(self.logs()[-1]['status'],'pending_verify')
        self.job(ignore_log=False)
        self.assertEqual(self.move.call_count,1)
    def test_real_session_crc(self):
        cfg=suite["LabWorker"].setup20(self)
        cfg["method"]="move"
        self.scan.side_effect=[(150,80,0,N,None),ctypes.WinError(23)]
        self.job(**cfg,full_refresh=False)
        print('Lab result',self.api._status, self.api._stats["moved_unverified"])
        self.assertEqual(self.move.call_count,0)
    def test_bitmap_aligned(self):
        c=Volume.__new__(Volume)
        c.win_data=bytearray([255,0])
        c.total_clusters=16
        c.win_start_lcn=0
        self.assertEqual(c._search_in_window(8,0,-1,0),8)
    def test_map_ok(self):
        def response(h,cmd,b,n,out,cap,count,over):
            struct.pack_into('<I4xqqqqq',out,0,2,0,100,200,125,350)
            count._obj.value=48
            return True
        self.k.DeviceIoControl.side_effect=response
        self.assertEqual(m.get_file_extents(5),[(0,100,200),(100,25,350)])
    def test_unchanged_unreadable_history(self):
        self.scan.side_effect=[ok,ctypes.WinError(32),ok,ok]
        self.job(ignore_log=False)
        self.job(ignore_log=False)
        print('moves on locked verify',self.move.call_count)
        self.assertEqual(self.move.call_count,1)
    def test_synthetic_move(self):
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=16384
        ctx.h_vol=3
        ctx.find_free_run.side_effect=lambda n,*args:(700000+args[0],n)
        self.move.side_effect=real_move
        with patch.object(m,'get_file_extents',side_effect=[[(0,N//4096,0)],[(0,N//4096,700000)]]):
            self.job(max_write_gb=1)
        self.assertEqual(self.k.DeviceIoControl.call_count,16)
        self.assertEqual(self.api._stats['verified_clusters'],N//4096)
        self.assertEqual(self.api._stats['refreshed_files'],1)
        self.assertEqual(self.api._stats['refreshed_bytes'],N)
    def test_queue_replacement_same_size_time(self):
        self.scan.return_value=(100,50,0,N,'sha')
        self.job(apply=False,full_refresh=False)
        self.assertEqual(len(self.api._last_dry_candidates),1)
        self.st.st_ino=222
        self.job(use_dry_queue=True,full_refresh=False,dry_all_candidates=self.api._last_dry_candidates,
                 dry_run_order=[0],dry_meta=self.api._last_dry_meta)
        self.move.assert_not_called()
    def test_resident(self):
        self.move.return_value=(0,True)
        self.job()
        self.assertEqual(self.api._stats['refreshed_bytes'],0)
        self.assertEqual(self.api._stats['resident_skipped'],1)
    def test_mismatch_status(self):
        self.scan.side_effect=[ok,bad,bad]
        self.job()
        self.assertEqual(self.api._stats['errors'],1)
        self.assertEqual(self.logs()[-1]['status'],'sha_mismatch')
    def test_trim_after_error(self):
        self.api._admin_mode=True
        self.files.return_value=[(path+x,N,1,0,0,1) for x in '12']
        self.scan.side_effect=[ok,ok,ok,bad,bad]
        self.job(max_write_gb=3,auto_trim=True)
        self.assertGreater(self.api._stats['errors'],0)
        m.threading.Thread.assert_not_called()
    def test_partial_resume_exact(self):
        ctx=self.ctx.return_value
        n=N//4096
        ctx.max_chunk_clusters=n//2
        ctx.h_vol=3
        ctx.find_free_run.side_effect=lambda count,lcn,*args:(400000+lcn,count)
        self.move.side_effect=real_move
        calls=[]
        def perform(*args):
            q=args[2]._obj
            calls.append(q.StartingVcn)
            if len(calls)==2:raise m.StopRequested()
            return True
        self.k.DeviceIoControl.side_effect=perform
        with patch.object(m,'get_file_extents',side_effect=[[(0,n,0)],[(0,n//2,400000),(n//2,n//2,n//2)],[(0,n,400000)]]):
            self.job()
            self.assertEqual(self.logs()[-1]['completed'],[[0,n//2,400000]])
            self.job(max_write_gb=.5)
        self.assertEqual(calls,[0,n//2,n//2])
        self.assertEqual(self.api._stats["refreshed_bytes"],N//2)
        self.assertEqual(self.api._stats["resumed_files"],1)
        self.assertEqual(self.logs()[-1]['allocation']['matched'],n)
    def test_resume_reject_stale_lcn(self):
        with self.assertRaises(m.SourceModifiedError):
            m.remaining_extents([(0,20,10)],[(0,10,40)],500)
    def test_map_recheck(self):
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=N//4096
        ctx.h_vol=3
        ctx.find_free_run.return_value=(400000,N//4096)
        self.move.side_effect=real_move
        with patch.object(m,'get_file_extents',return_value=[(0,N//4096,0)]):
            self.job()
        self.assertEqual(self.api._stats['map_errors'],1)
        self.assertEqual(self.api._stats['refreshed_files'],0)
        self.assertEqual(self.logs()[-1]['status'],'pending_verify')
        self.assertEqual(self.logs()[-1]['sha_status'],'mapping_error')
        self.assertTrue(self.logs()[-1]['identity'])
        self.assertEqual(self.api._stats['pending_verify'],1)
    def test_map_retry(self):
        def response(h,cmd,b,n,out,cap,count,over):
            struct.pack_into('<I4xqqq',out,0,2 if self.k.DeviceIoControl.call_count==1 else 1,0,100,200)
            count._obj.value=32
            return True
        self.k.DeviceIoControl.side_effect=response
        self.assertEqual(m.get_file_extents(5),[(0,100,200)])
        self.assertEqual(self.k.DeviceIoControl.call_count,2)
    def test_free_runs(self):
        c=Volume.__new__(Volume)
        c.total_clusters=72
        c.win_start_lcn=0
        for start in range(8):
            for count in range(8,65):
                c.win_data=bytearray((((1<<72)-1)^(((1<<count)-1)<<start)).to_bytes(9,'little'))
                self.assertEqual(c._search_in_window(count,0,-1,0),start,(start,count))
                self.assertEqual(c.win_data,bytearray([255]*9))
    def test_map_report(self):
        cfg=suite['LabWorker'].setup20(self)
        cfg['method']='move'
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=N//4096
        ctx.h_vol=3
        ctx.find_free_run.return_value=(400000,N//4096)
        self.move.side_effect=real_move
        maps=[[(0,N//4096,0)],[(0,N//4096,400000)]]
        with patch.object(m,'get_file_extents',side_effect=maps):
            self.job(**cfg)
        self.assertEqual(self.api._stats["verified_clusters"],N//4096,self.api._status)
        run=self.api.lab_view()['run']
        html=Path(self.api.lab_export(run['id'])).read_text('utf-8-sig')
        self.assertIn("Confirmed clusters",html)
        self.assertIn("262144",html)
    def test_budget_chunk(self):
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=16
        ctx.h_vol=3
        ctx.find_free_run.return_value=(400000,17)
        self.move.side_effect=real_move
        with patch.object(m,'get_file_extents',return_value=[(0,N//4096,0)]):
            self.job()
        self.k.DeviceIoControl.assert_not_called()
        self.assertIn("stopped to protect",self.api._status)
    def test_map_verification_off(self):
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=N//4096
        ctx.h_vol=3
        ctx.find_free_run.return_value=(400000,N//4096)
        self.move.side_effect=real_move
        with patch.object(m,'get_file_extents',return_value=[(0,N//4096,0)]) as reader:
            self.job(verify_clusters=False)
        self.assertEqual(reader.call_count,1)
        self.assertEqual(self.api._stats["refreshed_files"],1)
    def test_partial_resume_from_journal(self):
        cfg=suite["LabWorker"].setup20(self)
        cfg["method"]="move"
        n=N//4096
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=n//2
        ctx.h_vol=3
        ctx.find_free_run.side_effect=lambda count,lcn,*args:(400000+lcn,count)
        self.move.side_effect=real_move
        self.k.DeviceIoControl.side_effect=[True,m.StopRequested(),True]
        maps=[[(0,n,0)],[(0,n//2,400000),(n//2,n//2,n//2)],[(0,n,400000)]]
        with patch.object(m,'get_file_extents',side_effect=maps):
            self.job(**cfg)
            self.assertEqual(self.logs()[-1]['status'],'partial_move')
            Path(self.api._log_path).write_text('',encoding='utf-8')
            self.job(**cfg)
        self.assertEqual(self.api._stats["resumed_files"],1,self.api._status)
        self.assertEqual(self.api._stats["refreshed_bytes"],N//2)
        self.assertFalse(self.api.lab_view()['journal'])
if __name__=='__main__':unittest.main(verbosity=2)
