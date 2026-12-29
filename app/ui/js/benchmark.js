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
function plot131(c,d,prev){
 const g=c.getContext('2d'), w=c.width,h=c.height,X=i=>72+i*(w-100)/511;
 g.fillStyle='#0c1625';g.fillRect(0,0,w,h);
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
 line(d,'#51dac5',t('benchmark.current')+' · MB/s',72)
}
let previous131=null;
function benchKey131(d){return JSON.stringify([d.guid,d.layout_id,d.vol_serial,d.total,d.sector,d.block,d.benchmark])}
async function benchmark131(b,gen){
 const api=api12(),root=$('targetInput').value.trim().replace(/^([a-z]:)$/i,'$1\\');
 const valid=()=>gen===xgen&&$('lab20').open;
 b.innerHTML='<h3>Benchmark · '+xe(root)+' · '+t('benchmark.read_only')+'</h3><p>'+
 t('benchmark.choose_drive_root_run_as_administrator_reads')+
 '</p><div class="xline"><select class="input" style="width:auto" id="bmSize">'+[64,128,256,512,1024,2048,4096,8192,16384].map(v=>'<option value="'+v+'" '+(v===8192?'selected':'')+'>'+(v<1024?v+' KiB':v/1024+' MiB')+'</option>').join('')+
 '</select><select id="bmMode" class="input" style="width:auto"><option value="sample">'+t('benchmark.sample')+'</option><option value="full">'+t('benchmark.full_disk')+'</option></select>'+
 '<button id="bmGo" class="btn btn-primary">Start</button><button id="bmPause" class="btn">'+t('benchmark.pause_resume')+'</button><button id="bmStop" class="btn">Stop</button></div>'+
 '<p id="bmStatus" role="status"></p><canvas id="bmChart" width="1000" height="340" style="width:100%;border-radius:10px;background:#0c1625"></canvas><p id="bmStats"></p><div class="xline"><button class="btn" id="bmPin" disabled>'+t('benchmark.save_as_before')+'</button><button class="btn" id="bmPng" disabled>PNG</button><span id="bmDelta"></span></div><p>'+
 t('benchmark.comparison_lasts_session_matching_device_mode_block')+'</p>';
 let current=null,pending=false;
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
  plot131($('bmChart'),d,prev);
  $('bmPin').disabled=d.status!=='OK';$('bmPng').disabled=false;
  $('bmStats').textContent='Min '+d.minimum.toFixed(1)+'   ·   AVG '+d.avg.toFixed(1)+'   ·   Max '+d.maximum.toFixed(1)+'   ·   P5 '+(d.p5??'–')+' MB/s   |   '+t('benchmark.latency')+' Ø '+d.latency.toFixed(3)+' / max '+d.max_ms.toFixed(2)+' ms';
  $('bmDelta').textContent=prev&&prev.stamp===d.stamp?t('benchmark.baseline_saved'):prev&&d.status==='OK'&&prev.avg>0&&Number.isFinite(d.avg/prev.avg)?'Δ AVG '+((d.avg/prev.avg-1)*100).toFixed(1)+' %':previous131&&!prev?t('benchmark.device_settings_differ'):''
 }
 async function refresh(){
  if(!valid())return;
  const {data:d,active}=await api.diag_view('benchmark');
  if(!valid())return;
  const running=active&&!!d.benchmark;
  $('bmPause').disabled=$('bmStop').disabled=!running;
  $('bmGo').disabled=active||pending;
  if(d.benchmark){
   $('bmStatus').textContent=d.target+' · Disk '+d.disk+' · '+d.status+' · '+percent131(d.done,d.goal||d.total,1)+' % · '+(d.done/2**30).toFixed(3)+' GiB'+(d.temp?' · '+d.temp+' °C':'');
   if(d.requests)paint(d)
   else if(!current){$('bmChart').getContext('2d').clearRect(0,0,1000,340)}
  }
  if(active)setTimeout(()=>refresh().catch(e=>xnote(String(e))),550)
 }
 $('bmGo').onclick=async()=>{
  if(pending)return;
  pending=true;$('bmGo').disabled=true;xnote('');
  try{
   const v=await api.diag_preview(root);
   if(!valid())return;
   if(!v.ok)return xnote(v.error);
   const k=+$('bmSize').value,m=$('bmMode').value;
   if(!await confirm131(t('benchmark.read_only_physical_disk')+v.info.disk+' · '+root+' · '+(v.info.total/2**30).toFixed(2)+' GiB · '+$('bmMode').selectedOptions[0].text+' · '+k+' KiB'))return;
   const r=await api.diag_start(root,v.info,0,20,false,10000,0,false,m,k);
   if(!valid())return;
   if(!r.ok)return xnote(r.error);
   current=null;$('bmPin').disabled=$('bmPng').disabled=true;
   $('bmStatus').textContent='…';$('bmStats').textContent=$('bmDelta').textContent='';
   $('bmChart').width=1000;
  }catch(e){xnote(String(e))}finally{pending=false;if(valid())await refresh()}
 };
 await refresh()
}
