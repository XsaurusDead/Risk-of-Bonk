# Paket 61: neue Bewegungen für alle Gegner und Bosse der fünf Ebenen

![Angriffe: graue Reihe alt, blaue Reihe neu. Darunter Ebene 5 im Spiel](Bilder.jpg)

## Das ist neu

Alle 38 Figuren der fünf Ebenen (Gegner, Minibosse und Bosse, ohne den Drachen) haben neu gerechnete Clips, je PC und Brille.

- **Stehen:** 11 bis 14 Sekunden statt 2,4 bis 3,2, mit eigenen Gesten je Figur. Wölfe wittern, strecken und schütteln sich, der Ritter prüft seine Klinge, der Wichtel kichert und hüpft, die Mumie schwankt und zuckt, der Skorpion droht und sticht, der Skarabäus öffnet die Flügeldecken.
- **Angriffe:** tieferes Ausholen, der ganze Körper schlägt mit, danach federt er nach.
- **Treffer:** deutlich größerer Ausschlag.
- **Tod:** Körper und lose Teile federn beim Aufprall nach.
- **Gang:** mehr Bewegung im Rumpf, die Füße setzen dort auf, wo sie es vorher taten.
- **Lose Teile:** Umhänge, Bänder, Ketten, Zungen, Ohren und Schwänze schwingen in jedem Clip nach.

Unverändert: Clipnamen, Dauer aller Clips außer `Idle`, Trefferzeitpunkte, Knochennamen und ihre Reihenfolge, Netze, Texturen und Fernstufen.

## Einbauen

1. `Einbau/v2/assets/` über `v2/assets/` kopieren (76 Dateien, roh), danach wie üblich packen.
2. `Einbau/tools/figuren/` nach `tools/figuren/` kopieren (Autorenwerkzeug, das Spiel braucht es nicht).
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Am Code ändert sich nichts. Das Paket läuft mit und ohne Paket 60, zusammen sieht es am besten aus.

## Werkzeug

`node tools/figuren/erneuere.mjs <Figur> <ein.glb> <aus.glb> [<ein2> <aus2>]` rechnet eine Figur neu, die Gesten je Figur stehen in `rollen.mjs`. `pruefe.mjs <alt> <neu> …` vergleicht Knochen, Clipnamen, Dauer, Fußstellung, Ruckler und Schleifenschluss. **Immer von der alten Datei aus rechnen, nicht von einer schon erneuerten.**

## Geprüft

- `pruefe.mjs` über alle 38 Brillen-Fassungen: Knochen, Clipnamen und Dauer gleich, alle Schleifen schließen, Füße höchstens 3 % der Beinlänge neben der alten Stelle (beim Fallen bis 25 %). Die PC-Fassungen entstehen im selben Lauf aus denselben Clips.
- Filmstreifen angesehen: das Stehen bei allen 38, alle Clips im Einzelnen bei sieben Figuren.
- Im Spiel ohne Fehler: Brille Ebenen 1 bis 4, PC Ebene 5, je mit fünf bis sechs Gegnerarten vor dem Spieler, dazu Waldriese, Frostriese, Frostkoloss, Sandgolem und Skarabäuskönig. Frostriese und Koloss waren in den Bildern weitgehend vom Portal verdeckt.
- Die 38 Brillen-Dateien wachsen zusammen von 16 auf 19 MB.
- Nicht auf einer echten Quest getestet.
