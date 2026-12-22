# Glutthron · Ebene 5 in High Poly

Ersatz für jedes Modell im Höllenschlund von Runenwächter 2 (`v2/`): Drachenthron, Tore, Säulenhalle, Dämme, Schmiede, Lavafälle, Truhe und Beute, Tiere und die fünf Gegner. 80 Modelle, davon 41 mit Bewegung, zusammen 4,4 Mio. Dreiecke. Azgoroth und der Phönix samt ihren Effekten sind unverändert.

![Katalog](Katalog.jpg)

| vorher | nachher |
| --- | --- |
| ![Säulengang vorher](Bilder/gang_vorher.jpg) | ![Säulengang nachher](Bilder/gang_nachher.jpg) |
| ![Dammtor vorher](Bilder/damm_vorher.jpg) | ![Dammtor nachher](Bilder/damm_nachher.jpg) |
| ![Plattform vorher](Bilder/platt_vorher.jpg) | ![Plattform nachher](Bilder/platt_nachher.jpg) |
| ![Thron vorher](Bilder/thron_vorher.jpg) | ![Thron nachher](Bilder/thron_nachher.jpg) |
| ![Schmiede vorher](Bilder/schmiede_vorher.jpg) | ![Schmiede nachher](Bilder/schmiede_nachher.jpg) |
| ![Lavabecken vorher](Bilder/becken_vorher.jpg) | ![Lavabecken nachher](Bilder/becken_nachher.jpg) |

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Glutthron.html` öffnen.

## Inhalt

- `Modelle/`: einzelne GLB-Dateien in voller Auflösung, die Tiere und Gegner liegen in `Modelle/Kreaturen/`. Sie teilen sich die Bilder `GT_Farbe.jpg` und `GT_Relief.jpg`, die im selben Ordner liegen müssen.
- `v2/assets/`: die fertigen Spieldateien. `glutthron.glb` und `glutthron_mobil.glb` enthalten alle festen Bausteine (PC und Quest), die `_fern.bin` dazu die Dreieckslisten für die Entfernung. Kreaturen, Bodenbilder und das Lavafeld liegen im Unterordner `glutthron/`, die sechs Angriffseffekte `gt_…` unter `spells/`.
- `v2/js/`: die geänderten und neuen Skripte. `glutthron.js` baut die Ebene mit Lava, Licht und Funken, `glutgegner.js` meldet Gegner und ihre Effekte an. In `rune-player.js` und `rune-bridge.js` ändern sich wenige Zeilen (IDs mit Unterstrich, Lache nach dem Einschlag). `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: das Bauprogramm dieser Ebene. Der gemeinsame Baukasten liegt in `../werkstatt/`, der Ablauf steht dort in `ANLEITUNG.md`.
- `manifest.json`: Namen, Maße, Bewegungen, Dreiecke und Anzahl in der Ebene.

## Einbauen

Stand des Spiels: Commit `9d88c9d`. Die erste Fassung von Glutthron ist dort schon live, dieses Paket ersetzt sie. Danach `v2/js/vorrat.js` mit `tools/vorladen.cjs` neu erzeugen, weil Dateien dazukommen.

Neu gegenüber der ersten Fassung: Halle und Gänge sind deutlich heller, die Lava strahlt Wände und Boden an, Glutfugen sind ruhiger und reichen nur noch zwei Meter um die Becken. Der Unterbau der Dämme ragt nicht mehr durch den Weg. Kette des Höllenhunds und Ranken des Sonnenauges schlagen nicht mehr um. Figuren und Quest-Kit haben Fernstufen, Kobold, Hund und Golem laufen mit passender Schrittlänge. `glutkrone.glb` wird in Ebene 5 nur noch geladen, wenn das neue Kit fehlt.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren. In `v2/assets/spells/manifest.json` kommen nur die sechs Einträge `gt_…` dazu; hat das Spiel dort schon andere neue Einträge, nur diese sechs übernehmen.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** Fehlt eine Paketdatei, baut Ebene 5 die bisherige Welt aus `world5.js` und `glutkrone.glb`. Diese Datei bleibt unverändert liegen.
- **Kollision:** Laufwege, Becken und Deckungen kommen weiter aus `layout5.js`.
- **Entfernung:** Alle Bausteine wechseln in zwei Schritten auf schlankere Fassungen. Die Grenzen stehen in `GRENZEN` in `glutthron.js`.
- **Lava:** See, Becken, Fälle, Risse und Blasen lesen alle dasselbe Bild `GT_Lavafeld.jpg` (Abstand zur Schollenkante, weiches Rauschen, Strickhaut) und laufen im Shader.
- **Licht:** Fackeln, Becken, Lavafälle und Portale stehen in einer Lichtkarte, die alle Bausteine lesen. Das kostet keine zusätzlichen Lichter.

