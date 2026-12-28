# SSD Gentle Refresh 13.2.3 · Průvodce

Windows 10 a 11 x64. Obrázky zachycují rozhraní se simulovanými hodnotami. Před obnovou si zazálohuj důležitá data.

## 1. Cíl

Vyber disk nebo složku. Pro konkrétní hry otevři Herní knihovnu a označ složky a případně jen archivy. Spustit Scan změří způsobilé soubory a připraví frontu. Quick Scan čte vzorek. Benchmark čte fyzické zařízení včetně dalších oddílů a nevytváří plán obnovy.

![Výběr cíle](v13_2_1/start13.png)

Poslední Scan načte přehled z místní historie, pokud je dostupný. Můžeš jej exportovat nebo znovu nastavit cíl. Před zápisem proveď nový Scan. Při změně disku, složky či herního výběru se předchozí plán zruší. Při návratu ke hrám vždy zkontroluj vybrané složky.

Tlačítko se stromkem zapíná i vypíná vánoční vzhled, blikající světýlka a ohňostroj v Průvodci i v Pro. Světýlka a ohňostroj jsou vedle sebe na pozadí za tlačítky. Výška lišty se při přepnutí nemění. Při omezení pohybu zůstává jen statická výzdoba.

## 2. Kalibrace a měření

Tlačítko Zkusit kalibraci nabízí nezávaznou zkoušku, pokud je v SSD Lab zapnutá kalibrace SSD. Průvodce ji před Scanem zopakuje. Měří 7 až 12 souborů po jednom bloku 16 MiB. Při nedostatku vzorků nebo nestabilním výkonu ponechá dosavadní práh. Původní profil i důvod uvidíš pod grafem.

Při teplotě alespoň 60 °C lze počkat až pět minut, zkusit měření znovu, zrušit ho nebo před Scanem pokračovat s původním prahem. Při kritickém alarmu SMART se tato nabídka nepoužije. Teplotní pojistka během operace má samostatný limit 70 °C.

![Probíhající Scan](v13_2_1/scan13.png)

Odhad času se objeví při dostatku dat. Při skenování vychází z předchozího srovnatelného průchodu a průběžné rychlosti. Může se lišit, pokud se obsah složky změnil. Počet vynechání zahrnuje i složky a neúspěšná čtení. Podíl přečtených bajtů po vstupních filtrech a poměr vůči obsazenému místu mají odlišný základ. Dokončení průchodu nezaručuje přečtení celého zařízení.

## 3. Nálezy

Průvodce zahrne všechny pomalé soubory z fronty Scanu včetně nepotvrzených propadů. Před potvrzením zkontroluj celkový objem. Bezpečnostní kontroly a výluky zůstávají v platnosti.

![Nálezy na ukázkových datech](v13_2_1/advice13.png)

Nastav limit zápisu 1–120 GiB (výchozí hodnota 120). Pokud odhad limit překročí, průvodce zablokuje celou frontu. Můžeš zvýšit limit v tomto rozsahu, změřit menší složku nebo soubory ručně vybrat v Pro.

Náhled ukazuje až 100 souborů. Odhad úspory předpokládá jedno přečtení rychlostí na úrovni prahu AVG. Objem zápisů je logický, fyzické zápisy řídí SSD. Tlačítkem Zkontrolovat obnovu přejdeš ke kontrolám. Zápis vyžaduje samostatné potvrzení.

## 4. Před zápisem

![Kontroly plánu](v13_2_1/review13.png)

Zkontroluj cíl, metodu, limit a dostupné údaje. V1 kontroluje místo pro největší vybranou kopii s rezervou. U přesunů NTFS se vhodné oblasti ověřují při operaci. Pro hry zavři Steam, ostatní launchery a aktualizace. Po odstranění překážky použij Opakovat kontroly. Kontrola procesů nemusí rozpoznat všechny klienty.

Zaškrtni potvrzení pouze tehdy, když máš zálohu a správný cíl. Následuje ještě finální potvrzení. Pro systémový disk se použije V4 a nabídka kontrol Windows. Bod obnovení je volitelný a nenahrazuje zálohu.

## 5. Výsledek

