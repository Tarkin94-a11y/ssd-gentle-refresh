<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selective cold-data refresh tool for NVMe / SATA / USB SSDs on Windows 10/11</strong><br />
  Measure file read speeds, select slow files and compare results before and after refresh.
</p>

<p align="center">
  <strong>Diagnostics</strong> — Quick Scan · SMART monitoring · PCIe link checks · Automatic speed profiles<br />
  <strong>Analysis</strong> — File age · Block latency · LBA heatmaps · Disk coverage · Game libraries<br />
  <strong>Refresh</strong> — V1–V4 methods · Write budget · SHA-256 verification · Temperature limits<br />
  <strong>Results</strong> — Before and after · Estimated time saved · Follow-up checks up to 180 days
</p>

<p align="center">
  <a href="README_CS.md">Czech documentation</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_EN.txt">Technical Spec</a> ·
  <a href="SECURITY.md">Security</a>
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-14.0-0ea5e9" />
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/network-offline_by_default-10b981" />
  <img alt="License" src="https://img.shields.io/badge/license-GPL--3.0--only-blue" />
  <img alt="Built with Codex · GPT-6.3 Astra" src="https://img.shields.io/badge/Built_with_Codex-GPT--6.3_Astra-0f766e" />
</p>

<p align="center">
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Support_me-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Donate-00457C?logo=paypal&logoColor=white" /></a>
</p>

**[v14.0 · Modular architecture, V1–V4 safeguards & Windows notification area](docs/TRAY_14.md)** · [Test results](docs/TESTS_14_0.md) · [Baseline and phases](docs/BASELINE_14.md) · [UI development](docs/UI_14.md)

The EXE now runs the modular Python package (`python -m app`), adds tray controls for hiding/pausing during tasks, unifies V1–V4 path/SMART/budget safeguards, and fixes post-audit edge cases covering reporting errors, hardlink checks, mounted system roots, contiguous retry guards, scheduler validation, tray rollback, and clean shutdown.

[Python modules and build instructions](docs/BUILD_12.md)

**[Previous release · v13.2.5 · Retention history validation](docs/GUIDE_13_2_5_EN.md)**

When calculating how long a refresh helped, the app skips and counts records whose timestamps produce an overflowing interval. Valid measurements still contribute to the median. The original database records are unchanged.

[![Wizard results with simulated data](docs/v13_2_1/outcome13-en.png)](docs/GUIDE_13_2_5_EN.md)

The EXE is unsigned. The updater checks the downloaded file against its SHA-256 digest. In-app installation is disabled until a trusted publisher fingerprint is configured. Keep Windows protections enabled. [Test report](docs/TESTS_14_0.md) · [Build](docs/BUILD_12.md) · [Privacy](PRIVACY.md) · [Code signing policy](CODE_SIGNING.md) · [Removal](docs/UNINSTALL.md)

**Windows safeguards** · [Windows checks, optional restore point and SMART thresholds](docs/GUIDE_11_3_EN.md) · [Changelog](CHANGELOG.md)

