<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selektivní obnova studených dat na NVMe / SATA / USB SSD pro Windows 10/11</strong><br />
  Změř čtení souborů, vyber pomalá data a porovnej výsledky před obnovou a po ní.
</p>

<p align="center">
  <a href="README.md">English README</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_CS.txt">Technická specifikace</a> ·
  <a href="SECURITY.md">Bezpečnost</a>
</p>

<p align="center">
  <img alt="Verze" src="https://img.shields.io/badge/verze-10.1_WebView-0ea5e9" />
  <img alt="Platforma" src="https://img.shields.io/badge/platforma-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/síť-offline_by_default-10b981" />
  <img alt="Licence" src="https://img.shields.io/badge/licence-MIT-green" />
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Podpořit-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Podpořit-00457C?logo=paypal&logoColor=white" /></a>
</p>

**[Stáhnout pro Windows x64 · v10.1](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v10.1)**

---

## První použití

**Začni Scanem.** Projde vybraný disk nebo složku bez přepisování měřených souborů. Aplikace může ukládat nastavení, historii a frontu. Volba **Jen diagnostika** blokuje Refresh i TRIM.

1. Vyber cílovou složku a spusť **Scan**. Pro první pokus stačí malá složka se zálohovanými daty.
2. V grafu a heatmapě zkontroluj průměrnou rychlost (AVG) a pátý percentil (P5). Nízké P5 upozorňuje na pomalé části souboru. Zopakuj měření při menší zátěži.
3. Vyber doporučené soubory nebo všechny pomalé položky. Před potvrzením **Refresh** zkontroluj metodu, seznam souborů a limit zápisu v GiB.
4. Výsledek porovnej s pozdějším Scanem. Krátce po zápisu může rychlost ovlivnit mezipaměť SSD.

**Před obnovou zálohuj důležitá data.** Při chybách čtení nebo varování SMART nejdřív zajisti data a prověř disk. Full Refresh vynechá měření rychlosti a může výrazně zvýšit zápisy.

## Výběr metody

V režimu **EZ** aplikace rozpozná svazek Windows a zvolí V4 pro systém, V1 pro data nebo odpovídající metodu datové fronty. V režimu **Pro** výběr metody nastaví přepínače. U V1–V3 je můžeš upravit. V4 ochrany uzamkne.

| Metoda | Co udělá | Na co dát pozor |
|---|---|---|
| **V1 · Bezpečný přepis** | Vytvoří dočasnou kopii, ověří SHA-256 a vymění soubor přes ReplaceFileW. | Vyžaduje místo na kopii. Před smazáním zálohy ověřuje obsah a metadata. |
| **V2 · Systémový hybrid** | Podle cesty a počtu pevných odkazů vybere V1 nebo NTFS Move. | Když Move není dostupný, systémové položky nepřepne na V1. Pro běžná data lze zapnout náhradní Move. |
| **V3 · Čistý NTFS Move** | Přesouvá clustery na stejném svazku bez pomocné kopie. | Vyžaduje správce a místní NTFS. Ověření SHA je ve výchozím nastavení zapnuté. |
| **V4 · System Safe** | Vyžaduje dokončený chráněný Scan stejného svazku a používá Move s pevnými ochranami. | Na živém systému zůstávají některé soubory nedostupné. |

## v10.1 · Latence a mapa LBA

V režimu Pro otevři **SSD Lab → Latence a LBA**. Po aktualizaci spusť nový Scan, aby se naplnila mapa. Přehledy zůstávají v paměti do dalšího měření daného druhu nebo ukončení aplikace.

1. **Soubory.** Běžný Scan vytvoří histogram dob čtení bloků ve 12 pásmech od ≤0,25 do >256 ms. Vyšší latence může souviset také s vytížením disku. Srovnávej stejnou velikost bloku.
2. **Mapa LBA.** Každá z 512 buněk ukazuje nejvyšší naměřenou latenci ve své oblasti. Šedá znamená bez měření. LBA je logická adresa sektoru na zařízení. Z mapy nelze určit umístění buněk NAND.
3. **Vyhledání souboru.** Zapni Historii a mapu, spusť souborový Scan a klikni na buňku nebo zadej LBA. U běžného NTFS na jednom oddílu uvidíš rozsah, cestu a pozici v souboru. Snímek zahrnuje jen změřené soubory z posledního Scanu a nejvýše 100 000 úseků, dotaz vrací až 100 shod. Po přesunu, obnově nebo změně oddílů Scan zopakuj.
4. **Adaptivní blok.** V Nastavení zapni Adaptivní velikost bloku. Tlačítko Auto u prahu vybere podle doporučené rychlosti také blok 1–16 MiB. Po změně bloku zopakuj Scan. Test celého disku má vlastní Auto, které změří třikrát začátek zařízení a zvolí jednu velikost pro celý průchod.
5. **Celý disk.** Jako správce vyber kořen jednotky, například D:\, otevři Celý disk a před potvrzením zkontroluj číslo disku a kapacitu. Test čte celé zařízení včetně ostatních oddílů a volného místa. Nezapisuje sektory ani nepřidává soubory do fronty obnovy. Vyžaduje místní svazek s jediným diskovým úsekem. Při chybě čtení skončí. Může trvat hodiny, sleduj teplotu. Při známkách poruchy nejprve zálohuj data.
6. **Před a po.** Dvojitý histogram poslední obnovy zahrnuje jen úspěšně ověřené soubory se SHA-256 a odpovídajícím počtem čtení. V1 měří zdroj a ověřovací čtení kopie, Move měří čtení před přesunem a po něm. Bezprostřední výsledek může ovlivnit cache.
7. **Opakování.** Volba Opakovat pomalé bloky v Nastavení přidá dvě čtení celého bloku pod ručním prahem MB/s a použije medián. Výchozí stav je vypnuto. Selektivní přesun má vlastní kontrolu. U celého disku se opakování řídí samostatným limitem v ms, standardně 20 ms.

