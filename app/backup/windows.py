import ctypes
import json
import os
import re
import subprocess
import tempfile
import threading
import time
from ctypes import wintypes as wt
from app.core.telemetry import query_drive_telemetry
from app.core.windows import CREATE_NO_WINDOW, MoveSafetyStop, StopRequested, _tr, kernel32

# Windows integrity checks intentionally have no repair or restore action.
def system32_113():
    name=ctypes.create_unicode_buffer(32768)
    if not 0<kernel32.GetSystemDirectoryW(name,len(name))<len(name):
        raise OSError('System32')
    if ctypes.sizeof(ctypes.c_void_p)==4:
        native=os.path.join(os.path.dirname(name.value),'Sysnative')
        if os.path.isdir(native):return native
    return name.value

_windows_checks=threading.local()

def _system_env132():
    root=system32_113()
    # Sysnative is visible to the WOW64 parent only.
    if os.path.basename(root).casefold()=='sysnative':
        root=os.path.join(os.path.dirname(root),'System32')
    windows = os.path.dirname(root)
    keep = ('TEMP','TMP','USERPROFILE','APPDATA','LOCALAPPDATA','ProgramData',
            'ProgramFiles','ProgramFiles(x86)','ProgramW6432','USERNAME','USERDOMAIN',
            'COMPUTERNAME','HOMEDRIVE','HOMEPATH','PROCESSOR_ARCHITECTURE','NUMBER_OF_PROCESSORS')
    env = {k: os.environ[k] for k in keep if k in os.environ}
    ps = os.path.join(root, r'WindowsPowerShell\v1.0')
    env.update(SystemRoot=windows, WINDIR=windows, SystemDrive=os.path.splitdrive(windows)[0],
               ComSpec=os.path.join(root, 'cmd.exe'), PATH=os.pathsep.join((root, windows, ps)),
               PSModulePath=os.path.join(ps, 'Modules'))
    return env

def _finish_child(child,deadline=None):
    if deadline is None:deadline=time.monotonic()+3
    if child.poll() is not None:return
    for stop in (child.terminate,child.kill):
        try:stop()
        except OSError:pass
        try:
            child.wait(timeout=max(0,min(1.5,deadline-time.monotonic())))
            return
        except subprocess.TimeoutExpired:pass
    if child.poll() is None:raise OSError('Timed out while stopping process')

def _managed_child(command,**params):
    # CREATE_SUSPENDED prevents one-file bootloaders from spawning outside the job.
    lib=ctypes.WinDLL('kernel32',use_last_error=True)
    ptr=ctypes.c_void_p
    u,b=wt.DWORD,wt.BOOL
    for name,result,args in (
        ('CreateJobObjectW',ptr,[ptr,wt.LPCWSTR]),
        ('CreateToolhelp32Snapshot',ptr,[u,u]),('OpenThread',ptr,[u,b,u]),
        ('SetInformationJobObject',b,[ptr,ctypes.c_int,ptr,u]),
        ('AssignProcessToJobObject',b,[ptr,ptr]),
        ('Thread32First',b,[ptr,ptr]),('Thread32Next',b,[ptr,ptr]),
        ('ResumeThread',u,[ptr]),('CloseHandle',b,[ptr]),
        ('TerminateJobObject',b,[ptr,u]),('QueryInformationJobObject',b,[ptr,ctypes.c_int,ptr,u,ptr])):
        fn=getattr(lib,name)
        fn.argtypes=args
        fn.restype=result
    job=ptr(lib.CreateJobObjectW(None,None))
    if not job.value:raise ctypes.WinError(ctypes.get_last_error())
    child=None
    try:
        # JOBOBJECT_EXTENDED_LIMIT_INFORMATION. LimitFlags follows two LARGE_INTEGERs.
        limits=ctypes.create_string_buffer(144 if ctypes.sizeof(ptr)==8 else 112)
        ctypes.c_uint32.from_buffer(limits,16).value=0x2000
        if not lib.SetInformationJobObject(job,9,limits,len(limits)):raise ctypes.WinError(ctypes.get_last_error())
        params['creationflags']=params.get('creationflags',0)|4
        child=subprocess.Popen(command,**params)
        if not lib.AssignProcessToJobObject(job,ptr(int(child._handle))):raise ctypes.WinError(ctypes.get_last_error())
        # Popen closes the primary thread handle. Only this process's initial thread exists.
        snapshot=ptr(lib.CreateToolhelp32Snapshot(4,0))
        if snapshot.value in (None,ptr(-1).value):raise ctypes.WinError(ctypes.get_last_error())
        try:
            entry=(ctypes.c_uint32*7)()
            entry[0]=ctypes.sizeof(entry)
            found=lib.Thread32First(snapshot,ctypes.byref(entry))
            while found and entry[3]!=child.pid:
                entry[0]=ctypes.sizeof(entry)
                found=lib.Thread32Next(snapshot,ctypes.byref(entry))
            if not found:raise OSError('Missing startup thread')
            thread=ptr(lib.OpenThread(2,False,entry[2]))
            if not thread.value:raise ctypes.WinError(ctypes.get_last_error())
            try:
                if lib.ResumeThread(thread)!=1:raise OSError('Cannot resume child')
            finally:lib.CloseHandle(thread)
        finally:lib.CloseHandle(snapshot)
        child._sgr_job=(lib,job)
        return child
    except BaseException:
        lib.CloseHandle(job)
        if child is not None:_finish_child(child)
        raise

