"""Local layout persistence with no disk operations outside a temporary folder."""
from pathlib import Path
import runpy
import tempfile
import threading
import unittest


m = runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']


class Layout(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        api = self.api = object.__new__(m.RefreshBackendAPI)
        api._lock = threading.Lock()
        api._config_path = str(Path(folder.name) / 'config.json')
        api._config_data = api._load_config_file()

    def test_roundtrip(self):
        api = self.api
        api._config_data['last']['threshold'] = '2350'
        api.save_layout(['measure', 'groups', 'extra', 'foreign'])
        loaded = api._load_config_file()
        self.assertEqual(loaded['last']['threshold'], '2350')
        self.assertEqual(loaded['layout11'], dict(open=['measure','extra','groups']))

    def test_all_closed(self):
        self.api.save_layout([])
        self.assertEqual(self.api._load_config_file()['layout11']['open'], [])

    def test_invalid(self):
        self.assertFalse(self.api.save_layout({}))
        self.assertNotIn('layout11', self.api._load_config_file())


if __name__ == '__main__':
    unittest.main()
