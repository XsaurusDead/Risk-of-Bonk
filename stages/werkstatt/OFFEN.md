# Offene Arbeiten, Stand 23.12.2026

Alle Pakete aus `AUFTRAG.md` sind fertig und an die Sitzung „VR-Spiel entwickeln“ geschickt. Sie baut sie in dieser Reihenfolge ein; das letzte Paket ist `18-nachbesserungen`.

## Nur mit Gerät prüfbar

- Auf einer echten Brille spielen: Lesbarkeit der Tafeln, Haltung der Hände, flüssiges Bild in Ebene 1 und im Schloss.
- Mehrspieler mit zwei Geräten: Bosse, Beute, Tafeln.

## Bekannt

- Ebene 1 liegt am PC bei weiten Blicken mit bis zu 1,8 Mio. Dreiecken über dem Richtwert von 1,2 Mio. In der Quest-Fassung sind es höchstens 438.000 (Grenze 450.000).
- Die Bedienung des Buchs in der linken Hand (geschlossen, Werte erst nach dem Öffnen) baut die Sitzung „VR-Spiel entwickeln“.

## Regeln für neue Arbeiten

- Nur eigene Dateien ändern. In gemeinsamen Dateien (`view.js`, `assets.js`, `fauna.js`, `hd.js`, `rune-*.js`) nur kleine, unabhängige Zeilen, im README genannt.
- Was ein neues Kit ersetzt, wird nicht mehr geladen, solange das neue Kit da ist. Fehlt es, bleibt der alte Weg.
- Last: Quest höchstens 450.000 Dreiecke, Ziel 250.000 und 150 Aufrufe; PC Richtwert 1,2 Mio.
- Nach jedem Modellpaket: `node tools/vorladen.cjs`, dann `node tools/fassung.mjs`.
