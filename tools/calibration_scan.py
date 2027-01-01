"""Integration smoke: create seven test files, then use read-only Scan."""
import sys, os, tempfile, shutil, types, json
from pathlib import Path
from contextlib import closing
repo=Path(__file__).resolve().parents[1]
src=next((repo/'src').glob('ssd*15.0.4*.py'))
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    if '--modules' in sys.argv:
        sys.path[:0] = [str(repo), str(repo / 'tests')]
        from modular_fixture import application as m
        m.get_app_dir = lambda: str(p)
    else:
        m=types.ModuleType('scan')
        m.__file__=str(p/'sample.py')
        exec(compile(src.read_bytes(),str(src),'exec'),m.__dict__)
    thermal_test='--thermal-test' in sys.argv
    if thermal_test or os.getenv('GITHUB_ACTIONS')=='true':
        actual=m.query_drive_telemetry
        samples=iter([70,61,60] if thermal_test else [])
        observed=[]
        def telemetry(*args, **kwargs):
            temp=next(samples,37)
            observed.append(temp)
            return dict(actual(*args, **kwargs),temp_c=temp)
        m.query_drive_telemetry=telemetry
        print('Simulated temperature:', '70 -> 61 -> 60 C' if thermal_test else '37 C')
    api=m.RefreshBackendAPI()
    assert Path(api._data_dir).resolve()==p.resolve()
    target=p/'samples'
    target.mkdir()
    assert shutil.disk_usage(p).free>2*2**30
    if thermal_test:
        # Exercise the real read-only worker and hysteresis without a hot drive.
        (target/'test.bin').write_bytes(os.urandom(8*2**20))
        api._lang='en'
        read=m.scan_file_blocks
        at_read=[]
        def record_read(*args, **kwargs):
            at_read.append(observed.copy())
            return read(*args, **kwargs)
        m.scan_file_blocks=record_read
        job=api.start_job(dict(target=str(target),method='replace',apply=False,block_mb=1,
            min_size_mb=1,threshold=1500,auto_trim=False,thermal_guard=True,thermal_max_c=70))
        assert job['ok'],job
        # Completion clears the API reference, so retain the worker across join.
        worker=api._worker_thread
        if worker is not None:
            worker.join(45)
        if worker is not None and worker.is_alive():
            api._stop_event.set()
            raise TimeoutError('Cooling did not finish')
        logs=' '.join(e['t'] for e in api._pending_logs)
        assert 'reached 70' in logs and 'cooled to 60' in logs,(observed,logs)
        assert at_read and at_read[0][:3]==[70,61,60],at_read
        assert api._stats['scanned_files']==1 and not api._stats['refreshed_files']
        print('PASS: paused at 70 C, held at 61 C, resumed at 60 C before reading')
        sys.exit(0)
    for i in range(7):
        with (target/f'test{i}.bin').open('xb') as f:
            for j in range(3): f.write(os.urandom(16*2**20))
    api._opt20.update(history=True,calibrate12=True)
    job=api.start_job(dict(target=str(target),method='replace',apply=False,block_mb=16,min_size_mb=4,threshold=1500,auto_trim=False,thermal_guard=True))
    assert job['ok'],job
    worker=api._worker_thread
    if worker is not None:
        worker.join()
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
    worker=api._worker_thread
    if worker is not None:
        worker.join()
    snap=api.quick_files()['info']
    assert snap['state']=='OK' and snap['read'] and api._dry_queue_ver==before,snap
    print('Quick Scan, threshold, link, insight OK')
