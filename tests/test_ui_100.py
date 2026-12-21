import ast,sys,tempfile,pathlib,webview,time,traceback
from pathlib import Path
src=next((Path(__file__).resolve().parents[1]/'src').glob('ssd*10.1*py'))
html=next(ast.literal_eval(x.value) for x in ast.parse(src.read_bytes()).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)=='HTML_UI')
class MockUI:
 def diag_view(self,raw=False,slot=-1,lba=''):
    return dict(data=dict(bins=[1]*12,total=524288,sector=512,disk=0,cells=[1]*512,block=1048576,done=524288),pair=dict(paired=1,target='test',block=1048576,pre=[2]*12,post=[1]*12),paths=[[0,1,'<img src=x>',0]],edges=[.25,.5,1,2,4,8,16,32,64,128,256],active=False,first=0,last=1)
 def release_info(self,download='',expected=''):
    if download:return dict(path='Test.exe')
    return dict(newer=True,tag='v10.2',sha256='a'*64,notes='<b>Demo</b>')
 def update_preferences(self,enabled,skip):return dict(ok=True)
 def lab_estimate(self):return dict(bytes=1024,seconds=1)
 def v4_preview(self,cfg):return dict(ok=True,version=31,disk=2,guid='VOLTEST',temp=42,age=32,retest=True,tasks=['TiWorker.exe'],gib=3,limit=120,count=1)
 def ez_volume(self,path):return dict(system=path.startswith('C:'),guid='TEST',root=path)
 def reset_defaults(self):return dict(ok=True,config=dict(method='safe'),options=dict(diagnostic=True))
 def set_theme(self,theme):return True
 def set_lang(self,lang):return True
 def get_init_info(self):return dict(version='10.1',drives=[],dry_queue={},dry_queue_ver=0,last_config={},custom_profiles={})
 def lab_options(self):return dict(safe=False,selective=False,adaptive=False,exclude='',hours=168,rate=0,interval=0,auto=False)
 def lab_save(self,values,base):return dict(ok=True,options=values)
 def lab_tick(self,force):return {}
 def lab_pending(self):return 0
 def lab_trend(self,fid):return [dict(avg=50,ts=1)]
 def lab_view(self,rid,q,cell):
    row=dict(id='a',ts=42,disk='d',mode='DRY-RUN',target='folder',avg=55)
    return dict(runs=[row],run=dict(**row,data=dict(before=dict(temp_c=30),status='ok',stats={})),cells=[[50,100]]+[None]*511,items=[dict(id=1,path='<script>bad</script>',avg=50)],journal=[],due=[])
 def get_state(self,*args):return {}
 def get_drives(self,*args):return []
 def save_config(self,*args):return {}
 def save_preferences(self,*args):return {}
w=webview.create_window('SSD UI 193 isolated',html=html,js_api=MockUI(),hidden=True,width=1390,height=900)
done=False
def test():
 global done
 try:
    time.sleep(2)
    print(w.evaluate_js("typeof labOpen+' '+document.getElementById('brandSub').textContent"))
    js=Path(__file__).with_name('test_ui_100.js').read_text('utf-8-sig').strip()
    w.run_js(js+".then(x=>window.testRes=x).catch(e=>window.testRes=String(e)+' '+e.stack)")
    for i in range(130):
        time.sleep(.15)
        result=w.evaluate_js('window.testRes||null')
        if result:break
    if not result:print(w.evaluate_js("window.whereTest"))
    print(len(result) if isinstance(result,list) else result)
    done=isinstance(result,list) and len(result)==314
 except Exception:traceback.print_exc()
 finally:w.destroy()
with tempfile.TemporaryDirectory() as d:webview.start(test,gui='edgechromium',storage_path=d)
sys.exit(0 if done else 1)
