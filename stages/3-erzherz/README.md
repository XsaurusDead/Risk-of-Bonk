# Erzherz · Ebene 3 in High Poly

Ersatz für die Modelle der Kohlemine von Runenwächter 2 (`v2/`): Fels, Kohle und Kristalle, Holzausbau, Gleise, Maschinen, Brücken, Lampen, Fallen, Truhe und Beute, Tiere, Gegner und den Grubenwächter Morl. 116 Modelle, davon 90 mit Bewegung, zusammen 3,6 Mio. Dreiecke.

![Katalog](Katalog.jpg)

| vorher | nachher |
| --- | --- |
| ![Dampfwinde vorher](Bilder/winde_vorher.jpg) | ![Dampfwinde nachher](Bilder/winde_nachher.jpg) |
| ![Geode vorher](Bilder/geode_vorher.jpg) | ![Geode nachher](Bilder/geode_nachher.jpg) |
| ![Brücke über die Schlucht vorher](Bilder/bruecke_vorher.jpg) | ![Brücke über die Schlucht nachher](Bilder/bruecke_nachher.jpg) |
| ![Lorenstrecke vorher](Bilder/lore_vorher.jpg) | ![Lorenstrecke nachher](Bilder/lore_nachher.jpg) |
| ![Kohleflöz vorher](Bilder/floez_vorher.jpg) | ![Kohleflöz nachher](Bilder/floez_nachher.jpg) |
| ![Holzlager vorher](Bilder/stapel_vorher.jpg) | ![Holzlager nachher](Bilder/stapel_nachher.jpg) |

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

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Dampfwinde | 84.481 | 21 | 389.483 | 23 | 96.356 | 23 |
| Geode | 14.362 | 12 | 156.988 | 12 | 40.703 | 12 |
| Brücke über die Schlucht | 100.109 | 28 | 302.750 | 36 | 73.330 | 33 |
| Lorenstrecke | 86.239 | 23 | 300.595 | 25 | 81.182 | 24 |
| Kohleflöz | 104.861 | 39 | 571.468 | 76 | 135.658 | 68 |
| Holzlager | 89.298 | 38 | 98.152 | 32 | 24.300 | 30 |

## Alle Modelle

### Endgegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Morl, der Grubenwächter | `SkeletonCoalMiner` | Idle, Move, Attack, Attack_Hieb, Attack_Sprung, Attack_Wirbel, Attack_Wirbel_Raserei, Attack_Totenruf, Attack_Steinschlag, Attack_Raserei, Schrei, Hit, Death | 139.639 | 27.500 | 8.999 |

### Gegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Gruftritter | `CryptKnight` | Idle, Move, Attack, Attack2, Hit, Death, Aufstehen | 75.276 | 12.399 | 3.983 |
| Laternengeist | `LanternWraith` | Idle, Move, Attack, Attack2, Hit, Death, Aufstehen | 45.874 | 11.469 | 3.600 |
| Amethystskorpion | `AmethystScorpion` | Idle, Move, Attack, Attack2, Hit, Death | 75.368 | 12.000 | 3.720 |
| Höhlenfledermaus | `CaveBat` | Idle, Move, Attack, Attack2, Hit, Death | 45.368 | 9.499 | 3.000 |
| Truhenschnapper | `VaultMimic` | Idle, Move, Attack, Attack2, Hit, Death, Lauern | 74.392 | 12.000 | 3.655 |

### Kleintiere

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grubenmaus | `mine_mouse` | Idle, Walk, Death, Putzen | 67.554 | 4.400 | 1.400 |
| Schachtratte | `pit_rat` | Idle, Walk, Death, Putzen | 65.150 | 4.400 | 1.400 |
| Geodenschnecke | `geode_snail` | Idle, Walk, Death | 55.714 | 4.400 | 1.412 |
| Lampenassel | `lamp_louse` | Idle, Walk, Death | 50.840 | 4.800 | 1.600 |

