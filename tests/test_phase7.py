"""Method boundaries. All writes and device access are mocked."""
import ctypes
import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

from test_v100 import m


class MethodBoundaries(unittest.TestCase):
    def setUp(self):
        self.file = NS(file_size=4097, attrs=0, win_path='test', clean_path='test',
                       mtime_ns=1, identity=[], prefer_move=False)
        self.run = NS(current_file=self.file, cfg={}, set_status=Mock(), lang='en',
                      api=Mock(), buf=None, block_size=4096, use_backup_semantics=False,
                      make_write_chunk_cb=Mock(), bytes_since_cooldown=0,
                      stats={'refreshed_bytes': 0, 'tbw_skipped': 0},
                      max_write_bytes=8192, vol_ctx=NS(cluster_size=4096),
                      emit=Mock(), move_candidate=Mock(return_value=True))

    def test_normalized_dispatch(self):
        for name, strategy in [('replace', m.V1Replace), ('hybrid', m.V2Hybrid),
                               ('move', m.V3Move), ('safe', m.V4System)]:
            cfg = dict(method=name, x20=dict(m.X_DEFAULTS))
            m.configure_method(cfg, cfg['x20'], '', True, 'en')
            self.assertIs(m.refresh_strategy(cfg), strategy)

    def test_reject_inconsistent_protected_jobs(self):
        for option in ('safe', 'selective'):
            for name in ('replace', 'hybrid'):
                with self.assertRaises(m.MoveSafetyStop):
                    m.refresh_strategy(dict(method=name, x20={option: True}))
        with self.assertRaises(m.MoveSafetyStop):
            m.refresh_strategy(dict(method='v6'))

    def test_move_only_methods_never_try_replace(self):
        self.run.use_dry_queue = self.run.verify_move_sha = self.run.thermal_guard = True
        self.run.session = NS(strict=True, opt={'safe': True})
        with patch.object(m, 'refresh_single_file_replace') as replace:
            for strategy in (m.V3Move, m.V4System):
                self.assertTrue(strategy.prefers_move(1, 'data'))
                self.assertTrue(strategy.apply(self.run, None))
            replace.assert_not_called()
        self.assertEqual(self.run.move_candidate.call_count, 2)

    def test_safe_cannot_write_after_guard_loss(self):
        self.run.session = NS(strict=True, opt={'safe': True})
        self.run.use_dry_queue = self.run.verify_move_sha = self.run.thermal_guard = True
        for name in ('use_dry_queue', 'verify_move_sha', 'thermal_guard'):
            with patch.object(self.run, name, False), self.assertRaises(m.MoveSafetyStop):
                m.V4System.apply(self.run, None)
        self.run.cfg['verify_clusters'] = False
        with self.assertRaises(m.MoveSafetyStop):
            m.V4System.apply(self.run, None)
        self.run.move_candidate.assert_not_called()

    def test_v1_never_falls_back(self):
        with patch.object(m, 'refresh_single_file_replace', side_effect=ctypes.WinError(32)):
            with self.assertRaises(OSError):
                m.V1Replace.apply(self.run, None)
        self.run.move_candidate.assert_not_called()

    def test_hybrid_rechecks_rounded_budget_after_partial_copy(self):
        def partial(*args, written_out, **kwargs):
            written_out[0] = 1
            raise m.InsufficientSpaceError('test')

        self.run.write_csv_row = Mock()
        self.file.cur_pt_id = 17
        self.file.cum_gib = self.file.size_mib = 0.1
        self.file.avg_mb = self.file.p5_mb = 100
        with patch.object(m, 'refresh_single_file_replace', side_effect=partial):
            self.assertFalse(m.V2Hybrid.apply(self.run, None))
        self.assertEqual(self.run.stats['refreshed_bytes'], 1)
        self.assertEqual(self.run.stats['tbw_skipped'], 1)
        self.assertEqual(self.run.write_csv_row.call_args.args[6], 'skipped_tbw')
        self.assertTrue(self.file.file_csv_written)
        self.assertEqual(self.run.bytes_since_cooldown, 1)
        self.assertTrue(self.run.emit.call_args.args[0].endswith('\n'))
        self.run.move_candidate.assert_not_called()

    def test_hybrid_volume_check_error_cannot_trigger_move(self):
        self.run.cfg['queue_volume'] = 'DISK'
        with patch.object(m, 'resolve_volume_info', side_effect=ctypes.WinError(5)), \
                patch.object(m, 'refresh_single_file_replace') as copy:
            with self.assertRaises(OSError):
                m.V2Hybrid.apply(self.run, None)
            copy.assert_not_called()
        self.run.move_candidate.assert_not_called()

    def test_hybrid_exact_budget_and_no_reverse_fallback(self):
        with patch.object(m, 'refresh_single_file_replace', side_effect=ctypes.WinError(32)) as replace:
            self.assertTrue(m.V2Hybrid.apply(self.run, None))
            self.file.prefer_move = True
            self.run.move_candidate.side_effect = ctypes.WinError(32)
            with self.assertRaises(OSError):
                m.V2Hybrid.apply(self.run, None)
            replace.assert_called_once()

    def test_hybrid_integrity_errors_do_not_switch_engines(self):
        for exc in (m.StopRequested(), m.ReplaceConflictError(), m.SourceModifiedError(),
                    m.MoveSafetyStop(), ctypes.WinError(23)):
            with patch.object(m, 'refresh_single_file_replace', side_effect=exc):
                with self.assertRaises(type(exc)):
                    m.V2Hybrid.apply(self.run, None)
        self.run.move_candidate.assert_not_called()
