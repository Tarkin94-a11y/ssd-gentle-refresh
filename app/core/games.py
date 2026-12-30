import json
import os
import re
from app.analytics.budget import GAME_SCOPE_KEYS, GAME_VETO
from app.backup.windows import _system_env132, system32_113
from app.core.scanner import _inside_refresh_backup
from app.core.windows import (
    CLOUD_FILE_MASK, FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT,
    resolve_volume_info,
)

def game_selection(paths):
    """Return disjoint local roots and a common target for volume-bound operations."""
    if not isinstance(paths,list) or not paths:
        raise ValueError('Vyber složku / Select a folder')
    roots={}
    disk=None
    for raw in paths:
        if not isinstance(raw,str) or not re.match(r'^[A-Za-z]:[\\/]',raw) or ':' in raw[2:]:
            raise ValueError('Pouze místní složky / Local folders only')
        path=os.path.normpath(raw)
        key=os.path.normcase(path)
        if key in roots:continue
        if not os.path.isdir(path) or _inside_refresh_backup(path) or os.path.normcase(os.path.realpath(path))!=key:
            raise ValueError('Nedostupná nebo přesměrovaná složka / Missing or redirected folder: '+path)
        v=resolve_volume_info(path)
        guid=str(v.get('vol_guid') or '').upper()
        if not guid or v.get('is_subst') or v.get('drive_type') not in (2,3) or len(v.get('phys_nums',[]))!=1:
            raise ValueError('Pouze místní svazek / Local volume only')
        identity=(key[:2],guid,v['phys_nums'][0])
        if disk is not None and disk!=identity:
            raise ValueError('Vyber složky na jednom svazku. / Select folders on one volume.')
        disk=identity
        roots[key]=path
    kept=[]
    for key in sorted(roots,key=lambda k:(len(k),k)):
        if not any(key.startswith(parent.rstrip('\\')+'\\') for parent in kept):
            kept.append(key)
    paths=[roots[k] for k in kept]
    return dict(game_root=os.path.commonpath(paths),game_roots=paths)

def game_settings(cfg):
    root=cfg.get('game_root')
    return dict(game_root=root,game_roots=cfg.get('game_roots',[root] if root else []),
                **{k:bool(cfg.get(k,k!='game_archives')) for k in GAME_SCOPE_KEYS[2:]})

def game_options(cfg,target,apply=False):
    settings=game_settings(cfg)
    selection=game_selection(settings['game_roots'])
    if any(os.path.normcase(os.path.normpath(p))!=os.path.normcase(selection['game_root'])
           for p in (target,settings['game_root'] or '')):
        raise ValueError(GAME_VETO)
    settings.update(selection)
    if any(not os.path.basename(p) for p in settings['game_roots']) and not settings['game_archives']:
        raise ValueError('Celý disk vyžaduje filtr archivů. / Whole drive requires archive filter.')
    if (apply or settings['game_check']) and not game_guard(settings['game_roots']):
        raise ValueError('Zavři hry, klienty a aktualizace / Close games, launchers and updates')
    return settings

def game_private(path,opt=None):
    opt=opt or {}
    parts=set(os.path.normcase(path).replace('/','\\').lower().split('\\'))
    if parts & {'screenshots','cloud','shadercache'} or path.lower().endswith(('.log','.tmp','.part','.acf','.manifest')):
        return True
    if (opt.get('game_mods',True) or opt.get('safe')) and parts & {'mods','mod','workshop','plugins'}:
        return True
    return bool((opt.get('game_saves',True) or opt.get('safe')) and
                (parts & {'saves','savegames','savegame','saved','config','configs','settings','userdata','user data','profiles'}
                 or path.lower().endswith(('.sav','.save','.ini','.cfg','.json','.xml','.yaml','.db','.sqlite'))))

