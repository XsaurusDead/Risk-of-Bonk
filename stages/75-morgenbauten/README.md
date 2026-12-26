# Paket 75: neue Bauten, Möbel, Natur und Deko für Ebene 1 (Auftrag 4)

![Die neuen Teile im Spiel](Bilder.jpg)

38 neue Bausteine im eigenen Bausatz `stage1_neu`, alle mit eigener Fernfassung und Bewegung (Mühlrad und Mühlstein drehen sich, die Glocke schwingt, der Blasebalg pumpt, Schaukeln und Karussell laufen, Hennen picken, die Katze auf dem Heuwagen atmet). Der alte Bausatz bleibt unberührt.

Aus deiner Liste fehlt nur die Windmühle: `WS_Windmuehle` gibt es schon. Bienenkörbe gab es auch, das neue `Bienenhaus` ist der große Stand dazu.

## Einbauen

1. `Einbau/v2/` kopieren (neue Dateien, Meshopt, noch ohne RWZ1).
2. `Einbau/code.diff` anwenden (passt auf main `37834aa`). Es ändert
   - `morgenhain.js`: lädt den Bausatz und setzt die Baumkronen auf,
   - `laubwerk.js`: baut die Kronen für Riesenbaum, Baumhaus und Ausguckbaum aus dem Laub der Eichen. Dafür sind keine neuen Dateien nötig,
   - `dunst.js`: weicher Rauch, Dampf und Gischt.
3. Die Bausteine mit `MH_` davor in den Plan der Ebene 1 stellen, zum Beispiel `MH_Kapelle`. Solange das fehlt, sieht man im Spiel nichts Neues.

Neue Dateien für Vorrat und Fassung:

- `v2/assets/stage1_neu.glb`, `v2/assets/stage1_neu_fern.bin` (PC, 15,1 MB, gepackt rund 9,7 MB)
- `v2/assets/stage1_neu_mobil.glb`, `v2/assets/stage1_neu_mobil_fern.bin` (Brille, 5,9 MB, gepackt rund 3,5 MB)

Die beiden `_fern.bin` sind absichtlich leer (8 Byte): Die Fernfassungen stecken schon im Modell. Rauch, Dampf und Gischt entstehen nur bei Teilen, die in `L.statics`, `L.leben` oder `L.props` stehen.

**Rückfall:** Kommt der Bausatz nicht an, gibt es eine Warnung in der Konsole und die neuen Teile fehlen, sonst läuft alles weiter (mit gesperrter Datei geprüft).

## Vorschläge zum Aufstellen

- **Marktplatz:** `Maibaum` in der Mitte, die vier Marktstände im Halbkreis mit 6 bis 7 m Abstand davor, `Lampionkette` dahinter.
- **Baumdorf:** `Baumhaus` und zwei `Ausguckbaum` am Waldrand. Zwischen zwei Ausguckbäumen im Abstand von 12,6 m liegt die `Haengebruecke` genau in der Mitte auf y = 3,40, der zweite Baum um 180° gedreht.
- **Bach:** `Wassermuehle` mit dem Rad (+x) zum Wasser, `Steinbogenbruecke` und `Baumstammbruecke` über den Lauf, `Felswasserfall` an einen Hang.
- **Entdeckungen abseits der Wege:** `Riesenbaum`, `Feenring`, `Riesenpilze`, die drei Ruinen. Hinter dem Wasserfall ist Platz für eine Truhe.
- **Stube:** Die Möbel sind für die Häuser gedacht. `Bauernkamin`, `Bauernkueche`, `Vorratsregal` und `Bauernschrank` gehören mit dem Rücken (−z) an die Wand.
- Auf der Brille kosten `Kapelle` und `Wassermuehle` je rund 17.000 Dreiecke aus der Nähe. Sie sollten nicht dicht nebeneinander stehen.

## Kollision

Vorn ist immer +z, alle Maße in Metern vom Ursprung des Bausteins.

