# Windows verification · v13.0.1

498 Python tests passed under normal Windows permissions after two failures in the restricted sandbox. 428 WebView2 checks passed. Edge verified both alternating phases in light and dark modes and steady lights with reduced motion. The isolated v13.0 to v13.0.1 update verified the backup and database marker. No live SSD refresh was performed for this patch.

Portable EXE SHA-256 be6eef3284baf6aea18a794145db62a9e62e7fe6b86ebfcb0a6672564befbe7d

# Windows verification · v13.0

- 498 Python regression tests and 428 WebView2 checks passed locally.
- Edge wizard scenarios used simulated results and writes. Checks covered light and dark themes, language, seasonal controls, changed queues, diagnostic mode, errors, stopping and cancelling confirmation. No live system drive was refreshed in this wizard test.
- The isolated upgrade probe launched the v13.0 executable from a v12.0 installation copy and checked backup retention and a SQLite marker.
- [GitHub Actions on the release code](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/runs/51612815437) passed. See [build procedure](BUILD_12.md). The published portable build was made locally and is unsigned.

## SHA-256

- dist/SSDGentleRefresh_v13.0.exe — dcda36ae9b9bbdf6bcb32a9c381e6c17b3403065be66dc40ba5e1eb91ff1937a
- src/ssd_gentle_refresh_v13.0_webview.py — c08d8ac001ff15b69d167da145ecc2dfd7560d3651bd36a50d61fb53f9f32aa7
