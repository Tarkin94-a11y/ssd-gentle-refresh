async function games12(b,gen){
 const games=await api12().library_view();if(games.error)return failure131(games.error);
 if(gen!==xgen)return;
 const selected=new Map(gameRoots.map(p=>[normDriveVal(p),p]));
 const options=[
  ['packs12',!gameRoot||gameArchives,t('library.game_archives_only')],
  ['gameSaves',gameSaves,t('library.skip_saves_settings')],
  ['gameMods',gameMods,t('library.skip_mods')],
  ['gameCheck',gameCheck,t('library.check_games_launchers_before_scan_too')]
 ];
 b.innerHTML='<h3>'+t('library.game_mode')+'</h3><p>'+t('library.select_games_add_folders_one_volume_nested')+'</p>'+
 '<div class="xline">'+options.map(([id,on,name])=>'<label><input id="'+id+'" type="checkbox" '+(on?'checked':'')+'> '+name+'</label>').join('')+'</div>'+
 '<p>'+t('library.extension_filter_includes_dat_bin_review_queue')+'</p>'+
 '<div class="xline"><button class="btn" id="add12">'+t('library.add_folder')+'</button><button class="btn" id="addTarget">'+t('library.add_current_target')+'</button><button class="btn" id="emptyGames">'+t('library.clear_selection')+'</button></div>'+
 '<div id="pickedGames" style="margin:10px 0;max-height:150px;overflow:auto"></div>'+
 '<h3>'+t('library.detected_installations')+'</h3>'+
 xtable([t('library.game'),t('library.source'),t('library.measured_gib'),'AVG',t('library.slow_gib'),t('library.refreshed')],games.map((g,i)=>['<label style="cursor:pointer"><input type="checkbox" data-game="'+i+'">'+xe(g.name)+'</label><br>'+xe(g.path),xe(g.source),gib12(g.size),xn(g.avg),gib12(g.slow),xd(g.last)]));

 $('xstate').textContent=t('library.apply_selection_then_start_from_main_window');
 $('xfoot').innerHTML='<button class="btn btn-primary" id="useGames"></button>';
 const use=$('useGames');
 function draw(){
  const list=$('pickedGames');list.replaceChildren();
  for(const [k,path] of selected){
   const row=document.createElement('div'),remove=document.createElement('button');
   row.style.overflowWrap='anywhere';remove.className='btn btn-sm';remove.textContent='×';remove.title=t('library.remove')+path;
   remove.onclick=()=>{selected.delete(k);draw()};
   row.append(remove,' '+path);list.append(row)
  }
  b.querySelectorAll('[data-game]').forEach(el=>{el.checked=selected.has(normDriveVal(games[+el.dataset.game].path))});
  use.disabled=state.running||!selected.size;
  use.textContent=t('library.apply_selection')+' ('+selected.size+')'
 }
 function add(path){
  if(!path)return;
  selected.set(normDriveVal(path),path);draw()
 }
 $('add12').onclick=async()=>{const p=await api12().browse_folder($('targetInput').value);if(p&&gen===xgen)add(p)};
 $('addTarget').textContent+=' · '+$('targetInput').value.trim();
 $('addTarget').style.cssText='max-width:100%;overflow:hidden;text-overflow:ellipsis';
 $('addTarget').title=$('targetInput').value.trim();
 $('addTarget').onclick=()=>add($('targetInput').value.trim());
 $('emptyGames').onclick=()=>{selected.clear();draw()};
 b.querySelectorAll('[data-game]').forEach(el=>el.onchange=()=>{
  const path=games[+el.dataset.game].path;
  if(el.checked)add(path);else{selected.delete(normDriveVal(path));draw()}
 });
 use.onclick=async()=>{
  if(state.running||use.disabled)return;
  const paths=[...selected.values()];
  use.disabled=true;
  try{
   const r=await api12().game_selection(paths);
   if(gen!==xgen||!$('lab20').open||state.running)return;
   if(r.error)return xnote(r.error);
   if(JSON.stringify(paths)!==JSON.stringify([...selected.values()]))return;
   if(!$('packs12').checked&&r.game_roots.some(p=>normDriveVal(p).length===3))return xnote(t('library.enable_archive_filter_entire_drive'));
   gameRoot=r.game_root;gameRoots=r.game_roots;gameArchives=$('packs12').checked;
   gameSaves=$('gameSaves').checked;gameMods=$('gameMods').checked;gameCheck=$('gameCheck').checked;
   $('lab20').close();$('targetInput').value=gameRoot;setMode(false);manualProfile=false;
   autoProfile(true);highlightActiveDrive();scheduleSaveConfig();
   if(state.uiMode!=='ez')page15(2)
  }catch(e){xnote(String(e))}finally{draw()}
 };
 draw()
}
