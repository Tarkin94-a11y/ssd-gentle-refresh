<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selective cold-data refresh tool for NVMe / SATA / USB SSDs on Windows 10/11</strong><br />
  Measures file read speeds outside Windows RAM cache and refreshes only degraded files — saving TBW and preserving TRIM.
</p>

<p align="center">
  <a href="README_CS.md">Česká verze (Czech README)</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_EN.txt">Technical Spec</a> ·
  <a href="SECURITY.md">Security</a>
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-9.19.6_WebView-0ea5e9" />
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/network-offline_by_default-10b981" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green" />
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Support_me-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Donate-00457C?logo=paypal&logoColor=white" /></a>
</p>

---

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

Screenshots use illustrative data.

## v9.19.6 WebView

- **Scan recommendations** let you select recommended files, select all slow files or dismiss the review. Refresh requires confirmation. Recommendations require a retest and AVG below 60% or P5 below 36% of the AVG threshold. Busy samples are excluded.
- **NTFS heatmap** supports 512, 2,048 and 8,192 regions with wheel zoom. Explore minimum speed, maximum block read time, age since file modification, slow block fraction, refreshed files, read errors and file AVG change. Locations reflect the original scan. Legacy scans retain the 512-region speed map.
- **Refresh results** compare matched AVG and P5 readings, slow block counts, bytes in faster, stable (±5%) and slower files, writes and temperature. Replace uses temporary copy read-back for the second measurement. Optional 24-hour, 7-day and reboot checks appear alongside the originating refresh in History.
- **SSD Lab → Settings** offers two optional write guards. Skip a file after two gains below 10% for the same volume, path, size and modification time. Stop a run when the median gain of the last ten verified refreshes falls below 10%.
- **SSD Lab → Updates** checks releases on request. Install a current GitHub CLI under Program Files\GitHub CLI or LocalAppData\Programs\GitHub CLI and sign in with access to this repository. The app runs gh release verify-asset before saving a new executable beside the original. Close the app and launch the new version. Launch the original to roll back. Both use the same local data folder. Operation is offline by default.

Includes editable v1–v3 presets, locked v4 safeguards, reset, seven exclusion groups and simplified EZ. EZ checks the Windows volume and selects v4 for the system, v1 for data or the applicable data queue method.

---

## Why SSD Gentle Refresh?

Over time, electrical charge in rarely rewritten NAND flash cells is commonly hypothesized to drift (*data retention loss*), increasing ECC work and lowering read throughput. Note that this tool measures **observed `ReadFile` throughput** directly via `FILE_FLAG_NO_BUFFERING` — low speed alone cannot prove the physical NAND cause or cell placement. Unlike whole-disk tools that blindly rewrite every sector (including free space), **SSD Gentle Refresh**:

