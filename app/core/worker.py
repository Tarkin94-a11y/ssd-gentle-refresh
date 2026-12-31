import threading
from typing import Any, Dict
from app.core.windows import worker_privileges, AlignedBuffer, MoveSafetyStop, StopRequested, _tr, set_prevent_sleep
from app.worker.progress import WorkerProgress
from app.worker.journal import WorkerJournal
from app.worker.thermal import WorkerThermal
from app.worker.startup import WorkerStartup
from app.worker.items import WorkerItems
from app.worker.queue import WorkerQueue
from app.worker.scan import WorkerScan
from app.worker.move import WorkerMove
from app.worker.apply import WorkerApply
from app.worker.completion import WorkerCompletion


def _guard_worker1322(fn):
    from functools import wraps
    @wraps(fn)
    def protected(self,*args,**kwargs):
        try:
            return fn(self,*args,**kwargs)
        except BaseException as exc:
            with self._lock:
                owner=self._worker_thread in (None,threading.current_thread())
            if owner:
                try:self._release_active_disk_mutex()
                finally:
                    with self._lock:
                        self._worker_thread=None
                        self._running=False
                        self._job_kind=self._current_file=''
                        self._status='Error / Chyba: '+str(exc)
                        self._progress['finished']=False
                        self._pause_event.clear()
            raise
        finally:
            set_prevent_sleep(False)
    return protected


class RefreshRun(
    WorkerProgress, WorkerJournal, WorkerThermal, WorkerStartup, WorkerItems, WorkerQueue,
    WorkerScan, WorkerMove, WorkerApply, WorkerCompletion,
):
    """Own mutable state for exactly one job, never on the public WebView bridge."""

    def __init__(self, api, cfg):
        self.api = api
        self.cfg = cfg
        self.current_file = None
        self.session = None

    def execute(self) -> None:
        self.prepare()
        try:
            self.start_session()
            with AlignedBuffer(self.block_size) as self.buf:
                try:
                    self.process_items()
                except MoveSafetyStop as exc:
                    self.safety_reason = _tr(self.lang,"Operace zastavena pro ochranu dat. ","Operation stopped to protect data. ")+str(exc)
                    self.stats["errors"] += 1
                    self.emit(self.safety_reason+"\n","err")
                except StopRequested:
                    self.stopped_by_user = True
                    self.emit(_tr(self.lang, "\n[ZASTAVENO UŽIVATELEM] Bezpečné ukončení (data jsou konzistentní).\n", "\n[STOPPED BY USER] Safe shutdown (data is consistent).\n"), "warn")
            self.summarize()
        except MoveSafetyStop as exc:
            self.final_msg=self.safety_reason=str(exc)
            self.emit(self.final_msg+'\n','err')
            self.launch_auto_trim_drive=None
        except Exception as e:
            self.emit(_tr(self.lang, f"\n[NEOČEKÁVANÁ CHYBA] {e}\n", f"\n[UNEXPECTED ERROR] {e}\n"), "err")
            self.final_msg = _tr(self.lang, f"Chyba: {e}", f"Error: {e}")
            self.launch_auto_trim_drive = None
        finally:
            self.buf = None
            self.current_file = None
            try:
                self.finalize()
                self.finish_trim()
            finally:
                # The session holds callbacks bound to this run, including during verification.
                self.session = None


class WorkerAPI:
    @_guard_worker1322
    def _worker_run(self, cfg: Dict[str, Any]) -> None:
        move = cfg.get('apply') is True and cfg.get('method') in ('move', 'hybrid', 'safe') and not cfg.get('move_unavailable')
        with worker_privileges(self, move) as privileges:
            run = RefreshRun(self, cfg)
            run.worker_privs = privileges
            run.execute()
