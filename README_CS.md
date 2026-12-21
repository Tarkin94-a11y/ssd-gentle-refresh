<p align="center">
  <img src="assets/logo.png" alt="SSD Gentle Refresh logo" width="128" />
</p>

<h1 align="center">SSD Gentle Refresh</h1>

<p align="center">
  <strong>Selektivní obnova studených dat na NVMe / SATA / USB SSD pro Windows 10/11</strong><br />
  Změř čtení souborů, vyber pomalá data a porovnej výsledky před obnovou a po ní.
</p>

<p align="center">
  <a href="README.md">English README</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/TECHNICAL_SPEC_CS.txt">Technická specifikace</a> ·
  <a href="SECURITY.md">Bezpečnost</a>
</p>

<p align="center">
  <img alt="Verze" src="https://img.shields.io/badge/verze-9.19.9_WebView-0ea5e9" />
  <img alt="Platforma" src="https://img.shields.io/badge/platforma-Windows_10%2F11_x64-0078d4" />
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab" />
  <img alt="Offline" src="https://img.shields.io/badge/síť-offline_by_default-10b981" />
  <img alt="Licence" src="https://img.shields.io/badge/licence-MIT-green" />
  <a href="https://ko-fi.com/tarkin94"><img alt="Ko-fi" src="https://img.shields.io/badge/Ko--fi-Podpořit-ff5e5b?logo=ko-fi&logoColor=white" /></a>
  <a href="https://paypal.me/Tarkin94"><img alt="PayPal" src="https://img.shields.io/badge/PayPal-Podpořit-00457C?logo=paypal&logoColor=white" /></a>
</p>

---

## První použití

**Začni Scanem.** Projde vybraný disk nebo složku bez přepisování měřených souborů. Aplikace může ukládat nastavení, historii a frontu. Volba **Jen diagnostika** blokuje Refresh i TRIM.

1. Vyber cílovou složku a spusť **Scan**. Pro první pokus stačí malá složka se zálohovanými daty.
2. V grafu a heatmapě zkontroluj průměrnou rychlost (AVG) a pátý percentil (P5). Nízké P5 upozorňuje na pomalé části souboru. Zopakuj měření při menší zátěži.
3. Vyber doporučené soubory nebo všechny pomalé položky. Před potvrzením **Refresh** zkontroluj metodu, seznam souborů a limit zápisu v GiB.
4. Výsledek porovnej s pozdějším Scanem. Krátce po zápisu může rychlost ovlivnit mezipaměť SSD.

**Před obnovou zálohuj důležitá data.** Při chybách čtení nebo varování SMART nejdřív zajisti data a prověř disk. Full Refresh vynechá měření rychlosti a může výrazně zvýšit zápisy.

## Výběr metody

V režimu **EZ** aplikace rozpozná svazek Windows a zvolí V4 pro systém, V1 pro data nebo odpovídající metodu datové fronty. V režimu **Pro** výběr metody nastaví přepínače. U V1–V3 je můžeš upravit. V4 ochrany uzamkne.

| Metoda | Co udělá | Na co dát pozor |
|---|---|---|
| **V1 · Bezpečný přepis** | Vytvoří dočasnou kopii, ověří SHA-256 a vymění soubor přes ReplaceFileW. | Vyžaduje místo na kopii. Před smazáním zálohy ověřuje obsah a metadata. |
| **V2 · Systémový hybrid** | Podle cesty a počtu pevných odkazů vybere V1 nebo NTFS Move. | Když Move není dostupný, systémové položky nepřepne na V1. Pro běžná data lze zapnout náhradní Move. |
| **V3 · Čistý NTFS Move** | Přesouvá clustery na stejném svazku bez pomocné kopie. | Vyžaduje správce a místní NTFS. Ověření SHA je ve výchozím nastavení zapnuté. |
| **V4 · System Safe** | Vyžaduje dokončený chráněný Scan stejného svazku a používá Move s pevnými ochranami. | Samostatný audit V4 ještě neproběhl. Na živém systému zůstávají některé soubory nedostupné. |

## Změny ve verzi 9.19.9

