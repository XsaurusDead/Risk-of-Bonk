# Baukörper von Halle und Räumen in High Poly

![Vorher und neu](Bilder.jpg)

## Das ist neu

**Halle (HB) und Räume (SB) sind komplett neu gebaut und gebacken**, für PC und Brille getrennt: Regale mit einzelnen Büchern, Säulen mit Blattkapitellen, Maßwerk in den Fenstern, Kamin, Portal, Türlaibungen mit Schlussstein und Ranken, Türflügel mit Beschlägen, Geländer, Treppen, Balkon, Sternendecke unter der Empore, Raumdecken.

| Baustein | bisher | PC | Brille |
|---|---|---|---|
| Regal | 3.049 | 14.174 | 3.432 |
| Kamin | 1.530 | 21.531 | 4.133 |
| Fenster der Halle | 2.410 | 12.100 | 2.866 |
| Balkon | 5.411 | 10.481 | 5.182 |
| Säule | 1.108 | 7.210 | 1.469 |
| Türflügel | 2.251 | 9.083 | 2.345 |
| Türwand | 1.054 | 6.497 | 1.526 |

**Alte Fehler, die damit weg sind:**

- Himmel zwischen Abenteuertor und Bogen, Spalte über Türstürzen und Gesimsen, Schlitze zwischen den Brettern der Türflügel. Dafür steht hinter den Wandfeldern jetzt eine dunkle Rückwand (`rueckwand` in `schloss.js`, ein Netz), und die Türblätter haben einen Kern (`tuerkern.py`).
- Zackige Flecken in den Türlaibungen und flimmernde Fensterlaibungen.
- Doppelte oder fehlende Füllungen in der Türwand, das Loch in der Konsolenseite, der Durchblick unter der untersten Buchreihe, die schwebenden Rosettenknöpfe.

**Weniger Last durch bessere Zellen:** Im Schloss bildet jetzt jeder Bausatz eigene Zellen (`jeStoff` in `assets.js`). Vorher hing der Weihnachtsbaum mit 190.000 Dreiecken in einer Zelle mit dem Regal daneben und wurde mitgezeichnet, obwohl er hinter der Wand stand.

**Ferne Regale:** Der Vereinfacher ließ ganze Bücher fallen. `buecherfern.mjs` lässt jedem Buch seinen Rücken, das sieht voller aus und braucht nur halb so viele Dreiecke.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `fd48c62`).
2. Den Inhalt von `v2/assets/` kopieren.
3. `node tools/fassung.mjs`. Die Vorlade-Liste einmal neu schreiben, weil `hb_mobil_fern.bin` und `sb_mobil_fern.bin` dazukommen.

Eckpunkte und Namen der Bausteine sind gleich geblieben, die Pläne müssen nicht angepasst werden. Kranz, Säulen-Kopfstück, Sternscheiben und Übungssaal vom heutigen main sind enthalten.

## Gemessen und geprüft

Dreiecke an den schwersten Blicken:

| Blick | Brille vorher | Brille neu | PC vorher | PC neu |
|---|---|---|---|---|
| Halle vom Balkon, West | 357k | 352k | 1065k | 1152k |
| Halle vom Balkon, Ost | 357k | 382k | 1059k | 1214k |
| Halle von oben | 326k | 346k | 968k | 1111k |
| Zauberladen, Tür offen | – | 363k | 1335k | 1351k |
| Stabmacherei, Tür offen | – | 384k | 1085k | 1209k |
| Schneiderei, Tür offen | – | 396k | 1208k | 1351k |

- Bei offener Tür habe ich auf der Brille nur die neue Fassung gemessen. In der Vergleichsmessung war die Tür dort in beiden Fassungen zu.
- **Am PC wird es schwerer**, höchstens 155k mehr. Der Zielwert von 1,2 Mio ist an vier Blicken leicht überschritten, im Zauberladen war er das schon vorher.
- Lochsuche mit rosa Himmel an sieben Blicken: keine Löcher mehr. Übrig bleiben nur der echte Himmel in der Kuppel und Bildpunkte am leuchtenden Zauberstab.
- Rundgang durch alle Räume auf PC und Brille-Fassung: keine Fehler.
- Probe-Einbau in eine frische Kopie von main: Ergebnis gleich mit meiner Spielkopie.

Auf einer echten Quest wurde nichts getestet.
