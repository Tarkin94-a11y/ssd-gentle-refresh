# SSD Gentle Refresh 12.0 · From Scan to recheck

Choose a folder and run **Scan**. Review the selection before writes. After Refresh, choose **Verify refreshed files** to see how much of the gain survives another read. Screenshots use synthetic data.

## 1. Calibrate using real files

In **SSD Lab → Settings**, enable history and **SSD calibration**. For EZ, complete a normal Scan with a 16 MiB block. The recommendation applies on the next scan. It never rewrites an existing selection.

![Pro threshold suggestion](v12/calibration-en.png)

- EZ uses an eligible profile automatically and retains the connection-based fallback otherwise. Pro offers an Apply button below the presets. The existing quick estimate based on a handful of files is separate.
- A file needs at least 32 MiB and three full blocks, hence 48 MiB for EZ. Seven valid samples are required. Up to 512 of the largest files each get one vote. The suggested AVG is half the median, subject to SATA and known active PCIe lane caps. P5 is 60% of AVG. P90 is indicative.
- Profile reuse requires the same volume, device attributes, connection and block size within 30 days. Incomplete runs, rate limiting, block retries, detected contention, temperatures of 60 °C or higher and unstable samples prevent new calibration. A median drop exceeding 30% retains a valid older reference. Missing telemetry limits confidence. USB bridges vary. Use a manual preset if identification is unavailable.

## 2. Games and write budget

Close the client and game. Stop downloads. In **Game mode** select folders and optionally **Archives only**. Scan before Refresh. The game scope excludes launcher metadata, some caches, downloads and user data. It checks running processes and selected Steam and other launcher markers during work. Conflicts can stop the run. Detection is best effort. V1 can change file IDs. SHA-256 compares local content with the original. A game client may still request a download.

In **SSD Lab → Budget**, choose the GiB cap and estimated seconds saved per GiB. Review the proposed queue before confirming. With selective moves and known cluster size, the estimate accounts for merged, cluster-rounded ranges. A prior slow or regressed result on the same identity flags a repeat candidate and excludes it from recommendations. Logical byte counts do not measure physical NAND writes.

**Pause on low gain** pauses once between files if the median gain of the last ten or fewer measured SHA-verified pairs is below 10%, starting with three pairs. Continue or stop manually. A separate stop-on-low-gain setting can still stop the run. The selection never expands automatically.

## 3. Verify results

![Effectiveness panel](v12/outcome-en.png)

Check SHA and allocation counts. Immediate gain compares estimated total read times over matched files. Caching can affect it. **Verify refreshed files** reads eligible files again and validates volume, post-operation ID, size, timestamp and digest. It does not rewrite the targets. Repeat later via the original Refresh heatmap. A run without a baseline cannot show a measured gain.

| Category | Recheck result |
|---|---|
| Recovered | Meets original AVG and required P5 |
| Improved | More than 5% faster, still below target |
| Still slow | Below target and within ±5% |
| Regressed | Below target and more than 5% slower |
| Unknown | Missing comparison or failed verification |

Investigate a changed file or digest mismatch before attempting further writes. The 30-day count measures completed checks, not durable successes.

## 4. Maps, file history and exports

![Before, recheck, change](v12/maps-en.png)

In Pro select the original Refresh in **Heatmap**. Switch between immediate data and a later recheck. Both project the same file offsets onto their original volume positions. Color indicates slow bytes as a fraction of measured bytes. Bands start at 0, 1, 5, 15, 40 and 75%. A drop from 40% to 10% appears as a green improvement of 30 percentage points. Red on Change means deterioration. Blank cells lack comparable readings. Physical NAND placement is unknown.

Select a cell for files, zoom or change resolution. Select a file to see its trend. PNG saves all three maps. HTML includes summary and up to 200 effectiveness rows. For older data try Minimum. Scan comparison requires matching file identities, volume and block size. A 30% loss against the fastest comparable read warrants another measurement. Two slow results at least one hour apart can trigger a repeated decline warning.

## 5. Windows

![V4 scope](v12/v4-en.png)

V4 retains SMART and Windows protections. Full covers eligible files subject to scan, exclusions, history, budget and permissions. Back up important data first. [V4 Full](GUIDE_11_2_EN.md) · [Windows checks](GUIDE_11_3_EN.md) · [Test scope](TESTS_12.md) · [Removal](UNINSTALL.md).
