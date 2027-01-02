# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden hier dokumentiert.

## [0.123.0.4] - 2027-01-02
### Chat
- Behoben: Bittet man Gemma im Chat auf Deutsch um einen Prompt, kommt er jetzt auf Englisch.

## [0.123.0.3] - 2027-01-02
### Modelle und LoRAs
- Geändert: Beim Bearbeiten einer LoRA steckt die Erklärung zum **Rufnamen** jetzt auch im „i“.

## [0.123.0.2] - 2027-01-02
### Modelle und LoRAs
- Behoben: **Trigger Words** stehen beim Bearbeiten einer LoRA wieder über ihrem Feld, der Knopf daneben. Die Erklärung steckt jetzt im „i“.

## [0.123.0.1] - 2027-01-02
### Tools
- Behoben: **Profilbild aus Selfie** malte auch Leuten ohne Brille eine Brille.

## [0.123.0.0] - 2027-01-02
### Tools
- Neu: **Ähnlichkeit** in **Profilbild aus Selfie** (Krea 2): links kommt der Stil stärker durch, rechts bleibt das Bild näher am Foto.
- Behoben: **Profilbild aus Selfie** hielt sich mit Krea 2 zu eng an das Foto, der Stil kam kaum an. Text und Werte sind jetzt auf den Stilwechsel ausgelegt.

## [0.122.1.0] - 2027-01-02
### Tools
- Geändert: Die Werkzeuge stehen jetzt in drei Gruppen: **Mit KI ändern**, **Ohne KI** und **Bild prüfen**.

## [0.122.0.0] - 2027-01-02
### Tools
- Neu: **Profilbild aus Selfie** macht aus einem Foto ein gezeichnetes Profilbild, zum Beispiel als 3D-Figur, Comic oder Anime. Hintergrund und Form stehen zur Wahl, auch rund mit Ring.

## [0.121.0.0] - 2027-01-02
### Auslastung und Speicher
- Neu: **RAM automatisch freimachen** verschiebt unter Windows große Programme wie Browser in die Auslagerungsdatei, wenn der RAM beim Erstellen zu mehr als 90 % voll ist. Ist anfangs aus.

## [0.120.2.0] - 2027-01-02
### Stabilität
- Behoben: Stürzte Windows kurz nach dem Speichern ab, konnte eine Liste wie der Papierkorb unlesbar werden. Jetzt steht sie sofort sicher auf dem Laufwerk.

## [0.120.1.0] - 2027-01-02
### Helfer
- Geändert: **Textfenster anzeigen** heißt jetzt **Protokoll anzeigen**.

## [0.120.0.0] - 2027-01-02
### Aktualisieren
- Neu: Beim Öffnen sucht mAIndory nach einer neuen Version. Gibt es eine, steht oben **Neue Version**.
- Neu: **Jetzt installieren** lädt und installiert sie unter Windows mit einem Klick, danach startet mAIndory neu. Modelle und ComfyUI bleiben, wie sie sind.
- Neu: Der Helfer startet nach einem Update von selbst neu.

## [0.119.0.0] - 2027-01-02
### Start
- Neu: Das dunkle Textfenster bleibt unsichtbar. Beim Start erscheint stattdessen kurz ein kleines Fenster „mAIndory is starting“. Scheitert der Start, kommt das Textfenster von selbst.
### Helfer
- Neu: **Textfenster anzeigen** im Menü neben der Uhr zeigt und versteckt es.
- Geändert: Der Helfer startet zusammen mit mAIndory.

## [0.118.0.1] - 2027-01-02
### Helfer
- Behoben: Im Textfenster erscheint nicht mehr die Warnung, dass `/queue` ohne `/api` aufgerufen wird.

## [0.118.0.0] - 2027-01-01
### Bild erstellen
- Neu: Unter jedem fertigen Bild und Video steht, wie lange es gedauert hat, zum Beispiel „in 45 s erstellt“.

## [0.117.1.0] - 2027-01-01
### Tools
- Neu: Jeder Werkzeug-Knopf zeigt beim Darüberfahren mit der Maus kurz, was er macht.

## [0.117.0.0] - 2027-01-01
### Tools
- Neu: **Hintergrund einsetzen** stellt eine Person frei und setzt sie vor ein anderes Foto. Verschieben geht mit der Maus, dazu gibt es Regler für Größe, Helligkeit, Farbwärme und weiche Kanten.

## [0.116.1.0] - 2027-01-01
### Tools
- Geändert: Bilder, die du nacheinander auf **Tools** ziehst, kommen dazu. Ist ein Werkzeug gelaufen, beginnt die Auswahl neu.

## [0.116.0.0] - 2027-01-01
### Tools
- Neu: Bilder aus **Meine Bilder** lassen sich mit der Maus auf **Tools** ziehen, auch auf den Knopf in der Leiste oben. Angehakte kommen alle zusammen.

## [0.115.0.0] - 2027-01-01
### Foto oder Bild bearbeiten
- Neu: **Unverändertes aus dem Original behalten** holt bei Krea 2 die Bildpunkte des Originals zurück, wo sich nichts geändert hat. Der Haken erscheint ab Ähnlichkeit 2,5.

## [0.114.0.0] - 2027-01-01
### Auslastung und Speicher
- Neu: In der Liste der Programme verschiebt ein Symbol den Speicher eines Programms in die Auslagerungsdatei. Das Programm läuft weiter.
- Behoben: „Grafikspeicher im RAM“ zählte den Speicher doppelt, den mAIndory der Grafikkarte leiht. Dafür fehlten die Zeilen für Windows-Kern und Sonstiges.

## [0.113.0.0] - 2027-01-01
### Modelle und LoRAs
- Neu: Ein Doppelklick auf eine LoRA zeigt alle Bilder, die mit ihr und dem gewählten Modell entstanden sind.

## [0.112.2.0] - 2027-01-01
### Modelle und LoRAs
- Geändert: Bei den LoRAs stehen nur noch Bilder, die mit dem gewählten Modell entstanden sind, nicht mehr die von anderen Modellen derselben Familie.

## [0.112.1.0] - 2026-12-31
### Auslastung und Speicher
- Geändert: Für die Liste der Programme reicht ein einfacher Klick auf **RAM** oder **CPU**.

## [0.112.0.0] - 2026-12-31
### Auslastung und Speicher
- Neu: Auslastung, Speicher und Temperatur auch mit einer AMD-Karte unter Windows. Geprüft mit einer Radeon, die im Prozessor sitzt.

## [0.111.0.0] - 2026-12-31
### Auslastung und Speicher
- Neu: Ein Doppelklick auf **RAM** oder **CPU** zeigt alle Programme mit ihrem Verbrauch in MB oder GB und in Prozent, auch die von Windows. Ein Klick auf eine Spalte sortiert. Eigene Zeilen zeigen den Speicher, der keinem Programm allein gehört, zum Beispiel für Grafik, Windows-Kern und Treiber.

## [0.110.0.0] - 2026-12-31
### Installation
- Neu: AMD-Grafikkarten unter Windows 11 als Testfassung. Der Installer erkennt die Karte und lädt das passende ComfyUI. Ein vorhandenes AMD-Paket benutzt er weiter. Mit einer echten AMD-Karte ist das noch nicht geprüft.

### Stabilität
- Neu: Nach einem Treiberfehler startet mAIndory auch mit einer AMD-Karte neu.

## [0.109.0.0] - 2026-12-31
### Explorer
- Geändert: Die Ordner stehen von A bis Z. Oben lässt sich auf die eigene Reihenfolge umschalten, mAIndory merkt sich die Wahl.

## [0.108.2.0] - 2026-12-31
### Meine Bilder
- Geändert: In Auswahllisten, zum Beispiel beim Verschieben, stehen die Ordner immer alphabetisch, Unterordner direkt unter ihrem Ordner. Die selbst gezogene Reihenfolge gilt weiter für die Knöpfe und den Explorer.

## [0.108.1.0] - 2026-12-31
### Explorer
- Geändert: In schmalen Fenstern und am Handy zeigt er eine Spalte statt zwei. Oben stehen beide zum Umschalten.
- Geändert: Die Anleitung steht jetzt hinter dem „i“ neben der Überschrift.

### Oberfläche
- Geändert: Auf Bildschirmen mit Berührung sind die Symbole bei Modellen und LoRAs größer.
- Behoben: Bei mehreren tausend Bildern stockte „Meine Bilder“ alle drei Sekunden kurz.
- Behoben: Vorleseprogramme finden **Alle LoRAs abwählen** und lesen die Bilderliste im Explorer richtig vor.

## [0.108.0.0] - 2026-12-31
### Formular
- Geändert: **Anzahl Bilder** wird mit − und + eingestellt oder eingetippt, von 1 bis 10.

### Modelle und LoRAs
- Neu: Das Videomodell **Wan 2.2** steht links unter „Video“ und lässt sich dort auslagern und löschen. Ein Klick darauf öffnet **Video aus Text**.

## [0.107.1.0] - 2026-12-31
### Formular
- Geändert: **Prompt verfeinern** hält eine feste Reihenfolge ein: zuerst das Bild im Ganzen, dann das Wichtigste, danach Nebensachen und Hintergrund, zuletzt Licht und Gesamteindruck. Bei Szenen, bei `{Szene}` im Text und beim Bearbeiten eines Fotos bleibt es wie bisher.

## [0.107.0.0] - 2026-12-31
### Tools
- Neu: **Damit weitermachen** nimmt das Ergebnis gleich als Bild für das nächste Werkzeug.

### Oberfläche
- Geändert: Auslastung und **Speicher freigeben** sind unter dem Bild zugeklappt, mAIndory merkt sich, wenn du sie offen lässt. Warnungen zu RAM und Grafikkarte bleiben sichtbar.
- Geändert: Fehlt der Prompt, sagt mAIndory in eigenen Worten, was zu tun ist.
- Geändert: Überschriften heben sich deutlicher ab, und in der letzten Zeile steht kein einzelnes Wort mehr.
- Geändert: Vorleseprogramme finden alle Bereiche der Seite über Überschriften.
- Geändert: Das dunkle Textfenster heißt überall gleich.

## [0.106.0.0] - 2026-12-31
### Fertiges Bild
- Neu: **Öffnen und bearbeiten** unter dem fertigen Bild zeigt es gleich groß in „Meine Bilder“. Die Meldung sagt jetzt auch, dass es dort liegt.
- Geändert: Im geöffneten Bild sind die Knöpfe geordnet: **Nachbearbeiten**, **Mit KI ändern** und **Als Vorlage nehmen**. **Tools** steht jetzt dort.
- Geändert: „Bild bearbeiten“ heißt dort **Ganzes Bild ändern**, passend zu **Bereich ändern**.

### Formular
- Geändert: Bildformat, Bildgröße und Anzahl stehen zusammen gleich unter dem Stil. „Variante“ heißt **Rechenweg**, „Anzahl Varianten“ heißt **Anzahl Bilder**.
- Neu: Ein kleines „i“ erklärt Preset, Modell, LoRA, Rechenweg, Startwert, Schritte, CFG, Trigger Words sowie main und dev, beim Zeigen mit der Maus oder beim Anklicken.
- Geändert: **Zurücksetzen** fragt nach, wenn Texte oder Bilder verloren gingen, und ist weniger auffällig.

### Meine Bilder
- Neu: Nach „In den Papierkorb“ und „Ins Archiv“ erscheint zehn Sekunden lang **Rückgängig**.
- Geändert: Suche und Favoriten sind immer zu sehen, alles andere öffnet der Knopf **Filter**. **Alles zeigen** hebt die Filter auf.
- Geändert: „Löschen“ im geöffneten Bild heißt **Datei löschen** und ist damit nicht mehr mit dem Papierkorb zu verwechseln.
- Geändert: Vorleseprogramme nennen den Anfang des Prompts und das Datum statt des Dateinamens.

### Tools
- Geändert: Bei **Bild anpassen** steht das Bild links und die Regler rechts daneben, jeder mit seinem Wert. Ein Doppelklick stellt einen Regler zurück.

### Oberfläche
- Geändert: Die Leiste oben trennt Formular, Tools und Bilder sowie Fenster und zeigt, wo man gerade ist. „Szenen“ heißt dort **Szenenkatalog**.
- Geändert: In Einstellungen, Hilfe und Systeminfo bleibt **Schließen** immer sichtbar. Geänderte Einstellungen gehen beim Schließen nicht mehr ohne Nachfrage verloren.
- Geändert: Bei unbekannten Fehlern steht ein verständlicher Satz da, die genaue Meldung zeigt das „i“ daneben.
- Geändert: Am Handy springt die Seite beim Erstellen zum Fortschritt, die Leiste hat eine eigene Zeile, das geöffnete Bild steht vor den Knöpfen, und alles lässt sich leichter antippen.

## [0.105.4.0] - 2026-12-31
### Tools
- Neu: **Alt+T** springt zu den Tools, Alt+5 geht weiterhin.

## [0.105.3.0] - 2026-12-31
### Meine Bilder
- Entfernt: Der Knopf **Bild anpassen** am geöffneten Bild, **Tools** daneben führt schon dorthin.

## [0.105.2.0] - 2026-12-31
### Meine Bilder
- Neu: Der Knopf **Bild anpassen** am geöffneten Bild öffnet es direkt bei den Reglern unter Tools.

## [0.105.1.0] - 2026-12-31
### Tools
- Neu: **Bild anpassen** hat neben **Speichern** den Knopf **In „Meine Bilder“ ablegen**. Bei Bildern aus „Meine Bilder“ fehlt er, dort landet das Ergebnis ohnehin.

## [0.105.0.0] - 2026-12-31
### Tools
- Neu: **Bild anpassen** mit acht Reglern und Vorschau: Helligkeit, Kontrast, Sättigung, Farbwärme, Schärfen, Glätten, Filmkorn und dunkle Ränder. Das rechnet der Browser allein, ohne KI und Grafikkarte, auch für mehrere Bilder auf einmal. Die Originale bleiben.

## [0.104.0.0] - 2026-12-31
### Tools
- Neu: **Geänderte Stellen zeigen** färbt in einem Foto rot, was vermutlich nachträglich geändert wurde. Gerechnet wird auf dem Prozessor, 10 bis 20 Sekunden pro Bild, gespeichert wird nichts. Bei ganz mit KI erzeugten Bildern sagt die Karte nichts aus.
- Dafür braucht es TruFor. Es darf nur nicht kommerziell genutzt werden und wird deshalb von Hand geladen, siehe README. Ohne TruFor fehlt der Knopf. Wirkt nach einem Neustart von mAIndory.

## [0.103.1.0] - 2026-12-31
### Tools
- Geändert: **KI-Bild erkennen** zeigt den Wert direkt unter jedem Bild statt in einer Liste mit Dateinamen.

## [0.103.0.0] - 2026-12-31
### Tools
- Neu: **KI-Bild erkennen** schätzt für ein oder mehrere Bilder, ob sie mit KI erzeugt wurden, und zeigt eine Prozentzahl. Gerechnet wird auf dem Prozessor, die Bilder werden nirgends gespeichert.
- Das ist eine Schätzung, kein Beweis. Kleine geänderte Stellen in einem echten Foto übersieht das Modell oft. Krea 2 ist noch nicht geprüft.
- Das Modell gehört zu den Extras des Installers (zusammen jetzt 8,2 GB). Ohne das Modell fehlt der Knopf. Wirkt nach einem Neustart von mAIndory.

## [0.102.0.0] - 2026-12-31
### Bilder
- Neu: Hat ein Auftrag mehrere verschiedene Texte (Szenen, zufällige Merkmale, Charaktere, Karten), liest mAIndory sie alle vorab. Danach muss die Grafikkarte nicht mehr vor jedem Bild zwischen Textmodell und Bildmodell wechseln. Mit Krea 2 auf einer RTX 5070 Laptop spart das rund 2 Sekunden pro Bild, etwa 9 %. Die Bilder bleiben genau gleich. Wirkt nach einem Neustart von mAIndory.
- Bilder mit Vorlage oder zwei Figuren entstehen wie bisher.

