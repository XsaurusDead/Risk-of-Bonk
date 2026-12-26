# Paket 79: Feine Bilder für die Brille

Die Brille bekommt Bilder in anderthalbfacher bis doppelter Auflösung. Fenstergitter, Runen, Mauerfugen, Holz und die großen Gegner sind aus der Nähe deutlich schärfer. Der Platz dafür kommt aus Paket 78.

![Links bisher, rechts mit feinen Bildern](Bilder.jpg)

| Brille, Grafikspeicher aller Bilder am Startplatz | live (ohne 78) | nur 78 | 78 + 79 |
|---|---|---|---|
| Ebene 1 | 389 MB | 116 MB | 191 MB |
| Ebene 2 | 438 MB | 128 MB | 223 MB |
| Ebene 3 | 372 MB | 118 MB | 230 MB |
| Ebene 4 | 364 MB | 115 MB | 212 MB |
| Ebene 5 | 403 MB | 117 MB | 196 MB |

## Einbauen

**Braucht Paket 78** (die drei Zeilen in `main.js`). Ohne Packer bleibt alles wie bisher.

1. `Einbau/v2/js/feinbild.js` kopieren (**neue Datei**, in Vorrat und Fassung aufnehmen).
2. `Einbau/v2/js/packbild.js` kopieren (ersetzt die Fassung aus Paket 78, zwei Zeilen anders).
3. `Einbau/code.diff` anwenden (zwei Zeilen in `lader.js`, passt auf main `4aba2b0`).
4. `Einbau/v2/assets/fein/` kopieren (**neuer Ordner**, 177 WebP-Bilder, 31,7 MB).

**Vorratsliste:** Die feinen Bilder braucht nur die Brille. Der PC lädt keines davon.

**Größe:** v2 lag auf main bei 934 MB. Mit Paket 77 (etwa 7 MB) und diesem Paket sind es rund 973 MB von 1 GB. Wird es zu eng, können zuerst die Bilder der kleinen Tiere weg (dort ist der Gewinn am geringsten); eine fehlende Datei schadet nicht.

## Was feiner wird

| | bisher | jetzt |
|---|---|---|
| Bauten der Ebenen und Boss-Arenen, Farbe | 2048 | 3072 |
| Bauten und Arenen, Relief und Glut | 1024 | 2048 |
| Übrige Bausätze, Schloss-Reliefs | 1024 | 2048 |
| Gegner und Tiere | 512 | 1024 |
| Arenaböden, Erzherz, Flammen, Magier | kleine Fassung | dieselbe Datei wie am PC |

Die Bilder stammen aus den PC-Modellen. Aufgenommen sind nur Bausätze, bei denen das Bild in beiden Fassungen gleich auf dem Netz liegt. **Noch nicht dabei** sind deshalb Bausätze mit eigener Lage auf der Brille: Dorf der Ebene 1 (NH), Fundstücke (FN, HG, GW, WK, WS), einige Schlossbausätze in der Farbe, die Figuren der Arenen und die Prunk-Skins.

## Rückfall

- `?fein=0` schaltet nur die feinen Bilder ab, `?astc=0` Packer und feine Bilder.
- Fehlt ein Bild oder dauert es länger als 15 Sekunden, bleibt das bisherige, mit einer Warnung.

## Geprüft (Testbrowser mit Brillen-Einstellung)

| Lauf | Ergebnis |
|---|---|
| Schloss und Ebenen 1 bis 5, gleiche Blicke mit und ohne feine Bilder | keine 404. Ein Lauf in Ebene 5 meldete einmal „Feines Bild fehlt“, vermutlich weil das Laden im Testbrowser länger als die damalige Frist von 8 Sekunden dauerte. Die Frist steht jetzt bei 15 Sekunden, in zwei weiteren Läufen trat es nicht mehr auf. Sonst keine Fehler |
| Speicher der Ebenen 1 bis 5 | siehe Tabelle |
| VR-Turbo, Ebene 3 | tauscht dieselben 88 Bilder, keine Fehler, keine 404 |
| Alle feinen Bilder gesperrt, Ebene 3 | Ebene läuft mit den bisherigen Bildern, nur Warnungen |
| `?astc=0` und PC, Ebene 3 | keine Fehler, laden kein feines Bild |
| Download | rund 7 MB mehr beim Start (Schloss) und rund 7 MB mehr je Ebene (Schloss und Ebene 3 gemessen) |

Kaum Gewinn gibt es bei kleinen Tieren und bei großen Mauerflächen direkt vor der Nase.

**Nicht geprüft:** eine echte Quest, der Betrieb innerhalb einer VR-Sitzung, Ladezeit und Ruckler auf dem Chip der Brille, Koop.

## Abgelöst

Nichts. Die bisherigen Bilder bleiben als Rückfall nötig.
