from pathlib import Path
import sys,os,hashlib,threading,types,traceback,json,time,subprocess
here=Path(__file__).resolve().parent
if not __debug__:raise SystemExit("Assertions required")
modular = sys.argv[-1:] == ['--modules']
arguments = sys.argv[1:-1] if modular else sys.argv[1:]
if len(arguments) not in (0, 4):
    raise SystemExit('Expected no target or the four isolated NTFS fixture arguments')
local = not arguments
if local:
    import uuid
    import tempfile
    temp=tempfile.TemporaryDirectory()
    run=Path(temp.name)/'isolated'
    run.mkdir()
    root=run/'samples'
    root.mkdir()
else:
    run=Path(sys.argv[4])
    root=Path(sys.argv[1])
    assert run.resolve().parent==here and run.name.startswith('run-') and run.parent==here and root==Path(root.anchor) and root.drive.upper()!='C:'
log=(run/'test.log').open('x',encoding='utf8')
def out(*x):print(*x,file=log,flush=True);print(*x,flush=True)
if local and os.getenv('GITHUB_ACTIONS')=='true':
    import faulthandler
    faulthandler.dump_traceback_later(120,exit=True)
else:
    sys.stderr=log
repo=here.parent
raw=next((repo/'src').glob('ssd*15.0.2*.py')).read_bytes()
assert hashlib.sha256(raw).hexdigest() in (repo/'tests/test_v100.py').read_text('utf8')
if not local and not modular and hasattr(sys,'monitoring'):
    import atexit
    monitor=sys.monitoring
    monitor.use_tool_id(2,'VHD coverage')
    source=str(next((repo/'src').glob('ssd*15.0.2*.py')))
    lines=set()
    def event(code,line):
        if code.co_filename==source:lines.add(line)
    monitor.register_callback(2,monitor.events.LINE,event)
    monitor.set_events(2,monitor.events.LINE)
    def report():
        monitor.set_events(2,0)
        (run/'lines.json').write_text(json.dumps(dict(digest=hashlib.sha256(raw).hexdigest(),lines=sorted(lines))))
    atexit.register(report)
if modular:
    sys.path[:0] = [str(repo), str(repo / 'tests')]
    from modular_fixture import application as m
    m.get_app_dir = lambda: str(run)
else:
    m=types.ModuleType('ssd')
    m.__file__=str(run/'engine.py')
    exec(compile(raw,str(next((repo/'src').glob('ssd*15.0.2*.py'))),'exec'),m.__dict__)
actual_telemetry=m.query_drive_telemetry
if local and os.getenv('GITHUB_ACTIONS')=='true':
    # Only for the disposable CI folder. Keep all other SMART fields intact.
    def ci_telemetry(*args, **kwargs):
        return dict(actual_telemetry(*args, **kwargs), temp_c=37)
    m.query_drive_telemetry=ci_telemetry
    out('Temporary-folder integration test: simulated temperature 37 C')
def wait_worker(api):
    with api._lock:thread=api._worker_thread
    if thread is not None:thread.join()
    assert not api._running
def guard(p):
    assert p.resolve().is_relative_to(root.resolve()) and not p.is_symlink()
    if local:return
    v=m.resolve_volume_info(str(p))
    assert v['phys_nums']==[int(sys.argv[2])] and v['fs_type']=='NTFS' and v['vol_guid'].rstrip('\\').upper()==sys.argv[3].rstrip('\\').upper(),v
    assert v['real_root'].upper()==str(root).upper()
guard(root)
if not local:out('volume',m.resolve_volume_info(str(root)),m.enable_privileges(['SeManageVolumePrivilege']))
M=2**20
def sample(name):
    guard(root)
    d=root/name
    d.mkdir()
    p=d/'payload.bin'
    with p.open('xb') as f:
        for i in range(8):f.write(os.urandom(M))
    guard(p)
    return p
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def acl(p):return subprocess.check_output([os.environ['SystemRoot']+r'\System32\icacls.exe',str(p)])
def meta(p):
    st=p.stat()
    return sha(p),st.st_size,st.st_mtime_ns,acl(p),st.st_ino,st.st_nlink
