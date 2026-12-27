# SSD Gentle Refresh 13.1 — opravy po auditu

## Třetí revize — vydaná sestava

### Co se změnilo

- Pokud se při spuštění úlohy nepodaří uložit nastavení, připravit graf nebo spustit pracovní vlákno, aplikace uvolní rezervaci. Po chybě zápisu konfigurace vrátí původní volby. Další Scan lze spustit bez restartu.
- První neshodu SHA-256 po přesunu aplikace zaznamená ještě před druhým čtením. Stop, krátké čtení ani zamčený soubor tuto informaci nesmažou. Neúplné ověření vyžaduje další kontrolu. Databáze uchová více incidentů na stejném disku. Dříve přepsané záznamy nelze migrací získat zpět.
- Aktivní bezpečnostní blokace brání i ručnímu a automatickému TRIM. Samotná teplota a nulový příznak kritického varování nestačí k potvrzení zdraví disku. Pokud teplotu nelze zjistit, Quick Scan a Scan všech souborů mohou pokračovat ve čtení s výslovným varováním. Teplotní limit v takové chvíli nelze vyhodnotit.
- Při ručním obnovení kopie se ověřuje umístění, svazek, nadřazené složky a obsah kopie i výsledku. Existující cíl se nepřepisuje. Přibyly kontroly odkazů a cloudových souborů.
- Opraveno rozpoznávání chyb zamčeného svazku, cest s GUID, ukončování aplikace, návratu po selhání startu aktualizace a zpracování chyb databáze, JSON a exportu.
- Ve světlém motivu je potvrzovací dialog čitelnější. Reset čistí volby vlastního profilu. Opraveny také stavy tlačítek a ukazatele průběhu. Seznam komponent obsahuje 62 položek bez duplicitního záznamu ikony.

### Jak byla sestava ověřena

- Prošlo 528 regresních testů a 443 kontrol rozhraní. Šest skupin cílených testů před opravami odhalilo chyby. Po opravách prošly.
- Na jednorázovém NTFS svazku 1,5 GiB prošly testy V1–V4 včetně selektivní a kompletní V4 se simulovanými údaji SMART. Při opětovném načtení fronty aplikace přeskočila podstrčený soubor. Kontrola celého svazku po přerušení a pokračování dosáhla 1 610 612 736 bajtů. Testovací obraz byl odpojen a odstraněn.
- Na kopiích EXE prošel přechod 13.0.1 → 13.1, opakované spuštění aktualizace 13.1 → 13.1 a návrat k záloze po vynuceném vypršení času. PyInstaller upozornil na chybějící pycparser.lextab a pycparser.yacctab. Spuštění EXE prošlo.

### Omezení

EXE není digitálně podepsané. Chybí certifikát a seznam důvěryhodných vydavatelů pro Authenticode. SHA-256 ověřuje shodu souboru s kontrolním součtem, nikoli totožnost vydavatele. Testy nezahrnovaly obnovu živého systémového disku, skutečný TRIM, výpadek napájení, fyzické odpojení zařízení, různé USB/SAS můstky, dlouhé běhy SFC a DISM ani vytvoření bodu obnovení.

---

## Archiv předchozích revizí

Níže uvedené počty testů a omezení se vztahují k dřívějším sestavám.

Čísla odpovídají zaslanému reportu. Tyto výsledky popisují starší testovací sestavy.

## Disk a integrita dat

