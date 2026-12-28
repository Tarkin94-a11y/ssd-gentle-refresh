from unittest.mock import patch,Mock
from pathlib import Path
import runpy,ctypes,threading,types,unittest,tempfile,sys,subprocess
s=runpy.run_path(str(Path(__file__).with_name('test_v4.py')))
m=s['m']

class Revision(unittest.TestCase):
 def test_v4_strict(self):
  for code in (5,32,33,0):
   with self.subTest(code=code):
    t=s['Safe']('test_crc_scan')
    try:
     t.setUp();t.prepare()
     t.files.return_value=[(r['win_path'],s['N'],1,0,0,1) for r in t.rows]
     if code:t.scan.side_effect=[s['ok'],ctypes.WinError(code),ctypes.WinError(code)]
     with m.closing(m.x_db(t.api)) as db:
      disk=t.cfg['disk20']
      m.v4_hold(db,disk,{},'SHA-256 mismatch')
      m.v4_hold(db,disk,{},'SMART')
      t.worker(**t.cfg,apply=False)
      self.assertEqual(m.active_hold(db,disk)['reason'],'SHA-256 mismatch')
      self.assertEqual(bool(t.api._stats['errors']),bool(code))
      self.assertEqual(len(t.api._last_dry_candidates),0 if code else 2)
      self.assertEqual(t.api.lab_view()['run']['data']['clean_scan4'],not code)
    finally:t.doCleanups()

 def test_usb(self):
  k=Mock();k.GetDriveTypeW.return_value=2;k.CreateFileW.return_value=5
  def props(h,info,**kw):info.update(bus_type='USB',media_type='SSD',temp_c=34,model='test',sector_fmt='512e')
  with patch.multiple(m,kernel32=k,is_admin=lambda:True,get_physical_drive_number=lambda *a:74,_query_ioctl_props=props,_ata_retry={}),patch.object(m.shutil,'disk_usage',side_effect=OSError):
   def rw():return sum(a.args[1]==m.GENERIC_READ|m.GENERIC_WRITE for a in k.CreateFileW.call_args_list)
   for _ in range(2):m.query_drive_telemetry('Q:',{})
   self.assertEqual(rw(),0)
   k.GetDriveTypeW.return_value=m.DRIVE_FIXED
   for _ in range(2):m.query_drive_telemetry('Q:',{})
   self.assertEqual(rw(),1)

 def test_pre_cancel(self):
  evt=threading.Event();evt.set()
  with patch.object(m._windows_checks,'cancel',evt,create=True),patch.object(m.subprocess,'Popen') as p:
   for n in (40,60,600,7200):
    with self.assertRaises(m.StopRequested):m.run113('mock',[],n)
   p.assert_not_called()

 def test_managed_process(self):
  code,data=m.run113('cmd.exe',['/d','/c','echo OK'],5)
  self.assertEqual((code,data.strip()),(0,b'OK'))
  with tempfile.TemporaryDirectory() as td:
   script=Path(td)/'child.py'
   script.write_text('import time; time.sleep(20)')
   child=m._managed_child([sys.executable,str(script)],creationflags=subprocess.CREATE_NO_WINDOW)
   m._finish_group(child)
   self.assertIsNotNone(child.poll())

 def test_invalid_quick(self):
  api=types.SimpleNamespace(_lock=threading.RLock(),_running=False,_starting=False,_closing=False,_probing=False)
  def check(path):
   self.assertFalse(api._lock._is_owned())
   return False
  with patch.object(m.os.path,'isdir',side_effect=check) as test:
   for arg in (True,'1000',float('nan'),float('inf')):
    self.assertIn('error',m.RefreshBackendAPI.quick_files(api,'Q:\\',threshold=arg))
   test.assert_not_called()
   self.assertIn('error',m.RefreshBackendAPI.quick_files(api,'Q:\\',threshold=42))
   test.assert_called_once()
   self.assertFalse(api._starting)
  api._dry_queue_ver=1
  api._last_dry_candidates=[dict(path='a',enabled=False),dict(path='b',enabled=True)]
  self.assertFalse(m.RefreshBackendAPI.update_dry_queue_selection(api,None,expected_version=1)['ok'])
  self.assertFalse(api._last_dry_candidates[0]['enabled'])
  self.assertEqual(api._dry_queue_ver,1)

 def test_update_path(self):
  with patch.dict(m.os.environ,LOCALAPPDATA=r'\\example.invalid\test'),patch.object(m.os.path,'lexists') as probe:
   with self.assertRaises(PermissionError):m.update_directory()
   probe.assert_not_called()

 def test_changed_disk(self):
  t=s['Safe']('test_normal')
  try:
   t.setUp();t.prepare()
   m.resolve_volume_info.return_value={'real_root':'C:\\','vol_guid':'other'}
   t.files.return_value=[(r['win_path'],s['N'],1,0,0,1) for r in t.rows]
   t.cfg.update(method='replace',x20=m.x_options(dict(battery=False)))
   with patch.object(m,'load_done_log') as load:
    def pending(*args,**kwargs):
     for r in t.rows:args[3][(m.os.path.normcase(r['path']),s['N'],1)]=dict(disk='old',identity=r['identity'],pre_sha='sha')
     return set()
    load.side_effect=pending
    t.worker(**t.cfg)
   t.replace.assert_not_called()
   t.scan.assert_not_called()
   self.assertEqual(t.api._stats['pending_verify'],2)
  finally:t.doCleanups()

 def test_reject_negative_resume_before_open(self):
  api=types.SimpleNamespace(diag_preview=Mock())
  self.assertFalse(m.DiagnosticAPI.diag_start(api,'Q:',{},1,20,False,resume=-1)['ok'])
  api.diag_preview.assert_not_called()

 def test_cancel_during_check(self):
  import time
  event=threading.Event()
  with patch.object(m._windows_checks,'cancel',event,create=True):
   timer=threading.Timer(.25,event.set)
   timer.start()
   start=time.monotonic()
   with self.assertRaises(m.StopRequested):
    m.run113(sys.executable,['-c','import time;time.sleep(15)'],40)
   self.assertLess(time.monotonic()-start,10)
   timer.join()

 def test_quick_lock(self):
  api=types.SimpleNamespace(_lock=threading.RLock(),_running=False,_starting=False,_closing=False,_probing=False)
  observed=[]
  def probe(root):
   observed.append(api._lock._is_owned())
   raise OSError('Unavailable')
  with patch.object(m.os.path,'isdir',return_value=True),patch.object(m,'resolve_volume_info',side_effect=probe):
   self.assertIn('error',m.RefreshBackendAPI.quick_files(api,'Q:/test'))
  self.assertEqual(observed,[False])
  self.assertFalse(api._starting)
