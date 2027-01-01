const state = {
  ready: false,
  lang: "cs",
  applyMode: false,
  useDryQueue: false,
  dryQueue: { count: 0, selected_count: 0, total_bytes: 0, selected_bytes: 0, target: "", threshold: 0, method: "", ts: "", stopped: false, persisted: false },
  dryQueueVer: -1,
  queueItems: [],
  customProfiles: {},
  compareData: null,
  lastDrives: [],
  lastInitInfo: null,
  lastStats: null,
  lastProgress: null,
  lastCsvRows: 0,
  zoom: null,
  dragZoom: null,
  saveCfgTimer: null,
  running: false,
  paused: false,
  theme: "light",
  uiMode: "advanced",
  graphVer: -1,
  points: [],
  threshold: 1000,
  avgOnly: false,
  targetLabel: "",
  summary: {},
  renderedPts: [],
  plotBox: { x0: 70, y0: 26, x1: 600, y1: 300 },
  logFilter: "all",
  logs: [],
  historyRows: [],
  historyTotal: 0,
  historyLoaded: false,
  prevJobKind: "",
  modalResolve: null,
  pollTimer: null,
  telemetryTimer: null,
};

function t(key, vars = null) {
  const dict = I18N[state.lang] || I18N.cs;
  let s = (dict[key] !== undefined ? dict[key] : I18N.cs[key]) ?? key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      s = s.replaceAll(`{${k}}`, String(v));
    }
  }
  return s;
}

function numLoc() { return state.lang === "en" ? "en-US" : "cs-CZ"; }
function $(id) { return document.getElementById(id); }

function escapeHtml(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function shortenPath(p, maxLen = 56) {
  if (!p || p.length <= maxLen) return p || "";
  return p.slice(0, 22) + "..." + p.slice(-(maxLen - 25));
}

function niceStep(maxVal, targetTicks = 6) {
  if (!Number.isFinite(maxVal) || maxVal <= 0) return 100;
  const raw = maxVal / Math.max(1, targetTicks);
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / mag;
  let nice = 10;
  if (norm <= 1) nice = 1;
  else if (norm <= 2) nice = 2;
  else if (norm <= 2.5) nice = 2.5;
  else if (norm <= 5) nice = 5;
  return nice * mag;
}

function renderAdminBadge() {
  const info = state.lastInitInfo;
  if (!info) return;
  const adm = $("adminBadge");
  if (info.admin) {
    adm.className = "badge ok";
    adm.innerHTML = `<span class="dot"></span>${escapeHtml(t("admin"))}`;
    const bkp = info.privileges?.SeBackupPrivilege ? "OK" : t("noShort");
    const vol = info.privileges?.SeManageVolumePrivilege ? "OK" : t("noShort");
    const pb = $("privBadge");
    pb.style.display = info.workerPrivileges ? "none" : "inline-flex";
    pb.className = (bkp === "OK" && vol === "OK") ? "badge ok" : "badge warn";
    pb.textContent = `${t('state.backup')} ${bkp} · ${t('state.volume')} ${vol}`;
  } else {
    adm.className = "badge warn";
    adm.innerHTML = `<span class="dot"></span>${escapeHtml(t("stdUser"))}`;
  }
}

function renderHelp() {
  const el = $("helpContent");
  if (el) el.innerHTML = t("helpHtml");
}
