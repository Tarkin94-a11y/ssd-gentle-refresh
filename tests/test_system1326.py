"""System paths are synthetic. Only a temporary file is opened on the host."""
from types import SimpleNamespace
import tempfile, threading, unittest
from pathlib import Path
from unittest.mock import patch, Mock
from test_v100 import m
import test_1132 as previous


class Routing(unittest.TestCase):
    def setUp(self):
        self.root=m.SYSTEM_DRIVE_PREFIX
        self.policy=dict(system=True,root=self.root,relative='',guid='vol\\',
                         method='replace',filters=dict(safe=False,exclude='',excluded_groups=['registry','updates']))

    def test_table(self):
        for folder in ('Windows','Program Files','Program Files (x86)','ProgramData',
                       'Config.Msi','PerfLogs',r'Users\Jane\AppData','WindowsApps','MSOCache'):
            p=self.root+folder
            for name in (p,p.upper()+r'\file.tmp',m.to_win32_path(p)+r'\file.bin'):
                with self.subTest(path=name):
                    self.assertTrue(m.route_move12('hybrid',1,name))
                    self.assertTrue(m.blocked_area(m.system_area(name),'replace'))
                    self.assertFalse(m.blocked_area(m.system_area(name),'hybrid'))
        for p in ('Games','Windows.old','Bootcamp','Users\\Jane\\Documents','Recovery2'):
            self.assertFalse(m.route_move12('hybrid',1,self.root+p))
            self.assertTrue(m.route_move12('hybrid',2,self.root+p))
        self.assertFalse(m.route_move12('hybrid',1,r'Z:\Games\sample.pak'))

    def test_boot_and_recovery(self):
        for method in ('replace','hybrid','move','safe'):
            for folder in ('EFI','Boot','bootmgr','Recovery'):
                area=m.system_area(self.root+folder)
                self.assertTrue(m.route_move12('hybrid',1,self.root+folder))
                self.assertEqual(m.blocked_area(area,method),not (method=='safe' and folder=='Recovery'))

    def test_alias_and_queue(self):
        policy=dict(self.policy,root='z:\\',relative='windows')
        path=r'Z:\Sub\..\file.dll'
        self.assertTrue(m.route_move12('hybrid',1,path,policy))
        for apply in (True,False):
            run=SimpleNamespace(cfg=dict(write_policy=policy,apply=apply),opt=self.policy['filters'],data={})
            self.assertFalse(m.XRun.before_file(run,path,1024))
            self.assertEqual(run.data['protected_paths'],1)

    def test_handle_policy(self):
        with patch.object(m,'kernel32') as kernel:
            for name,method,replace in [('vol\\Windows\\a','hybrid',True),('vol\\Boot\\BCD','safe',False),
                           ('vol\\Windows\\SoftwareDistribution\\a','move',False),('other\\game.pak','replace',True),
                           ('vol\\Recovery\\Winre.wim','move',False),('', 'replace',True)]:
                def final(h,b,size,flags):
                    self.assertEqual(flags,1)
                    b.value=name
                    return len(name)
                kernel.GetFinalPathNameByHandleW.side_effect=final
                with self.assertRaises(m.MoveSafetyStop):
                    m.check_write_location(1,dict(self.policy,method=method),replace)
            name='vol\\Games\\texture.pak'
            m.check_write_location(1,self.policy,True)
            name='vol\\Program Files\\game.pak'
            m.check_write_location(1,dict(self.policy,method='hybrid'),False)

    def test_real_handle_guid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sample.bin'
            p.write_bytes(b'local sample')
            info=m.resolve_volume_info(str(p))
            self.assertTrue(info['vol_guid'])
            with m.x_locked(str(p),m.x_fingerprint(p.stat())) as h:
                policy=dict(self.policy,guid=info['vol_guid'],system=False)
                m.check_write_location(h,policy,True)
                with self.assertRaises(m.MoveSafetyStop):
                    m.check_write_location(h,dict(policy,guid='wrong'),False)

    def test_fragmentation_guard_before_first_ioctl(self):
        ctx=SimpleNamespace(prefer_contiguous=True,max_chunk_clusters=512,find_free_run=Mock(return_value=(900,1)))
        with patch.object(m,'get_file_extents',return_value=[(0,512,0)]),patch.object(m,'kernel32') as k:
            with self.assertRaises(m.ImmovableFileError):
                m.move_file_via_ntfs('synthetic',ctx,threading.Event(),threading.Event(),locked_handle=1)
            k.DeviceIoControl.assert_not_called()


class DirectTarget(unittest.TestCase):
    setUp=previous.Audit1132.setUp
    worker=previous.Audit1132.worker
    prepare=previous.Audit1132.prepare
    def test_direct_and_alias(self):
        self.prepare()
        for final,method in [(r'C:\Windows','replace'),(r'C:\Recovery','hybrid'),(r'C:\EFI','move')]:
            previous.m.resolve_volume_info.return_value['final_path']=final
            result=self.api.start_job(dict(target='C:\\',method=method,include_system=True,
                                           full_refresh=True,apply=True,max_write_gb=5))
            self.assertFalse(result['ok'])
            self.assertIn('Protected path',result['error'])
            self.assertFalse(self.api._running)
