# SSD Gentle Refresh 16.1 verification

The [Windows workflow](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml) records the results for each commit.

- **697 regression tests** passed against both the modular source and the assembled standalone script (`ssd_gentle_refresh_v16.1_webview.py`).
- **544 WebView2 checks** passed, verifying model-to-SVG catalog matching (`CT4000T700SSD3`, `SKC3000`, `Samsung 990 PRO`, `WD_BLACK SN850X`, `Lexar NM790`, `MX500`), generic fallbacks (`HDD`, `USB SSD`, `NVMe Gen5`, `SATA SSD`), and safe escaping of arbitrary model strings.
- **67 independent module imports**, release version/metadata checks (`release_checks.py`), UI bundle verification (`test_ui_bundle.py`), source assembly (`assemble.py --check`), `webview_retry_smoke.py`, and packaged EXE startup checks.
- Windows CI also runs the `standalone` clean-host desktop launch check against the built artifact.

These checks do not include a live system volume refresh, physical benchmark, TRIM or antivirus certification. The executable is unsigned. Keep Windows protections enabled and stop if a security product blocks it.
