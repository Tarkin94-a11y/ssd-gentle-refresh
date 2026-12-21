# SSD Gentle Refresh 10.4 – user guide

## 10.3 · How EZ chooses a threshold

Select a drive or folder and check the link, threshold and method in EZ. Scan and Quick Scan use the same starting threshold for the resolved volume. System volumes retain V4 safeguards and the 4 MiB minimum. Higher thresholds may flag more files. Rescan and review the queue before refreshing.

| PCIe | ×1 | ×2 | ≥ ×4 |
|---|---:|---:|---:|
| Gen1 | 100 | 200 | 400 |
| Gen2 | 200 | 400 | 800 |
| Gen3 | 400 | 800 | 1500 |
| Gen4 | 800 | 1600 | 2500 |
| Gen5+ | 1600 | 3200 | 3500 |

Presets are in MB/s. SATA, ATA and USB use 250 MB/s. Missing current generation uses 1500 MB/s. Missing width uses the ×4 column. EZ labels both fallbacks. Pro supports manual settings. Regular Scan uses 60% of AVG for P5. Adaptive thresholds can adjust the regular Scan baseline by file size and history. Quick Scan samples files at a fixed threshold.

### Updating and missing icons

If updating from 10.2 fails, download 10.4 manually from GitHub Releases into a local folder outside OneDrive. Compare the output of Get-FileHash .\SSDGentleRefresh_v10.4.exe with the supplied SHA-256. For access errors or missing icons, check local availability, permissions and Windows Security protection history. Do not run a flagged or mismatched file or disable protection.

Starting in 10.3, SSD Lab saves future updates to %LOCALAPPDATA%\SSDGentleRefresh\Updates, checks size and SHA-256 again on disk and never runs or overwrites the EXE. Portable settings and history remain in the original folder. Close the old version and place the verified file in that same local folder to keep them. Back up the entire application data folder before moving from OneDrive.

Back up important data first. Stop testing a drive with read errors or critical SMART warnings and prioritize data recovery. Neither a sample nor a completed scan proves that an SSD is healthy.

## Automatic profile
Select a drive card in Pro. The check mark shows a matching speed threshold and minimum file size. Gen5 uses 3500 MB/s, Gen4 2500, Gen3 1500, each with 8 MiB minimum. SATA/ATA uses 250 MB/s and 4 MiB. Current NVMe generation takes precedence over the maximum. Unknown generations and USB leave settings unchanged. Check the threshold manually for a narrower link or USB bridge.
Drive selection preserves the method and safeguards. Manual edits stay until another drive selection. Disable Profile by generation in Settings and save to keep manual settings across restarts. Clicking an actual preset still changes the method. EZ uses its own defaults, including V4 for Windows.

## 1. Age and files
Enable History and map, save and run a regular Scan. Open Age and files in SSD Lab, choose a run and click a bucket or search by path. Colour represents the share of bytes in files below their AVG threshold. Grey means unmeasured. AVG divides total bytes by estimated read time. P5 is the average file P5.
Age uses modification time. It cannot date physical NAND writes. Last known refresh matches path, size and timestamp. Set a minimum age in days under Settings, save and rescan. Zero disables the filter. With filtering enabled, Refresh requires a matching queue. Age alone never triggers writes.

## 2. Quick Scan
Open Quick Scan in EZ or SSD Lab. Choose 0.25%, 2% or 10%. The sampler enumerates eligible files of 4 MiB or more. It samples each age and size class, rounding up to at most 512 files per class. It reads a 4 MiB block per sampled file and repeats slow reads twice, using the median. Up to 100 slowest samples are displayed. Percentages refer to file counts. Byte totals include rereads. A regular Scan is required to build a refresh queue.
For device sampling, choose a drive root and open Latency and LBA → Whole disk as administrator. Select 0.25%, 2%, 10% or Full. Confirm the disk number and size. The percentage now applies to the whole device, including other partitions. Samples are evenly distributed and sector aligned. Calibration and retries do not increase coverage. This test never writes raw sectors.

