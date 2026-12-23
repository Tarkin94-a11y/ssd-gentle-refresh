# Windows integrity checks intentionally have no repair or restore action.
def system32_113():
    name=ctypes.create_unicode_buffer(32768)
    if not 0<ctypes.windll.kernel32.GetSystemDirectoryW(name,len(name))<len(name):
        raise OSError('System32')
    return name.value

def run113(exe,args,timeout):
    root=system32_113()
    env=os.environ.copy()
    env['PSModulePath']=os.path.join(root,r'WindowsPowerShell\v1.0\Modules')
    p=subprocess.run([os.path.join(root,exe),*args],cwd=root,env=env,stdin=subprocess.DEVNULL,
                     stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,creationflags=CREATE_NO_WINDOW)
    return p.returncode,p.stdout

def ps113(code,timeout=60):
    script="$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';$WarningPreference='SilentlyContinue';[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);"+code
    rc,raw=run113(r'WindowsPowerShell\v1.0\powershell.exe',['-NoProfile','-NonInteractive','-NoLogo','-Command',script],timeout)
    if rc:raise OSError('PowerShell')
    return json.loads(raw.decode('utf-8-sig').strip())

def text113(raw):
    import unicodedata
    text=raw.decode('utf-16-le' if raw.startswith(b'\xff\xfe') or b'\x00' in raw else 'oem','replace')
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(c)).split())

def sfc113():
    rc,raw=run113('sfc.exe',['/verifyonly'],7200)
    text=text113(raw)
    if rc==0 and ('windows resource protection did not find any integrity violations' in text or
        re.search(r'ochrana (?:prostredku|zdroju)(?: systemu)? windows (?:nenasla|nezjistila|nenalezla) zadne (?:poruseni|naruseni) (?:integrity|celistvosti)',text)):return 'OK'
    if 'found integrity violations' in text or 'found corrupt files' in text or re.search(r'windows (?:nasla|zjistila|nalezla) (?:poruseni integrity|poskozene)',text):return 'ISSUE'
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
$r=@{points=$null;vss=$null;free=$null;policy=$false;disabled=$false}
try{
 $p=@(Get-ComputerRestorePoint|Sort-Object SequenceNumber -Descending)
 $r.points=$p.Count
 if($p.Count){$r.id=[int]$p[0].SequenceNumber;$r.last=[string]$p[0].CreationTime}
}catch{}
try{
 $r.policy=((Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore' -Name DisableSR -ErrorAction SilentlyContinue).DisableSR -eq 1)
 $r.disabled=((Get-Service VSS).StartType -eq 'Disabled')
}catch{}
try{
 $vol=Get-WmiObject Win32_Volume -Filter ("DriveLetter='"+$env:SystemDrive+"'")
 $r.free=[math]::Round($vol.FreeSpace/1GB,2)
 $shadow=@(Get-WmiObject Win32_ShadowStorage|Where-Object {([wmi]$_.Volume).DeviceID -eq $vol.DeviceID})
 if($shadow.Count){
  $s=$shadow[0]
  $r.vss=[math]::Round($s.UsedSpace/1GB,2)
  if($s.MaxSpace -lt [int64]::MaxValue){$r.max=[math]::Round($s.MaxSpace/1GB,2)}
  $r.storageFree=[math]::Round(([wmi]$s.DiffVolume).FreeSpace/1GB,2)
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
    except Exception:return 'UNKNOWN'

def checks113(opt,step,record):
    for key,fn in [('SFC',sfc113),('DISM /'+('ScanHealth' if opt.get('deep') else 'CheckHealth'),lambda:dism113(opt.get('deep')))]:
        step(key)
        record[key]=safe113(fn)
    return all(v=='OK' for v in record.values())

def windows113(session,plan,post,step,lang):
    tr=lambda a,b:_tr(lang,a,b)
    data=session.data.setdefault('windows113',{})
    row=data['after' if post else 'before']={}
    if plan.get('after' if post else 'before'):
        if not checks113(plan,step,row) and not post:
            raise MoveSafetyStop(tr('Kontrola Windows není v pořádku nebo výsledek nelze ověřit. Zkontroluj SFC a DISM.','Windows checks failed or are inconclusive. Check SFC and DISM.'))
    if plan.get('winre'):
        step('WinRE')
        row['WinRE']=safe113(re113)
        if row['WinRE']!='OK':session.log('WinRE není ověřeno.','WinRE is not confirmed.','warn')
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
    if not letter or not re.fullmatch('[A-Z]:',letter):return ''
    try:
        p=subprocess.run([os.path.join(os.environ['SystemRoot'],'System32','manage-bde.exe'),'-status',letter],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=8,creationflags=CREATE_NO_WINDOW)
        return p.stdout.decode('oem','replace').strip()[:2500]
    except Exception:return ''

def x_smart(letter):
    if not letter:return {}
    try:
        d=query_drive_telemetry(letter+'\\')
        return {k:d.get(k) for k in ('model','serial','temp_c','crit_warning','avail_spare','avail_spare_thresh','pct_used',
              'health_pct','tb_read','tb_written','power_on_hours','media_errors','unsafe_shutdowns','nand_writes')}
    except Exception:return {}

def telemetry_fault(sample):
    # Missing readings alone must not create a persistent hardware alarm.
    valid={k:v for k,v in sample.items() if type(v) in (float,int) and math.isfinite(v)}
    return x_health(valid)

def telemetry_message(sample,lang):
    if telemetry_fault(sample):return smart_warning(lang)
    return _tr(lang,'SMART nebo teplota nejsou dostupné. Chráněná operace zastavena. Ověř podporu telemetrie.',
                    'SMART or temperature unavailable. Protected operation stopped. Check telemetry support.')
