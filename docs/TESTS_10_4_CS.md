# SSD Gentle Refresh 10.4 · ověření sestavení

Na Windows x64 s Pythonem 3.13 prošlo 360 testů Pythonu a 376 kontrol rozhraní WebView2 se simulovaným backendem. Příkazy k opakování jsou v README.

- V dočasné knihovně se sedmi soubory byly vybrány dvě složky a jedna jejich podsložka. Běžný Scan našel dva očekávané archivy. Quick Scan rozpoznal dva způsobilé soubory a přečetl vzorek.
- Po opětovném načtení fronty program odmítl obnovu se změněným filtrem i s odlišným seznamem složek. V1 se shodným výběrem nahradila pouze soubory Textures.pak a world.BA2. Obsah všech sedmi souborů zůstal podle SHA-256 shodný.
- Testy pokryly výluky, vnořené složky, odlišné svazky, kontrolu procesů a změny nastavení. Neproběhlo testování všech kombinací her a klientů ani obnova živého systému.
- Izolovaná kopie EXE otevřela okno pod standardním účtem a po zavření skončila s kódem 0. Hlavní modul EXE odpovídá kompilaci přiloženého zdroje. Sestavení nemá podpis Authenticode.

SHA-256 EXE ff783651377621719105caea004a3e41fa91cb9e3202247b17eae6695b015f3b
