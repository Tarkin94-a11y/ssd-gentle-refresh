"""Regresní testy v11.1, Windows, Python 3.13. Regrese 9.19 a nové kontroly SSD Lab. WindowsIO pracuje jen s vlastními dočasnými soubory."""
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace as NS, ModuleType
import unittest, hashlib, threading, tempfile, os, sys, ctypes

source = Path(__file__).resolve().parents[1]/'src'/'ssd_gentle_refresh_v15.0.5_webview.py'
raw = source.read_bytes()
if hashlib.sha256(raw).hexdigest() != 'dae7d9960ea746677ba6551190373dc97b83a91ac388317f0929c1df99bdcbdf':
    raise SystemExit('Odlišný zdroj. Před použitím testů ověřte změny a izolaci.')
if '--modules' in sys.argv:
    from modular_fixture import application as m
else:
    m = ModuleType('review')
    m.__file__ = str(source)
    exec(compile(raw, str(source), 'exec'), m.__dict__)
N = 2**30
real_iterator=m.iter_eligible_files
class Audit(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.k = Mock()
        self.replace = Mock(return_value=(1234, 'sha', None))
        self.move = Mock(return_value=(N, False))
        self.files = Mock(return_value=[(r'C:\test\a', N, 1, 0, 0, 1)])
        self.ctx = Mock(return_value=Mock(cluster_size=4096, total_clusters=999999))
        self.scan = Mock(return_value=(500, 300, 0, N, 'sha'))
        self.enterContext(patch.multiple(m, kernel32=self.k, advapi32=None, is_admin=lambda:False,
            get_app_dir=lambda:folder, v4_maintenance=Mock(return_value=[]), set_prevent_sleep=Mock(), atexit=Mock(),
            tempfile=NS(gettempdir=lambda:folder), AlignedBuffer=Mock(return_value=unittest.mock.MagicMock()),
            VolumeMoveContext=self.ctx, move_file_via_ntfs=self.move,
            iter_eligible_files=self.files, scan_file_blocks=self.scan, query_drive_telemetry=Mock(return_value={}),
            subprocess=Mock(), acquire_physical_disk_mutexes=Mock(return_value=(object(),True,None)),
            resolve_volume_info=Mock(return_value=dict(real_root='D:\\',fs_type='NTFS',vol_guid='mock',final_path='D:\\',phys_nums=[1])),
            threading=Mock(wraps=threading, Thread=Mock())))
        self.api = m.RefreshBackendAPI()
        self.api._lang='en'
        self.stop=threading.Event()
        self.st=NS(st_dev=77,st_file_attributes=0,st_size=3,st_ino=1,st_mtime_ns=1,st_nlink=1)
        def handle_info(h,ref):
            obj=ref._obj
            st=self.st
            obj.nNumberOfLinks=st.st_nlink
            obj.dwVolumeSerialNumber=st.st_dev
            obj.nFileIndexLow=st.st_ino
            obj.nFileSizeHigh=st.st_size>>32
            obj.nFileSizeLow=st.st_size&0xffffffff
            ticks=st.st_mtime_ns//100+116444736000000000
            obj.ftLastWriteTime.dwHighDateTime=ticks>>32
            obj.ftLastWriteTime.dwLowDateTime=ticks&0xffffffff
            return True
        self.k.GetFileInformationByHandle.side_effect=handle_info
        original_check=m.check_move_handle
        self.enterContext(patch.object(m,"check_move_handle",lambda h,snap:original_check(h,[*snap[:3],str(int(snap[3])//100*100)])))
        self.fakeos=Mock(wraps=os)
        self.fakeos.path=os.path
        self.fakeos.sep=os.sep
        self.fakeos.lstat.return_value=self.st
        self.fakeos.stat.return_value=self.st
        self.fakeos.remove=Mock()
        self.fakeos.unlink=Mock()
        self.fakeos.replace=Mock()
    def worker(self, **kw):
        cfg=dict(target=r'C:\test',apply=True,method='hybrid',fs_type='NTFS',threshold=1000,min_size_mb=0,
                 max_write_gb=1,block_mb=4,include_system=True,full_refresh=True,verify_move_sha=False,
                 no_jitter=True,skip_onedrive=False,ignore_log=True,thermal_guard=False,auto_trim=False)
        cfg.update(kw)
        if cfg.get('auto_trim'):
            m.resolve_volume_info.return_value.update(drive_type=3,is_ready=True)
            cfg['trim_volume']=dict(m.resolve_volume_info.return_value)
        self.fakeos.replace=os.replace
        self.fakeos.remove=os.remove
        with patch.multiple(m,refresh_single_file_replace=self.replace,os=self.fakeos):
            self.api._worker_run(cfg)
        print(self.id(),self.api._status,'bytes',self.api._stats['refreshed_bytes'],'replace',self.replace.call_count,'move',self.move.call_count,flush=True)
    def copy_file(self,corrupt=False):
        k=self.k
        k.GetFileAttributesW.return_value=0
        def transfer(h,p,n,out,unused):
            if h in (6,7): ctypes.memmove(p,b'abc',3)  # obsah nové zálohy po kolizi
            out._obj.value=3
            return True
        k.ReadFile.side_effect=k.WriteFile.side_effect=transfer
        buf=Mock()
        buf.as_ctypes_view.side_effect=[b'abc',b'bad' if corrupt else b'abc']
        self.fakeos.mkdir=Mock()
        self.fakeos.rmdir=Mock()
        self.fakeos.path=Mock(wraps=os.path)
        self.fakeos.path.exists.return_value=True
        with patch.multiple(m,os=self.fakeos,shutil=Mock(disk_usage=lambda _:NS(free=100*N)),
            get_file_times=Mock(return_value=(m.FILETIME(),m.FILETIME(),m.FILETIME(3577643008,27111902))),set_file_times=Mock(),restore_file_attrs_preserving_extra=Mock(),
            _win32_path_state=Mock(return_value='exists'),time=Mock(wraps=m.time,sleep=Mock())):
            return m.refresh_single_file_replace(r'C:\test\a',3,0,buf,4096,self.stop,threading.Event())
    def test_existing_tmp(self):
        self.k.CreateFileW.return_value=m.INVALID_HANDLE_VALUE
        ctypes.set_last_error(32)
        with self.assertRaises(OSError): self.copy_file()
        self.fakeos.remove.assert_not_called()
    def test_retry_changed(self):
        self.k.CreateFileW.side_effect=[1,2,3,4]
        def attempt(*args):
            if self.k.ReplaceFileW.call_count==1:
                self.fakeos.lstat.return_value=NS(st_dev=77,st_file_attributes=0,st_size=4,st_ino=2,st_mtime_ns=2,st_nlink=1)
                ctypes.set_last_error(32)
                return False
            return True
        self.k.ReplaceFileW.side_effect=attempt
        try: self.copy_file()
        except m.SourceModifiedError: pass
        self.assertEqual(self.k.ReplaceFileW.call_count,1)
    def test_sha_mismatch(self):
        self.k.CreateFileW.side_effect=[1,2,3]
        with self.assertRaisesRegex(RuntimeError,'SHA-256'): self.copy_file(True)
        self.k.ReplaceFileW.assert_not_called()
    def test_fallback(self):
        self.ctx.side_effect=OSError('simulated')
        self.worker()
        self.replace.assert_called_once()
    def test_budget(self):
        def fail(*a, written_out, **kw):
            written_out[0]=N
            raise ctypes.WinError(32)
        self.replace.side_effect=fail
        self.worker()
        self.replace.assert_called_once()
        self.move.assert_not_called()
    def test_after_stat(self):
        def success(*a, written_out, **kw):
            written_out[0]=N
            return 1234,'sha',None
        self.replace.side_effect=success
        self.fakeos.lstat.side_effect=[self.st,ctypes.WinError(5)]
        self.worker()
        self.replace.assert_called_once()
        self.assertEqual(self.api._stats['refreshed_bytes'],N)
    def test_stop_after_move(self):
        self.scan.side_effect=[(500,300,0,N,'sha'),m.StopRequested()]
        self.st.st_size=N
        self.worker(method='move',verify_move_sha=True)
        self.move.assert_called_once()
        self.assertEqual(self.api._stats['refreshed_bytes'],N)
    def test_dry(self):
        self.worker(apply=False,full_refresh=False)
        self.replace.assert_not_called()
        self.move.assert_not_called()
        self.assertEqual(len(self.api._last_dry_candidates),1)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
    def test_queue(self):
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(len(self.api._last_dry_candidates),1)
        self.worker(apply=False,full_refresh=False,target=r'C:\OneDrive\data',skip_onedrive=True)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
    def test_over_limit(self):
        self.worker(max_write_gb=0.5)
        self.assertEqual(self.api._stats['tbw_oversized_skipped'],1)
        self.move.assert_not_called()
        self.replace.assert_not_called()
    def test_shutdown(self):
        self.api._worker_thread=Mock(is_alive=lambda:True)
        self.api._shutdown_graceful(0)
        self.assertFalse(self.api._shutdown_done)
    def test_overflow(self):
        try: self.api.start_job(dict(target='.',apply=True,method='replace',max_write_gb='1e300'))
        except OverflowError: pass
        self.assertFalse(self.api._running)
    def test_auto_trim(self):
        self.api._admin_mode=True
        self.worker(target=r'C:\test',real_root='D:\\',final_target=r'D:\test',auto_trim=True)
        self.replace.assert_called_once()
        self.assertEqual(m.threading.Thread.call_args.kwargs['args'],('D:',m.resolve_volume_info.return_value))
    def test_jitter(self):
        self.scan.return_value=(1300,400,0,N,None)
        with patch.object(m,'confirm_slow_zone',return_value=610) as check:
            self.worker(apply=False,full_refresh=False,no_jitter=False)
        check.assert_called_once()
        self.assertEqual(self.api._stats['jitter_files'],1)
        self.assertFalse(self.api._last_dry_candidates)
    def test_full_keeps_queue(self):
        self.worker(apply=False,full_refresh=False)
        self.worker(apply=False,full_refresh=True)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
    def test_scan_error(self):
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
        self.files.side_effect=OSError('simulated')
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
    def test_queue_changed(self):
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(len(self.api._last_dry_candidates),1)
        self.worker(use_dry_queue=True,dry_all_candidates=self.api._last_dry_candidates,
                    dry_meta=self.api._last_dry_meta,dry_run_order=[0])
        self.assertEqual(self.api._stats['modified_skipped'],1)
        self.replace.assert_not_called()
        self.move.assert_not_called()
    def test_inputs(self):
        self.assertEqual(m.parse_float_field(' 2,5 '),2.5)
        for value in ['NaN','inf','-inf']:
            with self.assertRaises(ValueError): m.parse_float_field(value)
    def test_p5(self):
        self.assertEqual(m.compute_p5(list(range(101))),5)
    def test_stop(self):
        self.stop.set()
        with self.assertRaises(m.StopRequested): m.check_pause_and_stop(self.stop,threading.Event())
    def test_scandir_failure(self):
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
        self.fakeos.scandir=Mock(side_effect=PermissionError('unreadable'))
        with patch.object(m,'iter_eligible_files',real_iterator):
            self.worker(apply=False,full_refresh=False)
        self.fakeos.scandir.assert_called_once()
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
    def test_cluster_budget(self):
        self.files.return_value=[(r'C:\test\a',N+1,1,0,0,1)]
        self.move.return_value=(N+4096,False)
        self.worker(method='move',max_write_gb=(N+1)/N)
        self.assertLessEqual(self.api._stats['refreshed_bytes'],N+1)
    def test_mount_folder(self):
        self.api._admin_mode=True
        self.worker(target=r'C:\mnt\ssd\files', real_root='C:\\mnt\\ssd\\',
                    vol_guid='volume-other-than-C',fs_type='NTFS',auto_trim=True)
        if m.threading.Thread.called:
            self.assertNotEqual(m.threading.Thread.call_args.kwargs['args'],('C:',))
    def test_during_start(self):
        def resolve(path):
            self.api._shutdown_graceful(0)
            return dict(real_root='D:\\',fs_type='NTFS',vol_guid='mock',final_path='D:\\',phys_nums=[1])
        m.resolve_volume_info.side_effect=resolve
        self.api.start_job(dict(target='.',apply=True,method='replace'))
        self.assertTrue(self.api._closing)
        m.threading.Thread.return_value.start.assert_not_called()
    def test_chunks(self):
        self.files.return_value=[(r'C:\test\a',80*N,1,0,0,1)]
        def write(*args,chunk_cb,**kw):
            for _ in range(80): chunk_cb(N)
            self.assertEqual(timer.sleep.call_count,200)
            return 500,'sha',None
        self.replace.side_effect=write
        timer=Mock(wraps=m.time,sleep=Mock())
        with patch.object(m,'time',timer):
            self.worker(max_write_gb=81,thermal_guard=True)
        self.assertEqual(timer.sleep.call_count,200)
        self.assertGreaterEqual(m.query_drive_telemetry.call_count,3)
        self.assertEqual(self.api._stats['refreshed_bytes'],80*N)
    def test_partial_cooldown(self):
        def file_stat(p):
            self.st.st_size=20*N if str(p).endswith('a') else N
            return self.st
        self.fakeos.lstat.side_effect=file_stat
        self.files.return_value=[(r'C:\test\a',20*N,1,0,0,1),(r'C:\test\b',N,1,0,0,1)]
        def move(path,ctx,stop,pause,acc,chunk_cb,**kw):
            if path.endswith('a'):
                acc[0]=16*N
                chunk_cb(16*N)
                raise OSError('partial')
            chunk_cb(N)
            return N,False
        self.move.side_effect=move
        timer=Mock(wraps=m.time,sleep=Mock())
        with patch.object(m,'time',timer):
            self.worker(method='move',max_write_gb=50)
        self.assertEqual(self.api._stats['refreshed_bytes'],17*N)
        self.assertEqual(timer.sleep.call_count,0)
    def test_min_overflow(self):
        result=self.api.start_job(dict(target='.',apply=True,method='replace',min_size_mb='1e300'))
        self.assertFalse(result['ok'])
        m.acquire_physical_disk_mutexes.assert_not_called()
    def test_temp_create_denied(self):
        self.k.CreateFileW.side_effect=[1,m.INVALID_HANDLE_VALUE]
        ctypes.set_last_error(5)
        with self.assertRaises(OSError) as exc: self.copy_file()
        self.assertEqual(exc.exception.winerror,5)
    def test_failed_sort_leaves_selection(self):
        a=self.api
        a._last_dry_candidates=[dict(path='a',size=1,enabled=True)]
        a._last_dry_meta=dict(target='folder')
        a._dry_queue_ver=1
        self.assertFalse(a.update_dry_queue_selection(['a'],'keep',True)['ok'])
        with patch.object(m,'sort_dry_candidates',side_effect=ValueError('bad sort')):
            self.assertFalse(a.update_dry_queue_selection(['a'],'avg',1)['ok'])
        self.assertTrue(a._last_dry_candidates[0]['enabled'])
        self.assertEqual(a._dry_queue_ver,1)

    def test_failure_after_matching_sha_is_pending(self):
        self.st.st_size=N
        self.scan.side_effect=[(500,300,0,N,'sha'), (500,300,0,N,'sha')]
        guard=m.check_move_handle
        def final_check(*args):
            if self.move.called and self.scan.call_count>=2:
                raise m.SourceModifiedError('post-sha identity')
            return guard(*args)
        with patch.object(m,'check_move_handle',side_effect=final_check):
            self.worker(method='move',verify_move_sha=True)
        self.assertEqual(self.move.call_count,1)
        self.assertIn('final_identity_check',Path(self.api._log_path).read_text(encoding='utf-8-sig'))

    def test_move_verify_record(self):
        self.scan.side_effect=[(500,300,0,N,'sha'),m.StopRequested()]
        self.st.st_size=N
        self.worker(method='move',verify_move_sha=True)
        self.assertIn('moved_verify_stopped',Path(self.api._log_path).read_text(encoding='utf-8-sig'))
    def test_close_at_publication(self):
        def late_close(*args):
            self.api._shutdown_graceful(0)
        with patch.object(self.api,'_reset_graph',side_effect=late_close):
            self.api.start_job(dict(target='.',apply=True,method='replace'))
        self.assertTrue(self.api._closing)
        m.threading.Thread.return_value.start.assert_not_called()
    def test_manual_mount(self):
        self.api._admin_mode=True
        m.resolve_volume_info.return_value=dict(real_root='C:\\mnt\\ssd\\',fs_type='NTFS',drive_type=3,vol_guid='mock',final_path='C:\\mnt\\ssd\\',phys_nums=[1])
        self.assertFalse(self.api.run_trim(r'C:\mnt\ssd\files')['ok'])
        m.threading.Thread.assert_not_called()
    def test_auto_mount_replace(self):
        self.api._admin_mode=True
        self.worker(method='replace',target=r'C:\mnt\ssd\files',real_root='C:\\mnt\\ssd\\',
                    fs_type='NTFS',auto_trim=True,thermal_guard=True)
        self.replace.assert_called_once()
        m.threading.Thread.assert_not_called()
        m.query_drive_telemetry.assert_not_called()
    def test_child_enumeration(self):
        self.files.return_value=[(r'C:\test\child\a',N,1,0,0,1)]
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
        directory=unittest.mock.MagicMock()
        directory.__enter__.return_value=[NS(name='child',is_dir=lambda **kw:True)]
        self.fakeos.scandir=Mock(side_effect=[directory,PermissionError('unreadable child')])
        with patch.object(m,'iter_eligible_files',real_iterator):
            self.worker(apply=False,full_refresh=False)
        self.assertEqual(self.fakeos.scandir.call_count,2)
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
    def test_collision_retry(self):
        def create(*a):
            if self.k.CreateFileW.call_count==2:
                ctypes.set_last_error(80)
                return m.INVALID_HANDLE_VALUE
            return self.k.CreateFileW.call_count
        self.st.st_mtime_ns=0
        def metadata(h,ref):
            obj=ref._obj
            obj.nNumberOfLinks=1
            obj.dwVolumeSerialNumber=self.st.st_dev
            obj.nFileIndexLow=self.st.st_ino
            obj.nFileSizeLow=3
            ticks=116444736000000000
            obj.ftLastWriteTime.dwHighDateTime=ticks>>32
            obj.ftLastWriteTime.dwLowDateTime=ticks & 0xffffffff
            return True
        self.k.GetFileInformationByHandle.side_effect=metadata
        self.k.CreateFileW.side_effect=create
        self.copy_file()
        calls=self.k.CreateFileW.call_args_list
        self.assertEqual(len(calls),7)
        self.assertEqual(calls[4].args[0],calls[0].args[0])
        self.assertEqual(calls[5].args[0],calls[0].args[0])
        self.assertTrue(calls[6].args[0].endswith('.ssdrefresh.bak'))
        self.assertNotEqual(calls[1].args[0],calls[2].args[0])
        self.fakeos.remove.assert_not_called()
        self.assertEqual([c.args[1] for c in self.k.SetFileInformationByHandle.call_args_list],[0,m.FileDispositionInfo])
        self.assertEqual(self.k.SetFileInformationByHandle.call_args.args[0],7)
    def test_shutdown_live_return(self):
        self.api._worker_thread=Mock(is_alive=lambda:True)
        self.assertIs(self.api._shutdown_graceful(0),False)
        self.api._worker_thread.is_alive=lambda:False
        self.assertIs(self.api._shutdown_graceful(0),True)
    def test_partial_scan_new_hits(self):
        old=r'C:\test\child\a'
        self.files.return_value=[(old,N,1,0,0,1)]
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(m.RefreshBackendAPI()._last_dry_candidates[0]['path'],old)
        directory=unittest.mock.MagicMock()
        directory.__enter__.return_value=[NS(name='child',is_dir=lambda **kw:True),NS(name='b',is_dir=lambda **kw:False)]
        self.fakeos.scandir=Mock(side_effect=[directory,PermissionError('unreadable child')])
        self.st.st_size=N
        with patch.object(m,'iter_eligible_files',real_iterator):
            self.worker(apply=False,full_refresh=False)
        self.assertEqual(self.fakeos.scandir.call_count,2)
        self.assertIn(old,[x['path'] for x in m.RefreshBackendAPI()._last_dry_candidates])
    def test_trim_thread_failure(self):
        self.api._admin_mode=True
        m.threading.Thread.return_value.start.side_effect=RuntimeError('simulated thread failure')
        try: self.api.run_trim('D:\\')
        except RuntimeError: pass
        m.threading.Thread.return_value.start.assert_called_once()
        self.assertEqual((self.api._running,self.api._active_disk_mutex is not None),(False,False))
    def conflict(self,*args,written_out,chunk_cb,**kw):
        written_out[0]=N
        chunk_cb(N)
        raise m.ReplaceConflictError('conflict')
    def test_conflict_csv(self):
        self.replace.side_effect=self.conflict
        self.worker()
        self.assertEqual(self.api._stats['errors'],1)
        self.assertIn('conflict_post_replace',Path(self.api._tmp_csv_path).read_text(encoding='utf-8-sig'))
        self.move.assert_not_called()
    def test_conflict_budget(self):
        self.files.return_value=[(r'C:\test\a',N,1,0,0,1),(r'C:\test\b',N,1,0,0,1)]
        self.replace.side_effect=self.conflict
        self.worker(max_write_gb=1)
        self.assertEqual((self.replace.call_count,self.api._stats['refreshed_bytes']),(1,N))
    def test_auto_thread_failure(self):
        self.api._admin_mode=True
        m.threading.Thread.return_value.start.side_effect=RuntimeError('simulated thread failure')
        self.api._active_disk_mutex=object()
        try: self.worker(auto_trim=True,real_root='D:'+os.sep)
        except RuntimeError: pass
        m.threading.Thread.return_value.start.assert_called_once()
        self.assertEqual((self.api._running,self.api._active_disk_mutex is not None),(False,False))
    def test_partial_scan_child_stat(self):
        old=r'C:\test\child\a'
        self.files.return_value=[(old,N,1,0,0,1)]
        self.worker(apply=False,full_refresh=False)
        self.assertEqual(m.RefreshBackendAPI()._last_dry_candidates[0]['path'],old)
        directory=unittest.mock.MagicMock()
        directory.__enter__.return_value=[NS(name='child',is_dir=lambda **kw:True)]
        self.fakeos.scandir=Mock(return_value=directory)
        self.fakeos.lstat.reset_mock()  # count only this traversal, not the initial identity checks
        self.fakeos.lstat.side_effect=[self.st,PermissionError('unreadable directory attributes')]
        with patch.object(m,'iter_eligible_files',real_iterator):
            self.worker(apply=False,full_refresh=False)
        self.assertEqual(self.fakeos.lstat.call_count,2)
        self.assertIn(old,[x['path'] for x in m.RefreshBackendAPI()._last_dry_candidates])
    def test_source_modified_budget(self):
        def changed(*args,written_out,chunk_cb,**kw):
            written_out[0]=N
            chunk_cb(N)
            raise m.SourceModifiedError('changed')
        self.files.return_value=[(r'C:\test\a',N,1,0,0,1),(r'C:\test\b',N,1,0,0,1)]
        self.replace.side_effect=changed
        self.worker(max_write_gb=1)
        self.assertEqual((self.replace.call_count,self.api._stats['refreshed_bytes']),(1,N))
    def test_short_write(self):
        def short(h,p,n,out,unused):
            out._obj.value=2
            return True
        self.k.CreateFileW.side_effect=[1,2]
        self.k.GetFileAttributesW.return_value=0
        def read(h,p,n,out,unused):
            out._obj.value=3
            return True
        self.k.ReadFile.side_effect=read
        self.k.WriteFile.side_effect=short
        acc=[0]
        with patch.multiple(m,os=self.fakeos,shutil=Mock(disk_usage=lambda _:NS(free=100*N)),
            get_file_times=Mock(),_win32_path_state=Mock(return_value='exists')):
            with self.assertRaisesRegex(OSError,'Incomplete write|Neúplný zápis'):
                m.refresh_single_file_replace(r'C:\test\a',3,0,Mock(as_ctypes_view=lambda n:b'abc'),
                    4096,self.stop,threading.Event(),written_out=acc)
        self.assertEqual(acc[0],2)

    def test_backup_queue(self):
        path=r'C:\test\.ssdrefresh.bak.123.abcdeF01\backup.ssdrefresh.bak'
        candidate=dict(path=path,win_path=m.to_win32_path(path),size=3,mtime_ns=1,
                       avg=10,p5=10,enabled=True)
        self.worker(use_dry_queue=True,dry_all_candidates=[candidate],
                    dry_meta=dict(target=r'C:\test',threshold=1000),dry_run_order=[0])
        self.assertEqual(self.api._status,'Done.')
        self.fakeos.lstat.assert_not_called()
        self.replace.assert_not_called()
        self.move.assert_not_called()
    def test_type_failure_preserves_queue(self):
        self.worker(apply=False,full_refresh=False)
        directory=unittest.mock.MagicMock()
        directory.__enter__.return_value=[NS(name='unknown',is_dir=Mock(side_effect=PermissionError()))]
        self.fakeos.scandir=Mock(return_value=directory)
        with patch.object(m,'iter_eligible_files',real_iterator):
            self.worker(apply=False,full_refresh=False)
        self.assertEqual(self.api._status,'Done.')
        self.assertEqual(len(m.RefreshBackendAPI()._last_dry_candidates),1)
    def test_vanished_entry(self):
        directory=unittest.mock.MagicMock()
        directory.__enter__.return_value=[NS(name='gone',is_dir=Mock(side_effect=FileNotFoundError()))]
        self.fakeos.scandir=Mock(return_value=directory)
        errors=[]
        with patch.object(m,'os',self.fakeos):
            self.assertEqual(list(real_iterator(r'C:\test',0,False,True,False,{},self.stop,threading.Event(),errors)),[])
        self.assertEqual(errors,[])
    def test_backup_target_rejected(self):
        path=r'C:\data\.ssdrefresh.bak.50.00abcDEF\sub'
        with patch.object(m.os.path,'exists',return_value=True),patch.object(m.os.path,'isdir',return_value=True):
            self.assertFalse(self.api.start_job(dict(target=path,apply=True,method='replace'))['ok'])
            self.assertFalse(self.api.probe_drive_threshold(path)['ok'])
        m.acquire_physical_disk_mutexes.assert_not_called()
        self.assertFalse(m._inside_refresh_backup(r'C:\data\.ssdrefresh.bak.notes\normal'))

class WindowsIO(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.path=Path(folder)/'sample.bin'
        self.data=bytes(range(256))*8192+b'end'
        self.path.write_bytes(self.data)
        self.args=(m.to_win32_path(str(self.path)),self.enterContext(m.AlignedBuffer(2**20)),
                   2**20,threading.Event(),threading.Event())
    def test_v1_metadata_lock(self):
        real=m.kernel32
        proxy=Mock(wraps=real)
        def update(h,kind,*args):
            if kind==0:
                with self.assertRaises(PermissionError):
                    self.path.open('r+b').close()
                with self.assertRaises(PermissionError):
                    self.path.rename(self.path.with_suffix('.other'))
                self.assertTrue(next(self.path.parent.rglob('*.ssdrefresh.bak')).exists())
            return real.SetFileInformationByHandle(h,kind,*args)
        proxy.SetFileInformationByHandle.side_effect=update
        before=self.path.stat()
        with patch.object(m,'kernel32',proxy):
            m.refresh_single_file_replace(self.args[0],len(self.data),before.st_file_attributes,
                *self.args[1:],expected_mtime_ns=before.st_mtime_ns)
        self.assertEqual(proxy.ReplaceFileW.call_args.args[3],0)
        self.assertEqual([c.args[1] for c in proxy.SetFileInformationByHandle.call_args_list],[0,m.FileDispositionInfo])
        self.assertEqual(self.path.stat().st_mtime_ns,before.st_mtime_ns)
        self.assertEqual(self.path.read_bytes(),self.data)
    def test_v1_metadata_denied(self):
        import stat
        self.path.chmod(stat.S_IREAD)
        proxy=Mock(wraps=m.kernel32)
        def denied(*args):
            ctypes.set_last_error(5)
            return False
        proxy.SetFileInformationByHandle.side_effect=denied
        try:
            with patch.object(m,'kernel32',proxy),self.assertRaisesRegex(m.ReplaceConflictError,'metadata|metadat'):
                self.do_replace()
            self.assertEqual(self.path.read_bytes(),self.data)
            self.assertEqual(next(self.path.parent.rglob('*.ssdrefresh.bak')).read_bytes(),self.data)
            self.assertEqual([c.args[1] for c in proxy.SetFileInformationByHandle.call_args_list],[0])
        finally:
            self.path.chmod(stat.S_IWRITE)
    def test_v1_metadata_not_applied(self):
        import stat
        self.path.chmod(stat.S_IREAD)
        try:
            proxy=Mock(wraps=m.kernel32)
            proxy.SetFileInformationByHandle.return_value=True
            with patch.object(m,'kernel32',proxy),self.assertRaises(m.ReplaceConflictError):
                self.do_replace()
            self.assertEqual(next(self.path.parent.rglob('*.ssdrefresh.bak')).read_bytes(),self.data)
        finally:
            self.path.chmod(stat.S_IWRITE)
    def test_v1_stale_time(self):
        with self.assertRaises(m.SourceModifiedError):
            m.refresh_single_file_replace(self.args[0],len(self.data),self.path.stat().st_file_attributes,
                *self.args[1:],expected_mtime_ns=self.path.stat().st_mtime_ns-100)
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
    def test_v1_acl(self):
        import subprocess
        def acl(*args):
            return subprocess.check_output(['icacls.exe',str(self.path),*args],creationflags=subprocess.CREATE_NO_WINDOW)
        initial=acl()
        sid=subprocess.check_output(['whoami.exe','/user','/fo','csv','/nh']).split(b',')[-1].strip().strip(b'"').decode('ascii')
        acl('/grant','*'+sid+':(R)')  # current user, disposable sample only
        explicit=acl()
        self.assertNotEqual(initial,explicit)
        self.do_replace()
        self.assertEqual(acl(),explicit)
    def test_v1_game_archive(self):
        self.data=bytes(range(256))*262144+b'end'
        self.path.write_bytes(self.data)
        before=self.path.stat()
        _,digest,warn=self.do_replace()
        self.assertEqual(self.path.read_bytes(),self.data)
        self.assertEqual(digest,hashlib.sha256(self.data).hexdigest())
        self.assertEqual(before.st_mtime_ns,self.path.stat().st_mtime_ns)
        self.assertIsNone(warn)
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
    def test_v1_writer_open(self):
        with self.path.open('r+b') as stream:
            with self.assertRaises((OSError,RuntimeError)):
                self.do_replace()
        self.assertEqual(self.path.read_bytes(),self.data)
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
    def test_v1_ads(self):
        ads=Path(str(self.path)+':sgr-test')
        ads.write_bytes(b'notes')
        _,digest,warn=self.do_replace()
        self.assertEqual(self.data,self.path.read_bytes())
        self.assertEqual(ads.read_bytes(),b'notes')
        self.assertIsNone(warn)
    def test_real_read(self):
        avg,p5,offset,n,digest=m.scan_file_blocks(*self.args,compute_sha=True)
        self.assertEqual(n,len(self.data))
        self.assertEqual(digest,hashlib.sha256(self.data).hexdigest())
        self.assertGreater(min(avg,p5),0)
    def test_real_replace(self):
        before=self.path.stat()
        policy=dict(system=False,guid=m.resolve_volume_info(str(self.path))['vol_guid'])
        _,digest,warning=m.refresh_single_file_replace(self.args[0],len(self.data),
            before.st_file_attributes,*self.args[1:],write_policy=policy)
        self.assertEqual(self.data,self.path.read_bytes())
        self.assertEqual(self.path.stat().st_mtime_ns,before.st_mtime_ns)
        self.assertEqual(digest,hashlib.sha256(self.data).hexdigest())
        self.assertIsNone(warning)
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
    def do_replace(self):
        return m.refresh_single_file_replace(self.args[0],len(self.data),
            self.path.stat().st_file_attributes,*self.args[1:])
    def test_real_collision(self):
        old=self.path.with_name('.sample.bin.ssdrefresh.tmp')
        old.write_bytes(b'previous copy')
        try: self.do_replace()
        except (OSError,RuntimeError): pass
        self.assertTrue(old.exists(),'Previous copy disappeared')
        self.assertEqual(old.read_bytes(),b'previous copy')
    def test_real_concurrent_edit(self):
        # Pouze první návrat WinError 32 je simulovaný. Oba obsahy jsou testovací.
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        def attempt(*args):
            if proxy.ReplaceFileW.call_count==1:
                self.path.write_bytes(b'newer edit')
                ctypes.set_last_error(32)
                return False
            return kernel.ReplaceFileW(*args)
        proxy.ReplaceFileW.side_effect=attempt
        with patch.object(m,'kernel32',proxy):
            try: self.do_replace()
            except m.SourceModifiedError: pass
        self.assertEqual(self.path.stat().st_size,10,'Newer edit overwritten')
        self.assertEqual(self.path.read_bytes(),b'newer edit')
    def test_last_window(self):
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        def attempt(*args):
            self.path.write_bytes(b'last edit')
            return kernel.ReplaceFileW(*args)
        proxy.ReplaceFileW.side_effect=attempt
        with patch.object(m,'kernel32',proxy):
            try: self.do_replace()
            except m.SourceModifiedError: pass
        self.assertTrue(any(f.read_bytes()==b'last edit' for f in self.path.parent.rglob('*') if f.is_file()),
                        'Last edit was lost, no backup found')
    def test_real_chunk_sizes(self):
        chunks=[]
        m.refresh_single_file_replace(self.args[0],len(self.data),
            self.path.stat().st_file_attributes,*self.args[1:],chunk_cb=chunks.append)
        self.assertEqual(chunks,[2**20,2**20,3])
    def late_edit(self,preserve_time=False,unknown=False):
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        before=self.path.stat()
        changed=b'X'+self.data[1:]
        def attempt(*args):
            self.path.write_bytes(changed)
            ts=before.st_mtime_ns+(0 if preserve_time else 10000000000)
            os.utime(self.path,ns=(before.st_atime_ns,ts))
            self.assertEqual(self.path.stat().st_mtime_ns,ts)
            return kernel.ReplaceFileW(*args)
        proxy.ReplaceFileW.side_effect=attempt
        state=m._win32_path_state
        def status(path):
            if unknown and path.endswith('.ssdrefresh.bak'): return 'unknown'
            return state(path)
        conflict=False
        with patch.multiple(m,kernel32=proxy,_win32_path_state=status):
            try: self.do_replace()
            except m.SourceModifiedError: conflict=True
        self.assertEqual(self.path.read_bytes(),self.data)
        self.assertTrue(any(f.read_bytes()==changed for f in self.path.parent.rglob('*') if f.is_file()),'Edit missing from all files')
        self.assertTrue(conflict,'Replace returned success without reporting the edit')
    def test_same_size_new_time(self):
        self.late_edit()
    def test_same_size_same_time(self):
        self.late_edit(preserve_time=True)
    def test_backup_unknown(self):
        self.late_edit(unknown=True)
    def test_recovery_reappearing(self):
        proxy=Mock(wraps=m.kernel32)
        def failed_swap(*args):
            self.path.rename(self.path.with_name('before.bin'))
            ctypes.set_last_error(1177)
            return False
        proxy.ReplaceFileW.side_effect=failed_swap
        state=m._win32_path_state
        def status(path):
            result=state(path)
            if path==self.args[0] and result=='missing':
                self.path.write_bytes(b'new arrival')
            return result
        with patch.multiple(m,kernel32=proxy,_win32_path_state=status):
            try: self.do_replace()
            except (OSError,RuntimeError,m.SourceModifiedError): pass
        self.assertTrue(any(f.read_bytes()==b'new arrival' for f in self.path.parent.rglob('*') if f.is_file()),'New file overwritten during recovery')
    def test_recovery_both_paths(self):
        proxy=Mock(wraps=m.kernel32)
        def failed_swap(*args):
            self.path.rename(self.path.with_name('before.bin'))
            ctypes.set_last_error(1177)
            return False
        proxy.ReplaceFileW.side_effect=failed_swap
        state=m._win32_path_state
        def status(path):
            result=state(path)
            if path==self.args[0] and result=='missing':
                self.path.write_bytes(b'new arrival')
            return result
        with patch.multiple(m,kernel32=proxy,_win32_path_state=status):
            with self.assertRaisesRegex(m.ReplaceConflictError,'KOLIZE|COLLISION'): self.do_replace()
        self.assertEqual(self.path.read_bytes(),b'new arrival')
        self.assertTrue(any(f.read_bytes()==self.data for f in self.path.parent.glob('*.ssdrefresh.tmp')),
                        'Promised verified tmp missing')
    def test_real_name_retry(self):
        old=self.path.with_name(f'.sample.bin.{os.getpid()}.11111111.ssdrefresh.tmp')
        old.write_bytes(b'previous copy')
        with patch.object(m,'uuid',NS(uuid4=Mock(side_effect=[NS(hex=x*8) for x in '123']))):
            self.do_replace()
        self.assertEqual(old.read_bytes(),b'previous copy')
        self.assertEqual(self.path.read_bytes(),self.data)
    def test_existing_backup_name(self):
        old=self.path.with_name(f'.sample.bin.{os.getpid()}.22222222.ssdrefresh.bak')
        old.write_bytes(b'previous backup')
        with patch.object(m,'uuid',NS(uuid4=Mock(side_effect=[NS(hex=x*8) for x in '12345']))):
            try: self.do_replace()
            except (OSError,RuntimeError,m.SourceModifiedError): pass
        self.assertTrue(old.exists() and old.read_bytes()==b'previous backup','Earlier backup lost')
    def test_close_then_delete(self):
        k=m.kernel32
        proxy=Mock(wraps=k)
        blocked=[]
        def mark(h,*args):
            if args[0]==0:return k.SetFileInformationByHandle(h,*args)
            bak=next(self.path.parent.rglob('*.ssdrefresh.bak'))
            writer=k.CreateFileW(str(bak),m.GENERIC_WRITE,7,None,m.OPEN_EXISTING,0,None)
            if not m.is_valid_handle(writer): blocked.append(ctypes.get_last_error())
            else: k.CloseHandle(writer)
            return k.SetFileInformationByHandle(h,*args)
        proxy.SetFileInformationByHandle.side_effect=mark
        with patch.object(m,'kernel32',proxy):
            self.do_replace()
        self.assertEqual(blocked,[32])
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
    def test_missing_backup(self):
        state=m._win32_path_state
        with patch.object(m,'_win32_path_state',lambda p:'missing' if p.endswith('.ssdrefresh.bak') else state(p)):
            with self.assertRaises(m.ReplaceConflictError): self.do_replace()
        self.assertTrue(list(self.path.parent.rglob('*.ssdrefresh.bak')))
    def budget_run(self,conflict):
        base=self.path.parent
        second=base/'second.bin'
        second.write_bytes(self.data)
        files=[(m.to_win32_path(str(f)),len(self.data),f.stat().st_mtime_ns,0,0,1) for f in (self.path,second)]
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        def swap(*args):
            if conflict and args[0]==files[0][0]:
                self.path.write_bytes(b'late edit')
            return kernel.ReplaceFileW(*args)
        proxy.ReplaceFileW.side_effect=swap
        with patch.multiple(m,kernel32=proxy,get_app_dir=lambda:str(base),
                  is_admin=lambda:False,atexit=Mock(),subprocess=Mock(),set_prevent_sleep=Mock(),
                  tempfile=NS(gettempdir=lambda:str(base)),query_drive_telemetry=Mock(return_value={}),
                  iter_eligible_files=Mock(return_value=files)):
            api=m.RefreshBackendAPI()
            api._worker_run(dict(target=str(base),apply=True,method='replace',threshold=1000,
                min_size_mb=0,max_write_gb=len(self.data)/N,block_mb=1,include_system=True,
                full_refresh=True,verify_move_sha=False,no_jitter=True,skip_onedrive=False,
                ignore_log=True,thermal_guard=False,auto_trim=False))
            csv=Path(api._tmp_csv_path).read_text(encoding='utf-8-sig')
            if conflict:
                self.assertIn('conflict_post_replace',csv)
                self.assertTrue(any(f.read_bytes()==b'late edit' for f in base.rglob('*.ssdrefresh.bak')))
            print('Real Replace calls:',proxy.ReplaceFileW.call_count,'budget:',len(self.data),'accounted:',api._stats['refreshed_bytes'],flush=True)
            self.assertEqual(proxy.ReplaceFileW.call_count,1)
            self.assertEqual(api._stats['refreshed_bytes'],len(self.data))
    def test_real_budget_control(self):
        self.budget_run(False)
    def test_real_budget_after_conflict(self):
        self.budget_run(True)
    def test_real_backup_directory_collision(self):
        old=self.path.parent/f'.ssdrefresh.bak.{os.getpid()}.22222222'
        old.mkdir()
        previous=old/'backup.ssdrefresh.bak'
        previous.write_bytes(b'old')
        with patch.object(m,'uuid',NS(uuid4=Mock(side_effect=[NS(hex=x*8) for x in '123']))):
            self.do_replace()
        self.assertEqual(previous.read_bytes(),b'old')
        self.assertEqual(set(self.path.parent.iterdir()),{old,self.path})
    def test_real_readonly(self):
        import stat
        self.path.chmod(stat.S_IREAD)
        try:
            self.do_replace()
            self.assertTrue(self.path.stat().st_file_attributes & m.FILE_ATTRIBUTE_READONLY)
            self.assertEqual(self.path.read_bytes(),self.data)
        finally:
            self.path.chmod(stat.S_IWRITE)
    def test_delete_mark_failure(self):
        kernel=m.kernel32
        proxy=Mock(wraps=m.kernel32)
        def fail(*a):
            if a[1]==0:return kernel.SetFileInformationByHandle(*a)
            ctypes.set_last_error(5)
            return False
        proxy.SetFileInformationByHandle.side_effect=fail
        with patch.object(m,'kernel32',proxy):
            warning=self.do_replace()[2]
        self.assertTrue(warning)
        self.assertEqual(next(self.path.parent.rglob('*.ssdrefresh.bak')).read_bytes(),self.data)
        self.assertEqual(self.path.read_bytes(),self.data)
    def test_recovery_before_check(self):
        proxy=Mock(wraps=m.kernel32)
        def failed_swap(*args):
            self.path.rename(self.path.with_name('before.bin'))
            self.path.write_bytes(b'new arrival')
            ctypes.set_last_error(1177)
            return False
        proxy.ReplaceFileW.side_effect=failed_swap
        with patch.object(m,'kernel32',proxy):
            with self.assertRaises((OSError,RuntimeError,m.ReplaceConflictError)): self.do_replace()
        self.assertEqual(self.path.read_bytes(),b'new arrival')
        self.assertTrue(any(f.read_bytes()==self.data for f in self.path.parent.glob('*.ssdrefresh.tmp')),
                        'Verified recovery tmp missing when target reappears before state check')
    def test_recovery_success(self):
        proxy=Mock(wraps=m.kernel32)
        def failed_swap(*args):
            self.path.rename(self.path.with_name('before.bin'))
            ctypes.set_last_error(1176)
            return False
        proxy.ReplaceFileW.side_effect=failed_swap
        with patch.object(m,'kernel32',proxy):
            warning=self.do_replace()[2]
        self.assertIn('1176',warning)
        self.assertEqual(self.path.read_bytes(),self.data)
    def test_changed_temp(self):
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        def swap(dest,tmp,*args):
            with open(tmp,'r+b') as out: out.write(b'X')
            return kernel.ReplaceFileW(dest,tmp,*args)
        proxy.ReplaceFileW.side_effect=swap
        with patch.object(m,'kernel32',proxy):
            with self.assertRaises(m.ReplaceConflictError): self.do_replace()
        self.assertEqual(next(self.path.parent.rglob("*.ssdrefresh.bak")).read_bytes(),self.data)
        files=[f for f in self.path.parent.rglob('*') if f.is_file()]
        self.assertTrue(any(f.read_bytes()==self.data for f in files),'No original data left after tmp changed')
    def test_backup_not_scan_target(self):
        self.late_edit()
        stats={'cloud_skipped':0,'hardlink_dedup':0}
        files=list(m.iter_eligible_files(str(self.path.parent),0,False,True,False,stats,threading.Event(),threading.Event()))
        self.assertFalse(any(f[0].endswith('backup.ssdrefresh.bak') for f in files),'Conflict copy offered for refresh')
    def test_retry_changed_temp(self):
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        def swap(dest,tmp,*args):
            if proxy.ReplaceFileW.call_count==1:
                with open(tmp,'r+b') as out: out.write(b'Y')
                ctypes.set_last_error(32)
                return False
            return kernel.ReplaceFileW(dest,tmp,*args)
        proxy.ReplaceFileW.side_effect=swap
        with patch.object(m,'kernel32',proxy):
            with self.assertRaises(m.ReplaceConflictError): self.do_replace()
        self.assertEqual(next(self.path.parent.rglob("*.ssdrefresh.bak")).read_bytes(),self.data)
        files=[f for f in self.path.parent.rglob('*') if f.is_file()]
        self.assertTrue(any(f.read_bytes()==self.data for f in files),'No original data left after retry')

    def test_final_locked_through_delete(self):
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        def mark(*args):
            writer=kernel.CreateFileW(str(self.path),m.GENERIC_WRITE,7,None,m.OPEN_EXISTING,0,None)
            if m.is_valid_handle(writer):
                kernel.CloseHandle(writer)
                self.fail('Writer was allowed during backup deletion')
            self.assertEqual(ctypes.get_last_error(),32)
            return kernel.SetFileInformationByHandle(*args)
        proxy.SetFileInformationByHandle.side_effect=mark
        with patch.object(m,'kernel32',proxy):
            self.do_replace()
        self.assertEqual([c.args[1] for c in proxy.SetFileInformationByHandle.call_args_list],[0,m.FileDispositionInfo])
        self.assertEqual(self.path.read_bytes(),self.data)
    def test_final_open_failure(self):
        kernel=m.kernel32
        proxy=Mock(wraps=kernel)
        def create(name,*args):
            if proxy.ReplaceFileW.called and name==self.args[0]:
                ctypes.set_last_error(5)
                return m.INVALID_HANDLE_VALUE
            return kernel.CreateFileW(name,*args)
        proxy.CreateFileW.side_effect=create
        with patch.object(m,'kernel32',proxy):
            with self.assertRaises(m.ReplaceConflictError): self.do_replace()
        proxy.SetFileInformationByHandle.assert_not_called()
        self.assertEqual(next(self.path.parent.rglob('*.ssdrefresh.bak')).read_bytes(),self.data)
    def test_recovery_changed_before_rename(self):
        proxy=Mock(wraps=m.kernel32)
        def failed(dest,tmp,*args):
            self.path.rename(self.path.with_name('before.bin'))
            with open(tmp,'r+b') as out: out.write(b'Q')
            ctypes.set_last_error(1176)
            return False
        proxy.ReplaceFileW.side_effect=failed
        with patch.object(m,'kernel32',proxy):
            with self.assertRaises(m.ReplaceConflictError): self.do_replace()
        self.assertFalse(self.path.exists())
        self.assertTrue(list(self.path.parent.glob('*.ssdrefresh.tmp')))
    def test_recovery_changed_after_rename(self):
        proxy=Mock(wraps=m.kernel32)
        fs=Mock(wraps=os)
        fs.path=os.path
        def failed(*args):
            self.path.rename(self.path.with_name('before.bin'))
            ctypes.set_last_error(1177)
            return False
        recover=m.recover_verified_copy
        def rename(old,new,*args):
            recover(old,new,*args)
            with open(new,'r+b') as out: out.write(b'Q')
        proxy.ReplaceFileW.side_effect=failed
        with patch.multiple(m,kernel32=proxy,os=fs),patch.object(m,'recover_verified_copy',side_effect=rename) as op:
            with self.assertRaises(m.ReplaceConflictError): self.do_replace()
        op.assert_called_once()
        self.assertEqual(self.path.with_name('before.bin').read_bytes(),self.data)


import json
class Lab(unittest.TestCase):
    def test_optin(self):
        opt=m.x_options({})
        for k in ('safe','selective','adaptive','delay','auto','schedule'):self.assertFalse(opt[k])
        self.assertRaises(ValueError,m.x_options,dict(hours=0))
    def test_exclude(self):
        o=m.x_options(dict(safe=True,exclude='D:/Data;.bin'))
        for p in (r'D:\data\x',r'C:\a.BIN',r'C:\Windows\System32\config\SYSTEM',r'C:\a.ost',r'C:\test.vhdx',r'C:\sgr20.sqlite-wal'):
            self.assertTrue(m.x_excluded(p,o))
        self.assertFalse(m.x_excluded(r'D:\Data2\x',o))
    def test_bucket(self):
        self.assertEqual([m.x_bucket(i*2**20) for i in [1,16,64,256,1024]],[0,1,2,3,4])
    def test_reference(self):
        self.assertEqual(m.x_reference([500,0,float('nan')],600),600)
        self.assertEqual(m.x_reference([100,300,200,400,900],600),200)
    def test_score(self):
        self.assertEqual(m.x_score(120,100,[120],100,None,False,False),0)
        self.assertEqual(m.x_score(0,0,[0],100,100,True,False),100)
    def test_range(self):
        b=4*2**20
        self.assertEqual(m.x_ranges([(0,b,100),(b,b,1),(2*b,b,2),(3*b,4,0)],99,b*3+4,b),[[b,3*b]])
    def test_extent(self):
        self.assertEqual(m.x_clip([(0,3,50),(3,4,30)],[[2,6]]),[(2,1,52),(3,3,30)])
        self.assertRaises(m.SourceModifiedError,m.x_clip,[(0,1,50)],[[0,3]])
    def test_align(self):
        self.assertEqual(m.x_clusters([[1,1025],[2049,5101]],5101,4096),[[0,2]])
        for spans in ([],[[-1,1]],[[2,1]],[[0,11]]):self.assertRaises(ValueError,m.x_clusters,spans,10,4)
    def test_map(self):
        self.assertEqual(m.x_blocks_to_map([(0,8,7),(8,4,3)],[(0,2,34),(2,1,20)],4,2048),[[34,7],[35,7],[20,3]])
    def test_queue(self):
        o=m.x_options(dict(safe=True))
        vol=dict(fs_type='NTFS',drive_type=3,vol_guid='Q',final_path='C:\\',phys_nums=[1],real_root='C:\\')
        raw=dict(apply=True,use_dry_queue=True,block_mb=4)
        meta=dict(protected=True,safe=True,disk='Q',block_mb=4)
        m.x_preflight(o,raw,meta,vol,'en')
        self.assertEqual(raw['method'],'move')
        self.assertTrue(raw['verify_move_sha'])
        for changes in (dict(stopped=True),dict(safe=False),dict(disk='P'),dict(block_mb=8),dict(selective=True)):
            self.assertRaises(ValueError,m.x_preflight,o,raw,dict(meta,**changes),vol,'en')
        self.assertRaises(ValueError,m.x_preflight,o,dict(raw,full_refresh=True),meta,vol,'en')
    def test_load(self):
        self.assertTrue(m.x_busy(dict(busy=92,read_ms=24)))
        self.assertFalse(m.x_busy(dict(queue=0,busy=20)))
        self.assertTrue(m.x_busy(dict(queue=3)))
    def test_health(self):
        for d in [dict(media_errors=1),dict(crit_warning=1),dict(avail_spare=4,avail_spare_thresh=10)]:
            self.assertTrue(m.x_health(d))
        self.assertFalse(m.x_health(dict(health_pct=50)))
        self.assertFalse(m.x_health(dict(health_pct=99)))
    def test_power_stop(self):
        stop=threading.Event();stop.set()
        with patch.object(m._X,'run',NS(opt={'battery':True},power_at=0,log=Mock()),create=True),patch.object(m,'x_power',return_value=True):
            self.assertRaises(m.StopRequested,m.x_check,stop,None)
    def test_move_ranges(self):
        k=Mock();k.CreateFileW.return_value=5
        v=NS(max_chunk_clusters=8,find_free_run=lambda n,*a:(200,n),cluster_size=4096,h_vol=8)
        with patch.multiple(m,kernel32=k,get_file_extents=lambda h:[(0,100,10)]):
            b,r=m.move_file_via_ntfs('fake',v,threading.Event(),threading.Event(),[0],spans=[[2,6]])
        self.assertEqual(b,16384)
        k.DeviceIoControl.assert_called_once()
        data=k.DeviceIoControl.call_args.args[2]._obj
        self.assertEqual((data.StartingVcn,data.ClusterCount),(2,4))
    def test_pdh(self):
        c=m.XLoad(0)
        try:self.assertIsInstance(c.sample(),dict)
        finally:c.close()

class LabWorker(unittest.TestCase):
    setUp=Audit.setUp
    worker=Audit.worker
    def setup20(self,**changes):
        self.enterContext(patch.multiple(m,x_cluster_size=lambda _:4096,x_bitlocker=lambda _: "",x_smart=lambda _:dict(temp_c=38,health_pct=99)))
        return dict(x20=m.x_options(dict(battery=False,**changes)),disk20='C:\\',real_root='C:\\',method='replace')
    def test_lab_scan(self):
        self.worker(**self.setup20(adaptive=True),apply=False,full_refresh=False)
        self.assertEqual(len(self.api.lab_view()['items']),1,self.api._status)
        self.assertEqual(len(self.api._last_dry_candidates),1)
        self.assertFalse(self.move.called or self.replace.called)
    def test_lab_apply(self):
        self.k.GetTickCount64.return_value=10000; self.worker(**self.setup20(delay=True,reboot=True))
        r=self.api.lab_view()
        self.assertEqual(len(r['due']),3,self.api._status)
        self.assertFalse(r['journal'])
        self.assertEqual(len(self.api.lab_trend(r['items'][0]['id'])),1)
        self.assertTrue(Path(self.api.lab_export(r['run']['id'])).is_file())
    def test_diagnostic(self):
        self.api._opt20['diagnostic']=True
        self.assertFalse(self.api.run_trim('C:\\')['ok'])
        self.assertFalse(self.api.start_job({'apply':True})['ok'])
    def test_smart_abort(self):
        # Match the normalized internal method passed by JobAPI for V4.
        cfg=dict(self.setup20(safe=True), method='move', verify_move_sha=True)
        with patch.object(m,'x_smart',return_value={}):self.worker(**cfg)
        self.assertFalse(self.move.called or self.replace.called)
        self.assertIn('SMART',self.api._status)
    def test_schedule(self):
        m.resolve_volume_info.return_value=dict(drive_type=3,vol_guid='V')
        self.assertTrue(self.api.lab_save(dict(schedule=True),dict(target=self.api._data_dir,apply=True,auto_trim=True))['ok'])
        with m.closing(m.x_db(self.api)) as db:
            db.execute('update plan set epoch=0');db.commit()
        with patch.object(self.api,'_launch20') as launch:
            self.api.lab_tick()
            cfg=launch.call_args.args[0]
            self.assertFalse(cfg['apply'] or cfg['auto_trim'])
    def test_scheduled_no_queue_overwrite(self):
        self.api._last_dry_meta={'target':'old'}
        self.worker(**self.setup20(),apply=False,full_refresh=False,xmode='SCHEDULE')
        self.assertEqual(self.api._last_dry_meta['target'],'old')
    def test_excluded_worker(self):
        self.worker(**self.setup20(exclude='a'))
        self.assertFalse(self.move.called or self.replace.called)
    def test_selective_scan(self):
        self.st.st_size=8*2**20
        self.files.return_value=[(self.files.return_value[0][0],self.st.st_size,1,0,0,1)]
        self.st.st_dev=1
        def read(*a,**kw):
            m._X.run.blocks=[(0,4*2**20,300),(4*2**20,4*2**20,1300)]
            return (500,300,0,8*2**20,None)
        self.scan.side_effect=read
        with patch.object(m,'confirm_slow_zone',return_value=300):
            cfg=dict(self.setup20(selective=True), method='move', verify_move_sha=True)
            self.worker(**cfg,apply=False,full_refresh=False,no_jitter=False)
        self.assertTrue(self.api._last_dry_candidates,self.api._status)
        self.assertEqual(self.api._last_dry_candidates[0]['ranges'],[[0,4*2**20]])

class LabIO(unittest.TestCase):
    setUp=WindowsIO.setUp
    def session(self):
        self.enterContext(patch.multiple(m,get_app_dir=lambda:str(self.path.parent),atexit=Mock(),is_admin=lambda:False,x_smart=lambda _: {},x_bitlocker=lambda _:''))
        self.api=m.RefreshBackendAPI()
        cfg=dict(target=str(self.path.parent),x20=m.x_options({'battery':False}),disk20='D',real_root=self.path.anchor,apply=True,block_mb=1,method='replace',threshold=100)
        r=m.XRun(self.api,cfg,None)
        self.addCleanup(r.finish,{},'done')
        return r
    def test_automatic_stop(self):
        r=self.session()
        r.opt['stop_low']=True
        for i in range(10):
            self.assertFalse(self.api._stop_event.is_set())
            r.begin(str(self.path),'replace',1,i)
            r.complete(dict(path=str(self.path),size=1,mtime_ns=i,sha_verified=True,before_avg=100,after_avg=104))
        self.assertTrue(self.api._stop_event.is_set())
    def test_read_map(self):
        r=self.session();r.start_capture()
        m.scan_file_blocks(*self.args)
        self.assertEqual(len(r.blocks),3)
        self.assertGreater(r.cs,0)
        self.assertTrue(r.ext)
    def test_identity(self):
        st=os.lstat(self.path)
        with m.x_locked(self.args[0],m.x_fingerprint(st)):
            self.assertRaises(m.SourceModifiedError,m.x_guard,self.args[0],[])
    def test_recover(self):
        r=self.session()
        r.disk=x_disk_id_for_test=m.x_disk_id(m.resolve_volume_info(str(self.path.parent)))
        self.assertTrue(x_disk_id_for_test)
        r.begin(str(self.path),'replace',len(self.data),1)
        bak=self.path.with_name('backup.ssdrefresh.bak');bak.write_bytes(b'old')
        r.phase('REPLACING',bak=str(bak))
        self.assertEqual(len(self.api.lab_recover(r.jid,'compare')['copies']),2)
        denied=self.api.lab_recover(r.jid,'restore','bak')
        self.assertTrue(denied.get('fragment'),denied)
        self.assertNotIn('out',denied)
        out=self.api.lab_recover(r.jid,'fragment','bak')['out']
        self.assertEqual(Path(out).read_bytes(),b'old')
        self.assertEqual(self.path.read_bytes(),self.data)
        self.assertTrue(bak.exists())
    def test_close_only_unverified_identity(self):
        r=self.session()
        st=self.path.stat()
        for stage in ['UNVERIFIED_IDENTITY','PENDING_VERIFY']:
            r.begin(str(self.path),'move',st.st_size,st.st_mtime_ns)
            r.phase(stage,reason='final_identity_unverified',sha=None)
            self.assertTrue(self.api.lab_recover(r.jid,'dismiss')['ok'])
            entry=r.db.execute('select stage,closed from journal where id=?',(r.jid,)).fetchone()
            self.assertEqual(tuple(entry),('DISMISSED_UNVERIFIED',1))
        for reason,sha in [('sha_mismatch',None),('final_identity_unverified','abc'),('mapping_error',None)]:
            r.begin(str(self.path),'move',st.st_size,st.st_mtime_ns)
            r.phase('PENDING_VERIFY',reason=reason,sha=sha)
            self.assertIn('error',self.api.lab_recover(r.jid,'dismiss'))
        self.assertEqual(self.path.read_bytes(),self.data)

    def test_pending_manual(self):
        r=self.session()
        st=self.path.stat()
        r.begin(str(self.path),'move',st.st_size,st.st_mtime_ns)
        r.phase('PENDING_VERIFY',identity=m.x_fingerprint(st),sha=hashlib.sha256(self.data).hexdigest())
        volume=m.resolve_volume_info(str(self.path.parent))
        with patch.object(m,'resolve_volume_info',return_value=dict(volume,vol_guid='D')):
            result=self.api.lab_recover(r.jid,'verify_v2')
        self.assertTrue(result.get('ok'),result)
        self.assertTrue(m.load_done_log(self.api._log_path,1000,False))
        self.assertEqual(self.data,self.path.read_bytes())
        self.assertEqual(self.path.stat().st_mtime_ns,st.st_mtime_ns)
    def test_real_handle_snapshot(self):
        snap=m.x_fingerprint(self.path.stat())
        with m.x_locked(self.args[0],snap) as h:
            m.check_move_handle(h,snap)
            areas=m.get_file_extents(h)
            self.assertTrue(areas)
            self.assertEqual(m.span_matches(areas,areas),sum(n for v,n,l in areas))
            with self.assertRaises(m.SourceModifiedError):
                m.check_move_handle(h,[snap[0],"0",*snap[2:]])
    def test_locked_sha(self):
        st=self.path.stat()
        with m.x_locked(self.args[0],m.x_fingerprint(st)) as h:
            self.assertTrue(m.is_valid_handle(h))
            self.assertEqual(m.scan_file_blocks(*self.args,compute_sha=True)[4],hashlib.sha256(self.data).hexdigest())
            self.assertRaises(PermissionError,self.path.open,'r+b')
    def test_journal_replace(self):
        r=self.session()
        r.begin(str(self.path),'replace',len(self.data),1)
        m.refresh_single_file_replace(self.args[0],len(self.data),self.path.stat().st_file_attributes,*self.args[1:])
        self.assertEqual([x[0] for x in r.current['events']],['DISCOVERED','SCANNED','COPYING','VERIFIED','REPLACING','REPLACED'])
    def test_report_escape(self):
        r=self.session()
        r.save('<script>',1,1,5,4,4,'ok');r.db.commit()
        self.assertIn('&lt;script&gt;',m.x_report_html(r.db,r.id,'cs'))


class Protected(unittest.TestCase):
    setUp=Audit.setUp
    setUp=Audit.setUp
    worker=Audit.worker
    setup20=LabWorker.setup20
    def protected(self,changed=False,missing=False,fast=False):
        cfg=self.setup20(selective=True,safe=True)
        self.st.st_dev=1;self.st.st_file_attributes=0;self.st.st_size=N
        self.k.CreateFileW.return_value=5
        self.move.return_value=(4*2**20,False)
        m.resolve_volume_info.return_value={'real_root':'C:\\'}
        m.query_drive_telemetry.return_value=dict(temp_c=30,health_pct=98)
        if missing:self.scan.side_effect=OSError('Denied')
        identity=m.x_fingerprint(self.st)
        if changed:identity[1]='42'
        c=dict(path=r'C:\test\a',win_path=m.to_win32_path(r'C:\test\a'),identity=identity,ranges=[[0,4*2**20]],size=N,mtime_ns=1,avg=10,p5=1)
        cfg.update(method='move',use_dry_queue=True,dry_all_candidates=[c],dry_run_order=[0],dry_meta={'threshold':1000},verify_move_sha=True,no_jitter=False,full_refresh=False,thermal_guard=True)
        with patch.object(m,'confirm_slow_zone',return_value=2000 if fast else 5):
            self.worker(**cfg)
        self.replace.assert_not_called()
    def test_strict_success(self):
        self.protected()
        self.assertTrue(self.move.called,self.api._status)
        self.assertEqual(self.move.call_args.kwargs['spans'],[[0,1024]])
        self.assertEqual(self.api._stats['refreshed_bytes'],4*2**20)
        self.assertEqual(self.api.lab_view()['journal'],[])
    def test_strict_changed(self):
        self.protected(changed=True);self.move.assert_not_called()
    def test_strict_missing_sha(self):
        self.protected(missing=True);self.move.assert_not_called()
    def test_strict_fast(self):
        self.protected(fast=True);self.move.assert_not_called()



class NativeLab(unittest.TestCase):
    setUp=WindowsIO.setUp
    session=LabIO.session
    def test_find_artifacts(self):
        r=self.session()
        bak=self.path.with_name('backup.ssdrefresh.bak');bak.write_bytes(b'old')
        self.assertIn(str(bak),self.api.lab_find(str(self.path.parent))['matches'])
    def test_recheck(self):
        r=self.session()
        st=self.path.stat()
        r.before_file(str(self.path),len(self.data))
        r.begin(str(self.path),'replace',len(self.data),st.st_mtime_ns)
        r.opt['delay']=True
        r.complete(dict(path=str(self.path),size=len(self.data),mtime_ns=st.st_mtime_ns,sha256=hashlib.sha256(self.data).hexdigest(),sha_verified=True,before_avg=45))
        row=dict(r.db.execute('select * from due limit 1').fetchone())
        with patch.object(m,'resolve_volume_info',return_value={'vol_guid':'D'}):
            r.recheck([row],self.args[1],2**20)
        self.assertEqual(r.db.execute('select done from due where id=?',(row['id'],)).fetchone()[0],1)
        self.assertEqual(self.data,self.path.read_bytes())
    def test_interval(self):
        r=self.session();r.opt['interval']=1
        r.save(str(self.path),1,1,100,60,101,'refreshed')
        self.assertFalse(r.before_file(str(self.path),1))
    def test_dry_native(self):
        folder=self.path.parent
        target=folder/'input'
        target.mkdir()
        (target/'test.bin').write_bytes(self.data)
        with patch.multiple(m,get_app_dir=lambda:str(folder),atexit=Mock(),is_admin=lambda:False,x_smart=lambda _: {},x_bitlocker=lambda _:'',set_prevent_sleep=Mock(),acquire_physical_disk_mutexes=lambda _:(None,True,None)):
            a=m.RefreshBackendAPI()
            a._opt20.update(battery=False)
            with patch.object(a,'_ez_volume_info',return_value={'system':False}):
                result=a.start_job(dict(target=str(target),method='replace',threshold=999999,block_mb=1,apply=False,min_size_mb=0,anti_jitter=False))
            self.assertTrue(result['ok'],result)
            a._worker_thread.join(20)
            self.assertFalse(a._running)
            v=a.lab_view()
            self.assertEqual(len(v['items']),1,a._status)
            self.assertTrue(any(v['cells']))
            self.assertEqual((target/'test.bin').read_bytes(),self.data)
            self.assertEqual(len(list(target.iterdir())),1)
            self.assertTrue(a._last_dry_candidates)
            b=m.RefreshBackendAPI()
            self.assertTrue(b._last_dry_candidates[0]['metrics']['cells'])



class Categories(unittest.TestCase):
    def test_categories(self):
        cases={'db':'a.sqlite-wal','vhd':'a.VHDX','vm':'snapshot.vmrs','mail':'a.ost',
               'browser':r'AppData\Local\Google\Chrome\User Data\Default\Cookies',
               'registry':r'Windows\System32\config\SYSTEM','updates':r'Windows\SoftwareDistribution\Download\a'}
        for key in cases:
            opt=dict(m.X_DEFAULTS,excluded_groups=[key])
            for group,p in cases.items():
                self.assertEqual(m.x_excluded('D:\\'+p,opt),group==key,(key,p))
                self.assertTrue(m.x_excluded('D:\\'+p,dict(opt,safe=True)))
            self.assertFalse(m.x_excluded(r'D:\photos\a.jpg',opt))
    def test_legacy(self):
        self.assertEqual(len(m.selected_exclusions(dict(system_exclusions=True))),7)
    def test_partial(self):
        self.assertEqual(m.selected_exclusions(dict(excluded_groups=['vm','vm','bad'])),['vm'])

class NewFeatures(unittest.TestCase):
    def test_map(self):
        regions=m.region_details([(0,4096,100)],[(0,1,1)],4096,4096*8192,200)
        for res in (512,2048,8192):
            for mode in ('age','speed','latency','slow','gain','refresh'):
                row=dict(status='refreshed',mtime='0',ts=100,avg=10,after=20)
                self.assertEqual(len(list(m.project_regions(row,dict(regions=regions),res,mode))),1)
    def test_recommend(self):
        c=dict(avg=300,p5=200,metrics=dict(threshold=1000,repeat=True))
        self.assertTrue(m.recommend_file(c))
        c['metrics']['busy']=True
        self.assertFalse(m.recommend_file(c))
    def test_versions(self):
        self.assertGreater(m.release_version('v11.1'),m.release_version('v10.0'))
        self.assertRaises(ValueError,m.release_version,'v11.1-alpha')
    def test_block_download(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(m,'latest_release',side_effect=RuntimeError('invalid')):
                self.assertRaises(RuntimeError,m.verified_download,'v15.1',folder)
            self.assertFalse(list(Path(folder).iterdir()))
    def test_gain(self):
        row=dict(avg=50,after=100,size=4096,after_avg=100)
        self.assertEqual(m.outcome([row])['improved'],4096)
    def test_low(self):
        with tempfile.TemporaryDirectory() as folder,m.closing(m.x_db(NS(_data_dir=folder))) as db:
            for i in range(2):
                db.execute("insert into files(disk,path,size,mtime,status,avg,after) values('A','P',1,'3','refreshed',50,51)")
            self.assertTrue(m.low_gain_history(db,'A','P',1,3))
            self.assertFalse(m.low_gain_history(db,'A','P',1,4))

class Methods(unittest.TestCase):
    def test_select_recommended(self):
        self.api._review=dict(mode='DRY-RUN',id='r')
        self.api._last_dry_meta=dict(target='test')
        self.api._last_dry_candidates=[dict(path=str(i),avg=v,p5=v,size=100,metrics=dict(threshold=500,repeat=True)) for i,v in enumerate([20,480])]
        report=self.api.review_result()
        self.assertEqual(report['recommended'],1)
        self.api.review_result('recommended',report['version'])
        self.assertEqual([x['enabled'] for x in self.api._last_dry_candidates],[True,False])
        self.assertIn('error',self.api.review_result('all',report['version']))

    def test_ez_volume(self):
        m.resolve_volume_info.return_value={'vol_guid':'os'}
        self.assertTrue(self.api._ez_volume_info({'vol_guid':'OS'})['system'])
        self.assertFalse(self.api._ez_volume_info({'vol_guid':'data'})['system'])
        self.assertIn("error",self.api._ez_volume_info({}))
    def test_ez_changed(self):
        m.resolve_volume_info.return_value=dict(real_root='D:'+os.sep,vol_guid='os',drive_type=3,final_path='D:'+os.sep,phys_nums=[1],fs_type='NTFS')
        for method,guid in [('replace','OS'),('safe','DATA')]:
            r=self.api.start_job(dict(target=self.api._data_dir,method=method,ez_defaults=True,ez_guid=guid))
            self.assertFalse(r['ok'])
            self.assertIn('Target changed',r['error'])
    def test_ez_scan(self):
        m.resolve_volume_info.return_value=dict(real_root='D:'+os.sep,vol_guid='os',drive_type=3,final_path='D:'+os.sep,phys_nums=[1],fs_type='NTFS')
        r=self.api.start_job(dict(target=self.api._data_dir,method='safe',ez_defaults=True,ez_guid='OS'))
        self.assertTrue(r['ok'],r)
        c=m.threading.Thread.call_args.kwargs['args'][0]
        self.assertTrue(c['x20']['safe'])
        self.assertEqual(c['method'],'move')

    def test_persistence(self):
        raw=dict(method='move',system_exclusions=False,excluded_groups=['mail','vm'])
        self.api.save_config(raw)
        self.assertEqual(self.api.save_custom_profile('opt',raw)['profiles']['opt'],raw)
        self.assertEqual(m.RefreshBackendAPI()._config_data['last']['excluded_groups'],raw['excluded_groups'])
    def test_skip(self):
        self.worker(x20=dict(m.X_DEFAULTS,battery=False,excluded_groups=['mail']),disk20='D',real_root='D:\\',method='replace')
        self.assertTrue(self.replace.called)
        self.files.return_value=[(r'C:\test\mail.pst',N,1,0,0,1)]
        self.replace.reset_mock()
        self.worker(x20=dict(m.X_DEFAULTS,battery=False,excluded_groups=['mail']),disk20='D',real_root='D:\\',method='replace')
        self.replace.assert_not_called()
    worker=Audit.worker

    setUp=Audit.setUp
    def test_reset(self):
        self.api._opt20.update(diagnostic=True,schedule=True,selective=True)
        self.api._config_data['profiles']['test']={'method':'move'}
        r=self.api.reset_defaults()
        self.assertTrue(r['ok'])
        a=m.RefreshBackendAPI()
        self.assertTrue(a._opt20['diagnostic'])
        self.assertFalse(a._opt20['schedule'] or a._opt20['selective'])
        self.assertEqual(a._config_data['last']['method'],'safe')
        self.assertIn('test',a._config_data['profiles'])
    def test_protection(self):
        self.api._opt20.update(auto=True)
        m.resolve_volume_info.return_value=dict(real_root='D:'+os.sep,vol_guid='vol',drive_type=3,final_path='D:'+os.sep,phys_nums=[1],fs_type='NTFS')
        r=self.api.start_job(dict(target=self.api._data_dir,method='safe',anti_jitter=False,auto_trim=True,ignore_log=True,verify_move_sha=False,thermal_max_c=90))
        self.assertTrue(r['ok'],r)
        c=m.threading.Thread.call_args.kwargs['args'][0]
        self.assertTrue(c['verify_move_sha'] and c['thermal_guard'] and c['x20']['smart_guard'])
        self.assertFalse(c['auto_trim'] or c['ignore_log'] or c['no_jitter'])
        self.assertEqual(c['thermal_max_c'],70)
    def test_profiles(self):
        for method,switches in m.METHOD_SWITCHES.items():
            raw=dict(switches,method=method)
            self.api.save_config(raw)
            self.assertEqual(self.api.save_custom_profile(method,raw)['profiles'][method],raw)
            for k,v in raw.items():self.assertEqual(self.api._config_data['last'][k],v)
if __name__=='__main__': unittest.main(verbosity=2)
