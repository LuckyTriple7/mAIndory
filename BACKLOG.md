# Backlog

Ideen für mAIndory, die noch nicht umgesetzt sind.

## Rest auf Englisch

**Stand 31.12.2026:** Die Seite, die Helferseite, die Installer, das Startfenster und die README gibt es auf Englisch, der Rest ist nur deutsch.

**Zu tun:**
- [ ] `app/helfer/tray.ps1`: Menü am Symbol neben der Uhr.
- [ ] `app/mAIndory/convert.py` (**LoRA umwandeln**): Fragen und Meldungen, danach beide READMEs anpassen.

## AMD-Grafikkarten: Rückmeldung und Rest

**Stand 02.01.2027:** Der Installer erkennt AMD-Karten und lädt das AMD-Paket von ComfyUI 0.50.0 (Python 3.12, ROCm 7.2.1). Erster Test auf einer echten Karte mit 24 GB: Installer und mAIndory laufen, ein Bild dauert aber etwa viermal so lange wie auf einer RTX 5070 Laptop mit 8 GB.

**Zuerst:** Auf demselben Rechner Krea 2 INT8 statt nvfp4 messen, jeweils das zweite Bild mit gleicher Größe und gleichen Schritten. Ist INT8 deutlich schneller, soll der Installer es bei AMD als Standard nehmen.

**Zu tun, wenn es läuft:**
- [ ] `app/helfer/helfer.py`: Werte der AMD-Karte anzeigen, wie auf der Seite über `card()` in `app/mAIndory/prozesse.py`. Bisher fragt der Helfer nur `nvidia-smi`.
- [ ] `app/start.ps1`: `Turbo` bei AMD nicht beachten, es ist nur für CUDA.
- [ ] Neustart nach vollem Grafikspeicher mit AMD prüfen.

**Gut zu wissen:** Krea 2 als nvfp4 läuft auch auf AMD und spart Speicher, ist dort aber nicht schneller. INT8 beschleunigt ComfyUI ab der Reihe RX 7000. Das Auslagern während des Rechnens schaltet ComfyUI bei AMD erst ab ROCm 7.14 von selbst ein, bis dahin braucht es mehr Grafikspeicher.

## KI-Bild erkennen: Heatmap und Text

**Stand 31.12.2026:** Die Prozentzahl gibt es seit 0.103.0.0. Der Nutzer findet auch eine Karte der auffälligen Stellen und eine Begründung als Text interessant.

**Getestet am 31.12.2026:** Feld für Feld weichzeichnen und neu messen taugt mit dem eingebauten Modell nicht. In 6 echten Fotos mit eingesetztem KI-Stück lag das heißeste Feld nie im Stück, und nur 2 von 6 wurden überhaupt als KI erkannt.

**TruFor, getestet am 31.12.2026** (öffentliche Fotos, auf dem Prozessor). „Getroffen“ heißt: Der stärkste Punkt der Karte liegt in der geänderten Stelle.

| Bilder | Getroffen (JPG 95) | Wert über 50 % |
| --- | --- | --- |
| 8 Fotos mit eingesetztem FLUX-Quadrat, 800×600 | 7 von 8, bei 6 fast deckungsgleich | 8 von 8 |
| 10 Fotos, runder Bereich durch den VAE von Krea 2 oder FLUX.2 gerechnet, 800×608 | 9 von 10 (JPG 80: 8 von 10) | 4 von 10 |
| 20 echte Fotos, 800×600 | – | 0 von 20 |
| 16 echte Fotos, 1200×900 | – | 3 von 16 |

Die Karte taugt, der Wert für das ganze Bild nicht. Rund 10 bis 20 Sekunden pro Bild auf dem Prozessor, bei Handyfotos mit 12 Megapixeln entsprechend viel mehr.

Seit 0.104.0.0 als **Geänderte Stellen zeigen** eingebaut, auf 1,1 Megapixel verkleinert. In 4 Fotos mit 2400×1800 lag der stärkste Punkt damit 4-mal richtig.

**Zu tun:**
- [ ] Karte mit echten Bildern aus **Bereich ändern** prüfen, bisher sind die Änderungen nur nachgestellt.
- [ ] Text: Gemma 4 nach sichtbaren Auffälligkeiten fragen (Hände, Schrift, Schatten), als eigener Knopf und getrennt von der Prozentzahl, denn es kennt deren Grund nicht. Vorher mit echten Fotos prüfen, wie oft es Fehler erfindet. Braucht die Grafikkarte.
- [ ] Prozentzahl mit Bildern aus Krea 2 prüfen. Drei Handyfotos des Nutzers lagen bei 1 bis 2 %.

## Kurze Videos (Wan 2.2 5B)

**Stand 31.12.2026:** Aus Bildern seit 0.100.0.0 eingebaut, aus Text seit 0.101.0.0, siehe `CHANGELOG.md`.

**Getestet am 31.12.2026** (RTX 5070 Laptop mit 8 GB, 32 GB RAM, ComfyUI 0.50.0, 20 Schritte, ein Startbild, ein Seed):

