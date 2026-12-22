# Glutthron · Ebene 5 in High Poly

Ersatz für jedes Modell im Höllenschlund von Runenwächter 2 (`v2/`): Drachenthron, Tore, Säulenhalle, Dämme, Schmiede, Lavafälle, Truhe und Beute, Tiere und die fünf Gegner. @ANZAHL@ Modelle, davon @ANIMIERT@ mit Bewegung, zusammen @MIO@ Mio. Dreiecke. Azgoroth und der Phönix samt ihren Effekten sind unverändert.

![Katalog](Katalog.jpg)

@BILDER@

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Glutthron.html` öffnen.

## Inhalt

- `Modelle/`: einzelne GLB-Dateien in voller Auflösung, die Tiere und Gegner liegen in `Modelle/Kreaturen/`. Sie teilen sich die Bilder `GT_Farbe.jpg` und `GT_Relief.jpg`, die im selben Ordner liegen müssen.
- `v2/assets/`: die fertigen Spieldateien. `glutthron.glb` und `glutthron_mobil.glb` enthalten alle festen Bausteine (PC und Quest), die `_fern.bin` dazu die Dreieckslisten für die Entfernung. Kreaturen, Bodenbilder und das Lavafeld liegen im Unterordner `glutthron/`, die sechs Angriffseffekte `gt_…` unter `spells/`.
- `v2/js/`: die geänderten und neuen Skripte. `glutthron.js` baut die Ebene mit Lava, Licht und Funken, `glutgegner.js` meldet Gegner und ihre Effekte an. In `rune-player.js` und `rune-bridge.js` ändern sich wenige Zeilen (IDs mit Unterstrich, Lache nach dem Einschlag). `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: das Bauprogramm dieser Ebene. Der gemeinsame Baukasten liegt in `../werkstatt/`, der Ablauf steht dort in `ANLEITUNG.md`.
- `manifest.json`: Namen, Maße, Bewegungen, Dreiecke und Anzahl in der Ebene.

## Einbauen

Stand des Spiels: Commit `806bfc3` (Morgenhain ist dort schon enthalten).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren. In `v2/assets/spells/manifest.json` kommen nur die sechs Einträge `gt_…` dazu; hat das Spiel dort schon andere neue Einträge, nur diese sechs übernehmen.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** Fehlt eine Paketdatei, baut Ebene 5 die bisherige Welt aus `world5.js` und `glutkrone.glb`. Diese Datei ist unverändert, weil Ebene 4 sie mitbenutzt.
- **Kollision:** Laufwege, Becken und Deckungen kommen weiter aus `layout5.js`.
- **Entfernung:** Alle Bausteine wechseln in zwei Schritten auf schlankere Fassungen. Die Grenzen stehen in `GRENZEN` in `glutthron.js`.
- **Lava:** See, Becken, Fälle, Risse und Blasen lesen alle dasselbe Bild `GT_Lavafeld.jpg` (Abstand zur Schollenkante, weiches Rauschen, Strickhaut) und laufen im Shader.
- **Licht:** Fackeln, Becken, Lavafälle und Portale stehen in einer Lichtkarte, die alle Bausteine lesen. Das kostet keine zusätzlichen Lichter.

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel. Die Ebene hat nur eine Karte, ihr Seed ist in `layout5.js` fest. Auf einer echten Quest ist das noch nicht getestet.

@SICHT@

## Alle Modelle

@LISTE@
