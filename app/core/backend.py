import atexit
import base64
import codecs
import csv
import ctypes
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from collections import deque
from contextlib import closing
from ctypes import wintypes as wt
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from app.analytics.api import AnalyticsAPI
from app.analytics.budget import GAME_SCOPE_KEYS
from app.analytics.wizard import WizardAPI
from app.backup.windows import (
    _windows_checks, checks113, info113, re113, safe113, system32_113, x_smart,
)
from app.core.jobs import JobAPI
from app.core.locking import x_guard, x_locked
from app.core.locks import (
    _atomic_write_json, _find_own_hwnd, acquire_physical_disk_mutexes,
    apply_win11_frame_theme, get_local_drives_info, release_physical_disk_mutex,
)
from app.core.paths import (
    decimate_points_preserve_dips, display_path, get_onedrive_env_paths, is_cloud_entry,
    is_path_under_onedrive, load_done_log, to_win32_path,
)
from app.core.queue import QueueAPI
from app.core.safety import (
    METHOD_SWITCHES, X_DEFAULTS, _db_object1322, _history_dict132, db_guard131,
    queue_volume, wear113, x_boot, x_db, x_disk_id, x_excluded, x_fingerprint, x_health,
    x_json, x_options,
)
from app.core.scanner import _inside_refresh_backup
from app.core.selection import x_manifest
from app.core.telemetry import get_pcie_link_map, query_drive_telemetry
from app.core.windows import (
    ALWAYS_SKIP_DIR_NAMES, AlignedBuffer, BY_HANDLE_FILE_INFORMATION, CLOUD_FILE_MASK,
    CREATE_NEW, CREATE_NO_WINDOW, DEFAULT_LANG, DELETE, DRIVE_FIXED, DRIVE_REMOVABLE,
    FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT, FILE_DISPOSITION_INFO,
    FILE_FLAG_BACKUP_SEMANTICS, FILE_FLAG_NO_BUFFERING, FILE_FLAG_OPEN_NO_RECALL,
    FILE_FLAG_OPEN_REPARSE_POINT, FILE_FLAG_SEQUENTIAL_SCAN, FILE_SHARE_DELETE,
    FILE_SHARE_READ, FILE_SHARE_WRITE, FREE_SPACE_RESERVE, FileDispositionInfo,
    GENERIC_READ, GENERIC_WRITE, ICON_FILENAME, MAX_BLOCK_MB, MAX_GRAPH_POINTS,
    MAX_UI_LOG_BUFFER, OPEN_EXISTING, SKIP_FILE_NAMES, SUPPORTED_LANGS, SourceModifiedError,
    StopRequested, THERMAL_DEFAULT_MAX_C, UNSUPPORTED_ATTR_MASK, VERSION, WINDOWS_ROOT, _tr,
    enable_privileges, get_app_dir, get_local_drive_letter, get_resource_path, is_admin,
    is_valid_handle, kernel32, normalize_lang, resolve_volume_info, set_prevent_sleep,
    user32,
)
from app.core.worker import WorkerAPI, _guard_worker1322, _trim_volume1322
from app.diagnostics.api import DiagnosticAPI
from app.diagnostics.latency import diag_block
from app.diagnostics.profiles import profile12
from app.methods.v3_move import _REFRESH_BACKUP_DIR, check_move_handle
from app.methods.v4_system import active_hold, v4_data, v4_excluded, v4_hold
from app.ui.tray import hide_in_tray
from app.updater.api import UpdaterAPI
from app.updater.authenticode import SIGNERS12
from app.updater.install import STABLE_EXE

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

