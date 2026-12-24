# Figuren ohne Löcher

![Vorher und neu](Bilder.jpg)

## Das ist neu

Die Stoffe aller Figuren sind einseitig. Dünne Teile, die man in der Bewegung von hinten sieht, waren deshalb durchsichtig: die Säbelklinge des Grabwächters, Beinschienen und Schurz von Frostritter und Frostriese, das Dach der Frostlaterne, die Schulterstücke des Skelett-Kumpels, der Umhang des Gruftritters, Hufsohlen des Keilers, Hutunterseiten und Schleifen der Prunk-Skins. Diese Stellen haben jetzt eine Rückseite.

Geprüft wurden alle 276 Figurendateien: Gegner, Bosse, Minibosse, Tiere, Magier, Händler und die 50 Prunk-Skins, jeweils PC und Quest. Rückseiten bekommen nur Dreiecke, die in einer Bewegung wirklich von hinten zu sehen sind und hinter denen es offen ist. Aussehen von vorn, Bewegungen und Hitboxen bleiben gleich.

## Einbauen

1. `v2/js/figurrueck.js` ist neu. `v2/js/assets.js`, `mages.js` und `rueckseiten.js` haben kleine Änderungen, siehe `Einbau/einbau.diff` (gegen main `2671eef`). Wurden diese Dateien inzwischen geändert, bitte den Patch nehmen und nicht die ganzen Dateien.
2. Alle `rueck.bin` und `rueck_mobil.bin` aus `v2/assets/…` kopieren (17 neue Dateien, zusammen etwa 0,2 MB).
3. `tools/assets/figurrueck.cjs` kopieren. Damit wurden die Listen erzeugt.
4. `node tools/vorladen.cjs`, falls die neuen Listen vorab geladen werden sollen, danach `node tools/fassung.mjs`.

**Wichtig bei späteren Änderungen:** Wer eine Figur oder ihre Fernliste neu baut, führt für diese Datei `figurrueck.cjs` noch einmal aus. Andere Einträge bleiben stehen. Passt eine Liste nicht mehr zum Netz, bleibt die Figur wie bisher, sie geht nicht kaputt.

## Gemessen und geprüft

Offene Bildpunkte im schlechtesten von bis zu 56 Blicken je Figur (320 × 200, mehrere Bewegungen):

| Figur | Quest vorher | Quest neu | PC vorher | PC neu |
|---|---|---|---|---|
| Frostriese | 348 | 10 | 105 | 2 |
| Frostritter | 308 | 16 | 107 | 3 |
| Grabwächter | 236 | 7 | 235 | 10 |
| Frostlaterne | 218 | 11 | 184 | 6 |
| Frostkoloss | 188 | 47 | 81 | 8 |
| Skelett-Kumpel | 160 | 3 | 148 | 3 |
| Gruftritter | 116 | 3 | 149 | 5 |
| Keiler | 78 | 1 | 76 | 3 |

Alle übrigen Gegner und Tiere liegen jetzt bei höchstens 13, die nachgemessenen Prunk-Skins bei höchstens 24 (meist in der Fallbewegung). Der Rest beim Frostkoloss tritt nur beim Sterben auf.

Zusätzliche Dreiecke je Figur in der Nähe, im Mittel:

| | PC | Quest |
|---|---|---|
| Ebene 1, 3, 4, 5 | 2 % | 3 bis 5 % |
| Ebene 2 (Rüstungen, Umhänge) | 5 % | 16 % (rund 1.400) |
| Kleine Tiere | 3 % | 7 % (rund 170) |
| Magier und Skins | 1 % | 2 % |

Die Fernstufen haben eigene, viel kürzere Listen. Zusätzliche Zeichenaufrufe gibt es nicht. Alle fünf Ebenen und das Schloss laufen auf der Quest- und der PC-Fassung ohne Fehler und ohne fehlende Dateien. Auf einer echten Quest wurde nichts getestet.
