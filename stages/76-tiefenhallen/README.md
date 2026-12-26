# Paket 76: große Hallenteile für Ebene 3 (Auftrag 5) und fünf fertig eingerichtete Hallen

![Die neuen Teile im Spiel](Bilder.jpg)

28 neue Bausteine im eigenen Bausatz `stage3_neu` (alle mit `EH_` davor), alle mit eigener Fernfassung, fast alle in Bewegung: Der Förderkorb fährt auf und ab, Seilscheiben, Schwungräder und Zahnräder drehen sich passend zueinander, der Kran schwenkt, die Pfanne gießt, der Fallhammer schlägt, Banner wehen, Wasser und Schmelze fließen.

Dazu ein **fertiger Vorschlag für deine sechs Hallen** (`Einbau/hallen.diff`): Fünf davon sind mit den neuen Teilen eingerichtet, mit Kollision und Licht, im Spiel geprüft.

## Einbauen

1. `Einbau/v2/` kopieren (neue Dateien, Meshopt, noch ohne RWZ1).
2. `Einbau/code.diff` anwenden (passt auf main `1ea4636`): `erzherz.js` lädt den Bausatz, `dunst.js` gibt Hochofen, Kessel, Runenschmiede, Quellkopf und Gießerei weichen Rauch und Gischt, auch in den Hallen (`L.saalbauten`, nur `EH_`-Teile).
3. `Einbau/hallen.diff` anwenden (passt auf main `1ea4636`): ändert `saele3.js` und eine Zeile in `stadt3.js` (`fest`: der Fels bleibt hinter den neuen Wandstücken ruhig). Das sind deine Dateien, nimm davon, was dir gefällt. Ohne dieses Diff sieht man im Spiel nichts Neues.

Neue Dateien für Vorrat und Fassung:

- `v2/assets/stage3_neu.glb`, `v2/assets/stage3_neu_fern.bin` (PC, 7,0 MB, gepackt rund 4,3 MB)
- `v2/assets/stage3_neu_mobil.glb`, `v2/assets/stage3_neu_mobil_fern.bin` (Brille, 3,5 MB, gepackt rund 2,0 MB)

Die beiden `_fern.bin` sind absichtlich leer (8 Byte): Die Fernfassungen stecken schon im Modell.

**Rückfall:** Kommt der Bausatz nicht an, läuft die Ebene weiter. Mit `hallen.diff` fehlen dann aber die neuen Teile in den Hallen, ihre Kollision bleibt stehen, und die Konsole meldet „Baustein fehlt“ (mit gesperrter Datei geprüft).

## Was `hallen.diff` in den Hallen ändert

| Halle | Neu | Dafür weg |
|---|---|---|
| Förderhalle | `Foerderturm_Gross` (0,86) mit fahrendem Korb, `Erzbunker`, `Drehkran` (0,85) mit Last über dem Gleis, `Pumpwerk`, `Steinbrecher` (0,85) | B3_Foerderturm samt Seilrad, B3_Speicher, B3_Kran, Dampfwinde |
| Kristalldom | drei `Kristallader_Wand`, zwei `Kristallader_Boden`, vier `Kristallader_Decke` an der Kuppel, `Kristallschleife` am Eingang | beide B3_Kanzel, drei einzelne Kristalle |
| Zwergenschmiede | `Hochofen` (0,9) am Kopfende, seine Rinne läuft in deinen Lavastreifen (jetzt v = 12,2 bis 20,3), `Giesserei`, `Runenamboss`, `Zahnradwand` | mittlerer WE3_Ofen, ein Amboss, B3_Kran, eine Lore |
| Königsgruft | `Zwergentor` (0,72) quer durch die Halle, dahinter `Goldlager` (0,8) mit der Truhe, zwei `Kronleuchter` | mittlerer WE3_Koenig, hinteres Säulenpaar. Runenplatte und Lager a stehen jetzt vor dem Tor |
| Pilzsee | `Quellkopf` am Kopfende, das Becken steht im See | nichts, eine Felssäule ist versetzt |
| Geistersiedlung | unverändert | |

