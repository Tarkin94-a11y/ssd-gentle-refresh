let queued111='';
function updateOption(id,label,checked,disabled=false){
 return '<label class="upOpt"><input type="checkbox" id="'+id+'" '+(checked?'checked ':'')+(disabled?'disabled':'')+'>'+xe(label)+'</label>'
}
async function updatePrefs(enabled,skip,download=xo.auto_download,exit=xo.install_exit){
 const auto=!!(enabled&&download&&!xo.diagnostic),install=!!(auto&&exit);
 const r=await window.pywebview.api.update_preferences(enabled,skip,auto,install);
 if(r.error){showToast(r.error,'err');return false}
 Object.assign(xo,{check_updates:enabled,skipped_release:skip,auto_download:auto,install_exit:install});
 if(!install||skip===queued111)queued111='';
 return true
}
function setupPanel(box,first){
 const info=state.lastInitInfo;
 const blocked=!!(xo.diagnostic||state.running||!info?.can_install);
 box.innerHTML='<h3>'+t('updates.stable_name_shortcuts')+'</h3><p>'+
 t('updates.stable_ssdgentlerefresh_exe_folder_enables_place_updates')+'</p><p style="overflow-wrap:anywhere;user-select:text">'+xe(info?.app_dir||'')+'</p>'+
 updateOption('shortcutDesk',t('updates.create_update_desktop_shortcut'),false,blocked)+
 updateOption('shortcutMenu',t('updates.add_update_start_menu_shortcut'),false,blocked)+
 '<div class="xline"><button class="btn btn-primary" id="makeStable" '+(blocked?'disabled':'')+'>'+
 (info?.stable?t('updates.save_shortcuts'):t('updates.create_launch_stable_copy'))+'</button>'+
 (first?'<button class="btn" id="portable111">'+t('updates.stay_portable')+'</button>':'')+'</div><p id="setupMsg" role="status"></p>';
 const act=async portable=>{
  const msg=$('setupMsg'),button=$('makeStable');
  button.disabled=true;
  try{
   if(!portable&&state.uiMode!=='ez')await window.pywebview.api.save_config(collectConfig(true));
   const r=await window.pywebview.api.setup_stable($('shortcutDesk').checked,$('shortcutMenu').checked,portable);
   if(r.error){msg.textContent=r.error;return}
   if(portable||r.active){showToast(t('updates.saved'),'ok');if(first)$('setup111').close()}
   else msg.textContent=t('updates.starting_stable_copy')
  }catch(e){msg.textContent=String(e)}finally{button.disabled=blocked}
 };
 $('makeStable').onclick=()=>act(false);
 if(first)$('portable111').onclick=()=>act(true)
}
function firstSetup111(){
 const dlg=document.createElement('dialog');dlg.id='setup111';
 dlg.style.cssText='max-width:min(530px,94vw);padding:24px;border-radius:14px;border:1px solid var(--border);margin:auto;color:var(--text);background:var(--surface);line-height:1.55';
 document.body.append(dlg);setupPanel(dlg,true);
 dlg.onclose=()=>dlg.remove();dlg.showModal()
}
function renderUpdates(b){
 const info=state.lastInitInfo,stable=!!(info?.stable&&info?.can_install&&info?.publisher_ready!==false);
 b.innerHTML='<h3>GitHub Releases · v'+xe(info?.version||'16.2.3')+'</h3><p>'+
 t('updates.no_account_needed_checks_read_github_metadata')+'</p>'+
 updateOption('checkStartup',t('updates.check_at_startup'),xo.check_updates)+
 updateOption('autoDownload111',t('updates.automatically_download_after_startup_check'),xo.auto_download)+
 updateOption('installExit111',t('updates.install_normal_exit_without_restarting_retain_backup'),xo.install_exit)+
 '<p id="upHint111"></p>'+xbtn(t('updates.check_version'),'checkRelease()')+'<div id="stable111"></div>';
 b.insertAdjacentHTML('afterbegin','<div id="releaseResult" role="status"></div>');
 b.scrollTop=0;
 $('xstate').textContent=t('updates.changes_are_saved_immediately');
 const c=$('checkStartup'),d=$('autoDownload111'),i=$('installExit111');
 const draw=()=>{
  c.checked=!!xo.check_updates;d.checked=!!xo.auto_download;i.checked=stable&&!!xo.install_exit;
  c.disabled=state.running;d.disabled=state.running||xo.diagnostic||!c.checked;
  i.disabled=d.disabled||!d.checked||!stable;
  $('upHint111').textContent=queued111?queued111+t('updates.queued_exit'):
   info?.publisher_ready===false?t('updates.installation_disabled_no_publisher_certificate_pinned'):
   !stable?t('updates.use_stable_copy_writable_directory_as_standard'):
   t('updates.automation_starts_next_launch_disabling_cancels_pending')
 };
 c.onchange=d.onchange=i.onchange=async()=>{
  c.disabled=d.disabled=i.disabled=true;
  try{await updatePrefs(c.checked,xo.skipped_release||'',d.checked,i.checked)}finally{if(c.isConnected)draw()}
 };
 draw();setupPanel($('stable111'),false)
}
function displayRelease(box,r){
 box.replaceChildren();
 const h=document.createElement('h3');h.textContent=r.tag+(r.size?' · '+(r.size/1048576).toFixed(1)+' MiB':'');box.append(h);
 const pre=document.createElement('pre');pre.style.cssText='max-height:24vh;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere';
 const details=document.createElement('details'),summary=document.createElement('summary');
 summary.textContent=t('updates.release_notes')+r.tag;
 pre.textContent=r.notes||'';details.append(summary,pre);
 if(r.notes)box.append(details);
 $('xbody').scrollTop=0;
 if(!r.newer){box.insertBefore(document.createTextNode(t('updates.your_version_current_newer')),details.parentNode?details:null);return}
 function button(label,fn){const b=document.createElement('button');b.className='btn btn-sm';b.textContent=label;b.onclick=fn;box.insertBefore(b,details.parentNode?details:null);return b}
 if(!xo.diagnostic){
  if(state.lastInitInfo?.stable&&state.lastInitInfo?.can_install&&state.lastInitInfo?.publisher_ready!==false){
   const options=document.createElement('div');
   options.innerHTML=updateOption('restart111',t('updates.restart_after_updating'),true)+
    updateOption('keep111',t('updates.retain_backup_previous_version'),true);
   box.insertBefore(options,details.parentNode?details:null);
   button(t('updates.update_now'),async()=>{
    const restart=$('restart111').checked,keep=$('keep111').checked;
    box.textContent=t('updates.verifying_update');
    try{
     clearTimeout(state.saveCfgTimer);
     if(state.uiMode!=='ez')await window.pywebview.api.save_config(collectConfig(true));
     const res=await window.pywebview.api.install_update(r.tag,r.sha256,restart,keep,false);
     box.textContent=res.error||t('updates.closing_application')
    }catch(e){box.textContent=String(e)}
   }).classList.add('btn-primary')
  }
  button(t('updates.download_verify_only'),()=>checkRelease(r.tag,r.sha256)).classList.add('btn-accent')
 }else box.insertBefore(document.createTextNode(t('updates.downloads_disabled_diagnostics_mode')),details.parentNode?details:null);
 button(t('updates.not_now'),()=>$('lab20').close());
 button(t('updates.skip_version'),async()=>{if(await updatePrefs(!!xo.check_updates,r.tag))$('lab20').close()});
}
async function startupUpdate(){
 try{
  if(!xo.check_updates||state.running)return;
  const r=await window.pywebview.api.release_info();
  if(!r.newer||!xo.check_updates||xo.skipped_release===r.tag||state.running)return;
  if(xo.auto_download&&!xo.diagnostic){
   const queue=xo.install_exit&&state.lastInitInfo?.stable&&state.lastInitInfo?.can_install&&state.lastInitInfo?.publisher_ready!==false;
   const result=queue?await window.pywebview.api.install_update(r.tag,r.sha256,false,true,true):
                      await window.pywebview.api.release_info(r.tag,r.sha256);
   if(result.error)showToast(result.error,'err');
   else if(result.queued){queued111=r.tag;showToast(r.tag+t('updates.installing_exit'),'ok');return}
   else showToast(r.tag+t('updates.downloaded_verified'),'ok')
  }
  if(!state.running&&!document.querySelector('dialog[open],#modalBg.open')){
   if(state.uiMode==='ez'){$('lab20').showModal();await xrender(5)}
   else await inline15(5);
   if(xt===5&&$('lab20').open)displayRelease($('releaseResult'),r)
  }
 }catch(e){/* Offline startup stays quiet. */}
}


async function checkRelease(tag='',digest=''){
 const box=$('releaseResult');
 $('xbody').scrollTop=0;
 box.textContent=tag?t('updates.downloading_verifying'):'…';
 try{
   const r=await window.pywebview.api.release_info(tag,digest);
   if(r.error||r.path){box.style.cssText='overflow-wrap:anywhere;user-select:text';box.textContent=r.error||(t('updates.sha_256_verified_saved')+r.path+t('updates.launch_blocked_check_windows_protection_history'));return}
   displayRelease(box,r)
 }catch(e){box.textContent=String(e)}
}
