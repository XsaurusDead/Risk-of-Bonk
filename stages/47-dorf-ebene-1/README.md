# Das Dorf der Ebene 1 von Grund auf neu

![Vorher und neu](Bilder.jpg)

![Bei Nacht](Nacht.jpg)

## Das ist neu

**Fünf Häuser, zwei Wachtürme und die Turmruine** sind neu gebaut, gebacken für PC und Brille getrennt. Jedes Haus hat jetzt seinen eigenen Charakter:

| Bau | Aussehen | PC | Brille |
|---|---|---|---|
| Haus 1 | Fachwerk, rotes Ziegeldach, Erker mit Blumenkasten, türkisfarbene Läden | 183k | 43k |
| Haus 2 | Steinhaus mit rundem Eckturm, Sternfenster und türkisfarbenem Schuppendach | 234k | 50k |
| Haus 3 | Fachwerk mit goldenem Ziegeldach und roten Läden | 188k | 44k |
| Haus 4 | Ziegelfachwerk mit Reetdach, Heuboden und Seilzug | 164k | 35k |
| Haus 5 | Blockhaus mit Schindeldach und Holzstoß | 132k | 24k |
| Wachtürme | unten Stein, oben Fachwerk mit Umgang, Banner mit Mond | 185k | 41k |
| Turmruine | gebrochene Mauern mit Efeu und verkohlten Balken | 263k | 45k |

Das sind die Dreiecke des ganzen Baus aus nächster Nähe. Ein altes Haus hatte höchstens 61k. Ab 8 m (Brille) und 18 m (PC) greifen Fernstufen.

- **Fenster:** Bleiglas am PC. Nachts leuchten sie warmgolden, und von innen sieht man in allen Häusern und Türmen hinaus.
- **Innen:** Holzboden, Täfelung, Deckenbalken, Dachstuhl mit Sparren und Schalung, Vorhänge.
- **Licht und Rauch:** Laternen an schmiedeeisernen Armen leuchten mit der Tageszeit, die Kamine rauchen an der richtigen Stelle.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `07f5a2a`, also mit Paket 43 und deiner neuen Ebene 3).
2. Den Inhalt von `v2/assets/` kopieren: `dorf.glb`, `dorf_fern.bin`, `dorf_mobil.glb`, `dorf_mobil_fern.bin`.
3. `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben, weil die vier Dateien neu sind.

Lage, Größe, Kollision und Truhenplätze sind gleich geblieben, `layout1.js` ist nicht angefasst. `dorf.js` tauscht nur die gezeigten Teile aus. Fehlt die Datei, erscheinen wieder die alten Häuser (ausprobiert).

Quellen liegen in `tools/dorf/` (`packe.sh` beschreibt Backen und Packen). Sie brauchen `tools/schloss/fein.py` aus Paket 43.

## Gemessen und geprüft

| Schwerster Blick der Ebene 1 | vorher | neu | Richtwert |
|---|---|---|---|
| Brille | 378k | 426k | 450k |
| PC | 1.746k | 1.779k | 1.200k |

- **Der PC lag schon vorher über dem Richtwert**, das neue Dorf bringt nur 33k dazu. Bildgeprüfte Fernstufen für den übrigen Bausatz der Ebene 1 sind noch offen, die nehme ich mir vor.
- Strahlenprüfung von innen in den Häusern 1, 2 und 4: keine Löcher in Dach und Wänden.
- Türen sind 1,12 bis 1,18 m breit frei, die Kollision lässt 1,24 m.
- Angesehen auf PC und Brille-Fassung bei Tag, auf der Brille-Fassung zusätzlich bei Nacht und im Herbst. Keine Fehler, keine fehlenden Dateien.

Auf einer echten Quest wurde nichts getestet.
