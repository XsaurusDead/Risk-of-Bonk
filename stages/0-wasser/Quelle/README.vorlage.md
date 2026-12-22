# Wasser · Seen, Teich, Oase, Pfützen und Moor

Neues Wasser für Runenwächter 2 (`v2/`), Ebene 1 bis 4, dazu @ANZAHL@ Modelle rund ums Ufer: Seerosen, Lotus, Kois und andere Fische, Enten, Libellen, Steine, Steg und Boot. Zusammen @MIO@ Mio. Dreiecke.

![Vorher und nachher](Bilder/vorher_nachher.jpg)

![Katalog](Katalog.jpg)

@BILDER@

## Was das Wasser kann

- **Wellen:** 32 berechnete Bilder einer Wellenbewegung, die ohne Sprung von vorn beginnt, in zwei Größen übereinander (PC: dazu eine feine Kräuselung und sanft gehobene Oberfläche).
- **Tiefe:** Jede Ecke der Fläche kennt den Abstand zum Grund. Am Ufer ist das Wasser klar, in der Mitte satt. Der Kiesgrund bricht sich in den Wellen, und Lichtnetze tanzen darüber.
- **Spiegelung:** Die Umgebung wird einmal rundum aufgenommen (eine Seite je Bild, in der Mine wandert die Aufnahme am PC mit). Dazu spiegeln sich Sonne oder Mond und die acht nächsten Lichter.
- **Ufer:** Schaum schwappt an der Kante, der Boden daneben ist nass.
- **Ringe:** Regen, springende Fische, Enten und watende Spieler ziehen Kreise.
- **Leben:** Kois und Fischschwärme weichen dem Spieler aus, eine Ente führt ihre Küken, Libellen schießen von Blatt zu Blatt.

## Wo es liegt

| Ebene | Stelle |
|---|---|
| 1 Grasland | Teich mit Steg und Boot, Moorlöcher mit platzenden Blasen |
| 2 Frostschloss | aufgebrochene Stellen im Eissee, darin treiben Schollen |
| 3 Kohlemine | Pfützen mit Tropfringen |
| 4 Wüste | Oasensee mit Lotus und Goldkois |

## Inhalt

- `v2/js/wasser.js`: das ganze Wasser samt Tieren. `Einbau/einbau.diff` zeigt alle Änderungen an den Welten.
- `v2/assets/wasser/`: `wellen.jpg` (Neigung und Lichtnetz) und `grund.jpg` (Kiesgrund). `v2/assets/wasser.glb` und `wasser_mobil.glb` enthalten die Modelle.
- `Modelle/`: einzelne GLB-Dateien in voller Auflösung mit Bewegungen.
- `Quelle/wellen.py`: rechnet die Texturen. Die übrigen Dateien bauen die Modelle, der Baukasten liegt in `../werkstatt/`.

## Einbauen

Stand des Spiels: Commit `3e20c82` auf `main` **mit eingebautem Paket Morgenhain** (`../1-morgenhain/`).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen.

- **Gelände:** Der Teich in Ebene 1 bekommt ebene Ufer und Buchten, die Oase in Ebene 4 eine Mulde von bis zu 0,8 m. Das ändert `layout1.js` und `layout4.js`; alle Spieler einer Runde brauchen deshalb dieselbe Fassung.
- **Fehlt eine Datei,** zeichnet das Spiel das bisherige Wasser.
- **Überflüssig wird** `sonnenfeuer/SZ_Oasensee.glb`, solange `wasser/wellen.jpg` geladen ist.

## Leistung

@SICHT@

Auf einer echten Quest ist das Wasser noch nicht getestet.

## Alle Modelle

@LISTE@
