# Mondschloss · alle Bausteine des Magierschlosses in High Poly

Ersatz für jedes Modell, das im Hub von Runenwächter 2 (`v2/`) steht: Betten, Bücherregale, Tische, Kamine, Leuchter, Banner, Pflanzen und alles, was bisher aus einfachen Quadern im Code gebaut war (Geländer, Treppen, Balken, Kuppel, Fenster, Rahmen, Fernrohr, Luftschiffe, Händler). 98 Modelle, 54 davon animiert.

![Katalog](Katalog.png)

| vorher | nachher |
| --- | --- |
| ![Halle vorher](Bilder/halle_vorher.jpg) | ![Halle nachher](Bilder/halle_nachher.jpg) |
| ![Kamin vorher](Bilder/kamin_vorher.jpg) | ![Kamin nachher](Bilder/kamin_nachher.jpg) |
| ![Zimmer vorher](Bilder/bett_vorher.jpg) | ![Zimmer nachher](Bilder/bett_nachher.jpg) |

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Mondschloss.html` öffnen.

## Inhalt

- `Modelle/`: 98 einzelne GLB-Dateien in voller Auflösung, der Händler zusätzlich als Körper und Kopf. Sie teilen sich `MO_Farbe.jpg` und `MO_Relief.jpg` (2048 × 2048), die Bilder müssen im selben Ordner liegen.
- `v2/assets/mondschloss.glb` (13,7 MB, PC) und `mondschloss_mobil.glb` (3,9 MB, Quest): alle Bausteine in einer Datei, fertig gepackt fürs Spiel.
- `v2/js/`: die fünf fertigen Skripte. `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: Bauprogramm in Python. `python3 bauen.py` baut die Einzeldateien, `--leicht --kit` dazu die Quest-Einzelteile und beide Kits im Ordner `Bau/`. Die Kits danach mit `tools/assets/glb_pack.mjs` aus dem Spiel packen. `pruef_alle.py` prüft die Geometrie.
- `manifest.json`: Namen, Maße, Clips, Dreiecke und Anzahl im Schloss.

## Einbauen

Stand des Spiels: Commit `315da4e` auf `main`.

