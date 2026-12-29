import json
import os
import sqlite3
import threading
import time
from contextlib import closing
from ctypes import wintypes as wt
from typing import Any, Dict
from app.analytics.budget import GAME_SCOPE_KEYS
from app.core.locks import _atomic_write_json, _find_own_hwnd, apply_win11_frame_theme
from app.core.safety import METHOD_SWITCHES, X_DEFAULTS, x_db, x_disk_id, x_json, x_options
from app.core.windows import (
    DEFAULT_LANG, SUPPORTED_LANGS, THERMAL_DEFAULT_MAX_C, _tr, normalize_lang,
    resolve_volume_info, user32,
)


class PreferencesAPI:
    def reset_defaults(self):
        with self._lock:
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):
                return dict(ok=False,error=_tr(self._lang,'Probíhá úloha','Busy'))
            config=self._default_config_data()['last']
            options=dict(X_DEFAULTS,diagnostic=self._opt20['diagnostic'])
            updated=dict(self._config_data,last=config,ui_mode='advanced')
            options_path=os.path.join(self._data_dir,'sgr20.options.json')
            try:
                with closing(x_db(self)) as db:
                    db.execute('delete from plan')
                    _atomic_write_json(options_path,options)
                    try:
                        _atomic_write_json(self._config_path,updated)
                        try:db.commit()
                        except sqlite3.Error:
                            _atomic_write_json(self._config_path,self._config_data)
                            raise
                    except (OSError,sqlite3.Error):
                        _atomic_write_json(options_path,self._opt20)
                        raise
            except (OSError,sqlite3.Error) as exc:
                return dict(ok=False,error=str(exc))
            self._config_data=updated
            self._opt20=options
            self._exit_release=None
            self._ui_mode='advanced'
            return dict(ok=True,options=options,config=config)

    def lab_options(self):
        return dict(self._opt20)

    def lab_save(self,values,base):
        try:
            opt=x_options(values)
            if opt['diagnostic']:
                opt['auto']=False
                opt['auto_download']=opt['install_exit']=False
            if not opt['schedule']:opt['target']=''
            target=os.path.abspath(str(base.get('target','')).strip())
            plan=None
            if opt['schedule']:
                if base.get("full4"):
                    raise ValueError(_tr(self._lang,"V4 Full vyžaduje ruční analýzu. Pro plánování zvol selektivní Scan.",
                                         "V4 Full requires manual analysis. Choose selective Scan for scheduling."))
                if not base.get('target') or not os.path.isdir(target):raise ValueError('Target / Cíl')
                vol=resolve_volume_info(target)
                if vol.get('drive_type')!=3 or not vol.get('vol_guid'):raise ValueError('Local volume / Místní svazek')
                opt['target']=target
                plan=dict(base,target=target,apply=False,use_dry_queue=False,full_refresh=False,auto_trim=False,
                          planned_volume=x_disk_id(vol))
            with self._lock:
                if self._running or self._starting or self._closing or getattr(self,'_probing',False):raise ValueError('Busy / Probíhá úloha')
                with closing(x_db(self)) as db:
                    db.execute('delete from plan')
                    if plan:db.execute('insert into plan values(1,?,?)',(int(time.time()+opt['hours']*3600),x_json(plan)))
                    path=os.path.join(self._data_dir,'sgr20.options.json')
                    _atomic_write_json(path,opt)
                    try:db.commit()
                    except sqlite3.Error:
                        _atomic_write_json(path,self._opt20)
                        raise
                self._opt20=opt
                if opt['diagnostic']:self._exit_release=None
            return {'ok':True,'options':opt}
        except Exception as e:return {'ok':False,'error':str(e)}

    def _default_config_data(self) -> Dict[str, Any]:
        return {
            "version": 1,
            "lang": DEFAULT_LANG,
            "theme": "dark",
            "ui_mode": "advanced",
            "last": {
                "manual_profile": False,
                "target": "C:\\",
                "method": "safe",
                "threshold": "1000",
                "min_size_mb": "4",
                "max_write_gb": "120",
                "block_mb": "16",
                "include_system": True,
                "full_refresh": False,
                "avg_only": False,
                "verify_move_sha": True,
                "anti_jitter": True,
                "skip_onedrive": True,
                "ignore_log": False,
                "auto_trim": False,
                "thermal_guard": True,
                "thermal_max_c": str(THERMAL_DEFAULT_MAX_C),
                "queue_order": "avg_asc",
                **METHOD_SWITCHES["safe"],
            },
            "profiles": {},
        }

    def _load_config_file(self) -> Dict[str, Any]:
        data = self._default_config_data()
        if not os.path.exists(self._config_path):
            return data
        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                if raw.get("lang") in SUPPORTED_LANGS:
                    data["lang"] = str(raw["lang"])
                if raw.get("theme") in ("dark", "light"):
                    data["theme"] = str(raw["theme"])
                if raw.get("ui_mode") in ("ez", "advanced"):
                    data["ui_mode"] = str(raw["ui_mode"])
                data["setup111"] = raw.get("setup111") is True
                if isinstance(raw.get("layout11"), dict):
                    data["layout11"] = raw["layout11"]
                if isinstance(raw.get("last"), dict):
                    data["last"].update(METHOD_SWITCHES.get(raw["last"].get("method"), {}))
                    data["last"].update(raw["last"])
                if isinstance(raw.get("profiles"), dict):
                    data["profiles"] = {
                        str(k): dict(v) for k, v in raw["profiles"].items() if isinstance(v, dict)
                    }
        except (OSError, ValueError, TypeError):
            pass
        return data

    def _commit_config1322(self,**changes):
        previous=self._config_data
        self._config_data=dict(previous,**changes)
        try:self._save_config_file_locked()
        except BaseException:
            self._config_data=previous
            raise

    def _save_config_file_locked(self) -> None:
        _atomic_write_json(self._config_path, self._config_data)

    def set_language(self, lang: str) -> Dict[str, Any]:
        norm = normalize_lang(lang)
        old_title = self._win_title
        with self._lock:
            self._commit_config1322(lang=norm)
            self._lang = norm


            if not self._running and self._status in ("Připraveno.", "Ready."):
                self._status = _tr(norm, "Připraveno.", "Ready.")
            new_title = self._compute_window_title()
            self._win_title = new_title
        if self._window is not None:
            try:
                if hasattr(self._window, "set_title"):
                    self._window.set_title(new_title)
            except Exception:
                pass
        if user32 is not None and old_title and old_title != new_title:
            try:
                hwnd = _find_own_hwnd(old_title)
                if hwnd:
                    user32.SetWindowTextW(wt.HWND(hwnd), new_title)
            except Exception:
                pass
        return {"ok": True, "lang": norm, "title": new_title}

    def save_config(self, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(raw_cfg, dict):
            return {"ok": False}
        allowed = (
            *GAME_SCOPE_KEYS, "target", "method", "manual_profile", "threshold", "min_size_mb", "max_write_gb", "block_mb",
            "include_system", "full_refresh", "avg_only", "verify_move_sha",
            "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
            "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
        )
        with self._lock:
            previous=dict(self._config_data.get("last",{}))
            last = self._config_data.setdefault("last", {})
            for k in allowed:
                if k in raw_cfg:
                    last[k] = raw_cfg[k]
            try:self._save_config_file_locked()
            except OSError as exc:
                self._config_data['last']=previous
                return dict(ok=False,error=str(exc))
        return {"ok": True}

    def save_custom_profile(self, name: str, raw_cfg: Dict[str, Any]) -> Dict[str, Any]:
        clean_name = str(name or "").strip()[:36]
        if not clean_name or clean_name in ("__proto__", "constructor", "prototype", "toString", "valueOf"):
            return {"ok": False, "error": _tr(self._lang, "Zadej platný název profilu.", "Enter a valid profile name.")}
        keys = (
            *GAME_SCOPE_KEYS, "target", "method", "threshold", "min_size_mb", "max_write_gb", "block_mb",
            "include_system", "full_refresh", "avg_only", "verify_move_sha",
            "anti_jitter", "skip_onedrive", "ignore_log", "auto_trim",
            "thermal_guard", "thermal_max_c", "queue_order", "smart_guard", "system_exclusions", "excluded_groups", "hybrid_fallback", "retry_locked", "prefer_contiguous", "verify_clusters",
        )
        if not isinstance(raw_cfg, dict):
            return {"ok": False, "error": _tr(self._lang, "Neplatná konfigurace profilu.", "Invalid profile configuration.")}
        prof = {k: raw_cfg.get(k) for k in keys if k in raw_cfg}
        with self._lock:
            profs = dict(self._config_data.get("profiles", {}))
            if clean_name not in profs and len(profs)>=100:
                return dict(ok=False,error=_tr(self._lang,'Limit je 100 profilů.','Limit of 100 profiles.'))
            profs[clean_name] = prof
            try:
                json.dumps(prof,allow_nan=False)
                self._commit_config1322(profiles=profs)
            except (OSError,TypeError,ValueError,RecursionError) as exc:
                return dict(ok=False,error=str(exc))
            out_profs = {k: dict(v) for k, v in profs.items()}
        return {"ok": True, "profiles": out_profs, "name": clean_name}

    def delete_custom_profile(self, name: str) -> Dict[str, Any]:
        clean_name = str(name or "").strip()[:36]
        with self._lock:
            profs = dict(self._config_data.get("profiles", {}))
            if clean_name in profs:
                del profs[clean_name]
                try:self._commit_config1322(profiles=profs)
                except (OSError,ValueError,TypeError) as exc:return dict(ok=False,error=str(exc))
            out_profs = {k: dict(v) for k, v in profs.items()}
        return {"ok": True, "profiles": out_profs}

    def save_layout(self, expanded):
        allowed = ("measure", "refresh", "protect", "exclude", "extra", "groups")
        if not isinstance(expanded, list):
            return False
        with self._lock:
            self._commit_config1322(layout11={"open":[k for k in allowed if k in expanded]})

        return True

    def set_ui_mode(self, mode: str) -> Dict[str, Any]:
        m = "ez" if str(mode or "").strip().lower() == "ez" else "advanced"
        with self._lock:
            self._commit_config1322(ui_mode=m)
            self._ui_mode = m


        return {"ok": True, "ui_mode": m}

    def set_theme(self, theme: str) -> Dict[str, Any]:
        t = "light" if theme == "light" else "dark"
        with self._lock:
            self._commit_config1322(theme=t)
            self._theme = t


        threading.Thread(
            target=apply_win11_frame_theme, args=(self._win_title, t, False), daemon=True
        ).start()
        return {"ok": True, "theme": t}