**[Download v14.0 for Windows x64](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v14.0)** · [User guide](docs/USER_GUIDE_EN.md) · [Setup and updates](docs/GUIDE_11_1_EN.md) · [Screenshots](#screenshots)

Scans can now continue at 60% estimated life if wear is the only issue. For the Windows volume, review integrity checks and an optional restore point before refresh. [Verification and limitations](docs/TESTS_11_3_EN.md)

## Find slow files before you write

Scan a folder, a game library or a drive. Compare average speed with the fifth percentile (P5) to spot files with slow sections. Review the suggested queue, choose which files to refresh and set a write limit. A later scan shows whether the improvement lasted.

**Back up important data first.** If the drive reports read errors or SMART warnings, prioritize data recovery. V4 Full includes fast files and may substantially increase writes. Speed reporting is optional in V4 Full.

## Screenshots

[![Windows protection with a simulated 60% SMART reading](assets/screenshots/v11.3/en/panel.png)](docs/GUIDE_11_3_EN.md)

[![V4 Full in Pro with simulated data](assets/screenshots/v11.2/en/full.png)](docs/GUIDE_11_2_EN.md)

The v11.1 Pro workspace and SSD Lab use simulated data. Select an image for a larger view.

[![Pro workspace with average and P5 read speeds across 48 GiB](assets/screenshots/v11.1/en/pro.png)](assets/screenshots/v11.1/en/pro.png)

| Quick Scan | File age | Disk coverage |
|:---:|:---:|:---:|
| [![Quick Scan](assets/screenshots/v11.1/en/quick.png)](assets/screenshots/v11.1/en/quick.png) | [![File age](assets/screenshots/v11.1/en/age.png)](assets/screenshots/v11.1/en/age.png) | [![Disk coverage](assets/screenshots/v11.1/en/coverage.png)](assets/screenshots/v11.1/en/coverage.png) |

| Game libraries | Write budget | Refresh results |
|:---:|:---:|:---:|
| [![Game libraries](assets/screenshots/v11.1/en/games.png)](assets/screenshots/v11.1/en/games.png) | [![Write budget](assets/screenshots/v11.1/en/budget.png)](assets/screenshots/v11.1/en/budget.png) | [![Refresh results](assets/screenshots/v11.1/en/results.png)](assets/screenshots/v11.1/en/results.png) |

| SSD connection | Speed profiles | Follow-up checks |
|:---:|:---:|:---:|
| [![SSD connection](assets/screenshots/v11.1/en/connection.png)](assets/screenshots/v11.1/en/connection.png) | [![Speed profiles](assets/screenshots/v11.1/en/profiles.png)](assets/screenshots/v11.1/en/profiles.png) | [![Follow-up checks](assets/screenshots/v11.1/en/schedule.png)](assets/screenshots/v11.1/en/schedule.png) |

## Choosing a method

**Wizard** detects the Windows volume and selects V4 for the system, V1 for data or the applicable data queue method. In **Pro**, selecting a method sets its switches. You can adjust V1–V3. V4 locks its safeguards.

| Method | Operation | Considerations |
|---|---|---|
| **V1 · Safe Replace** | Creates a temporary copy, verifies SHA-256 and swaps files with ReplaceFileW. | Requires space for a copy. Checks content and metadata before deleting the backup. |
| **V2 · System Hybrid** | Selects V1 or NTFS Move per file based on path and hard links. | System items do not fall back to V1 when Move is unavailable. Optional fallback to Move for regular files. |
| **V3 · Pure NTFS Move** | Relocates clusters within the volume without creating a backup copy. | Requires administrator rights and local NTFS. SHA verification defaults to on. |
| **V4 · System Safe** | Requires a completed protected Scan of the same volume and uses Move with fixed safeguards. | Some files remain unavailable on a running system. |

## Documentation

- [Scan, refresh, resume and build from source](docs/USER_GUIDE_EN.md)
- [Stable shortcuts and updates](docs/GUIDE_11_1_EN.md) · [Pro controls](docs/GUIDE_11_0_EN.md)
- [Game folders](docs/GUIDE_10_4_EN.md) · [EZ speed profiles](docs/GUIDE_10_3_EN.md) · [SSD Lab diagnostics](docs/GUIDE_10_2_EN.md)
- [Czech README and feature guides](README_CS.md)

## Support the Project

If **SSD Gentle Refresh** saved you time or revived your SSD, you can support future development:
- **Buy me a coffee on [Ko-fi](https://ko-fi.com/tarkin94)** (0% platform fee) or **support via [PayPal.me](https://paypal.me/Tarkin94)** (voluntary one-time tip):
  <br />
  <a href="https://ko-fi.com/tarkin94"><img src="https://img.shields.io/badge/Support_on-Ko--fi-ff5e5b?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Support on Ko-fi" /></a>
  <a href="https://paypal.me/Tarkin94"><img src="https://img.shields.io/badge/Donate_via-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate via PayPal" /></a>
- Star ⭐ this repository and share feedback in [Issues](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues).

---

## License

Released under the [GNU GPL v3.0 only](LICENSE) — Copyright (c) 2026 **Tarkin94-a11y**.
Provided *"as is"* without warranty of any kind.

This version uses GPL-3.0-only. Earlier MIT releases retain their original terms. Third-party components retain their own licenses.
