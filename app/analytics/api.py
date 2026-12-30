import json
import math
import os
import sqlite3
import time
import uuid
from contextlib import closing
from app.analytics.outcomes import project_regions, recommend_file
from app.analytics.report import x_report_html
from app.analytics.wizard import wizard_summary
from app.core.queue import QueueAPI
from app.core.safety import (
    _db_object1322, _history_dict132, db_guard131, queue_volume, x_clusters, x_db, x_json,
)
from app.core.selection import x_disk_report
from app.core.windows import resolve_volume_info
from app.diagnostics.degradation import trend12
from app.diagnostics.heatmap import aggregate, map_values
from app.diagnostics.profiles import profile12
from app.diagnostics.verification import effectiveness12, recheck_maps12

class AnalyticsAPI:
    def review_result(self, choice='', version=-1, wizard_cap=None):
        with self._lock:
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):return {}
            report=dict(self._review)
            if report.get('mode')!='DRY-RUN':return report
            if wizard_cap is not None:
                if version!=self._dry_queue_ver:return dict(error='Scan changed')
                try:
                    details=wizard_summary(self._last_dry_candidates,self._opt20['selective'],wizard_cap)
                except (ValueError,TypeError,KeyError,OverflowError):return dict(error='Invalid plan')
                if choice and (choice!='all' or details['selection']['cost']>wizard_cap*2**30):
                    return dict(error='Invalid wizard selection or write cap')
                report.update(details)
            if choice:
                if version!=self._dry_queue_ver or choice not in ('recommended','all'):
                    return dict(error='Scan changed')
                old=QueueAPI._begin_queue_edit(self)
                for item in self._last_dry_candidates:
                    item['enabled']=choice=='all' or recommend_file(item)
                self._dry_queue_ver+=1
                if not QueueAPI._commit_queue_edit(self,old):return dict(error=self._queue_error)
            candidates=self._last_dry_candidates
            best=[c for c in candidates if recommend_file(c)]
            def budget(items):
                if self._opt20['selective']:
                    total=0
                    for c in items:
                        size=c['size']
                        ranges=c.get('ranges',[])
                        cs=(c.get('metrics') or {}).get('cluster12')
                        valid=sorted((a,b) for a,b in ranges if type(a) is int and type(b) is int and 0<=a<b<=size)
                        if cs and valid:
                            total+=sum((b-a)*cs for a,b in x_clusters(valid,size,cs))
                        else:
                            merged=[]
                            for a,b in valid:
                                if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],b))
                                else:merged.append((a,b))
                            total+=sum(b-a for a,b in merged)
                    return total
                return sum(c['size'] for c in items)
            report.update(count=len(candidates),recommended=len(best),budget=budget(best),
                          total=budget(candidates),version=self._dry_queue_ver,queue=self._dry_queue_summary_locked())
            return report


    @db_guard131
    def lab_view(self,rid='',query='',cell=-1,resolution=512,metric='speed',rechecked=False):
        with closing(x_db(self)) as db:
            runs=[dict(row) for row in db.execute('select id,ts,disk,target,mode,data from runs order by rowid desc limit 100')]
            invalid=0
            for row in runs[:]:
                d=_history_dict132(row.pop('data'))
                if d is None:
                    invalid+=1
                    runs.remove(row)
                    continue
                sm=d.get('after') or d.get('before') or {}
                if not isinstance(sm,dict):sm={}
                row.update(model=sm.get('model'),temp=sm.get('temp_c'),wear=sm.get('pct_used'),writes=sm.get('tb_written'),
                           avg=db.execute('select avg(avg) from files where run=?',(row['id'],)).fetchone()[0])
            rid=rid or (runs[0]['id'] if runs else '')
            try:run=x_disk_report(db,rid)
            except (TypeError,ValueError):
                run=None
                invalid+=1
            if run and not isinstance(run['data'],dict):
                run=None
                invalid+=1
            if resolution not in (512,2048,8192):raise ValueError('Resolution')
            cells=[None]*resolution
            byte_cells={}
            verified_maps=recheck_maps12(db,rid) if rechecked else {}
            items=[]
            if run:
                for r in db.execute('select * from files where run=? order by score desc,id desc',(rid,)):
                    extra=_history_dict132(r['extra'])
                    if extra is None:
                        invalid+=1
                        continue
                    hit=False
                    if rechecked and metric in ('share12','after12','delta12'):
                        extra['post12']=verified_maps.get(r['path'],[])
                        if not extra['post12']:continue
                    if metric in ('share12','after12','delta12','avg12'):
                        if r['status']!='read_error':
                            for slot in aggregate(byte_cells,extra,resolution,metric):
                                if slot==int(cell):hit=True
                    elif metric=='p512' and r['p5'] is not None:
                        for slot,_,_,_,_ in extra.get('regions',[]):
                            key=slot*resolution//8192
                            if key==int(cell):hit=True
                            if cells[key] is None or r['p5']<cells[key][0]:cells[key]=[r['p5'],r['lim'] or 1]
                    for slot,v in project_regions(r,extra,resolution,metric):
                        if slot==int(cell):hit=True
                        if cells[slot] is None or (v<cells[slot][0] if metric in ('speed','gain') else v>cells[slot][0]):cells[slot]=[v,r['lim']]
                    if (cell<0 or hit) and query.lower() in r['path'].lower() and len(items)<300:
                        item=dict(r)
                        item.pop('extra')
                        item.update({k:v for k,v in extra.items() if k not in ('cells','ranges','regions','bytes12','post12','layout12','digest12')})
                        item['ranges']=len(extra.get('ranges',[]))
                        items.append(item)
            if byte_cells:cells=map_values(byte_cells,resolution,metric)
            incidents=[dict(row) for row in db.execute('select * from integrity131 order by stamp desc')]
            for incident in incidents:
                try:incident['path']=json.loads(incident.pop('sample')).get('path','')
                except (ValueError,TypeError,AttributeError):incident['path']='Invalid incident metadata'
            journal=[dict(row) for row in db.execute('select * from journal where closed=0 order by id desc limit 100')]
            for row in journal:
                try:
                    row['data']=json.loads(row['data'])
                    if not isinstance(row['data'],dict):raise ValueError()
                except (ValueError,TypeError):
                    row.update(stage='INVALID',data={})
            due=[dict(r) for r in db.execute('select id,due,boot,path,done from due order by done=0 desc,due limit 100')]
            plan=db.execute('select epoch from plan').fetchone()
            if run and run['mode']=='APPLY':
                checks=[]
                for check in db.execute("select path,due,done,data from due where disk=? order by id desc",(run['disk'],)):
                    info=_history_dict132(check['data'])
                    if info is None:
                        invalid+=1
                        continue
                    if info.get('origin')==rid:
                        checks.append([check['path'],check['due'],check['done'],info.get('measured'),info.get('after')])
                    if len(checks)>=100:break
                run['data']['checks']=checks
        return dict(invalid=invalid,runs=runs,run=run,cells=cells,items=items,journal=journal,incidents=incidents,due=due,plan=plan[0] if plan else None,live=self._live20)

    def calibration(self,target,block=16):
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return {}
            self._probing=True
        try:
            if not os.path.isdir(target):return {}
            return profile12(self,resolve_volume_info(os.path.abspath(target)),int(block)) or {}
        finally:
            with self._lock:self._probing=False

    def verify_refresh(self,rid):
        with self._lock:
            if self._starting or self._running or self._closing or getattr(self,'_probing',False):return dict(error='Busy')
            self._starting=True
        try:
            with closing(x_db(self)) as db:
                run=x_disk_report(db,rid)
                if not run or run['mode']!='APPLY':return dict(error='Refresh')
                block=run['data']['block']
                target=run['target']
                if not queue_volume(resolve_volume_info(target))==run['disk'] or not run['disk']:
                    return dict(error='Volume changed / Svazek se změnil')
                tasks=[]
                invalid=0
                for f in db.execute("select * from files where run=? and status='refreshed'",(rid,)):
                    extra=_history_dict132(f['extra'])
                    if extra is None:
                        invalid+=1
                        continue
                    if not (extra.get('verified12') and extra.get('id_after12') and extra.get('digest12')):continue
                    meta=dict(identity=extra['id_after12'],size=f['size'],mtime=f['mtime'],
                              safe=run['data']['policy'].get('safe',False),sha=extra['digest12'],
                              target=target,origin=rid,block=block,before=f['avg'],after=f['after'],
                              limit=f['lim'],avg_only=extra.get('avg_only12'),manual12=True,days=-1)
                    payload=x_json(meta)
                    key=db.execute("insert into due(disk,path,due,boot,data,done) values(?,?,?,'',?,-3)",
                                   (run['disk'],f['path'],int(time.time()),payload)).lastrowid
                    tasks.append(dict(id=key,path=f['path'],disk=run['disk'],data=payload))
                if not tasks:return dict(invalid=invalid,error='No SHA-verified files / Bez ověřených souborů')
                db.commit()
                cfg=dict(target=target,method='replace',apply=False,auto_trim=False,full_refresh=False,
                         block_mb=block,planned_volume=run['disk'],thermal_guard=True)
                started=False
                try:
                    result=self._start_job_inner(cfg,'VERIFY',tasks)
                    started=bool(result.get('ok'))
                    return dict(result,invalid=invalid)
                finally:
                    if not started:
                        db.executemany("delete from due where id=? and done=-3",[(r['id'],) for r in tasks])
                        db.commit()




        except (ValueError,RuntimeError,TypeError,AttributeError,OSError,KeyError,sqlite3.Error) as exc:
            return dict(error=str(exc))
        finally:
            with self._lock:self._starting=False

    @db_guard131
    def comparison12(self,rid,other='',resolution=512,rechecked=False):
        if resolution not in (512,2048,8192):raise ValueError('Resolution')
        with closing(x_db(self)) as db:
            run=x_disk_report(db,rid)
            if not run:return {}
            result={}
            if run['mode']=='APPLY':
                result['effect']=effectiveness12(db,rid)
                lookup={}
                for metric in ('share12','after12','delta12'):
                    lookup[metric]={}
                verified_maps=recheck_maps12(db,rid) if rechecked else {}
                for row in db.execute("select extra,path from files where run=? and status='refreshed'",(rid,)):
                    e=_db_object1322(row[0])
                    if rechecked:e['post12']=verified_maps.get(row[1],[])
                    if not e.get('post12'):continue
                    post={k:n for k,n,*_ in e['post12']}
                    e['bytes12']=[b for b in e.get('bytes12',[]) if post.get(b[0])==b[1]]
                    for metric,cells in lookup.items():
                        for _ in aggregate(cells,e,resolution,metric):pass
                result['panels']=[map_values(c,resolution,k) for k,c in lookup.items()]
            if other:
                old=x_disk_report(db,other)
                if (not old or not run['disk'] or old['disk']!=run['disk'] or not old['data'].get('block')
                        or old['data']['block']!=run['data'].get('block') or old['mode']!='DRY-RUN' or run['mode']!='DRY-RUN'):
                    return dict(error='Volume / block mismatch')
                changed=[]
                sql="""select a.path,a.avg,b.avg,a.extra,b.extra from files a join files b
                       on a.disk=b.disk and a.path=b.path and a.size=b.size and a.mtime=b.mtime
                       where a.run=? and b.run=? and a.status='scan' and b.status='scan' and a.avg>0 and b.avg>0"""
                for path,now,then,ne,oe in db.execute(sql,(rid,other)):
                    aa,bb=_db_object1322(ne),_db_object1322(oe)
                    if aa.get('busy') or bb.get('busy') or not aa.get('id_before12') or aa['id_before12']!=bb.get('id_before12'):continue
                    if not (type(now) in (int,float) and type(then) in (int,float) and math.isfinite(now) and math.isfinite(then) and now>0 and then>0):continue
                    pct=100*(now/then-1)
                    if not math.isfinite(pct):continue
                    changed.append([path,then,now,round(pct,1)])
                result.update(matched=len(changed),changes=sorted(changed,key=lambda r:r[3])[:100])
            return result


    @db_guard131
    def lab_trend(self,fid):
        with closing(x_db(self)) as db:
            sql=("select ts,avg,p5,after,score,status,size,mtime,"
                 "case when json_valid(extra) then case when json_type(extra)='object' then json_extract(extra,'$.block12') end end as block,"
                 "case when json_valid(extra) then case when json_type(extra)='object' then json_extract(extra,'$.busy') end end as busy,"
                 "case when json_valid(extra) then case when json_type(extra)='object' then json_extract(extra,'$.id_before12') end end as identity "
                 "from files where (disk,path)=(select disk,path from files where id=?) order by id desc limit 100")
            return [dict(row) for row in db.execute(sql,(int(fid),))]

    @db_guard131
    def decline12(self,fid):
        rows=self.lab_trend(fid)
        if isinstance(rows,dict):return rows
        return trend12([r for r in rows if r['status'] in ('scan','verified')])

    @db_guard131
    def lab_export(self,rid):
        try:
            with closing(x_db(self)) as db:content=x_report_html(db,str(rid),self._lang)
            path=os.path.join(self._data_dir,'sgr-report-'+uuid.uuid4().hex[:12]+'.html')
            with open(path,'x',encoding='utf-8') as f:f.write(content)
            return path
        except (ValueError,sqlite3.Error,OSError) as exc:return dict(error=str(exc))
