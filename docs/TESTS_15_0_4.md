# SSD Gentle Refresh 15.0.4 · Local source verification

The earlier local candidate passed the hidden startup probe outside the Codex sandbox.

| Local command | Result |
| --- | --- |
| `python tools/regression.py --modules` | 689 passed |
| `python tools/regression.py` | Same 689 passed against the assembled script |
| `python tests/test_ui_100.py` | 542 WebView2 checks using fixtures |

Eight new cases in [test_security1504.py](../tests/test_security1504.py) exercise invalid job flags, preview and schedule validation, a simulated two-file Move with a mapping failure and a broken CSV writer, incident storage failure, reporting failures, thread privilege lifetime, child environment and navigation restrictions.

A failed incident write leaves an in-memory block on refresh and TRIM. It cannot guarantee a persistent block after process exit. Investigate the original incident and storage failure before any further writes.

Move failures and privilege calls were simulated. These results do not cover a physical SSD refresh, an elevated Windows maintenance run, package provenance, or an antivirus verdict. The earlier v15.0.3 EXE requires independent review. Do not disable Windows security features.

## Native runtime update

The x64 package uses SQLite 3.55.0 and OpenSSL 3.5.10. Both 689-test suites passed with these DLLs preloaded. All nine release checks passed against the local build, including the FileVersion negative test. Eight temporary-data tests passed again. The expanded WebView2 suite adds 11 checks for Wizard defaults, presets, input validation, Refresh configuration and stale scan invalidation. The native runtime results above refer to the earlier candidate.

An earlier sandboxed probe failed while loading Python.Runtime. The same EXE passed in a normal user context. Hidden probes now exit on initialization failure without showing a blocking error dialog. Normal launches report the exception without assuming a missing WebView2 installation. A full isolated Windows VM test remains outstanding.
