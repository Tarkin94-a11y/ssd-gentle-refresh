# Contributing to SSD Gentle Refresh

The project uses [GPL-3.0-only](LICENSE). See [third-party notices](docs/THIRD_PARTY.md) for bundled libraries.

## Start with a read-only observation

You can help without running Refresh. Pick a small folder, run Scan twice with identical settings and compare measured bytes, skipped files and read speeds. Results that show no slowdown are useful too.

- [Share measurements or ask a question](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions). English and Czech are welcome.
- [Report a reproducible bug or suggest a feature](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues/new/choose). Search existing reports first.
- Follow the [security policy](SECURITY.md) for suspected vulnerabilities. Never post raw logs, serial numbers, private file paths or identifying screenshots.

For measurements, include the app and Windows versions, SSD model, connection, scan scope, thresholds, temperature and background activity when available. Label simulations clearly. If you already have before and after results, state the method, logical write volume and time between checks.

## Code changes

1. Start a branch from main. Keep the change focused and explain the user-visible effect.
2. Edit the modules in app. Regenerate the standalone script with `python tools/assemble.py` when needed. Do not edit the generated script directly.
3. On Windows with Python 3.13 and WebView2, install dependencies with `python -m pip install -r requirements.txt`. Run the following checks from the repository root.

```powershell
python tools/assemble.py --check
python tools/regression.py --modules
python tools/regression.py
python -X utf8 tests/test_ui_100.py
```

Add a regression test for bug fixes. For interface changes check English and Czech, light and dark themes, Wizard and Pro. For write or recovery changes describe how cancellation, identity changes and errors are handled. Use mocks or disposable test volumes. Never use a live system drive or personal files for write tests.

List checks you ran, failures and anything you could not verify. Keep binaries, logs and local settings out of pull requests. See the [build guide](docs/BUILD_12.md) and [code of conduct](CODE_OF_CONDUCT.md).
