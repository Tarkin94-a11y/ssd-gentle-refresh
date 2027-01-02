# SSD Gentle Refresh 16.2.3 • První měření

**Novinky ve v16.2.3** · V Pro otevři **SSD Lab** hned vedle **Nastavení**. Na jednom místě najdeš 13 nástrojů od historie SMART až po benchmark. Kalibrace, limity a výluky zůstávají v Nastavení.

> **Nepodepsané EXE.** U v15.0.3 zaznamenal VirusTotal tři detekce, u dřívější testovací sestavy v15.0.4 dvě. Výsledky se nevztahují na nový soubor. Ponech ochrany Windows zapnuté a při varování soubor nespouštěj. [Rozsah testů](TESTS_16_2_3.md)

WebView2 při každém spuštění použije novou složku v `%LOCALAPPDATA%\SSDGentleRefresh\WebView2`. Při chybě zkusí jednou dočasnou složku. Pokud se okno neotevře, pošli kód chyby a uveď, jestli aplikace běžela jako správce. Před sdílením skryj uživatelské jméno v cestě.

**[Průvodce za 47 sekund](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/main/assets/videos/wizard-v15.0.3-en.mp4)** · v15.0.3 · Anglické video, MP4, 2,2 MB. Na simulovaných datech uvidíš měření 16 GiB, výběr tří souborů o velikosti 4 GiB a kontrolu po obnově.

**Průvodce → Cíl → Minimální velikost souboru.** Automatika použije 4 MiB na systémovém svazku a 8 MiB jinde. Vyber 1, 16 nebo 64 MiB, všechny neprázdné soubory (0 MiB) nebo vlastní celé číslo v MiB. Například 16 MiB zahrne i soubor o velikosti přesně 16 MiB. Menší soubory mohou měření prodloužit a zkreslit. Po změně spusť nový Scan. Refresh pracuje jen s nalezenou frontou po potvrzení. Výluky a limit zápisu zůstávají v platnosti. Volba platí pro tuto relaci a nemění režim Pro.

Tabulka ukazuje nejvýše 100 souborů. Do výběru se zahrnou všechny odpovídající položky fronty včetně těch mimo náhled. Při neúplné mapě nebo změně cíle aplikace výběr neuloží. Po obnově spusť nový sken. V grafu se pohybuj šipkami, klávesami Home a End.

Stáhni EXE a soubor .sha256 ze stejného vydání. V PowerShellu porovnej výstup příkazu `Get-FileHash .\SSDGentleRefresh_v16.2.3.exe` s kontrolním součtem. EXE není podepsané. Ochrany Windows nech zapnuté.

![Výběr cíle a velikosti souborů v průvodci](../assets/screenshots/v16.2.3/cs/wizard.png)

## 1. Přehled a Sken

Po prvním spuštění bez uložených předvoleb se otevře režim Pro. V horní liště lze kdykoli zvolit Průvodce. V Přehledu porovnej model, písmeno jednotky a volné místo. Dva oddíly mohou ležet na stejném SSD.

![Přehled s ukázkovými daty](../assets/screenshots/v16.2.3/cs/overview.png)

Pro první zkoušku otevři **Sken**, vyber menší složku a ověř práh rychlosti i minimální velikost. Spusť čtení. Dokončení skenu se vztahuje na zvolený rozsah a filtry. Skutečně přečtený objem posuzuj podle výsledků a pokrytí. V panelu **Hry** lze zúžit měření na herní knihovny a archivy.

![Měření](../assets/screenshots/v16.2.3/cs/scan.png)

![Průvodce našel v ukázkovém skenu 16 GiB tři pomalé soubory](../assets/screenshots/v16.2.3/cs/results.png)

### Jak obnovit pomalé soubory na datovém disku

Máš na disku třeba starší ISO soubory her? Stačí vybrat disk. Průvodce sám změří rychlost čtení a navrhne obnovu pomalých souborů.

1. Přepni na **Průvodce** a klikni na disk s daty, například **D:**.
2. Vše nech na výchozím nastavení a klikni na **Spustit Scan**. Počkej na dokončení. Zatím se nic nepřepisuje.
3. Pokud průvodce našel pomalé soubory, klikni na **Zkontrolovat obnovu**.
4. Zkontroluj písmeno disku a odhad zápisu. Pokud máš důležitá data zálohovaná, zaškrtni potvrzení, klikni na **Pokračovat k potvrzení** a potvrď obnovu.
5. Ve výsledku uvidíš, kolik dat se skutečně obnovilo. S odstupem můžeš stejný disk znovu změřit.