## Gegner im Spiel

Angriffsclips laufen im Spiel mit Tempo 1,2, der Treffer liegt deshalb bei Ausholzeit × 1,2. Kobold, Hund und Golem bekommen beim Laden über `gangart()` einen Laufclip mit größeren Schritten, das Tempo folgt der wirklichen Geschwindigkeit.

| Gegner | Angriffsclip | Treffer im Clip | Laufen ohne Gleiten | `runSpeed` | Effekt | Tod |
| --- | --- | --- | --- | --- | --- | --- |
| Glutkobold (`imp`) | 0,89 s | 0,50 s | 1,35 m/s | 2,4 | `gt_dreizack` | fällt am Boden |
| Höllenhund (`hound`) | 0,89 s | 0,46 s | 1,15 m/s | 2,8 | `gt_biss` | fällt am Boden |
| Magmagolem (`brute`) | 1,42 s | 0,84 s | 1,34 m/s | 1,8 | `gt_mal`, `gt_faust` | fällt am Boden |
| Glutkobra (`spitter`) | 1,35 s | 0,84 s | gleitet | 1 | `gt_natter` | sinkt am Boden zusammen |
| Sonnenauge (`watcher`) | 1,45 s | 0,96 s | schwebt | 1 | `gt_sonne` | sinkt im Clip selbst um 0,90 m; mit `lift: 0.9` liegt es genau auf dem Boden |

Jeder Gegner hat Idle, Move, Attack, Attack2, Hit und Death. Kein Angriffsclip ist länger als das Zeitfenster des Angriffs.

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel. Die Ebene hat nur eine Karte, ihr Seed ist in `layout5.js` fest. Auf einer echten Quest ist das noch nicht getestet.

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Säulengang | 71.061 | 16 | 244.704 | 33 | 111.610 | 33 |
| Dammtor | 138.908 | 26 | 902.709 | 52 | 270.081 | 52 |
| Plattform | 123.292 | 29 | 592.851 | 53 | 134.676 | 53 |
| Thron | 140.932 | 34 | 590.956 | 55 | 155.856 | 54 |
| Schmiede | 124.998 | 21 | 826.883 | 48 | 212.928 | 48 |
| Lavabecken | 152.421 | 33 | 550.458 | 60 | 166.552 | 60 |

## Alle Modelle

### Gegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Magmagolem | `MagmaBrute` | Idle, Move, Attack, Attack2, Hit, Death | 55.623 | 11.799 | 3.900 |
| Höllenhund | `HellHound` | Idle, Move, Attack, Attack2, Hit, Death | 55.528 | 11.500 | 3.800 |
| Glutkobold | `CinderImp` | Idle, Move, Attack, Attack2, Hit, Death | 55.094 | 11.500 | 4.063 |
| Glutkobra | `EmberCobra` | Idle, Move, Attack, Attack2, Hit, Death | 48.347 | 12.087 | 3.899 |
| Sonnenauge | `SolarWatcher` | Idle, Move, Attack, Attack2, Hit, Death | 48.840 | 12.210 | 3.800 |

### Kleintiere

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Feuerfalter | `fire_wing` | Idle, Fly, Death | 46.818 | 4.600 | 1.400 |
| Glutmolch | `ember_newt` | Idle, Walk, Death | 108.456 | 4.400 | 1.350 |
| Schlackenkrabbe | `cinder_crab` | Idle, Walk, Death | 71.516 | 4.599 | 1.900 |
| Aschemilan | `ash_kite` | Idle, Fly, Death | 46.566 | 5.174 | 1.600 |

