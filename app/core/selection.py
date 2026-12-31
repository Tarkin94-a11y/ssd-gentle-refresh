import hashlib
import json
import os
from app.core.paths import check_pause_and_stop
from app.core.safety import X_DEFAULTS, _db_object1322, x_options, x_ranges
from app.core.scanner import confirm_slow_zone

def x_manifest(api):
    path=os.path.join(api._data_dir,'sgr20.options.json')
    if not os.path.isfile(path):return dict(X_DEFAULTS)
    try:
        with open(path,encoding='utf8') as f:return x_options(json.load(f))
    except Exception:return dict(X_DEFAULTS,diagnostic=True)

def x_verified_ranges(run,win,buf,block,threshold):
    slow=x_ranges(run.blocks,threshold,sum(x[1] for x in run.blocks),block)
    confirmed=[]
    for a,b in slow:
        for i in range(a,b,block):
            check_pause_and_stop(run.api._stop_event,run.api._pause_event)
            val=confirm_slow_zone(win,i,buf,block,use_backup_semantics=bool(getattr(run,'worker_privs',{}).get('SeBackupPrivilege')))
            if val<threshold and run.opt.get('repeat_blocks'):
                check_pause_and_stop(run.api._stop_event,run.api._pause_event)
                val=max(val,confirm_slow_zone(win,i,buf,block,use_backup_semantics=bool(getattr(run,'worker_privs',{}).get('SeBackupPrivilege'))))
            if 0<val<threshold:
                if confirmed and confirmed[-1][1]==i:confirmed[-1][1]=min(b,i+block)
                else:confirmed.append([i,min(b,i+block)])
    return confirmed

def x_file_hash(p):
    digest=hashlib.sha256()
    with open(p,'rb') as f:
        for data in iter(lambda:f.read(2**20),b''):digest.update(data)
    return digest.hexdigest()

def x_disk_report(db,rid):
    row=db.execute('select * from runs where id=?',(rid,)).fetchone()
    if not row:return None
    r=dict(row);r['data']=_db_object1322(r['data'])
    return r

def x_files(db,rid,limit=500):
    return [dict(row) for row in db.execute('select * from files where run=? order by score desc,id desc limit ?',(rid,limit))]
