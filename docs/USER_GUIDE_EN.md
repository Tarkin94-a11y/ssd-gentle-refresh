# SSD Gentle Refresh · User guide

[Wizard v13](GUIDE_13_EN.md) · [Český průvodce](GUIDE_13_CS.md)

[Version 12 step-by-step guide](GUIDE_12_EN.md) · [Český návod](GUIDE_12_CS.md)

[Overview](../README.md) · [Czech documentation](../README_CS.md)

## v11.3.2 · Queue consistency and scan temperature protection

**Before refreshing**, check the selected files. If you change **System folders** or **Minimum size** after a Scan, restore the original settings or run a new Scan. A queue created with a different value for either setting is blocked before writing. This also applies when switching methods changes a preset.

- **Queue selection.** Rapid changes are saved in order. The backend rejects outdated edits, removals and clears. Refresh waits for a consistent selection. If you see the saving message, retry when saving finishes.
- **File scope.** The System folders hint now lists the folders it controls. Program Files remains included even with this option off, so installed games remain discoverable.
- **Thermal guard.** With the guard enabled and a temperature sensor available, regular file Scan checks temperature before and during reads. At the limit it pauses until the drive cools 10 °C below the limit. Stop remains available. A 15-minute timeout or loss of telemetry during cooling stops the run. The summary shows the highest sampled temperature when available. Separate SSD Lab tests and Scan all files keep their own rules.
- **V4 and SMART.** A final SMART alarm or incomplete telemetry now flags the result and prevents publishing a clean V4 queue. Inspect the log, check the drive and repeat the Scan. A missing reading alone does not create a persistent hardware alarm.
- **V1 and Auto-TRIM.** A run with recorded file errors no longer starts automatic TRIM. Check the log before proceeding.
- **V4 Full.** A blank or zero value in the disabled speed field no longer blocks analysis. Minimum size, exclusions, history and the write budget still apply. Start Full analysis manually. For scheduled scans select the selective scope. An invalid Full schedule is rejected and a failed launch no longer advances the due date.

## 11.3.1 · Updates

Check for updates in SSD Lab. The buttons appear above the collapsed notes. In older versions, use the outer scrollbar on the right to reach them. [Screenshots and installation](../CHANGELOG.md)

## 11.3 · [Windows checks and SMART policy](GUIDE_11_3_EN.md)

## 11.2 · [V4 Full and read-only scans](GUIDE_11_2_EN.md)

[Testing and limitations](TESTS_11_2_EN.md)

## 11.1 · Stable shortcuts and in-place updates

Run v11.1 as a standard user from your existing application folder. Select **Create or update desktop shortcut**, then **Create and launch stable copy**. The shortcut points to SSDGentleRefresh.exe in the same folder. Install subsequent releases via **Updates → Update now**. Startup checks, automatic downloads and installation on exit are optional and off by default.

**Upgrading from v11.0 or earlier** requires starting the downloaded v11.1 manually once. Select the shortcut option to update your desktop link.

---

## First run

**Start with Scan.** It reads the selected drive or folder without rewriting the files under test. The app can save settings, history and the queue. **Diagnostics only** blocks both Refresh and TRIM.

1. Choose a folder and run **Scan**. Start with a small folder of backed-up files.
2. Review average read speed (AVG) and the fifth percentile (P5) in the chart and heatmap. A low P5 can reveal slow portions of a file. Repeat the measurement with less background activity.
3. Select recommended files or all slow files. Check the method, queue and write budget in GiB before confirming **Refresh**.
4. Compare the result with a later Scan. SSD caching can affect readings immediately after writes.

**Back up important data before refreshing.** If you see read errors or SMART warnings, protect your data and check the drive first. V4 Full includes fast files and may substantially increase writes. Speed reporting is optional in V4 Full.

## Choosing a method

**EZ** detects the Windows volume and selects V4 for the system, V1 for data or the applicable data queue method. In **Pro**, selecting a method sets its switches. You can adjust V1–V3. V4 locks its safeguards.