def _finish_group(child):
    deadline=time.monotonic()+3
    group=vars(child).pop('_sgr_job',None)
    if group:
        lib,job=group
        try:
            lib.TerminateJobObject(job,1)
            counters=(ctypes.c_uint32*12)()
            end=deadline-1.5
            while lib.QueryInformationJobObject(job,1,ctypes.byref(counters),ctypes.sizeof(counters),None) and counters[10] and time.monotonic()<end:
                time.sleep(.025)
        finally:lib.CloseHandle(job)
    _finish_child(child,deadline)

def _detach_group(child):
    group=vars(child).pop('_sgr_job',None)
    if not group:return
    lib,job=group
    try:
        # Clear JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE so a confirmed restarted GUI survives updater exit.
        limits=ctypes.create_string_buffer(144 if ctypes.sizeof(ctypes.c_void_p)==8 else 112)
        if not lib.SetInformationJobObject(job,9,limits,len(limits)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        lib.CloseHandle(job)

def _diagnostic_text1324(raw):
    if raw.startswith((b'\xff\xfe',b'\xfe\xff')):return raw.decode('utf-16','replace')
    try:return raw.decode('utf-8-sig')
    except UnicodeDecodeError:return raw.decode('oem','replace')

def _stream_text1502(raw):
    if raw.startswith((b'\xff\xfe',b'\xfe\xff')):return raw.decode('utf-16','replace')
    if b'\x00' in raw:return raw.decode('utf-16-le','replace')
    return _diagnostic_text1324(raw)


def run113(exe,args,timeout,env_extra=None):
    root=system32_113()
    env=_system_env132()
    if env_extra:env.update(env_extra)
    command=[os.path.join(root,exe),*args]
    params=dict(cwd=root,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=CREATE_NO_WINDOW)
    event=getattr(_windows_checks,'cancel',None)
    if event is not None and event.is_set():raise StopRequested()
    deadline=time.monotonic()+timeout
    # Avoid pipe-reader threads hanging on inherited descriptors.
    with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
        params.update(stdout=output,stderr=errors)
        p=_managed_child(command,**params)
        try:
            while True:
                if event is not None and event.is_set():raise StopRequested()
                remaining=deadline-time.monotonic()
                if remaining<=0:raise subprocess.TimeoutExpired(command,timeout)
                try:
                    code=p.wait(timeout=min(.3,remaining))
                    if event is not None and event.is_set():raise StopRequested()
                    break
                except subprocess.TimeoutExpired:continue
        finally:_finish_group(p)
        output.seek(0)
        raw=output.read()
        if code:
            errors.seek(0)
            err=errors.read(4096)
            base=os.path.basename(exe).lower()
            if base=='powershell.exe':
                # PowerShell and a native subprocess can use different encodings.
                parts=(_diagnostic_text1324(b).strip() for b in (raw,err))
                raw='\n'.join(part for part in parts if part).encode('utf-8')
            elif base in ('sfc.exe','reagentc.exe') and err:
                parts=(_stream_text1502(b).strip() for b in (raw,err))
                raw='\n'.join(part for part in parts if part).encode('utf-8')
            elif err:
                raw+= (b'\n' if raw else b'')+err
        return code,raw

def ps113(code,timeout=60,env_extra=None):
    script="$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';$WarningPreference='SilentlyContinue';[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);"+code
    rc,raw=run113(r'WindowsPowerShell\v1.0\powershell.exe',['-NoProfile','-NonInteractive','-NoLogo','-Command',script],timeout,**({'env_extra':env_extra} if env_extra else {}))
    if rc:raise OSError('PowerShell '+str(rc)+' · '+_diagnostic_text1324(raw).strip()[:512])
    return json.loads(raw.decode('utf-8-sig').strip())

def text113(raw):
    import unicodedata
    if raw.startswith((b'\xff\xfe',b'\xfe\xff')):
        text=raw.decode('utf-16','replace')
    elif b'\x00' in raw:
        text=raw.decode('utf-16-le','replace')
    else:
        try:text=raw.decode('utf-8-sig')
        except UnicodeDecodeError:text=raw.decode('oem','replace')
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(c)).split())

