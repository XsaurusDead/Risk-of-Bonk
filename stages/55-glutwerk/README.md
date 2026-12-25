# Neue Fundstücke für den Höllenschlund (Ebene 5)

![Vorher und neu auf dem PC](Bilder.jpg)

![Im Gelände auf dem PC](Gelaende.jpg)

## Das ist neu

Alle elf Fundstücke des Höllenschlunds sind neu gebaut. Damit ist die letzte der Ebenen 2 bis 5 dran, die noch die groben Stücke aus den „Lebendigen Welten“ hatte.

- **Drachenbrunnen:** ein geschuppter Drache liegt im Basaltbecken und speit einen Lavastrahl. Der Lavaspiegel dreht sich, Ringe laufen nach außen.
- **Stundenglas:** gewundene Goldsäulen auf Drachenklauen, gläserner Kolben, in dem man den Glutsand rieseln sieht. Der Runenring kreist schräg darum.
- **Obsidianrose:** fünf Rosen mit einzelnen Blütenblättern und Glutsaum, dornige Stängel. Die Blüten öffnen und schließen sich leicht.
- **Glutglöckchen:** glühende Kelche mit gewelltem Rand, jeder wiegt sich für sich.
- **Lavakaktus:** gerippt, mit Glutadern, Stacheln und aufgehenden Blüten.
- **Drachennest:** geflochtene Äste und Rippen, drei Eier mit Schuppen. Aus dem roten schaut ein Drachenkind, die Eier wackeln.
- **Dornenranke:** verdrehte Ranken als Bogen, Glutblüten, hängende Triebe, die pendeln.
- **Knochenbaum:** Stamm mit Rippen, Wurzeln aus Knochen, pendelnde Schädellaternen, schwebende Glutblätter.
- **Höllenglocke:** Glocke mit Runen und Klöppel, die schwingt, dazu Ketten und Schädel an den Pfeilern.
- **Seelenorgel:** Pfeifen, Tasten, die sich bewegen, Notenblätter, Seelen, die aus den Pfeifen steigen.
- **Basaltinsel:** sechseckige Säulen, unten glühend, mit Lava in den Fugen.

Dazu steigen am **Edelsteinbaum der Mine** (Paket 53) die Funken wieder auf. Sie fehlten, weil lebendige Feuer kein `p.mov` mehr haben. Danke für den Hinweis.

Standorte, Größen und Kollision sind unverändert.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `c3f17eb`, ausgepackt mit `packen.mjs auf`).
2. Den Inhalt von `v2/assets/` kopieren. **Alle Dateien sind roh, noch nicht gepackt.** Alle vier sind neu, ersetzt wird nichts:
   - `glutwerk.glb`, `glutwerk_fern.bin`, `glutwerk_mobil.glb`, `glutwerk_mobil_fern.bin`
3. Packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben.

Neu im Code ist `v2/js/glutwerk.js`. Kleine Änderungen stehen in `assets.js`, `grubenwerk.js`, `lebenswelt.js` und `wiesenwerk.js`. Fehlt das neue Kit, stehen wieder die alten Stücke da.

## Gemessen und geprüft

Gemessen zusammen mit Paket 50.

| Ebene 5, Dreiecke | vorher | neu | Richtwert |
|---|---|---|---|
| Brille, schwerster Blick | 444k | 454k | 450k |
| Brille, Mittel | 124k | 127k | |
| PC, schwerster Blick | 1.039k | 1.271k | 1.200k |
| PC, Mittel | 325k | 385k | |

- **Beide schwersten Blicke liegen über dem Richtwert, auf dem PC um 71.000 Dreiecke.** Beide Male ist es derselbe Blick, vom Spawnraum in die Ebene hinein. Das Plus kommt fast ganz von den neuen Stücken.
- Zwei Messungen am selben Ort weichen um bis zu 5k voneinander ab.
- Angesehen: alle elf Stücke einzeln auf PC und Brille, dazu im Gelände acht auf dem PC und acht auf der Brille. Keine Fehler, keine fehlenden Dateien.
- Probeeinbau zusammen mit Paket 50 auf `c3f17eb` (ausgepackt): Ergebnis ist Datei für Datei gleich.

Auf einer echten Quest wurde nichts getestet.