| Baustein | Vorschlag |
|---|---|
| `Kapelle` | Wände 0,42 dick: x = ±2,54 von z = −4,4 bis 4,4, hinten z = −4,19, vorn z = 4,19 mit Türlücke bei x = −0,7 bis 0,7. Bänke und Altar nach Bild. Boden 0,14 |
| `Wassermuehle` | Wände 0,42 dick: x = ±2,39 von z = −3,1 bis 3,1, z = ±2,89, Tür vorn von x = −1,55 bis −0,25. Mühlrad und Becken rechts (+x) sperren. Boden 0,12 |
| `Schmiede` | Rückwand z = −2,3 ganz, linke Mauer x = −2,8 hüfthoch, vorn vier Pfosten bei x = ±2,85 und ±1,0 auf z = 2,4, rechts Pfosten bei (2,85, 0). Boden 0,08 |
| `Gewaechshaus` | Wände x = ±1,9 und z = ±2,8, Tür vorn in der Mitte 1,3 breit, Gang innen 1,3 breit. Boden 0,08 |
| `Riesenbaum` | Ring mit Innenhalbmesser 1,9, Eingang 1,5 breit bei +z. Boden 0,10. Die Stufen außen am Stamm führen auf 4,55 zum Ausguck, sie sind schmal und eher Zierde |
| `Baumhaus` | Plattform 5,4 × 4,8 auf 3,40, Treppe bei x = 1,9 von z = 6,5 hinauf, darunter Stamm (Halbmesser 0,9) und Stützen |
| `Ausguckbaum` | Plattform mit Halbmesser 2,3 auf 3,40, Stamm in der Mitte |
| `Haengebruecke` | y = −0,55 · (1 − (x/4)²) unter den Enden, 1,1 breit, 8 lang |
| `Steinbogenbruecke` | y = 1,75 · cos(\|x\|/5,6 · 90°)^1,35 + 0,05 für \|x\| ≤ 5,6, \|z\| ≤ 1,15. Unten 5 breit und 1,5 hoch frei |
| `Baumstammbruecke` | gerade Lauffläche auf 0,95, 6,6 lang, 1,0 breit, an beiden Enden Stufen |
| `Ruine_Turm` | Ring mit 2,0 innen und 2,7 außen, Tür 1,3 breit bei +z. Boden 0,08. Treppe innen bis 3,05: Winkel w = −0,62 − 2,95 · s, y = 3,05 · s (w von +z aus, s von 0 bis 1) |
| `Ruine_Tempel` | drei Stufen je 0,18, Boden 0,54 bis Halbmesser 3,5, Säulen mit Halbmesser 0,45, Altar in der Mitte 0,7 |
| `Ruine_Bogen` | zwei Riegel 2,1 × 0,85 bei x = ±2,35, dazwischen 2,6 frei |
| `Rosenpavillon` | Boden 0,30 bis Halbmesser 2,2, Geländer rundum, offen bei +z |
| `Felswasserfall` | Fels als Kreise hinten (z < −0,6), Becken mit Halbmesser 2,6 flach (0,25 tief) |
| Marktstände | Riegel 2,6 × 1,0 für die Theke |

## Geprüft

Alle Bausteine standen in Ebene 1 in einer Teststellung (30 m über dem Dorf, damit nichts anderes stört) und wurden dort von außen und innen angesehen.

| Lauf | Ergebnis | Dreiecke im Blick |
|---|---|---|
| PC, Bauten, Markt, Natur, Stube, innen (auf main `37834aa`) | keine Fehler, keine 404 | 0,23 bis 2,40 Mio., ebenso mit Dorf |
| Brille, dieselben Gruppen (auf main `bf33f8c`) | keine Fehler, keine 404 | 70k bis 563k, darin das ganze Dorf unter der Teststellung |
| Brille, Rauch, Dampf und Gischt aus `dunst.js` | steigt weich auf | |
| VR-Turbo, Innenräume | keine Fehler, keine 404 | |
| Brille, `stage1_neu_mobil.glb` gesperrt | Spiel läuft weiter, nur die Warnung „Neue Morgenbauten fehlen“ | |

Für die Brille habe ich das Mauerwerk eigens neu gemacht: geschlossene, gerundete Steine mit dunkler Fuge statt grober Brocken mit Löchern.

