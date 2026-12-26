# Paket 79: Feine Bilder für die Brille (Fassung c, bitte diese einbauen)

Bauten, Häuser, Böden, Gegner und das Schloss bekommen auf der Brille anderthalbfach bis doppelt so feine Bilder. Das Spiel wartet nie darauf: Es startet wie heute, und die feinen Bilder werden nebenher nachgereicht.

**Neu gegenüber Fassung a und b:** Zwei Drittel der Bilder brauchen keine eigenen Dateien mehr. Die Brille holt sie als Abschnitt aus den PC-Modellen, die ohnehin auf dem Server liegen.

![Links bisher, rechts mit feinen Bildern](Bilder.jpg)

## Einbauen

Setzt Paket 78 voraus (ist auf main). Alles passt auf main `f2ef9f5`.

1. `Einbau/v2/js/feinbild.js` kopieren (**neue Datei**, in Vorrat und Fassung aufnehmen).
2. `Einbau/v2/js/packbild.js` kopieren (ersetzt die Datei aus Paket 78, siehe „Fehler aus 78“).
3. `Einbau/code.diff` anwenden (zwei Zeilen in `lader.js`).
4. `Einbau/v2/assets/fein/` kopieren (**neuer Ordner**, 76 AVIF-Bilder, 15,5 MB).
5. `Einbau/tools/assets/feinorte.mjs` kopieren (**neues Werkzeug**, siehe unten).

An `cells.js`, `assets.js` und `main.js` ändert sich nichts.

**Vorratsliste:** Bitte weder `assets/fein/` noch die PC-Modelle in die Vorratsliste der Brille aufnehmen, sonst lädt sie sie ganz und zu früh.

## Wie es arbeitet

1. Alles lädt und erscheint wie bisher mit den kleinen Bildern.
2. Sobald der Bildpacker ein kleines Bild gepackt hat, holt er die feine Fassung. Das Entpacken läuft neben dem Spiel.
3. Er lädt sie in schmalen Streifen hoch, packt sie in ASTC und tauscht sie aus.

Ohne Bildpacker (PC, Karte ohne ASTC, `?astc=0`) wird keine feine Fassung geladen. Der Bildspeicher bleibt dann genau wie heute.

### Abschnitte aus PC-Modellen

`feinbild.js` enthält für 107 Bilder die Lage in der PC-Datei (Anfang und Länge). Die Brille ruft nur diesen Abschnitt ab (HTTP Range). GitHub Pages beantwortet das richtig, geprüft an zwei Modellen der Live-Seite.

**Wichtig bei Änderungen an PC-Modellen:** Danach `node tools/assets/feinorte.mjs` ausführen, am besten in `fassung.mjs` nach dem Packen. Das Werkzeug trägt die Lage neu ein und lässt gepackte Dateien (RWZ1) aus. Vergisst man es, passiert nichts Schlimmes: Jeder Abschnitt wird am Dateikopf geprüft, passt er nicht, bleibt das bisherige Bild.

## Was feiner wird

| | bisher | jetzt |
|---|---|---|
| Bauten der Ebenen und Boss-Arenen, Farbe | 2048 | 3072 |
| Bauten und Arenen, Glut und die kräftigen Reliefs | 1024 | 2048 |
| Übrige Bausätze, Schloss-Reliefs | 1024 | 2048 |
| Gegner und Tiere | 512 | 1024 |
| Hände, Ärmel, Zauberstab, Minenboden, Relief im Höllenschlund, Arenaböden, Flammen, Magier | kleine Fassung | dieselbe Datei wie am PC |

20 Bausätze und Figuren haben auf der Brille eine eigene Lage der Bilder (Dorf, Fundstücke, Schloss-Reliefs, Arenafiguren, Frostriesen). Für sie sind die feinen Bilder vom PC-Modell auf die Brillen-Fassung umgerechnet: Grundfarbe vom bisherigen Bild, Einzelheiten vom PC. Absichtlich ohne feine Fassung: elf fast ebene Reliefs und die Fundstücke der Ebene 4 (kein sichtbarer Gewinn). Noch ohne: die Prunk-Skins.

## Zahlen

Bildspeicher am Startplatz, alles fertig gepackt, in MiB:

| | vor Paket 78 | heute (78) | mit 79 und 80 |
|---|---|---|---|
| Ebene 1 | 389 | 116 | 226 |
| Ebene 2 | 438 | 128 | 263 |
| Ebene 3 | 372 | 118 | 263 |
| Ebene 4 | 364 | 115 | 210 |
| Ebene 5 | 403 | 117 | 222 |
| Schloss | nicht gemessen | nicht gemessen | 331 |

Zur Obergrenze von 40 MiB „ohne den Bildpacker gerechnet“: Ohne Packer kommt nichts dazu, weil dann keine feine Fassung geladen wird. Mit Packer sind es 95 bis 145 MiB mehr als heute, aber weiter mindestens 109 MiB weniger als vor Paket 78. Ist das auf der Quest zu viel, genügt in `feinbild.js` eine kürzere Liste; `?fein=0` schaltet alles ab.

- **Dateien:** 15,5 MB mehr im Repository (14,8 MiB).
- **Download:** Die feinen Bilder kommen nach dem Start der Ebene, im Testlauf für Ebene 3 samt Schloss zusammen 8,6 MB (3,0 MB als Abschnitte der PC-Modelle, 5,6 MB aus `assets/fein`). Danach liegen sie im Zwischenspeicher des Browsers.
- **Hauptfaden:** Ein Packerschritt belegt im Testbrowser im Mittel 0,2 ms, 99 von 100 Schritten höchstens 1 ms, der längste 3 ms (1.208 Schritte in Ebene 1). Auf der Quest dauert es länger, wie viel, ist nicht gemessen.

## Fehler aus 78, hier behoben

Tauschte das Spiel ein Bild aus, während der Packer es gerade bearbeitete, setzte der Packer danach das alte Bild ein. Falls Paket 79 nicht eingebaut wird, bitte trotzdem die neue `packbild.js` übernehmen; sie braucht dann auch `feinbild.js`.

## Geprüft

Testbrowser mit Brillen-Einstellung, Stand main `7f782bd` plus Paket 79 und 80. Der Diff passt auch auf `f2ef9f5` (geprüft mit `git apply --check`).

- **Schloss und Ebenen 1 bis 5:** alle feinen Bilder kommen an (Schloss 27, Ebenen 43 bis 54), keine Fehler, kein 404. Jedes Bild auf der Grafikkarte ist mit seiner Quelle verglichen: Lage überall richtig.
- **Rückfälle:** AVIF-Dateien fehlen, Server ohne Abschnitte, `?astc=0`, `?fein=0`: überall bleiben die bisherigen Bilder, nur Warnungen in der Konsole.
- **PC (Ebene 4):** kein Packer, keine Fehler. **VR-Turbo (Ebene 2):** fertig nach 16 s, keine Fehler.

**Nicht geprüft:** eine echte Quest, der Betrieb innerhalb einer VR-Sitzung, Ladezeit und Ruckler auf dem Chip der Brille, Koop. Ob der Quest-Browser AVIF anzeigt, wird beim Start an einem winzigen Bild getestet; falls nicht, bleiben dort die bisherigen Bilder.

## Abgelöst

Nichts. Die bisherigen Bilder bleiben als Rückfall nötig. Von Fassung a (`*.webp` in `assets/fein/`) wird nichts gebraucht.
