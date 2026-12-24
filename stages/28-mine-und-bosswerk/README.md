# Mine und Bosswerk: Spinnennest, Trümmer und Bossangriffe

![Quest vorher und neu](Bilder.jpg)

## Das ist neu

- **Elf Modelle neu gebaut** (PC und Quest):
  - Spinnennetz am Boden und in der Ecke: dünne, durchhängende Fäden mit Rissen, Tau und eingesponnener Beute statt dicker weißer Stäbe.
  - Kristalleier: Junge schimmern durch die Schale, ein Ei ist schon geschlüpft.
  - Kokon: Im Kokon steckt jetzt ein Kumpel mit Gesicht, Bart, Helm und Spitzhacke.
  - Trümmer aller fünf Ebenen (Erde, Eis, Stein, Sandstein, Lava), der fallende Sandsteinblock und die Glutkugel.
- **39 weitere Boss-Modelle auf der Quest und 40 am PC feiner**, neu aus den vollen Modellen verkleinert: Wurzeln, Stacheln, Eiszapfen, Meteor, Steinfaust, Finstersonne, Feuergeist, Panzerplatten und andere. Auf der Quest waren Panzerplatten und Finstersonne vorher aufgerissen, der Feuergeist hatte nur wenige grobe Federn.
- **Mine auf der Quest feiner:** Kohleflöz aus einzelnen Brocken statt Platten, Kerzen mit Wachstropfen, Laternen mit Gitter, Stützen mit Seilwicklung. Am PC kommt die feinere Grubenlampe dazu.
- Fernstufen beider Bausätze passen zu den neuen Modellen. Wegfliegende Splitter nutzen am PC jetzt auch die kleinste Stufe, das Nest bleibt aus der Ferne vollständig.

Namen, Maße, Bewegungen und Trefferflächen sind gleich geblieben.

## Einbauen

Der Patch setzt auf `main` bei `3e1beab` (Paket 26) **und Paket 27** (`27-fernsicht`) auf. Also erst Paket 27, dann dieses.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (10 Dateien, alle ersetzen gleichnamige).
2. Im Spielordner `git apply Einbau/einbau.diff` (je eine Zeile in `bosswerk.js` und `minibosse.js`, dazu `docs/ASSETS.md`).
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `v2/js/vorrat.js` ändert sich nicht.

Bausatz und `_fern.bin` gehören immer zusammen. `bosswerk.glb` hat jetzt 5,2 MB (vorher 4,4), `bosswerk_mobil.glb` 2,7 MB (vorher 1,5).

## Gemessen und geprüft

256 Blicke je Ebene, der teuerste zählt (Dreiecke / Zeichenaufrufe). Keine Fehler, keine fehlenden Dateien.

| Ebene | Quest mit Paket 27 | Quest neu | PC mit Paket 27 | PC neu |
|---|---|---|---|---|
| 1 | 504k / 148 | 504k / 148 | 1.801k / 169 | 1.795k / 166 |
| 2 | 415k / 162 | 415k / 162 | 1.039k / 186 | 1.039k / 186 |
| 3 | 260k / 91 | 377k / 100 | 1.152k / 99 | 1.243k / 99 |
| 4 | 402k / 94 | 402k / 94 | 1.175k / 99 | 1.175k / 99 |
| 5 | 355k / 56 | 355k / 56 | 1.050k / 58 | 1.056k / 58 |

Angriffe einzeln ausgelöst und angesehen: Eichbart, Hrimgar, Kheret, Hrodgrim, Veshra, Khaz-Ur, Vharok und die Sonnenfinsternis des Phönixdrachen auf der Quest-Fassung, Veshra, Khaz-Ur und Vharok auch am PC. Teuerster Blick im Kampf auf der Quest: 383k. Morl nutzt dieselben Modelle, die Angriffe wurden aber nicht einzeln durchgespielt. Auf einer echten Quest wurde nichts getestet.

Quelle: `Quelle/m_nest.py` und `Quelle/m_brocken.py` (Modelle), `Quelle/werkzeuge` (Auswahl der Verkleinerung). Vier volle Modelle über 3 MB liegen nicht bei, `werkstatt/bauen.py 28-mine-und-bosswerk` baut sie neu.
