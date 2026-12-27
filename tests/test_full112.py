import test_v4 as base
from test_v4 import m,N,patch,good
import unittest
class Full(unittest.TestCase):
    setUp=base.Safe.setUp
    worker=base.Safe.worker
    def prepare(self):
        base.Safe.prepare(self)
        self.enterContext(patch.object(m,'v4_maintenance',return_value=[]))
        self.cfg.update(full4=True,measure4=True,ignore_log=False)
        self.scan.return_value=(6500,4900,0,N,'sha')
        for c in self.rows:c.update(avg=6500,p5=4900,metrics={'analysis_sha':'sha'})
    def apply(self):
        self.worker(**self.cfg,use_dry_queue=True,dry_all_candidates=self.rows,dry_run_order=[0,1],dry_meta={'threshold':1000,'full4':True,'protected':True,'safe':True})
        self.replace.assert_not_called()
    def test_analysis(self):
        self.prepare()
        self.worker(**self.cfg,apply=False)
        self.assertTrue(self.api._last_dry_meta.get('full4'),self.api._status)
        self.assertEqual(self.api._last_dry_candidates[0]['metrics']['analysis_sha'],'sha')
        self.assertTrue(self.scan.call_args.kwargs['compute_sha'])
        self.move.assert_not_called()
    def test_no_speed(self):
        self.prepare();self.cfg.update(measure4=False)
        self.worker(**self.cfg,apply=False)
        self.assertIsNone(self.api._last_dry_candidates[0]['avg'])
        self.apply();self.assertEqual(self.move.call_count,2,self.api._status)
    def test_fast_retest(self):
        self.prepare();self.cfg.update(retest4=True)
        self.apply();self.assertEqual(self.move.call_count,2,self.api._status)
    def test_changed(self):
        self.prepare()
        for c in self.rows:c['metrics']['analysis_sha']='other'
        self.apply();self.move.assert_not_called()
    def test_maintenance(self):
        self.prepare();m.v4_maintenance.return_value=['?']
        self.apply();self.move.assert_not_called()
    def test_mismatch(self):
        for on in (True,False):
            with self.assertRaises(ValueError):m.x_preflight({},dict(apply=True,full4=on),dict(full4=not on),{},'cs')
    def test_non_v4(self):
        for method in ('replace','hybrid','move'):
            self.assertFalse(self.api.start_job(dict(method=method,full4=True))['ok'])
    def test_no_admin(self):
        self.api._admin_mode=False
        self.assertFalse(self.api.start_job(dict(method='safe',full4=True))['ok'])
    def request(self):
        self.prepare()
        self.api._admin_mode=True
        m.resolve_volume_info.return_value=dict(real_root='D:'+m.os.sep,vol_guid='vol',drive_type=3,final_path='D:'+m.os.sep,phys_nums=[1],fs_type='NTFS')
        target=self.api._data_dir
        self.api._last_dry_candidates=self.rows
        self.api._last_dry_meta=dict(protected=True,safe=True,full4=True,block_mb=16,min_size_mb=4,v4_scan=1,disk='VOL',target=target,ts=m.datetime.datetime.now().isoformat())
        return dict(target=target,apply=True,method='safe',full4=True,use_dry_queue=True)
    def test_preview(self):
        c=self.request()
        r=self.api.v4_preview(c)
        self.assertTrue(r['ok'],r)
        self.assertEqual(r['estimate'],2*N)
        self.assertFalse(self.api.start_job(c)['ok'])
        c.update(version4=r['version'],token4=r['token'],backup4=True)
        self.assertFalse(self.api.start_job(c)['ok'])
        c.update(token4=self.api.v4_preview(c)['token'])
        result=self.api.start_job(c)
        self.assertTrue(result['ok'],result)
        cfg=m.threading.Thread.call_args.kwargs['args'][0]
        self.assertTrue(cfg['full4'] and cfg['verify_move_sha'] and cfg['verify_clusters'] and cfg['x20']['smart_guard'])
    def test_over(self):
        c=dict(self.request(),max_write_gb=1)
        p=self.api.v4_preview(c)
        self.assertTrue(p['over'])
        self.assertFalse(self.api.start_job(dict(c,version4=p['version'],token4=p['token'],backup4=True))['ok'])
    def test_tasks(self):
        c=self.request()
        p=self.api.v4_preview(c)
        m.v4_maintenance.return_value=['?']
        self.assertFalse(self.api.start_job(dict(c,version4=p['version'],token4=p['token'],backup4=True))['ok'])
    def test_backup_required(self):
        c=self.request()
        p=self.api.v4_preview(c)
        self.assertFalse(self.api.start_job(dict(c,version4=p['version'],token4=p['token']))['ok'])
    def test_expired_confirmation(self):
        c=self.request()
        p=self.api.v4_preview(c)
        token,key,stamp=self.api._full4_confirmation
        self.api._full4_confirmation=token,key,stamp-301
        self.assertFalse(self.api.start_job(dict(c,version4=p['version'],token4=p['token'],backup4=True))['ok'])
    def test_minimum_changed(self):
        c=self.request()
        self.assertFalse(self.api.v4_preview(dict(c,min_size_mb=9))['ok'])
    def test_budget_changed(self):
        c=self.request()
        p=self.api.v4_preview(c)
        self.assertFalse(self.api.start_job(dict(c,max_write_gb=140,version4=p['version'],token4=p['token'],backup4=True))['ok'])
    def test_persistence(self):
        self.prepare()
        self.worker(**self.cfg,apply=False)
        self.api._last_dry_candidates=[]
        self.api._last_dry_meta={}
        self.api._load_dry_queue_from_disk()
        self.assertTrue(self.api._last_dry_meta['full4'])
        self.assertEqual(self.api._last_dry_candidates[0]['metrics']['analysis_sha'],'sha')
class ReadWindows(unittest.TestCase):
    setUp=base.suite['WindowsIO'].setUp
    def test_real_scan_digest(self):
        import hashlib
        identity=m.x_fingerprint(self.path.stat())
        row=m.scan_file_blocks(*self.args,compute_sha=True,scan_identity=identity,file_size_hint=len(self.data))
        self.assertEqual(row[3],len(self.data))
        self.assertEqual(row[4],hashlib.sha256(self.data).hexdigest())
