from unittest.mock import patch,Mock,MagicMock
import unittest,os,sys,runpy,tempfile,threading,types,io,ctypes,json
from pathlib import Path
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
class Edges(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(m,'get_app_dir',return_value=str(self.home)))
        self.enterContext(patch.object(m,'is_admin',return_value=False))
        self.enterContext(patch.object(m,'set_prevent_sleep'))
        self.a=m.RefreshBackendAPI()
        self.a._window=MagicMock()
    def test_bad_jobs(self):
        target=str(self.home)
        with patch.object(m.threading,'Thread') as t,patch.object(m,'resolve_volume_info',return_value=dict(real_root='X:\\',vol_guid='guid',phys_nums=[1],fs_type='NTFS',drive_type=3)),patch.object(self.a,'_ez_volume_info',return_value=dict(guid='guid',system=True)),patch.object(m,'profile12',return_value=None):
            for bad in [dict(threshold=0),dict(block_mb=257),dict(thermal_max_c=20),dict(max_write_gb=1e15),dict(min_size_mb=1e31),dict(block_mb='NaN'),dict(game_root=target,apply=True),dict(ez_defaults=True,calibrated12=True),dict(windows113={},apply=True),dict(windows113=dict(before=True,guid='guid'),apply=True)]:
                result=self.a.start_job(dict(dict(target=target,method='replace'),**bad))
                self.assertFalse(result['ok'],(bad,result))
            self.assertFalse(self.a.start_job(dict(target=str(self.home/'none')))['ok'])
            self.assertFalse(self.a._starting)
            t.assert_not_called()
    def test_scope_and_repeat(self):
        run=types.SimpleNamespace(blocks=[(0,4096,1),(4096,4096,2)],opt={'repeat_blocks':True},api=self.a)
        with patch.object(m,'confirm_slow_zone',side_effect=[1,2000,1,1]):
            self.assertEqual(m.x_verified_ranges(run,'test',None,4096,1000),[[4096,8192]])
        self.a._stop_event.set()
        self.assertRaises(m.StopRequested,m.x_verified_ranges,run,'test',None,4096,1000)
    def test_metadata(self):
        with patch.object(m,'kernel32') as k:
            k.GetFileAttributesW.return_value=1
            m.restore_file_attrs_preserving_extra('dummy',0)
            k.SetFileAttributesW.assert_called_with('dummy',m.FILE_ATTRIBUTE_NORMAL)
            k.SetFileAttributesW.return_value=0
            self.assertRaises(OSError,m.restore_file_attrs_preserving_extra,'dummy',2)
            k.GetFileAttributesW.return_value=m.INVALID_FILE_ATTRIBUTES
            self.assertRaises(OSError,m.restore_file_attrs_preserving_extra,'dummy',1)
        with patch.object(m,'kernel32',None):
            self.assertIsNone(m.restore_file_attrs_preserving_extra('dummy',0))
    def test_recheck_failures(self):
        db=self.enterContext(m.closing(m.x_db(self.a)))
        path=self.home/'a.bin'
        path.write_bytes(b'abc')
        st=path.stat()
        run=object.__new__(m.XRun)
        run.api,run.db,run.data,run.opt=self.a,db,{},{'safe':False}
        run.before_file=Mock(return_value=False)
        run.disk='X'
        run.log=Mock()
        def recheck(**args):
            d=dict(size=3,mtime=str(st.st_mtime_ns),sha='abc',manual12=True)
            d.update(args)
            i=db.execute("insert into due(done) values(0)").lastrowid
            run.recheck([dict(id=i,path=str(path),data=json.dumps(d))],None,4096)
            return db.execute('select done from due where id=?',(i,)).fetchone()[0]
        self.assertEqual(recheck(),-1)
        self.assertEqual(recheck(manual12=False),0)
        run.before_file.return_value=True
        with patch.object(m,'resolve_volume_info',return_value=dict(vol_guid='X')),patch.object(m,'scan_file_blocks',return_value=(5,4,0,3,'other')) as scan:
            self.assertEqual(recheck(identity=['bad']),-1)
            self.assertEqual(recheck(size=5),-1)
            with patch.object(m,'is_cloud_entry',return_value=True):
                self.assertEqual(recheck(),-1)
            scan.assert_not_called()
            with self.assertRaises(m.MoveSafetyStop):recheck()
            self.assertEqual(db.execute('select done from due order by id desc limit 1').fetchone()[0],-2)
            self.assertTrue(m.active_hold(db,'X'))
            self.assertEqual(run.data['recheck_mismatch'],1)
        self.assertEqual(path.read_bytes(),b'abc')
    def test_trim_cancellation(self):
        vol=dict(phys_nums=[1],vol_guid='X',drive_type=3,fs_type='NTFS',real_root='X:\\',final_path='X:\\',is_ready=True)
        self.enterContext(patch.object(m,'resolve_volume_info',return_value=vol))
        self.enterContext(patch.object(m,'system32_113',return_value='X:\\Windows\\System32'))
        with patch.object(m.subprocess,'Popen') as launch:
            self.a._stop_event.set()
            self.a._worker_trim('X:',vol)
            launch.assert_not_called()
            self.a._stop_event.clear()
            proc=Mock(stdout=io.BytesIO(b'line'))
            proc.wait.side_effect=[0,TimeoutError()]
            proc.poll.return_value=None
            def setup(*a,**k):
                self.a._stop_event.set()
                return proc
            launch.side_effect=setup
            with patch.object(self.a,'_terminate_active_trim') as abort:
                self.a._worker_trim('X:',vol)
                abort.assert_called_once()
            self.assertFalse(self.a._running)
    def test_webview_errors(self):
        view=MagicMock()
        fake=MagicMock(_theme='light',_admin_mode=False)
        exe=self.home/m.STABLE_EXE
        stage=self.home/('sgr20.update-'+'1'*32)
        stage.mkdir()
        with patch.dict(sys.modules,webview=view),patch.object(m,'user32') as user,patch.object(m,'RefreshBackendAPI',return_value=fake),patch.object(m.tempfile,'gettempdir',return_value=str(self.home)),patch.object(m.ctypes,'windll') as win,patch.object(m.threading,'Thread'),patch.object(m,'_app_binary',return_value=exe),patch.object(sys,'argv',['candidate','--sgr-probe',stage.name]),patch.dict(os.environ,{}):
            win.shcore.SetProcessDpiAwareness.side_effect=OSError()
            win.shell32.SetCurrentProcessExplicitAppUserModelID.side_effect=OSError()
            user.SystemParametersInfoW.side_effect=OSError()
            fake._after_exit.side_effect=OSError()
            view.start.side_effect=[OSError(),TypeError(),OSError()]
            for _ in range(2):
                self.assertRaises(SystemExit,m.main)
            self.assertEqual(fake._update_stage,stage)
            user.MessageBoxW.assert_not_called()
            sys.argv[2]='wrong'
            self.assertRaises(ValueError,m.main)
            sys.argv[2]='sgr20.update-'+'2'*32
            self.assertRaises(ValueError,m.main)
    def test_clipboard_outcomes(self):
        with patch.object(m,'user32') as u,patch.object(m,'kernel32') as k:
            for fn in [u.EmptyClipboard,k.GlobalAlloc,k.GlobalLock]:
                fn.return_value=0
                self.assertFalse(self.a.copy_to_clipboard('test')['ok'])
                fn.return_value=1
        with patch.object(m,'user32',None):
            self.assertFalse(self.a.copy_to_clipboard('test')['ok'])
    def test_unavailable_exe(self):
        self.assertRaises(ValueError,m._app_binary)
        with patch.object(sys,'frozen',True,create=True):
            with patch.object(m,'is_admin',return_value=True):
                self.assertRaises(PermissionError,m._app_binary)
            with patch.object(sys,'executable',str(self.home/'missing.exe')):
                self.assertRaises(ValueError,m._app_binary)
            self.assertEqual(m._app_binary(),Path(sys.executable))
    def test_bad_catalog(self):
        with patch.object(m,'game_guard',return_value=False):
            self.assertFalse(self.a.game_selection([]).get('game_root'))
        with patch.object(m,'_app_binary',return_value=self.home/'other.exe'):
            self.assertIn('error',self.a.install_update('v15.1','a'*64))
        self.a._running=True
        self.assertIn('error',self.a.probe_drive_threshold(str(self.home)))
        self.assertIn('error',self.a.verify_refresh('bad'))
    def test_graph(self):
        points=[dict(id=i,avg=80+i,p5=1 if i==22 else None,status='error' if i%7==3 else 'ok') for i in range(100)]
        for errors in (0,1,3,200):
            subset=m.decimate_points_preserve_dips(points,10,errors)
            self.assertIn(points[22],subset)
            self.assertEqual(subset,sorted(subset,key=lambda p:p['id']))
            if errors>0:self.assertIn(points[3],subset)
        self.assertEqual(m.decimate_points_preserve_dips(points,100),points)
        self.assertTrue(m.decimate_points_preserve_dips(points,99))
    def test_log(self):
        log=self.home/'a.jsonl'
        row=dict(path='game.bin',size=10,mtime_ns=10,after_avg=900,status='refreshed')
        for status in ('refreshed','partial_move','moved_verify_stopped','mapping_error'):
            rows=[row,dict(row,status=status,pre_sha='abc',identity=['test'])]
            log.write_text('\nbad\n[]\n'+ '\n'.join(map(json.dumps,rows)))
            p,q={},{}
            done=m.load_done_log(str(log),700,False,pending=p,partial=q)
            self.assertEqual(bool(done),status=='refreshed')
            self.assertEqual(bool(p),status=='moved_verify_stopped')
            self.assertEqual(bool(q),status=='partial_move')
            self.assertFalse(m.load_done_log(str(log),1500,False))
    def test_transaction_error(self):
        self.enterContext(patch.object(m,'check_publisher12',return_value=None))  # synthetic signed-update fixture
        stable=self.home/m.STABLE_EXE
        stable.write_bytes(b'old')
        new=self.home/'next.exe'
        new.write_bytes(b'new')
        info=dict(m._binary_info(new),newer=True,tag='v15.1')
        with patch.object(m,'_app_binary',return_value=stable),patch.object(m,'latest_release',return_value=info),patch.object(m,'_cached_release',return_value=new),patch.object(m.threading,'Timer',side_effect=RuntimeError('timer')):
            self.assertIn('error',self.a.install_update(info['tag'],'bad'))
            self.assertIn('error',self.a.install_update(info['tag'],info['sha256'],on_exit=True))
            self.a._opt20.update(install_exit=True,auto_download=True,check_updates=True)
            self.assertTrue(self.a.install_update(info['tag'],info['sha256'],on_exit=True)['queued'])
            self.assertIn('timer',self.a.install_update(info['tag'],info['sha256'])['error'])
            self.assertFalse(self.a._closing)
            self.assertIsNone(self.a._install_plan)
            self.assertEqual(stable.read_bytes(),b'old')