- **Přesuny V2–V4** kontrolují identitu souboru a svazku i zbývající limit před každým požadavkem. Potvrzená neshoda SHA nebo závažná chyba čtení zastaví další zápisy i automatický TRIM.
- **V3** standardně zopakuje dočasně zamčené soubory, upřednostní souvislé místo a ověří cílové clustery. Všechny tři volby můžeš přepnout. Report uvádí počet fragmentů před přesunem a po něm.
- **Po přerušení** aplikace porovná identitu, vstupní SHA a aktuální mapu NTFS. Pokud odpovídají, pokračuje zbývajícími rozsahy. U staré fronty bez ID souborů spusť nový Scan.
- **Čeká na ověření** znamená, že přesun již proběhl. V SSD Lab použij **Dokončit ověření** pro kontrolu obsahu bez dalšího přesunu.

Limit zápisu sleduje logický objem operací aplikace. Ověření clusterů se vztahuje k umístění v NTFS. Fyzické umístění v NAND řídí SSD. Samotné zpomalení souboru neprokazuje degradaci paměti.

## Instalace a sestavení

Windows 10/11 x64, WebView2 Runtime a pro spuštění ze zdroje Python 3.11+. [Vydání ke stažení](../../releases) mohou mít jinou verzi než větev main. Pro verzi 9.19.9 použij zdroj z této větve nebo odpovídající vydání.

V kořeni projektu spusť v PowerShellu

~~~powershell
python -m pip install -r requirements.txt
pythonw .\src\ssd_gentle_refresh_v9.19.9_webview.py
~~~

Soubor **build.bat** sestaví **dist/SSDGentleRefresh_v9.19.9.exe**. Kontrola aktualizací v SSD Lab používá na vyžádání přihlášené GitHub CLI. Podrobnosti najdeš v [zásadách zabezpečení](SECURITY.md).

## Rozsah ověření

Ve Windows prošlo 142 regresních testů, 30 scénářů V2, 37 scénářů V3 a 297 kontrol rozhraní. Testy pracovaly se skutečnými dočasnými soubory, zámky a mapami NTFS. Požadavky na přesun clusterů byly simulované. Ověření skutečného přesunu na izolovaném NTFS svazku a samostatný audit V4 zbývají.

Testy spouštěj v tomto pořadí z kořene projektu

~~~powershell
python -X utf8 tests/test_v9199.py
python -X utf8 tests/test_hybrid_9199.py
python -X utf8 tests/test_move_9199.py
python -X utf8 tests/test_ui_9199.py
~~~

## Screenshoty

| Režim Pro (`EN`, graf měření) | Záložka Heatmapa (`CS`) | Nastavení SSD Lab (`CS`) |
| :---: | :---: | :---: |
| ![Pro Mode Screenshot](assets/screenshot_en_pro.png) | ![Heatmap Screenshot](assets/screenshot_heatmap.png) | ![SSD Lab Settings](assets/screenshot_ssdlab_settings.png) |

| Instantní S.M.A.R.T. tooltip | Historie a SMART (`EN`) | Režim EZ (`CS`, tmavý motiv) |
| :---: | :---: | :---: |
| ![SMART Popover Screenshot](assets/screenshot_smart_popover.png) | ![SSD Lab History](assets/screenshot_ssdlab_history.png) | ![EZ Mode Screenshot](assets/screenshot_cs_ez.png) |

| Scan | Refresh | GitHub |
| :---: | :---: | :---: |
| ![Scan](assets/screenshot_recommendations.png) | ![Refresh](assets/screenshot_results.png) | ![GitHub](assets/screenshot_updates.png) |

Snímky pocházejí ze starší verze a používají simulovaná data.

## Jak projekt podpořit

Pokud ti **SSD Gentle Refresh** pomohl nebo ušetřil čas:
- **Můžeš mě podpořit na [Ko-fi](https://ko-fi.com/tarkin94)** (0 % poplatek platformy) nebo přes **[PayPal.me](https://paypal.me/Tarkin94)** (dobrovolný jednorázový příspěvek):
  <br />
  <a href="https://ko-fi.com/tarkin94"><img src="https://img.shields.io/badge/Podpořit_na-Ko--fi-ff5e5b?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Podpořit na Ko-fi" /></a>
  <a href="https://paypal.me/Tarkin94"><img src="https://img.shields.io/badge/Podpořit_přes-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Podpořit přes PayPal" /></a>
- Dej repozitáři hvězdičku ⭐ a poděl se o zpětnou vazbu v [Issues](../../issues).

---

## Licence

Šířeno pod licencí [MIT](LICENSE) — Copyright (c) 2026 **Tarkin94-a11y**.
Software je poskytován *„tak jak je“* bez jakékoli záruky.
