function xfields(){return [
 ['calibrate12',t('benchmark.ssd_calibration'),t('lab_settings.before_scan_wizard_samples_7_12_large')],
 ['pause12',t('lab_settings.pause_low_gain'),t('lab_settings.pause_once_between_files_below_10_median')],
 ['auto_profile',t('lab_settings.profile_by_generation'),t('lab_settings.selecting_drive_pro_sets_threshold_minimum_size')],
 ['auto_block',t('lab_settings.adaptive_block_size'),t('lab_settings.auto_next_threshold_also_selects_1_16')],
 ['repeat_blocks',t('lab_settings.retest_slow_blocks'),t('lab_settings.below_manual_mb_s_threshold_full_block')],
 ['skip_low',t('lab_settings.skip_repeated_low_gains'),t('lab_settings.two_refreshes_same_file_below_10')],
 ['stop_low',t('lab_settings.stop_low_gain'),t('lab_settings.median_below_10_last_10_verified_refreshes')],
 ['adaptive',t('lab_settings.adaptive_threshold'),t('lab_settings.after_five_samples_uses_half_75th_percentile')],
 ['selective','Selective Block Refresh · '+t('lab_settings.experimental'),t('lab_settings.confirmed_slow_clusters_only_requires_new_queue')],
 ['diagnostic',t('target.diagnostics_only'),t('lab_settings.blocks_refresh_restoring_copies_trim_buttons_are')],
 ['history',t('lab_settings.history_map'),t('lab_settings.store_scan_paths_measurements_locally_refreshes_always')],
 ['auto',t('lab_settings.selective_auto_trim_outside_v4'),t('lab_settings.only_after_refresh_off_diagnostics')],
 ['load',t('lab_settings.watch_disk_load'),t('lab_settings.wait_up_10_s_queue_latency_settle')],
 ['low',t('lab_settings.low_priority'),t('lab_settings.use_background_mode_worker')],
 ['battery',t('lab_settings.pause_battery'),t('lab_settings.resume_ac_power')]
]}
function xplans(){return [
 ['long_term',t('lab_settings.verify_after_30_90_180_days'),t('lab_settings.new_sha_verified_refreshes_app_must_be')],
 ['delay',t('lab_settings.verify_after_24_h_7_days'),t('lab_settings.new_sha_verified_refreshes_disabling_pauses_pending')],
 ['reboot',t('lab_settings.verify_after_reboot'),t('lab_settings.independent_read_only_speed_sha_256_check')],
 ['schedule',t('lab_settings.periodic_scan'),t('lab_settings.saves_current_target_settings_saving_resets_next')]
]}
function xform(rows){return '<div id="xfields">'+rows.map(([k,t,d])=>'<label><input id="xx'+k+'" type="checkbox" '+(xo[k]?'checked':'')+'><b>'+t+'</b><small>'+d+'</small></label>').join('')+'</div>'}
function xnum(k,t){return '<label>'+t+' <input class="input" type="number" style="width:92px" min="0" id="xx'+k+'" value="'+xo[k]+'"></label>'}
async function xsave(){
 const opt={...xo};
 for(const k in opt){let el=$('xx'+k);if(el)opt[k]=el.type==='checkbox'?el.checked:el.value}
 opt.safe=false;
 try{const res=await window.pywebview.api.lab_save(opt,collectConfig());if(!res.ok)return xnote(res.error);
 const enabled=!xo.auto_profile&&res.options.auto_profile;xo=res.options;calibratedHint12();updateEzDrives12();labLabel();highlightActiveDrive();if(enabled)autoProfile(true);await xrender(xt);xnote(t('updates.saved'))}catch(e){xnote(e)}
}
function xtable(h,rows){return '<table><thead><tr>'+h.map(v=>'<th>'+xe(v)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
function labOpen(){xr='';xc=-1;xq='';if(!$('lab20').open)$('lab20').showModal();xrender(1)}
function xchoose(id){
 xr=id;xc=-1;
 if($('tab-heatmap')?.classList.contains('active'))loadHeatmapTab();
 if($('lab20')?.open)xrender(xt);
}
function xfilter(n){
 xc=n;
 const qEl=$('xquery');
 if(qEl)xq=qEl.value;
 if(!$('tab-heatmap')?.classList.contains('active')){switchTab('heatmap');return;}
 loadHeatmapTab();
}
function xrunToolbar(v,d,refreshExpr,noteTarget){
 return '<div class="xline"><select class="input" style="max-width:65%" onchange="xchoose(this.value)">'+v.runs.map(r=>'<option value="'+xe(r.id)+'" '+(r.id===xr?'selected':'')+'>'+xd(r.ts)+' · '+xe(r.mode)+' · '+xe(r.target)+'</option>').join('')+'</select>'+xbtn('HTML',"xexport('"+noteTarget+"')")+xbtn('↻',refreshExpr)+'</div><div class="hm-status">'+xe(d.status)+'</div>';
}
async function loadHeatmapTab(){
 const b=$('hmBody');if(!b)return;
 const gen=++hmGen;hmNote('');
 if(!b.innerHTML.trim())b.innerHTML='<div class="hm-empty">…</div>';
 try{
 const v=await window.pywebview.api.lab_view(xr,xq,xc,mapSize,mapKind,!!xr&&xr===verifiedRun12);if(gen!==hmGen)return;if(v.error)return failure131(v.error);
 if(!v.run){b.innerHTML='<div class="hm-empty">'+t('lab_settings.run_scan_history_enabled_first_ssd_lab')+'</div>';return}
 xr=v.run.id;const d=v.run.data;
 let s=xrunToolbar(v,d,'loadHeatmapTab()','hmNote');


 const more=api12().comparison12?await api12().comparison12(xr,'',mapSize,xr===verifiedRun12):null;
 if(gen!==hmGen)return;
 s+=comparisonHtml12(v,more);
 if(!v.cells.some(Boolean))s+='<p>'+t('lab_settings.no_comparable_regions_select_minimum_legacy_records')+'</p>';
 s+=mapHtml(v.cells);
 s+='<div class="xline"><input class="input" id="xquery" value="'+xe(xq)+'" placeholder="'+xe(t('lab_settings.filter_files_by_path'))+'" onkeydown="if(event.key===&quot;Enter&quot;)xfilter(xc)">'+xbtn(t('lab_settings.filter')+(xc>=0?' #'+xc:''),'xfilter(xc)')+xbtn(t('lab_settings.all_regions'),'xfilter(-1)')+'<span style="font-size:11.5px;color:var(--text-dim);">· max. 300</span></div><div id="xtrend"></div>';
 s+=xtable([t('lab_settings.file_trend'),'AVG','P5','Min',t('lab_settings.limit'),t('wizard.slow'),'Score',t('wizard.after'),'Δ %'],v.items.map(f=>[xbtn(f.path,'xtrend('+f.id+')','xlink')+'<br><span style="color:var(--text-dim);font-size:11px;">'+xe(f.status)+(f.retry12?' ⚠':'')+'</span>',xn(f.avg),xn(f.p5),xn(f.worst),xn(f.lim),(f.slow??'—')+'/'+(f.count??'—'),xn(f.score),xn(f.after),f.avg&&f.after?xn((f.after/f.avg-1)*100)+(f.after<=f.avg?' ⚠':''):'—']));
 b.innerHTML=s;
 bindMap();if(more?.panels)drawPanels12(more);
 }catch(e){if(gen===hmGen)hmNote(e)}
}
