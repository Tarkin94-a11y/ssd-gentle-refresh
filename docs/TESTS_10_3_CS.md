# SSD Gentle Refresh 10.3 · výsledky ověření

Windows x64, Python 3.13 a WebView2. Prošlo všech 352 testů Pythonu v deseti sadách a 363 kontrol rozhraní se simulovaným backendem. Příkazy jsou v README.

- Skutečná telemetrie a zachycení konfigurace před spuštěním Scanu. Systémový svazek Gen5 ×4 zvolil 3500 MB/s s V4, datový na stejném disku 3500 s V1 a další SSD Gen4 ×4 zvolilo 2500 s V1.
- Simulovaná podsložka na Gen5 ×4 dala 3500 MB/s v obou režimech. Změna cíle před ověřením zablokovala start běžného Scanu. Testy pokryly pomalejší linky, chybějící údaje a USB.
- Testy aktualizátoru zahrnují poškozený obsah, velikost, cizí repozitář, místní cestu, zónu internetu, opakované ověření na disku a zákaz přepisu.
- EXE obsahuje šest velikostí ikony. Skryté okno izolované kopie pod standardním účtem odpovídalo, mělo nastavenou ikonu a po zavření procesy skončily.

Samostatný test obnovy na živém systémovém SSD ani průchod na počítači s hlášenou chybou OneDrivu neproběhly. Příčina odmítnutí ve Windows zůstává nepotvrzená. EXE nemá podpis Authenticode.

SHA-256 EXE 73938f9c77fc159fc017da06b13cdebb948c21f46e69a9ed9d91c4733e2a022c
