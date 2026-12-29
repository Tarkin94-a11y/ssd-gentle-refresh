async function link12(b,gen){
 const d=await api12().link_view($('targetInput').value.trim());
 if(gen!==xgen)return;
 if(d.error){b.textContent=d.error;return}
 const link=(g,w)=>g?'Gen'+g+' ×'+(w||'?'):'—';
 const slow=['gen','width'].some(k=>d['pcie_cur_'+k]&&d['pcie_cur_'+k]<d['pcie_max_'+k]);
 b.innerHTML='<h3>'+xe(d.model||d.drive)+'</h3>'+xtable([t('wizard.connection'),t('diagnostics.detected_value')],
 [['Bus',d.bus_type],['Firmware',d.firmware],['PCIe',link(d.pcie_cur_gen,d.pcie_cur_width)],['PCIe max',link(d.pcie_max_gen,d.pcie_max_width)],['FS',d.fs_type],['Cluster B',d.cluster],[t('diagnostics.logical_physical_sector'),(d.logical_sector_b||'?')+' / '+(d.physical_sector_b||'?')],['TRIM',d.trim==null?'—':d.trim?'✓':'×'],['°C',d.temp_c],['SMART %',d.health_pct]].map(([k,v])=>[xe(k),xe(String(v??'—'))]))+
 (slow?'<p>⚠ '+t('diagnostics.current_link_below_reported_maximum_check_slot')+'</p>':'')+
 '<p>'+t('diagnostics.dash_means_unavailable_usb_bridges_may_limit')+'</p><details><summary>BitLocker</summary><pre>'+xe(d.bitlocker||'—')+'</pre></details>'
}


async function coverage12(b,gen,stamp=0){
 const root=normDriveVal($('targetInput').value);
 const r=await api12().survey_view(root,stamp);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 const d=r.item;
 if(!d){b.textContent=t('diagnostics.run_quick_scan_whole_disk_latency_lba');return}
 if(!Number.isFinite(d.total)||d.total<=0||!Number.isFinite(d.done)||!(d.sector>0)){b.textContent=t('diagnostics.incomplete_data');return}
 b.innerHTML='<select id="survey12" class="input">'+r.rows.map(([id,t,z,n,total,status])=>'<option value="'+id+'" '+(d.stamp===id?'selected':'')+'>'+xe(xd(t)+' · '+z/100+'% · '+gib12(n)+' GiB · '+status)+'</option>').join('')+'</select>'+
 '<p>'+t('diagnostics.pass_coverage')+' · '+percent131(d.done,d.total,3)+' % · '+gib12(d.done)+' / '+gib12(d.total)+' GiB · '+d.block/1048576+' MiB · '+xn(d.done/1000/d.elapsed_ms)+' MB/s</p>'+
 '<p>'+t('diagnostics.grey_unmeasured_blue_partial_green_complete_orange')+'</p>'+
 '<div style="display:grid;grid-template-columns:repeat(32,1fr);gap:2px">'+d.counts.map((n,i)=>{
 const full=Math.ceil((i+1)*d.total/512)-Math.ceil(i*d.total/512);
 return '<button data-region="'+i+'" title="'+percent131(n,full,2)+'%" style="cursor:pointer;height:14px;border:0;background:'+(!n?'#526078':d.cells[i]>d.limit?(r.slow[i]>1?'#e96168':'#ffb74d'):n<full?'#58aafa':'#43bfad')+'"></button>'
 }).join('')+'</div><p id="sector12"></p>'+
 (d.depth===10000&&d.layout_id&&d.done<d.total&&['Stop','Running'].includes(d.status)?'<button id="resume12" class="btn btn-primary">'+t('diagnostics.resume_full_read')+'</button>':'');
 $('survey12').onchange=()=>coverage12(b,++xgen,+$('survey12').value).catch(xnote);
 b.querySelectorAll('[data-region]').forEach(el=>el.onclick=()=>{
  const i=+el.dataset.region;
  $('sector12').textContent='LBA '+Math.floor(i*d.total/512/d.sector)+' – '+Math.floor((Math.ceil((i+1)*d.total/512)-1)/d.sector)+' · '+d.counts[i]+' B · MAX '+xn(d.cells[i])+' ms · '+t('diagnostics.last')+' '+xd(r.last[i])+' · '+t('diagnostics.above_limit')+' '+r.slow[i]+'/'+r.visits[i];
 });
 if($('resume12'))$('resume12').onclick=async()=>{
  const v=await api12().diag_preview(root);
  if(!v.ok)return xnote(v.error);
  if(!await confirm131(t('diagnostics.resume_from_last_saved_block')+' Disk '+d.disk+' · '+root))return;
  const z=await api12().diag_start(root,v.info,d.block/1048576,d.limit,d.retry,10000,d.stamp);
  if(z.ok)await xrender(6);else xnote(z.error)
 }
}


