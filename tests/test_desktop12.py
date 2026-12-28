"""Temporary data, mocked UI, no real TRIM, clipboard or desktop changes."""
from collections import defaultdict
import unittest,tempfile,types,io,ctypes,base64,json
from pathlib import Path
from unittest.mock import patch,Mock
import runpy
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
class Desktop(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(m,'get_app_dir',return_value=str(self.home)))
        self.enterContext(patch.object(m,'is_admin',return_value=False))
        self.enterContext(patch.object(m,'apply_win11_frame_theme'))
        self.enterContext(patch.object(m,'set_prevent_sleep'))
        self.a=m.RefreshBackendAPI()
        self.a._window=Mock()
        self.dialog=self.a._window.create_file_dialog
    def test_config(self):
        a=self.a
        a.set_language('en')
        a.set_theme('light')
        a.set_ui_mode('ez')
        self.assertTrue(a.save_layout(['groups','bogus']))
        self.assertFalse(a.save_layout(1))
        a.save_config(dict(threshold='1500',method='replace'))
        a.save_custom_profile('Testing',dict(threshold=1500))
        b=m.RefreshBackendAPI()
        with patch.object(m,'get_local_drives_info',return_value=[]):
            init=b.get_init_info()
        self.assertIn('Testing',init['custom_profiles'])
        self.assertEqual('light',b._theme)
        self.assertTrue(b.delete_custom_profile('Testing')['ok'])
        b.reset_defaults()
        self.assertFalse(b.lab_pending())
    def test_png(self):
        pic=b'\x89PNG\r\n\x1a\n'+b'x'*100
        url='data:image/png;base64,'+base64.b64encode(pic).decode()
        for bad in [None,'','data:image/png;base64,!','data:image/png;base64,QQ==']:
            self.assertFalse(self.a.save_png_data(bad)['ok'])
        self.dialog.return_value=None
        self.assertTrue(self.a.save_png_data(url)['cancelled'])
        self.dialog.return_value=[str(self.home/'map')]
        self.assertTrue(self.a.save_png_data(url)['ok'])
        self.assertEqual(pic,(self.home/'map.png').read_bytes())
        self.a._window=None
        self.assertFalse(self.a.save_png_data(url)['ok'])
    def test_csv(self):
        a=self.a
        self.assertFalse(a.export_csv()['ok'])
        p=self.home/'a.csv'
        p.write_text('path;avg_mb_s;cum_gib\nD:\\file;500;1\nD:\\file2;300;2\nD:\\file3;NaN;3\n',encoding='utf8')
        a._tmp_csv_path=str(p)
        a._csv_row_count=3
        self.dialog.return_value=[str(self.home/'saved')]
        self.assertTrue(a.export_csv()['ok'])
        self.assertEqual(p.read_bytes(),(self.home/'saved.csv').read_bytes())
        result=a._compare_csv_file(str(p))
        self.assertTrue(result['ok'],result)
        self.dialog.return_value=[]
        self.assertFalse(a.export_csv()['ok'])
        self.assertFalse(a.load_compare_csv()['ok'])
    def test_clipboard_mock(self):
        with patch.object(m,'user32') as u,patch.object(m,'kernel32') as k:
            buf=ctypes.create_string_buffer(1000)
            k.GlobalLock.return_value=ctypes.addressof(buf)
            self.assertTrue(self.a.copy_to_clipboard('Příliš')['ok'])
            self.assertEqual(buf.raw[:12].decode('utf-16-le'),'Příliš')
            for mock in [u.SetClipboardData,u.EmptyClipboard,k.GlobalLock,k.GlobalAlloc,u.OpenClipboard]:
                mock.return_value=0
                self.assertFalse(self.a.copy_to_clipboard('Test')['ok'])
    def test_trim_mock(self):
        vol=dict(phys_nums=[1],vol_guid='X',drive_type=3,fs_type='NTFS',real_root='X:\\',final_path='X:\\',is_ready=True)
        self.enterContext(patch.object(m,'resolve_volume_info',return_value=vol))
        self.enterContext(patch.object(m,'system32_113',return_value='X:\\Windows\\System32'))
        with patch.object(m.subprocess,'Popen') as launch:
            for rc in (0,7):
                proc=Mock(stdout=io.BytesIO(b'test\n'))
                proc.wait.return_value=rc
                launch.return_value=proc
                self.a._worker_trim('X:',vol)
                self.assertIsNone(self.a._active_trim_proc)
                self.assertFalse(self.a._running)
                self.assertIn('/L',launch.call_args.args[0])
            launch.side_effect=OSError('unavailable')
            self.a._worker_trim('X:',vol)
            self.assertIn('unavailable',self.a._status)
    def test_history(self):
        a=self.a
        with open(a._log_path,'w',encoding='utf8') as out:
            out.write('broken\n'+json.dumps(dict(status='refreshed',path='demo',size=100))+'\n')
        self.assertTrue(a.get_history()['ok'])
        self.assertTrue(a.delete_history(True)['ok'])
        self.assertFalse(Path(a._log_path).exists())
    def test_diagnostics(self):
        with patch.object(m,'get_pcie_link_map',return_value={}),patch.object(m,'query_drive_telemetry',return_value=defaultdict(lambda:None,drive='X:\\',model='Sample',pcie_cur_gen=4,pcie_max_gen=5)),patch.object(m,'kernel32') as k:
            k.GetLogicalDrives.return_value=1<<23
            k.GetDriveTypeW.return_value=m.DRIVE_FIXED
            self.assertIn('Sample',str(self.a.get_drive_diagnostics()))
        self.assertFalse(self.a.probe_drive_threshold(str(self.home/'absent'))['ok'])
        with patch.object(m,'query_drive_telemetry',return_value={'bus_type':'SATA'}):
            self.assertTrue(self.a.probe_drive_threshold(str(self.home))['estimated'])

