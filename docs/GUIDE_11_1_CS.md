## 11.1 · Stálý zástupce a aktualizace na místě

### První přechod z v10.3 nebo v11.0

1. Dokonči rozpracované úlohy a ukonči staré verze. Ve vlastnostech původního zástupce najdeš cestu v poli Cíl. Zálohuj složku aplikace, pokud chceš zachovat nastavení, historii a frontu.
2. Přesuň ověřené SSDGentleRefresh_v11.1.exe do původní místní složky, kam můžeš zapisovat. Pokud starou verzi používáš z chráněné složky, nejprve zkontroluj skutečné umístění dat. Data z jiné složky se automaticky nekopírují. Složka Updates slouží ke stažení.
3. Spusť v11.1 ze složky původní aplikace jako běžný uživatel. Zaškrtni **Vytvořit nebo aktualizovat zástupce na ploše** a klikni na **Vytvořit a spustit stálou kopii**. Zástupce pak míří na SSDGentleRefresh.exe ve stejné složce. Další verze nainstaluješ přes **Aktualizace → Aktualizovat nyní**. Automatická kontrola, stažení a instalace při ukončení jsou volitelné a standardně vypnuté.
4. Volitelně přidej zástupce do nabídky Start. Aplikace spravuje zástupce s názvem SSD Gentle Refresh.lnk. Jinak pojmenované ikony nebo staré EXE na ploše zůstávají. U nové ikony ověř cíl. Nesmí v něm být číslo verze.
5. Přenosný režim ponechá původní soubor i ruční spuštění aktualizací. Nabídku znovu najdeš v Pro → Aktualizace → Stálý název a zástupci. Odlišný existující SSDGentleRefresh.exe aplikace při zakládání kopie nepřepíše.

![První spuštění](../assets/screenshots/v11.1/Setup.png)

### Další aktualizace

- **Aktualizovat nyní** ověří zveřejněnou verzi, uloží nastavení a ukončí program. Pomocný proces znovu načte údaje z GitHubu, ověří velikost a SHA-256 a vymění pouze stálé EXE. Potřebuje internet i při ukončení. Běžící úloha, režim Jen diagnostika nebo spuštění se zvýšenými právy instalaci blokují.
- **Po aktualizaci restartovat** otevře novou verzi. Bez zaškrtnutí proběhne skrytá zkouška spuštění WebView2 a okno se zavře.
- **Zachovat zálohu** ponechá předchozí EXE ve složce sgr20.update-… vedle programu. Po vypnutí volby se dočasná záloha uklidí po úspěšném startu nebo při příštím normálním spuštění. Záloha EXE nezálohuje uživatelská data.
- **Pouze stáhnout a ověřit** uloží verzované EXE do %LOCALAPPDATA%\SSDGentleRefresh\Updates. Ruční kontrola nemění předvolby. Přeskočenou verzi můžeš zkontrolovat ručně.
- Pro automatický provoz zapni postupně kontrolu při startu, automatické stažení a instalaci při ukončení. Od příštího startu může aplikace při dostupnosti nové verze připravit instalaci pro toto spuštění. Dokončí ji při běžném ukončení bez otevření okna a se zálohou. Vypnutím automatické volby ji zrušíš. Při zavírání během úlohy se aktualizace neprovede.

![Ukázka s fiktivní v11.2](../assets/screenshots/v11.1/Updates.png)

### Když se aktualizace nezdaří

Při selhání startu se pomocník pokusí obnovit původní soubor. Pokud Windows drží soubor otevřený nebo se soubor změnil, může být nutný ruční návrat. Zavři všechny instance, zkontroluj hlášení a použij předchozí ověřenou kopii Previous.exe ze složky uvedené v chybě. Vrať ji do hlavní složky pod názvem SSDGentleRefresh.exe až po ověření původu. Nevypínej ochranu Windows. Přerušení napájení ani poškození uživatelských dat automatický návrat neřeší.
