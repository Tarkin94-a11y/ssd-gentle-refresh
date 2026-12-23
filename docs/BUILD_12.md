# Building and testing v12

Windows 10/11 x64, Python 3.13 x64 and WebView2. Use a clean virtual environment and run build.bat from the repository root. The build checks the generated script, runs the Python suite, builds one portable executable with version resources and generates inventory and checksum files. The published v12.0 executable is unsigned.

## Source layout

Edit the 41 units in app/. core houses scanning, telemetry, queues and job orchestration. methods groups V1 replacement, V2 routing, V3 moves and V4 gates. diagnostics, analytics, backup, updater and ui contain the corresponding implementation. Several APIs are separate mixins. The Win32 engine retains a shared namespace for compatibility. Source units are assembled at build time, not imported independently or fetched at runtime.

Run python tools/assemble.py after edits. Review the generated diff, then update the source fingerprint in tests/test_v100.py only after verifying test isolation. The standalone script under src runs with Python and the listed dependencies. Run python tools/assemble.py --check before packaging.

## Reproduce

From the repository root on Windows in PowerShell, with the project dependencies installed, run

```powershell
python -m pip install coverage
python -m coverage run --source=src tools/regression.py
python -X utf8 tests/test_ui_100.py
python -X utf8 -m coverage run --source=src --append tools/calibration_scan.py
python -X utf8 -m coverage run --source=src --append tools/probe.py
python tools/combined_coverage.py
```

The two probes use temporary data. For the extended storage suite run tools/ntfs.ps1 from an elevated PowerShell with Python 3.13 available. It creates a new disposable VHDX, initializes and formats that virtual disk, runs the isolated-volume tests, then removes the image. Keep 3 GiB free. Review the run log and run combined_coverage.py again. It includes successful VHD runs only when their source hash matches. The test scripts use assertions, so do not enable Python optimization.

Install Playwright in the development environment with Edge available to run tools/screens12.py. It uses synthetic browser data and saves guide images under docs/v12. For the offline upgrade probe, run python tools/upgrade12.py followed by the directory containing the pinned original v11.3.2 source and EXE. The candidate must already be built.

The GitHub workflow builds a candidate artifact under read-only permissions. The VHD job is optional on manual runs. Publishing requires a separate release step. See [signing policy](../CODE_SIGNING.md) and [dependency review](THIRD_PARTY.md).

## Hosted Windows temperature checks

GitHub Actions uses a simulated 37 °C reading for the temporary-folder integration and calibration runs. Other SMART fields come from the original telemetry provider. The disposable VHD tests use their own fixtures. Ordinary local runs and the released executable do not use this CI override.

Run `python -X utf8 tools/calibration_scan.py --thermal-test` to exercise the read-only worker with a temporary file and simulated readings. The test checks that the worker pauses at 70 °C, stays paused at 61 °C and resumes at 60 °C before scanning the file. It does not validate physical sensor accuracy.
