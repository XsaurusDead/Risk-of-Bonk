# Bosskampf · Eichbart, Hrimgar, Morl und Kheret

Die Bosse der Ebenen 1 bis 4 für Runenwächter 2 (`v2/`) kämpfen neu: zwei Phasen, 51 Angriffe, 25 neue Bewegungen und ein eigenes Effektwerk. Dazu gehören @ANZAHL@ Modelle (die vier Bosse und die Teile ihrer Angriffe) mit zusammen @MIO@ Mio. Dreiecken.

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

@LISTE@