**Co se obnoví?** Všechny způsobilé pomalé soubory nalezené na vybraném disku, včetně ISO. Rychlé soubory zůstanou beze změny. Pokud se nic pomalého nenajde, není co potvrzovat. Pokud odhad překročí limit, průvodce zápis nespustí.

**Proč to pomůže u velkého ISO?** I když se obraz jako celek čte rychle, aplikace automaticky znovu změří podezřelá místa. U obrazu od 1 GiB stačí osm sousedních pomalých bloků po 16 MiB, tedy 128 MiB, které zůstanou pomalé i při druhém čtení. Ve výchozím režimu na datovém disku se pak obnoví celé ISO. Pokud máš obraz připojený jako virtuální mechaniku, před spuštěním ho odpoj.

### Kontrola velkého obrazu ISO v Pro

1. Vyber složku s obrazem a spusť běžný **Sken**. Nech vypnutou volbu **Jen průměr**. Ostatní filtry platí dál.
2. Pokud AVG a P5 vyhovují, sken vyhledá celé sousední bloky pod rychlostním prahem P5. Při dalším čtení musí ve stejném místě zůstat pomalých nejméně 128 MiB a současně alespoň dva bloky. U 16MiB bloků jde o osm bloků za sebou. Oddělené propady se nesčítají.
3. Ve frontě hledej důvod **ISO** a v protokolu potvrzený objem v MiB. Sken do obrazu nezapisuje. Před potvrzením obnovy zálohuj důležitá data a zkontroluj limit zápisu. V1 přepíše celý soubor a potřebuje místo na kopii plus 512 MiB. Pouze selektivní NTFS Move omezí přesun na ověřené rozsahy.

Opakovaný propad sám o sobě neprokazuje degradaci NAND. Porovnej stejný soubor při podobném zatížení.

## SSD Lab a Nastavení

V Pro klikni na **SSD Lab → Historie a SMART** a vyber běh podle času. Porovnej teplotu a zápisy před a po obnově. Údaje zařízení zahrnují i práci jiných aplikací. V **Pokrytí** ověř rozsah skenu, ve **Stáří a soubory** prozkoumej konkrétní soubor a v **Rozpočtu** odhadni přínos v rámci limitu zápisu.

![Historie a SMART](../assets/screenshots/v16.2.3/cs/lab.png)

Pro změnu předvoleb otevři **Pro → Nastavení**, uprav volby a klikni na **Uložit nastavení**. Změny ulož před přepnutím panelu. V průvodci vede **Kalibrace a volby** přímo na stejný formulář. SSD Lab otevřeš například přes SMART. Po návratu do Pro se obnoví předchozí panel.

![Nastavení v režimu Pro](../assets/screenshots/v16.2.3/cs/settings.png)

## 2. Benchmark a Heatmapa

Benchmark vyžaduje správce a čte fyzický disk včetně dalších oddílů. Vzorek je rychlejší, úplný průchod může trvat hodiny. Pro srovnání si ponech první výsledek jako referenci a v téže relaci zopakuj měření se stejnými parametry a při podobné zátěži.

![Zvýrazněný propad v benchmarku se překrývá se souborem textures.pak](../assets/screenshots/v16.2.3/cs/benchmark.png)

Klikni na pomalou oblast. Pokud má aplikace platnou mapu z odpovídajícího skenu NTFS, zobrazí až 100 překrývajících se souborů podle velikosti překryvu. Při změně rozložení disku nebo po obnově zopakuj sken. Prázdný seznam nedokazuje, že v oblasti nejsou data. V **Heatmapě** zkontroluj rozsah měření. Jeden propad rychlosti sám o sobě neprokazuje degradaci.

V této samostatné ukázce se 20 z 24 obnovených souborů vrátilo nad práh rychlosti. Mapa vpravo ukazuje, kde podíl pomalých dat klesl (zelená) nebo vzrostl (červená). Pro šedé oblasti chybí srovnatelné měření.

![Podíl pomalých dat před obnovou, po obnově a rozdíl v procentních bodech](../assets/screenshots/v16.2.3/cs/heatmap.png)

