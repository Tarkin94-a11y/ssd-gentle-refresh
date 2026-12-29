function renderDrives(drives) {
  state.lastDrives = drives || [];
  drive15();
  if(!manualProfile&&!state.running)autoProfile();
  if (state.uiMode==='ez') {updateEzDrives();updateEzSummary()}
  const strip = $("drivesStrip");
  if (!drives || !drives.length) {
    strip.innerHTML = `<div style="padding:10px 14px;color:var(--text-dim);font-size:12px;">${escapeHtml(t('drives.no_local_fixed_drives_detected'))}</div>`;
    return;
  }
  const activeVal = normDriveVal($("targetInput").value);
  strip.innerHTML = drives.map((d, dIdx) => {
    const isAct = normDriveVal(activeVal).startsWith(d.drive.toUpperCase());
    let tempCls = "";
    let tempTxt = "— °C";
    if (d.temp_c !== null && d.temp_c !== undefined) {
      tempTxt = `${d.temp_c} °C`;
      if (d.temp_c >= 65) tempCls = "hot";
      else if (d.temp_c >= 52) tempCls = "warm";
      else tempCls = "cool";
    }
    const sensors = Array.isArray(d.sensors_c) ? d.sensors_c : [];
    const extraSensors = sensors.length > 1 ? sensors.slice(1).join("/") + "°" : "";
    const model = (d.is_locked?t('drives.locked'):'')+(d.model || t("drvLocal"));
    const physTxt = (d.phys_num !== null && d.phys_num !== undefined) ? t("drvDisk", { n: d.phys_num }) : "";
    const busTag = d.bus_type ? `<span class="drive-tag bus">${escapeHtml(d.bus_type)}</span>` : "";
    const curGen = d.pcie_cur_gen || null;
    const maxGen = d.pcie_max_gen || null;
    const dispGen = curGen || maxGen;
    const gtsMap = { 1: "2.5 GT/s", 2: "5 GT/s", 3: "8 GT/s", 4: "16 GT/s", 5: "32 GT/s", 6: "64 GT/s" };
    let genTag = "";
    if (dispGen) {
      const lowered = curGen && maxGen && curGen < maxGen;
      const gCls = lowered ? "warn" : (dispGen >= 5 ? "gen5" : (dispGen === 4 ? "gen4" : "gen3"));
      const gTxt = lowered ? `Gen${curGen}/${maxGen}` : `Gen${dispGen}`;
      genTag = `<span class="drive-tag ${gCls}">${escapeHtml(gTxt)}</span>`;
    }
    const fmtTag = d.sector_fmt
      ? `<span class="drive-tag ${d.sector_fmt === "4Kn" ? "fmt4kn" : "fmt512"}">${escapeHtml(d.sector_fmt)}</span>`
      : "";
    const hddTag = d.media_type === "HDD" ? '<span class="drive-tag hdd">HDD</span>' : "";
    const fsTag = (d.fs_type && d.fs_type.toUpperCase() !== "NTFS") ? `<span class="drive-tag warn">${escapeHtml(d.fs_type)}</span>` : "";
    const healthPct = (d.health_pct !== null && d.health_pct !== undefined)
      ? Math.max(0, Math.min(100, Math.round(Number(d.health_pct))))
      : ((d.pct_used !== null && d.pct_used !== undefined) ? Math.max(0, Math.min(100, 100 - Math.round(Number(d.pct_used)))) : null);
    const hasCrit = !!(d.crit_warning && d.crit_warning !== 0);
    const hasNvmeErr = !!(d.media_errors && d.media_errors > 0);
    const healthWarn = ((healthPct !== null && healthPct < 30) || hasNvmeErr || hasCrit) ? '<span class="drive-tag warn">⚠</span>' : "";
    let healthPill = "";
    if (healthPct !== null) {
      const hCls = (healthPct < 30 || hasCrit) ? "bad" : ((healthPct < 70 || hasNvmeErr) ? "warn" : "good");
      const heartSvg = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 14.2s-5.7-3.5-6.9-7.1C.3 4.7 1.8 2.5 4.2 2.5c1.5 0 2.9.8 3.8 2.1.9-1.3 2.3-2.1 3.8-2.1 2.4 0 3.9 2.2 3.1 4.6-1.2 3.6-6.9 7.1-6.9 7.1z"/></svg>';
      healthPill = `<span class="drive-health ${hCls}" title="${escapeHtml(t("drvHealthTitle", { h: healthPct }))}">${heartSvg}${healthPct}%</span>`;
    }
    const alignWarn = d.aligned === false ? `<span class="drive-tag warn" title="${escapeHtml(t("drvAlignWarnTitle"))}">${escapeHtml(t("drvAlignWarn"))}</span>` : "";

    return `
      <div class="drive-card ${isAct ? "active" : ""}" tabindex="0" role="button" data-drive="${escapeHtml(d.drive)}" data-didx="${dIdx}" onmouseenter="showDriveTip(event,Number(this.dataset.didx))" onmousemove="moveDriveTip(event)" onmouseleave="hideDriveTip()" onfocus="showDriveTipEl(this,Number(this.dataset.didx))" onblur="hideDriveTip()" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();selectDrive(this.dataset.drive);}" onclick="selectDrive(this.dataset.drive)">
        <div class="drive-top">
          <div class="drive-letter">${escapeHtml(d.drive)}${d.is_system ? '<span class="drive-tag">OS</span>' : ""}${hddTag}${fsTag}${busTag}${genTag}${fmtTag}${healthWarn}${alignWarn}</div>
          <div class="drive-temp-wrap">
            ${extraSensors ? `<span class="drive-temp-sub">${escapeHtml(extraSensors)}</span>` : ""}
            <span class="drive-temp ${tempCls}">${tempTxt}</span>
          </div>
        </div>
        <div class="drive-model"><span class="drive-model-name">${escapeHtml(model)}</span><span class="drive-model-right">${healthPill}${physTxt ? `<span class="drive-phys">${escapeHtml(physTxt)}</span>` : ""}</span></div>
        <div class="bar"><span style="width:${Math.min(100, Math.max(0, d.used_pct || 0))}%"></span></div>
        <div class="drive-cap"><span>${escapeHtml(t("drvUsed", { u: d.used_gb, p: d.used_pct }))}</span><span>${escapeHtml(t("drvFree", { f: d.free_gb }))}</span></div>
      </div>`;
  }).join("");
  hideDriveTip();
}

