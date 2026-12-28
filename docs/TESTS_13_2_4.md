## v13.2.4 · Kontrola historie a aliasů svazků

- Přehledy metod a výsledky opakovaných měření vynechají záznamy obsahující NaN, Infinity, −Infinity i čísla mimo rozsah konečných hodnot. Počítadlo vadných řádků započítá každý dotčený řádek jednou. Původní data v databázi zůstávají zachována.
- Pokud chybí soubor na jednotce SUBST, kontrola starého záznamu JSONL porovná identitu svazku a podle potřeby ověří kořen jednotky. Alias stejného svazku dál podléhá kontrole před zápisem.
- Tlačítka a potvrzovací dialog v češtině i angličtině popisují archivaci historie JSONL. Záloha zůstává ve stejné složce. Historie SQLite se nemění.
- PowerShell odděluje běžný výstup a chybové hlášení. Každý proud se dekóduje samostatně s podporou české znakové sady OEM.

EXE není digitálně podepsané. Bez důvěryhodného otisku certifikátu vydavatele aplikace instalaci aktualizací nadále blokuje. Stažení a kontrola SHA-256 zůstávají dostupné.

## Ověření

Prošlo 581 regresních testů a 454 kontrol WebView2. Na shodných datech ve verzi 13.2.3 prošly do výsledků hodnoty NaN a Infinity. Verze 13.2.4 vynechala oba řádky a zaznamenala dvě chyby. Test aliasu SUBST použil simulované mapování. U skutečné chybějící cesty Windows vrátily GUID svazku a prázdnou výslednou cestu. Test kombinoval UTF-8 a OEM 852. EXE se spustilo v diagnostickém režimu nad dočasnou databází 13.2.3 a zachovalo testovací záznam. TRIM ani obnova skutečného disku neproběhly.

PyInstaller upozornil na chybějící moduly pycparser.lextab a pycparser.yacctab. Kontrola spuštění EXE prošla.

SHA-256 EXE

9fc5eb6e537cd10a0a793036006d8a0d2947181bcc9f896cd04f031831204564

SHA-256 Python

4f1f4cf3f8eb183dd0186a0d10955a2abea94d2bdf32b051bf17076512840178
