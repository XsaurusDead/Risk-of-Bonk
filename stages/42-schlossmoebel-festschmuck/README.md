# Schlossmöbel und Festschmuck in High Poly

![Vorher und neu](Bilder.jpg)

## Das ist neu

- **55 Möbelbausteine (`sm`)** sind neu gebaut und neu gebacken: Sofas mit Knopfheftung und geschnitztem Rahmen, Nähtisch mit Treibriemen und Schwungrad, Drehbank mit Spänen, Teleskop, Tresen, Vitrinen, Regale, Orrery, Trophäen. Die Brille bekommt ein eigenes, leichteres Netz mit eigenem Bild.
- **Festschmuck (`wi`)** ist neu gebaut: Tanne mit echten Zweigen, Girlanden, Kränze, gestrickte Strümpfe mit Ferse und Spitze, Geschenke, Schneekugel, Bäumchen.
- **Bildgeprüfte Fernstufen** für beide Bausätze, getrennt für PC und Quest. Dazu sind die Raumzellen im Schloss nur noch 1,5 m groß: Nahes bleibt länger fein, Fernes wird früher leicht.
- **Museum:** Türwand ohne gestreckte Textur, Vorhangränder und Nische geschlossen.
- **Quest-Fassung:** Robe, Oberarm und zwölf Zauberstäbe haben ein leichteres eigenes Netz. Der Ärmel hat keine Lücke mehr am Oberarm.
- **Behobene Fehler:** Die Lehne des Sofas war von hinten offen. An Türen flimmerte ein Keil. Strümpfe hatten dunkle Flecken, und einige Schnitzereien waren auf der falschen Seite hell.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `910d730`). Übungssaal, Kranz, Säulenkopf und Schlossleute sind darin schon berücksichtigt.
2. Den Inhalt von `v2/assets/` kopieren.
3. `node tools/fassung.mjs`. Die Vorlade-Liste einmal neu schreiben, weil `sm_mobil_fern.bin` und `wi_mobil_fern.bin` dazukommen.

In `tools/schloss/halle.py`, `bau_teile.py` und `sammlung.py` stehen schon die neuen Quellen für Halle, Räume und Sammlung. Deren fertige Modelle kommen mit Paket 43 und 44. Bis dahin ändert sich an diesen Bausätzen im Spiel nichts.

## Gemessen und geprüft

| | PC vorher | PC neu | Quest neu |
|---|---|---|---|
| Tanne | 33.470 | 151.331 (aus der Ferne 18.188) | 20.053 |
| Girlande | 4.670 | 14.996 (2.209) | 2.956 |
| Kranz | 3.123 | 19.702 | 3.159 |
| alle Möbel, je einmal | | 459.188 (121.009 / 55.754) | 166.311 (76.834 / 34.311) |

- Quest, schwerster Blick im Schloss: 394k Dreiecke (Kostümladen mit offener Tür). Vorher waren es 473k, der Richtwert ist 450k.
- PC, schwerster Blick: 1,32 Mio. Dreiecke (Trankladen mit offener Tür).
- Jeder Raum mit dem fertigen Stand (samt eurem main bis `910d730`) in beiden Fassungen abgelaufen: keine Fehler, keine fehlenden Dateien.
- Probe-Einbau in eine frische Kopie von main: Ergebnis gleich mit meiner Spielkopie.

Auf einer echten Quest wurde nichts getestet.