### Bauten

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Ankunftstor | `GT_Ankunft` | Funken steigen | 113.787 | 18.699 | 9.274 |
| Heimtor | `GT_Heimkehr` | Funken steigen | 113.115 | 18.627 | 9.274 |
| Drachentor am Damm | `GT_DammTor` | Funken steigen | 222.515 | 32.983 | 13.404 |
| Drachenmaul über dem Lavafall | `GT_FallMaul` | – | 58.770 | 9.716 | 2.944 |
| Thron des Drachenkönigs | `GT_Thron` | Flammen flackern, Funken steigen | 357.442 | 59.548 | 16.381 |
| Lavalippe | `GT_Falllippe` | – | 49.616 | 5.142 | 560 |
| Rand des Lavabeckens | `GT_Beckenrand` | – | 72.147 | 19.105 | 1.872 |

### Schwarzes Eisen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Drachenfackel | `GT_Fackel` | Flammen flackern, Funken steigen | 29.189 | 6.913 | 2.187 |
| Feuerbecken | `GT_Becken` | Flammen flackern, Funken steigen | 62.633 | 11.037 | 3.977 |
| Drachenbanner | `GT_Banner` | Stoff weht | 36.407 | 11.424 | 6.084 |
| Schwere Kette | `GT_Kette` | bewegte Teile | 4.084 | 1.072 | 616 |
| Glutlaterne | `GT_Kaefig` | bewegte Teile | 15.102 | 3.360 | 1.808 |
| Dornenrad | `GT_Rad` | bewegte Teile | 15.216 | 8.436 | 4.588 |
| Siegelstein mit Rune | `GT_Siegel` | Funken steigen | 13.720 | 4.048 | 1.590 |
| Leuchtturm der Glut | `GT_Turm` | Flammen flackern | 79.907 | 16.281 | 4.899 |
| Dammpfosten | `GT_Pfosten` | – | 2.616 | 944 | 412 |
| Kettengeländer | `GT_Gelaender` | bewegte Teile | 3.744 | 1.040 | 624 |
| Runenring im Boden | `GT_Ringstueck` | – | 1.364 | 524 | 92 |
| Drachenschild | `GT_Schild` | – | 35.192 | 6.151 | 2.344 |
| Gehörnter Helm | `GT_Helm` | – | 10.066 | 2.064 | 795 |
| Schwert im Stein | `GT_Klinge` | – | 14.488 | 2.080 | 830 |
| Schmiedehammer | `GT_Hammer` | – | 7.134 | 1.692 | 540 |
| Amboss | `GT_Amboss` | – | 7.684 | 1.785 | 576 |
| Drachenaltar | `GT_Altar` | Flammen flackern | 82.144 | 16.734 | 4.882 |
| Glutkelch | `GT_Kelch` | Funken steigen | 15.176 | 3.292 | 955 |

