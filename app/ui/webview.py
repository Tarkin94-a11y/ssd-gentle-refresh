HTML_UI = r"""<!DOCTYPE html>
<html lang="cs" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SSD Gentle Refresh v14.0 Preview</title>
<style>
  :root {
    --font-ui: "Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, sans-serif;
    --font-mono: "Cascadia Code", "Consolas", ui-monospace, monospace;
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --accent: #38bdf8;
    --accent-strong: #0ea5e9;
    --accent-soft: rgba(56, 189, 248, 0.14);
    --green: #34d399;
    --green-soft: rgba(52, 211, 153, 0.14);
    --amber: #fbbf24;
    --amber-soft: rgba(251, 191, 36, 0.15);
    --red: #f87171;
    --red-strong: #ef4444;
    --red-soft: rgba(248, 113, 113, 0.16);
    --purple: #c084fc;
    --transition: 160ms cubic-bezier(.2,.8,.2,1);
  }

  html[data-theme="dark"] {
    --bg: #0c111b;
    --bg-grad: radial-gradient(circle at 12% 0%, rgba(56,189,248,0.10), transparent 42%),
               radial-gradient(circle at 92% 100%, rgba(52,211,153,0.07), transparent 40%),
               #0c111b;
    --surface: #131a27;
    --surface-2: #182132;
    --surface-hover: #1f2a40;
    --border: rgba(148, 163, 184, 0.14);
    --border-strong: rgba(148, 163, 184, 0.25);
    --text: #e6ecf5;
    --text-muted: #93a2b8;
    --text-dim: #66758c;
    --console-bg: #090d14;
    --plot-bg: #0e1420;
    --grid: #1e293b;
    --shadow: 0 12px 32px rgba(0, 0, 0, 0.36);
    --modal-bg: rgba(4, 7, 13, 0.72);
    --input-bg: #0f1623;
  }

  html[data-theme="light"] {
    --bg: #f3f6fb;
    --bg-grad: radial-gradient(circle at 10% 0%, rgba(14,165,233,0.09), transparent 45%),
               radial-gradient(circle at 90% 100%, rgba(16,185,129,0.07), transparent 42%),
               #f3f6fb;
    --surface: #ffffff;
    --surface-2: #f4f7fc;
    --surface-hover: #e9eff8;
    --border: rgba(15, 23, 42, 0.10);
    --border-strong: rgba(15, 23, 42, 0.18);
    --text: #141923;
    --text-muted: #526074;
    --text-dim: #7b889c;
    --console-bg: #f8fafd;
    --plot-bg: #fafcff;
    --grid: #e3e9f2;
    --shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
    --modal-bg: rgba(15, 23, 42, 0.35);
    --input-bg: #ffffff;
    --accent: #0284c7;
    --accent-strong: #0369a1;
    --accent-soft: rgba(2, 132, 199, 0.10);
    --green: #059669;
    --green-soft: rgba(5, 150, 105, 0.11);
    --amber: #d97706;
    --scope-warning: #894600;
    --amber-soft: rgba(217, 119, 6, 0.12);
    --red: #dc2626;
    --red-strong: #dc2626;
    --red-soft: rgba(220, 38, 38, 0.10);
    --purple: #7c3aed;
  }

  * { box-sizing: border-box; }
  html.theme-switching *, html.theme-switching *::before, html.theme-switching *::after { transition: none !important; }
  html, body {
    margin: 0; padding: 0; height: 100%; overflow: hidden;
    font-family: var(--font-ui); font-size: 13px; color: var(--text);
    background: var(--bg-grad);
    user-select: none;
  }

  ::-webkit-scrollbar { width: 8px; height: 8px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 99px; }
  ::-webkit-scrollbar-thumb:hover { background: var(--text-dim); }

  .app {
    display: flex; flex-direction: column; height: 100vh; padding: 7px 11px; gap: 6px;
  }

  /* Header */
  .topbar {
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px 12px;
    padding: 5px 12px; border-radius: var(--radius-md);
    background: var(--surface); border: 1px solid var(--border);
    box-shadow: var(--shadow);
  }
  .brand { display: flex; align-items: center; gap: 11px; }
  .brand-mark {
    width: 34px; height: 34px; border-radius: 10px;
    background: linear-gradient(135deg, #0ea5e9, #10b981);
    display: grid; place-items: center; color: #fff; font-weight: 700;
    box-shadow: 0 4px 14px rgba(14, 165, 233, 0.35);
    flex-shrink: 0;
  }
  .brand-title { font-size: 15px; font-weight: 700; letter-spacing: -0.01em; line-height: 1.15; }
  .brand-sub { font-size: 11px; color: var(--text-muted); margin-top: 1px; }
  .top-actions { display: flex; align-items: center; gap: 8px; }

  .badge {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 600;
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-muted);
  }
  .badge.ok { color: var(--green); background: var(--green-soft); border-color: rgba(52,211,153,0.28); }
  .badge.warn { color: var(--amber); background: var(--amber-soft); border-color: rgba(251,191,36,0.32); }
  .dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }

  /* Buttons */
  .btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    padding: 7px 13px; border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong); background: var(--surface-2);
    color: var(--text); font-family: inherit; font-size: 12.5px; font-weight: 600;
    cursor: pointer; transition: all var(--transition); white-space: nowrap;
  }
  .btn:hover:not(:disabled) { background: var(--surface-hover); border-color: var(--accent); }
  .btn:active:not(:disabled) { transform: translateY(1px); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-sm { padding: 5px 10px; font-size: 11.5px; }
  .btn-primary {
    background: linear-gradient(135deg, #075985, #03699c);
    color: #fff; border-color: transparent;
    box-shadow: 0 4px 14px rgba(14, 165, 233, 0.28);
  }
  .btn-primary:hover:not(:disabled) { background: linear-gradient(135deg, #075985, #0671a4); border-color: transparent; }
  .btn-danger { color: var(--red); border-color: rgba(248,113,113,0.32); background: var(--red-soft); }
  .btn-danger:hover:not(:disabled) { background: rgba(248,113,113,0.25); border-color: var(--red); }
  .btn-accent { color: var(--accent); border-color: rgba(56,189,248,0.32); background: var(--accent-soft); }
  .btn-icon { width: 34px; height: 32px; padding: 0; }
  .lang-switch {
    display: inline-flex; align-items: center; padding: 2px; gap: 2px;
    border-radius: var(--radius-sm); border: 1px solid var(--border-strong);
    background: var(--surface-2); height: 32px;
  }
  .lang-btn {
    border: none; background: transparent; color: var(--text-muted);
    font-family: var(--font-mono); font-size: 11px; font-weight: 700;
    padding: 0 7px; height: 26px; border-radius: 5px; cursor: pointer;
    line-height: 1; transition: background var(--transition), color var(--transition);
  }
  .lang-btn:hover { color: var(--text); }
  .lang-btn.active { background: var(--accent-soft); color: var(--accent); }
  body.ui-ez .adv-only { display: none !important; }
  .ez-only { display: none; }
  body.ui-ez .ez-only { display: block; }
  body.ui-ez .num-grid { grid-template-columns: 1fr; }
  .ez-summary-box {
    padding: 8px 10px; border-radius: var(--radius-sm);
    background: var(--surface-2); border: 1px solid var(--border);
    font-size: 10.5px; line-height: 1.42; color: var(--text-muted);
  }
  .ez-summary-title {
    font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;
    color: var(--green); margin-bottom: 4px;
  }
  .ez-summary-list { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 5px; }
  .ez-pill {
    font-family: var(--font-mono); font-size: 9.5px; font-weight: 600;
    padding: 1.5px 6px; border-radius: 99px;
    background: var(--green-soft); color: var(--green); border: 1px solid rgba(52,211,153,0.25);
  }
  .drive-tip {
    position: fixed; z-index: 40; pointer-events: none; display: none;
    min-width: 260px; max-width: min(360px, calc(100vw - 20px)); max-height: calc(100vh - 20px); overflow: auto; padding: 10px 12px;
    border-radius: var(--radius-md); background: var(--surface);
    border: 1px solid var(--border-strong); box-shadow: 0 14px 36px rgba(0,0,0,0.42);
    font-size: 11px; color: var(--text); line-height: 1.38;
  }
  .drive-tip.open { display: block; }
  .dt-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
  .dt-title { font-weight: 700; font-size: 12px; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .dt-grid { display: grid; grid-template-columns: auto 1fr; gap: 2.5px 12px; font-size: 10.5px; }
  .dt-k { color: var(--text-dim); white-space: nowrap; }
  .dt-v { color: var(--text); font-family: var(--font-mono); text-align: right; white-space: nowrap; }
  .dt-v.good { color: var(--green); font-weight: 700; }
  .dt-v.warn { color: var(--amber); font-weight: 700; }
  .dt-v.bad { color: var(--red); font-weight: 700; }
  .dt-sep { height: 1px; background: var(--border); margin: 6px 0; }
  .dt-sec { font-size: 9.5px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: var(--accent); margin-bottom: 3px; }
  .dt-warn { margin-top: 5px; padding: 3px 6px; border-radius: 6px; background: var(--red-soft); color: var(--red); font-size: 10px; font-weight: 700; }

  /* Drive strip */
  .drives-strip {
    display: flex; gap: 8px; overflow-x: auto; padding-bottom: 2px; flex-shrink: 0;
  }
  .drive-card {
    flex: 1 0 235px; max-width: 380px;
    padding: 5px 10px; border-radius: var(--radius-md);
    background: var(--surface); border: 1px solid var(--border);
    cursor: pointer; transition: all var(--transition);
    display: flex; flex-direction: column; gap: 2px;
  }
  .drive-card:hover { background: var(--surface-hover); border-color: var(--border-strong); }
  .drive-card.active {
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent) inset, 0 6px 18px rgba(14,165,233,0.14);
  }
  .drive-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .drive-letter { font-weight: 700; font-size: 13px; display: flex; align-items: center; gap: 4px; flex-wrap: wrap; min-width: 0; overflow: hidden; }
  .drive-tag {
    font-size: 9px; font-weight: 700; padding: 1px 5px; border-radius: 99px;
    background: var(--accent-soft); color: var(--accent); letter-spacing: 0.02em; white-space: nowrap;
  }
  .drive-tag.bus { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
  .drive-tag.fmt4kn { background: rgba(167,139,250,0.16); color: var(--purple); }
  .drive-tag.fmt512 { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
  .drive-tag.gen5 { background: var(--accent-soft); color: var(--accent); }
  .drive-tag.gen4 { background: var(--green-soft); color: var(--green); }
  .drive-tag.gen3 { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
  .drive-tag.hdd { background: var(--amber-soft); color: var(--amber); border: 1px solid rgba(251,191,36,0.35); }
  .drive-tag.warn { background: var(--amber-soft); color: var(--amber); }
  .drive-temp-wrap { display: flex; align-items: center; gap: 4px; flex-shrink: 0; }
  .drive-temp-sub { font-family: var(--font-mono); font-size: 9.5px; color: var(--text-dim); }
  .drive-temp {
    font-family: var(--font-mono); font-size: 11px; font-weight: 700;
    padding: 2px 7px; border-radius: 99px; background: var(--surface-2); color: var(--text-muted); white-space: nowrap;
  }
  .drive-temp.cool { color: var(--green); background: var(--green-soft); }
  .drive-temp.warm { color: var(--amber); background: var(--amber-soft); }
  .drive-temp.hot { color: var(--red); background: var(--red-soft); }
  .drive-model { font-size: 10.5px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .drive-model-name { overflow: hidden; text-overflow: ellipsis; min-width: 0; }
  .drive-model-right { display: flex; align-items: center; gap: 5px; flex-shrink: 0; }
  .drive-health {
    display: inline-flex; align-items: center; gap: 3px;
    font-family: var(--font-mono); font-size: 9.6px; font-weight: 700;
    padding: 0.5px 5px; border-radius: 99px; line-height: 1.35;
    background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border);
  }
  .drive-health svg { width: 9px; height: 9px; flex-shrink: 0; }
  .drive-health.good { color: var(--green); background: var(--green-soft); border-color: rgba(52,211,153,0.28); }
  .drive-health.warn { color: var(--amber); background: var(--amber-soft); border-color: rgba(251,191,36,0.34); }
  .drive-health.bad { color: var(--red); background: var(--red-soft); border-color: rgba(248,113,113,0.38); }
  .drive-phys { color: var(--text-dim); font-family: var(--font-mono); font-size: 9.8px; flex-shrink: 0; }
  .bar { height: 5px; border-radius: 99px; background: var(--surface-2); overflow: hidden; }
  .bar > span { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, var(--accent), var(--green)); transition: width 300ms ease; }
  .drive-cap { display: flex; justify-content: space-between; font-size: 10.5px; color: var(--text-dim); font-family: var(--font-mono); }

  /* Main layout */
  .workspace {
    flex: 1; min-height: 0; display: grid; grid-template-columns: 348px 1fr; gap: 10px;
  }
  .panel {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-md); box-shadow: var(--shadow);
    display: flex; flex-direction: column; min-height: 0; overflow: hidden;
  }

  /* Left Config Sidebar */
  .sidebar-scroll {
    flex: 1; overflow-y: auto; padding: 5px 10px; display: flex; flex-direction: column; gap: 3.5px;
  }
  .mini-link {
    background: none; border: none; padding: 0; color: var(--accent); font: inherit;
    font-size: 9.5px; font-weight: 700; cursor: pointer; text-decoration: underline;
  }
  .mini-link:hover:not(:disabled) { filter: brightness(1.18); }
  .mini-link:disabled { opacity: 0.45; cursor: not-allowed; }
  .inline-temp {
    width: 44px; padding: 1px 4px; border-radius: 5px;
    border: 1px solid var(--border-strong); background: var(--input-bg);
    color: var(--text); font-family: var(--font-mono); font-size: 10.5px; text-align: center;
  }
  .toggle-row.thermal-off .inline-temp { opacity: 0.45; }
  .prof-bar { display: flex; gap: 4px; align-items: center; margin-top: 3px; }
  .prof-bar .select { padding: 2px 6px; font-size: 11px; }
  .prof-mini-btn {
    padding: 2px 6px; border-radius: 5px; border: 1px solid var(--border-strong);
    background: var(--surface-2); color: var(--text-muted); font-size: 10.5px; font-weight: 700;
    cursor: pointer; white-space: nowrap;
  }
  .prof-mini-btn:hover:not(:disabled) { border-color: var(--accent); color: var(--text); }
  .prof-mini-btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .compare-line {
    display: none; padding: 4px 12px; background: rgba(167,139,250,0.12);
    border-bottom: 1px solid var(--border); font-family: var(--font-mono); font-size: 10.5px;
    color: var(--purple); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex-shrink: 0;
  }
  .compare-line.visible { display: block; }
  .queue-link { color: var(--text); cursor: pointer; }
  .queue-link:hover { color: var(--accent); text-decoration: underline; }
  .sec-title {
    font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
    color: var(--text-dim); margin-bottom: 2px; display: flex; align-items: center; justify-content: space-between;
  }
  .row-inline { display: flex; gap: 6px; align-items: center; }
  .input, .select {
    width: 100%; padding: 4px 8px; border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong); background: var(--input-bg);
    color: var(--text); font-family: inherit; font-size: 12px;
    outline: none; transition: border-color var(--transition);
  }
  .input:focus, .select:focus { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-soft); }
  .input:disabled, .select:disabled { opacity: 0.5; }
  .input-mono { font-family: var(--font-mono); }

  /* Segmented control */
  .segmented {
    display: grid; grid-template-columns: 1fr 1fr; padding: 2px;
    border-radius: var(--radius-sm); background: var(--input-bg);
    border: 1px solid var(--border);
  }
  .seg-btn {
    border: none; background: transparent; color: var(--text-muted);
    padding: 4px 7px; border-radius: 6px; font-family: inherit; font-size: 11.5px; font-weight: 600;
    cursor: pointer; transition: none;
  }
  .seg-btn.active { background: var(--accent-soft); color: var(--accent); box-shadow: 0 1px 4px rgba(0,0,0,0.12); }
  .seg-btn.apply.active { background: var(--amber-soft); color: var(--amber); }
  .seg-btn:disabled { opacity: 0.38; cursor: not-allowed; filter: grayscale(0.4); }

  /* DRY-RUN queue card */
  .queue-card {
    display: none; align-items: center; justify-content: space-between; gap: 5px;
    margin-top: 4px; padding: 3px 6px; border-radius: var(--radius-sm);
    background: var(--amber-soft); border: 1px solid rgba(251,191,36,0.34);
  }
  .queue-card.visible { display: flex; }
  .queue-card.armed { border-color: var(--amber); box-shadow: 0 0 0 1px rgba(251,191,36,0.25) inset; }
  .queue-main { display: flex; align-items: center; gap: 6px; min-width: 0; flex: 1; cursor: pointer; }
  .queue-main input { accent-color: var(--amber); cursor: pointer; flex-shrink: 0; margin: 0; }
  .queue-info { min-width: 0; flex: 1; line-height: 1.18; }
  .queue-title { font-size: 10.5px; font-weight: 700; color: var(--amber); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .queue-sub { font-size: 9.5px; color: var(--text-muted); font-family: var(--font-mono); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .queue-clear {
    width: 20px; height: 20px; border-radius: 5px; border: 1px solid transparent;
    background: transparent; color: var(--text-muted); font-size: 13px; line-height: 1;
    cursor: pointer; flex-shrink: 0; display: inline-flex; align-items: center; justify-content: center;
  }
  .queue-clear:hover:not(:disabled) { background: var(--red-soft); color: var(--red); border-color: rgba(248,113,113,0.35); }
  .queue-clear:disabled { opacity: 0.4; cursor: not-allowed; }

  /* Presets */
  .preset-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; }
  .preset-chip {
    padding: 4px 4px; border-radius: 7px; border: 1px solid var(--border);
    background: var(--surface-2); color: var(--text-muted);
    font-family: inherit; font-size: 11px; font-weight: 600; cursor: pointer;
    transition: all var(--transition); text-align: center;
  }
  .preset-chip:hover:not(:disabled) { border-color: var(--accent); color: var(--text); background: var(--surface-hover); }
  .preset-chip:disabled { opacity: 0.45; cursor: not-allowed; }

  /* Numeric grid */
  .num-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 5px 7px; }
  .field label { display: flex; justify-content: space-between; font-size: 10.5px; color: var(--text-muted); margin-bottom: 2px; font-weight: 600; }
  .p5-hint { color: var(--accent); font-family: var(--font-mono); font-size: 10px; }

  /* Toggle switches */
  .toggles { display: flex; flex-direction: column; gap: 2px; }
  .sidebar-scroll > * { min-width:0; flex-shrink:0; }
  .toggles .toggle-row { min-width:0; }
  .toggles .toggle-text { min-width:0; overflow-wrap:anywhere; }
  #groupDetails { margin:0 0 2px 6px; border-left:2px solid var(--border); padding-left:6px; }
  #groupDetails summary { cursor:pointer; padding:4px; font-size:11px; color:var(--accent); }
  #groupCount { float:right; }
  #groupDetails p { margin:4px; line-height:1.35; }
  .switch input:indeterminate + .slider {background:var(--accent-strong);}
  .switch input:indeterminate + .slider::before {transform:translateX(7px);}

  .toggle-row {
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
    padding: 2px 7px; border-radius: var(--radius-sm);
    background: var(--surface-2); border: 1px solid transparent;
    cursor: pointer; transition: all var(--transition);
  }
  .toggle-row:hover { border-color: var(--border-strong); background: var(--surface-hover); }
  .toggle-text { font-size: 11px; font-weight: 500; line-height: 1.15; }
  .toggle-sub { font-size: 10px; color: var(--text-dim); margin-top: 1px; }
  .switch { position: relative; width: 32px; height: 17px; flex-shrink: 0; }
  .switch input { opacity: 0; width: 0; height: 0; }
  .slider {
    position: absolute; inset: 0; border-radius: 99px;
    background: var(--border-strong); transition: all var(--transition);
  }
  .slider::before {
    content: ""; position: absolute; width: 11px; height: 11px; left: 3px; top: 3px;
    border-radius: 50%; background: #fff; transition: transform var(--transition);
    box-shadow: 0 1px 3px rgba(0,0,0,0.3);
  }
  .switch input:checked + .slider { background: var(--accent-strong); }
  .switch input:checked + .slider::before { transform: translateX(15px); }
  .method-choices {display:flex;gap:5px;margin:4px 0}
  .method-choices button {flex:1;padding:3px 4px;min-height:23px}
  .method-choices button[aria-pressed=true] {border-color:var(--accent);color:var(--accent);background:var(--surface-2)}
  #methodNotice {font-size:11px;color:var(--text-muted);line-height:1.35}
  .switch input:disabled:checked + .slider {opacity:.85}
  .switch input:disabled + .slider {cursor:not-allowed}
  .switch input:disabled + .slider { opacity: 0.45; }

  /* Info hint bar */
  .hint-box {
    padding: 3px 7px; border-radius: var(--radius-sm);
    background: var(--accent-soft); border: 1px solid rgba(56,189,248,0.22);
    color: var(--text); font-size: 9.5px; line-height: 1.22; min-height: 24px;
  }

  /* Sidebar footer actions */
  .sidebar-footer {
    padding: 6px 10px; border-top: 1px solid var(--border);
    background: var(--surface-2); display: flex; flex-direction: column; gap: 4px;
  }
  #btnStart.full4wide{grid-column:1/-1;min-width:0;white-space:normal;padding:5px}
  .action-main:has(.full4wide){grid-template-columns:1fr 1fr}
  .action-main { display: grid; grid-template-columns: 1fr auto auto; gap: 6px; }
  .action-sec { display: grid; grid-template-columns: 1fr auto; gap: 6px; }

  /* Right Main Area */
  .right-col { display: flex; flex-direction: column; gap: 10px; min-height: 0; }

  /* KPI Strip + Progress */
  .kpi-panel { padding: 9px 12px; display: flex; flex-direction: column; gap: 6px; flex-shrink: 0; }
  .kpi-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; }
  .kpi {
    padding: 7px 10px; border-radius: var(--radius-sm);
    background: var(--surface-2); border: 1px solid var(--border);
    min-width: 0;
  }
  .kpi-lbl { font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-dim); font-weight: 700; }
  .kpi-val { font-size: 15px; font-weight: 700; font-family: var(--font-mono); margin-top: 1px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .kpi-sub { font-size: 10.5px; color: var(--text-muted); font-family: var(--font-mono); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .kpi.ok .kpi-val { color: var(--green); }
  .kpi.cold .kpi-val { color: var(--amber); }
  .kpi.err .kpi-val { color: var(--red); }
  .kpi.acc .kpi-val { color: var(--accent); }

  .status-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px; font-size: 11.5px; }
  .status-msg { font-weight: 600; white-space: nowrap; }
  .status-file { color: var(--text-dim); font-family: var(--font-mono); font-size: 11px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex: 1; text-align: right; }
  .prog-meta {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    font-family: var(--font-mono); font-size: 10.5px; color: var(--text-muted);
    min-height: 14px;
  }
  .prog-meta strong { color: var(--text); }
  .prog-pct { color: var(--accent); font-weight: 700; }
  .prog-tbw.warn { color: var(--amber); font-weight: 700; }
  .prog-tbw.hot { color: var(--red); font-weight: 700; }
  .prog-track { height: 8px; border-radius: 99px; background: var(--surface-2); overflow: hidden; position: relative; border: 1px solid var(--border); }
  .prog-bar { height: 100%; width: 0%; border-radius: 99px; background: linear-gradient(90deg, var(--accent), var(--green)); transition: width 180ms ease; }
  .prog-track.indeterminate .prog-bar {
    position: absolute; width: 32%;
    animation: slideInd 1.35s infinite ease-in-out;
  }
  .tbw-track { height: 3px; border-radius: 99px; background: var(--surface-2); overflow: hidden; display: none; }
  .tbw-track.visible { display: block; }
  .tbw-bar { height: 100%; width: 0%; border-radius: 99px; background: var(--amber); transition: width 220ms ease; }
  .tbw-bar.hot { background: var(--red); }
  @keyframes slideInd {
    0% { left: -34%; }
    100% { left: 102%; }
  }

  /* Tabs */
  .tab-header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 6px 10px; border-bottom: 1px solid var(--border);
    background: var(--surface-2); gap: 8px; flex-shrink: 0;
  }
  .tabs { display: flex; gap: 4px; flex-wrap: wrap; }
  .tab-btn {
    border: none; background: transparent; color: var(--text-muted);
    padding: 6px 10px; border-radius: 7px; font-family: inherit; font-size: 12px; font-weight: 600; white-space: nowrap;
    cursor: pointer; transition: all var(--transition);
  }
  .tab-btn:hover { background: var(--surface-hover); color: var(--text); }
  .tab-btn.active { background: var(--surface); color: var(--accent); box-shadow: 0 1px 4px rgba(0,0,0,0.16); border: 1px solid var(--border); }

  .tab-body { flex: 1; min-height: 0; display: none; flex-direction: column; overflow: hidden; }
  .tab-body.active { display: flex; }

  /* Graph Tab */
  .graph-toolbar {
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px;
    padding: 7px 10px; border-bottom: 1px solid var(--border); font-size: 11.5px;
  }
  .graph-controls { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .chk-pill { display: inline-flex; align-items: center; gap: 5px; cursor: pointer; color: var(--text-muted); font-weight: 500; }
  .chk-pill input { accent-color: var(--accent-strong); cursor: pointer; }
  .summary-line {
    padding: 5px 12px; background: var(--input-bg); border-bottom: 1px solid var(--border);
    font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex-shrink: 0;
  }
  .canvas-wrap { flex: 1; min-height: 0; position: relative; padding: 6px; background: var(--plot-bg); }
  #speedCanvas { width: 100%; height: 100%; display: block; cursor: crosshair; }

  .chart-tip {
    position: absolute; pointer-events: none; display: none; z-index: 20;
    background: var(--surface); border: 1px solid var(--accent);
    border-radius: 9px; padding: 8px 10px; box-shadow: var(--shadow);
    font-size: 11px; font-family: var(--font-mono); max-width: 440px; line-height: 1.45;
  }
  .chart-tip-path { font-weight: 700; color: var(--text); word-break: break-all; margin-bottom: 2px; }

  /* Console Tab */
  .console-toolbar {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 6px 10px; border-bottom: 1px solid var(--border);
  }
  .filter-pills { display: flex; gap: 4px; }
  .pill {
    border: 1px solid var(--border); background: var(--surface-2); color: var(--text-muted);
    padding: 4px 9px; border-radius: 99px; font-size: 11px; font-weight: 600; cursor: pointer;
    font-family: inherit;
  }
  .pill.active { background: var(--accent-soft); color: var(--accent); border-color: rgba(56,189,248,0.35); }
  .console-box {
    flex: 1; overflow: auto; padding: 8px 12px;
    background: var(--console-bg); font-family: var(--font-mono); font-size: 11.5px;
    line-height: 1.48; user-select: text;
  }
  .log-line { white-space: pre-wrap; word-break: break-word; }
  .log-header { color: var(--accent); font-weight: 600; }
  .log-ok { color: var(--green); }
  .log-move { color: var(--purple); }
  .log-cold { color: var(--amber); }
  .log-jitter { color: #38bdf8; }
  .log-warn { color: #f59e0b; }
  .log-err { color: var(--red); font-weight: 600; }
  .log-info { color: var(--text); opacity: 0.88; }

  /* History Tab */
  .hist-toolbar {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 7px 10px; border-bottom: 1px solid var(--border);
  }
  .table-wrap { flex: 1; overflow: auto; user-select: text; }
  table { width: 100%; border-collapse: collapse; font-size: 11.5px; }
  th {
    position: sticky; top: 0; background: var(--surface-2); z-index: 2;
    text-align: left; padding: 7px 10px; font-size: 10.5px; text-transform: uppercase;
    letter-spacing: 0.04em; color: var(--text-dim); border-bottom: 1px solid var(--border);
  }
  td { padding: 6px 10px; border-bottom: 1px solid var(--border); vertical-align: middle; }
  tr:hover td { background: var(--surface-hover); }
  .mono { font-family: var(--font-mono); }
  .st-pill {
    display: inline-block; padding: 2px 7px; border-radius: 99px; font-size: 10px; font-weight: 700;
  }
  .st-ok { background: var(--green-soft); color: var(--green); }
  .st-warn { background: var(--amber-soft); color: var(--amber); }
  .st-err { background: var(--red-soft); color: var(--red); }

  /* Help Tab */
  .help-scroll { flex: 1; overflow-y: auto; padding: 14px 18px; line-height: 1.55; user-select: text; }
  .help-card {
    background: var(--surface-2); border: 1px solid var(--border);
    border-radius: var(--radius-md); padding: 12px 14px; margin-bottom: 10px;
  }
  .help-card h3 { margin: 0 0 6px 0; font-size: 13.5px; color: var(--accent); }
  .help-card p, .help-card li { margin: 4px 0; color: var(--text); font-size: 12.5px; }
  .help-card ul { margin: 4px 0 0 18px; padding: 0; }
  .help-note {
    background: var(--amber-soft); border: 1px solid rgba(251,191,36,0.35);
    border-radius: var(--radius-md); padding: 11px 14px; margin-bottom: 10px; font-size: 12px;
  }

  /* Modal & Toast */
  .modal-backdrop {
    position: fixed; inset: 0; background: var(--modal-bg); backdrop-filter: blur(4px);
    display: none; align-items: center; justify-content: center; z-index: 50;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    width: 470px; max-width: calc(100vw - 32px);
    background: var(--surface); border: 1px solid var(--border-strong);
    border-radius: var(--radius-lg); padding: 18px 20px; box-shadow: 0 24px 60px rgba(0,0,0,0.45);
  }
  .modal h2 { margin: 0 0 8px 0; font-size: 16px; }
  .modal-body { font-size: 12.5px; color: var(--text-muted); line-height: 1.5; white-space: pre-wrap; margin-bottom: 16px; max-height: 55vh; overflow: auto; }
  .modal-body.mono { font-family: var(--font-mono); font-size: 11px; background: var(--console-bg); border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 10px; }
  .modal-actions { display: flex; justify-content: flex-end; gap: 8px; }

  .toast {
    position: fixed; right: 18px; bottom: 18px; z-index: 60;
    padding: 10px 14px; border-radius: var(--radius-sm);
    background: var(--surface); border: 1px solid var(--border-strong);
    box-shadow: var(--shadow); font-size: 12px; font-weight: 600;
    opacity: 0; transform: translateY(8px); pointer-events: none; transition: all 180ms ease;
  }
  .toast.show { opacity: 1; transform: translateY(0); }

  .toast.ok { border-color: var(--green); color: var(--green); }
  .toast.err { border-color: var(--red); color: var(--red); }

  @media (max-width: 1120px) {
    .workspace { grid-template-columns: 315px 1fr; }
    .kpi-grid { grid-template-columns: repeat(3, 1fr); }
  }
  body.ui-ez :is(#drivesStrip,.num-grid,.action-sec,.hint-box,.tab-header,.console-toolbar,
    .kpi-grid,.tbw-track,#queueCard,.top-actions > :not(.ui-mode-switch),.tab-body:not(#tab-console)) {
    display:none !important;
  }
  body.ui-ez .workspace { display:flex; flex-direction:column; }
  body.ui-ez .workspace > aside {display:grid; grid-template-columns:1fr auto; align-items:center; padding:14px; gap:18px}
  body.ui-ez .sidebar-scroll {display:grid; grid-template-columns:minmax(230px,1fr) 250px; gap:4px 16px; padding:0}
  body.ui-ez .sidebar-scroll > div:nth-child(3) {display:none}
  body.ui-ez .sidebar-footer {border:0; padding:0; background:transparent}
  body.ui-ez .right-col { flex:1 }
  body.ui-ez #tab-console {display:flex;flex-direction:column;min-height:0;flex:1}
  body.ui-ez .console-box {padding:16px; font-size:12px; line-height:1.6}
  body.ui-ez .log-info, body.ui-ez .log-header, body.ui-ez .log-jitter {display:none}
  body.ui-ez #ezMethod {grid-column:1/-1;color:var(--text-muted);font-size:12px;margin-top:6px}
  body.ui-ez #ezStats {padding:10px 14px;font-weight:600;border-bottom:1px solid var(--border)}
  body.ui-ez #ezDrive {width:75px;flex:none}
  @media(max-width:980px){
    body.ui-ez .workspace > aside {grid-template-columns:1fr;gap:8px}
  }
  @media(max-width:600px){body.ui-ez .sidebar-scroll{grid-template-columns:1fr}}
#cal12{font-size:11px;color:var(--text-dim);margin:3px 0}
#cal12:empty{display:none}
.effect12{margin:10px 0;padding:13px;border:1px solid #6f92ac55;border-radius:10px;background:#4898ca09}
.score12,#paired12{display:grid;grid-template-columns:repeat(auto-fit,minmax(106px,1fr));gap:7px;margin:10px 0}
.score12>div{padding:9px;background:#6896bb17;border-radius:7px;font-size:12px}
.score12 b{display:block;font-size:16px;margin-top:6px;font-variant-numeric:tabular-nums}
.strip12{display:flex;height:7px;overflow:hidden;border-radius:8px;margin:9px 0}
#paired12{grid-template-columns:repeat(auto-fit,minmax(185px,1fr))}
#paired12 canvas{width:100%;display:block;cursor:crosshair;margin-top:6px}
.effect12 details{overflow:auto;max-height:250px}
#guide13,body.ui-ez .workspace{display:none!important}
body.ui-ez #guide13{display:block!important;overflow:auto;flex:1;min-height:0;padding:4px 1.5% 22px}
body.ui-ez .top-actions>:is(.lang-switch,#btnTheme,#btnTray,#btnRefreshDrives){display:flex!important}
body.ui-ez .top-actions{flex-wrap:wrap}
body.ui-ez #modeEz{width:auto;padding-inline:12px}

.wDialog{max-width:min(520px,90vw);border-radius:14px;border:1px solid var(--border);background:var(--surface);color:var(--text);padding:22px;overflow-wrap:anywhere}
.wDialog::backdrop{background:#071124aa}
.wChecks>div,.wEntry{padding:7px 0;border-bottom:1px solid var(--border);font-size:13px}
.wChecks>div{display:flex;justify-content:space-between;gap:12px}
.wChecks b{text-align:right}
.wGood{color:var(--green)}.wBad{color:var(--amber)}
body.light .wGood,body[data-theme="light"] .wGood,html[data-theme="light"] .wGood{color:#10663e}
html[data-theme="light"] .wBad{color:#984007}
.wExplain{margin-top:12px;font-size:13px}.wExplain summary{cursor:pointer;color:var(--accent);font-weight:600;padding:6px 0}
.wFiles{max-height:300px;overflow:auto}
.wMiniMap{display:grid;grid-template-columns:repeat(32,1fr);gap:2px;margin:6px 0 10px}.wMiniMap i{height:11px;border-radius:2px}
#guide13 .wSplit>div{min-width:0}#guide13 .wTools{flex-wrap:wrap}
#guide13 .wTask{display:grid;grid-template-columns:repeat(auto-fit,minmax(148px,1fr));gap:8px;margin:12px 0}
#guide13 .wTask button{white-space:normal;height:auto;padding:12px;text-align:left;justify-content:flex-start}
#guide13>div{max-width:1180px;margin:auto}
#guide13 .wSteps{display:flex;gap:6px;margin:6px 0 20px}
.wSteps button{display:flex;align-items:center;justify-content:center;gap:9px;flex:1;font:inherit;color:var(--text-muted);background:var(--surface);border:1px solid var(--border);border-radius:9px;padding:12px 4px;cursor:pointer}
.wSteps button:disabled{opacity:.64;cursor:default}
.wSteps button.now,.wDrive.now{color:var(--accent);border-color:var(--accent);background:var(--accent-soft)}
.wSteps b{border-radius:50%;border:1px solid;padding:3px;min-width:24px}
.wSteps .now b{background:var(--accent);color:var(--bg);border-color:transparent}
.wTitle{font-size:clamp(20px,2vw,27px);letter-spacing:-.6px;font-weight:700}
.wFlex{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.wSplit{display:grid;grid-template-columns:1.55fr 1fr;gap:16px;margin-top:16px}
.wCard,.wDrive{padding:18px;border:1px solid var(--border);background:var(--surface);border-radius:13px;min-width:0;line-height:1.5;overflow-wrap:anywhere}
.wCard h3{margin:0 0 10px;font-size:16px}
.wCard p,.wDesc{color:var(--text-muted);font-size:13px;line-height:1.55;margin:6px 0 13px}
.wDrives,.wStats{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:10px 0 18px}
.wDrive{cursor:pointer;padding:12px;text-align:left;color:var(--text);background:var(--surface-2);font:inherit}
.wDrive:hover,.wSteps button:enabled:hover{border-color:var(--accent)}
.wDrive b,.wStats b{font-size:19px;display:block;color:var(--text);margin-bottom:5px}
.wStats>div{background:var(--surface-2);color:var(--text-muted);padding:11px;border-radius:9px}
.wDrive small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:5px 0}
.wLine{height:5px;background:var(--border);border-radius:10px;overflow:hidden;margin:10px 0}
.wLine i{height:100%;display:block;background:var(--accent)}
.wNote{padding:13px 15px;border-radius:9px;background:var(--accent-soft);margin:12px 0;line-height:1.6}
.wAlert{background:var(--amber-soft);border-left:3px solid var(--amber)}
.wTools{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0}
#guide13 .btn{font-size:13px;min-height:34px;padding:7px 12px;white-space:normal}
#guide13 .btn-primary{padding:10px 18px}
#guide13 .wPath{user-select:text;font-family:Consolas,monospace;font-size:14px;overflow-wrap:anywhere;margin:12px 0}
.wLive{width:100%;height:182px;display:block}
.wTiles{display:grid;grid-template-columns:repeat(40,1fr);gap:3px;margin:13px 0}
.wTiles i{height:12px;border-radius:2px}
#guide13 .wLog{font:12px/1.6 Consolas,monospace;white-space:pre-wrap;max-height:140px;overflow:auto;user-select:text}
#guide13 label{display:block;margin:14px 0}
#guide13 .wCard .effect12{max-height:none;overflow:auto}
@media(max-width:900px){.wSplit{grid-template-columns:1fr}.wSteps button{flex-direction:column;font-size:11px;gap:4px}.wCard{padding:13px}}
.wExtras{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:12px}.wExtras button{background:var(--surface)}.wExtras strong{color:var(--accent);display:block;margin-bottom:6px}.wExtras span{color:var(--text-muted);line-height:1.45;font-size:12px}.wSteps button.now b{color:#fff;background:var(--accent-strong)}body.ui-ez .lang-switch.ui-mode-switch{flex:none}



body.ui-ez .top-actions>#holiday13{display:inline-flex!important}
#holiday13[aria-pressed=true]{color:#fff;background:#a12940;border-color:#e98591}
.festive13 .topbar{background:linear-gradient(112deg,#123d3c,#102437 65%,#402137);border-color:#957449}
.festive13 .brand-title{color:#fff}
.festive13 .brand-sub{color:#c4e6df}
.festive13 .brand-mark{background:linear-gradient(150deg,#d63347,#94203b);box-shadow:0 0 0 1px #eebf75;position:relative}
.festive13 .brand-mark:before{content:'';position:absolute;top:-3px;left:-2px;right:-2px;height:7px;background:white;border-radius:8px;transform:rotate(-5deg)}
.festive13 .brand-mark:after{content:'✦';position:absolute;right:-6px;top:-9px;color:#ffdc86;font-size:16px}
.festive13 .brand #verLabel{color:#ffdc86!important}
.festive13 .wTitle{display:flex;align-items:center;gap:14px}
.festive13 .wTitle:after{content:'';height:42px;flex:1;background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22237%22%20height%3D%2242%22%3E%3Cg%20transform%3D%22translate%2845%2026%29%20scale%280.4%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23578989%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%2878%2016%29%20scale%280.65%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%2324756b%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28101%2025%29%20scale%280.425%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%2357958b%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28138%2010%29%20scale%280.8%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23267568%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28165%2021%29%20scale%280.525%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%234e9187%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28204%203%29%20scale%280.975%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23146457%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Cg%20transform%3D%22translate%28225%2026%29%20scale%280.4%29%22%3E%3Cpath%20d%3D%22M0%200L-10%2015H-5L-14%2025H-8L-18%2037H18L8%2025H14L5%2015H10Z%22%20fill%3D%22%23468579%22/%3E%3Cpath%20d%3D%22M-9%2014L0%200L9%2014L0%2010Z%22%20fill%3D%22%23aedbd9%22/%3E%3Cpath%20fill%3D%22%23edb249%22%20d%3D%22M0%20-3L2%201L6%202L2%204L3%208L0%206L-3%208L-2%204L-6%202L-2%201Z%22/%3E%3C/g%3E%3Ccircle%20cx%3D%220%22%20cy%3D%224%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2253%22%20cy%3D%2221%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22106%22%20cy%3D%226%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22159%22%20cy%3D%2223%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22212%22%20cy%3D%228%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2230%22%20cy%3D%2225%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2283%22%20cy%3D%2210%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22136%22%20cy%3D%2227%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22189%22%20cy%3D%2212%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%227%22%20cy%3D%2229%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2260%22%20cy%3D%2214%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22113%22%20cy%3D%2231%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22166%22%20cy%3D%2216%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22219%22%20cy%3D%2233%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2237%22%20cy%3D%2218%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2290%22%20cy%3D%2235%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22143%22%20cy%3D%2220%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22196%22%20cy%3D%225%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2214%22%20cy%3D%2222%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2267%22%20cy%3D%227%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22120%22%20cy%3D%2224%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22173%22%20cy%3D%229%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%22226%22%20cy%3D%2226%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2244%22%20cy%3D%2211%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3Ccircle%20cx%3D%2297%22%20cy%3D%2228%22%20r%3D%221.3%22%20fill%3D%22%2381b5cf%22/%3E%3C/svg%3E") right bottom / auto 42px no-repeat}
.festive13 #guide13 .wCard{border-top:2px solid #cba564}
.festive13 .wSteps button.now{box-shadow:inset 0 -3px #d4ae68}
.festive13 #guide13{background:radial-gradient(ellipse at 87% 90%,#16846817,transparent 58%)}
#garland13{display:none;pointer-events:none}
#sky131{display:none}
.topbar{position:relative;isolation:isolate}
#holidayStage{display:none;pointer-events:none;position:absolute;inset:0;z-index:-1;overflow:hidden;border-radius:inherit;align-items:center}
.festive13 #holidayStage{display:flex}
.festive13 .brand{background:#123d3c;box-shadow:0 0 10px 6px #123d3c;border-radius:6px}
.festive13 #adminBadge{background-image:linear-gradient(var(--surface-2),var(--surface-2))}
.festive13 #holidayStage{mask-image:linear-gradient(to right,transparent 230px,#000 270px)}
body.sky131.festive13:not(.ui-ez) #garland13{flex-basis:max(345px,32%)}
.sky131 #sky131{display:block;order:2;min-width:0;flex:1 1 0;width:0;height:100%}
body.sky131.festive13 #garland13{flex:0 0 45%;overflow:hidden}
.festive13 #garland13{display:block;position:relative;flex:1 1 0;min-width:0;height:32px;background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22126%22%20height%3D%2232%22%3E%3Cpath%20d%3D%22M0%203Q63%2030%20126%203%22%20stroke%3D%22%2371948b%22%20fill%3D%22none%22/%3E%3Cpath%20d%3D%22M10%207v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M35%2014v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M63%2016v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M91%2014v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3Cpath%20d%3D%22M116%207v5%22%20stroke%3D%22%23c8d6bb%22/%3E%3C/svg%3E") left top repeat-x}
/* Two five-bulb spans keep the alternating circuits aligned across seams. */
#garland13::before,#garland13::after{content:"";position:absolute;inset:0}
#garland13::before{background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22252%22%20height%3D%2232%22%3E%3Ccircle%20cx%3D%2210%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffb346%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2210%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffb346%22/%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%2222%22%20r%3D%228%22%20fill%3D%22%23ffe9a8%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2263%22%20cy%3D%2222%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffe9a8%22/%3E%3Ccircle%20cx%3D%22116%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffc361%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%22116%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffc361%22/%3E%3Cg%20transform%3D%22translate%28126%200%29%22%3E%3Ccircle%20cx%3D%2235%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%23ff7585%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2235%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ff7585%22/%3E%3Ccircle%20cx%3D%2291%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%236be8ca%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2291%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%236be8ca%22/%3E%3C/g%3E%3C/svg%3E") left top repeat-x}
#garland13::after{background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%22252%22%20height%3D%2232%22%3E%3Ccircle%20cx%3D%2235%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%23ff7585%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2235%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ff7585%22/%3E%3Ccircle%20cx%3D%2291%22%20cy%3D%2220%22%20r%3D%228%22%20fill%3D%22%236be8ca%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2291%22%20cy%3D%2220%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%236be8ca%22/%3E%3Cg%20transform%3D%22translate%28126%200%29%22%3E%3Ccircle%20cx%3D%2210%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffb346%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2210%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffb346%22/%3E%3Ccircle%20cx%3D%2263%22%20cy%3D%2222%22%20r%3D%228%22%20fill%3D%22%23ffe9a8%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%2263%22%20cy%3D%2222%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffe9a8%22/%3E%3Ccircle%20cx%3D%22116%22%20cy%3D%2213%22%20r%3D%228%22%20fill%3D%22%23ffc361%22%20opacity%3D%22.13%22/%3E%3Cellipse%20cx%3D%22116%22%20cy%3D%2213%22%20rx%3D%223%22%20ry%3D%224%22%20fill%3D%22%23ffc361%22/%3E%3C/g%3E%3C/svg%3E") left top repeat-x}
@keyframes bulbs13{0%,43%{opacity:1}50%,93%{opacity:.22}100%{opacity:1}}
@media(prefers-reduced-motion:no-preference){
 .festive13 #garland13::before,.festive13 #garland13::after{animation:bulbs13 1.6s ease-in-out infinite}
 .festive13 #garland13::after{animation-delay:-.8s}
}
@media(max-width:1050px){.festive13 .wTitle:after{display:none}}
</style>
</head>
<body>
<div class="app">
  <!-- Top Bar -->

  <header class="topbar">
    <div class="brand">
      <div class="brand-mark">
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 15h4"/><circle cx="16.5" cy="12" r="2"/>
        </svg>
      </div>
      <div>
        <div class="brand-title">SSD Gentle Refresh <span id="verLabel" style="color:var(--accent);font-weight:600;font-size:12.5px;">v14.0</span></div>
        <div id="brandSub" class="brand-sub" data-i18n="brandSub">Auditováno GPT-6.3 Astra</div>
      </div>
    </div>
    <div id="holidayStage" aria-hidden="true"><canvas id="sky131"></canvas><div id="garland13"></div></div><div class="top-actions">
<button class="btn btn-sm" id="resetDefaults" onclick="resetDefaults()" data-i18n="resetLabel">Výchozí</button>
<button class="btn btn-sm" id="updateNow11" onclick="updateNow11()">Aktualizace</button>
<button class="btn btn-sm" id="labBtn" onclick="labOpen()" style="color:var(--accent)">SSD Lab</button>
      <span id="adminBadge" class="badge"><span class="dot"></span><span id="adminBadgeText" data-i18n="checkingRights">Kontroluji práva...</span></span>
      <span id="privBadge" class="badge" style="display:none;"></span>
      <div class="lang-switch ui-mode-switch" role="group" aria-label="Mode">
        <button id="modeEz" class="lang-btn" onclick="setUiMode('ez')" data-i18n="modeEz" data-i18n-title="modeEzTitle" title="Jednoduchý režim">EZ</button>
        <button id="modeAdv" class="lang-btn active" onclick="setUiMode('advanced')" data-i18n="modeAdv" data-i18n-title="modeAdvTitle" title="Pokročilý režim">Pro</button>
      </div>
      <div class="lang-switch" role="group" aria-label="Language">
        <button id="langCs" class="lang-btn active" onclick="setLanguage('cs')" title="Čeština">CS</button>
        <button id="langEn" class="lang-btn" onclick="setLanguage('en')" title="English">EN</button>
      </div>
      <button type="button" class="btn btn-icon" id="holiday13" aria-pressed="false" onclick="holiday13Toggle()"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 2L5 10H8L3 16H7L2 20H22L17 16H21L16 10H19Z M12 20V23"/></svg></button>
      <button id="btnTray" type="button" class="btn btn-icon" data-i18n-title="trayTitle" aria-label="Skrýt do oznamovací oblasti" onclick="hideTray14()"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v11m-5-5 5 5 5-5M4 14v5a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"/></svg></button>
      <button id="btnTheme"   class="btn btn-icon" data-i18n-title="themeTitle" title="Přepnout světlý / tmavý motiv" onclick="toggleTheme()"></button>
      <button id="btnDiag" class="btn btn-sm" data-i18n="btnDiag" data-i18n-title="btnDiagTitle" title="Diagnostika disků" onclick="openDiagnostics()">Diag</button>
      <button id="btnRefreshDrives" class="btn btn-sm" data-i18n="btnDrives" data-i18n-title="btnDrivesTitle" title="Obnovit teplotu a kapacitu disků" onclick="refreshDrives()">↻ Disky</button>
    </div>
  </header>

  <!-- Live NVMe Drive Cards -->
  <section id="drivesStrip" class="drives-strip"></section>

  <!-- Main Workspace -->
  <section id="guide13"></section>
  <div class="workspace">
    <!-- Left Sidebar: Controls -->
    <aside class="panel">
      <div class="sidebar-scroll">
        <div>
          <div class="sec-title"><span data-i18n="secTarget">Cílový disk / složka</span></div>
          <div class="row-inline">
            <select id="ezDrive" class="select ez-only" aria-label="Disk" onchange="if(this.value)selectDrive(this.value)"></select>
            <input id="targetInput" class="input input-mono" value="C:\" data-i18n-placeholder="targetPlaceholder" placeholder="C:\ nebo cesta ke složce"
              data-i18n-hint="hintTarget" data-hint="">
            <button id="btnBrowse" class="btn btn-sm" onclick="browseFolder()" data-i18n="btnBrowse" data-i18n-hint="hintBrowse" data-hint="">Vybrat</button>
          </div>
        <div id="gameBar" style="min-width:0;margin-top:5px">
          <div class="row-inline">
            <button type="button" class="btn btn-sm" id="gameEdit" onclick="openGames()">Herní režim…</button>
            <label style="display:flex;align-items:center;gap:4px;cursor:pointer;font-size:12px"><input type="checkbox" id="gameOnly" onchange="toggleArchives(this.checked)"><span id="gameOnlyLabel">Jen archivy</span></label>
            <button type="button" class="btn btn-sm" id="gameOff" onclick="clearGames()">×</button>
          </div>
          <div id="gameInfo" aria-live="polite" style="font-size:11px;color:var(--accent);overflow-wrap:anywhere"></div>
        </div>
        </div>

        <div>
          <div class="sec-title"><span data-i18n="secMode">Režim běhu</span></div>
          <div class="segmented">
            <button id="segDry" class="seg-btn active" onclick="setMode(false)" data-i18n="segDry" data-i18n-hint="hintSegDry" data-hint="">Scan (čtení)</button>
            <button id="segApply" class="seg-btn apply" onclick="setMode(true)" data-i18n="segApply" data-i18n-hint="hintSegApply" data-hint="">Refresh (obnova)</button>
          </div>
          <button type="button" class="btn btn-sm adv-only" style="width:100%;margin-top:5px;color:var(--accent)" id="scanAllFiles" onclick="scanAllAvailable()">Scan všech souborů</button>
          <div id="queueCard"  class="queue-card" data-i18n-hint="hintQueueCard" data-hint="">
            <label class="queue-main">
              <input id="chkUseDryQueue" type="checkbox" onchange="onQueueToggle()">
              <div class="queue-info">
                <div id="queueTitle" class="queue-title">Jen ze Scanu: 0 soub.</div>
                <div id="queueSub" class="queue-sub"></div>
              </div>
            </label>
            <button id="btnClearQueue" class="queue-clear" data-i18n-title="btnClearQueueTitle" title="Vyčistit frontu Scanu" onclick="clearDryQueue()">×</button>
          </div>
        </div>

        <div>
          <div class="sec-title adv-only"><span data-i18n="secPresets">Rychlé profily</span><button id="btnSaveProfile" class="mini-link adv-only" onclick="saveCurrentProfile()" data-i18n="btnSaveProf" data-i18n-hint="hintSaveProf" data-hint="">+ Uložit</button></div>
          <div class="preset-grid adv-only">
            <button class="preset-chip" id="preG5" onclick="applyPreset(3500,8,'replace',false,false,null,null)" data-i18n-hint="hintPreG5" data-hint="">Gen5</button>
            <button class="preset-chip" id="preG4" onclick="applyPreset(2500,8,'replace',false,false,null,null)" data-i18n-hint="hintPreG4" data-hint="">Gen4</button>
            <button class="preset-chip" id="preG3" onclick="applyPreset(1500,8,'replace',false,false,null,null)" data-i18n-hint="hintPreG3" data-hint="">Gen3</button>
            <button class="preset-chip" id="preSata" onclick="applyPreset(250,4,'replace',false,false,null,null)" data-i18n-hint="hintPreSata" data-hint="">SATA</button>
            <button class="preset-chip" id="preOS" onclick="applyPreset(1000,4,'safe',true,false,'C:\\',true)" data-i18n-hint="hintPreOS" data-hint="">OS C:</button>
            <button class="preset-chip" id="preFull" onclick="applyPreset(1000,0,'move',true,true,'C:\\',true)" data-i18n-hint="hintPreFull" data-hint="">Full C:</button>
          </div>
          <div id="customProfBar" class="prof-bar adv-only" style="display:none;">
            <select id="customProfSelect" class="select" onchange="loadSelectedCustomProfile()"></select>
            <button id="btnDelProfile" class="prof-mini-btn" data-i18n-title="btnDelProfTitle" title="Smazat vybraný vlastní profil" onclick="deleteSelectedCustomProfile()">×</button>
          </div>
        </div>

        <div class="adv-only">
          <div class="sec-title"><span data-i18n="secMethod">Metoda obnovy</span></div>
          <select id="methodSelect" class="select" data-i18n-hint="hintMethod" data-hint="">
            <option value="replace" data-i18n="optReplace">v1 Bezpečný přepis (kopie + SHA-256 — hry/data)</option>
            <option value="hybrid" data-i18n="optHybrid">v2 Systémový hybrid (Windows/WinSxS + v1 pro data)</option>
            <option value="move" data-i18n="optMove">v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše)</option>
            <option value="safe" data-i18n="optSafe">v4 System Safe (pro C:\ — jen Move + přísné ochrany)</option>
          </select>
<div class="method-choices"><button class="btn" type="button" data-method-choice="replace" onclick="chooseMethod('replace')" aria-pressed="false">v1</button><button class="btn" type="button" data-method-choice="hybrid" onclick="chooseMethod('hybrid')" aria-pressed="false">v2</button><button class="btn" type="button" data-method-choice="move" onclick="chooseMethod('move')" aria-pressed="false">v3</button><button class="btn" type="button" data-method-choice="safe" onclick="chooseMethod('safe')" aria-pressed="false">v4</button></div><div id="methodNotice"></div>
        </div>

        <div class="num-grid">
          <div class="field">
            <label><span data-i18n="lblThresh">Práh avg (MB/s)</span> <span style="display:inline-flex;gap:5px;align-items:center;"><span id="p5Preview" class="p5-hint">P5: 600</span><button id="btnProbeThresh" class="mini-link" onclick="auto131()" data-i18n-hint="hintProbe" data-hint="">Auto</button></span></label>
            <input id="thresholdInput" class="input input-mono" value="1000" oninput="updateP5();scheduleSaveConfig()" data-i18n-hint="hintThresh" data-hint="">
          </div>
          <div class="field adv-only">
            <label data-i18n="lblMinSize">Min. velikost (MiB)</label>
            <input id="minSizeInput" class="input input-mono" value="4" data-i18n-hint="hintMinSize" data-hint="">
          </div>
          <div class="field adv-only">
            <label data-i18n="lblTbw">TBW limit (GiB)</label>
            <input id="maxWriteInput" class="input input-mono" value="120" data-i18n-hint="hintTbw" data-hint="">
          </div>
          <div class="field adv-only">
            <label data-i18n="lblBlock">Blok (1–256 MiB)</label>
            <input id="blockMbInput" class="input input-mono" value="16" data-i18n-hint="hintBlock" data-hint="">
          </div>
        </div>

        <button class="btn ez-only" id="quick12" onclick="quickOpen()">Quick Scan</button>
        <div class="adv-only" id="scope12" style="font-size:11px;color:var(--accent);overflow-wrap:anywhere"></div>
        <div id="ezMethod"  class="ez-only" aria-live="polite"></div>












        <div class="adv-only">
          <div class="sec-title"><span data-i18n="secWhat">Co a jak obnovovat</span></div>
          <div class="toggles">
            <label class="toggle-row" data-i18n-hint="hintSystem" data-hint="">
              <div><div class="toggle-text" data-i18n="togSystem">Systémové složky (Windows, WinSxS)</div></div>
              <span class="switch"><input id="chkSystem" type="checkbox" checked><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintFull" data-hint="">
              <div><div class="toggle-text" data-i18n="togFull">Full Refresh (bez měření rychlosti)</div></div>
              <span class="switch"><input id="chkFull" type="checkbox"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintVerifySha" data-hint="">
              <div><div class="toggle-text" data-i18n="togVerifySha">Ověřovat SHA-256 i u NTFS Move</div></div>
              <span class="switch"><input id="chkVerifySha" type="checkbox" checked><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintAvgOnly" data-hint="">
              <div><div class="toggle-text" data-i18n="togAvgOnly">Jen průměr (avg), ignorovat P5</div></div>
              <span class="switch"><input id="chkAvgOnly" type="checkbox" onchange="updateP5();scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintAutoTrim" data-hint="">
              <div><div class="toggle-text" data-i18n="togAutoTrim">Auto-TRIM po dokončení Refresh</div></div>
              <span class="switch"><input id="chkAutoTrim" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
          </div>
        </div>

        <div class="adv-only">
          <div class="sec-title"><span data-i18n="secFilters">Filtry a ochrana TBW</span></div>
          <div class="toggles">

            <label class="toggle-row" data-i18n-hint="hintMapping">
              <span class="toggle-text" data-i18n="togMapping"></span>
              <span class="switch"><input id="chkMapping" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintContiguous">
              <span class="toggle-text" data-i18n="togContiguous"></span>
              <span class="switch"><input id="chkContiguous" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintRetryLocked">
          <span class="toggle-text" data-i18n="togRetryLocked"></span>
          <span class="switch"><input id="chkRetryLocked" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
        </label>
        <label class="toggle-row" data-i18n-hint="hintFallback">
              <span class="toggle-text" data-i18n="togFallback"></span>
              <span class="switch"><input id="chkFallback" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintExclude">
              <span class="toggle-text" data-i18n="togExclude"></span>
              <span class="switch"><input id="chkExclude" type="checkbox" onchange="selectAllGroups(this.checked);scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <details id="groupDetails">
              <summary><span data-i18n="groupTitle"></span> <b id="groupCount"></b></summary>
              <div class="toggles">              <label class="toggle-row"><span class="toggle-text" data-i18n="group_db"></span>
                <span class="switch"><input type="checkbox" data-exclusion="db" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_vhd"></span>
                <span class="switch"><input type="checkbox" data-exclusion="vhd" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_vm"></span>
                <span class="switch"><input type="checkbox" data-exclusion="vm" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_mail"></span>
                <span class="switch"><input type="checkbox" data-exclusion="mail" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_browser"></span>
                <span class="switch"><input type="checkbox" data-exclusion="browser" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_registry"></span>
                <span class="switch"><input type="checkbox" data-exclusion="registry" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label>
              <label class="toggle-row"><span class="toggle-text" data-i18n="group_updates"></span>
                <span class="switch"><input type="checkbox" data-exclusion="updates" onchange="syncGroupCount();scheduleSaveConfig()"><span class="slider"></span></span>
              </label></div>
              <p class="toggle-sub" data-i18n="groupNote"></p>
            </details>
            <label class="toggle-row" data-i18n-hint="hintSmart">
              <span class="toggle-text" data-i18n="togSmart"></span>
              <span class="switch"><input id="chkSmart" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintJitter" data-hint="">
              <div><div class="toggle-text" data-i18n="togJitter">Filtr falešných propadů (Anti-jitter)</div></div>
              <span class="switch"><input id="chkJitter" type="checkbox" checked onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <div class="toggle-row" data-i18n-hint="hintThermal" data-hint="">
              <div style="display:flex;align-items:center;gap:6px;flex:1;min-width:0;"><label class="toggle-text" for="chkThermal" data-i18n="togThermal" style="cursor:pointer;">Tepelná pojistka</label><input id="thermalMaxInput" class="inline-temp" value="70" data-i18n-title="thermalInputTitle" title="Strop teploty °C (45–95)" onchange="scheduleSaveConfig()"><label for="chkThermal" style="flex:1;font-size:10px;color:var(--text-dim);cursor:pointer;">°C</label></div>
              <label class="switch" for="chkThermal" style="cursor:pointer;"><input id="chkThermal" type="checkbox" checked onchange="scheduleSaveConfig()"><span class="slider"></span></label>
            </div>
            <label class="toggle-row" data-i18n-hint="hintOneDrive" data-hint="">
              <div><div class="toggle-text" data-i18n="togOneDrive">Přeskočit celé OneDrive</div></div>
              <span class="switch"><input id="chkOneDrive" type="checkbox" checked onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
            <label class="toggle-row" data-i18n-hint="hintIgnoreLog" data-hint="">
              <div><div class="toggle-text" data-i18n="togIgnoreLog">Ignorovat historii (.jsonl)</div></div>
              <span class="switch"><input id="chkIgnoreLog" type="checkbox" onchange="scheduleSaveConfig()"><span class="slider"></span></span>
            </label>
          </div>
        </div>

        <div id="hintBox" class="hint-box"></div>
      </div>

      <div class="sidebar-footer">
        <div class="action-main">
          <button id="btnStart" class="btn btn-primary" onclick="onStartClick()">▶ Spustit</button>
          <button id="btnPause" class="btn" disabled onclick="togglePause()">⏸ Pauza</button>
          <button id="btnStop" class="btn btn-danger" disabled onclick="stopJob()" data-i18n="btnStop">■ Stop</button>
        </div>
        <div class="action-sec">
          <button id="btnTrim" class="btn btn-accent btn-sm" onclick="runTrim()">TRIM (defrag /L)</button>
          <button id="btnOpenFolder" class="btn btn-sm" onclick="openAppFolder()" data-i18n="btnFolder" data-i18n-title="btnFolderTitle" title="Otevřít složku aplikace a logu">📂 Složka</button>
        </div>
      </div>
    </aside>

    <!-- Right Content -->
    <main class="right-col">
      <!-- KPI + Progress -->
      <section class="panel kpi-panel">
        <div class="kpi-grid">
          <div class="kpi acc">
            <div class="kpi-lbl" data-i18n="kpiScanned">Proskenováno</div>
            <div id="kpiScanned" class="kpi-val">0</div>
            <div id="kpiScannedBytes" class="kpi-sub">0.00 GiB</div>
          </div>
          <div class="kpi cold">
            <div class="kpi-lbl" data-i18n="kpiCold">Cílové / studené</div>
            <div id="kpiCold" class="kpi-val">0</div>
            <div id="kpiColdBytes" class="kpi-sub">0.00 GiB</div>
          </div>
          <div class="kpi ok">
            <div class="kpi-lbl" data-i18n="kpiRefreshed">Obnoveno</div>
            <div id="kpiRefreshed" class="kpi-val">0</div>
            <div id="kpiRefreshedSub" class="kpi-sub">0.00 GiB · Move 0</div>
          </div>
          <div class="kpi">
            <div class="kpi-lbl" data-i18n="kpiJitter">Jitter ušetřeno</div>
            <div id="kpiJitter" class="kpi-val">0</div>
            <div id="kpiJitterBytes" class="kpi-sub">0.00 GiB</div>
          </div>
          <div class="kpi">
            <div class="kpi-lbl" data-i18n="kpiSkipped">Nepřesun. / přeskoč.</div>
            <div id="kpiSkipped" class="kpi-val">0</div>
            <div id="kpiSkippedSub" class="kpi-sub">TBW 0 · Cloud 0</div>
          </div>
          <div id="kpiErrCard" class="kpi">
            <div class="kpi-lbl" data-i18n="kpiErrors">Chyby</div>
            <div id="kpiErrors" class="kpi-val">0</div>
            <div id="kpiErrSub" class="kpi-sub">SHA ok</div>
          </div>
        </div>

        <div class="status-bar">
          <span id="statusMsg" class="status-msg">Připraveno.</span>
          <span id="statusFile" class="status-file"></span>
        </div>
        <div id="progMeta" class="prog-meta">
          <span id="progLeft">Připraveno ke spuštění</span>
          <span id="progRight"></span>
        </div>
        <div id="progTrack" class="prog-track"><div id="progBar" class="prog-bar"></div></div>
        <div id="tbwTrack" class="tbw-track"><div id="tbwBar" class="tbw-bar"></div></div>
      </section>

      <!-- Tabs Panel -->
      <section class="panel" style="flex:1;">
        <div class="tab-header">
          <div class="tabs">
            <button class="tab-btn active" data-tab="graph" onclick="switchTab('graph')" data-i18n="tabGraph">📈 Graf měření</button>
            <button id="tabBtnHeatmap" class="tab-btn" data-tab="heatmap" onclick="switchTab('heatmap')" data-i18n="tabHeatmap">🗺 Heatmapa</button>
            <button id="tabBtnQueue" class="tab-btn" data-tab="queue" onclick="switchTab('queue')">🗂 Fronta (0)</button>
            <button class="tab-btn" data-tab="console" onclick="switchTab('console')" data-i18n="tabConsole">📋 Výstup operací</button>
            <button class="tab-btn" data-tab="history" onclick="switchTab('history')" data-i18n="tabHistory">🕒 Historie (.jsonl)</button>
            <button class="tab-btn" data-tab="help" onclick="switchTab('help')" data-i18n="tabHelp">? Nápověda</button>
          </div>
          <div id="tabRightInfo" style="font-size:11px;color:var(--text-dim);font-family:var(--font-mono);"></div>
        </div>

        <!-- TAB: GRAPH -->
        <div id="tab-graph" class="tab-body active">
          <div class="graph-toolbar">
            <div class="graph-controls">
              <label class="chk-pill"><input type="radio" name="xAxis" value="gib" checked onchange="drawGraph()"> <span data-i18n="gAxisGib">Osa X: GiB</span></label>
              <label class="chk-pill"><input type="radio" name="xAxis" value="idx" onchange="drawGraph()"> <span data-i18n="gAxisIdx">Pořadí (#)</span></label>
              <span style="width:1px;height:14px;background:var(--border-strong);"></span>
              <label class="chk-pill"><input id="gAvg" type="checkbox" checked onchange="drawGraph()"> Avg</label>
              <label class="chk-pill"><input id="gP5" type="checkbox" checked onchange="drawGraph()"> P5</label>
              <label class="chk-pill"><input id="gAfter" type="checkbox" checked onchange="drawGraph()"> <span data-i18n="gAfter">Po obnově</span></label>
              <label class="chk-pill"><input id="gThresh" type="checkbox" checked onchange="drawGraph()"> <span data-i18n="gThresh">Prahy</span></label>
              <label class="chk-pill"><input id="gOnlyCold" type="checkbox" onchange="drawGraph()"> <span data-i18n="gOnlyCold">Jen studené/obnovené/chyby</span></label>
            </div>
            <div class="row-inline">
              <button id="btnResetZoom" class="btn btn-sm" style="display:none;" onclick="resetGraphZoom()" data-i18n="btnResetZoom">Reset zoom</button>
              <button id="btnCompareCsv" class="btn btn-sm" onclick="loadCompareCsv()" data-i18n="btnCompareCsv" data-i18n-title="btnCompareCsvTitle" title="Načte CSV z předchozího Scanu a vykreslí ho jako baseline">Porovnat CSV</button>
              <button id="btnClearCompare" class="btn btn-sm" style="display:none;" data-i18n-title="btnClearCompareTitle" title="Skrýt porovnání CSV" onclick="clearCompareCsv()">×</button>
              <button class="btn btn-sm" onclick="exportCsv()" data-i18n="btnExportCsv">Export CSV</button>
              <button class="btn btn-sm" onclick="exportPng()" data-i18n="btnSavePng">Uložit PNG</button>
            </div>
          </div>
          <div id="graphSummary" class="summary-line"></div>
          <div id="compareSummary" class="compare-line"></div>
          <div class="canvas-wrap">
            <canvas id="speedCanvas"></canvas>
            <div id="chartTip" class="chart-tip"></div>
          </div>
        </div>

        <!-- TAB: HEATMAP (moved from SSD Lab) -->
        <div id="tab-heatmap" class="tab-body">
          <div id="hmBody" class="hm-body"></div>
          <div id="hmNote" class="hm-note" role="status"></div>
        </div>

        <!-- TAB: QUEUE -->
        <div id="tab-queue" class="tab-body">
          <div class="hist-toolbar" style="flex-wrap:wrap;">
            <div class="row-inline" style="flex:1;min-width:200px;max-width:340px;">
              <input id="queueSearch" class="input" data-i18n-placeholder="queueSearchPh" placeholder="Filtrovat frontu podle cesty..." oninput="renderQueueTable()">
            </div>
            <div class="row-inline" style="flex-wrap:wrap;">
              <select id="queueSortSelect" class="select" style="width:auto;padding:4px 8px;font-size:11.5px;" onchange="onQueueSortChange()">
                <option value="avg_asc" data-i18n="qSortAvg">Řadit: Nejpomalejší avg</option>
                <option value="p5_asc" data-i18n="qSortP5">Řadit: Nejpomalejší P5</option>
                <option value="size_desc" data-i18n="qSortSizeDesc">Řadit: Největší</option>
                <option value="size_asc" data-i18n="qSortSizeAsc">Řadit: Nejmenší</option>
                <option value="path_asc" data-i18n="qSortPath">Řadit: Cesta A–Z</option>
              </select>
              <button id="btnQAll" class="btn btn-sm" onclick="queueSelectAll(true)" data-i18n="qBtnAll">Vše</button>
              <button id="btnQNone" class="btn btn-sm" onclick="queueSelectAll(false)" data-i18n="qBtnNone">Nic</button>
              <button id="btnQInv" class="btn btn-sm" onclick="queueInvertSelection()" data-i18n="qBtnInvert">Invertovat</button>
              <button id="btnQRem" class="btn btn-sm btn-danger" onclick="queueRemoveUnchecked()" data-i18n="qBtnRemoveUnchecked">Odstranit nezaškrtl.</button>
            </div>
          </div>
          <div id="queueMetaLine" class="summary-line"></div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th style="width:34px;">✓</th>
                  <th>Avg</th>
                  <th>P5</th>
                  <th data-i18n="qColTrigger">Spouštěč</th>
                  <th data-i18n="qColSize">Velikost</th>
                  <th data-i18n="qColPath">Cesta (klik = Průzkumník)</th>
                </tr>
              </thead>
              <tbody id="queueBody"></tbody>
            </table>
          </div>
        </div>

        <!-- TAB: CONSOLE -->
        <div id="tab-console" class="tab-body">
          <div class="ez-only" id="ezStats"></div>
          <div class="console-toolbar">
            <div class="filter-pills">
              <button class="pill active" data-filter="all" onclick="setLogFilter('all')" data-i18n="logAll">Vše</button>
              <button class="pill" data-filter="ok" onclick="setLogFilter('ok')" data-i18n="logOk">Obnoveno</button>
              <button class="pill" data-filter="warn" onclick="setLogFilter('warn')" data-i18n="logWarn">Varování</button>
              <button class="pill" data-filter="err" onclick="setLogFilter('err')" data-i18n="logErr">Chyby</button>
            </div>
            <div class="row-inline">
              <label class="chk-pill" style="font-size:11px;"><input id="chkAutoScroll" type="checkbox" checked> Auto-scroll</label>
              <button class="btn btn-sm" onclick="copyConsole()" data-i18n="btnCopy">Kopírovat</button>
              <button class="btn btn-sm" onclick="clearConsole()" data-i18n="btnClear">Vyčistit</button>
            </div>
          </div>
          <div id="consoleBox" class="console-box"></div>
        </div>

        <!-- TAB: HISTORY -->
        <div id="tab-history" class="tab-body">
          <div class="hist-toolbar">
            <div class="row-inline" style="flex:1;max-width:440px;">
              <input id="histSearch" class="input" data-i18n-placeholder="histSearchPh" placeholder="Filtrovat podle cesty nebo stavu..." oninput="renderHistory()">
            </div>
            <div class="row-inline">
              <span id="histCount" style="font-size:11px;color:var(--text-dim);font-family:var(--font-mono);"></span>
              <button class="btn btn-sm" onclick="loadHistory()" data-i18n="btnHistRefresh">↻ Obnovit</button>
              <button id="btnDelHistory" class="btn btn-sm" onclick="confirmDeleteHistory()" data-i18n="btnHistDelete">Archivovat .jsonl</button>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th data-i18n="hColTime">Čas</th>
                  <th data-i18n="hColStatus">Stav</th>
                  <th>Engine</th>
                  <th data-i18n="hColSize">Velikost</th>
                  <th data-i18n="hColSpeed">Před → Po</th>
                  <th>SHA-256</th>
                  <th data-i18n="hColPath">Cesta</th>
                </tr>
              </thead>
              <tbody id="histBody"></tbody>
            </table>
          </div>
        </div>

        <!-- TAB: HELP -->
        <div id="tab-help" class="tab-body">
          <div id="helpContent" class="help-scroll"></div>
        </div>
      </section>
    </main>
  </div>
</div>

<style>
#lab20{width:min(1060px,95vw);height:86vh;margin:auto;border:1px solid var(--border);border-radius:16px;background:var(--surface,var(--bg));color:var(--text);padding:20px;box-shadow:0 12px 64px #0005;font-size:13px;line-height:1.55}
#lab20::backdrop{background:#0714259c}
#lab20[open]{display:flex;flex-direction:column;gap:14px}
#lab20 nav,.xline{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
#lab20 button{cursor:pointer}
.preset-chip.picked12{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent);color:var(--accent)}
.preset-chip.picked12::before{content:'✓ '}
#lab20 nav{max-height:22vh;overflow:auto}
#lab20 nav .chosen{color:var(--accent);border-color:currentColor}
#xbody{overflow:auto;flex:1;padding-right:6px;overflow-wrap:anywhere}
#lab20 pre,#xnote{white-space:pre-wrap;overflow-wrap:anywhere;max-height:24vh;overflow:auto}
#lab20 pre{padding:10px;background:var(--bg)}
#lab20 table{width:100%;font-size:12px;border-collapse:collapse;table-layout:auto;margin:10px 0}
#lab20 td,#lab20 th{text-align:left;padding:7px;border-bottom:1px solid var(--border);white-space:normal;max-width:380px;overflow-wrap:anywhere}
#lab20 h3{margin:16px 0 6px;color:var(--accent)}
#lab20 .input{width:auto;max-width:100%;color:inherit;background:var(--bg)}
#lab20 textarea.input{width:100%;height:64px}
#xfields{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:9px}
#xfields label{border:1px solid var(--border);border-radius:9px;padding:10px;display:block;cursor:pointer}
#xfields input{vertical-align:middle;accent-color:var(--accent);margin-right:7px}
#xfields small{display:block;opacity:.82;font-size:12px;margin:4px 0 0 20px}
.hm-body{flex:1;min-height:0;overflow:auto;padding:10px 12px;font-size:12.5px;line-height:1.5;overflow-wrap:anywhere}
.hm-body .xline{margin-bottom:8px}
.hm-body .input{width:auto;max-width:100%;color:inherit;background:var(--input-bg)}
.hm-body #xquery{width:240px;min-width:140px}
.hm-body .hm-legend{font-size:11.5px;color:var(--text-muted);margin:6px 0}
.hm-body .hm-status{font-size:11.5px;color:var(--text-muted);margin:2px 0 8px;font-family:var(--font-mono)}
.hm-body table{width:100%;font-size:12px;border-collapse:collapse;table-layout:auto;margin:8px 0}
.hm-body td,.hm-body th{text-align:left;padding:6px 7px;border-bottom:1px solid var(--border);white-space:normal;max-width:420px;overflow-wrap:anywhere}
.hm-body th{position:sticky;top:-10px;background:var(--surface-2);color:var(--text-muted);font-size:11px;font-weight:600;z-index:2}
.hm-body .xlink,#lab20 .xlink{border:none;background:none;text-align:left;color:var(--accent);word-break:break-all;font:inherit;cursor:pointer;padding:0}
.hm-body .xlink:hover,#lab20 .xlink:hover{text-decoration:underline}
.hm-note{padding:6px 12px;border-top:1px solid var(--border);background:var(--surface-2);color:var(--accent);font-size:11.5px;font-family:var(--font-mono);white-space:pre-wrap;overflow-wrap:anywhere;max-height:12vh;overflow:auto}
.hm-note:empty{display:none}
.hm-empty{padding:24px 12px;color:var(--text-dim);text-align:center;font-size:12.5px}
.hm-legend-dots{display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;margin-left:8px}
.hm-dot{display:inline-flex;align-items:center;gap:4px}
.hm-dot i{display:inline-block;width:10px;height:10px;border-radius:2px}
#xgrid{display:grid;grid-template-columns:repeat(32,1fr);gap:2px;margin:8px 0 10px}
#xgrid button{height:10px;border:none;border-radius:2px;cursor:pointer}
#xgrid button:disabled{cursor:default}
#xgrid button:enabled:hover{outline:2px solid var(--text)}
#xtrend{margin-bottom:6px}
#xnote{color:var(--accent)}
.upOpt{display:flex;align-items:center;gap:8px;margin:9px 0;font-size:13px}
.upOpt input{accent-color:var(--accent)}
#stable111{border-top:1px solid var(--border);margin-top:16px}
#releaseResult:not(:empty){border:1px solid var(--accent);border-radius:10px;padding:12px;margin:2px 2px 16px}
#lab20 #releaseResult h3{margin:0 0 6px}
#releaseResult summary{cursor:pointer;color:var(--accent);padding:7px 0}
#releaseResult button{margin:6px 6px 2px 0}
#setup111::backdrop{background:#071425ad}
#setup111 .xline{margin-top:16px}
#setup111 p,#upHint111,#setupMsg{margin:9px 0;color:var(--text-muted)}
/* Pro sidebar */
#methodSelect,.pro-hidden{display:none!important}
body:not(.ui-ez) .workspace{grid-template-columns:clamp(314px,26vw,366px) minmax(0,1fr)}
body:not(.ui-ez) .sidebar-scroll{padding:10px 12px;gap:7px;overflow-x:hidden}
body:not(.ui-ez) .sec-title{font-size:10.5px;margin-bottom:4px}
body:not(.ui-ez) .toggle-row{background:transparent;padding:5px 2px}
body:not(.ui-ez) .toggle-text,.fold11 summary{font-size:12px}
body:not(.ui-ez) .toggle-row:hover{background:var(--surface-2)}
body:not(.ui-ez) .top-actions{flex-wrap:wrap;gap:5px}
body:not(.ui-ez) .method-choices button{text-transform:uppercase;padding:6px}
#methodCard{border-left:3px solid var(--accent);padding:7px 10px;background:var(--surface-2);border-radius:5px;font-size:12px;line-height:1.45}
#methodCard .mini-link{float:right;font-size:11px;margin-left:6px}
#methodNotice,#methodDesc,#profile11{font-size:11px;color:var(--text-muted);line-height:1.45}
#profile11:not(:empty){margin-top:4px;color:var(--accent)}
.fold11{border-top:1px solid var(--border)}
.fold11>summary{cursor:pointer;font-weight:600;padding:7px 0 2px}
.fold11[open]>summary{color:var(--accent);padding-bottom:8px}
.fold11 output{float:right;color:var(--text-muted);font:11px var(--font-mono)}
.lock11 .toggle-text:after{content:" 🔒";font-size:10px}

.num-grid{align-items:end;grid-template-columns:repeat(2,minmax(0,1fr))}
.num-grid label{flex-wrap:wrap;gap:2px;align-items:center}
#foldrefresh.warn11>summary{color:var(--amber)}
body.writing11:not(.ui-ez) #btnStart{background:#ffb454;color:#291805;border-color:transparent}
body.writing11 #methodCard{border-left-color:var(--amber)}
@media(max-width:1180px){.top-actions .btn-sm{padding-inline:6px}.top-actions{min-width:0}}
</style>
<dialog id="review6" style="max-height:85vh;overflow:auto;color:var(--text);background:var(--surface);margin:auto;width:min(640px,92vw);border:1px solid var(--border);padding:24px;border-radius:16px;line-height:1.75"></dialog><dialog id="lab20" aria-label="SSD Lab"><div class="xline"><strong style="font-size:20px">SSD Lab</strong><span id="xstate" style="flex:1"></span><button class="btn" onclick="$('lab20').close()" aria-label="Close">✕</button></div><nav id="xnav"></nav><div id="xbody"></div><div id="xnote" role="status"></div><div id="xfoot" class="xline"></div></dialog>
<!-- Confirm Modal -->
<div id="modalBg" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="modalTitle" aria-describedby="modalBody">
  <div class="modal">
    <h2 id="modalTitle">Potvrzení</h2>
    <div id="modalBody" class="modal-body"></div>
    <input id="modalInput" class="input" style="display:none;margin-bottom:14px;" placeholder="">
    <div class="modal-actions">
      <button id="modalCancelBtn" class="btn" onclick="closeModal(false)" data-i18n="modalCancel">Zrušit</button>
      <button id="modalConfirmBtn" class="btn btn-primary" onclick="closeModal(true)">Pokračovat</button>
    </div>
  </div>
</div>

<div id="driveTip" class="drive-tip" aria-hidden="true"></div>
<div id="toast" class="toast"></div>

<script>
const I18N = {
  cs: {
    brandSub: "Auditováno GPT-6.3 Astra",
    checkingRights: "Kontroluji práva...",
    admin: "Správce",
    stdUser: "Standardní uživatel",
    noShort: "NE",
    themeTitle: "Přepnout světlý / tmavý motiv",
    trayTitle: "Skrýt do oznamovací oblasti Windows · úloha poběží dál",
    btnDiag: "Diag",
    btnDiagTitle: "Read-only diagnostika všech disků a SMART sond (kopírovatelný report)",
    diagTitle: "Diagnostika disků (read-only)",
    diagCopy: "Kopírovat report",
    diagLoading: "Spouštím čtecí diagnostiku...",
    diagErr: "Diagnostika selhala.",
    btnDrives: "↻ Disky",
    btnDrivesTitle: "Obnovit teplotu a kapacitu disků",
    secTarget: "Cílový disk / složka",
    targetPlaceholder: "C:\\ nebo cesta ke složce",
    hintTarget: "Vyber celý lokální oddíl (např. C:\\) nebo konkrétní složku. Kliknutím na kartu disku nahoře se cesta vyplní automaticky.",
    btnBrowse: "Vybrat",
    hintBrowse: "Otevře výběr konkrétní složky pro cílený sken nebo obnovu.",
    secMode: "Režim běhu",
    segDry: "Scan (čtení)",
    hintSegDry: "Scan: Bezpečná analýza bez jediného zápisu. Změří čtení mimo RAM cache Windows, vykreslí graf a uloží studené soubory do fronty pro Refresh.",
    segApply: "Refresh (obnova)",
    hintSegApply: "Refresh: Reálná obnova zpomalených souborů do čerstvých buněk NAND (vyžaduje potvrzení). Při aktivní frontě přeskočí druhý sken.",
    hintQueueCard: "Použije jen studené soubory uložené z posledního chytrého Scanu bez opakovaného skenu disku. Nedokončené nebo TBW limitem zastavené položky zůstanou ve frontě.",
    btnClearQueueTitle: "Vyčistit frontu Scanu",
    secPresets: "Rychlé profily",
    btnSaveProf: "+ Uložit",
    hintSaveProf: "Uloží aktuální nastavení jako vlastní pojmenovaný profil do ssd_gentle_refresh_config.json.",
    hintPreG5: "Gen5 datové/herní SSD (např. Crucial T700): práh 3500 MB/s, min. 8 MiB, metoda v1.",
    hintPreG4: "Gen4 / HMB datové SSD (např. Lexar NM790, KC3000): práh 2500 MB/s, min. 8 MiB, metoda v1.",
    hintPreG3: "Gen3 NVMe SSD: práh 1500 MB/s, min. 8 MiB, metoda v1.",
    hintPreSata: "SATA SSD (2.5\" / M.2 SATA): práh 250 MB/s, min. 4 MiB, metoda v1.",
    resetLabel: "Výchozí",
    togSmart: "Povinná kontrola SMART",
    togExclude: "Všechny systémové výluky",
    togMapping: "Ověřit přesun clusterů",
    hintMapping: "Po přesunu porovná logické umístění clusterů NTFS s cílem. Neurčuje umístění v NAND.",
    togContiguous: "Preferovat souvislé přesuny",
    hintContiguous: "Upřednostní souvislé místo. Nový přesun od 256 clusterů nezahájí, pokud najde méně než 8 souvislých clusterů. Rozpracované přesuny dokončuje.",
    togRetryLocked: "Zopakovat zamčené soubory",
    hintRetryLocked: "Na konci obnovy zopakuje dočasně zamčené položky jednou. Po dokončeném přesunu opakuje jen kontrolu SHA.",
    togFallback: "v2 · Při chybě přejít na Move",
    hintSmart: "Blokuje obnovu při varování SMART nebo chybějících údajích o zdraví a teplotě.",
    hintExclude: "Vynechá vybrané databáze, virtuální disky, poštu, registry, aktualizace a profily prohlížečů.",
    hintFallback: "Povolí náhradní Move při vybraných chybách přepisu v2. Systémové soubory v2 přesouvá přímo.",
    group_db: "Databáze a jejich žurnály",
    group_vhd: "Virtuální disky VHD / VHDX",
    group_vm: "Virtuální stroje a snímky",
    group_mail: "Outlook PST / OST",
    group_browser: "Profily prohlížečů",
    group_registry: "Registr a transakční logy",
    group_updates: "Mezipaměť Windows Update",
    groupTitle: "Vybrat skupiny výluk",
    groupNote: "Filtr podle názvu a cesty zahrne i zavřené soubory. Registr zahrnuje také *.log, *.log1 a *.log2. Vlastní masky přidej v SSD Lab.",
    hintPreOS: "Profil OS C: zapne v4 System Safe s povinnými ochranami.",
    hintPreFull: "Plošná obnova v3 bez měření, se zapnutým ověřením SHA-256.",
    hintVerifySha: "Ověří obsah před a po Move. Přepis v1 vždy kontroluje SHA-256.",

    btnDelProfTitle: "Smazat vybraný vlastní profil",
    customProfOpt: "Vlastní profily...",
    secMethod: "Metoda obnovy",
    hintMethod: "v1 = kopie .tmp + SHA-256 + ReplaceFileW (hry/data). v2 = v1 pro data + NTFS Move pro chráněné složky a pevné odkazy. Zamčené soubory mohou být vynechány. v3 = čistý NTFS Move bez .tmp. v4 System Safe = jen NTFS Move + povinné SHA-256, Anti-jitter, SMART, teplota a systémové výluky (vyžaduje dokončený Scan v režimu v4 a Správce).",
    optReplace: "v1 Bezpečný přepis (kopie + SHA-256 — hry/data)",
    optHybrid: "v2 Systémový hybrid (Windows/WinSxS + v1 pro data)",
    optMove: "v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše)",
    optSafe: "v4 System Safe (pro C:\\ — jen Move + přísné ochrany)",
    lblThresh: "Práh avg (MB/s)",
    hintProbe: "Provede krátký bezpečný test čtení (NO_BUFFERING, max. 3 soubory) a navrhne práh ~45 % typické rychlosti SSD.",
    hintThresh: "Soubory pomalejší než tento průměr (nebo s P5 pod 60 %) se označí jako studené. Doporučeno 40–50 % běžné rychlosti SSD.",
    lblMinSize: "Min. velikost (MiB)",
    hintMinSize: "Pro chytrý sken nech 4–8 MiB (malé soubory zkresluje režie NTFS). Pro Full Refresh zadej 0.",
    lblTbw: "TBW limit (GiB)",
    hintTbw: "Bezpečnostní strop zápisu na jeden běh. Příště program plynule naváže přes .jsonl log.",
    lblBlock: "Blok (1–256 MiB)",
    hintBlock: "Velikost zarovnaného přenosového bloku (NO_BUFFERING) i přesunu v NTFS Move. 16 MiB je ideál pro NVMe.",
    secWhat: "Co a jak obnovovat",
    togSystem: "Systémové složky (Windows, WinSxS)",
    hintSystem: "Do Scanu zahrne Windows, WindowsApps, Recovery, Config.Msi, MSOCache a PerfLogs. Program Files se prochází i při vypnuté volbě. Změna vyžaduje nový Scan.",
    togFull: "Full Refresh (bez měření rychlosti)",
    hintFull: "Přeskočí měření rychlosti a obnoví všechny nalezené soubory. Nepřepisuje volné místo ani neničí TRIM.",
    togVerifySha: "Ověřovat SHA-256 i u NTFS Move",

    togAvgOnly: "Jen průměr (avg), ignorovat P5",
    hintAvgOnly: "Hlídat jen průměrnou rychlost (avg < práh) a ignorovat propady jednotlivých P5 bloků. Vhodné, když nechceš přepisovat rychlé soubory kvůli jednomu pomalému bloku.",
    togAutoTrim: "Auto-TRIM po dokončení Refresh",
    hintAutoTrim: "Po úspěšném dokončení Refresh (při právech Správce a lokálním disku) automaticky spustí TRIM (defrag /L).",
    secFilters: "Filtry a ochrana TBW",
    togJitter: "Filtr falešných propadů (Anti-jitter)",
    hintJitter: "Při propadu P5 nebo Avg si program pomalá místa přeměří znovu (u velkých souborů i více zón), aby šetřil TBW.",
    togThermal: "Tepelná pojistka",
    thermalInputTitle: "Strop teploty °C (45–95)",
    hintThermal: "Při dosažení limitu běžný Scan i obnova čekají na ochlazení o 10 °C pod limit. Stop funguje i při chlazení. Po 15 minutách nebo ztrátě senzoru během chlazení běh skončí.",
    togOneDrive: "Přeskočit celé OneDrive",
    hintOneDrive: "Online-only a offline soubory se nestahují nikdy. Tato volba vynechá i lokální složky OneDrive vč. 'OneDrive - ...' a kořenového výběru.",
    togIgnoreLog: "Ignorovat historii (.jsonl)",
    hintIgnoreLog: "Vypne přeskakování dříve obnovených souborů ze souboru ssd_gentle_refresh_log.jsonl.",
    defaultHint: "Najeď myší na libovolné nastavení nebo volbu pro srozumitelné vysvětlení.",
    btnStartDry: "▶ Spustit Scan",
    btnStartQueue: "▶ Obnovit ze Scanu",
    btnStartApply: "▶ Spustit Refresh",
    btnPause: "⏸ Pauza",
    btnResume: "▶ Pokračovat",
    btnStop: "■ Stop",
    btnFolder: "📂 Složka",
    btnFolderTitle: "Otevřít složku aplikace a logu",
    kpiScanned: "Proskenováno",
    kpiCold: "Cílové / studené",
    kpiRefreshed: "Obnoveno",
    kpiJitter: "Jitter ušetřeno",
    kpiSkipped: "Nepřesun. / přeskoč.",
    kpiErrors: "Chyby",
    kpiErrNoSha: "Bez SHA: {n}",
    kpiErrSeeLog: "Viz výstup / graf",
    readyDot: "Připraveno.",
    readyToRun: "Připraveno ke spuštění",
    processing: "Zpracovávám...",
    processedGib: "Zpracováno {g} GiB",
    doneGib: "Hotovo · {g} GiB",
    filesShort: "soub.",
    etaPaused: "ETA: pauza",
    tabGraph: "📈 Graf měření",
    tabHeatmap: "🗺 Heatmapa",
    tabQueueFmt: "🗂 Fronta ({n})",
    tabConsole: "📋 Výstup operací",
    tabHistory: "🕒 Historie (.jsonl)",
    tabHelp: "? Nápověda",
    gAxisGib: "Osa X: GiB",
    gAxisIdx: "Pořadí (#)",
    gAfter: "Po obnově",
    gThresh: "Prahy",
    gOnlyCold: "Jen studené/obnovené/chyby",
    btnResetZoom: "Reset zoom",
    btnCompareCsv: "Porovnat CSV",
    btnCompareCsvTitle: "Načte CSV z předchozího Scanu a vykreslí ho jako baseline",
    btnClearCompareTitle: "Skrýt porovnání CSV",
    btnExportCsv: "Export CSV",
    btnSavePng: "Uložit PNG",
    graphSummaryFmt: "Min avg: {minA}  |  Průměr avg: {meanA}  |  Max avg: {maxA}  |  Min P5: {minP5}  |  Po obnově: {after}  |  Bodů: {pts}",
    ptsInGraph: "{tot} (v grafu {inG})",
    chartEmpty: "Zatím žádná naměřená data. Spusť Scan nebo Refresh — graf se vykreslí živě.",
    chartFilterEmpty: "Filtr 'Jen studené/obnovené/chyby' neobsahuje žádné body (nebo běží Full Refresh bez měření).",
    axisXGib: "Objem proskenovaných dat (GiB)",
    axisXIdx: "Pořadí změřených souborů (#)",
    threshAvgLbl: "Práh avg {v} MB/s",
    threshP5Lbl: "Práh P5 {v} MB/s",
    legAvg: "Avg rychlost",
    legP5: "P5 bloky",
    legCold: "Studený",
    legAfter: "Po obnově",
    legBaseline: "Baseline CSV",
    legErr: "Chyba",
    targetLbl: "Cíl: {p}",
    tipOk: "OK (rychlý)",
    tipCold: "STUDENÝ",
    tipJitter: "JITTER (přeskočeno)",
    tipRefreshed: "OBNOVENO ({e})",
    tipErr: "CHYBA ({e})",
    tipAfter: "Po obnově: {v} MB/s{g}",
    tipFooter: "Klik = Průzkumník · Kolečko/tažení = zoom",
    queueCardTitle: "Jen ze Scanu: {cnt} soub. ({gib} GiB)",
    queueStopTag: " · neúplný",
    queueDiskTag: " · uloženo",
    queueSearchPh: "Filtrovat frontu podle cesty...",
    qSortAvg: "Řadit: Nejpomalejší avg",
    qSortP5: "Řadit: Nejpomalejší P5",
    qSortSizeDesc: "Řadit: Největší",
    qSortSizeAsc: "Řadit: Nejmenší",
    qSortPath: "Řadit: Cesta A–Z",
    qBtnAll: "Vše",
    qBtnNone: "Nic",
    qBtnInvert: "Invertovat",
    qBtnRemoveUnchecked: "Odstranit nezaškrtl.",
    qEmpty: "Fronta je prázdná. Spusť chytrý Scan — uloží se do ssd_gentle_refresh_queue.json.",
    qMetaFmt: "Vybráno: {sel} / {tot} soub. ({selG} / {totG} GiB)  |  Cíl: {tgt}  |  Práh: {thr} MB/s  |  Uloženo na disku",
    qColTrigger: "Spouštěč",
    qColSize: "Velikost",
    qColPath: "Cesta (klik = Průzkumník)",
    qRevealTitle: "Kliknutím zobrazíš soubor v Průzkumníku",
    logAll: "Vše",
    logOk: "Obnoveno",
    logWarn: "Varování",
    logErr: "Chyby",
    btnCopy: "Kopírovat",
    btnClear: "Vyčistit",
    histSearchPh: "Filtrovat podle cesty nebo stavu...",
    btnHistRefresh: "↻ Obnovit",
    btnHistDelete: "Archivovat .jsonl",
    histCountFmt: "Zobrazeno {shown} / {tot}",
    hColTime: "Čas",
    hColStatus: "Stav",
    hColSize: "Velikost",
    hColSpeed: "Před → Po",
    hColPath: "Cesta",
    modalCancel: "Zrušit",
    modalContinue: "Pokračovat",
    modalSave: "Uložit",
    saveProfTitle: "Uložit vlastní profil",
    saveProfBody: "Aktuální nastavení (metoda, práh, TBW, pojistky) se uloží do ssd_gentle_refresh_config.json.",
    saveProfPh: "Např. Hry D: ticho",
    delHistTitle: "Archivovat historii (.jsonl)?",
    delHistBody: "Přesunout ssd_gentle_refresh_log.jsonl do zálohy ve stejné složce? Historie v SQLite zůstane zachovaná.",
    delHistBtn: "Archivovat",
    applyTitle: "Potvrzení reálné obnovy (Refresh)",
    applyQueueTitle: "Potvrzení obnovy z fronty Scanu",
    applyBtn: "Spustit Refresh",
    applyQueueBtn: "Obnovit ze Scanu",
    spaceWarn: "Upozornění na místo: Na {d} zbývá jen {f} GiB volného místa (v1 Bezpečný přepis potřebuje místo pro dočasnou .tmp kopii).",
    yes: "ANO",
    no: "NE",
    extraLineFmt: "Tepelná pojistka: {th} | Auto-TRIM: {at}",
    qWarnStopped: "Upozornění: Předchozí běh/Scan nebyl dokončen — fronta obsahuje jen zachycené/zbývající položky.",
    qWarnMethod: 'Upozornění: Scan běžel s metodou "{a}", nyní je zvolena "{b}".',
    qWarnTarget: "Upozornění: Zpracuje se cíl z fronty ({a}), nikoli aktuální pole ({b}).",
    qWarnAvgOnly: "Režim JEN PRŮMĚR: soubory z fronty s avg >= původního prahu budou přeskočeny (zůstanou ve frontě).",
    qApplyBody: "Zdroj: Fronta ze Scanu ({sel} / {tot} vybraných souborů, {gib} GiB)\nCíl: {tgt}\nMetoda: {method} | Řazení: {order}\nTBW limit: {tbw} GiB | Blok: {blk} MiB\n{extra}\n\nKaždý soubor se před zápisem znovu ověří (existence, velikost, mtime, cloud, hardlinky).{warns}\n\nPřed spuštěním ulož rozdělanou práci a zavři aplikace intenzivně zapisující na disk.",
    applyModeFull: "FULL REFRESH (obnoví všechny nalezené soubory)",
    applyModeAvg: "CHYTRÝ — jen průměr (avg < {t} MB/s, P5 ignorováno)",
    applyModeSmart: "CHYTRÝ (avg < {t} MB/s nebo P5 < 60 %)",
    applyBody: "Cíl: {tgt}\nMetoda: {method}\nVýběr: {mode}\nSystémové složky: {sys}\nMin. velikost: {min} MiB | TBW limit: {tbw} GiB\n{extra}{space}\n\nPřed spuštěním ulož rozdělanou práci a zavři aplikace intenzivně zapisující na disk.",
    p5Off: "P5: vyp.",
    p5Invalid: "neplatné",
    csvRowsFmt: "CSV: {n} řádků",
    cmpMatchedFmt: "Porovnání ({name}): shoda {m} soub.  |  Baseline Ø {ba} → Aktuální Ø {ca} MB/s ({s}{dm} MB/s, {s}{dp} %)  |  Zlepšeno: {imp} · Zhoršeno: {reg}",
    cmpNoMatchFmt: "Porovnání ({name}): {tot} bodů baseline (žádné shodné cesty s aktuálním grafem).",
    drvLocal: "Lokální disk",
    drvDisk: "Disk {n}",
    drvAlignWarn: "⚠ Zarovn.",
    drvAlignWarnTitle: "Oddíl není zarovnán na fyzický sektor",
    drvTipBus: "Rozhraní: {b}",
    drvTipPcie: "PCIe: {cur} (max. {max} · {gts})",
    drvTipPcieSimple: "PCIe: {cur} ({gts})",
    drvTipUnaligned: "NEZAROVNÁNO (offset {o} B)",
    drvTipAligned: "zarovnáno (offset {o} B)",
    drvTipSectors: "Sektory: {l} B log. / {p} B fyz. ({f}) · {a}",
    drvTipSensors: " · Senzory: {s}",
    drvTipWarn: "varování {v}°C",
    drvTipCrit: "kritická {v}°C",
    drvTipTemp: "Teplota: {t}°C{lim}{sens}",
    drvTipTempNA: "Teplota: nedostupná (řadič neposkytl senzor; klikni na Diag nebo zkus Správce)",
    drvTipType: "Typ média: {m}",
    drvTipHealth: "S.M.A.R.T. zdraví: {h}%{extra}",
    drvTipHealthNvmeMeta: " (opotřebení {u}% · rezerva {s}%{thr})",
    drvTipSpareThr: ", limit {t}%",
    drvTipRead: "Celkem přečteno: {tb} TB",
    drvTipWrite: "Celkem zapsáno: {tb} TB",
    drvTipPoh: "Provoz: {h} h",
    drvTipCycles: "Zapnutí: {c}×",
    drvTipUnsafe: "Nečekaná vypnutí: {u}×",
    drvTipErr: "Chyby médií: {e}",
    drvTipErrLog: "Záznamy chyb: {n}",
    drvTipCritWarn: "⚠ Kritické varování NVMe: {w}",
    drvTipSmartNA: "S.M.A.R.T.: nedostupné (zkus Diag nebo Správce)",
    drvHealthTitle: "S.M.A.R.T. zdraví: {h}%",
    modeEz: "Průvodce",
    modeAdv: "Pro",
    modeEzTitle: "Jednoduchý režim (bezpečné výchozí volby)",
    modeAdvTitle: "Pokročilý režim (všechna nastavení)",
    ezSafeTitle: "Bezpečné automatické nastavení",
    ezSafeDesc: "Klikni na kartu disku nahoře — EZ režim sám zvolí vhodný profil. Nastavení v Pro režimu zůstává beze změny.",
    ezPillTherm: "70 °C pojistka",
    ezPillBlk: "Blok 16 MiB",
    toastEzAutoProf: "EZ: disk {d} → profil {p} ({s} MB/s).",
    toastEzHdd: "EZ: {d} je HDD — profil nebyl automaticky změněn.",
    dtSecDev: "Zařízení",
    dtSecSmart: "S.M.A.R.T. údaje",
    dtLblType: "Typ média",
    dtLblBus: "Rozhraní",
    dtLblPcie: "PCIe linka",
    dtLblSec: "Sektory",
    dtLblAlign: "Zarovnání",
    dtLblTemp: "Teplota",
    dtLblSens: "Senzory",
    dtLblLim: "Limity",
    dtLblHealth: "Zdraví",
    dtLblWear: "Opotřebení",
    dtLblSpare: "Rezerva",
    dtLblRead: "Celkem přečteno",
    dtLblWrite: "Celkem zapsáno",
    dtLblPoh: "Provozní doba",
    dtLblCycles: "Počet zapnutí",
    dtLblUnsafe: "Nečekaná vypnutí",
    dtLblErr: "Chyby médií",
    dtLblErrLog: "Záznamy chyb",
    smartWarnCrit: "S.M.A.R.T. VAROVÁNÍ: Kritický příznak NVMe {w} na disku {d} — před Refresh zálohuj data!",
    smartWarnErr: "S.M.A.R.T. VAROVÁNÍ: Disk {d} hlásí chyby médií / realokované sektory ({e}) — před Refresh zálohuj data!",
    smartWarnSpare: "S.M.A.R.T. VAROVÁNÍ: Disk {d} má nízkou rezervu náhradních bloků ({s}%, limit {t}%).",
    smartWarnHealth: "S.M.A.R.T. VAROVÁNÍ: Disk {d} má snížené zdraví ({h}%) — zvaž zálohu před intenzivním zápisem!",
    hddWarn: "VAROVÁNÍ HDD: Disk {d} hlásí rotační zpoždění (plotnový HDD) — tento nástroj je určen pro flash SSD!",
    usbWarn: "Poznámka USB: Externí USB SSD {d} — doporučeno v1 Bezpečný přepis; TRIM přes některé USB můstky nemusí fungovat.",
    drvUsed: "Obsazeno {u} GiB ({p}%)",
    drvFree: "Volno {f} GiB",
    toastPreset: "Profil byl aplikován.",
    toastProfSaved: 'Profil "{n}" uložen.',
    toastProfLoaded: 'Profil "{n}" načten.',
    toastProfPick: "Vyber profil ke smazání.",
    toastProfDeleted: 'Profil "{n}" smazán.',
    toastProbeEst: "Odhad dle {b}: práh {s} MB/s (nenalezen vhodný vzorek).",
    toastProbeOk: "Změřeno Ø {m} MB/s ({n} soub.) → navržen práh {s} MB/s.",
    toastProbeErr: "Test prahu selhal.",
    toastOpenFolderErr: "Nepodařilo se otevřít složku: {e}",
    toastRevealErr: "Soubor nelze otevřít v Průzkumníku.",
    toastNoUnchecked: "Nejsou žádné nezaškrtnuté položky.",
    toastRemovedQ: "Odstraněno {n} položek z fronty.",
    toastClearedQ: "Fronta ze Scanu byla vyčištěna.",
    toastStartErr: "Nelze spustit operaci.",
    toastStartedQueue: "Spuštěna obnova z fronty Scanu (bez skenu).",
    toastStartedApply: "Spuštěna obnova (Refresh).",
    toastStartedDry: "Spuštěn test (Scan).",
    toastTrimErr: "TRIM nelze spustit.",
    toastTrimStarted: "Spuštěn TRIM na {d}",
    toastCopied: "Výpis zkopírován do schránky.",
    toastCopyErr: "Kopírování selhalo.",
    toastCopyEmpty: "Není co zkopírovat.",
    qTruncFmt: "  |  (zobrazeno prvních {shown} / {tot})",
    toastCsvLoadErr: "Načtení CSV selhalo.",
    toastCsvLoaded: "Baseline CSV načten: {n}",
    toastCsvSaved: "CSV uloženo: {p}",
    toastCsvErr: "Export CSV selhal.",
    toastPngNoData: "V grafu nejsou žádná data.",
    toastPngSaved: "PNG uloženo: {p}",
    toastPngErr: "Uložení PNG selhalo.",
    toastHistErr: "Nelze načíst historii: {e}",
    toastHistDelErr: "Historii se nepodařilo archivovat.",
    toastLang: "Jazyk přepnut na češtinu.",
    helpHtml: `
      <div class="help-note">
        <strong>Poznámka k rychlosti po obnově (SLC / DRAM cache):</strong>
        Číslo zobrazené bezprostředně po přepisu/přesunu často těží z toho, že čerstvá data ještě leží v rychlé SLC nebo DRAM cache řadiče SSD. Fyzické umístění dat řídí firmware SSD. Skutečný ustálený stav ověříš opakovaným Scanem s odstupem (po TRIMu a restartu PC) a porovnáním přes <strong>Porovnat CSV</strong>.
      </div>
      <div class="help-card">
        <h3>Doporučený postup</h3>
        <ul>
          <li>Pro systémový disk <code>C:\\</code> a <code>TRIM</code> spusť program jako Správce (vpravo nahoře zelený štítek <strong>Správce</strong>).</li>
          <li>Nejprve vždy spusť <strong>Scan</strong> a podívej se na <strong>Graf měření</strong>. Studené soubory se uloží trvale do <code>ssd_gentle_refresh_queue.json</code> a zobrazí v záložce <strong>Fronta</strong>.</li>
          <li>V záložce <strong>Fronta</strong> můžeš položky filtrovat, řadit (např. nejpomalejší první) a odškrtnout to, co teď nechceš obnovovat.</li>
          <li>Přepni na <strong>Refresh</strong> a nech zapnutou volbu <strong>Jen ze Scanu</strong> — program obnoví jen vybrané soubory bez opakovaného skenu disku.</li>
          <li>Před <strong>Refresh</strong> zavři herní launchery, prohlížeče a aplikace zapisující na disk. Zámek fyzického disku navíc hlídá, aby neběžely dvě instance nad stejným SSD (např. <code>C:\\</code> a <code>D:\\</code> na <code>Disk 0</code>).</li>
<li>v9.19 · Heatmapa (512 oblastí NTFS + soubory a vývoj) je v záložce <strong>Heatmapa</strong> hned vedle Grafu měření. SSD Lab v horní liště obsahuje nastavení, historii/SMART, plánovač, obnovu a nápovědu. <strong>v4 System Safe</strong> je přímo v seznamu metod; spolu s experimentálním výběrem bloků vyžaduje nový Scan. Před obnovou zálohuj data.</li>
<li>Volba v1–v3 načte upravitelné přepínače. v4 uzamkne ochrany včetně SMART a výluk, vypne Full Refresh, Auto-TRIM a ignorování historie. Výchozí vrátí nastavení do režimu Scan a vypne plánování.</li>
          <li>Pro herní/datové disky nech <strong>v1 Bezpečný přepis</strong>, pro běžný systémový <code>C:\\</code> zvol <strong>v2 Systémový hybrid</strong>, pro přímý přesun <strong>v3 Čistý NTFS Move</strong> a pro maximální ochranu OS <strong>v4 System Safe</strong>. Po dokončení použij <strong>TRIM (defrag /L)</strong> nebo přepínač <strong>Auto-TRIM</strong>.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>Scan všech souborů · jen čtení</h3><p>V Pro pod režimem běhu zvol samostatné tlačítko. Čte dostupné soubory bez běžných filtrů. Pevné odkazy měří jednou. Přeskočené položky najdeš v Export CSV. Stav dokončení neznamená úplné pokrytí. Nepřepisuje frontu. Pro obnovu spusť běžný Scan.</p><h3>Scan a rozsah měření</h3><p>Scan měří soubory po filtrech. Poměr porovnává změřené bajty s obsazeným místem při startu. Nejde o procento dokončení. V SSD Lab → Latence a LBA vyber Celý oddíl pro čtení všech logických bloků zvolené jednotky včetně volného místa. Celý disk zahrne i jiné oddíly. Oba testy vyžadují správce a nevytvářejí frontu obnovy.</p><h3>Pro v14.0</h3><p>V Aktualizacích můžeš vytvořit stálou kopii a zástupce. Před instalací zavři ostatní instance a spusť bez oprávnění správce. Záloha se ukládá do sgr20.update-… vedle EXE. Vlevo vyber metodu V1–V4. Pro V4 ji zvol už před Scanem. Rozbalovací skupiny si pamatují stav, zámky označují pevné volby. Tlačítko Aktualizace vedle Výchozí otevře SSD Lab a ověří dostupnost nové verze na GitHubu. Stažení potvrzuješ zvlášť.</p>
<h3>Novinky v9.6–v14.0 Preview</h3>
        <ul>
          <li><strong>10.3</strong> EZ používá aktuální generaci a šířku PCIe i pro systémový svazek s V4. Scan i Quick Scan rozpoznají disk podle složky. Gen1–5 ×4 mají základ 400, 800, 1500, 2500 a 3500 MB/s. Užší linky mohou práh snížit. SATA, ATA a USB mají 250 MB/s. Bez generace se použije 1500 MB/s, bez šířky základ generace. Náhradní práh ověř v Pro.</li>
          <li><strong>10.2</strong> SSD Lab → Latence a LBA. Test celého zařízení je pouze pro čtení.</li>
          <li><strong>10.0.1</strong> V1–V4 kontrolují identitu souborů a svazku fronty. Po aktualizaci zopakuj Scan u položek bez ID.</li>
          <li><strong>10.0</strong> Aktualizace bez přihlášení v SSD Lab. Kontrola při spuštění je volitelná a výchozí stav je vypnuto.</li>
          <li><strong>9.19.11</strong> Rozlišení chyb SMART a chybějících údajů, samostatné vykázání zámků a hledání souvislého prostoru před přesunem.</li>
          <li><strong>9.19.10</strong> V4 kontroluje stáří fronty, SMART a údržbu před potvrzením. Kontrolu po restartu lze zapnout samostatně.</li>
          <li><strong>9.19.9</strong> V3 používá pouze NTFS Move. V2, V3 a V4 sdílejí kontrolu identity souboru a svazku, zámek během přesunu a kontrolu zbývajícího limitu před každým požadavkem. Při zapnutém SHA je před přesunem nutné úplné čtení. Po potvrzené neshodě SHA nebo závažné chybě čtení se další zápisy i Auto-TRIM zastaví. Ve V3 jsou standardně zapnuté volby Zopakovat zamčené soubory, Preferovat souvislé přesuny a Ověřit přesun clusterů. Druhý průchod zopakuje dočasný konflikt sdílení jen jednou. Při chybě výstupní kontroly lze v SSD Lab dokončit SHA bez dalšího přesunu. Kontrola clusterů porovnává umístění v NTFS, fyzické rozložení v NAND nezná. Přednost souvislých rozsahů nezaručuje snížení fragmentace. Pro starší frontu bez ID souborů spusť nový Scan. Při přerušeném přesunu se ukládají dokončené logické rozsahy. Při dalším spuštění V3 se pokračuje po ověření identity, SHA, rozsahů a aktuální mapy NTFS. Pokud údaje nejsou důvěryhodné, spusť nový Scan a prověř soubor. Volba Ignorovat historii u nově změřené fronty dovolí začít danou operaci znovu od začátku a může zvýšit zápisy. Čekající kontrola SHA má stále přednost.</li>
          <li><strong>9.19.8</strong> V2 používá V1 Replace pro běžná data a NTFS Move pro systémové cesty a pevné odkazy. Bez dostupného Move pokračuje jen s běžnými daty. Položky ze stávající fronty čekají na další pokus. Pro Move spusť program jako správce na místním NTFS. Volba „Zopakovat zamčené soubory“ je ve V2 výchozí. Na konci obnovy zopakuje jednou dočasné konflikty sdílení. Po dokončeném přesunu se opakuje pouze čtení a SHA-256. Nedokončenou kontrolu lze také spustit v SSD Lab v přehledu nedokončených operací tlačítkem „Dokončit ověření“. Tato kontrola nemění obsah cílového souboru. Při změně identity souboru zopakuj Scan. V2 kontroluje identitu, čas, velikost, skutečné rozsahy a zbývající limit před každým požadavkem Move. Pokud je SHA zapnuté, bez úplného vstupního otisku Move nezačne. Při chybě CRC, závažné chybě I/O nebo potvrzené neshodě SHA se běh ukončí bez Auto-TRIM. Před novým během prověř disk a zálohu. Výsledky a HTML report rozlišují metody a soubory čekající na kontrolu. Náhradní Move a druhý průchod se s ostatními řádky překrývají. Limit sleduje logický objem operací programu.</li>
          <li><strong>9.19.7</strong> V1 obnoví časy a atributy pod zámkem a před odstraněním zálohy zkontroluje čas změny, vytvoření a spravované atributy. Při chybě ohlásí konflikt a ponechá dostupné kopie. Historie používá ověřený čas změny. ReplaceFileW už neignoruje chyby přenosu oprávnění. Platí také pro výměnu souboru v hybridním režimu.</li>
          <li><strong>v9.19.2</strong> Metody obnovy přečíslovány intuitivně na <code>v1–v4</code> a režim <strong>System Safe</strong> přesunut z <em>SSD Lab</em> přímo do seznamu metod jako <strong>v4 System Safe</strong>.</li>
      <li><strong>v9.19.1</strong> Režim <em>Jen diagnostika</em> nyní rovnou zamyká a zašedí tlačítka <code>Refresh</code>, <code>TRIM</code>, <code>Auto-TRIM</code> i <code>+ TMP / + BAK</code>. Popisky rozhraní přejmenovány z <code>DRY-RUN</code> / <code>APPLY</code> na <code>Scan</code> / <code>Refresh</code>.</li>
      <li><strong>v9.19</strong> Po výměně se ověřuje i výsledný soubor. Při konfliktu zkontrolujte cesty v logu. Záložní složky se vynechávají.</li>
          <li><strong>Izolovaná záloha a atomický úklid (v9.18):</strong> záloha <code>ReplaceFileW</code> se ukládá do exkluzivního podadresáře vytvořeného přes <code>os.mkdir</code>, ověřuje se (<code>GetFileInformationByHandle</code> + <code>SHA-256</code>) a maže přes tentýž handle (<code>FILE_SHARE_READ</code> + <code>SetFileInformationByHandle(FileDispositionInfo)</code>) bez okna mezi zavřením a smazáním; při kolizi obnovy <code>1176</code>/<code>1177</code> zůstává ověřený <code>.tmp</code> zachován; zápisy z konfliktů se započítávají do <code>TBW</code> limitu na jednom místě; neúplný sken nepřepíše uloženou frontu ani s novými nálezy; chyba startu vlákna ručního/auto <code>TRIM</code> uvolní zámek i stav běhu.</li>
      <li><strong>Kryptografická uzávěrka auditu (v9.17):</strong> před smazáním zálohy <code>.ssdrefresh.bak</code> po <code>ReplaceFileW</code> se její obsah ověří přes <code>SHA-256</code> proti originálu (při zamčeném <code>FILE_SHARE_READ</code>); stav <code>unknown</code>/<code>missing</code> či nesoulad zachová obě verze a ohlásí <code>ReplaceConflictError</code> (CSV <code>conflict_post_replace</code>); recovery pro chyby <code>1176</code>/<code>1177</code> používá <code>os.rename</code> (nepřepíše mezitím vzniklý soubor); publikace a start workeru i <code>TRIM</code> probíhají pod jedním zámkem s kontrolou <code>_closing</code> (a <code>_shutdown_graceful</code> čeká i na <code>_starting</code>); nečitelné podsložky se evidují a chrání uloženou frontu před vymazáním.</li>
          <li><strong>Finální uzávěrka auditu (v9.16):</strong> přidána konstanta <code>ERROR_FILE_EXISTS = 80</code>, unikátní záloha <code>lpBackupFileName</code> v <code>ReplaceFileW</code> (zachová i úpravu z posledního okna před výměnou a při konfliktu ji ponechá na disku), zarovnání TBW rozpočtu na velikost clusteru i pro přímý <code>NTFS Move</code>, ochrana před spuštěním <code>Move</code>/<code>TRIM</code>/teploty na hostitelském disku při připojení svazku do složky, opětovná kontrola <code>_closing</code> pod zámkem před startem workeru (zavření okna se odloží při živém vlákně), oprava dvojitého započtení SLC pauzy u částečného <code>Move</code> a propagace chyby <code>os.scandir</code> kořene pro ochranu uložené fronty.</li>
          <li><strong>Regresní audit P0–P2 (v9.15):</strong> unikátní <code>.tmp</code> s <code>CREATE_NEW</code> (nikdy nepřepíše ani nesmaže cizí <code>.tmp</code>), opětovná kontrola identity/velikosti/odkazů zdroje před každým pokusem <code>ReplaceFileW</code>, přepočet TBW před hybridním fallbackem, oddělení post-Replace <code>lstat</code> od výměny, jednotné písmeno disku z <code>real_root</code> pro Move/teplotu/Auto-TRIM, oprava <code>_shutdown_done</code> při živém workeru, průběžné SLC/tepelné pauzy uvnitř velkých souborů, zachování uložené cesty v UI, oprava <code>vol_ctx=None</code> logu, ochrana fronty při OneDrive skipu či chybě skenu, účtování přesunutých bajtů při Stop během post-Move SHA, ochrana <code>OverflowError</code> u TBW limitu a přesnější text u <code>ReplaceFileW 1177</code> i stopnutí <code>TRIM</code>.</li>
          <li><strong>Kompletní audit stability a kompatibility (v9.14):</strong> detekce souborového systému (<code>NTFS</code>/<code>ReFS</code>/<code>exFAT</code>/<code>FAT32</code>), bezpečné <code>hybrid</code> → <code>replace</code> bez Správce/na ne-NTFS, <code>SetErrorMode</code>, zpřísněné IOCTL sondy řadičů + ATA status a <code>GENERIC_READ|WRITE</code> pro SATA/USB SMART jako Správce, oprava <code>Global\</code> mutex DACL a timeoutu, fallback do <code>%LOCALAPPDATA%</code> při read-only složce, izolovaná WebView2 složka pro více instancí, <code>MessageBoxW</code> při chybějícím WebView2, <code>EnumWindows</code> dle PID, odstranění <code>WRITE_THROUGH</code> bouří na USB, ochrana proti symlink TOCTOU, cloudovým souborům a <code>Infinity</code> smyčce v grafu.</li>
          <li><strong>EZ / Pro režim + vylepšení (v9.13):</strong> přepínač <code>EZ | Pro</code> v horní liště (uložen v <code>config.json</code>), automatický návrh profilu po kliknutí na kartu disku v režimu <code>EZ</code>, instantní stylovaný S.M.A.R.T. tooltip místo pomalého Windows <code>title</code>, skutečný jádrový mutex <code>Global\\SSDGentleRefresh_Disk_&lt;N&gt;</code> (<code>CreateMutexW</code> s fallbackem <code>Local\\</code>) a varování při S.M.A.R.T. problémech před <code>APPLY</code>.</li>
          <li><strong>Oprava vypnutí tepelné pojistky (v9.12):</strong> opraven HTML5 bug v řádku <em>Tepelná pojistka</em> (dva <code>&lt;input&gt;</code> elementy uvnitř jednoho <code>&lt;label&gt;</code> způsobovaly, že kliknutí na přepínač i text vždy přesměrovalo fokus do políčka teploty <code>70</code> místo přepnutí pojistky). Při vypnuté pojistce teď log a status ukazují čistě <code>SLC pauza</code>.</li>
          <li><strong>S.M.A.R.T. zdraví a statistiky (v9.11):</strong> na každé kartě disku je zobrazen barevný štítek zdraví (<code>♥ %</code>) a po najetí myši přehled celkového čtení/zápisu (<code>TB</code>), provozních hodin, zapnutí, nečekaných vypnutí, rezervy a chyb médií (NVMe Log <code>0x02</code> + vybrané SATA/USB atributy).</li>
          <li><strong>Opravy v9.10:</strong> nativní Win32 kopírování do schránky (funguje i v WebView2), progress bar na <code>100 %</code> u <code>approx</code>/<code>indeterminate</code>/<code>TRIM</code>, ukládání světlého/tmavého motivu do <code>config.json</code>, oprava OneDrive podsložek, validace PNG/CSV/<code>.jsonl</code> a uzamčení tlačítek fronty/historie za běhu.</li>
          <li><strong>Balíček podpory pro všechna SSD (v9.9):</strong> NVMe Gen3/4/5, SATA/AHCI (<code>SMART_RCV_DRIVE_DATA</code> + <code>ATA_PASS_THROUGH</code>), USB/externí SSD (<code>SAT-16</code>), detekce <code>SSD</code> vs <code>HDD</code>, zdraví NVMe (opotřebení %, rezerva %, TBW, chyby), profily <code>Gen3</code>/<code>SATA</code> a tlačítko <strong>Diag</strong> pro kopírovatelný report.</li>
          <li><strong>CS / EN přepínač jazyků</strong> v horní liště — přeloží rozhraní, nápovědu, graf, dialogy i výstup operací (volba se ukládá do <code>ssd_gentle_refresh_config.json</code>).</li>
          <li><strong>Tepelná pojistka NVMe</strong> (výchozí 70 °C, hystereze 10 °C) — běží navíc k pravidelné 10s SLC pauze po každých 32 GiB (ta zůstává aktivní vždy).</li>
          <li><strong>Perzistentní fronta, vlastní profily, Porovnat CSV, zoom grafu (kolečko/tažení) &amp; klik na bod → Průzkumník, návrh prahu Auto, Auto-TRIM</strong>.</li>
          <li><strong>Auditovaný engine v8.6:</strong> zachování rozšířených atributů NTFS, záchrana <code>ReplaceFileW 1175/1176/1177</code>, striktní ochrana hardlinků ve <code>V1</code>, cesty &gt; 260 znaků, okamžité přerušení <code>defrag /L</code>.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>Co na živém C:\\ nepřesune ani v14.0</h3>
        <ul>
          <li><code>pagefile.sys</code>, <code>hiberfil.sys</code>, <code>swapfile.sys</code> a pevná metadata NTFS (<code>$MFT</code>, <code>$Boot</code>, <code>$LogFile</code>, VSS).</li>
          <li>Residentní mini-soubory (&lt; ~700 B uvnitř <code>$MFT</code>), NTFS komprimované, sparse a EFS šifrované soubory.</li>
          <li>Skrytý oddíl EFI (FAT32 mimo C:\\).</li>
        </ul>
      </div>`,
  },
  en: {
    brandSub: "Audited by GPT-6.3 Astra",
    checkingRights: "Checking rights...",
    admin: "Administrator",
    stdUser: "Standard user",
    noShort: "NO",
    themeTitle: "Switch light / dark theme",
    trayTitle: "Hide in the Windows notification area · keep the task running",
    btnDiag: "Diag",
    btnDiagTitle: "Read-only diagnostics for all drives and SMART probes (copyable report)",
    diagTitle: "Drive Diagnostics (read-only)",
    diagCopy: "Copy report",
    diagLoading: "Running read-only diagnostics...",
    diagErr: "Diagnostics failed.",
    btnDrives: "↻ Drives",
    btnDrivesTitle: "Refresh drive temperatures and capacity",
    secTarget: "Target drive / folder",
    targetPlaceholder: "C:\\ or folder path",
    hintTarget: "Choose an entire local volume (e.g. C:\\) or a specific folder. Clicking a drive card above fills the path automatically.",
    btnBrowse: "Browse",
    hintBrowse: "Opens a folder picker for a targeted scan or refresh.",
    secMode: "Run mode",
    segDry: "Scan (read)",
    hintSegDry: "Scan: Safe read-only benchmark with zero writes. Bypasses Windows RAM cache, plots the graph, and saves cold files to the queue for Refresh.",
    segApply: "Refresh (write)",
    hintSegApply: "Refresh: Actually refreshes slow files into fresh NAND cells (requires confirmation). Skips re-scanning when the queue is active.",
    hintQueueCard: "Uses only cold files captured by the last smart Scan without re-scanning the drive. Unfinished or TBW-capped items stay in the queue.",
    btnClearQueueTitle: "Clear Scan queue",
    secPresets: "Quick profiles",
    btnSaveProf: "+ Save",
    hintSaveProf: "Saves current settings as a custom named profile in ssd_gentle_refresh_config.json.",
    hintPreG5: "Gen5 data/game SSD (e.g. Crucial T700): 3500 MB/s threshold, min 8 MiB, v1 Safe Replace.",
    hintPreG4: "Gen4 / HMB data SSD (e.g. Lexar NM790, KC3000): 2500 MB/s threshold, min 8 MiB, v1 Safe Replace.",
    hintPreG3: "Gen3 NVMe SSD: 1500 MB/s threshold, min 8 MiB, v1 Safe Replace.",
    hintPreSata: "SATA SSD (2.5\" / M.2 SATA): 250 MB/s threshold, min 4 MiB, v1 Safe Replace.",
    resetLabel: "Defaults",
    togSmart: "Require SMART checks",
    togExclude: "System exclusions",
    togMapping: "Verify cluster relocation",
    hintMapping: "Check NTFS cluster locations against the requested targets. This does not measure NAND placement.",
    togContiguous: "Prefer contiguous moves",
    hintContiguous: "Prefer contiguous space. A new move requesting at least 256 clusters needs an initial run of at least 8. Moves already in progress can continue.",
    togRetryLocked: "Retry locked files",
    hintRetryLocked: "Retry temporary sharing locks once at the end of Refresh. After a completed move only SHA verification is retried.",
    togFallback: "v2 · Fall back to Move",
    hintSmart: "Blocks refresh on SMART warnings or missing health and temperature readings.",
    hintExclude: "Skips selected databases, VM disks, mail, registry, update and browser files.",
    hintFallback: "Allows Move on selected v2 Replace errors. System files use Move directly.",
    group_db: "Databases and journals",
    group_vhd: "VHD / VHDX disks",
    group_vm: "Virtual machines and snapshots",
    group_mail: "Outlook PST / OST",
    group_browser: "Browser profiles",
    group_registry: "Registry and transaction logs",
    group_updates: "Windows Update cache",
    groupTitle: "Select exclusion groups",
    groupNote: "Name and path filters include closed files. Registry also covers *.log, *.log1 and *.log2. Add custom patterns in SSD Lab.",
    hintPreOS: "OS C: uses v4 System Safe with mandatory safeguards.",
    hintPreFull: "Full v3 refresh with SHA-256 verification and no benchmark.",
    hintVerifySha: "Checks content before and after Move. Replace always verifies SHA-256.",

    btnDelProfTitle: "Delete selected custom profile",
    customProfOpt: "Custom profiles...",
    secMethod: "Refresh method",
    hintMethod: "v1 = .tmp copy + SHA-256 + ReplaceFileW (games/data). v2 = v1 for data + NTFS Move for protected folders and hard links. Locked files may be skipped. v3 = pure NTFS Move without .tmp. v4 System Safe = Move only + mandatory SHA-256, Anti-jitter, SMART, thermal & system exclusions (requires completed v4 Scan and Admin).",
    optReplace: "v1 Safe Replace (.tmp copy + SHA-256 — games/data)",
    optHybrid: "v2 System Hybrid (Windows/WinSxS + v1 for data)",
    optMove: "v3 Pure NTFS Move (FSCTL_MOVE_FILE for all)",
    optSafe: "v4 System Safe (for C:\\ — Move only + strict guards)",
    lblThresh: "Avg (MB/s)",
    hintProbe: "Runs a quick read-only probe (NO_BUFFERING, max 3 files) and suggests ~45% of typical SSD speed.",
    hintThresh: "Files slower than this average (or with P5 below 60%) are marked cold. Recommended: 40–50% of typical SSD speed.",
    lblMinSize: "Min size (MiB)",
    hintMinSize: "Keep 4–8 MiB for smart scans (small files are skewed by NTFS overhead). Set 0 for Full Refresh.",
    lblTbw: "TBW limit (GiB)",
    hintTbw: "Safety write cap per run. Next run resumes seamlessly via the .jsonl log.",
    lblBlock: "Block (1–256 MiB)",
    hintBlock: "Aligned transfer block size (NO_BUFFERING) and NTFS Move chunk. 16 MiB is ideal for NVMe.",
    secWhat: "What & how to refresh",
    togSystem: "System folders (Windows, WinSxS)",
    hintSystem: "Include Windows, WindowsApps, Recovery, Config.Msi, MSOCache and PerfLogs. Program Files remains included when off. Scan again after changing scope.",
    togFull: "Full Refresh (skip speed test)",
    hintFull: "Skips benchmarking and refreshes all matching files without rewriting free space or breaking TRIM.",
    togVerifySha: "Verify SHA-256 on NTFS Move",

    togAvgOnly: "Average only (avg), ignore P5",
    hintAvgOnly: "Checks only avg < threshold and ignores single P5 block dips. Useful to avoid rewriting fast files for one slow block.",
    togAutoTrim: "Auto-TRIM after Refresh completes",
    hintAutoTrim: "Automatically runs TRIM (defrag /L) after Refresh completes successfully (requires Admin and local volume).",
    secFilters: "Filters & TBW protection",
    togJitter: "False-dip filter (Anti-jitter)",
    hintJitter: "Re-tests slow zones (multiple zones for large files) on P5 or Avg dips to avoid wasting TBW on background spikes.",
    togThermal: "Thermal guard",
    thermalInputTitle: "Max temp °C (45–95)",
    hintThermal: "At the limit, regular Scan and Refresh pause until 10 °C below it. Stop also works during cooling. After 15 minutes or loss of the sensor during cooling, the run stops.",
    togOneDrive: "Skip entire OneDrive",
    hintOneDrive: "Online-only and offline files are never downloaded. This also skips local OneDrive folders incl. 'OneDrive - ...' and root selection.",
    togIgnoreLog: "Ignore history (.jsonl)",
    hintIgnoreLog: "Disables skipping previously refreshed files recorded in ssd_gentle_refresh_log.jsonl.",
    defaultHint: "Hover over any setting or toggle for a clear explanation.",
    btnStartDry: "▶ Start Scan",
    btnStartQueue: "▶ Refresh from Scan",
    btnStartApply: "▶ Start Refresh",
    btnPause: "⏸ Pause",
    btnResume: "▶ Resume",
    btnStop: "■ Stop",
    btnFolder: "📂 Folder",
    btnFolderTitle: "Open application and log folder",
    kpiScanned: "Scanned",
    kpiCold: "Target / cold",
    kpiRefreshed: "Refreshed",
    kpiJitter: "Jitter saved",
    kpiSkipped: "Unmoved / skipped",
    kpiErrors: "Errors",
    kpiErrNoSha: "No SHA: {n}",
    kpiErrSeeLog: "See log / graph",
    readyDot: "Ready.",
    readyToRun: "Ready to run",
    processing: "Processing...",
    processedGib: "Processed {g} GiB",
    doneGib: "Done · {g} GiB",
    filesShort: "files",
    etaPaused: "ETA: paused",
    tabGraph: "📈 Measurement Graph",
    tabHeatmap: "🗺 Heatmap",
    tabQueueFmt: "🗂 Queue ({n})",
    tabConsole: "📋 Operation Log",
    tabHistory: "🕒 History (.jsonl)",
    tabHelp: "? Help",
    gAxisGib: "X-axis: GiB",
    gAxisIdx: "Order (#)",
    gAfter: "After refresh",
    gThresh: "Thresholds",
    gOnlyCold: "Only cold/refreshed/errors",
    btnResetZoom: "Reset zoom",
    btnCompareCsv: "Compare CSV",
    btnCompareCsvTitle: "Loads a previous Scan CSV and draws it as baseline",
    btnClearCompareTitle: "Hide CSV comparison",
    btnExportCsv: "Export CSV",
    btnSavePng: "Save PNG",
    graphSummaryFmt: "Min avg: {minA}  |  Mean avg: {meanA}  |  Max avg: {maxA}  |  Min P5: {minP5}  |  After refresh: {after}  |  Points: {pts}",
    ptsInGraph: "{tot} ({inG} plotted)",
    chartEmpty: "No measurement data yet. Start Scan or Refresh — the graph plots live.",
    chartFilterEmpty: "Filter 'Only cold/refreshed/errors' matched no points (or Full Refresh is running without measurements).",
    axisXGib: "Scanned data volume (GiB)",
    axisXIdx: "Measured file order (#)",
    threshAvgLbl: "Avg threshold {v} MB/s",
    threshP5Lbl: "P5 threshold {v} MB/s",
    legAvg: "Avg speed",
    legP5: "P5 blocks",
    legCold: "Cold",
    legAfter: "After refresh",
    legBaseline: "Baseline CSV",
    legErr: "Error",
    targetLbl: "Target: {p}",
    tipOk: "OK (fast)",
    tipCold: "COLD",
    tipJitter: "JITTER (skipped)",
    tipRefreshed: "REFRESHED ({e})",
    tipErr: "ERROR ({e})",
    tipAfter: "After refresh: {v} MB/s{g}",
    tipFooter: "Click = Explorer · Wheel/drag = zoom",
    queueCardTitle: "From Scan: {cnt} files ({gib} GiB)",
    queueStopTag: " · incomplete",
    queueDiskTag: " · saved",
    queueSearchPh: "Filter queue by path...",
    qSortAvg: "Sort: Slowest avg",
    qSortP5: "Sort: Slowest P5",
    qSortSizeDesc: "Sort: Largest",
    qSortSizeAsc: "Sort: Smallest",
    qSortPath: "Sort: Path A–Z",
    qBtnAll: "All",
    qBtnNone: "None",
    qBtnInvert: "Invert",
    qBtnRemoveUnchecked: "Remove unchecked",
    qEmpty: "Queue is empty. Run a smart Scan — it saves to ssd_gentle_refresh_queue.json.",
    qMetaFmt: "Selected: {sel} / {tot} files ({selG} / {totG} GiB)  |  Target: {tgt}  |  Threshold: {thr} MB/s  |  Saved on disk",
    qColTrigger: "Trigger",
    qColSize: "Size",
    qColPath: "Path (click = Explorer)",
    qRevealTitle: "Click to reveal file in Explorer",
    logAll: "All",
    logOk: "Refreshed",
    logWarn: "Warnings",
    logErr: "Errors",
    btnCopy: "Copy",
    btnClear: "Clear",
    histSearchPh: "Filter by path or status...",
    btnHistRefresh: "↻ Refresh",
    btnHistDelete: "Archive .jsonl",
    histCountFmt: "Shown {shown} / {tot}",
    hColTime: "Time",
    hColStatus: "Status",
    hColSize: "Size",
    hColSpeed: "Before → After",
    hColPath: "Path",
    modalCancel: "Cancel",
    modalContinue: "Continue",
    modalSave: "Save",
    saveProfTitle: "Save custom profile",
    saveProfBody: "Current settings (method, threshold, TBW, guards) will be saved to ssd_gentle_refresh_config.json.",
    saveProfPh: "e.g. Games D: quiet",
    delHistTitle: "Archive history (.jsonl)?",
    delHistBody: "Archive ssd_gentle_refresh_log.jsonl in the same folder? SQLite history will be preserved.",
    delHistBtn: "Archive",
    applyTitle: "Confirm live refresh (Refresh)",
    applyQueueTitle: "Confirm refresh from Scan queue",
    applyBtn: "Start Refresh",
    applyQueueBtn: "Refresh from Scan",
    spaceWarn: "Free-space warning: Only {f} GiB free on {d} (v1 Safe Replace needs space for a temporary .tmp copy).",
    yes: "YES",
    no: "NO",
    extraLineFmt: "Thermal guard: {th} | Auto-TRIM: {at}",
    qWarnStopped: "Note: Previous run/Scan did not finish — queue contains only captured/remaining items.",
    qWarnMethod: 'Note: Scan used method "{a}", Refresh is now set to "{b}".',
    qWarnTarget: "Note: The queue target ({a}) will be processed, not the current input ({b}).",
    qWarnAvgOnly: "AVG-ONLY mode: queued files with avg >= original threshold will be skipped (kept in queue).",
    qApplyBody: "Source: Scan queue ({sel} / {tot} selected files, {gib} GiB)\nTarget: {tgt}\nMethod: {method} | Order: {order}\nTBW limit: {tbw} GiB | Block: {blk} MiB\n{extra}\n\nEach file is re-verified before writing (existence, size, mtime, cloud, hardlinks).{warns}\n\nSave your work and close disk-heavy apps before starting.",
    applyModeFull: "FULL REFRESH (refreshes all matching files)",
    applyModeAvg: "SMART — average only (avg < {t} MB/s, P5 ignored)",
    applyModeSmart: "SMART (avg < {t} MB/s or P5 < 60%)",
    applyBody: "Target: {tgt}\nMethod: {method}\nSelection: {mode}\nSystem folders: {sys}\nMin size: {min} MiB | TBW limit: {tbw} GiB\n{extra}{space}\n\nSave your work and close disk-heavy apps before starting.",
    p5Off: "P5: off",
    p5Invalid: "invalid",
    csvRowsFmt: "CSV: {n} rows",
    cmpMatchedFmt: "Compare ({name}): matched {m} files  |  Baseline avg {ba} → Current avg {ca} MB/s ({s}{dm} MB/s, {s}{dp}%)  |  Improved: {imp} · Regressed: {reg}",
    cmpNoMatchFmt: "Compare ({name}): {tot} baseline points (no matching paths in current graph).",
    drvLocal: "Local drive",
    drvDisk: "Disk {n}",
    drvAlignWarn: "⚠ Align.",
    drvAlignWarnTitle: "Partition is not aligned to the physical sector boundary",
    drvTipBus: "Interface: {b}",
    drvTipPcie: "PCIe: {cur} (max {max} · {gts})",
    drvTipPcieSimple: "PCIe: {cur} ({gts})",
    drvTipUnaligned: "MISALIGNED (offset {o} B)",
    drvTipAligned: "aligned (offset {o} B)",
    drvTipSectors: "Sectors: {l} B log. / {p} B phys. ({f}) · {a}",
    drvTipSensors: " · Sensors: {s}",
    drvTipWarn: "warn {v}°C",
    drvTipCrit: "crit {v}°C",
    drvTipTemp: "Temp: {t}°C{lim}{sens}",
    drvTipTempNA: "Temp: unavailable (controller did not report a sensor; click Diag or try Admin)",
    drvTipType: "Media type: {m}",
    drvTipHealth: "S.M.A.R.T. health: {h}%{extra}",
    drvTipHealthNvmeMeta: " (wear {u}% · spare {s}%{thr})",
    drvTipSpareThr: ", threshold {t}%",
    drvTipRead: "Total read: {tb} TB",
    drvTipWrite: "Total written: {tb} TB",
    drvTipPoh: "Power-on: {h} h",
    drvTipCycles: "Power cycles: {c}",
    drvTipUnsafe: "Unsafe shutdowns: {u}",
    drvTipErr: "Media errors: {e}",
    drvTipErrLog: "Error log entries: {n}",
    drvTipCritWarn: "⚠ NVMe Critical Warning: {w}",
    drvTipSmartNA: "S.M.A.R.T.: unavailable (try Diag or Admin)",
    drvHealthTitle: "S.M.A.R.T. health: {h}%",
    modeEz: "Wizard",
    modeAdv: "Pro",
    modeEzTitle: "Simple mode (safe defaults)",
    modeAdvTitle: "Advanced mode (all controls)",
    ezSafeTitle: "Safe automatic defaults",
    ezSafeDesc: "Click a drive card above — EZ mode picks a matching profile automatically. Your Pro settings stay untouched.",
    ezPillTherm: "70 °C guard",
    ezPillBlk: "16 MiB block",
    toastEzAutoProf: "EZ: drive {d} → {p} profile ({s} MB/s).",
    toastEzHdd: "EZ: {d} is an HDD — profile was not auto-changed.",
    dtSecDev: "Device",
    dtSecSmart: "S.M.A.R.T. data",
    dtLblType: "Media type",
    dtLblBus: "Interface",
    dtLblPcie: "PCIe link",
    dtLblSec: "Sectors",
    dtLblAlign: "Alignment",
    dtLblTemp: "Temperature",
    dtLblSens: "Sensors",
    dtLblLim: "Limits",
    dtLblHealth: "Health",
    dtLblWear: "Wear used",
    dtLblSpare: "Spare",
    dtLblRead: "Total read",
    dtLblWrite: "Total written",
    dtLblPoh: "Power-on time",
    dtLblCycles: "Power cycles",
    dtLblUnsafe: "Unsafe shutdowns",
    dtLblErr: "Media errors",
    dtLblErrLog: "Error log entries",
    smartWarnCrit: "S.M.A.R.T. WARNING: NVMe Critical Warning {w} on {d} — back up data before Refresh!",
    smartWarnErr: "S.M.A.R.T. WARNING: Drive {d} reports media errors / reallocated sectors ({e}) — back up before Refresh!",
    smartWarnSpare: "S.M.A.R.T. WARNING: Drive {d} has low spare blocks ({s}%, threshold {t}%).",
    smartWarnHealth: "S.M.A.R.T. WARNING: Drive {d} has reduced health ({h}%) — consider backing up before heavy writes!",
    hddWarn: "HDD WARNING: Drive {d} reports rotational seek penalty (mechanical HDD) — this tool is designed for flash SSDs!",
    usbWarn: "USB note: External USB SSD {d} — v1 Safe Replace is recommended; TRIM may not pass through some USB bridges.",
    drvUsed: "Used {u} GiB ({p}%)",
    drvFree: "Free {f} GiB",
    toastPreset: "Profile applied.",
    toastProfSaved: 'Profile "{n}" saved.',
    toastProfLoaded: 'Profile "{n}" loaded.',
    toastProfPick: "Select a profile to delete.",
    toastProfDeleted: 'Profile "{n}" deleted.',
    toastProbeEst: "Estimate for {b}: threshold {s} MB/s (no suitable sample file found).",
    toastProbeOk: "Measured avg {m} MB/s ({n} files) → suggested threshold {s} MB/s.",
    toastProbeErr: "Threshold probe failed.",
    toastOpenFolderErr: "Could not open folder: {e}",
    toastRevealErr: "Cannot open file in Explorer.",
    toastNoUnchecked: "There are no unchecked items.",
    toastRemovedQ: "Removed {n} items from queue.",
    toastClearedQ: "Scan queue cleared.",
    toastStartErr: "Cannot start operation.",
    toastStartedQueue: "Started Refresh from Scan queue (no re-scan).",
    toastStartedApply: "Started Refresh.",
    toastStartedDry: "Started Scan.",
    toastTrimErr: "Cannot start TRIM.",
    toastTrimStarted: "Started TRIM on {d}",
    toastCopied: "Log copied to clipboard.",
    toastCopyErr: "Copy failed.",
    toastCopyEmpty: "Nothing to copy.",
    qTruncFmt: "  |  (showing first {shown} / {tot})",
    toastCsvLoadErr: "Failed to load CSV.",
    toastCsvLoaded: "Baseline CSV loaded: {n}",
    toastCsvSaved: "CSV saved: {p}",
    toastCsvErr: "CSV export failed.",
    toastPngNoData: "No data in graph.",
    toastPngSaved: "PNG saved: {p}",
    toastPngErr: "PNG save failed.",
    toastHistErr: "Cannot load history: {e}",
    toastHistDelErr: "Failed to archive history.",
    toastLang: "Language switched to English.",
    helpHtml: `
      <div class="help-note">
        <strong>Note on post-refresh speeds (SLC / DRAM cache):</strong>
        Numbers shown immediately after rewriting/moving often benefit from freshly written data still sitting in the SSD's fast SLC or DRAM cache. SSD firmware controls the physical placement of data. Verify steady-state speed with a later Scan (after TRIM and a reboot) using <strong>Compare CSV</strong>.
      </div>
      <div class="help-card">
        <h3>Recommended workflow</h3>
        <ul>
          <li>For system drive <code>C:\\</code> and <code>TRIM</code>, run the app as Administrator (green <strong>Administrator</strong> badge in the top bar).</li>
          <li>Always run <strong>Scan</strong> first and review the <strong>Measurement Graph</strong>. Cold files are saved persistently to <code>ssd_gentle_refresh_queue.json</code> and shown in the <strong>Queue</strong> tab.</li>
          <li>In the <strong>Queue</strong> tab, filter, sort (e.g. slowest first), and uncheck any files you do not want to refresh right now.</li>
          <li>Switch to <strong>Refresh</strong> and keep <strong>From Scan</strong> enabled — only selected cold files will be refreshed without re-scanning the drive.</li>
          <li>Close game launchers, browsers, and disk-heavy apps before <strong>Refresh</strong>. The physical-disk lock also blocks running two instances on the same SSD (e.g. <code>C:\\</code> and <code>D:\\</code> on <code>Disk 0</code>).</li>
<li>v9.19 · The 512-region NTFS heatmap (plus files &amp; trends) lives in the <strong>Heatmap</strong> tab right next to Measurement Graph. Open SSD Lab in the header for settings, history/SMART, schedules, recovery and help. <strong>v4 System Safe</strong> is now directly in the Method dropdown; together with experimental block selection it requires a new Scan. Back up your files before Refresh.</li>
<li>v1–v3 load editable switches. v4 locks safeguards including SMART and exclusions and disables Full Refresh, Auto-TRIM and bypassing history. Defaults resets settings to Scan and disables scheduling.</li>
          <li>Use <strong>v1 Safe Replace</strong> for game/data drives, <strong>v2 System Hybrid</strong> for general <code>C:\\</code>, <strong>v3 Pure NTFS Move</strong> for direct cluster move, or <strong>v4 System Safe</strong> for strict OS protection. Run <strong>TRIM (defrag /L)</strong> (or enable <strong>Auto-TRIM</strong>) afterwards.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>Scan all files · read only</h3><p>Use the separate button under Run mode in Pro. It reads accessible files without regular filters. Hard links are counted once. Export CSV lists skipped entries. Finishing does not guarantee full coverage. The queue stays unchanged. Run a regular Scan before Refresh.</p><h3>Scan scope</h3><p>Scan measures eligible files. The ratio compares measured bytes with space used at startup, not job progress. SSD Lab → Latency and LBA → Whole partition reads all logical blocks in the selected partition including free space. Whole disk also includes other partitions. Both require administrator rights and leave the refresh queue untouched.</p><h3>Pro v14.0</h3><p>Updates can create a stable copy and shortcuts. Close other instances and run without elevation before installing. Backups are stored under sgr20.update-… next to the EXE. Select V1–V4 on the left. Choose V4 before scanning. Sections remember their state and locks mark fixed settings. Updates next to Defaults opens SSD Lab and checks GitHub. Downloading requires a separate click.</p>
<h3>New in v9.6–v14.0 Preview</h3>
        <ul>
          <li><strong>10.3</strong> The wizard uses active PCIe generation and width even on the V4 system volume. Scan and Quick Scan resolve folders to volumes. Gen1–5 ×4 thresholds are 400, 800, 1500, 2500 and 3500 MB/s. Narrow links may lower them. SATA, ATA and USB use 250 MB/s. Missing generation uses 1500 MB/s, missing width uses the generation default. Review fallback values in Pro.</li>
          <li><strong>10.2</strong> SSD Lab → Latency and LBA. Whole-device testing is read only.</li>
          <li><strong>10.0.1</strong> V1–V4 check queued file and volume identity. Scan again for entries without an ID.</li>
          <li><strong>10.0</strong> Account-free updates in SSD Lab. Startup checks are optional and off by default.</li>
          <li><strong>9.19.11</strong> Separate SMART faults from missing readings, count locked files separately and look ahead for contiguous space.</li>
          <li><strong>9.19.10</strong> V4 checks queue age, SMART and maintenance before confirmation. Reboot checks work independently.</li>
          <li><strong>9.19.9</strong> V3 uses NTFS Move only. V2, V3 and V4 share file and volume identity checks, file locking and per-request write budget enforcement. Enabling SHA requires a complete read before relocation. Confirmed hash mismatches and serious read errors stop further writes and Auto-TRIM. Retry locked files, Prefer contiguous moves and Verify cluster relocation default to on in V3. Temporary sharing violations are retried once. Pending SHA checks can be completed in SSD Lab without rewriting data. Verification checks NTFS locations only. It cannot determine NAND placement. Preferring contiguous runs does not guarantee fewer fragments. Rescan legacy queues without file identities. Interrupted moves record completed logical ranges. On a subsequent V3 run the application checks identity, SHA, ranges and the current NTFS mapping before resuming. If the checkpoint is unverifiable, rescan and inspect the file. Ignore history with a newly scanned queue allows restarting the operation from scratch, potentially increasing writes. Pending SHA verification still takes priority.</li>
          <li><strong>9.19.8</strong> V2 keeps V1 Replace for regular data and NTFS Move for system paths and hard links. If Move is unavailable only ordinary data is processed. Existing queue entries requiring Move are retained. Run as administrator on local NTFS for Move. “Retry locked files” defaults to on in V2. Temporary sharing conflicts get one more attempt at the end of Refresh. After a successful move only reading and SHA-256 are retried. Use “Finish verification” in the SSD Lab recovery list to check pending files without rewriting them. Run Scan again if file identity changes. V2 checks file identity, timestamp, size, actual extents and remaining write budget before issuing moves. With SHA enabled a complete input hash is required. CRC errors, serious I/O errors or confirmed hash mismatches stop the run and prevent Auto-TRIM. Check disk health and backups before another run. Results and HTML reports distinguish methods and pending checks. Fallback and second-pass counts overlap other rows. The budget tracks logical operations requested by the program.</li>
          <li><strong>9.19.7</strong> V1 restores timestamps and attributes under the verification lock and checks creation time, modification time and managed attributes before deleting the backup. On failure it reports a conflict and keeps available copies. History uses the verified modification time. ReplaceFileW no longer ignores permission merge errors. This also applies to the replace step in hybrid mode.</li>
          <li><strong>v9.19.2</strong> Refresh methods renumbered intuitively to <code>v1–v4</code> and <strong>System Safe</strong> moved from <em>SSD Lab</em> into the Method dropdown as <strong>v4 System Safe</strong>.</li>
      <li><strong>v9.19.1</strong> <em>Diagnostics only</em> mode now visibly disables <code>Refresh</code>, <code>TRIM</code>, <code>Auto-TRIM</code>, and <code>+ TMP / + BAK</code>. UI labels renamed from <code>DRY-RUN</code> / <code>APPLY</code> to <code>Scan</code> / <code>Refresh</code>.</li>
      <li><strong>v9.19</strong> The destination is verified after replacement. Check the logged paths if a conflict occurs. Backup directories are excluded.</li>
          <li><strong>Isolated backup &amp; handle-bound cleanup (v9.18):</strong> <code>ReplaceFileW</code> backup lives in an exclusive per-operation directory created with <code>os.mkdir</code>, is verified (<code>GetFileInformationByHandle</code> + <code>SHA-256</code>) and deleted on the very same handle (<code>FILE_SHARE_READ</code> + <code>SetFileInformationByHandle(FileDispositionInfo)</code>) with no close-then-delete window; <code>1176</code>/<code>1177</code> recovery collisions keep the verified <code>.tmp</code> intact; bytes written before any conflict/error count toward the <code>TBW</code> budget in one place; incomplete scans preserve the saved queue even when partial hits exist; manual/auto <code>TRIM</code> thread-start failures cleanly reset running state and release locks.</li>
      <li><strong>Cryptographic audit closure (v9.17):</strong> before deleting the <code>.ssdrefresh.bak</code> backup after <code>ReplaceFileW</code>, its contents are verified via <code>SHA-256</code> under a <code>FILE_SHARE_READ</code> handle; <code>unknown</code>/<code>missing</code> backup state or mismatch keeps both versions and raises <code>ReplaceConflictError</code> (CSV <code>conflict_post_replace</code>); <code>1176</code>/<code>1177</code> recovery uses <code>os.rename</code> (never overwrites a newly created target); worker &amp; <code>TRIM</code> publication/start execute under a single lock checking <code>_closing</code> (while <code>_shutdown_graceful</code> also waits on <code>_starting</code>); unreadable child folders are tracked to prevent wiping saved queues.</li>
          <li><strong>Audit closure (v9.16):</strong> defined <code>ERROR_FILE_EXISTS = 80</code>, unique <code>lpBackupFileName</code> passed to <code>ReplaceFileW</code> (preserves even last-window concurrent edits on disk and reports conflict), cluster-aligned TBW budget check on direct <code>NTFS Move</code>, folder-mount volume guard preventing host-drive <code>Move</code>/<code>TRIM</code>/telemetry, <code>_closing</code> re-check under lock before spawning worker (and deferred close while worker alive), fixed double-counted cooldown on partial <code>Move</code>, and propagated root <code>os.scandir</code> errors so saved queues are never wiped.</li>
          <li><strong>Regression audit P0–P2 (v9.15):</strong> unique <code>.tmp</code> with <code>CREATE_NEW</code> (never overwrites or deletes foreign <code>.tmp</code>), re-check source identity/size/links before every <code>ReplaceFileW</code> attempt, recompute TBW before hybrid fallback, separate post-Replace <code>lstat</code> from replacement, unified drive letter from <code>real_root</code> for Move/thermal/Auto-TRIM, keep <code>_shutdown_done</code> false while worker is alive, mid-file SLC/thermal pauses on huge files, preserve saved target path on startup, fix <code>vol_ctx=None</code> log crash, guard queue against OneDrive skip / scan errors, count moved bytes on Stop during post-Move SHA, guard <code>OverflowError</code> on TBW limits, and refine <code>ReplaceFileW 1177</code> / <code>TRIM</code> stop messages.</li>
          <li><strong>Full stability &amp; compatibility audit (v9.14):</strong> filesystem detection (<code>NTFS</code>/<code>ReFS</code>/<code>exFAT</code>/<code>FAT32</code>), safe <code>hybrid</code> → <code>replace</code> fallback without Admin/on non-NTFS, <code>SetErrorMode</code>, stricter controller IOCTL probes + ATA status checks + Admin <code>GENERIC_READ|WRITE</code> for SATA/USB SMART, <code>Global\</code> mutex DACL &amp; timeout fix, read-only install fallback to <code>%LOCALAPPDATA%</code>, per-instance WebView2 folder, <code>MessageBoxW</code> if WebView2 Runtime is missing, PID-scoped <code>EnumWindows</code>, dropped per-chunk <code>WRITE_THROUGH</code> FUA storms, symlink TOCTOU/cloud/ReFS guards, and graph <code>Infinity</code> loop protection.</li>
          <li><strong>EZ / Pro mode &amp; upgrades (v9.13):</strong> top-bar <code>EZ | Pro</code> switcher (persisted in <code>config.json</code>), auto-profile on drive-card click in <code>EZ</code> mode, instant styled S.M.A.R.T. hover popover replacing slow native Windows <code>title</code>, true kernel <code>Global\\SSDGentleRefresh_Disk_&lt;N&gt;</code> mutex (<code>CreateMutexW</code> with <code>Local\\</code> fallback), and S.M.A.R.T. health warnings before <code>APPLY</code>.</li>
          <li><strong>Thermal guard toggle fix (v9.12):</strong> fixed an HTML5 bug on the <em>Thermal guard</em> row (two <code>&lt;input&gt;</code> elements inside one implicit <code>&lt;label&gt;</code> routed clicks on the switch and text to the <code>70</code> °C box instead of toggling the switch). When turned off, status now reads purely <code>SLC pause</code>.</li>
          <li><strong>S.M.A.R.T. health &amp; stats (v9.11):</strong> each drive card shows a color-coded health pill (<code>♥ %</code>) and hovering displays total read/written (<code>TB</code>), power-on hours, power cycles, unsafe shutdowns, spare %, and media errors (NVMe Log <code>0x02</code> + selected SATA/USB attributes).</li>
          <li><strong>v9.10 fixes:</strong> native Win32 clipboard copy (works in WebView2), <code>100%</code> progress bar completion for <code>approx</code>/<code>indeterminate</code>/<code>TRIM</code>, theme persistence in <code>config.json</code>, OneDrive subfolder check, PNG/CSV/<code>.jsonl</code> validation, and disabling queue/history actions while running.</li>
          <li><strong>Universal SSD Support Pack (v9.9):</strong> NVMe Gen3/4/5, SATA/AHCI (<code>SMART_RCV_DRIVE_DATA</code> + <code>ATA_PASS_THROUGH</code>), USB/external SSDs (<code>SAT-16</code>), <code>SSD</code> vs <code>HDD</code> detection, NVMe health (wear %, spare %, TBW, media errors), <code>Gen3</code>/<code>SATA</code> presets, and the <strong>Diag</strong> copyable report button.</li>
          <li><strong>CS / EN language switcher</strong> in the top bar — translates the UI, help, graph, dialogs, and operation log (persisted in <code>ssd_gentle_refresh_config.json</code>).</li>
          <li><strong>NVMe Thermal guard</strong> (default 70 °C, 10 °C hysteresis) — runs in addition to the regular 10s SLC pause every 32 GiB (which always remains active).</li>
          <li><strong>Persistent queue, custom profiles, Compare CSV, graph X-zoom (wheel/drag) &amp; click point → Explorer, Auto threshold probe, Auto-TRIM</strong>.</li>
          <li><strong>Audited v8.6 engine:</strong> preserves extended NTFS attributes, safe <code>ReplaceFileW 1175/1176/1177</code> recovery, strict hardlink blocking in pure <code>V1</code>, long paths &gt; 260 chars, and cancellable <code>defrag /L</code>.</li>
        </ul>
      </div>
      <div class="help-card">
        <h3>What even v14.0 cannot move on live C:\\</h3>
        <ul>
          <li><code>pagefile.sys</code>, <code>hiberfil.sys</code>, <code>swapfile.sys</code> and fixed NTFS metadata (<code>$MFT</code>, <code>$Boot</code>, <code>$LogFile</code>, VSS).</li>
          <li>Resident mini-files (&lt; ~700 B inside <code>$MFT</code>), NTFS-compressed, sparse, and EFS-encrypted files.</li>
          <li>The hidden EFI boot partition (FAT32 outside C:\\).</li>
        </ul>
      </div>`,
  },
};

const state = {
  ready: false,
  lang: "cs",
  applyMode: false,
  useDryQueue: false,
  dryQueue: { count: 0, selected_count: 0, total_bytes: 0, selected_bytes: 0, target: "", threshold: 0, method: "", ts: "", stopped: false, persisted: false },
  dryQueueVer: -1,
  queueItems: [],
  customProfiles: {},
  compareData: null,
  lastDrives: [],
  lastInitInfo: null,
  lastStats: null,
  lastProgress: null,
  lastCsvRows: 0,
  zoom: null,
  dragZoom: null,
  saveCfgTimer: null,
  running: false,
  paused: false,
  theme: "dark",
  uiMode: "advanced",
  graphVer: -1,
  points: [],
  threshold: 1000,
  avgOnly: false,
  targetLabel: "",
  summary: {},
  renderedPts: [],
  plotBox: { x0: 70, y0: 26, x1: 600, y1: 300 },
  logFilter: "all",
  logs: [],
  historyRows: [],
  historyTotal: 0,
  historyLoaded: false,
  prevJobKind: "",
  modalResolve: null,
  pollTimer: null,
  telemetryTimer: null,
};

function t(key, vars = null) {
  const dict = I18N[state.lang] || I18N.cs;
  let s = (dict[key] !== undefined ? dict[key] : I18N.cs[key]) ?? key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      s = s.replaceAll(`{${k}}`, String(v));
    }
  }
  return s;
}

function numLoc() { return state.lang === "en" ? "en-US" : "cs-CZ"; }
function $(id) { return document.getElementById(id); }

function escapeHtml(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function shortenPath(p, maxLen = 56) {
  if (!p || p.length <= maxLen) return p || "";
  return p.slice(0, 22) + "..." + p.slice(-(maxLen - 25));
}

function niceStep(maxVal, targetTicks = 6) {
  if (!Number.isFinite(maxVal) || maxVal <= 0) return 100;
  const raw = maxVal / Math.max(1, targetTicks);
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / mag;
  let nice = 10;
  if (norm <= 1) nice = 1;
  else if (norm <= 2) nice = 2;
  else if (norm <= 2.5) nice = 2.5;
  else if (norm <= 5) nice = 5;
  return nice * mag;
}

function renderAdminBadge() {
  const info = state.lastInitInfo;
  if (!info) return;
  const adm = $("adminBadge");
  if (info.admin) {
    adm.className = "badge ok";
    adm.innerHTML = `<span class="dot"></span>${escapeHtml(t("admin"))}`;
    const bkp = info.privileges.SeBackupPrivilege ? "OK" : t("noShort");
    const vol = info.privileges.SeManageVolumePrivilege ? "OK" : t("noShort");
    const pb = $("privBadge");
    pb.style.display = "inline-flex";
    pb.className = (bkp === "OK" && vol === "OK") ? "badge ok" : "badge warn";
    pb.textContent = `${lx('Záloha','Backup')} ${bkp} · ${lx('Svazek','Volume')} ${vol}`;
  } else {
    adm.className = "badge warn";
    adm.innerHTML = `<span class="dot"></span>${escapeHtml(t("stdUser"))}`;
  }
}

function renderHelp() {
  const el = $("helpContent");
  if (el) el.innerHTML = t("helpHtml");
}

// The guide presents the existing EZ policy. Only onStartClick can submit a job.
const wiz={cap:120,step:0,busy:false,scan:null,result:null,approved:false,scope:'',version:-1,stamp:'',estimate:null};
// Wizard-specific view state. Saved reports are read-only and never enter wiz.scan.
function wReset(){
 Object.assign(wiz,{reference:null,check:null,readyCheck:null,step:0,scan:null,result:null,estimate:null,approved:false,stamp:'',live:'',effect:null,details:'',maps:null,version:-1,started:'',progress:'',probe:null,scope:'',guid:null})
}
function wInvalidate(){
 if(!state.running&&!wiz.busy&&wiz.scan&&wiz.version!==state.dryQueueVer){wReset();return}
 if(!state.running&&wiz.scope&&(wiz.scope!==wScope()||(state.ezVolume?.guid&&wiz.guid&&wiz.guid!==state.ezVolume.guid)))wReset()
}
function wRefresh(){wiz.stamp='';wPaint()}
function wGib(bytes){return Number.isFinite(bytes)?(bytes/2**30).toFixed(2)+' GiB':'—'}
function wDetails(title,body){return '<details class="wExplain"><summary>'+title+'</summary>'+body+'</details>'}
function wCoverage(a,target){
 const skipped=[['small','Pod minimem','Below minimum'],['cloud','Cloud / offline','Cloud / offline'],['hard','Pevné odkazy','Hard links'],['reserved','Rezervované','Reserved'],['unsupported','Atributy','Attributes'],['filter','Filtry / odložené','Filtered / deferred'],['locked','Neúspěšná čtení','Failed reads'],['system','Systémové složky','System folders'],['onedrive','Složky OneDrive','OneDrive folders'],['links','Přesměrované složky','Redirected folders']];
 let count=0;
 const parts=skipped.map(([key,cs,en])=>{const n=a['skip_'+key+'_items']||0;count+=n;return n?'<div>'+lx(cs,en)+' · '+xe(n)+'</div>':''}).join('');
 const used=a.used_snapshot_bytes||(state.running?state.lastProgress?.used_bytes:0);
 const share=used>0&&/^[a-z]:[\\]?$/i.test(target)&&!gameRoot?'<p>'+lx('Změřeno vůči obsazenému místu','Measured relative to used volume space')+' · '+(100*(a.scanned_bytes||0)/used).toFixed(1)+' % ('+wGib(used)+')</p>':'';
 const measured=!state.running&&a.enumerated_bytes>0?'<p>'+lx('Podíl přečtených bajtů po vstupních filtrech','Measured share of bytes passing initial filters')+' · '+(100*(a.scanned_bytes||0)/a.enumerated_bytes).toFixed(1)+' % · '+wGib(a.enumerated_bytes)+'</p>':'';
 return measured+share+wDetails(lx('Změřené soubory','Measured files')+' · '+xe(a.scanned_files||0)+' / '+lx('Vynechání','Skips')+' · '+count,parts+'<p>'+lx('Počítáme i celé složky a neúspěšné pokusy. Dokončení průchodu neznamená přečtení celého disku.','Includes skipped folders and failed attempts. Completing the pass does not mean every byte was read.')+'</p>')
}
function wChecklist(d,write){
 const L=lx,v=state.ezVolume,m=v?.system||xo.selective;
 const ok=d?.guid===v?.guid&&!!d?.guid&&!d.error;
 const rows=[],row=(title,value,status)=>rows.push('<div><span>'+title+'</span><b class="'+(status===true?'wGood':status===false?'wBad':'')+'">'+xe(value)+'</b></div>');
 const yes=L('Ano','Yes'),no=L('Ne','No'),unknown=L('Neověřeno','Unknown');
 row(L('Svazek','Volume'),ok?L('Ověřen','Verified'):unknown,ok||null);
 row('SMART',!ok||d.smart==='unknown'?unknown:d.smart==='alarm'?L('Alarm','Alert'):d.smart==='warning'?L('Opotřebení','Wear warning'):L('Bez alarmu','No alert'),ok&&d.smart!=='unknown'?d.smart==='ok':null);
 row(L('Teplota při kontrole','Temperature at check'),ok&&d.temp>0?d.temp+' °C':unknown,ok&&d.temp>0?d.temp<(write?70:60):null);
 row(L('Blokace zápisu','Write hold'),ok?d.hold||no:unknown,ok?!d.hold:null);
 if(m){row('NTFS',ok?(d.ntfs?yes:no):unknown,ok?d.ntfs:null);row(L('Správce','Administrator'),state.lastInitInfo?.admin?yes:no,!!state.lastInitInfo?.admin)}
 row(L('Volné místo','Free space'),ok?wGib(d.free):unknown,d?.space);
 if(write){
  row(L('Limit zápisu','Write limit'),wGib(wiz.estimate.bytes)+' / '+wiz.cap+' GiB',wiz.estimate.bytes<=wiz.cap*2**30);
  row('SHA-256',L('Při obnově','During refresh'),null);
 }
 if(gameRoot)row('Steam / launcher',d?.game===true?L('Bez zjištěného konfliktu','No conflict detected'):d?.game===false?L('Zavři hru a launcher, ověř aktualizace','Close the game and launcher, check updates'):unknown,d?.game);
 return '<div class="wChecks">'+rows.join('')+'</div>'
}
async function wCheck(version=null){
 const v=state.ezVolume,scope=wScope();
 if(!v?.guid||!api12().wizard_check)return;
 const d=await api12().wizard_check(v.target,v.guid,version,gameState());
 if(scope!==wScope()||state.ezVolume?.guid!==v.guid||version!==null&&state.dryQueueVer!==version)return;
 return d
}
async function wRecheck(){
 if(wiz.busy||state.running||!wiz.estimate)return;
 wiz.approved=false;wiz.busy=true;wRefresh();
 try{const check=await wCheck(wiz.version);wiz.check=check||{error:'Target'}}
 catch(e){wiz.check={error:String(e)};showToast(String(e),'err')}
 finally{wiz.busy=false;wRefresh()}
}
async function wReady(){
 try{const check=await wCheck();if(check&&wiz.step===0&&!state.running){wiz.readyCheck=check;wRefresh()}}catch(e){showToast(String(e),'err')}
}
function wDialog(title,html,actions){
 return new Promise(resolve=>{
 const dlg=document.createElement('dialog');dlg.className='wDialog';dlg.innerHTML='<h3>'+xe(title)+'</h3>'+html+'<div class="wTools"></div>';
 for(const [label,key] of actions){const b=document.createElement('button');b.className='btn';b.textContent=label;b.onclick=()=>dlg.close(key);dlg.lastChild.append(b)}
 dlg.onclose=()=>{resolve(dlg.returnValue);dlg.remove()};document.body.appendChild(dlg);dlg.showModal()})
}
async function wHistory(){
 try{
 const h=await api12().wizard_history();
 if(!h?.id)return showToast(h?.error||lx('Žádný uložený Scan','No saved scan'),'warn');
 const s=h.stats;
 const a=await wDialog(lx('Poslední Scan · jen čtení','Last scan · read only'),'<p>'+xe(h.target)+' · '+xe(new Date(h.ts*1000).toLocaleString())+'</p><p>'+xe(h.status)+' · '+wGib(s.scanned_bytes)+' · '+lx('Pomalé','Slow')+' '+xe(s.cold_files||0)+'</p><p>'+lx('Pro nový plán zopakuj měření.','Repeat the scan to create a new plan.')+(h.game?.game_root?' · '+lx('Herní výběr','Game selection'):'')+'</p>',[[lx('Zavřít','Close'),'close'],['HTML','export'],[lx('Nastavit cíl','Use target'),'target']]);
 if(a==='export')await wExport(h.id);
 if(a==='target'&&!state.running&&!wiz.busy){wReset();selectDrive(h.target);if(h.game?.game_root){restoreGames(h.game);highlightActiveDrive();scheduleSaveConfig()}}
 }catch(e){showToast(String(e),'err')}
}
async function wExport(id){
 try{const res=await api12().lab_export(id);await wDialog('HTML','<p>'+xe(res?.error||res||'—')+'</p>',[['OK','ok']])}catch(e){showToast(String(e),'err')}
}
async function wCalibrate(cfg,preview=false){
 const L=lx,scope=wScope(),api=api12(),baseline=cfg.threshold;
 const valid=()=>!state.running&&!state.applyMode&&state.uiMode==='ez'&&scope===wScope()&&state.ezVolume?.guid===cfg.ez_guid&&xo.calibrate12;
 for(;;){
 if(!valid())return null;
 wiz.progress=L('Ověřuji zařízení a SMART…','Checking device and SMART…');wRefresh();
 let polling=false;
 const timer=setInterval(async()=>{
 if(polling||!api.wizard_progress)return;polling=true;
 try{const s=await api.wizard_progress();if(!wiz.progress||!valid())return;
 if(s.stage==='files')wiz.progress=L('Hledám vhodné soubory…','Finding eligible files…');
 if(s.stage==='read')wiz.progress=L('Měřím vzorek','Sampling')+' · '+s.count+' / '+s.goal;
 wPaint()}catch{}finally{polling=false}
 },250);
 let p;try{p=await api.measure131(cfg,baseline)}finally{clearInterval(timer);wiz.progress=''}
 if(!valid())return null;
 const profile=ezProfile(state.ezVolume);
 const detail=result131(p)+' · '+L('Výchozí hodnota','Initial value')+' '+baseline+' MB/s · '+profile.label;
 if(p?.ok&&p.guid===cfg.ez_guid){wiz.live=detail;return p}
 if(p?.ok||['changed','io','smart'].includes(p?.reason)){
 showToast(p?.error||result131(p?.ok?{reason:'changed'}:p),'err');return null
 }
 wiz.live=detail;
 if(p?.reason!=='hot')return p;
 const action=await wDialog(L('Kalibrace vyžaduje méně než 60 °C','Calibration requires below 60 °C'),'<p>'+xe(detail)+'</p><p>'+L('Limit obnovy je samostatný (70 °C). Čekání skončí nejpozději za 5 minut.','The refresh limit is separate (70 °C). Waiting stops after five minutes.')+'</p>',[[L('Zrušit','Cancel'),'cancel'],[L('Počkat na ochlazení','Wait for cooling'),'wait'],[L('Přeměřit','Retry'),'retry'],...(preview?[]:[[L('Pokračovat bez kalibrace','Continue without calibration'),'fallback']])]);
 if(!valid())return null;
 if(action==='fallback'){wiz.live=detail+' · '+L('Použit původní práh','Original threshold used');return p}
 if(action==='retry')continue;
 if(action!=='wait')return null;
 const until=Date.now()+300000;wiz.waiting=true;
 try{
 while(valid()&&wiz.waiting){
 if(Date.now()>until){showToast(L('Čekání vypršelo','Wait timed out'),'warn');return null}
 const d=await wCheck();if(!wiz.waiting||!valid())return null;
 if(!d?.temp||d.smart==='alarm')throw Error(L('Ověř teplotu a SMART','Check temperature and SMART'));
 if(d.temp<60)break;
 wiz.progress=L('Čekám na ochlazení','Waiting for cooling')+' · '+d.temp+' °C';wRefresh();
 for(let i=0;i<20&&wiz.waiting&&valid();i++)await new Promise(r=>setTimeout(r,500))
 }
 if(!wiz.waiting)return null
 }finally{wiz.waiting=false;wiz.progress=''}
 }
}
async function wPreview(){
 if(wiz.busy||state.running||!xo.calibrate12)return;
 wiz.busy=true;wiz.probe=null;
 try{setMode(false);const c=collectConfig();labPolicy(c);if(await wCalibrate(c,true))wiz.probe=wiz.live}
 catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wRefresh()}
}
function wSelection(r){
 const L=lx,p=r.selection;
 if(!p)return '';
 const over=p.cost>wiz.cap*2**30;
 const rows=(r.items||[]).map(c=>'<div class="wEntry"><b>'+xe(c.path)+'</b><br>AVG '+xe(c.avg??'—')+' · P5 '+xe(c.p5??'—')+' MB/s · '+wGib(c.cost)+'</div>').join('');
 return (over?'<p class="wBad">'+L('Nad limitem. Zvyš limit nebo spusť Scan menší složky. Výběr se nezkrátí.','Above cap. Raise the cap or scan a smaller folder. The selection will not be trimmed.')+'</p>':'')+
 xbtn(L('Zkontrolovat obnovu','Review refresh')+' · '+wGib(p.cost),'wChoose()','btn btn-primary',over||!p.count||wiz.busy)+
 (p.estimated?'<p>'+L('Odhad úspory na čtení při dosažení prahu AVG','Estimated saving per read at the AVG threshold')+' · '+p.seconds.toFixed(2)+' s ('+p.estimated+'/'+p.count+')</p>':'')+
 wDetails(L('Soubory · náhled ','File preview · ')+r.items.length+' / '+r.count,'<div class="wFiles">'+rows+'</div>')
}
function wCap(value){
 const n=Number(value);
 if(Number.isInteger(n)&&n>=1&&n<=120&&!wiz.busy){wiz.cap=n;wiz.approved=false;wiz.estimate=null}
 wRefresh()
}
function wMaps(panels){
 if(!panels?.[2]?.some(Boolean))return '';
 const L=lx;
 return wDetails(L('Heatmapa · před a po','Heatmap · before and after'),panels.map((cells,i)=>{
 let bar='';
 for(let k=0;k<cells.length;k+=4){
 const part=cells.slice(k,k+4).filter(c=>c&&Number.isFinite(c[0])&&c[2]>0);
 const value=part.length?part.reduce((a,c)=>a+c[0]*c[2],0)/part.reduce((a,c)=>a+c[2],0):null;
 const color=value==null?'var(--border)':i===2?(value>0?'var(--green)':value<0?'#ec625c':'#8291a4'):'hsl('+Math.max(0,125-1.25*value)+' 64% 46%)';
 bar+='<i style="background:'+color+'" title="'+(value==null?'—':value.toFixed(1)+(i===2?' pp':' %'))+'"></i>'
 }
 return [L('Před','Before'),L('Po','After'),L('Pokles podílu pomalých dat','Drop in slow share')][i]+'<div class="wMiniMap">'+bar+'</div>'
 }).join('')+'<p>'+L('Původní polohy spárovaných bloků. Zelená ve rozdílu znamená zlepšení, červená zhoršení. Bez vzorku je buňka prázdná.','Matched blocks at original positions. Green in the difference means improvement, red regression. Empty cells have no sample.')+'</p>')
}

function wScope(){return JSON.stringify([$('targetInput').value.trim(),gameState(),!!xo.selective,xo.min_age||0,xo.exclude||'',!!xo.adaptive,!!xo.calibrate12])}
function wPage(n){wInvalidate();if((n===2&&!wiz.scan)||(n===3&&!wiz.estimate)||(n===4&&!wiz.result))n=0;wiz.step=n;wiz.approved=false;wiz.stamp='';wPaint();$('guide13').scrollTop=0}
function wPro(tab){setUiMode('advanced');switchTab(tab)}
function wLab(n){if(!$('lab20').open)$('lab20').showModal();xrender(n)}
function wMethod(v){
 const c=collectConfig();labPolicy(c);
 const m=c.method;
 const reasons={
 safe:lx('Na systémovém svazku průvodce používá jen chráněný přesun NTFS. Obnova vyžaduje správce, SMART a kontrolu SHA-256.','The system volume uses protected NTFS moves only. Refresh needs administrator rights, SMART and SHA-256.'),
 replace:lx('Datový svazek. Kopie se ověří pomocí SHA-256 před nahrazením původního souboru. Počítej s místem pro kopii.','Data volume. The copy is checked with SHA-256 before replacement. Allow space for the copy.'),
 move:lx('Přesun clusterů NTFS vyžaduje správce. Při blokové obnově se přesouvají jen potvrzené pomalé úseky.','NTFS cluster moves require administrator rights. Block refresh moves only confirmed slow ranges.'),
 hybrid:lx('Hybrid vychází z metody uložené ve frontě.','Hybrid follows the saved queue method.')};
 return [({safe:'V4 · System Safe',replace:'V1 · Replace',move:'V3 · NTFS Move',hybrid:'V2 · Hybrid'})[m],reasons[m],m]
}
function wBlock(){
 const r=wiz.scan,v=state.ezVolume,q=state.dryQueue;
 if(wiz.step===3&&(wiz.check?.error||wiz.check?.hold||wiz.check?.smart==='alarm'||wiz.check?.space===false||wiz.check?.game===false||wiz.check?.temp>=70||((v?.system||xo.selective)&&(wiz.check?.ntfs===false||wiz.check?.smart==='unknown'))))
 return lx('Obnovu nelze potvrdit. Prověř kontroly výše.','Cannot confirm refresh. Review the checks above.');
 if(!r||!v?.guid||v.error||v.target!==$('targetInput').value.trim()||wiz.scope!==wScope()||wiz.guid!==v.guid||wiz.version!==state.dryQueueVer)
 return lx('Cíl nebo fronta se změnily. Spusť nový Scan.','Target or queue changed. Run a fresh scan.');
 if(xo.diagnostic)return lx('Jen diagnostika · zápis je vypnutý.','Diagnostics only · writes disabled.');
 if(r.warning||r.stats?.errors||q?.stopped||q?.save_error)return lx('Varování, chyba nebo přerušený Scan. Zkontroluj protokol a stav disku před další prací.','Warning, error or incomplete scan. Review the log and drive health first.');
 if(r.count===0&&!r.stats?.scanned_files)return lx('Bez změřených souborů. Zkontroluj výluky a minimální velikost.','No files measured. Check exclusions and minimum file size.');
 if(!r.count)return lx('Žádný kandidát. Obnova není potřeba.','No candidates. No refresh needed.');
 if(!ezQueueMatches(v.target)||q.full4)return lx('Žádná vhodná fronta pro obnovu.','No eligible refresh queue.');
 if((v.system||xo.selective||q.safe||q.method==='move')&&!state.lastInitInfo?.admin)return lx('Pro NTFS Move je potřeba spustit aplikaci jako správce a zopakovat Scan.','Restart as administrator and repeat Scan for NTFS Move.');
 return ''
}
async function wChoose(){
 if(wiz.busy||state.running||wBlock()||queueBusy())return;
 wiz.busy=true;wiz.check=null;wiz.estimate=null;wPaint();
 try{
 const r=await api12().review_result('all',wiz.version,wiz.cap);
 if(!r.queue||r.id!==wiz.scan.id)throw Error(r.error||'Scan changed');
 syncDryQueue(r.queue,r.version);wiz.version=r.version;
 if(wBlock()||!r.queue.selected_count)throw Error(wBlock()||lx('Prázdný výběr','Empty selection'));
 const estimate=await api12().lab_estimate();
 const checked=await wCheck(wiz.version);
 if(wBlock()||!Number.isFinite(estimate.bytes))throw Error(wBlock()||'Queue changed');
 if(!checked||checked.error||checked.version!==wiz.version||checked.guid!==wiz.guid)throw Error(checked?.error||lx('Zkontroluj cíl a opakuj Scan','Check target and repeat Scan'));
 wiz.check=checked;
 const selected=r.selection;
 if(!selected||selected.count!==r.count||r.queue.count!==r.count||selected.count!==r.queue.selected_count||!Number.isFinite(selected.cost)||selected.cost<=0)throw Error('Invalid plan');
 wiz.estimate={...estimate,bytes:Math.max(estimate.bytes,selected?.cost||0),saved:selected.seconds,files:selected.estimated};wPage(3)
 }catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wPaint()}
}
function wCanWrite(){return !wBlock()&&wiz.step===3&&wiz.approved&&wiz.estimate&&wiz.check?.guid===wiz.guid&&wiz.check.version===wiz.version&&wiz.estimate.bytes<=wiz.cap*2**30&&state.dryQueue?.selected_count>0&&state.dryQueue.selected_count===state.dryQueue.count}
async function wStart(write){
 if(wiz.busy||state.running||queueBusy()||state.uiMode!=='ez'||!state.ready)return;
 const v=state.ezVolume;
 if(!v?.guid||v.target!==$('targetInput').value.trim()||v.error||write&&!wCanWrite())return;
 wiz.busy=true;wPaint();
 try{
 setMode(write);
 if(state.applyMode!==write)return;
 await onStartClick();
 }catch(e){showToast(String(e),'err')}finally{wiz.busy=false;wiz.approved=false;if(write&&!state.running)setMode(false);wPaint()}
}
function wBegan(c){
 wiz.check=null;wiz.readyCheck=null;wiz.details="";wiz.maps=null;wiz.effect=null;wiz.scanTarget=c.target;
 wiz.scan=null;wiz.result=null;wiz.approved=false;wiz.scope=wScope();wiz.guid=c.ez_guid;wiz.started=c.ez_defaults?'guide':'pro';wiz.threshold=c.threshold;wiz.step=c.apply?3:1;wiz.estimate=null;wiz.stamp=''
}
function wGraph(){
 const pts=state.points||[],bins=Array(160).fill(null),threshold=+wiz.threshold||+state.threshold||1;
 for(let i=0;i<pts.length;i++){
 const a=pts[i].avg;if(!Number.isFinite(a))continue;
 const j=Math.floor(i*160/pts.length);bins[j]=Math.min(bins[j]??Infinity,a)
 }
 const peak=Math.max(1,threshold,...bins),y=a=>140-a/peak*125;
 return '<svg class="wLive" viewBox="0 0 640 150" preserveAspectRatio="none">'+[15,46,77,108,140].map(h=>'<path stroke="var(--border)" d="M0 '+h+'H640"/>').join('')+
 '<path stroke="var(--amber)" stroke-dasharray="6 4" d="M0 '+y(threshold)+'H640"/>'+bins.map((a,i)=>a===null?'':'<rect x="'+(4*i)+'" y="'+y(a)+'" width="3" height="'+Math.max(1,140-y(a))+'" fill="'+(a<threshold?'var(--amber)':'var(--accent)')+'"><title>'+Math.round(a)+' MB/s</title></rect>').join('')+'</svg><div class="wTiles">'+bins.map(a=>'<i style="background:'+(a===null?'var(--border)':a<threshold?'var(--amber)':'var(--green)')+'"></i>').join('')+'</div><p>'+lx('Minimum AVG po skupinách v pořadí měření. Oranžová pod prahem, šedá bez vzorku.','Minimum AVG per group in scan order. Amber below threshold, grey without a sample.')+' · '+threshold+' MB/s</p>'+(wiz.live?'<p>'+xe(wiz.live)+'</p>':'')
}
function wPaint(){
 if(state.uiMode!=='ez')return;
 wInvalidate();
 const L=lx,v=state.ezVolume,target=$('targetInput').value.trim(),valid=v?.guid&&!v.error&&v.target===target;
 const ds=state.lastDrives||[],d=ds.find(x=>v?.root&&normDriveVal(x.drive)===normDriveVal(v.root))||{};
 const r=wiz.scan,q=state.dryQueue,st=state.lastStats||{},active=state.running;
 const step=active?(state.applyMode?3:1):wiz.step;
 const stamp=JSON.stringify([step,wiz.live,wiz.progress,wiz.waiting,wiz.cap,active&&st.current_c,active&&st.peak_c,state.lang,valid,v?.error,target,ds.map(x=>[x.drive,x.temp_c,x.health_pct,x.free_gb]),v?.calibration,gameState(),xo.diagnostic,xo.selective,xo.adaptive,xo.calibrate12,state.dryQueueVer,wiz.busy,active,state.ready,state.paused,wiz.approved,active&&state.graphVer,active&&[st.scanned_bytes,st.refreshed_bytes,$('progLeft').textContent,$('statusMsg').textContent,$('statusFile').textContent,$('progRight').textContent],wiz.result?.id,r?.id]);
 if(stamp===wiz.stamp)return;
 const B=(label,action,primary=false,off=false)=>xbtn(label,action,primary?'btn btn-primary':'btn',off||wiz.busy);
 const lab=(n,l)=>B(l,'wLab('+n+')'),pro=(n,l)=>B(l,"wPro('"+n+"')");
 const card=(h,s)=>'<div class="wCard"><h3>'+h+'</h3>'+s+'</div>';
 const note=(s,w=false)=>'<div class="wNote '+(w?'wAlert':'')+'">'+s+'</div>';
 const stats=rows=>'<div class="wStats">'+rows.map(([k,a])=>'<div><b>'+xe(a)+'</b>'+k+'</div>').join('')+'</div>';
 const gib=a=>((a||0)/2**30).toFixed(2)+' GiB',tools=(...a)=>'<div class="wTools">'+a.join('')+'</div>';
 const names=[L('Cíl','Target'),L('Měření','Scan'),L('Nálezy','Findings'),L('Obnova','Refresh'),L('Výsledek','Result')];
 const path='<div class="wPath">'+xe(target)+'</div>';
 const again=B(L('Nový Scan','New scan'),'wPage(0);wReady()');
 const cap='<label>'+L('Limit zápisu','Write cap')+' (1–120 GiB) <input class="input" type="number" min="1" max="120" step="1" id="wCap" style="width:82px" value="'+wiz.cap+'" '+(wiz.busy?'disabled':'')+' onchange="wCap(this.value)"></label>';
 const exportBtn=id=>B(L('Export HTML','Export HTML'),"wExport("+id+".id)");
 const currentTemp=Object.hasOwn(st,'current_c')?st.current_c:d.temp_c;
 const speed=state.lastProgress?.speed_mb_s;
 const fromPrior=!state.applyMode&&wiz.reference>st.scanned_bytes&&speed>0&&st.scanned_bytes>=64*2**20;
 const eta=fromPrior?(wiz.reference-st.scanned_bytes)/(speed*1e6):state.lastProgress?.eta_s;
 const temp=n=>n>0?n+' °C':'—';
 const steps='<div class="wSteps">'+names.map((n,i)=>'<button class="'+(step===i?'now':'')+'" '+(active||wiz.busy||i===step||![true,false,!!r,!!wiz.estimate&&!!r,!!wiz.result][i]?'disabled':'')+' onclick="wPage('+i+')"><b>'+(i+1)+'</b>'+n+'</button>').join('')+'</div>';
 let body='',title='',side='';
 if(active){
 title=xe($('statusMsg').textContent||names[step]);
 const w=$('progBar').style.width;
 body=card(L('Průběh operace','Operation progress'),stats([[L('Přečteno','Read'),gib(st.scanned_bytes)],[L('Pomalé','Slow'),st.cold_files||0],[L('Obnoveno','Refreshed'),gib(st.refreshed_bytes)],[L('Chyby','Errors'),st.errors||0]])+
 '<div class="wLine"><i style="width:'+(/^[\d.]+%$/.test(w)?w:'0%')+'"></i></div>'+xe($('progLeft').textContent)+' · '+xe($('progRight').textContent)+'<div class="wPath">'+xe($('statusFile').textContent)+'</div>'+tools(B($('btnPause').textContent,"$('btnPause').click()",false,$('btnPause').disabled),B(t('btnStop'),"$('btnStop').click()",false,$('btnStop').disabled),pro('console',L('Protokol v Pro','Log in Pro'))));
 body+=card(L('Měření','Measurements'),stats([[L('Poslední teplota','Latest temperature'),temp(currentTemp)],[L('Nejvyšší teplota','Peak temperature'),temp(st.peak_c)],[fromPrior?L('Odhad podle minulého Scanu','Based on previous scan'):L('Zbývá','Remaining'),formatEta(eta)||'—']])+wCoverage(st,target));
 side=card(L('Čtení · MB/s','Read · MB/s'),wGraph())
 }else if(step===0){
 title=wiz.progress|| (wiz.busy&&xo.calibrate12?L('Kalibruji rychlost čtení…','Calibrating read speed…'):L('Co chceš zkontrolovat?','What would you like to check?'));
 const disks=ds.map((x,i)=>'<button class="wDrive '+(x===d?'now':'')+'" '+(wiz.busy?'disabled':'')+' onclick="selectDrive(state.lastDrives['+i+'].drive)"><b>'+xe(x.drive)+'　'+xe(x.temp_c??'–')+' °C</b><small>'+xe(x.model)+'</small><div class="wLine"><i style="width:'+Math.min(100,Math.max(0,+x.used_pct||0))+'%"></i></div>'+L('Volno','Free')+' '+xe(x.free_gb)+' GiB<br>'+L('Zdraví','Health')+' '+xe(x.health_pct??'–')+' %</button>').join('');
 body=card(L('Disk nebo složka','Drive or folder'),'<div class="wDrives">'+disks+'</div>'+tools(B(L('Vybrat složku','Choose folder'),'browseFolder()'),B(L('Aktualizovat disky','Reload drives'),'refreshDrives()'),B(L('Poslední Scan','Last scan'),'wHistory()'))+path+
 (gameRoot?note(L('Herní režim · složek ','Game mode · folders ')+gameRoots.length+(gameArchives?L(' · jen archivy',' · archives only'):'')+tools(B(L('Zrušit herní výběr','Clear game selection'),'clearGames()'))):'')+
 '<div class="wTask">'+B(L('Spustit Scan →','Start Scan →'),'wStart(false)',true,!valid||!state.ready)+B('Quick Scan','quickOpen()',false,!valid)+B(L('Herní knihovna','Game library'),'openGames()')+lab(14,'Benchmark')+'</div>'+
 (wiz.waiting?xbtn(L('Zrušit čekání','Stop waiting'),'wiz.waiting=false','btn btn-danger'):'')+
 '<p>'+L('Scan změří způsobilé soubory a připraví frontu. Quick Scan čte jen vzorek. Ani jeden nepřepisuje cílová data.','Scan measures eligible files and builds a queue. Quick Scan samples files. Neither rewrites target data.')+'</p>');
 const profile=valid?ezProfile(v):null;
 if(valid){let cfg=collectConfig();cfg.apply=false;cfg.method=v.system?'safe':'replace';labPolicy(cfg);
 const why=cfg.method==='safe'?L('Systémový svazek → V4 s pevnými ochranami.','Windows volume → V4 with fixed safeguards.'):cfg.method==='move'?L('Selektivní bloková obnova je aktivní → V3.','Selective block refresh is enabled → V3.'):L('Datový svazek → V1 s ověřením kopie.','Data volume → V1 with copy verification.');
 side=card(L('Proč právě toto nastavení?','Why these settings?'),note(why)+(xo.calibrate12?note(L('Před Scanem změřím vzorek. Zobrazený práh je zatím předběžný.','A sample will be measured before Scan. This threshold is provisional.')):'')+stats([['AVG',profile.threshold+' MB/s'],['P5',Math.round(profile.threshold*.6)+' MB/s']])+'<p>'+xe(profile.label)+(xo.adaptive?L(' · adaptivní základ',' · adaptive baseline'):'')+' · '+L('blok','block')+' 16 MiB · min. '+cfg.min_size_mb+' MiB</p>'+
 (xo.diagnostic?note(L('Jen diagnostika. Obnova je vypnutá.','Diagnostics only. Refresh disabled.'),true):'')+
 (d.temp_c>=60?note(L('Disk je horký. Pro spolehlivou kalibraci jej nech vychladnout.','Let the drive cool before calibrating.'),true):'')+
 (v.system&&!state.lastInitInfo?.admin?note(L('Scan je dostupný. Obnova V4 vyžaduje správce.','Scan is available. V4 refresh requires elevation.'),true):'')+
 (wiz.probe?note(xe(wiz.probe)):'')+
 tools(xo.calibrate12?B(L('Zkusit kalibraci','Test calibration'),'wPreview()'):'' ,lab(0,L('Kalibrace a volby','Calibration and settings')))+
 wDetails(L('Jak vybrat měření?','Which test?'),L('Scan připraví výběr souborů. Quick Scan jen vzorkuje. Benchmark čte fyzické zařízení včetně dalších oddílů. Herní knihovna omezí rozsah Scanu. Kalibrace nanečisto nic neuloží, při Scanu proběhne znovu.','Scan builds a file queue. Quick Scan samples files. Benchmark reads the physical device across partitions. Game library restricts the scan scope. A test calibration is repeated at scan start.'))+
 wChecklist(wiz.readyCheck,false)+tools(B(L('Ověřit znovu','Check again'),'wReady()'),lab(1,'SMART'),lab(12,L('Připojení','Connection'))))
 }else side=note(xe(v?.error||L('Ověřuji cílový svazek…','Checking target volume…')),!!v?.error);
 body+='<div class="wExtras">'+[
 [6,L('Latence a LBA','Latency and LBA'),L('Kde se čtení zadrhává?','Where do reads stall?')],
 [7,L('Stáří souborů','File age'),L('Zpomalují starší data?','Are older files slower?')],
 [10,L('Účinnost V1–V4','V1–V4 results'),L('Co přinesly minulé obnovy?','Did earlier refreshes help?')]
 ].map(([n,h,p])=>'<button class="wDrive" onclick="wLab('+n+')"><strong>'+h+' ↗</strong><span>'+p+'</span></button>').join('')+'</div>';
 if(q?.count)side+=note(L('Uložená fronta','Saved queue')+' · '+xe(q.count)+' · '+xe(q.target)+tools(pro('queue',L('Prohlédnout v Pro','Review in Pro'))))

 }else if(step===2&&r){
 const stop=wBlock(),a=r.stats||{};
 title=stop&&!r.count&&!r.warning&&!a.errors&&a.scanned_files?L('Žádné pomalé soubory ve výběru','No slow files in scope'):stop?L('Nejdřív prověř výsledek','Review the results first'):L('Výsledek měření','Scan summary');
 body=card(L('Výsledek Scanu','Scan results'),path+stats([[L('Přečteno','Read'),gib(a.scanned_bytes)],[L('Pomalé soubory','Slow files'),r.count],[L('Odhad zápisu','Estimated writes'),gib(r.selection?.cost)],[L('Nejvyšší teplota','Peak temperature'),temp(a.peak_c)]])+wGraph()+wCoverage(a,target));
 side=card(L('Další krok','Next step'),(stop?note(xe(stop),!!r.count):note(L('Obnova zahrne všechny pomalé soubory ze Scanu. Zápis začne až po potvrzení.','Refresh includes every slow file found by Scan. Writes require confirmation.'))+cap+wSelection(r))+
 tools(exportBtn('wiz.scan'))+
 tools(again,pro('queue',L('Ruční výběr v Pro','Manual selection in Pro')),lab(7,L('Stáří a soubory','Age and files')),lab(8,L('Pokrytí','Coverage')),pro('console',L('Protokol','Log'))))
 }else if(step===3&&wiz.estimate){
 title=L('Zkontroluj plán před zápisem','Review before writing');
 const e=wiz.estimate,block=wBlock(),[method,why]=wMethod(v);
 body=card(xe(method),path+note(xe(why))+stats([[L('Vybráno','Selected'),q.selected_count],[L('Odhad zápisu','Estimated write'),gib(e.bytes)],[L('Limit zápisu','Write cap'),wiz.cap+' GiB'],[L('Odhad trvání','Estimated time'),e.seconds?Math.ceil(e.seconds/60)+' min':'—']])+
 (e.files?note(L('Možná úspora na jedno přečtení při dosažení prahu','Possible saving per read if the threshold is reached')+' · '+e.saved.toFixed(1)+' s · '+e.files+' / '+q.selected_count):'')+
 tools(B(L('Zpět na výsledky Scanu','Back to scan results'),'wPage(2)'),lab(9,L('Rozpočet zápisů','Write budget')),pro('queue',L('Fronta v Pro','Queue in Pro'))));
 side=card(L('Ochrana dat','Protect your data'),'<p>'+L('Kontrola SHA-256 · teplotní limit 70 °C · OneDrive se vynechá. Zavři aplikace pracující se soubory.','SHA-256 verification · 70 °C thermal limit · OneDrive excluded. Close applications using the files.')+'</p>'+
 (v?.system?note(L('V dalším kroku můžeš spustit kontroly Windows a volitelně vytvořit bod obnovení. Ten nenahrazuje zálohu.','Windows checks and an optional restore point follow. A restore point cannot replace a backup.')):'')+

 wChecklist(wiz.check,true)+tools(B(L('Opakovat kontroly','Repeat checks'),'wRecheck()'))+
 wDetails(L('Kdy proběhnou kontroly?','When are checks performed?'),L('Stav při přípravě plánu. Aplikace znovu ověří cíl před zápisem. Zámky, soubory a SHA-256 se kontrolují při provádění. U NTFS Move se dostupnost rozsahů ověřuje až při přesunu.','Plan-time snapshot. The application validates the target again before writing. Locks, files and SHA-256 are checked during execution. NTFS ranges are checked at move time.'))+
 (block||e.bytes>wiz.cap*2**30?note(xe(block||L('Nad limitem. Zmenši výběr v Pro nebo spusť Scan menší složky.','Above limit. Reduce the selection in Pro or scan a smaller folder.')),true)+again:
 '<label><input id="wBackup" type="checkbox" '+(wiz.approved?'checked':'')+' onchange="wiz.approved=this.checked;wPaint()"> '+L('Mám zálohu důležitých dat a zkontroloval jsem cíl.','I backed up important data and checked the target.')+'</label>'+B(L('Pokračovat k potvrzení →','Continue to confirmation →'),'wStart(true)',true,!wCanWrite())+tools(lab(1,'SMART'))))
 }else if(step===4&&wiz.result){
 title=L('Výsledek obnovy','Refresh result');
 const a=wiz.result.data?.stats||{},ef=wiz.effect;
 const speeds=ef?.before_avg>0&&ef.after_avg>0?stats([[L('Před','Before'),Math.round(ef.before_avg)+' MB/s'],[L('Po','After'),Math.round(ef.after_avg)+' MB/s'],[L('Poměr','Ratio'),(ef.after_avg/ef.before_avg).toFixed(2)+'×'],[L('Úspora na čtení','Saving per read'),ef.saved_seconds.toFixed(2)+' s']])+'<p>'+L('Pouze ověřené páry','Verified pairs only')+' · '+ef.paired+' · '+gib(ef.paired_bytes)+'</p>':'';
 body=card(xe(wiz.result.data?.status||names[4]),stats([[L('Obnoveno','Refreshed'),gib(a.refreshed_bytes)],[L('Chyby','Errors'),a.errors||0]])+speeds+(wiz.effect?panel12({...wiz.effect,id:wiz.result.id}):note(L('Srovnání není dostupné. Zkontroluj protokol.','Comparison unavailable. Check the log.'))));
 body+=wiz.maps?card(L('Srovnání','Comparison'),wMaps(wiz.maps).replace('<details ','<details open ')||L('Chybí spárované bloky.','No matched blocks.')):'';
 side=(wiz.details?card(L('Podrobnosti a upozornění','Details and warnings'),wiz.details):'')+card(L('Ověř přínos','Confirm the gain'),'<p>'+L('Okamžité měření může ovlivnit cache. Kontrolní čtení ověří obsah a znovu změří způsobilé soubory.','Caching can affect immediate results. Rechecking verifies and measures eligible files again.')+'</p>'+tools(exportBtn('wiz.result'),B(L('Porovnat mapy','Compare maps'),'openMaps12(wiz.result.id,false)',true),lab(10,L('Výsledky V1–V4','Results V1–V4')),pro('console',L('Protokol','Log')),again,B(L('Dokončit','Finish'),'wReset();wRefresh()')))
 }else{title=L('Operace skončila','Operation finished');body=note(xe($('statusMsg').textContent))+tools(again,pro('console',L('Protokol','Log')))}
 const openDetails=Array.from($('guide13').querySelectorAll('details')).map(x=>x.open),samePage=$('guide13').dataset.step===String(step);
 $('guide13').dataset.step=step;
 $('guide13').innerHTML='<div>'+steps+'<div class="wTitle">'+title+'</div><div class="wSplit"><div>'+body+'</div><div>'+side+'</div></div></div>';wiz.stamp=stamp;
 if(samePage)$('guide13').querySelectorAll('details').forEach((el,i)=>{if(i<openDetails.length)el.open=openDetails[i]})
}


function updateEzDrives() {
  const box=$('ezDrive');
  const drives=(state.lastDrives || []).map(d=>d.drive).filter(Boolean);
  if (box.dataset.keys!==JSON.stringify(drives)) {
    box.dataset.keys=JSON.stringify(drives);
    box.replaceChildren(new Option('—',''),...drives.map(path=>new Option(path,path)));
  }
  box.value=drives.find(path=>normDriveVal(path)===normDriveVal($('targetInput').value)) || '';
  box.disabled=!!state.running;
}
function ezQueueMatches(target) {
  const normalize=p=>normDriveVal(p).replace(/\\+$/,'');
  return !!state.dryQueue?.count && normalize(state.dryQueue.target)===normalize(target);
}
function scheduleEzVolume() {
  wiz.readyCheck=null;wiz.probe=null;wInvalidate();
  if(state.uiMode!=='ez')return;
  clearTimeout(state.ezTimer);
  const target=$('targetInput').value.trim();
  updateEzDrives();
  state.ezVolume=null;
  updateEzSummary();
  state.ezTimer=setTimeout(async()=>{
    try {
      const result=await window.pywebview.api.ez_volume(target);
      if (target===$('targetInput').value.trim()) {
        state.ezVolume={...result,target};
        if(wiz.step===0&&!state.running&&!wiz.busy)wReady();
        updateEzSummary();
      }
    } catch(e) {showToast(String(e),'err')}
  },220);
}
function updateEzSummary() {
  if(state.uiMode!=='ez')return;
  wPaint();
  const st=state.lastStats || {};
  $('ezStats').textContent=[
    [lx('Zkontrolováno','Scanned'),st.scanned_files],
    [lx('Pomalé','Slow'),st.cold_files],
    [lx('Obnoveno','Refreshed'),st.refreshed_files],
    [lx('Chyby','Errors'),st.errors]
  ].map(([label,count])=>label+' '+(count||0).toLocaleString(numLoc())).join('   ·   ');
  const volume=state.ezVolume;
  if (!volume || volume.error) {
    $('ezMethod').textContent=volume?.error || lx('Ověřuji cíl…','Checking target…');
    return;
  }
  const cfg=collectConfig();
  labPolicy(cfg);
  const names={safe:'v4 System Safe',move:'v3 NTFS Move',hybrid:'v2 Hybrid',replace:'v1 Replace'};
  $('ezMethod').textContent=[
    volume.system?lx('Systémový svazek','System volume'):lx('Datový svazek','Data volume'),
    names[cfg.method],ezProfile(volume).label,
    (xo.adaptive?lx('adaptivní, základ ','adaptive, base '):'')+cfg.threshold+' MB/s',xo.selective?'Selective':'',
    cfg.use_dry_queue?lx('Ze Scanu','Scan queue'):'',
    xo.diagnostic?lx('Jen diagnostika','Diagnostics only'):''
  ].filter(Boolean).join(' · ');
}
// The wizard uses the resolved volume even when the target is a folder.
async function updateEzDrives12(){
 const target=$('targetInput').value.trim();
 try{const info=await api12().ez_volume(target);if($('targetInput').value.trim()===target){state.ezVolume={...info,target};updateEzSummary()}}catch{}
}
function ezProfile(volume){
 if(xo.calibrate12&&volume?.calibration?.avg)return {threshold:volume.calibration.avg,label:lx('Kalibrace','Calibrated')+' · P5 '+volume.calibration.p5};
 const drive=(state.lastDrives||[]).find(d=>volume?.root&&normDriveVal(d.drive)===normDriveVal(volume.root));
 const bus=drive?.bus_type;
 if(['SATA','ATA','USB'].includes(bus))return {threshold:250,label:bus};
 const gen=Number(drive?.pcie_cur_gen),width=Number(drive?.pcie_cur_width);
 const known=Number.isInteger(gen)&&gen>0;
 const lanes=[1,2,4,8,12,16,32].includes(width)?width:0;
 const fallback=lx('náhradní práh','fallback');
 if(!known)return {threshold:1500,label:(bus||'?')+' · '+fallback};
 // Conservative MB/s per lane. Never substitute maximum capability for a slower active link.
 const i=Math.min(gen,5),base=[0,400,800,1500,2500,3500][i];
 const threshold=lanes?Math.min(base,[0,100,200,400,800,1600][i]*lanes):base;
 const label=(bus||'PCIe')+' Gen'+gen+(lanes?' ×'+lanes:' ×? · '+fallback);
 return {threshold,label}
}
function applyUiMode(mode, notifyBackend = false) {
  const m = mode === "ez" ? "ez" : "advanced";
  if (state.proTab && m==='ez' && state.uiMode==='ez') return;
  if(m!==state.uiMode){wiz.approved=false;wiz.stamp=''}
  state.uiMode = m;
  if(m==='advanced'&&state.ready&&xo.auto_profile&&!manualProfile)autoProfile();
  document.body.classList.toggle("ui-ez", m === "ez");
  if (m==='ez') {
    state.proTab=document.querySelector('.tab-btn.active')?.dataset.tab || 'graph';
    state.proFilter=state.logFilter;
    state.proScroll=$('chkAutoScroll').checked;
    $('chkAutoScroll').checked=true;
    switchTab('console');
    setLogFilter('all');
    updateEzDrives();
    updateEzSummary();
    scheduleEzVolume();
  } else if (state.proTab) {
    $('chkAutoScroll').checked=state.proScroll;
    switchTab(state.proTab);
    setLogFilter(state.proFilter || 'all');
    state.proTab=null;
  }
  if ($("modeEz")) $("modeEz").classList.toggle("active", m === "ez");
  if ($("modeAdv")) $("modeAdv").classList.toggle("active", m === "advanced");
  if(m==='ez')wPaint();
  if (notifyBackend && window.pywebview?.api?.set_ui_mode) {
    window.pywebview.api.set_ui_mode(m);
  }
}

function setUiMode(mode) {
  applyUiMode(mode, true);
}

let frame131=0;
const reduce131=matchMedia('(prefers-reduced-motion: reduce)');
function fireworks131(){
 const c=$('sky131'),g=c.getContext('2d');
 cancelAnimationFrame(frame131);
 const active=document.body.classList.contains('festive13')&&!reduce131.matches;
 document.body.classList.toggle('sky131',active);
 if(!active||document.hidden)return;
 // Each launch has its own deterministic palette and burst geometry.
 const palettes=[['#ff536e','#ffcc57'],['#31eaff','#9880ff'],['#ffc14c','#fff0ad'],['#ff65e4','#67cfed'],['#3af8b9','#d1ff80']];
 const fract=v=>v-Math.floor(v),rand=k=>fract(Math.sin(k*78.233+4.1)*43758.5453);
 function streak(x,y,u,v,col,a,r){
  g.globalAlpha=Math.min(1,Math.max(0,a));g.strokeStyle=col;g.lineWidth=r;
  g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()
 }
 function glow(x,y,r,col,a){
  const light=g.createRadialGradient(x,y,0,x,y,r);
  light.addColorStop(0,col);light.addColorStop(1,col+'00');
  g.globalAlpha=a;g.fillStyle=light;g.fillRect(x-r,y-r,2*r,2*r)
 }
 function burst(x,y,t,k,scale){
  const type=k%4,[main,alt]=palettes[k%palettes.length],life=type===2?1.67:1.26;
  if(t<0||t>=life)return;
  const fade=1-t/life,n=scale<.7?22:type===2?46:58;
  glow(x,y,32*scale,main,.33*fade);
  if(t<.24)glow(x,y,13*scale,'#fff6d2',1-t/.24);
  for(let j=0;j<n;j++){
   const seed=k*113+j,s=rand(seed),angle=j*2.39996+k;
   const radius=scale*(type===1?(j%3?28:14):type===2?22+9*s:9+23*s);
   const vx=Math.cos(angle)*radius*1.25,vy=Math.sin(angle)*radius*.84;
   const end=life*(.65+.35*rand(seed+78));
   if(t>end)continue;
   const trail=Math.max(0,t-(type===2?.29:.12)),drag=type===2?3.5:5;
   const pos=1-Math.exp(-drag*t),prev=1-Math.exp(-drag*trail),gravity=type===2?21:13;
   const px=x+vx*pos,py=y+vy*pos+gravity*t*t;
   const a=Math.min(1,2.1*(1-t/end)),color=j%3?main:alt;
   streak(x+vx*prev,y+vy*prev+gravity*trail*trail,px,py,color,.85*a,scale*1.24);
   if(j%3===0)glow(px,py,3.8,color,.42*a);
   g.globalAlpha=a;g.fillStyle=j%5?color:'#fffde5';g.fillRect(px-.75,py-.75,1.5,1.5);
   if(type===3&&t>.39&&j%4===0){
    const l=7*(1-Math.exp(-8*(t-.39)));
    for(let b=0;b<3;b++)streak(px,py,px+l*Math.cos(angle+2.094*b),py+l*Math.sin(angle+2.094*b),alt,a,.9)
   }
   if(t>.3&&Math.sin(36*t+seed)>.94){
    streak(px-2,py,px+2,py,'#ffffdf',a,.8);streak(px,py-2,px,py+2,'#ffffdf',a,.8)
   }
  }
 }
 let last=0;
 function paint(ms){
  frame131=requestAnimationFrame(paint);
  if(ms-last<32)return;
  last=ms;
  const w=c.clientWidth,h=c.clientHeight;
  if(!w||!h)return;
  if(c.width!==2*w||c.height!==2*h){c.width=2*w;c.height=2*h}
  g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,w,h);
  g.lineCap='round';g.globalCompositeOperation='lighter';
  const now=ms/1000+12,interval=w<160?.72:w<330?.53:w<470?.4:.32;
  for(let i=0;i<Math.floor(w/9);i++){
   g.globalAlpha=.24+.2*Math.cos(i+now*2);g.fillStyle='#badcff';
   g.fillRect(rand(i)*w,rand(i+9)*h,1,1)
  }
  for(let k=Math.floor(now/interval)-8;k<=now/interval;k++){
   const age=now-k*interval,flight=.48+.17*rand(k);
   const x=w*(.04+.92*fract(k*.618034)),y=h*(.41+.17*rand(k+33));
   if(age<flight){
    const drift=(rand(k+99)-.5)*Math.min(56,w/3);
    for(let j=0;j<14;j++){
     const a=1-age/flight+j*.025;
     const px=x+drift*a,py=y+(h-y+2)*a*a;
     streak(px,py,px+drift*.025,py+(h-y)*(.05*a+.000625),'#ffb643',1-j/14,1.7-j*.08);
     if(!j)glow(px,py,5,'#fffacb',.95)
    }
   }else{
    burst(x,y,age-flight,k,Math.min(1,h/58));
    if(k%4===0&&w>235)burst(x+(x>w/2?-46:46),y+7,age-flight-.19,k+1,.58)
   }
  }
 }
 frame131=requestAnimationFrame(paint)
}
function initSky131(){
 reduce131.addEventListener('change',()=>fireworks131());
 document.addEventListener('visibilitychange',()=>fireworks131());
 fireworks131()
}
function result131(p){
 const L=lx;
 if(!p?.ok){
 if(p?.reason==='hot')return L('Teplota dosáhla limitu kalibrace','Temperature at or above calibration limit')+' · '+p.temp+' °C';
 if(p?.reason==='smart')return L('Alarm SMART. Zkontroluj stav disku.','SMART alarm. Check drive health.');
 const why={few:L('málo velkých souborů','too few large files'),busy:L('disk je vytížený','busy drive'),options:L('omezení měření','measurement settings'),scope:L('nevhodný cíl nebo blok','unsupported target or block'),unstable:L('nestabilní či nízké hodnoty','unstable or low readings'),changed:L('změna disku','drive changed')};
 return L('Původní práh · ','Previous threshold · ')+(why[p?.reason]||p?.error||L('měření nedostupné','measurement unavailable'))
 }
 return L('Kalibrace','Calibration')+' · '+p.count+' × '+p.block+' MiB · '+L('medián','median')+' '+p.median+' · P90 '+p.reference+' · AVG '+p.avg+' · P5 '+p.p5+' MB/s · '+(p.confidence==='high'?L('vysoká jistota','high confidence'):L('střední jistota','medium confidence'))
}
async function auto131(){
 const cfg=collectConfig(),scope=wScope(),btn=$('btnProbeThresh');
 if(state.running||btn.disabled)return;
 if(xo.auto_block)return probeThreshold();
 btn.disabled=true;btn.textContent='…';
 try{
 const p=await api12().measure131(cfg,ezProfile({root:cfg.target.slice(0,2)+'\\'}).threshold);
 const valid=()=>!state.running&&state.uiMode!=='ez'&&scope===wScope()&&cfg.block_mb===$('blockMbInput').value&&!full4Active();
 if(!valid())return;
 $('cal12').textContent=result131(p);
 if(p.ok&&await openModal(lx('Kalibrace SSD','SSD calibration'),result131(p),lx('Použít práh','Use threshold'))&&valid()){
  manualProfile=true;$('thresholdInput').value=String(p.avg);updateP5();scheduleSaveConfig()
 }
 }catch(e){showToast(String(e),'err')}finally{btn.disabled=state.running||full4Active();btn.textContent='Auto'}
}
function plot131(c,d,prev){
 const g=c.getContext('2d'), w=c.width,h=c.height,X=i=>72+i*(w-100)/511;
 g.fillStyle='#0c1625';g.fillRect(0,0,w,h);
 const peak=Math.max(1,...d.curve,...(prev?.curve||[])),top=Math.ceil(peak/100)*100;
 const Y=v=>h-46-v/top*(h-110);
 g.font='15px Segoe UI';g.fillStyle='#eef6ff';
 g.fillText('Disk '+d.disk+'   /   '+(d.block/1024)+' KiB   /   '+d.benchmark+'   ·   '+d.status+'   ·   '+Math.round(d.avg)+' MB/s    P5 '+(d.p5??'–')+'    '+d.latency.toFixed(2)+' ms',18,25);
 for(let i=0;i<=4;i++){
  const y=Y(i*top/4),x=X(i*511/4);
  g.strokeStyle='#25394c';g.beginPath();g.moveTo(72,y);g.lineTo(w-28,y);g.moveTo(x,64);g.lineTo(x,h-46);g.stroke();
  g.fillStyle='#b2c7dc';g.textAlign='right';g.fillText(Math.round(top*i/4),64,y+5);
  g.textAlign=i===4?'right':'center';g.fillText((d.total/2**30*i/4).toFixed(1)+' GiB',x,h-17)
 }
 g.textAlign='left';
 function line(a,color,label,left){
  g.fillStyle=g.strokeStyle=color;g.fillText(label,left,49);g.beginPath();g.lineWidth=2;
  let gap=true;
  a.curve.forEach((v,i)=>{if(v==null){gap=true;return}
   if(gap)g.moveTo(X(i),Y(v));else g.lineTo(X(i),Y(v));
   g.fillRect(X(i)-1,Y(v)-1,2,2);gap=false
  });g.stroke()
 }
 if(prev)line(prev,'#f9b951',lx('Před','Before')+' · '+Math.round(prev.avg)+' MB/s',310);
 line(d,'#51dac5',lx('Aktuálně','Current')+' · MB/s',72)
}
let previous131=null;
function benchKey131(d){return JSON.stringify([d.guid,d.layout_id,d.vol_serial,d.total,d.sector,d.block,d.benchmark])}
async function benchmark131(b,gen){
 const api=api12(),L=lx,root=$('targetInput').value.trim().replace(/^([a-z]:)$/i,'$1\\');
 const valid=()=>gen===xgen&&$('lab20').open;
 b.innerHTML='<h3>Benchmark · '+xe(root)+' · '+L('pouze čtení','read only')+'</h3><p>'+
 L('Vyber kořen jednotky a spusť aplikaci jako správce. Test zahrnuje celý fyzický disk včetně dalších oddílů i volného místa. Vzorek změří až 512 rozložených bloků. Úplný test může trvat hodiny.','Choose a drive root and run as administrator. Reads the physical device including other partitions and free space. Sample reads up to 512 distributed blocks. A full pass can take hours.')+
 '</p><div class="xline"><select class="input" style="width:auto" id="bmSize">'+[64,128,256,512,1024,2048,4096,8192,16384].map(v=>'<option value="'+v+'" '+(v===8192?'selected':'')+'>'+(v<1024?v+' KiB':v/1024+' MiB')+'</option>').join('')+
 '</select><select id="bmMode" class="input" style="width:auto"><option value="sample">'+L('Vzorek','Sample')+'</option><option value="full">'+L('Celý disk','Full disk')+'</option></select>'+
 '<button id="bmGo" class="btn btn-primary">Start</button><button id="bmPause" class="btn">'+L('Pauza / dál','Pause / resume')+'</button><button id="bmStop" class="btn">Stop</button></div>'+
 '<p id="bmStatus" role="status"></p><canvas id="bmChart" width="1000" height="340" style="width:100%;border-radius:10px;background:#0c1625"></canvas><p id="bmStats"></p><div class="xline"><button class="btn" id="bmPin" disabled>'+L('Uložit jako Před','Save as Before')+'</button><button class="btn" id="bmPng" disabled>PNG</button><span id="bmDelta"></span></div><p>'+
 L('Porovnání platí v tomto spuštění pro stejné zařízení, režim a blok. Spusť stejný test po obnově. P5 je 5. percentil rychlosti požadavků. Volné místo může výsledek zkreslit.','Comparison lasts for this session on matching device, mode and block size. Repeat after refresh. P5 is the 5th percentile of request speed. Free space can skew results.')+'</p>';
 let current=null,pending=false;
 $('bmPause').onclick=()=>api.toggle_pause('benchmark');
 $('bmStop').onclick=()=>api.stop_job('benchmark');
 $('bmPng').onclick=async()=>{const r=await api.save_png_data($('bmChart').toDataURL('image/png'));if(valid())xnote(r.error||r.path||'')};
 $('bmPin').onclick=()=>{if(current?.status==='OK'){previous131={...current,curve:current.curve.slice()};paint(current)}};
 function paint(d){
  if(![d.minimum,d.avg,d.maximum,d.latency,d.max_ms].every(Number.isFinite)||!Array.isArray(d.curve)||d.curve.some(v=>v!=null&&!Number.isFinite(v))){
   $('bmStats').textContent='—';$('bmDelta').textContent='';$('bmPin').disabled=true;return
  }
  current=d;
  const prev=previous131&&benchKey131(previous131)===benchKey131(d)?previous131:null;
  plot131($('bmChart'),d,prev);
  $('bmPin').disabled=d.status!=='OK';$('bmPng').disabled=false;
  $('bmStats').textContent='Min '+d.minimum.toFixed(1)+'   ·   AVG '+d.avg.toFixed(1)+'   ·   Max '+d.maximum.toFixed(1)+'   ·   P5 '+(d.p5??'–')+' MB/s   |   '+L('Latence','Latency')+' Ø '+d.latency.toFixed(3)+' / max '+d.max_ms.toFixed(2)+' ms';
  $('bmDelta').textContent=prev&&prev.stamp===d.stamp?L('Výchozí měření uloženo','Baseline saved'):prev&&d.status==='OK'&&prev.avg>0&&Number.isFinite(d.avg/prev.avg)?'Δ AVG '+((d.avg/prev.avg-1)*100).toFixed(1)+' %':previous131&&!prev?L('Jiný disk nebo parametry','Device or settings differ'):''
 }
 async function refresh(){
  if(!valid())return;
  const {data:d,active}=await api.diag_view('benchmark');
  if(!valid())return;
  const running=active&&!!d.benchmark;
  $('bmPause').disabled=$('bmStop').disabled=!running;
  $('bmGo').disabled=active||pending;
  if(d.benchmark){
   $('bmStatus').textContent=d.target+' · Disk '+d.disk+' · '+d.status+' · '+percent131(d.done,d.goal||d.total,1)+' % · '+(d.done/2**30).toFixed(3)+' GiB'+(d.temp?' · '+d.temp+' °C':'');
   if(d.requests)paint(d)
   else if(!current){$('bmChart').getContext('2d').clearRect(0,0,1000,340)}
  }
  if(active)setTimeout(()=>refresh().catch(e=>xnote(String(e))),550)
 }
 $('bmGo').onclick=async()=>{
  if(pending)return;
  pending=true;$('bmGo').disabled=true;xnote('');
  try{
   const v=await api.diag_preview(root);
   if(!valid())return;
   if(!v.ok)return xnote(v.error);
   const k=+$('bmSize').value,m=$('bmMode').value;
   if(!await confirm131(L('Pouze čtení · fyzický disk ','Read only · physical disk ')+v.info.disk+' · '+root+' · '+(v.info.total/2**30).toFixed(2)+' GiB · '+$('bmMode').selectedOptions[0].text+' · '+k+' KiB'))return;
   const r=await api.diag_start(root,v.info,0,20,false,10000,0,false,m,k);
   if(!valid())return;
   if(!r.ok)return xnote(r.error);
   current=null;$('bmPin').disabled=$('bmPng').disabled=true;
   $('bmStatus').textContent='…';$('bmStats').textContent=$('bmDelta').textContent='';
   $('bmChart').width=1000;
  }catch(e){xnote(String(e))}finally{pending=false;if(valid())await refresh()}
 };
 await refresh()
}
function holiday13Toggle(){
  const enabled=document.body.classList.toggle('festive13');
  $('holiday13').setAttribute('aria-pressed',String(enabled));
  fireworks131();
  try{localStorage.setItem('sgr_festive13',JSON.stringify(enabled))}catch{}
}
function holiday13Init(){
  const day=new Date();
  let on=day.getMonth()===11||(day.getMonth()===0&&day.getDate()<=2);
  try{const saved=localStorage.getItem('sgr_festive13');if(saved!==null)on=saved==='true'}catch{}
  document.body.classList.toggle('festive13',on);
  $('holiday13').setAttribute('aria-pressed',String(on))
}
function applyStaticI18n() {
  $('btnTray').setAttribute('aria-label',t('trayTitle'));
  for(const [selector,cs,en] of [['.ui-mode-switch','Režim','Mode'],['.lang-switch:not(.ui-mode-switch)','Jazyk','Language'],['#ezDrive','Disk','Drive'],['#lab20 button[aria-label]','Zavřít','Close']]){
    document.querySelector(selector)?.setAttribute('aria-label',lx(cs,en))
  }
  if(state.ready)fireworks131();
  $('holiday13').title=lx('Vánoční motiv · světýlka a ohňostroj','Christmas theme · lights and fireworks');
  $('holiday13').setAttribute('aria-label',$('holiday13').title);
  $('scanAllFiles').textContent=lx('Scan všech souborů · jen čtení','Scan all files · read only');
  $('scanAllFiles').title=lx('Včetně Windows a malých souborů. Vždy s ochranou do 70 °C. Bez změny fronty. Podrobnosti v CSV.','Includes Windows and small files. Always limited to 70 °C or lower. Queue unchanged. See CSV for details.');
  $('updateNow11').textContent=lx('Aktualizace','Updates');
  $('updateNow11').title=lx('Zkontrolovat aktualizace na GitHubu','Check GitHub for updates');
  labLabel();
  document.documentElement.lang = state.lang;
  $("langCs").classList.toggle("active", state.lang === "cs");
  $("langEn").classList.toggle("active", state.lang === "en");
  if ($("modeEz")) $("modeEz").classList.toggle("active", state.uiMode === "ez");
  if ($("modeAdv")) $("modeAdv").classList.toggle("active", state.uiMode === "advanced");

  document.querySelectorAll("[data-i18n]").forEach(el => {
    const k = el.getAttribute("data-i18n");
    if (k) el.textContent = t(k);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    const k = el.getAttribute("data-i18n-placeholder");
    if (k) el.placeholder = t(k);
  });
  document.querySelectorAll("[data-i18n-title]").forEach(el => {
    const k = el.getAttribute("data-i18n-title");
    if (k) el.title = t(k);
  });
  document.querySelectorAll("[data-i18n-hint]").forEach(el => {
    const k = el.getAttribute("data-i18n-hint");
    if (k) el.setAttribute("data-hint", t(k));
  });

  if ($("hintBox")) $("hintBox").textContent = t("defaultHint");
  renderAdminBadge();
  renderHelp();
  renderDrives(state.lastDrives);
  renderCustomProfiles(state.customProfiles);
  renderDryQueue(state.dryQueue);
  renderQueueTable();
  updateStartButton();
  updateP5();
  if (state.paused) $("btnPause").textContent = t("btnResume");
  else $("btnPause").textContent = t("btnPause");
  const sm = $("statusMsg").textContent;
  if (sm === "Připraveno." || sm === "Ready.") $("statusMsg").textContent = t("readyDot");
  else if (sm === "Hotovo." || sm === "Done.") $("statusMsg").textContent = state.lang === "en" ? "Done." : "Hotovo.";
  else if (sm === "Běh zastaven uživatelem." || sm === "Run stopped by user.") $("statusMsg").textContent = state.lang === "en" ? "Run stopped by user." : "Běh zastaven uživatelem.";
  else if (sm === "Zastaveno." || sm === "Stopped.") $("statusMsg").textContent = state.lang === "en" ? "Stopped." : "Zastaveno.";
  else if (sm === "Pozastaveno uživatelem..." || sm === "Paused by user...") $("statusMsg").textContent = state.lang === "en" ? "Paused by user..." : "Pozastaveno uživatelem...";
  updateStatsUI(state.lastStats);
  updateProgressUI(state.lastProgress, state.running, state.paused);
  updateGraphSummary(state.summary || {});
  renderCompareSummary();
  $("tabRightInfo").textContent = state.lastCsvRows ? t("csvRowsFmt", { n: state.lastCsvRows.toLocaleString(numLoc()) }) : "";
  if (state.historyLoaded) $("histCount").textContent = t("histCountFmt", { shown: state.historyRows.length, tot: state.historyTotal || 0 });
  drawGraph();
  if ($("tab-heatmap")?.classList.contains("active")) loadHeatmapTab();
  if ($("lab20")?.open) xrender(xt);
}

async function setLanguage(lang, notifyBackend = true) {
  state.lang = lang === "en" ? "en" : "cs";
  try { localStorage.setItem("ssd_gr_lang", state.lang); } catch (_) {}
  applyStaticI18n();
  if (notifyBackend && state.ready && window.pywebview?.api?.set_language) {
    const res = await window.pywebview.api.set_language(state.lang);
    if (res && res.title) document.title = res.title;
    showToast(t("toastLang"), "ok");
  }
}

async function hideTray14(){
  const btn=$('btnTray');
  if(btn.disabled)return;
  btn.disabled=true;
  try{
    const r=await window.pywebview.api.minimize_to_tray();
    if(!r?.ok)throw Error();
  }catch{
    showToast(lx('Oznamovací oblast není dostupná. Okno zůstává otevřené.','Notification area unavailable. The window remains open.'),'err');
  }finally{btn.disabled=false}
}
function showToast(msg, kind = "ok") {
  const el = $("toast");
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
 else if(!state.modalResolve)openModal(lx('Chyba','Error'),msg);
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
  cancel.textContent=lx('Zrušit','Cancel');yes.textContent=t('modalContinue');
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
    $("modalCancelBtn").focus();
    inp.focus();
  });
}

function closeModal(result) {
  $("modalBg").classList.remove("open");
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

function updateStartButton() {
  options11();
  showGames();updateEzSummary();
  if (!state.applyMode) {
    $("btnStart").textContent = gameRoot?lx('▶ Herní Scan','▶ Game Scan')+' ('+gameRoots.length+')':t("btnStartDry");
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
  $("queueSub").textContent = (q.game_root?lx('Hry','Games')+' ('+(q.game_roots?.length||1)+') · ':'')+`${shortenPath(q.target || "", 26)}${stopTag}${diskTag}`;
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

async function loadQueueTab(){try{return await loadQueueTabInner()}catch(e){failure131(e)}}
async function loadQueueTabInner() {
  if (!state.ready || !window.pywebview?.api?.get_dry_queue_items) return;
  if(queueWrites)return;
  const read=++queueRead;
  const res = await window.pywebview.api.get_dry_queue_items();
  if(queueWrites||read!==queueRead||!res?.ok||res.dry_queue_ver<state.dryQueueVer)return;
  if(res.dry_queue_ver>state.dryQueueVer)syncDryQueue(res.dry_queue,res.dry_queue_ver);
  itemVersion=res.dry_queue_ver;
  if (!res || !res.ok) return;
  state.queueItems = res.items || [];
  renderQueueTable();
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
  showToast(lx("Ukládám výběr. Zkus to znovu za okamžik.","Saving selection. Please retry shortly."),"warn");
  return true;
}
function persistQueueSelection(sortMode = "keep") {
  if(itemVersion!==state.dryQueueVer){
    showToast(lx("Zkontroluj aktualizovanou frontu.","Review the updated queue."),"warn");
    return loadQueueTab();
  }
  const disabled=state.queueItems.filter(it=>!it.enabled).map(it=>it.path);
  const epoch=queueEpoch;
  queueWrites++;queueRead++;
  queueTail=queueTail.then(async()=>{
    if(epoch!==queueEpoch)return;
    const res=await window.pywebview.api.update_dry_queue_selection(disabled,sortMode,itemVersion);
    if(!res?.ok)throw new Error(res?.error||"Queue");
    itemVersion=state.dryQueueVer=res.dry_queue_ver;
    state.dryQueue=res.dry_queue;
    renderDryQueue(res.dry_queue);
    updateStartButton();
  }).catch(e=>{
    queueEpoch++;itemVersion=-1;
    showToast(String(e),"err");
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

async function scanAllAvailable(){
 if(state.starting)return;
 state.starting=true;
 try{return await scanAllAvailableReserved()}finally{state.starting=false}
}
async function scanAllAvailableReserved(){
  const threshold=Number($('thresholdInput').value.replace(',','.')),block=Number($('blockMbInput').value),
        thermal=$('chkThermal').checked?Number($('thermalMaxInput').value.replace(',','.')):70;
  if(!Number.isFinite(threshold)||threshold<=0||threshold>=1e6||!Number.isInteger(block)||block<1||block>256||
     !Number.isInteger(thermal)||thermal<45||thermal>95)return showToast(lx('Zkontroluj práh, blok a teplotu.','Check threshold, block and temperature.'),'err');
  if(state.running)return;
  const root=$('targetInput').value.trim();
  if(!root)return showToast(lx('Vyber cíl','Choose target'),'err');
  const msg=root+'\n\n'+lx('Pouze čtení včetně systémových a malých souborů. Ignoruje filtry včetně herních. Nepřístupné položky, přesměrování a offline data budou uvedeny v CSV. Nepřipraví soubory k obnově. Původní fronta zůstane beze změny. Může trvat dlouho.','Includes system and small files. Ignores filters including games. Unavailable entries, redirects and offline data are listed in CSV. Read only, no refresh selection. The existing queue stays unchanged. This may take a long time.');
  if(!await openModal($('scanAllFiles').textContent,msg,lx('Spustit čtení','Start reading'))||state.running)return;
  setMode(false);
  switchTab('console');
  try{
    const r=await window.pywebview.api.scan_all_files(root,threshold,block,thermal);
    if(!r.ok)showToast(r.error,'err')
  }catch(e){showToast(String(e),'err')}
}
function setMode(apply) {
  if (state.running) return;
  if (apply && xo.diagnostic) { showToast(lx('Jen diagnostika — Refresh je zablokován.', 'Diagnostics only — Refresh is blocked.'), 'err'); return; }
  state.applyMode = !!apply;
  $("segDry").classList.toggle("active", !state.applyMode);
  $("segApply").classList.toggle("active", state.applyMode);
  renderDryQueue(state.dryQueue);
  updateStartButton();
}

function updateP5() {
  showProfile();
  if ($("chkAvgOnly")?.checked) {
    $("p5Preview").textContent = t("p5Off");
    return;
  }
  const raw = $("thresholdInput").value.trim().replace(",", ".");
  const v = Number(raw);
  $("p5Preview").textContent = Number.isFinite(v) && v > 0 ? `P5: ${Math.round(v * 0.6)}` : t("p5Invalid");
}

function formatEta(sec) {
  if (sec === null || sec === undefined || !Number.isFinite(sec) || sec < 0) return "";
  const s = Math.round(sec);
  if (s < 60) return `~${s} s`;
  const m = Math.floor(s / 60);
  const r = s % 60;
  if (m < 60) return `~${m} min ${r} s`;
  const h = Math.floor(m / 60);
  const rm = m % 60;
  return `~${h} h ${rm} min`;
}

function updateProgressUI(prog, running, paused) {
  state.lastProgress = prog;
  const track = $("progTrack");
  const bar = $("progBar");
  const tbwTrack = $("tbwTrack");
  const tbwBar = $("tbwBar");
  const leftEl = $("progLeft");
  const rightEl = $("progRight");
  if (!track || !bar || !leftEl || !rightEl) return;

  if (!prog || prog.mode === "none") {
    track.classList.remove("indeterminate");
    bar.style.width = "0%";
    tbwTrack.classList.remove("visible");
    leftEl.textContent = running ? t("processing") : t("readyToRun");
    rightEl.textContent = "";
    return;
  }

  const gib = b => ((b || 0) / (1024 ** 3)).toFixed(2);
  const leftParts = [];
  if (prog.mode === 'all_files') {
    track.classList.toggle('indeterminate',!!running);
    bar.style.width=prog.finished&&!running?'100%':'0%';
    if(prog.finished&&!running)leftParts.push(lx('Průchod dokončen','Traversal finished'));
    leftParts.push(lx('Přečteno','Read')+' '+gib(prog.done_bytes)+' GiB');
    if(prog.used_bytes>0)leftParts.push(lx('Obsazeno','Used')+' '+gib(prog.used_bytes)+' GiB');
    leftParts.push(lx('Vynecháno','Skipped')+' '+(prog.skipped||0)+' · '+gib(prog.skipped_bytes)+' GiB');
    if(prog.unknown)leftParts.push(lx('Neznámá velikost','Size unknown')+' '+prog.unknown);
  } else if (prog.mode === 'file_scan' || prog.mode === 'inventory') {
    const measured=prog.mode==='file_scan';
    track.classList.toggle('indeterminate',!!running);
    bar.style.width=prog.finished&&!running?'100%':'0%';
    if(prog.finished&&!running)leftParts.push(lx('Průchod dokončen','Traversal finished'));
    leftParts.push((measured?lx('Změřeno','Measured'):lx('Bez měření','Unmeasured'))+' '+gib(prog.done_bytes)+' GiB');
    if(measured && prog.used_bytes>0){
      const ratio=100*prog.done_bytes/prog.used_bytes;
      leftParts.push(lx('Obsazeno','Used')+' '+gib(prog.used_bytes)+' GiB');
      leftParts.push(lx('Poměr','Ratio')+' '+ratio.toFixed(2)+' %');
      if(!running&&!prog.finished)bar.style.width=Math.min(100,ratio)+'%';
    }
    if(!running&&prog.cur_phase)leftParts.push(escapeHtml(prog.cur_phase));
  } else if (prog.mode === "exact") {
    const pctVal = (prog.pct !== null && prog.pct !== undefined) ? prog.pct : 0;
    track.classList.remove("indeterminate");
    bar.style.width = `${Math.max(0, Math.min(100, pctVal)).toFixed(1)}%`;
    leftParts.push(`<span class="prog-pct">${pctVal.toFixed(1)} %</span>`);
    leftParts.push(`${gib(prog.done_bytes)} / ${gib(prog.total_bytes)} GiB`);
    if (prog.files_total > 0) leftParts.push(`${prog.files_done} / ${prog.files_total} ${t("filesShort")}`);
  } else if (prog.mode === "approx" && prog.pct !== null && prog.pct !== undefined) {
    track.classList.remove("indeterminate");
    bar.style.width = `${Math.max(0, Math.min(100, prog.pct)).toFixed(1)}%`;
    const prefix = running || prog.pct < 100 ? "~" : "";
    leftParts.push(`<span class="prog-pct">${prefix}${prog.pct.toFixed(1)} %</span>`);
    leftParts.push(`${gib(prog.done_bytes)} / ~${gib(prog.total_bytes)} GiB`);
  } else if (prog.mode === "done") {
    track.classList.remove("indeterminate");
    const pctVal = (prog.pct !== null && prog.pct !== undefined) ? prog.pct : 100;
    bar.style.width = `${Math.max(0, Math.min(100, pctVal)).toFixed(1)}%`;
    if (pctVal >= 100) leftParts.push(`<span class="prog-pct">100.0 %</span>`);
    leftParts.push(t("doneGib", { g: gib(prog.done_bytes) }));
  } else if (running) {
    track.classList.add("indeterminate");
    leftParts.push(t("processedGib", { g: gib(prog.done_bytes) }));
  } else {
    track.classList.remove("indeterminate");
    bar.style.width = "0%";
    leftParts.push(t("readyToRun"));
  }

  if (running && prog.cur_file_pct !== null && prog.cur_file_pct !== undefined) {
    const ph = prog.cur_phase ? `${prog.cur_phase} ` : "";
    leftParts.push(`${escapeHtml(ph)}${Math.round(prog.cur_file_pct)} %`);
  } else if (prog.cur_phase && (prog.mode === "done" || prog.pct >= 100 || running)) {
    leftParts.push(escapeHtml(prog.cur_phase));
  }
  leftEl.innerHTML = leftParts.join("  ·  ");

  const rightParts = [];
  if (running && paused) {
    rightParts.push(t("etaPaused"));
  } else if (running && prog.eta_s !== null && prog.eta_s !== undefined) {
    rightParts.push(`ETA: ${formatEta(prog.eta_s)}`);
  }
  if (prog.speed_mb_s !== null && prog.speed_mb_s !== undefined && prog.speed_mb_s > 0) {
    rightParts.push(`${Math.round(prog.speed_mb_s)} MB/s`);
  }
  if (prog.apply_mode && prog.tbw_limit_bytes > 0) {
    const tbwPct = Math.min(100, (prog.tbw_used_bytes / prog.tbw_limit_bytes) * 100);
    const cls = tbwPct >= 95 ? "hot" : (tbwPct >= 80 ? "warn" : "");
    rightParts.push(`<span class="prog-tbw ${cls}">TBW ${gib(prog.tbw_used_bytes)} / ${gib(prog.tbw_limit_bytes)} GiB (${Math.round(tbwPct)} %)</span>`);
    tbwTrack.classList.add("visible");
    tbwBar.style.width = `${tbwPct.toFixed(1)}%`;
    tbwBar.classList.toggle("hot", tbwPct >= 95);
  } else {
    tbwTrack.classList.remove("visible");
  }
  rightEl.innerHTML = rightParts.join("  |  ");
}

function applyPreset(thresh, minMb, method, incSys, full, target, verifySha) {
  if (state.running) return;
  if (target) {restoreGames();$("targetInput").value = target;}
  manualProfile=true;
  $("thresholdInput").value = String(thresh);
  $("minSizeInput").value = String(minMb);
  chooseMethod(method);
  $("chkSystem").checked = incSys;
  $("chkFull").checked = full;
  if (verifySha !== null && verifySha !== undefined) {
    $("chkVerifySha").checked = verifySha;
  }
  syncMethodLocks();
  updateP5();
  highlightActiveDrive();
  scheduleSaveConfig();
  showToast(t("toastPreset"), "ok");
}

function setControlsDisabled(disabled) {
  const ids = [
    "targetInput", "btnBrowse", "segDry", "segApply", "scanAllFiles",
    "preG5", "preG4", "preG3", "preSata", "preOS", "preFull", "methodSelect",
    "thresholdInput", "minSizeInput", "maxWriteInput", "blockMbInput",
    "chkSystem", "chkFull", "chkVerifySha", "chkAvgOnly", "chkAutoTrim", "chkJitter", "chkThermal", "thermalMaxInput", "chkOneDrive", "chkIgnoreLog",
    "chkUseDryQueue", "btnClearQueue", "btnProbeThresh", "btnSaveProfile", "customProfSelect", "btnDelProfile",
    "queueSortSelect", "btnQAll", "btnQNone", "btnQInv", "btnQRem", "btnDelHistory",
    "btnStart", "btnTrim", "gameEdit", "gameOff", "gameOnly"
  ];
  ids.forEach(id => { const el = $(id); if (el) el.disabled = disabled; });
  document.querySelectorAll("#queueBody input[type=checkbox]").forEach(cb => { cb.disabled = disabled; });
  $("btnStop").disabled = !disabled;
  $("btnPause").disabled = !disabled;
  $("ezDrive").disabled=disabled;
  $("resetDefaults").disabled=disabled;
  if (!disabled) applyDiagnosticLock();
  syncMethodLocks();
}

function renderDrives(drives) {
  state.lastDrives = drives || [];
  if(!manualProfile&&!state.running)autoProfile();
  if (state.uiMode==='ez') {updateEzDrives();updateEzSummary()}
  const strip = $("drivesStrip");
  if (!drives || !drives.length) {
    strip.innerHTML = `<div style="padding:10px 14px;color:var(--text-dim);font-size:12px;">${escapeHtml(state.lang === "en" ? "No local fixed drives detected." : "Žádné lokální pevné disky nebyly nalezeny.")}</div>`;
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
    const model = (d.is_locked?lx('Zamčeno · ','Locked · '):'')+(d.model || t("drvLocal"));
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
  const model = (d.is_locked?lx('Zamčeno · ','Locked · '):'')+(d.model || t("drvLocal"));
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
  if(normDriveVal(gameRoot)!==normDriveVal($('targetInput').value))restoreGames();
  updateStartButton();
  $('scope12').textContent=xo.min_age?lx('Min. stáří ','Min. age ')+xo.min_age+' d':'';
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

function syncThermalRowState() {
  const chk = $("chkThermal");
  const row = chk ? chk.closest(".toggle-row") : null;
  if (row) row.classList.toggle("thermal-off", !chk.checked);
}

function scheduleSaveConfig() {
  syncThermalRowState();
  if (!state.ready || state.uiMode === "ez" || !window.pywebview?.api?.save_config) return;
  clearTimeout(state.saveCfgTimer);
  const saved=collectConfig(true);
  state.saveCfgTimer = setTimeout(async () => {
    try{const r=await api12().save_config(saved);if(r?.error)failure131(r.error)}catch(e){failure131(e)}
  }, 400);
}

function applySavedConfig(cfg) {
  if (!cfg || typeof cfg !== "object") return;
  if(cfg.target){restoreGames(cfg);$("targetInput").value=cfg.target}
  if (cfg.method && ["replace", "hybrid", "move", "safe"].includes(cfg.method)) $("methodSelect").value = cfg.method;
  const preset = methodDefaults[$("methodSelect").value];
  cfg = {...preset,...cfg};
  selectAllGroups(cfg.system_exclusions,cfg.excluded_groups);
  if (cfg.threshold !== undefined) $("thresholdInput").value = String(cfg.threshold);
  if (cfg.min_size_mb !== undefined) $("minSizeInput").value = String(cfg.min_size_mb);
  if (cfg.max_write_gb !== undefined) $("maxWriteInput").value = String(cfg.max_write_gb);
  if (cfg.block_mb !== undefined) $("blockMbInput").value = String(cfg.block_mb);
  if (cfg.include_system !== undefined) $("chkSystem").checked = !!cfg.include_system;
  if (cfg.full_refresh !== undefined) $("chkFull").checked = !!cfg.full_refresh;
  if (cfg.avg_only !== undefined) $("chkAvgOnly").checked = !!cfg.avg_only;
  if (cfg.verify_move_sha !== undefined) $("chkVerifySha").checked = !!cfg.verify_move_sha;
  if (cfg.anti_jitter !== undefined) $("chkJitter").checked = !!cfg.anti_jitter;
  if (cfg.skip_onedrive !== undefined) $("chkOneDrive").checked = !!cfg.skip_onedrive;
  if (cfg.ignore_log !== undefined) $("chkIgnoreLog").checked = !!cfg.ignore_log;
  if (cfg.auto_trim !== undefined) $("chkAutoTrim").checked = !!cfg.auto_trim;
  if (cfg.thermal_guard !== undefined) $("chkThermal").checked = !!cfg.thermal_guard;
  if (cfg.thermal_max_c !== undefined) {delete $("thermalMaxInput").dataset.manual;$("thermalMaxInput").value = String(cfg.thermal_max_c);}
  for(const [id,key] of Object.entries(methodSwitches)) $(id).checked=!!cfg[key];
  labLabel();
  if (cfg.queue_order && $("queueSortSelect")) $("queueSortSelect").value = cfg.queue_order;
  updateP5();
  highlightActiveDrive();
}

function renderCustomProfiles(profs) {
  state.customProfiles = profs || {};
  const bar = $("customProfBar");
  const sel = $("customProfSelect");
  const prevVal = sel.value;
  const names = Object.keys(state.customProfiles);
  if (!names.length) {
    bar.style.display = "none";
    sel.innerHTML = "";
    return;
  }
  bar.style.display = "flex";
  sel.innerHTML = `<option value="">${escapeHtml(t("customProfOpt"))}</option>` + names.map(n => `<option value="${escapeHtml(n)}">${escapeHtml(n)}</option>`).join("");
  if (prevVal && names.includes(prevVal)) sel.value = prevVal;
}

async function saveCurrentProfile() {
  if (state.running) return;
  const name = await openInputModal(t("saveProfTitle"), t("saveProfBody"), t("saveProfPh"));
  if (!name) return;
  let res;
  try { res = await window.pywebview.api.save_custom_profile(name, collectConfig(true)); }
  catch(e) { showToast(String(e),'err'); return; }
  if (res && res.ok) {
    renderCustomProfiles(res.profiles);
    showToast(t("toastProfSaved", { n: res.name }), "ok");
  } else if (res && res.error) showToast(res.error, "err");
}

function loadSelectedCustomProfile() {
  if (state.running) return;
  const name = $("customProfSelect").value;
  if (!name || !state.customProfiles[name]) return;
  applySavedConfig(state.customProfiles[name]);manualProfile=true;showProfile();
  scheduleSaveConfig();
  showToast(t("toastProfLoaded", { n: name }), "ok");
}

async function deleteSelectedCustomProfile() {
  if (state.running) return;
  const name = $("customProfSelect").value;
  if (!name) { showToast(t("toastProfPick"), "err"); return; }
  let res;
  try { res = await window.pywebview.api.delete_custom_profile(name); }
  catch(e) { showToast(String(e),'err'); return; }
  if (res && res.ok) {
    renderCustomProfiles(res.profiles);
    showToast(t("toastProfDeleted", { n: name }), "ok");
  } else if(res?.error)showToast(res.error,"err");
}

async function probeThreshold() {
  if (state.running) return;
  const btn = $("btnProbeThresh");
  btn.disabled = true;
  btn.textContent = "...";
  try {
    const res = await window.pywebview.api.probe_drive_threshold($("targetInput").value.trim(), $("blockMbInput").value);
    if (res && res.ok) {
      manualProfile=true;$("thresholdInput").value = String(res.suggested_mb_s);
      if(xo.auto_block&&res.block_hint)$("blockMbInput").value=String(res.block_hint);
      updateP5();
      scheduleSaveConfig();
      if (res.estimated) {
        showToast(t("toastProbeEst", { b: res.bus_type || t("drvLocal"), s: res.suggested_mb_s }), "ok");
      } else {
        showToast(t("toastProbeOk", { m: res.measured_mb_s, n: res.files_used, s: res.suggested_mb_s }), "ok");
      }
    } else showToast(res?.error || t("toastProbeErr"), "err");
  } finally {
    btn.disabled = state.running;
    btn.textContent = "Auto";
  }
}

function collectConfig(forSave = false) {
  const base = {
    target: $("targetInput").value.trim(),
    apply: state.applyMode,
    ...gameState(),
    queue_version: state.dryQueueVer,
    use_dry_queue: !!(state.applyMode && state.useDryQueue && (state.dryQueue?.count || 0) > 0),
    queue_order: $("queueSortSelect")?.value || "avg_asc",
    method: $("methodSelect").value,
    smart_guard:$("chkSmart").checked, system_exclusions:$("chkExclude").checked, hybrid_fallback:$("chkFallback").checked, retry_locked:$("chkRetryLocked").checked, prefer_contiguous:$("chkContiguous").checked, verify_clusters:$("chkMapping").checked,
    excluded_groups:exclusionInputs().filter(el=>el.checked).map(el=>el.dataset.exclusion),
    system_groups_reviewed:!!state.winVolume113?.system && state.winPath113===$('targetInput').value.trim() && state.uiMode!=='ez',
    manual_profile: manualProfile,
    threshold: $("thresholdInput").value,
    min_size_mb: $("minSizeInput").value,
    max_write_gb: $("maxWriteInput").value,
    block_mb: $("blockMbInput").value,
    include_system: $("chkSystem").checked,
    full_refresh: $("chkFull").checked,
    avg_only: $("chkAvgOnly").checked,
    verify_move_sha: $("chkVerifySha").checked,
    anti_jitter: $("chkJitter").checked,
    skip_onedrive: $("chkOneDrive").checked,
    ignore_log: $("chkIgnoreLog").checked,
    auto_trim: $("chkAutoTrim").checked,
    thermal_guard: $("chkThermal").checked,
    thermal_max_c: forSave ? ($("thermalMaxInput").dataset.manual??$("thermalMaxInput").value) : $("thermalMaxInput").value,
  };
  if (!forSave && state.uiMode === "ez") {
    base.use_dry_queue = base.apply && ezQueueMatches(base.target);
    const volume=state.ezVolume;
    const isOs=!!volume?.system;
    const qMethod=base.use_dry_queue ? (state.dryQueue.safe?'safe':state.dryQueue.method) : null;


    return {
      ...base,
      ez_defaults: true,
      ez_guid:volume?.guid,
      threshold:ezProfile(volume).threshold,
      calibrated12:!!(xo.calibrate12&&volume?.calibration?.avg),
      smart_guard:isOs || qMethod==='safe' || !!xo.selective,
      method: isOs || qMethod==="safe" ? "safe" : (qMethod || "replace"),
      min_size_mb: isOs ? "4" : "8",
      max_write_gb: String(wiz.cap),
      block_mb: "16",
      include_system: isOs,
      full_refresh: false,
      avg_only: false,
      verify_move_sha: true,
      anti_jitter: true,
      skip_onedrive: true,
      ignore_log: false,
      auto_trim: false,
      thermal_guard: true,
      thermal_max_c: "70",
    };
  }
  if(!forSave&&full4Active())Object.assign(base,{full4:true,measure4:$('measure4').checked,anti_jitter:false});
  return base;
}

async function onStartClick(){
 if(state.starting)return;
 state.starting=true;
 try{return await onStartClickReserved()}catch(e){showToast(String(e),"err")}finally{state.starting=false}
}
async function onStartClickReserved() {
  if (state.running || queueBusy()) return;
  if (state.uiMode==='ez') {
    const volume=state.ezVolume;
    if (!volume || volume.error || volume.target!==$('targetInput').value.trim()) {
      showToast(volume?.error || lx('Počkej na ověření cíle.','Wait for the target check.'),'err');
      return;
    }
    if (state.applyMode && state.dryQueue?.count && !ezQueueMatches(volume.target)) {
      showToast(lx('Fronta patří jinému cíli. Spusť Scan.','Queue target differs. Run Scan.'),'err');
      return;
    }
  }
  const cfg = collectConfig();
  if(cfg.apply&&cfg.game_root&&!cfg.use_dry_queue){
    showToast(lx('Pro herní výběr nejprve spusť Scan a použij frontu.','Run Game Scan first and use its queue.'),'err');return
  }
  if (cfg.apply && xo.diagnostic) {showToast(lx('Jen diagnostika','Diagnostics only'),'err');return;} labPolicy(cfg);
  if (cfg.apply) {
    let modalTitle = t("applyTitle");
    let modalBody = "";
    let btnText = t("applyBtn");
    const effTarget = (cfg.use_dry_queue && state.dryQueue?.target) ? state.dryQueue.target : cfg.target;
    if(cfg.use_dry_queue){
      const q=state.dryQueue;
      if((q.include_system!=null&&q.include_system!==cfg.include_system) ||
          (q.min_size_mb!=null&&Number(String(cfg.min_size_mb).replace(',','.'))!==Number(q.min_size_mb))){
        showToast(lx("Změnil se rozsah. Zopakuj Scan nebo vrať volby.","Scope changed. Scan again or restore settings.")+
          " · "+q.min_size_mb+" MiB · "+lx("Systémové složky","System folders")+" "+t(q.include_system?'yes':'no'),"err");
        return;
      }
    }
    if(!await prepare113(cfg,effTarget))return;
    const normEff = normDriveVal(effTarget);
    const drvInfo = (state.lastDrives || []).find(d => d.drive && normEff.startsWith(String(d.drive).toUpperCase()));
    const devWarns = [];
    if (drvInfo && drvInfo.media_type === "HDD") devWarns.push(t("hddWarn", { d: drvInfo.drive }));
    if (drvInfo && drvInfo.bus_type === "USB") devWarns.push(t("usbWarn", { d: drvInfo.drive }));
    if (drvInfo && drvInfo.fs_type && drvInfo.fs_type.toUpperCase() !== "NTFS") {
      devWarns.push(state.lang === "en" ? `Filesystem note: ${drvInfo.drive} uses ${drvInfo.fs_type} (NTFS Move/TRIM disabled; safe v1 Replace only).` : `Poznámka k FS: ${drvInfo.drive} používá ${drvInfo.fs_type} (NTFS Move/TRIM nedostupné; jen bezpečný V1 Replace).`);
    }
    if (drvInfo) {
      const hPct = (drvInfo.health_pct !== null && drvInfo.health_pct !== undefined)
        ? Number(drvInfo.health_pct)
        : ((drvInfo.pct_used !== null && drvInfo.pct_used !== undefined) ? Math.max(0, 100 - Number(drvInfo.pct_used)) : null);
      if (drvInfo.crit_warning && drvInfo.crit_warning !== 0) {
        devWarns.push(t("smartWarnCrit", { d: drvInfo.drive, w: "0x" + Number(drvInfo.crit_warning).toString(16).toUpperCase().padStart(2, "0") }));
      }
      if (drvInfo.media_errors && drvInfo.media_errors > 0) {
        devWarns.push(t("smartWarnErr", { d: drvInfo.drive, e: drvInfo.media_errors }));
      }
      if (drvInfo.avail_spare !== null && drvInfo.avail_spare !== undefined && drvInfo.avail_spare_thresh !== null && drvInfo.avail_spare_thresh !== undefined && Number(drvInfo.avail_spare) <= Number(drvInfo.avail_spare_thresh)) {
        devWarns.push(t("smartWarnSpare", { d: drvInfo.drive, s: drvInfo.avail_spare, t: drvInfo.avail_spare_thresh }));
      }
      if (hPct !== null && hPct < 70) {
        devWarns.push(t("smartWarnHealth", { d: drvInfo.drive, h: Math.round(hPct) }));
      }
    }
    if (drvInfo && (cfg.method === "replace" || cfg.method === "hybrid") && (drvInfo.free_gb < 10 || (drvInfo.total_gb > 0 && drvInfo.free_gb / drvInfo.total_gb < 0.05))) {
      devWarns.push(t("spaceWarn", { d: drvInfo.drive, f: drvInfo.free_gb }));
    }
    const spaceWarn = devWarns.join("\n");
    const extraLine = t("extraLineFmt", {
      th: cfg.thermal_guard ? `${t("yes")} (≥ ${cfg.thermal_max_c} °C)` : t("no"),
      at: cfg.auto_trim ? t("yes") : t("no"),
    });

    if (cfg.use_dry_queue && (state.dryQueue?.count || 0) > 0) {
      const q = state.dryQueue;
      const selCnt = q.selected_count !== undefined ? q.selected_count : q.count;
      const selBytes = q.selected_bytes !== undefined ? q.selected_bytes : q.total_bytes;
      const gib = (selBytes / (1024 ** 3)).toFixed(2);
      const warns = [];
      if(q.retry12)warns.push(lx('Bez potvrzeného zrychlení při poslední kontrole. Zvaž vyřazení souborů','No confirmed improvement in last check. Consider deselecting files')+' · '+q.retry12);

      if (q.reloaded) warns.push(lx("Fronta byla načtena z disku. Ověř uložený výběr. Pokud se poslední uložení nezdařilo, zruš obnovu a zopakuj Scan.", "Queue loaded from disk. Check the saved selection. If the last save failed, cancel and repeat Scan."));
      if (q.stopped) warns.push(t("qWarnStopped"));
      const qMethodNorm = q.safe ? "safe" : q.method;
      if (qMethodNorm && qMethodNorm !== cfg.method) warns.push(t("qWarnMethod", { a: qMethodNorm, b: cfg.method }));
      if (q.target && q.target.toLowerCase() !== cfg.target.toLowerCase()) warns.push(t("qWarnTarget", { a: q.target, b: cfg.target }));
      if (cfg.avg_only) warns.push(t("qWarnAvgOnly"));
      if (spaceWarn) warns.push(spaceWarn);
      modalTitle = t("applyQueueTitle");
      modalBody = t("qApplyBody", {
        sel: selCnt.toLocaleString(numLoc()), tot: q.count.toLocaleString(numLoc()), gib,
        tgt: q.target, method: cfg.method, order: cfg.queue_order,
        tbw: cfg.max_write_gb, blk: cfg.block_mb, extra: extraLine,
        warns: warns.length ? "\n\n" + warns.join("\n") : "",
      });
      btnText = t("applyQueueBtn");
    } else {
      const modeDesc = cfg.full_refresh
        ? t("applyModeFull")
        : (cfg.avg_only ? t("applyModeAvg", { t: cfg.threshold }) : t("applyModeSmart", { t: cfg.threshold }));
      modalBody = t("applyBody", {
        tgt: cfg.target, method: cfg.method, mode: modeDesc,
        sys: cfg.include_system ? t("yes") : t("no"),
        min: cfg.min_size_mb, tbw: cfg.max_write_gb, extra: extraLine,
        space: spaceWarn ? "\n\n" + spaceWarn : "",
      });
    }
    if(cfg.method==='hybrid' && state.lastInitInfo?.admin===false)
    modalBody += lx("\n\nV2 bez správce obnoví pouze běžná data. Pro systémové soubory zruš spuštění a otevři aplikaci jako správce.","\n\nWithout administrator rights V2 refreshes regular data only. Cancel and run as administrator for system files.");
  if(cfg.method==='safe'){
    for(;;){
      let p;
      try{p=await window.pywebview.api.v4_preview(cfg)}
      catch(e){showToast(String(e),'err');return}
      if(!p?.ok){showToast(p?.error||t('toastStartErr'),'err');return}
      if(cfg.full4){
        if(!await review4(state.dryQueue,p,cfg,[spaceWarn,state.dryQueue.reloaded?lx('Fronta načtená z disku. Ověř výběr.','Reloaded queue. Verify selection.'):''].filter(Boolean).join('\n')+'\n'))return;
        Object.assign(cfg,{version4:p.version,token4:p.token,backup4:true});break;
      }
      if(p.tasks.length){
        const decision=await new Promise(resolve=>{
          const dlg=document.createElement('dialog');
          dlg.style.cssText='max-width:480px;background:var(--surface);color:var(--text);padding:22px;border-radius:12px';
          const msg=document.createElement('p');
          msg.textContent=lx('Možná údržba Windows nebo nelze zjistit stav. Doporučuji počkat. Jen data zahrnuje běžné soubory v Users mimo AppData bez pevných odkazů. ','Possible Windows maintenance or unknown status. Waiting is recommended. Data only includes regular single-link files under Users outside AppData. ')+p.tasks.join(', ');
          const actions=document.createElement('div');
          actions.className='modal-actions';actions.style.flexWrap='wrap';
          dlg.append(msg,actions);
          for(const [id,title] of [['wait',lx('Odložit','Defer')],['retry',lx('Zkontrolovat znovu','Check again')],['data',lx('Jen data','Data only')]]){
            const b=document.createElement('button');b.textContent=title;b.className='btn';b.onclick=()=>{dlg.close(id);dlg.remove();resolve(id)};actions.append(b)
          }
          dlg.oncancel=()=>{dlg.remove();resolve('wait')};
          document.body.append(dlg);dlg.showModal();
        });
        if(decision==='retry')continue;
        if(decision!=='data')return;
        cfg.data_only4=true;
      }
      cfg.version4=p.version;
      modalBody='V4 System Safe · Admin ✓ · '+lx('místní NTFS','local NTFS')+' ✓ · Disk '+p.disk+'\n'+p.guid+
        '\nSMART ✓ · '+p.temp+' °C / 70 °C · SHA-256 ✓ · '+lx('mapa clusterů a výluky','cluster map and exclusions')+' ✓'+
        '\n'+lx('Dokončený chráněný Scan','Completed protected Scan')+' · '+p.age+' h'+(p.retest?lx(' · přeměřit',' · retest'):'')+
        '\n'+lx('Vybráno','Selected')+' '+p.count+' · ≤ '+p.gib.toFixed(3)+' GiB / '+p.limit+' GiB'+(p.gib>p.limit?lx(' · nad limitem',' · over budget'):'')+
        (cfg.data_only4?'\n'+lx('Jen data v Users mimo AppData','Only data under Users outside AppData'):'')+'\n\n'+modalBody;
      break;
    }
  }
  if(cfg.use_dry_queue&&state.dryQueue?.game_root){
    const q=state.dryQueue;
    modalBody+='\n\n'+lx('Herní fronta','Game queue')+(q.game_archives?lx(' · jen archivy',' · archives only'):'')+'\n'+(q.game_roots||[q.game_root]).join('\n')
  }
  if(!cfg.full4){modalBody += await labEstimate(cfg);
    const ok = await openModal(modalTitle, modalBody, btnText, true);
    if (!ok) return;}
  }
  if(cfg.ez_defaults&&cfg.apply&&(!cfg.use_dry_queue||!wCanWrite()||cfg.queue_version!==wiz.version||state.uiMode!=='ez')){
    showToast(lx('Plán se změnil. Zopakuj Scan.','Plan changed. Repeat Scan.'),'err');return
  }
  if(!cfg.apply){
    wiz.live='';
    if(cfg.ez_defaults&&xo.calibrate12&&window.pywebview.api.measure131){
      const scope=wScope();
      const p=await wCalibrate(cfg);if(!p)return;
      if(state.running||state.applyMode||state.uiMode!=='ez'||scope!==wScope()||state.ezVolume?.guid!==cfg.ez_guid||!xo.calibrate12)return;
      // wCalibrate also records the original profile and fallback reason.
      if(p?.ok&&p.guid===cfg.ez_guid){
        cfg.threshold=p.avg;cfg.calibrated12=false;cfg.live131=true
      }else if(p?.ok||['changed','io'].includes(p?.reason)){
        showToast(p?.error||lx('Zkontroluj disk a opakuj Scan.','Check drive and retry Scan.'),'err');return
      }
    }
  }
  if(cfg.ez_defaults&&!cfg.apply){
    const refScope=wScope();
    wiz.reference=null;
    try{if(api12().wizard_reference)wiz.reference=(await api12().wizard_reference(cfg.target,cfg.ez_guid,gameState()))?.size}catch{}
    if(state.running||state.applyMode||state.uiMode!=='ez'||refScope!==wScope()||state.ezVolume?.guid!==cfg.ez_guid||cfg.target!==$('targetInput').value.trim())return;
    if(!wiz.live)wiz.live=lx('Použitý profil','Applied profile')+' · '+ezProfile(state.ezVolume).label
  }
  const res = await window.pywebview.api.start_job(cfg);
  if (!res.ok) {
    showToast(res.error || t("toastStartErr"), "err");
    return;
  }
  state.running = true;
  wBegan(cfg);
  if (state.uiMode==='ez') rebuildConsole();
  state.paused = false;
  clearTimeout(state.saveCfgTimer);
  state.zoom = null;
  state.dragZoom = null;
  state.renderedPts = [];
  if ($("chartTip")) $("chartTip").style.display = "none";
  state.graphVer = -1;
  state.points = [];
  setControlsDisabled(true);
  $("progTrack").classList.toggle("indeterminate", !cfg.use_dry_queue);
  if (cfg.use_dry_queue) $("progBar").style.width = "0%";
  $("btnPause").textContent = t("btnPause");
  showToast(cfg.use_dry_queue ? t("toastStartedQueue") : (cfg.apply ? t("toastStartedApply") : t("toastStartedDry")), "ok");
}

async function togglePause() {
  const res = await window.pywebview.api.toggle_pause();
  if (res.ok) {
    state.paused = res.paused;
    $("btnPause").textContent = res.paused ? t("btnResume") : t("btnPause");
  }
}

async function stopJob() {
  await window.pywebview.api.stop_job();
  $("btnStop").disabled = true;
  $("btnPause").disabled = true;
}

async function runTrim(){
 if(state.starting)return;
 state.starting=true;
 try{return await runTrimReserved()}finally{state.starting=false}
}
async function runTrimReserved(){try{return await runTrimReservedInner()}catch(e){failure131(e)}}
async function runTrimReservedInner() {
  if (state.running) return;
  const target = $("targetInput").value.trim();
  const res = await window.pywebview.api.run_trim(target);
  if (!res.ok) {
    showToast(res.error || t("toastTrimErr"), "err");
    return;
  }
  state.running = true;
  setControlsDisabled(true);
  $("btnPause").disabled = true;
  $("progTrack").classList.add("indeterminate");
  switchTab("console");
  showToast(t("toastTrimStarted", { d: res.drive }), "ok");
}

function switchTab(name) {
  hideDriveTip();
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === name));
  document.querySelectorAll(".tab-body").forEach(t => t.classList.toggle("active", t.id === "tab-" + name));
  if (name === "graph") {
    requestAnimationFrame(drawGraph);
  } else if (name === "heatmap") {
    loadHeatmapTab();
  } else if (name === "queue") {
    loadQueueTab();
  } else if (name === "history") {
    loadHistory();
  }
}

function setLogFilter(f) {
  state.logFilter = f;
  document.querySelectorAll(".filter-pills .pill").forEach(p => p.classList.toggle("active", p.dataset.filter === f));
  rebuildConsole();
}

function logMatchesFilter(lvl) {
  if (state.uiMode==="ez" || state.logFilter === "all") return true;
  if (state.logFilter === "ok") return lvl === "ok" || lvl === "move";
  if (state.logFilter === "warn") return lvl === "warn" || lvl === "cold";
  if (state.logFilter === "err") return lvl === "err";
  return true;
}

function appendLogs(entries) {
  if (!entries || !entries.length) return;
  const box = $("consoleBox");
  const frag = document.createDocumentFragment();
  for (const e of entries) {
    state.logs.push(e);
    if (logMatchesFilter(e.l)) {
      const safeLvl = ["header","ok","move","cold","jitter","warn","err","info"].includes(e.l) ? e.l : "info";
      const div = document.createElement("div");
      div.className = "log-line log-" + safeLvl;
      div.textContent = String(e.t ?? "").replace(/\n$/, "");
      frag.appendChild(div);
    }
  }
  if (state.logs.length > 5500) {
    state.logs.splice(0, state.logs.length - 4500);
    if ($("tab-console").classList.contains("active")) rebuildConsole();
    return;
  }
  box.appendChild(frag);
  while (box.childNodes.length > 5000) box.removeChild(box.firstChild);
  if ($("chkAutoScroll").checked) box.scrollTop = box.scrollHeight;
}

function rebuildConsole() {
  const box = $("consoleBox");
  box.innerHTML = "";
  const frag = document.createDocumentFragment();
  for (const e of state.logs) {
    if (logMatchesFilter(e.l)) {
      const safeLvl = ["header","ok","move","cold","jitter","warn","err","info"].includes(e.l) ? e.l : "info";
      const div = document.createElement("div");
      div.className = "log-line log-" + safeLvl;
      div.textContent = String(e.t ?? "").replace(/\n$/, "");
      frag.appendChild(div);
    }
  }
  box.appendChild(frag);
  if ($("chkAutoScroll").checked) box.scrollTop = box.scrollHeight;
}

function clearConsole() {
  state.logs = [];
  $("consoleBox").innerHTML = "";
}

async function copyConsole() {
  const txt = state.logs.map(e => e.t).join("");
  if (!txt.trim()) { showToast(t("toastCopyEmpty"), "ok"); return; }
  const ok = await copyTextSafe(txt);
  showToast(ok ? t("toastCopied") : t("toastCopyErr"), ok ? "ok" : "err");
}

function updateStatsUI(st) {
  if (!st) return;
  state.lastStats = st;
  if(state.uiMode==='ez')updateEzSummary();
  const gib = b => (b / (1024 ** 3)).toFixed(2) + " GiB";
  const loc = numLoc();
  $("kpiScanned").textContent = st.scanned_files.toLocaleString(loc);
  $("kpiScannedBytes").textContent = gib(st.scanned_bytes);
  $("kpiCold").textContent = st.cold_files.toLocaleString(loc);
  $("kpiColdBytes").textContent = gib(st.cold_bytes);
  $("kpiRefreshed").textContent = st.refreshed_files.toLocaleString(loc);
  $("kpiRefreshedSub").textContent = `${gib(st.refreshed_bytes)} · Move ${st.moved_files}`;
  $("kpiJitter").textContent = st.jitter_files.toLocaleString(loc);
  $("kpiJitterBytes").textContent = gib(st.jitter_bytes);
  const skipped = (st.cloud_skipped||0) + (st.immovable_skipped || 0) + (st.tbw_skipped || 0) + (st.tbw_oversized_skipped || 0) + (st.cloud_apply_skipped || 0) + (st.modified_skipped || 0) + (st.skipped_missing || 0) + (st.skipped_avg_only || 0);
  $("kpiSkipped").textContent = skipped.toLocaleString(loc);
  const rest=skipped-(st.tbw_skipped||0)-(st.tbw_oversized_skipped||0)-(st.cloud_skipped||0)-(st.cloud_apply_skipped||0);
  $("kpiSkippedSub").title=$("kpiSkippedSub").textContent = `TBW ${(st.tbw_skipped||0)+(st.tbw_oversized_skipped||0)} · Cloud ${(st.cloud_skipped||0)+(st.cloud_apply_skipped||0)} · ${lx('Další','Other')} ${rest}`;
  $("kpiErrors").textContent = (st.errors || 0).toLocaleString(loc);
  const errCard = $("kpiErrCard");
  errCard.classList.toggle("err", (st.errors || 0) > 0);
  $("kpiErrSub").textContent = st.moved_unverified ? t("kpiErrNoSha", { n: st.moved_unverified }) : (st.recovered_replace_warnings ? `Rec: ${st.recovered_replace_warnings}` : ((st.errors || 0) > 0 ? t("kpiErrSeeLog") : "SHA ok"));
}

function updateGraphSummary(s) {
  const f = v => (v === null || v === undefined) ? "—" : Math.round(v);
  const afterTxt = (s.after_cnt || 0) > 0 ? `${f(s.mean_after)} MB/s (${s.after_cnt}×)` : "—";
  const ptsTxt = s.total_pts > s.in_graph ? t("ptsInGraph", { tot: s.total_pts, inG: s.in_graph }) : `${s.total_pts || 0}`;
  const line = t("graphSummaryFmt", {
    minA: (s.min_avg === null || s.min_avg === undefined) ? "—" : `${f(s.min_avg)} MB/s`,
    meanA: (s.mean_avg === null || s.mean_avg === undefined) ? "—" : `${f(s.mean_avg)} MB/s`,
    maxA: (s.max_avg === null || s.max_avg === undefined) ? "—" : `${f(s.max_avg)} MB/s`,
    minP5: (s.min_p5 === null || s.min_p5 === undefined) ? "—" : `${f(s.min_p5)} MB/s`,
    after: afterTxt,
    pts: ptsTxt,
  });
  $("graphSummary").textContent = line;
  return line;
}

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

async function pollLoop() {
  if (!state.ready) return;
  try {
    const data = await window.pywebview.api.poll_state(state.graphVer);
    if(!data?.point_question&&state.pendingPoint113&&state.modalResolve===state.pendingPoint113){
      closeModal(false)
    }
    if(data?.point_question&&state.pointAsked!==data.point_question){
      state.pointAsked=data.point_question;
      openModal(lx('Bod obnovení nebyl ověřen','Restore point unverified'),
        lx('Windows nepotvrdily nový bod. Ověř ochranu systému a limit jednoho bodu za 24 hodin. Pokračovat bez ověřeného bodu? Po 5 minutách se operace zruší.','Windows did not confirm a new point. Check System Protection and the 24-hour limit. Continue without a verified point? This operation cancels after 5 minutes.'),
        lx('Pokračovat bez bodu','Continue without a point'),true).then(ok=>window.pywebview.api.point_decision(data.point_question,ok===true)).catch(e=>{
          state.pointAsked=null;showToast(String(e),'err')
        });state.pendingPoint113=state.modalResolve
    }
    if (data) {
      $("statusMsg").textContent = data.status || "";
      $("statusFile").textContent = data.current_file || "";
      updateStatsUI(data.stats);
      if (data.logs && data.logs.length) appendLogs(data.logs);
      if (data.summary) { state.summary = data.summary; updateGraphSummary(data.summary); }
      if (!queueWrites && data.dry_queue !== undefined) syncDryQueue(data.dry_queue, data.dry_queue_ver);
      if (data.avg_only !== undefined) state.avgOnly = !!data.avg_only;
      updateProgressUI(data.progress, data.running, data.paused);
      state.lastCsvRows = data.csv_rows || 0;
      $("tabRightInfo").textContent = state.lastCsvRows ? t("csvRowsFmt", { n: state.lastCsvRows.toLocaleString(numLoc()) }) : "";

      if (data.graph_ver !== state.graphVer && data.points) {
        state.graphVer = data.graph_ver;
        state.points = data.points;
        state.threshold = data.threshold || state.threshold;
        state.targetLabel = data.target_label || state.targetLabel;
        if ($("tab-graph").classList.contains("active")) drawGraph();
      }

      if(state.running && !data.running)showReview();
      if (state.running !== data.running) {
        state.running = data.running;
        state.paused = data.paused;
        setControlsDisabled(state.running);
        if (state.running && (!data.progress || ['indeterminate','inventory','file_scan','all_files'].includes(data.progress.mode))) {
          $("progTrack").classList.add("indeterminate");
        } else if (!state.running) {
          $("progTrack").classList.remove("indeterminate");
        }
        if (!state.running) {
          $("btnPause").textContent = t("btnPause");
          drawGraph();
          refreshDrives();
          if ($("tab-heatmap")?.classList.contains("active")) loadHeatmapTab();
        }
      } else if (state.running) {
        state.paused = !!data.paused;
        $("btnPause").disabled = data.job_kind === "trim";
        $("btnPause").textContent = state.paused ? t("btnResume") : t("btnPause");
        if (data.job_kind === "trim" && state.prevJobKind !== "trim") {
          switchTab("console");
        }
      }
      state.prevJobKind = data.job_kind || "";
    }
    wPaint();
    state.pollErrCount = 0;
  } catch (_) {
    state.pollErrCount = (state.pollErrCount || 0) + 1;
  }
  const errBackoff = state.pollErrCount ? Math.min(3000, 450 * Math.pow(1.5, Math.min(state.pollErrCount, 5))) : 0;
  state.pollTimer = setTimeout(pollLoop, errBackoff || (state.running ? 160 : 450));
}

async function initApp() {
  if (state.ready) return;
  state.ready = true;holiday13Init();initSky131();wPaint();
  try {
    const savedTheme = localStorage.getItem("ssd_gr_theme");
    applyTheme(savedTheme === "light" ? "light" : "dark", false);
  } catch (_) {
    applyTheme("dark", false);
  }
  try {
    const savedLang = localStorage.getItem("ssd_gr_lang");
    if (savedLang === "en" || savedLang === "cs") state.lang = savedLang;
  } catch (_) {}

  let info = null;
  try {
    info = await window.pywebview.api.get_init_info();
  } catch (e) {
    showToast((state.lang === "en" ? "Init error: " : "Chyba startu: ") + e, "err");
    info = { version: "14.0 Preview", drives: [], dry_queue: {}, dry_queue_ver: 0, last_config: {}, custom_profiles: {} };
  }
  state.lastInitInfo = info;
  restore11(info.layout11);
  if (info.lang === "en" || info.lang === "cs") state.lang = info.lang;
  if (info.theme === "light" || info.theme === "dark") applyTheme(info.theme, false);
  applyUiMode(info.ui_mode === "ez" ? "ez" : "advanced", false);
  $("verLabel").textContent = "v" + info.version;
  window.pywebview.api.set_theme(state.theme);
  state.lastDrives = info.drives || [];
  manualProfile=info.last_config?.manual_profile===true;
  applySavedConfig(info.last_config);
  state.customProfiles = info.custom_profiles || {};
  applyStaticI18n();
  syncDryQueue(info.dry_queue, info.dry_queue_ver);
  if (info.drives && info.drives.length && !$("targetInput").value.trim()) {
    $("targetInput").value = info.drives[0].drive;
  }
  highlightActiveDrive();
  setupHints();
  setupHover();
  window.addEventListener("resize", () => { hideDriveTip(); if ($("tab-graph").classList.contains("active")) drawGraph(); });
  window.addEventListener("blur", hideDriveTip);
  $("drivesStrip").addEventListener("scroll", hideDriveTip, { passive: true });
  $("targetInput").addEventListener("input", () => { highlightActiveDrive(); scheduleSaveConfig(); });
  ["minSizeInput", "maxWriteInput", "blockMbInput", "methodSelect", "chkSystem", "chkFull", "chkVerifySha", "chkOneDrive", "chkIgnoreLog"].forEach(id => {
    const el = $(id);
    if (el) el.addEventListener("change", scheduleSaveConfig);
  });
  $("methodSelect").addEventListener("change", () => chooseMethod($("methodSelect").value));
  document.querySelectorAll('input[name="xAxis"]').forEach(r => r.addEventListener("change", resetGraphZoom));
  updateP5();
  drawGraph();
  if(info.update_check){
    await window.pywebview.api.update_ready();
  }
  await labInit();
  if(info.offer_setup&&!document.querySelector('dialog[open]'))firstSetup111();
  highlightActiveDrive();
  if(info.last_config?.manual_profile===true){
    applySavedConfig(info.last_config);manualProfile=true;autoKey='';autoProfile(false);showProfile();calibratedHint12()
  }else autoProfile(true);
  for(const id of ['thresholdInput','minSizeInput'])$(id).addEventListener('input',()=>{manualProfile=true;showProfile()});
  $('targetInput').addEventListener('change',()=>{manualProfile=false;autoProfile(true)});
  $('blockMbInput').addEventListener('change',calibratedHint12);
  pollLoop();
  state.telemetryTimer = setInterval(refreshDrives, 6000);
}

let xo={},xr='',xc=-1,xq='',xt=0,xgen=0,hmGen=0;
const methodSwitches = {
  chkSystem: 'include_system', chkFull: 'full_refresh', chkVerifySha: 'verify_move_sha',
  chkAvgOnly: 'avg_only', chkAutoTrim: 'auto_trim', chkJitter: 'anti_jitter',
  chkThermal: 'thermal_guard', chkOneDrive: 'skip_onedrive', chkIgnoreLog: 'ignore_log',
  chkSmart: 'smart_guard', chkExclude: 'system_exclusions', chkFallback: 'hybrid_fallback', chkRetryLocked: 'retry_locked', chkContiguous:'prefer_contiguous', chkMapping:'verify_clusters'
};
const methodDefaults = {
  "replace": {
    "include_system": false,
    "full_refresh": false,
    "verify_move_sha": false,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": false,
    "retry_locked": false,
    "prefer_contiguous": false,
    "verify_clusters": false
  },
  "hybrid": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": true,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  },
  "move": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": false,
    "system_exclusions": false,
    "hybrid_fallback": false,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  },
  "safe": {
    "include_system": true,
    "full_refresh": false,
    "verify_move_sha": true,
    "avg_only": false,
    "auto_trim": false,
    "anti_jitter": true,
    "thermal_guard": true,
    "skip_onedrive": true,
    "ignore_log": false,
    "smart_guard": true,
    "system_exclusions": true,
    "hybrid_fallback": false,
    "retry_locked": true,
    "prefer_contiguous": true,
    "verify_clusters": true
  }
};

function exclusionInputs() {
  return [...document.querySelectorAll('[data-exclusion]')];
}
function syncGroupCount() {
  const inputs = exclusionInputs();
  const count = inputs.filter(input=>input.checked).length;
  $('chkExclude').checked = count === inputs.length;
  $('chkExclude').indeterminate = count > 0 && count < inputs.length;
  $('groupCount').textContent = count + ' / ' + inputs.length;
}
function selectAllGroups(all, selected=[]) {
  for (const input of exclusionInputs()) {
    input.checked = mandatoryGroup(input) || all || (Array.isArray(selected) && selected.includes(input.dataset.exclusion));
  }
  syncGroupCount();
}
function mandatoryGroup(input){
  return !!state.winVolume113?.system && ['registry','updates'].includes(input.dataset.exclusion);
}
function setProtectionVolume(v){
  const wasSystem=!!state.winVolume113?.system;
  state.winVolume113=v;
  if(v?.system&&!wasSystem){
    state.dataGroups=exclusionInputs().filter(el=>el.checked).map(el=>el.dataset.exclusion);
    selectAllGroups(true);
  }else if(!v?.system&&wasSystem){
    selectAllGroups(false,state.dataGroups);
  }
  syncMethodLocks();
}
function syncMethodLocks() {
  const method = effective11();
  const safe = method === 'safe';
  const selective = !!xo.selective;
  const forced = safe ? methodDefaults.safe : selective ?
    {verify_move_sha:true,anti_jitter:true,thermal_guard:true,smart_guard:true,
     skip_onedrive:true,full_refresh:false,auto_trim:!!xo.auto,hybrid_fallback:false,retry_locked:false,verify_clusters:true,prefer_contiguous:true} : {};
  for (const [id,key] of Object.entries(methodSwitches)) {
    const input = $(id);
    const fixed = Object.hasOwn(forced,key);
    if (fixed) input.checked = forced[key];
    input.disabled = state.running || fixed || (id==='chkAutoTrim' && xo.diagnostic)
      || ((id==='chkFallback' && method!=='hybrid') || (['chkRetryLocked','chkContiguous','chkMapping'].includes(id) && method==='replace'));
    if ((id==='chkFallback' && method!=='hybrid') || (['chkRetryLocked','chkContiguous','chkMapping'].includes(id) && method==='replace')) input.checked=false;
  }
  for (const input of exclusionInputs()) {
    input.disabled = safe || state.running || mandatoryGroup(input);
    if (safe || mandatoryGroup(input)) input.checked=true;
  }
  syncGroupCount();
  const temp=$('thermalMaxInput');
  if(safe){
    if(temp.dataset.manual==null||temp.value!=='70')temp.dataset.manual=temp.value;
    temp.value='70'
  }else if(temp.dataset.manual!=null){
    temp.value=temp.dataset.manual;delete temp.dataset.manual
  }
  $('thermalMaxInput').disabled = state.running || safe;
  $('chkUseDryQueue').disabled = state.running || safe || selective;
  if ((safe || selective) && state.dryQueue?.count) {
    state.useDryQueue = true;
    renderDryQueue(state.dryQueue);
  }
  for(const button of document.querySelectorAll('[data-method-choice]')) {
    button.setAttribute('aria-pressed',String(button.dataset.methodChoice===effective11()));
    button.disabled=state.running;
  }
  $('methodNotice').textContent = safe
    ? lx('v4 · Pevné ochrany, 70 °C. Refresh vyžaduje dokončený Scan v4.','v4 · Fixed safeguards, 70 °C. Refresh requires a completed v4 Scan.')
    : selective ? lx('SSD Lab · Výběr bloků vynucuje Move a ochrany.','SSD Lab · Selective forces Move and safeguards.')
    : state.winVolume113?.system ? lx('Windows · Registry a aktualizace jsou chráněné. Boot a EFI se vynechají. Recovery jen ve V4.','Windows · Registry and updates protected. Boot and EFI skipped. Recovery requires V4.')
    : lx('Vlastní volby platí do další volby metody.','Custom settings apply until you select a method again.');
  syncThermalRowState();
  options11();
  updateP5();
}
function chooseMethod(method) {
  if (state.running) return;
  $('methodSelect').value = method;
  for (const [id,key] of Object.entries(methodSwitches)) $(id).checked = methodDefaults[method][key];
  selectAllGroups(!!state.winVolume113?.system || methodDefaults[method].system_exclusions);
  $('customProfSelect').value='';
  labLabel();
  scheduleSaveConfig();
}
async function resetDefaults() {
  if (state.running) return;
  const title=lx('Výchozí nastavení','Reset defaults');
  const message=lx('Vrátit nastavení obnovy a SSD Lab na výchozí hodnoty? Aktivní plán se vypne. Profily, historie, fronta a režim Jen diagnostika zůstanou zachovány.',
    'Reset refresh and SSD Lab settings and disable the active schedule? Profiles, history, queue and diagnostics mode are retained.');
  if (!await openModal(title,message,lx('Obnovit','Reset'),false) || state.running) return;
  clearTimeout(state.saveCfgTimer);
  try {
    const result=await window.pywebview.api.reset_defaults();
    if (!result.ok) throw Error(result.error);
    manualProfile=false;autoKey='';applied12='';wiz.cap=120;wReset();
    state.wp113=null;$('slow4').checked=true;
    xo=result.options;
    restoreGames();applyUiMode("advanced");
    setMode(false);
    $('customProfSelect').value='';
    applySavedConfig(result.config);
    labLabel();syncMethodLocks();calibratedHint12();
    showToast(title,'ok');
  } catch(error) { showToast(String(error),'err'); }
}


function lx(c,e){return state.lang==='en'?e:c}
function xe(v){return escapeHtml(String(v??'—'))}
function xd(t){return t?new Date(t*1000).toLocaleString():'—'}
function xn(v){return Number.isFinite(v)?+v.toFixed(2):'—'}
function xbtn(label,action,cl='btn btn-sm',disabled=false,title=''){return '<button type="button" class="'+cl+'" onclick="'+action+'"'+(disabled?' disabled':'')+(title?' title="'+xe(title)+'"':'')+'>'+xe(label)+'</button>'}
function xnote(s){const el=$('xnote');if(el)el.textContent=String(s||'')}
function hmNote(s){const el=$('hmNote');if(el)el.textContent=String(s||'')}
function applyDiagnosticLock(){
 const diag=!!xo.diagnostic;
 const running=!!state.running;
 const lockMsg=lx('Blokováno režimem Jen diagnostika (SSD Lab → Nastavení).','Blocked by Diagnostics-only mode (SSD Lab → Settings).');
 if(diag&&state.applyMode&&!running){
  state.applyMode=false;
  $('segDry')?.classList.add('active');
  $('segApply')?.classList.remove('active');
  renderDryQueue(state.dryQueue);
 }
 const segApply=$('segApply');
 if(segApply){
  segApply.disabled=running||diag;
  segApply.setAttribute('data-hint',diag?lockMsg:t('hintSegApply'));
  segApply.title=diag?lockMsg:'';
 }
 const btnTrim=$('btnTrim');
 if(btnTrim){
  btnTrim.disabled=running||diag;
  btnTrim.title=diag?lockMsg:'';
 }
 const chkAuto=$('chkAutoTrim');
 if(chkAuto){
  chkAuto.disabled=running||diag;
  if(diag)chkAuto.checked=false;
 }
 const btnStart=$('btnStart');
 if(btnStart&&!running){
  btnStart.disabled=!!(diag&&state.applyMode);
  btnStart.title=(diag&&state.applyMode)?lockMsg:'';
 }
 updateStartButton();
}
function isSafeMethod(){return $('methodSelect')?.value==='safe';}
function labLabel(){
 const btn=$('labBtn');
 if(btn){
  btn.textContent='SSD Lab'+(xo.diagnostic?' · '+lx('Jen čtení','Read only'):'')+(isSafeMethod()?' · v4 Safe':'')+(xo.selective?' · Select':'')+(xo.adaptive?' · Auto':'');
  btn.style.color=xo.diagnostic?'var(--amber)':'var(--accent)';
  btn.style.borderColor=xo.diagnostic?'rgba(251,191,36,0.5)':'';
 }
 applyDiagnosticLock();
 syncMethodLocks();
}
async function labInit(){
 try{xo=await window.pywebview.api.lab_options();labLabel();
 if(state.lastInitInfo?.update_check&&state.lastInitInfo?.probe_only)return;
 if(xo.check_updates===true)setTimeout(startupUpdate,1500);
 const tick=async()=>{try{const r=await window.pywebview.api.lab_tick(false);if(r.error)showToast(r.error,'err')}catch(e){showToast(String(e),'err')}};
 setInterval(tick,60000);
 const pending=await window.pywebview.api.lab_pending();
 if(pending?.error)throw Error(pending.error);
 if(pending)showToast(lx('SSD Lab → Obnova · neuzavřené operace ','SSD Lab → Recovery · pending operations ')+pending,'warn');
 tick()
 }catch(e){showToast(String(e),'err')}
}
function labPolicy(c){
 if(c.method==='safe'||xo.selective){
  const nextMethod=(c.method==='safe')?'safe':'move';
  Object.assign(c,{method:nextMethod,anti_jitter:true,verify_move_sha:true,thermal_guard:true,skip_onedrive:true,full_refresh:false,auto_trim:nextMethod!=='safe' && !!xo.auto});
 }
}
async function labEstimate(c){
 let s='\n\nSSD Lab · '+[(c.method==='safe')&&'v4 System Safe',xo.selective&&'Selective',xo.adaptive&&lx('adaptivní','adaptive'),c.method,c.auto_trim?'TRIM':''].filter(Boolean).join(' · ');
 if(!c.use_dry_queue)return s+'\n'+lx('Pro odhad zápisu a času použij frontu Scanu.','Use a Scan queue for write and time estimates.');
 const r=await window.pywebview.api.lab_estimate();
 return s+'\n'+lx('Odhad zápisu','Estimated writes')+' ≈ '+(r.bytes/1073741824).toFixed(3)+' GiB · '+lx('čas','time')+' ≈ '+(r.seconds?Math.ceil(r.seconds/60)+' min':'—')
}
let mapKind='share12',mapSize=512,mapZoom=1;
let calSeq12=0, verifiedRun12='';
function openMaps12(id,checked){
 xr=id; mapKind='share12';xc=-1;xq='';verifiedRun12=checked?id:'';
 if(state.uiMode==='ez')setUiMode('advanced');
 switchTab('heatmap');
}
$('blockMbInput').addEventListener('change',calibratedHint12);
function shareColor12(v){
 return ['#36c995','#81c868','#e2c34b','#ed8e44','#e45058','#a672e2'][[1,5,15,40,75].filter(x=>v>=x).length]
}
function diffColor12(v){return v>0?'#35bf97':v<0?'#f06770':'#8c99aa'}
function calibratedHint12(){
 const box=$('cal12'),api=window.pywebview?.api,seq=++calSeq12;
 if(!box)return;
 box.replaceChildren();
 if(!xo.calibrate12||!api?.calibration||state.running||full4Active())return;
 const target=$('targetInput').value.trim(),block=+$('blockMbInput').value;
 api.calibration(target,block).then(p=>{
   if(seq!==calSeq12||target!==$('targetInput').value.trim()||block!==+$('blockMbInput').value)return;
   if(!p?.avg){
     box.textContent=lx('Kalibrace · čeká na stabilní Scan','Calibration · awaiting stable Scan');
     return
   }
   const btn=document.createElement('button');btn.className='btn btn-sm';
   btn.textContent=lx('Použít','Apply')+' '+p.avg+' MB/s';
   btn.title='P90 '+p.reference+' · '+lx('Medián','Median')+' '+p.median+' MB/s · n='+p.count;
   btn.onclick=()=>{
     if(state.running||target!==$('targetInput').value.trim()||block!==+$('blockMbInput').value||full4Active())return;
     manualProfile=true;$('thresholdInput').value=String(p.avg);updateP5();scheduleSaveConfig();showProfile()
   };
   box.append(btn,document.createTextNode('  P5 '+p.p5+' · '+p.count+' '+lx('vzorků','samples')))
 }).catch(()=>{})
}
function panel12(e){
 if(!e)return '';
 const counts=[['recovered','Splněno','Recovered','#36c995'],['improved','Zrychleno','Improved','#dfbc4c'],
 ['mismatch','Neshoda SHA-256','SHA-256 mismatch','#f06770'],['slow','Stále pomalé','Still slow','#f06770'],['regressed','Zhoršení','Regressed','#b698e7'],['unknown','Neověřeno','Unknown','#8998ac']];
 const rows=e.details||[];
 const yes=e.verified>0;
 return '<section class="effect12"><div class="xline"><strong>'+lx('Účinnost obnovy','Refresh effectiveness')+'</strong> '+
 (e.eligible?xbtn(lx('Přeměřit obnovené','Verify refreshed files')+' · '+gib12(e.bytes)+' GiB','startVerification12(this.dataset.run)','btn btn-primary btn-sm',state.running).replace('<button ','<button data-run="'+xe(e.id)+'" '):'')+'</div>'+
 '<div class="score12">'+[[lx('Obnoveno','Refreshed'),e.total],['SHA-256',e.sha+' / '+e.total],[lx('Alokace','Allocation'),e.mapped?e.allocation+' / '+e.mapped:'—'],
 [lx('Ihned po','Immediate'),e.gain==null?'—':(e.gain>0?'+':'')+e.gain+' %'],[lx('Přeměřeno','Rechecked'),e.verified+' / '+e.total],
 [lx('Kontroly ≥30 dní','Checks ≥30 days'),e.longterm||'—']].map(([name,value])=>'<div>'+name+'<b>'+value+'</b></div>').join('')+'</div>'+
 (yes?'<div class="strip12">'+counts.map(([k,a,b,col])=>'<i style="background:'+col+';flex:'+e[k]+'"></i>').join('')+'</div>':'<p>'+lx('Trvalé zrychlení zatím nebylo potvrzeno.','Lasting improvement has not yet been confirmed.')+'</p>')+
 '<div class="xline">'+counts.map(([k,a,b,c])=>'<span><i style="color:'+c+'">●</i> '+lx(a,b)+' '+e[k]+'</span>').join(' · ')+'</div>'+
 (e.mismatch?'<p style="color:var(--red)">'+lx('Neshoda SHA-256','SHA-256 mismatch')+' · '+e.mismatch+'</p>':'')+
 (e.failed?'<p style="color:var(--scope-warning,#ed955d)">'+lx('Neúspěšné kontroly, zkontroluj log','Failed checks, inspect log')+' · '+e.failed+'</p>':'')+
 (e.changed_id?'<p>'+lx('Nové ID po výměně','New ID after replacement')+' · '+e.changed_id+'</p>':'')+
 (rows.length?'<details><summary>'+lx('Výsledky souborů · prvních 200','File results · first 200')+'</summary>'+xtable([lx('Soubor','File'),lx('Před','Before'),lx('Po','After'),lx('Kontrola','Recheck'),lx('Stav','Status')],rows.map(r=>[xe(r[0]),...r.slice(1,4).map(n=>n==null?'—':xn(n)),lx(...(counts.find(x=>x[0]===r[4])||counts.find(x=>x[0]==='unknown')).slice(1,3))]))+'</details>':'')+'</section>'
}
async function startVerification12(id){
 if(state.running||!id)return;
 if(!await confirm131(lx('Přečíst a znovu ověřit SHA-256 obnovených souborů? Tato kontrola nezapisuje do hry.','Read refreshed files and verify SHA-256 again? This check will not write to the game.')))return;
 try{
  const r=await api12().verify_refresh(id);
 if(r.invalid)showToast(lx('Vynechané vadné záznamy','Skipped invalid records')+' · '+r.invalid,'warn');
  if(!r.ok)return showToast(r.error||'Busy','err');
  if($('review6').open)$('review6').close();
  showToast(lx('Kontrolní čtení spuštěno','Verification started'),'ok')
 }catch(e){showToast(String(e),'err')}
}
function mapCanvas12(canvas,cells,delta,selected){
 const cols=Math.sqrt(cells.length*2), rows=cols/2, step=Math.max(6,Math.floor(896/cols));
 canvas.width=cols*step;canvas.height=rows*step;
 const g=canvas.getContext('2d');
 cells.forEach((v,i)=>{
   const x=i%cols*step,y=Math.floor(i/cols)*step;
   g.fillStyle=v?(delta?diffColor12(v[0]):shareColor12(v[0])):'#52617645';g.fillRect(x,y,step-1,step-1);
   if(i===selected){g.strokeStyle='white';g.strokeRect(x,y,step-1,step-1)}
 })
}
function drawPanels12(v){
 const canvases=document.querySelectorAll('#paired12 canvas');
 canvases.forEach((c,j)=>{
   const a=v.panels[j],cols=Math.sqrt(a.length*2);
   mapCanvas12(c,a,j===2,xc);
   const pick=e=>Math.floor(e.offsetY/c.clientHeight*cols/2)*cols+Math.floor(e.offsetX/c.clientWidth*cols);
   c.onmousemove=e=>{
     const i=pick(e);
     c.title='#'+i+' · '+v.panels.map((p,k)=>p[i]?p[i][0]+(k===2?' pp':' %'):'—').join(' / ')
   };
   c.onclick=e=>{const i=pick(e);if(a[i]){mapKind=['share12','after12','delta12'][j];xfilter(i)}}
 })
}
function exportPanels12(){
 const list=[...document.querySelectorAll('#paired12 canvas')];
 if(!list.length)return;
 const out=document.createElement('canvas'),g=out.getContext('2d');
 out.width=1980;out.height=460;g.fillStyle='#101926';g.fillRect(0,0,out.width,out.height);
 g.fillStyle='#ecf4ff';g.font='bold 22px Segoe UI';g.fillText('SSD Gentle Refresh 14.0   /   '+lx('Pomalá data podle původního umístění','Slow data by original position'),24,34);
 list.forEach((c,i)=>{g.fillText(c.previousElementSibling.textContent,24+655*i,76);g.drawImage(c,24+655*i,90,630,315)});
 g.font='18px Segoe UI';g.fillText(lx('Změna v procentních bodech · zelená zlepšení · červená zhoršení · tmavá bez měření','Percentage points · green improved · red regressed · dark unmeasured'),24,440);
 api12().save_png_data(out.toDataURL('image/png')).then(r=>hmNote(r.error||r.path||'PNG'))
}
async function historical12(other){
 try{
 const rid=xr;
 if(!other){$('history12').replaceChildren();return}
 const v=await api12().comparison12(rid,other,mapSize);
 if(xr!==rid||!$('history12')||$('other12').value!==other)return;
 $('history12').innerHTML=v.error?xe(v.error):'<p>'+lx('Shodné soubory','Comparable files')+' · '+v.matched+'</p>'+xtable([lx('Soubor','File'),lx('Dříve','Earlier'),lx('Vybráno','Selected'),'Δ %'],v.changes.map(r=>r.map(xe)))
 }catch(e){failure131(e)}
}
function comparisonHtml12(v,d){
 const e=d?.effect;
 const history=v.runs.filter(r=>r.id!==xr&&r.disk===v.run.disk&&r.mode==='DRY-RUN'&&r.ts<v.run.ts);
 let html=e?panel12({...e,id:xr}):'';
 if(e?.verified)html+='<p>'+xbtn(lx('Ihned po obnově','Immediately after'),"openMaps12(xr,false)",'btn btn-sm',verifiedRun12!==xr)+' '+xbtn(lx('Po kontrolním čtení','After recheck'),"openMaps12(xr,true)",'btn btn-sm',verifiedRun12===xr)+'</p>';
 if(d?.panels?.[2].some(Boolean)){
   html+='<div class="xline"><b>'+lx('Pomalá data · původní poloha souborů','Slow data · original file positions')+'</b>'+xbtn('PNG','exportPanels12()')+'</div><div id="paired12">'+[lx('Před','Before')+' %',(verifiedRun12===xr?lx('Kontrola','Recheck'):lx('Po','After'))+' %',lx('Změna','Change')+' · pp'].map(label=>'<div><b>'+label+'</b><canvas></canvas></div>').join('')+'</div><p>'+lx('Pouze spárovaná data. Zelená značí pokles podílu pomalých dat, červená nárůst.','Matched data only. Green means a lower share of slow bytes, red means a higher share.')+'</p>'
 }
 if(!e&&v.run.mode==='DRY-RUN'&&history.length)html+='<select class="input" id="other12" onchange="historical12(this.value)"><option value="">'+lx('Porovnat s dřívějším Scanem…','Compare with an earlier Scan…')+'</option>'+history.map(r=>'<option value="'+xe(r.id)+'">'+xd(r.ts)+' · '+xe(r.target)+'</option>').join('')+'</select><div id="history12"></div>';
 return html
}


function mapHtml(cells) {
 const modes={share12:['Pomalá data','Slow bytes','%'],after12:['Po obnově','After refresh','%'],delta12:['Změna','Change','pp'],avg12:['Průměr','Average','MB/s'],p512:['P5 souborů','File P5','MB/s'],speed:['Minimum','Minimum','MB/s'],latency:['Latence','Latency','ms'],
 age:['Stáří souboru','File age',lx('dní','days')],slow:['Pomalé bloky','Slow blocks','%'],
 refresh:['Obnovené','Refreshed',''],errors:['Chyby čtení','Read errors',''],gain:['Změna AVG','AVG change','%']};
 const menu=Object.entries(modes).map(([k,v])=>'<option value="'+k+'" '+(mapKind===k?'selected':'')+'>'+lx(v[0],v[1])+'</option>').join('');
 const sizes=[512,2048,8192].map(n=>'<option '+(mapSize===n?'selected':'')+'>'+n+'</option>').join('');
 const band=[0,1,5,15,40,75].map(k=>'<span style="color:'+shareColor12(k)+'">■ '+k+'%</span>').join(' ');
 const legend={share12:band,after12:band,delta12:lx('zelená zlepšení · červená zhoršení','green improved · red regressed'),avg12:'MB/s',p512:lx('Nejnižší P5 souboru','Lowest file P5'),speed:'<60% · <100% · ≥100%',latency:'≥20 · ≥5 · <5 ms',age:'≥365 · ≥90 · <90 d',slow:'≥50 · ≥10 · <10 %',gain:'<−5 · ±5 · >5 %',errors:lx('Chyba','Error'),refresh:lx('Obnoveno','Refreshed')};
 const cols=Math.sqrt(mapSize*2);
 const buttons=cells.map((c,i)=>{
   let color='#8193a338';
   if(c){
     const [value,limit]=c;
     const rating={speed:value<limit*.6?0:value<limit?1:2,latency:value>=20?0:value>=5?1:2,
       age:value>=365?0:value>=90?1:2,slow:value>=50?0:value>=10?1:2,
       gain:value< -5?0:value<=5?1:2,errors:0,refresh:2};
     color=mapKind==='delta12'?diffColor12(value):['share12','after12'].includes(mapKind)?shareColor12(value):
       mapKind==='avg12'?'hsl(199 72% '+(24+Math.min(49,Math.log2(1+value)*3.3))+'%)':
       mapKind==='p512'?(value<limit*.6?'#ed775c':'#20b99a'):['#ef675c','#e6ac46','#22ae93'][rating[mapKind]];
   }
   return '<button title="#'+i+' · '+(c?c[0]+' '+modes[mapKind][2]+(c[2]?' · '+(c[2]/1048576).toFixed(2)+' MiB':''):'—')+'" style="background:'+color+';height:'+Math.max(6,Math.round(430/cols*mapZoom))+'px;'+(i===xc?'outline:2px solid currentColor':'')+'" '+(c?'onclick="xfilter('+i+')"':'disabled')+'></button>';
 }).join('');
 return '<div class="xline"><select class="input" style="width:auto" onchange="mapKind=this.value;xfilter(-1)">'+menu+'</select><select class="input" style="width:auto" onchange="mapSize=Number(this.value);xfilter(-1)">'+sizes+'</select>'+xbtn('−','zoomMap(-1)')+Math.round(mapZoom*100)+'%'+xbtn('+','zoomMap(1)')+' · '+legend[mapKind]+' · '+lx('šedá bez dat','grey unknown')+'</div><div id="mapViewport" style="overflow:auto;max-height:42vh"><div id="xgrid" style="width:'+mapZoom*100+'%;grid-template-columns:repeat('+cols+',minmax(0,1fr));gap:2px">'+buttons+'</div></div>';
}
function zoomMap(delta){
 mapZoom=Math.min(4,Math.max(1,mapZoom+delta*.5));
 const grid=$('xgrid');
 grid.style.width=mapZoom*100+'%';
 for(const b of grid.children)b.style.height=Math.max(6,Math.round(430/Math.sqrt(mapSize*2)*mapZoom))+'px';
 const bar=$('mapViewport').previousElementSibling;
 for(const node of bar.childNodes)if(node.nodeType===3&&/^\d+%$/.test(node.textContent))node.textContent=mapZoom*100+'%';
}
function bindMap(){
 $('mapViewport').addEventListener('wheel',e=>{
   if(e.ctrlKey||e.shiftKey)return;
   e.preventDefault();zoomMap(Math.sign(-e.deltaY));
 },{passive:false});
}
function outcomeHtml(d){
 const o=d.outcome;
 if(!o)return '';
 const size=n=>(n/2**30).toFixed(2)+' GiB';
 const metrics=[['avg','AVG MB/s'],['p5','P5 MB/s'],['slow',lx('Pomalé bloky','Slow blocks')]];
 const rows=metrics.filter(([k])=>o[k]).map(([k,name])=>[name,...o[k],o[k][0]?((o[k][1]/o[k][0]-1)*100).toFixed(1)+'%':'—']);
 let html='<h3>'+lx('Přínos obnovy','Refresh results')+'</h3>';
 if(rows.length)html+=xtable(['',lx('Před','Before'),lx('Po','After'),'Δ'],rows);
 html+='<p>'+lx('Zrychlení','Faster')+' '+size(o.improved)+' · ±5 % '+size(o.flat)+' · '+lx('Zpomalení','Slower')+' '+size(o.slower)+'</p><p>'+lx('Zapsáno','Written')+' '+size(d.stats?.refreshed_bytes||0)+' · '+lx('Bez porovnání','Unpaired')+' '+o.unpaired+' · '+xe(d.before?.temp_c)+' → '+xe(d.after?.temp_c)+' °C</p>';
 if(d.stop_low)html+='<b>'+lx('Zastaveno kvůli malému přínosu','Stopped for low gain')+'</b>';
 if(d.saved_seconds!=null)html+='<p>'+lx('Odhad úspory při jednom čtení','Estimated savings for one read')+' · '+xn(d.saved_seconds)+' s</p>';
 if(d.checks?.length)html+=xtable([lx('Kontrola','Check'),lx('Cesta','Path'),'Refresh','MB/s'],d.checks.map(([p,t,status,avg,orig])=>[xd(t),xe(p),xn(orig),status===1?xn(avg):status===-2?'⚠ SHA-256':status?'⚠':'…']));
 return html;
}
async function showReview(){try{return await showReviewInner()}catch(e){failure131(e)}}
async function showReviewInner(){
 let r=await window.pywebview.api.review_result();
 if(!r.mode||state.lastReview===r.id){
   if(!r.mode&&state.uiMode==='ez'&&!state.running&&wiz.started==='guide'){wiz.started='';wPage(1)}
   return
 }
 state.lastReview=r.id;
 if(r.mode==='CHECK12'){openMaps12(r.origin,true);return}
 if(r.mode==='DRY-RUN'){calibratedHint12();if(state.uiMode==='ez')updateEzDrives12()}

 if(r.mode==='DRY-RUN'&&wiz.started==='guide'&&wiz.scope===wScope()){
   if(r.version!==state.dryQueueVer){wReset();wRefresh();return}
   const full=await api12().review_result('',r.version,wiz.cap);
   if(full.id!==r.id||!full.selection||wiz.scope!==wScope()||state.running){wReset();wRefresh();showToast(full.error||'Scan changed','err');return}
   r=full;wiz.scan=r;wiz.version=r.version;wiz.estimate=null;wiz.started='';wPage(2);
   if(state.uiMode==='ez')return;
 }
 if(r.mode==='APPLY'){wiz.result=r;wiz.effect=null;wiz.scan=null;wPage(4)}
 if(r.mode==='DRY-RUN'&&full4Active()&&r.queue?.full4&&!r.queue.stopped)return review4(r.queue,null,null,r.warning?lx('Varování SMART. Prověř disk.','SMART warning. Check the drive.'):'');
 const box=$('review6');
 let html='';
 if(r.mode==='APPLY'){
   html='<p>'+xe(r.data.status)+'</p>'+outcomeHtml(r.data);
   if(api12().comparison12){
     let result={};
     try{result=await api12().comparison12(r.id,'',512)}catch(e){showToast(String(e),'err')}
     if(wiz.result?.id!==r.id)return;
     wiz.maps=result?.panels;
     if(result?.effect){wiz.effect=result.effect;wiz.stamp='';
       xr=r.id;mapKind='share12';xc=-1;
       html+=panel12({...result.effect,id:r.id})+xbtn(lx('Porovnat mapy','Compare maps'),"$('review6').close();openMaps12(xr,false)");
     }
   }
   const detailsStart=html.length;
   if(r.data.adaptive12)html+='<p>'+lx('Medián zisku','Median gain')+' '+r.data.adaptive12.gain+' % · '+(r.data.adaptive12.action==='pause'?lx('Před dalším zápisem přeměřit','Recheck before further writes'):lx('Přínos nad limitem','Gain above limit'))+'</p>';
   if(r.data.launcher_warning12)html+='<p>'+xe(r.data.launcher_warning12)+'</p>';
   if(r.data.launcher12)html+='<p>'+lx('Ochrana her · kontrolované manifesty','Game guard · checked markers')+' '+r.data.launcher12.markers+' · SHA-256 '+(r.data.game_verified12||0)+'</p>';

   if(r.data.windows113){
    const pre=r.data.windows113.before||{},post=r.data.windows113.after||{};
    html+=xtable(['Windows',lx('Před','Before'),lx('Po','After')],[...new Set([...Object.keys(pre),...Object.keys(post)])].map(k=>[xe(k),xe(pre[k]),xe(post[k])]));
   }
   if(r.data.v4_rows)html+='<h4>V4 System Safe</h4>'+r.data.v4_rows.map(([k,v])=>xe(k)+' · '+xe(String(v))).join('<br>');
   if(r.data.hybrid_rows)html+=xtable([xe(r.data.stats?.move_mode||'V2'),lx('Počet','Count'),'GiB'],r.data.hybrid_rows.map(([name,count,gb])=>[xe(name),xe(count),Number(gb).toFixed(3)]));
   if(r.data.stats?.move_mode) {
     const f=r.data.stats;
     html+='<p>'+lx('Ověřené clustery','Verified clusters')+' · '+xe(f.verified_clusters)+' · '+lx('Fragmenty','Fragments')+' · '+xe(f.fragments_before)+' → '+xe(f.fragments_after)+' · '+lx('Navázáno','Resumed')+' · '+xe(f.resumed_files)+'</p>';
   }
   wiz.details=html.slice(detailsStart);
   if(state.uiMode==='ez'){wRefresh();return}
 }else{
   const gib=n=>(n/2**30).toFixed(2)+' GiB';
   html='<h3>'+lx('Výsledek Scanu','Scan results')+'</h3><p>'+lx('Přečteno','Read')+' '+gib(r.stats.scanned_bytes)+' · '+lx('Pomalé soubory','Slow files')+' '+r.count+'</p>';
   if(r.stats.peak_c!=null)html+='<p>'+lx('Nejvyšší naměřená teplota','Peak sampled temperature')+' · '+xe(r.stats.peak_c)+' °C</p>';
   if(r.stats.errors)html+=lx('Scan zaznamenal chyby. Zkontroluj protokol.','Scan encountered errors. Check the log.');
   else if(r.warning)html+=lx('Varování SMART. Zálohuj data a zkontroluj disk.','SMART warning. Back up and check the drive.');
   else if(!r.count||!r.recommended)html+=lx('Doporučení · ponechat data beze změny.','Recommendation · keep data unchanged.');
   else html+=lx('Opakovaně výrazně pomalé','Confirmed severe slowdown')+' · '+r.recommended+' · '+lx('odhad zápisu','estimated writes')+' '+gib(r.budget);
   if(!xo.diagnostic&&!r.warning&&r.count&&!r.stats.errors){
     html+='<p>'+lx('Vyber soubory pro následné potvrzení Refresh.','Choose files before confirming Refresh.')+'</p>';
     if(r.recommended)html+=xbtn(lx('Doporučené','Recommended'),"chooseReview('recommended',"+r.version+")",'btn btn-primary');
     html+=' '+xbtn(lx('Všechny pomalé','All slow')+' · '+gib(r.total),"chooseReview('all',"+r.version+")");
   }
 }
 box.innerHTML=html+' '+xbtn(lx('Zavřít','Close'),"$('review6').close()");
 if(!box.open)box.showModal();
}
async function chooseReview(choice,version){
 try{return await chooseReviewChecked(choice,version)}catch(e){showToast(String(e),'err')}
}
async function chooseReviewChecked(choice,version){
 const r=await window.pywebview.api.review_result(choice,version);
 $('review6').close();
 if(!r.queue)return showToast(r.error||'Busy','err');
 restoreGames(r.queue);$('targetInput').value=r.queue.target;
 syncDryQueue(r.queue,r.version);
 state.useDryQueue=true;
 highlightActiveDrive();
 setMode(true);
}
let queued111='';
function updateOption(id,label,checked,disabled=false){
 return '<label class="upOpt"><input type="checkbox" id="'+id+'" '+(checked?'checked ':'')+(disabled?'disabled':'')+'>'+xe(label)+'</label>'
}
async function updatePrefs(enabled,skip,download=xo.auto_download,exit=xo.install_exit){
 const auto=!!(enabled&&download&&!xo.diagnostic),install=!!(auto&&exit);
 const r=await window.pywebview.api.update_preferences(enabled,skip,auto,install);
 if(r.error){showToast(r.error,'err');return false}
 Object.assign(xo,{check_updates:enabled,skipped_release:skip,auto_download:auto,install_exit:install});
 if(!install||skip===queued111)queued111='';
 return true
}
function setupPanel(box,first){
 const info=state.lastInitInfo;
 const blocked=!!(xo.diagnostic||state.running||!info?.can_install);
 box.innerHTML='<h3>'+lx('Stálý název a zástupci','Stable name and shortcuts')+'</h3><p>'+
 lx('Stálá kopie SSDGentleRefresh.exe ve stejné složce umožní příští aktualizace na místě. Původní EXE zůstane. Pro zachování dat spusť tuto verzi nejdřív ze složky staré aplikace.','A stable SSDGentleRefresh.exe in this folder enables in-place updates. The original EXE stays. To keep existing data, run this version from the old application folder first.')+'</p><p style="overflow-wrap:anywhere;user-select:text">'+xe(info?.app_dir||'')+'</p>'+
 updateOption('shortcutDesk',lx('Vytvořit nebo aktualizovat zástupce na ploše','Create or update desktop shortcut'),false,blocked)+
 updateOption('shortcutMenu',lx('Přidat nebo aktualizovat v nabídce Start','Add or update Start menu shortcut'),false,blocked)+
 '<div class="xline"><button class="btn btn-primary" id="makeStable" '+(blocked?'disabled':'')+'>'+
 (info?.stable?lx('Uložit zástupce','Save shortcuts'):lx('Vytvořit a spustit stálou kopii','Create and launch stable copy'))+'</button>'+
 (first?'<button class="btn" id="portable111">'+lx('Ponechat přenosnou verzi','Stay portable')+'</button>':'')+'</div><p id="setupMsg" role="status"></p>';
 const act=async portable=>{
  const msg=$('setupMsg'),button=$('makeStable');
  button.disabled=true;
  try{
   if(!portable&&state.uiMode!=='ez')await window.pywebview.api.save_config(collectConfig(true));
   const r=await window.pywebview.api.setup_stable($('shortcutDesk').checked,$('shortcutMenu').checked,portable);
   if(r.error){msg.textContent=r.error;return}
   if(portable||r.active){showToast(lx('Uloženo','Saved'),'ok');if(first)$('setup111').close()}
   else msg.textContent=lx('Spouštím stálou kopii…','Starting stable copy…')
  }catch(e){msg.textContent=String(e)}finally{button.disabled=blocked}
 };
 $('makeStable').onclick=()=>act(false);
 if(first)$('portable111').onclick=()=>act(true)
}
function firstSetup111(){
 const dlg=document.createElement('dialog');dlg.id='setup111';
 dlg.style.cssText='max-width:min(530px,94vw);padding:24px;border-radius:14px;border:1px solid var(--border);margin:auto;color:var(--text);background:var(--surface);line-height:1.55';
 document.body.append(dlg);setupPanel(dlg,true);
 dlg.onclose=()=>dlg.remove();dlg.showModal()
}
function renderUpdates(b){
 const info=state.lastInitInfo,stable=!!(info?.stable&&info?.can_install&&info?.publisher_ready!==false);
 b.innerHTML='<h3>GitHub Releases · v'+xe(info?.version||'14.0')+'</h3><p>'+
 lx('Bez účtu. Kontrola načte údaje z GitHubu. Stažení i instalace ověří SHA-256. Podpis vydavatele musí před instalací projít kontrolou Authenticode. Instalace vyžaduje internet i při ukončení.','No account needed. Checks read GitHub metadata. Download and installation verify SHA-256. Installation requires a verified Authenticode publisher signature. Installation requires internet even on exit.')+'</p>'+
 updateOption('checkStartup',lx('Kontrolovat při spuštění','Check at startup'),xo.check_updates)+
 updateOption('autoDownload111',lx('Automaticky stáhnout po kontrole při spuštění','Automatically download after the startup check'),xo.auto_download)+
 updateOption('installExit111',lx('Nainstalovat při běžném ukončení bez restartu a zachovat zálohu','Install on normal exit without restarting and retain backup'),xo.install_exit)+
 '<p id="upHint111"></p>'+xbtn(lx('Zkontrolovat verzi','Check version'),'checkRelease()')+'<div id="stable111"></div>';
 b.insertAdjacentHTML('afterbegin','<div id="releaseResult" role="status"></div>');
 b.scrollTop=0;
 $('xstate').textContent=lx('Volby se ukládají ihned.','Changes are saved immediately.');
 const c=$('checkStartup'),d=$('autoDownload111'),i=$('installExit111');
 const draw=()=>{
  c.checked=!!xo.check_updates;d.checked=!!xo.auto_download;i.checked=stable&&!!xo.install_exit;
  c.disabled=state.running;d.disabled=state.running||xo.diagnostic||!c.checked;
  i.disabled=d.disabled||!d.checked||!stable;
  $('upHint111').textContent=queued111?queued111+lx(' čeká na ukončení.',' queued for exit.'):
   info?.publisher_ready===false?lx('Instalace je vypnutá. Chybí otisk certifikátu vydavatele.','Installation disabled. No publisher certificate pinned.'):
   !stable?lx('Pro instalaci použij stálou kopii v zapisovatelné složce bez práv správce.','Use a stable copy in a writable directory as a standard user to install.'):
   lx('Automatické volby platí od dalšího spuštění. Vypnutí zruší čekající instalaci.','Automation starts on the next launch. Disabling it cancels pending installation.')
 };
 c.onchange=d.onchange=i.onchange=async()=>{
  c.disabled=d.disabled=i.disabled=true;
  try{await updatePrefs(c.checked,xo.skipped_release||'',d.checked,i.checked)}finally{if(c.isConnected)draw()}
 };
 draw();setupPanel($('stable111'),false)
}
function displayRelease(box,r){
 box.replaceChildren();
 const h=document.createElement('h3');h.textContent=r.tag+(r.size?' · '+(r.size/1048576).toFixed(1)+' MiB':'');box.append(h);
 const pre=document.createElement('pre');pre.style.cssText='max-height:24vh;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere';
 const details=document.createElement('details'),summary=document.createElement('summary');
 summary.textContent=lx('Novinky ve verzi ','Release notes for ')+r.tag;
 pre.textContent=r.notes||'';details.append(summary,pre);
 if(r.notes)box.append(details);
 $('xbody').scrollTop=0;
 if(!r.newer){box.insertBefore(document.createTextNode(lx('Používáš aktuální nebo novější verzi.','Your version is current or newer.')),details.parentNode?details:null);return}
 function button(label,fn){const b=document.createElement('button');b.className='btn btn-sm';b.textContent=label;b.onclick=fn;box.insertBefore(b,details.parentNode?details:null);return b}
 if(!xo.diagnostic){
  if(state.lastInitInfo?.stable&&state.lastInitInfo?.can_install&&state.lastInitInfo?.publisher_ready!==false){
   const options=document.createElement('div');
   options.innerHTML=updateOption('restart111',lx('Po aktualizaci restartovat','Restart after updating'),true)+
    updateOption('keep111',lx('Zachovat zálohu předchozí verze','Retain backup of previous version'),true);
   box.insertBefore(options,details.parentNode?details:null);
   button(lx('Aktualizovat nyní','Update now'),async()=>{
    const restart=$('restart111').checked,keep=$('keep111').checked;
    box.textContent=lx('Ověřuji aktualizaci…','Verifying update…');
    try{
     clearTimeout(state.saveCfgTimer);
     if(state.uiMode!=='ez')await window.pywebview.api.save_config(collectConfig(true));
     const res=await window.pywebview.api.install_update(r.tag,r.sha256,restart,keep,false);
     box.textContent=res.error||lx('Zavírám aplikaci…','Closing application…')
    }catch(e){box.textContent=String(e)}
   }).classList.add('btn-primary')
  }
  button(lx('Pouze stáhnout a ověřit','Download and verify only'),()=>checkRelease(r.tag,r.sha256)).classList.add('btn-accent')
 }else box.insertBefore(document.createTextNode(lx('Stahování vypnuto v diagnostice.','Downloads disabled in diagnostics mode.')),details.parentNode?details:null);
 button(lx('Nyní ne','Not now'),()=>$('lab20').close());
 button(lx('Přeskočit verzi','Skip version'),async()=>{if(await updatePrefs(!!xo.check_updates,r.tag))$('lab20').close()});
}
async function startupUpdate(){
 try{
  if(!xo.check_updates||state.running)return;
  const r=await window.pywebview.api.release_info();
  if(!r.newer||!xo.check_updates||xo.skipped_release===r.tag||state.running)return;
  if(xo.auto_download&&!xo.diagnostic){
   const queue=xo.install_exit&&state.lastInitInfo?.stable&&state.lastInitInfo?.can_install&&state.lastInitInfo?.publisher_ready!==false;
   const result=queue?await window.pywebview.api.install_update(r.tag,r.sha256,false,true,true):
                      await window.pywebview.api.release_info(r.tag,r.sha256);
   if(result.error)showToast(result.error,'err');
   else if(result.queued){queued111=r.tag;showToast(r.tag+lx(' · instalace při ukončení',' · installing on exit'),'ok');return}
   else showToast(r.tag+lx(' · staženo a ověřeno',' · downloaded and verified'),'ok')
  }
  if(!state.running&&!document.querySelector('dialog[open],#modalBg.open')){
   $('lab20').showModal();await xrender(5);displayRelease($('releaseResult'),r)
  }
 }catch(e){/* Offline startup stays quiet. */}
}


async function checkRelease(tag='',digest=''){
 const box=$('releaseResult');
 $('xbody').scrollTop=0;
 box.textContent=tag?lx('Stahuji a ověřuji…','Downloading and verifying…'):'…';
 try{
   const r=await window.pywebview.api.release_info(tag,digest);
   if(r.error||r.path){box.style.cssText='overflow-wrap:anywhere;user-select:text';box.textContent=r.error||(lx('SHA-256 ověřeno. Soubor uložen do ','SHA-256 verified. Saved to ')+r.path+lx(' · Při odmítnutí spuštění zkontroluj historii ochrany Windows.',' · If launch is blocked, check Windows Protection History.'));return}
   displayRelease(box,r)
 }catch(e){box.textContent=String(e)}
}

function xfields(){return [
 ['calibrate12',lx('Kalibrace SSD','SSD calibration'),lx('Průvodce před Scanem změří 7–12 velkých souborů a navrhne polovinu stabilního mediánu. Při nejistotě zachová původní práh. Pro nabídne doporučení. Stejný svazek a blok, alespoň 7 větších souborů.','Before Scan the wizard samples 7–12 large files and uses half the stable median. Uncertain samples retain the prior threshold. Pro suggests it. Same volume and block, at least 7 large files.')],
 ['pause12',lx('Pauza při malém zrychlení','Pause on low gain'),lx('Jednou mezi soubory při mediánu zisku pod 10 % od třetí ověřené obnovy.','Pause once between files below 10% median gain after at least three verified results.')],
 ['auto_profile',lx('Profil podle generace','Profile by generation'),lx('Po výběru disku v Pro nastaví práh a minimum. Metoda a ochrany zůstávají.','Selecting a drive in Pro sets threshold and minimum size. Preserves method and safeguards.')],
 ['auto_block',lx('Adaptivní velikost bloku','Adaptive block size'),lx('Tlačítko Auto u prahu nastaví i blok 1–16 MiB podle rychlosti. Po změně bloku zopakuj Scan.','Auto next to the threshold also selects a 1–16 MiB block based on speed. Rescan after changing it.')],
 ['repeat_blocks',lx('Opakovat pomalé bloky','Retest slow blocks'),lx('Pod ručním prahem MB/s čte celý blok ještě dvakrát a použije medián. Selektivní režim má vlastní kontrolu.','Below the manual MB/s threshold a full block is read twice more and the median is used. Selective mode uses its own checks.')],
 ['skip_low',lx('Vynechat opakovaně malý přínos','Skip repeated low gains'),lx('Dvě obnovy stejného souboru pod +10 %.','Two refreshes of the same file below +10%.')],
 ['stop_low',lx('Zastavit při malém přínosu','Stop on low gain'),lx('Medián posledních 10 ověřených obnov pod +10 %.','Median below +10% for the last 10 verified refreshes.')],
 ['adaptive',lx('Adaptivní práh','Adaptive threshold'),lx('Po pěti vzorcích použije polovinu 75. percentilu v dané velikostní třídě.','After five samples uses half the 75th percentile in each size class.')],
 ['selective','Selective Block Refresh · '+lx('experimentální','experimental'),lx('Pouze potvrzené pomalé clustery. Vyžaduje novou frontu a zálohu.','Confirmed slow clusters only. Requires a new queue and backup.')],
 ['diagnostic',lx('Jen diagnostika','Diagnostics only'),lx('Blokuje Refresh, obnovu kopie i TRIM (tlačítka se zamknou). Výsledky se ukládají.','Blocks Refresh, restoring copies and TRIM (buttons are locked). Results are saved.')],
 ['history',lx('Historie a mapa','History and map'),lx('Ukládat cesty a měření Scanu lokálně. Obnovy se evidují vždy.','Store Scan paths and measurements locally. Refreshes always logged.')],
 ['auto',lx('Auto-TRIM výběru bloků mimo v4','Selective Auto-TRIM outside v4'),lx('Pouze po Refresh. Při diagnostice vypnuto.','Only after Refresh. Off for diagnostics.')],
 ['load',lx('Hlídat vytížení','Watch disk load'),lx('Při vysoké frontě či latenci počká až 10 s, poté soubor přeskočí.','Wait up to 10 s for queue or latency to settle, then skip.')],
 ['low',lx('Nízká priorita','Low priority'),lx('Pracovní vlákno poběží na pozadí.','Use background mode for the worker.')],
 ['battery',lx('Pauza na baterii','Pause on battery'),lx('Pokračuje po připojení napájení.','Resume on AC power.')]
]}
function xplans(){return [
 ['long_term',lx('Ověřit po 30, 90 a 180 dnech','Verify after 30, 90 and 180 days'),lx('Nové obnovy se SHA. Aplikace musí běžet.','New SHA-verified refreshes. The app must be running.')],
 ['delay',lx('Ověřit po 24 h a 7 dnech','Verify after 24 h and 7 days'),lx('Pro nové obnovy s ověřeným SHA. Vypnutí pozastaví čekající kontroly.','New SHA-verified refreshes. Disabling pauses pending checks.')],
 ['reboot',lx('Ověřit po restartu','Verify after reboot'),lx('Samostatně po restartu při otevřené aplikaci. Jen čtení, rychlost a SHA-256.','Independent read-only speed and SHA-256 check when the app is open after reboot.')],
 ['schedule',lx('Periodický Scan','Periodic Scan'),lx('Uloží aktuální cíl a parametry. Každé uložení posune začátek.','Saves current target and settings. Saving resets next start.')]
]}
function xform(rows){return '<div id="xfields">'+rows.map(([k,t,d])=>'<label><input id="xx'+k+'" type="checkbox" '+(xo[k]?'checked':'')+'><b>'+t+'</b><small>'+d+'</small></label>').join('')+'</div>'}
function xnum(k,t){return '<label>'+t+' <input class="input" type="number" style="width:92px" min="0" id="xx'+k+'" value="'+xo[k]+'"></label>'}
async function xsave(){
 const opt={...xo};
 for(const k in opt){let el=$('xx'+k);if(el)opt[k]=el.type==='checkbox'?el.checked:el.value}
 opt.safe=false;
 try{const res=await window.pywebview.api.lab_save(opt,collectConfig());if(!res.ok)return xnote(res.error);
 const enabled=!xo.auto_profile&&res.options.auto_profile;xo=res.options;calibratedHint12();updateEzDrives12();labLabel();highlightActiveDrive();if(enabled)autoProfile(true);await xrender(xt);xnote(lx('Uloženo','Saved'))}catch(e){xnote(e)}
}
function xtable(h,rows){return '<table><thead><tr>'+h.map(v=>'<th>'+xe(v)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
function labOpen(){xr='';xc=-1;xq='';$('lab20').showModal();xrender(0)}
function xchoose(id){
 xr=id;xc=-1;
 if($('tab-heatmap')?.classList.contains('active'))loadHeatmapTab();
 if($('lab20')?.open)xrender(xt);
}
function xfilter(n){
 xc=n;
 const qEl=$('xquery');
 if(qEl)xq=qEl.value;
 if(!$('tab-heatmap')?.classList.contains('active')){switchTab('heatmap');return;}
 loadHeatmapTab();
}
function xrunToolbar(v,d,refreshExpr,noteTarget){
 return '<div class="xline"><select class="input" style="max-width:65%" onchange="xchoose(this.value)">'+v.runs.map(r=>'<option value="'+xe(r.id)+'" '+(r.id===xr?'selected':'')+'>'+xd(r.ts)+' · '+xe(r.mode)+' · '+xe(r.target)+'</option>').join('')+'</select>'+xbtn('HTML',"xexport('"+noteTarget+"')")+xbtn('↻',refreshExpr)+'</div><div class="hm-status">'+xe(d.status)+'</div>';
}
async function loadHeatmapTab(){
 const b=$('hmBody');if(!b)return;
 const gen=++hmGen;hmNote('');
 if(!b.innerHTML.trim())b.innerHTML='<div class="hm-empty">…</div>';
 try{
 const v=await window.pywebview.api.lab_view(xr,xq,xc,mapSize,mapKind,!!xr&&xr===verifiedRun12);if(gen!==hmGen)return;if(v.error)return failure131(v.error);
 if(!v.run){b.innerHTML='<div class="hm-empty">'+lx('Nejprve spusť Scan se zapnutou historií (SSD Lab → Nastavení → Historie a mapa).','Run Scan with history enabled first (SSD Lab → Settings → History and map).')+'</div>';return}
 xr=v.run.id;const d=v.run.data;
 let s=xrunToolbar(v,d,'loadHeatmapTab()','hmNote');


 const more=api12().comparison12?await api12().comparison12(xr,'',mapSize,xr===verifiedRun12):null;
 if(gen!==hmGen)return;
 s+=comparisonHtml12(v,more);
 if(!v.cells.some(Boolean))s+='<p>'+lx('Bez srovnatelných oblastí. Pro historické záznamy zvol Minimum.','No comparable regions. Select Minimum for legacy records.')+'</p>';
 s+=mapHtml(v.cells);
 s+='<div class="xline"><input class="input" id="xquery" value="'+xe(xq)+'" placeholder="'+xe(lx('Filtrovat soubory podle cesty...','Filter files by path...'))+'" onkeydown="if(event.key===&quot;Enter&quot;)xfilter(xc)">'+xbtn(lx('Filtrovat','Filter')+(xc>=0?' #'+xc:''),'xfilter(xc)')+xbtn(lx('Všechny oblasti','All regions'),'xfilter(-1)')+'<span style="font-size:11.5px;color:var(--text-dim);">· max. 300</span></div><div id="xtrend"></div>';
 s+=xtable([lx('Soubor → vývoj','File → trend'),'AVG','P5','Min',lx('Práh','Limit'),lx('Pomalé','Slow'),'Score',lx('Po','After'),'Δ %'],v.items.map(f=>[xbtn(f.path,'xtrend('+f.id+')','xlink')+'<br><span style="color:var(--text-dim);font-size:11px;">'+xe(f.status)+(f.retry12?' ⚠':'')+'</span>',xn(f.avg),xn(f.p5),xn(f.worst),xn(f.lim),(f.slow??'—')+'/'+(f.count??'—'),xn(f.score),xn(f.after),f.avg&&f.after?xn((f.after/f.avg-1)*100)+(f.after<=f.avg?' ⚠':''):'—']));
 b.innerHTML=s;
 bindMap();if(more?.panels)drawPanels12(more);
 }catch(e){if(gen===hmGen)hmNote(e)}
}


let gameRoot='',gameArchives=false,autoKey='',applied12='',manualProfile=false;
let gameRoots=[],gameSaves=true,gameMods=true,gameCheck=true;
function gameState(){
 return {game_root:gameRoot,game_archives:gameArchives,game_roots:gameRoots.slice(),
         game_saves:gameSaves,game_mods:gameMods,game_check:gameCheck}
}
function restoreGames(c={}){
 gameRoot=c.game_root||'';
 gameRoots=gameRoot?(Array.isArray(c.game_roots)?c.game_roots.slice():[gameRoot]):[];
 gameArchives=!!gameRoot&&!!c.game_archives;
 gameSaves=c.game_saves!==false;gameMods=c.game_mods!==false;gameCheck=c.game_check!==false
}
function showGames(){
 const on=!!gameRoot;
 $('gameEdit').textContent=on?lx('Hry','Games')+' ('+gameRoots.length+')…':lx('Herní režim…','Game mode…');
 $('gameOnlyLabel').textContent=lx('Jen archivy','Archives only');
 $('gameOnly').checked=on&&gameArchives;
 $('gameOff').style.display=on?'':'none';
 $('gameOff').title=lx('Ukončit herní režim','Exit game mode');
 $('gameInfo').textContent=on?lx('Herní výběr · ','Game selection · ')+gameRoots.slice(0,2).map(p=>p.split('\\').filter(Boolean).pop()).join(', ')+(gameRoots.length>2?' +'+(gameRoots.length-2):''):'';
 $('gameInfo').title=gameRoots.join('\n');
 $('targetInput').readOnly=gameRoots.length>1;
 $('targetInput').title=gameRoots.length>1?lx('Společná cesta. Scan projde pouze vybrané složky.','Common path. Only selected folders are scanned.'):''
}
function openGames(){
 if(state.running)return;
 if(!$('lab20').open)$('lab20').showModal();
 xrender(11)
}
function clearGames(){
 if(state.running)return;
 if(gameRoots.length>1)$('targetInput').value=gameRoots[0];
 restoreGames();highlightActiveDrive();setMode(false);scheduleSaveConfig()
}
function toggleArchives(on){
 if(state.running)return;
 const target=$('targetInput').value.trim();
 if(!gameRoot){
  if(!on||!target){showGames();return}
  gameRoot=normDriveVal(target).length===3?normDriveVal(target):target;
  $('targetInput').value=gameRoot;gameRoots=[gameRoot]
 }
 if(!on&&gameRoots.some(p=>normDriveVal(p).length===3)){
  showGames();showToast(lx('Pro celý disk ponech filtr, nebo ukonči herní režim pomocí ×.','Keep the drive filter or exit game mode with ×.'),'err');return
 }
 gameArchives=on;
 highlightActiveDrive();setMode(false);scheduleSaveConfig()
}

function matchProfile(d){
 if(!d)return null;
 if(['SATA','ATA'].includes(d.bus_type))return ['preSata',250,4];
 if(d.bus_type!=='NVMe')return null;
 const n=Number(d.pcie_cur_gen||d.pcie_max_gen);
 return n>=5?['preG5',3500,8]:n===4?['preG4',2500,8]:n===3?['preG3',1500,8]:null
}
function showProfile(){
 const d=(state.lastDrives||[]).find(d=>normDriveVal($('targetInput').value).startsWith(normDriveVal(d.drive)));
 const p=matchProfile(d);
 $('profile11').textContent=p&&xo.auto_profile&&!manualProfile&&applied12===autoKey&&!!applied12&&+$('thresholdInput').value===p[1]&&+$('minSizeInput').value===p[2]?
  lx('Automatický profil · ','Auto profile · ')+$(p[0]).textContent+(d.pcie_cur_width?' ×'+d.pcie_cur_width:''):'';
 const speed=+$('thresholdInput').value,min=+$('minSizeInput').value;
 for(const [id,n,m] of [['preSata',250,4],['preG3',1500,8],['preG4',2500,8],['preG5',3500,8]]){
  const on=speed===n&&min===m;$(id).classList.toggle('picked12',on);$(id).setAttribute('aria-pressed',String(on))
 }
}
function autoProfile(force=false,resolved=''){
 if(force)setTimeout(calibratedHint12,120);
 const target=normDriveVal($('targetInput').value);
 const d=(state.lastDrives||[]).find(x=>normDriveVal(x.drive)===(resolved||target));
 if(!d&&!resolved&&target.length>3&&xo.auto_profile&&!state.running&&!manualProfile&&force){
  api12().ez_volume(target).then(v=>{if(v.root&&normDriveVal(v.root).length===3&&normDriveVal($('targetInput').value)===target&&!manualProfile)autoProfile(true,normDriveVal(v.root))}).catch(()=>{})
 }
 if(target.length>3&&!resolved&&!force)return;
 const key=target+'|'+(d?.phys_num??'')+'|'+(d?.model||'');
 if(key!==autoKey){if(autoKey)manualProfile=false;autoKey=key;applied12=''}
 const p=matchProfile(d);
 if(p&&xo.auto_profile&&!state.running&&state.uiMode!=='ez'&&(!manualProfile||force)&&(!applied12||applied12!==key||force)){
  applied12=key;$('thresholdInput').value=p[1];$('minSizeInput').value=p[2];updateP5()
 }
 showProfile()
}
const api12=()=>window.pywebview.api;
const gib12=n=>n==null?'—':(n/2**30).toFixed(3);
const ages12=['0–29','30–89','90–179','180–364','365–729','730+','?'];

function quickOpen(){if(!$('lab20').open)$('lab20').showModal();xrender(13)}
function advice12(key){
 return ({
 health:lx('SMART nebo chyba I/O. Před obnovou zálohuj a prověř disk.','SMART warning or I/O error. Back up and check the drive first.'),
 busy:lx('Souběžná zátěž. Zopakuj Scan v klidu.','Concurrent load. Repeat Scan while idle.'),
 hot:lx('Alespoň 65 °C. Po vychladnutí měření zopakuj.','At least 65 °C. Repeat after cooling.'),
 jitter:lx('Některá čtení se při opakování zrychlila.','Some reads recovered on retry.'),
 age:lx('Soubory staré rok a více jsou výrazně pomalejší. Porovnej podobné velikosti souborů.','Files a year or older are much slower. Compare similar file sizes.'),
 persistent:lx('Propad se při kontrole opakoval. Porovnej více měření.','Slow reads persisted on retry. Compare multiple scans.'),
 unknown:lx('Příčina neurčena. Prověř připojení a opakuj Scan bez zátěže.','Inconclusive. Check the link and rescan at idle.')
 })[key]
}
async function inspect12(id,index=-1){
 const box=$('detail12');if(!box)return;
 try{
 const f=await api12().insight_file(id,index);if(f?.error)return failure131(f.error);
 if(f.error)return xnote(f.error);
 if(f.readings){$('reads12').textContent=f.readings.join(' / ')+' MB/s';return}
 const d=f.detail;
 box.innerHTML='<h3>'+xe(f.path)+'</h3>'+(!d?lx('Pro podrobnosti zopakuj Scan s historií.','Repeat Scan with history for details.'):
 '<p>'+lx('Fragmenty','Extents')+' '+xn(d.fragments)+' · MAX '+xn(d.maximum)+' ms · P99 '+xn(d.p99)+' ms</p>'+
 '<div style="display:flex;gap:1px">'+d.tiles.map((ms,i)=>'<div title="#'+i*d.step+' · '+ms+' ms" style="flex:1;height:24px;background:'+(ms<=2?'#43bfad':ms<=8?'#58aafa':ms<=20?'#f3bf52':'#f27070')+'"></div>').join('')+'</div>'+
 '<p>'+lx('Nejpomalejší čtení. Kliknutím na offset zopakuješ čtení třikrát.','Slowest reads. Click an offset for three new reads.')+'</p><b id="reads12"></b>'+
 xtable(['Offset B','MiB','MB/s','ms','LBA',lx('První a opakovaná čtení MB/s','Initial and retry MB/s')],d.worst.map(([off,n,v,t,lba,tr],i)=>[xbtn(off+'','inspect12('+id+','+i+')'),xn(n/1048576),v,t,lba??'—',tr.join(' / ')||'—'])))+
 xtable([lx('Kdy','Date'),lx('Stav','Status'),'AVG','P5',lx('Po','After')],f.trend.map(r=>[xd(r.ts),xe(r.status),xn(r.avg),xn(r.p5),xn(r.after)]));
 box.scrollIntoView({block:'start'})
 }catch(e){xnote(e)}
}
async function insights12(b,gen,rid='',age=-1,q=''){
 const r=await api12().insight_view($('targetInput').value.trim(),rid,q,age);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 if(r.invalid)showToast(lx('Vynechané vadné záznamy','Skipped invalid records')+' · '+r.invalid,'warn');
 const pick='<select id="irun" class="input" style="max-width:70%">'+r.runs.map(v=>'<option value="'+xe(v.id)+'" '+(r.chosen?.id===v.id?'selected':'')+'>'+xe(xd(v.ts)+' · '+v.target)+'</option>').join('')+'</select>';
 let s='<div class="xline">'+pick+'<input class="input" id="iq" value="'+xe(q)+'" placeholder="'+lx('Část cesty','Path contains')+'"><button class="btn" id="isearch">'+lx('Hledat','Search')+'</button></div>';
 s+='<h3>'+lx('Stáří souborů podle poslední změny','Age since file modification')+'</h3>';
 if(!r.files.length)s+='<p>'+lx('Žádná shoda. Zkontroluj filtr a spusť Scan s historií.','No match. Check filters and run Scan with history enabled.')+'</p>';
 s+=r.signs.map(v=>'<p>• '+xe(advice12(v))+'</p>').join('');
 if(r.ages.length)s+='<div style="display:flex;gap:4px;flex-wrap:wrap">'+r.ages.map((v,i)=>'<button data-age="'+i+'" style="border:1px solid var(--border);border-radius:5px;flex:1;padding:8px;color:inherit;background:'+(v.count?'hsla('+Math.round(135-1.35*v.slow)+',75%,45%,.32)':'transparent')+'">'+ages12[i]+' d<br>'+xn(v.avg)+'</button>').join('')+'</div>';
 if(r.ages.length)s+=xtable([lx('Dny','Days'),'#','GiB','AVG MB/s','P5 MB/s',lx('Pomalé GiB (%)','Slow GiB (%)')],r.ages.map((v,i)=>['<button class="xlink" data-age="'+i+'">'+(i===age?'✓ ':'')+ages12[i]+'</button>',v.count,gib12(v.size),xn(v.avg),xn(v.p5),xn(v.slow)]));
 s+='<button class="btn" data-age="-1">'+lx('Všechna stáří','All ages')+'</button><div id="detail12"></div>';
 s+=xtable([lx('Soubor · detail','File · details'),'GiB',lx('Dny','Days'),'AVG','P5',lx('Poslední známá obnova','Last known refresh')],r.files.map(v=>[xbtn(v.path,'inspect12('+v.id+')','xlink'),gib12(v.size),v.days??'?',xn(v.avg),xn(v.p5),xd(v.last)]));
 s+='<p>'+lx('Až 200 souborů podle skóre. AVG je rychlost celého přečteného objemu, P5 je průměr souborových P5. Zjištění jsou orientační.','Up to 200 files by score. AVG uses total bytes over read time. P5 is the mean file P5. Findings are indicative.')+'</p>';
 b.innerHTML=s;
 const refresh=a=>insights12(b,++xgen,$('irun').value,a,$('iq').value).catch(xnote);
 $('irun').onchange=()=>refresh(-1);$('isearch').onclick=()=>refresh(age);
 b.querySelectorAll('[data-age]').forEach(v=>v.onclick=()=>refresh(+v.dataset.age))
}
function retentionMeter131(n,d){
 const text=percent131(n,d,2);
 return text==='—'?'—':'<meter max="150" value="'+text+'"></meter> '+text+'%'
}
async function outcomes12(b,gen,q=''){
 const r=await api12().insight_view($('targetInput').value.trim(),'',q);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 b.innerHTML=(r.invalid?'<p>'+lx('Vynechané vadné záznamy','Skipped invalid records')+' · '+r.invalid+'</p>':'')+'<h3>'+lx('Metody na vybraném svazku','Methods on this volume')+'</h3><p>'+lx('Skutečné ověřené obnovy od verze 10.2. Rozdílné soubory a cache mohou ovlivnit výsledek. Záporná úspora znamená zpomalení.','Verified refreshes from 10.2 onwards. Different files and caching can bias results. Negative savings mean slower reads.')+'</p>'+
 xtable([lx('Metoda','Method'),lx('Blok MiB','Block MiB'),'#','GiB',lx('Zápis GiB','Written GiB'),lx('Před (s)','Before (s)'),lx('Po (s)','After (s)'),lx('Úspora (s)','Saved (s)'), 's/GiB'],r.methods.map(v=>[xe(v.method),v.block,v.count,gib12(v.size),gib12(v.cost),xn(v.before),xn(v.after),xn(v.before-v.after),v.cost?xn((v.before-v.after)*2**30/v.cost):'—']))+
 '<h3>'+lx('Srovnatelné skupiny · experiment','Matched groups · experimental')+'</h3><p>'+lx('Poslední ověřená obnova každé cesty. Stejná velikost bloku, třída velikosti souborů a pásmo původní rychlosti. Alespoň dvě metody.','Latest verified refresh per path. Same block size, file size class and initial speed band. At least two methods.')+'</p>'+
 xtable(['MiB',lx('Soubor MiB','File MiB'),'MB/s','V','#','Δ %','GiB'],(r.matched||[]).map(v=>[v.block,['<16','16–64','64–256','256–1024','1024+'][v.band],v.mbs+'–'+(v.mbs+250),xe(v.method),v.n,v.gain,gib12(v.written)]))+
 '<h3>'+lx('Dlouhodobý vývoj · mediány','Retention · medians')+'</h3>'+
 xtable([lx('Dny','Days'),'V','MiB','#',lx('Před','Before'),lx('Po','After'),lx('Později MB/s','Later MB/s'),lx('Vůči stavu po obnově','Relative to post-refresh')],(r.retention||[]).map(v=>[xn(v.values[0]),xe(v.method),v.block,v.n,...v.values.slice(1).map(xn),retentionMeter131(v.values[3],v.values[2])]))+
 '<h3>'+lx('Jak dlouho vydrželo zrychlení','How long the gain lasted')+'</h3><input class="input" id="oq" value="'+xe(q)+'"><button class="btn" id="osearch">'+lx('Filtrovat cesty','Filter paths')+'</button>'+
 xtable([lx('Soubor / běh','File / run'),lx('Dny','Days'),lx('Termín / měřeno','Due / measured'),lx('Před','Before'),lx('Po','After'),lx('Kontrola','Recheck'),'Δ %'],r.delays.map(v=>[xe(v.path)+'<br>'+xe(v.origin),v.days??'—',xd(v.due)+'<br>'+xd(v.ts),xn(v.before),xn(v.after),v.done===1?xn(v.measured):v.done===-2?'⚠ SHA-256':v.done===-1?'⚠': '…',v.measured&&v.after?xn((v.measured/v.after-1)*100):'—']))+
 '<p>'+lx('Zapni kontroly v Plánování. Úspora je odhad pro jedno sekvenční čtení.','Enable checks under Schedule. Savings estimate one sequential read.')+'</p>';
 $('osearch').onclick=()=>outcomes12(b,++xgen,$('oq').value).catch(xnote)
}
function budget12(b){
 b.innerHTML='<h3>'+lx('Plán obnovy v limitu zápisu','Refresh within a write budget')+'</h3><p>'+lx('Pouze již označené soubory ve frontě. Odhad předpokládá dosažení prahu AVG při jednom přečtení. Návrh nic nezapisuje na cílové soubory.','Only selected queue entries. Estimated savings assume reaching the AVG threshold on one read. Planning never writes to the target files.')+'</p>'+
 '<div class="xline"><input class="input" id="limit12" type="number" min=".001" step=".1" value="'+(+$('maxWriteInput').value||50)+'"> GiB<select id="order12" class="input"><option value="balance">'+lx('Sekundy / GiB','Seconds / GiB')+'</option><option value="gain">'+lx('Největší úspora času','Largest time saving')+'</option><option value="small">'+lx('Nejmenší zápis','Smallest write')+'</option></select><button class="btn" id="preview12">'+lx('Spočítat návrh','Preview plan')+'</button></div><div id="proposal12"></div>';
 let previous;
 async function plan(commit=-1){
  const limit=+$('limit12').value,order=$('order12').value;
  if(!Number.isFinite(limit)||limit<=0)return xnote('GiB > 0');
  if(commit!==-1&&previous!==JSON.stringify([limit,order]))return;
  const r=await api12().plan_budget(limit,order,commit);
  if(commit===-1&&(limit!==+$('limit12')?.value||order!==$('order12')?.value))return;
  if(!b.querySelector('#proposal12'))return;
  if(r.error){$('proposal12').textContent=r.error;return}
  if(commit!==-1){syncDryQueue(r.summary,r.version);await loadQueueTab();updateStartButton();xnote(lx('Výběr uložen. Zkontroluj frontu před obnovou.','Selection saved. Review queue before Refresh.'))}
  previous=JSON.stringify([limit,order]);
  $('proposal12').innerHTML='<p>'+r.rows.length+' / '+r.considered+' · '+gib12(r.bytes)+' GiB · ≈ '+xn(r.seconds)+' s</p>'+
   (r.rows.length>200?'<p>'+lx('Zobrazeno prvních 200. Potvrzení zahrne celý návrh.','First 200 shown. Confirming selects the full proposal.')+'</p>':'')+
   (commit===-1&&r.rows.length?'<button class="btn btn-primary" id="commit12">'+lx('Ponechat zaškrtnutý jen tento výběr','Keep only these files selected')+'</button>':'')+
   xtable([lx('Soubor','File'),'GiB','≈ s','s/GiB'],r.rows.slice(0,200).map(v=>[xe(v.path),gib12(v.cost),xn(v.seconds),xn(v.seconds*2**30/v.cost)]));
  if($('commit12'))$('commit12').onclick=async()=>{if(await confirm131(lx('Upravit výběr ve frontě? Počet souborů ','Change queue selection? File count ')+r.rows.length))plan(r.version).catch(xnote)}
 }
 $('preview12').onclick=()=>plan().catch(xnote);
 $('order12').onchange=$('limit12').oninput=()=>{$('proposal12').textContent=''}
}
async function games12(b,gen){
 const games=await api12().library_view();if(games.error)return failure131(games.error);
 if(gen!==xgen)return;
 const selected=new Map(gameRoots.map(p=>[normDriveVal(p),p]));
 const options=[
  ['packs12',!gameRoot||gameArchives,lx('Jen herní archivy','Game archives only')],
  ['gameSaves',gameSaves,lx('Vynechat uložené pozice a konfigurace','Skip saves and settings')],
  ['gameMods',gameMods,lx('Vynechat modifikace','Skip mods')],
  ['gameCheck',gameCheck,lx('Kontrolovat hry a klienty i před Scanem','Check games and launchers before Scan too')]
 ];
 b.innerHTML='<h3>'+lx('Herní režim','Game mode')+'</h3><p>'+lx(
 'Vyber hry nebo přidej vlastní složky na jednom svazku. Vnořené složky se načtou jen jednou. Před obnovou je kontrola běžících her a klientů povinná. V4 vždy chrání uložené pozice, konfigurace a mody.',
 'Select games or add folders on one volume. Nested paths are scanned once. Running games and launchers are always checked before refresh. V4 always protects saves, settings and mods.')+'</p>'+
 '<div class="xline">'+options.map(([id,on,name])=>'<label><input id="'+id+'" type="checkbox" '+(on?'checked':'')+'> '+name+'</label>').join('')+'</div>'+
 '<p>'+lx('Filtr podle přípony zahrnuje i .dat a .bin. Před obnovou zkontroluj frontu. Pro celý disk musí být filtr aktivní.','The extension filter includes .dat and .bin. Review the queue before refreshing. Whole drives require the filter.')+'</p>'+
 '<div class="xline"><button class="btn" id="add12">'+lx('Přidat složku','Add folder')+'</button><button class="btn" id="addTarget">'+lx('Přidat aktuální cíl','Add current target')+'</button><button class="btn" id="emptyGames">'+lx('Zrušit výběr','Clear selection')+'</button></div>'+
 '<div id="pickedGames" style="margin:10px 0;max-height:150px;overflow:auto"></div>'+
 '<h3>'+lx('Nalezené instalace','Detected installations')+'</h3>'+
 xtable([lx('Hra','Game'),lx('Zdroj','Source'),lx('Změřeno GiB','Measured GiB'),'AVG',lx('Pomalé GiB','Slow GiB'),lx('Obnova','Refreshed')],games.map((g,i)=>['<label style="cursor:pointer"><input type="checkbox" data-game="'+i+'">'+xe(g.name)+'</label><br>'+xe(g.path),xe(g.source),gib12(g.size),xn(g.avg),gib12(g.slow),xd(g.last)]));

 $('xstate').textContent=lx('Výběr potvrď a spusť z hlavního okna.','Apply the selection, then start from the main window.');
 $('xfoot').innerHTML='<button class="btn btn-primary" id="useGames"></button>';
 const use=$('useGames');
 function draw(){
  const list=$('pickedGames');list.replaceChildren();
  for(const [k,path] of selected){
   const row=document.createElement('div'),remove=document.createElement('button');
   row.style.overflowWrap='anywhere';remove.className='btn btn-sm';remove.textContent='×';remove.title=lx('Odebrat ','Remove ')+path;
   remove.onclick=()=>{selected.delete(k);draw()};
   row.append(remove,' '+path);list.append(row)
  }
  b.querySelectorAll('[data-game]').forEach(el=>{el.checked=selected.has(normDriveVal(games[+el.dataset.game].path))});
  use.disabled=state.running||!selected.size;
  use.textContent=lx('Použít výběr','Apply selection')+' ('+selected.size+')'
 }
 function add(path){
  if(!path)return;
  selected.set(normDriveVal(path),path);draw()
 }
 $('add12').onclick=async()=>{const p=await api12().browse_folder($('targetInput').value);if(p&&gen===xgen)add(p)};
 $('addTarget').textContent+=' · '+$('targetInput').value.trim();
 $('addTarget').style.cssText='max-width:100%;overflow:hidden;text-overflow:ellipsis';
 $('addTarget').title=$('targetInput').value.trim();
 $('addTarget').onclick=()=>add($('targetInput').value.trim());
 $('emptyGames').onclick=()=>{selected.clear();draw()};
 b.querySelectorAll('[data-game]').forEach(el=>el.onchange=()=>{
  const path=games[+el.dataset.game].path;
  if(el.checked)add(path);else{selected.delete(normDriveVal(path));draw()}
 });
 use.onclick=async()=>{
  if(state.running||use.disabled)return;
  const paths=[...selected.values()];
  use.disabled=true;
  try{
   const r=await api12().game_selection(paths);
   if(gen!==xgen||!$('lab20').open||state.running)return;
   if(r.error)return xnote(r.error);
   if(JSON.stringify(paths)!==JSON.stringify([...selected.values()]))return;
   if(!$('packs12').checked&&r.game_roots.some(p=>normDriveVal(p).length===3))return xnote(lx('Pro celý disk zapni Jen herní archivy.','Enable the archive filter for an entire drive.'));
   gameRoot=r.game_root;gameRoots=r.game_roots;gameArchives=$('packs12').checked;
   gameSaves=$('gameSaves').checked;gameMods=$('gameMods').checked;gameCheck=$('gameCheck').checked;
   $('lab20').close();$('targetInput').value=gameRoot;setMode(false);manualProfile=false;
   autoProfile(true);highlightActiveDrive();scheduleSaveConfig()
  }catch(e){xnote(String(e))}finally{draw()}
 };
 draw()
}
async function link12(b,gen){
 const d=await api12().link_view($('targetInput').value.trim());
 if(gen!==xgen)return;
 if(d.error){b.textContent=d.error;return}
 const link=(g,w)=>g?'Gen'+g+' ×'+(w||'?'):'—';
 const slow=['gen','width'].some(k=>d['pcie_cur_'+k]&&d['pcie_cur_'+k]<d['pcie_max_'+k]);
 b.innerHTML='<h3>'+xe(d.model||d.drive)+'</h3>'+xtable([lx('Připojení','Connection'),lx('Zjištěná hodnota','Detected value')],
 [['Bus',d.bus_type],['Firmware',d.firmware],['PCIe',link(d.pcie_cur_gen,d.pcie_cur_width)],['PCIe max',link(d.pcie_max_gen,d.pcie_max_width)],['FS',d.fs_type],['Cluster B',d.cluster],[lx('Sektor logický / fyzický','Logical / physical sector'),(d.logical_sector_b||'?')+' / '+(d.physical_sector_b||'?')],['TRIM',d.trim==null?'—':d.trim?'✓':'×'],['°C',d.temp_c],['SMART %',d.health_pct]].map(([k,v])=>[xe(k),xe(String(v??'—'))]))+
 (slow?'<p>⚠ '+lx('Aktuální linka je pod hlášeným maximem. Prověř slot a sdílení linek.','Current link below reported maximum. Check slot and shared lanes.')+'</p>':'')+
 '<p>'+lx('Pomlčka znamená nedostupný údaj. Připojení přes USB může omezit výkon a dostupnost údajů.','A dash means unavailable. USB bridges may limit throughput and telemetry.')+'</p><details><summary>BitLocker</summary><pre>'+xe(d.bitlocker||'—')+'</pre></details>'
}


async function coverage12(b,gen,stamp=0){
 const root=normDriveVal($('targetInput').value);
 const r=await api12().survey_view(root,stamp);
 if(gen!==xgen)return;
 if(r.error){b.textContent=r.error;return}
 const d=r.item;
 if(!d){b.textContent=lx('Nejprve spusť Quick Scan nebo celý disk v Latence a LBA.','Run Quick Scan or Whole disk in Latency and LBA first.');return}
 if(!Number.isFinite(d.total)||d.total<=0||!Number.isFinite(d.done)||!(d.sector>0)){b.textContent=lx('Neúplná data','Incomplete data');return}
 b.innerHTML='<select id="survey12" class="input">'+r.rows.map(([id,t,z,n,total,status])=>'<option value="'+id+'" '+(d.stamp===id?'selected':'')+'>'+xe(xd(t)+' · '+z/100+'% · '+gib12(n)+' GiB · '+status)+'</option>').join('')+'</select>'+
 '<p>'+lx('Skutečné pokrytí průchodu','Pass coverage')+' · '+percent131(d.done,d.total,3)+' % · '+gib12(d.done)+' / '+gib12(d.total)+' GiB · '+d.block/1048576+' MiB · '+xn(d.done/1000/d.elapsed_ms)+' MB/s</p>'+
 '<p>'+lx('Šedá bez dat, modrá částečně, zelená celé, oranžová nad limitem, červená opakovaně nad limitem. Klikni pro podrobnosti.','Grey unmeasured, blue partial, green complete, orange above limit, red repeatedly above limit. Click for details.')+'</p>'+
 '<div style="display:grid;grid-template-columns:repeat(32,1fr);gap:2px">'+d.counts.map((n,i)=>{
 const full=Math.ceil((i+1)*d.total/512)-Math.ceil(i*d.total/512);
 return '<button data-region="'+i+'" title="'+percent131(n,full,2)+'%" style="cursor:pointer;height:14px;border:0;background:'+(!n?'#526078':d.cells[i]>d.limit?(r.slow[i]>1?'#e96168':'#ffb74d'):n<full?'#58aafa':'#43bfad')+'"></button>'
 }).join('')+'</div><p id="sector12"></p>'+
 (d.depth===10000&&d.layout_id&&d.done<d.total&&['Stop','Running'].includes(d.status)?'<button id="resume12" class="btn btn-primary">'+lx('Pokračovat v celém Scanu','Resume full read')+'</button>':'');
 $('survey12').onchange=()=>coverage12(b,++xgen,+$('survey12').value).catch(xnote);
 b.querySelectorAll('[data-region]').forEach(el=>el.onclick=()=>{
  const i=+el.dataset.region;
  $('sector12').textContent='LBA '+Math.floor(i*d.total/512/d.sector)+' – '+Math.floor((Math.ceil((i+1)*d.total/512)-1)/d.sector)+' · '+d.counts[i]+' B · MAX '+xn(d.cells[i])+' ms · '+lx('naposledy','last')+' '+xd(r.last[i])+' · '+lx('nad limitem','above limit')+' '+r.slow[i]+'/'+r.visits[i];
 });
 if($('resume12'))$('resume12').onclick=async()=>{
  const v=await api12().diag_preview(root);
  if(!v.ok)return xnote(v.error);
  if(!await confirm131(lx('Pokračovat od posledního uloženého bloku?','Resume from the last saved block?')+' Disk '+d.disk+' · '+root))return;
  const z=await api12().diag_start(root,v.info,d.block/1048576,d.limit,d.retry,10000,d.stamp);
  if(z.ok)await xrender(6);else xnote(z.error)
 }
}


async function sample12(b,gen){
 const target=$('targetInput').value.trim(),api=api12();
 const ez=state.uiMode==='ez';
 const valid=()=>gen===xgen&&$('lab20').open;
 let profile;
 if(ez){
  b.textContent=lx('Ověřuji cíl…','Checking target…');
  const volume=await api.ez_volume(target);
  if(!valid())return;
  if(volume.error||!volume.root||target!==$('targetInput').value.trim()){
   b.textContent=volume.error||lx('Zkontroluj cíl.','Check target.');return
  }
  profile=ezProfile(volume)
 }
 const threshold=ez?profile.threshold:Number($('thresholdInput').value.replace(',','.'));
 b.innerHTML='<h3>Quick Scan · '+xe(target)+'</h3><p>'+lx('Vzorek souborů podle velikosti a stáří. Pouze čtení, bez změny fronty. Práh','Samples by file size and age. Read only, queue unchanged. Threshold')+' '+xn(threshold)+' MB/s'+(profile?' · '+xe(profile.label):'')+'</p>'+
 '<div class="xline"><select id="qdepth" class="input"><option value="25">Quick 0.25%</option><option value="200">Standard 2%</option><option value="1000">Extended 10%</option></select><button class="btn btn-primary" id="qstart">Quick Scan</button><button class="btn" id="qpause">⏯</button><button class="btn" id="qstop">Stop</button></div><div id="qresults"></div>';
 async function poll(){
  if(!valid())return;
  const r=await api.quick_files('',25,threshold||1000);if(!valid())return;
  $('qstart').disabled=r.running;$('qstop').disabled=$('qpause').disabled=!r.running;
  const d=r.info;
  if(d.state)$('qresults').innerHTML='<p>'+xe(d.root)+' · '+xe(d.state)+' · '+d.read+' / '+d.eligible+' · '+gib12(d.bytes)+' GiB · '+lx('Pomalé vzorky','Slow samples')+' '+d.slow+' · '+lx('Vynecháno','Skipped')+' '+d.skipped+'</p>'+
   (d.slow?lx('Zopakuj běžný Scan této složky před obnovou.','Run a regular Scan on this folder before refresh.'):'')+
   xtable([lx('Soubor','File'),lx('Dny','Days'),'Offset B',lx('První MB/s','First MB/s'),'MB/s'],d.rows.map(v=>[xe(v[0]),ages12[v[1]],v[2],v[3],v[4]]));
  if(r.running)setTimeout(()=>poll().catch(xnote),600)
 }
 $('qstart').onclick=async()=>{if(!target||!valid())return;if(target!==$('targetInput').value.trim())return xrender(13);const r=await api.quick_files(target,+$('qdepth').value,threshold,gameRoot,gameArchives,gameState());if(r.error)xnote(r.error);else poll().catch(xnote)};
 $('qpause').onclick=()=>api.toggle_pause('sample');$('qstop').onclick=()=>api.stop_job('sample');
 await poll()
}


function latencyChart(edges,series){
 const counts=series.map(([label,arr])=>arr.reduce((a,b)=>a+b,0));
 if(!counts.some(Boolean))return lx('Bez měření','No measurements');
 const colors=['#48b9ff','#48d6a1'];
 let html=series.map(([title],i)=>'<b style="color:'+colors[i]+'">'+xe(title)+' · '+counts[i]+'</b>').join(' &nbsp; ');
 return html+'<div style="display:grid;grid-template-columns:88px 1fr;gap:4px;padding-top:10px">'+
 [...edges,null].map((edge,j)=>'<span>'+(edge?'≤ '+edge:'> '+edges.at(-1))+' ms</span><div>'+series.map(([,arr],i)=>{
 const pct=100*arr[j]/(counts[i]||1);
 return '<div style="background:linear-gradient(to right,'+colors[i]+'55 '+pct+'%,transparent '+pct+'%);padding:0 6px">'+arr[j]+' · '+pct.toFixed(1)+'%</div>'
 }).join('')+'</div>').join('')+'</div>'
}
function diagPanel(b,gen){
 const api=window.pywebview.api;
 const root=$('targetInput').value.trim().replace(/^([a-z]:)$/i,'$1\\');
 let raw=false,partition=false,timer,seq=0;
 b.innerHTML='<h3>'+lx('Latence čtení a mapa LBA','Read latency and LBA map')+'</h3>'+
 '<p>'+lx('Nejprve spusť běžný Scan. Mapa je snímek před přesuny a pokrývá jen měřené soubory. Šedá znamená bez měření. LBA jsou logické adresy, nikoli poloha v NAND.','Run a regular Scan first. The snapshot precedes moves and only covers measured files. Grey means unmeasured. LBAs are logical addresses, not NAND locations.')+'</p>'+
 '<div class="xline"><button class="btn" id="dfiles">'+lx('Soubory','Files')+'</button><button class="btn" id="dpart">'+lx('Celý oddíl','Whole partition')+'</button><button class="btn" id="draw">'+lx('Celý disk','Whole disk')+'</button></div>'+
 '<div id="dopts" hidden><p id="dpartInfo" hidden>'+lx('Pouze vybraný oddíl včetně volného místa. Bez zápisu a fronty. LBA jsou relativní k oddílu. Vyžaduje správce a kořen jednotky.','Selected partition including free space. No writes or queue. Partition-relative LBAs. Requires administrator and a drive root.')+'</p><p id="dwholeInfo">'+lx('Pouze čtení všech oddílů i volného místa. Vyžaduje správce a kořen jednotky. Může trvat hodiny. Při chybě čtení test skončí.','Reads all partitions and free space. Requires administrator and a drive root. May take hours. Stops on a read error.')+'</p>'+
 '<div class="xline"><b>'+xe(root)+'</b><select id="depth12" class="input"><option value="25">Quick 0.25%</option><option value="200">Standard 2%</option><option value="1000">Extended 10%</option><option value="10000">Full 100%</option></select><select class="input" style="width:auto" id="dblock">'+[0,1,2,4,8,16].map(n=>'<option value="'+n+'">'+(n?n+' MiB':'Auto')+'</option>').join('')+'</select><label><input id="dretry" type="checkbox" checked> '+lx('2× opakovat nad','Retry twice above')+'</label><input class="input" style="width:76px" type="number" step="0.1" min="0.1" id="dlimit" value="20"> ms <button id="dstart" class="btn btn-primary">'+lx('Číst zařízení','Read device')+'</button><button id="dpause" class="btn">'+lx('Pauza / dál','Pause / resume')+'</button><button id="dstop" class="btn">Stop</button></div></div>'+
 '<p id="dmsg"></p><div id="dmap" style="display:grid;grid-template-columns:repeat(32,1fr);gap:2px"></div><div class="xline">LBA <input class="input" id="dlba" inputmode="numeric" style="width:160px"><button class="btn" id="dlookup">'+lx('Najít soubor','Find file')+'</button></div><div id="dpaths"></div><div id="dchart"></div>';
 const valid=()=>gen===xgen&&$('lab20').open;
 async function show(slot=-1,lba=''){
  clearTimeout(timer);
  const id=++seq,r=await api.diag_view(raw,slot,lba);
  if(!valid()||id!==seq)return;
  const d=raw&&(!!r.data.partition!==partition||(partition&&r.data.target!==root))?{}:r.data,p=r.pair;
  $('dopts').hidden=!raw;
  $('dpart').title=lx('Celý rozsah oddílu, bez ostatních oddílů a bez fronty obnovy','All partition sectors, no other partitions or refresh queue');
  $('dpartInfo').hidden=!partition;$('dwholeInfo').hidden=partition;
  $('depth12').disabled=partition||r.active;
  $('draw').disabled=$('dpart').disabled=r.active;
  $('dpart').classList.toggle('chosen',raw&&partition);
  $('dstart').textContent=partition?lx('Číst oddíl','Read partition'):lx('Číst zařízení','Read device');
  $('dstart').disabled=r.active;
  $('dpause').disabled=$('dstop').disabled=!r.active;
  $('dfiles').classList.toggle('chosen',!raw);$('draw').classList.toggle('chosen',raw&&!partition);
  $('dmsg').textContent=(raw&&d.total?(d.partition?lx('Oddíl · ','Partition · '):lx('Disk · ','Disk · ')):'')+(d.target||'')+' '+(d.status||'')+(d.total?' · Disk '+d.disk+' · '+d.sector+' B/LBA':'')+(d.block?' · '+d.block/1048576+' MiB · '+lx('opakováno','retested')+' '+d.retests+' · '+lx('zrychlilo','recovered')+' '+d.recovered:'')+(raw&&d.total?' · '+(100*d.done/(d.goal||d.total)).toFixed(2)+'%':'')+(d.truncated?' · '+lx('Index zkrácen','Index truncated'):'');
  if(raw&&d.done&&d.elapsed_ms)$('dmsg').textContent+=' · '+xn(d.done/1000/d.elapsed_ms)+' MB/s · '+lx('pokrytí','coverage')+' '+percent131(d.done,d.total,3)+'% · '+d.slow+'/'+d.bins.reduce((a,b)=>a+b,0)+' > '+d.limit+' ms'+(d.slow?' · '+lx('Prověř pomalé oblasti souborovým Scanem.','Check slow areas using a file Scan.'):'');
  $('dmap').innerHTML=d.total?d.cells.map((ms,i)=>'<button data-slot="'+i+'" title="LBA '+Math.floor(i*d.total/d.cells.length/d.sector)+' · '+(ms===null?'—':ms+' ms')+'" style="height:12px;border:0;cursor:pointer;background:'+(ms===null?'#526078':ms<=2?'#43bfad':ms<=8?'#58aafa':ms<=20?'#f3bf52':'#f27070')+'"></button>').join(''):'';
  if(slot>=0||lba!=='')$('dpaths').innerHTML=r.error?'LBA ?':'LBA '+r.first+' – '+r.last+(r.paths.length?xtable(['LBA','LBA',lx('Soubor','File'),'Offset B'],r.paths.map(row=>row.map(v=>xe(String(v)))))+(r.more?' …':''):' · '+lx('Bez známého souboru','No indexed file'));
  $('dchart').innerHTML=(d.total?'<p>'+lx('Maximum v buňce','Cell maximum')+' · 🟩 ≤2 · 🟦 ≤8 · 🟨 ≤20 · 🟥 >20 ms</p>':lx('Mapa vyžaduje dostupné rozložení disku.','Disk layout required for map.'))+
   '<h3>'+lx('Počet čtení podle latence','Read latency distribution')+'</h3>'+(d.bins?latencyChart(r.edges,[['Scan',d.bins]]):'—')+
   (!raw&&p.paired?'<h3>'+lx('Poslední obnova','Last refresh')+' · '+xe(p.target)+' · '+p.paired+' × SHA · '+p.block/1048576+' MiB</h3>'+latencyChart(r.edges,[[lx('Před','Before'),p.pre],[lx('Po','After'),p.post]]):'');
  if(r.active&&raw)timer=setTimeout(()=>{if(valid())show()},800)
 }
 function mode(value){raw=value;$('dpaths').textContent='';show()}
 $('dfiles').onclick=()=>mode(false);
 $('draw').onclick=()=>{if(partition)$('depth12').value='25';partition=false;mode(true)};
 $('dpart').onclick=()=>{partition=true;$('depth12').value='10000';mode(true)};
 $('dlookup').onclick=()=>show(-1,$('dlba').value.trim());
 $('dmap').onclick=e=>{if(e.target.dataset.slot!==undefined)show(+e.target.dataset.slot)};
 $('dpause').onclick=()=>api.toggle_pause(true);$('dstop').onclick=()=>api.stop_job(true);
 $('dstart').onclick=async()=>{
  const scope=partition;
  const v=await api.diag_preview(root);
  if(scope!==partition||!raw)return;
  if(!valid())return;
  if(!v.ok)return xnote(v.error);
  if(partition){
   if(!await confirm131(lx('Číst pouze oddíl ','Read only partition ')+root+' · '+(v.info.length/2**30).toFixed(2)+' GiB · Disk '+v.info.disk+' · 100 %'))return;
  }else if(!await confirm131(lx('Číst vzorky napříč zařízením včetně jiných oddílů?','Read across the device including other partitions?')+' '+$('depth12').value/100+'%'+'\nDisk '+v.info.disk+' · '+(v.info.total/2**30).toFixed(1)+' GiB · '+root))return;
  const result=await api.diag_start(root,v.info,+$('dblock').value,+$('dlimit').value,$('dretry').checked,partition?10000:+$('depth12').value,0,partition);
  if(!valid())return;
  if(!result.ok)xnote(result.error);else {partition=scope;mode(true)}
 };
 api.diag_view(true).then(r=>{if(valid()&&!seq){partition=!!(r.active&&r.data?.partition);if(partition)$('depth12').value='10000';mode(r.active)}})
}


async function xrender(tab){
 const gen=++xgen;xt=tab;xnote('');
 const tabs=[lx('Nastavení','Settings'),lx('Historie a SMART','History and SMART'),lx('Plánování','Schedule'),lx('Obnova','Recovery'),lx('Nápověda','Help'),lx('Aktualizace','Updates'),lx('Latence a LBA','Latency and LBA'),lx('Stáří a soubory','Age and files'),lx('Pokrytí','Coverage'),lx('Rozpočet','Budget'),lx('Výsledky V1–V4','Results V1–V4'),lx('Hry','Games'),lx('Připojení','Connection'),'Quick Scan','Benchmark'];
 $('xnav').innerHTML=tabs.map((v,i)=>xbtn(v,'xrender('+i+')','btn btn-sm '+(tab===i?'chosen':''))).join('');
 $('xstate').textContent=lx('Změny ulož před přepnutím záložky.','Save changes before switching tabs.');
 $('xfoot').innerHTML=[0,2].includes(tab)?xbtn(lx('Uložit nastavení','Save settings'),'xsave()','btn btn-primary'):'';
 const b=$('xbody');b.scrollTop=0;b.textContent='…';
 if(tab===0){b.innerHTML=xform(xfields())+xnum('min_age',lx('Min. stáří souboru při Scanu ve dnech (0 = vše)','Minimum file age in days for Scan (0 = all)'))+'<h3>'+lx('Limity · 0 vypíná omezení','Limits · 0 disables the limit')+'</h3><div class="xline">'+xnum('rate','MB/s')+xnum('interval',lx('Min. odstup obnovy ve dnech','Days between refreshes'))+'</div><h3>'+lx('Výluky · jedna cesta nebo maska na řádek','Exclusions · one path or pattern per line')+'</h3><textarea class="input" id="xxexclude" placeholder="*.vhdx&#10;D:\\Archive">'+xe(xo.exclude)+'</textarea>';
 const syncAuto=()=>{if($('xxauto')){const locked=!!($('xxdiagnostic')?.checked??xo.diagnostic);$('xxauto').disabled=locked;if(locked)$('xxauto').checked=false}};
 $('xxdiagnostic')?.addEventListener('change',syncAuto);syncAuto();return}
 if(tab>=7){try{await [insights12,coverage12,budget12,outcomes12,games12,link12,sample12,benchmark131][tab-7](b,gen)}catch(e){if(gen===xgen)b.textContent=String(e)}return}
 if(tab===6){diagPanel(b,gen);return}
 if(tab===5){renderUpdates(b);return}
 if(tab===4){b.innerHTML=help12()+xhelp();return}
 try{
 const v=await window.pywebview.api.lab_view(xr,xq,xc);if(gen!==xgen)return;if(v.error){b.textContent=v.error;return}
 if(v.invalid)xnote(lx('Vynechané poškozené záznamy','Skipped damaged records')+' · '+v.invalid);
 if(tab===2){b.innerHTML=xform(xplans())+'<p>'+xnum('hours',lx('Interval Scanu v hodinách','Scan interval in hours'))+'</p>'+lx('Jen při otevřené aplikaci. Žádný automatický Refresh.','Only while app is open. No automatic Refresh.')+'<p>'+xe(xo.target)+' · '+xd(v.plan)+'</p>'+xbtn(lx('Spustit čekající kontroly hned','Run pending checks now'),'xnow()')+xtable([lx('Kdy','When'),lx('Soubor','File'),'Status'],v.due.map(d=>[d.boot?'Restart':xd(d.due),xe(d.path),d.done===1?'SHA ✓':d.done===-2?'⚠ SHA-256':d.done?'⚠':'…']));return}
 if(tab===3){const dMsg=xo.diagnostic?lx('Blokováno režimem Jen diagnostika (SSD Lab → Nastavení).','Blocked by Diagnostics-only mode (SSD Lab → Settings).'):'';b.innerHTML=(v.incidents||[]).map(h=>'<div class="xline" style="border:1px solid currentColor;padding:10px;overflow-wrap:anywhere"><strong>'+lx('Blokace integrity','Integrity hold')+'</strong> '+xe(h.disk)+' · '+xe(h.stamp)+' · '+xe(h.reason)+' · '+xe(h.path)+'<br>'+lx('Porovnej soubor s důvěryhodnou zálohou. Při chybě mapování zkontroluj také NTFS. Běžný Scan blokaci neodstraní.','Compare the file with a trusted backup. Check NTFS after a mapping error. A regular scan cannot release this hold.')+'</div>').join('')+xbtn(lx('Najít TMP / BAK v aktuálním cíli','Find TMP / BAK in current target'),'xfind()')+'<p>'+lx('Nedokončené operace. Obnova vytvoří novou kopii vedle originálu. Porovnej nejdřív SHA-256.','Unfinished operations. Recovery creates a new copy beside the original. Compare SHA-256 first.')+'</p>'+(xo.diagnostic?'<p style="color:var(--amber);font-weight:600;">'+xe(dMsg)+'</p>':'')+xtable(['Status',lx('Cesta','Path'),''],v.journal.map(j=>[xe(j.stage)+'<br>'+xd(j.ts),xe(j.path)+'<br>'+xe(j.data.tmp)+'<br>'+xe(j.data.bak),(j.stage==='PENDING_VERIFY'?['compare','verify_v2']:['compare','resume','tmp','bak','dismiss']).map((a,i)=>{const dis=xo.diagnostic&&['tmp','bak'].includes(a);return xbtn(a==='verify_v2'?lx('Dokončit ověření','Finish verification'):a==='dismiss'?lx('Uzavřít','Dismiss'):[lx('Porovnat','Compare'),'Scan','+ TMP','+ BAK',lx('Uzavřít','Dismiss')][i],"xrecover("+j.id+",'"+a+"')",'btn btn-sm',dis,dis?dMsg:'')}).join(' ')]));return}
 if(!v.run){b.textContent=lx('Nejprve spusť Scan se zapnutou historií.','Run Scan with history enabled first.');return}
 xr=v.run.id;const d=v.run.data;
 let s=xrunToolbar(v,d,'xrender(xt)','xnote');
 s+=outcomeHtml(d);
 s+='<h3>SMART · '+xe(v.run.disk)+'</h3>'+xtable(['SMART',lx('Před','Before'),lx('Po','After'),'Δ'],Object.keys(d.before).map(k=>[xe(k),xe(d.before[k]),xe(d.after?.[k]),xe(d.delta?.[k])]));
 s+='<p>'+lx('Zápisy programu v bajtech','Program writes in bytes')+' · '+xe(d.stats?.refreshed_bytes)+' · '+xe(d.program_gib)+' GiB / '+lx('zařízení','device')+' '+xe(d.device_gib)+' GiB · '+lx('bez zlepšení','no gain')+' '+(d.no_gain||0)+'</p><details><summary>BitLocker · I/O</summary><pre>'+xe(d.bitlocker||'—')+'\n'+xe(JSON.stringify(v.live||{},null,2))+'\n'+xe(JSON.stringify(d.io?.slice(-10)))+'</pre></details>';
 s+='<h3>'+lx('Porovnání běhů a disků','Compare runs and disks')+'</h3>'+xtable([lx('Čas','Time'),'SSD','AVG MB/s','°C','Used %','TB'],v.runs.map((r,i)=>[xbtn(xd(r.ts),"xchoose(this.dataset.id)",'xlink').replace('<button','<button data-id="'+xe(r.id)+'"')+' '+xe(r.mode),xe(r.model||r.disk)+'<br>'+xe(r.target),'<meter min="0" max="'+Math.max(1,...v.runs.map(v=>v.avg||0))+'" value="'+(r.avg||0)+'"></meter> '+xn(r.avg),xn(r.temp),xn(r.wear),xe(r.writes)]))
 b.innerHTML=s
 }catch(e){xnote(e)}
}
async function xtrend(id){
 try{await xtrendChecked(id)}catch(e){xnote(e)}
}
async function xtrendChecked(id){
 const trend=api12().decline12?await api12().decline12(id):null;
 const a=await window.pywebview.api.lab_trend(id);if(a?.error||trend?.error){xnote(a.error||trend.error);return}const max=Math.max(1,...a.map(f=>f.avg||0));
 const t=$('xtrend');if(!t)return;
 if(trend&&(trend.error||![trend.reference,trend.current,trend.days,trend.pct].every(Number.isFinite))){
   t.textContent=trend.error||lx('Neúplná historie měření.','Incomplete measurement history.');return
 }
 t.innerHTML=(trend?'<p>'+trend.reference+' → '+trend.current+' MB/s · '+trend.days+' d · Δ '+(-trend.pct)+' % '+(trend.repeated?lx('Opakovaný pokles','Repeated decline'):trend.pct>=30?lx('Zopakuj měření','Repeat Scan'):'')+'</p>':'')+xtable([lx('Čas','Time'),'AVG MB/s','P5','Score',lx('Po','After'),'Status'],a.map(f=>[xd(f.ts),'<meter max="'+max+'" value="'+(f.avg||0)+'"></meter> '+xn(f.avg),xn(f.p5),xn(f.score),xn(f.after),xe(f.status)]));t.scrollIntoView()
}
async function xexport(noteTarget='xnote'){
 const out=(noteTarget==='hmNote'?hmNote:xnote);
 try{const result=await api12().lab_export(xr);out(result?.error||result)}catch(e){out(e)}
}
async function xnow(){try{const r=await window.pywebview.api.lab_tick(true);if(r.ok)$('lab20').close();else xnote(r.error||'Busy')}catch(e){failure131(e)}}
async function xfind(){try{xnote('…');const r=await window.pywebview.api.lab_find($('targetInput').value.trim());xnote(JSON.stringify(r,null,2))}catch(e){xnote(e)}}
async function xrecover(id,a){
 const restore=['tmp','bak'].includes(a);
 if(restore&&xo.diagnostic){xnote(lx('Blokováno režimem Jen diagnostika.','Blocked by Diagnostics-only mode.'));return}
 if((restore||a==='dismiss')&&arguments[2]!==true){
 xnote(restore?lx('Vytvořit samostatnou kopii? Může být neúplná.','Create separate copy? It may be incomplete.'):lx('Skrýt záznam bez smazání souborů?','Dismiss entry without deleting files?'));
 $('xfoot').innerHTML=xbtn(lx('Potvrdit','Confirm')+' '+a+' #'+id,"xrecover("+id+",'"+a+"',true)")+xbtn(lx('Zrušit','Cancel'),'xrender(3)');return}
 $('xfoot').innerHTML='';
 try{const r=await window.pywebview.api.lab_recover(id,restore?'restore':a,a);
 if(r.fragment&&restore){
   const desc=lx('Neověřená záloha. Uložit zvlášť jako neověřený fragment?','Unverified backup. Export separately as an unverified fragment?')+' '+r.size+' / '+(r.expected??'?')+' B';
   if(await confirm131(desc)){
     const copy=await window.pywebview.api.lab_recover(id,'fragment',a);
     xnote(copy.error||lx('Neověřený fragment · ','Unverified fragment · ')+copy.out)
   }
   return
 }
 if(r.target){$('lab20').close();setMode(false);restoreGames();$('targetInput').value=r.target;highlightActiveDrive();return}
 if(a==='dismiss'||(a==='verify_v2'&&r.ok))await xrender(3);
 xnote(r.error||r.out||(r.copies?JSON.stringify(r.copies,null,2):'OK'))}catch(e){xnote(e)}
}
function help12(){return '<h3>'+lx('Průvodce 14.0','Wizard 14.0')+'</h3><p>'+lx('Poslední Scan načte souhrn z historie. Pro obnovu proveď nový Scan. Při 60 °C lze počkat na ochlazení nebo pokračovat s původním prahem. Průvodce připraví všechny pomalé soubory ze Scanu. Nadlimitní výběr se nezkrátí. Změna cíle ruší plán. Výsledek porovnává pouze ověřené páry.','Last scan opens the saved summary. Run a fresh scan to refresh. At 60 °C you can wait for cooling or use the previous threshold. The wizard includes all slow files from the scan. The cap never silently trims the selection. Changing targets clears the plan. Results compare verified pairs only.')+'</p><h3>'+lx('Jak číst výsledky','Reading results')+'</h3><p>'+lx(
 'V Heatmapě zvol běh Refresh. Před a Po zobrazují podíl pomalých bajtů ve stejné původní oblasti. Po kontrolním čtení můžeš přepnout zdroj z okamžitého výsledku na přeměření. Zelená v rozdílu znamená zlepšení. Klikni na dlaždici pro soubory nebo na PNG pro obrázek. Při prohlížení Scanu lze porovnat starší Scan shodného svazku a velikosti bloku.',
 'Select a Refresh in Heatmap. Before and After show slow byte shares at the same original locations. After verification, switch between the immediate reading and the recheck. Green in Change means improvement. Click a tile for files or PNG for an image. While viewing a Scan you can compare earlier scans on the same volume with the same block size.')+'</p><p>'+lx(
 'Splněno znamená překročení prahu AVG a případně P5. Zrychleno je zisk přes 5 % pod limitem. Zhoršení značí propad přes 5 % pod limitem. Bez ověření dat zůstane stav neověřený. Plánovač v Rozpočtu navrhuje výběr podle úspory času na GiB. Volitelná pauza při nízkém přínosu se aktivuje nejdříve po třech párech mezi soubory. Nepřidává další soubory.',
 'Recovered meets AVG and, where required, P5. Improved gains over 5% below target. Regressed loses over 5% below target. Insufficient evidence stays unknown. Budget can rank estimated seconds saved per GiB. Optional low-gain pause works between files after at least three measured pairs. It never expands your selection.')+'</p>'+'<h3>14.0 · '+lx('Kalibrace a kontrola','Calibration and verification')+'</h3><p>'+lx(
 'Průvodce před Scanem čte jeden blok ze 7–12 velkých souborů. Při nejistotě může využít dřívější měření stejného svazku s blokem 16 MiB až 30 dní. Benchmark čte fyzický disk, standardně vzorek s bloky 8 MiB. Pro porovnání ulož výsledek jako Před. Stromek v záhlaví zapíná světýlka i ohňostroj. Při změně připojení nebo nestabilním měření platí původní profil. V Pro klikni na doporučený práh pro jeho převzetí. Obojí lze vypnout v SSD Lab. U her zavři klienty a vyber herní režim. Po Refresh zvol Přeměřit obnovené. Původní ID se po V1 může změnit, ověřujeme obsah pomocí SHA-256. Kontrola nemůže potvrdit shodu se servery hry. V mapě je změna podílu pomalých bajtů podle původní polohy v procentních bodech. Šedá znamená bez měření. Klikni na oblast a potom na soubor pro historii.',
 'The wizard samples 7–12 large files before Scan. If uncertain it can reuse a stable 16 MiB Scan of the same volume for 30 days. Benchmark reads the physical disk. The default sample uses 8 MiB blocks. Save as Before for comparison. Use the tree button for both lights and fireworks. Link changes or unstable readings retain the drive profile. Pro offers a recommendation. Turn calibration off in SSD Lab. Close clients and use Game mode. After Refresh choose Verify refreshed files. V1 can change file IDs. SHA-256 confirms content against the original, not the game server. Maps show changes in slow bytes by original position in percentage points. Grey is unmeasured. Select a region and click a file for history.')+'</p>'+'<h3>Windows · 14.0</h3><p>'+lx('Na systémovém svazku nabízí Pro kontroly SFC a DISM bez opravy. Bod obnovení je dobrovolný a nechrání osobní soubory. Před obnovou ověř zálohu. Výsledek UNKNOWN znamená neověřeno. Při hlášení ISSUE prověř Windows před obnovou. Samotné opotřebení neblokuje čtení. Pod 30 % vyžaduje zápis další potvrzení, pod 10 % je obnova zablokovaná.','On the system volume Pro offers SFC and DISM without repair. A restore point is optional and does not protect personal files. Verify your backup first. UNKNOWN means unverified. Investigate ISSUE before refresh. Wear alone does not block reading. Refresh requires confirmation below 30% and is blocked below 10%.')+'</p>'+'<div style="white-space:pre-wrap">'+xe(lx("SSD Gentle Refresh 14.0 \u2013 pr\u016fvodce\n\nHern\u00ed re\u017eim: Hry \u2192 P\u0159idat slo\u017eku nebo za\u0161krtni instalace na stejn\u00e9m svazku \u2192 Pou\u017e\u00edt v\u00fdb\u011br. Hern\u00ed Scan spus\u0165 v hlavn\u00edm okn\u011b. Po zm\u011bn\u011b filtr\u016f zopakuj Scan. Obnova pou\u017e\u00edv\u00e1 pouze odpov\u00eddaj\u00edc\u00ed frontu. \u00d7 ukon\u010d\u00ed re\u017eim.\n\nEZ pou\u017e\u00edv\u00e1 aktu\u00e1ln\u00ed generaci a \u0161\u00ed\u0159ku PCIe i pro syst\u00e9mov\u00fd svazek s V4. Scan i Quick Scan rozpoznaj\u00ed disk podle slo\u017eky. Gen1\u20135 \u00d74 maj\u00ed z\u00e1klad 400, 800, 1500, 2500 a 3500 MB/s. U\u017e\u0161\u00ed linky mohou pr\u00e1h sn\u00ed\u017eit. SATA, ATA a USB maj\u00ed 250 MB/s. Bez generace se pou\u017eije 1500 MB/s, bez \u0161\u00ed\u0159ky z\u00e1klad generace. N\u00e1hradn\u00ed pr\u00e1h ov\u011b\u0159 v Pro.\n\nNejd\u0159\u00edv vyber za\u0159\u00edzen\u00ed. Na d\u016fle\u017eit\u00fdch datech m\u011bj aktu\u00e1ln\u00ed z\u00e1lohu. Pokud se objev\u00ed chyby \u010dten\u00ed nebo varov\u00e1n\u00ed SMART, ukon\u010di z\u00e1t\u011b\u017e a dej p\u0159ednost z\u00e1chran\u011b dat. Quick Scan ani \u017e\u00e1dn\u00e1 mapa nepotvrzuj\u00ed bezvadnost cel\u00e9ho SSD.\n\nAutomatick\u00fd profil\nV Pro re\u017eimu klikni na kartu disku. Zna\u010dka \u2713 ukazuje shodu prahu a minima s p\u0159edvolbou. Gen5 pou\u017e\u00edv\u00e1 3 500 MB/s, Gen4 2 500, Gen3 1 500, v\u017edy s minimem 8 MiB. SATA/ATA m\u00e1 250 MB/s a 4 MiB. P\u0159ednost m\u00e1 aktu\u00e1ln\u00ed generace NVMe. Pokud ji syst\u00e9m nehl\u00e1s\u00ed, pou\u017eije se maxim\u00e1ln\u00ed. U nezn\u00e1m\u00e9 generace nebo USB se p\u0159edvolba nenastav\u00ed. Zkontroluj hodnoty ru\u010dn\u011b. Velikost linky \u00d72 \u010di \u00d74 automatika nem\u011bn\u00ed.\nVolba disku nem\u011bn\u00ed metodu V1\u2013V4 ani jej\u00ed ochrany. Ru\u010dn\u00ed hodnoty plat\u00ed do nov\u00e9ho v\u00fdb\u011bru za\u0159\u00edzen\u00ed. Pokud je chce\u0161 zachovat i po restartu, vypni Profil podle generace v Nastaven\u00ed a ulo\u017e. Kliknut\u00ed na samotn\u00fd rychl\u00fd profil st\u00e1le nastavuje i metodu. EZ m\u00e1 samostatn\u00e1 pravidla v\u010detn\u011b V4 pro syst\u00e9m.\n\n1. St\u00e1\u0159\u00ed a soubory\nZapni Historii a mapu, ulo\u017e a spus\u0165 b\u011b\u017en\u00fd Scan. V SSD Lab vyber St\u00e1\u0159\u00ed a soubory a po\u017eadovan\u00fd b\u011bh. Klikni na v\u011bkovou skupinu nebo hledej \u010d\u00e1st cesty. Barva odpov\u00edd\u00e1 pod\u00edlu bajt\u016f v souborech pod prahem AVG. \u0160ed\u00e1 znamen\u00e1 bez m\u011b\u0159en\u00ed. Souhrn pou\u017e\u00edv\u00e1 \u0161est v\u011bkov\u00fdch t\u0159\u00edd a zvl\u00e1\u0161tn\u00ed skupinu pro nezn\u00e1m\u00e9 st\u00e1\u0159\u00ed. AVG vych\u00e1z\u00ed z celkov\u00e9ho objemu a doby \u010dten\u00ed, P5 je pr\u016fm\u011br souborov\u00fdch P5.\nSt\u00e1\u0159\u00ed po\u010d\u00edt\u00e1me od posledn\u00ed zm\u011bny souboru, skute\u010dn\u00fd okam\u017eik z\u00e1pisu do NAND nezn\u00e1me. Posledn\u00ed zn\u00e1m\u00e1 obnova vych\u00e1z\u00ed z historie stejn\u00e9 cesty, velikosti a \u010dasu zm\u011bny. V Nastaven\u00ed m\u016f\u017ee\u0161 zadat minim\u00e1ln\u00ed st\u00e1\u0159\u00ed ve dnech. Nula filtr vyp\u00edn\u00e1. Po zm\u011bn\u011b ulo\u017e a zopakuj Scan. Aktivn\u00ed filtr vy\u017eaduje obnovu z odpov\u00eddaj\u00edc\u00ed fronty. Pouh\u00e9 st\u00e1\u0159\u00ed nevyvol\u00e1 z\u00e1pis.\n\n2. Quick Scan\nV EZ nebo SSD Lab otev\u0159i Quick Scan a vyber 0,25 %, 2 % nebo 10 %. Aplikace projde seznam zp\u016fsobil\u00fdch soubor\u016f od 4 MiB a odebere vzorek z ka\u017ed\u00e9 skupiny st\u00e1\u0159\u00ed a velikosti. Zaokrouhluje nahoru, nejv\u00fd\u0161e 512 soubor\u016f na skupinu. V ka\u017ed\u00e9m p\u0159e\u010dte jeden 4MiB blok. Pokud je pomal\u00fd, zm\u011b\u0159\u00ed jej je\u0161t\u011b dvakr\u00e1t a pou\u017eije medi\u00e1n. Uvid\u00ed\u0161 a\u017e 100 nejpomalej\u0161\u00edch vzork\u016f. Procento zde ozna\u010duje pod\u00edl soubor\u016f ve skupin\u011b. Zobrazen\u00fd objem zahrnuje opakov\u00e1n\u00ed. Quick Scan nevytv\u00e1\u0159\u00ed ani nem\u011bn\u00ed frontu. Pro obnovu spus\u0165 b\u011b\u017en\u00fd Scan.\nPro kontrolu cel\u00e9ho za\u0159\u00edzen\u00ed vyber ko\u0159en jednotky a otev\u0159i Latence a LBA \u2192 Cel\u00fd disk. Vy\u017eaduje spr\u00e1vce. Zvol 0,25 %, 2 %, 10 % nebo Full. Tady jde o pod\u00edl adresn\u00edho prostoru cel\u00e9ho za\u0159\u00edzen\u00ed v\u010detn\u011b ostatn\u00edch odd\u00edl\u016f. Vzorky jsou rovnom\u011brn\u011b rozlo\u017een\u00e9 a zaokrouhlen\u00e9 na sektory. Zkontroluj \u010d\u00edslo disku a kapacitu. Kalibra\u010dn\u00ed a opakovan\u00e1 \u010dten\u00ed se do pokryt\u00ed nepo\u010d\u00edtaj\u00ed. Test neprov\u00e1d\u00ed p\u0159\u00edm\u00fd z\u00e1pis do sektor\u016f.\n\n3. Pokryt\u00ed a pokra\u010dov\u00e1n\u00ed\nV Pokryt\u00ed vyber pr\u016fchod a klikni na jednu z 512 oblast\u00ed. Procento vych\u00e1z\u00ed z po\u010dtu skute\u010dn\u011b zm\u011b\u0159en\u00fdch bajt\u016f. Modr\u00e1 ozna\u010duje \u010d\u00e1ste\u010dn\u00e9 pokryt\u00ed, zelen\u00e1 cel\u00e9, oran\u017eov\u00e1 p\u0159ekro\u010den\u00ed limitu, \u010derven\u00e1 opakovan\u00e9 p\u0159ekro\u010den\u00ed v historii. Barva zachycuje i velikost m\u011b\u0159ic\u00edho bloku a zvolen\u00fd \u010dasov\u00fd limit. Porovn\u00e1vej podobn\u00e9 podm\u00ednky. Kliknut\u00ed uk\u00e1\u017ee rozsah LBA, maximum, datum a po\u010det n\u00e1v\u0161t\u011bv. Mapa je logick\u00e1, polohu v NAND neur\u010duje.\nUkl\u00e1d\u00e1 se posledn\u00edch 30 pr\u016fchod\u016f pro shodn\u00e9 za\u0159\u00edzen\u00ed a rozlo\u017een\u00ed v m\u00edstn\u00ed datab\u00e1zi, i p\u0159i vypnut\u00e9 historii soubor\u016f. P\u0159i \u0159\u00e1dn\u00e9m zastaven\u00ed Full vyber p\u0159eru\u0161en\u00fd z\u00e1znam a Pokra\u010dovat. Po p\u00e1du m\u016f\u017ee b\u00fdt pot\u0159eba zopakovat posledn\u00edch p\u0159ibli\u017en\u011b 10 sekund. P\u0159i chyb\u011b \u010dten\u00ed, zm\u011bn\u011b identity nebo nedostupn\u00e9m identifik\u00e1toru rozlo\u017een\u00ed se pokra\u010dov\u00e1n\u00ed nenab\u00edz\u00ed. Po p\u0159esunu soubor\u016f obnov jejich mapu nov\u00fdm Scanem.\n\n4. P\u0159\u00ed\u010diny zpomalen\u00ed\nV \u010d\u00e1sti St\u00e1\u0159\u00ed a soubory sleduj upozorn\u011bn\u00ed na chyby, teplotu od 65 \u00b0C, soub\u011b\u017enou z\u00e1t\u011b\u017e a zm\u011bny p\u0159i opakov\u00e1n\u00ed. Srovn\u00e1n\u00ed mlad\u00fdch a star\u0161\u00edch t\u0159\u00edd vy\u017eaduje aspo\u0148 t\u0159i soubory v pou\u017eit\u00e9 t\u0159\u00edd\u011b. Zobraz\u00ed se, pokud star\u0161\u00ed t\u0159\u00eddy dosahuj\u00ed m\u00e9n\u011b ne\u017e 65 % rychlosti mlad\u00fdch. Jde o indicie. Pokud v\u0161e zpomalilo, zkontroluj P\u0159ipojen\u00ed. P\u0159i \u0161pi\u010dk\u00e1ch zopakuj Scan po vychladnut\u00ed a v klidu.\n\n5. Rozpo\u010det\nPo Scanu si ve front\u011b vyber kandid\u00e1ty a otev\u0159i Rozpo\u010det. Zadej GiB. \u0158adit lze podle sekund na GiB, nejv\u011bt\u0161\u00ed \u010dasov\u00e9 \u00faspory nebo nejmen\u0161\u00edho z\u00e1pisu. Odhad p\u0159edpokl\u00e1d\u00e1, \u017ee se rychlost dostane na pr\u00e1h dan\u00e9ho souboru. Vynech\u00e1 zanepr\u00e1zdn\u011bn\u00e9 polo\u017eky, mal\u00fd historick\u00fd p\u0159\u00ednos a polo\u017eky bez kladn\u00e9ho odhadu. U selektivn\u00edho re\u017eimu vych\u00e1z\u00ed cena z d\u00e9lek potvrzen\u00fdch rozsah\u016f. Zobrazuje se prvn\u00edch 200 n\u00e1vrh\u016f, celkov\u00fd po\u010det a sou\u010det zahrnuje v\u0161echny.\nPonechat za\u0161krtnut\u00fd jen tento v\u00fdb\u011br uprav\u00ed aktu\u00e1ln\u00ed frontu. Samotn\u00e9 pl\u00e1nov\u00e1n\u00ed obnovu nespust\u00ed. V\u00fdb\u011br je postupn\u00fd od nejlep\u0161\u00ed polo\u017eky, nemus\u00ed b\u00fdt matematicky optim\u00e1ln\u00ed. Samostatn\u00fd limit TBW p\u0159i z\u00e1pisu plat\u00ed d\u00e1l. Odhad z\u00e1pis\u016f programu se m\u016f\u017ee li\u0161it od intern\u00edch z\u00e1pis\u016f NAND.\n\n6. Dlouhodob\u00e9 v\u00fdsledky\nV Pl\u00e1nov\u00e1n\u00ed zapni kontroly po 30, 90 a 180 dnech. Nez\u00e1visle lze zapnout 24 hodin, 7 dn\u00ed a ov\u011b\u0159en\u00ed po restartu. Term\u00edny se p\u0159idaj\u00ed budouc\u00edm obnov\u00e1m s ov\u011b\u0159en\u00fdm SHA-256. Aplikace mus\u00ed b\u011b\u017eet a disk mus\u00ed b\u00fdt p\u0159ipojen. Zpo\u017ed\u011bn\u00fd v\u00fdsledek m\u00e1 skute\u010dn\u00e9 datum m\u011b\u0159en\u00ed. Zm\u011bn\u011bn\u00fd nebo nedostupn\u00fd soubor se nepo\u010d\u00edt\u00e1 jako \u00fasp\u011b\u0161n\u011b ov\u011b\u0159en\u00fd. V\u00fdsledky V1\u2013V4 zobraz\u00ed medi\u00e1ny i konkr\u00e9tn\u00ed z\u00e1znamy. T\u0159i te\u010dky znamenaj\u00ed \u010dek\u00e1n\u00ed a v\u00fdstraha ne\u00fasp\u011b\u0161nou kontrolu.\n\n7. Hry\nV hlavn\u00edm okn\u011b klikni na Hern\u00ed re\u017eim nebo otev\u0159i SSD Lab \u2192 Hry. Za\u0161krtni instalace, p\u0159idej dal\u0161\u00ed slo\u017eky nebo aktu\u00e1ln\u00ed c\u00edl a klikni na Pou\u017e\u00edt v\u00fdb\u011br. Hledaj\u00ed se obvykl\u00e9 cesty Steam, Epic, GOG, Ubisoft, EA a Battle.net. Seznam nemus\u00ed b\u00fdt \u00fapln\u00fd.\nJeden v\u00fdb\u011br mus\u00ed b\u00fdt na stejn\u00e9m svazku. U v\u00edce slo\u017eek se v c\u00edli zobrazuje spole\u010dn\u00e1 cesta. Hern\u00ed Scan i Quick Scan \u010dtou jen vybran\u00e9 v\u011btve. Nad\u0159azen\u00e1 slo\u017eka zahrnuje podslo\u017eky. V\u00fdb\u011br se ukl\u00e1d\u00e1 lok\u00e1ln\u011b. Zav\u0159en\u00edm dialogu bez potvrzen\u00ed zm\u011bny zahod\u00ed\u0161. Tla\u010d\u00edtko \u00d7 v hlavn\u00edm okn\u011b ukon\u010d\u00ed hern\u00ed re\u017eim.\nPro jednu slo\u017eku nebo disk m\u016f\u017ee\u0161 rovnou zapnout Jen archivy. Filtr pracuje podle p\u0159\u00edpony v\u010detn\u011b .bin a .dat. Pro cel\u00fd disk je povinn\u00fd. M\u00edsto syst\u00e9mov\u00e9ho disku vyber adres\u00e1\u0159 hry. Zn\u00e1m\u00e9 cesty ulo\u017een\u00fdch pozic, nastaven\u00ed a mod\u016f se ve v\u00fdchoz\u00edm stavu vynech\u00e1vaj\u00ed. V4 v\u00fdluky zachov\u00e1 v\u017edy. Nestandardn\u00ed cesty zkontroluj ru\u010dn\u011b.\nZav\u0159i hry, klienty a aktualizace. Spus\u0165 Hern\u00ed Scan v hlavn\u00edm okn\u011b. Kontrolu proces\u016f lze vypnout pro m\u011b\u0159en\u00ed. P\u0159ed obnovou je v\u017edy povinn\u00e1 a dostupn\u00e9 \u00fadaje nemus\u00ed b\u00fdt \u00fapln\u00e9. Po zm\u011bn\u011b v\u00fdb\u011bru zopakuj b\u011b\u017en\u00fd Scan. Pro Refresh zkontroluj frontu a zvol Obnovit ze Scanu. Quick Scan tuto frontu nevytvo\u0159\u00ed.\n\n8. Detail souboru\nVe St\u00e1\u0159\u00ed a soubory klikni na soubor. Pruh ukazuje maxima latence podle pozice. Tabulka obsahuje a\u017e 32 nejpomalej\u0161\u00edch blok\u016f s offsetem, rychlost\u00ed, latenc\u00ed a p\u0159\u00edpadn\u011b LBA za\u010d\u00e1tku bloku. P99 se uk\u00e1\u017ee od 100 \u010dten\u00ed. P\u0159i zapnut\u00e9m opakov\u00e1n\u00ed mohou b\u00fdt dostupn\u00e9 hodnoty jednotliv\u00fdch pokus\u016f. Klikni na offset pro t\u0159i nov\u00e1 \u010dten\u00ed. Vy\u017eaduje nezm\u011bn\u011bnou identitu souboru a svazku. Opakov\u00e1n\u00ed neupravuje frontu.\n\n9. P\u0159ipojen\u00ed\nPorovnej sou\u010dasnou a maxim\u00e1ln\u00ed generaci PCIe a \u0161\u00ed\u0159ku linky. Hodnoty poch\u00e1zej\u00ed z \u00fadaj\u016f Windows. Uvid\u00ed\u0161 dostupn\u00fd model, revizi firmwaru, typ sb\u011brnice, sektor, cluster, podporu TRIM a v\u00fdstup BitLockeru. Most USB a ovlada\u010de mohou n\u011bkter\u00e9 \u00fadaje skr\u00fdt. Nezn\u00e1m\u00e1 hodnota neznamen\u00e1 chybu. Stav TRIM nepotvrzuje proveden\u00ed posledn\u00edho p\u0159\u00edkazu.\n\n10. V\u00fdsledky V1\u2013V4 a \u010das\nVyber svazek a otev\u0159i V\u00fdsledky V1\u2013V4. Porovn\u00e1n\u00ed vyu\u017e\u00edv\u00e1 \u00fasp\u011b\u0161n\u00e9 skute\u010dn\u00e9 obnovy od 10.2 s ov\u011b\u0159en\u00edm SHA a m\u011b\u0159en\u00edm p\u0159ed i po. Pro f\u00e9rov\u011bj\u0161\u00ed srovn\u00e1n\u00ed pou\u017eij r\u016fzn\u00e9 podobn\u00e9 soubory p\u0159i stejn\u00e9 z\u00e1t\u011b\u017ei. Experiment\u00e1ln\u00ed tabulka bere posledn\u00ed obnovu ka\u017ed\u00e9 cesty, stejn\u00fd blok, t\u0159\u00eddu velikosti a p\u00e1smo p\u016fvodn\u00ed rychlosti po 250 MB/s. V r\u00e1mci skupiny vezme shodn\u00fd po\u010det z\u00e1znam\u016f pro dostupn\u00e9 metody. Nep\u0159episuje soubory pro \u00fa\u010dely benchmarku. V4 m\u00e1 st\u00e1le vlastn\u00ed povinn\u00e9 kontroly.\n\u010cas v sekund\u00e1ch odhadujeme jako sou\u010det velikost\u00ed v desetinn\u00fdch MB d\u011blen\u00fdch p\u0159\u00edslu\u0161nou rychlost\u00ed MB/s. Rozd\u00edl p\u0159ed a po odpov\u00edd\u00e1 jednomu sekven\u010dn\u00edmu \u010dten\u00ed. Z\u00e1porn\u00e1 \u00faspora znamen\u00e1 zpomalen\u00ed. V\u00fdsledek mohou ovlivnit cache a rozd\u00edly v datech. Re\u00e1ln\u00fd \u010das na\u010d\u00edt\u00e1n\u00ed hry z\u00e1vis\u00ed tak\u00e9 na CPU a dekompresi.\n","SSD Gentle Refresh 14.0 \u2013 user guide\n\nGame mode: Games \u2192 Add folder or check installations on one volume \u2192 Apply selection. Start Game Scan from the main window. Rescan after filter changes. Refresh requires the matching queue. \u00d7 exits game mode.\n\nThe wizard uses active PCIe generation and width even on the V4 system volume. Scan and Quick Scan resolve folders to volumes. Gen1\u20135 \u00d74 thresholds are 400, 800, 1500, 2500 and 3500 MB/s. Narrow links may lower them. SATA, ATA and USB use 250 MB/s. Missing generation uses 1500 MB/s, missing width uses the generation default. Review fallback values in Pro.\n\nBack up important data first. Stop testing a drive with read errors or critical SMART warnings and prioritize data recovery. Neither a sample nor a completed scan proves that an SSD is healthy.\n\nAutomatic profile\nSelect a drive card in Pro. The check mark shows a matching speed threshold and minimum file size. Gen5 uses 3500 MB/s, Gen4 2500, Gen3 1500, each with 8 MiB minimum. SATA/ATA uses 250 MB/s and 4 MiB. Current NVMe generation takes precedence over the maximum. Unknown generations and USB leave settings unchanged. Check the threshold manually for a narrower link or USB bridge.\nDrive selection preserves the method and safeguards. Manual edits stay until another drive selection. Disable Profile by generation in Settings and save to keep manual settings across restarts. Clicking an actual preset still changes the method. The wizard uses its own defaults, including V4 for Windows.\n\n1. Age and files\nEnable History and map, save and run a regular Scan. Open Age and files in SSD Lab, choose a run and click a bucket or search by path. Colour represents the share of bytes in files below their AVG threshold. Grey means unmeasured. AVG divides total bytes by estimated read time. P5 is the average file P5.\nAge uses modification time. It cannot date physical NAND writes. Last known refresh matches path, size and timestamp. Set a minimum age in days under Settings, save and rescan. Zero disables the filter. With filtering enabled, Refresh requires a matching queue. Age alone never triggers writes.\n\n2. Quick Scan\nOpen Quick Scan in EZ or SSD Lab. Choose 0.25%, 2% or 10%. The sampler enumerates eligible files of 4 MiB or more. It samples each age and size class, rounding up to at most 512 files per class. It reads a 4 MiB block per sampled file and repeats slow reads twice, using the median. Up to 100 slowest samples are displayed. Percentages refer to file counts. Byte totals include rereads. A regular Scan is required to build a refresh queue.\nFor device sampling, choose a drive root and open Latency and LBA \u2192 Whole disk as administrator. Select 0.25%, 2%, 10% or Full. Confirm the disk number and size. The percentage now applies to the whole device, including other partitions. Samples are evenly distributed and sector aligned. Calibration and retries do not increase coverage. This test never writes raw sectors.\n\n3. Coverage and resume\nChoose a pass under Coverage. Each of the 512 cells tracks measured bytes. Blue indicates partial coverage, green complete, orange a latency over the limit and red repeated exceedances in the retained history. Click a cell for LBAs, peak latency, last time and visit count. Compare like block sizes and time limits. LBAs do not show physical NAND placement.\nThe local database retains 30 passes per device and layout, independently of file history. After stopping a Full read, select that pass and Resume. A crash may require rereading about ten seconds of work. Resume requires matching device and layout information and is unavailable for read errors. Rescan files after moves to rebuild file mappings.\n\n4. Interpreting slowdowns\nAge and files flags I/O or health problems, temperatures of at least 65 \u00b0C, concurrent load, transient and persistent slow reads. For age comparisons we require three files per included bucket. The age hint appears when older buckets achieve less than 65% of the speed of younger ones. These are clues. Recheck under low load after cooling. If everything is slower, check Connection.\n\n5. Budget\nSelect files in the queue, open Budget and set GiB. Rank by seconds saved per GiB, largest time saving or smallest write. Savings assume reaching each file's AVG threshold. Busy files, repeated low gains and non-positive estimates are omitted. Selective mode uses confirmed ranges to estimate cost. Only the first 200 suggestions are displayed. Totals and selection include all proposals.\nKeep only these files selected changes the queue without starting Refresh. The greedy plan is approximate. The separate write cap still applies. Logical write volume differs from physical NAND activity.\n\n6. Long-term results\nEnable checks after 30, 90 and 180 days in Schedule. Checks after 24 hours, seven days and reboot remain separate. Only future SHA-verified refreshes are scheduled. The app must be running with the drive connected. Results use actual measurement dates. Changed or unavailable files do not count as successful checks. Results V1\u2013V4 lists medians and individual records. Dots indicate pending work and a warning indicates a failed check.\n\n7. Games\nOpen Game mode or SSD Lab \u2192 Games. Check detected installations, add folders or the current target, then Apply selection. Detection looks for Steam, Epic, GOG, Ubisoft, EA and Battle.net. Some locations may require manual selection.\nChoose folders on one volume. The target shows their common path. Game Scan and Quick Scan only visit selected trees. Parents include nested folders. Your selection is saved locally. Close the dialog without applying to discard changes. \u00d7 exits game mode.\nFor one folder or drive enable Archives only on the main screen. This extension filter includes .bin and .dat and is mandatory for whole drives. Choose a game folder instead of an entire system volume. Known saves, settings and mods are excluded by default and always in V4. Review custom locations manually.\nClose games, launchers and updates. Start Game Scan from the main window. Process checks are optional for scans and mandatory for refresh. Detection is best effort. Rescan after changes and review the queue before refreshing. Quick Scan does not create a queue.\n\n8. File explorer\nClick a file under Age and files. The strip shows peak latency by position. Up to 32 slowest blocks include offset, throughput, latency, starting LBA when available and captured retry speeds. P99 requires 100 reads. Click an offset for three new reads. File and volume identity must still match. This does not change the queue.\n\n9. Connection\nCompare active and maximum PCIe generation and width. Windows may expose model, firmware revision, bus, sector and cluster sizes, device TRIM support and BitLocker status. Drivers and USB bridges can hide information. Missing values are inconclusive. Device support does not prove a specific TRIM ran.\n\n10. Comparing methods and estimating time\nSelect a volume and open Results V1\u2013V4. The comparison uses successful SHA-verified refreshes from 10.2 onward with measured before and after speeds. Compare different similar files under similar load. Experimental groups take the latest refresh per path, using the same read block size, file size class and 250 MB/s starting speed band. Equal sample counts are used across represented methods in a group. No benchmark writes are performed. V4 still requires its protected workflow.\nThe estimated time is the sum of each file's decimal MB divided by its measured MB/s. Savings compare one sequential read before and after. Negative values mean slower reads. Caching, CPU and decompression can affect actual game loading times.\n"))+'</div>'}
function xhelp(){
 return [['safe','v4 System Safe',lx('Nyní přímo v hlavním seznamu Metoda obnovy jako v4 System Safe. Pro systémový disk: jen Move, povinné SHA-256, SMART, teplota, Anti-jitter a systémové výluky.','Now directly in the main Refresh method dropdown as v4 System Safe. For OS drives: Move only, mandatory SHA-256, SMART, temperature, Anti-jitter and system exclusions.')],...xfields(),...xplans(),['','Scan → Refresh',lx('Zálohuj. Ulož volby, vypni Full Refresh a spusť Scan. Pro System Safe a Selective použij jeho dokončenou frontu na témže místním NTFS se stejnou velikostí bloku. Přepínače mají přednost před hlavním panelem. Při chybějícím SMART se chráněný zápis zablokuje.','Back up first. Save settings, turn off Full Refresh and run Scan. Protected modes require its complete queue on the same local NTFS with identical block size. Switches override main settings. Missing SMART blocks protected writes.')],
 ['','Score · 0–100',lx('Vyšší skóre značí větší zpomalení. Zohledňuje AVG, P5, nejhorší blok, podíl pomalých bloků, historii, teplotu, zátěž a opakování. O zápisu rozhodují prahy. Velikostní hranice jsou 16, 64, 256 a 1024 MiB.','Higher scores mean more slowdown. Uses AVG, P5, worst block, slow fraction, history, temperature, load and retest. Thresholds control writes. Size boundaries are 16, 64, 256 and 1024 MiB.')],
 ['','NTFS',lx('Mapa ukazuje logické clustery při měření. Přesun nezaručuje konkrétní umístění v NAND. Selektivní režim čte SHA celého souboru a přesouvá jen opakovaně pomalé rozsahy.','Map shows logical clusters at scan time. Placement in NAND is unknown. Selective mode hashes the entire file and moves only repeatedly slow ranges.')],
 ['','MB/s · I/O',lx('Orientační limit mezi bloky. Nula vypne omezení. Čítače a SMART zahrnují i jiné procesy. ⚠ označuje nulové či záporné zlepšení.','Approximate limit between blocks. Zero disables it. Counters and SMART include other processes. ⚠ indicates no improvement.')]].map(([k,t,d])=>'<h3>'+t+'</h3>'+d).join('')
}
document.addEventListener("keydown",ev=>{
  if(ev.key!=="Tab"||!$("modalBg").classList.contains("open"))return;
  const list=[...$("modalBg").querySelectorAll('input,button')].filter(x=>!x.disabled&&x.getClientRects().length);
  if(!list.length)return;
  const i=list.indexOf(document.activeElement);
  ev.preventDefault();
  list[(i<0?0:i+(ev.shiftKey?-1:1)+list.length)%list.length].focus();
});
$("modalBg").addEventListener("click", ev => { if (ev.target === $("modalBg")) closeModal(false); });
$("modalInput").addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); closeModal(true); } });
document.addEventListener("keydown", ev => { hideDriveTip(); if (ev.key === "Escape" && $("modalBg").classList.contains("open")) closeModal(false); });
// Pro layout. Keep the original inputs and event handlers as the single source of settings.
const folds11=[
 ['measure','Parametry měření','Measurement',[]],
 ['refresh','Nastavení obnovy','Refresh options',['Full','VerifySha','Fallback','AutoTrim']],
 ['protect','Bezpečnost a ochrana','Safeguards',['Smart','Thermal','Mapping']],
 ['exclude','Výluky souborů','Exclusions',['System','OneDrive','Exclude']],
 ['extra','Pokročilé nastavení','Advanced',['AvgOnly','Jitter','IgnoreLog','Contiguous','RetryLocked']]
];
let layoutTimer11,ready11=false;
async function updateNow11(){
 if($('lab20').open)return;
 $('lab20').showModal();
 await xrender(5);
 if($('lab20').open && xt===5)await checkRelease();
}

function defaults113(){return {before:true,after:true,deep:false,point:false,winre:true}}
function choices113(node,p,admin){
 const checks=[
 ['before','SFC a DISM před obnovou','SFC and DISM before'],
 ['after','SFC a DISM po obnově','SFC and DISM afterwards'],
 ['deep','Podrobný DISM /ScanHealth','In-depth DISM /ScanHealth'],
 ['winre','Ověřit prostředí WinRE','Check Windows RE'],
 ['point','Vytvořit bod obnovení (volitelné)','Create restore point (optional)']];
 for(const [key,cs,en] of checks){
  const label=document.createElement('label'),input=document.createElement('input');
  label.style.cssText='display:block;margin:4px 0;cursor:pointer';input.type='checkbox';input.dataset.wkey=key;
  input.disabled=!admin||state.running;input.checked=admin&&p[key];
  input.onchange=()=>p[key]=input.checked;label.append(input,' '+lx(cs,en));node.append(label)
 }
}
function schedule113(){
 clearTimeout(state.winTimer113);
 const path=$('targetInput').value.trim();
 if(state.winPath113!==path){if(state.winVolume113)setProtectionVolume(null);state.winPath113=path;state.winInfo113=null;render113()}
 if(!path||state.running)return;
 state.winTimer113=setTimeout(async()=>{
  try{
   const v=await window.pywebview.api.ez_volume(path);
   if(path===$('targetInput').value.trim()){setProtectionVolume(v);render113()}
  }catch{}
 },320)
}
function winText113(r){
 const unk=lx('nezjištěno','unknown');
 if(r.error)return r.error;
 if(r.SFC)return 'SFC · '+r.SFC+'\nDISM · '+(r['DISM /ScanHealth']||r['DISM /CheckHealth'])+'\nWinRE · '+r.WinRE+'\n'+lx('ISSUE = nález, UNKNOWN = neověřeno, RESTART = restart. Žádné automatické opravy.','ISSUE = problem, UNKNOWN = unverified, RESTART = restart required. No automatic repairs.');
 const date=(r.last||'').replace(/^(\d{4})(\d\d)(\d\d)(\d\d)(\d\d).*$/,'$1-$2-$3 $4:$5');
 return [lx('Ochrana systému','System Protection')+' · '+(r.policy||r.disabled?lx('zásada nebo vypnutá VSS','policy or disabled VSS'):lx('ověř v nastavení','verify in settings')),
 lx('Poslední bod','Latest point')+' · '+(date?'#'+r.id+' · '+date:r.points===0?lx('žádný','none'):unk),
 'VSS · '+(r.vss==null?unk:r.vss+' / '+(r.max??'—')+' GiB'),
 lx('Volno pro VSS','VSS volume free')+' · '+(r.storageFree==null?unk:r.storageFree+' GiB'),
 lx('Volno na OS','OS free')+' · '+(r.free==null?unk:r.free+' GiB'),
 'WinRE · '+(r.WinRE||unk)].join('\n')
}
async function winAction113(mode){
 if(state.running||state.winBusy113)return;
 if(mode==='restore'&&!await openModal(lx('Obnovení systému','System Restore'),lx('Otevře se průvodce Windows. Obnovení se samo nespustí.','Open the Windows wizard. No automatic restore.'),lx('Otevřít','Open'),false))return;
 const cancelCheck=document.createElement('button');
 if(['info','check'].includes(mode)){
  cancelCheck.className='btn btn-danger';
  cancelCheck.textContent=lx('Přerušit kontrolu Windows','Cancel Windows check');
  cancelCheck.style.cssText='position:fixed;right:24px;bottom:22px;z-index:50000';
  cancelCheck.classList.add('cancelWindows1322');
  cancelCheck.onclick=async()=>{try{if((await api12().cancel_windows_check()).ok)document.querySelectorAll('.cancelWindows1322').forEach(el=>el.disabled=true)}catch(e){failure131(e)}};
  document.body.append(cancelCheck)
 }
 const checkedTarget=$('targetInput').value;
 state.winAction113=mode;state.winBusy113=true;state.winInfo113=lx('Probíhá kontrola Windows. Vyčkej na dokončení.','Checking Windows. Wait for completion.');render113();
 try{
  const result=await window.pywebview.api.windows_check(mode,!!state.wp113?.deep);
  state.winInfo113=result.opened?lx('Otevřeno ve Windows.','Opened in Windows.'):winText113(result);
 }catch(e){state.winInfo113=String(e)}
 finally{cancelCheck.remove();if(checkedTarget!==$('targetInput').value)state.winInfo113=null;state.winBusy113=false;render113()}
}
function render113(){
 const panel=$('winPanel113');if(!panel)return;
 const visible=(!!state.winVolume113?.system||state.winBusy113)&&state.uiMode!=='ez';
 panel.hidden=!visible;panel.style.display=visible?'':'none';
 if(!visible)return;
 const admin=!!state.lastInitInfo?.admin;
 const key=[state.lang,state.running,admin,!!xo.diagnostic,state.winBusy113,state.winInfo113].join('|');
 if(panel.dataset.key===key&&state.wp113)return;
 panel.dataset.key=key;
 panel.querySelector('summary span').textContent=lx('Ochrana systému Windows','Windows protection');
 const b=$('winBody113');b.replaceChildren();
 choices113(b,state.wp113??=defaults113(),admin);
 const info=document.createElement('div');info.style.whiteSpace='pre-line';info.style.color='var(--text)';
 info.textContent=state.winInfo113||(admin?lx('Kontroly bez opravy. Bod nenahrazuje zálohu.','Checks only. A point cannot replace a backup.'):lx('Vyžaduje správce.','Administrator required.'));b.append(info);
 if(state.winBusy113&&['info','check'].includes(state.winAction113)){
  const cancel=document.createElement('button');cancel.className='btn btn-sm';
  cancel.textContent=lx('Přerušit kontrolu','Cancel check');
  cancel.classList.add('cancelWindows1322');
  cancel.onclick=async()=>{try{if((await api12().cancel_windows_check()).ok)document.querySelectorAll('.cancelWindows1322').forEach(el=>el.disabled=true)}catch(e){failure131(e)}};
  b.append(cancel)
 }
 for(const [id,cs,en] of [['info','Stav ochrany a VSS','Protection and VSS'],['check','Ověřit integritu','Verify integrity'],['properties','Nastavení ochrany','Protection settings'],['restore','Průvodce obnovením','Restore wizard']]){
  const el=document.createElement('button');el.className='btn btn-sm';el.style.margin='4px 4px 0 0';el.textContent=lx(cs,en);
  el.disabled=state.running||!admin||!!state.winBusy113||(xo.diagnostic&&['restore','properties'].includes(id));
  el.onclick=()=>winAction113(id);b.append(el)
 }
}
async function prepare113(cfg,target){
 let v;
 try{v=await window.pywebview.api.protection_target(target)}
 catch(e){showToast(String(e),'err');return false}
 if(v.critical){showToast(lx('SMART hlásí závadu. Nejdřív zálohuj data.','SMART fault. Back up first.'),'err');return false}
 if(v.health!=null&&v.health<10){showToast(lx('Zbývá méně než 10 % životnosti. Obnova zablokována.','Below 10% remaining life. Refresh blocked.'),'err');return false}
 if(v.health!=null&&v.health<30){
   cfg.wearConfirmed=await openModal('SMART · '+v.health+' %',lx('Vysoké opotřebení. Mám ověřenou zálohu a přijímám riziko dalších zápisů.','High wear. I have a verified backup and accept further writes.'),lx('Potvrdit riziko','Accept risk'),true);
   if(!cfg.wearConfirmed)return false
 }else if(v.health!=null&&v.health<70)showToast('SMART · '+v.health+' % · '+lx('Ověř zálohu','Check your backup'),'warn');
 if(v.error||!v.guid){
   return await openModal('Windows',lx('Nelze určit systémový svazek. Pokračovat bez kontrol Windows?','Cannot identify the system volume. Continue without Windows checks?'),lx('Pokračovat','Continue'),true)
 }
 cfg.windows113={system:v.system,guid:v.guid};
 if(!v.system)return true;
 const opts=v.admin?{...(state.uiMode==='ez'?defaults113():state.wp113||defaults113())}:{before:false,after:false,winre:false,point:false,deep:false};
 const choice=await new Promise(resolve=>{
  const d=document.createElement('dialog');d.id='protection113';
  d.style.cssText='width:min(485px,91vw);max-height:90vh;overflow:auto;background:var(--surface);color:var(--text);border:1px solid #426486;border-radius:14px;padding:22px;font:14px/1.5 Segoe UI';
  d.innerHTML='<b style="color:var(--text);font-size:18px">'+lx('Ochrana systému Windows','Windows protection')+'</b><p style="overflow-wrap:anywhere">'+xe(target)+'</p>';
  choices113(d,opts,!!v.admin);
  const msg=document.createElement('p');msg.style.color='var(--scope-warning,#ffca73)';
  msg.textContent=(v.admin?lx('Kontroly mohou trvat desítky minut. SFC a DISM nic neopravují. Neověřený výsledek před obnovou zastaví zápis. ','Checks can take many minutes. SFC and DISM do not repair files. Unverified pre-checks block refresh. '):lx('Kontroly a vytvoření bodu vyžadují správce. ','Checks and restore point creation require administrator rights. '))+lx('Bod obnovení je dobrovolný. Osobní soubory nechrání. Ověř zálohu a u šifrovaného disku dostupnost klíče BitLocker.','A restore point is optional. It does not cover personal files. Verify your backup and have your BitLocker recovery key available if encrypted.');
  d.append(msg);
  const dataOnly=cfg.method==='replace'&&!xo.selective;
  const finish=action=>{d.close();d.remove();resolve(action)};
  if(dataOnly){
    const note=document.createElement('p');
    note.textContent=lx('V1 obnoví pouze běžná data. Pro systémové složky přepni na V4 a spusť nový Scan.','V1 refreshes regular data only. Switch to V4 and run a new scan for system folders.');
    const change=document.createElement('button');change.className='btn';change.textContent=lx('Přepnout na V4','Switch to V4');
    change.onclick=()=>finish('safe');d.append(note,change);
  }
  for(const [key,cs,en] of [['cancel','Zrušit','Cancel'],['ok','Pokračovat k potvrzení','Continue to review']]){
   const b=document.createElement('button');b.className='btn';b.style.marginRight='8px';
   b.textContent=dataOnly&&key==='ok'?lx('Pokračovat jen s daty','Continue with data only'):lx(cs,en);
   b.onclick=()=>finish(key);d.append(b)
  }
  d.oncancel=e=>{e.preventDefault();finish('cancel')};
  d.onclose=()=>{d.remove();resolve('cancel')};
  document.body.append(d);d.showModal()
 });
 if(choice==='safe'){
   setMode(false);
   chooseMethod('safe');
   showToast(lx('Spusť nový Scan V4.','Start a new V4 scan.'),'info');
 }
 if(choice!=='ok')return false;
 Object.assign(cfg.windows113,opts);
 return true;
}


function full4Active(){return state.uiMode!=='ez'&&$('methodSelect').value==='safe'&&!!$('full4')?.checked}
function syncScope4(){
 if($('cal12'))$('cal12').hidden=full4Active();
 if(!$('scope4'))return;
 const safe=state.uiMode!=='ez'&&$('methodSelect').value==='safe';
 if(!safe)$('slow4').checked=true;
 const full=full4Active();
 $('btnStart').classList.toggle('full4wide',full);
 $('scope4').hidden=!safe;
 $('extra4').hidden=!full;
 $('scopeTitle4').textContent=lx('Rozsah obnovy V4','V4 refresh scope');
 $('slowLabel4').textContent=lx('Selektivní · pouze pomalé soubory','Selective · slow files only');
 $('fullLabel4').textContent=lx('Kompletní · všechny způsobilé soubory','Full · all eligible files');
 $('measureLabel4').textContent=lx('Měřit rychlost i při Full Refresh','Measure speed during Full Refresh');
 $('risk4').textContent=lx('Více zápisů. Platí minimum velikosti, výluky a historie. SHA-256 zůstává povinné.','More writes. Minimum size, exclusions and history apply. SHA-256 remains mandatory.');
 for(const id of ['slow4','full4','measure4'])$(id).disabled=state.running;
 for(const id of ['thresholdInput','btnProbeThresh'])$(id).disabled=state.running||full;
 $('p5Preview').hidden=full;
 $('thresholdInput').closest('div').style.opacity=full?'.45':'';
 if(safe)$('chkJitter').checked=!full;
 if(full){
  $('methodNotice').textContent=lx('Nejprve analyzuj. Zápis vyžaduje potvrzení.','Analyze first. Writes require confirmation.');
  $('btnStart').textContent=state.applyMode?lx('▶ Zkontrolovat V4 Full','▶ Review V4 Full'):lx('▶ Analyzovat kompletní obnovu','▶ Analyze full refresh');
 }
}
function review4(q,p,cfg,warning=''){
 return new Promise(resolve=>{
 const d=document.createElement('dialog');d.id='reviewFull4';
 d.style.cssText='width:min(540px,90vw);border-radius:14px;border:1px solid #426486;padding:22px;background:var(--surface);color:var(--text);font:14px/1.5 Segoe UI;max-height:90vh;overflow:auto';
 const a=p?.analysis||q.analysis4||{},g=n=>n==null?'—':(n/2**30).toFixed(3)+' GiB';
 const row=(k,v)=>'<div style="display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid #29384e;padding:5px 0"><span>'+xe(k)+'</span><b>'+xe(String(v))+'</b></div>';
 const blocked=p&&(p.over||p.tasks.length);
 d.innerHTML='<b style="color:var(--text);font-size:18px">V4 Full · '+(p?lx('Potvrzení obnovy','Confirm refresh'):lx('Výsledek analýzy','Analysis results'))+'</b>'+
 '<div style="overflow-wrap:anywhere;margin:7px 0">'+xe(q.target)+'</div>'+
 row(lx('Obsazeno na svazku','Used on volume'),g(a.used_snapshot_bytes||null))+
 row(lx('Ve frontě','Queued'),q.count+' · '+g(q.total_bytes))+
 row(lx('Vybráno','Selected'),(p?.count??q.selected_count??q.count)+' · '+g(q.selected_bytes??q.total_bytes))+
 row(lx('Zamčené při čtení','Locked on read'),g(a.skip_locked_bytes||0))+
 row(lx('Pod minimem','Below minimum'),g(a.skip_small_bytes||0))+
 row(lx('Systémové a vyhrazené položky','System and reserved items'),(a.skip_reserved_items||0)+(a.skip_system_items||0))+
 row(lx('Filtry a výluky','Filters and exclusions'),g(a.skip_filter_bytes||0))+
 (p?row(lx('Odhad přesunu / limit','Estimated move / limit'),g(p.estimate)+' / '+p.limit+' GiB')+
 row('Disk '+p.disk+' · NTFS · Admin ✓','SMART ✓ · '+p.temp+' °C / 70 °C')+
 row(lx('Údržba Windows','Windows maintenance'),p.tasks.join(', ')||lx('Nezjištěna','None detected')):'')+
 '<p>'+lx('Velikosti jsou uvedeny jen u známých souborů. Fronta nepokrývá celý svazek.','Sizes cover known files only. The queue does not cover the entire volume.')+'</p>'+
 '<div style="white-space:pre-line;color:var(--scope-warning,#ffca73)">'+xe(warning)+(blocked?lx(' Start blokován. Zkontroluj limit a údržbu.',' Start blocked. Check budget and maintenance.'):p?lx('Přesunou se i rychlé soubory. Vyšší objem zápisů.','Includes fast files. Increased writes.'):lx('Zatím se nic nepřesunulo.','No files have been moved.'))+'</div>'+
 (p?'<p><label><input type="checkbox" id="backup4"> '+lx('Mám aktuální zálohu důležitých dat.','I have a current backup of important data.')+'</label></p>':'');
 const bar=document.createElement('div');bar.style.cssText='display:flex;flex-wrap:wrap;gap:8px;margin-top:16px';
 function add(label,id){const el=document.createElement('button');el.className='btn';el.textContent=label;el.onclick=()=>d.close(id);bar.append(el);return el}
 add(lx('Zrušit','Cancel'),'cancel');add(lx('Zobrazit soubory','View files'),'files');add(lx('Upravit limit','Edit limit'),'limit');
 const go=add(p?lx('Spustit V4 Full','Start V4 Full'):lx('Přejít na Refresh','Go to Refresh'),'ok');
 go.style.background='#095789';go.style.color='#fff';go.disabled=!!p;
 if(p)d.querySelector('#backup4').onchange=e=>go.disabled=!!blocked||!e.target.checked;
 d.append(bar);document.body.append(d);
 d.onclose=()=>{
  const action=d.returnValue;d.remove();
  if(action==='files')switchTab('queue');
  if(action==='limit'){$('foldmeasure').open=true;$('maxWriteInput').focus();$('maxWriteInput').select()}
  if(action==='ok'&&!p)setMode(true);
  resolve(action==='ok'&&!go.disabled);
 };d.showModal();
 });
}
function build11(){
 $('methodNotice').insertAdjacentHTML('beforebegin','<div id="methodCard"><button class="mini-link" id="learn11" onclick="methodHelp11()"></button><b id="methodName"></b><div id="methodDesc"></div></div>');
 $('methodCard').append($('methodNotice'));
 $('methodCard').insertAdjacentHTML('afterend',`<div id="scope4" hidden style="background:var(--surface-2);color:var(--text);border:1px solid var(--border-strong);padding:8px;border-radius:7px;line-height:1.55;font-size:12px">
 <b id="scopeTitle4"></b>
 <label style="display:block"><input type="radio" name="scope4" id="slow4" checked> <span id="slowLabel4"></span></label>
 <label style="display:block"><input type="radio" name="scope4" id="full4"> <span id="fullLabel4"></span></label>
 <div id="extra4"><label><input id="measure4" type="checkbox" checked> <span id="measureLabel4"></span></label>
 <div id="risk4" style="color:var(--scope-warning,#ffca73)"></div></div></div>`);
 $('scope4').onchange=()=>{syncMethodLocks();updateStartButton()};
 $('customProfBar').insertAdjacentHTML('afterend','<div class="adv-only" id="profile11"></div><div class="adv-only" id="cal12"></div>');
 const old=['secWhat','secFilters'].map(k=>document.querySelector('[data-i18n="'+k+'"]').parentElement.parentElement);
 for(const [id,cs,en,keys] of folds11){
  const fold=document.createElement('details');fold.id='fold'+id;fold.className='adv-only fold11';
  fold.innerHTML='<summary><span></span><output></output></summary><div class="toggles"></div>';
  $('hintBox').before(fold);
  const items=fold.lastChild;
  if(id==='measure')items.append(document.querySelector('.num-grid'));
  for(const key of keys)items.append($('chk'+key).closest('.toggle-row'));
  if(id==='exclude')items.append($('groupDetails'));
  fold.ontoggle=()=>save11();
 }
 $('foldmeasure').insertAdjacentHTML('afterend','<details class="adv-only fold11" id="winPanel113" hidden><summary><span>Windows</span></summary><div style="font-size:12px;padding:7px;line-height:1.55;overflow-wrap:anywhere" id="winBody113"></div></details>');
 for(const el of old)el.remove();
 $('groupDetails').ontoggle=()=>save11();
 document.querySelector('.sidebar-scroll').addEventListener('change',options11);
 }
function save11(){
 if(!ready11)return;
 clearTimeout(layoutTimer11);
 layoutTimer11=setTimeout(()=>{
  const api=window.pywebview?.api;
  if(!api?.save_layout)return;
  const open=folds11.filter(([k])=>$('fold'+k).open).map(([k])=>k);
  if($('groupDetails').open)open.push('groups');
  api.save_layout(open).catch(e=>showToast(String(e),'err'))
 },220)
}
function restore11(value){
 const open=Array.isArray(value?.open)?value.open:['measure'];
 for(const [id] of folds11)$('fold'+id).open=open.includes(id);
 $('groupDetails').open=open.includes('groups');
 ready11=true
}
function method11(m){
 return {
 replace:['V1 · '+lx('Bezpečný přepis','Verified copy'),lx('Hry a data. Kopie, záloha a SHA-256. Na systémovém svazku vynechá Windows, Program Files, ProgramData a AppData.','Games and data. Copy, backup and SHA-256. Skips Windows, Program Files, ProgramData and AppData on the OS volume.')],
 hybrid:['V2 · Hybrid',lx('V1 pro data. Systémové složky a pevné odkazy jen přes NTFS Move se správcem. Zámky se neobcházejí.','V1 for data. System folders and hard links require NTFS Move and admin rights. Locks are respected.')],
 move:['V3 · NTFS Move',lx('Přesun clusterů na NTFS. Vyžaduje správce.','Relocate clusters on NTFS. Requires admin.')],
 safe:['V4 · System Safe',lx('Systémový disk. NTFS Move, SHA-256 a SMART. Vyžaduje správce.','System drive. NTFS Move, SHA-256 and SMART. Requires admin.')]
 }[m]
}
function effective11(){return xo.selective&&!isSafeMethod()?'move':$('methodSelect').value}
function methodHelp11(){
 const m=effective11(),[name,desc]=method11(m);
 if(m==='safe')return openModal(name,desc+'\n\n'+lx(
 'Selektivní obnova vybírá pomalé soubory podle AVG a P5. Kompletní obnova zahrne i rychlé soubory. Platí minimální velikost, filtry, historie a výluky. V SSD Lab vypni výběr bloků.\n\nV režimu Scan spusť analýzu. Ve Frontě ověř výběr. Přepni na Refresh, zkontroluj limit zápisů a potvrď zálohu. I při vypnutém měření se soubory čtou kvůli SHA-256. Volba Scan všech souborů frontu nevytvoří.',
 'Selective uses AVG and P5. Full includes fast files. Minimum size, filters, history and exclusions still apply. Disable selective blocks in SSD Lab.\n\nAnalyze in Scan mode, check the Queue and switch to Refresh. Review the budget and confirm your backup. SHA-256 still requires reads with measurement off. Scan all files does not create a queue.'));
 openModal(name,desc+'\n\n'+$('methodNotice').textContent+'\n\n'+t('hintMethod')+'\n\n'+lx('Pro V4 vyber metodu už před Scanem. Přepnutí metody nastaví její výchozí volby. Podrobnosti jsou v Nápovědě.','Choose V4 before scanning. Selecting a method restores its defaults. See Help for details.'))
}
function options11(){
 const m=effective11(),write=state.applyMode,move=m!=='replace';
 document.body.classList.toggle('writing11',!!write);
 const [name,desc]=method11(m);
 $('methodName').textContent=name;$('methodDesc').textContent=desc;
 $('learn11').textContent=lx('Jak funguje?','How it works');
 for(const [k,cs,en,keys] of folds11){
  const fold=$('fold'+k);
  fold.querySelector('summary span').textContent=lx(cs,en);
  let on=0,total=0;
  for(const key of keys){
   const el=$('chk'+key),row=el.closest('.toggle-row');
   const visible=({Full:m!=='safe'&&(write||el.checked),AutoTrim:write,Fallback:write&&m==='hybrid',Mapping:write&&move,VerifySha:write&&move,Contiguous:write&&move,RetryLocked:write&&move})[key]??true;
   row.classList.toggle('pro-hidden',!visible);
   row.classList.toggle('lock11',el.disabled&&!state.running);
   if(visible){total++;if(el.checked)on++}
  }
  fold.classList.toggle('pro-hidden',keys.length>0&&total===0);
  fold.querySelector('output').textContent=k==='exclude'?exclusionInputs().filter(el=>el.checked).length+'/7 '+lx('skupin','groups'):total?on+'/'+total:'';
 }
 $('foldrefresh').querySelector('summary span').textContent=$('chkFull').checked?'Full Refresh · '+lx('bez měření','no measurements'):lx('Nastavení obnovy','Refresh options');
 $('foldrefresh').classList.toggle('warn11',$('chkFull').checked);
 $('foldmeasure').querySelector('summary span').textContent=lx('Měření a limit zápisů','Measurement and write limit');
 syncScope4();render113();
}
build11();
if (window.pywebview && window.pywebview.api) initApp();
window.addEventListener("pywebviewready", initApp);
</script>
</body>
</html>
"""
