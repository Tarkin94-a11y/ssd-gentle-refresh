from pathlib import Path
import runpy,unittest,os,tempfile,threading,csv
from unittest.mock import patch
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
class Wide(unittest.TestCase):
 def setUp(self):
    self.root=Path(self.enterContext(tempfile.TemporaryDirectory()))
    self.dir=self.root/'target'
    self.dir.mkdir()
    self.v=dict(real_root=self.root.anchor,phys_nums=[55],drive_type=3,vol_guid='test')
    for k,value in [('resolve_volume_info',self.v),('x_smart',{}),('acquire_physical_disk_mutex',(1,True)),('release_physical_disk_mutex',None)]:
        self.enterContext(patch.object(m,k,return_value=value))
    a=self.a=m.RefreshBackendAPI.__new__(m.RefreshBackendAPI)
    a._progress={};a._privs={};a._lang='cs';a._stop_event=threading.Event();a._pause_event=threading.Event()
    a._lock=threading.Lock();a._csv_lock=threading.Lock()
    a._pending_logs=[];a._graph_ver=0
    a._tmp_csv_path=str(self.root/'report.csv')
    a._running=a._starting=a._closing=a._probing=False
    a._last_dry_candidates=[{'path':'keep'}]
 def go(self):
    m.wide_worker(self.a,str(self.dir),self.v,3500,2**20,70)
    self.assertFalse(self.a._running)
    self.assertEqual(self.a._last_dry_candidates,[{'path':'keep'}])
 def test_windows_tiny_hardlink_onedrive(self):
    for sub in ('Windows','OneDrive','Program Files'):
        d=self.dir/sub;d.mkdir()
        (d/'tiny').write_bytes(b'Hello')
    p=self.dir/'large';p.write_bytes(os.urandom(2**20+73));os.link(p,self.dir/'link')
    (self.dir/'empty').touch()
    self.go()
    a=self.a
    self.assertEqual(a._stats['scanned_files'],4,(a._status,a._pending_logs,Path(a._tmp_csv_path).read_text()[:400]))
    self.assertEqual(a._stats['scanned_bytes'],2**20+73+15)
    self.assertEqual(a._progress['skipped'],2)
    self.assertIsNone(a._progress['pct'])
    with open(a._tmp_csv_path,encoding='utf-8-sig') as f:self.assertEqual(len(list(csv.reader(f,delimiter=';'))),7)
 def test_locked(self):
    (self.dir/'locked').write_bytes(b'no')
    with patch.object(m,'scan_file_blocks',side_effect=m.ctypes.WinError(32)):self.go()
    self.assertEqual(self.a._stats['locked_read_skipped'],1)
    self.assertEqual(self.a._stats['scanned_bytes'],0)
 def test_changed(self):
    (self.dir/'changed').write_bytes(b'abc')
    with patch.object(m,'scan_file_blocks',return_value=(10,5,0,1,None)):self.go()
    self.assertEqual(self.a._stats['scanned_bytes'],0)
    self.assertIn('changed',Path(self.a._tmp_csv_path).read_text())
 def test_stop(self):
    self.a._stop_event.set();self.go()
    self.assertIn('Zastaveno',self.a._status)
 def test_hot(self):
    with patch.object(m,'x_smart',return_value=dict(temp_c=75)):self.go()
    self.assertIn('SMART',self.a._status)
 def test_guard(self):
    a=self.a
    a._running=True
    self.assertFalse(a.scan_all_files(str(self.dir),3500,1,70)['ok'])
    a._running=False
    self.assertFalse(a.scan_all_files(str(self.dir),3500,0,70)['ok'])
    self.assertFalse(a.scan_all_files(r'\\server\share',3500,1,70)['ok'])
 def test_start_worker(self):
    a=self.a
    (self.dir/'abc').write_bytes(b'12345')
    result=a.scan_all_files(str(self.dir),1000,1,70)
    self.assertTrue(result['ok'],result)
    worker=a._worker_thread
    if worker:worker.join(10)
    self.assertFalse(a._running)
    self.assertEqual(a._stats['scanned_bytes'],5,a._status)
    self.assertEqual(a._last_dry_candidates,[{'path':'keep'}])
if __name__=='__main__':unittest.main()