![Výsledek obnovy](v13_2_1/outcome13.png)

Na jedné stránce najdeš upozornění, počet chyb, přínos i výsledky kontrol. Poměr rychlostí vychází z ověřených souborů s měřením před i po. Časová úspora může být i záporná. Pokud jsou k dispozici spárované bloky, níže se zobrazí heatmapy. Zelená v rozdílové mapě znamená nižší podíl pomalých dat. Nezměřené části zůstávají prázdné.

Přeměřit obnovené spustí po potvrzení kontrolní čtení u způsobilých souborů. Porovnat mapy otevře detail. Export HTML uloží místní report. Před jeho sdílením zkontroluj, zda neobsahuje soukromé cesty k souborům.

## Co dělat při neúplném Scanu V4

Zavři program, který soubor používá. U hry počkej na dokončení aktualizace a ukonči launcher. Zopakuj Scan stejného cíle. Zkontroluj výstup operací a stav SMART. Při chybě integrity porovnej data s důvěryhodnou zálohou. Samotné opakování Scanu nevyřeší neshodu SHA-256.

## Jak zachránit kopii po přerušení

V SSD Lab otevři Obnovu a vyber záznam. Nejdříve porovnej dostupné soubory. Zkontroluj původní cestu a správný svazek. Vyber dočasný soubor nebo zálohu. Při shodě velikosti a SHA-256 s uloženými údaji vznikne vedle originálu samostatný soubor s označením .recovered-.

Pokud chybí údaje k ověření nebo nesedí délka, zobrazí se skutečná a očekávaná velikost. Pouze po druhém potvrzení se uloží soubor s označením .unverified-. Může být neúplný. Původní soubor i žurnál ponech, dokud obsah nezávisle neověříš. Pokud nesouhlasí uložený a vypočtený SHA-256 při správné délce, ověřená obnova se zastaví. V režimu Jen diagnostika lze pouze porovnávat.

## v13.2.3 · Fronta APPLY a historie

- Při porovnávání cest se sjednotí velikost písmen, oddělovače i prefix Windows pro dlouhé cesty. Staré záznamy bez identifikátoru svazku na jiném písmenu jednotky se vypíší do logu. Pokud Windows potvrdí, že jde o alias stejného svazku, záznam se dál kontroluje.
- Běžné čekající ověření u odškrtnuté položky zůstane ve frontě a objeví se v logu. Neshoda SHA-256 nebo chyba mapování NTFS zastaví APPLY i u nevybrané položky na stejném svazku. Zkontroluj uvedenou cestu a žurnál.
- Po chybě zápisu se obnoví předchozí výběr, počet položek i verze fronty. Záporná velikost nebo čas změny znamenají neplatnou frontu.
- Statistiky vynechají poškozené záznamy a ohlásí jejich počet. Ověřování používá platné záznamy. Vadný plán se nespustí. Nečitelný žurnál při zápisu dál zastaví úlohu.
- Profily odmítnou neplatné číselné hodnoty a ohlásí chybu ukládání. Limit je 100 profilů. Potvrzené vymazání historie přesune soubor JSONL do zálohy ve stejné složce. Databáze SQLite zůstává zachovaná.
- Opravy zahrnují i Unicode v názvech kopií, kontrolu GUID při obnově, číslování disků ATA, filtrování SUBST, měření času pauzy, zámek kalibrace a české popisky.

EXE není digitálně podepsané. Chybí důvěryhodný otisk certifikátu vydavatele. Verze 13.2.3 proto blokuje instalaci aktualizací z aplikace včetně instalace při ukončení. Stažení a porovnání SHA-256 zůstává dostupné. Samotný kontrolní součet nepotvrzuje totožnost vydavatele.

Prošlo 574 regresních testů a 452 kontrol WebView2. Na dočasných kopiích se ověřil přechod z 13.2.2 na 13.2.3 včetně zachování zkušebního záznamu. Scan přečetl 7 souborů o celkové velikosti 336 MiB. Pro a EZ zobrazily shodnou kalibraci. Prošly také Quick Scan, odhad prahu a přehledy. TRIM a přesuny na disku byly simulované. Živý systémový disk nebyl obnoven.
