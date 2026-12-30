let mapKind='share12',mapSize=512,mapZoom=1;
let calSeq12=0, verifiedRun12='';
function openMaps12(id,checked){
 xr=id; mapKind='share12';xc=-1;xq='';verifiedRun12=checked?id:'';
 if(state.uiMode==='ez')setUiMode('advanced');
 switchTab('heatmap');
}
$('blockMbInput').addEventListener('change',calibratedHint12);
function shareColor12(v){
 return ['#36c995','#81c868','#e2c34b','#ed8e44','#e45058','#a672e2'][[1,5,15,40,75].filter(x=>v>=x).length]
}
function diffColor12(v){return v>0?'#35bf97':v<0?'#f06770':'#8c99aa'}
function calibratedHint12(){
 const box=$('cal12'),api=window.pywebview?.api,seq=++calSeq12;
 if(!box)return;
 box.replaceChildren();
 if(!xo.calibrate12||!api?.calibration||state.running||full4Active())return;
 const target=$('targetInput').value.trim(),block=+$('blockMbInput').value;
 api.calibration(target,block).then(p=>{
   if(seq!==calSeq12||target!==$('targetInput').value.trim()||block!==+$('blockMbInput').value)return;
   if(!p?.avg){
     box.textContent=t('heatmap.calibration_awaiting_stable_scan');
     return
   }
   const btn=document.createElement('button');btn.className='btn btn-sm';
   btn.textContent=t('heatmap.apply')+' '+p.avg+' MB/s';
   btn.title='P90 '+p.reference+' · '+t('heatmap.median')+' '+p.median+' MB/s · n='+p.count;
   btn.onclick=()=>{
     if(state.running||target!==$('targetInput').value.trim()||block!==+$('blockMbInput').value||full4Active())return;
     manualProfile=true;$('thresholdInput').value=String(p.avg);updateP5();scheduleSaveConfig();showProfile()
   };
   box.append(btn,document.createTextNode('  P5 '+p.p5+' · '+p.count+' '+t('heatmap.samples')))
 }).catch(()=>{})
}
function panel12(e){
 if(!e)return '';
 const counts=[['recovered',t('heatmap.recovered'),'#36c995'],['improved',t('heatmap.improved'),'#dfbc4c'],
 ['mismatch',t('heatmap.sha_256_mismatch'),'#f06770'],['slow',t('heatmap.still_slow'),'#f06770'],['regressed',t('heatmap.regressed'),'#b698e7'],['unknown',t('wizard.unknown'),'#8998ac']];
 const rows=e.details||[];
 const yes=e.verified>0;
 return '<section class="effect12"><div class="xline"><strong>'+t('heatmap.refresh_effectiveness')+'</strong> '+
 (e.eligible?xbtn(t('heatmap.verify_refreshed_files')+' · '+gib12(e.bytes)+' GiB','startVerification12(this.dataset.run)','btn btn-primary btn-sm',state.running).replace('<button ','<button data-run="'+xe(e.id)+'" '):'')+'</div>'+
 '<div class="score12">'+[[t('logOk'),e.total],['SHA-256',e.sha+' / '+e.total],[t('heatmap.allocation'),e.mapped?e.allocation+' / '+e.mapped:'—'],
 [t('heatmap.immediate'),e.gain==null?'—':(e.gain>0?'+':'')+e.gain+' %'],[t('heatmap.rechecked'),e.verified+' / '+e.total],
 [t('heatmap.checks_30_days'),e.longterm||'—']].map(([name,value])=>'<div>'+name+'<b>'+value+'</b></div>').join('')+'</div>'+
 (yes?'<div class="strip12">'+counts.map(([k,,col])=>'<i style="background:'+col+';flex:'+e[k]+'"></i>').join('')+'</div>':'<p>'+t('heatmap.lasting_improvement_has_not_yet_been_confirmed')+'</p>')+
 '<div class="xline">'+counts.map(([k,caption,c])=>'<span><i style="color:'+c+'">●</i> '+caption+' '+e[k]+'</span>').join(' · ')+'</div>'+
 (e.mismatch?'<p style="color:var(--red)">'+t('heatmap.sha_256_mismatch')+' · '+e.mismatch+'</p>':'')+
 (e.failed?'<p style="color:var(--scope-warning,#ed955d)">'+t('heatmap.failed_checks_inspect_log')+' · '+e.failed+'</p>':'')+
 (e.changed_id?'<p>'+t('heatmap.new_id_after_replacement')+' · '+e.changed_id+'</p>':'')+
 (rows.length?'<details><summary>'+t('heatmap.file_results_first_200')+'</summary>'+xtable([t('heatmap.file'),t('wizard.before'),t('wizard.after'),t('heatmap.recheck'),t('hColStatus')],rows.map(r=>[xe(r[0]),...r.slice(1,4).map(n=>n==null?'—':xn(n)),(counts.find(x=>x[0]===r[4])||counts.find(x=>x[0]==='unknown'))[1]]))+'</details>':'')+'</section>'
}
async function startVerification12(id){
 if(state.running||!id)return;
 if(!await confirm131(t('heatmap.read_refreshed_files_verify_sha_256_again')))return;
 try{
  const r=await api12().verify_refresh(id);
 if(r.invalid)showToast(t('heatmap.skipped_invalid_records')+' · '+r.invalid,'warn');
  if(!r.ok)return showToast(r.error||'Busy','err');
  if($('review6').open)$('review6').close();
  showToast(t('heatmap.verification_started'),'ok')
 }catch(e){showToast(String(e),'err')}
}
function mapCanvas12(canvas,cells,delta,selected){
 const cols=Math.sqrt(cells.length*2), rows=cols/2, step=Math.max(6,Math.floor(896/cols));
 canvas.width=cols*step;canvas.height=rows*step;
 const g=canvas.getContext('2d');
 cells.forEach((v,i)=>{
   const x=i%cols*step,y=Math.floor(i/cols)*step;
   g.fillStyle=v?(delta?diffColor12(v[0]):shareColor12(v[0])):'#52617645';g.fillRect(x,y,step-1,step-1);
   if(i===selected){g.strokeStyle='white';g.strokeRect(x,y,step-1,step-1)}
 })
}
function drawPanels12(v){
 const canvases=document.querySelectorAll('#paired12 canvas');
 canvases.forEach((c,j)=>{
   const a=v.panels[j],cols=Math.sqrt(a.length*2);
   mapCanvas12(c,a,j===2,xc);
   const pick=e=>Math.floor(e.offsetY/c.clientHeight*cols/2)*cols+Math.floor(e.offsetX/c.clientWidth*cols);
   c.onmousemove=e=>{
     const i=pick(e);
     c.title='#'+i+' · '+v.panels.map((p,k)=>p[i]?p[i][0]+(k===2?' pp':' %'):'—').join(' / ')
   };
   c.onclick=e=>{const i=pick(e);if(a[i]){mapKind=['share12','after12','delta12'][j];xfilter(i)}}
 })
}
function exportPanels12(){
 const list=[...document.querySelectorAll('#paired12 canvas')];
 if(!list.length)return;
 const out=document.createElement('canvas'),g=out.getContext('2d');
 out.width=1980;out.height=460;g.fillStyle='#101926';g.fillRect(0,0,out.width,out.height);
 g.fillStyle='#ecf4ff';g.font='bold 22px Segoe UI';g.fillText('SSD Gentle Refresh 15.0.3   /   '+t('heatmap.slow_data_by_original_position'),24,34);
 list.forEach((c,i)=>{g.fillText(c.previousElementSibling.textContent,24+655*i,76);g.drawImage(c,24+655*i,90,630,315)});
 g.font='18px Segoe UI';g.fillText(t('heatmap.percentage_points_green_improved_red_regressed_dark'),24,440);
 api12().save_png_data(out.toDataURL('image/png')).then(r=>hmNote(r.error||r.path||'PNG'))
}
async function historical12(other){
 try{
 const rid=xr;
 if(!other){$('history12').replaceChildren();return}
 const v=await api12().comparison12(rid,other,mapSize);
 if(xr!==rid||!$('history12')||$('other12').value!==other)return;
 $('history12').innerHTML=v.error?xe(v.error):'<p>'+t('heatmap.comparable_files')+' · '+v.matched+'</p>'+xtable([t('heatmap.file'),t('heatmap.earlier'),t('wizard.selected'),'Δ %'],v.changes.map(r=>r.map(xe)))
 }catch(e){failure131(e)}
}
function comparisonHtml12(v,d){
 const e=d?.effect;
 const history=v.runs.filter(r=>r.id!==xr&&r.disk===v.run.disk&&r.mode==='DRY-RUN'&&r.ts<v.run.ts);
 let html=e?panel12({...e,id:xr}):'';
 if(e?.verified)html+='<p>'+xbtn(t('heatmap.immediately_after'),"openMaps12(xr,false)",'btn btn-sm',verifiedRun12!==xr)+' '+xbtn(t('heatmap.after_recheck'),"openMaps12(xr,true)",'btn btn-sm',verifiedRun12===xr)+'</p>';
 if(d?.panels?.[2].some(Boolean)){
   html+='<div class="xline"><b>'+t('heatmap.slow_data_original_file_positions')+'</b>'+xbtn('PNG','exportPanels12()')+'</div><div id="paired12">'+[t('wizard.before')+' %',(verifiedRun12===xr?t('heatmap.recheck'):t('wizard.after'))+' %',t('heatmap.change')+' · pp'].map(label=>'<div><b>'+label+'</b><canvas></canvas></div>').join('')+'</div><p>'+t('heatmap.matched_data_only_green_means_lower_share')+'</p>'
 }
 if(!e&&v.run.mode==='DRY-RUN'&&history.length)html+='<select class="input" id="other12" onchange="historical12(this.value)"><option value="">'+t('heatmap.compare_earlier_scan')+'</option>'+history.map(r=>'<option value="'+xe(r.id)+'">'+xd(r.ts)+' · '+xe(r.target)+'</option>').join('')+'</select><div id="history12"></div>';
 return html
}


