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

Grundlage ist main `ed9d80c` mit den drei Paketen davor. Reihenfolge der Patches: Stage 5 (`../5-glutthron/`), Stage 4 (`../4-duenenglanz/`), Stage 3 (`../3-erzherz/`), dann dieses hier.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Die Dateilisten zum Vorladen neu erzeugen (`tools/vorladen.cjs`), weil Dateien dazugekommen sind und andere nicht mehr geladen werden.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** `v2/js/hd.js` setzt die Bausteine nur in der Frostebene ein. Fehlt eine Paketdatei, zeigt das Spiel das bisherige Modell.
- **Entfernung:** Bäume, Mauern, Eis und Kleinteile wechseln in zwei Schritten auf schlankere Fassungen. Die Grenzen stehen in `GRENZEN2` in `reifkrone.js`.
- **Alte Pakete:** `raureif` und `nordlicht` lädt das Spiel nur noch, wenn das neue Kit fehlt oder unvollständig ist.
- **Figuren:** `reifkrone/figuren_fern.bin` liefert schlankere Dreieckslisten, die das Spiel ab 26 m nimmt (Quest ab 18 m).
- **Laufen:** `gangart()` in `level2.js` erzeugt aus `Move` und `Idle` einen Clip `Lauf` mit längeren Schritten. Wolf, Ritter, Skorpion, Riese und Koloss nutzen ihn, wenn sie schnell sind.
- **Wasser:** Die offenen Wasserflächen (Löcher im See, Quellen, Brunnen) gehören zum gemeinsamen Wasserpaket, hier sind nur Becken, Ufer und Eis enthalten.

## Gegner und Bewegungen

Das Spiel spielt Angriffe ab Beginn des Ausholens mit Tempo 1,2 ab. „Treffer im Clip“ geteilt durch 1,2 ergibt also die Zeit im Spiel. Alle Zeiten in Sekunden.

| Gegner | Clip | Dauer | Treffer im Clip | Ausholen im Spiel |
| --- | --- | --- | --- | --- |
| Frostwolf | `Attack` (Sprungbiss) | 1,30 | 0,54 | 0,45 |
| | `Attack2` (Prankenhieb) | 1,20 | 0,54 bis 0,70 | 0,45 |
| Frostritter | `Attack` (Hieb) | 1,00 | 0,72 | 0,60 |
| | `Sweep` (Rundhieb) | 1,10 | 0,72 | 0,60 |
| Schneegeist | `Cast` (Aufladen), danach `Attack` (Sturzflug) | 1,30 und 1,50 | 0,60 | 0,50 |
| Frostlaterne | `Attack` (Funkenwurf) | 1,35 | 0,90 | 0,75 |
| Eisskorpion | `Attack` (Stachelschuss) | 1,25 | 0,72 | 0,60 |
| | `Pinch` (Sprung und Zwicken) | 1,35 | 0,54 Absprung, 1,14 Zwicken | 0,45 und 0,50 Flug |
| Frostriese | `Attack` (Keule) | 1,50 | 0,90 | 0,75 |
| | `Stomp` (Stampfen) | 1,40 | 1,20 | 1,00 |
| | `Throw` (Eisbrocken) | 1,50 | 1,14 | 0,95 |
| | `Roar` (Brüllen) | 2,00 | 1,08 | 0,90 |
| Koloss Hrimgar | `Attack` (Fausthieb) | 1,40 | 0,84 | 0,70 |
| | `Leap` (Sprung) | 2,00 | 0,96 Absprung, 1,92 Landung | 0,80 und 0,80 Flug |
| | `Volley` (Splitter) | 1,40 | 0,96 | 0,80 |
| | `Cast` (Eisspieße, Eissturm) | 1,80 | 1,08 bis 1,20 | 0,90 und 1,00 |
| | `Breath` (Frostatem) | 3,60 | ab 1,26 | 1,05 |
| | `Slam` (Bodenstoß) | 1,60 | 1,08 | 0,90 |
| | `Roar` (Phasenwechsel) | 2,40 | 1,56 | 1,30 |

Lauftempo bei Clip-Tempo 1, bei dem die Füße nicht gleiten, in m/s: Frostwolf 1,25 · Frostritter 1,03 · Frostriese 1,29 · Koloss 1,49 · Polarfuchs 0,40 (`Walk`) und 1,94 (`Gallop`). Geist und Laterne schweben. Beim Skorpion ließ sich das Tempo aus den Beinen nicht messen. Die Abspielgeschwindigkeiten im Spiel stehen in `FEIN` in `level2.js`.

Im Tod sinken Schneegeist und Frostlaterne im Clip selbst zu Boden. Weil der Schneegeist im Spiel höher fliegt, senkt `view.js` ihn zusätzlich ab (`fall` in `FEIN`). Alle Körper bleiben liegen, bis der Todesclip zu Ende ist (`liegen`).

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel. Auf einer echten Quest ist das noch nicht getestet.

@SICHT@

## Alle Modelle

@LISTE@
