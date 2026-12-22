# Morgenhain · Ebene 1 in High Poly

Ersatz für jedes Modell im Offenen Grasland von Runenwächter 2 (`v2/`): Bäume, Gräser, Blumen, Häuser, Ruinen, Felsen, Fallen, Truhe und Beute, Tiere, Gegner und den Waldriesen. 193 Modelle, davon 130 mit Bewegung, zusammen 7,4 Mio. Dreiecke.

![Katalog](Katalog.jpg)

| vorher | nachher |
| --- | --- |
| ![Dorf vorher](Bilder/dorf_vorher.jpg) | ![Dorf nachher](Bilder/dorf_nachher.jpg) |
| ![Portaltor vorher](Bilder/tor_vorher.jpg) | ![Portaltor nachher](Bilder/tor_nachher.jpg) |
| ![Startweg vorher](Bilder/start_vorher.jpg) | ![Startweg nachher](Bilder/start_nachher.jpg) |
| ![Lager im Wald vorher](Bilder/wald_vorher.jpg) | ![Lager im Wald nachher](Bilder/wald_nachher.jpg) |
| ![Dorf bei Nacht vorher](Bilder/nacht_vorher.jpg) | ![Dorf bei Nacht nachher](Bilder/nacht_nachher.jpg) |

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

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Startweg | 607.416 | 106 | 1.164.601 | 98 | 566.665 | 94 |
| Dorf | 384.126 | 72 | 1.137.582 | 78 | 391.815 | 72 |
| Lager im Wald | 228.120 | 69 | 672.542 | 65 | 232.742 | 63 |
| Portaltor | 157.419 | 68 | 747.434 | 55 | 240.544 | 52 |
| Teich | 280.610 | 69 | 669.736 | 59 | 249.188 | 55 |
| Blick auf den Boden | 68.489 | 43 | 310.052 | 49 | 90.771 | 44 |

## Alle Modelle

### Endgegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Waldriese | `ForestGiant` | Idle, Move, Attack, Attack_Sprung, Attack_Wurf, Schrei, Hit, Death | 95.922 | 23.986 | 7.500 |

### Gegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Dornenwolf | `BriarWolf` | Idle, Move, Attack, Attack2, Hit, Death | 103.044 | 11.451 | 3.399 |
| Dornenspinne | `BrambleSpider` | Idle, Move, Attack, Hit, Death | 137.826 | 11.000 | 3.300 |
| Pilzfechter | `SporeDuelist` | Idle, Move, Attack, Attack2, Hit, Death | 103.464 | 11.496 | 3.399 |
| Dornenschütze | `ThornScout` | Idle, Move, Attack, Hit, Death | 103.444 | 11.495 | 3.399 |
| Waldgeist | `GroveSpirit` | Idle, Move, Attack, Hit, Death | 103.478 | 11.498 | 3.400 |

### Tiere

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Hirsch | `stag` | Idle, Walk, Death, Gallop, Eating | 80.784 | 8.976 | 2.700 |
| Reh | `deer` | Idle, Walk, Death, Gallop, Eating | 67.282 | 7.476 | 2.399 |
| Fuchs | `fox` | Idle, Walk, Death, Gallop | 62.712 | 6.968 | 2.199 |
| Laubfrosch | `frog` | Idle, Walk, Death, Jump | 72.583 | 6.500 | 2.200 |

### Kleintiere

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Himmelsschwalbe | `sky_swallow` | Idle, Fly, Death | 73.568 | 4.598 | 1.400 |
| Blaufalter | `blue_wing` | Idle, Fly, Death | 70.294 | 4.398 | 1.300 |
| Marienkäfer | `ladybug` | Idle, Walk, Death | 73.029 | 4.200 | 1.300 |
| Glühkäfer | `glowfly` | Idle, Fly, Death | 67.168 | 4.198 | 1.300 |