- **13. Zámky.** Nezjištěné číslo disku, prázdný seznam, nedostupný globální zámek i chyba čekání zastaví operaci. U více zařízení se již získané zámky uvolní. Lokální zámek nenahrazuje globální.
- **12. Identita svazku.** Před zápisem se požaduje rozpoznaná cesta, GUID a fyzické zařízení. Po získání zámku se údaje znovu porovnají. Zápis na svazek s kořenem v připojené složce bez vlastního rozpoznaného písmene je omezen. Neznámý souborový systém se nepovažuje za NTFS.
- **5. NTFS Move.** Chyba mapování zastaví běh a ruší záznam částečného pokračování. Ukládají se podklady k ověření. Bez původního otisku nebo identity je třeba ruční kontrola. Shoda obsahu sama nedokládá správné umístění clusterů. Historický chybějící otisk nelze zpětně dopočítat. Při změně metody na V1 se u odpovídajícího souboru dokončí čekající kontrola SHA i při volbě „Ignorovat historii“. Při shodě se soubor znovu nepřepisuje. Při neshodě se běh zastaví. Oba případy ověřil regresní test se simulovaným přesunem.
- **6–7. Měření a výměna.** Retest zachovává režim přístupu a vykazuje selhání. V1 a V2 při přímé obnově přenášejí identitu od měření až k výměně. Při obnovování kopie po chybě výměny se přejmenovává ověřený otevřený soubor bez přepsání nově vzniklého cíle. Přechod V2 na Move se neřídí textem výjimky.
- **8. Odložené ověření.** Neshoda SHA-256 při zachované identitě je samostatný incident. Zastaví kontrolu, zaznamená chybu a zablokuje zápisy na daný disk. Před dalším použitím porovnej dotčený soubor se známou dobrou zálohou. Samotný další Scan původní data neopraví.
- **9–11. SMART.** Nulová teplota se považuje za neověřenou. Samotná nulová hodnota počítadla chyb nedokládá zdraví. Při neúplných datech se zkoušejí další zdroje. Nejednoznačná nula ATA 231 bez dalšího ukazatele životnosti blokuje obnovu. Jde o konzervativní rozhodnutí, nikoli odhad životnosti všech výrobců.

## Aktualizace a systém

- **1–2. Podpis.** Ověření nového souboru je oddělené od lokální zálohy. Cesta se předává jako data. Soubory s dalšími pevnými odkazy a přesměrováním se odmítají. Seznam schválených certifikátů zůstává prázdný. EXE není podepsaný a toto vydání nevynucuje identitu vydavatele. Po přidání certifikátu je nutné otestovat podepsaný soubor a odmítnutí cizího podpisu.
- **3. Průzkumník.** Otevírání používá absolutní cestu systémového programu a kontroluje formát lokální cesty.
- **4. Aktualizátor.** Potvrzení připravenosti se zveřejňuje atomicky. Při vypršení limitu se ukončuje pouze skrytá sonda. Pokud ji systém dovolí zařadit do objektu úlohy Windows, ukončuje se i její skupina procesů. Jinak se čeká na přímého potomka. Interaktivní aplikace se násilně neukončuje. Při neúspěšném návratu je záloha Previous.exe určena k ruční obnově.
- **14–16. Souběh.** Dlouhé kontroly Windows mají možnost zrušení. Měření, náhled V4 a TRIM respektují obsazenost aplikace. Kalibrace ověřuje také cílový disk a vynechává záložní cesty.

## Ovládání

- **17–18. Teplota.** Scan všech souborů zpracuje desetinnou čárku a zachovává strop 70 °C. V4 ukazuje vynucený limit. Po návratu k V1–V3 se obnoví předchozí vlastní hodnota.
- **19–20. Dialogy a reset.** Další dialog nepřepíše rozpracovanou nabídku bodu obnovy. Reset promítá změny do rozhraní po úspěchu a maže také plán. Nově uložený ruční profil Pro se rozpozná při příštím spuštění. Starší konfigurace bez této informace nedokáže spolehlivě rozlišit ruční volbu.
- Další úpravy zahrnují průběžnou kontrolu údržby V4, evidenci nepřístupných položek, odmítnutí neplatných hodnot ve výpočtech a ošetření vadného souboru aktualizace či neexistujícího reportu.

## Druhý bug report

Tato revize nahrazuje předchozí lokální sestavu stejné verze. Nejde o nové vydání na GitHubu.

### Zápis a bezpečnostní blokace

- **V4 a selektivní sken.** Po konečné chybě čtení 5, 32 nebo 33 se průchod nepovažuje za čistý a nevznikne nová použitelná fronta. U chyb sdílení se nejprve může provést opakovaný pokus. Neúspěšné opakované měření se v chráněném režimu nepovažuje za potvrzený výkyv rychlosti.
- **Integrita.** Alarmy SHA-256 a chyby mapování mají vlastní evidenci v SQLite oddělenou od dočasných alarmů SMART. Při prvním otevření se přenesou známé starší blokace. Běžný sken ani úspěšný výsledek měření rychlosti nesmaže blokaci integrity. SSD Lab → Obnova zobrazuje důvod, disk, čas a dostupnou cestu. Porovnej soubor s důvěryhodnou zálohou a u chyby mapování prověř i NTFS. V této sestavě zůstává další obnova na dotčeném svazku blokována i po běžné kontrole. Není zde tlačítko k vynucenému odblokování. Neodstraňuj evidenci ručně.
- **V1 až V4.** Při čekajícím ověření se hlídá identita svazku, cesta, rozsah výběru, identita souboru, cloud a výluky. Staré záznamy bez průkazné vazby se odloží. Pro pevné odkazy se povoluje pouze kontrola známého čekajícího souboru. Nové záznamy obsahují identitu svazku. Chyba mapování se neuzavře pouhou shodou obsahu. Trvající neshoda po opakovaném čtení vyvolá blokaci.
- **V1 po selhání výměny.** Při přechodném zámku ověřované kopie lze pokus opakovat. Zbylou zálohu lze odstranit jen po ověření obsahu, typu, času a počtu odkazů. Neověřená záloha se ponechá.
- **Fronta.** Neplatný seznam vyřazených souborů se odmítne bez změny výběru. Porovnání AVG u položky používá její rozhodovací práh.

