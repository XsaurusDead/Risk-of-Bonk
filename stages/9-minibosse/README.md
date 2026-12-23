# Minibosse · Grimmhauer, Hrodgrim, Veshra, Khaz-Ur und Vharok

Jede Ebene von Runenwächter 2 (`v2/`) hat jetzt einen Miniboss mit acht Angriffen, eigenem Lager und reicher Beute. Dazu gehören 20 Modelle (die fünf Minibosse, ihre Geschosse und die Dinge in ihren Lagern) mit zusammen 1,7 Mio. Dreiecken.

![Fünf Minibosse im Kampf](Bilder/uebersicht.jpg)

![Katalog](Katalog.jpg)

Filme aus dem laufenden Kampf: `Bilder/film_grimmhauer.mp4`, `film_hrodgrim.mp4`, `film_veshra.mp4`, `film_khazur.mp4`, `film_vharok.mp4`.

## So läuft ein Kampf

- **Eine Phase, acht Angriffe.** Kein Strich im Lebensbalken, der Rahmen ist silbern und kleiner als bei den Bossen.
- **Der Auftritt:** Wer näher kommt, wird angebrüllt und bekommt eine kurze Ansage, dann beginnt der Kampf.
- **Jeder Angriff kündigt sich an.** Die Gefahrenfläche leuchtet auf dem Boden und füllt sich bis zum Einschlag. Im Mittel greift ein Miniboss alle 2,3 bis 2,9 Sekunden an.
- **Wer wegläuft,** wird nur bis zu einer Grenze verfolgt. Danach kehrt der Miniboss in sein Lager zurück und heilt sich.
- **Beute:** drei Haufen Münzen, eine Zauberrolle mit besserer Chance, ein Heiltrank und ein Manatrank. Gerufene Diener vergehen mit ihm.
- **Betäuben, Fesseln und Wegstoßen** wirken nicht, wie bei den Bossen.

| Miniboss | Ort | Angriffe |
| --- | --- | --- |
| Grimmhauer, der Dornenkeiler | Ebene 1, Schlammsuhle neben einem Weg | Hauer, Dreierschlag, doppelter Sturmlauf, Erdwurf, Stampfwelle, Dornenregen, Tritt nach hinten, Wurzeln |
| Hrodgrim, der Frostriese | Ebene 2, am dritten Siegel | Keulenhieb, Stampfen, Eiswurf, Dreierschlag, Wirbel, Eisbahnen, drei Eisringe mit Eiszapfen, Sprung |
| Veshra, die Kristallwitwe | Ebene 3, Kristallnest auf dem Hauptweg | Biss, Beinstiche, Sprung, klebrige Netze, Kristallsalve, Kristalladern, Brut, Trommeln mit Steinschlag |
| Khaz-Ur, der Sandgolem | Ebene 4, in der Pyramide | Hieb, Stampfen, Dreierschlag, Faustwurf, Wirbel, Sonnenstrahl, Sturmlauf, Wände aus dem Boden |
| Vharok, der Glutritter | Ebene 5, Duellplatz vor dem Tor | Hieb, Dreierschlag, Flammenbögen, Sprung, Wirbel mit Glutkugeln, brennende Furche, Feuerregen, Glutkugeln |

Rennt Grimmhauer beim Sturmlauf gegen einen Baum, ist er gut zwei Sekunden benommen: der beste Moment zum Angreifen.

## Inhalt

- `v2/js/minibosse.js` (neu): die fünf Kampfpläne, Werte, Aussehen und die Teile der Lager. Neue Angriffe sind hier je eine Zeile.
- `v2/js/bosskampf.js`, `bosswerk.js`, `sim.js`, `view.js`: neue Bausteine (Flammenbogen, Netzfeld, Furche, benommen), Geschosse, Beute, Lebensbalken und ein feiner Lichtsaum um die Figuren, damit sie sich vom Hintergrund abheben.
- `v2/js/layout1.js`, `layout3.js`, `layout5.js`: Suhle, Kristallnest und Duellplatz. Die Lager haben eigene Zufallszahlen, der Rest jeder Karte bleibt gleich.
- `v2/assets/bosswerk*.glb` und `.bin`: der gemeinsame Bausatz mit 15 neuen Teilen.
- `v2/assets/<stage>/`: die fünf Figuren mit ihren Bewegungen, dazu neu gebildete Fernstufen.
- `Modelle/`: die neuen Teile einzeln in voller Auflösung. Die fünf Minibosse sind Verweise auf die Ordner der Ebenen.
- `Quelle/`: baut die Modelle, der Baukasten liegt in `../werkstatt/`, Atlas und Hilfen in `../8-bosskampf/Quelle/`.

## Einbauen

Der Patch setzt auf dem Paket Bosskampf auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, dann Bosskampf).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Die Dateiliste zum Vorladen neu erzeugen (`tools/vorladen.cjs`), denn es gibt neue Figuren.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neu ist `v2/js/minibosse.js`.

