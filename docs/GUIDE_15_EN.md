# SSD Gentle Refresh 15.0.2 • First measurements

**v15.0.2** The table shows up to 100 matching files. Selection includes every matching queued file, even beyond the preview. Incomplete maps and target changes block selection. Scan again after refresh. Use the arrow keys, Home and End on the chart.

Download the EXE and .sha256 from the same release. Compare the output of `Get-FileHash .\SSDGentleRefresh_v15.0.2.exe` in PowerShell with the checksum. The EXE is unsigned. Keep Windows protections enabled.

## 1. Overview and Scan

New installations open in Pro. Switch to the Wizard in the header or keep your saved preference. In Overview, check the model, drive letter and free space. Multiple volumes may share one SSD.

![Overview with simulated data](../assets/screenshots/v15.0.1/en/overview.png)

Open **Scan**, choose a small folder, review the speed threshold and minimum file size, then start reading. Completion applies to the selected scope and filters. Check measured bytes and coverage for the actual extent. Use **Games** to narrow the scan to game libraries and archives.

## 2. Benchmark and Heatmap

Benchmark requires administrator access and reads the physical disk, including other partitions. Sampling is quicker. A full pass can take hours. Keep the first result as a reference and repeat with matching settings and similar load in the same session.

![Benchmark with simulated data](../assets/screenshots/v15.0.1/en/benchmark.png)

Select a slow region. With a matching NTFS scan map, the panel lists up to 100 overlapping files ordered by overlap. Scan again after layout changes or refresh. An empty list does not prove a region is empty. Check **Heatmap** for coverage. A single dip cannot establish degradation.

## 3. Refresh, History and Settings

Confirming a region selection narrows the current queue without starting a write. In **Refresh**, review the target, files, V1–V4 method and write budget. If the queue and target differ, scan the intended folder again. Stop here for a read-only trial. Back up important files before starting an actual refresh.

Compare runs in **History** and repeat measurements later to check how well an improvement holds up. Open **Settings** for SSD Lab preferences and updates. In-app installation remains disabled until a trusted publisher fingerprint is configured.

## Unfinished operations

If the final identity check failed after a move without an original SHA-256 digest, the application cannot prove that the contents match. Compare the file with a trusted backup. In Refresh, open the recovery journal, select **Dismiss unverified** and confirm. This closes only the entry. The file remains unchanged and is not marked verified. The action is unavailable for SHA-256 mismatches or mapping errors.

If the journal write fails, processing stops. Check the log and file before retrying because the move may already have taken place.
