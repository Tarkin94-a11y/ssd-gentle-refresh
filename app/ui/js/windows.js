function defaults113(){return {before:true,after:true,deep:false,point:false,winre:true}}
function choices113(node,p,admin){
 const checks=[
 ['before',t('windows.sfc_dism_before')],
 ['after',t('windows.sfc_dism_afterwards')],
 ['deep',t('windows.depth_dism_scanhealth')],
 ['winre',t('windows.check_windows_re')],
 ['point',t('windows.create_restore_point_optional')]];
 for(const [key,caption] of checks){
  const label=document.createElement('label'),input=document.createElement('input');
  label.style.cssText='display:block;margin:4px 0;cursor:pointer';input.type='checkbox';input.dataset.wkey=key;
  input.disabled=!admin||state.running;input.checked=admin&&p[key];
  input.onchange=()=>p[key]=input.checked;label.append(input,' '+caption);node.append(label)
 }
}
function schedule113(){
 clearTimeout(state.winTimer113);
 const path=$('targetInput').value.trim();
 if(state.winPath113!==path){if(state.winVolume113)setProtectionVolume(null);state.winPath113=path;state.winInfo113=null;render113()}
 if(!path||state.running)return;
 state.winTimer113=setTimeout(async()=>{
  try{
   const v=await window.pywebview.api.ez_volume(path);
   if(path===$('targetInput').value.trim()){setProtectionVolume(v);render113()}
  }catch{}
 },320)
}
function winText113(r){
 const unk=t('windows.unknown');
 if(r.error)return r.error;
 if(r.SFC)return 'SFC · '+r.SFC+'\nDISM · '+(r['DISM /ScanHealth']||r['DISM /CheckHealth'])+'\nWinRE · '+r.WinRE+'\n'+t('windows.issue_problem_unknown_unverified_restart_restart_required');
 const date=(r.last||'').replace(/^(\d{4})(\d\d)(\d\d)(\d\d)(\d\d).*$/,'$1-$2-$3 $4:$5');
 return [t('windows.system_protection')+' · '+(r.policy||r.disabled?t('windows.policy_disabled_vss'):t('windows.verify_settings')),
 t('windows.latest_point')+' · '+(date?'#'+r.id+' · '+date:r.points===0?t('windows.none'):unk),
 'VSS · '+(r.vss==null?unk:r.vss+' / '+(r.max??'—')+' GiB'),
 t('windows.vss_volume_free')+' · '+(r.storageFree==null?unk:r.storageFree+' GiB'),
 t('windows.os_free')+' · '+(r.free==null?unk:r.free+' GiB'),
 'WinRE · '+(r.WinRE||unk)].join('\n')
}
async function winAction113(mode){
 if(state.running||state.winBusy113)return;
 if(mode==='restore'&&!await openModal(t('windows.system_restore'),t('windows.open_windows_wizard_no_automatic_restore'),t('windows.open'),false))return;
 const cancelCheck=document.createElement('button');
 if(['info','check'].includes(mode)){
  cancelCheck.className='btn btn-danger';
  cancelCheck.textContent=t('windows.cancel_windows_check');
  cancelCheck.style.cssText='position:fixed;right:24px;bottom:22px;z-index:50000';
  cancelCheck.classList.add('cancelWindows1322');
  cancelCheck.onclick=async()=>{try{if((await api12().cancel_windows_check()).ok)document.querySelectorAll('.cancelWindows1322').forEach(el=>el.disabled=true)}catch(e){failure131(e)}};
  document.body.append(cancelCheck)
 }
 const checkedTarget=$('targetInput').value;
 state.winAction113=mode;state.winBusy113=true;state.winInfo113=t('windows.checking_windows_wait_completion');render113();
 try{
  const result=await window.pywebview.api.windows_check(mode,!!state.wp113?.deep);
  state.winInfo113=result.opened?t('windows.opened_windows'):winText113(result);
 }catch(e){state.winInfo113=String(e)}
 finally{cancelCheck.remove();if(checkedTarget!==$('targetInput').value)state.winInfo113=null;state.winBusy113=false;render113()}
}
function render113(){
 const panel=$('winPanel113');if(!panel)return;
 const visible=(!!state.winVolume113?.system||state.winBusy113)&&state.uiMode!=='ez';
 panel.hidden=!visible;panel.style.display=visible?'':'none';
 if(!visible)return;
 const admin=!!state.lastInitInfo?.admin;
 const key=[state.lang,state.running,admin,!!xo.diagnostic,state.winBusy113,state.winInfo113].join('|');
 if(panel.dataset.key===key&&state.wp113)return;
 panel.dataset.key=key;
 panel.querySelector('summary span').textContent=t('windows.windows_protection');
 const b=$('winBody113');b.replaceChildren();
 choices113(b,state.wp113??=defaults113(),admin);
 const info=document.createElement('div');info.style.whiteSpace='pre-line';info.style.color='var(--text)';
 info.textContent=state.winInfo113||(admin?t('windows.checks_only_point_cannot_replace_backup'):t('windows.administrator_required'));b.append(info);
 if(state.winBusy113&&['info','check'].includes(state.winAction113)){
  const cancel=document.createElement('button');cancel.className='btn btn-sm';
  cancel.textContent=t('windows.cancel_check');
  cancel.classList.add('cancelWindows1322');
  cancel.onclick=async()=>{try{if((await api12().cancel_windows_check()).ok)document.querySelectorAll('.cancelWindows1322').forEach(el=>el.disabled=true)}catch(e){failure131(e)}};
  b.append(cancel)
 }
 for(const [id,caption] of [['info',t('windows.protection_vss')],['check',t('windows.verify_integrity')],['properties',t('windows.protection_settings')],['restore',t('windows.restore_wizard')]]){
  const el=document.createElement('button');el.className='btn btn-sm';el.style.margin='4px 4px 0 0';el.textContent=caption;
  el.disabled=state.running||!admin||!!state.winBusy113||(xo.diagnostic&&['restore','properties'].includes(id));
  el.onclick=()=>winAction113(id);b.append(el)
 }
}
async function prepare113(cfg,target){
 let v;
 try{v=await window.pywebview.api.protection_target(target)}
 catch(e){showToast(String(e),'err');return false}
 if(v.critical){showToast(t('windows.smart_fault_back_up_first'),'err');return false}
 if(v.health!=null&&v.health<10){showToast(t('windows.below_10_remaining_life_refresh_blocked'),'err');return false}
 if(v.health!=null&&v.health<30){
   cfg.wearConfirmed=await openModal('SMART · '+v.health+' %',t('windows.high_wear_i_have_verified_backup_accept'),t('windows.accept_risk'),true);
   if(!cfg.wearConfirmed)return false
 }else if(v.health!=null&&v.health<70)showToast('SMART · '+v.health+' % · '+t('windows.check_your_backup'),'warn');
 if(v.error||!v.guid){
   return await openModal('Windows',t('windows.cannot_identify_system_volume_continue_without_windows'),t('modalContinue'),true)
 }
 cfg.windows113={system:v.system,guid:v.guid};
 if(!v.system)return true;
 const opts=v.admin?{...(state.uiMode==='ez'?defaults113():state.wp113||defaults113())}:{before:false,after:false,winre:false,point:false,deep:false};
 const choice=await new Promise(resolve=>{
  const d=document.createElement('dialog');d.id='protection113';
  d.style.cssText='width:min(485px,91vw);max-height:90vh;overflow:auto;background:var(--surface);color:var(--text);border:1px solid #426486;border-radius:14px;padding:22px;font:14px/1.5 Segoe UI';
  d.innerHTML='<b style="color:var(--text);font-size:18px">'+t('windows.windows_protection')+'</b><p style="overflow-wrap:anywhere">'+xe(target)+'</p>';
  choices113(d,opts,!!v.admin);
  const msg=document.createElement('p');msg.style.color='var(--scope-warning,#ffca73)';
  msg.textContent=(v.admin?t('windows.checks_can_take_many_minutes_sfc_dism'):t('windows.checks_restore_point_creation_require_administrator_rights'))+t('windows.restore_point_optional_does_not_cover_personal');
  d.append(msg);
  const dataOnly=cfg.method==='replace'&&!xo.selective;
  const finish=action=>{d.close();d.remove();resolve(action)};
  if(dataOnly){
    const note=document.createElement('p');
    note.textContent=t('windows.v1_refreshes_regular_data_only_switch_v4');
    const change=document.createElement('button');change.className='btn';change.textContent=t('windows.switch_v4');
    change.onclick=()=>finish('safe');d.append(note,change);
  }
  for(const [key,caption] of [['cancel',t('modalCancel')],['ok',t('windows.continue_review')]]){
   const b=document.createElement('button');b.className='btn';b.style.marginRight='8px';
   b.textContent=dataOnly&&key==='ok'?t('windows.continue_data_only'):caption;
   b.onclick=()=>finish(key);d.append(b)
  }
  d.oncancel=e=>{e.preventDefault();finish('cancel')};
  d.onclose=()=>{d.remove();resolve('cancel')};
  document.body.append(d);d.showModal()
 });
 if(choice==='safe'){
   setMode(false);
   chooseMethod('safe');
   showToast(t('windows.start_new_v4_scan'),'info');
 }
 if(choice!=='ok')return false;
 Object.assign(cfg.windows113,opts);
 return true;
}
