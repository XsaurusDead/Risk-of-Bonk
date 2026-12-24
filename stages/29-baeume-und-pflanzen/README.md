# Bäume und Pflanzen: echte Kronen auch in der Ferne

![Quest vorher und neu](Bilder.jpg)

## Das ist neu

- **Tannen und Kiefern** (Frosttal und Grasland): Mittlere und ferne Fassung bestehen aus einzelnen Zweigen mit Schnee statt aus gestapelten Zackenkegeln.
- **Laubbäume, Kirschen, Birken und Büsche:** Die fernen Kronen waren glatte Ballons. Jetzt hat jede Laubfläche einen eigenen Ton, dazu mehr Einzelblätter am Rand.
- **Trauerweide, Apfelbaum und Schmucktanne** aus den Lebendigen Welten ebenso.
- **Wüste:**
  - Agave mit voller Blattrosette und offenen Blüten statt fünf Blättern und Rauten.
  - Papyrus mit Strahlendolden, auch in der Ferne (vorher umgedrehte Schirme).
  - Rohrkolben mit runden Kolben und mehr Halmen.
  - Palmen in der Ferne mit gefiederten Wedeln.

Namen, Stämme, Höhen und der Wind im Laub sind gleich geblieben.

## Einbauen

Der Patch setzt auf `main` bei `461d7ce` (Paket 28) auf.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (24 Dateien, alle ersetzen gleichnamige).
2. Im Spielordner `git apply Einbau/einbau.diff` (`docs/ASSETS.md` und das neue Werkzeug `tools/assets/pflanzenstufen.mjs`, kein Spielcode).
3. **Rückseiten neu rechnen** für `morgenhain`, `reifkrone`, `duenenglanz`, `duenenglanz_plus`, `lebenswelt/w1` und `w2`, je PC und `_mobil`. Bis dahin gelten die alten Listen weiter, nur die getauschten Pflanzen bleiben einseitig (Laub ist ohnehin beidseitig).
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neue Dateinamen gibt es nicht, `v2/js/vorrat.js` bleibt.

Bausatz und `_fern.bin` gehören immer zusammen.

## Gemessen und geprüft

256 Blicke je Ebene, der teuerste zählt (Dreiecke / Zeichenaufrufe), mit den alten Rückseiten-Listen. Keine Fehler, keine fehlenden Dateien.

| Ebene | Quest `main` | Quest neu | PC `main` | PC neu |
|---|---|---|---|---|
| 1 | 517k / 145 | 520k / 145 | 1.836k / 169 | 1.884k / 169 |
| 2 | 435k / 162 | 436k / 162 | 1.071k / 186 | 1.154k / 186 |
| 4 | 415k / 94 | 433k / 94 | 1.199k / 99 | 1.224k / 99 |

Ebene 1 liegt auf der Quest an der teuersten Stelle schon seit den Rückseiten über 450k, neun von zehn Blicken bleiben unter 416k. Auf einer echten Quest wurde nichts getestet.

Quelle: `werkstatt/natur.py` (Kronen und Zweige), `1-morgenhain/Quelle/m_baeume.py`, `2-reifkrone/Quelle/frost.py`, `4-duenenglanz/Quelle/m_natur.py`.
