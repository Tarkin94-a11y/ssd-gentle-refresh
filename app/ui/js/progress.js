async function scanAllAvailable(){
 if(state.starting)return;
 state.starting=true;
 try{return await scanAllAvailableReserved()}finally{state.starting=false}
}
async function scanAllAvailableReserved(){
  const threshold=Number($('thresholdInput').value.replace(',','.')),block=Number($('blockMbInput').value),
        thermal=$('chkThermal').checked?Number($('thermalMaxInput').value.replace(',','.')):70;
  if(!Number.isFinite(threshold)||threshold<=0||threshold>=1e6||!Number.isInteger(block)||block<1||block>256||
     !Number.isInteger(thermal)||thermal<45||thermal>95)return showToast(t('progress.check_threshold_block_temperature'),'err');
  if(state.running)return;
  const root=$('targetInput').value.trim();
  if(!root)return showToast(t('progress.choose_target'),'err');
  const msg=root+'\n\n'+t('progress.includes_system_small_files_ignores_filters_including');
  if(!await openModal($('scanAllFiles').textContent,msg,t('progress.start_reading'))||state.running)return;
  setMode(false);
  switchTab('console');
  try{
    const r=await window.pywebview.api.scan_all_files(root,threshold,block,thermal);
    if(!r.ok)showToast(r.error,'err')
  }catch(e){showToast(String(e),'err')}
}
function setMode(apply) {
  if (state.running) return;
  if (apply && xo.diagnostic) { showToast(t('progress.diagnostics_only_refresh_blocked'), 'err'); return; }
  state.applyMode = !!apply;
  if(state.uiMode!=='ez'&&[2,3].includes(current15))mark15(apply?3:2);
  $("segDry").classList.toggle("active", !state.applyMode);
  $("segApply").classList.toggle("active", state.applyMode);
  renderDryQueue(state.dryQueue);
  updateStartButton();
}

function updateP5() {
  showProfile();
  if ($("chkAvgOnly")?.checked) {
    $("p5Preview").textContent = t("p5Off");
    return;
  }
  const raw = $("thresholdInput").value.trim().replace(",", ".");
  const v = Number(raw);
  $("p5Preview").textContent = Number.isFinite(v) && v > 0 ? `P5: ${Math.round(v * 0.6)}` : t("p5Invalid");
}

function formatEta(sec) {
  if (sec === null || sec === undefined || !Number.isFinite(sec) || sec < 0) return "";
  const s = Math.round(sec);
  if (s < 60) return `~${s} s`;
  const m = Math.floor(s / 60);
  const r = s % 60;
  if (m < 60) return `~${m} min ${r} s`;
  const h = Math.floor(m / 60);
  const rm = m % 60;
  return `~${h} h ${rm} min`;
}

