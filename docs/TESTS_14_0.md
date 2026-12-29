# v14.0 · Windows verification and release checks

All checks below ran on Windows 11 x64 (`Python 3.13.17`, `PyInstaller 6.22.3`) against the final assembled source and built EXE.

| Check | Result |
|---|---|
| `python tools/assemble.py --check` | Pass (`55232e31a7623c6f487d34619a92d2c6bd5db465ea8ed918b54b096e3fad937c`) |
| `python tools/check_package.py` | Pass (`66 independent imports passed`) |
| `python tools/regression.py --modules` | `642/642` passed |
| `python tools/regression.py` | `642/642` passed |
| `python -X utf8 tests/test_ui_100.py` | `480` WebView2 checks passed |
| `python -X utf8 tools/calibration_scan.py --modules --thermal-test` | Pass (`70 -> 61 -> 60 °C`, simulated temperature, non-AppData `TEMP`) |
| `python -X utf8 tools/calibration_scan.py --thermal-test` | Pass (`70 -> 61 -> 60 °C`, simulated temperature, non-AppData `TEMP`) |
| `python tools/check_package.py dist/SSDGentleRefresh_v14.0.exe` | Pass (`66 independent imports passed`; `v14.0 modules, embedded UI and hidden startup passed`) |
| `python tools/inventory.py` | `76` components and files recorded in `SBOM.cdx.json` and `THIRD_PARTY_NOTICES.zip` |

## Final audit fixes included in v14.0

Compared with the earlier local Phase 8 baseline (`627` tests, see [BASELINE_14.md](BASELINE_14.md) and [AUDIT_14_CS.md](AUDIT_14_CS.md)):

- Added `tests/test_preview14.py` (15 new tests covering selective retest/final SMART, committed CSV/journal reporting errors, pending CSV errors, pre-IO `MOVING` settlement, resumed partial-move budget skip, malformed `due.data` filtering, pause busy/closing/stopping guards, tray rollback, empty volume GUID + hardlink path checks, contiguous-cluster guard across retry halving, mounted system `real_root` stripping, bare drive probing, `lab_find` per-entry `OSError`, and real Win32 `FindFirstFileNameW`/`FindNextFileNameW` enumeration).
- Kept `MoveBudgetExceeded` safety stop (`stopped to protect`) for non-resumed over-allocated moves (`test_hybrid_100.Probe.test_allocation_limit`).
- Updated `test_v100.NativeLab.test_dry_native` to patch `_ez_volume_info` to a non-system volume because `%TEMP%` on Windows typically resides under `AppData\Local\Temp`, which v14.0 intentionally protects from `V1` replacement on the Windows volume.
- Disposed the notification-area tray icon in `app/main.py` on unexpected exit from `webview.start()`.

## Hashes and signing status

- **Assembled Python source (`src/ssd_gentle_refresh_v14.0_webview.py`) SHA-256:** `55232e31a7623c6f487d34619a92d2c6bd5db465ea8ed918b54b096e3fad937c`
- **Portable EXE (`SSDGentleRefresh_v14.0.exe`, `14,358,670` B) SHA-256:** `bd067f8baab0ef78a239ade879773402d69f3df7038e3dc8220b49bfdf83c286`
- **Code signing:** unsigned (`SIGNERS12 = frozenset()`). In-app update installation remains disabled until a trusted publisher fingerprint is configured.

## Notes and limitations

- The thermal hysteresis integration test was executed with a temporary folder outside `AppData\Local\Temp` (matching `.github/workflows/build-windows.yml`) because `AppData` on `C:\` is protected against `V1` replacement.
- No live `APPLY`/`Refresh`/`TRIM` was executed against user drives during release verification. Earlier disposable-VHDX NTFS integration runs (`./tools/ntfs.ps1 -Both`, 13 scenarios per variant) are documented in [AUDIT_14_CS.md](AUDIT_14_CS.md) and [BASELINE_14.md](BASELINE_14.md).
- Tests verify file operations and logical NTFS clusters; physical NAND placement is controlled by SSD firmware.
