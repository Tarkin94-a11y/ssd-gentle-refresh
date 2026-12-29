import os
import time
from typing import Any, Dict
from app.core.locks import release_physical_disk_mutex
from app.core.windows import _tr, set_prevent_sleep


class LifecycleAPI:
    def _release_active_disk_mutex(self) -> None:
        with self._lock:
            h = self._active_disk_mutex
            self._active_disk_mutex = None
            self._active_disk_phys = None
        if h is not None:
            release_physical_disk_mutex(h)

    def _cleanup_temp(self) -> None:
        try:
            if os.path.exists(self._tmp_csv_path):
                os.remove(self._tmp_csv_path)
        except OSError:
            pass

    def _terminate_active_trim(self, force_kill: bool = False) -> None:
        with self._trim_lock:
            proc = self._active_trim_proc
        if proc is not None and proc.poll() is None:
            try:
                if force_kill:
                    proc.kill()
                else:
                    proc.terminate()
            except OSError:
                pass

    def _shutdown_graceful(self, timeout_s: float = 8.0) -> bool:
        with self._lock:
            if self._shutdown_done:
                return True
            self._closing = True
        self._stop_event.set()
        self._pause_event.clear()
        self._terminate_active_trim(force_kill=False)
        deadline = time.perf_counter() + timeout_s
        killed_trim = False
        while True:
            with self._lock:
                t = self._worker_thread
                starting_now = self._starting or self._probing
            if (t is None or not t.is_alive()) and not starting_now:
                break
            if time.perf_counter() >= deadline:
                break
            if not killed_trim and (deadline - time.perf_counter()) < (timeout_s - 3.0):
                self._terminate_active_trim(force_kill=True)
                killed_trim = True
            time.sleep(0.08)
        set_prevent_sleep(False)
        with self._lock:
            still_alive = self._worker_thread is not None and self._worker_thread.is_alive()
            still_starting = self._starting or self._probing
            can_finalize = (not still_alive) and (not still_starting)
            if can_finalize:
                self._shutdown_done = True
        if can_finalize:
            self._release_active_disk_mutex()
            self._cleanup_temp()
        return can_finalize

    def toggle_pause(self,lba_only=False, *, tray=False) -> Dict[str, Any]:
        if not self._lock.acquire(blocking=not tray):
            return dict(ok=False, busy=True)
        try:
            if self._closing or self._stop_event.is_set() or (tray and self._job_kind not in ('dry','apply','apply_queue')):
                return dict(ok=False, paused=False)
            if lba_only and self._job_kind!=(lba_only if lba_only in ("sample","benchmark") else "lba"):return dict(ok=False)
            if not self._running or self._job_kind == "trim":
                return {"ok": False, "paused": False}
            if self._pause_event.is_set():
                self._pause_event.clear()
                if self._pause_started_at is not None:
                    self._paused_accum_s += max(0.0, time.perf_counter() - self._pause_started_at)
                    self._pause_started_at = None
                self._status = _tr(self._lang, "Pokračuji v operaci...", "Resuming operation...")
                paused_now = False
            else:
                self._pause_event.set()
                self._pause_started_at = time.perf_counter()
                self._status = _tr(self._lang, "Pozastaveno uživatelem...", "Paused by user...")
                paused_now = True
            if paused_now:
                self._append_log_locked(_tr(self._lang, "[PAUZA] Operace pozastavena (stiskni Pokračovat).\n", "[PAUSED] Operation paused (click Resume).\n"), "warn")
            else:
                self._append_log_locked(_tr(self._lang, "[POKRAČOVÁNÍ] Operace obnovena.\n", "[RESUMED] Operation resumed.\n"), "info")
        finally:
            self._lock.release()
        return {"ok": True, "paused": paused_now}

    def stop_job(self,lba_only=False) -> Dict[str, Any]:
        with self._lock:
            if lba_only and self._job_kind!=(lba_only if lba_only in ("sample","benchmark") else "lba"):return dict(ok=False)
            if not self._running:
                return {"ok": False}
            if self._pause_started_at is not None:
                self._paused_accum_s += max(0.0, time.perf_counter() - self._pause_started_at)
                self._pause_started_at = None
            if self._job_kind == "trim":
                self._status = _tr(self._lang, "Zastavuji TRIM (čekám na odpověď systému)...", "Stopping TRIM (waiting for OS response)...")
            else:
                self._status = _tr(self._lang, "Zastavuji bezpečně po dokončení aktuální operace...", "Stopping safely after current operation...")
        self._stop_event.set()
        self._pause_event.clear()
        self._terminate_active_trim(force_kill=False)
        return {"ok": True}
