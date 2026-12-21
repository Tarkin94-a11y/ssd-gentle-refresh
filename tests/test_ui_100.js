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
 ok(visible('methodSelect')&&visible('labBtn'),'pro')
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
ok($('releaseResult').textContent.includes('v10.2'),'version');
ok(!$('releaseResult').querySelector('b')&&$('releaseResult').textContent.includes('<b>Demo</b>'),'notes escaped');
ok($('releaseResult').querySelectorAll('button').length===3,'update choices');
await checkRelease('v10.2','a'.repeat(64));
ok($('releaseResult').textContent.includes('Test.exe'),'download result');
$('lab20').close();
await updatePrefs(true,'v10.2');await startupUpdate();
ok(!$('lab20').open,'skip release');
await updatePrefs(true,'');await startupUpdate();
ok($('lab20').open&&$('releaseResult').textContent.includes('v10.2'),'automatic update');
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
return tests
})()
