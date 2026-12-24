# Feinschliff 2: das Schloss

![Quest, vorher und nachher](Bilder.jpg)

## Das ist neu

- **Bemalte Kassettendecke** unter der Empore (vorher schwarz): 32 Felder mit Holzrahmen, Perlstab und vier Sternbildern in Gold auf Lapisblau.
- **Hallensäulen** neu: gedrehter und kannelierter Schaft mit Goldadern, Blattkapitell, Schmuckring, Sockel mit glimmendem Stein.
- **Bücherregale auf der Quest** haben jetzt dieselben Bücher wie am PC: einzelne Rücken mit Goldbändern und Schildchen, Schriftrollen, Fläschchen, Stapel.
- **Alle Schlossmöbel neu aus den vollen Modellen verkleinert**, für PC und Quest. Theke mit blauem Glas und Goldranken, Sessel mit Nieten, runde Tische, Vorhänge mit Falten, Schrankscheiben mit Stern.
- **Fernstufen des Schlosses neu:** In der Ferne verschwinden keine Glasflächen, Laternenstäbe, Stuhlbeine und Flammen mehr, und Farben laufen nicht mehr über die Kanten.
- **Fernlisten für alle Magier und den Händler** (122 Dateien). Weiter weg stehende Mitspieler kosten auf der Quest rund die Hälfte (26–29k → 12–14k Dreiecke), am PC ein Drittel. Figuren hinter dem Rücken werden nicht mehr gezeichnet. Das gilt in allen Ebenen.
- Kein schwarzer Strich mehr über den Bögen zu Laden und Zimmer.
- Namen, Maße, Bewegungen und Trefferflächen sind gleich geblieben.

## Einbauen

Der Patch setzt auf `main` bei `d2614c7` auf (Paket 25 ist enthalten).

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren. Neu ist der Ordner `mondschloss/` mit `Kassetten.webp` und `Kassetten_mobil.webp`. Alles andere ersetzt gleichnamige Dateien.
2. **Löschen:** `v2/assets/mondschloss_extra.glb` und `v2/assets/mondschloss_mobil_plus.glb`. Ihr Inhalt steckt jetzt in den beiden Hauptkits.
3. Im Spielordner `git apply Einbau/einbau.diff`.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `v2/js/vorrat.js` ändert sich nicht.

**Wichtig:** `mondschloss.glb` und `mondschloss_fern.bin` gehören zusammen, ebenso die beiden `_mobil`-Dateien. Die Magier-Dateien laufen auch ohne den Patch, werden dann aber in der Ferne voll gezeichnet.

## Gemessen und geprüft

Rundgang an sechs Orten (PC drei) mit je vier Blickrichtungen, der teuerste Blick zählt (Dreiecke / Zeichenaufrufe). Keine Fehler, keine fehlenden Dateien.

| Schloss | vorher | neu |
|---|---|---|
| Quest | 442k / 185 | 434k / 162 |
| PC | 1.598k / 186 | 1.491k / 162 |

Auf der Quest schalten die Fernstufen im Schloss jetzt ab 6 und 9,5 m statt ab 6,5 und 11 m.

Mitspieler laufend und zaubernd geprüft in Ebene 1 (Quest) und Ebene 2 (PC), dazu Spiegelbild, Schaupuppe und Händler im Schloss. Auf einer echten Quest wurde nichts getestet.

Quelle: `mondschloss/Quelle` (Baukasten, neu `m_saeule.py`), `Quelle/kassetten.py` (Deckenbilder), `Quelle/werkzeuge` (Mess- und Bauskripte), `tools/assets/figurfern.mjs` (Fernlisten der Figuren).
