<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selektivní obnova studených dat na NVMe / SATA / USB SSD pro Windows 10/11</strong><br />
  Měří reálnou rychlost čtení z NAND (mimo RAM cache Windows) a obnovuje jen zpomalené soubory — šetří TBW a zachovává TRIM.
</p>

<p align="center">
  <a href="README.md">English README</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_CS.txt">Technická specifikace</a> ·
  <a href="SECURITY.md">Bezpečnost</a>
</p>

<p align="center">
  <img alt="Verze" src="https://img.shields.io/badge/verze-9.19.6_WebView-0ea5e9" />
  <img alt="Platforma" src="https://img.shields.io/badge/platforma-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/síť-offline_by_default-10b981" />
  <img alt="Licence" src="https://img.shields.io/badge/licence-MIT-green" />
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Podpořit-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Podpořit-00457C?logo=paypal&logoColor=white" /></a>
</p>

---

## Screenshoty

| Režim Pro (`EN`, graf měření) | Záložka Heatmapa (`CS`) | Nastavení SSD Lab (`CS`) |
| :---: | :---: | :---: |
| ![Pro Mode Screenshot](assets/screenshot_en_pro.png) | ![Heatmap Screenshot](assets/screenshot_heatmap.png) | ![SSD Lab Settings](assets/screenshot_ssdlab_settings.png) |

| Instantní S.M.A.R.T. tooltip | Historie a SMART (`EN`) | Režim EZ (`CS`, tmavý motiv) |
| :---: | :---: | :---: |
| ![SMART Popover Screenshot](assets/screenshot_smart_popover.png) | ![SSD Lab History](assets/screenshot_ssdlab_history.png) | ![EZ Mode Screenshot](assets/screenshot_cs_ez.png) |

| Scan | Refresh | GitHub |
| :---: | :---: | :---: |
| ![Scan](assets/screenshot_recommendations.png) | ![Refresh](assets/screenshot_results.png) | ![GitHub](assets/screenshot_updates.png) |

Ukázkové snímky používají simulovaná data.

## v9.19.6 WebView

- **Po Scanu** můžeš vybrat doporučené soubory, všechny pomalé nebo výsledek zavřít. Refresh vždy vyžádá potvrzení. Do doporučení vstupuje opakované měření s AVG pod 60 % prahu nebo P5 pod 36 % prahu AVG. Vytížená měření se vynechají.
- **Heatmapa** nabízí 512, 2 048 a 8 192 oblastí NTFS. Kolečkem měníš přiblížení. Volič přepíná minimum rychlosti, maximální dobu čtení bloku, stáří podle času změny, podíl pomalých bloků, obnovené soubory, chyby čtení a změnu AVG souboru. Poloha odpovídá měření před obnovou. U starších skenů je k dispozici původní mapa 512 oblastí.
- **Výsledky obnovy** uvádějí průměry AVG a P5 pro dostupné dvojice, počty pomalých bloků, objem souborů podle změny rychlosti (tolerance ±5 %), zápis a teplotu. U Replace vychází hodnota po obnově z ověřovacího čtení kopie. Následné kontroly po 24 h, 7 dnech a restartu najdeš u příslušného běhu v historii, pokud byly zapnuté.
- **SSD Lab → Nastavení** nabízí dvě volitelné pojistky. Přeskočení souboru po dvou měřeních s přínosem pod 10 % porovnává svazek, cestu, velikost a čas změny. Druhá volba zastaví běh při mediánu zlepšení pod 10 % za posledních 10 ověřených obnov.
- **SSD Lab → Aktualizace** zkontroluje vydání na vyžádání. Vyžaduje aktuální GitHub CLI (gh.exe) v Program Files\GitHub CLI nebo LocalAppData\Programs\GitHub CLI a přihlášení s přístupem k projektu. Po úspěšném ověření přes gh release verify-asset se nové EXE uloží vedle původního. Aplikaci zavři a spusť novou verzi. Pro návrat spusť původní EXE. Obě verze používají stejnou datovou složku. Výchozí provoz je offline.

Vydání zahrnuje také upravitelné předvolby v1–v3, uzamčené ochrany v4, obnovu výchozího nastavení, sedm skupin výluk a zjednodušený EZ. EZ ověří svazek Windows a zvolí v4 pro systém, v1 pro data nebo odpovídající metodu datové fronty.

---

## Proč SSD Gentle Refresh?

U dlouho nepřepisovaných dat na NAND flash pamětech se jako běžná příčina zpomalení uvádí postupný pokles náboje v buňkách (*data retention drift*) a vyšší zátěž ECC. Tento nástroj však měří **pozorovanou rychlost `ReadFile`** mimo RAM cache (`FILE_FLAG_NO_BUFFERING`) — samotná nízká rychlost nedokládá fyzickou příčinu ani umístění dat uvnitř SSD. Na rozdíl od nástrojů, které přepisují celý disk včetně prázdného místa, **SSD Gentle Refresh**:

