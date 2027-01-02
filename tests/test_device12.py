"""Synthetic device and launcher environments. Windows handles and commands mocked."""
import tempfile,unittest,os,sys,types,runpy,ctypes,threading,winreg
from pathlib import Path
from unittest.mock import Mock,MagicMock,patch
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
class Device(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(m,'get_app_dir',return_value=str(self.home)))
        self.enterContext(patch.object(m,'is_admin',return_value=False))
        self.api=m.RefreshBackendAPI()
        self.enterContext(patch.object(m,'system32_113',return_value=m.system32_113()))
        self.native_kernel32=m.kernel32
        self.k=self.enterContext(patch.object(m,'kernel32'))
        self.u=self.enterContext(patch.object(m,'user32'))
        self.k.DeviceIoControl.return_value=0
        self.k.CreateFileW.return_value=12345
        self.k.GetDriveTypeW.return_value=m.DRIVE_FIXED
        self.k.GetVolumeInformationW.return_value=1
        self.enterContext(patch.object(m,'get_physical_drive_number',return_value=987))
        self.enterContext(patch.object(m.shutil,'disk_usage',return_value=types.SimpleNamespace(total=100,used=75,free=25)))
    def test_bridge_rejections(self):
        with patch.object(m,'get_pcie_link_map',return_value={}):
            d=m.query_drive_telemetry('X:',{},True)
            for fn in [m._query_ata_pass_through,m._query_sat16_smart,m._query_nvme_smart_log02]:
                self.assertFalse(fn(12345,d,[]))
            self.assertFalse(m._query_ata_smart_rcv(12345,1,d,[]))
            m._query_nvme_identify_temp_limits(12345,d)
            self.assertIsNone(d['temp_c'])
            self.assertTrue(self.k.DeviceIoControl.called)
    def test_wmi(self):
        with patch.object(m.subprocess,'run') as command:
            command.return_value.stdout='42,69'
            self.assertEqual(m._query_wmi_temp_cached(987,[]),(42,69))
            self.assertEqual(m._query_wmi_temp_cached(987),(42,69))
            command.assert_called_once()
            command.return_value.stdout='?,?'
            self.assertEqual(m._query_wmi_temp_cached(986,[]),(None,None))
            command.side_effect=OSError('unavailable')
            self.assertEqual(m._query_wmi_temp_cached(985,[]),(None,None))
    def test_partitions(self):
        self.k.GetLogicalDrives.return_value=3<<23
        with patch.object(m,'get_pcie_link_map',return_value={}),patch.object(m,'query_drive_telemetry',return_value=dict(drive='X:\\',model='Sample')) as read:
            drives=m.get_local_drives_info()
            self.assertEqual(len(drives),2)
            read.assert_called_once()
            self.assertEqual(drives[1]['used_pct'],75)
            self.k.GetDriveTypeW.return_value=m.DRIVE_REMOVABLE
            self.k.GetVolumeInformationW.return_value=0
            self.assertFalse(m.get_local_drives_info())
    def test_theme(self):
        icon=self.home/'a.ico'
        icon.write_bytes(b'placeholder')
        self.u.LoadImageW.return_value=23
        with patch.object(m,'dwmapi') as dwm,patch.object(m,'_find_own_hwnd',return_value=111),patch.object(m,'get_resource_path',return_value=str(icon)),patch.object(sys,'getwindowsversion',return_value=types.SimpleNamespace(build=22621)):
            for theme in ['light','dark']:m.apply_win11_frame_theme('test',theme,True)
            self.assertTrue(dwm.DwmSetWindowAttribute.called)
    def test_start(self):
        # Profile creation uses CreateDirectoryW in the isolated temporary directory.
        self.enterContext(patch.object(m,'kernel32',self.native_kernel32))
        view=MagicMock(WebViewException=ValueError)
        self.enterContext(patch.dict(os.environ,LOCALAPPDATA=str(self.home)))
        api=MagicMock(_theme='light',_admin_mode=False)
        with patch.dict(sys.modules,webview=view),patch.object(m,'RefreshBackendAPI',return_value=api),patch.object(m.tempfile,'gettempdir',return_value=str(self.home)),patch.object(m.ctypes,'windll'),patch.object(m.threading,'Thread'),patch.object(sys,'argv',['candidate']):
            m.main()
            self.assertTrue(view.create_window.called)
            self.assertTrue(view.start.called)
            self.assertTrue(api._shutdown_graceful.called)
            self.assertTrue(api._after_exit.called)
            view.start.side_effect=[PermissionError("profile denied"),None]
            m.main()
            self.assertEqual(view.start.call_count,3)
            self.assertEqual(Path(view.start.call_args.kwargs['storage_path']).parent,self.home)
            # Never launch a second UI for a programming error in the pinned backend.
            view.start.side_effect=TypeError("unexpected backend error")
            with self.assertRaises(SystemExit),patch.object(m,'user32'):
                m.main()
            self.assertEqual(view.start.call_count,4)
    def test_game_catalog(self):
        game=self.home/'steamapps/common/example'
        game.mkdir(parents=True)
        epic=self.home/'Epic/EpicGamesLauncher/Data/Manifests'
        epic.mkdir(parents=True)
        (epic/'invalid.item').write_bytes(b'{')
        with patch.dict(os.environ,ProgramData=str(self.home),ProgramFiles=str(self.home),**{'ProgramFiles(x86)':str(self.home)}),patch.object(winreg,'OpenKey',side_effect=OSError()):
            games=self.api.library_view(str(game.parent))
            self.assertTrue(any(g['name']=='example' for g in games),games)
    def test_protection(self):
        a=self.api
        self.assertIn('error',a.windows_check('info'))
        a._admin_mode=True
        with patch.object(m,'re113',return_value='OK'),patch.object(m,'info113',return_value={}),patch.object(m,'checks113'),patch.object(m.subprocess,'Popen') as launch:
            for k in ['info','check','properties','restore']:
                self.assertNotIn('error',a.windows_check(k))
            self.assertEqual(launch.call_count,2)
            a._opt20['diagnostic']=True
            self.assertIn('error',a.windows_check('restore'))