## 3. Coverage and resume
Choose a pass under Coverage. Each of the 512 cells tracks measured bytes. Blue indicates partial coverage, green complete, orange a latency over the limit and red repeated exceedances in the retained history. Click a cell for LBAs, peak latency, last time and visit count. Compare like block sizes and time limits. LBAs do not show physical NAND placement.
The local database retains 30 passes per device and layout, independently of file history. After stopping a Full read, select that pass and Resume. A crash may require rereading about ten seconds of work. Resume requires matching device and layout information and is unavailable for read errors. Rescan files after moves to rebuild file mappings.

## 4. Interpreting slowdowns
Age and files flags I/O or health problems, temperatures of at least 65 °C, concurrent load, transient and persistent slow reads. For age comparisons we require three files per included bucket. The age hint appears when older buckets achieve less than 65% of the speed of younger ones. These are clues. Recheck under low load after cooling. If everything is slower, check Connection.

## 5. Budget
Select files in the queue, open Budget and set GiB. Rank by seconds saved per GiB, largest time saving or smallest write. Savings assume reaching each file's AVG threshold. Busy files, repeated low gains and non-positive estimates are omitted. Selective mode uses confirmed ranges to estimate cost. Only the first 200 suggestions are displayed. Totals and selection include all proposals.
Keep only these files selected changes the queue without starting Refresh. The greedy plan is approximate. The separate write cap still applies. Logical write volume differs from physical NAND activity.

## 6. Long-term results
Enable checks after 30, 90 and 180 days in Schedule. Checks after 24 hours, seven days and reboot remain separate. Only future SHA-verified refreshes are scheduled. The app must be running with the drive connected. Results use actual measurement dates. Changed or unavailable files do not count as successful checks. Results V1–V4 lists medians and individual records. Dots indicate pending work and a warning indicates a failed check.

## 7. Games

Open Game mode or SSD Lab → Games. Check detected installations, add folders or the current target, then Apply selection. Detection looks for Steam, Epic, GOG, Ubisoft, EA and Battle.net. Some locations may require manual selection.

Choose folders on one volume. The target shows their common path. Game Scan and Quick Scan only visit selected trees. Parents include nested folders. Your selection is saved locally. Close the dialog without applying to discard changes. × exits game mode.

For one folder or drive enable Archives only on the main screen. This extension filter includes .bin and .dat and is mandatory for whole drives. Choose a game folder instead of an entire system volume. Known saves, settings and mods are excluded by default and always in V4. Review custom locations manually.

Close games, launchers and updates. Start Game Scan from the main window. Process checks are optional for scans and mandatory for refresh. Detection is best effort. Rescan after changes and review the queue before refreshing. Quick Scan does not create a queue.

## 8. File explorer
Click a file under Age and files. The strip shows peak latency by position. Up to 32 slowest blocks include offset, throughput, latency, starting LBA when available and captured retry speeds. P99 requires 100 reads. Click an offset for three new reads. File and volume identity must still match. This does not change the queue.

## 9. Connection
Compare active and maximum PCIe generation and width. Windows may expose model, firmware revision, bus, sector and cluster sizes, device TRIM support and BitLocker status. Drivers and USB bridges can hide information. Missing values are inconclusive. Device support does not prove a specific TRIM ran.

## 10. Comparing methods and estimating time
Select a volume and open Results V1–V4. The comparison uses successful SHA-verified refreshes from 10.2 onward with measured before and after speeds. Compare different similar files under similar load. Experimental groups take the latest refresh per path, using the same read block size, file size class and 250 MB/s starting speed band. Equal sample counts are used across represented methods in a group. No benchmark writes are performed. V4 still requires its protected workflow.
The estimated time is the sum of each file's decimal MB divided by its measured MB/s. Savings compare one sequential read before and after. Negative values mean slower reads. Caching, CPU and decompression can affect actual game loading times.
