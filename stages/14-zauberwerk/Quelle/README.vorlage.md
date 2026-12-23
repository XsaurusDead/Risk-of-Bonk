# Zauberwerk: alle 50 Zauber neu

Jeder der 50 Zauber hat neue Modelle, neue Effekte und eine eigene Bewegung vom Stab bis zum Einschlag. Werte, Reichweiten und Abklingzeiten sind unverändert. Zum Paket gehören 64 Modelle, davon @ANZAHL@ auch als Einzeldatei mit zusammen @MIO@ Mio. Dreiecken in voller Fassung.

![Alle 50 Zauber](Bilder/zauber.jpg)

Filme aus dem laufenden Spiel liegen in `Bilder/`: `film_feuer.mp4`, `film_eis.mp4`, `film_sturm.mp4`, `film_natur.mp4`, `film_kreis.mp4`.

## Vorher und nachher

@BILDER@

## Die Zauber

| Schule | Zauber | So sieht er aus |
| --- | --- | --- |
| Feuer | Glutpfeil | Obsidianpfeil mit Flammenschweif, zerspringt in Glut |
| Feuer | Flammenwoge | Feuerfächer, der den Boden aufreißt |
| Feuer | Feuerball | Glühender Kern mit wandernden Schollen, Explosion mit Brandring |
| Feuer | Meteor | Siegel am Boden, dann stürzt ein Lavabrocken herab und hinterlässt Trümmer und Flammen |
| Feuer | Flammenwand | Feuerdornen brechen auf, darüber lodert eine Wand aus Flammen |
| Feuer | Glutregen | Fünf Brocken im Bogen, jeder mit eigenem Brandfleck |
| Feuer | Phönixfunke | Ein Phönix fliegt zum Ziel und steigt dort aus der Asche auf |
| Feuer | Drachenatem | Der Kopf eines Feuerdrachen speit den Strahl |
| Feuer | Hammerwurf | Runenhammer, der sich überschlägt |
| Feuer | Runenturm | Turm wächst aus dem Boden, das Feuerauge verfolgt Gegner |
| Feuer | Sonnenstrahl | Goldener Strahl mit Sonnenscheibe am Ziel |
| Feuer | Lichtblitz | Sonnensiegel, Lichtsäulen und eine Scheibe über dir |
| Eis | Eissplitter | Drei drehende Kristalle, die zerspringen |
| Eis | Frostschild | Sechseckige Eisplatten kreisen um dich |
| Eis | Wasserstrahl | Eine Wasserschlange schwimmt voraus |
| Eis | Flutring | Hohe Welle, aus der Delfine springen |
| Eis | Eislanze | Lanze mit Eisschrauben und Kältespur |
| Eis | Frostnova | Eiswoge, danach stehen Eisstacheln im Kreis |
| Eis | Blizzard | Wirbelsturm mit Schneestern und fallenden Eiszapfen |
| Eis | Eiswall | Eissäulen wachsen der Reihe nach hoch und zerspringen am Ende |
| Eis | Gletscherspeer | Schwerer Speer, lässt am Ziel einen Eiskranz stehen |
| Sturm | Funkenschlag | Verästelter Blitz, Ringe um jeden Getroffenen |
| Sturm | Windstoß | Windsicheln, Wirbel und fliegende Blätter |
| Sturm | Kettenblitz | Blitzbündel von Gegner zu Gegner |
| Sturm | Donnerschlag | Donnerkeil fährt mit einer Blitzsäule in den Boden |
| Sturm | Kugelblitz | Drei gegenläufige Reife um einen Kern, der Blitze schickt |
| Sturm | Windklinge | Gefiederte Sichel mit Windbahnen |
| Sturm | Sturmfront | Sturmadler vor drei Windhosen |
| Natur | Dornenwurf | Verholzter Dorn mit Blattspirale |
| Natur | Heilende Blüte | Eine große Lotusblüte öffnet sich, Blumen sprießen |
| Natur | Heilquell | Moosige Schale mit springendem Wasser |
| Natur | Steinhaut | Runenplatten kreisen um dich |
| Natur | Dornenranken | Ranken schießen hoch und packen zu |
| Natur | Giftwolke | Pilze, Blasen und ein aufsteigender Totenkopf |
| Natur | Schwarmruf | Glühkäfer mit schlagenden Flügeln |
| Schatten | Schattenklinge | Weiter Sichelhieb |
| Schatten | Nachtschleier | Schattenkugel mit Federn |
| Schatten | Mondsichel | Silberne Sichel, die durchs Ziel schneidet |
| Schatten | Mondfluch | Mondlicht, danach hängt ein Mond über dem Ziel |
| Schatten | Schattenpfeil | Ein Rabe aus Schatten |
| Schatten | Seelenernte | Eine Sense fegt im Kreis, Seelen steigen auf |
| Schatten | Schattenschritt | Schattentor am Start und am Ziel |
| Schatten | Fluch der Schwäche | Ein Auge öffnet sich über dem Ziel |
| Arkan | Sternschnuppe | Stern mit Ring und Funkenschweif |
| Arkan | Sternenregen | Sterne stürzen in Lichtsäulen herab |
| Arkan | Arkane Salve | Fünf Kristallpfeile |
| Arkan | Arkaner Strahl | Verdrillter Strahl aus einem Runensiegel |
| Arkan | Zeitblase | Du stehst in einem Uhrwerk mit Ziffernblatt, Zeigern und Zahnrädern |
| Arkan | Runenfalle | Siegelstein mit drehendem Runenring |
| Arkan | Arkanes Geschütz | Goldener Fuß, darüber schweben Kristall und Ringe |