function buildDriveTipHtml(d) {
  const loc = numLoc();
  const fmtNum = v => Number(v).toLocaleString(loc);
  const fmtTb = v => Number(v).toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const row = (k, v, cls = "") => `<span class="dt-k">${escapeHtml(k)}</span><span class="dt-v ${cls}">${escapeHtml(v)}</span>`;
  const model = (d.is_locked?t('drives.locked'):'')+(d.model || t("drvLocal"));
  const physTxt = (d.phys_num !== null && d.phys_num !== undefined) ? t("drvDisk", { n: d.phys_num }) : "";
  const sensors = Array.isArray(d.sensors_c) ? d.sensors_c : [];
  const curGen = d.pcie_cur_gen || null;
  const maxGen = d.pcie_max_gen || null;
  const dispGen = curGen || maxGen;
  const gtsMap = { 1: "2.5 GT/s", 2: "5 GT/s", 3: "8 GT/s", 4: "16 GT/s", 5: "32 GT/s", 6: "64 GT/s" };
  const healthPct = (d.health_pct !== null && d.health_pct !== undefined)
    ? Math.max(0, Math.min(100, Math.round(Number(d.health_pct))))
    : ((d.pct_used !== null && d.pct_used !== undefined) ? Math.max(0, Math.min(100, 100 - Math.round(Number(d.pct_used)))) : null);
  const hasCrit = !!(d.crit_warning && d.crit_warning !== 0);
  const hasErr = !!(d.media_errors && d.media_errors > 0);
  const hCls = (healthPct !== null && (healthPct < 30 || hasCrit)) ? "bad" : ((healthPct !== null && (healthPct < 70 || hasErr)) ? "warn" : "good");
  const hBadge = healthPct !== null ? `<span class="drive-health ${hCls}">${healthPct}%</span>` : "";

  const devRows = [];
  if (d.media_type) devRows.push(row(t("dtLblType"), d.media_type, d.media_type === "HDD" ? "warn" : ""));
  if (d.bus_type) devRows.push(row(t("dtLblBus"), d.bus_type));
  if (dispGen) {
    const curStr = `Gen${curGen || maxGen}${d.pcie_cur_width ? " x" + d.pcie_cur_width : ""}`;
    const maxStr = maxGen ? `Gen${maxGen}${d.pcie_max_width ? " x" + d.pcie_max_width : ""}` : "";
    const gts = gtsMap[curGen || maxGen] || "";
    const linkVal = (maxStr && maxStr !== curStr) ? `${curStr} (max ${maxStr})` : `${curStr}${gts ? " · " + gts : ""}`;
    devRows.push(row(t("dtLblPcie"), linkVal, (curGen && maxGen && curGen < maxGen) ? "warn" : ""));
  }
  if (d.logical_sector_b && d.physical_sector_b) {
    devRows.push(row(t("dtLblSec"), `${d.logical_sector_b}/${d.physical_sector_b} B (${d.sector_fmt})`));
    devRows.push(row(t("dtLblAlign"), d.aligned === false ? t("drvTipUnaligned", { o: d.sector_offset_b }) : t("drvTipAligned", { o: d.sector_offset_b || 0 }), d.aligned === false ? "warn" : "good"));
  }
  if (d.temp_c !== null && d.temp_c !== undefined) {
    const tCls = d.temp_c >= 65 ? "bad" : (d.temp_c >= 52 ? "warn" : "good");
    devRows.push(row(t("dtLblTemp"), `${d.temp_c} °C`, tCls));
    if (sensors.length > 1) devRows.push(row(t("dtLblSens"), sensors.map((v, i) => `S${i}:${v}°`).join(" ")));
    const lims = [];
    if (d.warn_temp_c) lims.push(`${d.warn_temp_c}°`);
    if (d.crit_temp_c) lims.push(`${d.crit_temp_c}°`);
    if (lims.length) devRows.push(row(t("dtLblLim"), lims.join(" / ")));
  } else {
    devRows.push(row(t("dtLblTemp"), "—"));
  }

  const smRows = [];
  if (healthPct !== null) smRows.push(row(t("dtLblHealth"), `${healthPct} %`, hCls));
  if (d.pct_used !== null && d.pct_used !== undefined) smRows.push(row(t("dtLblWear"), `${d.pct_used} %`, d.pct_used >= 80 ? "warn" : ""));
  if (d.avail_spare !== null && d.avail_spare !== undefined) {
    const thrS = (d.avail_spare_thresh !== null && d.avail_spare_thresh !== undefined) ? ` (min ${d.avail_spare_thresh}%)` : "";
    const spBad = (d.avail_spare_thresh !== null && d.avail_spare_thresh !== undefined && d.avail_spare <= d.avail_spare_thresh);
    smRows.push(row(t("dtLblSpare"), `${d.avail_spare} %${thrS}`, spBad ? "bad" : ""));
  }
  if (d.tb_read !== null && d.tb_read !== undefined) smRows.push(row(t("dtLblRead"), `${fmtTb(d.tb_read)} TB`));
  if (d.tb_written !== null && d.tb_written !== undefined) smRows.push(row(t("dtLblWrite"), `${fmtTb(d.tb_written)} TB`));
  if (d.power_on_hours !== null && d.power_on_hours !== undefined) smRows.push(row(t("dtLblPoh"), `${fmtNum(d.power_on_hours)} h`));
  if (d.power_cycles !== null && d.power_cycles !== undefined) smRows.push(row(t("dtLblCycles"), `${fmtNum(d.power_cycles)}×`));
  if (d.unsafe_shutdowns !== null && d.unsafe_shutdowns !== undefined) smRows.push(row(t("dtLblUnsafe"), `${fmtNum(d.unsafe_shutdowns)}×`));
  if (d.media_errors !== null && d.media_errors !== undefined) smRows.push(row(t("dtLblErr"), fmtNum(d.media_errors), hasErr ? "bad" : "good"));
  if (d.error_log_entries !== null && d.error_log_entries !== undefined) smRows.push(row(t("dtLblErrLog"), fmtNum(d.error_log_entries)));

  const warnHtml = hasCrit
    ? `<div class="dt-warn">${escapeHtml(t("drvTipCritWarn", { w: "0x" + Number(d.crit_warning).toString(16).toUpperCase().padStart(2, "0") }))}</div>`
    : "";
  const smartBlock = smRows.length
    ? `<div class="dt-sep"></div><div class="dt-sec">${escapeHtml(t("dtSecSmart"))}</div><div class="dt-grid">${smRows.join("")}</div>${warnHtml}`
    : `<div class="dt-sep"></div><div class="dt-k">${escapeHtml(t("drvTipSmartNA"))}</div>`;

  return `<div class="dt-head"><span class="dt-title">${escapeHtml(d.drive)} ${escapeHtml(model)}${physTxt ? " · " + escapeHtml(physTxt) : ""}</span>${hBadge}</div><div class="dt-sec">${escapeHtml(t("dtSecDev"))}</div><div class="dt-grid">${devRows.join("")}</div>${smartBlock}`;
}

