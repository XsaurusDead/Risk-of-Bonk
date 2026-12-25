# Museum und Sammlungsstücke in High Poly

![Vorher und neu](Bilder.jpg)

![Die fünf Bühnen](Buehnen.jpg)

## Das ist neu

**39 Sammlungsstücke** sind neu gebaut und für PC und Brille getrennt gebacken: Ammonit, Eisblume, Drachenei, Phönixfeder, Geode, Drachenskelett, Plüschdrache, Drachen-Mobile, Rüstungen, Pokale und der Kleinkram in den Zimmern. Am PC hat der Bausatz 419k Dreiecke, auf der Brille 113k.

**Die fünf Bühnen im Museum** sind jetzt richtiges Theater (`vorhang.js`, neu, ganz ohne Bilddateien):

- **Vorhang** aus Samt mit Damastmuster Ton in Ton, gestickter Sternranke am Saum, Kordeln und Goldfransen. Die Falten werfen Schatten.
- **Schabracke** mit fünf gerafften Bögen, Rosetten und schwingenden Quasten.
- **Rampe** aus Holz mit sieben Rampenlichtern in Messingmuscheln. Sie werfen flackerndes Licht unten an den Samt.
- **Himmel** auch über der Bühne.

Dabei behoben:

- Die rechte Vorhanghälfte war immer falsch herum beleuchtet und deshalb viel zu dunkel.
- Das Licht auf dem Vorhang hing am Kopf des Spielers und wanderte beim Umsehen mit. Jetzt steht es fest im Raum.
- Unter dem Saum lag ein schwarzer Streifen, über dem Bühnenbild ein schwarzer Bogen.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `07f5a2a`; unabhängig von Paket 47).
2. Den Inhalt von `v2/assets/` kopieren (`schloss/sd*.glb` und `schloss/sd*_fern.bin`).
3. `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben, weil `js/vorhang.js` und `sd_mobil_fern.bin` neu sind.

`sd_fern.bin` und die beiden `sd*.glb` gehören zusammen: bitte alle vier Dateien gemeinsam übernehmen.

## Gemessen und geprüft

| Blick | vorher | neu |
|---|---|---|
| Museum vom Eingang, PC | 470k | 840k |
| Museum vom Eingang, Brille | 153k | 199k |
| Museum mit offenen Bühnen, Brille | 216k | 253k |
| Schwerster Blick der Halle, PC | 1.200k | 1.203k |
| Schwerster Blick der Halle, Brille | 375k | 374k |

- Rundgang durch zwölf Räume auf PC und Brille-Fassung: keine Fehler, keine fehlenden Bausteine.
- Fernstufen nach Bildvergleich gewählt (Grenzen 6 und 10 m auf der Brille, 9 und 15 m am PC).

Noch alt sind die gemalten Rundbilder hinter den Figuren (`buehne_1` bis `buehne_5`). Die nehme ich neu auf, sobald die Arenen fertig sind.

Auf einer echten Quest wurde nichts getestet.
