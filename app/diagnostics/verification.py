import math
import os
from app.core.paths import to_win32_path
from app.core.safety import _db_object1322, _history_dict132, x_fingerprint
from app.diagnostics.degradation import classify
from app.diagnostics.heatmap import byte_map

def paired12(run,rec):
    extra=run.measure
    extra['block12']=run.cfg['block_mb']
    extra['engine12']=rec.get('engine')
    extra['avg_only12']=run.cfg.get('avg_only',False)
    if not rec.get('sha_verified'):
        extra.pop('layout12',None)
        return
    try:
        st=os.lstat(to_win32_path(rec['path']))
        if st.st_size==rec['size'] and st.st_mtime_ns==rec['mtime_ns']:
            rec['identity']=x_fingerprint(st)
    except OSError:
        pass
    extra['id_after12']=rec.get('identity')
    extra['digest12']=rec.get('sha256')
    layout=extra.get('layout12')
    if layout and run.after_blocks and sum(b[1] for b in run.after_blocks)==rec['size']:
        extra['post12']=byte_map(run.after_blocks,layout,run.cs,run.capacity,extra.get('threshold'))
    if run.opt.get('game_root'):
        run.data['game_verified12']=run.data.get('game_verified12',0)+1


def recheck_maps12(db,rid):
    maps={}
    seen={}
    sql=("select path,done,data from due where "
         "case when json_valid(data) then case when json_type(data)='object' then json_extract(data,'$.origin') end end=? "
         "and (done=-2 or case when json_valid(data) then case when json_type(data)='object' then json_extract(data,'$.manual12') end end=1) "
         "order by id")
    for path,done,data in db.execute(sql,(rid,)):
        if seen.get(path)==-2:
            continue
        seen[path]=done
        maps[path]=(_history_dict132(data) or {}).get('post12',[]) if done==1 else []
    return maps


def effectiveness12(db,rid):
    summary=dict(total=0,sha=0,allocation=0,mapped=0,paired=0,unknown=0,recovered=0,improved=0,
                 slow=0,regressed=0,changed_id=0,eligible=0,verified=0,longterm=0,mismatch=0,failed=0,bytes=0)
    checks={}
    for row in db.execute("select path,data,done from due where case when json_valid(data) then case when json_type(data)='object' then json_extract(data,'$.origin') end end=? order by id",(rid,)):
        meta=_db_object1322(row['data'])
        days=meta.get('days',0)
        if row['done']==1 and type(days) in (int,float) and math.isfinite(days) and days>=30:summary['longterm']+=1
        # A later throughput measurement cannot resolve a recorded integrity incident.
        if row['done']==-2 or (meta.get('manual12') and checks.get(row['path'],(0,))[0]!=-2):
            checks[row['path']]=(row['done'],meta)
    before=after=paired_bytes=0
    details=[]
    for f in db.execute("select * from files where run=? and status='refreshed'",(rid,)):
        extra=_history_dict132(f['extra']) or {}
        summary['total']+=1
        alloc=extra.get('allocation') or {}
        if (isinstance(alloc,dict) and type(alloc.get('checked')) is int
                and type(alloc.get('matched')) is int and 0<=alloc['matched']<=alloc['checked']
                and alloc['checked']>0):
            summary['mapped']+=1
            summary['allocation']+=int(alloc['matched']==alloc['checked'])
        if extra.get('verified12'):
            summary['sha']+=1
            if extra.get('id_after12') and extra.get('digest12'):
                summary['eligible']+=1
                summary['bytes']+=f['size']
            if (type(f['size']) in (int,float) and math.isfinite(f['size']) and f['size']>0
                    and type(f['avg']) in (int,float) and type(f['after']) in (int,float)
                    and math.isfinite(f['avg']) and math.isfinite(f['after'])
                    and f['avg']>0 and f['after']>0):
                tb=f['size']/f['avg']
                ta=f['size']/f['after']
                if math.isfinite(tb) and math.isfinite(ta) and math.isfinite(before+tb) and math.isfinite(after+ta):
                    summary['paired']+=1
                    paired_bytes+=f['size']
                    before+=tb
                    after+=ta
        if extra.get('id_before12') and extra.get('id_after12') and extra['id_before12']!=extra['id_after12']:
            summary['changed_id']+=1
        status='unknown'
        done,meta=checks.get(f['path'],(0,{}))
        if done==1:
            summary['verified']+=1
            status=classify(f['avg'],meta.get('measured'),meta.get('p5'),f['lim'],extra.get('avg_only12'))
        elif done==-2:
            summary['failed']+=1
            status='mismatch'
        elif done==-1:
            summary['failed']+=1
        summary[status]+=1
        if len(details)<200 and (meta or extra.get('verified12')):
            details.append([f['path'],f['avg'],f['after'],meta.get('measured'),status])
    ratio=(before/after) if (after>0 and math.isfinite(before) and math.isfinite(after)) else None
    gain=(ratio-1)*100 if ratio is not None else None
    summary['gain']=round(gain,1) if gain is not None and math.isfinite(gain) else None
    if before>0 and after>0 and math.isfinite(before) and math.isfinite(after):
        b_avg=paired_bytes/before
        a_avg=paired_bytes/after
        saved=(before-after)/1e6
        if math.isfinite(b_avg) and math.isfinite(a_avg) and math.isfinite(saved):
            summary.update(before_avg=b_avg,after_avg=a_avg,saved_seconds=saved,paired_bytes=paired_bytes)
    summary['details']=details
    return summary


def repeat_warning12(db,disk,path,size,mtime,identity):
    row=db.execute("""select data from due where disk=? and path=? and done=1
        and case when json_valid(data) then json_extract(data,'$.manual12') end=1 order by id desc limit 1""",(disk,path)).fetchone()
    if not row:return False
    m=_db_object1322(row[0])
    return (m.get('identity') and m['identity']==identity and m.get('size')==size and m.get('mtime')==str(mtime) and
            classify(m.get('before'),m.get('measured'),m.get('p5'),m.get('limit'),m.get('avg_only')) in ('slow','regressed'))
