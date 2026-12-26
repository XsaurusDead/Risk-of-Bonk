# Paket 88: Ferne Bauten der Ebenen 2 bis 5 ohne Streifen (nur Daten)

Auf der Brille waren Bauten in der Ferne **schwarz gestreift**: Mühle, Stadtmauer und Frostschloss in Ebene 2, das Stadttor vom Start der Wüste aus in Ebene 4. Ursache waren die Horizontlisten. In den Farbbildern der Bauten hat jeder Stein ein eigenes kleines Stück, die alten Listen zogen Dreiecke quer darüber. Alle neun Listen sind neu gerechnet, die Dreiecke jetzt nach Farbe gewählt.

![Links bisher, rechts neu: Mühle, Stadtmauer und Frostschloss (Ebene 2), Stadttor (Ebene 4)](Bilder.jpg)

## Einbauen

Die 21 Dateien aus `Einbau/v2/assets/` ersetzen gleichnamige vorhandene. Keine Codezeile, keine neue Datei. Alle liegen roh bei, bitte wie immer packen.

| Datei | Inhalt |
|---|---|
| `bauten/b2, b2d, b3, b3d, b3e, b4, b4d, b5, b5f` je `_horizont.bin` | weiteste Stufe auf der Brille, neu |
| dieselben neun je `_fern.bin` | bisherige Listen, nur Löcher geschlossen; **gelten auch am PC** |
| `reifkrone_mobil_horizont.bin`, `reifkrone_mobil_plus_horizont.bin` | weiteste Stufe Ebene 2, neu; Bäume wie bisher |
| `stage2_neu_mobil_fern.bin` | war leer, die Stücke standen bisher auf jede Entfernung in voller Feinheit |

## Kosten

Dreiecke auf der Brille, je 318 Blicke über die ganze Karte, Kartenstand 7, gemessen gegen main `0bda999`:

| | schwerster Blick bisher | neu | Mittel bisher | neu |
|---|---|---|---|---|
| Ebene 2 | 611.300 | 616.000 | 270.800 | 272.800 |
| Ebene 4 | 534.100 | 555.400 | 244.700 | 250.000 |
| Ebene 5 | 559.000 | 559.900 | 124.500 | 124.600 |

- **Ebene 2 wird nicht sparsamer.** Die Einsparung bei `reifkrone` und `stage2_neu` steckt vollständig in den sauberen Bauten.
- Zeichenaufrufe im schwersten Blick der Ebene 2 unverändert (200), kein zusätzlicher Bildspeicher.
- Download: roh 7,5 MB, mit Brotli zum Vergleich 2,3 MB. Bisher lagen die 21 Dateien gepackt bei 0,9 MB.

## Geprüft

- Brille: Ebenen 2 und 4 alt gegen neu verglichen. Ebene 2 zusätzlich in VR-Turbo. Ebenen 3 und 5 geladen. Keine Fehlermeldung, keine fehlende Datei.
- PC: Ebene 2 an vier Stellen angesehen, Bauten sauber.
- **Nicht geprüft:** eine echte Quest; VR-Turbo in den Ebenen 3 bis 5; PC in den Ebenen 3 bis 5. Für Ebene 3 fehlen Messwerte, mein Messwerkzeug bricht dort ab (mit den alten Dateien genauso). Drei der vier Blicke dort gingen gegen eine Wand, ferne Bauten waren also nicht zu beurteilen.
- Noch unsauber: in Ebene 4 der ferne Wasserturm und der Palast (dunkle Flecken).

## Für später (Code, hier nicht enthalten)

- Ebene 2, Schneesturm: Bei Nebel bis 72 m wird trotzdem alles dahinter gezeichnet. Ab etwa 90 m weglassen spart nach meiner Rechnung über 100.000 Dreiecke im schwersten Blick.
- Horizontstufe auch für `stage2_neu`: Langschiff, Jagdhütte und Walgerippe kosten jenseits von 80 m noch rund 14.000 Dreiecke.

## Quelle

`farbwahl.mjs` wählt die Dreiecke nach Farbe, `bildgpu.mjs` bewertet das Bild, `flicken.mjs` schließt Löcher, `hmix.mjs` mischt Listen.
