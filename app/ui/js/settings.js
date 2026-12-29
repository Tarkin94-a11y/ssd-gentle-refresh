function syncThermalRowState() {
  const chk = $("chkThermal");
  const row = chk ? chk.closest(".toggle-row") : null;
  if (row) row.classList.toggle("thermal-off", !chk.checked);
}

function scheduleSaveConfig() {
  syncThermalRowState();
  if (!state.ready || state.uiMode === "ez" || !window.pywebview?.api?.save_config) return;
  clearTimeout(state.saveCfgTimer);
  const saved=collectConfig(true);
  state.saveCfgTimer = setTimeout(async () => {
    try{const r=await api12().save_config(saved);if(r?.error)failure131(r.error)}catch(e){failure131(e)}
  }, 400);
}

function applySavedConfig(cfg) {
  if (!cfg || typeof cfg !== "object") return;
  if(cfg.target){restoreGames(cfg);$("targetInput").value=cfg.target}
  if (cfg.method && ["replace", "hybrid", "move", "safe"].includes(cfg.method)) $("methodSelect").value = cfg.method;
  const preset = methodDefaults[$("methodSelect").value];
  cfg = {...preset,...cfg};
  selectAllGroups(cfg.system_exclusions,cfg.excluded_groups);
  if (cfg.threshold !== undefined) $("thresholdInput").value = String(cfg.threshold);
  if (cfg.min_size_mb !== undefined) $("minSizeInput").value = String(cfg.min_size_mb);
  if (cfg.max_write_gb !== undefined) $("maxWriteInput").value = String(cfg.max_write_gb);
  if (cfg.block_mb !== undefined) $("blockMbInput").value = String(cfg.block_mb);
  if (cfg.include_system !== undefined) $("chkSystem").checked = !!cfg.include_system;
  if (cfg.full_refresh !== undefined) $("chkFull").checked = !!cfg.full_refresh;
  if (cfg.avg_only !== undefined) $("chkAvgOnly").checked = !!cfg.avg_only;
  if (cfg.verify_move_sha !== undefined) $("chkVerifySha").checked = !!cfg.verify_move_sha;
  if (cfg.anti_jitter !== undefined) $("chkJitter").checked = !!cfg.anti_jitter;
  if (cfg.skip_onedrive !== undefined) $("chkOneDrive").checked = !!cfg.skip_onedrive;
  if (cfg.ignore_log !== undefined) $("chkIgnoreLog").checked = !!cfg.ignore_log;
  if (cfg.auto_trim !== undefined) $("chkAutoTrim").checked = !!cfg.auto_trim;
  if (cfg.thermal_guard !== undefined) $("chkThermal").checked = !!cfg.thermal_guard;
  if (cfg.thermal_max_c !== undefined) {delete $("thermalMaxInput").dataset.manual;$("thermalMaxInput").value = String(cfg.thermal_max_c);}
  for(const [id,key] of Object.entries(methodSwitches)) $(id).checked=!!cfg[key];
  labLabel();
  if (cfg.queue_order && $("queueSortSelect")) $("queueSortSelect").value = cfg.queue_order;
  updateP5();
  highlightActiveDrive();
}

function renderCustomProfiles(profs) {
  state.customProfiles = profs || {};
  const bar = $("customProfBar");
  const sel = $("customProfSelect");
  const prevVal = sel.value;
  const names = Object.keys(state.customProfiles);
  if (!names.length) {
    bar.style.display = "none";
    sel.innerHTML = "";
    return;
  }
  bar.style.display = "flex";
  sel.innerHTML = `<option value="">${escapeHtml(t("customProfOpt"))}</option>` + names.map(n => `<option value="${escapeHtml(n)}">${escapeHtml(n)}</option>`).join("");
  if (prevVal && names.includes(prevVal)) sel.value = prevVal;
}

async function saveCurrentProfile() {
  if (state.running) return;
  const name = await openInputModal(t("saveProfTitle"), t("saveProfBody"), t("saveProfPh"));
  if (!name) return;
  let res;
  try { res = await window.pywebview.api.save_custom_profile(name, collectConfig(true)); }
  catch(e) { showToast(String(e),'err'); return; }
  if (res && res.ok) {
    renderCustomProfiles(res.profiles);
    showToast(t("toastProfSaved", { n: res.name }), "ok");
  } else if (res && res.error) showToast(res.error, "err");
}

function loadSelectedCustomProfile() {
  if (state.running) return;
  const name = $("customProfSelect").value;
  if (!name || !state.customProfiles[name]) return;
  applySavedConfig(state.customProfiles[name]);manualProfile=true;showProfile();
  scheduleSaveConfig();
  showToast(t("toastProfLoaded", { n: name }), "ok");
}

