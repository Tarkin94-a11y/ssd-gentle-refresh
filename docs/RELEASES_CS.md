# Poznámky k vydáním

[Česká dokumentace](../README_CS.md) · [Všechna vydání](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases)

## v15.0.3 · Komunita a opravy ověřování

[Obrázkový návod](GUIDE_15_CS.md) · [Testy](TESTS_15_0_3.md) · [Historie vydání](../CHANGELOG.md)

- Bublina v liště otevře nabídku diskusí, ankety a hlášení chyb. Průvodce i Pro připraví po měření nebo obnově souhrn ke zkopírování. Nic se neodesílá automaticky.
- Pokud chybí všechny použitelné cesty procesů, ochrana her obnovu nepovolí.
- Shoda SHA-256 uzavře odloženou kontrolu i u pomalého souboru. Soubor může dál splňovat podmínky pro obnovu. Nesoulad z plánované kontroly má přednost před úspěšnou mapou.
- Ošetřili jsme neúplná data alokace, přetečení procentního přínosu a poškozené záznamy měření v historii.

## v14.0 · Stabilní vydání

Povyšuje modulární řadu v14.0 (etapy 1–8 a ochrany systémového svazku z v13.2.6) na stabilní verzi včetně závěrečných oprav z auditu:

- **Worker a hlášení výsledků:** inicializace velikostí souborů před přeměřením vybraných rozsahů, vyřazení hotových položek z fronty ještě před zápisem do DB/JSONL/grafu/CSV/logu, korektní uzavření záznamu `MOVING` při zrušení před zahájením I/O, zachování ochrany TBW limitu u alokací i navázaných přesunů a nezávislé uvolnění zdrojů při ukončení úlohy.
- **Ochrana cest a NTFS:** kontrola všech pevných odkazů přes `FindFirstFileNameW`/`FindNextFileNameW` proti chráněným cestám, odmítnutí chybějícího GUID svazku, oříznutí `real_root` u připojených systémových svazků a zachování limitu 8 souvislých clusterů při opakovaném zmenšení požadavku z 256+ clusterů.
- **Oznamovací oblast, plánovač a diagnostika:** neblokující pauza/pokračování z ikony u hodin při obsazeném zámku, kontrola `_closing`/`_stop_event`, bezpečný návrat při selhání skrytí okna, úklid ikony při ukončení aplikace, SQL filtrování vadných řádků `due.data`, ošetření `OSError` v `lab_find`, normalizace holých písmen jednotek (`C:`) v `probe_drive_threshold` a vynucená tepelná pojistka pro selektivní režim.
- **Nepodepsané sestavení:** Authenticode certifikát zatím není nastaven (`SIGNERS12 = frozenset()`), instalace aktualizací z aplikace zůstává vypnutá. [Výsledky testů](TESTS_14_0.md).

## v14.0 Preview · Etapa 2 · Rozdělení rozhraní (místní sestavení)

Rozložení, styly, funkce, překlady a nápověda mají samostatné zdrojové soubory. Přenosné EXE nadále obsahuje celé rozhraní. Sestavení kontroluje překlady, zástupné značky a pořadí načítání slovníků. [Návod pro vývoj](UI_14_CS.md)

## v14.0 Preview · Oznamovací oblast Windows (místní sestavení)

Šipka vedle přepínače motivu skryje okno i během úlohy. [Nabídka u hodin](TRAY_14_CS.md) ukazuje průběh, umožní pozastavit Scan nebo Refresh a po skončení aplikaci ukončit. Běžná minimalizace a zavření okna fungují jako dřív.

## v13.2.6 · Ochrana systémového svazku (místní sestavení)

- **V1** nadále obnovuje běžná data i na systémovém svazku. Vynechá Windows, Program Files včetně her v této složce, ProgramData, AppData v uživatelských profilech, WindowsApps, Config.Msi, PerfLogs a MSOCache. Před obnovou lze přepnout na V4. Tím se zruší aktuální požadavek na zápis. Spusť nový Scan V4, zkontroluj frontu a teprve poté potvrď obnovu.
- **V2** zpracuje uvedené složky a pevné odkazy pouze přes NTFS Move. Bez oprávnění správce je nepřepíše. Zámky jiných procesů neobchází.
- **Recovery** je na systémovém svazku vyhrazena pro V4. Boot, EFI a vybrané zaváděcí soubory vynechají všechny metody včetně V4 Full.
- Na systémovém svazku se předvolí všech sedm skupin výluk. Registry a Windows Update nelze vypnout. U ostatních skupin lze upravit výběr v Pro. Aplikace ověřuje i skutečnou cestu otevřeného souboru a identifikátor svazku, včetně obnovy z fronty. Při výměně souboru kontrolu opakuje před každým pokusem.
- Volba **Preferovat souvislé přesuny** odloží nový přesun, pokud první požadavek na alespoň 256 clusterů získá méně než osm souvislých clusterů. Uvolni místo a zkus obnovu znovu. Rozpracované přesuny tato kontrola nepřeruší. Fragmentace může i nadále vzrůst.

[Rozsah testů](TESTS_13_2_6.md)

## v13.2.5 · Kontrola časů v historii měření

Při vyhodnocení dlouhodobého přínosu obnovy aplikace přeskočí záznamy, u kterých výpočet časového odstupu přeteče. Započítá je mezi neplatné a zachová výsledky ostatních měření. Původní záznamy v databázi zůstanou beze změny.

Oprava se týká extrémních hodnot v poškozených nebo uměle vytvořených datech. Běžné časové údaje, Scan ani metody V1–V4 se nemění. Vlastnosti EXE ve Windows nyní uvádějí verzi 13.2.5.

## v13.2.4 · Kontrola historie a aliasů svazků

**Audit verze 13.2.3** · Čtyři nálezy jsou opravené. Podepisování přes Authenticode zůstává otevřené. Oba nálezy P2 se podařilo reprodukovat ve verzi 13.2.3 a ověřit na stejných vstupech ve verzi 13.2.4.

### P2 · Správnost statistik a kontrola před zápisem

1. **Neplatné hodnoty v historii.** Jediný vadný záznam mohl do statistik metod zanést `NaN` nebo do výsledků opakovaných měření nekonečno. Načítání historie nyní odmítá `NaN`, `Infinity`, `-Infinity` i přetékající exponenty typu `1e999`, a to i ve vnořených datech. Přehledy metod kontrolují také číselné sloupce SQLite. Každý vadný řádek se započítá jednou a v databázi zůstane beze změny. Při zopakování původního testu se počet zachycených vadných řádků zvýšil z 0 na 2. Samostatný test ověřil, že platná měření v přehledu zůstávají.
2. **Chybějící soubor na jednotce SUBST.** Prázdná hodnota `final_path` mohla vyřadit neuzavřený záznam JSONL z kontroly, i když alias odkazoval na cílový svazek. Program nyní porovná GUID svazku a podle potřeby ověří kořen jednotky. Záznam ze stejného svazku zůstane ke kontrole před APPLY. Testy pokryly chybějící cestu, selhání dotazu a existující přípojný bod jiného svazku. Mapování SUBST bylo simulované.

### P3 · Rozhraní, diagnostika a podepisování

