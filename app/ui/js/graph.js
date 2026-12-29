function getFilteredPoints() {
  const onlyCold = $("gOnlyCold").checked;
  return state.points.filter(p => {
    const hasVal = p.avg !== null || p.p5 !== null || p.after_avg !== null;
    if (!hasVal) return false;
    if (onlyCold) return ["cold", "refreshed", "jitter", "error"].includes(p.status);
    return true;
  });
}

function chartPalette() {
  if (state.theme === "light") {
    return {
      bg: "#fafcff", plot: "#ffffff", grid: "#e3e9f2", axis: "#526074", text: "#141923",
      avg: "#0284c7", p5: "#d97706", p5Line: "rgba(217,119,6,0.55)",
      cold: "#ea580c", after: "#059669", err: "#dc2626", thresh: "#dc2626", p5Thresh: "#b45309",
      errOutline: "#141923", afterOutline: "#ecfdf5",
    };
  }
  return {
    bg: "#0e1420", plot: "#131b2b", grid: "#1f2a3e", axis: "#8fa1ba", text: "#e6ecf5",
    avg: "#38bdf8", p5: "#fbbf24", p5Line: "rgba(251,191,36,0.48)",
    cold: "#fb923c", after: "#34d399", err: "#ff453a", thresh: "#f87171", p5Thresh: "#d99b72",
    errOutline: "#ffffff", afterOutline: "#062016",
  };
}

