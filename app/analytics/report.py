import datetime
import html
from app.core.safety import _history_dict132
from app.core.selection import x_disk_report
from app.core.windows import VERSION, _tr
from app.diagnostics.verification import effectiveness12
from app.methods.v2_hybrid import hybrid_report

def x_report_html(db,rid,lang):
    r=x_disk_report(db,rid)
    if not r:raise ValueError("Unknown report")
    def esc(s):return html.escape(str(s if s is not None else '—'))
    def tr(a,b):return _tr(lang,a,b)
    def table(labels,rows):
        return '<table><tr>'+''.join('<th>'+esc(x)+'</th>' for x in labels)+'</tr>'+''.join('<tr>'+''.join('<td>'+esc(y)+'</td>' for y in row)+'</tr>' for row in rows)+'</table>'
    d=r['data']
    content='<!doctype html><meta charset=utf-8><title>SSD Gentle Refresh '+esc(VERSION)+'</title><style>body{font:15px Segoe UI,sans-serif;color:#142838;margin:4%}table{border-collapse:collapse;width:100%}td,th{padding:7px;border-bottom:1px solid #ccd7df;text-align:left;overflow-wrap:anywhere}th{background:#e2f2fa}h2{color:#036481}</style>'
    try:stamp=datetime.datetime.fromtimestamp(r['ts'])
    except (OSError,OverflowError,TypeError,ValueError):stamp=r['ts']
    content+='<h1>SSD Gentle Refresh '+esc(VERSION)+' · '+esc(r['mode'])+'</h1><p>'+esc(stamp)+' · '+esc(r['target'])+' · '+esc(d.get('status'))+'</p>'
    content+=table(['SSD Lab',tr('Hodnota','Value')],[(k,d.get(k,0)) for k in ('seconds','excluded','interval_skips','busy_skips','no_gain','program_gib')])
    if d.get("stats",{}).get("move_mode"):
        content+=table([d["stats"]["move_mode"],tr("Počet","Count"),"GiB"],[(name,count,f"{amount:.3f}") for name,count,amount in hybrid_report(d["stats"],lang)])
        st=d["stats"]
        content+='<p>'+tr("Ověřené clustery","Verified clusters")+' · '+esc(st.get("verified_clusters",0))+' · '+tr("Fragmenty před a po","Fragments before and after")+' · '+esc(st.get("fragments_before",0))+' → '+esc(st.get("fragments_after",0))+'</p>'
    if r['mode']=='APPLY':
        summary=effectiveness12(db,rid)
        content+='<h3>'+tr('Účinnost obnovy','Refresh effectiveness')+'</h3>'+table(
            [tr('Ukazatel','Metric'),tr('Výsledek','Result')],[(k,v) for k,v in summary.items() if k!='details'])
        content+=table([tr('Soubor','File'),tr('Před','Before'),tr('Po','After'),tr('Přeměření','Recheck'),tr('Stav','Status')],summary['details'])
    if d.get('windows113'):
        win=d['windows113']
        pre,post=win.get('before',{}),win.get('after',{})
        content+='<h3>Windows</h3>'+table(['Windows',tr('Před','Before'),tr('Po','After')],[(k,pre.get(k),post.get(k)) for k in sorted(set(pre)|set(post))])
    if d.get('v4_rows'):
        content+='<h3>V4 System Safe</h3>'+''.join('<p>'+esc(k)+' · '+esc(v)+'</p>' for k,v in d['v4_rows'])
    content+='<p>Device GiB · '+esc(d.get('device_gib'))+'</p>'
    content+='<h2>SMART</h2>'+table(['SMART',tr('Před','Before'),tr('Po','After'),'Δ'],[[k,d['before'].get(k),d.get('after',{}).get(k),d.get('delta',{}).get(k)] for k in sorted(set(d['before'])|set(d.get('after',{})))])
    content+='<pre>'+esc(d.get('bitlocker',''))+'</pre>'+table([tr('Statistika','Statistic'),tr('Hodnota','Value')],d.get('stats',{}).items())
    content+='<p>'+tr('Host Writes zahrnuje i jiné procesy. Zápisy NAND a životnost jsou uvedeny jen při dostupném měření.','Host Writes includes other processes. NAND writes and wear require device support.')+'</p>'
    content+=table([tr('Cesta','Path'),'MiB','AVG MB/s','P5','Score',tr('Práh','Limit'),tr('Po','After'),tr('Změna','Change'),'Status'],
        ([f['path'],round(f['size']/2**20,2),f['avg'],f['p5'],f['score'],f['lim'],f['after'],('%+.1f%%'%((f['after']/f['avg']-1)*100)) if f['avg'] and f['after'] else None,f['status']] for f in db.execute('select * from files where run=?',(rid,))))
    if d.get("stats",{}).get("move_mode"):
        allocations=[]
        for f in db.execute("select path,extra from files where run=? and status='refreshed'",(rid,)):
            extra=_history_dict132(f["extra"]) or {}
            loc=extra.get("allocation")
            if isinstance(loc,dict):
                allocations.append([f["path"],loc.get("before"),loc.get("after"),loc.get("matched"),loc.get("checked"),extra.get("sha")])
        if allocations:
            content+='<h2>NTFS</h2>'+table([tr("Cesta","Path"),tr("Fragmenty před","Fragments before"),
                tr("Fragmenty po","Fragments after"),tr("Potvrzené clustery","Confirmed clusters"),
                tr("Požadované clustery","Requested clusters"),"SHA-256"],allocations)
    if d.get('outcome'):
        content+='<h2>'+tr('Přínos obnovy','Refresh results')+'</h2>'+table(['Metric','Value'],d['outcome'].items())
    return content
# ======================================================================================
# Backend API pro pywebview (Edge WebView2)
# ======================================================================================