### Diagnostika, Windows a aktualizace

- Odpojitelné jednotky se pro získávání ATA údajů neotevírají s přístupem pro zápis. U pevného zařízení s dostupnou teplotou je mezi opakovanými pokusy o doplnění neúplných údajů prodleva 120 sekund. Klíč zohledňuje identitu zařízení. Diagnostický dotaz může provést novou kontrolu. Teplota se z této paměti nepřebírá. Nejde o potvrzení kompatibility všech USB můstků.
- Zpřesněno rozpoznání připojených svazků, stavu BitLockeru a sériového čísla. U nejednoznačného kořene se diagnostika raději zastaví, aby nepoužila teplotu hostitelského disku.
- Quick Scan ověřuje typy a provádí dotazy na souborový systém mimo hlavní zámek. Obnovení diagnostiky odmítá zápornou pozici. Zpřesněn úklid stavů po selhání startu vláken.
- Rušení kontrol se vztahuje i na krátké příkazy, WinRE a práci s bodem obnovy. Pomocný proces se spustí pozastavený a pokračuje až po zařazení do vlastní skupiny Windows. Čekání na ukončení má časový limit. Přerušení čekání nezaručuje zrušení operace již převzaté samostatnou systémovou službou.
- Stejná izolace chrání skrytou sondu při aktualizaci. Interaktivní restart se násilně neukončuje. Aktualizátor kontroluje typ souboru, odmítá UNC cestu k úložišti a uklízí vlastní nedokončené přípravy. Při dočasném zámku opakuje výměnu v omezeném čase.

### Ovládání a ukládání

- Ruční volba prahu a velikosti se obnovuje i při startu do průvodce. Při kontrole Windows zůstává dostupné zrušení. Po dokončeném Scanu všech souborů vyplněný ukazatel označuje dokončení průchodu, nikoli přečtení celé kapacity. Vedle jsou skutečné přečtené bajty a počet vynechaných položek.
- Potvrzení v SSD Lab používají dialog aplikace. Opraven kontrast tlačítka V4, neplatné hodnoty grafů, chybová hlášení a čísla verzí v nápovědě a HTML reportu. Anglické rozhraní má anglický podtitulek.
- SQLite při běžném otevření neopakuje inicializaci schématu. Nedokončené rizikové operace zůstávají v deníku. Ošetřeny neznámé reporty, dlouhé cesty obnovy a chyby ukládání nastavení. Porovnání CSV má limit 64 MiB a 250 000 řádků.

### Ověření poslední sestavy

- 522 testů Pythonu a 438 kontrol GUI ve WebView2 prošlo. Cílené testy s dočasnou SQLite pro každou z chyb 5, 32 a 33 vykázaly jednu chybu, žádnou zveřejněnou položku a zachovanou blokaci. Bezchybná kontrola zveřejnila dvě položky a přesto zachovala incident SHA-256.
- U simulovaného odpojitelného USB se počet požadavků na RW otevření při dvou dotazech snížil ze dvou na nulu. U simulovaného pevného zařízení s neúplnou telemetrií proběhl jeden pokus.
- Ověřeno zastavení skutečného pomocného procesu i testovacího potomka. Samostatně proběhlo přerušení již spuštěného příkazu. Při testu Windows krátce držel soubor potomka i po ukončení procesu.
- Na izolovaných kopiích prošla aktualizace 13.0.1 → 13.1 včetně zachování historie, výměna novou implementací a vynucený timeout s návratem k původnímu EXE. Shoda původní aplikace i zálohy byla ověřena kontrolním součtem.
- SBOM a přehled licencí byly znovu sestaveny. PyInstaller upozornil na chybějící pycparser.lextab a pycparser.yacctab. Test spuštění EXE prošel.
