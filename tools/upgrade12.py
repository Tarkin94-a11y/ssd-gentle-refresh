"""Use the v11.3.2 update transaction against two disposable copies. No network."""
from pathlib import Path
import tempfile,hashlib,types,shutil,sys,sqlite3
old=Path(sys.argv[1]).resolve()
new=Path('dist/SSDGentleRefresh_v12.0.exe').resolve()
s=(old/'ssd_gentle_refresh_v11.3.2_webview.py').read_bytes()
assert hashlib.sha256(s).hexdigest()=='2477757555135e6e763ee0309151497eadcee585f3ddceddd9382122440cb9a4'
exe=old/'SSDGentleRefresh_v11.3.2.exe'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='d2d8b12ebe52f72f75031aca717ac3a4eb84d0e360120ce298cd2a64b6333c2b'
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    m=types.ModuleType('baseline')
    m.__file__=str(p/'old.py')
    exec(compile(s,m.__file__,'exec'),m.__dict__)
    stable=p/m.STABLE_EXE
    shutil.copyfile(exe,stable)
    api=types.SimpleNamespace(_data_dir=d)
    with m.closing(m.x_db(api)) as db:
        db.execute("insert into runs values('legacy',1,'test','test','DRY-RUN','{}')")
        db.commit()
    info=dict(m._binary_info(new),tag='v12.0',name=new.name,newer=True)
    stage=m._stage_update(stable,info,new)
    m._replace_and_test(stable,stage,info,False)
    assert m._binary_info(stable)==m._binary_info(new)
    assert m._binary_info(stage/'Previous.exe')==m._binary_info(exe)
    with m.closing(sqlite3.connect(p/'sgr20.sqlite')) as db:
        assert db.execute('select id from runs').fetchone()==('legacy',)
    print(m.UPDATE_TAG,'->',(stage/'ready').read_text('ascii'),'OK')
