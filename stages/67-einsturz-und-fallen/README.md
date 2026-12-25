# Paket 67: Was einbricht, zerbricht wirklich; Pfeilfallen mit Mechanik

![Je Zeile ein Ablauf von links nach rechts: morsche Bohlen, Lorenunfall, Pendelbeil, Einsturz im Sonnentempel, Pfeilfalle, Säule der Pfeilfalle, Pfeilgang](Bilder.jpg)

(Die Reihen „Bohlen“ und „Lorenunfall“ stammen aus einem Zwischenstand, danach wurde nur noch die schwarze Unterlage des Erzhaufens entfernt.)

## Das ist neu

**Ebene 3, Mine (`einsturz.js`)**
- **Morsche Bohlen:** Sie sacken beim Knarren einzeln durch. Beim Einbruch zersplittert jede Bohle mit hellen Bruchkanten, die Hälften kippen zur Mitte, schlagen an die Schachtwände und poltern in die Tiefe. Einige Stümpfe bleiben am Rand stehen. Die grell orangen Klötze des alten Effekts `ehbruch` sind weg.
- **Lorenunfall:** Die Lore rumpelt über jeden Schienenstoß, springt vom Gleisende, kippt in der Luft und rutscht mit Funken an die Wand. Das Erz fliegt als einzelne Brocken heraus und bleibt liegen. Zwei Räder springen ab, rollen davon und fallen taumelnd um.
- **Pendelbeil:** Eine Sichel aus Wind folgt der Schneide, am Umkehrpunkt rieselt Staub vom Balken.

**Ebene 4, Wüste**
- **Einsturz im Sonnentempel (`einsturz.js`):** Beim Beben bricht Glut durch die Fugen der Sternenplatte. Dann klappt jede Platte um ihre Außenkante weg, zerbricht und schlägt an die Schachtwand. Aus der Tiefe steigen Licht und Staub.
- **Pfeilgang der großen Pyramide (`fallen.js`):** Die Druckplatten sinken in ihren Rahmen, ein Sonnenkreis lodert auf, aus der Pfeilwand stäubt es, dann heben sie sich in Rasten.
- **Treibsand:** Die gerade Naht, die sich mit dem Strudel drehte, ist weg.

**Ebene 1, Grasland (`fallen.js`)**
- **Pfeilfalle:** Die Platte rastet ein. Eine Glutspur aus Runen läuft durchs Gras zur Säule und an ihr hoch, genau in den 0,3 s bis zum ersten Schuss. Bei jedem der drei Schüsse gibt es Rückstoß, Funken und Staub, der nächste Pfeil rutscht nach. Danach lädt die Rune auf der Platte sieben Sekunden lang sichtbar wieder auf.

Auslöser, Schaden, Zeiten und Kollisionen sind unverändert.

## Einbauen (gegen main `8d61368`, nach Paket 66)

1. `Einbau/code.diff` anwenden: `arenen.js`, `duenenglanz.js`, `level4.js`, `world1.js`, `world3.js`, `world4.js`. In `level4.js` ist es eine Zeile im Effekt `f4pfeil`: `view.world.trapFx?.(ev)`.
2. `Einbau/v2/js/` kopieren: `einsturz.js` ist neu und muss in den Vorrat. `fallen.js` enthält bereits den Speer-Auslöser für Mitspieler aus main.
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Keine Modelle, keine Texturen.

## Technik

Alle Bruchstücke werden mit `bruch.js` aus den vorhandenen Modellen geschnitten. Die Bohlen entstehen beim Näherkommen (ab 12 m, höchstens ein Schacht je Bild), die Sternenplatte beim Öffnen des Tors. So ruckelt es im Moment des Einbruchs nicht. Alles lässt sich über `reset()` zurücksetzen.

## Geprüft

- Jeder Ablauf auf Brille (`?leicht=1`) und PC, ohne Fehler und ohne fehlende Dateien. Pendelbeil nur auf dem PC.
- Zurücksetzen und zweites Auslösen: Bohlen und Lore auf dem PC, Tempelboden auf Brille und PC.
- Pakete 66 und 67 nacheinander auf main `8d61368` angewendet: Ergebnis gleich der geprüften Fassung.
- Nicht geprüft: VR-Turbo, echte Quest, zwei Spieler gleichzeitig, Zurücksetzen der Pfeilfallen und Druckplatten.
