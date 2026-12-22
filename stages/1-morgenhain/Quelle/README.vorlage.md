# Morgenhain · Ebene 1 in High Poly

Ersatz für jedes Modell im Offenen Grasland von Runenwächter 2 (`v2/`): Bäume, Gräser, Blumen, Häuser, Ruinen, Felsen, Fallen, Truhe und Beute, Tiere, Gegner und den Waldriesen. @ANZAHL@ Modelle, davon @ANIMIERT@ mit Bewegung, zusammen @MIO@ Mio. Dreiecke.

![Katalog](Katalog.jpg)

@BILDER@

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Morgenhain.html` öffnen.

## Inhalt

- `Modelle/`: einzelne GLB-Dateien in voller Auflösung, die Tiere und Gegner liegen in `Modelle/Kreaturen/`. Sie teilen sich die Bilder `MH_Farbe.jpg` und `MH_Relief.jpg`, die im selben Ordner liegen müssen.
- `v2/assets/`: die fertigen Spieldateien. `morgenhain.glb` und `morgenhain_mobil.glb` enthalten alle festen Bausteine (PC und Quest), die `_fern.bin` dazu die Dreieckslisten für die Entfernung. Kreaturen und Bodenbilder liegen im Unterordner `morgenhain/`.
- `v2/js/`: die geänderten und neuen Skripte. `Einbau/einbau.diff` zeigt nur die Änderungen.
- `tools/assets/stufen.mjs`: rechnet die Dreieckslisten für die Entfernung (`_fern.bin`) aus einem Kit.
- `Quelle/`: das Bauprogramm dieser Ebene. Der gemeinsame Baukasten liegt in `../werkstatt/`, der Ablauf steht dort in `ANLEITUNG.md`.
- `manifest.json`: Namen, Maße, Bewegungen, Dreiecke und Anzahl in der Ebene.

## Einbauen

Stand des Spiels: Commit `3e20c82` auf `main`. Das Mondschloss aus `../../mondschloss/` ist dort schon enthalten.

1. Im Spielordner `git apply Einbau/einbau.diff`. Ist das Spiel noch auf `3e20c82`, kann man stattdessen `v2/js/` und `tools/` kopieren.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** `v2/js/hd.js` tauscht die Bausteine nur für die Ebene, zu der ein Paket gehört, und nimmt den Tausch beim Verlassen zurück. Fehlt eine Paketdatei, zeigt das Spiel das bisherige Modell.
- **Entfernung:** Bäume, Gräser, Mauern und Felsen wechseln in zwei Schritten auf schlankere Fassungen. Die Grenzen stehen in `GRENZEN` in `morgenhain.js`.
- **Bewegung:** Wind, Stoff, Flammen und lose Teile laufen im Shader. Tiere und Gegner haben Skelette und dieselben Clip-Namen wie bisher, dazu neue Clips für Sprung, Felswurf und Schrei des Waldriesen.

### Korrektur vom 22.12., 17:30 Uhr

Drei Fehler sind behoben. Auszutauschen sind vier Dateien in `v2/assets/`, am Code ändert sich nichts:

| Datei | Behoben |
|---|---|
| `morgenhain_mobil.glb`, `morgenhain_mobil_fern.bin` | Quest: 20 Bäume hatten in der Ferne Löcher im Stamm, an dicken Stämmen (Kirsche, Wolkenbäume, Trauerkiefer) war die Rinde waagerecht verschmiert |
| `morgenhain/BrambleSpider.glb`, `morgenhain/BrambleSpider_mobil.glb` | Beine der Dornenspinne drehten sich im Tod ruckartig um 180 Grad |

`morgenhain_mobil_fern.bin` enthält schon die Weitstufe und passt zum Spielstand ab `44b718d`, also auch zum jetzigen `main` (gerechnet mit `stufen.mjs … 0.45 0.015 0.15 0.05` und `weitstufe.mjs`). `figuren_fern.bin` und `figuren_mobil_fern.bin` bleiben gültig. Alle anderen Modelle sind unverändert.

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel (Karte 7, Sommertag). Auf einer echten Quest ist das noch nicht getestet.

@SICHT@

## Alle Modelle

@LISTE@