### Basalt und Fels

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Säulenrand 1 | `GT_Rand1` | – | 31.882 | 3.681 | 1.169 |
| Säulenrand 2 | `GT_Rand2` | – | 30.595 | 3.390 | 1.068 |
| Säulenrand 3 | `GT_Rand3` | – | 33.081 | 3.675 | 1.117 |
| Säulenrand 4 | `GT_Rand4` | – | 30.159 | 3.704 | 1.152 |
| Säulenbündel, hoch | `GT_Buendel1` | – | 117.313 | 17.433 | 3.219 |
| Säulenbündel, breit | `GT_Buendel2` | – | 83.390 | 14.690 | 3.364 |
| Säulenbündel, klein | `GT_Buendel3` | – | 43.329 | 8.162 | 2.422 |
| Säulengruppe mit Eisenklammer | `GT_Deckung1` | – | 44.043 | 7.132 | 2.994 |
| Säulengruppe, schlank | `GT_Deckung2` | – | 42.788 | 7.148 | 3.136 |
| Gangwand, Säulen | `GT_Wand1` | – | 28.118 | 3.592 | 1.374 |
| Gangwand, gestuft | `GT_Wand2` | – | 26.680 | 3.304 | 1.380 |
| Gangwand mit Glutspalt | `GT_Wand3` | – | 28.324 | 3.692 | 1.500 |
| Gangdecke, Säulenköpfe | `GT_Decke1` | – | 13.188 | 972 | 324 |
| Gangdecke, tief | `GT_Decke2` | – | 13.440 | 972 | 324 |
| Glutfels 1 | `GT_Fels1` | – | 107.456 | 8.397 | 3.032 |
| Glutfels 2 | `GT_Fels2` | – | 115.798 | 8.878 | 3.036 |
| Glutfels 3 | `GT_Fels3` | – | 96.745 | 8.250 | 2.746 |
| Deckenzapfen, gebündelt | `GT_Zapfen1` | bewegte Teile | 46.426 | 6.624 | 527 |
| Deckenzapfen, Tropfstein | `GT_Zapfen2` | – | 8.325 | 1.110 | 217 |
| Obsidianstacheln | `GT_Stalagmit` | – | 19.481 | 2.215 | 850 |
| Glassplitter am Boden | `GT_Splitter` | – | 10.036 | 1.787 | 883 |
| Krustenscholle | `GT_Scholle` | bewegte Teile | 8.704 | 2.440 | 1.420 |
| Geborstene Platten | `GT_Truemmer` | – | 24.851 | 2.892 | 1.214 |

### Halle

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Säulenwand der Halle | `GT_Hallenwand1` | – | 139.998 | 24.979 | 1.707 |
| Säulenwand der Halle, gestuft | `GT_Hallenwand2` | – | 125.576 | 22.715 | 1.567 |
| Säulenwand der Halle, hoch | `GT_Hallenwand3` | – | 119.626 | 21.542 | 1.574 |
| Säulensockel | `GT_Sockel` | – | 43.380 | 5.382 | 210 |
| Fels des Throns | `GT_Thronfels` | – | 164.753 | 40.909 | 7.937 |
| Ankerkette | `GT_Kettenzug` | – | 6.156 | 1.520 | 912 |

### Glutgarten

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Drachenei | `GT_Ei` | Funken steigen | 65.131 | 5.840 | 1.050 |
| Rotglutdruse | `GT_Druse` | bewegte Teile | 42.483 | 7.401 | 1.244 |
| Lavalilie | `GT_Lilie` | Funken steigen | 44.563 | 5.384 | 1.174 |
| Lavageysir | `GT_Geysir` | Flammen flackern, Funken steigen | 78.952 | 7.990 | 1.698 |
| Drei Glutschlote | `GT_Schlot` | Flammen flackern, Funken steigen | 68.218 | 9.690 | 1.649 |
| Glutbaum, ausladend | `GT_Glutbaum1` | Funken steigen | 38.270 | 7.652 | 2.516 |
| Glutbaum, geborsten | `GT_Glutbaum2` | Flammen flackern, Funken steigen | 44.846 | 6.224 | 1.938 |
| Glutpilze | `GT_Glutpilz` | Funken steigen | 50.201 | 5.354 | 1.800 |
| Aschefarn | `GT_Aschefarn` | Funken steigen, Wiegt sich im Wind | 29.658 | 3.194 | 1.092 |

### Gebein und Funde

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Drachengerippe | `GT_Rippen` | Flammen flackern, Funken steigen | 97.081 | 7.364 | 2.458 |
| Gehörnter Schädel | `GT_Schaedel` | Flammen flackern | 27.872 | 5.318 | 1.348 |
| Geborstene Urne | `GT_Urne` | Funken steigen | 34.747 | 4.344 | 1.258 |

### Schatz

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Drachentruhe | `GT_Truhe` | bewegte Teile | 110.074 | 10.611 | 2.470 |
| Höllentrank | `GT_Trank_Ganz` | bewegte Teile | 10.680 | 1.538 | 666 |
| Höllenrolle | `GT_Zauberrolle` | – | 15.280 | 1.636 | 370 |
| Höllenschlüssel | `GT_KeyGold` | – | 8.304 | 1.082 | 452 |
| Höllenmünze | `GT_Muenze` | bewegte Teile | 26.852 | 1.382 | 705 |

