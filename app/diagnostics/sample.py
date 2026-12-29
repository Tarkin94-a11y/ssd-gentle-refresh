import math
import os
import statistics
import time
from app.backup.windows import x_smart
from app.core.locking import x_locked
from app.core.locks import acquire_physical_disk_mutex, release_physical_disk_mutex
from app.core.paths import check_pause_and_stop, display_path
from app.core.safety import (
    read_temperature131, warn_read113, x_bucket, x_disk_id, x_excluded, x_fingerprint,
    x_health,
)
from app.core.scanner import confirm_slow_zone, iter_eligible_files
from app.core.windows import (
    AlignedBuffer, MoveSafetyStop, SourceModifiedError, StopRequested,
    get_local_drive_letter, resolve_volume_info, set_prevent_sleep,
)
from app.diagnostics.latency import age_allowed, age_group, data_age

def file_sampler(api,root,volume,depth,threshold,options):
    # A bounded, reproducible sample per age/size stratum. Never feed an Apply queue.
    import random
    rnd=random.Random(102)
    share=depth/10000
    token=buf=None
    data=dict(root=root,state='Index',eligible=0,read=0,skipped=0,slow=0,bytes=0,rows=[],depth=depth)
    start=time.time()
    buckets={}
    stats=api._empty_stats()
    try:
        set_prevent_sleep(True)
        token,ok=acquire_physical_disk_mutex(volume['phys_nums'][0])
        if not ok or not token:raise ValueError('Disk busy')
        scope={'selected_roots':options['game_roots']} if options.get('game_roots') else {}
        for path,size,mtime,*_ in iter_eligible_files(root,4*2**20,True,False,False,stats,
                                                      api._stop_event,api._pause_event,**scope):
            if x_excluded(path,options) or not age_allowed(start,mtime,options['min_age']):continue
            key=(age_group(data_age(start,mtime)),x_bucket(size))
            group=buckets.setdefault(key,[0,[]])
            group[0]+=1
            data['eligible']+=1
            pool=group[1]
            if len(pool)<512:pool.append((path,size,mtime))
            else:
                j=rnd.randrange(group[0])
                if j<512:pool[j]=(path,size,mtime)
            if data['eligible']%500==0:
                with api._lock:api._sample=dict(data)
        sample=[]
        for (age,_),(count,pool) in sorted(buckets.items()):
            rnd.shuffle(pool)
            sample.extend((age,*item) for item in pool[:math.ceil(count*share)])
        block=4*2**20
        buf=AlignedBuffer(block)
        data['state']='Scan'
        guard_at=0
        for i,(age,path,size,mtime) in enumerate(sample):
            check_pause_and_stop(api._stop_event,api._pause_event)
            if time.monotonic()>=guard_at:
                guard_at=time.monotonic()+10
                volume_root=volume.get('real_root') or root
                if len(volume_root)>3:raise MoveSafetyStop('Unknown telemetry volume')
                tel=x_smart(get_local_drive_letter(volume_root))
                warn_read113(api,tel,data)
                read_temperature131(api,tel,data,70)
                if x_health(tel):raise ValueError('SMART / temperature')
            if x_disk_id(resolve_volume_info(root))!=x_disk_id(volume):raise ValueError('Disk changed')
            offset=rnd.randrange(size//block)*block
            try:
                st=os.lstat(path)
                identity=x_fingerprint(st)
                if st.st_size!=size or st.st_mtime_ns!=mtime:raise ValueError('Changed')
                with x_locked(path,identity):
                    first=confirm_slow_zone(path,offset,buf,block)
                    values=[first]
                    if first<threshold:
                        for _retry in range(2):
                            check_pause_and_stop(api._stop_event,api._pause_event)
                            values.append(confirm_slow_zone(path,offset,buf,block))
                    speed=statistics.median(values)
            except OSError as exc:
                if not isinstance(exc,(PermissionError,FileNotFoundError)) and getattr(exc,'winerror',None) not in (32,33):raise
                data['skipped']+=1
                continue
            except (ValueError,SourceModifiedError,PermissionError,FileNotFoundError):
                data['skipped']+=1
                continue
            data['read']+=1
            data['bytes']+=block*len(values)
            data['slow']+=int(speed<threshold)
            data['rows'].append([display_path(path),age,offset,round(first,2),round(speed,2)])
            data['rows']=sorted(data['rows'],key=lambda x:x[4])[:100]
            with api._lock:
                api._sample=dict(data,rows=data['rows'][:])
                api._progress.update(pct=100*(i+1)/len(sample),files_done=i+1,files_total=len(sample))
        data['state']='OK'
    except StopRequested:data['state']='Stop'
    except Exception as exc:data['state']='Error · '+str(exc)
    finally:
        set_prevent_sleep(False)
        if buf:buf.close()
        if token:release_physical_disk_mutex(token)
        with api._lock:
            api._sample=data
            api._running=False
            api._worker_thread=None
            api._job_kind=''
            api._status='Quick · '+data['state']+(' · '+data['thermal_unknown'] if data.get('thermal_unknown') else '')
            api._pause_event.clear()




# Read-only file survey. Never feeds the write queue or an APPLY session.
