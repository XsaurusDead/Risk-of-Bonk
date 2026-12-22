# Reifkrone · Ebene 2 in High Poly

Ersatz für die Modelle im Frostschloss von Runenwächter 2 (`v2/`): Schloss und Türme, Frostwald, Eis und Kristalle, Gletscherspalte, Höhle, Lager, Ruine, Mine, Siegel, Beute, Tiere, Gegner und den Koloss Hrimgar. 132 Modelle, davon 99 mit Bewegung, zusammen 5,7 Mio. Dreiecke.

![Katalog](Katalog.jpg)

| vorher | nachher |
| --- | --- |
| ![Start im Tal vorher](Bilder/start_vorher.jpg) | ![Start im Tal nachher](Bilder/start_nachher.jpg) |
| ![Aufgang zum Schloss vorher](Bilder/treppe_vorher.jpg) | ![Aufgang zum Schloss nachher](Bilder/treppe_nachher.jpg) |
| ![Vereistes Tor vorher](Bilder/tor_vorher.jpg) | ![Vereistes Tor nachher](Bilder/tor_nachher.jpg) |
| ![Schlosshof vorher](Bilder/hof_vorher.jpg) | ![Schlosshof nachher](Bilder/hof_nachher.jpg) |
| ![Thron vorher](Bilder/thron_vorher.jpg) | ![Thron nachher](Bilder/thron_nachher.jpg) |
| ![Frostsiegel vorher](Bilder/siegel_vorher.jpg) | ![Frostsiegel nachher](Bilder/siegel_nachher.jpg) |
| ![Eisbrücke vorher](Bilder/spalte_vorher.jpg) | ![Eisbrücke nachher](Bilder/spalte_nachher.jpg) |
| ![Zugefrorener See vorher](Bilder/see_vorher.jpg) | ![Zugefrorener See nachher](Bilder/see_nachher.jpg) |
| ![Eishöhle vorher](Bilder/hoehle_vorher.jpg) | ![Eishöhle nachher](Bilder/hoehle_nachher.jpg) |
| ![Ruine vorher](Bilder/ruine_vorher.jpg) | ![Ruine nachher](Bilder/ruine_nachher.jpg) |
| ![Mineneingang vorher](Bilder/mine_vorher.jpg) | ![Mineneingang nachher](Bilder/mine_nachher.jpg) |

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

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Start im Tal | 534.384 | 76 | 500.046 | 103 | 267.678 | 98 |
| Aufgang zum Schloss | 493.229 | 38 | 541.479 | 121 | 133.523 | 93 |
| Vereistes Tor | 361.030 | 28 | 547.388 | 39 | 140.651 | 38 |
| Schlosshof | 273.659 | 21 | 493.793 | 33 | 149.914 | 30 |
| Thron | 205.772 | 18 | 257.434 | 31 | 79.270 | 25 |
| Frostsiegel | 624.963 | 88 | 510.275 | 123 | 281.571 | 118 |
| Eisbrücke | 431.420 | 42 | 419.126 | 133 | 133.479 | 94 |
| Zugefrorener See | 182.990 | 44 | 312.281 | 74 | 138.106 | 69 |
| Eishöhle | 202.773 | 41 | 288.704 | 71 | 140.565 | 51 |
| Ruine | 113.872 | 23 | 233.160 | 47 | 99.242 | 41 |
| Mineneingang | 506.489 | 45 | 573.226 | 87 | 148.505 | 67 |

## Alle Modelle

### Endgegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Hrimgar, der Frostkoloss | `FrostColossus` | Idle, Move, Attack, Leap, Volley, Cast, Breath, Slam, Roar, Hit, Death | 127.160 | 27.996 | 8.990 |

### Mini-Boss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Frostriese | `FrostGiant` | Idle, Move, Attack, Stomp, Throw, Roar, Hit, Death | 89.416 | 19.499 | 6.000 |

### Gegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Frostritter | `FrostKnight` | Idle, Move, Attack, Sweep, Block, Hit, Death | 53.646 | 12.000 | 4.000 |
| Frostwolf | `FrostWolf` | Idle, Move, Attack, Attack2, Howl, Hit, Death | 107.019 | 11.891 | 4.319 |
| Schneegeist | `SnowWraith` | Idle, Move, Cast, Attack, Hit, Death | 119.803 | 12.000 | 4.000 |
| Frostlaterne | `FrostLantern` | Idle, Move, Attack, Hit, Death | 141.399 | 13.000 | 4.296 |
| Eisskorpion | `IceScorpion` | Idle, Move, Attack, Pinch, Hit, Death | 129.064 | 12.499 | 3.999 |

### Tiere

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Polarfuchs | `PolarFox` | Idle, Walk, Gallop, Move, Eating, Attack, Hit, Death | 67.153 | 7.464 | 2.499 |

