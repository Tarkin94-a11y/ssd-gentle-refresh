(async()=>{
const tests=[];
function ok(c,label){if(!c)throw Error(label);window.whereTest=label;tests.push(label)}
for (const lang of ['cs','en']){
 state.lang=lang;applyStaticI18n();
 for(const m of ['safe','replace','move','hybrid']){
  $('methodSelect').value=m;$('methodSelect').dispatchEvent(new Event('change'));
  const config=collectConfig(true);
  for(const [id,k] of Object.entries(methodSwitches)){
    ok(config[k]===methodDefaults[m][k],m+' '+k);
    ok($(id).disabled===(m==='safe'||(id==='chkFallback'&&m!=='hybrid')||(['chkRetryLocked','chkContiguous','chkMapping'].includes(id)&&m==='replace')),m+' disabled '+id)
  }
  if(m!=='safe'){$('chkJitter').click();ok(!collectConfig(true).anti_jitter,'edit')}
 }
 $('groupDetails').open=true;
 const sidebar=document.querySelector('.sidebar-scroll');
 sidebar.style.width='340px';
 ok(!sidebar.querySelector('.toggle-row .toggle-row'),'nested');
 ok(sidebar.scrollWidth<=sidebar.clientWidth+1,'overflow '+sidebar.scrollWidth+' '+sidebar.clientWidth);
 ok(exclusionInputs().length===7,'groups');
 exclusionInputs()[0].click();
 ok($('chkExclude').indeterminate && collectConfig(true).excluded_groups.length===1,'partial');
 $('chkExclude').click();
 ok(collectConfig(true).excluded_groups.length===7,'all');
 $('chkExclude').click();
 ok(collectConfig(true).excluded_groups.length===0,'none');
 applySavedConfig({method:'move',system_exclusions:false,excluded_groups:['mail']});
 ok(collectConfig(true).excluded_groups.join()==='mail','profile');
 $('preOS').click();
 ok(exclusionInputs().every(el=>el.checked&&el.disabled),'lock');
 ok(isSafeMethod()&&$('chkSmart').checked&&$('chkSmart').disabled,'OS');
 applySavedConfig({method:'safe',verify_move_sha:false,ignore_log:true,auto_trim:true,thermal_max_c:95});
 setControlsDisabled(true);setControlsDisabled(false);
 ok($('chkVerifySha').disabled&&$('chkVerifySha').checked&&!$('chkIgnoreLog').checked&&$('thermalMaxInput').value==='70','locked');
 xo.diagnostic=true;labLabel();ok($('segApply').disabled&&$('btnTrim').disabled,'diag');
 chooseMethod('move');ok($('chkAutoTrim').disabled,'diag trim');
 const reset=resetDefaults();$('modalConfirmBtn').click();await reset;
 ok(isSafeMethod()&&!state.applyMode&&xo.diagnostic,'reset');
 xo.diagnostic=false;labLabel();
 state.lastDrives=[{drive:'C:\\',is_system:true},{drive:'D:\\',is_system:false}];
 applyUiMode('ez');
 selectDrive('C:\\');
 for(let i=0;i<20 && !state.ezVolume;i++)await new Promise(resolve=>setTimeout(resolve,100));
 const visible=id=>$(id).getClientRects().length>0;
 ok(visible('consoleBox')&&visible('ezStats')&&visible('btnStart'),'output');
 ok(!visible('tab-graph')&&!visible('drivesStrip')&&!visible('labBtn')&&!visible('methodSelect'),'minimal');
 ok($('brandSub').textContent==='Auditováno GPT-6.3 Astra','header');
 ok(collectConfig().method==='safe'&&$('ezMethod').textContent.includes('v4'),'OS '+$('ezMethod').textContent);
 const ezC=state.lastDrives[0],ezD=state.lastDrives[1];
 Object.assign(ezC,{bus_type:'NVMe',pcie_cur_gen:5,pcie_cur_width:4});
 updateEzSummary();
 ok(collectConfig().threshold===3500&&collectConfig().method==='safe'&&collectConfig().smart_guard&&$('ezMethod').textContent.includes('3500 MB/s'),'system Gen5');
 for(const [gen,width,n] of [[1,1,100],[2,4,800],[3,4,1500],[4,2,1600],[4,4,2500],[5,4,3500],[5,1,1600],[4,null,2500],[null,4,1500]]){
   Object.assign(ezC,{pcie_cur_gen:gen,pcie_cur_width:width,pcie_max_gen:5});
   ok(collectConfig().threshold===n,'active link '+gen+'x'+width);
 }
 ok(ezProfile(state.ezVolume).label.includes('?')||/fallback|náhradní/.test(ezProfile(state.ezVolume).label),'fallback');
 ezC.bus_type='USB';ok(collectConfig().threshold===250,'USB system');
 Object.assign(ezD,{bus_type:'NVMe',pcie_cur_gen:5,pcie_cur_width:4});
 $('targetInput').value='D:\\Games';scheduleEzVolume();
 for(let i=0;i<20 && !state.ezVolume;i++)await new Promise(resolve=>setTimeout(resolve,100));
 ok(collectConfig().threshold===3500,'folder threshold');
 $('lab20').showModal();await xrender(13);
 ok($('qstart')&&$('xbody').textContent.includes('Gen5')&&$('xbody').textContent.replace(/\s/g,'').includes('3500MB/s'),'quick folder');
 $('lab20').close();
 selectDrive('D:\\');
 for(let i=0;i<20 && !state.ezVolume;i++)await new Promise(resolve=>setTimeout(resolve,100));
 ok(collectConfig().method==='replace'&&$('ezMethod').textContent.includes('v1'),'data');
 state.dryQueue={target:'D:\\',count:1,method:'hybrid'};
 setMode(true);
 ok(collectConfig().method==='hybrid','queue');
 state.dryQueue.safe=true;
 ok(collectConfig().method==='safe','safe queue');
 const prior=openModal;
 let shown='';
 openModal=async(title,msg)=>{shown=msg;return false};
 xo.diagnostic=false;

 const job=onStartClick();
 for(let i=0;i<50&&!document.querySelector('dialog[open] p');i++)await new Promise(r=>setTimeout(r,40));
 const warn=Array.from(document.querySelectorAll('dialog[open]')).find(el=>el.textContent.includes('TiWorker.exe'));
 ok(!!warn,'maintenance '+lang);
 warn.querySelectorAll('button')[2].click();
 await job;
 ok(shown.includes('VOLTEST')&&shown.includes('SHA-256'),'preview '+lang);
 ok(shown.includes('AppData')&&shown.includes('32 h'),'limited '+lang);
 openModal=prior;
 setMode(false);
 state.dryQueue={count:0};
 applyUiMode('advanced');
 ok(!visible('methodSelect')&&visible('methodCard')&&visible('labBtn'),'pro')
}
const examples=Array(512).fill(null);examples[0]=[25,50];
for(const kind of ['speed','latency','age','slow','errors','refresh','gain']){
 mapKind=kind;ok(mapHtml(examples).includes('xfilter(0)'),kind);
}
ok(outcomeHtml({outcome:{avg:[100,200],paired:1,flat:0,slower:0,improved:1024}}).includes('100.0%'),'gain');
labOpen();await xrender(5);ok(!!$('releaseResult'),'update tab');$('lab20').close();
xo.diagnostic=false;
labOpen();await xrender(5);
ok(!$('checkStartup').checked,'opt-in');
await checkRelease();
ok($('releaseResult').textContent.includes('v11.2'),'version');
ok(!$('releaseResult').querySelector('b')&&$('releaseResult').textContent.includes('<b>Demo</b>'),'notes escaped');
ok($('releaseResult').querySelectorAll('button').length===3,'update choices');
await checkRelease('v11.2','a'.repeat(64));
ok($('releaseResult').textContent.includes('Test.exe'),'download result');
$('lab20').close();
await updatePrefs(true,'v11.2');await startupUpdate();
ok(!$('lab20').open,'skip release');
await updatePrefs(true,'');await startupUpdate();
ok($('lab20').open&&$('releaseResult').textContent.includes('v11.2'),'automatic update');
$('lab20').close();
$('lab20').showModal();await xrender(6);
await new Promise(r=>setTimeout(r,350));
ok($('dmap').children.length===512,'LBA grid');
ok($('dchart').textContent.includes('SHA'),'paired latency');
$('dmap').children[0].click();await new Promise(r=>setTimeout(r,250));
ok(!$('dpaths').querySelector('img')&&$('dpaths').textContent.includes('<img'),'escaped paths');
$('draw').click();await new Promise(r=>setTimeout(r,250));
ok(!$('dopts').hidden&&$('dstop').disabled,'read only panel');
$('lab20').close();

$('lab20').showModal();state.lang='cs';
state.uiMode='advanced';xo.auto_profile=true;state.running=false;
state.lastDrives=[{drive:'D:\\',pcie_cur_gen:4,pcie_max_gen:5,bus_type:'NVMe'}];
$('methodSelect').value='safe';selectDrive('D:\\');
ok($('preG4').getAttribute('aria-pressed')==='true'&&$('thresholdInput').value==='2500','generation');
ok($('methodSelect').value==='safe','method protected');
ok(matchProfile({bus_type:'SATA'})[1]===250,'sata');
ok(matchProfile({bus_type:'USB'})===null,'USB unknown');
ok(matchProfile({bus_type:'NVMe',pcie_cur_gen:3})[1]===1500,'g3');
ok(matchProfile({bus_type:'NVMe',pcie_cur_gen:5})[1]===3500,'g5');
$('thresholdInput').value='812';$('thresholdInput').dispatchEvent(new Event('input'));autoProfile();
ok($('thresholdInput').value==='812','manual threshold');
await xrender(7);
ok($('xbody').textContent.includes('test.bin'),'age table');
await inspect12(12);
ok($('detail12').textContent.includes('file.bin'),'explorer');
await inspect12(12,0);
ok($('reads12').textContent.includes('1 / 2 / 3'),'reread');
await xrender(8);ok(document.querySelectorAll('[data-region]').length===512,'coverage');
await xrender(9);$('preview12').click();await new Promise(r=>setTimeout(r,300));
ok(!!$('commit12'),'budget');
await xrender(10);ok($('xbody').textContent.includes('V3'),'methods');
await xrender(11);ok($('xbody').textContent.includes('Steam'),'games');
ok($('useGames').disabled,'empty selection');
document.querySelector('[data-game]').click();
await $('add12').onclick();
ok($('pickedGames').children.length===2,'custom and library paths');
$('gameMods').checked=false;
await $('useGames').onclick();
const scope=collectConfig();
ok(!$('lab20').open&&!scope.apply&&scope.game_roots.length===2&&scope.target==='D:\\Games','main scan target');
ok(scope.game_archives&&!scope.game_mods&&scope.game_saves&&scope.game_check,'game filters');
ok($('btnStart').textContent.includes('(2)')&&$('gameInfo').textContent.includes('Second'),'main summary');
ok($('targetInput').readOnly,'no accidental expansion');
$('lab20').showModal();await xrender(11);
ok($('pickedGames').children.length===2&&!$('gameMods').checked,'edit active selection');
$('emptyGames').click();$('lab20').close();
ok(collectConfig().game_roots.length===2,'cancel edit');
$('gameOnly').click();
ok(!collectConfig().game_archives&&collectConfig().game_roots.length===2,'main filter');
$('gameOff').click();
ok(!collectConfig().game_root&&!$('targetInput').readOnly,'leave game mode');
applySavedConfig(scope);
ok(collectConfig().game_roots.length===2&&collectConfig().game_archives,'restore game state');
selectDrive('D:\\');
ok(!collectConfig().game_root,'exit on drive selection');
$('gameOnly').click();
ok(collectConfig().game_root==='D:\\'&&collectConfig().game_archives,'drive filter');
$('gameOff').click();
$('lab20').showModal();
await xrender(12);ok($('xbody').textContent.includes('12.34'),'connection');
await xrender(0);ok(!!$('xxauto_profile')&&!!$('xxmin_age'),'age setting');
await xrender(2);ok(!!$('xxlong_term'),'long term');
await xrender(6);ok($('depth12').options.length===4,'depth');
$('lab20').close();

quickOpen();await new Promise(r=>setTimeout(r,300));
ok($('qresults').textContent.includes('demo.bin'),'quick files');
await xrender(4);ok($('xbody').textContent.includes('Quick Scan'),'help cs');
state.lang='en';await xrender(4);ok($('xbody').textContent.includes('Quick Scan'),'help en');
$('lab20').close();

// layout test 11
state.running=false;xo.diagnostic=false;xo.selective=false;
applyUiMode('advanced');restore11({});switchTab('graph');
const seen11=id=>$(id).getClientRects().length>0;
ok(seen11('speedCanvas')&&!seen11('hmBody'),'classic graph');
ok($('foldmeasure').open&&!$('foldextra').open,'default layout');
ok($('resetDefaults').nextElementSibling===$('updateNow11'),'header order');
ok($('updateNow11').textContent==='Updates','English');
state.lang='cs';applyStaticI18n();
ok($('updateNow11').textContent==='Aktualizace','Czech');
$('updateNow11').click();
for(let i=0;i<60&&!$('releaseResult')?.querySelector('h3');i++)await new Promise(r=>setTimeout(r,50));
ok($('lab20').open&&xt===5&&$('releaseResult').textContent.includes('v11.2'),'direct check');
$('lab20').close();
switchTab('heatmap');ok(!seen11('speedCanvas')&&seen11('hmBody'),'classic map');
switchTab('console');ok(seen11('consoleBox')&&!seen11('hmBody'),'log');
switchTab('graph');
chooseMethod('replace');setMode(false);
ok(!seen11('foldrefresh'),'scan');
setMode(true);$('foldrefresh').open=true;$('foldprotect').open=true;
ok(seen11('chkFull')&&!seen11('chkFallback')&&!seen11('chkVerifySha'),'V1 context');
chooseMethod('hybrid');ok(seen11('chkFallback')&&seen11('chkVerifySha'),'V2 context');
chooseMethod('move');ok(!seen11('chkFallback')&&seen11('chkMapping'),'V3 context');
chooseMethod('safe');ok($('chkMapping').disabled&&$('chkMapping').closest('.lock11')&&$('chkSmart').checked,'V4 fixed');
const before11=JSON.stringify(collectConfig());
restore11({open:['exclude','groups']});
ok($('groupDetails').open&&$('foldexclude').open&&seen11('targetInput'),'saved groups');
restore11({});
ok(JSON.stringify(collectConfig())===before11,'restore groups only');
applyUiMode('ez');ok(!seen11('updateNow11')&&!seen11('methodCard'),'minimal EZ');
applyUiMode('advanced');ok(seen11('updateNow11')&&seen11('methodCard'),'Pro');
labOpen();ok($('xnav').querySelectorAll('button').length===14,'all lab pages');$('lab20').close();
state.lastInitInfo={...state.lastInitInfo,stable:true,can_install:true};
xo.diagnostic=false;state.running=false;
await updatePrefs(false,'');
$('lab20').showModal();await xrender(5);
ok(!$('checkStartup').checked&&$('autoDownload111').disabled&&$('installExit111').disabled,'offline default');
await updatePrefs(true,'',true,true);await xrender(5);
ok($('autoDownload111').checked&&$('installExit111').checked,'automatic preferences');
await checkRelease();
ok($('restart111').checked&&$('keep111').checked,'install choices');
ok($('releaseResult').querySelectorAll('button').length===4,'manual install');
xo.diagnostic=true;await xrender(5);await checkRelease();
ok(!$('restart111')&&$('makeStable').disabled&&$('autoDownload111').disabled,'diagnostic mode');
$('lab20').close();xo.diagnostic=false;
firstSetup111();ok(!$('shortcutMenu').checked&&!$('shortcutDesk').checked&&!!$('portable111'),'setup choices');
$('setup111').close();

return tests
})()
