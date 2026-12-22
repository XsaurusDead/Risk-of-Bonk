# Notizen Reifkrone (Stage 2, Das Frostschloss)

Laufend geführt; oben der Stand, darunter Entscheidungen und offene Punkte.

## Stand

- Alle Bausteine, acht Kreaturen und 17 Angriffseffekte sind gebaut, die Ebene ist in der Spielkopie umgestellt.
- Ablauf nach einer Änderung: Modelle bauen (`werkstatt/bauen.py`), Kit packen, `v2/js` prüfen, dann `werkstatt/doku.py` und `werkstatt/einbau.sh`.
- Der Einbau besteht aus `v2/js/reifkrone.js` (neu) und kleinen Änderungen in `assets.js`, `view.js`, `raureif.js`, `level2.js`, `world2.js`.

## Wasser: macht die Hauptsitzung

Die Hauptsitzung baut offenes Wasser zentral für alle Ebenen (`v2/js/wasser.js`). Shader, Wellen und Farbe der Wasserflächen bleiben in diesem Paket deshalb unberührt. Hier entstehen nur Ufer, Eisränder, Schollen, Becken und Pflanzen darum sowie das feste, begehbare Eis.

Stellen im Spiel (Zeilen aus `rw_2/v2/js/`, Stand vor dem Einbau der Reifkrone):

| Stelle | Datei, Zeile | Maße | Höhe | Art |
| --- | --- | --- | --- | --- |
| Offene Löcher im See (Dünneis gebrochen) | `world2.js` 113 bis 136 (`iceMat`, `lakeMesh`) | Kreisfläche `lake.r + 1,2` m (r 11 bis 15), sichtbar nur an bis zu fünf Löchern `L.thin` mit r 1,2 bis 1,9 m | `lake.y + 0,06`, `lake.y` = −0,75 | **offenes Wasser**, sobald `thin[i].w` = 1 (Ereignis `eisbruch`, Zeile 298; Rückstellung Zeile 287) |
| Heiße Quellen | Modell `RF_Quelle`, gestellt in `layout2.js` 179 | drei Becken, Maßstab `rr / 1,9` mit rr 2,3 und 2 × 1,7 m | Boden − 0,12 + Wasserspiegel im Modell | **offenes Wasser**, bisher als Teil des Modells |
| Schlossbrunnen | Modell `RF_Brunnen`, gestellt in `layout2.js` 260 | zwei Stück, Außenmaß r 2,0 m | auf dem Plateau `C.h` | Becken im Modell, ganz gefroren; kein Wasser nötig |
| Eisgeysire | Modell `RF_Geysir`, `world2.js` 191 bis 192 | Krater r 1,6 m, Fontäne bis 5,6 m | Boden − 0,05 | Fontäne aus Eisnebel, kein See |
| Seefläche | `world2.js` 137 bis 138 (`NZ_See`) | Grundradius 10,2 m, Maßstab `(lake.r + 0,6) / 10,2` | `lake.y + 0,02` | **festes, begehbares Eis**. Die Hauptsitzung legt darüber einen eigenen Eis-Shader (`lake.y + 0,075`); die Platte der Reifkrone bleibt innen unter `lake.y + 0,06` |

Ohne `NZ_See` zeichnet `iceMat` den ganzen See (`only` = 0); das ist der Rückfall und bleibt so.

## Entscheidungen

- Identität des alten Schlosses bleibt: blauweißer Stein, nachtblaue Ziegeldächer, Goldbänder, Rauten und Schneeflocken in Cyan, rote Banner, warme Fenster. Neu ist die echte Form: einzelne behauene Eissteine, Fugen, Beschläge, Schneehauben und Zapfen als Geometrie statt Frost-Shader.
- Klares Eis bekommt einen eigenen Stoff `RK_Eis`; Randlicht und inneres Leuchten gibt ihm das Spiel.
- Der Streifen `schnee` übernimmt die Rolle von `moos`, damit `gestein.klotz` Schneepolster auflegt.
- Beute und Truhe werden als eigene Winterfassungen gebaut, statt für wenige Teile das ganze Kit von Stage 1 zu laden.

- Die Schlossfenster leuchten von selbst warm (`RK_Fenster`). Nur bei der Finsternis färbt das Spiel sie violett.
- Schlossteile liegen in den normalen Zellen, damit auch sie Fernstufen bekommen. Bäume laufen über `Scatter` (22 und 58 m am PC, 10 und 34 m auf der Quest) und danach als fernes Sammelnetz. Alle Grenzen stehen in `GRENZEN2` in `reifkrone.js`.
- Eisblöcke und Felsen behalten ihre Schneekappe in jeder Stufe: Wo für ein Polster zu wenig Dreiecke da sind, werden die nach oben zeigenden Bruchflächen selbst zu Schnee.
- Steine und Eisblöcke als Beiwerk laufen eine Stufe gröber (`g=` in `m_eis.py`), sonst kostete ein Stein in voller Fassung rund 25.000 Dreiecke.
- Eissperre, Minentor und Grubenlampe liegen als eigene Dateien in `v2/assets/reifkrone/`, weil sie eigene Clips haben.
- Der Wasserspiegel in `Quelle` ist eine einfache Scheibe als eigener Teil und nur Platzhalter für das gemeinsame Wasser.
- Der Inhalt der Tränke trägt seinen Farbton im Material, damit der Manatrank ihn weiter umfärben kann.
- Mehrteilige Modelle, die einzeln in der Welt stehen (Siegel, Runenkreis, Schlüssel, Herzkristall, Portal, Dünneis, Eiszapfen), fasst `vereine` in `reifkrone.js` je Stoff zusammen. Das spart am Siegel rund 85 Zeichenaufrufe. Die Bewegung bleibt, weil sie in den Ecken steckt.
- Der Glitzer im Schnee war im alten Spiel ein kleines Quadrat, jetzt ist er ein sechsstrahliger Stern (`schneeboden`).
- Neue Angaben je Gegner in `view.js`, alle freiwillig und ohne Wirkung auf andere Ebenen: `liegen` (Körper bleibt, bis der Todesclip zu Ende ist), `ausklang` (Angriff schwingt nach dem Treffer zu Ende), `walkSpeed`, und `fall` gilt nun auch für normale Gegner. Der Schneegeist stirbt sonst in der Luft.
- Goldrahmen um Platten aus vier Leisten bauen, nicht als ganzes Rechteck: Die Verdeckungsprüfung hält das große Rechteck für verdeckt und entfernt auch den sichtbaren Rand (Frostaltar).
- `natur.stamm` lieferte in der Fernstufe der Quest nur drei Seiten und damit Löcher. Das ist in der Werkstatt behoben, die Bäume sind neu gebaut.

## Offene Punkte

- Auf einer echten Quest ist noch nichts gemessen.
