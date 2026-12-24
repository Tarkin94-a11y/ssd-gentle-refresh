"""UI smoke test using only synthetic API data, no SSD access."""
from pathlib import Path
import ast,sys
root=Path(__file__).resolve().parents[1]

from playwright.sync_api import sync_playwright
s=(root/'tests/test_ui_100.py').read_text('utf-8-sig')
exec(s[s.index('class MockUI'):s.index('w=webview.create_window')])
m=MockUI()
code=next((root/'src').glob('ssd*13.0.1*.py')).read_text('utf8')
ui=next(ast.literal_eval(x.value) for x in ast.parse(code).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)=='HTML_UI')
out=root/'docs'/'v12'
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
data=dict(get_init_info=dict(m.get_init_info(),version='13.0.1 WebView',stable=True,can_install=True,admin=False),lab_options=m.lab_options(),lab_view=v,comparison12=dict(effect=effect,panels=[pre,post,delta]),calibration=dict(avg=4375,p5=2625,median=8750,count=39,reference=11240))
errors=[]
with sync_playwright() as pw:
 br=pw.chromium.launch(channel='msedge',headless=True)
 page=br.new_page(viewport=dict(width=1480,height=1040))
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.set_default_timeout(5000)
 page.evaluate('d=>{window.pywebview={api:new Proxy({},{get:(_,k)=>async()=>d[k]??{}})}}',data)
 page.set_content(ui)
 page.wait_for_timeout(350)
 for lang,theme in [('cs','light'),('en','dark')]:
    page.evaluate("""([lang,theme])=>{
      state.lang=lang;applyTheme(theme,false);applyUiMode('advanced',false);applyStaticI18n();
      xo.diagnostic=false;xo.calibrate12=true;chooseMethod('safe');$('full4').checked=true;syncScope4();
      $('targetInput').value='D:\\\\Games';$('blockMbInput').value=16;calibratedHint12()
    }""",[lang,theme])
    page.wait_for_timeout(330)
    page.locator('#scope4').screenshot(path=out/f'v4-{lang}.png')
    page.evaluate("()=>{chooseMethod('replace');calibratedHint12()}")
    page.locator('#cal12 button').click()
    assert page.locator('#thresholdInput').input_value()=='4375'
    page.locator('#cal12').screenshot(path=out/f'calibration-{lang}.png')
    page.evaluate("""()=>{applyUiMode('ez',false);
      if(ezProfile({calibration:{avg:4375,p5:2625}}).threshold!==4375)throw Error('EZ');
      xo.calibrate12=false;if(ezProfile({calibration:{avg:4375,p5:2625}}).threshold===4375)throw Error('off');
      openMaps12('a',true)}""")
    page.wait_for_selector('#paired12 canvas')
    page.wait_for_timeout(300)
    assert page.locator('#paired12 canvas').count()==3
    page.locator('.effect12').first.screenshot(path=out/f'outcome-{lang}.png')
    page.locator('#paired12').screenshot(path=out/f'maps-{lang}.png')
    page.locator('#paired12 canvas').last.click(position=dict(x=16,y=10))
    page.wait_for_timeout(250)
    assert page.evaluate("mapKind==='delta12' && xc>=0")
    assert page.evaluate("['avg12','p512','share12','after12','delta12','speed'].every(k=>{mapKind=k;return mapHtml([[0,1,1]]).includes('xfilter(0)')})")
    print(lang,theme,'OK')
 br.close()
assert not errors,errors
