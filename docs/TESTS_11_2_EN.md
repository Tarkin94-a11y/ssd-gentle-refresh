# 11.2 verification on Windows

- 409 Python tests passed, including 17 new checks in test_full112.py. They cover scope mismatches, backup confirmation and expiry, changes to the budget, file contents and minimum size, maintenance detection, queue persistence and fast files.
- 416 checks passed in WebView2. An additional browser test with simulated data exercised the confirmation flow and over-budget lockout.
- Windows read a temporary file with a partial final block. Its byte count and SHA-256 matched the reference. The packaged executable returned v11.2 in the startup probe.
- V4 Full cluster moves and maintenance scenarios were simulated. A live operating system volume refresh, physical NAND placement and sustained performance gains were not verified.
