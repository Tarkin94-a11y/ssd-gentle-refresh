"""Read-only diagnostics tests. No disk handle is opened."""
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
from types import SimpleNamespace
import threading
import struct
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
M=2**20

class Diagnostics(unittest.TestCase):
    def setUp(self):
        self.data=dict(m.diag_new(),total=8*M,block=M,sector=512,base=M,length=6*M,
                       fs='NTFS',disk=1,guid='vol',layout_id='geometry',vol_serial=3,ranges=[],indexed=0)
        self.api=SimpleNamespace(_lock=threading.Lock(),_diag_files=self.data,_diag_raw={},
                   _diag_pair={},_running=False,_job_kind='',_admin_mode=True)
    def test_histogram_edges(self):
        for v in [0,.25,.251,1,1.01,256,256.01]:m.lat_add(self.data['bins'],v)
        self.assertEqual(self.data['bins'],[2,1,1,1,0,0,0,0,0,0,1,1])
    def test_adaptive_bounds(self):
        self.assertEqual([m.diag_block(s)//M for s in [0,250,500,1000,2000,9000]],[1,1,2,4,8,16])
    def test_calibration(self):
        read=Mock(return_value=4)
        m.diag_pass(self.data,read,Mock(),Mock(),True,True,10)
        self.assertEqual(self.data['block'],4*M)
        self.assertEqual(read.call_count,5)
        self.assertEqual(sum(self.data['bins']),2)
    def test_median(self):
        self.data.update(total=M)
        read=Mock(side_effect=[70,1,3])
        m.diag_pass(self.data,read,Mock(),Mock(),False,True,20)
        self.assertEqual(read.call_count,3)
        self.assertEqual(self.data['recovered'],1)
        self.assertEqual(set(self.data['cells']),{3})
    def test_persistent_slow(self):
        self.data.update(total=M)
        m.diag_pass(self.data,Mock(side_effect=[70,80,2]),Mock(),Mock(),False,True,20)
        self.assertEqual(set(self.data['cells']),{70})
        self.assertEqual(self.data['recovered'],0)
    def test_tail_no_retry(self):
        self.data.update(total=M+512)
        read=Mock(return_value=30)
        m.diag_pass(self.data,read,Mock(),Mock(),False,False,10)
        read.assert_called_with(M,512)
        self.assertEqual(self.data['done'],M+512)
    def test_error(self):
        with self.assertRaises(OSError):
            m.diag_pass(self.data,Mock(side_effect=[1,OSError()]),Mock(),Mock(),False,True,20)
        self.assertEqual(self.data['done'],M)
    def test_stop(self):
        read=Mock()
        with self.assertRaises(m.StopRequested):
            m.diag_pass(self.data,read,Mock(side_effect=m.StopRequested()),Mock(),True,True,20)
        read.assert_not_called()
    def test_mapping(self):
        m.diag_index(self.data,'file',[(0,8192,10)],[(0,1,2),(1,1,7)],4096)
        for lcn,off in [(2,0),(7,4096)]:
            v=m.RefreshBackendAPI.diag_view(self.api,False,-1,str((M+lcn*4096)//512))
            self.assertEqual(v['paths'][0][2:],['file',off])
        self.assertEqual(self.data['indexed'],2)
    def test_holes(self):
        m.diag_index(self.data,'file',[(0,8192,10)],[(0,1,-1),(1,1,1000000000)],4096)
        self.assertFalse(self.data['ranges'])
    def test_disk_change(self):
        self.api._diag_raw=dict(self.data,guid='new')
        self.data['ranges']=[(0,512,'a',0)]
        self.assertFalse(m.RefreshBackendAPI.diag_view(self.api,True,0)['paths'])
    def test_lba_bounds(self):
        for lba in ['-1','1.5','2e5','16384']:
            self.assertIn('error',m.RefreshBackendAPI.diag_view(self.api,False,-1,lba))
    def test_reject_bad_geometry(self):
        with patch.object(m,'diag_ioctl',return_value=struct.pack('<20xIq',512,513)):
            self.assertRaises(ValueError,m.diag_geometry,0)
    def test_no_admin(self):
        self.api._admin_mode=False
        with patch.object(m,'diag_info') as info:
            self.assertFalse(m.RefreshBackendAPI.diag_preview(self.api,'D:\\')['ok'])
            info.assert_not_called()
    def test_no_paths(self):
        for target in ['D:\\games','\\\\server\\share','\\\\.\\PhysicalDrive0']:
            self.assertFalse(m.RefreshBackendAPI.diag_preview(self.api,target)['ok'])
    def test_changed_preview(self):
        self.api.diag_preview=lambda root:dict(ok=True,info={'disk':1})
        self.assertFalse(m.RefreshBackendAPI.diag_start(self.api,'E:\\',{'disk':2},1,20,True)['ok'])
    def test_busy(self):
        self.api._running=True
        self.api.diag_preview=lambda root:dict(ok=True,info={'disk':1})
        self.assertFalse(m.RefreshBackendAPI.diag_start(self.api,'E:\\',{'disk':1},1,20,True)['ok'])
        self.assertFalse(m.RefreshBackendAPI.stop_job(self.api,True)['ok'])
    def test_only_read(self):
        self.api._progress={}
        with patch.object(m,'diag_open',side_effect=OSError()) as op,patch.object(m,'acquire_physical_disk_mutex',return_value=(1,True)),patch.object(m,'release_physical_disk_mutex') as release:
            self.api._pause_event=threading.Event()
            m.diag_worker(self.api,'E:\\',dict(disk=1,total=M,sector=512),M,10,True)
            op.assert_called_once_with(r'\\.\PhysicalDrive1',m.GENERIC_READ,m.FILE_FLAG_NO_BUFFERING)
            release.assert_called_once_with(1)
            self.assertFalse(self.api._running)

if __name__=='__main__':unittest.main()