def mapping(p):
    win=m.to_win32_path(str(p))
    with m.x_locked(win,m.x_fingerprint(p.stat())) as h:
        return m.get_file_extents(h)
def lcns(rows):return {v+i:l+i for v,n,l in rows for i in range(n)}
def run_job(method,hard=False,fixture=''):
    p=sample(method+fixture+('links' if hard else ''))
    if hard:os.link(p,p.with_suffix('.hard'))
    prev=meta(p)
    old=mapping(p)
    api=m.RefreshBackendAPI()
    assert Path(api._data_dir).resolve()==run.resolve()
    api._opt20.update(interval=0,history=True)
    if fixture:api._opt20.update(selective=fixture=='ranges',reboot=True,delay=False)
    cfg=dict(target=str(p.parent),method=method,apply=True,full_refresh=True,block_mb=1,min_size_mb=1,threshold=999999,
        max_write_gb=1,verify_move_sha=True,verify_clusters=True,auto_trim=False,thermal_guard=False,smart_guard=False,hybrid_fallback=False)
    if method=='safe' or local:cfg.update(apply=False,full_refresh=False)
    if fixture=='full':
        cfg.update(full4=True,measure4=True)
    def job():
        guard(p)
        res=api.start_job(cfg)
        out('start',method,res)
        assert res['ok'],res
        wait_worker(api)
        out('end',api._status,{k:v for k,v in api._stats.items() if v})
        out('log',[e['t'] for e in api._pending_logs if e['l'] in ('warn','err')][-6:])
    job()
    if local:
        assert len(api._last_dry_candidates)==1
        cfg.update(apply=True,use_dry_queue=True)
        job()
    if method=='safe':
        cfg.update(apply=True,use_dry_queue=True)
        preview=api.v4_preview(cfg)
        out('V4 preview',preview)
        if fixture:assert preview['ok'],preview
        else:assert not preview['ok'],preview
        if not preview['ok']:
            assert prev==meta(p) and old==mapping(p)
            out('BLOCKED V4 without writes')
            return
        cfg.update(version4=preview['version'])
        if fixture=='full':cfg.update(token4=preview['token'],backup4=True)
        job()
    after=meta(p)
    new=mapping(p)
    out('sha',prev[0],after[0],'ids',prev[4],after[4],'links',after[5],'extents',old[:6],new[:6])
    assert prev[:4]==after[:4] and api._stats['refreshed_bytes']==8*M
    if hard or method in ('move','safe'):
        assert prev==after and api._stats['verified_clusters']==2048 and api._stats['verified_moves']==1
        assert all(lcns(new)[k]!=l for k,l in lcns(old).items())
        if hard:assert meta(p.with_suffix('.hard'))[0]==prev[0]
    else:assert prev[4]!=after[4]
    if not fixture and (local or method!='safe'):
        rid=api._review['id']
        r=api.comparison12(rid)
        out('effect',r['effect'])
        assert r['effect']['eligible']==1
        if local:
            out('map',list(map(lambda c:sum(v[2] for v in c if v),r['panels'])))
            assert r['effect']['paired']==r['effect']['changed_id']==1
            assert all(sum(v[2] for v in c if v)==8*M for c in r['panels'])
        check=api.verify_refresh(rid)
        out('verify',check)
        assert check.get('ok'),check
        wait_worker(api)
        result=api.comparison12(rid)['effect']
        out('result',result,api._review,api._status)
        assert result['verified']==1 and meta(p)==after
        if local:
            checked=api.comparison12(rid,'',512,True)
            assert all(sum(v[2] for v in c if v)==8*M for c in checked['panels'])
            assert api._stats['scanned_files']==1 and api._stats['scanned_bytes']==8*M
            assert meta(p)==after
            with m.closing(m.x_db(api)) as db:assert 'Refresh effectiveness' in m.x_report_html(db,rid,'en')
            out('PASS recheck maps and report')
    if fixture:
        out('report',api._review['data']['v4_rows'])
        guard(p)
        verify=api.lab_tick(True)
        out('manual verify',verify)
        assert verify.get('ok')
        wait_worker(api)
        with m.closing(m.x_db(api)) as db:
            status=db.execute('select done from due where path=?',(str(p),)).fetchall()
            out('due',list(map(tuple,status)),api._status)
            assert len(status)==1 and status[0][0]==1
        assert meta(p)==after and mapping(p)==new
