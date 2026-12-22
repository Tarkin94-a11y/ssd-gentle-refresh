# SSD Gentle Refresh v11.3

Windows 10 a 11 x64. Snímky ukazují modelový systémový svazek C: a simulované údaje.

**Aktualizace z v11.1 nebo v11.2** · Jako běžný uživatel otevři Aktualizace → Aktualizovat nyní. Při ruční instalaci stáhni [EXE a odpovídající SHA-256](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v11.3). EXE nemá podpis Authenticode. Před spuštěním porovnej výstup příkazu `Get-FileHash SSDGentleRefresh_v11.3.exe -Algorithm SHA256` se souborem .sha256.

## Co se změnilo

Aplikace se ptá na kontrolu Windows, pokud zvolená složka leží na svazku s běžící instalací Windows. U SSD také rozlišuje odhad opotřebení od hlášené chyby média. Pokud má disk 60 % odhadované životnosti a žádnou další závadu, scan pokračuje s upozorněním.

## 1. Jak nabídku vyzkoušet bez zápisu

1. Spusť SSDGentleRefresh_v11.3.exe jako správce. Ověř v horní liště verzi 11.3. Stávající zástupce může dál spouštět starší verzi.
2. V Pro vyber malou testovací složku na systémovém svazku. Rozhoduje identifikátor svazku Windows, samotné písmeno C nestačí. Jiný oddíl na stejném SSD je samostatný cíl.
3. Pod sekcí Měření a limit zápisů rozbal Ochrana systému Windows. Klikni na Stav ochrany a VSS nebo na Ověřit integritu. Kontrola Windows se týká běžící instalace jako celku, i když vybereš malou složku.
4. Pro náhled nabídky přepni na Refresh a stiskni spouštěcí tlačítko. V nabídce Ochrana systému Windows zvol Zrušit. Tím skončíš před vytvořením bodu i přesunem souborů. Režim Jen diagnostika blokuje Refresh včetně tohoto náhledu.
5. U běžné obnovy V4 nejdřív dokonči chráněný Scan stejného cíle ve stejném rozsahu. Volba Scan všech souborů slouží pouze k diagnostice.

![Panel ochrany Windows a ukázková telemetrie](../assets/screenshots/v11.3/cs/panel.png)

## 2. Před obnovou máš poslední slovo

Také v EZ se před obnovou rozpoznaného systémového svazku objeví nabídka kontrol. Volby v Pro můžeš pro dané spuštění změnit. V nabídce je vytvoření bodu ve výchozím stavu vypnuté. Když ho necháš vypnuté, program o nový bod vůbec nepožádá. Pokračovat k potvrzení otevře další kontrolu vybrané metody. Ochrany Windows se spustí až po konečném potvrzení operace.

![Nabídka před obnovou se zrušenou volbou bodu](../assets/screenshots/v11.3/cs/offer.png)

- SFC a DISM před obnovou jsou ve výchozím stavu zapnuté pro správce. SFC /verifyonly ověří chráněné soubory Windows. DISM /CheckHealth zjistí dříve zaznamenané poškození úložiště komponent. Tato rychlá kontrola sama neprohledává celé úložiště.
- Podrobný DISM /ScanHealth nahradí rychlou kontrolu hlubším průchodem. Platí pro zvolené fáze před i po obnově. Může trvat desítky minut. Aplikace nepoužívá /RestoreHealth ani SFC /scannow.
- Ověření WinRE načte stav prostředí pro obnovení pomocí reagentc /info. Nedostupný nebo nerozpoznaný stav se zaznamená. Kontrola nezkouší start do WinRE. U BitLockeru měj dostupný obnovovací klíč mimo tento disk.
- Při neúspěšné či neověřené zvolené vstupní kontrole SFC nebo DISM aplikace nezačne obnovovat soubory. Vypnutí bodu obnovení na těchto kontrolách nic nemění. Zastavení během systémového příkazu může počkat na dokončení příkazu.
- Po skončení kontrol se znovu ověří svazek a dostupné údaje SMART. U V4 může čerstvě spuštěná údržba Windows dočasně zabránit spuštění. Vyčkej na její dokončení.

## 3. Bod obnovení je dobrovolný

Pokud volbu zapneš, aplikace požádá Windows o bod s jedinečným názvem. Porovná seznam před a po vytvoření a přijme pouze nové číslo se shodným popisem. Při běžném dokončení ověří, zda se stejný bod stále nachází v seznamu. Aplikace jej nemaže.

Windows mohou odmítnout vytvoření například při vypnuté ochraně, nedostatku prostoru VSS nebo kvůli obvyklému limitu jednoho bodu za 24 hodin. Pokud program nový bod nepotvrdí, můžeš zvolit Pokračovat bez bodu, nebo Zrušit. Bez odpovědi se čekání ukončí po pěti minutách a obnova nezačne. Neověřený výsledek sám o sobě neprokazuje, že Windows bod nevytvořily.

