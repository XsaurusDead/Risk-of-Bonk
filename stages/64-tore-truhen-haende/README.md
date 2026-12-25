# Paket 64: neue Bewegungen für Tore, Portale, Truhen, Türen, Hände und Zauberbuch

![Je Zeile ein Ablauf von links nach rechts: Haintor, Eissperre, Mineneingang, Herz des Schlosses, Sonnentor, Sonnenportal, Portal der Mine, Heimweg, Schlosstür, Truhe, Buch](Bilder.jpg)

## Das ist neu

**Tore und Portale** (`tore.js`, `bruch.js`)

- **Haintor (Ebene 1):** Ein Schlüssel aus Licht dreht sich im Schloss, die Querbretter bersten, der Efeu reißt, dann schwingen beide Flügel auf. Vorher versank das Tor im Boden.
- **Eissperre (Ebene 2):** Der Schlüssel fliegt ins Eis und dreht sich, leuchtende Risse laufen durch die Wand, sie zerspringt in Blöcke, die fallen, liegen bleiben und schmelzen.
- **Mineneingang (Ebene 2):** Drei Stöße von innen, dann fliegen die Bohlen heraus. Dahinter glüht der Stollen.
- **Herz des Schlosses (Ebene 2):** Es schlägt immer schneller, bekommt Risse und birst mit einer Lichtsäule. Kristalle, Goldring und Sockel zerbrechen und versinken.
- **Sonnentor (Ebene 4):** Das Horusauge öffnet sich, Glut läuft durch alle Goldlinien, die Siegelsäule schraubt sich in den Boden, die Platte senkt sich in fünf schweren Rucken, Sand rieselt aus dem Sturz.
- **Portale (Ebenen 3, 4 und 5):** Zwei Funken laufen am Rahmen hoch, dann reißt die Fläche auf. Dahinter liegt ein Schlund mit Tiefe, der sich beim Bewegen des Kopfes verschiebt. In den Ebenen 4 und 5 steigt der Bogen vorher ruckweise aus dem Boden.

**Truhen** (`truhen.js`): Sie rütteln, wenn man näher kommt. Beim Öffnen springt das Schloss auf, der Deckel schwingt mit Feder, Licht und Goldmünzen kommen heraus.

**Schlosstüren:** Griff hebt sich, Runenscheibe dreht und leuchtet, Lichtspalt, dann schwingen die Flügel mit Überschwingen auf. Ringe und Kränze pendeln nach. Beim Zufallen federt die Tür und der Riegel fällt.

**Hände:** Alle acht Haltungen haben jetzt 12 Sekunden Fingerspiel. Finger folgen den Tasten mit Feder, beim Zaubern stoßen sie zurück.

**Zauberbuch:** Deckel mit Feder, sieben statt fünf Seiten fächern auf, die Seite hebt sich beim Blättern an der Ecke, Daumen und Zeigefinger geben sie frei.

Bruchstücke fallen, prallen und rutschen wirklich (`bruch.js`). Je Stoff ist es ein einziger Zeichenaufruf. Neue Klänge für alle Abläufe stehen in `audio.js`.

## Einbauen (gegen main `f87fe18`)

1. `Einbau/code.diff` anwenden: `audio, glutthron, haende, herzblatt, kodex, rig, schlosstueren, winterfest, world1, world2, world3, world4`.
2. `Einbau/view.diff` ist ein **Vorschlag** für `view.js`, fünf kleine Stellen, die die Truhen an `truhen.js` übergeben. Ohne diesen Teil bleiben die Truhen wie bisher, alles andere läuft trotzdem.
3. `Einbau/v2/js/` kopieren: `tore.js`, `bruch.js`, `truhen.js` sind neu und müssen in den Vorrat.
4. `Einbau/v2/assets/schatzkammer/` kopieren (vier Hände, roh), danach wie üblich packen.
5. `Einbau/tools/figuren/haende.mjs` kopieren (Autorenwerkzeug, das Spiel braucht es nicht).
6. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Unverändert: Ereignisse, Zeitpunkte und Kollisionen der Sim. Durchgänge sind weiterhin sofort frei, die Bewegung ist nur Bild. Clipnamen, Knochen und Netze der Hände bleiben gleich. `world5.js` (Rückfallfassung ohne Bausatz) ist nicht angepasst.

## Geprüft

- Diffs auf einen frischen Stand von main angewendet: Ergebnis gleich mit unserer Arbeitskopie.
- Alle Abläufe im Spiel ohne Fehler und ohne fehlende Dateien, Tore und Portale auf PC und in der Brillenfassung.
- Zurücksetzen und zweites Auslösen in der Brillenfassung bei Haintor, Mineneingang, Herz, Sonnentor, Portal der Mine und Heimweg. Bei der Eissperre und dem Sonnenportal nicht eigens geprüft.
- Mit dem VR-Turbo nicht getestet. Der Schlund nimmt den Kameraort aus der Ansichtsmatrix, damit er dort je Auge stimmen sollte.
- Nicht auf einer echten Quest getestet.
