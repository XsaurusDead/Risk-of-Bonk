# Neue Gesichter und Mimik für alle Magier, Skins und Händler Mirko

![Vorher links, nachher rechts](Bilder.jpg)

## Das ist neu

- **Alle zehn Magier, Händler Mirko und die 50 Prunk-Skins haben neue Gesichter:** geformte Lider mit Wimpern, Tränenwarze und Lidfalte, Lippen mit Amorbogen, Zähne und Zunge, Wangen und Nasenflügel, dazu Brauen, Bärte und Fell aus einzelnen Strähnen. Fuchs Tiko und Schakal Orin haben richtige Schnauzen mit Lefzen, Tasthaaren und Zahnreihe.
- **Mimik:** sechs neue Gesichtsknochen (Kiefer, Mund, zwei Mundwinkel, zwei Brauen). Wer angesehen wird, hebt kurz die Brauen und lächelt. In den Bewegungen sprechen, lachen und staunen die Figuren mit.
- **Glanzpunkte in den Augen:** kleine Lichtreflexe, die beim Umherschauen fast stehen bleiben und beim Blinzeln unter dem Lid verschwinden.
- **Lippen bewegen sich zur Stimme:** Spricht ein Mitspieler im Koop über den Sprachchat, bewegt seine Figur den Mund.
- **Kragen und Halsausschnitt** sind auch auf der Quest glatt und geschlossen.
- Größe, Namen, Bewegungen, Schmuckknoten und Trefferflächen sind gleich geblieben.

## Einbauen

Der Patch setzt auf `main` bei `2ecea34` auf und ändert `v2/js/blick.js`, `v2/js/voice.js`, `v2/js/main.js` und `docs/ASSETS.md`.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren. Alle Dateien ersetzen gleichnamige, es kommt keine neue dazu.
2. Im Spielordner `git apply Einbau/einbau.diff`.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` bleibt gleich.

**Wichtig:** Figuren und Farbbilder gehören zusammen, bitte immer den ganzen Ordner `magier/` ersetzen. Die Dateien nicht mit gltf-transform bearbeiten, Blick und Mimik suchen die Knochen über ihre Namen. Ältere Figuren ohne Gesichtsknochen laufen weiter, dann ohne Mimik.

## Gemessen und geprüft

- Alle 61 Figuren (10 Magier, Mirko, 50 Skins) in PC- und Quest-Fassung aus der Nähe angesehen, dazu Blinzeln, Lachen und Seitenansicht.
- Im Spiel mit drei nachgestellten Mitspielern stehen, zaubern und laufen lassen (Ebene 1 am PC, Ebene 2 mit `?leicht=1`): keine Fehler, keine fehlenden Dateien.
- Die Bildkarten im Skin-Laden (`Karten.webp`) sind neu gerechnet.
- Je Figur ein Zeichenaufruf mehr für die Glanzpunkte (48 Dreiecke, nur bis 9 m). Samt Effekten hat eine Figur am PC 64.000 bis 82.000 Dreiecke, auf der Quest 25.000 bis 35.000.
- Ordner `magier/`: 144 MB (vorher 148 MB). Geladen wird weiterhin nur, was zu sehen ist.

Quelle: `stages/13-runenmagier/Quelle` (`antlitz.py`, `tiergesicht.py`, `haar.py`, `figur.py`) und `stages/19-prunkskins/Quelle`. Bauen mit `python3 magierbau.py [Namen]` und `python3 prunkbau.py [Name_Skin]`.
