# Erzherz · Ebene 3 in High Poly

Ersatz für die Modelle der Kohlemine von Runenwächter 2 (`v2/`): Fels, Kohle und Kristalle, Holzausbau, Gleise, Maschinen, Brücken, Lampen, Fallen, Truhe und Beute, Tiere, Gegner und den Grubenwächter Morl. @ANZAHL@ Modelle, davon @ANIMIERT@ mit Bewegung, zusammen @MIO@ Mio. Dreiecke.

![Katalog](Katalog.jpg)

@BILDER@

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Erzherz.html` öffnen.

## Inhalt

- `Modelle/`: einzelne GLB-Dateien in voller Auflösung, die Tiere und Gegner liegen in `Modelle/Kreaturen/`. Sie teilen sich die Bilder `EH_Farbe.jpg` und `EH_Relief.jpg`, die im selben Ordner liegen müssen.
- `v2/assets/`: die fertigen Spieldateien. `erzherz.glb` und `erzherz_mobil.glb` enthalten alle festen Bausteine (PC und Quest), die `_fern.bin` dazu die Dreieckslisten für die Entfernung. Kreaturen und Bodenbilder liegen im Unterordner `erzherz/`.
- `v2/js/`: die geänderten und neuen Skripte. `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: das Bauprogramm dieser Ebene. Der gemeinsame Baukasten liegt in `../werkstatt/`, der Ablauf steht dort in `ANLEITUNG.md`.
- `manifest.json`: Namen, Maße, Bewegungen, Dreiecke und Anzahl in der Ebene.

## Einbauen

Stand des Spiels: Commit `3e20c82` auf `main`, dazu Ebene 1 aus `../1-morgenhain/` (dort kommen `hd.js` und die Fernstufen her).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** `v2/js/hd.js` tauscht die Bausteine nur für die Ebene, zu der ein Paket gehört, und nimmt den Tausch beim Verlassen zurück. Fehlt eine Paketdatei, zeigt das Spiel das bisherige Modell.
- **Fels:** Wände, Decke und Sohle bleiben im Raster der Karte, `erzherz.js` (`felsschale`) unterteilt sie aber feiner und beult sie aus. Die Bilder dazu sind `EH_Fels.jpg` und `EH_Boden.jpg` mit eigenem Relief.
- **Licht:** Lampen, Kristalle und Glut werden beim Laden in ein Lichtfeld gerechnet (`lichtfeld`, 13 Höhenschichten). Alle Bausteine lesen daraus Farbe und Richtung des Lampenscheins, Kohle und Erz glänzen dadurch passend zur nächsten Lampe.
- **Entfernung und Verdeckung:** Stein, Holz und Gleis wechseln schon nach wenigen Metern auf schlankere Fassungen (`GRENZEN_EH` in `erzherz.js`). Was hinter einer Biegung liegt, wird gar nicht gezeichnet (`sichtfeld`).
- **Bewegung:** Winde, Bohrer, Lampen, Seile, Kristalle und Pilze bewegen sich im Shader. Tiere und Gegner haben Skelette und dieselben Clip-Namen wie bisher, dazu neue Clips für Treffer, Tod und die sechs Angriffe des Grubenwächters.
- **Angriffe:** Die Effekte liegen in `v2/assets/spells/eh…` (PC) und `eh…q` (Quest), verdrahtet in `v2/js/erzkampf.js`. Keine Spielwerte sind geändert.

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel (Karte 7). Auf einer echten Quest ist das noch nicht getestet.

@SICHT@

## Alle Modelle

@LISTE@
