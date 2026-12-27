"""V4 and cross-method checks. No real volume operations."""
from pathlib import Path
from unittest.mock import patch
import runpy,unittest,datetime,ctypes,json
s=runpy.run_path(str(Path(__file__).with_name('test_v4.py')))
m,N,ok=s['m'],s['N'],s['ok']
class Compat(unittest.TestCase):
    setUp=s['Safe'].setUp
    worker=s['Safe'].worker
    prepare=s['Safe'].prepare
    apply=s['Safe'].apply
    def plan(self,h=30):
        self.prepare()
        self.api._admin_mode=True
        m.resolve_volume_info.return_value=dict(real_root='C:\\',vol_guid='vol',drive_type=3,final_path='C:\\',phys_nums=[1],fs_type='NTFS')
        self.enterContext(patch.object(m,'v4_maintenance',return_value=[]))
        target=self.api._data_dir
        self.api._last_dry_candidates=self.rows
        self.api._last_dry_meta=dict(v4_scan=1,disk='VOL',target=target,protected=True,safe=True,block_mb=16,
            ts=(datetime.datetime.now()-datetime.timedelta(hours=h)).isoformat())
        self.raw=dict(target=target,method='safe',apply=True,use_dry_queue=True)
        return self.api.v4_preview(self.raw)
    def test_preview(self):
        p=self.plan()
        self.assertTrue(p['ok'],p)
        self.assertTrue(p['retest'])
        self.assertEqual(p['gib'],2)
        self.assertFalse(self.api._running)
        self.assertTrue(self.api.start_job(dict(self.raw,version4=p['version']))['ok'])
        self.assertTrue(m.threading.Thread.call_args.kwargs['args'][0]['retest4'])
    def test_fresh(self):
        self.assertFalse(self.plan(1)['retest'])
    def test_legacy_queue(self):
        self.plan()
        self.api._last_dry_meta.pop('v4_scan')
        self.assertFalse(self.api.v4_preview(self.raw)['ok'])
    def test_expired(self):
        self.assertFalse(self.plan(73)['ok'])
    def test_invalid(self):
        for v in ('abc',None,'2999-12-01T10:00:00'):
            self.assertRaises(ValueError,m.v4_age,dict(ts=v),'cs')
    def test_queue_race(self):
        p=self.plan()
        self.api._dry_queue_ver+=1
        self.assertFalse(self.api.start_job(dict(self.raw,version4=p['version']))['ok'])
    def test_maintenance(self):
        p=self.plan()
        m.v4_maintenance.return_value=['tiworker.exe']
        self.raw.update(version4=p['version'])
        self.assertFalse(self.api.start_job(self.raw)['ok'])
        self.assertTrue(self.api.start_job(dict(self.raw,data_only4=True))['ok'])
        self.assertTrue(m.threading.Thread.call_args.kwargs['args'][0]['data_only4'])
    def test_held_all_methods(self):
        self.plan()
        with patch.object(m,'x_smart',return_value={'temp_c':33,'media_errors':2}):
            self.assertFalse(self.api.v4_preview(self.raw)['ok'])
        for method in ('replace','hybrid','move','safe'):
            r=self.api.start_job(dict(self.raw,method=method,use_dry_queue=method=='safe'))
            self.assertIn('V4',r.get('error',''),r)
    def test_hold_release(self):
        self.prepare()
        with m.closing(m.x_db(self.api)) as db:
            m.v4_hold(db,'C:\\',{},'alarm')
            self.worker(**self.cfg,apply=False)
            self.assertFalse(db.execute('select * from v4hold').fetchall(),self.api._status)
    def test_maintenance_paths(self):
        self.assertTrue(m.v4_data(r'C:\Users\A\Music\x',1))
        self.assertFalse(m.v4_data(r'C:\Users\A\AppData\x',1))
        self.assertFalse(m.v4_data(r'C:\Users\A\Music\x',2))
        self.assertFalse(m.v4_data(r'C:\Windows\system32\file',1))
    def test_deferred(self):
        self.prepare()
        self.cfg.update(data_only4=True)
        self.apply()
        self.move.assert_not_called()
        self.assertEqual(len(self.api._last_dry_candidates),2)
        self.assertEqual(self.api._stats['deferred4'],2)
    def test_fast(self):
        self.prepare()
        self.cfg.update(retest4=True)
        self.scan.return_value=(5000,3500,0,N,'sha')
        self.apply()
        self.move.assert_not_called()
        self.assertEqual(self.api._stats['fast4'],2)
        self.assertFalse(self.api._last_dry_candidates)
        self.assertFalse(self.api._stats['modified_skipped'])
    def test_slow(self):
        self.prepare()
        self.cfg.update(retest4=True)
        self.apply()
        self.assertEqual(self.move.call_count,2)
    def test_second_pass(self):
        self.prepare()
        self.scan.side_effect=[ctypes.WinError(32)]+[ok]*10
        self.apply()
        self.assertEqual(self.move.call_count,2,self.api._stats)
    def test_reboot_only(self):
        self.prepare()
        self.k.GetTickCount64.return_value=30000
        self.cfg['x20'].update(reboot=True,delay=False)
        self.apply()
        self.api._opt20.update(reboot=True,delay=False)
        with patch.object(self.api,'_launch20',return_value={'ok':True}) as launch:
            self.api.lab_tick()
            launch.assert_not_called()
            self.k.GetTickCount64.return_value=600000
            self.api.lab_tick()
            items=launch.call_args.args[2]
            self.assertEqual(len(items),2)
            self.assertEqual(launch.call_args.args[1],'VERIFY')
            self.assertFalse(launch.call_args.args[0]['apply'])
            self.assertEqual(json.loads(items[0]['data'])['identity'],m.x_fingerprint(self.st))
    def test_report(self):
        self.prepare()
        self.apply()
        d=self.api._review['data']
        self.assertEqual(d['v4_rows'][0][1],f'2 / {2*N}')
        self.assertEqual(d['peak_c'],38)
        self.assertIn('V4 System Safe',Path(self.api.lab_export(self.api._review['id'])).read_text(encoding='utf8'))
    def test_selective_v4(self):
        self.prepare()
        self.cfg['x20'].update(selective=True)
        for row in self.rows:row['ranges']=[[0,2**20]]
        self.move.return_value=(2**20,False)
        self.apply()
        self.assertEqual(self.move.call_count,2,self.api._stats)
        self.assertEqual(self.move.call_args.kwargs['spans'],[[0,256]])
        self.assertEqual(self.api._stats['refreshed_bytes'],2*2**20)
    def test_scan_retry(self):
        self.prepare()
        self.scan.side_effect=[ctypes.WinError(32)]+[ok]*10
        self.worker(**self.cfg,apply=False)
        self.assertTrue(self.api._last_dry_candidates,self.api._stats)
        self.assertFalse(self.api._last_dry_meta['stopped'])
    def test_v4_options(self):
        p=self.plan()
        self.assertTrue(self.api.start_job(dict(self.raw,version4=p['version'],retry_locked=False,auto_trim=True))['ok'])
        c=m.threading.Thread.call_args.kwargs['args'][0]
        self.assertTrue(c['retry_locked'])
        self.assertFalse(c['auto_trim'])
    def test_hold_after_recovery(self):
        self.prepare()
        def flip(*a,**kw):
            m.query_drive_telemetry.return_value={'temp_c':33,'media_errors':2}
            return ok
        self.scan.side_effect=flip
        self.apply()
        with m.closing(m.x_db(self.api)) as db:
            row=db.execute('select * from v4hold').fetchone()
            self.assertEqual(json.loads(row['sample'])['media_errors'],'2')
        self.assertIn('alarm',self.api._review['data'])
        self.move.assert_not_called()
    def test_reboot_disabled(self):
        self.prepare()
        self.cfg['x20'].update(reboot=True,delay=False)
        self.apply()
        self.api._opt20.update(reboot=False,delay=True)
        with patch.object(self.api,'_launch20') as launch,patch.object(m,'x_boot',return_value='100'):
            self.api.lab_tick()
            launch.assert_not_called()


if __name__=='__main__':unittest.main(verbosity=2)