Legendäre Zauber sind größer und wirken stärker. In der Ich-Sicht sind Schilde, Schleier und Drachenatem durchlässiger, damit du Gegner noch siehst.

## Inhalt

- `v2/js/zauberwerk.js` (neu): das Effektmodul. Es sammelt alle Teile eines Bilds und zeichnet sie gemeinsam, deshalb braucht auch ein voller Kampf nur wenige Aufrufe mehr.
- `v2/js/zauberkunst.js` (neu): die 50 Zauber.
- `v2/js/rune-player.js`, `rune-bridge.js`, `view.js`, `bosswerk.js`, `main.js`, `vorrat.js`: Anschluss daran.
- `v2/assets/zauberwerk*`: Modelle für PC und Quest (`_mobil`) und zwei Bildtafeln.
- `Modelle/`: Einzelmodelle in voller Fassung. `Quelle/`: baut Modelle und Bildtafeln.

## Einbauen

Der Patch setzt auf dem Paket Runenmagier auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse, Endboss, Sternenwerk, Weltenkarte, Runenmagier).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ist schon neu erzeugt. Nur wenn du seitdem andere Modelle ergänzt hast, `node tools/vorladen.cjs` noch einmal laufen lassen.

- **Regeln und Netzwerk bleiben gleich.** `sim.js` ist nicht angefasst, Mitspieler mit altem Stand stören nicht.
- **Alte Zaubermodelle bitte behalten.** Fehlt `zauberwerk.glb`, erscheinen die alten Effekte.
- **`zauberwerk_siegel.webp` nicht neu komprimieren.** Jeder Farbkanal enthält ein eigenes Muster, verlustbehaftet laufen sie ineinander.
- **Neuer Zauber:** in `zauberkunst.js` `kunst('id', { cast, flight, impact, area, beam })` ergänzen. Fehlt der Eintrag, nimmt das Spiel den alten Effekt.

## Gemessen

Dreiecke und Zeichenaufrufe in Ebene 1 beim selben Blick, während der Zauber wirkt.

@SICHT@

Die acht größten Zauber gleichzeitig kosten auf dem PC im Test zusammen 0,2 bis 0,3 ms Rechenzeit je Bild (ohne Grafikkarte). Drei Besuche derselben Ebene hintereinander: Die Zauber hinterlassen keinen Speicher.

## Geprüft

- Alle 50 Zauber wirklich gewirkt, in Ebene 1 bei Tag, viele auch nachts, legendär, aus der Ich-Sicht und mit der Quest-Fassung.
- Stichproben in den Ebenen 2 bis 5 und ein Bosskampf in Ebene 1.
- Wechsel zwischen Schloss und Ebene.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

@LISTE@