def game_dirs(root):
    if not root or not os.path.isabs(root) or root.startswith('\\\\'):return []
    try:
        if os.lstat(root).st_file_attributes & FILE_ATTRIBUTE_REPARSE_POINT:return []
        with os.scandir(root) as entries:
            dirs=[]
            for e in entries:
                try:
                    if e.is_dir(follow_symlinks=False) and not e.stat(follow_symlinks=False).st_file_attributes&(FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
                        dirs.append(e.path)
                        if len(dirs)>=1000:break
                except OSError:continue
            return dirs
    except OSError:return []

def game_library(extra=''):
    import winreg
    found={}
    def add(brand,path):
        if not isinstance(path,str) or not path or not re.match(r'^[a-zA-Z]:[\\/]',path) or not os.path.isdir(path):return
        path=os.path.normpath(path)
        if os.path.basename(path).lower() in ('launcher','directx','steamworks shared','redist','__installer','battle.net','ubisoft game launcher'):return
        if os.path.basename(path):found.setdefault(os.path.normcase(path),dict(name=os.path.basename(path),path=path,source=brand))
    def children(brand,folder):
        for p in game_dirs(folder):add(brand,p)
    def registry(hive,key,name):
        try:
            with winreg.OpenKey(hive,key) as k:return winreg.QueryValueEx(k,name)[0]
        except OSError:return ''
    def textfile(p):
        try:
            with open(p,encoding='utf-8-sig',errors='replace') as f:return f.read(2**20)
        except OSError:return ''
    pf=os.environ.get('ProgramFiles',r'C:\Program Files')
    pf86=os.environ.get('ProgramFiles(x86)',pf)
    steam=registry(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam','SteamPath') or os.path.join(pf86,'Steam')
    vdf=textfile(os.path.join(steam,'steamapps','libraryfolders.vdf'))
    for lib in [steam]+[s.replace('\\\\','\\') for s in re.findall(r'"path"\s+"([^"]+)"',vdf)]:
        children('Steam',os.path.join(lib,'steamapps','common'))
    epic=os.path.join(os.environ.get('ProgramData',r'C:\ProgramData'),r'Epic\EpicGamesLauncher\Data\Manifests')
    try:
        for name in os.listdir(epic)[:2000]:
            if name.endswith('.item'):
                try:add('Epic',json.loads(textfile(os.path.join(epic,name))).get('InstallLocation'))
                except (ValueError,TypeError,AttributeError):pass
    except OSError:pass
    for brand,folder in [('GOG','GOG Galaxy\\Games'),('Ubisoft','Ubisoft\\Ubisoft Game Launcher\\games'),('EA','EA Games'),
                         ('EA','Origin Games'),('Epic','Epic Games')]:
        for parent in (pf,pf86):children(brand,os.path.join(parent,folder))
    for base in (pf,pf86):
        for path in game_dirs(base):
            if os.path.isfile(os.path.join(path,'.build.info')):add('Battle.net',path)
    for sub,brand in [('GOG.com\\Games','GOG'),('Ubisoft\\Launcher\\Installs','Ubisoft')]:
        try:
            key='SOFTWARE\\WOW6432Node\\'+sub
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,key) as k:
                for i in range(min(winreg.QueryInfoKey(k)[0],1000)):
                    add(brand,registry(winreg.HKEY_LOCAL_MACHINE,key+'\\'+winreg.EnumKey(k,i),'path' if brand=='GOG' else 'InstallDir'))
        except OSError:pass
    if extra:
        if os.path.dirname(extra.rstrip('\\/')):add('+',extra)
        children('+',extra)
    return sorted(found.values(),key=lambda g:g['name'].lower())

def game_guard(root):
    # Best-effort process detection. Process query never includes user paths in the command.
    import subprocess
    try:
        exe=os.path.join(system32_113(),r'WindowsPowerShell\v1.0\powershell.exe')
        cmd="[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Process -ErrorAction SilentlyContinue | ForEach-Object {\"$($_.ProcessName)|$($_.Path)\"}"
        r=subprocess.run([exe,'-NoProfile','-NonInteractive','-Command',cmd],env=_system_env132(),timeout=10,capture_output=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        lines=[ln for ln in r.stdout.decode('utf-8-sig',errors='replace').lower().splitlines() if ln.strip()]
        entries=[(ln.split('|',1) if '|' in ln else ('',ln)) for ln in lines]
        paths=[p for _,p in entries if p]
        names={n for n,_ in entries if n}
        roots=[root] if isinstance(root,str) else root
        if not roots or not all(isinstance(p,str) and os.path.isabs(p) for p in roots):return False
        if not any(os.path.isabs(p) for p in paths) or any(p.startswith(os.path.normcase(folder).rstrip('\\')+'\\')
                            for folder in roots for p in paths):return False
        launchers=('steam.exe','epicgameslauncher.exe','eadesktop.exe','battle.net.exe','galaxyclient.exe','upc.exe','ubisoftconnect.exe','steamwebhelper.exe','xboxpcapp.exe','ealauncher.exe','rockstargameslauncher.exe','riotclientservices.exe')
        launcher_names={x[:-4] for x in launchers}
        if any(os.path.basename(p) in launchers for p in paths) or bool(names & launcher_names):return False
        for folder in roots:
            norm_folder=os.path.normpath(folder)
            steamapps=norm_folder
            while os.path.basename(steamapps) and os.path.basename(steamapps).lower()!='steamapps':
                parent=os.path.dirname(steamapps)
                if parent==steamapps:break
                steamapps=parent
            if os.path.basename(steamapps).lower()!='steamapps':steamapps=os.path.join(norm_folder,'steamapps')
            for name in ('downloading','temp'):
                folder_path=os.path.join(steamapps,name)
                try:
                    st=os.lstat(folder_path)
                    if st.st_file_attributes&(FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):return False
                    with os.scandir(folder_path) as entries:
                        if next(entries,None) is not None:return False
                except FileNotFoundError:continue
        return True
    except (OSError,subprocess.SubprocessError,KeyError):return False



# Fixed, disjoint stripes. Store the exact byte counts, never infer coverage from a coloured cell.
def survey_plan(total,sector,depth):
    if depth not in (25,200,1000,10000) or total<=0 or sector<=0 or total%sector:
        raise ValueError("Invalid survey geometry")
    if depth==10000:return [(0,total)]
    units=total//sector
    want=max(1,units*depth//10000)
    count=min(512,max(1,want*sector//1048576))
    result=[]
    for i in range(count):
        lo=i*units//count
        hi=(i+1)*units//count
        n=(i+1)*want//count-i*want//count
        start=lo+(hi-lo-n)//2
        result.append((start*sector,(start+n)*sector))
    return result
