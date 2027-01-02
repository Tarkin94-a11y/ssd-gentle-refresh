import ctypes
import json
import math
import os
import threading
import time
from ctypes import wintypes as wt
from pathlib import Path
from app.core.paths import check_pause_and_stop, display_path
from app.core.scanner import _inside_refresh_backup
from app.core.windows import (
    MIN_P5_BLOCK_BYTES, MoveSafetyStop, SourceModifiedError, StopRequested, _tr, kernel32,
)

# 9.19 – local diagnostics and protected operations
import sqlite3, fnmatch, html, statistics
from contextlib import closing

_X = threading.local()
METHOD_SWITCHES = {'replace': {'include_system': False, 'full_refresh': False, 'verify_move_sha': False, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': False, 'system_exclusions': False, 'hybrid_fallback': False, 'retry_locked': False, 'prefer_contiguous': False, 'verify_clusters': False}, 'hybrid': {'include_system': True, 'full_refresh': False, 'verify_move_sha': True, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': False, 'system_exclusions': False, 'hybrid_fallback': True, 'retry_locked': True, 'prefer_contiguous': True, 'verify_clusters': True}, 'move': {'include_system': True, 'full_refresh': False, 'verify_move_sha': True, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': False, 'system_exclusions': False, 'hybrid_fallback': False, 'retry_locked': True, 'prefer_contiguous': True, 'verify_clusters': True}, 'safe': {'include_system': True, 'full_refresh': False, 'verify_move_sha': True, 'avg_only': False, 'auto_trim': False, 'anti_jitter': True, 'thermal_guard': True, 'skip_onedrive': True, 'ignore_log': False, 'smart_guard': True, 'system_exclusions': True, 'hybrid_fallback': False, 'retry_locked': True, 'prefer_contiguous': True, 'verify_clusters': True}}

X_DEFAULTS = dict(calibrate12=True, pause12=False, auto_profile=True,min_age=0,long_term=False,auto_block=False, repeat_blocks=False, check_updates=False, auto_download=False, install_exit=False, skipped_release="", adaptive=False, selective=False, safe=False, diagnostic=False,
                  load=False, battery=True, low=False, delay=False, reboot=False,
                  schedule=False, rate=0, interval=0, hours=168, exclude="",
                  target="", auto=False, due=0, history=True, skip_low=False, stop_low=False)
EXCLUSION_GROUPS = {
    "db": [
        "*.edb",
        "*.sqlite*",
        "*.db",
        "*.db-*",
        "*.mdf",
        "*.ndf",
        "*.ldf",
        "*.mdb",
        "*.accdb",
        "*.db3",
        "*.wal",
        "*.sdf",
        "*.ibd",
        "*.dbf",
        "*.frm",
        "*.myd",
        "*.myi",
        "*.db3-*",
        "*.sqlite3-*"
    ],
    "vhd": [
        "*.vhd",
        "*.vhdx",
        "*.avhd",
        "*.avhdx",
        "*.vhds",
        "*.rct",
        "*.mrt"
    ],
    "vm": [
        "*.vmdk",
        "*.vdi",
        "*.vmem",
        "*.vmsn",
        "*.vmss",
        "*.vmx",
        "*.nvram",
        "*.vmsd",
        "*.vmrs",
        "*.vmcx",
        "*.vmgs",
        "*.vbox",
        "*.sav",
        "*.qcow",
        "*.qcow2",
        "*.vsv"
    ],
    "mail": [
        "*.pst",
        "*.ost"
    ],
    "browser": [
        "*\\appdata\\*\\mozilla\\*",
        "*\\appdata\\*\\google\\chrome\\*",
        "*\\microsoft\\edge\\user data\\*",
        "*\\bravesoftware\\*",
        "*\\opera software\\*",
        "*\\vivaldi\\user data\\*",
        "*\\chromium\\user data\\*"
    ],
    "registry": [
        "*.log",
        "*.log1",
        "*.log2",
        "ntuser.*",
        "usrclass.*",
        "*.regtrans-ms",
        "*.blf",
        "*.hiv",
        "*\\windows\\system32\\config\\*"
    ],
    "updates": [
        "*\\windows\\softwaredistribution\\*",
        "*\\windows\\winsxs\\temp\\*",
        "*\\windows\\system32\\catroot2\\*",
        "*\\microsoft\\windows\\deliveryoptimization\\cache\\*"
    ]
}

def selected_exclusions(config, safe=False):
    if safe or config.get('system_exclusions'):
        return list(EXCLUSION_GROUPS)
    selected=config.get('excluded_groups', [])
    if not isinstance(selected,list):
        return []
    return [key for key in EXCLUSION_GROUPS if key in selected]





X_STAGES = ('DISCOVERED','SCANNED','COPYING','VERIFIED','REPLACING','REPLACED','MOVING','FINAL_VERIFIED','COMPLETED')

def x_options(data):
    opt = dict(X_DEFAULTS)
    for k,v in opt.items():
        raw=data.get(k,v)
        if isinstance(v,bool):
            opt[k] = raw is True
        elif isinstance(v,int):
            opt[k] = max(0,int(raw))
        else:
            opt[k] = str(raw)[:16384]
    if opt['min_age']>36500:raise ValueError('0–36500 d')
    if opt['hours']<1 or opt['hours']>8760 or opt['rate']>100000 or opt['interval']>3650:
        raise ValueError('1–8760 h / 0–100000 MB/s / 0–3650 d')
    return opt

def x_excluded(path,opt):
    from app.core.games import game_private
    from app.core.launcher import game_sensitive12
    p=os.path.normcase(os.path.normpath(display_path(path))).lower()
    name=os.path.basename(p)
    if any(part.startswith('sgr20.update-') for part in Path(p).parts):
        return True
    if name.startswith(('sgr20.', 'ssd_gentle_refresh_', 'sgr-report-')) or _inside_refresh_backup(p):
        return True
    if opt.get('game_root'):
        if game_private(p,opt) or game_sensitive12(p):return True
        if not any(p.startswith(os.path.normcase(root).rstrip('\\')+'\\')
                   for root in opt.get('game_roots',[opt['game_root']])):return True
        if opt.get('game_archives') and not p.endswith(('.iso','.pak','.zip','.vpk','.ucas','.utoc','.ba2','.bsa','.rpf','.bundle','.arc','.big','.mpq','.forge','.dat','.bin','.assets')):return True
    patterns=[x.strip().lower().replace('/','\\') for x in opt['exclude'].replace(';','\n').splitlines() if x.strip()]
    for group in selected_exclusions(opt,opt['safe']):
        patterns.extend(EXCLUSION_GROUPS[group])
    for pat in patterns:
        if pat.startswith('.') and '\\' not in pat: pat='*'+pat
        if fnmatch.fnmatchcase(p,pat) or fnmatch.fnmatchcase(name,pat) or p.startswith(pat.rstrip('\\')+'\\'):
            return True
    return False

def x_bucket(n):
    return sum(n>=m*1048576 for m in (16,64,256,1024))

def x_reference(samples,manual):
    good=sorted(v for v in samples if v>0 and math.isfinite(v))
    return max(.01,round(good[int((len(good)-1)*.75)]*.50,2)) if len(good)>=5 else manual

def x_score(avg,p5,speeds,threshold,previous,repeated,busy):
    v=[s for s in speeds if s>=0] or [avg]
    def deficit(s,t): return max(0,min(1,1-s/max(.01,t)))
    score=30*deficit(avg,threshold)+20*deficit(p5,.6*threshold)+10*deficit(min(v),.6*threshold)
    score+=15*sum(s<threshold for s in v)/len(v)+15*deficit(avg,previous or avg)
    return min(100,max(0,round(score+10*bool(repeated)-10*bool(busy))))

def x_ranges(rows,limit,size,block):
    ranges=[]
    for offset,n,speed in rows:
        if n<min(block,MIN_P5_BLOCK_BYTES) or speed>=limit: continue
        if offset<0 or offset+n>size: raise ValueError('Invalid offset')
        if ranges and ranges[-1][1]==offset: ranges[-1][1]+=n
        else: ranges.append([offset,offset+n])
    return ranges

def x_clusters(ranges,size,cs):
    if not ranges or cs<=0: raise ValueError('No verified ranges')
    spans=[]
    for lo,hi in ranges:
        if type(lo)!=int or type(hi)!=int or not 0<=lo<hi<=size:
            raise ValueError('Invalid range')
        a,b=lo//cs,(hi+cs-1)//cs
        if spans and a<spans[-1][0]: raise ValueError('Invalid order')
        if spans and a<=spans[-1][1]: spans[-1][1]=max(b,spans[-1][1])
        else: spans.append([a,b])
    return spans

def x_clip(extents,spans):
    result=[]
    cursor=0
    for v,n,l in extents:
        if n<=0 or v<cursor or l<0: raise ValueError('Invalid extent')
        cursor=v+n
        for a,b in spans:
            if b<=v: continue
            if a>=cursor: break
            lo,hi=max(a,v),min(b,cursor)
            if hi>lo: result.append((lo,hi-lo,l+lo-v))
    if sum(n for v,n,l in result)!=sum(b-a for a,b in spans):
        raise SourceModifiedError('NTFS extents changed')
    return result

def x_disk_id(info):
    return str(info.get('vol_guid') or info.get('vol_serial') or info.get('real_root') or '').upper()

def queue_volume(info):
    # A drive letter alone is not a stable volume identity.
    if not (info.get('vol_guid') or info.get('vol_serial')):
        return ''
    return x_disk_id(info)

def queue_identity(c):
    fp=c.get('identity')
    return (isinstance(fp,list) and len(fp)==4 and all(isinstance(v,str) and v.isdecimal() for v in fp)
            and fp[1].strip('0')!='' and fp[2]==str(c.get('size')) and fp[3]==str(c.get('mtime_ns')))

def x_fingerprint(st):
    return [str(st.st_dev),str(st.st_ino),str(st.st_size),str(st.st_mtime_ns)]

def smart_warning(lang):
    return _tr(lang, 'SMART hlásí vážný problém. Před obnovou nejprve zálohuj data na jiný disk a proveď diagnostiku disku.',
               'SMART reports a serious problem. Back up your data to another drive and run drive diagnostics before refreshing.')

def x_health(d):
    return bool(d.get('crit_warning') or (d.get('media_errors') or 0)>0 or
                (d.get('avail_spare') is not None and d.get('avail_spare_thresh') is not None and
                 d['avail_spare']<=d['avail_spare_thresh']))

def wear113(d):
    # Prefer the lower estimate when a device reports both.
    values=[]
    for field in ('health_pct','pct_used'):
        v=d.get(field)
        if type(v) in (float,int) and math.isfinite(v):
            values.append(v if field=='health_pct' else 100-v)
    return max(0,min(values)) if values else None

def wear_note113(d,lang):
    h=wear113(d)
    if h is None or h>=70:return ''
    return _tr(lang,f'SMART · zbývající životnost {h:g} %. Odhad opotřebení. Ověř zálohu.',
               f'SMART · {h:g}% estimated life remaining. Check your backup.')

def warn_read113(api,sample,record):
    note=wear_note113(sample,getattr(api,'_lang','en'))
    if note and not record.get('wear_warning'):
        record['wear_warning']=note
        api._emit_log(note+'\n','warn')

def write_gate113(sample,confirmed,lang):
    if x_health(sample):raise MoveSafetyStop(smart_warning(lang))
    h=wear113(sample)
    if sample.get('wear_uncertain') and h is None:
        raise MoveSafetyStop(_tr(lang,'Neověřená životnost SSD (ATA 231 = 0). Zkontroluj disk nástrojem výrobce.','Unverified SSD life (ATA 231 = 0). Check the drive with the vendor utility.'))
    if h is not None and h<10:
        raise MoveSafetyStop(_tr(lang,'Pod 10 % životnosti je obnova zablokována.','Refresh is blocked below 10% remaining life.'))
    if h is not None and h<30 and confirmed is not True:
        raise MoveSafetyStop(_tr(lang,'Zbývá méně než 30 % životnosti. Znovu potvrď riziko.','Less than 30% remaining life. Confirm the risk again.'))

def x_unsafe(d):
    for k in ("temp_c","health_pct","pct_used","avail_spare","avail_spare_thresh","crit_warning","media_errors"):
        v=d.get(k)
        if v is not None and (type(v) not in (int,float) or not math.isfinite(v)):
            return True
    return x_health(d) or not 1 <= (d.get('temp_c') or 0) <= 115 or all(d.get(k) is None for k in ('pct_used','health_pct'))

def telemetry_fault(sample):
    # Missing readings alone must not create a persistent hardware alarm.
    valid={k:v for k,v in sample.items() if type(v) in (float,int) and math.isfinite(v)}
    return x_health(valid)

def telemetry_message(sample,lang):
    if telemetry_fault(sample):return smart_warning(lang)
    return _tr(lang,'SMART nebo teplota nejsou dostupné. Chráněná operace zastavena. Ověř podporu telemetrie.',
                    'SMART or temperature unavailable. Protected operation stopped. Check telemetry support.')


def guard_sample(sample, lang, *, writing, required, confirmed=None, on_unsafe=None):
    """Missing telemetry blocks protected operations. Wear limits apply only to writes."""
    if required and x_unsafe(sample):
        if on_unsafe is not None:
            on_unsafe(sample)
        raise MoveSafetyStop(telemetry_message(sample, lang))
    if writing:
        write_gate113(sample, confirmed, lang)


def x_power():
    data=ctypes.create_string_buffer(12)
    return bool(kernel32.GetSystemPowerStatus(data) and data.raw[0]==0)

def x_cluster_size(root):
    values=[wt.DWORD() for _ in range(4)]
    if not root or not kernel32.GetDiskFreeSpaceW(root,*(ctypes.byref(v) for v in values)): return 0
    return values[0].value*values[1].value

class XCounter(ctypes.Structure):
    _fields_=[('status',wt.DWORD),('value',ctypes.c_double)]
class XItem(ctypes.Structure):
    _fields_=[('name',wt.LPWSTR),('data',XCounter)]
class XLoad:
    def __init__(self,num):
        self.p=None
        self.q=ctypes.c_void_p()
        self.c={}
        self.num=str(num)
        self.at=0
        self.last={}
        if num is None:return
        try:
            self.p=ctypes.WinDLL('pdh')
            if self.p.PdhOpenQueryW(None,0,ctypes.byref(self.q)):return
            for key,metric in [('busy','% Idle Time'),('queue','Current Disk Queue Length'),
                               ('read_ms','Avg. Disk sec/Read'),('write_ms','Avg. Disk sec/Write'),
                               ('writes','Disk Write Bytes/sec'),('reads','Disk Read Bytes/sec')]:
                c=ctypes.c_void_p()
                if not self.p.PdhAddEnglishCounterW(self.q,'\\PhysicalDisk(*)\\'+metric,0,ctypes.byref(c)): self.c[key]=c
            self.p.PdhCollectQueryData(self.q)
        except (OSError,AttributeError):self.close()
    def sample(self,force=False):
        if not self.q.value or (not force and time.monotonic()-self.at<1):return self.last
        self.at=time.monotonic()
        result={}
        if self.p.PdhCollectQueryData(self.q):return {}
        for key,c in self.c.items():
            n,size=wt.DWORD(),wt.DWORD()
            args=(c,0x200,ctypes.byref(size),ctypes.byref(n))
            self.p.PdhGetFormattedCounterArrayW(*args,None)
            if not 0<size.value<8*1024**2:continue
            buf=ctypes.create_string_buffer(size.value)
            if self.p.PdhGetFormattedCounterArrayW(*args,buf):continue
            arr=ctypes.cast(buf,ctypes.POINTER(XItem))
            for i in range(min(n.value,len(buf)//ctypes.sizeof(XItem))):
                item=arr[i]
                if (item.name or '').split(' ')[0]!=self.num or item.data.status>1:continue
                v=item.data.value
                if math.isfinite(v):
                    result[key]=round(100-v if key=='busy' else v*(1000 if key.endswith('_ms') else 1),2)
                break
        self.last=result
        return result
    def close(self):
        if self.q.value:self.p.PdhCloseQuery(self.q)
        self.q=ctypes.c_void_p()

def x_busy(d):
    return d.get('queue',0)>=3 or (d.get('busy',0)>=90 and
        (max(d.get('read_ms',0),d.get('write_ms',0))>=15 or d.get('writes',0)>10**7))

def x_thread_priority(begin):
    return kernel32.SetThreadPriority(ctypes.c_void_p(-2),0x10000 if begin else 0x20000)

def x_check(stop,pause):
    run=getattr(_X,'run',None)
    if run and run.opt['battery'] and time.monotonic()>=run.power_at:
        run.power_at=time.monotonic()+2
        if x_power():
            run.log('Baterie • čekám na napájení','Battery • waiting for AC','warn')
            api=getattr(run,'api',None)
            start=time.perf_counter()
            if api:
                with api._lock:
                    paused=api._paused_accum_s+max(0,start-(api._pause_started_at or start))
            try:
                while x_power() or pause.is_set():
                    if stop.wait(.25):raise StopRequested()
            finally:
                run.power_at=0
                if api:
                    with api._lock:
                        end=time.perf_counter()
                        manual=api._paused_accum_s+max(0,end-(api._pause_started_at or end))-paused
                        api._paused_accum_s+=max(0,end-start-manual)

def x_throttle(n):
    r=getattr(_X,'run',None)
    if r and r.opt['rate']:
        r.deadline=max(time.monotonic()-.2,r.deadline)+n/(r.opt['rate']*1e6)
        while r.deadline>time.monotonic():
            check_pause_and_stop(r.api._stop_event,r.api._pause_event)
            if r.api._stop_event.wait(max(0,min(.1,r.deadline-time.monotonic()))):raise StopRequested()

def x_phase(stage,**extra):
    r=getattr(_X,'run',None)
    if r and r.current:r.phase(stage,**extra)

def x_json(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,default=str)

def db_guard131(fn):
    from functools import wraps
    @wraps(fn)
    def guarded(self,*args,**kwargs):
        try:return fn(self,*args,**kwargs)
        except (sqlite3.Error,OSError,ValueError,TypeError,AttributeError,KeyError,OverflowError) as exc:
            message='SSD Lab · '+str(exc)
            if fn.__name__ in ('lab_pending','lab_trend'):self._emit_log(message+'\n','warn')


            return dict(ok=False,error=message)
    return guarded

def read_temperature131(api,sample,record,limit):
    value=sample.get('temp_c')
    if type(value) not in (int,float) or not math.isfinite(value) or value<=0:
        if not record.get('thermal_unknown'):
            record['thermal_unknown']=_tr(api._lang,'Teplota není dostupná. Čtecí test pokračuje bez tepelné ochrany.','Temperature unavailable. Read test continues without thermal monitoring.')
            api._emit_log(record['thermal_unknown']+'\n','warn')
    elif value>=limit:raise ValueError('SMART / temperature')

_schema131_lock=threading.RLock()

def _history_float1324(token):
    # Reject both non-standard constants and JSON exponents outside float range.
    value=float(token)
    if not math.isfinite(value):raise ValueError('Non-finite history number')
    return value


def _history_dict132(raw):
    try:
        data=json.loads(raw,parse_constant=_history_float1324,parse_float=_history_float1324)
        return data if isinstance(data,dict) else None
    except (ValueError,TypeError,RecursionError):
        return None

_required1322={
    'calibration12':'disk block data','v4hold':'disk stamp reason sample',
    'runs':'id ts disk target mode data','files':'id run ts disk path size mtime avg p5 score lim after status extra',
    'journal':'id run path ts stage data closed','due':'id disk path due boot data done',
    'surveys':'device stamp updated body','plan':'id epoch config','integrity131':'disk stamp reason sample'}
def _schema_columns1322(db):
    return all(set(cols.split())<={r[1] for r in db.execute(f'pragma table_info({table})')}
               for table,cols in _required1322.items())

def _db_object1322(raw):
    obj=_history_dict132(raw)
    if obj is None:raise ValueError('Invalid database JSON object')
    return obj


def x_db(api):
    db=sqlite3.connect(os.path.join(api._data_dir,'sgr20.sqlite'),timeout=8)
    db.row_factory=sqlite3.Row
    try:
        with _schema131_lock:
            tables={r[0] for r in db.execute("select name from sqlite_master where type='table'")}
            indexes={r[0] for r in db.execute("select name from sqlite_master where type='index'")}
            ready=(not tables.intersection({'incident_legacy131','incident_pk132'}) and _schema_columns1322(db) and
                   {'by_path','by_run','j_open','by_due_file','by_incident'}<=indexes and
                   db.execute('pragma journal_mode').fetchone()[0]=='wal')
            if ready and {'v4hold','integrity131','runs','files','due','plan','journal','surveys','calibration12'}<=tables and not any(r['pk'] for r in db.execute('pragma table_info(integrity131)')):return db
            return _init_db131(db)
    except BaseException:
        db.close()
        raise

def _init_db131(db):
    existing={r[0] for r in db.execute("select name from sqlite_master where type='table'")}
    for table,cols in _required1322.items():
        if table in existing and not set(cols.split())<={r[1] for r in db.execute(f'pragma table_info({table})')}:
            raise sqlite3.DatabaseError('Incomplete SSD Lab schema: '+table)
    if db.execute('pragma journal_mode=WAL').fetchone()[0]!='wal':raise sqlite3.OperationalError('SQLite WAL unavailable')
    db.executescript("""
    BEGIN IMMEDIATE;
    CREATE TABLE IF NOT EXISTS calibration12(disk TEXT,block INTEGER,data TEXT,PRIMARY KEY(disk,block));
    CREATE TABLE IF NOT EXISTS v4hold(disk TEXT PRIMARY KEY,stamp TEXT,reason TEXT,sample TEXT);
    CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, ts INTEGER, disk TEXT, target TEXT, mode TEXT, data TEXT);
    CREATE TABLE IF NOT EXISTS files(id INTEGER PRIMARY KEY,run TEXT,ts INTEGER,disk TEXT,path TEXT,size INTEGER,mtime TEXT,avg REAL,p5 REAL,score INTEGER,lim REAL,after REAL,status TEXT,extra TEXT);
    CREATE INDEX IF NOT EXISTS by_path ON files(disk,path,ts);
    CREATE INDEX IF NOT EXISTS by_run ON files(run);
    CREATE TABLE IF NOT EXISTS journal(id INTEGER PRIMARY KEY,run TEXT,path TEXT,ts INTEGER,stage TEXT,data TEXT,closed INTEGER DEFAULT 0);
    CREATE INDEX IF NOT EXISTS j_open ON journal(closed,ts);
    CREATE TABLE IF NOT EXISTS due(id INTEGER PRIMARY KEY,disk TEXT,path TEXT,due INTEGER,boot TEXT,data TEXT,done INTEGER DEFAULT 0);
    CREATE INDEX IF NOT EXISTS by_due_file ON due(disk,path,done);
    CREATE TABLE IF NOT EXISTS surveys(device TEXT,stamp INTEGER,updated INTEGER,body TEXT,PRIMARY KEY(device,stamp));
    CREATE TABLE IF NOT EXISTS plan(id INTEGER PRIMARY KEY,epoch INTEGER,config TEXT);
    CREATE TABLE IF NOT EXISTS integrity131(disk TEXT,stamp TEXT,reason TEXT,sample TEXT);
    """)
    # Recheck the schema inside BEGIN IMMEDIATE. Preserve all independent incidents.
    if any(r['pk'] for r in db.execute('pragma table_info(integrity131)')):
        db.execute('alter table integrity131 rename to incident_migrate1322')
        db.execute('create table integrity131(disk TEXT,stamp TEXT,reason TEXT,sample TEXT)')
        db.execute('insert into integrity131 select disk,stamp,reason,sample from incident_migrate1322')
        db.execute('drop table incident_migrate1322')
    def import_incidents(table,where):
        db.execute(f"""INSERT INTO integrity131 SELECT s.disk,s.stamp,s.reason,s.sample FROM {table} s
            WHERE {where} AND NOT EXISTS (SELECT 1 FROM integrity131 t WHERE
            t.disk IS s.disk AND t.stamp IS s.stamp AND t.reason IS s.reason AND t.sample IS s.sample)""")
    if not _schema_columns1322(db):raise sqlite3.DatabaseError('Incomplete SSD Lab schema')
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='incident_pk132'").fetchone():
        import_incidents("incident_pk132","1")
        db.execute('drop table incident_pk132')
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='incident_legacy131'").fetchone():
        import_incidents("incident_legacy131","1")
        db.execute('drop table incident_legacy131')
    db.execute('CREATE INDEX IF NOT EXISTS by_incident ON integrity131(disk,stamp)')
    import_incidents("v4hold","s.reason IN ('SHA-256 mismatch','Mapping error / manual verification required')")
    db.execute("DELETE FROM v4hold WHERE reason IN ('SHA-256 mismatch','Mapping error / manual verification required')")
    db.commit()
    return db

def x_boot():

    return str(int(time.time()-kernel32.GetTickCount64()/1000))
