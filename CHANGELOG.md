# Changelog

All notable changes to **SSD Gentle Refresh**. For the full historical technical specification, see [`docs/TECHNICAL_SPEC_EN.txt`](docs/TECHNICAL_SPEC_EN.txt) or [`docs/TECHNICAL_SPEC_CS.txt`](docs/TECHNICAL_SPEC_CS.txt).

## v11.1 · Self Update

Run v11.1 as a standard user from your existing application folder. Select **Create or update desktop shortcut**, then **Create and launch stable copy**. The shortcut points to SSDGentleRefresh.exe in the same folder. Install subsequent releases via **Updates → Update now**. Startup checks, automatic downloads and installation on exit are optional and off by default.

- Update now supports restart, a retained backup and automatic recovery on failed startup. Download-only and portable use remain available.
- [Český návod](docs/GUIDE_11_1_CS.md) · [English guide](docs/GUIDE_11_1_EN.md) · [Tests](docs/TESTS_11_1_CS.md)

## v11.0 · Pro sidebar and update shortcut

- Choose V1–V4 from one row. The method card explains how the selected method works and which permissions it needs. Pick V4 before the protected Scan.
- Expand just the settings you need. The sidebar remembers open groups, shows active option counts and marks locked settings. Scan and Refresh show different controls.
- Click **Updates** next to **Defaults** to open SSD Lab and check GitHub immediately. Download and startup checks remain separate choices.
- The graph, heatmap, queue, log, history and help retain their v10.4 tabs. EZ mode and the V1–V4 refresh algorithms are unchanged.

[English guide](docs/GUIDE_11_0_EN.md) · [Český návod](docs/GUIDE_11_0_CS.md) · [Test report (Czech)](docs/TESTS_11_0_CS.md)

## v10.4 · Game mode and multi-folder selection

Open **Game mode…** on the main screen or **SSD Lab → Games**. Select games or add folders on the same volume. Choose **Apply selection**, then **Game Scan**. When the target field shows a common parent, only the selected folders are scanned.

- Enable **Archives only** on the main screen. The extension filter includes .dat and .bin files. Review the queue before refreshing.
- Selections are saved locally. Known saves, settings and mods are excluded by default. V4 keeps these exclusions enabled.
- Running game and launcher checks are optional for scans and mandatory for refresh. Run a new Game Scan after changing folders or filters. Quick Scan does not create a refresh queue.

Back up important files and close games, clients and updates before refreshing. Use Diagnostics only for an initial scan.

[Český návod](docs/GUIDE_10_4_CS.md) · [English guide](docs/GUIDE_10_4_EN.md) · [Test report](docs/TESTS_10_4_CS.md) · [Screenshot](assets/screenshots/v10.4/game-selection.png)

## v10.3 · EZ thresholds and SSD Lab updates

- EZ shows the active PCIe link, threshold and method. Both scans resolve folder targets. Active generation and lane count determine system and data defaults. Missing telemetry is labeled. V4 protections remain enabled.
- SSD Lab uses a local update folder, records the Internet zone and verifies the saved EXE again. The existing app stays intact.
- [Český návod](docs/GUIDE_10_3_CS.md) · [English guide](docs/GUIDE_10_3_EN.md) · [Test report](docs/TESTS_10_3_CS.md)

## v10.2 · Choosing what to refresh

Select a drive in Pro. A check mark identifies the speed profile matched to the current PCIe generation. Disable automatic profiles in SSD Lab if preferred. Use Quick Scan to sample files and a regular Scan to create a refresh queue.

- **Age and files** groups files by age, explains possible slowdowns and offers per-file latency charts with block rereads.
- **Latency and LBA** adds device sampling. **Coverage** tracks bytes read and can resume interrupted Full passes.
- **Budget** proposes a selection based on estimated read time saved and write volume.
- **Games** selects game folders with archive filters and common save and mod exclusions.
- **Connection** shows reported link speed, width, firmware and volume information.
- **Results V1–V4** compares verified refreshes and estimates one sequential read. **Schedule** adds 30, 90 and 180 day checks.

[User guide](docs/GUIDE_10_2_EN.md) · [Český návod](docs/GUIDE_10_2_CS.md) · [Test report](docs/TESTS_10_2_CS.md)

### Obrázkový průvodce verzí 10.2

