# SSD Gentle Refresh 10.2 · ověření lokálního sestavení

Výchozí verze 10.1, commit 9b29093. Windows x64, Python 3.13, WebView2. Ověřený hlavní modul zabalený v EXE odpovídá kompilaci přiloženého zdroje. Spuštění skryté kopie bez správce a zavření okna skončilo návratovým kódem 0. Kontrolní součet slouží k porovnání souborů. Sestavení nemá podpis Authenticode.

- SHA-256 zdroje `b8663fe7901219fc77fa9f0f05cd5dfe305098cd723a463b7c44cd10a65e0e53`
- SHA-256 EXE `6b365dfc0bc4e4ee129313b128d8c1496cc2c038e45931cac66a5219acc51967`

## Automatické kontroly

| Soubor | Úspěch |
|---|---:|
| test_v100.py | 142/142 |
| test_move_100.py | 37/37 |
| test_hybrid_100.py | 30/30 |
| test_v4.py | 20/20 |
| test_compat.py | 21/21 |
| test_fix11.py | 10/10 |
| test_updates.py | 17/17 |
| test_audit100.py | 30/30 |
| test_diagnostics.py | 18/18 |
| test_analytics.py | 25/25 |
| Python celkem | 350/350 |
| WebView2 se simulovaným rozhraním | 335/335 |

Příkazy k opakování jsou v README. Statická kontrola Ruff pro zdroj a test_analytics.py prošla s výběrem F, E9, B, PLE. Kontrola git diff --check prošla. Test ACL potřeboval běžný uživatelský režim mimo omezený sandbox.

## Integrace

Na novém odděleném 1,5GiB VHDX NTFS s 4KiB clustery jsme ověřili přepisy a přesuny V1–V4, pevné odkazy, zámky, limity, navázání a záměnu souboru mezi Scanem a obnovou. Nové scénáře zahrnuly tyto výsledky.

- Vzorky zařízení 0,25 %, 2 % a 10 % přesně odpovídaly plánovanému objemu po zaokrouhlení na sektory. Verze fronty zůstala zachována.
- Po řízeném přerušení po 1 MiB a vytvoření nové instance backendu se Full dokončil. Celkem 1 536 bloků po 1 MiB, žádné dvojí započítání.
- Soubor nalezený podle LBA odpovídal testovací cestě. Proběhla tři kontrolní čtení offsetu. Test ověřil přiřazení do věkové skupiny, souhrn metod a návrh rozpočtu.
- V herní složce se do fronty dostal archiv. Mod a soubor s příponou .sav zůstaly vynechané. Simulovaný aktivní klient zabránil spuštění obnovy. Pro nový soubor byl ověřen filtr 90 dní a vznik kontrol po 30, 90 a 180 dnech.
- Quick Scan souborů změřil vzorek bez změny fronty. Připojení testovací jednotky vrátilo NTFS a 4 096 B na cluster. VHDX se odpojil.
- Samostatný dotaz na systémová metadata počítače přečetl generace Gen5 ×4 a Gen4 ×4. Přepínače byly testovány i s umělými hodnotami Gen3, SATA a neznámým připojením.

## Meze ověření

Úspěšné scénáře V4 simulovaly zdravý SMART. Pro dlouhodobé úlohy byl simulován čas. Vyhledání her v každé reálné kombinaci klientů a spolehlivost detekce všech běžících her nejsou ověřené. VHDX nesimuluje stárnutí NAND. Neproběhla obnova živého systémového SSD, skutečný restart Windows, test výpadku napájení ani sledování po 180 dní. Výsledky nejsou zárukou bezchybnosti.
