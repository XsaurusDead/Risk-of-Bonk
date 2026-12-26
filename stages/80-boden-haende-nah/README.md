# Paket 80: Boden, Hände und Zauberstab aus der Nähe (Brille)

Was man in der Brille am häufigsten ganz nah sieht, war dort am schlichtesten: der Boden vor den Füßen und die eigenen Hände mit dem Stab. Beides bekommt jetzt Relief und feines Korn. Am PC ändert sich nichts.

![Links bisher, rechts neu: Grasland, Frost, Wüste](Bilder.jpg)

## Einbauen

Passt auf main `f2ef9f5`, mit oder ohne Paket 79. Mit 79 werden die Bilder zusätzlich feiner.

1. `Einbau/code.diff` anwenden (`hd.js`, `morgenhain.js`, `reifkrone.js`, `duenenglanz.js`, `erzherz.js`, `glutthron.js`, `staebe.js`).
2. `Einbau/v2/assets/zauberstaebe/Relief_mobil.webp` kopieren (**neue Datei**, 167 KB).
3. Vorrat und Fassung neu erzeugen. Diese vier vorhandenen Bilder lädt jetzt auch die Brille:
   `morgenhain/MH_Boden_Relief.jpg`, `reifkrone/RK_Boden_Relief.jpg`, `duenenglanz/DG_Boden_Relief.jpg`, `duenenglanz/DG_Fels_Relief.jpg`.

## Was neu ist

| Wo | bisher in der Brille | jetzt |
|---|---|---|
| Boden Grasland, Frost, Wüste | flaches Bild, kein Relief | Relief wie am PC, bis 13 m |
| Fels in der Wüste | flaches Bild | Relief bis 13 m, die Höhlendecke bleibt ohne |
| Boden und Wände der Mine | Relief vorhanden, nah verwaschen | dazu feines Korn bis 5 m |
| Boden im Höllenschlund | Relief mit 1024 Punkten | feines Korn, mit Paket 79 Relief mit 2048 |
| Hände, Ärmel, Stab | nur Farbe | Relief für Leder, Nähte, Stoff und Holz |

**Feines Korn:** Dasselbe Kachelbild wird vor den Füßen ein zweites Mal enger darübergelegt und bis 5 m Abstand ausgeblendet. Es braucht kein zusätzliches Bild. Die Rechnung steht an einer Stelle, `KORN` in `hd.js`.

**Rückfall:** Fehlt ein Reliefbild, bleibt der Boden oder die Hand wie bisher.

## Kosten

- Bildspeicher ohne Bildpacker: 1,3 MiB je Boden-Relief (Wüste 2,7 MiB) und 5,3 MiB für Hände und Stab, zusammen höchstens 8 MiB je Ebene. Mit Packer ist es weniger.

- Im Shader kommen nah zwei Bildzugriffe dazu (Relief und Korn), fern einer. Die Zahl der Dreiecke und Zeichenaufrufe bleibt gleich.
- Falls es auf der echten Quest eng wird: In `hd.js` lässt `KORN = () => ''` nur das Korn weg.

## Geprüft

Testbrowser, Stand main `7f782bd` plus Paket 79 und 80. Auf `f2ef9f5` ist geprüft, dass der Diff passt, allein und nach Paket 79.

- **Brille:** Ebenen 1 bis 5, Bilder von Boden und Händen angesehen, keine Fehler, kein 404.
- **PC:** Ebenen 1, 3, 4 und 5, keine Fehler, kein 404. Boden und Hände nehmen dort den bisherigen Weg.

**Nicht geprüft:** Chipzeit auf einer echten Quest und der Betrieb innerhalb einer VR-Sitzung.
