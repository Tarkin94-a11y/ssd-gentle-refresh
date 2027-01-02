function updateEzDrives() {
  const box=$('ezDrive');
  const drives=(state.lastDrives || []).map(d=>d.drive).filter(Boolean);
  if (box.dataset.keys!==JSON.stringify(drives)) {
    box.dataset.keys=JSON.stringify(drives);
    box.replaceChildren(new Option('—',''),...drives.map(path=>new Option(path,path)));
  }
  box.value=drives.find(path=>normDriveVal(path)===normDriveVal($('targetInput').value)) || '';
  box.disabled=!!state.running;
}
function ezQueueMatches(target) {
  const normalize=p=>normDriveVal(p).replace(/\\+$/,'');
  return !!state.dryQueue?.count && normalize(state.dryQueue.target)===normalize(target);
}
function scheduleEzVolume() {
  wiz.readyCheck=null;wiz.probe=null;wInvalidate();
  if(state.uiMode!=='ez')return;
  clearTimeout(state.ezTimer);
  const target=$('targetInput').value.trim();
  updateEzDrives();
  state.ezVolume=null;
  updateEzSummary();
  state.ezTimer=setTimeout(async()=>{
    try {
      const result=await window.pywebview.api.ez_volume(target);
      if (target===$('targetInput').value.trim()) {
        state.ezVolume={...result,target};
        if(wiz.step===0&&!state.running&&!wiz.busy)wReady();
        updateEzSummary();
      }
    } catch(e) {showToast(String(e),'err')}
  },220);
}
function updateEzSummary() {
  if(state.uiMode!=='ez')return;
  wPaint();
  const st=state.lastStats || {};
  $('ezStats').textContent=[
    [t('target.scanned'),st.scanned_files],
    [t('wizard.slow'),st.cold_files],
    [t('logOk'),st.refreshed_files],
    [t('logErr'),st.errors]
  ].map(([label,count])=>label+' '+(count||0).toLocaleString(numLoc())).join('   ·   ');
  const volume=state.ezVolume;
  if (!volume || volume.error) {
    $('ezMethod').textContent=volume?.error || t('target.checking_target');
    return;
  }
  const cfg=collectConfig();
  labPolicy(cfg);
  const names={safe:'v4 System Safe',move:'v3 NTFS Move',hybrid:'v2 Hybrid',replace:'v1 Replace'};
  $('ezMethod').textContent=[
    volume.system?t('target.system_volume'):t('target.data_volume'),
    names[cfg.method],ezProfile(volume).label,
    (xo.adaptive?t('target.adaptive_base'):'')+cfg.threshold+' MB/s',xo.selective?'Selective':'',
    cfg.use_dry_queue?t('target.scan_queue'):'',
    xo.diagnostic?t('target.diagnostics_only'):''
  ].filter(Boolean).join(' · ');
}
// The wizard uses the resolved volume even when the target is a folder.
async function updateEzDrives12(){
 const target=$('targetInput').value.trim();
 try{const info=await api12().ez_volume(target);if($('targetInput').value.trim()===target){state.ezVolume={...info,target};updateEzSummary()}}catch{}
}
function ezProfile(volume){
 if(xo.calibrate12&&volume?.calibration?.avg)return {threshold:volume.calibration.avg,label:t('target.calibrated')+' · P5 '+volume.calibration.p5};
 const drive=(state.lastDrives||[]).find(d=>volume?.root&&normDriveVal(d.drive)===normDriveVal(volume.root));
 const bus=drive?.bus_type;
 if(['SATA','ATA','USB'].includes(bus))return {threshold:250,label:bus};
 const gen=Number(drive?.pcie_cur_gen),width=Number(drive?.pcie_cur_width);
 const known=Number.isInteger(gen)&&gen>0;
 const lanes=[1,2,4,8,12,16,32].includes(width)?width:0;
 const fallback=t('target.fallback');
 if(!known)return {threshold:1500,label:(bus||'?')+' · '+fallback};
 // Conservative MB/s per lane. Never substitute maximum capability for a slower active link.
 const i=Math.min(gen,5),base=[0,400,800,1500,2500,3500][i];
 const threshold=lanes?Math.min(base,[0,100,200,400,800,1600][i]*lanes):base;
 const label=(bus||'PCIe')+' Gen'+gen+(lanes?' ×'+lanes:' ×? · '+fallback);
 return {threshold,label}
}
function applyUiMode(mode, notifyBackend = false) {
  const m = mode === "ez" ? "ez" : "advanced";
  if (state.proTab && m==='ez' && state.uiMode==='ez') return;
  if(m!==state.uiMode){wiz.approved=false;wiz.stamp=''}
  if(m==='ez'){
    state.proPage15={page:current15,inline:$('lab20').classList.contains('inline15')?xt:null};
    leave15();
  }
  state.uiMode = m;
  if(m==='advanced'&&state.ready&&xo.auto_profile&&!manualProfile)autoProfile();
  document.body.classList.toggle("ui-ez", m === "ez");
  if (m==='ez') {
    state.proTab=document.querySelector('.tab-btn.active')?.dataset.tab || 'graph';
    state.proFilter=state.logFilter;
    state.proScroll=$('chkAutoScroll').checked;
    $('chkAutoScroll').checked=true;
    switchTab('console');
    setLogFilter('all');
    updateEzDrives();
    updateEzSummary();
    scheduleEzVolume();
  } else if (state.proTab) {
    $('chkAutoScroll').checked=state.proScroll;
    const saved=state.proPage15;
    state.proPage15=null;
    if($('lab20').open)$('lab20').close();
    if(saved?.inline!=null)inline15(saved.inline,saved.page===labPage15);
    else if(saved?.page===0)page15(0);
    else switchTab(state.proTab);
    setLogFilter(state.proFilter || 'all');
    state.proTab=null;
  }
  if ($("modeEz")) $("modeEz").classList.toggle("active", m === "ez");
  if ($("modeAdv")) $("modeAdv").classList.toggle("active", m === "advanced");
  if(m==='ez')wPaint();
  if (notifyBackend && window.pywebview?.api?.set_ui_mode) {
    window.pywebview.api.set_ui_mode(m);
  }
}

function setUiMode(mode) {
  applyUiMode(mode, true);
}
