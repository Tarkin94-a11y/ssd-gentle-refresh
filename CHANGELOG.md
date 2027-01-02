# Changelog

## v16.2.4 · Scan safeguards and Wizard fixes

- ISO and selective scans now check pause, stop and enabled temperature and SMART safeguards before each slow-block reread, including repeated attempts. Retest progress updates as blocks finish. Sensor polling retains its regular interval.
- In the Wizard, alerts and confirmation prompts appear above SSD Lab. Cancelling the prompt returns to the open panel.
- The drive picker ignores missing or blank drive identifiers at startup and when refreshing the list. An empty identifier can no longer match every target.

## v16.2.3 · SSD Lab in Pro

- Open SSD Lab next to Settings. All 13 tools are available from the same panel, starting with History and SMART.
- Calibration, limits and exclusions remain in Settings. The Wizard opens calibration directly and restores the previous Pro panel on return.
- Updated both guides, the ISO walkthrough and all 18 screenshots with simulated data. Scan thresholds, ISO detection and V1–V4 are unchanged.

![SSD Lab in Pro with simulated history](assets/screenshots/v16.2.3/en/lab.png)

[English guide](docs/GUIDE_16_EN.md) · [Czech guide](docs/GUIDE_16_CS.md) · [Test scope](docs/TESTS_16_2_3.md)

## v16.2.2 · Clearer Refresh confirmation

- Direct and queued Refresh confirmations show the localized method name instead of an internal identifier such as `move`.
- Removed the duplicate `SSD Lab · move` line. The dialog still lists active selective and adaptive options and shows the write and time estimates when using a scan queue.
- No changes to the ISO scan introduced in v16.2.1, the V1–V4 methods or the write safeguards.

[English guide](docs/GUIDE_16_EN.md) · [Czech guide](docs/GUIDE_16_CS.md) · [Test scope](docs/TESTS_16_2_2.md)

## v16.2.1 · Local slow reads in large ISO images

- Regular Scan checks ISO files of at least 1 GiB for slow stretches even when AVG and P5 both pass. A stretch must stay below the P5 speed threshold on reread for at least 128 MiB and two consecutive full blocks. Average-only mode opts out.
- The queue shows **ISO** for this additional trigger. Scan logs the confirmed size. The game archive filter now includes .iso files.
- Review write costs before confirming. V1 rewrites the entire image. Selective NTFS Move uses confirmed ranges. Existing write limits and safety checks still apply.

[English guide](docs/GUIDE_16_EN.md) · [Czech guide](docs/GUIDE_16_CS.md) · [Test scope](docs/TESTS_16_2_1.md)

## v16.2 · Remove Quick Scan

- Removed the unused **Quick Scan** sampling feature across the Wizard, EZ mode, Overview quick links, SSD Lab tab, tray/status labels, `app/diagnostics/sample.py`, `quick_files()` (`app/diagnostics/api.py`), active translations/help/guides, `README*`, `SECURITY.md`, `tools/calibration_scan.py`, and tests.
- Re-indexed the SSD Lab `Benchmark` tab from `14` to `13` (`reports.js`, `navigation.js`, `wizard.js`, `tests/test_ui_100.js`).
- Preserved the queue-selection validation check as `test_invalid_queue_selection` in `tests/test_revision131.py`.

[English guide](docs/GUIDE_16_EN.md) · [Czech guide](docs/GUIDE_16_CS.md) · [Test scope](docs/TESTS_16_2.md)

## v16.1 · SVG disk design catalog

- Added `app/ui/js/disk_catalog.js` with 30 regex rules matching popular SSD series (Crucial, Samsung, WD/SanDisk, Kingston, Lexar, Seagate, Corsair, Sabrent, SK hynix/Solidigm, Kioxia, ADATA/XPG, TeamGroup, MSI, Gigabyte) to 6 original vector silhouettes (`m2-heatsink`, `m2-label`, `m2-bare`, `sata`, `usb`, `hdd`) — 100 % offline with no third-party photos or logos.
- Added automatic generic fallbacks for unknown models based on `media_type` (`HDD`), `bus_type` (`USB`, `NVMe`, `SATA`), and `pcie_cur_gen` (`Gen5`, `Gen4`, `Gen3`).
- Updated `mkDisk()` in `app/ui/js/drives.js` and expanded the WebView2 UI checks in `tests/test_ui_100.js`.

[English guide](docs/GUIDE_16_EN.md) · [Czech guide](docs/GUIDE_16_CS.md) · [Test scope](docs/TESTS_16_1.md)

## v16.0.1 · WebView2 profile ACL and header cleanup

- Create WebView2 profile directories on Windows with an explicit protected DACL (`SYSTEM`, `Administrators`, and the process `TokenUser` SID) instead of `mkdtemp(mode=0o700)`, preventing filtered user-token access failures under elevated launches.
- Pre-create the `EBWebView` subdirectory (appended by EdgeChrome) and verify write/read/delete access inside `EBWebView`.
- Remove the duplicate `SSD Lab` button and redundant user/admin pill badge from the top toolbar in Silica (`SSD Lab` remains tab 8 in navigation; privilege status stays in the window title bar `[Správce]` / `[Standardní uživatel]` or `[Administrator]` / `[Standard user]`). `labLabel()` now sets its mode tooltip and accent color on that navigation tab.
- Added unit tests covering nested `EBWebView` access denial and removal of the duplicate header controls.

[English guide](docs/GUIDE_16_EN.md) · [Czech guide](docs/GUIDE_16_CS.md) · [Test scope](docs/TESTS_16_0_1.md)

## v16.0 · Silica

- Wizard and Pro share a single light interface. A saved dark preference from an older release no longer switches the theme at startup.
- The overview groups shortcuts and shows the drive model, capacity and available health and temperature readings alongside a bus illustration. Use the actual model and drive letter to confirm the target.
- Updated chart colors, spacing and compact layouts. The previous navigation, scan thresholds, refresh methods and confirmation steps are unchanged.
- Updated the portable script, Windows executable metadata, update tests and illustrated guides. Screenshots use simulated data.

[English guide](docs/GUIDE_16_EN.md) · [Czech guide](docs/GUIDE_16_CS.md) · [Test scope](docs/TESTS_16_0.md)

![Silica overview](assets/screenshots/v16.0/en/overview.png)

## v15.0.5 · WebView2 startup recovery

- Validate a unique local WebView2 profile for each launch and retry once in a temporary directory if startup fails. Report the failing paths and error codes in Czech or English.
- Remove the seasonal toolbar button, lights, fireworks and related settings. Light and dark themes remain available.

- [Test results and limits](docs/TESTS_15_0_5.md) · [English guide](docs/GUIDE_15_EN.md) · [Český návod](docs/GUIDE_15_CS.md)

## v15.0.4

- Choose a minimum file size in Wizard → Target. Automatic keeps 4 MiB on Windows volumes and 8 MiB elsewhere. Choose all non-empty files, 1, 16, 64 MiB or a custom whole number. A change invalidates the previous Wizard selection. Refresh uses the confirmed scan queue with all safeguards and the write cap intact.
- [First scan guide](docs/GUIDE_15_EN.md) · [Český návod](docs/GUIDE_15_CS.md)

- Bundle SQLite 3.55.0 and OpenSSL 3.5.10 in the Windows x64 EXE, verify native file hashes and record build inputs in BUILD-INFO.json.
- Report Python.NET startup errors accurately and avoid blocking hidden update checks with a dialog.

- Stop NTFS Move on a mapping or digest mismatch before attempting CSV or UI reporting. If the incident cannot be saved, block further refresh and TRIM in the current process.
- Reject non-boolean job switches before selecting a write mode. In particular, the string `"false"` cannot enable a write.
- Scope backup and volume privileges to workers, restrict the environment of Windows maintenance commands and limit WebView2 navigation to the application document.
- [Test scope and outstanding checks](docs/TESTS_15_0_4.md). These changes do not resolve or explain the antivirus detections for v15.0.3.

All notable changes to **SSD Gentle Refresh**. For the full historical technical specification, see [`docs/TECHNICAL_SPEC_EN.txt`](docs/TECHNICAL_SPEC_EN.txt) or [`docs/TECHNICAL_SPEC_CS.txt`](docs/TECHNICAL_SPEC_CS.txt).

## v15.0.3 · Community and verification fixes

- Open Discussions, FAQ, feature requests, the SSD poll or the bug tracker from the toolbar. Wizard and Pro offer a local Markdown preview for scan and refresh results. Copying and posting are separate user actions.
- Game protection blocks refresh when the process list contains no usable executable paths.
- A matching deferred SHA-256 check clears pending verification even when throughput stays below the target. Slow files remain eligible. A different digest, identity or recorded disk cannot clear the pending entry.
- Scheduled SHA mismatches suppress conflicting successful maps. Reports tolerate incomplete allocation records and omit overflowing gain percentages.
- Survey views and resume skip malformed measurement arrays. Updated both guides, screenshots and [regression notes](docs/TESTS_15_0_3.md).

## v15.0.2 · Integrity, updater, telemetry and diagnostics fixes

### Integrity holds and sparse extents ([#8](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues/8), [PR #12](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/pull/12))

- `load_done_log()` preserves `sha_mismatch` holds against later non-mismatch records and only clears them on `sha_verified=True`.
- `recheck_maps12()` guards SQL JSON extraction and keeps integrity holds (`done == -2`) sticky against later speed checks.
- `region_details()` skips sparse holes and invalid extents (`lcn < 0`, `vcn < 0`, `length <= 0`).

### Updater rollback, MOTW and Windows checks ([#10](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues/10), [PR #13](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/pull/13))

