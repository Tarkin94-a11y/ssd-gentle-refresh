import ctypes
import math
import json
import time
from contextlib import closing
from ctypes import wintypes as wt
from app.backup.windows import x_smart
from app.core.games import survey_plan
from app.core.locks import acquire_physical_disk_mutex, release_physical_disk_mutex
from app.core.paths import check_pause_and_stop
from app.core.safety import read_temperature131, warn_read113, x_db, x_health, x_json
from app.core.windows import (
    AlignedBuffer, FILE_BEGIN, FILE_FLAG_NO_BUFFERING, GENERIC_READ, StopRequested,
    kernel32, set_prevent_sleep,
)
from app.diagnostics.latency import (
    MAP_N, diag_block, diag_geometry, diag_info, diag_layout, diag_mark, diag_new,
    diag_open, diag_slots, lat_add,
)
from app.diagnostics.performance import bench_pass

def survey_key(d):
    return x_json([d.get(k) for k in ('disk','guid','base','length','sector','total','vol_serial','layout_id')])

def survey_snapshot(api,d):
    fields=('disk','guid','base','length','sector','total','vol_serial','layout_id','bins','cells','done',
            'goal','block','limit','retry','depth','retests','recovered','stamp','status','elapsed_ms',
            'counts','slow','first_hits','max_ms','last_seen','temp','model')
    item={k:d[k] for k in fields if k in d}
    item['updated']=int(time.time())
    with closing(x_db(api)) as db:
        db.execute('insert or replace into surveys values(?,?,?,?)',(survey_key(d),d['stamp'],item['updated'],x_json(item)))
        db.execute('delete from surveys where device=? and stamp not in (select stamp from surveys where device=? order by stamp desc limit 30)',(survey_key(d),survey_key(d)))
        db.commit()

def valid_survey153(row):
    if not isinstance(row,dict) or type(row.get('stamp')) is not int or row['stamp']<0:
        return False
    def number(x):
        return type(x) in (float,int) and 0<=x<=1e308 and math.isfinite(x)
    cells,last=row.get('cells'),row.get('last_seen')
    return (isinstance(cells,list) and isinstance(last,list)
            and len(cells)==len(last)==MAP_N and number(row.get('limit'))
            and all(x is None or number(x) for x in cells)
            and all(number(x) for x in last))

def survey_history(api,info):
    out=[]
    with closing(x_db(api)) as db:
        for row in db.execute('select body from surveys where device=? order by stamp desc limit 30',(survey_key(info),)):
            try:
                item=json.loads(row[0])
                if isinstance(item,dict) and type(item.get('stamp')) is int:out.append(item)
            except (ValueError,TypeError):continue
    return out

def survey_restore(api,info,stamp):
    rows=survey_history(api,info)
    d=next((x for x in rows if valid_survey153(x) and x['stamp']==stamp),None)
    if not d or survey_key(d)!=survey_key(info) or not info.get('layout_id') or d.get('depth')!=10000 or type(d.get('done')) is not int or not 0<d['done']<info['total'] or d.get('status') not in ('Stop','Running'):
        raise ValueError('Resume unavailable')
    if d.get('block') not in [1048576*i for i in (1,2,4,8,16)] or d['done']%d['block'] or d.get('goal')!=info['total']:
        raise ValueError('Invalid checkpoint')
    if not (isinstance(d.get('counts'),list) and len(d['counts'])==MAP_N
            and all(type(x) is int and x>=0 for x in d['counts']) and sum(d['counts'])==d['done']):
        raise ValueError('Invalid coverage')
    return d

def survey_mark(d,lo,hi,ms):
    total=d['total']
    now=int(time.time())
    for slot in diag_slots(lo,hi,total):
        a=(slot*total+MAP_N-1)//MAP_N
        b=((slot+1)*total+MAP_N-1)//MAP_N
        d['counts'][slot]+=min(b,hi)-max(a,lo)
        d['last_seen'][slot]=now
    d['elapsed_ms']+=ms
    d['max_ms']=max(d['max_ms'],ms)
    d['slow']+=int(ms>d['limit'])

def diag_pass(data,read,check,report,adaptive,retry,limit):
    total=data['total']
    ranges=survey_plan(total,data.get('sector',512),data.get('depth',10000))
    data.update(goal=sum(end-start for start,end in ranges),limit=limit)
    if not data['goal']:raise ValueError('Empty diagnostic range')
    for k in ('elapsed_ms','max_ms','slow','first_hits'):data.setdefault(k,0)
    for k in ('counts','last_seen'):data.setdefault(k,[0]*MAP_N)
    if adaptive:
        probe=min(4*1048576,total)
        times=[]
        for _ in range(3):
            check()
            times.append(read(0,probe))
        data['block']=diag_block(probe/1000/max(sorted(times)[1],.000001))
    skip=data['done']
    for start,end in ranges:
        pos=start+min(end-start,skip)
        skip-=pos-start
        while pos<end:
            check()
            n=min(data['block'],end-pos)
            data['at']=pos
            ms=read(pos,n)
            data['first_hits']+=int(ms>limit)
            if retry and ms>limit:
                data['retests']+=1
                samples=[ms]
                for _ in range(2):
                    check()
                    samples.append(read(pos,n))
                ms=sorted(samples)[1]
                data['recovered']+=int(ms<=limit)
            lat_add(data['bins'],ms)
            diag_mark(data,pos,pos+n,ms)
            survey_mark(data,pos,pos+n,ms)
            pos+=n
            data['done']+=n
            report(data)



