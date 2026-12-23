# Zauberstäbe, Anhänger und Leuchtspuren

Alle 19 Zauberstäbe, alle 23 Anhänger und alle 9 Leuchtspuren sind neu. Jeder Stab hat eigene Mechanik, eigenes Licht und eigene Funken und reagiert auf das, was du tust. Freischaltungen, Namen und Regeln sind unverändert. Die 42 Modelle haben zusammen 1,4 Mio. Dreiecke in voller Fassung.

![Alle 51 Teile](Katalog.jpg)

Film aus der Grube, in der VR-Hand: `Bilder/film_staebe.mp4`.

## Was sich bewegt

- **Stab:** ruht, öffnet sich beim Zeichnen, lädt auf, sobald die Rune einrastet, und entlädt sich beim Wirken. Der Rosenhain blüht auf, der Donnerkeil spannt seine Elektroden, die Jadekobra richtet sich auf. Eingerastet nimmt das Licht die Farbe des Zaubers an.
- **Anhänger:** hängt an einem echten Doppelpendel und schwingt mit der Hand. Dazu kommt Eigenleben: Sand rinnt, das Herz schlägt, die Spinne läuft um ihr Knäuel.
- **Leuchtspur:** ein Band aus drei Strängen folgt der Stabspitze, in neun Ausführungen von Glut bis Silbergeflecht.
- **Siegel (neu):** Rastet eine Rune ein, zieht sie sich zu einem Siegel an der Stabspitze zusammen. Beim Wirken fliegt es voraus und zerspringt. Eine misslungene Rune zerfällt zu Staub.
- **Stabständer im Schloss:** zeigt Stab, Anhänger am Messinghaken und Leuchtspur in Bewegung. Die Tafel zeigt jedes Teil als Bild.

## Inhalt

- `v2/js/staebe.js` (neu): `Zauberstab` und `Anhaenger` mit Shader, Bewegungen, Pendel und Funken.
- `v2/js/spur.js` (neu): `Leuchtspur` mit den neun Ausführungen und dem Siegel.
- `v2/js/casting.js`, `rig.js`, `hub.js`, `hubui.js`, `main.js`, `vorrat.js`: Anschluss daran.
- `v2/assets/zauberstaebe/`: je Stab und Anhänger eine Datei für PC und eine für die Quest (`_mobil`), dazu zwei gemeinsame Texturen und die Bildtafel `Bilder.webp`.
- `Modelle/`: Einzelmodelle in voller Fassung. `Quelle/`: baut Modelle, Texturen und Dokumentation.

## Einbauen

Der Patch setzt auf dem Paket Zauberwerk auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse, Endboss, Sternenwerk, Weltenkarte, Runenmagier, Zauberwerk).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ist schon neu erzeugt. Nur wenn du seitdem andere Modelle ergänzt hast, `node tools/vorladen.cjs` noch einmal laufen lassen.

- **Geladen wird nur, was angelegt ist.** Die zehn alten Stabdateien unter `assets/staebe/` lädt das Spiel beim Start nicht mehr. Bitte trotzdem behalten: Fehlt eine neue Datei, holt es die alte.
- **Funken brauchen `assets/zauberwerk_funken.webp`** aus dem Paket Zauberwerk.
- **Neuer Stab:** in `progress.js` eintragen und eine Datei gleichen Namens unter `assets/zauberstaebe/` ablegen. Die Funken stehen in `THEMEN` in `staebe.js`.
- **Neue Leuchtspur:** Eintrag in `STILE` in `spur.js`, Schlüssel ist die `id` aus `TRAILS`.
- **Bildtafel:** Reihenfolge in `Bilder.webp` ist `WANDS`, `CHARMS`, `TRAILS`, acht je Zeile, 160 Pixel. Kommt etwas dazu, muss sie neu erzeugt werden.

## Gemessen

