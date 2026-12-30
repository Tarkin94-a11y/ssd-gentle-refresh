"""Regression tests for Issue #9: analytics, diagnostics, and read-only scan hardening."""
import json
import math
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
import test_v100 as base

m = base.m


class AnalyticsDiagnosticsHardening1502(unittest.TestCase):
    def test_get_history_handles_bad_utf8_and_non_finite_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'log.jsonl'
            p.write_bytes(b'\xff\xfe{"ok":1}\n{"bad":NaN}\n{"good":42}\n')
            api = object.__new__(m.RefreshBackendAPI)
            api._log_path = str(p)
            res = api.get_history(10)
            self.assertTrue(res['ok'])
            self.assertEqual(res['total'], 1)
            self.assertEqual(res['rows'][0], {'good': 42})

    def test_budget_and_wizard_hardening(self):
        items = [dict(path='C:\\a', size=8192, avg=100.0, enabled=True,
                      ranges=[(4096, 8192), (0, 4096), (2048, 6144), (-1, 10)],
                      metrics=dict(threshold=500.0, cluster12=4096))]
        plan = m.budget_plan(items, 1024 * 1024, 'gain', True)
        self.assertEqual(len(plan['rows']), 1)
        self.assertEqual(plan['rows'][0]['cost'], 8192)
        self.assertEqual(m.explain_run({}, [dict(count=5, avg=None)] * 6), ['unknown'])
        wiz_items = [dict(path='C:\\a', size=8192, avg=100.0, p5=50.0,
                          ranges=[(0, 4096), (2048, 6144)], metrics=dict(threshold=500.0, cluster12=0))]
        wiz = m.wizard_summary(wiz_items, True, 1)
        self.assertEqual(wiz['selection']['cost'], 6144)

    def test_retention_overflow_and_effectiveness_guards(self):
        db = sqlite3.connect(':memory:')
        db.row_factory = sqlite3.Row
        try:
            db.execute('CREATE TABLE due(id INTEGER PRIMARY KEY, disk TEXT, path TEXT, due INTEGER, boot TEXT, done INTEGER, data TEXT)')
            db.execute('CREATE TABLE files(id INTEGER PRIMARY KEY, run TEXT, disk TEXT, path TEXT, size REAL, mtime TEXT, avg REAL, p5 REAL, score REAL, lim REAL, after REAL, status TEXT, extra TEXT)')
            db.execute('CREATE TABLE runs(id TEXT PRIMARY KEY, disk TEXT, mode TEXT, data TEXT)')
            db.execute("INSERT INTO due VALUES(1,'D','p',0,'',1,?)",
                       (json.dumps(dict(before=100, after=200, measured=180, created=1, checked=10**400, block=16)),))
            invalid = set()
            self.assertEqual(m.retention_summary(db, 'D', invalid), [])
            self.assertIn(('due', 1), invalid)
            db.execute("INSERT INTO due VALUES(2,'D','p',0,'',1,?)",
                       (json.dumps(dict(origin='r1', days=None, manual12=1)),))
            db.execute("INSERT INTO files VALUES(1,'r1','D','p',1e308,'1',1e-308,1,0,100,1e-308,'refreshed',?)",
                       (json.dumps(dict(verified12=True)),))
            eff = m.effectiveness12(db, 'r1')
            self.assertEqual(eff['paired'], 0)
            self.assertIsNone(eff['gain'])
        finally:
            db.close()

    def test_age_summary_skips_zero_and_non_finite(self):
        rows = [
            dict(ts=1000000, mtime=0, avg=1e-308, size=1e308, lim=500, p5=10),
            dict(ts=1000000, mtime=0, avg=500, size=0, lim=500, p5=10),
            dict(ts=1000000, mtime=0, avg=500, size=1000, lim=600, p5=200),
        ]
        res = m.age_summary(rows)
        total = sum(b['count'] for b in res)
        self.assertEqual(total, 1)

    def test_survey_history_skips_corrupt_json_and_lab_trend_safe(self):
        with tempfile.TemporaryDirectory() as d:
            api = object.__new__(m.RefreshBackendAPI)
            api._data_dir = d
            api._db_path = str(Path(d) / 'sgr20.sqlite')
            api._lock = threading.RLock()
            api._opt20 = dict(m.X_DEFAULTS)
            info = dict(disk=0, guid='G', base=0, length=4096, sector=512, total=4096, vol_serial=1, layout_id='L')
            m.survey_snapshot(api, dict(info, stamp=1, status='OK'))
            db = m.x_db(api)
            try:
                db.execute('INSERT INTO surveys VALUES(?,?,?,?)', (m.survey_key(info), 2, 2, '{bad'))
                db.execute("INSERT INTO files(run,disk,path,ts,size,mtime,avg,p5,score,lim,after,status,extra) VALUES('r','D','C:\\a',1,100,'1',50,20,1,100,60,'scan','{bad')")
                fid = db.execute('SELECT last_insert_rowid()').fetchone()[0]
                db.commit()
            finally:
                db.close()
            self.assertEqual(len(m.survey_history(api, info)), 1)
            trend = api.lab_trend(fid)
            self.assertEqual(len(trend), 1)
            self.assertIsNone(trend[0]['block'])

    def test_report_html_partial_allocation_and_bad_ts(self):
        db = sqlite3.connect(':memory:')
        db.row_factory = sqlite3.Row
        try:
            db.execute('CREATE TABLE runs(id TEXT PRIMARY KEY, ts REAL, disk TEXT, target TEXT, mode TEXT, data TEXT)')
            db.execute('CREATE TABLE files(id INTEGER PRIMARY KEY, run TEXT, disk TEXT, path TEXT, ts REAL, size REAL, mtime TEXT, avg REAL, p5 REAL, score REAL, lim REAL, after REAL, status TEXT, extra TEXT)')
            db.execute('CREATE TABLE due(id INTEGER PRIMARY KEY, disk TEXT, path TEXT, due INTEGER, boot TEXT, done INTEGER, data TEXT)')
            data = dict(status='OK', before={}, after={}, delta={}, stats=dict(move_mode='move'))
            db.execute("INSERT INTO runs VALUES('r1',1e20,'D','C:\\','APPLY',?)", (json.dumps(data),))
            db.execute("INSERT INTO files VALUES(1,'r1','D','C:\\a',1,4096,'1',10,5,1,50,20,'refreshed',?)",
                       (json.dumps(dict(allocation=dict(before=2), sha='abc')),))
            html = m.x_report_html(db, 'r1', 'en')
            self.assertIn('C:\\a', html)
            self.assertIn('abc', html)
        finally:
            db.close()

    def test_xload_force_bypasses_throttle(self):
        load = m.XLoad(None)
        load.q = type('Q', (), {'value': 1})()
        load.at = math.inf
        load.last = {'busy': 99}
        load.c = {}
        load.p = type('P', (), {'PdhCollectQueryData': lambda self, q: 0})()
        self.assertEqual(load.sample(), {'busy': 99})
        self.assertEqual(load.sample(force=True), {})

    def test_wide_worker_keeps_diag_files_and_marks_cloud_dir(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'cloud'
            p.mkdir()
            fake_stat = type('S', (), {'st_file_attributes': m.FILE_ATTRIBUTE_OFFLINE})()
            with patch.object(m.os, 'lstat', return_value=fake_stat):
                rows = list(m.wide_tree(str(p), lambda _: None, set()))
            self.assertEqual(rows[0][2], 'cloud_dir')


if __name__ == '__main__':
    unittest.main()
