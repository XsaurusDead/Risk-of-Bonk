# Paket 65: neue Bewegungen für Siegel, Sonnensteine, Schrein und alle Fallen

![Je Zeile ein Ablauf von links nach rechts: Frostsiegel, Sonnenstein, Waldschrein, Geysir, dünnes Eis, Eiszapfen, Wespennest, Fangeisen, Steinschlag, Tropfstein, Speerfalle](Bilder.jpg)

## Das ist neu

**Ziele** (`ziele.js`)

- **Frostsiegel (Ebene 2):** Beim Aufladen steigt ein Bann aus Runen am Siegel hoch, Risse laufen durch den Stein. Dann zieht es sich zusammen, birst mit einer Lichtsäule, und ein Komet fliegt zum Schlosstor. Dort leuchtet beim Eintreffen die passende Rune auf.
- **Sonnensteine (Ebene 4):** Drei Himmelsringe schwingen beim Aufladen hoch und kreisen, beim Erwachen richten sie sich aus, ein Strahlenkranz und eine Lichtsäule brechen hervor.
- **Waldschrein (Ebene 1):** Jede Laterne ruft einen Geist, der zum Schrein fliegt. Sind alle vier da, schließt sich der Bannkreis und die Truhe wird entsiegelt.

**Fallen** (`fallen.js`)

- **Geysire (Ebene 2):** Brodeln als Vorwarnung, dann eine Wassersäule mit Tropfen, Dunst und Welle.
- **Dünnes Eis (Ebene 2):** Bricht in seine Schollen, sie kippen, tauchen unter, einige treiben wieder auf.
- **Eiszapfen (Ebene 2) und Tropfsteine (Ebene 3):** Rieseln, fallen und zerspringen am Boden in Stücke. Der Tropfstein bleibt als Schutt liegen.
- **Wespennest (Ebene 1):** Fällt, platzt auf, der Schwarm steigt heraus.
- **Fangeisen (Ebene 1):** Bügel schnappen mit Funken zu und federn nach, die Kette ruckt.
- **Steinschlag (Ebene 3):** Brocken drehen sich im Fall und zerbrechen beim Aufschlag, mit Staubwolke. Vorher verschwand der ganze Fels nach kurzer Zeit.
- **Speerfallen (Ebene 4):** Die Spitzen lauern in den Löchern. Wer darauf tritt, löst den Stoß aus, jeder Speer ein wenig versetzt, mit Nachzittern. Danach rasten sie ruckweise zurück. Vorher glitten sie nur gleichmäßig auf und ab.

Neue Klänge für alle Abläufe stehen in `audio.js`.

## Einbauen (gegen main `f432116`)

1. `Einbau/code.diff` anwenden: `audio, tore, world1, world2, world3, world4`.
2. `Einbau/v2/js/` kopieren: `ziele.js` und `fallen.js` sind neu und müssen in den Vorrat.
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Keine Modelle geändert. Ereignisse, Zeitpunkte, Schaden und Kollisionen der Sim sind unverändert, alles ist nur Bild und Klang.

**Speerfallen:** Die Sim verletzt weiterhin ständig, solange man auf der Platte steht (`level4.js`). Das Bild stößt beim Betreten sofort zu und wiederholt den Stoß, solange jemand darauf steht. Ausgelöst wird es vom eigenen Kopf. Tritt ein Mitspieler darauf, sieht man nur den zufälligen Stoß alle paar Sekunden. Wer das ändern möchte, braucht ein Ereignis aus der Sim.

## Geprüft

- Diff auf einen frischen Stand von main angewendet: Ergebnis gleich mit unserer Arbeitskopie.
- Alle Abläufe im Spiel ohne Fehler und ohne fehlende Dateien, jeweils auf PC und in der Brillenfassung.
- Zurücksetzen und zweites Auslösen bei Siegel, Sonnenstein, Schrein, Geysir, dünnem Eis, Eiszapfen, Nest und Fangeisen. Beim Steinschlag ist nur das Zurücksetzen geprüft, bei Tropfstein und Speeren beides nicht eigens.
- Nicht mit dem VR-Turbo und nicht auf einer echten Quest getestet.
