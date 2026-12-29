"""Local-only regression cases for the 13.2 audit. No live refresh, TRIM or restore point."""
from contextlib import closing
from pathlib import Path
from unittest.mock import patch, Mock
import ctypes, hashlib, json, os, tempfile, threading, unittest
import test_v4 as v
from test_v100 import m


class Hotfix(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(m,'get_app_dir',return_value=str(self.home)))
        self.enterContext(patch.object(m,'is_admin',return_value=False))
        self.enterContext(patch.object(m,'enable_privileges',return_value={}))
        self.enterContext(patch.object(m,'atexit',Mock()))
        self.api=m.RefreshBackendAPI()
        self.api._data_dir=str(self.home)
        self.api._log_path=str(self.home/'test.jsonl')

    def test_v4_incomplete(self):
        for fault in ('changed',5,32,33,'retry','ok'):
            with self.subTest(fault=fault):
                t=v.Safe('test_crc_scan')
                try:
                    t.setUp()
                    t.prepare()
                    t.files.return_value=[(r['win_path'],v.N,1,0,0,1) for r in t.rows]
                    if fault=='changed':t.scan.side_effect=[v.ok,v.m.SourceModifiedError('simulation')]
                    attempts=[]
                    def stat(p,*args,**kw):
                        if str(p)==t.rows[1]['win_path']:
                            attempts.append(p)
                            if type(fault)==int:raise ctypes.WinError(fault)
                            if fault=='retry' and len(attempts)==1:raise ctypes.WinError(32)
                        return t.st
                    with closing(v.m.x_db(t.api)) as db,patch.object(t.fakeos,'lstat',stat):
                        disk=t.cfg['disk20']
                        v.m.v4_hold(db,disk,{},'SHA-256 mismatch')
                        v.m.v4_hold(db,disk,{},'SMART')
                        t.worker(**t.cfg,apply=False)
                        good=fault in ('ok','retry')
                        self.assertEqual(t.api.lab_view()['run']['data']['clean_scan4'],good)
                        self.assertEqual(len(t.api._last_dry_candidates),2 if good else 0)
                        self.assertEqual(bool(db.execute('select * from v4hold').fetchone()),not good)
                        self.assertEqual(v.m.active_hold(db,disk)['reason'],'SHA-256 mismatch')
                        if fault in (5,32,33):self.assertTrue(attempts)
                        if fault=='retry':self.assertGreaterEqual(len(attempts),2)
                        t.replace.assert_not_called()
                        t.move.assert_not_called()
                finally:t.doCleanups()

    def test_probe_exclusion(self):
        a=self.api
        a._probing=True
        log=Path(a._log_path)
        log.write_text('test')
        with patch.object(m,'x_db',side_effect=AssertionError),patch.object(a,'_start_job_inner',side_effect=AssertionError):
            self.assertIn('error',a.lab_recover(1,'compare'))
            self.assertIn('error',a.wizard_check(str(self.home),'D'))
            self.assertIn('error',a.verify_refresh('demo'))
            self.assertFalse(a.lab_tick(True))
            self.assertFalse(a._launch20({},'VERIFY',[]))
            self.assertFalse(a.delete_history()['ok'])
            self.assertTrue(log.exists())

    def test_wizard_mutex(self):
        a=self.api
        d=dict(vol_guid='D',phys_nums=[1],real_root='D')
        with patch.object(m,'resolve_volume_info',return_value=d),patch.object(m,'device12') as device,patch.object(m,'acquire_physical_disk_mutexes',return_value=(None,False,1)):
            self.assertIn('error',a.wizard_check(str(self.home),'D'))
            device.assert_not_called()
            self.assertFalse(a._probing)
        with patch.object(m,'resolve_volume_info',return_value=d),patch.object(m,'device12',side_effect=OSError('I/O')),patch.object(m,'acquire_physical_disk_mutexes',return_value=(77,True,None)),patch.object(m,'release_physical_disk_mutex') as release:
            self.assertIn('error',a.wizard_check(str(self.home),'D'))
            self.assertFalse(a._probing)
            release.assert_called_once_with(77)
        self.assertIn('error',a.wizard_check(str(self.home),'D',game=['invalid']))

    def test_history(self):
        p=Path(self.api._log_path)
        common=dict(path=str(self.home/'demo'),size=10,mtime_ns=10,engine='ntfs_move')
        rows=[dict(common,disk='A',status='pending_verify',pre_sha='a'*64,identity=[1]),
              dict(common,disk='B',status='refreshed',verified_only=True,sha_verified=True)]
        p.write_text(''.join(json.dumps(r)+'\n' for r in rows))
        pending={}
        self.assertFalse(m.load_done_log(str(p),10,False,pending,disk='A'))
        self.assertEqual(len(pending),1)
        self.assertTrue(m.load_done_log(str(p),10,False,disk='B'))

    def test_restore(self):
        p=self.home/'demo.pak'
        p.write_bytes(b'original')
        tmp=Path(str(p)+'.ssdrefresh.tmp')
        tmp.write_bytes(b'isolated copy')
        d=dict(target=str(self.home),disk=m.x_disk_id(m.resolve_volume_info(str(self.home))),tmp=str(tmp),size=999)
        with closing(m.x_db(self.api)) as db:
            db.execute("insert into journal(id,path,stage,data) values(1,?,'COPYING',?)",(str(p),json.dumps(d)))
            db.commit()
            with patch.object(m,'acquire_physical_disk_mutexes',return_value=(None,False,0)):
                self.assertIn('error',self.api.lab_recover(1,'restore','tmp'))
            self.assertTrue(self.api.lab_recover(1,'restore','tmp')['fragment'])
            self.assertFalse(list(self.home.glob('*.recovered-*')))
            for sha in ('0'*64,hashlib.sha256(tmp.read_bytes()).hexdigest()):
                d.update(sha=sha,size=tmp.stat().st_size)
                db.execute("update journal set data=?,stage='VERIFIED' where id=1",(json.dumps(d),))
                db.commit()
                r=self.api.lab_recover(1,'restore','tmp')
                if sha=='0'*64:
                    self.assertIn('error',r)
                    self.assertFalse(list(self.home.glob('*.recovered-*')))
                else:
                    self.assertTrue(r.get('verified'),r)
                    self.assertEqual(Path(r['out']).read_bytes(),tmp.read_bytes())
            self.assertEqual(p.read_bytes(),b'original')

    def test_legacy(self):
        with closing(m.x_db(self.api)) as db:
            for sample in [{},{'temp_c':True},{'temp_c':70},{'temp_c':'None'}]:
                db.execute("insert or replace into v4hold values('T','0','SMART / temperature',?)",(json.dumps(sample),))
                self.assertTrue(m.active_hold(db,'T'))
            db.execute("create table incident_legacy131 as select * from v4hold")
            db.execute('drop index by_incident')
            db.commit()
            db.execute('pragma journal_mode=delete')
        with closing(m.x_db(self.api)) as db:
            self.assertEqual(db.execute('pragma journal_mode').fetchone()[0],'wal')
            self.assertTrue(list(db.execute('pragma index_list(integrity131)')))
            self.assertEqual(db.execute('select count(*) from integrity131').fetchone()[0],1)
            db.execute("insert into runs(id,data) values('invalid','{')")
            db.commit()
            self.assertEqual(self.api.lab_view()['invalid'],1)

    def test_veto(self):
        a=self.api
        for plan in ['_install_plan','_setup_plan']:
            a._closing=True
            setattr(a,plan,('test',))
            with patch.object(a,'_shutdown_graceful',return_value=False):
                self.assertFalse(a._before_exit())
            self.assertIsNone(getattr(a,plan))
            self.assertFalse(a._closing)

    def test_native_modules(self):
        with patch.object(m,'system32_113',return_value=r'C:\Windows\Sysnative'):
            self.assertEqual(m._system_env132()['PSModulePath'],r'C:\Windows\System32\WindowsPowerShell\v1.0\Modules')

    def test_retry_evidence(self):
        t=v.Safe('test_crc_scan')
        try:
            t.setUp()
            t.prepare()
            t.rows=t.rows[:1]
            t.scan.side_effect=[v.ok,(*v.ok[:-1],'first'),(*v.ok[:-1],'second')]
            t.apply()
            self.assertEqual(t.scan.call_count,3)
            for call in t.scan.call_args_list:
                self.assertIsNotNone(call.kwargs.get('scan_identity'))
                self.assertTrue(callable(call.kwargs.get('progress_cb')))
            with closing(v.m.x_db(t.api)) as db:
                held=v.m.active_hold(db,t.cfg['disk20'])
                sample=json.loads(held['sample'])
                self.assertEqual((sample['first_mismatch'],sample['retry_sha']),('first','second'))
        finally:t.doCleanups()

    def test_scheduled_mismatch(self):
        with closing(m.x_db(self.api)) as db:
            db.execute("insert into files(run,path,size,status,extra) values('A','test',10,'refreshed','{}')")
            db.execute("insert into due(path,data,done) values('test',?,-2)",(json.dumps(dict(origin='A')),))
            summary=m.effectiveness12(db,'A')
            self.assertEqual(summary['mismatch'],1)
            self.assertEqual(summary['unknown'],0)

    def test_clean_journal(self):
        with closing(m.x_db(self.api)) as db:
            r=object.__new__(m.XRun)
            r.db=db
            r.id='test'
            r.disk='D'
            r.opt={'safe':False}
            r.cfg={'target':str(self.home)}
            p=str(self.home/'file')
            Path(p).write_bytes(b'test')
            for stage in ['COPYING','SCANNED','REPLACING','PARTIAL_MOVE','PENDING_VERIFY','MOVING']:
                r.begin(p,'move',4,1)
                r.phase(stage,tmp=m.to_win32_path(str(self.home/'missing.tmp')))
                r.settle_attempt132(p)
                flag=db.execute('select closed from journal where id=?',(r.jid,)).fetchone()[0]
                self.assertEqual(bool(flag),stage in ('COPYING','SCANNED'))

    def test_hidden_signers(self):
        self.assertIn('Authenticode',m.HTML_UI)
        self.assertIn('Podpis vydavatele',m.HTML_UI)

    def test_recovery_diagnostic(self):
        with closing(m.x_db(self.api)) as db:
            p=self.home/'a'
            data=dict(target=str(self.home),disk='D',tmp=str(p)+'.ssdrefresh.tmp')
            db.execute("insert into journal(id,path,stage,data) values(1,?,'COPYING',?)",(str(p),json.dumps(data)))
            db.commit()
            self.api._opt20['diagnostic']=True
            for action in ['restore','fragment']:
                with patch.object(m,'_recover_copy131',side_effect=AssertionError):
                    self.assertIn('error',self.api.lab_recover(1,action,'tmp'))
