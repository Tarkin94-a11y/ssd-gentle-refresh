import json
import math
import os
import time
from typing import Any, Dict, List
from app.core.games import game_settings
from app.core.locks import _atomic_write_json, sort_dry_candidates
from app.core.paths import _path_key, display_path
from app.core.windows import _safe_finite_float, _tr

def map_identity151(d, files):
    keys = ('disk','guid','vol_serial','layout_id','total','base','length','sector')
    return (not files.get('stale15') and files.get('complete') is not False
            and d.get('fs') == files.get('fs') == 'NTFS' and d.get('guid') and d.get('layout_id')
            and all(d.get(k) is not None and type(d[k]) is type(files.get(k)) and d[k] == files[k] for k in keys))


def map_queue151(bench, files, meta, stamp):
    target = files.get('target')
    return bool(type(stamp) is int and type(bench.get('stamp')) is int and stamp == bench['stamp']
                and bench.get('status') == 'OK' and map_identity151(bench, files)
                and files.get('complete') is True and not files.get('truncated') and files.get('ranges')
                and files.get('run_id') and meta.get('scan_run_id') == files['run_id']
                and not meta.get('stopped') and isinstance(target,str) and target.strip()
                and isinstance(meta.get('target'),str) and meta['target'].strip()
                and _path_key(meta['target']) == _path_key(target))


def map_busy151(api):
    return any(getattr(api,flag,False) for flag in ('_running','_starting','_closing','_probing'))


