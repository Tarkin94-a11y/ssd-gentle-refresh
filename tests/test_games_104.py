"""Folder filtering, guard and queue scope. Only generated files in a temporary directory."""
import os
from pathlib import Path
import runpy
import tempfile
import threading
import unittest
from unittest.mock import patch

m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']

class GameSelection(unittest.TestCase):
    def setUp(self):
        self.base=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.folders=[self.base/name for name in ('One','Two','OneMore')]
        for p in self.folders:
            p.mkdir()
            (p/'data.pak').write_bytes(b'game')
            (p/'notes.txt').write_bytes(b'other')
        self.info=dict(vol_guid='disk',drive_type=3,phys_nums=[2])
        self.volume=self.enterContext(patch.object(m,'resolve_volume_info',return_value=self.info))
        self.roots=[str(p) for p in self.folders[:2]]
        self.cfg=dict(m.game_selection(self.roots),game_archives=True,game_check=False)

    def test_only_selected_trees(self):
        opts=dict(m.x_options({}),**self.cfg)
        rows=list(m.iter_eligible_files(str(self.base),1,True,False,False,{},threading.Event(),
                                        threading.Event(),selected_roots=self.roots))
        self.assertEqual(len(rows),4)
        self.assertEqual({m.display_path(r[0]) for r in rows if not m.x_excluded(r[0],opts)},
                         {str(p/'data.pak') for p in self.folders[:2]})
        self.assertTrue(m.x_excluded(str(self.folders[2]/'data.pak'),opts))

    def test_nested_and_duplicate(self):
        selected=m.game_selection(self.roots+[self.roots[0],str(self.base)])
        self.assertEqual(selected['game_roots'],[str(self.base)])

    def test_one_volume(self):
        self.volume.side_effect=[self.info,dict(self.info,vol_guid='other')]
        self.assertRaises(ValueError,m.game_selection,self.roots)

    def test_missing_and_empty(self):
        for paths in ([],[str(self.base/'missing')],['C:relative']):
            self.assertRaises(ValueError,m.game_selection,paths)

    def test_mismatch(self):
        self.assertRaises(ValueError,m.game_options,self.cfg,self.roots[0])

    def test_guard_mandatory_on_refresh(self):
        with patch.object(m,'game_guard',return_value=False) as guard:
            m.game_options(self.cfg,str(self.base))
            guard.assert_not_called()
            self.assertRaises(ValueError,m.game_options,self.cfg,str(self.base),True)
            guard.assert_called_once_with(self.roots)

    def test_all_process_paths(self):
        with patch('subprocess.run') as proc:
            proc.return_value.stdout=(self.roots[1]+'\\game.exe\r\n').encode()
            self.assertFalse(m.game_guard(self.roots))

    def test_groups_and_v4(self):
        for part,key in [('Mods','game_mods'),('Saved','game_saves'),('Config','game_saves')]:
            path=str(self.folders[0]/part/'a.pak')
            opts=dict(m.x_options({}),**self.cfg)
            self.assertTrue(m.x_excluded(path,opts))
            opts[key]=False
            self.assertFalse(m.x_excluded(path,opts))
            opts['safe']=True
            self.assertTrue(m.x_excluded(path,opts))

if __name__=='__main__':unittest.main()
