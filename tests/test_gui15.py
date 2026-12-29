"""Only in-memory benchmark snapshots, never a physical drive."""
from types import SimpleNamespace
import threading
import unittest
from test_v100 import m


class RegionLookup(unittest.TestCase):
    def setUp(self):
        layout=dict(fs="NTFS",disk=1,guid="vol",vol_serial=8,layout_id="layout",sector=512,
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

    def test_selection_not_limited_to_preview(self):
        names = [f'f{i}' for i in range(105)]
        self.files.update(run_id='r', complete=True, target='folder',
                          ranges=[(0,4096,p,0) for p in names]+[(4096,8192,'other',0)])
        self.api._last_dry_meta = dict(scan_run_id='r',target='folder')
        self.api._dry_queue_ver = 9
        self.api._last_dry_candidates = [dict(path=p,size=5) for p in names+['other']]
        def plan():
            return m.RefreshBackendAPI.benchmark_files15(self.api,42,0,True)
        result = plan()
        self.assertTrue(result['truncated'])
        self.assertEqual(len(result['paths']),100)
        self.assertEqual(result['count'],105)
        self.assertEqual(result['disabled'],['other'])
        self.files['truncated']=True
        self.assertFalse(plan()['can_select'])
        self.files['truncated']=False
        self.api._last_dry_meta['scan_run_id']='different'
        self.assertFalse(plan()['can_select'])
        self.files['complete']=False
        self.assertEqual(plan()['error'],'scan')

    def test_stale_map_never_returns_file_locations(self):
        self.api._diag_pair={}
        self.files['stale15']=True
        self.assertFalse(m.RefreshBackendAPI.diag_view(self.api,lba='0')['paths'])
        self.api._running=True
        self.assertEqual(self.lookup(0)['error'],'stale')

    def test_map_rejects_mismatches_and_missing_target(self):
        self.api._diag_pair={}
        self.files.update(run_id='r',target='folder',complete=True)
        self.api._last_dry_meta=dict(scan_run_id='r')
        self.assertFalse(self.lookup(0)['can_select'])
        for key in ('_starting','_probing','_closing'):
            setattr(self.api,key,True)
            self.assertEqual(self.lookup(0)['error'],'stale')
            setattr(self.api,key,False)
        self.api._last_dry_meta['target']='folder'
        self.assertTrue(self.lookup(0)['can_select'])
        for k in ('disk','guid','vol_serial','layout_id','total','base','length','sector','fs'):
            self.api._diag_raw=dict(self.files,**{k:self.files[k]+1 if isinstance(self.files[k],int) else 'wrong'})
            self.assertFalse(m.RefreshBackendAPI.diag_view(self.api,True,lba='0')['paths'],k)
            self.assertFalse(m.map_queue151(self.api._diag_raw,self.files,self.api._last_dry_meta,42))
        self.d.update(stamp=1)
        self.assertFalse(m.map_queue151(self.d,self.files,self.api._last_dry_meta,True))

    def test_invalid_extent_is_not_a_sparse_hole(self):
        self.files.update(indexed=0,truncated=False,ranges=[])
        m.diag_index(self.files,'a',[(0,4096,1)],[(0,1,-1)],4096)
        self.assertFalse(self.files['truncated'])
        m.diag_index(self.files,'a',[(0,4096,1)],[(0,1,999999)],4096)
        self.assertTrue(self.files['truncated'])
