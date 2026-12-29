import datetime
import json
import math
import os
from app.backup.windows import system32_113
from app.core.policy import is_system_move_path
from app.core.paths import _path_key, display_path, get_onedrive_env_paths, is_path_under_onedrive
from app.core.safety import telemetry_fault, wear113, x_excluded, x_json, x_unsafe
from app.core.windows import MoveSafetyStop, SourceModifiedError, _tr


def active_hold(db,disk):
    incident=db.execute('select * from integrity131 where disk=? order by stamp limit 1',(disk,)).fetchone()
    if incident:return incident
    row=db.execute('select * from v4hold where disk=?',(disk,)).fetchone()
    if row and row['reason']=='SMART / temperature':
        # 9.19.10 stored the same reason for missing data and measured alarms.
        try:
            raw=json.loads(row['sample'])
            if not isinstance(raw,dict):return row
            if raw.get('temp_c') in (None,'None') or any(isinstance(v,bool) for v in raw.values()):return row
            sample={k:float(v) for k,v in raw.items() if v!='None'}
            if 'temp_c' in sample and not 0<sample['temp_c']<70:return row
            if all(math.isfinite(v) for v in sample.values()) and x_unsafe(sample) and not telemetry_fault(sample) and (wear113(sample) is None or wear113(sample)>=70):
                return None
        except (ValueError,TypeError,OverflowError):pass
    return row

def v4_hold(db,disk,sample,reason):
    stamp=datetime.datetime.now().isoformat(timespec='seconds')
    clean={k:str(v) for k,v in sample.items() if k in ('temp_c','crit_warning','media_errors','health_pct','pct_used','avail_spare','avail_spare_thresh')}
    table='integrity131' if reason in ('SHA-256 mismatch','Mapping error / manual verification required') else 'v4hold'
    if table=='integrity131':
        for name in ('first_mismatch','retry_sha'):
            if sample.get(name):clean[name]=sample[name]
        clean.update(path=sample.get('path') or '',expected=sample.get('expected') or '')
        payload=json.dumps(clean,ensure_ascii=False,sort_keys=True)
        db.execute("""insert into integrity131(disk,stamp,reason,sample)
            select ?,?,?,? where not exists(
                select 1 from integrity131 where disk is ? and reason is ?
                and (sample=? or (case when json_valid(sample) then
                json_extract(sample,'$.path') is ? and json_extract(sample,'$.expected') is ?
                and json_extract(sample,'$.first_mismatch') is ? and json_extract(sample,'$.retry_sha') is ? end)))""",
            (disk,stamp,reason,payload,disk,reason,payload,clean['path'],clean['expected'],clean.get('first_mismatch'),clean.get('retry_sha')))
    else:
        db.execute('insert or replace into v4hold values(?,?,?,?)',(disk,stamp,reason,x_json(clean)))
    db.commit()
    return dict(time=stamp,reason=reason,last=clean)

def v4_alarm(session,sample,reason):
    if session and session.opt['safe']:
        if reason=='SMART / temperature':
            if not telemetry_fault(sample):
                session.data['missing_telemetry']=True
                return
            reason='SMART'
        session.data['alarm']=v4_hold(session.db,session.disk,sample,reason)

class V4Fast(Exception):
    pass

def v4_excluded(p,opt):
    return x_excluded(p,dict(opt,safe=True)) or is_path_under_onedrive(p,os.path.splitdrive(p)[0],get_onedrive_env_paths())

def v4_age(meta,lang):
    try:
        dt=datetime.datetime.fromisoformat(meta['ts'])
        age=(datetime.datetime.now(dt.tzinfo)-dt).total_seconds()
        if 0<=age<=72*3600:return age
    except (ValueError,TypeError,KeyError,OverflowError):pass
    raise ValueError(_tr(lang,'Neplatný čas nebo Scan starší než 72 h. Zopakuj Scan V4.','Invalid time or Scan older than 72 h. Repeat V4 Scan.'))

