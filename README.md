<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selective cold-data refresh tool for NVMe / SATA / USB SSDs on Windows 10/11</strong><br />
  Measure file read speeds, select slow files and compare results before and after refresh.
</p>

<p align="center">
  <strong>Diagnostics</strong> — Quick Scan · SMART monitoring · PCIe link checks · Automatic speed profiles<br />
  <strong>Analysis</strong> — File age · Block latency · LBA heatmaps · Disk coverage · Game libraries<br />
  <strong>Refresh</strong> — V1–V4 methods · Write budget · SHA-256 verification · Temperature limits<br />
  <strong>Results</strong> — Before and after · Estimated time saved · Follow-up checks up to 180 days
</p>

<p align="center">
  <a href="README_CS.md">Česká verze (Czech README)</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_EN.txt">Technical Spec</a> ·
  <a href="SECURITY.md">Security</a>
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-11.1_WebView-0ea5e9" />
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/network-offline_by_default-10b981" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green" />
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Support_me-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Donate-00457C?logo=paypal&logoColor=white" /></a>
</p>

**[Stable download for Windows x64 · v11.1](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v11.1)** · [User guide](docs/GUIDE_11_1_EN.md) · [Test report (Czech)](docs/TESTS_11_1_CS.md)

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

**Back up important data before refreshing.** If you see read errors or SMART warnings, protect your data and check the drive first. Full Refresh skips speed measurements and can substantially increase writes.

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

If updating from 10.2 fails, download 11.1 manually from GitHub Releases into a local folder outside OneDrive. Compare the output of Get-FileHash .\SSDGentleRefresh_v11.1.exe with the supplied SHA-256. For access errors or missing icons, check local availability, permissions and Windows Security protection history. Do not run a flagged or mismatched file or disable protection.

In versions 10.3 through 11.0, SSD Lab saves future updates to %LOCALAPPDATA%\SSDGentleRefresh\Updates, checks size and SHA-256 again on disk and never runs or overwrites the EXE. Portable settings and history remain in the original folder. Close the old version and place the verified file in that same local folder to keep them. Back up the entire application data folder before moving from OneDrive.

## 10.2 · Choosing what to refresh

