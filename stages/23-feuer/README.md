# Echtes Feuer und schönere Schlossmöbel auf der Quest

![Vorher und nachher](Bilder.jpg)

## Das ist neu

- **Alle Flammen brennen echt:** Lagerfeuer, Kamin, Fackeln, Feuerbecken, Feuerkörbe, Schmelzofen, Ballonbrenner und die Feuerwand im Höllentor zeigen jetzt eine Bildfolge aus einer eigenen Strömungssimulation: Zungen lösen sich, Rauchfeuer wirbelt nach, Funken steigen auf. Vorher waren es feste Zackenkegel, die nur wackelten.
- **Kerzen:** Tropfenform mit blauem Fuß, Docht und Lichthof, jede flackert für sich. Das gilt für Kerzenständer, Kronleuchter, Laternen, Grubenlampe und die Kerzen im Schloss.
- **Räumlich in VR:** Große Feuer bestehen aus mehreren Lagen an verschiedenen Stellen. Sie drehen sich zum Betrachter und neigen sich, wenn man von oben hineinschaut.
- **Flammen schwingen mit:** Hängt eine Laterne oder ein Leuchter, bleibt die Flamme beim Pendeln genau im Gehäuse.
- **Bessere Schlossmöbel auf der Quest:** Kamin (jetzt mit Ziegeln), Laternen, Pflanzen, Kessel, Banner, Käfig, Kerzenstumpf, Holzscheite, offenes Buch und Rahmenleisten kommen neu aus der PC-Fassung.

## Einbauen

Der Patch setzt auf `main` bei `6f52927` auf.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (`feuer/` ist neu, `mondschloss_mobil_plus.glb` und `mondschloss_mobil_fern.bin` ersetzen die bisherigen Dateien).
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` bleibt gleich, das Feuerbild lädt schon das Schloss.

Gut zu wissen:

- `v2/js/feuer.js` ersetzt nach dem Laden eines Kits alle Netze mit einem Stoff `*_Flamme` an derselben Stelle und in derselben Größe. **Neue Modelle brauchen dafür nichts Besonderes.** Bausteine, deren „Flamme“ etwas anderes ist (Kristall, Trank, Fenster, Lichterkette), stehen in der Liste `NIE`.
- Fehlt das Bild, bleiben die bisherigen Flammen.
- Der Feuerstoff wird je Welt in einem Zeichenaufruf gezeichnet und trägt `userData.feuer`. Wer Stoffe einer Ebene umfärbt, lässt ihn aus (so in `erzherz.js` und `glutthron.js`).
- In Ebene 4 schwebte eine Lichtkugel über jedem Feuer; mit dem neuen Feuer ist sie nur noch ein sanfter Schein (`world4.js`).
- In `mondschloss.js` fehlte ein Import (`moveMaterial`), das ist mit behoben.

## Gemessen und geprüft

- Schloss und alle fünf Ebenen auf PC und in der Quest-Fassung (`?leicht=1`) an den Feuerstellen angesehen: keine Fehler, keine fehlenden Dateien.
- Quest im Schloss mit den neuen Möbeln höchstens 240 000 Dreiecke und 107 Aufrufe (vorher 222 000 und 107). Die Flammen selbst brauchen weniger Dreiecke als die alten Kegel.
- Größe: `feuer/` 0,55 MB (davon lädt die Quest 0,14 MB), `mondschloss_mobil_plus.glb` 1,8 MB statt 0,6 MB.

Quelle: `Quelle/flammen.py` rechnet die Strömung (drei Feuerarten, 64 Bilder als nahtlose Schleife), `Quelle/blatt.py` packt sie in ein Bild (Rot Fackel, Grün Lagerfeuer, Blau Feuerwand).
