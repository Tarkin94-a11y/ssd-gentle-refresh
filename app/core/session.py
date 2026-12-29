import math
import os
import shutil
import statistics
import time
import uuid
from collections import deque
from app.analytics.budget import detail_map, saved_seconds
from app.analytics.outcomes import low_gain_history, outcome, region_details
from app.backup.windows import x_bitlocker, x_smart
from app.core.locking import x_blocks_to_map, x_locked
from app.core.policy import policy_path, protected_location
from app.core.paths import check_pause_and_stop, compute_p5, is_cloud_entry, to_win32_path
from app.core.safety import (
    telemetry_message, XLoad, _X, _db_object1322, x_boot, x_bucket, x_busy, x_cluster_size,
    x_db, x_disk_id, x_excluded, x_fingerprint, x_json, x_reference, x_score,
    x_thread_priority, x_unsafe,
)
from app.core.scanner import scan_file_blocks
from app.core.selection import x_disk_report
from app.core.windows import (
    FILE_ATTRIBUTE_REPARSE_POINT, MIN_P5_BLOCK_BYTES, MoveSafetyStop, SourceModifiedError,
    StopRequested, _tr, _win32_path_state, resolve_volume_info,
)
from app.diagnostics.degradation import response12
from app.diagnostics.heatmap import byte_map
from app.diagnostics.latency import diag_file_start, diag_index, lat_add
from app.diagnostics.profiles import learn12
from app.diagnostics.verification import paired12, repeat_warning12
from app.methods.v2_hybrid import hybrid_report
from app.methods.v4_system import v4_alarm, v4_excluded, v4_hold, v4_peak, v4_summary


