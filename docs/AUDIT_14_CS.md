# SSD Gentle Refresh v14.0 Preview · Závěrečný audit

**Výsledek** — Obě varianty Pythonu prošly regresními i integračními testy. Lokální EXE prošlo kontrolou obsahu a skrytým spuštěním. Vydání zůstává ve vývojové větvi.

## Změny v etapách 7 a 8

Každá úloha si na začátku vybere jednu metodu. Přímý sken a uložená fronta používají stejná pravidla. V1 zajišťuje kopii a ověření dat. V2 podle souboru rozhoduje mezi kopií a přesunem. V3 používá pouze NTFS Move. V4 přidává kontrolu chráněné fronty, aktivních pojistek a výsledků analýzy. Společný kód pro práci s NTFS je v [core/ntfs.py](../app/core/ntfs.py).

### Co audit odhalil

1. **Opakovaný zápis po chybě reportu.** Při simulaci chyby sdílení po úspěšné výměně souboru o velikosti 1 GiB došlo ke dvěma voláním přepisu. Opravená verze zaznamená chybu reportu. Pro chyby Windows 32 a 33 test ověřil jedno volání, započtení 1 GiB a žádný další pokus.
2. **Příliš široká podmínka náhradního přesunu V2.** Kontrolu svazku jsme oddělili od kopírování. Když ověření svazku selže s chybou přístupu 5, nespustí se kopie ani přesun. Při chybě samotné kopie V2 nejdřív odečte už zapsané bajty a zaokrouhlí potřebný prostor na celé clustery.

## Výsledky finální sestavy

| Zkouška | Výsledek |
|---|---|
| Regresní testy balíčku Pythonu | 627 z 627 |
| Stejné testy samostatného skriptu | 627 z 627 |
| Samostatné importy a kontrola názvů | 66 z 66 |
| Veřejné metody WebView proti etapě 6 | 74 shodných signatur |
| Rozhodnutí o použité metodě proti etapě 6 | 176 shod ze 176 |
| WebView2 | 480 kontrol, shodné HTML |
| Oznamovací oblast Windows | Skrytí, pauza, pokračování, obnovení okna a ukončení prošly |
| Simulovaná teplota při skutečném čtení | Pauza při 70 °C, čekání při 61 °C, pokračování při 60 °C |
| Testy na virtuálním NTFS | 13 scénářů pro každou variantu, bez chyby |

## Co jsme skutečně zapsali na NTFS

Pro každou variantu vznikl samostatný dynamický virtuální disk VHDX o kapacitě 1,5 GiB s clustery 4 KiB. Po testech se oba odpojily a jejich soubory byly odstraněny.

- **V1 a datová větev V2** nahradily testovací soubory. Kontroly porovnaly SHA-256, velikost, čas posledního zápisu a přístupová oprávnění. Identifikátor souboru se podle očekávání změnil.
- **V2 s pevným odkazem a V3** přesunuly clustery při zachování identity souboru, obsahu a vazeb. Test porovnal rozložení clusterů před operací a po ní.
- **V4** bez dostupných údajů SMART zastavila operaci před zápisem. Při simulovaných hodnotách SMART proběhly skutečné přesuny NTFS v běžném, blokovém a plném režimu. Při plném přesunu souboru o velikosti 8 MiB kontrola ověřila 2 048 clusterů.
- **Selektivní přesun** změnil pouze určených 512 clusterů, tedy 2 MiB z 8 MiB. Test přerušení navázal po 256 clusterech a dokončil zbývajících 7 MiB.
- **Fronta po restartu** vynechala soubor otevřený pro zápis a soubor nahrazený jiným se stejnou velikostí a časem. Po uvolnění zámku zpracovala původně zamčený soubor. Již hotovou položku znovu nepřesunula.

## Omezení

Testy ověřují práci se soubory a logickými clustery NTFS. Fyzické umístění dat v NAND řídí firmware SSD. Neměřili jsme opotřebení, výpadek napájení ani dlouhodobý přínos obnovy. Na běžícím systémovém svazku jsme obnovu nespouštěli. Testy souborových operací proběhly přes Python. U nepodepsaného EXE jsme ověřili obsah balíčku, spuštění a ukončení v režimu kontroly aktualizace.

[Postup sestavení a testování](BUILD_12.md) · [Přehled všech etap](BASELINE_14.md)
