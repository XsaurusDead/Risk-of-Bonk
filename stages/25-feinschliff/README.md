# Feinschliff: runde Formen, Gesichter und Bemalung in allen fünf Ebenen

![Quest und PC, jeweils vorher und nachher](Bilder.jpg)

## Das ist neu

- **Bausteine aller fünf Ebenen neu aus den vollen Modellen verkleinert**, für PC und Quest. Krüge haben ihr Zickzackmuster zurück, Schädel ihre Augenhöhlen und Zähne, Truhen und Sonnenuhren ihre Ornamente, Ambosse, Räder und Ringe sind rund. Am deutlichsten ist es auf der Quest.
- **Bodenbilder** von Mine, Wüste und Höllenschlund (dazu die Felsbilder) und der Schneeboden neu gerechnet, ohne Klötzchen. Im Höllenschlund laufen die Glutrisse weich aus, am PC mit einem feineren Relief.
- **Wasser in Brunnen und Becken der Wüste** bewegt sich jetzt wie die Teiche: Lichtnetz am Grund, Spiegelung und Glitzern.
- **Dritte Fernstufe** für Ebene 2 (PC und Quest) und Ebene 5 (Quest): Weit entfernte Bausteine kosten deutlich weniger.
- **Schlosskamin:** dichte Fugen zwischen Kaminplatte und Steinen.
- Namen, Maße, Bewegungen und Trefferflächen sind gleich geblieben. Die Kampfarenen sind unverändert.

## Einbauen

Der Patch setzt auf `main` bei `808afb0` auf.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren. Neu sind `duenenglanz`, `erzherz`, `glutthron` und `reifkrone` jeweils mit `_plus` und `_mobil_plus` (`.glb` und `_fern.bin`), `morgenhain_plus` (`.glb` und `_fern.bin`) und `glutthron/GT_Boden_Relief_fein.jpg`. Alles andere ersetzt gleichnamige Dateien.
2. Im Spielordner `git apply Einbau/einbau.diff`.
3. `v2/js/vorrat.js` steht fertig im Patch. Hat sich `main` bei den Dateien der Ebenen inzwischen geändert, bitte `node tools/vorladen.cjs` neu laufen lassen.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen.

**Wichtig:** Jedes Kit und seine `_fern.bin` gehören zusammen, bitte immer beide übernehmen.

## Gemessen und geprüft

Je Ebene 256 Blicke, der teuerste zählt (Dreiecke / Zeichenaufrufe). Keine Fehler, keine fehlenden Dateien.

| Ebene | Quest vorher | Quest neu | PC neu |
|---|---|---|---|
| 1 Grasland | 497k / 148 | 496k / 147 | 1.781k / 165 |
| 2 Frosttal | 496k / 164 | 454k / 162 | 1.081k / 186 |
| 3 Mine | 214k / 92 | 263k / 91 | 1.151k / 99 |
| 4 Wüste | 322k / 104 | 421k / 94 | 1.153k / 99 |
| 5 Höllenschlund | 462k / 58 | 359k / 56 | 1.058k / 58 |

Ebene 4 ist auf der Quest schwerer geworden, bleibt aber unter der Grenze von 450k. Ebene 1 und 2 liegen am teuersten Punkt weiterhin knapp darüber.

Eine Ebene lädt damit auf der Quest 2 bis 8 MB mehr (27 bis 42 MB), am PC 8 bis 21 MB mehr (62 bis 85 MB).

Alle geänderten Bausteine wurden neben dem vollen Modell und der alten Fassung angesehen, dazu Stichproben im laufenden Spiel mit `?leicht=1`.

Quelle: `stages/2-reifkrone` bis `stages/5-glutthron` (`Quelle/`), Werkzeuge in `tools/assets/`.