| Method | Operation | Considerations |
|---|---|---|
| **V1 · Safe Replace** | Creates a temporary copy, verifies SHA-256 and swaps files with ReplaceFileW. | Requires space for a copy. Checks content and metadata before deleting the backup. |
| **V2 · System Hybrid** | Selects V1 or NTFS Move per file based on path and hard links. | System items do not fall back to V1 when Move is unavailable. Optional fallback to Move for regular files. |
| **V3 · Pure NTFS Move** | Relocates clusters within the volume without creating a backup copy. | Requires administrator rights and local NTFS. SHA verification defaults to on. |
| **V4 · System Safe** | Requires a completed protected Scan of the same volume and uses Move with fixed safeguards. | Some files remain unavailable on a running system. |

## 11.0 · A simpler Pro sidebar

Pick V1–V4 from one row and select **How it works** for method details. Sections remember their expanded state and show active option counts. Locks mark fixed settings. Choose V4 before scanning.

**Updates** next to **Defaults** opens SSD Lab and checks for a newer version immediately. Downloading requires a separate click. The graph, heatmap, queue and other tabs stay in their original positions.

## 10.4 · Scan multiple game folders

Open **Game mode…** on the main screen or **SSD Lab → Games**. Select games or add folders on the same volume. Choose **Apply selection**, then **Game Scan**. When the target field shows a common parent, only the selected folders are scanned.

- Enable **Archives only** on the main screen. The extension filter includes .dat and .bin files. Review the queue before refreshing.
- Selections are saved locally. Known saves, settings and mods are excluded by default. V4 keeps these exclusions enabled.
- Running game and launcher checks are optional for scans and mandatory for refresh. Run a new Game Scan after changing folders or filters. Quick Scan does not create a refresh queue.

Back up important files and close games, clients and updates before refreshing. Use Diagnostics only for an initial scan.

## 10.3 · How EZ chooses a threshold

Select a drive or folder and check the link, threshold and method in EZ. Scan and Quick Scan use the same starting threshold for the resolved volume. System volumes retain V4 safeguards and the 4 MiB minimum. Higher thresholds may flag more files. Rescan and review the queue before refreshing.

### Updating and missing icons

If updating from 10.2 fails, download 11.3.2 manually from GitHub Releases into a local folder outside OneDrive. Compare the output of Get-FileHash .\SSDGentleRefresh_v11.3.2.exe with the supplied SHA-256. For access errors or missing icons, check local availability, permissions and Windows Security protection history. Do not run a flagged or mismatched file or disable protection.

In versions 10.3 through 11.0, SSD Lab saves future updates to %LOCALAPPDATA%\SSDGentleRefresh\Updates, checks size and SHA-256 again on disk and never runs or overwrites the EXE. Portable settings and history remain in the original folder. Close the old version and place the verified file in that same local folder to keep them. Back up the entire application data folder before moving from OneDrive.

## 10.2 · Choosing what to refresh