class RefreshBackendAPI(WizardAPI, DiagnosticAPI, UpdaterAPI, AnalyticsAPI, QueueAPI, JobAPI, WorkerAPI):
    def __init__(self):
        self._window = None
        self._tray = None
        self._win_title = ""
        self._admin_mode = is_admin()
        self._privs = (
            enable_privileges(["SeBackupPrivilege", "SeManageVolumePrivilege"])
            if self._admin_mode
            else {}
        )
        base_dir = get_app_dir()
        self._portable_mode = True
        try:
            probe_p = os.path.join(base_dir, f".ssdgr_write_probe_{uuid.uuid4().hex}")
            with open(probe_p, "x", encoding="utf-8") as _pf:
                _pf.write("ok")
            os.remove(probe_p)
        except OSError:
            local_app = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
            base_dir = os.path.join(local_app, "SSDGentleRefresh")
            try:
                os.makedirs(base_dir, exist_ok=True)
            except OSError:
                base_dir = tempfile.mkdtemp(prefix="SSDGentleRefresh_")
            self._portable_mode = False
        self._data_dir = base_dir
        self._log_path = os.path.join(base_dir, "ssd_gentle_refresh_log.jsonl")
        self._queue_reloaded = False
        self._queue_error = ''
        self._queue_path = os.path.join(base_dir, "ssd_gentle_refresh_queue.json")
        self._config_path = os.path.join(base_dir, "ssd_gentle_refresh_config.json")
        self._queue_persisted = False
        self._tmp_csv_path = os.path.join(
            tempfile.gettempdir(), f"ssd_gentle_refresh_v{VERSION.split()[0]}_scan_{uuid.uuid4().hex}.csv"
        )
        self._active_disk_mutex: Optional[Any] = None
        self._active_disk_phys: Optional[int] = None
        self._lock = threading.Lock()
        self._csv_lock = threading.Lock()
        self._trim_lock = threading.Lock()
        self._active_csv_file = None
        self._active_trim_proc: Optional[subprocess.Popen] = None
        self._worker_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._closing = False

        self._running = False
        self._starting = False
        self._probing = False
        self._windows_cancel=None
        self._shutdown_done = False
        self._exit_release = self._install_plan = self._setup_plan = None
        self._checking_start = False
        self._update_stage = None
        self._status = "Připraveno."
        self._current_file = ""
        self._job_kind = ""
        self._threshold = 1000.0
        self._target_label = ""
        self._stats = self._empty_stats()
        self._pending_logs: List[Dict[str, str]] = []
        self._graph_points: List[Dict[str, Any]] = []
        self._id_to_index: Dict[int, int] = {}
        self._graph_ver = 0
        self._csv_row_count = 0
        self._stat_total_pts = 0
        self._stat_avg_cnt = 0
        self._stat_avg_sum = 0.0
        self._stat_avg_min: Optional[float] = None
        self._stat_avg_max: Optional[float] = None
        self._stat_p5_min: Optional[float] = None
        self._stat_after_cnt = 0
        self._stat_after_sum = 0.0
        self._last_dry_candidates: List[Dict[str, Any]] = []
        self._last_dry_meta: Optional[Dict[str, Any]] = None
        self._dry_queue_ver = 0
        self._pause_started_at: Optional[float] = None
        self._paused_accum_s = 0.0
        self._avg_only = False
        self._progress: Dict[str, Any] = self._empty_progress()
        self._config_data: Dict[str, Any] = self._load_config_file()
        self._lang: str = normalize_lang(self._config_data.get("lang", DEFAULT_LANG))
        self._theme: str = "light" if self._config_data.get("theme") == "light" else "dark"
        self._ui_mode: str = "ez" if self._config_data.get("ui_mode") == "ez" else "advanced"
        self._status = _tr(self._lang, "Připraveno.", "Ready.")
        self._opt20=x_manifest(self)
        self._diag_files={}
        self._diag_pair={}
        self._diag_raw={}
        self._live20={}
        self._review={}
        self._load_dry_queue_from_disk()
        atexit.register(self._cleanup_temp)




    @db_guard131
    def lab_pending(self):
        if not os.path.isfile(os.path.join(self._data_dir,'sgr20.sqlite')):return 0
        with closing(x_db(self)) as db:return db.execute('select count(*) from journal where closed=0').fetchone()[0]

    def reset_defaults(self):
        with self._lock:
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):
                return dict(ok=False,error=_tr(self._lang,'Probíhá úloha','Busy'))
            config=self._default_config_data()['last']
            options=dict(X_DEFAULTS,diagnostic=self._opt20['diagnostic'])
            updated=dict(self._config_data,last=config,ui_mode='advanced')
            options_path=os.path.join(self._data_dir,'sgr20.options.json')
            try:
                with closing(x_db(self)) as db:
                    db.execute('delete from plan')
                    _atomic_write_json(options_path,options)
                    try:
                        _atomic_write_json(self._config_path,updated)
                        try:db.commit()
                        except sqlite3.Error:
                            _atomic_write_json(self._config_path,self._config_data)
                            raise
                    except (OSError,sqlite3.Error):
                        _atomic_write_json(options_path,self._opt20)
                        raise
            except (OSError,sqlite3.Error) as exc:
                return dict(ok=False,error=str(exc))
            self._config_data=updated
            self._opt20=options
            self._exit_release=None
            self._ui_mode='advanced'
            return dict(ok=True,options=options,config=config)

    def lab_options(self):
        return dict(self._opt20)

    def lab_save(self,values,base):
        try:
            opt=x_options(values)
            if opt['diagnostic']:
                opt['auto']=False
                opt['auto_download']=opt['install_exit']=False
            if not opt['schedule']:opt['target']=''
            target=os.path.abspath(str(base.get('target','')).strip())
            plan=None
            if opt['schedule']:
                if base.get("full4"):
                    raise ValueError(_tr(self._lang,"V4 Full vyžaduje ruční analýzu. Pro plánování zvol selektivní Scan.",
                                         "V4 Full requires manual analysis. Choose selective Scan for scheduling."))
                if not base.get('target') or not os.path.isdir(target):raise ValueError('Target / Cíl')
                vol=resolve_volume_info(target)
                if vol.get('drive_type')!=3 or not vol.get('vol_guid'):raise ValueError('Local volume / Místní svazek')
                opt['target']=target
                plan=dict(base,target=target,apply=False,use_dry_queue=False,full_refresh=False,auto_trim=False,
                          planned_volume=x_disk_id(vol))
            with self._lock:
                if self._running or self._starting or self._closing or getattr(self,'_probing',False):raise ValueError('Busy / Probíhá úloha')
                with closing(x_db(self)) as db:
                    db.execute('delete from plan')
                    if plan:db.execute('insert into plan values(1,?,?)',(int(time.time()+opt['hours']*3600),x_json(plan)))
                    path=os.path.join(self._data_dir,'sgr20.options.json')
                    _atomic_write_json(path,opt)
                    try:db.commit()
                    except sqlite3.Error:
                        _atomic_write_json(path,self._opt20)
                        raise
                self._opt20=opt
                if opt['diagnostic']:self._exit_release=None
            return {'ok':True,'options':opt}
        except Exception as e:return {'ok':False,'error':str(e)}

    @db_guard131
    def lab_tick(self,force=False):
        with self._lock:
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):return {}
            options=dict(self._opt20)
        if not (options['delay'] or options.get('long_term') or options['reboot'] or options['schedule'] or force):return {}
        now=int(time.time())
        with closing(x_db(self)) as db:
            if options['delay'] or options.get('long_term') or options['reboot'] or force:
                rows=list(map(dict,db.execute("""select * from due where done=0 and json_valid(data) and json_type(data)='object' and
                    ((? and coalesce(json_extract(data,'$.days'),0)<30) or (due<=? and ((boot='' and case when coalesce(json_extract(data,'$.days'),0)>=30 then ? else ? end) or (boot<>'' and ? and abs(cast(boot as integer)-?)>120))))
                    order by due limit 1000""",(int(force),now,int(bool(options.get('long_term'))),int(options['delay']),int(options['reboot']),int(x_boot())))))
                if rows:
                    first=rows[0];meta=_db_object1322(first['data'])
                    cfg=dict(target=meta['target'],apply=False,method='replace',auto_trim=False,full_refresh=False,
                             block_mb=meta['block'],planned_volume=first['disk'])
                    items=[r for r in rows if r['disk']==first['disk'] and _db_object1322(r['data'])['block']==meta['block'] and _db_object1322(r['data'])['target']==meta['target']]
                    res=self._launch20(cfg,'VERIFY',items)
                    if res.get('error') and not force:
                        db.executemany('update due set due=? where id=?',[(now+3600,r['id']) for r in items]);db.commit()
                    return res
            if force:return {'ok':False,'error':_tr(self._lang,'Žádná čekající kontrola.','No pending check.')}
            if options['schedule']:
                invalid=0
                for row in db.execute('select * from plan where epoch<=? order by epoch,id',(now,)):
                    cfg=_history_dict132(row['config'])
                    if not cfg or not isinstance(cfg.get('target'),str) or not cfg['target'].strip():
                        invalid+=1
                        continue
                    cfg.update(apply=False,auto_trim=False,full_refresh=False,use_dry_queue=False)
                    if cfg.get('full4'):
                        return dict(ok=False,error=_tr(self._lang,'Uprav plán. V4 Full nelze naplánovat.','Edit schedule. V4 Full cannot be scheduled.'))
                    result=self._launch20(cfg,'SCHEDULE',[])
                    if result.get('ok'):
                        db.execute('update plan set epoch=? where epoch=? and config=?',
                                   (now+options['hours']*3600,row['epoch'],row['config']))
                        db.commit()
                    return dict(result,invalid=invalid)
                if invalid:return dict(ok=False,invalid=invalid,error=_tr(self._lang,'Poškozený plán skenu. Nastav plán znovu.','Damaged scan schedule. Save the schedule again.'))
        return {}

    def _launch20(self,cfg,mode,items):
        with self._lock:
            if self._starting or self._running or self._closing or getattr(self,'_probing',False):return {}
            self._starting=True
        try:
            return self._start_job_inner(cfg,mode,items)
        finally:
            with self._lock:self._starting=False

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
            if action=='dismiss' and row['stage']=='PENDING_VERIFY':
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

    def lab_estimate(self):
        with self._lock:
            files=[c for c in self._last_dry_candidates if c.get('enabled',True)]
            total=sum(c['size'] for c in files)
            selected=sum(sum(b-a for a,b in c.get('ranges',[])) for c in files) if self._opt20['selective'] else total
            rate=self._opt20['rate'] or (statistics.median(c['avg'] for c in files if c.get('avg')) if any(c.get('avg') for c in files) else 0)
        return dict(bytes=selected,seconds=(2*total+selected)/max(1,rate*1e6) if rate else None)


    def lab_find(self,path):
        root=os.path.abspath(str(path))
        if not path or not os.path.isdir(root):raise ValueError('Target / Cíl')
        pending=[root];hits=[];seen=0;errors=0
        while pending and len(hits)<200 and seen<50000:
            p=pending.pop()
            try:
                if os.lstat(p).st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):continue
                with os.scandir(p) as entries:
                    for e in entries:
                        seen+=1
                        if seen>50000 or len(hits)>=200:break
                        if e.stat(follow_symlinks=False).st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):continue
                        if e.is_dir(follow_symlinks=False):pending.append(e.path)
                        elif e.name.lower().endswith(('.ssdrefresh.tmp','.ssdrefresh.bak')):hits.append(e.path)
            except OSError:errors+=1
        return dict(matches=hits,entries=seen,errors=errors,limit=seen>=50000 or len(hits)>=200)
    def _default_config_data(self) -> Dict[str, Any]:
        return {
            "version": 1,
            "lang": DEFAULT_LANG,
            "theme": "dark",
            "ui_mode": "ez",
            "last": {
                "manual_profile": False,
                "target": "C:\\",
                "method": "safe",
                "threshold": "1000",
                "min_size_mb": "4",
                "max_write_gb": "120",
                "block_mb": "16",
                "include_system": True,
                "full_refresh": False,
                "avg_only": False,
                "verify_move_sha": True,
                "anti_jitter": True,
                "skip_onedrive": True,
                "ignore_log": False,
                "auto_trim": False,
                "thermal_guard": True,
                "thermal_max_c": str(THERMAL_DEFAULT_MAX_C),
                "queue_order": "avg_asc",
                **METHOD_SWITCHES["safe"],
            },
            "profiles": {},
        }

    def _load_config_file(self) -> Dict[str, Any]:
        data = self._default_config_data()
        if not os.path.exists(self._config_path):
            return data
        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                if raw.get("lang") in SUPPORTED_LANGS:
                    data["lang"] = str(raw["lang"])
                if raw.get("theme") in ("dark", "light"):
                    data["theme"] = str(raw["theme"])
                if raw.get("ui_mode") in ("ez", "advanced"):
                    data["ui_mode"] = str(raw["ui_mode"])
                data["setup111"] = raw.get("setup111") is True
                if isinstance(raw.get("layout11"), dict):
                    data["layout11"] = raw["layout11"]
                if isinstance(raw.get("last"), dict):
                    data["last"].update(METHOD_SWITCHES.get(raw["last"].get("method"), {}))
                    data["last"].update(raw["last"])
                if isinstance(raw.get("profiles"), dict):
                    data["profiles"] = {
                        str(k): dict(v) for k, v in raw["profiles"].items() if isinstance(v, dict)
                    }
        except (OSError, ValueError, TypeError):
            pass
        return data

    def _commit_config1322(self,**changes):
        previous=self._config_data
        self._config_data=dict(previous,**changes)
        try:self._save_config_file_locked()
        except BaseException:
            self._config_data=previous
            raise


    def _save_config_file_locked(self) -> None:
        _atomic_write_json(self._config_path, self._config_data)

    def _release_active_disk_mutex(self) -> None:
        with self._lock:
            h = self._active_disk_mutex
            self._active_disk_mutex = None
            self._active_disk_phys = None
        if h is not None:
            release_physical_disk_mutex(h)

    def _empty_stats(self) -> Dict[str, Any]:
        return {
            "scanned_files": 0,
            "scanned_bytes": 0,
            "jitter_files": 0,
            "jitter_bytes": 0,
            "cold_files": 0,
            "cold_bytes": 0,
            "refreshed_files": 0,
            "refreshed_bytes": 0,
            "moved_files": 0,
            "moved_unverified": 0,
            "resumed_files":0,"map_errors":0,"verified_clusters":0,"fragments_before":0,"fragments_after":0,
            "still_locked": 0, "locked_bytes": 0, "verify_bytes": 0,
            "retry_queued": 0, "retry_success": 0, "retry_bytes": 0,
            "waiting_move": 0, "waiting_bytes": 0, "pending_verify": 0, "pending_bytes": 0,
            "fallback_files": 0, "fallback_bytes": 0, "verified_moves": 0,
            "verified_move_bytes": 0, "replace_bytes": 0, "integrity_errors": 0, "integrity_bytes": 0,
            "verify_only": 0, "unchecked_moves": 0, "unchecked_bytes": 0,
            "partial_moves": 0,
            "recovered_replace_warnings": 0,
            "modified_skipped": 0,
            "skipped_missing": 0,
            "skipped_avg_only": 0,
            "replaced_files": 0,
            "resident_skipped": 0,
            "immovable_skipped": 0,
            "locked_read_skipped": 0,
            "hardlink_dedup": 0,
            "cloud_skipped": 0,
            "cloud_apply_skipped": 0,
            "tbw_skipped": 0,
            "tbw_oversized_skipped": 0,
            "log_skipped": 0,
            "errors": 0,
        }

    def _cleanup_temp(self) -> None:
        try:
            if os.path.exists(self._tmp_csv_path):
                os.remove(self._tmp_csv_path)
        except OSError:
            pass

    def _emit_log(self, msg: str, level: str = "info") -> None:
        with self._lock:
            self._pending_logs.append({"t": msg, "l": level})
            if len(self._pending_logs) > MAX_UI_LOG_BUFFER:
                del self._pending_logs[: len(self._pending_logs) - MAX_UI_LOG_BUFFER]

    def _reset_graph(self, threshold: float, target_label: str) -> None:
        with self._lock:
            self._threshold = threshold
            self._target_label = target_label
            self._graph_points = []
            self._id_to_index = {}
            self._csv_row_count = 0
            self._stat_total_pts = 0
            self._stat_avg_cnt = 0
            self._stat_avg_sum = 0.0
            self._stat_avg_min = None
            self._stat_avg_max = None
            self._stat_p5_min = None
            self._stat_after_cnt = 0
            self._stat_after_sum = 0.0
            self._graph_ver += 1

    def _compress_graph_locked(self) -> None:
        if len(self._graph_points) >= MAX_GRAPH_POINTS + 800:
            keep_tail = 32
            head = decimate_points_preserve_dips(
                self._graph_points[:-keep_tail], (MAX_GRAPH_POINTS - keep_tail) // 2
            )
            self._graph_points = head + self._graph_points[-keep_tail:]
            self._id_to_index = {p["id"]: i for i, p in enumerate(self._graph_points)}

    def _add_graph_point(self, pt: Dict[str, Any]) -> None:
        with self._lock:
            self._stat_total_pts += 1
            avg = pt.get("avg")
            if avg is not None:
                self._stat_avg_cnt += 1
                self._stat_avg_sum += avg
                self._stat_avg_min = avg if self._stat_avg_min is None else min(self._stat_avg_min, avg)
                self._stat_avg_max = avg if self._stat_avg_max is None else max(self._stat_avg_max, avg)
            p5 = pt.get("p5")
            if p5 is not None:
                self._stat_p5_min = p5 if self._stat_p5_min is None else min(self._stat_p5_min, p5)
            after = pt.get("after_avg")
            if after is not None and pt.get("status") != "error":
                self._stat_after_cnt += 1
                self._stat_after_sum += after

            idx = len(self._graph_points)
            self._graph_points.append(pt)
            self._id_to_index[pt["id"]] = idx
            self._compress_graph_locked()
            self._graph_ver += 1

    def _patch_graph_point(self, rec_id: int, updates: Dict[str, Any]) -> None:
        with self._lock:
            new_after = updates.get("after_avg")
            new_status = updates.get("status")
            idx = self._id_to_index.get(rec_id)
            if idx is not None:
                old_after = self._graph_points[idx].get("after_avg")
                effective_status = new_status if new_status is not None else self._graph_points[idx].get("status")
                if new_after is not None and old_after is None and effective_status != "error":
                    self._stat_after_cnt += 1
                    self._stat_after_sum += new_after
                self._graph_points[idx].update(updates)
            elif new_after is not None and new_status != "error":
                self._stat_after_cnt += 1
                self._stat_after_sum += new_after
            self._graph_ver += 1

    def _terminate_active_trim(self, force_kill: bool = False) -> None:
        with self._trim_lock:
            proc = self._active_trim_proc
        if proc is not None and proc.poll() is None:
            try:
                if force_kill:
                    proc.kill()
                else:
                    proc.terminate()
            except OSError:
                pass

    def _shutdown_graceful(self, timeout_s: float = 8.0) -> bool:
        with self._lock:
            if self._shutdown_done:
                return True
            self._closing = True
        self._stop_event.set()
        self._pause_event.clear()
        self._terminate_active_trim(force_kill=False)
        deadline = time.perf_counter() + timeout_s
        killed_trim = False
        while True:
            with self._lock:
                t = self._worker_thread
                starting_now = self._starting or self._probing
            if (t is None or not t.is_alive()) and not starting_now:
                break
            if time.perf_counter() >= deadline:
                break
            if not killed_trim and (deadline - time.perf_counter()) < (timeout_s - 3.0):
                self._terminate_active_trim(force_kill=True)
                killed_trim = True
            time.sleep(0.08)
        set_prevent_sleep(False)
        with self._lock:
            still_alive = self._worker_thread is not None and self._worker_thread.is_alive()
            still_starting = self._starting or self._probing
            can_finalize = (not still_alive) and (not still_starting)
            if can_finalize:
                self._shutdown_done = True
        if can_finalize:
            self._release_active_disk_mutex()
            self._cleanup_temp()
        return can_finalize

    # ---------------- Veřejné JS API metody ----------------

    def minimize_to_tray(self):
        if self._closing or self._checking_start or '--sgr-probe' in sys.argv:
            return dict(ok=False)
        try:
            icon=get_resource_path(ICON_FILENAME)
            if not os.path.isfile(icon):
                icon=Path(get_app_dir()).parent/'assets'/ICON_FILENAME
            return hide_in_tray(self,self._window.native,str(icon) if os.path.isfile(icon) else None)
        except Exception:
            return dict(ok=False)

    def get_init_info(self) -> Dict[str, Any]:
        drives = get_local_drives_info()
        with self._lock:
            dq = self._dry_queue_summary_locked()
            dq_ver = self._dry_queue_ver
            cfg_last = dict(self._config_data.get("last", {}))
            profiles = {k: dict(v) for k, v in (self._config_data.get("profiles") or {}).items()}
        return {
            "version": VERSION,
            "admin": self._admin_mode,
            "privileges": {
                "SeBackupPrivilege": bool(self._privs.get("SeBackupPrivilege")),
                "SeManageVolumePrivilege": bool(self._privs.get("SeManageVolumePrivilege")),
            },
            "drives": drives,
            "log_path": self._log_path,
            "queue_path": self._queue_path,
            "config_path": self._config_path,
            "app_dir": get_app_dir(),
            "stable": Path(sys.executable).name.lower()==STABLE_EXE.lower(),
            "publisher_ready":bool(SIGNERS12),
            "can_install": bool(getattr(sys,'frozen',False) and self._portable_mode and not self._admin_mode),
            "offer_setup": bool(getattr(sys,'frozen',False) and self._portable_mode and not self._admin_mode
                               and not self._opt20['diagnostic'] and not self._config_data.get('setup111')
                               and not self._checking_start),
            "update_check": self._checking_start,
            "probe_only": '--sgr-probe' in sys.argv,
            "dry_queue": dq,
            "dry_queue_ver": dq_ver,
            "last_config": cfg_last,
            "custom_profiles": profiles,
            "lang": self._lang,
            "theme": self._theme,
            "ui_mode": self._ui_mode,
            "layout11": self._config_data.get("layout11", {}),
        }

    def _compute_window_title(self) -> str:
        admin_tag = _tr(self._lang, "Správce", "Administrator") if self._admin_mode else _tr(self._lang, "Standardní uživatel", "Standard user")
        return f"SSD Gentle Refresh v{VERSION} [{admin_tag}]"

    def set_language(self, lang: str) -> Dict[str, Any]:
        norm = normalize_lang(lang)
        old_title = self._win_title
        with self._lock:
            self._commit_config1322(lang=norm)
            self._lang = norm


            if not self._running and self._status in ("Připraveno.", "Ready."):
                self._status = _tr(norm, "Připraveno.", "Ready.")
            new_title = self._compute_window_title()
            self._win_title = new_title
        if self._window is not None:
            try:
                if hasattr(self._window, "set_title"):
                    self._window.set_title(new_title)
            except Exception:
                pass
        if user32 is not None and old_title and old_title != new_title:
            try:
                hwnd = _find_own_hwnd(old_title)
                if hwnd:
                    user32.SetWindowTextW(wt.HWND(hwnd), new_title)
            except Exception:
                pass
        return {"ok": True, "lang": norm, "title": new_title}

    def save_config(self, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(raw_cfg, dict):
            return {"ok": False}
        allowed = (
            *GAME_SCOPE_KEYS, "target", "method", "manual_profile", "threshold", "min_size_mb", "max_write_gb", "block_mb",
            "include_system", "full_refresh", "avg_only", "verify_move_sha",
            "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
            "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
        )
        with self._lock:
            previous=dict(self._config_data.get("last",{}))
            last = self._config_data.setdefault("last", {})
            for k in allowed:
                if k in raw_cfg:
                    last[k] = raw_cfg[k]
            try:self._save_config_file_locked()
            except OSError as exc:
                self._config_data['last']=previous
                return dict(ok=False,error=str(exc))
        return {"ok": True}

    def save_custom_profile(self, name: str, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        clean_name = str(name or "").strip()[:36]
        if not clean_name or clean_name in ("__proto__", "constructor", "prototype", "toString", "valueOf"):
            return {"ok": False, "error": _tr(self._lang, "Zadej platný název profilu.", "Enter a valid profile name.")}
        keys = (
            *GAME_SCOPE_KEYS, "target", "method", "threshold", "min_size_mb", "max_write_gb", "block_mb",
            "include_system", "full_refresh", "avg_only", "verify_move_sha",
            "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
            "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
        )
        if not isinstance(raw_cfg, dict):
            return {"ok": False, "error": _tr(self._lang, "Neplatná konfigurace profilu.", "Invalid profile configuration.")}
        prof = {k: raw_cfg.get(k) for k in keys if k in raw_cfg}
        with self._lock:
            profs = dict(self._config_data.get("profiles", {}))
            if clean_name not in profs and len(profs)>=100:
                return dict(ok=False,error=_tr(self._lang,'Limit je 100 profilů.','Limit of 100 profiles.'))
            profs[clean_name] = prof
            try:
                json.dumps(prof,allow_nan=False)
                self._commit_config1322(profiles=profs)
            except (OSError,TypeError,ValueError,RecursionError) as exc:
                return dict(ok=False,error=str(exc))
            out_profs = {k: dict(v) for k, v in profs.items()}
        return {"ok": True, "profiles": out_profs, "name": clean_name}

    def delete_custom_profile(self, name: str) -> Dict[str, Any]:
        clean_name = str(name or "").strip()[:36]
        with self._lock:
            profs = dict(self._config_data.get("profiles", {}))
            if clean_name in profs:
                del profs[clean_name]
                try:self._commit_config1322(profiles=profs)
                except (OSError,ValueError,TypeError) as exc:return dict(ok=False,error=str(exc))
            out_profs = {k: dict(v) for k, v in profs.items()}
        return {"ok": True, "profiles": out_profs}

    def reveal_in_explorer(self, path: str) -> Dict[str, Any]:
        clean = display_path(str(path or "").strip())
        if not clean:
            return {"ok": False, "error": _tr(self._lang, "Prázdná cesta.", "Empty path.")}
        if (not re.fullmatch(r'[A-Za-z]:[\\/][^":\x00-\x1f]*',clean)
                or kernel32.GetDriveTypeW(clean[:2]+'\\') not in (2,3,5,6)):
            return dict(ok=False,error=_tr(self._lang,'Vyber místní cestu.','Select a local path.'))
        clean=os.path.normpath(clean)
        win_p = to_win32_path(clean)
        try:
            if os.path.exists(win_p):
                root=ctypes.create_unicode_buffer(32768)
                if not 0<kernel32.GetWindowsDirectoryW(root,len(root))<len(root):
                    raise OSError("Windows directory")
                exe=os.path.join(root.value,'explorer.exe')
                args=[exe,clean] if os.path.isdir(win_p) else f'"{exe}" /select,"{clean}"'
                subprocess.Popen(args,executable=exe,cwd=root.value)
                return {"ok": True}
            parent = os.path.dirname(clean)
            if parent and os.path.isdir(to_win32_path(parent)):
                os.startfile(parent)
                return {"ok": True}
            return {"ok": False, "error": _tr(self._lang, "Soubor ani jeho složka už neexistují.", "Neither the file nor its folder exists anymore.")}
        except OSError as e:
            return {"ok": False, "error": str(e)}

    def probe_drive_threshold(self, target_path: str, block_mb: int = 16) -> Dict[str, Any]:
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:
                return dict(ok=False,error='Busy')
            self._probing=True
        token=None
        try:
            target=str(target_path or '').strip()
            if not re.match(r'^[A-Za-z]:[\\/]',target) or _inside_refresh_backup(target) or not os.path.isdir(target):
                return dict(ok=False,error='Local folder required')
            vol=resolve_volume_info(target)
            real=vol.get('final_path')
            if not real or not vol.get('vol_guid') or not re.fullmatch(r'[A-Za-z]:\\',vol.get('real_root') or ''):
                return dict(ok=False,error='Unknown volume')
            token,ok,_=acquire_physical_disk_mutexes(vol.get('phys_nums'))
            if not ok:return dict(ok=False,error='Disk busy or unidentified')
            current=resolve_volume_info(real)
            if any(current.get(k)!=vol.get(k) for k in ('vol_guid','phys_nums','real_root','final_path')):
                return dict(ok=False,error='Volume changed')
            return self._probe_threshold(real,block_mb)
        finally:
            release_physical_disk_mutex(token)
            with self._lock:self._probing=False

    def _probe_threshold(self, target_path, block_mb):
        with self._lock:
            if self._running:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze měřit práh.", "Cannot probe threshold while a job is running.")}
        target = str(target_path or "").strip()
        if not target or not os.path.exists(target):
            return {"ok": False, "error": _tr(self._lang, f"Cesta neexistuje: {target}", f"Path does not exist: {target}")}
        if _inside_refresh_backup(target):
            return {"ok": False, "error": _tr(self._lang, "Záložní složka je chráněná.", "Backup directory is protected.")}
        try:
            blk_mb = max(1, min(MAX_BLOCK_MB, int(str(block_mb).strip())))
        except ValueError:
            blk_mb = 16
        blk_sz = blk_mb * 1024 * 1024
        letter = get_local_drive_letter(target)
        bus_type = ""
        if letter:
            tel = query_drive_telemetry(letter + "\\")
            bus_type = str(tel.get("bus_type", ""))

        candidates: List[Tuple[int, str]] = []
        skip_dirs = set(ALWAYS_SKIP_DIR_NAMES) | {"onedrive"}
        stack = [(to_win32_path(target), 0)]
        visited = 0
        while stack and visited < 400 and len(candidates) < 20:
            if self._closing:return dict(ok=False,error='Closing')
            cur, depth = stack.pop()
            try:
                with os.scandir(cur) as it:
                    for entry in it:
                        visited += 1
                        if visited > 450:
                            break
                        nl = entry.name.lower()
                        if _REFRESH_BACKUP_DIR.fullmatch(nl):
                            continue
                        try:
                            if getattr(entry.stat(follow_symlinks=False),'st_file_attributes',0) & FILE_ATTRIBUTE_REPARSE_POINT:continue
                            if entry.is_dir(follow_symlinks=False):
                                if depth < 2 and nl not in skip_dirs and not nl.startswith("onedrive - "):
                                    stack.append((entry.path, depth + 1))
                                continue
                            st = entry.stat(follow_symlinks=False)
                            attrs = getattr(st, "st_file_attributes", 0)
                            rtag = getattr(st, "st_reparse_tag", 0)
                            if is_cloud_entry(attrs, rtag) or (attrs & UNSUPPORTED_ATTR_MASK) or (attrs & FILE_ATTRIBUTE_REPARSE_POINT):
                                continue
                            if nl in SKIP_FILE_NAMES or nl.endswith(".ssdrefresh.tmp"):
                                continue
                            if 16 * 1024 * 1024 <= st.st_size <= 512 * 1024 * 1024:
                                candidates.append((st.st_size, entry.path))
                        except OSError:
                            continue
            except OSError:
                continue

        candidates.sort(key=lambda x: -x[0])
        chosen = candidates[:3]
        speeds: List[float] = []
        if chosen:
            try:
                with AlignedBuffer(blk_sz) as buf:
                    for fsz, wp in chosen:
                        flags = FILE_FLAG_NO_BUFFERING | FILE_FLAG_SEQUENTIAL_SCAN | FILE_FLAG_OPEN_NO_RECALL | FILE_FLAG_OPEN_REPARSE_POINT
                        if self._privs.get("SeBackupPrivilege"):
                            flags |= FILE_FLAG_BACKUP_SEMANTICS
                        h = kernel32.CreateFileW(wp, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, None, OPEN_EXISTING, flags, None)
                        if not is_valid_handle(h):
                            continue
                        try:
                            max_read = min(fsz, 128 * 1024 * 1024)
                            got = 0
                            t_sum = 0.0
                            br = wt.DWORD(0)
                            while got < max_read:
                                t0 = time.perf_counter()
                                ok = kernel32.ReadFile(h, buf.ptr, blk_sz, ctypes.byref(br), None)
                                dt = max(time.perf_counter() - t0, 1e-9)
                                if not ok or br.value == 0:
                                    break
                                got += br.value
                                t_sum += dt
                                if br.value < blk_sz:
                                    break
                            if got >= 8 * 1024 * 1024 and t_sum > 0:
                                speeds.append((got / 1_000_000.0) / t_sum)
                        finally:
                            kernel32.CloseHandle(h)
            except Exception:
                pass

        if speeds:
            speeds.sort()
            med = speeds[len(speeds) // 2]
            suggested = max(150, int(round((med * 0.45) / 100.0) * 100))
            return {
                "ok": True,
                "measured_mb_s": round(med, 0),
                "suggested_mb_s": suggested, "block_hint":diag_block(suggested)//1048576,
                "files_used": len(speeds),
                "bus_type": bus_type,
                "estimated": False,
            }
        fallback = 2000 if bus_type == "NVMe" else (250 if bus_type == "SATA" else 300)
        return {
            "ok": True,
            "measured_mb_s": None,
            "suggested_mb_s": fallback, "block_hint":diag_block(fallback)//1048576,
            "files_used": 0,
            "bus_type": bus_type,
            "estimated": True,
        }

    def load_compare_csv(self, csv_path_override: str = "") -> Dict[str, Any]:
        if csv_path_override:
            return dict(ok=False,error=_tr(self._lang,'Vyber CSV v dialogu.','Choose CSV in the file dialog.'))
        dest = ""
        if not dest:
            if self._window is None:
                return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
            try:
                import webview
                dlg_type = getattr(webview, "FileDialog", None)
                open_const = dlg_type.OPEN if dlg_type is not None else webview.OPEN_DIALOG
                res = self._window.create_file_dialog(
                    open_const,
                    file_types=(_tr(self._lang, "CSV tabulka (*.csv)", "CSV spreadsheet (*.csv)"), _tr(self._lang, "Všechny soubory (*.*)", "All files (*.*)")),
                )
                if not res:
                    return {"ok": False, "cancelled": True}
                dest = res if isinstance(res, str) else res[0]
            except Exception as e:
                return {"ok": False, "error": str(e)}

        return self._compare_csv_file(dest)

    def _compare_csv_file(self,dest):
        if not os.path.exists(dest):
            return {"ok": False, "error": _tr(self._lang, f"CSV soubor neexistuje: {dest}", f"CSV file does not exist: {dest}")}

        base_pts: List[Dict[str, Any]] = []
        base_map: Dict[str, float] = {}
        try:
            import stat
            if not stat.S_ISREG(os.stat(dest).st_mode):raise ValueError("CSV file required")
            with open(dest, "r", encoding="utf-8-sig", newline="") as f:
                if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("CSV file required")
                if os.fstat(f.fileno()).st_size>64*2**20:raise ValueError('CSV > 64 MiB')
                reader = csv.DictReader(f, delimiter=";")
                pid = 1
                for index,row in enumerate(reader):
                    if index>=250000:raise ValueError('CSV > 250000')
                    p = (row.get("path") or "").strip()
                    raw_avg = (row.get("avg_mb_s") or "").strip().replace(",", ".")
                    raw_gib = (row.get("cum_gib") or "0").strip().replace(",", ".")
                    if not p or not raw_avg:
                        continue
                    try:
                        avg_v = float(raw_avg)
                        gib_v = float(raw_gib)
                        if not (0 <= avg_v <= 1000000 and 0 <= gib_v <= 1e12):
                            continue
                    except ValueError:
                        continue
                    key = os.path.normcase(p)
                    base_map[key] = avg_v
                    base_pts.append({"id": pid, "cum_gib": gib_v, "avg": avg_v, "p5": None, "status": "ok", "path": p})
                    pid += 1
        except (OSError, ValueError, csv.Error) as e:
            return {"ok": False, "error": str(e)}

        if not base_pts:
            return {"ok": False, "error": _tr(self._lang, "Vybraný CSV neobsahuje žádné platné řádky s avg_mb_s.", "Selected CSV contains no valid rows with avg_mb_s.")}

        if len(base_pts) > MAX_GRAPH_POINTS:
            base_pts = decimate_points_preserve_dips(base_pts, MAX_GRAPH_POINTS // 2)

        with self._lock:
            cur_pts = [dict(p) for p in self._graph_points]

        deltas: List[float] = []
        sum_base = 0.0
        sum_cur = 0.0
        improved = 0
        regressed = 0
        for cp in cur_pts:
            c_avg = cp.get("avg")
            if type(c_avg) not in (float,int) or not math.isfinite(c_avg) or not 0<=c_avg<=1e6:
                continue
            b_avg = base_map.get(os.path.normcase(str(cp.get("path", ""))))
            if b_avg is None or b_avg <= 0:
                continue
            sum_base += b_avg
            sum_cur += float(c_avg)
            d = float(c_avg) - b_avg
            deltas.append(d)
            if d > 25.0:
                improved += 1
            elif d < -25.0:
                regressed += 1

        matched = len(deltas)
        mean_b = round(sum_base / matched, 0) if matched else None
        mean_c = round(sum_cur / matched, 0) if matched else None
        mean_d = round((sum_cur - sum_base) / matched, 0) if matched else None
        mean_pct = round(((sum_cur - sum_base) / sum_base) * 100.0, 1) if matched and sum_base > 0 else None

        return {
            "ok": True,
            "file_name": os.path.basename(dest),
            "total_base_rows": len(base_map),
            "points": base_pts,
            "matched": matched,
            "mean_base_avg": mean_b,
            "mean_cur_avg": mean_c,
            "mean_delta_mb": mean_d,
            "mean_delta_pct": mean_pct,
            "improved": improved,
            "regressed": regressed,
        }

    def save_layout(self, expanded):
        allowed = ("measure", "refresh", "protect", "exclude", "extra", "groups")
        if not isinstance(expanded, list):
            return False
        with self._lock:
            self._commit_config1322(layout11={"open":[k for k in allowed if k in expanded]})

        return True

    def set_ui_mode(self, mode: str) -> Dict[str, Any]:
        m = "ez" if str(mode or "").strip().lower() == "ez" else "advanced"
        with self._lock:
            self._commit_config1322(ui_mode=m)
            self._ui_mode = m


        return {"ok": True, "ui_mode": m}

    def set_theme(self, theme: str) -> Dict[str, Any]:
        t = "light" if theme == "light" else "dark"
        with self._lock:
            self._commit_config1322(theme=t)
            self._theme = t


        threading.Thread(
            target=apply_win11_frame_theme, args=(self._win_title, t, False), daemon=True
        ).start()
        return {"ok": True, "theme": t}

    def copy_to_clipboard(self, text: str) -> Dict[str, Any]:
        """Native Win32 Unicode clipboard write (works on opaque WebView2 about:blank origin)."""
        if os.name != "nt" or user32 is None or kernel32 is None:
            return {"ok": False, "error": _tr(self._lang, "Schránka je podporována jen ve Windows.", "Clipboard is only supported on Windows.")}
        payload = str(text or "").encode("utf-16-le", errors="replace") + b"\x00\x00"
        CF_UNICODETEXT = 13
        GMEM_MOVEABLE = 0x0002
        opened = False
        for _ in range(5):
            if user32.OpenClipboard(None):
                opened = True
                break
            time.sleep(0.03)
        if not opened:
            return {"ok": False, "error": _tr(self._lang, "Schránka je dočasně obsazena jinou aplikací.", "Clipboard is temporarily locked by another app.")}
        h_mem = None
        try:
            if not user32.EmptyClipboard():
                return {"ok": False, "error": _tr(self._lang, "Nepodařilo se vyprázdnit schránku.", "Failed to empty clipboard.")}
            h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(payload))
            if not h_mem:
                return {"ok": False, "error": _tr(self._lang, "Nedostatek paměti pro schránku.", "Out of memory for clipboard.")}
            ptr = kernel32.GlobalLock(h_mem)
            if not ptr:
                kernel32.GlobalFree(h_mem)
                h_mem = None
                return {"ok": False, "error": _tr(self._lang, "Nelze uzamknout paměť schránky.", "Failed to lock clipboard memory.")}
            try:
                ctypes.memmove(ptr, payload, len(payload))
            finally:
                kernel32.GlobalUnlock(h_mem)
            if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
                kernel32.GlobalFree(h_mem)
                h_mem = None
                return {"ok": False, "error": _tr(self._lang, "Zápis do schránky selhal.", "Failed to set clipboard data.")}
            h_mem = None  # ownership transferred to OS
            return {"ok": True}
        except Exception as e:
            if h_mem:
                kernel32.GlobalFree(h_mem)
            return {"ok": False, "error": str(e)}
        finally:
            user32.CloseClipboard()

    def get_drive_diagnostics(self) -> Dict[str, Any]:
        lang = self._lang
        pcie_map = get_pcie_link_map()
        drives: List[Dict[str, Any]] = []
        if kernel32 is not None:
            mask = kernel32.GetLogicalDrives()
            for i in range(26):
                if mask & (1 << i):
                    letter = f"{chr(65 + i)}:\\"
                    if kernel32.GetDriveTypeW(letter) in (DRIVE_FIXED, DRIVE_REMOVABLE):
                        drives.append(query_drive_telemetry(letter, pcie_map=pcie_map, collect_diag=True))
        lines = [
            f"SSD Gentle Refresh v{VERSION} — " + _tr(lang, "Diagnostika disků", "Drive Diagnostics"),
            _tr(lang, f"Práva: {'Správce' if self._admin_mode else 'Standardní uživatel'}", f"Privileges: {'Administrator' if self._admin_mode else 'Standard user'}"),
            "=" * 64,
        ]
        for d in drives:
            if d.get("pcie_cur_gen") or d.get("pcie_max_gen"):
                cur_g = f"Gen{d['pcie_cur_gen'] or d['pcie_max_gen']}" + (f" x{d['pcie_cur_width']}" if d.get("pcie_cur_width") else "")
                max_g = f"Gen{d['pcie_max_gen']}" + (f" x{d['pcie_max_width']}" if d.get("pcie_max_width") else "") if d.get("pcie_max_gen") else ""
                pcie_s = f"{cur_g} (max {max_g})" if max_g else cur_g
            else:
                pcie_s = "—"
            lines.append(f"[{d['drive']}] {d['model'] or '?'} | Disk {d['phys_num']} | {d['bus_type'] or '?'} | {d['media_type'] or '?'} | {d['sector_fmt'] or '?'}")
            lines.append(f"  PCIe: {pcie_s} | Temp: {d['temp_c']} C (src={d['temp_source'] or 'none'}, sensors={d['sensors_c']}, warn={d['warn_temp_c']}, crit={d['crit_temp_c']})")
            if any(d.get(k) is not None for k in ("health_pct", "pct_used", "tb_read", "tb_written", "power_on_hours", "power_cycles")):
                lines.append(
                    f"  Health: {d['health_pct']}% | used={d['pct_used']}% | spare={d['avail_spare']}% (thr={d['avail_spare_thresh']}%) | TBR={d['tb_read']} TB | TBW={d['tb_written']} TB | cycles={d['power_cycles']} | unsafe={d['unsafe_shutdowns']} | media_err={d['media_errors']} | err_log={d['error_log_entries']} | POH={d['power_on_hours']} h | crit_warn={d['crit_warning']}"
                )
            for pl in d.get("diag_probes", []):
                lines.append(f"    - {pl}")
            lines.append("-" * 64)
        return {"ok": True, "report": "\n".join(lines), "drives": drives}

    def refresh_telemetry(self, path_or_drive: str) -> Dict[str, Any]:
        drives = get_local_drives_info()
        active = None
        letter = get_local_drive_letter(path_or_drive) if path_or_drive else None
        if letter:
            target_root = letter + "\\"
            target_root=(resolve_volume_info(path_or_drive).get('real_root') or '').upper()
            for d in drives:
                if d["drive"].upper() == target_root:
                    active = d
                    break
        if active is None and drives and not path_or_drive:
            active = drives[0]
        return {"drives": drives, "active": active}

    def browse_folder(self, current_path: str) -> Optional[str]:
        if self._window is None:
            return None
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            folder_const = dlg_type.FOLDER if dlg_type is not None else webview.FOLDER_DIALOG
            init_dir = current_path if (current_path and os.path.exists(current_path)) else "C:\\"
            res = self._window.create_file_dialog(folder_const, directory=init_dir)
            if res and len(res) > 0:
                return os.path.normpath(res if isinstance(res, str) else res[0])
        except Exception:
            pass
        return None

    def open_app_folder(self) -> Dict[str, Any]:
        try:
            os.startfile(self._data_dir)
            return {"ok": True}
        except OSError as e:
            return {"ok": False, "error": str(e)}

    def _allow_without_point113(self):
        token=os.urandom(16).hex()
        with self._lock:
            self._point_question=token
            self._point_answer=None
        deadline=time.monotonic()+300
        try:
            while not self._stop_event.wait(.2) and time.monotonic()<deadline:
                with self._lock:
                    if self._closing:return False
                    if self._point_answer is not None:return self._point_answer
            return False
        finally:
            with self._lock:self._point_question=None

    def point_decision(self,token,proceed):
        with self._lock:
            if not token or token!=getattr(self,'_point_question',None) or self._point_answer is not None:return False
            self._point_answer=proceed is True
            return True

    def protection_target(self,target):
        try:
            if not os.path.isdir(target):raise ValueError('Target')
            vol=resolve_volume_info(os.path.abspath(target))
            info=self._ez_volume_info(vol)
            letter=get_local_drive_letter(vol.get('real_root') or target)
            sample=x_smart(letter)
            return dict(info,admin=self._admin_mode,health=wear113(sample),critical=x_health(sample))
        except Exception:return dict(error='Windows / SMART')

    def cancel_windows_check(self):
        with self._lock:
            if self._windows_cancel is None:return dict(ok=False)
            self._windows_cancel.set()
            return dict(ok=True)

    def windows_check(self,mode='info',deep=False):
        if mode not in ('info','check','properties','restore'):return dict(error='Mode')
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return dict(error='Busy')
            if mode in ('properties','restore') and self._opt20['diagnostic']:return dict(error='Diagnostics only')
            if not self._admin_mode:return dict(error=_tr(self._lang,'Spusť jako správce.','Run as administrator.'))
            self._starting=True
            if mode in ('check','info'):
                self._windows_cancel=threading.Event()
                _windows_checks.cancel=self._windows_cancel
        try:
            if mode in ('properties','restore'):
                name='SystemPropertiesProtection.exe' if mode=='properties' else 'rstrui.exe'
                root=system32_113()
                subprocess.Popen([os.path.join(root,name)],cwd=root)
                return dict(opened=True)
            out={}
            if mode=='check':
                def step(name):
                    if self._windows_cancel.is_set():raise StopRequested()
                checks113(dict(deep=deep is True),step,out)
                step('WinRE')
            else:
                meta=safe113(info113)
                if isinstance(meta,dict):out.update(meta)
                else:out['points']=None
            out['WinRE']=safe113(re113)
            return out
        except StopRequested:return dict(error=_tr(self._lang,'Kontrola přerušena.','Check cancelled.'))
        except Exception as exc:return dict(error=str(exc))
        finally:
            _windows_checks.cancel=None
            with self._lock:
                self._windows_cancel=None
                self._starting=False

    def ez_volume(self, target):
        path = str(target or '').strip()
        if re.fullmatch(r'[A-Za-z]:', path):
            path += '\\'
        if not path or not os.path.isdir(path):
            return {'error': _tr(self._lang,'Vyber existující složku.','Select an existing folder.')}
        volume=resolve_volume_info(os.path.abspath(path))
        info=self._ez_volume_info(volume)
        if not info.get('error'):
            info['calibration']=profile12(self,volume,16)
        return info

    def _ez_volume_info(self, volume):
        windows = resolve_volume_info(WINDOWS_ROOT) if WINDOWS_ROOT else {}
        guid = str(volume.get('vol_guid') or '').upper()
        system_guid = str(windows.get('vol_guid') or '').upper()
        if not guid or not system_guid:
            return {'error': _tr(self._lang,'EZ nedokáže určit svazek. Zkontroluj cíl v Pro.',
                                 'EZ cannot identify this volume. Check the target in Pro.')}
        return {'system': guid == system_guid, 'guid': guid, 'root': volume.get('real_root','')}

    def toggle_pause(self,lba_only=False) -> Dict[str, Any]:
        with self._lock:
            if lba_only and self._job_kind!=(lba_only if lba_only in ("sample","benchmark") else "lba"):return dict(ok=False)
            if not self._running or self._job_kind == "trim":
                return {"ok": False, "paused": False}
            if self._pause_event.is_set():
                self._pause_event.clear()
                if self._pause_started_at is not None:
                    self._paused_accum_s += max(0.0, time.perf_counter() - self._pause_started_at)
                    self._pause_started_at = None
                self._status = _tr(self._lang, "Pokračuji v operaci...", "Resuming operation...")
                paused_now = False
            else:
                self._pause_event.set()
                self._pause_started_at = time.perf_counter()
                self._status = _tr(self._lang, "Pozastaveno uživatelem...", "Paused by user...")
                paused_now = True
        if paused_now:
            self._emit_log(_tr(self._lang, "[PAUZA] Operace pozastavena (stiskni Pokračovat).\n", "[PAUSED] Operation paused (click Resume).\n"), "warn")
        else:
            self._emit_log(_tr(self._lang, "[POKRAČOVÁNÍ] Operace obnovena.\n", "[RESUMED] Operation resumed.\n"), "info")
        return {"ok": True, "paused": paused_now}

    def stop_job(self,lba_only=False) -> Dict[str, Any]:
        with self._lock:
            if lba_only and self._job_kind!=(lba_only if lba_only in ("sample","benchmark") else "lba"):return dict(ok=False)
            if not self._running:
                return {"ok": False}
            if self._pause_started_at is not None:
                self._paused_accum_s += max(0.0, time.perf_counter() - self._pause_started_at)
                self._pause_started_at = None
            if self._job_kind == "trim":
                self._status = _tr(self._lang, "Zastavuji TRIM (čekám na odpověď systému)...", "Stopping TRIM (waiting for OS response)...")
            else:
                self._status = _tr(self._lang, "Zastavuji bezpečně po dokončení aktuální operace...", "Stopping safely after current operation...")
        self._stop_event.set()
        self._pause_event.clear()
        self._terminate_active_trim(force_kill=False)
        return {"ok": True}

    def run_trim(self, target_path: str) -> Dict[str, Any]:
        if self._opt20['diagnostic']:return {'ok':False,'error':_tr(self._lang,'Jen diagnostika','Diagnostics only')}
        with self._lock:
            if self._opt20['diagnostic']:return {'ok':False,'error':'Diagnostics only'}
            if self._running or self._starting or self._closing or self._probing:
                return {"ok": False, "error": _tr(self._lang, "Jiná operace už běží.", "Another operation is already running.")}
            self._starting = True
        try:
            return self._run_trim_inner(target_path)
        finally:
            with self._lock:
                self._starting = False

    def _run_trim_inner(self, target_path: str) -> Dict[str, Any]:
        clean_t = str(target_path or "").strip()
        if re.match(r"^[A-Za-z]:$", clean_t):
            clean_t += "\\"
        vol_info = resolve_volume_info(clean_t) if clean_t else {}
        real_r_t = str(vol_info.get("real_root") or "")
        drive = get_local_drive_letter(real_r_t or clean_t) if clean_t else None
        if drive and real_r_t and os.path.normpath(real_r_t).rstrip("\\").upper() != drive.upper():
            drive = None
        if not drive or not real_r_t or vol_info.get("drive_type") == 4 or vol_info.get("final_path")=="":
            return {
                "ok": False,
                "error": _tr(self._lang, "TRIM (defrag /L) vyžaduje lokální oddíl s písmenem disku (např. C:\\, nikoli UNC cestu).", "TRIM (defrag /L) requires a local volume with a drive letter (e.g. C:\\, not a UNC path)."),
            }
        fs_t = (vol_info.get("fs_type") or "").upper()
        if fs_t != "NTFS":
            return {
                "ok": False,
                "error": _tr(self._lang, f"TRIM (defrag /L) vyžaduje souborový systém NTFS (zjištěno {fs_t}).", f"TRIM (defrag /L) requires NTFS filesystem (detected {fs_t})."),
            }
        if not self._admin_mode:
            return {
                "ok": False,
                "error": _tr(self._lang, "Příkaz defrag /L vyžaduje spuštění programu jako Správce.", "defrag /L requires running the program as Administrator."),
            }
        try:
            with closing(x_db(self)) as db:
                if not queue_volume(vol_info) or active_hold(db,x_disk_id(vol_info)):
                    return dict(ok=False,error=_tr(self._lang,'TRIM blokován. Ověř svazek a alarmy.','TRIM blocked. Check volume and alerts.'))
        except (sqlite3.Error,OSError) as exc:return dict(ok=False,error=str(exc))
        phys_nums = vol_info.get("phys_nums") or []
        phys_num = phys_nums[0] if phys_nums else None
        h_disk_mutex, lock_ok, _busy_p = acquire_physical_disk_mutexes(phys_nums)
        if not lock_ok:
            return {
                "ok": False,
                "error": _tr(self._lang, f"Na fyzickém disku Disk {phys_num} ({drive}\\) už běží jiná instance SSD Gentle Refresh.", f"Another SSD Gentle Refresh instance is already running on physical Disk {phys_num} ({drive}\\)."),
            }
        aborted_closing = False
        trim_start_err: Optional[BaseException] = None
        with self._lock:
            if self._closing:
                aborted_closing = True
            else:
                self._running = True
                self._active_disk_mutex = h_disk_mutex
                self._active_disk_phys = phys_num
                self._job_kind = "trim"
                self._status = _tr(self._lang, f"Spouštím TRIM na jednotce {drive}...", f"Starting TRIM on volume {drive}...")
                self._current_file = f"defrag {drive} /L /U /V"
                self._progress = self._empty_progress()
                self._progress["mode"] = "indeterminate"
                self._stop_event.clear()
                self._pause_event.clear()
                try:
                    t = threading.Thread(target=self._worker_trim, args=(drive,dict(vol_info)), daemon=True)
                    self._worker_thread = t
                    t.start()
                except BaseException as e_trim:
                    trim_start_err = e_trim
                    self._worker_thread = None
                    self._running = False
                    self._job_kind = ""
                    self._current_file = ""
                    self._active_disk_mutex = None
                    self._active_disk_phys = None
                    self._status = _tr(self._lang, f"Chyba spuštění TRIM: {e_trim}", f"Failed to start TRIM: {e_trim}")
        if aborted_closing:
            release_physical_disk_mutex(h_disk_mutex)
            return {"ok": False, "error": _tr(self._lang, "Aplikace se právě ukončuje.", "Application is shutting down.")}
        if trim_start_err is not None:
            release_physical_disk_mutex(h_disk_mutex)
            set_prevent_sleep(False)
            if not isinstance(trim_start_err, Exception):
                raise trim_start_err
            return {
                "ok": False,
                "error": _tr(
                    self._lang,
                    f"Nepodařilo se spustit vlákno TRIM: {trim_start_err}",
                    f"Failed to start TRIM thread: {trim_start_err}",
                ),
            }
        return {"ok": True, "drive": drive}

    def poll_state(self, last_graph_ver: int = -1) -> Dict[str, Any]:
        with self._lock:
            logs = self._pending_logs
            self._pending_logs = []
            send_graph = self._graph_ver != last_graph_ver
            summary = {
                "total_pts": self._stat_total_pts,
                "in_graph": len(self._graph_points),
                "min_avg": round(self._stat_avg_min, 0) if self._stat_avg_min is not None else None,
                "mean_avg": round(self._stat_avg_sum / self._stat_avg_cnt, 0) if self._stat_avg_cnt > 0 else None,
                "max_avg": round(self._stat_avg_max, 0) if self._stat_avg_max is not None else None,
                "min_p5": round(self._stat_p5_min, 0) if self._stat_p5_min is not None else None,
                "mean_after": round(self._stat_after_sum / self._stat_after_cnt, 0) if self._stat_after_cnt > 0 else None,
                "after_cnt": self._stat_after_cnt,
            }
            payload: Dict[str, Any] = {
                "running": self._running,
                "paused": self._pause_event.is_set(),
                "point_question":getattr(self,'_point_question',None),
                "job_kind": self._job_kind,
                "status": self._status,
                "current_file": self._current_file,
                "stats": dict(self._stats),
                "logs": logs,
                "graph_ver": self._graph_ver,
                "threshold": self._threshold,
                "target_label": self._target_label,
                "summary": summary,
                "csv_rows": self._csv_row_count,
                "dry_queue": self._dry_queue_summary_locked(),
                "dry_queue_ver": self._dry_queue_ver,
                "avg_only": self._avg_only,
                "progress": dict(self._progress),
            }
            if send_graph:
                payload["points"] = [dict(p) for p in self._graph_points]
        return payload

    def get_history(self, limit: int = 400) -> Dict[str, Any]:
        total = 0
        if not os.path.exists(self._log_path):
            return {"ok": True, "rows": [], "total": 0, "exists": False}
        try:
            lim = max(1, min(5000, int(limit)))
        except (ValueError, TypeError):
            lim = 400
        tail: "deque[Dict[str, Any]]" = deque(maxlen=lim)
        try:
            with open(self._log_path, "r", encoding="utf-8-sig") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                        if not isinstance(rec, dict):
                            continue
                        total += 1
                        tail.append(rec)
                    except (ValueError, TypeError):
                        continue
            rows = list(tail)
            rows.reverse()
            return {"ok": True, "rows": rows, "total": total, "exists": True}
        except OSError as e:
            return {"ok": False, "error": str(e), "rows": [], "total": 0, "exists": True}

    def delete_history(self,confirmed=False) -> Dict[str, Any]:
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze smazat historii.", "Cannot delete history while a job is running.")}
            if not os.path.exists(self._log_path):
                return {"ok": True, "message": _tr(self._lang, "Žádný .jsonl log neexistuje.", "No .jsonl log file exists.")}
            try:
                path=Path(self._log_path)
                if (confirmed is not True or path.name!='ssd_gentle_refresh_log.jsonl'
                        or path.parent.resolve()!=Path(self._data_dir).resolve()
                        or path.is_symlink() or path.resolve()!=path.absolute() or not path.is_file()):
                    return dict(ok=False,error=_tr(self._lang,'Potvrď přesun historie do zálohy.','Confirm archiving history.'))
                pending={}
                load_done_log(str(path),0,True,pending)
                if pending:return dict(ok=False,error=_tr(self._lang,'Nejdřív ověř soubor: ','Verify file first: ')+next(iter(pending))[0])
                backup=path.with_name(path.name+'.'+uuid.uuid4().hex+'.bak')
                path.rename(backup)
            except OSError as e:
                return {"ok": False, "error": str(e)}
        self._emit_log(_tr(self._lang, f"[LOG] Záloha historie: {backup}\n", f"[LOG] History backup: {backup}\n"), "warn")
        return {"ok": True, "message": _tr(self._lang, f"Historie přesunuta do {backup}", f"History moved to {backup}")}

    def export_csv(self) -> Dict[str, Any]:
        with self._csv_lock:
            has_stream = os.path.exists(self._tmp_csv_path) and self._csv_row_count > 0
        if not has_stream:
            return {"ok": False, "error": _tr(self._lang, "Zatím nejsou k dispozici žádná naměřená data.", "No measurement data available yet.")}
        if self._window is None:
            return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            save_const = dlg_type.SAVE if dlg_type is not None else webview.SAVE_DIALOG
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            res = self._window.create_file_dialog(
                save_const,
                save_filename=f"ssd_mereni_{ts}.csv",
                file_types=(_tr(self._lang, "CSV tabulka (*.csv)", "CSV spreadsheet (*.csv)"), _tr(self._lang, "Všechny soubory (*.*)", "All files (*.*)")),
            )
            if not res:
                return {"ok": False, "cancelled": True}
            dest = res if isinstance(res, str) else res[0]
            if not dest.lower().endswith(".csv"):
                dest += ".csv"
            with self._csv_lock:
                if self._active_csv_file is not None:
                    try:
                        self._active_csv_file.flush()
                    except OSError:
                        pass
                shutil.copyfile(self._tmp_csv_path, dest)
            return {"ok": True, "path": dest}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def save_png_data(self, data_url: str) -> Dict[str, Any]:
        if not isinstance(data_url, str) or len(data_url) > 50 * 1024 * 1024 or not data_url.startswith("data:image/png;base64,"):
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        try:
            png_bytes = base64.b64decode(data_url.split(",", 1)[1], validate=True)
        except Exception:
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        if len(png_bytes) < 8 or png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        if self._window is None:
            return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            save_const = dlg_type.SAVE if dlg_type is not None else webview.SAVE_DIALOG
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            res = self._window.create_file_dialog(
                save_const,
                save_filename=f"ssd_graf_{ts}.png",
                file_types=(_tr(self._lang, "PNG obrázek (*.png)", "PNG image (*.png)"),),
            )
            if not res:
                return {"ok": False, "cancelled": True}
            dest = res if isinstance(res, str) else res[0]
            if not dest.lower().endswith(".png"):
                dest += ".png"
            with open(dest, "wb") as f:
                f.write(png_bytes)
            return {"ok": True, "path": dest}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # ---------------- Worker vlákna ----------------

    @_guard_worker1322
    def _worker_trim(self, drive: str, expected=None) -> None:
        self._emit_log("\n" + "=" * 86 + "\n", "header")
        lang = self._lang
        final_txt = ""
        rc: Optional[int] = None
        proc: Optional[subprocess.Popen] = None
        if self._stop_event.is_set() or self._closing:
            self._release_active_disk_mutex()
            with self._lock:
                self._worker_thread = None
                self._running = False
                self._job_kind = ""
                self._status = _tr(lang, "TRIM přerušen.", "TRIM cancelled.")
            return
        defrag_exe=os.path.join(system32_113(),'defrag.exe')





        self._emit_log(_tr(lang, f"Spouštím TRIM: {defrag_exe} {drive} /L /U /V\n", f"Running TRIM: {defrag_exe} {drive} /L /U /V\n"), "header")
        set_prevent_sleep(True)
        try:
            oem_cp_num = kernel32.GetOEMCP() if kernel32 is not None else 65001
            oem_cp = "utf-8" if oem_cp_num == 65001 else f"cp{oem_cp_num}"
            try:
                codecs.lookup(oem_cp)
            except LookupError:
                oem_cp = "utf-8"
            current=resolve_volume_info(drive+'\\')
            if not _trim_volume1322(current,expected or {},drive):raise ValueError('TRIM volume changed')
            with closing(x_db(self)) as db:
                if active_hold(db,x_disk_id(current)):raise ValueError('TRIM blocked')
            proc = subprocess.Popen(
                [defrag_exe, drive, "/L", "/U", "/V"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
            )
            with self._trim_lock:
                self._active_trim_proc = proc
            if self._stop_event.is_set():
                self._terminate_active_trim()
            assert proc.stdout is not None
            for raw_line in proc.stdout:
                line = raw_line.decode(oem_cp, errors="replace")
                self._emit_log(line, "info")
            rc = proc.wait()
            if self._stop_event.is_set():
                self._emit_log(_tr(lang, f"[TRIM PŘERUŠEN] defrag na {drive} byl ukončen uživatelem.\n", f"[TRIM CANCELLED] defrag on {drive} was terminated by user.\n"), "warn")
                final_txt = _tr(lang, f"TRIM na {drive} přerušen.", f"TRIM on {drive} cancelled.")
            elif rc == 0:
                self._emit_log(_tr(lang, f"[TRIM DOKONČEN] Jednotka {drive} byla úspěšně oříznuta.\n", f"[TRIM COMPLETE] Volume {drive} trimmed successfully.\n"), "ok")
                final_txt = _tr(lang, f"TRIM na {drive} dokončen.", f"TRIM on {drive} complete.")
            else:
                self._emit_log(_tr(lang, f"[TRIM CHYBA] defrag skončil s kódem {rc}.\n", f"[TRIM ERROR] defrag exited with code {rc}.\n"), "err")
                final_txt = _tr(lang, f"TRIM na {drive} skončil s chybou ({rc}).", f"TRIM on {drive} failed ({rc}).")
        except Exception as e:
            self._emit_log(_tr(lang, f"[TRIM CHYBA] {e}\n", f"[TRIM ERROR] {e}\n"), "err")
            final_txt = _tr(lang, f"Chyba TRIM: {e}", f"TRIM error: {e}")
        finally:
            if proc is not None:
                try:
                    if proc.poll() is None:
                        proc.terminate()
                        proc.wait(timeout=2.0)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
                try:
                    if proc.stdout is not None:
                        proc.stdout.close()
                except Exception:
                    pass
            with self._trim_lock:
                self._active_trim_proc = None

            self._release_active_disk_mutex()
            with self._lock:
                self._worker_thread = None
                self._running = False
                self._job_kind = ""
                self._status = final_txt
                self._current_file = ""
                if (not self._stop_event.is_set()) and (('rc' in locals()) and rc == 0):
                    self._progress["mode"] = "done"
                    self._progress["pct"] = 100.0
                    self._progress["cur_phase"] = _tr(lang, "Dokončeno", "Done")
                else:
                    self._progress["mode"] = "done"
                    self._progress["pct"] = 0.0
                    self._progress["cur_phase"] = _tr(lang, "Přerušeno", "Stopped")
                self._progress["cur_file_pct"] = None
                self._progress["eta_s"] = None



# ======================================================================================
# Moderní Windows 11 Fluent WebView2 rozhraní (Dark / Light režim, 100 % offline)
# ======================================================================================
