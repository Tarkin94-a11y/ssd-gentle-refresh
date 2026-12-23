# SSD Gentle Refresh 12.0 · Local test report

**Release status** · Passed the local checks below. Unsigned. The regression suite, UI checks and upgrade probe were rerun for the final build. Coverage and NTFS results refer to the same application source before final packaging. Tested on Windows x64 with Python 3.13, WebView2 and Edge. No tests overwrote a live operating system, a real Steam installation or a user's files.

| Check | Result |
|---|---|
| Python regression suite | 498 tests passed in the final run |
| WebView2 UI suite | 428 assertions passed |
| Additional browser checks | Czech light and English dark. V4 scope, Pro threshold, EZ on/off, map layers, cell selection and synthetic screenshots |
| Statement coverage | 7,345 of 8,615 Python statements, 85.26%, zero exclusions. 1,270 statements remain untested |
| Signed publisher policy | Matching, foreign signer and trust service failure simulated. No real signing certificate |
| EXE upgrade | Passed. Isolated v11.3.2 updater code staged a copy of the old EXE, swapped to v12.0 and launched the hidden WebView2 readiness probe. Verified tag, old backup hash and retained SQLite history marker. No GitHub transaction or changes to installed shortcuts |
| Packaging | Windows version resources and executable digest checked. Local inventory generated. [GitHub Actions](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml) reports hosted checks separately |

## What was measured

The Python suite alone covered 78% rounded. Adding the calibration and file integration probes brought coverage to 82.89%. The separate elevated virtual disk interpreter used Python line events restricted to the same SHA-256 source. Merging those observed lines with coverage.py gave 85.26%. WebView assertions are separate. See [reproduction](BUILD_12.md). Percentages describe statements, not path or hardware coverage.

Seven temporary 48 MiB files, 16 MiB blocks, one local volume. In the final pass the median rounded to 9,173 MB/s and both EZ and Pro received AVG 4,587 and P5 2,752.2 MB/s. A different block and disabled calibration did not reuse the profile. Quick Scan, link, insight and threshold probes passed. Repeated readings varied. These are fresh synthetic files, not a sustained SSD benchmark. SATA, USB, link limits and missing telemetry used simulated inputs.

Separate 8 MiB data samples exercised Scan → queue → V1/V2 replacement → Verify. SHA-256, size, last-write time and ACL stayed equal. New file IDs were matched. Before, immediate and repeat panels each covered 8,388,608 bytes per sample. HTML report checked. An unmeasured Full run correctly lacked a speed baseline. Tests also cover changed identity, bad digest, missing allocation information, history migration, dropped medians, budget, cancellation, space and launcher marker changes.

## Disposable NTFS disk

A new 1,536 MiB file-backed virtual disk was initialized with GPT and 4 KiB NTFS clusters. The harness rejected system/boot disks, checked the backing image identity, disk number and volume identity, then detached and removed its own image. Thirteen main scenarios passed.

- V1 replacement, V2 data and V2 hardlink routing, V3 NTFS Move.
- V4 correctly prevented a write without SMART. A separate hold check ensured missing telemetry was not persisted as a hardware alarm.
- Real NTFS operations with simulated healthy telemetry for V4 standard, selective and Full. This validates software paths only.
- Selective movement changed exactly 512 of 2,048 clusters. Interruption and resume moved all 2,048. An insufficient byte budget stopped without changing allocation.
- Queue reload with concurrent writer and file substitution retained the changed file and handled the released writer.

Extended VHD checks passed for V1–V3 swapped identities with matching size/time, fresh queue recovery, read-only mapping, full and sampled reads, per-file analysis, selective rereads, checkpoint restart and a full 1,610,612,736-byte read. Disk-full error paths used simulations. No physical power interruption was attempted.

## Limits

No physical SSD fleet, live game patch/client, real Windows restore, live system-volume refresh, public release download, Smart App Control acceptance or long-term elapsed-time study. Heatmap placement depends on available file extents. A gain or threshold outcome does not establish NAND refresh. Recheck data before further writes.

Source SHA-256 · 41a64c44ff232cb33eff386e952c0ad656758a3d6119660935d1f7f0ef851fd9

EXE SHA-256 · 71272ea7054f2f21fdba5ea32c7a8ae445bd9f92f2f0a021013ebd79b127f4d1