### Gestein

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grubenfels 1 | `EH_Fels_1` | – | 39.279 | 2.084 | 1.176 |
| Grubenfels 2 | `EH_Fels_2` | – | 48.804 | 2.552 | 1.112 |
| Grubenfels 3 | `EH_Fels_3` | – | 43.567 | 2.144 | 1.238 |
| Grubenfels 4 | `EH_Fels_4` | – | 36.270 | 2.366 | 1.422 |
| Grubenfels 5 | `EH_Fels_5` | – | 42.048 | 1.810 | 1.122 |
| Verbruch | `EH_Geroell` | – | 143.104 | 11.212 | 3.944 |
| Kohlehaufen | `EH_Kohlehaufen` | – | 38.076 | 5.632 | 2.241 |
| Goldader | `EH_Erzader` | – | 48.355 | 4.728 | 2.320 |
| Stalagmiten | `EH_Stalagmit` | – | 24.765 | 2.682 | 716 |
| Stalagmiten 2 | `EH_Stalagmit_2` | – | 21.140 | 2.360 | 633 |
| Stalaktiten | `EH_Stalaktit` | bewegte Teile | 26.988 | 3.092 | 736 |
| Stalaktiten 2 | `EH_Stalaktit_2` | bewegte Teile | 28.978 | 3.018 | 734 |
| Basaltsäule der Halle | `EH_Felssaeule` | – | 12.746 | 3.436 | 784 |
| Abbauwand | `EH_Felswand` | – | 151.470 | 12.890 | 9.018 |
| Kohleflöz 1 | `EH_Floez_1` | – | 47.330 | 5.936 | 1.682 |
| Kohleflöz 2 | `EH_Floez_2` | – | 47.628 | 6.478 | 1.632 |

### Kristalle

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Leuchtkristall | `EH_Kristall` | Funken steigen | 7.980 | 1.986 | 488 |
| Leuchtkristall 2 | `EH_Kristall_2` | Funken steigen | 7.098 | 1.306 | 426 |
| Amethystdruse | `EH_Amethyst` | – | 8.083 | 1.910 | 428 |
| Leuchtpilze | `EH_Leuchtpilz` | Funken steigen | 27.303 | 3.522 | 1.464 |
| Leuchtpilze 2 | `EH_Leuchtpilz_2` | Funken steigen | 27.394 | 3.524 | 1.524 |
| Amethystgeode | `EH_Geode` | Funken steigen | 66.526 | 9.486 | 2.737 |

### Ausbau

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Türstock 1 | `EH_Tuerstock_1` | bewegte Teile | 25.612 | 1.332 | 252 |
| Türstock 2 | `EH_Tuerstock_2` | bewegte Teile | 26.416 | 2.232 | 546 |
| Türstock 3 | `EH_Tuerstock_3` | bewegte Teile | 31.968 | 1.596 | 404 |
| Türstock B1 | `EH_Tuerstock_B1` | bewegte Teile | 26.508 | 1.348 | 252 |
| Türstock B2 | `EH_Tuerstock_B2` | bewegte Teile | 32.864 | 1.612 | 404 |
| Alter Türstock 1 | `EH_Tuerstock_Alt_1` | bewegte Teile | 24.488 | 1.636 | 330 |
| Alter Türstock 2 | `EH_Tuerstock_Alt_2` | bewegte Teile | 24.436 | 1.636 | 330 |
| Alter Türstock 3 | `EH_Tuerstock_Alt_3` | bewegte Teile | 24.488 | 1.636 | 330 |
| Alter Türstock B1 | `EH_Tuerstock_AltB1` | bewegte Teile | 25.356 | 1.684 | 330 |
| Alter Türstock B2 | `EH_Tuerstock_AltB2` | bewegte Teile | 25.356 | 1.684 | 330 |
| Gebrochener Türstock 1 | `EH_Tuerstock_Bruch_1` | bewegte Teile | 24.224 | 1.956 | 294 |
| Gebrochener Türstock 2 | `EH_Tuerstock_Bruch_2` | bewegte Teile | 24.074 | 1.914 | 294 |
| Gebrochener Türstock B | `EH_Tuerstock_BruchB` | bewegte Teile | 24.696 | 1.968 | 310 |
| Gebrochener Türstock S | `EH_Tuerstock_BruchS` | bewegte Teile | 23.886 | 1.954 | 294 |
| Prunkrahmen der Strecke | `EH_Strecke` | bewegte Teile | 35.368 | 2.132 | 652 |
| Verzug 1 | `EH_Verzug_1` | bewegte Teile | 22.952 | 874 | 136 |
| Verzug 2 | `EH_Verzug_2` | bewegte Teile | 23.616 | 910 | 136 |
| Verzug B | `EH_Verzug_B` | bewegte Teile | 26.158 | 900 | 148 |
| Verzug Alt | `EH_Verzug_Alt` | bewegte Teile | 21.804 | 956 | 148 |
| Verzug AltB | `EH_Verzug_AltB` | bewegte Teile | 24.974 | 968 | 160 |
| Hängende Kette | `EH_Kette` | bewegte Teile | 6.956 | 1.301 | 446 |
| Seilrolle | `EH_Seilrolle` | bewegte Teile | 30.374 | 1.810 | 580 |
| Fahrte | `EH_Leiter` | bewegte Teile | 21.312 | 972 | 280 |
| Grubenholz | `EH_Holzstapel` | bewegte Teile | 43.580 | 2.174 | 632 |
| Balkenschutt | `EH_Balkenschutt` | bewegte Teile | 24.026 | 1.510 | 298 |
| Rundholz 1 | `EH_Rundholz_1` | – | 2.368 | 120 | 32 |
| Rundholz 2 | `EH_Rundholz_2` | – | 2.368 | 120 | 32 |
| Hängeseil | `EH_Haengeseil` | – | 2.484 | 30 | 16 |
| Deckenhaken | `EH_Deckenhaken` | – | 852 | 128 | 76 |