## [0.101.0.1] - 2026-12-31
### Videos
- Behoben: Videos aus deutschen Texten passten nicht zum Prompt. Text und eigene Bewegung werden für Videos jetzt immer ins Englische übersetzt, auch ohne den Haken im Formular.

## [0.101.0.0] - 2026-12-31
### Videos
- Neu: **Video** neben **Bild erstellen** macht ein Video direkt aus dem Text im Formular, ohne Bild als Vorlage. Zur Wahl stehen Quer- und Hochformat, dazu Bewegung, Kamera und Stufe wie bei **Video daraus machen**. Der Stil aus dem Formular gilt mit.

## [0.100.0.0] - 2026-12-31
### Videos
- Neu: **Video daraus machen** (Taste V) im geöffneten Bild. Aus einem Bild wird mit Wan 2.2 5B ein kurzes Video ohne Ton: 20 Bewegungen für Personen, Tiere, Natur und Stimmung oder eine eigene, dazu drei Kameras. **Vorschau** macht 2 Sekunden in klein, **Fertig** 5 Sekunden in groß. **Schneller, aber mehr Fehler** halbiert die Rechenzeit der großen Stufe ungefähr.
- Es geht nur mit Bildern, die hier aus Text entstanden sind. Fotos bleiben gesperrt.
- Der Installer bietet Wan 2.2 5B als eigene Auswahl an (18,1 GB, auch mit `-Video`).
### Meine Bilder
- Neu: MP4-Videos erscheinen zwischen den Bildern, mit Abspielzeichen. Ansehen, Senden, Kopieren, Favorit, Ordner, Archiv, Papierkorb und Löschen gehen wie bei Bildern.
- Neu: Die Verschlüsselung gilt auch für Videos. **Vorhandene Bilder verschlüsseln** nimmt vorhandene MP4-Dateien im Bilderordner mit.

## [0.99.0.0] - 2026-12-31
### Chat
- Neu: **Prompt schreiben** macht aus ein paar Stichwörtern einen ausführlichen englischen Prompt und setzt ihn direkt ins Formular. Im Textfeld geht das auch mit `/prompt` vor den Stichwörtern. Mit einer weiteren Nachricht lässt sich der letzte Prompt ändern.
- Hängt ein Bild am Chat, auf dem eine echte Person sein könnte, soll der Prompt Gesicht und Körper nicht beschreiben.

## [0.98.0.0] - 2026-12-31
### Chat
- Neu: Das Modell lässt sich direkt im Chat wechseln, mit der Auswahl **Modell** oder im Textfeld mit `/model` und einem Teil des Namens, zum Beispiel `/model e4b`. `/model` allein zeigt, was zur Wahl steht. Es gilt ab der nächsten Frage, und der Chat geht weiter.

## [0.97.0.1] - 2026-12-31
### Chat
- Behoben: Gemma kennt jetzt Wochentag, Datum und Uhrzeit. Sie kommen bei jeder Frage von der Uhr des Rechners.

## [0.97.0.0] - 2026-12-31
### Karten gestalten
- Neu: Der Anlass **Abschied vom Tier** zeigt ein Tier auf dem Weg über die Regenbogenbrücke in den Himmel. Zur Wahl stehen Hund, Katze, Kaninchen, Meerschweinchen, Hamster, Ratte, Frettchen, Pferd, Wellensittich, Papagei, Schildkröte, Huhn und **Anderes Tier**. Bei **Noch etwas?** lässt sich das Aussehen beschreiben, in der zweiten Zeile steht zum Beispiel der Name.

## [0.96.0.0] - 2026-12-31
### Karten gestalten
- Neu: Oben in der Leiste steht **Karten** (Alt+9). Damit entstehen Grüße und Einladungen mit Schrift im Bild, zum Beispiel für WhatsApp: 55 Anlässe mit 113 Sprüchen und 126 Motiven, dazu 17 Schriften und 10 Stile. Eigener Spruch, zweite Zeile und eigene Wünsche gehen auch.
- Voreingestellt sind Hochformat 9:16 und 0,5 Megapixel, unabhängig vom Formular. Karten entstehen ohne LoRAs, damit sie die Schrift nicht verändern.

## [0.95.0.0] - 2026-12-31
### Startfenster
- Geändert: Das dunkle Textfenster ist jetzt auf Englisch, unter Windows und Debian.
- Behoben: Die harmlose Fehlermeldung `_call_connection_lost` (WinError 10054) erscheint dort nicht mehr. Alle anderen Fehler bleiben sichtbar.
- Nach dieser Aktualisierung mAIndory einmal ganz schließen und über das Desktop-Symbol neu starten.

## [0.94.1.0] - 2026-12-31
### Anleitung
- Neu: Die Anleitung gibt es jetzt auch auf Englisch. GitHub zeigt sie zuerst (`README.md`), die deutsche steht in [`README.de.md`](README.de.md).
- Geändert: Der Link zur Anleitung bei fehlendem Modell öffnet die Fassung in der Sprache der Seite.

## [0.94.0.0] - 2026-12-31
### Installation
- Geändert: Die Installer für Windows und Debian sind jetzt auf Englisch, auch die Hinweise in einer neu angelegten `mAIndory.ini`. Eine vorhandene bleibt, wie sie ist, und alle Schalter heißen wie bisher. Fragen beantwortet man mit `y` oder `n`, `j` geht weiterhin.

## [0.93.0.0] - 2026-12-31
### Sprache
- Neu: mAIndory gibt es jetzt auch auf Englisch. Steht der Browser auf Deutsch, bleibt alles deutsch, sonst erscheint die Seite auf Englisch. Fest einstellen lässt es sich im Zahnrad unter **Sprache / Language**, für jeden Browser einzeln.
- Neu: Auch die Seite des Helfers richtet sich nach der Sprache des Browsers. Installation, Startfenster und das Symbol neben der Uhr bleiben vorerst deutsch.
- Geändert: Bei **Für das Bildmodell ins Englische übersetzen** entfällt der Zusatz in Klammern.
- Nach dieser Aktualisierung mAIndory einmal ganz schließen und über das Desktop-Symbol neu starten.

## [0.92.0.0] - 2026-12-31
### Bild erstellen
- Neu: Während ein Bild entsteht, zeigt der Knopf, wie viele Bilder noch warten, zum Beispiel **Bild einreihen (7)**. Das Bild, das gerade entsteht, zählt nicht mit.

## [0.91.0.2] - 2026-12-31
### Modelle und LoRAs
- Behoben: In **Modelle und LoRAs ansehen** war neben den Symbolen kaum Platz für den Namen, er brach mitten im Wort um. Die Symbole stehen bei LoRAs jetzt unter dem Namen, in schmalen Fenstern auch bei Modellen.

## [0.91.0.1] - 2026-12-31
### Einstellungen
- Geändert: Bei den neuen Versionen und den beiden Turbo-Schaltern stehen nur noch kurze Auswahltexte.

## [0.91.0.0] - 2026-12-31
### Einstellungen
- Neu: Im Zahnrad gibt es **Turbo für Gemma im Chat**. Er schaltet den Beschleuniger wieder ein, mit dem der Chat abgestürzt ist, nur zum Testen und am Anfang aus.

## [0.90.0.0] - 2026-12-31
### Chat
- Neu: **Löschen** unter einer Antwort entfernt diese Antwort und ihre Frage. Gemma berücksichtigt sie danach nicht mehr.
- Neu: **Exportieren** speichert den geöffneten Chat als Markdown-Datei, zum Beispiel für Obsidian.

## [0.89.0.0] - 2026-12-31
### Einstellungen
- Neu: Im Zahnrad gibt es **Turbo für Krea 2 und Qwen Image 2.1**, einen neuen Beschleuniger von ComfyUI. Er ist zum Ausprobieren und am Anfang aus. Nach dieser Aktualisierung muss mAIndory einmal ganz geschlossen und über das Desktop-Symbol neu gestartet werden, sonst wirkt er nicht.

## [0.88.0.0] - 2026-12-30
### Chat
- Neu: Mit dem Haken **Erst nachdenken** geht Gemma eine Frage Schritt für Schritt durch, bevor es antwortet. Das dauert länger und lohnt sich bei kniffligen Fragen.
- Behoben: Gemma lehnte Fragen ab, die nichts mit Bildern zu tun haben, zum Beispiel nach einem Skript. Schuld war die Anweisung, die mAIndory mitschickt.
- Behoben: **Alle löschen** rutschte bei langen Chatnamen in eine zweite Zeile.

## [0.87.0.0] - 2026-12-30
### Chat
- Neu: Chats bleiben gespeichert. Unter **Gespeicherte Chats** lassen sie sich wieder öffnen und fortsetzen, auch nach einem Neustart.
- Neu: **Löschen** entfernt den geöffneten Chat, **Alle löschen** alle auf einmal.

## [0.86.1.2] - 2026-12-30
### Absturz
- Behoben: Nach manchen Fehlern der Grafikkarte, zum Beispiel „illegal memory access“, blieb mAIndory beendet und schrieb keine `absturz.txt`. Jetzt prüft es nach so einem Fehler, ob die Grafikkarte noch antwortet. Wenn nicht, schreibt es die Datei und startet neu.

## [0.86.1.1] - 2026-12-30
### Chat
- Behoben: Der Chat und **Bild beschreiben** brachten mAIndory beim ersten Wort zum Absturz. Schuld war der Compiler von ComfyUI, ein Beschleuniger. Er ist jetzt für Gemma 4 aus, für Bilder bleibt er an.
- Behoben: Lief mAIndory nicht mehr, meldete der Chat fälschlich, Gemma 4 sei nicht gefunden worden.

## [0.86.1.0] - 2026-12-30
### Installation
- Neu: Der Installer lädt auf Wunsch **Krea 2 Turbo INT8**, die genauere Fassung von Krea 2 (12,6 GB).

## [0.86.0.0] - 2026-12-30
### Chat
- Neu: Oben in der Leiste öffnet **Chat** (Alt+C) ein Fenster zum Fragen, Übersetzen und Texten. Auch Bilder aus „Meine Bilder“ lassen sich anhängen. Es antwortet Gemma 4 von Google, nur auf dem eigenen Rechner. Das Modell bleibt zwischen den Fragen geladen.
- Neu: **Bild beschreiben** im geöffneten Bild schreibt auf, was zu sehen ist, kurz oder ausführlich, auf Deutsch oder Englisch. Der Text lässt sich als Prompt übernehmen.
- Neu: Der Installer lädt Gemma 4 E4B auf Wunsch (7,5 GB). Im Zahnrad lässt sich eine andere Fassung von Gemma 4 wählen.

## [0.85.1.0] - 2026-12-30
### Szenen
- Neu: Kategorie **Berühmte Orte** mit 12 neuen Szenen: Brandenburger Tor, Eiffelturm, Kolosseum, Canal Grande, Tower Bridge, Neuschwanstein, Santorin, Pyramiden von Gizeh, Golden Gate Bridge, Times Square, Machu Picchu und die roten Tore in Kyoto.
- Geändert: **In den Dünen von Maspalomas** steht jetzt auch dort, nicht mehr unter „Strand und Wasser“.

## [0.85.0.1] - 2026-12-30
### Behoben
- Lange Namen von Modellen und LoRAs machen ihr Feld auch bei **Gesicht verschönern** und in den Filtern von **Meine Bilder** und dem Explorer nicht mehr höher als die anderen. Sie enden mit „…“, in der geöffneten Liste steht der ganze Name.

## [0.85.0.0] - 2026-12-30
### Presets
- Neu: Presets lassen sich in Kategorien einteilen. Ein Klick auf **Preset** zeigt zuerst nur die Kategorien, ein Klick auf eine Kategorie ihre Presets. Ohne Kategorien bleibt die Liste, wie sie war.
- Neu: Unter **Kategorien** legst du Kategorien an, benennst sie um, löschst sie und hakst ihre Presets an. Auch unter **Bearbeiten** lässt sich die Kategorie wählen.
- Neu: Eine Kategorie kann **Privat** sein. Alt+P blendet sie dann mit Namen und allen Presets darin aus.

### Behoben
- An einem anderen Gerät fehlte die LoRA-Auswahl in **Szenen** und **Charakter erschaffen**, sobald dort einmal die Einstellungen offen waren.

## [0.84.3.0] - 2026-12-30
### Helfer
- Neu: Stürzt der Helfer ab oder wird er abgeschossen, startet er nach 10 Sekunden von selbst neu. Über **Helfer beenden** am Symbol bleibt er aus.
- Neu: In `helfer\helfer.log` steht, wann und warum er beendet wurde.

## [0.84.2.3] - 2026-12-30
### Tastenkürzel
- Entfernt: **Alt+6** und **Alt+9**, dafür gibt es jetzt **Alt+M** und **Alt+E**.

## [0.84.2.2] - 2026-12-30
### Tastenkürzel
- Neu: **Alt+M** springt zu **Meine Bilder**, **Alt+E** öffnet den Explorer. **Alt+6** und **Alt+9** gehen weiter.

## [0.84.2.1] - 2026-12-30
### Start
- Neu: Das Startbild zeigt unter dem Logo die Version.

## [0.84.2.0] - 2026-12-30
### Bilder bearbeiten
- Neu: Zwei Bilder zum Bearbeiten lassen sich tauschen, indem man eines mit der Maus auf das andere zieht. Aus dem zweiten wird das erste und umgekehrt. Text, Modell und gewähltes Bildformat bleiben.

## [0.84.1.4] - 2026-12-30
### Szenen
- Geändert: **Auf der Strandliege** hält das Buch jetzt mit beiden Händen. Mit einem Arm hinter dem Kopf entstand oft ein dritter Arm.

## [0.84.1.3] - 2026-12-30
### Szenen
- Neu: **In den Dünen von Maspalomas** unter „Strand und Wasser“: barfuß über den Dünenkamm, dahinter das Meer.

## [0.84.1.2] - 2026-12-30
### Szenen
- Geändert: **Auf der Strandliege** ohne Sandalen und ohne Handtuch, auf dem Tisch steht nur noch ein Glas Wasser.

## [0.84.1.1] - 2026-12-30
### Szenen und Charaktere
- Behoben: Ein langer Modellname brach in eine zweite Zeile um und machte das Feld höher als die anderen. Er endet jetzt mit „…“, in der offenen Liste steht er ganz.

## [0.84.1.0] - 2026-12-30
### Einstellungen
- Neu: **Ordner wählen …** neben den Ordnern im Zahnrad öffnet unter Windows das Auswahlfenster, der Pfad muss nicht mehr eingetippt werden. Von einem anderen Gerät aus fehlt der Knopf, weil sich das Fenster am PC öffnet.
- Geändert: Der Archivordner gilt sofort nach dem Speichern, ohne Neustart.
- Geändert: Braucht eine Änderung einen Neustart, sagt mAIndory das jetzt in einem eigenen Fenster mit **Jetzt neu starten** und **Später**. Bis dahin steht oben in der Leiste **Neustart nötig**.
- Behoben: Stand in `mAIndory.ini` als Archiv derselbe Ordner wie für die fertigen Bilder, hätte **Ins Archiv** ein Bild gelöscht. Dann ist das Archiv jetzt aus.
- Behoben: Zweimal schnell **Alt+P** ließ private Bilder manchmal versteckt, statt sie wieder zu zeigen.
- Behoben: **Alt+P**, während das Archiv noch gelesen wurde, ließ es leer, bis man es noch einmal anklickte.

## [0.84.0.0] - 2026-12-30
### Meine Bilder
- Neu: Archiv für Bilder, die für den Papierkorb zu schade sind. Im Zahnrad einen **Archivordner** festlegen, danach verschiebt **Ins Archiv** (Taste **I**) Bilder dorthin: in **Meine Bilder**, in der Großansicht und im Explorer, dort auch durch Ziehen. **Zurückholen** bringt sie mit Ordner und Favorit zurück.
- Das Archiv ist unter Windows immer verschlüsselt und wird erst gelesen, wenn du es öffnest. Beim Verschieben verschwindet das Original erst, wenn die Kopie geprüft ist.

