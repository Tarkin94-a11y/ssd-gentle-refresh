# Privacy and local data · v12

SSD Gentle Refresh uses local files for settings, recovery and comparisons. There is no usage analytics service or account requirement.

- The portable copy first tries its own directory, then %LOCALAPPDATA%\SSDGentleRefresh and temporary storage if necessary. Check the application's folder command to identify active files.
- ssd_gentle_refresh_config.json and sgr20.options.json contain preferences, targets, exclusions and scheduled actions. ssd_gentle_refresh_queue.json may contain full paths, NTFS identities, file sizes, timestamps and measured regions.
- ssd_gentle_refresh_log.jsonl and sgr20.sqlite can include file names, hashes, speeds, hardware identifiers, temperature, Windows diagnostics and operation or recovery records. SQLite may also create WAL and SHM files. Turning history off limits Scan history. Existing records, recovery journals and some Refresh records remain.
- Game mode checks local process names, paths and launcher markers. It does not sign in or request game credentials. File reads and verification stay local. V1 creates temporary copies and may leave backup data for recovery.
- Optional update checks contact GitHub and its download hosts. Requests expose network details such as IP and a versioned user agent. Automatic checks or downloads depend on your saved settings. Windows networking, certificate checks, WebView2 and files stored in cloud-synced folders follow their own settings.
- Reports and screenshots may expose names and paths. Review and redact before sharing. No automatic report submission.
- Data stays until removed or replaced. See [removal](docs/UNINSTALL.md).

Third-party policies relevant to optional updates and the Windows web runtime include the [GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) and the [Microsoft Privacy Statement](https://privacy.microsoft.com/privacystatement).