### Bäume

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Weideneiche | `MH_Oak` | Wiegt sich im Wind | 77.968 | 9.853 | 2.184 |
| Lichtbirke | `MH_Birch` | Wiegt sich im Wind | 82.370 | 9.908 | 2.096 |
| Blütenkirsche | `MH_Cherry` | Wiegt sich im Wind | 95.325 | 12.137 | 2.630 |
| Knorrige Linde | `MH_CommonTree_2` | Wiegt sich im Wind | 73.829 | 8.781 | 1.813 |
| Schlanke Esche | `MH_CommonTree_4` | Wiegt sich im Wind | 56.463 | 6.893 | 1.465 |
| Hainbuche | `MH_CommonTree_5` | Wiegt sich im Wind | 61.637 | 7.439 | 1.568 |
| Feuerbirke | `MH_Birch_2` | Wiegt sich im Wind | 104.251 | 12.353 | 2.530 |
| Mondblauer Wolkenbaum | `MH_TallThick_1` | Wiegt sich im Wind | 134.335 | 15.711 | 3.145 |
| Geneigter Wolkenbaum | `MH_TallThick_3` | Wiegt sich im Wind | 128.564 | 14.821 | 2.937 |
| Drehahorn, vom Wind geneigt | `MH_TwistedTree_1` | Wiegt sich im Wind | 129.663 | 15.089 | 3.025 |
| Drehahorn, hochgewachsen | `MH_TwistedTree_2` | Wiegt sich im Wind | 128.655 | 14.928 | 2.973 |
| Silbertanne | `MH_Pine` | Wiegt sich im Wind | 17.308 | 2.842 | 780 |
| Bergkiefer | `MH_Pine_2` | Wiegt sich im Wind | 10.428 | 1.736 | 496 |
| Hohe Bergkiefer | `MH_Pine_4` | Wiegt sich im Wind | 12.188 | 1.936 | 576 |
| Schiefe Bergkiefer | `MH_Pine_5` | Wiegt sich im Wind | 11.628 | 1.956 | 576 |
| Trauerkiefer, uralt | `MH_GiantPine_1` | Wiegt sich im Wind | 45.684 | 4.316 | 1.410 |
| Trauerkiefer, breit | `MH_GiantPine_3` | Wiegt sich im Wind | 36.948 | 3.658 | 1.060 |
| Gebrochener Baum | `MH_Dead` | – | 7.508 | 2.032 | 1.086 |
| Verkohlter Baum, ausladend | `MH_DeadTree_2` | – | 7.704 | 1.804 | 1.152 |
| Verkohlte Kiefer | `MH_DeadTree_3` | – | 8.424 | 1.948 | 1.512 |

### Büsche

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Goldregen-Busch | `MH_Bloom` | Wiegt sich im Wind | 63.421 | 6.880 | 1.405 |
| Rosendorn | `MH_Briar` | Wiegt sich im Wind | 56.942 | 5.982 | 1.393 |
| Tannengrüne Hecke | `MH_Hedge` | Wiegt sich im Wind | 61.940 | 6.492 | 1.408 |
| Fliederbusch | `MH_Bush_Common_Flowers` | Wiegt sich im Wind | 50.499 | 5.297 | 1.159 |
| Großer Waldbusch | `MH_Bush_Large` | Wiegt sich im Wind | 60.957 | 6.732 | 1.303 |
| Wilde Säulenranke | `MH_Bush_Long_2` | Wiegt sich im Wind | 20.820 | 2.772 | 576 |
| Geschnittene Würfelhecke | `MH_Bush2x2` | Wiegt sich im Wind | 51.648 | 5.500 | 1.028 |
| Kleine Polsterhecke | `MH_BushRound` | Wiegt sich im Wind | 27.416 | 2.892 | 524 |
| Alter Baumstumpf | `MH_Stump` | Wiegt sich im Wind | 5.696 | 659 | 168 |

### Gräser

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Wiesenbüschel | `MH_Grass` | Wiegt sich im Wind | 1.792 | 480 | 60 |
| Sauergras | `MH_Sedge` | Wiegt sich im Wind | 1.568 | 440 | 60 |
| Blauschwingel | `MH_Fescue` | Wiegt sich im Wind | 2.520 | 600 | 72 |
| Schilf mit Rohrkolben | `MH_Reed` | Wiegt sich im Wind | 3.520 | 970 | 406 |
| Goldweizen | `MH_Wheat` | Wiegt sich im Wind | 8.008 | 840 | 80 |
| Roter Wildweizen | `MH_Grass_Wheat` | Wiegt sich im Wind | 9.464 | 896 | 80 |
| Breitblattgras | `MH_Grass_Wide_Tall` | Wiegt sich im Wind | 728 | 280 | 48 |
| Goldenes Federgras | `MH_Grass_Wispy_Tall` | Wiegt sich im Wind | 1.344 | 440 | 60 |