3. **Archivace historie.** Tlačítko historie, nadpis dialogu, potvrzovací tlačítko i chybová zpráva v češtině a angličtině nyní popisují archivaci. Soubor JSONL se přesune do zálohy ve stejné složce. Historie SQLite se nemění. Test WebView2 ověřuje popisky v obou jazycích.
4. **Authenticode — otevřeno.** EXE zůstává nepodepsané. Instalace aktualizací z aplikace je nadále zablokovaná. Stažení a kontrola SHA-256 zůstávají dostupné. K aktivaci instalace je potřeba podepsané sestavení a schválený otisk SHA-256 certifikátu vydavatele ve formátu DER.
5. **Chybová hlášení PowerShellu.** Při neúspěchu příkazu se běžný a chybový výstup oddělí novým řádkem. Každý proud se dekóduje zvlášť, takže lze současně přečíst text v UTF-8 i českou chybu v OEM 852. Testy pokrývají také UTF-16 a UTF-8 se značkou pořadí bajtů.

### Ověření

**Prošlo 581 regresních testů a 454 kontrol WebView2**, včetně sedmi nových regresních testů a dvou nových jazykových kontrol. EXE se spustilo v diagnostickém režimu a zachovalo záznam ve zkušební databázi z verze 13.2.3. Obnova skutečného disku ani TRIM neproběhly.

[Regresní testy](../tests/test_hotfix1324.py) · [Kontroly rozhraní](../tests/test_ui_100.js) · [Výsledky a kontrolní součty](TESTS_13_2_4.md) · [Pravidla podepisování](../CODE_SIGNING.md) · [Anglický changelog](../CHANGELOG.md)

## v13.2.3 · Fronta APPLY a historie

- Při porovnávání cest se sjednotí velikost písmen, oddělovače i prefix Windows pro dlouhé cesty. Staré záznamy bez identifikátoru svazku na jiném písmenu jednotky se vypíší do logu. Pokud Windows potvrdí, že jde o alias stejného svazku, záznam se dál kontroluje.
- Běžné čekající ověření u odškrtnuté položky zůstane ve frontě a objeví se v logu. Neshoda SHA-256 nebo chyba mapování NTFS zastaví APPLY i u nevybrané položky na stejném svazku. Zkontroluj uvedenou cestu a žurnál.
- Po chybě zápisu se obnoví předchozí výběr, počet položek i verze fronty. Záporná velikost nebo čas změny znamenají neplatnou frontu.
- Statistiky vynechají poškozené záznamy a ohlásí jejich počet. Ověřování používá platné záznamy. Vadný plán se nespustí. Nečitelný žurnál při zápisu dál zastaví úlohu.
- Profily odmítnou neplatné číselné hodnoty a ohlásí chybu ukládání. Limit je 100 profilů. Potvrzené vymazání historie přesune soubor JSONL do zálohy ve stejné složce. Databáze SQLite zůstává zachovaná.
- Opravy zahrnují i Unicode v názvech kopií, kontrolu GUID při obnově, číslování disků ATA, filtrování SUBST, měření času pauzy, zámek kalibrace a české popisky.

EXE není digitálně podepsané. Chybí důvěryhodný otisk certifikátu vydavatele. Verze 13.2.3 proto blokuje instalaci aktualizací z aplikace včetně instalace při ukončení. Stažení a porovnání SHA-256 zůstává dostupné. Samotný kontrolní součet nepotvrzuje totožnost vydavatele.

## v13.2.2 · Ověřování dat a bezpečné spuštění úloh

- Panel účinnosti zobrazuje neshodu SHA-256. Opakované ověřování stejného incidentu nepřidává další stejný řádek. Původní záznamy zůstávají zachované.
- Při prázdném sériovém čísle se neztratí příznak nejistého opotřebení ATA. Pokud chybí spolehlivý odhad životnosti, zápis se zablokuje.
- Starý nevyřešený záznam JSONL mimo frontu zastaví APPLY. Zkontroluj uvedený soubor a žurnál. Před obnovou důležitá data zálohuj.
- TRIM před spuštěním znovu ověřuje svazek a fyzické disky. Pokud zvolíš kontrolu WinRE a výsledek nelze potvrdit, před zápisem se úloha zastaví.
- Obnova kontroluje volné místo i identitu adresáře. U dlouhých názvů se zkrátí pouze název nové kopie. Původní soubor zůstane beze změny.
- Průvodce rozlišuje varování při nízké životnosti a kritický stav. Při chybějící teplotě nedoporučí práh ze vzorku.
- Další opravy zahrnují průběh skenu, světlý motiv, ukládání profilů, souběh úloh, chybové stavy SQLite, úklid aktualizací a soupis knihoven.

EXE není digitálně podepsané. Ověření vydavatele přes Authenticode zůstává vypnuté. SHA-256 slouží ke kontrole shody souboru.

## v13.2.1 · Bezpečnější Scan V4 a obnova ze žurnálu

[Návod](GUIDE_13_2_1_CS.md) · [Ověření](TESTS_13_2_1.md)

- **V4 a V4 Full.** Pokud se soubor při měření změní nebo zůstane zamčený i po opakování, chráněný Scan nepředá neúplnou frontu a neuvolní blokaci SMART. Úspěšné opakování je přípustné. Starý záznam s chybějící či neplatnou teplotou už sám o sobě neodblokuje zápis. Incidenty integrity zůstávají oddělené.
- **Souběh.** Kalibrace blokuje spuštění plánované úlohy, kontrolního měření, záchrany kopie a mazání historie. Průvodce před kontrolou a SSD Lab při práci s kopií rezervují fyzický disk a znovu ověří svazek.
- **SSD Lab.** Zdroj se čte ze zamčeného popisovače. Ověřená kopie vyžaduje souhlas velikosti a SHA-256 se záznamem. Při neúplných údajích je zvlášť potvrzovaný export fragmentu. V režimu Jen diagnostika jsou oba zápisy vypnuté. Nejasný výsledek nahrazení či přesunu zůstává v žurnálu k prověření.
- **V1–V4.** Při zápisu se kontroluje teplota také během dlouhých čtení SHA. Opakované ověření po NTFS Move kontroluje identitu a ukládá obě neshody. V1 opakuje i některá odmítnutí přístupu při záchraně a hlásí neověřenou zálohu. Historie odlišuje svazky. Kontrolní čtení zohledňuje i malé soubory čekající na ověření.
- **Windows a aktualizace.** Po zavření dialogu bodu obnovení lze znovu uložit profil a potvrzovat operace. Odmítnuté ukončení ruší čekající instalaci. Úpravy zahrnují prostředí PowerShellu, časový limit ukončení podprocesů, kontroly umístění EXE a úklid pomocných souborů.
- **Historie a rozhraní.** Opravy obnovují indexy a režim WAL, ošetřují poškozené záznamy, odlišují neshodu SHA od neznámého výsledku a upravují graf, součty, dialogy světlého motivu, lokalizaci a ovládání klávesnicí.
- **Zařízení a hry.** Přísnější kontroly odpovědí NVMe, identifikace média pro mezipaměť, výpis zamčených vyměnitelných disků, čtení rozsahů svazku, kontrola složek launcherů a ochrana před uspáním při rozšířeném čtení.

Prošlo 548 regresních testů a 450 kontrol WebView2. Přechod z 13.2 na 13.2.1 proběhl na izolovaných kopiích. Scan přečetl 12 dočasných souborů o celkové velikosti 576 MiB bez chyb a bez změny jejich SHA-256. Zámky, změny souborů a poruchy V4 byly simulované. Živý systémový disk nebyl obnoven.

