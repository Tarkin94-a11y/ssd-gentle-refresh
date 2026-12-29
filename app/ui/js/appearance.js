function holiday13Toggle(){
  const enabled=document.body.classList.toggle('festive13');
  $('holiday13').setAttribute('aria-pressed',String(enabled));
  fireworks131();
  try{localStorage.setItem('sgr_festive13',JSON.stringify(enabled))}catch{}
}
function holiday13Init(){
  const day=new Date();
  let on=day.getMonth()===11||(day.getMonth()===0&&day.getDate()<=2);
  try{const saved=localStorage.getItem('sgr_festive13');if(saved!==null)on=saved==='true'}catch{}
  document.body.classList.toggle('festive13',on);
  $('holiday13').setAttribute('aria-pressed',String(on))
}
