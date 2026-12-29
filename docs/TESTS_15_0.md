# v15.0 • Local Windows release checks

| Check | Result |
| --- | --- |
| Generated standalone script compared with modules | Matched |
| Python regression suite against the modules | 645 passed |
| Same regression suite against the standalone export | 645 passed |
| WebView2 interface checks in English and Czech | 504 passed |
| Independent imports | 66 passed |
| Packaged modules, embedded UI and hidden EXE startup | Passed |

The same Python tests ran against two representations of the application. UI checks use simulated data, including the benchmark curve. Release checks did not refresh a live system volume or establish performance gains on particular hardware. See [build instructions](BUILD_12.md) for reproduction. The release executable is unsigned.

SHA-256 of `SSDGentleRefresh_v15.0.exe`

`62cbfff2010fe3349f30adb459b7fc5485d5bfad5c540d5a09ac2f8fbf82a551`
