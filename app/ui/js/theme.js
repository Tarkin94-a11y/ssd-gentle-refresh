function applyTheme() {
  state.theme = "light";
  document.documentElement.dataset.theme = "light";
  drawGraph();
}
