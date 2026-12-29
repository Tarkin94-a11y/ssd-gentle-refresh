# v14.0 Preview · Phase 1

The local reference is commit `0f67a90269dab76bbbb898bc4f0a986f093c66ef` (local tag `baseline/v13.2.6`). It predates the tray feature. Use a separate worktree for comparison so the preview stays intact.

| Check | v13.2.6 | v14.0 Preview |
|---|---:|---:|
| Python tests passed | 589 | 595 |
| WebView2 checks passed | 470 | 474 |

Run these checks on Windows with Python 3.13 and the dependencies in requirements.txt. Use a normal desktop session for the tray smoke test.

```powershell
python tools/assemble.py --check
python tools/check_package.py
python -X utf8 tools/regression.py --modules
python -X utf8 tools/regression.py
python -X utf8 tests/test_ui_100.py
python -X utf8 tools/tray_smoke.py
```

The smoke test exercised a real WebView2 window and Windows Forms notification icon with simulated task state. It checked hiding, progress, pause/resume, restoring, reopening, idle exit and disposal. Separate tests check Explorer absence, busy locks, TRIM, stopping and a single completion notification. No live system refresh was run. The preview EXE was built locally. The UI tests ran from source.

Phase 1 retains the assembled single-file build. The new tray unit has no disk I/O or refresh logic. Subsequent architecture changes can be tested against the reference before replacing the assembler.

## Phase 2 · UI split

The UI reference is local commit `1b761c4`. 603 Python tests and 480 WebView2 checks passed. All 325 original entries in each language retained their values. The assembled UI has 1,027 entries per language, including the help page.

Two hidden WebView2 windows used the same mock backend and a 1390 × 900 window. Visible text, titles, element positions, dimensions and foreground and background colors matched for Wizard and Pro, light and dark themes, and Czech and English. This comparison covered the initial views. It did not compare animated canvas pixels or simulate a live refresh. The embedded HTML in the local EXE matched the tested document.

## Phase 3 - Python package

Reference commit `dcf04e8`. All 43 source units imported separately in fresh Python processes. The same 603 regression tests passed on the package and the standalone export. The 480 WebView2 checks passed against the exported document. The tray smoke test passed using the modular backend.

The local preview EXE contained all 43 units and the exact HTML generated from the UI sources. A temporary copy acknowledged v14.0 in hidden startup mode and exited successfully. This probe does not install an update. No live system refresh or destructive disk test was performed.

## Phase 4 - Backend components

Reference commit `bd158c5`. The 68 function and method bodies from the former backend matched their original syntax trees after extraction. Both builds passed 603 Python tests. The 480 WebView checks and tray smoke test passed.

## Phase 5 - Shared policy

Both the Python package and standalone script passed 611 tests each, including eight new backend and safety tests. All 54 source units imported independently. The 480 WebView checks and native tray smoke passed. The local EXE included all units and the expected HTML. A temporary copy passed the hidden startup probe.

A separate comparison against `bd158c5` matched 176 synthetic routing and exclusion cases across four methods, eleven directory types, two link counts and two path forms. Another 768 synthetic cases matched the earlier guard decisions for remaining life, temperature, critical alerts, mandatory monitoring, read/write mode and confirmation. These comparisons cover the decisions themselves. They do not simulate device firmware, live Windows maintenance or interruption of real disk writes. No live system refresh was run.

## Phase 6 - Refresh worker

Reference commit `ac38199`. The package and standalone export each passed 617 regression tests. Six new tests cover per-file retry state, queue and budget control, cancellation, read-only routing, cleanup order and separation from the UI bridge. The older V4 fault injector now targets the synthetic file directly because the original caller moved. It checks that Windows error cases actually reach the injected failure.

All 64 units imported independently. The 480 WebView checks and native tray smoke passed. The local EXE included the expected modules and HTML and passed the hidden launch probe. The SHA-256 sidecar matched the local binary.

In both Python variants, local V1 and V2 data runs scanned and replaced an isolated 8 MiB file per method and rechecked the result. SHA-256, size, last-write time and ACL stayed equal. The file ID changed as expected for replacement. Comparison maps and reports passed verification. The modular worker paused at simulated 70 °C, stayed paused at 61 °C and resumed reading at 60 °C.

The local integration probes did not perform V2 Move fallback, V3 or V4 physical moves, live system refresh or a signed update. The EXE was startup-tested. File integration checks ran from Python.

## Phase 7 - Method separation

Reference commit `4c4e1cc`. All 625 tests passed in both variants. Two older tests now pass the same internal Move setting as JobAPI for protected jobs. New negative cases reject mismatched requests. The underlying NTFS engine was moved unchanged, with a shared cluster rounding helper added.

## Phase 8 - Integration audit

Both variants passed 627 tests after the fixes. A simulated report failure after a successful replacement caused a second write attempt before the fix. With WinError 32 and 33 the regression now confirms one call, one charge and zero retries. A separate test checks that WinError 5 during V2 volume validation cannot trigger either write engine.

All 66 source units imported independently and passed global name checks. Against phase 6, all 74 public API signatures, the WebView HTML and 176 routing decisions matched. All 480 WebView checks, the native tray test and the modular thermal guard test passed. The local unsigned EXE passed embedded module, HTML and hidden startup checks. Its SHA-256 matched the sidecar and inventory.

An elevated `./tools/ntfs.ps1 -Both` run created a fresh 1.5 GiB VHDX per variant. Both runs passed 13 scenarios plus follow-up checks for substituted files, diagnostics, analysis and checkpoint restart. The script verified detachment and removed both images. V4 blocked without telemetry. V4 writes used simulated SMART readings with real NTFS moves. No live system refresh, power-loss test or hardware endurance measurement was performed. [Detailed Czech audit](AUDIT_14_CS.md).
