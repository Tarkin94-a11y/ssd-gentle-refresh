"""WebView2 startup for the pinned pywebview WinForms backend."""
import os
import shutil
import stat
import tempfile
import time
from pathlib import Path


class WebViewProfiles:
    def __init__(self, admin, lang):
        self.role = 'admin' if admin else 'user'
        self.lang = lang
        self.created = []
        self.errors = []
        self.active = None
        self.failed = False
        self.attached = False
        self.locations = iter(('LOCALAPPDATA', 'TEMP'))

    def record(self, error):
        code = getattr(error, 'HResult', None)
        detail = (str(error).strip() or type(error).__name__).splitlines()[0][:250]
        if code is not None:
            detail = f'0x{code & 0xffffffff:08X} {detail}'
        self.errors.append(f'{self.active}: {detail}')

    def next_path(self):
        for location in self.locations:
            self.active = location
            try:
                if location == 'LOCALAPPDATA':
                    base = os.environ.get(location)
                    if not base or not os.path.isabs(base):
                        raise OSError('LOCALAPPDATA unavailable')
                    parent = Path(base)
                    for name in ('SSDGentleRefresh', 'WebView2'):
                        parent /= name
                        parent.mkdir(exist_ok=True, mode=0o700)
                        if getattr(parent.lstat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            raise OSError('Redirected profile directory')
                else:
                    parent = Path(tempfile.gettempdir())
                folder = Path(tempfile.mkdtemp(prefix=f'SSDGentleRefresh_WebView2_{self.role}_', dir=parent))
                self.created.append(folder)
                self.active = str(folder)
                check = folder / 'write-test'
                with check.open('xb') as stream:
                    stream.write(b'SGR')
                if check.read_bytes() != b'SGR':
                    raise OSError('Profile read-back failed')
                check.unlink()
                return str(folder)
            except OSError as exc:
                self.record(exc)
        return None

    def message(self):
        text = ('WebView2 se nepodařilo spustit. Zkontroluj volné místo a oprávnění k zápisu do uvedených složek. '
                'Pokud chyba trvá, ověř instalaci WebView2 Runtime.' if self.lang == 'cs' else
                'WebView2 could not start. Check free space and write access to the folders below. '
                'If this persists, check the WebView2 Runtime installation.')
        return text + ' (' + self.role + ')\n\n' + '\n'.join(self.errors)

    def cleanup(self):
        for folder in self.created:
            for delay in (0, .1, .3, .6):
                try:
                    if delay:
                        time.sleep(delay)
                    shutil.rmtree(folder)
                    break
                except FileNotFoundError:
                    break
                except OSError:
                    continue

    def start(self, webview):
        path = self.next_path()
        while path:
            try:
                webview.start(gui='edgechromium', storage_path=path, private_mode=False)
                return
            except (OSError, webview.WebViewException) as exc:
                # Only retry synchronous storage setup before the WinForms loop.
                if self.attached:
                    raise
                self.record(exc)
                path = self.next_path()
        raise RuntimeError(self.message())

    @staticmethod
    def defer(form, callback):
        from System import Action
        form.BeginInvoke(Action(callback))

    def attach(self, window, guard):
        self.attached = True
        self.window = window
        self.guard = guard
        self.form = window.native
        self.form.webview.CoreWebView2InitializationCompleted += self.completed

    def completed(self, sender, args):
        form = self.form
        if args.IsSuccess or self.failed or sender != form.webview or form.IsDisposed or form.Disposing:
            return
        self.record(args.InitializationException)
        # Do not dispose a control from inside its own event dispatch.
        try:
            self.defer(form, lambda: self.replace(sender))
        except Exception as exc:
            self.record(exc)
            self.failed = True
            if not form.IsDisposed and not form.Disposing:
                form.Close()

    def replace(self, old):
        form = self.form
        if form.IsDisposed or form.Disposing or self.failed or old != form.webview:
            return
        try:
            path = self.next_path()
            if path:
                # The pinned EdgeChrome owns the bridge, event handlers and initial HTML.
                # Recreate only that control, preserving the existing form/API.
                form.Controls.Remove(old)
                old.Dispose()
                form.browser = type(form.browser)(form, self.window, path)
                form.webview = form.browser.webview
                form.webview.NavigationStarting += self.guard
                form.webview.CoreWebView2InitializationCompleted += self.completed
                return
        except Exception as exc:
            self.record(exc)
        self.failed = True
        form.Close()