### Ověření v10.1

Prošlo 325 testů Pythonu a 314 kontrol WebView2. Na izolovaném NTFS VHDX prošlo 15 scénářů V1–V4 a navíc kontrola diagnostiky, která zahrnovala vyhledání souboru podle LBA, opakování, přečtení všech 1,5 GiB a kontrolu obsahu testovacího souboru. Úspěšné scénáře V4 používaly simulovaný SMART. Netestovali jsme obnovu živého systémového SSD, skutečný restart ani výpadek napájení.

## Obnova z uložené fronty

Po přechodu z verze 10.0 proveď nový Scan. Před obnovou zkontroluj výběr ve frontě, zvlášť po restartu.

- V1 až V4 kontrolují totožnost souboru i svazku. Záměna souboru se stejnou velikostí a časem změny vede k přeskočení položky. Pokud ve frontě chybí potřebné identifikátory, zopakuj Scan.
- Výběr je uzamčený už během přípravy. Při změně verze fronty je nutné výběr znovu potvrdit.
- Při selhání uložení se obnova z fronty zablokuje. Pokud to oprávnění dovolí, stará fronta se odloží do souboru s příponou .stale. Po chybě oprav příčinu a zopakuj Scan. Pokud se nepodařilo starou frontu odložit, po restartu může být dostupný starší výběr.
- Po načtení fronty zůstává zachovaný čas měření. Obnova bez platné metody se nespustí.

## Aktualizace bez přihlášení

V režimu Pro otevři **SSD Lab → Aktualizace → Zkontrolovat verzi**. Aplikace načte poslední veřejné stabilní vydání a jeho poznámky přímo z GitHubu přes HTTPS. Nepotřebuje GitHub CLI, účet ani token. Z verze 9.19.11 nebo starší přejdi na 10.1 ručním stažením EXE ze stránky [Releases](../../releases).

- **Kontrola při spuštění** je standardně vypnutá. Přepínač na záložce Aktualizace se uloží okamžitě. Při zapnutí se aplikace pokusí načíst informace při startu. Samotné EXE se stahuje jen na vyžádání.
- **Nyní ne** zavře upozornění. **Přeskočit verzi** potlačí automatické upozornění pro danou verzi. Ruční kontrola ji stále zobrazí.
- **Stáhnout a ověřit** zkontroluje neměnnost vydání, název, adresu, velikost a SHA-256 podle údajů GitHub API. Uloží nové EXE vedle původního. Před spuštěním nové verze ukonči starou. Aplikace žádné EXE sama nespouští ani nepřepisuje.
- Během úlohy a v režimu Jen diagnostika je stahování zablokované. Soukromá vydání anonymní kontrola neuvidí ani při přihlášení v prohlížeči. Pokud máš oprávnění, stáhni v takovém případě EXE přímo ze stránky Releases.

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

Windows 10/11 x64, WebView2 Runtime a pro spuštění ze zdroje Python 3.11+. [Vydání ke stažení](../../releases) mohou mít jinou verzi než větev main. Pro verzi 10.1 použij zdroj z této větve nebo odpovídající vydání.

V kořeni projektu spusť v PowerShellu

~~~powershell
python -m pip install -r requirements.txt
pythonw .\src\ssd_gentle_refresh_v10.1_webview.py
~~~

Soubor **build.bat** sestaví **dist/SSDGentleRefresh_v10.1.exe**. Podrobnosti najdeš v [zásadách zabezpečení](SECURITY.md).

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
python -X utf8 tests/test_audit100.py
python -X utf8 tests/test_diagnostics.py
python -X utf8 tests/test_ui_100.py
~~~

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

Snímky pocházejí ze starší verze a používají simulovaná data.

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
