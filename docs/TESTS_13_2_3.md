## v13.2.3 · Fronta APPLY a historie

- Při porovnávání cest se sjednotí velikost písmen, oddělovače i prefix Windows pro dlouhé cesty. Staré záznamy bez identifikátoru svazku na jiném písmenu jednotky se vypíší do logu. Pokud Windows potvrdí, že jde o alias stejného svazku, záznam se dál kontroluje.
- Běžné čekající ověření u odškrtnuté položky zůstane ve frontě a objeví se v logu. Neshoda SHA-256 nebo chyba mapování NTFS zastaví APPLY i u nevybrané položky na stejném svazku. Zkontroluj uvedenou cestu a žurnál.
- Po chybě zápisu se obnoví předchozí výběr, počet položek i verze fronty. Záporná velikost nebo čas změny znamenají neplatnou frontu.
- Statistiky vynechají poškozené záznamy a ohlásí jejich počet. Ověřování používá platné záznamy. Vadný plán se nespustí. Nečitelný žurnál při zápisu dál zastaví úlohu.
- Profily odmítnou neplatné číselné hodnoty a ohlásí chybu ukládání. Limit je 100 profilů. Potvrzené vymazání historie přesune soubor JSONL do zálohy ve stejné složce. Databáze SQLite zůstává zachovaná.
- Opravy zahrnují i Unicode v názvech kopií, kontrolu GUID při obnově, číslování disků ATA, filtrování SUBST, měření času pauzy, zámek kalibrace a české popisky.

EXE není digitálně podepsané. Chybí důvěryhodný otisk certifikátu vydavatele. Verze 13.2.3 proto blokuje instalaci aktualizací z aplikace včetně instalace při ukončení. Stažení a porovnání SHA-256 zůstává dostupné. Samotný kontrolní součet nepotvrzuje totožnost vydavatele.

## Ověření

Prošlo 574 regresních testů a 452 kontrol WebView2. Na dočasných kopiích se ověřil přechod z 13.2.2 na 13.2.3 včetně zachování zkušebního záznamu. Scan přečetl 7 souborů o celkové velikosti 336 MiB. Pro a EZ zobrazily shodnou kalibraci. Prošly také Quick Scan, odhad prahu a přehledy. TRIM a přesuny na disku byly simulované. Živý systémový disk nebyl obnoven.

PyInstaller upozornil na chybějící moduly pycparser.lextab a pycparser.yacctab. Test spuštění sestaveného EXE při aktualizaci prošel. Podpis důvěryhodným produkčním certifikátem nebylo možné otestovat.

SHA-256 EXE

2dbcd823531e6b74935d00888e28f842889d0c355b302d240aa16f445844e51e
