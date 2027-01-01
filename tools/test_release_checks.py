"""Negative checks use disposable files. Never launch a modified executable."""
import hashlib
import os
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import release_checks as checks


class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.version = checks.source_version()
        self.name = f'SSDGentleRefresh_v{self.version}.exe'
        self.exe = self.root / self.name
        self.exe.write_bytes(b'fixture')
        self.sha = hashlib.sha256(b'fixture').hexdigest()
        self.sidecar = self.exe.with_suffix('.exe.sha256')
        self.sidecar.write_text(f'{self.sha}  {self.name}\n', encoding='ascii')
        self.app = dict(type='application', name='SSD Gentle Refresh', version=self.version,
                        hashes=[{'alg': 'SHA-256', 'content': self.sha}])
        self.save_bom()

    def save_bom(self):
        data = {'metadata': {'component': self.app}}
        (self.root / 'SBOM.cdx.json').write_text(json.dumps(data), encoding='utf8')

    def test_valid(self):
        self.assertEqual(checks.check_digests(self.exe, self.version), self.sha)

    def test_modified_binary(self):
        self.exe.write_bytes(b'Fixture')
        with self.assertRaisesRegex(ValueError, 'Checksum'):
            checks.check_digests(self.exe, self.version)

    def test_empty_or_missing(self):
        self.exe.write_bytes(b'')
        with self.assertRaisesRegex(ValueError, 'Missing or empty'):
            checks.check_digests(self.exe, self.version)
        self.exe.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing or empty'):
            checks.check_digests(self.exe, self.version)

    def test_wrong_name(self):
        self.sidecar.write_text(f'{self.sha}  wrong.exe\n', encoding='ascii')
        with self.assertRaisesRegex(ValueError, 'filename'):
            checks.check_digests(self.exe, self.version)

    def test_bom_digest(self):
        self.app['hashes'][0]['content'] = '0' * 64
        self.save_bom()
        with self.assertRaisesRegex(ValueError, 'SBOM digest'):
            checks.check_digests(self.exe, self.version)

    def test_bom_version(self):
        self.app['version'] = '0.0.0'
        self.save_bom()
        with self.assertRaisesRegex(ValueError, 'SBOM application'):
            checks.check_digests(self.exe, self.version)

    def test_tag(self):
        checks.check_tag(self.version, 'refs/heads/main')
        checks.check_tag(self.version, 'refs/tags/v' + self.version)
        with self.assertRaisesRegex(ValueError, 'does not match'):
            checks.check_tag(self.version, 'refs/tags/v0.0.0')

    def test_stale_header(self):
        original = Path.read_text

        def read(path, *args, **kwargs):
            data = original(path, *args, **kwargs)
            if path.name == 'index.html':
                return data.replace('>v' + self.version + '</span>', '>v0.0.0</span>')
            return data

        with patch.object(Path, 'read_text', read), self.assertRaisesRegex(ValueError, 'header'):
            checks.check_source(self.version)

    def test_wrong_windows_version(self):
        exe = Path(os.environ.get('SGR_TEST_DIST', checks.ROOT / 'dist')) / self.name
        with self.assertRaisesRegex(ValueError, 'Wrong binary FileVersion'):
            checks.check_metadata(exe, '0.0.0')


if __name__ == '__main__':
    unittest.main()