## [0.83.2.0] - 2026-12-30
### Speicher
- Geändert: Das Häkchen zum Freigeben vor jedem neuen Auftrag steht jetzt im Zahnrad und heißt **Speicher vor jedem neuen Auftrag freigeben**. Bisher stand es unter dem Bild. Die bisherige Wahl bleibt erhalten.

## [0.83.1.0] - 2026-12-30
### Trainingsbilder
- Geändert: Bei **Krea 2 Best Practice** mit allen 26 Bildern sind 5 Texte neu gefasst. Krea 2 hatte dort das Lächeln, die Seitenansicht und die Ansicht von hinten nicht umgesetzt. FLUX 3 Klein und die 4 Bilder zur Probe bleiben gleich.

## [0.83.0.0] - 2026-12-30
### Absturz
- Neu: Stürzt das Programm ab und startet neu, steht der Grund danach in `absturz.txt` im Installationsordner: Uhrzeit, Fehlermeldung, der Schritt, freier Speicher und Zustand der Grafikkarte. Prompts schreibt mAIndory nicht hinein. Bisher stand die Meldung nur im dunklen Textfenster.

## [0.82.0.0] - 2026-12-30
### Speicher
- Neu: Häkchen **Vor jedem neuen Auftrag automatisch** unter **Speicher freigeben**. Ab Werk ist es aus. Bei mehreren Bildern wird nur einmal am Anfang freigegeben. **Nochmal erstellen** und **Durch neues ersetzen** lösen es nicht aus, und wenn in einem anderen Fenster gerade ein Bild entsteht, fällt es aus.

## [0.81.0.0] - 2026-12-30
### Auslastung
- Neu: Der Balken für den RAM wird über 90 % rot und blinkt über 95 %. Die Temperatur der Grafikkarte wird über 80 °C rot und blinkt ab 85 °C. Sind die Animationseffekte in Windows ausgeschaltet, bleibt es rot ohne Blinken.

## [0.80.1.0] - 2026-12-30
### Warteliste
- Behoben: Mit einem Passwort beim Start gingen nach einem Absturz alle wartenden Aufträge verloren, sobald man auf **Weitermachen** klickte. mAIndory war nach dem Neustart wieder gesperrt, und die Seite hielt das für einen Fehler im Auftrag. Jetzt fragt sie nach dem Passwort und macht beim ersten fehlenden Bild weiter.
- Geändert: Ein Auftrag verschwindet nur noch aus der Liste, wenn er fertig ist oder du ihn abbrichst oder entfernst. Nach jedem anderen Fehler bleibt er als **Nicht fertig** stehen, und die übrigen Aufträge laufen weiter. **Weitermachen** versucht ihn noch einmal.

## [0.80.0.0] - 2026-12-30
### Trainingsbilder
- Entfernt: der alte Weg **Bisher: Bilder selbst zusammenstellen** mit Alltag, Unterwäsche, Körper rundherum und Kamera oben und unten. Es bleiben **FLUX 3 Klein Best Practice** und **Krea 2 Best Practice**, jeweils mit 4 Bildern zur Probe oder allen 26. Ältere Trainingsläufe lassen sich weiter laden.

## [0.79.0.0] - 2026-12-30
### Trainingsbilder
- Geändert: **Krea 2 Best Practice** arbeitet jetzt mit 3 Bildern der Figur: Gesicht, ganzer Körper und neu **Bild vom Oberkörper**. Jedes neue Bild entsteht aus genau einem davon.
- Behoben: Bei **Krea 2 Best Practice** war die Figur doppelt zu sehen. Ursache war das zusammengesetzte Bild aus Porträt und ganzem Körper, das es nicht mehr gibt. Trainingsläufe aus 0.77 und 0.78 damit bitte neu beginnen.

## [0.78.0.1] - 2026-12-30
### Szenen
- Geändert: Steht beim Start aus dem Fenster **Szenen** noch etwas bei Prompt oder Szenen, kommt jetzt immer ein Hinweis, und beide Felder werden geleert, bevor die neuen Szenen hineinkommen. Bisher fehlte der Hinweis, wenn der Inhalt schon aus diesem Fenster stammte.

## [0.78.0.0] - 2026-12-30
### Szenen
- Neu: Gruppe **Selfies** im Szenenkatalog mit 12 Szenen. Sechs davon entstehen vor dem Spiegel mit dem Handy in der Hand (Schlafzimmer, Flur, Badezimmer, Aufzug, Umkleidekabine, Fitnessstudio), sechs mit ausgestrecktem Arm (Sofa, Küche, Auto, Zug, Spaziergang, Aussichtspunkt). Alltägliches Licht und ruhiger Ausdruck, damit sie wie echte Handyfotos wirken.

## [0.77.0.0] - 2026-12-30
### Trainingsbilder
- Neu: **Krea 2 Best Practice** mit **4 Bildern zur Probe** und **allen 26 Bildern**, zusätzlich zu FLUX 3. Porträt und Bild mit dem ganzen Körper kommen nebeneinander auf ein einziges Bild, und Krea 2 macht daraus die neuen Bilder. Modell und Werte stellt mAIndory selbst ein, die Bilder haben 2 Megapixel.
- Behoben: Nach **Diesen Trainingslauf laden** blieb bei FLUX 3 Klein Best Practice ein Satz zum Körperbau im Text stehen und kam bei neuen Bildern doppelt vor. Außerdem stand die Größe immer auf 1 Megapixel. Jetzt ist es die Größe der geladenen Bilder.

## [0.76.0.0] - 2026-12-30
### Trainingsbilder
- Geändert: Bei **FLUX 3 Klein Best Practice** entstehen Oberkörper und ganze Figur jetzt aus beiden Vorlagen gleichzeitig: Gesicht, Haare und Haut vom Porträt, der Körperbau vom Bild mit dem ganzen Körper. Bisher gab es dafür nur das Bild mit dem ganzen Körper, und das kleine Gesicht darauf wurde auf den neuen Bildern leicht zu einem anderen.

## [0.75.1.2] - 2026-12-30
### Einstellungen
- Behoben: Nach dem Neuladen der Seite (**Strg+R**) stand ein anderes Modell da als unter **Modell beim Start** gewählt. Es gilt jetzt bei jedem Laden der Seite.

## [0.75.1.1] - 2026-12-30
### Einstellungen
- Behoben: **Modell beim Start** wurde nicht übernommen, wenn mAIndory mit einem Passwort geschützt ist. Nach dem Entsperren stand immer das erste Modell der Liste da.

## [0.75.1.0] - 2026-12-30
### LoRA umwandeln
- Geändert: Umgewandelte LoRAs landen jetzt immer in `ComfyUI\models\loras` im Installationsordner. Bisher kamen sie in den zweiten Ordner für Modelle, sobald einer eingestellt war, und waren dort schwer zu finden.

## [0.75.0.0] - 2026-12-30
### Trainingsbilder
- Neu: Der neue Weg heißt jetzt **FLUX 3 Klein Best Practice**. mAIndory wählt dafür selbst FLUX 3 Klein, die LoRA für natürliche Haut und die passenden Werte. Fehlt das Modell oder die LoRA, steht im Fenster ein Hinweis mit Link zum Herunterladen.
- Geändert: Die Beschreibungen folgen jetzt den Regeln des Herstellers von FLUX 3. Das Wort „realistisch“ fehlt darin mit Absicht, denn damit wirken Bilder künstlich. Verlangt werden feine Poren und Platz über dem Kopf.
- Geändert: Oberkörperbilder entstehen aus dem vergrößerten Oberkörper, und der **Körperbau** wird ausgewählt. Vorher wurden Schultern und Arme oft kräftiger als auf der Vorlage. Sportszenen gibt es dabei nicht mehr.
- Geändert: Zur Probe entstehen 4 statt 3 Bilder, auch ein Oberkörper.
- Geändert: Beim Prüfen ist ein Bild nur noch rot umrandet, wenn der Kopf fehlt, abgeschnitten ist oder den Rand berührt. Sonst steht dort höchstens **Wenig Platz über dem Kopf**.

## [0.74.1.0] - 2026-12-30
### Trainingsbilder
- Geändert: Für den neuen Weg empfiehlt mAIndory jetzt **FLUX 3 Klein** statt Krea 2. In der Probe wurden die Augen damit besser.

## [0.74.0.0] - 2026-12-30
### Trainingsbilder
- Neu: Unter **Welche Art?** gibt es einen zweiten Weg mit 26 festen Bildern: 8 Gesicht, 8 Oberkörper, 8 ganze Figur und 2 von hinten. Auf der Hälfte der Körperbilder ist der Körper sichtbar, in Bade- oder Sportkleidung, auf den anderen ist die Figur angezogen. **Neu: 3 Bilder zur Probe** zeigt vorher, ob es mit deiner Figur klappt.
- Dabei hat jedes Bild nur eine Vorlage: Gesichtsbilder das Porträt, alle anderen das Bild mit dem ganzen Körper. mAIndory sucht darauf die Figur und setzt sie in die Mitte.
- Die bisherigen Zeilen stehen unverändert unter **Bisher: Bilder selbst zusammenstellen**.

## [0.73.2.0] - 2026-12-30
### Trainingsbilder
- Behoben: Bei **Körper rundherum** trug die Figur manchmal zwei verschiedene Schuhe. Es bleiben jetzt die vom Vorlagenbild.

## [0.73.1.0] - 2026-12-30
### Trainingsbilder
- Beim Prüfen sind Bilder, auf denen der Kopf fehlt oder am Rand klebt, jetzt deutlich rot umrandet.

## [0.73.0.0] - 2026-12-30
### Trainingsbilder
- **Körper rundherum** zeigt die Figur jetzt in eng anliegender Kleidung statt in Unterwäsche. War sie auf dem Vorlagenbild angezogen, blieben manchmal ein Hosenbein, ein Schuh oder das T-Shirt übrig.
- Bei **Unterwäsche** steht jetzt, wann sich diese Bilder lohnen.

## [0.72.1.0] - 2026-12-30
### Helfer
- Behoben: Bei mehreren Bildern stand immer nur „1 Bild in Arbeit“. Jetzt steht dabei, wie viele noch warten.

## [0.72.0.0] - 2026-12-30
### Szenen und Trainingsbilder
- Neu: **Jede Szene mit eigenem Startwert** unter **Szenen**, für mehr Unterschiede zwischen den Bildern. Bei Trainingsbildern ist es von selbst angehakt. Ohne den Haken beginnen wie bisher alle Szenen mit demselben Startwert.

## [0.71.2.0] - 2026-12-30
### Trainingsbilder
- Behoben: Mit einem **Bild mit dem ganzen Körper** war die Figur auf Nahaufnahmen manchmal doppelt zu sehen. Porträts entstehen jetzt nur noch aus dem Gesichtsbild, auch mit **Durch neues ersetzen** bei älteren Bildern.

## [0.71.1.0] - 2026-12-30
### Oberfläche
- Behoben: Das grüne ✓ und die Bewertung ★, ? und ✕ stehen jetzt in allen Listen mit Modellen und LoRAs: in den Einstellungen, bei **Charaktere** und **Szenen**, **Gesicht verschönern**, **Zwei Figuren**, beim Vergleichen, Filtern, Bearbeiten von Presets und Übernehmen von Einstellungen.
- **Modell beim Start** lässt sich mit **Strg+K** finden.

## [0.71.0.0] - 2026-12-30
### Einstellungen
- Neu: Im Zahnrad lässt sich unter **Modell beim Start** festlegen, mit welchem Modell mAIndory beim Öffnen und nach **Zurücksetzen** beginnt.

## [0.70.1.0] - 2026-12-30
### Oberfläche
- Behoben: Hinter einer eigenen Anmeldung kam nach dem Anmelden manchmal eine leere Seite mit „Zugriff verweigert“ (403) statt mAIndory.

## [0.70.0.0] - 2026-12-30
### Meine Bilder
- Viel weniger Daten beim Öffnen, vor allem aus der Ferne: Die Angaben aller Bilder kommen gebündelt statt einzeln aus jeder Datei.
- **Meine Bilder**, der Explorer, die Bildauswahl und die Kacheln der LoRAs und Modelle laden kleine Vorschaubilder. Groß geöffnet kommt wie bisher das Original.

## [0.69.0.0] - 2026-12-29
### Helfer
- Neu: Ein Knopf sorgt dafür, dass der Rechner am Netz nicht mehr von selbst einschläft. Ein zweiter Druck stellt die vorherige Zeit wieder ein. Im Akkubetrieb ändert sich nichts.
### Oberfläche
- Behoben: Unter der kurzen Adresse ohne Pfad stand bei gesperrtem mAIndory nur ein Hinweis, ohne Feld für das Passwort. Unter einer eigenen Adresse führt sie jetzt immer zu mAIndory.

## [0.68.0.0] - 2026-12-29
### Helfer
- Neu: Die Seite des Helfers zeigt, seit wann mAIndory läuft und wie viele Bilder in Arbeit sind, dazu den Zustand des Rechners: Auslastung, Speicher, Temperatur der Grafikkarte, freier Platz, Strom und Akku, wann er einschläft und den letzten Neustart.
- Neu: Die Seite lässt sich als App installieren, im Browser über **App installieren**. Von dort geht es auch zu mAIndory.
### Oberfläche
- Behoben: Hinter einer eigenen Anmeldung ließ sich mAIndory nicht als App installieren.

## [0.67.0.0] - 2026-12-29
### Helfer
- Neu: Ein kleiner **Helfer** startet und beendet mAIndory, auch wenn es hängt, über ein Symbol neben der Uhr oder eine eigene Seite. Er ist freiwillig und wird mit der Verknüpfung **mAIndory Helfer** im Installationsordner gestartet. Auf Wunsch startet er mit Windows. Nur unter Windows.

## [0.66.0.0] - 2026-12-29
### LoRAs
- Neu: Auch LoRAs lassen sich mit ★, ? und ✕ bewerten, im Formular und in der Übersicht. Gute stehen oben, aussortierte unten, und in der Übersicht lässt sich danach filtern. In **Charaktere** und **Szenen** steht das Zeichen hinter dem Namen.

## [0.65.0.0] - 2026-12-29
### LoRAs und Modelle
- Neu: Beim Stift lässt sich eine **kurze Beschreibung** eintragen. Sie erscheint beim Zeigen mit der Maus auf den Namen: im Formular, in der Übersicht und in den LoRA-Listen von **Charaktere** und **Szenen**. Bei LoRAs steht dort nicht mehr der Dateiname, er steht weiter oben im Fenster hinter dem Stift.
- Dieses Fenster ist breiter.
### Vergleichen
- Neu: **Automatisch bewegen** lässt die Grenze langsam von links nach rechts und zurück wandern, bis du sie selbst verschiebst.
- Behoben: Beim Verschieben mit der Maus wurden die Bilder blau.

## [0.64.0.0] - 2026-12-29
### Explorer
- Neu: Zwei markierte Bilder lassen sich **vergleichen** (Taste **V**). Sie liegen übereinander, links das ältere als **Vorher**, rechts das neuere als **Nachher**, und die Grenze lässt sich mit einem Schieberegler oder direkt im Bild verschieben. Die Bilder können auch in verschiedenen Spalten markiert sein.
- Der Vergleich in **Meine Bilder** hat den Schieberegler auch, zusätzlich zur Ansicht nebeneinander.

## [0.63.1.0] - 2026-12-29
### Presets
- **Ähnlichkeit zum Bild** steht im Fenster **Presets bearbeiten** jetzt sichtbar unter **Modell, LoRAs und Stil**, als Schieberegler wie im Formular. Vorher war es eine Zahl unter **Genaue Werte**.

## [0.63.0.0] - 2026-12-29
### Presets
- Neu: **Kopieren** im Fenster **Presets bearbeiten** legt aus dem gezeigten Preset ein neues an, zum Beispiel „Strand (Kopie)“. Der Name ist gleich zum Ändern markiert, das alte Preset bleibt unverändert.

### Modelle
- Offizielle Modelle haben in der Modellliste und in der Übersicht ein grünes ✓, zusätzlich zur eigenen Bewertung. Das gewählte Modell ist in der Liste jetzt farbig hinterlegt.

## [0.62.1.0] - 2026-12-29
### Modelle
- **Krea 2 Turbo INT8** (`krea2_turbo_int8_convrot.safetensors`) wird als offizielles Modell erkannt und geht damit auch bei Fotos.

