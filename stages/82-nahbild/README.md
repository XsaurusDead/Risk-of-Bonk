# Paket 82: Nahbild für Wände, Steine und Holz

Aus einem Meter Abstand waren Hauswände und Mauern verwaschen, auch mit den feinen Bildern aus Paket 79 und sogar am PC. Jetzt blendet sich nah ein kleines Kachelbild mit Poren und Körnung darüber.

![Links bisher, rechts neu](Bilder.jpg)

## Einbauen

Passt auf main `f2ef9f5`, mit oder ohne 79, 80 und 81 (ohne 80 mit drei Zeilen Versatz in `hd.js`).

1. `Einbau/v2/js/nahbild.js` kopieren (**neue Datei**, in Vorrat und Fassung aufnehmen).
2. `Einbau/v2/assets/nahkorn.webp` kopieren (**neue Datei**, 88 KB, in den Vorrat aufnehmen).
3. `Einbau/code.diff` anwenden (`bauten.js`, `hd.js`, `schlossraum.js`, `sternenwerk.js`, `duenenglanz.js`, `wuestenwerk.js`).

`cells.js`, `assets.js` und `main.js` bleiben unberührt.

## Wo es wirkt

- **Bauten der Ebenen 2 bis 5** (`bauten.js`), Brille **und PC:** Mauern, Putz, Balken.

Nur auf der Brille:
- **Dorf und Bausätze aller Ebenen:** Steine, Felsen, Holz, Geräte.
- **Schloss:** Wände, Möbel und Böden, gut halb so stark.
- **Zauberbuch:** Das Leder hat jetzt eine Narbung.

Ausgenommen sind Laub, Gras, Eis, Glas, Wasser, leuchtende Stoffe und bewegte Teile. Kräftige Farben und sehr helle Flächen (Gold, Tuch, Schnee) bekommen weniger.

## Wie es arbeitet

Das Bild wird nach der Lage in der Welt aufgelegt und passt deshalb an allen Kanten zusammen, unabhängig von der Bildtafel des Modells. Rot und Grün kippen die Lichtrichtung, Blau ändert die Helligkeit. Bis 1,4 m wirkt es voll, bei 4,5 m ist es weg.

**Rückfall:** Fehlt `nahkorn.webp`, bleibt alles wie bisher.

## Kosten

- Bildspeicher: ein Bild mit 512 × 512 Punkten für das ganze Spiel, 1,3 MiB.
- Dreiecke und Zeichenaufrufe bleiben gleich.
- Im Shader: weiter weg als 4,5 m nur ein Vergleich, darunter ein Bildzugriff und rund 25 Rechenschritte.
- Falls es auf der Quest eng wird: In `nahbild.js` genügt `export const ladeNahbild = async () => {};` (statt der jetzigen Zeile), dann bleibt alles aus.

## Geprüft

Alle Läufe ohne Fehlermeldung und ohne fehlende Dateien, Bilder angesehen:

- **Brille, Endfassung:** Ebene 3 und Schloss.
- **Brille, Zwischenstand mit demselben Shader:** Ebenen 1, 2, 4 und 5.
- **VR-Turbo:** Ebene 4, ebenfalls Zwischenstand.
- **PC, Endfassung:** Ebenen 3 und 5. Zwischenstand (Bauten noch ohne Nahbild): Ebene 2 und Schloss.
- **Rückfall ohne `nahkorn.webp`:** Ebene 3 lädt und sieht aus wie bisher.

**Nicht geprüft:** Chipzeit auf einer echten Quest und der Betrieb in einer VR-Sitzung.
