# Zauberstäbe, Anhänger und Leuchtspuren

Alle 19 Zauberstäbe, alle 23 Anhänger und alle 9 Leuchtspuren sind neu. Jeder Stab hat eigene Mechanik, eigenes Licht und eigene Funken und reagiert auf das, was du tust. Freischaltungen, Namen und Regeln sind unverändert. Die @ANZAHL@ Modelle haben zusammen @MIO@ Mio. Dreiecke in voller Fassung.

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

@LISTE@
