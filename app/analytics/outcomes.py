import statistics

def recommend_file(candidate):
    metrics = candidate.get("metrics") or {}
    limit = metrics.get("threshold") or 0
    if candidate.get('avg') is None or candidate.get('p5') is None:return False
    if not limit or not metrics.get("repeat") or metrics.get("busy") or metrics.get("low_gain") or metrics.get('retry12'):
        return False
    return (candidate.get("avg",limit) < .6*limit or candidate.get("p5",limit) < .36*limit)

def low_gain_history(db,disk,path,size,mtime):
    rows = db.execute("""SELECT avg,after FROM files WHERE disk=? AND path=? AND size=?
        AND mtime=? AND status='refreshed' AND avg>0 AND after>0
        ORDER BY id DESC LIMIT 2""",(disk,path,size,str(mtime))).fetchall()
    return len(rows)==2 and all(after < avg*1.10 for avg,after in rows)

def outcome(rows):
    pairs=[r for r in rows if r['avg'] and r['after']]
    result=dict(paired=len(pairs),improved=0,flat=0,slower=0,unpaired=len(rows)-len(pairs))
    for row in pairs:
        ratio=row['after']/row['avg']
        key='improved' if ratio>1.05 else 'slower' if ratio<.95 else 'flat'
        result[key]+=row['size']
    for key in ('avg','p5','slow'):
        values=[(r[key],r['after_'+key]) for r in pairs if r.get(key)!=None and r.get('after_'+key)!=None]
        if values:
            reducer=sum if key=='slow' else statistics.mean
            result[key]=[round(reducer(series),1) for series in zip(*values,strict=True)]
    return result

def region_details(rows,extents,cluster,capacity,threshold):
    if not capacity or not cluster or not rows:return []
    cells={}
    index=0
    for vcn,length,lcn in extents:
        if lcn<0 or vcn<0 or length<=0:continue
        lo,hi=vcn*cluster,(vcn+length)*cluster
        while index<len(rows) and sum(rows[index][:2])<=lo:index+=1
        for i in range(index,len(rows)):
            offset,n,speed=rows[i]
            if offset>=hi:break
            start=max(lo,offset)
            end=min(hi,offset+n)
            if start>=end:continue
            base=lcn*cluster-lo
            first=(base+start)*8192//capacity
            last=(base+end-1)*8192//capacity
            for slot in range(max(first,0),min(8192,last+1)):
                item=cells.setdefault(slot,[speed,0,0,0])
                item[0]=min(item[0],speed)
                item[1]=max(item[1],n/max(.001,speed)/1000)
                item[2]+=int(speed<threshold)
                item[3]+=1
    return [[slot,round(v,1),round(ms,3),slow,total] for slot,(v,ms,slow,total) in cells.items()]

def project_regions(row,extra,resolution,metric):
    detail=extra.get('regions')
    if not detail:
        if resolution!=512 or metric!='speed':return
        for slot,speed in extra.get('cells',[]):yield slot,speed
        return
    for slot,speed,ms,slow,total in detail:
        if row['status']=='read_error' and metric!='errors':continue
        if metric=='speed':value=speed
        elif metric=='latency':value=ms
        elif metric=='age':value=max(0,(row['ts']-int(row['mtime'])/1e9)/86400)
        elif metric=='slow':value=100*slow/max(1,total)
        elif metric=='refresh' and row['status']=='refreshed':value=1
        elif metric=='errors' and row['status']=='read_error':value=1
        elif metric=='gain' and row['avg'] and row['after']:value=100*(row['after']/row['avg']-1)
        else:continue
        yield slot*resolution//8192,round(value,2)