function mapHtml(cells) {
 const modes={share12:[t('heatmap.slow_bytes'),'%'],after12:[t('legAfter'),'%'],delta12:[t('heatmap.change'),'pp'],avg12:[t('heatmap.average'),'MB/s'],p512:[t('heatmap.file_p5'),'MB/s'],speed:[t('heatmap.minimum'),'MB/s'],latency:[t('benchmark.latency'),'ms'],
 age:[t('heatmap.file_age'),t('heatmap.days')],slow:[t('heatmap.slow_blocks'),'%'],
 refresh:[t('heatmap.refreshed'),''],errors:[t('heatmap.read_errors'),''],gain:[t('heatmap.avg_change'),'%']};
 const menu=Object.entries(modes).map(([k,v])=>'<option value="'+k+'" '+(mapKind===k?'selected':'')+'>'+v[0]+'</option>').join('');
 const sizes=[512,2048,8192].map(n=>'<option '+(mapSize===n?'selected':'')+'>'+n+'</option>').join('');
 const band=[0,1,5,15,40,75].map(k=>'<span style="color:'+shareColor12(k)+'">■ '+k+'%</span>').join(' ');
 const legend={share12:band,after12:band,delta12:t('heatmap.green_improved_red_regressed'),avg12:'MB/s',p512:t('heatmap.lowest_file_p5'),speed:'<60% · <100% · ≥100%',latency:'≥20 · ≥5 · <5 ms',age:'≥365 · ≥90 · <90 d',slow:'≥50 · ≥10 · <10 %',gain:'<−5 · ±5 · >5 %',errors:t('legErr'),refresh:t('logOk')};
 const cols=Math.sqrt(mapSize*2);
 const buttons=cells.map((c,i)=>{
   let color='#8193a338';
   if(c){
     const [value,limit]=c;
     const rating={speed:value<limit*.6?0:value<limit?1:2,latency:value>=20?0:value>=5?1:2,
       age:value>=365?0:value>=90?1:2,slow:value>=50?0:value>=10?1:2,
       gain:value< -5?0:value<=5?1:2,errors:0,refresh:2};
     color=mapKind==='delta12'?diffColor12(value):['share12','after12'].includes(mapKind)?shareColor12(value):
       mapKind==='avg12'?'hsl(199 72% '+(24+Math.min(49,Math.log2(1+value)*3.3))+'%)':
       mapKind==='p512'?(value<limit*.6?'#ed775c':'#20b99a'):['#ef675c','#e6ac46','#22ae93'][rating[mapKind]];
   }
   return '<button title="#'+i+' · '+(c?c[0]+' '+modes[mapKind][1]+(c[2]?' · '+(c[2]/1048576).toFixed(2)+' MiB':''):'—')+'" style="background:'+color+';height:'+Math.max(6,Math.round(430/cols*mapZoom))+'px;'+(i===xc?'outline:2px solid currentColor':'')+'" '+(c?'onclick="xfilter('+i+')"':'disabled')+'></button>';
 }).join('');
 return '<div class="xline"><select class="input" style="width:auto" onchange="mapKind=this.value;xfilter(-1)">'+menu+'</select><select class="input" style="width:auto" onchange="mapSize=Number(this.value);xfilter(-1)">'+sizes+'</select>'+xbtn('−','zoomMap(-1)')+Math.round(mapZoom*100)+'%'+xbtn('+','zoomMap(1)')+' · '+legend[mapKind]+' · '+t('heatmap.grey_unknown')+'</div><div id="mapViewport" style="overflow:auto;max-height:42vh"><div id="xgrid" style="width:'+mapZoom*100+'%;grid-template-columns:repeat('+cols+',minmax(0,1fr));gap:2px">'+buttons+'</div></div>';
}
function zoomMap(delta){
 mapZoom=Math.min(4,Math.max(1,mapZoom+delta*.5));
 const grid=$('xgrid');
 grid.style.width=mapZoom*100+'%';
 for(const b of grid.children)b.style.height=Math.max(6,Math.round(430/Math.sqrt(mapSize*2)*mapZoom))+'px';
 const bar=$('mapViewport').previousElementSibling;
 for(const node of bar.childNodes)if(node.nodeType===3&&/^\d+%$/.test(node.textContent))node.textContent=mapZoom*100+'%';
}
function bindMap(){
 $('mapViewport').addEventListener('wheel',e=>{
   if(e.ctrlKey||e.shiftKey)return;
   e.preventDefault();zoomMap(Math.sign(-e.deltaY));
 },{passive:false});
}