- Ein Stab hat auf dem PC 15.000 bis 44.000 Dreiecke, auf der Quest 3.200 bis 15.000. Mit Funken sind das drei Zeichenaufrufe, der Anhänger braucht zwei, die Leuchtspur einen, das Siegel einen weiteren.
- Ebene 1 mit Stab, Anhänger und Spur: 1,1 Mio. Dreiecke und 110 Aufrufe am PC, 316.000 und 104 in der Quest-Fassung.
- 57 Wechsel von Stab und Anhänger hintereinander hinterlassen keinen Speicher.

## Geprüft

- Runen mit Maus und mit nachgestellter VR-Hand gezeichnet, eingerastet, gewirkt und verfehlt, in den Ebenen 1 und 3 und mit der Quest-Fassung.
- Alle 19 Stäbe in allen vier Zuständen, alle Anhänger und alle Spuren im Bild angesehen.
- Ohne den Ordner `zauberstaebe` erscheinen die alten Stäbe und Anhänger, das Zeichnen läuft weiter.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

### Zauberstäbe

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Lehrlingsstab | `ZS_Lehrling` | Ruht, zeichnet, lädt auf und entlädt sich | 38.906 | 16.055 | 6.423 |
| Wurzelholz | `ZS_Wurzelholz` | Ruht, zeichnet, lädt auf und entlädt sich | 44.586 | 18.008 | 4.306 |
| Elfenbein | `ZS_Elfenbein` | Ruht, zeichnet, lädt auf und entlädt sich | 39.426 | 20.726 | 6.928 |
| Knochenstab | `ZS_Knochen` | Ruht, zeichnet, lädt auf und entlädt sich | 79.726 | 33.938 | 7.281 |
| Drachenhorn | `ZS_Drachenhorn` | Ruht, zeichnet, lädt auf und entlädt sich | 50.144 | 19.812 | 3.177 |
| Goldener Zauberstab | `ZS_Gold` | Ruht, zeichnet, lädt auf und entlädt sich | 54.354 | 31.727 | 11.302 |
| Urholz | `ZS_Urholz` | Ruht, zeichnet, lädt auf und entlädt sich | 50.248 | 19.939 | 4.457 |
| Sternenholz | `ZS_Sternenholz` | Ruht, zeichnet, lädt auf und entlädt sich | 34.516 | 16.915 | 6.550 |
| Falkenfeder | `ZS_Falkenfeder` | Ruht, zeichnet, lädt auf und entlädt sich | 77.184 | 38.889 | 9.289 |
| Eisbruch | `ZS_Eisbruch` | Ruht, zeichnet, lädt auf und entlädt sich | 33.096 | 15.405 | 6.326 |
| Feuerschwinge | `ZS_Feuerschwinge` | Ruht, zeichnet, lädt auf und entlädt sich | 59.206 | 30.054 | 8.016 |
| Donnerkeil | `ZS_Donnerkeil` | Ruht, zeichnet, lädt auf und entlädt sich | 55.956 | 29.978 | 10.526 |
| Jadekobra | `ZS_Jadekobra` | Ruht, zeichnet, lädt auf und entlädt sich | 43.930 | 22.017 | 6.891 |
| Nachtwache | `ZS_Nachtwache` | Ruht, zeichnet, lädt auf und entlädt sich | 54.326 | 27.705 | 10.887 |
| Mondweber | `ZS_Mondweber` | Ruht, zeichnet, lädt auf und entlädt sich | 48.348 | 21.970 | 7.344 |
| Kirschklang | `ZS_Kirschklang` | Ruht, zeichnet, lädt auf und entlädt sich | 90.242 | 44.204 | 14.991 |
| Rosenhain | `ZS_Rosenhain` | Ruht, zeichnet, lädt auf und entlädt sich | 60.062 | 34.331 | 9.715 |
| Flutkrone | `ZS_Flutkrone` | Ruht, zeichnet, lädt auf und entlädt sich | 69.866 | 35.454 | 9.475 |
| Sonnenwerk | `ZS_Sonnenwerk` | Ruht, zeichnet, lädt auf und entlädt sich | 100.530 | 34.675 | 12.841 |