EXE není digitálně podepsané. Aktualizátor kontroluje SHA-256 staženého souboru. Ověřování vydavatele přes Authenticode zatím není aktivní. Ochrany Windows ponech zapnuté.

## v13.2 · Průvodce s nastavitelným limitem zápisu

[Obrázkový návod](GUIDE_13_2_CS.md) · [Ověření sestavy](TESTS_13_2.md)

### Jedna fronta pro všechny pomalé soubory

Průvodce zahrne všechny pomalé soubory z fronty Scanu včetně nepotvrzených propadů. Před potvrzením zkontroluj celkový objem. Bezpečnostní kontroly a výluky zůstávají v platnosti.

Nastav limit zápisu 1–120 GiB (výchozí hodnota 120). Pokud odhad limit překročí, průvodce zablokuje celou frontu. Můžeš zvýšit limit v tomto rozsahu, změřit menší složku nebo soubory ručně vybrat v Pro.

![Nálezy na ukázkových datech](v13_2/advice13.png)

Tlačítko se stromkem zapíná i vypíná vánoční vzhled, blikající světýlka a ohňostroj v Průvodci i v Pro. Světýlka a ohňostroj jsou vedle sebe na pozadí za tlačítky. Výška lišty se při přepnutí nemění. Při omezení pohybu zůstává jen statická výzdoba.

### Další novinky

- Poslední Scan načte souhrn i po restartu. Můžeš exportovat report nebo obnovit výběr cíle včetně herních složek. Před zápisem průvodce vyžaduje nový Scan.
- Kalibraci si můžeš vyzkoušet před měřením. Při teplotě od 60 °C lze až pět minut čekat na ochlazení, přeměřit, zrušit nebo pokračovat s původním prahem. Pojistka při operaci zůstává na 70 °C.
- Průběh ukazuje teplotu, maximum, přečtené bajty, důvody vynechání a při dostatku dat odhad zbývajícího času.
- Před potvrzením můžeš zopakovat kontroly svazku, SMART, teploty, volného místa, blokací a podle režimu také NTFS, oprávnění správce a herních launcherů.
- Výsledek porovnává spárovaná ověřená měření. Na jedné stránce najdeš také heatmapy, kontrolní čtení a export HTML.

### Opravené chyby

- Po změně cíle už průvodce neukazuje výsledky předchozí složky pod novou cestou. Původní verze zápis v tomto stavu správně blokovala.
- Dosažení teplotního limitu kalibrace už nesdílí stejné hlášení s alarmem SMART.
- Odhad zápisu zahrnuje celou frontu. Náhled prvních 100 souborů výběr neomezuje.
- Po obnově už nevyskakuje duplicitní dialog. Upozornění launcheru, výsledky kontrol Windows a podrobnosti metody zůstávají na obrazovce Výsledek.

Prošlo 535 regresních testů a 443 kontrol WebView2. Na izolovaných kopiích prošla aktualizace z 13.1. EXE nemá digitální podpis Authenticode.

## v13.1 · Kalibrace před Scanem a benchmark fyzického disku

[Obrázkový návod](GUIDE_13_1_CS.md) · [Podrobný seznam oprav a testů](FIXES_13_1_CS.md)

- Průvodce před běžným Scanem změří vzorek souborů a nastaví prahy AVG a P5. Při neprůkazném měření zachová předchozí kalibraci nebo profil. V Pro můžeš návrh nejdřív zkontrolovat.
- Benchmark čte vzorek nebo celý fyzický disk včetně dalších oddílů. Umí porovnat dva průběhy a exportovat graf do PNG. Vyžaduje správce a nevytváří frontu obnovy.
- Silvestrovský ohňostroj a vánoční světla lze přepínat samostatně.

### 31 oprav a ochranných opatření ze tří kol auditu

#### Metody obnovy a výběr souborů

- **V1 a V2** ověřují identitu souboru od měření až po výměnu. Pokud se na stejné cestě objeví jiný soubor, původní výběr se na něj nepřenese.
- **V1** opakuje pokus při dočasném zamčení obnovované kopie. Pokud nelze ověřit obsah, typ, čas nebo počet odkazů zálohy, ponechá ji na disku.
- **V2** rozhoduje o přechodu na NTFS Move podle druhu chyby. Znění chybové zprávy Windows už rozhodnutí neovlivní.
- **NTFS Move** při chybě mapování clusterů zastaví běh a zruší uloženou pozici pro pokračování. Samotná shoda SHA-256 chybu mapování neuzavře.
- **V4** při nevyřešeném odepření přístupu nebo zamčení souboru zachová blokaci a nezpřístupní novou frontu. Týká se chyb Windows 5, 32 a 33.
- **Opakované měření** zachová původní režim přístupu. Selhání druhého čtení při chráněném Scanu se už nepovažuje za potvrzený krátkodobý výkyv rychlosti.
- **Uložená fronta** odmítne poškozený seznam vyřazených položek bez opětovného zaškrtnutí všech souborů. AVG se porovnává s prahem dané položky.

#### Kontrola integrity a návrat k záloze

- **Odložené ověření** ve V1–V4 kontroluje svazek, cestu, rozsah výběru, identitu souboru, cloud a výluky. Starší záznamy bez průkazné identity odloží.
- **Přepnutí na V1** ani volba Ignorovat historii už nepřeskočí čekající kontrolu po přesunu. Při shodě se soubor zbytečně nepřepíše, při neshodě se běh zastaví.
- **SHA-256** zaznamená první neshodu ještě před opakovaným čtením. Zastavení, ztráta přístupu ani neúplné druhé čtení tento nález nesmažou.
- **Historie incidentů** uchová více dotčených souborů na jednom disku. Úspěšné měření rychlosti nesmaže blokaci integrity. SSD Lab → Obnova zobrazí disk, důvod, čas a dostupnou cestu.
- **Ruční obnova** kontroluje svazek, nadřazené složky, odkazy i obsah obou kopií. Nepřepíše soubor, který se během obnovy objevil v cíli.
- **TRIM** respektuje aktivní bezpečnostní blokace při ručním spuštění i po dokončení obnovy.

#### Identita disku, SMART a teplota

- **Zámky disků** zastaví operaci, pokud nelze určit nebo zamknout některé potřebné zařízení. Již získané zámky ostatních zařízení se uvolní.
- **Před zápisem** aplikace po získání zámku znovu porovná GUID svazku a fyzické zařízení. Neznámý souborový systém už nepovažuje za NTFS.
- **Připojené svazky** si zachovají cestu s GUID. U nejednoznačného přípojného bodu se diagnostika může zastavit, aby neukázala teplotu hostitelského disku. Opraveno rozpoznání zamčených svazků BitLocker.
- **Vyměnitelné jednotky** už při doplňování údajů ATA nevyžadují otevření pro zápis. U pevných disků se známou teplotou je mezi opakovanými pokusy o doplnění údajů prodleva 120 sekund.
- **SMART** považuje 0 °C za neověřenou teplotu. Samotný nulový počet chyb nedokládá zdraví disku. Nejednoznačná nula atributu ATA 231 bez dalšího ukazatele životnosti blokuje obnovu.
- **Quick Scan a Scan všech souborů** upozorní na nedostupnou teplotu. Čtení může pokračovat, ale bez údaje ze senzoru nelze vyhodnotit teplotní limit.
- **Teplotní nastavení** ve Scanu všech souborů přijímá desetinnou čárku. V4 zobrazuje pevný limit 70 °C. Po návratu k V1–V3 se obnoví předchozí vlastní hodnota.

