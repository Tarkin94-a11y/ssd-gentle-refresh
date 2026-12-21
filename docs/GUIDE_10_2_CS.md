# SSD Gentle Refresh 10.2 – průvodce

Nejdřív vyber zařízení. Na důležitých datech měj aktuální zálohu. Pokud se objeví chyby čtení nebo varování SMART, ukonči zátěž a dej přednost záchraně dat. Quick Scan ani žádná mapa nepotvrzují bezvadnost celého SSD.

## Automatický profil
V Pro režimu klikni na kartu disku. Značka ✓ ukazuje shodu prahu a minima s předvolbou. Gen5 používá 3 500 MB/s, Gen4 2 500, Gen3 1 500, vždy s minimem 8 MiB. SATA/ATA má 250 MB/s a 4 MiB. Přednost má aktuální generace NVMe. Pokud ji systém nehlásí, použije se maximální. U neznámé generace nebo USB se předvolba nenastaví. Zkontroluj hodnoty ručně. Velikost linky ×2 či ×4 automatika nemění.
Volba disku nemění metodu V1–V4 ani její ochrany. Ruční hodnoty platí do nového výběru zařízení. Pokud je chceš zachovat i po restartu, vypni Profil podle generace v Nastavení a ulož. Kliknutí na samotný rychlý profil stále nastavuje i metodu. EZ má samostatná pravidla včetně V4 pro systém.

## 1. Stáří a soubory
Zapni Historii a mapu, ulož a spusť běžný Scan. V SSD Lab vyber Stáří a soubory a požadovaný běh. Klikni na věkovou skupinu nebo hledej část cesty. Barva odpovídá podílu bajtů v souborech pod prahem AVG. Šedá znamená bez měření. Souhrn používá šest věkových tříd a zvláštní skupinu pro neznámé stáří. AVG vychází z celkového objemu a doby čtení, P5 je průměr souborových P5.
Stáří počítáme od poslední změny souboru, skutečný okamžik zápisu do NAND neznáme. Poslední známá obnova vychází z historie stejné cesty, velikosti a času změny. V Nastavení můžeš zadat minimální stáří ve dnech. Nula filtr vypíná. Po změně ulož a zopakuj Scan. Aktivní filtr vyžaduje obnovu z odpovídající fronty. Pouhé stáří nevyvolá zápis.

## 2. Quick Scan
V EZ nebo SSD Lab otevři Quick Scan a vyber 0,25 %, 2 % nebo 10 %. Aplikace projde seznam způsobilých souborů od 4 MiB a odebere vzorek z každé skupiny stáří a velikosti. Zaokrouhluje nahoru, nejvýše 512 souborů na skupinu. V každém přečte jeden 4MiB blok. Pokud je pomalý, změří jej ještě dvakrát a použije medián. Uvidíš až 100 nejpomalejších vzorků. Procento zde označuje podíl souborů ve skupině. Zobrazený objem zahrnuje opakování. Quick Scan nevytváří ani nemění frontu. Pro obnovu spusť běžný Scan.
Pro kontrolu celého zařízení vyber kořen jednotky a otevři Latence a LBA → Celý disk. Vyžaduje správce. Zvol 0,25 %, 2 %, 10 % nebo Full. Tady jde o podíl adresního prostoru celého zařízení včetně ostatních oddílů. Vzorky jsou rovnoměrně rozložené a zaokrouhlené na sektory. Zkontroluj číslo disku a kapacitu. Kalibrační a opakovaná čtení se do pokrytí nepočítají. Test neprovádí přímý zápis do sektorů.

## 3. Pokrytí a pokračování
V Pokrytí vyber průchod a klikni na jednu z 512 oblastí. Procento vychází z počtu skutečně změřených bajtů. Modrá označuje částečné pokrytí, zelená celé, oranžová překročení limitu, červená opakované překročení v historii. Barva zachycuje i velikost měřicího bloku a zvolený časový limit. Porovnávej podobné podmínky. Kliknutí ukáže rozsah LBA, maximum, datum a počet návštěv. Mapa je logická, polohu v NAND neurčuje.
Ukládá se posledních 30 průchodů pro shodné zařízení a rozložení v místní databázi, i při vypnuté historii souborů. Při řádném zastavení Full vyber přerušený záznam a Pokračovat. Po pádu může být potřeba zopakovat posledních přibližně 10 sekund. Při chybě čtení, změně identity nebo nedostupném identifikátoru rozložení se pokračování nenabízí. Po přesunu souborů obnov jejich mapu novým Scanem.