def sfc113():
    rc,raw=run113('sfc.exe',['/verifyonly'],7200)
    text=text113(raw)
    if rc==0 and ('windows resource protection did not find any integrity violations' in text or
        re.search(r'ochrana (?:prostredku|zdroju)(?: systemu)? windows (?:nenasla|nezjistila|nenalezla) zadne (?:poruseni|naruseni) (?:integrity|celistvosti)',text)):return 'OK'
    if 'found integrity violations' in text or 'found corrupt files' in text or re.search(r'windows (?:nasla|zjistila|nalezla) (?:(?:poruseni|naruseni) (?:integrity|celistvosti)|poskozene)',text):return 'ISSUE'
    return 'UNKNOWN'

def dism113(deep):
    switch='ScanHealth' if deep else 'CheckHealth'
    result=ps113('$v=Repair-WindowsImage -Online -'+switch+';@{state=[string]$v.ImageHealthState;restart=[bool]$v.RestartNeeded}|ConvertTo-Json -Compress',7200)
    if result.get('restart'):return 'RESTART'
    return {'Healthy':'OK','Repairable':'ISSUE','NonRepairable':'ISSUE'}.get(result.get('state'),'UNKNOWN')

def re113():
    rc,raw=run113('reagentc.exe',['/info'],40)
    if rc:return 'UNKNOWN'
    result=re.search(r'windows re(?: status)?\s*:\s*(enabled|disabled|povoleno|zakazano|aktivni|neaktivni|povolen|zakazan)\b',text113(raw))
    if not result:return 'UNKNOWN'
    return 'OK' if result[1] in ('enabled','povoleno','aktivni','povolen') else 'OFF'

def info113():
    # Shadow storage is evidence of allocation, not proof of enabled System Restore.
    return ps113(r"""
$r=@{points=$null;vss=$null;free=$null;policy=$null;disabled=$null}
try{
 $p=@(Get-ComputerRestorePoint|Sort-Object SequenceNumber -Descending)
 $r.points=$p.Count
 if($p.Count){$r.id=[int]$p[0].SequenceNumber;$r.last=[string]$p[0].CreationTime}
}catch{}
try{
 $k='HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore'
 if(Test-Path -LiteralPath $k -ErrorAction Stop){
  $pol=Get-ItemProperty -LiteralPath $k -ErrorAction Stop
  $r.policy=([bool]$pol.PSObject.Properties['DisableSR'] -and $pol.DisableSR -eq 1)
 }else{$r.policy=$false}
}catch{}
try{
 $svc=Get-Service VSS -ErrorAction Stop
 $r.disabled=($svc.StartType -eq 'Disabled')
}catch{}
try{
 $vol=Get-WmiObject Win32_Volume -Filter ("DriveLetter='"+$env:SystemDrive+"'")
 if($null -ne $vol -and $null -ne $vol.FreeSpace){$r.free=[math]::Round($vol.FreeSpace/1GB,2)}
 if($null -ne $vol){
  $shadow=@(Get-WmiObject Win32_ShadowStorage|Where-Object {([wmi]$_.Volume).DeviceID -eq $vol.DeviceID})
  if($shadow.Count){
   $s=$shadow[0]
   if($null -ne $s.UsedSpace){$r.vss=[math]::Round($s.UsedSpace/1GB,2)}
   if($null -ne $s.MaxSpace -and $s.MaxSpace -lt [int64]::MaxValue){$r.max=[math]::Round($s.MaxSpace/1GB,2)}
   $dv=[wmi]$s.DiffVolume
   if($null -ne $dv -and $null -ne $dv.FreeSpace){$r.storageFree=[math]::Round($dv.FreeSpace/1GB,2)}
  }
 }
}catch{}
$r|ConvertTo-Json -Compress
""")

