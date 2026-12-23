# Lebendige Welten: neue Bauten, Pflanzen, Möbel und Tiere für alle Ebenen und das Schloss

68 neue Modelle und 21 Tiere mit zusammen @MIO@ Mio. Dreiecken in voller Fassung. @ANIMIERT@ der @ANZAHL@ Modelle haben eigene Bewegungen. Dazu kommen eine neue Nebelwand, neue Warnkreise und eine neue Giftlache, damit im Kampf keine einfachen Grundformen mehr zu sehen sind.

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

@LISTE@
