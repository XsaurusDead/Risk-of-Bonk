# Bessere Fernlisten für die Brille

![Vorher und neu, Ebene 2 in der Fernstufe](Bilder.jpg)

## Das ist neu

In der Ferne zeigt die Brille vereinfachte Fassungen der Bauten. Bei manchen Bauten fehlten dabei Teile oder die Flächen waren verschmiert: Der Laterne der Ebene 2 fehlte der Ausleger, an Haus C und der Kapelle fehlten erleuchtete Fenster. Diese Fernstufen sind neu gerechnet und am gerenderten Bild geprüft.

| Bausatz | Bildfehler der ersten Fernstufe, vorher | neu | Dreiecke, alle Bausteine einmal |
|---|---|---|---|
| Ebene 2, `b2` | 2.667k | 243k | 82.014 → 82.149 |
| Ebene 2, `b2d` | 895k | 368k | 73.391 → 76.327 |
| Ebene 3, `b3` | 430k | 57k | 29.690 → 30.729 |
| Ebene 3, `b3d` | 238k | 66k | 38.626 → 40.801 |
| Ebene 3, `b3e` | 32k | 10k | 13.670 → 14.260 |
| Ebene 5, `b5` | 348k | 262k | 72.461 → 70.344 |
| Halle, `hb_mobil` | 57k | 8k | 13.904 → 15.376 |
| Räume, `sb_mobil` | 31k | 23k | 4.724 → 4.530 |

Bei `b4` und `b4d` habe ich nur einzelne Bauten verbessert (Haus D, Springbrunnen, Platz, Pavillon, Rad, Sonnenturm, Wasserturm), weil Ebene 4 schon über dem Richtwert liegt. Bei `duenenglanz_mobil` ist die erste Fernstufe neu (Bildfehler 450k → 163k), bei `glutthron_mobil` sind es kleine Teile wie Schild, Helm und Kelch. `glutthron_mobil_plus` ist nur etwas sparsamer, bei fast gleichem Bild.

## Einbauen

Nur Dateien, kein Code. **Alle dreizehn sind roh und ersetzen die gleichnamigen in `v2/assets/`:**

- `bauten/`: `b2_fern.bin`, `b2d_fern.bin`, `b3_fern.bin`, `b3d_fern.bin`, `b3e_fern.bin`, `b4_fern.bin`, `b4d_fern.bin`, `b5_fern.bin`
- `schloss/`: `hb_mobil_fern.bin`, `sb_mobil_fern.bin`
- `duenenglanz_mobil_fern.bin`, `glutthron_mobil_fern.bin`, `glutthron_mobil_plus_fern.bin`

Danach packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben. Die Listen passen zu den Netzen auf main `c3f17eb`. Die neuen Wandbilder aus `6e036bf` stören nicht: Ich habe verglichen, die Netze sind gleich geblieben. Werden die `.glb` später neu gebaut, müssen die Listen neu gerechnet werden.

## Gemessen und geprüft

| Brille, schwerster Blick | vorher | neu |
|---|---|---|
| Ebene 2 | 497k | 497k |
| Ebene 3 | 532k | 535k |
| Ebene 4 | 486k | 485k |

- Bei Ebene 3 zählen auch Punkte mit, an die man nicht kommt. Auf begehbaren Punkten waren es zuletzt 367k.
- Ebene 5 steht bei Paket 55, dort kommen neue Fundstücke dazu.
- **Euer Wunsch, Ebene 4 von 486k auf 450k zu senken, ist damit nicht erfüllt.** Sparsamere Listen für `duenenglanz_mobil_plus` brachten 475k, rissen aber Löcher in Papyrus, Schilf und Laternen. Die habe ich verworfen.
- Angesehen: acht Bauten der Ebene 2 und acht der Ebene 4 einzeln in ihrer Fernstufe. Die Ebenen 2 bis 5 laden ohne Fehler.
- Nicht dabei: die Boss-Arenen, die übrigen Schlossbausätze und `b5f`.

Auf einer echten Quest wurde nichts getestet.