function updateProgressUI(prog, running, paused) {
  state.lastProgress = prog;
  const track = $("progTrack");
  const bar = $("progBar");
  const tbwTrack = $("tbwTrack");
  const tbwBar = $("tbwBar");
  const leftEl = $("progLeft");
  const rightEl = $("progRight");
  if (!track || !bar || !leftEl || !rightEl) return;

  if (!prog || prog.mode === "none") {
    track.classList.remove("indeterminate");
    bar.style.width = "0%";
    tbwTrack.classList.remove("visible");
    leftEl.textContent = running ? t("processing") : t("readyToRun");
    rightEl.textContent = "";
    return;
  }

  const gib = b => ((b || 0) / (1024 ** 3)).toFixed(2);
  const leftParts = [];
  if (prog.mode === 'all_files') {
    track.classList.toggle('indeterminate',!!running);
    bar.style.width=prog.finished&&!running?'100%':'0%';
    if(prog.finished&&!running)leftParts.push(t('progress.traversal_finished'));
    leftParts.push(t('wizard.read')+' '+gib(prog.done_bytes)+' GiB');
    if(prog.used_bytes>0)leftParts.push(t('progress.used')+' '+gib(prog.used_bytes)+' GiB');
    leftParts.push(t('progress.skipped')+' '+(prog.skipped||0)+' · '+gib(prog.skipped_bytes)+' GiB');
    if(prog.unknown)leftParts.push(t('progress.size_unknown')+' '+prog.unknown);
  } else if (prog.mode === 'file_scan' || prog.mode === 'inventory') {
    const measured=prog.mode==='file_scan';
    track.classList.toggle('indeterminate',!!running);
    bar.style.width=prog.finished&&!running?'100%':'0%';
    if(prog.finished&&!running)leftParts.push(t('progress.traversal_finished'));
    leftParts.push((measured?t('progress.measured'):t('progress.unmeasured'))+' '+gib(prog.done_bytes)+' GiB');
    if(measured && prog.used_bytes>0){
      const ratio=100*prog.done_bytes/prog.used_bytes;
      leftParts.push(t('progress.used')+' '+gib(prog.used_bytes)+' GiB');
      leftParts.push(t('wizard.ratio')+' '+ratio.toFixed(2)+' %');
      if(!running&&!prog.finished)bar.style.width=Math.min(100,ratio)+'%';
    }
    if(!running&&prog.cur_phase)leftParts.push(escapeHtml(prog.cur_phase));
  } else if (prog.mode === "exact") {
    const pctVal = (prog.pct !== null && prog.pct !== undefined) ? prog.pct : 0;
    track.classList.remove("indeterminate");
    bar.style.width = `${Math.max(0, Math.min(100, pctVal)).toFixed(1)}%`;
    leftParts.push(`<span class="prog-pct">${pctVal.toFixed(1)} %</span>`);
    leftParts.push(`${gib(prog.done_bytes)} / ${gib(prog.total_bytes)} GiB`);
    if (prog.files_total > 0) leftParts.push(`${prog.files_done} / ${prog.files_total} ${t("filesShort")}`);
  } else if (prog.mode === "approx" && prog.pct !== null && prog.pct !== undefined) {
    track.classList.remove("indeterminate");
    bar.style.width = `${Math.max(0, Math.min(100, prog.pct)).toFixed(1)}%`;
    const prefix = running || prog.pct < 100 ? "~" : "";
    leftParts.push(`<span class="prog-pct">${prefix}${prog.pct.toFixed(1)} %</span>`);
    leftParts.push(`${gib(prog.done_bytes)} / ~${gib(prog.total_bytes)} GiB`);
  } else if (prog.mode === "done") {
    track.classList.remove("indeterminate");
    const pctVal = (prog.pct !== null && prog.pct !== undefined) ? prog.pct : 100;
    bar.style.width = `${Math.max(0, Math.min(100, pctVal)).toFixed(1)}%`;
    if (pctVal >= 100) leftParts.push(`<span class="prog-pct">100.0 %</span>`);
    leftParts.push(t("doneGib", { g: gib(prog.done_bytes) }));
  } else if (running) {
    track.classList.add("indeterminate");
    leftParts.push(t("processedGib", { g: gib(prog.done_bytes) }));
  } else {
    track.classList.remove("indeterminate");
    bar.style.width = "0%";
    leftParts.push(t("readyToRun"));
  }

  if (running && prog.cur_file_pct !== null && prog.cur_file_pct !== undefined) {
    const ph = prog.cur_phase ? `${prog.cur_phase} ` : "";
    leftParts.push(`${escapeHtml(ph)}${Math.round(prog.cur_file_pct)} %`);
  } else if (prog.cur_phase && (prog.mode === "done" || prog.pct >= 100 || running)) {
    leftParts.push(escapeHtml(prog.cur_phase));
  }
  leftEl.innerHTML = leftParts.join("  ·  ");

  const rightParts = [];
  if (running && paused) {
    rightParts.push(t("etaPaused"));
  } else if (running && prog.eta_s !== null && prog.eta_s !== undefined) {
    rightParts.push(`ETA: ${formatEta(prog.eta_s)}`);
  }
  if (prog.speed_mb_s !== null && prog.speed_mb_s !== undefined && prog.speed_mb_s > 0) {
    rightParts.push(`${Math.round(prog.speed_mb_s)} MB/s`);
  }
  if (prog.apply_mode && prog.tbw_limit_bytes > 0) {
    const tbwPct = Math.min(100, (prog.tbw_used_bytes / prog.tbw_limit_bytes) * 100);
    const cls = tbwPct >= 95 ? "hot" : (tbwPct >= 80 ? "warn" : "");
    rightParts.push(`<span class="prog-tbw ${cls}">TBW ${gib(prog.tbw_used_bytes)} / ${gib(prog.tbw_limit_bytes)} GiB (${Math.round(tbwPct)} %)</span>`);
    tbwTrack.classList.add("visible");
    tbwBar.style.width = `${tbwPct.toFixed(1)}%`;
    tbwBar.classList.toggle("hot", tbwPct >= 95);
  } else {
    tbwTrack.classList.remove("visible");
  }
  rightEl.innerHTML = rightParts.join("  |  ");
}

function applyPreset(thresh, minMb, method, incSys, full, target, verifySha) {
  if (state.running) return;
  if (target) {restoreGames();$("targetInput").value = target;}
  manualProfile=true;
  $("thresholdInput").value = String(thresh);
  $("minSizeInput").value = String(minMb);
  chooseMethod(method);
  $("chkSystem").checked = incSys;
  $("chkFull").checked = full;
  if (verifySha !== null && verifySha !== undefined) {
    $("chkVerifySha").checked = verifySha;
  }
  syncMethodLocks();
  updateP5();
  highlightActiveDrive();
  scheduleSaveConfig();
  showToast(t("toastPreset"), "ok");
}

function setControlsDisabled(disabled) {
  const ids = [
    "targetInput", "btnBrowse", "segDry", "segApply", "scanAllFiles",
    "preG5", "preG4", "preG3", "preSata", "preOS", "preFull", "methodSelect",
    "thresholdInput", "minSizeInput", "maxWriteInput", "blockMbInput",
    "chkSystem", "chkFull", "chkVerifySha", "chkAvgOnly", "chkAutoTrim", "chkJitter", "chkThermal", "thermalMaxInput", "chkOneDrive", "chkIgnoreLog",
    "chkUseDryQueue", "btnClearQueue", "btnProbeThresh", "btnSaveProfile", "customProfSelect", "btnDelProfile",
    "queueSortSelect", "btnQAll", "btnQNone", "btnQInv", "btnQRem", "btnDelHistory",
    "btnStart", "btnTrim", "gameEdit", "gameOff", "gameOnly"
  ];
  ids.forEach(id => { const el = $(id); if (el) el.disabled = disabled; });
  document.querySelectorAll("#queueBody input[type=checkbox]").forEach(cb => { cb.disabled = disabled; });
  $("btnStop").disabled = !disabled;
  $("btnPause").disabled = !disabled;
  $("ezDrive").disabled=disabled;
  $("resetDefaults").disabled=disabled;
  if (!disabled) applyDiagnosticLock();
  syncMethodLocks();
}
