# Zauberwerk: alle 50 Zauber neu

Jeder der 50 Zauber hat neue Modelle, neue Effekte und eine eigene Bewegung vom Stab bis zum Einschlag. Werte, Reichweiten und Abklingzeiten sind unverändert. Zum Paket gehören 64 Modelle, davon 57 auch als Einzeldatei mit zusammen 0,7 Mio. Dreiecken in voller Fassung.

![Alle 50 Zauber](Bilder/zauber.jpg)

Filme aus dem laufenden Spiel liegen in `Bilder/`: `film_feuer.mp4`, `film_eis.mp4`, `film_sturm.mp4`, `film_natur.mp4`, `film_kreis.mp4`.

## Vorher und nachher

| vorher | nachher |
| --- | --- |
| ![Feuerball vorher](Bilder/feuerball_vorher.jpg) | ![Feuerball nachher](Bilder/feuerball_nachher.jpg) |
| ![Frostnova vorher](Bilder/frostnova_vorher.jpg) | ![Frostnova nachher](Bilder/frostnova_nachher.jpg) |
| ![Kettenblitz vorher](Bilder/kettenblitz_vorher.jpg) | ![Kettenblitz nachher](Bilder/kettenblitz_nachher.jpg) |
| ![Seelenernte vorher](Bilder/seelenernte_vorher.jpg) | ![Seelenernte nachher](Bilder/seelenernte_nachher.jpg) |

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

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Feuerball | 512.000 | 61 | 558.000 | 66 | 137.000 | 66 |
| Frostnova | 512.000 | 60 | 582.000 | 60 | 135.000 | 60 |
| Kettenblitz | 518.000 | 71 | 546.000 | 66 | 143.000 | 66 |
| Seelenernte | 512.000 | 61 | 544.000 | 67 | 134.000 | 67 |

Die acht größten Zauber gleichzeitig kosten auf dem PC im Test zusammen 0,2 bis 0,3 ms Rechenzeit je Bild (ohne Grafikkarte). Drei Besuche derselben Ebene hintereinander: Die Zauber hinterlassen keinen Speicher.

## Geprüft

- Alle 50 Zauber wirklich gewirkt, in Ebene 1 bei Tag, viele auch nachts, legendär, aus der Ich-Sicht und mit der Quest-Fassung.
- Stichproben in den Ebenen 2 bis 5 und ein Bosskampf in Ebene 1.
- Wechsel zwischen Schloss und Ebene.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

### Wesen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Flutschlange | `ZW_Flutschlange` | – | 10.524 | 2.967 | 736 |
| Wasserdelfin | `ZW_Delfin` | – | 7.536 | 2.039 | 498 |
| Geistervogel, Rumpf | `ZW_Vogel_Rumpf` | – | 13.826 | 4.009 | 996 |
| Geistervogel, rechter Flügel | `ZW_Vogel_FluegelR` | – | 2.064 | 640 | 116 |
| Geistervogel, linker Flügel | `ZW_Vogel_FluegelL` | – | 2.064 | 656 | 116 |
| Geisterdrache, Kopf | `ZW_Drachenkopf` | – | 25.832 | 6.180 | 1.442 |
| Geisterdrache, Unterkiefer | `ZW_Drachenkiefer` | – | 8.394 | 2.289 | 674 |
| Giftiger Totenkopf | `ZW_Totenkopf` | – | 12.360 | 3.569 | 606 |
| Glühkäfer | `ZW_Kaefer` | – | 4.256 | 1.540 | 739 |
| Seele | `ZW_Seele` | – | 6.376 | 1.881 | 406 |

### Feuer

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Glutpfeil | `ZW_Glutpfeil` | – | 3.906 | 1.031 | 472 |
| Feuerkern | `ZW_Feuerkern` | – | 60.298 | 8.179 | 1.662 |
| Meteor | `ZW_Meteor` | – | 108.672 | 8.974 | 1.860 |
| Glutbrocken | `ZW_Glutbrocken` | – | 21.820 | 1.487 | 566 |
| Runenhammer | `ZW_Hammer` | – | 7.516 | 1.985 | 951 |
| Runenturm | `ZW_Turm_Fuss` | – | 28.562 | 5.010 | 1.972 |
| Runenturm, Feuerauge | `ZW_Turm_Kopf` | – | 6.656 | 2.535 | 1.012 |
| Sonnenscheibe | `ZW_Sonne` | – | 7.812 | 3.258 | 1.492 |
| Feuerdorn | `ZW_Feuerdorn` | – | 14.699 | 1.525 | 448 |