#### Kontroly Windows a aktualizace

- **Zrušení kontroly** zůstává dostupné i po změně cíle. Funguje také pro krátké příkazy, WinRE a práci s bodem obnovení. Čekání na ukončení pomocných procesů má časový limit.
- **Nabídka bodu obnovení** zůstane otevřená až do rozhodnutí uživatele. Další potvrzovací dialog ji už nepřepíše.
- **Úložiště aktualizací** odmítne síťové cesty, přesměrované soubory a další pevné odkazy. Při neúspěšné přípravě se uklidí dočasné soubory.
- **Spuštění aktualizace** používá oddělenou skrytou kontrolu startu. Po vypršení limitu se může obnovit záloha bez násilného ukončení otevřené aplikace. Při dočasném zámku se výměna po omezenou dobu opakuje.
- **Ukončení aplikace** po zrušení nezanechá program ve stavu zavírání. Neúspěšné naplánování aktualizace uvolní rezervaci.

#### Měření, nastavení a reporty

- **Spuštění úlohy** při chybě ukládání nastavení, přípravy grafu nebo startu vlákna uvolní zámek. Pokus lze zopakovat bez restartu aplikace.
- **Quick Scan** kontroluje typy vstupů a ověřuje složky mimo hlavní zámek. Při pokračování diagnostiky odmítne zápornou pozici.
- **Scan všech souborů** po dokončení vyplní ukazatel průběhu. Hodnota 100 % znamená dokončený průchod. Skutečný rozsah čtení ukazuje počet přečtených bajtů a vynechaných položek.
- **Profily Pro** zachovají ruční práh i minimální velikost souboru při spuštění do průvodce. Reset po úspěšném uložení odstraní ruční nastavení i plán.
- **Světlý motiv** má čitelnější ovládání V4 a potvrzovací dialogy. SSD Lab používá vlastní potvrzovací okna. Opraven anglický podtitulek a stará čísla verzí v nápovědě a HTML reportech.
- **Historie a exporty** při čtení zbytečně neopakují inicializaci databáze a hlásí neplatné požadavky. Porovnání CSV má limit 64 MiB a 250 000 řádků. Grafy odmítnou neplatné číselné hodnoty.

**Ověření.** Prošlo 528 regresních testů a 443 kontrol rozhraní. Na dočasném svazku NTFS jsme vyzkoušeli V1–V4, u V4 se simulovanými údaji SMART. Aktualizace a návrat k záloze prošly na izolovaných kopiích. Obnovu běžícího systémového svazku jsme neprováděli.

EXE je bez digitálního podpisu. Před obnovou si zazálohuj důležitá data. Ochrany Windows ponech zapnuté.

## v13.0.1 · Vánoční světýlka

Na vánočním řetězu se každých 0,8 sekundy střídají liché a sudé žárovky. Výzdobu přepneš stromkem v záhlaví. Pokud prohlížeč hlásí omezení pohybu, světýlka svítí trvale. Měření, prahy a metody obnovy zůstávají stejné.

## [v13.0 · Průvodce obnovou v pěti krocích](GUIDE_13_CS.md)

Průvodce nahrazuje EZ. Po Scanu porovnej doporučené soubory se všemi pomalými, zkontroluj odhad zápisu a potvrď zálohu. Pro zůstává k dispozici. Stromkem v záhlaví přepneš vánoční motiv.

[![Průvodce obnovou v pěti krocích](v13/start13.png)](GUIDE_13_CS.md)

[Výsledky testů](TESTS_13.md)

## v12.0 · Od Scanu k ověřenému výsledku

- **Kalibrace disku.** Volitelné učení z dokončených Scanů, kontrola bloku, aktivního připojení, rozptylu, teploty, vytížení a platnosti. EZ převezme vhodný profil, Pro zobrazí doporučení.
- **Heatmapa.** Podíl pomalých bajtů, AVG, P5 a původní Minimum. Trojice před, po a rozdíl zůstává srovnatelná i po přesunu. Výsledek lze přepnout na pozdější přeměření a uložit do PNG.
- **Účinnost obnovy.** Kontrolní čtení ověří identitu, čas, velikost a SHA-256. Panel odděluje výsledek operace, přenosovou rychlost a potvrzený přínos. Trend porovnává vhodná měření téhož souboru.
- **Rozpočet a hry.** Plánování zohledňuje překryv clusterů a předchozí neúspěšné zrychlení. Volitelná pauza vyhodnocuje poslední výsledky. Herní režim kontroluje procesy, manifesty a výluky. Výběr rozsahu V4 je čitelný i ve světlém režimu.
- **Sestavení.** Rozdělené zdroje, přenosné EXE, metadata, SBOM, podklady pro podepisování a regrese v CI. Podpis není aktivní.

[Obrázkový návod](GUIDE_12_CS.md) · [Rozsah testů](TESTS_12.md)

## v11.3.2 · Spolehlivější fronta a tepelná ochrana Scanu

**Před obnovou zkontroluj výběr souborů.** Pokud po Scanu změníš volbu **Systémové složky** nebo **Min. velikost**, vrať původní hodnoty nebo spusť nový Scan. Aplikace při neshodě zastaví spuštění před zápisem. Platí to i při změně metody, která přenastaví tyto volby. Například po zvýšení minima ze 4 na 2 048 MiB se soubor o velikosti 1 GiB ze staré fronty neobnoví.

- **Výběr souborů.** Změny se ukládají v pořadí kliknutí. Aplikace odmítne opožděné úpravy, odstranění položek i vymazání starší verze fronty. Pokud se zobrazí zpráva o ukládání, po dokončení znovu klikni na spuštění.
- **Systémové složky.** Upřesnili jsme nápovědu. Program Files se prochází i při vypnuté volbě, aby zůstaly dostupné herní knihovny.
- **Tepelná pojistka.** Při zapnuté pojistce a dostupném senzoru měří běžný Scan teplotu před čtením i v jeho průběhu. Při limitu 70 °C se pozastaví a pokračuje při 60 °C nebo méně. Tlačítko Stop funguje i při chlazení. Po 15 minutách bez ochlazení nebo při ztrátě senzoru během chlazení běh skončí. V souhrnu najdeš nejvyšší naměřenou teplotu, pokud ji disk poskytl. Samostatné testy SSD Lab a Scan všech souborů si ponechávají vlastní pravidla.
- **V4 a SMART.** Závěrečný alarm nebo neúplná telemetrie se promítnou do výsledku a historie. Nová fronta se neoznačí jako připravená. Zkontroluj protokol a stav disku a zopakuj Scan. Samotný chybějící údaj nezpůsobí trvalou blokaci kvůli závadě hardwaru.
- **V1 a Auto-TRIM.** Po obnově s evidovanými chybami souborů se automatický TRIM nespustí. Nejdříve projdi výstup operací.
- **V4 Full.** Prázdný nebo nulový práh rychlosti v neaktivním poli již neblokuje analýzu. Minimum, výluky, historie a limit zápisů dále platí. Kompletní analýzu spusť ručně. Pro plánování zvol selektivní rozsah. Chybný plán Full nelze uložit a po neúspěšném startu se termín neposune.