[Stáhnout PDF · 12 stran](docs/SSD_Gentle_Refresh_10_2_CS.pdf) · [Galerie snímků](README_CS.md#screenshoty) · [Screenshot gallery](README.md#screenshots)

Rozklikni název funkce pro postup a snímek obrazovky. Snímky používají ukázková data. Změny prahů pro EZ z verze 10.3 jsou v úvodu tohoto changelogu.

<details>
<summary><strong>1. Novinky v SSD Gentle Refresh</strong></summary>

**Pro → karta disku → SSD Lab**

Začni výběrem disku. Vpravo nahoře otevři SSD Lab. Sedm nových záložek najdeš za položkou Latence a LBA. Na menší obrazovce se část nabídky přesune na další řádek.

![Režim Pro](assets/screenshots/v10.2/pro.png)

**Chci zjistit, co je pomalé**

Pro rychlou orientaci otevři Quick Scan. Projdi pak soubory běžným Scanem a porovnej jejich stáří. U hry můžeš nejprve vybrat instalaci v záložce Hry.

**Chci se rozhodnout, co obnovit**

Rozpočet pomůže vybrat soubory. Výsledky V1–V4 a Plánování ukážou přínos a jeho trvání.

> Před obnovou měj zálohu. Při chybách čtení nebo varování SMART dej přednost záchraně dat.

</details>

<details>
<summary><strong>2. Automatický profil disku</strong></summary>

**Pro → SSD Lab → Nastavení → Profil podle generace**

Zapni Profil podle generace, klikni na Uložit nastavení a vyber nahoře kartu disku. Zatržítko u rychlého profilu ukazuje shodu prahu a minimální velikosti souboru.

![Automatický profil](assets/screenshots/v10.2/profiles.png)

**Co se nastaví v Pro**

Gen5 vybere 3 500 MB/s, Gen4 2 500 a Gen3 1 500. U všech je minimum 8 MiB. SATA a ATA mají 250 MB/s a 4 MiB. U USB a neznámé generace zkontroluj hodnoty ručně.

**Které volby zůstanou**

Výběr disku zachová metodu a ochrany. Ruční kliknutí na rychlý profil mění i metodu. Dole můžeš zadat minimální stáří ve dnech. Nula filtr vypíná. Po změně ulož nastavení a spusť nový Scan.

> V EZ 10.2 má systémový svazek pevně 1 000 MB/s a V4. Automatika podle šířky linky přišla až v 10.3.

</details>

<details>
<summary><strong>3. Je disk připojený naplno?</strong></summary>

**Pro → SSD Lab → Připojení**

Porovnej řádky PCIe a PCIe max. První popisuje současné připojení, druhý hlášené maximum. Číslo za × udává počet linek.

![Připojení](assets/screenshots/v10.2/connection.png)

**Jak číst ukázku**

Ukázkový disk hlásí Gen5 ×4, ale právě běží na Gen4 ×4. Profil Pro proto zvolí 2 500 MB/s. Pokud je pomalý celý disk, prověř podporu slotu a sdílení linek na základní desce.

**Když údaje chybějí**

Uvidíš také firmware, souborový systém, velikost clusteru a sektorů, TRIM, teplotu a dostupné údaje SMART. Rozhraní USB může část údajů skrýt. Pomlčka sama o sobě neznamená závadu.

> V 10.2 má Pro přednostně aktuální generaci. Když ji Windows nehlásí, použije hlášené maximum.

</details>

<details>
<summary><strong>4. Rychlá kontrola souborů</strong></summary>

**EZ → Quick Scan   /   Pro → SSD Lab → Quick Scan**

Vyber disk nebo složku, nastav hloubku a klikni na Quick Scan. Pro první orientaci stačí 0,25 %. Standard měří 2 % a Extended 10 % souborů v každé skupině podle stáří a velikosti.

![Quick Scan](assets/screenshots/v10.2/quick-scan.png)

**Co se přečte**

Ze souborů od 4 MiB vybere program nejvýše 512 vzorků na skupinu. V každém změří jeden blok 4 MiB. Pomalý blok přečte ještě dvakrát a použije prostřední ze tří rychlostí.

**Co dělat s výsledkem**

V tabulce je až 100 nejpomalejších vzorků. Porovnej první čtení a výslednou rychlost. Quick Scan nemění frontu. Pro výběr k obnově spusť běžný Scan stejného cíle.

> V EZ 10.2 mohl Quick Scan u podsložky použít 1 500 MB/s. Zkontroluj uvedený práh nebo jej nastav ručně v Pro.

</details>

<details>
<summary><strong>5. Výběr hry bez hledání cesty</strong></summary>

**Pro → SSD Lab → Hry**

Zavři hru, klienta a aktualizace. V seznamu klikni na jméno hry. Tím nastavíš cíl Scanu. Chybějící instalaci přidej přes Přidat složku pro aktuální relaci.

![Hry](assets/screenshots/v10.2/games.png)

**Co aplikace hledá**

Prochází známá umístění a dostupné registrace Steam, Epic, GOG, Ubisoft, EA a Battle.net. Změřeno GiB ukazuje objem už změřených souborů hry. Celá instalace může být větší.

**Jak omezit rozsah**

Ponech Jen herní archivy, pokud tě zajímají velké balíky dat. Program vynechává známé složky uložených pozic, nastavení a modů. Nestandardní cesty zkontroluj ve frontě ručně.

> Kliknutí na hru nastaví Scan. Změnou cílové cesty herní režim opustíš.

</details>

<details>
<summary><strong>6. Zpomalují hlavně stará data?</strong></summary>

**Pro → SSD Lab → Stáří a soubory**

V Nastavení zapni Historie a mapa, ulož změny a spusť běžný Scan. Po dokončení vyber běh a klikni na věkovou skupinu. Konkrétní soubor najdeš i podle části cesty.

![Stáří a soubory](assets/screenshots/v10.2/data-age.png)

**Jak číst barevný přehled**

Barva vyjadřuje podíl objemu pod prahem AVG. Šedá znamená chybějící měření. V příkladu mají nejmladší soubory průměr 4 120 MB/s a nejstarší 1 320 MB/s. Porovnej podobně velké soubory.

**Jak hledat příčinu**

Sleduj upozornění nad tabulkou. Výsledek může ovlivnit teplota od 65 °C, souběžná zátěž nebo výkyvy při opakovaném čtení. Pokud je pomalé vše, zkontroluj i Připojení a měření zopakuj v klidu.

> Stáří se počítá od poslední změny souboru. Skutečné datum zápisu do paměti NAND aplikace nezná.

</details>

<details>
<summary><strong>7. Která část souboru zdržuje?</strong></summary>

**Pro → SSD Lab → Stáří a soubory → klikni na cestu**

Pod tabulkou věkových tříd vyber soubor. Pruh ukazuje, kde byly při čtení nejvyšší prodlevy. V tabulce najdeš až 32 nejpomalejších bloků.

![Detail souboru](assets/screenshots/v10.2/file-detail.png)

**Jak číst jeden řádek**

Offset B je poloha od začátku souboru v bajtech. Vedle vidíš velikost bloku, rychlost, dobu čtení a případně počáteční logickou adresu LBA. P99 se ukáže od 100 čtení.

**Jak ověřit podezřelou část**

Klikni na číslo ve sloupci Offset B. Aplikace zkusí blok třikrát přečíst. Výsledky porovnej s původním měřením. Pokud je pomalý jen první pokus, může se projevovat zátěž nebo mezipaměť.

> Kontrolní čtení vyžaduje stejnou identitu souboru a svazku. Výběr ve frontě zachová.

</details>

<details>
<summary><strong>8. Vzorkování celého zařízení</strong></summary>

**Pro → SSD Lab → Latence a LBA → Celý disk**

Mapa LBA už existovala ve verzi 10.1. Verze 10.2 přidala volbu rozsahu čtení. Vyber kořen jednotky, spusť aplikaci jako správce a před potvrzením zkontroluj číslo a kapacitu fyzického disku.

![Celý disk](assets/screenshots/v10.2/whole-drive.png)

**Co znamenají procenta**

Quick 0,25 %, Standard 2 % a Extended 10 % rozkládají měření po adresním prostoru zařízení. Full čte celé zařízení. Test může zahrnout i jiné oddíly a volné místo na stejném SSD.

**Kdy to použít**

Pro kontrolu složky zvol Quick Scan. Pro hledání pomalé oblasti bez ohledu na soubory použij Celý disk. Podíl skutečně přečtených bajtů najdeš v Pokrytí.

> Test pouze čte. Full může trvat hodiny. Při chybě čtení se test zastaví.

</details>

<details>
<summary><strong>9. Mapa skutečného pokrytí</strong></summary>

**Pro → SSD Lab → Pokrytí**

Vyber uložený průchod. Mapa dělí zařízení na 512 oblastí. Kliknutím na políčko zobrazíš rozsah LBA, skutečně změřené bajty, nejvyšší latenci, datum a četnost překročení limitu.

![Pokrytí](assets/screenshots/v10.2/coverage.png)

**Co znamenají barvy**

Šedá značí bez měření, modrá částečné a zelená celé pokrytí. Oranžová označuje překročený limit latence a červená opakované překročení. Srovnávej průchody s podobným blokem a limitem.

**Jak navázat po přerušení**

Po zastavení Full vyber přerušený záznam a klikni na Pokračovat. Tlačítko se objeví jen u vhodného nedokončeného běhu. Program ověřuje identitu a rozložení disku. Uchovává posledních 30 průchodů.

> Na obrázku je hotový průchod. I při 100% pokrytí mohou být některé oblasti pomalé.

</details>

<details>
<summary><strong>10. Co obnovit při omezeném zápisu</strong></summary>

**Pro → běžný Scan → výběr ve frontě → SSD Lab → Rozpočet**

Zadej limit v GiB, vyber způsob řazení a klikni na Spočítat návrh. Aplikace vybírá z označených souborů ve frontě. V ukázce navrhuje tři soubory o celkové velikosti 6 GiB.

![Rozpočet](assets/screenshots/v10.2/budget.png)

**Jak vybrat pořadí**

Sekundy / GiB upřednostní větší přínos na jednotku zápisu. Největší úspora času zvýhodní celkový čas. Nejmenší zápis začne nejlevnějšími položkami. Odhad předpokládá dosažení rychlostního prahu.

**Jak návrh použít**

Ponechat zaškrtnutý jen tento výběr upraví aktuální frontu. Před potvrzením obnovy ji zkontroluj. Samostatný limit TBW platí dál. Návrh nemusí být optimální pro každou kombinaci souborů.

> Výpočet ani úprava výběru nespustí Refresh. Odhad zápisů programu se může lišit od interních zápisů NAND.

</details>

<details>
<summary><strong>11. Kolik času obnova ušetřila?</strong></summary>

**Pro → SSD Lab → Výsledky V1–V4**

Vyber svazek. Tabulka zahrnuje úspěšné obnovy od verze 10.2 s ověřením SHA a měřením před i po. Zobrazuje objem, zápisy, časový rozdíl a úsporu na GiB.

![Výsledky V1–V4](assets/screenshots/v10.2/results.png)

**Příklad z tabulky**

U V1 klesl odhad jednoho sekvenčního přečtení z 8 na 3,2 sekundy. Rozdíl je 4,8 sekundy. Při zápisu 8 GiB to vychází na 0,6 sekundy na GiB. Záporná úspora znamená zpomalení.

**Jak porovnat metody**

Experimentální srovnání vybírá podobné velikosti souborů, stejné bloky a blízké výchozí rychlosti. Pokud chybí srovnatelné záznamy, tabulka zůstane prázdná. Aplikace kvůli porovnání znovu nezapisuje.

> Čas načítání hry závisí také na procesoru a dekompresi. Jedna tabulka neurčuje nejlepší metodu pro všechny disky.

</details>

<details>
<summary><strong>12. Jak dlouho zrychlení vydrží?</strong></summary>

**Pro → SSD Lab → Plánování → Ověřit po 30, 90 a 180 dnech**

Zaškrtni dlouhodobé ověření a klikni na Uložit nastavení. Termíny se přidají k budoucím obnovám s ověřeným SHA‑256. Zvlášť lze zapnout kontrolu po 24 hodinách, 7 dnech a restartu.

![Plánování](assets/screenshots/v10.2/schedule.png)

**Kdy se kontrola provede**

Aplikace musí běžet a disk musí být připojený. Pokud se měření opozdí, uloží se skutečný čas. V Plánování můžeš také spustit čekající kontroly hned.

**Kde najdeš výsledky**

Ve Výsledcích V1–V4 sleduj dlouhodobé mediány a jednotlivé soubory. Porovnej rychlost těsně po obnově s následnou kontrolou. Tři tečky znamenají čekání a výstraha neúspěšnou kontrolu.

> Změněný nebo nedostupný soubor se nepočítá jako úspěšně ověřený. Kontroly nespouštějí automatický Refresh.

</details>

### Verification for 10.2

350 Python tests and 335 WebView2 checks passed on Windows. Isolated NTFS VHDX testing covered V1–V4, file mapping, 0.25%, 2% and 10% sampling, resuming after recreating the application backend, file integrity, block rereads, write planning and game filters. Successful V4 cases used simulated SMART. Game process detection and future schedules used fixtures and simulated time. Actual 180-day retention, live system SSD refresh and power failure were outside the test scope.

## v10.1 · Latency and LBA map

Open **Pro → SSD Lab → Latency and LBA**. Run a fresh Scan after upgrading. The latest snapshots of each kind are kept in memory until replaced or the app exits.

1. **Files.** A regular Scan plots block read times in 12 buckets from ≤0.25 to >256 ms. Background load can also increase latency. Compare runs with the same block size.
2. **LBA map.** Each of 512 cells shows the maximum observed latency in that region. Grey means unmeasured. Logical block addresses do not identify physical NAND locations.
3. **File lookup.** Enable History and map, run a file Scan, then click a cell or enter an LBA to see ranges, paths and offsets on ordinary single-partition NTFS volumes. Only measured files from the last Scan are indexed, up to 100,000 extents and 100 matches per lookup. Rescan after moves, refresh or partition changes.
4. **Adaptive block size.** Enable it in Settings. Auto next to the file threshold now also chooses a 1–16 MiB block based on the suggested speed. Rescan after changing it. Whole-device Auto independently times three reads at the start of the device and fixes one block size for the pass.
5. **Whole disk.** Run as administrator, select a drive root such as D:\ and check the disk number and size before confirming. The read-only test covers the entire device including other partitions and free space. It never writes sectors or adds items to the refresh queue. Requires a local volume with one disk extent. Stops on a read error. This may take hours, so monitor temperature. Back up first if the drive shows signs of failure.
6. **Before and after.** The paired histogram includes only SHA-256 verified files with matching read counts from the last refresh. V1 compares source and copy verification reads. Move compares reads before and after relocation. Caching can affect immediate results.
7. **Automatic retests.** Enable Retest slow blocks in Settings to read full blocks below the manual MB/s threshold twice more and use the median. Off by default. Selective mode keeps its own checks. Whole-device reads have a separate retry threshold, initially 20 ms.

## v10.0.1 WebView · Saved queue handling

Run a fresh Scan after upgrading from 10.0. Check the selection before applying a saved queue, especially after restarting.

- V1–V4 check file and volume identity. A substituted file is skipped even if size and modification time match. Rescan if required identifiers are missing.
- Selection changes are blocked during startup. A changed queue version requires a new confirmation.
- Failed saves block queue operations and attempt to quarantine the previous queue with a .stale extension. Resolve the storage error and rescan. If the rename also fails, restarting can reload an older selection.
- Reloading preserves measurement timestamps. Refresh requires a valid method.

## v10.0 WebView · Account-free updates

In Pro mode open **SSD Lab → Updates → Check version**. The app reads the latest public stable release and release notes from GitHub over HTTPS. No GitHub CLI, account or token is required. To upgrade from 9.19.11 or earlier, download the 10.0.1 executable manually from [Releases](../../releases).

- **Check at startup** is off by default. The switch on the Updates tab saves immediately. When enabled the app checks metadata at launch. Executables are downloaded only on request.
- **Not now** dismisses the notice. **Skip version** suppresses automatic notifications for that version. Manual checks still show it.
- **Download and verify** checks release immutability, file name, URL, size and SHA-256 against GitHub API metadata. It saves the new EXE beside the original. Close the old version before starting the new one. The app never launches or overwrites executables automatically.
- Downloads are disabled during jobs and in diagnostics-only mode. Anonymous checks cannot see private releases even if your browser is signed in. If authorized, download the EXE from Releases manually in that case.

## v9.19.11 WebView

- **SMART** – V4 stops and explains when required health or temperature readings are unavailable. Missing readings alone no longer create a persistent V1–V3 hold. This also covers 9.19.10 records containing only missing readings without evidence of a fault. Actual SMART alarms and serious media errors still block Refresh on the affected volume. Back up data and investigate the disk first. A successful V4 Scan with satisfactory telemetry clears the hold.
- **Locked files** – after the final sharing violation the file is counted once as locked. Close the application using it and retry the remaining queue. Repeat Scan if the file identity changed.
- **Fragmentation** – when contiguous moves are preferred, NTFS Move looks for space for an entire extent in the current bitmap window while retaining the configured transfer chunk size. If space is insufficient or taken by another process, smaller runs remain available. The log warns if fragment count increases. Results depend on available space.

## v9.19.10 WebView (local build, included in 9.19.11)

- Select **V4 System Safe** in the method list and run a fresh **Scan** after upgrading. Old V4 queues are rejected. Run as administrator for Refresh. Check the volume, disk number, Scan age, temperature, selected files and upper estimate against the write limit before confirming. Selective moves may write less.
- Below 24 hours the standard workflow applies. Between 24 and 72 hours the input SHA pass also checks speed and removes fast files from the queue. Partial operations use resume checks. Selective ranges are confirmed individually. Repeat Scan after 72 hours or if the timestamp is invalid.
- Before a system volume refresh the app checks for processes associated with updates, installers and driver servicing. If detected or unavailable, defer, check again or choose **Data only**. Only single-link files under Users outside AppData are eligible in that mode. Remaining candidates stay queued. Process detection is a heuristic and maintenance can start later.
- V4 requires local NTFS with a drive letter, volume GUID and one physical disk. It enforces Move, SHA-256, cluster checks, exclusions and a 70 °C limit. Auto-TRIM stays off even when enabled in SSD Lab. Temporary sharing violations are retried once before relocation. Unavailable queued files can be processed later.
- A V4 SMART alert, missing telemetry or serious media error records a hold on V1–V4 Refresh for that volume in the local database. Back up data and investigate disk health first. A successful fresh V4 Scan with satisfactory telemetry clears the hold. Scope is the volume GUID and this database. Manual TRIM remains separate.
- Enable **Verify after reboot** independently in SSD Lab for future SHA-verified files. Open the app after restarting and leave it running. The scheduler checks estimated boot time every minute with a two-minute tolerance. It measures read speed, validates SHA and records results in the database. Manual verification may process future checks early.
- V4 and HTML reports include SHA-verified file and byte counts, matched clusters, mapping failures, peak sampled temperature, changes in health and media errors, and incomplete verification. A dash indicates missing data. Results describe logical NTFS moves.

## v9.19.9 WebView

V3 uses NTFS Move only. V2, V3 and V4 share file and volume identity checks, file locking and per-request write budget enforcement. Enabling SHA requires a complete read before relocation. Confirmed hash mismatches and serious read errors stop further writes and Auto-TRIM.

Retry locked files, Prefer contiguous moves and Verify cluster relocation default to on in V3. Temporary sharing violations are retried once. Pending SHA checks can be completed in SSD Lab without rewriting data. Verification checks NTFS locations only. It cannot determine NAND placement. Preferring contiguous runs does not guarantee fewer fragments.

Rescan legacy queues without file identities. Interrupted moves record completed logical ranges. On a subsequent V3 run the application checks identity, SHA, ranges and the current NTFS mapping before resuming. If the checkpoint is unverifiable, rescan and inspect the file. Ignore history with a newly scanned queue allows restarting the operation from scratch, potentially increasing writes. Pending SHA verification still takes priority.

## v9.19.8 WebView

V2 keeps V1 Replace for regular data and NTFS Move for system paths and hard links. If Move is unavailable only ordinary data is processed. Existing queue entries requiring Move are retained. Run as administrator on local NTFS for Move.

“Retry locked files” defaults to on in V2. Temporary sharing conflicts get one more attempt at the end of Refresh. After a successful move only reading and SHA-256 are retried. Use “Finish verification” in the SSD Lab recovery list to check pending files without rewriting them. Run Scan again if file identity changes.

V2 checks file identity, timestamp, size, actual extents and remaining write budget before issuing moves. With SHA enabled a complete input hash is required. CRC errors, serious I/O errors or confirmed hash mismatches stop the run and prevent Auto-TRIM. Check disk health and backups before another run. Results and HTML reports distinguish methods and pending checks. Fallback and second-pass counts overlap other rows. The budget tracks logical operations requested by the program.

## v9.19.7 WebView

- V1 restores timestamps and attributes under the verification lock and checks creation time, modification time and managed attributes before deleting the backup. On failure it reports a conflict and keeps available copies. History uses the verified modification time. ReplaceFileW no longer ignores permission merge errors. This also applies to the replace step in hybrid mode.

## v9.19.6 WebView

- **Scan recommendations** let you select recommended files, select all slow files or dismiss the review. Refresh requires confirmation. Recommendations require a retest and AVG below 60% or P5 below 36% of the AVG threshold. Busy samples are excluded.
- **NTFS heatmap** supports 512, 2,048 and 8,192 regions with wheel zoom. Explore minimum speed, maximum block read time, age since file modification, slow block fraction, refreshed files, read errors and file AVG change. Locations reflect the original scan. Legacy scans retain the 512-region speed map.
- **Refresh results** compare matched AVG and P5 readings, slow block counts, bytes in faster, stable (±5%) and slower files, writes and temperature. Replace uses temporary copy read-back for the second measurement. Optional 24-hour, 7-day and reboot checks appear alongside the originating refresh in History.
- **SSD Lab → Settings** offers two optional write guards. Skip a file after two gains below 10% for the same volume, path, size and modification time. Stop a run when the median gain of the last ten verified refreshes falls below 10%.
- **SSD Lab → Updates** checks releases on request. Install a current GitHub CLI under Program Files\GitHub CLI or LocalAppData\Programs\GitHub CLI and sign in with access to this repository. The app runs gh release verify-asset before saving a new executable beside the original. Close the app and launch the new version. Launch the original to roll back. Both use the same local data folder. Operation is offline by default.

Includes editable v1–v3 presets, locked v4 safeguards, reset, seven exclusion groups and simplified EZ. EZ checks the Windows volume and selects v4 for the system, v1 for data or the applicable data queue method.

## v9.19.2 WebView (2026-12-21)

UX cleanup release on top of `v9.19.1 WebView`:

- **Intuitive `v1–v4` Refresh Method numbering** (ordered from simplest/safest data method to strictest OS protection):
  | Value | Czech label | English label |
  | --- | --- | --- |
  | `replace` | **`v1 Bezpečný přepis (kopie + SHA-256 — hry/data)`** | **`v1 Safe Replace (.tmp copy + SHA-256 — games/data)`** |
  | `hybrid` | **`v2 Systémový hybrid (Windows/WinSxS + v1 pro data)`** | **`v2 System Hybrid (Windows/WinSxS + v1 for data)`** |
  | `move` | **`v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše)`** | **`v3 Pure NTFS Move (FSCTL_MOVE_FILE for all)`** |
  | `safe` | **`v4 System Safe (pro C:\ — jen Move + přísné ochrany)`** | **`v4 System Safe (for C:\ — Move only + strict guards)`** |
- **Moved `System Safe` out of `SSD Lab → Settings` into the Method dropdown (`v4 System Safe`):**
  - Removed the duplicate `System Safe` checkbox from `SSD Lab → Settings` (8 switches remain).
  - Selecting `v4 System Safe` immediately displays `SSD Lab · v4 Safe` in the header, preserves `method: "safe"` in `last_config` (`config.json`) and `labPolicy()`, activates `opts["safe"] = True` with strict `NTFS Move` + mandatory `SHA-256` + `Anti-jitter` + thermal/SMART guards + `X_SYSTEM` exclusions on the backend, and normalizes `qWarnMethod` against `safe` queues.
  - Legacy `sgr20.options.json` with `safe: true` automatically migrates to `v4 System Safe` on startup; choosing `v1`/`v2`/`v3` cleanly overrides legacy `safe: true`.

![v1–v4 Method Dropdown with v4 System Safe](assets/screenshot_methods_v1_v4.png)

## v9.19.1 WebView (2026-12-21)

UX hardening patch release on top of `v9.19 WebView`:

- **Diagnostics-only visual & functional lock (`SSD Lab → Settings → Diagnostics only`):**
  - Enabling and saving **`Diagnostics only`** now immediately highlights `SSD Lab · Read only` / `SSD Lab · Jen čtení` in amber, switches back to **`Scan`**, and visibly **disables and greys out** **`Refresh (write)` / `Refresh (obnova)`**, **`TRIM (defrag /L)`**, **`Auto-TRIM`**, and **`+ TMP` / `+ BAK`** inside `SSD Lab → Recovery` with localized tooltips explaining why.
  - Blocks programmatic `setMode(true)` and `xrecover(..., "tmp"|"bak")`, and preserves the lock when `setControlsDisabled(false)` re-enables controls after a `Scan` finishes.
- **Clearer button & UI terminology (`DRY-RUN` → `Scan`, `APPLY` → `Refresh`):**
  - Updated 91 UI-facing strings across HTML, `I18N.cs`, `I18N.en`, Help, tooltips, confirmation modals, toasts, and `SSD Lab` (`Scan (read)` / `Refresh (write)`, `▶ Start Scan`, `▶ Refresh from Scan`, `▶ Start Refresh`, `Periodic Scan`, `Scan → Refresh`, etc.).
  - Internal machine keys (`apply`, `use_dry_queue`, `mode: "dry-run"`, `ssd_gentle_refresh_queue.json`, `sgr20.sqlite`, `sgr20.options.json`) remain untouched for backward compatibility.

![Diagnostics-only Mode Lock & Scan/Refresh Labels](assets/screenshot_diag_lock.png)

## v9.19 WebView (2026-12-21)

Major feature release integrating **SSD Lab** (diagnostics, SQLite history, safety profiles, crash recovery, scheduling, experimental selective cluster refresh), moving the **512-region NTFS Heatmap** into a dedicated main tab right next to *Measurement Graph*, and folding in the **post-replace destination verification** and **backup-directory exclusion** hardening from the v9.18 audit.

> **Important notes:**
> - Internal local data files remain `sgr20.sqlite` and `sgr20.options.json` for seamless compatibility with local pre-release builds.
> - *Selective Block Refresh* is marked **experimental**.
> - Observed `ReadFile` throughput cannot by itself prove physical NAND cell drift or physical NAND placement. Always back up important data before running `APPLY`.

### 1. Smarter Degradation Detection

#### Adaptive Speed Threshold *(off by default)*
Instead of relying solely on one fixed threshold across all file sizes, SSD Gentle Refresh can auto-calibrate per file-size class from the current run on the same volume (up to 200 samples per class). After 5 valid measurements, the class threshold becomes **50 % of the 75th percentile** (`floor(0.75 × (n − 1))`); `P5` remains `0.6 × AVG`.

| File size class | Illustrative reference speed | Example threshold (50 % of P75) |
| --- | :---: | :---: |
| `< 16 MiB` | `1,800 MB/s` | `900 MB/s` |
| `16 – < 64 MiB` | `3,200 MB/s` | `1,600 MB/s` |
| `64 – < 256 MiB` | `4,800 MB/s` | `2,400 MB/s` |
| `256 – < 1,024 MiB` | `5,500 MB/s` | `2,750 MB/s` |
| `≥ 1,024 MiB` | `6,000 MB/s` | `3,000 MB/s` |

*Values above are illustrative; the app computes live thresholds from your own SSD measurements.*

#### Slowdown Score (`0–100`)
Each measured file receives a composite score (`0–100`) weighting **AVG drop** (`30`), **P5 drop** (`20`), **worst block** (`10`), **slow-block fraction** (`15`), and **regression vs previous run** (`15`), plus `+10` for repeated dips, `−10` under heavy disk load, and `−5` when starting at `≥ 60 °C`.

| Score | Interpretation |
| --- | --- |
| `0–19` | No significant slowdown |
| `20–39` | Mild slowdown |
| `40–59` | Re-measurement recommended |
| `60–79` | Refresh candidate |
| `80–100` | Severe confirmed slowdown |

### 2. Selective Block Refresh *(experimental)*
For huge files (e.g. a `100 GiB` VM disk or game archive) where only a few zones read slowly, **Selective Block Refresh** merges repeatedly slow confirmed block ranges and moves only the affected NTFS clusters via `FSCTL_MOVE_FILE` — while still verifying file identity and full-file `SHA-256` before moving.

```text
100 GiB file (conceptual logical clusters)
[G][G][G][G][G][R][G][G][G][G]
[G][G][G][G][G][G][G][R][G][G]   G = fast regions
[G][G][G][G][G][G][G][G][G][G]   R = repeatedly slow regions
[G][G][R][G][G][G][G][G][G][G]
```

| Parameter | Full-file method | Selective method |
| --- | :---: | :---: |
| File size | `100 GiB` | `100 GiB` |
| Slow regions | `7.5 GiB` | `7.5 GiB` |
| Logically moved data | `100 GiB` | `7.5 GiB` |
| Theoretical move reduction | — | `92.5 %` |

*Note: Requires a completed `DRY-RUN` with identical mode and block size. Unconfirmed ranges skip the file; never silently falls back to full-file rewrite.*

### 3. Dedicated NTFS Heatmap Tab (moved next to Measurement Graph)
The **512-region NTFS logical cluster heatmap** (`Mapa a soubory`) has been moved out of the `SSD Lab` dialog into a first-class tab right next to **Measurement Graph** (`Graf měření | Heatmapa | Fronta | Výstup operací | Historie (.jsonl) | ? Nápověda`).

- **Legend:** red (`< 60 %` of threshold), amber (`< threshold`), green (`≥ threshold`), grey (no data / unmeasured).
- Click any region to filter files, search by path (with `Enter` key support), click a file path to inspect historical trend, and export standalone **HTML reports**.
- Auto-refreshes on live `CS | EN` language switches and after runs complete.

![NTFS Heatmap Tab](assets/screenshot_heatmap.png)

### 4. SQLite Performance History Database (`sgr20.sqlite`)
Complements CSV and JSONL logs with per-SSD and per-file history (`runs` up to 100, `files` up to 300 per view, `trend` up to 100 measurements per path/volume). Enables long-term slowdown tracking, repeat-refresh cooldown interval (days), zero-gain detection (`⚠`), and cross-SSD comparisons.

### 5. Delayed Verification (`24 h`, `7 days`, optional post-reboot)
Verifies whether a refresh actually held up after controller SLC/DRAM cache cooled down. Checks volume identity, size, `mtime`, `SHA-256`, and read speed after `24 hours`, `7 days`, and optionally after a reboot (detected when OS boot time shifts by > 2 min). Periodic `DRY-RUN` schedules run only while the app is open and never trigger `APPLY`.

![SSD Lab Schedule & Delayed Verification](assets/screenshot_ssdlab_schedule.png)

### 6. System Safe Profile & Custom Exclusions
Hardened preset for live OS drives (`C:\`) plus user-editable exclusions (`*.vhdx`, `*.pst`, folder paths, masks):

| Setting | System Safe value |
| --- | --- |
| Method | `NTFS Move` only (auto-fallback to `Replace` blocked) |
| `SHA-256` & `Anti-jitter` | Mandatory |
| Missing SHA / modified file / SMART failure | Skip / block protected write |
| `Full Refresh` | Off |
| `DRY-RUN` before `APPLY` | Mandatory (same mode & block size) |
| Thermal guard & `OneDrive` skip | Mandatory |
| `Auto-TRIM` | Separate opt-in toggle (off by default) |

![SSD Lab Settings](assets/screenshot_ssdlab_settings.png)

### 7. Disk Load Guard
Monitors available `PhysicalDisk` performance counters (queue length `≥ 3`, or active time `≥ 90 %` combined with latency `≥ 15 ms` or writes `> 10 MB/s`). Waits up to `10 s` before skipping to reduce false-positive slow readings from background activity (e.g. Defender scans).

### 8. Extended SMART Diagnostics (Before / After / Delta)
Displays `SMART` metrics before and after runs alongside the delta, compares **program-written bytes (`GiB`)** against **device `Host Writes` delta (`GiB`)**, reports **BitLocker status** (`manage-bde -status`), and compares runs and SSDs side-by-side.

![SSD Lab History & SMART](assets/screenshot_ssdlab_history.png)

### 9. Transactional Journal & Crash Recovery
Tracks operation phases in SQLite (`DISCOVERED → SCANNED → ... → FINAL_VERIFIED → COMPLETED`). After an interruption, **`SSD Lab → Recovery`** lets you inspect original/TMP/BAK paths, compare `SHA-256`, jump to `DRY-RUN`, or manually restore separate `.recovered-<id>` copies without ever deleting backups automatically.

![SSD Lab Crash Recovery](assets/screenshot_ssdlab_recovery.png)

### 10. Additional Practical Improvements
- **Custom exclusions** (folders, extensions, wildcard masks)
- **Rate limit (`MB/s`)** between blocks (`0` disables)
- **Low / background I/O priority** for worker threads
- **Pause on battery** (resumes on AC power)
- **Scheduled `DRY-RUN`** (never auto-applies)
- **Standalone HTML report export**
- **Pre-`APPLY` write & time estimate** (from `DRY-RUN` queue)
- **Multi-SSD run comparison**
- **Diagnostics-only mode** (blocks `APPLY`, recovery restore writes, and `TRIM`)
- **BitLocker volume status**
- **Zero-gain refresh detection (`⚠`)**

### Stability & Audit Hardening Included in v9.19
- Post-replace verification of the **destination file** (closes `test_changed_temp` and `test_retry_changed_temp`).
- `keep_tmp_on_error` set immediately upon `1176`/`1177` before path checks (closes `test_recovery_before_check`).
- Incomplete-scan tracking for child `is_dir` / `os.lstat` failures (closes `test_partial_scan_child_stat`).
- Short-write byte accounting before raising `IOError` (closes `test_short_write`).
- `_inside_refresh_backup()` excludes `.ssdrefresh.bak.<pid>.<hex8>` directories from scanning and queueing (closes `test_backup_not_scan_target`).

## v9.18 WebView (2026-12-20)
- **#1 (`1176`/`1177` recovery collision keeps verified `.tmp`):** Added `keep_tmp_on_error` set at entry to recovery (and on missing-original failure after retries); generic `except BaseException:` cleanup never removes the verified copy once recovery is entered.
- **#2 (single TBW accounting across all Replace outcomes):** Moved `written_out` / `file_size` accounting into one nested `try ... finally:` around `refresh_single_file_replace()` so `ReplaceConflictError` and `SourceModifiedError` (as well as `OSError`/`RuntimeError`/`StopRequested`/success) consume budget accurately without inflating `refreshed_files` or running past `max_write_gb`.
- **#3 (exclusive per-operation backup directory):** Created a fresh `.ssdrefresh.bak.<pid>.<hex8>` directory via `os.mkdir` (retrying up to 8× on `FileExistsError`) and placed `backup.ssdrefresh.bak` inside it; removed only with `os.rmdir` when empty, so prior backups can never be overwritten or deleted.
- **#4 (eliminate close-then-delete window on verified backup):** Opened `win_bak` once with `GENERIC_READ | DELETE` and `FILE_SHARE_READ`, verified attributes/link count/size/`mtime_ns` via `GetFileInformationByHandle` plus primary-stream SHA-256, and deleted that **exact same open handle** via `SetFileInformationByHandle(FileDispositionInfo)` before `CloseHandle` — never calling `os.remove(win_bak)`. If handle-based deletion fails, the verified backup is kept with a warning.
- **#5 (partial scan with new hits preserves queue):** Gated `DRY-RUN` queue saving and clearing (and matching summary output) on `not root_blocked_onedrive and not unreadable_dirs and (scan_completed_ok or stopped_by_user)`.
- **#6 (`TRIM` & Auto-TRIM thread-start failure cleanup):** Handled `threading.Thread` creation/start failures in both `_run_trim_inner` and `_worker_run` Auto-TRIM handoff (plus `_worker_thread = None` / `set_prevent_sleep(False)` in `_start_job_inner`), restoring idle state, releasing the disk mutex, clearing sleep prevention, and reporting the error cleanly.

## v9.17 WebView (2026-12-20)
- **#1 (same-size, same-mtime late edit):** Before deleting `.ssdrefresh.bak` after `ReplaceFileW`, verify its primary-stream **SHA-256** against `src_digest` under a `FILE_SHARE_READ` handle (no concurrent writer allowed while hashing). Mismatch or read failure keeps `.ssdrefresh.bak` on disk and raises dedicated `ReplaceConflictError` (logged as CSV `conflict_post_replace`, `errors += 1`, NOT `skipped_modified`).
- **#2 (reappearing target during `1176`/`1177` recovery):** Switched recovery from `os.replace` to `os.rename` (`MoveFileW`), which fails atomically with `FileExistsError` instead of overwriting a newly created file; stops retrying immediately and keeps both paths untouched.
- **#3 (`unknown` / `missing` backup state):** Explicitly handle `_win32_path_state(win_bak) != "exists"` by raising `ReplaceConflictError` naming `win_bak` (never reports silent success).
- **#4 (close race at thread publication):** Perform final `_closing` check, `_stop_event.clear()`, `_worker_thread = t`, and `t.start()` under one `self._lock` in both `_start_job_inner` and `_run_trim_inner` (releasing mutex cleanly outside the lock if closing). `_shutdown_graceful()` now also waits on `self._starting` before finalizing or returning `True`.
- **#5 (unreadable child folders):** `iter_eligible_files()` records unreadable subfolders in `unreadable_dirs`; `_worker_run` logs them and leaves the prior saved `DRY-RUN` queue untouched when a scan is incomplete.
- Updated technical specs section 2.3 A (unique `.tmp` name, `CREATE_NEW`, no foreign `.tmp` attribute changes, no `WRITE_THROUGH`, `lpBackupFileName` SHA-256 check, `os.rename` recovery).

## v9.16 WebView (2026-12-20)
- **#01 (last-window concurrent edit):** Pass unique `lpBackupFileName` (`.<base>.<pid>.<hex8>.ssdrefresh.bak`) to `ReplaceFileW`; verify replaced file metadata against `orig_st` atomically afterwards — clean up backup when unchanged, or preserve BOTH versions on disk and raise `SourceModifiedError` naming the backup when a concurrent edit landed in the final window.
- **#03 (direct Move cluster budget):** Apply the same cluster-aligned TBW budget check to direct `NTFS Move` as to `hybrid` fallback.
- **#05 (subfolder-mounted volume):** Refuse to bind `VolumeMoveContext`, thermal guard, `Auto-TRIM`, or manual `run_trim` to the host drive letter when `real_root` is a subfolder mount (e.g. `C:\mnt\ssd\`).
- **#06 (close race during startup):** Re-check `self._closing` under `self._lock` before setting `_running = True`, clearing `_stop_event`, or spawning the worker thread (releasing the mutex cleanly if closing); return `bool` from `_shutdown_graceful()` and cancel window close (`return False`) if the worker is still alive.
- **#07 (partial Move cooldown double-count):** Subtract already-reported `mv_chunk_acc[0]` when accounting `partial_bytes` into `bytes_since_cooldown`.
- **#10 (root `os.scandir` error):** Propagate `OSError` when `os.lstat` / `os.scandir` fails on the scan root so a prior saved `DRY-RUN` queue is never wiped by an unreadable root.
- **#13 (missing constant):** Defined `ERROR_FILE_EXISTS = 80` alongside `ERROR_ALREADY_EXISTS = 183`.
- Cleaned remaining documentation discrepancies (stray `9.13` / `v99` temp filename, language-switch scope, observed `ReadFile` throughput vs NAND assumption).

## v9.15 WebView (2026-12-20)
- **P0 Data-Loss Fixes:**
  - **#01:** Re-verify source `st_size`, `st_mtime_ns`, `st_ino`, `st_nlink <= 1`, and `StopRequested` before **every** `ReplaceFileW` retry attempt so a concurrent edit during retry backoff is never overwritten.
  - **#02:** Allocate unique per-attempt `.tmp` filenames (`.<base>.<pid>.<hex8>.ssdrefresh.tmp`) strictly with `CREATE_NEW` and track `tmp_created_by_us` — never touch, chmod, overwrite, or delete pre-existing `.ssdrefresh.tmp` files.
- **P1 High-Priority Fixes:**
  - **#03:** Recompute remaining TBW budget (aligned up to cluster size) before `hybrid` → `NTFS Move` fallback; leave the item in queue if budget is exhausted.
  - **#04:** Separate `refresh_single_file_replace()` success from post-Replace `os.lstat()` metadata logging so a metadata `WinError 5` never double-counts bytes or triggers a bogus fallback `Move`.
  - **#05:** Derive `target_drive_letter` uniformly from `real_root` / `final_target` across `VolumeMoveContext`, thermal guard, and `Auto-TRIM` (plus NTFS check on `Auto-TRIM` matching manual `run_trim`).
  - **#06:** Only set `_shutdown_done = True` once the worker thread has actually exited so subsequent `_shutdown_graceful()` calls continue waiting and cleaning up.
  - **#07:** Invoke mid-file `chunk_cb` inside both `refresh_single_file_replace()` and `move_file_via_ntfs()` so huge single files (e.g. `80 GiB`) trigger thermal checks and `32 GiB` / `10 s` SLC pauses mid-file while preserving remainder bytes.
  - **#08:** Normalize `/` → `\` in `normDriveVal()` and only auto-select `drives[0]` on startup when the saved target path is empty (preserving UNC paths, disconnected drives, and `D:/Folder`).
- **P2 & Polish Fixes:**
  - **#09:** Move `[NTFS API] ... cluster_size` log inside the `try:` block so `hybrid` → `replace` fallback never crashes with `AttributeError` when `vol_ctx` is `None`.
  - **#10:** Track `scan_completed_ok` so a `OneDrive`-blocked root or enumeration error never wipes the previous saved `DRY-RUN` queue.
  - **#11:** Account `effective_bytes` immediately after `move_file_via_ntfs()` succeeds (and log `moved_verify_stopped` if `StopRequested` interrupts post-Move SHA-256).
  - **#12:** Guard float-to-int `OverflowError` on `max_write_gb` / `min_size_mb` (e.g. `1e300`) before acquiring the disk mutex or setting `_running = True`.
  - Refined `ReplaceFileW 1177` recovery warning text (`check ACL / ADS / Object ID and stray ~RF*.tmp`) and `stop_job()` status wording during `TRIM`.
  - Updated READMEs to separate observed `ReadFile` throughput from the NAND charge-drift hypothesis, fix stray `9.13` references and temp filenames, and clarify that live language switches apply immediately to UI and new jobs.

## v9.14 WebView (2026-12-20)
- **Controller & Telemetry Compatibility:** Added `resolve_volume_info()` (mount points, `subst`, volume GUIDs, `fs_type`, `IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS` for Storage Spaces/spanned volumes), `SetErrorMode` + empty removable slot skipping + sibling partition dedup, strict bus-scoped IOCTL probing (NVMe Log `0x02`/Identify only on `NVMe`/`NVMe-oF`, ATA only on `SATA`/`ATA`, SAT-16 only on fixed `USB`/`SAS`), Admin `GENERIC_READ|GENERIC_WRITE` pass-through handles for SATA/USB SMART, ATA error status & all-`0x00`/`0xFF` rejection, Attr `231` strictly `media_type == "SSD"`, NVMe Log `0x02` descriptor validation (`p_type==3`, `p_dtype==2`, `p_len` bounds, non-clobber retry), fixed double-273 K subtraction (`allow_kelvin=False`), `0–115 °C` support, `SetupAPI`/`CfgMgr32` per-device bounds & `DEVPROP_TYPE_UINT32` checks, and hardened WMI PowerShell fallback (`-NonInteractive`, `DEVNULL`, 6 s timeout).
- **Concurrency & Locking:** Fixed `Global\SSDGentleRefresh_Disk_<N>` mutex DACL (`SY`/`BA` full, `AU` `SYNCHRONIZE|READ_CONTROL|MUTEX_MODIFY_STATE`) + **`OpenMutexW` fallback** before `Local\` so separate processes/elevations truly share the same `Global\` lock; added timeout cancellation (no leaked thread/mutex) and multi-disk `_MultiDiskMutexToken` rollback.
- **Engine & Data Integrity:** Added `FILE_ATTRIBUTE_INTEGRITY_STREAM` (ReFS) to `UNSUPPORTED_ATTR_MASK`; skipped `SetEndOfFile` pre-allocation on non-NTFS (`exFAT`/`FAT32`); dropped per-chunk `FILE_FLAG_WRITE_THROUGH` on `.tmp` (eliminates USB/DRAM-less FUA storms while keeping `FlushFileBuffers` + SHA-256 read-back); added `_win32_path_state()` so AV/access errors never trigger `os.replace` fallback after `ReplaceFileW`; added `FILE_FLAG_OPEN_REPARSE_POINT`, live attribute re-check, `win_tmp` symlink/hardlink unlink guard, `SeRestorePrivilege`/`SeSecurityPrivilege` best-effort, `ERROR_HANDLE_DISK_FULL`, UTF-16 `tmp_name` length check, `ERROR_HANDLE_EOF`, `MIN_P5_BLOCK_BYTES` scaling for `< 4 MiB` blocks, `confirm_slow_zone` shrink guard, `AlignedBuffer` bounds + `__del__`, `is_cloud_entry` `CLOUD_FILE_MASK` + Dropbox/Google Drive/iCloud/Nextcloud folder skipping, `load_done_log` UTF-8 BOM/finite/`normpath`, and `fsync` + `.tmp` cleanup in `_atomic_write_json`.
- **Backend API & Portability:** Added read-only install dir fallback to `%LOCALAPPDATA%\SSDGentleRefresh`, `_starting` race guard on `start_job`/`run_trim`, graceful `hybrid` → `v6 Replace` fallback (non-Admin/UNC/non-NTFS/`VolumeMoveContext` error), `run_trim` non-NTFS/UNC rejection + `Sysnative`/`System32` `defrag.exe` + safe `OEMCP` + `proc` cleanup, thermal guard 3× `None` streak + 15 min cap, atomic `toggle_pause`/`delete_history`, bounded `deque` `get_history`, cached `_queue_persisted`, `DRY-RUN` early-stop queue preservation, `reveal_in_explorer` `isdir` guard, surrogate-safe `copy_to_clipboard`, reserved-name profile guard, 50 MiB PNG cap, and idempotent `_shutdown_graceful`.
- **UI, Startup & Security:** Per-PID WebView2 user-data folder + `finally:` cleanup + `MessageBoxW` when WebView2 Runtime is missing; PID-scoped `EnumWindows` replacing `FindWindowW` (including language switch); Win10/11 DWM attribute build guards + theme-matched background + work-area window clamp; graph `niceStep`/`drawGraph` `Infinity`/`NaN` loop guard; `EZ` mode hides `.preset-grid` and never overwrites `Pro` config; ASPM-idle NVMe auto-profile fix; unified `media_errors > 0` badge + non-NTFS badge & warning; `driveTip` `z-index` below modals, hide on tab/modal/Escape, keyboard focus/Enter/Space; `0`-drive empty state; `escapeHtml` single quote; console level allowlist + hysteresis trim; `pollLoop` error backoff; and queue checkbox lock sync.

## v9.13 WebView (2026-12-19)
- Added top-bar **`EZ | Pro`** UI mode switcher (persisted in `ssd_gentle_refresh_config.json` as `"ui_mode"`). `EZ` hides advanced toggles and applies safe defaults without overwriting saved `Pro` preferences (`ez_defaults: true`).
- Added **auto-profile selection** on drive-card click in `EZ` mode (`OS C:` → 1000, `NVMe Gen5` → 3500, `Gen4` → 2500, `Gen3` → 1500, `SATA` → 250; `HDD` unchanged with warning).
- Replaced slow native `title` tooltip with an **instant styled S.M.A.R.T. hover popover** (`#driveTip`) showing device info, total read/written (TB), power-on hours, power cycles, unsafe shutdowns, media errors, and error log entries.
- Upgraded physical-disk lock to a true kernel **`Global\SSDGentleRefresh_Disk_<N>`** Win32 mutex (`CreateMutexW` with `Local\` fallback) on a dedicated holder thread plus in-process re-entrancy protection.
- Added automatic **S.M.A.R.T. health warnings** before `APPLY` (both confirmation modal and Operation Log).

## v9.12 WebView
- Fixed an HTML5 `<label>` bug on the **Thermal guard** row where two `<input>` elements inside one implicit `<label>` caused clicks to focus the `70 °C` box instead of toggling the switch.
- Status text now shows pure `SLC pause (10 s)...` when the thermal guard is turned off.

## v9.11 WebView
- Added color-coded S.M.A.R.T. health pills (`♥ %`) directly on drive cards.
- Extended NVMe Log Page `0x02` parsing (`tb_read`, `avail_spare_thresh`, `power_cycles`, `unsafe_shutdowns`, `error_log_entries`) and SATA/USB Attr `12`/`231` (non-HDD only).

## v9.10 WebView
- Added native 64-bit Win32 Unicode `copy_to_clipboard()` fixing Copy on WebView2 `about:blank`.
- Fixed progress bar completion so `approx`, `indeterminate`, and successful `TRIM` runs finish cleanly at `100.0 %` (and cancelled/failed `TRIM` shows `0.0 %`).
- Persisted `theme` (`dark`/`light`) in `ssd_gentle_refresh_config.json`, fixed `OneDrive` subfolder skipping, hardened CSV/PNG/`.jsonl`/`queue.json` validation, and removed 3 shadowed duplicate helper definitions.

## v9.9 WebView
- Universal SSD Support Pack: `SSD` vs `HDD` (`SeekPenalty(7)`), NVMe health metrics, SATA SMART (`SMART_RCV_DRIVE_DATA` / `ATA_PASS_THROUGH`), USB `SAT-16 (0x85)`, `3×2` quick profiles (`Gen3`, `SATA`), and read-only **`Diag`** modal report.

## v9.8 WebView
- Added `PCIe Gen3/4/5` badges (`SetupAPI` + `CfgMgr32`, no Admin required) and fixed missing temperatures on drives such as Kingston KC3000 / Phison E18 via NVMe Log Page `0x02` fallback.

## v9.7 WebView
- Full live **`CS | EN`** bilingual switcher (`I18N`), typed `InsufficientSpaceError`, bilingual readmes.

## v9.6 WebView
- Persistent interactive `DRY-RUN -> APPLY` queue, NVMe thermal guard (`70 °C`, `10 °C` hysteresis), disk lock, `Compare CSV`, graph X-zoom, custom profiles, `Auto` threshold probe, optional `Auto-TRIM`.

## v9.2 – v9.5 WebView
- Modern offline Edge WebView2 GUI over the audited v8.6 Win32/NTFS engine, `DRY-RUN -> APPLY` queue, percentage progress bar + ETA + TBW bar, NVMe temps, and `4Kn`/`512e` badges.

## v6.0 – v8.6 GUI
- Original `tkinter` releases establishing `FILE_FLAG_NO_BUFFERING` reads, `P5` detection, Anti-jitter, `v6 Safe Replace` (`ReplaceFileW` + SHA-256), `v7` NTFS Defrag API (`FSCTL_MOVE_FILE`), TBW cap, 32 GiB / 10s SLC cooldown, and B1–B11 audit fixes.
