# SSD Gentle Refresh 13.0.1 · Průvodce obnovou

Průvodce nahrazuje EZ. Při prvním spuštění se otevře automaticky. Pokud máš uložený režim Pro, přepni se nahoře na Průvodce. Ukázkové snímky používají simulovaná data.

## 1. Cíl

![Výběr cíle](v13/start13.png)

Vyber svazek nebo konkrétní složku. U her zkontroluj knihovnu a filtr archivů. Před obnovou zavři hru i launcher. Quick Scan změří jen vzorek. Pro sestavení fronty obnovy spusť běžný Scan.

Pro svazek s běžícími Windows zvolí průvodce V4 s pevnými ochranami. Obnova vyžaduje správce. Na datovém disku je výchozí V1. Pro selektivní přesun na podporovaném NTFS lze se správcovskými právy použít V3. V2 a ruční nastavení najdeš v Pro.

## 2. Měření

![Průběh měření](v13/scan13.png)

Zkontroluj práh rychlosti. Pokud je k dispozici platná kalibrace z dřívějšího měření, může ji průvodce použít. Jinak vychází z profilu disku, například 3500 MB/s pro Gen5 ×4. Před každým Scanem se nové měření pro stanovení prahu nespouští. Podrobnosti najdeš v [návodu ke kalibraci](GUIDE_12_CS.md).

Při zátěži dej pauzu. Po zastavení spusť nový úplný Scan. Sleduj skutečně přečtené bajty. Dokončení znamená zpracování způsobilých souborů. Pokrytí ovlivňují výluky, přístupová práva i minimální velikost.

## 3. Doporučení

![Výběr podle výsledku](v13/advice13.png)

Graf ukazuje nejnižší průměrnou rychlost souboru v každé skupině podle pořadí měření. Oranžová označuje propad pod práh, šedá chybějící vzorek. Mapu podle LBA najdeš v Pro.

Porovnej odhad zápisu pro Doporučené a Všechny pomalé. Přednost mají opakované propady. Pokud není co doporučit, zkontroluj teplotu a zátěž a měření později zopakuj. Výběrem skupiny jen připravíš plán. Jednotlivé soubory vybereš v Pro. Po změně fronty zopakuj Scan.

## 4. Obnova

![Kontrola plánu](v13/review13.png)

Ověř cestu, metodu, počet souborů a odhad zápisů vzhledem k limitu 120 GiB. Důležité soubory nejdřív samostatně zazálohuj a teprve poté potvrď zálohu. Režim Jen diagnostika i bezpečnostní kontroly mohou zápis zablokovat. Nejdříve vyřeš příčinu. U systémového disku si projdi [kontroly Windows a volitelný bod obnovení](GUIDE_11_3_CS.md). Bod obnovení nezaručuje návrat osobních souborů.

## 5. Výsledek

![Souhrn obnovy](v13/outcome13.png)

Zkontroluj počty obnovených a přeskočených souborů, chyby i případná upozornění na integritu. Před opakováním zjisti příčinu chyb. V Pro přeměř obnovené soubory při podobné zátěži a porovnej [rozdílovou mapu](GUIDE_12_CS.md).

## Vánoční motiv

Klikni na stromek vedle přepínače světlého a tmavého vzhledu. Funguje v obou režimech. V prosinci se výzdoba zapne automaticky, uložená ruční volba má přednost. Barvy grafů a varování zůstávají stejné.

Na vánočním řetězu se každých 0,8 sekundy střídají liché a sudé žárovky. Výzdobu přepneš stromkem v záhlaví. Pokud prohlížeč hlásí omezení pohybu, světýlka svítí trvale. Měření, prahy a metody obnovy zůstávají stejné.
