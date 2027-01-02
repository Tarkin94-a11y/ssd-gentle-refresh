from pathlib import Path
import tempfile,unittest,os,sys,types,runpy,struct
from unittest.mock import patch,Mock
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
class Paths(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(m,'get_app_dir',return_value=str(self.home)))
        self.enterContext(patch.object(m,'is_admin',return_value=False))
        self.api=m.RefreshBackendAPI()
        self.api._window=Mock()
    def test_synthetic_limits(self):
        def receive(h,cmd,b,n,out,length,ret,unused):
            struct.pack_into('<HH',out,48+266,343,353)
            ret._obj.value=length
            return 1
        d=dict(warn_temp_c=None,crit_temp_c=None,max_temp_c=None)
        with patch.object(m,'kernel32') as k:
            k.DeviceIoControl.side_effect=receive
            m._query_nvme_identify_temp_limits(1,d)
            self.assertEqual((d['warn_temp_c'],d['crit_temp_c']),(70,80))
            m._query_nvme_identify_temp_limits(1,d)
            k.DeviceIoControl.assert_called_once()
    def test_setup(self):
        src=self.home/'example.exe'
        src.write_bytes(b'local sample')
        self.assertTrue(self.api.setup_stable(portable=True)['ok'])
        with patch.object(m,'_app_binary',return_value=src),patch.object(m,'_make_links') as links,patch.object(m.threading,'Timer'):
            res=self.api.setup_stable(True,True)
            self.assertTrue(res['ok'],res)
            self.assertEqual(Path(res['path']).read_bytes(),src.read_bytes())
            links.assert_called_once()
            self.assertIn('error',self.api.setup_stable())
    def test_launch(self):
        exe=self.home/m.STABLE_EXE
        with patch.object(m,'_spawn_app') as spawn:
            child=spawn.return_value
            child.poll.return_value=1
            self.assertFalse(m._launch_checked(exe,self.home,'v12.0',False))
            (self.home/'ready').write_text('v12.0')
            child.wait.return_value=0
            self.assertTrue(m._launch_checked(exe,self.home,'v12.0',False))
            child.poll.return_value=None
            with patch.object(m.time,'sleep'):
                self.assertTrue(m._launch_checked(exe,self.home,'v12.0',True))
            self.assertFalse(m._launch_checked(exe,self.home,'v12.0',True,0))
    def test_worker(self):
        self.enterContext(patch.object(m,'check_publisher12',return_value=None))  # synthetic signed-update fixture
        exe=self.home/m.STABLE_EXE
        exe.write_bytes(b'old')
        new=self.home/'candidate.exe'
        new.write_bytes(b'new')
        info=dict(m._binary_info(new),newer=True,tag='v17.0')
        stage=m._stage_update(exe,info,new)
        with patch.object(m,'_app_binary',return_value=stage/'Previous.exe'),patch.object(m,'latest_release',return_value=info),patch.object(m,'_launch_checked',return_value=True):
            self.assertRaises(ValueError,m._update_worker,'v17.0','bad','restart','keep')
            self.assertRaises(ValueError,m._update_worker,'v17.0',info['sha256'],'bad','keep')
            m._update_worker('v17.0',info['sha256'],'restart','keep')
            self.assertEqual(exe.read_bytes(),b'new')
            self.assertTrue((stage/'success.json').is_file())
            self.assertRaises(ValueError,m._update_worker,'v17.0',info['sha256'],'restart','keep')
    def test_files(self):
        f=str(self.home/'missing')
        with patch.object(os,'startfile') as start,patch.object(m.subprocess,'Popen') as launch:
            self.assertFalse(self.api.reveal_in_explorer('')['ok'])
            self.assertFalse(self.api.reveal_in_explorer(f+'/missing')['ok'])
            self.assertTrue(self.api.reveal_in_explorer(f)['ok'])
            start.assert_called_once()
            Path(f).write_bytes(b'test')
            self.assertTrue(self.api.reveal_in_explorer(f)['ok'])
            launch.assert_called_once()
            launch.side_effect=OSError()
            self.assertFalse(self.api.reveal_in_explorer(f)['ok'])
        self.api._window.create_file_dialog.return_value=[str(self.home)]
        self.assertEqual(self.api.browse_folder(''),str(self.home))
        self.api._window.create_file_dialog.return_value=None
        self.assertIsNone(self.api.browse_folder(''))
        self.api._window=None
        self.assertIsNone(self.api.browse_folder(''))
    def test_active(self):
        drives=[dict(drive='X:\\'),dict(drive='Y:\\')]
        with patch.object(m,'get_local_drives_info',return_value=drives):
            self.assertEqual(self.api.refresh_telemetry('Y:\\')['active'],drives[1])
            self.assertIsNone(self.api.refresh_telemetry('Z:\\')['active'])
    def test_order(self):
        a,b=dict(path='b',size=2,avg=10,p5=1),dict(path='a',size=1,avg=9,p5=3)
        for k in ['avg_asc','p5_asc','size_desc','size_asc','path_asc','keep']:
            self.assertEqual(m.sort_dry_candidates([a,b],k)[0],a if k in ['p5_asc','size_desc','keep'] else b)
    def test_point(self):
        def agree(n):
            self.api.point_decision(self.api._point_question,True)
            return False
        with patch.object(self.api._stop_event,'wait',side_effect=agree):
            self.assertTrue(self.api._allow_without_point113())
        self.api._stop_event.set()
        self.assertFalse(self.api._allow_without_point113())
        self.assertIsNone(self.api._point_question)
