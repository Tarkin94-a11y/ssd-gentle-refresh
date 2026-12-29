const ICON_SUN = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>';
const ICON_MOON = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.31 3 7 7 0 0 0 21 12.79z"/></svg>';

function applyTheme(theme, notifyBackend = true) {
  state.theme = theme === "light" ? "light" : "dark";
  const rootEl = document.documentElement;
  rootEl.classList.add("theme-switching");
  rootEl.setAttribute("data-theme", state.theme);
  $("btnTheme").innerHTML = state.theme === "dark" ? ICON_SUN : ICON_MOON;
  void rootEl.offsetHeight;
  requestAnimationFrame(() => rootEl.classList.remove("theme-switching"));
  try { localStorage.setItem("ssd_gr_theme", state.theme); } catch (_) {}
  if (notifyBackend && state.ready && window.pywebview?.api?.set_theme) {
    window.pywebview.api.set_theme(state.theme);
  }
  drawGraph();
}

function toggleTheme() {
  applyTheme(state.theme === "dark" ? "light" : "dark", true);
}