def move_case(name):
    p=sample(name)
    orig=meta(p)
    win=m.to_win32_path(str(p))
    old=lcns(mapping(p))
    guard(p)
    ctx=m.VolumeMoveContext(root.drive,M)
    stop=threading.Event()
    a=dict(size=8*M,previous=[],done=[],verify=True)
    spans=[[256,768]] if name=='selective' else None
    def call():
        guard(p)
        with m.x_locked(win,m.x_fingerprint(p.stat())) as h:
            return m.move_file_via_ntfs(win,ctx,stop,threading.Event(),locked_handle=h,audit=a,spans=spans,
                budget_bytes=M if name=='limit' else 8*M,chunk_cb=(lambda n:stop.set()) if name=='resume' and not a['previous'] else None)
    try:
        try:out('move result',call())
        except m.StopRequested:
            assert name=='resume' and a['done']
            out('checkpoint',a['done'])
            assert orig==meta(p)
            a.update(previous=a['done'],done=[])
            stop.clear()
            out('resumed',call())
        except m.MoveSafetyStop:
            assert name=='limit' and old==lcns(mapping(p)) and orig==meta(p)
            return
        new=lcns(mapping(p))
        changed={k for k,l in old.items() if new[k]!=l}
        out('moved clusters',len(changed),a)
        assert name!='limit' and orig==meta(p) and a['matched']==a['checked']==len(changed)
        assert changed==(set(range(256,768)) if spans else set(old))
        if name=='resume':assert a['previous']
    finally:ctx.close()
cases=[('V1',lambda:run_job('replace')),('V2 data',lambda:run_job('hybrid'))]
if not local:
    cases.extend([('V2 hardlink',lambda:run_job('hybrid',True)),('V3',lambda:run_job('move')),('V4',lambda:run_job('safe'))])
    cases.extend((n,lambda n=n:move_case(n)) for n in ('selective','resume','limit'))
def reload_test():
    guard(root)
    assert not local and root.drive!='C:'
    def fixture(letter,*args,**kwargs):
        assert letter.rstrip('\\').upper()==root.drive.upper()
        return dict(temp_c=37,health_pct=100,crit_warning=0,media_errors=0)
    m.query_drive_telemetry=fixture
    p=sample('queue')
    q=p.with_name('writer.bin')
    z=p.with_name('changed.bin')
    for f in (q,z):
        with f.open('xb') as h:h.write(os.urandom(8*M))
    before=[meta(f) for f in (p,q,z)]
    old=[mapping(f) for f in (p,q,z)]
    cfg=dict(target=str(p.parent),method='safe',apply=False,block_mb=1,min_size_mb=1,threshold=999999,
        max_write_gb=1,auto_trim=False)
    def new():
        api=m.RefreshBackendAPI()
        assert Path(api._data_dir).resolve()==run.resolve()
        return api
    def job(api):
        guard(p)
        if cfg['apply']:
            prev=api.v4_preview(cfg)
            out('preview',prev)
            assert prev['ok']
            cfg.update(version4=prev['version'])
        res=api.start_job(cfg)
        assert res['ok'],res
        wait_worker(api)
        out('end',api._status,{k:v for k,v in api._stats.items() if v})
        out('log',[e['t'] for e in api._pending_logs if e['l'] in ('warn','err')][-10:])
        out('queue',[c['path'] for c in api._last_dry_candidates],api._last_dry_meta)
    a=new()
    job(a)
    assert len(a._last_dry_candidates)==3
    cfg.update(apply=True,use_dry_queue=True)
    z.rename(z.with_suffix('.old'))
    with z.open('xb') as h:h.write(os.urandom(8*M))
    os.utime(z,ns=(before[2][2],before[2][2]))
    replacement=meta(z)
    newmap=mapping(z)
    assert replacement[1:3]==before[2][1:3] and replacement[4]!=before[2][4]
    b=new()
    out('reloaded',len(b._last_dry_candidates))
    assert len(b._last_dry_candidates)==3
    with q.open('r+b') as handle:job(b)
    assert b._stats['still_locked']==1 and b._stats['errors']==0
    assert meta(p)==before[0] and mapping(p)!=old[0]
    assert meta(q)==before[1] and mapping(q)==old[1]
    assert meta(z)==replacement and mapping(z)==newmap
    out('CHECK valid file moved, open writer and substituted file untouched')
    assert b._stats['verified_moves']==1
    c=new()
    assert any(Path(row['path'])==q for row in c._last_dry_candidates)
    relocated=mapping(p)
    job(c)
    assert c._stats['verified_moves']==1 and meta(q)==before[1] and mapping(q)!=old[1]
    assert meta(z)==replacement and mapping(z)==newmap and mapping(p)==relocated
    out('CHECK writer released and moved, substitute and completed file untouched')
