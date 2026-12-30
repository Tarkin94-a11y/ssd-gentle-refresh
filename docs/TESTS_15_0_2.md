# SSD Gentle Refresh 15.0.2 • Local verification

The modular application and the generated standalone script each passed the same 675 regression tests on Windows (up from 654 in v15.0.1, adding 21 new regression tests across Issues #8–#11). The embedded interface passed 526 WebView2 checks. All 66 independent imports, the probe and thermal-guard simulations (`probe.py` and `calibration_scan.py --thermal-test`, modular and standalone), the embedded content check, and the packaged hidden startup check passed.

The new regression tests cover:
- **Integrity holds and sparse extents (#8, PR #12):** `load_done_log()` preserving `sha_mismatch` holds, `recheck_maps12()` keeping `done == -2` sticky and handling malformed JSON, and `region_details()` skipping sparse holes/invalid extents.
- **Updater rollback, MOTW and Windows checks (#10, PR #13):** terminating hung `--sgr-restart` processes and detaching confirmed ones, pre-swap `Next.exe` cleanup and pruning, requiring `FILE_NAMED_STREAMS` (`0x00040000`) for `:Zone.Identifier`, Czech `narušení integrity` in `sfc113()`, mixed UTF-16LE/OEM stream decoding in `run113()`, and `$null` defaults in `info113()`.
- **Telemetry and game guard (#11, PR #14):** continuing `_query_nvme_smart_log02()` when `pct_used` is missing, preserving non-empty serials in `_query_ioctl_props()`, catching elevated launchers via `ProcessName`, and normalizing trailing slashes in `game_guard()`.
- **Analytics, diagnostics and read-only maps (#9, PR #15):** non-finite JSON/bad UTF-8 in `get_history()`, range merging in `budget_plan()` and `wizard_summary()`, overflow/non-finite guards in `retention_summary()`, `effectiveness12()`, and `age_summary()`, corrupt JSON handling in `survey_history()`/`lab_trend()`, partial `allocation` dicts and out-of-range timestamps in `x_report_html()`, `XLoad.sample(force=True)`, and `cloud_dir` labeling in `wide_tree()`.

No live system refresh, physical benchmark or TRIM was performed. The executable is unsigned (`SIGNERS12 = frozenset()`).

Standalone script SHA-256 (`src/ssd_gentle_refresh_v15.0.2_webview.py`):

`9744e868bdc731fed2655c437dca3e7cce4b11d0af178a653cacbc7eb3aa0033`

SHA-256 of `SSDGentleRefresh_v15.0.2.exe`:

`7dd7cb782a41cc182fd38e3d67706d7263a532ccd0d422af645ccaf04ca42c2f`
