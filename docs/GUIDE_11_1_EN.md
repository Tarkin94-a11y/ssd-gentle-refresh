## 11.1 · Stable shortcuts and in-place updates

Run v11.1 as a standard user from your existing application folder. Select **Create or update desktop shortcut**, then **Create and launch stable copy**. The shortcut points to SSDGentleRefresh.exe in the same folder. Install subsequent releases via **Updates → Update now**. Startup checks, automatic downloads and installation on exit are optional and off by default.

Close any running jobs and applications first. Versions up to v11.0 only download the file, so start v11.1 manually once. Verify the old shortcut target and back up your data folder. Settings, history and the queue stay in place when using the same writable directory. Data from a different directory is not imported. Avoid using the Updates cache as your installation directory.

Select the Start menu option if desired. Setup manages SSD Gentle Refresh.lnk only. Renamed shortcuts and older binaries stay in place. Setup refuses to overwrite an unrelated link or different stable binary. Choose portable mode to keep versioned files and manual updates. Reopen setup under Pro → Updates.

![Setup in Czech](../assets/screenshots/v11.1/Setup.png)

### Installing later releases

- **Update now** saves settings, closes the app and starts the updater. It checks GitHub metadata again, checks size and SHA-256 and replaces only the stable executable. Internet is required at installation time. Jobs, diagnostics-only mode and elevated execution block installation.
- **Restart after updating** launches the new version. If disabled, the helper checks WebView2 startup in a hidden window and closes it.
- **Retain backup** keeps Previous.exe under sgr20.update-… beside the stable EXE. Otherwise the temporary backup is removed after successful startup or on the next normal launch. It contains only the executable.
- **Download and verify only** uses %LOCALAPPDATA%\SSDGentleRefresh\Updates. Manual checks do not enable automation.
- Enable startup checks, automatic download and install on exit in sequence. From the next launch, an available upgrade can be queued for normal exit in that session. Exit installation retains the backup and uses a hidden startup test. Disabling automation cancels the queued installation. Closing during a job skips the installation.

![Simulated v11.2 in Czech](../assets/screenshots/v11.1/Updates.png)

If startup fails, the helper attempts to restore the previous executable. A locked or changed file can require manual recovery. Close all instances and check the reported backup location. Verify the previous executable before restoring it under the stable name. Keep Windows protections enabled. Rollback does not restore user data or guarantee recovery after power loss.
