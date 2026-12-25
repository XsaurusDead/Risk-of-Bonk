# Paket 69: Gegner treten auf, statt einfach dazustehen

![Je Zeile ein Ablauf von links nach rechts: Auftritte in den Ebenen 1 bis 4, in der letzten Zeile bemerken zwei Gegner den Spieler](Bilder.jpg)

## Das ist neu

**Auftritt mitten im Spiel (`auftritt.js`)**

Kamen Gegner erst im Spiel dazu (Hinterhalt, Wellen am Schrein und an den Siegeln, Wespennest, Streuner), standen sie bisher im nächsten Bild einfach da. Jetzt:
- **Ebene 1, Läufer:** Dornenranken brechen als geschlossene Knospe aus der Erde, platzen auf, und das Tier springt heraus. Laub fliegt hoch und segelt zu Boden, die Ranken versinken.
- **Ebene 2, Läufer:** Eisdornen sprengen den Schnee, der Wolf springt zwischen ihnen heraus.
- **Ebene 4, Schakale:** Sprung aus dem aufspritzenden Sand.
- **Flieger** (Haingeist, Schneegeist): Laub oder Schneeflocken wirbeln spiralig zusammen und verdichten sich zur Gestalt.
- **Mumien, Skorpione und Skelette** hatten schon eine eigene Bewegung. Unter ihnen reißt jetzt auch der Boden auf.
- Stirbt ein Gegner mitten im Sprung, fällt er zu Boden.

**Aufmerken (`auftritt.js`)**

Bemerkt ein Gegner den Spieler oder flieht ein Tier vor ihm, duckt es sich kurz, fährt hoch und setzt wieder auf. Vierbeiner steigen vorn hoch, Aufrechte fahren zurück, Flieger zucken nach oben. Im Rudel geschieht das leicht versetzt. Bisher ging es aus dem Stand ins Rennen.

**Einschläge aus Paket 68 (`wucht.js`)**
- Die Netze entstehen jetzt beim Laden der Ebene und werden mit vorgewärmt. In Paket 68 wurden sie erst beim ersten Einschlag angelegt, das hätte auf der Brille einmal haken können.
- Staubwolken laufen unten weich aus, statt am Hang eine gerade Kante zu zeigen.
- Sechs statt vier Einschläge gleichzeitig.

Alles ist reines Bild. Ort, Laufweg, Angriffe und Trefferzeitpunkte rechnet weiter die Simulation. Bosse und Minibosse bleiben, wie sie sind.

## Einbauen (gegen main `894c0df`, **nach Paket 68**)

1. `Einbau/code.diff` anwenden:
   - `view.js`: vier Zeilen (Import, Anlegen im Konstruktor, `neu(v)` am Ende von `createEnemy`, `update(dt)` nach der Schleife über die Gegner).
   - `level2.js`: Die zwei Zauberexplosionen (`boom`, Eis) beim Erscheinen von Hinterhalt und Siegelwelle entfallen. Sie malten schwarze Brandflecken in den Schnee.
2. `Einbau/v2/js/` kopieren: `auftritt.js` ist neu und muss in den Vorrat, `wucht.js` ersetzt die Fassung aus Paket 68.
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Keine Modelle, keine Texturen.

## Technik

Ranken, Dornen, Laub, Flocken und Sand rechnet die Grafikkarte, zwei Netze je Ebene für bis zu zehn Auftritte gleichzeitig. Sie sind nur sichtbar, solange etwas läuft. Der Auftritt spielt bis 24 m Entfernung und erst drei Sekunden nach dem Start der Ebene. Nach 0,95 s (Aufmerken 0,5 s) steht das Modell wieder genau in seiner Ruhelage.

## Geprüft

- Auftritte auf der Brille und auf dem PC in den Ebenen 1 bis 4, ohne Fehler und ohne fehlende Datei. Zwei Gegner samt Auftritt kosten auf der Brille 14.000 bis 28.000 Dreiecke.
- Echter Hinterhalt aus der Simulation: Ebene 1 auf dem PC, Ebene 2 auf der Brille.
- Tod mitten im Sprung: Ebene 2, Brille und PC.
- Aufmerken: Ebene 1 auf dem PC, danach Lage und Größe wieder genau auf Ruhewert.
- Nicht geprüft: Aufmerken auf der Brille, VR-Turbo, echte Quest, zwei Spieler gleichzeitig.
