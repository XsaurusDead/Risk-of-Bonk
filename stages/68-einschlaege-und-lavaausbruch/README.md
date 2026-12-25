# Paket 68: Schwere Einschläge reißen den Boden auf, die Drachenarena bricht aus

![Je Zeile ein Ablauf von links nach rechts: Stufenwechsel des Drachen auf PC und Brille, danach der schwere Einschlag in den Ebenen 5, 1, 2, 3 und 4](Bilder.jpg)

## Das ist neu

**Schwerer Einschlag, alle Ebenen (`wucht.js`)**

Bisher war `thud` (geworfene Felsbrocken, Fangeisen, Aufprall und Schläge des Drachen) nur eine Handvoll heller Pünktchen und auf der Wiese praktisch unsichtbar. Jetzt gibt der Boden nach:
- **Boden:** Krater und Risse schmiegen sich ans Gelände. Ebene 1 reißt braune Erde auf, Ebene 2 drückt den Schnee ein, Ebene 3 sprengt den Fels, Ebene 4 wirft Sand auf. In Ebene 5 glühen die Risse und kühlen langsam ab. Auf den Steinböden der Boss-Arenen gibt es Risse im Pflaster.
- **Brocken** fliegen auf eigenen Bahnen, springen zweimal auf, bleiben liegen und versinken nach einigen Sekunden.
- **Krumen und Staub:** Erde, Schnee oder Sand spritzt hoch, eine Staubwelle rollt nach außen.
- Alles bekommt das Licht der Ebene, auch nachts.

**Gebrüll des Drachen (`wucht.js`)**
- Statt oranger Pünktchen laufen drei schnelle, zerrissene Druckwellen vom Maul nach außen. Steht der Drache am Boden, fegen sie den Staub weg.

**Stufenwechsel des Drachen, Ebene 5 (`ausbruch.js`)**

Bisher änderte sich dabei an der Halle nur die Helligkeit der Lava. Jetzt antwortet die ganze Arena:
- Vom Riesenschädel aus schießen nacheinander Lavafontänen rings um die Plattform hoch, mit Kruste, Spritzern, Rauch und Schein. Auf der Brille sind es 8, auf dem PC 12.
- Eine Glutwelle läuft durch alle Runen von Boden, Zähnen und Säulen, bei der zweiten Stufe zweimal.
- In den Augen des Schädels brennt Feuer, bis der Kampf vorbei ist.
- Bis zum Ende des Kampfs bricht alle paar Sekunden eine einzelne kleinere Fontäne aus.

Alle Fontänen stehen im Lavasee außerhalb der begehbaren Fläche. Auslöser, Schaden, Zeiten und Kollisionen sind unverändert.

## Einbauen (gegen main `cfd8184`)

1. `Einbau/code.diff` anwenden: `arenen.js` (Glutwelle im Runenstoff), `glutthron.js` (Ausbruch bei `l3phase`), `level1.js` (eine Zeile: `wuchtAnmelden(registerFx)`, gilt für alle Ebenen).
2. `Einbau/v2/js/` kopieren: `ausbruch.js` und `wucht.js` sind neu und müssen in den Vorrat.
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Keine Modelle, keine Texturen. `view.js` ist nicht geändert: `registerFx` übernimmt `thud` und `roar`, die alten Zweige dort bleiben als Rückfall stehen.

## Technik

Die Grafikkarte rechnet alle Bahnen aus Beginn und Ort, je Bild fällt keine Rechenarbeit an. Vier Einschläge können gleichzeitig laufen, danach wird der älteste ersetzt. Angelegt wird alles beim ersten Einschlag einer Ebene. Ein Einschlag kostet auf der Brille etwa 1.500 Dreiecke in 4 Zeichenaufrufen.

## Geprüft

- Einschlag: Brille in den Ebenen 1, 2 und 3, PC in allen fünf Ebenen. Ausbruch auf Brille und PC. Kein Fehler, keine fehlende Datei.
- Zurücksetzen und zweites Auslösen: Ausbruch auf der Brille, dazu Pfeilfallen (Ebene 1) und Druckplatten (Ebene 4) aus Paket 67 auf dem PC.
- Auf main `cfd8184` angewendet: Ergebnis gleich der geprüften Fassung.
- Nicht geprüft: VR-Turbo, echte Quest, ein ganzer Drachenkampf (die Ereignisse wurden einzeln ausgelöst).
