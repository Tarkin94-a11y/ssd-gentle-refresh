# Ověření v11.0 před vydáním

Testovaná varianta kombinuje nový levý panel s pracovní plochou v10.4. Příkazy pro opakování jsou v [českém README](../README_CS.md).

| Kontrola | Výsledek |
| --- | --- |
| Python na Windows | 363 úspěšných testů v 12 sadách včetně uložení rozbalených skupin |
| WebView2 | 394 úspěšných kontrol včetně voleb V1–V4, EZ/Pro, záložek a tlačítka Aktualizace |
| Rozložení v Edge | Při šířkách 1020, 1120 a 1280 px se horní lišta v češtině i angličtině vešla bez vodorovného přetečení |
| Kontrola aktualizací | Simulovaná novější verze v11.1 se zobrazila po kliknutí. Skutečné API GitHubu vrátilo v10.4 a aplikace ji správně neoznačila za novější |
| Lokální EXE | Izolovaná kopie vytvořila okno a po zavření skončila s návratovým kódem 0 |

Kontrola metadat neověřuje distribuci budoucího vydání v11.0. Při této úpravě rozhraní neproběhla obnova uživatelských dat ani živého systémového disku. Testy rozhraní využívají simulované odpovědi a nenahrazují zkoušky na konkrétním SSD.