def v4_maintenance():
    import csv,subprocess
    try:
        exe=os.path.join(system32_113(),'tasklist.exe')
        out=subprocess.run([exe,'/fo','csv','/nh'],capture_output=True,timeout=5,
                           creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        names={r[0].lower() for r in csv.reader(out.stdout.decode(errors='replace').splitlines()) if len(r)>=5}
        if names:
            return sorted(names & set('tiworker.exe trustedinstaller.exe mousocoreworker.exe setuphost.exe drvinst.exe dism.exe dismhost.exe pnputil.exe msiexec.exe'.split()))
    except (OSError,KeyError,subprocess.SubprocessError,csv.Error):pass
    return ['?']

def v4_data(path,links):
    parts=os.path.normpath(display_path(path)).lower().split('\\')
    return (links==1 and len(parts)>=4 and parts[1]=='users' and 'appdata' not in parts
            and not is_system_move_path(display_path(path)))

def v4_peak(session,sample):
    value=sample.get('temp_c')
    if session and type(value) in (float,int) and math.isfinite(value):
        session.data['peak_c']=max(value,session.data.get('peak_c',value))

def v4_summary(data,lang):
    st=data['stats']
    def change(k):
        a,b=[data[t].get(k) for t in ('before','after')]
        return f"{a} → {b} ({b-a:+g})" if all(type(v) in (float,int) for v in (a,b)) else '—'
    labels=_tr(lang,['Soubory Move + SHA / bajty','Shodné clustery / chyby mapy','Max. naměřeno °C','Chyby média','Zdraví %','Čeká na SHA / chyby integrity','Částečné přesuny / čeká na Move','Po přeměření rychlé / odloženo při údržbě'],
                    ['Move + SHA files / bytes','Matched clusters / map failures','Peak sampled °C','Media errors','Health %','Pending SHA / integrity failures','Partial moves / waiting for Move','Fast on retest / deferred for maintenance'])
    def pair(a,b):return f"{st.get(a,0)} / {st.get(b,0)}"
    return list(zip(labels,[pair('verified_moves','verified_move_bytes'),pair('verified_clusters','map_errors'),data.get('peak_c','—'),change('media_errors'),change('health_pct'),pair('pending_verify','integrity_errors'),pair('partial_moves','waiting_move'),pair('fast4','deferred4')],strict=True))


class V4System:
    label = 'V4'
    supports_move = True
    hybrid = False

    @staticmethod
    def prefers_move(links, path, policy=None):
        return True

    @staticmethod
    def apply(run, progress):
        if not (run.use_dry_queue and run.session and run.session.strict
                and run.session.opt.get('safe') and run.verify_move_sha
                and run.cfg.get('verify_clusters', True) and run.thermal_guard):
            raise MoveSafetyStop(_tr(run.lang, 'Chybí ochrany V4.', 'V4 safeguards missing.'))
        return run.move_candidate(progress)

    @staticmethod
    def recheck(run, pre_sha, pre_avg, pre_p5, before_avg, before_p5):
        file = run.current_file
        if run.cfg.get('full4'):
            if file.cand.get('metrics', {}).get('analysis_sha') != pre_sha:
                raise SourceModifiedError(_tr(run.lang, 'Obsah se od analýzy změnil.', 'Content changed since analysis.'))
            before_avg, before_p5 = (pre_avg, pre_p5) if run.cfg.get('measure4') else (None, None)
        expired = run.cfg.get('retest4')
        if run.dry_meta_in.get('ts'):
            try:
                expired = v4_age(run.dry_meta_in, run.lang) >= 86400
            except ValueError as exc:
                raise MoveSafetyStop(str(exc)) from exc
        key = (_path_key(file.clean_path), file.file_size, file.mtime_ns)
        if expired and not run.cfg.get('full4') and not run.session.opt['selective'] and not run.partial.get(key):
            if not (math.isfinite(pre_avg) and pre_avg > 0 and pre_p5 is not None
                    and math.isfinite(pre_p5) and pre_p5 >= 0):
                raise SourceModifiedError('V4 retest')
            if pre_avg >= run.threshold and (run.avg_only or pre_p5 >= run.threshold * .6):
                run.stats['fast4'] = run.stats.get('fast4', 0) + 1
                raise V4Fast(_tr(run.lang, 'Při přeměření již rychlý.', 'Fast on retest.'))
        return before_avg, before_p5
