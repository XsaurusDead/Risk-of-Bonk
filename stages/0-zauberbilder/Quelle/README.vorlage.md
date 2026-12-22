# Zauberbilder · die Gemälde im Magierschloss

Ersatz für alle zehn Gemälde im Hub von Runenwächter 2 (`v2/`). Jedes Bild ist jetzt ein Schaukasten: ein Fenster in eine kleine, gemalt wirkende Welt mit echter Tiefe, in der sich etwas bewegt. @ANZAHL@ Bilder, davon @ANIMIERT@ mit Bewegung, zusammen @MIO@ Mio. Dreiecke in voller Auflösung.

![Katalog](Katalog.jpg)

@BILDER@

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Zauberbilder.html` öffnen. In den Einzeldateien ist die Welt hinter dem Rahmen auf gut einen halben Meter Tiefe zusammengedrückt, damit sie als Modell handlich bleibt. Von vorn sieht sie aus wie im Spiel. Die Bewegung der Teile steckt im Clip `Idle`. Was im Spiel der Shader rechnet, fehlt dort: fließendes Wasser, Lava, Rauch, Flackern und die wandernden Sternbilder.

## Inhalt

- `Modelle/`: zehn GLB-Dateien in voller Auflösung.
- `v2/assets/zauberbilder.glb` und `zauberbilder_mobil.glb`: die Spieldateien für PC und Quest. Jedes Bild enthält darin zwei Dreieckslisten, eine für nah und eine für die Entfernung.
- `v2/js/zauberbilder.js`: Laden, Shader, Bewegung, Blick und Gruß. `Einbau/einbau.diff` zeigt alle Änderungen am Spiel.
- `Quelle/`: das Bauprogramm (`python3 bauen.py --alle --kit`), Aufbau und Stand in `BESTAND.md` und `NOTIZ.md`.
- `manifest.json`: Namen, Maße, Dreiecke.

## Einbauen

Stand des Spiels: Commit `9c75cfd` auf `main`, dort ist die erste Fassung der Bilder schon enthalten. Der Patch ändert nur `v2/js/zauberbilder.js` und zwei Stellen in `v2/js/hub.js`: Die Sichtprüfung geht an die Bilder, und die Laterne genau vor dem Bild über dem Kamin entfällt.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

Fehlt die Kit-Datei, hängen die bisherigen Gemälde an der Wand.

## So funktioniert ein Bild

- **Ein Bild ist ein Netz und ein Zeichenaufruf**, der Rahmen eingeschlossen. Der Shader verwirft alles, was neben der Öffnung liegt. Es braucht keine Maske und keinen zweiten Durchlauf, und in der Brille stimmt die Tiefe für beide Augen.
- **Porträts** atmen, blinzeln und folgen dem Spieler mit Augen und Kopf. Kommt man näher als etwa drei Meter, grüßen sie.
- **Entfernung:** Ab etwa 13 m (Quest: 6,5 m) zeichnet das Spiel nur noch eine schlichte Fassung. Bilder in Nebenräumen, die eine Wand verdeckt, werden nicht gezeichnet; die Prüfung dafür ist `verdeckt()` aus `hub.js`. Hinter dem Rücken des Spielers steht die Bewegung still.
- **Schräger Blick:** Die drei Porträts stehen in einem Raum mit Seitenwänden, die Höhlen sind rundum geschlossen. Wer dicht an der Wand steht, sieht darum keinen leeren Himmel neben der Welt.

## Leistung

@SICHT@

## Alle Bilder

@LISTE@