Nicht geprüft: Laufen und Kollision (macht der Einbau), Koop, und auf einer echten Quest wurde nichts getestet.

## Abgelöst

Nichts. Es kann keine Datei gelöscht werden.

## Bauten und Ruinen

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Kapelle` | Feldkapelle: Bruchsteinkapelle mit Buntglasfenstern, Schindeldach und Glockenturm; die Glocke schwingt, innen Bänke, Altar mit Kerzen, Teppich und Blumen. Begehbar, Tür 1,4 × 2,6 m, Boden 0,14 m | 7.0 × 10.3 m | 10.5 m | ja | 92.7k / 17.0k |
| `Wassermuehle` | Wassermühle: Bruchsteingeschoss mit Fachwerk darüber, großes oberschlächtiges Rad dreht sich, Wasser stürzt aus der Holzrinne vom Quellfelsen; innen Mahlwerk mit laufendem Mühlstein, Zahnrad, Mehlsäcke. Begehbar, Tür 1,3 × 2,2 m bei x = −0,9, Boden 0,12 m | 8.7 × 12.8 m | 8.2 m | ja | 80.6k / 18.0k |
| `Schmiede` | Dorfschmiede: Offene Halle mit Schieferdach, gemauerte Esse mit Rauchfang, lodernder Glut und pumpendem Blasebalg, Amboss mit glühendem Eisen und Funken, Löschtrog, Werkzeugwand, fertige Schwerter und Schilde, Schleifstein dreht sich. Begehbar, vorn und rechts offen, Boden 0,08 m | 7.4 × 6.1 m | 6.2 m | ja | 58.4k / 10.1k |
| `Gewaechshaus` | Gewächshaus: Zierliches Glashaus mit weißem Gerüst, geschwungenem Dach und Laterne; innen Hochbeete mit Tomaten, Kürbissen, Zauberblumen und leuchtenden Setzlingen, Topfbank, Gießkanne, Hängekörbe. Begehbar, Tür 1,3 × 2,2 m bei +z, Mittelgang 1,3 m, Boden 0,08 m | 4.9 × 6.5 m | 4.0 m | ja | 40.7k / 9.6k |
| `Riesenbaum` | Hohler Riesenbaum: Uralter hohler Baum mit Tür und runden Fenstern im Stamm, Wendelstufen außen zu einem Ausguck, Laternen, Baumpilze, Türchen für Wichtel; innen Stube mit Bank, Tisch, Regalen, leuchtenden Pilzen. Begehbar, Eingang 1,5 × 2,4 m bei +z, Innenraum 3,8 m breit, Boden 0,10 m. Krone setzt der Lader auf | 8.9 × 8.1 m | 12.6 m | ja | 36.5k / 9.0k |
| `Baumhaus` | Baumhaus: Bretterhäuschen mit Strohdach auf einer Plattform am Stamm, breite Treppe, Geländer, schwingende Schaukel darunter, Korbaufzug, Wimpel, Lampions; innen Hängematte, Regal, Fensterplatz. Begehbar, Plattform 5,4 × 4,8 m auf y = 3,40, Treppe bei x = 1,9 von z = 6,5 herauf. Krone setzt der Lader auf | 8.2 × 10.6 m | 10.0 m | ja | 24.6k / 7.4k |
| `Ausguckbaum` | Ausguck am Baum: Runde Plattform um einen Stamm mit Strohdach, Leiter und Laternen, Gegenstück zur Hängebrücke. Begehbar, Plattform r = 2,3 m auf y = 3,40, offen nach +x und −x (je 1,3 m), Sprossenleiter bei +z. Krone setzt der Lader auf | 6.1 × 6.0 m | 10.2 m | ja | 9.9k / 3.0k |
| `Haengebruecke` | Hängebrücke: Seilbrücke von 8 m Länge (entlang x) für Baumhaus und Ausguck: Bohlen, Seilgeländer mit Hängern, Lampions. Begehbar, 1,1 m breit; Höhe y = −0,55·(1−(x/4)²) unter den Enden (Enden auf y = 0, an Plattformen auf 3,40 setzen) | 8.3 × 1.4 m | 0.6 m hängend | ja | 6.7k / 1.7k |
| `Steinbogenbruecke` | Steinbogenbrücke: Geschwungene Brücke aus Bruchstein mit Pflaster, Brüstung, Laternen und Efeu; Bogen darunter 5 m breit und 1,5 m hoch. Länge 11,2 m entlang x, Gehbreite 2,3 m | 12.0 × 4.0 m | 2.5 m | ja | 37.0k / 5.2k |
| `Ruine_Turm` | Turmruine: Halb eingestürzter Rundturm (r = 2,7 m, 6,4 m hoch) mit Wendeltreppe an der Innenwand zu einem Rest der Holzdecke, Nest mit glimmendem Ei auf der Krone, Banner. Begehbar, Tür 1,3 × 2,3 m bei +z, Boden 0,08 m, Treppe rechts herum bis y = 3,05 | 7.5 × 7.8 m | 7.1 m | ja | 39.5k / 7.7k |
| `Ruine_Tempel` | Tempelruine: Runder Säulentempel auf drei Stufen (r = 4,1 m), Teil des Gebälks steht noch, umgestürzte Trommeln, Altar mit schwebender Sonnenscheibe und leuchtenden Runen, Efeu. Begehbar, Boden 0,54 m, Stufen 0,18 m rundum, Säulen r = 0,45 | 10.6 × 9.4 m | 5.1 m | ja | 20.1k / 7.6k |
| `Ruine_Bogen` | Ruinenbogen: Verfallener Torbogen mit Mauerresten und leuchtendem Schlussstein, Efeuvorhang und Kletterrosen. Durchgang 2,6 m breit, 3,2 m hoch (entlang z), Gesamtbreite 7 m | 7.5 × 2.8 m | 3.9 m | ja | 23.4k / 3.5k |

## Dorf und Garten

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Marktstand_Obst` | Marktstand Obst und Gemüse: Gestreifte Markise, schräge Lattenkisten voller Äpfel, Birnen, Orangen, Trauben, Kürbisse, Kohl und Karotten, Waage, Schild mit Apfel | 3.3 × 2.3 m | 2.9 m | nein | 15.9k / 4.9k |
| `Marktstand_Brot` | Marktstand Bäckerei: Honiggelbe Markise, Etagenregal mit Broten, Brezeln, Zöpfen und Kuchen unter der Glasglocke, Mehlsäcke, dampfende Pasteten, Brezel-Schild | 3.3 × 2.4 m | 2.9 m | nein | 9.5k / 4.4k |
| `Marktstand_Stoffe` | Marktstand Tuchhändler: Violette Markise, wehende Stoffbahnen an der Stange, Ballen in allen Farben, gefaltete Decken, Garnrollen, Teppichrollen, Spiegel | 3.3 × 2.4 m | 2.9 m | nein | 8.0k / 2.9k |
| `Marktstand_Traenke` | Marktstand Trankbrauer: Nachtblaue Markise mit Sternen, leuchtende Tränke in Etagen, brodelnder Kessel, Kristallkugel, Kräuterbüschel, Zauberbücher, schwebende Kerzen | 3.3 × 2.4 m | 2.9 m | nein | 8.6k / 3.9k |
| `Maibaum` | Maibaum: Bemalter Festbaum, 7,2 m hoch, zwei Blumenkränze, acht schwingende Bänder, Wimpelketten zu vier Pfosten, Wetterhahn dreht sich. Fester Kern r = 0,35, Fläche 7 × 7 m | 5.3 × 5.3 m | 7.3 m | nein | 12.7k / 3.9k |
| `Lampionkette` | Lampionkette zwischen zwei Masten: Zwei geschnitzte Masten im Abstand von 6 m (entlang x), sieben bunte Lampions schwingen im Wind; aneinanderreihbar. Masten r = 0,12, 3,2 m hoch, darunter frei | 6.7 × 0.6 m | 3.4 m | nein | 3.7k / 1.6k |
| `Spielplatz` | Dorfspielplatz: Rutschenturm mit Zipfeldach, zwei schwingende Schaukeln, Wippe, drehendes Karussell mit Tieren, Sandkasten mit Burg, Wimpel. Fläche 9 × 7 m; Turmplattform 1,5 m begehbar, übriges Spielgerät bewegt sich von selbst | 8.7 × 6.5 m | 5.4 m | nein | 8.5k / 3.6k |
| `Rosenpavillon` | Rosenpavillon: Achteckiger Gartenpavillon mit geschwungenem Zwiebeldach, Kletterrosen an allen Pfosten, runde Bank, Kissen, Lampions und schwebende Blütenblätter. Begehbar, r = 2,2 m, Boden 0,30 m, zwei Stufen bei +z, Pfosten r = 0,1 | 6.4 × 6.1 m | 5.5 m | ja | 20.4k / 6.4k |
| `Huehnerstall` | Hühnerstall: Hühnerhaus auf Stelzen mit Leiter, Nestkästen und Strohdach, eingezäunter Auslauf, vier Hennen picken, Küken laufen im Kreis, Futtertrog, Eierkorb. 4,6 × 3,4 m, Zaun 0,8 m hoch | 5.4 × 4.2 m | 3.0 m | nein | 14.5k / 5.7k |
| `Gemuesebeet` | Gemüsebeet: Vier Reihen im Weidenzaun: Karotten, Kohlköpfe, Kürbisse mit Ranken, Bohnenstangen; Gießkanne, Spaten, Schild, Schmetterlinge. 4,2 × 3,2 m, Zaun 0,4 m | 4.2 × 3.7 m | 1.8 m | nein | 10.1k / 3.4k |
| `Bienenhaus` | Bienenhaus: Bunter Bienenstand mit zwei Etagen bemalter Beuten unter Strohdach, Bienen schwirren ein und aus, Honiggläser leuchten, Honig tropft in den Topf, Blumen davor | 5.3 × 3.0 m | 3.1 m | nein | 14.1k / 3.5k |
| `Heuwagen` | Heuwagen: Leiterwagen mit vier Speichenrädern, hoch beladen mit lockerem Heu, Heugabel, Kürbis und schlafende Katze obendrauf (atmet, Schwanz wedelt), Deichsel mit Laterne | 2.8 × 5.5 m | 3.2 m | nein | 9.4k / 3.7k |
| `Vogeltraenke` | Vogeltränke: Steinschale auf Säule mit sprudelndem Wasser, zwei badende Vögel, Moos und Blumen. Fester Kern r = 0,45, 1,1 m hoch | 1.8 × 1.8 m | 1.1 m | nein | 5.4k / 1.8k |

