# Notiz · Glutthron (Stage 5)

## Entscheidungen
- Die Welt wird in einem eigenen Modul neu gebaut (`v2/js/glutthron.js`). `world5.js` bleibt als Rückfall unverändert: Fehlt das Kit, läuft alles beim Alten.
- `glutkrone.glb` bleibt liegen, weil Ebene 4 daraus lädt. In Ebene 5 zeigt nur noch der Rückfall GK-Teile.
- Spielwerte, Kollision und Layout (`layout5.js`) bleiben unverändert; neue Bausteine stehen auf den alten Plätzen und halten deren Maße ein.
- Azgoroth, Phönixdrache und ihre Effekte bleiben unverändert. Weil `hglut` auch seine Salve ist, bekommen Glutkobra und Sonnenauge eigene Geschosse.
- Eigene Stoffe: `GT_Lava` (Farbe = Leuchtbild), `GT_Obsidian` und `GT_Glanz` (Spiegelung der Lava im Spielshader). Dafür ersetzt `stage.py` die Funktion `ding.stoffe`; die Werkstatt selbst ist unberührt.
- Wasser macht die Hauptsitzung, Lava bleibt hier.

## Aufbau im Spiel
- `v2/js/glutthron.js`: Kit laden, Tausch von Truhe und Beute, Stoffe, Lava, Aufbau der Halle. Gleiche Schnittstelle wie `buildWorld5`.
- `v2/js/glutgegner.js`: Gegnermodelle, Bewegungen und Effekte. `level5.js` ruft beide auf, Werte und KI stehen weiter dort. Neu in `level5.js`: das Feld `proj` an Glutkobra und Sonnenauge (eigenes Geschoss) und das Ereignis `gtmal`, wenn Diener erscheinen.
- `fauna.js`: nur ein Eintrag in `HD`.
- `rune-player.js`: Die Prüfung der Effekt-ID ließ keinen Unterstrich zu, `gt_…` wurde abgewiesen. Jetzt `/^[a-z0-9_]+$/`.
- `rune-bridge.js`: `registerRuneProj` hat einen sechsten Wert `lache` (Vorgabe 0 = keine). Nur `gt_natter` nutzt ihn: Nach dem Einschlag liegt 2,6 s eine Giftlache am Boden. Sie ist Zierde und schadet nicht.
- Sonnenauge: Das Geschoss startet jetzt in Augenhöhe (`mund: 1.6`), vorher 0,95 m. Schaden, Tempo und Reichweite sind unverändert.
- Magmaschläger: Glutmal und Einschlag liegen um ihn selbst mit Radius 2,6 m, das ist genau die Trefferfläche von `sim.melee` (range + 0,5).
- Lichtkarten: Alle Fackeln, Becken, Fälle und Portale werden beim Aufbau in zwei Bilder gerechnet (Farbe und Höhe; Richtung zur Quelle). Jeder Baustein liest sie im Shader, es gibt nur drei echte Lichter.
- Lava: `GT_Lavafeld.jpg` enthält Abstand zur Schollenkante, weiches Rauschen und Strickhaut. Der See mischt zwei Strömungsphasen, damit das Bild nicht zerfließt.
- Hinter den Gangsäulen steht eine einfache Felswand, sonst sieht man durch Spalten ins Leere.
- Gangwände stehen auf der Außenlinie der Laufwege, die Kollision bleibt unverändert.

## Werkstatt
- `dreh` kehrt Profile mit negativem Rauminhalt um; Schalen mit Innenwand deshalb als einen geschlossenen Umriss zeichnen.
- Glutrisse als eigene Netze an der Hallenwand flimmern aus der Ferne, deshalb wieder entfernt.

## Offene Punkte (Stand 15:45)
- `makeLayout5()` hat einen festen Seed (9031): Die Ebene sieht in jedem Lauf gleich aus. Geprüft wird deshalb eine Karte statt drei Seeds.
- Im Spielbild geprüft (nur PC): Start, Gang, Vorsprung, Schmiede, Damm, Plattform, Thron, Becken, See. Danach geändert und noch NICHT wieder angesehen: Rückwand des Gangs, kühleres Umgebungslicht, ruhigeres Eisen, Risse in der Ferne, Hallenwand ohne Glutadern, alle Bausteine aus `m_natur.py` und `m_natur_schatz.py`.
- Noch gar nicht geprüft: Quest-Fassung, Gegner und Effekte im Kampf, Heimtor nach dem Sieg, Wechsel zwischen den Ebenen (Ebene 1 und 4 danach unverändert?), glTF-Prüfer.
- Ablauf dafür: `tools/buendel5.sh pc`, `quest`, `kampf`, `kampfq` (jeweils ein Browserstart über `schwer.sh bild`), vorher `tools/wesen5.sh` und `schwer.sh bau tools/kitneu.sh 5`.
