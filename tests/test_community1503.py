import json
import os
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from test_v100 import m


class Release153(unittest.TestCase):
    def test_strict_community_destinations(self):
        with patch.object(os, 'startfile') as start:
            for key in ['https://example.com', [], None, '../issues']:
                self.assertFalse(m.DesktopAPI.open_community(None,key)['ok'])
            start.assert_not_called()
            self.assertTrue(m.DesktopAPI.open_community(None,'refresh')['ok'])
            start.assert_called_once_with('https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/3')
            start.side_effect=OSError()
            self.assertFalse(m.DesktopAPI.open_community(None,'faq')['ok'])

    def test_process_names_only(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(subprocess,'run',return_value=SimpleNamespace(stdout=b'game|\r\n')):
            self.assertFalse(m.game_guard(folder))

    def test_verified_slow_and_unrelated_records(self):
        a=dict(path=r'D:\Games\Demo\a.bin',size=4096,mtime_ns=100,engine='ntfs_move',
               pre_sha='a'*64,identity=[1,2,4096,100],status='pending_verify',sha_status='locked_verify',disk='D1')
        b=dict(a,status='refreshed',sha_verified=True,sha_status='ok',sha256=a['pre_sha'],after_avg=200)
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'log'
            for changes,counts in [({},(0,0)),({'after_avg':1500},(0,1)),({'disk':'D2'},(1,0)),
                                  ({'sha256':'b'*64,'after_avg':1500},(1,0)),({'identity':[]},(1,0))]:
                p.write_text(json.dumps(a)+'\n'+json.dumps(dict(b,**changes)),'utf8')
                pending={}
                done=m.load_done_log(str(p),1000,False,pending=pending,require_sha=True)
                self.assertEqual((len(pending),len(done)),counts)

    def test_survey(self):
        row=dict(stamp=1,cells=[None]*m.MAP_N,last_seen=[0]*m.MAP_N,limit=1)
        self.assertTrue(m.valid_survey153(row))
        for bad in [{},dict(row,cells=['bad']*m.MAP_N),dict(row,limit=float('inf'))]:
            self.assertFalse(m.valid_survey153(bad))

    def database(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory=sqlite3.Row
        db.executescript("create table due(id integer primary key,path,done,data);create table files(run,status,path,avg,after,size,extra,lim)")
        db.execute("insert into files values('r','refreshed','a',1,2,4096,'{}',500)")
        return db

    def test_mismatch_beats_manual(self):
        db=self.database()
        db.execute("insert into due values(1,'a',1,?)",(json.dumps(dict(origin='r',manual12=True,post12=[[1,4096,0,1.0]])),))
        db.execute("insert into due values(2,'a',-2,?)",(json.dumps(dict(origin='r',days=7)),))
        self.assertEqual(m.effectiveness12(db,'r')['mismatch'],1)
        self.assertEqual(m.recheck_maps12(db,'r')['a'],[])

    def test_invalid_allocations_and_gain(self):
        db=self.database()
        for data,speed in [({'allocation':{'checked':2}},2),({'verified12':True},1e307)]:
            db.execute('update files set extra=?,after=?',(json.dumps(data),speed))
            self.assertIsNone(m.effectiveness12(db,'r')['gain'])