### Blumen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Sternblume | `MH_Star` | Wiegt sich im Wind | 1.080 | 214 | 92 |
| Sternblume, Gruppe | `MH_StarGroup` | Wiegt sich im Wind | 6.480 | 1.284 | 552 |
| Feuermohn | `MH_Poppy` | Wiegt sich im Wind | 936 | 190 | 80 |
| Feuermohn, Gruppe | `MH_PoppyGroup` | Wiegt sich im Wind | 5.616 | 1.140 | 480 |
| Himmelslein | `MH_Flax` | Wiegt sich im Wind | 840 | 174 | 72 |
| Himmelslein, Gruppe | `MH_FlaxGroup` | Wiegt sich im Wind | 5.040 | 1.044 | 432 |
| Fliederdolde | `MH_Flower_2_Single` | Wiegt sich im Wind | 2.424 | 460 | 208 |
| Fliederdolden, Gruppe | `MH_Flower_2_Group` | Wiegt sich im Wind | 7.272 | 1.380 | 624 |
| Goldkerze | `MH_Flower_4_Single` | Wiegt sich im Wind | 1.800 | 324 | 136 |
| Goldkerzen, Gruppe | `MH_Flower_4_Group` | Wiegt sich im Wind | 5.400 | 972 | 408 |
| Feuerkresse | `MH_Flower_6` | Wiegt sich im Wind | 4.992 | 1.368 | 624 |
| Feuerkresse, breit | `MH_Flower_6_2` | Wiegt sich im Wind | 6.240 | 1.710 | 780 |

### Stauden

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Riesenklee | `MH_Clover_1` | Wiegt sich im Wind | 1.296 | 612 | 216 |
| Riesenklee, dicht | `MH_Clover_2` | Wiegt sich im Wind | 1.728 | 816 | 288 |
| Flammenagave | `MH_Plant_1` | Wiegt sich im Wind | 520 | 312 | 104 |
| Große Flammenagave | `MH_Plant_1_Big` | Wiegt sich im Wind | 1.160 | 696 | 232 |
| Feuerbromelie | `MH_Plant_6` | Wiegt sich im Wind | 720 | 432 | 144 |
| Saphirkerze | `MH_Plant_2` | Wiegt sich im Wind | 1.376 | 808 | 272 |
| Bernsteinblatt | `MH_Plant_3` | Wiegt sich im Wind | 2.496 | 1.144 | 416 |
| Herzblattstaude | `MH_Plant_5` | Wiegt sich im Wind | 1.512 | 700 | 252 |
| Veilchenteppich | `MH_Plant_7_Big` | Wiegt sich im Wind | 2.560 | 1.280 | 576 |
| Rankfarn | `MH_Fern` | Wiegt sich im Wind | 3.520 | 896 | 416 |
| Goldfarn | `MH_Fern_2` | Wiegt sich im Wind | 3.328 | 896 | 416 |

### Pilze

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Fliegenpilze | `MH_Amanita` | Wiegt sich im Wind | 7.886 | 2.260 | 1.137 |
| Graukappen | `MH_Mushroom_Common` | – | 10.380 | 2.200 | 705 |
| Honigkappen | `MH_Mushroom_RedCap` | – | 11.380 | 2.580 | 825 |
| Schwefelporling | `MH_Mushroom_Laetiporus` | – | 5.100 | 450 | 90 |
| Fliederseitling | `MH_Mushroom_Oyster` | – | 8.820 | 1.022 | 266 |

