# SSD Gentle Refresh 16.2.3 • First measurements

**New in v16.2.3** · In Pro, open **SSD Lab** beside **Settings** for 13 tools, from SMART history to Benchmark. Calibration, limits and exclusions stay in Settings.

> **Unsigned EXE.** VirusTotal flagged v15.0.3 with three detections and an earlier v15.0.4 test build with two. These results do not describe the new binary. Keep Windows protections enabled and do not run a blocked or flagged file. [Test scope](TESTS_16_2_3.md)

WebView2 uses a fresh folder under `%LOCALAPPDATA%\SSDGentleRefresh\WebView2` on each launch. A failed initialization gets one temporary folder fallback. If startup still fails, report the error code and whether you ran as administrator. Redact your username from paths before sharing.

**[Watch the 47-second Wizard demo](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/main/assets/videos/wizard-v15.0.3-en.mp4)** · v15.0.3 · English MP4, 2.2 MB. Follow a simulated 16 GiB scan, review three files totaling 4 GiB and compare their read speeds after refresh.

**Wizard → Target → Minimum file size.** Automatic uses 4 MiB on the Windows volume and 8 MiB elsewhere. Choose 1, 16 or 64 MiB, all non-empty files (0 MiB), or a custom whole number in MiB. A 16 MiB minimum includes files exactly 16 MiB in size. Small files may take longer to scan and give less accurate readings. Run a fresh Scan after changing the minimum. Refresh uses the resulting queue after confirmation. Exclusions and the write cap still apply. This session setting leaves Pro unchanged.

The table shows up to 100 matching files. Selection includes every matching queued file, even beyond the preview. Incomplete maps and target changes block selection. Scan again after refresh. Use the arrow keys, Home and End on the chart.

Download the EXE and .sha256 from the same release. Compare the output of `Get-FileHash .\SSDGentleRefresh_v16.2.3.exe` in PowerShell with the checksum. The EXE is unsigned. Keep Windows protections enabled.

![Wizard target and file size settings](../assets/screenshots/v16.2.3/en/wizard.png)

## 1. Overview and Scan

New installations open in Pro. Switch to the Wizard in the header or keep your saved preference. In Overview, check the model, drive letter and free space. Multiple volumes may share one SSD.

![Overview with simulated data](../assets/screenshots/v16.2.3/en/overview.png)

Open **Scan**, choose the data drive, review the speed threshold and minimum file size, then start reading. Completion applies to the selected scope and filters. Check measured bytes and coverage for the actual extent. Use **Games** to narrow the scan to game libraries and archives.

![Scan](../assets/screenshots/v16.2.3/en/scan.png)

![Wizard findings for a simulated 16 GiB scan with three slow files](../assets/screenshots/v16.2.3/en/results.png)

### Refresh slow files on a data drive

If your drive holds older game images, just select the drive. The Wizard checks read speeds and proposes a refresh.

1. Open **Wizard** and click your data drive, for example **D:**.
2. Leave the defaults in place and click **Start Scan**. Wait for the scan to finish. This step only reads your files.
3. If slow files appear, click **Review refresh**.
4. Check the drive letter and estimated writes. Once you have backed up important data, tick the confirmation box, click **Continue to confirmation** and confirm the refresh.
5. Check the amount refreshed on the results screen. Repeat the scan on the same drive later to compare.

**What gets refreshed?** All eligible slow files found on the drive, including ISO images. Fast files stay untouched. If no slow files qualify, there is nothing to confirm. If the estimate exceeds the write limit, the Wizard will not start the refresh.

**What about large ISO images?** Even with a good overall read speed, an image of at least 1 GiB can qualify when eight adjacent 16 MiB blocks (128 MiB) remain slow on a second read. By default the Wizard refreshes the entire qualifying image on a data drive. Unmount any mounted images before starting.

### Checking a large ISO image in Pro

1. Choose the folder containing the image and run a regular **Scan**. Leave **Average only** off. Existing filters still apply.
2. If AVG and P5 pass, Scan looks for consecutive full blocks below the P5 speed threshold. The same region must remain slow on reread for at least 128 MiB and at least two blocks. At 16 MiB per block that means eight blocks. Scattered dips do not add up.
3. Review the **ISO** trigger in the queue and the confirmed MiB in the log. Scan does not write to the image. Back up important files and check the write budget before confirming. V1 replaces the entire file and needs space for a copy plus 512 MiB. Only selective NTFS Move limits the move to verified ranges.

