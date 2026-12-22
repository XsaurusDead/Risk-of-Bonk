# Bosskampf · Eichbart, Hrimgar, Morl und Kheret

Die Bosse der Ebenen 1 bis 4 für Runenwächter 2 (`v2/`) kämpfen neu: zwei Phasen, 51 Angriffe, 25 neue Bewegungen und ein eigenes Effektwerk. Dazu gehören 33 Modelle (die vier Bosse und die Teile ihrer Angriffe) mit zusammen 1,0 Mio. Dreiecken.

![Vier Bosse im Kampf](Bilder/uebersicht.jpg)

![Katalog](Katalog.jpg)

Filme aus dem laufenden Kampf: `Bilder/film_eichbart.mp4`, `film_hrimgar.mp4`, `film_morl.mp4`, `film_kheret.mp4`.

## So läuft ein Kampf

- **Phase 1** hat 4 oder 5 Angriffe. **Ab halbem Leben** beginnt Phase 2: 8 neue Angriffe kommen dazu, die alten bleiben, manche werden stärker (mehr Bahnen, mehr Geschosse).
- **Der Strich im Lebensbalken** sitzt genau bei der Hälfte: eine goldene Raute mit Edelstein. Beim Durchbrechen blitzt sie auf, danach glüht sie rot.
- **Der Wechsel** ist eine eigene Szene: Der Boss sammelt Kraft, ein Ring füllt sich, dann bricht alles auf. Wer zu nah steht, wird getroffen. Währenddessen ist der Boss unverwundbar.
- **Jeder Angriff kündigt sich an.** Die Gefahrenfläche liegt als leuchtendes Zeichen auf dem Boden und füllt sich bis zum Einschlag. Bodenwellen kann man überspringen, sichere Gassen sind mit hellen Pfeilen markiert.
- **Die Auswahl** richtet sich nach Abstand und Abklingzeit, derselbe Angriff kommt selten zweimal hintereinander. Im Mittel greift ein Boss alle 2,5 bis 3 Sekunden an.

| Boss | Phase 1 | neu in Phase 2 |
| --- | --- | --- |
| Eichbart, der Waldriese | Hieb, Sprung, Felswurf, Wurzelstoß | Dreierschlag, Stampfwellen, Wirbel, Sturmlauf, Rankenkäfig, Sporenatem mit Pilzfeldern, Eichelhagel, Wolfsrudel |
| Hrimgar, der Frostkoloss | Hieb, Sprung, Kristallsalve, Eisbahnen, Spieße | Frostatem, Eiszapfen, Dreierschlag, Sturmlauf, Beben, Gletscherwand mit Gassen, Eiskäfig, Schneewirbel |
| Morl, der Skelett-Kumpel | Hieb, Sprung, Wirbel, Steinschlag, Wurfhacke | Totenruf, Sprengfässer mit brennendem Öl, Grubenlicht, Kristallader, Geisterloren, Doppelwirbel, Totenhände, Dreierschlag |
| Kheret, der Skarabäuskönig | Scherenhieb, Eingraben, Giftsalve, Sandwirbel, Sandstoß | Käferschwarm, Sonnenstrahl, Hornsturm, Himmelssturz, Obelisken, Sandwoge mit Gassen, einstürzende Decke, Scherentanz |

## Inhalt

- `v2/js/bosskampf.js`: der Kampf selbst (Auswahl, Bausteine wie Bahn, Kegel, Welle, Strahl, Sprung, Sturm, Wende). Läuft beim Gastgeber, alle anderen bekommen Ereignisse.
- `v2/js/bosse.js`: die vier Kampfpläne als Liste. Neue Angriffe sind hier je eine Zeile.
- `v2/js/bosswerk.js`: alle Effekte. Ein Netz für die Bodenzeichen, eines für Wellen und Wände, je eines für Wirbel, Strahlen, Atem, Hiebe, Druckwellen, Lichtsäulen und Staub.
- `v2/assets/bosswerk.glb` und `bosswerk_mobil.glb` mit Fernstufen: die Teile der Angriffe.
- `v2/assets/<stage>/`: die vier Bosse mit ihren neuen Bewegungen, dazu neu gebildete Fernstufen.
- `Modelle/`: die Teile der Angriffe einzeln in voller Auflösung. Die vier Bosse sind Verweise auf die Ordner der Ebenen.
- `Quelle/`: baut die Modelle, der Baukasten liegt in `../werkstatt/`. Die Bewegungen stehen in `../1-morgenhain/Quelle/k_kampf.py` und den gleichnamigen Dateien der anderen Ebenen.

## Einbauen

Der Patch setzt auf dem Stand mit den Paketen Glutthron, Dünenglanz, Erzherz und Reifkrone auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Die Dateiliste zum Vorladen neu erzeugen (`tools/vorladen.cjs`), denn es gibt vier neue Dateien: `bosswerk.glb`, `bosswerk_mobil.glb` und ihre `_fern.bin`.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen.

- **Alle Spieler einer Runde brauchen dieselbe Fassung,** weil sich die Kampflogik ändert.
- **Fehlt `bosswerk.glb`,** laufen die Kämpfe weiter, nur ohne Stacheln und Brocken.
- **Zum Prüfen:** `sim.boss.kampf.nur = 'sonne'` legt einen Boss auf einen Angriff fest, `sim.bwLog = (id) => console.log(id)` schreibt jeden Angriff mit.

## Geprüft