### Gleise

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grubengleis | `EH_Gleis` | bewegte Teile | 35.222 | 1.766 | 224 |
| Abgerissenes Gleis | `EH_Gleis_Bruch` | bewegte Teile | 19.840 | 1.624 | 360 |
| Drehscheibe | `EH_Drehplatte` | bewegte Teile | 10.634 | 1.466 | 372 |
| Druckplatte | `EH_Druckplatte` | bewegte Teile | 2.598 | 506 | 316 |
| Prellbock | `EH_Prellbock` | Flammen flackern | 20.172 | 1.707 | 481 |
| Lore | `EH_Lore` | Flammen flackern | 61.424 | 3.438 | 974 |
| Kohleladung | `EH_Lore_Ladung` | bewegte Teile | 22.232 | 2.664 | 530 |
| Schubkarre | `EH_Schubkarre` | bewegte Teile | 43.646 | 2.802 | 910 |

### Maschinen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Dampfwinde | `EH_Dampfwinde` | bewegte Teile | 101.720 | 7.983 | 2.486 |
| Dampfbohrer | `EH_Bohrer` | Flammen flackern | 129.584 | 7.652 | 2.387 |
| Dampfleitung mit Düse | `EH_Dampfrohr` | bewegte Teile | 32.854 | 3.198 | 1.321 |
| Förderkorb | `EH_Foerderkorb` | bewegte Teile | 122.498 | 6.385 | 1.205 |

### Brücken

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Brückenbohle 1 | `EH_Bruecke_Bohle_1` | bewegte Teile | 1.778 | 64 | 12 |
| Brückenbohle 2 | `EH_Bruecke_Bohle_2` | bewegte Teile | 3.290 | 136 | 24 |
| Morsche Bohle | `EH_Boden_Bohle` | bewegte Teile | 2.720 | 196 | 12 |
| Stützbock | `EH_Bruecke_Bock` | bewegte Teile | 39.778 | 1.656 | 348 |

### Tore

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Portal der Tiefe | `EH_Portalbogen` | Funken steigen | 78.054 | 7.745 | 2.350 |
| Mundloch | `EH_Mundloch` | bewegte Teile | 34.812 | 4.309 | 1.403 |
| Grubentor | `EH_Grubentor` | – | 3.624 | 1.089 | 532 |

### Licht

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grubenlampe | `EH_Grubenlampe` | Flammen flackern | 4.980 | 694 | 152 |
| Grubenlampe, grün | `EH_Grubenlampe_Gruen` | Flammen flackern | 4.980 | 694 | 152 |
| Kristalllampe | `EH_Grubenlampe_Kristall` | bewegte Teile | 4.152 | 1.160 | 194 |
| Feuerkorb | `EH_Feuerkorb` | Flammen flackern, Funken steigen | 28.012 | 3.438 | 958 |

