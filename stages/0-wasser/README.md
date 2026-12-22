# Wasser · Seen, Teich, Oase, Pfützen und Moor

Neues Wasser für Runenwächter 2 (`v2/`), Ebene 1 bis 4, dazu 20 Modelle rund ums Ufer: Seerosen, Lotus, Kois und andere Fische, Enten, Libellen, Steine, Steg und Boot. Zusammen 1,0 Mio. Dreiecke.

![Vorher und nachher](Bilder/vorher_nachher.jpg)

![Katalog](Katalog.jpg)

| vorher | nachher |
| --- | --- |
| ![Teich am Tag vorher](Bilder/teich_vorher.jpg) | ![Teich am Tag nachher](Bilder/teich_nachher.jpg) |
| ![Teich bei Nacht vorher](Bilder/nacht_vorher.jpg) | ![Teich bei Nacht nachher](Bilder/nacht_nachher.jpg) |
| ![Zugefrorener See vorher](Bilder/eis_vorher.jpg) | ![Zugefrorener See nachher](Bilder/eis_nachher.jpg) |
| ![Oase vorher](Bilder/oase_vorher.jpg) | ![Oase nachher](Bilder/oase_nachher.jpg) |

## Was das Wasser kann

- **Wellen:** 32 berechnete Bilder einer Wellenbewegung, die ohne Sprung von vorn beginnt, in zwei Größen übereinander (PC: dazu eine feine Kräuselung und sanft gehobene Oberfläche).
- **Tiefe:** Jede Ecke der Fläche kennt den Abstand zum Grund. Am Ufer ist das Wasser klar, in der Mitte satt. Der Kiesgrund bricht sich in den Wellen, und Lichtnetze tanzen darüber.
- **Spiegelung:** Die Umgebung wird einmal rundum aufgenommen (eine Seite je Bild, in der Mine wandert die Aufnahme am PC mit). Dazu spiegeln sich Sonne oder Mond und die acht nächsten Lichter.
- **Ufer:** Schaum schwappt an der Kante, der Boden daneben ist nass.
- **Ringe:** Regen, springende Fische, Enten und watende Spieler ziehen Kreise.
- **Eis:** Der See in Ebene 2 ist zugefroren. Risse reichen als Wände in die Tiefe, Luftblasen hängen in mehreren Schichten, Fischschatten ziehen darunter hindurch, und Pulverschnee weht über die Fläche. Nachts spiegelt sich das Polarlicht.
- **Leben:** Kois und Fischschwärme weichen dem Spieler aus, eine Ente führt ihre Küken, Libellen schießen von Blatt zu Blatt.

## Wo es liegt

| Ebene | Stelle |
|---|---|
| 1 Grasland | Teich mit Steg und Boot, Moorlöcher mit platzenden Blasen |
| 2 Frostschloss | zugefrorener See, darin sechs offene Löcher mit treibenden Eisschollen |
| 3 Kohlemine | Pfützen mit Tropfringen |
| 4 Wüste | Oasensee mit Lotus und Goldkois |

## Inhalt

- `v2/js/wasser.js`: das ganze Wasser samt Tieren. `Einbau/einbau.diff` zeigt alle Änderungen an den Welten.
- `v2/assets/wasser/`: `wellen.jpg` (Neigung und Lichtnetz), `grund.jpg` (Kiesgrund) und `eis.jpg` (Risse, Blasen, Reif). `v2/assets/wasser.glb` und `wasser_mobil.glb` enthalten die Modelle.
- `Modelle/`: einzelne GLB-Dateien in voller Auflösung mit Bewegungen.
- `Quelle/wellen.py` und `Quelle/eis.py`: rechnen die Texturen. Die übrigen Dateien bauen die Modelle, der Baukasten liegt in `../werkstatt/`.

## Einbauen

Stand des Spiels: Commit `a6dafa2` auf `main` (Paket Morgenhain ist dort schon eingebaut).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen.

