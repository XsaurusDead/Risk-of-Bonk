# Ferne in allen Ebenen und im Schloss

![Vorher und neu](Bilder.jpg)

## Das ist neu

- **Bibliothek:** Die Sterne und goldenen Ringe am blauen Fries unter der Kuppel, die Fenstersprossen, Zierleisten und Säulenköpfe sind jetzt auch von der anderen Seite der Halle zu sehen. Bisher verschwanden sie ab etwa 10 Metern (Quest) und 15 Metern (PC), statt der Sterne blieben dunkle Löcher.
- **Türen:** Alle Türflügel wurden immer in voller Feinheit gezeichnet, auch 20 Meter entfernt. Jetzt haben sie Fernstufen wie alles andere. Das spart in der Halle rund 20.000 Dreiecke und bezahlt den schöneren Fries.
- **Alle fünf Ebenen auf der Quest:** Die Fernfassungen sind neu ausgewählt, nach dem Bild statt nach festen Regeln. Die Ebenen sehen gleich aus und zeichnen weniger Dreiecke.
- **Möbel des Schlosses am PC:** ebenfalls nach dem Bild gewählt, gleiches Aussehen, etwas leichter.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `fb30b10`). Er ändert `v2/js/schlosstueren.js`, zwei Werkzeuge und `docs/ASSETS.md`.
2. Den Inhalt von `v2/assets/` kopieren.
3. `node tools/fassung.mjs`.

**Alle Dateien zusammen übernehmen:** Fernstufen, Rückseiten und Horizont eines Kits sind aufeinander gerechnet. Die Kits selbst (`.glb`) bleiben, wie sie sind.

**`mondschloss_haus…` ist nicht dabei,** deine neu gemessenen Listen dafür bleiben gültig. Auch dein neuer Bausatz `sd` ist unverändert.

**Nach einem Neubau** von `hb`, `sb` oder `sm` gelten die Listen hier nicht mehr. Dann neu rechnen: `tools/assets/bildstufen.mjs`.

## Gemessen und geprüft

| Quest, schwerster Blick | vorher | neu |
|---|---|---|
| Ebene 1 | 419k | 423k |
| Ebene 2 | 453k | 452k |
| Ebene 3 | 442k | 401k |
| Ebene 4 | 400k | 396k |
| Ebene 5 | 409k | 396k |
| Schloss | 435k | 443k |

Angaben in Dreiecken, Richtwert 450k. Je Ebene 256 Blicke, im Schloss 24 mit deinem neuen Museum. In Ebene 2 liegt weiter ein einziger Blick in der Boss-Arena knapp darüber. Am PC sinkt der schwerste Blick im Schloss von 1,15 auf 1,14 Millionen.

- Alle fünf Ebenen an begehbaren Stellen alt gegen neu verglichen: kein sichtbarer Unterschied.
- Schloss in 24 Blicken verglichen, PC und Quest: Die einzigen Unterschiede sind die schöneren Bauteile und alles, was sich ohnehin bewegt.
- Keine Fehler, keine fehlenden Dateien.

Auf einer echten Quest wurde nichts getestet.
