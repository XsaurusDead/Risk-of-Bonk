# Nachbesserungen

Kleines Paket, setzt auf dem Paket Lebendige Welten auf. Es tauscht Modelle unter `v2/assets/` aus und ändert drei Skripte und ein Werkzeug.

![Pilzfechter und Dornenschütze schauen geradeaus](Blick.jpg)

## Was sich ändert

- **Blick der Gegner, Ebene 1:** Pilzfechter (`SporeDuelist`) und Dornenschütze (`ThornScout`) schauen geradeaus. Vorher zeigten die Augen nach außen.
- **Bausätze der Ebenen 1, 3, 4 und 5** (`morgenhain`, `erzherz`, `duenenglanz`, `glutthron`): Rinde, Metall und Seile laufen sauber um Stämme, Rohre und Griffe, ohne quer verzogene Streifen. Ringe sind geschlossen. Der Felsbrocken der Ebene 1 ist neu gebaut. Die Fernstufen dazu sind neu gerechnet.
- **Rückseite aller Tafeln** (`sternenwerk.js`): Von hinten war die Welttafel am Globus eine kahle braune Platte, durch die Teile der Knöpfe stießen. Jetzt ist sie nachtblauer Lack mit goldener Sternkarte: Strahlenstern, Gradring mit umlaufendem Licht, Mondbahn, Ecksonnen und Rautenband. Der Shader zeichnet sie, sie kostet keine zusätzlichen Dreiecke und gilt für jede Tafel mit Rahmen.
- **Löcher an Gangecken der Mine** (`erzherz.js`): An einigen Ecken fehlte hinter der Felskante ein Stück Gang, man sah ins Schwarze. Die Sichtprüfung berücksichtigt jetzt, dass der Fels an Ecken abgerundet ist.
- **Vorlade-Liste** (`tools/vorladen.cjs`): Das Werkzeug wartet, bis wirklich nichts mehr lädt. Vorher hing die Liste davon ab, wie ausgelastet der Rechner war. Zwei Läufe hintereinander ergeben jetzt dieselbe Datei.

![Rückseite der Welttafel, links vorher, rechts jetzt](Tafel.jpg)

![Gangecke in der Mine, links vorher mit Loch, rechts vollständig](Gang.jpg)

Namen, Maße, Stoffe und Dreieckszahlen der Bausteine bleiben praktisch gleich, Kollision und Platzierung ändern sich nicht. Größte Abweichung ist der Felsbrocken der Ebene 1 (PC 2.759 auf 3.028 Dreiecke, Quest 744 auf 782).

## Einbauen

1. `git apply Einbau/einbau.diff` (passt auf den Stand mit Lebendige Welten). Passt er nicht, liegen die fertigen Dateien unter `v2/js/` und `tools/`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. `node tools/vorladen.cjs`, danach `node tools/fassung.mjs` ausführen.

Immer alle Dateien eines Bausatzes zusammen tauschen: Die `_fern.bin` passen nur zur Modelldatei aus demselben Paket.

## Geprüft

- **Ebenenwechsel** auf einer frischen Kopie mit genau diesem Paket: alle fünf Ebenen nacheinander, jeweils mit Rückkehr ins Schloss, am PC und in der Quest-Fassung, dazu die Bosse der Ebenen 1 bis 4 im Kampf: keine Fehlermeldung, keine fehlende Datei.
- **Grafikspeicher:** Im Schloss pendelt sich die Zahl der Netze ein (PC 408, Quest 406), es bleibt nichts liegen.
- **Gangecken:** 1.068 Blicke an Gangecken auf zwei Karten am PC und 276 in der Quest-Fassung, jeweils verglichen mit dem Bild ohne Sichtprüfung: keine Abweichung. Vorher fehlte bei 6 von 546 Blicken etwas. Kosten auf der Quest: im Mittel 95.000 statt 91.000 Dreiecke, höchstens 229.000.
- **Tafel und Pausenmenü** von vorn und hinten, beide Gegner von vorn, jeweils PC und Quest-Fassung angesehen.
- **Modelldateien** mit dem glTF-Prüfer: keine Fehler.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.
