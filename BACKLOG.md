# Backlog

Ideen für mAIndory, die noch nicht umgesetzt sind.

## Rest auf Englisch

**Stand 31.12.2026:** Die Seite, die Helferseite, die Installer, das Startfenster und die README gibt es auf Englisch, der Rest ist nur deutsch.

**Zu tun:**
- [ ] `app/helfer/tray.ps1`: Menü am Symbol neben der Uhr.
- [ ] `app/mAIndory/convert.py` (**LoRA umwandeln**): Fragen und Meldungen, danach beide READMEs anpassen.

## AMD-Grafikkarten unterstützen

**Stand 25.12.2026:** ComfyUI läuft auch mit AMD unter Windows (ROCm). Der Installer bricht ohne NVIDIA-Karte ab.

**Zuerst prüfen:** Auf einem Rechner mit AMD-Karte (zum Beispiel RX 7900 XTX, 24 GB) nur `ComfyUI_windows_portable_amd.7z` testen, siehe [ComfyUI 0.50.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.50.0). Entsteht dort ein Bild, lohnt sich der Umbau.

**Zu tun:**
- [ ] `Install-mAIndory.ps1`: AMD-Karte und ihren Speicher erkennen. Bisher fragt der Installer nur `nvidia-smi`.
- [ ] `Install-mAIndory.ps1`: für AMD das AMD-Paket von ComfyUI laden, mit eigener Größe und Prüfsumme.
- [ ] FP8-Modelle statt nvfp4 laden. ComfyUI beschleunigt nvfp4 nur auf NVIDIA. Auf der Seite FP8 vorauswählen, wenn nvfp4 fehlt.
- [ ] `app/mAIndory/__init__.py`: Auslastung, Speicher und Temperatur der AMD-Karte anzeigen. Ohne diesen Punkt fehlt nur die Anzeige.
- [ ] Neustart nach vollem Grafikspeicher mit AMD prüfen.
- [ ] README: Voraussetzungen und Fehlerhilfe ergänzen.

**Offen:** Tempo und Stabilität sind unbekannt. Getestet werden kann nur auf einem Rechner mit AMD-Karte.

## Kurze Videos aus Bildern (Wan 2.2 5B)

**Stand 26.12.2026:** ComfyUI kann Wan 2.2 von Haus aus. Aus einem Bild und einem Text entsteht ein kurzes Video. Geplant ist die kleine Version Wan 2.2 5B (Text und Bild zu Video, 720p, 24 Bilder pro Sekunde, etwa 5 Sekunden). Die Modelldatei hat rund 10 GB (fp16), dazu kommen Textmodell und VAE. Laut ComfyUI-Anleitung passt sie mit Auslagern auf 8 GB Grafikspeicher. Die große Version 14B besteht aus zwei Dateien mit je 14,3 GB (FP8) und kommt nur infrage, wenn die Qualität von 5B nicht reicht.

**Getestet am 31.12.2026** (RTX 5070 Laptop mit 8 GB, 32 GB RAM, ComfyUI 0.50.0, 20 Schritte, ein Startbild, ein Seed):

| Größe | Länge | Forecast Cache | Zeit | Ergebnis |
| --- | --- | --- | --- | --- |
| 480×832 | 2 s | nein | 1:44 min (mit Laden) | Gesicht und Gang gut |
| 704×1280 | 5 s | nein | 11:43 min | Gesicht bleibt gleich, beim Winken Faust statt offener Hand |
| 704×1280 | 5 s | ja | 6:36 min | Gesicht bleibt gleich, beim Winken Arm und Hand doppelt |

Alle Läufe ohne Speicherfehler, bis 7,3 GB Grafikspeicher und 77 Grad. Ruhige Bewegungen gelingen, Gesten mit den Händen nicht. Der Einbau ist noch nicht entschieden.

**Zu tun:**
- [ ] Knopf „Video daraus machen“ im geöffneten Bild unter „Meine Bilder“, dazu Länge und Größe.
- [ ] Videos in „Meine Bilder“ anzeigen, löschen und senden. Bisher kennt die Liste nur Bilder.
- [ ] Festlegen, was bei hochgeladenen Fotos erlaubt ist. Die Sperre für echte Personen muss auch hier gelten.
- [ ] Installer: Modelle als eigene Auswahl anbieten.

## Mehrere Bilder ohne ständiges Nachladen

**Stand 26.12.2026:** Hat jedes Bild einen anderen Text (Trainingsbilder, Szenen), lädt ComfyUI vor jedem Bild erst das Textmodell (bei Krea 2 rund 5 GB) und dann wieder das Bildmodell (rund 8 GB) auf die Grafikkarte. Beide zusammen passen nicht in 8 GB. Bei Varianten mit gleichem Text entfällt das.

**Idee:** Vor dem ersten Bild einen Auftrag schicken, der alle Texte auf einmal liest (die Text-Bausteine aller Bilder, je mit `PreviewAny` als Ausgabe). Die Bilder danach nehmen die fertigen Ergebnisse aus dem Zwischenspeicher. In der Standardeinstellung wirft ComfyUI diese weg, sobald ein anderer Auftrag läuft: Der zweite Wert von `--cache-ram` ist so groß wie der ganze Arbeitsspeicher. In `start.ps1` müsste er kleiner sein, zum Beispiel `--cache-ram 3 6`.

**Zuerst prüfen:** 3 Bilder auf die alte und 3 auf die neue Art messen, mit verschiedenen Texten und Krea 2. Nur einbauen, wenn es deutlich schneller ist und der Arbeitsspeicher (32 GB) beim Wechsel zwischen Modellen reicht.

**Zu tun:**
- [ ] Messen, auch beim Bearbeiten eines Bildes (Trainingsbilder), dort liest das Textmodell das Bild mit.
- [ ] Seite: Texte vorab lesen lassen, wenn ein Auftrag mehrere verschiedene Texte hat. Abbrechen muss auch dabei gehen.
- [ ] Die gespeicherten Bilder müssen denselben Ablauf enthalten wie bisher, sonst erkennt die Sperre sie nicht mehr als „nur aus Text entstanden“.
- [ ] `start.ps1` anpassen, Installer und README prüfen.

## Linux

**Stand 28.12.2026:** Testfassung für Debian 12 und 13 (`install.py`, `app/start.py`). Geprüft unter Debian 13 ohne Grafikkarte: Installation, Start, Neustart, Einstellungen, Passwort, Papierkorb, Beenden.

**Offen:**

- [ ] Auf einem Rechner mit NVIDIA-Karte testen: Treiber ab 580, NVIDIA-Pakete von PyTorch, erstes Bild, Symbol im Startmenü, Fenster des Browsers.
- [ ] Unter Debian 12 (Python 3.11) testen. Dass alle Pakete dafür verfügbar sind, ist geprüft.
- [ ] Verschlüsselung: AES über eine Python-Bibliothek. Offen ist, womit der Schlüssel geschützt wird, zum Beispiel mit dem Schlüsselbund der Arbeitsumgebung oder nur mit einem Passwort.
