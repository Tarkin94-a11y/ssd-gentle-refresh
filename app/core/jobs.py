import math
import os
import re
import threading
import time
from contextlib import closing
from typing import Any, Dict, List, Optional
from app.analytics.budget import GAME_SCOPE_KEYS, GAME_VETO
from app.backup.windows import telemetry_fault, telemetry_message, x_smart
from app.core.games import game_options, game_settings
from app.core.locks import acquire_physical_disk_mutexes, release_physical_disk_mutex
from app.core.paths import _path_key, blocked_area, policy_path, system_area
from app.core.safety import (
    EXCLUSION_GROUPS, METHOD_SWITCHES, queue_identity, queue_volume, selected_exclusions,
    smart_warning, write_gate113, x_cluster_size, x_db, x_disk_id, x_health, x_unsafe,
)
from app.core.scanner import _inside_refresh_backup
from app.core.windows import (
    MAX_BLOCK_MB, METHOD_LABELS, MoveSafetyStop, THERMAL_DEFAULT_MAX_C, _tr,
    get_local_drive_letter, parse_float_field, resolve_volume_info, set_prevent_sleep,
)
from app.diagnostics.profiles import profile12
from app.methods.v4_system import active_hold, v4_age, v4_hold, v4_maintenance, x_preflight

class JobAPI:
    def start_job(self, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(raw_cfg, dict):
            return {"ok": False, "error": _tr(self._lang, "Neplatné parametry úlohy.", "Invalid job parameters.")}
        with self._lock:
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):
                return {"ok": False, "error": _tr(self._lang, "Jiná operace už běží nebo se spouští.", "Another operation is already running or starting.")}
            self._starting = True
        try:
            return self._start_job_inner(raw_cfg)
        finally:
            with self._lock:
                self._starting = False

    def v4_preview(self,raw_cfg):
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:
                return dict(ok=False,error="Busy")
            self._starting=True
        try:return self._start_job_inner(raw_cfg,preview=True)
        except Exception as exc:return dict(ok=False,error=str(exc))
        finally:
            with self._lock:self._starting=False

    def _start_job_inner(self, raw_cfg: Dict[str, Any], xmode="", items20=None,preview=False) -> Dict[str, Any]:

        raw_cfg=dict(raw_cfg)
        opts=dict(self._opt20)
        req_method = str(raw_cfg.get("method", "" if raw_cfg.get('apply') else "hybrid"))
        full4=bool(raw_cfg.get('full4'))
        measure4=bool(raw_cfg.get('measure4',True))
        if full4:
            if req_method!='safe' or opts['selective'] or xmode or raw_cfg.get('ez_defaults') or raw_cfg.get('full_refresh') or raw_cfg.get('data_only4'):
                return dict(ok=False,error=_tr(self._lang,'V4 Full vyžaduje V4 bez výběru bloků v SSD Lab.','V4 Full requires V4 without SSD Lab selective blocks.'))
            if not self._admin_mode:
                return dict(ok=False,error=_tr(self._lang,'Pro V4 Full spusť aplikaci jako správce.','Run as administrator for V4 Full.'))
            raw_cfg['threshold']=1000  # Full never selects by speed.
        if req_method not in METHOD_LABELS:
            return dict(ok=False,error=_tr(self._lang,'Neznámá metoda. Vyber V1–V4.','Unknown method. Select V1–V4.'))
        if xmode=='VERIFY':
            opts.update(selective=False,safe=False,history=True)
        else:
            opts['safe'] = (req_method == 'safe')
            if opts['safe']:
                raw_cfg.update(METHOD_SWITCHES['safe'],thermal_max_c=70)
            opts['system_exclusions']=bool(raw_cfg.get('system_exclusions'))
            opts['excluded_groups']=selected_exclusions(raw_cfg, opts['safe'])
            opts['smart_guard']=bool(raw_cfg.get('smart_guard')) or opts['selective']
            if opts['selective'] or opts['safe']:
                raw_cfg.update(auto_trim=opts['auto'] and not opts['safe'],method='move',anti_jitter=True,verify_move_sha=True,thermal_guard=True,skip_onedrive=True)
        if raw_cfg.get('apply') and opts['diagnostic']:
            return {'ok':False,'error':_tr(self._lang,'Jen diagnostika','Diagnostics only')}
        method = str(raw_cfg.get("method", "hybrid"))
        if method not in METHOD_LABELS:
            return dict(ok=False,error=_tr(self._lang,'Neznámá metoda.','Unknown method.'))
        apply_mode = bool(raw_cfg.get("apply", False))
        use_dry_queue = bool(apply_mode and raw_cfg.get("use_dry_queue", False))

        if apply_mode and opts.get('min_age') and not use_dry_queue:
            return dict(ok=False,error='Věkový filtr vyžaduje frontu / Age filter requires a queue')
        dry_all_snapshot: List[Dict[str, Any]] = []
        dry_run_order: List[int] = []
        dry_meta_snapshot: Optional[Dict[str, Any]] = None
        queue_order = str(raw_cfg.get("queue_order", "avg_asc")).lower()
        if use_dry_queue:
            with self._lock:
                if not self._last_dry_candidates or not self._last_dry_meta:
                    return {
                        "ok": False,
                        "error": _tr(self._lang, "Fronta z posledního DRY-RUN je prázdná. Nejdřív spusť chytrý DRY-RUN.", "Queue from the last DRY-RUN is empty. Run a smart DRY-RUN first."),
                    }
                dry_all_snapshot = [dict(c) for c in self._last_dry_candidates]
                queue_version=self._dry_queue_ver
                if self._queue_error:
                    return dict(ok=False,error=self._queue_error)
                if raw_cfg.get('queue_version',queue_version)!=queue_version:
                    return dict(ok=False,error=_tr(self._lang,'Výběr se změnil. Potvrď frontu znovu.','Selection changed. Confirm queue again.'))
                dry_meta_snapshot = dict(self._last_dry_meta)
            if opts.get('min_age',0)!=dry_meta_snapshot.get('min_age',0):
                return dict(ok=False,error='Změna stáří / Age filter changed. Scan again.')
            if (raw_cfg.get('game_root') or dry_meta_snapshot.get('game_root')) and game_settings(raw_cfg)!=game_settings(dry_meta_snapshot):
                return dict(ok=False,error=GAME_VETO)
            if dry_meta_snapshot.get('game_root') and method in ('move','hybrid'):
                raw_cfg.update(verify_move_sha=True,verify_clusters=True)
            if dry_meta_snapshot.get('game_root'):
                raw_cfg.update(game_settings(dry_meta_snapshot))
            enabled_pairs = [
                (i, c) for i, c in enumerate(dry_all_snapshot) if c.get("enabled", True)
            ]
            if not enabled_pairs:
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Ve frontě nejsou zaškrtnuty žádné soubory. Zaškrtni je v záložce Fronta.", "No files are checked in the queue. Check items in the Queue tab."),
                }
            if queue_order == "avg_asc":
                enabled_pairs.sort(key=lambda ic: (float(ic[1]["avg"]) if ic[1].get("avg") is not None else 1e12, float(ic[1]["p5"]) if ic[1].get("p5") is not None else 1e12))
            elif queue_order == "p5_asc":
                enabled_pairs.sort(key=lambda ic: (float(ic[1]["p5"]) if ic[1].get("p5") is not None else 1e12, float(ic[1]["avg"]) if ic[1].get("avg") is not None else 1e12))
            elif queue_order == "size_desc":
                enabled_pairs.sort(key=lambda ic: -int(ic[1].get("size", 0)))
            elif queue_order == "size_asc":
                enabled_pairs.sort(key=lambda ic: int(ic[1].get("size", 0)))
            elif queue_order == "path_asc":
                enabled_pairs.sort(key=lambda ic: str(ic[1].get("path", "")).lower())
            dry_run_order = [i for i, _ in enabled_pairs]
            target = str(dry_meta_snapshot.get("target", "")).strip()
        else:
            target = str(raw_cfg.get("target", "")).strip()

        if not target or not os.path.exists(target):
            return {"ok": False, "error": _tr(self._lang, f"Zadaná cesta neexistuje:\n{target}", f"Target path does not exist:\n{target}")}

        try:
            threshold = parse_float_field(raw_cfg.get("threshold", 1000), self._lang)
            min_size_mb = parse_float_field(raw_cfg.get("min_size_mb", 4), self._lang)
            max_write_gb = parse_float_field(raw_cfg.get("max_write_gb", 120), self._lang)
            block_mb = int(str(raw_cfg.get("block_mb", 16)).strip())
            thermal_max_c = int(round(parse_float_field(raw_cfg.get("thermal_max_c", THERMAL_DEFAULT_MAX_C), self._lang)))
            if not 0 < threshold <= 1000000 or min_size_mb < 0 or max_write_gb <= 0:
                raise ValueError(_tr(self._lang, "Záporné nebo nulové hodnoty nejsou povoleny.", "Negative or zero values are not allowed."))
            if not (1 <= block_mb <= MAX_BLOCK_MB):
                return {
                    "ok": False,
                    "error": _tr(self._lang, f"Velikost bloku musí být celé číslo v rozsahu 1–{MAX_BLOCK_MB} MiB.", f"Block size must be an integer between 1 and {MAX_BLOCK_MB} MiB."),
                }
            if not (45 <= thermal_max_c <= 95):
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Teplotní pojistka musí být celé číslo v rozsahu 45–95 °C.", "Thermal guard must be an integer between 45 and 95 °C."),
                }
            max_write_bytes_chk = max_write_gb * (1024 ** 3)
            min_size_bytes_chk = min_size_mb * (1024 * 1024)
            if not (math.isfinite(max_write_bytes_chk) and math.isfinite(min_size_bytes_chk)):
                raise OverflowError("numeric overflow")
            if max_write_gb > 1_000_000 or min_size_mb > 1_000_000_000:
                raise OverflowError("numeric limit exceeded")
            _ = int(max_write_bytes_chk)
            _ = int(min_size_bytes_chk)
        except (ValueError, OverflowError):
            return {
                "ok": False,
                "error": _tr(self._lang, "Zkontroluj číselné hodnoty (práh, min. velikost, TBW limit, blok, teplota — nesmí být NaN/Inf ani záporné).", "Check numeric inputs (threshold, min size, TBW limit, block, temp — no NaN/Inf or negative values)."),
            }

        if use_dry_queue:
            meta=dry_meta_snapshot
            if (("include_system" in meta and meta["include_system"] != bool(raw_cfg.get("include_system",True)))
                    or ("min_size_mb" in meta and meta["min_size_mb"] != min_size_mb)):
                return dict(ok=False,error=_tr(self._lang,
                    "Změnil se rozsah systémových složek nebo minimální velikost. Opakuj Scan nebo vrať původní volby.",
                    "System folder scope or minimum size changed. Scan again or restore the original settings."))
        if re.match(r"^[A-Za-z]:$", target):
            target = target + "\\"
        abs_target = os.path.abspath(target)
        if (raw_cfg.get('game_root') or raw_cfg.get('game_roots')) and xmode!='VERIFY':
            if apply_mode and not use_dry_queue:
                return dict(ok=False,error=GAME_VETO)
            try:opts.update(game_options(raw_cfg,abs_target,apply_mode))
            except (ValueError,OSError) as exc:return dict(ok=False,error=str(exc))
        if not os.path.isdir(abs_target):
            return {"ok": False, "error": _tr(self._lang, f"Cíl není složka nebo neexistuje: {abs_target}", f"Target is not a folder or does not exist: {abs_target}")}
        vol_info = resolve_volume_info(abs_target)
        if not vol_info.get('real_root') or (apply_mode and
                (not vol_info.get('phys_nums') or vol_info.get('is_ready') is False
                 or not vol_info.get('final_path') or not vol_info.get('vol_guid')
                 or not re.fullmatch(r'[A-Za-z]:\\',vol_info['real_root']))):
            return dict(ok=False,error=_tr(self._lang,'Nelze ověřit cílový svazek.','Cannot verify target volume.'))
        detected = self._ez_volume_info(vol_info)
        if apply_mode and 'system' not in detected:
            return dict(ok=False,error=_tr(self._lang,'Nelze určit systémový svazek. Zápis zastaven.','Cannot identify the Windows volume. Write blocked.'))
        system = detected.get('system') is not False
        final = _path_key(vol_info.get('final_path') or abs_target)
        policy = dict(system=system,root=_path_key(abs_target),guid=vol_info.get('vol_guid') or '',
                      relative=os.path.splitdrive(final)[1].lstrip('\\'),
                      method='safe' if opts.get('safe') else method)
        if system and xmode!='VERIFY':
            # Always protect the live registry and servicing files, even for saved profiles.
            groups = set(opts.get('excluded_groups',[]))
            groups.update(('registry','updates'))
            if raw_cfg.get('system_groups_reviewed') is not True:
                groups.update(EXCLUSION_GROUPS)
            opts['excluded_groups'] = [k for k in EXCLUSION_GROUPS if k in groups]
            if apply_mode and blocked_area(system_area(policy_path(abs_target,policy)),policy['method']):
                return dict(ok=False,error=_tr(self._lang,'Chráněná cesta. Pro systémové složky spusť nový Scan V4. Boot a EFI se neobnovují.',
                    'Protected path. Start a new V4 scan for system folders. Boot and EFI are excluded.'))
        policy['filters'] = dict(safe=bool(opts.get('safe')),exclude=opts.get('exclude',''),
                                 excluded_groups=opts.get('excluded_groups',[]))
        if raw_cfg.get('ez_defaults') and not xmode:
            if not apply_mode and raw_cfg.get('live131'):
                opts['adaptive']=False
            elif not apply_mode and raw_cfg.get('calibrated12'):
                profile=profile12(self,vol_info,block_mb)
                if not profile or profile['avg']!=threshold:
                    return dict(ok=False,error=_tr(self._lang,'Kalibrace se změnila. Znovu vyber disk.','Calibration changed. Select drive again.'))
                opts['adaptive']=False
            if detected.get('error'):
                return {'ok':False, 'error':detected['error']}
            if (detected['guid'] != raw_cfg.get('ez_guid')
                    or (detected['system'] and not opts['safe'])
                    or (use_dry_queue and os.path.normcase(os.path.abspath(raw_cfg.get('target',''))) != os.path.normcase(abs_target))):
                return {'ok':False,'error':_tr(self._lang,'Cíl se změnil. Zopakuj Scan.','Target changed. Repeat Scan.')}
        if _inside_refresh_backup(abs_target) or _inside_refresh_backup(vol_info.get("final_path") or abs_target):
            return {"ok": False, "error": _tr(self._lang, "Záložní složka je chráněná.", "Backup directory is protected.")}
        drive_letter = get_local_drive_letter(vol_info["real_root"] or abs_target)
        fs_type = (vol_info.get("fs_type") or "").upper()
        is_remote = (vol_info.get("drive_type") == 4)  # DRIVE_REMOTE

        if use_dry_queue:
            if not queue_volume(vol_info) or dry_meta_snapshot.get('disk')!=queue_volume(vol_info):
                return dict(ok=False,error=_tr(self._lang,'Svazek se změnil nebo chybí jeho ID. Zopakuj Scan.','Volume changed or ID missing. Repeat Scan.'))
            if any(not queue_identity(c) for _,c in enabled_pairs):
                return dict(ok=False,error=_tr(self._lang,'Výběr obsahuje položku bez ověřitelného ID. Zopakuj Scan.','A selected file has no verifiable ID. Repeat Scan.'))
        if xmode and raw_cfg.get('planned_volume')!=x_disk_id(vol_info):
            return {'ok':False,'error':_tr(self._lang,'Změna svazku','Volume changed')}
        try:x_preflight(opts,raw_cfg,dry_meta_snapshot,vol_info,self._lang)
        except ValueError as exc:return {'ok':False,'error':str(exc)}
        if apply_mode and opts['safe'] and os.path.normcase(os.path.abspath(raw_cfg.get('target') or abs_target))!=os.path.normcase(abs_target):
            return dict(ok=False,error=_tr(self._lang,'Cíl fronty se liší. Spusť nový Scan v4.','Queue target differs. Run a new v4 Scan.'))
        if opts['safe'] or opts['selective']:
            if apply_mode and any(not c.get('identity') or (opts['selective'] and not c.get('ranges')) for _,c in enabled_pairs):
                return {'ok':False,'error':_tr(self._lang,'Opakuj chráněný DRY-RUN.','Repeat protected DRY-RUN.')}
        windows_plan={}
        if apply_mode and not xmode and 'windows113' in raw_cfg:
            choice=raw_cfg['windows113']
            current=self._ez_volume_info(vol_info)
            if not isinstance(choice,dict) or not current.get('guid') or current.get('guid')!=choice.get('guid') or current.get('system')!=choice.get('system'):
                return dict(ok=False,error=_tr(self._lang,'Cílový svazek se změnil.','Target volume changed.'))
            if current.get('system'):
                windows_plan={k:choice.get(k) is True for k in ('before','after','deep','point','winre')}
                if any(windows_plan.values()) and not self._admin_mode:return dict(ok=False,error='Windows · Admin')
                if any(windows_plan.values()):windows_plan['guid']=current['guid']
                else:windows_plan={}
        if apply_mode and method == "move":
            if drive_letter is None or is_remote:
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Metoda NTFS Move (FSCTL_MOVE_FILE) funguje jen na lokálním NTFS oddílu (např. C:\\).", "NTFS Move (FSCTL_MOVE_FILE) only works on a local NTFS volume (e.g. C:\\)."),
                }
            if not fs_type:
                retry_info=resolve_volume_info(abs_target)
                if x_disk_id(retry_info)==x_disk_id(vol_info):
                    fs_type=str(retry_info.get("fs_type") or "").upper()
            if fs_type != "NTFS":
                return {
                    "ok": False,
                    "error": _tr(self._lang, f"Metoda NTFS Move vyžaduje souborový systém NTFS (zjištěno {fs_type}). Zvol v1 Bezpečný přepis.", f"NTFS Move requires NTFS filesystem (detected {fs_type}). Choose v1 Safe Replace."),
                }
            if not self._admin_mode:
                return {
                    "ok": False,
                    "error": _tr(self._lang, "Metoda NTFS Move vyžaduje spuštění programu jako Správce.", "NTFS Move requires running the program as Administrator."),
                }
        move_unavailable = (method == "hybrid" and (not drive_letter or is_remote or
                            fs_type != "NTFS" or not self._admin_mode))

        if apply_mode:
            with closing(x_db(self)) as db:
                held=active_hold(db,x_disk_id(vol_info))
            if held and held['reason'] in ('SHA-256 mismatch','Mapping error / manual verification required'):
                return dict(ok=False,error=_tr(self._lang,'Blokace integrity. Ověř data ze zálohy a zkontroluj SSD Lab → Obnova. ','Integrity hold. Check against a backup and inspect SSD Lab → Recovery. ')+held['reason'])
            if held:
                return dict(ok=False,error=_tr(self._lang,'Po alarmu zkontroluj disk a dokonči nový Scan V4. ','After an alert check the disk and complete a new V4 Scan. ')+held['stamp']+' '+held['reason'])
        retest4=data_only4=False
        if opts['safe'] and apply_mode:
            if dry_meta_snapshot.get('v4_scan')!=1:
                return dict(ok=False,error=_tr(self._lang,'Po aktualizaci zopakuj Scan V4.','Repeat V4 Scan after upgrading.'))
            try:age=v4_age(dry_meta_snapshot,self._lang)
            except ValueError as exc:return dict(ok=False,error=str(exc))
            retest4=age>=86400
            smart=x_smart(drive_letter)
            if x_unsafe(smart):
                if telemetry_fault(smart):
                    with closing(x_db(self)) as db:v4_hold(db,x_disk_id(vol_info),smart,'SMART')
                return dict(ok=False,error=telemetry_message(smart,self._lang))
            try:write_gate113(smart,raw_cfg.get('wearConfirmed'),self._lang)
            except MoveSafetyStop as exc:return dict(ok=False,error=str(exc))
            if smart['temp_c']>=70:
                return dict(ok=False,error=smart_warning(self._lang) if x_health(smart) else _tr(self._lang,'Ověř SMART a teplotu pod 70 °C.','Check SMART and temperature below 70 °C.'))
            extra4={}
            if full4:
                if dry_meta_snapshot.get('min_size_mb')!=min_size_mb or any(not c.get('metrics',{}).get('analysis_sha') for _,c in enabled_pairs):
                    return dict(ok=False,error=_tr(self._lang,'Opakuj analýzu V4 Full se stejnou minimální velikostí.','Repeat V4 Full analysis with matching minimum size.'))
                cs=x_cluster_size(vol_info['real_root'])
                if not cs:return dict(ok=False,error='NTFS cluster size unavailable')
                estimate=sum(((c['size']+cs-1)//cs)*cs for _,c in enabled_pairs)
                over=estimate>max_write_bytes_chk
                key=(queue_version,x_disk_id(vol_info),abs_target,estimate,max_write_gb,measure4,block_mb,queue_order)
                with self._lock:
                    if preview:
                        token=os.urandom(24).hex()
                        self._full4_confirmation=(token,key,time.monotonic())
                        extra4=dict(token=token,estimate=estimate,over=over,analysis=dry_meta_snapshot.get('analysis4',{}))
                    else:
                        token,original,stamp=getattr(self,'_full4_confirmation',('',None,0))
                        self._full4_confirmation=('',None,0)
                        if over or not token or raw_cfg.get('token4')!=token or original!=key or time.monotonic()-stamp>300 or raw_cfg.get('backup4') is not True:
                            return dict(ok=False,error=_tr(self._lang,'Zkontroluj limit a znovu potvrď V4 Full a zálohu.','Review the budget and confirm V4 Full and backup again.'))
            tasks=[] if not full4 and self._ez_volume_info(vol_info).get('system') is False else v4_maintenance()
            data_only4=raw_cfg.get('data_only4') is True
            if preview:
                return dict(**extra4,ok=True,version=queue_version,guid=x_disk_id(vol_info),disk=vol_info['phys_nums'][0],
                            temp=smart['temp_c'],tasks=tasks,age=round(age/3600,2),retest=retest4,
                            count=len(enabled_pairs),gib=sum(c['size'] for _,c in enabled_pairs)/2**30,limit=max_write_gb)
            if raw_cfg.get('version4')!=queue_version or (tasks and not data_only4):
                return dict(ok=False,error=_tr(self._lang,'Zopakuj potvrzení V4. Zkontroluj frontu a údržbu.','Repeat V4 confirmation. Check queue and maintenance.'))
        if preview:return dict(ok=False,error="V4 APPLY")
        phys_nums = vol_info.get("phys_nums") or []
        phys_num = phys_nums[0] if phys_nums else None
        h_disk_mutex, lock_ok, _busy_p = acquire_physical_disk_mutexes(phys_nums)
        if not lock_ok:
            return {
                "ok": False,
                "error": _tr(self._lang, f"Na fyzickém disku Disk {phys_num} (kam patří i {drive_letter}\\) už běží jiná instance SSD Gentle Refresh! Souběžný přístup ke stejnému SSD je zablokován.", f"Another SSD Gentle Refresh instance is already running on physical Disk {phys_num} (which also hosts {drive_letter}\\)! Concurrent access to the same SSD is blocked."),
            }

        if apply_mode:
            try:
                current=resolve_volume_info(abs_target)
                if any(current.get(k)!=vol_info.get(k) for k in ('vol_guid','real_root','phys_nums','final_path','vol_serial','fs_type','is_ready')):
                    raise ValueError('Volume changed')
            except Exception as exc:
                release_physical_disk_mutex(h_disk_mutex)
                return dict(ok=False,error=str(exc))
        try:
            cfg: Dict[str, Any] = {
                 "windows113":windows_plan,"wearConfirmed":raw_cfg.get("wearConfirmed") is True,
                 "full4":full4,"measure4":measure4,"retest4":retest4,"data_only4":data_only4,
                 "x20":opts,"disk20":x_disk_id(vol_info) or os.path.splitdrive(abs_target)[0],"xmode":xmode,"tasks20":items20 or [],
                "target": abs_target,
                "write_policy": policy,
                "apply": apply_mode,
                "use_dry_queue": use_dry_queue,
                "queue_volume": queue_volume(vol_info) if use_dry_queue else '',
                "dry_all_candidates": dry_all_snapshot,
                "dry_run_order": dry_run_order,
                "dry_meta": dry_meta_snapshot,
                "queue_order": queue_order,
                "method": method,
                "threshold": threshold,
                "hybrid_fallback":bool(raw_cfg.get("hybrid_fallback",True)),
                "move_unavailable":move_unavailable,
                "retry_locked":bool(raw_cfg.get("retry_locked",True)),
                "prefer_contiguous":bool(raw_cfg.get("prefer_contiguous",True)),
                "verify_clusters":bool(raw_cfg.get("verify_clusters",True)) or opts["safe"] or opts["selective"],
                "min_size_mb": min_size_mb,
                "max_write_gb": max_write_gb,
                "block_mb": block_mb,
                "include_system": bool(raw_cfg.get("include_system", True)),
                "full_refresh": False if use_dry_queue else bool(raw_cfg.get("full_refresh", False)),
                "avg_only": bool(raw_cfg.get("avg_only", False)),
                "verify_move_sha": bool(raw_cfg.get("verify_move_sha", True)),
                "no_jitter": full4 or not bool(raw_cfg.get("anti_jitter", True)),
                "skip_onedrive": bool(raw_cfg.get("skip_onedrive", True)),
                "ignore_log": bool(raw_cfg.get("ignore_log", False)),
                "auto_trim": bool(raw_cfg.get("auto_trim", False)),
                "thermal_guard": bool(raw_cfg.get("thermal_guard", True)),
                "thermal_max_c": thermal_max_c,
                "fs_type": fs_type,
                "trim_volume": dict(vol_info),
                "vol_guid": vol_info.get("vol_guid", ""),
                "real_root": vol_info.get("real_root", ""),
                "final_target": vol_info.get("final_path", abs_target),
            }

            with self._lock:
                if use_dry_queue and (queue_version!=self._dry_queue_ver or self._queue_error):
                    release_physical_disk_mutex(h_disk_mutex)
                    return dict(ok=False,error=_tr(self._lang,'Fronta se změnila. Potvrď ji znovu.','Queue changed. Confirm again.'))
                if self._closing:
                    release_physical_disk_mutex(h_disk_mutex)
                    return {"ok": False, "error": _tr(self._lang, "Aplikace se právě ukončuje.", "Application is shutting down.")}
                self._running = True
                self._active_disk_mutex = h_disk_mutex
                self._active_disk_phys = phys_num
                self._job_kind = "apply_queue" if use_dry_queue else ("apply" if apply_mode else "dry")
                self._stats = self._empty_stats()
                self._pending_logs.clear()
                self._status = _tr(self._lang, "Spouštím obnovu z fronty DRY-RUN..." if use_dry_queue else "Spouštím operaci...", "Starting refresh from DRY-RUN queue..." if use_dry_queue else "Starting operation...")
                self._current_file = abs_target
                self._pause_started_at = None
                self._paused_accum_s = 0.0
                self._avg_only = bool(cfg["avg_only"])
                self._progress = self._empty_progress()
                self._progress["apply_mode"] = apply_mode
                self._progress["avg_only"] = bool(cfg["avg_only"])
                self._progress["tbw_limit_bytes"] = int(max_write_gb * (1024 ** 3)) if apply_mode else 0
                if use_dry_queue:
                    self._progress["mode"] = "exact"
                    self._progress["pct"] = 0.0
                    self._progress["total_bytes"] = sum(int(dry_all_snapshot[i].get("size", 0)) for i in dry_run_order)
                    self._progress["files_total"] = len(dry_run_order)
                else:
                    is_root_start = bool(drive_letter) and os.path.normpath(abs_target).rstrip("\\").upper() == drive_letter.upper()
                    self._progress["mode"] = "indeterminate"
                    self._progress["pct"] = 0.0 if is_root_start else None
                previous_last=dict(self._config_data.get("last",{}))
                if xmode:pass
                elif not raw_cfg.get("ez_defaults"):
                    _last_upd = {
                        k: raw_cfg.get(k) for k in (
                            *GAME_SCOPE_KEYS, "target", "method", "threshold", "min_size_mb", "max_write_gb", "block_mb",
                            "include_system", "full_refresh", "avg_only", "verify_move_sha",
                            "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
                            "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
                        ) if k in raw_cfg
                    }
                    _last_upd["method"] = req_method
                    self._config_data.setdefault("last", {}).update(_last_upd)
                elif "target" in raw_cfg:
                    self._config_data.setdefault("last", {}).update({k:raw_cfg[k] for k in ("target",*GAME_SCOPE_KEYS) if k in raw_cfg})
                try:self._save_config_file_locked()
                except BaseException:
                    self._config_data['last']=previous_last
                    raise
            graph_thresh = (
                float(dry_meta_snapshot.get("threshold", threshold))
                if (use_dry_queue and dry_meta_snapshot)
                else threshold
            )
            self._reset_graph(graph_thresh, abs_target)

            aborted_closing = False
            with self._lock:
                if self._closing:
                    self._running = False
                    self._job_kind = ""
                    self._active_disk_mutex = None
                    self._active_disk_phys = None
                    aborted_closing = True
                else:
                    self._stop_event.clear()
                    self._pause_event.clear()
                    t = threading.Thread(target=self._worker_run, args=(cfg,), daemon=True)
                    self._worker_thread = t
                    t.start()
            if aborted_closing:
                release_physical_disk_mutex(h_disk_mutex)
                return {"ok": False, "error": _tr(self._lang, "Aplikace se právě ukončuje.", "Application is shutting down.")}
        except BaseException as e:
            with self._lock:
                self._worker_thread = None
                self._current_file = ""
                self._status = str(e)
                self._active_disk_mutex = None
                self._active_disk_phys = None
                self._running = False
                self._job_kind = ""
            release_physical_disk_mutex(h_disk_mutex)
            set_prevent_sleep(False)
            if not isinstance(e,Exception):raise
            return {"ok": False, "error": str(e)}
        return {"ok": True}
