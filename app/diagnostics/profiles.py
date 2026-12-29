import re
import time
from contextlib import closing
from app.core.safety import _db_object1322, queue_volume, x_busy, x_db, x_health, x_json
from app.core.telemetry import get_pcie_link_map, query_drive_telemetry
from app.core.windows import resolve_volume_info
from app.diagnostics.calibration import calibrated, valid_profile

def device12(root):
    try:
        if not root or not re.fullmatch(r'[A-Za-z]:\\',root):
            return {}
        d=query_drive_telemetry(root)
        if str(d.get('bus_type','')).upper()=='NVME':
            pm=get_pcie_link_map().get(d.get('phys_num')) or {}
            for k in ('cur_gen','cur_width','max_gen','max_width'):
                if k in pm:d['pcie_'+k]=pm[k]
        return d
    except Exception:
        return {}


def learn12(run):
    if (run.mode!='DRY-RUN' or run.cfg.get('full4') or not run.opt.get('history')
            or not run.opt.get('calibrate12') or not run.data.get('complete12')
            or run.data.get('warning') or run.opt.get('rate') or run.opt.get('repeat_blocks')):
        return
    try:
        vol=resolve_volume_info(run.root)
        if not vol.get('vol_guid') or queue_volume(vol)!=run.disk or len(vol.get('phys_nums',[]))!=1:
            return
        d=device12(run.root)
        if not d or x_health(d) or any(x_health(run.data[k]) for k in ('before','after')):
            return
        samples=run.db.execute("select size,avg from files where run=? and status='scan' and avg>0 order by size desc limit 512",(run.id,))
        result=calibrated(samples,run.cfg['block_mb'],d,run.data.get('peak_c'),
                          bool(run.data.get('busy12') or run.data.get('busy_skips') or any(x_busy(x) for x in run.data['io'])))
        if result and valid_profile(result,d,result['block'],time.time()):
            previous=run.db.execute('select data from calibration12 where disk=? and block=?',(run.disk,result['block'])).fetchone()
            if previous:
                past=_db_object1322(previous[0])
                if valid_profile(past,d,result['block'],time.time()) and result['median']<past['median']*.7:
                    run.log('Pokles mediánu přes 30 %. Ponechána původní kalibrace.','Median dropped over 30%. Keeping previous calibration.','warn')
                    return
            run.db.execute('insert or replace into calibration12 values(?,?,?)',(run.disk,result['block'],x_json(result)))
            run.data['calibration12']={k:v for k,v in result.items() if k!='key'}
    except Exception as exc:
        run.log('Kalibrace nedostupná · '+str(exc),'Calibration unavailable · '+str(exc),'warn')


def profile12(api,volume,block,device=None):
    if not getattr(api,'_opt20',{}).get('calibrate12') or not volume.get('vol_guid') or len(volume.get('phys_nums',[]))!=1:
        return None
    try:
        with closing(x_db(api)) as db:
            row=db.execute('select data from calibration12 where disk=? and block=?',(queue_volume(volume),int(block))).fetchone()
        if row:
            profile=_db_object1322(row[0])
            d=device if device is not None else device12(volume.get('real_root'))
            if not x_health(d) and valid_profile(profile,d,int(block),time.time()):
                return {k:v for k,v in profile.items() if k!='key'}
    except Exception:
        pass
    return None