- `--sgr-restart` now runs in a managed job object: unconfirmed/hung restarts are terminated so rollback can replace the EXE; confirmed restarts detach (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` cleared) before exiting.
- Pre-swap updater failures remove `Next.exe` and record `failed.json` (`pre_swap: true`) for startup pruning after validating CLI SHA-256 format.
- `update_directory()` requires `FILE_NAMED_STREAMS` (`0x00040000`) and reports plain `OSError` instead of a misleading Protection History message when `:Zone.Identifier` is unsupported.
- `sfc113()` recognizes Czech `narušení/porušení integrity/celistvosti`; `run113()` decodes `sfc.exe`/`reagentc.exe` streams independently; `info113()` preserves `$null` on missing or failed queries.

### Telemetry and game guard ([#11](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues/11), [PR #14](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/pull/14))

- `_query_nvme_smart_log02()` stops early only when both `temp_c` and `pct_used` are populated.
- `_query_ioctl_props()` preserves an already-read non-empty serial number on subsequent handle retries.
- `game_guard()` checks `$($_.ProcessName)|$($_.Path)` to catch elevated launchers and normalizes target paths before locating `steamapps\{downloading,temp}`.

### Analytics, diagnostics and documentation ([#9](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues/9), [PR #15](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/pull/15))

- Read-only `wide_worker()` labels offline/cloud directories as `cloud_dir`, preserves prior graph/map state on setup errors, stops wiping `api._diag_files`, and synchronizes `_csv_row_count` under `_lock`.
- Hardened `review_result()`, `comparison12()`, `lab_trend()`, `get_history()`, `budget_plan()`, `_method_row1323()`, `matched_methods()`, `retention_summary()`, `method_stats()`, `explain_run()`, `effectiveness12()`, `age_summary()`, `wizard_summary()`, `survey_history()`, `survey_view()`, `plan_budget()`, `diag_worker()`, `XLoad.sample(force=True)`, and `x_report_html()`.
- Updated `SECURITY.md` to reflect `v15.0.2` and `pip install -r requirements.txt`.

### Download and verification

For Windows 10/11 x64, download `SSDGentleRefresh_v15.0.2.exe` and compare its SHA-256 with the accompanying `.sha256` file. This build is unsigned (`SIGNERS12 = frozenset()`), and in-app installation remains disabled. Keep Windows protections enabled and back up important files before refresh.

[English guide](docs/GUIDE_15_EN.md) · [Czech guide](docs/GUIDE_15_CS.md) · [Test report](docs/TESTS_15_0_2.md)

## v15.0.1 · NTFS recovery, benchmark selection and Pro fixes

### Refresh and recovery

- If the final identity check fails after NTFS Move, processing stops. If the journal write also fails, the file stays in the queue. Check the file and log before retrying because the move may already have taken place.
- Recovery can close an unverified identity entry when there was no original SHA-256 digest. This requires confirmation and leaves the file marked unverified. Pending digest checks and integrity mismatches remain protected.
- V1 checks the NTFS link count again before replacement. V2 records write-budget skips in CSV. Selective moves reject missing speed measurements.

### Benchmark and queue

- The table previews up to 100 matches. Selection now includes every matching queued file, including those beyond the preview. Incomplete indexes, stale maps and target mismatches block selection.
- Scan maps and queues share a run ID. Benchmark and Latency/LBA validate volume identity and partition geometry. Refresh invalidates old file positions. A failed save keeps the panel open.

### Pro and Wizard

- Returning from the Wizard restores the previous panel. Reset redraws the current settings. Job controls remain accessible across panels.
- Improved light-theme contrast, narrow-window layout, keyboard focus, high-DPI charts and Czech and English labels. The benchmark stops polling when you leave it.
- Manual checks include long-term measurements that are due. Future checks keep their scheduled dates.

### Download and verification

For Windows 10/11 x64, download `SSDGentleRefresh_v15.0.1.exe` and compare its SHA-256 with the accompanying checksum. The executable is unsigned. In-app installation remains disabled until a trusted publisher fingerprint is configured. Keep Windows protections enabled and back up important files before refresh.

The same 654 regression tests passed on the modular application and the standalone script. All 526 WebView2 checks passed. Fault tests used simulated moves and device maps.

[English guide](docs/GUIDE_15_EN.md) · [Czech guide](docs/GUIDE_15_CS.md) · [Test report](docs/TESTS_15_0_1.md)

## v15.0 · Eight panels for Pro

Start with **Overview**, scan a folder and review its slow files in **Refresh**. The drive selector stays in view across Overview, Benchmark, Scan, Refresh, Heatmap, Games, History and Settings. New installations open in Pro. Saved mode preferences and the Wizard remain available.

- **Benchmark** highlights the slowest regions. Save a reference in the current session to compare compatible runs. Select a region to inspect overlapping files from a matching NTFS scan.
- **Queue selection** can narrow the existing queue to matching files after confirmation. The app checks that the target matches the queue before applying it. Selecting a region never starts a write.
- **Navigation** brings SSD Lab tools into the relevant panels and keeps a shortcut back to the running task.

The benchmark reads the physical disk, including other partitions. File matches depend on available scan coverage. A slow sample alone does not establish data degradation. Back up important files before refresh.

**Windows 10/11 x64** · Download `SSDGentleRefresh_v15.0.exe` and compare its SHA-256 with the accompanying checksum. This build is unsigned. In-app installation remains disabled without a trusted publisher fingerprint. Keep Windows protections enabled.

[English guide](docs/GUIDE_15_EN.md) · [Czech guide](docs/GUIDE_15_CS.md) · [Checks](docs/TESTS_15_0.md)

![Benchmark with simulated data](assets/screenshots/v15.0/en/benchmark.png)

## v14.0 · Stable release

Promotes the modular v14.0 architecture (Phases 1–8 below plus v13.2.6 Windows volume safeguards) to a stable release with final audit fixes:

- **Worker & reporting safety:** initializes per-file size counters before selective-range retests; retires completed Move entries before DB/JSONL/graph/CSV/UI reporting; settles pre-IO `MOVING` journal entries cleanly; keeps `MoveBudgetExceeded` enforcement for non-resumed allocations while cleanly skipping resumed partial moves over budget; wraps post-run checks and resource closing independently so cleanup always completes.
- **Policy & NTFS guards:** checks every hardlink name via `FindFirstFileNameW`/`FindNextFileNameW` against protected locations; rejects empty volume GUIDs; strips mounted `real_root` prefixes before relative protected-path checks; keeps the initial 256-cluster / 8-contiguous-cluster guard across retry halving.
- **Tray, lifecycle & diagnostics:** makes tray pause/resume non-blocking when the API lock is busy; guards pause/resume against closing/stopping; rolls back tray state cleanly if hiding fails; disposes the tray icon on exit; filters malformed scheduled `due.data` rows in SQL; handles per-entry `OSError` in `lab_find`; normalizes bare drive letters (`C:`) in `probe_drive_threshold`; forces `thermal_guard=True` for selective runs.
- **Unsigned build:** Authenticode enrollment remains open (`SIGNERS12 = frozenset()`); in-app installation remains disabled. [Verification results](docs/TESTS_14_0.md).

## v14.0 Preview · Phase 8 · Integration audit (local build)

- Fixed an automatic retry after a successful replacement when reporting raised a sharing or lock error. The application records the error without repeating the write.
- Kept V2 fallback limited to eligible copy failures. A failed volume check cannot trigger Move.
- Added separate NTFS integration runs for the package and standalone export, plus a check for missing Python imports. [Test results and limits](docs/BASELINE_14.md#phase-8---integration-audit)

## v14.0 Preview · Phase 7 · Refresh methods (local build)

The worker selects a method once per job. Each method now owns its write decisions. V2 checks the remaining budget after a failed copy and includes NTFS cluster rounding. V3 and V4 have no replacement path. Inconsistent protected requests stop before file processing. [Method guide](docs/BUILD_12.md#method-dispatch)

## v14.0 Preview · Phase 6 · Refresh worker (local build)

Scan, queue validation, writing and completion now run as separate stages. Each job owns its counters and each file gets fresh state, including retries. A second check stops a read-only scan if a stage unexpectedly requests a write. The public WebView API and the V1–V4 selection remain unchanged. [Worker guide](docs/BUILD_12.md#refresh-worker) · [Test results](docs/BASELINE_14.md#phase-6---refresh-worker)

## v14.0 Preview · Phase 5 · Shared refresh safeguards (local build)

The four methods share one policy for protected paths, method settings and queue identity. The worker checks SMART through the same gate at startup, after Windows checks, during periodic polling and while cooling. A critical SMART reading after a Windows check now reaches the V4 alarm handler immediately. Missing readings alone do not set a persistent hardware alarm. [Verification results](docs/BASELINE_14.md)

## v14.0 Preview · Phase 4 · Backend split (local build)

The WebView bridge now delegates settings, scheduling, recovery, progress, lifecycle controls, desktop actions, drive diagnostics, report files, Windows protection and TRIM to separate components. Existing UI calls still use the same backend instance and locks.

## v14.0 Preview · Phase 3 · Python modules (local build)

The EXE now runs the same Python package as `python -m app`. The standalone Python download remains a separate build output. Both variants run the same regression suite. The Windows build checks each module in isolation. [Build guide](docs/BUILD_12.md) · [Local test results](docs/BASELINE_14.md)

## v14.0 Preview · Phase 2 · UI source split (local build)

The layout, styles, JavaScript, translations and help pages now live in separate files. The portable EXE still contains the entire interface. [Developer guide](docs/UI_14.md)

## v14.0 Preview · Windows notification area (local build)

Use the down arrow beside the theme button to hide the window during a task. The [tray menu](docs/TRAY_14.md) shows progress, provides pause and resume for Scan and Refresh, and allows exit when idle. Standard minimize and close are unchanged.

## v13.2.6 · Windows volume safeguards (local build)

- V1 keeps regular data eligible on the running Windows volume. It excludes Windows, Program Files, ProgramData, user AppData, Config.Msi, PerfLogs, MSOCache and WindowsApps. This includes games installed under Program Files. Choose V4 and repeat Scan for protected folders. Switching from the Windows confirmation dialog cancels the pending write.
- V2 uses NTFS Move for these folders and hard links. It cannot bypass sharing locks. Recovery requires V4. The system volume's Boot, EFI and known boot files are excluded in every method.
- The backend checks the target, scan and queue entries, and the volume GUID and normalized path of opened files. V1 repeats the check before each replacement attempt. Registry and Windows Update exclusions are mandatory on the Windows volume. The other exclusion groups default to on there.
- With **Prefer contiguous moves**, an initial request of at least 256 clusters is deferred if fewer than eight contiguous clusters are available. This check does not interrupt partial moves or guarantee a particular fragment count.

[Local test scope](docs/TESTS_13_2_6.md)

## v13.2.5 · Retention history validation

When calculating how long a refresh helped, the app skips and counts records whose timestamps produce an overflowing interval. Valid measurements still contribute to the median. The original database records are unchanged.

This affects extreme timestamps in malformed or synthetic data. Normal timestamps, scans and refresh methods V1–V4 are unchanged. Windows file properties now show version 13.2.5.

## v13.2.4 · History validation and drive aliases

**Audit of v13.2.3** · Four findings fixed. Authenticode enrollment remains open. Both P2 findings were reproduced on v13.2.3 and checked against v13.2.4 with the same inputs.

### P2 · Data integrity and verification

1. **Non-finite history values.** One invalid record could propagate `NaN` into method costs or infinity into retention summaries. The history parser now rejects `NaN`, `Infinity`, `-Infinity` and overflowing exponents such as `1e999`, including nested values. Method statistics also check numeric SQLite columns. The summaries skip invalid rows, count each affected row once and leave stored data intact. In the two-row reproduction, the invalid count went from 0 to 2. A mixed-data test confirms valid measurements still appear.
2. **Missing file on a SUBST alias.** An empty `final_path` could exclude an unresolved JSONL incident even when the alias referred to the target volume. The check now considers the volume GUID and, when needed, resolves the drive root. It retains same-volume incidents for verification before APPLY. Tests cover a missing path, a failed lookup and an existing mount on a different volume. The alias mapping was simulated.

### P3 · Interface, diagnostics and signing

3. **History archiving.** The Czech and English history button, dialog title, confirmation button and error message now describe archiving. The JSONL file moves to a backup in the same folder. SQLite history stays intact. WebView2 checks the labels in both languages.
4. **Authenticode — open.** The EXE remains unsigned. In-app installation stays blocked until a trusted publisher fingerprint is configured. Downloads and SHA-256 checks remain available. Enabling installation requires a signed build and an approved SHA-256 fingerprint of the DER certificate.
5. **PowerShell diagnostics.** Failed commands now separate standard output and error text with a newline. PowerShell decodes the streams independently so a UTF-8 message and a Czech OEM 852 error remain legible. Tests also cover UTF-16 and UTF-8 with a byte order mark.

### Verification

**581 regression tests and 454 WebView2 checks passed**, including seven new regression tests and two new language checks. The EXE opened in diagnostic mode and preserved a test record from a v13.2.3 database. No live drive refresh or TRIM was performed.

[Regression cases](tests/test_hotfix1324.py) · [UI checks](tests/test_ui_100.js) · [Test record and hashes](docs/TESTS_13_2_4.md) · [Signing policy](CODE_SIGNING.md) · [Czech changelog](docs/RELEASES_CS.md)

## v13.2.3 · APPLY queue and history

- Queue comparisons normalize Windows path prefixes, separators and case. Legacy records without volume IDs on other letters are logged separately unless the same volume is identified.
- An ordinary pending check on an unchecked file is deferred. SHA-256 mismatches and NTFS mapping errors still block queued writes on the affected volume.
- Failed edits restore queue state. Negative sizes and timestamps are rejected. Summaries skip damaged records and count them. Invalid journal data still stops writes.
- Profile errors are reported. The limit is 100 profiles. Confirming history removal archives the JSONL file in its original folder.
- Includes recovery path, volume GUID, ATA, SUBST, pause timing, calibration and UI fixes.

This EXE is unsigned. Without a trusted certificate fingerprint, in-app update installation is blocked, including installation on exit. Downloads still use SHA-256 checks.

## v13.2.2 · Verification and worker safeguards

- The effectiveness panel handles SHA-256 mismatches. Repeated verification of an identical incident no longer appends duplicate rows.
- ATA wear uncertainty survives retry deferral without a serial number. Unresolved legacy verification records outside the queue block queued writes.
- TRIM rechecks volume identity. Recovery checks free space, directory handles and long filenames. A requested Windows RE check must pass before writes.
- Includes fixes for worker cleanup, SQLite errors, update staging, diagnostic sampling, light theme contrast, progress, preferences and the component inventory.

This local build is unsigned. Authenticode publisher verification remains disabled.

## v13.2.1 · V4 scan and journal recovery safeguards

[Illustrated guide](docs/GUIDE_13_2_1_EN.md) · [Czech guide](docs/GUIDE_13_2_1_CS.md) · [Czech release notes](docs/RELEASES_CS.md) · [Tests](docs/TESTS_13_2_1.md)

- **V4 and V4 Full.** A file that changes during measurement or stays locked after retry prevents the protected scan from publishing an incomplete queue or clearing a SMART hold. A successful retry is allowed. A missing or malformed legacy temperature cannot clear a hold. Integrity incidents remain separate.
- **Concurrency.** Calibration blocks scheduled starts, verification, recovery and history deletion. Wizard checks and SSD Lab recovery reserve the physical disk and recheck the volume.
- **SSD Lab.** Recovery reads the locked handle. Verified copies must match the recorded size and SHA-256. Incomplete metadata requires a separate fragment export confirmation. Diagnostics only blocks both writes. Ambiguous replacement and move records remain available for review.
- **V1–V4.** Long SHA reads now participate in thermal checks during refresh. NTFS Move retries check identity and retain both mismatches. V1 retries specific access failures during recovery and reports uncertain backups. History separates volumes and includes small files pending verification.
- **Windows and updates.** Closing the restore point dialog releases profile and Lab prompts. A vetoed exit cancels pending installation. Changes cover PowerShell environment, bounded process cleanup, EXE location checks and temporary files.
- **History and UI.** Repair missing indexes and WAL mode, handle damaged records, distinguish SHA failures, improve chart errors, counters, light theme dialogs, localization and keyboard navigation.
- **Drives and games.** Validate NVMe replies, improve telemetry cache identity, display locked removable volumes, retry extent queries, check launcher folders and inhibit sleep during extended reads.

548 Python tests and 450 WebView2 checks passed. The 13.2 to 13.2.1 upgrade used isolated copies. A read-only scan of 12 temporary files totaling 576 MiB finished without errors or SHA-256 changes. V4 locks, file changes and failures were simulated. No live system drive was refreshed.

The EXE is unsigned. The updater checks the downloaded file against its SHA-256 digest. Authenticode publisher verification is not active yet. Keep Windows protections enabled.

## v13.2 · Guided refresh with a write budget

[Illustrated guide](docs/GUIDE_13_2_EN.md) · [Český návod](docs/GUIDE_13_2_CS.md) · [Český přehled změn](docs/RELEASES_CS.md) · [Test report](docs/TESTS_13_2.md)

### One queue for all slow files

The wizard includes every slow file in the Scan queue, including unconfirmed slowdowns. Review the total before you confirm. Safety checks and exclusions still apply.

Set a write cap of 1–120 GiB (default 120). If the estimate exceeds it, the wizard blocks the entire queue. Raise the cap within this range, scan a smaller folder or select files manually in Pro.

![Scan findings with sample data](docs/v13_2/advice13-en.png)

The tree button switches the seasonal theme, blinking lights and fireworks together in both Wizard and Pro. Lights and fireworks sit side by side behind the controls without changing the header height. With reduced motion enabled, only the static decorations remain.

### What else changed

- **Target and history.** Open the last saved scan, export its report or reuse the target and game selection. A fresh wizard scan is required before writing.
- **Calibration.** Preview the threshold and see the original profile, sample count and reason for a fallback. At 60 °C or above, wait up to five minutes, retry, cancel or continue the scan with the previous threshold. The separate thermal guard remains at 70 °C.
- **Progress.** See current and peak temperature, measured bytes, skipped entries and an estimate of remaining time when enough information is available.
- **Pre-write checks.** Review the volume, SMART, temperature, free space, write holds and applicable NTFS, administrator and game launcher checks. Repeat the checks after resolving a conflict.
- **Results.** Compare verified before/after speeds and time saved. Inspect matched heatmaps, recheck eligible files and export HTML from the same screen.

### Fixes

- Changing the drive, folder or game selection invalidates old recommendations. Previously the wizard could display old measurements under a new path even though writing was blocked.
- A hot drive now gets a separate calibration message from a critical SMART alarm.
- The write estimate covers the entire queue. The 100-file preview does not limit the selection.
- The wizard no longer opens a duplicate results dialog. Launcher warnings, Windows checks and method details remain available on the results screen.

### Verification and installation

535 regression tests and 443 WebView2 checks passed. The wizard flow was exercised with simulated disks. A read-only scan of 576 MiB of temporary files preserved all SHA-256 hashes. The 13.1 → 13.2 upgrade passed on isolated copies. No live system volume was refreshed.

**Windows 10/11 x64.** Download the portable EXE and its SHA-256 file. The EXE is unsigned. Keep Windows protections enabled and back up important data before refreshing. The guides ZIP includes both languages and opens offline.

## v13.1 · Calibrated scan thresholds and a physical disk benchmark

[Český přehled oprav](docs/RELEASES_CS.md) · [English guide](docs/GUIDE_13_1_EN.md) · [Český návod](docs/GUIDE_13_1_CS.md) · [Test results](docs/TESTS_13_1.md)

### What's new

- **Wizard calibration.** Before a regular Scan, the wizard can sample existing files in your selection to set AVG and P5. The results show the sample count, median, P90 and thresholds used. When samples are insufficient or unstable, the wizard keeps the previous calibration or drive profile. Pro lets you review the proposal first.
- **Read-only benchmark.** Compare two runs on the same physical disk. Choose sampled or continuous reads, select blocks from 64 KiB to 16 MiB and export the graph as PNG. Requires administrator rights. The test can include other partitions on that disk and never adds files to the refresh queue.
- **New Year fireworks.** A separate header switch lets you combine the silent animation with the Christmas lights. Reduced motion is respected.

### 31 fixes and safeguards from three audit rounds

#### Refresh methods and file selection

- **V1 and V2** carry the file identity from measurement to replacement. A different file at the same path cannot inherit the original selection.
- **V1** retries a temporarily locked recovery copy. It keeps the backup if its contents, type, timestamp or link count cannot be verified.
- **V2** uses the type of failure to decide whether it can switch to NTFS Move. The wording of a Windows error no longer changes that decision.
- **NTFS Move** stops on a cluster mapping error and discards the unsafe resume position. A matching SHA-256 alone cannot clear a mapping failure.
- **V4** keeps the safety hold and withholds the new queue if access, sharing or locking errors persist after reading (Windows errors 5, 32 and 33).
- **Retests** preserve the original access mode. A failed second read during a protected scan no longer counts as proof of a temporary speed fluctuation.
- **Saved queues** reject malformed exclusion lists without reselecting every file. Each AVG comparison uses the threshold applied to that item.

#### Integrity checks and recovery

- **Pending verification** checks the volume, path, selection, file identity, cloud status and exclusions across V1–V4. Older entries without reliable identity are deferred.
- **Switching to V1** or selecting Ignore history no longer skips a pending Move check. A verified match avoids another rewrite. A mismatch stops the run.
- **SHA-256** records the first mismatch before retrying. Stopping, losing access or reading too few bytes on the retry cannot erase that finding.
- **Incident history** retains multiple affected files on one disk. A successful speed scan cannot clear an integrity incident. SSD Lab → Recovery shows the disk, reason, time and available path.
- **Manual recovery** checks the volume, parent folders, links and both copies. It refuses to overwrite a file that appeared at the destination during recovery.
- **TRIM** respects active safety holds for both manual runs and automatic cleanup after a refresh.

#### Disk identity, SMART and temperature

- **Disk locks** stop the operation if any required device cannot be identified or locked. Locks already acquired for other devices are released.
- **Before writing**, the app rechecks the volume GUID and physical device after locking. An unknown file system is no longer assumed to be NTFS.
- **Mounted volumes** retain their GUID paths. An ambiguous mount point can stop diagnostics instead of displaying the host drive’s temperature. Fixed detection of locked BitLocker volumes.
- **Removable drives** no longer request write access for the ATA fallback. On fixed disks with a temperature reading, repeated attempts to fill missing ATA data are spaced 120 seconds apart.
- **SMART** treats 0 °C as unknown. A zero error counter alone cannot establish drive health. An ambiguous zero in ATA attribute 231 blocks refresh without other endurance evidence.
- **Quick Scan and Scan all files** warn when temperature is unavailable. Reading can continue, but the temperature limit cannot be evaluated without a sensor reading.
- **Thermal settings** accept a decimal comma in Scan all files. V4 shows its enforced 70 °C limit. Returning to V1–V3 restores the previous custom value.

#### Windows checks and updates

- **Cancellation** stays available when the target changes during a Windows check. It now covers short commands, WinRE and restore point checks. Helpers have bounded shutdown waits.
- **Restore point prompts** remain visible until answered. Another confirmation can no longer replace the pending question.
- **Updater storage** rejects network paths, redirected files and extra hard links. Failed preparations clean up temporary files.
- **Update startup** isolates the hidden launch check. A timeout can trigger rollback without forcibly closing the interactive application. Temporary file locks get a limited retry window.
- **Closing the app** no longer leaves it stuck in shutdown mode if exit is cancelled. Failed update scheduling releases its reservation.

#### Scanning, settings and reports

- **Starting a job** releases the lock if saving settings, preparing a chart or starting the worker fails. You can retry without restarting the application.
- **Quick Scan** validates input types and checks folders outside the main lock. Resuming diagnostics rejects negative offsets.
- **Scan all files** now finishes with a filled progress bar. It describes completion of the pass. The separate byte count and skipped items show how much was actually read.
- **Pro profiles** retain the saved manual threshold and minimum file size when starting in the wizard. Reset clears manual overrides and the plan after saving successfully.
- **Light theme** fixes make V4 controls and confirmation dialogs readable. SSD Lab uses in-app confirmations. Fixed the English subtitle and outdated version labels in Help and HTML reports.
- **History and exports** avoid repeated database setup on reads and report invalid requests. CSV comparisons are limited to 64 MiB and 250,000 rows. Charts reject non-finite values.

**Verification.** 528 regression tests and 443 UI checks passed. Tests on a disposable NTFS volume covered V1–V4 with simulated SMART readings for V4. Upgrade and rollback passed on isolated copies. No live system volume was refreshed.

**Windows 10/11 x64.** The portable EXE is unsigned. Keep Windows protections enabled. Verify the SHA-256 checksum and back up important files before refreshing.

## v13.0.1 · Alternating Christmas lights

The Christmas lights alternate every 0.8 seconds. Use the tree in the header to toggle decorations. The lights stay steady when the browser reports a preference for reduced motion. Scanning, thresholds and refresh methods are unchanged.

## [v13.0 · Guided refresh in five steps](docs/GUIDE_13_EN.md)

The wizard replaces EZ. Compare recommended files with all slow files, review estimated writes and confirm your backup. Pro remains available. Toggle Christmas decorations with the tree in the header.

[![Guided refresh in five steps](docs/v13/wizard-en.png)](docs/GUIDE_13_EN.md)

[Test report](docs/TESTS_13.md)

## v12.0 · Measure the result of a refresh

- **Calibration.** Learn from completed scans with block, connection, dispersion, load, temperature and expiry checks. EZ can apply an eligible profile. Pro offers an explicit choice.
- **Heatmap.** Compare slow byte share, average speed, file P5 and minimum. Matched before, after and delta panels keep original positions even after a move. Select a later verification and export all three panels as PNG.
- **Effectiveness.** Recheck eligible files against post-operation identity, time, size and digest. Distinguish immediate gains from repeat readings and flag recurring decline. HTML exports include the summary and file examples.
- **Write budget and games.** Account for merged clusters and poor prior outcomes. Pause optionally on low median gain. Game scope checks processes and launcher metadata. V4 scope follows the light and dark themes.
- **Build.** Split source units, one portable executable, Windows metadata, inventory, signing preparation and CI regression jobs. Authenticode enforcement awaits enrollment.

[Illustrated guide](docs/GUIDE_12_EN.md) · [Test report](docs/TESTS_12.md)

## v11.3.2 · Queue consistency and scan temperature protection

**Before refreshing**, check the selected files. If you change **System folders** or **Minimum size** after a Scan, restore the original settings or run a new Scan. A queue created with a different value for either setting is blocked before writing. This also applies when switching methods changes a preset.

- **Queue selection.** Rapid changes are saved in order. The backend rejects outdated edits, removals and clears. Refresh waits for a consistent selection. If you see the saving message, retry when saving finishes.
- **File scope.** The System folders hint now lists the folders it controls. Program Files remains included even with this option off, so installed games remain discoverable.
- **Thermal guard.** With the guard enabled and a temperature sensor available, regular file Scan checks temperature before and during reads. At the limit it pauses until the drive cools 10 °C below the limit. Stop remains available. A 15-minute timeout or loss of telemetry during cooling stops the run. The summary shows the highest sampled temperature when available. Separate SSD Lab tests and Scan all files keep their own rules.
- **V4 and SMART.** A final SMART alarm or incomplete telemetry now flags the result and prevents publishing a clean V4 queue. Inspect the log, check the drive and repeat the Scan. A missing reading alone does not create a persistent hardware alarm.
- **V1 and Auto-TRIM.** A run with recorded file errors no longer starts automatic TRIM. Check the log before proceeding.
- **V4 Full.** A blank or zero value in the disabled speed field no longer blocks analysis. Minimum size, exclusions, history and the write budget still apply. Start Full analysis manually. For scheduled scans select the selective scope. An invalid Full schedule is rejected and a failed launch no longer advances the due date.

**Testing on Windows** — 450 Python tests and 428 WebView checks passed. The packaged EXE passed its isolated startup probe. Queue, temperature, final SMART and error tests used simulated device operations. No live Windows volume was refreshed. Keep an independent backup before writing.

## v11.3.1 · Update GUI hotfix

Earlier builds could find a new release while **Update now** and **Download and verify only** were below the visible area. Long release notes had their own scrollbar, making it easy to scroll the notes and miss the controls below.

- The result now appears at the top of **SSD Lab → Updates**. Checking again returns the panel to the top.
- The available actions appear above the release notes. Expand **Release notes** to read the full text.
- The restart and backup choices remain available for eligible installations. Portable copies can still download and verify the EXE. Diagnostics-only mode still disables downloads. SHA-256 verification, installation and SSD refresh methods are unchanged.

**Installing from an older version** · Drag the far-right scrollbar of SSD Lab down, outside the notes. For in-place installation, start the stable copy as a standard user from a writable folder and select **Update now**. Alternatively, [download v11.3.1 and its SHA-256 file](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v11.3.1).

![Update actions above collapsed release notes](assets/screenshots/v11.3.1/en/updates.png)

*The screenshot uses a simulated v11.4 update to demonstrate the v11.3.1 interface.*

435 automated tests and 424 WebView2 checks passed. The layout was checked at 1140 × 820, 1020 × 640 and 800 × 600 in Czech and English, including portable and diagnostics-only scenarios.

## v11.3

**Windows 10 and 11 x64** · [Illustrated guide](docs/GUIDE_11_3_EN.md) · [Czech guide](docs/GUIDE_11_3_CS.md) · [Test report](docs/TESTS_11_3_EN.md)

If your SSD reports **60% remaining life**, a scan can now continue with a warning when wear is the only issue. If you refresh the volume running Windows, you can check Windows before and after the operation and choose whether to create a restore point.

### Windows checks in Pro and EZ

Choose the Windows volume or a folder on it. The app compares volume identifiers, so a separate data partition on the same SSD does not trigger the Windows dialog. In **Pro**, expand **Windows protection** below the measurement controls. Use **Verify integrity** for a standalone check, or **Protection and VSS** to inspect available restore point and storage information. The checks cover the running Windows installation even when you select a small folder.

![Windows protection in Pro with simulated values](assets/screenshots/v11.3/en/panel.png)

In both modes, review the options before the usual refresh confirmation. **Cancel** lets you inspect the dialog without starting a refresh or requesting a restore point. Checks and point creation require administrator rights. Screenshots use simulated data.

| Option | Default for administrators | What it does |
| --- | --- | --- |
| SFC and DISM before | On | Checks protected files with `sfc /verifyonly` and queries the component store with DISM `/CheckHealth`. An inconclusive or failed selected pre-check stops the refresh. |
| SFC and DISM afterwards | On | Runs the checks again after normal completion for comparison in the results dialog and SSD Lab HTML report. |
| In-depth DISM | Off | Uses `/ScanHealth` to scan the component store instead of checking only for previously recorded corruption. Allow extra time. |
| Check Windows RE | On | Reads recovery environment status with `reagentc /info`. This does not test whether recovery will boot. |
| Create restore point | **Off** | Requests a new point only when selected and the refresh has been confirmed. |

![Optional restore point left unchecked](assets/screenshots/v11.3/en/offer.png)

### What happens if Windows cannot create a point?

Leave the box unchecked to proceed without a point. If you request one, the app verifies a new sequence number and unique description. It checks for the same point after a normally completed run. Windows may limit creation to one point per 24 hours. If verification fails, **continue without a verified point or cancel**. Waiting five minutes without answering cancels the operation.

Use **Protection settings** to check whether System Protection is enabled. The last point, VSS space used, storage limit and free space appear when available. These values alone cannot confirm protection is active. The app leaves settings and quotas unchanged. **Restore wizard** opens the Windows tool after confirmation and leaves the rollback decision to you.

**Keep an independent backup.** Restore points can help recover system settings and files. They do not back up personal data, an entire drive or its original cluster layout. V4 Full still requires a separate backup confirmation. For encrypted volumes, keep the BitLocker recovery key accessible elsewhere.

### Reading the results

The Windows table compares results before and after the run. `OK` indicates recognized success, `ISSUE` a finding, `UNKNOWN` an unavailable or unrecognized result, `RESTART` a pending restart, and `OFF` a disabled recovery environment. A cancelled run or a safety stop may leave the after column empty. A change does not establish its cause. Checks do not request automatic repairs or rollback. The separate V4 SHA-256 and NTFS allocation checks still apply.

### SMART wear and refresh decisions

Version 11.2 could stop read-only work solely because reported health fell below 70%. The revised policy covers V4 Scan, Quick Scan, Scan all files and logical block diagnostics.

| Estimated remaining life | Read-only scan | File refresh |
| --- | --- | --- |
| 70–100% | Allowed | No wear restriction |
| 30 to below 70% | Warning | Warning |
| 10 to below 30% | Warning | Separate risk confirmation |
| Below 10%, including 0% | Warning | Blocked |

These thresholds are application rules. When both readings exist, the app uses the lower of Health and 100 minus Percentage Used. Critical warnings, media errors, spare depletion, temperature and missing required telemetry are evaluated separately. If a previous V4 alarm remains, check the device first and complete a fresh protected V4 scan. Prioritize data recovery if actual read errors occur.

### Verification and limitations

435 automated tests passed, including 26 new checks, along with 421 WebView2 checks. A file survey read a real temporary file with a simulated 60% SMART reading. The executable passed a startup probe. Restore point operations, elevated Windows integrity results and V4 cluster moves were simulated. This release was not tested by refreshing a live system volume, booting WinRE or rolling Windows back.

### Installing v11.3

From v11.1 or v11.2, use **Updates → Update now** as a standard user. For manual installation, download the EXE and matching SHA-256 file from this release. The Windows executable is unsigned. Compare the hash before running it.

```powershell
Get-FileHash .\SSDGentleRefresh_v11.3.exe -Algorithm SHA256
```

Expected SHA-256 for the release EXE

`b9df25dd1b8e01aeb36a4d52ec6de56016eb555b3726337fafcb828ad9ce41d7`

[Microsoft System Restore](https://support.microsoft.com/en-us/windows/experience/backup-recovery/system-restore) · [Checkpoint-Computer](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/checkpoint-computer?view=powershell-5.1) · [SFC](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/sfc) · [DISM](https://learn.microsoft.com/en-us/powershell/module/dism/repair-windowsimage?view=windowsserver2025-ps) · [REAgentC](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/reagentc-command-line-options?view=windows-11)

## v11.2 · V4 Full and read-only scans

**Selective remains the default.** In Pro, choose **Scan → V4 → Full** to include fast files as well. Analyze the target, review the queue and switch to Refresh. Confirm the write budget and your backup before starting. Full can increase writes substantially.

- Full checks file identity and SHA-256 against the analysis before moving clusters. It checks the resulting allocation and content after the move. Speed reporting is optional.
- The preview checks SMART, temperature, signs of Windows maintenance and the cluster-rounded write estimate. Exceeding the budget blocks the start.
- **Scan all files** reads accessible files without building a refresh queue. The log and CSV help explain exclusions. The separate partition test reads logical blocks, including free space.
- Scan progress distinguishes measured bytes from occupied space. V1 replaces the old v6 label in the operation log.

**Scope and testing.** Full uses Windows NTFS Move on eligible files. Exclusions, minimum size and history still apply. It does not rewrite the partition table, free space or every physical flash cell. Back up important data first. 409 automated tests and 416 WebView2 checks passed. V4 Full moves were simulated. No live system drive refresh was performed.

[English guide](docs/GUIDE_11_2_EN.md) · [Czech guide](docs/GUIDE_11_2_CS.md) · [Test details](docs/TESTS_11_2_EN.md)

### v11.2 · V4 Full in Pro

Screenshots use simulated data. The example queues 94 GiB on a volume with 360 GiB in use.

![Choosing Full under V4](assets/screenshots/v11.2/en/full.png)

| Review files after analysis | Confirm the budget before writing |
| --- | --- |
| ![Analysis summary](assets/screenshots/v11.2/en/queue.png) | ![Final confirmation](assets/screenshots/v11.2/en/confirm.png) |

## v11.1 · Self Update

Run v11.1 as a standard user from your existing application folder. Select **Create or update desktop shortcut**, then **Create and launch stable copy**. The shortcut points to SSDGentleRefresh.exe in the same folder. Install subsequent releases via **Updates → Update now**. Startup checks, automatic downloads and installation on exit are optional and off by default.

- Update now supports restart, a retained backup and automatic recovery on failed startup. Download-only and portable use remain available.
- [Czech guide](docs/GUIDE_11_1_CS.md) · [English guide](docs/GUIDE_11_1_EN.md) · [Tests](docs/TESTS_11_1_CS.md)

## v11.0 · Pro sidebar and update shortcut

- Choose V1–V4 from one row. The method card explains how the selected method works and which permissions it needs. Pick V4 before the protected Scan.
- Expand just the settings you need. The sidebar remembers open groups, shows active option counts and marks locked settings. Scan and Refresh show different controls.
- Click **Updates** next to **Defaults** to open SSD Lab and check GitHub immediately. Download and startup checks remain separate choices.
- The graph, heatmap, queue, log, history and help retain their v10.4 tabs. EZ mode and the V1–V4 refresh algorithms are unchanged.

[English guide](docs/GUIDE_11_0_EN.md) · [Czech guide](docs/GUIDE_11_0_CS.md) · [Test report (Czech)](docs/TESTS_11_0_CS.md)

## v10.4 · Game mode and multi-folder selection

Open **Game mode…** on the main screen or **SSD Lab → Games**. Select games or add folders on the same volume. Choose **Apply selection**, then **Game Scan**. When the target field shows a common parent, only the selected folders are scanned.

- Enable **Archives only** on the main screen. The extension filter includes .dat and .bin files. Review the queue before refreshing.
- Selections are saved locally. Known saves, settings and mods are excluded by default. V4 keeps these exclusions enabled.
- Running game and launcher checks are optional for scans and mandatory for refresh. Run a new Game Scan after changing folders or filters. Quick Scan does not create a refresh queue.

Back up important files and close games, clients and updates before refreshing. Use Diagnostics only for an initial scan.

[Czech guide](docs/GUIDE_10_4_CS.md) · [English guide](docs/GUIDE_10_4_EN.md) · [Test report](docs/TESTS_10_4_CS.md) · [Screenshot](assets/screenshots/v10.4/game-selection.png)

## v10.3 · EZ thresholds and SSD Lab updates

- EZ shows the active PCIe link, threshold and method. Both scans resolve folder targets. Active generation and lane count determine system and data defaults. Missing telemetry is labeled. V4 protections remain enabled.
- SSD Lab uses a local update folder, records the Internet zone and verifies the saved EXE again. The existing app stays intact.
- [Czech guide](docs/GUIDE_10_3_CS.md) · [English guide](docs/GUIDE_10_3_EN.md) · [Test report](docs/TESTS_10_3_CS.md)

## v10.2 · Choosing what to refresh

Select a drive in Pro. A check mark identifies the speed profile matched to the current PCIe generation. Disable automatic profiles in SSD Lab if preferred. Use Quick Scan to sample files and a regular Scan to create a refresh queue.

- **Age and files** groups files by age, explains possible slowdowns and offers per-file latency charts with block rereads.
- **Latency and LBA** adds device sampling. **Coverage** tracks bytes read and can resume interrupted Full passes.
- **Budget** proposes a selection based on estimated read time saved and write volume.
- **Games** selects game folders with archive filters and common save and mod exclusions.
- **Connection** shows reported link speed, width, firmware and volume information.
- **Results V1–V4** compares verified refreshes and estimates one sequential read. **Schedule** adds 30, 90 and 180 day checks.

[User guide](docs/GUIDE_10_2_EN.md) · [Czech guide](docs/GUIDE_10_2_CS.md) · [Test report](docs/TESTS_10_2_CS.md)

[Illustrated guide in Czech](docs/ILLUSTRATED_10_2_CS.md)

### Verification for 10.2

350 Python tests and 335 WebView2 checks passed on Windows. Isolated NTFS VHDX testing covered V1–V4, file mapping, 0.25%, 2% and 10% sampling, resuming after recreating the application backend, file integrity, block rereads, write planning and game filters. Successful V4 cases used simulated SMART. Game process detection and future schedules used fixtures and simulated time. Actual 180-day retention, live system SSD refresh and power failure were outside the test scope.

## v10.1 · Latency and LBA map

Open **Pro → SSD Lab → Latency and LBA**. Run a fresh Scan after upgrading. The latest snapshots of each kind are kept in memory until replaced or the app exits.

1. **Files.** A regular Scan plots block read times in 12 buckets from ≤0.25 to >256 ms. Background load can also increase latency. Compare runs with the same block size.
2. **LBA map.** Each of 512 cells shows the maximum observed latency in that region. Grey means unmeasured. Logical block addresses do not identify physical NAND locations.
3. **File lookup.** Enable History and map, run a file Scan, then click a cell or enter an LBA to see ranges, paths and offsets on ordinary single-partition NTFS volumes. Only measured files from the last Scan are indexed, up to 100,000 extents and 100 matches per lookup. Rescan after moves, refresh or partition changes.
4. **Adaptive block size.** Enable it in Settings. Auto next to the file threshold now also chooses a 1–16 MiB block based on the suggested speed. Rescan after changing it. Whole-device Auto independently times three reads at the start of the device and fixes one block size for the pass.
5. **Whole disk.** Run as administrator, select a drive root such as D:\ and check the disk number and size before confirming. The read-only test covers the entire device including other partitions and free space. It never writes sectors or adds items to the refresh queue. Requires a local volume with one disk extent. Stops on a read error. This may take hours, so monitor temperature. Back up first if the drive shows signs of failure.
6. **Before and after.** The paired histogram includes only SHA-256 verified files with matching read counts from the last refresh. V1 compares source and copy verification reads. Move compares reads before and after relocation. Caching can affect immediate results.
7. **Automatic retests.** Enable Retest slow blocks in Settings to read full blocks below the manual MB/s threshold twice more and use the median. Off by default. Selective mode keeps its own checks. Whole-device reads have a separate retry threshold, initially 20 ms.

## v10.0.1 WebView · Saved queue handling

Run a fresh Scan after upgrading from 10.0. Check the selection before applying a saved queue, especially after restarting.

- V1–V4 check file and volume identity. A substituted file is skipped even if size and modification time match. Rescan if required identifiers are missing.
- Selection changes are blocked during startup. A changed queue version requires a new confirmation.
- Failed saves block queue operations and attempt to quarantine the previous queue with a .stale extension. Resolve the storage error and rescan. If the rename also fails, restarting can reload an older selection.
- Reloading preserves measurement timestamps. Refresh requires a valid method.

## v10.0 WebView · Account-free updates

In Pro mode open **SSD Lab → Updates → Check version**. The app reads the latest public stable release and release notes from GitHub over HTTPS. No GitHub CLI, account or token is required. To upgrade from 9.19.11 or earlier, download the 10.0.1 executable manually from [Releases](../../releases).

- **Check at startup** is off by default. The switch on the Updates tab saves immediately. When enabled the app checks metadata at launch. Executables are downloaded only on request.
- **Not now** dismisses the notice. **Skip version** suppresses automatic notifications for that version. Manual checks still show it.
- **Download and verify** checks release immutability, file name, URL, size and SHA-256 against GitHub API metadata. It saves the new EXE beside the original. Close the old version before starting the new one. The app never launches or overwrites executables automatically.
- Downloads are disabled during jobs and in diagnostics-only mode. Anonymous checks cannot see private releases even if your browser is signed in. If authorized, download the EXE from Releases manually in that case.

## v9.19.11 WebView

- **SMART** – V4 stops and explains when required health or temperature readings are unavailable. Missing readings alone no longer create a persistent V1–V3 hold. This also covers 9.19.10 records containing only missing readings without evidence of a fault. Actual SMART alarms and serious media errors still block Refresh on the affected volume. Back up data and investigate the disk first. A successful V4 Scan with satisfactory telemetry clears the hold.
- **Locked files** – after the final sharing violation the file is counted once as locked. Close the application using it and retry the remaining queue. Repeat Scan if the file identity changed.
- **Fragmentation** – when contiguous moves are preferred, NTFS Move looks for space for an entire extent in the current bitmap window while retaining the configured transfer chunk size. If space is insufficient or taken by another process, smaller runs remain available. The log warns if fragment count increases. Results depend on available space.

## v9.19.10 WebView (local build, included in 9.19.11)

- Select **V4 System Safe** in the method list and run a fresh **Scan** after upgrading. Old V4 queues are rejected. Run as administrator for Refresh. Check the volume, disk number, Scan age, temperature, selected files and upper estimate against the write limit before confirming. Selective moves may write less.
- Below 24 hours the standard workflow applies. Between 24 and 72 hours the input SHA pass also checks speed and removes fast files from the queue. Partial operations use resume checks. Selective ranges are confirmed individually. Repeat Scan after 72 hours or if the timestamp is invalid.
- Before a system volume refresh the app checks for processes associated with updates, installers and driver servicing. If detected or unavailable, defer, check again or choose **Data only**. Only single-link files under Users outside AppData are eligible in that mode. Remaining candidates stay queued. Process detection is a heuristic and maintenance can start later.
- V4 requires local NTFS with a drive letter, volume GUID and one physical disk. It enforces Move, SHA-256, cluster checks, exclusions and a 70 °C limit. Auto-TRIM stays off even when enabled in SSD Lab. Temporary sharing violations are retried once before relocation. Unavailable queued files can be processed later.
- A V4 SMART alert, missing telemetry or serious media error records a hold on V1–V4 Refresh for that volume in the local database. Back up data and investigate disk health first. A successful fresh V4 Scan with satisfactory telemetry clears the hold. Scope is the volume GUID and this database. Manual TRIM remains separate.
- Enable **Verify after reboot** independently in SSD Lab for future SHA-verified files. Open the app after restarting and leave it running. The scheduler checks estimated boot time every minute with a two-minute tolerance. It measures read speed, validates SHA and records results in the database. Manual verification may process future checks early.
- V4 and HTML reports include SHA-verified file and byte counts, matched clusters, mapping failures, peak sampled temperature, changes in health and media errors, and incomplete verification. A dash indicates missing data. Results describe logical NTFS moves.

## v9.19.9 WebView

V3 uses NTFS Move only. V2, V3 and V4 share file and volume identity checks, file locking and per-request write budget enforcement. Enabling SHA requires a complete read before relocation. Confirmed hash mismatches and serious read errors stop further writes and Auto-TRIM.

Retry locked files, Prefer contiguous moves and Verify cluster relocation default to on in V3. Temporary sharing violations are retried once. Pending SHA checks can be completed in SSD Lab without rewriting data. Verification checks NTFS locations only. It cannot determine NAND placement. Preferring contiguous runs does not guarantee fewer fragments.

Rescan legacy queues without file identities. Interrupted moves record completed logical ranges. On a subsequent V3 run the application checks identity, SHA, ranges and the current NTFS mapping before resuming. If the checkpoint is unverifiable, rescan and inspect the file. Ignore history with a newly scanned queue allows restarting the operation from scratch, potentially increasing writes. Pending SHA verification still takes priority.

## v9.19.8 WebView

V2 keeps V1 Replace for regular data and NTFS Move for system paths and hard links. If Move is unavailable only ordinary data is processed. Existing queue entries requiring Move are retained. Run as administrator on local NTFS for Move.

“Retry locked files” defaults to on in V2. Temporary sharing conflicts get one more attempt at the end of Refresh. After a successful move only reading and SHA-256 are retried. Use “Finish verification” in the SSD Lab recovery list to check pending files without rewriting them. Run Scan again if file identity changes.

V2 checks file identity, timestamp, size, actual extents and remaining write budget before issuing moves. With SHA enabled a complete input hash is required. CRC errors, serious I/O errors or confirmed hash mismatches stop the run and prevent Auto-TRIM. Check disk health and backups before another run. Results and HTML reports distinguish methods and pending checks. Fallback and second-pass counts overlap other rows. The budget tracks logical operations requested by the program.

## v9.19.7 WebView

- V1 restores timestamps and attributes under the verification lock and checks creation time, modification time and managed attributes before deleting the backup. On failure it reports a conflict and keeps available copies. History uses the verified modification time. ReplaceFileW no longer ignores permission merge errors. This also applies to the replace step in hybrid mode.

## v9.19.6 WebView

- **Scan recommendations** let you select recommended files, select all slow files or dismiss the review. Refresh requires confirmation. Recommendations require a retest and AVG below 60% or P5 below 36% of the AVG threshold. Busy samples are excluded.
- **NTFS heatmap** supports 512, 2,048 and 8,192 regions with wheel zoom. Explore minimum speed, maximum block read time, age since file modification, slow block fraction, refreshed files, read errors and file AVG change. Locations reflect the original scan. Legacy scans retain the 512-region speed map.
- **Refresh results** compare matched AVG and P5 readings, slow block counts, bytes in faster, stable (±5%) and slower files, writes and temperature. Replace uses temporary copy read-back for the second measurement. Optional 24-hour, 7-day and reboot checks appear alongside the originating refresh in History.
- **SSD Lab → Settings** offers two optional write guards. Skip a file after two gains below 10% for the same volume, path, size and modification time. Stop a run when the median gain of the last ten verified refreshes falls below 10%.
- **SSD Lab → Updates** checks releases on request. Install a current GitHub CLI under Program Files\GitHub CLI or LocalAppData\Programs\GitHub CLI and sign in with access to this repository. The app runs gh release verify-asset before saving a new executable beside the original. Close the app and launch the new version. Launch the original to roll back. Both use the same local data folder. Operation is offline by default.

Includes editable v1–v3 presets, locked v4 safeguards, reset, seven exclusion groups and simplified EZ. EZ checks the Windows volume and selects v4 for the system, v1 for data or the applicable data queue method.

## v9.19.2 WebView (2026-12-21)

UX cleanup release on top of `v9.19.1 WebView`:

- **Intuitive `v1–v4` Refresh Method numbering** (ordered from simplest/safest data method to strictest OS protection):
  | Value | English label |
  | --- | --- |
  | `replace` | **`v1 Safe Replace (.tmp copy + SHA-256 — games/data)`** |
  | `hybrid` | **`v2 System Hybrid (Windows/WinSxS + v1 for data)`** |
  | `move` | **`v3 Pure NTFS Move (FSCTL_MOVE_FILE for all)`** |
  | `safe` | **`v4 System Safe (for C:\ — Move only + strict guards)`** |
- **Moved `System Safe` out of `SSD Lab → Settings` into the Method dropdown (`v4 System Safe`):**
  - Removed the duplicate `System Safe` checkbox from `SSD Lab → Settings` (8 switches remain).
  - Selecting `v4 System Safe` immediately displays `SSD Lab · v4 Safe` in the header, preserves `method: "safe"` in `last_config` (`config.json`) and `labPolicy()`, activates `opts["safe"] = True` with strict `NTFS Move` + mandatory `SHA-256` + `Anti-jitter` + thermal/SMART guards + `X_SYSTEM` exclusions on the backend, and normalizes `qWarnMethod` against `safe` queues.
  - Legacy `sgr20.options.json` with `safe: true` automatically migrates to `v4 System Safe` on startup; choosing `v1`/`v2`/`v3` cleanly overrides legacy `safe: true`.

![v1–v4 Method Dropdown with v4 System Safe](assets/screenshot_methods_v1_v4.png)

## v9.19.1 WebView (2026-12-21)

UX hardening patch release on top of `v9.19 WebView`:

- **Diagnostics-only visual & functional lock (`SSD Lab → Settings → Diagnostics only`):**
  - Enabling and saving **`Diagnostics only`** now immediately highlights `SSD Lab · Read only` in amber, switches back to **`Scan`**, and visibly **disables and greys out** **`Refresh (write)`**, **`TRIM (defrag /L)`**, **`Auto-TRIM`**, and **`+ TMP` / `+ BAK`** inside `SSD Lab → Recovery` with localized tooltips explaining why.
  - Blocks programmatic `setMode(true)` and `xrecover(..., "tmp"|"bak")`, and preserves the lock when `setControlsDisabled(false)` re-enables controls after a `Scan` finishes.
- **Clearer button & UI terminology (`DRY-RUN` → `Scan`, `APPLY` → `Refresh`):**
  - Updated 91 UI-facing strings across HTML, `I18N.cs`, `I18N.en`, Help, tooltips, confirmation modals, toasts, and `SSD Lab` (`Scan (read)` / `Refresh (write)`, `▶ Start Scan`, `▶ Refresh from Scan`, `▶ Start Refresh`, `Periodic Scan`, `Scan → Refresh`, etc.).
  - Internal machine keys (`apply`, `use_dry_queue`, `mode: "dry-run"`, `ssd_gentle_refresh_queue.json`, `sgr20.sqlite`, `sgr20.options.json`) remain untouched for backward compatibility.

![Diagnostics-only Mode Lock & Scan/Refresh Labels](assets/screenshot_diag_lock.png)

## v9.19 WebView (2026-12-21)

Major feature release integrating **SSD Lab** (diagnostics, SQLite history, safety profiles, crash recovery, scheduling, experimental selective cluster refresh), moving the **512-region NTFS Heatmap** into a dedicated main tab right next to *Measurement Graph*, and folding in the **post-replace destination verification** and **backup-directory exclusion** hardening from the v9.18 audit.

> **Important notes:**
> - Internal local data files remain `sgr20.sqlite` and `sgr20.options.json` for seamless compatibility with local pre-release builds.
> - *Selective Block Refresh* is marked **experimental**.
> - Observed `ReadFile` throughput cannot by itself prove physical NAND cell drift or physical NAND placement. Always back up important data before running `APPLY`.

### 1. Smarter Degradation Detection

#### Adaptive Speed Threshold *(off by default)*
Instead of relying solely on one fixed threshold across all file sizes, SSD Gentle Refresh can auto-calibrate per file-size class from the current run on the same volume (up to 200 samples per class). After 5 valid measurements, the class threshold becomes **50 % of the 75th percentile** (`floor(0.75 × (n − 1))`); `P5` remains `0.6 × AVG`.

| File size class | Illustrative reference speed | Example threshold (50 % of P75) |
| --- | :---: | :---: |
| `< 16 MiB` | `1,800 MB/s` | `900 MB/s` |
| `16 – < 64 MiB` | `3,200 MB/s` | `1,600 MB/s` |
| `64 – < 256 MiB` | `4,800 MB/s` | `2,400 MB/s` |
| `256 – < 1,024 MiB` | `5,500 MB/s` | `2,750 MB/s` |
| `≥ 1,024 MiB` | `6,000 MB/s` | `3,000 MB/s` |

*Values above are illustrative; the app computes live thresholds from your own SSD measurements.*

#### Slowdown Score (`0–100`)
Each measured file receives a composite score (`0–100`) weighting **AVG drop** (`30`), **P5 drop** (`20`), **worst block** (`10`), **slow-block fraction** (`15`), and **regression vs previous run** (`15`), plus `+10` for repeated dips, `−10` under heavy disk load, and `−5` when starting at `≥ 60 °C`.

| Score | Interpretation |
| --- | --- |
| `0–19` | No significant slowdown |
| `20–39` | Mild slowdown |
| `40–59` | Re-measurement recommended |
| `60–79` | Refresh candidate |
| `80–100` | Severe confirmed slowdown |

### 2. Selective Block Refresh *(experimental)*
For huge files (e.g. a `100 GiB` VM disk or game archive) where only a few zones read slowly, **Selective Block Refresh** merges repeatedly slow confirmed block ranges and moves only the affected NTFS clusters via `FSCTL_MOVE_FILE` — while still verifying file identity and full-file `SHA-256` before moving.

```text
100 GiB file (conceptual logical clusters)
[G][G][G][G][G][R][G][G][G][G]
[G][G][G][G][G][G][G][R][G][G]   G = fast regions
[G][G][G][G][G][G][G][G][G][G]   R = repeatedly slow regions
[G][G][R][G][G][G][G][G][G][G]
```

| Parameter | Full-file method | Selective method |
| --- | :---: | :---: |
| File size | `100 GiB` | `100 GiB` |
| Slow regions | `7.5 GiB` | `7.5 GiB` |
| Logically moved data | `100 GiB` | `7.5 GiB` |
| Theoretical move reduction | — | `92.5 %` |

*Note: Requires a completed `DRY-RUN` with identical mode and block size. Unconfirmed ranges skip the file; never silently falls back to full-file rewrite.*

### 3. Dedicated NTFS Heatmap Tab (moved next to Measurement Graph)
The **512-region NTFS logical cluster heatmap** has been moved out of the `SSD Lab` dialog into a first-class tab right next to **Measurement Graph**.

- **Legend:** red (`< 60 %` of threshold), amber (`< threshold`), green (`≥ threshold`), grey (no data / unmeasured).
- Click any region to filter files, search by path (with `Enter` key support), click a file path to inspect historical trend, and export standalone **HTML reports**.
- Auto-refreshes on live `CS | EN` language switches and after runs complete.

![NTFS Heatmap Tab](assets/screenshot_heatmap.png)

### 4. SQLite Performance History Database (`sgr20.sqlite`)
Complements CSV and JSONL logs with per-SSD and per-file history (`runs` up to 100, `files` up to 300 per view, `trend` up to 100 measurements per path/volume). Enables long-term slowdown tracking, repeat-refresh cooldown interval (days), zero-gain detection (`⚠`), and cross-SSD comparisons.

### 5. Delayed Verification (`24 h`, `7 days`, optional post-reboot)
Verifies whether a refresh actually held up after controller SLC/DRAM cache cooled down. Checks volume identity, size, `mtime`, `SHA-256`, and read speed after `24 hours`, `7 days`, and optionally after a reboot (detected when OS boot time shifts by > 2 min). Periodic `DRY-RUN` schedules run only while the app is open and never trigger `APPLY`.

![SSD Lab Schedule & Delayed Verification](assets/screenshot_ssdlab_schedule.png)

### 6. System Safe Profile & Custom Exclusions
Hardened preset for live OS drives (`C:\`) plus user-editable exclusions (`*.vhdx`, `*.pst`, folder paths, masks):

| Setting | System Safe value |
| --- | --- |
| Method | `NTFS Move` only (auto-fallback to `Replace` blocked) |
| `SHA-256` & `Anti-jitter` | Mandatory |
| Missing SHA / modified file / SMART failure | Skip / block protected write |
| `Full Refresh` | Off |
| `DRY-RUN` before `APPLY` | Mandatory (same mode & block size) |
| Thermal guard & `OneDrive` skip | Mandatory |
| `Auto-TRIM` | Separate opt-in toggle (off by default) |

![SSD Lab Settings](assets/screenshot_ssdlab_settings.png)

### 7. Disk Load Guard
Monitors available `PhysicalDisk` performance counters (queue length `≥ 3`, or active time `≥ 90 %` combined with latency `≥ 15 ms` or writes `> 10 MB/s`). Waits up to `10 s` before skipping to reduce false-positive slow readings from background activity (e.g. Defender scans).

### 8. Extended SMART Diagnostics (Before / After / Delta)
Displays `SMART` metrics before and after runs alongside the delta, compares **program-written bytes (`GiB`)** against **device `Host Writes` delta (`GiB`)**, reports **BitLocker status** (`manage-bde -status`), and compares runs and SSDs side-by-side.

![SSD Lab History & SMART](assets/screenshot_ssdlab_history.png)

### 9. Transactional Journal & Crash Recovery
Tracks operation phases in SQLite (`DISCOVERED → SCANNED → ... → FINAL_VERIFIED → COMPLETED`). After an interruption, **`SSD Lab → Recovery`** lets you inspect original/TMP/BAK paths, compare `SHA-256`, jump to `DRY-RUN`, or manually restore separate `.recovered-<id>` copies without ever deleting backups automatically.

![SSD Lab Crash Recovery](assets/screenshot_ssdlab_recovery.png)

### 10. Additional Practical Improvements
- **Custom exclusions** (folders, extensions, wildcard masks)
- **Rate limit (`MB/s`)** between blocks (`0` disables)
- **Low / background I/O priority** for worker threads
- **Pause on battery** (resumes on AC power)
- **Scheduled `DRY-RUN`** (never auto-applies)
- **Standalone HTML report export**
- **Pre-`APPLY` write & time estimate** (from `DRY-RUN` queue)
- **Multi-SSD run comparison**
- **Diagnostics-only mode** (blocks `APPLY`, recovery restore writes, and `TRIM`)
- **BitLocker volume status**
- **Zero-gain refresh detection (`⚠`)**

### Stability & Audit Hardening Included in v9.19
- Post-replace verification of the **destination file** (closes `test_changed_temp` and `test_retry_changed_temp`).
- `keep_tmp_on_error` set immediately upon `1176`/`1177` before path checks (closes `test_recovery_before_check`).
- Incomplete-scan tracking for child `is_dir` / `os.lstat` failures (closes `test_partial_scan_child_stat`).
- Short-write byte accounting before raising `IOError` (closes `test_short_write`).
- `_inside_refresh_backup()` excludes `.ssdrefresh.bak.<pid>.<hex8>` directories from scanning and queueing (closes `test_backup_not_scan_target`).

## v9.18 WebView (2026-12-20)
- **#1 (`1176`/`1177` recovery collision keeps verified `.tmp`):** Added `keep_tmp_on_error` set at entry to recovery (and on missing-original failure after retries); generic `except BaseException:` cleanup never removes the verified copy once recovery is entered.
- **#2 (single TBW accounting across all Replace outcomes):** Moved `written_out` / `file_size` accounting into one nested `try ... finally:` around `refresh_single_file_replace()` so `ReplaceConflictError` and `SourceModifiedError` (as well as `OSError`/`RuntimeError`/`StopRequested`/success) consume budget accurately without inflating `refreshed_files` or running past `max_write_gb`.
- **#3 (exclusive per-operation backup directory):** Created a fresh `.ssdrefresh.bak.<pid>.<hex8>` directory via `os.mkdir` (retrying up to 8× on `FileExistsError`) and placed `backup.ssdrefresh.bak` inside it; removed only with `os.rmdir` when empty, so prior backups can never be overwritten or deleted.
- **#4 (eliminate close-then-delete window on verified backup):** Opened `win_bak` once with `GENERIC_READ | DELETE` and `FILE_SHARE_READ`, verified attributes/link count/size/`mtime_ns` via `GetFileInformationByHandle` plus primary-stream SHA-256, and deleted that **exact same open handle** via `SetFileInformationByHandle(FileDispositionInfo)` before `CloseHandle` — never calling `os.remove(win_bak)`. If handle-based deletion fails, the verified backup is kept with a warning.
- **#5 (partial scan with new hits preserves queue):** Gated `DRY-RUN` queue saving and clearing (and matching summary output) on `not root_blocked_onedrive and not unreadable_dirs and (scan_completed_ok or stopped_by_user)`.
- **#6 (`TRIM` & Auto-TRIM thread-start failure cleanup):** Handled `threading.Thread` creation/start failures in both `_run_trim_inner` and `_worker_run` Auto-TRIM handoff (plus `_worker_thread = None` / `set_prevent_sleep(False)` in `_start_job_inner`), restoring idle state, releasing the disk mutex, clearing sleep prevention, and reporting the error cleanly.

## v9.17 WebView (2026-12-20)
- **#1 (same-size, same-mtime late edit):** Before deleting `.ssdrefresh.bak` after `ReplaceFileW`, verify its primary-stream **SHA-256** against `src_digest` under a `FILE_SHARE_READ` handle (no concurrent writer allowed while hashing). Mismatch or read failure keeps `.ssdrefresh.bak` on disk and raises dedicated `ReplaceConflictError` (logged as CSV `conflict_post_replace`, `errors += 1`, NOT `skipped_modified`).
- **#2 (reappearing target during `1176`/`1177` recovery):** Switched recovery from `os.replace` to `os.rename` (`MoveFileW`), which fails atomically with `FileExistsError` instead of overwriting a newly created file; stops retrying immediately and keeps both paths untouched.
- **#3 (`unknown` / `missing` backup state):** Explicitly handle `_win32_path_state(win_bak) != "exists"` by raising `ReplaceConflictError` naming `win_bak` (never reports silent success).
- **#4 (close race at thread publication):** Perform final `_closing` check, `_stop_event.clear()`, `_worker_thread = t`, and `t.start()` under one `self._lock` in both `_start_job_inner` and `_run_trim_inner` (releasing mutex cleanly outside the lock if closing). `_shutdown_graceful()` now also waits on `self._starting` before finalizing or returning `True`.
- **#5 (unreadable child folders):** `iter_eligible_files()` records unreadable subfolders in `unreadable_dirs`; `_worker_run` logs them and leaves the prior saved `DRY-RUN` queue untouched when a scan is incomplete.
- Updated technical specs section 2.3 A (unique `.tmp` name, `CREATE_NEW`, no foreign `.tmp` attribute changes, no `WRITE_THROUGH`, `lpBackupFileName` SHA-256 check, `os.rename` recovery).

## v9.16 WebView (2026-12-20)
- **#01 (last-window concurrent edit):** Pass unique `lpBackupFileName` (`.<base>.<pid>.<hex8>.ssdrefresh.bak`) to `ReplaceFileW`; verify replaced file metadata against `orig_st` atomically afterwards — clean up backup when unchanged, or preserve BOTH versions on disk and raise `SourceModifiedError` naming the backup when a concurrent edit landed in the final window.
- **#03 (direct Move cluster budget):** Apply the same cluster-aligned TBW budget check to direct `NTFS Move` as to `hybrid` fallback.
- **#05 (subfolder-mounted volume):** Refuse to bind `VolumeMoveContext`, thermal guard, `Auto-TRIM`, or manual `run_trim` to the host drive letter when `real_root` is a subfolder mount (e.g. `C:\mnt\ssd\`).
- **#06 (close race during startup):** Re-check `self._closing` under `self._lock` before setting `_running = True`, clearing `_stop_event`, or spawning the worker thread (releasing the mutex cleanly if closing); return `bool` from `_shutdown_graceful()` and cancel window close (`return False`) if the worker is still alive.
- **#07 (partial Move cooldown double-count):** Subtract already-reported `mv_chunk_acc[0]` when accounting `partial_bytes` into `bytes_since_cooldown`.
- **#10 (root `os.scandir` error):** Propagate `OSError` when `os.lstat` / `os.scandir` fails on the scan root so a prior saved `DRY-RUN` queue is never wiped by an unreadable root.
- **#13 (missing constant):** Defined `ERROR_FILE_EXISTS = 80` alongside `ERROR_ALREADY_EXISTS = 183`.
- Cleaned remaining documentation discrepancies (stray `9.13` / `v99` temp filename, language-switch scope, observed `ReadFile` throughput vs NAND assumption).

## v9.15 WebView (2026-12-20)
- **P0 Data-Loss Fixes:**
  - **#01:** Re-verify source `st_size`, `st_mtime_ns`, `st_ino`, `st_nlink <= 1`, and `StopRequested` before **every** `ReplaceFileW` retry attempt so a concurrent edit during retry backoff is never overwritten.
  - **#02:** Allocate unique per-attempt `.tmp` filenames (`.<base>.<pid>.<hex8>.ssdrefresh.tmp`) strictly with `CREATE_NEW` and track `tmp_created_by_us` — never touch, chmod, overwrite, or delete pre-existing `.ssdrefresh.tmp` files.
- **P1 High-Priority Fixes:**
  - **#03:** Recompute remaining TBW budget (aligned up to cluster size) before `hybrid` → `NTFS Move` fallback; leave the item in queue if budget is exhausted.
  - **#04:** Separate `refresh_single_file_replace()` success from post-Replace `os.lstat()` metadata logging so a metadata `WinError 5` never double-counts bytes or triggers a bogus fallback `Move`.
  - **#05:** Derive `target_drive_letter` uniformly from `real_root` / `final_target` across `VolumeMoveContext`, thermal guard, and `Auto-TRIM` (plus NTFS check on `Auto-TRIM` matching manual `run_trim`).
  - **#06:** Only set `_shutdown_done = True` once the worker thread has actually exited so subsequent `_shutdown_graceful()` calls continue waiting and cleaning up.
  - **#07:** Invoke mid-file `chunk_cb` inside both `refresh_single_file_replace()` and `move_file_via_ntfs()` so huge single files (e.g. `80 GiB`) trigger thermal checks and `32 GiB` / `10 s` SLC pauses mid-file while preserving remainder bytes.
  - **#08:** Normalize `/` → `\` in `normDriveVal()` and only auto-select `drives[0]` on startup when the saved target path is empty (preserving UNC paths, disconnected drives, and `D:/Folder`).
- **P2 & Polish Fixes:**
  - **#09:** Move `[NTFS API] ... cluster_size` log inside the `try:` block so `hybrid` → `replace` fallback never crashes with `AttributeError` when `vol_ctx` is `None`.
  - **#10:** Track `scan_completed_ok` so a `OneDrive`-blocked root or enumeration error never wipes the previous saved `DRY-RUN` queue.
  - **#11:** Account `effective_bytes` immediately after `move_file_via_ntfs()` succeeds (and log `moved_verify_stopped` if `StopRequested` interrupts post-Move SHA-256).
  - **#12:** Guard float-to-int `OverflowError` on `max_write_gb` / `min_size_mb` (e.g. `1e300`) before acquiring the disk mutex or setting `_running = True`.
  - Refined `ReplaceFileW 1177` recovery warning text (`check ACL / ADS / Object ID and stray ~RF*.tmp`) and `stop_job()` status wording during `TRIM`.
  - Updated READMEs to separate observed `ReadFile` throughput from the NAND charge-drift hypothesis, fix stray `9.13` references and temp filenames, and clarify that live language switches apply immediately to UI and new jobs.

## v9.14 WebView (2026-12-20)
- **Controller & Telemetry Compatibility:** Added `resolve_volume_info()` (mount points, `subst`, volume GUIDs, `fs_type`, `IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS` for Storage Spaces/spanned volumes), `SetErrorMode` + empty removable slot skipping + sibling partition dedup, strict bus-scoped IOCTL probing (NVMe Log `0x02`/Identify only on `NVMe`/`NVMe-oF`, ATA only on `SATA`/`ATA`, SAT-16 only on fixed `USB`/`SAS`), Admin `GENERIC_READ|GENERIC_WRITE` pass-through handles for SATA/USB SMART, ATA error status & all-`0x00`/`0xFF` rejection, Attr `231` strictly `media_type == "SSD"`, NVMe Log `0x02` descriptor validation (`p_type==3`, `p_dtype==2`, `p_len` bounds, non-clobber retry), fixed double-273 K subtraction (`allow_kelvin=False`), `0–115 °C` support, `SetupAPI`/`CfgMgr32` per-device bounds & `DEVPROP_TYPE_UINT32` checks, and hardened WMI PowerShell fallback (`-NonInteractive`, `DEVNULL`, 6 s timeout).
- **Concurrency & Locking:** Fixed `Global\SSDGentleRefresh_Disk_<N>` mutex DACL (`SY`/`BA` full, `AU` `SYNCHRONIZE|READ_CONTROL|MUTEX_MODIFY_STATE`) + **`OpenMutexW` fallback** before `Local\` so separate processes/elevations truly share the same `Global\` lock; added timeout cancellation (no leaked thread/mutex) and multi-disk `_MultiDiskMutexToken` rollback.
- **Engine & Data Integrity:** Added `FILE_ATTRIBUTE_INTEGRITY_STREAM` (ReFS) to `UNSUPPORTED_ATTR_MASK`; skipped `SetEndOfFile` pre-allocation on non-NTFS (`exFAT`/`FAT32`); dropped per-chunk `FILE_FLAG_WRITE_THROUGH` on `.tmp` (eliminates USB/DRAM-less FUA storms while keeping `FlushFileBuffers` + SHA-256 read-back); added `_win32_path_state()` so AV/access errors never trigger `os.replace` fallback after `ReplaceFileW`; added `FILE_FLAG_OPEN_REPARSE_POINT`, live attribute re-check, `win_tmp` symlink/hardlink unlink guard, `SeRestorePrivilege`/`SeSecurityPrivilege` best-effort, `ERROR_HANDLE_DISK_FULL`, UTF-16 `tmp_name` length check, `ERROR_HANDLE_EOF`, `MIN_P5_BLOCK_BYTES` scaling for `< 4 MiB` blocks, `confirm_slow_zone` shrink guard, `AlignedBuffer` bounds + `__del__`, `is_cloud_entry` `CLOUD_FILE_MASK` + Dropbox/Google Drive/iCloud/Nextcloud folder skipping, `load_done_log` UTF-8 BOM/finite/`normpath`, and `fsync` + `.tmp` cleanup in `_atomic_write_json`.
- **Backend API & Portability:** Added read-only install dir fallback to `%LOCALAPPDATA%\SSDGentleRefresh`, `_starting` race guard on `start_job`/`run_trim`, graceful `hybrid` → `v6 Replace` fallback (non-Admin/UNC/non-NTFS/`VolumeMoveContext` error), `run_trim` non-NTFS/UNC rejection + `Sysnative`/`System32` `defrag.exe` + safe `OEMCP` + `proc` cleanup, thermal guard 3× `None` streak + 15 min cap, atomic `toggle_pause`/`delete_history`, bounded `deque` `get_history`, cached `_queue_persisted`, `DRY-RUN` early-stop queue preservation, `reveal_in_explorer` `isdir` guard, surrogate-safe `copy_to_clipboard`, reserved-name profile guard, 50 MiB PNG cap, and idempotent `_shutdown_graceful`.
- **UI, Startup & Security:** Per-PID WebView2 user-data folder + `finally:` cleanup + `MessageBoxW` when WebView2 Runtime is missing; PID-scoped `EnumWindows` replacing `FindWindowW` (including language switch); Win10/11 DWM attribute build guards + theme-matched background + work-area window clamp; graph `niceStep`/`drawGraph` `Infinity`/`NaN` loop guard; `EZ` mode hides `.preset-grid` and never overwrites `Pro` config; ASPM-idle NVMe auto-profile fix; unified `media_errors > 0` badge + non-NTFS badge & warning; `driveTip` `z-index` below modals, hide on tab/modal/Escape, keyboard focus/Enter/Space; `0`-drive empty state; `escapeHtml` single quote; console level allowlist + hysteresis trim; `pollLoop` error backoff; and queue checkbox lock sync.

## v9.13 WebView (2026-12-19)
- Added top-bar **`EZ | Pro`** UI mode switcher (persisted in `ssd_gentle_refresh_config.json` as `"ui_mode"`). `EZ` hides advanced toggles and applies safe defaults without overwriting saved `Pro` preferences (`ez_defaults: true`).
- Added **auto-profile selection** on drive-card click in `EZ` mode (`OS C:` → 1000, `NVMe Gen5` → 3500, `Gen4` → 2500, `Gen3` → 1500, `SATA` → 250; `HDD` unchanged with warning).
- Replaced slow native `title` tooltip with an **instant styled S.M.A.R.T. hover popover** (`#driveTip`) showing device info, total read/written (TB), power-on hours, power cycles, unsafe shutdowns, media errors, and error log entries.
- Upgraded physical-disk lock to a true kernel **`Global\SSDGentleRefresh_Disk_<N>`** Win32 mutex (`CreateMutexW` with `Local\` fallback) on a dedicated holder thread plus in-process re-entrancy protection.
- Added automatic **S.M.A.R.T. health warnings** before `APPLY` (both confirmation modal and Operation Log).

## v9.12 WebView
- Fixed an HTML5 `<label>` bug on the **Thermal guard** row where two `<input>` elements inside one implicit `<label>` caused clicks to focus the `70 °C` box instead of toggling the switch.
- Status text now shows pure `SLC pause (10 s)...` when the thermal guard is turned off.

## v9.11 WebView
- Added color-coded S.M.A.R.T. health pills (`♥ %`) directly on drive cards.
- Extended NVMe Log Page `0x02` parsing (`tb_read`, `avail_spare_thresh`, `power_cycles`, `unsafe_shutdowns`, `error_log_entries`) and SATA/USB Attr `12`/`231` (non-HDD only).

## v9.10 WebView
- Added native 64-bit Win32 Unicode `copy_to_clipboard()` fixing Copy on WebView2 `about:blank`.
- Fixed progress bar completion so `approx`, `indeterminate`, and successful `TRIM` runs finish cleanly at `100.0 %` (and cancelled/failed `TRIM` shows `0.0 %`).
- Persisted `theme` (`dark`/`light`) in `ssd_gentle_refresh_config.json`, fixed `OneDrive` subfolder skipping, hardened CSV/PNG/`.jsonl`/`queue.json` validation, and removed 3 shadowed duplicate helper definitions.

## v9.9 WebView
- Universal SSD Support Pack: `SSD` vs `HDD` (`SeekPenalty(7)`), NVMe health metrics, SATA SMART (`SMART_RCV_DRIVE_DATA` / `ATA_PASS_THROUGH`), USB `SAT-16 (0x85)`, `3×2` quick profiles (`Gen3`, `SATA`), and read-only **`Diag`** modal report.

## v9.8 WebView
- Added `PCIe Gen3/4/5` badges (`SetupAPI` + `CfgMgr32`, no Admin required) and fixed missing temperatures on drives such as Kingston KC3000 / Phison E18 via NVMe Log Page `0x02` fallback.

## v9.7 WebView
- Full live **`CS | EN`** bilingual switcher (`I18N`), typed `InsufficientSpaceError`, bilingual readmes.

## v9.6 WebView
- Persistent interactive `DRY-RUN -> APPLY` queue, NVMe thermal guard (`70 °C`, `10 °C` hysteresis), disk lock, `Compare CSV`, graph X-zoom, custom profiles, `Auto` threshold probe, optional `Auto-TRIM`.

## v9.2 – v9.5 WebView
- Modern offline Edge WebView2 GUI over the audited v8.6 Win32/NTFS engine, `DRY-RUN -> APPLY` queue, percentage progress bar + ETA + TBW bar, NVMe temps, and `4Kn`/`512e` badges.

## v6.0 – v8.6 GUI
- Original `tkinter` releases establishing `FILE_FLAG_NO_BUFFERING` reads, `P5` detection, Anti-jitter, `v6 Safe Replace` (`ReplaceFileW` + SHA-256), `v7` NTFS Defrag API (`FSCTL_MOVE_FILE`), TBW cap, 32 GiB / 10s SLC cooldown, and B1–B11 audit fixes.
