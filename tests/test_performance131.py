"""Only disposable files or generated timings. Never open a raw drive."""
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import unittest, threading, runpy, tempfile
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
M=2**20

class Performance(unittest.TestCase):
    def test_connections(self):
        for bus,speed,base in [('USB',460,250),('SATA',520,250),('NVMe',8750,3500)]:
            p=m.preflight_profile([(64*M,speed)]*12,16,dict(bus_type=bus),40,False,base,None)
            self.assertEqual((p['avg'],p['p5']),(speed/2,speed*.3))

    def test_reject(self):
        for speeds,temp,busy,past in [([8000]*6,40,False,None),([8000]*9,60,False,None),
                ([8000]*9,27,True,None),([5000]*9,27,False,dict(median=8000)),
                ([1100]*12,40,False,None),([4200,10000]*6,30,False,None)]:
            self.assertIsNone(m.preflight_profile([(64*M,v) for v in speeds],16,{},temp,busy,3500,past))

    def test_plan(self):
        for k in m.BENCH_KIB:
            block=k*1024
            total=720*block+4096
            sample=list(m.bench_plan(total,block,False))
            self.assertEqual(len(set(sample)),512)
            self.assertEqual(sample[0][0],0)
            self.assertEqual(sample[-1][0],719*block)
            full=list(m.bench_plan(total,block,True))
            self.assertEqual(sum(n for _,n in full),total)
            self.assertTrue(all(i%4096==n%4096==0 and i+n<=total for i,n in sample+full))

    def test_statistics(self):
        d=dict(m.diag_new(),total=1024*M,benchmark='sample')
        d['block']=M
        m.bench_pass(d,lambda pos,n:10 if pos<100*M else 1,lambda:None,lambda _:None)
        self.assertEqual(d['done'],512*M)
        self.assertEqual(d['p5'],104)
        self.assertAlmostEqual(d['avg'],512*M/1000/(50*10+462))
        self.assertEqual(d['max_ms'],10)
        self.assertNotIn(None,d['curve'])

    def test_stop(self):
        d=dict(m.diag_new(),total=512*M,benchmark='full')
        d['block']=M
        def stop():
            if d['done']==M:raise m.StopRequested()
        with self.assertRaises(m.StopRequested):
            m.bench_pass(d,lambda *a:2,stop,lambda d:None)
        self.assertEqual(d['done'],M)
        self.assertNotIn('p5',d)

    def test_io(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'probe.bin'
            content=bytes(range(256))*(8*M//256+16)
            p.write_bytes(content)
            direct=m.diag_open
            def safe_open(name,access,flags):
                self.assertEqual(access,m.GENERIC_READ)
                self.assertEqual(flags,m.FILE_FLAG_NO_BUFFERING)
                return direct(str(p),access,flags)
            for total,expected in [(len(content),'OK'),(16*M,'Error')]:
                info=dict(disk=99,guid='test',sector=4096,total=total)
                api=SimpleNamespace(_lock=threading.Lock(),_stop_event=threading.Event(),
                    _pause_event=threading.Event(),_progress={})
                with patch.multiple(m,diag_open=safe_open,diag_geometry=lambda h:(4096,total),
                    diag_info=lambda r:info,diag_layout=lambda r:info,x_smart=lambda r:{'temp_c':35},
                    acquire_physical_disk_mutex=lambda n:(1,True),release_physical_disk_mutex=lambda t:None):
                    m.diag_worker(api,'test',info,8*M,20,False,benchmark='full')
                self.assertTrue(api._bench131['status'].startswith(expected),api._bench131['status'])
                self.assertEqual(api._bench131['done'],len(content) if expected=='OK' else 8*M)
                self.assertEqual(p.read_bytes(),content)
