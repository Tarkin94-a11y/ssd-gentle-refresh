## v13.2.2 · Ověřování dat a bezpečné spuštění úloh

- Panel účinnosti zobrazuje neshodu SHA-256. Opakované ověřování stejného incidentu nepřidává další stejný řádek. Původní záznamy zůstávají zachované.
- Při prázdném sériovém čísle se neztratí příznak nejistého opotřebení ATA. Pokud chybí spolehlivý odhad životnosti, zápis se zablokuje.
- Starý nevyřešený záznam JSONL mimo frontu zastaví APPLY. Zkontroluj uvedený soubor a žurnál. Před obnovou důležitá data zálohuj.
- TRIM před spuštěním znovu ověřuje svazek a fyzické disky. Pokud zvolíš kontrolu WinRE a výsledek nelze potvrdit, před zápisem se úloha zastaví.
- Obnova kontroluje volné místo i identitu adresáře. U dlouhých názvů se zkrátí pouze název nové kopie. Původní soubor zůstane beze změny.
- Průvodce rozlišuje varování při nízké životnosti a kritický stav. Při chybějící teplotě nedoporučí práh ze vzorku.
- Další opravy zahrnují průběh skenu, světlý motiv, ukládání profilů, souběh úloh, chybové stavy SQLite, úklid aktualizací a soupis knihoven.

EXE není digitálně podepsané. Ověření vydavatele přes Authenticode zůstává vypnuté. SHA-256 slouží ke kontrole shody souboru.

## Ověření

Prošlo 563 regresních testů a 452 kontrol WebView2. Na izolovaných kopiích prošlo spuštění EXE a aktualizace z verze 13.2.1 včetně zachování zkušebního záznamu. TRIM a přesuny na disku byly simulované. Živý systémový disk nebyl obnoven.

PyInstaller upozornil na dva chybějící moduly pycparser.lextab a pycparser.yacctab. Test spuštění EXE i test aktualizace proběhly úspěšně.

SHA-256 EXE

1891828407f807fd947bbf23cd73b956d9ebcf1cbbb5ac55771dc838a15304a7
