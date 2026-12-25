# Große Bauten in Abschnitten: weniger Dreiecke bei gleichem Bild

![Vorher und neu, Ebenen 4 und 5 auf der Brille](Bilder.jpg)

## Das Problem

Palast, Garten, Kathedrale und andere große Bauten lagen als ein einziges Stück in der Welt. Stand man an einer Ecke, blieb der ganze Bau in der feinsten Stufe. Auch die Teile hinter dem Rücken wurden mitgezeichnet.

## Die Lösung

Beim Weltbau werden solche Bauten jetzt in Abschnitte von etwa 4 m geteilt. Jeder Abschnitt hat seine eigene Fernstufe und fällt weg, wenn er nicht im Blick ist.

- Geteilt wird nur zwischen losen Stücken. Zusammenhängende Flächen bleiben ganz, darum entstehen keine Fugen.
- Es betrifft nur Bausteine ab 8 m Breite, ab 1.000 Dreiecken und mit eigener Fernliste.
- Die geteilten Stücke werden nach dem Weltbau wieder aus dem Arbeitsspeicher entfernt.

## Messung

Schwerster Blick je Ebene, 256 Blicke, Dreiecke:

| Ebene | Brille vorher | Brille neu | PC vorher | PC neu |
|---|---|---|---|---|
| 1 | 476k | 469k | – | – |
| 2 | 500k | 492k | 1.299k | 1.292k |
| 3 | 535k | 535k | – | – |
| 4 | 485k | 427k | 1.218k | 1.198k |
| 5 | 454k | 454k | 1.271k | 1.271k |

Die Messung schwankt um etwa 5k. Ein Strich heißt: am PC nicht gemessen. In Ebene 5 sinkt der schwerste Blick nicht, vom Vorsprung aus sind es auf der Brille aber 442k statt 451k.

Zeichenaufrufe bleiben gleich. Das Teilen kostete auf dem Prüfrechner je Ebene 0,04 bis 0,14 Sekunden beim Laden, einmal 0,4 Sekunden (Ebene 4 auf der Brille, am PC waren es dort 0,1). Auf der Brille dauert es vermutlich länger, gemessen ist das nicht.

## Geprüft

- Ebene 4: alle 13 geteilten Bauten geprüft. In der feinsten Stufe ist jedes Dreieck genau einmal da, in den Fernstufen stimmt die Anzahl.
- Ebenen 1, 2, 4 und 5 auf der Brille: je acht Blicke vorher und neu verglichen, kein Unterschied gefunden.
- Alle Ebenen auf der Brille sowie 2, 4 und 5 am PC laufen ohne Fehler und ohne fehlende Dateien.
- Nicht geprüft: Bildvergleich in Ebene 3 und am PC, echte Quest.

## Einbauen

`Einbau/einbau.diff` anwenden. Es passt auf main `70ac336` und ändert nur `v2/js/assets.js`. Die fertige Datei liegt daneben. Danach `node tools/fassung.mjs`. Neue Asset-Dateien gibt es nicht.
