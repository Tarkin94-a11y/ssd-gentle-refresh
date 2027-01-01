// The guide presents the existing EZ policy. Only onStartClick can submit a job.
const wiz={minimum:'auto',customMin:'8',cap:120,step:0,busy:false,scan:null,result:null,approved:false,scope:'',version:-1,stamp:'',estimate:null};
// Wizard-specific view state. Saved reports are read-only and never enter wiz.scan.
function wReset(){
 Object.assign(wiz,{reference:null,check:null,readyCheck:null,step:0,scan:null,result:null,estimate:null,approved:false,stamp:'',live:'',effect:null,details:'',maps:null,version:-1,started:'',progress:'',probe:null,scope:'',guid:null})
}
function wInvalidate(){
 if(!state.running&&!wiz.busy&&wiz.scan&&wiz.version!==state.dryQueueVer){wReset();return}
 if(!state.running&&wiz.scope&&(wiz.scope!==wScope()||(state.ezVolume?.guid&&wiz.guid&&wiz.guid!==state.ezVolume.guid)))wReset()
}
function wRefresh(){wiz.stamp='';wPaint()}
function wGib(bytes){return Number.isFinite(bytes)?(bytes/2**30).toFixed(2)+' GiB':'—'}
function wDetails(title,body){return '<details class="wExplain"><summary>'+title+'</summary>'+body+'</details>'}
function wCoverage(a,target){
 const skipped=[['small',t('wizard.below_minimum')],['cloud',t('wizard.cloud_offline')],['hard',t('wizard.hard_links')],['reserved',t('wizard.reserved')],['unsupported',t('wizard.attributes')],['filter',t('wizard.filtered_deferred')],['locked',t('wizard.failed_reads')],['system',t('wizard.system_folders')],['onedrive',t('wizard.onedrive_folders')],['links',t('wizard.redirected_folders')]];
 let count=0;
 const parts=skipped.map(([key,caption])=>{const n=a['skip_'+key+'_items']||0;count+=n;return n?'<div>'+caption+' · '+xe(n)+'</div>':''}).join('');
 const used=a.used_snapshot_bytes||(state.running?state.lastProgress?.used_bytes:0);
 const share=used>0&&/^[a-z]:[\\]?$/i.test(target)&&!gameRoot?'<p>'+t('wizard.measured_relative_used_volume_space')+' · '+(100*(a.scanned_bytes||0)/used).toFixed(1)+' % ('+wGib(used)+')</p>':'';
 const measured=!state.running&&a.enumerated_bytes>0?'<p>'+t('wizard.measured_share_bytes_passing_initial_filters')+' · '+(100*(a.scanned_bytes||0)/a.enumerated_bytes).toFixed(1)+' % · '+wGib(a.enumerated_bytes)+'</p>':'';
 return measured+share+wDetails(t('wizard.measured_files')+' · '+xe(a.scanned_files||0)+' / '+t('wizard.skips')+' · '+count,parts+'<p>'+t('wizard.includes_skipped_folders_failed_attempts_completing_pass')+'</p>')
}
function wChecklist(d,write){
 const v=state.ezVolume,m=v?.system||xo.selective;
 const ok=d?.guid===v?.guid&&!!d?.guid&&!d.error;
 const rows=[],row=(title,value,status)=>rows.push('<div><span>'+title+'</span><b class="'+(status===true?'wGood':status===false?'wBad':'')+'">'+xe(value)+'</b></div>');
 const yes=t('wizard.yes'),no=t('wizard.no'),unknown=t('wizard.unknown');
 row(t('state.volume'),ok?t('wizard.verified'):unknown,ok||null);
 row('SMART',!ok||d.smart==='unknown'?unknown:d.smart==='alarm'?t('wizard.alert'):d.smart==='warning'?t('wizard.wear_warning'):t('wizard.no_alert'),ok&&d.smart!=='unknown'?d.smart==='ok':null);
 row(t('wizard.temperature_at_check'),ok&&d.temp>0?d.temp+' °C':unknown,ok&&d.temp>0?d.temp<(write?70:60):null);
 row(t('wizard.write_hold'),ok?d.hold||no:unknown,ok?!d.hold:null);
 if(m){row('NTFS',ok?(d.ntfs?yes:no):unknown,ok?d.ntfs:null);row(t('admin'),state.lastInitInfo?.admin?yes:no,!!state.lastInitInfo?.admin)}
 row(t('wizard.free_space'),ok?wGib(d.free):unknown,d?.space);
 if(write){
  row(t('wizard.write_limit'),wGib(wiz.estimate.bytes)+' / '+wiz.cap+' GiB',wiz.estimate.bytes<=wiz.cap*2**30);
  row('SHA-256',t('wizard.during_refresh'),null);
 }
 if(gameRoot)row('Steam / launcher',d?.game===true?t('wizard.no_conflict_detected'):d?.game===false?t('wizard.close_game_launcher_check_updates'):unknown,d?.game);
 return '<div class="wChecks">'+rows.join('')+'</div>'
}
async function wCheck(version=null){
 const v=state.ezVolume,scope=wScope();
 if(!v?.guid||!api12().wizard_check)return;
 const d=await api12().wizard_check(v.target,v.guid,version,gameState());
 if(scope!==wScope()||state.ezVolume?.guid!==v.guid||version!==null&&state.dryQueueVer!==version)return;
 return d
}
async function wRecheck(){
 if(wiz.busy||state.running||!wiz.estimate)return;
 wiz.approved=false;wiz.busy=true;wRefresh();
 try{const check=await wCheck(wiz.version);wiz.check=check||{error:'Target'}}
 catch(e){wiz.check={error:String(e)};showToast(String(e),'err')}
 finally{wiz.busy=false;wRefresh()}
}
async function wReady(){
 try{const check=await wCheck();if(check&&wiz.step===0&&!state.running){wiz.readyCheck=check;wRefresh()}}catch(e){showToast(String(e),'err')}
}
function wDialog(title,html,actions){
 return new Promise(resolve=>{
 const dlg=document.createElement('dialog');dlg.className='wDialog';dlg.innerHTML='<h3>'+xe(title)+'</h3>'+html+'<div class="wTools"></div>';
 for(const [label,key] of actions){const b=document.createElement('button');b.className='btn';b.textContent=label;b.onclick=()=>dlg.close(key);dlg.lastChild.append(b)}
 dlg.onclose=()=>{resolve(dlg.returnValue);dlg.remove()};document.body.appendChild(dlg);dlg.showModal()})
}
async function wHistory(){
 try{
 const h=await api12().wizard_history();
 if(!h?.id)return showToast(h?.error||t('wizard.no_saved_scan'),'warn');
 const s=h.stats;
 const a=await wDialog(t('wizard.last_scan_read_only'),'<p>'+xe(h.target)+' · '+xe(new Date(h.ts*1000).toLocaleString())+'</p><p>'+xe(h.status)+' · '+wGib(s.scanned_bytes)+' · '+t('wizard.slow')+' '+xe(s.cold_files||0)+'</p><p>'+t('wizard.repeat_scan_create_new_plan')+(h.game?.game_root?' · '+t('wizard.game_selection'):'')+'</p>',[[t('wizard.close'),'close'],['HTML','export'],[t('wizard.use_target'),'target']]);
 if(a==='export')await wExport(h.id);
 if(a==='target'&&!state.running&&!wiz.busy){wReset();selectDrive(h.target);if(h.game?.game_root){restoreGames(h.game);highlightActiveDrive();scheduleSaveConfig()}}
 }catch(e){showToast(String(e),'err')}
}
async function wExport(id){
 try{const res=await api12().lab_export(id);await wDialog('HTML','<p>'+xe(res?.error||res||'—')+'</p>',[['OK','ok']])}catch(e){showToast(String(e),'err')}
}
async function wCalibrate(cfg,preview=false){
 const scope=wScope(),api=api12(),baseline=cfg.threshold;
 const valid=()=>!state.running&&!state.applyMode&&state.uiMode==='ez'&&scope===wScope()&&state.ezVolume?.guid===cfg.ez_guid&&xo.calibrate12;
 for(;;){
 if(!valid())return null;
 wiz.progress=t('wizard.checking_device_smart');wRefresh();
 let polling=false;
 const timer=setInterval(async()=>{
 if(polling||!api.wizard_progress)return;polling=true;
 try{const s=await api.wizard_progress();if(!wiz.progress||!valid())return;
 if(s.stage==='files')wiz.progress=t('wizard.finding_eligible_files');
 if(s.stage==='read')wiz.progress=t('wizard.sampling')+' · '+s.count+' / '+s.goal;
 wPaint()}catch{}finally{polling=false}
 },250);
 let p;try{p=await api.measure131(cfg,baseline)}finally{clearInterval(timer);wiz.progress=''}
 if(!valid())return null;
 const profile=ezProfile(state.ezVolume);
 const detail=result131(p)+' · '+t('wizard.initial_value')+' '+baseline+' MB/s · '+profile.label;
 if(p?.ok&&p.guid===cfg.ez_guid){wiz.live=detail;return p}
 if(p?.ok||['changed','io','smart'].includes(p?.reason)){
 showToast(p?.error||result131(p?.ok?{reason:'changed'}:p),'err');return null
 }
 wiz.live=detail;
 if(p?.reason!=='hot')return p;
 const action=await wDialog(t('wizard.calibration_requires_below_60_c'),'<p>'+xe(detail)+'</p><p>'+t('wizard.refresh_limit_separate_70_c_waiting_stops')+'</p>',[[t('modalCancel'),'cancel'],[t('wizard.wait_cooling'),'wait'],[t('wizard.retry'),'retry'],...(preview?[]:[[t('wizard.continue_without_calibration'),'fallback']])]);
 if(!valid())return null;
 if(action==='fallback'){wiz.live=detail+' · '+t('wizard.original_threshold_used');return p}
 if(action==='retry')continue;
 if(action!=='wait')return null;
 const until=Date.now()+300000;wiz.waiting=true;
 try{
 while(valid()&&wiz.waiting){
 if(Date.now()>until){showToast(t('wizard.wait_timed_out'),'warn');return null}
 const d=await wCheck();if(!wiz.waiting||!valid())return null;
 if(!d?.temp||d.smart==='alarm')throw Error(t('wizard.check_temperature_smart'));
 if(d.temp<60)break;
 wiz.progress=t('wizard.waiting_cooling')+' · '+d.temp+' °C';wRefresh();
 for(let i=0;i<20&&wiz.waiting&&valid();i++)await new Promise(r=>setTimeout(r,500))
 }
 if(!wiz.waiting)return null
 }finally{wiz.waiting=false;wiz.progress=''}
 }
}
async function wPreview(){
 if(wiz.busy||state.running||!xo.calibrate12)return;
 wiz.busy=true;wiz.probe=null;
 try{setMode(false);const c=collectConfig();labPolicy(c);if(await wCalibrate(c,true))wiz.probe=wiz.live}
 catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wRefresh()}
}
function wSelection(r){
 const p=r.selection;
 if(!p)return '';
 const over=p.cost>wiz.cap*2**30;
 const rows=(r.items||[]).map(c=>'<div class="wEntry"><b>'+xe(c.path)+'</b><br>AVG '+xe(c.avg??'—')+' · P5 '+xe(c.p5??'—')+' MB/s · '+wGib(c.cost)+'</div>').join('');
 return (over?'<p class="wBad">'+t('wizard.above_cap_raise_cap_scan_smaller_folder')+'</p>':'')+
 xbtn(t('wizard.review_refresh')+' · '+wGib(p.cost),'wChoose()','btn btn-primary',over||!p.count||wiz.busy)+
 (p.estimated?'<p>'+t('wizard.estimated_saving_per_read_at_avg_threshold')+' · '+p.seconds.toFixed(2)+' s ('+p.estimated+'/'+p.count+')</p>':'')+
 wDetails(t('wizard.file_preview')+r.items.length+' / '+r.count,'<div class="wFiles">'+rows+'</div>')
}
function wCap(value){
 const n=Number(value);
 if(Number.isInteger(n)&&n>=1&&n<=120&&!wiz.busy){wiz.cap=n;wiz.approved=false;wiz.estimate=null}
 wRefresh()
}
function wMaps(panels){
 if(!panels?.[2]?.some(Boolean))return '';
 return wDetails(t('wizard.heatmap_before_after'),panels.map((cells,i)=>{
 let bar='';
 for(let k=0;k<cells.length;k+=4){
 const part=cells.slice(k,k+4).filter(c=>c&&Number.isFinite(c[0])&&c[2]>0);
 const value=part.length?part.reduce((a,c)=>a+c[0]*c[2],0)/part.reduce((a,c)=>a+c[2],0):null;
 const color=value==null?'var(--border)':i===2?(value>0?'var(--green)':value<0?'#ec625c':'#8291a4'):'hsl('+Math.max(0,125-1.25*value)+' 64% 46%)';
 bar+='<i style="background:'+color+'" title="'+(value==null?'—':value.toFixed(1)+(i===2?' pp':' %'))+'"></i>'
 }
 return [t('wizard.before'),t('wizard.after'),t('wizard.drop_slow_share')][i]+'<div class="wMiniMap">'+bar+'</div>'
 }).join('')+'<p>'+t('wizard.matched_blocks_at_original_positions_green_difference')+'</p>')
}