**Ověření ve Windows** — prošlo 450 testů Pythonu a 428 kontrol rozhraní WebView. Sestavené EXE prošlo testem spuštění v dočasné složce. Testy fronty, teploty, závěrečného SMART a chybových stavů využívaly simulované operace disku. Obnova živého systému neproběhla. Před zápisem měj nezávislou zálohu.

## v11.3.1 · Oprava rozhraní aktualizací

Starší verze dokázala najít aktualizaci, ale dlouhé poznámky k vydání odsunuly tlačítka **Aktualizovat nyní** a **Pouze stáhnout a ověřit** mimo viditelnou část okna. Při posouvání textu se navíc pohybovaly jen poznámky.

- V **SSD Lab → Aktualizace** se výsledek zobrazí nahoře. Při nové kontrole se panel vrátí na začátek.
- Dostupná tlačítka jsou nad poznámkami. Podrobnosti rozbalíš kliknutím na **Novinky ve verzi**.
- Stálá kopie zachovává volby restartu a zálohy. Přenosná kopie umožňuje stažení a ověření souboru. V režimu Jen diagnostika je stahování dál vypnuté. Ověření SHA-256, instalace a metody obnovy SSD zůstaly beze změny.

**Jak přejít ze starší verze** · Posuň dolů krajní pravý posuvník celého okna SSD Lab mimo text poznámek. Pro aktualizaci na místě spusť stálou kopii jako běžný uživatel ze složky s právem zápisu a zvol **Aktualizovat nyní**. Případně [stáhni v11.3.1 a kontrolní součet SHA-256 ručně](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v11.3.1).

![Tlačítka nad sbalenými poznámkami](../assets/screenshots/v11.3.1/cs/updates.png)

*Na snímku je rozhraní v11.3.1 se simulovanou nabídkou v11.4.*

Prošlo 435 automatických testů a 424 kontrol WebView2. Viditelnost tlačítek jsme ověřili při velikostech 1140 × 820, 1020 × 640 a 800 × 600 v češtině i angličtině. Ověřili jsme také přenosnou kopii a režim Jen diagnostika.

## v11.3

Windows 10 a 11 x64. Snímky ukazují modelový systémový svazek C: a simulované údaje.

**Aktualizace z v11.1 nebo v11.2** · Jako běžný uživatel otevři Aktualizace → Aktualizovat nyní. Při ruční instalaci stáhni [EXE a odpovídající SHA-256](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v11.3). EXE nemá podpis Authenticode. Před spuštěním porovnej výstup příkazu `Get-FileHash SSDGentleRefresh_v11.3.exe -Algorithm SHA256` se souborem .sha256.

### Co se změnilo

Aplikace se ptá na kontrolu Windows, pokud zvolená složka leží na svazku s běžící instalací Windows. U SSD také rozlišuje odhad opotřebení od hlášené chyby média. Pokud má disk 60 % odhadované životnosti a žádnou další závadu, scan pokračuje s upozorněním.

### 1. Jak nabídku vyzkoušet bez zápisu

1. Spusť SSDGentleRefresh_v11.3.exe jako správce. Ověř v horní liště verzi 11.3. Stávající zástupce může dál spouštět starší verzi.
2. V Pro vyber malou testovací složku na systémovém svazku. Rozhoduje identifikátor svazku Windows, samotné písmeno C nestačí. Jiný oddíl na stejném SSD je samostatný cíl.
3. Pod sekcí Měření a limit zápisů rozbal Ochrana systému Windows. Klikni na Stav ochrany a VSS nebo na Ověřit integritu. Kontrola Windows se týká běžící instalace jako celku, i když vybereš malou složku.
4. Pro náhled nabídky přepni na Refresh a stiskni spouštěcí tlačítko. V nabídce Ochrana systému Windows zvol Zrušit. Tím skončíš před vytvořením bodu i přesunem souborů. Režim Jen diagnostika blokuje Refresh včetně tohoto náhledu.
5. U běžné obnovy V4 nejdřív dokonči chráněný Scan stejného cíle ve stejném rozsahu. Volba Scan všech souborů slouží pouze k diagnostice.

![Panel ochrany Windows a ukázková telemetrie](../assets/screenshots/v11.3/cs/panel.png)

### 2. Před obnovou máš poslední slovo

Také v EZ se před obnovou rozpoznaného systémového svazku objeví nabídka kontrol. Volby v Pro můžeš pro dané spuštění změnit. V nabídce je vytvoření bodu ve výchozím stavu vypnuté. Když ho necháš vypnuté, program o nový bod vůbec nepožádá. Pokračovat k potvrzení otevře další kontrolu vybrané metody. Ochrany Windows se spustí až po konečném potvrzení operace.

![Nabídka před obnovou se zrušenou volbou bodu](../assets/screenshots/v11.3/cs/offer.png)

- SFC a DISM před obnovou jsou ve výchozím stavu zapnuté pro správce. SFC /verifyonly ověří chráněné soubory Windows. DISM /CheckHealth zjistí dříve zaznamenané poškození úložiště komponent. Tato rychlá kontrola sama neprohledává celé úložiště.
- Podrobný DISM /ScanHealth nahradí rychlou kontrolu hlubším průchodem. Platí pro zvolené fáze před i po obnově. Může trvat desítky minut. Aplikace nepoužívá /RestoreHealth ani SFC /scannow.
- Ověření WinRE načte stav prostředí pro obnovení pomocí reagentc /info. Nedostupný nebo nerozpoznaný stav se zaznamená. Kontrola nezkouší start do WinRE. U BitLockeru měj dostupný obnovovací klíč mimo tento disk.
- Při neúspěšné či neověřené zvolené vstupní kontrole SFC nebo DISM aplikace nezačne obnovovat soubory. Vypnutí bodu obnovení na těchto kontrolách nic nemění. Zastavení během systémového příkazu může počkat na dokončení příkazu.
- Po skončení kontrol se znovu ověří svazek a dostupné údaje SMART. U V4 může čerstvě spuštěná údržba Windows dočasně zabránit spuštění. Vyčkej na její dokončení.

### 3. Bod obnovení je dobrovolný

Pokud volbu zapneš, aplikace požádá Windows o bod s jedinečným názvem. Porovná seznam před a po vytvoření a přijme pouze nové číslo se shodným popisem. Při běžném dokončení ověří, zda se stejný bod stále nachází v seznamu. Aplikace jej nemaže.

Windows mohou odmítnout vytvoření například při vypnuté ochraně, nedostatku prostoru VSS nebo kvůli obvyklému limitu jednoho bodu za 24 hodin. Pokud program nový bod nepotvrdí, můžeš zvolit Pokračovat bez bodu, nebo Zrušit. Bez odpovědi se čekání ukončí po pěti minutách a obnova nezačne. Neověřený výsledek sám o sobě neprokazuje, že Windows bod nevytvořily.

Stav ochrany a VSS ukazuje dostupné údaje o posledním bodu, využití úložiště stínových kopií, limitu a volném prostoru. Nezjištěná hodnota se nepovažuje za nulu. Seznam dřívějších bodů ani přidělená kapacita nedokazují, že je ochrana právě zapnutá. Definitivní nastavení zkontroluj tlačítkem Nastavení ochrany. Aplikace ochranu nezapíná, nemění kvótu ani interval. Průvodce obnovením otevře nástroj Windows až po potvrzení. Samotné vrácení systému musíš provést v průvodci.