async function sample12(b,gen){
 const target=$('targetInput').value.trim(),api=api12();
 const ez=state.uiMode==='ez';
 const valid=()=>gen===xgen&&$('lab20').open;
 let profile;
 if(ez){
  b.textContent=t('target.checking_target');
  const volume=await api.ez_volume(target);
  if(!valid())return;
  if(volume.error||!volume.root||target!==$('targetInput').value.trim()){
   b.textContent=volume.error||t('diagnostics.check_target');return
  }
  profile=ezProfile(volume)
 }
 const threshold=ez?profile.threshold:Number($('thresholdInput').value.replace(',','.'));
 b.innerHTML='<h3>Quick Scan · '+xe(target)+'</h3><p>'+t('diagnostics.samples_by_file_size_age_read_only')+' '+xn(threshold)+' MB/s'+(profile?' · '+xe(profile.label):'')+'</p>'+
 '<div class="xline"><select id="qdepth" class="input"><option value="25">Quick 0.25%</option><option value="200">Standard 2%</option><option value="1000">Extended 10%</option></select><button class="btn btn-primary" id="qstart">Quick Scan</button><button class="btn" id="qpause">⏯</button><button class="btn" id="qstop">Stop</button></div><div id="qresults"></div>';
 async function poll(){
  if(!valid())return;
  const r=await api.quick_files('',25,threshold||1000);if(!valid())return;
  $('qstart').disabled=r.running;$('qstop').disabled=$('qpause').disabled=!r.running;
  const d=r.info;
  if(d.state)$('qresults').innerHTML='<p>'+xe(d.root)+' · '+xe(d.state)+' · '+d.read+' / '+d.eligible+' · '+gib12(d.bytes)+' GiB · '+t('diagnostics.slow_samples')+' '+d.slow+' · '+t('progress.skipped')+' '+d.skipped+'</p>'+
   (d.slow?t('diagnostics.run_regular_scan_folder_before_refresh'):'')+
   xtable([t('heatmap.file'),t('insights.days'),'Offset B',t('diagnostics.first_mb_s'),'MB/s'],d.rows.map(v=>[xe(v[0]),ages12[v[1]],v[2],v[3],v[4]]));
  if(r.running)setTimeout(()=>poll().catch(xnote),600)
 }
 $('qstart').onclick=async()=>{if(!target||!valid())return;if(target!==$('targetInput').value.trim())return xrender(13);const r=await api.quick_files(target,+$('qdepth').value,threshold,gameRoot,gameArchives,gameState());if(r.error)xnote(r.error);else poll().catch(xnote)};
 $('qpause').onclick=()=>api.toggle_pause('sample');$('qstop').onclick=()=>api.stop_job('sample');
 await poll()
}


