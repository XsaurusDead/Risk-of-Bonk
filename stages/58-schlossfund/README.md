# Paket 58: Neue Fundstücke für das Schloss

![Vorher und neu auf dem PC](Bilder.jpg)

![Vorher und neu auf der Brille](Brille.jpg)

## Das ist neu

Die acht Stücke aus den „Lebendigen Welten“, die noch grob im Schloss standen, sind neu gebaut. Alle bewegen sich.

- **Harfe:** Säule mit Kapitell und Flügel, geschwungener Hals mit Stimmnägeln, sechs Saiten, die jede für sich schwingen, dazu schwebende Noten.
- **Standuhr:** römisches Zifferblatt mit wandernder Mondscheibe, Pendel und Gewichte hinter Säulen, Eulenaugen, die hin und her schauen.
- **Grammophon:** gewellter Blütentrichter, drehende Platte, Tonarm und Kurbel.
- **Teeservice:** geblümtes Porzellan auf graviertem Tablett. Die Kanne neigt sich, der Strahl läuft von der Tülle in die Tasse und reißt ab, wenn sie sich hebt.
- **Aquarium:** Schloss, Korallen, Schatztruhe, Wasserpflanzen und fünf Fische auf eigenen Bahnen.
- **Alraunen:** drei Gesichter mit Armen und Blüten in verzierten Töpfen.
- **Schaukelstuhl:** gedrechseltes Holz, Häkeldecke mit Fransen, Knopfpolster, Strickzeug mit Wollknäuel.
- **Blumenampel:** geknüpfte Seile, blaue Schale mit Sternen, Ranken und Blüten, die pendeln.

Standorte, Größen, Kollision, Licht und das Anfassen sind unverändert.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `7b17e48`). Es enthält auch die neuen Dateien `v2/js/schlossfund.js` und `tools/schlossfund/`.
2. Den Inhalt von `Einbau/v2/assets/schloss/` kopieren. **Die vier Dateien sind roh, noch nicht gepackt.** Alle sind neu, ersetzt wird nichts:
   - `fs.glb`, `fs_fern.bin`, `fs_mobil.glb`, `fs_mobil_fern.bin`
3. Packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben.

Geändert sind außerdem zwei Zeilen: `lebenswelt.js` ruft `ladeFund` auf, `ersetze` in `wiesenwerk.js` nimmt als Größe auch `[x, y, z]`. Fehlt der neue Bausatz, bleiben die alten Stücke stehen.

## Gemessen und geprüft

| Dreiecke, alle Bausteine einmal | Brille | PC |
|---|---|---|
| ganz nah | 143k | 305k |

- **Brille, alle zwölf Räume, je ein Blick hinein und einer zurück:** 122k bis 197k, nur die Schneiderei mit Blick zurück liegt bei 353k. Dort steht keines der neuen Stücke. Richtwert 450k.
- **PC:** Blicke auf die Stücke 100k bis 360k, Richtwert 1.200k.
- **Fernstufen auf der Brille:** aus 6,6 m angesehen, alle Stücke bis auf das Teeservice.
- **Fernstufen auf dem PC:** aus 9,4 m angesehen: Harfe, Uhr, Grammophon, Aquarium und Alraunen. Teeservice, Schaukelstuhl und Ampel sind dort nur aus der Nähe geprüft, so weit weg steht man in ihren Räumen nicht.
- **Anfassen:** Uhr und Harfe in Halle und Salon, Grammophon, Tee, Aquarium, Alraunen und Strickzeug ausgelöst, ohne Fehler.
- Keine Fehler, keine fehlenden Dateien. Der Probeeinbau des Diffs auf `7b17e48` ergibt Datei für Datei dasselbe.

Auf einer echten Quest wurde nichts getestet.
