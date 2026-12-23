# SSD Gentle Refresh 12.0 · Step-by-step guide

[Český návod](GUIDE_12_CS.md) · [Download](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v12.0) · [Test scope](TESTS_12.md)

**Start with one folder.** Back up important data and close applications using it. **Scan** measures reads. **Refresh** writes to selected data. Check the target, method, queue and write limit before confirming. For games, start with [section 10](#step-10). Finish with **Verify refreshed files**. Screenshots show the application with synthetic readings.

**Upgrading from 11.3.2.** Open Updates in the toolbar, check for a release and follow the installation prompts. For manual downloads, [verify the file first](#step-13). If you keep multiple copies, check the desktop shortcut and confirm that the title shows 12.0. [Update walkthrough](GUIDE_11_1_EN.md)

1. [Automatic SSD calibration in EZ](#step-1)
2. [Suggested threshold in Pro](#step-2)
3. [Before, after and difference heatmaps](#step-3)
4. [Recheck refreshed files](#step-4)
5. [Evaluate refresh effectiveness](#step-5)
6. [Detect speed loss over time](#step-6)
7. [Plan writes by expected benefit](#step-7)
8. [Adaptive pause on low gain](#step-8)
9. [Selective Block Refresh](#step-9)
10. [Steam and game launcher protection](#step-10)
11. [V4 light theme correction](#step-11)
12. [Source split into 41 units](#step-12)
13. [Signing preparation and download verification](#step-13)

<a id="step-1"></a>

## 1. Automatic SSD calibration in EZ

1. In **SSD Lab → Settings**, enable history and map recording and **SSD calibration**. Select the volume and complete a regular Scan. Use a 16 MiB block for EZ. Avoid speed limits, slow block retries and other transfers.
2. Choose representative data. You need at least seven valid files each covering at least 32 MiB and three blocks. At 16 MiB per block that means 48 MiB per file. Each sample among up to 512 large files carries equal weight. One giant archive cannot supply all seven samples.
3. EZ applies a matching profile on the **next Scan**. The first run finishes with its original threshold. Scan again to see the new selection. Turn calibration off in the same settings to return to presets.

**Why a preset may still appear.** The profile lasts up to 30 days and requires an identifiable volume on one device, the same block size and matching connection. Moving a drive, changing PCIe width or using a USB bridge that hides device details may prevent a match. Typical Gen3/4/5 defaults are 1,500 / 2,500 / 3,500 MB/s subject to connection width. SATA and USB default to 250 MB/s and unknown types to 1,500 MB/s.

**If learning fails**, check for incomplete scans, Quick Scan, V4 Full, read errors, heavy load, device warnings or recorded temperatures at or above 60 °C. Median absolute deviation must be at most 25% of the median and the upper quartile at most 1.65 times the median. A drop in median speed greater than 30% retains a valid older profile. Missing temperature or load telemetry limits confidence. Allow the device to cool and repeat a regular Scan while idle.


<a id="step-2"></a>

## 2. Suggested threshold in Pro

![Apply a suggested threshold below presets](v12/calibration-en.png)

1. Select **Pro** and match the original volume and block size. Find the recommended MB/s below the presets. Hover for sample count, median and indicative P90. Approximately the fastest tenth of samples reach P90 or above.
2. Compare the recommendation with your manual threshold. Apply it explicitly or keep your own value. Check AVG, P5 and the average-only option before scanning again. The separate quick Auto estimate uses a small sample.
3. AVG measures average file speed. P5 is the fifth percentile of block speeds. Low P5 alongside high AVG can flag localized slow reads. Average-only mode ignores files that fail only P5.

**Example.** A median of 8,750 MB/s suggests half that speed, 4,375 MB/s AVG. Automatic P5 is 60% of AVG, or 2,625 MB/s. SATA caps AVG at 280 MB/s. Known PCIe Gen1 through Gen6 links cap each active lane at 100, 200, 400, 800, 1,600 and 3,200 MB/s respectively. Gen4 ×4 would limit that example to 3,200 MB/s AVG and 1,920 MB/s P5. These are selection thresholds, not peak throughput predictions.


<a id="step-3"></a>

## 3. Before, after and difference heatmaps

![Matched regions and change in slow byte share](v12/maps-en.png)

1. In **Pro → Heatmap**, select a completed Refresh. Choose the slow data view and the immediate result. After [verification](#step-4), switch to the recheck as the source.
2. Follow the same tile across all three panels. File offsets are projected back to the original locations even after relocation. This view cannot identify physical NAND cells. Gray or empty tiles lack comparable data. They do not prove free space or healthy reads.
3. Try 512, 2,048 and 8,192 regions. Hover for details, click a tile to see files, zoom in and open a file’s history. Finer grids have fewer samples per tile.
4. Save **PNG** to capture the three maps. **HTML** includes a summary and up to 200 effectiveness rows. Inspect paths and filenames before sharing.

**Read the colors.** Only measured bytes count toward the denominator. Band boundaries are 1, 5, 15, 40 and 75%. If 40 of 100 measured MiB were slow before and 10 afterward, the change is a green +30 percentage points. Red indicates deterioration. Check for matching coverage before comparing areas.

**Other layers.** AVG uses total bytes divided by elapsed time. P5 shows the lowest file P5 in each region. Try Minimum for older runs. More than 16,384 extents can prevent mapping. Changing resolution cannot reconstruct missing data.


<a id="step-4"></a>

## 4. Recheck refreshed files

1. Choose **Verify refreshed files** in the outcome panel or return to the original Refresh in Heatmap later. Review the eligible count and GiB before confirming.
2. Keep the drive idle. For a later check, aim for comparable temperature and load. A game update between readings may invalidate comparisons.
3. The tool checks the volume, post-operation file ID, size, modification time and SHA-256. It reads eligible targets without rewriting them. Switch the heatmap source to the recheck afterward.

**Missing button or files?** Confirm that the selected Refresh recorded eligible successful operations with digests. Moved, replaced or updated files may no longer match. If SHA-256 differs, stop further writes, inspect the log and compare against a backup. A mismatch alone cannot explain the cause.


<a id="step-5"></a>

## 5. Evaluate refresh effectiveness

![Outcome and follow-up checks](v12/outcome-en.png)

Check errors, SHA-256 counts and Move allocation checks first. Content equality, cluster movement and faster reads are distinct results. Compare the immediate gain against the later recheck. Caching can inflate early results.

| Outcome | Meaning | Next action |
|---|---|---|
| Recovered | Meets original AVG and required P5, or AVG alone when selected | Usually no further write |
| Improved | More than 5% faster but below target | Weigh the gain against more writes |
| Still slow | Below target and within ±5% | Inspect temperature and load |
| Regressed | Below target and more than 5% slower | Repeat read-only measurements while idle |
| Unknown | Missing comparison or failed verification | Review the log before drawing conclusions |

**Example.** Reading the same set in 40 seconds instead of 60 raises throughput by 50% (60 / 40 − 1) and cuts elapsed time by one third. The aggregate uses matched data and summed times. Game loading times may differ. Full without an initial speed measurement lacks a baseline for gain.


<a id="step-6"></a>

## 6. Detect speed loss over time

1. Keep history enabled. Run a normal Scan and repeat later on the same volume with the same block size. Keep temperature and workload similar.
2. Select the newer Scan in Heatmap and choose an earlier Scan for comparison. Open the file history for large drops. Matching requires the same path, identity, size and modification time. Busy measurements are excluded.
3. The trend compares against the fastest suitable earlier read in recent history. A decline of at least 30% warrants a repeat measurement. Two readings at or below 70% of baseline at least one hour apart can flag repeated slowdown.

**Example.** A fall from 7,820 to 1,430 MB/s is about 81.7%. Check connection and background transfers before scheduling another write. A game update can replace an archive without changing its name. The 30, 90 and 180 day follow-up counts describe completed checks, not guaranteed lasting improvements.


<a id="step-7"></a>

## 7. Plan writes by expected benefit

1. Review the queue after Scan. Uncheck anything you wish to protect. Only checked candidates enter the proposal. Set a limit such as 50 GiB in **SSD Lab → Budget**.
2. Try **Seconds / GiB** for time saved per unit written, **Largest time saving** for individual gains or **Smallest write** to start with cheaper items.
3. Choose **Preview plan**. Compare totals, estimated seconds and file count. The preview shows up to 200 entries. **Keep only these files selected** applies the entire proposal to the queue without starting Refresh.
4. Review the separate operational TBW limit before writing. To compare another plan after applying one, reselect the desired candidates first.

**Example.** Reading 12,000 MB at 180 MB/s takes about 66.7 seconds. At a target of 1,000 MB/s it would take 12 seconds. Estimated savings are 54.7 seconds per full read. Actual speed can differ. The planner works down the ordered list within the remaining budget and cannot guarantee an optimal combination. Busy samples and files with poor previous rechecks may be left out. Read their history before adding them manually.


<a id="step-8"></a>

## 8. Adaptive pause on low gain

1. Enable **SSD Lab → Settings → Pause on low gain** before Refresh. It defaults to off. Evaluation requires matched before and after readings with verified SHA-256.
2. Starting with three eligible pairs, the tool checks the median of up to ten recent gains. Gains of +3%, +6% and +40% have a median of +6%. Below 10%, the tool pauses between files once per run.
3. Inspect temperature, workload, remaining writes and benefit. Continue or stop manually. Completed writes remain in place.

**Unexpected behavior.** Fewer than three valid pairs cannot trigger a pause. The separate **Stop on low gain** option uses a median below +10% across ten verified results. Leave that option off if you want to decide yourself. A pause never adds files to the queue.


<a id="step-9"></a>

## 9. Selective Block Refresh

**Experimental, local NTFS.** Have a verified backup, free space and administrator rights. Start with a small selection on a data volume. This option is incompatible with V4 Full.

1. Before a fresh Scan, enable **SSD Lab → Settings → Selective Block Refresh · experimental**. This mode requires NTFS Move, SHA-256 and cluster movement checks. Rebuild the queue after changing modes.
2. Consider retrying slow blocks to reduce transient dips. This adds reads and makes the run unsuitable for calibration.
3. Compare file size with confirmed slow ranges. With known cluster size, ranges are rounded to whole clusters and overlaps merged. Review the budget before confirming Refresh.
4. Check movement, allocation verification and SHA-256, then recheck the file. Inspect the log if no suitable space is available or a move fails.

**Example.** A 40 GiB archive with only 800 MiB of slow ranges may require moving roughly 800 MiB plus alignment. Integrity verification can still read the entire archive. The SSD firmware determines physical NAND writes.


<a id="step-10"></a>

## 10. Steam and game launcher protection

1. Finish updates and downloads. Exit the game and launcher, including the tray icon. In **Game mode**, select game folders on one local volume. Entering a drive path in the ordinary target field alone does not activate this protection.
2. Choose **Archives only** for game packages. Enable save/configuration and mod exclusions as needed. **Check games and launchers before Scan too** adds a read-stage check. The game-mode Refresh check is mandatory.
3. Scan, inspect paths and keep the folder selection unchanged. Known manifests, downloads, some caches and user data are excluded. Process checks cover selected Steam, Epic, EA, GOG, Xbox, Riot, Rockstar, Ubisoft and Battle.net processes and executables inside selected folders.
4. Leave clients closed throughout. Process checks run at intervals of about five seconds and marker checks about once per second at checkpoints, with another check before writing. Monitored metadata includes Steam `appmanifest_*.acf` and markers such as `.egstore` and `.build.info`.
5. On conflict, inspect the last completed operation. Let the client finish updating, close it and start a fresh Scan. A late change may produce a warning. Completed operations are not automatically reversed.

**Can Steam still download files?** Yes. Monitoring cannot lock the launcher. V1 can change file identity. SHA-256 checks local content across the operation against its previous state, not the current server version. Inspect download history, game version and refresh logs before attributing a repair to the tool.


<a id="step-11"></a>

## 11. V4 light theme correction

![V4 scope in the light theme](v12/v4-en.png)

Switch to the light theme in the toolbar. Open **Pro → V4** and check the selected scope and its text. The contrast fix leaves write rules unchanged.

- **Selective** targets eligible slow files. This is separate from moving parts of one file in section 9.
- **Full** includes eligible files in scope. Enable speed measurement during Full Refresh before Scan if you need a baseline.

Before working on the live Windows volume, make an independent backup and review SMART, administrator rights, Windows safeguards and write limits. Complete Scan and inspect selected and skipped files before confirming. V4 still respects exclusions, history, permissions and limits. Full does not overwrite every sector. A restore point cannot replace a file backup. [V4 Full walkthrough](GUIDE_11_2_EN.md) · [Windows checks](GUIDE_11_3_EN.md)


<a id="step-12"></a>

## 12. Source split into 41 units

**For users**, the release remains one portable executable for Windows 10/11 x64 with WebView2. Running it requires neither Python nor the `app` folder.

**For contributors**, check out the v12.0 source and activate a clean Python 3.13 x64 virtual environment on Windows. From the project root run the following.

```powershell
python -m pip install -r requirements.txt
python tools/assemble.py --check
python tools/regression.py
python -X utf8 tests/test_ui_100.py
```

Edit files under `app/`. Ordered units share a namespace in `src/ssd_gentle_refresh_v12.0_webview.py`. Review any manual differences before regenerating with `python tools/assemble.py`. Repeat the checks, then run `.\build.bat` for the portable EXE. [Build and NTFS tests](BUILD_12.md) · [Coverage and limitations](TESTS_12.md)


<a id="step-13"></a>

## 13. Signing preparation and download verification

**The v12.0 EXE is unsigned.** Version metadata under Properties → Details cannot establish publisher identity. Authenticode and certificate enforcement are prepared for future enrollment.

1. Download the EXE and matching `.exe.sha256` from the [official release](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v12.0). Open PowerShell in their folder.
2. Run the comparison below. `True` means the downloaded file matches the supplied digest.

```powershell
$expected = ((Get-Content .\SSDGentleRefresh_v12.0.exe.sha256 -Raw).Trim() -split '\s+')[0]
(Get-FileHash .\SSDGentleRefresh_v12.0.exe -Algorithm SHA256).Hash -eq $expected
```

3. If you see `False`, a read error or a Smart App Control block, do not launch the file. Keep Windows protections enabled. Check the source and report the version, digest and exact message after removing private paths. A matching checksum alone does not establish safety.

`SBOM.cdx.json` lists build components and files. `THIRD_PARTY_NOTICES.zip` contains license material. [Signing policy](../CODE_SIGNING.md) · [Licenses](THIRD_PARTY.md) · [Privacy](../PRIVACY.md) · [Removal](UNINSTALL.md)
