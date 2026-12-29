function switchTab(name) {
  hideDriveTip();
  if(state.uiMode!=='ez'){
    leave15();
    mark15(name==='heatmap'?4:name==='history'?6:state.applyMode?3:2);
  }
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === name));
  document.querySelectorAll(".tab-body").forEach(t => t.classList.toggle("active", t.id === "tab-" + name));
  if (name === "graph") {
    requestAnimationFrame(drawGraph);
  } else if (name === "heatmap") {
    loadHeatmapTab();
  } else if (name === "queue") {
    loadQueueTab();
  } else if (name === "history") {
    loadHistory();
  }
}

function setLogFilter(f) {
  state.logFilter = f;
  document.querySelectorAll(".filter-pills .pill").forEach(p => p.classList.toggle("active", p.dataset.filter === f));
  rebuildConsole();
}

function logMatchesFilter(lvl) {
  if (state.uiMode==="ez" || state.logFilter === "all") return true;
  if (state.logFilter === "ok") return lvl === "ok" || lvl === "move";
  if (state.logFilter === "warn") return lvl === "warn" || lvl === "cold";
  if (state.logFilter === "err") return lvl === "err";
  return true;
}

function appendLogs(entries) {
  if (!entries || !entries.length) return;
  const box = $("consoleBox");
  const frag = document.createDocumentFragment();
  for (const e of entries) {
    state.logs.push(e);
    if (logMatchesFilter(e.l)) {
      const safeLvl = ["header","ok","move","cold","jitter","warn","err","info"].includes(e.l) ? e.l : "info";
      const div = document.createElement("div");
      div.className = "log-line log-" + safeLvl;
      div.textContent = String(e.t ?? "").replace(/\n$/, "");
      frag.appendChild(div);
    }
  }
  if (state.logs.length > 5500) {
    state.logs.splice(0, state.logs.length - 4500);
    if ($("tab-console").classList.contains("active")) rebuildConsole();
    return;
  }
  box.appendChild(frag);
  while (box.childNodes.length > 5000) box.removeChild(box.firstChild);
  if ($("chkAutoScroll").checked) box.scrollTop = box.scrollHeight;
}

function rebuildConsole() {
  const box = $("consoleBox");
  box.innerHTML = "";
  const frag = document.createDocumentFragment();
  for (const e of state.logs) {
    if (logMatchesFilter(e.l)) {
      const safeLvl = ["header","ok","move","cold","jitter","warn","err","info"].includes(e.l) ? e.l : "info";
      const div = document.createElement("div");
      div.className = "log-line log-" + safeLvl;
      div.textContent = String(e.t ?? "").replace(/\n$/, "");
      frag.appendChild(div);
    }
  }
  box.appendChild(frag);
  if ($("chkAutoScroll").checked) box.scrollTop = box.scrollHeight;
}

function clearConsole() {
  state.logs = [];
  $("consoleBox").innerHTML = "";
}

async function copyConsole() {
  const txt = state.logs.map(e => e.t).join("");
  if (!txt.trim()) { showToast(t("toastCopyEmpty"), "ok"); return; }
  const ok = await copyTextSafe(txt);
  showToast(ok ? t("toastCopied") : t("toastCopyErr"), ok ? "ok" : "err");
}

function updateStatsUI(st) {
  if (!st) return;
  state.lastStats = st;
  if(state.uiMode==='ez')updateEzSummary();
  const gib = b => (b / (1024 ** 3)).toFixed(2) + " GiB";
  const loc = numLoc();
  $("kpiScanned").textContent = st.scanned_files.toLocaleString(loc);
  $("kpiScannedBytes").textContent = gib(st.scanned_bytes);
  $("kpiCold").textContent = st.cold_files.toLocaleString(loc);
  $("kpiColdBytes").textContent = gib(st.cold_bytes);
  $("kpiRefreshed").textContent = st.refreshed_files.toLocaleString(loc);
  $("kpiRefreshedSub").textContent = `${gib(st.refreshed_bytes)} · Move ${st.moved_files}`;
  $("kpiJitter").textContent = st.jitter_files.toLocaleString(loc);
  $("kpiJitterBytes").textContent = gib(st.jitter_bytes);
  const skipped = (st.cloud_skipped||0) + (st.immovable_skipped || 0) + (st.tbw_skipped || 0) + (st.tbw_oversized_skipped || 0) + (st.cloud_apply_skipped || 0) + (st.modified_skipped || 0) + (st.skipped_missing || 0) + (st.skipped_avg_only || 0);
  $("kpiSkipped").textContent = skipped.toLocaleString(loc);
  const rest=skipped-(st.tbw_skipped||0)-(st.tbw_oversized_skipped||0)-(st.cloud_skipped||0)-(st.cloud_apply_skipped||0);
  $("kpiSkippedSub").title=$("kpiSkippedSub").textContent = `TBW ${(st.tbw_skipped||0)+(st.tbw_oversized_skipped||0)} · Cloud ${(st.cloud_skipped||0)+(st.cloud_apply_skipped||0)} · ${t('console.other')} ${rest}`;
  $("kpiErrors").textContent = (st.errors || 0).toLocaleString(loc);
  const errCard = $("kpiErrCard");
  errCard.classList.toggle("err", (st.errors || 0) > 0);
  $("kpiErrSub").textContent = st.moved_unverified ? t("kpiErrNoSha", { n: st.moved_unverified }) : (st.recovered_replace_warnings ? `Rec: ${st.recovered_replace_warnings}` : ((st.errors || 0) > 0 ? t("kpiErrSeeLog") : "SHA ok"));
}

function updateGraphSummary(s) {
  const f = v => (v === null || v === undefined) ? "—" : Math.round(v);
  const afterTxt = (s.after_cnt || 0) > 0 ? `${f(s.mean_after)} MB/s (${s.after_cnt}×)` : "—";
  const ptsTxt = s.total_pts > s.in_graph ? t("ptsInGraph", { tot: s.total_pts, inG: s.in_graph }) : `${s.total_pts || 0}`;
  const line = t("graphSummaryFmt", {
    minA: (s.min_avg === null || s.min_avg === undefined) ? "—" : `${f(s.min_avg)} MB/s`,
    meanA: (s.mean_avg === null || s.mean_avg === undefined) ? "—" : `${f(s.mean_avg)} MB/s`,
    maxA: (s.max_avg === null || s.max_avg === undefined) ? "—" : `${f(s.max_avg)} MB/s`,
    minP5: (s.min_p5 === null || s.min_p5 === undefined) ? "—" : `${f(s.min_p5)} MB/s`,
    after: afterTxt,
    pts: ptsTxt,
  });
  $("graphSummary").textContent = line;
  return line;
}