## [0.62.0.0] - 2026-12-29
### Modelle
- Neu: **Modelle bewerten** mit ★ gut, ? noch testen und ✕ aussortieren, über das Zeichen neben **Modell** oder in der Übersicht. Die Zeichen stehen in der Modellliste rechts, gute Modelle zuerst, aussortierte zuletzt. In der Übersicht lässt sich danach filtern.

## [0.61.0.0] - 2026-12-29
### Bild bearbeiten
- **Krea 2 Raw** kann jetzt auch Bilder bearbeiten, im Formular und unter **Tools** bei Fotos und Selfies. Es lohnt sich vor allem, wenn etwas aus dem Bild verschwinden soll. Mit ausgewähltem Bild gelten 20 Schritte und CFG 3, ohne Bild weiter 52 und 3,5. Selbst eingestellte Werte bleiben, und der Stern merkt sich beide getrennt.

## [0.60.0.0] - 2026-12-29
### Modelle
- Neu: **Krea 2 Raw** (`krea2_raw_int8_convrot.safetensors`) lässt sich zum Vergleichen benutzen, nur für Bilder aus Text. Es beginnt mit 52 Schritten und CFG 3,5, auch **Was soll nicht zu sehen sein?** wirkt damit. LoRAs für Krea 2 passen dazu.

## [0.59.1.0] - 2026-12-29
### Aussehen
- Knöpfe, Häkchen, Regler und Markierungen sind jetzt violett wie das Logo statt grün, auch im Editor und auf der Passwortseite.

## [0.59.0.0] - 2026-12-29
### Bild bearbeiten
- **Ähnlichkeit zum Bild** ist jetzt ein Schieberegler von 1 bis 4 statt der Auswahl „Normal“ und „Stark“. Darunter steht, ob Haltung und Ausschnitt gleich bleiben. Alte Presets, wartende Aufträge und Bilder werden umgerechnet: „Normal“ ist 2, „Stark“ ist 3.
- Der Wert steht auch bei den Angaben zum Bild.

## [0.58.0.0] - 2026-12-29
### Bedienung
- Neu: **Schnellsuche** mit der Lupe oben rechts oder **Strg+K**. Sie springt zu jedem Bereich des Formulars, zu den Tools und zu einzelnen Einstellungen und öffnet die Fenster.

## [0.57.0.0] - 2026-12-29
### Formular
- Neu: Ist beim Auswählen eines Bildes unter **Foto oder Bild bearbeiten** noch eine Charakter-LoRA angekreuzt, weist ein Fenster darauf hin und wählt sie auf Wunsch ab. Andere LoRAs bleiben an.

## [0.56.1.0] - 2026-12-29
### LoRAs
- Neu: Sind LoRAs angekreuzt, steht neben der Überschrift ein ✕. Es wählt alle auf einmal ab, auch bei zugeklappter Liste.

## [0.56.0.0] - 2026-12-29
### Formular
- Neu: Bei **Foto oder Bild bearbeiten**, **Zweites Bild** und **Körperhaltung aus einem Bild übernehmen** lässt sich das Bild auch direkt **Aus „Meine Bilder“** wählen. Für Fotos gelten dieselben Sperren wie bei einer Datei vom Computer.

## [0.55.1.0] - 2026-12-29
### Einstellungen
- Der zweite Modellordner hat jetzt ein eigenes Feld. Es bleibt leer, solange nur der eingebaute Ordner benutzt wird, und dieser steht zum Vergleich darunter.

## [0.55.0.0] - 2026-12-29
### Meine Bilder
- Neu: Die Ordner lassen sich mit der Maus an eine beliebige Stelle ziehen, auch Unterordner innerhalb ihrer Zeile. Die Reihenfolge bleibt gespeichert und gilt auch im Explorer und in den Auswahllisten.
- Neu: Jeder Ordner kann eine eigene Farbe bekommen.

## [0.54.0.0] - 2026-12-29
### Modelle und LoRAs
- Neu: Ist im Zahnrad ein zweiter Modellordner eingetragen, lassen sich Modelle und LoRAs in der Übersicht auslagern (Pfeil nach rechts) und zurückholen (Pfeil nach links). Das Original verschwindet erst, wenn die Kopie vollständig ist.
- Neu: Einen neuen Modellordner legt mAIndory beim Speichern samt allen Unterordnern an.

## [0.53.0.0] - 2026-12-29
### LoRAs, Modelle und Presets
- Neu: Auch LoRAs, Modelle und Presets lassen sich als **Privat** markieren, beim Stift und unter **Bearbeiten**. **Alt+P** blendet sie zusammen mit den privaten Ordnern aus und wieder ein. Bei sichtbaren Bildern steht statt des Namens dann „Private LoRA“ oder „Privates Modell“.
- Der Name oben ist jetzt violett wie das Logo und wird rosa, solange Privates ausgeblendet ist.

## [0.52.0.0] - 2026-12-29
### Meine Bilder
- Neu: Ordner lassen sich im Explorer als **Privat** markieren, Unterordner gehören automatisch dazu. **Alt+P** blendet private Ordner und ihre Bilder in ganz mAIndory aus und wieder ein. Das Einblenden fragt nach dem Passwort vom Start, falls eins festgelegt ist. Ausgeblendetes bleibt auch nach einem Neustart ausgeblendet.
- Behoben: Im Explorer war der Name des geöffneten Ordners kaum lesbar, solange die Maus darauf stand.

## [0.51.0.0] - 2026-12-29
### Hilfe
- Neu: **Systeminfo** zeigt Grafikkarte, Grafikspeicher, Treiber, Prozessor, Arbeitsspeicher und die Versionen von Windows, ComfyUI, Python und PyTorch. Darunter steht, wie viel Speicherplatz Bilder, Trainingsbilder, Modelle, LoRAs und das Programm belegen und wie viel auf den Laufwerken frei ist.

## [0.50.0.0] - 2026-12-29
### Bild erweitern
- Neu: **Ganze Figur von Kopf bis Fuß** macht aus einem Porträt ein Ganzkörperbild. mAIndory sucht den Kopf, setzt das Porträt passend verkleinert oben ein und malt den Körper darunter. Der Text wird dafür angepasst und lässt sich ändern.
- Behoben: LoRAs, die verschoben oder für einen anderen Namen verknüpft wurden, fehlen beim Erweitern und beim Ändern eines Bereichs nicht mehr.

## [0.49.1.0] - 2026-12-29
### Datenschutz
- Behoben: Mit eingeschalteter Verschlüsselung blieb beim **Verschönern** eines Fotos ein Zwischenbild (`werkzeug2.png`) unverschlüsselt im Eingabeordner liegen.
- Behoben: Wurde mAIndory beim Teilen beendet, konnten lesbare Kopien im Temp-Ordner bleiben. mAIndory räumt jetzt erst auf und beendet sich danach. Reste nach einem Absturz verschwinden beim nächsten Start.
- Behoben: Zwei gleichzeitig offene Fenster konnten sich gegenseitig die Vorlage eines wartenden Auftrags überschreiben. Jedes Fenster benutzt jetzt eigene Dateinamen.
### Weitere Korrekturen
- Behoben: Hochkant aufgenommene Handyfotos lagen beim Freistellen und Ausschneiden mit Verschlüsselung und beim Teilen ohne Prompt auf der Seite.
- Behoben: Ein durchsichtiger Hintergrund bleibt beim Teilen ohne Prompt erhalten.
- Behoben: Zwei Einstellungen, die im selben Moment gespeichert wurden, konnten sich überschreiben.
- Behoben: Passt ein Modell nicht zum Foto, nennt der Hinweis jetzt das Modell, das wirklich gewählt wurde.
- Behoben: Eine Wildcard mit `__` mitten im Namen konnte die Seite einfrieren.
- Behoben (Linux): Fehlte in `mAIndory.ini` eine Zeile, wurde der neue Wert nicht gespeichert.

## [0.49.0.0] - 2026-12-29
### Presets
- Neu: **Bearbeiten** öffnet ein Fenster, in dem sich jedes Preset ansehen, ändern, umbenennen und löschen lässt, ohne es vorher zu laden.
- Neu: Presets merken sich auch **Zwei Figuren in einem Bild**: beide Figuren mit Stärke, Kleidung und Aussehen, die Anordnung auf der Bühne und die Haltung der Puppen. Ältere Presets lassen die Figuren im Formular unverändert.

## [0.48.0.0] - 2026-12-29
### Zwei Figuren in einem Bild
- Neu: **Haltung der Puppen** fest vorgeben. Bisher stand sie nur als Satz im Prompt, und das Modell hielt sich nicht immer daran. Jetzt entsteht zuerst ein Bild nach Strichmännchen, die aus den Puppen gezeichnet werden, danach kommen die zwei Figuren mit ihren LoRAs hinein. Das dauert länger und lässt sich abschalten. Die Arme bestimmt weiter der Text.
- Behoben: Mit eingeschalteter Verschlüsselung blieb das Bild, aus dem die Bühne die Positionen übernimmt, unverschlüsselt im Eingabeordner liegen.

## [0.47.0.0] - 2026-12-28
### Zwei Figuren in einem Bild
- Neu: Die Bühne übernimmt die Positionen aus einem Bild mit zwei Personen, aus **Meine Bilder** oder vom Computer. Gelesen werden nur die Körperpunkte, Gesicht und Kleidung nicht. Wer vorne ist, wird geschätzt.
- Neu: **Tauschen** wechselt die Plätze beider Figuren.

## [0.46.1.0] - 2026-12-28
- Geändert: **Mehr Abwechslung zwischen den Bildern** geht jetzt auch bei zwei Figuren mit beiden LoRAs.

## [0.46.0.0] - 2026-12-28
### Zwei Figuren in einem Bild
- Neu: Auf einer kleinen Bühne stehen zwei Gliederpuppen. Ziehen verschiebt sie, der grüne Knopf dreht sie in alle Richtungen, der Regler holt sie näher oder schiebt sie weiter weg. Wer näher ist, steht vorne. mAIndory macht daraus die Bereiche beider LoRAs und schreibt dazu, wer wo ist und wer liegt.
- Neu: Anordnungen lassen sich unter einem Namen speichern.
- Entfernt: **Anordnung**, **Haltung beider Figuren** und der Haken für die ganze Bildbreite. Das macht jetzt die Bühne.
- Geändert: Kleidung und der Weg über zwei Einzelbilder stehen unter **Mehr Einstellungen**.

## [0.45.0.0] - 2026-12-28
### Zwei Figuren in einem Bild
- Neu: Im Feld **Haltung beider Figuren** lässt sich frei beschreiben, wer wie liegt, sitzt oder steht.
- Neu: **Vordere Figur braucht die ganze Bildbreite** ist für liegende Figuren. Die hintere bekommt dann den Bereich darüber.
- Geändert: mAIndory schreibt nicht mehr von selbst dazu, dass beide Figuren stehen.

## [0.44.0.0] - 2026-12-28
### Prompts einfügen
- Geändert: Auch ein eingefügter Prompt mit Modell, LoRAs oder Werten öffnet jetzt das Fenster zum Auswählen und Ändern. Bisher wurde alles sofort übernommen. **Nichts übernehmen** stellt den Text wieder her, der vorher im Feld stand.
- Geändert: Wird dort für einen unbekannten Namen eine andere Datei gewählt, merkt sich mAIndory das. Der Knopf **Verknüpfen** entfällt. Dateien mit ähnlichem Namen stehen in der Auswahl oben.
### Zwei Figuren in einem Bild
- Neu: **Anordnung** legt fest, ob beide Figuren nebeneinander stehen oder eine vorne und die andere versetzt dahinter. Das geht mit **Beide LoRAs, jede auf ihrer Seite**.
- Geändert: Die Felder für eine einzelne Figur heißen jetzt **Aussehen der ersten Figur** und **Aussehen der zweiten Figur**. Darunter steht, was hineingehört.

## [0.43.0.0] - 2026-12-28
### Angaben aus Bildern übernehmen
- Neu: Enthält ein Bild einen gespeicherten Prompt, zeigt ein Fenster, was sich übernehmen lässt: Prompt, Modell, LoRAs mit Stärke, Startwert, Schritte, Größe und mehr. Jeder Punkt lässt sich einzeln ankreuzen, Prompt und Werte auch ändern. **Nichts übernehmen** lässt das Formular, wie es ist.
- Das Fenster erscheint bei **Foto oder Bild bearbeiten**, **Bild bearbeiten**, **Einstellungen ins Formular übernehmen** und **Prompt auslesen**. Es liest auch Bilder aus ComfyUI, Automatic1111 und Civitai.
- Neu: Fehlt eine LoRA oder ein Modell, lässt sich im Fenster eine andere Datei auswählen.

## [0.42.0.0] - 2026-12-28
### Bilder ändern mit Krea 2
- Neu: **Bild erweitern** malt an einer oder mehreren Seiten etwas dazu, um ein Achtel, ein Viertel oder die Hälfte des Bildes. Der Knopf steht im geöffneten Bild unter **Meine Bilder**, Taste **W**.
- Neu: **Bereich ändern** hat ein zweites Verfahren. **Gründlich** fügt die Änderung besser ins Bild ein, dauert aber etwa dreimal so lange. **Schnell** arbeitet wie bisher.
- Neu: Beim Bearbeiten eines Fotos oder Bildes berechnet **Nur den geänderten Teil neu berechnen** nach den ersten Schritten nur noch die Stelle, die sich ändert. Das geht schneller, und der Rest bleibt unverändert.
### Bilder aus Text
- Neu: **Mehr Abwechslung zwischen den Bildern** macht Gesichter, Kleidung und Bildausschnitt mit Krea 2 verschiedener. Das Bild hält sich dafür weniger genau an den Prompt.
### Installer
- Lädt die drei nötigen Erweiterungen und eine Datei für **Bild erweitern** und **Gründlich** (0,2 GB). Bei einer vorhandenen Installation den Installer noch einmal starten und danach mAIndory neu starten. Ohne sie sind die neuen Knöpfe ausgeblendet.

## [0.41.0.0] - 2026-12-28
### Zwei Figuren in einem Bild
- Neu: Mit Krea 2 entstehen beide Figuren direkt mit ihren LoRAs, die erste links, die zweite rechts. Jede LoRA wirkt nur auf ihrer Seite, so bleiben zwei verschiedene Gesichter. Der bisherige Weg über zwei Einzelbilder bleibt bei **So entsteht das Bild** wählbar.
- Neu: Die Stärke ist für jede Figur frei einstellbar. mAIndory merkt sie sich für jede LoRA.
- Neu: Kleidung und Ausdruck lassen sich für jede Figur einzeln beschreiben.
- Behoben: **Einstellungen ins Formular übernehmen** leert die Auswahl der zwei Figuren, wenn auf dem Bild keine zwei Figuren aus LoRAs sind.
- Installer: lädt die nötige Erweiterung Krea2 Two Character Composer. Bei einer vorhandenen Installation den Installer noch einmal starten und danach mAIndory neu starten.

## [0.40.0.0] - 2026-12-28
### LoRA umwandeln
- Neu: Nach dem Umwandeln steht im Fenster, wie stark die Textteile der LoRA sind. Sie verarbeiten den Prompt, zu stark trainiert übertönen sie ihn.
- Neu: Auf Wunsch entsteht zusätzlich eine Kopie ohne Textteile, mit dem Zusatz `-ohne-Text`. Das kann helfen, wenn eine LoRA den Prompt nicht beachtet. Das Original bleibt unverändert.
- Neu: Beides geht auch mit Krea-2-LoRAs, die schon im Ordner `loras` liegen.

## [0.39.0.0] - 2026-12-28
### Explorer
- Neu: In der Großansicht legt **Entf** oder der Knopf oben links das Bild in den Papierkorb und zeigt gleich das nächste. **Strg+Z** holt es zurück. Daneben steht, das wievielte Bild gerade zu sehen ist.
- Neu: Die Liste zeigt hinter jedem Bild auch Modell, LoRAs und den Anfang des Prompts. Favoriten tragen einen Stern.
- Neu: Der Regler **Bildgröße** macht die Bilder in Kacheln und Liste kleiner oder größer. mAIndory merkt sich die Größe.
- Geändert: Nach dem Blättern in der Großansicht ist das zuletzt gezeigte Bild markiert, nicht mehr das erste.

