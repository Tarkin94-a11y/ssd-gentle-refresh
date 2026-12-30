# Security Policy

The v15.0.3 release is unsigned. [Signing policy](CODE_SIGNING.md) · [Privacy](PRIVACY.md) · [Test scope](docs/TESTS_15_0_3.md).

## Self Update in v15.0.3

This build has no pinned certificates. Installation via the updater is disabled. Downloads are checked against the release SHA-256 digest. A separate updater checks the latest immutable GitHub release again before replacing the stable file. This requires internet and trusts GitHub metadata. The executable is not Authenticode-signed. Run from a trusted local folder writable only by trusted users. Do not elevate for installation. The app preserves the Windows Internet zone marker when copying downloaded files. Startup checks, automatic downloads and exit installation default to off for new users. Rollback is best effort, applies only to the executable and can fail if Windows locks the file. See [the upgrade guide](docs/GUIDE_11_1_EN.md).

## Local diagnostics (v11.0+)

Selected game folder paths and filters are stored locally in settings and scan queues. Review paths before sharing reports. File history can contain paths, modification times, block offsets, logical addresses and measurements. Device survey history retains up to 30 passes per device layout even when file history is disabled. Local game discovery reads available manifests, registry entries and standard installation directories. The game guard checks process paths locally. Review reports before sharing. Neither Quick Scan creates a refresh queue. The LBA scan reads across partitions.

## Offline & Privacy Guarantee
- **Offline by default** — the updater contacts GitHub only on request or if the user opts into startup checks. In Pro, clicking Updates next to Defaults immediately requests release metadata. Downloading requires a separate click. The updater sends a versioned User-Agent and does not send scan results, file names, disk telemetry or a GitHub access token.
- **Update verification** — releases require a public stable immutable release from Tarkin94-a11y/ssd-gentle-refresh. It checks the expected versioned filename, HTTPS source, size and SHA-256 from the GitHub API before saving. Downloads go to %LOCALAPPDATA%\SSDGentleRefresh\Updates (NTFS named streams required) with Internet zone metadata and an on-disk verification step. Unsigned builds block updater-driven installation; this integrity check trusts GitHub metadata and does not independently verify a publisher signature. Users with GitHub CLI can additionally run gh release verify-asset v15.0.3 SSDGentleRefresh_v15.0.3.exe.
- **Diagnostics** — file scans can update local history. The whole-disk scanner opens the selected device for reading only, discards the raw bytes and keeps aggregate results in memory. Confirm the device number, as this includes all partitions.
- **Data integrity** — `v1 Safe Replace` writes to a temporary copy, verifies SHA-256 before swapping via `ReplaceFileW`, and preserves NTFS timestamps and extended attributes.
- **Concurrency protection** — a kernel `Global\SSDGentleRefresh_Disk_<N>` Win32 mutex prevents two instances from running simultaneously on the same physical SSD.

## About Windows SmartScreen Warnings
The prebuilt Windows `.exe` is compiled with PyInstaller (`--onefile`) and is currently **not Authenticode-signed**. Because every unsigned release produces a new file hash with no Microsoft reputation yet, Windows Defender SmartScreen may display *"Windows protected your PC"*.

How to verify and run safely:
1. Check the SHA-256 hash against the `.sha256` file attached to the GitHub Release.
2. Inspect the transparent build workflow in `.github/workflows/build-windows.yml`.
3. Alternatively, build locally with `build.bat` or run directly from source using Python:
   ```powershell
   pip install -r requirements.txt
   pythonw src\ssd_gentle_refresh_v15.0.3_webview.py
   ```

## Reporting a Vulnerability
Please [report vulnerabilities privately](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/security/advisories/new) through GitHub Security Advisories. Do **not** attach personal `.jsonl` logs or unredacted folder paths to public issues.


## Windows checks in v11.3

[Windows protection and limitations](docs/GUIDE_11_3_EN.md). A restore point is optional and cannot replace a verified backup. No automatic Windows repair, change of protection settings or rollback is requested.
