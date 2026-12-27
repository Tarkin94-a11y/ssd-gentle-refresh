"""UI smoke test using only synthetic API data, no SSD access."""
from pathlib import Path
import ast,sys
root=Path(__file__).resolve().parents[1]

from playwright.sync_api import sync_playwright
s=(root/'tests/test_ui_100.py').read_text('utf-8-sig')
exec(s[s.index('class MockUI'):s.index('w=webview.create_window')])
m=MockUI()
code=next((root/'src').glob('ssd*13.1*.py')).read_text('utf8')
ui=next(ast.literal_eval(x.value) for x in ast.parse(code).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)=='HTML_UI')
out=root/'docs'/'v13_1'
out.mkdir(exist_ok=True)
v=m.lab_view('', '', -1)
v['run'].update(mode='APPLY',target=r'D:\Games\Demo',ts=1789120239)
v['runs']=[v['run']]
v['items'][0]['path']=r'D:\Games\Demo\textures.pak'
pre=[None if (i//32 in [4,10] or i%13==0) else [min(97,((i//21+3)%6)**2*3+i%5),0,2**24] for i in range(512)]
post=[None if not a else [a[0]*(.025 if i%7 else .7) if i%29 else 45,0,a[2]] for i,a in enumerate(pre)]
delta=[None if not a else [round(a[0]-b[0],1),0,a[2]] for a,b in zip(pre,post)]
v['cells']=pre
effect=dict(total=24,sha=24,mapped=24,allocation=24,verified=24,eligible=24,recovered=20,improved=2,slow=1,regressed=1,unknown=0,longterm=0,gain=46.2,bytes=6*2**30,details=[])
data=dict(get_init_info=dict(m.get_init_info(),version='13.1 WebView',stable=True,can_install=True,admin=False,privileges={}),lab_options=m.lab_options(),lab_view=v,comparison12=dict(effect=effect,panels=[pre,post,delta]),calibration=dict(avg=4375,p5=2625,median=8750,count=39,reference=11240))
errors=[]
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='msedge',headless=True)
 page=br.new_page(viewport=dict(width=1280,height=790))
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.set_default_timeout(5000)
 page.evaluate('d=>{window.pywebview={api:new Proxy({},{get:(_,k)=>async()=>d[k]??{}})}}',data)
 page.set_content(ui)

 print(errors)
 page.evaluate('''()=>{xo.calibrate12=true;applyUiMode('ez');state.lastDrives=['D','C','G'].map((l,i)=>({drive:l+':'+String.fromCharCode(92),temp_c:44+i,free_gb:800,used_pct:56,health_pct:99,model:i==2?'Lexar NM790':'Crucial T700',bus_type:'NVMe',pcie_cur_gen:5,pcie_cur_width:4}));window.pywebview.api={ez_volume:async p=>({root:p,system:p.startsWith('C'),guid:p}),poll_state:async()=>({}),set_ui_mode:async()=>{}};selectDrive(state.lastDrives[0].drive)}''')
 page.wait_for_timeout(550);page.evaluate("document.querySelectorAll('.toast').forEach(x=>x.style.display='none')")
 print(errors,page.locator('#guide13').inner_text()[:250])
 page.evaluate("if(!document.body.classList.contains('festive13'))holiday13Toggle()")
 page.screenshot(path=out/'start13.png')
 page.click('#holiday13')
 assert not page.evaluate("document.body.classList.contains('festive13')")
 page.click('#holiday13')
 assert page.evaluate("document.body.classList.contains('festive13')")
 page.evaluate("""()=>{
 clearTimeout(state.pollTimer);state.running=false;state.ready=true;state.lastInitInfo.admin=true;
 window.writes=0;window.runs=0;window.armed=false;
 const q={count:3,selected_count:2,selected_bytes:2**30,target:$('targetInput').value,method:'replace',include_system:false,min_size_mb:8,threshold:3500};
 let version=50;
 const report={id:'test1',mode:'DRY-RUN',stats:{...state.lastStats,cold_files:3,cold_bytes:4*2**30,refreshed_files:0,jitter_files:0,scanned_files:33,scanned_bytes:16*2**30},recommended:2,budget:2**30,total:4*2**30,count:3,queue:q,version};
 window.mockReport=report;
 Object.assign(api12(),{
 measure131:async c=>({ok:true,avg:4321,p5:2592.6,median:8642,reference:9000,count:12,confidence:'high',block:16,guid:c.ez_guid}),
 start_job:async cfg=>{window.used=cfg.threshold;if(cfg.apply){window.writes++;if(!cfg.use_dry_queue)throw Error('queue required')}else window.runs++;return {ok:true}},
 review_result:async choice=>{if(choice)report.version=++version;return report},
 lab_estimate:async()=>({bytes:2**30,seconds:10}),
 plan_budget:async()=>({version,seconds:8,rows:[{},{}]}),
 comparison12:async()=>({effect:{total:2,sha:2,verified:0,eligible:2,bytes:2**30,details:[],gain:25}})
 });
 window.finishScan=async()=>{state.points=Array.from({length:400},(_,i)=>({avg:5400+Math.sin(i)*360-(i%100>90?3800:0)}));state.graphVer++;state.lastStats=report.stats;wPaint()}
 window.endJob=async()=>{state.running=false;setControlsDisabled(false);syncDryQueue(q,version);await showReview();wPaint()}
 }""")
 page.get_by_text('Spustit Scan →',exact=True).click()
 page.wait_for_function('window.runs===1 && !wiz.busy')
 assert page.evaluate('used===4321 && wiz.threshold===4321 && wiz.live.includes(4321)')
 page.evaluate('finishScan()')
 page.screenshot(path=out/'scan13.png')
 page.evaluate('endJob()')
 page.wait_for_timeout(300)
 print('advice',page.locator('#guide13').inner_text()[-290:],errors)
 page.screenshot(path=out/'advice13.png')
 page.locator('#guide13 .btn-primary').click()
 page.wait_for_selector('#wBackup')
 assert page.evaluate('!wCanWrite()&&writes===0')
 page.locator('#wBackup').check()
 assert page.evaluate('!!wCanWrite()')
 page.screenshot(path=out/'review13.png')
 for exp in ['xo.diagnostic','wiz.scan.warning','state.dryQueue.stopped','wiz.scan.stats.errors']:
  assert page.evaluate('()=>{'+exp+'=true;const blocked=!wCanWrite();'+exp+'=false;return blocked}')
 assert page.evaluate('()=>{state.dryQueueVer++;const blocked=!wCanWrite();state.dryQueueVer--;return blocked}')
 page.evaluate("()=>{window.prepare113=async()=>true;window.openModal=async()=>window.armed;}")
 page.evaluate("wStart(true)");print(page.locator('.toast').inner_text())
 print('cancel',page.evaluate('[writes,wiz.step,wiz.approved,state.running]'),errors)
 assert page.evaluate('!writes&&!wiz.approved')
 page.locator('#wBackup').check()
 page.evaluate("window.armed=true")
 page.evaluate("wStart(true)");print(page.locator('.toast').inner_text())
 assert page.evaluate('writes===1')
 page.evaluate("""async()=>{Object.assign(mockReport,{mode:'APPLY',id:'result',data:{status:'OK',stats:{refreshed_bytes:2**30}}});await endJob();$('review6').close()}""")
 assert page.evaluate("wiz.step===4 && !!wiz.effect")
 page.screenshot(path=out/'outcome13.png')
 page.evaluate("()=>{wPage(0);state.lastInitInfo.admin=false;state.lang='en';applyStaticI18n();applyTheme('light',false);selectDrive(state.lastDrives[1].drive)}")
 page.wait_for_timeout(320)
 assert 'V4' in page.locator('#guide13').inner_text()
 page.set_viewport_size(dict(width=1020,height=640))
 page.screenshot(path=out/'en13.png')
 page.set_viewport_size(dict(width=1280,height=790))
 page.evaluate("selectDrive(state.lastDrives[0].drive)")
 page.wait_for_timeout(450)
 page.screenshot(path=out/'wizard-en.png')
 assert page.evaluate("document.getElementById('guide13').scrollWidth<=document.getElementById('guide13').clientWidth")
 page.evaluate("""()=>{Object.assign(api12(),{
 diag_preview:async root=>({ok:true,info:{total:2**40,disk:0}}),
 diag_start:async(...a)=>{window.args=a;return {ok:true}},
 diag_view:async()=>({active:false,data:window.curve||{}}),
 save_png_data:async png=>{window.png=png;return {path:'ok'}}
 });window.confirm=()=>true;wLab(14)}""")
 page.wait_for_selector('#bmGo')
 page.evaluate("""()=>{window.curve={target:'D:',disk:0,total:2**40,done:2**32,goal:2**32,benchmark:'sample',block:2**23,requests:512,status:'OK',avg:3345,minimum:510,maximum:4000,p5:2312,latency:2.1,max_ms:7,stamp:1,curve:Array.from({length:512},(_,i)=>3350+Math.cos(i)*150-(i%21===0?1800:0))}}""")
 page.click('#bmGo')
 page.wait_for_function('window.args?.[8]==="sample"&&args[9]===8192')
 page.click('#bmPin')
 page.evaluate('curve.stamp++;curve.avg=4000;curve.curve=curve.curve.map(v=>v*1.2)')
 page.click('#bmGo')
 page.wait_for_function("document.querySelector('#bmDelta').textContent.includes('19.6')")
 page.click('#bmPng')
 assert page.evaluate('window.png.startsWith("data:image/png")')
 page.screenshot(path=out/'benchmark.png')
 print('Wizard and benchmark OK',errors)
 assert not errors
 br.close()