## Natur

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Felswasserfall` | Wasserfall mit Felsbecken: Moosige Felswand, 5,6 m hoch, zweistufiger Wasserfall, Gischt, klares Becken (r ≈ 2,6 m) mit Trittsteinen, Seerosen und Farn; hinter dem Fall eine Nische (1,6 m tief) für eine Truhe. Becken 0,25 m tief, Rand als Stufe | 8.6 × 8.2 m | 6.0 m | nein | 33.6k / 10.6k |
| `Baumstammbruecke` | Baumstammbrücke: Umgestürzter Riesenstamm mit abgeflachter Lauffläche, Seilgeländer, Moos, Pilzen und Farn, 6,6 m lang (entlang x). Begehbar, 1,0 m breit, Lauffläche y = 0,95 gerade durchgehend, an beiden Enden Stufen aus Wurzelholz | 9.2 × 2.5 m | 2.3 m | ja | 12.3k / 3.3k |
| `Feenring` | Feenring: Ring aus leuchtenden Pilzen und Blumen (r = 2,6 m) um ein Runenmosaik, in der Mitte ein schwebender Kristall mit kreisenden Feenlichtern und Funken. Mitte begehbar (Boden 0,04 m), schön als Heil- oder Reiseplatz | 5.8 × 5.7 m | 1.9 m | ja | 15.2k / 5.5k |
| `Riesenpilze` | Riesenpilzgruppe: Drei Riesenpilze bis 3,4 m Höhe, Hüte wippen sacht, leuchtende Sporen steigen auf, Trittpilze, Farn und Moossteine. Fester Kern je Stiel (r ≈ 0,45), unter den Hüten 2 m frei | 6.2 × 4.2 m | 3.6 m | nein | 15.0k / 5.0k |

## Möbel

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Tafel_gedeckt` | Gedeckter Esstisch: Tisch 2,2 × 1,0 m mit Tuch, vier Stühle mit Herzlehne, Braten, Brot, Suppe, Krüge, Kerzenleuchter, Blumenvase. Grundfläche 2,6 × 2,3 m, Höhe 0,78 m | 2.4 × 2.1 m | 1.2 m | nein | 8.8k / 4.2k |
| `Bauernbett` | Bemaltes Bauernbett: Breites Holzbett mit bemaltem Kopf- und Fußteil, Flickendecke, Federkissen, schlafendem Teddy, Nachttisch mit Kerze. 2,5 × 2,2 m, Höhe 1,5 m | 2.3 × 2.2 m | 1.4 m | nein | 7.5k / 3.2k |
| `Bauernschrank` | Bemalter Bauernschrank: Zweitüriger Schrank mit Rosenmalerei, eine Tür steht offen (Kleider, Hüte, Wäsche), Hutschachteln obenauf, Tür bewegt sich leicht. 1,7 × 0,9 m, Höhe 2,3 m | 1.7 × 1.3 m | 2.6 m | nein | 8.3k / 3.8k |
| `Bauernkamin` | Kamin mit Sims: Gemauerter Stubenkamin mit loderndem Feuer, Kessel am Schwenkarm, Holzsims mit Uhr (Pendel schwingt), Kräutern und Bildern, Feuerholz, Schaukelstuhl davor. 3,0 × 2,3 m, Höhe 2,7 m, Rückseite an die Wand | 2.7 × 2.4 m | 2.8 m | nein | 9.5k / 2.5k |
| `Vorratsregal` | Vorratsregal: Regal 2,0 m breit mit Einmachgläsern, Krügen, Käse, Broten, Säcken, Würsten und Zwiebelzopf an der Stange (schaukeln), Maus holt sich Käse. 2,0 × 0,6 m, Höhe 2,2 m | 2.1 × 0.6 m | 2.2 m | nein | 7.4k / 3.2k |
| `Webstuhl` | Webstuhl: Großer Webstuhl mit halbfertigem Mustertuch, Lade schlägt vor und zurück, Schiffchen fliegt, Schäfte heben sich; Garnkorb, Hocker. 1,9 × 1,9 m, Höhe 1,9 m | 1.9 × 2.0 m | 1.9 m | nein | 5.0k / 1.8k |
| `Bauernkueche` | Küchenzeile mit Herd: Gemauerter Herd mit Feuer, zwei dampfende Töpfe, Spülstein mit Pumpe, Arbeitsplatte mit Gemüse, Pfannen und Kellen an der Stange (schaukeln), Wandbord mit Tellern. 3,2 × 0,9 m, Höhe 2,1 m, Rückseite an die Wand | 3.2 × 0.8 m | 2.2 m | nein | 10.3k / 4.8k |
| `Wiege` | Wiege mit Mobile: Bemalte Schaukelwiege mit Himmel, schlafendes Kätzchen unter der Decke, drehendes Sternen-Mobile. 1,1 × 0,8 m, Höhe 1,8 m | 1.6 × 0.7 m | 1.8 m | nein | 3.7k / 2.0k |
| `Badezuber` | Badezuber: Großer Holzzuber mit Schaum, badender Ente, Seifenblasen, Bürste, Handtuchständer, Fußbank. 2,2 × 1,6 m, Höhe 1,3 m | 2.7 × 1.9 m | 1.1 m | nein | 3.0k / 1.2k |

„Begehbar: nein“ heißt, dass man dagegen läuft. Alle Maße mit Dachüberstand, Seilen und Bewuchs, bei den Bäumen ohne Krone (die Krone reicht beim Riesenbaum bis etwa 19 m, bei Baumhaus und Ausguck bis etwa 15 m).
