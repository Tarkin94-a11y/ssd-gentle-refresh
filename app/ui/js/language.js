function applyStaticI18n() {
  for(const [selector,caption] of [['.ui-mode-switch',t('language.mode')],['.lang-switch:not(.ui-mode-switch)',t('language.language')],['#ezDrive',t('language.drive')],['#lab20 button[aria-label]',t('wizard.close')]]){
    document.querySelector(selector)?.setAttribute('aria-label',caption)
  }
  if(state.ready)fireworks131();
  $('holiday13').title=t('language.christmas_theme_lights_fireworks');
  $('holiday13').setAttribute('aria-label',$('holiday13').title);
  $('scanAllFiles').textContent=t('language.scan_all_files_read_only');
  $('scanAllFiles').title=t('language.includes_windows_small_files_always_limited_70');
  $('updateNow11').textContent=t('language.updates');
  $('updateNow11').title=t('language.check_github_updates');
  labLabel();
  document.documentElement.lang = state.lang;
  $("langCs").classList.toggle("active", state.lang === "cs");
  $("langEn").classList.toggle("active", state.lang === "en");
  if ($("modeEz")) $("modeEz").classList.toggle("active", state.uiMode === "ez");
  if ($("modeAdv")) $("modeAdv").classList.toggle("active", state.uiMode === "advanced");

  document.querySelectorAll("[data-i18n]").forEach(el => {
    const k = el.getAttribute("data-i18n");
    if (k) el.textContent = t(k);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    const k = el.getAttribute("data-i18n-placeholder");
    if (k) el.placeholder = t(k);
  });
  document.querySelectorAll("[data-i18n-title]").forEach(el => {
    const k = el.getAttribute("data-i18n-title");
    if (k) el.title = t(k);
    if(el.id==='btnTray')el.setAttribute('aria-label',el.title);
  });
  document.querySelectorAll("[data-i18n-hint]").forEach(el => {
    const k = el.getAttribute("data-i18n-hint");
    if (k) el.setAttribute("data-hint", t(k));
  });

  if ($("hintBox")) $("hintBox").textContent = t("defaultHint");
  renderAdminBadge();
  renderHelp();
  renderDrives(state.lastDrives);
  renderCustomProfiles(state.customProfiles);
  renderDryQueue(state.dryQueue);
  renderQueueTable();
  updateStartButton();
  updateP5();
  if (state.paused) $("btnPause").textContent = t("btnResume");
  else $("btnPause").textContent = t("btnPause");
  const sm = $("statusMsg").textContent;
  for (const key of ["readyDot", "language.done", "language.run_stopped_by_user", "language.stopped", "language.paused_by_user"]) {
    if (Object.values(I18N).some(dict=>dict[key]===sm)) { $('statusMsg').textContent=t(key); break; }
  }
  updateStatsUI(state.lastStats);
  updateProgressUI(state.lastProgress, state.running, state.paused);
  updateGraphSummary(state.summary || {});
  renderCompareSummary();
  $("tabRightInfo").textContent = state.lastCsvRows ? t("csvRowsFmt", { n: state.lastCsvRows.toLocaleString(numLoc()) }) : "";
  if (state.historyLoaded) $("histCount").textContent = t("histCountFmt", { shown: state.historyRows.length, tot: state.historyTotal || 0 });
  drawGraph();
  if ($("tab-heatmap")?.classList.contains("active")) loadHeatmapTab();
  labels15();
  if ($("lab20")?.open) xrender(xt);
}

async function setLanguage(lang, notifyBackend = true) {
  state.lang = lang === "en" ? "en" : "cs";
  try { localStorage.setItem("ssd_gr_lang", state.lang); } catch (_) {}
  applyStaticI18n();
  if (notifyBackend && state.ready && window.pywebview?.api?.set_language) {
    const res = await window.pywebview.api.set_language(state.lang);
    if (res && res.title) document.title = res.title;
    showToast(t("toastLang"), "ok");
  }
}
