# Neue Fundstücke für die Wüste (Ebene 4), Brille um 30.000 Dreiecke leichter

![Vorher und neu auf dem PC](Bilder.jpg)

![Riesenhand und Windspiel im Gelände auf der Brille](Gelaende.jpg)

## Das ist neu

**1. Alle elf Fundstücke der Wüste neu gebaut.** Es waren die Stücke aus den „Lebendigen Welten“, die neben den übrigen Bauten grob wirkten.

- **Saguaro und Kugelkakteen:** echte Rippen mit Dornenpolstern, Blütenkränze, die sich öffnen und schließen. Im großen Kaktus wohnt eine Eule, ein Kolibri schwirrt davor.
- **Feigenkaktus, Blütenteppich, Steppenroller:** gebogene Scheiben, gemalte Blüten, ein Knäuel aus echten Zweigen.
- **Drachenbaum:** rissige Rinde, Kronen aus einzelnen Blättern, die sich im Wind wiegen.
- **Wüstenschiff:** bemalte Planken, Rundschilde, Ruder, Taue, Fracht. Die Segelbahnen wehen einzeln.
- **Riesenhand:** verwitterter Stein mit Falten, Nägeln und Ringen, Armreif mit Lapis-Muster, schwebender Sonnenstein im Goldgeflecht.
- **Teeplatz:** geknüpfter Teppich, Mosaiktisch, Teegeschirr, Polster, abgespanntes Sonnensegel.
- **Töpferei:** Drehscheibe in Bewegung, Regal mit bemalten Krügen, Brennofen.
- **Windspiel:** Klangrohre, Perlen, Federn und Splitter schwingen einzeln, das Windrad dreht sich.

Der Sand am Fuß nimmt die Bodenfarbe der jeweiligen Tageszeit an, auch in der Sternenhöhle.

**2. Zusätzliche Stufe ab 12 m auf der Brille.** Dünen, Felsen und Pflanzen des Dünenglanz-Kits bekommen ab 12 m eine bildgeprüfte Zwischenstufe. Dadurch sinkt die Last trotz der feineren Stücke.

Standorte, Größen und Kollision sind unverändert.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `598c5ce`, ausgepackt mit `packen.mjs auf`).
2. Den Inhalt von `v2/assets/` kopieren. **Alle Dateien sind roh, noch nicht gepackt.** Alle sechs sind neu, ersetzt wird nichts:
   - `wuestenwerk.glb`, `wuestenwerk_fern.bin`, `wuestenwerk_mobil.glb`, `wuestenwerk_mobil_fern.bin`
   - `duenenglanz_mobil_vor.bin`, `duenenglanz_mobil_plus_vor.bin`
3. Packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben.

Neu im Code ist `v2/js/wuestenwerk.js`. Kleine Änderungen stehen in `assets.js`, `duenenglanz.js`, `hd.js`, `lebenswelt.js`, `mondschloss.js`, `rueckseiten.js` und `wiesenwerk.js`. Fehlt das neue Kit, stehen wieder die alten Stücke da.

Werden die `.glb` des Dünenglanz-Kits für die Brille später geändert, müssen die beiden `_vor.bin` neu gerechnet werden (`tools/assets/bildstufen.mjs` mit der einen Entfernung 12).

## Gemessen und geprüft

| Ebene 4, Dreiecke | vorher | neu | Richtwert |
|---|---|---|---|
| Brille, schwerster Blick | 516k | 486k | 450k |
| Brille, Mittel | 213k | 206k | |
| PC, schwerster Blick | 1.185k | 1.219k | 1.200k |
| PC, Mittel | 551k | 581k | |

- **Beide schwersten Blicke liegen noch über dem Richtwert.** Auf dem PC kommen durch die feineren Stücke 34.000 dazu.
- Zwei Messungen am selben Ort weichen um bis zu 5k voneinander ab.
- Angesehen: acht Stücke einzeln auf dem PC, im Gelände auf der Brille am Tag und in der Sternenhöhle. Den PC-Rundgang im Gelände habe ich nur gemessen, nicht angesehen. Keine Fehler, keine fehlenden Dateien.
- Einbau an einem frischen, ausgepackten Stand von `598c5ce` ausprobiert: Ergebnis ist Datei für Datei gleich.

Auf einer echten Quest wurde nichts getestet.
