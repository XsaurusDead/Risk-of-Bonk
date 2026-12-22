# Dünenglanz · Ebene 4 in High Poly

Ersatz für jedes Modell in der Versunkenen Wüste von Runenwächter 2 (`v2/`): Pyramiden mit Gruft und Thronhalle, Tempel, Standbilder, Grabbeigaben, Leuchten, Fallen, Truhe und Beute, Palmen und Oasenufer, Höhlenschmuck, Tiere, Gegner und Kheret, der Skarabäuskönig, dazu 20 Angriffseffekte. @ANZAHL@ Modelle, davon @ANIMIERT@ mit Bewegung, zusammen @MIO@ Mio. Dreiecke.

![Katalog](Katalog.jpg)

@BILDER@

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Duenenglanz.html` öffnen.

## Inhalt

- `Modelle/`: einzelne GLB-Dateien in voller Auflösung, die Tiere und Gegner liegen in `Modelle/Kreaturen/`. Die Bausteine teilen sich die Bilder `DG_Farbe.jpg` und `DG_Relief.jpg`, die im selben Ordner liegen müssen.
- `v2/assets/`: die fertigen Spieldateien. `duenenglanz.glb` und `duenenglanz_mobil.glb` enthalten alle festen Bausteine (PC und Quest), die `_fern.bin` dazu die Dreieckslisten für die Entfernung. Kreaturen, Sandboden und Höhlenfels liegen im Unterordner `duenenglanz/`, die Angriffseffekte in `spells/`.
- `v2/js/`: die geänderten und neuen Skripte. `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: das Bauprogramm dieser Ebene. Der gemeinsame Baukasten liegt in `../werkstatt/`, der Ablauf steht dort in `ANLEITUNG.md`. Entscheidungen und Wasserflächen stehen in `Quelle/NOTIZ.md`.
- `manifest.json`: Namen, Maße, Bewegungen, Dreiecke und Anzahl in der Ebene.

## Einbauen

Stand des Spiels: Commit `@BASIS@`, darin sind Mondschloss und Morgenhain schon enthalten.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** `v2/js/duenenglanz.js` meldet das Paket über `hd.js` für Ebene 4 an. Fehlt eine Paketdatei, zeigt das Spiel das bisherige Modell.
- **Entfernung:** Bauten, Kleinkram, Innenräume und Deckenschmuck wechseln in zwei Schritten auf schlankere Fassungen. Die Grenzen stehen in `GRENZEN` in `duenenglanz.js`.
- **Boden und Höhle:** Windrippeln, Kiesel und geklüfteter Fels kommen als Feinstruktur auf die gemalte Karte, auf dem PC mit Relief.
- **Wasser:** Die Wasserfläche der Oase ist die bisherige; neu sind Ufer, Steine, Schilf und Seerosen.
- **Bewegung:** Wind, Stoff, Flammen, Sand und lose Teile laufen im Shader. Gegner haben Skelette und dieselben Clip-Namen wie bisher.

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel (Karte 7). Auf einer echten Quest ist das noch nicht getestet.

@SICHT@

## Alle Modelle

@LISTE@
