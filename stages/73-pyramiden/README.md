# Paket 73: sechs verschiedene Pyramiden für Ebene 4 (Auftrag 2)

![Sechs Bauten von außen und innen](Bilder.jpg)

Jede kleine Pyramide ist jetzt ein eigener Bau mit eigener Halle, eigenen Säulen, Wandbildern, Sockeln, Deckenschmuck, Wandleuchten und fünf bis sechs Prunkstücken. Die Außenmaße, das Tor (3 × 2,48 m) und die Halle (18,8 m innen, Wand 2,9 m) sind wie bisher. `walls(p)` in `layout4.js` stimmt also unverändert.

| Art | Außen | Halle |
|---|---|---|
| `Stufen` | Stufenpyramide mit Prozessionstreppe, Fahnen und Feuerschalen | blaue Fayencekacheln, Kraggewölbe, Djed-Fries |
| `Knick` | Knickpyramide aus hellem Kalkstein mit goldenen Augen, die Sterne kreisen um die Spitze | Sternwarte: Nachthimmel, drehender Tierkreis |
| `Ziegel` | rote Ziegel, türkise Kanten, Torbau mit Löwenschilden | goldene Löwen auf blauen Kacheln, Kassettendecke |
| `Obsidian` | schwarzer Obsidian mit violetten Runen, die Spitze schwebt | violettes Runenlicht, Auge an der Decke |
| `Schief` | versunken und schief, Gerüst mit Flaschenzug | Ausgrabung: Sandwehen, Lichtschacht, rieselnder Sand |
| `Garten` | bewachsene Terrassen, Palmen, Wasserfälle | grüne Kacheln, Ranken, Springbrunnen |

## Einbauen

1. `Einbau/v2/` kopieren (neue Dateien, Meshopt, noch ohne RWZ1).
2. `Einbau/code.diff` anwenden (nur `duenenglanz.js`, meine Datei: lädt den Bausatz und enthält den Rückfall).
3. `Vorschlag_layout4_world4.diff` von Hand übernehmen, weil ihr `layout4.js` und `world4.js` gerade umbaut. Es passt auf main `4e6680c`.

Neue Dateien für Vorrat und Fassung:

- `v2/js/pyramidenbau.js`
- `v2/assets/stage4_neu.glb`, `v2/assets/stage4_neu_fern.bin` (PC, gepackt rund 8,0 MB)
- `v2/assets/stage4_neu_mobil.glb`, `v2/assets/stage4_neu_mobil_fern.bin` (Brille, gepackt rund 2,6 MB)

Die beiden `_fern.bin` sind absichtlich leer (8 Byte): Die Fernfassungen stecken schon im Modell.

**Ohne den Vorschlag aus Punkt 3 ändert sich im Spiel nichts**, der Bausatz wird dann nur geladen. Schritt 2 und 3 gehören also zusammen.

### Was in `layout4.js` nötig ist

- Import: `import { verteileArten, richtePyramide } from './pyramidenbau.js';` statt `richteKammern`. Auch der Aufruf `richteKammern(...)` am Ende entfällt. `kammern.js` wird dann nicht mehr gebraucht.
- Nach dem Aufbau von `pyrs`: `verteileArten(pyrs.filter(p => p !== G), makeRng((L.seed ^ 0x9e61) >>> 0));` Ab sechs kleinen Pyramiden kommt jede Art mindestens einmal vor. Der Würfel ist eigen, die übrige Karte bleibt gleich verteilt.
- Je kleiner Pyramide vor den Spielteilen: `richtePyramide(L, p, { inP, onWall, light }, pyrs.indexOf(p) - 1);` Der letzte Wert ist nur eine laufende Nummer für die Beigaben.
- Die alten Wandfackeln, die Schleife mit den sechs Wandlichtern und die alte Einrichtung entfallen. Nur Sonnenstein, Weihrauch, Truhe, Schatzhaufen, Schlüssel, Grabtor, Zwischenwand, Schrein, Totenbuch, Särge, Speerfallen, Knochen und Lager bleiben.
- `SG_KAMMER` um `Wandrelief`, `Schriftrollen`, `Siegeltuer`, `Wandfackel` ergänzen und in der Schleife „Jeder Baustein mindestens einmal“ Teile ohne `FOOT4` überspringen, sonst stürzt sie ab.

### Was in `world4.js` nötig ist

