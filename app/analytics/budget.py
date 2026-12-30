import math
import os
import statistics
from app.core.safety import _history_dict132, x_bucket, x_clusters, x_health

def saved_seconds(size,before,after):
    if any(type(n) not in (int,float) or not math.isfinite(n) for n in (size,before,after)) or size<0 or min(before,after)<=0:return None
    value=size/1e6*(1/before-1/after)
    return value if math.isfinite(value) else None

def budget_plan(items,limit,mode,selective):
    if mode not in ('gain','small','balance') or not math.isfinite(limit) or limit<=0:raise ValueError('GiB')
    choices=[]
    for i,c in enumerate(items):
        m=c.get('metrics') or {}
        size=int(c['size'])
        if not c.get('enabled',True) or m.get('busy') or m.get('low_gain') or size<=0:continue
        cost=size
        if selective:
            valid=sorted((a,b) for a,b in c.get('ranges',[]) if type(a) is int and type(b) is int and 0<=a<b<=size)
            merged=[]
            for a,b in valid:
                if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],b))
                else:merged.append((a,b))
            cost=sum(b-a for a,b in merged)
            if not 0<cost<=size:continue
        if m.get('retry12'):continue
        if selective and m.get('cluster12'):
            cs=m['cluster12']
            try:cost=sum((hi-lo)*cs for lo,hi in x_clusters(merged,size,cs))
            except (ValueError,TypeError):continue
            if not cost>0:continue
        gain=saved_seconds(size,c.get('avg'),m.get('threshold'))
        if not gain or gain<=0:continue
        key={'gain':-gain,'small':cost,'balance':-gain/cost}[mode]
        choices.append((key,-gain,i,cost))
    rows=[]
    total=0
    seconds=0
    for _,negative,i,cost in sorted(choices):
        if total+cost>limit:continue
        total+=cost
        seconds-=negative
        rows.append(dict(path=items[i]['path'],cost=cost,seconds=-negative,
                         source=items[i]['size'],ranges=len(items[i].get('ranges',[]))))
    return dict(rows=rows,bytes=total,seconds=seconds,considered=len(choices))

