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

def x_verified_ranges(run, win, buf, block, threshold, *, iso_identity=None):
    """For local ISO dips, require a continuous run both before and after rereading."""
    minimum = 0
    rows = run.blocks
    size = sum(n for _, n, _ in rows)
    kwargs = dict(use_backup_semantics=bool(getattr(run, 'worker_privs', {}).get('SeBackupPrivilege')))
    if iso_identity is not None:
        minimum = max(128 * 2**20, 2 * block)
        rows = (row for row in rows if row[1] == block and 0 < row[2] < threshold)
        kwargs['scan_identity'] = iso_identity
    confirmed = []
    for a, b in x_ranges(rows, threshold, size, block):
        if b - a < minimum:
            continue
        for i in range(a, b, block):
            check_pause_and_stop(run.api._stop_event, run.api._pause_event)
            if minimum and getattr(run, 'guard12', None):
                run.guard12(win)
            val = confirm_slow_zone(win, i, buf, block, **kwargs)
            if val < threshold and run.opt.get('repeat_blocks'):
                check_pause_and_stop(run.api._stop_event, run.api._pause_event)
                val = max(val, confirm_slow_zone(win, i, buf, block, **kwargs))
            if 0 < val < threshold:
                if confirmed and confirmed[-1][1] == i:
                    confirmed[-1][1] = min(b, i + block)
                else:
                    confirmed.append([i, min(b, i + block)])
    return [[a, b] for a, b in confirmed if b - a >= minimum]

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
