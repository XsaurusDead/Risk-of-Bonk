# Lebendige Welten: neue Bauten, Pflanzen, Möbel und Tiere für alle Ebenen und das Schloss

68 neue Modelle und 21 Tiere mit zusammen 5,2 Mio. Dreiecken in voller Fassung. 86 der 89 Modelle haben eigene Bewegungen. Dazu kommen eine neue Nebelwand, neue Warnkreise und eine neue Giftlache, damit im Kampf keine einfachen Grundformen mehr zu sehen sind.

![Alle 89 Modelle](Katalog.jpg)

Film aus dem laufenden Spiel, zwei Kamerafahrten je Welt: `Bilder/film_lebendige_welten.mp4`.

## Was dazukommt

- **Ebene 1:** Windmühle, Wichtelhaus im Pilz, Heißluftballon, Obstgarten, Trauerweiden mit Schaukel, Bienenkörbe, Heu, Vogelscheuche, Blumenwagen, Picknick, Kaninchenbau, Vogelhäuser, Feenpilze, Sonnenblumen, Lavendel und Pusteblumen. Dazu Schafe, Hühner, Hasen, Igel und ein Waldkauz.
- **Ebene 2:** Iglu, Blockhütte, Schneemann, Lichtertanne, Schneeburg, Eisschwan, Totempfahl, Nordlichtbäume und Schneeglöckchen. Dazu Pinguine mit Küken, Robben, Mammutkälber, Schneehasen und Schneeeulen.
- **Ebene 3:** sieben kleine Seitengrotten im Fels, jede mit einem Thema: Riesenkristalle, Pilzgarten, Schmelzofen, Sinterbecken, Edelsteinbaum, Fossilienwand, Wasserrad oder Grubenlok. Dazu Maulwürfe mit Grubenhelm und Fledermäuse.
- **Ebene 4:** drei Arten Kakteen, Drachenbäume, Wüstenblüten, Steppenroller, gestrandetes Schiff, versunkene Riesenhand, Windspiel, Teeplatz und Töpferscheibe. Dazu Reitkamele, Erdmännchen, Geckos und Ibisse.
- **Ebene 5:** Seelenorgel, Höllenglocke, Drachenbrunnen, Drachennest, Glut-Stundenglas, Knochenbäume, Lavakakteen, Obsidianrosen, Dornenranken, Glutglöckchen und Basaltinseln im Lavasee. Dazu Phönixküken und Lavaschildkröten.
- **Schloss:** Standuhr, Harfe, Zauberschach, Schaukelstuhl mit Strickzeug, Teetisch, Aquarium, Alraunen, Besen, Grammophon und vier Blumenampeln. Eine Katze streift durch die Halle, eine Eule sitzt auf der Standuhr.
- **Kampf:** Die Nebelwand besteht aus quellenden Schwaden in der Farbe der Ebene. Warnkreise des Endbosses und die Giftlache der Gegner nutzen die Bodenzeichen aus dem Bosskampf. Lockere Tropfsteine haben gezackte Risse in der Decke.

## Inhalt

- `v2/js/lebensplan.js` (neu): verteilt alles auf der Karte. Gleicher Seed ergibt die gleiche Verteilung, bei allen Mitspielern.
- `v2/js/lebenswelt.js` (neu): lädt Bausätze und Tiere und steuert die Tiere (`makeTier`, `belebe`).
- `v2/js/level1.js` bis `level5.js`, `layout3.js`, `world1.js`, `world3.js`, `glutthron.js`, `morgenhain.js`, `hd.js`, `mondschloss.js`, `hub.js`, `main.js`, `view.js`, `bosswerk.js`, `vorrat.js`: Anschluss daran.
- `v2/assets/lebenswelt/`: `w0` bis `w5` je für PC und Quest (`_mobil`) samt Fernstufen, dazu je Tier zwei Dateien. Die Bausätze haben keine eigenen Bilder, sie nutzen die Stoffe des jeweiligen Hauptbausatzes.
- `v2/assets/morgenhain_mobil_fern.bin` und `v2/assets/creatures/azgoroth_mobil_fern.bin`: leichtere Fernstufen für die Quest.
- `Modelle/`: Einzelmodelle in voller Fassung. `Quelle/<welt>/`: baut die Modelle mit dem Baukasten der jeweiligen Stage.

## Einbauen

Der Patch setzt auf dem Paket Schatzkammer auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse, Endboss, Sternenwerk, Weltenkarte, Runenmagier, Zauberwerk, Zauberstäbe, Schatzkammer).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ist schon neu erzeugt. Nur wenn du seitdem andere Modelle ergänzt hast, `node tools/vorladen.cjs` noch einmal laufen lassen.

