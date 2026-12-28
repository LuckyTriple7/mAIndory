# Backlog

Ideen für mAIndory, die noch nicht umgesetzt sind.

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

**Zuerst prüfen:** Ein einzelnes Testvideo mit 5B direkt in ComfyUI machen, auf 8 GB Grafikspeicher und 32 GB Arbeitsspeicher. Wie lange dauert es, reicht die Qualität, und bleibt das Gesicht aus dem Startbild gleich? Erst danach einbauen.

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

**Stand 28.12.2026:** Läuft nur unter Windows. ComfyUI selbst und die Weboberfläche gehen auch unter Linux, aber der Python-Teil bricht dort schon beim Laden ab.

**Zuerst prüfen:** Gibt es einen Linux-Rechner mit NVIDIA-Karte und mindestens 8 GB Speicher zum Testen? Ohne ihn lässt sich nur prüfen, ob die Seite startet.

**Zu tun:**

- [ ] `app/mAIndory/__init__.py`: CPU-Temperatur (`pdh`) und Papierkorb (`SHFileOperationW`) nur unter Windows benutzen. Unter Linux `/sys/class/thermal` und `gio trash`, den Pfad zu SkySend anpassen.
- [ ] `app/mAIndory/tresor.py`: Verschlüsselung und Schlüsselschutz kommen aus Windows (`bcrypt`, DPAPI). Erste Fassung ohne Verschlüsselung und Passwort, die Schalter dann ausblenden.
- [ ] `app/mAIndory/schutz.py`: Ordner im Zahnrad auch als Linux-Pfad annehmen.
- [ ] Installer, Start und Einstellungen als Shell-Skript. Statt des portablen Pakets ComfyUI mit eigener Python-Umgebung einrichten.
- [ ] `LoRA umwandeln.cmd` als Shell-Skript.
- [ ] README und Tests ergänzen.

**Offen:** Womit der Schlüssel später geschützt wird, zum Beispiel mit dem Schlüsselbund der Arbeitsumgebung oder nur mit einem Passwort.
