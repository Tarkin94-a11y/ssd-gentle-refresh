let gameRoot='',gameArchives=false,autoKey='',applied12='',manualProfile=false;
let gameRoots=[],gameSaves=true,gameMods=true,gameCheck=true;
function gameState(){
 return {game_root:gameRoot,game_archives:gameArchives,game_roots:gameRoots.slice(),
         game_saves:gameSaves,game_mods:gameMods,game_check:gameCheck}
}
function restoreGames(c={}){
 gameRoot=c.game_root||'';
 gameRoots=gameRoot?(Array.isArray(c.game_roots)?c.game_roots.slice():[gameRoot]):[];
 gameArchives=!!gameRoot&&!!c.game_archives;
 gameSaves=c.game_saves!==false;gameMods=c.game_mods!==false;gameCheck=c.game_check!==false
}
function showGames(){
 const on=!!gameRoot;
 $('gameEdit').textContent=on?t('queue.games')+' ('+gameRoots.length+')…':t('games.game_mode');
 $('gameOnlyLabel').textContent=t('games.archives_only');
 $('gameOnly').checked=on&&gameArchives;
 $('gameOff').style.display=on?'':'none';
 $('gameOff').title=t('games.exit_game_mode');
 $('gameInfo').textContent=on?t('games.game_selection')+gameRoots.slice(0,2).map(p=>p.split('\\').filter(Boolean).pop()).join(', ')+(gameRoots.length>2?' +'+(gameRoots.length-2):''):'';
 $('gameInfo').title=gameRoots.join('\n');
 $('targetInput').readOnly=gameRoots.length>1;
 $('targetInput').title=gameRoots.length>1?t('games.common_path_only_selected_folders_are_scanned'):''
}
function openGames(){
 if(state.running)return;
 if(state.uiMode!=='ez')return page15(5);
 if(!$('lab20').open)$('lab20').showModal();
 xrender(11)
}
function clearGames(){
 if(state.running)return;
 if(gameRoots.length>1)$('targetInput').value=gameRoots[0];
 restoreGames();highlightActiveDrive();setMode(false);scheduleSaveConfig()
}
function toggleArchives(on){
 if(state.running)return;
 const target=$('targetInput').value.trim();
 if(!gameRoot){
  if(!on||!target){showGames();return}
  gameRoot=normDriveVal(target).length===3?normDriveVal(target):target;
  $('targetInput').value=gameRoot;gameRoots=[gameRoot]
 }
 if(!on&&gameRoots.some(p=>normDriveVal(p).length===3)){
  showGames();showToast(t('games.keep_drive_filter_exit_game_mode'),'err');return
 }
 gameArchives=on;
 highlightActiveDrive();setMode(false);scheduleSaveConfig()
}