- **Spielregeln unverändert:** Große Stücke haben Kollision, Kleines und Tiere nicht. Tiere lassen sich nicht angreifen, erschrecken aber vor Zaubern.
- **Mitspieler:** Bauten und Pflanzen stehen bei allen gleich. Die Wege der Tiere rechnet jede Brille für sich, sie können abweichen.
- **Fehlt eine Datei,** erscheint das Ding nicht, das Spiel läuft weiter.
- **Neues Tier:** Datei unter `assets/lebenswelt/`, Eintrag in `LEBENSTIERE` und `ART` in `lebenswelt.js`, Platz in `lebensplan.js`.
- **Neuer Platz im Schloss:** Liste `NEU` in `hub.js`.

## Gemessen

| | Quest ohne | Quest mit | PC ohne | PC mit |
| --- | --- | --- | --- | --- |
| Ebene 1 | 422.000 | 438.000 | 1.662.000 | 1.809.000 |
| Ebene 2 | 301.000 | 326.000 | 795.000 | 809.000 |
| Ebene 3 | 151.000 | 161.000 | 560.000 | 625.000 |
| Ebene 4 | 246.000 | 287.000 | 916.000 | 986.000 |
| Ebene 5 | 386.000 | 418.000 | 1.253.000 | 1.420.000 |
| Schloss | 329.000 | 340.000 | 1.153.000 | 1.182.000 |

Dreiecke je Bild. Zeichenaufrufe auf der Quest: höchstens 135 in den Ebenen und 163 im Schloss, vorher 134 und 162. Die Quest-Werte der Ebene 1 enthalten schon die leichteren Fernstufen aus diesem Paket.

Jeweils der höchste Wert aus vier Blickrichtungen an mehreren Punkten, gleiche Karte ohne und mit den neuen Modellen.

## Geprüft

- Alle fünf Ebenen und das Schloss, PC und Quest-Fassung, ohne Fehlermeldung und ohne fehlende Datei.
- Alle Modelle und Tiere im laufenden Spiel angesehen. Kein Tierpaar steht ineinander.
- Karte aus gleichem Seed zweimal gebildet: gleiche Plätze.
- Ohne den Ordner `lebenswelt` läuft das Spiel weiter, die neuen Dinge fehlen dann.
- Patch auf einer frischen Kopie eingespielt: Ergebnis gleicht der geprüften Fassung Datei für Datei.
- Alle Modelldateien mit dem glTF-Prüfer: keine Fehler.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten. Am PC liegt Ebene 1 über dem Richtwert von 1,2 Mio. Dreiecken, das war auch vorher so.

## Alle Modelle

### Mondschloss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Bibliothekseule | `schlosseule` | Idle, Eating, Walk, Run, Strecken | 68.810 | 7.648 | 2.299 |
| Schlosskatze | `schlosskatze` | Idle, Eating, Walk, Run, Putzen, Strecken, Schlafen | 67.482 | 7.498 | 2.400 |
| Zauberschach | `MO_Zauberschach` | bewegte Teile | 78.566 | 13.906 | 4.993 |
| Selbstspielende Harfe | `MO_Harfe` | bewegte Teile | 10.932 | 4.014 | 1.312 |
| Schwebendes Teeservice | `MO_Teeservice` | bewegte Teile | 10.568 | 4.278 | 2.119 |
| Mondaquarium | `MO_Aquarium` | bewegte Teile | 22.132 | 6.548 | 2.272 |
| Sternen-Grammophon | `MO_Grammophon` | bewegte Teile | 12.480 | 3.329 | 1.531 |
| Alraunentöpfe | `MO_Alraunen` | bewegte Teile | 13.462 | 4.582 | 1.788 |
| Schaukelstuhl mit Strickzeug | `MO_Schaukelstuhl` | bewegte Teile | 13.054 | 4.798 | 1.512 |
| Mondphasen-Standuhr | `MO_Standuhr` | bewegte Teile | 18.102 | 5.860 | 2.248 |
| Fegender Zauberbesen | `MO_Besen` | bewegte Teile | 6.080 | 2.124 | 920 |
| Hängende Blumenampel | `MO_Blumenampel` | bewegte Teile | 29.706 | 3.992 | 1.270 |

