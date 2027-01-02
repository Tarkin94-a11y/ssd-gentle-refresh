"""Run without a desktop, administrator token or user data."""
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch
from test_v100 import m


class Event:
    def __iadd__(self, handler):
        self.handler = handler
        return self


class Browser:
    def __init__(self, *args):
        self.webview = NS(NavigationStarting=Event(), CoreWebView2InitializationCompleted=Event(), Dispose=Mock())


class WebViewStartup(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, LOCALAPPDATA=str(self.root)))
        self.enterContext(patch.object(tempfile,'gettempdir',return_value=str(self.root)))
        self.p = m.WebViewProfiles(False,'cs')
        self.addCleanup(self.p.cleanup)
        self.wv = NS(WebViewException=ValueError, start=Mock())

    def test_isolation(self):
        other = m.WebViewProfiles(True,'en')
        self.addCleanup(other.cleanup)
        first = Path(self.p.next_path())
        second = Path(other.next_path())
        self.assertIn('_admin_',second.name)
        self.assertIn('_user_',first.name)
        self.assertEqual(first.parent,self.root/'SSDGentleRefresh'/'WebView2')
        for folder in (first, second):
            self.assertEqual(list(folder.iterdir()), [folder/'EBWebView'])
            self.assertFalse(list((folder/'EBWebView').iterdir()))
        self.p.cleanup()
        self.assertTrue(second.is_dir())
        self.assertFalse(first.exists())

    def test_unavailable_parent(self):
        (self.root/'SSDGentleRefresh').touch()
        self.assertEqual(Path(self.p.next_path()).parent,self.root)
        self.assertIsNone(self.p.next_path())

    def test_nested_directory_denied(self):
        original = Path.mkdir
        def deny_first(path, *args, **kwargs):
            if path.name == 'EBWebView' and len(self.p.created) == 1:
                raise PermissionError('nested profile inaccessible')
            return original(path, *args, **kwargs)
        with patch.object(Path, 'mkdir', deny_first):
            result = Path(self.p.next_path())
        self.assertEqual(result.parent, self.root)
        self.assertTrue((result/'EBWebView').is_dir())
        self.assertIn('nested profile inaccessible', self.p.errors[0])

    def test_write_readback(self):
        with patch.object(Path,'read_bytes',return_value=b'wrong'):
            with self.assertRaisesRegex(RuntimeError,'WebView2'):
                self.p.start(self.wv)
        self.assertEqual(len(self.p.errors),2)
        self.wv.start.assert_not_called()

    def test_start_denied(self):
        self.wv.start.side_effect=[PermissionError('denied'),None]
        self.p.start(self.wv)
        self.assertEqual([Path(c.kwargs['storage_path']) for c in self.wv.start.call_args_list],self.p.created)
        self.assertEqual(len(self.p.created),2)

    def test_both_fail(self):
        self.wv.start.side_effect=PermissionError('denied')
        with self.assertRaisesRegex(RuntimeError,'nepodařilo'):
            self.p.start(self.wv)
        self.assertEqual(self.wv.start.call_count,2)

    def test_async_failure_rebinds_navigation_and_stops(self):
        browser=Browser()
        form=NS(browser=browser,webview=browser.webview,IsDisposed=False,Disposing=False,Controls=Mock(),Close=Mock())
        win=NS(native=form,events=NS(before_show=Event()))
        self.p.next_path()
        self.p.defer=lambda form, callback:callback()
        m.protect_webview(win,'<p>test</p>',self.p)
        win.events.before_show.handler()
        old=form.webview
        failure=NS(IsSuccess=False,InitializationException=NS(HResult=-2147024891))
        old.CoreWebView2InitializationCompleted.handler(old,failure)
        old.Dispose.assert_called_once()
        self.assertIsNot(old,form.webview)
        event=NS(Uri='https://example.invalid/',Cancel=False)
        form.webview.NavigationStarting.handler(None,event)
        self.assertTrue(event.Cancel)
        self.p.completed(old,failure)
        self.p.completed(form.webview,NS(IsSuccess=True))
        form.Close.assert_not_called()
        form.webview.CoreWebView2InitializationCompleted.handler(form.webview,failure)
        self.assertTrue(self.p.failed)
        self.assertIn('0x80070005',self.p.message())
        form.Close.assert_called_once()
        self.assertEqual(len(self.p.created),2)

    def test_plain_ui(self):
        for marker in ('holiday13','holidayStage','fireworks131','sgr_festive13','garland13'):
            self.assertNotIn(marker,m.HTML_UI)
        self.assertNotIn('btnTheme',m.HTML_UI)
