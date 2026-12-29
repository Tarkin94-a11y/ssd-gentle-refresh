# SSD Gentle Refresh 15.0.1 • Local verification

The modular application and the generated standalone script each passed the same 654 regression tests on Windows. The embedded interface passed 526 WebView2 checks. All 66 independent imports, the embedded content check and the packaged hidden startup check passed.

The fault tests used simulated moves, journal write failures and synthetic device maps. They cover cancellation, closing an unverified entry without marking it verified, stale device identities, invalid extents, failed queue sorting and switching modes with a modal open. No live system refresh, physical benchmark or TRIM was performed. The executable is unsigned.

SHA-256 of `SSDGentleRefresh_v15.0.1.exe`

`8358dfb1b2add44a7c22cc652d459d9fd995688c0e91d227a9f51e0b0984e560`