Bod může pomoci se stavem systémových souborů, registru a instalovaných programů. Nezálohuje osobní dokumenty, hry ani přesné rozmístění clusterů. Při selhání SSD může být nedostupný. Před zápisem ověř nezávislou zálohu. Pokud V4 Full požaduje potvrzení zálohy, jde o samostatnou ochranu.

### 4. Jak číst výsledky

V závěrečném okně a v HTML reportu SSD Lab najdeš výsledky vybraných kontrol Windows před a po běhu. Prázdná položka znamená, že pro danou fázi není záznam. Po bezpečnostním zastavení nebo zrušení nemusí proběhnout výstupní kontrola.

- OK znamená, že aplikace rozpoznala úspěšný výsledek dané kontroly.
- ISSUE znamená zjištěný problém. Zkontroluj protokoly Windows, zejména CBS.log a DISM.log.
- UNKNOWN znamená neověřený výsledek. Příčinou mohou být oprávnění, jiný jazyk výstupu, limit času nebo nedostupný nástroj. Ověř výstup ručně v terminálu správce.
- RESTART znamená, že nástroj hlásí potřebu restartu. OFF u WinRE značí vypnuté prostředí.
- Odlišný výsledek před a po běhu sám neurčuje příčinu změny. Aplikace systém automaticky neopravuje ani nevrací zpět. Kontrola obsahu SHA-256 a ověřování mapy clusterů u V4 mají vlastní výsledky.

### 5. Co přesně znamená 60 % zdraví

Starší společné pravidlo ve v11.2 posuzovalo hodnotu pod 70 % podobně jako hlášenou chybu média. To mohlo zastavit i čtení v chráněném Scanu V4, rychlé diagnostice, Scanu všech souborů nebo testu logických bloků. Nové hranice jsou pravidla této aplikace. Nejde o předpověď data poruchy ani o univerzální normu výrobců.

- 70 až 100 % — bez omezení z důvodu opotřebení.
- 30 až méně než 70 % — upozornění. Samotný údaj nezastaví scan ani obnovu.
- 10 až méně než 30 % — čtení s upozorněním. Obnova vyžaduje samostatné potvrzení rizika.
- Pod 10 % včetně nuly — čtení s upozorněním, souborová obnova je zablokovaná.
- Když jsou dostupné oba údaje, používá se nižší z odhadu Health a 100 minus Percentage Used. Neznámý údaj se nenahrazuje 100 %.

Kritické varování, chyby média, nízká rezerva, přehřátí a chybějící povinná telemetrie zůstávají samostatnými kontrolami. Pokud máš z dřívější verze uloženou blokaci V4, proveď po kontrole stavu nový kompletně dokončený chráněný Scan V4. Samostatný průzkum všech souborů ji neuvolní. Při skutečných chybách čtení má přednost záchrana dat před zátěžovým testem.

### 6. Rozsah ověření této sestavy

Prošlo 435 automatických testů včetně 26 nových kontrol a 421 kontrol rozhraní WebView2. Na dočasném souboru proběhlo skutečné čtení se simulovanou hodnotou SMART 60 %. Ověřen byl start EXE, syntaxe pěti příkazů PowerShellu a oba jazyky nabídky včetně pokračování s bodem, bez něj a zrušení.

Mechanismus vytváření bodu, jeho selhání, kontrola integrity a přesuny clusterů byly testovány s náhradními odpověďmi Windows. Nebyl vytvořen ani obnoven skutečný bod. Na živém systémovém svazku nebyl proveden refresh, privilegovaná kontrola SFC a DISM ani test startu WinRE. Výsledek proto není zárukou bezpečnosti zápisu na konkrétním počítači.

Jeden izolovaný běh WebView2 během vývoje se zasekl. Opakování i kontrola ze zdrojů připravených pro vydání prošly. [Co přesně jsme ověřili](TESTS_11_3_EN.md).

### Dokumentace Microsoftu