- **Gelände:** Der Teich in Ebene 1 bekommt ebene Ufer und Buchten, die Oase in Ebene 4 eine Mulde von bis zu 0,8 m. Das ändert `layout1.js` und `layout4.js`; alle Spieler einer Runde brauchen deshalb dieselbe Fassung.
- **Fehlt eine Datei,** zeichnet das Spiel das bisherige Wasser, ohne `eis.jpg` das bisherige Eis.
- **Überflüssig wird** `sonnenfeuer/SZ_Oasensee.glb`, solange `wasser/wellen.jpg` geladen ist.

## Leistung

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Teich am Tag, Ufer | 681.560 | 58 | 892.670 | 89 | 264.527 | 80 |
| Teich am Tag, von oben | 1.166.659 | 101 | 1.390.153 | 132 | 535.876 | 123 |
| Teich bei Nacht, Ufer | 571.768 | 62 | 823.330 | 87 | 261.191 | 76 |
| Teich bei Nacht, von oben | 1.114.828 | 107 | 1.378.860 | 132 | 493.850 | 121 |
| Eissee, offenes Loch | 309.193 | 35 | 338.093 | 48 | 232.699 | 48 |
| Eissee, Überblick | 515.743 | 60 | 555.115 | 81 | 351.719 | 81 |
| Oase, Ufer | 387.817 | 37 | 499.692 | 46 | 263.049 | 44 |
| Oase, nah | 306.338 | 51 | 418.213 | 60 | 207.380 | 58 |

Auf einer echten Quest ist das Wasser noch nicht getestet.

## Alle Modelle

### Seerosen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Seerosenblätter | `WA_Seerose_1` | bewegte Teile | 23.080 | 2.538 | 375 |
| Seerose mit offener Blüte | `WA_Seerose_2` | bewegte Teile | 53.784 | 6.330 | 837 |
| Seerose mit Knospe | `WA_Seerose_3` | bewegte Teile | 24.734 | 2.582 | 396 |
| Blaue Nachtblüte | `WA_Seerose_Blau` | Funken steigen | 51.660 | 5.997 | 784 |
| Rosa Lotus | `WA_Lotus_Rosa` | bewegte Teile | 56.880 | 5.172 | 880 |

### Fische

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Koi, rot und weiß | `WA_Koi_Rot` | bewegte Teile | 50.256 | 2.737 | 476 |
| Goldkoi | `WA_Koi_Gold` | bewegte Teile | 50.256 | 2.737 | 476 |
| Tancho-Koi, weiß mit rotem Fleck | `WA_Koi_Weiss` | bewegte Teile | 50.256 | 2.737 | 476 |
| Silberfischlein | `WA_Fischlein` | bewegte Teile | 41.744 | 1.640 | 244 |
| Eisfisch | `WA_Eisfisch` | bewegte Teile | 49.680 | 2.850 | 535 |
| Blinder Höhlenfisch | `WA_Hoehlenfisch` | bewegte Teile | 47.264 | 2.838 | 527 |

### Tiere am Wasser

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Schillernde Libelle | `WA_Libelle` | bewegte Teile | 21.292 | 2.344 | 216 |
| Stockente (Erpel) | `WA_Ente` | bewegte Teile | 54.064 | 4.793 | 506 |
| Entlein | `WA_Entlein` | bewegte Teile | 60.358 | 4.390 | 496 |

### Ufer

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Ufersteine mit Moos | `WA_Ufersteine_1` | Wiegt sich im Wind | 92.767 | 5.981 | 1.072 |
| Steinband am Ufer | `WA_Ufersteine_2` | Wiegt sich im Wind | 130.556 | 7.191 | 1.132 |
| Treibholz mit jungem Trieb | `WA_Treibholz` | bewegte Teile | 11.629 | 2.653 | 359 |
| Schilf mit Rohrkolben | `WA_Rohrkolben_Gruppe` | Wiegt sich im Wind | 38.890 | 8.360 | 564 |
| Holzsteg mit Laterne | `WA_Steg` | Wiegt sich im Wind | 51.528 | 7.304 | 1.213 |
| Ruderboot | `WA_Boot` | bewegte Teile | 48.842 | 4.525 | 909 |

