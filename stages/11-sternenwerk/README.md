# Sternenwerk · die Oberfläche des Spiels

Alle Tafeln, Knöpfe, Balken und Ansagen sind jetzt echte, bewegte Körper aus Gold, Email, Glas und Edelstein. Schrift und Zeichen werden weiter gezeichnet, darum bleibt jede Tafel so lesbar und so bedienbar wie vorher. Zum Paket gehören 12 Bauteile mit zusammen 0,4 Mio. Dreiecken in voller Fassung, 5 davon mit Bewegung in der Einzeldatei.

![Katalog](Katalog.jpg)

Film aus dem laufenden Spiel: `Bilder/film_oberflaeche.mp4`.

## Vorher und nachher

| vorher | nachher |
| --- | --- |
| ![Startmenü vorher](Bilder/start_vorher.jpg) | ![Startmenü nachher](Bilder/start_nachher.jpg) |
| ![Weltenglobus vorher](Bilder/globus_vorher.jpg) | ![Weltenglobus nachher](Bilder/globus_nachher.jpg) |
| ![Zauberladen vorher](Bilder/laden_vorher.jpg) | ![Zauberladen nachher](Bilder/laden_nachher.jpg) |
| ![Einstellungen vorher](Bilder/einst_vorher.jpg) | ![Einstellungen nachher](Bilder/einst_nachher.jpg) |
| ![Armschiene und Ansage vorher](Bilder/hud_vorher.jpg) | ![Armschiene und Ansage nachher](Bilder/hud_nachher.jpg) |
| ![Lebensbalken der Bosse vorher](Bilder/balkenb_vorher.jpg) | ![Lebensbalken der Bosse nachher](Bilder/balkenb_nachher.jpg) |
| ![Lebensbalken der Minibosse vorher](Bilder/balkenm_vorher.jpg) | ![Lebensbalken der Minibosse nachher](Bilder/balkenm_nachher.jpg) |

Auf dem Handy:

![Startmenü auf dem Handy](Bilder/handy.jpg)

## Was sich ändert

| Stelle | Neu |
| --- | --- |
| Tafeln (Globus, Laden, Spiegel, Zimmer, Trophäen, Einstellungen, Karte, Funde, Mehrspieler) | Goldrahmen mit Armillarsphäre und Mondphasen, klappt beim Öffnen auf. Knöpfe heben sich beim Zeigen und sinken beim Drücken, gewählte leuchten |
| Zeiger | Kristallstern statt Lichtpunkt, springt beim Drücken |
| Armschiene | Lederstulpe mit drei Glasröhren. Die Flüssigkeit schwappt mit der Hand, bei wenig Leben schlägt das Herz |
| Ansagen | Federschwingen klappen auf und wieder zu, in der Farbe der Meldung |
| Lebensbalken | Boss mit Drachenhörnern, Krone und Phasenring bei halbem Leben, Miniboss in Silber, kleine Röhre für alle anderen. Verlorenes Leben glüht kurz nach |
| Schadenszahlen | Springen auf und fliegen zur Seite, damit sie sich nicht verdecken |
| Startmenü und Ladeanzeige | Drehendes Astrolabium, Goldrahmen, Ladebalken mit echtem Fortschritt, aufgeräumt für Handys |
| Schrift | Cinzel und Alegreya Sans liegen im Spiel. Vorher fehlten sie auf der Quest und kamen im Browser von Google |

## Inhalt

- `v2/js/sternenwerk.js` (neu): Shader, Rahmen, Knöpfe und alles, was auf Tafeln liegt.
- `v2/js/anzeigen.js` (neu): Armschiene, Ansage, Lebensbalken, Zeiger.
- `v2/js/main.js`, `ui.js`, `rig.js`, `view.js`, `fx.js`, `board.js`, `settings.js`: Anschluss daran.
- `v2/index.html`: Startmenü, Ladeanzeige und Schriften.
- `sternensiegel/`: Zeichenwerkzeug der Tafeln, Stile und der neue Ordner `werk/` mit den Bildern für das Startmenü.
- `v2/assets/sternenwerk.glb` und `sternenwerk_mobil.glb`: der Bausatz für PC und Quest.
- `v2/assets/schrift/`: fünf Schriftdateien mit ihren Lizenzen (SIL Open Font License).
- `tools/vorladen.cjs`: kennt jetzt auch Schriften und WebP.
- `Modelle/`: alle Bauteile einzeln zum Ansehen.
- `Quelle/`: baut alles, Baukasten in `../werkstatt/` und `../0-zauberbilder/Quelle/kern.py`.