- **Bypasses Windows RAM cache** (`FILE_FLAG_NO_BUFFERING` + aligned `VirtualAlloc` buffers) to measure real drive throughput.
- **Refreshes only genuinely slow files** (average speed or `P5` tail drop below threshold, with Anti-jitter confirmation) — protecting TBW.
- **Supports live `C:\` system drives** via `v2 System Hybrid` (NTFS `FSCTL_MOVE_FILE` Defrag API for OS/locked files, `v1 Safe Replace` with `.tmp` + SHA-256 + `ReplaceFileW` for regular data).
- **Never rewrites free space** and keeps TRIM / FTL mapping healthy (with optional `TRIM (defrag /L)` and `Auto-TRIM`).
- Offline by default. GitHub access is opt-in through SSD Lab.

---

## Key Features (v9.19.6 WebView)

- **Intuitive `v1–v4` Refresh Methods & Moved `System Safe` (v9.19.2)**:
  - Renumbered the Method dropdown cleanly to **`v1 Safe Replace`** (`replace`), **`v2 System Hybrid`** (`hybrid`), **`v3 Pure NTFS Move`** (`move`), and **`v4 System Safe`** (`safe`).
  - Use v4 with all seven exclusion groups and a completed Scan for the Windows volume.
- **Diagnostics-Only UI Lock & Renamed Labels (v9.19.1)**:
  - Enabling **`Diagnostics only`** in `SSD Lab → Settings` now visibly disables and greys out **`Refresh`**, **`TRIM (defrag /L)`**, **`Auto-TRIM`**, and **`+ TMP` / `+ BAK`** (plus highlights `SSD Lab · Read only` in amber, switches back to **`Scan`**, and keeps the lock active even after a `Scan` completes).
  - UI labels renamed from `DRY-RUN` / `APPLY` to **`Scan`** / **`Refresh`** in both `CS` and `EN` (internal config/DB/JSONL machine keys stay untouched for backward compatibility).
- **SSD Lab + Dedicated Heatmap Tab (v9.19)** — full details & screenshots in [`CHANGELOG.md`](CHANGELOG.md):
  - **Adaptive Speed Threshold** (5 file-size classes, auto-calibrated at 50% of 75th percentile after 5 valid samples) and **Slowdown Score (0–100)** combining AVG, P5, worst block, slow-block ratio, history delta, retest, load, and temperature.
  - **Selective Block Refresh *(experimental)*** — moves only confirmed slow cluster ranges via `NTFS Move` (full-file SHA-256 verification before move).
  - **512-Region NTFS Heatmap Tab** (moved right next to *Measurement Graph*!) — logical cluster map, color legend, region/path filtering (`Enter`), per-file trend view, and standalone HTML report export.
  - **SQLite Performance History** (`sgr20.sqlite`) — per-SSD & per-file history, run/SSD comparison, repeat-refresh cooldown interval, and zero-gain detection.
  - **Delayed Verification** — automatic re-check after `24 h`, `7 days`, and optionally after reboot (with SHA-256 verification).
  - **System Safe Mode** (strict `NTFS Move` only, mandatory SHA-256, Anti-jitter, thermal & SMART guards, no auto-fallback to `Replace`) + **Custom Exclusions** (`*.vhdx`, `*.pst`, folders, masks).
  - **Disk Load Guard**, **SMART Before / After / Delta** (program writes vs device Host Writes GiB, BitLocker status), **Transactional Journal & Crash Recovery** (`SSD Lab → Recovery`), **Rate Limit (MB/s)**, **Background I/O Priority**, **Pause on Battery**, **Scheduled DRY-RUN**, **Diagnostics-Only Mode**, and **Pre-APPLY Write/Time Estimates**.
  - **Post-Replace Destination Verification & Backup-Dir Exclusion**: closes the v9.18 `changed_temp`, `retry_changed_temp`, `recovery_before_check`, `short_write`, `partial_scan_child_stat`, and `backup_not_scan_target` findings.
- **Isolated Backup & Handle-Bound Cleanup (v9.18)**:
  - `ReplaceFileW` stores its backup inside an exclusive per-operation subdirectory (`.ssdrefresh.bak.<pid>.<hex8>\backup.ssdrefresh.bak`) created via `os.mkdir` with retry on collision; metadata (`GetFileInformationByHandle`) and primary-stream **SHA-256** are verified under `GENERIC_READ | DELETE` + `FILE_SHARE_READ`, and deletion uses `SetFileInformationByHandle(FileDispositionInfo)` on that **exact same handle** before `CloseHandle` (no close-then-delete window, never falls back to `os.remove`); `1176`/`1177` recovery collisions preserve the verified `.tmp`; bytes written before any conflict/error count toward TBW in one `finally` block; incomplete scans preserve the saved queue even when partial hits exist; manual/auto `TRIM` thread-start failures cleanly release locks and restore idle state.
- **Cryptographic Audit Closure (v9.17)**:
  - Post-`ReplaceFileW` `.ssdrefresh.bak` backup is verified via **SHA-256** under a `FILE_SHARE_READ` handle before removal; `unknown`/`missing` state or mismatch keeps both versions and raises `ReplaceConflictError` (`conflict_post_replace`); `1176`/`1177` recovery uses `os.rename` (never overwrites a newly created file); single-lock worker & `TRIM` publication checking `_closing` (while `_shutdown_graceful` also waits on `_starting`); unreadable child directories are tracked to protect saved queues.
- **Audit Closure (v9.16)**:
  - Atomic unique backup (`lpBackupFileName`) in `ReplaceFileW` preserves even last-nanosecond concurrent edits on disk and reports conflict; `ERROR_FILE_EXISTS = 80` defined; cluster-aligned TBW check on direct `NTFS Move`; folder-mount volume guard blocks host-drive `Move`/`TRIM`/telemetry; `_closing` re-check under lock + deferred close while worker alive; fixed partial `Move` cooldown double-count; propagated root `os.scandir` errors to protect saved queues.
- **Hardened Data-Loss & Regression Fixes (v9.15)**:
  - Unique per-attempt `.tmp` filenames created strictly with `CREATE_NEW` (never overwrites or deletes pre-existing `.ssdrefresh.tmp` recovery copies); full source identity/size/`mtime_ns`/`st_nlink`/Stop re-verification before every `ReplaceFileW` retry.
  - Strict TBW budget re-check before `hybrid` → `NTFS Move` fallback, separated post-Replace `lstat` accounting, unified volume resolution (`real_root` / `final_target`) across lock/telemetry/Move/`Auto-TRIM`, mid-file SLC/thermal pauses on huge files, preserved saved target paths on UI startup, protected queue on `OneDrive` skip or scan errors, `_shutdown_done` kept false while worker is alive, and `OverflowError` guards before locking.
- **Audited Cross-Controller Engine (v9.14)**:
  - Full 4-agent stability & compatibility audit across NVMe, SATA, USB bridges, Storage Spaces/spanned volumes, `ReFS` / `exFAT` / `FAT32`, and multi-instance Windows runs (`Global\SSDGentleRefresh_Disk_<N>` mutex with least-privilege DACL + `OpenMutexW`).
  - Safe `hybrid` → `v1 Replace` degradation without Admin or on non-NTFS volumes, automatic read-only install fallback to `%LOCALAPPDATA%\SSDGentleRefresh`, isolated per-PID WebView2 profiles, and clear `MessageBoxW` prompt if WebView2 Runtime is missing.

- **`EZ | Pro` Mode Switcher** (persisted in `ssd_gentle_refresh_config.json`):
  - **EZ** shows the target, automatic method, progress and results.
  - **Pro** includes switches, profiles, charts, heatmap and SSD Lab.
- **Live Drive Cards & Instant S.M.A.R.T. Popover**:
  - `OS`, `NVMe` / `SATA` / `USB`, `HDD` warning, `PCIe Gen3/4/5`, `4Kn`/`512e`/`512n` alignment, live temperatures, and color-coded health pill (`♥ %`).
  - Hovering opens an instant styled popover showing **total read / total written (TB)**, wear %, spare % & threshold, power-on hours, power cycles, unsafe shutdowns, media errors, and error log entries.
  - Read-only **`Diag`** modal report with exact Win32 probe results and copy button.
- **Persistent Interactive `DRY-RUN -> APPLY` Queue**: filter, sort, select/deselect items, and refresh without scanning twice.
- **Hardware Safety Guards**:
  - Regular **10s SLC cooldown pause every 32 GiB** (always active independently of the thermal guard).
  - Toggleable **NVMe thermal guard** (default `70 °C`, `10 °C` hysteresis).
  - Kernel **`Global\SSDGentleRefresh_Disk_<N>`** Win32 mutex preventing concurrent runs on the same physical SSD.
  - Automatic **S.M.A.R.T. warnings** before `APPLY` (`crit_warning`, `media_errors`, low spare, or health `< 70%`).
- **Bilingual `CS | EN` Live Switcher** + Fluent **Dark / Light** theme (both persisted locally).
- **Interactive HTML5 Canvas Graph**: wheel/drag zoom, Baseline CSV comparison, CSV & PNG export, click point → reveal in Explorer.
- **Native Win32 Clipboard** (`CF_UNICODETEXT`) for reliable log/diagnostic copying inside WebView2.

---

## Quick Start

### Option A — Prebuilt Windows EXE (Releases)
1. Download `SSDGentleRefresh_v9.19.6.exe` from the [Releases](../../releases) page.
2. *(Optional)* Verify the SHA-256 checksum against the attached `.sha256` file.
3. Because the binary is currently unsigned, Windows SmartScreen may show *"Windows protected your PC"*: click **More info → Run anyway**. See [`SECURITY.md`](SECURITY.md) for details.
4. Keep the default **`DRY-RUN (read)`** mode first to inspect slow files safely before switching to **`APPLY`**.

### Option B — Run from Source (No SmartScreen warning)
Requirements: Windows 10/11 (64-bit) with Edge WebView2 Runtime, Python 3.11+.

```powershell
git clone https://github.com/Tarkin94-a11y/ssd-gentle-refresh.git
cd ssd-gentle-refresh
pip install -r requirements.txt
pythonw src\ssd_gentle_refresh_v9.19.6_webview.py
```

### Build `.exe` Locally
Run `build.bat` (outputs `dist\SSDGentleRefresh_v9.19.6.exe`), or inspect the automated GitHub Actions build workflow in [`.github/workflows/build-windows.yml`](.github/workflows/build-windows.yml).

---

## Important Limitations
- Even with Administrator privileges, live `C:\` cannot move `pagefile.sys`, `hiberfil.sys`, `swapfile.sys`, NTFS metadata (`$MFT`, `$LogFile`, `$Boot`), VSS snapshots, resident mini-files, compressed/sparse/EFS files, or the EFI partition.
- SATA `TBW`/`TBR` (SMART Attr `241`/`242`) are intentionally not guessed because vendor LBA units vary; NVMe `Log Page 0x02` is standardized and reported directly.
- Post-refresh speeds measured immediately may partially reflect SLC/DRAM cache — verify steady-state speed with a follow-up `DRY-RUN` after `TRIM` and a reboot.
- **Always keep backups of important data before running `APPLY`.**

---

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
