# SSD Gentle Refresh 11.1.2 · lokální sestavení

## Scan všech souborů

Spusť tuto verzi v přenosném režimu. V Pro vyber C:\ nebo konkrétní místní složku. V levém panelu pod dvojicí Scan a Refresh klikni přímo na **Scan všech souborů · jen čtení** a potvrď cíl. Tlačítko Spustit Scan dole dál používá běžné filtry.

Samostatný scan prochází dostupné soubory včetně malých, skrytých, systémových a lokálních souborů ve složkách OneDrive. Nepoužívá filtry pro obnovu, herní knihovny, stáří ani minimální velikost. Čte hlavní datový proud souboru, vyhodnotí AVG a P5 a přidá výsledek do grafu. Ve sloupci studených dat jsou pro orientaci jen soubory velké alespoň jako nastavený blok, u kterých AVG nedosáhne zvoleného prahu nebo P5 nedosáhne 60 % tohoto prahu. Malé soubory se přesto započítají do změřeného objemu. Běh lze pozastavit nebo zastavit. Při zjištěném SMART varování nebo teplotě od 70 °C se ukončí. Je-li nastaven nižší aktivní teplotní limit, použije se ten.

Do přečteného objemu vstoupí pouze celé soubory bez zjištěné změny identity, délky či času zápisu. Pevné odkazy se při úspěšném čtení počítají jen jednou. Nedostupné a otevřené zamčené soubory, přesměrování a offline data mohou zůstat nepřečtené. Scan nevstupuje do složek označených jako reparse point, tedy ani do některých cloudových složek. Obsah nepřístupných složek nelze spočítat. Při nedostatku oprávnění lze opakovat pod správcem. Ochrany Windows nevypínej.

## Výsledky

U kořene jednotky se kromě skutečně přečtených GiB zobrazuje i obsazené místo při startu. Nejde o stejnou veličinu. Komprese, řídké soubory, systémová metadata a výluky mohou způsobit rozdíl oběma směry. Program proto nezobrazuje procento pokrytí. Výstup operací uvádí důvody výluk, počty a známé velikosti. Před dalším měřením nebo ukončením aplikace použij Export CSV. Export obsahuje místní cesty. Nezveřejňuj ho bez kontroly.

Ve sloupci status znamenají ok a cold plné přečtení, locked nedostupný soubor, directory nepřístupnou složku, metadata nedostupné údaje, redirect a redirect_dir přesměrované nebo spravované položky, cloud a cloud_dir offline položky, duplicate další pevný odkaz, empty prázdný soubor, changed změnu během měření, report vlastní aktivní CSV a read_error chybu čtení.

Tento režim nemění zdrojové soubory, nevytváří frontu a nenahrazuje dřívější frontu ani historii v SSD Lab. Pro obnovu spusť nový běžný Scan. Volby Celý oddíl a Celý disk v SSD Lab zůstávají samostatnými blokovými testy.

Ověření lokální verze zahrnovalo 392 testů Pythonu a 409 kontrol rozhraní WebView2. Čtení proběhlo na dočasných souborech, testovací telemetrie a rozpoznání disku byly simulované. Celý živý systémový disk nebyl otestován.
