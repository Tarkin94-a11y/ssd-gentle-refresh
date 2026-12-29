# SSD Gentle Refresh 15.0.1 • První měření

**v15.0.1** Tabulka ukazuje nejvýše 100 souborů. Do výběru se zahrnou všechny odpovídající položky fronty včetně těch mimo náhled. Při neúplné mapě nebo změně cíle aplikace výběr neuloží. Po obnově spusť nový sken. V grafu se pohybuj šipkami, klávesami Home a End.

Stáhni EXE a soubor .sha256 ze stejného vydání. V PowerShellu porovnej výstup příkazu `Get-FileHash .\SSDGentleRefresh_v15.0.1.exe` s kontrolním součtem. EXE není podepsané. Ochrany Windows nech zapnuté.

## 1. Přehled a Sken

Po prvním spuštění bez uložených předvoleb se otevře režim Pro. V horní liště lze kdykoli zvolit Průvodce. V Přehledu porovnej model, písmeno jednotky a volné místo. Dva oddíly mohou ležet na stejném SSD.

![Přehled s ukázkovými daty](../assets/screenshots/v15.0.1/cs/overview.png)

Pro první zkoušku otevři **Sken**, vyber menší složku a ověř práh rychlosti i minimální velikost. Spusť čtení. Dokončení skenu se vztahuje na zvolený rozsah a filtry. Skutečně přečtený objem posuzuj podle výsledků a pokrytí. V panelu **Hry** lze zúžit měření na herní knihovny a archivy.

## 2. Benchmark a Heatmapa

Benchmark vyžaduje správce a čte fyzický disk včetně dalších oddílů. Vzorek je rychlejší, úplný průchod může trvat hodiny. Pro srovnání si ponech první výsledek jako referenci a v téže relaci zopakuj měření se stejnými parametry a při podobné zátěži.

![Benchmark s ukázkovými daty](../assets/screenshots/v15.0.1/cs/benchmark.png)

Klikni na pomalou oblast. Pokud má aplikace platnou mapu z odpovídajícího skenu NTFS, zobrazí až 100 překrývajících se souborů podle velikosti překryvu. Při změně rozložení disku nebo po obnově zopakuj sken. Prázdný seznam nedokazuje, že v oblasti nejsou data. V **Heatmapě** zkontroluj rozsah měření. Jeden propad rychlosti sám o sobě neprokazuje degradaci.

## 3. Obnova, Historie a Nastavení

Volba souborů z oblasti po potvrzení omezí výběr ve stávající frontě. Nezačne zapisovat. V panelu **Obnova** ověř cíl, soubory, metodu V1–V4 a limit zápisu. Při neshodě cíle s frontou proveď nový sken správné složky. Pro test GUI zde skonči. Skutečná obnova mění data na disku. Nejdřív si udělej zálohu.

V **Historii** porovnej běhy. Po obnově ověř rychlost opakovaným měřením s odstupem. V **Nastavení** najdeš předvolby SSD Lab a aktualizace. Dokud není nastaven důvěryhodný vydavatel, instalace přímo z aplikace zůstává vypnutá.

## Nedokončené operace

Pokud po přesunu selhala kontrola identity a před přesunem nevznikl otisk SHA-256, nelze zpětně potvrdit shodu. Porovnej soubor s důvěryhodnou zálohou. V panelu Obnova otevři nedokončené operace, zvol **Uzavřít bez ověření** a potvrď. Aplikace pouze uzavře záznam. Soubor se nezmění a nebude označen jako ověřený. Tato možnost se nevztahuje na neshodu SHA-256 ani na chybu mapování.

Při chybě zápisu do žurnálu se operace zastaví. Před opakováním zkontroluj protokol i stav souboru, protože přesun již mohl proběhnout.
