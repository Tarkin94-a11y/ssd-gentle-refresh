# Security Policy / Bezpečnostní zásady

## Offline & Privacy Guarantee
- **100% offline** — zero network requests, zero telemetry, zero analytics, zero auto-updaters.
- **Read-only by default** — the app launches in `DRY-RUN` mode and never writes to your drives unless you explicitly switch to `APPLY` and confirm the modal.
- **Data integrity** — `v6 Safe Replace` writes to a temporary copy, verifies SHA-256 before swapping via `ReplaceFileW`, and preserves NTFS timestamps and extended attributes.
- **Concurrency protection** — a kernel `Global\SSDGentleRefresh_Disk_<N>` Win32 mutex prevents two instances from running simultaneously on the same physical SSD.

## About Windows SmartScreen Warnings
The prebuilt Windows `.exe` is compiled with PyInstaller (`--onefile`) and is currently **not Authenticode-signed**. Because every unsigned release produces a new file hash with no Microsoft reputation yet, Windows Defender SmartScreen may display *"Windows protected your PC"*.

How to verify and run safely:
1. Check the SHA-256 hash against the `.sha256` file attached to the GitHub Release.
2. Inspect the transparent build workflow in `.github/workflows/build-windows.yml`.
3. Alternatively, build locally with `build.bat` or run directly from source using Python:
   ```powershell
   pip install pywebview
   pythonw src\ssd_gentle_refresh_v9.19.1_webview.py
   ```

## Reporting a Vulnerability
Please report security issues privately by opening a draft advisory via GitHub Security Advisories (once the repository is public) or contacting **Tarkin94-a11y** through GitHub. Do **not** attach personal `.jsonl` logs or unredacted folder paths to public issues.
