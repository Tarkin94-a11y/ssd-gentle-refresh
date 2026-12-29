"""Join source units at build time. The executable never loads external Python files."""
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
methods/v3_move
core/scanner
core/integrity
methods/v1_replace
core/safety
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
analytics/report
diagnostics/sample
diagnostics/all_files
diagnostics/api
updater/api
analytics/wizard
analytics/api
core/queue
core/jobs
core/worker
core/backend
ui/tray
main
""".split()
def build():
    units=[(ROOT/'app'/(name+'.py')).read_text('utf8') for name in UNITS]
    html=render_ui()
    # Keep one literal for the portable script and the isolated WebView test harness.
    literal = 'r"""'+html+'"""' if '"""' not in html else repr(html)
    units.insert(UNITS.index('main'), 'HTML_UI = '+literal+'\n')
    source='\n\n'.join(units)
    p=ROOT/'src/ssd_gentle_refresh_v14.0_webview.py'
    compile(source,str(p),'exec')
    raw=source.encode()
    if '--check' in sys.argv:
        if p.read_bytes()!=raw:raise SystemExit('Regenerate source with python tools/assemble.py')
    else:
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(raw)
    print(hashlib.sha256(raw).hexdigest())
if __name__=='__main__':build()