[12 screenshots and illustrated guide](#screenshots)

Select a drive in Pro. A check mark identifies the speed profile matched to the current PCIe generation. Disable automatic profiles in SSD Lab if preferred. Use Quick Scan to sample files and a regular Scan to create a refresh queue.

- **Age and files** groups files by age, explains possible slowdowns and offers per-file latency charts with block rereads.
- **Latency and LBA** adds device sampling. **Coverage** tracks bytes read and can resume interrupted Full passes.
- **Budget** proposes a selection based on estimated read time saved and write volume.
- **Games** selects game folders with archive filters and common save and mod exclusions.
- **Connection** shows reported link speed, width, firmware and volume information.
- **Results V1–V4** compares verified refreshes and estimates one sequential read. **Schedule** adds 30, 90 and 180 day checks.

[Read the complete guide](docs/GUIDE_10_4_EN.md) or open SSD Lab → Help.

### Verification for 11.1

380 Python tests and 400 WebView2 checks passed. See the [test report in Czech](docs/TESTS_11_1_CS.md).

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
- Enable startup checks, automatic download and installation on exit in sequence. Jobs and diagnostics-only mode block installation. [Full instructions and rollback](docs/GUIDE_11_1_EN.md).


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
pythonw .\src\ssd_gentle_refresh_v11.1_webview.py
~~~

**build.bat** produces **dist/SSDGentleRefresh_v11.1.exe**. See the [security policy](SECURITY.md).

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

## Screenshots

**First launch and updates in v11.1** · simulated data, Czech UI

[![Setup](assets/screenshots/v11.1/Setup.png)](assets/screenshots/v11.1/Setup.png)

[![Updates](assets/screenshots/v11.1/Updates.png)](assets/screenshots/v11.1/Updates.png)

**Pro mode in v11.0 with sample data**

[![Pro v11.0](assets/screenshots/v11.0/pro.png)](assets/screenshots/v11.0/pro.png)

**Game selection in v10.4 with sample data**

[![Game selection in v10.4 with sample data](assets/screenshots/v10.4/game-selection.png)](assets/screenshots/v10.4/game-selection.png)

**Version 10.2** · Czech interface with sample data. Select an image to enlarge it.

[Illustrated PDF in Czech](docs/SSD_Gentle_Refresh_10_2_CS.pdf) · [Release notes](CHANGELOG.md#v102--choosing-what-to-refresh)

| Pro mode | Automatic profile | Connection |
| :---: | :---: | :---: |
| [![Pro mode](assets/screenshots/v10.2/pro.png)](assets/screenshots/v10.2/pro.png) | [![Automatic profile](assets/screenshots/v10.2/profiles.png)](assets/screenshots/v10.2/profiles.png) | [![Connection](assets/screenshots/v10.2/connection.png)](assets/screenshots/v10.2/connection.png) |

| Quick Scan | Games | Age and files |
| :---: | :---: | :---: |
| [![Quick Scan](assets/screenshots/v10.2/quick-scan.png)](assets/screenshots/v10.2/quick-scan.png) | [![Games](assets/screenshots/v10.2/games.png)](assets/screenshots/v10.2/games.png) | [![Age and files](assets/screenshots/v10.2/data-age.png)](assets/screenshots/v10.2/data-age.png) |

| File details | Whole disk | Coverage |
| :---: | :---: | :---: |
| [![File details](assets/screenshots/v10.2/file-detail.png)](assets/screenshots/v10.2/file-detail.png) | [![Whole disk](assets/screenshots/v10.2/whole-drive.png)](assets/screenshots/v10.2/whole-drive.png) | [![Coverage](assets/screenshots/v10.2/coverage.png)](assets/screenshots/v10.2/coverage.png) |

| Budget | Results V1–V4 | Schedule |
| :---: | :---: | :---: |
| [![Budget](assets/screenshots/v10.2/budget.png)](assets/screenshots/v10.2/budget.png) | [![Results V1–V4](assets/screenshots/v10.2/results.png)](assets/screenshots/v10.2/results.png) | [![Schedule](assets/screenshots/v10.2/schedule.png)](assets/screenshots/v10.2/schedule.png) |

<details>
<summary>Additional screenshots from earlier versions</summary>

| Pro Mode (`EN`, measurement graph) | NTFS Heatmap Tab (`CS`) | SSD Lab Settings (`CS`) |
| :---: | :---: | :---: |
| ![Pro Mode Screenshot](assets/screenshot_en_pro.png) | ![Heatmap Screenshot](assets/screenshot_heatmap.png) | ![SSD Lab Settings](assets/screenshot_ssdlab_settings.png) |

| Instant S.M.A.R.T. Hover Popover | SSD Lab History & SMART (`EN`) | EZ Mode (`CS`, dark theme) |
| :---: | :---: | :---: |
| ![SMART Popover Screenshot](assets/screenshot_smart_popover.png) | ![SSD Lab History](assets/screenshot_ssdlab_history.png) | ![EZ Mode Screenshot](assets/screenshot_cs_ez.png) |

| Scan | Refresh | GitHub |
| :---: | :---: | :---: |
| ![Scan](assets/screenshot_recommendations.png) | ![Refresh](assets/screenshot_results.png) | ![GitHub](assets/screenshot_updates.png) |

Screenshots show an earlier version with simulated data.

</details>

## Support the Project

If **SSD Gentle Refresh** saved you time or revived your SSD, you can support future development:
- **Buy me a coffee on [Ko-fi](https://ko-fi.com/tarkin94)** (0% platform fee) or **support via [PayPal.me](https://paypal.me/Tarkin94)** (voluntary one-time tip):
  <br />
  <a href="https://ko-fi.com/tarkin94"><img src="https://img.shields.io/badge/Support_on-Ko--fi-ff5e5b?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Support on Ko-fi" /></a>
  <a href="https://paypal.me/Tarkin94"><img src="https://img.shields.io/badge/Donate_via-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate via PayPal" /></a>
- Star ⭐ this repository and share feedback in [Issues](../../issues).

---

## License

Released under the [MIT License](LICENSE) — Copyright (c) 2026 **Tarkin94-a11y**.
Provided *"as is"* without warranty of any kind.
