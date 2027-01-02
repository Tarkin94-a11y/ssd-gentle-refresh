"""Synthetic ISO reads. No real writes or large files required."""
import unittest
import threading
from types import SimpleNamespace as NS
from unittest.mock import Mock
from unittest.mock import patch
import test_v100 as base

m = base.m
MiB = 2**20


class IsoScan(unittest.TestCase):
    worker = base.Audit.worker
    setup20 = base.LabWorker.setup20

    def setUp(self):
        base.Audit.setUp(self)
        self.k.CreateFileW.return_value = 5

    def measure(self, slow, *, retest=200, name='test.ISO', selective=False,
                avg_only=False, block=16, size=8192, repeat=False):
        self.st.st_size = size * MiB
        self.files.return_value = [('C:\\test\\' + name, size * MiB, 1, 0, 0, 1)]
        speeds = [200 if i in slow else 5000 for i in range(size // block)]
        self.avg = len(speeds) / sum(1 / v for v in speeds)
        self.p5 = m.compute_p5(speeds)
        def scan(*args, **kwargs):
            m._X.run.blocks = [(i * block * MiB, block * MiB, v) for i, v in enumerate(speeds)]
            return self.avg, self.p5, 0, size * MiB, None
        self.scan.side_effect = scan
        cfg = self.setup20(selective=selective, repeat_blocks=repeat)
        if selective:
            cfg.update(method='move', verify_move_sha=True)
        with patch.object(m, 'confirm_slow_zone', return_value=200) as self.check:
            if isinstance(retest, int):
                self.check.return_value = retest
            else:
                self.check.side_effect = retest
            self.worker(**cfg, apply=False, full_refresh=False, block_mb=block,
                        avg_only=avg_only, no_jitter=False)
        self.assertFalse(self.replace.called or self.move.called)
        return self.api._last_dry_candidates

    def test_local_only(self):
        items = self.measure(range(300, 308))
        self.assertGreater(self.avg, 1000)
        self.assertEqual(self.p5, 5000)
        self.assertEqual(len(items), 1, self.api._status)
        self.assertEqual(items[0]['trigger'], 'ISO')
        self.assertEqual(items[0]['ranges'], [])
        self.assertEqual(items[0]['size'], 8192 * MiB)
        self.assertEqual([c.args[1] for c in self.check.call_args_list],
                         [i * 16 * MiB for i in range(300, 308)])

    def test_100_gib_image_with_three_gib_dip(self):
        items = self.measure(range(3000, 3192), size=100 * 1024)
        self.assertAlmostEqual(self.avg, 5000 / 1.72)
        self.assertEqual(self.p5, 5000)
        self.assertEqual(self.check.call_count, 192)
        self.assertEqual(items[0]['trigger'], 'ISO')

    def test_changed_during_retest(self):
        def changed(*args, **kwargs):
            self.st.st_ino += 1
            return 100
        self.assertFalse(self.measure(range(8), retest=changed))
        self.assertEqual(self.api._stats['modified_skipped'], 1)

    def test_selective(self):
        items = self.measure(range(0, 10), selective=True, retest=[600]+[250]*8+[900])
        self.assertEqual(items[0]['ranges'], [[16 * MiB, 144 * MiB]])

    def test_split_on_recheck(self):
        self.assertFalse(self.measure(range(8), retest=[200]*4+[600]+[200]*3))
        self.assertEqual(self.check.call_count, 8)

    def test_scattered(self):
        self.assertFalse(self.measure(range(0, 16, 2)))
        self.check.assert_not_called()

    def test_no_single_block(self):
        self.assertFalse(self.measure([0], block=256, size=32768))
        self.check.assert_not_called()

    def test_avg_only(self):
        self.assertFalse(self.measure(range(8), avg_only=True))
        self.check.assert_not_called()

    def test_other_file(self):
        self.assertFalse(self.measure(range(8), name='other.pak'))
        self.check.assert_not_called()

    def test_retest_error(self):
        self.assertFalse(self.measure(range(8), retest=OSError('read failed')))
        self.assertEqual(self.api._stats['errors'], 1)

    def test_repeat(self):
        self.assertFalse(self.measure(range(8), repeat=True, retest=[200, 800]*8))
        self.assertEqual(self.check.call_count, 16)

    def test_smart_guard_without_cooling(self):
        worker=m.WorkerThermal()
        worker.session=NS(strict=False,opt={'smart_guard':True})
        worker.apply_mode=worker.thermal_guard=False
        worker.target_drive_letter='D:'
        worker.stats={}
        worker.lang='en'
        worker.cfg={}
        with patch.object(m,'v4_peak'), patch.object(m,'v4_alarm'):
            with self.assertRaises(m.MoveSafetyStop):
                worker.check_thermal_guard('test.ISO', force_now=True,
                    sample={'temp_c':35,'health_pct':95,'crit_warning':1})

    def test_guard_each_attempt(self):
        with patch.object(m.WorkerThermal,'check_thermal_guard') as guard:
            self.measure(range(8),repeat=True,retest=250)
        paths=[c.args[0] for c in guard.call_args_list if c.args and str(c.args[0]).endswith('.ISO')]
        self.assertGreaterEqual(len(paths),16)
        self.assertEqual(set(paths),{r'C:\test\test.ISO'})

    def test_stop_and_pause_before_repeat(self):
        stop=threading.Event()
        pause=threading.Event()
        guard=Mock()
        run=NS(api=NS(_stop_event=stop,_pause_event=pause),guard12=guard,
               blocks=[(0,MiB,1)],opt={'repeat_blocks':True})
        def slow(*a,**kw):
            pause.set()
            return 1
        with patch.object(m,'confirm_slow_zone',side_effect=slow) as read, \
             patch.object(stop,'wait',return_value=True) as wait:
            with self.assertRaises(m.StopRequested):
                m.x_verified_ranges(run,'test',None,MiB,600)
            wait.assert_called_once()
            read.assert_called_once()
            guard.assert_called_once()


    def test_guard_stops_before_repeat(self):
        run=NS(api=NS(_stop_event=threading.Event(),_pause_event=threading.Event()),
               guard12=Mock(side_effect=[None,m.StopRequested()]),
               blocks=[(0,MiB,1)],opt={'repeat_blocks':True})
        with patch.object(m,'confirm_slow_zone',return_value=1) as read:
            with self.assertRaises(m.StopRequested):
                m.x_verified_ranges(run,'test',None,MiB,600)
            read.assert_called_once()

    def test_retest_progress(self):
        run=NS(api=NS(_stop_event=threading.Event(),_pause_event=threading.Event()),
               guard12=Mock(), retest_progress=Mock(),
               blocks=[(0,MiB,1),(MiB,MiB,1)],opt={})
        with patch.object(m,'confirm_slow_zone',return_value=1):
            m.x_verified_ranges(run,'test',None,MiB,600)
        self.assertEqual([c.kwargs['cur_file_pct'] for c in run.retest_progress.call_args_list],[50,100])
        self.assertEqual(run.guard12.call_count,2)

    def test_game_filter(self):
        options = dict(m.x_options({}), game_root=r'D:\games', game_archives=True)
        self.assertFalse(m.x_excluded(r'D:\games\disk.ISO', options))
        self.assertTrue(m.x_excluded(r'D:\elsewhere\disk.iso', options))
        self.assertTrue(m.x_excluded(r'D:\games\disk.iso.part', options))
