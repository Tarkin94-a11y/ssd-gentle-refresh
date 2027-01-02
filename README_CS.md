<p align="center">
  <img src="assets/logo.png" width="92" alt="SSD Gentle Refresh" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

> **v16.2.4** · **Nepodepsané EXE.** U v15.0.3 zaznamenal VirusTotal tři detekce, u dřívější testovací sestavy v15.0.4 dvě. Výsledky se nevztahují na nový soubor. Ponech ochrany Windows zapnuté a při varování soubor nespouštěj. [Rozsah testů](docs/TESTS_16_2_4.md)

<p align="center">
  <strong>Které soubory se z tvého SSD čtou pomalu?</strong><br />
  Změř čtení her nebo složek, obnov vybrané pomalé soubory a porovnej výsledek.
</p>

<p align="center">
  <a href="https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/latest"><img alt="Stáhnout pro Windows" src="https://img.shields.io/badge/St%C3%A1hnout-Windows_10%2F11_x64-087f72?style=for-the-badge" /></a>
  <a href="docs/GUIDE_16_CS.md"><img alt="První měření" src="https://img.shields.io/badge/N%C3%A1vod-Prvn%C3%AD_m%C4%9B%C5%99en%C3%AD-0969da?style=for-the-badge" /></a>
  <a href="https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/main/assets/videos/wizard-v15.0.3-en.mp4"><img alt="Video v angličtině · 47 s · simulovaná data" src="https://img.shields.io/badge/Video_EN-47_s_%C2%B7_simulace-0f766e?style=for-the-badge" /></a> (v15.0.3)
</p>

<p align="center">
  Windows 10/11 x64 · <a href="LICENSE">GPL-3.0-only</a> · Přenosné EXE · Výchozí režim offline · NVMe / SATA / USB<br />
  <a href="README.md">English README</a> ·
  <a href="CHANGELOG.md">Novinky</a> ·
  <a href="docs/TESTS_16_2_4.md">Výsledky testů</a> ·
  <a href="https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions">Diskuse</a>
</p>

**Začni měřením bez přepisu souborů.** V této ukázce Průvodce přečetl 16 GiB a našel tři pomalé soubory. Jejich obnova by znamenala odhadem 4 GiB zápisů. Můžeš skončit u měření, nastavit limit zápisů nebo vybrat jednotlivé soubory v režimu Pro.

![Průvodce našel v ukázkovém skenu 16 GiB tři pomalé soubory](assets/screenshots/v16.2.3/cs/results.png)

*Všechny snímky zachycují v16.2.3 s ukázkovými daty. Skutečné rychlosti i přínos obnovy závisí na disku a jeho zatížení.*

## Proč se starší soubory někdy čtou pomaleji?

Benchmark může ukázat vysokou rychlost, a přesto se jeden herní archiv načítá pomalu. V paměti NAND se časem může změnit napětí, podle kterého řadič rozlišuje uložené hodnoty. Pokud oprava chyb při prvním čtení nestačí, řadič může stejná data přečíst znovu s jiným nastavením. Výsledná data mohou být správná, jen na ně čekáš déle.