### Schloss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Spitzturm | `RK_Turm` | bewegte Teile | 125.124 | 9.505 | 2.488 |
| Mauerturm | `RK_Mauerturm` | Funken steigen | 157.223 | 11.151 | 3.273 |
| Ecktürmchen | `RK_Tuermchen` | bewegte Teile | 53.576 | 4.656 | 1.513 |
| Ringmauer | `RK_Mauer` | Funken steigen | 83.752 | 5.740 | 1.050 |
| Treppenpfeiler | `RK_Pfosten` | bewegte Teile | 12.802 | 1.167 | 554 |
| Balustrade | `RK_Gelaender` | bewegte Teile | 19.116 | 811 | 212 |
| Schlosstor | `RK_Tor` | bewegte Teile | 113.210 | 10.698 | 3.360 |
| Bergfried | `RK_Bergfried` | bewegte Teile | 212.275 | 13.877 | 4.975 |
| Prunktreppe | `RK_Treppe` | bewegte Teile | 68.280 | 2.401 | 642 |
| Hofsäule | `RK_Saeule` | bewegte Teile | 18.760 | 1.658 | 753 |
| Gebrochene Säule | `RK_SaeuleBruch` | bewegte Teile | 33.494 | 3.448 | 1.340 |
| Spitzbogen | `RK_Bogen` | bewegte Teile | 52.724 | 4.491 | 2.027 |
| Frostbanner | `RK_Banner` | Stoff weht | 15.055 | 2.005 | 535 |
| Rosettenfenster | `RK_Rosette` | bewegte Teile | 16.568 | 2.234 | 1.166 |
| Wappenschild | `RK_Wappen` | bewegte Teile | 10.288 | 1.073 | 477 |
| Wächterstatue | `RK_Statue` | bewegte Teile | 39.318 | 2.752 | 1.184 |
| Gefrorener Brunnen | `RK_Brunnen` | bewegte Teile | 63.570 | 4.476 | 1.679 |
| Runenplatte | `RK_Bodenplatte` | bewegte Teile | 17.119 | 2.384 | 485 |
| Eisthron | `RK_Thron` | bewegte Teile | 39.719 | 3.597 | 990 |
| Goldkandelaber | `RK_Kandelaber` | Flammen flackern | 30.318 | 2.144 | 1.037 |
| Eiskronleuchter | `RK_Kronleuchter` | bewegte Teile | 22.214 | 2.807 | 1.266 |
| Schlosshof | `RK_Hof` | bewegte Teile | 115.036 | 10.683 | 2.232 |
| Mauerruine | `RK_Ruine` | bewegte Teile | 39.644 | 2.153 | 555 |
| Stollenportal | `RK_Portalbogen` | bewegte Teile | 17.754 | 1.430 | 313 |
| Schlossglocke | `RK_Glocke` | bewegte Teile | 62.482 | 7.163 | 3.372 |
| Frostfackel | `RK_Frostfackel` | Flammen flackern, Funken steigen | 12.307 | 2.109 | 481 |
| Kerzengruppe | `RK_Kerzen` | Flammen flackern | 18.696 | 2.990 | 896 |
| Buch des Winters | `RK_Zauberbuch` | Funken steigen | 23.402 | 3.662 | 658 |
| Frostkette | `RK_Kette` | bewegte Teile | 14.046 | 2.430 | 816 |
| Gefrorenes Wasserrad | `RK_Frostrad` | bewegte Teile | 79.082 | 7.963 | 1.590 |
| Eisspiegel | `RK_Eisspiegel` | Funken steigen | 59.058 | 6.457 | 1.322 |
| Eissperre im Schlosstor | `RK_Eissperre` | bewegte Teile | 77.562 | 5.914 | 1.969 |
| Siegelrune am Tor | `RK_Torrune` | – | 2.731 | 868 | 478 |

### Magie

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Frostsiegel | `RK_Siegel` | Funken steigen | 65.438 | 10.564 | 4.020 |
| Gebrochenes Siegel | `RK_SiegelBruch` | Flammen flackern, Funken steigen | 85.394 | 10.198 | 3.746 |
| Runenkreis | `RK_Runenkreis` | bewegte Teile | 16.217 | 4.945 | 2.207 |
| Torschlüssel | `RK_Schluessel` | Funken steigen | 14.976 | 2.730 | 1.298 |
| Herzkristall | `RK_Herzkristall` | Funken steigen | 53.148 | 10.866 | 3.358 |
| Schwebekristall | `RK_Schwebekristall` | Funken steigen | 39.720 | 6.245 | 2.514 |
| Heimkehrportal | `RK_Portal` | bewegte Teile | 101.912 | 15.599 | 5.785 |
| Runenstein | `RK_Runenstein` | Funken steigen | 27.300 | 6.353 | 2.105 |
| Frostaltar | `RK_Frostaltar` | Flammen flackern, Funken steigen | 64.248 | 7.990 | 3.339 |