function positionDriveTip(ev) {
  const tip = $("driveTip");
  if (!tip || !tip.classList.contains("open")) return;
  const pad = 10;
  const tw = tip.offsetWidth || 300;
  const th = tip.offsetHeight || 220;
  let x = ev.clientX + 14;
  let y = ev.clientY + 16;
  if (x + tw + pad > window.innerWidth) x = Math.max(pad, ev.clientX - tw - 14);
  if (y + th + pad > window.innerHeight) y = Math.max(pad, ev.clientY - th - 12);
  tip.style.left = x + "px";
  tip.style.top = y + "px";
}

function showDriveTip(ev, idx) {
  const d = (state.lastDrives || [])[idx];
  const tip = $("driveTip");
  if (!d || !tip) return;
  tip.innerHTML = buildDriveTipHtml(d);
  tip.classList.add("open");
  tip.setAttribute("aria-hidden", "false");
  positionDriveTip(ev);
}

function moveDriveTip(ev) {
  positionDriveTip(ev);
}

function showDriveTipEl(el, idx) {
  if (!el) return;
  const r = el.getBoundingClientRect();
  showDriveTip({ clientX: r.left + 40, clientY: r.bottom }, idx);
}

function hideDriveTip() {
  const tip = $("driveTip");
  if (!tip) return;
  tip.classList.remove("open");
  tip.setAttribute("aria-hidden", "true");
}

