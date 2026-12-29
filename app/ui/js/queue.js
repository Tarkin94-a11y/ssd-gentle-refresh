function updateStartButton() {
  options11();
  showGames();updateEzSummary();
  if (!state.applyMode) {
    $("btnStart").textContent = gameRoot?t('queue.game_scan')+' ('+gameRoots.length+')':t("btnStartDry");
  } else if (state.uiMode==="ez" ? ezQueueMatches($("targetInput").value.trim()) : state.useDryQueue && (state.dryQueue?.count || 0) > 0) {
    $("btnStart").textContent = t("btnStartQueue");
  } else {
    $("btnStart").textContent = t("btnStartApply");
  }
  syncScope4();
}

function renderDryQueue(q) {
  const card = $("queueCard");
  const tabBtn = $("tabBtnQueue");
  const count = (q && q.count) || 0;
  const selCount = (q && q.selected_count !== undefined) ? q.selected_count : count;
  const selBytes = (q && q.selected_bytes !== undefined) ? q.selected_bytes : ((q && q.total_bytes) || 0);
  if (tabBtn) tabBtn.textContent = t("tabQueueFmt", { n: selCount !== count ? `${selCount}/${count}` : count });
  if (!card) return;
  if (count <= 0) {
    card.classList.remove("visible", "armed");
    $("chkUseDryQueue").checked = false;
    return;
  }
  const gib = (selBytes / (1024 ** 3)).toFixed(2);
  const stopTag = q.stopped ? t("queueStopTag") : "";
  const diskTag = q.persisted ? t("queueDiskTag") : "";
  const cntTxt = selCount !== count ? `${selCount}/${count}` : count.toLocaleString(numLoc());
  $("queueTitle").textContent = (q.full4?"V4 Full · ":"")+t("queueCardTitle", { cnt: cntTxt, gib });
  $("queueSub").textContent = (q.game_root?t('queue.games')+' ('+(q.game_roots?.length||1)+') · ':'')+`${shortenPath(q.target || "", 26)}${stopTag}${diskTag}`;
  $("chkUseDryQueue").checked = !!state.useDryQueue;
  card.classList.add("visible");
  card.classList.toggle("armed", state.applyMode && state.useDryQueue);
}

let queueTail=Promise.resolve(), queueWrites=0, queueRead=0, queueEpoch=0, itemVersion=-1;
function syncDryQueue(q, ver) {
  if(queueWrites || (ver!=null && ver<state.dryQueueVer))return;
  const nextQ = q || { count: 0, selected_count: 0, total_bytes: 0, selected_bytes: 0, target: "", threshold: 0, method: "", ts: "", stopped: false, persisted: false };
  const changed = ver !== undefined && ver !== null && ver !== state.dryQueueVer;
  if(changed && q?.save_error)showToast(q.save_error,'err');
  const hadVer = state.dryQueueVer >= 0;
  const prevCount = (state.dryQueue && state.dryQueue.count) || 0;
  state.dryQueue = nextQ;
  if (nextQ.count <= 0) {
    state.useDryQueue = false;
    state.queueItems = [];
  } else if (changed && (!hadVer || nextQ.count > 0) && (prevCount === 0 || ver > state.dryQueueVer)) {
    state.useDryQueue = true;
  }
  if (ver !== undefined && ver !== null) state.dryQueueVer = ver;
  renderDryQueue(nextQ);
  updateStartButton();
  if(changed){itemVersion=-1;queueRead++;state.queueItems=[];renderQueueTable()}
  if (changed && $("tab-queue")?.classList.contains("active")) loadQueueTab();
}

