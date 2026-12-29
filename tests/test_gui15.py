"""Only in-memory benchmark snapshots, never a physical drive."""
from types import SimpleNamespace
import threading
import unittest
from test_v100 import m


class RegionLookup(unittest.TestCase):
    def setUp(self):
        layout=dict(disk=1,guid="vol",vol_serial=8,layout_id="layout",sector=512,
                    total=1025*4096,base=0,length=1025*4096)
        self.files=dict(layout,fs="NTFS",ranges=[(0,4096,"a",0),(4096,8192,"b",0),
                                              (8192,12288,"c",0),(1024*4096,1025*4096,"end",0)])
        self.d=dict(layout,status="OK",stamp=42,block=4096,benchmark="sample",curve=[1]*512)
        self.api=SimpleNamespace(_lock=threading.Lock(),_running=False,_bench131=self.d,_diag_files=self.files)

    def lookup(self,i):
        return m.RefreshBackendAPI.benchmark_files15(self.api,42,i)

    def test_sample(self):
        self.assertEqual(self.lookup(0)["paths"],[("a",4096)])
        self.assertEqual(self.lookup(1)["paths"],[("c",4096)])
        self.assertEqual(self.lookup(511)["paths"],[("end",4096)])

    def test_full(self):
        self.d['benchmark']="full"
        self.assertEqual(self.lookup(0)["paths"],[("a",4096),("b",4096),("c",4096)])
        self.assertEqual(self.lookup(511)["last"],1025*8-1)

    def test_no_guessing(self):
        for k in ('disk','guid','vol_serial','layout_id','total','base','length','sector'):
            value=self.files.pop(k)
            self.assertEqual(self.lookup(0)['error'],'scan')
            self.files[k]=value
        self.files['stale15']=True
        self.assertEqual(self.lookup(0)['error'],'scan')
        self.assertEqual(self.lookup(True)['error'],'slot')
        self.d['curve'][0]=None
        self.assertEqual(self.lookup(0)['error'],'stale')
