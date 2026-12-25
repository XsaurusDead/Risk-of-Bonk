# Paket 62: neue Bewegungen für alle Tiere

![Fressen von Schaf und Huhn und Strecken der Katze: graue Reihe alt, blaue Reihe neu. Darunter das Stehen von Mammut, Waldkauz und Frosch, ganz unten im Spiel](Bilder.jpg)

## Das ist neu

37 Tiere haben neu gerechnete Clips, je PC und Brille: die 21 Tiere der „Lebendigen Welten“ und 16 Kleintiere der Ebenen 1, 3 und 5.

- **Stehen:** 8 bis 16 Sekunden mit eigenen Gesten. Schafe blöken, Eulen drehen den Kopf nach hinten und plustern sich auf, Mammuts rollen den Rüssel, Pinguine verbeugen sich, die Robbe bellt, der Frosch quakt mit geblähter Kehle, die Krabbe winkt mit der Schere, Falter falten die Flügel. Alle atmen und blinzeln.
- **Fressen:** Maul und Schnabel erreichen jetzt den Boden. Vorher blieben sie bei Schaf und Huhn auf halber Höhe stehen. Dazwischen kauen, schlucken und umsehen. 5,6 bis 10 Sekunden statt 2,8 bis 4,8.
- **Katze:** Beim Strecken bleiben alle Pfoten am Boden (die alte Fassung schwebte vorn), erst Buckel, dann langer Rücken. Im Schlaf atmet sie zwölf Sekunden lang ruhig und zuckt mit Ohr und Schwanz.
- **Hasen** machen Männchen und schnuppern, **Erdmännchen** halten Ausschau.
- **Gang, Lauf, Flug, Sterben:** Ohren, Schwänze, Rüssel, Fühler und Federn schwingen nach. Die Füße setzen dort auf, wo sie es vorher taten, also passen die Lauftempos weiter.

Unverändert: Clipnamen, Knochennamen und ihre Reihenfolge, Netze, Texturen, Fernstufen. Länger geworden sind nur `Idle`, `Eating`, `Aufrichten`, `Wachen`, `Strecken` und `Schlafen`. `lebenswelt.js` liest deren Dauer aus dem Clip.

## Einbauen

1. `Einbau/v2/assets/` über `v2/assets/` kopieren (74 Dateien, roh), danach wie üblich packen.
2. `Einbau/tools/figuren/` nach `tools/figuren/` kopieren. Das ist ein neuerer Stand als in Paket 61 und ersetzt ihn (Autorenwerkzeug, das Spiel braucht es nicht).
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Am Code ändert sich nichts. Das Paket hängt von keinem anderen ab.

## Werkzeug

Die Gesten je Tier stehen in `tiere.mjs`, die Bewegungen selbst in `tiergesten.mjs`. Aufruf wie bei den Gegnern: `node tools/figuren/erneuere.mjs <Tier> <ein.glb> <aus.glb>`, immer von der alten Datei aus.

## Geprüft

- `pruefe.mjs` über alle 74 Dateien: Knochen und Clipnamen gleich, alle Schleifen schließen, keine kaputten Zahlen. Gemeldete schnelle Stellen sind gewollt (Ohrenzucken, Schütteln, Landung nach dem Hüpfen).
- Filmstreifen aller Clips angesehen: 35 der 37 Tiere, je Brillen-Fassung. Schneehase (gleiche Clips wie der Hase) und Waldkauz (ähnlich der Schneeeule) nur zum Teil.
- Im Spiel ohne Fehler und ohne fehlende Dateien: Brille Ebenen 1 bis 4 und Schloss, PC Ebene 5. Ibis, Gecko, Pinguin, Fledermaus, Feuersalamander, Schildkröte und Feuerfalter waren dabei von Pflanzen oder Wänden verdeckt.
- Nicht auf einer echten Quest getestet.
