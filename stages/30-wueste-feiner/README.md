# Wüste auf der Quest: feinere Modelle

![Quest vorher und neu](Bilder.jpg)

## Das ist neu

43 Bausteine der Ebene 4 sind in der Quest-Fassung aus der Nähe feiner. Am PC ändert sich an den Modellen nichts.

- **Sphinx, Kolossstatue und Widdersphinx** haben jetzt ein erkennbares Gesicht, die ersten beiden auch ein gestreiftes Kopftuch.
- **Flügelsonnen** an Toren, Schrein, Thron und Barke bestehen aus drei Reihen Federn mit goldenem Kiel statt aus zwei glatten Flächen.
- **Säulen** haben bemalte Hüllblätter am Fuß.
- **Felsen, Felssäulen, Felsnadeln und Stalagmiten** haben mehr Schichten mit Absätzen.
- **Brunnen, Gong, Feuerschalen, Glutbecken und Amphoren** sind runder.
- Dazu Mumie, Schriftrollen, Schatzhaufen, Riesengerippe, Knochen, Treppe, Thron, Grabbeigaben und weitere.
- **Oasenufer:** Nur noch die nahen Ufersteine werden fein gezeichnet. Bisher war immer das ganze Ufer fein, sobald man an einer Stelle davorstand.

Namen, Animationen und Platzierung sind gleich geblieben. Der Grundriss zwischen Knie und Kopf liegt jetzt überall gleich nah oder näher am PC-Modell (bis auf wenige Zentimeter bei Felsnadel, Riesengerippe, Kolossstatue, Amphoren, Wandrelief und Höhlenwand). Die Formen in `umriss.js` gelten weiter. Die beiden begehbaren Pyramiden habe ich dabei nicht verglichen, an ihnen ist vor allem die Flügelsonne neu.

## Einbauen

Der Patch setzt auf `main` bei `6da1897` auf.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (4 Dateien, alle ersetzen gleichnamige).
2. Im Spielordner `git apply Einbau/einbau.diff`: eine Zeile in `v2/js/world4.js` (Zellen am Oasenufer), `docs/ASSETS.md` und das neue Werkzeug `tools/assets/einzelstufen.mjs`.
3. **Rückseiten neu rechnen** für `duenenglanz_mobil` und `duenenglanz_mobil_plus`. Bis dahin bleiben die getauschten Bausteine einseitig.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neue Dateinamen gibt es nicht, `v2/js/vorrat.js` bleibt.

Bausatz und `_fern.bin` gehören immer zusammen.

## Gemessen und geprüft

256 Blicke in Ebene 4 (Dreiecke / Zeichenaufrufe), mit den alten Rückseiten-Listen. Keine Fehler, keine fehlenden Dateien.

| Fassung | `main`, teuerster Blick | neu, teuerster Blick | `main`, 90 % der Blicke unter | neu, 90 % unter |
|---|---|---|---|---|
| Quest | 432k / 94 | 394k / 94 | 344k | 307k |
| PC | 1.224k / 99 | 1.210k / 99 | 994k | 924k |

Mit neuen Rückseiten kommen auf der Quest wieder Dreiecke dazu, bitte danach noch einmal messen. Auf einer echten Quest wurde nichts getestet.

Quelle: `4-duenenglanz/Quelle/` (`misch=` bei den Modellen), `werkstatt/ding.py` und `werkstatt/bauen.py`.
