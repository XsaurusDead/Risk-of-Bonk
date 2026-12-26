# Paket 81: Fernfassungen für den Horizont im Grasland (Brille)

Dächer, Mühle, Türmchen, Giebel und Ruinen kosten ab 60 m nur noch rund die Hälfte bis ein Drittel der Dreiecke und sehen dabei näher am vollen Modell aus als bisher.

![Oben volles Netz, Mitte heute, unten neu](Bilder.jpg)

## Einbauen

Nur zwei Dateien ersetzen, kein Code. Passt auf main `f2ef9f5`, unabhängig von den Paketen 79, 80 und 82.

- `Einbau/v2/assets/dorf_mobil_horizont.bin` (141 KB statt 201 KB)
- `Einbau/v2/assets/wiesenwerk_mobil_horizont.bin` (88 KB statt 135 KB)

Die Modelle (`.glb`) und die Fernlisten der näheren Stufen bleiben unverändert. PC: keine Änderung.

## Dreiecke je Stück

In Klammern steht, was nach `grobform.js` tatsächlich gezeichnet wird.

| Stück | heute | neu |
|---|---|---|
| Windmühle | 12.421 (6.596) | 4.441 (3.625) |
| Helm rot | 4.997 (2.621) | 1.851 (1.452) |
| Helm Schuppe | 4.388 (2.485) | 2.125 (1.721) |
| Eckturm | 2.125 (1.370) | 1.371 (1.128) |
| Giebel Fachwerk 1 und Gold 1 | 836 (514) | 371 (291) |
| Giebel Stein | 801 (689) | 326 (266) |
| Giebel Fachwerk 2 | 590 (471) | 257 (207) |
| Giebel Klinker 2 | 592 (480) | 267 (221) |
| Ruine 1 | 580 (504) | 302 (241) |
| Ruine 2 | 662 (560) | 362 (289) |
| Steinfeld 2 | 428 | 258 |
| Gauben | 545 | 192 |

**Zum Ziel „höchstens ein Viertel“:** Das ist nicht überall erreicht. Bei weniger Dreiecken verschwanden Schindelreihen oder die Steine der Ruine zerfielen, deshalb habe ich vorher aufgehört.

**Unverändert gelassen:**
- **Ballon:** nur einer in der Karte, kaum Gewinn.
- **Mühlenflügel:** verlören ihre Streifen.
- **Steinfenster:** liegen schon bei einem Viertel.

## Wirkung im Spiel

Ebene 1, Brillen-Einstellung, 294 Blicke von 49 Standorten (Sichtfeld 96 Grad):

| | heute | neu |
|---|---|---|
| Mittel | 331.600 | 323.000 |
| schwerster Blick | 612.900 | 580.800 |
| 10 % der Blicke liegen über | 510.000 | 494.000 |

Gemessen mit einer Mühle, die 165 Dreiecke leichter war als die gelieferte (danach kamen die Steine des Türbogens zurück). Am bisher schwersten Standort sind es 36.400 Dreiecke weniger. Die Zeichenaufrufe bleiben gleich. Deine 720.000 stammen aus einer anderen Messung; ich habe diesen Blick nicht nachgestellt.

## Nebenbei behoben

- Im Dach der Mühle klaffte ab 60 m ein dunkles Loch.
- Die Spitze des Eckturms wurde ab 60 m schwarz.

## Geprüft

- Bildvergleich je Stück gegen das volle Netz bei 16 Pixeln je Meter, das entspricht 70 m Abstand (Bild oben).
- Im Spiel: Dorf und Mühle aus 70 m von je zwei Seiten, alt gegen neu. Umrisse und Farben gleich.
- Dabei und bei der Dreiecksmessung keine Fehler, keine fehlenden Dateien.

**Nicht geprüft:** eine echte Quest.

## Quelle

`Quelle/koerperfern.mjs` rechnet die Listen (Werkzeug für `tools/assets/`). Aus jedem Ziegel, Stein oder Brett bleibt die sichtbare Fläche als Vieleck auf den vorhandenen Ecken; große Körper gehen durch den Vereinfacher. Die Aufrufe:

```
MAXF=1 node koerperfern.mjs dorf_mobil.glb dorf_mobil_horizont.bin neu.bin 'Giebel_[FGS]|Giebel_K_2|Gaube_[GRS][oc]|T_Helm_Rot|T_Helm_Schuppe|S_Ruine_[12]|S_Feld_2|Eckturm' 0.14 0.28 0.12
MAXF=2 node koerperfern.mjs wiesenwerk_mobil.glb wiesenwerk_mobil_horizont.bin neu.bin 'Windmuehle$' 0.14 0.26 0.12
```
