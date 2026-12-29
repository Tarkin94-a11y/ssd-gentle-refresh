async function exportCsv() {
  const res = await window.pywebview.api.export_csv();
  if (res.ok) showToast(t("toastCsvSaved", { p: res.path }), "ok");
  else if (!res.cancelled) showToast(res.error || t("toastCsvErr"), "err");
}

async function exportPng() {
  if (!getFilteredPoints().length) { showToast(t("toastPngNoData"), "err"); return; }
  const off = document.createElement("canvas");
  off.width = 1600;
  off.height = 860;
  const ctx = off.getContext("2d");
  renderChartToContext(ctx, off.width, off.height, { forExport: true });
  const res = await window.pywebview.api.save_png_data(off.toDataURL("image/png"));
  if (res.ok) showToast(t("toastPngSaved", { p: res.path }), "ok");
  else if (!res.cancelled) showToast(res.error || t("toastPngErr"), "err");
}

async function loadHistory() {
  const res = await window.pywebview.api.get_history(400);
  if (!res.ok) { showToast(t("toastHistErr", { e: res.error }), "err"); return; }
  state.historyLoaded = true;
  state.historyRows = res.rows || [];
  state.historyTotal = res.total || 0;
  $("histCount").textContent = t("histCountFmt", { shown: state.historyRows.length, tot: state.historyTotal });
  renderHistory();
}

function renderHistory() {
  const q = $("histSearch").value.trim().toLowerCase();
  const tbody = $("histBody");
  const filtered = state.historyRows.filter(r => {
    if (!q) return true;
    return String(r.path || "").toLowerCase().includes(q) || String(r.status || "").toLowerCase().includes(q) || String(r.sha_status || "").toLowerCase().includes(q);
  });
  tbody.innerHTML = filtered.map(r => {
    const st = r.status || "";
    const cls = st === "refreshed" ? (r.warning ? "st-warn" : "st-ok") : (st === "sha_mismatch" ? "st-err" : "st-warn");
    const size = r.size ? (r.size / (1024 * 1024)).toFixed(1) + " MiB" : "—";
    const sp = (r.before_avg != null || r.after_avg != null)
      ? `${r.before_avg != null ? Math.round(r.before_avg) : "Full"} → ${r.after_avg != null ? Math.round(r.after_avg) : "—"} MB/s`
      : "—";
    const sha = r.sha_status || (r.sha256 ? "ok" : "—");
    return `
      <tr>
        <td class="mono" style="white-space:nowrap;">${escapeHtml(r.ts || "")}</td>
        <td><span class="st-pill ${cls}">${escapeHtml(st)}</span></td>
        <td class="mono">${escapeHtml(String(r.engine || "").replace(/^replace_v6$/i,"V1 Replace").replace(/^v6 Replace/i,"V1 Replace"))}</td>
        <td class="mono" style="white-space:nowrap;">${escapeHtml(size)}</td>
        <td class="mono" style="white-space:nowrap;">${escapeHtml(sp)}</td>
        <td class="mono">${escapeHtml(sha)}</td>
        <td class="mono" style="word-break:break-all;">${escapeHtml(r.path || "")}</td>
      </tr>`;
  }).join("");
}

async function confirmDeleteHistory() {
  if (state.running) return;
  const ok = await openModal(t("delHistTitle"), t("delHistBody"), t("delHistBtn"), false);
  if (!ok) return;
  const res = await window.pywebview.api.delete_history(true);
  if (res.ok) { showToast(res.message, "ok"); loadHistory(); }
  else showToast(res.error || t("toastHistDelErr"), "err");
}

function setupHints() {
  const hintBox = $("hintBox");
  document.querySelectorAll("[data-hint]").forEach(el => {
    el.addEventListener("mouseenter", () => {
      const txt = el.getAttribute("data-hint");
      if (txt) hintBox.textContent = txt;
    });
    el.addEventListener("mouseleave", () => { hintBox.textContent = t("defaultHint"); });
  });
}
