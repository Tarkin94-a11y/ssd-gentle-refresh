build11();
init15();
if (window.pywebview && window.pywebview.api) initApp();
window.addEventListener("pywebviewready", initApp);
