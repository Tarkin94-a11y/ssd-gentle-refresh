from native_inventory import manifest
import unittest

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.items = [dict(type='file', name='a.dll', hashes=[dict(alg='SHA-256', content='abc')])]

    def test_match(self):
        self.assertEqual(manifest({'a.dll':'abc'}, self.items), {'a.dll':'abc'})

    def test_mismatch(self):
        for entries in ({}, {'a.dll':'xyz'}, {'a.dll':'abc','extra.PYD':'x'}):
            with self.assertRaises(ValueError):
                manifest(entries, self.items)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            manifest({'a.dll':'abc'}, self.items*2)
if __name__ == '__main__':
    unittest.main()