**Zkus stejnou složku změřit dvakrát v klidu.** Všímej si, zda se propad opakuje u stejných souborů. Rychlost ovlivňuje i teplota a práce na pozadí. [Jak výsledky vyhodnotit](docs/GUIDE_16_CS.md#retention)

## První měření

[Výběr cíle a velikosti souborů v průvodci](assets/screenshots/v16.2.3/cs/wizard.png)

1. [Stáhni EXE a soubor .sha256](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/latest) ze stejného vydání a [ověř kontrolní součet](docs/GUIDE_16_CS.md). EXE zatím nemá digitální podpis a instalace přímo z aplikace je vypnutá. Ochrany Windows ponech zapnuté.
2. **V horní liště vyber Průvodce.** Při prvním spuštění se otevře režim Pro. Klikni na datový disk a zvol **Spustit Scan**. Průvodce zkontroluje disk a navrhne nastavení.
3. **Prohlédni si nálezy.** Oranžové sloupce označují skupiny s pomalým čtením. Skutečný rozsah měření zjistíš podle počtu přečtených bajtů a přeskočených souborů. Obnovu musíš potvrdit.
4. **Porovnej výsledek.** Po obnově můžeš znovu změřit dotčené soubory a naplánovat pozdější kontrolu, abys zjistil, jak dlouho zlepšení vydrželo.

> **Před obnovou zálohuj důležité soubory.** Při chybách čtení nebo kritickém varování SMART dej přednost záchraně dat. Samotné pomalé čtení ještě neznamená poruchu SSD.

<a name="screenshoty"></a>

## Od propadu v grafu ke konkrétnímu souboru

V **Benchmarku** vyber pomalou oblast. Pokud máš odpovídající mapu z měření souborů na NTFS, Pro zobrazí soubory, které do oblasti zasahují. V ukázce jde o archiv `textures.pak`. Výběr ve frontě můžeš zúžit bez spuštění obnovy. Benchmark vyžaduje správce a čte fyzický disk napříč oddíly.

![Zvýrazněný propad v benchmarku se překrývá se souborem textures.pak](assets/screenshots/v16.2.3/cs/benchmark.png)

## Co najdeš v režimu Pro

| Co tě zajímá | Kam se podívat |
|---|---|
| Mohu zkontrolovat jen hry? | V části **Hry** vyber knihovny, složky nebo jen archivy. Kontrola spuštěných klientů pomáhá předejít konfliktům při aktualizaci. |
| Běží disk podle očekávání? | **Přehled** ukazuje teplotu a dostupné údaje SMART. Zkontroluj rychlost a šířku linky PCIe nebo spusť Scan či Benchmark jen pro čtení. |
| Je pomalá jen část velkého souboru? | **Scan** porovná průměr s pátým percentilem P5. V SSD Labu můžeš prozkoumat latenci bloků, stáří souborů i pokrytí měřením. |
| Vyplatí se obnova? | **Obnova** odhadne čas ušetřený při jednom čtení a umožní omezit objem logických zápisů. Selektivní přesun NTFS se může zaměřit na pomalé části souboru. |
| Vydrželo zlepšení? | **Heatmapa** ukáže stav před obnovou, po ní i rozdíl. V **Historii** sleduj opakovaná měření a následné kontroly až po 180 dnech. |

**Novinky ve v16.2.3** · V Pro otevři **SSD Lab** hned vedle **Nastavení**. Na jednom místě najdeš 13 nástrojů od historie SMART až po benchmark. Kalibrace, limity a výluky zůstávají v Nastavení.

![SSD Lab · Historie a SMART](assets/screenshots/v16.2.3/cs/lab.png)

[![Přehled disků a zkratky v režimu Pro](assets/screenshots/v16.2.3/cs/overview.png)](assets/screenshots/v16.2.3/cs/overview.png)

![Scan s ukázkovými výsledky](assets/screenshots/v16.2.3/cs/scan.png)

V této samostatné ukázce se 20 z 24 obnovených souborů vrátilo nad práh rychlosti. Mapa vpravo ukazuje, kde podíl pomalých dat klesl (zelená) nebo vzrostl (červená). Pro šedé oblasti chybí srovnatelné měření.

![Podíl pomalých dat před obnovou, po obnově a rozdíl v procentních bodech](assets/screenshots/v16.2.3/cs/heatmap.png)

## Jak sdílet výsledky

Po měření nebo obnově zvol **Sdílet výsledky**. Zkontroluj anglický souhrn, klikni na **Kopírovat** a otevři **Diskuse k výsledkům**. Příspěvek odešleš sám na GitHubu. Souhrn obsahuje číselné výsledky bez cest, názvů souborů, identifikátorů disků a protokolů.

[Opakovaná měření](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/2) · [Výsledky obnovy](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/3) · [Návrhy funkcí](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/4) · [Časté dotazy](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/5) · [Anketa o SSD](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/7)

<details>
<summary>Zobrazit náhled sdílení</summary>

![Náhled souhrnu před zkopírováním](assets/screenshots/v16.2.3/cs/community.png)

</details>

**Průvodce → Cíl → Minimální velikost souboru.** Automatika použije 4 MiB na systémovém svazku a 8 MiB jinde. Vyber 1, 16 nebo 64 MiB, všechny neprázdné soubory (0 MiB) nebo vlastní celé číslo v MiB. Například 16 MiB zahrne i soubor o velikosti přesně 16 MiB. Menší soubory mohou měření prodloužit a zkreslit. Po změně spusť nový Scan. Refresh pracuje jen s nalezenou frontou po potvrzení. Výluky a limit zápisu zůstávají v platnosti. Volba platí pro tuto relaci a nemění režim Pro.

## Jak jsme otestovali v16.2.4

- **713 regresních testů** prošlo v modulární aplikaci i v samostatném skriptu.
- Prošlo **563 kontrol rozhraní WebView2**, 66 samostatných importů a kontrola spuštění výsledného EXE.
- Při simulovaných operacích jsme ověřili přerušení, selhání zápisu žurnálu i zastaralé mapy disků. Součástí těchto testů nebyla obnova živého systému, fyzický benchmark ani TRIM.

Na vývoji a revizích se podílely OpenAI Codex a Google Gemini. Podrobnosti najdeš v [testovacím reportu](docs/TESTS_16_2_4.md) a [záznamu sestavení pro Windows](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/actions/workflows/build-windows.yml).

## Výběr metody

V režimu **Průvodce** aplikace rozpozná svazek Windows a zvolí V4 pro systém, V1 pro data nebo odpovídající metodu datové fronty. V režimu **Pro** výběr metody nastaví přepínače. U V1–V3 je můžeš upravit. V4 ochrany uzamkne.

| Metoda | Co udělá | Na co dát pozor |
|---|---|---|
| **V1 · Bezpečný přepis** | Vytvoří dočasnou kopii, ověří SHA-256 a vymění soubor přes ReplaceFileW. | Vyžaduje místo na kopii. Před smazáním zálohy ověřuje obsah a metadata. |
| **V2 · Systémový hybrid** | Podle cesty a počtu pevných odkazů vybere V1 nebo NTFS Move. | Když Move není dostupný, systémové položky nepřepne na V1. Pro běžná data lze zapnout náhradní Move. |
| **V3 · Čistý NTFS Move** | Přesouvá clustery na stejném svazku bez pomocné kopie. | Vyžaduje správce a místní NTFS. Ověření SHA je ve výchozím nastavení zapnuté. |
| **V4 · System Safe** | Vyžaduje dokončený chráněný Scan stejného svazku a používá Move s pevnými ochranami. | Na živém systému zůstávají některé soubory nedostupné. |

**Kompletní V4** zahrnuje i způsobilé rychlé soubory a může výrazně zvýšit objem zápisů. Fyzický zápis do NAND řídí firmware SSD.

<details>
<summary>Podrobnosti pro systémový disk a pokračování po přerušení</summary>

## Pravidla V4

- V nabídce metod vyber **V4 System Safe** a spusť nový **Scan**. Fronty V4 z verze 9.19.9 a starších nelze použít. Pro Refresh spusť aplikaci jako správce. Před potvrzením zkontroluj svazek, číslo disku, čas Scanu, teplotu, počet vybraných souborů a horní odhad objemu proti limitu. Selektivní přesun může zapsat méně.
- Do 24 hodin platí běžný postup. Od 24 do 72 hodin se při vstupním čtení SHA znovu vyhodnotí rychlost. Už rychlé soubory vypadnou z fronty. Rozpracované přesuny mají vlastní kontrolu návaznosti a selektivní bloky se ověřují jednotlivě. Po 72 hodinách nebo při neplatném čase zopakuj Scan.
- Na systémovém svazku aplikace před spuštěním hledá procesy aktualizací, instalací a správy ovladačů. Při nálezu nebo nedostupném výpisu můžeš obnovu odložit, zopakovat kontrolu nebo vybrat **Jen data**. Tato volba zpracuje pouze běžné soubory s jediným odkazem pod Users mimo AppData. Ostatní položky zůstanou ve frontě. Přítomnost procesu je orientační a údržba může začít i později.
- V4 vyžaduje místní NTFS s písmenem, GUID a jedním fyzickým diskem. Vynucuje Move, SHA-256, kontrolu clusterů, výluky a teplotní limit 70 °C. Auto-TRIM zůstává vypnutý i při zapnuté volbě SSD Lab. Dočasný konflikt sdílení se před zahájením přesunu zkusí ještě jednou. Nedostupné položky z fronty se mohou zpracovat později.
- Po alarmu SMART nebo závažné chybě média ve V4 se v místní databázi uloží blokace Refresh pro V1–V4 na daném svazku. Nejprve zachraň data a zkontroluj stav disku. Blokaci odstraní úspěšný nový Scan V4 s vyhovující telemetrií. Platí pro tuto databázi a GUID svazku. Ruční TRIM je samostatná funkce.
- V Plánování lze nezávisle zapnout **Ověřit po restartu** pro budoucí soubory ověřené SHA. Aplikaci po restartu otevři a ponech spuštěnou. Plánovač každou minutu kontroluje odhad času startu Windows s tolerancí dvou minut. Kontrola čte soubory, měří rychlost a ověřuje SHA. Výsledek ukládá do databáze. Ruční spuštění může vyřídit i budoucí kontroly.
- Souhrn V4 a HTML report zobrazí soubory a bajty ověřené SHA, počet shodných clusterů, chyby mapy, nejvyšší vzorkovanou teplotu, změnu zdraví a chyb média a nedokončené kontroly. Pomlčka znamená nedostupný údaj. Výsledek popisuje logické přesuny v NTFS.

## Přesuny a pokračování

- **Přesuny V2–V4** kontrolují identitu souboru a svazku i zbývající limit před každým požadavkem. Potvrzená neshoda SHA nebo závažná chyba čtení zastaví další zápisy i automatický TRIM.
- **V3** standardně zopakuje dočasně zamčené soubory, upřednostní souvislé místo a ověří cílové clustery. Všechny tři volby můžeš přepnout. Report uvádí počet fragmentů před přesunem a po něm.
- **Po přerušení** aplikace porovná identitu, vstupní SHA a aktuální mapu NTFS. Pokud odpovídají, pokračuje zbývajícími rozsahy. U staré fronty bez ID souborů spusť nový Scan.
- **Čeká na ověření** znamená, že přesun již proběhl. V SSD Lab použij **Dokončit ověření** pro kontrolu obsahu bez dalšího přesunu.

Limit zápisu sleduje logický objem operací aplikace. Ověření clusterů se vztahuje k umístění v NTFS. Fyzické umístění v NAND řídí SSD. Samotné zpomalení souboru neprokazuje degradaci paměti.

</details>

## Návody a podpora

[První měření](docs/GUIDE_16_CS.md) · [Technická specifikace](docs/TECHNICAL_SPEC_CS.txt) · [Přehled vydání](docs/RELEASES_CS.md) · [Archiv postupů pro starší verze](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v15.0.1/README_CS.md) · [Sestavení ze zdroje](docs/BUILD_12.md)

[Bezpečnost](SECURITY.md) · [Soukromí](PRIVACY.md) · [Podepisování](CODE_SIGNING.md) · [Odinstalace](docs/UNINSTALL.md)

[Diskuse](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions) · [Nahlásit chybu](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/issues/new/choose) · [Podpořit na Ko-fi](https://ko-fi.com/tarkin94) · [PayPal](https://paypal.me/Tarkin94)

## Licence

Šířeno pod licencí [GNU GPL verze 3 (GPL-3.0-only)](LICENSE) — Copyright (c) 2026 **Tarkin94-a11y**.
Software je poskytován *„tak jak je“* bez jakékoli záruky.

Licence přibalených knihoven uvádí [přehled komponent třetích stran](docs/THIRD_PARTY.md).
