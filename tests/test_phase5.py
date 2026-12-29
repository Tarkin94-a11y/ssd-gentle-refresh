"""Synthetic policy inputs only. No disk or device access."""
import unittest
from unittest.mock import Mock

from test_v100 import m


class SharedPolicy(unittest.TestCase):
    def test_api_components_do_not_shadow_each_other(self):
        seen = set()
        for component in m.RefreshBackendAPI.__bases__:
            names = {k for k in vars(component) if not k.startswith('__')}
            self.assertFalse(seen.intersection(names))
            seen.update(names)
        self.assertTrue({'start_job', 'run_trim', 'lab_recover', 'windows_check',
                         'poll_state', 'minimize_to_tray'} <= seen)

    def test_safe_cannot_disable_guards(self):
        raw = dict(method='safe', thermal_max_c=95, auto_trim=True, full_refresh=True,
                   verify_move_sha=False, thermal_guard=False, smart_guard=False)
        options = dict(m.X_DEFAULTS, auto=True)
        self.assertEqual(m.configure_method(raw, options, '', True, 'en'), 'safe')
        self.assertEqual((raw['method'], raw['thermal_max_c']), ('move', 70))
        for key in ('verify_move_sha', 'thermal_guard', 'skip_onedrive', 'verify_clusters'):
            self.assertTrue(raw[key])
        self.assertFalse(raw['auto_trim'] or raw['full_refresh'])
        self.assertTrue(options['smart_guard'])
        self.assertEqual(options['excluded_groups'], list(m.EXCLUSION_GROUPS))

    def test_diagnostics_only(self):
        for method in ('replace', 'hybrid', 'move', 'safe'):
            with self.subTest(method=method), self.assertRaises(ValueError):
                m.configure_method(dict(method=method, apply=True),
                                   dict(m.X_DEFAULTS, diagnostic=True), '', True, 'en')

    def test_system_alias_and_filters(self):
        options = dict(m.X_DEFAULTS, excluded_groups=[])
        volume = dict(final_path=m.SYSTEM_DRIVE_PREFIX+'Windows', vol_guid='VOL')
        raw = dict(method='replace', apply=True, system_groups_reviewed=True)
        args = ('Z:\\', volume, dict(system=True), raw, options, '', 'en')
        with self.assertRaises(ValueError):
            m.target_policy(*args)
        raw['method'] = 'hybrid'
        policy = m.target_policy(*args)
        options['excluded_groups'].clear()
        self.assertEqual(set(policy['filters']['excluded_groups']), {'registry', 'updates'})
        actual = m.policy_path(r'Z:\file.dat', policy)
        self.assertTrue(m.protected_location(actual, policy, replacing=True))
        self.assertFalse(m.protected_location(actual, policy))

    def test_queue_requires_matching_volume_and_file(self):
        candidate = dict(size=3, mtime_ns=4, identity=['1', '2', '3', '4'])
        volume = dict(vol_guid='disk')
        m.validate_queue(volume, dict(disk='DISK'), [(0, candidate)], 'en')
        with self.assertRaises(ValueError):
            m.validate_queue(volume, dict(disk='OTHER'), [(0, candidate)], 'en')
        with self.assertRaises(ValueError):
            m.validate_queue(volume, dict(disk='DISK'), [(0, dict(candidate, size=5))], 'en')

    def test_missing_telemetry_and_fault_are_distinct(self):
        for sample, fault in [({}, False), (dict(temp_c=float('nan')), False),
                              (dict(media_errors=1), True)]:
            alarm = Mock()
            with self.assertRaises(m.MoveSafetyStop):
                m.guard_sample(sample, 'en', writing=False, required=True, on_unsafe=alarm)
            alarm.assert_called_once_with(sample)
            self.assertEqual(m.telemetry_fault(sample), fault)

    def test_wear_limits_apply_even_without_optional_guard(self):
        for health, confirmed, allowed in [(9, True, False), (10, False, False),
                                            (29, True, True), (30, False, True)]:
            sample = dict(temp_c=40, health_pct=health)
            m.guard_sample(sample, 'en', writing=False, required=True)
            with self.subTest(health=health):
                if allowed:
                    m.guard_sample(sample, 'en', writing=True, required=False, confirmed=confirmed)
                else:
                    with self.assertRaises(m.MoveSafetyStop):
                        m.guard_sample(sample, 'en', writing=True, required=False, confirmed=confirmed)

    def test_critical_warning_blocks_every_write(self):
        for required in (True, False):
            with self.assertRaises(m.MoveSafetyStop):
                m.guard_sample(dict(temp_c=40, health_pct=100, crit_warning=1),
                               'en', writing=True, required=required, confirmed=True)
