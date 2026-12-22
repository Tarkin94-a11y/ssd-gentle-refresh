# Obrázkový průvodce verzí 10.2

[Stáhnout PDF · 12 stran](SSD_Gentle_Refresh_10_2_CS.pdf) · [Galerie snímků](../README_CS.md#screenshoty) · [Screenshot gallery](../README.md#screenshots)

Rozklikni název funkce pro postup a snímek obrazovky. Snímky používají ukázková data. Změny prahů pro EZ z verze 10.3 jsou v úvodu tohoto changelogu.

<details>
<summary><strong>1. Novinky v SSD Gentle Refresh</strong></summary>

**Pro → karta disku → SSD Lab**

Začni výběrem disku. Vpravo nahoře otevři SSD Lab. Sedm nových záložek najdeš za položkou Latence a LBA. Na menší obrazovce se část nabídky přesune na další řádek.

![Režim Pro](../assets/screenshots/v10.2/pro.png)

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

![Automatický profil](../assets/screenshots/v10.2/profiles.png)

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

![Připojení](../assets/screenshots/v10.2/connection.png)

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

![Quick Scan](../assets/screenshots/v10.2/quick-scan.png)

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

![Hry](../assets/screenshots/v10.2/games.png)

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

![Stáří a soubory](../assets/screenshots/v10.2/data-age.png)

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

![Detail souboru](../assets/screenshots/v10.2/file-detail.png)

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

![Celý disk](../assets/screenshots/v10.2/whole-drive.png)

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

![Pokrytí](../assets/screenshots/v10.2/coverage.png)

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

![Rozpočet](../assets/screenshots/v10.2/budget.png)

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

![Výsledky V1–V4](../assets/screenshots/v10.2/results.png)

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

![Plánování](../assets/screenshots/v10.2/schedule.png)

**Kdy se kontrola provede**

Aplikace musí běžet a disk musí být připojený. Pokud se měření opozdí, uloží se skutečný čas. V Plánování můžeš také spustit čekající kontroly hned.

**Kde najdeš výsledky**

Ve Výsledcích V1–V4 sleduj dlouhodobé mediány a jednotlivé soubory. Porovnej rychlost těsně po obnově s následnou kontrolou. Tři tečky znamenají čekání a výstraha neúspěšnou kontrolu.

> Změněný nebo nedostupný soubor se nepočítá jako úspěšně ověřený. Kontroly nespouštějí automatický Refresh.

</details>