Noch nicht verbaut und frei für Stadt, Kammern und Königsstrecken: Viadukt (3 Teile), `Hallensaeule` mit `Hallenbogen`, `Zwergenwaechter`, `Dampfkessel`, `Geruest_Turm` mit `Geruest_Steg`, `Aufzug`, `Zwergentafel`.

- **Viadukt:** `Viadukt_Treppe`, `Viadukt_Bogen`, `Viadukt_Turm` reihen sich entlang x lückenlos: Treppe bei x = 12, Bogen bei 3, Turm bei −3, Bogen bei −9 (Maße aus der Prüfstellung).
- **Gerüst:** `Geruest_Steg` liegt mit seiner Mitte 6,1 m neben der Mitte von `Geruest_Turm`, beide Laufflächen auf 6,00 wie das Viadukt.
- **Pfeilerhalle:** `Hallensaeule` im Raster von 10 m, `Hallenbogen` genau in die Mitte dazwischen (dieselbe Höhe 0). Die Teile sind 12 m hoch, unter der Kuppel deiner Hallen passen sie bis etwa 60 % vom Rand.

## Kollision und Laufhöhen

Vorn ist immer +z, alle Maße in Metern vom Ursprung des Bausteins bei Maßstab 1. Für die verbauten Teile steht die Kollision schon in `hallen.diff`.

| Baustein | Vorschlag |
|---|---|
| `Viadukt_Bogen` | Fahrbahn y = 6,00 für \|z\| ≤ 1,55, Brüstungen bei z = ±1,75. Unten zwei Pfeiler, dazwischen 6,2 breit und 4,9 hoch frei |
| `Viadukt_Turm` | Fahrbahn y = 6,00, Durchgang \|z\| ≤ 1,45. Unten voll gesperrt (4,0 × 3,8) |
| `Viadukt_Treppe` | y = 6,00 bis x = −3, dann y = 6,00 − 0,75 · (x + 3) bis x = 5, \|z\| ≤ 1,4 |
| `Geruest_Turm` | Bühnen auf y = 3,00 und 6,00 (4 × 4), unten vier Pfosten. Die Treppen hinten sind Schmuck |
| `Geruest_Steg` | y = 6,00 für \|x\| ≤ 4, \|z\| ≤ 1,1 |
| `Aufzug` | Plattform 3 × 3, Lauffläche y = 3,175 + 2,825 · sin(2π · t / 12), t = Weltzeit in Sekunden. Vier Säulen in den Ecken |
| `Zwergentor` | Durchgang \|x\| ≤ 2,3 (6,4 hoch), Mauer daneben bis \|x\| = 6,2, davor Sockel der Wächter (\|x\| 3,9 bis 7,2, z 1,1 bis 4,0) |
| `Hallensaeule` | Kreis 1,9 |
| `Hallenbogen` | nichts, hängt ab 10,1 m |
| `Zwergenwaechter` | Rechteck 4,2 × 3,6 |
| `Dampfkessel` | Rechteck x −4,4 bis 4,4, z ±1,85 |
| `Zwergentafel` | Rechteck 6,8 × 3,1 |
| `Erzbunker` | vier Pfosten bei (±2,2, ±1,75), Lore in der Mitte als Kreis 1,15 |

## Geprüft

| Lauf | Ergebnis | Dreiecke im Blick |
|---|---|---|
| PC, alle 28 Bausteine einzeln in Ebene 3 | keine Fehler, keine 404 | |
| PC, die fünf Hallen mit `hallen.diff` | keine Fehler, keine 404 | 275k bis 806k |
| Brille, alle Bausteine einzeln | keine Fehler, keine 404 | |
| Brille, die fünf Hallen | keine Fehler, keine 404 | 109k bis 245k (Startplatz der Stadt zum Vergleich: 307k) |
| VR-Turbo, Teile in der Wächterhalle | keine Fehler, keine 404 | |
| Brille, `stage3_neu_mobil.glb` gesperrt | Ebene läuft, nur Warnungen | |
| Wege in allen sechs Hallen, zwei Seeds, Spielfigur mit 0,42 m Halbmesser vom Eingang aus | alle Truhen, Lager und Wegpunkte erreichbar | |