Stav ochrany a VSS ukazuje dostupné údaje o posledním bodu, využití úložiště stínových kopií, limitu a volném prostoru. Nezjištěná hodnota se nepovažuje za nulu. Seznam dřívějších bodů ani přidělená kapacita nedokazují, že je ochrana právě zapnutá. Definitivní nastavení zkontroluj tlačítkem Nastavení ochrany. Aplikace ochranu nezapíná, nemění kvótu ani interval. Průvodce obnovením otevře nástroj Windows až po potvrzení. Samotné vrácení systému musíš provést v průvodci.

Bod může pomoci se stavem systémových souborů, registru a instalovaných programů. Nezálohuje osobní dokumenty, hry ani přesné rozmístění clusterů. Při selhání SSD může být nedostupný. Před zápisem ověř nezávislou zálohu. Pokud V4 Full požaduje potvrzení zálohy, jde o samostatnou ochranu.

## 4. Jak číst výsledky

V závěrečném okně a v HTML reportu SSD Lab najdeš výsledky vybraných kontrol Windows před a po běhu. Prázdná položka znamená, že pro danou fázi není záznam. Po bezpečnostním zastavení nebo zrušení nemusí proběhnout výstupní kontrola.

- OK znamená, že aplikace rozpoznala úspěšný výsledek dané kontroly.
- ISSUE znamená zjištěný problém. Zkontroluj protokoly Windows, zejména CBS.log a DISM.log.
- UNKNOWN znamená neověřený výsledek. Příčinou mohou být oprávnění, jiný jazyk výstupu, limit času nebo nedostupný nástroj. Ověř výstup ručně v terminálu správce.
- RESTART znamená, že nástroj hlásí potřebu restartu. OFF u WinRE značí vypnuté prostředí.
- Odlišný výsledek před a po běhu sám neurčuje příčinu změny. Aplikace systém automaticky neopravuje ani nevrací zpět. Kontrola obsahu SHA-256 a ověřování mapy clusterů u V4 mají vlastní výsledky.

## 5. Co přesně znamená 60 % zdraví

Starší společné pravidlo ve v11.2 posuzovalo hodnotu pod 70 % podobně jako hlášenou chybu média. To mohlo zastavit i čtení v chráněném Scanu V4, rychlé diagnostice, Scanu všech souborů nebo testu logických bloků. Nové hranice jsou pravidla této aplikace. Nejde o předpověď data poruchy ani o univerzální normu výrobců.

- 70 až 100 % — bez omezení z důvodu opotřebení.
- 30 až méně než 70 % — upozornění. Samotný údaj nezastaví scan ani obnovu.
- 10 až méně než 30 % — čtení s upozorněním. Obnova vyžaduje samostatné potvrzení rizika.
- Pod 10 % včetně nuly — čtení s upozorněním, souborová obnova je zablokovaná.
- Když jsou dostupné oba údaje, používá se nižší z odhadu Health a 100 minus Percentage Used. Neznámý údaj se nenahrazuje 100 %.

Kritické varování, chyby média, nízká rezerva, přehřátí a chybějící povinná telemetrie zůstávají samostatnými kontrolami. Pokud máš z dřívější verze uloženou blokaci V4, proveď po kontrole stavu nový kompletně dokončený chráněný Scan V4. Samostatný průzkum všech souborů ji neuvolní. Při skutečných chybách čtení má přednost záchrana dat před zátěžovým testem.

## 6. Rozsah ověření této sestavy

Prošlo 435 automatických testů včetně 26 nových kontrol a 421 kontrol rozhraní WebView2. Na dočasném souboru proběhlo skutečné čtení se simulovanou hodnotou SMART 60 %. Ověřen byl start EXE, syntaxe pěti příkazů PowerShellu a oba jazyky nabídky včetně pokračování s bodem, bez něj a zrušení.

Mechanismus vytváření bodu, jeho selhání, kontrola integrity a přesuny clusterů byly testovány s náhradními odpověďmi Windows. Nebyl vytvořen ani obnoven skutečný bod. Na živém systémovém svazku nebyl proveden refresh, privilegovaná kontrola SFC a DISM ani test startu WinRE. Výsledek proto není zárukou bezpečnosti zápisu na konkrétním počítači.

Jeden izolovaný běh WebView2 během vývoje se zasekl. Opakování i kontrola ze zdrojů připravených pro vydání prošly. [Co přesně jsme ověřili](TESTS_11_3_EN.md).

## Dokumentace Microsoftu

- [Ochrana systému](https://support.microsoft.com/en-gb/windows/experience/backup-recovery/system-protection)
- [Obnovení systému](https://support.microsoft.com/en-us/windows/experience/backup-recovery/system-restore)
- [Checkpoint-Computer](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/checkpoint-computer?view=powershell-5.1)
- [SFC](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/sfc)
- [Kontroly DISM](https://learn.microsoft.com/en-us/powershell/module/dism/repair-windowsimage?view=windowsserver2025-ps)
