"""Combine coverage.py with the isolated (-I -S) interpreter's line events."""
from pathlib import Path
import coverage, hashlib, json
root=Path(__file__).resolve().parents[1]
src=next((root/'src').glob('ssd*13.0.1*.py'))
sha=hashlib.sha256(src.read_bytes()).hexdigest()
cov=coverage.Coverage()
cov.load()
if str(src) not in cov.get_data().measured_files(): raise SystemExit('Run tests from repository root first')
print('Standard coverage')
cov.report(precision=2)
for path in sorted((root/'tools').glob('run-*/lines.json')):
    log=path.with_name('lab.log').read_text('utf-8-sig')
    if 'Tests exited 0' not in log or 'Test image detached and removed' not in log: continue
    record=json.loads(path.read_text())
    if record['digest']!=sha:continue
    print('Adding verified VHDX line events')
    cov.get_data().add_lines({str(src):record['lines']})
print('Combined coverage')
pct=cov.report(precision=2)
cov.json_report(outfile=str(root/'coverage12.json'))
print('85% target met' if pct>=85 else 'Coverage target still open')
