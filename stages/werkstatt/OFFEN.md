# Offene Arbeiten, Stand 22.12.2026, 20:40 Uhr UTC

Live im Spiel: `runenwaechter` main `9c75cfd` (Stages 2 bis 5 und Zauberbilder, Paket `stages/gesamt-2-bis-5`). Weiter geht es nach dem Zurücksetzen des Nutzungslimits. Ist alles fertig und geprüft, gehen die Pakete an die Sitzung „VR-Spiel entwickeln“; sie baut sie ein.

Arbeitsskripte dieser Runde: `werkstatt/arbeitsplatz/` (Pfade in den Skripten zeigen auf den alten Arbeitsordner). `setz.sh`, `pruefalle.sh`, `kampfalle.sh`, `reihe.cjs` = Zusammenführen und Testen.

## Regeln für diese Runde

- **Volle Qualität, kein Eilbetrieb mehr.** Alles High Poly, fein ausgearbeitet und lebendig animiert, so filigran wie Mondschloss und Morgenhain. Nichts abkürzen, jedes Modell und jede Bewegung selbst im Bild ansehen.
- **Basis:** Die Spielkopien `rw_2` bis `rw_6` stehen jetzt alle auf dem Live-Stand `9c75cfd` (enthält alle Stages, Hub-Bilder, Wasser, Weitstufe, `gangart()`). Der alte Stand jeder Kopie ist als Marke `alt_rw_<n>` gesichert (`git show alt_rw_2:…`). `einbau.sh <Ordner> <Spielkopie> 9c75cfd`.
- **Nur eigene Dateien ändern.** In gemeinsamen Dateien (`view.js`, `assets.js`, `fauna.js`, `hd.js`, `rune-*.js`) nur kleine, unabhängige Zeilen, im README genannt: Die Pakete werden am Ende zusammengesetzt.
- **Ladezeit zählt.** Auf der Quest wird teils fast doppelt so viel geladen wie früher. Was das neue Kit ersetzt, darf nicht mehr geladen werden (`raureif`, `nordlicht`, `sonnengrab`, `sonnenfeuer`, `glutkrone`, `stage2`, `erzlicht`), solange das neue Kit da ist. Fehlt es, bleibt der alte Weg.
- **Warteschlange:** Bilder und Bauten nur über `tools/schwer.sh`. `gross` nimmt jetzt erst den Bildplatz, dann die Bausperre. Drei Bildplätze. Nicht mehr als drei eigene Aufträge gleichzeitig einreihen, überholte Aufträge abbrechen.
- **Zwischenstände sichern:** Fertige Teile sofort in den Paketordner und lokal in `rw_<n>` committen, damit bei einem Abbruch nichts verloren geht. Nicht pushen.
- **Last:** weite Blicke auf der Quest höchstens 450.000 Dreiecke, Ziel 250.000 und 150 Aufrufe; PC höchstens 1,2 Mio.

## Grundlage

- Nicht mehr `806bfc3`: Die alten Kopien kannten weder Weitstufe noch `gangart()` noch das Ausschwingen aus `main`.

## Hub-Bilder (`0-zauberbilder`)

- README, Galerie, Vorher/Nachher-Bilder, Messwerte in `doku.json`.
- Bilder in Nebenräumen werden auch durch Wände gezeichnet: Sichtprüfung aus `hub.js` an `zauber.update` geben. Kits erst laden, wenn das den Start nicht verzögert.

## Stage 2 (`2-reifkrone`)

- Burg: Loch im Geländer, gestreckte Turmtextur in der Quest-Fernstufe, graues Pflaster, goldene Rahmen.
- Lager und Mine: Fassdeckel, Stammenden in den Fernstufen. Die Arbeit daran wurde mittendrin unterbrochen: erst prüfen, ob die Quellen vollständig sind und bauen.
- Loch in `SiegelBruch_fern`. Füße des Kolosses beim Sprung (−0,52 m unter dem Boden). Rüstung soll kräftig dunkelblau bleiben.
- Drei Karten prüfen, alle Bossangriffe im Kampf ansehen.
- Warnungen zu `RK_Flamme`, `RK_Fenster`, `RK_Atlas`, `RK_Lila` (Fernfassung mit eigenem Stoff) lösen. Alte Dateien `raureif` und `nordlicht` nicht mehr laden. Schlosshof auf der Quest nachmessen.

## Stage 3 (`3-erzherz`)

- Dunkle Flecken am Boden weicher machen. Schlussbilder auf drei Karten, PC und Quest. Kampf an begehbaren Stellen (`kampf3.cjs`), Auftauchen des Grubenritters, Tarnung der Truhe. Lauf ohne Kit. Schrittweiten ins README.
- An Gangecken fehlen kurz schmale Streifen Fels: Das Sichtfeld blendet Zellen zu früh aus, Rand prüfen.

## Stage 4 (`4-duenenglanz`)

- Sandfall, Sandwirbel und Kisten liegen neu in `Quelle/`, sind aber nicht im Kit. Neuer durchscheinender Stoff `DG_Staub`: Durchsicht und Helligkeit im Spiel prüfen.
- 48 Grabmodelle mit den letzten Änderungen neu bauen, `QUEST_FEIN` nur wo nötig, Bernstein kräftiger leuchten lassen (`emissive` etwa 0,55 / 0,14 / 0,01).
- Truhendeckel (`DG_Truhe_Teil0`), Namen der Beute, Trefferzonen, übrige Bossangriffe (Volley, Swarm, Roar) prüfen.
- Die Decke der Pyramidenräume wirkt schwarz: Als gemalte Sternendecke mit sichtbaren Balken ausarbeiten, nachtblau statt schwarz. Der Sandring der Oase steht im Wasser: Ufer anpassen. Alte Dateien `sonnengrab` und `sonnenfeuer` nicht mehr laden.

## Stage 5 (`5-glutthron`)

- Kreaturen neu bauen: `zaehme()` gegen umschlagende Halskette des Höllenhunds, Ranke des Sonnenauges, Glutkobra. Fingerknochen des Kobolds auf der Quest.
- `glutthron.js`: `GRENZEN` auf PC fest [8.5, 24], gross [19, 50], wand [12, 52]; `hz * 0.86` auf `hz * 0.58`. Danach Dreiecke messen (Ziel PC unter 1,2 Mio., Quest unter 450.000, möglichst 250.000).
- Fernsteiger des Geysirs, Magmagolem im Kampf ansehen.
- **Die Halle ist zu dunkel, Lava und Boden sind schwer zu unterscheiden.** Mehr Fülllicht in Halle und Gängen, hellere Lava, ruhigere Fugen, klare Kante zwischen Boden und Lava. Der Startraum liegt auf der Quest über 400.000 Dreiecken. `glutkrone` nicht mehr laden.

## Für alle Stages 2 bis 5

- Weitstufe (`weitstufe.mjs`) und Fernstufe der Figuren (`figurstufe.mjs`), `gangart()` für die Gegner.
- Doku: README mit Trefferzeit je Bewegung, Lauftempo und Absinken beim Tod, Katalog, Galerie, `manifest.json`, Vorher/Nachher, `einbau.sh` gegen den neuesten Spielstand, deutsche Liste.
- Morgenhain-Galerie: Spinne mit neuer Sterbebewegung.
- Zum Schluss alles zusammen testen: Ansichten, Kämpfe, alle Ebenen nacheinander, glTF-Prüfer, `sprung.py`.