function latencyChart(edges,series){
 const counts=series.map(([label,arr])=>arr.reduce((a,b)=>a+b,0));
 if(!counts.some(Boolean))return t('diagnostics.no_measurements');
 const colors=['#48b9ff','#48d6a1'];
 let html=series.map(([title],i)=>'<b style="color:'+colors[i]+'">'+xe(title)+' · '+counts[i]+'</b>').join(' &nbsp; ');
 return html+'<div style="display:grid;grid-template-columns:88px 1fr;gap:4px;padding-top:10px">'+
 [...edges,null].map((edge,j)=>'<span>'+(edge?'≤ '+edge:'> '+edges.at(-1))+' ms</span><div>'+series.map(([,arr],i)=>{
 const pct=100*arr[j]/(counts[i]||1);
 return '<div style="background:linear-gradient(to right,'+colors[i]+'55 '+pct+'%,transparent '+pct+'%);padding:0 6px">'+arr[j]+' · '+pct.toFixed(1)+'%</div>'
 }).join('')+'</div>').join('')+'</div>'
}
function diagPanel(b,gen){
 const api=window.pywebview.api;
 const root=$('targetInput').value.trim().replace(/^([a-z]:)$/i,'$1\\');
 let raw=false,partition=false,timer,seq=0;
 b.innerHTML='<h3>'+t('diagnostics.read_latency_lba_map')+'</h3>'+
 '<p>'+t('diagnostics.run_regular_scan_first_snapshot_precedes_moves')+'</p>'+
 '<div class="xline"><button class="btn" id="dfiles">'+t('diagnostics.files')+'</button><button class="btn" id="dpart">'+t('diagnostics.whole_partition')+'</button><button class="btn" id="draw">'+t('diagnostics.whole_disk')+'</button></div>'+
 '<div id="dopts" hidden><p id="dpartInfo" hidden>'+t('diagnostics.selected_partition_including_free_space_no_writes')+'</p><p id="dwholeInfo">'+t('diagnostics.reads_all_partitions_free_space_requires_administrator')+'</p>'+
 '<div class="xline"><b>'+xe(root)+'</b><select id="depth12" class="input"><option value="25">Quick 0.25%</option><option value="200">Standard 2%</option><option value="1000">Extended 10%</option><option value="10000">Full 100%</option></select><select class="input" style="width:auto" id="dblock">'+[0,1,2,4,8,16].map(n=>'<option value="'+n+'">'+(n?n+' MiB':'Auto')+'</option>').join('')+'</select><label><input id="dretry" type="checkbox" checked> '+t('diagnostics.retry_twice_above')+'</label><input class="input" style="width:76px" type="number" step="0.1" min="0.1" id="dlimit" value="20"> ms <button id="dstart" class="btn btn-primary">'+t('diagnostics.read_device')+'</button><button id="dpause" class="btn">'+t('benchmark.pause_resume')+'</button><button id="dstop" class="btn">Stop</button></div></div>'+
 '<p id="dmsg"></p><div id="dmap" style="display:grid;grid-template-columns:repeat(32,1fr);gap:2px"></div><div class="xline">LBA <input class="input" id="dlba" inputmode="numeric" style="width:160px"><button class="btn" id="dlookup">'+t('diagnostics.find_file')+'</button></div><div id="dpaths"></div><div id="dchart"></div>';
 const valid=()=>gen===xgen&&$('lab20').open;
 async function show(slot=-1,lba=''){
  clearTimeout(timer);
  const id=++seq,r=await api.diag_view(raw,slot,lba);
  if(!valid()||id!==seq)return;
  const d=raw&&(!!r.data.partition!==partition||(partition&&r.data.target!==root))?{}:r.data,p=r.pair;
  $('dopts').hidden=!raw;
  $('dpart').title=t('diagnostics.all_partition_sectors_no_other_partitions_refresh');
  $('dpartInfo').hidden=!partition;$('dwholeInfo').hidden=partition;
  $('depth12').disabled=partition||r.active;
  $('draw').disabled=$('dpart').disabled=r.active;
  $('dpart').classList.toggle('chosen',raw&&partition);
  $('dstart').textContent=partition?t('diagnostics.read_partition'):t('diagnostics.read_device');
  $('dstart').disabled=r.active;
  $('dpause').disabled=$('dstop').disabled=!r.active;
  $('dfiles').classList.toggle('chosen',!raw);$('draw').classList.toggle('chosen',raw&&!partition);
  $('dmsg').textContent=(raw&&d.total?(d.partition?t('diagnostics.partition'):t('diagnostics.disk')):'')+(d.target||'')+' '+(d.status||'')+(d.total?' · Disk '+d.disk+' · '+d.sector+' B/LBA':'')+(d.block?' · '+d.block/1048576+' MiB · '+t('diagnostics.retested')+' '+d.retests+' · '+t('diagnostics.recovered')+' '+d.recovered:'')+(raw&&d.total?' · '+(100*d.done/(d.goal||d.total)).toFixed(2)+'%':'')+(d.truncated?' · '+t('diagnostics.index_truncated'):'');
  if(raw&&d.done&&d.elapsed_ms)$('dmsg').textContent+=' · '+xn(d.done/1000/d.elapsed_ms)+' MB/s · '+t('diagnostics.coverage')+' '+percent131(d.done,d.total,3)+'% · '+d.slow+'/'+d.bins.reduce((a,b)=>a+b,0)+' > '+d.limit+' ms'+(d.slow?' · '+t('diagnostics.check_slow_areas_using_file_scan'):'');
  $('dmap').innerHTML=d.total?d.cells.map((ms,i)=>'<button data-slot="'+i+'" title="LBA '+Math.floor(i*d.total/d.cells.length/d.sector)+' · '+(ms===null?'—':ms+' ms')+'" style="height:12px;border:0;cursor:pointer;background:'+(ms===null?'#526078':ms<=2?'#43bfad':ms<=8?'#58aafa':ms<=20?'#f3bf52':'#f27070')+'"></button>').join(''):'';
  if(slot>=0||lba!=='')$('dpaths').innerHTML=r.error?'LBA ?':'LBA '+r.first+' – '+r.last+(r.paths.length?xtable(['LBA','LBA',t('heatmap.file'),'Offset B'],r.paths.map(row=>row.map(v=>xe(String(v)))))+(r.more?' …':''):' · '+t('diagnostics.no_indexed_file'));
  $('dchart').innerHTML=(d.total?'<p>'+t('diagnostics.cell_maximum')+' · 🟩 ≤2 · 🟦 ≤8 · 🟨 ≤20 · 🟥 >20 ms</p>':t('diagnostics.disk_layout_required_map'))+
   '<h3>'+t('diagnostics.read_latency_distribution')+'</h3>'+(d.bins?latencyChart(r.edges,[['Scan',d.bins]]):'—')+
   (!raw&&p.paired?'<h3>'+t('diagnostics.last_refresh')+' · '+xe(p.target)+' · '+p.paired+' × SHA · '+p.block/1048576+' MiB</h3>'+latencyChart(r.edges,[[t('wizard.before'),p.pre],[t('wizard.after'),p.post]]):'');
  if(r.active&&raw)timer=setTimeout(()=>{if(valid())show()},800)
 }
 function mode(value){raw=value;$('dpaths').textContent='';show()}
 $('dfiles').onclick=()=>mode(false);
 $('draw').onclick=()=>{if(partition)$('depth12').value='25';partition=false;mode(true)};
 $('dpart').onclick=()=>{partition=true;$('depth12').value='10000';mode(true)};
 $('dlookup').onclick=()=>show(-1,$('dlba').value.trim());
 $('dmap').onclick=e=>{if(e.target.dataset.slot!==undefined)show(+e.target.dataset.slot)};
 $('dpause').onclick=()=>api.toggle_pause(true);$('dstop').onclick=()=>api.stop_job(true);
 $('dstart').onclick=async()=>{
  const scope=partition;
  const v=await api.diag_preview(root);
  if(scope!==partition||!raw)return;
  if(!valid())return;
  if(!v.ok)return xnote(v.error);
  if(partition){
   if(!await confirm131(t('diagnostics.read_only_partition')+root+' · '+(v.info.length/2**30).toFixed(2)+' GiB · Disk '+v.info.disk+' · 100 %'))return;
  }else if(!await confirm131(t('diagnostics.read_across_device_including_other_partitions')+' '+$('depth12').value/100+'%'+'\nDisk '+v.info.disk+' · '+(v.info.total/2**30).toFixed(1)+' GiB · '+root))return;
  const result=await api.diag_start(root,v.info,+$('dblock').value,+$('dlimit').value,$('dretry').checked,partition?10000:+$('depth12').value,0,partition);
  if(!valid())return;
  if(!result.ok)xnote(result.error);else {partition=scope;mode(true)}
 };
 api.diag_view(true).then(r=>{if(valid()&&!seq){partition=!!(r.active&&r.data?.partition);if(partition)$('depth12').value='10000';mode(r.active)}})
}
