"""10.2. Pure helpers and isolated, temporary SQLite fixtures."""
from pathlib import Path
from types import SimpleNamespace as NS
from contextlib import closing
from unittest.mock import patch, Mock
import threading
import tempfile
import runpy
import unittest

m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
M=2**20

class Analytics(unittest.TestCase):
    def setUp(self):
        self.api=NS(_data_dir=self.enterContext(tempfile.TemporaryDirectory()),_running=False,_starting=False,
                    _closing=False,_lock=threading.Lock(),_opt20=m.x_options({}))
        self.db=self.enterContext(closing(m.x_db(self.api)))
    def test_age(self):
        for d in (0,1,29,30,89,90,179,180,364,365,729,730):
            self.assertEqual(m.data_age(86400*1000,(1000-d)*86400*10**9),d)
    def test_unknown(self):
        for n in ('?',0,-1,10**18,None):
            self.assertIsNone(m.data_age(100,n))
            self.assertFalse(m.age_allowed(100,n,1))
            self.assertTrue(m.age_allowed(100,n,0))
    def test_bins(self):
        self.assertEqual([m.age_group(i) for i in [0,30,90,180,365,730,None]],list(range(7)))
    def test_age_weight(self):
        rows=[dict(ts=1,mtime='1',size=1000,avg=speed,lim=150,p5=speed/2) for speed in [100,200]]
        a=m.age_summary(rows)[0]
        self.assertEqual(a['slow'],50)
        self.assertAlmostEqual(a['avg'],200/1.5)
        self.assertEqual(a['p5'],75)
    def test_time(self):
        self.assertEqual(m.saved_seconds(1000000000,100,200),5)
        self.assertEqual(m.saved_seconds(1000000000,200,100),-5)
        self.assertIsNone(m.saved_seconds(123,None,42))
    def candidate(self,name,n,avg):
        return dict(path=name,size=n,avg=avg,metrics=dict(threshold=1000))
    def test_budget(self):
        rows=[self.candidate('a',12*M,100),self.candidate('b',M,20)]
        self.assertEqual(m.budget_plan(rows,12*M,'gain',False)['rows'][0]['path'],'a')
        self.assertEqual(m.budget_plan(rows,12*M,'balance',False)['rows'][0]['path'],'b')
        self.assertEqual(m.budget_plan(rows,M-1,'small',False)['bytes'],0)
    def test_selective(self):
        row=self.candidate('a',10*M,100)
        row.update(ranges=[[0,M],[3*M,5*M]])
        self.assertEqual(m.budget_plan([row],3*M,'gain',True)['bytes'],3*M)
    def test_no_reenable(self):
        items=[self.candidate(str(i),M,10) for i in range(3)]
        items[0]['enabled']=False
        items[1]['metrics']['busy']=True
        items[2]['metrics']['low_gain']=True
        self.assertFalse(m.budget_plan(items,100*M,'small',False)['rows'])
    def test_stale(self):
        self.api._dry_queue_ver=5
        self.assertIn('error',m.RefreshBackendAPI.plan_budget(self.api,1,'balance',4))
    def test_budget_invalid(self):
        for value in (0,-1,float('inf'),float('nan')):
            self.assertRaises(ValueError,m.budget_plan,[],value,'small',False)
    def test_budget_commit(self):
        self.api._dry_queue_ver=1
        self.api._last_dry_candidates=[self.candidate('a',2*M,1),self.candidate('b',M,1)]
        self.api._save_dry_queue_locked=Mock(return_value=True)
        self.api._dry_queue_summary_locked=lambda:{}
        plan=m.RefreshBackendAPI.plan_budget(self.api,1/1024,'small')
        self.assertEqual(plan['bytes'],M)
        self.api._save_dry_queue_locked.assert_not_called()
        plan=m.RefreshBackendAPI.plan_budget(self.api,1/1024,'small',1)
        self.assertEqual(plan['version'],2)
        self.assertFalse(self.api._last_dry_candidates[0]['enabled'])
        self.api._save_dry_queue_locked.assert_called_once()
    def test_conditions(self):
        self.assertEqual(m.explain_run({},[]),['unknown'])
        self.assertCountEqual(m.explain_run(dict(before=dict(temp_c=70,media_errors=1),busy12=2,recovered12=1,repeat12=1),[]),
                               ['health','busy','hot','jitter','persistent'])
    def test_age_evidence(self):
        stats=m.age_summary([])
        stats[0].update(count=3,avg=1000)
        stats[4].update(count=2,avg=460)
        self.assertNotIn('age',m.explain_run({},stats))
        stats[4]['count']=3
        self.assertIn('age',m.explain_run({},stats))
    def test_detail(self):
        r=NS(blocks=[(i*4096,4096,1+i) for i in range(120)],ext=[(0,120,2)],cs=4096,
             diag=dict(fs='NTFS',base=4096,sector=512,length=M),trials={0:[2,1,1]})
        d=m.detail_map(r)
        self.assertEqual(d['worst'][0][4:], [24,[2,1,1]])
        self.assertLessEqual(len(d['tiles']),96)
        self.assertEqual(len(d['worst']),32)
        self.assertEqual(d['p99'],2.048)
    def test_mismatch_identity(self):
        self.db.execute("insert into files(id,status,path,extra) values(1,'scan','demo',?)",(m.x_json(dict(detail12=dict(identity=['bad']))),))
        self.db.commit()
        self.api._probing=False
        with patch.object(m,'confirm_slow_zone') as read:
            self.assertIn('error',m.RefreshBackendAPI.insight_file(self.api,1,0))
            read.assert_not_called()
            self.assertFalse(self.api._starting)
    def test_all_methods(self):
        for i,k in enumerate(['replace','hybrid','move','move']):
            self.db.execute('insert into runs values(?,?,?,?,?,?)',(str(i),1,'X','root','APPLY',m.x_json(dict(policy=dict(safe=i==3),block=4,method=k))))
            self.db.execute('insert into files(run,disk,path,size,avg,after,status,extra) values(?,?,?,?,?,?,?,?)',
                            (str(i),'X','f'+str(i),M,200,400,'refreshed',m.x_json(dict(verified12=True,cost=M))))
        for fn in (m.method_stats,m.matched_methods):
            self.assertEqual({v['method'] for v in fn(self.db,'X')},{'V1','V2','V3','V4'})
            self.assertFalse(fn(self.db,'Y'))
        self.db.execute("update files set path='same'")
        self.assertFalse(m.matched_methods(self.db,'X'))
    def test_retention(self):
        for days in [1,7,30,90,180]:
            data=dict(created=1,checked=1+86400*days,method12='V1',block=16,before=100,after=900,measured=800)
            self.db.execute('insert into due(disk,done,data) values(?,?,?)',('D',1,m.x_json(data)))
        self.assertEqual([v['days'] for v in m.retention_summary(self.db,'D')],[1,7,30,90,180])
    def test_schedule(self):
        data=dict(days=30,target='folder',block=4)
        self.db.execute("insert into due(disk,path,due,boot,data) values('D','a',1000,'',?)",(m.x_json(data),))
        self.db.commit()
        self.api._opt20.update(long_term=True)
        self.api._lang='en'
        self.api._launch20=Mock(return_value={'ok':True})
        with patch.object(m.time,'time',return_value=900):
            m.RefreshBackendAPI.lab_tick(self.api,True)
            self.api._launch20.assert_not_called()
        with patch.object(m.time,'time',return_value=1010):
            self.assertTrue(m.RefreshBackendAPI.lab_tick(self.api)['ok'])
        self.api._launch20.assert_called_once()
    def test_games(self):
        opts=m.x_options({})
        opts.update(game_root=r'D:\demo',game_archives=True)
        for file in [r'D:\demo\save.sav',r'D:\demo\Mods\a.pak',r'D:\demo\Settings\a.zip',r'D:\demo\bin.exe',r'D:\demo2\data.pak']:
            self.assertTrue(m.x_excluded(file,opts),file)
        self.assertFalse(m.x_excluded(r'D:\demo\data.pak',opts))
    def test_game_busy(self):
        import subprocess
        for path in [b'D:\\Games\\Demo\\game.exe\r\n',b'D:\\Steam\\steam.exe\r\n',b'']:
            with patch.object(subprocess,'run',return_value=NS(stdout=path)):
                self.assertFalse(m.game_guard(r'D:\Games\Demo'))
    def test_survey_depth(self):
        for total in (4096,512*777777,2**42):
            for depth in (25,200,1000,10000):
                plan=m.survey_plan(total,512,depth)
                self.assertTrue(all(x%512==0 and y%512==0 and 0<=x<y<=total for x,y in plan))
                self.assertTrue(all(plan[i-1][1]<=plan[i][0] for i in range(1,len(plan))))
                self.assertEqual(sum(b-a for a,b in plan),max(512,total//512*depth//10000*512))
    def test_coverage(self):
        d=dict(m.diag_new(),total=512*777777,sector=512,depth=200,block=M)
        m.diag_pass(d,lambda *args:3,Mock(),Mock(),False,True,10)
        self.assertEqual(sum(d['counts']),d['goal'])
        self.assertEqual(d['done'],d['goal'])
        self.assertLess(d['done'],d['total'])
    def test_resume(self):
        d=dict(m.diag_new(),stamp=1234,total=2*M,sector=512,disk=4,guid='V',layout_id='a',block=M,status='Stop',depth=10000)
        def stop(v):raise m.StopRequested()
        self.assertRaises(m.StopRequested,m.diag_pass,d,lambda *args:1,Mock(),stop,False,True,10)
        m.survey_snapshot(self.api,d)
        for key in ('disk','guid','layout_id','total','vol_serial','base','length'):
            self.assertRaises(ValueError,m.survey_restore,self.api,{**d,key:'changed'},1234)
        copy=m.survey_restore(self.api,d,1234)
        read=Mock(return_value=4)
        m.diag_pass(copy,read,Mock(),Mock(),False,True,10)
        read.assert_called_once_with(M,M)
        self.assertEqual(sum(copy['counts']),2*M)
    def test_history_limit(self):
        d=dict(m.diag_new(),disk=1)
        for i in range(32):m.survey_snapshot(self.api,dict(d,stamp=i))
        self.assertEqual(len(m.survey_history(self.api,d)),30)
    def test_legacy_defaults(self):
        self.assertTrue(self.api._opt20['auto_profile'])
        self.assertFalse(self.api._opt20['min_age'])
        self.assertFalse(self.api._opt20['long_term'])
        self.assertRaises(ValueError,m.x_options,dict(min_age=100000))

if __name__=='__main__':unittest.main()
