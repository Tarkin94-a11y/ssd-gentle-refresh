# SSD Gentle Refresh 16.2 verification

The [Windows workflow](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml) records the results for each commit.

- **696 regression tests** passed against both the modular source and the assembled standalone script (`ssd_gentle_refresh_v16.2_webview.py`) after removing Quick Scan tests and retaining queue-selection validation as `test_invalid_queue_selection`.
- **541 WebView2 checks** passed, verifying removal of Quick Scan buttons/help text, the 14-tab SSD Lab layout with `Benchmark` at index `13`, the SVG disk design catalog, and safe model escaping.
- **66 independent module imports**, release version/metadata checks (`release_checks.py`), UI bundle verification (`test_ui_bundle.py`), source assembly (`assemble.py --check`), `webview_retry_smoke.py`, and packaged EXE startup checks.
- Windows CI also runs the `standalone` clean-host desktop launch check against the built artifact.

These checks do not include a live system volume refresh, physical benchmark, TRIM or antivirus certification. The executable is unsigned. Keep Windows protections enabled and stop if a security product blocks it.
