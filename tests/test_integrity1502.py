"""Regression tests for Issue #8: integrity holds and sparse extent handling."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
import test_v100 as base

m = base.m


class IntegrityHolds1502(unittest.TestCase):
    def test_load_done_log_preserves_sha_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'log.jsonl'
            base_rec = dict(path='C:\\a.bin', size=4096, mtime_ns=100, engine='ntfs_move',
                            pre_sha='a' * 64, identity=[1, 2, 4096, 100])
            rows = [
                dict(base_rec, status='sha_mismatch', sha_status='sha_mismatch'),
                dict(base_rec, status='pending_verify', sha_status='locked_verify'),
                dict(base_rec, status='refreshed', sha_verified=False, sha_status='failed', after_avg=5000.0),
            ]
            p.write_text('\n'.join(json.dumps(r) for r in rows), 'utf8')
            pending = {}
            done = m.load_done_log(str(p), 1000.0, False, pending=pending, require_sha=True)
            self.assertEqual(done, set())
            self.assertEqual(len(pending), 1)
            only = next(iter(pending.values()))
            self.assertEqual(only['status'], 'sha_mismatch')

    def test_recheck_maps12_keeps_integrity_hold(self):
        db = sqlite3.connect(':memory:')
        try:
            db.execute('CREATE TABLE due(id INTEGER PRIMARY KEY, disk TEXT, path TEXT, due INTEGER, boot TEXT, done INTEGER, data TEXT)')
            db.execute("INSERT INTO due VALUES(1,'V','C:\\a',0,'',-2,?)", (json.dumps({'origin': 'r1', 'manual12': 1}),))
            db.execute("INSERT INTO due VALUES(2,'V','C:\\a',0,'',1,?)", (json.dumps({'origin': 'r1', 'manual12': 1, 'post12': [[1, 4096, 0, 1.0]]}),))
            db.execute("INSERT INTO due VALUES(3,'V','C:\\bad',0,'',1,'{corrupt')", ())
            self.assertEqual(m.recheck_maps12(db, 'r1'), {'C:\\a': []})
        finally:
            db.close()

    def test_region_details_skips_sparse_holes(self):
        self.assertEqual(
            m.region_details([(0, 16384, 50.0)], [(0, 4, -1), (4, 0, 10), (-1, 2, 20)], 4096, 1024 * 1024, 500.0),
            [],
        )
        res = m.region_details([(0, 8192, 50.0)], [(0, 1, -1), (1, 1, 10)], 4096, 1024 * 1024, 500.0)
        self.assertTrue(res)
        self.assertGreater(res[0][0], 0)


if __name__ == '__main__':
    unittest.main()
