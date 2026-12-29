# v14.0 Preview · Phase 1

The local reference is commit `0f67a90269dab76bbbb898bc4f0a986f093c66ef` (local tag `baseline/v13.2.6`). It predates the tray feature. Use a separate worktree for comparison so the preview stays intact.

| Check | v13.2.6 | v14.0 Preview |
|---|---:|---:|
| Python tests passed | 589 | 595 |
| WebView2 checks passed | 470 | 474 |

Run these checks on Windows with Python 3.13 and the dependencies in requirements.txt. Use a normal desktop session for the tray smoke test.

```powershell
python tools/assemble.py --check
python -X utf8 tools/regression.py
python -X utf8 tests/test_ui_100.py
python -X utf8 tools/tray_smoke.py
```

The smoke test exercised a real WebView2 window and Windows Forms notification icon with simulated task state. It checked hiding, progress, pause/resume, restoring, reopening, idle exit and disposal. Separate tests check Explorer absence, busy locks, TRIM, stopping and a single completion notification. No live system refresh was run. The preview EXE was built locally. The UI tests ran from source.

Phase 1 retains the assembled single-file build. The new tray unit has no disk I/O or refresh logic. Subsequent architecture changes can be tested against the reference before replacing the assembler.
