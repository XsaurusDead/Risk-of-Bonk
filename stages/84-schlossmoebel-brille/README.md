# Paket 84: feinere Schlossmöbel für die Brille

43 Möbel und Geräte im Schloss bekommen auf der Brille deutlich mehr Form: Sessel, Stühle, Bänke, Kamin, Weltkugelsockel, Lichterkranz, Kandelaber, Lesetisch, Regale, Nachttisch und mehr. Nah sind sie fast so fein wie am PC. Damit das nichts kostet, zeigen auch Leitern, Trophäen und bewegte Möbel jetzt in der Ferne ihre einfache Fassung.

![Links bisher, rechts neu (Brille)](Bilder.jpg)

## Einbauen

Passt auf main `f922cc8` (deinen Stand mit Paket 82). **Beide Schritte zusammen**, nur mit den Daten steigt der schwerste Blick um etwa 70.000 Dreiecke.

1. `Einbau/v2/assets/`: `mondschloss_mobil.glb`, `mondschloss_mobil_fern.bin` und `mondschloss_mobil_rueck.bin`. Sie **ersetzen** die vorhandenen und gehören zusammen (gleiche Reihenfolge der Dreiecke). Keine neuen Dateien.
2. `Einbau/code.diff` anwenden (nur `v2/js/mondschloss.js` und `v2/js/trophaeen.js`).

Die Dateien sind roh und zusammen 7,0 MB groß, nach dem Packen etwa 2 MB mehr als bisher.

## Was der Code ändert

- **`mondschloss.js`:** Einzeln gesetzte und bewegte Teile (Leitern, Lichterkranz, Türflügel) hatten bisher keine Fernstufe. Jetzt wählen sie beim Zeichnen je nach Abstand den passenden Teil derselben Liste. Es kommt kein Zeichenaufruf und kein zusätzliches Netz dazu.
- **`trophaeen.js`:** Die Instanzen der Ruhmeshalle teilen sich je Bild in nah und fern. Sockel und Ehrenpokal bleiben immer fein, weil sonst die kleinen Messingschilder verschwinden.

## Kosten auf der Brille

Dreiecke im selben Blick, bisher gegen neu:

| | Mittel bisher | Mittel neu | schwerster bisher | schwerster neu |
|---|---|---|---|---|
| Halle (72 Blicke) | 263.400 | 265.900 | 474.800 | 484.200 |
| Räume (240 Blicke) | 230.000 | 229.100 | 640.600 (Ruhmeshalle) | 627.700 (Besenkammer) |

Ruhmeshalle 640.600 → 598.000, Besenkammer 621.300 → 627.700, Stabmacherei 596.100 → 599.200. Die schwersten Raumblicke gehen von der Tür in die Halle und lagen schon vorher über dem Richtwert von 450.000.

## Bewusst unverändert

- Die **Werkbank** behält ihr altes Modell: Beim Verfeinern zerfielen die Goldschnörkel.
- Beim **Nachttisch** ist die Lücke zwischen den Schubladen auf der Brille jetzt geschlossen. Am PC ist sie noch da.

## Geprüft

- Halle, alle Räume, PC-Seite und VR-Turbo ohne Fehlermeldung und ohne fehlende Dateien.
- Alt und neu nebeneinander angesehen: Halle, Ruhmeshalle, Weltkugel, Kamin, Lichterkranz.
- **Nicht geprüft:** eine echte Quest.

`Quelle/` enthält die Werkzeuge, mit denen das Netz gerechnet wurde.
