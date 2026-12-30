"""Run the packaged update probe with a Windows normal-user token on admin CI hosts."""
from ctypes import (Structure, WinDLL, WinError, byref, c_void_p, create_unicode_buffer,
                    get_last_error, sizeof)
from ctypes.wintypes import BOOL, DWORD, HANDLE, LPWSTR, WORD
from pathlib import Path
import subprocess
import sys
import tempfile
import os
import msvcrt


class StartupInfo(Structure):
    _fields_ = ([('cb', DWORD), ('reserved', LPWSTR), ('desktop', LPWSTR), ('title', LPWSTR)]
                + [(key, DWORD) for key in ('x', 'y', 'width', 'height', 'cols', 'rows', 'fill', 'flags')]
                + [('show', WORD), ('size', WORD), ('data', c_void_p),
                   ('stdin', HANDLE), ('stdout', HANDLE), ('stderr', HANDLE)])


class ProcessInfo(Structure):
    _fields_ = [('process', HANDLE), ('thread', HANDLE), ('pid', DWORD), ('tid', DWORD)]


def api(dll, name, result, *args):
    fn = getattr(dll, name)
    fn.argtypes = args
    fn.restype = result
    return fn


def checked(ok):
    if not ok:
        raise WinError(get_last_error())


def verify_startup(exe):
    from app.core.windows import is_admin
    if not is_admin():
        from check_package import check_preview
        return check_preview(exe)

    print('Administrator detected. Running startup check with a restricted normal-user token.')
    adv = WinDLL('advapi32', use_last_error=True)
    kernel = WinDLL('kernel32', use_last_error=True)
    ptr = c_void_p
    level = HANDLE()
    token = HANDLE()
    info = ProcessInfo()
    startup = StartupInfo()
    startup.cb = sizeof(startup)
    close = api(kernel, 'CloseHandle', BOOL, HANDLE)
    try:
        # SAFER_SCOPEID_USER, SAFER_LEVELID_NORMALUSER, SAFER_LEVEL_OPEN
        checked(api(adv, 'SaferCreateLevel', BOOL, DWORD, DWORD, DWORD, ptr, ptr)(
            2, 0x20000, 1, byref(level), None))
        checked(api(adv, 'SaferComputeTokenFromLevel', BOOL, HANDLE, HANDLE, ptr, DWORD, ptr)(
            level, None, byref(token), 0, None))
        # Keep the report handle open across the privilege boundary. Admin-created
        # temporary directories can be inaccessible to a restricted child.
        with tempfile.TemporaryFile() as log, open(os.devnull, 'rb') as null:
            startup.flags = subprocess.STARTF_USESTDHANDLES
            startup.stdout = startup.stderr = msvcrt.get_osfhandle(log.fileno())
            startup.stdin = msvcrt.get_osfhandle(null.fileno())
            os.set_handle_inheritable(startup.stdout, True)
            os.set_handle_inheritable(startup.stdin, True)
            cmd = subprocess.list2cmdline([sys.executable, '-u', str(Path(__file__).resolve()),
                                           str(exe)])
            launch = api(adv, 'CreateProcessAsUserW', BOOL, HANDLE, LPWSTR, LPWSTR, ptr,
                         ptr, BOOL, DWORD, ptr, LPWSTR, ptr, ptr)
            checked(launch(token, sys.executable, create_unicode_buffer(cmd), None, None,
                           True, subprocess.CREATE_NO_WINDOW, None, None,
                           byref(startup), byref(info)))
            wait = api(kernel, 'WaitForSingleObject', DWORD, HANDLE, DWORD)
            if wait(info.process, 130000) != 0:
                api(kernel, 'TerminateProcess', BOOL, HANDLE, DWORD)(info.process, 1)
                wait(info.process, 5000)
                raise RuntimeError('Restricted startup probe timed out or wait failed')
            code = DWORD()
            checked(api(kernel, 'GetExitCodeProcess', BOOL, HANDLE, ptr)(info.process, byref(code)))
            log.seek(0)
            message = log.read().decode('utf8', errors='replace').strip()
            if code.value != 0 or not message.endswith('PROBE_OK'):
                raise RuntimeError(f'Restricted startup probe exited with {code.value}: {message}')
            print('Normal-user token, embedded UI, modules and startup verified')
    finally:
        for handle in (info.thread, info.process, token):
            if handle:
                close(handle)
        if level:
            api(adv, 'SaferCloseLevel', BOOL, HANDLE)(level)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from app.core.windows import is_admin
    if is_admin():
        raise PermissionError('Startup probe must not run as administrator')
    from check_package import check_preview
    with tempfile.TemporaryDirectory(dir=os.environ['LOCALAPPDATA']) as private:
        os.environ['TEMP'] = os.environ['TMP'] = tempfile.tempdir = private
        check_preview(Path(sys.argv[1]))
    print('PROBE_OK')
