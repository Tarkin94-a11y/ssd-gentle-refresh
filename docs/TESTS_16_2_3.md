# SSD Gentle Refresh 16.2.3 verification

[Windows workflow](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml)

- 708 regression tests per layout, covering the modular application and the assembled script. The same cases run twice.
- 12 ISO tests cover localized dips, separated or transient dips, file changes, read errors, average-only mode, repeat checks, archive filtering and selective ranges.
- A simulated 100 GiB image contains 97 GiB at 5,000 MB/s and 3 GiB at 200 MB/s. AVG is about 2,907 MB/s and P5 is 5,000 MB/s. Both pass thresholds of 1,000 and 600 MB/s. The additional check rereads all 192 slow 16 MiB blocks and queues the image without writing to it.
- Four additional assertions exercise direct and queued confirmation summaries in English and Czech, including the write estimate and selective and adaptive settings.
- Ten new checks cover the Lab tab list, Benchmark navigation, Wizard calibration, Wizard tools and returning to Pro in English and Czech.
- 555 WebView2 checks, module imports, release metadata, SHA-256, SBOM, packaged startup and a separate Windows host launch check.

The ISO tests use synthetic block timings. No physical degradation, live system refresh, TRIM or antivirus verdict was tested. The executable is unsigned.
