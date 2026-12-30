import ctypes
import hashlib
import math
import struct
from ctypes import wintypes as wt
from app.core.safety import x_json
from app.core.windows import (
    FILE_SHARE_READ, FILE_SHARE_WRITE, IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS, OPEN_EXISTING,
    is_valid_handle, kernel32, resolve_volume_info,
)

# Read-only diagnostics. Byte ranges are half-open until displayed as LBAs.
LAT_MS=(.25,.5,1,2,4,8,16,32,64,128,256)
MAP_N=512
def lat_add(bins,ms):
    for i,edge in enumerate(LAT_MS):
        if ms<=edge:
            bins[i]+=1
            return
    bins[-1]+=1

def diag_block(mbs):
    # Choose one fixed request size per pass, aiming for ~4 ms per request.
    return min((1,2,4,8,16),key=lambda mb:abs(mb*1048576-max(0,mbs)*4000))*1048576

def diag_ioctl(handle,code,minimum):
    raw=ctypes.create_string_buffer(65536 if code==0x70050 else 1024)
    got=wt.DWORD()
    if not kernel32.DeviceIoControl(handle,code,None,0,raw,len(raw),ctypes.byref(got),None):
        raise ctypes.WinError(ctypes.get_last_error())
    if got.value<minimum:raise OSError("Incomplete disk metadata")
    return raw.raw[:got.value]

def diag_open(name,access,flags=0):
    h=kernel32.CreateFileW(name,access,FILE_SHARE_READ|FILE_SHARE_WRITE,None,OPEN_EXISTING,flags,None)
    if not is_valid_handle(h):raise ctypes.WinError(ctypes.get_last_error())
    return h

def diag_layout(root):
    v=resolve_volume_info(root)
    if v.get('is_subst') or not v.get('vol_guid') or len(v.get('phys_nums',[]))!=1 or v.get('drive_type') not in (2,3):
        raise ValueError("Vyžadován místní svazek na jednom disku / Single local disk required")
    h=diag_open(v['vol_guid'].rstrip('\\'),0)
    try:
        raw=diag_ioctl(h,IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS,32)
        count,num,start,length=struct.unpack_from('<I4xI4xqq',raw)
    finally:kernel32.CloseHandle(h)
    if count!=1 or [num]!=v['phys_nums'] or start<0 or length<=0:
        raise ValueError("Unsupported volume layout")
    return dict(disk=num,base=start,length=length,guid=v['vol_guid'],fs=v['fs_type'],vol_serial=v.get('vol_serial'))

def diag_geometry(h):
    sector,total=struct.unpack_from('<Iq',diag_ioctl(h,0x700A0,32),20)
    if sector not in (512,1024,2048,4096) or total<=0 or total%sector:
        raise ValueError("Invalid sector geometry")
    return sector,total

def diag_info(root):
    layout=diag_layout(root)
    h=diag_open(r"\\.\PhysicalDrive"+str(layout['disk']),0)
    try:
        sector,total=diag_geometry(h)
        try:
            # Hash only partition geometry and disk identifier, not padding or partition names.
            raw=diag_ioctl(h,0x70050,48)
            style,count=struct.unpack_from('<II',raw)
            if style not in (0,1) or not 1<=count<=512 or len(raw)<48+144*count:raise ValueError('layout')
            parts=[struct.unpack_from('<qq',raw,48+144*i+8) for i in range(count)]
            layout['layout_id']=hashlib.sha256(raw[:24 if style else 12]+x_json(parts).encode()).hexdigest()
        except (ValueError,OSError):layout['layout_id']=''

    finally:kernel32.CloseHandle(h)
    if layout['base']%sector or layout['base']+layout['length']>total:
        raise ValueError("Invalid disk extent")
    return dict(layout,sector=sector,total=total)

def diag_new():
    return dict(bins=[0]*(len(LAT_MS)+1),cells=[None]*MAP_N,retests=0,recovered=0,done=0,block=0)

def diag_slots(start,end,total):
    return range(start*MAP_N//total,(end-1)*MAP_N//total+1)

def diag_mark(data,start,end,ms):
    if not 0<=start<end<=data['total']:return
    for slot in diag_slots(start,end,data['total']):
        data['cells'][slot]=max(data['cells'][slot] or 0,round(ms,4))

def diag_index(data,path,rows,ext,cs):
    # Only ordinary single-extent NTFS volumes. Never infer a disk offset for sparse runs.
    if not cs or data.get('fs')!='NTFS' or not rows:return
    i=0
    for vcn,n,lcn in ext:
        if lcn == -1 and vcn >= 0 and n > 0:continue
        if lcn<0 or vcn<0 or n<=0 or (lcn+n)*cs>data['length']:
            data['truncated']=True
            continue
        lo=vcn*cs
        hi=lo+n*cs
        while i<len(rows) and sum(rows[i][:2])<=lo:i+=1
        base=data['base']+lcn*cs-lo
        for j in range(i,len(rows)):
            off,size,speed=rows[j]
            if off>=hi:break
            if speed>0:
                diag_mark(data,base+max(lo,off),base+min(hi,off+size),size/1000/speed)
        if data['indexed']<100000:
            data['ranges'].append((base+lo,base+hi,path,lo))
            data['indexed']+=1
        else:data['truncated']=True

def diag_file_start(run):
    data=dict(diag_new(),ranges=[],indexed=0,truncated=False,block=run.cfg['block_mb']*1048576,
              target=run.cfg['target'],paired=0,pre=[0]*12,post=[0]*12)
    try:data.update(diag_info(run.root))
    except (OSError,ValueError,KeyError,TypeError):pass
    return data


AGE_EDGES=(30,90,180,365,730)
def data_age(stamp,mtime_ns):
    try:
        n=int(mtime_ns)
        if n>0 and n<=int(stamp*1e9):return int((stamp-n/1e9)//86400)
    except (ValueError,TypeError,OverflowError):pass
    return None

def age_allowed(stamp,mtime,minimum):
    days=data_age(stamp,mtime)
    return not minimum or (days is not None and days>=minimum)

def age_group(age):
    if age is None:return 6
    return sum(age>=d for d in AGE_EDGES)

def age_summary(rows):
    buckets=[[0,0,0,0,0,0] for _ in range(7)]
    for row in rows:
        a=age_group(data_age(row['ts'],row['mtime']))
        avg,size=row['avg'],row['size']
        if (type(avg) not in (int,float) or type(size) not in (int,float)
                or not math.isfinite(avg) or not math.isfinite(size)
                or avg<=0 or size<=0):continue
        try:dt=size/avg
        except OverflowError:continue
        if not math.isfinite(dt):continue
        r=buckets[a]
        r[0]+=1
        r[1]+=size
        r[2]+=dt
        r[3]+=size if row['lim'] and avg<row['lim'] else 0
        if type(row['p5']) in (int,float) and math.isfinite(row['p5']):
            r[4]+=row['p5']
            r[5]+=1
    return [dict(count=n,size=size,avg=size/t if t else None,slow=100*slow/size if size else None,
                 p5=p5/c if c else None) for n,size,t,slow,p5,c in buckets]