## [0.38.0.0] - 2026-12-28
### Explorer
- Neu: Die Bilder sind nach Tagen gruppiert, mit Überschriften wie „Heute“, „Gestern“ oder „20.12.2026“. Ein Klick darauf markiert den ganzen Tag, mit Strg kommen weitere dazu.
- Neu: Die Reihenfolge lässt sich umdrehen, **Neueste zuerst** oder **Älteste zuerst**. mAIndory merkt sie sich.
- Neu: Jede Spalte hat ein Suchfeld und einen Knopf **Filter** für Modell, LoRA, Trainingsbilder und Favoriten. **Alle markieren** und Verschieben betreffen nur die angezeigten Bilder.

## [0.37.0.0] - 2026-12-28
### Explorer
- Neu: **Als Liste mit Datum zeigen** wechselt im Explorer zu einer Liste. Vorn steht ein kleines Bild, dahinter Datum und Uhrzeit der Erstellung. Ein Klick auf das kleine Bild zeigt es groß. mAIndory merkt sich die Ansicht.

## [0.36.0.0] - 2026-12-28
### Debian
- Neu: mAIndory läuft als **Testfassung** auch unter Debian 12 und 13. `python3 install.py` richtet alles ein, danach steht mAIndory im Startmenü. Die Schritte stehen in der README. Bilder mit einer Grafikkarte zu erstellen ist dort noch nicht geprüft.
- Unter Debian gibt es die Verschlüsselung der Bilder noch nicht, der Abschnitt ist in den Einstellungen ausgeblendet. Das Passwort beim Start funktioniert.
### Texte
- Geändert: Einige Meldungen nennen jetzt den „Papierkorb des PCs“ und den „Installer“, damit sie unter beiden Systemen stimmen.

## [0.35.0.0] - 2026-12-28
### Start
- Neu: Beim Start und beim Neuladen mit Strg+R zeigt ein Startbildschirm mit Logo, was gerade geladen wird. Der obere Balken steht für den ganzen Start, der untere für den aktuellen Schritt, zum Beispiel „Bilder werden eingelesen: 240 von 773“. **Überspringen** oder Esc öffnet mAIndory sofort, der Rest lädt im Hintergrund.
- Geändert: Die Angaben zu den eigenen Bildern werden deutlich schneller eingelesen, weil vier Bilder gleichzeitig geladen werden.

## [0.34.3.0] - 2026-12-28
### Meine Bilder
- Behoben: Trainingsläufe, deren Bilder alle gelöscht sind, standen weiter im Filter **Trainingsbilder**. Sie verschwinden jetzt von selbst. Liegen die Bilder noch im Papierkorb, steht der Lauf nur dort zur Auswahl.

## [0.34.2.0] - 2026-12-28
### Meine Bilder
- Behoben: Ein Trainingslauf im Filter **Trainingsbilder** zeigte nichts an, wenn seine Bilder in einem anderen Ordner lagen als dem gerade geöffneten. Die Auswahl sucht jetzt in allen Ordnern. Ein Klick auf einen Ordner grenzt sie danach wieder ein.

## [0.34.1.0] - 2026-12-28
### Trainingsbilder
- Geändert: Beim Prüfen der Köpfe steht der Fortschritt jetzt direkt über dem Knopf zum Speichern, zum Beispiel „12 von 31 Bildern fertig“. Vorher stand der Hinweis nur ganz oben.

## [0.34.0.0] - 2026-12-28
### Trainingsbilder
- Geändert: Auf Trainingsbildern mit Oberkörper oder ganzer Figur ist jetzt mehr Platz über dem Kopf, und Ganzkörperbilder zeigen die Figur wirklich bis zu den Füßen. Bisher klebte der Kopf oft am oberen Rand. Eine damit trainierte LoRA kann Köpfe abschneiden.
- Neu: Vor dem Speichern prüft mAIndory jedes Trainingsbild. Fehlt der Kopf oder klebt er am Rand, steht das beim Bild, und vor dem Speichern kommt eine Rückfrage. Dafür wird das Modell gebraucht, das auch Bereiche im Bild findet.
- Geändert: Die Hinweise zum Training sagen genauer, welche und wie viele Bilder gut sind und dass zum Rufnamen „man“ oder „woman“ gehört.
- Entfernt: Die 5 Nahaufnahmen ohne Kopf bei **Körper rundherum**. Es sind jetzt 7 Bilder statt 12.

## [0.33.0.0] - 2026-12-28
### Meine Bilder
- Neu: Im geöffneten Bild steht bei den Angaben, wann es **erstellt** wurde, mit Datum und Uhrzeit. Hat eine Datei keine Zeit im Namen, zum Beispiel ein hinzugefügtes Foto, steht dort das **Dateidatum**.
- Behoben: Verschlüsselte Bilder ohne Zeit im Namen fehlten im Filter nach Datum. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.

## [0.32.2.0] - 2026-12-28
### Installer
- Geändert: Installer und Texte aufgeräumt. In der README steht jetzt ein Prompt, mit dem eine KI durch die Installation führt.

## [0.32.1.0] - 2026-12-28
### Aussehen
- Neu: Programmsymbol passend zum Logo, für Desktop, Taskleiste und Fenster.

## [0.32.0.0] - 2026-12-28
### Aussehen
- Neu: Logo in der Kurzhilfe (Fragezeichen oben rechts) und in der README.

## [0.31.1.0] - 2026-12-28
### Tools
- Geändert: **Alles zurücksetzen** in **Gesicht verschönern** ist jetzt rötlich und hebt sich von den fertigen Looks ab. **Natürliche Hautstruktur** ist blau, weil dafür mit FLUX 3 eine eigene LoRA läuft.

## [0.31.0.0] - 2026-12-28
### Tools
- Neu: **Kopfbedeckung** in **Gesicht verschönern**: abnehmen oder aufsetzen, mit Baseballcap, Sonnenhut, Strohhut, Filzhut, Cowboyhut, Schiebermütze, Baskenmütze und Wollmütze.

## [0.30.1.0] - 2026-12-28
### Tools
- Behoben: Beim Vergleich in **Gesicht verschönern** war die Beschriftung des Schiebers missverständlich. **Vorher** und **Nachher** stehen jetzt direkt im Bild.

## [0.30.0.0] - 2026-12-28
### Tools
- Neu: **Natürliche Hautstruktur** in **Gesicht verschönern** gibt zu glatter Haut wieder feine Poren. Mit FLUX 3 nimmt mAIndory dafür eine eigene LoRA, wenn sie im Ordner `loras` liegt. Der Link steht in der README.

## [0.29.2.0] - 2026-12-28
### Tools
- Neu: **Gesicht verschönern** kennt beim Ausdruck die Stufe **Lächeln, Zähne leicht sichtbar**. Das bisherige „Lächeln mit Zähnen“ heißt jetzt **Breites Lächeln mit Zähnen**.

## [0.29.1.0] - 2026-12-28
### Tools
- Neu: **Gesicht verschönern**, **Größer machen** und **Hintergrund entfernen** zeigen beim Rechnen Fortschritt, Schritte und Restzeit. Bei mehreren Bildern oder Varianten steht dabei, wann alle fertig sind.

## [0.29.0.0] - 2026-12-28
### Tools
- Neu: **Gesicht verschönern** für Selfies und andere Fotos, auch von der Festplatte. Haut, Hautton, Alter in 5-Jahres-Schritten, Lächeln, Gesichtsform, Augen, Zähne, Bart, Brille, Haare, Make-up, Licht und Hintergrund stehen zur Auswahl und lassen sich kombinieren, dazu vier fertige Looks. Geändert wird nur das Gesicht oder das ganze Foto, mit bis zu vier Varianten, wählbarem Modell und einem Schieber für vorher und nachher.
### Installation
- Neu: Für gezielte Änderungen mit Krea 2 lädt `Install.cmd` jetzt auch die LoRA **General Edit V2** (0,9 GB). Dafür `Install.cmd` noch einmal starten.

## [0.28.0.0] - 2026-12-28
### Meine Bilder
- Neu: **Gesicht ausschneiden** im geöffneten Bild. Der Kopf kommt unverändert auf hellgrauen Hintergrund und liegt danach als eigenes Bild in **Meine Bilder**, zum Beispiel als Vorlage für neue Bilder mit demselben Gesicht. Taste **G**.
- Geändert: Sind mehrere Leute auf dem Bild, richtet sich auch **Trainingsbilder für LoRA machen** nach dem größten Kopf.

## [0.27.0.0] - 2026-12-28
### Meine Bilder
- Neu: **Alle exportieren …** im Explorer kopiert alle Bilder mit der Ordnerstruktur in einen Ordner auf der Festplatte, immer unverschlüsselt. Beim nächsten Export in denselben Ordner kommen nur neue und geänderte Bilder dazu.

## [0.26.0.0] - 2026-12-27
### Modelle
- Geändert: **Modelle und LoRAs** ist neu aufgeteilt. Links stehen die Modelle als Liste, rechts die LoRAs, die zum gewählten Modell passen. Beide Seiten haben ein eigenes Suchfeld und scrollen für sich, die LoRAs lassen sich dort auch nach Tags filtern. Angekreuzte stehen beim Öffnen vorn.
- Geändert: LoRAs ohne passendes Modell oder mit unbekannter Basis stehen getrennt unter **Weitere LoRAs**.
### Bilder erstellen
- Neu: Beim Laden steht dabei, welches Modell oder welche LoRA gerade geladen wird.
- Geändert: Der Knopf **Weiter zum Prompt** in **Modelle und LoRAs** heißt jetzt **Schließen**, wie in den anderen Fenstern.

## [0.25.2.0] - 2026-12-27
### Bilder erstellen
- Neu: Bildgröße **Klein (0,5 Megapixel)**. Voreingestellt bleibt **Normal**.

## [0.25.1.0] - 2026-12-27
### Meine Bilder
- Geändert: **Explorer** steht jetzt oben in der Leiste neben **Meine Bilder** und geht auch, wenn **Meine Bilder** zugeklappt ist. Taste **Alt+9**.

## [0.25.0.0] - 2026-12-27
### Meine Bilder
- Neu: **Explorer** mit zwei Spalten, jede mit Ordnerbaum und Bildern. Bilder und ganze Ordner lassen sich mit der Maus verschieben, Ordner anlegen, umbenennen und löschen. **Rückgängig** nimmt Verschieben und Umbenennen zurück.

## [0.24.0.0] - 2026-12-27
### Meine Bilder
- Neu: Tasten für fast alle Knöpfe, im geöffneten Bild und bei angehakten Bildern. Sie stehen in der Hilfe und im Hinweis am Knopf.
- Neu: **In den Papierkorb** auch im geöffneten Bild. **Strg+Z** holt zuletzt Weggelegtes zurück.
- Geändert: **Entf** legt das geöffnete Bild ohne Rückfrage in den Papierkorb von **Meine Bilder** und zeigt das nächste. Löschen geht jetzt mit **Umschalt+Entf**.

## [0.23.0.0] - 2026-12-27
### LoRAs
- Neu: Beim Stift neben einer LoRA lassen sich eigene **Trigger Words** eintragen, beliebig viele, je Zeile eines und getrennt vom Rufnamen. Sie stehen dann beim **i**, in **Charaktere** und in **Szenen** zum Anklicken bereit.
- Geändert: Was Civitai findet, kommt zu den eigenen Trigger Words dazu und ersetzt sie nicht.

## [0.22.0.0] - 2026-12-27
### Bilder erstellen
- Neu: Feld **Trigger Words** in **Charaktere** und **Szenen**. Was dort steht, kommt vor den Prompt. Bekannte Wörter der angekreuzten LoRAs stehen darunter und lassen sich anklicken. **Charaktere** merkt sie sich beim Speichern mit.

## [0.21.1.0] - 2026-12-27
### Bilder erstellen
- Geändert: In **Charaktere** lassen sich auch LoRAs von Personen ankreuzen und mitspeichern. mAIndory weist darauf hin, dass dann alle Läufe ein ähnliches Gesicht haben.
- Behoben: Steht im Formular ein Foto, das LoRAs sperrt, benutzt **Charaktere** eine dort noch angekreuzte LoRA nicht mehr unbemerkt mit.

## [0.21.0.0] - 2026-12-27
### Bilder erstellen
- Neu: In **Szenen** lässt sich unter **Bild der Figur** direkt ein Bild aus **Meine Bilder** wählen. Die Figur daraus kommt dann in alle angekreuzten Szenen.
- Behoben: Beim Ankreuzen einer LoRA in **Szenen** wurde das Suchfeld geleert.

## [0.20.2.0] - 2026-12-27
### Bilder erstellen
- Neu: Die LoRA-Auswahl in **Charaktere** und **Szenen** lässt sich nach Tags filtern, wie im Formular.

## [0.20.1.0] - 2026-12-27
### Modelle
- Beim Filtern nach Tags genügt jetzt einer der gewählten Tags, bei LoRAs und Modellen. Bisher mussten alle passen.

## [0.20.0.0] - 2026-12-27
### Bilder erstellen
- Neu: LoRAs lassen sich direkt in den Fenstern **Charaktere** und **Szenen** ankreuzen, mit Stärke. In **Szenen** steht jetzt auch das Modell. Beides gilt auch im Formular.
- Gespeicherte Charaktere merken sich die LoRAs mit.

## [0.19.0.0] - 2026-12-27
### Bilder erstellen
- Neu: **Listen-Editor**. Unter **Eigene Liste → Editor öffnen** lassen sich Kleidung, Frisuren, Länder, Szenen und alle anderen Einträge in einem Formular ergänzen, ändern und löschen, ohne die Datei von Hand zu bearbeiten. Bei Kleidung zeigt er, was im Prompt steht.
- Behoben: Eigene Kleidung ohne Oberteil oder mit Angaben nur für ein Geschlecht wurde angenommen, der Prompt war dann unvollständig. Jetzt sagt mAIndory beim Laden, was fehlt.
- Behoben: Eine eigene Frisur ohne Zusatz konnte bei krausem Haar das Erstellen verhindern.
- Bei jeder Kleidung ohne Schuhe wechselt der Ausschnitt von **Porträt** auf **Ganze Figur**, bisher nur bei Unterwäsche.

## [0.18.0.0] - 2026-12-27
### Bilder erstellen
- Neu: Länder, Merkmale und Szenen stehen in eigenen Dateien. In den Fenstern **Charaktere** und **Szenen** lässt sich unter **Eigene Liste** eine Kopie speichern, mit einem Texteditor ändern und wieder laden. Das Original bleibt unverändert, und bei einem Fehler zeigt mAIndory die Stelle.

## [0.17.3.0] - 2026-12-27
### Bilder erstellen
- Neu: Gruppe **Nordamerikanisch** in **Charakter erschaffen** mit USA und Kanada. Afroamerikanisch und Indigene Nordamerikas stehen jetzt auch dort. Bei **Latino** sind Chile, Dominikanische Republik, Peru, Puerto Rico und Venezuela dazugekommen.

## [0.17.2.0] - 2026-12-27
### Bilder erstellen
- Neu: 22 weitere europäische Länder in **Charakter erschaffen**, zum Beispiel Rumänien, Portugal, Österreich und Ungarn. Die Länder in Europa sind jetzt alphabetisch sortiert.

## [0.17.1.1] - 2026-12-27
### Technik
- Die Seite spricht ComfyUI jetzt über die neuen Adressen mit `/api` an. Die Warnungen „called without the /api prefix“ im Textfenster fallen damit weg, und mAIndory läuft auch weiter, wenn ComfyUI die alten Adressen entfernt.

## [0.17.1.0] - 2026-12-27
### Bilder erstellen
- **Genaue Werte** und **Startwert behalten** stehen jetzt direkt unter dem Modell.

## [0.17.0.1] - 2026-12-27
### Modelle
- Behoben: **Von der Modellseite laden** meldete immer, die Seite sei nicht erreichbar. Nach dem Update muss mAIndory einmal neu gestartet werden.