### Anhänger

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Wolfszahn | `ZS_A_zahn` | Pendelt mit der Hand und bewegt sich selbst | 21.442 | 10.906 | 2.673 |
| Spinnenseide | `ZS_A_seide` | Pendelt mit der Hand und bewegt sich selbst | 22.408 | 10.746 | 2.951 |
| Wespenstachel | `ZS_A_stachel` | Pendelt mit der Hand und bewegt sich selbst | 10.882 | 4.405 | 1.415 |
| Natternschuppe | `ZS_A_schuppe` | Pendelt mit der Hand und bewegt sich selbst | 13.206 | 7.300 | 2.231 |
| Drachenklaue | `ZS_A_klaue` | Pendelt mit der Hand und bewegt sich selbst | 19.666 | 9.433 | 2.388 |
| Sanduhr | `ZS_A_sanduhr` | Pendelt mit der Hand und bewegt sich selbst | 20.892 | 14.418 | 4.403 |
| Unberührter Korken | `ZS_A_korken` | Pendelt mit der Hand und bewegt sich selbst | 13.930 | 8.081 | 2.388 |
| Läuferband | `ZS_A_laeufer` | Pendelt mit der Hand und bewegt sich selbst | 11.864 | 7.255 | 2.766 |
| Lebensfunke | `ZS_A_herz` | Pendelt mit der Hand und bewegt sich selbst | 8.120 | 4.940 | 2.138 |
| Schutzfeder | `ZS_A_engel` | Pendelt mit der Hand und bewegt sich selbst | 19.000 | 11.606 | 3.278 |
| Glücksmünze | `ZS_A_muenze` | Pendelt mit der Hand und bewegt sich selbst | 23.010 | 6.132 | 2.685 |
| Dietrich | `ZS_A_schluessel` | Pendelt mit der Hand und bewegt sich selbst | 14.822 | 8.451 | 3.742 |
| Kleiner Kelch | `ZS_A_kelch` | Pendelt mit der Hand und bewegt sich selbst | 22.154 | 13.096 | 4.113 |
| Schreibfeder | `ZS_A_feder` | Pendelt mit der Hand und bewegt sich selbst | 11.948 | 7.154 | 2.537 |
| Tintenfass | `ZS_A_tinte` | Pendelt mit der Hand und bewegt sich selbst | 16.612 | 9.585 | 3.028 |
| Runenstein | `ZS_A_runenstein` | Pendelt mit der Hand und bewegt sich selbst | 12.834 | 7.660 | 2.674 |
| Grubenlampe | `ZS_A_grubenlampe` | Pendelt mit der Hand und bewegt sich selbst | 17.178 | 11.139 | 3.808 |
| Feuerkristall | `ZS_A_kr_feuer` | Pendelt mit der Hand und bewegt sich selbst | 15.240 | 6.484 | 1.935 |
| Eiskristall | `ZS_A_kr_eis` | Pendelt mit der Hand und bewegt sich selbst | 9.736 | 5.812 | 2.609 |
| Sturmkristall | `ZS_A_kr_sturm` | Pendelt mit der Hand und bewegt sich selbst | 11.448 | 6.824 | 2.457 |
| Naturkristall | `ZS_A_kr_natur` | Pendelt mit der Hand und bewegt sich selbst | 9.856 | 5.416 | 1.905 |
| Schattenkristall | `ZS_A_kr_schatten` | Pendelt mit der Hand und bewegt sich selbst | 10.456 | 5.724 | 1.997 |
| Arkankristall | `ZS_A_kr_arkan` | Pendelt mit der Hand und bewegt sich selbst | 11.192 | 6.624 | 2.805 |

