"""v12 offline regression cases. All files and databases are disposable."""
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch, Mock
import unittest, tempfile, time, sqlite3, json
from test_v4 import m

M=2**20
class Features(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.api=NS(_live20={},_data_dir=str(self.home),_opt20=dict(calibrate12=True))
        self.db=self.enterContext(closing(m.x_db(self.api)))
        self.drive=dict(model='Test',bus_type='NVMe',pcie_cur_gen=4,pcie_cur_width=4,temp_c=38)
        self.samples=[(64*M,8000)]*7
        self.vol=dict(vol_guid='TEST',real_root='D:\\',phys_nums=[1])
    def test_bus(self):
        for bus,avg in [('SATA',280),('ATA',280),('NVMe',3200),('USB',4000),('unknown',4000)]:
            d=dict(self.drive,bus_type=bus)
            if bus=='unknown':d.pop('pcie_cur_gen')
            p=m.calibrated(self.samples,16,d,None)
            self.assertEqual((p['avg'],p['p5']),(avg,avg*.6))
    def test_load(self):
        for samples,peak,busy in [(self.samples,60,False),(self.samples,33,True),(self.samples[:6],30,False),([(M,100)]*100,None,False),([(64*M,i) for i in [20,80,150,500,700,4000,8000]],30,False)]:
            self.assertIsNone(m.calibrated(samples,16,self.drive,peak,busy))
    def test_expiry(self):
        p=m.calibrated(self.samples,16,self.drive,40)
        for t,b,d in [(31,16,{}),(0,8,{}),(0,16,dict(temp_c=60)),(0,16,dict(pcie_cur_width=1)),(0,16,dict(model='B'))]:
            self.assertFalse(m.valid_profile(p,dict(self.drive,**d),b,p['ts']+86400*t))
    def test_learning(self):
        r=NS(mode='DRY-RUN',root='D:\\',cfg=dict(block_mb=16),opt=dict(history=True,calibrate12=True),data=dict(complete12=True,before={},after={},io=[]),disk='TEST',id='q',db=self.db,log=Mock())
        self.db.executemany("insert into files(run,size,avg,status) values('q',?,?,'scan')",self.samples)
        with patch.object(m,'device12',return_value=self.drive),patch.object(m,'resolve_volume_info',return_value=self.vol):
            m.learn12(r)
            self.assertEqual(r.data['calibration12']['median'],8000)
            self.db.execute("update files set avg=200")
            m.learn12(r)
            self.db.commit()
            self.assertEqual(m.profile12(self.api,self.vol,16)['avg'],3200)
            self.api._opt20['calibrate12']=False
            self.assertIsNone(m.profile12(self.api,self.vol,16))
    def test_fragmented(self):
        for cap in [13,8192,90001]:
            a=m.byte_map([(0,3,200),(3,5,50)],[(0,1,2),(1,3,0)],2,cap,100)
            self.assertEqual(sum(r[1] for r in a),8)
            self.assertEqual(sum(r[2] for r in a),5)
        self.assertEqual(m.byte_map([],[],None,0,20),[])
    def test_map(self):
        e=dict(bytes12=[[0,10,5,.1],[1,30,0,.1]],post12=[[0,10,2,.1],[1,30,2,.1]])
        for key,val in [('share12',12.5),('after12',10),('delta12',2.5),('avg12',200)]:
            a={}
            list(m.aggregate(a,e,512,key))
            c=m.map_values(a,512,key)
            self.assertEqual(c[0],[val,0,40])
            self.assertIsNone(c[1])
        self.assertFalse(list(m.aggregate({},dict(e,post12=[]),512,'delta12')))
    def test_outcomes(self):
        for avg,expected in [(100,'recovered'),(90,'improved'),(50,'slow'),(20,'regressed'),(None,'unknown')]:
            self.assertEqual(m.classify(50,avg,80,100),expected)
        self.assertEqual(m.classify(20,130,None,100,False),'unknown')
        self.assertEqual(m.classify(20,130,None,100,True),'recovered')
    def test_trend(self):
        rows=[dict(avg=v,ts=t,block=16,identity='id') for v,t in [(50,10000),(48,5000),(100,1)]]
        self.assertTrue(m.trend12(rows)['repeated'])
        rows[2]['identity']='different'
        self.assertFalse(m.trend12(rows)['repeated'])
        rows[1]['busy']=True
        self.assertIsNone(m.trend12(rows))
    def test_adaptive(self):
        self.assertIsNone(m.response12([1,1]))
        self.assertEqual(m.response12([1,1,10])['action'],'pause')
        self.assertEqual(m.response12([1]*12+[2]*10)['action'],'continue')
    def test_budget(self):
        row=dict(path='test',avg=10,size=100000,ranges=[[0,1],[2,5],[4095,4100]],metrics=dict(cluster12=4096,threshold=100))
        self.assertFalse(m.budget_plan([row],8191,'balance',True)['rows'])
        self.assertEqual(m.budget_plan([row],8192,'balance',True)['bytes'],8192)
        row['metrics']['retry12']=True
        self.assertFalse(m.budget_plan([row],999999,'balance',True)['rows'])
    def test_game(self):
        p=self.home/'steamapps'/'common'/'Game'
        p.mkdir(parents=True)
        for f in ['appmanifest_10.acf','data.vdf','.egstore/a.bin','downloading/x.pak']:
            self.assertTrue(m.game_sensitive12(str(p/f)))
        self.assertFalse(m.game_sensitive12(str(p/'content.pak')))
        r=NS(cfg=dict(apply=True),opt=dict(game_root=str(p),game_roots=[str(p)]),data={})
        with patch.object(m,'game_guard',return_value=True):
            m.watch_games12(r,True)
            (p.parents[1]/'appmanifest_10.acf').write_bytes(b'test')
            self.assertRaises(m.MoveSafetyStop,m.watch_games12,r,True)
        with patch.object(m,'game_guard',return_value=False):
            self.assertRaises(m.MoveSafetyStop,m.watch_games12,r,True)
    def test_publisher(self):
        with patch.object(m,'SIGNERS12',{'A'*64}),patch.object(m,'ps113') as ps:
            ps.return_value='A'*64
            m.check_publisher12("it's.exe")
            self.assertNotIn("it's.exe",ps.call_args.args[0])
            self.assertTrue(ps.call_args.kwargs['env_extra']['SGR_SIGNED_PATH'].endswith("it's.exe"))
            ps.return_value='B'*64
            self.assertRaises(ValueError,m.check_publisher12,'file')
            ps.side_effect=OSError()
            self.assertRaises(ValueError,m.check_publisher12,'file')
    def test_migration(self):
        self.db.execute('drop table calibration12')
        self.db.execute("insert into runs values('old',1,'D','D','DRY-RUN','{}')")
        self.db.commit()
        data=m.RefreshBackendAPI.lab_view(self.api,'old',metric='share12')
        self.assertEqual(data['run']['id'],'old')
        self.assertFalse(any(data['cells']))
    def test_compare(self):
        for name,avg in [('one',1000),('two',100)]:
            self.db.execute("insert into runs values(?,1,'D','D','DRY-RUN',?)",(name,json.dumps(dict(block=16))))
            self.db.execute("insert into files(run,disk,path,size,mtime,avg,status,extra) values(?,'D','file',1,'123',?,'scan',?)",(name,avg,json.dumps(dict(id_before12=['1','3','1','123']))))
        self.db.commit()
        compare=m.RefreshBackendAPI.comparison12
        self.assertEqual(compare(self.api,'two','one')['changes'][0][-1],-90)
        self.db.execute("update files set extra='{}' where run='two'")
        self.db.commit()
        self.assertEqual(compare(self.api,'two','one')['matched'],0)
        self.assertRaises(ValueError,compare,self.api,'two','one',1024)

