# SSD Gentle Refresh 15.0.5 · Local verification

Tested locally on Windows 11 x64 with Python 3.13.17 and pywebview 6.2.1.

| Check | Result |
| --- | --- |
| Modular sources and assembled Python script | 696 passed in each suite |
| WebView2 interface using fixtures | 542 checks passed |
| Independent imports | 67 passed |
| Negative release tests | 9 passed |
| Portable EXE | Embedded UI, modules, version, SHA-256, SBOM and hidden startup passed |

The [profile tests](../tests/test_webview1505.py) exercise separate session folders, simulated user and administrator roles, read-back failure, startup denial, exhausted retries, navigation restrictions and removal of seasonal UI.

The [desktop smoke test](../tools/webview_retry_smoke.py) injects an initialization failure on the first control and loads a local document in a replacement WebView2 control. A separate local test placed a file at the expected WebView2 directory in an isolated profile. The packaged EXE successfully started with its temporary profile and the test observed WebView2 writing to that folder.

The original Windows permissions error on the reported PCs has not been reproduced. Local execution used a standard account. This test does not establish behavior on an elevated host or a managed PC with a forced WebView2 profile, an antivirus verdict, or the safety of a live disk refresh. No user data was refreshed.