[Pro workspace and SSD Lab screenshots](../README.md#screenshots)

Select a drive in Pro. A check mark identifies the speed profile matched to the current PCIe generation. Disable automatic profiles in SSD Lab if preferred. Use Quick Scan to sample files and a regular Scan to create a refresh queue.

- **Age and files** groups files by age, explains possible slowdowns and offers per-file latency charts with block rereads.
- **Latency and LBA** adds device sampling. **Coverage** tracks bytes read and can resume interrupted Full passes.
- **Budget** proposes a selection based on estimated read time saved and write volume.
- **Games** selects game folders with archive filters and common save and mod exclusions.
- **Connection** shows reported link speed, width, firmware and volume information.
- **Results V1–V4** compares verified refreshes and estimates one sequential read. **Schedule** adds 30, 90 and 180 day checks.

[Read the complete guide](GUIDE_10_4_EN.md) or open SSD Lab → Help.

### Verification for 11.1

380 Python tests and 400 WebView2 checks passed. See the [test report in Czech](TESTS_11_1_CS.md).

## Saved queue handling

Run a fresh Scan after upgrading from 10.0. Check the selection before applying a saved queue, especially after restarting.

- V1–V4 check file and volume identity. A substituted file is skipped even if size and modification time match. Rescan if required identifiers are missing.
- Selection changes are blocked during startup. A changed queue version requires a new confirmation.
- Failed saves block queue operations and attempt to quarantine the previous queue with a .stale extension. Resolve the storage error and rescan. If the rename also fails, restarting can reload an older selection.
- Reloading preserves measurement timestamps. Refresh requires a valid method.

## Account-free updates

Open **Updates** in Pro. The app checks GitHub without an account or GitHub CLI. In v10.4 use **SSD Lab → Updates → Check version**.

- **Download and verify only** saves a versioned EXE in %LOCALAPPDATA%\SSDGentleRefresh\Updates. Launch portable copies manually.
- **Update now** replaces the stable EXE after closing the application. You can keep a backup and restart the app. Installation requires internet access, a writable folder and a standard user session.
- Enable startup checks, automatic download and installation on exit in sequence. Jobs and diagnostics-only mode block installation. [Full instructions and rollback](GUIDE_11_1_EN.md).


## V4 requirements

- Select **V4 System Safe** in the method list and run a fresh **Scan** after upgrading. V4 queues from 9.19.9 and earlier are rejected. Run as administrator for Refresh. Check the volume, disk number, Scan age, temperature, selected files and upper estimate against the write limit before confirming. Selective moves may write less.
- Below 24 hours the standard workflow applies. Between 24 and 72 hours the input SHA pass also checks speed and removes fast files from the queue. Partial operations use resume checks. Selective ranges are confirmed individually. Repeat Scan after 72 hours or if the timestamp is invalid.
- Before a system volume refresh the app checks for processes associated with updates, installers and driver servicing. If detected or unavailable, defer, check again or choose **Data only**. Only single-link files under Users outside AppData are eligible in that mode. Remaining candidates stay queued. Process detection is a heuristic and maintenance can start later.
- V4 requires local NTFS with a drive letter, volume GUID and one physical disk. It enforces Move, SHA-256, cluster checks, exclusions and a 70 °C limit. Auto-TRIM stays off even when enabled in SSD Lab. Temporary sharing violations are retried once before relocation. Unavailable queued files can be processed later.
- A V4 SMART alert or serious media error records a hold on V1–V4 Refresh for that volume in the local database. Back up data and investigate disk health first. A successful fresh V4 Scan with satisfactory telemetry clears the hold. Scope is the volume GUID and this database. Manual TRIM remains separate.
- Enable **Verify after reboot** independently in SSD Lab for future SHA-verified files. Open the app after restarting and leave it running. The scheduler checks estimated boot time every minute with a two-minute tolerance. It measures read speed, validates SHA and records results in the database. Manual verification may process future checks early.
- V4 and HTML reports include SHA-verified file and byte counts, matched clusters, mapping failures, peak sampled temperature, changes in health and media errors, and incomplete verification. A dash indicates missing data. Results describe logical NTFS moves.

## Moves and resume

- **V2–V4 moves** check file and volume identity and enforce the remaining write budget before each request. Confirmed SHA mismatches and serious read errors stop further writes and automatic TRIM.
- **V3** retries temporarily locked files, prefers contiguous space and checks destination clusters by default. You can toggle all three options. The report shows fragment counts before and after relocation.
- **After interruption**, the app checks file identity, input SHA and the current NTFS map. If they match, it resumes the remaining ranges. Rescan older queues that lack file IDs.
- **Pending verification** means the move has already taken place. Use **Finish verification** in SSD Lab to check the content without moving it again.

The budget tracks logical operations requested by the app. Cluster verification checks NTFS locations. The SSD controls physical placement in NAND. A slow read alone does not establish memory degradation.

## Installation and build

Windows 10/11 x64, WebView2 Runtime and Python 3.11+ for source builds.

From the project root in PowerShell run

~~~powershell
python -m pip install -r requirements.txt
pythonw .\src\ssd_gentle_refresh_v11.3.2_webview.py
~~~

**build.bat** produces **dist/SSDGentleRefresh_v11.3.2.exe**. See the [security policy](../SECURITY.md).

## Run the tests

Run the suites from the repository root

~~~powershell
python -X utf8 tests/test_v100.py
python -X utf8 tests/test_hybrid_100.py
python -X utf8 tests/test_move_100.py
python -X utf8 tests/test_v4.py
python -X utf8 tests/test_compat.py
python -X utf8 tests/test_fix11.py
python -X utf8 tests/test_updates.py
python -X utf8 tests/test_self_update.py
python -X utf8 tests/test_audit100.py
python -X utf8 tests/test_diagnostics.py
python -X utf8 tests/test_analytics.py
python -X utf8 tests/test_games_104.py
python -X utf8 tests/test_layout11.py
python -X utf8 tests/test_ui_100.py
~~~