def hold():
    api=m.RefreshBackendAPI()
    with m.closing(m.x_db(api)) as db:
        assert db.execute('select count(*) from v4hold').fetchone()[0]==0
    out('CHECK missing SMART not persisted as alarm')

def virtual(kind):
    assert not local and root.drive!='C:'
    guard(root)
    orig=m.query_drive_telemetry
    def fixture(letter,*args,**kwargs):
        assert letter.rstrip('\\').upper()==root.drive.upper()
        return dict(temp_c=37,health_pct=100,crit_warning=0,media_errors=0)
    try:
        m.query_drive_telemetry=fixture
        run_job('safe',fixture=kind)
    finally:m.query_drive_telemetry=orig
if not local:cases.extend([('SMART hold',hold),('V4 simulated SMART only',lambda:virtual('normal')),('V4 selective simulated SMART only',lambda:virtual('ranges'))])
if not local:cases.append(('V4 full simulated SMART',lambda:virtual('full')))
if not local:cases.append(('queue reload with writer and substituted file, simulated SMART',reload_test))
fail=0
for name,fn in cases:
    out('RUN',name)
    try:fn();out('END',name)
    except Exception:
        traceback.print_exc(file=sys.stderr if local else log)
        fail+=1
        log.flush()
out('failures',fail)
if local:
    sys.stderr=sys.__stderr__
    log.close()
    temp.cleanup()
if fail:sys.exit(1)

