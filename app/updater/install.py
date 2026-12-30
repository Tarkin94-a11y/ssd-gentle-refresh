import ctypes
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid
from app.backup.windows import _detach_group, _finish_group, _managed_child, _system_env132, system32_113
from app.core.locks import _atomic_write_json
from app.core.windows import VERSION, is_admin, kernel32
from app.updater.authenticode import SIGNERS12, verified_download, verify_saved_update
from app.updater.release import MAX_UPDATE, latest_release, release_version, update_directory

# Windows self-update. Only an explicitly initialized stable copy is replaceable.
from pathlib import Path
STABLE_EXE = 'SSDGentleRefresh.exe'
UPDATE_TAG = 'v' + VERSION.split()[0]


def _discard_stage132(exe,stage):
    try:
        if stage.resolve()!=stage or stage.parent!=exe.parent or not re.fullmatch(r'sgr20\.update-[a-f0-9]{32}',stage.name):return
        for name in ('Next.exe','Previous.exe','Restore.exe','ready'):
            (stage/name).unlink(missing_ok=True)
        for tmp in stage.glob('ready-*'):
            if re.fullmatch('ready-[0-9a-f]{32}',tmp.name):tmp.unlink(missing_ok=True)
        stage.rmdir()
    except OSError:pass

def _app_binary():
    if not getattr(sys, 'frozen', False) or os.name != 'nt':
        raise ValueError('EXE only / Pouze v EXE')
    if is_admin():
        raise PermissionError('Restart as a standard user / Spusť jako běžný uživatel')
    exe = Path(sys.executable)
    if exe.resolve() != exe or not exe.is_absolute() or exe.drive.startswith('\\') or kernel32.GetDriveTypeW(exe.anchor) not in (2,3) or not exe.is_file():
        raise ValueError('Local executable required / Vyžaduje místní EXE')
    return exe


def _binary_info(file):
    st = os.lstat(file)
    import stat
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or getattr(st, 'st_file_attributes', 0) & 0x400 or not 0 < st.st_size <= MAX_UPDATE:
        raise ValueError('Invalid executable / Neplatný soubor EXE')
    with open(file, 'rb') as f:
        return dict(size=st.st_size, sha256=hashlib.file_digest(f, 'sha256').hexdigest())


def _copy_binary(source, dest, info, *, verify_signer=True):
    verify_saved_update(source, info, verify_signer=verify_signer)
    # CopyFileW retains alternate streams including Zone.Identifier. Never overwrite.
    if not kernel32.CopyFileW(str(source), str(dest), True):
        raise ctypes.WinError(ctypes.get_last_error())
    verify_saved_update(dest, info, verify_signer=verify_signer)


def _cached_release(info):
    if not info.get('newer') or release_version(info['tag']) <= release_version(UPDATE_TAG):
        raise ValueError('Version')
    folder = Path(update_directory())
    file = folder / info['name']
    if not os.path.lexists(file):
        verified_download(info['tag'], str(folder), info['sha256'])
    verify_saved_update(file,info,verify_signer=bool(SIGNERS12))
    return file


def _spawn_app(exe, *args):
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT='1')
    spawn=_managed_child if args and args[0] in ('--sgr-probe','--sgr-restart') else subprocess.Popen
    return spawn([str(exe), *args], cwd=str(exe.parent), env=env,
                            close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW)