Nicht geprüft: die Laufhöhen auf Viadukt, Gerüst und Aufzug (gibt es im Spiel noch nicht), Koop, und auf einer echten Quest wurde nichts getestet.

## Abgelöst

Nichts. Es kann keine Datei gelöscht werden.

## Alle Bausteine

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Foerderturm_Gross` | Förderturm der Haupthalle: Stählerner Turm über dem Schacht: zwei Seilscheiben drehen sich im Takt des Korbs, der 6,6 m auf und ab fährt; Schrägstützen zum Windenhaus, Kupferdach, Laternen. 14,2 m hoch, Turm 6,2 × 5,2 m, mit Schrägstützen 11,4 m lang. Schachtkragen 0,95 m hoch, nicht begehbar | 11.4 × 5.8 m | 15.3 m | nein | 10.8k / 4.6k |
| `Hochofen` | Großer Hochofen: Achteckiger Ofen mit gekröntem Zwergengesicht, aus dessen Maul die Schmelze in ein Becken und durch eine Rinne läuft; Blasebälge atmen, Kamin glüht und raucht. 7,4 m breit, 11,6 m hoch, 9,2 m tief; Rinne endet bei z = +5,6 auf 0,45 m Höhe | 8.7 × 10.7 m | 11.4 m | nein | 30.1k / 8.0k |
| `Giesserei` | Gießerei mit Pfannenkran: Gießpfanne an einem Bock über sechs Barrenformen: Die Pfanne kippt sacht, Schmelze läuft in die Verteilrinne, fertige Goldbarren daneben. 7,2 × 4,4 m, 5,4 m hoch; Formen 0,6 m hoch | 7.6 × 3.7 m | 5.5 m | nein | 2.6k / 1.5k |
| `Drehkran` | Großer Drehkran: Säulenkran mit Gitterausleger: Der Ausleger schwenkt langsam, die Last pendelt am Haken, das Tretrad dreht sich. 10,2 m hoch, Ausleger 6,6 m nach +x (Schwenk ±24°), Sockel 3,2 × 3,2 m, Last hängt frei auf 2,3 m | 10.3 × 3.4 m | 9.8 m | nein | 4.3k / 2.2k |
| `Pumpwerk` | Balancier-Pumpwerk: Dampfmaschine mit schwingendem Balken: Kolben, Schwungrad und Pumpenstange laufen im Gleichtakt, Wasser läuft in den Trog, Ventile dampfen. 9,4 m lang, 3,8 m breit, 7,6 m hoch | 10.3 × 3.8 m | 6.7 m | nein | 7.6k / 3.4k |
| `Dampfkessel` | Großer Dampfkessel: Liegender Kessel mit Feuertür, Dampfdom, Manometern, Nietreihen und gemauertem Kamin; Feuer lodert, Handräder drehen, Ventil und Kamin dampfen. 7,6 m lang, 3,6 m breit, 9,4 m hoch (Kamin) | 8.7 × 3.6 m | 9.3 m | nein | 11.3k / 3.4k |
| `Zahnradwand` | Räderwerk an der Wand: Wandhohes Uhrwerk aus sieben ineinandergreifenden Zahnrädern in einem Steinrahmen, in der Mitte ein leuchtender Kristall. 8,2 m breit, 7,2 m hoch, 1,2 m tief; Rückseite z = 0 an die Wand | 8.2 × 1.3 m | 7.2 m | nein | 6.2k / 3.2k |
| `Steinbrecher` | Steinbrecher mit Förderband: Trichter, Brechbacken und Schwungräder; auf dem Band wandern Brocken zum Trichter der Lore. 9,6 m lang, 3,2 m breit, 5,6 m hoch; Band auf 1,5 m Höhe | 10.0 × 3.4 m | 6.0 m | nein | 6.8k / 1.7k |
| `Hallensaeule` | Pfeiler der großen Halle: Gemauerter Pfeiler mit Stufensockel, Goldbändern, Runentafeln auf allen Seiten und weitem Kapitell, zwei Laternen an Auslegern. 12,0 m hoch, Schaft 2,4 × 2,4 m, Sockel 3,4 m, Kapitell 3,8 m | 4.6 × 3.9 m | 12.0 m | nein | 13.0k / 2.9k |
| `Hallenbogen` | Bogen zwischen zwei Pfeilern: Eckiger Zwergenbogen für Pfeiler im Abstand von 10 m (Mitte zu Mitte): 7,8 m breit, Unterkante der Mitte 10,1 m, Oberkante 12,0 m, 1,5 m tief; Schlussstein mit pulsierendem Kristall, Zierband. Hängt zwischen den Kapitellen, darunter frei | 8.9 × 1.9 m | 12.0 m | nein | 7.9k / 1.9k |
| `Viadukt_Bogen` | Schienenviadukt: Bogen 8 m: Gemauerter Bogen mit Gleis, 8,0 m lang entlang x, reiht sich lückenlos. Fahrbahn auf y = 6,00, zwischen den Brüstungen 3,1 m breit, begehbar; Durchfahrt darunter 6,2 m breit, 4,9 m hoch; 3,8 m tief | 8.4 × 3.8 m | 7.7 m | ja | 16.0k / 3.7k |
| `Viadukt_Turm` | Schienenviadukt: Torturm: Starker Pfeiler mit Tor über dem Gleis, 4,0 m lang entlang x, zwischen zwei Bögen zu setzen. Fahrbahn auf y = 6,00, Durchgang 2,9 m breit, 3,9 m hoch, begehbar; vier Banner wehen, oben drehen sich zwei Zahnräder; 12,6 m hoch | 4.5 × 4.7 m | 12.6 m | ja | 29.4k / 6.4k |
| `Viadukt_Treppe` | Schienenviadukt: Ende mit Treppe: Abschluss des Viadukts: 2,0 m Fahrbahn auf y = 6,00 mit Prellbock, dann breite Treppe nach +x hinab auf den Boden. Schließt mit x = −5,0 an einen Bogen an. Begehbar: y = 6,00 bis x = −3,0, dann y = 6,00 − 0,75 · (x + 3,0) bis x = 5,0; 2,8 m breit, 10,4 m lang | 10.5 × 4.3 m | 6.9 m | ja | 9.5k / 2.0k |
| `Zwergenwaechter` | Steinerner Wächter: Riesige Statue eines Zwergenkönigs auf seinem Kriegshammer, die Augen und Runen glimmen; Runentafel am Sockel. 9,9 m hoch, Sockel 4,2 × 3,6 m | 5.6 × 4.2 m | 9.8 m | nein | 13.5k / 4.9k |
| `Zwergentor` | Tor der Zwergenhallen: Riesiges Tor mit zwei steinernen Wächtern, goldbeschlagenen Flügeln (stehen offen), laufendem Räderwerk über dem Sturz, Runen und Feuerschalen. 16 m breit, 12,8 m hoch, 5 m tief (dazu 2,6 m Flügel nach hinten). Begehbar: Durchgang 4,6 m breit, 6,4 m hoch, entlang z | 15.8 × 6.8 m | 13.2 m | ja | 50.2k / 13.4k |
| `Quellkopf` | Brunnen des Quellkopfs: Riesiger gehörnter Zwergenkopf aus Stein speit Wasser in ein achteckiges Becken mit Goldrand; Augen glimmen türkis, Ringe laufen. 6,4 m breit, 6,3 m hoch, 6,8 m tief, Rückseite an die Wand (z = −2,4). Becken 0,75 m hoch | 6.4 × 6.5 m | 6.3 m | nein | 17.2k / 5.6k |
| `Kristallader_Wand` | Kristallader in der Wand: Aufgebrochene Felswand, aus der mannshohe türkise und violette Kristalle wachsen; sie atmen, Splitter schweben. 9 m breit, 6,8 m hoch, 3,2 m tief; Rückseite z = 0 an die Wand | 10.5 × 4.1 m | 6.6 m | nein | 10.7k / 4.4k |
| `Kristallader_Decke` | Hängende Kristallkrone: Kristallbüschel an einer Felsscholle für die Hallendecke, hängt nach unten. 5,2 m breit, 5,0 m tief herab; Oberkante y = 0 an die Decke | 5.2 × 4.4 m | 5.0 m hängend | nein | 4.2k / 1.6k |
| `Kristallader_Boden` | Kristallinsel: Freistehendes Büschel riesiger Kristalle auf Felsen, dazwischen ein leuchtender Quelltümpel. 6,4 × 6,0 m, 5,2 m hoch | 6.2 × 5.3 m | 5.2 m | nein | 5.7k / 2.3k |
| `Geruest_Turm` | Gerüstturm: Holzgerüst mit zwei Bühnen und Treppenlauf, Kisten, Laterne, Flaschenzug mit pendelndem Eimer. 4,0 × 4,0 m, Bühnen begehbar auf y = 3,00 und y = 6,00 (gleiche Höhe wie das Viadukt), 8,6 m hoch. Treppen auf der Rückseite sind Schmuck; Aufstieg über Steg oder Viadukt | 4.4 × 5.6 m | 7.3 m | ja | 4.9k / 2.0k |
| `Geruest_Steg` | Hängesteg: Holzbrücke auf Seilen und Ketten, 8,0 m lang entlang x, 2,2 m breit, Lauffläche y = 6,00, passt an Gerüstturm und Viadukttreppe; begehbar. Pfosten an beiden Enden stehen auf dem Boden | 8.4 × 3.2 m | 7.7 m | ja | 3.1k / 1.4k |
| `Aufzug` | Zwergenaufzug: Offene Plattform zwischen vier Führungssäulen: fährt mit Rädern, Ketten und Gegengewicht zwischen y = 0,35 und y = 6,00. 4,4 × 4,0 m, 9,6 m hoch, Plattform 3,0 × 3,0 m. Höhe der Lauffläche zur Spielzeit t: 3,175 + 2,825 · sin(2π · t / 12) | 4.6 × 4.3 m | 9.9 m | ja | 8.1k / 3.6k |
| `Kronleuchter` | Großer Hallenleuchter: Zweistufiger Goldring mit acht Laternen und Kristallen an Ketten, dreht sich sacht. 5,2 m Durchmesser, hängt 5,0 m unter der Decke; Aufhängung y = 0 | 4.9 × 4.9 m | 5.0 m hängend | nein | 5.2k / 2.5k |
| `Zwergentafel` | Festtafel der Zwerge: Steinerne Tafel mit Goldkante, zwei Bänken und Thronsessel, gedeckt mit Krügen, Braten, Broten und brennenden Leuchtern. 7,4 × 3,6 m, Tischplatte 1,02 m, Lehne des Throns 3,1 m hoch | 6.8 × 3.1 m | 3.1 m | nein | 4.1k / 1.7k |
| `Goldlager` | Goldlager: Berg aus Münzen mit Barrenstapeln, zwei Truhen, Krone und Pokalen vor einer Runenplatte; Münzen glitzern, Edelsteine atmen. 5,4 × 4,0 m, 3,4 m hoch | 5.8 × 3.9 m | 3.4 m | nein | 7.6k / 2.3k |
| `Runenamboss` | Runenschmiede: Riesiger Amboss mit glühender Klinge, darüber ein Fallhammer im Bock, der auf und ab geht; Esse mit Feuer daneben, Funken steigen. 5,6 × 3,2 m, 5,4 m hoch | 5.3 × 2.2 m | 5.4 m | nein | 4.8k / 1.9k |
| `Kristallschleife` | Kristallschleife: Großer Schleifstein mit Wassertrog schärft einen Kristall im Greifarm; Zahnräder treiben ihn an, Splitter sprühen, Rohlinge und fertige Steine liegen bereit. 5,0 × 3,0 m, 3,9 m hoch | 5.0 × 3.2 m | 3.8 m | nein | 3.6k / 1.8k |
| `Erzbunker` | Erzbunker mit Schurre: Hölzerner Vorratsbunker auf Stelzen über einem Gleis: Erz rieselt durch die Schurre in eine Lore, die Klappe wippt. 5,2 × 4,2 m, 7,4 m hoch; Durchfahrt entlang x 2,4 m breit, 3,0 m hoch | 5.3 × 4.2 m | 7.9 m | ja | 7.3k / 1.7k |