- **Alle Spieler einer Runde brauchen dieselbe Fassung,** weil sich Karten und Kampflogik ändern.
- **Fehlt eine Figur,** springt eine andere Gestalt der Ebene ein. Fehlt `bosswerk.glb`, laufen die Kämpfe ohne Stacheln und Brocken weiter.
- **Zum Prüfen:** `sim.enemies.find(e => e.def.mini).kampf.nur = 'sturm'` legt einen Miniboss auf einen Angriff fest, `sim.bwLog = (id) => console.log(id)` schreibt jeden Angriff mit.

## Geprüft

- Alle 40 Angriffe einzeln im Spiel ausgelöst, Bild für Bild angesehen, Treffer zur angekündigten Zeit.
- Je Miniboss ein ganzer Kampf: Anschleichen, Auftritt, 40 Sekunden Kampf, Weglaufen mit Rückkehr und Heilung, Sieg mit Beute. Keine Fehler.
- Lagerplätze über viele Zufallskarten: Suhle in 40 von 40, Kristallnest in 59 von 60. Findet das Nest keinen Platz, entfällt der Miniboss in dieser Karte.
- Ebene 1, 2, 3, 4, 5 und wieder 1 mit Rückkehr ins Schloss: keine Fehler, der Speicher pendelt sich ein.
- Ohne die neuen Dateien gestartet: Ersatzgestalt erscheint, Kampf und Beute laufen.
- Quest-Fassung im Kampf: 107.000 bis 210.000 Dreiecke in den Ebenen 1 bis 4, bis 103 Aufrufe. In der großen Halle der Ebene 5 sind es 417.000 bis 445.000, über alle acht Angriffe gemessen, bis 96 Aufrufe. Die Halle allein liegt schon bei rund 428.000.
- Benommenheit des Keilers: in sechs von sechs Läufen gegen einen Baum oder Fels ausgelöst, gut zwei Sekunden lang.
- Beute mit freigeschalteten Zaubern: Zauberrolle, dreimal Münzen, Heiltrank und Mana. Ohne freigeschaltete Zauber gibt es statt der Rolle Münzen.
- Alle Dateien sind im glTF-Prüfer von Khronos fehlerfrei.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

### Miniboss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grimmhauer, der Dornenkeiler | `ThornBoar` | Idle, Move, Attack, Attack_Dreier, Attack_Sturm, Attack_Wuehlen, Attack_Stampf, Attack_Dornen, Attack_Tritt, Attack_Wurzeln, Schrei, Hit, Death | 170.683 | 15.998 | 4.799 |
| Hrodgrim, der Frostriese | `FrostGiant` | Idle, Move, Attack, Stomp, Throw, Roar, Hit, Death, Attack_Dreier, Attack_Wirbel, Attack_Spalten, Attack_Lawine, Attack_Sprung | 89.416 | 19.499 | 6.000 |
| Veshra, die Kristallwitwe | `CrystalWidow` | Idle, Move, Attack, Attack_Stich, Attack_Sprung, Attack_Netz, Attack_Salve, Attack_Adern, Attack_Brut, Attack_Trommel, Schrei, Hit, Death | 119.987 | 17.500 | 5.000 |
| Khaz-Ur, der Sandgolem | `SandGolem` | Idle, Move, Attack, Stomp, Roar, Hit, Death, Attack_Dreier, Attack_Faustwurf, Attack_Wirbel, Attack_Strahl, Attack_Sturm, Attack_Graben | 77.666 | 19.420 | 5.799 |
| Vharok, der Glutritter | `EmberKnight` | Idle, Move, Hit, Death, Attack, Attack_Dreier, Attack_Flamme, Attack_Sprung, Attack_Wirbel, Attack_Sturm, Attack_Feuerregen, Attack_Faust, Schrei | 83.148 | 17.499 | 5.199 |

### Wald

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Dornengeschoss | `BW_N_Dornpfeil` | – | 1.230 | 551 | 376 |
| Schlammsuhle | `BW_N_Suhle` | – | 45.480 | 7.306 | 1.278 |
| Aufgewühlte Furche | `BW_N_Furche` | – | 52.848 | 6.421 | 866 |
| Umgewühlter Wurzelstock | `BW_N_Stumpf` | – | 13.430 | 2.927 | 999 |

### Mine

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Seidenknäuel | `BW_Z_Netzball` | – | 10.503 | 3.484 | 961 |
| Bodennetz | `BW_Z_Netz` | – | 14.232 | 3.860 | 766 |
| Kristallsplitter | `BW_Z_Splitter` | – | 550 | 444 | 309 |
| Spinneneier | `BW_Z_Ei` | – | 15.768 | 3.225 | 1.220 |
| Eingesponnener Kumpel | `BW_Z_Kokon` | – | 18.306 | 4.888 | 1.414 |
| Netz in der Kammerecke | `BW_Z_Eckennetz` | – | 5.152 | 2.023 | 760 |

### Wüste

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Steinfaust | `BW_S_Faust` | – | 299.931 | 12.787 | 2.622 |

### Hölle

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Glutkugel | `BW_G_Kugel` | – | 423.843 | 10.731 | 1.802 |
| Feuersichel | `BW_G_Sichel` | – | 3.900 | 785 | 120 |
| Glutschwert im Fels | `BW_G_Schwert` | – | 147.316 | 6.188 | 2.114 |
| Duellstele | `BW_G_Stele` | – | 121.246 | 5.321 | 1.148 |

