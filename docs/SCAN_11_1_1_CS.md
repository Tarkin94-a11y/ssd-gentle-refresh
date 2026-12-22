# SSD Gentle Refresh 11.1.1 · lokální oprava v11.1

Pro souběžné zkoušení ponech přenosný režim. Složka je oddělená od v11.1 a její historie, nastavení i fronty. Používá původní rozhraní Pro a EZ.

## Co měří běžný Scan

Spustit Scan měří rychlost souborů splňujících filtry. Během průchodu není předem známý součet jejich velikostí. Ukazatel proto zobrazuje změřený objem a u kořene jednotky i poměr vůči obsazenému prostoru při startu. Po dokončení nedoplňuje chybějící procenta do 100 %. Poměr nevyjadřuje pokrytí sektorů. Přeskočená čtení nejsou součástí změřených bajtů. Přesné procento zůstává u známé fronty a u čtení LBA.

Výstup operací rozlišuje systémové složky, OneDrive, přesměrované složky, rezervované soubory, minimum velikosti, cloud, nepodporované atributy, hardlinky, další filtry a neúspěšné pokusy. Vypíše jen zachycené důvody. Velikost vynechaných adresářů nezjišťuje. Součet výluk se nemusí rovnat neproměřenému prostoru. Nové záznamy používají V1 Replace místo historického označení v6. U V2 se přepis může uvádět jako dílčí operace V1.

## Všechny logické bloky pouze na C:

1. Spusť EXE jako správce. Zvol Pro a jako cíl nastav C:\ bez podsložky.
2. Otevři SSD Lab → Latence a LBA → Celý oddíl. Rozsah je pevně 100 %, velikost bloku lze nechat na Auto.
3. Vyber Číst oddíl. Ověř v potvrzení písmeno jednotky, číslo disku a kapacitu. Pokud se neshodují, čtení nepotvrzuj.
4. Výsledek se zobrazuje v mapě latencí. LBA jsou relativní k začátku oddílu. Tento režim nevytváří ani nepřepisuje frontu. Výsledek oddílu je dočasný a nevstupuje do historie fyzického disku. Po přerušení začíná nový test od začátku.

Čte se celý logický rozsah včetně volného místa a systémových oblastí. Nejde o kontrolu integrity všech souborů, stažení cloudových dat ani přímé měření všech buněk NAND. Podporovaný je jediný souvislý rozsah na jednom fyzickém disku. Test se zastaví při chybě čtení, zjištěném vážném SMART varování nebo zjištěné teplotě alespoň 70 °C. Nevypínej bezpečnostní ochrany, pokud Windows přístup odmítne.

## Celý fyzický disk

Celý disk → Full 100% zahrnuje i další oddíly téhož zařízení. Po přepnutí z Celého oddílu je z bezpečnostních důvodů znovu nastaven Quick 0,25 %. Full Refresh je odlišná funkce souborové obnovy. Pro LBA test ji nezapínej.

## Ověření

385 testů Pythonu a 405 kontrol WebView2. Ověřeny simulované adresy, délka posledního bloku, odmítnutí překročení hranice, příklad 27,78 / 182,50 GiB a původní přepínače. Bez skutečného čtení celého systémového oddílu. Lokální sestavení není podepsáno Authenticode.