def detail_map(run):
    rows=run.blocks
    if not rows:return {}
    times=[n/1000/max(v,1e-9) for _,n,v in rows]
    ordered=sorted(times)
    # Keep a bounded sample of worst reads plus an overview spanning the entire file.
    step=max(1,(len(rows)+95)//96)
    tiles=[round(max(times[i:i+step]),4) for i in range(0,len(rows),step)]
    detail=[]
    for i in sorted(range(len(times)),key=times.__getitem__,reverse=True)[:32]:
        off,n,rate=rows[i]
        lba=None
        if run.cs and run.diag.get('fs')=='NTFS' and run.diag.get('sector'):
            for vcn,length,lcn in run.ext:
                if lcn>=0 and vcn*run.cs<=off<(vcn+length)*run.cs and (lcn+length)*run.cs<=run.diag['length']:
                    lba=(run.diag['base']+(lcn-vcn)*run.cs+off)//run.diag['sector']
                    break
        detail.append([off,n,round(rate,2),round(times[i],4),lba,run.trials.get(off,[])])
    return dict(step=step,tiles=tiles,worst=detail,fragments=len(run.ext) or None,
                p99=ordered[math.ceil(.99*len(times))-1] if len(times)>=100 else None,maximum=ordered[-1])


def _method_row1323(row,invalid):
    meta=_history_dict132(row['extra'])
    d=_history_dict132(row['data'])
    cost=meta.get('cost',row['size']) if isinstance(meta,dict) else None
    if (meta is None or not d or not isinstance(d.get('policy'),dict)
            or not isinstance(d.get('method'),str) or type(d.get('block')) is not int or d['block']<=0
            or type(cost) not in (int,float) or not math.isfinite(cost) or cost<0
            or any(type(row[k]) not in (int,float) or not math.isfinite(row[k])
                   for k in ('size','avg','after'))
            or row['size']<0 or row['avg']<=0 or row['after']<=0):
        if invalid is not None:invalid.add(('files',row['id']))
        return None
    return (meta,d) if meta.get('verified12') else None


def matched_methods(db,disk,invalid=None):
    # Compare equal-size cohorts of distinct files with similar starting speeds.
    groups={}
    seen=set()
    sql="""select f.id,f.path,f.avg,f.after,f.size,f.extra,r.data from files f join runs r on f.run=r.id
           where f.disk=? and f.status='refreshed' and f.avg>0 and f.after>0 order by f.id desc"""
    for row in db.execute(sql,(disk,)):
        path=os.path.normcase(row['path'])
        if path in seen:continue
        pair=_method_row1323(row,invalid)
        if not pair:continue
        meta,d=pair
        ratio=row['after']/row['avg']
        if not math.isfinite(ratio):
            if invalid is not None:invalid.add(('files',row['id']))
            continue
        seen.add(path)
        key='V4' if d['policy'].get('safe') else {'move':'V3','hybrid':'V2','replace':'V1'}.get(d['method'],'?')
        mb=d['block']
        size=x_bucket(row['size'])
        speed=int(row['avg']//250)*250
        cohort=groups.setdefault((mb,size,speed),{})
        cohort.setdefault(key,[]).append((ratio,meta.get('cost',row['size'])))
    out=[]
    for (block,size,speed),methods in sorted(groups.items()):
        if len(methods)<2:continue
        count=min(len(group) for group in methods.values())
        for method,group in sorted(methods.items()):
            gain=(statistics.median(v[0] for v in group[:count])-1)*100
            written=sum(v[1] for v in group[:count])
            if not math.isfinite(gain) or not math.isfinite(written):continue
            out.append(dict(block=block,band=size,mbs=speed,n=count,method=method,
                            gain=round(gain,1),
                            written=written))
    return out

def retention_summary(db,disk,invalid=None):
    groups={}
    for row in db.execute('select id,data from due where disk=? and done=1',(disk,)):
        meta=_history_dict132(row['data'])
        if (meta is None or any(meta.get(k) is not None and type(meta[k]) not in (int,float)
                for k in ('before','measured','after','created','checked','block'))
                or not isinstance(meta.get('method12','?'),str)):
            if invalid is not None:invalid.add(('due',row['id']))
            continue
        vals=[meta.get(k) for k in ('before','measured','after','created','checked')]
        if any(v is None for v in vals):continue
        try:
            fvals=[float(v) for v in vals]
        except (OverflowError,ValueError):
            if invalid is not None:invalid.add(('due',row['id']))
            continue
        if any(not math.isfinite(v) or v<=0 for v in fvals):
            if invalid is not None:invalid.add(('due',row['id']))
            continue
        try:
            days=(fvals[4]-fvals[3])/86400
        except OverflowError:
            days=math.inf
        if not math.isfinite(days):
            if invalid is not None:invalid.add(('due',row['id']))
            continue
        if days<.75:continue
        at=min((1,7,30,90,180),key=lambda d:abs(days-d))
        key=(at,meta.get('method12','?'),meta.get('block') or 0)
        groups.setdefault(key,[]).append((days,fvals[0],fvals[2],fvals[1]))
    return [dict(days=k[0],method=k[1],block=k[2],n=len(v),values=[statistics.median(z) for z in zip(*v,strict=True)]) for k,v in sorted(groups.items())]


def method_stats(db,disk,invalid=None):
    result={}
    sql="""select f.id,f.avg,f.after,f.size,f.extra,r.data from files f join runs r on f.run=r.id
           where f.disk=? and f.status='refreshed' and f.avg>0 and f.after>0"""
    for row in db.execute(sql,(disk,)):
        pair=_method_row1323(row,invalid)
        if not pair:continue
        meta,d=pair
        try:
            t_before=row['size']/1e6/row['avg']
            t_after=row['size']/1e6/row['after']
        except OverflowError:
            t_before=t_after=math.inf
        cost=meta.get('cost',row['size'])
        if not (math.isfinite(t_before) and math.isfinite(t_after) and math.isfinite(cost)):
            if invalid is not None:invalid.add(('files',row['id']))
            continue
        key=('V4' if d['policy'].get('safe') else {'move':'V3','hybrid':'V2','replace':'V1'}.get(d['method'],'?'))
        group=result.setdefault((key,d['block']),dict(method=key,block=d['block'],count=0,size=0,cost=0,before=0,after=0))
        if not all(math.isfinite(v) for v in (group['cost']+cost,group['before']+t_before,group['after']+t_after)):
            if invalid is not None:invalid.add(('files',row['id']))
            continue
        group['cost']+=cost
        group['count']+=1
        group['size']+=row['size']
        group['before']+=t_before
        group['after']+=t_after
    return list(result.values())

def explain_run(d,ages):
    signs=[]
    samples=[d.get(k) or {} for k in ('before','after')]
    if any(x_health(s) for s in samples) or d.get('stats',{}).get('errors'):
        signs.append('health')
    if max(s.get('temp_c') or 0 for s in samples)>=65:signs.append('hot')
    if d.get('busy_skips') or d.get('busy12'):signs.append('busy')
    if d.get('recovered12') or d.get('stats',{}).get('jitter_files'):signs.append('jitter')
    if d.get('repeat12'):signs.append('persistent')
    young=[v for v in ages[:2] if v['count']>=3 and v.get('avg') is not None and math.isfinite(v['avg'])]
    old=[v for v in ages[4:6] if v['count']>=3 and v.get('avg') is not None and math.isfinite(v['avg'])]
    if young and old and statistics.mean(x['avg'] for x in old)<.65*statistics.mean(x['avg'] for x in young):
        signs.append('age')
    return signs or ['unknown']

GAME_SCOPE_KEYS=('game_root','game_roots','game_archives','game_saves','game_mods','game_check')
GAME_VETO='Herní výběr se změnil. Zopakuj Scan. / Game selection changed. Scan again.'