### Eis

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Eisnadel | `RK_Eisnadel` | – | 6.493 | 1.879 | 799 |
| Eisnadelgruppe | `RK_Eisnadeln` | – | 7.445 | 2.287 | 887 |
| Großer Leuchtkristall | `RK_KristallGross` | bewegte Teile | 6.349 | 1.755 | 677 |
| Leuchtkristall | `RK_KristallMittel` | bewegte Teile | 5.092 | 1.507 | 597 |
| Kleiner Leuchtkristall | `RK_KristallKlein` | bewegte Teile | 4.086 | 1.137 | 527 |
| Gletscherblock | `RK_Gletscherfels` | – | 32.716 | 3.477 | 664 |
| Eisfels | `RK_Eisfels` | – | 27.382 | 1.090 | 524 |
| Eisbrocken | `RK_Eisbrocken` | – | 7.077 | 1.065 | 494 |
| Fallender Eiszapfen | `RK_Eiszapfen` | bewegte Teile | 4.689 | 797 | 288 |
| Zapfenkante | `RK_Zapfenreihe` | – | 5.118 | 712 | 196 |
| Tropfeis | `RK_Tropfeis` | – | 10.245 | 1.933 | 801 |
| Eisscholle | `RK_Eisscholle` | bewegte Teile | 1.856 | 775 | 217 |
| Dünneis | `RK_Duenneis` | – | 4.368 | 3.288 | 1.232 |
| Eisklippe | `RK_Eisklippe` | – | 82.871 | 9.696 | 2.718 |
| Eisbogen | `RK_Eisbogen` | – | 37.488 | 9.520 | 1.682 |
| Höhlenmund | `RK_Hoehle` | – | 99.975 | 15.480 | 4.350 |
| Eisbrücke | `RK_Eisbruecke` | – | 101.118 | 12.859 | 2.572 |
| Eisader | `RK_Eisader` | bewegte Teile | 25.707 | 2.572 | 580 |
| Eisgeysir | `RK_Geysir` | bewegte Teile | 31.197 | 8.139 | 1.969 |
| Heiße Quelle | `RK_Quelle` | bewegte Teile | 48.504 | 9.193 | 2.439 |
| Eistunnel | `RK_Tunnel` | – | 130.408 | 18.158 | 5.440 |
| Gletscherspalte | `RK_Spalte` | – | 82.548 | 9.306 | 2.244 |
| Eisdecke und Ufer des Sees | `RK_See` | – | 29.189 | 4.492 | 2.176 |

### Schnee

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Schneewehe | `RK_Schneewehe` | – | 2.703 | 306 | 81 |
| Schneehaufen | `RK_Schneehaufen` | – | 3.943 | 814 | 589 |

### Fels

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Verschneiter Findling | `RK_FelsGross` | – | 33.268 | 2.334 | 494 |
| Verschneiter Stein | `RK_FelsKlein` | – | 5.908 | 2.157 | 548 |
| Verschneite Trittsteine | `RK_Trittsteine` | – | 9.247 | 1.224 | 924 |
| Steinmännchen | `RK_Steinmann` | – | 8.282 | 2.351 | 614 |
| Geröll | `RK_Geroell` | – | 12.227 | 1.501 | 934 |
| Berggipfel | `RK_Gipfel` | – | 9.879 | 2.130 | 565 |

### Bäume

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Alte Frosttanne | `RK_TanneGross` | Wiegt sich im Wind | 32.612 | 4.542 | 1.380 |
| Frosttanne | `RK_TanneMittel` | Wiegt sich im Wind | 23.868 | 3.434 | 1.022 |
| Junge Frosttanne | `RK_TanneKlein` | Wiegt sich im Wind | 14.708 | 2.010 | 664 |
| Kahler Winterbaum | `RK_TanneKahl` | – | 14.264 | 2.814 | 1.242 |
| Frostbirke | `RK_Frostbirke` | Wiegt sich im Wind | 103.424 | 12.915 | 2.797 |
| Lichterbaum | `RK_Rankenbaum` | Wiegt sich im Wind | 113.726 | 15.433 | 3.274 |

### Pflanzen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Schneebusch | `RK_Busch` | Wiegt sich im Wind | 52.399 | 6.786 | 1.676 |
| Frostbeerenstrauch | `RK_Frostbeeren` | Wiegt sich im Wind | 16.650 | 2.745 | 1.626 |
| Eisblume | `RK_Eisblume` | Wiegt sich im Wind | 1.040 | 288 | 96 |
| Frostfarn | `RK_Frostfarn` | Wiegt sich im Wind | 5.248 | 840 | 330 |
| Schneegras | `RK_Schneegras` | Wiegt sich im Wind | 1.638 | 403 | 90 |
| Leuchtpilze | `RK_Leuchtpilze` | bewegte Teile | 14.406 | 1.695 | 1.006 |
| Baumstumpf mit Schnee | `RK_Stumpf` | – | 3.114 | 1.017 | 394 |
| Umgestürzter Stamm | `RK_Baumstamm` | – | 5.802 | 1.176 | 338 |
| Eisschilf | `RK_Eisschilf` | Wiegt sich im Wind | 3.272 | 1.410 | 670 |