## 3. Obnova, Historie a Nastavení

Volba souborů z oblasti po potvrzení omezí výběr ve stávající frontě. Nezačne zapisovat. V panelu **Obnova** ověř cíl, soubory, metodu V1–V4 a limit zápisu. Při neshodě cíle s frontou proveď nový sken správné složky. Pro test GUI zde skonči. Skutečná obnova mění data na disku. Nejdřív si udělej zálohu.

V **Historii** porovnej běhy. Po obnově ověř rychlost opakovaným měřením s odstupem. V **Nastavení** najdeš předvolby a aktualizace. Dokud není nastaven důvěryhodný vydavatel, instalace přímo z aplikace zůstává vypnutá.

## Nedokončené operace

Pokud po přesunu selhala kontrola identity a před přesunem nevznikl otisk SHA-256, nelze zpětně potvrdit shodu. Porovnej soubor s důvěryhodnou zálohou. V panelu Obnova otevři nedokončené operace, zvol **Uzavřít bez ověření** a potvrď. Aplikace pouze uzavře záznam. Soubor se nezmění a nebude označen jako ověřený. Tato možnost se nevztahuje na neshodu SHA-256 ani na chybu mapování.

Při chybě zápisu do žurnálu se operace zastaví. Před opakováním zkontroluj protokol i stav souboru, protože přesun již mohl proběhnout.

## Jak sdílet výsledky

Po měření nebo obnově zvol **Sdílet výsledky**. Zkontroluj anglický souhrn, klikni na **Kopírovat** a otevři **Diskuse k výsledkům**. Příspěvek odešleš sám na GitHubu. Souhrn obsahuje číselné výsledky bez cest, názvů souborů, identifikátorů disků a protokolů.

[Opakovaná měření](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/2) · [Výsledky obnovy](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/3) · [Návrhy funkcí](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/4) · [Časté dotazy](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/5) · [Anketa o SSD](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/discussions/7)

Bublina v horní liště otevře komunitní odkazy i bez výsledku. Po obnově se rychlosti před a po zobrazí jen pro ověřené dvojice. Rychlost naměřenou bezprostředně po zápisu může ovlivnit mezipaměť. Pro srovnání po čase zopakuj měření.

<a id="retention"></a>

![Náhled souhrnu před zkopírováním](../assets/screenshots/v16.2.3/cs/community.png)

## Proč se může čtení časem zpomalit

Představ si dvě hry na stejném SSD. Jednu jsi právě nainstaloval, druhá má několik měsíců stejný archiv. I když se obě vejdou na jeden disk, řadič může při čtení jejich dat odvést různé množství práce.

**Co se děje uvnitř SSD?** Řadič rozlišuje stavy buněk NAND pomocí referenčních napětí. Od zápisu se může změnit rozložení prahových napětí buněk. Když první čtení obsahuje víc chyb, než dokáže opravit korekční kód (ECC), může řadič čtení opakovat s jiným referenčním napětím (*read retry*). Každý další pokus prodlužuje čekání. [Výzkum stárnutí záznamu](https://arxiv.org/abs/1805.02819) · [Měření dopadu opakovaného čtení u 3D NAND](https://arxiv.org/abs/2104.09611)

**Co ukáže aplikace?** Scan měří rychlost čtení souborů ve Windows. Nevidí počet pokusů uvnitř řadiče. Datum změny souboru také neříká, kdy řadič naposledy zapsal jeho obsah do konkrétních buněk. Firmware může data přesouvat sám.

1. Pozastav stahování a aktualizace her. Při podobné teplotě zopakuj Scan stejné složky se stejným nastavením.
2. Pokud se propad stěhuje mezi soubory, zkontroluj vytížení a teplotu. Při chybách čtení nebo kritickém varování SMART dej přednost záloze a diagnostice.
3. Pokud se opakovaně zpomalují stejné soubory, po záloze můžeš vyzkoušet obnovu malého výběru. Nový zápis může čtení zrychlit. O fyzickém umístění dat rozhoduje řadič.
4. Porovnej stejné soubory ihned a pak třeba za týden. Krátce po obnově může výsledek ovlivnit mezipaměť. Hodnoty 800 a 5 000 MB/s ve videu jsou smyšlené a neslouží jako předpověď výkonu.
