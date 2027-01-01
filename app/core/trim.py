import codecs
import os
import re
import sqlite3
import subprocess
import threading
from contextlib import closing
from typing import Any, Dict, Optional
from app.backup.windows import system32_113
from app.core.locks import acquire_physical_disk_mutexes, release_physical_disk_mutex
from app.core.safety import queue_volume, x_db, x_disk_id
from app.core.windows import (
    CREATE_NO_WINDOW, _tr, get_local_drive_letter, kernel32, resolve_volume_info,
    set_prevent_sleep,
)
from app.core.worker import _guard_worker1322
from app.core.policy import _trim_volume1322
from app.methods.v4_system import active_hold


class TrimAPI:
    def run_trim(self, target_path: str) -> Dict[str, Any]:
        if self._opt20['diagnostic']:return {'ok':False,'error':_tr(self._lang,'Jen diagnostika','Diagnostics only')}
        with self._lock:
            if self._opt20['diagnostic']:return {'ok':False,'error':'Diagnostics only'}
            if self._running or self._starting or self._closing or self._probing:
                return {"ok": False, "error": _tr(self._lang, "Jiná operace už běží.", "Another operation is already running.")}
            self._starting = True
        try:
            return self._run_trim_inner(target_path)
        finally:
            with self._lock:
                self._starting = False

    def _run_trim_inner(self, target_path: str) -> Dict[str, Any]:
        clean_t = str(target_path or "").strip()
        if re.match(r"^[A-Za-z]:$", clean_t):
            clean_t += "\\"
        vol_info = resolve_volume_info(clean_t) if clean_t else {}
        real_r_t = str(vol_info.get("real_root") or "")
        drive = get_local_drive_letter(real_r_t or clean_t) if clean_t else None
        if drive and real_r_t and os.path.normpath(real_r_t).rstrip("\\").upper() != drive.upper():
            drive = None
        if not drive or not real_r_t or vol_info.get("drive_type") == 4 or vol_info.get("final_path")=="":
            return {
                "ok": False,
                "error": _tr(self._lang, "TRIM (defrag /L) vyžaduje lokální oddíl s písmenem disku (např. C:\\, nikoli UNC cestu).", "TRIM (defrag /L) requires a local volume with a drive letter (e.g. C:\\, not a UNC path)."),
            }
        fs_t = (vol_info.get("fs_type") or "").upper()
        if fs_t != "NTFS":
            return {
                "ok": False,
                "error": _tr(self._lang, f"TRIM (defrag /L) vyžaduje souborový systém NTFS (zjištěno {fs_t}).", f"TRIM (defrag /L) requires NTFS filesystem (detected {fs_t})."),
            }
        if not self._admin_mode:
            return {
                "ok": False,
                "error": _tr(self._lang, "Příkaz defrag /L vyžaduje spuštění programu jako Správce.", "defrag /L requires running the program as Administrator."),
            }
        try:
            with closing(x_db(self)) as db:
                if getattr(self, "_integrity_storage_failed", False) or not queue_volume(vol_info) or active_hold(db,x_disk_id(vol_info)):
                    return dict(ok=False,error=_tr(self._lang,'TRIM blokován. Ověř svazek a alarmy.','TRIM blocked. Check volume and alerts.'))
        except (sqlite3.Error,OSError) as exc:return dict(ok=False,error=str(exc))
        phys_nums = vol_info.get("phys_nums") or []
        phys_num = phys_nums[0] if phys_nums else None
        h_disk_mutex, lock_ok, _busy_p = acquire_physical_disk_mutexes(phys_nums)
        if not lock_ok:
            return {
                "ok": False,
                "error": _tr(self._lang, f"Na fyzickém disku Disk {phys_num} ({drive}\\) už běží jiná instance SSD Gentle Refresh.", f"Another SSD Gentle Refresh instance is already running on physical Disk {phys_num} ({drive}\\)."),
            }
        aborted_closing = False
        trim_start_err: Optional[BaseException] = None
        with self._lock:
            if self._closing:
                aborted_closing = True
            else:
                self._running = True
                self._active_disk_mutex = h_disk_mutex
                self._active_disk_phys = phys_num
                self._job_kind = "trim"
                self._status = _tr(self._lang, f"Spouštím TRIM na jednotce {drive}...", f"Starting TRIM on volume {drive}...")
                self._current_file = f"defrag {drive} /L /U /V"
                self._progress = self._empty_progress()
                self._progress["mode"] = "indeterminate"
                self._stop_event.clear()
                self._pause_event.clear()
                try:
                    t = threading.Thread(target=self._worker_trim, args=(drive,dict(vol_info)), daemon=True)
                    self._worker_thread = t
                    t.start()
                except BaseException as e_trim:
                    trim_start_err = e_trim
                    self._worker_thread = None
                    self._running = False
                    self._job_kind = ""
                    self._current_file = ""
                    self._active_disk_mutex = None
                    self._active_disk_phys = None
                    self._status = _tr(self._lang, f"Chyba spuštění TRIM: {e_trim}", f"Failed to start TRIM: {e_trim}")
        if aborted_closing:
            release_physical_disk_mutex(h_disk_mutex)
            return {"ok": False, "error": _tr(self._lang, "Aplikace se právě ukončuje.", "Application is shutting down.")}
        if trim_start_err is not None:
            release_physical_disk_mutex(h_disk_mutex)
            set_prevent_sleep(False)
            if not isinstance(trim_start_err, Exception):
                raise trim_start_err
            return {
                "ok": False,
                "error": _tr(
                    self._lang,
                    f"Nepodařilo se spustit vlákno TRIM: {trim_start_err}",
                    f"Failed to start TRIM thread: {trim_start_err}",
                ),
            }
        return {"ok": True, "drive": drive}

    @_guard_worker1322
    def _worker_trim(self, drive: str, expected=None) -> None:
        self._emit_log("\n" + "=" * 86 + "\n", "header")
        lang = self._lang
        final_txt = ""
        rc: Optional[int] = None
        proc: Optional[subprocess.Popen] = None
        if self._stop_event.is_set() or self._closing:
            self._release_active_disk_mutex()
            with self._lock:
                self._worker_thread = None
                self._running = False
                self._job_kind = ""
                self._status = _tr(lang, "TRIM přerušen.", "TRIM cancelled.")
            return
        defrag_exe=os.path.join(system32_113(),'defrag.exe')





        self._emit_log(_tr(lang, f"Spouštím TRIM: {defrag_exe} {drive} /L /U /V\n", f"Running TRIM: {defrag_exe} {drive} /L /U /V\n"), "header")
        set_prevent_sleep(True)
        try:
            oem_cp_num = kernel32.GetOEMCP() if kernel32 is not None else 65001
            oem_cp = "utf-8" if oem_cp_num == 65001 else f"cp{oem_cp_num}"
            try:
                codecs.lookup(oem_cp)
            except LookupError:
                oem_cp = "utf-8"
            current=resolve_volume_info(drive+'\\')
            if not _trim_volume1322(current,expected or {},drive):raise ValueError('TRIM volume changed')
            with closing(x_db(self)) as db:
                if getattr(self, "_integrity_storage_failed", False) or active_hold(db,x_disk_id(current)):raise ValueError('TRIM blocked')
            proc = subprocess.Popen(
                [defrag_exe, drive, "/L", "/U", "/V"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
            )
            with self._trim_lock:
                self._active_trim_proc = proc
            if self._stop_event.is_set():
                self._terminate_active_trim()
            assert proc.stdout is not None
            for raw_line in proc.stdout:
                line = raw_line.decode(oem_cp, errors="replace")
                self._emit_log(line, "info")
            rc = proc.wait()
            if self._stop_event.is_set():
                self._emit_log(_tr(lang, f"[TRIM PŘERUŠEN] defrag na {drive} byl ukončen uživatelem.\n", f"[TRIM CANCELLED] defrag on {drive} was terminated by user.\n"), "warn")
                final_txt = _tr(lang, f"TRIM na {drive} přerušen.", f"TRIM on {drive} cancelled.")
            elif rc == 0:
                self._emit_log(_tr(lang, f"[TRIM DOKONČEN] Jednotka {drive} byla úspěšně oříznuta.\n", f"[TRIM COMPLETE] Volume {drive} trimmed successfully.\n"), "ok")
                final_txt = _tr(lang, f"TRIM na {drive} dokončen.", f"TRIM on {drive} complete.")
            else:
                self._emit_log(_tr(lang, f"[TRIM CHYBA] defrag skončil s kódem {rc}.\n", f"[TRIM ERROR] defrag exited with code {rc}.\n"), "err")
                final_txt = _tr(lang, f"TRIM na {drive} skončil s chybou ({rc}).", f"TRIM on {drive} failed ({rc}).")
        except Exception as e:
            self._emit_log(_tr(lang, f"[TRIM CHYBA] {e}\n", f"[TRIM ERROR] {e}\n"), "err")
            final_txt = _tr(lang, f"Chyba TRIM: {e}", f"TRIM error: {e}")
        finally:
            if proc is not None:
                try:
                    if proc.poll() is None:
                        proc.terminate()
                        proc.wait(timeout=2.0)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
                try:
                    if proc.stdout is not None:
                        proc.stdout.close()
                except Exception:
                    pass
            with self._trim_lock:
                self._active_trim_proc = None

            self._release_active_disk_mutex()
            with self._lock:
                self._worker_thread = None
                self._running = False
                self._job_kind = ""
                self._status = final_txt
                self._current_file = ""
                if (not self._stop_event.is_set()) and (('rc' in locals()) and rc == 0):
                    self._progress["mode"] = "done"
                    self._progress["pct"] = 100.0
                    self._progress["cur_phase"] = _tr(lang, "Dokončeno", "Done")
                else:
                    self._progress["mode"] = "done"
                    self._progress["pct"] = 0.0
                    self._progress["cur_phase"] = _tr(lang, "Přerušeno", "Stopped")
                self._progress["cur_file_pct"] = None
                self._progress["eta_s"] = None