### Offenes Grasland

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Igel | `igel` | Idle, Eating, Walk, Run | 74.124 | 6.999 | 3.000 |
| Huhn | `huhn` | Idle, Eating, Walk, Run | 67.877 | 7.542 | 2.200 |
| Hase | `hase` | Idle, Eating, Walk, Run, Aufrichten | 58.464 | 6.496 | 2.100 |
| Schaf | `schaf` | Idle, Eating, Walk, Run | 83.071 | 9.232 | 2.600 |
| Waldkauz | `waldkauz` | Idle, Eating, Walk, Run, Strecken | 67.491 | 7.499 | 2.299 |
| Windmühle | `MH_Windmuehle` | bewegte Teile | 514.368 | 65.181 | 10.692 |
| Wichtelhaus im Pilz | `MH_Pilzhaus` | bewegte Teile | 41.049 | 9.490 | 4.023 |
| Bienenkörbe | `MH_Bienenkoerbe` | bewegte Teile | 46.064 | 13.248 | 3.832 |
| Vogelscheuche | `MH_Vogelscheuche` | bewegte Teile | 24.560 | 5.582 | 2.052 |
| Heuballen | `MH_Heuballen` | bewegte Teile | 7.312 | 2.576 | 1.120 |
| Heuhaufen mit Gabel | `MH_Heuhaufen` | bewegte Teile | 9.680 | 2.036 | 637 |
| Vogelhaus | `MH_Vogelhaus` | bewegte Teile | 12.682 | 2.504 | 1.046 |
| Trauerweide mit Schaukel | `MH_Trauerweide` | bewegte Teile | 109.559 | 13.438 | 3.031 |
| Apfelbaum mit Leiter | `MH_Apfelbaum` | bewegte Teile | 125.283 | 19.484 | 4.777 |
| Sonnenblumen | `MH_Sonnenblumen` | bewegte Teile | 18.732 | 4.788 | 672 |
| Pusteblumen | `MH_Pusteblumen` | bewegte Teile | 5.110 | 1.742 | 832 |
| Lavendel | `MH_Lavendel` | bewegte Teile | 16.744 | 2.624 | 528 |
| Leuchtende Feenpilze | `MH_Feenpilze` | bewegte Teile | 23.210 | 6.958 | 2.800 |
| Kaninchenbau | `MH_Kaninchenbau` | bewegte Teile | 23.261 | 7.827 | 2.816 |
| Rast auf der Wiese | `MH_Picknick` | bewegte Teile | 28.306 | 8.889 | 2.620 |
| Alter Wagen voller Blumen | `MH_Blumenwagen` | bewegte Teile | 100.790 | 10.260 | 3.260 |
| Heißluftballon | `MH_Ballon` | bewegte Teile | 23.378 | 7.159 | 3.416 |

### Frostschloss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Pinguinküken | `pinguinkueken` | Idle, Eating, Walk, Run, Freude | 58.500 | 6.500 | 2.000 |
| Kaiserpinguin | `pinguin` | Idle, Eating, Walk, Run, Freude | 58.482 | 6.498 | 1.999 |
| Robbe | `robbe` | Idle, Eating, Walk, Run, Klatschen | 62.195 | 6.911 | 2.100 |
| Schneeeule | `schneeeule` | Idle, Eating, Walk, Run, Strecken | 67.482 | 7.498 | 2.300 |
| Mammutkalb | `mammut` | Idle, Eating, Walk, Run, Troeten | 87.900 | 9.767 | 2.899 |
| Schneehase | `schneehase` | Idle, Eating, Walk, Run, Aufrichten | 58.464 | 6.496 | 2.100 |
| Iglu mit Licht | `RK_Iglu` | bewegte Teile | 195.613 | 23.452 | 4.648 |
| Winkender Schneemann | `RK_Schneemann` | bewegte Teile | 12.860 | 4.952 | 2.230 |
| Verschneite Blockhütte | `RK_Blockhuette` | bewegte Teile | 276.528 | 29.042 | 6.420 |
| Geschmückte Lichtertanne | `RK_Schmucktanne` | bewegte Teile | 42.828 | 8.614 | 2.636 |
| Schneeburg | `RK_Schneeburg` | bewegte Teile | 159.600 | 18.856 | 3.480 |
| Eisskulptur Schwan | `RK_Eisschwan` | bewegte Teile | 11.054 | 8.656 | 1.628 |
| Totempfahl der Nordleute | `RK_Totempfahl` | bewegte Teile | 23.934 | 11.152 | 4.039 |
| Schneeglöckchen | `RK_Schneegloeckchen` | bewegte Teile | 4.910 | 1.564 | 540 |
| Nordlichtbaum | `RK_Nordlichtbaum` | bewegte Teile | 17.964 | 7.680 | 1.906 |

