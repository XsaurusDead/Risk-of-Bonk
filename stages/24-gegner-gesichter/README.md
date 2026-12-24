# Neue Gesichter und mehr Form für alle Gegner und Tiere

![Vorher links, nachher rechts](Bilder.jpg)

## Das ist neu

- **Echte Gesichter statt Leuchtaugen:** Alle Gegner, Tiere, Minibosse und der Waldriese der fünf Ebenen haben jetzt Augäpfel mit Iris und Pupille, Lider, Brauen, Nase, Mund und Zähne. Der Schneegeist hat ein Elfengesicht mit Frostblumen, der Grabengeist einen Rauschebart, der Kobold Brauen und Hauer, die Grabfiguren tragen eine gravierte Totenmaske mit Horusauge, unter dem Helm des Glutritters glimmt verkohlte Haut.
- **Alle blicken geradeaus,** niemand schielt mehr.
- **Mehr Form:** rund 60 Prozent mehr Dreiecke am PC, 25 Prozent mehr auf der Quest. Kopf und Gesicht haben dabei ein eigenes Budget, darum bleiben Augen rund und Zähne ganz.
- **Schärfere Texturen:** alle Farb- und Reliefbilder neu gebacken.
- **Bewegungen, Namen, Knochen, Maße und Trefferflächen sind gleich geblieben.**

## Einbauen

Der Patch setzt auf `main` bei `8a2d1fe` auf und ändert nur `docs/ASSETS.md`. Kein Spielcode ist betroffen.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren. Alle Dateien ersetzen gleichnamige, es kommt keine neue dazu.
2. Im Spielordner `git apply Einbau/einbau.diff`.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` bleibt gleich.

**Wichtig:** Die Dateien `figuren_fern.bin` und `figuren_mobil_fern.bin` gehören zu genau diesen Modellen. Bitte immer zusammen mit den GLB-Dateien ersetzen, sonst fällt die Fernstufe weg.

## Gemessen und geprüft

- 45 Figuren in PC- und Quest-Fassung angesehen.
- In allen fünf Ebenen je eine Figur jeder Art in der Bossarena aufgestellt, kämpfen und sterben lassen, am PC und mit `?leicht=1`: keine Fehler, keine fehlenden Dateien.
- Alle Bewegungen mit den bisherigen verglichen: gleiche Namen, gleiche Längen.
- Größe der fünf Ebenenordner: PC 46,6 MB (vorher 42,4), Quest 19,0 MB (vorher 17,1).

Quelle: `stages/werkstatt/` (Baukasten, `mimik.py` für die Gesichter) und `stages/1-morgenhain` bis `5-glutthron`, jeweils `Quelle/k_*.py`. Bauen mit `python3 stages/werkstatt/wesenbau.py <Ebenenordner> [Namen]`.
