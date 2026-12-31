async function pollLoop() {
  if (!state.ready) return;
  try {
    const data = await window.pywebview.api.poll_state(state.graphVer);
    if(!data?.point_question&&state.pendingPoint113&&state.modalResolve===state.pendingPoint113){
      closeModal(false)
    }
    if(data?.point_question&&state.pointAsked!==data.point_question){
      state.pointAsked=data.point_question;
      openModal(t('app.restore_point_unverified'),
        t('app.windows_did_not_confirm_new_point_check'),
        t('app.continue_without_point'),true).then(ok=>window.pywebview.api.point_decision(data.point_question,ok===true)).catch(e=>{
          state.pointAsked=null;showToast(String(e),'err')
        });state.pendingPoint113=state.modalResolve
    }
    if (data) {
      $("statusMsg").textContent = data.status || "";
      $("statusFile").textContent = data.current_file || "";
      updateStatsUI(data.stats);
      if (data.logs && data.logs.length) appendLogs(data.logs);
      if (data.summary) { state.summary = data.summary; updateGraphSummary(data.summary); }
      if (!queueWrites && data.dry_queue !== undefined) syncDryQueue(data.dry_queue, data.dry_queue_ver);
      if (data.avg_only !== undefined) state.avgOnly = !!data.avg_only;
      updateProgressUI(data.progress, data.running, data.paused);
      state.lastCsvRows = data.csv_rows || 0;
      $("tabRightInfo").textContent = state.lastCsvRows ? t("csvRowsFmt", { n: state.lastCsvRows.toLocaleString(numLoc()) }) : "";

      if (data.graph_ver !== state.graphVer && data.points) {
        state.graphVer = data.graph_ver;
        state.points = data.points;
        state.threshold = data.threshold || state.threshold;
        state.targetLabel = data.target_label || state.targetLabel;
        if ($("tab-graph").classList.contains("active")) drawGraph();
      }

      if(state.running && !data.running)showReview();
      if (state.running !== data.running) {
        state.running = data.running;
        $('bmChart')?.onjob15?.();
        state.paused = data.paused;
        setControlsDisabled(state.running);
        if (state.running && (!data.progress || ['indeterminate','inventory','file_scan','all_files'].includes(data.progress.mode))) {
          $("progTrack").classList.add("indeterminate");
        } else if (!state.running) {
          $("progTrack").classList.remove("indeterminate");
        }
        if (!state.running) {
          $("btnPause").textContent = t("btnPause");
          drawGraph();
          refreshDrives();
          if ($("tab-heatmap")?.classList.contains("active")) loadHeatmapTab();
        }
      } else if (state.running) {
        state.paused = !!data.paused;
        $("btnPause").disabled = data.job_kind === "trim";
        $("btnPause").textContent = state.paused ? t("btnResume") : t("btnPause");
        if (data.job_kind === "trim" && state.prevJobKind !== "trim") {
          switchTab("console");
        }
      }
      state.prevJobKind = data.job_kind || "";
      status15();
    }
    wPaint();
    state.pollErrCount = 0;
  } catch (_) {
    state.pollErrCount = (state.pollErrCount || 0) + 1;
  }
  const errBackoff = state.pollErrCount ? Math.min(3000, 450 * Math.pow(1.5, Math.min(state.pollErrCount, 5))) : 0;
  state.pollTimer = setTimeout(pollLoop, errBackoff || (state.running ? 160 : 450));
}

async function initApp() {
  if (state.ready) return;
  state.ready = true;holiday13Init();initSky131();wPaint();
  try {
    const savedTheme = localStorage.getItem("ssd_gr_theme");
    applyTheme(savedTheme === "light" ? "light" : "dark", false);
  } catch (_) {
    applyTheme("dark", false);
  }
  try {
    const savedLang = localStorage.getItem("ssd_gr_lang");
    if (savedLang === "en" || savedLang === "cs") state.lang = savedLang;
  } catch (_) {}

  let info = null;
  try {
    info = await window.pywebview.api.get_init_info();
  } catch (e) {
    showToast((t('app.init_error')) + e, "err");
    info = { version: "15.0.4", drives: [], dry_queue: {}, dry_queue_ver: 0, last_config: {}, custom_profiles: {} };
  }
  state.lastInitInfo = info;
  restore11(info.layout11);
  if (info.lang === "en" || info.lang === "cs") state.lang = info.lang;
  if (info.theme === "light" || info.theme === "dark") applyTheme(info.theme, false);
  applyUiMode(info.ui_mode === "ez" ? "ez" : "advanced", false);
  $("verLabel").textContent = "v" + info.version;
  window.pywebview.api.set_theme(state.theme);
  state.lastDrives = info.drives || [];
  manualProfile=info.last_config?.manual_profile===true;
  applySavedConfig(info.last_config);
  state.customProfiles = info.custom_profiles || {};
  applyStaticI18n();
  syncDryQueue(info.dry_queue, info.dry_queue_ver);
  if (info.drives && info.drives.length && !$("targetInput").value.trim()) {
    $("targetInput").value = info.drives[0].drive;
  }
  highlightActiveDrive();
  setupHints();
  setupHover();
  window.addEventListener("resize", () => { hideDriveTip(); if ($("tab-graph").classList.contains("active")) drawGraph(); });
  window.addEventListener("blur", hideDriveTip);
  $("drivesStrip").addEventListener("scroll", hideDriveTip, { passive: true });
  $("targetInput").addEventListener("input", () => { highlightActiveDrive(); scheduleSaveConfig(); });
  ["minSizeInput", "maxWriteInput", "blockMbInput", "methodSelect", "chkSystem", "chkFull", "chkVerifySha", "chkOneDrive", "chkIgnoreLog"].forEach(id => {
    const el = $(id);
    if (el) el.addEventListener("change", scheduleSaveConfig);
  });
  $("methodSelect").addEventListener("change", () => chooseMethod($("methodSelect").value));
  document.querySelectorAll('input[name="xAxis"]').forEach(r => r.addEventListener("change", resetGraphZoom));
  updateP5();
  drawGraph();
  if(info.update_check){
    await window.pywebview.api.update_ready();
  }
  await labInit();
  if(info.offer_setup&&!document.querySelector('dialog[open]'))firstSetup111();
  highlightActiveDrive();
  if(info.last_config?.manual_profile===true){
    applySavedConfig(info.last_config);manualProfile=true;autoKey='';autoProfile(false);showProfile();calibratedHint12()
  }else autoProfile(true);
  for(const id of ['thresholdInput','minSizeInput'])$(id).addEventListener('input',()=>{manualProfile=true;showProfile()});
  $('targetInput').addEventListener('change',()=>{manualProfile=false;autoProfile(true)});
  $('blockMbInput').addEventListener('change',calibratedHint12);
  if(state.uiMode!=="ez"&&!state.running&&!$("lab20").open)page15(0);
  pollLoop();
  state.telemetryTimer = setInterval(refreshDrives, 6000);
}
