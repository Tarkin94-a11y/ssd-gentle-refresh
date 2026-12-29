const api12=()=>window.pywebview.api;
const gib12=n=>n==null?'—':(n/2**30).toFixed(3);
const ages12=['0–29','30–89','90–179','180–364','365–729','730+','?'];

function quickOpen(){if(!$('lab20').open)$('lab20').showModal();xrender(13)}
function advice12(key){
 return ({
 health:t('insights.smart_warning_i_o_error_back_up'),
 busy:t('insights.concurrent_load_repeat_scan_while_idle'),
 hot:t('insights.at_least_65_c_repeat_after_cooling'),
 jitter:t('insights.some_reads_recovered_retry'),
 age:t('insights.files_year_older_are_much_slower_compare'),
 persistent:t('insights.slow_reads_persisted_retry_compare_multiple_scans'),
 unknown:t('insights.inconclusive_check_link_rescan_at_idle')
 })[key]
}
async function inspect12(id,index=-1){
 const box=$('detail12');if(!box)return;
 try{
 const f=await api12().insight_file(id,index);if(f?.error)return failure131(f.error);
 if(f.error)return xnote(f.error);
 if(f.readings){$('reads12').textContent=f.readings.join(' / ')+' MB/s';return}
 const d=f.detail;
 box.innerHTML='<h3>'+xe(f.path)+'</h3>'+(!d?t('insights.repeat_scan_history_details'):
 '<p>'+t('insights.extents')+' '+xn(d.fragments)+' · MAX '+xn(d.maximum)+' ms · P99 '+xn(d.p99)+' ms</p>'+
 '<div style="display:flex;gap:1px">'+d.tiles.map((ms,i)=>'<div title="#'+i*d.step+' · '+ms+' ms" style="flex:1;height:24px;background:'+(ms<=2?'#43bfad':ms<=8?'#58aafa':ms<=20?'#f3bf52':'#f27070')+'"></div>').join('')+'</div>'+
 '<p>'+t('insights.slowest_reads_click_offset_three_new_reads')+'</p><b id="reads12"></b>'+
 xtable(['Offset B','MiB','MB/s','ms','LBA',t('insights.initial_retry_mb_s')],d.worst.map(([off,n,v,t,lba,tr],i)=>[xbtn(off+'','inspect12('+id+','+i+')'),xn(n/1048576),v,t,lba??'—',tr.join(' / ')||'—'])))+
 xtable([t('insights.date'),t('hColStatus'),'AVG','P5',t('wizard.after')],f.trend.map(r=>[xd(r.ts),xe(r.status),xn(r.avg),xn(r.p5),xn(r.after)]));
 box.scrollIntoView({block:'start'})
 }catch(e){xnote(e)}
}
async function insights12(b,gen,rid='',age=-1,q=''){
 const r=await api12().insight_view($('targetInput').value.trim(),rid,q,age);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 if(r.invalid)showToast(t('heatmap.skipped_invalid_records')+' · '+r.invalid,'warn');
 const pick='<select id="irun" class="input" style="max-width:70%">'+r.runs.map(v=>'<option value="'+xe(v.id)+'" '+(r.chosen?.id===v.id?'selected':'')+'>'+xe(xd(v.ts)+' · '+v.target)+'</option>').join('')+'</select>';
 let s='<div class="xline">'+pick+'<input class="input" id="iq" value="'+xe(q)+'" placeholder="'+t('insights.path_contains')+'"><button class="btn" id="isearch">'+t('insights.search')+'</button></div>';
 s+='<h3>'+t('insights.age_since_file_modification')+'</h3>';
 if(!r.files.length)s+='<p>'+t('insights.no_match_check_filters_run_scan_history')+'</p>';
 s+=r.signs.map(v=>'<p>• '+xe(advice12(v))+'</p>').join('');
 if(r.ages.length)s+='<div style="display:flex;gap:4px;flex-wrap:wrap">'+r.ages.map((v,i)=>'<button data-age="'+i+'" style="border:1px solid var(--border);border-radius:5px;flex:1;padding:8px;color:inherit;background:'+(v.count?'hsla('+Math.round(135-1.35*v.slow)+',75%,45%,.32)':'transparent')+'">'+ages12[i]+' d<br>'+xn(v.avg)+'</button>').join('')+'</div>';
 if(r.ages.length)s+=xtable([t('insights.days'),'#','GiB','AVG MB/s','P5 MB/s',t('insights.slow_gib')],r.ages.map((v,i)=>['<button class="xlink" data-age="'+i+'">'+(i===age?'✓ ':'')+ages12[i]+'</button>',v.count,gib12(v.size),xn(v.avg),xn(v.p5),xn(v.slow)]));
 s+='<button class="btn" data-age="-1">'+t('insights.all_ages')+'</button><div id="detail12"></div>';
 s+=xtable([t('insights.file_details'),'GiB',t('insights.days'),'AVG','P5',t('insights.last_known_refresh')],r.files.map(v=>[xbtn(v.path,'inspect12('+v.id+')','xlink'),gib12(v.size),v.days??'?',xn(v.avg),xn(v.p5),xd(v.last)]));
 s+='<p>'+t('insights.up_200_files_by_score_avg_uses')+'</p>';
 b.innerHTML=s;
 const refresh=a=>insights12(b,++xgen,$('irun').value,a,$('iq').value).catch(xnote);
 $('irun').onchange=()=>refresh(-1);$('isearch').onclick=()=>refresh(age);
 b.querySelectorAll('[data-age]').forEach(v=>v.onclick=()=>refresh(+v.dataset.age))
}
function retentionMeter131(n,d){
 const text=percent131(n,d,2);
 return text==='—'?'—':'<meter max="150" value="'+text+'"></meter> '+text+'%'
}
async function outcomes12(b,gen,q=''){
 const r=await api12().insight_view($('targetInput').value.trim(),'',q);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 b.innerHTML=(r.invalid?'<p>'+t('heatmap.skipped_invalid_records')+' · '+r.invalid+'</p>':'')+'<h3>'+t('insights.methods_volume')+'</h3><p>'+t('insights.verified_refreshes_from_10_2_onwards_different')+'</p>'+
 xtable([t('insights.method'),t('insights.block_mib'),'#','GiB',t('insights.written_gib'),t('insights.before_s'),t('insights.after_s'),t('insights.saved_s'), 's/GiB'],r.methods.map(v=>[xe(v.method),v.block,v.count,gib12(v.size),gib12(v.cost),xn(v.before),xn(v.after),xn(v.before-v.after),v.cost?xn((v.before-v.after)*2**30/v.cost):'—']))+
 '<h3>'+t('insights.matched_groups_experimental')+'</h3><p>'+t('insights.latest_verified_refresh_per_path_same_block')+'</p>'+
 xtable(['MiB',t('insights.file_mib'),'MB/s','V','#','Δ %','GiB'],(r.matched||[]).map(v=>[v.block,['<16','16–64','64–256','256–1024','1024+'][v.band],v.mbs+'–'+(v.mbs+250),xe(v.method),v.n,v.gain,gib12(v.written)]))+
 '<h3>'+t('insights.retention_medians')+'</h3>'+
 xtable([t('insights.days'),'V','MiB','#',t('wizard.before'),t('wizard.after'),t('insights.later_mb_s'),t('insights.relative_post_refresh')],(r.retention||[]).map(v=>[xn(v.values[0]),xe(v.method),v.block,v.n,...v.values.slice(1).map(xn),retentionMeter131(v.values[3],v.values[2])]))+
 '<h3>'+t('insights.how_long_gain_lasted')+'</h3><input class="input" id="oq" value="'+xe(q)+'"><button class="btn" id="osearch">'+t('insights.filter_paths')+'</button>'+
 xtable([t('insights.file_run'),t('insights.days'),t('insights.due_measured'),t('wizard.before'),t('wizard.after'),t('heatmap.recheck'),'Δ %'],r.delays.map(v=>[xe(v.path)+'<br>'+xe(v.origin),v.days??'—',xd(v.due)+'<br>'+xd(v.ts),xn(v.before),xn(v.after),v.done===1?xn(v.measured):v.done===-2?'⚠ SHA-256':v.done===-1?'⚠': '…',v.measured&&v.after?xn((v.measured/v.after-1)*100):'—']))+
 '<p>'+t('insights.enable_checks_under_schedule_savings_estimate_one')+'</p>';
 $('osearch').onclick=()=>outcomes12(b,++xgen,$('oq').value).catch(xnote)
}
function budget12(b){
 b.innerHTML='<h3>'+t('insights.refresh_within_write_budget')+'</h3><p>'+t('insights.only_selected_queue_entries_estimated_savings_assume')+'</p>'+
 '<div class="xline"><input class="input" id="limit12" type="number" min=".001" step=".1" value="'+(+$('maxWriteInput').value||50)+'"> GiB<select id="order12" class="input"><option value="balance">'+t('insights.seconds_gib')+'</option><option value="gain">'+t('insights.largest_time_saving')+'</option><option value="small">'+t('insights.smallest_write')+'</option></select><button class="btn" id="preview12">'+t('insights.preview_plan')+'</button></div><div id="proposal12"></div>';
 let previous;
 async function plan(commit=-1){
  const limit=+$('limit12').value,order=$('order12').value;
  if(!Number.isFinite(limit)||limit<=0)return xnote('GiB > 0');
  if(commit!==-1&&previous!==JSON.stringify([limit,order]))return;
  const r=await api12().plan_budget(limit,order,commit);
  if(commit===-1&&(limit!==+$('limit12')?.value||order!==$('order12')?.value))return;
  if(!b.querySelector('#proposal12'))return;
  if(r.error){$('proposal12').textContent=r.error;return}
  if(commit!==-1){syncDryQueue(r.summary,r.version);await loadQueueTab();updateStartButton();xnote(t('insights.selection_saved_review_queue_before_refresh'))}
  previous=JSON.stringify([limit,order]);
  $('proposal12').innerHTML='<p>'+r.rows.length+' / '+r.considered+' · '+gib12(r.bytes)+' GiB · ≈ '+xn(r.seconds)+' s</p>'+
   (r.rows.length>200?'<p>'+t('insights.first_200_shown_confirming_selects_full_proposal')+'</p>':'')+
   (commit===-1&&r.rows.length?'<button class="btn btn-primary" id="commit12">'+t('insights.keep_only_these_files_selected')+'</button>':'')+
   xtable([t('heatmap.file'),'GiB','≈ s','s/GiB'],r.rows.slice(0,200).map(v=>[xe(v.path),gib12(v.cost),xn(v.seconds),xn(v.seconds*2**30/v.cost)]));
  if($('commit12'))$('commit12').onclick=async()=>{if(await confirm131(t('insights.change_queue_selection_file_count')+r.rows.length))plan(r.version).catch(xnote)}
 }
 $('preview12').onclick=()=>plan().catch(xnote);
 $('order12').onchange=$('limit12').oninput=()=>{$('proposal12').textContent=''}
}