function normDriveVal(v) {
  const s = String(v || "").trim().replace(/\//g, "\\").toUpperCase();
  return /^[A-Z]:$/.test(s) ? (s + "\\") : s;
}

function highlightActiveDrive() {
  drive15();
  if(normDriveVal(gameRoot)!==normDriveVal($('targetInput').value))restoreGames();
  updateStartButton();
  $('scope12').textContent=xo.min_age?t('drives.min_age')+xo.min_age+' d':'';
  scheduleEzVolume();
  schedule113();
  const activeVal = normDriveVal($("targetInput").value);
  document.querySelectorAll(".drive-card").forEach(card => {
    const d = (card.getAttribute("data-drive") || "").toUpperCase();
    card.classList.toggle("active", activeVal.startsWith(d));
  });
}

function selectDrive(drive) {
  if (state.running) return;
  restoreGames();$("targetInput").value = drive;
  manualProfile=false;autoProfile(true);
  highlightActiveDrive();
  scheduleSaveConfig();
}

async function copyTextSafe(txt) {
  if (window.pywebview?.api?.copy_to_clipboard) {
    try {
      const r = await window.pywebview.api.copy_to_clipboard(txt);
      if (r && r.ok) return true;
    } catch (_) {}
  }
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(txt);
      return true;
    }
  } catch (_) {}
  try {
    const ta = document.createElement("textarea");
    ta.value = txt;
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(ta);
    return !!ok;
  } catch (_) {
    return false;
  }
}

async function openDiagnostics() {
  if (!window.pywebview?.api?.get_drive_diagnostics) return;
  showToast(t("diagLoading"), "ok");
  let res;
  try { res = await window.pywebview.api.get_drive_diagnostics(); }
  catch (_) { showToast(t("diagErr"), "err"); return; }
  if (!res || !res.ok) { showToast(t("diagErr"), "err"); return; }
  let copyIt = false;
  $("modalBody").classList.add("mono");
  try {
    copyIt = await openModal(t("diagTitle"), res.report || "", t("diagCopy"), false);
  } finally {
    $("modalBody").classList.remove("mono");
  }
  if (copyIt && res.report) {
    const ok = await copyTextSafe(res.report);
    showToast(ok ? t("toastCopied") : t("toastCopyErr"), ok ? "ok" : "err");
  }
}

async function refreshDrives() {
  if (!state.ready || state.telemetryInFlight || !window.pywebview?.api?.refresh_telemetry) return;
  state.telemetryInFlight = true;
  try {
    const res = await window.pywebview.api.refresh_telemetry($("targetInput").value);
    if (res && res.drives) renderDrives(res.drives);
  } catch (_) {
  } finally {
    state.telemetryInFlight = false;
  }
}

async function browseFolder() {
  const chosen = await window.pywebview.api.browse_folder($("targetInput").value);
  if (chosen) {
    restoreGames();$("targetInput").value = chosen;manualProfile=false;autoProfile(true);
    highlightActiveDrive();
    scheduleSaveConfig();
  }
}

async function openAppFolder() {
  const res = await window.pywebview.api.open_app_folder();
  if (!res.ok) showToast(t("toastOpenFolderErr", { e: res.error }), "err");
}
