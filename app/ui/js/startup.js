build11();
if (window.pywebview && window.pywebview.api) initApp();
window.addEventListener("pywebviewready", initApp);