async function loadQueueTab(){try{return await loadQueueTabInner()}catch(e){failure131(e);return false}}
async function loadQueueTabInner() {
  if (!state.ready || !window.pywebview?.api?.get_dry_queue_items) return;
  if(queueWrites)return;
  const read=++queueRead;
  const res = await window.pywebview.api.get_dry_queue_items();
  if(!res?.ok)throw new Error(res?.error||t('queue.review_updated_queue'));
  if(queueWrites||read!==queueRead||res.dry_queue_ver<state.dryQueueVer)return false;
  if(res.dry_queue_ver>state.dryQueueVer)syncDryQueue(res.dry_queue,res.dry_queue_ver);
  itemVersion=res.dry_queue_ver;
  if (!res || !res.ok) return;
  state.queueItems = res.items || [];
  renderQueueTable();return true;
}

function renderQueueTable() {
  const body = $("queueBody");
  const metaEl = $("queueMetaLine");
  if (!body || !metaEl) return;
  const items = state.queueItems || [];
  if (!items.length) {
    metaEl.textContent = t("qEmpty");
    body.innerHTML = "";
    return;
  }
  const sortMode = $("queueSortSelect")?.value || "avg_asc";
  const q = ($("queueSearch")?.value || "").trim().toLowerCase();
  const filtered = items.filter(it => !q || String(it.path || "").toLowerCase().includes(q));
  filtered.sort((a, b) => {
    if (sortMode === "avg_asc") return (a.avg ?? 1e12) - (b.avg ?? 1e12);
    if (sortMode === "p5_asc") return (a.p5 ?? 1e12) - (b.p5 ?? 1e12);
    if (sortMode === "size_desc") return (b.size || 0) - (a.size || 0);
    if (sortMode === "size_asc") return (a.size || 0) - (b.size || 0);
    return String(a.path || "").localeCompare(String(b.path || ""));
  });
  const selItems = items.filter(it => it.enabled);
  const totB = items.reduce((s, it) => s + (it.size || 0), 0);
  const selB = selItems.reduce((s, it) => s + (it.size || 0), 0);
  const truncNote = filtered.length > 1500 ? t("qTruncFmt", { shown: 1500, tot: filtered.length }) : "";
  metaEl.textContent = t("qMetaFmt", {
    sel: selItems.length, tot: items.length,
    selG: (selB / (1024 ** 3)).toFixed(2), totG: (totB / (1024 ** 3)).toFixed(2),
    tgt: state.dryQueue?.target || "", thr: Math.round(state.dryQueue?.threshold || 0),
  }) + truncNote;
  const revTitle = escapeHtml(t("qRevealTitle"));
  body.innerHTML = filtered.slice(0, 1500).map(it => {
    const sz = ((it.size || 0) / (1024 * 1024)).toFixed(1) + " MiB";
    const avgT = it.avg !== null && it.avg !== undefined ? `${Math.round(it.avg)}` : "—";
    const p5T = it.p5 !== null && it.p5 !== undefined ? `${Math.round(it.p5)}` : "—";
    const trigCls = it.trigger === "P5" ? "st-warn" : "st-err";
    return `
      <tr>
        <td><input type="checkbox" data-qpath="${escapeHtml(it.path)}" ${it.enabled ? "checked" : ""} onchange="onQueueItemCheck(this.dataset.qpath, this.checked)" ${state.running ? "disabled" : ""}></td>
        <td class="mono" style="white-space:nowrap;">${avgT}</td>
        <td class="mono" style="white-space:nowrap;">${p5T}</td>
        <td><span class="st-pill ${trigCls}">${escapeHtml(it.trigger || "—")}</span></td>
        <td class="mono" style="white-space:nowrap;">${sz}</td>
        <td class="mono queue-link" style="word-break:break-all;" data-qpath="${escapeHtml(it.path)}" onclick="revealFile(this.dataset.qpath)" title="${revTitle}">${escapeHtml(it.path)}</td>
      </tr>`;
  }).join("");
}

