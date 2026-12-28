"""13.2.3. Temporary files, synthetic volume IDs and mocked devices only."""
import json, tempfile, unittest, os
from pathlib import Path
from unittest.mock import patch, Mock
from contextlib import closing
from test_v100 import m

class Report1323(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.multiple(m,get_app_dir=lambda:str(self.home),is_admin=lambda:False,atexit=Mock()))
        self.a=m.RefreshBackendAPI()
        self.a._data_dir=str(self.home)
        self.row=dict(path=r'\\?\D:\Games\foo.bin',win_path=r'\\?\D:\Games\foo.bin',size=50,mtime_ns=10,enabled=True)

    def test_scoped_legacy(self):
        path=Path(self.a._log_path)
        records=[dict(self.row,status='pending_verify',identity=[1],pre_sha='abcd',path=name)
                 for name in (r'D:\games\\foo.bin',r'E:\Other\bar.bin')]
        path.write_text('\n'.join(map(json.dumps,records)),encoding='utf8')
        pending={};outside=set()
        with patch.object(m,'kernel32',Mock()),patch.object(m,'resolve_volume_info',return_value={}):
            m.load_done_log(str(path),1,False,pending,disk='DISK_D',target=r'D:\Games',outside=outside)
        self.assertEqual(list(pending),[(m._path_key(self.row['path']),50,10)])
        self.assertEqual(outside,{r'e:\other\bar.bin'})
        with patch.object(m,'kernel32',Mock()) as k,patch.object(m,'resolve_volume_info',return_value=dict(is_ready=True,vol_guid='disk_d',final_path='E:\\')):
            k.GetDriveTypeW.return_value=3
            self.assertFalse(m._legacy_other_volume(r'e:\alias\bar.bin',r'D:\Games','DISK_D'))

    def test_surrogate(self):
        path=m._copy_path1322('C:\\dir\\bad\ud800name.bin',False)
        self.assertTrue(path.startswith('C:\\dir\\badname.bin.recovered-'))
        path.encode('utf16')

    def test_queue_metadata(self):
        for key in ('size','mtime_ns'):
            row=dict(self.row,**{key:-1})
            Path(self.a._queue_path).write_text(json.dumps(dict(meta={},candidates=[row])),encoding='utf8')
            self.a._load_dry_queue_from_disk()
            self.assertFalse(self.a._last_dry_candidates)
            self.assertTrue(self.a._queue_error)

    def test_rollback(self):
        a=self.a
        a._last_dry_candidates=[self.row.copy()]
        a._last_dry_meta=dict(count=1,target='D:\\Games')
        a._dry_queue_ver=2
        self.assertTrue(a._save_dry_queue_locked())
        before=Path(a._queue_path).read_bytes()
        with patch.object(m.os,'remove',side_effect=OSError('denied')):
            res=a.remove_dry_queue_items([r'D:\Games\foo.bin'],2)
        self.assertFalse(res['ok'])
        self.assertEqual(a._dry_queue_ver,2)
        self.assertEqual(a._last_dry_candidates,[self.row])
        self.assertEqual(Path(a._queue_path).read_bytes(),before)
        a._load_dry_queue_from_disk()
        self.assertEqual(a._last_dry_candidates[0]['path'],r'D:\Games\foo.bin')

    def test_bad_rows(self):
        with closing(m.x_db(self.a)) as db:
            db.execute("insert into runs values('r',1,'D','D','APPLY',?)",(json.dumps(dict(policy={},method='move',block=4)),))
            for extra in ('{bad','[]','{"verified12":true}'):
                db.execute("insert into files(run,disk,path,size,avg,after,status,extra) values('r','D','x',50,1,2,'refreshed',?)",(extra,))
            db.execute("insert into due(disk,path,done,data) values('D','x',1,'{bad')")
            db.commit()
            self.assertEqual(m.method_stats(db,'D')[0]['count'],1)
            self.assertEqual(m.retention_summary(db,'D'),[])
            self.assertEqual(m.matched_methods(db,'D'),[])
        with patch.object(m,'resolve_volume_info',return_value=dict(vol_guid='D')):
            self.assertEqual(self.a.insight_view('D')['invalid'],3)
            self.assertEqual(self.a.verify_refresh('r')['invalid'],2)

    def test_plan(self):
        with closing(m.x_db(self.a)) as db:
            db.execute("insert into plan values(1,1,'{bad')")
            db.execute("insert into plan values(2,2,?)",(json.dumps(dict(target='D:\\test',apply=True)),))
            db.commit()
        self.a._opt20['schedule']=True
        with patch.object(self.a,'_launch20',return_value={'ok':True}) as launch:
            self.assertEqual(self.a.lab_tick()['invalid'],1)
            self.assertFalse(launch.call_args.args[0]['apply'])

    def test_profiles(self):
        a=self.a
        self.assertFalse(a.save_custom_profile('nan',{'threshold':float('nan')})['ok'])
        self.assertTrue(a.save_custom_profile('demo',{'threshold':1})['ok'])
        with patch.object(m,'_atomic_write_json',side_effect=OSError('readonly')):
            self.assertFalse(a.delete_custom_profile('demo')['ok'])
            self.assertFalse(a.save_custom_profile('new',{})['ok'])
        self.assertEqual(list(a._config_data['profiles']),['demo'])
        a._config_data['profiles']={str(i):{} for i in range(100)}
        self.assertFalse(a.save_custom_profile('extra',{})['ok'])

    def test_unsigned(self):
        f=self.home/'next.exe'
        f.write_bytes(b'unsigned')
        with patch.object(m,'SIGNERS12',frozenset()):
            with self.assertRaises(ValueError):m.verify_saved_update(f,m._binary_info(f))
            m.verify_saved_update(f,m._binary_info(f),verify_signer=False)

    def test_calibration_busy(self):
        self.a._probing=True
        with patch.object(m,'profile12') as profile:
            self.assertEqual(self.a.calibration(str(self.home)),{})
            profile.assert_not_called()

    def test_history(self):
        p=Path(self.a._log_path)
        p.write_text('{}',encoding='utf8')
        self.assertFalse(self.a.delete_history()['ok'])
        self.assertTrue(self.a.delete_history(True)['ok'])
        self.assertEqual(next(self.home.glob('*.jsonl.*.bak')).read_text(),'{}')
