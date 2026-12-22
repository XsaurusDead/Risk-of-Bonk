# Offene Arbeiten, Stand 22.12.2026, 18:10 Uhr UTC

Live im Spiel: `runenwaechter` main `9c75cfd` (Stages 2 bis 5 und Zauberbilder, Paket `stages/gesamt-2-bis-5`). Weiter geht es nach dem Zurücksetzen des Nutzungslimits. Ist alles fertig und geprüft, gehen die Pakete an die Sitzung „VR-Spiel entwickeln“; sie baut sie ein.

Arbeitsskripte dieser Runde: `werkstatt/arbeitsplatz/` (Pfade in den Skripten zeigen auf den alten Arbeitsordner). `setz.sh`, `pruefalle.sh`, `kampfalle.sh`, `reihe.cjs` = Zusammenführen und Testen.

## Grundlage

- Neue Basis für alle Spielkopien ist `9c75cfd` oder neuer, nicht mehr `806bfc3`. Die alten Kopien `rw_2` bis `rw_6` kennen weder Weitstufe noch `gangart()` noch das Ausschwingen aus `main`.

## Hub-Bilder (`0-zauberbilder`)

- README, Galerie, Vorher/Nachher-Bilder, Messwerte in `doku.json`.

## Stage 2 (`2-reifkrone`)

- Burg: Loch im Geländer, gestreckte Turmtextur in der Quest-Fernstufe, graues Pflaster, goldene Rahmen.
- Lager und Mine: Fassdeckel, Stammenden in den Fernstufen. Die Arbeit daran wurde mittendrin unterbrochen: erst prüfen, ob die Quellen vollständig sind und bauen.
- Loch in `SiegelBruch_fern`. Füße des Kolosses beim Sprung (−0,52 m unter dem Boden). Rüstung soll kräftig dunkelblau bleiben.
- Drei Karten prüfen, alle Bossangriffe im Kampf ansehen.

## Stage 3 (`3-erzherz`)

- Dunkle Flecken am Boden weicher machen. Schlussbilder auf drei Karten, PC und Quest. Kampf an begehbaren Stellen (`kampf3.cjs`), Auftauchen des Grubenritters, Tarnung der Truhe. Lauf ohne Kit. Schrittweiten ins README.

## Stage 4 (`4-duenenglanz`)

- Sandfall, Sandwirbel und Kisten liegen neu in `Quelle/`, sind aber nicht im Kit. Neuer durchscheinender Stoff `DG_Staub`: Durchsicht und Helligkeit im Spiel prüfen.
- 48 Grabmodelle mit den letzten Änderungen neu bauen, `QUEST_FEIN` nur wo nötig, Bernstein kräftiger leuchten lassen (`emissive` etwa 0,55 / 0,14 / 0,01).
- Truhendeckel (`DG_Truhe_Teil0`), Namen der Beute, Trefferzonen, übrige Bossangriffe (Volley, Swarm, Roar) prüfen.

## Stage 5 (`5-glutthron`)

- Kreaturen neu bauen: `zaehme()` gegen umschlagende Halskette des Höllenhunds, Ranke des Sonnenauges, Glutkobra. Fingerknochen des Kobolds auf der Quest.
- `glutthron.js`: `GRENZEN` auf PC fest [8.5, 24], gross [19, 50], wand [12, 52]; `hz * 0.86` auf `hz * 0.58`. Danach Dreiecke messen (Ziel PC unter 1,2 Mio., Quest unter 450.000, möglichst 250.000).
- Fernsteiger des Geysirs, Magmagolem im Kampf ansehen.

## Für alle Stages 2 bis 5

- Weitstufe (`weitstufe.mjs`) und Fernstufe der Figuren (`figurstufe.mjs`), `gangart()` für die Gegner.
- Doku: README mit Trefferzeit je Bewegung, Lauftempo und Absinken beim Tod, Katalog, Galerie, `manifest.json`, Vorher/Nachher, `einbau.sh` gegen den neuesten Spielstand, deutsche Liste.
- Morgenhain-Galerie: Spinne mit neuer Sterbebewegung.
- Zum Schluss alles zusammen testen: Ansichten, Kämpfe, alle Ebenen nacheinander, glTF-Prüfer, `sprung.py`.
