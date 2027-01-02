# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Privatleute ohne Technikwissen, die zu Hause am eigenen Windows-PC Bilder mit KI machen wollen, ohne ComfyUI zu verstehen. Sie schreiben auf, was zu sehen sein soll, und wollen ein gutes Bild, es danach ändern, aufheben und weitergeben.

Fortgeschrittene, die Sampler, LoRAs und eigene Modelle kennen, nutzen es mit. Für sie sind die genauen Werte da, sie stehen den anderen aber nicht im Weg.

## Product Purpose

mAIndory macht das Erstellen und Bearbeiten von Bildern auf dem eigenen Rechner so einfach, dass man keine Anleitung braucht. Es ist eine Oberfläche für ComfyUI, der Installer richtet alles ein. Gelungen ist es, wenn jemand ohne Vorwissen nach der Installation gleich das erste Bild bekommt und bei Fehlern versteht, was zu tun ist.

## Positioning

Alles läuft lokal und bleibt trotzdem einfach: kein Konto, keine Cloud, ein Installer, normale Sprache statt ComfyUI-Knoten, ab 8 GB Grafikspeicher.

## Operating Context

- Läuft im Browser auf demselben PC, nur unter `127.0.0.1:8188` erreichbar, nicht im Netzwerk.
- Windows 10 oder 11 mit NVIDIA-Karte, dazu eine Testfassung für Debian.
- Ein Bild oder Video braucht Zeit. Aufträge lassen sich einreihen, währenddessen geht die Arbeit auf der Seite weiter.
- Typischer Ablauf: Prompt schreiben, Bild erstellen, in „Meine Bilder“ ansehen, ändern oder in den Tools weiterbearbeiten, ordnen, weitergeben.
- Internet nur für die Installation und für ausdrücklich angeklickte Suchen (Quelle, Trigger Words, neue Version).

## Capabilities and Constraints

- Bereiche: Formular, Meine Bilder, Explorer, Tools, Szenenkatalog, Charaktere, Karten, Chat, kurze Videos.
- Bilder können privat, verschlüsselt und mit Passwort geschützt sein. Gelöschtes landet zuerst im Papierkorb.
- Die Seite ist eine einzige HTML-Datei ohne Framework und ohne Bauschritt, dazu eine Sprachdatei und ein Python-Teil für ComfyUI.
- Der eigene Code steht unter MIT, die Modelle haben eigene Lizenzen, manche nur für private Nutzung.
- Feste Wörter: Prompt, Modell, LoRA, Szene, Preset, Meine Bilder, Tools, Bereich ändern, Bild erweitern.
- Offen: AMD-Grafikkarten laufen, sind im ersten Test aber etwa viermal so langsam wie NVIDIA. Das Erstellen von Bildern unter Debian ist noch nicht mit einer echten Karte geprüft.

## Brand Commitments

- Name in dieser Schreibweise: mAIndory. Logo: `app/mAIndory/web/logo.webp`.
- Ton: kurze, klare Sätze in Alltagssprache, Anrede mit „du“.

## Evidence on Hand

- Funktionen und Voraussetzungen: `README.de.md`, `README.md`, Änderungen: `CHANGELOG.md`.
- Es gibt keine Nutzerzahlen, Kundenstimmen oder Presseberichte. Nichts davon erfinden.

## Product Principles

1. Einfach zuerst: Was fast alle brauchen, ist sofort da, Genaues ist aufklappbar.
2. Keine Hilfetexte unter Feldern. Erklärungen nur über das „i“ oder beim Darüberfahren mit der Maus.
3. Jeder sichtbare Text kommt immer auf Deutsch und Englisch.
4. Nichts verlässt den PC ohne ausdrücklichen Klick.
5. Fehlermeldungen sagen in Alltagssprache, was zu tun ist. Technische Einzelheiten stehen nur auf Abruf dabei.

## Accessibility & Inclusion

Kein Standard festgelegt. Tastatur, Vorleseprogramme und schmale Bildschirme werden heute unterstützt, sind aber keine zugesagte Regel.