| Größe | Länge | Forecast Cache | Zeit | Ergebnis |
| --- | --- | --- | --- | --- |
| 480×832 | 2 s | nein | 1:44 min (mit Laden) | Gesicht und Gang gut |
| 704×1280 | 5 s | nein | 11:43 min | Gesicht bleibt gleich, beim Winken Faust statt offener Hand |
| 704×1280 | 5 s | ja | 6:36 min | Gesicht bleibt gleich, beim Winken Arm und Hand doppelt |

Alle Läufe ohne Speicherfehler, bis 7,3 GB Grafikspeicher und 77 Grad. Ruhige Bewegungen gelingen, Gesten mit den Händen nicht.

**Offen:**
- [ ] Die 20 Bewegungen und die drei Kameras mit echten Videos prüfen. Nur „Geht auf die Kamera zu“ mit stehender Kamera ist mit einem ähnlichen Text getestet. Was nicht taugt, fliegt raus.
- [ ] Videos nur aus Text sind noch nicht mit echten Videos geprüft, auch die Zeiten nicht.
- [ ] Je ein Lauf mit und ohne Forecast Cache reicht nicht, um den doppelten Arm sicher dem Cache zuzuschreiben. Bei Bedarf mit weiteren Startwerten vergleichen.
- [ ] Videos per Link teilen und Kommentare an Videos gehen noch nicht.

## Mehrere Bilder ohne ständiges Nachladen

**Stand 31.12.2026:** Für Bilder aus Text seit 0.102.0.0 eingebaut. Alle Texte werden vorab in einem Auftrag gelesen, damit ComfyUI nicht vor jedem Bild zwischen Textmodell (rund 5 GB) und Bildmodell (rund 8 GB) wechselt. Der Zwischenspeicher hält das mit `--cache-ram 3 6`.

RTX 5070 Laptop mit 8 GB, 32 GB RAM, ComfyUI 0.50.0, Krea 2 nvfp4, 1024×1024, 8 Schritte, 3 verschiedene Texte, je ein Lauf:

| | Texte vorab | Bild 1 | Bild 2 | Bild 3 | zusammen |
| --- | --- | --- | --- | --- | --- |
| alle Texte vorab | 4,4 s | 24,9 s | 20,2 s | 20,2 s | 69,6 s |
| wie bisher | – | 26,6 s | 22,5 s | 21,9 s | 71,0 s |

Gespart werden rund 2 Sekunden pro Bild, etwa 9 %. Die Bilder sind auf beide Arten gleich, Pixel für Pixel.

**Offen:**
- [ ] Nicht gemessen ist das Bearbeiten eines Bildes (Trainingsbilder), dort liest das Textmodell das Bild mit. Bisher läuft es dort wie vorher.
- [ ] Wechsel zwischen zwei großen Modellen (zum Beispiel Krea 2 und FLUX) mit `--cache-ram 3 6` auf der Grafikkarte prüfen: Reichen die 32 GB Arbeitsspeicher weiter?

## Chat hilft beim Finden von Funktionen

**Stand 02.01.2027:** Idee, noch nichts gebaut oder getestet. Gemma weiß im Chat absichtlich nichts über mAIndory, weil es sonst andere Themen ablehnte (Kommentar bei `CHAT_RULES` in `index.html`). Deshalb ein eigener Hilfe-Modus, der normale Chat bleibt unverändert.

**Zuerst:** Mit Gemma 4 E4B rund 20 typische Fragen prüfen, zum Beispiel „Mein Foto ist unscharf, was kann ich tun?“. Nennt es zuverlässig die richtigen Einträge der Liste?

**Zu tun, wenn die Treffer stimmen:**
- [ ] `/hilfe` im Chat, nach dem Muster von `/prompt`. Nur dann bekommt Gemma die Liste der Schnellsuche (`GOALS`) mit.
- [ ] Antwort in ein bis zwei Sätzen, darunter Knöpfe zum Hinspringen. Knöpfe nur für Einträge, die es in der Liste gibt.
- [ ] **Gemma fragen** in der Schnellsuche, vor allem wenn sie nichts findet. Nur mit vorhandenem Gemma 4.
- [ ] Später, falls die Antworten zu knapp sind: passende Abschnitte der README mitgeben. Der Teil „Benutzen“ ist mit rund 47.000 Zeichen zu lang, um ihn jedes Mal ganz mitzugeben.

## Linux

**Stand 28.12.2026:** Testfassung für Debian 12 und 13 (`install.py`, `app/start.py`). Geprüft unter Debian 13 ohne Grafikkarte: Installation, Start, Neustart, Einstellungen, Passwort, Papierkorb, Beenden.

**Offen:**

- [ ] Auf einem Rechner mit NVIDIA-Karte testen: Treiber ab 580, NVIDIA-Pakete von PyTorch, erstes Bild, Symbol im Startmenü, Fenster des Browsers.
- [ ] Unter Debian 12 (Python 3.11) testen. Dass alle Pakete dafür verfügbar sind, ist geprüft.
- [ ] Verschlüsselung: AES über eine Python-Bibliothek. Offen ist, womit der Schlüssel geschützt wird, zum Beispiel mit dem Schlüsselbund der Arbeitsumgebung oder nur mit einem Passwort.