function renderChartToContext(ctx, w, h, opts = { forExport: false }) {
  const pal = chartPalette();
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, w, h);

  const padL = opts.forExport ? 80 : 66;
  const padR = 24;
  const padT = opts.forExport ? 84 : 30;
  const padB = opts.forExport ? 50 : 42;
  const x0 = padL, y0 = padT, x1 = Math.max(x0 + 60, w - padR), y1 = Math.max(y0 + 60, h - padB);
  const pw = x1 - x0, ph = y1 - y0;

  ctx.fillStyle = pal.plot;
  ctx.fillRect(x0, y0, pw, ph);
  ctx.strokeStyle = pal.grid;
  ctx.lineWidth = 1;
  ctx.strokeRect(x0, y0, pw, ph);

  const pts = getFilteredPoints();
  if (!opts.forExport) {
    state.renderedPts = [];
    state.plotBox = { x0, y0, x1, y1 };
  }

  if (!pts.length) {
    ctx.fillStyle = pal.axis;
    ctx.font = '13px "Segoe UI", system-ui, sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(state.points.length ? t("chartFilterEmpty") : t("chartEmpty"), (x0 + x1) / 2, (y0 + y1) / 2);
    return;
  }

  const showAvg = $("gAvg").checked;
  const showP5 = $("gP5").checked;
  const showAfter = $("gAfter").checked;
  const showThresh = $("gThresh").checked;
  const useGib = document.querySelector('input[name="xAxis"]:checked')?.value === "gib";

  const ys = [];
  for (const p of pts) {
    if (showAvg && Number.isFinite(p.avg)) ys.push(p.avg);
    if (showP5 && Number.isFinite(p.p5)) ys.push(p.p5);
    if (showAfter && Number.isFinite(p.after_avg)) ys.push(p.after_avg);
  }
  if (state.compareData?.points) {
    for (const bp of state.compareData.points) {
      if (Number.isFinite(bp.avg)) ys.push(bp.avg);
    }
  }
  if (showThresh && Number.isFinite(state.threshold) && state.threshold > 0) ys.push(state.threshold * 1.15);
  const rawMaxY = ys.length ? Math.max(...ys) : 1000;
  const yStep = niceStep(rawMaxY * 1.08, 5);
  const yMax = Math.max(yStep, Math.ceil((rawMaxY * 1.06) / yStep) * yStep);

  let xMin = 0, xMax = 1;
  if (useGib) {
    const xs = pts.map(p => p.cum_gib || 0);
    xMin = Math.min(0, ...xs);
    xMax = Math.max(...xs);
  } else {
    xMin = pts.length > 1 ? 1 : 0;
    xMax = pts.length;
  }
  if (!opts.forExport && state.zoom && state.zoom.max > state.zoom.min) {
    xMin = state.zoom.min;
    xMax = state.zoom.max;
  }
  const xSpan = Math.max(xMax - xMin, 1e-6);
  const mapX = v => x0 + ((v - xMin) / xSpan) * pw;
  const mapY = v => y1 - (Math.max(0, Math.min(v, yMax)) / yMax) * ph;

  // Grid Y
  ctx.font = '11px "Cascadia Code", Consolas, monospace';
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  let yTicks = 0;
  for (let yv = 0; yv <= yMax + 1e-6 && yTicks++ < 60; yv += yStep) {
    const py = mapY(yv);
    ctx.strokeStyle = pal.grid;
    ctx.beginPath(); ctx.moveTo(x0, py); ctx.lineTo(x1, py); ctx.stroke();
    ctx.fillStyle = pal.axis;
    ctx.fillText(String(Math.round(yv)), x0 - 8, py);
  }
  ctx.fillStyle = pal.text;
  ctx.font = '600 11px "Segoe UI", system-ui, sans-serif';
  ctx.fillText("MB/s", x0 - 8, y0 - 11);

  // Grid X
  const xStep = niceStep(xSpan, 7);
  const xDec = xStep < 0.1 ? 2 : (xStep < 1 ? 1 : 0);
  let xv = Math.ceil(xMin / xStep) * xStep;
  if (xv > xMax) xv = xMin;
  ctx.font = '11px "Cascadia Code", Consolas, monospace';
  ctx.textAlign = "center";
  ctx.textBaseline = "top";
  let xTicks = 0;
  for (; xv <= xMax + 1e-9 && xTicks++ < 60; xv += xStep) {
    const px = mapX(xv);
    ctx.strokeStyle = pal.grid;
    ctx.beginPath(); ctx.moveTo(px, y0); ctx.lineTo(px, y1); ctx.stroke();
    ctx.fillStyle = pal.axis;
    ctx.fillText(xv.toFixed(xDec), px, y1 + 8);
  }
  ctx.fillStyle = pal.axis;
  ctx.font = '11.5px "Segoe UI", system-ui, sans-serif';
  ctx.fillText(useGib ? t("axisXGib") : t("axisXIdx"), (x0 + x1) / 2, y1 + 25);

  // Threshold lines
  if (showThresh && state.threshold > 0) {
    ctx.save();
    ctx.font = '600 11px "Segoe UI", system-ui, sans-serif';
    ctx.textAlign = "right";
    ctx.textBaseline = "bottom";
    if (state.threshold <= yMax) {
      const pyT = mapY(state.threshold);
      ctx.setLineDash([7, 5]);
      ctx.strokeStyle = pal.thresh;
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(x0, pyT); ctx.lineTo(x1, pyT); ctx.stroke();
      ctx.fillStyle = pal.thresh;
      ctx.fillText(t("threshAvgLbl", { v: Math.round(state.threshold) }), x1 - 6, pyT - 4);
    }
    const p5T = state.threshold * 0.6;
    if (!state.avgOnly && p5T <= yMax) {
      const pyP = mapY(p5T);
      ctx.setLineDash([3, 4]);
      ctx.strokeStyle = pal.p5Thresh;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(x0, pyP); ctx.lineTo(x1, pyP); ctx.stroke();
      ctx.fillStyle = pal.p5Thresh;
      ctx.fillText(t("threshP5Lbl", { v: Math.round(p5T) }), x1 - 6, pyP - 3);
    }
    ctx.restore();
  }

  // Curves
  ctx.save();
  ctx.beginPath(); ctx.rect(x0, y0, pw, ph); ctx.clip();
  const drawPts = pts;
  const idxMap = new Map();
  pts.forEach((p, i) => idxMap.set(p.id, i + 1));
  const dotR = drawPts.length <= 220 ? 3.2 : 2.1;

  if (showP5) {
    ctx.strokeStyle = pal.p5Line;
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    let started = false;
    for (const p of drawPts) {
      if (p.p5 === null || p.p5 === undefined) continue;
      const px = mapX(useGib ? p.cum_gib : idxMap.get(p.id));
      const py = mapY(p.p5);
      if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
    }
    if (started) ctx.stroke();
  }

  if (showAvg) {
    ctx.strokeStyle = pal.avg;
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    let started = false;
    for (const p of drawPts) {
      if (p.avg === null || p.avg === undefined) continue;
      const px = mapX(useGib ? p.cum_gib : idxMap.get(p.id));
      const py = mapY(p.avg);
      if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
    }
    if (started) ctx.stroke();
  }

  // Markers
  let hasErr = false;
  for (const p of drawPts) {
    const px = mapX(useGib ? p.cum_gib : idxMap.get(p.id));
    const st = p.status || "ok";
    if (st === "error") hasErr = true;
    const refVal = p.avg !== null && p.avg !== undefined ? p.avg : p.after_avg;
    const refPy = refVal !== null && refVal !== undefined ? mapY(refVal) : y1;
    if (!opts.forExport) state.renderedPts.push({ px, py: refPy, p });

    if (showP5 && p.p5 !== null && p.p5 !== undefined && (drawPts.length <= 450 || ["cold", "refreshed", "jitter", "error"].includes(st))) {
      ctx.fillStyle = pal.p5;
      ctx.beginPath(); ctx.arc(px, mapY(p.p5), dotR, 0, Math.PI * 2); ctx.fill();
    }
    if (showAvg && p.avg !== null && p.avg !== undefined && (["cold", "refreshed", "error"].includes(st) || drawPts.length <= 180)) {
      const pyA = mapY(p.avg);
      ctx.beginPath();
      if (st === "error") {
        ctx.arc(px, pyA, dotR + 1.4, 0, Math.PI * 2);
        ctx.fillStyle = pal.err;
        ctx.fill();
        ctx.lineWidth = 1.2;
        ctx.strokeStyle = pal.errOutline;
        ctx.stroke();
      } else {
        ctx.arc(px, pyA, dotR, 0, Math.PI * 2);
        ctx.fillStyle = ["cold", "refreshed"].includes(st) ? pal.cold : pal.avg;
        ctx.fill();
      }
    }
    if (showAfter && p.after_avg !== null && p.after_avg !== undefined) {
      const pyAfter = mapY(p.after_avg);
      const col = st === "error" ? pal.err : pal.after;
      if (p.avg !== null && p.avg !== undefined) {
        ctx.save();
        ctx.setLineDash([2, 2]);
        ctx.strokeStyle = col;
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(px, mapY(p.avg)); ctx.lineTo(px, pyAfter); ctx.stroke();
        ctx.restore();
      }
      ctx.beginPath();
      ctx.arc(px, pyAfter, dotR + 1.4, 0, Math.PI * 2);
      ctx.fillStyle = col;
      ctx.fill();
      ctx.lineWidth = 1.1;
      ctx.strokeStyle = st === "error" ? pal.errOutline : pal.afterOutline;
      ctx.stroke();
    }
  }

  // Baseline CSV comparison curve
  if (state.compareData && state.compareData.points && state.compareData.points.length) {
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = state.theme === "light" ? "#7c3aed" : "#a78bfa";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    let startedB = false;
    state.compareData.points.forEach((bp, i) => {
      const px = mapX(useGib ? bp.cum_gib : (i + 1));
      const py = mapY(bp.avg);
      if (!startedB) { ctx.moveTo(px, py); startedB = true; } else ctx.lineTo(px, py);
    });
    if (startedB) ctx.stroke();
    ctx.restore();
  }

  ctx.restore(); // end plot clip

  if (!opts.forExport && state.dragZoom) {
    const dx0 = Math.max(x0, Math.min(state.dragZoom.xStart, state.dragZoom.xCur));
    const dx1 = Math.min(x1, Math.max(state.dragZoom.xStart, state.dragZoom.xCur));
    ctx.save();
    ctx.fillStyle = "rgba(56,189,248,0.18)";
    ctx.strokeStyle = pal.avg;
    ctx.lineWidth = 1;
    ctx.fillRect(dx0, y0, dx1 - dx0, ph);
    ctx.strokeRect(dx0, y0, dx1 - dx0, ph);
    ctx.restore();
  }

  // Legend
  const legend = [
    [pal.avg, t("legAvg")],
    [pal.p5, t("legP5")],
    [pal.cold, t("legCold")],
    [pal.after, t("legAfter")],
  ];
  if (state.compareData && state.compareData.points?.length) {
    legend.push([state.theme === "light" ? "#7c3aed" : "#a78bfa", t("legBaseline")]);
  }
  if (hasErr) legend.push([pal.err, t("legErr")]);
  let lx = x0 + (opts.forExport ? 0 : 4);
  const ly = opts.forExport ? 62 : 14;
  ctx.font = '11.5px "Segoe UI", system-ui, sans-serif';
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  for (const [col, txt] of legend) {
    ctx.fillStyle = col;
    ctx.fillRect(lx, ly - 5, 11, 10);
    ctx.fillStyle = pal.text;
    ctx.fillText(txt, lx + 15, ly);
    lx += 15 + ctx.measureText(txt).width + 18;
  }

  if (opts.forExport) {
    ctx.fillStyle = pal.text;
    ctx.font = '700 16px "Segoe UI", system-ui, sans-serif';
    ctx.fillText(`SSD Gentle Refresh v${state.lastInitInfo?.version || "14.0 Preview"}  |  ${t("targetLbl", { p: shortenPath(state.targetLabel, 56) })}`, x0, 22);
    ctx.fillStyle = pal.avg;
    ctx.font = '12.5px "Cascadia Code", Consolas, monospace';
    ctx.fillText($("graphSummary").textContent, x0, 42);
  } else if (state.targetLabel) {
    ctx.fillStyle = pal.axis;
    ctx.font = '11px "Segoe UI", system-ui, sans-serif';
    ctx.textAlign = "right";
    ctx.fillText(t("targetLbl", { p: shortenPath(state.targetLabel, 44) }), x1, ly);
  }
}

