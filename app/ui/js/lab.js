function xe(v){return escapeHtml(String(v??'—'))}
function xd(t){return t?new Date(t*1000).toLocaleString():'—'}
function xn(v){return Number.isFinite(v)?+v.toFixed(2):'—'}
function xbtn(label,action,cl='btn btn-sm',disabled=false,title=''){return '<button type="button" class="'+cl+'" onclick="'+action+'"'+(disabled?' disabled':'')+(title?' title="'+xe(title)+'"':'')+'>'+xe(label)+'</button>'}
function xnote(s){const el=$('xnote');if(el)el.textContent=String(s||'')}
function hmNote(s){const el=$('hmNote');if(el)el.textContent=String(s||'')}
function applyDiagnosticLock(){
 const diag=!!xo.diagnostic;
 const running=!!state.running;
 const lockMsg=t('lab.blocked_by_diagnostics_only_mode_ssd_lab');
 if(diag&&state.applyMode&&!running){
  state.applyMode=false;
  $('segDry')?.classList.add('active');
  $('segApply')?.classList.remove('active');
  renderDryQueue(state.dryQueue);
 }
 const segApply=$('segApply');
 if(segApply){
  segApply.disabled=running||diag;
  segApply.setAttribute('data-hint',diag?lockMsg:t('hintSegApply'));
  segApply.title=diag?lockMsg:'';
 }
 const btnTrim=$('btnTrim');
 if(btnTrim){
  btnTrim.disabled=running||diag;
  btnTrim.title=diag?lockMsg:'';
 }
 const chkAuto=$('chkAutoTrim');
 if(chkAuto){
  chkAuto.disabled=running||diag;
  if(diag)chkAuto.checked=false;
 }
 const btnStart=$('btnStart');
 if(btnStart&&!running){
  btnStart.disabled=!!(diag&&state.applyMode);
  btnStart.title=(diag&&state.applyMode)?lockMsg:'';
 }
 updateStartButton();
}
function isSafeMethod(){return $('methodSelect')?.value==='safe';}
function labLabel(){
 const btn=$('nav15')?.children[7];
 if(btn){
  btn.title=[xo.diagnostic && t('lab.read_only'),xo.selective && 'Select',xo.adaptive && 'Auto'].filter(Boolean).join(' · ');
  btn.style.color=xo.diagnostic?'var(--amber)':'var(--accent)';
  btn.style.borderColor=xo.diagnostic?'rgba(251,191,36,0.5)':'';
 }
 applyDiagnosticLock();
 syncMethodLocks();
}
async function labInit(){
 try{xo=await window.pywebview.api.lab_options();labLabel();
 if(state.lastInitInfo?.update_check&&state.lastInitInfo?.probe_only)return;
 if(xo.check_updates===true)setTimeout(startupUpdate,1500);
 const tick=async()=>{try{const r=await window.pywebview.api.lab_tick(false);if(r.error)showToast(r.error,'err')}catch(e){showToast(String(e),'err')}};
 setInterval(tick,60000);
 const pending=await window.pywebview.api.lab_pending();
 if(pending?.error)throw Error(pending.error);
 if(pending)showToast(t('lab.ssd_lab_recovery_pending_operations')+pending,'warn');
 tick()
 }catch(e){showToast(String(e),'err')}
}
function labPolicy(c){
 if(c.method==='safe'||xo.selective){
  const nextMethod=(c.method==='safe')?'safe':'move';
  Object.assign(c,{method:nextMethod,anti_jitter:true,verify_move_sha:true,thermal_guard:true,skip_onedrive:true,full_refresh:false,auto_trim:nextMethod!=='safe' && !!xo.auto});
 }
}
async function labEstimate(c){
 const modes=[xo.selective && 'Selective Block Refresh',xo.adaptive && t('lab_settings.adaptive_threshold')].filter(Boolean);
 const s='\n'+(modes.length?'\n'+modes.join(' · '):'');
 if(!c.use_dry_queue)return s+'\n'+t('lab.use_scan_queue_write_time_estimates');
 const r=await window.pywebview.api.lab_estimate();
 return s+'\n'+t('wizard.estimated_writes')+' ≈ '+(r.bytes/1073741824).toFixed(3)+' GiB · '+t('lab.time')+' ≈ '+(r.seconds?Math.ceil(r.seconds/60)+' min':'—')
}
