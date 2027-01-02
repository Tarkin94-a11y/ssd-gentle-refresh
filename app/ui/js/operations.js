async function onStartClick(){
 if(state.starting)return;
 state.starting=true;
 try{return await onStartClickReserved()}catch(e){showToast(String(e),"err")}finally{state.starting=false}
}
async function onStartClickReserved() {
  if (state.running || queueBusy()) return;
  if (state.uiMode==='ez') {
    const volume=state.ezVolume;
    if (!volume || volume.error || volume.target!==$('targetInput').value.trim()) {
      showToast(volume?.error || t('operations.wait_target_check'),'err');
      return;
    }
    if (state.applyMode && state.dryQueue?.count && !ezQueueMatches(volume.target)) {
      showToast(t('operations.queue_target_differs_run_scan'),'err');
      return;
    }
  }
  const cfg = collectConfig();
  if(cfg.apply&&cfg.game_root&&!cfg.use_dry_queue){
    showToast(t('operations.run_game_scan_first_use_its_queue'),'err');return
  }
  if (cfg.apply && xo.diagnostic) {showToast(t('target.diagnostics_only'),'err');return;} labPolicy(cfg);
  if (cfg.apply) {
    const methodKey = {replace:'optReplace', hybrid:'optHybrid', move:'optMove', safe:'optSafe'}[cfg.method];
    const methodLabel = methodKey ? t(methodKey) : cfg.method;
    let modalTitle = t("applyTitle");
    let modalBody = "";
    let btnText = t("applyBtn");
    const effTarget = (cfg.use_dry_queue && state.dryQueue?.target) ? state.dryQueue.target : cfg.target;
    if(cfg.use_dry_queue && state.uiMode!=='ez'&&!ezQueueMatches(cfg.target)){
      showToast(t('operations.queue_target_differs_run_scan'),'err');return
    }
    if(cfg.use_dry_queue){
      const q=state.dryQueue;
      if((q.include_system!=null&&q.include_system!==cfg.include_system) ||
          (q.min_size_mb!=null&&Number(String(cfg.min_size_mb).replace(',','.'))!==Number(q.min_size_mb))){
        showToast(t('operations.scope_changed_scan_again_restore_settings')+
          " · "+q.min_size_mb+" MiB · "+t('wizard.system_folders')+" "+t(q.include_system?'yes':'no'),"err");
        return;
      }
    }
    if(!await prepare113(cfg,effTarget))return;
    const normEff = normDriveVal(effTarget);
    const drvInfo = (state.lastDrives || []).find(d => d.drive && normEff.startsWith(String(d.drive).toUpperCase()));
    const devWarns = [];
    if (drvInfo && drvInfo.media_type === "HDD") devWarns.push(t("hddWarn", { d: drvInfo.drive }));
    if (drvInfo && drvInfo.bus_type === "USB") devWarns.push(t("usbWarn", { d: drvInfo.drive }));
    if (drvInfo && drvInfo.fs_type && drvInfo.fs_type.toUpperCase() !== "NTFS") {
      devWarns.push(t('operations.filesystem_note_drive_uses_fs_ntfs_move',{drive:drvInfo.drive,fs:drvInfo.fs_type}));
    }
    if (drvInfo) {
      const hPct = (drvInfo.health_pct !== null && drvInfo.health_pct !== undefined)
        ? Number(drvInfo.health_pct)
        : ((drvInfo.pct_used !== null && drvInfo.pct_used !== undefined) ? Math.max(0, 100 - Number(drvInfo.pct_used)) : null);
      if (drvInfo.crit_warning && drvInfo.crit_warning !== 0) {
        devWarns.push(t("smartWarnCrit", { d: drvInfo.drive, w: "0x" + Number(drvInfo.crit_warning).toString(16).toUpperCase().padStart(2, "0") }));
      }
      if (drvInfo.media_errors && drvInfo.media_errors > 0) {
        devWarns.push(t("smartWarnErr", { d: drvInfo.drive, e: drvInfo.media_errors }));
      }
      if (drvInfo.avail_spare !== null && drvInfo.avail_spare !== undefined && drvInfo.avail_spare_thresh !== null && drvInfo.avail_spare_thresh !== undefined && Number(drvInfo.avail_spare) <= Number(drvInfo.avail_spare_thresh)) {
        devWarns.push(t("smartWarnSpare", { d: drvInfo.drive, s: drvInfo.avail_spare, t: drvInfo.avail_spare_thresh }));
      }
      if (hPct !== null && hPct < 70) {
        devWarns.push(t("smartWarnHealth", { d: drvInfo.drive, h: Math.round(hPct) }));
      }
    }
    if (drvInfo && (cfg.method === "replace" || cfg.method === "hybrid") && (drvInfo.free_gb < 10 || (drvInfo.total_gb > 0 && drvInfo.free_gb / drvInfo.total_gb < 0.05))) {
      devWarns.push(t("spaceWarn", { d: drvInfo.drive, f: drvInfo.free_gb }));
    }
    const spaceWarn = devWarns.join("\n");
    const extraLine = t("extraLineFmt", {
      th: cfg.thermal_guard ? `${t("yes")} (≥ ${cfg.thermal_max_c} °C)` : t("no"),
      at: cfg.auto_trim ? t("yes") : t("no"),
    });

    if (cfg.use_dry_queue && (state.dryQueue?.count || 0) > 0) {
      const q = state.dryQueue;
      const selCnt = q.selected_count !== undefined ? q.selected_count : q.count;
      const selBytes = q.selected_bytes !== undefined ? q.selected_bytes : q.total_bytes;
      const gib = (selBytes / (1024 ** 3)).toFixed(2);
      const warns = [];
      if(q.retry12)warns.push(t('operations.no_confirmed_improvement_last_check_consider_deselecting')+' · '+q.retry12);

      if (q.reloaded) warns.push(t('operations.queue_loaded_from_disk_check_saved_selection'));
      if (q.stopped) warns.push(t("qWarnStopped"));
      const qMethodNorm = q.safe ? "safe" : q.method;
      if (qMethodNorm && qMethodNorm !== cfg.method) warns.push(t("qWarnMethod", { a: qMethodNorm, b: cfg.method }));
      if (q.target && q.target.toLowerCase() !== cfg.target.toLowerCase()) warns.push(t("qWarnTarget", { a: q.target, b: cfg.target }));
      if (cfg.avg_only) warns.push(t("qWarnAvgOnly"));
      if (spaceWarn) warns.push(spaceWarn);
      modalTitle = t("applyQueueTitle");
      modalBody = t("qApplyBody", {
        sel: selCnt.toLocaleString(numLoc()), tot: q.count.toLocaleString(numLoc()), gib,
        tgt: q.target, method: methodLabel, order: cfg.queue_order,
        tbw: cfg.max_write_gb, blk: cfg.block_mb, extra: extraLine,
        warns: warns.length ? "\n\n" + warns.join("\n") : "",
      });
      btnText = t("applyQueueBtn");
    } else {
      const modeDesc = cfg.full_refresh
        ? t("applyModeFull")
        : (cfg.avg_only ? t("applyModeAvg", { t: cfg.threshold }) : t("applyModeSmart", { t: cfg.threshold }));
      modalBody = t("applyBody", {
        tgt: cfg.target, method: methodLabel, mode: modeDesc,
        sys: cfg.include_system ? t("yes") : t("no"),
        min: cfg.min_size_mb, tbw: cfg.max_write_gb, extra: extraLine,
        space: spaceWarn ? "\n\n" + spaceWarn : "",
      });
    }
    if(cfg.method==='hybrid' && state.lastInitInfo?.admin===false)
    modalBody += t('operations.without_administrator_rights_v2_refreshes_regular_data');
  if(cfg.method==='safe'){
    for(;;){
      let p;
      try{p=await window.pywebview.api.v4_preview(cfg)}
      catch(e){showToast(String(e),'err');return}
      if(!p?.ok){showToast(p?.error||t('toastStartErr'),'err');return}
      if(cfg.full4){
        if(!await review4(state.dryQueue,p,cfg,[spaceWarn,state.dryQueue.reloaded?t('operations.reloaded_queue_verify_selection'):''].filter(Boolean).join('\n')+'\n'))return;
        Object.assign(cfg,{version4:p.version,token4:p.token,backup4:true});break;
      }
      if(p.tasks.length){
        const decision=await new Promise(resolve=>{
          const dlg=document.createElement('dialog');
          dlg.style.cssText='max-width:480px;background:var(--surface);color:var(--text);padding:22px;border-radius:12px';
          const msg=document.createElement('p');
          msg.textContent=t('operations.possible_windows_maintenance_unknown_status_waiting_recommended')+p.tasks.join(', ');
          const actions=document.createElement('div');
          actions.className='modal-actions';actions.style.flexWrap='wrap';
          dlg.append(msg,actions);
          for(const [id,title] of [['wait',t('operations.defer')],['retry',t('operations.check_again')],['data',t('operations.data_only')]]){
            const b=document.createElement('button');b.textContent=title;b.className='btn';b.onclick=()=>{dlg.close(id);dlg.remove();resolve(id)};actions.append(b)
          }
          dlg.oncancel=()=>{dlg.remove();resolve('wait')};
          document.body.append(dlg);dlg.showModal();
        });
        if(decision==='retry')continue;
        if(decision!=='data')return;
        cfg.data_only4=true;
      }
      cfg.version4=p.version;
      modalBody='V4 System Safe · Admin ✓ · '+t('operations.local_ntfs')+' ✓ · Disk '+p.disk+'\n'+p.guid+
        '\nSMART ✓ · '+p.temp+' °C / 70 °C · SHA-256 ✓ · '+t('operations.cluster_map_exclusions')+' ✓'+
        '\n'+t('operations.completed_protected_scan')+' · '+p.age+' h'+(p.retest?t('operations.retest'):'')+
        '\n'+t('wizard.selected')+' '+p.count+' · ≤ '+p.gib.toFixed(3)+' GiB / '+p.limit+' GiB'+(p.gib>p.limit?t('operations.over_budget'):'')+
        (cfg.data_only4?'\n'+t('operations.only_data_under_users_outside_appdata'):'')+'\n\n'+modalBody;
      break;
    }
  }
  if(cfg.use_dry_queue&&state.dryQueue?.game_root){
    const q=state.dryQueue;
    modalBody+='\n\n'+t('operations.game_queue')+(q.game_archives?t('wizard.archives_only'):'')+'\n'+(q.game_roots||[q.game_root]).join('\n')
  }
  if(!cfg.full4){modalBody += await labEstimate(cfg);
    const ok = await openModal(modalTitle, modalBody, btnText, true);
    if (!ok) return;}
  }
  if(cfg.ez_defaults&&cfg.apply&&(!cfg.use_dry_queue||!wCanWrite()||cfg.queue_version!==wiz.version||state.uiMode!=='ez')){
    showToast(t('operations.plan_changed_repeat_scan'),'err');return
  }
  if(!cfg.apply){
    wiz.live='';
    if(cfg.ez_defaults&&xo.calibrate12&&window.pywebview.api.measure131){
      const scope=wScope();
      const p=await wCalibrate(cfg);if(!p)return;
      if(state.running||state.applyMode||state.uiMode!=='ez'||scope!==wScope()||state.ezVolume?.guid!==cfg.ez_guid||!xo.calibrate12)return;
      // wCalibrate also records the original profile and fallback reason.
      if(p?.ok&&p.guid===cfg.ez_guid){
        cfg.threshold=p.avg;cfg.calibrated12=false;cfg.live131=true
      }else if(p?.ok||['changed','io'].includes(p?.reason)){
        showToast(p?.error||t('operations.check_drive_retry_scan'),'err');return
      }
    }
  }
  if(cfg.ez_defaults&&!cfg.apply){
    const refScope=wScope();
    wiz.reference=null;
    try{if(api12().wizard_reference)wiz.reference=(await api12().wizard_reference(cfg.target,cfg.ez_guid,gameState()))?.size}catch{}
    if(state.running||state.applyMode||state.uiMode!=='ez'||refScope!==wScope()||state.ezVolume?.guid!==cfg.ez_guid||cfg.target!==$('targetInput').value.trim())return;
    if(!wiz.live)wiz.live=t('operations.applied_profile')+' · '+ezProfile(state.ezVolume).label
  }
  const res = await window.pywebview.api.start_job(cfg);
  if (!res.ok) {
    showToast(res.error || t("toastStartErr"), "err");
    return;
  }
  state.running = true;
  wBegan(cfg);
  if (state.uiMode==='ez') rebuildConsole();
  state.paused = false;
  clearTimeout(state.saveCfgTimer);
  state.zoom = null;
  state.dragZoom = null;
  state.renderedPts = [];
  if ($("chartTip")) $("chartTip").style.display = "none";
  state.graphVer = -1;
  state.points = [];
  setControlsDisabled(true);
  $("progTrack").classList.toggle("indeterminate", !cfg.use_dry_queue);
  if (cfg.use_dry_queue) $("progBar").style.width = "0%";
  $("btnPause").textContent = t("btnPause");
  showToast(cfg.use_dry_queue ? t("toastStartedQueue") : (cfg.apply ? t("toastStartedApply") : t("toastStartedDry")), "ok");
}

async function togglePause() {
  const res = await window.pywebview.api.toggle_pause();
  if (res.ok) {
    state.paused = res.paused;
    $("btnPause").textContent = res.paused ? t("btnResume") : t("btnPause");
  }
}

async function stopJob() {
  await window.pywebview.api.stop_job();
  $("btnStop").disabled = true;
  $("btnPause").disabled = true;jobActions15();
}

async function runTrim(){
 if(state.starting)return;
 state.starting=true;
 try{return await runTrimReserved()}finally{state.starting=false}
}
async function runTrimReserved(){try{return await runTrimReservedInner()}catch(e){failure131(e)}}
async function runTrimReservedInner() {
  if (state.running) return;
  const target = $("targetInput").value.trim();
  const res = await window.pywebview.api.run_trim(target);
  if (!res.ok) {
    showToast(res.error || t("toastTrimErr"), "err");
    return;
  }
  state.running = true;
  setControlsDisabled(true);
  $("btnPause").disabled = true;
  $("progTrack").classList.add("indeterminate");
  switchTab("console");
  showToast(t("toastTrimStarted", { d: res.drive }), "ok");
}
