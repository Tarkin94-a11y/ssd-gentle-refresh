// Route the Pro screens through the original controls and Lab renderers.
let current15=2;
const cs15=(cs,en)=>state.lang==='cs'?cs:en;
const icons15=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M3 19V5M3 19h18M6 14l5-6 4 4 6-8','M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6','M20 10a8 8 0 1 0-1 7M20 4v6h-6','M3 4h18v16H3zM9 4v16M15 4v16M3 12h18','M7 6h10q4 0 5 12-1 4-6-2H8q-5 6-6 2Q3 6 7 6M6 11h5M8.5 8.5v5M16 12h.2M18 10h.2','M4 10a8 8 0 1 1 1 7M4 4v6h6M12 7v5l3 2','M3 6h5m4 0h9M3 12h11m4 0h3M3 18h4m4 0h10M8 4h4v4H8zM14 10h4v4h-4zM7 16h4v4H7z'];
const groups15=[[12],[14,6,13],[7,8],[9,3],[],[11],[1,10],[0,2,5,4]];
function icon15(i){
 return '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="'+icons15[i]+'"/></svg>';
}
function init15(){
 const lab=$('lab20');
 document.querySelector('.app').append(lab);
 for(const tab of [7,9]){
  const btn=document.createElement('button');
  btn.className='tab-btn';btn.dataset.extra15=tab;
  btn.onclick=()=>inline15(tab);
  document.querySelector('.tabs').append(btn);
 }
 lab.addEventListener('close',()=>{
  if(!lab.open&&lab.classList.contains('inline15')){
   leave15();
   switchTab(state.applyMode?'queue':'graph');
  }
 });
 labels15();
}
function labels15(){
 const names=cs15(['Přehled','Benchmark','Sken','Obnova','Heatmapa','Hry','Historie','Nastavení'],
                  ['Overview','Benchmark','Scan','Refresh','Heatmap','Games','History','Settings']);
 $('nav15').innerHTML=names.map((n,i)=>'<button onclick="page15('+i+')">'+icon15(i)+n+'</button>').join('');
 $('pick15').setAttribute('aria-label',t('secTarget'));
 mark15(current15);
 drive15();
}
function mark15(i){
 current15=i;
 document.body.dataset.page15=i;
 [...$('nav15').children].forEach((el,k)=>el.setAttribute('aria-pressed',String(i===k)));
 if(i===0)home15();
 for(const button of document.querySelectorAll('.tabs [data-extra15]')){
  button.hidden=!(i===2||i===3);
  const tab=+button.dataset.extra15;
  button.textContent=tab===7?t('wizard.age_files'):t('reports.budget');
  button.hidden=button.hidden||((i===2)!==(tab===7));
 }
 if(i===2||i===3) $('mode15').textContent=cs15(i===2?'Sken · pouze čtení':'Obnova · zápis',i===2?'Scan · read only':'Refresh · write');
}
function status15(){
 const b=$('job15');
 b.hidden=!state.running;
 b.textContent=(state.paused?cs15('Pozastaveno','Paused'):cs15('Probíhá','Running'))+' · '+(state.prevJobKind||'…')+' '+($('progLeft').textContent.match(/[\d.,]+\s*%/)?.[0]||'')+' →';
 $('pick15').disabled=!!state.running||!!state.starting;
 if(current15===0&&$('queue15'))queue15();
}
function jobView15(){
 const tab={benchmark:14,lba:6,sample:13}[state.prevJobKind];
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
 const list=state.lastDrives||[],pick=$('pick15'),target=$('targetInput').value.trim();
 const match=list.find(d=>normDriveVal(target).startsWith(normDriveVal(d.drive)));
 const opts=list.map(d=>[d.drive,d.drive+'　'+(d.model||t('drvLocal'))]);
 if(!opts.some(([v])=>v===target))opts.unshift([target,target||t('secTarget')]);
 const key=JSON.stringify(opts);
 if(pick.dataset.key!==key){pick.replaceChildren(...opts.map(([v,n])=>new Option(n,v)));pick.dataset.key=key}
 pick.value=target;pick.title=target;
 const d=match||{},pc=Math.max(0,Math.min(100,d.used_pct||0));
 $('capacity15').innerHTML=d.drive?'<span>'+xe(t('drvUsed',{u:d.used_gb,p:d.used_pct}))+'　'+xe(t('drvFree',{f:d.free_gb}))+'</span><div><i style="width:'+pc+'%"></i></div>':'';
 const health=d.health_pct??(d.pct_used!=null?100-d.pct_used:null);
 const warn=d.crit_warning||d.media_errors>0||health!=null&&health<70;
 $('health15').innerHTML='<span>'+xe([d.bus_type,d.pcie_cur_gen?'Gen'+d.pcie_cur_gen:'',d.pcie_cur_width?'×'+d.pcie_cur_width:''].filter(Boolean).join(' '))+'</span><b style="color:var(--'+(warn?'amber':health==null?'text-muted':'green')+')">'+(warn?'⚠ ':'')+'SMART '+(health==null?'—':xe(health)+'%')+'</b><b style="color:var(--'+(d.temp_c>=65?'red':'text')+')">'+xe(d.temp_c)+' °C</b>';
 status15();
}
function queue15(){
 const q=state.dryQueue||{};
 $('queue15').textContent=t('tabQueueFmt',{n:q.selected_count??q.count??0})+' · '+((q.selected_bytes??q.total_bytes??0)/2**30).toFixed(2)+' GiB'+(q.target?' · '+q.target:'');
}
function home15(){
 const card=(i,title,note,action)=>'<button class="homeCard15" onclick="'+action+'">'+icon15(i)+'<b>'+title+'　→</b><span>'+note+'</span></button>';
 $('home15').innerHTML='<h2>'+cs15('Přehled disků','Drive overview')+'</h2><div id="homeDrives15"></div><div class="cards15">'+
 card(1,'Benchmark',cs15('Čtení fyzického disku a porovnání rychlostí','Read the physical disk and compare speeds'),'page15(1)')+
 card(2,cs15('Sken souborů','File scan'),cs15('Změřit rychlost souborů a sestavit frontu','Measure file speeds and prepare a queue'),'page15(2)')+
 card(3,cs15('Zkontrolovat frontu','Review queue'),'<span id="queue15"></span>','switchTab(&quot;queue&quot;)')+
 card(0,t('wizard.connection'),cs15('PCIe, firmware, TRIM a BitLocker','PCIe, firmware, TRIM and BitLocker'),'inline15(12)')+
 card(4,t('wizard.coverage'),cs15('Rozsah měření a vynechaná data','Measured and skipped data'),'inline15(8)')+
 card(6,t('reports.history_smart'),cs15('Výsledky, teploty a stav SSD','Results, temperatures and SSD health'),'page15(6)')+
 '</div><div class="xline">'+xbtn('Quick Scan','inline15(13)')+xbtn(t('wizard.age_files'),'inline15(7)')+xbtn(t('reports.budget'),'inline15(9)')+xbtn(t('reports.recovery'),'inline15(3)')+xbtn(t('reports.schedule'),'inline15(2)')+'</div>';
 $('homeDrives15').append(strip15);
 queue15();
}
const strip15=$('drivesStrip');
function leave15(){
 const lab=$('lab20');
 if(lab.classList.contains('inline15')){
  ++xgen;lab.classList.remove('inline15');
  if(lab.open)lab.close();
  $('xnav').replaceChildren();
 }
 document.body.classList.remove('lab15');
 hideDriveTip();
}
function subnav15(tab){
 const owner=groups15.findIndex(g=>g.includes(tab));
 if(owner<0)return;
 mark15(owner);
 [...$('xnav').children].forEach((b,i)=>b.hidden=!groups15[owner].includes(i));
 if(owner===2||owner===3||owner===6||owner===0){
  $('xnav').insertAdjacentHTML('afterbegin',xbtn([cs15('Přehled','Overview'),'',cs15('Sken','Scan'),cs15('Obnova','Refresh'),'','',t('tabHistory')][owner],owner===6?'switchTab(&quot;history&quot;)':'page15('+owner+')'));
 }
}
async function inline15(tab){
 const lab=$('lab20');
 if(state.uiMode==='ez')return wLab(tab);
 hideDriveTip();
 if(!lab.open){
  document.body.classList.add('lab15');lab.classList.add('inline15');lab.show();
 }
 await xrender(tab);
}
function page15(i){
 if(state.starting||!$('nav15'))return;
 if(i===3&&xo.diagnostic)return showToast(t('progress.diagnostics_only_refresh_blocked'),'err');
 if(i===2||i===3){
  if(state.running&&state.applyMode!==(i===3))return showToast($('statusMsg').textContent||'Busy','warn');
  if(!state.running)setMode(i===3);
  if(state.applyMode!==(i===3))return;
  switchTab(i===2?'graph':'queue');return;
 }
 if(i===4)return switchTab('heatmap');
 if(i===0){leave15();mark15(0);return}
 if(i===6){xr='';xq='';xc=-1}
 return inline15(groups15[i][0]);
}
