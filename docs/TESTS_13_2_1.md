# SSD Gentle Refresh 13.2.1 — local Windows x64 checks

548 Python tests and 450 WebView2 checks passed. The 13.2 to 13.2.1 upgrade used isolated copies. A read-only scan of 12 temporary files totaling 576 MiB finished without errors or SHA-256 changes. V4 locks, file changes and failures were simulated. No live system drive was refreshed.

- Regression coverage includes persistent sharing errors 32 and 33, access denied, changed files, a successful retry, conflicting volume history, disk reservation, legacy SMART records, database repair, vetoed exit, diagnostics-only restrictions, restore-point dialog cleanup and post-move hash evidence.
- A temporary NTFS directory was used to check a valid recovery copy, an incomplete source and a wrong digest. The original stayed intact.
- Edge used simulated data for the illustrated wizard in both languages. WebView2 ran the interactive checks with a simulated backend.
- Simulated temperatures paused reads at 70 °C, held at 61 °C and resumed at 60 °C. PowerShell returned the expected value under process supervision.
- An isolated v13.2 updater started v13.2.1, kept the previous executable and preserved a test history entry.
- No live V4 refresh, deliberate power cut or destructive operation on user files. Hardware-specific behavior on storage bridges, removable BitLocker volumes, 32-bit Windows compatibility paths and individual launchers remains to be verified.
- PyInstaller warned about pycparser.lextab and pycparser.yacctab. The packaged application started during the upgrade test.

The EXE is unsigned. The updater checks the downloaded file against its SHA-256 digest. Authenticode publisher verification is not active yet. Keep Windows protections enabled.
