# SSD Gentle Refresh v11.3

## Release verification on Windows

| Check | Result | Scope |
| --- | --- | --- |
| Python regression suite | 435 passed | Includes 26 tests in [test_windows113.py](../tests/test_windows113.py). |
| WebView2 | 421 checks passed | Mock backend, including system volume visibility and restore point defaults. |
| Czech and English dialogs | Passed | Simulated system drive, continue with or without a point, cancel and switch to a data volume. |
| File survey | Passed | Real temporary file, simulated 60% SMART report. |
| Startup | Passed | A temporary copy of the packaged executable returned v11.3 in probe mode. |
| PowerShell | Five commands parsed | Syntax only. No live restore point or Windows repair. |

During local development an isolated WebView2 run stalled. A bounded rerun and the release checkout run completed successfully. The cause of the stall was not established.

The tests cover wear thresholds, conflicting health readings, media errors, a volume change, pre-check failures, post-check warnings, point identity, cancellation and explicit continuation after point failure. Command results and NTFS moves were simulated. No live Windows volume refresh, elevated system integrity run, real restore point, rollback or WinRE boot was performed. These checks do not establish that a specific machine can recover.

## Check the downloaded binary

Use the release attachment, its checksum and the [release notes](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v11.3). The executable is unsigned. The GitHub Actions build is a separate build and can have a different file hash.

```powershell
Get-FileHash .\SSDGentleRefresh_v11.3.exe -Algorithm SHA256
gh release verify-asset v11.3 .\SSDGentleRefresh_v11.3.exe --repo Tarkin94-a11y/ssd-gentle-refresh
```

GitHub CLI is optional. The application's own update check uses public release metadata.
