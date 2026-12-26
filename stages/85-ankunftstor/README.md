# Paket 85: Felsentor am Ankunftspunkt der Wüste (DG_Ankunftstor)

Ersatz für den roten Durchgang hinter dem Start der Ebene 4: geschichteter Fels mit glühenden Rissen, zwei versunkene Pfeiler mit Schakal und Falke, Türsturz mit Hohlkehle und geflügelter Sonne. Die Risse sind echte Rinnen im Stein, die Glut liegt am Grund und läuft von Gelb über Orange bis Dunkelrot aus.

![Oben Brille, unten PC](Bilder.jpg)

## Einbauen

1. `Einbau/v2/assets/stage4_neu.glb` und `stage4_neu_mobil.glb` **ersetzen** die vorhandenen. Sie passen auf main `2b38c21` (mit der Prachtstraße). Alles, was schon im Bausatz war, ist byteweise unverändert, es kommen nur `DG_Ankunftstor` und `DG_Ankunftstor_fern` dazu. Gleiche Bilder, keine neue Datei. Die leeren `stage4_neu…_fern.bin` bleiben.
2. In `world4.js` (bei „Ankunft“) die Zeile mit `SG_Ankunft` so ändern. Die Vorderseite zeigt nach −z, deshalb die halbe Drehung:

```js
fixed.add('DG_Ankunftstor', M4(A.x, y - 0.05, A.z, A.rot + Math.PI), ck(A.x, A.z));
```

3. **Empfehlung:** in `layout4.js` bei `L.arrival` den Abstand von `3.4` auf `5.4` setzen (beide Stellen). Das Tor ist tiefer als der alte Durchgang. Mit 3,4 m steht man beim Start fast zwischen den Pfeilern, mit 5,4 m sieht man es beim Umdrehen ganz. So habe ich es geprüft. Der Lichtpunkt auf 2,4 m Höhe passt unverändert.

## Maße (Mitte im Ursprung, Boden y = 0)

- Fels 7,4 m breit, 6,5 m hoch, reicht von z = −1,1 (vorn) bis etwa +3,8 (hinten). Die Sandwehen laufen vorn bis z = −2,7 aus.
- Öffnung 3,2 × 3,8 m, der Gang endet bei z = +2,25 an der Rückwand mit dem großen Spalt.
- Für die Kollision, falls gewünscht: zwei Seitenblöcke |x| von 1,6 bis 3,6 und z von −1,5 bis 3,6, dazu die Rückwand |x| < 1,6 ab z = 1,6 (davor liegen Brocken).

## Kosten

| | nah | fern |
|---|---|---|
| Brille | 13.282 Dreiecke | 1.886 |
| PC | 74.902 Dreiecke | 4.431 |

Sieben bewegte Teile: Sonnenscheibe, drei Funkengruppen, dreimal rieselnder Sand. Dateien roh: PC +1,7 MB, Brille +0,4 MB.

## Geprüft

- Auf Brille, VR-Turbo und PC in Ebene 4 vor der neuen Prachtstraße angesehen, von vorn, von der Seite und von hinten. Keine Fehlermeldung, keine fehlende Datei.
- **Nicht geprüft:** eine echte Quest.

## Nebenbei gefunden

Beim Packen runden wir Bildkoordinaten auf eine gemeinsame Schrittweite je Netz. Liegt ein Stück weit weg vom Nullpunkt, bleiben Streifen und Unschärfe in der Textur. `Quelle/u_nah.mjs` behebt das vor dem Packen ohne sichtbaren Unterschied sonst. Ich prüfe jetzt, welche vorhandenen Bausätze betroffen sind.

`Quelle/` enthält das Modell (`m_ankunft.py`) und die Werkzeuge (`einfach.mjs`, `u_nah.mjs`, `anhaengen.mjs`).