function drawGraph() {
  const canvas = $("speedCanvas");
  const wrap = canvas.parentElement;
  if (!wrap) return;
  const rect = wrap.getBoundingClientRect();
  const w = Math.max(120, Math.floor(rect.width - 12));
  const h = Math.max(100, Math.floor(rect.height - 12));
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  renderChartToContext(ctx, w, h, { forExport: false });
}

function resetGraphZoom() {
  state.zoom = null;
  if ($("btnResetZoom")) $("btnResetZoom").style.display = "none";
  drawGraph();
}

function getPlotXBounds() {
  const pts = getFilteredPoints();
  const useGib = document.querySelector('input[name="xAxis"]:checked')?.value === "gib";
  if (state.zoom && state.zoom.max > state.zoom.min) return { xMin: state.zoom.min, xMax: state.zoom.max, useGib };
  if (useGib) {
    const xs = pts.map(p => p.cum_gib || 0);
    return { xMin: Math.min(0, ...xs), xMax: Math.max(1e-6, ...xs), useGib };
  }
  return { xMin: pts.length > 1 ? 1 : 0, xMax: Math.max(1, pts.length), useGib };
}

function renderCompareSummary() {
  const cs = $("compareSummary");
  const res = state.compareData;
  if (!cs || !res) return;
  if (res.matched > 0) {
    const sign = res.mean_delta_mb >= 0 ? "+" : "";
    cs.textContent = t("cmpMatchedFmt", {
      name: res.file_name, m: res.matched, ba: res.mean_base_avg, ca: res.mean_cur_avg,
      s: sign, dm: res.mean_delta_mb, dp: res.mean_delta_pct, imp: res.improved, reg: res.regressed,
    });
  } else {
    cs.textContent = t("cmpNoMatchFmt", { name: res.file_name, tot: res.total_base_rows });
  }
  cs.classList.add("visible");
}

