import os
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid
from app.core.locks import _atomic_write_json
from app.core.windows import _tr
from app.updater.authenticode import check_publisher12, verify_saved_update
from app.updater.install import (
    STABLE_EXE, UPDATE_TAG, _app_binary, _binary_info, _cached_release, _discard_stage132,
    _make_links, _spawn_app, _stable_copy, _stage_update, _start_worker,
)
from app.updater.release import latest_release, release_version

class UpdaterAPI:
    def _install_allowed(self):
        if (self._running or self._starting or self._closing or getattr(self,'_probing',False)
                or self._opt20['diagnostic'] or getattr(self,'_checking_start',False)):
            raise ValueError(_tr(self._lang,'Probíhá úloha nebo je aktivní diagnostika.','Busy or diagnostics only.'))
        exe=_app_binary()
        if not self._portable_mode:
            raise PermissionError('Use a writable folder / Použij složku s právem zápisu')
        return exe

    def setup_stable(self, desktop=False, menu=False, portable=False):
        reserved=False
        try:
            with self._lock:
                if portable is True:
                    self._config_data['setup111']=True
                    self._save_config_file_locked()
                    return dict(ok=True)
                exe=self._install_allowed()
                self._starting=reserved=True
            target=_stable_copy(exe)
            _make_links(target, desktop is True, menu is True)
            with self._lock:
                self._config_data['setup111']=True
                self._save_config_file_locked()
            if target!=exe:
                with self._lock:
                    self._setup_plan=(target,_binary_info(exe))
                    self._closing=True
                try:threading.Timer(.4,self._window.destroy).start()
                except BaseException:
                    with self._lock:
                        self._setup_plan=None
                        self._closing=False
                    raise
            return dict(ok=True,path=str(target),active=target==exe)
        except Exception as exc:
            return dict(error=str(exc))
        finally:
            if reserved:
                with self._lock:self._starting=False

    def update_ready(self):
        with self._lock:
            stage=getattr(self,'_update_stage',None)
            if stage is None or not self._checking_start:return True
        tmp=stage/('ready-'+uuid.uuid4().hex)
        try:
            with tmp.open('x',encoding='ascii') as f:
                f.write(UPDATE_TAG)
                f.flush()
                os.fsync(f.fileno())
            with self._lock:
                if stage==self._update_stage and self._checking_start:
                    os.replace(tmp,stage/'ready')
                    self._checking_start=False
        finally:
            tmp.unlink(missing_ok=True)
        return True














    def install_update(self, tag, digest, restart=True, keep=True, on_exit=False):
        abandoned=None
        reserved=False
        try:
            with self._lock:
                exe=self._install_allowed()
                if exe.name.lower()!=STABLE_EXE.lower():
                    raise ValueError('Use SSDGentleRefresh.exe / Spusť SSDGentleRefresh.exe')
                if on_exit and not (self._opt20['install_exit'] and self._opt20['auto_download']
                                    and self._opt20['check_updates'] and tag!=self._opt20['skipped_release']):
                    raise ValueError('Automatic installation disabled')
                self._starting=reserved=True
            info=latest_release()
            if not info.get('newer') or info['tag']!=tag or info['sha256']!=digest:
                raise ValueError('Release changed / Vydání se změnilo')
            cached=_cached_release(info)
            check_publisher12(cached)
            with self._lock:
                if self._closing:raise ValueError('Closing')
                if on_exit:
                    self._exit_release=(info,cached)
                    return dict(ok=True,queued=True)
                _atomic_write_json(self._config_path,self._config_data)
            stage=_stage_update(exe,info,cached)
            abandoned=stage
            with self._lock:
                if self._closing:raise ValueError("Closing")
                self._exit_release=None
                self._install_plan=(exe,stage,info,restart is True,keep is True)
                self._closing=True
            # Close via the normal WebView path so worker and disk locks are released.
            try:
                threading.Timer(.4,self._window.destroy).start()
            except BaseException:
                with self._lock:
                    self._closing=False
                    self._install_plan=None
                raise
            abandoned=None
            return dict(ok=True)
        except Exception as exc:return dict(error=str(exc))
        finally:
            if abandoned is not None:
                _discard_stage132(exe,abandoned)
            if reserved:
                with self._lock:self._starting=False

    def _before_exit(self):
        with self._lock:
            if getattr(self,'_windows_cancel',None) is not None:
                self._windows_cancel.set()
                self._exit_release=None
            elif (self._starting or self._probing) and not self._closing:
                return False
            if self._running or self._probing or self._opt20['diagnostic']:
                self._exit_release=None
            self._closing=True
        completed=False
        try:
            completed=self._shutdown_graceful(timeout_s=8.0)
            return completed
        finally:
            if not completed:
                with self._lock:
                    plan=getattr(self,'_install_plan',None)
                    self._closing=False
                    self._install_plan=self._setup_plan=self._exit_release=None
                if plan and len(plan)==5:_discard_stage132(plan[0],plan[1])

    def _after_exit(self):
        if not self._shutdown_done:return
        if self._setup_plan:
            target,expected=self._setup_plan
            verify_saved_update(target,expected,verify_signer=False)
            _spawn_app(target)
        elif self._install_plan:
            try:_start_worker(*self._install_plan)
            except BaseException:
                _discard_stage132(*self._install_plan[:2])
                raise
        elif self._exit_release and not self._opt20['diagnostic']:
            info,cached=self._exit_release
            if (self._opt20['install_exit'] and self._opt20['auto_download'] and self._opt20['check_updates']
                    and self._opt20['skipped_release']!=info['tag']):
                exe=_app_binary()
                stage=_stage_update(exe,info,cached)
                try:_start_worker(exe,stage,info,False,True)
                except BaseException:
                    _discard_stage132(*(exe,stage))
                    raise



    def update_preferences(self,enabled,skip='',download=False,install=False):
        try:
            if skip:release_version(skip)
            with self._lock:
                if self._starting or self._running or self._closing or getattr(self,'_probing',False):raise ValueError('Busy')
                auto=enabled is True and download is True and not self._opt20['diagnostic']
                opt=dict(self._opt20,check_updates=enabled is True,skipped_release=skip,
                         auto_download=auto,install_exit=auto and install is True)
                _atomic_write_json(os.path.join(self._data_dir,'sgr20.options.json'),opt)
                self._opt20=opt
                if not opt['install_exit'] or skip:self._exit_release=None
                return dict(ok=True)
        except Exception as exc:return dict(error=str(exc))

    def release_info(self,download='',expected=''):
        lang=self._lang
        if download:
            with self._lock:
                if self._running or self._starting or self._closing or getattr(self,'_probing',False) or self._opt20['diagnostic']:
                    return dict(error=_tr(lang,'Probíhá úloha nebo je aktivní diagnostika.','Busy or diagnostics only.'))
                self._starting=True
        try:
            if download:
                info=latest_release()
                if not info.get('newer') or info['tag']!=download or expected!=info['sha256']:
                    raise ValueError('Release changed')
                return dict(path=str(_cached_release(info)))
            return latest_release()
        except urllib.error.HTTPError as e:
            if e.code==404:return dict(error=_tr(lang,'Veřejné vydání není dostupné. Repozitář může být soukromý.','No public release available. The repository may be private.'))
            if e.code in (403,429):return dict(error=_tr(lang,'GitHub omezil přístup. Zkus to později.','GitHub access limited. Try again later.'))
            return dict(error='GitHub HTTP '+str(e.code))
        except FileExistsError as e:
            return dict(error=_tr(lang,'Soubor již existuje. Nebyl přepsán ani ověřen. ','File exists. It was neither replaced nor verified. ')+str(e))
        except PermissionError:return dict(error=_tr(lang,'Windows odepřel přístup. Zkontroluj oprávnění a historii ochrany Windows.','Access denied. Check permissions and Windows Protection History.'))
        except FileNotFoundError:return dict(error=_tr(lang,'Soubor není dostupný. Zkontroluj historii ochrany Windows.','File unavailable. Check Windows Protection History.'))
        except (OSError,urllib.error.URLError) as e:
            return dict(error=_tr(lang,'Zkontroluj připojení, volné místo a oprávnění. ','Check network, free space and permissions. ')+str(e))
        except Exception:return dict(error=_tr(lang,'Vydání nebo SHA-256 nelze ověřit. Zopakuj kontrolu.','Cannot verify release or SHA-256. Check again.'))
        finally:
            if download:
                with self._lock:self._starting=False
