# Paket 89: gezackte Tannen in Ebene 1 auf der Brille (nur Daten)

Auf der Brille endeten die Tannen unten wie abgeschnitten, und jedes Stockwerk zeigte eine waagerechte Kante. Jetzt hat jedes Stockwerk einen gezackten Rand mit hängenden Spitzen, nah wie fern. Die Zahl der Dreiecke je Tanne bleibt fast gleich. Die Mehrkosten gleichen drei sparsamere Fernlisten aus.

![Links bisher, rechts neu: aus der Nähe, der Wald am Horizont, vom Ankunftspunkt](Bilder.jpg)

## Einbauen

Die sechs Dateien aus `Einbau/v2/assets/` ersetzen gleichnamige vorhandene. Keine Codezeile, keine neue Datei. Alle liegen roh bei (das Modell mit Meshopt), bitte wie immer packen.

| Datei | Inhalt |
|---|---|
| `laubwerk_mobil.glb` | neue Tannen; die übrigen 62 Netze sind unverändert |
| `laubwerk_mobil_fern.bin`, `laubwerk_mobil_horizont.bin` | Fernstufen passend zu den neuen Tannen |
| `dorf_mobil_horizont.bin` | Fußböden der Häuser ab 60 m stark vereinfacht, alles andere wie bisher |
| `morgenhain_mobil_horizont.bin` | Horizontstufe neu für den großen Stein, Karren, Lagerfeuer, überwachsenen Torbogen und acht weitere Teile |
| `stage1_neu_mobil_fern.bin` | war leer: Riesenbaum, Baumhäuser, Marktstände, Wassermühle und Schmiede standen auf jede Entfernung in voller Feinheit |

**Die drei `laubwerk_mobil`-Dateien nur zusammen übernehmen.** Die Listen passen nur zum neuen Modell. Die anderen drei sind voneinander unabhängig.

## Kosten

Gemessen auf main `0bda999` mit Paket 88, Brille, 318 Blicke über die ganze Karte. Die Änderungen danach auf main (`0865ff5`) berühren keine dieser Dateien.

| | bisher | neu |
|---|---|---|
| schwerster Blick (-96 / -74) | 605.300 | 603.700 Dreiecke |
| Mittel | 320.100 | 319.100 |
| ein Zehntel der Blicke liegt über | 489.000 | 486.000 |

- Je Tanne nah 613 → 651, mittel 221 → 225, fern 151 → 155, am Horizont 79 → 83 Dreiecke.
- Kein zusätzliches Bild, kein zusätzlicher Bildspeicher.
- Download: roh 3,2 MB, mit Brotli zum Vergleich 2,1 MB. Bisher lagen die sechs Dateien gepackt bei 2,05 MB.
- **Zwei Blicke liegen noch knapp über 600.000 Dreiecken** (603.700 und 600.800). Den größten Anteil haben dort das Dorf (rund 150.000) sowie Gräser und Blumen (rund 70.000). Die sparsameren Dorflisten, die ich dafür probiert habe, sah man.

## Geprüft

- Brille: Ebene 1 mit zwei Kartenständen, dazu 318 Messblicke. VR-Turbo: Ebene 1. Keine Fehler, keine fehlenden Dateien.
- Vorher und nachher verglichen: Tannen nah, mittel und fern, Dorf aus drei Richtungen, Baumhäuser, Wichteldorf, Ruinenturm.
- Alle Netze des Modells außer den 21 Tannennetzen sind gleich geblieben.
- PC unverändert: Dort fallen die Kanten wegen der vielen Zweige kaum auf.
- **Nicht auf einer echten Quest getestet.** Alle Werte sind gezählte Dreiecke, keine Bildraten.

## Ausprobiert und verworfen

- Das ganze Dorf mit sparsamer Horizontliste (117.000 → 63.000 Dreiecke): Turmdächer und Mauern wurden schon auf 60 m sichtbar fleckig.
- Heißluftballon mit 1.500 statt 3.600 Dreiecken: verlor seine Seile, das Band wurde zackig.

## Quelle

`Quelle/kronen.py` ersetzt `tools/laubwerk/kronen.py`. Geändert ist nur das Nadelkleid der Tannen auf der Brille. Die PC-Fassung kommt bytegleich heraus (geprüft).