### Eis

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Eissplitter | `ZW_Eissplitter` | – | 521 | 397 | 263 |
| Eislanze | `ZW_Eislanze` | – | 4.043 | 1.624 | 817 |
| Gletscherspeer | `ZW_Gletscherspeer` | – | 5.391 | 1.903 | 786 |
| Eisstachel | `ZW_Eisstachel1` | – | 9.373 | 1.340 | 287 |
| Eisklinge | `ZW_Eisstachel2` | – | 9.282 | 1.357 | 266 |
| Schildplatte aus Eis | `ZW_Eisplatte` | – | 1.076 | 659 | 518 |
| Eiswall, Säulenblock | `ZW_Eiswall1` | – | 13.063 | 1.704 | 410 |
| Schneestern | `ZW_Eisstern` | – | 1.364 | 1.445 | 1.074 |
| Eisbrocken | `ZW_Eisbrocken` | – | 16.125 | 1.319 | 593 |

### Sturm

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Sturmring | `ZW_Sturmring` | – | 7.764 | 2.583 | 1.794 |
| Windsichel | `ZW_Windsichel` | – | 3.024 | 266 | 52 |
| Donnerkeil | `ZW_Donnerkeil` | – | 2.314 | 904 | 694 |

### Natur

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Dornenpfeil | `ZW_Dorn` | – | 3.542 | 970 | 431 |
| Dornenranke | `ZW_Ranke1` | – | 21.500 | 3.343 | 816 |
| Dornenranke, Bogen | `ZW_Ranke2` | – | 21.398 | 3.299 | 797 |
| Lotus, Blütenblatt | `ZW_Lotusblatt` | – | 2.176 | 623 | 180 |
| Lotus, Kern | `ZW_Lotuskern` | – | 7.740 | 2.719 | 827 |
| Heilblume | `ZW_Blume1` | – | 4.096 | 880 | 318 |
| Glockenblume | `ZW_Blume2` | – | 4.048 | 876 | 314 |
| Quellschale | `ZW_Quellschale` | – | 39.371 | 6.128 | 1.900 |
| Steinplatte | `ZW_Steinplatte` | – | 6.256 | 1.555 | 596 |
| Giftpilze | `ZW_Giftpilz1` | – | 21.088 | 4.593 | 1.310 |
| Giftmorchel | `ZW_Giftpilz2` | – | 17.038 | 3.765 | 1.025 |

### Schatten

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Seelensense | `ZW_Sense` | – | 7.872 | 2.940 | 1.243 |
| Mondsichel | `ZW_Mondsichel` | – | 3.416 | 1.242 | 608 |
| Fluchmond | `ZW_Mond` | – | 4.034 | 1.688 | 808 |
| Fluchauge | `ZW_Auge` | – | 7.088 | 1.846 | 751 |
| Schattentor | `ZW_Portalring` | – | 7.552 | 2.333 | 1.110 |

### Arkan

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Sternfunke | `ZW_Stern` | – | 1.448 | 591 | 451 |
| Sternring | `ZW_Sternring` | – | 3.912 | 1.773 | 1.068 |
| Arkaner Pfeil | `ZW_Arkanpfeil` | – | 1.818 | 863 | 556 |
| Arkankristall | `ZW_Kristall` | – | 2.162 | 922 | 604 |
| Arkanes Geschütz | `ZW_Geschuetz_Fuss` | – | 23.578 | 4.043 | 1.496 |
| Runenfalle, Siegelstein | `ZW_Runenstein` | – | 3.612 | 1.807 | 1.191 |
| Runenring | `ZW_Runenring` | – | 7.400 | 3.284 | 2.049 |

### Zeit

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Zahnrad, groß | `ZW_Zahnrad1` | – | 4.946 | 1.272 | 1.062 |
| Zahnrad, klein | `ZW_Zahnrad2` | – | 2.584 | 510 | 462 |
| Zifferring | `ZW_Zifferring` | – | 4.896 | 2.774 | 1.487 |

