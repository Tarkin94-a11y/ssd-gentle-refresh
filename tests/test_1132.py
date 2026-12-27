"""11.3.2 behaviour. No live drive writes or trim."""
from pathlib import Path
import collections, tempfile, threading, unittest
from unittest.mock import patch
import test_v4 as v
m,N=v.m,v.N

class Audit1132(unittest.TestCase):
    setUp=v.Safe.setUp
    worker=v.Safe.worker
    def prepare(self):
        v.Safe.prepare(self)
        self.api._admin_mode=True
        self.api._opt20['battery']=False
        m.resolve_volume_info.return_value=dict(real_root='C:\\',fs_type='NTFS',drive_type=3,vol_guid='vol',final_path='C:\\',phys_nums=[1])
        self.files.return_value=[(r['win_path'],N,1,0,0,1) for r in self.rows]
    def scope(self,method,minimum=False):
        self.prepare()
        r=self.rows[0]
        path=r'C:\Data\test.iso' if minimum else r'C:\Windows\test.iso'
        r.update(path=path,win_path=m.to_win32_path(path))
        self.api._last_dry_candidates=[r]
        self.api._last_dry_meta=dict(threshold=1000,include_system=not minimum,method='hybrid',disk='VOL',target='C:\\',min_size_mb=4)
        req=dict(method=method,use_dry_queue=True,apply=True,include_system=False,min_size_mb=2048 if minimum else 4,target='C:\\',max_write_gb=5)
        res=self.api.start_job(req)
        self.assertFalse(res['ok'])
        self.assertIn('System folder scope',res['error'])
        self.assertFalse(self.api._running)
        self.assertTrue(self.api.start_job(dict(req,include_system=not minimum,min_size_mb=4))['ok'])
    def test_min1(self):self.scope('replace',True)
    def test_min2(self):self.scope('hybrid',True)
    def test_min3(self):self.scope('move',True)
    def test_v1(self):self.scope('replace')
    def test_v2(self):self.scope('hybrid')
    def test_v3(self):self.scope('move')
    def test_threshold(self):
        self.prepare()
        for val in ('','0'):
            res=self.api.start_job(dict(method='safe',full4=True,apply=False,target='C:\\',threshold=val))
            self.assertTrue(res['ok'],res)
            self.api._running=False
    def test_stale(self):
        self.prepare()
        self.api._last_dry_candidates=self.rows
        self.api._last_dry_meta=dict(threshold=1000,target='C:\\',method='replace')
        a,b=[i['path'] for i in self.rows]
        version=self.api._dry_queue_ver
        save=self.api.update_dry_queue_selection
        self.assertTrue(save([a,b],expected_version=version)['ok'])
        self.assertFalse(save([a],expected_version=version)['ok'])
        self.assertFalse(save([a])['ok'])
        self.assertFalse(self.api.remove_dry_queue_items([a],version)['ok'])
        self.assertFalse(self.api.clear_dry_queue(version)['ok'])
        self.assertFalse(self.api.get_dry_queue_items()['items'][1]['enabled'])
    def test_dirs(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ['Windows','WindowsApps','Program Files','Data']:
                p=Path(d)/name;p.mkdir();(p/'demo.dat').write_bytes(b'123')
            for opt in [False,True]:
                found=v.suite["real_iterator"](d,0,False,opt,False,collections.Counter(),threading.Event(),threading.Event())
                names=sorted(Path(i[0]).parent.name for i in found)
                self.assertEqual('Windows' in names,opt)
                self.assertIn('Program Files',names)
        self.assertIn("Program Files remains included",m.HTML_UI)
        self.assertIn("Program Files se prochází",m.HTML_UI)
    def test_schedule(self):
        self.prepare()
        base=dict(target='C:\\',method='safe',full4=True)
        self.assertFalse(self.api.lab_save(dict(schedule=True),base)['ok'])
        self.assertTrue(self.api.lab_save(dict(schedule=True),dict(base,full4=False))['ok'])
        with m.closing(m.x_db(self.api)) as db:
            db.execute("update plan set epoch=1");db.commit()
            with patch.object(self.api,'_launch20',return_value={'ok':False}):
                self.api.lab_tick()
                self.assertEqual(db.execute('select epoch from plan').fetchone()[0],1)
            with patch.object(self.api,'_launch20',return_value={'ok':True}):
                self.api.lab_tick()
                self.assertGreater(db.execute('select epoch from plan').fetchone()[0],1)
    def test_trim(self):
        self.prepare()
        self.replace.side_effect=[(N,'sha',None),OSError(5,'test')]
        self.worker(**v.suite['LabWorker'].setup20(self),auto_trim=True,max_write_gb=5)
        self.assertEqual(self.api._stats['errors'],1)
        self.assertEqual(self.api._stats['refreshed_files'],1)
        self.assertNotEqual(self.api._job_kind,'trim')
    def test_end(self):
        self.prepare()
        with patch.object(m,'x_smart',side_effect=[v.good,dict(v.good,media_errors=1)]):
            self.worker(**self.cfg,apply=False)
        with m.closing(m.x_db(self.api)) as db:
            self.assertTrue(m.active_hold(db,'C:\\'))
            data=m.json.loads(db.execute('select data from runs').fetchone()[0])
            self.assertTrue(data['warning'])
            self.assertFalse(data['clean_scan4'])
        self.assertTrue(self.api._review['warning'])
        self.assertIn('SMART',self.api._status)
        self.assertFalse(self.api._last_dry_candidates)
    def test_hot(self):
        self.prepare()
        def stop(_):
            self.api._stop_event.set()
        with patch.object(m,'x_smart',return_value=dict(v.good,temp_c=85)),patch.object(m.time,'sleep',side_effect=stop):
            self.worker(**self.cfg,apply=False)
        self.scan.assert_not_called()
        self.assertTrue(self.api._stop_event.is_set())
    def test_resume(self):
        self.prepare()
        m.query_drive_telemetry.side_effect=[dict(v.good,temp_c=64),dict(v.good,temp_c=60)]
        with patch.object(m,'x_smart',side_effect=[dict(v.good,temp_c=85),v.good]),patch.object(m.time,'sleep'):
            self.worker(**self.cfg,apply=False)
        self.assertEqual(self.scan.call_count,2)
        self.assertEqual(m.query_drive_telemetry.call_count,2)
        with m.closing(m.x_db(self.api)) as db:
            data=m.json.loads(db.execute('select data from runs').fetchone()[0])
            self.assertEqual(data['peak_c'],85)
    def test_mid_read(self):
        self.prepare()
        def progress(*args,**kw):
            kw['progress_cb'](.5,'Reading')
            return v.ok
        self.scan.side_effect=progress
        m.query_drive_telemetry.side_effect=[v.good,dict(v.good,temp_c=85),{}]
        with patch.object(m,'THERMAL_CHECK_INTERVAL_S',0),patch.object(m.time,'sleep'):
            self.worker(**self.cfg,apply=False)
        self.assertEqual(self.scan.call_count,1)
        self.assertFalse(self.api._last_dry_candidates)