- **Obchází RAM cache Windows** (`FILE_FLAG_NO_BUFFERING` + zarovnaný `VirtualAlloc` buffer) a měří reálnou rychlost z disku.
- **Obnovuje jen skutečně zpomalené soubory** (pod prahem `avg` nebo `P5`, s Anti-jitter ověřením) — šetří TBW.
- **Zvládá i živý systémový disk `C:\`** přes `v2 Systémový hybrid` (NTFS `FSCTL_MOVE_FILE` Defrag API pro systémové/zamčené soubory, `v6 Bezpečný přepis` s `.tmp` + SHA-256 + `ReplaceFileW` pro běžná data).
- **Nepřepisuje volné místo** a zachovává zdravý TRIM / FTL (volitelný `TRIM (defrag /L)` i `Auto-TRIM`).
- Ve výchozím stavu offline. GitHub se kontaktuje na vyžádání v SSD Lab.

---

## Hlavní funkce (v9.19.6 WebView)

- **Intuitivní metody `v1–v4` a přesunutý `System Safe` (v9.19.2)**:
  - Roll box metod obnovy přehledně přečíslován na **`v1 Bezpečný přepis`** (`replace`), **`v2 Systémový hybrid`** (`hybrid`), **`v3 Čistý NTFS Move`** (`move`) a **`v4 System Safe`** (`safe`).
  - Pro systémový svazek použij v4 se všemi sedmi výlukami a dokončeným Scanem.
- **Zámek režimu Jen diagnostika a přejmenování tlačítek (v9.19.1)**:
  - Po zapnutí a uložení **`Jen diagnostika`** v `SSD Lab → Nastavení` se rovnou zamknou a zašedí tlačítka **`Refresh`**, **`TRIM (defrag /L)`**, **`Auto-TRIM`** i **`+ TMP` / `+ BAK`** (a `SSD Lab · Jen čtení` se zvýrazní oranžově; aplikace se přepne zpět na **`Scan`** a zámek zůstane aktivní i po dokončení skenu).
  - Uživatelské popisky přejmenovány z `DRY-RUN` / `APPLY` na **`Scan`** / **`Refresh`** v češtině i angličtině (interní klíče v configu/SQLite/JSONL zůstaly beze změny).
- **SSD Lab + samostatná záložka Heatmapa (v9.19)** — kompletní přehled s obrázky najdeš v [`CHANGELOG.md`](CHANGELOG.md):
  - **Adaptivní práh rychlosti** (5 velikostních tříd, automatická kalibrace jako 50 % 75. percentilu po 5 platných vzorcích) a **skóre zpomalení 0–100** (AVG, P5, nejhorší blok, podíl pomalých bloků, historie, opakování, vytížení, teplota).
  - **Selective Block Refresh *(experimentální)*** — přesun pouze opakovaně pomalých rozsahů clusterů přes `NTFS Move` (s kontrolou SHA-256 celého souboru).
  - **Heatmapa 512 oblastí NTFS** (přesunuta hned vedle *Grafu měření*!) — barevná mapa logických clusterů, legenda, filtrování podle oblasti i cesty (`Enter`), vývoj měření souboru a export standalone `HTML` reportu.
  - **SQLite databáze historie** (`sgr20.sqlite`) — historie podle disku a souboru, porovnání běhů/SSD, minimální odstup mezi obnovami a detekce nulového zlepšení.
  - **Odložené ověřování (Delayed Verification)** — kontrola po `24 h`, `7 dnech` a volitelně po restartu (SHA-256 + rychlost).
  - **Profil System Safe** (přísně jen `NTFS Move`, povinné SHA-256, Anti-jitter, tepelná i SMART kontrola, zákaz fallbacku na `Replace`) + **vlastní výluky** (`*.vhdx`, `*.pst`, složky, masky).
  - **Hlídání vytížení disku**, **SMART Před / Po / Rozdíl** (zápis programu vs `Host Writes` v GiB, BitLocker), **transakční deník a obnova po přerušení** (`SSD Lab → Obnova`), **limit MB/s**, **nízká I/O priorita**, **pauza na baterii**, **plánovaný DRY-RUN**, **režim Jen diagnostika** a **odhad zápisu a času před APPLY**.
  - **Ověření cílového souboru po výměně a vyloučení záložních složek**: uzavírá nálezy z auditu v9.18 (`changed_temp`, `retry_changed_temp`, `recovery_before_check`, `short_write`, `partial_scan_child_stat`, `backup_not_scan_target`).
- **Izolovaná záloha a atomický úklid (v9.18)**:
  - Záloha `ReplaceFileW` se ukládá do exkluzivního podadresáře (`.ssdrefresh.bak.<pid>.<hex8>\backup.ssdrefresh.bak`) vytvořeného přes `os.mkdir` s opakováním při kolizi; metadata (`GetFileInformationByHandle`) i **SHA-256** primárního proudu se ověřují pod `GENERIC_READ | DELETE` + `FILE_SHARE_READ` a mazání probíhá přes `SetFileInformationByHandle(FileDispositionInfo)` na **témž otevřeném handle** před `CloseHandle` (bez okna mezi zavřením a smazáním, bez fallbacku na `os.remove`); kolize při recovery `1176`/`1177` zachová ověřený `.tmp`; bajty zapsané před konfliktem/chybou se do TBW započítají na jednom místě v `finally`; neúplný sken zachová uloženou frontu i při nových nálezech; selhání startu vlákna ručního/auto `TRIM` uvolní zámek i stav běhu.
- **Kryptografická uzávěrka auditu (v9.17)**:
  - Záloha `.ssdrefresh.bak` po `ReplaceFileW` se před smazáním ověřuje přes **SHA-256** (pod `FILE_SHARE_READ`); stav `unknown`/`missing` nebo nesoulad zachová obě verze a ohlásí `ReplaceConflictError` (`conflict_post_replace`); recovery pro `1176`/`1177` používá `os.rename` (nepřepíše mezitím vzniklý soubor); publikace a start workeru i `TRIM` probíhají pod jedním zámkem s kontrolou `_closing` (a `_shutdown_graceful` čeká i na `_starting`); nečitelné podsložky chrání uloženou frontu před vymazáním.
- **Uzávěrka auditu (v9.16)**:
  - Unikátní záloha `lpBackupFileName` v `ReplaceFileW` zachová i souběžnou úpravu z posledního okna před výměnou a ohlásí konflikt; definováno `ERROR_FILE_EXISTS = 80`; zarovnání TBW na velikost clusteru i pro přímý `NTFS Move`; ochrana hostitelského disku u svazků připojených do složky; opětovná kontrola `_closing` pod zámkem + odložení zavření okna při živém vlákně; oprava dvojité pauzy u částečného `Move`; propagace chyby `os.scandir` kořene pro ochranu uložené fronty.
- **Opravy ztráty dat a regresního auditu (v9.15)**:
  - Unikátní název `.tmp` vytvářený výhradně přes `CREATE_NEW` (nikdy nepřepíše ani nesmaže dřívější `.ssdrefresh.tmp`); opětovné ověření identity/velikosti/`mtime_ns`/`st_nlink`/Stop zdroje před každým pokusem `ReplaceFileW`.
  - Přepočet TBW před `hybrid` → `NTFS Move` fallbackem, oddělení post-Replace `lstat` od výměny, jednotný svazek z `real_root` / `final_target` pro zámek, teplotu, Move i `Auto-TRIM`, průběžné SLC/tepelné pauzy uvnitř obřích souborů, zachování uložené cesty při startu UI, ochrana fronty při `OneDrive` skipu či chybě skenu, `_shutdown_done` zůstává `False` při živém workeru a ochrana proti `OverflowError` před zamknutím disku.
- **Auditovaný engine napříč řadiči (v9.14)**:
  - Kompletní 4-agentový audit stability a kompatibility pro NVMe, SATA, USB můstky, Storage Spaces / dynamické svazky, `ReFS` / `exFAT` / `FAT32` i souběžné instance na Windows (jádrový mutex `Global\SSDGentleRefresh_Disk_<N>` s bezpečným DACL a `OpenMutexW`).
  - Bezpečný pád `hybrid` → `v1 Replace` bez Správce nebo na ne-NTFS oddílu, automatický fallback do `%LOCALAPPDATA%\SSDGentleRefresh` při read-only instalaci, izolovaná WebView2 složka pro každé PID a srozumitelná hláška `MessageBoxW` při chybějícím WebView2 Runtime.

- **Přepínač `EZ | Pro`** (ukládá se do `ssd_gentle_refresh_config.json`):
  - **EZ** zobrazí cíl, automatickou metodu, průběh a výsledky.
  - **Pro** nabízí vlastní přepínače, profily, graf, mapu a SSD Lab.
- **Živé karty disků a instantní S.M.A.R.T. tooltip**:
  - Štítky `OS`, `NVMe` / `SATA` / `USB`, varování `HDD`, `PCIe Gen3/4/5`, `4Kn`/`512e`/`512n`, teploty a barevný štítek zdraví (`♥ %`).
  - Po najetí myši se okamžitě zobrazí stylovaný přehled: **celkem přečteno / zapsáno (TB)**, opotřebení, rezerva a limit, provozní doba, zapnutí, nečekaná vypnutí, chyby médií a záznamy chyb.
  - Read-only tlačítko **`Diag`** s výsledky sond a možností zkopírování reportu.
- **Trvalá interaktivní fronta `DRY-RUN -> APPLY`**: filtrování, řazení, výběr položek a obnova bez dvojího skenu.
- **Ochrany hardwaru**:
  - Pravidelná **10s SLC pauza každých 32 GiB** (běží vždy nezávisle na tepelné pojistce).
  - Vypínatelná **tepelná pojistka NVMe** (výchozí `70 °C`, hystereze `10 °C`).
  - Jádrový mutex **`Global\SSDGentleRefresh_Disk_<N>`** brání souběžnému běhu dvou instancí na stejném SSD.
  - Automatické **S.M.A.R.T. varování** před `APPLY` (`crit_warning`, `media_errors`, nízká rezerva, zdraví `< 70 %`).
- **Živé přepínání `CS | EN`** + **Tmavý / Světlý** motiv (obojí se ukládá lokálně).
- **Interaktivní HTML5 graf**: zoom kolečkem/tažením, porovnání CSV, export CSV/PNG, klik na bod → Průzkumník.
- **Nativní Win32 schránka** (`CF_UNICODETEXT`) pro spolehlivé kopírování ve WebView2.

---

## Rychlé spuštění

### Možnost A — Předkompilované `.exe` (Releases)
1. Stáhni `SSDGentleRefresh_v9.19.6.exe` ze sekce [Releases](../../releases).
2. *(Volitelně)* Ověř kontrolní součet SHA-256 podle přiloženého `.sha256` souboru.
3. Protože `.exe` není digitálně podepsané, může Windows SmartScreen zobrazit *„Systém Windows ochránil váš počítač“*: klikni **Další informace → Přesto spustit**. Podrobnosti najdeš v [`SECURITY.md`](SECURITY.md).
4. Nejdřív spusť výchozí režim **`DRY-RUN (čtení)`**, teprve potom přepni na **`APPLY`**.

### Možnost B — Spuštění ze zdrojového kódu (bez hlášky SmartScreen)
Požadavky: Windows 10/11 (64-bit) s Edge WebView2 Runtime, Python 3.11+.

```powershell
git clone https://github.com/Tarkin94-a11y/ssd-gentle-refresh.git
cd ssd-gentle-refresh
pip install -r requirements.txt
pythonw src\ssd_gentle_refresh_v9.19.6_webview.py
```

### Vlastní sestavení `.exe`
Spusť `build.bat` (vytvoří `dist\SSDGentleRefresh_v9.19.6.exe`) nebo použij připravený GitHub Actions workflow v [`.github/workflows/build-windows.yml`](.github/workflows/build-windows.yml).

---

## Omezení
- Ani jako Správce nelze na živém `C:\` přesunout `pagefile.sys`, `hiberfil.sys`, `swapfile.sys`, metadata NTFS (`$MFT`, `$LogFile`, `$Boot`), VSS, residentní mini-soubory, komprimované/sparse/EFS soubory a oddíl EFI.
- U SATA disků se zápis/čtení z atributů `241`/`242` záměrně neodhaduje kvůli různým jednotkám výrobců; u NVMe se čte standardizovaná `Log Page 0x02`.
- Okamžitá rychlost po obnově může částečně odrážet SLC/DRAM cache — ustálený stav ověř dalším `DRY-RUN` po `TRIM` a restartu.
- **Před použitím `APPLY` měj vždy zálohu důležitých dat.**

---

## Jak projekt podpořit

Pokud ti **SSD Gentle Refresh** pomohl nebo ušetřil čas:
- **Můžeš mě podpořit na [Ko-fi](https://ko-fi.com/tarkin94)** (0 % poplatek platformy) nebo přes **[PayPal.me](https://paypal.me/Tarkin94)** (dobrovolný jednorázový příspěvek):
  <br />
  <a href="https://ko-fi.com/tarkin94"><img src="https://img.shields.io/badge/Podpořit_na-Ko--fi-ff5e5b?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Podpořit na Ko-fi" /></a>
  <a href="https://paypal.me/Tarkin94"><img src="https://img.shields.io/badge/Podpořit_přes-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Podpořit přes PayPal" /></a>
- Dej repozitáři hvězdičku ⭐ a poděl se o zpětnou vazbu v [Issues](../../issues).

---

## Licence

Šířeno pod licencí [MIT](LICENSE) — Copyright (c) 2026 **Tarkin94-a11y**.
Software je poskytován *„tak jak je“* bez jakékoli záruky.
