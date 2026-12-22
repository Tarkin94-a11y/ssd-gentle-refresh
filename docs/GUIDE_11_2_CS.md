# V4 Full krok za krokem


Jak připravit obnovu všech způsobilých souborů včetně těch, které se čtou rychle. Snímky ukazují skutečné rozhraní s modelovými daty na disku D:\.
Před zápisem měj ověřenou zálohu na jiném zařízení. Začni malou zkušební složkou. Přesuny na živém C:\ mají rizika i se zapnutými ochranami. Tato verze na něm neprošla reálným testem zápisu.


## 01   Zvol rozsah pod V4

- Spusť aplikaci jako správce, zvol **Pro → Scan (čtení)** a vyber cílovou složku nebo místní svazek NTFS. V4 vyžaduje jednoznačně identifikovaný fyzický disk. V SSD Lab vypni případný výběr jednotlivých bloků.

- Klikni na **V4 → Kompletní · všechny způsobilé soubory**. Výchozí volba Selektivní vybírá pomalé soubory. V kompletním režimu AVG, P5 ani Anti-jitter nerozhodují o zařazení do fronty.

- V sekci **Měření a limit zápisů** zkontroluj minimální velikost. Na obrázku je 8 MiB. Hodnota 0 zahrne i menší neprázdné soubory a může výrazně prodloužit analýzu. Kontrola SHA-256 vyžaduje čtení i po vypnutí zobrazení rychlostí.

- Dole klikni na **Analyzovat kompletní obnovu**. Samostatné tlačítko „Scan všech souborů · jen čtení“ slouží k diagnostice a frontu pro V4 nevytváří.

![V4 Full · full](../assets/screenshots/v11.2/cs/full.png)




## 02   Prověř frontu


Na svazku je obsazeno 360 GiB. Analýza připravila 843 souborů o velikosti 94 GiB. Dokončení analýzy neznamená přečtení všech 360 GiB. Velikost vynechaných složek nemusí být známá.


Přes **Zobrazit soubory** otevři Frontu a zruš výběr nepotřebných položek. Potom vlevo zvol **Refresh (obnova)**. Pokud chceš výběr ponechat celý, klikni rovnou na **Přejít na Refresh**. Obě cesty vyžadují další potvrzení.


Výluky V4, OneDrive, historie a aktivní filtry zůstávají platné. Při neúplné chráněné analýze zkontroluj Výstup operací a zkus užší složku.

![V4 Full · queue](../assets/screenshots/v11.2/cs/queue.png)




## 03   Když limit nestačí


Klikni na **Zkontrolovat V4 Full**. V tomto příkladu se má přesunout přibližně 94 GiB a limit je 80 GiB. Start zůstane zamčený i po potvrzení zálohy.


Zmenši výběr ve Frontě nebo zvol **Upravit limit** a po zvážení objemu zápisů nastav nový rozpočet. Kontrolu spusť znovu. Odhad zaokrouhluje velikosti na clustery NTFS. Skutečné zápisy do NAND se mohou lišit.


Pokud je zjištěna údržba Windows nebo její stav nelze ověřit, počkej a zopakuj kontrolu. Při chybách SMART se nejdřív věnuj záloze a diagnostice.

![V4 Full · over](../assets/screenshots/v11.2/cs/over.png)




## 04   Potvrď zápis


Znovu zkontroluj cestu, číslo disku, objem, SMART a teplotu. Příklad ukazuje stejnou frontu s limitem 120 GiB. Volba **Jen diagnostika** blokuje zápisy.


Teprve pokud máš skutečně ověřenou zálohu, zaškrtni příslušnou volbu a klikni na **Spustit V4 Full**. Potvrzení je jednorázové a platí pět minut.


V4 používá NTFS Move, kontrolu mapy clusterů, SHA-256 a teplotní pojistku 70 °C. Soubor, jehož obsah se od analýzy změnil, se nemá přesunout. Kontrola procesů údržby je orientační.

![V4 Full · confirm](../assets/screenshots/v11.2/cs/confirm.png)




## 05   Přečti výsledek


Porovnej vybraný objem se skutečně obnovenými daty a zkontroluj chyby, přeskočené položky a neověřené přesuny ve Výstupu operací. Přesun clusterů NTFS nepotvrzuje fyzický přepis všech buněk SSD ani zrychlení každého souboru.


Po zastavení, změně cíle, rozsahu, minimální velikosti, bloku nebo vypršení platnosti fronty po 72 hodinách spusť novou analýzu. Po návratu do aplikace znovu výslovně zvol V4 Full. Fronty selektivní a kompletní obnovy nejsou zaměnitelné.

[Scan všech souborů](SCAN_11_1_2_CS.md) · [Čtení oddílu](SCAN_11_1_1_CS.md)
