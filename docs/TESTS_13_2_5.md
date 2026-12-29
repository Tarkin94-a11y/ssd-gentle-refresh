# v13.2.5 · Windows regression checks

All 582 Python tests and 454 WebView2 checks passed on Windows. The sandbox restricted the initial hardlink and ACL tests. The full suite passed outside the sandbox.

The new SQLite regression combines one valid 24-hour interval with positive and negative floating-point overflow and an oversized integer. Exactly three invalid rows are reported. The valid group retains one sample, its median is unchanged and strict JSON serialization succeeds. No live drive refresh was required.

Assembled Python source SHA-256 — `4dcb35bedcd47d43bde4092cc7aa052fff0dc7cbfbe6aabeba8ce32b341e7717`

See the [release assets](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v13.2.5) for the EXE checksum. The executable is unsigned.
