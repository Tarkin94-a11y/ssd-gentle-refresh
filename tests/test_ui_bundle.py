"""Verify the offline UI bundle independently of the Windows desktop."""
import ast
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from ui_bundle import UI, catalogs, render_ui


class BundleTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.ui = Path(folder.name)
        for sub in ('js', 'css', 'translations'):
            (self.ui / sub).mkdir()
        self.put('index.html', '<style>\n/* @include css/test.css */\n</style>\n'
                 '<p>{{hello}}</p>\n<script>\n/* @translations */\n/* @include js/test.js */\n</script>')
        self.put('js/test.js', "t('hello');")
        self.put('css/test.css', 'p { color: red }')
        for lang in ('cs','en'):
            self.put(f'translations/{lang}.json', '{"hello":"Test {name}"}')
            self.put(f'translations/help.{lang}.html', '<p>Help</p>')

    def put(self, name, text):
        (self.ui / name).write_text(text, encoding='utf8')

    def test_portable_source_matches_ui(self):
        path = ROOT / 'src/ssd_gentle_refresh_v15.0.1_webview.py'
        tree = ast.parse(path.read_bytes())
        data = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                    and getattr(n.targets[0],'id',None)=='HTML_UI')
        self.assertEqual(render_ui(),data)
        self.assertNotIn('/* @include',data)
        self.assertNotRegex(data, r'(?i)<(?:script\s+[^>]*src=|link\s+[^>]*stylesheet)')
        self.assertEqual(catalogs(UI)['cs'].keys(),catalogs(UI)['en'].keys())

    def test_duplicate_key(self):
        self.put('translations/en.json','{"hello":"a","hello":"b"}')
        with self.assertRaisesRegex(ValueError,'Duplicate translation'):
            render_ui(self.ui)

    def test_missing_key(self):
        self.put('translations/en.json','{}')
        with self.assertRaisesRegex(ValueError,'Missing translations'):
            render_ui(self.ui)

    def test_placeholder_mismatch(self):
        self.put('translations/en.json','{"hello":"Test {path}"}')
        with self.assertRaisesRegex(ValueError,'placeholders'):
            render_ui(self.ui)

    def test_unknown_reference(self):
        self.put('js/test.js',"t('missing');")
        with self.assertRaisesRegex(ValueError,'Unknown translation'):
            render_ui(self.ui)

    def test_unlisted_file(self):
        self.put('js/unlisted.js','')
        with self.assertRaisesRegex(ValueError,'includes'):
            render_ui(self.ui)

    def test_repeated_include(self):
        page = (self.ui/'index.html').read_text('utf8')
        self.put('index.html',page.replace('</script>','/* @include js/test.js */\n</script>'))
        with self.assertRaisesRegex(ValueError,'repeated'):
            render_ui(self.ui)

    def test_language_content_cannot_terminate_script(self):
        self.put('translations/cs.json',json.dumps({'hello':'</script><b>{name}</b>'}))
        page=render_ui(self.ui)
        self.assertEqual(page.count('</script>'),1)
        self.assertIn('&lt;/script&gt;',page)