- `pyrAussen(p)` statt `'SG_PyramideKlein'` (Import aus `pyramidenbau.js`).
- Die gemalte Gangdecke (`WH_Gangdecke`) bei `Obsidian` und `Schief` weglassen, die haben eine eigene.
- Lichtfarbe je Licht: `c: typeof l.c === 'number' ? l.c : LC[l.c] ?? LC.torch`.

Größere Karten: `richtePyramide` rechnet mit `p.hi` und `p.sc` und passt sich an, wenn ihr die Pyramiden größer stellt.

## Rückfall

Kommt der Bausatz nicht an, setzt `duenenglanz.js` für jede Art die bisherige kleine Pyramide samt Halle ein. Geprüft mit gesperrter Datei: Alle Pyramiden stehen, das Spiel läuft weiter.

## Abgelöst

`SG_PyramideKlein` steht nicht mehr in der Karte, bleibt aber als Rückfall im alten Bausatz. Es kann keine Datei gelöscht werden.

## Alle Bausteine

Im Layout mit `SG_` davor, zum Beispiel `SG_PyrStufen`. „Begehbar: nein“ heißt, dass man dagegen läuft oder das Teil an Wand oder Decke hängt. Die Kollisionskreise setzt `richtePyramide`.

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `PyrStufen_Halle` | Halle der blauen Kacheln: Kraggewölbe in fünf Absätzen mit blauen Fayencekacheln, Djed-Fries, Lotusleuchten | 18.9 × 18.9 m | 8.2 m | ja | 10.4k / 2.9k |
| `PyrKnick_Halle` | Sternwarte: Nachtblaues Zeltdach voller Sterne, drehender Tierkreis mit Planeten an der Decke, Mondleuchten | 18.8 × 18.8 m | 8.6 m | ja | 9.0k / 2.9k |
| `PyrZiegel_Halle` | Halle der Löwin: Rote Ziegel, schwarz-türkise Glasurbänder mit goldenen Löwen, Löwenkopf-Leuchten, Kassettendecke | 19.2 × 19.0 m | 8.0 m | ja | 30.9k / 4.2k |
| `PyrObsidian_Halle` | Halle des wachenden Auges: Schwarzes Glas mit glühenden Rinnen, die zur Decke laufen; dort schlägt ein großes violettes Auge | 18.9 × 18.8 m | 8.7 m | ja | 6.0k / 2.1k |
| `PyrSchief_Halle` | Verschüttete Halle: Abgeplatzter Putz mit Resten der Malerei, niedrige gerissene Decke auf Balken, Loch mit Lichtschacht und rieselndem Sand, Öllampen der Ausgräber | 21.2 × 18.8 m | 8.4 m | ja | 9.2k / 2.1k |
| `PyrGarten_Halle` | Gartensaal: Türkisgewölbe mit Goldgitter und hängenden Ranken, großes Rundfenster zum Himmel, Beete an den Wänden, schwebende Blütenblätter | 19.1 × 19.1 m | 8.4 m | ja | 33.1k / 5.0k |
| `PyrStufen` | Stufenpyramide des ersten Königs: Sechs geböschte Stufen, blaue Fayencefelder mit Djed-Bändern, Prozessionstreppe, Feuerschalen auf den Ecken, kreisende Sonnenscheibe im Dachschrein | 26.4 × 27.8 m | 16.4 m | ja | 42.2k / 8.3k |
| `PyrKnick` | Knickpyramide der Sterndeuter: Steil geböschter Unterbau, flache Spitze, weiße Verkleidung mit herausgebrochenen Stellen, Goldband am Knick; ein Ring aus Sternen kreist um die Spitze | 26.8 × 27.6 m | 15.0 m | ja | 35.2k / 6.2k |
| `PyrZiegel` | Rote Ziegelpyramide der Löwin: Steiler roter Ziegelbau mit türkis glasierten Kanten und Bändern, Zinnenkranz und großem Feuer; vor dem Eingang zwei Tortürme mit Löwenköpfen und Bannern | 26.6 × 26.8 m | 15.3 m | ja | 42.1k / 6.8k |
| `PyrObsidian` | Obsidianpyramide der Nacht: Geschliffenes schwarzes Glas mit violett glühenden Rinnen; das obere Drittel schwebt über einem Lichtkern, Splitter kreisen darum | 26.6 × 27.3 m | 15.1 m | ja | 9.7k / 5.8k |
| `PyrSchief` | Versunkene schiefe Pyramide: Um sechs Grad gekippt, Lagen herausgebrochen, die Spitze abgerutscht; hohe Dünen am Hang, Holzgerüst, Seilzug und Laternen der Ausgräber | 31.4 × 31.2 m | 13.3 m | ja | 22.5k / 4.8k |
| `PyrGarten` | Hängende Gärten: Vier bepflanzte Terrassen mit Palmen, Blumen und Ranken; zwei Wasserfälle stürzen neben dem Portal in Becken, oben ein Goldpavillon | 25.6 × 26.9 m | 15.8 m | ja | 166.3k / 35.0k |
| `PyrObsidian_Saeule` | Glassäule mit Glutspirale: Sechskantige schwarze Glassäule, eine violette Glutspirale windet sich empor, Splitter kreisen; 5,75 m | 2.0 × 2.0 m | 5.8 m | nein | 0.6k / 0.4k |
| `PyrObsidian_Wandbild` | Wandbild: Glutskarabäus: Glasplatte mit glühendem Skarabäus, der die Sonne hebt; das Licht atmet; 3,3 × 2,6 m | 3.3 × 0.2 m | 2.6 m | nein | 1.3k / 0.5k |
| `PyrObsidian_Sockel` | Glassockel: Gedrehter Sechskant aus Nachtglas mit Glutfugen; 1 m hoch, Platte 0,8 m | 1.2 × 1.0 m | 1.0 m | nein | 0.2k / 0.2k |
| `PyrObsidian_Haenge` | Kristallgehänge: Schwebender Kranz aus Glasdornen um einen violetten Kern; 2,6 m lang | 1.4 × 1.4 m | 2.3 m hängend | nein | 1.2k / 0.5k |
| `PyrObsidian_Anubis` | Anubis auf dem Schrein: Liegender schwarzer Schakal mit Goldkragen auf einem Glutschrein, Ohren zucken, Augen leuchten; 2,6 m lang | 1.1 × 2.6 m | 2.2 m | nein | 3.9k / 1.0k |
| `PyrObsidian_Sarg` | Schwebender Sarg: Goldsarg schwebt schräg über einem Glutkreis, Ringe aus Licht steigen auf; 2,9 m hoch | 2.0 × 2.0 m | 2.9 m | nein | 6.4k / 1.4k |
| `PyrObsidian_Skarabaeus` | Skarabäus mit Glutkern: Großer Glasskarabäus, der Panzer hebt sich und zeigt die Glut; 1,6 m lang | 1.4 × 1.7 m | 1.1 m | nein | 2.4k / 0.8k |
| `PyrObsidian_Obelisken` | Kreis der schwebenden Obelisken: Sechs Glasobelisken schweben im Kreis und drehen sich um eine Lichtsäule; 2,6 m breit, 2,6 m hoch | 2.5 × 2.5 m | 2.5 m | nein | 2.4k / 0.9k |
| `PyrObsidian_Kaefig` | Seelenkäfig: Käfig aus Glasrippen, drei Irrlichter kreisen darin; 2,4 m hoch | 1.2 × 1.2 m | 2.4 m | nein | 2.9k / 0.8k |
| `PyrObsidian_Dornen` | Glasdornen: Aufgebrochener Boden mit schwarzen und glühenden Kristallen; 2,2 m breit, 1,9 m hoch | 2.3 × 2.2 m | 2.3 m | nein | 1.0k / 0.2k |
| `PyrSchief_Saeule` | Geborstene Säule mit Stützen: Gebrochene Papyrussäule, von Balken und Seilen gehalten; 5,75 m | 2.9 × 2.8 m | 5.7 m | nein | 2.5k / 0.6k |
| `PyrSchief_Wandbild` | Halb verfallenes Wandbild: Abgeplatzte Malerei, eine Ecke lehnt am Boden, Werkzeug der Restauratoren; 3,3 × 2,6 m | 5.1 × 1.1 m | 2.7 m | nein | 2.3k / 0.4k |
| `PyrSchief_Sockel` | Gesprungener Sockel: Rissiger Kalksteinsockel mit abgeplatzter Ecke, halb im Sand; 1 m hoch, Platte 0,85 m | 1.8 × 2.1 m | 1.0 m | nein | 0.6k / 0.1k |
| `PyrSchief_Haenge` | Grubenlampe am Flaschenzug: Öllampe, Seile und Wurzeln hängen vom Balken; 2,4 m lang | 2.0 × 0.4 m | 2.4 m hängend | nein | 0.6k / 0.4k |
| `PyrSchief_Koloss` | Versunkener Königskopf: Riesiger Kopf einer Statue, schief im Sand, ein Auge glimmt noch; 2,3 m hoch, 2,4 m breit | 5.2 × 3.7 m | 1.9 m | nein | 4.1k / 1.1k |
| `PyrSchief_Tisch` | Tisch der Expedition: Klapptisch mit Karte, Zirkel, Lampe, Schädel, Rollen und Kisten; 2,3 m breit | 3.0 × 1.3 m | 1.4 m | nein | 2.7k / 0.9k |
| `PyrSchief_Geruest` | Stützgerüst: Balkenturm mit Leiter, Keilen und Laterne stützt die Decke; 6,3 m hoch, 2,2 × 2,2 m | 2.5 × 2.5 m | 6.2 m | nein | 2.5k / 0.5k |
| `PyrSchief_Kobra` | Steinkobra: Aufgerichtete Kobra mit goldenem Schild, züngelt, Augen glimmen; 2,5 m hoch | 2.6 × 2.2 m | 2.3 m | nein | 3.0k / 0.8k |
| `PyrSchief_Sanduhr` | Riesensanduhr: Der Sand rieselt ununterbrochen, vier Schlangen tragen den Rahmen; 2,6 m hoch | 1.5 × 1.3 m | 2.6 m | nein | 2.6k / 0.9k |
| `PyrSchief_Schatz` | Münzhaufen des Glücklosen: Skelett eines Grabräubers auf seinem Gold, der Unterkiefer klappert, Münzen funkeln; 2,2 m breit | 2.1 × 2.2 m | 1.5 m | nein | 4.2k / 1.4k |
| `PyrGarten_Saeule` | Palmsäule mit Ranken: Palmkapitell in Grün und Gold, Blütenranken wiegen sich um den Schaft; 5,75 m | 2.4 × 2.4 m | 5.8 m | nein | 6.9k / 1.1k |
| `PyrGarten_Wandbild` | Wandbild: Teich im Garten: Lotusteich mit Fischen und Ibissen zwischen Papyrus, das Wasser schimmert; 3,3 × 2,6 m | 3.3 × 0.2 m | 2.6 m | nein | 2.4k / 0.3k |
| `PyrGarten_Sockel` | Blumenschale: Türkise Schale auf Säulenfuß, voller Blüten; 1 m hoch ohne Blumen, 1,1 m breit | 1.8 × 1.4 m | 1.5 m | nein | 4.3k / 1.2k |
| `PyrGarten_Haenge` | Hängender Blumenkorb: Goldkorb voller Blüten, lange Ranken schwingen, Lichtknospen leuchten; 2,6 m lang | 1.9 × 1.7 m | 2.9 m hängend | nein | 3.0k / 1.0k |
| `PyrGarten_Brunnen` | Lotusbrunnen: Drei Lotusschalen, Wasser fällt von Schale zu Schale, Blüten treiben im Becken; 2,4 m breit, 2,2 m hoch | 2.3 × 2.3 m | 1.9 m | nein | 5.5k / 1.9k |
| `PyrGarten_Sobek` | Sobek, das Krokodil: Grünes Krokodil mit Federkrone, der Kiefer öffnet sich, Augen glimmen; 3,1 m lang | 1.3 × 3.0 m | 1.4 m | nein | 3.8k / 0.8k |
| `PyrGarten_Ibis` | Zwei Ibisse am Wasser: Ein Ibis fischt, der andere schaut auf; Schilf, Steine und eine Wasserschale; 1,9 m breit, 1,7 m hoch | 1.9 × 2.0 m | 1.6 m | nein | 4.5k / 1.4k |
| `PyrGarten_Laube` | Weinlaube: Laube aus weißem Holz mit Weinranken, Trauben und Bank; 2,6 × 1,8 m, 2,7 m hoch | 3.2 × 2.0 m | 3.0 m | nein | 7.9k / 1.5k |
| `PyrGarten_Isis` | Geflügelte Isis: Göttin mit ausgebreiteten Federschwingen, die sich heben und senken; 3,2 m hoch, 3,4 m breit | 3.4 × 1.3 m | 3.6 m | nein | 7.1k / 1.8k |
| `PyrGarten_Papyrus` | Papyruskübel: Bemalter Kübel mit hohem Papyrus und Seerosen am Rand, wiegt sich; 2,5 m hoch | 1.3 × 1.2 m | 2.7 m | nein | 6.6k / 1.5k |
| `PyrStufen_Saeule` | Djed-Säule mit Fayenceringen: Gebündelter Schaft, blaue Kachelringe, vierfaches Djed-Kapitell; 5,75 m | 1.7 × 1.7 m | 5.8 m | nein | 3.1k / 1.0k |
| `PyrStufen_Wandbild` | Wandbild: Lauf des Königs: Kachelgrund, laufender König zwischen Grenzsteinen, Flügelsonne; 3,3 × 2,6 m | 3.3 × 0.2 m | 2.6 m | nein | 2.2k / 0.6k |
| `PyrStufen_Sockel` | Schausockel aus Fayence: Blauer Rundsockel mit Goldreifen; 1 m hoch, Platte 0,8 m | 1.2 × 1.2 m | 1.0 m | nein | 0.8k / 0.3k |
| `PyrStufen_Haenge` | Lotuskrone: Hängeleuchter: umgekehrter blauer Lotus mit sechs Lichtschalen, schwingt leicht; 2,4 m lang | 2.0 × 1.8 m | 2.3 m hängend | nein | 2.5k / 0.9k |
| `PyrStufen_Koenig` | Sitzbild des Königs: Thronender König mit Goldschurz, Hände auf den Knien, Kobra glimmt; 3,1 m hoch | 1.6 × 2.1 m | 2.9 m | nein | 5.7k / 1.5k |
| `PyrStufen_Djed` | Großer Djed-Pfeiler: Goldener Pfeiler des Osiris mit Kristall, Wimpel wehen; 2,9 m hoch | 1.2 × 1.2 m | 3.0 m | nein | 1.9k / 0.7k |
| `PyrStufen_Nilpferd` | Blaues Fayence-Nilpferd: Glasiertes Nilpferd mit aufgemalten Lotusblüten, Ohren zucken; 2,1 m lang | 1.4 × 2.3 m | 1.7 m | nein | 2.9k / 0.9k |
| `PyrStufen_Gefaesse` | Leuchtende Alabastergefäße: Fünf Steingefäße auf einer Bank, warmes Licht atmet in den Öffnungen; 1,9 m breit | 2.0 × 0.9 m | 1.4 m | nein | 1.6k / 0.6k |
| `PyrStufen_Barke` | Barke des Königs: Zedernbarke mit Goldlotus an Bug und Heck, Baldachin und Rudern, schaukelt auf ihrem Gestell; 3,6 m lang | 3.8 × 1.5 m | 2.0 m | nein | 2.6k / 0.7k |
| `PyrKnick_Saeule` | Sternensäule: Weiße Palmsäule mit nachtblauem Sternenband, das um den Schaft läuft; 5,75 m | 1.5 × 1.4 m | 5.8 m | nein | 1.9k / 0.5k |
| `PyrKnick_Wandbild` | Wandbild: Himmelsgöttin Nut: Nut wölbt sich über die Sonnenbarke, Sterne auf Nachtblau; 3,3 × 2,6 m | 3.3 × 0.3 m | 2.6 m | nein | 1.7k / 0.5k |
| `PyrKnick_Sockel` | Schausockel mit Mondphasen: Achteckiger weißer Sockel mit Goldmonden; 1 m hoch, Platte 0,8 m | 1.1 × 1.1 m | 1.0 m | nein | 1.0k / 0.6k |
| `PyrKnick_Haenge` | Planetenwerk: Goldenes Planetenwerk unter der Decke: sieben Wandelsterne kreisen um eine Sonne; 2,2 m lang, 2,6 m breit | 2.6 × 2.7 m | 1.9 m hängend | nein | 2.8k / 0.5k |
| `PyrKnick_Armillar` | Große Armillarsphäre: Drei Goldringe drehen gegeneinander um eine leuchtende Erde; 2,9 m hoch | 2.0 × 2.0 m | 2.9 m | nein | 2.9k / 0.9k |
| `PyrKnick_Wasseruhr` | Wasseruhr der Priester: Tropfende Steinuhr: Wasser fällt in das untere Becken, der Zeiger steigt und sinkt; 2,1 m hoch | 1.7 × 1.1 m | 2.7 m | nein | 1.4k / 0.5k |
| `PyrKnick_Apis` | Heiliger Apis-Stier: Schwarz-weißer Stier mit Sonnenscheibe zwischen den Hörnern, Schweif schwingt; 2,6 m lang | 1.2 × 2.6 m | 2.7 m | nein | 3.1k / 0.9k |
| `PyrKnick_Pavian` | Pavian des Thoth: Sitzender Pavian mit Mondsichel und leuchtendem Mond, der sich langsam dreht; 2,6 m hoch | 1.2 × 1.2 m | 2.7 m | nein | 3.1k / 0.9k |
| `PyrKnick_Meteorit` | Eisen vom Himmel: Schwebender Meteorit mit glühenden Rissen über einem Goldkelch, Splitter kreisen; 2,4 m hoch | 1.9 × 1.6 m | 2.4 m | nein | 2.5k / 0.7k |
| `PyrZiegel_Saeule` | Löwensäule: Rote Säule mit Türkisringen, vier Löwenköpfe tragen die Platte; 5,75 m | 1.6 × 1.6 m | 5.8 m | nein | 2.9k / 0.9k |
| `PyrZiegel_Wandbild` | Wandbild: Löwen am Lebensbaum: Zwei goldene Löwen vor blau glasierten Ziegeln am heiligen Baum; 3,3 × 2,6 m | 3.3 × 0.2 m | 2.6 m | nein | 3.0k / 1.0k |
| `PyrZiegel_Sockel` | Schausockel aus Ziegel: Vierkantsockel mit Zinnenkranz und Löwenköpfen; 1 m hoch, Platte 0,85 m | 1.2 × 1.2 m | 1.0 m | nein | 1.4k / 0.4k |
| `PyrZiegel_Haenge` | Flammenrad: Bronzerad an vier Ketten mit acht Flammen, dreht langsam; 2,3 m lang, 2,2 m breit | 2.3 × 2.3 m | 2.2 m hängend | nein | 2.0k / 0.8k |
| `PyrZiegel_Sachmet` | Sachmet, die Löwin: Löwenköpfige Göttin mit Sonnenscheibe, rotem Kleid und Papyruszepter, Augen glühen; 3,9 m hoch | 1.5 × 1.4 m | 4.1 m | nein | 5.3k / 1.7k |
| `PyrZiegel_Streitwagen` | Goldener Streitwagen: Zweirädriger Kriegswagen mit Köcher, Federn und Löwenschild; 3,0 m lang, 1,7 m breit | 1.8 × 2.8 m | 2.0 m | nein | 2.8k / 0.7k |
| `PyrZiegel_Kessel` | Bronzekessel auf Löwenfüßen: Dreifuß mit großem Feuer, Löwenköpfe als Henkel; 2,4 m hoch mit Flamme | 1.8 × 1.8 m | 2.5 m | nein | 2.7k / 0.8k |
| `PyrZiegel_Thron` | Löwenthron: Thron zwischen zwei schreitenden Löwen, Rückenlehne mit Sonne und Kobras; 2,7 m hoch | 2.0 × 1.9 m | 2.8 m | nein | 4.3k / 1.0k |
| `PyrZiegel_Waffen` | Waffenständer der Garde: Holzgestell mit Sichelschwertern, Speeren und zwei Langschilden; 2,2 m hoch, 2,2 m breit | 2.1 × 1.0 m | 2.4 m | nein | 2.3k / 0.8k |
| `PyrZiegel_Loewe` | Ruhender Wächterlöwe: Liegender Löwe auf Ziegelsockel, Mähne vergoldet, der Schweif schlägt; 2,7 m lang | 1.3 × 2.9 m | 1.8 m | nein | 3.4k / 0.9k |

## Geprüft

- Ebene 4, Karte 7: alle sechs Bauten von außen und innen auf dem PC und in der Brillenfassung (`leicht=1`), jeder dazu in Nahansicht, die Turbo-Seite am Ziegelbau. Überall „Fehler: keine | 404: keine“.
- Sechs Karten (1, 2, 3, 77, 512, 9101): Jede Art kommt vor. Jede Truhe und jeder Sonnenstein ist vom Tor aus zu Fuß erreichbar.
- Die Halle steckt überall unter der Außenhaut. Bei `Schief` und `Knick` bleiben von oben gesehen zwei, drei haarfeine Fugen, vom Boden aus sind sie nicht zu sehen.
- Zeichenlast der Brille: Startblick 391k Dreiecke, in den Hallen 102k bis 264k. Auf dem PC: Startblick 1.060k, außen bis rund 690k, innen bis rund 770k.

Nicht geprüft: echte Quest und Koop.
