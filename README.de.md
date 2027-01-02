[English](README.md) · **Deutsch**

# mAIndory

<img src="app/mAIndory/web/logo.webp" alt="Logo von mAIndory" width="420">

Aktuelle Version: **0.123.0.3**. Änderungen stehen in [`CHANGELOG.md`](CHANGELOG.md).

Bilder mit KI auf dem eigenen Rechner erstellen, ohne Konto und ohne Cloud. Für Windows, als Testfassung auch für [Debian](#debian-testfassung). mAIndory ist eine einfache Oberfläche auf Deutsch und Englisch für [ComfyUI](https://github.com/Comfy-Org/ComfyUI). Der Installer richtet alles ein: ComfyUI, die Bildmodelle, die Seite und ein Desktop-Symbol.

> [!TIP]
> Lieber mit einer KI installieren? In der englischen README steht ein [fertiger Prompt](README.md#-set-it-up-with-your-own-ai) für ChatGPT, Claude, Gemini und andere. Damit führt sie dich Schritt für Schritt durch die Installation, auch auf Deutsch.

## Voraussetzungen

| | |
|---|---|
| Windows | 10 oder 11, 64 Bit |
| Grafikkarte | NVIDIA mit mindestens 8 GB Speicher, Treiber 580 oder neuer. AMD als [Testfassung](#amd-grafikkarten-testfassung) |
| Arbeitsspeicher | 32 GB empfohlen |
| Freier Platz | etwa 26 GB, mit allen Modellen etwa 65 GB |
| Internet | nur für die Installation (etwa 16 GB Download) sowie für **Quelle suchen**, **Von der Modellseite laden**, **Trigger Words suchen** und die Suche nach einer neuen Version beim Öffnen der Seite |

## Installation

1. Eine der beiden ZIP-Dateien laden und entpacken: [**main**](https://github.com/LuckyTriple7/mAIndory/archive/refs/heads/main.zip) ist stabil, [**dev**](https://github.com/LuckyTriple7/mAIndory/archive/refs/heads/dev.zip) hat das Neueste und ist weniger getestet.
2. Im entpackten Ordner die Datei **`Install.cmd`** doppelt anklicken. Warnt Windows vor einer unbekannten Datei: **Weitere Informationen → Trotzdem ausführen**.
3. Installationsordner bestätigen und zusätzliche Modelle auswählen (`y` für ja, `n` für nein). Der Installer ist auf Englisch. Danach läuft alles von selbst.
4. mAIndory über das Symbol auf dem Desktop starten.

Administratorrechte sind nicht nötig. Bricht ein Download ab, `Install.cmd` noch einmal starten: Der Installer macht an derselben Stelle weiter. Jede geladene Modelldatei wird mit einer Prüfsumme kontrolliert.

Ohne Rückfragen, zum Beispiel auf Laufwerk D und mit allen Modellen:

```powershell
.\Install.cmd -Target D:\mAIndory -KreaInt8 -ZImage -Chroma -SDXL -Extras -Chat -Video -Yes
```

### AMD-Grafikkarten (Testfassung)

> [!NOTE]
> Auf einer AMD-Karte mit 24 GB liefen Installation und mAIndory. Ein Bild dauerte aber etwa viermal so lange wie auf einer NVIDIA RTX 5070 Laptop. Rückmeldungen sind willkommen.

Nötig sind **Windows 11**, der neueste AMD-Treiber und am besten eine Radeon ab der Reihe RX 7000 mit 16 GB Speicher oder mehr. Ältere Karten sind sehr langsam oder brechen ab.

Die Installation läuft wie oben. Der Installer erkennt die AMD-Karte und lädt das passende ComfyUI selbst. Ist das AMD-Paket von ComfyUI schon da, als Installationsordner den Ordner angeben, in dem `ComfyUI` und `python_embeded` liegen. Zusätzliche Modelle am Anfang weglassen (`n`) und erst ein Bild mit Krea 2 erstellen.

`Turbo` in der `mAIndory.ini` muss aus bleiben. Die Seite des Helfers zeigt noch keine Werte der AMD-Karte.

### Debian (Testfassung)

> [!NOTE]
> Installer, Start und Oberfläche sind unter Debian 13 geprüft, das Erstellen von Bildern mit einer Grafikkarte noch nicht. Rückmeldungen sind willkommen.

Nötig sind Debian 12 oder 13 (64 Bit) mit Desktop, eine NVIDIA-Karte mit mindestens 8 GB Speicher und etwa 30 GB freier Platz.

1. **Treiber prüfen:** `nvidia-smi` im Terminal muss die Karte und einen Treiber ab **580** zeigen. Debian selbst liefert oft einen älteren. Dann hilft die [Anleitung von NVIDIA](https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/debian.html).
2. **Pakete installieren:**
   ```sh
   sudo apt install python3 python3-venv libglib2.0-bin
   ```
3. Eine der ZIP-Dateien von oben laden, entpacken und im entpackten Ordner den Installer starten, ohne `sudo`:
   ```sh
   python3 install.py
   ```
4. mAIndory über **mAIndory** im Startmenü öffnen. Das Textfenster gehört zum Programm und muss offen bleiben.

Am besten läuft die Seite in Chrome, Chromium, Edge oder Brave, dann öffnet sie sich in einem eigenen Fenster. In Firefox fehlen **Kopieren nach …** und **Alle exportieren …**.

Was anders ist als unter Windows:

- Die **Verschlüsselung** der Bilder gibt es noch nicht. Das Passwort beim Start funktioniert, schützt aber nicht die Bilddateien.
- Gelöschte Dateien landen im Papierkorb des Desktops.
- Eine LoRA von fal.ai wandelt dieser Befehl im Installationsordner um: `sh "LoRA umwandeln.sh" Datei.safetensors`
- `python3 install.py --help` zeigt alle Schalter, zum Beispiel für eigene Ordner und zusätzliche Modelle. Aktualisiert wird wie unter Windows: neue Version laden und den Installer mit demselben Ordner starten.

### Eigene Ordner für Modelle und Bilder

Sollen Modelle oder Bilder woanders liegen, zum Beispiel auf einer zweiten Festplatte, gibt es zwei Wege.

**Bei der Installation:** Der Installer lädt die Modelle gleich in den gewünschten Ordner und trägt beide Pfade in `mAIndory.ini` ein.

```powershell
.\Install.cmd -Target C:\mAIndory -Modelle D:\KI\Modelle -Bilder D:\Bilder\mAIndory
```

**Später:** In mAIndory auf das **Zahnrad** oben rechts klicken, die Ordner mit **Ordner wählen …** ändern, **Speichern** und **Jetzt neu starten**. Startet mAIndory nicht, geht es auch von Hand: die Datei `mAIndory.ini` im Installationsordner mit dem Editor öffnen, den Pfad hinter dem `=` ändern und speichern. Die Datei ist immer da, und beide Ordner sind schon eingetragen:

```ini
; The finished pictures go here.
Bilder=C:\mAIndory\Bilder

; The models are here.
Modelle=C:\mAIndory\ComfyUI\models

; Optional: address of your own SkySend server. Empty means off.
SkySend=

; Where new versions of mAIndory come from: main or dev.
Branch=main

; Save new pictures encrypted: an (on) or aus (off).
Verschlüsselung=aus
```

| Eintrag | Bedeutung | Voreinstellung |
|---|---|---|
| `Bilder` | Ordner für die fertigen Bilder, wird bei Bedarf angelegt | `Bilder` im Installationsordner |
| `Modelle` | Modellordner mit den Unterordnern `background_removal`, `checkpoints`, `diffusion_models`, `loras`, `text_encoders`, `upscale_models`, `vae` und `vae_approx` | `ComfyUI\models` im Installationsordner |
| `Archiv` | optional, Ordner für archivierte Bilder, siehe [Benutzen](#benutzen) | leer, also aus |
| `SkySend` | optional, siehe [Bilder per Link teilen](#bilder-per-link-teilen-optional) | leer, also aus |
| `Branch` | Zweig auf GitHub, nach dem sich die Suche nach neuen Versionen und die Links in der Hilfe richten: `main` (stabil) oder `dev` (das Neueste) | wie die geladene ZIP-Datei, sonst `main` |
| `Turbo` | `an` oder `aus`: ein neuer Beschleuniger von ComfyUI (`--fast diffusion_graphs`) für Krea 2 und Qwen Image 2.1. Er wirkt nur auf die Teile des Modells, die ganz im VRAM liegen. Bei Abstürzen oder seltsamen Bildern wieder ausschalten | `aus` |
| `GemmaTurbo` | `an` oder `aus`: der Beschleuniger von ComfyUI für Gemma 4 im Chat. Damit ist mAIndory schon abgestürzt | `aus` |
| `Verschlüsselung` | `an` oder `aus`, bitte über das Zahnrad ändern, siehe [Bilder verschlüsseln](#bilder-verschlüsseln-optional) | `aus` |

- Änderungen gelten ab dem nächsten Start: mAIndory beenden und neu starten. Der Archivordner gilt sofort, wenn er im Zahnrad gespeichert wird.
- Bei den Ordnern sind vollständige Pfade nötig. Leerzeichen und Umlaute sind erlaubt, Anführungszeichen nicht nötig, Angaben wie `%USERPROFILE%\Pictures\mAIndory` gehen auch.
- Im Zahnrad heißt der Modellordner **Zweiter Ordner für Modelle und LoRAs**. Bleibt das Feld leer, gilt nur `ComfyUI\models`. Einen neuen Ordner legt mAIndory beim Speichern samt allen Unterordnern an.
- Vorhandene Dateien werden nicht von selbst verschoben. Modelle und LoRAs lassen sich in der [Übersicht](#benutzen) einzeln auslagern und zurückholen. „Meine Bilder“ zeigt nur den eingestellten Ordner, ältere Bilder also bei Bedarf selbst dorthin kopieren.
- `ComfyUI\models` wird immer mitbenutzt, Modelle dürfen auf beide Ordner verteilt sein.
- Fehlt die Datei, legt mAIndory sie beim nächsten Start neu an. Nach dem Verschieben des Installationsordners die Pfade anpassen.
- Eine Aktualisierung lässt `mAIndory.ini` unverändert.

### Modelle

| Modell | Wofür | Download |
|---|---|---|
| Krea 2 Turbo mit Identity Edit und General Edit | immer dabei: Bilder aus Text und aus Fotos | 14 GB |
| Krea 2 Turbo INT8 | genauere Fassung von Krea 2 | 12,6 GB |
| Z-Image-Turbo | Bilder aus Text | 10 GB |
| Chroma1-HD | Bilder aus Text, viele Stile, langsamer | 14 GB |
| SDXL 1.0 | älter, dafür gibt es sehr viele LoRAs | 6,5 GB |
| SeedVR2, SAM 3.1, SDPose und AI Image Detector | alte und unscharfe Fotos schärfen, Stellen im Bild suchen, Körperhaltung übernehmen, KI-Bilder erkennen | 8,2 GB |
| Gemma 4 E4B | Chat und Bilder beschreiben | 7,5 GB |
| Wan 2.2 5B | kurze Videos aus Bildern oder Text | 18,1 GB |

**FLUX 3 Klein** verlangt eine kostenlose Anmeldung bei Hugging Face, deshalb lädt der Installer es nicht. Es braucht drei Dateien von der [Seite des Herstellers](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/tree/main) im Modellordner:

- `diffusion_models`: `flux3-image-klein-int8-convrot.safetensors` (6 GB)
- `text_encoders`: `qwen3vl_4b_int8_convrot.safetensors` (5 GB), in `qwen3vl_4b_fp8_scaled.safetensors` umbenannt
- `vae`: `flux2-vae.safetensors` (0,3 GB), in `flux2_vae.safetensors` umbenannt

Für **Natürliche Hautstruktur** in **Gesicht verschönern** und für die Trainingsbilder mit **FLUX 3 Klein Best Practice** gibt es dazu eine LoRA, bei [Civitai](https://civitai.red/models/3044776/flux3-image-klein-natural-facial-skin-texture?modelVersionId=3461312) oder [Hugging Face](https://huggingface.co/yang520333/Flux3-image-klein-natural-facial-skin-texture-lora): `Flux3 image klein Natural facial skin texture_000005000.safetensors` (0,3 GB) in den Ordner `loras` legen. Für sie gilt die Lizenz auf der verlinkten Seite.

**FLUX.2 Klein 4B** (nur 4 Schritte, Bilder aus Text und aus Fotos) lädt der Installer ebenfalls nicht. Es braucht drei Dateien im Modellordner:

- `diffusion_models`: [`flux-2-klein-4b-fp8.safetensors`](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8) (4 GB)
- `text_encoders`: `qwen_3_4b_fp8_mixed.safetensors`, kommt mit Z-Image-Turbo
- `vae`: [`flux2-vae.safetensors`](https://huggingface.co/Comfy-Org/flux2-dev/tree/main/split_files/vae), in `flux2_vae.safetensors` umbenannt

Die Version „base“ braucht andere Einstellungen und ist nicht vorgesehen.

<a id="trufor"></a>**TruFor** für **Geänderte Stellen zeigen** darf nur nicht kommerziell genutzt werden, deshalb liefert mAIndory es nicht mit. Im Modellordner den Ordner `trufor` anlegen, das [Programm](https://github.com/grip-unina/TruFor/archive/ae54475df6f41a491d7615100feb19263dec13f7.zip) (124 MB) und die [Gewichte](https://www.grip.unina.it/download/prog/TruFor/TruFor_weights.zip) (261 MB) hinein entpacken und mAIndory neu starten. Im Ordner liegen dann `TruFor-ae54475…` und `weights`.

**Krea 2 Turbo INT8** ist eine genauere Fassung des mitgelieferten Krea 2: [`krea2_turbo_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/Krea-2/tree/main/diffusion_models) (12,6 GB). Der Installer lädt es auf Wunsch, von Hand gehört die Datei in `diffusion_models`. Alles, was mit Krea 2 geht, geht auch damit.

**Krea 2 Raw** ist das Krea 2 vor der Beschleunigung. Krea empfiehlt es zum Trainieren von LoRAs, nicht zum Bildermachen. Zum Vergleichen geht es trotzdem: [`krea2_raw_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/Krea-2/tree/main/diffusion_models) (13,5 GB) in `diffusion_models` legen. mAIndory nimmt dann 52 Schritte und CFG 3,5. Ein Bild kostet etwa 13-mal so viel Rechenarbeit wie mit Turbo. Beim Bearbeiten eines Bildes sind es 20 Schritte und CFG 3, also etwa fünfmal so viel. Der Entwickler von Identity Edit empfiehlt das, wenn etwas aus dem Bild **verschwinden** soll, für alles andere reicht Turbo. **Körperhaltung aus einem Bild**, zwei Figuren aus LoRAs und Rebalance gehen mit Raw nicht. LoRAs für Krea 2 lassen sich ankreuzen. Größer als 1 Megapixel ist nicht vorgesehen.

**Anima Turbo v1.2** (Anime und Zeichnungen, nur aus Text) braucht zwei Dateien von [Hugging Face](https://huggingface.co/circlestone-labs/Anima/tree/main/split_files): `anima-turbo-v1.2.safetensors` in `diffusion_models` und `qwen_3_06b_base.safetensors` in `text_encoders`, zusammen 5,4 GB. Das Modell darf nur nicht-kommerziell genutzt werden. Die Versionen „base“ und „aesthetic“ sind nicht vorgesehen.

## Benutzen

mAIndory öffnet sich in einem eigenen Fenster ohne Adressleiste (Chrome oder Edge). Das Programm dahinter läuft unsichtbar. Seine Meldungen stehen im Protokoll: Rechtsklick auf das Symbol neben der Uhr, dann **Protokoll anzeigen**. Schließ dieses Fenster nicht mit dem X, das beendet mAIndory. Ein zweiter Klick auf **Protokoll anzeigen** versteckt es wieder. Scheitert ein Start, erscheint es von selbst. Das Symbol gehört zum [Helfer](#helfer-zum-starten-und-beenden-optional), er startet zusammen mit mAIndory. Schließt du das mAIndory-Fenster mit dem X, fragt der Browser nach. Danach beendet sich das Programm nach etwa 10 Sekunden von selbst. Ein Bild, das gerade entsteht, wird vorher noch fertig. Beides lässt sich im **Zahnrad** abschalten. Stürzt das Programm ab, weil der Speicher der Grafikkarte voll ist, startet es von selbst neu. Das erste Bild dauert länger, weil die Modelle geladen werden.

- **Bild erstellen:** Text eingeben, auf **Bild erstellen** klicken. Während ein Bild entsteht, lassen sich weitere Aufträge einreihen. Der Knopf zeigt dann, wie viele Bilder noch warten, zum Beispiel **Bild einreihen (7)**. Sind es mehrere Bilder, wechseln die Pfeiltasten ← und → zwischen ihnen, auch in der Großansicht. Gefällt das Ergebnis nicht, macht **Nochmal erstellen** unter dem Bild ein weiteres mit demselben Text. **In den Papierkorb** legt es weg.
- **Warteliste:** Wartende Aufträge bleiben erhalten, auch wenn du die Seite neu lädst oder mAIndory schließt. Nach dem Neuladen geht es von selbst weiter, nach einem neuen Start oder einem Absturz mit **Weitermachen**. Ist mAIndory dann wieder gesperrt, fragt es direkt nach dem Passwort vom Start. Geht bei einem Auftrag etwas schief, bleibt er als **Nicht fertig** in der Liste, bis du ihn mit **Weitermachen** noch einmal versuchst oder mit **Entfernen** löschst. Die Liste liegt im Browser auf deinem Rechner. Sind deine Bilder verschlüsselt, ist sie es auch.
- **Vorschau:** Macht ein kleines Probebild, um Prompt, Stil und LoRAs schnell zu prüfen. Es wird nicht gespeichert. Das große Bild ist wegen der anderen Größe anders aufgebaut.
- **Szenenkatalog:** Oben in der Leiste auf **Szenenkatalog** klicken. 122 fertige Szenen von Porträt und Selfie bis Beruf, Reise und berühmten Orten, auch mit anderen Leuten und mit Tieren, zum Ankreuzen, jede mit passendem Bildformat. Oben stehen Modell und LoRAs, beides gilt auch im Formular, und wer zu sehen ist. Bei einer angekreuzten Charakter-LoRA trägt mAIndory ihren Rufnamen ein. Ohne LoRA geht es mit einem Bild: bei **Bild der Figur** auf **Aus „Meine Bilder“** klicken und eines wählen, das hier aus Text entstanden ist. Den passenden Satz trägt mAIndory ein. Steht im Formular noch etwas bei Prompt oder Szenen, kommt ein Hinweis, und beide Felder werden vor den neuen Szenen geleert. Fotos gehen dafür nicht, weil darauf eine echte Person sein könnte. Am besten eignet sich ein scharfes Bild mit großem Gesicht. Mit **Eigene Szene** kommen neue dazu, der Stift ändert vorhandene, auch die mitgelieferten. Gute Szenen beschreiben genau: Handlung, Kleidung mit Material, Ort, Objektiv und woher das Licht kommt. Wörter wie „masterpiece“ oder „8k“ bringen bei Krea 2 nichts. Bei Szenen mit mehreren Personen kann eine Charakter-LoRA ihr Gesicht auch den anderen geben. Dann noch ein Bild machen oder die Stärke der LoRA etwas senken. Gespeichert sind sie in `ComfyUI\user\default\scene-catalog.json`.
- **Charakter erschaffen:** Oben in der Leiste auf **Charaktere** klicken. Der Baukasten macht neue Figuren aus Merkmalen: Geschlecht, Alter, Herkunft, Hautton, Körperbau, Größe, Haare, Bart, Augen, Gesicht, Ausdruck, Kleidung und Besonderheiten wie Sommersprossen oder Brille. Was auf **Zufällig** steht, würfelt mAIndory bei jedem Lauf neu, passend zu Herkunft und Alter. Eine gewählte Herkunft trägt ein, was dort typisch ist: Hautton, Haarfarbe, Haarstruktur und Augen. Ab 60 Jahren werden die Haare grau, ein Afro bringt krauses Haar mit. Von selbst Eingetragenes steht in Blau da. Was du selbst ausgewählt hast, bleibt stehen, und alles lässt sich ändern. Der Hintergrund ist neutral. **Läufe** legt fest, wie viele verschiedene Personen entstehen, höchstens 50. Unter jedem Bild steht, was gewürfelt wurde. Modell und LoRAs stehen oben im Baukasten und gelten auch im Formular. Die Tags über der Auswahl filtern sie. Braucht eine LoRA Trigger Words, gehören sie in das Feld **Trigger Words**: Sie kommen vor den Prompt. Bekannte Wörter der angekreuzten LoRAs stehen darunter, ein Klick setzt sie ein. In **Szenen** gibt es dasselbe Feld. **Speichern** merkt sich alle Merkmale, das Modell, die LoRAs, die Trigger Words und die Läufe unter einem Namen, die letzte Auswahl bleibt auch so stehen. Bei der Kleidung **Unterwäsche** trägt ein Mann eine schlichte Unterhose, eine Frau BH und Unterhose, damit man den Körperbau sieht. Zufällig kommt sie nie vor. Auch die LoRA einer Person lässt sich ankreuzen. Dann kommt das Gesicht von ihr, und alle Läufe sehen sich ähnlich. Die Bildgröße gilt wie im Formular. Die Texte sind für Krea 2 geschrieben. **Diesen Text ins Formular** übernimmt den gezeigten Text zum Ändern. Alle Merkmale stehen im Bild, auch die gewürfelten: In **Meine Bilder** zeigen die Angaben die Zeile **Charakter**, und **Charakter anpassen** öffnet den Baukasten mit genau dieser Person, zum Beispiel für eine andere Frisur. Mit dem Startwert des Bildes wird sie ähnlich, aber nicht genau gleich. Gefällt eine Figur, geht es mit ihrem Porträt weiter: in **Meine Bilder** öffnen, dann **Trainingsbilder für LoRA machen** oder **Ganzes Bild ändern** mit dem Szenenkatalog.
- **Karten gestalten:** Oben in der Leiste auf **Karten** klicken. Das macht Grüße und Einladungen mit Schrift im Bild, zum Beispiel für WhatsApp. Zur Wahl stehen 56 Anlässe, von Silvester, Ostern und Weihnachten über Geburtstag, Hochzeit und Einschulung bis zu Gute Besserung und Trauer, jeder mit passenden Sprüchen, Motiven und einer Schrift. Alles lässt sich ändern: eigener Spruch, zweite Zeile wie „Liebe Oma“, Schrift, Stil, Platz der Schrift und Bildformat. Was auf **Zufällig** steht, ist bei jeder Karte anders. **Abschied vom Tier** zeigt dein Tier auf dem Weg über die Regenbogenbrücke: Bei **Motiv** das Tier wählen, bei **Noch etwas?** sein Aussehen beschreiben. **Eigener Anlass** ist für alles, was fehlt. Voreingestellt sind Hochformat 9:16 und 0,5 Megapixel, unabhängig vom Formular. Karten entstehen ohne LoRAs. Kurze Sprüche gelingen am besten. Vor dem Verschicken jeden Buchstaben prüfen und das Bild mit **Als JPG speichern** sichern, dann steht kein Prompt darin.
- **Szenen:** Eine Beschreibung oben, unter **Szenen** (aufklappen) pro Zeile eine Szene. Jede Zeile ergibt ein eigenes Bild. Szenenlisten lassen sich speichern. Mit `[9:16]` am Anfang bekommt eine Zeile ihr eigenes Bildformat. Mit **Jede Szene mit eigenem Startwert** unterscheiden sich die Bilder stärker, ohne den Haken beginnen alle Szenen mit demselben Startwert.
- **Zufällig abwechseln:** Aufklappen, ein Merkmal wie **Haare** oder **Ort** anklicken und die Liste nach Wunsch ändern, zum Beispiel „Haare: blond, braun, rot“. Jedes Bild bekommt aus jeder Zeile eine andere Möglichkeit. Welche es war, steht unter dem Bild.
- **Wildcards:** Unter **Zufällig abwechseln** lädt **Wildcard-Datei laden** fertige Wortlisten, zum Beispiel von Civitai, als `.txt` oder `.zip`. Geladene Dateien bleiben dauerhaft in mAIndory gespeichert, auch nach einem Neustart. Das Original auf der Festplatte wird danach nicht mehr gebraucht, eine ZIP-Datei muss nicht entpackt werden. **Umbenennen** gibt ihnen einen eigenen Namen. Unter der Auswahl stehen alle Zeilen der gewählten Liste. Fertige Bildbeschreibungen ankreuzen und auf **als Szenen eintragen** klicken: Jede Zeile wird ein eigenes Bild und lässt sich vorher noch ändern. Ganz oben steht dann nur noch, wer zu sehen ist. Bei Wortlisten wie Farben oder Orten gibt **Zufällig ziehen** jedem Bild eine andere Zeile. Nennt eine Zeile eine LoRA (`<lora:name:0.8>`), schaltet mAIndory sie nur für dieses Bild dazu, wenn sie installiert ist und zum Modell passt. Ein genanntes Modell wird nur angezeigt. Bei Krea 2 fallen Gewichte wie in `(rost:1.2)` weg, das Wort bleibt. Vor Version 0.14 geladene Dateien enthalten keine LoRA-Angaben mehr und müssen dafür neu geladen werden. Listen dürfen Auswahlen wie `{rot|blau}` und andere Listen (`__name__`) enthalten. Dateien im Format `.yaml` gehen nicht.
- **Körperhaltung übernehmen (nur Krea 2):** Ein Vorlagenbild vom Computer oder mit **Aus „Meine Bilder“** auswählen. Oder ein Bild in **Meine Bilder** öffnen und auf **Haltung übernehmen** klicken. mAIndory zeichnet daraus ein Strichmännchen ohne Gesicht, nur das geht an das Bildmodell. Die Person im neuen Bild kommt aus dem Text. Fehlt das Feld, `Install.cmd` noch einmal starten.
- **Stil:** Foto, Schwarz-Weiß, Ölgemälde, Anime und weitere. Die Auswahl hängt eine passende englische Beschreibung an den Prompt an, das Textfeld bleibt unverändert. Mit einem ausgewählten Bild wird dessen Stil geändert, das Textfeld darf dann leer bleiben.
- **Prompt verfeinern und übersetzen:** Ein Sprachmodell auf dem eigenen Rechner schreibt den Text aus oder übersetzt ihn ins Englische. Ausgeschrieben steht zuerst das Bild im Ganzen da, dann das Wichtigste, der Hintergrund und zuletzt das Licht.
- **Chat:** Oben in der Leiste auf **Chat** klicken. Dort antwortet Gemma 4 von Google auf Fragen, übersetzt, kürzt oder schreibt Prompts. Mit **Bild anhängen** geht es um ein Bild aus **Meine Bilder**. **Als Prompt übernehmen** setzt eine Antwort ins Formular. **Prompt schreiben** macht aus ein paar Stichwörtern einen ausführlichen englischen Prompt und setzt ihn gleich ins Formular, genauso wirkt `/prompt` vor den Stichwörtern. Soll etwas anders werden, den Chat wieder öffnen, zum Beispiel „bei Nacht“ schreiben und noch einmal auf **Prompt schreiben** klicken. Sind mehrere Fassungen von Gemma 4 installiert, wechselt **Modell** zwischen ihnen, oder `/model e4b` im Textfeld. Mit **Erst nachdenken** geht Gemma eine knifflige Frage Schritt für Schritt durch, bevor es antwortet, das dauert länger. Das Modell bleibt geladen, solange das Fenster offen ist, erst danach macht es Platz für das Bildmodell. Entstehen gerade Bilder, wartet der Chat, bis sie fertig sind. Jeder Chat wird gespeichert und lässt sich unter **Gespeicherte Chats** wieder öffnen, fortsetzen oder löschen, auch alle auf einmal. **Löschen** unter einer Antwort entfernt nur diese Antwort und ihre Frage. **Exportieren** speichert den Chat als Markdown-Datei. Bei sehr langen Gesprächen zählt der Anfang nicht mehr. Chats über ein privates Bild blendet **Alt+P** mit aus. Die Datei `chats.json` ist nicht verschlüsselt. Alles bleibt auf dem eigenen Rechner.
- **Bild beschreiben:** Im geöffneten Bild auf **Bild beschreiben** klicken, Umfang und Sprache wählen und starten. Der Text lässt sich ändern, kopieren oder als Prompt übernehmen. Könnte eine echte Person zu sehen sein, bleiben Gesicht und Körper unerwähnt.
- **Sprachmodell wechseln:** Beides braucht Gemma 4 aus dem Installer. Liegen mehrere Dateien `gemma4_…` im Ordner `text_encoders`, zum Beispiel [Gemma 4 12B](https://huggingface.co/Comfy-Org/gemma-4), lässt sich im Zahnrad eine wählen.
- **Foto oder Bild bearbeiten:** Ein Bild vom Computer oder mit **Aus „Meine Bilder“** auswählen. Oder ein Bild in **Meine Bilder** öffnen und auf **Ganzes Bild ändern** klicken. Dann beschreiben, was sich ändern soll, zum Beispiel „Setz Bäume auf die Wiese“. Mit Krea 2 und FLUX lässt sich auch ein anderes Bildformat wählen, das Modell ergänzt dann die Ränder. **Foto auffrischen** trägt einen fertigen Text für alte oder unscharfe Fotos ein. Das Modell malt das Foto dabei neu, Gesichter können leicht abweichen. Ist noch eine Charakter-LoRA angekreuzt (Tag „Character“ oder eingetragener Rufname), fragt mAIndory beim Auswählen des Bildes, ob sie abgewählt werden soll.
- **Modelle und LoRAs bewerten:** Das Zeichen neben **Modell** wechselt mit jedem Klick: ★ gut, ? noch testen, ✕ aussortieren, ☆ keine Bewertung. Es steht in der aufgeklappten Liste rechts, ★ kommt nach oben und ✕ nach unten. Auch in der Übersicht **Modelle und LoRAs ansehen** lässt es sich ändern, dort zeigt ein Klick auf **✕ aussortieren** nur diese Modelle. Bei LoRAs steht dasselbe Zeichen unter dem Namen. Ihre Liste wird erst nach dem Schließen der Übersicht oder beim nächsten Laden neu sortiert, damit beim Klicken nichts verrutscht. Die Bewertung ist nur eine Notiz, sie löscht und verschiebt nichts. Ein grünes ✓ davor steht bei den offiziellen Modellen, die mAIndory am Dateinamen erkennt. Ohne ✓ ist es ein umgebautes Modell.
- **Modelle und LoRAs ansehen:** Der Knopf neben **Modell** öffnet eine Übersicht: links alle Modelle, rechts die LoRAs, die zum gewählten Modell passen. Ein Klick links wählt das Modell, ein Klick rechts kreuzt eine LoRA an oder ab. Das Bild dazu ist dein neuestes Bild damit, ein Favorit geht vor. Bei den LoRAs zählen nur Bilder, die mit dem gewählten Modell entstanden sind. Ein Doppelklick auf eine LoRA zeigt alle diese Bilder, ein Klick auf eins davon zeigt es groß. Beide Seiten haben ein eigenes Suchfeld. Die Suche rechts zeigt darunter auch Treffer bei anderen Modellen, ein Klick darauf wählt das passende Modell mit aus. **Schließen** führt zurück zum Prompt. Das Videomodell Wan 2.2 steht links unter **Video**, ein Klick darauf öffnet **Video aus Text**. Der Stift ändert Name, Tags und Quelle, der Mülleimer legt die Datei in den Papierkorb von Windows. Ist im Zahnrad ein zweiter Modellordner eingetragen, lagert der Pfeil nach rechts die Datei dorthin aus und der Pfeil nach links holt sie zurück. Sie bleibt dabei benutzbar, lädt von einer langsamen Platte aber länger. LoRAs, für die kein Modell installiert ist, stehen links unten unter **Modell fehlt**. Modelle und LoRAs für Pony, Illustrious und NoobAI bekommen eigene Gruppen, wenn Civitai oder der Dateiname sie verrät.
- **Was passt zu welchem Modell:** Das „i“ neben **Rechenverfahren** und **Scheduler** öffnet eine Tabelle für das gewählte Modell: was gut passt, was länger dauert und was du besser nicht nimmst.
- **Werte vergleichen:** Unter **Genaue Werte** Schritte, Rechenverfahren oder Scheduler wählen. mAIndory macht je Wert ein Bild, sonst bleibt alles gleich. Den besten Wert übernimmt der Knopf **… als Standard merken** unter dem Bild.
- **Presets:** Ganz oben auf **Speichern** klicken und einen Namen eingeben. Gemerkt werden Prompt, Szenen, Merkmale zum Abwechseln, Modell, LoRAs mit Stärke, die zwei Figuren samt Anordnung, Stil, Bildformat, Anzahl und genaue Werte. Der Startwert gehört nur dazu, wenn bei **Startwert behalten** ein Haken ist. Bilder gehören nicht dazu. Ohne den Haken bei **Prompt und Szenen mitspeichern** gilt das Preset für jeden Prompt. **Bearbeiten** öffnet ein Fenster zum Ändern, Umbenennen, Kopieren und Löschen, ohne das Preset zu laden. **Kopieren** legt ein neues Preset mit den Werten an, die gerade im Fenster stehen, das alte bleibt unverändert. Mit **Kategorien** lassen sich Presets einteilen: Kategorie anlegen, Presets darin anhaken, speichern. Ein Klick auf **Preset** zeigt dann zuerst nur die Kategorien, ein Klick auf eine Kategorie ihre Presets. Jedes Preset steht in höchstens einer Kategorie, alle anderen stehen unter **Ohne Kategorie**. Auch aus einem fertigen Bild geht es: in **Meine Bilder** auf **Einstellungen ins Formular übernehmen** klicken und dann speichern.
- **Empfohlene Werte eines Modells:** Neben **Modell** auf den Stift klicken. Unten stehen Sampler, Scheduler und Schritte zum Eintragen, bei manchen Modellen auch CFG. **Von der Modellseite laden** liest sie aus der Beschreibung bei Civitai oder Hugging Face und zeigt die Textstelle dazu. Nicht jede Seite nennt solche Werte. Steht dort ein Bereich wie 20 bis 30 Schritte, nimmt mAIndory die Mitte. **Übernehmen** setzt die Werte ins Formular.
- **Eigener Standard je Modell:** Unter **Genaue Werte** merkt sich der Stern neben Schritten, CFG, Rechenverfahren und Scheduler den eingestellten Wert für das gewählte Modell. Ab dann beginnt das Modell immer damit. Noch ein Klick stellt die Vorgabe von mAIndory wieder her.
- **LoRAs:** Dateien in den Unterordner `loras` des Modellordners kopieren und auf **Zurücksetzen** klicken. Sind welche angekreuzt, wählt das ✕ neben der Überschrift alle auf einmal ab. Name, Tags und Link zur Quelle sind frei wählbar. Eine **kurze Beschreibung** erscheint beim Zeigen mit der Maus auf den Namen, das gibt es auch für Modelle. Braucht eine LoRA einen Rufnamen, lässt er sich beim Stift eintragen: Im Prompt genügt dann ihr Name aus der Liste, mAIndory setzt dafür den Rufnamen ein. Darunter ist Platz für beliebig viele **Trigger Words**, je Zeile eines. Neben LoRAs mit bekannten Trigger Words steht ein **i**: Es zeigt sie an, ein Klick auf ein Wort setzt es in den Prompt. mAIndory liest sie aus der Datei, wenn sie dort eindeutig stehen. **Trigger Words suchen** fragt bei Civitai nach, auch dabei wird nur die Prüfsumme übertragen. **Quelle suchen** fragt auf Klick bei Civitai nach der passenden Seite, übertragen wird nur die Prüfsumme der Datei. Sie wird angezeigt und gespeichert, auch wenn Civitai nichts findet. Das geht auch bei Modellen. Verschiedene Stärken lassen sich direkt vergleichen. Die Liste ist durchsuchbar und lässt sich zuklappen.
- **Zwei Figuren in einem Bild:** Unter den LoRAs zwei Figuren wählen und im Prompt ihre Namen verwenden, zum Beispiel „Anna und Ben laufen Hand in Hand durch den Wald“. Zwei LoRAs auf einmal geben sonst oft beiden dasselbe Gesicht. Dagegen gibt es zwei Wege, wählbar unter **Mehr Einstellungen** bei **So entsteht das Bild**:
  - **Mit beiden LoRAs, jede in ihrem Bereich** (nur Krea 2): Auf einer kleinen Bühne stehen zwei Gliederpuppen. Eine Figur ziehen verschiebt sie, den violetten Knopf ziehen dreht sie, bis sie zum Beispiel liegt oder zur Seite schaut. Der Regler **Entfernung** holt sie näher oder schiebt sie weiter weg, die nähere ist vorne. Was beide tun, steht im Prompt. Die Positionen lassen sich auch aus einem Bild mit zwei Personen übernehmen, Gesicht und Kleidung werden dabei nicht gelesen. Unter **Haltung der Puppen** legst du fest, ob das Modell sich genau nach ihnen richtet (dauert länger) oder die Haltung nur beschrieben bekommt. Anordnungen lassen sich unter einem Namen speichern. Die Stärke ist für jede Figur einstellbar, mAIndory merkt sie sich. Erscheinen bunte Pünktchen, etwas weniger nehmen, zum Beispiel 0,9. Kleidung, die nur eine Figur betrifft, passt unter **Mehr Einstellungen** in ihr eigenes Feld.
  - **Über zwei Einzelbilder, ohne LoRA:** mAIndory macht von jeder Figur einmal ein Einzelbild und setzt beide danach zusammen. Das geht auch mit FLUX und Qwen Image 2.1.

  Fehlt der erste Weg, den Installer noch einmal starten und danach mAIndory neu starten. Haben die LoRAs mit Figuren einen eigenen Tag, lässt sich die Auswahl im Zahnrad darauf begrenzen.
- **Fertige Prompts einfügen:** Enthält ein kopierter Prompt auch Modell, LoRAs oder Werte, zeigt ein Fenster, was darin steht. Ankreuzen, was ins Formular soll, oder nichts übernehmen. Heißt eine Datei hier anders als im Prompt, dort die richtige auswählen. mAIndory merkt sich das.
- **Person freistellen:** Schneidet im geöffneten Bild unter **Meine Bilder** den Vordergrund aus und setzt ihn auf hellgrauen Hintergrund, zum Beispiel als Vorlage für neue Szenen. Gesicht und Pose bleiben dabei genau gleich. Fehlt der Knopf, `Install.cmd` noch einmal starten, dann wird das nötige Modell geladen.
- **Gesicht ausschneiden:** Gefällt dir ein Gesicht, schneidet dieser Knopf im geöffneten Bild unter **Meine Bilder** nur den Kopf mit etwas Hals aus und setzt ihn auf hellgrauen Hintergrund. Er wird nicht neu gemalt, jeder Bildpunkt bleibt wie im Original. Das Ergebnis liegt als eigenes Bild in **Meine Bilder** und lässt sich dort mit **Ganzes Bild ändern** oder im **Szenenkatalog** als **Bild der Figur** für neue Bilder verwenden. Bei mehreren Leuten nimmt mAIndory den größten Kopf. Je größer das Gesicht im Original, desto besser die Vorlage. Fehlt der Knopf, fehlt eines der Modelle für **Person freistellen** oder zum Suchen in **Bereich ändern**.
- **Tools:** Oben Bilder auswählen, darunter das Werkzeug anklicken. **Aus „Meine Bilder“** zeigt die eigenen Bilder mit ihren Ordnern zum Anklicken, **Dateien auswählen** nimmt Bilder von der Festplatte. Aus der Übersicht **Meine Bilder** lassen sie sich auch mit der Maus auf **Tools** ziehen, auch auf den Knopf in der Leiste oben, angehakte alle zusammen. Weitere kommen dazu, bis ein Werkzeug gelaufen ist, danach beginnt die Auswahl neu. Ergebnisse aus eigenen Bildern landen in **Meine Bilder**, im Ordner des Originals. Bei Dateien von der Festplatte landen sie im Ordner „Downloads“, vergrößerte und verschönerte immer in **Meine Bilder**. In **Meine Bilder** geht es auch mit dem Knopf **Tools**, im geöffneten Bild oder mit mehreren angehakten.
- **Größer machen (unter Tools):** Auch mehrere Bilder nacheinander. 1,5- bis 4-fache Größe in halben Schritten, oder gleich groß und nur schärfer. Das Verfahren **Gründlich** (SeedVR2) holt auch aus alten und unscharfen Fotos Einzelheiten heraus und bleibt näher am Original als **Foto auffrischen**. Fehlende Einzelheiten errät es. In **Meine Bilder** geht es direkt aus dem geöffneten Bild.
- **Gesicht verschönern (unter Tools):** Verbessert Selfies und andere Fotos, auch von der Festplatte und mehrere nacheinander. Einen Prompt braucht es nicht, alle Änderungen stehen zur Auswahl und lassen sich kombinieren: Haut glätten oder natürliche Hautstruktur, Unreinheiten, Falten und Augenringe weg, Zähne weißer, Hautton, Alter in 5-Jahres-Schritten, Lächeln, schmaleres Gesicht, Augenfarbe, Bart, Brille, Kopfbedeckung, Haarfarbe, Frisur, Make-up, Licht und Hintergrund. **Fertige Looks** stellen mehrere davon auf einmal ein.
  - **Nur das Gesicht** sucht den größten Kopf, ändert nur diesen Ausschnitt und setzt ihn mit weichem Rand zurück. Der Rest des Fotos bleibt unverändert. **Ganzes Foto** malt alles neu, mit höchstens 2 Megapixeln. Für Licht und Hintergrund ist das nötig.
  - Bis zu vier **Varianten** zum Aussuchen, ein Schieber zeigt vorher und nachher. Das Original bleibt erhalten, die Ergebnisse liegen in **Meine Bilder**.
  - Das **Modell** ist wählbar. Krea 2 nimmt dafür die LoRA **General Edit V2**, die gezielte Änderungen besser umsetzt. Fehlt sie, `Install.cmd` noch einmal starten (0,9 GB). FLUX 3 nimmt für **Natürliche Hautstruktur** eine eigene LoRA, wenn sie installiert ist. LoRAs aus der eigenen Liste und umgebaute Modelle bleiben bei Fotos gesperrt.
  - Je mehr sich auf einmal ändert, desto weniger ähnlich wird die Person. Nur für Fotos von Erwachsenen, die einverstanden sind. „Jünger“ bleibt immer erwachsen.
- **Bild groß ansehen:** Ein Klick auf ein fertiges oder geöffnetes Bild oder auf den Doppelpfeil in **Meine Bilder** zeigt es über die ganze Seite, ein weiterer Klick in voller Auflösung. Esc schließt. Mit Strg+Klick öffnet es sich in einem neuen Tab.
- **Zwei Bilder vergleichen:** In **Meine Bilder** zwei Bilder ankreuzen und auf **Vergleichen** klicken. Sie stehen groß nebeneinander. Ein Klick zeigt beide in voller Auflösung an derselben Stelle. **Mit Schieberegler vergleichen** legt sie übereinander, die Grenze lässt sich unten oder direkt im Bild verschieben, und **Automatisch bewegen** lässt sie langsam hin und her wandern. Im **Explorer** geht es genauso: zwei Bilder markieren, auch je eins in jeder Spalte, und auf **Vergleichen** klicken oder **V** drücken. Links steht dann das ältere als **Vorher**, **Seiten tauschen** dreht das um.
- **Zuschneiden, verkleinern (unter Tools):** Quadratisch, 9:16 fürs Handy, andere Formate oder ein frei gezogener Rahmen. Den Rahmen mit der Maus oder den Pfeiltasten verschieben. Für E-Mails reicht **Ganzes Bild** mit 1600 Pixeln und JPG.
- **Bild anpassen (unter Tools):** Acht Regler mit Vorschau: Helligkeit, Kontrast, Sättigung, Farbwärme, Schärfen, Glätten, Filmkorn und dunkle Ränder. Das rechnet der Browser allein, ohne KI und Grafikkarte. Die Einstellungen gelten für alle gewählten Bilder, die Originale bleiben. Aus JPG wird wieder JPG, aus allem anderen PNG. **In „Meine Bilder“ ablegen** legt das Ergebnis dorthin statt in den Ordner „Downloads“, immer als PNG.
- **Format umwandeln (unter Tools):** Beliebige Bilder in JPG, PNG oder WebP umwandeln, auch mehrere auf einmal. Zum Weitergeben eigener Bilder geht es direkt mit **Als JPG speichern**, bei angehakten Bildern mit **Als JPG**. Die neuen Dateien landen im Ordner „Downloads“, ohne Prompt und Aufnahmeort.
- **Profilbild aus Selfie (unter Tools):** Macht aus einem Foto ein gezeichnetes Profilbild, zum Beispiel für WhatsApp. mAIndory sucht das größte Gesicht, nimmt Kopf und Schultern und malt sie neu: als 3D-Animationsfilm, Comic, Anime, Ölgemälde, Aquarell, Bleistiftzeichnung oder Pixelgrafik. Dazu gibt es den Hintergrund, bis zu 4 Varianten und die Form **Rund mit Ring**, **Rund** oder **Quadratisch**. Mit Krea 2 bestimmt **Ähnlichkeit**, ob der Stil stärker durchkommt (links) oder das Bild näher am Foto bleibt (rechts), empfohlen ist 1. Runde Bilder sind außen durchsichtig. Viele Dienste schneiden Profilbilder selbst rund zu, dort passt **Quadratisch**. Das Ergebnis liegt in **Meine Bilder**.
- **Hintergrund entfernen (unter Tools):** Person oder Gegenstand bleibt, der Rest wird durchsichtig. Heraus kommt ein PNG.
- **Hintergrund einsetzen (unter Tools):** Setzt eine Person oder einen Gegenstand vor ein anderes Foto, zum Beispiel dein Selfie vor einen Wald. Zuerst das Bild mit der Person auswählen, dann den Hintergrund, und auf **Freistellen** klicken. Danach die Person mit der Maus oder den Pfeiltasten verschieben, Größe, Helligkeit, Farbwärme und weiche Kanten einstellen und speichern. Ein schon freigestelltes PNG kommt von selbst nach vorn. Es wird nichts neu gemalt, das Gesicht bleibt also genau gleich, aber auch Schatten und Lichtrichtung. Am besten passen Fotos mit ähnlichem Licht.
- **Collage (unter Tools):** Setzt mehrere Bilder in ein Raster, auf Wunsch mit Beschriftung. **Unterschiede eintragen** schreibt bei Bildern aus mAIndory von selbst darunter, worin sie sich unterscheiden, zum Beispiel Sampler oder Schritte.
- **Prompt auslesen (unter Tools):** Zeigt Prompt und Werte aus einer Bilddatei, auch aus ComfyUI, Automatic1111 und Civitai, und übernimmt sie ins Formular. Viele Webseiten und Messenger entfernen den Prompt, dann steht nichts mehr drin.
- **KI-Bild erkennen (unter Tools):** Schätzt, ob Bilder mit KI erzeugt wurden, auch mehrere auf einmal. Gerechnet wird auf dem Prozessor deines PCs, die Bilder werden nirgends gespeichert. Die Zahl ist eine Schätzung, kein Beweis. In einem kleinen Test erkannte es 3 von 3 bearbeiteten Bildern aus FLUX 3 Klein und 15 von 20 aus FLUX.1 dev, von 20 echten Fotos schlug keines an. Wurde in einem Foto nur eine Stelle geändert, übersieht es das oft. Der Knopf erscheint, sobald die Extras des Installers da sind.
- **Geänderte Stellen zeigen (unter Tools):** Färbt rot, wo ein Foto vermutlich nachträglich geändert wurde, zum Beispiel mit **Bereich ändern**. Gerechnet wird auf dem Prozessor, 10 bis 20 Sekunden pro Bild, gespeichert wird nichts. In einem Test mit 10 nachgestellten Änderungen lag der stärkste Punkt der Karte 9-mal richtig. Auch unveränderte Fotos haben manchmal rote Flecken, und bei ganz mit KI erzeugten Bildern sagt die Karte nichts aus. Der Knopf erscheint, sobald [TruFor](#trufor) da ist.
- **Angaben aus einem Bild übernehmen:** Enthält ein Bild einen gespeicherten Prompt, zeigt ein Fenster, was darin steht. Ankreuzen, was ins Formular soll, und bei Bedarf Prompt, Modell, LoRAs oder Werte vorher ändern. **Nichts übernehmen** lässt das Formular, wie es ist. Das Fenster erscheint, wenn du bei **Foto oder Bild bearbeiten** eine Datei auswählst, bei **Ganzes Bild ändern**, bei **Einstellungen ins Formular übernehmen** und unter Tools bei **Prompt auslesen**. Bei Fotos bleiben LoRAs gesperrt.
- **Bilder hinzufügen:** Kopiert PNG-, JPG- und WebP-Dateien von der Festplatte nach **Meine Bilder**, in den gerade geöffneten Ordner. Die Originale bleiben, wo sie sind. Bilder aus mAIndory behalten Prompt und Einstellungen. Alle anderen gelten als Foto, auch KI-Bilder von anderen Seiten.
- **Kopieren nach …:** Legt ein geöffnetes oder mehrere angehakte Bilder aus **Meine Bilder** in einen Ordner deiner Wahl, immer unverschlüsselt und mit Prompt in der Datei. Vorhandene Dateien werden nicht überschrieben. Direkt auf dem Desktop oder in „Dokumente“ erlaubt der Browser das nicht, in einem Unterordner dort schon.
- **Zwei Figuren in ein Bild (Krea 2, FLUX und Qwen Image 2.1):** In **Meine Bilder** zwei Bilder anhaken und auf **Beide als Vorlage nehmen** klicken, das zuerst angehakte ist Bild 1. Im Formular lassen sich beide tauschen: ein Bild mit der Maus auf das andere ziehen. Einzeln geht es im geöffneten Bild mit **Ganzes Bild ändern** und **Als zweites Bild nehmen**. Im Text steht, was beide tun, zum Beispiel „Beide gehen Hand in Hand durch den Wald“. Das geht nur mit Bildern, die hier aus Text entstanden sind, nicht mit Fotos.
- **Meine Bilder:** Filtern nach Modell, LoRA, Datum, Text, Trainingsbildern und Favoriten, senden, löschen (Papierkorb von Windows), Einstellungen ins Formular übernehmen, ganze Bilder bearbeiten und einzelne Bereiche ändern. Ist ein Bild angekreuzt, nimmt **Alle** in der Leiste unten auch die übrigen dazu, die der Filter gerade zeigt.
- **Bereich ändern:** Die Stelle anmalen oder ein Wort eingeben, zum Beispiel „Jacke“, und auf **Markieren** klicken. Danach beschreiben, was dort zu sehen sein soll. Bei freigestellten Bildern muss das Original noch in **Meine Bilder** liegen. Bei Bildern aus Krea 2 gibt es zwei Verfahren: **Schnell** und **Gründlich**. **Gründlich** fügt die Änderung besser ein, dauert aber etwa dreimal so lange. Dafür das ganze fertige Bild beschreiben, nicht nur die Stelle.
- **Bild erweitern (Krea 2):** Malt an einer oder mehreren Seiten etwas dazu, zum Beispiel mehr Landschaft oder einen abgeschnittenen Kopf. Im geöffneten Bild auf **Bild erweitern** klicken, Seiten und Breite wählen und das ganze neue Bild beschreiben. Größer als 4 Megapixel geht nicht. **Ganze Figur von Kopf bis Fuß** macht aus einem Porträt ein Ganzkörperbild: Das Porträt kommt verkleinert oben hinein, der Körper wird darunter gemalt. Was die Person unten trägt, steht im Textfeld und lässt sich ändern. Diese Auswahl braucht SAM 3.1. Erweitern geht nur bei Bildern, die hier aus Text entstanden sind. Fehlt der Knopf, den Installer noch einmal starten und danach mAIndory neu starten.
- **Video daraus machen:** Im geöffneten Bild unter **Meine Bilder** eine von 20 Bewegungen wählen oder selbst eine beschreiben, dazu Kamera und Stufe. **Vorschau** macht 2 Sekunden in klein, **Fertig** 5 Sekunden in groß. Auf einer RTX 5070 Laptop (8 GB) dauert das etwa 2 und 12 Minuten. **Schneller, aber mehr Fehler** verkürzt die große Stufe auf etwa 6½ Minuten. Am besten gelingen ruhige Bewegungen, Gesten mit den Händen gehen oft schief. Die Videos haben keinen Ton, liegen als MP4 in **Meine Bilder** und werden wie Bilder verschlüsselt. Es geht nur mit Bildern, die hier aus Text entstanden sind. Fehlt der Knopf, den Installer noch einmal starten, Wan 2.2 dazunehmen und mAIndory neu starten.
- **Video aus Text:** Im Formular beschreiben, was zu sehen ist und was passiert, dann neben **Bild erstellen** auf **Video** klicken. Quer- oder Hochformat wählen, dazu eine Bewegung, falls sie noch nicht im Text steht, Kamera und Stufe. Der Text wird dafür immer ins Englische übersetzt, weil Wan Deutsch kaum versteht. Der Stil aus dem Formular gilt mit, Modell, LoRAs, Szenen und Fotos nicht. Die Zeiten liegen ungefähr bei denen von **Video daraus machen**, für Videos aus Text sind sie nicht gemessen.
- **Ähnlichkeit zum Bild (Krea 2):** Der Regler erscheint, wenn ein Foto oder Bild gewählt ist, und geht in Viertelschritten von 1 (locker) bis 4 (sehr stark). 2 ist normal, 3 entspricht dem früheren „Stark“. Ab 2,5 bleiben auch Haltung und Ausschnitt nah am Bild, für eine neue Haltung also darunter bleiben. Werte über 3 sind zum Ausprobieren. Erscheint die Person doppelt, den Regler etwas nach links ziehen.
- **Nur den geänderten Teil neu berechnen (Krea 2):** Dieser Haken steht unter **Ähnlichkeit zum Bild**, wenn ein Foto oder Bild gewählt ist. mAIndory sucht nach den ersten Schritten die Stelle, die sich ändert, und berechnet nur noch diese. Das geht schneller, und der Rest bleibt unverändert. Betrifft die Änderung fast das ganze Bild, entsteht es wie sonst komplett neu. Mit zwei Bildern geht es nicht.
- **Unverändertes aus dem Original behalten (Krea 2):** Krea 2 malt beim Bearbeiten das ganze Bild neu, auch die Stellen, die gleich bleiben sollen. Mit diesem Haken kommen dort die Bildpunkte des Originals zurück, mit weichem Übergang. Er erscheint ab Ähnlichkeit 2,5, denn darunter verschiebt sich das Bild. In zwei Versuchen kamen 53 und 94 % des Bildes aus dem Original. Bei neuem Stil oder neuem Licht den Haken weglassen. Mit zwei Bildern, einem anderen Format oder **Nur den geänderten Teil neu berechnen** geht er nicht.
- **Mehr Abwechslung zwischen den Bildern (Krea 2):** Sehen sich mehrere Bilder zu ähnlich, macht dieser Haken Gesichter, Kleidung und Bildausschnitt verschiedener. Dafür hält sich das Bild weniger genau an den Prompt. Er gilt nur für Bilder aus Text, auch bei zwei Figuren mit beiden LoRAs. Zusammen mit einem Foto, einer Körperhaltung oder zwei Einzelbildern geht er nicht.
- **Papierkorb in Meine Bilder:** Der Mülleimer auf einem Bild blendet es sofort aus, ohne Rückfrage. **Rückgängig** steht danach zehn Sekunden lang unten, Strg+Z geht auch. Die Datei bleibt im Bilderordner. Unter **Papierkorb** holt der Pfeil ein Bild zurück, der Mülleimer löscht nach einer Rückfrage die Datei, **Papierkorb leeren** alle zusammen. Gelöschte Dateien liegen dann noch im Papierkorb von Windows.
- **Archiv:** Für Bilder, die für den Papierkorb zu schade sind, „Meine Bilder“ aber unübersichtlich machen. Zuerst im Zahnrad einen **Archivordner** wählen und speichern, er darf auf einem anderen Laufwerk liegen. Danach verschiebt **Ins Archiv** (Taste **I**) das geöffnete Bild oder alle angehakten dorthin, im Explorer auch durch Ziehen auf **Archiv**. Unter **Archiv** lassen sie sich ansehen, durchsuchen und **Zurückholen**, Ordner und Favorit bleiben dabei erhalten. mAIndory liest das Archiv erst, wenn du es öffnest. Unter Windows ist dort jedes Bild verschlüsselt, auch wenn die Verschlüsselung sonst aus ist. Dafür braucht es einmal einen [Schlüssel](#bilder-verschlüsseln-optional), und **Alle Bilder entschlüsseln** lässt das Archiv aus. Um einen Bereich zu ändern, das Bild zu erweitern oder etwas freizustellen, das Bild zuerst zurückholen. Das gilt auch, wenn ein altes Original im Archiv liegt und eine Änderung daran wiederholt werden soll. Der Archivordner gehört ins Backup.
- **Kommentar:** Im geöffneten Bild lässt sich eine eigene Notiz eintragen. Sie steht in der Bilddatei, bei verschlüsselten Bildern ebenfalls verschlüsselt, und die Suche in **Meine Bilder** findet sie. Das geht nur bei PNG-Bildern. Wer die Originaldatei weitergibt, gibt den Kommentar mit, in JPG-Kopien und Trainingsbildern steht er nicht.
- **Unpassende LoRA entfernen:** Nennt ein älteres Bild eine LoRA, die für ein anderes Modell gemacht ist, steht im geöffneten Bild „ohne Wirkung“ dabei. Der Knopf darunter nimmt den Eintrag aus der Bilddatei. Das Bild selbst, der Prompt und alle anderen Angaben bleiben gleich.
- **Ordner in Meine Bilder:** **Neuer Ordner** anklicken, Bilder ankreuzen und unten **In Ordner legen** wählen. Ist ein Ordner geöffnet, legt **Neuer Unterordner** weitere darin an, und **Ordner verschieben** steckt ihn in einen anderen. Ein Ordner zeigt auch die Bilder seiner Unterordner, **Ohne Unterordner** nur die noch nicht einsortierten. Ein Doppelklick auf einen Ordner legt ihn als Start fest: Er wird blau, und **Meine Bilder** öffnet sich immer damit. Die Reihenfolge der Ordner lässt sich mit der Maus ändern: anklicken, festhalten und an die gewünschte Stelle ziehen, oder mit **Strg+←** und **Strg+→**. Sie bleibt gespeichert. Der Explorer zeigt die Ordner von A bis Z, dort lässt sich oben auf die eigene Reihenfolge umschalten. In Auswahllisten, zum Beispiel beim Verschieben, stehen die Ordner immer alphabetisch. Neue Ordner kommen ans Ende. Ist ein Ordner geöffnet, gibt ihm **Farbe** eine eigene Farbe, **Ohne Farbe** nimmt sie wieder weg. Im geöffneten Bild geht es über die Auswahl neben **Favorit**. Die Ordner gibt es nur in mAIndory, auf der Festplatte bleiben alle Bilder zusammen im Bilderordner. Wird ein Ordner gelöscht, bleiben seine Bilder erhalten, bei einem Unterordner liegen sie danach im Ordner darüber. Gespeichert ist die Zuordnung in `ComfyUI\user\default\picture-folders.json`, nicht in den Bildern.
- **Explorer für Meine Bilder:** Steht oben in der Leiste und zeigt zwei Spalten nebeneinander, jede mit Ordnerbaum und Bildern. In schmalen Fenstern ist es eine Spalte, oben schaltest du um. Ein Klick markiert ein Bild, mit **Strg** kommen einzelne dazu, mit **Umschalt** alle bis dorthin. Markierte Bilder auf einen Ordner im Baum oder in die andere Spalte ziehen, ein Doppelklick zeigt eins groß. **Als Liste mit Datum zeigen** wechselt zu einer Liste: vorn ein kleines Bild, dahinter Datum und Uhrzeit der Erstellung, Modell, LoRAs und der Anfang des Prompts, Favoriten tragen einen Stern. Der Regler **Bildgröße** gilt für beide Ansichten. Dort zeigt schon ein Klick auf das kleine Bild es groß, markiert wird in der Zeile daneben. In der Großansicht blättern **←** und **→**, **Entf** legt das Bild in den Papierkorb und zeigt das nächste, **Strg+Z** holt es zurück. Hat eine Datei keine Zeit im Namen, zum Beispiel ein hinzugefügtes Foto, steht dort das Dateidatum. Die Bilder sind nach Tagen gruppiert, ein Klick auf den Tag markiert alle seine Bilder, mit **Strg** kommen weitere Tage dazu. Oben lässt sich die Reihenfolge umdrehen. Jede Spalte hat ein Suchfeld, **Filter** daneben zeigt Modell, LoRA, Trainingsbilder und Favoriten. **Alle markieren** nimmt dann nur, was zu sehen ist. Ein Ordner lässt sich genauso in einen anderen ziehen, seine Bilder und Unterordner kommen mit, auf **Alle** gezogen liegt er wieder ganz oben. Anders als in der Übersicht zeigt und zählt ein Ordner hier nur die Bilder, die direkt in ihm liegen. **Rückgängig** nimmt Verschieben und Umbenennen Schritt für Schritt zurück, solange der Explorer offen ist, nach dem Löschen eines Ordners nur noch spätere Schritte.
- **Private Ordner:** Im Explorer einen Ordner anklicken und **Privat** wählen, er bekommt ein Schloss. Das gilt auch für alle Unterordner. **Alt+P** blendet private Ordner und ihre Bilder überall in mAIndory aus, auch unter **Alle**, im Papierkorb, in der Suche, als Vorschaubild einer LoRA und im Formular. Noch einmal **Alt+P** blendet sie wieder ein und fragt vorher nach dem Passwort vom Start, falls eins festgelegt ist. Der Zustand bleibt nach einem Neustart erhalten, das Zahnrad zeigt ihn an. **Alle exportieren …** lässt ausgeblendete Ordner weg. Das ist nur ein Sichtschutz: Im Bilderordner auf der Festplatte liegen die Bilder weiter, dagegen hilft die Verschlüsselung.
- **Private LoRAs, Modelle und Presets:** Beim Stift neben einer LoRA oder einem Modell und bei Presets unter **Bearbeiten** das Häkchen **Privat** setzen. **Alt+P** nimmt sie zusammen mit den privaten Ordnern aus allen Listen. Bei Bildern, die damit entstanden sind, steht dann „Private LoRA“ oder „Privates Modell“. Auch eine ganze Kategorie von Presets kann privat sein, das Häkchen steht unter **Kategorien**. Dann verschwindet sie mit ihrem Namen und allen Presets darin, auch mit später dazugelegten. Löschst du sie, bleiben ihre Presets und werden einzeln als privat markiert. Ist gerade ein privates Preset geladen, verschwindet auch sein Text und kommt beim Einblenden zurück. Ein Modell bleibt immer sichtbar. Der Name mAIndory oben ist violett und wird rosa, solange Privates ausgeblendet ist. Andere Texte im Formular, der Prompt sichtbarer Bilder und gespeicherte Charaktere bleiben zu sehen.
- **Alle Bilder exportieren:** Im Explorer oben auf **Alle exportieren …** klicken und einen Ordner wählen, zum Beispiel auf einer externen Festplatte. mAIndory legt dort die Ordner aus **Meine Bilder** als echte Windows-Ordner an und kopiert alle Bilder hinein, unverschlüsselt und mit Prompt in der Datei. Bilder ohne Ordner liegen direkt im gewählten Ordner, Papierkorb und Archiv bleiben draußen. Beim nächsten Mal in denselben Ordner kommen nur neue und geänderte Bilder dazu. Überschrieben oder gelöscht wird dort nichts: Ein geändertes Bild bekommt eine Nummer, ein inzwischen verschobenes liegt danach in beiden Ordnern. Direkt auf dem Desktop oder in „Dokumente“ erlaubt der Browser das nicht, in einem Unterordner dort schon. Zurück kommen die Bilder mit **Bilder hinzufügen**. Favoriten, Presets und Einstellungen gehören nicht dazu.
- **Trainingsbilder für eine eigene LoRA:** Unter **Meine Bilder** Bilder ankreuzen und **Als Trainingsbilder** wählen. mAIndory legt Kopien und zu jedem Bild eine Textdatei unter `Training` im Bilderordner ab, ohne den gespeicherten Prompt in der Bilddatei. Daneben liegt alles als ZIP-Datei. Das Training selbst übernimmt ein anderes Programm oder ein Dienst im Internet, siehe [Aus einem Bild eine eigene LoRA](#aus-einem-bild-eine-eigene-lora).

Die Leiste oben bleibt beim Scrollen stehen und springt zu den Bereichen. Die Lupe daneben oder **Strg+K** öffnet die **Schnellsuche**: ein paar Buchstaben tippen, mit den Pfeiltasten auswählen, mit Enter hinspringen. Sie kennt alle Bereiche des Formulars, die Tools, die Fenster und die Einstellungen, auch unter anderen Namen, zum Beispiel „Seed“ für **Genaue Werte**. Was gerade ausgeblendet oder gesperrt ist, steht nicht darin.

Mit der Tastatur geht es auch:

| Taste | Wirkung |
|---|---|
| **Strg+K** | Schnellsuche |
| **Alt+1** | nach oben zum Prompt |
| **Alt+2** | Modell |
| **Alt+3** | Bildformat |
| **Alt+4** | LoRAs |
| **Alt+T**, **Alt+5** | Tools |
| **Alt+M** | Meine Bilder |
| **Alt+7** | Szenenkatalog |
| **Alt+8** | Charakter erschaffen |
| **Alt+9** | Karten gestalten |
| **Alt+C** | Chat |
| **Alt+E** | Explorer für **Meine Bilder** |
| **Alt+P** | private Ordner, LoRAs, Modelle und Presets aus- und einblenden |
| **Strg+Enter** | Bild erstellen (im Formular) |
| **Alt+R** | Zurücksetzen, leert das ganze Formular (fragt vorher, wenn etwas darin steht) |
| **←**, **→** | im geöffneten Bild: neueres, älteres |
| **Entf** | geöffnetes Bild oder angehakte Bilder in den Papierkorb von **Meine Bilder**, ohne Rückfrage |
| **Umschalt+Entf** | dieselben Bilder löschen (Papierkorb von Windows) |
| **I** | geöffnetes Bild oder angehakte Bilder ins Archiv, auch im Explorer |
| **Strg+Z** | zuletzt Weggelegtes zurückholen |
| **O**, **S**, **J**, **T**, **K**, **L** | geöffnetes Bild oder angehakte Bilder: Ordner, Senden, JPG, Tools, Kopieren, Link erstellen |
| **F**, **E**, **B**, **A**, **W** | im geöffneten Bild: Favorit, Einstellungen ins Formular, ganzes Bild ändern, Bereich ändern, Bild erweitern |
| **V** | im geöffneten Bild: Video daraus machen |
| **P**, **G**, **H**, **C** | im geöffneten Bild: Person freistellen, Gesicht ausschneiden, Haltung übernehmen, Charakter anpassen |
| **2**, **4** | im geöffneten Bild: 2× oder 4× größer machen |
| **Strg+A**, **V**, **Esc** | bei angehakten Bildern: alle auswählen, zwei vergleichen, Auswahl aufheben |
| **F2**, **F6**, **F7** | im Explorer: Ordner umbenennen, Bilder in die andere Spalte verschieben, neuer Ordner |

Steht der Cursor in einem Textfeld, schreiben die Buchstaben ganz normal. Im Papierkorb von **Meine Bilder** löscht **Entf** nach einer Rückfrage. Welche Taste zu einem Knopf gehört, steht auch im Hinweis, wenn die Maus darauf zeigt.

Das Zahnrad oben rechts öffnet die Einstellungen: Ordner, Verschlüsselung und Passwort. **Modell beim Start** legt fest, womit mAIndory beim Öffnen, beim Neuladen der Seite und nach **Zurücksetzen** beginnt. Das Fragezeichen öffnet die Hilfe mit Version, Tastenkürzeln und Tipps. Dort zeigt **Systeminfo** Grafikkarte, Treiber, Prozessor und Arbeitsspeicher und wie viel Platz Bilder, Modelle, LoRAs und das Programm belegen. Daneben lässt sich zwischen heller und dunkler Ansicht wechseln. Ohne Auswahl gilt die Einstellung von Windows.

Unter dem Bild zeigt **Auslastung und Speicher** aufgeklappt Auslastung und Temperatur. Warnungen stehen auch zugeklappt daneben. Ist der RAM zu mehr als 90 % voll, wird sein Balken rot, über 95 % blinkt er. Die Temperatur der Grafikkarte wird über 80 °C rot und blinkt ab 85 °C. Der CPU-Wert kommt von dem Sensor, den Windows ohne Administratorrechte liefert. Er sitzt in der Nähe der CPU, im Kern ist es wärmer. Fehlt der Sensor, fehlt die Angabe. Ein Klick auf **RAM** oder **CPU** zeigt alle Programme mit ihrem Anteil, auch die von Windows. Ein Klick auf eine Spalte sortiert danach. Hinter einem Namen steht, aus wie vielen Prozessen das Programm besteht. Das Symbol rechts verschiebt den Speicher eines Programms in die Auslagerungsdatei: Das Programm läuft weiter, holt sich aber zurück, was es braucht. Das hilft, wenn du kurz viel RAM am Stück brauchst. Programme, die Windows schützt, haben kein Symbol. Die grauen Zeilen sind Speicher, der keinem Programm allein gehört. Mit dem Häkchen **RAM automatisch freimachen** geschieht das unter Windows von selbst: Ist der RAM beim Erstellen zu mehr als 90 % voll, kommen alle Programme ab 200 MB in die Auslagerungsdatei, höchstens alle 5 Minuten. mAIndory und das Programm, in dem du gerade arbeitest, bleiben im RAM. **Speicher freigeben** leert VRAM und RAM. Mit dem Häkchen **Speicher vor jedem neuen Auftrag freigeben** im Zahnrad geschieht das von selbst, bei mehreren Bildern nur einmal am Anfang. Das erste Bild dauert dann etwas länger, weil das Modell neu geladen wird.

Die fertigen Bilder liegen im Installationsordner unter `Bilder` oder im Ordner aus `mAIndory.ini`. In jeder PNG-Datei stehen Prompt, Modell und LoRAs. Das ist beim Weitergeben zu bedenken.

### Aus einem Bild eine eigene LoRA

Mit einer LoRA erscheint eine erfundene Figur in jedem neuen Bild wieder gleich. Ausgangspunkt sind ein Porträt und ein Bild mit dem ganzen Körper, für Krea 2 zusätzlich eines vom Oberkörper. Alle müssen in mAIndory aus Text entstanden sein. Freigestellt ist gut, aber nicht nötig. Tattoos vorher mit **Ganzes Bild ändern** entfernen, sie wandern sonst leicht an andere Stellen. Mit Fotos geht es nicht.

1. In **Meine Bilder** das Bild öffnen und auf **Trainingsbilder für LoRA machen** klicken. mAIndory prüft, wie groß das Gesicht ist.
2. Ist es klein, etwa bei einer ganzen Figur: **Zuerst ein Porträt machen** wählen und die 4 Varianten erstellen. Das beste Porträt in **Meine Bilder** öffnen und dort wieder auf **Trainingsbilder für LoRA machen** klicken. So werden Augen und Gesicht scharf, und die Haltung wechselt von Bild zu Bild.
3. Unter **Welche Art?** den Weg wählen:
   - **FLUX 3 Klein Best Practice**, zuerst mit **4 Bildern zur Probe**, dann mit **allen 26 Bildern** (für fotorealistische Figuren): Modell, LoRA für natürliche Haut und Werte stellt mAIndory selbst ein. Fehlt das Modell oder die LoRA, steht im Fenster, wo es sie gibt. Auszuwählen sind das **Bild mit dem ganzen Körper**, der **Körperbau** und ob die Figur ein Mann oder eine Frau ist. Am besten trägt sie auf dem Bild Badekleidung, ist barfuß und von Kopf bis Fuß zu sehen, denn verdeckte Körperteile muss das Modell raten. Gesichtsbilder entstehen nur aus dem Porträt. Alle anderen entstehen aus beiden Bildern gleichzeitig: Gesicht, Haare und Haut vom Porträt, der Körperbau vom Bild mit dem ganzen Körper. Für Oberkörperbilder vergrößert mAIndory den Oberkörper daraus. Mit einem anderen Modell als FLUX 3 entstehen sie weiter nur aus dem Bild mit dem ganzen Körper.
   - **Krea 2 Best Practice**, ebenfalls zuerst mit **4 Bildern zur Probe**, dann mit **allen 26 Bildern**: dieselben Bilder, aber mit Krea 2 Turbo und ohne weitere Downloads. Dafür braucht es 3 Bilder der Figur: das geöffnete Porträt, das **Bild mit dem ganzen Körper** und ein **Bild vom Oberkörper**. Jedes neue Bild entsteht aus genau einem davon, denn mit zwei Bildern derselben Person erscheint die Figur bei Krea 2 leicht doppelt. Auf dem Bild vom Oberkörper sollte die Figur ab der Hüfte zu sehen sein, mit großem, scharfem Gesicht. Alle drei müssen in mAIndory aus Text entstanden sein. Die neuen Bilder haben 2 Megapixel und brauchen länger.

   Auf dem **Bild mit dem ganzen Körper** sollte die Figur Platz über dem Kopf haben und in weichem Licht stehen. Was auf keinem Bild zu sehen ist, lernt die LoRA nicht. Dann auf **Trainingsbilder eintragen** klicken. Zeilen lassen sich danach noch ändern. **Jede Szene mit eigenem Startwert** ist dabei angehakt, damit sich die Haltungen stärker unterscheiden. Zum Schluss auf **4 Bilder erstellen** oder **26 Bilder erstellen** klicken.
4. Ist ein Bild misslungen, es unten anklicken und **Durch neues ersetzen** wählen. Das alte kommt in den Papierkorb von **Meine Bilder** und lässt sich dort zurückholen. Dann unter den Bildern auf **Prüfen und als Trainingsbilder speichern** klicken. Mit ✕ alle Bilder weglassen, auf denen die Figur anders aussieht, oder sie dort durch neue ersetzen. mAIndory prüft jedes Bild und umrandet es rot, wenn der Kopf fehlt oder am Rand klebt. Diese Bilder nicht verwenden, sonst schneidet die fertige LoRA leicht Köpfe ab. **Wenig Platz über dem Kopf** ist nur ein Hinweis. Auch die Beschreibungen kurz mit den Bildern vergleichen: Steht dort etwas anderes, als zu sehen ist, lernt die LoRA es falsch. Das geht auch Tage später: In **Meine Bilder** beim Filter **Trainingsbilder** den Lauf auswählen und auf **Diesen Trainingslauf laden** klicken. Dann ist oben alles wieder wie direkt nach dem Erstellen: Vorlage, Szenen, Modell und alle Bilder. Für ein Gesicht [empfiehlt fal.ai](https://fal.ai/learn/tools/how-to-use-krea-2-open-source) 6 bis 20 Bilder. Soll auch der Körper stimmen, gehören Oberkörper und ganze Figur dazu. Wichtiger als die Menge ist, dass die Figur auf allen Bildern gleich aussieht. Wer mehr Auswahl will, stellt vor dem Erstellen 2 Varianten ein und behält von jeder Szene die bessere.
5. Name und Rufname eintragen, zum Beispiel „kinolook7 man“, und speichern. Der Ordner und die ZIP-Datei liegen unter `Training` im Bilderordner.
6. Die ZIP-Datei bei einem Trainingsdienst trainieren lassen, zum Beispiel bei [fal.ai](#lora-bei-falai-trainieren-krea-2). **Die Bilder verlassen dabei den eigenen Rechner.**

### LoRA bei fal.ai trainieren (Krea 2)

Kostenpflichtig: 1000 Schritte kosten etwa 3 $ (Stand Dezember 2026). Die LoRA funktioniert danach mit Krea 2, nicht mit anderen Modellen.

1. Den [Krea 2 Trainer von fal.ai](https://fal.ai/models/fal-ai/krea-2-trainer) öffnen, anmelden und Guthaben aufladen.
2. Die Felder ausfüllen. Einige stehen eventuell unter **Additional Settings**:

   | Feld | Eintragen |
   |---|---|
   | Images Data URL | die ZIP-Datei aus dem Ordner `Training` im Bilderordner hochladen |
   | Trigger Phrase | derselbe Rufname wie beim Speichern der Trainingsbilder, zum Beispiel `kinolook7 man` |
   | Auto Captioning | **Off**, die Beschreibungen sind schon in der ZIP-Datei |
   | Steps | **1000**. Mit 1500 wurde eine LoRA im Test fast doppelt so stark und beachtete den Prompt kaum noch. Die voreingestellten 100 sind nur ein Probelauf |
   | Learning Rate | so lassen |
   | Resolution | **1024**, für ein feineres Gesicht |

3. Das Training starten und warten, bis **Completed** erscheint. Dann auf **Show files** klicken und die Datei mit der Endung `.safetensors` herunterladen. Die `.json` wird nicht gebraucht.
4. **Umwandeln:** Im Installationsordner von mAIndory die heruntergeladene Datei auf **LoRA umwandeln.cmd** ziehen und einen Namen eingeben. Die passende Kopie landet immer in `ComfyUI\models\loras`, auch wenn ein zweiter Ordner für Modelle eingestellt ist. Das Original bleibt unverändert. Ohne diesen Schritt steht die LoRA zwar in der Liste, wirkt aber nicht, weil fal.ai die Teile in der Datei anders benennt als ComfyUI. Danach zeigt das Programm, wie stark die Textteile der LoRA sind, und bietet eine zweite Kopie ohne sie an. Erst einmal mit Enter ablehnen.
5. In mAIndory auf **Zurücksetzen** klicken. Beim Stift neben der LoRA einen kurzen Namen und den Rufnamen aus dem Training eintragen. Im Prompt genügt dann der Name.
6. Zum Ausprobieren **Krea 2** wählen, die LoRA mit Stärke 1 ankreuzen und ohne Vorlage ein Bild erstellen. Beachten die Bilder den Prompt nicht und sehen immer aus wie die Trainingsbilder, ist die LoRA zu lange trainiert. Mit **LoRA-Stärken vergleichen** und zum Beispiel `0,2 0,3 0,4 0,6 0,8` zeigt sich, bis zu welcher Stärke der Prompt noch beachtet wird.
7. Hilft auch das nicht: Die LoRA aus dem Ordner `loras` noch einmal auf **LoRA umwandeln.cmd** ziehen und die Frage nach der Kopie ohne Textteile mit `j` beantworten. Die Kopie heißt wie die LoRA mit dem Zusatz `-ohne-Text`, das Original bleibt. Textteile verarbeiten den Prompt. Sind sie zu stark trainiert, übertönen sie ihn. Bei einer LoRA im Test wurde der Prompt danach wieder beachtet, eine Garantie ist es nicht. Leidet die Ähnlichkeit, das Original mit geringerer Stärke nehmen.

Andere Krea-2-LoRAs gehören ohne Umwandeln in den Ordner `loras`. Auch ihre Textteile lassen sich so anzeigen und in einer Kopie weglassen, wenn die Datei die Namen von ComfyUI benutzt. Meldet das Protokoll „lora key not loaded“, passt die Datei nicht zum Modell.

### Länder, Merkmale und Szenen selbst bearbeiten (optional)

Was in **Charaktere** und **Szenenkatalog** zur Auswahl steht, lässt sich im **Listen-Editor** ändern. Das Original bleibt dabei immer unverändert.

1. Im Fenster **Charaktere** oder **Szenenkatalog** auf **Eigene Liste** klicken, dann auf **Editor öffnen**.
2. Links den **Bereich** wählen, zum Beispiel **Kleidung**, und auf **Neuer Eintrag** klicken. Oder einen vorhandenen Eintrag anklicken und ändern. **Als Vorlage kopieren** übernimmt seine Angaben für einen neuen.
3. Die Felder ausfüllen und **Speichern**. Beschreibungen auf Englisch, die Namen dürfen deutsch sein.
4. Zurück in mAIndory auf **Änderungen übernehmen** klicken.

**Bademode:** Bereich **Kleidung → Neuer Eintrag → Bademode oder Unterwäsche, barfuß**. Die Felder sind schon mit einem Beispiel ausgefüllt, nur Farbe und Schnitt anpassen. Darunter steht, was in den Prompt kommt.

Ganz neue Merkmale, also zusätzliche Auswahlfelder, gehen damit nicht. Dafür eignen sich die **Besonderheiten zum Ankreuzen**. Namen aus dem Original bleiben fest, weil gespeicherte Charaktere danach suchen.

mAIndory merkt sich die eigene Liste, auch nach einem Neustart und nach dem Aktualisieren. Sie ersetzt das Original ganz: Neue Einträge einer späteren Version stehen nur im Original. **Zurück zum Original** verwirft die eigene Liste.

**Mit Dateien:** **Meine Liste speichern** legt die Liste als Datei ab, zum Beispiel als Backup oder zum Weitergeben. **Eigene Liste laden** liest sie wieder ein. Fehlt in einer Datei etwas, hilft **Datei öffnen** im Editor: Er sagt, welcher Eintrag unvollständig ist, und dort lässt er sich ergänzen.

### Bilder verschlüsseln (optional)

Ausgeschaltet, bis man es einschaltet. Verschlüsselte Bilder kann nur mAIndory öffnen, mit demselben Windows-Konto am selben PC. Zusätzliche Programme sind nicht nötig, verschlüsselt wird mit Windows (AES-256).

1. **Zahnrad → Einschalten**. mAIndory zeigt den **Wiederherstellungsschlüssel**.
2. Den Schlüssel außerhalb des PCs aufbewahren, zum Beispiel im Passwort-Safe, und zur Bestätigung die letzten 4 Zeichen eingeben. Ab jetzt werden neue Bilder verschlüsselt.
3. Mit **Vorhandene Bilder verschlüsseln** kommen die alten dazu. **Alle Bilder entschlüsseln** macht alles rückgängig. Beides lässt sich abbrechen und später fortsetzen.

**Backup und neuer PC:** Die Bilder im Backup bleiben verschlüsselt. Auf einem anderen PC oder nach einer neuen Windows-Installation fragt mAIndory nach dem Wiederherstellungsschlüssel. **Ohne ihn sind die Bilder verloren.** Ältere Backups enthalten die Bilder noch offen, also nach dem Verschlüsseln ein neues machen.

Das bleibt offen lesbar:

- Bilder, die mAIndory verlassen: Downloads, **Kopieren nach …**, **Alle exportieren …**, **Als JPG speichern**, geteilte Kopien und Trainingsbilder
- Presets mit ihrem Prompt und ihren Kategorien, Szenenlisten, eigene Szenen, gespeicherte Charaktere, geänderte Beschreibungen von Trainingsbildern, Favoriten, Ordnernamen und Dateinamen
- möglicherweise Reste früherer Dateien, etwa in der Miniaturansicht von Windows, im Zwischenspeicher des Browsers oder auf der SSD

Wer am angemeldeten PC sitzt, kann mAIndory öffnen und alles sehen. Dagegen hilft das Passwort.

**Passwort beim Start:** Lässt sich im Zahnrad getrennt davon festlegen. mAIndory fragt nach jedem Start danach und bleibt dann offen, bis das Programm beendet wird. Bei vergessenem Passwort öffnet der Wiederherstellungsschlüssel mAIndory und entfernt es. Ohne Verschlüsselung schützt das Passwort nur die Seite, die Bilddateien im Ordner kann weiterhin jeder öffnen.

Schlüssel und Passwort stehen geschützt in `mAIndory-tresor.json` im Installationsordner. Die Datei nicht löschen, auf einem anderen PC ist sie wertlos.

### Bilder per Link teilen (optional)

Wer einen eigenen [SkySend](https://github.com/Skyfay/SkySend)-Server hat, kann Bilder aus **Meine Bilder** verschlüsselt per Link teilen. Ohne Adresse in den Einstellungen ist die Funktion aus und nicht zu sehen.

1. Das Programm SkySend installieren, in PowerShell: `irm https://skysend.app/install.ps1 | iex`
2. Im Zahnrad die Adresse eintragen, zum Beispiel `https://share.example.com`, speichern und mAIndory neu starten.
3. In **Meine Bilder** ein Bild öffnen oder mehrere ankreuzen und auf **Link erstellen** klicken.

- Verlangt der Server eine Anmeldung, öffnet sich dafür der Browser. SkySend merkt sie sich, bis sie abläuft.
- mAIndory schlägt ein Passwort vor. Link und Passwort am besten auf getrennten Wegen verschicken.
- Prompt, Modell und LoRAs werden vorher aus den Kopien entfernt, außer der Haken dafür ist gesetzt.
- Während des Hochladens können andere Programme desselben Windows-Benutzers das Passwort lesen, weil SkySend es als Startparameter bekommt.

### Helfer zum Starten und Beenden (optional)

Der Helfer ist ein kleines Programm neben mAIndory, nur für Windows. Damit lässt sich mAIndory starten und beenden, auch wenn es hängt oder abgestürzt ist.

1. Im Installationsordner die Verknüpfung **mAIndory Helfer** doppelt anklicken. Neben der Uhr erscheint das Symbol von mAIndory, vielleicht erst nach einem Klick auf den kleinen Pfeil dort.
2. Mit der rechten Maustaste auf das Symbol klicken. Ein Haken bei **Helfer mit Windows starten** startet ihn ab dann bei jeder Anmeldung.

- **mAIndory öffnen** macht dasselbe wie das Desktop-Symbol, ein Doppelklick auf das Symbol auch. **Ohne Fenster starten** startet nur das Programm. **Protokoll anzeigen** zeigt oder versteckt die Meldungen des Programms.
- **mAIndory beenden** beendet das Programm sofort. Ein Bild, das gerade entsteht, geht verloren.
- Dieselben Knöpfe gibt es im Browser unter `http://127.0.0.1:8189`. Auch diese Seite ist nur auf dem eigenen Rechner erreichbar.
- Dort steht auch, wie es dem Rechner geht: Auslastung, Speicher, freier Platz, Strom und Akku, wann er einschläft und wann er zuletzt neu gestartet wurde. Nach „Schnellstart“ von Windows zählt Herunterfahren nicht als Neustart.
- **Am Netz nicht mehr einschlafen** hält den Rechner erreichbar, solange er am Strom hängt. Ein zweiter Druck stellt die vorherige Zeit wieder ein. Zuklappen und der Energiesparmodus im Startmenü wirken weiterhin.
- Stürzt der Helfer ab, startet er nach 10 Sekunden von selbst neu. Wann und warum er beendet wurde, steht in `helfer\helfer.log` im Installationsordner.
- Die Seite lässt sich im Menü des Browsers als App installieren.
- Der Helfer hat kein eigenes Passwort. Wer die Seite über einen eigenen Server von außen erreichbar macht, muss dort eine Anmeldung davorsetzen.

### Fotos echter Personen

Bei hochgeladenen Fotos sind LoRAs, Rebalance und umgebaute Modelle gesperrt, weil die Person echt sein könnte. **Bereich ändern**, **Bild erweitern**, **Video daraus machen** und **Als Trainingsbilder** gehen nur bei Bildern, die nachweislich ganz aus Text entstanden sind. Werden solche Bilder in mAIndory bearbeitet, bleiben sie frei (ab Version 0.6.12.0). Bearbeite Fotos anderer Menschen nur mit deren Einverständnis.

## Aktualisieren und entfernen

- **Nach neuer Version suchen:** Der Knopf in der Hilfe (Fragezeichen oben rechts) fragt bei GitHub nach neuen Versionen von mAIndory und ComfyUI. Beim Öffnen der Seite geschieht das auch von selbst. Übertragen wird dabei nichts über dich oder deine Bilder. Gibt es ein neues mAIndory, steht oben **Neue Version**.
- **Aktualisieren:** Unter Windows auf **Neue Version** klicken, dann auf **Jetzt installieren**. mAIndory lädt die neue Version, installiert sie und startet neu. ComfyUI und die Modelle bleiben dabei, wie sie sind. Von Hand geht es auch: neue Version herunterladen, mAIndory schließen, `Install.cmd` starten und denselben Ordner angeben. Bilder, Modelle, Listen, Favoriten, `mAIndory.ini`, der Schlüssel und eigene Listen bleiben erhalten.
- **Vorhandenes ComfyUI:** Wird der Ordner einer portablen ComfyUI-Installation angegeben (mit `ComfyUI` und `python_embeded` darin), benutzt der Installer sie weiter. Getestet ist ComfyUI 0.50.0.
- **Entfernen:** Verschlüsselte Bilder zuerst im Zahnrad entschlüsseln. Den Haken bei **Helfer mit Windows starten** wegnehmen und den Helfer beenden, falls du ihn benutzt. Eigene Bilder aus `Bilder` sichern, dann den Installationsordner und das Desktop-Symbol löschen, dazu einen eigenen Modell- oder Bilderordner, falls eingestellt. Mehr legt der Installer nicht an.

## Hilfe

| Problem | Lösung |
|---|---|
| „ComfyUI could not be unpacked“ | `winget install 7zip.7zip`, dann `Install.cmd` noch einmal starten |
| Fehlermeldung zu CUDA, HIP oder zum Treiber | Treiber der Grafikkarte aktualisieren |
| „is not the one for AMD cards“ | Neuen oder leeren Ordner angeben, dann lädt der Installer das passende ComfyUI |
| „Speicher voll“ oder sehr langsam | Bildgröße „Normal“ oder „Klein“ wählen, andere Programme schließen, unter dem Bild bei **Auslastung und Speicher** auf **Speicher freigeben** klicken |
| mAIndory stürzt ab und startet neu | Der Grund steht in `absturz.txt` im Installationsordner: Fehlermeldung, Schritt, Speicher und Grafikkarte. Prompts schreibt mAIndory nicht hinein |
| „The models folder from mAIndory.ini is missing“ | Laufwerk anschließen oder den Pfad in `mAIndory.ini` korrigieren |
| „Für deine verschlüsselten Bilder fehlt der Schlüssel“ | **Schlüssel eingeben** anklicken und den Wiederherstellungsschlüssel eintippen |
| Seite sieht nach einer Aktualisierung alt aus | Strg+Umschalt+R drücken |

mAIndory ist nur auf dem eigenen Rechner erreichbar (`127.0.0.1`, Port 8188), nicht im Netzwerk.

## Bausteine und Lizenzen

Das Repo enthält nur die Seite und die Skripte. Dafür gilt die [MIT-Lizenz](LICENSE). Alles andere lädt der Installer direkt von den Anbietern, und es gelten deren Lizenzen:

| Baustein | Lizenz |
|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 |
| [Krea 2 Turbo](https://huggingface.co/Comfy-Org/Krea-2) | Krea 2 Community License |
| [Krea 2 Identity Edit und General Edit](https://huggingface.co/conradlocke/krea2-identity-edit) | eigene Lizenz, nur privat kostenlos |
| [comfyui-krea2edit](https://github.com/lbouaraba/comfyui-krea2edit) | Apache-2.0 |
| [Krea2 Two Character Composer](https://github.com/cyberdeliaAI/comfyui-krea2-two-character-composer) (zwei Figuren), enthält Teile von [ComfyUI-Krea2-Regional](https://github.com/januspluto/ComfyUI-Krea2-Regional) | MIT |
| [krea2-anypaint](https://github.com/alexw5702-afk/krea2-anypaint) (Bild erweitern, Bereich gründlich ändern) | MIT |
| [Krea 2 AnyPaint](https://huggingface.co/yijunwang2/krea2-anypaint) (Datei dazu) | Krea 2 Community License |
| [RBG Smart Seed Variance](https://github.com/RamonGuthrie/ComfyUI-RBG-SmartSeedVariance) (mehr Abwechslung) | GPL-3.0 |
| [Krea 2 Efficient Edit](https://github.com/BenDLH/comfyui-krea2-efficient-edit) (nur den geänderten Teil neu berechnen) | Apache-2.0 |
| [Z-Image-Turbo](https://huggingface.co/Comfy-Org/z_image_turbo) | Apache-2.0 |
| [Chroma1-HD](https://huggingface.co/Comfy-Org/Chroma1-HD) | Apache-2.0 |
| [T5-XXL](https://huggingface.co/comfyanonymous/flux_text_encoders) (Textmodell für Chroma) | Apache-2.0 |
| [SDXL 1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) | OpenRAIL++ |
| [Gemma 4](https://huggingface.co/Comfy-Org/gemma-4) (Chat und Bilder beschreiben) | Apache-2.0 |
| [Wan 2.2 TI2V 5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) (Videos aus Bildern oder Text) | Apache-2.0 |
| [Real-ESRGAN](https://huggingface.co/Comfy-Org/Real-ESRGAN_repackaged) | BSD-3-Clause |
| [taehv](https://github.com/madebyollin/taehv) (Live-Vorschau) | MIT |
| [SeedVR2](https://huggingface.co/Comfy-Org/SeedVR2) (Fotos schärfen) | Apache-2.0 |
| [SAM 3.1](https://huggingface.co/Comfy-Org/sam3.1) (Stelle suchen) | SAM License |
| [SDPose](https://huggingface.co/Comfy-Org/SDPose) (Körperhaltung lesen) | MIT |
| [Krea-2-pose-controlnet](https://huggingface.co/thedeoxen/Krea-2-pose-controlnet) (Körperhaltung umsetzen) | Apache-2.0 |
| [BiRefNet](https://huggingface.co/Comfy-Org/BiRefNet) (Person freistellen) | MIT |
| [AI Image Detector](https://huggingface.co/haywoodsloan/ai-image-detector-deploy) (KI-Bilder erkennen) | Apache-2.0 |
| [TruFor](https://github.com/grip-unina/TruFor) (geänderte Stellen zeigen, nicht enthalten) | nur nicht kommerziell |
