# SSD Gentle Refresh 13.0.1 · Guided refresh

The wizard replaces EZ. New users start here. If you saved Pro, select the wizard in the header. You can still use Pro for individual files, detailed plots and manual settings. Screenshots use simulated data.

![Wizard on Windows](v13/wizard-en.png)

## 1. Choose a target

Select a volume or browse to a folder. For games, choose a library and check the archive filter. Close games and launchers before refreshing. Quick Scan samples files for diagnosis. Run a regular Scan to prepare the refresh queue.

The wizard chooses V4 on the running Windows volume and normally V1 for data. V4 needs administrator privileges for refresh and keeps its safeguards. For selective NTFS moves use V3 with administrator privileges on eligible data. For V2 or manual choices switch to Pro.

## 2. Measure

Check the threshold before starting. The wizard can reuse a compatible calibration from a previous scan. Without one it uses the drive profile, for example 3500 MB/s for Gen5 ×4. This version does not run a new benchmark before each scan. See [calibration and history](GUIDE_12_EN.md).

Pause to let background work finish. If you stop, run a complete scan before refreshing. Compare the bytes read with your target. Completion covers eligible files. Exclusions, permissions and size filters affect coverage. Each chart group shows the minimum file average in scan order. Amber indicates a value below the threshold and grey indicates no sample. Use Pro for LBA maps.

## 3. Review findings

Compare recommended files with all slow files and check estimated writes. Repeated slow readings take priority. If nothing is recommended, inspect load and temperature and measure again later. Choosing a group only prepares a plan. Use Pro for individual selection. If the queue changes, scan again.

## 4. Confirm the plan

Verify the path, method, file count and write estimate against the 120 GiB wizard limit. Back up important files separately before confirming. Diagnostic mode and safety blocks can prevent refresh. Resolve warnings before continuing. On Windows, review the [system checks and optional restore point](GUIDE_11_3_EN.md). A restore point cannot recover all personal data.

## 5. Check the result

Review completed, skipped and failed operations and any integrity alerts. Investigate errors before retrying. Recheck refreshed files and compare readings under similar load in Pro. [How to interpret the difference map](GUIDE_12_EN.md).

## Christmas theme

Use the tree beside the theme control in either mode. Decorations appear automatically in December unless you saved a manual choice. The lights and trees leave chart colours and warnings unchanged.

The Christmas lights alternate every 0.8 seconds. Use the tree in the header to toggle decorations. The lights stay steady when the browser reports a preference for reduced motion. Scanning, thresholds and refresh methods are unchanged.
