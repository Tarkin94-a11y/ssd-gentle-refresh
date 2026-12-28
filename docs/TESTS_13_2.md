# SSD Gentle Refresh 13.2 · Windows x64 verification

- 535 Python regression tests passed, including tests for selection cost, cluster rounding, caps, stale queues, calibration temperature and SMART alerts.
- 443 WebView2 checks passed with a simulated backend. Separate Edge scenarios exercised navigation, threshold propagation, the write cap, backup confirmation, cancellation, target changes, cooling options and the unified results view. Screenshots use simulated data.
- Checked a single seasonal toggle, unchanged header and control geometry, button hit testing, separate light and firework areas and reduced motion in Edge. Layout checks covered Wizard and Pro at widths of 1020, 1244 and 1600 pixels.
- A read-only scan measured 12 temporary 48 MiB files. All 603,979,776 bytes were accounted for, with no errors, no refreshed files and unchanged file hashes. The saved summary and HTML report were checked.
- The simulated thermal guard paused at 70 °C, stayed paused at 61 °C and resumed at 60 °C. Calibration uses a separate threshold below 60 °C.
- On isolated copies, the 13.1 updater launched 13.2, kept the previous EXE and retained a test history entry.

No live system volume was refreshed. These tests do not establish compatibility with every controller, bridge or game launcher. PyInstaller warned about pycparser.lextab and pycparser.yacctab. The launch test passed. The executable has no Authenticode signature.

[Release notes](../CHANGELOG.md) · [Guide](GUIDE_13_2_EN.md)
