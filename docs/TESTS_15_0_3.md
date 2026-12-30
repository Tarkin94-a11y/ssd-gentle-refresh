# Windows checks for v15.0.3

| Check | Local result |
| --- | --- |
| Modular application and standalone script | 681 tests passed in each configuration |
| WebView2 | 531 checks passed |
| Module imports | 66 passed |
| Packaged application | Embedded UI matched the source and the hidden startup probe passed |

The regression suite exercises deferred SHA verification above and below the speed threshold, identity and disk mismatches, missing process paths, scheduled integrity failures, damaged survey records, incomplete allocation records and extreme percentage calculations. Community tests use mocked browser launches and synthetic results, including private fields that must never appear in the preview.

Reproduce with [the build guide](BUILD_12.md) and [Windows workflow](../.github/workflows/build-windows.yml). Run `python tools/check_package.py dist/SSDGentleRefresh_v15.0.3.exe` after packaging.

Screenshots use simulated data. These checks do not establish SSD performance or exercise a live system refresh, physical benchmark or TRIM. The Windows executable is unsigned.
