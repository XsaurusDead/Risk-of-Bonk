# Paket 70: Wiederbeleben im Koop ist zu sehen

![Je Zeile ein Ablauf von links nach rechts](Bilder.jpg)

## Das ist neu

Fiel im Koop jemand, stand man bisher drei Sekunden daneben und sah nur Textzeilen. Jetzt (`wiederkehr.js`):
- **Gefallen:** Unter dem Körper erscheint ein blauer Runenkreis mit Sechsstern und zwölf Zeichen. Er folgt dem Gelände. Über dem Körper schwebt die Seele als Flamme, Funken steigen auf. Streift der Gefallene umher, ist die Flamme bei ihm.
- **Beleben:** Lichtfäden ziehen vom Helfer zum Körper, der Kreis füllt sich wie ein Zeiger golden, die Seele sinkt in die Brust. Geht der Helfer weg, läuft der Kreis zurück.
- **Aufstehen:** Lichtsäule, Welle im Kreis und stiebende Funken, dort wo der Spieler steht.
- **Ist man selbst gefallen,** sieht man den Kreis am eigenen Körper und den Fortschritt. Flamme und Säule sind dann aus, sie stünden vor den eigenen Augen.

Alles ist reines Bild. Ob jemand aufsteht, entscheidet weiter der Host in `main.js`. Es gibt keine neuen Netznachrichten: Jeder rechnet den Fortschritt aus denselben Abständen wie der Host.

## Einbauen (gegen main `b88643e`, **nach Paket 69**)

1. `Einbau/code.diff` anwenden:
   - `main.js`: ein Block in `mpUpdate`, direkt nach `if (!online()) return;`.
   - `view.js`: Import und `this.wieder = new Wiederkehr(this)` im Konstruktor.
2. `Einbau/v2/js/wiederkehr.js` kopieren. Die Datei ist neu und muss in den Vorrat.
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Keine Modelle, keine Texturen.

## Technik

Vier Plätze mit je fünf kleinen Netzen, die mit der Ebene entstehen und mit vorgewärmt werden. Allein gespielt bleiben sie unsichtbar. Ein Gefallener kostet auf der Brille 1.000 bis 2.000 Dreiecke und bis zu fünf Zeichenaufrufe. Kein Shader benutzt `cameraPosition`.

## Geprüft

- Mit zwei erfundenen Mitspielern in einem Browser. Die Hostlogik in `main.js` lief dabei echt und hat den Gefallenen nach drei Sekunden aufgeweckt.
- Brille: Ebene 1 (man selbst gefallen), Ebene 2 (Helfer geht mittendrin weg) und Ebene 4 (Seele streift umher). PC: Ebene 2 und 3. Ohne Fehler, ohne fehlende Datei.
- Auf main `b88643e` mit Paket 69 angewendet: Ergebnis gleich der geprüften Fassung.
- Nicht geprüft: zwei echte Geräte über das Netz, die Sicht eines Mitspielers, der nicht Host ist, VR-Turbo, echte Quest.