def partition_offset(info,offset,n):
    start,size,sector=info['base'],info['length'],info['sector']
    if (start<0 or size<=0 or start+size>info['total'] or offset<0 or n<=0 or offset+n>size
            or any(v%sector for v in (start,size,offset,n))):
        raise ValueError('Invalid partition range')
    return start+offset

def diag_worker(api,root,info,block,limit,retry,depth=10000,resume=0,partition=False,benchmark=''):
    data=dict(diag_new(),**info)
    data.update(block=block,limit=limit,retry=retry,depth=depth,status='Running',stamp=time.time_ns()//1000000)
    if benchmark:data.update(benchmark=benchmark,target=root)
    saved=thermal=0
    checkpoint=False
    h=buf=token=None
    last=0
    try:
        set_prevent_sleep(True)
        token,ok=acquire_physical_disk_mutex(info['disk'])
        if not ok or not token:raise ValueError("Disk busy")
        h=diag_open(r"\\.\PhysicalDrive"+str(info['disk']),GENERIC_READ,FILE_FLAG_NO_BUFFERING)
        if diag_geometry(h)!=(info['sector'],info['total']) or diag_info(root)!=info:
            raise ValueError("Disk changed")
        if partition:
            partition_offset(info,0,info['length'])
            if resume or depth!=10000:raise ValueError('Full partition only')
            data.update(total=info['length'],partition=True,target=root)
        initial=x_smart(root[:2])
        warn_read113(api,initial,data)
        read_temperature131(api,initial,data,70)
        if x_health(initial):raise ValueError('SMART / temperature')
        if resume:
            carry={k:data[k] for k in ('wear_warning','thermal_unknown') if data.get(k)}
            data=survey_restore(api,info,resume)
            data.update(carry)
            block,limit,retry=data['block'],data['limit'],data['retry']
            data['status']='Running'
        checkpoint=not partition and not benchmark
        buf=AlignedBuffer(16*1048576)
        def read(off,n):
            if partition:off=partition_offset(info,off,n)
            count=wt.DWORD()
            if not kernel32.SetFilePointerEx(h,ctypes.c_int64(off),None,FILE_BEGIN):
                raise ctypes.WinError(ctypes.get_last_error())
            t=time.perf_counter()
            if not kernel32.ReadFile(h,buf.ptr,n,ctypes.byref(count),None):
                raise ctypes.WinError(ctypes.get_last_error())
            ms=(time.perf_counter()-t)*1000
            if count.value!=n:raise OSError("Short read at LBA "+str(off//info['sector']))
            return ms
        def report(d):
            nonlocal last,saved,thermal
            if time.monotonic()-last<.35:return
            if time.monotonic()-thermal>10:
                thermal=time.monotonic()
                if partition:
                    if diag_info(root)!=info:raise OSError('Partition changed')
                else:
                    cur=diag_layout(root)
                    if any(cur.get(k)!=info.get(k) for k in ('disk','base','length','guid','vol_serial')):
                        raise OSError('Volume changed')
                tel=x_smart(root[:2])
                d['temp']=tel.get('temp_c')
                d['model']=tel.get('model')
                warn_read113(api,tel,d)
                read_temperature131(api,tel,d,70)
                if x_health(tel):raise ValueError('SMART / temperature')
            if checkpoint and time.monotonic()-saved>=10:
                survey_snapshot(api,d)
                saved=time.monotonic()
            last=time.monotonic()
            with api._lock:
                snapshot={k:v[:] if isinstance(v,list) else v for k,v in d.items()}
                if benchmark:api._bench131=snapshot
                else:api._diag_raw=snapshot
                api._progress.update(pct=d['done']*100/max(1,d['goal']),total_bytes=d['goal'],done_bytes=d['done'])
        check=lambda:check_pause_and_stop(api._stop_event,api._pause_event)
        if benchmark:
            bench_pass(data,read,check,report)
            if diag_info(root)!=info:raise OSError('Disk changed')
        else:
            diag_pass(data,read,check,report,not block,retry,limit)
        data['status']="OK"
    except StopRequested:data['status']="Stop"
    except Exception as exc:data['status']=f"Error · LBA {data.get('at',0)//info['sector']} · {exc}"
    finally:
        set_prevent_sleep(False)
        if h is not None:kernel32.CloseHandle(h)
        if buf:buf.close()
        if token:release_physical_disk_mutex(token)
        if checkpoint and data['done']:
            try:survey_snapshot(api,data)
            except Exception:data['status']+=' · history unavailable'
        with api._lock:
            if benchmark:api._bench131=data
            else:api._diag_raw=data
            api._status=('Benchmark · ' if benchmark else 'LBA · ')+data['status']
            api._progress.update(pct=data['done']*100/max(1,data.get('goal',data['total'])),total_bytes=data.get('goal',data['total']),done_bytes=data['done'])
            api._running=False
            api._worker_thread=None
            api._job_kind=''
            api._pause_event.clear()
