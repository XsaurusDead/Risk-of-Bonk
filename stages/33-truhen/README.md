# Truhen: verziert, mit Nieten, Ranken und Wappen

![Vorher und neu](Bilder.jpg)

## Das ist neu

- **Waldtruhe (Ebene 1, PC und Quest):** Goldranken mit Blättern um das Schloss, ein Smaragd darunter, Blätterkranz mit Stern und Edelstein auf dem Deckel, Nieten auf allen Bändern, Eckbeschläge und Goldkanten.
- **Grubentruhe (Ebene 3, PC und Quest):** gekreuzte Hacken aus Messing, Hackenwappen auf dem Deckel, Messingleisten, mehr Nieten. An zwei Ecken wachsen Kristalle aus dem Boden. Auf der Quest fehlten vorher alle Nieten am Unterteil.
- **Frosttruhe (Ebene 2, Quest):** Schneeflocken, Eisrauten auf den Bändern und gefasste Kristalle, wie am PC.

Maße, Drehpunkt des Deckels, Aufklappen und Goldinhalt sind gleich geblieben. Die Truhen der Ebenen 4 und 5 waren schon reich verziert und bleiben.

**Neu im Code:** Truhen wurden bisher bis 45 m immer voll gezeichnet. Jetzt schaltet `view.js` in zwei Schritten auf einfachere Stufen um: auf der Quest ab 9 und 20 m, am PC ab 16 und 32 m. Das gilt für die Truhen aller fünf Ebenen. Dadurch kosten die feineren Truhen fast nichts.

## Einbauen

Der Patch setzt auf `main` bei `af8e9b2` **mit eingebauten Paketen 31 und 32** auf (`docs/ASSETS.md` und `reifkrone_mobil` bauen auf ihnen auf).

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (12 Dateien, alle ersetzen gleichnamige).
2. Im Spielordner `git apply Einbau/einbau.diff`: `v2/js/view.js` (Fernstufe der Truhen) und ein Abschnitt in `docs/ASSETS.md`. `v2/js/view.js` liegt auch fertig bei.
3. **Rückseiten:** Für `morgenhain`, `morgenhain_mobil`, `erzherz`, `erzherz_mobil`, `erzherz_mobil_plus` und `reifkrone_mobil` hat sich nur die Truhe geändert. Beim nächsten Rechnen bitte mitnehmen, die Listen aller anderen Bausteine gelten weiter.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neue Dateinamen gibt es nicht, `v2/js/vorrat.js` bleibt.

Bausatz und `_fern.bin` gehören immer zusammen.

## Gemessen und geprüft

Dreiecke je Truhe, Unterteil und Deckel zusammen:

| Truhe | PC vorher | PC neu: nah / mittel / fern | Quest vorher | Quest neu: nah / mittel / fern |
|---|---|---|---|---|
| Ebene 1 | 6.689 | 10.299 / 5.607 / 1.898 | 1.658 | 8.284 / 4.555 / 2.062 |
| Ebene 2 | 22.254 | 22.254 / 11.731 / 3.637 | 1.294 | 4.970 / 3.573 / 2.234 |
| Ebene 3 | 3.503 | 5.632 / 3.405 / 2.338 | 1.583 | 4.800 / 2.761 / 1.290 |

256 Blicke je Ebene (Dreiecke / Zeichenaufrufe). Keine Fehler, keine fehlenden Dateien.

| Fassung | vorher, teuerster Blick | neu, teuerster Blick | vorher, 90 % der Blicke unter | neu, 90 % unter |
|---|---|---|---|---|
| Quest, Ebene 1 | 521k / 148 | 518k / 145 | 418k | 413k |
| Quest, Ebene 2 | 438k / 164 | 439k / 165 | 298k | 298k |
| Quest, Ebene 3 | 382k / 100 | 381k / 100 | 280k | 280k |
| Quest, Ebene 4 | 398k / 94 | 398k / 94 | 310k | 310k |
| PC, Ebene 1 | 1.877k / 166 | 1.884k / 169 | 1.666k | 1.673k |

Im Spiel angesehen: geschlossen und offen in den Ebenen 1 und 3 auf Quest und PC sowie in Ebene 2 auf der Quest, dazu die Fernstufen. In Ebene 5 verdeckte der Magier einen Teil der Truhe. Der teuerste Quest-Blick der Ebene 1 lag schon vorher über der Grenze von 450k. Auf einer echten Quest wurde nichts getestet.

## So entstanden

Quelle: `1-morgenhain/Quelle/m_schatz.py` und `3-erzherz/Quelle/m_einrichtung.py` (`truhe_unten`, `truhe_oben`), volle Modelle in `Modelle/`. Die PC-Fassungen kommen aus `werkstatt/bauen.py … --kit --nur=pc`, ebenso die Quest-Fassung der Frosttruhe. Die Quest-Fassungen der Ebenen 1 und 3 sind daraus verkleinert mit `FARBE=0.05 node tools/assets/kit_schonend.mjs`:

- `PFX=MH`: `Truhe_Korpus:6000:0.0015:0.05:0.2 Truhe_Deckel:2100:0.0015:0.05:0.2`
- `PFX=EH`: `Truhe_Korpus:3300:0.005:0.05:0.2 Truhe_Deckel:1500:0.004:0.05:0.2`
