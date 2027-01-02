<p align="center">
  <img src="assets/logo.png" width="92" alt="SSD Gentle Refresh" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

> **v16.2.3** · **Unsigned EXE.** VirusTotal flagged v15.0.3 with three detections and an earlier v15.0.4 test build with two. These results do not describe the new binary. Keep Windows protections enabled and do not run a blocked or flagged file. [Test scope](docs/TESTS_16_2_3.md)

<p align="center">
  <strong>Your SSD benchmarks well. Which files still read slowly?</strong><br />
  Scan a game library or folder, refresh only the slow files you choose, and measure the difference.
</p>

<p align="center">
  <a href="https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/latest"><img alt="Download for Windows" src="https://img.shields.io/badge/Download-Windows_10%2F11_x64-087f72?style=for-the-badge" /></a>
  <a href="docs/GUIDE_16_EN.md"><img alt="First scan" src="https://img.shields.io/badge/Guide-First_scan-0969da?style=for-the-badge" /></a>
  <a href="https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/main/assets/videos/wizard-v15.0.3-en.mp4"><img alt="Wizard demo · 47 seconds · simulated data" src="https://img.shields.io/badge/Video-47_s_%C2%B7_simulated-0f766e?style=for-the-badge" /></a> (v15.0.3)
</p>

<p align="center">
  Windows 10/11 x64 · <a href="LICENSE">GPL-3.0-only</a> · Portable EXE · Offline by default · NVMe / SATA / USB<br />
  <a href="README_CS.md">Czech documentation</a> ·
  <a href="CHANGELOG.md">What’s new</a> ·
  <a href="docs/TESTS_16_2_3.md">Test report</a> ·
  <a href="https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions">Discussions</a>
</p>

**Start with a read-only scan.** In this example, the Wizard reads 16 GiB and flags three files. Refreshing them would write an estimated 4 GiB. You can stop here, set a write limit, or open Pro to pick individual files.

![Wizard findings for a simulated 16 GiB scan with three slow files](assets/screenshots/v16.2.3/en/results.png)

*All screenshots show v16.2.3 with simulated data. The figures illustrate the workflow. Results depend on your drive and workload.*

## Why can older files read more slowly?

A fast benchmark can coexist with a slow game archive. Over time, the voltage thresholds of NAND cells can shift. If error correction cannot recover the data on the first read, the controller may try again with a different reference voltage. You can get the correct bytes back and still wait longer for them.

