import ctypes
import datetime
import hashlib
import os
import re
import shutil
import sqlite3
import uuid
from contextlib import closing
from ctypes import wintypes as wt
from pathlib import Path
from app.core.locking import x_guard, x_locked
from app.core.locks import acquire_physical_disk_mutexes, release_physical_disk_mutex
from app.core.paths import (
    display_path, get_onedrive_env_paths, is_path_under_onedrive, to_win32_path,
)
from app.core.safety import (
    _db_object1322, db_guard131, x_db, x_disk_id, x_excluded, x_fingerprint, x_json,
)
from app.core.windows import (
    BY_HANDLE_FILE_INFORMATION, CLOUD_FILE_MASK, CREATE_NEW, DELETE, FILE_ATTRIBUTE_OFFLINE,
    FILE_ATTRIBUTE_REPARSE_POINT, FILE_DISPOSITION_INFO, FILE_FLAG_BACKUP_SEMANTICS,
    FILE_FLAG_OPEN_NO_RECALL, FILE_FLAG_OPEN_REPARSE_POINT, FILE_SHARE_READ,
    FILE_SHARE_WRITE, FREE_SPACE_RESERVE, FileDispositionInfo, GENERIC_READ, GENERIC_WRITE,
    OPEN_EXISTING, SourceModifiedError, UNSUPPORTED_ATTR_MASK, _tr, is_valid_handle,
    kernel32, resolve_volume_info,
)
from app.core.ntfs import _REFRESH_BACKUP_DIR, check_move_handle
from app.methods.v4_system import v4_data, v4_excluded, v4_hold


def _recovery_local(path):
    clean=display_path(str(path))
    if not re.match(r'^[A-Za-z]:[\\/]',clean) or ':' in clean[2:] or '..' in Path(clean).parts:
        raise ValueError('Local absolute recovery path required')
    if kernel32.GetDriveTypeW(clean[:2]+'\\') not in (2,3):raise ValueError('Local volume required')
    return os.path.normpath(clean)

def _recovery_parent(stack,path,disk,target):
    # Hold directory handles without FILE_SHARE_DELETE until all copy I/O is complete.
    parent=Path(path).parent
    if not disk or os.path.commonpath([os.path.normcase(target),os.path.normcase(str(parent))])!=os.path.normcase(target):
        raise ValueError('Recovery outside recorded target')
    serials=set()
    for folder in (*reversed(parent.parents),parent):
        win=to_win32_path(str(folder))
        h=kernel32.CreateFileW(win,0,FILE_SHARE_READ|FILE_SHARE_WRITE,None,OPEN_EXISTING,
            FILE_FLAG_OPEN_NO_RECALL|FILE_FLAG_OPEN_REPARSE_POINT|FILE_FLAG_BACKUP_SEMANTICS,None)
        if not is_valid_handle(h):raise ctypes.WinError(ctypes.get_last_error())
        stack.callback(kernel32.CloseHandle,h)
        info=BY_HANDLE_FILE_INFORMATION()
        if not kernel32.GetFileInformationByHandle(h,ctypes.byref(info)):raise ctypes.WinError(ctypes.get_last_error())
        serials.add(info.dwVolumeSerialNumber)
        if info.dwFileAttributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
            raise ValueError('Redirected or offline recovery directory')
    v=resolve_volume_info(str(parent))
    if not v.get('is_ready') or not v.get('phys_nums') or serials!={v.get('vol_serial')} or v.get('is_subst') or not v.get('vol_guid') or x_disk_id(v)!=disk or not v.get('final_path'):
        raise ValueError('Recovery volume changed')
    return v

def _reserve_volume132(stack,target,disk,volume=None):
    v=volume or resolve_volume_info(target)
    if not disk or not v.get('vol_guid') or x_disk_id(v)!=disk or v.get('is_subst'):
        raise ValueError('Recovery volume changed')
    token,ok,_=acquire_physical_disk_mutexes(v.get('phys_nums'))
    if not ok or not token:raise ValueError('Disk busy or unidentified')
    stack.callback(release_physical_disk_mutex,token)
    current=resolve_volume_info(target)
    if any(v.get(k)!=current.get(k) for k in ('vol_guid','phys_nums','real_root','final_path','is_subst')):
        raise ValueError('Volume changed')

def _read_recovery132(handle,identity,dest=None):
    check_move_handle(handle,identity)
    buf=ctypes.create_string_buffer(1024*1024)
    count=wt.DWORD()
    digest=hashlib.sha256()
    remaining=int(identity[2])
    while remaining>0:
        if not kernel32.ReadFile(handle,buf,min(remaining,len(buf)),ctypes.byref(count),None):
            raise ctypes.WinError(ctypes.get_last_error())
        if not count.value:raise SourceModifiedError('Short recovery read')
        block=buf[:count.value]
        digest.update(block)
        if dest is not None and dest.write(block)!=count.value:raise OSError('Incomplete copy')
        remaining-=count.value
    check_move_handle(handle,identity)
    return digest.hexdigest()

