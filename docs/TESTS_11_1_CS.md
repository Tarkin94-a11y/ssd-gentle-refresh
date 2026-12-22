# Ověření v11.1

- Prošlo 380 testů Pythonu včetně 17 testů aktualizací v test_self_update.py a 400 kontrol WebView2.
- Ve vyhrazeném adresáři se vytvořily a znovu nastavily dvě testovací zkratky. Jejich cílem byla stálá kopie. Skutečná plocha a nabídka Start zůstaly beze změny.
- Sestavenou v11.1 ověřil test výměny lokální kopie v11.0. Při simulované chybě startu se obsah souboru vrátil na původní hodnotu.
- Při zkoušce automatické instalace testovací předchozí verze použila připravený místní soubor a simulovaná metadata. Ověřilo se vytvoření stálé kopie, předání pomocníkovi, výměna, skrytý start, zachování nastavení a zálohy. Samostatný test ověřil otevření okna v11.1 po restartu.
- Před vydáním se testovalo bez veřejného stažení v11.1 a bez obnovy uživatelských souborů. Snímky používají simulovaná data.
