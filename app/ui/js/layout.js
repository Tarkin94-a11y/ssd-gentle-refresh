// Pro layout. Keep the original inputs and event handlers as the single source of settings.
function folds11(){return [
 ['measure',t('layout.measurement'),[]],
 ['refresh',t('layout.refresh_options'),['Full','VerifySha','Fallback','AutoTrim']],
 ['protect',t('layout.safeguards'),['Smart','Thermal','Mapping']],
 ['exclude',t('layout.exclusions'),['System','OneDrive','Exclude']],
 ['extra',t('layout.advanced'),['AvgOnly','Jitter','IgnoreLog','Contiguous','RetryLocked']]
];}
let layoutTimer11,ready11=false;
async function updateNow11(){
 if(state.uiMode!=='ez'&&!$('lab20').open){await inline15(5);if(xt===5&&$('lab20').open)await checkRelease();return}
 if($('lab20').classList.contains('inline15')){await xrender(5);if(xt===5)await checkRelease();return}
 if($('lab20').open)return;
 $('lab20').showModal();
 await xrender(5);
 if($('lab20').open && xt===5)await checkRelease();
}