async function loadCompareCsv() {
  const res = await window.pywebview.api.load_compare_csv("");
  if (!res || res.cancelled) return;
  if (!res.ok) { showToast(res.error || t("toastCsvLoadErr"), "err"); return; }
  state.compareData = res;
  $("btnClearCompare").style.display = "inline-flex";
  renderCompareSummary();
  drawGraph();
  showToast(t("toastCsvLoaded", { n: res.file_name }), "ok");
}

function clearCompareCsv() {
  state.compareData = null;
  $("btnClearCompare").style.display = "none";
  $("compareSummary").classList.remove("visible");
  drawGraph();
}

function setupHover() {
  const canvas = $("speedCanvas");
  const tip = $("chartTip");
  let downPos = null;

  function nearestPt(mx, my) {
    if (!state.renderedPts.length) return null;
    let best = state.renderedPts[0];
    let bestDx = Math.abs(best.px - mx), bestDy = Math.abs(best.py - my);
    for (let i = 1; i < state.renderedPts.length; i++) {
      const it = state.renderedPts[i];
      const dx = Math.abs(it.px - mx), dy = Math.abs(it.py - my);
      if (dx < bestDx || (dx === bestDx && dy < bestDy)) { best = it; bestDx = dx; bestDy = dy; }
    }
    return best;
  }

  canvas.addEventListener("mousedown", ev => {
    if (ev.button !== 0 || !state.renderedPts.length) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
    const b = state.plotBox;
    if (mx < b.x0 || mx > b.x1 || my < b.y0 || my > b.y1) return;
    downPos = { mx, my };
    state.dragZoom = { xStart: mx, xCur: mx };
  });

  window.addEventListener("mouseup", ev => {
    if (!downPos || !state.dragZoom) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
    const b = state.plotBox;
    const spanPx = Math.abs(mx - downPos.mx);
    const prevDown = downPos;
    downPos = null;
    state.dragZoom = null;

    if (spanPx > 14) {
      const { xMin, xMax } = getPlotXBounds();
      const pw = Math.max(1, b.x1 - b.x0);
      const px0 = Math.max(b.x0, Math.min(prevDown.mx, mx));
      const px1 = Math.min(b.x1, Math.max(prevDown.mx, mx));
      const nMin = xMin + ((px0 - b.x0) / pw) * (xMax - xMin);
      const nMax = xMin + ((px1 - b.x0) / pw) * (xMax - xMin);
      if (nMax > nMin) {
        state.zoom = { min: nMin, max: nMax };
        $("btnResetZoom").style.display = "inline-flex";
      }
      drawGraph();
    } else if (Math.abs(mx - prevDown.mx) <= 6 && Math.abs(my - prevDown.my) <= 6) {
      const hit = nearestPt(mx, my);
      if (hit && hit.p && hit.p.path && Math.hypot(hit.px - mx, hit.py - my) <= 32) {
        revealFile(hit.p.path);
      }
      drawGraph();
    } else {
      drawGraph();
    }
  });

  canvas.addEventListener("wheel", ev => {
    if (!state.renderedPts.length) return;
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left;
    const b = state.plotBox;
    if (mx < b.x0 || mx > b.x1) return;
    ev.preventDefault();
    const { xMin, xMax } = getPlotXBounds();
    const span = xMax - xMin;
    if (span <= 1e-6) return;
    const frac = (mx - b.x0) / Math.max(1, b.x1 - b.x0);
    const pivot = xMin + frac * span;
    const factor = ev.deltaY < 0 ? 0.72 : 1.38;
    const fullPts = getFilteredPoints();
    const useGib = document.querySelector('input[name="xAxis"]:checked')?.value === "gib";
    const fMin = useGib ? Math.min(0, ...fullPts.map(p => p.cum_gib || 0)) : (fullPts.length > 1 ? 1 : 0);
    const fMax = useGib ? Math.max(1e-6, ...fullPts.map(p => p.cum_gib || 0)) : Math.max(1, fullPts.length);
    const newSpan = Math.min(fMax - fMin, Math.max((fMax - fMin) * 0.01, span * factor));
    let nMin = pivot - frac * newSpan;
    let nMax = nMin + newSpan;
    if (nMin < fMin) { nMin = fMin; nMax = fMin + newSpan; }
    if (nMax > fMax) { nMax = fMax; nMin = Math.max(fMin, fMax - newSpan); }
    if (newSpan >= (fMax - fMin) * 0.99) {
      resetGraphZoom();
    } else {
      state.zoom = { min: nMin, max: nMax };
      $("btnResetZoom").style.display = "inline-flex";
      drawGraph();
    }
  }, { passive: false });

  canvas.addEventListener("dblclick", resetGraphZoom);

  canvas.addEventListener("mousemove", ev => {
    const rect = canvas.getBoundingClientRect();
    const mx = ev.clientX - rect.left;
    const my = ev.clientY - rect.top;
    if (state.dragZoom) {
      state.dragZoom.xCur = mx;
      tip.style.display = "none";
      drawGraph();
      return;
    }
    if (!state.renderedPts.length) { tip.style.display = "none"; return; }
    const b = state.plotBox;
    if (mx < b.x0 || mx > b.x1 || my < b.y0 || my > b.y1) { tip.style.display = "none"; return; }

    const best = nearestPt(mx, my);
    if (!best) { tip.style.display = "none"; return; }
    const p = best.p;
    const stMap = {
      ok: t("tipOk"),
      cold: t("tipCold"),
      jitter: t("tipJitter"),
      refreshed: t("tipRefreshed", { e: p.engine || "" }),
      error: t("tipErr", { e: p.engine || "SHA-256" }),
    };
    const parts = [];
    if (p.avg !== null && p.avg !== undefined) parts.push(`Avg: ${Math.round(p.avg)} MB/s`);
    if (p.p5 !== null && p.p5 !== undefined) parts.push(`P5: ${Math.round(p.p5)} MB/s`);
    if (p.after_avg !== null && p.after_avg !== undefined) {
      let gain = "";
      if (p.avg && p.avg > 0) {
        const pct = ((p.after_avg - p.avg) / p.avg) * 100;
        gain = ` (${pct >= 0 ? "+" : ""}${Math.round(pct)} %)`;
      }
      parts.push(t("tipAfter", { v: Math.round(p.after_avg), g: gain }));
    }
    tip.innerHTML = `
      <div class="chart-tip-path">${escapeHtml(shortenPath(p.path, 62))}</div>
      <div>${(p.size_mib || 0).toFixed(1)} MiB · ${(p.cum_gib || 0).toFixed(2)} GiB · ${escapeHtml(stMap[p.status] || p.status)}</div>
      <div style="color:var(--accent);font-weight:600;">${escapeHtml(parts.join("  |  "))}</div>
      <div style="color:var(--text-dim);font-size:10px;margin-top:2px;">${escapeHtml(t("tipFooter"))}</div>
    `;
    tip.style.display = "block";
    const tw = tip.offsetWidth || 300, th = tip.offsetHeight || 70;
    const left = (mx + 18 + tw < rect.width) ? mx + 18 : Math.max(8, mx - tw - 12);
    const top = Math.max(8, Math.min(my - th / 2, rect.height - th - 8));
    tip.style.left = left + "px";
    tip.style.top = top + "px";
  });
  canvas.addEventListener("mouseleave", () => { tip.style.display = "none"; });
}
