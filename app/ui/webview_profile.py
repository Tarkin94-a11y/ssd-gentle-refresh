"""WebView2 startup for the pinned pywebview WinForms backend."""
import os
import shutil
import stat
import tempfile
import time
from pathlib import Path
import ctypes
from ctypes import wintypes as wt
import uuid
from app.core.locks import _SECURITY_ATTRIBUTES
from app.core.windows import advapi32, kernel32


def _webview_user_sid():
    """TokenUser identifies the account even when the default owner is Administrators."""
    query = advapi32.GetTokenInformation
    query.argtypes = [wt.HANDLE, wt.DWORD, wt.LPVOID, wt.DWORD, ctypes.POINTER(wt.DWORD)]
    query.restype = wt.BOOL
    convert = advapi32.ConvertSidToStringSidW
    convert.argtypes = [wt.LPVOID, ctypes.POINTER(wt.LPWSTR)]
    convert.restype = wt.BOOL
    token = wt.HANDLE(-4)  # GetCurrentProcessToken pseudo-handle, Windows 10+
    size = wt.DWORD()
    ctypes.set_last_error(0)
    query(token, 1, None, 0, ctypes.byref(size))
    if ctypes.get_last_error() != 122 or not size.value:
        raise ctypes.WinError(ctypes.get_last_error())
    buf = ctypes.create_string_buffer(size.value)
    ctypes.set_last_error(0)
    if not query(token, 1, buf, size.value, ctypes.byref(size)):
        raise ctypes.WinError(ctypes.get_last_error())
    sid = wt.LPWSTR()
    ctypes.set_last_error(0)
    if not convert(wt.LPVOID.from_buffer(buf), ctypes.byref(sid)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return sid.value
    finally:
        kernel32.LocalFree(ctypes.cast(sid, wt.HLOCAL))


def _webview_mkdir(path):
    # mkdtemp uses 0700. On Windows this can grant OWNER RIGHTS to the
    # Administrators group while the browser runs with the filtered user token.
    if os.name != 'nt':
        path.mkdir(mode=0o700)
        return
    create = kernel32.CreateDirectoryW
    create.argtypes = [wt.LPCWSTR, ctypes.POINTER(_SECURITY_ATTRIBUTES)]
    create.restype = wt.BOOL
    acl = 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;' + _webview_user_sid() + ')'
    descriptor = wt.LPVOID()
    ctypes.set_last_error(0)
    if not advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            acl, 1, ctypes.byref(descriptor), None):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        attrs = _SECURITY_ATTRIBUTES(ctypes.sizeof(_SECURITY_ATTRIBUTES), descriptor, False)
        ctypes.set_last_error(0)
        if not create(str(path), ctypes.byref(attrs)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        kernel32.LocalFree(descriptor)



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
                        try:
                            _webview_mkdir(parent)
                        except FileExistsError:
                            if not parent.is_dir():
                                raise
                        if getattr(parent.lstat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            raise OSError('Redirected profile directory')
                else:
                    parent = Path(tempfile.gettempdir())
                folder = parent / f'SSDGentleRefresh_WebView2_{self.role}_{uuid.uuid4().hex}'
                _webview_mkdir(folder)
                self.created.append(folder)
                self.active = str(folder)
                # EdgeChrome appends EBWebView to its storage path.
                data = folder / 'EBWebView'
                data.mkdir()
                check = data / 'write-test'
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