### Dorf

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Langhaus mit rotem Dach | `MH_HouseA` | bewegte Teile | 363.212 | 63.942 | 12.498 |
| Haus mit blaugrünem Dach | `MH_HouseB` | bewegte Teile | 310.866 | 56.346 | 10.818 |
| Kleines Haus mit grünem Dach | `MH_HouseC` | bewegte Teile | 227.996 | 37.704 | 9.118 |
| Wunschbrunnen | `MH_Well` | bewegte Teile | 86.990 | 21.083 | 4.454 |
| Wegweiser | `MH_Sign` | Wiegt sich im Wind | 6.300 | 796 | 382 |
| Koppelzaun | `MH_Fence` | – | 8.440 | 236 | 84 |
| Holzbank | `MH_Bench` | – | 14.052 | 412 | 156 |
| Dorflaterne | `MH_Lantern` | Wiegt sich im Wind | 5.094 | 1.278 | 804 |
| Marktstand | `MH_StallEmpty` | Stoff weht | 50.052 | 3.796 | 742 |
| Fahrender Marktstand | `MH_StallCartEmpty` | Stoff weht | 52.372 | 4.486 | 1.320 |
| Leiterwagen | `MH_PropWagon` | – | 52.628 | 3.635 | 1.085 |
| Zerbrochener Karren | `MH_Cart` | Wiegt sich im Wind | 31.312 | 2.499 | 733 |
| Kürbis | `MH_Kuerbis_1` | – | 9.278 | 3.412 | 846 |
| Kürbis, flach | `MH_Kuerbis_2` | – | 7.874 | 2.884 | 714 |
| Kürbis, hoch | `MH_Kuerbis_3` | – | 9.980 | 3.700 | 890 |
| Wäschepfosten | `MH_Waeschepfosten` | Wiegt sich im Wind | 10.042 | 1.627 | 552 |
| Wäscheseil | `MH_Leine` | – | 7.320 | 895 | 445 |
| Leinenhemd auf der Leine | `MH_Waesche_Hemd` | bewegte Teile | 36.256 | 3.570 | 972 |
| Arbeitshose auf der Leine | `MH_Waesche_Hose` | bewegte Teile | 28.008 | 2.887 | 794 |
| Sommerkleid auf der Leine | `MH_Waesche_Kleid` | bewegte Teile | 37.696 | 3.865 | 1.122 |
| Flickendecke auf der Leine | `MH_Waesche_Decke` | bewegte Teile | 56.960 | 4.257 | 1.104 |
| Gestreiftes Tuch auf der Leine | `MH_Waesche_Tuch_1` | bewegte Teile | 33.370 | 2.539 | 636 |
| Kariertes Tuch auf der Leine | `MH_Waesche_Tuch_2` | bewegte Teile | 30.320 | 2.068 | 488 |
| Grünes Tuch auf der Leine | `MH_Waesche_Tuch_3` | bewegte Teile | 30.510 | 2.405 | 600 |
| Wollsocken auf der Leine | `MH_Waesche_Socken` | bewegte Teile | 6.848 | 1.720 | 514 |

### Handwerk

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Amboss auf Holzklotz | `MH_AnvilLog` | – | 12.372 | 2.135 | 658 |
| Schleifstein | `MH_Whetstone` | bewegte Teile | 15.690 | 1.607 | 444 |
| Waffenständer | `MH_WeaponStand` | – | 13.840 | 1.851 | 432 |
| Übungspuppe | `MH_Dummy` | bewegte Teile | 15.567 | 2.120 | 833 |
| Bärenfalle, gespannt | `MH_BearTrapOpen` | – | 4.912 | 1.334 | 616 |
| Bärenfalle, zugeschnappt | `MH_BearTrapClosed` | – | 4.912 | 1.334 | 616 |
| Holzfälleraxt | `MH_AxeBronze` | – | 1.276 | 629 | 176 |

### Vorräte

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Apfelfass | `MH_BarrelApples` | – | 19.702 | 4.398 | 1.636 |
| Fasslager | `MH_BarrelHolder` | – | 25.124 | 8.393 | 2.412 |
| Holzeimer | `MH_BucketWooden_1` | – | 2.508 | 464 | 366 |
| Zinneimer | `MH_BucketMetal` | – | 2.736 | 796 | 314 |
| Erntekiste, leer | `MH_FarmCrateEmpty` | – | 12.148 | 1.448 | 257 |
| Erntekiste mit Äpfeln | `MH_FarmCrateApple` | – | 36.576 | 4.209 | 1.791 |
| Erntekiste mit Möhren | `MH_FarmCrateCarrot` | – | 22.052 | 3.609 | 1.223 |
| Seilrolle | `MH_Rope_2` | – | 3.400 | 757 | 286 |
| Kettenrolle | `MH_ChainCoil` | – | 18.816 | 3.858 | 1.036 |
| Bauchiger Krug, zerbrochen | `MH_Pot1Broken` | – | 17.591 | 1.119 | 297 |
| Vorratskrug | `MH_Pot2` | – | 22.560 | 1.227 | 240 |
| Vorratskrug, zerbrochen | `MH_Pot2Broken` | – | 17.372 | 969 | 224 |
| Topfboden, zerbrochen | `MH_Pot3Broken` | – | 17.492 | 1.069 | 286 |
| Wandbrett | `MH_ShelfSimple` | – | 1.684 | 510 | 84 |
| Kleines Fläschchen | `MH_SmallBottle` | – | 1.584 | 423 | 124 |

