# Zauberstäbe ohne Lücken, Relief richtig herum

![Vorher und nachher](Bilder.jpg)

## Das ist neu

- **Lücken geschlossen:** 19 Zauberstäbe, 23 Anhänger und die Beute (Tränke, Münzen, Schlüssel, goldene Schriftrolle, Beutestrahl) hatten offene Rohrenden und einzelne nach innen gedrehte Kristallflächen. Dort sah man durch den Stab hindurch. Alle Enden haben jetzt einen Deckel, die Kristallflächen zeigen nach außen.
- **Dünne Teile sind beidseitig:** Federn, Blätter, Flügel und Glockenränder verschwinden nicht mehr, wenn man sie von hinten sieht. Die Rückseite ist etwas dunkler.
- **Relief richtig herum:** Das Oberflächenrelief lag im ganzen Spiel kopfüber im Licht (die Senkrechte der Reliefbilder war vertauscht). Buckel sahen von oben beleuchtet wie Dellen aus, an Texturgrenzen gab es harte Lichtkanten, zum Beispiel in Orins Kopftuch. Das betraf Figuren, Bauten, Gegner, Stäbe, Handschuhe, die Dielen im Schloss und die Böden der Ebenen 4 und 5. Es ist an der Wurzel behoben, neue Modelle brauchen nichts Besonderes.

## Einbauen

Der Patch setzt auf `main` bei `567d3d2` auf.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (`zauberstaebe/` und `schatzkammer/`, gleiche Dateinamen wie bisher).
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` bleibt gleich, es gibt keine neuen Dateinamen.

Zu beachten:

- **Eigene Materialien mit Relief aus einer GLB-Datei** müssen `normalScale` vom geladenen Material übernehmen (`m.normalScale.copy(s.normalScale)`). Der Lader kehrt dort das Vorzeichen um; wer `new Vector2(0.9, 0.9)` setzt, dreht das Relief wieder um. `toLambert` in `assets.js` und `ladeMagier` in `mages.js` machen das jetzt so.
- Geändert sind `assets.js`, `staebe.js`, `mages.js`, `hub.js`, `duenenglanz.js` und `glutthron.js`, je ein bis drei Zeilen.

## Gemessen und geprüft

- Rückseiten, die man durch Lücken sieht (Bildpunkte im Schnitt über alle Blickrichtungen): Eisbruch 438 auf 3, Nachtwache 355 auf 25 (nur noch Flügelränder), Knochen 340 auf 4, Donnerkeil 253 auf 4.
- Alle 19 Stäbe in Ruhe, dazu Zeichnen, Ladung und Wirken an zwölf Stäben und die Quest-Fassung angesehen, ebenso alle Anhänger und die Beute.
- Spieltest in VR-Haltung auf PC (Ebene 1) und Quest (Ebene 2) mit gezeichneter Rune, dazu die Ebenen 1, 4 und 5 vorher und nachher: keine Fehler, keine fehlenden Dateien. Die Last ist bei zehn von zwölf Blicken gleich, bei zweien 20 000 Dreiecke höher.
- Größe: `zauberstaebe/` 19,2 MB statt 18,9 MB.

Gebaut werden die Modelle wie bisher in `15-zauberstaebe/Quelle` (neu: `deckel.py`) und `16-schatzkammer/Quelle`.
