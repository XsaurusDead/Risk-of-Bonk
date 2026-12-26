# Paket 87: Wüste auf der Brille, saubere Fernstufen (nur Daten)

In Ebene 4 war die Stufe von 10 bis 23 m auf der Brille **gröber** als die Stufe dahinter. Beim Näherkommen wurden Schriftzeichen lückenhaft und blaue Sockel braun. Dazu waren zwei Säulen der Felswand über dem Ankunftstor verschmiert. Beide Stufen sind neu gerechnet, nach dem Bild ausgewählt.

![Links im Spiel bisher und neu, rechts drei Schaustücke zwischen 10 und 23 m](Bilder.jpg)

## Einbauen

Die sieben Dateien aus `Einbau/v2/assets/` ersetzen gleichnamige vorhandene. Keine Codezeile, keine neue Datei. Alle liegen roh bei, bitte wie immer packen.

| Datei | Inhalt |
|---|---|
| `duenenglanz_mobil_vor.bin`, `duenenglanz_mobil_plus_vor.bin` | Stufe 10 bis 23 m |
| `duenenglanz_mobil_fern.bin`, `duenenglanz_mobil_plus_fern.bin` | Stufe 23 bis 56 m und weiter |
| `duenenglanz_mobil_rueck.bin`, `duenenglanz_mobil_plus_rueck.bin` | sichtbare Rückseiten, passend zu den neuen Fernstufen |
| `stage4_neu_mobil_fern.bin` | Pyramiden und Ankunftstor ab 23 m; die Datei war bisher leer, die Bauten standen bis 56 m in voller Feinheit |

**Bitte alle sieben zusammen übernehmen.** Die `_rueck.bin` gelten nur für die neuen `_fern.bin`.

## Kosten

Gemessen auf main `0de7eeb`, Brille, 318 Blicke über die ganze Karte:

| | bisher | neu |
|---|---|---|
| schwerster Blick (Start, 9 / 168) | 517.000 | 530.600 Dreiecke |
| Mittel | 238.800 | 241.200 |
| ein Zehntel der Blicke liegt über | 404.000 | 404.000 |

- Zeichenaufrufe im schwersten Blick unverändert (140), kein zusätzlicher Bildspeicher.
- Download: roh 5,0 MB, mit Brotli zum Vergleich 1,4 MB. Bisher lagen die sieben Dateien gepackt bei 0,6 MB.

## Geprüft

- Brille: Start, Prachtstraße und vier Pyramiden, alt gegen neu verglichen; dazu VR-Turbo am Start. Keine Fehlermeldung, keine fehlende Datei.
- Pyramiden ab 23 m: im Vergleich kein Unterschied zu sehen.
- **Nicht geprüft:** eine echte Quest und das Innere der Pyramiden und Hallen mit den neuen Listen.

## Für später

`Quelle/bildfern.mjs` und `Quelle/zusammen.mjs` gehören nach `tools/assets/`. Damit lassen sich auch die `_fern`-Fassungen der Bauteile ausdünnen und die leeren Listen der neuen Bausätze füllen.
