from pathlib import Path
import runpy,threading,unittest,tempfile,os
from unittest.mock import patch,Mock
from types import SimpleNamespace
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
M=2**20
class Scan(unittest.TestCase):
 def setUp(self):
    self.info=dict(disk=0,base=3*M,length=2*M+4096,sector=4096,total=12*M,guid='test')
 def test_range(self):
    self.assertEqual(m.partition_offset(self.info,2*M,4096),5*M)
    for off,n in [(-4096,4096),(2*M,8192),(1,4096),(0,0),(0,4097)]:
        self.assertRaises(ValueError,m.partition_offset,self.info,off,n)
 def test_worker(self):
    api=SimpleNamespace(_lang='en',_emit_log=Mock(),_lock=threading.Lock(),_progress={},_stop_event=threading.Event(),_pause_event=threading.Event())
    kernel=Mock()
    def read(h,buf,n,got,overlap):
        got._obj.value=n
        return 1
    kernel.ReadFile.side_effect=read
    self.enterContext(patch.object(m,'kernel32',kernel))
    for k,v in [('diag_info',self.info),('diag_geometry',(4096,12*M)),('acquire_physical_disk_mutex',(1,True)),('release_physical_disk_mutex',None),('x_smart',{}),('AlignedBuffer',Mock()),('diag_open',1)]:
        self.enterContext(patch.object(m,k,return_value=v))
    with patch.object(m,'survey_snapshot') as save:
        m.diag_worker(api,'C:\\',self.info,M,60000,False,partition=True)
        save.assert_not_called()
    self.assertEqual(api._diag_raw['status'],'OK')
    self.assertIn('thermal_unknown',api._diag_raw)
    self.assertEqual(api._diag_raw['done'],2*M+4096)
    self.assertEqual([c.args[1].value for c in kernel.SetFilePointerEx.call_args_list],[3*M,4*M,5*M])
    self.assertEqual([c.args[2] for c in kernel.ReadFile.call_args_list],[M,M,4096])
    kernel.WriteFile.assert_not_called()
 def test_filter(self):
    root=Path(self.enterContext(tempfile.TemporaryDirectory()))
    (root/'Windows').mkdir()
    (root/'Windows'/'demo').write_bytes(b'test')
    (root/'tiny').write_bytes(b'1')
    (root/'large').write_bytes(b'1234')
    stats={}
    items=list(m.iter_eligible_files(str(root),3,False,False,False,stats,threading.Event(),threading.Event()))
    self.assertEqual(len(items),1)
    self.assertEqual(stats['skip_system_items'],1)
    self.assertEqual(stats['skip_small_bytes'],1)
 def test_summary(self):
    st=dict(scanned_bytes=29830408276)
    m.scan_skip(st,'locked',400000000)
    text=m.scan_summary(st,int(182.5*2**30),'cs')
    self.assertIn('27.78 GiB',text)
    self.assertIn('15.22 %',text)
    self.assertNotIn('100 %',text)
 def test_guard(self):
    for d,r in [(25,0),(10000,1)]:
        self.assertFalse(m.RefreshBackendAPI.diag_start(None,'C:\\',{},1,20,False,d,r,True)['ok'])
if __name__=='__main__':unittest.main()
