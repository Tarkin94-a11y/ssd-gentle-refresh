# SSD Gentle Refresh 12.0 · Jak ověřit výsledek

Nejdřív vyber jednu složku a spusť **Scan**. Podle výsledku vyber soubory do fronty. Po obnově použij **Přeměřit obnovené**. Tak zjistíš, zda se rychlost změnila i při novém čtení. Ukázky rozhraní v tomto návodu používají simulovaná data.

## 1. Práh podle disku

V **SSD Lab → Nastavení** ponech zapnutou historii a **Kalibraci SSD**. Pro EZ použij běžný Scan s blokem 16 MiB. Výsledek platí pro další Scan. Probíhající výběr se nezmění.

![Doporučení v Pro](v12/calibration-cs.png)

- **EZ** převezme použitelný profil. Při prvním měření nebo bez vhodných dat vychází z připojení disku a záložní předvolby. **Pro** ukáže tlačítko pod profily. Prah se převezme teprve kliknutím. Starší rychlý odhad z několika souborů zůstává samostatný.
- Potřebuješ nejméně sedm souborů o velikosti alespoň 32 MiB a zároveň tří bloků. Při 16 MiB je to 48 MiB. Bere se až 512 největších změřených souborů. Každý má stejnou váhu. AVG vychází z poloviny mediánu a P5 z 60 % AVG. SATA a známé aktivní linky PCIe mohou AVG omezit. P90 je orientační.
- Profil se váže na svazek, zařízení, připojení a blok. Platí nejvýše 30 dní. Při neúplném Scanu, měření s omezením rychlosti, opakování bloků, zjištěném zatížení, teplotě od 60 °C nebo velkém rozptylu se nová kalibrace neuloží. Při poklesu mediánu přes 30 % se zachová platný starší profil. Chybějící údaje o vytížení či teplotě omezují spolehlivost.
- U USB adaptérů se schopnosti identifikace liší. Pokud převodník nehlásí vhodné údaje, použij předvolbu nebo ruční práh. Výsledek závisí také na skladbě dat.

## 2. Výběr, hry a rozpočet

V **Herním režimu** vyber složky a případně **Jen archivy**. Ukonči hru i klienta, pozastav aktualizace a spusť Scan. V herním režimu se vynechávají manifesty, stahování, některé mezipaměti a uživatelská data. Kontrolují se procesy a změny vybraných značek Steamu, Epic a dalších klientů. Při zjištěném konfliktu se práce zastaví. Kontrola není atomický zámek launcheru. V1 může změnit ID souboru. SHA-256 porovnává obsah se stavem před operací. Klient si může i tak vyžádat ověření či aktualizaci.

V **SSD Lab → Rozpočet** zvol limit GiB a řazení podle očekávané úspory času na GiB. Porovnej návrh s frontou a potvrď výběr. Výpočet pracuje s logickými daty. U selektivního přesunu počítá rozsahy zaokrouhlené na clustery, pokud zná jejich velikost. Opakovaně pomalé nebo zhoršené soubory po ruční kontrole se označí a automatický návrh je vynechá.

Volitelná **pauza při malém zrychlení** se nabídne mezi soubory po nejméně třech ověřených dvojicích, když medián posledních až deseti zisků nedosáhne 10 %. Nastane nejvýše jednou za běh. Můžeš pokračovat nebo zastavit. Samostatná volba zastavení při nízkém přínosu má vlastní pravidla. Program sám výběr nerozšiřuje.

## 3. Výsledek po obnově

![Panel účinnosti](v12/outcome-cs.png)

Po dokončení zkontroluj počty ověřených SHA-256 a alokací. Údaj **Ihned po** porovnává časy přečtení spárovaných souborů, tedy celkové bajty dělené součtem časů. Výsledek může ovlivnit cache. Klikni na **Přeměřit obnovené**. Kontrola znovu přečte pouze způsobilé soubory, ověří svazek, ID po obnově, velikost, čas a SHA-256. Nepřepisuje cílové soubory. Pro nezávislejší údaj ji můžeš vyvolat i později z Heatmapy původního běhu. Bez vstupního měření nelze vyčíslit zrychlení.

| Stav | Význam při přeměření |
|---|---|
| Splněno | Dosažen původní AVG a případně P5 |
| Zrychleno | Zisk nad 5 %, práh zatím nesplněn |
| Stále pomalé | Pod prahem, změna do ±5 % |
| Zhoršení | Pod prahem a propad přes 5 % |
| Neověřeno | Chybí srovnatelné údaje nebo kontrola selhala |

Při neshodě SHA nebo změně souboru zkontroluj log a zálohu. Neopakuj automaticky zápis. Počet kontrol po 30 a více dnech označuje provedená měření, nikoliv počet trvale zrychlených souborů.

## 4. Heatmapa a historie

![Spárované mapy](v12/maps-cs.png)

V Pro otevři **Heatmapu** a vyber běh Refresh. Přepínej mezi okamžitým výsledkem a kontrolním čtením. Před a Po mají stejnou původní polohu. Barva odpovídá podílu pomalých bajtů v měřené části oblasti. Hranice pásem jsou 1, 5, 15, 40 a 75 %. Pokles ze 40 % na 10 % znamená zelené zlepšení o 30 procentních bodů. Červená v rozdílu označuje zhoršení. Prázdné pole nemá srovnatelná data. Toto zobrazení neukazuje fyzickou polohu NAND.

Vyber dlaždici pro seznam souborů, přibliž mapu nebo změň rozlišení. Kliknutím na soubor otevři historii. **PNG** uloží trojici map, **HTML** souhrn a až 200 položek účinnosti. Staré záznamy mohou vyžadovat režim Minimum. U dvojice Scanů lze porovnat shodné soubory na stejném svazku s týmž blokem. Pokles o 30 % proti nejrychlejšímu srovnatelnému čtení je podnět k přeměření. Dvě pomalá měření s odstupem alespoň hodiny mohou vést k upozornění na opakovaný pokles.

## 5. Systémový svazek

![Rozsah V4](v12/v4-cs.png)

V4 zachovává vlastní ochrany a kontrolu SMART. **Kompletní** zahrne způsobilé soubory po Scanu v rámci výluk, historie, limitu a oprávnění. Zálohuj důležitá data předem. [Návod V4 Full](GUIDE_11_2_CS.md) · [Ochrana Windows](GUIDE_11_3_CS.md) · [Rozsah testů](TESTS_12.md) · [Odinstalování](UNINSTALL.md).
