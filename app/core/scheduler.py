import os
import statistics
import time
from contextlib import closing
from app.core.paths import display_path, to_win32_path
from app.core.safety import _db_object1322, _history_dict132, db_guard131, x_boot, x_db
from app.core.windows import (
    CLOUD_FILE_MASK, FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT, _tr,
)


class ScheduleAPI:
    @db_guard131
    def lab_tick(self,force=False):
        with self._lock:
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):return {}
            options=dict(self._opt20)
        if not (options['delay'] or options.get('long_term') or options['reboot'] or options['schedule'] or force):return {}
        now=int(time.time())
        with closing(x_db(self)) as db:
            if options['delay'] or options.get('long_term') or options['reboot'] or force:
                rows=list(map(dict,db.execute("""select * from due where done=0 and case when json_valid(data) then
                    json_type(data,'$.target')='text' and length(trim(json_extract(data,'$.target')))>0
                    and json_type(data,'$.block')='integer' and json_extract(data,'$.block') between 1 and 256
                    else 0 end and
                    ((? and coalesce(json_extract(data,'$.days'),0)<30) or (due<=? and ((boot='' and case when coalesce(json_extract(data,'$.days'),0)>=30 then ? else ? end) or (boot<>'' and ? and abs(cast(boot as integer)-?)>120))))
                    order by due limit 1000""",(int(force),now,int(bool(force or options.get('long_term'))),int(options['delay']),int(options['reboot']),int(x_boot())))))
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

    def lab_estimate(self):
        with self._lock:
            files=[c for c in self._last_dry_candidates if c.get('enabled',True)]
            total=sum(c['size'] for c in files)
            selected=sum(sum(b-a for a,b in c.get('ranges',[])) for c in files) if self._opt20['selective'] else total
            rate=self._opt20['rate'] or (statistics.median(c['avg'] for c in files if c.get('avg')) if any(c.get('avg') for c in files) else 0)
        return dict(bytes=selected,seconds=(2*total+selected)/max(1,rate*1e6) if rate else None)

    def lab_find(self,path):
        root=to_win32_path(os.path.abspath(str(path)))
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
                        try:
                            if e.stat(follow_symlinks=False).st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):continue
                            if e.is_dir(follow_symlinks=False):pending.append(e.path)
                            elif e.name.lower().endswith(('.ssdrefresh.tmp','.ssdrefresh.bak')):hits.append(display_path(e.path))
                        except OSError:
                            errors+=1
            except OSError:errors+=1
        return dict(matches=hits,entries=seen,errors=errors,limit=seen>=50000 or len(hits)>=200)
