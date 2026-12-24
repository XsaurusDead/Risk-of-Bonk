# Statuen der Boss-Arenen in High Poly

![Vorher und neu](Bilder.jpg)

## Das ist neu

- **Eisritter (Ebene 2, zwei Stück):** Plattenrüstung mit Goldkanten, Fellkragen, Eiskrone, Medaillon mit Schneeflocke, Umhang und ein Runenschwert. Vorher waren es wenige grobe Klötze.
- **Zwergenkönig (Ebene 3, sechs Stück):** Gesicht mit Nase, Lidern und Brauen, geflochtener Bart mit Messinghülsen, gestufte Schulterplatten, Schuppenrock, Umhang und Kriegshammer mit Runen.
- **Gesicht des Schmelzofens (Ebene 3, vier Stück):** ein richtiger Kopf mit grimmigem Blick, glühenden Augen, Schnurrbart, Zöpfen, Hörnern und Krone. Um den Feuermund glühen Risse im Stein. Glutfläche, Mundrahmen, Gussstrahl und Trog sind unverändert.
- **Drachenwächter (Ebene 5, vier Stück):** Schuppenhaut, goldener Bauchpanzer, Flughäute mit glühenden Adern, Rückenkamm, offener Rachen mit Zähnen. Der Schwanz schlingt sich oberhalb der Runen um den Sockel.
- **Farbwechsel im Bosskampf:** Runen und Kristalle der neuen Statuen wechseln mit der Arena die Farbe.

Alle Formen und Bilder sind selbst gerechnet, ohne fremde Vorlagen.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `a21cc7e`). Er ändert `v2/js/arenen.js`, `v2/js/vorrat.js`, `tools/arena/packe.sh`, `tools/arena/vorrat.py` und `docs/ASSETS.md`.
2. Den Inhalt von `v2/assets/arena/` kopieren: zwölf ersetzte Dateien (`a2`, `a3`, `a5` ohne die alten Statuen, sonst unverändert) und zwölf neue (`a2_figuren…`, `a3_figuren…`, `a5_figuren…`).
3. Die sieben neuen Werkzeuge aus `tools/arena/` kopieren: `statue.py`, `formenrechner.py`, `figuren2.py`, `figuren3.py`, `figuren5.py`, `figurraus.mjs`, `figuren.sh`.
4. `node tools/fassung.mjs`.

**Patch und Dateien gehören zusammen.** Werden nur die Dateien kopiert, bleiben die Sockel leer.

**Wird eine Arena neu gebacken:** nach `packe.sh`, `glutnach.py` und `karte.mjs` noch `bash tools/arena/figuren.sh <Nr>` ausführen (Arenen 2, 3 und 5). Sonst stehen die alten Statuen in den neuen. Dasselbe gilt, falls eine der Arenadateien seit `a21cc7e` geändert wurde: Dann deine Dateien behalten und dieses Skript darauf anwenden.

Die kleinen Arenen auf der Weltenkarte zeigen weiter die alten Statuen. In der Größe fällt das nicht auf.

## Gemessen und geprüft

| Dreiecke je Statue | vorher | neu, PC | neu, Quest |
|---|---|---|---|
| Eisritter | 2.266 | 18.090 | 10.149 |
| Zwergenkönig | 4.599 | 21.763 | 11.706 |
| Schmelzofen | 1.988 | 20.066 | 8.968 |
| Drachenwächter | 9.005 | 30.667 | 12.633 |

In der Ferne werden sie über drei Stufen leichter.

| Zwölf Blicke je Arena, Dreiecke im Bild | vorher | neu |
|---|---|---|
| Ebene 2, PC / Quest | bis 877k / 344k | bis 889k / 352k |
| Ebene 3, PC / Quest | bis 574k / 234k | bis 691k / 264k |
| Ebene 5, PC / Quest | bis 656k / 297k | bis 726k / 300k |

Dazu kommen ein bis drei Zeichenaufrufe je Blick. Zum Laden kommen je Ebene auf der Quest 0,7 bis 1,0 MB hinzu, am PC 1,6 bis 2,3 MB.

Alle drei Arenen wurden auf der PC- und der Quest-Fassung angesehen, in Ruhe und im Kampf-Farbton. Keine Fehler, keine fehlenden Dateien, das Schloss läuft ebenfalls. Auf einer echten Quest wurde nichts getestet.