**Scan the same folder twice while the drive is idle.** Look for dips in the same files. Temperature and background activity can also slow reads. [How to interpret the results](docs/GUIDE_16_EN.md#retention)

## Your first scan

[Wizard target and file size settings](assets/screenshots/v16.2.3/en/wizard.png)

1. **Download** the EXE and its `.sha256` file from the [same release](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/latest). [Verify the checksum](docs/GUIDE_16_EN.md). The EXE is unsigned and in-app installation is disabled. Keep Windows protections enabled.
2. **Choose Wizard** in the header. New installations open in Pro. Click your data drive and choose **Start Scan**. The Wizard checks the drive and suggests settings.
3. **Review the findings.** Amber bars mark groups with slow reads. Check measured bytes and skipped files to see what the scan covered. Refresh requires confirmation.
4. **Check the difference.** After a refresh, remeasure the affected files. Schedule a later check to see whether the improvement lasts.

> **Back up important files before refreshing.** If the SSD reports read errors or critical SMART warnings, prioritize data recovery. A slow read alone does not establish that the SSD is failing.

<a name="screenshots"></a>

## From a dip in the chart to a file on disk

Select a slow region in **Benchmark**. With a matching NTFS scan map, Pro shows which files overlap it. Here the dip falls inside `textures.pak`. You can narrow the refresh queue to matching files without writing anything. Benchmark reads the physical disk across partitions and requires administrator access.

![The highlighted benchmark dip overlaps textures.pak](assets/screenshots/v16.2.3/en/benchmark.png)

## Explore Pro

| What you want to know | Where to look |
|---|---|
| Can I check just my games? | **Games** selects libraries, folders or archives. Launcher checks help avoid conflicts during updates. |
| Is the drive running as expected? | **Overview** shows temperature and available SMART data. Check PCIe link speed and width, or run a read-only Scan or Benchmark. |
| Is one part of a large file slow? | **Scan** compares average speed and P5, the slow end of the measurements. Inspect block latency, file age and scan coverage in SSD Lab. |
| Is a refresh worth the writes? | **Refresh** estimates time saved per read and lets you cap logical writes. Selective NTFS moves can target slow ranges within a file. |
| Did the change last? | **Heatmap** compares before, after and differences. **History** tracks repeat measurements and follow-up checks up to 180 days. |

**New in v16.2.3** · In Pro, open **SSD Lab** beside **Settings** for 13 tools, from SMART history to Benchmark. Calibration, limits and exclusions stay in Settings.

![SSD Lab · History and SMART](assets/screenshots/v16.2.3/en/lab.png)

[![Pro drive overview and shortcuts](assets/screenshots/v16.2.3/en/overview.png)](assets/screenshots/v16.2.3/en/overview.png)

![Scan with simulated results](assets/screenshots/v16.2.3/en/scan.png)

In this separate example, 20 of 24 refreshed files returned above the speed threshold. The right-hand map shows where the share of slow bytes fell (green) or rose (red). Grey areas have no matching measurements.

![Slow bytes before and after refresh and the difference in percentage points](assets/screenshots/v16.2.3/en/heatmap.png)

## Share your measurements

Choose **Share results** after a scan or refresh. Review the English summary, select **Copy**, then **Discuss results**. Paste and submit it yourself on GitHub. The summary includes numeric results and omits paths, file names, drive identifiers and logs.

[Repeated scans](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/2) · [Refresh results](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/3) · [Feature requests](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/4) · [FAQ](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/5) · [SSD poll](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/7)

<details>
<summary>Preview the sharing dialog</summary>

![Preview the summary before copying it](assets/screenshots/v16.2.3/en/community.png)

</details>

**Wizard → Target → Minimum file size.** Automatic uses 4 MiB on the Windows volume and 8 MiB elsewhere. Choose 1, 16 or 64 MiB, all non-empty files (0 MiB), or a custom whole number in MiB. A 16 MiB minimum includes files exactly 16 MiB in size. Small files may take longer to scan and give less accurate readings. Run a fresh Scan after changing the minimum. Refresh uses the resulting queue after confirmation. Exclusions and the write cap still apply. This session setting leaves Pro unchanged.

## How v16.2.3 was tested

[![Windows regression and build](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml/badge.svg?branch=main)](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml)

- **708 regression tests** passed on both the modular application and the standalone script.
- **555 WebView2 checks** passed, along with 66 independent imports and a packaged EXE startup check.
- **Failure scenarios** included cancellation, failed journal writes and stale device maps. These used simulated operations. The release checks did not perform a live system refresh, physical benchmark or TRIM.

Development and review involved OpenAI Codex and Google Gemini. See the [test report](docs/TESTS_16_2_3.md) and [Windows build for this release](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml) for the recorded results.

## Choosing a method

**Wizard** detects the Windows volume and selects V4 for the system, V1 for data or the applicable data queue method. In **Pro**, selecting a method sets its switches. You can adjust V1–V3. V4 locks its safeguards.

| Method | Operation | Considerations |
|---|---|---|
| **V1 · Safe Replace** | Creates a temporary copy, verifies SHA-256 and swaps files with ReplaceFileW. | Requires space for a copy. Checks content and metadata before deleting the backup. |
| **V2 · System Hybrid** | Selects V1 or NTFS Move per file based on path and hard links. | System items do not fall back to V1 when Move is unavailable. Optional fallback to Move for regular files. |
| **V3 · Pure NTFS Move** | Relocates clusters within the volume without creating a backup copy. | Requires administrator rights and local NTFS. SHA verification defaults to on. |
| **V4 · System Safe** | Requires a completed protected Scan of the same volume and uses Move with fixed safeguards. | Some files remain unavailable on a running system. |

**V4 Full** includes eligible fast files and may substantially increase writes. SSD firmware controls physical NAND writes.

## Guides and support

[First measurements](docs/GUIDE_16_EN.md) · [User guide](docs/USER_GUIDE_EN.md) · [Technical specification](docs/TECHNICAL_SPEC_EN.txt) · [Build from source](docs/BUILD_12.md) · [Czech documentation](README_CS.md)

[Security](SECURITY.md) · [Privacy](PRIVACY.md) · [Code signing](CODE_SIGNING.md) · [Uninstall](docs/UNINSTALL.md)

[Contribute](CONTRIBUTING.md) · [Ask a question](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions) · [Report a bug](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues/new/choose) · [Support on Ko-fi](https://ko-fi.com/tarkin94) · [PayPal](https://paypal.me/Tarkin94)

## License

SSD Gentle Refresh is licensed under the [GNU General Public License, version 3 only (GPL-3.0-only)](LICENSE) — Copyright (c) 2026 **Tarkin94-a11y**.
Provided *"as is"* without warranty of any kind.

See [third-party notices](docs/THIRD_PARTY.md) for the licenses of bundled components.
