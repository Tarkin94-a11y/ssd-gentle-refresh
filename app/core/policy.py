"""Shared method, volume and queue rules. All inputs are job-local snapshots."""
import ctypes
import os
import re

from app.core.paths import _path_key
from app.core.safety import (
    EXCLUSION_GROUPS, METHOD_SWITCHES, queue_identity, queue_volume, selected_exclusions,
    x_disk_id, x_excluded,
)
from app.core.windows import (
    DRIVE_FIXED, METHOD_LABELS, MoveSafetyStop, SYSTEM_DRIVE_PREFIX, SYSTEM_MOVE_PATH_PREFIXES, _tr,
    ERROR_HANDLE_EOF, ImmovableFileError, is_valid_handle, kernel32,
)


def _require_verified_move(raw):
    raw.update(method='move', anti_jitter=True, verify_move_sha=True,
               thermal_guard=True, skip_onedrive=True)


def configure_method(raw, options, mode, admin, lang):
    """Normalize copies of the request and settings, retaining the requested UI method."""
    requested = str(raw.get('method', '' if raw.get('apply') else 'hybrid'))
    if raw.get('full4'):
        if (requested != 'safe' or options['selective'] or mode or raw.get('ez_defaults')
                or raw.get('full_refresh') or raw.get('data_only4')):
            raise ValueError(_tr(lang, 'V4 Full vyžaduje V4 bez výběru bloků v SSD Lab.',
                                 'V4 Full requires V4 without SSD Lab selective blocks.'))
        if not admin:
            raise ValueError(_tr(lang, 'Pro V4 Full spusť aplikaci jako správce.',
                                 'Run as administrator for V4 Full.'))
        raw['threshold'] = 1000  # Full never selects by speed.
    if requested not in METHOD_LABELS:
        raise ValueError(_tr(lang, 'Neznámá metoda. Vyber V1–V4.', 'Unknown method. Select V1–V4.'))
    if mode == 'VERIFY':
        options.update(selective=False, safe=False, history=True)
    else:
        options['safe'] = requested == 'safe'
        if options['safe']:
            raw.update(METHOD_SWITCHES['safe'], thermal_max_c=70)
        options['system_exclusions'] = bool(raw.get('system_exclusions'))
        options['excluded_groups'] = selected_exclusions(raw, options['safe'])
        options['smart_guard'] = bool(raw.get('smart_guard')) or options['selective']
        if options['selective'] or options['safe']:
            raw['auto_trim'] = options['auto'] and not options['safe']
            _require_verified_move(raw)
    if raw.get('apply') and options['diagnostic']:
        raise ValueError(_tr(lang, 'Jen diagnostika', 'Diagnostics only'))
    return requested


def target_policy(target, volume, detected, raw, options, mode, lang):
    """Bind the effective method and exclusions to the resolved volume and target."""
    if raw.get('apply') and 'system' not in detected:
        raise ValueError(_tr(lang, 'Nelze určit systémový svazek. Zápis zastaven.',
                             'Cannot identify the Windows volume. Write blocked.'))
    final = _path_key(volume.get('final_path') or target)
    real_root = _path_key(volume.get('real_root') or '').rstrip('\\')
    if real_root and (final == real_root or final.startswith(real_root + '\\')):
        relative = final[len(real_root):].lstrip('\\')
    else:
        relative = os.path.splitdrive(final)[1].lstrip('\\')
    policy = dict(system=detected.get('system') is not False, root=_path_key(target),
                  guid=volume.get('vol_guid') or '', relative=relative,
                  method='safe' if options.get('safe') else raw.get('method', 'hybrid'))
    if policy['system'] and mode != 'VERIFY':
        groups = set(options.get('excluded_groups', []))
        groups.update(('registry', 'updates'))
        if raw.get('system_groups_reviewed') is not True:
            groups.update(EXCLUSION_GROUPS)
        options['excluded_groups'] = [key for key in EXCLUSION_GROUPS if key in groups]
        if raw.get('apply') and blocked_area(system_area(policy_path(target, policy)), policy['method']):
            raise ValueError(_tr(lang,
                'Chráněná cesta. Pro systémové složky spusť nový Scan V4. Boot a EFI se neobnovují.',
                'Protected path. Start a new V4 scan for system folders. Boot and EFI are excluded.'))
    policy['filters'] = dict(safe=bool(options.get('safe')), exclude=options.get('exclude', ''),
                             excluded_groups=list(options.get('excluded_groups', [])))
    return policy


