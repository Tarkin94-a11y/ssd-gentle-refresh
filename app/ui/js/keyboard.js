document.addEventListener("keydown",ev=>{
  if(ev.key!=="Tab"||!$("modalBg").classList.contains("open"))return;
  const list=[...$("modalBg").querySelectorAll('input,button')].filter(x=>!x.disabled&&x.getClientRects().length);
  if(!list.length)return;
  const i=list.indexOf(document.activeElement);
  ev.preventDefault();
  list[(i<0?0:i+(ev.shiftKey?-1:1)+list.length)%list.length].focus();
});
$("modalBg").addEventListener("cancel", e=>{e.preventDefault();closeModal(false)});
$("modalBg").addEventListener("click", ev => { if (ev.target === $("modalBg")) closeModal(false); });
$("modalInput").addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); closeModal(true); } });
document.addEventListener("keydown", ev => { hideDriveTip(); if (ev.key === "Escape" && $("modalBg").open) {ev.preventDefault();closeModal(false);} });
