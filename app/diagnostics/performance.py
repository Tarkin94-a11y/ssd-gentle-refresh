import math
import os
import threading
import time
from app.core.games import game_options
from app.core.locking import x_locked
from app.core.locks import acquire_physical_disk_mutex, release_physical_disk_mutex
from app.core.safety import (
    XLoad, queue_volume, selected_exclusions, x_busy, x_excluded, x_fingerprint, x_health,
)
from app.core.scanner import _inside_refresh_backup, confirm_slow_zone, iter_eligible_files
from app.core.windows import (
    AlignedBuffer, SourceModifiedError, StopRequested, resolve_volume_info,
)
from app.diagnostics.calibration import calibrated, link_key
from app.diagnostics.latency import age_allowed, lat_add
from app.diagnostics.profiles import device12, profile12

"""Short file calibration and strictly read-only physical benchmark."""

BENCH_KIB=(64,128,256,512,1024,2048,4096,8192,16384)

def bench_plan(total,block,full):
    if full:
        for pos in range(0,total,block):
            yield pos,min(block,total-pos)
    else:
        blocks=total//block
        count=min(512,blocks)
        for i in range(count):
            yield (blocks-1)*i//max(1,count-1)*block,block

def bench_pass(d,read,check,report):
    total,block=d['total'],d['block']
    full=d['benchmark']=='full'
    goal=total if full else min(512,total//block)*block
    if not goal:raise ValueError('Block larger than device')
    d.update(goal=goal,curve=[None]*512,requests=0,elapsed_ms=0,max_ms=0)
    sizes=[0]*512
    times=[0.0]*512
    hist={}
    for pos,n in bench_plan(total,block,full):
        check()
        d['at']=pos
        ms=max(read(pos,n),.000001)
        speed=n/1000/ms
        # The last short request contributes to total throughput as well.
        bucket=int(speed)
        hist[bucket]=hist.get(bucket,0)+1
        i=pos*512//total if full else d['requests']*512//(goal//block)
        times[i]+=ms
        sizes[i]+=n
        d['curve'][i]=round(sizes[i]/1000/times[i],2)
        d['minimum']=min(d.get('minimum',speed),speed)
        d['maximum']=max(d.get('maximum',speed),speed)
        d['max_ms']=max(d['max_ms'],ms)
        d['elapsed_ms']+=ms
        d['requests']+=1
        d['done']+=n
        d['avg']=d['done']/1000/d['elapsed_ms']
        d['latency']=d['elapsed_ms']/d['requests']
        lat_add(d['bins'],ms)
        report(d)
    rank=(d['requests']+19)//20
    for v in sorted(hist):
        rank-=hist[v]
        if rank<=0:
            d['p5']=v
            break

def preflight_profile(samples,block,d,peak,busy,baseline,past):
    p=calibrated(samples,block,d,peak,busy)
    if not p:return None
    if past and p['median']<past['median']*.7:return None
    if p['avg']<baseline*.55 or p['reference']>p['median']*1.65:return None
    p['confidence']='high' if p['count']>=10 and peak is not None and p['reference']<=1.25*p['median'] else 'medium'
    return p

def probe_files131(api,cfg,baseline):
    target=os.path.abspath(cfg['target'])
    block=int(cfg['block_mb'])
    if not 1<=block<=64 or not os.path.isdir(target) or _inside_refresh_backup(target):
        return dict(ok=False,reason='scope')
    volume=resolve_volume_info(target)
    root=volume.get('real_root')
    if api._closing or volume.get("is_subst") or not volume.get("is_ready") or not root or not volume.get('vol_guid') or volume.get('drive_type') not in (2,3) or len(volume.get('phys_nums',[]))!=1:
        return dict(ok=False,reason='scope')
    opt=dict(api._opt20)
    opt['safe']=cfg.get('method')=='safe'
    opt['excluded_groups']=selected_exclusions(cfg,cfg.get('method')=='safe')
    opt['system_exclusions']=bool(cfg.get('system_exclusions'))
    if opt.get('rate') or opt.get('repeat_blocks'):
        return dict(ok=False,reason='options')
    if cfg.get('game_root') or cfg.get('game_roots'):
        opt.update(game_options(cfg,target,False))
    num=volume['phys_nums'][0]
    token,ok=acquire_physical_disk_mutex(num)
    if not ok or not token:return dict(ok=False,reason='busy')
    load=None
    try:
        device=device12(root)
        temp=device.get('temp_c')
        if x_health(device):return dict(ok=False,reason='smart',temp=temp)
        if type(temp) not in (int,float) or not math.isfinite(temp) or temp<=0:return dict(ok=False,reason='smart')
        if temp>=60:return dict(ok=False,reason='hot',temp=temp)
        api._wizard_probe=dict(stage='files',temp=temp)
        load=XLoad(num)
        past=profile12(api,volume,block,device)
        start=time.monotonic()
        class Deadline:
            def is_set(self):return time.monotonic()-start>2 or api._closing
        candidates=[]
        size=block*1048576
        try:
            for path,n,mtime,*_ in iter_eligible_files(target,max(32*1048576,3*size),True,False,False,
                    api._empty_stats(),Deadline(),threading.Event(),selected_roots=opt.get('game_roots') or None):
                if not x_excluded(path,opt) and age_allowed(time.time(),mtime,opt['min_age']):
                    candidates.append((mtime,path,n))
                if len(candidates)>=120:break
        except StopRequested:pass
        if len(candidates)<7:return dict(ok=False,reason='few',count=len(candidates))
        candidates.sort()
        picks=[candidates[i*(len(candidates)-1)//(min(20,len(candidates))-1)] for i in range(min(20,len(candidates)))]
        samples=[]
        before=load.sample()
        if x_busy(before):return dict(ok=False,reason='busy')
        with AlignedBuffer(size) as buf:
            for mtime,path,n in picks:
                if api._closing or time.monotonic()-start>6 or len(samples)>=12:break
                try:
                    st=os.lstat(path)
                    if st.st_size!=n or st.st_mtime_ns!=mtime:continue
                    with x_locked(path,x_fingerprint(st)):
                        speed=confirm_slow_zone(path,(n//size//2)*size,buf,size)
                    samples.append((n,speed))
                    api._wizard_probe=dict(stage='read',count=len(samples),goal=min(12,len(picks)),temp=temp)
                except OSError as e:
                    if getattr(e,'winerror',None) not in (2,3,5,32,33):raise
                except SourceModifiedError:continue
        if api._closing:return dict(ok=False,reason='busy')
        after=load.sample(force=True)
        end=device12(root)
        if x_health(end):return dict(ok=False,reason='smart',temp=end.get('temp_c'))
        final=resolve_volume_info(target)
        if (api._closing or final.get('is_subst') or not final.get('is_ready') or final.get('phys_nums')!=volume['phys_nums']
                or link_key(device)!=link_key(end) or queue_volume(final)!=queue_volume(volume)):
            return dict(ok=False,reason='changed')
        last=end.get('temp_c')
        if type(last) not in (int,float) or not math.isfinite(last) or last<=0:return dict(ok=False,reason='smart')
        peak=max(temp,last)
        if peak>=60:return dict(ok=False,reason='hot',temp=peak)
        if x_busy(after):return dict(ok=False,reason='busy')
        if len(samples)<7:return dict(ok=False,reason='few',count=len(samples))
        p=preflight_profile(samples,block,device,peak,False,baseline,past)
        if not p:return dict(ok=False,reason='unstable',count=len(samples))
        if not before or not after:p['confidence']='medium'
        p.pop('key')
        return dict(p,ok=True,guid=volume['vol_guid'].upper())
    finally:
        try:
            if load:load.close()
        finally:
            api._wizard_probe={}
            release_physical_disk_mutex(token)