class QueueAPI:
    def _begin_queue_edit(self):
        meta=getattr(self,'_last_dry_meta',None)
        return ([dict(c) for c in self._last_dry_candidates],dict(meta) if meta is not None else None,
                self._dry_queue_ver,getattr(self,'_queue_persisted',False),getattr(self,'_queue_reloaded',False))

    def _commit_queue_edit(self,old):
        self._editing_queue=True
        try:
            if self._save_dry_queue_locked():return True
            if not getattr(self,"_queue_error",""):self._queue_error=_tr(getattr(self,"_lang","en"),'Frontu nelze uložit.','Cannot save queue.')
        except (OSError,ValueError,TypeError) as exc:
            self._queue_error=str(exc)
        finally:self._editing_queue=False
        self._last_dry_candidates,self._last_dry_meta,self._dry_queue_ver,self._queue_persisted,self._queue_reloaded=old
        return False

    def _save_dry_queue_locked(self) -> bool:
        try:
            if not self._last_dry_candidates or not self._last_dry_meta:
                try:os.remove(self._queue_path)
                except FileNotFoundError:pass
                self._queue_persisted=False
            else:
                _atomic_write_json(self._queue_path,dict(version=2,meta=self._last_dry_meta,candidates=self._last_dry_candidates))
                self._queue_persisted=True
            self._queue_reloaded=False
            self._queue_error=''
            return True
        except (OSError,ValueError,TypeError):
            self._queue_persisted=False
            self._queue_error=_tr(self._lang,'Frontu nelze uložit. Zkontroluj oprávnění a volné místo. Zopakuj Scan.',
                                  'Could not save queue. Check permissions and free space. Repeat Scan.')
            if getattr(self,"_editing_queue",False):return False
            # Quarantine stale data if the filesystem still allows a rename.
            try:os.replace(self._queue_path,self._queue_path+'.stale')
            except FileNotFoundError:pass
            except OSError:
                self._queue_error+=_tr(self._lang,' Na disku zůstala stará fronta.',' An older queue remains on disk.')
            if self._last_dry_meta:self._last_dry_meta['stopped']=True
            return False

    def _load_dry_queue_from_disk(self) -> None:
        if not os.path.exists(self._queue_path):
            return
        try:
            with open(self._queue_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if not isinstance(raw, dict):
                raise ValueError('Invalid queue structure')
            cands_raw = raw.get("candidates")
            meta_raw = raw.get("meta")
            if not isinstance(cands_raw, list) or not isinstance(meta_raw, dict) or not cands_raw:
                raise ValueError('Invalid queue structure')
            clean_cands: List[Dict[str, Any]] = []
            for c in cands_raw:
                if not isinstance(c, dict) or not c.get("win_path") or not c.get("path"):
                    continue
                if any(type(c.get(k)) is not int or c[k]<0 for k in ('size','mtime_ns')):
                    raise ValueError('Invalid size or mtime_ns')
                if not all(isinstance(c[k],str) for k in ('path','win_path')) or _path_key(c['path'])!=_path_key(c['win_path']):
                    raise ValueError('Queue path mismatch')
                clean_cands.append({
                    "path": os.path.normpath(display_path(c["path"])),
                    "win_path": str(c["win_path"]),
                    "size": int(c.get("size", 0)),
                    "mtime_ns": int(c.get("mtime_ns", 0)),
                    "avg": _safe_finite_float(c["avg"], None) if c.get("avg") is not None else None,
                    "p5": _safe_finite_float(c["p5"], None) if c.get("p5") is not None else None,
                    "trigger": str(c.get("trigger", "")),
                    "scan_ns":c['scan_ns'] if type(c.get('scan_ns')) is int and 0<c['scan_ns']<=time.time_ns() else 0,
                    **{k:c[k] for k in ('identity','ranges','metrics') if k in c},
                    "enabled": bool(c.get("enabled", True)),
                })
            if len(clean_cands)!=len(cands_raw):raise ValueError('Invalid queue item')
            if clean_cands:
                try:
                    t_val = float(meta_raw.get("threshold", 0.0))
                    meta_raw["threshold"] = t_val if math.isfinite(t_val) else 0.0
                except (ValueError, TypeError):
                    meta_raw["threshold"] = 0.0
                self._last_dry_candidates = clean_cands
                meta_raw["count"] = len(clean_cands)
                meta_raw["total_bytes"] = sum(int(c["size"]) for c in clean_cands)
                self._last_dry_meta = meta_raw
                self._queue_persisted = True
                self._queue_reloaded = True
                self._dry_queue_ver = 1
        except (OSError,ValueError,TypeError,KeyError,OverflowError,RecursionError) as exc:
            self._queue_error=_tr(self._lang,'Frontu nelze načíst: ','Cannot read queue: ')+str(exc)
            self._emit_log(self._queue_error+'\n','warn')


    def _empty_progress(self) -> Dict[str, Any]:
        return {
            "mode": "none",
            "pct": None,
            "done_bytes": 0,
            "total_bytes": 0,
            "files_done": 0,
            "files_total": 0,
            "cur_file_pct": None,
            "cur_phase": "",
            "eta_s": None,
            "speed_mb_s": None,
            "tbw_used_bytes": 0,
            "tbw_limit_bytes": 0,
            "apply_mode": False,
            "avg_only": False,
        }

    def _dry_queue_summary_locked(self) -> Dict[str, Any]:
        if not self._last_dry_candidates or not self._last_dry_meta:
            return {
                "count": 0,
                "selected_count": 0,
                "total_bytes": 0,
                "selected_bytes": 0,
                "target": "",
                "threshold": 0.0,
                "method": "",
                "ts": "",
                "stopped": False,
                "include_system": True,
                "skip_onedrive": True,
                "safe": False,
                "persisted": False,
                "save_error": self._queue_error, "reloaded": self._queue_reloaded,
            }
        sel = [c for c in self._last_dry_candidates if c.get("enabled", True)]
        return {
            "count": len(self._last_dry_candidates),
            "selected_count": len(sel),
            "total_bytes": sum(int(c.get("size", 0)) for c in self._last_dry_candidates),
            "selected_bytes": sum(int(c.get("size", 0)) for c in sel),
            **(game_settings(self._last_dry_meta) if self._last_dry_meta.get("game_root") else {}),
            "target": str(self._last_dry_meta.get("target", "")),
            "threshold": _safe_finite_float(self._last_dry_meta.get("threshold", 0.0), 0.0),
            "method": str(self._last_dry_meta.get("method", "")),
            "ts": str(self._last_dry_meta.get("ts", "")),
            "stopped": bool(self._last_dry_meta.get("stopped", False)),
            "retry12": sum(1 for c in self._last_dry_candidates if c.get('enabled',True) and (c.get('metrics') or {}).get('retry12')),
            "min_size_mb": self._last_dry_meta.get("min_size_mb"),
            "include_system": bool(self._last_dry_meta.get("include_system", True)),
            "skip_onedrive": bool(self._last_dry_meta.get("skip_onedrive", True)),
            "full4": bool(self._last_dry_meta.get("full4")),
            "analysis4": self._last_dry_meta.get("analysis4",{}),
            "safe": bool(self._last_dry_meta.get("safe")),
            "persisted": self._queue_persisted,
            "save_error": self._queue_error, "reloaded": self._queue_reloaded,
        }

    def get_dry_queue_items(self) -> Dict[str, Any]:
        with self._lock:
            items = [
                {
                    "path": str(c.get("path", "")),
                    "size": int(c.get("size", 0)),
                    "avg": round(float(c["avg"]), 1) if c.get("avg") is not None else None,
                    "p5": round(float(c["p5"]), 1) if c.get("p5") is not None else None,
                    "trigger": str(c.get("trigger", "")),
                    "enabled": bool(c.get("enabled", True)),
                }
                for c in self._last_dry_candidates
            ]
            meta = dict(self._last_dry_meta) if self._last_dry_meta else {}
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        return {"ok": True, "items": items, "meta": meta, "dry_queue": q, "dry_queue_ver": ver}

    def update_dry_queue_selection(self, disabled_paths: List[str], sort_mode: str = "keep", expected_version=None, region=None) -> Dict[str, Any]:
        with self._lock:
            if type(expected_version) is not int or expected_version != self._dry_queue_ver:
                return dict(ok=False,error=_tr(self._lang,"Fronta se změnila. Zkontroluj výběr.","Queue changed. Review selection."),
                            dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze frontu měnit.", "Cannot modify queue while a job is running.")}
            if region is not None:
                files = self._diag_files
                meta = self._last_dry_meta or {}
                bench = getattr(self, '_bench131', {})
                if (not isinstance(region, dict) or region.get('run_id') != files.get('run_id')
                        or getattr(self,'_opt20',{}).get('diagnostic')
                        or not map_queue151(bench, files, meta, region.get('stamp'))):
                    return dict(ok=False,error=_tr(self._lang,'Mapa se změnila. Opakuj sken.','Map changed. Scan again.'))
            if not isinstance(disabled_paths, (list, tuple, set)):
                return dict(ok=False,error='Invalid selection')
            if any(not isinstance(p,str) or not p.strip() for p in disabled_paths):
                return dict(ok=False,error='Invalid path')
            old=self._begin_queue_edit()
            try:
                dis_set = {_path_key(p) for p in disabled_paths}
                edited = [dict(c, enabled=_path_key(c["path"]) not in dis_set) for c in self._last_dry_candidates]
                if sort_mode and sort_mode != "keep":
                    edited = sort_dry_candidates(edited, sort_mode)
            except Exception as exc:
                return dict(ok=False,error=str(exc),dry_queue_ver=self._dry_queue_ver)
            self._last_dry_candidates = edited
            self._dry_queue_ver += 1
            if not self._commit_queue_edit(old):
                return dict(ok=False,error=self._queue_error,dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        return {"ok": True, "dry_queue": q, "dry_queue_ver": ver}

    def remove_dry_queue_items(self, paths: List[str], expected_version=None) -> Dict[str, Any]:
        with self._lock:
            if type(expected_version) is not int or expected_version != self._dry_queue_ver:
                return dict(ok=False,error=_tr(self._lang,"Fronta se změnila. Zkontroluj výběr.","Queue changed. Review selection."),
                            dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze z fronty mazat.", "Cannot remove queue items while a job is running.")}
            if not isinstance(paths, (list, tuple, set)):
                paths = []
            rem_set = {_path_key(p) for p in paths}
            if not rem_set:
                return {"ok": True, "dry_queue": self._dry_queue_summary_locked(), "dry_queue_ver": self._dry_queue_ver}
            old=self._begin_queue_edit()
            self._last_dry_candidates = [
                c for c in self._last_dry_candidates
                if _path_key(c["path"]) not in rem_set
            ]
            if not self._last_dry_candidates:
                self._last_dry_meta = None
            elif self._last_dry_meta is not None:
                self._last_dry_meta["count"] = len(self._last_dry_candidates)
                self._last_dry_meta["total_bytes"] = sum(int(c.get("size", 0)) for c in self._last_dry_candidates)
            self._dry_queue_ver += 1
            if not self._commit_queue_edit(old):
                return dict(ok=False,error=self._queue_error,dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        return {"ok": True, "dry_queue": q, "dry_queue_ver": ver}

    def clear_dry_queue(self, expected_version=None) -> Dict[str, Any]:
        with self._lock:
            if type(expected_version) is not int or expected_version != self._dry_queue_ver:
                return dict(ok=False,error=_tr(self._lang,"Fronta se změnila. Zkontroluj výběr.","Queue changed. Review selection."),
                            dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            if self._running or self._starting or self._closing or getattr(self,'_probing',False):
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze frontu vyčistit.", "Cannot clear queue while a job is running.")}
            old=self._begin_queue_edit()
            self._last_dry_candidates = []
            self._last_dry_meta = None
            self._dry_queue_ver += 1
            if not self._commit_queue_edit(old):
                return dict(ok=False,error=self._queue_error,dry_queue=self._dry_queue_summary_locked(),dry_queue_ver=self._dry_queue_ver)
            q = self._dry_queue_summary_locked()
            ver = self._dry_queue_ver
        self._emit_log(_tr(self._lang, "[FRONTA DRY-RUN] Fronta studených souborů (i soubor na disku) byla vyčištěna.\n", "[DRY-RUN QUEUE] Cold-file queue (including disk file) cleared.\n"), "info")
        return {"ok": True, "dry_queue": q, "dry_queue_ver": ver}
