async function hideTray14(){
  const btn=$('btnTray');
  if(btn.disabled)return;
  btn.disabled=true;
  try{
    const r=await window.pywebview.api.minimize_to_tray();
    if(!r?.ok)throw Error();
  }catch{
    showToast(t('dialogs.notification_area_unavailable_window_remains_open'),'err');
  }finally{btn.disabled=false}
}
const toastNode=$('toast');
function showToast(msg, kind = "ok") {
  const el = toastNode;
  const host = $('modalBg').open ? $('modalBg') :
    document.activeElement?.closest('dialog:modal') || document.querySelector('dialog:modal') || document.body;
  if(el.parentElement!==host)host.append(el);
  el.textContent = msg;
  el.className = "toast show " + kind;
  clearTimeout(el._t);
  el._t = setTimeout(() => { el.className = "toast"; }, 3200);
}

function percent131(n,total,digits){
 const ratio=n/total;
 return total>0&&Number.isFinite(ratio)&&Number.isFinite(100*ratio)?(100*ratio).toFixed(digits):'—'
}
function failure131(e){
 const msg=String(e?.message||e);
 if($('lab20')?.open&&$('xnote'))xnote(msg);
 else if(!state.modalResolve)openModal(t('legErr'),msg);
 else console.error(msg)
}
function confirm131(message){
 if(document.getElementById('confirm131')||state.pendingPoint113||state.modalResolve)return Promise.resolve(false);
 return new Promise(resolve=>{
  const d=document.createElement('dialog');d.id='confirm131';
  d.style.cssText='background:var(--surface-2);color:var(--text);border:1px solid #7387a0;border-radius:12px;padding:20px;max-width:min(460px,85vw)';
  const p=document.createElement('p');p.style.cssText='white-space:pre-wrap;overflow-wrap:anywhere;margin:0 0 18px';p.textContent=message;
  const cancel=document.createElement('button'),yes=document.createElement('button');
  cancel.className='btn';cancel.style.cssText='background:var(--surface);border:1px solid #7387a0';yes.className='btn btn-primary';yes.style.marginLeft='12px';
  cancel.textContent=t('modalCancel');yes.textContent=t('modalContinue');
  const finish=accepted=>{d.close();d.remove();resolve(accepted)};
  cancel.onclick=()=>finish(false);yes.onclick=()=>finish(true);
  d.oncancel=e=>{e.preventDefault();finish(false)};
  d.onclose=()=>{d.remove();resolve(false)};
  d.append(p,cancel,yes);document.body.append(d);d.showModal();cancel.focus()
 })
}
function openModal(title, body, confirmText = null, danger = false) {
  if(state.pendingPoint113 && state.modalResolve===state.pendingPoint113)return Promise.resolve(false);
  hideDriveTip();
  if (state.modalResolve) { const prev = state.modalResolve; state.modalResolve = null; prev(false); }
  return new Promise(resolve => {
    state.modalResolve = resolve;
    $("modalTitle").textContent = title;
    $("modalBody").textContent = body;
    $("modalInput").style.display = "none";
    const btn = $("modalConfirmBtn");
    btn.textContent = confirmText || t("modalContinue");
    btn.className = danger ? "btn btn-danger" : "btn btn-primary";
    if(!$("modalBg").classList.contains("open"))state.modalOrigin=document.activeElement;
    $("modalBg").classList.add("open");
    if(!$("modalBg").open)$("modalBg").showModal();
    $("modalCancelBtn").focus();
  });
}

function openInputModal(title, body, placeholder = "") {
  if(state.pendingPoint113||$('confirm131'))return Promise.resolve(null);
  hideDriveTip();
  if (state.modalResolve) { const prev = state.modalResolve; state.modalResolve = null; prev(null); }
  return new Promise(resolve => {
    state.modalResolve = ok => resolve(ok ? $("modalInput").value.trim() : null);
    $("modalTitle").textContent = title;
    $("modalBody").textContent = body;
    const inp = $("modalInput");
    inp.value = "";
    inp.placeholder = placeholder;
    inp.style.display = "block";
    const btn = $("modalConfirmBtn");
    btn.textContent = t("modalSave");
    btn.className = "btn btn-primary";
    if(!$("modalBg").classList.contains("open"))state.modalOrigin=document.activeElement;
    $("modalBg").classList.add("open");
    if(!$("modalBg").open)$("modalBg").showModal();
    $("modalCancelBtn").focus();
    inp.focus();
  });
}

function closeModal(result) {
  $("modalBg").classList.remove("open");
  if($("modalBg").open)$("modalBg").close();
  $("modalBody").classList.remove("mono");
  if (state.modalResolve) {
    const r = state.modalResolve;
    state.modalResolve = null;
    if(state.pendingPoint113===r)state.pendingPoint113=null;
    state.modalOrigin?.focus?.();
    state.modalOrigin=null;
    r(result);
  }
}