class XRun:
    def __init__(self,api,cfg,drive):
        self.api,self.cfg,self.opt,self.drive=api,cfg,cfg['x20'],drive
        self.id=uuid.uuid4().hex
        self.db=x_db(api)
        try:
            self._initialize132(api,cfg,drive)
        except BaseException:
            self.db.close()
            if getattr(self,'load',None):self.load.close()
            raise
    def _initialize132(self,api,cfg,drive):
        self.disk=cfg['disk20']
        self.root=cfg['real_root']
        self.trials={}
        self.pre_bins=[0]*12
        self.diag=diag_file_start(self)
        self.cs=x_cluster_size(self.root)
        try:self.capacity=shutil.disk_usage(self.root).total
        except OSError:self.capacity=0
        self.power_at=self.deadline=0
        self.current=None
        self.low=False
        self.start=time.time()
        self.samples=[deque(maxlen=200) for _ in range(5)]
        self.last={}
        self.blocks=[]
        self.ext=[]
        self.capture=False
        self.measure={}
        self.comparisons=[]
        self.after_blocks=[]
        self.strict=self.opt['safe'] or self.opt['selective']
        self.load=XLoad(api._active_disk_phys if self.opt['load'] or (self.opt.get('calibrate12') and not cfg['apply']) else None)
        self.mode=cfg.get('xmode') or ('APPLY' if cfg['apply'] else 'DRY-RUN')
        self.data={'before':x_smart(drive),'bitlocker':x_bitlocker(drive),'cluster':self.cs,'capacity':self.capacity,
                   'status':'RUNNING','policy':self.opt,'block':cfg['block_mb'],'method':cfg['method'],'io':[]}
        self.data['full4']=bool(cfg.get('full4'))
        self.db.execute('insert into runs values(?,?,?,?,?,?)',(self.id,int(self.start),self.disk,cfg['target'],self.mode,x_json(self.data)))
        self.db.commit()
        for row in self.db.execute('select avg,size from files where disk=? and avg>0 order by id desc limit 2000',(self.disk,)):
            b=self.samples[x_bucket(row['size'])]
            if len(b)<200:b.append(row['avg'])
        if self.opt['low']:self.low=bool(x_thread_priority(True))
        _X.run=self
    def log(self,cs,en,kind='info'):
        self.api._emit_log(_tr(self.api._lang,cs,en)+'\n',kind)
    def finish(self,stats,status):
        try:
            self.data.update(after=x_smart(self.drive),stats=stats,status=status,seconds=round(time.time()-self.start,1))
            for sample in (self.data['before'],self.data['after']):v4_peak(self,sample)
            if self.data.get('peak_c') is not None:stats['peak_c']=self.data['peak_c']
            if stats.get("move_mode"):
                self.data["hybrid_rows"]=hybrid_report(stats,self.api._lang)
            if self.opt.get('selective') and not self.cfg['apply'] and x_unsafe(self.data['after']):
                self.data.update(complete12=False, warning=True)
                status=self.data['status']=telemetry_message(self.data['after'], self.api._lang)
            if self.opt['safe']:
                if x_unsafe(self.data['after']) and not self.data.get('alarm'):
                    v4_alarm(self,self.data['after'],'SMART / temperature')
                    self.api._emit_log(telemetry_message(self.data['after'],self.api._lang)+'\n','err')
                if self.data.get("alarm") or self.data.get("missing_telemetry"):
                    self.data["clean_scan4"]=False
                    self.data["warning"]=True
                    status=self.data["status"]=(status+' · ' if self.cfg['apply'] else '')+_tr(self.api._lang,"Varování V4. Zkontroluj SMART a opakuj Scan.",
                                                   "V4 warning. Check SMART and repeat Scan.")+" "+telemetry_message(self.data["after"],self.api._lang)
                if self.data.get('clean_scan4') and not self.data.get('alarm') and not self.data.get('missing_telemetry') and self.data['after']['temp_c']<70:
                    self.db.execute('delete from v4hold where disk=?',(self.disk,))
                self.data['v4_rows']=v4_summary(self.data,self.api._lang)
                for key in ('before','after'):
                    self.data[key]={k:v if not isinstance(v,float) or math.isfinite(v) else None for k,v in self.data[key].items()}
                if self.data.get('missing_telemetry'):
                    self.data['v4_rows'].append(('SMART',_tr(self.api._lang,'Neúplná telemetrie','Incomplete telemetry')))
                if self.data.get('alarm'):self.data['v4_rows'].append(('SMART',x_json(self.data['alarm'])))
                self.data['data_only4']=bool(self.cfg.get('data_only4'))
            learn12(self)
            self.data['thresholds']=[x_reference(s,self.cfg['threshold']) for s in self.samples]
            self.data['delta']={k:round(self.data['after'][k]-v,6) for k,v in self.data['before'].items()
                if isinstance(v,(float,int)) and isinstance(self.data['after'].get(k),(float,int))}
            self.data['program_gib']=round(stats.get('refreshed_bytes',0)/2**30,5)
            if self.cfg['apply']:
                pairs=[]
                for row in self.db.execute("select * from files where run=? and status='refreshed'",(self.id,)):
                    details=_db_object1322(row['extra'])
                    pairs.append(dict(size=row['size'],avg=row['avg'],p5=row['p5'],slow=details.get('slow'),
                                      after=row['after'],after_avg=row['after'],after_p5=details.get('after_p5'),
                                      after_slow=details.get('after_slow')))
                self.data['outcome']=outcome(pairs)
            if 'tb_written' in self.data['delta']:
                self.data['device_gib']=round(self.data['delta']['tb_written']*1e12/2**30,5)
            self.db.execute('update runs set data=? where id=?',(x_json(self.data),self.id))
            if self.cfg['apply']:
                self.api._review=dict(mode='APPLY',id=self.id,data=self.data)
            self.db.execute("update journal set closed=1 where run=? and closed=0 and stage in ('DISCOVERED','SCANNED','FINAL_VERIFIED')",(self.id,))
            self.db.commit()
            if self.cfg['apply']:self.log('SMART po obnově • ','SMART after refresh • ')
            if self.cfg['apply']:self.api._emit_log('Δ '+x_json(self.data['delta'])+'\n','info')
        finally:
            try:
                self.diag['status']=status
                if self.cfg['apply']:
                    self.api._diag_files['stale15'] = True  # Preserve the historical latency map.
                    self.api._diag_pair={k:self.diag[k] for k in ('paired','pre','post','target','block')}
                elif not self.cfg.get('xmode'):
                    self.api._diag_files=self.diag
            finally:
                _X.run=None
                try:
                    if self.low:x_thread_priority(False)
                finally:
                    try:
                        self.load.close()
                    finally:
                        self.db.close()
    def low_gain(self,path,size,mtime):
        if not self.opt.get('skip_low'):return False
        return low_gain_history(self.db,self.disk,path,size,mtime)

    def skip_low(self,path,size,mtime):
        if not self.cfg['apply'] or not self.low_gain(path,size,mtime):return False
        self.data['low_gain_skipped']=self.data.get('low_gain_skipped',0)+1
        self.log('Malý přínos ve dvou obnovách • '+path,'Low gain in two refreshes • '+path,'warn')
        return True

    def before_file(self,p,size):
        self.current=None
        self.measure={}
        self.ext=[]
        self.pre_bins=[0]*12
        self.after_blocks=[]
        self.blocks=[]
        self.busy=False
        policy=self.cfg.get('write_policy')
        protected=False
        if policy and policy['system'] and self.cfg.get('xmode')!='VERIFY':
            actual=policy_path(p,policy)
            protected = protected_location(actual, policy)
        if protected:
            self.data['protected_paths']=self.data.get('protected_paths',0)+1
        if protected or x_excluded(p,self.opt):
            self.data['excluded']=self.data.get('excluded',0)+1
            return False
        if self.cfg['apply'] and self.opt['interval']:
            hit=self.db.execute("select 1 from files where disk=? and path=? collate nocase and status like 'refreshed%' and ts>? limit 1",
                (self.disk,p,int(time.time())-86400*self.opt['interval'])).fetchone()
            if hit:
                self.data['interval_skips']=self.data.get('interval_skips',0)+1
                return False
        d=self.load.sample()
        if d:
            if len(self.data['io'])<500 and (not self.data['io'] or self.data['io'][-1]!=d):self.data['io'].append(d)
            self.api._live20=d
        self.busy=x_busy(d)
        if self.busy and not self.opt.get('load'):
            self.data['busy12']=self.data.get('busy12',0)+1
            return True
        if self.busy:
            self.log('Disk je vytížený, měření odkládám.','Busy disk, delaying measurement.','warn')
            for _ in range(10):
                if self.api._stop_event.wait(1):raise StopRequested()
                check_pause_and_stop(self.api._stop_event,self.api._pause_event)
                if not x_busy(self.load.sample()):break
            else:
                self.data['busy_skips']=self.data.get('busy_skips',0)+1
                return False
        return True
    def limit(self,size):
        return x_reference(self.samples[x_bucket(size)],self.cfg['threshold']) if self.opt['adaptive'] else self.cfg['threshold']
    def start_capture(self):
        self.blocks=[]
        self.trials={}
        self.ext=[]
        self.capture=True
    def result(self,p,size,mtime,avg,p5,threshold,repeat=False,spans=None):
        self.capture=False
        for _,n,v in self.blocks:
            if v>0:lat_add(self.diag['bins'],n/1000/v)
        if self.opt['history'] and self.diag.get('total'):
            diag_index(self.diag,p,self.blocks,self.ext,self.cs)
        old=self.db.execute('select avg from files where disk=? and path=? and size=? and avg>0 order by id desc limit 1',(self.disk,p,size)).fetchone()
        speeds=[r[2] for r in self.blocks]
        score=x_score(avg,p5,speeds,threshold,old[0] if old else None,repeat,self.busy)
        if (self.data['before'].get('temp_c') or 0)>=60:score=max(0,score-5)

        if not self.busy:self.samples[x_bucket(size)].append(avg)
        self.measure=dict(threshold=threshold,score=score,slow=sum(v<threshold for v in speeds),count=len(speeds),
            worst=round(min(speeds),2) if speeds else None,repeat=repeat,busy=self.busy,ranges=spans or [],
            cells=x_blocks_to_map(self.blocks,self.ext,self.cs,self.capacity))
        self.measure['regions']=region_details(self.blocks,self.ext,self.cs,self.capacity,threshold)
        self.measure.update(id_before12=getattr(self,'scan_id',None),block12=self.cfg['block_mb'],cluster12=self.cs,
                            bytes12=byte_map(self.blocks,self.ext,self.cs,self.capacity,threshold))
        if self.ext and len(self.ext)<=16384:self.measure['layout12']=self.ext
        self.measure['retry12']=bool(repeat_warning12(self.db,self.disk,p,size,mtime,getattr(self,'scan_id',None)))
        self.measure['low_gain']=self.low_gain(p,size,mtime)
        if self.opt['history'] and self.blocks and self.mode!='VERIFY':
            self.measure['detail12']=detail_map(self)
            self.measure['detail12']['identity']=getattr(self,'scan_id',None)
        self.data['busy12']=self.data.get('busy12',0)+int(self.busy)
        self.data['repeat12']=self.data.get('repeat12',0)+int(bool(repeat))
        self.data['recovered12']=self.diag['recovered']
        self.save(p,size,mtime,avg,p5,None,'scan')
    def save(self,path,size,mtime,avg,p5,after,status):
        if not self.opt['history'] and status in ('scan','read_error'):return
        self.db.execute('insert into files(run,ts,disk,path,size,mtime,avg,p5,score,lim,after,status,extra) values(?,?,?,?,?,?,?,?,?,?,?,?,?)',
           (self.id,int(time.time()),self.disk,path,size,str(mtime),avg,p5,self.measure.get('score'),self.measure.get('threshold'),after,status,x_json(self.measure)))
        if self.db.total_changes%32==0:self.db.commit()
    def phase(self,stage,**extra):
        self.current.update(extra)
        self.current['events'].append([stage,int(time.time())])
        self.db.execute('update journal set stage=?,data=?,closed=? where id=?',
                        (stage,x_json(self.current),int(stage=='COMPLETED'),self.jid))
        self.db.commit()
    def settle_attempt132(self,path, *, before_move=False):
        # Never close a partial move, pending hash or an ambiguous replacement.
        if not self.current:return
        events=self.current.get('events') or []
        if not events:return
        stage=events[-1][0]
        if stage in ('COPYING','VERIFIED'):
            tmp=self.current.get('tmp')
            if not tmp or _win32_path_state(tmp)!='missing' or _win32_path_state(to_win32_path(path))!='exists':
                return
        elif stage not in ('DISCOVERED','SCANNED') and not (before_move and stage == 'MOVING'):
            return
        self.db.execute("update journal set closed=1,stage='ABORTED' where id=? and run=? and path=? and stage=?",
                        (self.jid,self.id,path,stage))
        self.db.commit()
        self.current=None
    def begin(self,p,method,size,mtime):
        self.current={'events':[],'safe':self.opt['safe'],'disk':self.disk,'size':size,'mtime':str(mtime),'method':method,'target':self.cfg['target']}
        self.jid=self.db.execute('insert into journal(run,path,ts,stage,data) values(?,?,?,?,?)',
            (self.id,p,int(time.time()),'DISCOVERED','{}')).lastrowid
        self.phase('DISCOVERED')
        self.phase('SCANNED')
    def complete(self,rec):
        if not self.current:return
        p=rec['path']
        self.measure['sha']=rec.get('sha_status')
        if rec.get('after_avg') is not None and rec.get('before_avg') and rec['after_avg']<=rec['before_avg']:
            self.data['no_gain']=self.data.get('no_gain',0)+1
            self.log('Bez zlepšení • '+p,'No improvement • '+p,'warn')
        if rec.get('sha_verified') and self.after_blocks:
            if sum(self.pre_bins)==len(self.after_blocks) and sum(r[1] for r in self.after_blocks)==rec['size']:
                self.diag['paired']+=1
                for i,count in enumerate(self.pre_bins):self.diag['pre'][i]+=count
                for _,n,v in self.after_blocks:
                    if v>0:lat_add(self.diag['post'],n/1000/v)
            speeds=[v for _,n,v in self.after_blocks if n>=min(MIN_P5_BLOCK_BYTES,self.cfg['block_mb']*2**20)]
            self.measure['after_p5']=compute_p5(speeds or [v for _,_,v in self.after_blocks])
            self.measure['after_slow']=sum(v<self.measure.get('threshold',self.cfg['threshold']) for _,_,v in self.after_blocks)
        if rec.get('sha_verified') and rec.get('before_avg') and rec.get('after_avg'):
            self.comparisons.append(rec['after_avg']/rec['before_avg'])
        paired12(self,rec)
        adaptive=response12(self.comparisons)
        if adaptive:
            self.data['adaptive12']=adaptive
            self.api._live20=dict(self.api._live20 or {},adaptive12=adaptive)
            if len(self.comparisons)==3 or len(self.comparisons)%10==0:
                self.log(f"Zisk {adaptive['gain']} % · "+("zvaž pauzu" if adaptive['action']=='pause' else "pokračovat"),
                         f"Gain {adaptive['gain']}% · "+("consider pausing" if adaptive['action']=='pause' else "continue"))
            if self.opt.get('pause12') and adaptive['action']=='pause' and not self.data.get('paused12'):
                self.data['paused12']=True
                self.pause_requested12=True
        self.measure.update(verified12=bool(rec.get('sha_verified')),cost=rec.get('moved_bytes',rec['size']))
        delta=saved_seconds(rec['size'],rec['before_avg'],rec.get('after_avg'))
        if rec.get('sha_verified') and delta is not None:
            self.data['saved_seconds']=self.data.get('saved_seconds',0)+delta
        self.save(p,rec['size'],rec['mtime_ns'],rec['before_avg'],rec.get('before_p5'),rec.get('after_avg'),'refreshed')
        if rec.get('sha_verified'):self.phase('FINAL_VERIFIED',sha=rec.get('sha256',''))
        if (self.opt['delay'] or self.opt['reboot'] or self.opt.get('long_term')) and rec.get('sha_verified'):
            check=dict(identity=rec.get('identity'),safe=self.opt['safe'],size=rec['size'],mtime=str(rec['mtime_ns']),sha=rec['sha256'],target=self.cfg['target'],
                       origin=self.id,block=self.cfg['block_mb'],before=rec['before_avg'],after=rec.get('after_avg'))
            days=([1,7] if self.opt['delay'] else [])+([30,90,180] if self.opt.get('long_term') else [])+([0] if self.opt['reboot'] else [])
            for day in days:
                delta=day*86400
                check.update(days=day,created=int(time.time()),method12='V4' if self.opt['safe'] else {'replace':'V1','hybrid':'V2','move':'V3'}.get(self.cfg['method'],'?'))
                self.db.execute('insert into due(disk,path,due,boot,data) values(?,?,?,?,?)',
                    (self.disk,p,int(time.time())+delta,x_boot() if not delta else '',x_json(check)))
        self.phase('COMPLETED')
        if self.opt.get('stop_low') and len(self.comparisons)>=10 and statistics.median(self.comparisons[-10:])<1.10:
            self.data['stop_low']=True
            self.api._stop_event.set()
            self.log('Zastavuji • medián přínosu 10 obnov pod 10 %','Stopping • median gain below 10% over 10 refreshes','warn')
        self.current=None
    def recheck(self,items,buf,block):
        for row in items:
            p=row['path']; meta=_db_object1322(row['data'])
            check_pause_and_stop(self.api._stop_event,self.api._pause_event)
            if not self.before_file(p,meta['size']):
                if meta.get('manual12'):self.db.execute('update due set done=-1 where id=?',(row['id'],))
                else:self.db.execute('update due set due=? where id=?',(int(time.time())+3600,row['id']))
                self.db.commit()
                continue
            try:
                win=to_win32_path(p)
                st=os.lstat(win)
                if meta.get('identity') and meta['identity']!=x_fingerprint(st):raise ValueError('File ID')
                if meta.get('safe') and v4_excluded(p,self.opt):raise ValueError('V4')
                if str(st.st_mtime_ns)!=meta['mtime'] or st.st_size!=meta['size'] or x_disk_id(resolve_volume_info(p))!=self.disk:
                    raise ValueError('Changed')
                if is_cloud_entry(getattr(st,'st_file_attributes',0),getattr(st,'st_reparse_tag',0)) or getattr(st,'st_file_attributes',0)&FILE_ATTRIBUTE_REPARSE_POINT:
                    raise ValueError('Cloud or redirected')
                if getattr(self,'guard12',None):self.guard12(p)
                with x_locked(win,x_fingerprint(st)):
                    self.start_capture()
                    avg,p5,_,total,digest=scan_file_blocks(win,buf,block,self.api._stop_event,self.api._pause_event,compute_sha=True,
                        use_backup_semantics=bool(getattr(self.api,"_privs",{}).get("SeBackupPrivilege")),
                        file_size_hint=st.st_size,scan_identity=x_fingerprint(st),progress_cb=lambda frac,phase:self.guard12(p) if getattr(self,'guard12',None) else None)
                    if total!=st.st_size or not digest:raise ValueError('Incomplete read')
                    if digest!=meta['sha']:
                        self.data['recheck_mismatch']=self.data.get('recheck_mismatch',0)+1
                        self.log('Neshoda SHA-256 • '+p,'SHA-256 mismatch • '+p,'err')
                        stats=getattr(self,'verify_stats',None)
                        if stats is not None:
                            stats['integrity_errors']+=1
                            stats['integrity_bytes']+=st.st_size
                        self.db.execute('update due set done=-2 where id=?',(row['id'],))
                        self.data['alarm']=v4_hold(self.db,self.disk,dict(path=p,expected=meta['sha']),'SHA-256 mismatch')
                        raise MoveSafetyStop('SHA-256 mismatch · '+p)
                    if meta.get('manual12') and meta.get('origin'):
                        original=self.db.execute("select extra from files where run=? and path=? and status='refreshed' order by id desc limit 1",(meta['origin'],p)).fetchone()
                        if original:
                            e=_db_object1322(original[0])
                            volume=x_disk_report(self.db,meta['origin'])
                            if volume and e.get('layout12') and meta.get('identity')==e.get('id_after12') and sum(b[1] for b in self.blocks)==st.st_size:
                                meta['post12']=byte_map(self.blocks,e['layout12'],e.get('cluster12'),volume['data'].get('capacity'),meta.get('limit'))
                    if meta.get('origin'):
                        self.db.execute("update due set data=? where id=?",(x_json(dict(meta,measured=round(avg,1),p5=p5,checked=int(time.time()))),row['id']))
                    self.scan_id=x_fingerprint(st)
                    self.result(p,st.st_size,st.st_mtime_ns,avg,p5,meta.get('limit') or self.limit(st.st_size))
                    self.db.execute("update files set status='verified' where id=last_insert_rowid() and run=?",(self.id,))
                    gain=round((avg/meta['after']-1)*100,1) if meta.get('after') else None
                    self.log(f'Kontrola {avg:.0f} MB/s • Δ {gain}% • {p}',f'Recheck {avg:.0f} MB/s • Δ {gain}% • {p}')
                    self.db.execute('update due set done=1 where id=?',(row['id'],))
                    self.data['verified12']=self.data.get('verified12',0)+1
                    if getattr(self,'verified_progress12',None):self.verified_progress12(p,total)
            except (OSError,ValueError,SourceModifiedError) as e:
                self.log(f'Kontrola přeskočena {e} • {p}',f'Recheck skipped {e} • {p}','warn')
                self.db.execute('update due set done=-1 where id=?',(row['id'],))
            self.db.commit()
