import os
import subprocess
import threading
import time
from app.backup.windows import (
    _windows_checks, checks113, info113, re113, safe113, system32_113, x_smart,
)
from app.core.safety import wear113, x_health
from app.core.windows import StopRequested, _tr, get_local_drive_letter, resolve_volume_info


class ProtectionAPI:
    def _allow_without_point113(self):
        token=os.urandom(16).hex()
        with self._lock:
            self._point_question=token
            self._point_answer=None
        deadline=time.monotonic()+300
        try:
            while not self._stop_event.wait(.2) and time.monotonic()<deadline:
                with self._lock:
                    if self._closing:return False
                    if self._point_answer is not None:return self._point_answer
            return False
        finally:
            with self._lock:self._point_question=None

    def point_decision(self,token,proceed):
        with self._lock:
            if not token or token!=getattr(self,'_point_question',None) or self._point_answer is not None:return False
            self._point_answer=proceed is True
            return True

    def protection_target(self,target):
        try:
            if not os.path.isdir(target):raise ValueError('Target')
            vol=resolve_volume_info(os.path.abspath(target))
            info=self._ez_volume_info(vol)
            letter=get_local_drive_letter(vol.get('real_root') or target)
            sample=x_smart(letter)
            return dict(info,admin=self._admin_mode,health=wear113(sample),critical=x_health(sample))
        except Exception:return dict(error='Windows / SMART')

    def cancel_windows_check(self):
        with self._lock:
            if self._windows_cancel is None:return dict(ok=False)
            self._windows_cancel.set()
            return dict(ok=True)

    def windows_check(self,mode='info',deep=False):
        if mode not in ('info','check','properties','restore'):return dict(error='Mode')
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:return dict(error='Busy')
            if mode in ('properties','restore') and self._opt20['diagnostic']:return dict(error='Diagnostics only')
            if not self._admin_mode:return dict(error=_tr(self._lang,'Spusť jako správce.','Run as administrator.'))
            self._starting=True
            if mode in ('check','info'):
                self._windows_cancel=threading.Event()
                _windows_checks.cancel=self._windows_cancel
        try:
            if mode in ('properties','restore'):
                name='SystemPropertiesProtection.exe' if mode=='properties' else 'rstrui.exe'
                root=system32_113()
                subprocess.Popen([os.path.join(root,name)],cwd=root)
                return dict(opened=True)
            out={}
            if mode=='check':
                def step(name):
                    if self._windows_cancel.is_set():raise StopRequested()
                checks113(dict(deep=deep is True),step,out)
                step('WinRE')
            else:
                meta=safe113(info113)
                if isinstance(meta,dict):out.update(meta)
                else:out['points']=None
            out['WinRE']=safe113(re113)
            return out
        except StopRequested:return dict(error=_tr(self._lang,'Kontrola přerušena.','Check cancelled.'))
        except Exception as exc:return dict(error=str(exc))
        finally:
            _windows_checks.cancel=None
            with self._lock:
                self._windows_cancel=None
                self._starting=False
