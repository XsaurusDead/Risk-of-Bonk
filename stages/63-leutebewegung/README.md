# Paket 63: neue Bewegungen für Magier, Händler und Prunk-Skins

![Oben Aldren alt und neu, dann Kael und Orin, darunter drei Prunk-Skins, ganz unten Mirko, Olwin, Puppe und Fadelia im Spiel](Bilder.jpg)

## Das ist neu

Alle 10 Magier, Mirko (`Haendler`) und die 50 Prunk-Skins haben neu gerechnete Clips, je PC und Brille (122 Dateien).

- **Stehen:** 16,8 Sekunden statt 5,6, für jeden Magier andere Gesten:
  - Aldren streicht sich den Bart, besieht die Stabspitze, tippt an den Hut und stützt sich auf den Stab.
  - Brann stößt den Hammer auf, streckt sich und wirft die Flasche hoch.
  - Corvin zeichnet eine Rune in die Luft und klopft sich Staub von der Schulter.
  - Kael wirft das Feuer hoch, grübelt und hat einen Einfall.
  - Naia und Sylva lassen die Kugel um den Kopf kreisen, streichen das Haar zurück und schwingen das Gewand.
  - Niva pustet das Eis fort, bis es zurückkehrt, und tanzt ein paar Schritte.
  - Orin versinkt mit geschlossenen Augen, während die Kugel ihn umrundet, lauscht und verbeugt sich.
  - Tiko wirft und fängt, tanzt, zuckt mit den Ohren, gähnt und kichert.
  - Vesper zeichnet, gähnt und tippt an den Hut.
  - Mirko streicht den Bart, grüßt, sieht sich um und lacht.
- **Hände greifen wirklich hin.** Bart, Hut, Ohr und Schulter werden an der Oberfläche der jeweiligen Figur gemessen, also passt es auch bei Taucherhelm, Krone und Kapuze. Die Lichtkugel wird klein, wenn die linke Hand ans Gesicht geht.
- **Gesicht:** Brauen, Lächeln, Lider, Blick und Kiefer spielen mit.
- **Reden:** 6,4 Sekunden statt 4,0 (Mirko 4,4), der Mund bewegt sich in Silben, die Hand betont, weist und mahnt.
- **Winken, Jubel, Nicken, Laufen, Angriff, Fallen, Auftritt, Pose:** Haar, Bart, Hut, Umhang, Schärpe, Schweife, Quasten und Glocken schwingen nach.
- **Prunk-Skins** erben die Gesten ihres Magiers. Skins mit Flügeln breiten sie aus. Schwebende Skins bekommen statt der Gesten, die Boden brauchen, andere.

Unverändert: Clipnamen, Knochennamen und ihre Reihenfolge, Netze, Texturen, Fernlisten, Dauer aller Clips außer `Idle` und `Reden`, Zeitpunkt des Angriffs.

## Einbauen

1. `Einbau/v2/assets/` über `v2/assets/` kopieren (122 Dateien, roh), danach wie üblich packen.
2. `Einbau/tools/figuren/` nach `tools/figuren/` kopieren. Neuester Stand, ersetzt die Fassungen aus Paket 61 und 62 (Autorenwerkzeug, das Spiel braucht es nicht).
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Am Code ändert sich nichts. Das Paket hängt von keinem anderen ab. Größe je Prunk-Skin auf der Brille, gepackt: im Schnitt 0,70 MB statt 0,54 MB.

## Werkzeug

`leute.mjs` legt fest, wer welche Gesten macht, `leutegesten.mjs` enthält die Bewegungen. Aufruf: `node tools/figuren/erneuere.mjs <Name> <ein.glb> <aus.glb>`, immer von der alten Datei aus.

## Geprüft

- `pruefe.mjs` über alle 122 Dateien: Knochen und Clipnamen gleich, Schleifen schließen, keine kaputten Zahlen. Dazu alle 333 Fernlisten, Texturen und Materialien verglichen: gleich.
- Filmstreifen des Stehens angesehen: alle 10 Magier, Mirko und 13 der 50 Prunk-Skins. Die übrigen Clips stichprobenweise (Aldren, Brann, Sylva, Tiko und vier Prunk-Skins).
- Im Spiel ohne Fehler: Brille mit Mirko, Olwin, Fadelia und Puppe, PC mit zwei Prunk-Skins auf dem Podest.
- Bei der Verbeugung kann an der Hüfte für Sekundenbruchteile ein kleiner dunkler Fleck durchs Gewand scheinen (Orin).
- Nicht auf einer echten Quest getestet.
