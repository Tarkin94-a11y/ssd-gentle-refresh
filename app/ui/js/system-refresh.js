function full4Active(){return state.uiMode!=='ez'&&$('methodSelect').value==='safe'&&!!$('full4')?.checked}
function syncScope4(){
 if($('cal12'))$('cal12').hidden=full4Active();
 if(!$('scope4'))return;
 const safe=state.uiMode!=='ez'&&$('methodSelect').value==='safe';
 if(!safe)$('slow4').checked=true;
 const full=full4Active();
 $('btnStart').classList.toggle('full4wide',full);
 $('scope4').hidden=!safe;
 $('extra4').hidden=!full;
 $('scopeTitle4').textContent=t('system_refresh.v4_refresh_scope');
 $('slowLabel4').textContent=t('system_refresh.selective_slow_files_only');
 $('fullLabel4').textContent=t('system_refresh.full_all_eligible_files');
 $('measureLabel4').textContent=t('system_refresh.measure_speed_during_full_refresh');
 $('risk4').textContent=t('system_refresh.more_writes_minimum_size_exclusions_history_apply');
 for(const id of ['slow4','full4','measure4'])$(id).disabled=state.running;
 for(const id of ['thresholdInput','btnProbeThresh'])$(id).disabled=state.running||full;
 $('p5Preview').hidden=full;
 $('thresholdInput').closest('div').style.opacity=full?'.45':'';
 if(safe)$('chkJitter').checked=!full;
 if(full){
  $('methodNotice').textContent=t('system_refresh.analyze_first_writes_require_confirmation');
  $('btnStart').textContent=state.applyMode?t('system_refresh.review_v4_full'):t('system_refresh.analyze_full_refresh');
 }
}
function review4(q,p,cfg,warning=''){
 return new Promise(resolve=>{
 const d=document.createElement('dialog');d.id='reviewFull4';
 d.style.cssText='width:min(540px,90vw);border-radius:14px;border:1px solid #426486;padding:22px;background:var(--surface);color:var(--text);font:14px/1.5 Segoe UI;max-height:90vh;overflow:auto';
 const a=p?.analysis||q.analysis4||{},g=n=>n==null?'—':(n/2**30).toFixed(3)+' GiB';
 const row=(k,v)=>'<div style="display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid #29384e;padding:5px 0"><span>'+xe(k)+'</span><b>'+xe(String(v))+'</b></div>';
 const blocked=p&&(p.over||p.tasks.length);
 d.innerHTML='<b style="color:var(--text);font-size:18px">V4 Full · '+(p?t('system_refresh.confirm_refresh'):t('system_refresh.analysis_results'))+'</b>'+
 '<div style="overflow-wrap:anywhere;margin:7px 0">'+xe(q.target)+'</div>'+
 row(t('system_refresh.used_volume'),g(a.used_snapshot_bytes||null))+
 row(t('system_refresh.queued'),q.count+' · '+g(q.total_bytes))+
 row(t('wizard.selected'),(p?.count??q.selected_count??q.count)+' · '+g(q.selected_bytes??q.total_bytes))+
 row(t('system_refresh.locked_read'),g(a.skip_locked_bytes||0))+
 row(t('wizard.below_minimum'),g(a.skip_small_bytes||0))+
 row(t('system_refresh.system_reserved_items'),(a.skip_reserved_items||0)+(a.skip_system_items||0))+
 row(t('system_refresh.filters_exclusions'),g(a.skip_filter_bytes||0))+
 (p?row(t('system_refresh.estimated_move_limit'),g(p.estimate)+' / '+p.limit+' GiB')+
 row('Disk '+p.disk+' · NTFS · Admin ✓','SMART ✓ · '+p.temp+' °C / 70 °C')+
 row(t('system_refresh.windows_maintenance'),p.tasks.join(', ')||t('system_refresh.none_detected')):'')+
 '<p>'+t('system_refresh.sizes_cover_known_files_only_queue_does')+'</p>'+
 '<div style="white-space:pre-line;color:var(--scope-warning,#ffca73)">'+xe(warning)+(blocked?t('system_refresh.start_blocked_check_budget_maintenance'):p?t('system_refresh.includes_fast_files_increased_writes'):t('system_refresh.no_files_have_been_moved'))+'</div>'+
 (p?'<p><label><input type="checkbox" id="backup4"> '+t('system_refresh.i_have_current_backup_important_data')+'</label></p>':'');
 const bar=document.createElement('div');bar.style.cssText='display:flex;flex-wrap:wrap;gap:8px;margin-top:16px';
 function add(label,id){const el=document.createElement('button');el.className='btn';el.textContent=label;el.onclick=()=>d.close(id);bar.append(el);return el}
 add(t('modalCancel'),'cancel');add(t('system_refresh.view_files'),'files');add(t('system_refresh.edit_limit'),'limit');
 const go=add(p?t('system_refresh.start_v4_full'):t('system_refresh.go_refresh'),'ok');
 go.style.background='#095789';go.style.color='#fff';go.disabled=!!p;
 if(p)d.querySelector('#backup4').onchange=e=>go.disabled=!!blocked||!e.target.checked;
 d.append(bar);document.body.append(d);
 d.onclose=()=>{
  const action=d.returnValue;d.remove();
  if(action==='files')switchTab('queue');
  if(action==='limit'){$('foldmeasure').open=true;$('maxWriteInput').focus();$('maxWriteInput').select()}
  if(action==='ok'&&!p)setMode(true);
  resolve(action==='ok'&&!go.disabled);
 };d.showModal();
 });
}
