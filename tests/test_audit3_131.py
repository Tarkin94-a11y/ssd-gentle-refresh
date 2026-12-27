from unittest.mock import patch,Mock
from pathlib import Path
import runpy,ctypes,threading,types,tempfile,json,os,unittest,sqlite3
s=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))
m=s['m']
w=runpy.run_path(str(Path(__file__).with_name('test_v4.py')))

class Audit3(unittest.TestCase):
 def fixture(self):
  t=s['Audit']('test_during_start')
  self.addCleanup(t.doCleanups)
  t.setUp()
  return t.api
 def test_launch(self):
  a=self.fixture()
  for step,exc in [('_save_config_file_locked',OSError('full')),('_save_config_file_locked',TypeError('bad')),('_reset_graph',RuntimeError('graph'))]:
   with patch.object(a,step,side_effect=exc),patch.object(m,'release_physical_disk_mutex') as release:
    self.assertFalse(a.start_job(dict(target='.',apply=False,method='replace'))['ok'])
    release.assert_called_once()
    self.assertFalse(a._running or a._starting or a._active_disk_mutex or a._job_kind)
    self.assertIsNone(a._active_disk_phys)
  self.assertTrue(a.start_job(dict(target='.',apply=False,method='replace'))['ok'])
 def test_exit_timeout(self):
  a=self.fixture()
  with patch.object(a,'_shutdown_graceful',return_value=False):
   self.assertFalse(a._before_exit())
   self.assertFalse(a._closing)
 def test_legacy(self):
  a=self.fixture()
  with m.closing(m.x_db(a)) as db:
   for value in (0,75,120):
    m.v4_hold(db,'D',dict(temp_c=value),'SMART / temperature')
    self.assertIsNotNone(m.active_hold(db,'D'))
   self.assertTrue(m.x_unsafe(dict(temp_c=30,crit_warning=0)))
 def test_history(self):
  a=self.fixture()
  with m.closing(m.x_db(a)) as db:
   for path in ('a','b'):m.v4_hold(db,'D',dict(path=path),'SHA-256 mismatch')
   self.assertEqual(db.execute('select count(*) from integrity131').fetchone()[0],2)
 def test_win(self):
  path='\\\\?\\Volume{00000000-0000-0000-0000-000000000000}\\'
  self.assertEqual(m.display_path(path),path)
  self.assertTrue(m.volume_locked_error(-2144272384))
  self.assertTrue(m.volume_locked_error(0x80310000))
  self.assertFalse(m.volume_locked_error(2))
 def test_post_sha(self):
  n=w['m'];ok=w['ok'];bad=(*ok[:4],'bad')
  for case,last in [('short',(*ok[:3],ok[3]-1,'sha')),('stop',n.StopRequested()),('io',ctypes.WinError(5)),('persistent',bad),('recovered',ok)]:
   with self.subTest(case=case):
    t=w['Safe']('test_post_sha')
    try:
     t.setUp();t.prepare();t.rows=t.rows[:1]
     t.scan.side_effect=[ok,bad,last]
     t.apply()
     view=t.api.lab_view()
     self.assertEqual(bool(view['incidents']),case=='persistent')
     self.assertEqual(bool(view['run']['data'].get('alarm')),case=='persistent')
     if case!='recovered':
      self.assertEqual(view['journal'][0]['data']['first_mismatch'],'bad')
    finally:t.doCleanups()
