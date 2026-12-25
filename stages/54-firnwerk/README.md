# Neue Fundstücke für das Frostschloss (Ebene 2)

![Vorher und neu auf dem PC](Bilder.jpg)

![Im Gelände auf der Brille](Gelaende.jpg)

## Das ist neu

Alle acht Fundstücke des Frostschlosses sind neu gebaut. Es waren die Stücke aus den „Lebendigen Welten“, die neben den übrigen Bauten grob wirkten.

- **Iglu:** versetzte Schneeblöcke mit Eiskanten, warmes Licht hinter einem Fellvorhang, Windfang aus Holz, Laterne, Leine mit pendelnden Fischen, Fischeimer.
- **Schneemann:** gestrickter Schal, der im Wind weht, Filzzylinder mit Stechpalme, Fausthandschuhe, Kohleaugen, Möhrennase, Reisigbesen. Der Kopf nickt, ein Arm winkt, auf dem Hut sitzt ein Rotkehlchen.
- **Schneeburg:** gemauerter Ring mit zwei Türmen, Zinnen mit Schneehauben, wehende Sternwimpel, innen Schneebälle, Eimer und Schaufel.
- **Eisschwan:** geschliffenes Eis mit einzelnen Schwungfedern und Krönchen, Sockel mit Schneeflocken und Eiszapfen.
- **Totempfahl:** geschnitzte Eule, Lachs und Bär mit bemalten Flügeln aus einzelnen Federn, Türkisplättchen, Metallbänder, schaukelnde Federn.
- **Schneeglöckchen:** Blüten mit gebogenen Blättern und grünen Tupfen, die sich einzeln wiegen.
- **Nordlichtbaum:** gewundener Eisstamm mit Kristallzweigen, bunte Lichttropfen, die in drei Gruppen schwingen.
- **Schmucktanne:** dichte Zweige mit Schnee, Kugeln, Lichterkette, an der 20 Lichter einzeln pulsieren, drehender Stern, Geschenke.

Standorte, Größen und Kollision sind unverändert.

## Einbauen

Setzt Paket 53 voraus.

1. `Einbau/einbau.diff` anwenden (passt auf main `5a1e8e8` mit Paket 53, ausgepackt mit `packen.mjs auf`).
2. Den Inhalt von `v2/assets/` kopieren. **Alle Dateien sind roh, noch nicht gepackt.** Alle vier sind neu, ersetzt wird nichts:
   - `firnwerk.glb`, `firnwerk_fern.bin`, `firnwerk_mobil.glb`, `firnwerk_mobil_fern.bin`
3. Packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben.

Neu im Code ist `v2/js/firnwerk.js`, in `lebenswelt.js` ändern sich zwei Zeilen. Fehlt das neue Kit, stehen wieder die alten Stücke da.

`v2/js/lebenswelt.js` in diesem Ordner stammt noch vom Stand mit Paket 52 vor euren Änderungen. Bitte das Diff nehmen, nicht die Datei kopieren.

## Gemessen und geprüft

| Ebene 2, Dreiecke | vorher | neu | Richtwert |
|---|---|---|---|
| Brille, schwerster Blick | 491k | 497k | 450k |
| Brille, Mittel | 227k | 230k | |
| PC, schwerster Blick | 1.267k | 1.297k | 1.200k |
| PC, Mittel | 615k | 634k | |

- **Die schwersten Blicke liegen über dem Richtwert, das war schon vorher so.**
- Zwei Messungen am selben Ort weichen um bis zu 5k voneinander ab.
- Angesehen: alle acht Stücke einzeln auf PC und Brille, sieben davon im Gelände auf der Brille. Den PC-Rundgang im Gelände habe ich nur gemessen, nicht angesehen. Keine Fehler, keine fehlenden Dateien.
- Einbau zusammen mit den Paketen 52 und 53 an einem frischen, ausgepackten Stand von `562fc8f` ausprobiert: Ergebnis ist Datei für Datei gleich. Auf `5a1e8e8` habe ich geprüft, dass sich die Diffs von 53 und 54 ohne Konflikt anwenden lassen.

Auf einer echten Quest wurde nichts getestet.