function wMinimum(system){
 return wiz.minimum==='auto'?(system?'4':'8'):wiz.minimum==='custom'?wiz.customMin:wiz.minimum
}
function wSizeValid(){
 const n=wMinimum(state.ezVolume?.system);
 return /^\d+$/.test(n)&&Number(n)<=1000000000
}
function wSizeChange(value,custom=false){
 if(wiz.busy||state.running||wiz.step!==0)return;
 if(custom)wiz.customMin=value;
 else wiz.minimum=value;
 wInvalidate();
 if(custom){
  $('wScanStart').disabled=!wSizeValid()||!state.ready;
  $('wSizeError').hidden=wSizeValid()
 }else wRefresh()
}
function wSizePicker(system){
 const disabled=wiz.busy?' disabled':'';
 const opts=[['auto',t('wizard.min_auto')+' ('+(system?4:8)+' MiB)'],['0',t('wizard.min_all')],...['1','16','64'].map(n=>[n,n+' MiB']),['custom',t('wizard.min_custom')]];
 return '<div class="wTools"><label>'+t('wizard.min_file')+' <select class="input" style="width:auto;max-width:100%" id="wMinSize" onchange="wSizeChange(this.value)"'+disabled+'>'+
 opts.map(([v,label])=>'<option value="'+v+'"'+(wiz.minimum===v?' selected':'')+'>'+xe(label)+'</option>').join('')+'</select></label>'+
 (wiz.minimum==='custom'?'<label>MiB <input id="wMinCustom" class="input" style="width:105px" type="number" min="0" max="1000000000" step="1" required value="'+xe(wiz.customMin)+'" oninput="wSizeChange(this.value,true)"'+disabled+'></label><span id="wSizeError" role="alert" '+(wSizeValid()?'hidden':'')+'>'+t('wizard.min_error')+'</span>':'')+
 '</div><p>'+t('wizard.min_hint')+'</p>'
}
function wScope(){return JSON.stringify([$('targetInput').value.trim(),gameState(),wiz.minimum,wMinimum(state.ezVolume?.system),!!xo.selective,xo.min_age||0,xo.exclude||'',!!xo.adaptive,!!xo.calibrate12])}
function wPage(n){wInvalidate();if((n===2&&!wiz.scan)||(n===3&&!wiz.estimate)||(n===4&&!wiz.result))n=0;wiz.step=n;wiz.approved=false;wiz.stamp='';wPaint();$('guide13').scrollTop=0}
function wPro(tab){setUiMode('advanced');switchTab(tab)}
function wLab(n){if(!$('lab20').open)$('lab20').showModal();xrender(n)}
function wMethod(v){
 const c=collectConfig();labPolicy(c);
 const m=c.method;
 const reasons={
 safe:t('wizard.system_volume_uses_protected_ntfs_moves_only'),
 replace:t('wizard.data_volume_copy_checked_sha_256_before'),
 move:t('wizard.ntfs_cluster_moves_require_administrator_rights_block'),
 hybrid:t('wizard.hybrid_follows_saved_queue_method')};
 return [({safe:'V4 · System Safe',replace:'V1 · Replace',move:'V3 · NTFS Move',hybrid:'V2 · Hybrid'})[m],reasons[m],m]
}
function wBlock(){
 const r=wiz.scan,v=state.ezVolume,q=state.dryQueue;
 if(wiz.step===3&&(wiz.check?.error||wiz.check?.hold||wiz.check?.smart==='alarm'||wiz.check?.space===false||wiz.check?.game===false||wiz.check?.temp>=70||((v?.system||xo.selective)&&(wiz.check?.ntfs===false||wiz.check?.smart==='unknown'))))
 return t('wizard.cannot_confirm_refresh_review_checks_above');
 if(!r||!v?.guid||v.error||v.target!==$('targetInput').value.trim()||wiz.scope!==wScope()||wiz.guid!==v.guid||wiz.version!==state.dryQueueVer)
 return t('wizard.target_queue_changed_run_fresh_scan');
 if(xo.diagnostic)return t('wizard.diagnostics_only_writes_disabled');
 if(r.warning||r.stats?.errors||q?.stopped||q?.save_error)return t('wizard.warning_error_incomplete_scan_review_log_drive');
 if(r.count===0&&!r.stats?.scanned_files)return t('wizard.no_files_measured_check_exclusions_minimum_file');
 if(!r.count)return t('wizard.no_candidates_no_refresh_needed');
 if(!ezQueueMatches(v.target)||q.full4)return t('wizard.no_eligible_refresh_queue');
 if((v.system||xo.selective||q.safe||q.method==='move')&&!state.lastInitInfo?.admin)return t('wizard.restart_as_administrator_repeat_scan_ntfs_move');
 return ''
}
async function wChoose(){
 if(wiz.busy||state.running||wBlock()||queueBusy())return;
 wiz.busy=true;wiz.check=null;wiz.estimate=null;wPaint();
 try{
 const r=await api12().review_result('all',wiz.version,wiz.cap);
 if(!r.queue||r.id!==wiz.scan.id)throw Error(r.error||'Scan changed');
 syncDryQueue(r.queue,r.version);wiz.version=r.version;
 if(wBlock()||!r.queue.selected_count)throw Error(wBlock()||t('wizard.empty_selection'));
 const estimate=await api12().lab_estimate();
 const checked=await wCheck(wiz.version);
 if(wBlock()||!Number.isFinite(estimate.bytes))throw Error(wBlock()||'Queue changed');
 if(!checked||checked.error||checked.version!==wiz.version||checked.guid!==wiz.guid)throw Error(checked?.error||t('wizard.check_target_repeat_scan'));
 wiz.check=checked;
 const selected=r.selection;
 if(!selected||selected.count!==r.count||r.queue.count!==r.count||selected.count!==r.queue.selected_count||!Number.isFinite(selected.cost)||selected.cost<=0)throw Error('Invalid plan');
 wiz.estimate={...estimate,bytes:Math.max(estimate.bytes,selected?.cost||0),saved:selected.seconds,files:selected.estimated};wPage(3)
 }catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wPaint()}
}
function wCanWrite(){return !wBlock()&&wiz.step===3&&wiz.approved&&wiz.estimate&&wiz.check?.guid===wiz.guid&&wiz.check.version===wiz.version&&wiz.estimate.bytes<=wiz.cap*2**30&&state.dryQueue?.selected_count>0&&state.dryQueue.selected_count===state.dryQueue.count}
async function wStart(write){
 if(!wSizeValid()||wiz.busy||state.running||queueBusy()||state.uiMode!=='ez'||!state.ready)return;
 const v=state.ezVolume;
 if(!v?.guid||v.target!==$('targetInput').value.trim()||v.error||write&&!wCanWrite())return;
 wiz.busy=true;wPaint();
 try{
 setMode(write);
 if(state.applyMode!==write)return;
 await onStartClick();
 }catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wiz.approved=false;if(write&&!state.running)setMode(false);wPaint()}
}
function wBegan(c){
 wiz.check=null;wiz.readyCheck=null;wiz.details="";wiz.maps=null;wiz.effect=null;wiz.scanTarget=c.target;
 wiz.scan=null;wiz.result=null;wiz.approved=false;wiz.scope=wScope();wiz.guid=c.ez_guid;wiz.started=c.ez_defaults?'guide':'pro';wiz.threshold=c.threshold;wiz.step=c.apply?3:1;wiz.estimate=null;wiz.stamp=''
}
function wGraph(){
 const pts=state.points||[],bins=Array(160).fill(null),threshold=+wiz.threshold||+state.threshold||1;
 for(let i=0;i<pts.length;i++){
 const a=pts[i].avg;if(!Number.isFinite(a))continue;
 const j=Math.floor(i*160/pts.length);bins[j]=Math.min(bins[j]??Infinity,a)
 }
 const peak=Math.max(1,threshold,...bins),y=a=>140-a/peak*125;
 return '<svg class="wLive" viewBox="0 0 640 150" preserveAspectRatio="none">'+[15,46,77,108,140].map(h=>'<path stroke="var(--border)" d="M0 '+h+'H640"/>').join('')+
 '<path stroke="var(--amber)" stroke-dasharray="6 4" d="M0 '+y(threshold)+'H640"/>'+bins.map((a,i)=>a===null?'':'<rect x="'+(4*i)+'" y="'+y(a)+'" width="3" height="'+Math.max(1,140-y(a))+'" fill="'+(a<threshold?'var(--amber)':'var(--accent)')+'"><title>'+Math.round(a)+' MB/s</title></rect>').join('')+'</svg><div class="wTiles">'+bins.map(a=>'<i style="background:'+(a===null?'var(--border)':a<threshold?'var(--amber)':'var(--green)')+'"></i>').join('')+'</div><p>'+t('wizard.minimum_avg_per_group_scan_order_amber')+' · '+threshold+' MB/s</p>'+(wiz.live?'<p>'+xe(wiz.live)+'</p>':'')
}
function wPaint(){
 if(state.uiMode!=='ez')return;
 wInvalidate();
 const v=state.ezVolume,target=$('targetInput').value.trim(),valid=v?.guid&&!v.error&&v.target===target;
 const ds=state.lastDrives||[],d=ds.find(x=>v?.root&&normDriveVal(x.drive)===normDriveVal(v.root))||{};
 const r=wiz.scan,q=state.dryQueue,st=state.lastStats||{},active=state.running;
 const step=active?(state.applyMode?3:1):wiz.step;
 const stamp=JSON.stringify([step,wiz.live,wiz.progress,wiz.waiting,wiz.cap,active&&st.current_c,active&&st.peak_c,state.lang,valid,v?.error,target,ds.map(x=>[x.drive,x.temp_c,x.health_pct,x.free_gb]),v?.calibration,gameState(),xo.diagnostic,xo.selective,xo.adaptive,xo.calibrate12,state.dryQueueVer,wiz.busy,active,state.ready,state.paused,wiz.approved,active&&state.graphVer,active&&[st.scanned_bytes,st.refreshed_bytes,$('progLeft').textContent,$('statusMsg').textContent,$('statusFile').textContent,$('progRight').textContent],wiz.result?.id,r?.id]);
 if(stamp===wiz.stamp)return;
 const B=(label,action,primary=false,off=false)=>xbtn(label,action,primary?'btn btn-primary':'btn',off||wiz.busy);
 const lab=(n,l)=>B(l,'wLab('+n+')'),pro=(n,l)=>B(l,"wPro('"+n+"')");
 const card=(h,s)=>'<div class="wCard"><h3>'+h+'</h3>'+s+'</div>';
 const note=(s,w=false)=>'<div class="wNote '+(w?'wAlert':'')+'">'+s+'</div>';
 const stats=rows=>'<div class="wStats">'+rows.map(([k,a])=>'<div><b>'+xe(a)+'</b>'+k+'</div>').join('')+'</div>';
 const gib=a=>((a||0)/2**30).toFixed(2)+' GiB',tools=(...a)=>'<div class="wTools">'+a.join('')+'</div>';
 const names=[t('wizard.target'),t('wizard.scan'),t('wizard.findings'),t('wizard.refresh'),t('wizard.result')];
 const path='<div class="wPath">'+xe(target)+'</div>';
 const again=B(t('wizard.new_scan'),'wPage(0);wReady()');
 const cap='<label>'+t('wizard.write_cap')+' (1–120 GiB) <input class="input" type="number" min="1" max="120" step="1" id="wCap" style="width:82px" value="'+wiz.cap+'" '+(wiz.busy?'disabled':'')+' onchange="wCap(this.value)"></label>';
 const exportBtn=id=>B(t('wizard.export_html'),"wExport("+id+".id)");
 const currentTemp=Object.hasOwn(st,'current_c')?st.current_c:d.temp_c;
 const speed=state.lastProgress?.speed_mb_s;
 const fromPrior=!state.applyMode&&wiz.reference>st.scanned_bytes&&speed>0&&st.scanned_bytes>=64*2**20;
 const eta=fromPrior?(wiz.reference-st.scanned_bytes)/(speed*1e6):state.lastProgress?.eta_s;
 const temp=n=>n>0?n+' °C':'—';
 const steps='<div class="wSteps">'+names.map((n,i)=>'<button class="'+(step===i?'now':'')+'" '+(active||wiz.busy||i===step||![true,false,!!r,!!wiz.estimate&&!!r,!!wiz.result][i]?'disabled':'')+' onclick="wPage('+i+')"><b>'+(i+1)+'</b>'+n+'</button>').join('')+'</div>';
 let body='',title='',side='';
 if(active){
 title=xe($('statusMsg').textContent||names[step]);
 const w=$('progBar').style.width;
 body=card(t('wizard.operation_progress'),stats([[t('wizard.read'),gib(st.scanned_bytes)],[t('wizard.slow'),st.cold_files||0],[t('logOk'),gib(st.refreshed_bytes)],[t('logErr'),st.errors||0]])+
 '<div class="wLine"><i style="width:'+(/^[\d.]+%$/.test(w)?w:'0%')+'"></i></div>'+xe($('progLeft').textContent)+' · '+xe($('progRight').textContent)+'<div class="wPath">'+xe($('statusFile').textContent)+'</div>'+tools(B($('btnPause').textContent,"$('btnPause').click()",false,$('btnPause').disabled),B(t('btnStop'),"$('btnStop').click()",false,$('btnStop').disabled),pro('console',t('wizard.log_pro'))));
 body+=card(t('wizard.measurements'),stats([[t('wizard.latest_temperature'),temp(currentTemp)],[t('wizard.peak_temperature'),temp(st.peak_c)],[fromPrior?t('wizard.based_previous_scan'):t('wizard.remaining'),formatEta(eta)||'—']])+wCoverage(st,target));
 side=card(t('wizard.read_mb_s'),wGraph())
 }else if(step===0){
 title=wiz.progress|| (wiz.busy&&xo.calibrate12?t('wizard.calibrating_read_speed'):t('wizard.what_would_you_like_check'));
 const disks=ds.map((x,i)=>'<button class="wDrive '+(x===d?'now':'')+'" '+(wiz.busy?'disabled':'')+' onclick="selectDrive(state.lastDrives['+i+'].drive)"><b>'+xe(x.drive)+'　'+xe(x.temp_c??'–')+' °C</b><small>'+xe(x.model)+'</small><div class="wLine"><i style="width:'+Math.min(100,Math.max(0,+x.used_pct||0))+'%"></i></div>'+t('wizard.free')+' '+xe(x.free_gb)+' GiB<br>'+t('dtLblHealth')+' '+xe(x.health_pct??'–')+' %</button>').join('');
 body=card(t('wizard.drive_folder'),'<div class="wDrives">'+disks+'</div>'+tools(B(t('wizard.choose_folder'),'browseFolder()'),B(t('wizard.reload_drives'),'refreshDrives()'),B(t('wizard.last_scan'),'wHistory()'))+path+
 (gameRoot?note(t('wizard.game_mode_folders')+gameRoots.length+(gameArchives?t('wizard.archives_only'):'')+tools(B(t('wizard.clear_game_selection'),'clearGames()'))):'')+
 (valid?wSizePicker(v.system):'')+
 '<div class="wTask">'+B(t('wizard.start_scan'),'wStart(false)',true,!valid||!state.ready||!wSizeValid()).replace('<button','<button id="wScanStart"')+B('Quick Scan','quickOpen()',false,!valid)+B(t('wizard.game_library'),'openGames()')+lab(14,'Benchmark')+'</div>'+
 (wiz.waiting?xbtn(t('wizard.stop_waiting'),'wiz.waiting=false','btn btn-danger'):'')+
 '<p>'+t('wizard.scan_measures_eligible_files_builds_queue_quick')+'</p>');
 const profile=valid?ezProfile(v):null;
 if(valid){let cfg=collectConfig();cfg.apply=false;cfg.method=v.system?'safe':'replace';labPolicy(cfg);
 const why=cfg.method==='safe'?t('wizard.windows_volume_v4_fixed_safeguards'):cfg.method==='move'?t('wizard.selective_block_refresh_enabled_v3'):t('wizard.data_volume_v1_copy_verification');
 side=card(t('wizard.why_these_settings'),note(why)+(xo.calibrate12?note(t('wizard.sample_will_be_measured_before_scan_threshold')):'')+stats([['AVG',profile.threshold+' MB/s'],['P5',Math.round(profile.threshold*.6)+' MB/s']])+'<p>'+xe(profile.label)+(xo.adaptive?t('wizard.adaptive_baseline'):'')+' · '+t('wizard.block')+' 16 MiB</p>'+
 (xo.diagnostic?note(t('wizard.diagnostics_only_refresh_disabled'),true):'')+
 (d.temp_c>=60?note(t('wizard.let_drive_cool_before_calibrating'),true):'')+
 (v.system&&!state.lastInitInfo?.admin?note(t('wizard.scan_available_v4_refresh_requires_elevation'),true):'')+
 (wiz.probe?note(xe(wiz.probe)):'')+
 tools(xo.calibrate12?B(t('wizard.test_calibration'),'wPreview()'):'' ,lab(0,t('wizard.calibration_settings')))+
 wDetails(t('wizard.which_test'),t('wizard.scan_builds_file_queue_quick_scan_samples'))+
 wChecklist(wiz.readyCheck,false)+tools(B(t('wizard.check_again'),'wReady()'),lab(1,'SMART'),lab(12,t('wizard.connection'))))
 }else side=note(xe(v?.error||t('wizard.checking_target_volume')),!!v?.error);
 body+='<div class="wExtras">'+[
 [6,t('wizard.latency_lba'),t('wizard.where_do_reads_stall')],
 [7,t('wizard.file_age'),t('wizard.are_older_files_slower')],
 [10,t('wizard.v1_v4_results'),t('wizard.did_earlier_refreshes_help')]
 ].map(([n,h,p])=>'<button class="wDrive" onclick="wLab('+n+')"><strong>'+h+' ↗</strong><span>'+p+'</span></button>').join('')+'</div>';
 if(q?.count)side+=note(t('wizard.saved_queue')+' · '+xe(q.count)+' · '+xe(q.target)+tools(pro('queue',t('wizard.review_pro'))))

 }else if(step===2&&r){
 const stop=wBlock(),a=r.stats||{};
 title=stop&&!r.count&&!r.warning&&!a.errors&&a.scanned_files?t('wizard.no_slow_files_scope'):stop?t('wizard.review_results_first'):t('wizard.scan_summary');
 body=card(t('wizard.scan_results'),path+stats([[t('wizard.read'),gib(a.scanned_bytes)],[t('wizard.slow_files'),r.count],[t('wizard.estimated_writes'),gib(r.selection?.cost)],[t('wizard.peak_temperature'),temp(a.peak_c)]])+wGraph()+wCoverage(a,target));
 side=card(t('wizard.next_step'),(stop?note(xe(stop),!!r.count):note(t('wizard.refresh_includes_every_slow_file_found_by'))+cap+wSelection(r))+
 tools(exportBtn('wiz.scan'),B(shareLabel153(),'openCommunity153(wiz.scan)'))+
 tools(again,pro('queue',t('wizard.manual_selection_pro')),lab(7,t('wizard.age_files')),lab(8,t('wizard.coverage')),pro('console',t('wizard.log'))))
 }else if(step===3&&wiz.estimate){
 title=t('wizard.review_before_writing');
 const e=wiz.estimate,block=wBlock(),[method,why]=wMethod(v);
 body=card(xe(method),path+note(xe(why))+stats([[t('wizard.selected'),q.selected_count],[t('wizard.estimated_write'),gib(e.bytes)],[t('wizard.write_cap'),wiz.cap+' GiB'],[t('wizard.estimated_time'),e.seconds?Math.ceil(e.seconds/60)+' min':'—']])+
 (e.files?note(t('wizard.possible_saving_per_read_threshold_reached')+' · '+e.saved.toFixed(1)+' s · '+e.files+' / '+q.selected_count):'')+
 tools(B(t('wizard.back_scan_results'),'wPage(2)'),lab(9,t('wizard.write_budget')),pro('queue',t('wizard.queue_pro'))));
 side=card(t('wizard.protect_your_data'),'<p>'+t('wizard.sha_256_verification_70_c_thermal_limit')+'</p>'+
 (v?.system?note(t('wizard.windows_checks_optional_restore_point_follow_restore')):'')+

 wChecklist(wiz.check,true)+tools(B(t('wizard.repeat_checks'),'wRecheck()'))+
 wDetails(t('wizard.when_are_checks_performed'),t('wizard.plan_time_snapshot_application_validates_target_again'))+
 (block||e.bytes>wiz.cap*2**30?note(xe(block||t('wizard.above_limit_reduce_selection_pro_scan_smaller')),true)+again:
 '<label><input id="wBackup" type="checkbox" '+(wiz.approved?'checked':'')+' onchange="wiz.approved=this.checked;wPaint()"> '+t('wizard.i_backed_up_important_data_checked_target')+'</label>'+B(t('wizard.continue_confirmation'),'wStart(true)',true,!wCanWrite())+tools(lab(1,'SMART'))))
 }else if(step===4&&wiz.result){
 title=t('wizard.refresh_result');
 const a=wiz.result.data?.stats||{},ef=wiz.effect;
 const speeds=ef?.before_avg>0&&ef.after_avg>0?stats([[t('wizard.before'),Math.round(ef.before_avg)+' MB/s'],[t('wizard.after'),Math.round(ef.after_avg)+' MB/s'],[t('wizard.ratio'),(ef.after_avg/ef.before_avg).toFixed(2)+'×'],[t('wizard.saving_per_read'),ef.saved_seconds.toFixed(2)+' s']])+'<p>'+t('wizard.verified_pairs_only')+' · '+ef.paired+' · '+gib(ef.paired_bytes)+'</p>':'';
 body=card(xe(wiz.result.data?.status||names[4]),stats([[t('logOk'),gib(a.refreshed_bytes)],[t('logErr'),a.errors||0]])+speeds+(wiz.effect?panel12({...wiz.effect,id:wiz.result.id}):note(t('wizard.comparison_unavailable_check_log'))));
 body+=wiz.maps?card(t('wizard.comparison'),wMaps(wiz.maps).replace('<details ','<details open ')||t('wizard.no_matched_blocks')):'';
 side=(wiz.details?card(t('wizard.details_warnings'),wiz.details):'')+card(t('wizard.confirm_gain'),'<p>'+t('wizard.caching_can_affect_immediate_results_rechecking_verifies')+'</p>'+tools(exportBtn('wiz.result'),B(shareLabel153(),'openCommunity153(wiz.result,wiz.effect)'),B(t('wizard.compare_maps'),'openMaps12(wiz.result.id,false)',true),lab(10,t('wizard.results_v1_v4')),pro('console',t('wizard.log')),again,B(t('wizard.finish'),'wReset();wRefresh()')))
 }else{title=t('wizard.operation_finished');body=note(xe($('statusMsg').textContent))+tools(again,pro('console',t('wizard.log')))}
 const openDetails=Array.from($('guide13').querySelectorAll('details')).map(x=>x.open),samePage=$('guide13').dataset.step===String(step);
 $('guide13').dataset.step=step;
 $('guide13').innerHTML='<div>'+steps+'<div class="wTitle">'+title+'</div><div class="wSplit"><div>'+body+'</div><div>'+side+'</div></div></div>';wiz.stamp=stamp;
 if(samePage)$('guide13').querySelectorAll('details').forEach((el,i)=>{if(i<openDetails.length)el.open=openDetails[i]})
}