function queueBusy(){
  if(!queueWrites)return false;
  showToast(t('queue.saving_selection_please_retry_shortly'),"warn");
  return true;
}
function persistQueueSelection(sortMode = "keep",region=null) {
  if(itemVersion!==state.dryQueueVer){
    showToast(t('queue.review_updated_queue'),"warn");
    return loadQueueTab().then(()=>false);
  }
  const disabled=state.queueItems.filter(it=>!it.enabled).map(it=>it.path);
  const epoch=queueEpoch;
  queueWrites++;queueRead++;
  queueTail=queueTail.then(async()=>{
    if(epoch!==queueEpoch)return;
    const res=await window.pywebview.api.update_dry_queue_selection(disabled,sortMode,itemVersion,region);
    if(!res?.ok)throw new Error(res?.error||"Queue");
    itemVersion=state.dryQueueVer=res.dry_queue_ver;
    state.dryQueue=res.dry_queue;
    renderDryQueue(res.dry_queue);
    updateStartButton();return true;
  }).catch(e=>{
    queueEpoch++;itemVersion=-1;
    showToast(String(e),"err");return false;
  }).finally(async()=>{
    queueWrites--;
    if(!queueWrites && itemVersion===-1){
      try{await loadQueueTab()}catch(e){showToast(String(e),"err")}
    }
  });
  return queueTail;
}

async function onQueueItemCheck(path, checked) {
  if (state.running) { renderQueueTable(); return; }
  const it = state.queueItems.find(x => x.path === path);
  if (it) it.enabled = !!checked;
  renderQueueTable();
  await persistQueueSelection("keep");
}

async function queueSelectAll(val) {
  if (state.running) return;
  const q = ($("queueSearch")?.value || "").trim().toLowerCase();
  state.queueItems.forEach(it => {
    if (!q || String(it.path || "").toLowerCase().includes(q)) it.enabled = !!val;
  });
  renderQueueTable();
  await persistQueueSelection("keep");
}

async function queueInvertSelection() {
  if (state.running) return;
  const q = ($("queueSearch")?.value || "").trim().toLowerCase();
  state.queueItems.forEach(it => {
    if (!q || String(it.path || "").toLowerCase().includes(q)) it.enabled = !it.enabled;
  });
  renderQueueTable();
  await persistQueueSelection("keep");
}

async function queueRemoveUnchecked() {
  if (state.running) return;
  const rem = state.queueItems.filter(it => !it.enabled).map(it => it.path);
  if (!rem.length) { showToast(t("toastNoUnchecked"), "ok"); return; }
  if(queueBusy())return;
  const res = await window.pywebview.api.remove_dry_queue_items(rem,itemVersion);
  if (res && res.ok) {
    state.queueItems = state.queueItems.filter(it => it.enabled);
    syncDryQueue(res.dry_queue, res.dry_queue_ver);
    renderQueueTable();
    showToast(t("toastRemovedQ", { n: rem.length }), "ok");
  } else if (res && res.error) showToast(res.error, "err");
}

async function onQueueSortChange() {
  if (state.running) return;
  renderQueueTable();
  scheduleSaveConfig();
  if (!state.running && state.queueItems.length) {
    await persistQueueSelection($("queueSortSelect").value);
  }
}

async function revealFile(path) {
  const res = await window.pywebview.api.reveal_in_explorer(path);
  if (!res.ok) showToast(res.error || t("toastRevealErr"), "err");
}

function onQueueToggle() {
  state.useDryQueue = $("chkUseDryQueue").checked && (state.dryQueue?.count || 0) > 0;
  renderDryQueue(state.dryQueue);
  updateStartButton();
}

async function clearDryQueue() {
  if (state.running) return;
  if(queueBusy())return;
  const res = await window.pywebview.api.clear_dry_queue(state.dryQueueVer);
  if (res && res.ok) {
    state.useDryQueue = false;
    syncDryQueue(res.dry_queue, res.dry_queue_ver);
    showToast(t("toastClearedQ"), "ok");
  } else if (res && res.error) {
    showToast(res.error, "err");
  }
}