def protected_location(actual, policy, *, replacing=False):
    """Apply identical rules to projected paths and final names from open handles."""
    method = 'replace' if replacing else policy['method']
    return blocked_area(system_area(actual), method) or x_excluded(actual, policy['filters'])


def validate_queue(volume, meta, pairs, lang):
    disk = queue_volume(volume)
    if not disk or meta.get('disk') != disk:
        raise ValueError(_tr(lang, 'Svazek se změnil nebo chybí jeho ID. Zopakuj Scan.',
                             'Volume changed or ID missing. Repeat Scan.'))
    if any(not queue_identity(candidate) for _, candidate in pairs):
        raise ValueError(_tr(lang, 'Výběr obsahuje položku bez ověřitelného ID. Zopakuj Scan.',
                             'A selected file has no verifiable ID. Repeat Scan.'))


def is_system_move_path(clean_path: str) -> bool:
    return system_area(clean_path) != 'data'


def system_area(path):
    """Classify a canonical Windows path, including the directory itself."""
    p = _path_key(path)
    if not p.startswith(SYSTEM_DRIVE_PREFIX):
        return 'data'
    parts = p[len(SYSTEM_DRIVE_PREFIX):].split('\\')
    top = parts[0]
    if top in ('boot','efi','bootmgr','bootmgr.efi','bootnxt','bootsect.bak','ntldr','ntdetect.com','boot.ini'):
        return 'boot'
    if top == 'recovery':
        return 'recovery'
    if top == 'users' and len(parts) >= 3 and parts[2] == 'appdata':
        return 'move'
    if (p+'\\').startswith(SYSTEM_MOVE_PATH_PREFIXES):
        return 'move'
    return 'data'


def policy_path(path, policy):
    """Project a SUBST or mounted target onto the resolved system volume."""
    if not policy:
        return path
    if not policy['system']:
        return path
    p = _path_key(path)
    root = policy['root'].rstrip('\\')
    if p == root or p.startswith(root+'\\'):
        return os.path.join(SYSTEM_DRIVE_PREFIX,policy['relative'],p[len(root):].lstrip('\\'))
    return p


def blocked_area(area, method):
    return (area == 'boot' or (area == 'recovery' and method != 'safe')
            or (area == 'move' and method == 'replace'))


def _link_names14(full_name):
    """Enumerate volume-relative NTFS names while the caller holds its file lock."""
    dll = ctypes.WinDLL("kernel32", use_last_error=True)
    pointer = ctypes.POINTER(ctypes.c_ulong)
    first, following, close = dll.FindFirstFileNameW, dll.FindNextFileNameW, dll.FindClose
    first.argtypes = [ctypes.c_wchar_p, ctypes.c_ulong, pointer, ctypes.c_wchar_p]
    first.restype = ctypes.c_void_p
    following.argtypes = [ctypes.c_void_p, pointer, ctypes.c_wchar_p]
    close.argtypes = [ctypes.c_void_p]
    buf = ctypes.create_unicode_buffer(32768)
    length = ctypes.c_ulong(len(buf))
    search = first(full_name, 0, ctypes.byref(length), buf)
    if not is_valid_handle(search):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        names = [buf.value]
        while True:
            length.value = len(buf)
            if not following(search, ctypes.byref(length), buf):
                err = ctypes.get_last_error()
                if err == ERROR_HANDLE_EOF:
                    return names
                raise ctypes.WinError(err)
            names.append(buf.value)
    finally:
        close(search)


