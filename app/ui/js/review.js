function outcomeHtml(d){
 const o=d.outcome;
 if(!o)return '';
 const size=n=>(n/2**30).toFixed(2)+' GiB';
 const metrics=[['avg','AVG MB/s'],['p5','P5 MB/s'],['slow',t('heatmap.slow_blocks')]];
 const rows=metrics.filter(([k])=>o[k]).map(([k,name])=>[name,...o[k],o[k][0]?((o[k][1]/o[k][0]-1)*100).toFixed(1)+'%':'—']);
 let html='<h3>'+t('review.refresh_results')+'</h3>';
 if(rows.length)html+=xtable(['',t('wizard.before'),t('wizard.after'),'Δ'],rows);
 html+='<p>'+t('review.faster')+' '+size(o.improved)+' · ±5 % '+size(o.flat)+' · '+t('review.slower')+' '+size(o.slower)+'</p><p>'+t('review.written')+' '+size(d.stats?.refreshed_bytes||0)+' · '+t('review.unpaired')+' '+o.unpaired+' · '+xe(d.before?.temp_c)+' → '+xe(d.after?.temp_c)+' °C</p>';
 if(d.stop_low)html+='<b>'+t('review.stopped_low_gain')+'</b>';
 if(d.saved_seconds!=null)html+='<p>'+t('review.estimated_savings_one_read')+' · '+xn(d.saved_seconds)+' s</p>';
 if(d.checks?.length)html+=xtable([t('review.check'),t('hColPath'),'Refresh','MB/s'],d.checks.map(([p,t,status,avg,orig])=>[xd(t),xe(p),xn(orig),status===1?xn(avg):status===-2?'⚠ SHA-256':status?'⚠':'…']));
 return html;
}
async function showReview(){try{return await showReviewInner()}catch(e){failure131(e)}}
async function showReviewInner(){
 let r=await window.pywebview.api.review_result();
 if(!r.mode||state.lastReview===r.id){
   if(!r.mode&&state.uiMode==='ez'&&!state.running&&wiz.started==='guide'){wiz.started='';wPage(1)}
   return
 }
 state.lastReview=r.id;
 if(r.mode==='CHECK12'){openMaps12(r.origin,true);return}
 if(r.mode==='DRY-RUN'){calibratedHint12();if(state.uiMode==='ez')updateEzDrives12()}

 if(r.mode==='DRY-RUN'&&wiz.started==='guide'&&wiz.scope===wScope()){
   if(r.version!==state.dryQueueVer){wReset();wRefresh();return}
   const full=await api12().review_result('',r.version,wiz.cap);
   if(full.id!==r.id||!full.selection||wiz.scope!==wScope()||state.running){wReset();wRefresh();showToast(full.error||'Scan changed','err');return}
   r=full;wiz.scan=r;wiz.version=r.version;wiz.estimate=null;wiz.started='';wPage(2);
   if(state.uiMode==='ez')return;
 }
 if(r.mode==='APPLY'){wiz.result=r;wiz.effect=null;wiz.scan=null;wPage(4)}
 if(r.mode==='DRY-RUN'&&full4Active()&&r.queue?.full4&&!r.queue.stopped)return review4(r.queue,null,null,r.warning?t('review.smart_warning_check_drive'):'');
 const box=$('review6');
 let html='';
 if(r.mode==='APPLY'){
   html='<p>'+xe(r.data.status)+'</p>'+outcomeHtml(r.data);
   if(api12().comparison12){
     let result={};
     try{result=await api12().comparison12(r.id,'',512)}catch(e){showToast(String(e),'err')}
     if(wiz.result?.id!==r.id)return;
     wiz.maps=result?.panels;
     if(result?.effect){wiz.effect=result.effect;wiz.stamp='';
       xr=r.id;mapKind='share12';xc=-1;
       html+=panel12({...result.effect,id:r.id})+xbtn(t('wizard.compare_maps'),"$('review6').close();openMaps12(xr,false)");
     }
   }
   const detailsStart=html.length;
   if(r.data.adaptive12)html+='<p>'+t('review.median_gain')+' '+r.data.adaptive12.gain+' % · '+(r.data.adaptive12.action==='pause'?t('review.recheck_before_further_writes'):t('review.gain_above_limit'))+'</p>';
   if(r.data.launcher_warning12)html+='<p>'+xe(r.data.launcher_warning12)+'</p>';
   if(r.data.launcher12)html+='<p>'+t('review.game_guard_checked_markers')+' '+r.data.launcher12.markers+' · SHA-256 '+(r.data.game_verified12||0)+'</p>';

   if(r.data.windows113){
    const pre=r.data.windows113.before||{},post=r.data.windows113.after||{};
    html+=xtable(['Windows',t('wizard.before'),t('wizard.after')],[...new Set([...Object.keys(pre),...Object.keys(post)])].map(k=>[xe(k),xe(pre[k]),xe(post[k])]));
   }
   if(r.data.v4_rows)html+='<h4>V4 System Safe</h4>'+r.data.v4_rows.map(([k,v])=>xe(k)+' · '+xe(String(v))).join('<br>');
   if(r.data.hybrid_rows)html+=xtable([xe(r.data.stats?.move_mode||'V2'),t('review.count'),'GiB'],r.data.hybrid_rows.map(([name,count,gb])=>[xe(name),xe(count),Number(gb).toFixed(3)]));
   if(r.data.stats?.move_mode) {
     const f=r.data.stats;
     html+='<p>'+t('review.verified_clusters')+' · '+xe(f.verified_clusters)+' · '+t('review.fragments')+' · '+xe(f.fragments_before)+' → '+xe(f.fragments_after)+' · '+t('review.resumed')+' · '+xe(f.resumed_files)+'</p>';
   }
   wiz.details=html.slice(detailsStart);
   if(state.uiMode==='ez'){wRefresh();return}
 }else{
   const gib=n=>(n/2**30).toFixed(2)+' GiB';
   html='<h3>'+t('wizard.scan_results')+'</h3><p>'+t('wizard.read')+' '+gib(r.stats.scanned_bytes)+' · '+t('wizard.slow_files')+' '+r.count+'</p>';
   if(r.stats.peak_c!=null)html+='<p>'+t('review.peak_sampled_temperature')+' · '+xe(r.stats.peak_c)+' °C</p>';
   if(r.stats.errors)html+=t('review.scan_encountered_errors_check_log');
   else if(r.warning)html+=t('review.smart_warning_back_up_check_drive');
   else if(!r.count||!r.recommended)html+=t('review.recommendation_keep_data_unchanged');
   else html+=t('review.confirmed_severe_slowdown')+' · '+r.recommended+' · '+t('review.estimated_writes')+' '+gib(r.budget);
   if(!xo.diagnostic&&!r.warning&&r.count&&!r.stats.errors){
     html+='<p>'+t('review.choose_files_before_confirming_refresh')+'</p>';
     if(r.recommended)html+=xbtn(t('review.recommended'),"chooseReview('recommended',"+r.version+")",'btn btn-primary');
     html+=' '+xbtn(t('review.all_slow')+' · '+gib(r.total),"chooseReview('all',"+r.version+")");
   }
 }
 box.innerHTML=html+' <button class="btn" id="shareReview153">'+shareLabel153()+'</button> '+xbtn(t('wizard.close'),"$('review6').close()");
 const effect153=r.mode==='APPLY'?wiz.effect:null;
 $('shareReview153').onclick=()=>openCommunity153(r,effect153);
 if(!box.open)box.showModal();
}
async function chooseReview(choice,version){
 try{return await chooseReviewChecked(choice,version)}catch(e){showToast(String(e),'err')}
}
async function chooseReviewChecked(choice,version){
 const r=await window.pywebview.api.review_result(choice,version);
 $('review6').close();
 if(!r.queue)return showToast(r.error||'Busy','err');
 restoreGames(r.queue);$('targetInput').value=r.queue.target;
 syncDryQueue(r.queue,r.version);
 state.useDryQueue=true;
 highlightActiveDrive();
 setMode(true);
}