if not local:
    m.query_drive_telemetry=actual_telemetry


    for method in ('replace','hybrid','move'):
        p=sample('identity_'+method)
        api=m.RefreshBackendAPI()
        assert Path(api._data_dir).resolve()==run.resolve()
        cfg=dict(target=str(p.parent),method=method,apply=False,full_refresh=False,block_mb=1,min_size_mb=1,threshold=999999,
            max_write_gb=1,verify_move_sha=True,verify_clusters=True,auto_trim=False,thermal_guard=False,smart_guard=False,hybrid_fallback=False)
        def job():
            guard(p)
            res=api.start_job(cfg)
            assert res['ok'],res
            wait_worker(api)
            out(method,api._status,{k:v for k,v in api._stats.items() if v})
        job()
        assert len(api._last_dry_candidates)==1
        api=m.RefreshBackendAPI()
        assert len(api._last_dry_candidates)==1
        assert api._last_dry_candidates[0]['scan_ns']>0
        original=meta(p)
        out('original ID',original[4],'saved fingerprint',api._last_dry_candidates[0].get('identity'))
        p.rename((root/('kept_'+method+'.orig')))
        with p.open('xb') as f:f.write(os.urandom(8*M))
        os.utime(p,ns=(original[2],original[2]))
        before=meta(p)
        assert before[1:3]==original[1:3] and before[4]!=original[4]
        loc=mapping(p)
        cfg.update(apply=True,use_dry_queue=True)
        job()
        after=meta(p)
        out('new ID',before[4],'final ID',after[4],'mapping changed',mapping(p)!=loc,'data intact',before[0]==after[0])
        assert before[:4]==after[:4] and original[0]==sha((root/('kept_'+method+'.orig')))

        assert before==after and mapping(p)==loc and api._stats['modified_skipped']==1
        assert not api._stats['refreshed_files']
        out('PASS substituted file skipped after reload',method)
        cfg.update(apply=False,use_dry_queue=False)
        job()
        api=m.RefreshBackendAPI()
        cfg.update(apply=True,use_dry_queue=True)
        job()
        assert api._stats['refreshed_files']==1 and sha(p)==before[0]
        out('pair',api._diag_pair)
        assert api._diag_pair['paired']==1,api._diag_pair
        out('PASS fresh queue refreshed',method)

    if not local:
        guard(p)
        api._opt20.update(history=True,repeat_blocks=True)
        cfg.update(apply=False,use_dry_queue=False)
        job()
        d=api._diag_files
        out('diag', {k:v for k,v in d.items() if k not in ('cells','ranges')})
        assert d['retests']==8 and sum(d['bins'])==8 and d['ranges']
        a,b,path,off=d['ranges'][0]
        assert Path(path)==p and off==0
        guard(root)
        info=api.diag_preview(str(root))
        out('preview',info)
        info=info['info']
        assert info['disk']==int(sys.argv[2]) and info['total']<=2*2**30
        assert api.diag_view(False,-1,str(a//info['sector']))['paths'][0][2]==path
        digest=sha(p)
        res=api.diag_start(str(root),info,0,20,True)
        assert res['ok'],res
        thread=api._worker_thread
        if thread:thread.join()
        snap=api.diag_view(True,-1,str(a//info['sector']))
        out('raw', {k:v for k,v in snap['data'].items() if k!='cells'})
        assert snap['data']['status']=='OK' and snap['data']['done']==info['total'] and all(x is not None for x in snap['data']['cells'])
        assert snap['paths'][0][2]==path and sha(p)==digest
        out('PASS diagnostics, file map and full read')


        import shutil
        out('layout_id',info.get('layout_id'))
        assert info.get('layout_id')
        a=api.survey_view(str(root))
        assert a['ok'] and sum(a['item']['counts'])==info['total']
        out('coverage',len(a['rows']))
        prev=api._dry_queue_ver
        for z in [25,200,1000]:
            assert api.diag_start(str(root),info,1,20,True,z)['ok']
            t=api._worker_thread
            if t:t.join()
            d=api._diag_raw
            out('sample',z,d['status'],d['done'])
            assert d['status']=='OK' and d['done']==sum(d['counts'])==info['total']//512*z//10000*512
            assert api._dry_queue_ver==prev
        out('PASS survey')
        api2=m.RefreshBackendAPI()
        x=api2.insight_view(str(root))
        out('methods',x['methods'])
        out('ages',x['ages'])
        assert x['files'] and sum(v['count'] for v in x['ages'])>=1
        assert x['methods']
        fid=x['files'][0]['id']
        detail=api2.insight_file(fid)
        assert detail['detail']['worst']
        reads=api2.insight_file(fid,0)
        out('reread',reads)
        assert len(reads['readings'])==3
        plan=api2.plan_budget(1,'balance')
        out('budget',plan.get('bytes'))
        assert plan['bytes']>0
        out('PASS analysis')
        orig_pass=m.diag_pass
        def pause_after_first(data,read,check,report,*args):
            def stop_after(d):
                report(d)
                api._stop_event.set()
            return orig_pass(data,read,check,stop_after,*args)
        m.diag_pass=pause_after_first
        try:
            assert api.diag_start(str(root),info,1,20,True)['ok']
            thread=api._worker_thread
            if thread:thread.join()
            assert api._diag_raw['status']=='Stop',api._diag_raw['status']
            stamp=api._diag_raw['stamp']
        finally:m.diag_pass=orig_pass
        resume=m.RefreshBackendAPI()
        assert resume.survey_view(str(root),stamp)['item']['done']==M
        assert resume.diag_start(str(root),info,1,20,True,10000,stamp)['ok']
        thread=resume._worker_thread
        if thread:thread.join()
        out('resume',resume._diag_raw['status'],resume._diag_raw['done'])
        assert resume._diag_raw['status']=='OK' and sum(resume._diag_raw['counts'])==info['total'] and sum(resume._diag_raw['bins'])==1536
        out('PASS checkpoint and restart')
        link=resume.link_view(str(root))
        out('connection',link['fs_type'],link['cluster'])
        assert link['cluster']==4096 and link['fs_type']=='NTFS'