def check_write_location(handle, policy, replacing, links=1):
    """Use the opened file's normalized volume-relative name, independent of drive letters."""
    if not policy:
        return
    buf = ctypes.create_unicode_buffer(32768)
    n = kernel32.GetFinalPathNameByHandleW(handle,buf,len(buf),1)  # VOLUME_NAME_GUID
    if not (policy.get('guid') or '').strip('\\ '):
        raise MoveSafetyStop('Missing volume GUID')
    prefix = policy['guid'].rstrip('\\').lower()+'\\'
    if not 0 < n < len(buf) or not buf.value.lower().startswith(prefix):
        raise MoveSafetyStop('Cannot verify file volume / Nelze ověřit svazek souboru')
    if policy['system']:
        actual = SYSTEM_DRIVE_PREFIX + buf.value[len(prefix):]
        if protected_location(actual, policy, replacing=replacing):
            raise MoveSafetyStop('Protected system path / Chráněná systémová cesta')
        if links != 1:
            try:
                names = _link_names14(buf.value)
            except OSError as exc:
                raise ImmovableFileError('Cannot verify NTFS links / Nelze ověřit odkazy NTFS') from exc
            relative = '\\' + buf.value[len(prefix):]
            if (links < 1 or len(set(names)) != links or len(names) != links
                    or relative.lower() not in {name.lower() for name in names}
                    or any(not name.startswith('\\') or name.startswith('\\\\')
                           or protected_location(SYSTEM_DRIVE_PREFIX + name[1:], policy, replacing=replacing)
                           for name in names)):
                raise ImmovableFileError('Protected or ambiguous NTFS link / Chráněný nebo nejasný odkaz NTFS')


def x_preflight(opt,raw,meta,vol,lang):
    apply=bool(raw.get('apply'))
    if apply and bool((meta or {}).get('full4'))!=bool(raw.get('full4')):
        raise ValueError(_tr(lang,'Rozsah V4 nesouhlasí s frontou. Opakuj analýzu.','V4 scope differs from queue. Repeat analysis.'))
    if apply and opt['diagnostic']:raise ValueError(_tr(lang,'Jen diagnostika. APPLY je vypnuté.','Diagnostics only. APPLY disabled.'))
    strict=opt['safe'] or opt['selective']
    if apply and meta and not strict and (meta.get('protected') or meta.get('safe') or meta.get('selective')):
        raise ValueError(_tr(lang,'Chráněná fronta vyžaduje původní režim.','Protected queue requires its original mode.'))
    if not strict:return
    if raw.get('full_refresh'):raise ValueError(_tr(lang,'Vypni Full Refresh.','Turn off Full Refresh.'))
    if apply and (not raw.get('use_dry_queue') or not meta or meta.get('stopped') or not meta.get('protected')
                 or meta.get('disk')!=x_disk_id(vol) or bool(meta.get('selective'))!=opt['selective']
                 or meta.get('block_mb')!=int(raw.get('block_mb',16)) or bool(meta.get('safe'))!=opt['safe']):
        raise ValueError(_tr(lang,'Je nutná dokončená fronta Scanu stejného disku a režimu.','Complete a Scan on this volume with the same protection settings.'))
    if vol.get('fs_type','').upper()!='NTFS' or vol.get('drive_type')!=3 or not vol.get('vol_guid') or len(vol.get('phys_nums',[]))!=1 or not re.fullmatch(r'[A-Za-z]:\\',vol.get('real_root','')):
        raise ValueError(_tr(lang,'Vyžadován místní NTFS s písmenem a jediným identifikovaným diskem.','Requires local NTFS with a drive letter and one identified physical disk.'))
    if apply and opt['safe'] and not meta.get('safe'):raise ValueError(_tr(lang,'Je nutný dokončený Scan v režimu v4 System Safe.','Complete a Scan in v4 System Safe mode first.'))
    _require_verified_move(raw)
    raw['full_refresh'] = False


def _trim_volume1322(current,expected,drive):
    return bool(expected.get('vol_guid') and expected.get('phys_nums') and current.get('is_ready')
                and current.get('final_path') and not current.get('is_subst')
                and current.get('drive_type')==DRIVE_FIXED and current.get('fs_type')=='NTFS'
                and (current.get('real_root') or '').upper()==drive.upper()+'\\'
                and all(current.get(k)==expected.get(k) for k in ('vol_guid','vol_serial','phys_nums','real_root','drive_type','fs_type')))