## 4. Příčiny zpomalení
V části Stáří a soubory sleduj upozornění na chyby, teplotu od 65 °C, souběžnou zátěž a změny při opakování. Srovnání mladých a starších tříd vyžaduje aspoň tři soubory v použité třídě. Zobrazí se, pokud starší třídy dosahují méně než 65 % rychlosti mladých. Jde o indicie. Pokud vše zpomalilo, zkontroluj Připojení. Při špičkách zopakuj Scan po vychladnutí a v klidu.

## 5. Rozpočet
Po Scanu si ve frontě vyber kandidáty a otevři Rozpočet. Zadej GiB. Řadit lze podle sekund na GiB, největší časové úspory nebo nejmenšího zápisu. Odhad předpokládá, že se rychlost dostane na práh daného souboru. Vynechá zaneprázdněné položky, malý historický přínos a položky bez kladného odhadu. U selektivního režimu vychází cena z délek potvrzených rozsahů. Zobrazuje se prvních 200 návrhů, celkový počet a součet zahrnuje všechny.
Ponechat zaškrtnutý jen tento výběr upraví aktuální frontu. Samotné plánování obnovu nespustí. Výběr je postupný od nejlepší položky, nemusí být matematicky optimální. Samostatný limit TBW při zápisu platí dál. Odhad zápisů programu se může lišit od interních zápisů NAND.

## 6. Dlouhodobé výsledky
V Plánování zapni kontroly po 30, 90 a 180 dnech. Nezávisle lze zapnout 24 hodin, 7 dní a ověření po restartu. Termíny se přidají budoucím obnovám s ověřeným SHA-256. Aplikace musí běžet a disk musí být připojen. Zpožděný výsledek má skutečné datum měření. Změněný nebo nedostupný soubor se nepočítá jako úspěšně ověřený. Výsledky V1–V4 zobrazí mediány i konkrétní záznamy. Tři tečky znamenají čekání a výstraha neúspěšnou kontrolu.

## 7. Hry
Zavři hru, klienta a aktualizace. V Hrách vyber instalaci nebo přidej složku pro tuto relaci. Hledají se obvyklé cesty Steam, Epic, GOG, Ubisoft, EA a Battle.net, místní záznamy registru a manifesty podle dostupnosti. Detekce nemusí najít všechny instalace. Kliknutím na hru nastavíš cíl Scanu. Výchozí volba omezuje soubory na známé přípony herních archivů. Změnou cíle herní režim opustíš.
Filtry vynechávají známé složky savů, konfigurací a modů. Nestandardní umístění ručně vyřaď z fronty. Při zjištění běžící hry, známého klienta nebo známek aktualizace může být operace zablokována. Kontrola procesů pokrývá jen dostupné údaje. Před obnovou zkontroluj cesty. Přehled objemu zahrnuje změřené soubory hry, nikoli odhad celé instalace.

## 8. Detail souboru
Ve Stáří a soubory klikni na soubor. Pruh ukazuje maxima latence podle pozice. Tabulka obsahuje až 32 nejpomalejších bloků s offsetem, rychlostí, latencí a případně LBA začátku bloku. P99 se ukáže od 100 čtení. Při zapnutém opakování mohou být dostupné hodnoty jednotlivých pokusů. Klikni na offset pro tři nová čtení. Vyžaduje nezměněnou identitu souboru a svazku. Opakování neupravuje frontu.

## 9. Připojení
Porovnej současnou a maximální generaci PCIe a šířku linky. Hodnoty pocházejí z údajů Windows. Uvidíš dostupný model, revizi firmwaru, typ sběrnice, sektor, cluster, podporu TRIM a výstup BitLockeru. Most USB a ovladače mohou některé údaje skrýt. Neznámá hodnota neznamená chybu. Stav TRIM nepotvrzuje provedení posledního příkazu.

## 10. Výsledky V1–V4 a čas
Vyber svazek a otevři Výsledky V1–V4. Porovnání využívá úspěšné skutečné obnovy od 10.2 s ověřením SHA a měřením před i po. Pro férovější srovnání použij různé podobné soubory při stejné zátěži. Experimentální tabulka bere poslední obnovu každé cesty, stejný blok, třídu velikosti a pásmo původní rychlosti po 250 MB/s. V rámci skupiny vezme shodný počet záznamů pro dostupné metody. Nepřepisuje soubory pro účely benchmarku. V4 má stále vlastní povinné kontroly.
Čas v sekundách odhadujeme jako součet velikostí v desetinných MB dělených příslušnou rychlostí MB/s. Rozdíl před a po odpovídá jednomu sekvenčnímu čtení. Záporná úspora znamená zpomalení. Výsledek mohou ovlivnit cache a rozdíly v datech. Reálný čas načítání hry závisí také na CPU a dekompresi.
