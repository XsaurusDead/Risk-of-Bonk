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

Stand des Spiels: `main` bei `ed9d80c`, darauf zuerst die Pakete `../5-glutthron/` und `../4-duenenglanz/`, danach dieses.

Neu gegenüber der ersten Fassung, die dort schon live ist: Die Mine ist deutlich heller, Gegner und Tiere lesen das Lampenlicht der Grube mit (vorher waren sie fast schwarz), Pfützen zeigen Grund und Spiegelung, Ruß und Kohlestaub sind weiche Schleier mit Körnern statt dunkler Kreise, an Gangecken fehlen keine Felsstreifen mehr, dazu Fernstufen für Figuren und Laufclips mit passender Schrittlänge.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. `v2/js/vorrat.js` mit `tools/vorladen.cjs` neu erzeugen, weil `erzherz/figuren_fern.bin` und `figuren_mobil_fern.bin` dazukommen.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** `v2/js/hd.js` tauscht die Bausteine nur für die Ebene, zu der ein Paket gehört, und nimmt den Tausch beim Verlassen zurück. Fehlt eine Paketdatei, zeigt das Spiel das bisherige Modell.
- **Fels:** Wände, Decke und Sohle bleiben im Raster der Karte, `erzherz.js` (`felsschale`) unterteilt sie aber feiner und beult sie aus. Die Bilder dazu sind `EH_Fels.jpg` und `EH_Boden.jpg` mit eigenem Relief (2048 px, für die Quest `_mobil` mit 1024 px).
- **Licht:** Lampen, Kristalle und Glut werden beim Laden in ein Lichtfeld gerechnet (`lichtfeld`, 13 Höhenschichten). Alle Bausteine und Figuren (`creatures[…].stoff`, siehe `spawnCreature`) lesen daraus Farbe und Richtung des Lampenscheins, Kohle und Erz glänzen dadurch passend zur nächsten Lampe.
- **Entfernung und Verdeckung:** Stein, Holz und Gleis wechseln schon nach wenigen Metern auf schlankere Fassungen (`GRENZEN_EH` in `erzherz.js`). Was hinter einer Biegung liegt, wird gar nicht gezeichnet (`sichtfeld`).
- **Zusätze in `view.js`:** `look.rise` spielt das Aufstehen, `look.tarn` das Lauern, `look.tod` gibt an, wie lange die eigene Sterbebewegung läuft. Andere Ebenen nutzen diese Felder nicht und bleiben unverändert.
- **Bewegung:** Winde, Bohrer, Lampen, Seile, Kristalle und Pilze bewegen sich im Shader. Tiere und Gegner haben Skelette und dieselben Clip-Namen wie bisher, dazu neue Clips für Treffer, Tod und die sechs Angriffe des Grubenwächters.
- **Angriffe:** Die Effekte liegen in `v2/assets/spells/eh…` (PC) und `eh…q` (Quest), verdrahtet in `v2/js/erzkampf.js`. Keine Spielwerte sind geändert.

## Bewegungen der Gegner

Das Spiel spielt Angriffe 1,2-fach. Trefferzeit im Clip = Ausholzeit der Simulation × 1,2. Nach dem Treffer hält das Bild den Clip noch kurz, danach blendet es ins Stehen oder Laufen über, das Ende des Clips ist also nur Ausschwingen.

| Gegner | Angriff (Länge) | Treffer im Clip | Lauftempo ohne Fußgleiten | Tempo im Spiel (Gehen / Rennen) | Rennen gespielt mit | Tod |
|---|---|---|---|---|---|---|
| Gruftritter | `Attack`, `Attack2` 1,20 s | 0,60 s | 0,83 m/s | 1,0 / 3,2 m/s | 2-fach | 1,70 s, fällt um |
| Laternengeist | `Attack`, `Attack2` 1,45 s | 0,90 s | schwebt | 0,9 / 2,6 m/s | 1-fach | 1,70 s, sinkt selbst zu Boden |
| Amethystskorpion | `Attack`, `Attack2` 1,10 s | 0,54 s | 0,57 m/s | 1,0 / 3,3 m/s | 2,2-fach | 1,60 s, knickt ein |
| Höhlenfledermaus | `Attack`, `Attack2` 0,90 s | 0,36 s | fliegt | 1,4 / 4,4 m/s | 1-fach | 1,40 s, stürzt selbst um 1,1 m bis zum Boden (Flughöhe im Spiel 1,1 m) |
| Truhenschnapper | `Attack`, `Attack2` 1,10 s | 0,48 s | hüpft | – / 3,4 m/s | 1-fach | 1,60 s, bleibt offen liegen |
| Morl | siehe `Quelle/ANGRIFFE.md` (1,35 bis 3,15 s) | 0,78 bis 1,74 s | 0,82 m/s | 1,2 / 3,1 m/s | 1,7-fach | 3,20 s, danach löst er sich auf |

Schrittweite: Weg am Boden je Umlauf des Clips `Move` (zwei Schritte), bei Größe 1. Wer Clip-Tempo und Laufgeschwindigkeit koppelt, rechnet Geschwindigkeit ÷ (Weg ÷ Dauer).

| Gegner | Dauer von `Move` | Weg je Umlauf | Tempo bei Größe 1 | Größe im Spiel |
|---|---|---|---|---|
| Gruftritter | 0,82 s | 0,71 m | 0,87 m/s | 0,95 |
| Amethystskorpion | 0,82 s | 0,47 m | 0,57 m/s | 1 |
| Truhenschnapper | 0,82 s | hüpft, kein Bodenkontakt im Vorwärtsweg | – | 0,85 |
| Morl | 1,25 s | 1,20 m | 0,96 m/s | 0,85 |
| Laternengeist, Höhlenfledermaus | 0,82 s | schwebt, fliegt | – | 1 |

Gruftritter, Amethystskorpion und Morl laufen über `gangart()`: Clip und Tempo richten sich nach der wirklichen Geschwindigkeit, die Füße gleiten nicht mehr. Die Tabelle zeigt die Werte des Grundclips. Grubenmaus (0,19 m/s) und Schachtratte (0,26 m/s) laufen genau im Tempo des Spiels. Ritter und Geist steigen bei Hinterhalt und Totenruf mit `Aufstehen` aus dem Boden (1,95 s, 1,2-fach gespielt, passt zu den 1,6 s des Spiels). Der Truhenschnapper sitzt mit `Lauern` reglos da, bis ihm jemand zu nahe kommt. Maus und Ratte putzen sich bei jeder zweiten Rast (`Putzen`).

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel (Karte 7). Auf einer echten Quest ist das noch nicht getestet.

@SICHT@

## Alle Modelle

@LISTE@
