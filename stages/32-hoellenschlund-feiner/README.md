# Höllenschlund auf der Quest: feinere Modelle

![Vorher und neu](Bilder.jpg)

## Das ist neu

**17 Bausteine der Ebene 5 sind auf der Quest feiner:**

- **Gerippe in der Lava:** Die Rippen waren geknickt, jetzt sind sie rund gebogen, auch aus der Entfernung.
- **Turm:** Die Säulen waren glatt, jetzt sind sie aus einzelnen Steinen geschichtet wie am PC.
- **Helm und Klinge:** Der Riss in der Haube des Helms ist zu, der Schwertgriff ist mit Golddraht umwickelt.
- **Feuerbecken:** runde Schale, mehr Dornen und Kohlen.
- **Lavafall-Maul und Falllippe:** mehr Form an Drachenkopf und Säulen.
- **Felsrand (4 Formen), Säulenbündel (2), Trümmer:** gefaste Kanten, feinere Glutrisse, mehr Bruchsteine.
- **Aschefarn:** dichtere, schmalere Wedel.
- **Deckungssteine (2):** nur zu sehen, wenn die Ebene ohne die Arena „Krone der Drachen“ läuft.

Namen, Animationen und Platzierung sind gleich geblieben. Die PC-Fassung ändert sich nicht.

## Einbauen

Der Patch setzt auf `main` bei `af8e9b2` **mit eingebautem Paket 31** auf (beide ergänzen `docs/ASSETS.md` an derselben Stelle). Die Modelle selbst hängen nicht von Paket 31 ab.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (4 Dateien, alle ersetzen gleichnamige).
2. Im Spielordner `git apply Einbau/einbau.diff`: nur ein Abschnitt in `docs/ASSETS.md`. Code ändert sich nicht.
3. **Rückseiten neu rechnen** für `glutthron_mobil` und `glutthron_mobil_plus`. Bis dahin bleiben die getauschten Bausteine einseitig.
4. **Hindernisse:** In `umriss.js` ist nichts zu ändern, die Grundrisse sind nur näher an die PC-Modelle gerückt.
5. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neue Dateinamen gibt es nicht, `v2/js/vorrat.js` bleibt.

Bausatz und `_fern.bin` gehören immer zusammen.

## Grundriss

Verglichen mit den PC-Modellen, zwischen Knie und Kopf: Alle liegen jetzt bei höchstens 4 cm. Vorher war der Turm bis 18 cm daneben, die Falllippe 13 cm. Trümmer, Aschefarn und die Randstücke 2 und 4 sind zu niedrig für den Vergleich.

## Gemessen und geprüft

256 Blicke in Ebene 5 (Dreiecke / Zeichenaufrufe), mit den alten Rückseiten-Listen. Keine Fehler, keine fehlenden Dateien.

| Fassung | vorher, teuerster Blick | neu, teuerster Blick | vorher, 90 % der Blicke unter | neu, 90 % unter |
|---|---|---|---|---|
| Quest | 374k / 56 | 377k / 56 | 225k | 229k |

Mit neuen Rückseiten kommen Dreiecke dazu, bitte danach noch einmal messen. Die Quest-Grenze von 450k ist weit genug weg. Auf einer echten Quest wurde nichts getestet.

## So entstanden

`PFX=GT FARBE=0.05 node tools/assets/kit_schonend.mjs`, danach `glb_pack.mjs`, `kit_dazu.mjs` und `einzelstufen.mjs`. Jede Angabe endet auf `:0.05:0.2`, wenn nichts anderes dasteht:

- aus `glutthron.glb`: `Rippen:4200:0.01 Klinge:2200:0.005 Helm:2200:0.004 Truemmer:2600:0.012 Buendel[13]:5000:0.03 Rand[1234]:2000:0.015 Aschefarn:1900:0.012:0.03:0.1 Becken:5500:0.006 FallMaul:5000:0.008 Falllippe:3500:0.03`
- aus `glutthron_plus.glb`: `Deckung[12]:5000:0.015 Turm:7500:0.02`
