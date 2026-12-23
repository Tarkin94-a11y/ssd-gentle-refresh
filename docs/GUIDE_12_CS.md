# SSD Gentle Refresh 12.0 · Podrobný průvodce

[English](GUIDE_12_EN.md) · [Stažení](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v12.0) · [Co jsme otestovali](TESTS_12.md)

**První pokus věnuj jedné složce.** Zálohuj důležitá data, ukonči aplikace, které s nimi pracují, a spusť **Scan**. Ten měří čtení. Až **Refresh** zapisuje do vybraných dat. Před potvrzením zkontroluj cestu, metodu, frontu a limit zápisu. U her začni [kapitolou 10](#step-10). Po dokončení otevři výsledek a použij **Přeměřit obnovené**. Snímky ukazují rozhraní se simulovanými hodnotami.

**Aktualizace z 11.3.2.** V horní liště zvol **Aktualizace**, zkontroluj verzi a postupuj podle nabídky instalace. Při ručním stažení zkontroluj soubor podle [kapitoly 13](#step-13). Pokud spouštíš kopii pod novým názvem, zkontroluj také cíl zástupce. V titulku hledej 12.0. [Podrobný postup aktualizace](GUIDE_11_1_CS.md)

1. [Automatická kalibrace SSD v EZ](#step-1)
2. [Doporučený práh v Pro](#step-2)
3. [Porovnávací a rozdílová heatmapa](#step-3)
4. [Kontrolní Scan obnovených souborů](#step-4)
5. [Vyhodnocení účinnosti obnovy](#step-5)
6. [Detekce degradace v čase](#step-6)
7. [Optimalizace zápisů podle přínosu](#step-7)
8. [Adaptivní pauza při nízkém přínosu](#step-8)
9. [Selektivní bloková obnova](#step-9)
10. [Ochrana Steamu a herních launcherů](#step-10)
11. [V4 ve světlém motivu](#step-11)
12. [Zdrojový kód ve 41 částech](#step-12)
13. [Příprava digitálního podepisování a ověření staženého EXE](#step-13)

<a id="step-1"></a>

## 1. Automatická kalibrace SSD v EZ

1. V **SSD Lab → Nastavení** zapni **Historie a mapa** a **Kalibrace SSD**. Vyber disk a běžný Scan. Pro EZ použij blok 16 MiB. Nech měření doběhnout bez omezení rychlosti, opakování pomalých bloků a dalších přenosů.
2. Vyber reprezentativní data. Jeden velký archiv nestačí. Program potřebuje alespoň sedm platných souborů, každý nejméně 32 MiB a zároveň alespoň tři bloky. Při 16 MiB tedy potřebuješ soubory od 48 MiB. Ze vzorku nejvýše 512 velkých souborů má každý stejnou váhu.
3. Při **dalším** odpovídajícím Scanu EZ použije uložený práh. První běh dokončí s původním prahem. Změnu vyhodnocení uvidíš až po novém měření. Kalibraci můžeš vypnout stejným přepínačem.

**Kdy zůstane předvolba.** Profil platí nejvýše 30 dní pro identifikovatelný svazek na jednom zařízení, stejný blok a odpovídající připojení. Přepojení do jiného slotu, změna počtu linek nebo USB převodník bez spolehlivé identifikace mohou použití profilu znemožnit. Bez profilu jsou výchozí hodnoty pro Gen3/4/5 přibližně 1 500 / 2 500 / 3 500 MB/s podle šířky připojení, pro SATA a USB 250 MB/s a pro neznámý typ 1 500 MB/s.

**Proč se nový profil neuložil.** Quick Scan ani V4 Full kalibraci nenahradí. Překážkou jsou i chyby čtení, vysoké vytížení, varovný stav disku, zaznamenaná teplota od 60 °C nebo příliš rozdílné rychlosti. Kontroluje se medián absolutních odchylek do 25 % mediánu rychlosti a horní kvartil do 1,65násobku mediánu. Při poklesu mediánu o více než 30 % vůči platnému profilu se ponechá starší hodnota. Nedostupná teplota nebo vytížení snižují jistotu výsledku. Zopakuj Scan v klidu a po ochlazení.


<a id="step-2"></a>

## 2. Doporučený práh v Pro

![Doporučení pod předvolbami](v12/calibration-cs.png)

1. Přepni na **Pro**, vyber stejný svazek a blok jako při kalibraci. Pod rychlými profily najdi **Použít … MB/s**. Nápověda u doporučení uvádí počet vzorků, medián a orientační P90, tedy rychlost, které dosahuje přibližně horní desetina vzorků.
2. Porovnej nabídku s ručním prahem. Kliknutím ji přijmi nebo ponech vlastní nastavení. Před novým Scanem zkontroluj AVG, P5 a volbu **Jen průměr**. Ta při rozhodování vynechá pomalé úseky zachycené pouze přes P5.
3. AVG označuje průměrnou rychlost souboru. P5 je pátý percentil rychlostí bloků. Nízké P5 při vysokém AVG může ukazovat na krátké pomalé části archivu. Rychlý odhad **Auto** z několika souborů je samostatná funkce.

**Příklad výpočtu.** Z mediánu 8 750 MB/s vychází polovina, tedy AVG 4 375 MB/s. Automatické P5 činí 60 % AVG, tedy 2 625 MB/s. U SATA se AVG omezuje na 280 MB/s. Pro známé aktivní linky PCIe Gen1 až Gen6 je strop na linku postupně 100, 200, 400, 800, 1 600 a 3 200 MB/s. Gen4 ×4 tedy omezí tentýž návrh na 3 200 MB/s a P5 na 1 920 MB/s. Jde o prahy pro výběr, nikoli odhad maximální propustnosti.


<a id="step-3"></a>

## 3. Porovnávací a rozdílová heatmapa

![Stejné oblasti před obnovou, po ní a jejich rozdíl](v12/maps-cs.png)

1. V **Pro → Heatmapa** vyber dokončený **Refresh**. Zvol **Pomalá data** a zdroj **Ihned po obnově**. Po [kontrolním čtení](#step-4) přepni na **Po kontrolním čtení**.
2. Čti stejnou dlaždici ve všech třech mapách. Program přiřazuje data podle pozice uvnitř souboru k původnímu umístění i po přesunu. Mapa neukazuje fyzické buňky NAND. Šedá či prázdná oblast nemá dost porovnatelných měření. Neznamená nulovou chybovost ani volné místo.
3. Přepínej 512, 2 048 a 8 192 oblastí. Najeď na dlaždici, kliknutím zobraz soubory, přibliž oblast a otevři historii konkrétního souboru. Při jemnějším rozlišení ubývá dat na dlaždici.
4. **PNG** uloží trojici map. **HTML** přidá souhrn a až 200 položek účinnosti. Před sdílením zkontroluj cesty a názvy souborů.

**Jak číst barvy.** Podíl se počítá pouze ze změřených bajtů. Hranice pásem jsou 1, 5, 15, 40 a 75 %. Když z měřených 100 MiB bylo pomalých 40 MiB a po obnově 10 MiB, rozdíl je zelených +30 procentních bodů. Červená značí zhoršení. Při jiném pokrytí zkontroluj, zda se porovnávají stejné rozsahy.

**Další pohledy.** AVG počítá bajty dělené časem, P5 zobrazuje nejnižší souborové P5 v oblasti. Pro starší záznamy zkus **Minimum**. Rozsáhlá fragmentace nad 16 384 úseků může znemožnit mapování. Chybějící údaje nelze doplnit pouhou změnou rozlišení.


<a id="step-4"></a>

## 4. Kontrolní Scan obnovených souborů

1. V souhrnu po obnově zvol **Přeměřit obnovené**. Později lze otevřít původní Refresh v Heatmapě. Před potvrzením porovnej počet souborů a GiB s výsledkem obnovy.
2. Nech disk v klidu. Pro kontrolu delšího účinku můžeš měřit později, ideálně při podobné teplotě a zatížení. Spuštění aktualizace hry mezitím může znemožnit porovnání.
3. Kontrola ověří svazek, ID souboru po operaci, velikost, čas změny a SHA-256. Čte pouze způsobilé soubory. Cílová data znovu nepřepisuje. Poté přepni zdroj mapy na kontrolní čtení.

**Chybí tlačítko nebo část souborů.** Zkontroluj, že jde o Refresh se záznamy o úspěšné obnově a dostupným otiskem. Přesunutý, aktualizovaný či nahrazený soubor nemusí odpovídat původnímu záznamu. Při neshodě SHA-256 přeruš další zápisy, zkontroluj log a porovnej obsah se zálohou. Samotná neshoda neurčuje příčinu změny.


<a id="step-5"></a>

## 5. Vyhodnocení účinnosti obnovy

![Panel výsledků a opakované měření](v12/outcome-cs.png)

Nejprve zkontroluj chyby, počet ověření SHA-256 a u Move také ověření alokace. Shoda obsahu, přesun clusterů a zrychlení jsou tři různé výsledky. Pak porovnej údaj **Ihned po** s kontrolním čtením. Cache může první údaj vylepšit.

| Stav | Jak mu rozumět | Další krok |
|---|---|---|
| Splněno | Dosažen původní AVG a požadované P5, případně jen AVG | Další zápis obvykle nedává smysl |
| Zrychleno | Pod prahem, ale zisk přes 5 % | Zvaž časovou úsporu oproti dalším zápisům |
| Stále pomalé | Pod prahem, změna do ±5 % | Zkontroluj teplotu a zátěž |
| Zhoršení | Pod prahem a pokles přes 5 % | Zopakuj pouze čtení v klidu |
| Neověřeno | Chybí srovnání nebo selhala kontrola | Otevři log, nepočítej položku jako úspěch |

**Příklad.** Stejná skupina souborů potřebovala před obnovou 60 sekund a po ní 40 sekund. Propustnost vzrostla o 50 % (60 / 40 − 1), čas klesl o třetinu. Souhrn používá společná data a součet časů. Výsledek neříká, o kolik rychleji se spustí hra. U Full bez vstupního měření procento zrychlení chybí oprávněně.


<a id="step-6"></a>

## 6. Detekce degradace v čase

1. Ponech historii zapnutou. Proveď běžný Scan a později druhý na stejném svazku se stejnou velikostí bloku. Udrž podobnou teplotu a zátěž.
2. V Heatmapě vyber novější Scan a **Porovnat s dřívějším Scanem…**. Sleduj nejvýraznější poklesy. Kliknutím na soubor otevři jeho historii. Srovnání vyžaduje stejnou cestu, identitu, velikost a čas změny. Vytížená měření se vyřazují.
3. Trend používá nejrychlejší vhodné starší čtení v nedávné historii. Pokles alespoň 30 % je podnět k přeměření. Dvě hodnoty nejvýše na 70 % výchozí rychlosti s odstupem alespoň hodiny mohou potvrdit opakovaný pokles.

**Příklad.** Pokles ze 7 820 na 1 430 MB/s činí přibližně 81,7 %. Než dáš soubor znovu do fronty, prověř připojení a souběžné přenosy. Po aktualizaci hry může být archiv jiný, i když se jmenuje stejně. Dlouhodobé přehledy po 30, 90 a 180 dnech počítají provedené kontroly. Samotný počet nevypovídá o trvalém zrychlení.


<a id="step-7"></a>

## 7. Optimalizace zápisů podle přínosu

1. Po Scanu zkontroluj frontu. Odškrtni vše, co nechceš obnovovat. Návrh využije jen zaškrtnuté kandidáty. V **SSD Lab → Rozpočet** zadej například 50 GiB.
2. Vyzkoušej tři způsoby řazení. **Sekundy / GiB** upřednostní úsporu na jednotku zápisu. **Největší úspora času** dá přednost největšímu jednotlivému zisku. **Nejmenší zápis** začne nejlevnějšími položkami.
3. Klikni na **Spočítat návrh**. Porovnej součet, odhad sekund a počet vybraných souborů. Náhled ukazuje nejvýše 200 položek, potvrzení se týká celého návrhu. **Ponechat zaškrtnutý jen tento výběr** upraví frontu. Samotné potvrzení návrhu obnovu nespustí.
4. Vrať se k frontě a zkontroluj také provozní TBW limit. Ten platí samostatně při zápisu. Pro jiný návrh znovu zaškrtni všechny požadované kandidáty.

**Příklad.** Přečtení 12 000 MB při 180 MB/s zabere asi 66,7 s. Při cílovém AVG 1 000 MB/s by trvalo 12 s. Odhad úspory je tedy 54,7 s na jedno celé čtení. Dosažení cíle není jisté. Výběr postupuje podle pořadí a dostupného místa v rozpočtu, takže nemusí najít matematicky nejlepší kombinaci. Vytížená měření a soubory se špatným výsledkem předchozího přeměření mohou z návrhu vypadnout. Než je ručně vrátíš, otevři jejich historii.


<a id="step-8"></a>

## 8. Adaptivní pauza při nízkém přínosu

1. Před obnovou zapni **SSD Lab → Nastavení → Pauza při malém zrychlení**. Ve výchozím stavu je vypnutá. Pro vyhodnocení jsou potřeba dvojice měření před a po se shodou SHA-256.
2. Od třetí platné dvojice se sleduje medián posledních nejvýše deseti zisků. Například +3 %, +6 % a +40 % dávají medián +6 %. Pod 10 % se práce mezi soubory jednou za běh pozastaví.
3. Ověř teplotu, vytížení, zbývající objem zápisu a přínos. Pokračuj, pokud má další práce smysl, nebo běh zastav. Hotové zápisy zůstanou zachované.

**Proč se běh nezastavil nebo naopak skončil.** Bez tří platných dvojic se pauza nevyhodnotí. Samostatná volba **Zastavit při malém přínosu** sleduje deset ověřených výsledků pod hranicí mediánu +10 %. Pokud chceš rozhodovat sám, nech automatické zastavení vypnuté. Pauza sama nepřidává další soubory.


<a id="step-9"></a>

## 9. Selektivní bloková obnova

**Experimentální postup pro lokální NTFS.** Připrav ověřenou zálohu, zajisti volné místo a oprávnění správce. Začni malým výběrem na datovém svazku. Pro V4 Full tuto volbu nepoužívej.

1. Před novým Scanem v **SSD Lab → Nastavení** zapni **Selective Block Refresh · experimentální**. Volba vyžaduje NTFS Move, kontrolu SHA-256 a ověření přesunu clusterů. Nepoužívej starou frontu z jiného režimu.
2. Zvaž **Opakovat pomalé bloky** pro odfiltrování krátkých výkyvů. Opakování prodlužuje měření a tento Scan nepoužívej pro kalibraci.
3. Ve frontě porovnej velikost souboru s objemem potvrzených pomalých úseků. Při známé velikosti clusteru se úseky zaokrouhlí na celé clustery a překryvy se sloučí. Zkontroluj rozpočet a potvrď Refresh.
4. Zkontroluj počet přesunů, výsledek ověření alokace a SHA-256. Po dokončení soubor přeměř. Pokud není dostupný vhodný prostor nebo přesun selže, zkontroluj log před dalším pokusem.

**Příklad.** Archiv o velikosti 40 GiB může mít jen 800 MiB pomalých úseků. Přesun se může omezit přibližně na těchto 800 MiB plus zarovnání. Kontrola obsahu může přesto přečíst celý archiv. Logický objem přesunu neudává fyzické zápisy NAND, které řídí firmware.


<a id="step-10"></a>

## 10. Ochrana Steamu a herních launcherů

1. Dokonči stahování a aktualizace. Ukonči hru i klienta včetně ikony v oznamovací oblasti. V **Herním režimu** vyber složky her na jednom místním svazku. Pouhé zadání D: do běžného výběru tuto ochranu nezapne.
2. Pro velké balíky dat vyber **Jen herní archivy**. Podle obsahu zapni **Vynechat uložené pozice a konfigurace** a **Vynechat modifikace**. Volba **Kontrolovat hry a klienty i před Scanem** rozšíří kontrolu i na čtení. Před obnovou je kontrola v herním režimu povinná.
3. Spusť Scan, zkontroluj cesty a potvrď obnovu beze změny vybraných složek. Program vynechává známé manifesty, stahování, některé mezipaměti a uživatelská data. Sleduje vybrané procesy Steamu, Epic, EA, GOG, Xbox, Riot, Rockstar, Ubisoft a Battle.net i procesy ze složek her.
4. Během práce klienta nezapínej. Kontroly běžících procesů probíhají v intervalech přibližně pěti sekund a kontrola značek zhruba po sekundě, s další kontrolou před zápisem. U Steamu se sledují změny souborů `appmanifest_*.acf`, u dalších instalací například `.egstore` a `.build.info`.
5. Při konfliktu zkontroluj poslední dokončený soubor v logu. Nech klienta dokončit změny, ukonči jej a proveď nový Scan. Pozdě zjištěná změna může vyvolat varování. Hotové operace se automaticky nevracejí.

**Může Steam něco stáhnout?** Ano. Kontrola procesů nezamkne launcher. V1 může změnit identitu souboru. SHA-256 porovnává obsah před a po místní operaci, nikoli stav s aktuální verzí na serveru. Pokud klient vyžádá opravu, nejdřív zkontroluj historii stahování, verzi hry a log obnovy. Objem stažených dat sám neprokazuje poškození souboru.


<a id="step-11"></a>

## 11. V4 ve světlém motivu

![Dvě možnosti rozsahu obnovy V4](v12/v4-cs.png)

V horní liště přepni světlý motiv a v **Pro → V4 → Rozsah obnovy V4** zkontroluj text a vybraný přepínač. Oprava kontrastu nemění pravidla zápisu.

- **Selektivní** vybere pomalé způsobilé soubory podle měření. To je jiná volba než přesun částí jednoho souboru z kapitoly 9.
- **Kompletní** zahrne všechny způsobilé soubory ve zvoleném rozsahu. Pokud chceš znát výchozí rychlost, zvol **Měřit rychlost i při Full Refresh** před Scanem. Bez ní chybí základ pro výpočet zrychlení.

Před obnovou živého systémového svazku zajisti nezávislou zálohu, zkontroluj SMART, oprávnění správce, ochrany Windows a limit. Dokonči Scan, porovnej vybrané a vynechané položky a až pak potvrď. V4 respektuje výluky, historii, dostupná práva a limity. Ani kompletní režim nepřepisuje všechny sektory disku. Bod obnovení nenahradí zálohu souborů. [Postup V4 Full](GUIDE_11_2_CS.md) · [Kontroly Windows](GUIDE_11_3_CS.md)


<a id="step-12"></a>

## 12. Zdrojový kód ve 41 částech

**Pro uživatele** zůstává jediný přenosný soubor EXE pro Windows 10/11 x64 s WebView2. Složku `app` ani Python ke spuštění vydaného EXE nepotřebuješ.

**Pro vývojáře.** Stáhni zdrojový kód tagu v12.0. Ve Windows s Pythonem 3.13 x64 vytvoř čisté virtuální prostředí. Z kořene projektu spusť v aktivovaném prostředí následující příkazy.

```powershell
python -m pip install -r requirements.txt
python tools/assemble.py --check
python tools/regression.py
python -X utf8 tests/test_ui_100.py
```

Úpravy prováděj v `app/`. Jednotky se skládají v určeném pořadí do společného skriptu `src/ssd_gentle_refresh_v12.0_webview.py`. Po změně spusť `python tools/assemble.py` a znovu kontroly. Při neshodě ověř rozdíl před přepsáním ručních změn. Pro EXE spusť `.\build.bat`. [Příprava prostředí a testy NTFS](BUILD_12.md) · [Co pokrývají testy](TESTS_12.md)


<a id="step-13"></a>

## 13. Příprava digitálního podepisování a ověření staženého EXE

**Verze 12.0 není podepsaná Authenticode.** Metadata verze uvidíš ve vlastnostech souboru na kartě Podrobnosti. Ta nedokládají identitu vydavatele. Připravená kontrola podpisu a certifikátu se uplatní až po zavedení podepisování.

1. Z [oficiálního vydání](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v12.0) stáhni EXE a odpovídající `.exe.sha256`. Otevři PowerShell v jejich složce.
2. Spusť následující kontrolu. Výsledek `True` znamená shodu staženého obsahu s přiloženým otiskem.

```powershell
$expected = ((Get-Content .\SSDGentleRefresh_v12.0.exe.sha256 -Raw).Trim() -split '\s+')[0]
(Get-FileHash .\SSDGentleRefresh_v12.0.exe -Algorithm SHA256).Hash -eq $expected
```

3. Při `False`, chybě čtení nebo zásahu Inteligentního řízení aplikací soubor nespouštěj. Ochrany Windows ponech zapnuté. Ověř zdroj a nahlas verzi, otisk a přesné hlášení bez soukromých cest. Shoda SHA-256 nedokládá bezpečnost programu.

`SBOM.cdx.json` uvádí komponenty a soubory sestavení. `THIRD_PARTY_NOTICES.zip` obsahuje licenční podklady. [Zásady podpisu](../CODE_SIGNING.md) · [Licence](THIRD_PARTY.md) · [Soukromí](../PRIVACY.md) · [Odinstalování](UNINSTALL.md)