### Ruinen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Alter Schädel | `MH_Skull` | – | 2.600 | 2.506 | 149 |
| Wandfackel | `MH_TorchMetal` | – | 5.730 | 1.521 | 684 |
| Wandbanner | `MH_FlagWall2` | Stoff weht | 18.856 | 1.874 | 403 |
| Kerzengruppe | `MH_Candles_1` | Flammen flackern | 9.660 | 3.276 | 696 |
| Großer Kerzenkreis | `MH_Candles_2` | Flammen flackern | 14.490 | 4.958 | 1.098 |
| Turmdach | `MH_RoofTowerRoundTiles` | – | 74.388 | 7.883 | 2.256 |
| Vernageltes Spitztor | `MH_DoorsGothicArchCovered` | Wiegt sich im Wind | 9.322 | 1.722 | 342 |
| Ruinenmauer | `MH_Wall` | Wiegt sich im Wind | 41.218 | 5.959 | 1.379 |
| Ruinenmauer, ausgebrochen | `MH_WallBroken` | Wiegt sich im Wind | 32.056 | 4.672 | 1.071 |
| Ruinenmauer mit Durchbruch | `MH_WallHole` | Wiegt sich im Wind | 28.676 | 4.839 | 1.085 |
| Halbe Ruinenmauer | `MH_WallHalf` | – | 22.022 | 3.399 | 825 |
| Mauerrest, dick | `MH_WallDoubleBroken` | – | 17.628 | 2.080 | 456 |
| Dicke Ruinenmauer mit Durchbruch | `MH_WallDoubleHole` | Wiegt sich im Wind | 42.808 | 5.586 | 1.274 |
| Spitzbogen-Durchgang | `MH_WallArchGothic` | – | 57.434 | 11.808 | 3.730 |
| Überwachsener Rundbogen | `MH_WallArchRoundOvergrown` | Wiegt sich im Wind | 66.480 | 13.444 | 3.921 |
| Mauerstein, einzeln | `MH_Brick` | – | 4.336 | 875 | 174 |
| Mauersteine, verstreut | `MH_Bricks` | Wiegt sich im Wind | 12.328 | 2.781 | 539 |
| Bodenplatten, groß | `MH_FloorSquareLarge` | Wiegt sich im Wind | 11.306 | 1.307 | 440 |
| Bodenplatten, klein | `MH_FloorSquares` | Wiegt sich im Wind | 30.220 | 4.574 | 1.607 |
| Bodenplatten mit Raute | `MH_FloorDiamond` | Wiegt sich im Wind | 31.574 | 4.834 | 1.720 |
| Turmmauer, Bruchstein | `MH_WallUnevenBrickStraight` | – | 19.408 | 2.735 | 1.253 |
| Turmmauer mit Rundbogenfenster | `MH_WallUnevenBrickWindowThinRound` | – | 29.472 | 4.575 | 2.049 |
| Turmmauer mit Rundbogentür | `MH_WallUnevenBrickDoorRound` | – | 24.390 | 4.021 | 1.760 |
| Türrahmen aus Sandstein | `MH_DoorFrameRoundBrick` | – | 29.504 | 6.121 | 1.336 |
| Gedrungene Säule | `MH_ColumnRoundShort` | Wiegt sich im Wind | 10.760 | 2.272 | 498 |
| Fuchsstatue | `MH_StatueFox` | Wiegt sich im Wind | 55.580 | 12.274 | 2.762 |
| Hirschstatue | `MH_StatueStag` | Wiegt sich im Wind | 59.580 | 13.036 | 2.964 |
| Runentor mit Kristall | `MH_Menhir` | Funken steigen, Wiegt sich im Wind | 47.254 | 15.746 | 3.606 |

### Architektur

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Boden, Zwischendecke und Leiter der Wachtürme | `MH_Turmausbau` | – | 127.944 | 6.016 | 1.199 |
| Hausfundament groß | `MH_Sockel_A` | – | 197.734 | 14.263 | 2.432 |
| Hausfundament quadratisch | `MH_Sockel_B` | – | 166.812 | 11.645 | 2.061 |
| Hausfundament schmal | `MH_Sockel_C` | – | 134.652 | 9.783 | 1.708 |
| Turmfundament | `MH_Sockel_Turm` | – | 108.216 | 8.277 | 1.305 |