def _make_links(exe, desktop, menu):
    if not (desktop or menu):
        return
    # Paths are passed as data, never interpolated into PowerShell code.
    code = r"""
$ErrorActionPreference='Stop'
$ws=New-Object -ComObject WScript.Shell
foreach($name in @('Desktop','Programs')){
 if(($name -eq 'Desktop' -and $env:SGR_DESKTOP -ne '1') -or
    ($name -eq 'Programs' -and $env:SGR_MENU -ne '1')){continue}
 $dir=$ws.SpecialFolders.Item($name)
 if(-not $dir){throw 'Missing Windows special folder'}
 $file=Join-Path $dir 'SSD Gentle Refresh.lnk'
 if(Test-Path -LiteralPath $file){
  if((Get-Item -LiteralPath $file -Force).Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked shortcut'}
  $old=$ws.CreateShortcut($file)
  if([IO.Path]::GetFileName($old.TargetPath) -notmatch '^SSDGentleRefresh(_v[0-9.]+)?\.exe$'){throw 'Shortcut name in use'}
 }
 $tmp=Join-Path $dir ([guid]::NewGuid().ToString()+'.lnk')
 $link=$ws.CreateShortcut($tmp)
 $link.TargetPath=$env:SGR_EXE
 $link.WorkingDirectory=[IO.Path]::GetDirectoryName($env:SGR_EXE)
 $link.IconLocation=$env:SGR_EXE+',0'
 $link.Save()
 if(Test-Path -LiteralPath $file){[IO.File]::Replace($tmp,$file,[System.Management.Automation.Language.NullString]::Value)}
 else{[IO.File]::Move($tmp,$file)}
}
"""
    powershell = Path(system32_113())/'WindowsPowerShell/v1.0/powershell.exe'
    env = dict(_system_env132(), SGR_EXE=str(exe), SGR_DESKTOP=str(int(desktop)), SGR_MENU=str(int(menu)))
    result = subprocess.run([str(powershell), '-NoProfile', '-NonInteractive', '-Command', code],
                            env=env, capture_output=True, timeout=30, creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise OSError('Shortcut not saved. Check existing links. / Zkontroluj existující zástupce.')


def _stable_copy(source):
    target = source.with_name(STABLE_EXE)
    info = _binary_info(source)
    if not os.path.lexists(target):
        with tempfile.TemporaryDirectory(dir=source.parent) as temp:
            temp_exe = Path(temp)/STABLE_EXE
            _copy_binary(source, temp_exe, info, verify_signer=False)
            os.rename(temp_exe, target)
    if _binary_info(target) != info:
        raise FileExistsError('Different SSDGentleRefresh.exe exists / Ve složce už je jiná stálá verze')
    return target


def _swap_binary(source, target, old, new, timeout=25, *, verify_signer=True):
    deadline = time.monotonic() + timeout
    verify_saved_update(source, new,verify_signer=verify_signer)
    while True:
        try:
            if _binary_info(target) != old:
                raise ValueError('Target changed / Cíl se změnil')
            os.replace(source, target)
            return
        except OSError as exc:
            if not isinstance(exc,PermissionError) and getattr(exc,'winerror',None) not in (32,33):raise
            if time.monotonic() >= deadline:
                raise
            time.sleep(.35)


def _stage_update(exe, info, cached):
    if exe.name.lower() != STABLE_EXE.lower():
        raise ValueError('Use the stable copy / Spusť stálou kopii')
    token = uuid.uuid4().hex
    stage = exe.parent / ('sgr20.update-' + token)
    stage.mkdir()
    try:
        _copy_binary(exe, stage/'Previous.exe', _binary_info(exe),verify_signer=False)
        _copy_binary(cached, stage/'Next.exe', info)
        return stage
    except Exception:
        for name in ('Next.exe','Previous.exe'):
            (stage/name).unlink(missing_ok=True)
        stage.rmdir()
        raise


def _start_worker(exe, stage, info, restart, keep):
    worker = stage/'Previous.exe'
    verify_saved_update(worker, _binary_info(exe),verify_signer=False)
    verify_saved_update(stage/'Next.exe', info)
    _spawn_app(worker, '--sgr-apply', info['tag'], info['sha256'],
               'restart' if restart else 'probe', 'keep' if keep else 'discard')


def _launch_checked(exe, stage, tag, restart, timeout=90):
    mode = '--sgr-restart' if restart else '--sgr-probe'
    child = _spawn_app(exe, mode, stage.name)
    ready = stage/'ready'
    deadline = time.monotonic()+timeout
    def acknowledged():
        try:return ready.is_file() and ready.read_text('ascii')==tag
        except (OSError,UnicodeError):return False
    passed=False
    try:
        while time.monotonic() < deadline:
            if acknowledged():
                if restart:
                    time.sleep(1)
                    if child.poll() is None:
                        _detach_group(child)
                        passed=True
                    return passed
                try:passed=child.wait(timeout=min(20,max(0,deadline-time.monotonic())))==0
                except subprocess.TimeoutExpired:return False
                return passed
            if child.poll() is not None:
                passed=not restart and child.returncode==0 and acknowledged()
                return passed
            time.sleep(.2)
        return False
    finally:
        # Terminate probes always, and terminate unconfirmed restarts before rollback.
        if not (restart and passed):
            try:_finish_group(child)
            except OSError:
                if passed:raise

def _replace_and_test(exe, stage, info, restart):
    backup = stage/'Previous.exe'
    old = _binary_info(backup)
    _swap_binary(stage/'Next.exe', exe, old, info)
    try:
        verify_saved_update(exe, info)
        if not _launch_checked(exe, stage, info['tag'], restart):
            raise RuntimeError('WebView2 startup failed / Spuštění WebView2 selhalo')
    except Exception:
        restore = stage/'Restore.exe'
        _copy_binary(backup, restore, old,verify_signer=False)
        try:
            if os.path.lexists(exe):
                _swap_binary(restore, exe, dict(size=info['size'],sha256=info['sha256']), old,verify_signer=False)
            else:
                os.rename(restore,exe)  # No overwrite on Windows.
            verify_saved_update(exe, old,verify_signer=False)
        except Exception as exc:
            raise RuntimeError('Manual recovery required / Ruční obnova: '+str(backup)) from exc
        raise


def _update_worker(tag, digest, mode, retention):
    worker = _app_binary()
    stage = worker.parent
    if (worker.name != 'Previous.exe' or not re.fullmatch(r'sgr20\.update-[a-f0-9]{32}',stage.name)
            or mode not in ('restart','probe') or retention not in ('keep','discard')
            or not re.fullmatch(r'[0-9a-f]{64}',digest)):
        raise ValueError('Invalid update context')
    exe = stage.parent/STABLE_EXE
    if stage.resolve()!=stage or _binary_info(exe) != _binary_info(worker):
        raise ValueError('Different installation')
    if (stage/'ready').exists():
        raise ValueError('Already used')
    # Never trust a file path or release digest supplied on the command line alone.
    try:
        info = latest_release()
        if not info['newer'] or info['tag'] != tag or info['sha256'] != digest:
            raise ValueError('Release changed / Vydání se změnilo')
        verify_saved_update(stage/'Next.exe',info)
    except Exception:
        (stage/'Next.exe').unlink(missing_ok=True)
        try:_atomic_write_json(str(stage/'failed.json'),dict(previous=_binary_info(worker),pre_swap=True))
        except (OSError,ValueError):pass
        raise
    _replace_and_test(exe, stage, info, mode=='restart')
    _atomic_write_json(str(stage/'success.json'),dict(previous=_binary_info(worker), keep=retention=='keep'))


def _prune_updates(exe):
    # Remove verified disposable backups of successful runs and aborted pre-swap stages.
    for stage in exe.parent.glob('sgr20.update-*'):
        try:
            if not re.fullmatch(r'sgr20\.update-[a-f0-9]{32}',stage.name) or stage.resolve()!=stage:
                continue
            marker=stage/'success.json'
            failed=stage/'failed.json'
            if marker.exists():
                if marker.is_symlink() or marker.resolve()!=marker or not marker.is_file() or marker.stat().st_size>512:
                    continue
                data=json.loads(marker.read_text('utf8'))
                if not isinstance(data,dict):continue
                if (stage/'Previous.exe').resolve()!=stage/'Previous.exe' or data.get('keep') is not False or _binary_info(stage/'Previous.exe')!=data['previous']:
                    continue
                marker.unlink()
                _discard_stage132(exe,stage)
            elif failed.exists() and not (stage/'ready').exists():
                if failed.is_symlink() or failed.resolve()!=failed or not failed.is_file() or failed.stat().st_size>512:
                    continue
                data=json.loads(failed.read_text('utf8'))
                if not isinstance(data,dict) or data.get('pre_swap') is not True:continue
                if (stage/'Previous.exe').resolve()!=stage/'Previous.exe' or _binary_info(stage/'Previous.exe')!=data['previous']:
                    continue
                failed.unlink()
                _discard_stage132(exe,stage)





        except (OSError,ValueError,TypeError,KeyError):
            continue
