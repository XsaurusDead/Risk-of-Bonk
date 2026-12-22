# Reifkrone · Ebene 2 in High Poly

Ersatz für die Modelle im Frostschloss von Runenwächter 2 (`v2/`): Schloss und Türme, Frostwald, Eis und Kristalle, Gletscherspalte, Höhle, Lager, Ruine, Mine, Siegel, Beute, Tiere, Gegner und den Koloss Hrimgar. @ANZAHL@ Modelle, davon @ANIMIERT@ mit Bewegung, zusammen @MIO@ Mio. Dreiecke.

![Katalog](Katalog.jpg)

@BILDER@

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Reifkrone.html` öffnen.

## Inhalt

- `Modelle/`: einzelne GLB-Dateien in voller Auflösung, Tiere und Gegner in `Modelle/Kreaturen/`. Sie teilen sich `RK_Farbe.jpg` und `RK_Relief.jpg` im selben Ordner.
- `v2/assets/`: die fertigen Spieldateien. `reifkrone.glb` (PC) und `reifkrone_mobil.glb` (Quest) enthalten die festen Bausteine, die `_fern.bin` dazu die Dreieckslisten für die Entfernung. Kreaturen, Modelle mit eigenen Clips und der Schneeboden liegen in `reifkrone/`, die Angriffseffekte in `spells/`.
- `v2/js/`: die geänderten und neuen Skripte. `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: das Bauprogramm dieser Ebene. Der gemeinsame Baukasten liegt in `../werkstatt/`.
- `manifest.json`: Namen, Maße, Bewegungen, Dreiecke und Anzahl in der Ebene.

## Einbauen

Grundlage ist das Spiel mit eingebautem Morgenhain (`../1-morgenhain/`).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** `v2/js/hd.js` setzt die Bausteine nur in der Frostebene ein. Fehlt eine Paketdatei, zeigt das Spiel das bisherige Modell.
- **Entfernung:** Bäume, Mauern, Eis und Kleinteile wechseln in zwei Schritten auf schlankere Fassungen. Die Grenzen stehen in `GRENZEN2` in `reifkrone.js`.
- **Wasser:** Die offenen Wasserflächen (Löcher im See, Quellen, Brunnen) gehören zum gemeinsamen Wasserpaket, hier sind nur Becken, Ufer und Eis enthalten.

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel. Auf einer echten Quest ist das noch nicht getestet.

@SICHT@

## Alle Modelle

@LISTE@
