# Neue Kronen für alle Bäume, Tannen und Büsche der Ebene 1

![Vorher und neu, PC und Brille](Bilder.jpg)

![Aus der Nähe: oben Brille, unten PC](Nah.jpg)

## Das ist neu

**1. Laubbäume und Büsche haben ein echtes Blätterdach.** Vorher bestanden sie aus gestreiften Klumpen mit großen Zacken. Jetzt liegt gemaltes Laub auf einer weichen, geschlossenen Krone, und davor stehen kleine Zweige als echte Form. Das gilt für Eichen, Birken, Blutbuchen, Kirschen, die blauen Riesen, den Ahnenbaum in der Arena, Apfelbäume, Hecken und Büsche.

**2. Nadelbäume sind neu.** Sie haben Quirle aus Nadelzweigen um einen dunklen Kern, auch die Riesentannen.

**3. In der Ferne bleiben die Kronen rund.** Jeder Baum hat eigene Fernnetze, in denen die einzelnen Laubballen erhalten sind.

**4. Mauern, Sockel, Wagen und Wäsche** haben auf der Brille sparsamere Fernlisten, mit Bildvergleich geprüft.

Stämme, Äste, Blüten, Äpfel, Standorte und Kollision sind unverändert. Wind, Frost und Herbst wirken auf das neue Laub wie auf das alte.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `4e6d6d6`, ausgepackt mit `packen.mjs auf`).
2. Den Inhalt von `v2/assets/` kopieren. **Alle Dateien sind roh, noch nicht gepackt.**
   - **Neu:** `laubwerk.glb`, `laubwerk_fern.bin`, `laubwerk_mobil.glb`, `laubwerk_mobil_fern.bin`, `laubwerk_mobil_horizont.bin`
   - **Ersetzt:** `morgenhain_mobil_fern.bin`, `morgenhain_mobil_horizont.bin`
3. Packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben.

Neu im Code ist `v2/js/laubwerk.js`. Fehlt das Laubwerk, stehen wieder die alten Bäume da. Das habe ich ausprobiert.

## Gemessen und geprüft

| Schwerster Blick der Ebene 1 | live | neu | Richtwert |
|---|---|---|---|
| Brille | 476k | 470k | 450k |
| PC | 2.009k | 1.914k | 1.200k |

- **Beide Werte liegen noch über dem Richtwert.** Sparsamere Bäume waren möglich (455k auf der Brille), sahen in der Ferne aber kantig und dunkel aus. Ich spare als Nächstes bei Blumen, Gras und Fernstufen.
- Zwei Messungen am selben Ort weichen um bis zu 5k voneinander ab.
- Angesehen auf PC und Brille-Fassung bei Tag, im Herbst nur auf der Brille-Fassung: Arena, Dorf, Wald, Weite und von oben. Keine Fehler, keine fehlenden Dateien.
- Einbau an einem frischen, ausgepackten Stand von `4e6d6d6` ausprobiert: Ergebnis ist Datei für Datei gleich.

Auf einer echten Quest wurde nichts getestet.