### Lager

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Jagdzelt | `RK_Zelt` | Stoff weht | 59.858 | 7.968 | 2.906 |
| Lagerfeuer | `RK_Lagerfeuer` | Flammen flackern, Funken steigen | 48.013 | 7.930 | 3.106 |
| Lastenschlitten | `RK_Schlitten` | bewegte Teile | 64.344 | 6.944 | 2.512 |
| Vorratskiste | `RK_Kiste` | Funken steigen | 55.815 | 3.040 | 1.213 |
| Frostfass | `RK_Fass` | Funken steigen | 22.765 | 2.895 | 1.142 |
| Winterlaterne | `RK_Laterne` | bewegte Teile | 25.216 | 1.720 | 767 |
| Wegweiser | `RK_Wegweiser` | bewegte Teile | 19.244 | 1.992 | 485 |
| Brennholzstapel | `RK_Holzstapel` | Funken steigen | 28.310 | 4.014 | 1.370 |
| Kochkessel am Dreibein | `RK_Kochtopf` | Flammen flackern | 39.238 | 6.370 | 2.101 |
| Schlaflager | `RK_Schlafplatz` | Stoff weht | 41.919 | 7.114 | 1.098 |
| Eisloch mit Angel | `RK_Eisangel` | bewegte Teile | 29.670 | 6.294 | 2.027 |
| Waffenständer | `RK_Waffenstaender` | Funken steigen | 37.350 | 3.466 | 1.382 |
| Schneezaun | `RK_Zaun` | Funken steigen, Stoff weht | 27.124 | 2.992 | 1.076 |

### Mine

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grubengleis | `RK_Gleis` | Funken steigen | 26.456 | 4.288 | 767 |
| Kristalllore | `RK_Lore` | bewegte Teile | 75.137 | 7.878 | 3.025 |
| Grubenlampe | `RK_Grubenlampe` | bewegte Teile | 22.578 | 3.430 | 1.016 |
| Vernageltes Minentor | `RK_Minentor` | bewegte Teile | 79.686 | 5.868 | 1.277 |
| Stollen hinter dem Minentor | `RK_Stollen` | – | 31.540 | 3.304 | 308 |

### Gebeine

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Mammutschädel | `RK_Mammutschaedel` | Funken steigen | 52.165 | 5.610 | 1.735 |
| Riesenrippen | `RK_Riesenrippen` | Funken steigen | 88.732 | 9.689 | 4.373 |
| Riesenschädel | `RK_Riesenschaedel` | Flammen flackern, Funken steigen | 68.274 | 8.010 | 2.691 |
| Eingefrorener Ritter | `RK_Eisgrab` | Funken steigen | 65.265 | 8.653 | 2.976 |
| Grabstein | `RK_Grabstein` | bewegte Teile | 21.031 | 4.697 | 1.611 |
| Sarkophag des Frostkönigs | `RK_Sarkophag` | Funken steigen | 134.040 | 10.607 | 4.051 |

### Schatz

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Frosttruhe | `RK_Truhe` | bewegte Teile | 78.090 | 4.970 | 1.294 |
| Frosttrank | `RK_Trank` | bewegte Teile | 11.074 | 1.446 | 800 |
| Heiltrank, Flakon | `RK_Beutetrank` | bewegte Teile | 9.801 | 1.586 | 890 |
| Heiltrank, Korken | `RK_Beutetrank_Korken` | – | 1.038 | 231 | 112 |
| Schatzhaufen | `RK_Schatzhaufen` | Funken steigen | 79.518 | 7.882 | 2.688 |
| Winterrolle | `RK_Zauberrolle` | Stoff weht | 13.865 | 2.152 | 1.294 |
| Goldener Winterschlüssel | `RK_KeyGold` | bewegte Teile | 8.176 | 1.519 | 800 |
| Wintermünze | `RK_Muenze` | bewegte Teile | 10.496 | 1.696 | 1.180 |

### Himmel

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Winterwolke | `RK_Wolke_1` | – | 7.488 | 1.011 | 401 |
| Winterwolke | `RK_Wolke_2` | – | 5.760 | 957 | 362 |
| Winterwolke | `RK_Wolke_3` | – | 9.216 | 1.256 | 459 |
| Winterwolke | `RK_Wolke_4` | – | 4.608 | 635 | 365 |