1. `git apply Einbau/einbau.diff` im Spielordner. Ist das Spiel noch auf `315da4e`, kann man stattdessen `v2/js/` kopieren.
2. `Einbau/mondschloss.js` nach `v2/js/` und die beiden Dateien aus `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

Ursprung, Maße und Ausrichtung entsprechen dem jeweiligen alten Baustein. Fehlen die Kit-Dateien, zeigt das Spiel das bisherige Schloss.

- **Bewegung:** läuft im Shader (`rfmove.js`) über die Daten in `extras`, ohne Skelett. Neu sind die Art `tuch` (10, hängender Stoff) und eine feste Phase als 14. Wert. Die Einzeldateien bringen dieselbe Bewegung als nahtlosen Clip `Idle` mit.
- **Zusatzclips:** Portal `Oeffnen`, Leiter `Rollen`, Händler `Winken`. Sie sind nur in den Einzeldateien, das Spiel löst sie noch nicht aus.
- **Farben:** Material `MO_Farbstoff` lässt sich einfärben (Vorhänge, Banner, Sessel, Teppiche, Luftschiffe, Globusdrachen).

## Leistung

Dreiecke im Bild, gemessen im laufenden Spiel:

| Ansicht | vorher | PC neu | Quest neu | Zeichenaufrufe vorher → PC neu |
| --- | --- | --- | --- | --- |
| Halle | 209.569 | 1.590.103 | 333.549 | 134 → 138 |
| Kamin | 51.142 | 318.191 | 80.543 | 49 → 72 |
| Treppe und Regale | 74.138 | 722.218 | 150.338 | 56 → 78 |
| Laden | 49.427 | 384.974 | 91.676 | 50 → 78 |
| Zimmer | 46.389 | 421.077 | 93.826 | 54 → 73 |
| Zimmer mit Blick in die Halle | 179.658 | 1.515.958 | 305.153 | 128 → 143 |
| Empore | 227.995 | 1.952.441 | 391.130 | 137 → 140 |
| Globus | 146.328 | 1.061.922 | 229.394 | 106 → 119 |

Drei Quest-Ansichten liegen über dem Ziel von 250.000 Dreiecken aus `docs/DESIGN.md`. **Auf einer echten Brille ist das noch nicht getestet.** Ruckelt es dort, hilft ein kleinerer Wert für `LEICHT` in `Quelle/bauen.py`.

## Nicht enthalten

Weltkarte auf dem Globus, Bossfiguren im Bestiarium, Magierfiguren, Zauberstäbe, Trophäen, Gemälde, Boden- und Wandtexturen sowie die Anzeigetafeln. Sie bleiben, wie sie sind.

## Geprüft

- Geometrie aller 100 Bauteile (der Händler besteht im Kit aus Körper und Kopf) in drei Detailstufen: keine Befunde.
- Khronos glTF Validator: 0 Fehler in Einzeldateien und Kits. Hinweise nur, dass die Tangenten zur Laufzeit berechnet werden.
- Schloss in acht Ansichten auf PC- und Quest-Einstellung geladen, ohne Fehler in der Konsole; zusätzlich ohne Kit-Dateien.

## Alle Modelle

### Möbel

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Bücherregal | `MO_Bookcase_2_hub` | – | 15 | 18.156 | 7.787 | 1.203 |
| Bücherregal mit Fläschchen und Rollen | `MO_Bookcase_2_hub_B` | – | 14 | 19.742 | 8.490 | 1.350 |
| Bücherregal mit Kristall und Schädel | `MO_Bookcase_2_hub_C` | – | 15 | 19.646 | 9.452 | 1.269 |
| Bücherregal mit Glaskugel | `MO_Bookcase_2_hub_D` | – | 14 | 20.318 | 8.553 | 1.410 |
| Himmelbett mit Sternendecke | `MO_BedTwin1` | Vorhänge und Baldachin wehen leicht, Laterne pendelt | 1 | 143.154 | 45.100 | 5.421 |
| Nachttisch | `MO_NightstandShelf` | – | 1 | 16.594 | 5.072 | 1.008 |
| Zaubererschrank | `MO_Cabinet` | – | 2 | 22.210 | 5.163 | 1.477 |
| Hocker des Stabhalters | `MO_Stool` | – | 1 | 7.104 | 2.301 | 741 |
| Lesetisch | `MO_TableLarge` | – | 5 | 48.592 | 11.140 | 2.178 |
| Lesestuhl | `MO_Chair_1` | – | 13 | 9.782 | 4.117 | 1.040 |
| Ohrensessel | `MO_Sessel` | – | 7 | 36.724 | 6.211 | 1.396 |
| Thron des Händlers | `MO_D_Chair` | – | 1 | 36.050 | 14.429 | 2.226 |
| Ladentheke | `MO_Workbench` | – | 2 | 33.508 | 10.001 | 1.276 |
| Runder Sternentisch | `MO_Tisch_Rund` | – | 6 | 18.326 | 5.807 | 1.160 |
| Polsterbank | `MO_Bench` | – | 2 | 46.016 | 12.848 | 1.870 |
| Eulenpult mit Zauberbuch | `MO_BookStand` | Eine Seite blättert um, Runensterne schweben über dem Buch | 1 | 26.146 | 14.339 | 1.637 |
| Bogenregal für die Wand | `MO_ShelfArch` | – | 2 | 19.968 | 5.265 | 928 |
| Garderobe mit Zauberhut | `MO_PegRack` | Schlüsselbund und Schal schaukeln leicht | 1 | 12.414 | 4.080 | 1.636 |
| Fläschchenregal | `MO_ShelfSmallBottles` | Tinkturen leuchten, ein Kristall pulst | 1 | 31.856 | 8.508 | 2.015 |
| Eichenfass mit Zapfhahn | `MO_Barrel` | – | 3 | 5.986 | 2.989 | 775 |
| Vorratskiste | `MO_CrateWooden` | – | 3 | 7.320 | 4.416 | 721 |
| Brodelnder Zauberkessel | `MO_Cauldron` | Blasen steigen, Dampf, Kelle rührt, Glut pulst | 1 | 23.980 | 7.381 | 2.070 |
| Käfig mit Irrlicht | `MO_CageSmall` | Irrlicht schwebt und schlägt mit den Flügeln, Schaukel pendelt | 1 | 9.766 | 3.631 | 1.483 |
| Runder Kristallsockel | `MO_D_Pedestal2` | – | 8 | 21.868 | 6.641 | 1.775 |

### Kamin & Licht

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Eulenkamin | `MO_Kamin` | Kristall im Schlussstein pulst | 2 | 110.194 | 28.469 | 2.766 |
| Kaminfeuer mit Scheiten | `MO_Kaminfeuer` | Flammen züngeln, Glut pulst, Funken steigen | 2 | 9.512 | 4.211 | 1.374 |
| Handleuchter | `MO_CandleStick` | Flamme flackert | 8 | 7.054 | 2.306 | 538 |
| Dreiarmiger Leuchter | `MO_CandleStickTriple_hub` | Flammen flackern, Kristalltropfen pendeln | 7 | 16.570 | 4.848 | 843 |
| Kronenleuchter zum Stellen | `MO_CandleStickStand` | Acht flackernde Kerzen, Kristalle drehen sich | 2 | 29.412 | 9.985 | 2.090 |
| Hoher Kandelaber | `MO_MD_CandelabrumTall` | Fünf flackernde Kerzen, Kristalltropfen pendeln | 2 | 30.018 | 9.045 | 1.693 |
| Kristall-Kronleuchter | `MO_Chandelier_hub` | Sechs flackernde Kerzen, große Kristalle drehen sich, Tropfen pendeln | 2 | 55.300 | 19.209 | 2.341 |
| Sternenlaterne an der Kette | `MO_Laterne` | Schaukelt sanft an der Kette | 16 | 4.638 | 2.217 | 211 |
| Schwebender Lichterkranz | `MO_Lichterkranz` | 18 Kristalle drehen sich, zwölf Kerzen flackern; das Spiel dreht den ganzen Kranz | 1 | 96.708 | 32.760 | 5.476 |
| Kerzenstumpf | `MO_Kerzenstumpf` | Flamme flackert | – | 2.032 | 571 | 122 |

### Architektur

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Gewundene Steinsäule | `MO_ColumnRound` | – | 16 | 7.172 | 2.663 | 456 |
| Steinbogen mit Kristall-Schlussstein | `MO_ArchGothic` | Schlussstein pulst | 4 | 20.316 | 8.764 | 2.054 |
| Schlossportal | `MO_DoorsGothicArch` | Clip „Oeffnen“: beide Flügel schwingen auf | 1 | 48.136 | 24.859 | 2.804 |
| Geländerstab | `MO_Gelaenderstab` | – | 156 | 594 | 220 | 80 |
| Geländerpfosten mit Kristall | `MO_Gelaenderpfosten` | – | 58 | 1.563 | 836 | 223 |
| Handlauf (Meterstück) | `MO_Handlauf` | – | 404 | 90 | 90 | 12 |
| Treppenstufe mit rotem Läufer | `MO_Treppenstufe` | – | 52 | 1.088 | 848 | 42 |
| Geschnitzter Deckenbalken | `MO_Deckenbalken` | – | 120 | 836 | 626 | 74 |
| Kuppelrippe aus Bronze | `MO_Kuppelrippe` | – | 16 | 1.492 | 950 | 322 |
| Kuppelringe mit Sternknauf | `MO_Kuppelringe` | Stern in der Kuppelspitze dreht sich | 1 | 20.880 | 7.099 | 3.186 |
| Rundbogenfenster mit Bleistern | `MO_Fensterrahmen` | – | 4 | 18.692 | 6.930 | 1.127 |
| Bibliotheksleiter auf Rollen | `MO_Rollleiter` | Clip „Rollen“: fährt am Regal entlang | 8 | 14.352 | 3.219 | 592 |
| Wegweiser mit Laterne | `MO_Wegweiser` | Laterne schaukelt | 2 | 7.266 | 2.422 | 757 |
| Schilderrahmen mit Ranken | `MO_Schild` | – | 12 | 5.708 | 1.619 | 334 |
| Zauberspiegel | `MO_Spiegel` | Kristalle pulsen, Runensterne kreisen | 1 | 25.998 | 14.320 | 1.266 |
| Bilderrahmen: Leiste | `MO_Bilderrahmen_Leiste` | – | 40 | 48 | 48 | 20 |
| Bilderrahmen: Ecke | `MO_Bilderrahmen_Ecke` | – | 40 | 1.364 | 575 | 120 |
| Gemälderahmen | `MO_Bilderrahmen` | – | – | 6.088 | – | – |
| Sternengesims unter der Kuppel | `MO_Kuppelgesims` | – | 1 | 26.944 | 16.391 | 2.512 |
| Fachwerkpfosten | `MO_Wandpfosten` | – | 38 | 3.452 | 1.272 | 219 |
| Kaminholz im Korb | `MO_Holzscheite` | – | 1 | 1.984 | 928 | 395 |
| Goldkette für die Hängeschilder | `MO_Schilderkette` | – | 4 | 2.240 | 800 | 16 |

### Stoffe

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Schwerer Samtvorhang mit Goldstange | `MO_Vorhang` | Beide Hälften wehen, Quasten pendeln | 3 | 50.258 | 22.751 | 4.938 |
| Mondbanner | `MO_Banner1Cloth` | Weht im Luftzug | 6 | 11.550 | 5.347 | 1.560 |
| Sternenbanner | `MO_Banner2Cloth` | Weht im Luftzug | 5 | 11.736 | 5.277 | 1.386 |
| Mondbanner am Wandarm | `MO_Banner_1` | Weht im Luftzug | 1 | 20.736 | 9.289 | 1.933 |
| Sternenbanner am Wandarm | `MO_Banner_2` | Weht im Luftzug | 2 | 21.108 | 9.149 | 1.791 |
| Sternenteppich groß | `MO_Teppich_Gross` | – | 2 | 12.852 | 7.407 | 2.446 |
| Sternenteppich vor dem Kamin | `MO_Teppich_Kamin` | – | 1 | 10.400 | 6.141 | 1.834 |
| Sternenläufer | `MO_Teppich_Laeufer` | – | 3 | 9.060 | 5.158 | 1.678 |
| Runder Mondteppich | `MO_Teppich_Rund` | – | 2 | 7.932 | 5.376 | 1.502 |

### Pflanzen

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Sternkaktus | `MO_Pflanze_3` | Blüten pulsieren sanft | 1 | 37.344 | 17.562 | 1.602 |
| Bogenhanf mit Goldrand | `MO_Pflanze_4` | Blätter wiegen sich | 2 | 12.324 | 4.526 | 638 |
| Mondfarn mit Lichtknospen | `MO_Pflanze_6` | Wedel wiegen sich, Lichtknospen glühen | 3 | 18.888 | 6.560 | 1.148 |
| Monstera im Goldtopf | `MO_Pflanze_7` | Große Blätter wiegen sich | 2 | 16.552 | 11.235 | 899 |
| Kristallbäumchen | `MO_Pflanze_8` | Krone wiegt sich, Kristallblüten drehen sich | 5 | 13.798 | 6.290 | 1.400 |

### Kleinkram

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Bücherstapel mit Sternenbuch | `MO_BookStack_1` | Kleiner Stern schwebt über dem obersten Buch | 9 | 2.716 | 1.500 | 343 |
| Bücherstapel mit Lesezeichen | `MO_BookStack_2` | Seidenband weht leicht | 7 | 2.566 | 1.441 | 306 |
| Zauberbücher | `MO_BookGroupSmall_1` | – | 4 | 2.692 | 1.120 | 236 |
| Zauberbücher mit Kristallstütze | `MO_BookGroupSmall_2` | Kristall pulst | 1 | 2.300 | 1.122 | 269 |
| Zauberbücher mit Eule | `MO_BookGroupSmall_3` | – | 1 | 6.204 | 4.921 | 329 |
| Aufgeschlagenes Zauberbuch | `MO_MD_BookOpen` | Seite blättert um, Runensterne schweben darüber | 3 | 2.982 | 1.390 | 476 |
| Fliegendes Zauberbuch | `MO_Flatterbuch` | Schlägt mit den Deckeln wie mit Flügeln und zieht Sternenstaub nach | 5 | 4.046 | 2.046 | 734 |
| Versiegelte Schriftrolle | `MO_Scroll_1` | – | 6 | 2.472 | 849 | 359 |
| Offene Zauberrolle | `MO_Scroll_2` | Leuchtende Rune schwebt über dem Pergament | 2 | 4.728 | 1.582 | 684 |
| Krug mit heißem Kakao | `MO_Mug` | Dampfwölkchen steigen auf | 4 | 4.790 | 1.489 | 488 |
| Mondkelch | `MO_Chalice` | Trank glüht | 2 | 7.764 | 3.148 | 817 |
| Münzhaufen | `MO_CoinPile` | Münzen glitzern | 1 | 24.256 | 8.806 | 922 |
| Hohe Zauberflasche | `MO_Bottle_1` | Funken steigen aus dem Korken | 1 | 3.758 | 1.231 | 392 |
| Rosentrank | `MO_Potion_1` | Funken steigen auf | 2 | 3.758 | 1.254 | 419 |
| Waldtrank | `MO_Potion_2` | Funken steigen auf | 2 | 3.438 | 1.047 | 411 |
| Feuertrank | `MO_Potion_4` | Funken steigen auf | 2 | 4.078 | 1.412 | 400 |
| Drei Tinkturen | `MO_SmallBottles_1` | – | 2 | 5.486 | 1.900 | 664 |
| Schreibfeder im Tintenfass | `MO_Feder` | Feder wippt leicht | 1 | 7.236 | 2.702 | 954 |
| Schwebesand-Uhr | `MO_Sanduhr` | Sand rieselt leuchtend | 1 | 13.368 | 5.368 | 2.050 |
| Armillarsphäre | `MO_Armillar` | Ringe und Planeten kreisen um eine kleine Sonne | 1 | 17.090 | 9.710 | 1.343 |
| Stabhalter | `MO_Stabhalter` | – | 1 | 4.118 | 1.612 | 639 |

### Sternwarte

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Goldgestell der Weltkugel | `MO_Globusgestell` | Kronstern dreht sich | 1 | 23.940 | 13.230 | 1.427 |
| Himmelsglobus (Schaustück) | `MO_Himmelsglobus` | Dreht sich um die geneigte Achse | – | 31.284 | – | – |
| Mondfernrohr | `MO_Fernrohr` | Führt langsam nach, Zahnräder drehen sich | 1 | 33.514 | 8.131 | 2.157 |
| Sternenluftschiff | `MO_Luftschiff` | Propeller drehen sich, Wimpel flattern | 3 | 12.148 | 5.098 | 1.600 |
| Kleiner Globusdrache | `MO_Globusdrache` | Flügel schlagen, Schweif schlängelt | 2 | 13.312 | 10.663 | 1.362 |
| Kleiner Mond mit Kratern | `MO_Globusmond` | – | 1 | 7.392 | 3.104 | 456 |

### Figuren

| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |
| --- | --- | --- | --- | --- | --- | --- |
| Händler | `MO_Haendler` | Atmet, Kristallkugel schwebt, schaut dem Spieler nach; Clip „Winken“ | 1 | 93.764 | 36.449 | 7.226 |