def point113():
    # No user-controlled text is interpolated into PowerShell.
    marker='SSD Gentle Refresh 11.3 '+os.urandom(8).hex()
    result=ps113(r"""
$label='"""+marker+r"""'
$old=@(Get-ComputerRestorePoint|ForEach-Object {$_.SequenceNumber})
Checkpoint-Computer -Description $label -RestorePointType MODIFY_SETTINGS
$p=@(Get-ComputerRestorePoint|Where-Object {$_.Description -eq $label -and $old -notcontains $_.SequenceNumber})
if($p.Count -ne 1){throw 'Restore point not verified'}
@{id=[int]$p[0].SequenceNumber;label=$label}|ConvertTo-Json -Compress
""",600)
    if result.get('label')!=marker or type(result.get('id'))!=int or result['id']<=0:raise ValueError('Restore point')
    return result

def exists113(point):
    if type(point.get('id'))!=int or not re.fullmatch(r'SSD Gentle Refresh 11\.3 [0-9a-f]{16}',point.get('label','')):return False
    result=ps113("$p=Get-ComputerRestorePoint -RestorePoint "+str(point['id'])+";@{id=[int]$p.SequenceNumber;label=[string]$p.Description}|ConvertTo-Json -Compress")
    return point==result

def safe113(fn,*args):
    try:return fn(*args)
    except StopRequested:raise
    except Exception:return 'UNKNOWN'

def checks113(opt,step,record):
    for key,fn in [('SFC',sfc113),('DISM /'+('ScanHealth' if opt.get('deep') else 'CheckHealth'),lambda:dism113(opt.get('deep')))]:
        step(key)
        record[key]=safe113(fn)
    return all(v=='OK' for v in record.values())

def windows113(session,plan,post,step,lang):
    previous=getattr(_windows_checks,'cancel',None)
    _windows_checks.cancel=getattr(session.api,'_stop_event',None)
    try:return _windows_plan113(session,plan,post,step,lang)
    finally:_windows_checks.cancel=previous

def _windows_plan113(session,plan,post,step,lang):
    tr=lambda a,b:_tr(lang,a,b)
    data=session.data.setdefault('windows113',{})
    row=data['after' if post else 'before']={}
    if plan.get('after' if post else 'before'):
        passed=checks113(plan,step,row)
        if not passed and not post:
            raise MoveSafetyStop(tr('Kontrola Windows není v pořádku nebo výsledek nelze ověřit. Zkontroluj SFC a DISM.','Windows checks failed or are inconclusive. Check SFC and DISM.'))
    if plan.get('winre'):
        step('WinRE')
        row['WinRE']=safe113(re113)
        if row['WinRE']!='OK':
            session.log('WinRE není ověřeno.','WinRE is not confirmed.','warn')
            if not post:raise MoveSafetyStop(tr('WinRE není ověřeno. Zkontroluj prostředí pro obnovení.','Windows RE not confirmed. Check the recovery environment.'))
    if plan.get('point'):
        key=tr('Bod obnovení','Restore point')
        if post and not data.get('point'):return all(v=='OK' for v in row.values())
        step(key)
        if post:
            point=data.get('point')
            row[key]=('#'+str(point['id'])+' OK') if point and safe113(exists113,point) is True else 'UNKNOWN'
        else:
            point=safe113(point113)
            if not isinstance(point,dict):
                row[key]='UNKNOWN'
                if session.api._allow_without_point113():
                    row[key]=tr('Neověřen · pokračování potvrzeno','Unverified · continuation confirmed')
                    return False
                raise MoveSafetyStop(tr('Nový bod nebyl ověřen. Zkontroluj ochranu systému a limit 24 hodin.','New restore point unverified. Check System Protection and the 24-hour limit.'))
            data['point']=point
            row[key]='#'+str(point['id'])+' OK'
    return all(v=='OK' or v.endswith(' OK') for v in row.values())



def x_bitlocker(letter):
    if not isinstance(letter,str) or not re.fullmatch('[A-Za-z]:',letter):return ''
    letter=letter.upper()
    try:
        p=subprocess.run([os.path.join(system32_113(),'manage-bde.exe'),'-status',letter],
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=8,creationflags=CREATE_NO_WINDOW)
        return '' if p.returncode else p.stdout.decode('oem','replace').strip()[:2500]
    except Exception:return ''

def x_smart(letter):
    if not letter:return {}
    try:
        d=query_drive_telemetry(letter+'\\')
        return {k:d.get(k) for k in ('model','serial','temp_c','crit_warning','avail_spare','avail_spare_thresh','pct_used',
              'health_pct','wear_uncertain','tb_read','tb_written','power_on_hours','media_errors','unsafe_shutdowns','nand_writes')}
    except Exception:return {}
