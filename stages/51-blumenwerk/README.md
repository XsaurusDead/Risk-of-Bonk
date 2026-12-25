# Neue Blumen und Wiesenpflanzen für die Ebene 1, Herbstfarben für alle Kronen

![Vorher und neu, PC und Brille](Bilder.jpg)

![Herbst mit violetten Riesen](Herbst.jpg)

## Das ist neu

**1. Alle Blumen und Blattpflanzen der Wiese.** Vorher hatten sie spitze, kantige Blütenblätter und geringelte Stängel. Jetzt sind Blüten und Blätter gebogen und gemalt: Margerite, Mohn, Lein, Zierlauch, Königskerze, Bodenblüher, Klee, Farne, Palmlilien und große Blattpflanzen, einzeln und als Gruppe.

**2. Pusteblumen und Lavendel.** Die Pusteblumen bestehen aus einzelnen Schirmchen statt aus Drahtkugeln, der Lavendel hat dichte Ähren. Hummeln und fliegende Schirmchen bleiben.

**3. Herbst.** Apfelbäume und Hecken färben sich jetzt mit und wiegen sich im Wind. Die blauen Riesen werden im Herbst violett.

**4. Gras auf dem PC sparsamer.** Ab 9 m und ab 19 m zeichnet das Spiel gröbere Halme, mit Bildvergleich ausgewählt. Das spart in den schweren Blicken 180.000 bis 250.000 Dreiecke. Zahl und Standorte der Halme bleiben gleich.

Standorte, Größen und Kollision sind unverändert.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `169068b`, ausgepackt mit `packen.mjs auf`).
2. Den Inhalt von `v2/assets/` kopieren. **Alle Dateien sind roh, noch nicht gepackt.**
   - **Neu:** `blumenwerk.glb`, `blumenwerk_fern.bin`, `blumenwerk_mobil.glb`, `blumenwerk_mobil_fern.bin` (die beiden `.bin` sind absichtlich leere Listen mit 8 Byte)
   - **Ersetzt:** `morgenhain_fern.bin`
3. Packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben.

Neu im Code ist `v2/js/blumenwerk.js`, kleine Änderungen stehen in `assets.js`, `lebenswelt.js`, `morgenhain.js` und `world1.js`. Fehlt das neue Kit, stehen wieder die alten Blumen da. Das habe ich ausprobiert.

## Gemessen und geprüft

| Ebene 1, Dreiecke | vorher (mit Paket 49) | neu | Richtwert |
|---|---|---|---|
| Brille, schwerster Blick | 470k | 473k | 450k |
| PC, schwerster Blick | 1.914k | 1.810k | 1.200k |
| PC, Mittel | 1.139k | 995k | |

- **Beide schwersten Blicke liegen noch über dem Richtwert.**
- Zwei Messungen am selben Ort weichen um bis zu 5k voneinander ab.
- Angesehen auf PC- und Brille-Fassung: Nahbilder und Rundgang im Herbst auf beiden, Rundgang am Tag nur auf dem PC. Nacht und Gewitter habe ich nicht angesehen. Keine Fehler, keine fehlenden Dateien.
- Einbau an einem frischen, ausgepackten Stand von `169068b` ausprobiert: Ergebnis ist Datei für Datei gleich.

Auf einer echten Quest wurde nichts getestet.
