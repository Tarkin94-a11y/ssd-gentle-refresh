<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selective cold-data refresh tool for NVMe / SATA / USB SSDs on Windows 10/11</strong><br />
  Measure file read speeds, select slow files and compare results before and after refresh.
</p>

<p align="center">
  <a href="README_CS.md">Česká verze (Czech README)</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_EN.txt">Technical Spec</a> ·
  <a href="SECURITY.md">Security</a>
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-10.1_WebView-0ea5e9" />
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/network-offline_by_default-10b981" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green" />
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Support_me-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Donate-00457C?logo=paypal&logoColor=white" /></a>
</p>

**[Download for Windows x64 · v10.1](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v10.1)**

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

## v10.1 · Latency and LBA map

Open **Pro → SSD Lab → Latency and LBA**. Run a fresh Scan after upgrading. The latest snapshots of each kind are kept in memory until replaced or the app exits.

1. **Files.** A regular Scan plots block read times in 12 buckets from ≤0.25 to >256 ms. Background load can also increase latency. Compare runs with the same block size.
2. **LBA map.** Each of 512 cells shows the maximum observed latency in that region. Grey means unmeasured. Logical block addresses do not identify physical NAND locations.
3. **File lookup.** Enable History and map, run a file Scan, then click a cell or enter an LBA to see ranges, paths and offsets on ordinary single-partition NTFS volumes. Only measured files from the last Scan are indexed, up to 100,000 extents and 100 matches per lookup. Rescan after moves, refresh or partition changes.
4. **Adaptive block size.** Enable it in Settings. Auto next to the file threshold now also chooses a 1–16 MiB block based on the suggested speed. Rescan after changing it. Whole-device Auto independently times three reads at the start of the device and fixes one block size for the pass.
5. **Whole disk.** Run as administrator, select a drive root such as D:\ and check the disk number and size before confirming. The read-only test covers the entire device including other partitions and free space. It never writes sectors or adds items to the refresh queue. Requires a local volume with one disk extent. Stops on a read error. This may take hours, so monitor temperature. Back up first if the drive shows signs of failure.
6. **Before and after.** The paired histogram includes only SHA-256 verified files with matching read counts from the last refresh. V1 compares source and copy verification reads. Move compares reads before and after relocation. Caching can affect immediate results.
7. **Automatic retests.** Enable Retest slow blocks in Settings to read full blocks below the manual MB/s threshold twice more and use the median. Off by default. Selective mode keeps its own checks. Whole-device reads have a separate retry threshold, initially 20 ms.

### Verification for v10.1

325 Python tests and 314 WebView2 checks passed. An isolated NTFS VHDX passed 15 V1–V4 scenarios and an additional diagnostics scenario covering LBA lookup, rereads, a full 1.5 GiB scan and a test file integrity check. Successful V4 scenarios used simulated SMART. Live Windows system SSD refresh, actual restart and power loss were outside the test scope.

## Saved queue handling

Run a fresh Scan after upgrading from 10.0. Check the selection before applying a saved queue, especially after restarting.

- V1–V4 check file and volume identity. A substituted file is skipped even if size and modification time match. Rescan if required identifiers are missing.
- Selection changes are blocked during startup. A changed queue version requires a new confirmation.
- Failed saves block queue operations and attempt to quarantine the previous queue with a .stale extension. Resolve the storage error and rescan. If the rename also fails, restarting can reload an older selection.
- Reloading preserves measurement timestamps. Refresh requires a valid method.

## Account-free updates

In Pro mode open **SSD Lab → Updates → Check version**. The app reads the latest public stable release and release notes from GitHub over HTTPS. No GitHub CLI, account or token is required. To upgrade from 9.19.11 or earlier, download the 10.1 executable manually from [Releases](../../releases).

- **Check at startup** is off by default. The switch on the Updates tab saves immediately. When enabled the app checks metadata at launch. Executables are downloaded only on request.
- **Not now** dismisses the notice. **Skip version** suppresses automatic notifications for that version. Manual checks still show it.
- **Download and verify** checks release immutability, file name, URL, size and SHA-256 against GitHub API metadata. It saves the new EXE beside the original. Close the old version before starting the new one. The app never launches or overwrites executables automatically.
- Downloads are disabled during jobs and in diagnostics-only mode. Anonymous checks cannot see private releases even if your browser is signed in. If authorized, download the EXE from Releases manually in that case.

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

Windows 10/11 x64, WebView2 Runtime and Python 3.11+ for source builds. [Published releases](../../releases) may differ from main. For 10.1 use this source tree or a matching release.

From the project root in PowerShell run

~~~powershell
python -m pip install -r requirements.txt
pythonw .\src\ssd_gentle_refresh_v10.1_webview.py
~~~

**build.bat** produces **dist/SSDGentleRefresh_v10.1.exe**. See the [security policy](SECURITY.md).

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
python -X utf8 tests/test_audit100.py
python -X utf8 tests/test_diagnostics.py
python -X utf8 tests/test_ui_100.py
~~~

## Screenshots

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
