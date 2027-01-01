"""Exercise a real WebView2 control replacement with an injected first failure."""
import sys
import os
import tempfile
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import webview
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.main import protect_webview
from app.ui.webview_profile import WebViewProfiles

class RetryProbe(WebViewProfiles):
    def completed(self, sender, args):
        if len(self.created)==1:
            args=SimpleNamespace(IsSuccess=False, InitializationException=PermissionError('simulated denial'))
        elif args.IsSuccess:
            self.retry_ready = True
        super().completed(sender,args)

def run():
    doc='<html><body>retry-test</body></html>'
    win=webview.create_window('SGR WebView2 startup test',html=doc,hidden=True)
    profiles=RetryProbe(False,'en')
    profiles.retry_ready=False
    protect_webview(win,doc,profiles)
    success=threading.Event()
    def verify():
        try:
            if win.events.loaded.wait(15) and profiles.retry_ready and len(profiles.created)==2:
                if win.evaluate_js('document.body.innerText')=='retry-test':
                    success.set()
        finally:
            win.destroy()
    def start_thread():
        threading.Thread(target=verify,daemon=True).start()
    win.events.shown += start_thread
    with tempfile.TemporaryDirectory() as root, patch.dict(os.environ,LOCALAPPDATA=root):
        try:
            profiles.start(webview)
            assert success.is_set() and not profiles.failed, profiles.message()
            print('WebView2 replacement OK')
        finally:
            profiles.cleanup()

if __name__=='__main__':
    run()
