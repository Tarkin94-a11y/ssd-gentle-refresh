<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selektivní obnova studených dat na NVMe / SATA / USB SSD pro Windows 10/11</strong><br />
  Změř čtení souborů, vyber pomalá data a porovnej výsledky před obnovou a po ní.
</p>

<p align="center">
  <strong>Diagnostika</strong> — Quick Scan · SMART · Kontrola PCIe · Automatické rychlostní profily<br />
  <strong>Analýza</strong> — Stáří souborů · Latence bloků · Mapa LBA · Pokrytí disku · Herní knihovny<br />
  <strong>Obnova</strong> — Metody V1–V4 · Rozpočet zápisů · Ověření SHA-256 · Tepelná pojistka<br />
  <strong>Výsledky</strong> — Srovnání před a po · Odhad úspory času · Kontroly až po 180 dnech
</p>

<p align="center">
  <a href="README.md">English README</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_CS.txt">Technická specifikace</a> ·
  <a href="SECURITY.md">Bezpečnost</a>
</p>

<p align="center">
  <img alt="Verze" src="https://img.shields.io/badge/verze-14.0-0ea5e9" />
  <img alt="Platforma" src="https://img.shields.io/badge/platforma-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/síť-offline_by_default-10b981" />
  <img alt="Licence" src="https://img.shields.io/badge/licence-GPL--3.0--only-blue" />
  <img alt="Vytvořeno v Codexu · GPT-6.3 Astra" src="https://img.shields.io/badge/Vytvo%C5%99eno_v_Codexu-GPT--6.3_Astra-0f766e" />
</p>

<p align="center">
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Podpořit-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Podpořit-00457C?logo=paypal&logoColor=white" /></a>
</p>

**[v14.0 · Modulární jádro, ochrany V1–V4 a oznamovací oblast Windows](docs/TRAY_14_CS.md)** · [Testy v14.0](docs/TESTS_14_0.md) · [Etapy a výchozí testy](docs/BASELINE_14.md) · [Úpravy rozhraní](docs/UI_14_CS.md)

**[Audit v14.0 a výsledky testů V1–V4](docs/AUDIT_14_CS.md)**

V sedmé etapě jsme oddělili rozhodování metod V1–V4. V osmé jsme opravili opakování zápisu po chybě při ukládání výsledku a otestovali obě varianty aplikace na virtuálních svazcích NTFS.

V šesté etapě jsme oddělili skenování, ověřování fronty, zápis a dokončení úlohy. Každý soubor dostane při opakovaném pokusu nový záznam. Pokud by sken omylem vyžádal zápis, další kontrola jej zastaví.

Od páté etapy používají metody V1–V4 společná pravidla ochrany systémových cest, kontroly fronty a vyhodnocení SMART. Hlavní backend má samostatné části pro nastavení, historii, diagnostiku, obnovu a další funkce. EXE spouští stejný balíček Pythonu jako příkaz `python -m app` z kořene projektu. Pro úpravy používej soubory v `app/`. Samostatný skript v `src/` se dál generuje pro uživatele Pythonu. [Sestavení a kontrola modulů (EN)](docs/BUILD_12.md)

**[v13.2.5 · Kontrola časů v historii měření](docs/GUIDE_13_2_5_CS.md)**

Při vyhodnocení dlouhodobého přínosu obnovy aplikace přeskočí záznamy, u kterých výpočet časového odstupu přeteče. Započítá je mezi neplatné a zachová výsledky ostatních měření. Původní záznamy v databázi zůstanou beze změny.

[![Nálezy na simulovaných datech](docs/v13_2_1/advice13.png)](docs/GUIDE_13_2_5_CS.md)

EXE není digitálně podepsané. Aktualizátor kontroluje SHA-256 staženého souboru. Bez otisku certifikátu vydavatele je instalace aktualizací z aplikace vypnutá. Ochrany Windows ponech zapnuté. [Testy v14.0](docs/TESTS_14_0.md) · [Odinstalování](docs/UNINSTALL.md) · [Soukromí](PRIVACY.md) · [Zásady podepisování](CODE_SIGNING.md) · [Sestavení](docs/BUILD_12.md)

**Ochrany Windows** · [Návod s obrázky](docs/GUIDE_11_3_CS.md) · [Podrobný changelog](docs/RELEASES_CS.md)