## [0.17.0.0] - 2026-12-27
### Modelle
- Neu: Empfohlene Werte je Modell. Beim Stift neben **Modell** lassen sich Sampler, Scheduler, Schritte und CFG eintragen oder von der Modellseite bei Civitai und Hugging Face laden. **Übernehmen** setzt sie ins Formular.

## [0.16.1.0] - 2026-12-27
### Bilder erstellen
- Neu: Zwischengrößen. **Bildgröße** geht jetzt von 1 bis 4 Megapixel in halben Schritten, **Größer machen** von 1,5- bis 4-fach.

## [0.16.0.0] - 2026-12-27
### Bilder erstellen
- Neu: **Presets** merken sich jetzt auch Prompt, Szenen und Merkmale zum Abwechseln, dazu den Startwert, wenn er behalten wird. Sie stehen ganz oben und ersetzen **Eigene Vorlage**. Schon gespeicherte Vorlagen sind weiter da.

## [0.15.6.0] - 2026-12-27
### Bilder erstellen
- Neu: Lockenfrisuren in **Charakter erschaffen**, für Frauen lang und kurz, für Männer kurz und mittellang. Die Haarstruktur stellt sich passend dazu ein.

## [0.15.5.0] - 2026-12-27
### Bedienung
- Geändert: **Szenenkatalog** und **Charakter erschaffen** sind jetzt oben in der Leiste, als **Szenen** und **Charaktere**, auch mit Alt+7 und Alt+8.

## [0.15.4.0] - 2026-12-27
### Bilder erstellen
- Neu: Von selbst ausgefüllte Felder in **Charakter erschaffen** stehen in blauer Schrift da.
- Behoben: Nach dem Schließen und Öffnen wusste der Baukasten nicht mehr, was selbst gewählt war, und eine andere Herkunft überschrieb es.

## [0.15.3.0] - 2026-12-27
### Bilder erstellen
- Neu: In **Charakter erschaffen** trägt die Herkunft typische Merkmale ein, zum Beispiel Finnland blonde Haare und blaue Augen. Auch Alter, Frisur und Gesichtsform passen andere Felder an. Selbst Ausgewähltes bleibt stehen.
- Neu: Herkunft **Finnland**.

## [0.15.2.1] - 2026-12-27
### Bilder erstellen
- Behoben: **Zurücksetzen** ließ die gewählte Wildcard-Liste samt Häkchen offen. Sie ist danach zu, die geladenen Dateien bleiben gespeichert.

## [0.15.2.0] - 2026-12-27
### Meine Bilder
- Neu: **Charakter anpassen** öffnet den Baukasten mit allen Merkmalen der Person auf dem Bild, auch den gewürfelten. Die Merkmale stehen jetzt auch bei den Angaben zum Bild. Geht auch bei Bildern, die schon mit dem Baukasten entstanden sind.

## [0.15.1.0] - 2026-12-27
### Bilder erstellen
- Neu: In **Charakter erschaffen** lässt sich das Modell direkt auswählen.
- Neu: Die Auswahl der Merkmale lässt sich unter einem Namen speichern und wieder laden.
- Neu: Kleidung **Unterwäsche**, schlicht wie im Katalog, um den Körperbau zu sehen.

## [0.15.0.2] - 2026-12-27
### Bilder erstellen
- Geändert: Beim Bart in **Charakter erschaffen** heißt „Glatt rasiert“ jetzt „Kein Bart“.

## [0.15.0.1] - 2026-12-27
### Bilder erstellen
- Behoben: Bei **Charakter erschaffen** war die Größe beim Porträt gesperrt. Sie lässt sich jetzt immer auswählen und stellt den Ausschnitt auf „Ganze Figur“.

## [0.15.0.0] - 2026-12-27
### Bilder erstellen
- Neu: **Charakter erschaffen**, ein Baukasten für neue Figuren. Merkmale wie Alter, Herkunft, Frisur und Körperbau auswählen oder würfeln lassen, dazu die Zahl der Läufe. Jeder Lauf ergibt eine andere Person vor neutralem Hintergrund.

## [0.14.1.0] - 2026-12-27
### Bilder erstellen
- Neu: Geladene **Wildcard-Dateien** lassen sich umbenennen. Gespeichert bleiben sie wie bisher dauerhaft.

## [0.14.0.0] - 2026-12-27
### Bilder erstellen
- Neu: **Wildcard-Listen** zeigen ihren Inhalt. Zeilen lassen sich ankreuzen und als Szenen eintragen, jede wird ein eigenes Bild.
- Neu: Nennt eine Zeile oder Szene eine LoRA (`<lora:name:0.8>`), wird sie nur für dieses Bild dazugeschaltet. Ein genanntes Modell wird nur angezeigt. Früher geladene Dateien dafür einmal neu laden.
- Geändert: **Einfügen** heißt jetzt **Zufällig ziehen**. Bei Krea 2 fallen Gewichte wie in `(rost:1.2)` weg.

## [0.13.2.0] - 2026-12-27
### Bilder erstellen
- Behoben: In der Szene **Aus dem Meer zum Handtuch** war die Person manchmal von hinten zu sehen. Sie kommt jetzt auf die Kamera zu.

## [0.13.1.0] - 2026-12-27
### Meine Bilder
- Neu: Ist ein Bild angekreuzt, wählt **Alle** in der Leiste unten alle Bilder aus, die Filter und Ordner gerade zeigen.

## [0.13.0.0] - 2026-12-27
### Meine Bilder
- Neu: **Unterordner**. In einem geöffneten Ordner legt **Neuer Unterordner** weitere an, **Ordner verschieben** steckt einen vorhandenen Ordner in einen anderen. Ein Ordner zeigt auch die Bilder seiner Unterordner.

## [0.12.2.0] - 2026-12-27
### Bilder erstellen
- Neu: Szenen **Wasserski** und **Jetski** im **Szenenkatalog**.
- Geändert: **Surfen**, **Mit Surfbrett** und **Stand-up-Paddling** im **Szenenkatalog** jetzt mit Badeshorts statt Shirt oder Neoprenanzug.

## [0.12.1.0] - 2026-12-27
### Bilder erstellen
- Neu: 13 Szenen im **Szenenkatalog**: Surfen, drei vom Tag am Strand und die Gruppe **Mit Tieren**, zum Beispiel Reiten, Katze und Alpaka.
- Geändert: **Stand-up-Paddling** ist neu geschrieben. Bei **Bergwanderung** und **Fußball im Park** steht die Kamera höher, weil Beine von unten zu dick wirken.

## [0.12.0.0] - 2026-12-27
### Bilder erstellen
- Neu: Der **Szenenkatalog** geht auch ohne Charakter-LoRA. Ist ein selbst erstelltes Bild zum Bearbeiten ausgewählt, kommt die Figur aus diesem Bild. mAIndory trägt den Text dafür ein und stellt **Ähnlichkeit zum Bild** auf „Stark“.

## [0.11.4.0] - 2026-12-26
### Bilder erstellen
- Geändert: Der **Szenenkatalog** trägt bei **Wer ist zu sehen?** den Rufnamen der LoRA ein statt ihres Anzeigenamens.

## [0.11.3.0] - 2026-12-26
### Bilder erstellen
- Neu: Szene **In der Sauna** im **Szenenkatalog**, mit umgebundenem Handtuch.
- Behoben: In der Szene **Im Pool** trug die Person einen Badeanzug statt einer Badehose. Die anderen schwimmen jetzt, statt Ball zu spielen.

## [0.11.2.0] - 2026-12-26
### Bilder erstellen
- Behoben: Bei Ganzkörper-Szenen aus dem **Szenenkatalog** konnte der Kopf abgeschnitten sein. Die Texte verlangen jetzt Kopf und Füße im Bild, sieben Szenen haben ein höheres Format.

## [0.11.1.0] - 2026-12-26
### Bilder erstellen
- Neu: Der **Szenenkatalog** hat eine Gruppe **In Gesellschaft** mit 12 Szenen, in denen noch andere Leute zu sehen sind, zum Beispiel in der U-Bahn, beim Spieleabend und im Pool.

## [0.11.0.0] - 2026-12-26
### Bilder erstellen
- Neu: **Szenenkatalog** mit 69 fertigen Szenen zum Ankreuzen. Jedes Bild bekommt das passende Format. Eigene Szenen lassen sich hinzufügen, ändern und löschen.
- Neu: Bei **Szenen** kann vor jeder Zeile ein eigenes Bildformat stehen, zum Beispiel `[9:16]`.

## [0.10.3.0] - 2026-12-26
### Tools
- Geändert: Stammen die Bilder aus **Meine Bilder**, landen die Ergebnisse auch dort, im Ordner des Originals und ohne „Speichern unter“. Nur bei Dateien von der Festplatte gibt es einen Download.
- Neu: Ein zugeschnittenes eigenes Bild behält Prompt und Kommentar.

## [0.10.2.0] - 2026-12-26
### Tools
- Neu: Der Knopf **Aus „Meine Bilder“** zeigt die eigenen Bilder mit ihren Ordnern zum Anklicken, auch mehrere auf einmal. Das geht auch bei verschlüsselten Bildern.

## [0.10.1.0] - 2026-12-26
### Trainingsbilder
- Geändert: Die Szene mit dem Joggen spielt auf einem gepflasterten Weg und nennt die Kleidung genau. Vorher kam manchmal ein Sandstrand ohne Fußspuren heraus.

## [0.10.0.0] - 2026-12-26
mAIndory danach einmal schließen und neu starten.

### Tools
- Neu: **Zuschneiden, verkleinern**, zum Beispiel quadratisch, 9:16 oder mit frei gezogenem Rahmen.
- Neu: **Hintergrund entfernen** für beliebige Bilder, als PNG mit durchsichtigem Hintergrund.
- Neu: **Collage** aus mehreren Bildern, auf Wunsch mit Beschriftung.
- Neu: **Prompt auslesen** aus einer Bilddatei und ins Formular übernehmen, auch aus ComfyUI, Automatic1111 und Civitai.
- Neu: **Größer machen** nimmt mehrere Bilder auf einmal.
- Neu: Der Knopf **Tools** in **Meine Bilder** öffnet ein Bild oder mehrere angehakte in den Werkzeugen.
- Behoben: Wurde ein Bild vergrößert, während ein Auftrag mit einer Vorlage und mehreren Bildern lief, konnte der Auftrag das falsche Bild als Vorlage nehmen.

## [0.9.33.0] - 2026-12-26
### Tools
- Neu: Bilder lassen sich auch in **WebP** umwandeln.
- Geändert: „Bild größer machen“ und „Format umwandeln“ stehen zusammen unter **Tools**. Der Bereich ist zugeklappt und merkt sich, wenn er offen war.

## [0.9.32.0] - 2026-12-26
mAIndory danach einmal schließen und neu starten.

### Bilder erstellen
- Neu: Die **Warteliste** bleibt erhalten, wenn die Seite neu geladen oder mAIndory geschlossen wird. Ein Bild, das beim Neuladen gerade entsteht, wird übernommen. Bei verschlüsselten Bildern ist auch die Liste verschlüsselt.
- Neu: Stürzt das Programm ab, geht der laufende Auftrag nicht mehr verloren. **Weitermachen** setzt ihn fort.
- Neu: **Werte vergleichen** macht je Schrittzahl, Rechenverfahren oder Scheduler ein Bild. Ein Knopf unter dem Bild merkt sich den Wert als Standard.
- Geändert: Beim **Bildformat** steht jetzt, was ohne eigene Auswahl herauskommt, zum Beispiel „Automatisch: quadratisch“.
- Neu: **Eigene Vorlagen** speichern Modell, LoRAs, Stil, Bildformat und Werte unter einem Namen.

### Meine Bilder
- Neu: **Vergleichen** zeigt zwei angekreuzte Bilder groß nebeneinander.
- Neu: Der **Doppelpfeil** auf einem Bild zeigt es groß, auch wenn schon andere angekreuzt sind.

## [0.9.31.0] - 2026-12-26
### Einstellungen
- Neu: Ein **„i“** neben Rechenverfahren und Scheduler zeigt eine Tabelle für das gewählte Modell: was gut passt, was länger dauert und was du besser nicht nimmst.
- Geändert: Bildformat, Bildgröße, Anzahl und „Genaue Werte“ stehen jetzt direkt unter dem Modell, die LoRAs ganz am Ende. Dazu passend springt **Alt+3** zum Bildformat und **Alt+4** zu den LoRAs.

## [0.9.30.0] - 2026-12-26
### Einstellungen
- Neu: Der **Würfel** neben dem Startwert würfelt eine neue Zahl. Sie bleibt dann stehen, bis der Haken bei „Startwert behalten“ entfernt wird.

## [0.9.29.0] - 2026-12-26
### Einstellungen
- Neu: Unter **Genaue Werte** steht neben Schritten, CFG, Rechenverfahren und Scheduler ein **Stern**. Er merkt sich den eingestellten Wert als Standard für das gewählte Modell.

## [0.9.28.0] - 2026-12-26
### Trainingsbilder
- Die 5 Nahaufnahmen bei **Körper rundherum** entstehen jetzt nur aus dem Bild mit dem ganzen Körper. Mit dem Gesicht als zweiter Vorlage wurden manche zu einem Porträt.
- Bei den Nahaufnahmen der Beine steht jetzt in der Beschreibung, was die Figur trägt.

## [0.9.27.0] - 2026-12-26
### Ergebnis
- Neu: Bei mehreren Bildern steht ab dem zweiten, wann ungefähr alle fertig sind. Gerechnet wird mit den Zeiten des laufenden Auftrags. Die bisherige Dauer steht jetzt in Minuten und Sekunden.

### LoRA-Training
- Neu: **LoRA umwandeln.cmd** im Installationsordner macht eine Krea-2-LoRA von fal.ai für mAIndory passend. Datei daraufziehen, Namen eingeben, fertig.
- Neu in der Anleitung: das Training bei fal.ai Schritt für Schritt.

## [0.9.26.0] - 2026-12-26
### Großansicht
- Neu: Die Pfeiltasten **←** und **→** wechseln auch in der Großansicht das Bild, im Ergebnis, in **Meine Bilder** und beim Prüfen der Trainingsbilder. Ist ein Bild in Originalgröße breiter als das Fenster, verschieben sie es stattdessen.

## [0.9.25.0] - 2026-12-26
### Ergebnis
- Neu: Die Pfeiltasten **←** und **→** wechseln zwischen den gerade erstellten Bildern, auch während weitere entstehen. Steht der Cursor in einem Textfeld, bewegen sie wie gewohnt den Cursor.

## [0.9.24.2] - 2026-12-26
### Trainingsbilder
- Beim Ankreuzen der Trainingsbilder steht nur noch die Anzahl, die geschätzte Dauer ist weg.

## [0.9.24.1] - 2026-12-26
### Meine Bilder
- **Papierkorb**, **Bilder hinzufügen**, **Neuer Ordner** und die übrigen Knöpfe daneben haben jetzt eine eigene Farbe und heben sich von den Ordnern ab.

## [0.9.24.0] - 2026-12-26
### Trainingsbilder
- Welche Bilder entstehen, wird jetzt angekreuzt: **Alltag**, **Unterwäsche**, **Körper rundherum** und **Kamera oben und unten**. Darunter stehen die Anzahl und die ungefähre Dauer.
- Neu: **Körper rundherum** mit 12 Bildern, 7 von der ganzen Figur aus allen Richtungen und 5 Nahaufnahmen von Brust und Bauch, Oberkörper, Rücken und Beinen.
- Schlichte Unterwäsche ersetzt die Badekleidung. Die 8 Bilder kommen jetzt dazu, statt einen Teil der 24 zu ersetzen.

## [0.9.23.0] - 2026-12-26
### Meine Bilder
- Neu: Zu jedem PNG-Bild lässt sich ein eigener **Kommentar** eintragen. Er wird im Bild selbst gespeichert, und die Suche findet ihn. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.

## [0.9.22.1] - 2026-12-26
### Trainingsbilder
- Bei älteren Läufen fragt mAIndory nur noch ein einziges Mal nach der Vorlage und merkt sie sich dann. Mit **Andere Vorlage wählen** lässt sie sich ändern.

