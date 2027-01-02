# SSD Gentle Refresh 16.2.4 · Windows verification

The same 713 regression tests run against the modules and the assembled Python script. The WebView2 suite contains 563 checks across both languages.

- Simulated ISO and selective reads exercise repeated guard calls, pause and cancellation, progress and a critical SMART warning with cooling disabled.
- WebView2 checks cover incomplete drive entries, a visible alert inside SSD Lab and cancellation of a nested confirmation without closing the Lab.
- The [Windows workflow](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml) checks package metadata, checksums, SBOM and startup on a separate Windows runner.

These tests do not deliberately overheat hardware or perform a live system refresh. The EXE is unsigned.