### Felsen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Moosfels | `MH_Moss` | Wiegt sich im Wind | 93.459 | 7.004 | 2.854 |
| Schieferfels | `MH_Slate` | Wiegt sich im Wind | 81.899 | 6.294 | 2.428 |
| Felsnadel | `MH_Crag` | Wiegt sich im Wind | 94.612 | 7.949 | 3.125 |
| Feuersteinfels | `MH_Flint` | Wiegt sich im Wind | 82.435 | 6.681 | 2.504 |
| Findling | `MH_Rock_Medium_2` | – | 21.511 | 1.606 | 780 |
| Findling mit Trabanten | `MH_Rock_Medium_4` | – | 97.221 | 7.290 | 2.912 |
| Kiesel | `MH_Pebble` | – | 7.190 | 1.352 | 324 |
| Pflasterstein | `MH_Pebble_Square_1` | – | 3.340 | 710 | 228 |
| Trittstein | `MH_Path` | Wiegt sich im Wind | 10.728 | 1.608 | 465 |
| Rundes Trittpflaster | `MH_RockPath_Round_Small_2` | Wiegt sich im Wind | 35.848 | 5.366 | 1.254 |
| Rundes Trittpflaster, breit | `MH_RockPath_Round_Wide` | Wiegt sich im Wind | 53.554 | 8.985 | 2.886 |
| Eckiges Trittpflaster | `MH_RockPath_Square_Small_1` | Wiegt sich im Wind | 17.844 | 2.754 | 640 |
| Eckiges Trittpflaster, versetzt | `MH_RockPath_Square_Small_2` | Wiegt sich im Wind | 17.954 | 2.712 | 622 |
| Eckiges Trittpflaster, breit | `MH_RockPath_Square_Wide` | Wiegt sich im Wind | 35.732 | 6.158 | 1.968 |

### Fallen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Wespennest | `MH_Wespennest` | bewegte Teile | 30.772 | 9.776 | 1.453 |
| Trittplatte der Pfeilfalle | `MH_Trittplatte` | – | 25.400 | 3.298 | 195 |
| Rahmen der Trittplatte | `MH_Trittplatte_Rahmen` | Wiegt sich im Wind | 16.224 | 2.826 | 721 |
| Schlitz der Pfeilfalle | `MH_Pfeilschlitz` | – | 2.070 | 154 | 106 |

### Lager

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Großes Lagerfeuer | `MH_Lagerfeuer` | Funken steigen | 52.050 | 9.571 | 1.898 |
| Fahnenstange | `MH_Stange` | Wiegt sich im Wind | 9.498 | 2.516 | 994 |

### Angriffe

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Felsbrocken des Waldriesen | `MH_Felsbrocken` | Wiegt sich im Wind | 19.392 | 2.759 | 744 |
| Giftdorn des Dornenspähers | `MH_Giftdorn` | bewegte Teile | 2.552 | 719 | 370 |
| Pfeil der Pfeilfalle | `MH_Fallenpfeil` | – | 1.256 | 533 | 328 |

### Schatz

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Schatztruhe | `MH_Truhe` | bewegte Teile | 56.596 | 6.689 | 1.658 |
| Heiltrank | `MH_Trank_Ganz` | bewegte Teile | 8.648 | 1.282 | 715 |
| Zauberrolle | `MH_Zauberrolle` | – | 10.386 | 876 | 492 |
| Goldener Schlüssel | `MH_KeyGold` | – | 5.220 | 1.388 | 668 |
| Goldmünze | `MH_Muenze` | bewegte Teile | 7.584 | 1.232 | 820 |

### Himmel

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Vogel am Himmel | `MH_Vogel` | bewegte Teile | 2.808 | 522 | 236 |
| Schmetterling | `MH_Falter` | bewegte Teile | 24.900 | 1.230 | 462 |
| Quellwolke, breit | `MH_Wolke_1` | – | 28.436 | 3.398 | 900 |
| Quellwolke, hoch | `MH_Wolke_2` | – | 19.362 | 3.400 | 900 |
| Wolkenbank | `MH_Wolke_3` | – | 30.000 | 3.398 | 898 |
| Wölkchen | `MH_Wolke_4` | – | 22.086 | 3.398 | 900 |

