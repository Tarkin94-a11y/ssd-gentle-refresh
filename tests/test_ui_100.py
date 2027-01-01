import ast,sys,tempfile,pathlib,webview,time,traceback
from pathlib import Path
src=next((Path(__file__).resolve().parents[1]/'src').glob('ssd*15.0.4*py'))
html=next(ast.literal_eval(x.value) for x in ast.parse(src.read_bytes()).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)=='HTML_UI')
class MockUI:
 def insight_view(self,*args):return dict(ages=[dict(count=3,size=1000000000,avg=700,p5=500,slow=25)],runs=[dict(id='scan',target='<folder>',ts=1)],chosen=dict(id='scan'),signs=['hot','busy','jitter','age','persistent','health'],files=[dict(id=12,path='test.bin',days=35,size=10000,avg=700,p5=600,last=2)],methods=[dict(method='V3',block=8,count=1,size=80000000,cost=80000000,before=2,after=1)],delays=[dict(path='test',origin='id',days=90,due=2,ts=2,before=1,after=2,measured=3,done=1)])
 def insight_file(self,fid,index=-1):return dict(path='file.bin',detail=dict(tiles=[1,3],step=1,maximum=3,p99=None,fragments=1,worst=[[0,1024,500,2,1024,[40,200,500]]]),trend=[]) if index<0 else dict(readings=[1,2,3])
 def survey_view(self,*args):return dict(item=dict(stamp=1,sector=512,total=1048576,done=1048576,block=1048576,elapsed_ms=1,depth=25,counts=[2048]*512,cells=[1]*512,limit=20),rows=[[1,1,25,1048576,1048576,'OK']],last=[1]*512,slow=[0]*512,visits=[1]*512)
 def link_view(self,*args):return dict(model='NVMe test',pcie_cur_gen=4,pcie_max_gen=5,firmware='12.34',trim=True)
 def game_selection(self,paths):return dict(game_root='D:\\Games' if len(paths)>1 else paths[0],game_roots=paths)
 def browse_folder(self,*args):return 'D:\\Games\\Second'
 def library_view(self,*args):return [dict(name='Demo',path='D:\\Games\\Demo',source='Steam',avg=900)]
 def plan_budget(self,*args):return dict(rows=[dict(path='file.bin',cost=1024,seconds=2)],version=1,bytes=1024,seconds=2,considered=1)
 def quick_files(self,*args):return dict(info=dict(state='OK',root='demo.bin',eligible=7,read=3,slow=2,skipped=0,bytes=1000,rows=[]),running=False)

 def diag_view(self,raw=False,slot=-1,lba=''):
    return dict(data=dict(bins=[1]*12,total=524288,sector=512,disk=0,cells=[1]*512,block=1048576,done=524288),pair=dict(paired=1,target='test',block=1048576,pre=[2]*12,post=[1]*12),paths=[[0,1,'<img src=x>',0]],edges=[.25,.5,1,2,4,8,16,32,64,128,256],active=False,first=0,last=1)
 def release_info(self,download='',expected=''):
    if download:return dict(path='Test.exe')
    return dict(newer=True,tag='v14.0',sha256='a'*64,notes='<b>Demo</b>')
 def update_preferences(self,enabled,skip,download=False,install=False):return dict(ok=True)
 def lab_estimate(self):return dict(bytes=1024,seconds=1)
 def v4_preview(self,cfg):return dict(ok=True,version=31,disk=2,guid='VOLTEST',temp=42,age=32,retest=True,tasks=['TiWorker.exe'],gib=3,limit=120,count=1)
 def protection_target(self,path):return dict(system=False,guid="TEST",health=99)
 def ez_volume(self,path):return dict(system=path.startswith('C:'),guid='TEST',root=path[:3])
 def reset_defaults(self):return dict(ok=True,config=dict(method='safe'),options=dict(diagnostic=True))
 def set_theme(self,theme):return True
 def set_lang(self,lang):return True
 def get_init_info(self):return dict(version='15.0.4',drives=[],dry_queue={},dry_queue_ver=0,last_config={},custom_profiles={})
 def lab_options(self):return dict(safe=False,selective=False,adaptive=False,exclude='',hours=168,rate=0,interval=0,auto=False)
 def lab_save(self,values,base):return dict(ok=True,options=values)
 def lab_tick(self,force):return {}
 def lab_pending(self):return 0
 def lab_trend(self,fid):return [dict(avg=50,ts=1)]
 def lab_view(self,rid,q,cell,resolution=512,metric="speed",rechecked=False):
    row=dict(id='a',ts=42,disk='d',mode='DRY-RUN',target='folder',avg=55)
    return dict(runs=[row],run=dict(**row,data=dict(before=dict(temp_c=30),status='ok',stats={})),cells=[[50,100]]+[None]*511,items=[dict(id=1,path='<script>bad</script>',avg=50)],journal=[],due=[])
 def get_state(self,*args):return {}
 def get_drives(self,*args):return []
 def save_config(self,*args):return {}
 def save_preferences(self,*args):return {}
w=webview.create_window('SSD UI 193 isolated',html=html,js_api=MockUI(),hidden=True,width=1390,height=900)
done=False
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.main import protect_webview
protect_webview(w,html)
def test():
 global done
 try:
    time.sleep(2)
    print(w.evaluate_js("typeof labOpen+' '+document.getElementById('brandSub').textContent"))
    js=Path(__file__).with_name('test_ui_100.js').read_text('utf-8-sig').strip()
    w.run_js(js+".then(x=>window.testRes=x).catch(e=>window.testRes=String(e)+' '+e.stack)")
    for i in range(360):
        time.sleep(.15)
        result=w.evaluate_js('window.testRes||null')
        if result:break
    if not result:print(w.evaluate_js("window.whereTest"))
    print(len(result) if isinstance(result,list) else result)
    done=isinstance(result,list) and len(result)==542
 except Exception:traceback.print_exc()
 finally:w.destroy()
with tempfile.TemporaryDirectory() as d:webview.start(test,gui='edgechromium',storage_path=d)
sys.exit(0 if done else 1)
