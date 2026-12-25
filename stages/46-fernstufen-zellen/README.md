# Fernstufen in kleinen Zellen, bildgeprüfte Listen für alle Boss-Arenen

![Vorher und neu](Bilder.jpg)

## Das ist neu

- **Fernstufen schalten je 4-m-Feld** (`StaticBatch` in `assets.js`). Vorher galt eine Stufe für einen ganzen Hof oder ein 22-m-Feld: Stand man an einer Ecke, blieb alles darin fein. Mehr Zeichenaufrufe kostet das nicht.
- **Alle fünf Boss-Arenen haben neue Fernlisten**, getrennt für PC und Brille. Jede Stufe ist am Bild geprüft. Bisher nahm die Brille die PC-Liste mit, das ändert eine Zeile in `arenen.js`.
- **Türme der Eisburg** (Ebene 2, Brille): drei bildgeprüfte Stufen statt des groben `_fern`-Netzes. `hd.js` zieht solche Listen jetzt dem alten Netz vor. Das betrifft auch die anderen Ebenen: Fernes sieht dort sauberer aus.
- Mit der gesparten Last sind die Grenzen auf der Brille in den Ebenen 1 bis 4 weiter hinausgerückt. Nahes bleibt also länger fein.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `8c8b100`).
2. Den Inhalt von `v2/assets/` kopieren (nur `_fern.bin`-Listen).
3. `node tools/fassung.mjs`. Die Vorlade-Liste einmal neu schreiben, weil `a1…a5_mobil_fern.bin` und `a5_figuren_mobil_fern.bin` dazukommen.

## Gemessen und geprüft

256 Blicke je Ebene, Dreiecke (schwerster Blick / Mittel):

| Ebene | Brille vorher | Brille neu | PC vorher | PC neu |
|---|---|---|---|---|
| 1 | 419k / 223k | 363k / 205k | 1811k / 1134k | 1753k / 1046k |
| 2 | 473k / 212k | 458k / 205k | 1230k / 585k | 1026k / 507k |
| 3 | 404k / 82k | 395k / 81k | 1381k / 280k | 1292k / 273k |
| 4 | 401k / 207k | 351k / 176k | 1213k / 610k | 978k / 489k |
| 5 | 398k / 123k | 450k / 126k | 1241k / 437k | 1122k / 339k |

- **Ebene 5 wird auf der Brille am schwersten Fleck schwerer** (enger Gang vor der Halle). Dort zeichnen jetzt die besseren Fernnetze statt der alten groben. Der Blick liegt genau am Richtwert von 450k.
- **Ebene 2** liegt an einem Blick 8k über dem Richtwert, vorher waren es 23k.
- Bildvergleich in den Arenen und an den Türmen: kein sichtbarer Unterschied.
- Jede Ebene auf der Brille-Fassung mit dem heutigen main geladen (Start und Arena): keine Fehler, keine fehlenden Dateien.
- Probe-Einbau in eine frische Kopie von main: Ergebnis gleich mit meiner Spielkopie.

Auf einer echten Quest wurde nichts getestet.
