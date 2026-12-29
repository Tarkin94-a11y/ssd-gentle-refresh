import ctypes
import os
from contextlib import contextmanager
from app.core.safety import x_fingerprint, x_phase
from app.core.windows import (
    CLOUD_FILE_MASK, FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT,
    FILE_FLAG_BACKUP_SEMANTICS, FILE_FLAG_OPEN_NO_RECALL, FILE_FLAG_OPEN_REPARSE_POINT,
    FILE_SHARE_READ, GENERIC_READ, OPEN_EXISTING, SourceModifiedError,
    UNSUPPORTED_ATTR_MASK, is_valid_handle, kernel32,
)

def x_blocks_to_map(rows,extent,cs,capacity):
    if not rows or not cs or not capacity:return []
    cells={}
    idx=0
    for v,n,l in extent:
        lo,hi=v*cs,(v+n)*cs
        while idx<len(rows) and rows[idx][0]+rows[idx][1]<=lo:idx+=1
        for i in range(idx,len(rows)):
            off,length,speed=rows[i]
            if off>=hi:break
            left=max(lo,off); right=min(hi,off+length)
            if right<=left:continue
            first=(l*cs+left-lo)*512//capacity
            last=(l*cs+right-lo-1)*512//capacity
            for slot in range(max(first,0),min(512,last+1)):
                cells[slot]=min(cells.get(slot,speed),speed)
    return [[k,round(v,1)] for k,v in cells.items()]

def x_stage_paths(path,tmp,bak):
    x_phase('REPLACING',tmp=tmp,bak=bak)

def x_guard(path,identity):
    st=os.lstat(path)
    if (x_fingerprint(st)!=identity or not st.st_ino or
        st.st_file_attributes & (FILE_ATTRIBUTE_REPARSE_POINT|UNSUPPORTED_ATTR_MASK|FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK)):
        raise SourceModifiedError('File identity changed')

@contextmanager
def x_locked(path,identity):
    h=kernel32.CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,None,OPEN_EXISTING,
                FILE_FLAG_OPEN_REPARSE_POINT|FILE_FLAG_OPEN_NO_RECALL|FILE_FLAG_BACKUP_SEMANTICS,None)
    if not is_valid_handle(h):raise ctypes.WinError(ctypes.get_last_error())
    try:
        x_guard(path,identity)
        yield h
    finally:kernel32.CloseHandle(h)
