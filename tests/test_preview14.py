"""Fault injection for the v14 worker, scheduler and native tray."""
import ctypes
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import test_v100 as base

m, N = base.m, base.N
native_move = m.move_file_via_ntfs


class Preview(unittest.TestCase):
    worker = base.Audit.worker
    setup20 = base.LabWorker.setup20

    def setUp(self):
        base.Audit.setUp(self)
        self.st.st_size = N
        self.k.CreateFileW.return_value = 5

    def test_selective_retest(self):
        cfg = dict(self.setup20(selective=True), method='move', verify_move_sha=True)
        with patch.object(m,'x_verified_ranges',side_effect=OSError('read failed')) as retry:
            self.worker(**cfg,apply=False,full_refresh=False,no_jitter=False)
        retry.assert_called_once()
        self.assertIn('retest_error',Path(self.api._tmp_csv_path).read_text('utf-8-sig'))
        self.assertFalse(self.api._last_dry_candidates)

    def test_selective_final_sample(self):
        cfg = dict(self.setup20(selective=True), method='move', verify_move_sha=True)
        with patch.object(m,'x_smart',side_effect=[dict(temp_c=38,health_pct=99),{}]), \
             patch.object(m,'x_verified_ranges',return_value=[[0,4*2**20]]):
            self.worker(**cfg,apply=False,full_refresh=False,thermal_guard=False)
        self.assertIn('SMART',self.api._status)
        self.assertFalse(self.api._last_dry_candidates)

    def queued_move(self, **kw):
        path=r'C:\test\a'
        candidate=dict(path=path,win_path=path,size=N,mtime_ns=1,identity=m.x_fingerprint(self.st),avg=400,p5=300,enabled=True)
        self.api._last_dry_candidates=[candidate]
        self.worker(**dict(dict(method='move'),**kw),use_dry_queue=True,full_refresh=False,
                    dry_all_candidates=[candidate],dry_run_order=[0],dry_meta=dict(threshold=1000))
        self.assertEqual(self.move.call_count,1)
        self.assertEqual(self.api._stats['refreshed_files'],1)
        self.assertEqual(self.api._stats['report_errors'],1)
        self.assertFalse(self.api._last_dry_candidates)

    def test_committed_csv(self):
        with patch.object(m.RefreshRun,'write_csv_row',side_effect=ctypes.WinError(32)):
            self.queued_move()

    def test_committed_journal(self):
        with patch.object(m.XRun,'complete',side_effect=OSError('journal')):
            self.queued_move(**dict(self.setup20(),method='move'))

    def test_pending_csv(self):
        ok=self.scan.return_value
        self.scan.side_effect=[ok,ctypes.WinError(32),ok]
        self.worker(method='move',verify_move_sha=True,retry_locked=False)
        with patch.object(m.RefreshRun,'write_csv_row',side_effect=ctypes.WinError(32)):
            self.worker(method='move',verify_move_sha=True,retry_locked=True)
        self.assertEqual(self.api._stats['verify_only'],1)
        self.assertEqual(self.api._stats['report_errors'],1)
        self.assertEqual(self.move.call_count,1)
        self.assertEqual(self.scan.call_count,3)

    def test_pre_io_skip(self):
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=N//4096
        ctx.find_free_run.return_value=(400000,1)
        self.move.side_effect=native_move
        with patch.object(m,'get_file_extents',return_value=[(0,N//4096,0)]):
            self.worker(**dict(self.setup20(),method='move'),prefer_contiguous=True)
        self.k.DeviceIoControl.assert_not_called()
        with m.closing(m.x_db(self.api)) as db:
            self.assertEqual(tuple(db.execute('select stage,closed from journal').fetchone()),('ABORTED',1))

    def test_resume_budget(self):
        n=N//4096
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=n//2
        ctx.find_free_run.side_effect=lambda count,lcn,*args:(400000+lcn,count)
        self.move.side_effect=native_move
        self.k.DeviceIoControl.side_effect=[True,m.StopRequested()]
        with patch.object(m,'get_file_extents',side_effect=[[(0,n,0)],[(0,n//2,400000),(n//2,n//2,n//2)]]):
            self.worker(method='move',verify_move_sha=True)
            self.worker(method='move',verify_move_sha=True,max_write_gb=.25)
        self.assertEqual(self.api._stats['tbw_skipped'],1)
        self.assertEqual(self.api._stats['refreshed_bytes'],0)
        self.assertEqual(self.k.DeviceIoControl.call_count,2)

    def test_corrupt_due(self):
        self.k.GetTickCount64.return_value=10000
        self.api._opt20.update(delay=True)
        with m.closing(m.x_db(self.api)) as db:
            for data in ('{"foo":1}','{"target":"x","block":true}','{"target":"x","block":4}'):
                db.execute("insert into due(disk,path,due,boot,data) values('v','p',0,'',?)",(data,))
            db.commit()
        with patch.object(self.api,'_launch20',return_value={'ok':True}) as launch:
            self.assertTrue(self.api.lab_tick()['ok'])
            self.assertEqual(len(launch.call_args.args[2]),1)

    def test_pause_busy_and_stopping(self):
        self.api._running=True
        self.api._job_kind='dry'
        with self.api._lock:
            self.assertTrue(self.api.toggle_pause(tray=True)['busy'])
        self.api._closing=True
        self.assertFalse(self.api.toggle_pause()['ok'])
        self.api._closing=False
        self.api._stop_event.set()
        self.assertFalse(self.api.toggle_pause()['ok'])
        self.assertFalse(self.api._pause_event.is_set())

    def test_tray_rollback(self):
        for fail in ('start','hide'):
            tray=Mock(disposed=False,api=self.api)
            tray.form.IsDisposed=tray.form.Visible=False
            (tray.timer.Start if fail=='start' else tray.form.Hide).side_effect=RuntimeError()
            self.assertFalse(m.WindowsTray.hide(tray))
            tray.timer.Stop.assert_called_once()
            self.assertFalse(tray.icon.Visible)
            tray.form.Show.assert_called_once()

    def test_volume_and_alias(self):
        policy=dict(guid='',method='move',system=True,filters=dict(safe=False,exclude="",excluded_groups=[]))
        with self.assertRaises(m.MoveSafetyStop):
            m.check_write_location(1,policy,False)
        policy['guid']='VOL'
        def final(h,b,size,flags):
            b.value=r'VOL\Data\a'
            return len(b.value)
        self.k.GetFinalPathNameByHandleW.side_effect=final
        with patch.object(m,'_link_names14',return_value=[r'\Data\a',r'\Boot\a']):
            with self.assertRaises(m.ImmovableFileError):
                m.check_write_location(1,policy,False,2)
        with patch.object(m,'_link_names14',return_value=[r'\Data\a',r'\Other\a']):
            m.check_write_location(1,policy,False,2)

    def test_contiguous_guard_survives_retry(self):
        ctx=self.ctx.return_value
        ctx.max_chunk_clusters=512
        ctx.total_clusters=100000
        ctx.prefer_contiguous=True
        ctx.win_clusters=0
        ctx.win_start_lcn=-1
        ctx.find_free_run.side_effect=[(1000,16),(2000,1)]
        self.k.DeviceIoControl.return_value=False
        with patch.object(m,'get_file_extents',return_value=[(0,1024,100)]), \
             patch.object(m.ctypes,'get_last_error',return_value=183):
            with self.assertRaises(m.ImmovableFileError):
                native_move(r'\\?\C:\test.bin',ctx,m.threading.Event(),m.threading.Event(),locked_handle=1)
        self.assertEqual(self.k.DeviceIoControl.call_count,1)

    def test_mounted_system_relative(self):
        vol=dict(final_path=r'D:\mnt\c\Boot',real_root='D:\\mnt\\c\\',vol_guid=r'\\?\Volume{11111111-1111-1111-1111-111111111111}\\')
        with self.assertRaises(ValueError):
            m.target_policy(r'D:\mnt\c\Boot',vol,{'system':True},{'method':'replace','apply':True},dict(m.X_DEFAULTS),'','en')

    def test_probe_bare_drive_and_lab_find_error(self):
        with patch.object(m,'resolve_volume_info',return_value={}):
            res=self.api.probe_drive_threshold('C:')
        self.assertEqual(res['error'],'Unknown volume')
        with tempfile.TemporaryDirectory() as d:
            bad=Path(d)/'a.ssdrefresh.tmp';bad.write_bytes(b'x')
            good=Path(d)/'b.ssdrefresh.tmp';good.write_bytes(b'y')
            orig_scandir=os.scandir
            def wrap_scandir(p):
                cm=orig_scandir(p)
                class It:
                    def __enter__(self):
                        self.it=cm.__enter__();return self
                    def __exit__(self,*a):return cm.__exit__(*a)
                    def __iter__(self):
                        for e in self.it:
                            if e.name=='a.ssdrefresh.tmp':
                                class Bad:
                                    name=e.name;path=e.path
                                    def stat(self,**k):raise PermissionError('denied')
                                yield Bad()
                            else:yield e
                return It()
            with patch.object(m.os,'scandir',side_effect=wrap_scandir):
                found=self.api.lab_find(d)
            self.assertEqual(found['errors'],1)
            self.assertEqual(found['matches'],[str(good)])


class WindowsNames(unittest.TestCase):
    def test_names(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'data.bin'
            path.write_bytes(b'local')
            os.link(path,path.with_name('other.bin'))
            names=m._link_names14(m.to_win32_path(str(path)))
            self.assertEqual({Path(n).name for n in names},{'data.bin','other.bin'})
