# Changelog

All notable changes to **SSD Gentle Refresh**. For the full historical technical specification, see [`docs/TECHNICAL_SPEC_EN.txt`](docs/TECHNICAL_SPEC_EN.txt) or [`docs/TECHNICAL_SPEC_CS.txt`](docs/TECHNICAL_SPEC_CS.txt).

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