**[Stabilní verze pro Windows x64 · v14.0](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v14.0)** · [Obrázkový návod V4 Full](docs/GUIDE_11_2_CS.md) · [Výsledky testů](docs/RELEASES_CS.md)

Při 60 % odhadované životnosti už samotné opotřebení nezastaví scan. U systémového svazku lze ověřit Windows před obnovou i po ní. Vytvoření bodu obnovení je dobrovolné.

[![Volitelný bod obnovení](assets/screenshots/v11.3/cs/offer.png)](docs/GUIDE_11_3_CS.md)

## České návody

[Zástupci a aktualizace](docs/GUIDE_11_1_CS.md) · [Ovládání Pro](docs/GUIDE_11_0_CS.md) · [Herní režim](docs/GUIDE_10_4_CS.md) · [Prahy v EZ](docs/GUIDE_10_3_CS.md) · [Diagnostika SSD Lab](docs/GUIDE_10_2_CS.md)

[Obrázkový průvodce](docs/ILLUSTRATED_10_2_CS.md) · [PDF](docs/SSD_Gentle_Refresh_10_2_CS.pdf) · [Poznámky k vydáním](docs/RELEASES_CS.md)

## v11.2 · V4 Full

V režimu Pro lze do chráněné fronty zařadit i rychlé soubory. Po analýze zkontroluj výběr, limit zápisů a zálohu. Výchozí zůstává selektivní obnova. Samostatný Scan všech souborů a čtení celého oddílu slouží k diagnostice. Nové zobrazení rozlišuje přečtená data a obsazené místo. Log používá označení V1.

Prošlo 409 testů a 416 kontrol rozhraní. Přesuny V4 Full byly simulované. Reálná obnova běžícího systémového oddílu nebyla testována.

[Obrázkový návod](docs/GUIDE_11_2_CS.md)

## 11.1 · Stálý zástupce a aktualizace na místě

Spusť v11.1 ze složky původní aplikace jako běžný uživatel. Zaškrtni **Vytvořit nebo aktualizovat zástupce na ploše** a klikni na **Vytvořit a spustit stálou kopii**. Zástupce pak míří na SSDGentleRefresh.exe ve stejné složce. Další verze nainstaluješ přes **Aktualizace → Aktualizovat nyní**. Automatická kontrola, stažení a instalace při ukončení jsou volitelné a standardně vypnuté.

**Přechod z v11.0 a starších verzí** vyžaduje poslední ruční spuštění stažené v11.1. Původní zástupce se změní až po výběru příslušné volby.

---

## První použití

**Začni Scanem.** Projde vybraný disk nebo složku bez přepisování měřených souborů. Aplikace může ukládat nastavení, historii a frontu. Volba **Jen diagnostika** blokuje Refresh i TRIM.

1. Vyber cílovou složku a spusť **Scan**. Pro první pokus stačí malá složka se zálohovanými daty.
2. V grafu a heatmapě zkontroluj průměrnou rychlost (AVG) a pátý percentil (P5). Nízké P5 upozorňuje na pomalé části souboru. Zopakuj měření při menší zátěži.
3. Vyber doporučené soubory nebo všechny pomalé položky. Před potvrzením **Refresh** zkontroluj metodu, seznam souborů a limit zápisu v GiB.
4. Výsledek porovnej s pozdějším Scanem. Krátce po zápisu může rychlost ovlivnit mezipaměť SSD.

**Před obnovou zálohuj důležitá data.** Při chybách čtení nebo varování SMART nejdřív zajisti data a prověř disk. V4 Full může výrazně zvýšit objem zápisů. Měření rychlosti je v něm volitelné.

## Výběr metody

V režimu **Průvodce** aplikace rozpozná svazek Windows a zvolí V4 pro systém, V1 pro data nebo odpovídající metodu datové fronty. V režimu **Pro** výběr metody nastaví přepínače. U V1–V3 je můžeš upravit. V4 ochrany uzamkne.

