# Fernsicht: alle fünf Ebenen aus der Entfernung

![Quest, nah und fern, vorher und neu](Bilder.jpg)

## Das ist neu

- **In der Ferne verschwindet nichts mehr und nichts verläuft mehr.** Vorher verloren Seerosen und Papyrus schon ab 14 m ihre Blätter, Mauerfahnen ab 22 m ihr Tuch, Kisten ihre Wände, und Ziegel wurden zu glatten Brettern. Betroffen waren alle fünf Ebenen, auf der Quest und am PC.
- Jeder Baustein wurde in sechs Einstellungen gerechnet, abgebildet und mit der nahen Fassung verglichen. Je Entfernung liegt jetzt die beste in der Datei. In der ersten Fernstufe sinkt der gemessene Bildunterschied zur nahen Fassung auf der Quest je Ebene auf höchstens ein Fünftel, am PC auf höchstens die Hälfte.
- **Der Boden hat eine Fernfassung** (Wiese, Schnee, Sand): Weit entfernte Kacheln brauchen weniger Dreiecke. Sie weichen höchstens 8 cm (ab 26 m) bzw. 25 cm (ab 60 m) vom feinen Boden ab und schließen ohne Ritzen aneinander. Am PC gilt das ab 52 und 110 m.
- Namen, Maße, Bewegungen und Trefferflächen sind gleich geblieben. Modelle und Bilder sind unverändert, es ändern sich nur die Fernlisten.

## Einbauen

Der Patch setzt auf **Paket 26** (`26-feinschliff-2`) auf, das auf `main` bei `d2614c7` aufsetzt. Also erst Paket 26, dann dieses.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (20 Dateien `*_fern.bin`, alle ersetzen gleichnamige).
2. Im Spielordner `git apply Einbau/einbau.diff`.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `v2/js/vorrat.js` ändert sich nicht.

Die Fernlisten sind zusammen größer als vorher: Quest 9,9 statt 7,8 MB, PC 26,9 statt 22,8 MB (unverpackt, je Ebene wird nur ein Teil geladen). Fernlisten und Patch laufen auch einzeln, zusammen ist die Last am kleinsten.

## Gemessen und geprüft

256 Blicke je Ebene, der teuerste zählt (Dreiecke / Zeichenaufrufe). Vorher ist der Stand mit Paket 25. Keine Fehler, keine fehlenden Dateien.

| Ebene | Quest vorher | Quest neu | PC vorher | PC neu |
|---|---|---|---|---|
| 1 | 496k / 147 | 504k / 148 | 1.781k / 165 | 1.801k / 169 |
| 2 | 454k / 162 | 415k / 162 | 1.081k / 186 | 1.039k / 186 |
| 3 | 263k / 91 | 260k / 91 | 1.151k / 99 | 1.152k / 99 |
| 4 | 421k / 94 | 402k / 94 | 1.153k / 99 | 1.175k / 99 |
| 5 | 359k / 56 | 355k / 56 | 1.058k / 58 | 1.050k / 58 |

Ebene 1 liegt auf der Quest im teuersten Blick weiter über dem Ziel von 450k, in neun von zehn Blicken darunter (404k). Auf einer echten Quest wurde nichts getestet.

Quelle: `Quelle/werkzeuge` (Auswahl der Fernstufen, Messung, Prüfung des Bodens), `tools/assets/stufen.mjs`, `zwischenstufe.mjs` und `weitstufe.mjs` (neue Gewichte `GU`, `GF`, `SCHUTZ`), `v2/js/cells.js` (`kacheln` mit Fernfassung).
