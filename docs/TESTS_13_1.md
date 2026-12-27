# SSD Gentle Refresh 13.1 · Release verification

The Windows x64 release candidate passed 528 regression tests and 443 UI checks. The release executable was tested on isolated copies for an upgrade from 13.0.1, a 13.1 relaunch and rollback after a forced startup timeout.

## NTFS integration

A disposable 1.5 GiB NTFS virtual disk exercised V1–V4, hard links, selective moves, write limits, SMART holds, queue reload and read resumption. A substituted file was skipped after queue reload. The resumed read completed 1,610,612,736 bytes. The image was detached and removed.

## Limits

V4 selective and full runs used simulated SMART telemetry. Tests did not refresh a live system volume, issue a real TRIM, simulate physical power loss or cover every hardware bridge. The executable is unsigned. PyInstaller reported missing optional pycparser.lextab and pycparser.yacctab modules. Launch tests passed.

[Changelog](../CHANGELOG.md) · [Detailed notes in Czech](FIXES_13_1_CS.md)
