# SSD Gentle Refresh 16.0.1 verification

The [Windows workflow](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml) records the results for each commit.

- **697 regression tests** passed against both the modular source and the assembled standalone script (`ssd_gentle_refresh_v16.0.1_webview.py`), adding a test for nested `EBWebView` directory denial during WebView2 startup.
- **544 WebView2 checks** passed, including removal of the duplicate top-bar `SSD Lab` button and redundant user/admin status badge, plus tooltip state on the navigation tab.
- **67 independent module imports**, release version/metadata checks (`release_checks.py`), source assembly (`assemble.py --check`), and packaged EXE startup checks.
- Windows CI also runs `webview_retry_smoke.py` and the `standalone` clean-host desktop launch check against the built artifact.

These checks do not include a live system volume refresh, physical benchmark, TRIM or antivirus certification. The executable is unsigned. Keep Windows protections enabled and stop if a security product blocks it.
