# Úpravy rozhraní v14

Zdrojové soubory jsou v [app/ui](../app/ui). Skript ve složce `src` se vytváří automaticky. Všechny části rozhraní jsou součástí jednoho přenosného EXE.

| Co chceš upravit | Kam sáhnout |
|---|---|
| Rozložení okna a pořadí souborů | [index.html](../app/ui/index.html) |
| Barvy, styly, rozměry, animace | [css](../app/ui/css) |
| Průvodce a Pro | [wizard.js](../app/ui/js/wizard.js), [pro.js](../app/ui/js/pro.js) |
| Fronta, graf a heatmapa | [queue.js](../app/ui/js/queue.js), [graph.js](../app/ui/js/graph.js), [heatmap.js](../app/ui/js/heatmap.js) |
| Překlady | [cs.json](../app/ui/translations/cs.json), [en.json](../app/ui/translations/en.json) |
| Nápověda | [česky](../app/ui/translations/help.cs.html), [anglicky](../app/ui/translations/help.en.html) |
| Ikona u hodin | [tray.py](../app/ui/tray.py) |

Nový soubor CSS nebo JS zařaď v `index.html` právě jednou do příslušného bloku. Příkladem je `/* @include js/queue.js */`. Pořadí stylů ovlivňuje vzhled. JavaScript nadále sdílí společný prostor funkcí. Slovníky načítej první a `startup.js` poslední.

V JavaScriptu použij `t('key')`, případně `t('key', {drive: hodnota})`. V obou slovnících zachovej stejné značky, například `{drive}`. V HTML se při změně jazyka aktualizují prvky s `data-i18n="key"`. Zápis `{{key}}` vloží výchozí český text před načtením uloženého jazyka. Do nápovědy patří pouze prověřené HTML.

Spusť `python tools/assemble.py` a poté `python tools/assemble.py --check`. Po kontrole změn pomocí `git diff -- src` a ověření izolace testů aktualizuj očekávaný SHA-256 v `tests/test_v100.py` podle výstupu sestavení. Kontrolu ponech zapnutou. Poté spusť [regresní testy](BASELINE_14.md) a sestav aplikaci pomocí `build.bat`. Do Gitu patří zdrojové soubory i vygenerovaný skript.
