---
name: mAIndory
description: Ein ruhiger Leuchttisch für die eigenen Bilder
colors:
  accent: "#6d3bc7"
  accent-dark: "#b794f4"
  on: "#ffffff"
  on-dark: "#1d1030"
  page: "#f5f5f5"
  page-dark: "#141415"
  stage: "#e6e6e7"
  stage-dark: "#0c0c0d"
  field: "#ffffff"
  field-dark: "#232325"
  raised: "#e9e9ea"
  raised-dark: "#2b2b2e"
  text: "#171717"
  text-dark: "#ededed"
  second: "#525252"
  second-dark: "#a9a9ae"
  edge: "#88888d"
  edge-dark: "#74747a"
  tight: "#8a5a00"
  tight-dark: "#ffcf66"
  bad: "#b3261e"
  bad-dark: "#ff8a80"
typography:
  display:
    fontFamily: "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: "28px"
  headline:
    fontFamily: "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
    fontSize: "22px"
    fontWeight: 600
    lineHeight: "28px"
  title:
    fontFamily: "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: "24px"
  body:
    fontFamily: "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: "20px"
  label:
    fontFamily: "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: "20px"
  small:
    fontFamily: "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: "20px"
  tag:
    fontFamily: "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: "16px"
  mono:
    fontFamily: "'Cascadia Mono', Consolas, monospace"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: "16px"
rounded:
  sm: "4px"
  md: "8px"
  lg: "12px"
  xl: "16px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
components:
  button:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.text}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
    height: "40px"
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
    height: "40px"
  input:
    backgroundColor: "{colors.field}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "8px 12px"
    height: "40px"
  tag:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.second}"
    typography: "{typography.tag}"
    rounded: "{rounded.sm}"
    padding: "2px 8px"
  stage:
    backgroundColor: "{colors.stage}"
    rounded: "{rounded.lg}"
    padding: "16px"
  dialog:
    backgroundColor: "{colors.page}"
    textColor: "{colors.text}"
    rounded: "{rounded.xl}"
    padding: "24px"
---

# Design System: mAIndory

## Overview

**Creative North Star: "Der Leuchttisch"**

Auf einem Leuchttisch liegen Bilder auf neutralem Grund, damit man ihre Farben richtig sieht. So ist mAIndory gebaut: Die Seite ist grau, das Bild ist das Bunte. Links stehen die Einstellungen, rechts liegt das Bild immer im Blick.

Die Oberfläche hält sich zurück. Sie ist dicht genug zum Arbeiten, aber nie ein Schaltpult: Was fast alle brauchen, steht offen da, Genaues klappt auf. Hell und dunkel sind gleichwertig, ohne eigene Wahl entscheidet Windows.

Sie soll nicht aussehen wie eine bunte KI-Seite mit violetten Verläufen und Leuchten, nicht wie die Technik von ComfyUI mit Knoten und Kabeln, nicht wie eine Werbeseite mit riesigen Überschriften und nicht wie eine verspielte App mit Emojis und hüpfenden Animationen.

**Key Characteristics:**
- Neutrales Grau ohne Farbstich, ein einziges Violett
- Bild auf der Bühne, Einstellungen daneben
- Flächen statt Schatten, flach und ruhig
- Eine Schrift, wenige Größen
- Hell und dunkel aus denselben Namen

## Colors

Fast farblose Graustufen und ein Violett aus dem Logo. Jede Farbe steht als `light-dark(hell, dunkel)` in `:root`, der zweite Wert hat hier die Endung `-dark`.

