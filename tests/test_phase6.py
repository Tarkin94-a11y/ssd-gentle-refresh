"""Worker boundaries with synthetic candidates and no disk operations."""
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, MagicMock, patch

from test_v100 import m


class WorkerBoundaries(unittest.TestCase):
    def setUp(self):
        api = SimpleNamespace(_stop_event=threading.Event(), _pause_event=threading.Event())
        job = self.job = m.RefreshRun(api, {})
        job.lang = 'en'
        job.target_path = 'D:\\'
        job.skip_onedrive = job.retrying = job.strict_move = False
        job.pending = {}
        job.retry_items = []
        job.stats = {}
        job.unreadable_dirs = []
        job.apply_mode = job.use_dry_queue = True
        job.dry_run_order = [2, 0, 1]
        job.dry_snapshot = [{'size': 1}, {'size': 2}, {'size': 3}]
        job.update_progress = Mock()
        job.emit = Mock()
        job.from_queue = Mock(return_value=True)
        job.apply_file = Mock(return_value=False)

    def test_skip_then_write_limit_ends_pass(self):
        job = self.job
        job.from_queue.side_effect = [False, True]
        job.apply_file.return_value = True
        job.process_items()
        self.assertEqual(job.from_queue.call_count, 2)
        self.assertEqual(job.current_file.item_idx, 0)
        job.apply_file.assert_called_once_with()

    def test_retry_uses_fresh_file_state(self):
        job = self.job
        job.move_mode = True
        job.stats['retry_queued'] = 0
        job.dry_run_order = [2]
        job.dry_snapshot = job.dry_snapshot[:1]
        attempts = []

        def candidate():
            file = job.current_file
            attempts.append(file)
            if not job.retrying:
                file.clean_path = 'D:\\synthetic'
                file.identity.append('old')
                file.move_spans = [(1, 2)]
                file.file_csv_written = file.move_started = True
                self.assertTrue(job.defer_locked(SimpleNamespace(winerror=32)))
                return False
            self.assertEqual(file.identity, [])
            self.assertIsNone(file.move_spans)
            self.assertFalse(file.file_csv_written or file.move_started)
            return True

        job.from_queue.side_effect = candidate
        job.process_items()
        self.assertEqual([f.item_idx for f in attempts], [2, 2])
        self.assertIsNot(attempts[0], attempts[1])
        job.apply_file.assert_called_once_with()

    def test_stop_precedes_file_processing(self):
        job = self.job
        job.api._stop_event.set()
        with self.assertRaises(m.StopRequested):
            job.process_items()
        job.from_queue.assert_not_called()
        job.apply_file.assert_not_called()
        self.assertFalse(job.scan_completed_ok)

    def test_read_only_cannot_enter_write_stage(self):
        job = self.job
        job.use_dry_queue = job.apply_mode = False
        job.include_system = job.allow_hardlinks = False
        job.min_size_bytes = 1
        job.from_scan = Mock(return_value=True)  # Simulate a bad routing decision.
        with patch.object(m, 'iter_eligible_files', return_value=[('sample', 1)]):
            with self.assertRaises(m.MoveSafetyStop):
                job.process_items()
        job.from_scan.assert_called_once_with()
        job.apply_file.assert_not_called()

    def test_cleanup_order_after_stop_and_faults(self):
        for error in (m.StopRequested(), m.MoveSafetyStop('hold'), OSError('test')):
            with self.subTest(error=type(error)):
                job = m.RefreshRun(self.job.api, {})
                job.lang = 'en'
                job.block_size = 4096
                job.stats = {'errors': 0}
                events = []
                job.prepare = Mock()
                job.start_session = Mock()
                job.process_items = Mock(side_effect=error)
                job.summarize = job.emit = Mock()
                job.finalize = lambda: events.append('finalize')
                job.finish_trim = lambda: events.append('trim check')
                buffer = MagicMock()
                buffer.__exit__.side_effect = lambda *args: events.append('release')
                with patch.object(m, 'AlignedBuffer', return_value=buffer):
                    job.execute()
                self.assertEqual(events, ['release', 'finalize', 'trim check'])
                self.assertIsNone(job.buf)
                if isinstance(error, m.StopRequested):
                    self.assertTrue(job.stopped_by_user)
                elif isinstance(error, m.MoveSafetyStop):
                    self.assertEqual(job.stats['errors'], 1)
                else:
                    self.assertIsNone(job.launch_auto_trim_drive)

    def test_api_does_not_expose_internal_stages(self):
        for name in ('from_queue', 'from_scan', 'apply_file', 'execute_ntfs_move', 'finish_trim'):
            self.assertFalse(hasattr(m.RefreshBackendAPI, name))
            self.assertTrue(callable(getattr(m.RefreshRun, name)))