| Metoda | Co udělá | Na co dát pozor |
|---|---|---|
| **V1 · Bezpečný přepis** | Vytvoří dočasnou kopii, ověří SHA-256 a vymění soubor přes ReplaceFileW. | Vyžaduje místo na kopii. Před smazáním zálohy ověřuje obsah a metadata. |
| **V2 · Systémový hybrid** | Podle cesty a počtu pevných odkazů vybere V1 nebo NTFS Move. | Když Move není dostupný, systémové položky nepřepne na V1. Pro běžná data lze zapnout náhradní Move. |
| **V3 · Čistý NTFS Move** | Přesouvá clustery na stejném svazku bez pomocné kopie. | Vyžaduje správce a místní NTFS. Ověření SHA je ve výchozím nastavení zapnuté. |
| **V4 · System Safe** | Vyžaduje dokončený chráněný Scan stejného svazku a používá Move s pevnými ochranami. | Na živém systému zůstávají některé soubory nedostupné. |

## 11.0 · Přehlednější levý panel v režimu Pro

Vyber V1–V4 v jedné řadě a otevři **Jak funguje?** pro popis metody. Skupiny nastavení si pamatují rozbalení a ukazují počty aktivních voleb. Zámky označují pevné volby. Pro V4 vyber metodu už před Scanem.

Tlačítko **Aktualizace** vedle **Výchozí** otevře SSD Lab a rovnou ověří dostupnost nové verze. Stažení vyžaduje samostatné potvrzení. Graf, heatmapa, fronta i další záložky zůstávají na původním místě.

## 10.4 · Herní režim pro více složek

V hlavním okně klikni na **Herní režim…** nebo otevři **SSD Lab → Hry**. Zaškrtni hry, případně přidej vlastní složky na stejném svazku. Potvrď **Použít výběr** a spusť **Herní Scan**. Pokud vybereš dvě podsložky, Scan projde pouze je, i když pole cíle ukazuje jejich společnou cestu.

- **Jen archivy** lze zapnout přímo v hlavním okně. Filtr zahrnuje i přípony .dat a .bin. Před obnovou zkontroluj frontu.
- Výběr se ukládá místně. Známé složky uložených pozic, nastavení a modů jsou ve výchozím stavu vyloučené. V4 výluky zachová vždy.
- Kontrolu běžících her a klientů lze vypnout pro měření. Před obnovou je povinná. Po změně složek nebo filtrů spusť nový Herní Scan. Quick Scan frontu pro obnovu nevytvoří.

Před obnovou zálohuj důležité soubory a zavři hry, klienty i aktualizace. Pro první měření stačí režim Jen diagnostika.

## 10.3 · Jak EZ vybírá práh

Po výběru disku nebo složky EZ ukáže připojení, práh a metodu. Běžný Scan i Quick Scan volí stejný základ podle skutečného svazku. Na systémovém svazku zůstávají ochrany V4 a minimum 4 MiB. Vyšší práh může označit víc souborů. Před obnovou zopakuj Scan a zkontroluj frontu.

### Aktualizace a chybějící ikona

Při potížích s přechodem z 10.2 stáhni 13.2.5 ručně z GitHub Releases do místní složky mimo OneDrive. Porovnej výstup příkazu Get-FileHash .\SSDGentleRefresh_v13.2.5.exe s přiloženým SHA-256. Pokud Windows odepře přístup nebo chybí ikona, ověř dostupnost souboru, oprávnění a historii ochrany v Zabezpečení Windows. Při neshodě nebo bezpečnostním varování soubor nespouštěj. Ochranu nevypínej.

Ve verzích 10.3 až 11.0 ukládá SSD Lab nové verze do %LOCALAPPDATA%\SSDGentleRefresh\Updates. Po uložení znovu ověří velikost a SHA-256. Soubor nespouští ani nepřepisuje. Přenosná historie a nastavení zůstávají u původního EXE. Chceš-li je zachovat, ukonči starou verzi a umísti ověřené EXE do stejné místní složky jako dosud. Před stěhováním z OneDrivu zálohuj celou složku s daty programu.

## 10.2 · Výběr dat k obnově

