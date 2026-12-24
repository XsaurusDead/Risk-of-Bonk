# Quest-Figuren und Ferne

![Vorher und neu](Bilder.jpg)

## Das ist neu

- **Eulen und Huhn:** Waldkauz, Schneeeule, Schlosseule und Huhn haben jetzt gemalte Federn mit Binden und Kiel statt glatter Schuppen. Das gilt für PC und Quest.
- **Rund 60 Figuren der Quest-Fassung haben korrigierte Farben:** An manchen Stellen zeigte die Haut Farbe von einer ganz anderen Körperstelle, etwa helle Striche oder dunkle Flecken. Betroffen waren Tiere, Gegner und einige Magier. Form und Bewegung sind gleich geblieben.
- **Frostriese (Quest):** Durch den Fellumhang sieht man nicht mehr hindurch, und die Reife an den Oberarmen sind geschlossen.
- **Tiere und Gegner in der Ferne:** Der Igel verlor aus der Entfernung seine Stacheln, und sein Apfel schwebte. Katze, Hase und Pinguin verloren die Augen, der Sonnenwächter seine Ringe. Das ist behoben.
- **Möbel des Schlosses in der Ferne (Quest):** Säulen, Banner und Regale behalten Form und Farbe. Ihre Fernfassungen sind neu ausgewählt, nach dem Bild statt nach festen Regeln.
- **Ebene 1 auf der Quest ist leichter:** Ab etwa 60 Metern zeigt sie eine vierte, sehr sparsame Stufe. Der schwerste Blick sinkt dadurch deutlich (Tabelle unten).

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `d133efb`). Er ändert acht Dateien in `v2/js`, dazu `tools/assets` und `docs/ASSETS.md`.
2. Den Inhalt von `v2/assets/` kopieren.
3. `node tools/fassung.mjs`.

**Patch und Dateien gehören zusammen.** Die vier neuen Dateien `…_horizont.bin` lädt das Spiel nur mit dem Patch.

**Dein neues Schloss und das geteilte Möbel-Kit sind berücksichtigt:** Fernstufen und Rückseiten gibt es passend für beide Teile (`mondschloss_mobil…` und `mondschloss_haus_mobil…`), geteilt mit deinem `kit_teilen.py`. Die Rückseiten sind für die neuen Standorte der Möbel gerechnet. Die Kits selbst (`.glb`) bleiben, wie sie sind. **Wird das volle Kit neu geteilt,** die beiden Quest-Listen aus `Quelle/` nehmen. Im Stand `8d13314` liegen noch die alten. Zwei kleine Änderungen am alten Schloss aus diesem Paket sind entfallen, weil es sie dort nicht mehr braucht.

**Nach einem Neubau:**

- Kit der Ebene 1 (Quest), seine Fernstufen oder Rückseiten geändert: als Letztes `tools/assets/horizont.mjs` ausführen.
- Eine Figur für die Quest neu vereinfacht: `tools/assets/figurflick.sh <pc.glb> <quest_mobil.glb>` ausführen, danach die Fernliste und die Rückseiten der Figur neu rechnen.

## Gemessen und geprüft

| 256 Blicke je Ebene, Quest | schwerster Blick vorher | neu |
|---|---|---|
| Ebene 1 | 497k | 419k |
| Ebene 2 | 451k | 453k |
| Ebene 3 | – | 442k |
| Ebene 4 | – | 400k |
| Ebene 5 | – | 409k |
| Schloss (24 Blicke) | 399k | 398k |

Angaben in Dreiecken, Richtwert 450k. In Ebene 2 liegt ein einziger Blick in der Boss-Arena knapp darüber. Das nächste Paket macht die Fernstufen aller Ebenen leichter.

| Dreiecke je Figur | PC | Quest |
|---|---|---|
| Eulen | etwa 8.450 | etwa 3.700 |
| Huhn | 7.400 | 3.400 |

Zum Laden kommen auf der Quest rund 1,1 MB über alle Ebenen zusammen hinzu, am PC 0,3 MB.

Alle Ebenen und das Schloss wurden in beiden Fassungen gestartet: keine Fehler, keine fehlenden Dateien. In der Testumgebung meldet main selbst, dass der Browser eine Erweiterung zum Vorab-Übersetzen nicht kennt. Das hat mit diesem Paket nichts zu tun. Auf einer echten Quest wurde nichts getestet.