A repeatable slowdown alone does not establish NAND degradation. Compare the same file again under similar load.

## SSD Lab and Settings

In Pro, open **SSD Lab → History and SMART** and select a run by time. Compare temperatures and writes before and after refresh. Device totals also include other applications. Check **Coverage** for scan scope, **Age and files** for a particular file and **Budget** for estimated savings within a write limit.

![History and SMART](../assets/screenshots/v16.2.3/en/lab.png)

Open **Pro → Settings** to edit preferences. Choose **Save settings** before changing panels. In the Wizard, **Calibration and settings** opens the same form directly. Open SMART to explore the Lab tools. Returning to Pro restores the previous panel.

![Settings in Pro](../assets/screenshots/v16.2.3/en/settings.png)

## 2. Benchmark and Heatmap

Benchmark requires administrator access and reads the physical disk, including other partitions. Sampling is quicker. A full pass can take hours. Keep the first result as a reference and repeat with matching settings and similar load in the same session.

![The highlighted benchmark dip overlaps textures.pak](../assets/screenshots/v16.2.3/en/benchmark.png)

Select a slow region. With a matching NTFS scan map, the panel lists up to 100 overlapping files ordered by overlap. Scan again after layout changes or refresh. An empty list does not prove a region is empty. Check **Heatmap** for coverage. A single dip cannot establish degradation.

In this separate example, 20 of 24 refreshed files returned above the speed threshold. The right-hand map shows where the share of slow bytes fell (green) or rose (red). Grey areas have no matching measurements.

![Slow bytes before and after refresh and the difference in percentage points](../assets/screenshots/v16.2.3/en/heatmap.png)

## 3. Refresh, History and Settings

Confirming a region selection narrows the current queue without starting a write. In **Refresh**, review the target, files, V1–V4 method and write budget. If the queue and target differ, scan the intended folder again. Stop here for a read-only trial. Back up important files before starting an actual refresh.

Compare runs in **History** and repeat measurements later to check how well an improvement holds up. Open **Settings** for preferences and updates. In-app installation remains disabled until a trusted publisher fingerprint is configured.

## Unfinished operations

If the final identity check failed after a move without an original SHA-256 digest, the application cannot prove that the contents match. Compare the file with a trusted backup. In Refresh, open the recovery journal, select **Dismiss unverified** and confirm. This closes only the entry. The file remains unchanged and is not marked verified. The action is unavailable for SHA-256 mismatches or mapping errors.

If the journal write fails, processing stops. Check the log and file before retrying because the move may already have taken place.

## Share your measurements

Choose **Share results** after a scan or refresh. Review the English summary, select **Copy**, then **Discuss results**. Paste and submit it yourself on GitHub. The summary includes numeric results and omits paths, file names, drive identifiers and logs.

[Repeated scans](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/2) · [Refresh results](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/3) · [Feature requests](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/4) · [FAQ](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/5) · [SSD poll](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/7)

Use the speech bubble in the toolbar to reach the community even before scanning. After refresh, the summary shows before and after speeds only for verified pairs. Caching can affect immediate reads. Repeat the measurement later to check whether the improvement lasts.

<a id="retention"></a>

![Preview the summary before copying it](../assets/screenshots/v16.2.3/en/community.png)

## Why read speed can change over time

Imagine two games on one SSD. You installed one today. The other has an archive that has stayed unchanged for months. Reading those files can take different amounts of work inside the same drive.

**Inside the SSD.** The controller distinguishes NAND cell states using reference voltages. Cell threshold voltages can shift over time after programming. If the first read contains more errors than the error-correcting code (ECC) can handle, the controller may retry with a different reference voltage. Each retry adds latency. [Research on retention age](https://arxiv.org/abs/1805.02819) · [Measurements of read-retry latency in 3D NAND](https://arxiv.org/abs/2104.09611)

**What Scan can tell you.** The app measures file read speed through Windows. It cannot count internal retries. A file’s modification date also cannot tell you when the controller last programmed the underlying cells. Firmware can relocate data independently.

1. Pause downloads and game updates. Repeat the same folder scan with the same settings at a similar drive temperature.
2. If the dip moves between files, check drive activity and temperature. If you see read errors or critical SMART warnings, prioritize backup and diagnostics.
3. If the same files consistently read slowly, back up your data and consider refreshing a small selection. Rewriting data may improve reads. The controller decides where physical writes land.
4. Compare the same files immediately and again a week later. Caching can influence early results. The video uses fictional speeds of 800 and 5,000 MB/s to illustrate the comparison.