async function deleteSelectedCustomProfile() {
  if (state.running) return;
  const name = $("customProfSelect").value;
  if (!name) { showToast(t("toastProfPick"), "err"); return; }
  let res;
  try { res = await window.pywebview.api.delete_custom_profile(name); }
  catch(e) { showToast(String(e),'err'); return; }
  if (res && res.ok) {
    renderCustomProfiles(res.profiles);
    showToast(t("toastProfDeleted", { n: name }), "ok");
  } else if(res?.error)showToast(res.error,"err");
}

async function probeThreshold() {
  if (state.running) return;
  const btn = $("btnProbeThresh");
  btn.disabled = true;
  btn.textContent = "...";
  try {
    const res = await window.pywebview.api.probe_drive_threshold($("targetInput").value.trim(), $("blockMbInput").value);
    if (res && res.ok) {
      manualProfile=true;$("thresholdInput").value = String(res.suggested_mb_s);
      if(xo.auto_block&&res.block_hint)$("blockMbInput").value=String(res.block_hint);
      updateP5();
      scheduleSaveConfig();
      if (res.estimated) {
        showToast(t("toastProbeEst", { b: res.bus_type || t("drvLocal"), s: res.suggested_mb_s }), "ok");
      } else {
        showToast(t("toastProbeOk", { m: res.measured_mb_s, n: res.files_used, s: res.suggested_mb_s }), "ok");
      }
    } else showToast(res?.error || t("toastProbeErr"), "err");
  } finally {
    btn.disabled = state.running;
    btn.textContent = "Auto";
  }
}

function collectConfig(forSave = false) {
  const base = {
    target: $("targetInput").value.trim(),
    apply: state.applyMode,
    ...gameState(),
    queue_version: state.dryQueueVer,
    use_dry_queue: !!(state.applyMode && state.useDryQueue && (state.dryQueue?.count || 0) > 0),
    queue_order: $("queueSortSelect")?.value || "avg_asc",
    method: $("methodSelect").value,
    smart_guard:$("chkSmart").checked, system_exclusions:$("chkExclude").checked, hybrid_fallback:$("chkFallback").checked, retry_locked:$("chkRetryLocked").checked, prefer_contiguous:$("chkContiguous").checked, verify_clusters:$("chkMapping").checked,
    excluded_groups:exclusionInputs().filter(el=>el.checked).map(el=>el.dataset.exclusion),
    system_groups_reviewed:!!state.winVolume113?.system && state.winPath113===$('targetInput').value.trim() && state.uiMode!=='ez',
    manual_profile: manualProfile,
    threshold: $("thresholdInput").value,
    min_size_mb: $("minSizeInput").value,
    max_write_gb: $("maxWriteInput").value,
    block_mb: $("blockMbInput").value,
    include_system: $("chkSystem").checked,
    full_refresh: $("chkFull").checked,
    avg_only: $("chkAvgOnly").checked,
    verify_move_sha: $("chkVerifySha").checked,
    anti_jitter: $("chkJitter").checked,
    skip_onedrive: $("chkOneDrive").checked,
    ignore_log: $("chkIgnoreLog").checked,
    auto_trim: $("chkAutoTrim").checked,
    thermal_guard: $("chkThermal").checked,
    thermal_max_c: forSave ? ($("thermalMaxInput").dataset.manual??$("thermalMaxInput").value) : $("thermalMaxInput").value,
  };
  if (!forSave && state.uiMode === "ez") {
    base.use_dry_queue = base.apply && ezQueueMatches(base.target);
    const volume=state.ezVolume;
    const isOs=!!volume?.system;
    const qMethod=base.use_dry_queue ? (state.dryQueue.safe?'safe':state.dryQueue.method) : null;


    return {
      ...base,
      ez_defaults: true,
      ez_guid:volume?.guid,
      threshold:ezProfile(volume).threshold,
      calibrated12:!!(xo.calibrate12&&volume?.calibration?.avg),
      smart_guard:isOs || qMethod==='safe' || !!xo.selective,
      method: isOs || qMethod==="safe" ? "safe" : (qMethod || "replace"),
      min_size_mb: isOs ? "4" : "8",
      max_write_gb: String(wiz.cap),
      block_mb: "16",
      include_system: isOs,
      full_refresh: false,
      avg_only: false,
      verify_move_sha: true,
      anti_jitter: true,
      skip_onedrive: true,
      ignore_log: false,
      auto_trim: false,
      thermal_guard: true,
      thermal_max_c: "70",
    };
  }
  if(!forSave&&full4Active())Object.assign(base,{full4:true,measure4:$('measure4').checked,anti_jitter:false});
  return base;
}
