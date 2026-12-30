import math
import os
import re
import threading
import time
from contextlib import closing
from pathlib import Path
from app.analytics.budget import (
    budget_plan, explain_run, matched_methods, method_stats, retention_summary,
)
from app.backup.windows import x_bitlocker
from app.core.games import game_library, game_options, game_selection
from app.core.locking import x_locked
from app.core.paths import _path_key, to_win32_path
from app.core.queue import QueueAPI, map_identity151, map_queue151, map_busy151
from app.core.safety import (
    _db_object1322, _history_dict132, db_guard131, x_cluster_size, x_db, x_disk_id,
    x_fingerprint,
)
from app.core.scanner import confirm_slow_zone
from app.core.telemetry import get_pcie_link_map, query_drive_telemetry
from app.core.windows import (
    AlignedBuffer, CLOUD_FILE_MASK, FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT,
    UNSUPPORTED_ATTR_MASK, _tr, resolve_volume_info,
)
from app.diagnostics.all_files import wide_worker
from app.diagnostics.latency import LAT_MS, MAP_N, age_group, age_summary, data_age, diag_info
from app.diagnostics.performance import BENCH_KIB, probe_files131
from app.diagnostics.sample import file_sampler
from app.diagnostics.survey import diag_worker, survey_history

class DiagnosticAPI:
    def scan_all_files(self,root,threshold,block,thermal):
        try:
            if not isinstance(root,str) or not re.match(r'^[A-Za-z]:[\\/]',root) or ':' in root[2:]:
                raise ValueError('Local folder / Místní složka')
            root=os.path.abspath(root)
            if not os.path.isdir(root):raise ValueError('Folder / Složka')
            for p in (Path(root),*Path(root).parents):
                if os.lstat(p).st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
                    raise ValueError('Redirected or offline folder / Přesměrovaná nebo offline složka')
            v=resolve_volume_info(root)
            if v.get('is_subst') or not v.get('vol_guid') or len(v.get('phys_nums',[]))!=1 or v.get('drive_type') not in (2,3):
                raise ValueError('Local volume / Místní svazek')
            if type(block)!=int or not 1<=block<=256 or type(threshold) not in (int,float) or not 0<threshold<1e6 or type(thermal)!=int or not 45<=thermal<=95:
                raise ValueError('MB/s · MiB · °C')
            with self._lock:
                if self._running or self._starting or self._closing or self._probing:raise ValueError('Busy')
                self._stop_event.clear()
                self._pause_event.clear()
                self._pause_started_at=None
                self._paused_accum_s=0
                self._started_at=time.perf_counter()
                self._progress=dict(self._empty_progress(),mode='all_files')
                self._stats=self._empty_stats()
                self._running=True
                self._job_kind='all_files'
                self._status=_tr(self._lang,'Všechny dostupné soubory · pouze čtení','All accessible files · read only')
                self._current_file=root
                self._review={}
                try:
                    self._worker_thread=threading.Thread(target=wide_worker,args=(self,root,v,float(threshold),block*2**20,min(70,int(thermal))),daemon=True)
                    self._worker_thread.start()
                except BaseException:
                    self._running=False
                    self._job_kind=''
                    self._worker_thread=None
                    raise
            return dict(ok=True)
        except Exception as exc:return dict(ok=False,error=str(exc))

    def quick_files(self,root='',depth=25,threshold=1000,game='',archives=False,selection=None):
        with self._lock:
            if not root:return dict(info=getattr(self,'_sample',{}),running=self._running and self._job_kind=='sample')
            if self._running or self._starting or self._closing or self._probing:return dict(error='Busy')
            self._starting=True
        try:
            if type(threshold) not in (int,float) or type(depth) is not int or not isinstance(root,str):
                return dict(error='Quick / MB/s')
            if depth not in (25,200,1000) or not 0<threshold<1e6:return dict(error='Quick / MB/s')
            if not re.match(r'^[A-Za-z]:[\\/]',root) or not os.path.isdir(root):return dict(error='Local folder / Místní složka')
            v=resolve_volume_info(root)
            if v.get('is_subst') or not v.get('vol_guid') or len(v.get('phys_nums',[]))!=1 or v.get('drive_type') not in (2,3):
                return dict(error='Local volume / Místní svazek')
            opts=dict(self._opt20)
            if game:
                try:opts.update(game_options(dict(selection or {},game_root=game,game_archives=archives),root))
                except (ValueError,OSError) as exc:return dict(error=str(exc))
            with self._lock:
                if self._closing or self._running or self._probing:return dict(error='Busy')
                self._pause_event.clear()
                self._stop_event.clear()
                self._pause_started_at=None
                self._paused_accum_s=0
                self._progress=self._empty_progress()
                self._stats=self._empty_stats()
                self._sample={}
                self._running=True
                self._job_kind='sample'
                self._status='Quick · '+root
                self._current_file=root
                try:
                    self._worker_thread=threading.Thread(target=file_sampler,args=(self,root,v,depth,threshold,opts),daemon=True)
                    self._worker_thread.start()
                except BaseException:
                    self._running=False
                    self._job_kind=''
                    self._worker_thread=None
                    raise
                return dict(ok=True)
        except Exception as exc:return dict(error=str(exc))
        finally:
            with self._lock:self._starting=False


    def survey_view(self,root,stamp=0):
        v=self.diag_preview(root)
        if not v['ok']:return v
        rows=survey_history(self,v['info'])
        item=next((x for x in rows if x['stamp']==stamp),None) if stamp else (rows[0] if rows else None)
        visits=[0]*MAP_N
        slow=[0]*MAP_N
        last=[0]*MAP_N
        for row in rows:
            cells=row.get('cells')
            last_seen=row.get('last_seen')
            limit=row.get('limit')
            if (not isinstance(cells,list) or not isinstance(last_seen,list)
                    or len(cells)!=MAP_N or len(last_seen)!=MAP_N
                    or type(limit) not in (int,float)):continue
            for i,ms in enumerate(cells):
                if ms is not None:
                    visits[i]+=1
                    slow[i]+=int(ms>limit)
                    last[i]=max(last[i],last_seen[i])
        return dict(ok=True,rows=[[r.get(k) for k in ('stamp','updated','depth','done','total','status')] for r in rows],
                    item=item,visits=visits,slow=slow,last=last)

    @db_guard131
    def insight_view(self,target,rid='',query='',age=-1):
        vol=resolve_volume_info(target)
        disk=x_disk_id(vol)
        if not disk:return dict(error='Disk?')
        with closing(x_db(self)) as db:
            runs=[dict(row) for row in db.execute("select id,ts,mode,target from runs where disk=? and mode not in ('APPLY','VERIFY') order by rowid desc limit 100",(disk,))]
            chosen=next((r for r in runs if r['id']==rid),None) if rid else (runs[0] if runs else None)
            files=[]
            stats=[]
            signs=[]
            invalid=set()
            if chosen:
                rid=chosen['id']
                stats=age_summary(db.execute("select ts,size,mtime,avg,p5,lim from files where run=? and status='scan'",(rid,)))
                data=_history_dict132(db.execute("select data from runs where id=?",(rid,)).fetchone()[0])
                if data is None:invalid.add(('runs',rid))
                else:
                    try:signs=explain_run(data,stats)
                    except (TypeError,AttributeError,ValueError):invalid.add(('runs',rid))
                for row in db.execute("select id,ts,path,size,mtime,avg,p5,score,lim from files where run=? and status='scan' order by score desc,id desc",(rid,)):
                    days=data_age(row['ts'],row['mtime'])
                    if (age!=-1 and age_group(days)!=age) or query.lower() not in row['path'].lower():continue
                    recent=db.execute("select max(ts) from files where disk=? and path=? and size=? and mtime=? and status='refreshed' and ts<=?",(disk,row['path'],row['size'],row['mtime'],row['ts'])).fetchone()[0]
                    files.append(dict(row,days=days,last=recent))
                    if len(files)>=200:break
            delays=[]
            for row in db.execute("select id,path,due,done,data from due where disk=? order by id desc limit 1000",(disk,)):
                x=_history_dict132(row['data'])
                if x is None or not isinstance(x.get('origin',''),str):
                    invalid.add(('due',row['id']))
                    continue
                if query.lower() not in row['path'].lower():continue
                delays.append(dict(path=row['path'],days=x.get('days'),due=row['due'],done=row['done'],measured=x.get('measured'),before=x.get('before'),after=x.get('after'),origin=x.get('origin','')[:8],ts=x.get('checked')))
                if len(delays)>=200:break
            return dict(runs=runs,chosen=chosen,ages=stats,files=files,signs=signs,delays=delays,methods=method_stats(db,disk,invalid),matched=matched_methods(db,disk,invalid),retention=retention_summary(db,disk,invalid),invalid=len(invalid))

    @db_guard131
    def insight_file(self,fid,index=-1):
        with closing(x_db(self)) as db:
            row=db.execute('select * from files where id=? and status=?',(int(fid),'scan')).fetchone()
            if not row:return dict(error='Scan?')
            details=_db_object1322(row['extra']).get('detail12')
            trend=[dict(r) for r in db.execute('select ts,status,avg,p5,after from files where disk=? and path=? order by id desc limit 20',(row['disk'],row['path']))]
        if index==-1:return dict(path=row['path'],detail=details,trend=trend)
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return dict(error='Busy')
            self._starting=True
        try:
            if not details or not 0<=index<len(details['worst']):return dict(error='Block?')
            win=to_win32_path(row['path'])
            st=os.lstat(win)
            if (not details.get('identity') or x_fingerprint(st)!=details['identity'] or x_disk_id(resolve_volume_info(row['path']))!=row['disk']
                    or st.st_file_attributes&(FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK|UNSUPPORTED_ATTR_MASK)):
                return dict(error='File changed / Soubor se změnil')
            off,n=details['worst'][index][:2]
            if not 0<n<=256*2**20 or off%4096 or off<0 or off+n>st.st_size:return dict(error='Range')
            block=((n+4095)//4096)*4096
            with x_locked(win,details['identity']):
                buf=AlignedBuffer(block)
                try:return dict(readings=[round(confirm_slow_zone(win,off,buf,block),2) for _ in range(3)])
                finally:buf.close()
        except Exception as exc:return dict(error=str(exc))
        finally:
            with self._lock:self._starting=False

    def plan_budget(self,limit,mode,commit=-1):
        with self._lock:
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):return dict(error='Busy')
            if type(commit) is not int:return dict(error='Invalid commit')
            if commit!=-1 and self._dry_queue_ver!=commit:return dict(error='Změna fronty / Queue changed')
            try:
                plan=budget_plan(self._last_dry_candidates,float(limit)*2**30,mode,self._opt20['selective'])
            except (ValueError,TypeError,OverflowError) as exc:
                return dict(error=str(exc))
            if commit!=-1 and plan['rows']:
                old=QueueAPI._begin_queue_edit(self)
                selected={r['path'] for r in plan['rows']}
                for c in self._last_dry_candidates:c['enabled']=bool(c.get('enabled',True) and c['path'] in selected)
                self._dry_queue_ver+=1
                if not QueueAPI._commit_queue_edit(self,old):return dict(error=self._queue_error)
            return dict(plan,version=self._dry_queue_ver,summary=self._dry_queue_summary_locked())

    def game_selection(self,paths):
        try:return game_selection(paths)
        except (ValueError,OSError) as exc:return {'error':str(exc)}

    @db_guard131
    def library_view(self,extra=''):
        games=game_library(extra)
        with closing(x_db(self)) as db:
            for game in games:
                target=game['path']
                run=db.execute("select id,ts from runs where target=? collate nocase and mode='DRY-RUN' order by rowid desc limit 1",(target,)).fetchone()
                if not run:continue
                rows=db.execute("select size,avg,lim from files where run=? and status='scan' and avg>0",(run['id'],))
                size=seconds=slow=0
                for n,v,t in rows:
                    size+=n
                    seconds+=n/1e6/v
                    if t and v<t:slow+=n
                game.update(size=size,slow=slow,avg=size/1e6/seconds if seconds else None,ts=run['ts'])
                game['last']=db.execute("select max(f.ts) from files f join runs r on f.run=r.id where r.target=? collate nocase and f.status='refreshed'",(target,)).fetchone()[0]
        return games

    def link_view(self,target):
        vol=resolve_volume_info(target)
        root=vol.get('real_root','')
        if not root or not re.fullmatch(r'[a-zA-Z]:\\',root):return dict(error='Drive root / Kořen jednotky')
        d=query_drive_telemetry(root,pcie_map=get_pcie_link_map())
        d['fs_type']=vol.get('fs_type') or d.get('fs_type')
        d['cluster']=x_cluster_size(root)
        d['bitlocker']=x_bitlocker(root[:2])
        return {k:d.get(k) for k in ('model','drive','bus_type','firmware','pcie_cur_gen','pcie_cur_width','pcie_max_gen','pcie_max_width','logical_sector_b','physical_sector_b','cluster','bitlocker','fs_type','trim','temp_c','health_pct')}



    def measure131(self,cfg,baseline):
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return dict(ok=False,reason='busy')
            self._probing=True
        try:
            self._wizard_probe=dict(stage="volume")
            value=float(baseline)
            if not math.isfinite(value) or not 0<value<=1000000:return dict(ok=False,reason='scope')
            return probe_files131(self,cfg,value)
        except Exception as exc:return dict(ok=False,reason='io',error=str(exc))
        finally:
            with self._lock:self._wizard_probe={};self._probing=False

    def diag_preview(self,root):
        try:
            if not self._admin_mode:raise ValueError("Vyžaduje správce / Administrator required")
            if not re.fullmatch(r'[A-Za-z]:\\',root):raise ValueError("Vyber kořen jednotky / Select a drive root")
            return dict(ok=True,info=diag_info(root))
        except Exception as exc:return dict(ok=False,error=str(exc))

    def diag_start(self,root,expected,mib,limit,retry,depth=10000,resume=0,partition=False,benchmark='',kib=0):
        if benchmark not in ('','sample','full') or (benchmark and (type(kib)!=int or kib not in BENCH_KIB
                or partition or resume or retry or mib or depth!=10000)):
            return dict(ok=False,error='Benchmark parameters')
        if type(partition)!=bool or (partition and (resume or depth!=10000)):
            return dict(ok=False,error='Full partition only')
        if type(depth) is not int or depth not in (25,200,1000,10000) or type(resume) is not int or resume<0 or (resume and depth!=10000):
            return dict(ok=False,error='Depth')
        preview=self.diag_preview(root)
        if not preview['ok']:return preview
        if expected!=preview['info'] or type(mib) is not int or mib not in (0,1,2,4,8,16) or type(limit) not in (int,float) or not .1<=limit<=60000:
            return dict(ok=False,error="Disk / parameters")
        with self._lock:
            if self._running or self._starting or self._probing or self._closing:
                return dict(ok=False,error="Busy")
            self._stop_event.clear()
            self._pause_event.clear()
            self._pause_started_at=None
            self._paused_accum_s=0
            self._started_at=time.perf_counter()
            self._progress=self._empty_progress()
            self._progress.update(mode='exact',pct=0,total_bytes=expected['length'] if partition else expected['total'])
            self._stats=self._empty_stats()
            self._job_kind='benchmark' if benchmark else 'lba'
            self._current_file=root
            self._status='LBA · '+_tr(self._lang,'Pouze čtení','Read only')
            self._running=True
            if benchmark:
                self._bench131=dict(benchmark=benchmark,status='Starting',target=root,disk=expected['disk'],total=expected['total'],done=0)
            else:self._diag_raw={}
            try:
                self._worker_thread=threading.Thread(target=diag_worker,args=(self,root,preview['info'],kib*1024 if benchmark else mib*1048576,limit,retry is True,depth,resume,partition,benchmark),daemon=True)
                self._worker_thread.start()
            except BaseException as exc:
                self._running=False
                self._worker_thread=None
                self._job_kind=''
                self._status=str(exc)
                if not isinstance(exc,Exception):raise
                return dict(ok=False,error=str(exc))
        return dict(ok=True)

    def benchmark_files15(self, stamp, slot, selection=False):
        """Intersect the actual read requests with a scan snapshot. Never change selection."""
        if type(slot) is not int or not 0 <= slot < 512 or type(stamp) is not int:
            return dict(error='slot')
        with self._lock:
            d = getattr(self, '_bench131', {})
            files = self._diag_files
            if (map_busy151(self) or d.get('status') != 'OK' or type(d.get('stamp')) is not int or d.get('stamp') != stamp
                    or d['curve'][slot] is None):
                return dict(error='stale')
        total, block = d['total'], d['block']
        if d['benchmark'] == 'sample':
            blocks = total // block
            count = min(512, blocks)
            request = (slot * count + 511) // 512
            start = (blocks-1) * request // max(1, count-1) * block
            stop = start + block
        else:
            # bench_pass assigns each request using its starting byte.
            step = 512 * block
            start = (slot * total + step-1) // step * block
            stop = min(total, ((slot+1) * total + step-1) // step * block)
        result = dict(first=start // d['sector'], last=(stop-1) // d['sector'], paths=[])
        if not map_identity151(d,files) or not files.get('ranges'):
            return dict(result, error='scan')
        hits = {}
        for a,b,path,_ in files['ranges']:
            overlap = min(b,stop) - max(a,start)
            if overlap > 0:
                hits[path] = hits.get(path,0) + overlap
        result.update(paths=sorted(hits.items(), key=lambda pair:-pair[1])[:100],
                      truncated=bool(files.get('truncated') or len(hits)>100),
                      target=files.get('target',''))
        with self._lock:
            if (map_busy151(self) or self._diag_files is not files or self._bench131 is not d
                    or d.get('stamp') != stamp):
                return dict(error='stale')
            meta = getattr(self, '_last_dry_meta', None) or {}
            run_id = files.get('run_id')
            result['map_partial'] = bool(files.get('truncated'))
            result['can_select'] = map_queue151(d,files,meta,stamp) and not getattr(self,'_opt20',{}).get('diagnostic')
            if selection and result['can_select']:
                queue = [(c['path'], c['size']) for c in self._last_dry_candidates]
                result.update(version=self._dry_queue_ver, run_id=run_id)
            else:
                return result
        # The table is a preview. Use all indexed overlaps for the actual queue.
        keys_hit = {_path_key(path) for path in hits}
        indexed = {_path_key(row[2]) for row in files['ranges']}
        disabled, count, size = [], 0, 0
        for path, length in queue:
            key = _path_key(path)
            if key not in indexed:
                return dict(result, can_select=False, map_partial=True)
            if key in keys_hit:
                count += 1
                size += length
            else:
                disabled.append(path)
        return dict(result, disabled=disabled, count=count, size=size)

    def diag_view(self,raw=False,slot=-1,lba=''):
        with self._lock:
            if raw=='benchmark':
                return dict(data=getattr(self,'_bench131',{}),busy=self._running,active=self._running and self._job_kind=='benchmark')
            files=self._diag_files
            d=self._diag_raw if raw else files
            active=self._running and self._job_kind=='lba'
            paired=self._diag_pair
        res=dict(data={k:v for k,v in d.items() if k!='ranges'},active=active,edges=LAT_MS,pair=paired,paths=[])
        if not d.get('total'):return res
        sector,total=d['sector'],d['total']
        if lba!='':
            if not str(lba).isascii() or not str(lba).isdigit() or len(str(lba))>18 or int(lba)>=total//sector:return dict(res,error='LBA')
            a=int(lba)*sector
            b=a+sector
        elif type(slot) is int and 0<=slot<MAP_N:
            a=(slot*total+MAP_N-1)//MAP_N
            b=((slot+1)*total+MAP_N-1)//MAP_N
        else:return res
        res.update(first=a//sector,last=(b-1)//sector)
        if d.get('partition') or files.get('stale15') or files.get('complete') is False:return res
        if not map_identity151(d,files):return res
        for start,end,path,offset in files['ranges']:
            if start<b and end>a:
                res['paths'].append([max(a,start)//sector,(min(b,end)-1)//sector,path,offset+max(0,a-start)])
                if len(res['paths'])>=100:
                    res['more']=True
                    break
        with self._lock:
            if self._diag_files is not files or self._running and self._job_kind in ('apply','apply_queue'):
                res.update(paths=[], more=False)
        return res
