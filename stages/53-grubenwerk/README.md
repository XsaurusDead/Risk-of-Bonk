# Neue Fundstücke für die Mine (Ebene 3), Last unverändert

![Vorher und neu auf dem PC](Bilder.jpg)

![Im Stollen auf der Brille](Gelaende.jpg)

## Das ist neu

**1. Alle zehn Fundstücke der Mine neu gebaut.** Es waren die Stücke aus den „Lebendigen Welten“, die neben den übrigen Bauten grob wirkten.

- **Kanarienkäfig:** Vogel mit Gefieder auf der Schaukel, Käfig aus einzelnen Stäben, gemaltes Schild, Grubenhelm am Pfosten.
- **Riesenkristalle:** innen gemaserte Kristalle in Türkis und Violett, die langsam an- und abschwellen, leuchtende Adern im Fels.
- **Pilzgarten:** leuchtend getupfte Hüte mit Lamellen und Tropfen, Moosboden, Leiter, Flechtzaun, Korb und Gießkanne.
- **Wasserrad:** drehendes Rad mit Speichen und Schaufeln, Zahnräder greifen ineinander, Wasserfall mit Schaum und Ringen im Becken.
- **Schmelzofen:** gemauerter Turm mit Kupferhaube, Glut im Ziegelbogen, fließende Schmelze, Blasebalg pumpt.
- **Fossilienwand:** Schieferplatte mit schillerndem Ammoniten, Fischskelett, Trilobiten und Farn, darüber das Messnetz der Ausgräber.
- **Grubenlok:** genieteter Kessel mit Messingringen, Führerstand, Speichenräder, Glocke, Lampe. Der Kessel zittert, der Zeiger schlägt aus.
- **Sinterbecken:** geschichtete Kalkterrassen mit Wasserfällen und Ringen, ein Höhlenfisch zieht Kreise.
- **Edelsteinbaum:** gewundener Stamm, geschliffene Blätter in fünf Farben, acht Äste schwingen einzeln, Laternenfrüchte.
- **Koboldtür:** Bogen aus Keilsteinen, Augen hinter dem Guckloch wandern, Stiefel, Briefkasten, Holzstapel, Laterne.

**2. Saubereres Leuchten auf der Brille.** Schmale Kanten neben Leuchtendem im Bildblatt bekamen dessen Licht ab, zum Beispiel violette Striche auf den Schaufeln. Das ist in der Mine behoben und auch in der Wüste aus Paket 52, deshalb liegt `wuestenwerk_mobil.glb` hier noch einmal bei.

Standorte, Größen und Kollision sind unverändert.

## Einbauen

Setzt Paket 52 voraus.

1. `Einbau/einbau.diff` anwenden (gegen main `562fc8f` mit Paket 52, ausgepackt mit `packen.mjs auf`).
2. Den Inhalt von `v2/assets/` kopieren. **Alle Dateien sind roh, noch nicht gepackt.**
   - Neu: `grubenwerk.glb`, `grubenwerk_fern.bin`, `grubenwerk_mobil.glb`, `grubenwerk_mobil_fern.bin`
   - Ersetzt: `wuestenwerk_mobil.glb` (nur das Leuchtbild, Netz gleich)
3. Packen, `node tools/fassung.mjs` und die Vorlade-Liste neu schreiben.

Neu im Code ist `v2/js/grubenwerk.js`. In `lebenswelt.js` ändern sich zwei Zeilen, in `assets.js` eine. Fehlt das neue Kit, stehen wieder die alten Stücke da.

## Gemessen und geprüft

| Ebene 3, Dreiecke | vorher | neu | Richtwert |
|---|---|---|---|
| Brille, schwerster Blick | 532k | 535k | 450k |
| Brille, Mittel | 90k | 90k | |
| PC, schwerster Blick | 2.122k | 2.121k | 1.200k |
| PC, Mittel | 312k | 313k | |

- **Die schwersten Blicke der Mine lagen schon vorher über dem Richtwert, auf dem PC deutlich.** Das kommt nicht von den Fundstücken. Ich sehe mir als Nächstes an, woher es kommt.
- Zwei Messungen am selben Ort weichen um bis zu 5k voneinander ab.
- Angesehen: alle zehn Stücke einzeln auf PC und Brille, neun davon im Stollen auf der Brille. Die Grubenlok steht nur in manchen Karten und war in der geprüften nicht dabei. Keine Fehler, keine fehlenden Dateien.
- Einbau zusammen mit Paket 52 an einem frischen, ausgepackten Stand von `562fc8f` ausprobiert: Ergebnis ist Datei für Datei gleich.

Auf einer echten Quest wurde nichts getestet.
