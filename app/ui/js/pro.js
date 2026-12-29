function build11(){
 $('methodNotice').insertAdjacentHTML('beforebegin','<div id="methodCard"><button class="mini-link" id="learn11" onclick="methodHelp11()"></button><b id="methodName"></b><div id="methodDesc"></div></div>');
 $('methodCard').append($('methodNotice'));
 $('methodCard').insertAdjacentHTML('afterend',`<div id="scope4" hidden style="background:var(--surface-2);color:var(--text);border:1px solid var(--border-strong);padding:8px;border-radius:7px;line-height:1.55;font-size:12px">
 <b id="scopeTitle4"></b>
 <label style="display:block"><input type="radio" name="scope4" id="slow4" checked> <span id="slowLabel4"></span></label>
 <label style="display:block"><input type="radio" name="scope4" id="full4"> <span id="fullLabel4"></span></label>
 <div id="extra4"><label><input id="measure4" type="checkbox" checked> <span id="measureLabel4"></span></label>
 <div id="risk4" style="color:var(--scope-warning,#ffca73)"></div></div></div>`);
 $('scope4').onchange=()=>{syncMethodLocks();updateStartButton()};
 $('customProfBar').insertAdjacentHTML('afterend','<div class="adv-only" id="profile11"></div><div class="adv-only" id="cal12"></div>');
 const old=['secWhat','secFilters'].map(k=>document.querySelector('[data-i18n="'+k+'"]').parentElement.parentElement);
 for(const [id,,keys] of folds11()){
  const fold=document.createElement('details');fold.id='fold'+id;fold.className='adv-only fold11';
  fold.innerHTML='<summary><span></span><output></output></summary><div class="toggles"></div>';
  $('hintBox').before(fold);
  const items=fold.lastChild;
  if(id==='measure')items.append(document.querySelector('.num-grid'));
  for(const key of keys)items.append($('chk'+key).closest('.toggle-row'));
  if(id==='exclude')items.append($('groupDetails'));
  fold.ontoggle=()=>save11();
 }
 $('foldmeasure').insertAdjacentHTML('afterend','<details class="adv-only fold11" id="winPanel113" hidden><summary><span>Windows</span></summary><div style="font-size:12px;padding:7px;line-height:1.55;overflow-wrap:anywhere" id="winBody113"></div></details>');
 for(const el of old)el.remove();
 $('groupDetails').ontoggle=()=>save11();
 document.querySelector('.sidebar-scroll').addEventListener('change',options11);
 }
function save11(){
 if(!ready11)return;
 clearTimeout(layoutTimer11);
 layoutTimer11=setTimeout(()=>{
  const api=window.pywebview?.api;
  if(!api?.save_layout)return;
  const open=folds11().filter(([k])=>$('fold'+k).open).map(([k])=>k);
  if($('groupDetails').open)open.push('groups');
  api.save_layout(open).catch(e=>showToast(String(e),'err'))
 },220)
}
function restore11(value){
 const open=Array.isArray(value?.open)?value.open:['measure'];
 for(const [id] of folds11())$('fold'+id).open=open.includes(id);
 $('groupDetails').open=open.includes('groups');
 ready11=true
}
function method11(m){
 return {
 replace:['V1 · '+t('pro.verified_copy'),t('pro.games_data_copy_backup_sha_256_skips')],
 hybrid:['V2 · Hybrid',t('pro.v1_data_system_folders_hard_links_require')],
 move:['V3 · NTFS Move',t('pro.relocate_clusters_ntfs_requires_admin')],
 safe:['V4 · System Safe',t('pro.system_drive_ntfs_move_sha_256_smart')]
 }[m]
}
function effective11(){return xo.selective&&!isSafeMethod()?'move':$('methodSelect').value}
function methodHelp11(){
 const m=effective11(),[name,desc]=method11(m);
 if(m==='safe')return openModal(name,desc+'\n\n'+t('pro.selective_uses_avg_p5_full_includes_fast'));
 openModal(name,desc+'\n\n'+$('methodNotice').textContent+'\n\n'+t('hintMethod')+'\n\n'+t('pro.choose_v4_before_scanning_selecting_method_restores'))
}
function options11(){
 const m=effective11(),write=state.applyMode,move=m!=='replace';
 document.body.classList.toggle('writing11',!!write);
 const [name,desc]=method11(m);
 $('methodName').textContent=name;$('methodDesc').textContent=desc;
 $('learn11').textContent=t('pro.how_works');
 for(const [k,caption,keys] of folds11()){
  const fold=$('fold'+k);
  fold.querySelector('summary span').textContent=caption;
  let on=0,total=0;
  for(const key of keys){
   const el=$('chk'+key),row=el.closest('.toggle-row');
   const visible=({Full:m!=='safe'&&(write||el.checked),AutoTrim:write,Fallback:write&&m==='hybrid',Mapping:write&&move,VerifySha:write&&move,Contiguous:write&&move,RetryLocked:write&&move})[key]??true;
   row.classList.toggle('pro-hidden',!visible);
   row.classList.toggle('lock11',el.disabled&&!state.running);
   if(visible){total++;if(el.checked)on++}
  }
  fold.classList.toggle('pro-hidden',keys.length>0&&total===0);
  fold.querySelector('output').textContent=k==='exclude'?exclusionInputs().filter(el=>el.checked).length+'/7 '+t('pro.groups'):total?on+'/'+total:'';
 }
 $('foldrefresh').querySelector('summary span').textContent=$('chkFull').checked?'Full Refresh · '+t('pro.no_measurements'):t('layout.refresh_options');
 $('foldrefresh').classList.toggle('warn11',$('chkFull').checked);
 $('foldmeasure').querySelector('summary span').textContent=t('pro.measurement_write_limit');
 syncScope4();render113();
}
