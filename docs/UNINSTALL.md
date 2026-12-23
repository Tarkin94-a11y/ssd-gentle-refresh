# Remove SSD Gentle Refresh

1. Stop active jobs, let the current guarded operation finish and review SSD Lab recovery. Resolve pending backups before deleting anything. Disable scheduled actions, automatic downloads and installation on exit. Exit all copies.
2. Check shortcut targets. Remove only shortcuts pointing at this application from Desktop and Start, then remove its versioned EXE and any stable SSDGentleRefresh.exe copy. Check the Updates subdirectory under %LOCALAPPDATA%\SSDGentleRefresh.
3. To retain history, copy the closed database and its sidecars, configuration, reports and logs to a private backup. For a clean removal delete only files identified in [Privacy](../PRIVACY.md) from the actual application data folder. Review update staging folders, reports and temporary WebView2 profiles separately. Do not delete a shared folder or game library.
4. Leave shared Windows components and WebView2 installed. Deleting the tool does not undo earlier file replacements or NTFS moves.

## Odinstalování

Zastav úlohy, nech bezpečně dokončit rozpracovanou operaci a zkontroluj Obnovu v SSD Lab. Vypni plánování a instalaci při ukončení. Po zavření programu ověř cíle zástupců a odeber pouze zástupce a EXE aplikace. Historii a konfiguraci můžeš zálohovat. Pro úplné odstranění zkontroluj soubory v [přehledu dat](../PRIVACY.md), včetně případné složky Updates. Nemaž celé sdílené adresáře ani nevyřešené zálohy. WebView2 ponech v systému. Odinstalace nevrátí změny souborů.
