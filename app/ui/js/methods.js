let xo={},xr='',xc=-1,xq='',xt=0,xgen=0,hmGen=0;
const methodSwitches = {
  chkSystem: 'include_system', chkFull: 'full_refresh', chkVerifySha: 'verify_move_sha',
  chkAvgOnly: 'avg_only', chkAutoTrim: 'auto_trim', chkJitter: 'anti_jitter',
  chkThermal: 'thermal_guard', chkOneDrive: 'skip_onedrive', chkIgnoreLog: 'ignore_log',
  chkSmart: 'smart_guard', chkExclude: 'system_exclusions', chkFallback: 'hybrid_fallback', chkRetryLocked: 'retry_locked', chkContiguous:'prefer_contiguous', chkMapping:'verify_clusters'
};
const methodDefaults = {
  "replace": {
    "include_system": false,
    "full_refresh": false,
    "verify_move_sha": false,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": false,
    "retry_locked": false,
    "prefer_contiguous": false,
    "verify_clusters": false
  },
  "hybrid": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": true,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  },
  "move": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": false,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  },
  "safe": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": true,
    "system_exclusions": true,
    "hybrid_fallback": false,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  }
};

function exclusionInputs() {
  return [...document.querySelectorAll('[data-exclusion]')];
}
function syncGroupCount() {
  const inputs = exclusionInputs();
  const count = inputs.filter(input=>input.checked).length;
  $('chkExclude').checked = count === inputs.length;
  $('chkExclude').indeterminate = count > 0 && count < inputs.length;
  $('groupCount').textContent = count + ' / ' + inputs.length;
}
function selectAllGroups(all, selected=[]) {
  for (const input of exclusionInputs()) {
    input.checked = mandatoryGroup(input) || all || (Array.isArray(selected) && selected.includes(input.dataset.exclusion));
  }
  syncGroupCount();
}
function mandatoryGroup(input){
  return !!state.winVolume113?.system && ['registry','updates'].includes(input.dataset.exclusion);
}
function setProtectionVolume(v){
  const wasSystem=!!state.winVolume113?.system;
  state.winVolume113=v;
  if(v?.system&&!wasSystem){
    state.dataGroups=exclusionInputs().filter(el=>el.checked).map(el=>el.dataset.exclusion);
    selectAllGroups(true);
  }else if(!v?.system&&wasSystem){
    selectAllGroups(false,state.dataGroups);
  }
  syncMethodLocks();
}
function syncMethodLocks() {
  const method = effective11();
  const safe = method === 'safe';
  const selective = !!xo.selective;
  const forced = safe ? methodDefaults.safe : selective ?
    {verify_move_sha:true,anti_jitter:true,thermal_guard:true,smart_guard:true,
     skip_onedrive:true,full_refresh:false,auto_trim:!!xo.auto,hybrid_fallback:false,retry_locked:false,verify_clusters:true,prefer_contiguous:true} : {};
  for (const [id,key] of Object.entries(methodSwitches)) {
    const input = $(id);
    const fixed = Object.hasOwn(forced,key);
    if (fixed) input.checked = forced[key];
    input.disabled = state.running || fixed || (id==='chkAutoTrim' && xo.diagnostic)
      || ((id==='chkFallback' && method!=='hybrid') || (['chkRetryLocked','chkContiguous','chkMapping'].includes(id) && method==='replace'));
    if ((id==='chkFallback' && method!=='hybrid') || (['chkRetryLocked','chkContiguous','chkMapping'].includes(id) && method==='replace')) input.checked=false;
  }
  for (const input of exclusionInputs()) {
    input.disabled = safe || state.running || mandatoryGroup(input);
    if (safe || mandatoryGroup(input)) input.checked=true;
  }
  syncGroupCount();
  const temp=$('thermalMaxInput');
  if(safe){
    if(temp.dataset.manual==null||temp.value!=='70')temp.dataset.manual=temp.value;
    temp.value='70'
  }else if(temp.dataset.manual!=null){
    temp.value=temp.dataset.manual;delete temp.dataset.manual
  }
  $('thermalMaxInput').disabled = state.running || safe;
  $('chkUseDryQueue').disabled = state.running || safe || selective;
  if ((safe || selective) && state.dryQueue?.count) {
    state.useDryQueue = true;
    renderDryQueue(state.dryQueue);
  }
  for(const button of document.querySelectorAll('[data-method-choice]')) {
    button.setAttribute('aria-pressed',String(button.dataset.methodChoice===effective11()));
    button.disabled=state.running;
  }
  $('methodNotice').textContent = safe
    ? t('methods.v4_fixed_safeguards_70_c_refresh_requires')
    : selective ? t('methods.ssd_lab_selective_forces_move_safeguards')
    : state.winVolume113?.system ? t('methods.windows_registry_updates_protected_boot_efi_skipped')
    : t('methods.custom_settings_apply_until_you_select_method');
  syncThermalRowState();
  options11();
  updateP5();
}
function chooseMethod(method) {
  if (state.running) return;
  $('methodSelect').value = method;
  for (const [id,key] of Object.entries(methodSwitches)) $(id).checked = methodDefaults[method][key];
  selectAllGroups(!!state.winVolume113?.system || methodDefaults[method].system_exclusions);
  $('customProfSelect').value='';
  labLabel();
  scheduleSaveConfig();
}
async function resetDefaults() {
  if (state.running) return;
  const title=t('methods.reset_defaults');
  const message=t('methods.reset_refresh_ssd_lab_settings_disable_active');
  if (!await openModal(title,message,t('methods.reset'),false) || state.running) return;
  clearTimeout(state.saveCfgTimer);
  try {
    const result=await window.pywebview.api.reset_defaults();
    if (!result.ok) throw Error(result.error);
    manualProfile=false;autoKey='';applied12='';wiz.cap=120;wReset();
    state.wp113=null;$('slow4').checked=true;
    xo=result.options;
    const redrawLab=state.uiMode==="advanced"&&$('lab20').classList.contains("inline15");
    restoreGames();applyUiMode("advanced");
    setMode(false);
    $('customProfSelect').value='';
    applySavedConfig(result.config);
    labLabel();syncMethodLocks();calibratedHint12();
    if(redrawLab)await xrender(xt);
    showToast(title,'ok');
  } catch(error) { showToast(String(error),'err'); }
}
