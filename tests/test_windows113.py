"""11.3. Never create a live restore point or execute servicing commands."""
from unittest.mock import patch, Mock
import threading,unittest
import test_v4 as base
from test_v4 import m
class Policies(unittest.TestCase):
    def setUp(self):
        self.runner=self.enterContext(patch.object(m,'run113',side_effect=AssertionError('unmocked Windows operation')))
    def test_allowed(self):
        for h in (30,60,69,70,100):
            d=dict(health_pct=h,temp_c=35)
            self.assertFalse(m.x_unsafe(d))
            m.write_gate113(d,False,'cs')
            self.assertEqual(bool(m.wear_note113(d,'cs')),h<70)
    def test_reads(self):
        for h in (0,1,9,10,29,60):
            self.assertFalse(m.x_unsafe(dict(temp_c=40,health_pct=h,pct_used=100-h)))
    def test_confirmation(self):
        for h in (10,15,29):
            with self.assertRaises(m.MoveSafetyStop):m.write_gate113(dict(health_pct=h),False,'en')
            m.write_gate113(dict(health_pct=h),True,'en')
    def test_block(self):
        for d in [dict(health_pct=0),dict(pct_used=100),dict(pct_used=110),dict(health_pct=9),dict(health_pct=90,pct_used=99),dict(media_errors=1),dict(crit_warning=2),dict(avail_spare=4,avail_spare_thresh=4)]:
            with self.assertRaises(m.MoveSafetyStop):m.write_gate113(d,True,'en')
    def test_invalid(self):
        self.assertTrue(m.x_unsafe(dict(health_pct=60)))
        self.assertTrue(m.x_unsafe(dict(temp_c=30,health_pct=float('nan'))))
    def test_sfc(self):
        for s in ('Windows Resource Protection did not find any integrity violations.','Ochrana prostředků systému Windows nenašla žádné porušení integrity.'):
            self.runner.side_effect=None
            self.runner.return_value=(0,s.encode('utf-16le'))
            self.assertEqual(m.sfc113(),'OK')
            self.assertEqual(self.runner.call_args.args[1],['/verifyonly'])
        self.runner.return_value=(0,b'')
        self.assertEqual(m.sfc113(),'UNKNOWN')
        self.runner.return_value=(1,b'Windows Resource Protection found integrity violations')
        self.assertEqual(m.sfc113(),'ISSUE')
    def test_dism(self):
        with patch.object(m,'ps113',return_value=dict(state='Healthy')) as p:
            self.assertEqual(m.dism113(True),'OK')
            self.assertIn('-ScanHealth',p.call_args.args[0])
            self.assertNotIn('-RestoreHealth',p.call_args.args[0])
            p.return_value=dict(state='Repairable')
            self.assertEqual(m.dism113(False),'ISSUE')
            p.return_value={}
            self.assertEqual(m.dism113(False),'UNKNOWN')
    def test_re(self):
        self.runner.side_effect=None
        for line,value in [('Windows RE status: Enabled','OK'),('Stav Windows RE: Zakázáno','OFF'),('???','UNKNOWN')]:
            self.runner.return_value=(0,line.encode('utf-16le'))
            self.assertEqual(m.re113(),value)
    def test_no_point(self):
        session=Mock(data={})
        self.assertTrue(m.windows113(session,{},False,Mock(),'cs'))
        self.runner.assert_not_called()
    def test_point(self):
        session=Mock(data={})
        with patch.object(m,'point113',return_value={'id':22,'label':'test'}),patch.object(m,'exists113',return_value=False):
            self.assertTrue(m.windows113(session,dict(point=True),False,Mock(),'en'))
            self.assertFalse(m.windows113(session,dict(point=True),True,Mock(),'en'))
            self.assertIn('22',session.data['windows113']['before']['Restore point'])
    def test_failed_point_choice(self):
        with patch.object(m,'point113',side_effect=OSError):
            session=Mock(data={});session.api._allow_without_point113.return_value=False
            with self.assertRaises(m.MoveSafetyStop):m.windows113(session,dict(point=True),False,Mock(),'en')
            session.api._allow_without_point113.return_value=True
            self.assertFalse(m.windows113(session,dict(point=True),False,Mock(),'en'))
    def test_unique(self):
        with patch.object(m,'ps113',return_value=dict(id=14,label='stale')):
            with self.assertRaises(ValueError):m.point113()
    def test_decision(self):
        a=m.RefreshBackendAPI.__new__(m.RefreshBackendAPI)
        a._lock=threading.Lock();a._point_question='A';a._point_answer=None
        self.assertFalse(a.point_decision('B',True))
        self.assertTrue(a.point_decision('A',False))
        self.assertFalse(a.point_decision('A',True))
        self.assertFalse(a._point_answer)
    def test_precheck_failure(self):
        with patch.object(m,'sfc113',return_value='UNKNOWN'),patch.object(m,'dism113',return_value='OK'),patch.object(m,'point113') as create:
            with self.assertRaises(m.MoveSafetyStop):m.windows113(Mock(data={}),dict(before=True,point=True),False,Mock(),'en')
            create.assert_not_called()
    def test_busy(self):
        a=m.RefreshBackendAPI.__new__(m.RefreshBackendAPI);a._lock=threading.Lock();a._running=True
        self.assertIn('error',a.windows_check('check'))
        self.assertIn('error',a.windows_check('other'))
        self.runner.assert_not_called()
