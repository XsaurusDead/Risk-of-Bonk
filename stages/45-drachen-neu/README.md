# Azgoroth und der Phönixdrache, von Grund auf neu

![Vorher und neu](Bilder.jpg)

## Das ist neu

Beide Formen des Endbosses sind komplett neu gebaut: Körper, Skelett, Farben und jede einzelne Bewegung.

- **Azgoroth (Lavadrache):** Nasenhorn, sechs Hornpaare, zwei Zahnreihen, Bauchplatten, einzelne Schuppen, große Flughäute mit glühenden Rändern. Durch Risse in der Haut fließt Lava. Sie wird heller, je weniger Leben er hat und wenn er ausholt. Aus den Schloten am Rücken steigt Rauch.
- **Phönixdrache:** vier Schwingen aus einzelnen Federn, Hakenschnabel, Sonnenkrone mit blauen Steinen, Schweif mit Pfauenaugen. Durchs Gefieder laufen Flammen.
- **84 Bewegungen** (38 + 46), vor allem der Flug ist neu: echter Flügelschlag mit Auf- und Abschwung, Gleiten, Schweben, Kurven links und rechts, Landen, Himmelssturz. An den Schwingenspitzen ziehen Lichtspuren nach.
- **Treffer** lassen jetzt die Glut unter der Haut aufflackern. Vorher war der Boss bei Dauerbeschuss durchgehend weiß. Alle Bosse blitzen höchstens dreimal pro Sekunde.

## Fehler auf main, hier behoben

Der neue Zauber `feuerrad` heißt genauso wie der alte Feuerrad-Effekt des Phönixdrachen und hat ihn verdrängt: In der Konsole stand „Cannot read properties of undefined (reading 'st')“, und der Effekt des Bosses brach sofort ab. Der Boss-Effekt heißt jetzt `phoenixrad`. Unter den 30 neuen Zaubern ist das die einzige solche Dopplung.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `7b4a044`).
2. Den Inhalt von `v2/assets/` kopieren.
3. Den Ordner `v2/assets/spells/feuerrad/` löschen. Sein Inhalt liegt jetzt in `v2/assets/spells/phoenixrad/`.
4. Vorlade-Liste neu erzeugen, dann `node tools/fassung.mjs`. Im Patch sind in `vorrat.js` nur die Pfade von `feuerrad` geändert.

Dateinamen, Knochen, Kopfhöhe, bisherige Bewegungen und Trefferzeiten sind geblieben.

## Neue Angriffe: Bewegungen fertig, Regeln und Effekte fehlen noch

Die Bewegungen laufen, sobald der Boss die Angriffsnummer spielt. Zeiten in Sekunden, sie stehen auch in `AZGOR_ZEITEN` (`azgoroth.js`).

| Azgoroth | Bewegung | Dauer | Treffer |
|---|---|---|---|
| 19 | TailSpear | 2,2 | 1,1 |
| 20 | LavaVomit | 2,6 | 1,0 bis 2,2 |
| 21 | Inhale | 3,2 | Sog 0,8 bis 2,6, Biss 2,8 |
| 22 | RingBreath | 3,6 | 0,9 bis 3,3 |
| 23 | DiveLava | 1,5 | bleibt danach bis zu 6 s in der Lava, bis 24 kommt |
| 24 | EmergeLava | 1,8 | 0,7 |
| 25 | Cataclysm | 5,0 | 1,8 · 2,8 · 3,8 |

| Phönixdrache | Bewegung | Dauer | Treffer |
|---|---|---|---|
| 21 | TalonRake | 2,4 | 0,9 bis 2,0 |
| 22 | HelixDive | 2,8 | 2,2 |
| 23 | SunEgg | 1,2 | Schwingen schließen sich zum Ei |
| 24 | SunEggLoop | 2,0, Schleife | |
| 25 | SunEggBurst | 1,4 | 0,3 |
| 26 | MirrorFlight | 2,0 | 1,2 |
| 27 | RimStorm | 1,6, Schleife | |
| 28 | Supernova | 6,0 | 5,0 |

Vorschlag: Der Drache ist etwas größer geworden, der Trefferpunkt `spots` passt mit `[[3.6, 4.5, 1.2]]` besser als mit `[[3.0, 3.8, 1.1]]` (`level5.js`, `feuerkampf.js`). Das ist im Patch nicht geändert.

## Gemessen und geprüft

| | PC vorher | PC neu | Quest vorher | Quest neu |
|---|---|---|---|---|
| Azgoroth, Dreiecke | 144.430 | 257.226 | 57 Tsd. | 44.156 |
| Phönixdrache, Dreiecke | 226.784 | 314.884 | 65 Tsd. | 45.350 |
| Azgoroth, Datei | 1,8 MB | 9,8 MB | 1,1 MB | 4,3 MB |
| Phönixdrache, Datei | 3,4 MB | 14,6 MB | 2,0 MB | 6,7 MB |

- Ganzer Endkampf in der Quest-Fassung mehrmals durchgespielt, vom Himmelssturz bis zum Tod des Phönix: im letzten Lauf keine Fehler, keine fehlenden Dateien.
- Bosskampf je Bild: Quest höchstens 282k Dreiecke (Richtwert 450k), PC höchstens 931k (Panzerbruch).
- Alle 15 neuen Angriffsnummern auf dem PC einzeln ausgelöst, Bewegung und Zeiten stimmen.
- Museum, Bühne 5: in der Quest-Fassung angesehen, auf dem PC nicht.

Auf einer echten Quest wurde nichts getestet.
