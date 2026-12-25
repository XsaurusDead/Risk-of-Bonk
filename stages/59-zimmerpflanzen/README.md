# Paket 59: Neue Zimmerpflanzen für das Schloss

![Vorher, neu auf dem PC und neu auf der Brille](Bilder.jpg)

## Das ist neu

- **Rosenbäumchen** (für `MO_Pflanze_8`): drei umeinander gewundene Stämme mit Wurzeln, fünf Laubkronen aus gewölbten Blättern, violette und rosa Blüten.
- **Leuchtfarn** (für `MO_Pflanze_6`): 14 gefiederte Wedel und sechs glühende Laternenblüten an gebogenen Stielen.
- **Monstera** (für `MO_Pflanze_7`): zehn große geschlitzte Blätter an langen Stielen.

Alle drei stehen in glasierten Töpfen mit Goldringen und goldenen Sternen oder Monden. Jede Krone, jeder Wedel und jedes Blatt nickt für sich. Standorte, Topfmaße, Kollision und Licht sind unverändert.

**Dazu eine Korrektur für Paket 58:** `assets.js` übernimmt das Glutbild nur für eine feste Liste von Stoffnamen, `FS` fehlte darin. Jetzt leuchten die Noten, Gemmen und das Irrlicht der Fundstücke und die Laternenblüten des Farns.

## Einbauen

Paket 58 muss schon drin sein.

1. `Einbau/einbau.diff` anwenden (gegen main `42ff25b` mit Paket 58). Es ändert `v2/js/schlossfund.js`, eine Zeile in `v2/js/assets.js` und `tools/schlossfund/packe.sh` und legt `tools/schlossfund/zimmer.py` an.
2. Den Inhalt von `Einbau/v2/assets/schloss/` kopieren. Die vier Dateien sind roh, bitte wie üblich packen.
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Fehlt der Bausatz, bleiben die alten Pflanzen stehen.

## Geprüft

- PC und Brille: Halle, Laden und Garten ohne Fehler und ohne fehlende Dateien.
- Dreiecke je Pflanze auf der Brille: Bäumchen 6.400, Farn 8.300, Monstera 5.700 (vorher 2.800, 6.200, 5.300).
- Nicht auf einer echten Quest getestet.
