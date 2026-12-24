# Neue Teppiche für das Schloss

![Vorher und neu](Bilder.jpg)

## Das ist neu

Bisher lagen in fast allen Räumen dieselben drei Teppiche, nur anders eingefärbt und zum Teil verzerrt. Jetzt hat jeder Raum seinen eigenen, mit gewebtem Muster, erhabenem Flor, goldener Kordel, einzelnen Fransen und Quasten an den Ecken:

| Raum | Muster |
|---|---|
| Trankladen | violett, Trankflasche im Wappen, Zauberblüten |
| Stabmacherei | grün mit rostroter Borte, gekreuzte Zauberstäbe |
| Kostümladen | himbeerrot mit blauer Borte, Zauberhut |
| Kaminstube | rot, Kaminfeuer |
| Bibliothek | nachtblau mit roter Borte, Schloss unter dem Mond |
| Schlafturm | langer Läufer mit Sternmedaillons und Mondphasen |
| Ruhmeshalle | kurzer Läufer im selben Muster |
| Sternwarte | runde Sternkarte mit Sternbildern, Planeten und Mond |
| Wintergarten | rund, Ranken mit weißen Blüten |
| vier Zimmer | rund mit Eule im Mond, das Feld nimmt die Farbe des Zimmers an |

Der Läufer im Schlafturm ist in der richtigen Länge gewebt und nicht mehr gestreckt. Bei jedem eckigen Teppich rollt sich eine Ecke leicht auf.

## Einbauen

**Zuerst Paket 40 einbauen.** Ohne Paket 40 passt nur der Abschnitt in `docs/ASSETS.md` nicht, der Rest schon.

1. `Einbau/einbau.diff` anwenden (gegen main `fb30b10` mit Paket 40). Er ändert `schloss.js` (neuer Bausatz `tp`), `schlossplan.js` (Teppiche in den Räumen) und die Doku.
2. Den Inhalt von `v2/assets/` kopieren.
3. `node tools/fassung.mjs`. Die Vorlade-Liste bleibt, wie sie ist, weil das Schloss den Bausatz selbst lädt.

Die alten Teppiche `MO_Teppich_Gross`, `_Kamin` und `_Laeufer` nutzt im Schloss niemand mehr. `MO_Teppich_Rund` bleibt, er liegt noch in einem Turm der Ebene 1.

**Muster ändern:** alles steht in `tools/schloss/teppich/muster.js`. Der Aufruf steht oben in `weben.py`.

## Gemessen und geprüft

| je Teppich | PC | Quest |
|---|---|---|
| Dreiecke aus der Nähe | 7.700 bis 12.800 | 1.700 bis 2.900 |
| Dreiecke aus der Ferne | 1.100 bis 2.300 | 600 bis 1.300 |
| zum Laden, alle zusammen | 2,9 MB | 1,0 MB |

- Alle Räume in beiden Fassungen angesehen: keine Fehler, keine fehlenden Dateien.
- Quest, schwerster Blick im Schloss: 443k Dreiecke (Richtwert 450k), bei Blicken auf die Teppiche höchstens 360k.

Auf einer echten Quest wurde nichts getestet.
