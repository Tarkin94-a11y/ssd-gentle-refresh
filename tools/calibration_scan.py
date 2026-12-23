"""Integration smoke: create seven test files, then use read-only Scan."""
import os, tempfile, shutil, types, json
from pathlib import Path
from contextlib import closing
repo=Path(__file__).resolve().parents[1]
src=next((repo/'src').glob('ssd*12.0*.py'))
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    m=types.ModuleType('scan')
    m.__file__=str(p/'sample.py')
    exec(compile(src.read_bytes(),str(src),'exec'),m.__dict__)
    api=m.RefreshBackendAPI()
    assert Path(api._data_dir).resolve()==p.resolve()
    target=p/'samples'
    target.mkdir()
    assert shutil.disk_usage(p).free>2*2**30
    for i in range(7):
        with (target/f'test{i}.bin').open('xb') as f:
            for j in range(3): f.write(os.urandom(16*2**20))
    api._opt20.update(history=True,calibrate12=True)
    job=api.start_job(dict(target=str(target),method='replace',apply=False,block_mb=16,min_size_mb=4,threshold=1500,auto_trim=False,thermal_guard=True))
    assert job['ok'],job
    api._worker_thread.join()
    assert api._stats['scanned_files']==7 and not api._stats['refreshed_files'],api._status
    with closing(m.x_db(api)) as db:
        data=json.loads(db.execute('select data from runs order by rowid desc limit 1').fetchone()[0])
        print({k:data.get(k) for k in ('complete12','busy12','peak_c','warning','status','calibration12')})
        print([int(r[0]) for r in db.execute('select avg from files')])
    pro=api.calibration(str(target),16)
    ez=api.ez_volume(str(target)).get('calibration')
    print('Pro',pro,'EZ',ez)
    if pro:
        assert ez==pro and not api.calibration(str(target),8)
        api._opt20.update(calibrate12=False)
        assert not api.ez_volume(str(target)).get('calibration')
    print('OK' if pro else 'Fallback')

    assert api.probe_drive_threshold(str(target),16)['ok']
    v=api.insight_view(str(target))
    assert len(v['files'])==7
    f=api.insight_file(v['files'][0]['id'])
    assert f['path']
    assert api.link_view(str(target))
    before=api._dry_queue_ver
    q=api.quick_files(str(target),25,99999)
    assert q.get('ok'),q
    if api._worker_thread:api._worker_thread.join()
    snap=api.quick_files()['info']
    assert snap['state']=='OK' and snap['read'] and api._dry_queue_ver==before,snap
    print('Quick Scan, threshold, link, insight OK')