## [0.9.22.0] - 2026-12-26
### Trainingsbilder
- Neu: **Diesen Trainingslauf laden** bringt einen ganzen Lauf auf die Hauptseite zurück, mit Vorlage, Szenen, Modell und allen Bildern.
- Neu: **Durch neues ersetzen** rechnet ein schlechtes Trainingsbild neu. Das neue steht an derselben Stelle, das alte liegt im Papierkorb von „Meine Bilder“. Mehrere lassen sich nacheinander anklicken, wartende sind blass.

## [0.9.21.0] - 2026-12-26
### Trainingsbilder
- Neu: „Meine Bilder“ hat einen Filter **Trainingsbilder**, für alle zusammen oder für einen einzelnen Lauf. Er findet auch Bilder, die vor diesem Update entstanden sind.
- Neu: Ein Lauf lässt sich dort jederzeit wieder öffnen und ändern. Weggelassene Bilder und geänderte Beschreibungen bleiben gespeichert.
- Neu: **Nochmal erstellen** auch im Prüffenster, auf Wunsch mit geänderter Beschreibung.
- Mit ✕ weggelassene Bilder verschwinden nicht mehr, sie werden blass und lassen sich zurückholen.

## [0.9.20.0] - 2026-12-26
### Bild erstellen
- Neu: Knopf **Nochmal erstellen** unter jedem fertigen Bild. Es entsteht ein weiteres mit demselben Text und denselben Einstellungen. Das erste bleibt erhalten, das neue steht direkt daneben.

## [0.9.19.0] - 2026-12-26
### Trainingsbilder
- Neu: **Bild mit dem ganzen Körper** als zweite Vorlage. Das Gesicht kommt vom Porträt, der Körper vom zweiten Bild.
- Behoben: Pfeiltasten und Entf wirkten auf das Bild dahinter, während ein weiteres Fenster offen war.

## [0.9.18.0] - 2026-12-26
### Trainingsbilder
- Neu: Auf Wunsch entstehen 4 Bilder mehr, 2 von leicht oben und 2 von leicht unten. Die LoRA lernt das Gesicht dann auch aus diesen Blickwinkeln.

## [0.9.17.1] - 2026-12-26
### Meine Bilder
- Der Startordner ist jetzt an der blauen Farbe zu erkennen statt am Wort „Start“.

## [0.9.17.0] - 2026-12-26
### mAIndory schließen
- Neu: Beim Schließen mit dem X fragt der Browser nach, damit es nicht aus Versehen passiert.
- Neu: Danach beendet sich das Programm samt dunklem Textfenster von selbst. Ein Bild, das gerade entsteht, wird vorher noch fertig.
- Beides lässt sich im **Zahnrad** unter **mAIndory schließen** abschalten. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.

## [0.9.16.0] - 2026-12-26
### Meine Bilder
- Neu: **Unpassende LoRA entfernen**. Nennt ein Bild eine LoRA, die für ein anderes Modell gemacht ist, steht das jetzt dabei, und ein Knopf nimmt den Eintrag aus der Bilddatei. Das Bild selbst bleibt gleich. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.

## [0.9.15.2] - 2026-12-26
### Modelle und LoRAs
- Die Übersicht zeigt bei einer LoRA kein Bild mehr, das mit einem unpassenden Modell entstanden ist. Dort hatte die LoRA keine Wirkung.

## [0.9.15.1] - 2026-12-26
### Modelle und LoRAs
- Der Knopf **Fertig** in der Übersicht heißt jetzt **Weiter zum Prompt** und springt direkt ins Prompt-Feld.

## [0.9.15.0] - 2026-12-26
### Modelle und LoRAs
- Neu: Modelle und LoRAs lassen sich in der Übersicht löschen. Der Mülleimer legt die Datei in den Papierkorb von Windows. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.
- LoRAs, für die kein Modell installiert ist, stehen jetzt zusammen unter **Modell fehlt**. Auf der Karte steht, wofür sie gemacht sind.

## [0.9.14.0] - 2026-12-26
### Modelle und LoRAs
- Neu: **Modelle und LoRAs ansehen**, neben der Modellauswahl. Die Übersicht zeigt alle Modelle, auch umgebaute, und darunter die passenden LoRAs mit einem deiner Bilder.
- Ein Klick auf ein Bild wählt Modell oder LoRA aus. Der Stift ändert Name, Tags und Quelle, jetzt bei jedem Modell und nicht nur beim gewählten.
- **Genaue Basis suchen** fragt bei Civitai, ob eine SDXL-Datei für Pony, Illustrious oder NoobAI gemacht ist. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.
### Meine Bilder
- Neu: Ein Doppelklick auf einen Ordner legt ihn als Start fest. **Meine Bilder** öffnet sich dann immer mit dieser Ansicht. Ein Doppelklick auf **Alle** stellt es zurück.

## [0.9.13.0] - 2026-12-26
### Aussehen
- **Szenen** und **Zufällig abwechseln** sind jetzt zugeklappt, damit Stil und Modell ohne Scrollen zu sehen sind. Ist etwas eingetragen, steht das in der Überschrift. mAIndory merkt sich, ob sie offen waren.
- **In den Papierkorb** unter dem fertigen Bild ist im hellen Design wieder gut zu erkennen.
- **Wildcard-Datei laden** steht jetzt vor **Datei löschen**.

## [0.9.12.1] - 2026-12-26
### Tags
- Tags von LoRAs und Modellen stehen jetzt immer in Großbuchstaben, egal wie sie eingegeben wurden.

## [0.9.12.0] - 2026-12-26
### Zufällig abwechseln
- Neu: **Wildcard-Datei laden**. Wortlisten von Civitai und eigene Listen (`.txt` oder `.zip`) lassen sich laden, auswählen und einfügen. Sie bleiben gespeichert.

## [0.9.11.0] - 2026-12-26
### Modelle
- Neu: **Anima Turbo v1.2** für Anime und Zeichnungen, nur aus Text. Die Dateien dafür stehen in der README.
- LoRAs für Anima werden erkannt. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.

## [0.9.10.0] - 2026-12-26
### Modelle
- Neu: **FLUX.2 Klein 4B**. Es braucht nur 4 Schritte, macht Bilder aus Text und bearbeitet Fotos und Bilder, auch mit zwei Figuren. Die Dateien dafür stehen in der README.
- LoRAs für FLUX.2 Klein 4B werden erkannt. Dafür muss mAIndory nach dem Update einmal neu gestartet werden.

## [0.9.9.0] - 2026-12-26
### Zwei Figuren in einem Bild
- Im Zahnrad lässt sich ein Tag wählen. Zur Auswahl stehen dann nur noch LoRAs mit diesem Tag.

## [0.9.8.0] - 2026-12-26
### Zwei Figuren in einem Bild
- Neu unter den LoRAs: zwei Figuren wählen, im Prompt schreiben, was beide tun, und das Bild erstellen. mAIndory macht von jeder Figur ein Einzelbild und setzt beide zusammen, damit nicht zweimal dieselbe Person zu sehen ist. Prompt und Modell sind frei wählbar.
- Die Einzelbilder liegen in **Meine Bilder** und werden wiederverwendet.

## [0.9.7.0] - 2026-12-26
### LoRAs
- Neben LoRAs mit bekannten Trigger Words steht jetzt ein **i**. Es zeigt die Wörter an, ein Klick darauf setzt sie in den Prompt.
- **Trigger Words suchen** fragt für alle LoRAs einmal bei Civitai nach, **Quelle suchen** für eine einzelne. Eindeutige Wörter liest mAIndory direkt aus der Datei.
- Nach dem Update muss mAIndory einmal neu gestartet werden.

## [0.9.6.0] - 2026-12-26
### LoRAs
- Neues Feld **Rufname** (Trigger-Wort) beim Stift neben jeder LoRA. Im Prompt genügt dann der Name aus der Liste, mAIndory setzt beim Erstellen den Rufnamen dafür ein, wenn die LoRA angekreuzt ist.
- Bei den Trainingsbildern heißt **Kennwort** jetzt ebenfalls **Rufname**.

## [0.9.5.0] - 2026-12-26
### Trainingsbilder für eine eigene LoRA
- Bilder in Badekleidung gibt es jetzt auch für weibliche Figuren. Mit der neuen Auswahl **Figur** (erwachsener Mann oder erwachsene Frau) trägt mAIndory Badeshorts oder einen Badeanzug ein. Bisher standen Mann und Badeshorts fest im Prompt.

## [0.9.4.2] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- Ein Tattoo auf dem Körper der Vorlage konnte im Gesicht landen. Der Prompt verlangt jetzt ein unverändertes Gesicht, und mAIndory rät, Tattoos vorher zu entfernen.

## [0.9.4.1] - 2026-12-25
### Mehrere Bilder erstellen
- Behoben: Nach einem Klick auf ein fertiges Bild blieb die Vorschau der folgenden Bilder aus. Beim nächsten Bild erscheint sie jetzt wieder, mit **Zurück zur Vorschau** auch sofort.

## [0.9.4.0] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- Behoben: Mit einem Bild der ganzen Figur als Vorlage hatten viele Trainingsbilder dieselbe Haltung. mAIndory empfiehlt dafür jetzt immer ein Porträt. Ohne Porträt stellt es die Ähnlichkeit auf **Normal**, damit sich die Haltung ändern kann.
- Der Prompt verlangt Haltung, Blickrichtung und Ausschnitt ausdrücklich.

## [0.9.3.3] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- Die Vorgaben unterscheiden sich stärker: Bei Oberkörper und ganzer Figur ist jetzt immer eine Blickrichtung vorgegeben, und die Bilder in Badeshorts haben alle eine andere Haltung und Umgebung.

## [0.9.3.2] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- Zwei der 8 Bilder in Badeshorts sahen fast gleich aus. Eins davon zeigt jetzt eine andere Haltung an einem See.

## [0.9.3.1] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- Behoben: Bei **Nur die 8 in Badeshorts** empfahl mAIndory trotzdem, zuerst ein Porträt zu machen.

## [0.9.3.0] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- Neue Auswahl **Kleidung**: Auf Wunsch zeigen 8 der 24 Bilder einen erwachsenen Mann nur in Badeshorts, damit die LoRA auch den Körper lernt. Die 8 gibt es auch einzeln, als Ergänzung zu fertigen Trainingsbildern.

## [0.9.2.0] - 2026-12-25
### Meine Bilder
- Neuer Knopf **Bilder hinzufügen**: Bilder von der Festplatte in „Meine Bilder“ kopieren, auch mehrere auf einmal. Der gespeicherte Prompt bleibt erhalten. Ist die Verschlüsselung an, wird die Kopie verschlüsselt.

Dafür mAIndory einmal neu starten.

## [0.9.1.0] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- Vor dem Eintragen fragt mAIndory nach dem **Körperbau** der Figur, zum Beispiel Sportlich, Schlank, Kräftig oder Mit Bauch.
- Ist das Gesicht auf dem Bild klein, empfiehlt mAIndory **Zuerst ein Porträt machen**. Als Vorlage dient dann nur der Ausschnitt mit Kopf und Schultern. Vorher wurden Augen und Gesicht oft unscharf.

## [0.9.0.0] - 2026-12-25
### Trainingsbilder für eine eigene LoRA
- „Meine Bilder“, geöffnetes Bild: Neuer Knopf **Trainingsbilder für LoRA machen**. Aus einem Bild einer erfundenen Figur entstehen 24 verschiedene Bilder, quadratisch und mit passenden Beschreibungen. Geht nur mit Bildern, die hier aus Text entstanden sind.
- **Prüfen und als Trainingsbilder speichern** erscheint danach unter den Bildern. Misslungene lassen sich mit ✕ weglassen, ein Klick zeigt ein Bild groß.
- Zu jedem Trainingsordner gibt es zusätzlich eine ZIP-Datei zum Hochladen bei einem Trainingsdienst.

Dafür mAIndory einmal neu starten.

## [0.8.0.1] - 2026-12-25
### Meine Bilder
- Die Leiste mit den Knöpfen für angehakte Bilder bleibt in einer Reihe. Wird es eng, werden Knöpfe und Schrift kleiner.

## [0.8.0.0] - 2026-12-25
### Einstellungen
- Neues **Zahnrad** oben rechts: Bilderordner, Modellordner, SkySend und Zweig lassen sich in der Seite ändern, mit Knopf zum Neustarten. Gespeichert wird weiter in `mAIndory.ini`.

### Bilder verschlüsseln (optional, ausgeschaltet)
- Neue Bilder werden auf Wunsch verschlüsselt gespeichert. Öffnen kann sie nur mAIndory, mit demselben Windows-Konto am selben PC.
- Vorhandene Bilder lassen sich nachträglich verschlüsseln und wieder entschlüsseln, mit Fortschrittsanzeige und Abbrechen.
- Ein Wiederherstellungsschlüssel öffnet die Bilder nach einem Wechsel des PCs oder aus einem Backup.
- Es wird nichts zusätzlich heruntergeladen, verschlüsselt wird mit Windows (AES-256).

### Meine Bilder
- Neuer Knopf **Kopieren nach …** legt ein geöffnetes oder mehrere angehakte Bilder unverschlüsselt in einen Ordner deiner Wahl.

### Passwort beim Start (optional, ausgeschaltet)
- mAIndory fragt nach jedem Start danach. Bei vergessenem Passwort hilft der Wiederherstellungsschlüssel.

Nach der Aktualisierung das schwarze Fenster schließen und mAIndory neu starten.

## [0.7.27.0] - 2026-12-25
### JPG und PNG umwandeln
- Die ausgewählten Bilder werden angezeigt und lassen sich einzeln mit **✕** entfernen.

## [0.7.26.0] - 2026-12-25
### Bild größer machen
- Das ausgewählte Bild wird angezeigt und lässt sich mit **✕** entfernen.

## [0.7.25.0] - 2026-12-25
### Ausgewählte Bilder entfernen
- Jedes ausgewählte Bild im Formular hat ein **✕** zum Entfernen, auch die Vorlage für die Körperhaltung. Text und Einstellungen bleiben stehen.
- Wird bei zwei Bildern das erste entfernt, rückt das zweite nach.

## [0.7.24.0] - 2026-12-25
### Zwei Figuren in ein Bild
- „Meine Bilder“: Zwei Bilder anhaken und mit **Beide als Vorlage nehmen** ins Formular holen. Das zuerst angehakte ist Bild 1.

## [0.7.23.1] - 2026-12-25
### Zwei Figuren in ein Bild
- Die beiden ausgewählten Bilder stehen nebeneinander statt untereinander.

## [0.7.23.0] - 2026-12-25
### Zwei Figuren in ein Bild
- Neues Feld **Zweites Bild** unter „Foto oder Bild bearbeiten“: Zwei Figuren kommen zusammen in eine neue Szene. Das geht mit Krea 2, FLUX 3 und Qwen Image 2.1.
- „Meine Bilder“: Neuer Knopf **Als zweites Bild nehmen**, sobald im Formular ein erstes Bild ausgewählt ist.
- Beide Bilder müssen in mAIndory aus Text entstanden sein. Mit Fotos geht es nicht.

## [0.7.22.0] - 2026-12-25
### Aufteilung der Seite
- Die Linie zwischen Einstellungen und Bild lässt sich mit der Maus ziehen, auch mit den Pfeiltasten. Doppelklick stellt die normale Breite wieder her. Die Breite bleibt gespeichert.

## [0.7.21.0] - 2026-12-25
### Zufällig abwechseln
- Merkmale wie Haare, Kleidung oder Ort anklicken: Jede Variante bekommt eine andere Möglichkeit aus der Liste. Sonderzeichen sind nicht nötig.
### Körperhaltung übernehmen
- Krea 2 kann die Haltung aus einem Vorlagenbild nachstellen. Gesicht und Kleidung der Vorlage werden nicht übernommen.
- „Meine Bilder“: Neuer Knopf **Haltung übernehmen**.
- Die nötigen Modelle lädt der Installer mit `-Extras`. Wer schon installiert hat, startet `Install.cmd` noch einmal.

