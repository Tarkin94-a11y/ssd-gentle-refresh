"""Regression tests for Issue #11: NVMe SMART log02 break, serial preservation, and game_guard."""
import ctypes
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import test_v100 as base

m = base.m


class TelemetryAndGames1502(unittest.TestCase):
    def test_nvme_log02_continues_when_pct_used_missing(self):
        short_log = bytearray(32)
        struct.pack_into('<H', short_log, 1, 315)  # 42 C, no pct_used
        full_log = bytearray(512)
        full_log[0] = 0
        struct.pack_into('<H', full_log, 1, 315)
        full_log[5] = 7
        calls = []

        def fake_ioctl(h, code, inbuf, inlen, outbuf, outlen, retp, ov):
            pid = inbuf._obj.PropertyId if hasattr(inbuf, '_obj') else struct.unpack_from('<I', inbuf.raw, 0)[0]
            calls.append(pid)
            payload = bytes(short_log) if len(calls) == 1 else bytes(full_log)
            hdr = struct.pack('<IIIIIIIIII', 3, 2, 0x02, 0, 40, len(payload), 0, 0, 0, 0)
            blob = hdr + payload
            ctypes.memmove(outbuf, struct.pack('<II', 0, 0) + blob, 8 + len(blob))
            retp._obj.value = 8 + len(blob)
            return 1

        info = dict(temp_c=None, sensors_c=[], temp_source=None, pct_used=None, health_pct=None,
                    crit_warning=None, avail_spare=None, avail_spare_thresh=None, tb_read=None,
                    tb_written=None, power_on_hours=None, power_cycles=None, unsafe_shutdowns=None,
                    media_errors=None, error_log_entries=None)
        with patch.object(m.kernel32, 'DeviceIoControl', side_effect=fake_ioctl):
            m._query_nvme_smart_log02(1, info)
        self.assertGreaterEqual(len(calls), 2)
        self.assertEqual(info['temp_c'], 42)
        self.assertEqual(info['pct_used'], 7)
        self.assertEqual(info['health_pct'], 93)

    def test_ioctl_props_preserves_existing_serial(self):
        dev_desc = bytearray(64)
        struct.pack_into('<I', dev_desc, 24, 0)  # SerialNumberOffset == 0
        struct.pack_into('<I', dev_desc, 28, 17)  # NVMe bus type

        def fake_ioctl(h, code, inbuf, inlen, outbuf, outlen, retp, ov):
            pid = inbuf._obj.PropertyId if hasattr(inbuf, '_obj') else struct.unpack_from('<I', inbuf.raw, 0)[0]
            if pid == 0:
                ctypes.memmove(outbuf, bytes(dev_desc), len(dev_desc))
                retp._obj.value = len(dev_desc)
                return 1
            return 0

        info = dict(model='', bus_type='', serial='EXISTING-SERIAL-123', sector_fmt='', trim=None,
                    incurs_seek_penalty=None, alignment_offset=None, temp_c=None, pct_used=None,
                    warn_temp_c=None, crit_temp_c=None, max_temp_c=None, health_pct=None,
                    sensors_c=[], temp_source=None)
        with patch.object(m.kernel32, 'DeviceIoControl', side_effect=fake_ioctl):
            m._query_ioctl_props(1, info)
        self.assertEqual(info['serial'], 'EXISTING-SERIAL-123')

    def test_game_guard_elevated_launcher_and_trailing_slash(self):
        with patch.object(subprocess, 'run', return_value=NS(stdout=b'Steam|\r\nexplorer|C:\\Windows\\explorer.exe\r\n')):
            self.assertFalse(m.game_guard(r'D:\Games\Demo'))
        with tempfile.TemporaryDirectory() as d:
            steamapps = Path(d) / 'steamapps'
            game_dir = steamapps / 'common' / 'Demo'
            dl_dir = steamapps / 'downloading'
            dl_dir.mkdir(parents=True)
            game_dir.mkdir(parents=True)
            with patch.object(subprocess, 'run', return_value=NS(stdout=b'explorer|C:\\Windows\\explorer.exe\r\n')):
                self.assertTrue(m.game_guard(str(game_dir) + '\\'))
                (dl_dir / 'patch.tmp').write_bytes(b'x')
                self.assertFalse(m.game_guard(str(game_dir) + '\\'))


if __name__ == '__main__':
    unittest.main()