def _copy_path1322(path,fragment):
    suffix=('.unverified-' if fragment else '.recovered-')+uuid.uuid4().hex
    name=Path(path).name.encode('utf-16-le','surrogatepass')[:2*(255-len(suffix))].decode('utf-16-le','ignore')
    return str(Path(path).with_name(name+suffix))


def _recover_copy131(p,d,which=None,fragment=False,opt=None):
    from contextlib import ExitStack
    import msvcrt
    p=_recovery_local(p)
    target=_recovery_local(d['target'])
    disk=d['disk']
    result={}
    with ExitStack() as stack:
        dest_volume=_recovery_parent(stack,p,disk,target)
        for key in ([which] if which else ('file','tmp','bak')):
            path=p if key=='file' else d.get(key)
            if not path:continue
            path=_recovery_local(path)
            if is_path_under_onedrive(path,target,get_onedrive_env_paths()):
                raise ValueError('OneDrive')
            # Backups live in a protected application folder. Apply user masks to
            # their actual name without treating every backup as an ordinary scan input.
            if opt:
                import fnmatch
                for mask in opt.get('exclude','').replace(';','\n').splitlines():
                    mask=mask.strip().lower().replace('/','\\')
                    if mask.startswith('.') and '\\' not in mask:mask='*'+mask
                    if mask and (fnmatch.fnmatchcase(path.lower(),mask) or fnmatch.fnmatchcase(Path(path).name.lower(),mask)):
                        raise ValueError('Excluded recovery source')
            home=Path(p).parent
            parent=Path(path).parent
            if key=='tmp' and (parent!=home or not path.lower().endswith('.ssdrefresh.tmp')):
                raise ValueError('Unexpected recovery temp path')
            if key=='bak' and (Path(path).name.lower()!='backup.ssdrefresh.bak' or
                    not (parent==home or (parent.parent==home and _REFRESH_BACKUP_DIR.fullmatch(parent.name.lower())))):
                raise ValueError('Unexpected recovery backup path')
            try:
                if parent!=home:
                    source_volume=_recovery_parent(stack,path,disk,target)
                    if any(source_volume.get(k)!=dest_volume.get(k) for k in ('phys_nums','vol_serial','vol_guid')):raise ValueError('Recovery volume changed')
                win=to_win32_path(path)
                st=os.lstat(win)
            except FileNotFoundError:continue
            if st.st_nlink!=1 or st.st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK|UNSUPPORTED_ATTR_MASK):
                raise ValueError('Unsupported recovery source')
            identity=x_fingerprint(st)
            with x_locked(win,identity) as source:
                if not which:
                    result[key]=[path,_read_recovery132(source,identity)]
                    continue
                expected=d.get('size')
                if not fragment and (type(expected)!=int or st.st_size!=expected or not re.fullmatch('[a-fA-F0-9]{64}',d.get('sha') or '')):
                    return dict(error='Unverified copy',fragment=True,size=st.st_size,expected=expected)
                if shutil.disk_usage(str(home)).free<st.st_size+FREE_SPACE_RESERVE:raise OSError('Insufficient free space')
                current=resolve_volume_info(str(home))
                if not current.get('is_ready') or current.get('is_subst') or any(current.get(k)!=dest_volume.get(k) for k in ('vol_serial','phys_nums','vol_guid')):
                    raise ValueError('Recovery volume changed')
                out=to_win32_path(_copy_path1322(p,fragment))
                h=kernel32.CreateFileW(out,GENERIC_READ|GENERIC_WRITE|DELETE,0,None,CREATE_NEW,0,None)
                if not is_valid_handle(h):raise ctypes.WinError(ctypes.get_last_error())
                fd=None
                try:
                    fd=msvcrt.open_osfhandle(int(h),os.O_BINARY|os.O_RDWR)
                    with open(fd,'w+b',closefd=False) as dest:
                        digest=_read_recovery132(source,identity,dest)
                        if not fragment and digest!=d['sha'].lower():
                            raise ValueError('Recovery source SHA-256 mismatch')
                        dest.flush();os.fsync(fd);dest.seek(0)
                        if hashlib.file_digest(dest,'sha256').hexdigest()!=digest:raise ValueError('Recovery SHA-256 mismatch')
                        x_guard(win,identity)
                except BaseException:
                    disp=FILE_DISPOSITION_INFO(DeleteFile=1)
                    if not kernel32.SetFileInformationByHandle(h,FileDispositionInfo,ctypes.byref(disp),ctypes.sizeof(disp)):
                        raise OSError('Incomplete output retained: '+display_path(out))
                    raise
                finally:
                    if fd is None:kernel32.CloseHandle(h)
                    else:os.close(fd)
                return dict(ok=True,out=display_path(out),verified=not fragment,size=st.st_size)
    return dict(error='Missing copy') if which else dict(copies=result)


