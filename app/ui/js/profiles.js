function matchProfile(d){
 if(!d)return null;
 if(['SATA','ATA'].includes(d.bus_type))return ['preSata',250,4];
 if(d.bus_type!=='NVMe')return null;
 const n=Number(d.pcie_cur_gen||d.pcie_max_gen);
 return n>=5?['preG5',3500,8]:n===4?['preG4',2500,8]:n===3?['preG3',1500,8]:null
}
function showProfile(){
 const d=(state.lastDrives||[]).find(d=>normDriveVal($('targetInput').value).startsWith(normDriveVal(d.drive)));
 const p=matchProfile(d);
 $('profile11').textContent=p&&xo.auto_profile&&!manualProfile&&applied12===autoKey&&!!applied12&&+$('thresholdInput').value===p[1]&&+$('minSizeInput').value===p[2]?
  t('profiles.auto_profile')+$(p[0]).textContent+(d.pcie_cur_width?' ×'+d.pcie_cur_width:''):'';
 const speed=+$('thresholdInput').value,min=+$('minSizeInput').value;
 for(const [id,n,m] of [['preSata',250,4],['preG3',1500,8],['preG4',2500,8],['preG5',3500,8]]){
  const on=speed===n&&min===m;$(id).classList.toggle('picked12',on);$(id).setAttribute('aria-pressed',String(on))
 }
}
function autoProfile(force=false,resolved=''){
 if(force)setTimeout(calibratedHint12,120);
 const target=normDriveVal($('targetInput').value);
 const d=(state.lastDrives||[]).find(x=>normDriveVal(x.drive)===(resolved||target));
 if(!d&&!resolved&&target.length>3&&xo.auto_profile&&!state.running&&!manualProfile&&force){
  api12().ez_volume(target).then(v=>{if(v.root&&normDriveVal(v.root).length===3&&normDriveVal($('targetInput').value)===target&&!manualProfile)autoProfile(true,normDriveVal(v.root))}).catch(()=>{})
 }
 if(target.length>3&&!resolved&&!force)return;
 const key=target+'|'+(d?.phys_num??'')+'|'+(d?.model||'');
 if(key!==autoKey){if(autoKey)manualProfile=false;autoKey=key;applied12=''}
 const p=matchProfile(d);
 if(p&&xo.auto_profile&&!state.running&&state.uiMode!=='ez'&&(!manualProfile||force)&&(!applied12||applied12!==key||force)){
  applied12=key;$('thresholdInput').value=p[1];$('minSizeInput').value=p[2];updateP5()
 }
 showProfile()
}
