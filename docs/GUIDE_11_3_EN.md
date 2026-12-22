# SSD Gentle Refresh v11.3

If your SSD reports **60% remaining life**, a scan can now continue with a warning when wear is the only issue. If you refresh the volume running Windows, you can check Windows before and after the operation and choose whether to create a restore point.

## Windows checks in Pro and EZ

Choose the Windows volume or a folder on it. The app compares volume identifiers, so a separate data partition on the same SSD does not trigger the Windows dialog. In **Pro**, expand **Windows protection** below the measurement controls. Use **Verify integrity** for a standalone check, or **Protection and VSS** to inspect available restore point and storage information. The checks cover the running Windows installation even when you select a small folder.

![Windows protection in Pro with simulated values](../assets/screenshots/v11.3/en/panel.png)

In both modes, review the options before the usual refresh confirmation. **Cancel** lets you inspect the dialog without starting a refresh or requesting a restore point. Checks and point creation require administrator rights. Screenshots use simulated data.

| Option | Default for administrators | What it does |
| --- | --- | --- |
| SFC and DISM before | On | Checks protected files with `sfc /verifyonly` and queries the component store with DISM `/CheckHealth`. An inconclusive or failed selected pre-check stops the refresh. |
| SFC and DISM afterwards | On | Runs the checks again after normal completion for comparison in the results dialog and SSD Lab HTML report. |
| In-depth DISM | Off | Uses `/ScanHealth` to scan the component store instead of checking only for previously recorded corruption. Allow extra time. |
| Check Windows RE | On | Reads recovery environment status with `reagentc /info`. This does not test whether recovery will boot. |
| Create restore point | **Off** | Requests a new point only when selected and the refresh has been confirmed. |

![Optional restore point left unchecked](../assets/screenshots/v11.3/en/offer.png)

## What happens if Windows cannot create a point?

Leave the box unchecked to proceed without a point. If you request one, the app verifies a new sequence number and unique description. It checks for the same point after a normally completed run. Windows may limit creation to one point per 24 hours. If verification fails, **continue without a verified point or cancel**. Waiting five minutes without answering cancels the operation.

Use **Protection settings** to check whether System Protection is enabled. The last point, VSS space used, storage limit and free space appear when available. These values alone cannot confirm protection is active. The app leaves settings and quotas unchanged. **Restore wizard** opens the Windows tool after confirmation and leaves the rollback decision to you.

**Keep an independent backup.** Restore points can help recover system settings and files. They do not back up personal data, an entire drive or its original cluster layout. V4 Full still requires a separate backup confirmation. For encrypted volumes, keep the BitLocker recovery key accessible elsewhere.

## Reading the results

The Windows table compares results before and after the run. `OK` indicates recognized success, `ISSUE` a finding, `UNKNOWN` an unavailable or unrecognized result, `RESTART` a pending restart, and `OFF` a disabled recovery environment. A cancelled run or a safety stop may leave the after column empty. A change does not establish its cause. Checks do not request automatic repairs or rollback. The separate V4 SHA-256 and NTFS allocation checks still apply.

## SMART wear and refresh decisions

Version 11.2 could stop read-only work solely because reported health fell below 70%. The revised policy covers V4 Scan, Quick Scan, Scan all files and logical block diagnostics.

| Estimated remaining life | Read-only scan | File refresh |
| --- | --- | --- |
| 70–100% | Allowed | No wear restriction |
| 30 to below 70% | Warning | Warning |
| 10 to below 30% | Warning | Separate risk confirmation |
| Below 10%, including 0% | Warning | Blocked |

These thresholds are application rules. When both readings exist, the app uses the lower of Health and 100 minus Percentage Used. Critical warnings, media errors, spare depletion, temperature and missing required telemetry are evaluated separately. If a previous V4 alarm remains, check the device first and complete a fresh protected V4 scan. Prioritize data recovery if actual read errors occur.

## Verification and limitations

435 automated tests passed, including 26 new checks, along with 421 WebView2 checks. A file survey read a real temporary file with a simulated 60% SMART reading. The executable passed a startup probe. Restore point operations, elevated Windows integrity results and V4 cluster moves were simulated. This release was not tested by refreshing a live system volume, booting WinRE or rolling Windows back.

## Installing v11.3

From v11.1 or v11.2, use **Updates → Update now** as a standard user. For manual installation, download the EXE and matching SHA-256 file from this release. The Windows executable is unsigned. Compare the hash before running it.

```powershell
Get-FileHash .\SSDGentleRefresh_v11.3.exe -Algorithm SHA256
```

Expected SHA-256 for the release EXE

`b9df25dd1b8e01aeb36a4d52ec6de56016eb555b3726337fafcb828ad9ce41d7`

[Microsoft System Restore](https://support.microsoft.com/en-us/windows/experience/backup-recovery/system-restore) · [Checkpoint-Computer](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/checkpoint-computer?view=powershell-5.1) · [SFC](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/sfc) · [DISM](https://learn.microsoft.com/en-us/powershell/module/dism/repair-windowsimage?view=windowsserver2025-ps) · [REAgentC](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/reagentc-command-line-options?view=windows-11)

[Verification report](TESTS_11_3_EN.md) · [Czech documentation](GUIDE_11_3_CS.md)