### Ausstattung

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Spinnwebe in der Ecke | `EH_Spinnweben_1` | bewegte Teile | 11.244 | 430 | 250 |
| Trichternetz im Raumeck | `EH_Spinnweben_2` | bewegte Teile | 14.560 | 632 | 444 |
| Zerrissene Spinnwebe | `EH_Spinnweben_3` | bewegte Teile | 6.572 | 612 | 416 |
| Feldbett des Steigers | `EH_Feldbett` | Stoff weht | 38.064 | 1.780 | 312 |
| Kohleofen | `EH_Kohleofen` | Flammen flackern, Funken steigen | 16.056 | 2.487 | 1.042 |
| Tisch des Markscheiders | `EH_Lampentisch` | Flammen flackern, Funken steigen | 19.764 | 1.805 | 499 |
| Grubentelefon | `EH_Grubentelefon` | bewegte Teile | 8.206 | 1.350 | 712 |
| Schichtuhr | `EH_Uhr` | bewegte Teile | 17.182 | 1.393 | 658 |
| Spitzhacke im Fels | `EH_Spitzhacke_Einzeln` | Funken steigen | 31.562 | 2.124 | 636 |
| Seil am Wandhaken | `EH_Seil_Haken` | bewegte Teile | 27.444 | 1.380 | 384 |
| Grubenfahne | `EH_Fahne` | Stoff weht | 20.367 | 1.416 | 768 |

### Fundstücke

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Bergmannskerzen | `EH_Kerzen` | Flammen flackern | 16.740 | 1.383 | 651 |
| Grubenhelm mit Lampe | `EH_Helm` | Flammen flackern | 9.240 | 972 | 477 |
| Vesperdose und Flasche | `EH_Vesper` | bewegte Teile | 7.802 | 860 | 392 |
| Markscheider-Kompass | `EH_Vermessung` | bewegte Teile | 10.740 | 1.116 | 508 |
| Kasten mit Gesteinsproben | `EH_Proben` | Funken steigen | 16.482 | 2.552 | 918 |
| Markentafel | `EH_Marken` | bewegte Teile | 15.588 | 1.952 | 348 |

### Reste

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Knochenreste | `EH_Knochen` | – | 12.036 | 1.640 | 1.236 |
| Schädel | `EH_Skull` | – | 12.244 | 1.222 | 484 |

### Fallen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Pendelbeil | `EH_Pendelbeil` | bewegte Teile | 9.344 | 1.278 | 582 |
| Lagerbalken des Pendelbeils | `EH_Pendel_Balken` | bewegte Teile | 9.936 | 712 | 240 |
| Lockerer Tropfstein | `EH_Tropfsteinfalle` | – | 22.090 | 2.368 | 623 |

### Falle

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Runenplatte | `EH_Runenplatte` | Funken steigen | 6.129 | 1.473 | 459 |

### Geschoss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Irrlicht | `EH_Irrlicht` | bewegte Teile | 6.114 | 1.010 | 504 |
| Holzsplitter, langer Span | `EH_Holzsplitter_1` | – | 1.222 | 264 | 176 |
| Holzsplitter, Bohlenstück | `EH_Holzsplitter_2` | – | 1.222 | 216 | 88 |
| Holzsplitter, Bündel | `EH_Holzsplitter_3` | – | 1.630 | 324 | 180 |

### Beute

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grubentruhe | `EH_Truhe` | bewegte Teile | 61.855 | 3.503 | 1.020 |
| Grubenschlüssel | `EH_KeyGold` | bewegte Teile | 5.316 | 705 | 520 |
| Grubentaler | `EH_Muenze` | bewegte Teile | 14.500 | 1.381 | 432 |
| Heiltrank | `EH_Trank_Ganz` | bewegte Teile | 5.134 | 910 | 620 |
| Zauberrolle | `EH_Zauberrolle` | bewegte Teile | 11.300 | 796 | 359 |

