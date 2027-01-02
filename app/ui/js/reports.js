async function xrender(tab){
 cancelBenchmark151();
 const navFocus=$('xnav').contains(document.activeElement);
 const gen=++xgen;xt=tab;xnote('');
 const tabs=[t('reports.settings'),t('reports.history_smart'),t('reports.schedule'),t('reports.recovery'),t('reports.help'),t('language.updates'),t('wizard.latency_lba'),t('wizard.age_files'),t('wizard.coverage'),t('reports.budget'),t('wizard.results_v1_v4'),t('queue.games'),t('wizard.connection'),'Benchmark'];
 const inline=$('lab20').classList.contains('inline15');
 const grouped=inline&&current15!==labPage15;
 const settingsOnly=!inline&&tab===0;
 const title=settingsOnly?t('reports.settings'):'SSD Lab';
 $('lab20').querySelector('strong').textContent=title;
 $('lab20').setAttribute('aria-label',title);
 $('xnav').hidden=settingsOnly;
 $('xnav').innerHTML=settingsOnly?'':tabs.map((v,i)=>!grouped&&i===0?'':xbtn(v,'xrender('+i+')','btn btn-sm '+(tab===i?'chosen':''))).join('');
 if(grouped)subnav15(tab);
 else $('xnav').querySelector('.chosen')?.setAttribute('aria-current','page');
 if(navFocus)$('xnav').querySelector('.chosen')?.focus({preventScroll:true});
 $('xstate').textContent=settingsOnly?'':t('reports.save_changes_before_switching_tabs');
 $('xfoot').innerHTML=[0,2].includes(tab)?xbtn(t('reports.save_settings'),'xsave()','btn btn-primary'):'';
 const b=$('xbody');b.scrollTop=0;b.textContent='…';
 if(tab===0){b.innerHTML=xform(xfields())+xnum('min_age',t('reports.minimum_file_age_days_scan_0_all'))+'<h3>'+t('reports.limits_0_disables_limit')+'</h3><div class="xline">'+xnum('rate','MB/s')+xnum('interval',t('reports.days_between_refreshes'))+'</div><h3>'+t('reports.exclusions_one_path_pattern_per_line')+'</h3><textarea class="input" id="xxexclude" placeholder="*.vhdx&#10;D:\\Archive">'+xe(xo.exclude)+'</textarea>';
 const syncAuto=()=>{if($('xxauto')){const locked=!!($('xxdiagnostic')?.checked??xo.diagnostic);$('xxauto').disabled=locked;if(locked)$('xxauto').checked=false}};
 $('xxdiagnostic')?.addEventListener('change',syncAuto);syncAuto();return}
 if(tab>=7){try{await [insights12,coverage12,budget12,outcomes12,games12,link12,benchmark131][tab-7](b,gen)}catch(e){if(gen===xgen)b.textContent=String(e)}return}
 if(tab===6){diagPanel(b,gen);return}
 if(tab===5){renderUpdates(b);return}
 if(tab===4){b.innerHTML=help12()+xhelp();return}
 try{
 const v=await window.pywebview.api.lab_view(xr,xq,xc);if(gen!==xgen)return;if(v.error){b.textContent=v.error;return}
 if(v.invalid)xnote(t('reports.skipped_damaged_records')+' · '+v.invalid);
 if(tab===2){b.innerHTML=xform(xplans())+'<p>'+xnum('hours',t('reports.scan_interval_hours'))+'</p>'+t('reports.only_while_app_open_no_automatic_refresh')+'<p>'+xe(xo.target)+' · '+xd(v.plan)+'</p>'+xbtn(t('reports.run_pending_checks_now'),'xnow()')+xtable([t('reports.when'),t('heatmap.file'),'Status'],v.due.map(d=>[d.boot?'Restart':xd(d.due),xe(d.path),d.done===1?'SHA ✓':d.done===-2?'⚠ SHA-256':d.done?'⚠':'…']));return}
 if(tab===3){const dMsg=xo.diagnostic?t('lab.blocked_by_diagnostics_only_mode_ssd_lab'):'';b.innerHTML=(v.incidents||[]).map(h=>'<div class="xline" style="border:1px solid currentColor;padding:10px;overflow-wrap:anywhere"><strong>'+t('reports.integrity_hold')+'</strong> '+xe(h.disk)+' · '+xe(h.stamp)+' · '+xe(h.reason)+' · '+xe(h.path)+'<br>'+t('reports.compare_file_trusted_backup_check_ntfs_after')+'</div>').join('')+xbtn(t('reports.find_tmp_bak_current_target'),'xfind()')+'<p>'+t('reports.unfinished_operations_recovery_creates_new_copy_beside')+'</p>'+(xo.diagnostic?'<p style="color:var(--amber);font-weight:600;">'+xe(dMsg)+'</p>':'')+xtable(['Status',t('hColPath'),''],v.journal.map(j=>[xe(j.stage)+'<br>'+xd(j.ts),xe(j.path)+'<br>'+xe(j.data.tmp)+'<br>'+xe(j.data.bak),(['PENDING_VERIFY','UNVERIFIED_IDENTITY'].includes(j.stage)&&j.data.reason==='final_identity_unverified'&&!j.data.sha?['dismiss_unverified']:j.stage==='PENDING_VERIFY'?['compare','verify_v2']:['compare','resume','tmp','bak','dismiss']).map((a,i)=>{const dis=xo.diagnostic&&['tmp','bak'].includes(a);return xbtn(a==='dismiss_unverified'?cs15('Uzavřít bez ověření','Dismiss unverified'):a==='verify_v2'?t('reports.finish_verification'):a==='dismiss'?t('reports.dismiss'):[t('reports.compare'),'Scan','+ TMP','+ BAK',t('reports.dismiss')][i],"xrecover("+j.id+",'"+a+"')",'btn btn-sm',dis,dis?dMsg:'')}).join(' ')]));return}
 if(!v.run){b.textContent=t('reports.run_scan_history_enabled_first');return}
 xr=v.run.id;const d=v.run.data;
 let s=xrunToolbar(v,d,'xrender(xt)','xnote');
 s+=outcomeHtml(d);
 s+='<h3>SMART · '+xe(v.run.disk)+'</h3>'+xtable(['SMART',t('wizard.before'),t('wizard.after'),'Δ'],Object.keys(d.before).map(k=>[xe(k),xe(d.before[k]),xe(d.after?.[k]),xe(d.delta?.[k])]));
 s+='<p>'+t('reports.program_writes_bytes')+' · '+xe(d.stats?.refreshed_bytes)+' · '+xe(d.program_gib)+' GiB / '+t('reports.device')+' '+xe(d.device_gib)+' GiB · '+t('reports.no_gain')+' '+(d.no_gain||0)+'</p><details><summary>BitLocker · I/O</summary><pre>'+xe(d.bitlocker||'—')+'\n'+xe(JSON.stringify(v.live||{},null,2))+'\n'+xe(JSON.stringify(d.io?.slice(-10)))+'</pre></details>';
 s+='<h3>'+t('reports.compare_runs_disks')+'</h3>'+xtable([t('hColTime'),'SSD','AVG MB/s','°C','Used %','TB'],v.runs.map((r,i)=>[xbtn(xd(r.ts),"xchoose(this.dataset.id)",'xlink').replace('<button','<button data-id="'+xe(r.id)+'"')+' '+xe(r.mode),xe(r.model||r.disk)+'<br>'+xe(r.target),'<meter min="0" max="'+Math.max(1,...v.runs.map(v=>v.avg||0))+'" value="'+(r.avg||0)+'"></meter> '+xn(r.avg),xn(r.temp),xn(r.wear),xe(r.writes)]))
 b.innerHTML=s
 }catch(e){xnote(e)}
}
async function xtrend(id){
 try{await xtrendChecked(id)}catch(e){xnote(e)}
}
async function xtrendChecked(id){
 const trend=api12().decline12?await api12().decline12(id):null;
 const a=await window.pywebview.api.lab_trend(id);if(a?.error||trend?.error){xnote(a.error||trend.error);return}const max=Math.max(1,...a.map(f=>f.avg||0));
 const trendView=$('xtrend');if(!trendView)return;
 if(trend&&(trend.error||![trend.reference,trend.current,trend.days,trend.pct].every(Number.isFinite))){
   trendView.textContent=trend.error||t('reports.incomplete_measurement_history');return
 }
 trendView.innerHTML=(trend?'<p>'+trend.reference+' → '+trend.current+' MB/s · '+trend.days+' d · Δ '+(-trend.pct)+' % '+(trend.repeated?t('reports.repeated_decline'):trend.pct>=30?t('reports.repeat_scan'):'')+'</p>':'')+xtable([t('hColTime'),'AVG MB/s','P5','Score',t('wizard.after'),'Status'],a.map(f=>[xd(f.ts),'<meter max="'+max+'" value="'+(f.avg||0)+'"></meter> '+xn(f.avg),xn(f.p5),xn(f.score),xn(f.after),xe(f.status)]));trendView.scrollIntoView()
}
async function xexport(noteTarget='xnote'){
 const out=(noteTarget==='hmNote'?hmNote:xnote);
 try{const result=await api12().lab_export(xr);out(result?.error||result)}catch(e){out(e)}
}
async function xnow(){try{const r=await window.pywebview.api.lab_tick(true);if(r.ok)$('lab20').close();else xnote(r.error||cs15('Probíhá jiná úloha','Busy'))}catch(e){failure131(e)}}
async function xfind(){try{xnote('…');const r=await window.pywebview.api.lab_find($('targetInput').value.trim());xnote(JSON.stringify(r,null,2))}catch(e){xnote(e)}}
async function xrecover(id,a){
 const restore=['tmp','bak'].includes(a);
 if(restore&&xo.diagnostic){xnote(t('reports.blocked_by_diagnostics_only_mode'));return}
 if((restore||a==='dismiss'||a==='dismiss_unverified')&&arguments[2]!==true){
 xnote(a==='dismiss_unverified'?cs15('Chybí původní SHA-256. Zkontroluj soubor proti záloze. Uzavřít záznam bez ověření a beze změny souboru?','Original SHA-256 unavailable. Compare with your backup. Close this entry without verifying or changing the file?'):restore?t('reports.create_separate_copy_may_be_incomplete'):t('reports.dismiss_entry_without_deleting_files'));
 $('xfoot').innerHTML=xbtn(t('reports.confirm')+' '+(a==='dismiss_unverified'?t('reports.dismiss'):a)+' #'+id,"xrecover("+id+",'"+a+"',true)")+xbtn(t('modalCancel'),'xrender(3)');return}
 $('xfoot').innerHTML='';
 if(a==='dismiss_unverified')a='dismiss';
 try{const r=await window.pywebview.api.lab_recover(id,restore?'restore':a,a);
 if(r.fragment&&restore){
   const desc=t('reports.unverified_backup_export_separately_as_unverified_fragment')+' '+r.size+' / '+(r.expected??'?')+' B';
   if(await confirm131(desc)){
     const copy=await window.pywebview.api.lab_recover(id,'fragment',a);
     xnote(copy.error||t('reports.unverified_fragment')+copy.out)
   }
   return
 }
 if(r.target){$('lab20').close();setMode(false);restoreGames();$('targetInput').value=r.target;highlightActiveDrive();return}
 if((a==='dismiss'||a==='verify_v2')&&r.ok)await xrender(3);
 xnote(r.error||r.out||(r.copies?JSON.stringify(r.copies,null,2):'OK'))}catch(e){xnote(e)}
}
