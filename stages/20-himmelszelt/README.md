# Himmelszelt: Himmel, Wolken, Nebel und Wetter neu

Alle Himmel, Gestirne, Wolken, Nebel und Wetterlagen des Spiels sind neu, im Schloss und in allen fünf Ebenen. Alles ist animiert und passt sich dem Licht, dem Gelände und den Dächern an.

![Himmel und Wetter](Bilder.jpg)

![Vorher und nachher](Bilder/vergleich.jpg)

## Das ist neu

**Himmel und Gestirne**
- Sonne mit wanderndem Strahlenkranz, an Frosttagen mit Halo und Nebensonnen, im Herbst mit Regenbogen.
- Mond mit Kratern, fünf Planeten mit Ringen und Lufthülle, Milchstraße, Galaxien, Sternbilder, Komet und Sternschnuppen, dazu ein Schwarzes Loch.
- Sonnenfinsternis mit Korona, Polarlicht über dem Frostschloss.
- Schlosskuppel und Schlossfenster zeigen denselben Nachthimmel. In den Fenstern liegt ein Tal mit See und Dorflichtern, an den Scheiben wachsen Eisblumen.

**Wolken und Nebel**
- Wolken sind als Volumen vorgerechnet und werden von Sonne, Mond und Blitzen aus der richtigen Richtung beleuchtet. Sie ziehen und ihre Schatten wandern über das Gelände.
- Der Dunst nimmt zur Sonne hin deren Farbe an. Ferne Berge gehen ohne Kante in den Himmel über. Bodennebel füllt Senken.
- **Todesnebel:** eine wogende Wand mit Glimmen darin, je Ebene in eigener Farbe. Wer hineingerät, sieht Fetzen vorbeiziehen.

**Wetter**
- **Gewitter:** Regen mit Vorhängen in der Ferne, Spritzer auf Boden und Dächern, verzweigte Blitze, Wetterleuchten und brennende Bäume. Unter Dächern bleibt es trocken.
- **Nacht und Herbst:** Bodennebel, Glühwürmchen, Irrlichter, wirbelndes Laub.
- **Frostschloss:** Schneeflocken, Schneefegen am Boden und ein Schneesturm mit tiefer Wolkendecke.
- **Mine:** Nebelteppich in der Nebelgrube, Staub in den Lichtschächten, Glut in den Lavastollen.
- **Wüste:** Sandsturm und Glutsand mit wälzender Decke, Staubteufel, eine Milchstraße aus Leuchtwürmern, Lichtstrahlen im Sonnenschacht.
- **Höllenschlund:** glühende Rauchdecke, Schwaden und Funken.

## Einbauen

Der Patch setzt auf `main` bei `0e617cb` auf (nach den Prunk-Skins).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (neuer Ordner `himmel/`, 38 Bilder, 16 MB; die Quest lädt davon nur die Fassungen mit `_m`, zusammen 3,9 MB).
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ist schon neu berechnet und im Patch.

Zu beachten:

- **`luft.js` muss vor den Materialien geladen sein.** `lader.js` holt es als Erstes, bitte so lassen. Es erweitert den Nebel von three für alle Materialien auf einmal.
- **Farben von Himmel, Dunst und Wetter sind Bildschirmfarben** (0 bis 1). Die Farbe am Horizont ist die Nebelfarbe der Welt. Beide stehen in `stimmungen.js`.
- **Dachkarte:** `wetter.js` nimmt gelegentlich ein kleines Höhenbild von oben auf, damit Regen und Schnee auf Dächern und Boden enden. `mesh.userData.dach = false` nimmt ein Objekt davon aus, `true` erzwingt es.
- **Neue Himmelsteile** brauchen `userData.himmel = true`, dann erscheinen sie auch in der Wasserspiegelung.
- **Mehrspieler:** keine neuen Nachrichten. Wetter und Himmel rechnet jedes Gerät selbst.
- **„Blitze gedämpft“** in den Einstellungen gilt auch für die neuen Blitze und das Glimmen im Todesnebel.
- **Fehlen die Bilder,** erscheinen Himmel und Wetter wie vorher.

## Dateien

- `v2/js/himmel.js` (neu): Kuppel, Wolken, Gestirne, Polarlicht, Finsternis, Schlossfenster.
- `v2/js/luft.js` (neu): Dunst, Bodennebel und Wolkenschatten für alle Materialien.
- `v2/js/wetter.js` (neu): Regen, Schnee, Sand, Laub, Staub, Nebel, Decken, Blitze, Todesnebel, Dachkarte.
- `v2/js/stimmungen.js` (neu): Farben und Einstellungen je Stimmung.
- Alle anderen Dateien in `v2/js/` sind nur daran angeschlossen.
- `Quelle/`: rechnet die Bilder (`alles.sh`, danach `wolken.py`, `atlas.py` und `packen.py`), dazu die Prüfwerkzeuge.

## Gemessen und geprüft

Quest-Fassung, vier Blickrichtungen je Wetterlage, jeweils die teuerste:

| Ebene | Dreiecke | Aufrufe |
| --- | --- | --- |
| Offenes Grasland (vier Wetterlagen) | 289.000 | 135 |
| Frostschloss (drei Wetterlagen) | 356.000 | 135 |
| Nebelgrube | 135.000 | 68 |
| Versunkene Wüste (drei Wetterlagen) | 315.000 | 85 |
| Höllenschlund | 177.000 | 37 |

- **Bildzeit:** Auf einem Rechner ohne Grafikkarte braucht die Quest-Fassung gegenüber vorher 2 % (Höllenschlund) bis 17 % (Gewitter) mehr, im Sandsturm grob 30 %. Danach wurden die Wolkendecken der Wüste und des Höllenschlunds noch vereinfacht. Auf der Brille kann das Verhältnis anders sein. Wenn es dort ruckelt, zuerst `n` und `dichte` der Wetteraufrufe in `mood1.js`, `mood2.js` und `mood4.js` senken.
- Ohne Fehler und ohne fehlende Dateien: Schloss und alle Ebenen, PC und Quest-Fassung.
- Bild für beide Augen, PC-Nachbearbeitung und Rückfall ohne Bilder (im Grasland) angesehen, dazu eine Runde mit drei nachgestellten Mitspielern.
- Sechsmal zwischen drei Ebenen gewechselt: Der Speicher bleibt gleich.
- Patch und Bilder auf eine frische Kopie von `main` gespielt und dort gestartet.
- **Nicht geprüft:** auf einer echten Brille und mit echten Mitspielern über das Netz.
