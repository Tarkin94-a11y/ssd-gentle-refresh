import atexit
import os
import subprocess
import tempfile
import threading
import uuid
from typing import Any, Dict, List, Optional
from app.analytics.api import AnalyticsAPI
from app.analytics.wizard import WizardAPI
from app.core.jobs import JobAPI
from app.core.queue import QueueAPI
from app.core.selection import x_manifest
from app.core.windows import (
    DEFAULT_LANG, VERSION, _tr, enable_privileges, get_app_dir, is_admin, normalize_lang,
)
from app.core.worker import WorkerAPI
from app.diagnostics.api import DiagnosticAPI
from app.updater.api import UpdaterAPI
from app.backup.recovery import RecoveryAPI
from app.core.preferences import PreferencesAPI
from app.core.scheduler import ScheduleAPI
from app.core.progress import ProgressAPI
from app.core.lifecycle import LifecycleAPI
from app.ui.desktop import DesktopAPI
from app.diagnostics.drives import DriveAPI
from app.analytics.files import ReportFilesAPI
from app.backup.protection import ProtectionAPI
from app.core.trim import TrimAPI


class RefreshBackendAPI(
    RecoveryAPI, PreferencesAPI, ScheduleAPI, ProgressAPI, LifecycleAPI, DesktopAPI,
    DriveAPI, ReportFilesAPI, ProtectionAPI, TrimAPI, WizardAPI, DiagnosticAPI, UpdaterAPI,
    AnalyticsAPI, QueueAPI, JobAPI, WorkerAPI,
):
    """Single WebView API and owner of shared runtime state."""

    def __init__(self):
        self._window = None
        self._tray = None
        self._win_title = ""
        self._admin_mode = is_admin()
        self._privs = (
            enable_privileges(["SeBackupPrivilege", "SeManageVolumePrivilege"])
            if self._admin_mode
            else {}
        )
        base_dir = get_app_dir()
        self._portable_mode = True
        try:
            probe_p = os.path.join(base_dir, f".ssdgr_write_probe_{uuid.uuid4().hex}")
            with open(probe_p, "x", encoding="utf-8") as _pf:
                _pf.write("ok")
            os.remove(probe_p)
        except OSError:
            local_app = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
            base_dir = os.path.join(local_app, "SSDGentleRefresh")
            try:
                os.makedirs(base_dir, exist_ok=True)
            except OSError:
                base_dir = tempfile.mkdtemp(prefix="SSDGentleRefresh_")
            self._portable_mode = False
        self._data_dir = base_dir
        self._log_path = os.path.join(base_dir, "ssd_gentle_refresh_log.jsonl")
        self._queue_reloaded = False
        self._queue_error = ''
        self._queue_path = os.path.join(base_dir, "ssd_gentle_refresh_queue.json")
        self._config_path = os.path.join(base_dir, "ssd_gentle_refresh_config.json")
        self._queue_persisted = False
        self._tmp_csv_path = os.path.join(
            tempfile.gettempdir(), f"ssd_gentle_refresh_v{VERSION.split()[0]}_scan_{uuid.uuid4().hex}.csv"
        )
        self._active_disk_mutex: Optional[Any] = None
        self._active_disk_phys: Optional[int] = None
        self._lock = threading.Lock()
        self._csv_lock = threading.Lock()
        self._trim_lock = threading.Lock()
        self._active_csv_file = None
        self._active_trim_proc: Optional[subprocess.Popen] = None
        self._worker_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._closing = False

        self._running = False
        self._starting = False
        self._probing = False
        self._windows_cancel=None
        self._shutdown_done = False
        self._exit_release = self._install_plan = self._setup_plan = None
        self._checking_start = False
        self._update_stage = None
        self._status = "Připraveno."
        self._current_file = ""
        self._job_kind = ""
        self._threshold = 1000.0
        self._target_label = ""
        self._stats = self._empty_stats()
        self._pending_logs: List[Dict[str, str]] = []
        self._graph_points: List[Dict[str, Any]] = []
        self._id_to_index: Dict[int, int] = {}
        self._graph_ver = 0
        self._csv_row_count = 0
        self._stat_total_pts = 0
        self._stat_avg_cnt = 0
        self._stat_avg_sum = 0.0
        self._stat_avg_min: Optional[float] = None
        self._stat_avg_max: Optional[float] = None
        self._stat_p5_min: Optional[float] = None
        self._stat_after_cnt = 0
        self._stat_after_sum = 0.0
        self._last_dry_candidates: List[Dict[str, Any]] = []
        self._last_dry_meta: Optional[Dict[str, Any]] = None
        self._dry_queue_ver = 0
        self._pause_started_at: Optional[float] = None
        self._paused_accum_s = 0.0
        self._avg_only = False
        self._progress: Dict[str, Any] = self._empty_progress()
        self._config_data: Dict[str, Any] = self._load_config_file()
        self._lang: str = normalize_lang(self._config_data.get("lang", DEFAULT_LANG))
        self._theme: str = "light" if self._config_data.get("theme") == "light" else "dark"
        self._ui_mode: str = "ez" if self._config_data.get("ui_mode") == "ez" else "advanced"
        self._status = _tr(self._lang, "Připraveno.", "Ready.")
        self._opt20=x_manifest(self)
        self._diag_files={}
        self._diag_pair={}
        self._diag_raw={}
        self._live20={}
        self._review={}
        self._load_dry_queue_from_disk()
        atexit.register(self._cleanup_temp)
