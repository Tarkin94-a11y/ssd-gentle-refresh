from pathlib import Path
import runpy,unittest,os,json,io,sys,types
from unittest.mock import patch,Mock
repo=Path(__file__).resolve().parents[1]
s=runpy.run_path(str(repo/'tests/test_compat.py'))
m=s['m']
class Final(unittest.TestCase):
    setUp=s['Compat'].setUp
    prepare=s['Compat'].prepare
    plan=s['Compat'].plan
    def test_selection_during_start(self):
        plan=self.plan()
        observed=[]
        def action():
            observed.append(self.api.update_dry_queue_selection([self.rows[0]['path']],expected_version=self.api._dry_queue_ver)['ok'])
            return []
        m.v4_maintenance.side_effect=action
        result=self.api.start_job(dict(self.raw,version4=plan['version']))
        order=m.threading.Thread.call_args.kwargs['args'][0]['dry_run_order'] if result['ok'] else []
        print('selection accepted',observed,'start',result,'worker indices',order)
        self.assertFalse(observed==[True] and 0 in order)
    def test_timestamp_reload(self):
        self.plan()
        self.rows[0]['scan_ns']=123456789
        self.api._save_dry_queue_locked()
        self.api._last_dry_candidates=[]
        self.api._load_dry_queue_from_disk()
        self.assertEqual(self.api._last_dry_candidates[0].get('scan_ns'),123456789)
    def test_clear_error(self):
        self.plan()
        self.api._save_dry_queue_locked()
        with patch.object(m.os,'remove',side_effect=PermissionError()):
            result=self.api.clear_dry_queue(expected_version=self.api._dry_queue_ver)
        self.api._load_dry_queue_from_disk()
        print('clear ok',result['ok'],'restored',len(self.api._last_dry_candidates))
        self.assertFalse(result['ok'] and self.api._last_dry_candidates)
    def test_selection_error(self):
        self.plan()
        self.api._save_dry_queue_locked()
        with patch.object(m,'_atomic_write_json',side_effect=OSError('disk full')):
            r=self.api.update_dry_queue_selection([self.rows[0]['path']],expected_version=self.api._dry_queue_ver)
        self.api._load_dry_queue_from_disk()
        print('selection saved',r['ok'],'reported persisted',r['dry_queue']['persisted'],'restored selected',self.api._dry_queue_summary_locked()['selected_count'])
        self.assertFalse(r['ok'] and self.api._dry_queue_summary_locked()['selected_count']==2)
    def test_remove_queue(self):
        self.plan()
        r=self.api.remove_dry_queue_items([self.rows[0]['path']],expected_version=self.api._dry_queue_ver)
        self.assertEqual(r['dry_queue']['count'],1)
        self.api._load_dry_queue_from_disk()
        self.assertEqual(self.api._last_dry_candidates[0]['path'],self.rows[1]['path'])
    def test_busy_operations(self):
        self.plan()
        self.api._running=True
        for f,args in [(self.api.update_dry_queue_selection,([],)),(self.api.remove_dry_queue_items,([],)),(self.api.clear_dry_queue,()),(self.api.delete_history,()),(self.api.run_trim,('X:',))]:
            self.assertFalse(f(*args)['ok'])
    def test_history(self):
        p=Path(self.api._log_path)
        p.write_text('{"size":1}\nnot-json\n{"size":2}\n','utf8')
        h=self.api.get_history(1)
        self.assertEqual((h['total'],h['rows']),(2,[dict(size=2)]))
        self.assertTrue(self.api.delete_history(True)['ok'])
        self.assertFalse(self.api.get_history()['exists'])
    def test_language(self):
        for lang in ('cs','en'):
            self.api.set_language(lang)
            self.assertEqual(self.api._lang,lang)
    def test_pause(self):
        self.assertFalse(self.api.toggle_pause()['ok'])
        self.api._running=True
        self.assertTrue(self.api.toggle_pause()['paused'])
        self.assertFalse(self.api.toggle_pause()['paused'])
        self.api.toggle_pause()
        self.api.stop_job()
        self.assertTrue(self.api._stop_event.is_set())
        self.assertFalse(self.api._pause_event.is_set())
    def test_csv(self):
        f=Path(self.api._data_dir)/'source.csv'
        f.write_text('path;avg_mb_s;cum_gib\nsample;150,5;1\nother;nan;1\n','utf8')
        self.api._graph_points=[dict(path='sample',avg=200.5)]
        r=self.api._compare_csv_file(str(f))
        self.assertEqual((r['total_base_rows'],r['matched'],r['improved'],r['mean_delta_mb']),(1,1,1,50))
        self.api._tmp_csv_path=str(f)
        self.api._csv_row_count=1
        self.api._window=Mock()
        dest=f.with_name('export.csv')
        self.api._window.create_file_dialog.return_value=str(dest)
        self.assertTrue(self.api.export_csv()['ok'])
        self.assertEqual(f.read_bytes(),dest.read_bytes())
    def test_csv_empty(self):
        f=Path(self.api._data_dir)/'blank.csv'
        f.write_text('path;avg_mb_s\n','utf8')
        self.assertFalse(self.api._compare_csv_file(str(f))['ok'])
    def test_graph(self):
        pts=[dict(id=i,avg=10 if i==400 else 100,p5=1 if i==400 else 60,status='error' if i==98 else 'ok') for i in range(600)]
        ids=[p['id'] for p in m.decimate_points_preserve_dips(pts,30)]
        self.assertTrue(98 in ids and 400 in ids)
    def test_ata(self):
        info=dict(media_type='SSD',temp_c=None)
        for data in (b'',bytes(512),bytes([255])*512):
            self.assertFalse(m._parse_ata_smart_sector(data,info,'ata'))
        raw=bytearray(512)
        for i,(ident,v) in enumerate([(9,1000),(12,44),(194,48),(190,41),(5,3),(231,88)]):
            off=2+12*i
            raw[off]=ident
            raw[off+3]=min(100,v)
            raw[off+5:off+9]=v.to_bytes(4,'little')
        self.assertTrue(m._parse_ata_smart_sector(raw,info,'ata'))
        self.assertEqual([info[k] for k in ('temp_c','power_on_hours','power_cycles','media_errors','health_pct')],[48,1000,44,3,88])
        self.assertTrue(m.x_unsafe(info))
    def test_reject_other_repo_redirect(self):
        req=m.urllib.request.Request(m.RELEASE_API)
        self.assertRaises(ValueError,m.UpdateRedirect().redirect_request,req,None,301,'',{},m.RELEASE_API.replace('ssd-gentle-refresh','SSD_Gentle_Refresh'))
    def test_corrupt_config(self):
        (Path(self.api._data_dir)/'sgr20.options.json').write_text('{','utf8')
        self.assertTrue(m.x_manifest(self.api)['diagnostic'])
    def test_check_update_without_internet(self):
        with patch.object(m,'update_open',side_effect=TimeoutError()):
            self.assertIn('error',self.api.release_info())
    def test_version_protection(self):
        with patch.object(m,'update_directory',return_value=self.api._data_dir), patch.object(m,'latest_release',side_effect=ValueError()):
            self.assertIn('error',self.api.release_info('v16.1','x'))
        self.assertFalse(self.api._starting)
    def volume_check(self,method):
        self.plan()
        self.api._last_dry_meta.update(disk='PREVIOUS',protected=False,safe=False,method=method)
        self.raw.update(method=method)
        r=self.api.start_job(self.raw)
        print('disk changed',method,r)
        self.assertFalse(r['ok'])
    def test_volume_replace(self):self.volume_check('replace')
    def test_volume_hybrid(self):self.volume_check('hybrid')
    def test_volume_move(self):self.volume_check('move')
    def test_volume_safe(self):
        plan=self.plan()
        self.api._last_dry_meta['disk']='PREVIOUS'
        self.assertFalse(self.api.start_job(dict(self.raw,version4=plan['version']))['ok'])
    def test_reject_other_repo_asset(self):
        class Response(io.BytesIO):
            status=200
        name='SSDGentleRefresh_v16.1.exe'
        meta=dict(tag_name='v16.1',draft=False,prerelease=False,immutable=True,assets=[dict(name=name,browser_download_url='https://github.com/Tarkin94-a11y/SSD_Gentle_Refresh/releases/download/v16.1/'+name,digest='sha256:'+'1'*64,state='uploaded',size=1000)])
        with patch.object(m,'update_open',return_value=Response(json.dumps(meta).encode())):
            self.assertRaises(ValueError,m.latest_release)
    def test_unknown_method(self):
        self.plan()
        self.api._last_dry_meta.update(protected=False,safe=False,method='unknown')
        self.raw.update(method='unknown')
        r=self.api.start_job(self.raw)
        if r['ok']:print('fallback',m.threading.Thread.call_args.kwargs['args'][0]['method'])
        self.assertFalse(r['ok'])



    def test_missing_method(self):
        self.plan()
        self.api._last_dry_meta.update(protected=False,safe=False)
        self.raw.pop('method')
        self.assertFalse(self.api.start_job(self.raw)['ok'])
    def test_obsolete_confirmation(self):
        self.plan()
        self.api._last_dry_meta.update(protected=False,safe=False)
        self.raw.update(method='replace',queue_version=self.api._dry_queue_ver)
        self.assertTrue(self.api.update_dry_queue_selection([self.rows[0]['path']],expected_version=self.api._dry_queue_ver)['ok'])
        self.assertFalse(self.api.start_job(self.raw)['ok'])
    def test_legacy_queue(self):
        self.plan()
        self.api._last_dry_meta.update(protected=False,safe=False)
        self.rows[0].pop('identity')
        for method in ('replace','hybrid','move'):
            self.raw.update(method=method)
            self.assertFalse(self.api.start_job(self.raw)['ok'])
    def test_mutation_guards(self):
        self.plan()
        self.api._starting=True
        for f,args in [(self.api.update_dry_queue_selection,([],)),(self.api.remove_dry_queue_items,([],)),(self.api.clear_dry_queue,())]:
            self.assertFalse(f(*args)['ok'])
    def test_late_change(self):
        plan=self.plan()
        def bump_version():
            self.api._dry_queue_ver+=1
            return []
        m.v4_maintenance.side_effect=bump_version
        with patch.object(m,'release_physical_disk_mutex') as unlock:
            self.assertFalse(self.api.start_job(dict(self.raw,version4=plan['version']))['ok'])
            unlock.assert_called_once()
    def test_save_io_failure(self):
        self.plan()
        self.api._save_dry_queue_locked()
        with patch.object(m.os,'fsync',side_effect=OSError('disk full')):
            r=self.api.remove_dry_queue_items([self.rows[0]['path']],expected_version=self.api._dry_queue_ver)
        self.assertFalse(r['ok'])
        self.assertTrue(self.api._queue_error)
        self.assertFalse(self.api.v4_preview(self.raw)['ok'])
    def test_replaced_same_size(self):
        self.prepare()
        self.st.st_ino+=1
        for method in ('replace','hybrid','move'):
            cfg=self.cfg.copy()
            cfg.update(method=method,x20=m.x_options(dict(battery=False)))
            s['Compat'].worker(self,**cfg,use_dry_queue=True,dry_all_candidates=self.rows,dry_run_order=[0,1],dry_meta={'threshold':1000})
            self.replace.assert_not_called()
            self.move.assert_not_called()
            self.assertEqual(self.api._stats['modified_skipped'],2)
if __name__=='__main__':unittest.main(verbosity=2)