class Run(unittest.TestCase):
    setUp=base.Safe.setUp
    worker=base.Safe.worker
    apply=base.Safe.apply
    def prepare(self):
        base.Safe.prepare(self)
        self.enterContext(patch.object(m,'run113',side_effect=AssertionError('Windows')))
        self.enterContext(patch.object(m,'v4_maintenance',return_value=[]))
        self.enterContext(patch.object(m,'x_smart',return_value=dict(temp_c=35,health_pct=60)))
        self.cfg['windows113']=dict(guid='C:\\',before=True,after=True)
    def test_v4_read(self):
        self.prepare()
        self.worker(**self.cfg,apply=False)
        self.assertTrue(self.api._last_dry_candidates,self.api._status)
        m.run113.assert_not_called()
    def test_prevents_writes(self):
        self.prepare()
        with patch.object(m,'sfc113',return_value='ISSUE'),patch.object(m,'dism113',return_value='OK'):
            self.apply()
            self.move.assert_not_called()
    def test_full_workflow(self):
        self.prepare()
        with patch.object(m,'sfc113',return_value='OK') as s,patch.object(m,'dism113',return_value='OK'):
            self.apply()
            self.assertEqual(self.move.call_count,2,self.api._status)
            self.assertEqual(s.call_count,2)
            self.assertEqual(self.api._review['data']['windows113']['after']['SFC'],'OK')
    def test_confirmation_required(self):
        self.prepare();m.x_smart.return_value=dict(temp_c=34,health_pct=20)
        self.apply();self.move.assert_not_called()
    def test_post_failed(self):
        self.prepare()
        with patch.object(m,'sfc113',side_effect=['OK','UNKNOWN']),patch.object(m,'dism113',return_value='OK'):
            self.apply()
            self.assertIn('post-check',self.api._status)

    def test_opt_out(self):
        self.prepare()
        self.cfg['windows113']=dict(guid='C:\\')
        self.apply()
        self.assertEqual(self.move.call_count,2,self.api._status)
        m.run113.assert_not_called()
    def test_point_yes_after_failure(self):
        self.prepare()
        self.cfg['windows113']=dict(guid='C:\\',point=True)
        with patch.object(self.api,'_allow_without_point113',return_value=True),patch.object(m,'point113',side_effect=OSError):
            self.apply()
            self.assertEqual(self.move.call_count,2,self.api._status)
    def test_point_no_after_failure(self):
        self.prepare()
        self.cfg['windows113']=dict(guid='C:\\',point=True)
        with patch.object(self.api,'_allow_without_point113',return_value=False),patch.object(m,'point113',side_effect=OSError):
            self.apply()
            self.move.assert_not_called()
    def test_new_alarm(self):
        self.prepare()
        m.x_smart.side_effect=[dict(temp_c=40,health_pct=60),dict(temp_c=40,media_errors=1),dict(temp_c=40,media_errors=1)]
        with patch.object(m,'sfc113',return_value='OK'),patch.object(m,'dism113',return_value='OK'):
            self.apply()
            self.move.assert_not_called()
    def test_changed_volume(self):
        self.prepare()
        self.cfg['windows113']=dict(guid='other',point=True)
        self.apply()
        self.move.assert_not_called()
        m.run113.assert_not_called()

import test_all_files as files
class WideRead(unittest.TestCase):
    setUp=files.Wide.setUp
    go=files.Wide.go
    def test_sixty(self):
        (self.dir/'sample.bin').write_bytes(b'Hello Windows')
        files.m.x_smart.return_value=dict(temp_c=35,health_pct=60,pct_used=40)
        self.go()
        self.assertEqual(self.a._stats['scanned_bytes'],13)
        self.assertIn('60',self.a._stats['wear_warning'])