- [Ochrana systému](https://support.microsoft.com/en-gb/windows/experience/backup-recovery/system-protection)
- [Obnovení systému](https://support.microsoft.com/en-us/windows/experience/backup-recovery/system-restore)
- [Checkpoint-Computer](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/checkpoint-computer?view=powershell-5.1)
- [SFC](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/sfc)
- [Kontroly DISM](https://learn.microsoft.com/en-us/powershell/module/dism/repair-windowsimage?view=windowsserver2025-ps)

## v11.2 · V4 Full

V režimu Pro lze do chráněné fronty zařadit i rychlé soubory. Po analýze zkontroluj výběr, limit zápisů a zálohu. Výchozí zůstává selektivní obnova. Samostatný Scan všech souborů a čtení celého oddílu slouží k diagnostice. Nové zobrazení rozlišuje přečtená data a obsazené místo. Log používá označení V1.

Prošlo 409 testů a 416 kontrol rozhraní. Přesuny V4 Full byly simulované. Reálná obnova běžícího systémového oddílu nebyla testována.

[Obrázkový návod](GUIDE_11_2_CS.md)

## v11.1

### Čeština · Stálý zástupce a aktualizace na místě

**Přechod z v11.0 a starších verzí vyžaduje jedno ruční spuštění.** Dokonči úlohy, ukonči starou aplikaci a spusť SSDGentleRefresh_v11.1.exe z její původní zapisovatelné složky jako běžný uživatel. Nastavení a historie tak zůstanou ve stejné složce.

1. Zaškrtni vytvoření nebo aktualizaci zástupce na ploše, případně v nabídce Start.
2. Vyber **Vytvořit a spustit stálou kopii**. Zástupce bude mířit na SSDGentleRefresh.exe.
3. Další vydání nainstaluješ přes **Aktualizace → Aktualizovat nyní**. Můžeš zvolit restart a ponechání zálohy. Přenosný režim zůstává dostupný.

Automatická kontrola, stažení a instalace při ukončení jsou volitelné. Instalace vyžaduje připojení k internetu i při ukončení. Při chybě startu se pomocník pokusí obnovit původní EXE.

[Český návod](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v11.1/docs/GUIDE_11_1_CS.md) · [Testy](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v11.1/docs/TESTS_11_1_CS.md)

## v11.0

V režimu Pro vybereš metodu V1–V4 v jedné řadě. Tlačítko **Jak funguje?** vysvětlí postup i potřebná oprávnění. Levý panel si pamatuje rozbalené skupiny a ukazuje aktivní volby i povinné ochrany. Pro V4 zvol metodu už před Scanem.

- **Aktualizace** vedle **Výchozí** rovnou zkontroluje GitHub. Stažení potvrdíš zvlášť.
- Graf, heatmapa, fronta a SSD Lab zůstaly na původním místě. EZ a algoritmy obnovy V1–V4 se nemění.
- Z v10.4 otevři **SSD Lab → Aktualizace → Zkontrolovat verzi**. Po stažení a ověření ukonči starou verzi a spusť nové EXE ručně. Pro zachování přenosného nastavení a historie použij původní složku.

[Český návod](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v11.0/docs/GUIDE_11_0_CS.md) · [Výsledky testů](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v11.0/docs/TESTS_11_0_CS.md)

## v10.4

### 10.4 · Herní režim pro více složek

V hlavním okně klikni na **Herní režim…** nebo otevři **SSD Lab → Hry**. Zaškrtni hry, případně přidej vlastní složky na stejném svazku. Potvrď **Použít výběr** a spusť **Herní Scan**. Pokud vybereš dvě podsložky, Scan projde pouze je, i když pole cíle ukazuje jejich společnou cestu.

- **Jen archivy** lze zapnout přímo v hlavním okně. Filtr zahrnuje i přípony .dat a .bin. Před obnovou zkontroluj frontu.
- Výběr se ukládá místně. Známé složky uložených pozic, nastavení a modů jsou ve výchozím stavu vyloučené. V4 výluky zachová vždy.
- Kontrolu běžících her a klientů lze vypnout pro měření. Před obnovou je povinná. Po změně složek nebo filtrů spusť nový Herní Scan. Quick Scan frontu pro obnovu nevytvoří.

Před obnovou zálohuj důležité soubory a zavři hry, klienty i aktualizace. Pro první měření stačí režim Jen diagnostika.

[Český návod](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v10.4/docs/GUIDE_10_4_CS.md) · [Protokol testů](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v10.4/docs/TESTS_10_4_CS.md) · [Ukázka výběru her](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v10.4/assets/screenshots/v10.4/game-selection.png)

## v10.3

### 10.3 · Jak EZ vybírá práh

Po výběru disku nebo složky EZ ukáže připojení, práh a metodu. Běžný Scan i Quick Scan volí stejný základ podle skutečného svazku. Na systémovém svazku zůstávají ochrany V4 a minimum 4 MiB. Vyšší práh může označit víc souborů. Před obnovou zopakuj Scan a zkontroluj frontu.

| PCIe | ×1 | ×2 | ≥ ×4 |
|---|---:|---:|---:|
| Gen1 | 100 | 200 | 400 |
| Gen2 | 200 | 400 | 800 |
| Gen3 | 400 | 800 | 1500 |
| Gen4 | 800 | 1600 | 2500 |
| Gen5+ | 1600 | 3200 | 3500 |

Předvolby jsou v MB/s. SATA, ATA a USB používají 250 MB/s. Bez aktuální generace PCIe použije EZ 1500 MB/s, bez šířky sloupec ×4. V obou případech upozorní na náhradní práh. V Pro můžeš zadat vlastní hodnotu. Běžný Scan odvozuje P5 jako 60 % prahu AVG. Volitelný adaptivní práh může při běžném Scanu měnit základ podle historie a velikosti souboru. Quick Scan měří vzorek s pevným prahem.

### Aktualizace a chybějící ikona

Při potížích s přechodem z 10.2 stáhni 10.3 ručně z GitHub Releases do místní složky mimo OneDrive. Porovnej výstup příkazu Get-FileHash .\SSDGentleRefresh_v10.3.exe s přiloženým SHA-256. Pokud Windows odepře přístup nebo chybí ikona, ověř dostupnost souboru, oprávnění a historii ochrany v Zabezpečení Windows. Při neshodě nebo bezpečnostním varování soubor nespouštěj. Ochranu nevypínej.

Od 10.3 ukládá SSD Lab nové verze do %LOCALAPPDATA%\SSDGentleRefresh\Updates. Po uložení znovu ověří velikost a SHA-256. Soubor nespouští ani nepřepisuje. Přenosná historie a nastavení zůstávají u původního EXE. Chceš-li je zachovat, ukonči starou verzi a umísti ověřené EXE do stejné místní složky jako dosud. Před stěhováním z OneDrivu zálohuj celou složku s daty programu.

Prošlo 352 testů Pythonu a 363 kontrol WebView2. EXE nemá podpis Authenticode.

## v10.2

[Obrázkový průvodce v PDF](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/docs/SSD_Gentle_Refresh_10_2_CS.pdf) · [Galerie 12 snímků](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/README_CS.md#screenshoty)

V Pro režimu vyber disk. ✓ označí rychlostní předvolbu podle aktuální generace PCIe. V SSD Lab můžeš automatiku vypnout. Pro první orientační měření otevři Quick Scan. Před obnovou spusť běžný Scan a zkontroluj frontu.

- **Stáří a soubory** nabízí věkové skupiny, vysvětlení možných příčin zpomalení, přehled latencí a opakované čtení konkrétního bloku.
- **Latence a LBA** přidává vzorkování celého zařízení. V **Pokrytí** najdeš přesné počty přečtených bajtů a pokračování přerušeného Full čtení.
- **Rozpočet** navrhne výběr podle odhadované časové úspory a objemu zápisů. Před potvrzením výběr zkontroluj.
- **Hry** pomáhají vybrat složku hry, omezit Scan na archivy a vynechat známá umístění osobních souborů.
- **Připojení** ukáže dostupnou generaci, šířku linky, firmware a vlastnosti svazku.
- **Výsledky V1–V4** porovnávají ověřené obnovy a odhadují čas jednoho čtení. V **Plánování** lze přidat kontrolu po 30, 90 a 180 dnech.

Po aktualizaci spusť nový **Scan**. Quick Scan slouží jen k orientaci a nemění frontu. Před obnovou zálohuj důležitá data.

[Český návod](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v10.2/docs/GUIDE_10_2_CS.md) · [Protokol testů](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v10.2/docs/TESTS_10_2_CS.md)

### Novinky krok za krokem

Rozklikni název funkce pro návod a snímek rozhraní 10.2. Všechny hodnoty jsou ukázkové.

<details>
<summary><strong>1. Novinky v SSD Gentle Refresh</strong></summary>

**Pro → karta disku → SSD Lab**

Začni výběrem disku. Vpravo nahoře otevři SSD Lab. Sedm nových záložek najdeš za položkou Latence a LBA. Na menší obrazovce se část nabídky přesune na další řádek.

![Režim Pro](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/pro.png)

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

![Automatický profil](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/profiles.png)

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

![Připojení](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/connection.png)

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

![Quick Scan](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/quick-scan.png)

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

![Hry](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/games.png)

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

![Stáří a soubory](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/data-age.png)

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

![Detail souboru](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/file-detail.png)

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

![Celý disk](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/whole-drive.png)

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

![Pokrytí](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/coverage.png)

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

![Rozpočet](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/budget.png)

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

![Výsledky V1–V4](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/results.png)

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

![Plánování](https://raw.githubusercontent.com/Tarkin94-a11y/ssd-gentle-refresh/f18b7dbdd9fe2b4e7ac5bae2cb66a4c921b5894c/assets/screenshots/v10.2/schedule.png)

**Kdy se kontrola provede**

Aplikace musí běžet a disk musí být připojený. Pokud se měření opozdí, uloží se skutečný čas. V Plánování můžeš také spustit čekající kontroly hned.

**Kde najdeš výsledky**

Ve Výsledcích V1–V4 sleduj dlouhodobé mediány a jednotlivé soubory. Porovnej rychlost těsně po obnově s následnou kontrolou. Tři tečky znamenají čekání a výstraha neúspěšnou kontrolu.

> Změněný nebo nedostupný soubor se nepočítá jako úspěšně ověřený. Kontroly nespouštějí automatický Refresh.

</details>

## v10.1

V režimu Pro otevři **SSD Lab → Latence a LBA**. Po novém Scanu můžeš kliknout na mapu, vyhledat soubor podle LBA a porovnat latence před obnovou a po ní. V Nastavení lze zapnout adaptivní velikost bloku a opakování pomalých čtení. Samostatný test celého zařízení vyžaduje správce a čte všechny oddíly. Před potvrzením zkontroluj číslo disku.

[Český návod a výsledky testů](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v10.1/README_CS.md)

## v10.0.1

**Česky**

Po aktualizaci zopakuj Scan a ověř výběr. Opravy chrání frontu před záměnou souboru nebo svazku, změnou výběru při startu a chybami ukládání. Aplikace zachová čas měření a odmítne neplatnou metodu.

[Český přehled a výsledky auditu](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v10.0.1/README_CS.md)

## v10.0

### v10.0 WebView · Aktualizace bez přihlášení

V režimu Pro otevři **SSD Lab → Aktualizace → Zkontrolovat verzi**. Aplikace načte poslední veřejné stabilní vydání a jeho poznámky přímo z GitHubu přes HTTPS. Nepotřebuje GitHub CLI, účet ani token. Z verze 9.19.11 nebo starší přejdi na 10.0 ručním stažením EXE ze stránky [Releases](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases).

- **Kontrola při spuštění** je standardně vypnutá. Přepínač na záložce Aktualizace se uloží okamžitě. Při zapnutí se aplikace pokusí načíst informace při startu. Samotné EXE se stahuje jen na vyžádání.
- **Nyní ne** zavře upozornění. **Přeskočit verzi** potlačí automatické upozornění pro danou verzi. Ruční kontrola ji stále zobrazí.
- **Stáhnout a ověřit** zkontroluje neměnnost vydání, název, adresu, velikost a SHA-256 podle údajů GitHub API. Uloží nové EXE vedle původního. Před spuštěním nové verze ukonči starou. Aplikace žádné EXE sama nespouští ani nepřepisuje.
- Během úlohy a v režimu Jen diagnostika je stahování zablokované. Soukromá vydání anonymní kontrola neuvidí ani při přihlášení v prohlížeči. Pokud máš oprávnění, stáhni v takovém případě EXE přímo ze stránky Releases.

Verze 10.0 prošla 277 testy programu včetně 17 testů aktualizací a 310 kontrolami WebView2. Ověřili jsme odpověď soukromého repozitáře a lokálně přehráli stažení s metadaty GitHubu a skutečným EXE 9.19.11. Veřejné stažení z tohoto repozitáře zatím nebylo ověřeno. Výsledky reálných přesunů na NTFS VHDX se vztahují k verzi 9.19.11.

## v9.19.11

Toto vydání zahrnuje také změny z lokální verze 9.19.10. Při přechodu z 9.19.9 spusť nový Scan V4. Před obnovou zálohuj důležitá data.

### v9.19.11 WebView

- **SMART** – když V4 nezíská údaje o zdraví nebo teplotě, zastaví chráněnou operaci a vysvětlí proč. Samotné chybějící údaje nevytvoří trvalou blokaci V1–V3. Program rozpozná i starší záznamy 9.19.10, které obsahují jen neúplné údaje bez známek závady. Skutečné alarmy a závažné chyby média nadále blokují Refresh na daném svazku. Nejprve zálohuj data a prověř disk. Blokaci odstraní úspěšný Scan V4 s vyhovující telemetrií.
- **Zamčené soubory** – po posledním neúspěšném pokusu o otevření při konfliktu sdílení se soubor vykáže jednou mezi zamčenými. Zavři aplikaci, která soubor používá, a spusť zbytek fronty. Při změně identity souboru zopakuj Scan.
- **Fragmentace** – při zapnuté preferenci souvislého prostoru hledá NTFS Move v aktuální části mapy volné místo pro celý přesouvaný úsek. Přenos probíhá po původně nastavených blocích. Když místo nestačí nebo ho mezitím obsadí jiný proces, program zkusí menší úseky. Nárůst počtu fragmentů ohlásí v protokolu. Výsledek závisí na volném prostoru.

Ve Windows prošlo 260 testů programu, 303 kontrol rozhraní WebView2 a 12 scénářů na izolovaném NTFS VHDX. Testy backendu ověřily skutečné přesuny, SHA-256, hardlinky, oprávnění, vybraný rozsah, pokračování, limit a obnovení fronty po uvolnění zámku. Bez potřebné telemetrie V4 správně zastavila Scan. Pro úspěšné přesuny V4 byly údaje SMART a teplota simulované. Živý systém, skutečný restart ani přínos pro NAND jsme tímto testem neověřili.

[České README](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v9.19.11/README_CS.md) · [English README](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v9.19.11/README.md)

## v9.19.9

Stáhni **SSDGentleRefresh_v9.19.9.exe**. V1 kontroluje metadata, V2 chrání systémové soubory při nedostupném Move a V3 umí navázat na ověřený částečný přesun. Podrobnosti najdeš v [českém návodu](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/blob/v9.19.9/README_CS.md).


Přesuny clusterů byly simulované. Samostatný audit V4 ještě neproběhl. Před obnovou zálohuj důležitá data.

## v9.19.6

### v9.19.6 WebView

- **Po Scanu** můžeš vybrat doporučené soubory, všechny pomalé nebo výsledek zavřít. Refresh vždy vyžádá potvrzení. Do doporučení vstupuje opakované měření s AVG pod 60 % prahu nebo P5 pod 36 % prahu AVG. Vytížená měření se vynechají.
- **Heatmapa** nabízí 512, 2 048 a 8 192 oblastí NTFS. Kolečkem měníš přiblížení. Volič přepíná minimum rychlosti, maximální dobu čtení bloku, stáří podle času změny, podíl pomalých bloků, obnovené soubory, chyby čtení a změnu AVG souboru. Poloha odpovídá měření před obnovou. U starších skenů je k dispozici původní mapa 512 oblastí.
- **Výsledky obnovy** uvádějí průměry AVG a P5 pro dostupné dvojice, počty pomalých bloků, objem souborů podle změny rychlosti (tolerance ±5 %), zápis a teplotu. U Replace vychází hodnota po obnově z ověřovacího čtení kopie. Následné kontroly po 24 h, 7 dnech a restartu najdeš u příslušného běhu v historii, pokud byly zapnuté.
- **SSD Lab → Nastavení** nabízí dvě volitelné pojistky. Přeskočení souboru po dvou měřeních s přínosem pod 10 % porovnává svazek, cestu, velikost a čas změny. Druhá volba zastaví běh při mediánu zlepšení pod 10 % za posledních 10 ověřených obnov.
- **SSD Lab → Aktualizace** zkontroluje vydání na vyžádání. Vyžaduje aktuální GitHub CLI (gh.exe) v Program Files\GitHub CLI nebo LocalAppData\Programs\GitHub CLI a přihlášení s přístupem k projektu. Po úspěšném ověření přes gh release verify-asset se nové EXE uloží vedle původního. Aplikaci zavři a spusť novou verzi. Pro návrat spusť původní EXE. Obě verze používají stejnou datovou složku. Výchozí provoz je offline.

Vydání zahrnuje také upravitelné předvolby v1–v3, uzamčené ochrany v4, obnovu výchozího nastavení, sedm skupin výluk a zjednodušený EZ. EZ ověří svazek Windows a zvolí v4 pro systém, v1 pro data nebo odpovídající metodu datové fronty.

Tested on Windows with 131 Python tests and 249 WebView2 checks. NTFS moves were simulated. Screenshots use illustrative data.