class RecoveryAPI:
    @db_guard131
    def lab_pending(self):
        if not os.path.isfile(os.path.join(self._data_dir,'sgr20.sqlite')):return 0
        with closing(x_db(self)) as db:return db.execute('select count(*) from journal where closed=0').fetchone()[0]

    def lab_recover(self,jid,action,which=''):
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return {'error':'Busy'}
            self._starting=True
        try:return self._recover20(jid,action,which)
        except (KeyError,TypeError,ValueError,OSError,sqlite3.Error,SourceModifiedError) as exc:return dict(error=str(exc))
        finally:
            with self._lock:self._starting=False

    def _recover20(self,jid,action,which):
        from contextlib import ExitStack
        with ExitStack() as stack, closing(x_db(self)) as db:
            row=db.execute('select * from journal where id=? and closed=0',(int(jid),)).fetchone()
            if not row:return {'error':'No record'}
            d=_db_object1322(row['data'])
            if not isinstance(d,dict):return dict(error='Invalid journal')
            p=row['path']
            if action in ('compare','restore','fragment','verify_v2'):
                p=_recovery_local(p)
                target=_recovery_local(d['target'])
                if x_excluded(p,self._opt20) or is_path_under_onedrive(p,target,get_onedrive_env_paths()) or (d.get('safe') and v4_excluded(p,self._opt20)):
                    return dict(error='Excluded recovery path')
                if action in ('restore','fragment') and self._opt20['diagnostic']:
                    return dict(error='Read only / Jen čtení')
                _reserve_volume132(stack,target,d['disk'])
            if action=='verify_v2':
                _recovery_parent(stack,p,d['disk'],target)
                if d.get('reason')=='sha_mismatch':
                    v4_hold(db,d['disk'],dict(path=p,expected=d.get('sha')),'SHA-256 mismatch')
                    return dict(error='SHA-256 mismatch · manual verification required')
                if not d.get('disk') or not d.get('target'):return dict(error='Unknown volume or target')
                target=os.path.normcase(os.path.normpath(display_path(d['target'])))
                try:
                    if os.path.commonpath([target,os.path.normcase(os.path.normpath(display_path(p)))])!=target:return dict(error='Target mismatch')
                except ValueError:return dict(error='Target mismatch')
                if is_path_under_onedrive(p,target,get_onedrive_env_paths()):return dict(error='OneDrive')
                if (x_excluded(p,self._opt20) or (d.get('data_only4') and not v4_data(p,os.lstat(to_win32_path(p)).st_nlink)) or
                    (d.get('safe') and v4_excluded(p,self._opt20))):return dict(error='V4 · exclusion')
                if row["stage"] != "PENDING_VERIFY" or not d.get("sha") or not d.get("identity"):
                    return {"error":"Missing SHA-256"}
                win=to_win32_path(p)
                if x_disk_id(resolve_volume_info(p)) != d["disk"]:
                    return {"error":_tr(self._lang,"Jiný svazek.","Different volume.")}
                with x_locked(win,d["identity"]) as source:
                    digest=_read_recovery132(source,d["identity"])
                    x_guard(win,d["identity"])
                    if digest!=d["sha"]:
                        v4_hold(db,d['disk'],dict(path=p,expected=d['sha']),'SHA-256 mismatch')
                        return {"error":f"SHA-256 · {digest} ≠ {d['sha']}"}
                    if d.get('reason')=='mapping_error':
                        v4_hold(db,d['disk'],dict(path=p,expected=d['sha']),'Mapping error / manual verification required')
                        return dict(error='SHA-256 OK · NTFS mapping error · '+p)
                    rec=dict(ts=datetime.datetime.now().isoformat(timespec="seconds"),path=p,size=d["size"],
                             mtime_ns=int(d["mtime"]),engine="ntfs_move",status="refreshed",sha_status="ok",
                             sha_verified=True,sha256=digest,verified_only=True,identity=d["identity"],disk=d["disk"])
                    with open(self._log_path,"a",encoding="utf-8") as log:
                        log.write(x_json(rec)+"\n")
                    db.execute("update journal set stage='COMPLETED',closed=1 where id=?",(row['id'],))
                    db.commit()
                return {"ok":True,"out":"SHA-256 OK · "+p}
            if action=='dismiss' and row['stage'] in ('PENDING_VERIFY','UNVERIFIED_IDENTITY'):
                if (d.get('reason')=='final_identity_unverified' and not d.get('sha')
                        and not d.get('first_mismatch') and not d.get('retry_sha')):
                    db.execute("update journal set stage='DISMISSED_UNVERIFIED',closed=1 where id=?",(row['id'],))
                    db.commit()
                    return dict(ok=True,verified=False)
                return dict(error='Pending verification')
            if action=='dismiss':
                db.execute('update journal set closed=1 where id=?',(row['id'],));db.commit()
                return {'ok':True}
            if action=='resume':
                return {'target':d['target'],'method':d['method'],'path':p,'queue':bool(self._last_dry_meta and self._last_dry_meta.get('target')==d['target'])}
            if action=='compare':return _recover_copy131(p,d,opt=self._opt20)
            if action in ('restore','fragment') and which in ('tmp','bak') and not self._opt20['diagnostic']:
                return _recover_copy131(p,d,which,fragment=action=='fragment',opt=self._opt20)
            return {'error':'Read only / Jen čtení'}
