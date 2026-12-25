# Wiese der Ebene 1 neu, Dorf ohne Löcher in der Ferne, neue Bühnenbilder im Museum

![Vorher und neu](Bilder.jpg)

![Brille-Fassung aus 14, 28 und 30 m](Brille.jpg)

![Bühnen im Museum](Museum.jpg)

## Das ist neu

**1. Alles, was auf der Wiese steht, ist neu gebaut.** Windmühle, Pilzhaus, Heißluftballon, Blumenwagen, Bienenkörbe, Vogelscheuche, Vogelhaus, Picknick, Kaninchenbau, Feenpilze, Sonnenblumen, Heuhaufen und Heuballen, für PC und Brille getrennt gebacken. Flügel, Wetterfahne, Wimpel, Laterne und Pilze bewegen sich. Fenster leuchten nachts warm.

**2. Fehler im Dorf behoben, der gerade live ist.** Auf der Brille waren die Dächer der neuen Häuser ab etwa 15 m fleckig. Außerdem hatten viele Teile Lücken in der Ferne: Mein Bildvergleich rechnete Flächen als beidseitig sichtbar, das Spiel zeichnet sie aber nur von vorn. Beides ist behoben, und die Dächer haben jetzt eigene flache Fernplatten mit abgezeichnetem Ziegelbild. Sie bleiben auch weit weg scharf.

**3. Neue Bilder hinter den fünf Museumsbühnen.** Sie zeigen jetzt die Kampfarenen so, wie sie heute aussehen. Die Reisetafel benutzt dieselben Bilder.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `180a44d`).
2. Den Inhalt von `v2/assets/` kopieren. **Neu** sind `wiesenwerk.glb`, `wiesenwerk_mobil.glb`, die beiden `_fern.bin` dazu und zwei Horizont-Stufen: `dorf_mobil_horizont.bin`, `wiesenwerk_mobil_horizont.bin`. **Ersetzt** werden `dorf*.glb`, `dorf*_fern.bin` und `schloss/buehne_*.webp`.
3. `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben, wegen der sechs neuen Dateien.

Kit und Fernlisten gehören zusammen: `dorf_mobil.glb` immer zusammen mit `dorf_mobil_fern.bin` und `dorf_mobil_horizont.bin` einspielen. Passt eine Liste nicht zum Netz, übergeht das Spiel sie, und alles bleibt in voller Feinheit.

Lage, Größe und Kollision sind gleich geblieben. Fehlt `wiesenwerk`, stehen wieder die alten Objekte da.

## Gemessen und geprüft

| Schwerster Blick der Ebene 1 | vor Paket 48 | neu | Richtwert |
|---|---|---|---|
| Brille | 426k | 476k | 450k |
| PC | 1.779k | 2.009k | 1.200k |

- **Der schwerste Blick auf der Brille liegt 26k über dem Richtwert**, im Mittel sind es 248k. Ich habe das nicht auf Kosten der Dächer gedrückt, sondern hole es im nächsten Paket bei Bäumen, Gras und Morgenhain-Kit wieder herein.
- Am PC macht das Gras in der Nähe den größten Posten aus (rund 350k). Auch das kommt als Nächstes dran.
- Angesehen auf PC und Brille-Fassung bei Tag aus 14 bis 50 m, alle fünf Bühnen im Museum. Keine Fehler, keine fehlenden Dateien.
- Einbau an einem frischen Stand von `180a44d` ausprobiert: Ergebnis ist Datei für Datei gleich.

**Betrifft auch deine Bauten:** Mit dem korrigierten Vergleich finde ich kleine Lücken in den Fernstufen von `b2` bis `b5` auf der Brille, zum Beispiel am Bergfried und am Förderturm. Die Listen rechne ich neu, du musst dafür nichts tun.

Auf einer echten Quest wurde nichts getestet.
