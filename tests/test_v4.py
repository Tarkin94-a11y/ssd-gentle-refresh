"""V4, Windows. No live volume operations."""
from pathlib import Path
import runpy,unittest,ctypes,json
from unittest.mock import patch
suite=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))
m,N=suite['m'],suite['N']
ok=(100,50,0,N,'sha')
good=dict(temp_c=30,health_pct=98)
class Safe(unittest.TestCase):
    setUp=suite['Audit'].setUp
    worker=suite['Audit'].worker
    def prepare(self):
        self.cfg=suite['LabWorker'].setup20(self,safe=True)
        self.cfg.update(method='move',verify_move_sha=True,no_jitter=False,full_refresh=False,thermal_guard=True,max_write_gb=5)
        self.st.st_size=N
        self.k.CreateFileW.return_value=5
        m.resolve_volume_info.return_value={'real_root':'C:\\'}
        m.query_drive_telemetry.return_value=good
        self.scan.return_value=ok
        self.enterContext(patch.object(m,'confirm_slow_zone',return_value=100))
        self.rows=[dict(path=p,win_path=m.to_win32_path(p),size=N,mtime_ns=1,avg=100,p5=50,identity=m.x_fingerprint(self.st)) for p in (r'C:\test\a',r'C:\test\b')]
    def apply(self):
        self.worker(**self.cfg,use_dry_queue=True,dry_all_candidates=self.rows,dry_run_order=list(range(len(self.rows))),dry_meta={'threshold':1000})
        self.replace.assert_not_called()
    def test_normal(self):
        self.prepare();self.apply()
        self.assertEqual(self.move.call_count,2,self.api._status)
    def test_smart_midrun(self):
        self.prepare()
        def scan(*a,**kw):
            if self.scan.call_count==1:
                m.query_drive_telemetry.side_effect=[dict(good,media_errors=1),good,good,good]
            return ok
        self.scan.side_effect=scan
        self.apply()
        self.assertEqual(self.move.call_count,0,self.api._status)
    def test_missing_temp(self):
        self.prepare();m.query_drive_telemetry.return_value=dict(health_pct=98)
        self.apply();self.move.assert_not_called()
    def test_crc_scan(self):
        self.prepare()
        self.files.return_value=[(r['win_path'],N,1,0,0,1) for r in self.rows]
        self.scan.side_effect=[ok,ctypes.WinError(23)]
        self.worker(**self.cfg,apply=False)
        self.assertFalse(self.api._last_dry_candidates and not self.api._last_dry_meta.get('stopped'))
    def test_short_scan(self):
        self.prepare()
        self.scan.return_value=(100,50,0,N//2,None)
        self.worker(**self.cfg,apply=False)
        self.assertFalse(self.api._last_dry_candidates and not self.api._last_dry_meta.get('stopped'))
    def test_pre_crc(self):
        self.prepare();self.scan.side_effect=ctypes.WinError(23)
        self.apply();self.move.assert_not_called()
    def test_changed(self):
        self.prepare();self.st.st_ino=8
        self.apply();self.move.assert_not_called()
    def test_excluded_pending(self):
        self.prepare();self.rows=self.rows[:1]
        r=self.rows[0];r['path']+= '.db';r['win_path']=m.to_win32_path(r['path'])
        Path(self.api._log_path).write_text(json.dumps(dict(r,status='pending_verify',engine='ntfs_move',pre_sha='sha')),encoding='utf8')
        self.apply();self.move.assert_not_called();self.scan.assert_not_called()
    def test_excluded(self):
        self.prepare();self.rows=self.rows[:1]
        r=self.rows[0];r['path']+= '.db';r['win_path']=m.to_win32_path(r['path'])
        self.apply();self.move.assert_not_called()
    def test_other_volume(self):
        self.prepare();m.resolve_volume_info.return_value={'real_root':'D:\\'}
        self.apply();self.move.assert_not_called()
    def test_scan_stat_crc(self):
        self.prepare()
        def status(*a):
            if self.fakeos.lstat.call_count==1:raise ctypes.WinError(23)
            return self.st
        self.fakeos.lstat.side_effect=status
        self.apply();self.move.assert_not_called()
    def test_retest_crc(self):
        self.prepare()
        self.files.return_value=[(r['win_path'],N,1,0,0,1) for r in self.rows]
        m.confirm_slow_zone.side_effect=[100,ctypes.WinError(23)]
        self.worker(**self.cfg,apply=False)
        self.assertFalse(self.api._last_dry_candidates and not self.api._last_dry_meta.get('stopped'))
    def test_bad_temp(self):
        self.assertTrue(m.x_unsafe(dict(temp_c=float('nan'),health_pct=98)))
    def test_stale_scan(self):
        self.prepare()
        self.worker(**self.cfg,apply=False)
        self.assertTrue(self.api._last_dry_candidates)
        self.files.side_effect=OSError("test interrupted scan")
        self.worker(**self.cfg,apply=False)
        self.assertFalse(self.api._last_dry_candidates and not self.api._last_dry_meta.get('stopped'))
    def test_default_settings(self):
        self.api._opt20.update(auto=True)
        m.resolve_volume_info.return_value=dict(real_root='D:'+m.os.sep,vol_guid='vol',drive_type=3,final_path='D:'+m.os.sep,phys_nums=[1],fs_type='NTFS')
        r=self.api.start_job(dict(target=self.api._data_dir,method='safe',anti_jitter=False,full_refresh=True,auto_trim=True,ignore_log=True,verify_move_sha=False,verify_clusters=False,thermal_max_c=90))
        self.assertTrue(r['ok'],r)
        c=m.threading.Thread.call_args.kwargs['args'][0]
        self.assertTrue(c['verify_move_sha'] and c['thermal_guard'] and c['x20']['smart_guard'] and c['verify_clusters'])
        self.assertFalse(c['auto_trim'] or c['ignore_log'] or c['no_jitter'] or c['full_refresh'])
        self.assertEqual(c['thermal_max_c'],70)
        self.assertEqual(c['method'],'move')
    def test_thermal_trip(self):
        self.prepare()
        def scan(*a,**kw):
            if self.scan.call_count==1:
                m.query_drive_telemetry.side_effect=[dict(health_pct=98),good,good,good]
            return ok
        self.scan.side_effect=scan
        self.apply()
        self.move.assert_not_called()
    def test_post_sha(self):
        self.prepare();self.scan.side_effect=[ok,(*ok[:4],'bad'),(*ok[:4],'bad')]
        self.apply()
        self.assertEqual(self.move.call_count,1)
        self.assertEqual(self.api._stats['integrity_errors'],1)
        self.assertTrue(self.api._last_dry_meta['stopped'])
    def test_diagnostic(self):
        self.api._opt20['diagnostic']=True
        self.assertFalse(self.api.start_job(dict(method="safe",apply=True))['ok'])
    def test_no_queue(self):
        self.api._admin_mode=True
        self.assertFalse(self.api.start_job(dict(method='safe',apply=True,target=self.api._data_dir))['ok'])
    def test_locked_only(self):
        self.prepare();self.scan.side_effect=ctypes.WinError(32)
        self.apply()
        self.move.assert_not_called()
        self.assertEqual(len(self.api._last_dry_candidates),2)
if __name__=='__main__':unittest.main(verbosity=2)
