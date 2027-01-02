function shareLabel153(){return cs15('Sdílet výsledky','Share results')}

// Only numbers cross into the user-visible Markdown. No serialized job fields.
function summary153(r,e){
 const apply=r.mode==='APPLY', s=(apply?r.data?.stats:r.stats)||{};
 const rows=['**SSD Gentle Refresh v16.2.3 · '+(apply?'Refresh':'Scan')+'**'];
 function add(label,value,unit=''){
   if(Number.isFinite(value)&&value>=0)rows.push('- '+label+': '+value+unit);
 }
 function volume(label,n){
   if(Number.isFinite(n))add(label,Number((n/2**30).toFixed(2)),' GiB');
 }
 if(apply){
   add('Refreshed files',s.refreshed_files);
   volume('Refreshed',s.refreshed_bytes);
   if(Number.isFinite(e?.paired)&&e.paired>0&&Number.isFinite(e.before_avg)&&Number.isFinite(e.after_avg)){
     add('Verified pairs',e.paired);
     add('Before',Math.round(e.before_avg),' MB/s');
     add('After (immediate)',Math.round(e.after_avg),' MB/s');
   }
 }else{
   volume('Read',s.scanned_bytes);
   add('Slow files',r.count);
 }
 add('Errors',s.errors);
 return rows.join('\n');
}

function openCommunity153(r,e){
 const d=$('community153'), L=cs15;
 const link=(key,label)=>'<button type="button" class="btn" data-link="'+key+'">'+label+' ↗</button>';
 d.innerHTML='<h2 id="communityTitle153">'+(r?shareLabel153():L('Komunita','Community'))+'</h2>'+
 (r?'<p>'+L('Náhled příspěvku bez názvů, cest a identifikátorů. Zkopírujte ho a vložte do diskuse.','Preview without names, paths or identifiers. Copy and paste it into the discussion.')+'</p>'+
 '<textarea readonly aria-labelledby="communityTitle153" rows="7"></textarea><section><button class="btn btn-primary" id="copy153">'+L('Kopírovat','Copy')+'</button>'+
 link(r.mode==='APPLY'?'refresh':'scan',L('Diskuse k výsledkům','Discuss results'))+'</section>':'')+
 '<p>'+L('Odkazy otevřou GitHub v prohlížeči. Aplikace sama nic nezveřejní.','Links open GitHub in your browser. The app never posts for you.')+'</p><section>'+
 link('community',L('Diskuse','Discussions'))+link('faq','FAQ')+link('ideas',L('Navrhnout funkci','Suggest a feature'))+
 link('issues',L('Nahlásit chybu','Report a bug'))+link('poll',L('Anketa o SSD','SSD poll'))+link('project','GitHub')+
 '</section><div role="status"></div><form method="dialog"><button class="btn">'+t('wizard.close')+'</button></form>';
 const status=d.querySelector('[role=status]');
 async function act(fn,success){
   try{if((await fn())?.ok){status.textContent=success;return}}catch{}
   status.textContent=L('Akce se nezdařila.','Action failed.');
 }
 if(r){
   const text=summary153(r,e);
   d.querySelector('textarea').value=text;
   $('copy153').onclick=()=>act(()=>api12().copy_to_clipboard(text),L('Zkopírováno','Copied'));
 }
 for(const b of d.querySelectorAll('[data-link]'))b.onclick=()=>act(()=>api12().open_community(b.dataset.link),'');
 d.showModal();
}
