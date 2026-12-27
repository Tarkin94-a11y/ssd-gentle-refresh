# SSD Gentle Refresh 13.1

Windows 10 a 11 x64. Obrázky používají simulované výsledky.

## Kalibrace před Scanem

![Průvodce před měřením](v13_1/start13.png)

V průvodci vyber disk nebo složku a stiskni **Spustit Scan**. Čísla před spuštěním jsou předběžná. Se zapnutou volbou **SSD Lab → Nastavení → Kalibrace SSD** aplikace hledá v cíli větší soubory různých stáří. Respektuje výběr herních složek a výluky. Pro běžný Scan průvodce použije 7 až 12 souborů velkých alespoň 48 MiB. Z každého změří jeden 16MiB blok poblíž středu bez souborové cache Windows. Nevytváří testovací soubory. Quick Scan a samostatný benchmark mají vlastní postup.

![Výsledek a použitý práh](v13_1/advice13.png)

Pod grafem najdeš počet vzorků, medián, P90, prahy a orientační jistotu. P90 popisuje rychlejší část vzorku. AVG vychází z poloviny mediánu a P5 ze 60 % AVG. Například při mediánu 8 750 MB/s vycházejí prahy 4 375 a 2 625 MB/s. SATA a známé aktivní linky PCIe mají navíc horní mez. Jistota je orientační, vzorek souborů nemusí vystihnout maximální rychlost SSD.

Při méně než sedmi vzorcích, velkém rozptylu, zjištěném zatížení nebo teplotě alespoň 60 °C se nový návrh nepoužije. Platí také ochrana proti poklesu mediánu o více než 30 % proti platné historii a proti poklesu nového AVG pod 55 % výchozího prahu. Průvodce ponechá původní kalibraci nebo profil. Změna zařízení či chyba vstupu a výstupu může Scan zastavit. Při chybějících senzorech je odhad méně průkazný.

V **Pro → Měření a limit zápisů → Auto** si můžeš návrh prohlédnout před převzetím. Pro toto měření nech vypnutou samostatnou volbu Adaptivní velikost bloku, která používá starší postup Auto. Krátká kalibrace podporuje bloky 1–64 MiB. Omezení rychlosti a opakovaná měření bloků při ní nejsou podporována.

## Benchmark

![Srovnání po druhém měření](v13_1/benchmark.png)

1. Spusť jako správce, zvol kořen jednotky a otevři **Benchmark** v průvodci nebo **SSD Lab → Benchmark**.
2. Ověř číslo fyzického disku a kapacitu. Test zahrnuje i další oddíly a volné místo na stejném zařízení. Čte pouze přes rozhraní Windows. Nevytváří frontu obnovy.
3. Vyber velikost bloku od 64 KiB do 16 MiB. Začni s **8 MiB** a režimem **Vzorek**. Změří se až 512 rovnoměrně rozložených požadavků, tedy nejvýše 4 GiB při výchozím bloku. Spojnice v grafu interpoluje mezery. **Celý disk** čte souvisle od začátku do konce a může trvat hodiny.
4. Po dokončení klikni na **Uložit jako Před**. Po obnově zopakuj měření stejného zařízení se stejnou velikostí bloku a režimem bez zavření aplikace. Oranžová čára je původní průběh, tyrkysová aktuální. Tlačítko **PNG** uloží graf.
5. AVG vyjadřuje počet přečtených bajtů dělený časem čtení. Min, max a P5 se vztahují k jednotlivým požadavkům. P5 se zaokrouhluje dolů na celé MB/s. Latence ukazuje průměr a maximum v ms. Osa X zobrazuje logickou pozici v GiB. Prázdné oblasti, řadič a souběžná aktivita mohou výsledek ovlivnit. Přínos pro konkrétní soubory ověř kontrolním Scanem.

## Ohňostroj

Ikona vedle stromku přepíná ohňostroj. Stromek ovládá původní blikající řetěz samostatně. Oba efekty mohou běžet současně. Automaticky se zapíná od 27. prosince do 2. ledna, ruční volba má přednost. Pokud WebView hlásí omezení pohybu, animace je vypnutá. Zvuk se nepřehrává.