# Paket 60: Schwung, die lebendige Bewegungsschicht

![Je Figur: oben ohne, unten mit Schwung. Lauf, Kurve, Halt, Blick nach rechts und links, Treffer](Bilder.jpg)

## Das ist neu

`v2/js/schwung.js` rechnet nach jedem `mixer.update()` und kommt bei allen Gegnern, Minibossen, Bossen und Tieren zur Haltung des Clips dazu. Der Endboss behält seine eigene Schicht, die Museumsfiguren bleiben, wie sie sind.

- **Nachschwingen:** Schwänze, Umhänge, Schleier, Ohren, Ketten und Zöpfe hängen der wirklichen Bewegung nach. Im Lauf wehen sie nach hinten, in Kurven nach außen, beim Anhalten schlagen sie durch.
- **Kurvenlage:** Der Oberkörper legt sich in Kurven und ins Beschleunigen, die Füße bleiben stehen.
- **Blick:** Kopf, Hals und Augen folgen dem Spieler. Im Angriff nur noch wenig, im Tod gar nicht.
- **Treffer:** Jeder Treffer stößt den Körper vom Spieler weg und federt zurück, auch mitten im Angriff. Starke Treffer und kritische Treffer stoßen stärker.
- **Kein Gleichschritt:** Stehen, Gehen und Laufen beginnen bei jeder Figur an einer anderen Stelle.

Clips, Dauern, Trefferzeitpunkte und Knochen sind unverändert.

## Einbauen

1. `Einbau/einbau.diff` anwenden (gegen main `42ff25b` mit den Paketen 58 und 59). Es legt `schwung.js` an und ändert je ein bis zwei Zeilen in `assets.js`, `scenegraph.js` und `view.js` (Treffer-Ereignis).
2. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

## Geprüft

- Im Spiel ohne Fehler: Ebene 1 auf dem PC, Ebenen 1, 4 und 5 in der Brillen-Fassung, mit allen gewöhnlichen Gegnern der Ebenen 4 und 5.
- Rechenzeit im Testaufbau: rund 0,01 bis 0,03 ms mehr je Figur und Bild. Auf der Brille wirkt die Schicht bis 15 m, auf dem PC bis 28 m.
- Nicht auf einer echten Quest getestet. Ebenen 2 und 3 nur im Testaufbau (Frostritter), nicht im Spiel.
