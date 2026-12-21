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
  <img alt="Version" src="https://img.shields.io/badge/version-9.19.9_WebView-0ea5e9" />
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/network-offline_by_default-10b981" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green" />
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Support_me-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Donate-00457C?logo=paypal&logoColor=white" /></a>
</p>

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
| **V4 · System Safe** | Requires a completed protected Scan of the same volume and uses Move with fixed safeguards. | Dedicated V4 review is pending. Some files remain unavailable on a running system. |

## Changes in 9.19.9

- **V2–V4 moves** check file and volume identity and enforce the remaining write budget before each request. Confirmed SHA mismatches and serious read errors stop further writes and automatic TRIM.
- **V3** retries temporarily locked files, prefers contiguous space and checks destination clusters by default. You can toggle all three options. The report shows fragment counts before and after relocation.
- **After interruption**, the app checks file identity, input SHA and the current NTFS map. If they match, it resumes the remaining ranges. Rescan older queues that lack file IDs.
- **Pending verification** means the move has already taken place. Use **Finish verification** in SSD Lab to check the content without moving it again.

The budget tracks logical operations requested by the app. Cluster verification checks NTFS locations. The SSD controls physical placement in NAND. A slow read alone does not establish memory degradation.

## Installation and build

Windows 10/11 x64, WebView2 Runtime and Python 3.11+ for source builds. [Published releases](../../releases) may differ from main. For 9.19.9 use this source tree or a matching release.

From the project root in PowerShell run

~~~powershell
python -m pip install -r requirements.txt
pythonw .\src\ssd_gentle_refresh_v9.19.9_webview.py
~~~

**build.bat** produces **dist/SSDGentleRefresh_v9.19.9.exe**. On-demand update checks in SSD Lab use an authenticated GitHub CLI. See the [security policy](SECURITY.md).

## Verification scope

On Windows, 142 regression tests, 30 V2 scenarios, 37 V3 scenarios and 297 interface checks passed. Tests used real temporary files, locks and NTFS allocation maps. Cluster relocation requests were simulated. A live relocation test on an isolated NTFS volume and a dedicated V4 review remain pending.

Run the suites from the repository root

~~~powershell
python -X utf8 tests/test_v9199.py
python -X utf8 tests/test_hybrid_9199.py
python -X utf8 tests/test_move_9199.py
python -X utf8 tests/test_ui_9199.py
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