## Einbauen

Der Patch setzt auf dem Paket Endboss auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse, Endboss).

1. Im Spielordner `git apply Einbau/einbau.diff`. Der Patch ändert auch `sternensiegel/` und `v2/index.html` und bringt die Bilder in `sternensiegel/werk/` mit.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren, auch den neuen Ordner `schrift/`.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `tools/vorladen.cjs` ist nicht nötig, der Bausatz wird schon im Schloss geladen.

- **`sternenwerk*.glb` nicht mit Meshopt oder gltf-transform bearbeiten.** Die Reihenfolge der Dreiecke entscheidet, was in der Ferne weggelassen wird.
- **Fehlt der Bausatz,** zeichnet das Spiel die flachen Tafeln wie bisher.
- **Neue Tafeln** brauchen nichts Besonderes: Wer die Werkzeuge aus `ui.js` benutzt, bekommt Rahmen und Knöpfe von selbst.

## Gemessen

Dreiecke und Zeichenaufrufe beim selben Blick, vorher und nachher auf dem PC, daneben die Quest-Fassung.

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Weltenglobus im Schloss | 364.834 | 94 | 431.157 | 99 | 135.087 | 96 |
| Zauberladen | 156.275 | 64 | 234.206 | 68 | 60.576 | 67 |
| Einstellungen | 156.769 | 67 | 338.351 | 75 | 75.564 | 74 |
| Boss-Balken in Ebene 1 | 259.735 | 60 | 240.484 | 59 | 123.421 | 69 |

## Geprüft

- Weltenglobus, Laden, Spiegel, Zauberstab-Auswahl, Trophäen, Zauberpult, Einstellungen, Armschiene, Ansagen, Zahlen und alle Balken im Spiel angesehen, auf PC und das Wichtigste auch mit der Quest-Fassung.
- Mit echter Maus gezeigt, gedrückt und durch das Menü geklickt, mit Bausatz und ohne: keine Fehler.
- Startmenü bei 1280 × 800 und auf Handygröße (414 × 860).
- Ein ganzer Kampf gegen den Waldriesen mit dem neuen Balken, danach fünfmal zwischen Ebene 1, Ebene 2 und Schloss gewechselt: keine Fehler, die Texturen im Speicher bleiben gleich. Je Besuch der Ebene 1 bleiben vier kleine Netze liegen, das war vorher schon so.
- Alle Einzeldateien und der Bausatz sind im glTF-Prüfer von Khronos fehlerfrei.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Bauteile

### Tafeln

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Tafelrahmen | `SW_Rahmen` | Ringe drehen sich, Ketten pendeln, ein Licht läuft um die Kehle | 276.874 | 51.191 | 8.998 |
| Knopf | `SW_Knopf` | hebt sich beim Zeigen, sinkt beim Drücken | 2.442 | 1.062 | 110 |
| Runensiegel | `SW_Siegel` | dreht sich, beim Zeigen schneller | 2.292 | 1.484 | 216 |
| Edelstein | `SW_Edelstein` | funkelt | 376 | 224 | 180 |
| Glasröhre | `SW_Roehre` | Blasen steigen, die Oberfläche schwankt | 904 | 458 | 72 |

### Anzeigen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Armschiene | `SW_Schiene` | Flüssigkeit schwappt mit der Hand, das Herz schlägt | 42.328 | 17.840 | 3.392 |
| Ansage-Schwingen | `SW_Schwingen` | klappt Feder für Feder auf und wieder zu | 40.448 | 19.582 | 3.414 |
| Zeigerstern | `SW_Zeiger` | dreht sich, springt beim Drücken | 948 | 470 | 190 |

### Lebensbalken

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Boss-Balken | `SW_Bossbalken` | Flüssigkeit schwankt bei Treffern, der Phasenring blitzt auf und glüht danach | 32.754 | 12.710 | 2.370 |
| Miniboss-Balken | `SW_Minibalken` | Flüssigkeit schwankt bei Treffern | 8.558 | 3.864 | 1.294 |
| Gegner-Balken | `SW_Kleinbalken` | Flüssigkeit schwankt bei Treffern | 514 | 228 | 94 |

### Startmenü

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Astrolabium | `SW_Emblem` | zwei Reifen und der Stern drehen sich | 20.392 | – | – |

