# Building and testing v15.0.3

Use Windows 10/11 x64, Python 3.13 x64 and WebView2. Run `build.bat` from the repository root in a clean virtual environment. It checks the generated script, runs both Python suites, builds a portable executable and generates inventory and checksum files. The release is unsigned.

## Source layout

Run `python -m app` from the repository root. Both this command and the EXE start at [app/__main__.py](../app/__main__.py). The entry point dispatches normal launches, hidden probes and the update worker through [app/main.py](../app/main.py). In development, settings use the same directory as the standalone script. In a packaged build they continue to use the executable directory subject to the existing fallback rules.

Edit the modules under `app/`. The `core` package handles scanning, telemetry, queues and job orchestration. The `methods` package contains V1 replacement, V2 routing, V3 moves and V4 gates. Diagnostics, analytics, backup, updater and UI each have their own package. Import shared types and state directly from their defining modules. A few function-local imports defer circular dependencies. Keep package initializers free of startup work.

PyInstaller embeds the output of [the UI builder](../tools/ui_bundle.py) in a private module during packaging. The development entry point renders the same document from the UI sources. No loose HTML files are needed beside the EXE.

The optional standalone export still combines modules in dependency order. Register new units in `UNITS` in [assemble.py](../tools/assemble.py). Use explicit `from app.package.module import name` imports without aliases. The exporter removes those imports, so keep top-level names unique and ensure definitions used during import precede their callers.

## Checking the package

Run `python tools/check_package.py` to import each unit in a fresh process. To inspect and start a trusted local build, run `python tools/check_package.py dist/SSDGentleRefresh_v15.0.3.exe` in a desktop session. This checks embedded modules and HTML, then launches a temporary copy in hidden update-probe mode. It expects the version acknowledgement and a clean exit.

Run `python tools/regression.py --modules` for the package and `python tools/regression.py` for the standalone export. The modular test fixture forwards legacy test patches to all import sites. Only tests use the fixture. Add new tests directly against the relevant modules where possible.

## Windows CI and dependency maintenance

The [Windows workflow](../.github/workflows/build-windows.yml) runs on pull requests, pushes to main and release branches, version tags and manual dispatch. A new commit cancels an older run of the same PR. Other PRs and individual push, tag and manual runs have separate groups.

[Dependabot](../.github/dependabot.yml) checks GitHub Actions and pip requirements on Mondays. Review proposed changes and the Windows test results before merging. Check that the full action commit matches its upstream release and update the version comment alongside any manual pin change. For Python changes, review the packaged dependencies, notices and SBOM. This workflow does not auto-merge changes or publish releases.

### Before packaging

Run `python tools/release_checks.py` from the repository root with the application dependencies installed. The check reads `VERSION` in `app/core/windows.py` and validates current version labels, both languages, the updater, build settings and Windows version resource. A tag build must match `v<VERSION>`. Keep the guides and test report links current. Historical notes and demo filenames retain their original versions.

The export, inventory and workflow use this version for filenames. Run `python tools/assemble.py --check` to verify the standalone script. When changing the application version, update the current labels and build metadata as well as the version-dependent test fixtures.

### Before artifact upload

After PyInstaller and `python tools/inventory.py`, use a trusted build in a Windows desktop session.

```powershell
python tools/release_checks.py --verify-dist dist
python tools/test_release_checks.py
```

The check compares the executable with its named checksum and CycloneDX application entry, reads the Windows version fields, checks embedded modules and UI, then starts a temporary copy in hidden probe mode. On elevated Windows hosts, the probe runs under a restricted normal-user token because the updater rejects elevated launches. The child checks that it is not an administrator before starting the packaged copy. CI repeats digest checks after the probe. The tests exercise valid and inconsistent inputs without starting altered files. A failed check stops the normal artifact upload. Matching hashes do not authenticate the publisher. Authenticode validation remains conditional on the configured signing certificate.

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

## Refresh worker

[WorkerAPI](../app/core/worker.py) keeps the existing private entry point. Each call creates one RefreshRun. Its components live under [app/worker](../app/worker). The WebView bridge never inherits these components.

| Module | Responsibility |
|---|---|
| startup.py | Initialize job settings and counters, check the volume, start the session and open files |
| items.py | Enumerate files, handle pending verification and schedule locked-file retries |
| queue.py | Revalidate a queued candidate before writing |
| scan.py | Measure a file, retest slow regions and collect scan candidates |
| apply.py | Check the write budget, choose the write path and account for attempts |
| move.py | Validate handles, coordinate NTFS moves and verify pending operations |
| thermal.py | Check telemetry and manage cooling pauses |
| progress.py | Publish progress, graph IDs and status messages |
| journal.py | Record CSV and JSONL results |
| completion.py | Summarize the run, finalize history and queues, check whether Auto-TRIM can start |

Each pass creates a WorkerFile with its own identity, cluster ranges and accounting flags. A retry retains the original item and queue index. It repeats validation with a fresh WorkerFile. Job-level counters, disk state and journal handles belong to RefreshRun.

Only a true result from from_scan or from_queue can request the write stage. The dispatcher checks apply_mode again. A true result from apply_file ends the pass at the write limit. Safety stops and cancellation leave the aligned buffer context before finalization. The outer worker guard remains responsible for emergency cleanup.

### Integration checks

Run these from the project root on Windows with the application dependencies installed. The probe creates test files in a temporary directory, performs V1 and V2 data replacements and compares content, metadata, maps and reports. The thermal check uses a real test file and simulated temperatures.

```powershell
python tools/probe.py
python tools/probe.py --modules
python tools/calibration_scan.py --modules --thermal-test
```

The V2 data test exercises replacement. Physical cluster moves and live system refresh require separate validation.

## Method dispatch

[dispatch.py](../app/methods/dispatch.py) receives the internal settings after JobAPI normalization. Scan and queue processing ask the same strategy which engine to use. The dispatcher rejects an unknown method and refuses a protected job configured for replacement.

| UI | Internal settings | Execution |
|---|---|---|
| V1 | replace | [V1](../app/methods/v1_replace.py) copies and verifies the file. The finally block charges bytes even after partial failure. |
| V2 | hybrid | [V2](../app/methods/v2_hybrid.py) routes hardlinks and protected locations to Move. Eligible data uses V1 with optional fallback for specific file errors and insufficient space. |
| V3 | move | [V3](../app/methods/v3_move.py) uses the guarded NTFS path. Selective mode also uses this path with strict checks. |
| V4 | move with the safe flag | [V4](../app/methods/v4_system.py) requires a protected queue and checks safeguards again before Move. Full mode compares the analysis hash. Older selective-by-speed scans may require a retest. |

[NTFS primitives](../app/core/ntfs.py) are shared with scanning and recovery. The [Move worker](../app/worker/move.py) checks file identity, locks, cluster mapping and verification. The [write stage](../app/worker/apply.py) handles common admission checks and reporting. Reporting runs outside the V2 fallback handler to avoid another write after a successful replacement.

## Disposable NTFS testing

On Windows, run `./tools/ntfs.ps1 -Both` in an elevated PowerShell session with at least 3 GiB free on C. The default tests the standalone script. Use `-Modules` for the package alone. Each run creates a new file-backed VHDX, validates its identity before formatting, runs the test program and detaches and removes the image. Logs remain in a unique ignored directory under `tools/run-*`. Review them for local paths before sharing. Only use this tool with reviewed local sources.

For a custom preview output directory, run `python tools/inventory.py --dist dist/preview14-phase8` immediately after building with the matching PyInstaller analysis. Compare the inventory hash with the executable and the sidecar.
