"""9.19.11 regressions. All relocation requests are simulated."""
import ctypes,runpy,unittest,threading
from unittest.mock import patch,Mock
from pathlib import Path
s=runpy.run_path(str(Path(__file__).with_name('test_v4.py')))
m=s['m']
volume=m.VolumeMoveContext
move=m.move_file_via_ntfs

class Regression(unittest.TestCase):
    setUp=s['Safe'].setUp
    worker=s['Safe'].worker
    prepare=s['Safe'].prepare
    apply=s['Safe'].apply
    def test_missing(self):
        self.prepare()
        with patch.object(m,'x_smart',return_value={}):
            self.worker(**self.cfg,apply=False)
        self.assertIn('SMART',self.api._status)
        with m.closing(m.x_db(self.api)) as db:
            self.assertFalse(db.execute('select * from v4hold').fetchall())
    def test_loss_midrun(self):
        self.prepare()
        m.query_drive_telemetry.return_value={'health_pct':99}
        self.apply()
        self.move.assert_not_called()
        with m.closing(m.x_db(self.api)) as db:
            self.assertFalse(db.execute('select * from v4hold').fetchall())
    def test_existing_missing(self):
        with m.closing(m.x_db(self.api)) as db:
            m.v4_hold(db,'D',dict(temp_c=None,health_pct=100),'SMART / temperature')
            self.assertIsNone(m.active_hold(db,'D'))
    def test_recorded_fault(self):
        with m.closing(m.x_db(self.api)) as db:
            for d in (dict(media_errors=2),dict(health_pct=15),dict(crit_warning=1),dict(pct_used=100)):
                m.v4_hold(db,'D',d,'SMART / temperature')
                self.assertIsNotNone(m.active_hold(db,'D'))
    def test_preserve_media_alarm(self):
        self.prepare()
        with m.closing(m.x_db(self.api)) as db:
            m.v4_hold(db,'C:\\',{},'CRC')
            with patch.object(m,'x_smart',return_value={}):
                self.worker(**self.cfg,apply=False)
            self.assertEqual(m.active_hold(db,'C:\\')['reason'],'CRC')
    def test_lock(self):
        self.prepare()
        self.scan.side_effect=ctypes.WinError(32)
        self.apply()
        self.assertEqual(self.api._stats['still_locked'],2)
        self.assertEqual(self.api._stats['errors'],0)
        self.assertEqual(len(self.api._last_dry_candidates),2)
    def test_lock_no_retry(self):
        self.prepare()
        self.cfg.update(retry_locked=False)
        self.scan.side_effect=ctypes.WinError(33)
        self.apply()
        self.assertEqual(self.api._stats['still_locked'],2)
        self.assertEqual(self.api._stats['errors'],0)
        self.assertEqual(self.api._stats['retry_queued'],0)
    def plan(self,prefer,collide=False):
        c=object.__new__(volume)
        c.win_start_lcn=0
        c.cluster_size=4096
        c.win_clusters=c.total_clusters=256
        c.cursor_lcn=0
        c.max_chunk_clusters=16
        c.win_data=bytearray(b'\0'*2+b'\xff'*6+b'\0'*8+b'\xff'*16)
        c.prefer_contiguous=prefer
        c.h_vol=3
        c.invalidate_and_skip=Mock()
        if collide:c.find_free_run=Mock(side_effect=[(80,8),(96,16),(112,8)])
        self.k.DeviceIoControl.side_effect=([False]+[True]*10) if collide else None
        self.k.DeviceIoControl.return_value=True
        a=dict(size=32*4096,previous=[],done=[],verify=False)
        with patch.object(m,'get_file_extents',return_value=[(0,32,192)]),patch.object(m.ctypes,'get_last_error',return_value=87):
            move('test',c,threading.Event(),threading.Event(),locked_handle=5,audit=a,budget_bytes=32*4096)
        return a['done']
    def test_plan_contiguous(self):
        self.assertEqual(self.plan(True),[(0,16,64),(16,16,80)])
    def test_plan_disabled(self):
        self.assertEqual(self.plan(False),[(0,16,0),(16,16,64)])
    def test_collision(self):
        chunks=self.plan(True,True)
        self.assertEqual(sum(r[1] for r in chunks),32)
        self.assertNotEqual(chunks[0][2],64)

if __name__=='__main__':unittest.main(verbosity=2)
