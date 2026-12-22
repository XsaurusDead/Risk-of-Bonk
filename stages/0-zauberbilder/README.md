# Zauberbilder · die Gemälde im Magierschloss

Ersatz für alle zehn Gemälde im Hub von Runenwächter 2 (`v2/`). Jedes Bild ist jetzt ein Schaukasten: ein Fenster in eine kleine, gemalt wirkende Welt mit echter Tiefe, in der sich etwas bewegt. 10 Bilder, davon 10 mit Bewegung, zusammen 1,8 Mio. Dreiecke in voller Auflösung.

![Katalog](Katalog.jpg)

| vorher | nachher |
| --- | --- |
| ![Schloss Mondfels vorher](Bilder/schloss_vorher.jpg) | ![Schloss Mondfels nachher](Bilder/schloss_nachher.jpg) |
| ![Mühle am Klarbach vorher](Bilder/muehle_vorher.jpg) | ![Mühle am Klarbach nachher](Bilder/muehle_nachher.jpg) |
| ![Abend am Schwanensee vorher](Bilder/see_vorher.jpg) | ![Abend am Schwanensee nachher](Bilder/see_nachher.jpg) |
| ![Erzmagier Alwin vorher](Bilder/magier_vorher.jpg) | ![Erzmagier Alwin nachher](Bilder/magier_nachher.jpg) |
| ![Sternhexe Liora vorher](Bilder/zauberin_vorher.jpg) | ![Sternhexe Liora nachher](Bilder/zauberin_nachher.jpg) |
| ![Meister Tobin vorher](Bilder/alchemist_vorher.jpg) | ![Meister Tobin nachher](Bilder/alchemist_nachher.jpg) |
| ![Die Silberader vorher](Bilder/mine_vorher.jpg) | ![Die Silberader nachher](Bilder/mine_nachher.jpg) |
| ![Zorn des Aschenbergs vorher](Bilder/vulkan_vorher.jpg) | ![Zorn des Aschenbergs nachher](Bilder/vulkan_nachher.jpg) |
| ![Smargar träumt vorher](Bilder/drachenhort_vorher.jpg) | ![Smargar träumt nachher](Bilder/drachenhort_nachher.jpg) |
| ![Karte der Wandelsterne vorher](Bilder/sternkarte_vorher.jpg) | ![Karte der Wandelsterne nachher](Bilder/sternkarte_nachher.jpg) |
| ![Treppe links in der Halle vorher](Bilder/treppe_vorher.jpg) | ![Treppe links in der Halle nachher](Bilder/treppe_nachher.jpg) |
| ![Treppe rechts in der Halle vorher](Bilder/treppe2_vorher.jpg) | ![Treppe rechts in der Halle nachher](Bilder/treppe2_nachher.jpg) |

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Zauberbilder.html` öffnen. In den Einzeldateien ist die Welt hinter dem Rahmen auf gut einen halben Meter Tiefe zusammengedrückt, damit sie als Modell handlich bleibt. Von vorn sieht sie aus wie im Spiel. Die Bewegung der Teile steckt im Clip `Idle`. Was im Spiel der Shader rechnet, fehlt dort: fließendes Wasser, Lava, Rauch, Flackern und die wandernden Sternbilder.

## Inhalt

- `Modelle/`: zehn GLB-Dateien in voller Auflösung.
- `v2/assets/zauberbilder.glb` und `zauberbilder_mobil.glb`: die Spieldateien für PC und Quest. Jedes Bild enthält darin zwei Dreieckslisten, eine für nah und eine für die Entfernung.
- `v2/js/zauberbilder.js`: Laden, Shader, Bewegung, Blick und Gruß. `Einbau/einbau.diff` zeigt alle Änderungen am Spiel.
- `Quelle/`: das Bauprogramm (`python3 bauen.py --alle --kit`), Aufbau und Stand in `BESTAND.md` und `NOTIZ.md`.
- `manifest.json`: Namen, Maße, Dreiecke.

## Einbauen

Stand des Spiels: Commit `9c75cfd` auf `main`, dort ist die erste Fassung der Bilder schon enthalten. Der Patch ändert nur `v2/js/zauberbilder.js` und zwei Stellen in `v2/js/hub.js`: Die Sichtprüfung geht an die Bilder, und die Laterne genau vor dem Bild über dem Kamin entfällt.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

Fehlt die Kit-Datei, hängen die bisherigen Gemälde an der Wand.

## So funktioniert ein Bild

- **Ein Bild ist ein Netz und ein Zeichenaufruf**, der Rahmen eingeschlossen. Der Shader verwirft alles, was neben der Öffnung liegt. Es braucht keine Maske und keinen zweiten Durchlauf, und in der Brille stimmt die Tiefe für beide Augen.
- **Porträts** atmen, blinzeln und folgen dem Spieler mit Augen und Kopf. Kommt man näher als etwa drei Meter, grüßen sie.
- **Entfernung:** Ab etwa 13 m (Quest: 6,5 m) zeichnet das Spiel nur noch eine schlichte Fassung. Bilder in Nebenräumen, die eine Wand verdeckt, werden nicht gezeichnet; die Prüfung dafür ist `verdeckt()` aus `hub.js`. Hinter dem Rücken des Spielers steht die Bewegung still.
- **Schräger Blick:** Die drei Porträts stehen in einem Raum mit Seitenwänden, die Höhlen sind rundum geschlossen. Wer dicht an der Wand steht, sieht darum keinen leeren Himmel neben der Welt.

## Leistung

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Schloss Mondfels | 246.733 | 70 | 293.935 | 68 | 86.936 | 68 |
| Mühle am Klarbach | 301.831 | 72 | 402.467 | 73 | 90.317 | 73 |
| Abend am Schwanensee | 197.012 | 62 | 248.240 | 62 | 58.339 | 62 |
| Erzmagier Alwin | 401.035 | 72 | 500.087 | 72 | 108.875 | 72 |
| Sternhexe Liora | 434.353 | 148 | 570.823 | 147 | 157.453 | 146 |
| Meister Tobin | 393.613 | 139 | 460.730 | 137 | 125.231 | 137 |
| Die Silberader | 332.319 | 71 | 431.314 | 71 | 94.595 | 71 |
| Zorn des Aschenbergs | 433.503 | 75 | 531.300 | 75 | 112.830 | 75 |
| Smargar träumt | 323.202 | 137 | 399.660 | 134 | 109.988 | 134 |
| Karte der Wandelsterne | 160.865 | 62 | 206.451 | 61 | 67.192 | 61 |
| Treppe links in der Halle | 425.826 | 88 | 653.691 | 87 | 145.213 | 86 |
| Treppe rechts in der Halle | 432.426 | 85 | 660.243 | 85 | 144.313 | 84 |

## Alle Bilder

### Landschaften

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Schloss Mondfels | `ZB_Schloss` | Fahnen wehen, Fenster gehen an und aus, Wolken ziehen, ein Drache umkreist den Turm | 184.898 | 51.913 | 8.945 |
| Mühle am Klarbach | `ZB_Muehle` | Flügelrad dreht sich, Schafe grasen, Bach fließt, Schwalben fliegen, Laub und Gras wiegen sich | 171.866 | 52.487 | 9.070 |
| Abend am Schwanensee | `ZB_See` | Wasser spiegelt, Schwan zieht vorbei, Boot schaukelt, Rauch steigt, Gras wiegt sich | 171.780 | 53.722 | 9.277 |

### Porträts

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Erzmagier Alwin | `ZB_Magier` | Atmet, blinzelt, schaut dir nach und winkt; Eule und Buch bewegen sich | 169.051 | 52.173 | 8.971 |
| Sternhexe Liora | `ZB_Zauberin` | Atmet, blinzelt, schaut dir nach und winkt; Funkenstab, Katze und Efeu bewegen sich | 183.608 | 51.994 | 9.001 |
| Meister Tobin | `ZB_Alchemist` | Atmet, blinzelt, schaut dir nach und winkt; Tee dampft, Destille blubbert | 171.000 | 52.111 | 9.067 |

### Abenteuer

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Die Silberader | `ZB_Mine` | Lore fährt aus dem Stollen, Zwerg hackt, Laternen pendeln, Kristalle leuchten | 178.037 | 52.437 | 8.849 |
| Zorn des Aschenbergs | `ZB_Vulkan` | Lava fließt, Rauch steigt, Glut fliegt, ein Drache zieht Kreise | 187.045 | 52.166 | 8.882 |
| Smargar träumt | `ZB_Drachenhort` | Drache atmet im Schlaf und öffnet ein Auge, Kerzen flackern | 177.748 | 51.956 | 8.957 |

### Karten

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Karte der Wandelsterne | `ZB_Sternkarte` | Planeten kreisen, sechs Sternbilder zeichnen sich nacheinander nach, ein Komet zieht vorbei | 185.396 | 52.037 | 9.099 |

