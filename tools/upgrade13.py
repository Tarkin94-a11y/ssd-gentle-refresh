"""Use the v12.0 update transaction against two disposable copies. No network."""
from pathlib import Path
import tempfile,hashlib,types,shutil,sys,sqlite3
old=Path(sys.argv[1]).resolve()
new=Path('dist/SSDGentleRefresh_v13.0.exe').resolve()
s=(old/'ssd_gentle_refresh_v12.0_webview.py').read_bytes()
assert hashlib.sha256(s).hexdigest()=='41a64c44ff232cb33eff386e952c0ad656758a3d6119660935d1f7f0ef851fd9'
exe=old/'SSDGentleRefresh_v12.0.exe'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='71272ea7054f2f21fdba5ea32c7a8ae445bd9f92f2f0a021013ebd79b127f4d1'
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
    info=dict(m._binary_info(new),tag='v13.0',name=new.name,newer=True)
    stage=m._stage_update(stable,info,new)
    m._replace_and_test(stable,stage,info,False)
    assert m._binary_info(stable)==m._binary_info(new)
    assert m._binary_info(stage/'Previous.exe')==m._binary_info(exe)
    with m.closing(sqlite3.connect(p/'sgr20.sqlite')) as db:
        assert db.execute('select id from runs').fetchone()==('legacy',)
    print(m.UPDATE_TAG,'->',(stage/'ready').read_text('ascii'),'OK')