### Primary
- **Logo-Violett** (`--accent`, #6d3bc7, dunkel #b794f4): Hauptknopf, Ausgewähltes, Fokusrahmen, aktueller Bereich in der Leiste und der Name mAIndory.
- **Schrift auf Violett** (`--on`, #ffffff, dunkel #1d1030): nur auf violetten Flächen.

### Neutral
- **Tisch** (`--page`, #f5f5f5, dunkel #141415): Hintergrund von Seite und Fenstern.
- **Bühne** (`--stage`, #e6e6e7, dunkel #0c0c0d): Fläche unter Bildern, etwas dunkler als der Tisch.
- **Feld** (`--field`, #ffffff, dunkel #232325): Eingabefelder und Auswahllisten.
- **Knopfgrau** (`--raised`, #e9e9ea, dunkel #2b2b2e): normale Knöpfe und Tags.
- **Schrift** (`--text`, #171717, dunkel #ededed) und **Nebenschrift** (`--second`, #525252, dunkel #a9a9ae): Nebenschrift ist für Hinweise, Symbole und Platzhalter.
- **Kante** (`--edge`, #88888d, dunkel #74747a): Rand von Eingabefeldern und Listen.
- **Haarlinie** (`--hair`, Schriftfarbe mit 12 % Deckkraft): Trennlinien und Fensterrand.

### Status
- **Warnung** (`--tight`, #8a5a00, dunkel #ffcf66): etwas wird knapp.
- **Fehler** (`--bad`, #b3261e, dunkel #ff8a80): Alarm, Aussortiertes, unbrauchbare Trainingsbilder.

### Named Rules
**Die Violett-Regel.** Violett heißt „hier geht es weiter“ oder „das ist gewählt“. Als Schmuck kommt es nie vor.

**Die Neutral-Regel.** Flächen rund um Bilder bleiben grau ohne Farbstich, sonst wirken die Bilder falsch.

**Die Ausnahmen-Regel.** Andere Farben gibt es nur mit fester Bedeutung: Pink am Namen, solange Privates ausgeblendet ist, Sandgelb und Blau bei den Ordnerknöpfen, eigene Ordnerfarben des Nutzers.

## Typography

**Body Font:** Segoe UI Variable Text (Ersatz: Segoe UI, sans-serif)
**Label/Mono Font:** Cascadia Mono (Ersatz: Consolas, monospace)

Die Schrift von Windows, damit die Seite wie ein Programm des PCs wirkt. Unterschiede entstehen durch Gewicht und Grau, kaum durch Größe.

### Hierarchy
- **Display** (600, 24px, 28px): nur der Name mAIndory.
- **Headline** (600, 22px, 28px): Bereiche der Seite und Fenstertitel.
- **Title** (600, 17px, 24px): Abschnitte in einem Bereich.
- **Body** (400, 14px, 20px): Text und Eingaben.
- **Label** (500, 14px, 20px): Feldnamen, Knöpfe, Aufklapper.
- **Small** (400, 13px, 20px): Hinweise, Fortschritt, Tabellen, meist in Nebenschrift.
- **Tag** (400, 12px, 16px): Tags an Modellen und LoRAs, Großbuchstaben nur angezeigt.
- **Mono** (400, 12px, 16px): Werte unter dem fertigen Bild.

### Named Rules
**Die Tabellenziffern-Regel.** Zahlen, die sich beim Zusehen ändern, stehen in gleich breiten Ziffern (`tabular-nums`), damit nichts wackelt.

## Layout

- Seite höchstens 1720px breit, Rand 32px, oben eine feste Leiste (52px, unter 640px zweizeilig mit 96px).
- Formular links (420px, verschiebbar ab 340px), Bild rechts, Abstand 40px. Das Bild bleibt beim Scrollen stehen, die Hauptknöpfe kleben unten.
- Abstände in Vierer-Schritten: meist 8px und 12px, dann 4px, 16px und 24px. Vor einem Feldnamen 20px, danach 8px. Zwischen Bereichen 48px mit Haarlinie.
- Bilderraster: Spalten ab 160px, Abstand 12px, Vorschaubilder 4:5.
- Unter 1000px steht alles untereinander, unter 640px rückt es enger zusammen.
- Mit dem Finger (`hover: none`) werden Bedienflächen größer: 40px, kleine Symbole 36px.

## Elevation & Depth

Flach. Tiefe entsteht durch vier Graustufen (Bühne, Tisch, Knopfgrau, Feld), nicht durch Schatten. Fenster haben eine Haarlinie und einen dunklen Hintergrund (#0009), keinen Schatten.

### Shadow Vocabulary
- **Aufgeklappte Liste** (`box-shadow: 0 8px 24px #0003`): was über dem Inhalt schwebt.
- **Rückgängig-Leiste** (`box-shadow: 0 4px 16px #0005`): die kurze Meldung unten.

### Named Rules
**Die Schwebe-Regel.** Schatten bekommt nur, was kurz über der Seite liegt und wieder verschwindet.

## Shapes

- **4px** für Kleines: Tags, Dateiknopf.
- **8px** für fast alles: Knöpfe, Felder, Listen, Vorschaubilder.
- **12px** für die Bühne unter dem großen Bild.
- **16px** für Fenster.

Symbole sind einfache Linien (16px, Strich 1.5, runde Enden) in der Schriftfarbe, ohne Fläche dahinter.

## Components

### Buttons
Ruhig und greifbar, ohne Rand.
- **Normal:** Knopfgrau, 40px hoch, Innenabstand 8px 16px, Ecken 8px, Gewicht 500.
- **Hauptknopf (`.primary`):** Violett mit `--on`, einer je Bereich oder Fenster.
- **Symbolknopf:** ohne Fläche, Nebenschrift, beim Darüberfahren Schrift. Immer mit `title` und Namen für Vorleseprogramme.
- **Zustände:** Darüberfahren mischt 8 % Schrift dazu (Hauptknopf 16 %), Drücken verkleinert auf 98 %, gesperrt 50 % Deckkraft, Fokus 2px Violett mit 2px Abstand. Übergang .15s mit `--ease`.

### Chips
- **Tags:** Knopfgrau, 12px, Ecken 4px, 2px 8px.
- **Umschalter (`.choices`):** Knopfgrau, gewählt Violett mit `--on` und `aria-pressed`.

### Cards / Containers
- **Bildkarte:** Bild ohne Rahmen, Ecken 8px, darunter Name (500) und Symbolknöpfe. Gewählt: Rahmen 3px Violett mit 2px Abstand.
- **Modellzeile:** kleines Bild links, gewählt 16 % Violett im Hintergrund.
- Karten haben keinen Rahmen und keinen Schatten und liegen nie ineinander.

### Inputs / Fields
- **Form:** Feldfarbe, Rand 1px Kante, Ecken 8px, 40px hoch, Name darüber.
- **Hilfe:** nur über das „i“ neben dem Namen (`explain()`) oder beim Darüberfahren.
- **Zähler (`.stepper`):** − und + links und rechts, Zahl mittig, auch zum Tippen.

### Navigation
- Leiste oben, immer sichtbar. Einträge ohne Fläche in Nebenschrift, der aktuelle Bereich in Schrift mit 2px violettem Strich darunter.

### Dialogs
- Tisch-Farbe, Haarlinie, Ecken 16px, Innenabstand 24px. Der Kopf (`.windowHead`) mit Titel und „Schließen“ bleibt beim Scrollen oben.

### Bühne (Signature)
- Fläche in Bühnengrau, Ecken 12px, Innenabstand 16px. Das Bild steht darin ganz und unbeschnitten, darunter die Werte in Mono und die Knöpfe.

## Do's and Don'ts

### Do:
- **Do** jede Farbe über die Namen aus `:root` benutzen, damit hell und dunkel stimmen.
- **Do** vorhandene Bausteine nehmen: `.primary`, `.choices`, `.stepper`, `.windowHead`, `explain()`.
- **Do** Rückmeldungen dort zeigen, wo geklickt wurde, in 13px und Nebenschrift.
- **Do** Rückgängig anbieten statt nachzufragen, wo es geht.
- **Do** Bewegung bei `prefers-reduced-motion` abschalten.

### Don't:
- **Don't** Hilfetexte unter Felder setzen.
- **Don't** violette Verläufe, Leuchten oder Glitzersymbole verwenden.
- **Don't** Knoten, Kabel oder Wände voller Werte zeigen. Genaues gehört hinter einen Aufklapper.
- **Don't** Überschriften über 24px, Werbesprüche oder große Leerflächen einbauen.
- **Don't** Emojis, Abzeichen oder hüpfende Animationen einsetzen.
- **Don't** Karten in Karten legen oder ruhenden Flächen Schatten geben.
