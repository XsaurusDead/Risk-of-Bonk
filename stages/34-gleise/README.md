# Gleise der Mine: Schotterbett und richtiges Schienenprofil

![Vorher und neu](Bilder.jpg)

## Das ist neu (Ebene 3)

- **Schotterbett:** Zwischen den Schwellen liegen jetzt kantige Steine und Kohlebrocken. Auf der Quest gab es vorher keine, am PC nur wenige.
- **Schienen auf der Quest:** Fuß, Steg und Kopf statt eines einfachen Balkens, dazu runde Schwellenkanten wie am PC.
- **Abgerissenes Gleis:** am PC mit mehr Schotter. Auf der Quest bleibt es, wie es war.

Länge, Spurweite, Schwellenabstand und Bewegungen sind gleich geblieben. Hitboxen und Loren sind nicht betroffen.

## Einbauen

Nach Paket 33 einbauen, `erzherz_mobil_plus` enthält dessen Truhendeckel.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (4 Dateien, alle ersetzen gleichnamige). Code ändert sich nicht.
2. **Rückseiten:** In `erzherz_plus` haben sich nur `EH_Gleis` und `EH_Gleis_Bruch` geändert, in `erzherz_mobil_plus` nur `EH_Gleis`.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neue Dateinamen gibt es nicht.

Bausatz und `_fern.bin` gehören immer zusammen.

## Gemessen und geprüft

| Baustein | Dreiecke vorher | neu | erste Fernstufe vorher | neu |
|---|---|---|---|---|
| Gleis, Quest | 446 | 1.681 | 424 | 1.328 |
| Gleis, PC | 4.796 | 5.920 | 1.334 | 3.354 |
| Abgerissenes Gleis, PC | 4.264 | 4.999 | 1.841 | 2.234 |

256 Blicke in Ebene 3 (Dreiecke / Zeichenaufrufe). Keine Fehler, keine fehlenden Dateien.

| Fassung | vorher, teuerster Blick | neu, teuerster Blick | vorher, 90 % der Blicke unter | neu, 90 % unter |
|---|---|---|---|---|
| Quest | 381k / 100 | 388k / 100 | 280k | 289k |
| PC | 1.254k / 99 | 1.276k / 99 | 888k | 902k |

Im Spiel auf Quest- und PC-Fassung angesehen. Auf einer echten Quest wurde nichts getestet.

## So entstanden

Quelle: `gleis` und `gleis_bruch` in `3-erzherz/Quelle/m_technik.py`, volle Modelle in `3-erzherz/Modelle/`. Verkleinert mit `PFX=EH FARBE=0.05 node tools/assets/kit_schonend.mjs`:

- PC aus den vollen Modellen (`tools/assets/voll_kit.mjs`): `Gleis:4999:0.006:0.03:0.12 Gleis_Bruch:4999:0.006:0.03:0.12`
- Quest aus der PC-Stufe des Baukastens (`werkstatt/bauen.py 3-erzherz Gleis --kit --nur=pc`): `Gleis:1100:0.006:0.03:0.12`