## [0.7.20.0] - 2026-12-25
### Installer
- Neue Installationen bekommen ComfyUI 0.50.0. Ein vorhandenes ComfyUI bleibt unverändert.

## [0.7.19.0] - 2026-12-25
### Freigestellte Bilder ändern
- **Bereich ändern** geht jetzt auch bei freigestellten Bildern. Modell, LoRAs und Werte kommen vom Original, das dafür noch in „Meine Bilder“ liegen muss.
### Umwandeln
- Sind nur JPGs ausgewählt, stellt sich das Ziel von selbst auf PNG und umgekehrt. Das eigene Format ist dann nicht wählbar.

## [0.7.18.1] - 2026-12-25
### Behoben
- „Bild größer machen“: Das Feld **Verfahren** steht jetzt in einer Reihe mit den anderen.

## [0.7.18.0] - 2026-12-25
### Fotos schärfen und Stellen suchen
- „Bild größer machen“: Neues Verfahren **Gründlich** mit SeedVR2, auch für alte und unscharfe Fotos. Über etwa 4,5 Megapixel übernimmt Real-ESRGAN den Rest, damit der Grafikspeicher reicht.
- „Bild größer machen“: Neue Größe **Gleich groß, nur schärfer**.
- „Bereich ändern“: Statt zu malen lässt sich ein Wort wie „Jacke“ eingeben, **Markieren** sucht die Stelle mit SAM 3.1.
- Der Installer bietet beide Modelle zusammen an (5,3 GB, `-Extras`). Wer schon installiert hat, startet `Install.cmd` noch einmal.

## [0.7.17.0] - 2026-12-25
### Person freistellen
- „Meine Bilder“: Im geöffneten Bild schneidet **Person freistellen** die Person aus und setzt sie auf hellgrauen Hintergrund. Nichts wird neu gemalt.
- Der Installer lädt dafür BiRefNet (0,4 GB). Wer schon installiert hat, startet `Install.cmd` noch einmal.

## [0.7.16.0] - 2026-12-25
### Nach neuer Version suchen
- Die Hilfe zeigt jetzt auch die Version von ComfyUI. **Nach neuer Version suchen** fragt auf Klick bei GitHub nach neuen Versionen von mAIndory und ComfyUI.
- Neuer Eintrag `Branch` in `mAIndory.ini`: `main` (stabil) oder `dev` (das Neueste). Danach richten sich die Suche, der Download und die Links in der Hilfe.

## [0.7.15.0] - 2026-12-25
### Stil ändern ohne Text
- Sind ein Bild und ein Stil ausgewählt, muss im Textfeld nichts mehr stehen. Alles außer dem Stil soll dann gleich bleiben.

## [0.7.14.0] - 2026-12-25
### Stil auswählen
- Neue Auswahl **Stil** mit elf Stilen, zum Beispiel Schwarz-Weiß-Foto, Ölgemälde, Aquarell oder Anime. Sie gilt auch für mehrere Szenen und beim Bearbeiten eines Bildes.

## [0.7.13.0] - 2026-12-25
### Foto auffrischen
- Ist ein Foto ausgewählt, trägt **Foto auffrischen** einen fertigen Text für alte oder unscharfe Fotos ein und stellt die Ähnlichkeit auf „Stark“.

## [0.7.12.0] - 2026-12-25
### Vergrößertes Bild gleich weglegen
- **In den Papierkorb** gibt es jetzt auch bei „Bild größer machen“. Das Original bleibt erhalten.

## [0.7.11.0] - 2026-12-25
### Neues Bild gleich weglegen
- Unter einem fertigen Bild legt **In den Papierkorb** es sofort weg. Zurückholen und endgültig löschen geht wie bisher unter „Meine Bilder“.

## [0.7.10.0] - 2026-12-25
### Sprung zum Bildformat
- Oben in der Leiste und mit **Alt+4** geht es direkt zum Bildformat. „Größer machen“ liegt jetzt auf **Alt+5**, „Meine Bilder“ auf **Alt+6**.

## [0.7.9.0] - 2026-12-25
### Megapixel im geöffneten Bild
- „Meine Bilder“: Neben Breite und Höhe steht jetzt auch die Größe in Megapixeln (MP).

## [0.7.8.0] - 2026-12-25
### Anderes Format beim Bearbeiten
- Beim Bearbeiten eines Bildes lässt sich mit Krea 2 und FLUX ein neues **Bildformat** wählen. Ohne Auswahl bleibt das Format wie bisher.
### Neustart nach einem Absturz
- Stürzt ComfyUI ab, weil der Speicher der Grafikkarte voll ist, startet mAIndory von selbst neu und die Seite meldet es. Bisher wartete sie endlos auf das Bild.

## [0.7.7.0] - 2026-12-25
### Vorschau
- **Vorschau** neben „Bild erstellen“ macht ein kleines Probebild mit den aktuellen Einstellungen. Bei mehreren Szenen, Varianten oder Stärken entsteht nur ein Bild. Es landet nicht in „Meine Bilder“.

## [0.7.6.0] - 2026-12-25
### Bilder groß ansehen ohne neuen Tab
- Ein Klick auf ein Bild zeigt es groß in der Seite selbst, ein weiterer Klick in voller Auflösung an der angeklickten Stelle. Mit Strg+Klick öffnet sich weiter ein neuer Tab.
- „Meine Bilder“: Nach dem Verschieben in einen Ordner steht im geöffneten Bild, dass es gespeichert ist. Der Knopf „Einstellungen übernehmen“ heißt jetzt **Einstellungen ins Formular übernehmen**.

## [0.7.5.0] - 2026-12-25
### Schneller Papierkorb
- „Meine Bilder“: Der Mülleimer auf einem Bild blendet es jetzt sofort aus, statt nach dem Löschen zu fragen. Die Datei bleibt liegen.
- Unter „Papierkorb“ lassen sich Bilder wiederherstellen oder wirklich löschen.

## [0.7.4.0] - 2026-12-25
### Direkt vergrößern
- „Meine Bilder“: Im geöffneten Bild starten **2× größer machen** und **4× größer machen** das Vergrößern sofort.

## [0.7.3.0] - 2026-12-25
### JPG und PNG umwandeln
- Neuer Bereich „JPG und PNG umwandeln“ für beliebige Bilder, auch mehrere auf einmal.
- „Meine Bilder“: **Als JPG speichern** für ein oder mehrere Bilder. Prompt, Modell und LoRAs stehen nicht in der neuen Datei.

## [0.7.2.0] - 2026-12-25
### Ordner in „Meine Bilder“
- Bilder lassen sich in eigene Ordner legen, einzeln oder mehrere auf einmal. Ordner lassen sich umbenennen und löschen, die Bilder bleiben dabei erhalten.
- Die Dateien selbst werden nicht verschoben.

## [0.7.1.0] - 2026-12-25
### Link und Passwort zusammen kopieren
- Nach dem Teilen kopiert **Beides kopieren** Link und Passwort in einem Schritt.

## [0.7.0.0] - 2026-12-25
### Bilder per Link teilen (optional)
- Mit einem eigenen SkySend-Server erstellt **Link erstellen** in „Meine Bilder“ einen verschlüsselten Link mit Passwort, Ablaufzeit und Zahl der Downloads.
- Prompt, Modell und LoRAs werden vorher aus den Kopien entfernt, auf Wunsch bleiben sie drin.
- Neuer Eintrag `SkySend` in `mAIndory.ini`. Leer heißt aus, dann sind die Knöpfe nicht zu sehen.

## [0.6.13.2] - 2026-12-25
### Beschriftung
- „optional“ steht jetzt auch beim negativen Prompt.

## [0.6.13.1] - 2026-12-25
### Beschriftung
- Felder, die leer bleiben dürfen, heißen jetzt „(optional)“ statt „(freiwillig)“.

## [0.6.13.0] - 2026-12-25
### Bild direkt bearbeiten
- „Meine Bilder“: Im geöffneten Bild übernimmt **Bild bearbeiten** das Bild gleich als Vorlage ins Formular.
- Das Feld heißt jetzt „Foto oder Bild bearbeiten“, weil es auch für Landschaften und Gegenstände gedacht ist.
- In schmalen Fenstern sind im geöffneten Bild wieder alle Knöpfe zu sehen.

## [0.6.12.0] - 2026-12-25
### Bearbeitete eigene Bilder bleiben frei
- Ein Bild aus Text, das in mAIndory bearbeitet wurde, lässt sich weiter mit LoRAs, Rebalance und umgebauten Modellen bearbeiten. Das gilt auch nach „Bereich ändern“.
- Ganz bearbeitete Bilder aus älteren Versionen bleiben gesperrt, weil in ihnen die Herkunft fehlt.
- Fotos und daraus bearbeitete Bilder bleiben gesperrt.

## [0.6.11.1] - 2026-12-25
### Hilfe beginnt oben
- In kleinen Fenstern öffnet die Hilfe am Anfang statt am Ende.

## [0.6.11.0] - 2026-12-25
### Hilfe auf der Seite
- Das Fragezeichen oben rechts zeigt Version, Tastenkürzel, Tipps und Links zur Anleitung.

## [0.6.10.0] - 2026-12-25
### Taste zum Zurücksetzen
- Alt+R wirkt wie der Knopf „Zurücksetzen“.

## [0.6.9.0] - 2026-12-24
### Schnell springen
- Die Leiste oben bleibt stehen und springt zu Prompt, Modell, LoRAs, „Bild größer machen“ und „Meine Bilder“.
- Tastenkürzel: Alt+1 bis Alt+5 für dieselben Ziele, Strg+Enter erstellt das Bild.

## [0.6.8.0] - 2026-12-24
### Zeigen, was übernommen wurde
- Ein i-Symbol neben „Einstellungen aus dem Prompt übernommen“ öffnet eine Liste aller übernommenen Werte.
- LoRAs aus Metadaten der Form „Lora_0 Model name: …, Lora_0 Strength model: …“ werden übernommen.
- Auch die Schreibweise „sampler_name“ wird gelesen.

## [0.6.7.0] - 2026-12-24
### Breite und Höhe aus dem Prompt
- Auch „width: 1344, height: 768“ und „Resolution: 1344x768“ werden übernommen, ebenso Metadaten in der Form {"width": 1344}.
- Eine einzelne eingefügte Angabe ändert nur diesen Wert. LoRAs, Startwert und Sampler bleiben, wie sie waren.

## [0.6.6.0] - 2026-12-24
### Hinweise zu fehlenden LoRAs
- Die Auswahlfelder ragen nicht mehr aus dem Kasten, jede fehlende LoRA steht nur einmal da und die Erklärung kommt nur einmal.

## [0.6.5.0] - 2026-12-24
### Feinere Pfeile
- Die Pfeile bei LoRA-Stärke, CFG und Rebalance gehen in Zehntelschritten. Eingetippte Werte wie 0,65 bleiben möglich.

## [0.6.4.0] - 2026-12-24
### Modelle nach Tags filtern
- Die Liste zeigt nur noch Modelle mit den gewählten Tags. Passt das gewählte Modell nicht, wird das erste passende ausgewählt.

## [0.6.3.0] - 2026-12-24
### Modelle und LoRAs alphabetisch
- Beide Listen sind nach dem angezeigten Namen sortiert, auch nach dem Vergeben eigener Namen.

## [0.6.2.0] - 2026-12-24
### Eingefügte Prompts vollständiger übernehmen
- Sampler und andere Werte aus dem Prompt bleiben erhalten, wenn danach das Modell von Hand gewählt oder ein Foto ausgewählt wird.
- Direkt von einer Webseite kopierte Angaben werden erkannt: Bezeichnung und Wert in getrennten Zeilen, aneinandergeklebt oder nur durch Leerzeichen getrennt.
- Der negative Prompt wird auch ohne weitere Werte erkannt.
- Aus der Civitai-Liste („Civitai resources“) werden Modell und LoRAs mit Stärke gelesen.

## [0.6.1.0] - 2026-12-24
### Weniger Platz für unpassende LoRAs
- LoRAs, die nicht zum Modell passen, stehen in einer eingeklappten Liste mit Anzahl.
- Die Filter in „Meine Bilder“ stehen wieder auf einer Linie.

## [0.6.0.0] - 2026-12-24
### Chroma1-HD
- Neues Modell Chroma1-HD für Bilder aus Text, mit negativem Prompt und passenden LoRAs. Der Installer lädt es auf Wunsch (`-Chroma`).

## [0.5.2.0] - 2026-12-24
### Prüfsumme anzeigen
- „Quelle suchen“ zeigt die Prüfsumme (SHA256) der Datei an und speichert sie, auch wenn Civitai nichts findet.

## [0.5.1.0] - 2026-12-24
### Quellseite öffnen
- „Quellseite öffnen“ direkt im Fenster für Name, Tags und Link. Eine gefundene Seite lässt sich ansehen, bevor sie einen vorhandenen Link ersetzt.

## [0.5.0.0] - 2026-12-24
### Quelle suchen
- Neuer Knopf beim Link zur Quelle von Modellen und LoRAs: findet über die Prüfsumme der Datei die passende Seite bei Civitai und speichert den Link. Gesucht wird nur auf Klick.

## [0.4.1.0] - 2026-12-24
### Abstürze werden erkannt
- Wird das Programm während eines Auftrags beendet und neu gestartet, meldet mAIndory den verlorenen Auftrag, statt endlos zu warten. Wartende Aufträge bleiben erhalten.
- Hinweis, wenn drei Minuten lang keine Rückmeldung kommt.
- Verständliche Meldung, wenn der Speicher der Grafikkarte nicht reicht.

## [0.4.0.0] - 2026-12-24
### Trainingsbilder für eigene LoRAs
- „Als Trainingsbilder speichern“ in „Meine Bilder“ legt angekreuzte Bilder mit je einer Textdatei in einen eigenen Ordner. Beschreibungen lassen sich vorher anpassen, ein Kennwort kommt auf Wunsch davor.
- Geht nur mit Bildern, die nachweislich ganz aus Text entstanden sind.

## [0.3.1.0] - 2026-12-24
### LoRA-Liste zuklappbar und durchsuchbar, Namen verknüpfen
- Die LoRA-Liste lässt sich zuklappen und zeigt dann, wie viele LoRAs angekreuzt sind. Der Zustand bleibt gespeichert.
- Suchfeld über der LoRA-Liste: findet Name, Dateiname und Tags.
- Heißt ein Modell oder eine LoRA im eingefügten Prompt anders als die Datei, lässt sich der Name einmalig mit ihr verknüpfen.

## [0.3.0.0] - 2026-12-24
### Helle und dunkle Ansicht, INI mit eingetragenen Pfaden
- Umschalter für helle und dunkle Ansicht oben rechts. Die Auswahl bleibt gespeichert.
- `mAIndory.ini` ist immer vorhanden und enthält die benutzten Ordner für Bilder und Modelle.
- „Bereich ändern“: Die angemalte Stelle ist jetzt auch auf dunklen Bildern gut zu sehen. Ein einzelner Klick malt einen Punkt.

## [0.2.0.0] - 2026-12-24
### Eigene Ordner, Temperaturen, App-Fenster
- `mAIndory.ini` legt eigene Ordner für Bilder und Modelle fest. Der Installer nimmt sie auch direkt an (`-Modelle`, `-Bilder`).
- Die Auslastungsanzeige zeigt die Temperatur der Grafikkarte und, falls Windows einen Sensor liefert, die nahe der CPU.
- mAIndory startet in einem eigenen Fenster ohne Adressleiste und lässt sich im Browser als App installieren.
- Nach einer Aktualisierung zeigt der Browser sofort die neue Seite.

## [0.1.0.0] - 2026-12-24
### Erste Version
- Oberfläche für ComfyUI: Bilder aus Text und Fotos, Szenen, Varianten, LoRAs, Warteschlange, Live-Vorschau, Vergrößern, Bilderübersicht mit Filtern und Favoriten, Ändern einzelner Bereiche.
- Installer für ComfyUI 0.49.0, Krea 2 und wahlweise Z-Image-Turbo und SDXL, mit Prüfsummen und Fortsetzen abgebrochener Downloads.
