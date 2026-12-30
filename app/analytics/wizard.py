import math
import os
import shutil
from contextlib import closing
from app.analytics.budget import saved_seconds
from app.core.games import game_guard, game_options, game_settings
from app.core.safety import (
    _db_object1322, db_guard131, wear113, x_clusters, x_db, x_disk_id, x_health, x_unsafe,
)
from app.core.windows import FREE_SPACE_RESERVE, resolve_volume_info
from app.diagnostics.profiles import device12
from app.methods.v4_system import active_hold

"""Read-only wizard projections. An archived run can never activate a write queue."""
def wizard_summary(items, selective, cap):
    """Estimate the entire scan queue, independent of any previous Pro selection."""
    if type(cap) not in (int,float) or not 1<=cap<=120 or not math.isfinite(cap):
        raise ValueError('1–120 GiB')
    total=estimated=0
    seconds=0.0
    rows=[]
    for c in items:
        size=c['size']
        m=c.get('metrics') or {}
        cost=size
        if selective:
            ranges=c.get('ranges',[])
            for a,b in ranges:
                if type(a) is not int or type(b) is not int or not 0<=a<b<=size:
                    raise ValueError('Invalid range')
            if not ranges:raise ValueError('No verified ranges')
            cs=m.get('cluster12')
            if cs:
                cost=sum((b-a)*cs for a,b in x_clusters(ranges,size,cs))
            else:
                merged=[]
                for a,b in sorted(ranges):
                    if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],b))
                    else:merged.append((a,b))
                cost=sum(b-a for a,b in merged)
        if cost<=0:raise ValueError('Invalid write estimate')
        total+=cost
        gain=saved_seconds(size,c.get('avg'),m.get('threshold'))
        if gain and gain>0:
            estimated+=1
            seconds+=gain
        if len(rows)<100:
            rows.append(dict(path=c['path'],avg=c.get('avg'),p5=c.get('p5'),cost=cost))
    return dict(selection=dict(count=len(items),cost=total,seconds=seconds,estimated=estimated),items=rows)


class WizardAPI:
    @db_guard131
    def wizard_reference(self,target,guid,game):
        # Only a previous complete scan of the same volume and scope is comparable.
        with closing(x_db(self)) as db:
            row=db.execute("select data from runs where mode='DRY-RUN' and target=? and disk=? order by rowid desc limit 1",
                           (target,guid)).fetchone()
            if row:
                d=_db_object1322(row['data'])
                policy=d.get('policy') or {}
                if (d.get('complete12') and not d.get('warning') and not d.get('alarm')
                    and not d.get('stats',{}).get('errors') and not (d.get('full4') or (d.get('cfg') or {}).get('full4'))
                    and (not (game.get('game_root') or policy.get('game_root')) or game_settings(game)==game_settings(policy))):
                    return dict(size=d.get('stats',{}).get('scanned_bytes',0))
        return {}

    def wizard_progress(self):
        return dict(getattr(self,'_wizard_probe',{}))

    @db_guard131
    def wizard_history(self):
        with closing(x_db(self)) as db:
            row=db.execute("select id,ts,target,data from runs where mode='DRY-RUN' order by rowid desc limit 1").fetchone()
            if not row:return {}
            d=_db_object1322(row['data'])
            if not isinstance(d.get('stats'),dict):return {}
            policy=d.get('policy') or {}
            return dict(id=row['id'],ts=row['ts'],target=row['target'],status=d.get('status'),stats=d['stats'],
                        game=game_settings(policy) if policy.get('game_root') else {})

    @db_guard131
    def wizard_check(self,target,guid,version=None,game=None):
        with self._lock:
            if self._running or self._starting or self._closing:return dict(error='Busy')
            if version is not None and version!=self._dry_queue_ver:return dict(error='Queue changed')
            meta=dict(self._last_dry_meta or {}) if version is not None else {}
            largest=max((c['size'] for c in self._last_dry_candidates if c.get('enabled',True)),default=0) if meta else 0
            if getattr(self,'_probing',False):return dict(error='Busy')
            if game is not None and not isinstance(game,dict):return dict(error='Game selection')
            self._probing=True
        try:
            from contextlib import ExitStack
            with ExitStack() as stack:
                return self._wizard_reserved(stack,target,guid,version,game,meta,largest)
        finally:
            with self._lock:self._probing=False

    def _wizard_reserved(self,stack,target,guid,version,game,meta,largest):
        from app.backup.recovery import _reserve_volume132
        if not target or not guid or not os.path.isdir(target):return dict(error='Target')
        vol=resolve_volume_info(target)
        disk=x_disk_id(vol)
        if not vol.get('vol_guid') or disk!=guid or (meta and (meta.get('disk')!=disk or
            os.path.normcase(os.path.abspath(meta['target']))!=os.path.normcase(os.path.abspath(target)))):
            return dict(error='Volume changed')
        _reserve_volume132(stack,target,disk,vol)
        d=device12(vol['real_root'])
        free=shutil.disk_usage(target).free
        with closing(x_db(self)) as db:
            hold=active_hold(db,disk)
        wear=wear113(d)
        hot=(d.get('temp_c') or 0)>=70
        result=dict(guid=disk,free=free,temp=d.get('temp_c'),ntfs=vol.get('fs_type')=='NTFS',
                    smart='alarm' if x_health(d) or hot or (wear is not None and wear<10) else ('warning' if wear is not None and wear<30 else 'unknown' if x_unsafe(d) else 'ok'),
                    hold=hold['reason'] if hold else '',version=version)
        if not meta and game and game.get('game_root'):
            try:
                selection=game_options(dict(game,game_check=False),target,False)
                result['game']=game_guard(selection['game_roots'])
            except (OSError,ValueError):
                result['game']=False
        if meta:
            if meta.get('method')=='replace':
                result['space']=free>=largest+FREE_SPACE_RESERVE
            if meta.get('game_root'):
                result['game']=game_guard(meta.get('game_roots') or [meta['game_root']])
        return result