### Kohlemine

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Fledermaus | `hoehlenflatterer` | Idle, Fly, Strecken | 53.568 | 5.952 | 1.800 |
| Maulwurf mit Grubenhelm | `maulwurf` | Idle, Eating, Walk, Run, Graben | 58.491 | 6.499 | 2.000 |
| Kanarienkäfig | `EH_Kanarienkaefig` | bewegte Teile | 34.849 | 3.629 | 2.644 |
| Riesenkristalle | `EH_Riesenkristalle` | bewegte Teile | 51.584 | 3.618 | 1.960 |
| Pilzgarten der Kobolde | `EH_Pilzgarten` | bewegte Teile | 43.120 | 4.936 | 2.279 |
| Grubenwasserrad | `EH_Wasserrad` | bewegte Teile | 98.518 | 6.502 | 3.565 |
| Schmelzofen | `EH_Schmelzofen` | bewegte Teile | 145.572 | 20.574 | 4.457 |
| Fossilienwand | `EH_Fossilienwand` | bewegte Teile | 71.954 | 8.936 | 3.804 |
| Grubenlok | `EH_Grubenlok` | bewegte Teile | 53.150 | 6.761 | 3.365 |
| Sinterbecken | `EH_Sinterbecken` | bewegte Teile | 27.789 | 5.402 | 2.227 |
| Edelsteinbaum | `EH_Edelsteinbaum` | bewegte Teile | 25.449 | 11.224 | 3.162 |
| Koboldtür | `EH_Koboldtuer` | bewegte Teile | 61.173 | 5.585 | 3.258 |

### Versunkene Wüste

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Erdmännchen | `erdmaennchen` | Idle, Eating, Walk, Run, Wachen | 57.852 | 6.428 | 2.000 |
| Reitkamel | `kamel` | Idle, Eating, Walk, Run, Roehren | 80.559 | 8.952 | 2.799 |
| Leopardgecko | `gecko` | Idle, Eating, Walk, Run, Winken | 49.421 | 5.492 | 1.700 |
| Heiliger Ibis | `ibis` | Idle, Eating, Walk, Run, Strecken | 58.473 | 6.497 | 1.999 |
| Riesenkaktus | `DG_Saguaro` | bewegte Teile | 38.082 | 4.706 | 1.158 |
| Kugelkakteen | `DG_Kugelkakteen` | bewegte Teile | 48.348 | 5.976 | 1.792 |
| Feigenkaktus | `DG_Feigenkaktus` | – | 44.400 | 6.980 | 1.646 |
| Drachenbaum | `DG_Drachenbaum` | bewegte Teile | 19.944 | 4.056 | 972 |
| Wüstenblüten | `DG_Bluetenteppich` | bewegte Teile | 35.512 | 3.640 | 682 |
| Steppenroller | `DG_Steppenroller` | – | 11.424 | 3.168 | 768 |
| Gestrandetes Wüstenschiff | `DG_Wuestenschiff` | bewegte Teile | 90.180 | 9.556 | 3.196 |
| Versunkene Riesenhand | `DG_Riesenhand` | bewegte Teile | 17.428 | 15.440 | 2.946 |
| Windspiel der Karawane | `DG_Windspiel` | bewegte Teile | 5.960 | 2.192 | 1.124 |
| Teeplatz unter dem Sonnensegel | `DG_Teeplatz` | bewegte Teile | 48.670 | 5.872 | 2.972 |
| Töpferscheibe | `DG_Toepferei` | bewegte Teile | 73.578 | 6.424 | 2.462 |

### Höllenschlund

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Phönixküken | `phoenixkueken` | Idle, Eating, Walk, Run, Flattern | 54.000 | 6.000 | 1.900 |
| Lavaschildkröte | `lavaschildkroete` | Idle, Eating, Walk, Run, Verstecken | 71.982 | 7.998 | 2.500 |
| Obsidianrosen | `GT_Obsidianrose` | bewegte Teile | 68.546 | 14.537 | 3.517 |
| Feuerdornranke | `GT_Dornenranke` | bewegte Teile | 34.505 | 8.148 | 1.487 |
| Knochenbaum | `GT_Knochenbaum` | bewegte Teile | 70.094 | 14.450 | 4.678 |
| Lavakaktus | `GT_Lavakaktus` | bewegte Teile | 66.087 | 9.806 | 1.987 |
| Seelenorgel | `GT_Seelenorgel` | bewegte Teile | 99.148 | 15.522 | 5.934 |
| Höllenglocke | `GT_Hoellenglocke` | bewegte Teile | 43.109 | 7.400 | 2.691 |
| Drachenbrunnen | `GT_Drachenbrunnen` | bewegte Teile | 93.546 | 17.538 | 4.604 |
| Drachennest | `GT_Drachennest` | bewegte Teile | 21.522 | 6.122 | 1.374 |
| Glut-Stundenglas | `GT_Stundenglas` | bewegte Teile | 23.638 | 7.560 | 3.680 |
| Glutglöckchen | `GT_Glutgloeckchen` | bewegte Teile | 19.164 | 3.856 | 624 |
| Basaltinsel | `GT_Basaltinsel` | – | 180.928 | 11.838 | 1.250 |

