# Building and testing v14.0 Preview

Use Windows 10/11 x64, Python 3.13 x64 and WebView2. Run `build.bat` from the repository root in a clean virtual environment. It checks the generated script, runs both Python suites, builds a portable executable and generates inventory and checksum files. The local preview is unsigned.

## Source layout

Run `python -m app` from the repository root. Both this command and the EXE start at [app/__main__.py](../app/__main__.py). The entry point dispatches normal launches, hidden probes and the update worker through [app/main.py](../app/main.py). In development, settings use the same directory as the standalone script. In a packaged build they continue to use the executable directory subject to the existing fallback rules.

Edit the modules under `app/`. The `core` package handles scanning, telemetry, queues and job orchestration. The `methods` package contains V1 replacement, V2 routing, V3 moves and V4 gates. Diagnostics, analytics, backup, updater and UI each have their own package. Import shared types and state directly from their defining modules. A few function-local imports defer circular dependencies. Keep package initializers free of startup work.

PyInstaller embeds the output of [the UI builder](../tools/ui_bundle.py) in a private module during packaging. The development entry point renders the same document from the UI sources. No loose HTML files are needed beside the EXE.

The optional standalone export still combines modules in dependency order. Register new units in `UNITS` in [assemble.py](../tools/assemble.py). Use explicit `from app.package.module import name` imports without aliases. The exporter removes those imports, so keep top-level names unique and ensure definitions used during import precede their callers.

## Checking the package

Run `python tools/check_package.py` to import each unit in a fresh process. To inspect and start a trusted local build, run `python tools/check_package.py dist/SSDGentleRefresh_v14.0.exe` in a desktop session. This checks embedded modules and HTML, then launches a temporary copy in hidden update-probe mode. It expects the version acknowledgement and a clean exit.

Run `python tools/regression.py --modules` for the package and `python tools/regression.py` for the standalone export. The modular test fixture forwards legacy test patches to all import sites. Only tests use the fixture. Add new tests directly against the relevant modules where possible.

## Updating the standalone export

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

Install Playwright in the development environment with Edge available to run tools/screens13.py. It uses synthetic browser data and saves guide images under docs/v13. For the offline upgrade probe, run python tools/upgrade13.py followed by the directory containing the pinned original v13.0 source and EXE. The candidate must already be built.

The GitHub workflow builds a candidate artifact under read-only permissions. The VHD job is optional on manual runs. Publishing requires a separate release step. See [signing policy](../CODE_SIGNING.md) and [dependency review](THIRD_PARTY.md).

## Hosted Windows temperature checks

GitHub Actions uses a simulated 37 °C reading for the temporary-folder integration and calibration runs. Other SMART fields come from the original telemetry provider. The disposable VHD tests use their own fixtures. Ordinary local runs and the released executable do not use this CI override.

Run `python -X utf8 tools/calibration_scan.py --thermal-test` to exercise the read-only worker with a temporary file and simulated readings. The test checks that the worker pauses at 70 °C, stays paused at 61 °C and resumes at 60 °C before scanning the file. It does not validate physical sensor accuracy.

## Backend and safety rules

[RefreshBackendAPI](../app/core/backend.py) owns the shared state and combines the API classes. Add each new WebView method to one component only. The regression suite checks that the components have no conflicting names.

| Responsibility | Module |
|---|---|
| Settings, profiles and saved layout | core/preferences.py |
| Scheduling and estimates | core/scheduler.py |
| Recovery journal and verified copies | backup/recovery.py |
| Progress, graphs and logging | core/progress.py |
| Shutdown, pause and stop | core/lifecycle.py |
| Tray, clipboard and folder actions | ui/desktop.py |
| Threshold probes and drive information | diagnostics/drives.py |
| History, comparison and export | analytics/files.py |
| Windows checks and restore point decisions | backup/protection.py |
| Manual TRIM and its worker | core/trim.py |

[Refresh policy](../app/core/policy.py) normalizes job-local settings, binds exclusions to a volume, validates queue identity and checks protected names. A method selected in the interface can differ from the effective operation. V4 uses Move and retains its own protection policy. Check the opened handle again before writing, even if a path passed earlier checks.

[SMART guards](../app/core/safety.py) distinguish mandatory telemetry from optional monitoring. Wear restrictions apply to writes even when monitoring is optional. [V4](../app/methods/v4_system.py) handles persistent incidents. The worker retains timing, cooldown, cancellation and I/O responsibilities.