[12 obrázků a návod v PDF](#screenshoty)

V Pro režimu vyber disk. ✓ označí rychlostní předvolbu podle aktuální generace PCIe. V SSD Lab můžeš automatiku vypnout. Pro první orientační měření otevři Quick Scan. Před obnovou spusť běžný Scan a zkontroluj frontu.

- **Stáří a soubory** nabízí věkové skupiny, vysvětlení možných příčin zpomalení, přehled latencí a opakované čtení konkrétního bloku.
- **Latence a LBA** přidává vzorkování celého zařízení. V **Pokrytí** najdeš přesné počty přečtených bajtů a pokračování přerušeného Full čtení.
- **Rozpočet** navrhne výběr podle odhadované časové úspory a objemu zápisů. Před potvrzením výběr zkontroluj.
- **Hry** pomáhají vybrat složku hry, omezit Scan na archivy a vynechat známá umístění osobních souborů.
- **Připojení** ukáže dostupnou generaci, šířku linky, firmware a vlastnosti svazku.
- **Výsledky V1–V4** porovnávají ověřené obnovy a odhadují čas jednoho čtení. V **Plánování** lze přidat kontrolu po 30, 90 a 180 dnech.

[Podrobný návod ke všem novinkám](docs/GUIDE_10_4_CS.md) je také v aplikaci pod SSD Lab → Nápověda.

### Rozsah testů 11.1

Prošlo 380 testů Pythonu a 400 kontrol WebView2. Viz [protokol](docs/TESTS_11_1_CS.md).

## Obnova z uložené fronty

Po přechodu z verze 10.0 proveď nový Scan. Před obnovou zkontroluj výběr ve frontě, zvlášť po restartu.

- V1 až V4 kontrolují totožnost souboru i svazku. Záměna souboru se stejnou velikostí a časem změny vede k přeskočení položky. Pokud ve frontě chybí potřebné identifikátory, zopakuj Scan.
- Výběr je uzamčený už během přípravy. Při změně verze fronty je nutné výběr znovu potvrdit.
- Při selhání uložení se obnova z fronty zablokuje. Pokud to oprávnění dovolí, stará fronta se odloží do souboru s příponou .stale. Po chybě oprav příčinu a zopakuj Scan. Pokud se nepodařilo starou frontu odložit, po restartu může být dostupný starší výběr.
- Po načtení fronty zůstává zachovaný čas měření. Obnova bez platné metody se nespustí.

## Aktualizace bez přihlášení

V režimu Pro otevři **Aktualizace**. Kontrola probíhá přes GitHub bez účtu nebo GitHub CLI. Ve v10.4 ji najdeš pod **SSD Lab → Aktualizace → Zkontrolovat verzi**.

- **Pouze stáhnout a ověřit** uloží verzované EXE do %LOCALAPPDATA%\SSDGentleRefresh\Updates. Přenosnou kopii spouštíš ručně.
- **Aktualizovat nyní** vymění stálé EXE po zavření aplikace. Můžeš ponechat zálohu a nechat aplikaci restartovat. Instalace vyžaduje připojení k internetu, zapisovatelnou složku a běžný uživatelský účet.
- Ve verzi 13.2.5 lze zkontrolovat dostupnost aktualizací a stáhnout EXE. Instalace z aplikace je do přidání důvěryhodného otisku certifikátu vypnutá.


## Pravidla V4

- V nabídce metod vyber **V4 System Safe** a spusť nový **Scan**. Fronty V4 z verze 9.19.9 a starších nelze použít. Pro Refresh spusť aplikaci jako správce. Před potvrzením zkontroluj svazek, číslo disku, čas Scanu, teplotu, počet vybraných souborů a horní odhad objemu proti limitu. Selektivní přesun může zapsat méně.
- Do 24 hodin platí běžný postup. Od 24 do 72 hodin se při vstupním čtení SHA znovu vyhodnotí rychlost. Už rychlé soubory vypadnou z fronty. Rozpracované přesuny mají vlastní kontrolu návaznosti a selektivní bloky se ověřují jednotlivě. Po 72 hodinách nebo při neplatném čase zopakuj Scan.
- Na systémovém svazku aplikace před spuštěním hledá procesy aktualizací, instalací a správy ovladačů. Při nálezu nebo nedostupném výpisu můžeš obnovu odložit, zopakovat kontrolu nebo vybrat **Jen data**. Tato volba zpracuje pouze běžné soubory s jediným odkazem pod Users mimo AppData. Ostatní položky zůstanou ve frontě. Přítomnost procesu je orientační a údržba může začít i později.
- V4 vyžaduje místní NTFS s písmenem, GUID a jedním fyzickým diskem. Vynucuje Move, SHA-256, kontrolu clusterů, výluky a teplotní limit 70 °C. Auto-TRIM zůstává vypnutý i při zapnuté volbě SSD Lab. Dočasný konflikt sdílení se před zahájením přesunu zkusí ještě jednou. Nedostupné položky z fronty se mohou zpracovat později.
- Po alarmu SMART nebo závažné chybě média ve V4 se v místní databázi uloží blokace Refresh pro V1–V4 na daném svazku. Nejprve zachraň data a zkontroluj stav disku. Blokaci odstraní úspěšný nový Scan V4 s vyhovující telemetrií. Platí pro tuto databázi a GUID svazku. Ruční TRIM je samostatná funkce.
- V SSD Lab lze nezávisle zapnout **Ověřit po restartu** pro budoucí soubory ověřené SHA. Aplikaci po restartu otevři a ponech spuštěnou. Plánovač každou minutu kontroluje odhad času startu Windows s tolerancí dvou minut. Kontrola čte soubory, měří rychlost a ověřuje SHA. Výsledek ukládá do databáze. Ruční spuštění může vyřídit i budoucí kontroly.
- Souhrn V4 a HTML report zobrazí soubory a bajty ověřené SHA, počet shodných clusterů, chyby mapy, nejvyšší vzorkovanou teplotu, změnu zdraví a chyb média a nedokončené kontroly. Pomlčka znamená nedostupný údaj. Výsledek popisuje logické přesuny v NTFS.

## Přesuny a pokračování

- **Přesuny V2–V4** kontrolují identitu souboru a svazku i zbývající limit před každým požadavkem. Potvrzená neshoda SHA nebo závažná chyba čtení zastaví další zápisy i automatický TRIM.
- **V3** standardně zopakuje dočasně zamčené soubory, upřednostní souvislé místo a ověří cílové clustery. Všechny tři volby můžeš přepnout. Report uvádí počet fragmentů před přesunem a po něm.
- **Po přerušení** aplikace porovná identitu, vstupní SHA a aktuální mapu NTFS. Pokud odpovídají, pokračuje zbývajícími rozsahy. U staré fronty bez ID souborů spusť nový Scan.
- **Čeká na ověření** znamená, že přesun již proběhl. V SSD Lab použij **Dokončit ověření** pro kontrolu obsahu bez dalšího přesunu.

Limit zápisu sleduje logický objem operací aplikace. Ověření clusterů se vztahuje k umístění v NTFS. Fyzické umístění v NAND řídí SSD. Samotné zpomalení souboru neprokazuje degradaci paměti.

## Instalace a sestavení

Windows 10/11 x64, WebView2 Runtime a pro spuštění ze zdroje Python 3.11+.

V kořeni projektu spusť v PowerShellu

~~~powershell
python -m pip install -r requirements.txt
pythonw .\src\ssd_gentle_refresh_v14.0_webview.py
~~~

Soubor **build.bat** sestaví **dist/SSDGentleRefresh_v14.0.exe**. Podrobnosti najdeš v [zásadách zabezpečení](SECURITY.md).

## Spuštění testů

Testy spouštěj v tomto pořadí z kořene projektu

~~~powershell
python -X utf8 tests/test_v100.py
python -X utf8 tests/test_hybrid_100.py
python -X utf8 tests/test_move_100.py
python -X utf8 tests/test_v4.py
python -X utf8 tests/test_compat.py
python -X utf8 tests/test_fix11.py
python -X utf8 tests/test_updates.py
python -X utf8 tests/test_self_update.py
python -X utf8 tests/test_audit100.py
python -X utf8 tests/test_diagnostics.py
python -X utf8 tests/test_analytics.py
python -X utf8 tests/test_games_104.py
python -X utf8 tests/test_layout11.py
python -X utf8 tests/test_ui_100.py
~~~

## Screenshoty

**První spuštění a aktualizace ve v11.1** · ukázková data

[![Setup](assets/screenshots/v11.1/Setup.png)](assets/screenshots/v11.1/Setup.png)

[![Updates](assets/screenshots/v11.1/Updates.png)](assets/screenshots/v11.1/Updates.png)

**Režim Pro ve v11.0 s ukázkovými daty**

[![Pro v11.0](assets/screenshots/v11.0/pro.png)](assets/screenshots/v11.0/pro.png)

**Herní výběr v10.4 s ukázkovými daty**

[![Herní výběr v10.4 s ukázkovými daty](assets/screenshots/v10.4/game-selection.png)](assets/screenshots/v10.4/game-selection.png)

**Verze 10.2** · Ukázková data. Kliknutím zvětšíš obrázek.

[Obrázkový průvodce v PDF](docs/SSD_Gentle_Refresh_10_2_CS.pdf) · [Novinky krok za krokem](docs/ILLUSTRATED_10_2_CS.md)

| Režim Pro | Automatický profil | Připojení |
| :---: | :---: | :---: |
| [![Režim Pro](assets/screenshots/v10.2/pro.png)](assets/screenshots/v10.2/pro.png) | [![Automatický profil](assets/screenshots/v10.2/profiles.png)](assets/screenshots/v10.2/profiles.png) | [![Připojení](assets/screenshots/v10.2/connection.png)](assets/screenshots/v10.2/connection.png) |

| Quick Scan | Hry | Stáří a soubory |
| :---: | :---: | :---: |
| [![Quick Scan](assets/screenshots/v10.2/quick-scan.png)](assets/screenshots/v10.2/quick-scan.png) | [![Hry](assets/screenshots/v10.2/games.png)](assets/screenshots/v10.2/games.png) | [![Stáří a soubory](assets/screenshots/v10.2/data-age.png)](assets/screenshots/v10.2/data-age.png) |

| Detail souboru | Celý disk | Pokrytí |
| :---: | :---: | :---: |
| [![Detail souboru](assets/screenshots/v10.2/file-detail.png)](assets/screenshots/v10.2/file-detail.png) | [![Celý disk](assets/screenshots/v10.2/whole-drive.png)](assets/screenshots/v10.2/whole-drive.png) | [![Pokrytí](assets/screenshots/v10.2/coverage.png)](assets/screenshots/v10.2/coverage.png) |

| Rozpočet | Výsledky V1–V4 | Plánování |
| :---: | :---: | :---: |
| [![Rozpočet](assets/screenshots/v10.2/budget.png)](assets/screenshots/v10.2/budget.png) | [![Výsledky V1–V4](assets/screenshots/v10.2/results.png)](assets/screenshots/v10.2/results.png) | [![Plánování](assets/screenshots/v10.2/schedule.png)](assets/screenshots/v10.2/schedule.png) |

<details>
<summary>Další snímky ze starších verzí</summary>

| Režim Pro (`EN`, graf měření) | Záložka Heatmapa (`CS`) | Nastavení SSD Lab (`CS`) |
| :---: | :---: | :---: |
| ![Pro Mode Screenshot](assets/screenshot_en_pro.png) | ![Heatmap Screenshot](assets/screenshot_heatmap.png) | ![SSD Lab Settings](assets/screenshot_ssdlab_settings.png) |

| Instantní S.M.A.R.T. tooltip | Historie a SMART (`EN`) | Režim EZ (`CS`, tmavý motiv) |
| :---: | :---: | :---: |
| ![SMART Popover Screenshot](assets/screenshot_smart_popover.png) | ![SSD Lab History](assets/screenshot_ssdlab_history.png) | ![EZ Mode Screenshot](assets/screenshot_cs_ez.png) |

| Scan | Refresh | GitHub |
| :---: | :---: | :---: |
| ![Scan](assets/screenshot_recommendations.png) | ![Refresh](assets/screenshot_results.png) | ![GitHub](assets/screenshot_updates.png) |

Snímky pocházejí ze starší verze a používají simulovaná data.

</details>

## Jak projekt podpořit

Pokud ti **SSD Gentle Refresh** pomohl nebo ušetřil čas:
- **Můžeš mě podpořit na [Ko-fi](https://ko-fi.com/tarkin94)** (0 % poplatek platformy) nebo přes **[PayPal.me](https://paypal.me/Tarkin94)** (dobrovolný jednorázový příspěvek):
  <br />
  <a href="https://ko-fi.com/tarkin94"><img src="https://img.shields.io/badge/Podpořit_na-Ko--fi-ff5e5b?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Podpořit na Ko-fi" /></a>
  <a href="https://paypal.me/Tarkin94"><img src="https://img.shields.io/badge/Podpořit_přes-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Podpořit přes PayPal" /></a>
- Dej repozitáři hvězdičku ⭐ a poděl se o zpětnou vazbu v [Issues](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues).

---

## Licence

Šířeno pod licencí [GNU GPL verze 3 (GPL-3.0-only)](LICENSE) — Copyright (c) 2026 **Tarkin94-a11y**.
Software je poskytován *„tak jak je“* bez jakékoli záruky.

Pro tuto verzi platí GPL-3.0-only. Dřívější vydání pod MIT i komponenty třetích stran si ponechávají původní licence.
