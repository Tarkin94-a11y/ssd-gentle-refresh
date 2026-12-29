function result131(p){
 if(!p?.ok){
 if(p?.reason==='hot')return t('benchmark.temperature_at_above_calibration_limit')+' · '+p.temp+' °C';
 if(p?.reason==='smart')return t('benchmark.smart_alarm_check_drive_health');
 const why={few:t('benchmark.too_few_large_files'),busy:t('benchmark.busy_drive'),options:t('benchmark.measurement_settings'),scope:t('benchmark.unsupported_target_block'),unstable:t('benchmark.unstable_low_readings'),changed:t('benchmark.drive_changed')};
 return t('benchmark.previous_threshold')+(why[p?.reason]||p?.error||t('benchmark.measurement_unavailable'))
 }
 return t('benchmark.calibration')+' · '+p.count+' × '+p.block+' MiB · '+t('benchmark.median')+' '+p.median+' · P90 '+p.reference+' · AVG '+p.avg+' · P5 '+p.p5+' MB/s · '+(p.confidence==='high'?t('benchmark.high_confidence'):t('benchmark.medium_confidence'))
}
async function auto131(){
 const cfg=collectConfig(),scope=wScope(),btn=$('btnProbeThresh');
 if(state.running||btn.disabled)return;
 if(xo.auto_block)return probeThreshold();
 btn.disabled=true;btn.textContent='…';
 try{
 const p=await api12().measure131(cfg,ezProfile({root:cfg.target.slice(0,2)+'\\'}).threshold);
 const valid=()=>!state.running&&state.uiMode!=='ez'&&scope===wScope()&&cfg.block_mb===$('blockMbInput').value&&!full4Active();
 if(!valid())return;
 $('cal12').textContent=result131(p);
 if(p.ok&&await openModal(t('benchmark.ssd_calibration'),result131(p),t('benchmark.use_threshold'))&&valid()){
  manualProfile=true;$('thresholdInput').value=String(p.avg);updateP5();scheduleSaveConfig()
 }
 }catch(e){showToast(String(e),'err')}finally{btn.disabled=state.running||full4Active();btn.textContent='Auto'}
}
function plot131(c,d,prev,slot=-1){
 const g=c.getContext('2d'), w=1000,h=340,X=i=>72+i*(w-100)/511;
 g.textAlign='left';g.fillStyle='#0c1625';g.fillRect(0,0,w,h);
 const peak=Math.max(1,...d.curve,...(prev?.curve||[])),top=Math.ceil(peak/100)*100;
 const Y=v=>h-46-v/top*(h-110);
 g.font='15px Segoe UI';g.fillStyle='#eef6ff';
 g.fillText('Disk '+d.disk+'   /   '+(d.block/1024)+' KiB   /   '+d.benchmark+'   ·   '+d.status+'   ·   '+Math.round(d.avg)+' MB/s    P5 '+(d.p5??'–')+'    '+d.latency.toFixed(2)+' ms',18,25);
 for(let i=0;i<=4;i++){
  const y=Y(i*top/4),x=X(i*511/4);
  g.strokeStyle='#25394c';g.beginPath();g.moveTo(72,y);g.lineTo(w-28,y);g.moveTo(x,64);g.lineTo(x,h-46);g.stroke();
  g.fillStyle='#b2c7dc';g.textAlign='right';g.fillText(Math.round(top*i/4),64,y+5);
  g.textAlign=i===4?'right':'center';g.fillText((d.total/2**30*i/4).toFixed(1)+' GiB',x,h-17)
 }
 g.textAlign='left';
 function line(a,color,label,left){
  g.fillStyle=g.strokeStyle=color;g.fillText(label,left,49);g.beginPath();g.lineWidth=2;
  let gap=true;
  a.curve.forEach((v,i)=>{if(v==null){gap=true;return}
   if(gap)g.moveTo(X(i),Y(v));else g.lineTo(X(i),Y(v));
   g.fillRect(X(i)-1,Y(v)-1,2,2);gap=false
  });g.stroke()
 }
 if(prev)line(prev,'#f9b951',t('wizard.before')+' · '+Math.round(prev.avg)+' MB/s',310);
 line(d,prev?'#51dac5':'#57c6ff',t('benchmark.current')+' · MB/s',72);
 if(slot>=0&&Number.isFinite(d.curve[slot])){
  g.fillStyle='#ffbd4928';g.fillRect(X(slot)-9,64,18,h-110);
  g.fillStyle='#ffc264';g.beginPath();g.arc(X(slot),Y(d.curve[slot]),5,0,Math.PI*2);g.fill()
 }
}
let previous131=null;
function benchKey131(d){return JSON.stringify([d.guid,d.layout_id,d.vol_serial,d.total,d.sector,d.block,d.benchmark])}
let stopBenchmark151=null;
function cancelBenchmark151(){
 if(stopBenchmark151)stopBenchmark151();
 stopBenchmark151=null;
}
function benchmarkOffset15(d,i){
 const block=BigInt(d.block),total=BigInt(d.total),n=total/block;
 const count=n<512n?n:512n,step=512n*block;
 const request=(BigInt(i)*count+511n)/512n;
 return Number((d.benchmark==='sample'?(n-1n)*request/(count>1n?count-1n:1n):
  (BigInt(i)*total+step-1n)/step)*block);
}
async function benchmark131(b,gen){
 const api=api12(),root=$('targetInput').value.trim().replace(/^([a-z]:)$/i,'$1\\');
 let disposed=false;
 const valid=()=>!disposed&&gen===xgen&&$('lab20').open;
 const sameTarget=()=>normDriveVal($('targetInput').value)===normDriveVal(root);
 b.innerHTML='<h3>Benchmark · '+xe(root)+' · '+t('benchmark.read_only')+'</h3><p>'+
 t('benchmark.choose_drive_root_run_as_administrator_reads')+
 '</p><div class="xline"><select class="input" style="width:auto" id="bmSize">'+[64,128,256,512,1024,2048,4096,8192,16384].map(v=>'<option value="'+v+'" '+(v===8192?'selected':'')+'>'+(v<1024?v+' KiB':v/1024+' MiB')+'</option>').join('')+
 '</select><select id="bmMode" class="input" style="width:auto"><option value="sample">'+t('benchmark.sample')+'</option><option value="full">'+t('benchmark.full_disk')+'</option></select>'+
 '<button id="bmGo" class="btn btn-primary">Start</button><button id="bmPause" class="btn">'+t('benchmark.pause_resume')+'</button><button id="bmStop" class="btn">Stop</button></div>'+
 '<p id="bmStatus" role="status"></p><canvas id="bmChart" width="1000" height="340" style="width:100%;border-radius:10px;background:#0c1625"></canvas><p id="bmStats"></p><div class="xline"><button class="btn" id="bmPin" disabled>'+t('benchmark.save_as_before')+'</button><button class="btn" id="bmPng" disabled>PNG</button><span id="bmDelta"></span></div><p>'+
 t('benchmark.comparison_lasts_session_matching_device_mode_block')+'</p>';
 const canvas=$('bmChart'),regions=document.createElement('div'),layout=document.createElement('div');
 layout.id='bmLayout15';regions.id='bmRegions15';
 const graph=document.createElement('div'),paths=document.createElement('div');
 paths.id='bmPaths15';paths.setAttribute('aria-live','polite');
 canvas.before(layout);layout.append(graph,regions);graph.append(canvas,$('bmStats'));layout.after(paths);
 const hint=cs15('Po dokončení měření vyberte bod v grafu.','Select a point on the completed chart.');
 const heading=cs15('Nejpomalejší oblasti','Slowest regions');
 regions.innerHTML='<b>'+heading+'</b><small>'+hint+'</small>';
 const scale=Math.max(1,Math.min(4,window.devicePixelRatio||1));
 canvas.width=Math.round(1000*scale);canvas.height=Math.round(340*scale);
 const ctx=canvas.getContext('2d');
 ctx.setTransform(canvas.width/1000,0,0,canvas.height/340,0,0);
 canvas.tabIndex=0;canvas.setAttribute('role','slider');
 canvas.setAttribute('aria-label',cs15('Oblast grafu, výběr šipkami','Chart region, select with arrow keys'));
 canvas.setAttribute('aria-valuemin','0');canvas.setAttribute('aria-valuemax','511');
 canvas.setAttribute('aria-valuenow','0');canvas.setAttribute('aria-disabled','true');
 ctx.fillStyle='#a5b8d0';ctx.font='18px Segoe UI';ctx.textAlign='center';
 ctx.fillText(cs15('Po spuštění se zde zobrazí průběh čtení','Start a test to display read speeds'),500,170);
 let current=null,pending=false,selected=-1,request=0,timer,cycle=0,lastKey='',busy=false;
 stopBenchmark151=()=>{disposed=true;clearTimeout(timer);cycle++;request++;canvas.onjob15=null};
 const stale=cs15('Probíhá jiná úloha nebo se změnilo měření. Po dokončení vyber oblast znovu.','Another task is running or the measurement changed. Select the region again when idle.');
 const empty=cs15('Tato oblast nebyla změřena.','This region was not measured.');
 const base=d=>previous131&&benchKey131(previous131)===benchKey131(d)?previous131:null;
 async function inspect(slot){
  const d=current,seq=++request;
  if(!valid()||!d||d.status!=='OK')return;
  if(state.running||busy){paths.textContent=stale;return}
  if(!Number.isFinite(d.curve[slot])){paths.textContent=empty;return}
  canvas.setAttribute('aria-valuenow',String(slot));
  canvas.setAttribute('aria-valuetext',d.curve[slot]+' MB/s · '+(benchmarkOffset15(d,slot)/2**30).toFixed(2)+' GiB');
  selected=slot;
  plot131(canvas,d,base(d),slot);
  regions.querySelectorAll('button').forEach(el=>el.classList.toggle('chosen',+el.dataset.slot===slot));
  paths.textContent='…';
  try{
   const r=await api.benchmark_files15(d.stamp,slot);
   if(!valid()||seq!==request||current!==d)return;
   const note=cs15('Průnik s posledním skenem NTFS. Výběr ve frontě se nemění.','Overlap with the last NTFS scan. Queue selection is unchanged.');
   const missing=cs15('Chybí odpovídající mapa. Spusťte sken souborů se zapnutou historií na stejném svazku.','No matching map. Run a file scan with history enabled on this volume.');
   paths.innerHTML='<div class="xline"><b>'+xe(d.curve[slot])+' MB/s '+(r.first!=null?' · LBA '+xe(r.first)+' – '+xe(r.last):'')+'</b><div class="xline">'+
    xbtn(cs15('Sken souborů','File scan'),'page15(2)')+xbtn(t('tabQueueFmt',{n:state.dryQueue.count||0}),'reviewQueue15()')+'</div></div><small>'+
    (r.error?(r.error==='stale'?stale:r.error==='slot'?empty:missing):note+' '+xe(r.target)+(r.truncated?(r.map_partial?cs15(' · Neúplná mapa, výběr zakázán',' · Incomplete map, selection disabled'):cs15(' · Prvních 100 souborů, výběr zahrne všechny shody',' · First 100 files, selection includes all matches')):''))+'</small>';
   if(!r.error)paths.innerHTML+=r.paths.length?xtable([t('heatmap.file'),cs15('Překryv (KiB)','Overlap (KiB)')],r.paths.map(([p,n])=>[xe(p),xn(n/1024)])):cs15('V oblasti nejsou žádné soubory z mapy.','No indexed files in this region.');
   if(state.uiMode!=='ez'&&!xo.diagnostic&&!r.error&&r.can_select&&!r.map_partial&&r.paths.length&&ezQueueMatches(r.target)&&!state.running&&sameTarget()){
    const btn=document.createElement('button');
    btn.className='btn btn-primary';
    btn.textContent=cs15('Vybrat ve frontě jen soubory z oblasti','Select only matching queued files');
    btn.onclick=async()=>{
     btn.disabled=true;
     try{
      const version=state.dryQueueVer;
      const versionOK=()=>!xo.diagnostic&&seq===request&&valid()&&sameTarget()&&!state.running&&!state.starting&&!queueWrites&&version===state.dryQueueVer&&itemVersion===version&&ezQueueMatches(r.target);
      if(!await loadQueueTabInner()){
       if(valid())xnote(t('queue.review_updated_queue'));
       return
      }
      if(!valid())return;
      if(!versionOK())return xnote(t('queue.review_updated_queue'));
      const plan=await api.benchmark_files15(d.stamp,slot,true);
      if(!valid())return;
      if(!versionOK()||plan.version!==version||!plan.can_select||!Array.isArray(plan.disabled))
       return xnote(plan.map_partial?cs15('Neúplná mapa. Výběr se nezměnil.','Incomplete map. Selection unchanged.'):t('queue.review_updated_queue'));
      if(!plan.count)return xnote(cs15('V této oblasti není žádný soubor z fronty.','No queued file in this region.'));
      if(!await confirm131(cs15('Nahradit výběr ve frontě? ','Replace the current queue selection? ')+plan.target+' · '+plan.count+' / '+state.queueItems.length+' · '+gib12(plan.size)+' GiB'))return;
      if(!valid())return;
      if(!versionOK())return xnote(t('queue.review_updated_queue'));
      const disabled=new Set(plan.disabled);
      state.queueItems.forEach(it=>it.enabled=!disabled.has(it.path));
      if(!await persistQueueSelection('keep',{stamp:d.stamp,run_id:plan.run_id}))return;
      if(valid()&&seq===request&&sameTarget()){
       $('queueSearch').value='';
       restoreGames(state.dryQueue);
       $('targetInput').value=state.dryQueue.target;
       highlightActiveDrive();
       reviewQueue15()
      }
     }catch(e){if(valid())xnote(String(e))}finally{btn.disabled=false}
    };
    paths.append(btn)
   }
  }catch(e){if(valid()&&seq===request)paths.textContent=String(e)}
 }
 canvas.onclick=e=>{
  const x=e.offsetX*1000/canvas.clientWidth;
  if(x>=72&&x<=972)inspect(Math.round((x-72)*511/900))
 };
 canvas.onkeydown=e=>{
  if(!current||current.status!=='OK')return;
  const dir={ArrowLeft:-1,ArrowDown:-1,ArrowRight:1,ArrowUp:1,Home:1,End:-1}[e.key];
  if(!dir)return;
  e.preventDefault();
  let i=e.key==='Home'?0:e.key==='End'?511:selected+dir;
  while(i>=0&&i<512&&!Number.isFinite(current.curve[i]))i+=dir;
  if(i>=0&&i<512)inspect(i)
 };
 function listRegions(d){
  regions.innerHTML='<b>'+heading+'</b><small>'+hint+'</small>';
  const used=[];
  for(const [i,v] of Array.from(d.curve.entries()).filter(pair=>Number.isFinite(pair[1])).sort((a,b)=>a[1]-b[1])){
   if(used.some(k=>Math.abs(k-i)<6))continue;
   used.push(i);
   const button=document.createElement('button');
   button.dataset.slot=i;button.onclick=()=>inspect(i);
   button.innerHTML='<span>≈ '+(benchmarkOffset15(d,i)/2**30).toFixed(1)+' GiB</span><strong>'+Math.round(v)+' MB/s</strong>';
   regions.append(button);
   if(used.length===3)break;
  }
  if(used.length&&!busy&&!state.running)inspect(Number.isFinite(d.curve[selected])?selected:used[0]);
 }
 if(!/^[a-z]:\\$/i.test(root)){
  $('bmGo').hidden=true;
  $('bmStatus').textContent=cs15('V horní liště vyberte kořen disku.','Select a drive root in the top bar.');
 }
 $('bmPause').onclick=()=>api.toggle_pause('benchmark');
 $('bmStop').onclick=()=>api.stop_job('benchmark');
 $('bmPng').onclick=async()=>{const r=await api.save_png_data($('bmChart').toDataURL('image/png'));if(valid())xnote(r.error||r.path||'')};
 $('bmPin').onclick=()=>{if(current?.status==='OK'){previous131={...current,curve:current.curve.slice()};paint(current)}};
 function paint(d){
  if(![d.minimum,d.avg,d.maximum,d.latency,d.max_ms].every(Number.isFinite)||!Array.isArray(d.curve)||d.curve.some(v=>v!=null&&!Number.isFinite(v))){
   $('bmStats').textContent='—';$('bmDelta').textContent='';$('bmPin').disabled=true;return
  }
  current=d;
  const prev=previous131&&benchKey131(previous131)===benchKey131(d)?previous131:null;
  plot131(canvas,d,prev,selected);
  const key=d.stamp+'|'+d.status;
  canvas.setAttribute('aria-disabled',String(d.status!=='OK'||busy));
  if(key!==lastKey){
   lastKey=key;
   if(d.status==='OK')listRegions(d)
  }
  $('bmPin').disabled=d.status!=='OK';$('bmPng').disabled=false;
  $('bmStats').textContent='Min '+d.minimum.toFixed(1)+'   ·   AVG '+d.avg.toFixed(1)+'   ·   Max '+d.maximum.toFixed(1)+'   ·   P5 '+(d.p5??'–')+' MB/s   |   '+t('benchmark.latency')+' Ø '+d.latency.toFixed(3)+' / max '+d.max_ms.toFixed(2)+' ms';
  $('bmDelta').textContent=prev&&prev.stamp===d.stamp?t('benchmark.baseline_saved'):prev&&d.status==='OK'&&prev.avg>0&&Number.isFinite(d.avg/prev.avg)?'Δ AVG '+((d.avg/prev.avg-1)*100).toFixed(1)+' %':previous131&&!prev?t('benchmark.device_settings_differ'):''
 }
 async function refresh(){
  if(!valid())return;
  clearTimeout(timer);
  const tick=++cycle;
  const {data:d,active,busy:working}=await api.diag_view('benchmark');
  if(!valid()||tick!==cycle)return;
  const wasBusy=busy;
  busy=!!(working||active||state.running);
  canvas.setAttribute('aria-disabled',String(busy||d.status!=='OK'));
  if(busy&&!wasBusy&&!active){request++;paths.textContent=stale}
  if(wasBusy&&!busy&&d.status==='OK'&&current?.stamp===d.stamp&&lastKey===d.stamp+'|OK'){
   const first=regions.querySelector('button');
   if(first)inspect(selected>=0?selected:+first.dataset.slot)
  }
  const running=active&&!!d.benchmark;
  $('bmPause').disabled=$('bmStop').disabled=!running;
  $('bmGo').disabled=busy||pending;
  $('bmSize').disabled=$('bmMode').disabled=busy||pending;
  if(d.benchmark&&normDriveVal(d.target)===normDriveVal(root).slice(0,3)){
   if(!current&&d.block){$('bmSize').value=String(d.block/1024);$('bmMode').value=d.benchmark}
   $('bmStatus').textContent=d.target+' · Disk '+d.disk+' · '+d.status+' · '+percent131(d.done,d.goal||d.total,1)+' % · '+(d.done/2**30).toFixed(3)+' GiB'+(d.temp?' · '+d.temp+' °C':'');
   if(d.requests&&(d.status!=='OK'||lastKey!==d.stamp+'|'+d.status))paint(d)
   else if(!current){$('bmChart').getContext('2d').clearRect(0,0,1000,340)}
  }
  if(busy)timer=setTimeout(()=>refresh().catch(e=>{if(valid())xnote(String(e))}),550)
 }
 canvas.onjob15=()=>refresh().catch(e=>{if(valid())xnote(String(e))});
 $('bmGo').onclick=async()=>{
  if(pending)return;
  pending=true;$('bmGo').disabled=true;xnote('');
  try{
   const v=await api.diag_preview(root);
   if(!valid())return;
   if(!v.ok)return xnote(v.error);
   const k=+$('bmSize').value,m=$('bmMode').value;
   if(!await confirm131(t('benchmark.read_only_physical_disk')+v.info.disk+' · '+root+' · '+(v.info.total/2**30).toFixed(2)+' GiB · '+$('bmMode').selectedOptions[0].text+' · '+k+' KiB'))return;
   if(!valid()||normDriveVal($('targetInput').value)!==normDriveVal(root))return;
   const r=await api.diag_start(root,v.info,0,20,false,10000,0,false,m,k);
   if(!valid())return;
   if(!r.ok)return xnote(r.error);
   current=null;selected=-1;request++;regions.innerHTML='<b>'+heading+'</b><small>'+hint+'</small>';paths.textContent='';$('bmPin').disabled=$('bmPng').disabled=true;
   $('bmStatus').textContent='…';$('bmStats').textContent=$('bmDelta').textContent='';
   lastKey='';ctx.clearRect(0,0,1000,340);
  }catch(e){if(valid())xnote(String(e))}finally{pending=false;if(valid())await refresh()}
 };
 await refresh()
}
