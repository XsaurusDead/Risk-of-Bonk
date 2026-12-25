# Neuer Ständer und Rahmen für die Schlosskarte, dazu bessere Fernlisten

![Vorher und neu, Brille](Bilder.jpg)

## Das ist neu

Die Schlosskarte neben dem Globus hing an zwei dünnen Stangen, ihre Rückseite war ein kahles Brett. Jetzt passt sie zu den übrigen Möbeln:

- **Ständer in der Bibliothek:** gedrechselte Pfosten auf Klauenfüßen, geschnitzter Rahmen mit Goldleisten und Eckblättern, Quasten. Unter der Karte liegen zwei Schriftrollen, ein Kompass und ein Zirkel. Die Rückseite hat drei geschnitzte Füllungen, denn man geht auch dahinter vorbei.
- **Wandrahmen im Schlafturm:** derselbe Rahmen, mit Quasten und einem Wappen an der Unterkante.
- **Kompass über beiden Karten:** Die Nadel pendelt. Solange das Irrlicht jemanden führt, kreist sie.

Karte, Raumauswahl und Irrlicht sind unverändert.

| Teil | PC | Brille |
|---|---|---|
| Ständer | 32.060 Dreiecke | 8.056 |
| Wandrahmen | 16.048 | 3.168 |

## Bessere Fernlisten

Wie in Paket 50, jetzt für die übrigen Schlossräume und die Boss-Arenen auf der Brille. Die Lücken je Baustein:

| Baustein, letzte Fernstufe | vorher | neu |
|---|---|---|
| Stabregal | 15 % | 0 % |
| Stoffregal | 12 % | 2 % |
| Tanne | 34 % | 3 % |
| Teppich im Flur | 32 % | 2 % |
| Kranz | 52 % | 9 % |

## Einbauen

1. `Einbau/einbau.diff` anwenden. Es passt auf main `f8af215`, mit und ohne Paket 55. Geändert sind `schloss.js`, `schlosskarte.js`, `schlossplan.js` und `docs/ASSETS.md`, neu ist `tools/schloss/karte.py`.
2. Die Dateien aus `v2/assets/` übernehmen. Alle sind roh und müssen noch gepackt werden.
   - **Neu:** `schloss/ka.glb`, `ka_mobil.glb`, `ka_fern.bin`, `ka_mobil_fern.bin`
   - **Ersetzen die gleichnamigen:** `schloss/sm_mobil_fern.bin`, `tp_mobil_fern.bin`, `wi_mobil_fern.bin`, `sd_mobil_fern.bin`, `ue_fern.bin`, `arena/a1_mobil_fern.bin` bis `a5_mobil_fern.bin`, `bauten/b5f_fern.bin`
3. `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben. Die vier `ka`-Dateien gehören hinein.

Die ausgeglichenen Wandbilder aus `f8af215` bleiben erhalten: Das Paket enthält keine der dort geänderten `.glb`. Ich habe die Netze verglichen, sie sind gleich, die Fernlisten passen also.

## Gemessen und geprüft

| Brille, schwerster Blick | vorher | neu |
|---|---|---|
| Ebene 1 | 475k (ferne Arena 1 mit alter Liste) | 476k |
| Ebene 2 | 497k | 500k |
| Ebene 3 | 535k | 535k |
| Ebene 4 | 485k | 485k |
| Ebene 5 | 454k | 454k |
| Schlossräume, Blick von der Tür | 121k bis 195k | 122k bis 197k |

„Vorher“ ist der Stand mit Paket 50 und 55. Die Messung schwankt um 4k bis 5k, die Unterschiede liegen also darunter. In den Arenen selbst kommen 3k bis 30k dazu, der schwerste Blick dort hat 440k (Arena 1). Bei Arena 2 sind die fernen Fenster in der alten Fassung geblieben, weil sie Ebene 2 sonst 10k schwerer machten.


- Ständer und Rahmen sind auf PC und Brille von vorn, von hinten, aus der Nähe und aus sieben Metern angesehen.
- Zwölf Räume und alle fünf Arenen sind auf der Brille vorher und neu nebeneinander verglichen.
- Auf einer echten Quest ist nichts getestet.
- Der Ständer hält wie bisher niemanden auf, man kann durch ihn hindurchgehen.
