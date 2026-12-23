# Weltenkarte und Runenkodex

Die Holo-Karte zeigt jetzt die Ebene selbst als lebende Miniatur, und in der linken Hand liegt ein echtes Zauberbuch mit drei Kapiteln. Zum Paket gehören @ANZAHL@ Modelle mit zusammen @MIO@ Mio. Dreiecken in voller Fassung, @ANIMIERT@ davon bewegt.

![Katalog](Katalog.jpg)

Filme aus dem laufenden Spiel: `Bilder/film_karte.mp4` und `Bilder/film_buch.mp4`.

## Vorher und nachher

@BILDER@

## Die Karte

- **Aus der echten Ebene gebaut:** Jeder Baum, jedes Haus, jeder Stollen und jede Pyramide steht dort, wo sie auch in der Welt steht, mit denselben Formen im Kleinen.
- **Lebt:** Bäume wiegen sich, Wolken und Vögel ziehen, Wasser glitzert, Lava fließt, Fenster leuchten. Wetter und Tageszeit der Ebene gelten auch auf der Karte, bis hin zu Polarlicht und Sandsturm.
- **Baut sich auf:** Beim Öffnen wächst das Land Feld für Feld, dann springen Häuser und Bäume heraus.
- **Goldring als Instrument:** Himmelsrichtungen, eine Nebeluhr aus Edelsteinen, dazu ein Schild mit Zeit und Entfernung zum Ziel. Truhen, Mitspieler, Ziel und Boss haben eigene kleine Modelle.
- **Zeigen:** Zeigst du mit dem Zauberstab auf einen Ort, nennt das Schild Namen und Entfernung.

## Das Buch

- **Lederband** mit Goldecken, Rubinen, drehendem Sternenkranz, zwei Schließen und Lesebändchen. Beim Aufschlagen springen die Schließen auf, dann fallen die Blätter nacheinander um.
- **Kapitel 1, Zauber und Zustand:** Sechs Fassungen mit schwebenden Runen. Ein Lichtpunkt läuft jede Rune in Zeichenrichtung ab, der Ring darum zeigt die Abklingzeit. Rechts drei Glasröhren für Leben, Ausdauer und Mana, dazu Tränke und Münzen.
- **Kapitel 2, Abenteuer:** Die Landschaft der Ebene klappt auf gefaltetem Papier aus den Seiten. Daneben Ziel, Zeit, Nebel und die nächsten Orte. Im Schloss stehen hier dein Fortschritt und die Ebenen.
- **Kapitel 3, Zauberkunde:** Wirkung, Kosten, Ladezeit und Seltenheit der sechs Zauber.
- **Blättern:** Mit der Zauberstabspitze ein Lesezeichen am rechten Rand antippen. Es gibt Ton und Vibration.
- **Mitspieler** sehen das neue Buch in deiner Hand mit deinem Kapitel 1.

## Inhalt

- `v2/js/holomap.js` (neu geschrieben) und `v2/js/karteninhalt.js` (neu): die Karte. Die alte liegt als `v2/js/holomap_alt.js` für den Rückfall bei.
- `v2/js/kodex.js` (neu): das Buch. `v2/js/herzblatt.js` behält seine Schnittstelle und wählt zwischen neu und alt.
- `v2/js/sternenwerk.js`, `main.js`, `assets.js`, `audio.js`, `world1.js`, `world2.js`, `world4.js`, `vorrat.js`: Anschluss daran.
- `v2/assets/sternenwerk.glb` und `sternenwerk_mobil.glb`: der Bausatz, jetzt mit 21 Stücken. **Ersetzt die Fassung aus dem Paket Sternenwerk.**
- `v2/assets/karte_1.glb` bis `karte_5.glb`, je auch `_mobil`: Miniaturen der Bausteine je Ebene.
- `v2/assets/buchseite.webp`: Pergament mit Blattgold.
- `Modelle/`: alles einzeln zum Ansehen. Das Buch hat zusätzlich den Clip „Aufschlagen“.
- `Quelle/`: baut Karte und Verzeichnis. Die Formen von Buch und Kartenring stehen in `../11-sternenwerk/Quelle/buch.py` und `karte.py`.

## Einbauen

Der Patch setzt auf dem Paket Sternenwerk auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse, Endboss, Sternenwerk).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ist schon neu erzeugt. Nur wenn du seitdem andere Modelle ergänzt hast, `node tools/vorladen.cjs` noch einmal laufen lassen.

- **`sternenwerk*.glb` und `karte_*.glb` nicht mit Meshopt oder gltf-transform bearbeiten.** Shader und Karte lesen feste Stellen darin.
- **Fehlt eine Kartendatei,** erscheint die alte Karte. Fehlt der Bausatz, erscheint das alte Buch. Beides ist geprüft.
- **Neue Bausteine in einer Ebene** erscheinen auf der Karte, sobald `Quelle/karten.py` neu gelaufen ist. Bis dahin fehlen sie dort einfach.

## Gemessen

Dreiecke und Zeichenaufrufe beim selben Blick, vorher und nachher auf dem PC, daneben die Quest-Fassung.

@SICHT@

- Die Karte allein braucht auf dem PC 227.000 bis 511.000 Dreiecke bei höchstens 20 Aufrufen, auf der Quest 65.000 bis 93.000 bei höchstens 16.
- Das Buch allein: PC 125.000 Dreiecke bei 11 Aufrufen, Quest 24.000 bei 11. Mit aufgeklappter Landschaft höchstens 516.000 auf dem PC, auf der Quest höchstens 93.000.
- Ist auf der Quest die Karte offen, bleibt die Landschaft im Buch zu, damit nicht beide gleichzeitig gezeichnet werden.

## Geprüft

- Karte in allen fünf Ebenen, auf PC und mit der Quest-Fassung, dazu Nacht, Gewitter, Polarnacht, Schneesturm, Nebelgrube, Glutschacht, Sandsturm und Sternenhöhle.
- Buch in der Haltung wie im Headset: aufschlagen, alle Lesezeichen antippen, zuschlagen, das Buch eines Mitspielers.
- Viermal hintereinander geöffnet und durch die Kapitel geblättert, Karte ebenso: keine Fehler, der Speicher bleibt gleich.
- Beide Rückfälle mit fehlenden Dateien.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

@LISTE@
