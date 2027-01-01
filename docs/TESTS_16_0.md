# SSD Gentle Refresh 16.0 verification

The [Windows workflow](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml) records the results for each commit.

- Run 696 regression tests against both the modular source and the assembled Python script. Update fixtures use a hypothetical newer release to exercise download and installation checks.
- Run 544 WebView2 checks, including light mode with an old dark preference and disk illustrations for USB, HDD and high drive indices.
- Check independent module imports, release metadata, source assembly and the packaged Windows EXE. Compare the published SHA-256 with the build output.
- Capture the English and Czech interfaces using simulated drives. No sample results are bundled into the application.

These checks do not include a live system volume refresh, physical benchmark, TRIM or antivirus certification. The executable is unsigned. Keep Windows protections enabled and stop if a security product blocks it.