- Alle 51 Angriffe einzeln im Spiel ausgelöst, Bild für Bild angesehen, Treffer zur angekündigten Zeit.
- Je Boss 60 Sekunden je Phase gegen einen Testspieler, der nur im Kreis läuft und keiner Fläche ausweicht: 11 bis 24 Treffer in Phase 1, 37 bis 66 in Phase 2.
- Ebene 1, 2, 3, 4 und wieder 1 mit Rückkehr ins Schloss: keine Fehler, der Speicher wächst nicht an.
- Quest-Fassung im Kampf mit Eichbart: rund 150.000 Dreiecke und 85 Aufrufe. PC je nach Ebene 320.000 bis 720.000, mit Blick über das Dorf bis 910.000.
- Alle Dateien sind im glTF-Prüfer von Khronos fehlerfrei.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

### Endgegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Eichbart, der Waldriese | `ForestGiant` | Idle, Move, Attack, Attack_Sprung, Attack_Wurf, Schrei, Hit, Death, Attack_Wurzel, Attack_Dreier, Attack_Stampf, Attack_Wirbel, Attack_Sturm, Attack_Ranken, Attack_Sporen, Erwachen | 95.922 | 23.986 | 7.500 |
| Hrimgar, der Frostkoloss | `FrostColossus` | Idle, Move, Attack, Volley, Cast, Breath, Slam, Roar, Hit, Death, Triple, Charge, Pound, Glacier, Grip, Leap | 127.160 | 27.996 | 8.990 |
| Morl, der Skelett-Kumpel | `SkeletonCoalMiner` | Idle, Move, Attack, Attack_Hieb, Attack_Sprung, Attack_Wirbel, Attack_Wirbel_Raserei, Attack_Totenruf, Attack_Steinschlag, Attack_Raserei, Schrei, Hit, Death, Attack_Hackenwurf, Attack_Fasswurf, Attack_Laterne, Attack_Kristallader, Attack_Lorenpfiff, Attack_Dreier | 139.639 | 27.500 | 8.999 |
| Kheret, der Skarabäuskönig | `ScarabKing` | Idle, Move, Attack, Burrow, Volley, Whirl, Swarm, Roar, Hit, Death, Sonnenstrahl, Hornsturm, Himmelssturz, Sandstoss, Sandwoge, Scherentanz | 127.684 | 23.498 | 7.800 |

### Wald

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Dornenwurzel | `BW_N_Wurzel1` | – | 13.528 | 1.513 | 384 |
| Zwillingswurzel | `BW_N_Wurzel2` | – | 15.238 | 1.814 | 461 |
| Erdscholle | `BW_N_Brocken` | – | 7.125 | 1.425 | 322 |
| Rieseneichel | `BW_N_Eichel` | – | 7.748 | 2.256 | 811 |
| Käfigranke | `BW_N_Ranke` | – | 9.486 | 1.533 | 627 |
| Sporenpilze | `BW_N_Pilz` | – | 19.496 | 4.766 | 1.012 |

### Eis

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Eisspieß | `BW_E_Stachel1` | – | 11.442 | 1.536 | 364 |
| Eisklinge | `BW_E_Stachel2` | – | 11.309 | 1.420 | 355 |
| Eisbrocken | `BW_E_Brocken` | – | 16.125 | 1.319 | 593 |
| Stürzender Eiszapfen | `BW_E_Zapfen` | – | 6.092 | 1.555 | 466 |
| Frostkralle | `BW_E_Kralle` | – | 9.078 | 1.213 | 365 |

### Mine

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Erzspitze | `BW_Z_Stachel1` | – | 10.243 | 1.162 | 314 |
| Kristalldruse | `BW_Z_Stachel2` | – | 10.178 | 1.236 | 283 |
| Erzbrocken | `BW_Z_Brocken` | – | 20.395 | 1.557 | 662 |
| Stürzender Fels | `BW_Z_Fels` | – | 18.648 | 1.866 | 842 |
| Totenhand | `BW_Z_Hand` | – | 24.360 | 3.627 | 1.809 |
| Morls Wurfhacke | `BW_Z_Hacke` | – | 4.020 | 1.488 | 844 |
| Sprengfass | `BW_Z_Fass` | – | 6.218 | 2.394 | 905 |
| Geisterlore | `BW_Z_Lore` | – | 71.382 | 9.175 | 1.851 |

### Wüste

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Sandsteinspitze | `BW_S_Stachel1` | – | 16.052 | 2.365 | 528 |
| Lanzenstein | `BW_S_Stachel2` | – | 16.044 | 2.495 | 519 |
| Sonnenobelisk | `BW_S_Obelisk` | – | 64.237 | 5.629 | 1.432 |
| Sandsteinblock | `BW_S_Brocken` | – | 10.962 | 1.276 | 290 |
| Deckenblock | `BW_S_Block` | – | 17.311 | 2.229 | 493 |
| Sonnenscheibe | `BW_S_Sonne` | – | 4.356 | 2.158 | 1.207 |

### Glut

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Obsidianspitze | `BW_G_Stachel1` | – | 15.674 | 1.573 | 431 |
| Glutklinge | `BW_G_Stachel2` | – | 15.628 | 1.565 | 436 |
| Schlacke | `BW_G_Brocken` | – | 21.824 | 1.376 | 490 |
| Glutmeteor | `BW_G_Meteor` | – | 58.100 | 5.799 | 1.361 |

