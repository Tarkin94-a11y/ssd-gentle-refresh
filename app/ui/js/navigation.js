// Route the Pro screens through the original controls and Lab renderers.
let current15=2;
const cs15=(cs,en)=>state.lang==='cs'?cs:en;
const icons15=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M3 19V5M3 19h18M6 14l5-6 4 4 6-8','M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6','M20 10a8 8 0 1 0-1 7M20 4v6h-6','M3 4h18v16H3zM9 4v16M15 4v16M3 12h18','M7 6h10q4 0 5 12-1 4-6-2H8q-5 6-6 2Q3 6 7 6M6 11h5M8.5 8.5v5M16 12h.2M18 10h.2','M4 10a8 8 0 1 1 1 7M4 4v6h6M12 7v5l3 2','M3 6h5m4 0h9M3 12h11m4 0h3M3 18h4m4 0h10M8 4h4v4H8zM14 10h4v4h-4zM7 16h4v4H7z','M8 3h8M10 3v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8'];
const labPage15=8;
const groups15=[[12],[13,6],[7,8],[9,3],[],[11],[1,10],[0,2,5,4]];
function icon15(i){
 return '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="'+icons15[i]+'"/></svg>';
}
function init15(){
 const lab=$('lab20');
 document.querySelector('.app').append(lab);
 for(const nav of [$('nav15'),$('xnav')]){
  nav.addEventListener('keydown',e=>{
   const keys=['ArrowLeft','ArrowRight','Home','End'];
   if(!keys.includes(e.key)||e.altKey||e.ctrlKey||e.metaKey)return;
   const buttons=[...nav.querySelectorAll('button')].filter(b=>!b.disabled&&!b.hidden);
   const i=buttons.indexOf(e.target);
   if(i<0)return;
   e.preventDefault();
   const dest=e.key==='Home'?0:e.key==='End'?buttons.length-1:(i+(e.key==='ArrowRight'?1:-1)+buttons.length)%buttons.length;
   buttons[dest].focus()
  })
 }
 $('xnav').setAttribute('role','navigation');
 for(const tab of [7,9]){
  const btn=document.createElement('button');
  btn.className='tab-btn';btn.dataset.extra15=tab;
  btn.onclick=()=>inline15(tab);
  document.querySelector('.tabs').append(btn);
 }
 lab.addEventListener('close',()=>{
  if(!lab.open)cancelBenchmark151();
  if(!lab.open&&lab.classList.contains('inline15')){
   leave15();
   switchTab(state.applyMode?'queue':'graph');
  }
 });
 labels15();
}
function labels15(){
 $('communityBtn').setAttribute('aria-label',$('communityBtn').title=cs15('Komunita','Community'));
 const names=cs15(['Přehled','Benchmark','Sken','Obnova','Heatmapa','Hry','Historie','Nastavení'],
                  ['Overview','Benchmark','Scan','Refresh','Heatmap','Games','History','Settings']);
 names.push('SSD Lab');
 $('nav15').setAttribute('aria-label',cs15('Hlavní panely','Main panels'));
 $('xnav').setAttribute('aria-label',cs15('Nástroje panelu','Panel tools'));
 names.forEach((name,i)=>{
  let b=$('nav15').children[i];
  if(!b){b=document.createElement('button');b.onclick=()=>page15(i);$('nav15').append(b)}
  b.innerHTML=icon15(i)+name;
 });
 $('pick15').setAttribute('aria-label',t('secTarget'));
 mark15(current15);
 drive15();
}
function mark15(i){
 current15=i;
 document.body.dataset.page15=i;
 [...$('nav15').children].forEach((el,k)=>el.setAttribute('aria-current',i===k?'page':'false'));
 if(i===0)home15();
 for(const button of document.querySelectorAll('.tabs [data-extra15]')){
  button.hidden=!(i===2||i===3);
  const tab=+button.dataset.extra15;
  button.textContent=tab===7?t('wizard.age_files'):t('reports.budget');
  button.hidden=button.hidden||((i===2)!==(tab===7));
 }
 $('mode15').textContent=state.applyMode?cs15('Obnova · zápis','Refresh · write'):cs15('Sken · pouze čtení','Scan · read only');
 jobActions15();
}
function jobActions15(){
 $('actions15').hidden=!state.running||(!document.body.classList.contains('lab15')&&[2,3].includes(current15));
 $('pause15').textContent=t(state.paused?'btnResume':'btnPause');
 $('pause15').disabled=$('btnPause').disabled||state.prevJobKind==='trim';
 $('stop15').textContent=t('btnStop');
 $('stop15').disabled=$('btnStop').disabled;
}
function reviewQueue15(){
 if(!state.running&&!state.starting&&!xo.diagnostic&&state.dryQueue?.count){
  if(!ezQueueMatches($('targetInput').value))return showToast(t('operations.queue_target_differs_run_scan'),'warn');
  state.useDryQueue=true;setMode(true);
 }
 switchTab('queue');
}
function status15(){
 jobActions15();
 const kind=state.prevJobKind;
 const jobs={dry:cs15('Sken','Scan'),apply:cs15('Obnova','Refresh'),apply_queue:cs15('Obnova fronty','Queue refresh'),benchmark:'Benchmark',trim:'TRIM',lba:t('wizard.latency_lba'),all_files:cs15('Sken všech souborů','All files scan')};
 const b=$('job15');
 b.hidden=!state.running;
 b.title=b.textContent=(state.paused?cs15('Pozastaveno','Paused'):cs15('Probíhá','Running'))+' · '+(jobs[kind]||cs15('Úloha','Task'))+' '+($('progLeft').textContent.match(/[\d.,]+\s*%/)?.[0]||'')+' →';
 $('pick15').disabled=!!state.running||!!state.starting;
 if(current15===0&&$('queue15'))queue15();
}
function jobView15(){
 const tab={benchmark:13,lba:6}[state.prevJobKind];
 if(tab!==undefined)return inline15(tab);
 switchTab('console');
}
function pickDrive15(path){
 if(!path||state.running||state.starting)return drive15();
 selectDrive(path);xr='';xc=-1;xq='';
 if($('lab20').classList.contains('inline15'))xrender(xt);
 else if(current15===4)loadHeatmapTab();
}
function drive15(){
 const list=(state.lastDrives||[]).filter(validDrive),pick=$('pick15'),target=$('targetInput').value.trim();
 const match=list.find(d=>normDriveVal(target).startsWith(normDriveVal(d.drive)));
 const opts=list.map(d=>[d.drive,d.drive+'　'+(d.model||t('drvLocal'))]);
 const exact=opts.find(([v])=>normDriveVal(v)===normDriveVal(target));
 if(!exact)opts.unshift([target,target||t('secTarget')]);
 const key=JSON.stringify(opts);
 if(pick.dataset.key!==key){pick.replaceChildren(...opts.map(([v,n])=>new Option(n,v)));pick.dataset.key=key}
 pick.value=exact?.[0]??target;pick.title=target;
 const d=match||{},pc=Math.max(0,Math.min(100,d.used_pct||0));
 $('capacity15').innerHTML=d.drive?'<span>'+xe(t('drvUsed',{u:d.used_gb,p:d.used_pct}))+'　'+xe(t('drvFree',{f:d.free_gb}))+'</span><div><i style="width:'+pc+'%"></i></div>':'';
 const health=d.health_pct??(d.pct_used!=null?100-d.pct_used:null);
 const warn=d.crit_warning||d.media_errors>0||health!=null&&health<70;
 const bus=[d.bus_type,d.pcie_cur_gen?'Gen'+d.pcie_cur_gen:'',d.pcie_cur_width?'×'+d.pcie_cur_width:''].filter(Boolean).join(' ');
 $('health15').innerHTML=(bus?'<span>'+xe(bus)+'</span>':'')+'<b style="color:var(--'+(warn?'amber':health==null?'text-muted':'green')+')">'+(warn?'⚠ ':'')+'SMART '+(health==null?'—':xe(health)+'%')+'</b><b style="color:var(--'+(d.temp_c>=65?'red':'text')+')">'+xe(d.temp_c)+' °C</b>';
 status15();
}
function queue15(){
 const q=state.dryQueue||{};
 $('queue15').textContent=t('tabQueueFmt',{n:q.selected_count??q.count??0})+' · '+((q.selected_bytes??q.total_bytes??0)/2**30).toFixed(2)+' GiB'+(q.target?' · '+q.target:'');
}
function home15(){
 const focused=[...$('home15').querySelectorAll('button')].indexOf(document.activeElement);
 const card=(i,title,note,action)=>'<button class="homeCard15" onclick="'+action+'">'+icon15(i)+'<b>'+title+'</b><span>'+note+'</span></button>';
 $('home15').innerHTML='<h2>'+cs15('Přehled disků','Drive overview')+'</h2><div id="homeDrives15"></div><div class="cards15">'+
 card(1,'Benchmark',cs15('Čtení fyzického disku a porovnání rychlostí','Read the physical disk and compare speeds'),'page15(1)')+
 card(2,cs15('Sken souborů','File scan'),cs15('Změřit rychlost souborů a sestavit frontu','Measure file speeds and prepare a queue'),'page15(2)')+
 card(3,cs15('Zkontrolovat frontu','Review queue'),'<span id="queue15"></span>','reviewQueue15()')+
 card(0,t('wizard.connection'),cs15('PCIe, firmware, TRIM a BitLocker','PCIe, firmware, TRIM and BitLocker'),'inline15(12)')+
 card(4,t('wizard.coverage'),cs15('Rozsah měření a vynechaná data','Measured and skipped data'),'inline15(8)')+
 card(6,t('reports.history_smart'),cs15('Výsledky, teploty a stav SSD','Results, temperatures and SSD health'),'page15(6)')+
 '</div><div class="xline">'+xbtn(t('wizard.age_files'),'inline15(7)')+xbtn(t('reports.budget'),'inline15(9)')+xbtn(t('reports.recovery'),'inline15(3)')+xbtn(t('reports.schedule'),'inline15(2)')+'</div>';
 $('homeDrives15').append(strip15);
 if(focused>=0)$('home15').querySelectorAll('button')[focused]?.focus({preventScroll:true});
 queue15();
}
const strip15=$('drivesStrip');
function leave15(){
 cancelBenchmark151();
 const lab=$('lab20');
 if(lab.classList.contains('inline15')){
  ++xgen;lab.classList.remove('inline15');lab.removeAttribute('role');
  if(lab.open)lab.close();
  $('xnav').replaceChildren();
 }
 document.body.classList.remove('lab15');
 hideDriveTip();
}
function subnav15(tab){
 const owner=groups15.findIndex(g=>g.includes(tab));
 if(owner<0)return;
 mark15([2,3].includes(owner)?(state.applyMode&&!xo.diagnostic?3:2):owner);
 [...$('xnav').children].forEach((b,i)=>{b.hidden=!groups15[owner].includes(i);b.setAttribute('aria-current',i===tab?'page':'false')});
 if(owner===2||owner===3||owner===6||owner===0){
  $('xnav').insertAdjacentHTML('afterbegin',xbtn([cs15('Přehled','Overview'),'',cs15('Sken','Scan'),cs15('Obnova','Refresh'),'','',t('tabHistory')][owner],owner===6?'switchTab(&quot;history&quot;)':'page15('+owner+')'));
 }
}
async function inline15(tab,labPage=false){
 const lab=$('lab20');
 if(state.uiMode==='ez')return wLab(tab);
 hideDriveTip();
 if(lab.open&&!lab.classList.contains('inline15'))lab.close();
 if(!lab.open){
  document.body.classList.add('lab15');lab.classList.add('inline15');lab.setAttribute('role','region');lab.show();
 }
 if(labPage)mark15(labPage15);
 else if(current15===labPage15)mark15(groups15.findIndex(g=>g.includes(tab)));
 await xrender(tab);
}
function page15(i){
 if(state.starting||!$('nav15'))return;
 if(i===3&&xo.diagnostic)return showToast(t('progress.diagnostics_only_refresh_blocked'),'err');
 if(i===2||i===3){
  if(state.running&&state.applyMode!==(i===3))return showToast($('statusMsg').textContent||cs15('Probíhá jiná úloha','Another task is running'),'warn');
  if(!state.running)setMode(i===3);
  if(state.applyMode!==(i===3))return;
  switchTab(i===2?'graph':'queue');return;
 }
 if(i===4)return switchTab('heatmap');
 if(i===0){leave15();mark15(0);return}
 if(i===6||i===labPage15){xr='';xq='';xc=-1}
 if(i===labPage15)return inline15(1,true);
 return inline15(groups15[i][0]);
}
