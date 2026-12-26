# Paket 83: Miniaturen der neuen Bauten auf der Weltenkarte

Die Karte zeigte noch die Welt von vorher: Keiner der neuen Bauten aus `stage1_neu` bis `stage5_neu` stand darauf. Jetzt sind sie als Miniaturen da: am PC alle, auf der Brille alle großen (kleine Dinge wie Laternen und Schlitten fallen dort weg). In Ebene 4 fehlten sogar **alle sieben Pyramiden**, auch die große.

![Links bisher, rechts neu (Brille)](Bilder.jpg)

## Einbauen

Passt auf main `f922cc8` (deinen Stand mit Paket 82). **Beide Schritte zusammen**, die Karten sind sonst auf der Brille überfüllt und es fallen wieder Bauten weg.

1. `Einbau/v2/assets/bauten/` kopieren: zehn Dateien `b1_karte.bin` bis `b5_karte.bin` und `…_mobil.bin`. Sie **ersetzen** vorhandene, es kommt keine neue Datei dazu.
2. `Einbau/code.diff` anwenden (nur `v2/js/karteninhalt.js`).

Die Dateien sind roh und zusammen 3,6 MB größer als bisher (5,2 auf 8,9 MB).

## Neu auf der Karte

- **Ebene 1:** Baumhäuser mit Riesenbaum, Wassermühle, Schmiede, Kapelle, Gewächshaus, Tempelruinen, Brücken.
- **Ebene 2:** Langschiff, Walgerippe, Wachtürme, Jagdhütte, Runensteinkreis, dazu wieder Tannen und Eisnadeln.
- **Ebene 3:** Förderturm, Hochofen, Gießerei, Drehkran, Zwergentor, große Kristalladern.
- **Ebene 4:** die sechs verschiedenen Pyramiden und die große im Norden.
- **Ebene 5:** Rückgrat und Rippenbögen über dem Weg, Höllenwände mit Lavafenstern, Titan, Schädelportal.

## Was der Code ändert

- **Auswahl bei voller Karte:** Bisher fielen die neuen Bauten auf der Brille als Erstes weg, weil nur alte Namen Vorrang hatten. Jetzt gehen zuerst Kleinkram und Massenware (Wandstücke, Felssäulen). Große Bauten, Arena, Pyramiden und alles Große, das es höchstens dreimal gibt, bleiben.
- **Große Pyramide:** Sie heißt seit dem Tempelumbau `AR4_Pyramide`, die Karte kannte nur `SG_Pyramide`.
- **Fehler behoben:** Zwei leere Stücke in Ebene 1 konnten die Sortierung durcheinanderbringen, dann fehlten beliebige Teile.

## Kosten

Dreiecke der offenen Karte, nur solange sie offen ist:

| Ebene | Brille bisher | Brille neu | PC bisher | PC neu |
|---|---|---|---|---|
| 1 | 135.600 | 135.600 | nicht gemessen | 537.000 |
| 2 | 107.600 | 132.300 | 526.400 | 681.100 |
| 3 | 83.900 | 102.500 | 419.600 | 492.500 |
| 4 | 86.100 | 104.500 | 489.700 | 608.000 |
| 5 | 88.600 | 102.500 | 494.800 | 535.100 |

Auf der Brille braucht keine Karte mehr als die der Ebene 1 schon bisher. Zeichenaufrufe unverändert.

## Geprüft

- Karte in allen fünf Ebenen auf Brille und PC geöffnet und angesehen, ohne Fehlermeldung.
- **Nicht geprüft:** eine echte Quest und andere Startwerte der Welt als 7.

`Quelle/` enthält das Werkzeug: `farbtafeln.mjs` zieht die Farbbilder aus den Bausätzen, `karteneu.mjs` rechnet daraus die Miniaturen (beide gehören nach `tools/arena/`).
