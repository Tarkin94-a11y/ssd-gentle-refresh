"""Export an optional standalone script from the application package."""
import ast
import hashlib
from pathlib import Path
import sys
if __package__:
    from .ui_bundle import render_ui
else:
    from ui_bundle import render_ui
ROOT=Path(__file__).resolve().parents[1]
UNITS="""\
core/windows
core/telemetry
core/locks
core/paths
core/ntfs
core/scanner
core/integrity
methods/v1_replace
core/safety
core/policy
backup/windows
methods/v4_system
core/locking
updater/release
updater/authenticode
updater/install
analytics/outcomes
diagnostics/latency
analytics/budget
core/games
diagnostics/survey
diagnostics/calibration
diagnostics/heatmap
diagnostics/degradation
diagnostics/profiles
diagnostics/performance
core/launcher
diagnostics/verification
core/session
core/selection
methods/v2_hybrid
methods/v3_move
methods/dispatch
analytics/report
diagnostics/sample
diagnostics/all_files
diagnostics/api
updater/api
analytics/wizard
analytics/api
core/queue
core/jobs
worker/progress
worker/journal
worker/thermal
worker/startup
worker/items
worker/queue
worker/scan
worker/move
worker/apply
worker/completion
core/worker
backup/recovery
core/preferences
core/scheduler
core/progress
core/lifecycle
ui/desktop
diagnostics/drives
analytics/files
backup/protection
core/trim
core/backend
ui/tray
ui/webview_profile
main
""".split()
def portable_unit(name):
    path = ROOT / 'app' / (name + '.py')
    source = path.read_text('utf8')
    lines = source.splitlines(keepends=True)
    for node in ast.walk(ast.parse(source, filename=str(path))):
        if isinstance(node, ast.ImportFrom) and (node.module or '').startswith('app.'):
            if any(alias.asname or alias.name == '*' for alias in node.names):
                raise ValueError(f'Unsupported portable import in {path}:{node.lineno}')
            for index in range(node.lineno - 1, node.end_lineno):
                lines[index] = ''
    return ''.join(lines)


def build():
    units=[portable_unit(name) for name in UNITS]
    html=render_ui()
    # Keep one literal for the portable script and the isolated WebView test harness.
    literal = 'r"""'+html+'"""' if '"""' not in html else repr(html)
    units.insert(UNITS.index('main'), 'HTML_UI = '+literal+'\n')
    source='\n\n'.join(units)
    if __package__:
        from .release_checks import source_version
    else:
        from release_checks import source_version
    p=ROOT/'src'/f'ssd_gentle_refresh_v{source_version()}_webview.py'
    compile(source,str(p),'exec')
    raw=source.encode()
    if '--check' in sys.argv:
        if p.read_bytes()!=raw:raise SystemExit('Regenerate source with python tools/assemble.py')
    else:
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(raw)
    print(hashlib.sha256(raw).hexdigest())
if __name__=='__main__':build()
