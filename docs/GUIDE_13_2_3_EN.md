# SSD Gentle Refresh 13.2.3 · Wizard

Windows 10 and 11 x64. Screenshots use simulated data. Back up important files before refreshing.

## 1. Choose a target

Select a drive or choose a folder. To limit a scan to games, open Game library, select the folders and choose whether to include archives only. Start Scan measures eligible files and prepares a queue. Quick Scan reads a sample. Benchmark reads the physical device across partitions without preparing a refresh queue.

![Choosing a drive](v13_2_1/start13-en.png)

Last scan opens the latest saved summary if available. Export it or reuse the target and game selection. Check your folders before starting a fresh scan. Changing the drive, folder or game selection clears the old plan.

The tree button switches the seasonal theme, blinking lights and fireworks together in both Wizard and Pro. Lights and fireworks sit side by side behind the controls without changing the header height. With reduced motion enabled, only the static decorations remain.

## 2. Check calibration and progress

Enable SSD calibration in SSD Lab settings to use Test calibration. The wizard repeats this preview before scanning. It samples one 16 MiB block in each of 7–12 files. If too few samples qualify or speeds vary too much, the previous threshold is retained. Look under the chart for the profile and fallback reason.

At 60 °C or above you can wait up to five minutes for cooling, retry, cancel or continue with the previous threshold. A critical SMART alarm does not offer that choice. The separate thermal guard during operation is set to 70 °C.

![Reading files](v13_2_1/scan13-en.png)

Time remaining appears when enough information is available. Scan estimates use the previous comparable scan and current throughput. Changes in folder contents can affect accuracy. Skips include folders and failed attempts. Measured bytes after initial filters and the percentage of used volume space have different denominators. A completed pass does not imply that every byte on the device was read.

## 3. Findings

The wizard includes every slow file in the Scan queue, including unconfirmed slowdowns. Review the total before you confirm. Safety checks and exclusions still apply.

![Scan findings with sample data](v13_2_1/advice13-en.png)

Set a write cap of 1–120 GiB (default 120). If the estimate exceeds it, the wizard blocks the entire queue. Raise the cap within this range, scan a smaller folder or select files manually in Pro.

The preview shows up to 100 files. Estimated savings assume one read at the AVG threshold. Write estimates refer to logical data, while the SSD controls physical writes. Select Review refresh to run the checks. Writing requires separate confirmation.

## 4. Review before writing

![Checking the plan](v13_2_1/review13-en.png)

Review the target, method, budget and checks. V1 checks free space for the largest selected copy plus a reserve. NTFS moves check the available ranges during execution. Close Steam, other launchers, games and updates. Repeat the checks after resolving a conflict. Process detection may miss some clients.

Confirm only after checking your backup and target. A separate confirmation follows. Windows volumes use V4 and offer additional Windows checks. A restore point is optional and cannot replace a backup.

## 5. Check results

![Comparing verified results](v13_2_1/outcome13-en.png)

The results page includes warnings, errors and verification details. The speed ratio uses verified files with measurements both before and after the refresh. Time saved may be negative. Scroll down for heatmaps when matching blocks are available. Green in the difference map indicates a smaller share of slow data. Empty areas have no sample.

Verify refreshed files asks for confirmation before re-reading eligible files. Compare maps opens the detailed view. Export HTML saves a local report. Check for private paths before sharing it.

## If V4 cannot finish a scan

Close the application holding the file. For games, wait for updates to finish and exit the launcher. Repeat the scan on the same target and review the log and SMART readings. For an integrity incident, compare the affected data against a trusted backup. A new scan alone cannot resolve a SHA-256 mismatch.

## Recover a copy after interruption

Open Recovery in SSD Lab. Choose the journal entry and compare the available files first. Check the original path and volume. Choose a temporary file or backup. When size and SHA-256 match the recorded values, a separate .recovered- file is created next to the original.

For missing verification data or a different length, inspect the actual and expected sizes. Only a separate confirmation exports an .unverified- file. It may be incomplete. Keep the original and the journal entry until you independently verify the content. With matching length but a conflicting SHA-256, verified recovery stops. Diagnostics only allows comparison without export.

## v13.2.3 · APPLY queue and history

- Queue comparisons normalize Windows path prefixes, separators and case. Legacy records without volume IDs on other letters are logged separately unless the same volume is identified.
- An ordinary pending check on an unchecked file is deferred. SHA-256 mismatches and NTFS mapping errors still block queued writes on the affected volume.
- Failed edits restore queue state. Negative sizes and timestamps are rejected. Summaries skip damaged records and count them. Invalid journal data still stops writes.
- Profile errors are reported. The limit is 100 profiles. Confirming history removal archives the JSONL file in its original folder.
- Includes recovery path, volume GUID, ATA, SUBST, pause timing, calibration and UI fixes.

This EXE is unsigned. Without a trusted certificate fingerprint, in-app update installation is blocked, including installation on exit. Downloads still use SHA-256 checks.

574 regression tests and 452 WebView2 checks passed. The isolated 13.2.2 to 13.2.3 upgrade preserved a database fixture. A read-only scan of seven temporary files totaling 336 MiB returned matching Pro and EZ calibration results. TRIM and disk moves were simulated. No live system drive was refreshed.
