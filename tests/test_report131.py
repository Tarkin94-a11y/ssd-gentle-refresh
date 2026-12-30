from pathlib import Path
from unittest.mock import patch, Mock
from types import SimpleNamespace
import unittest, threading, runpy, tempfile, json, sqlite3, contextlib
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']

class Report131(unittest.TestCase):
    def test_mutex(self):
        fake=Mock()
        with patch.multiple(m,kernel32=fake,_create_global_mutex_with_au_dacl=lambda n:(123,0)):
            fake.WaitForSingleObject.return_value=0xffffffff
            for ids in ([7432],[],[None],[-1]):
                self.assertFalse(m.acquire_physical_disk_mutexes(ids)[1])
        with patch.object(m,'acquire_physical_disk_mutex',side_effect=[('first',True),(None,False)]),patch.object(m,'release_physical_disk_mutex') as release:
            self.assertEqual(m.acquire_physical_disk_mutexes([4,3]),(None,False,4))
            release.assert_called_once_with('first')

    def test_unknown_health(self):
        d=dict(media_type='SSD',temp_c=None,health_pct=None,media_errors=None)
        b=bytearray(512)
        for i,(attr,norm,raw) in enumerate([(194,100,34),(231,0,0),(5,100,0)]):
            j=2+12*i;b[j]=attr;b[j+3]=norm;b[j+5]=raw
        m._parse_ata_smart_sector(b,d,'mock')
        with self.assertRaises(m.MoveSafetyStop):m.write_gate113(d,True,'en')
        self.assertIsNone(m._normalize_temp_c(0))
        self.assertTrue(m.x_unsafe(dict(temp_c=30,media_errors=0)))

    def test_legacy_mapping_error(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);log=p/'events.jsonl'
            log.write_text(''.join(json.dumps(dict(path=str(p/'a'),size=30,mtime_ns=10,status=s))+'\n' for s in ['partial_move','mapping_error']))
            partial={}
            m.load_done_log(str(log),1,False,{},True,partial)
            self.assertFalse(partial)

    def test_timeout_and_bad_marker(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);f=p/'a.exe'
            for restart in [False,True]:
                child=Mock();child.poll.return_value=None
                with patch.object(m,'_spawn_app',return_value=child):
                    self.assertFalse(m._launch_checked(f,p,'v0.0',restart,timeout=0))
                    # Issue #10: unconfirmed restarts must be terminated so rollback can replace the EXE.
                    self.assertTrue(child.terminate.called)
            stage=p/('sgr20.update-'+'a'*32);stage.mkdir()
            (stage/'success.json').write_text('[]')
            m._prune_updates(f)
            self.assertTrue(stage.is_dir())

    def test_bad_inputs(self):
        with contextlib.closing(sqlite3.connect(':memory:')) as db:
            db.execute('create table runs(id text)')
            with self.assertRaises(ValueError):m.x_report_html(db,'missing','en')
        self.assertIsNone(m.saved_seconds(1024,float("nan"),200))
        with tempfile.TemporaryDirectory() as td:
            csv=Path(td)/'compare.csv'
            csv.write_text('path;avg_mb_s\na;1e308\nb;1e308\n')
            api=SimpleNamespace(_lock=threading.RLock(),_lang='en',_graph_points=[dict(path=x,avg=100) for x in ('a','b')])
            self.assertFalse(m.RefreshBackendAPI.load_compare_csv(api,str(csv))['ok'])
            json.dumps(m.RefreshBackendAPI._compare_csv_file(api,str(csv)),allow_nan=False)

    def test_concurrent_probe(self):
        api=SimpleNamespace(_running=False,_starting=False,_closing=False,_probing=True,_lang='en',
            _lock=threading.RLock(),_opt20={'diagnostic':False},_start_job_inner=Mock(),_run_trim_inner=Mock())
        m.JobAPI.v4_preview(api,{})
        m.RefreshBackendAPI.run_trim(api,'simulated')
        api._start_job_inner.assert_not_called()
        api._run_trim_inner.assert_not_called()

    def test_cancel_before_sfc(self):
        event=threading.Event();event.set()
        with patch.object(m._windows_checks,'cancel',event,create=True),patch.object(m.subprocess,'Popen') as spawn:
            with self.assertRaises(m.StopRequested):m.run113('sfc.exe',[],7200)
            spawn.assert_not_called()
