"""Local 13.2.4 checks. No system configuration changes or real drive aliases."""
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import patch, Mock
import json, tempfile, unittest
from test_v100 import m


class Report1324(unittest.TestCase):
    def test_constants_and_exponents(self):
        for token in ('NaN','Infinity','-Infinity','1e999','-1e999'):
            with self.subTest(token=token):
                self.assertIsNone(m._history_dict132('{"samples":[{"x":'+token+'}]}'))
        self.assertEqual(m._history_dict132('{"n":1.25e2,"s":"NaN"}'),dict(n=125.0,s='NaN'))

    def test_invalid_rows_do_not_poison_statistics(self):
        with tempfile.TemporaryDirectory() as d,closing(m.x_db(SimpleNamespace(_data_dir=d))) as db:
            db.execute("insert into runs values('r',1,'D','D','APPLY',?)",
                       (json.dumps(dict(policy={},method='move',block=16)),))
            for token in ('NaN','Infinity','-Infinity','1e999','100'):
                db.execute("insert into files(run,disk,path,size,avg,after,status,extra) values('r','D',?,100,10,20,'refreshed',?)",
                           (token,'{"verified12":true,"cost":'+token+'}'))
                db.execute("insert into due(disk,done,data) values('D',1,?)",
                           ('{"created":10,"checked":86410,"before":10,"after":20,"block":16,"measured":'+token+'}',))
            invalid=set()
            methods=m.method_stats(db,'D',invalid)
            self.assertEqual((methods[0]['count'],methods[0]['cost']),(1,100))
            self.assertEqual(m.matched_methods(db,'D',invalid),[])
            results=m.retention_summary(db,'D',invalid)
            self.assertEqual(len(invalid),8)
            self.assertEqual(results[0]['values'],[1,10,20,100])
            json.dumps([methods,results],allow_nan=False)

    def test_retention_time_overflow(self):
        with tempfile.TemporaryDirectory() as d,closing(m.x_db(SimpleNamespace(_data_dir=d))) as db:
            bad=set()
            for created,checked in [(10,86410),(-1e308,1e308),(1e308,-1e308),(10,10**400)]:
                data=dict(created=created,checked=checked,before=10,after=20,measured=25)
                row=db.execute("insert into due(disk,done,data) values('D',1,?)",(json.dumps(data),))
                if checked!=86410:
                    bad.add(('due',row.lastrowid))
            invalid=set()
            results=m.retention_summary(db,'D',invalid)
            self.assertEqual(invalid,bad)
            self.assertEqual(len(results),1)
            self.assertEqual(results[0]['n'],1)
            self.assertEqual(results[0]['values'],[1,10,20,25])
            json.dumps(results,allow_nan=False)

    def test_missing_alias(self):
        path=r'x:\missing\file.bin'
        with patch.object(m,'kernel32') as kernel,patch.object(m,'resolve_volume_info') as resolve:
            kernel.GetDriveTypeW.return_value=3
            for guid,outside in [('disk_d',False),('other',True),('',False)]:
                resolve.side_effect=[dict(is_ready=True,vol_guid='HOST',final_path=''),
                                     dict(is_ready=True,vol_guid=guid,is_subst=True)]
                self.assertEqual(m._legacy_other_volume(path,r'D:\Games','DISK_D'),outside)
                self.assertEqual(resolve.call_args.args[0],'x:\\')
            resolve.side_effect=[OSError('gone'),dict(is_ready=True,vol_guid='DISK_D')]
            self.assertFalse(m._legacy_other_volume(path,r'D:\Games','DISK_D'))

    def test_existing_mount_wins(self):
        with patch.object(m,'kernel32') as kernel,patch.object(m,'resolve_volume_info') as resolve:
            kernel.GetDriveTypeW.return_value=3
            resolve.return_value=dict(is_ready=True,vol_guid='OTHER',final_path=r'X:\mount\f')
            self.assertTrue(m._legacy_other_volume(r'x:\mount\f',r'D:\Games','DISK_D'))
            resolve.assert_called_once()

    def test_legacy_record_stays_pending(self):
        with tempfile.TemporaryDirectory() as d,patch.object(m,'kernel32') as kernel,patch.object(m,'resolve_volume_info') as resolve:
            kernel.GetDriveTypeW.return_value=3
            resolve.return_value=dict(is_ready=True,vol_guid='D',is_subst=True,final_path='')
            p=m.Path(d)/'history.jsonl'
            p.write_text(json.dumps(dict(path=r'X:\gone.bin',size=10,mtime_ns=1,status='sha_mismatch',pre_sha='abc',identity=[1])),encoding='utf8')
            pending={};outside=set()
            m.load_done_log(str(p),0,True,pending,disk='D',target='D:\\',outside=outside)
            self.assertIn((r'x:\gone.bin',10,1),pending)
            self.assertFalse(outside)

    def test_mixed_diagnostics(self):
        error='Příliš žluťoučký'.encode('oem','replace')
        def launch(cmd,**params):
            params['stdout'].write('Výstup'.encode('utf-8'))
            params['stderr'].write(error)
            child=Mock()
            child.wait.return_value=1
            return child
        with patch.object(m,'_managed_child',side_effect=launch),patch.object(m,'_finish_group'),patch.object(m,'_system_env132',return_value={}):
            with self.assertRaises(OSError) as exc:m.ps113('test')
            self.assertIn('Výstup\n'+error.decode('oem'),str(exc.exception))
            code,raw=m.run113('mock.exe',[],2)
            self.assertEqual((code,raw),(1,'Výstup'.encode()+b'\n'+error))

    def test_decoding(self):
        for enc in ['utf-8-sig','utf-16','oem']:
            text='Příliš žluťoučký'.encode(enc,errors='replace')
            self.assertEqual(m._diagnostic_text1324(text),text.decode(enc))
