# Paket 74: Bauten für die Fläche der Ebene 2 und ein Höhlenkit (Auftrag 3)

![Die Bauten und die Höhle im Spiel](Bilder.jpg)

40 neue Bausteine im eigenen Bausatz `stage2_neu`, alle mit eigener Fernfassung und Bewegung (Segel schlägt, Fahnen wehen, Fische schaukeln, der Hund atmet, Wasser tropft, Kristalle pulsieren). Der alte Bausatz bleibt unberührt.

## Einbauen

1. `Einbau/v2/` kopieren (neue Dateien, Meshopt, noch ohne RWZ1).
2. `Einbau/code.diff` anwenden. Es ändert nur `reifkrone.js` (eine Zeile, lädt den Bausatz) und `dunst.js` (weicher Rauch für Jagdhütte und Eisfischerhütte, Atem fürs Mammut).
3. Die Bausteine mit `RK_` davor in `layout2.js` stellen, zum Beispiel `{ n: 'RK_Jagdhuette', x, z, rot }`. Solange das fehlt, sieht man im Spiel nichts Neues.

Neue Dateien für Vorrat und Fassung:

- `v2/assets/stage2_neu.glb`, `v2/assets/stage2_neu_fern.bin` (PC, 7,6 MB, gepackt rund 5,3 MB)
- `v2/assets/stage2_neu_mobil.glb`, `v2/assets/stage2_neu_mobil_fern.bin` (Brille, 4,2 MB, gepackt rund 2,7 MB)

Die beiden `_fern.bin` sind absichtlich leer (8 Byte): Die Fernfassungen stecken schon im Modell. Der Rauch aus `dunst.js` entsteht nur bei Teilen, die in `L.statics`, `L.leben` oder `L.props` stehen.

**Rückfall:** Kommt der Bausatz nicht an, gibt es eine Warnung in der Konsole und die neuen Teile fehlen, sonst läuft alles weiter (mit gesperrter Datei geprüft).

## Das Höhlenkit zusammenstecken

Alle Gangstücke haben dasselbe Tor: innen 4,7 m breit, 4,0 m hoch, Boden auf y = 0. Zwei Tore stoßen genau aneinander, die Eisrippe am Rand deckt die Naht. Lauft nur bis etwa 1,9 m neben die Mitte, dann steckt niemand in der Schneewehe.

| Stück | Tore (Ort, Richtung nach außen) | Boden |
|---|---|---|
| `Hoehleneingang` | vorn offen bei z = +3,4, hinten (0, 0, −3) nach −z | eben |
| `Hoehlengang` | (0, 0, +4) nach +z, (0, 0, −4) nach −z | eben |
| `Hoehlenkurve` | (0, 0, 6) nach +z, (6, 0, 0) nach +x | eben, Mitte des Gangs auf einem Kreis mit 6 m um (6, 0, 6) |
| `Hoehlenrampe` | (0, 0, +5) nach +z, (0, −4, −5) nach −z | y = −4 · (0,65·s + 0,35·s²·(3 − 2s)), s = (5 − z) / 10 |
| `Hoehlenkammer` | (0, 0, 7) nach +z, (±7, 0, 0) | eben, frei bis 4,8 m um die Mitte |
| `Hoehlenhalle` | (0, 0, ±11,5), (±11,5, 0, 0) | eben, frei bis 9 m um die Mitte, vier Säulen bei 7 m in den Diagonalen (Halbmesser 1,2 m) |
| `Hoehlenende` | (0, 0, 0) nach +z | schließt ein offenes Tor |

So habe ich die Höhle auf den Bildern gebaut (Ort relativ zum ersten Gang, Drehung in Grad um y):

```
Hoehlengang   (0, 0, 0)       0
Hoehlenkurve  (0, 0, -10)     0
Hoehlenhalle  (17.5, 0, -10)  0
Hoehlenende   (17.5, 0, -21.5) 0      und (17.5, 0, 1.5) 180
Hoehlenrampe  (34, 0, -10)  -90
Hoehlenkammer (46, -4, -10) -90
Frostmammut   (17.5, 0, -17.5) 0, Größe 0,9     Eisschatz (48.5, -4, -10) -90
```

Wichtig:

- Die Wände sind **nur von innen** sichtbar (spart die Hälfte der Dreiecke). Von außen sieht man durch sie hindurch. Die Höhle gehört also unter die Erde oder weit weg von der Karte, zu sehen sein darf nur der `Hoehleneingang`.
- Unter Tage wirkt es am besten mit weniger Himmelslicht und ohne Schneefall. Gute Plätze für Punktlichter sind die Leuchtkristalle (cyan `0x7ce4ff`, violett `0xc08cff`), die Frostfackeln und der Lüster in der Hallenmitte auf 6,4 m.
- Kollision: In Gängen reicht der Abstand zur Mittellinie, in Kammer und Halle der Abstand zur Mitte plus die Tore.

## Kollision der Flächenbauten

| Baustein | Vorschlag |
|---|---|
| `Jagdhuette` | Wände als vier Riegel: 0,3 m dick, das heißt x = ±2,8 und z = ±3,2, vorn (+z) die Tür von x = −0,65 bis 0,6. Der Kamin steht in der Mitte der Rückwand, rechts hinten das Bett, rechts vorn der Tisch. Boden auf 0,12 m |
| `Langschiff` | Kreise mit 2,2 m bei x = −6, −2, 2, 6 |
| `Runensteinkreis` | neun Kreise mit 0,7 m auf einem Ring von 5,4 m, Winkel (i + 0,5) · 40° |
| `Frostfall` | Riegel 13 × 4 m hinten, das Becken vorn ist frei |
| `Eisbogenbruecke` | begehbar: y = 1,55 · (1 − (x/7)²) + 0,12 für |x| ≤ 7, |z| ≤ 1,2 |
| `Walgerippe` | Rippen links und rechts bei |z| > 1,7 m, der Gang entlang x ist frei |
| `Wachturm` | vier Kreise mit 0,35 m an den Beinen, dazwischen frei |
| `Hoehleneingang` | zwei Riegel links und rechts bei |x| > 2,4 m von z = −3 bis 4, zwei Kreise mit 0,5 m für die Runensteine bei (±3,7, 6,3) |
| `Schlittenlager` | Rückwand und Pfosten, vorn (+z) offen |

Vorn ist immer +z.

## Geprüft

Alle 40 Bausteine standen in Ebene 2 in einer Teststellung (30 m über dem See, damit nichts anderes stört) und wurden dort angesehen, die Fläche von außen und innen, die Höhle als zusammenhängender Bau aus Gang, Kurve, Halle, Rampe und Kammer.

| Lauf | Ergebnis | Dreiecke im Blick |
|---|---|---|
| PC, Fläche, Höhle, innen | keine Fehler, keine 404 | 354k bis 1,25 Mio. (Startblick der Ebene allein 1,34 Mio.) |
| Brille, Fläche und innen | keine Fehler, keine 404 | 99k bis 409k (Startblick der Ebene allein 404k) |
| Brille, Höhle | keine Fehler, keine 404 | 105k bis 337k |
| VR-Turbo, Höhle | keine Fehler, keine 404 | 105k bis 337k |
| Brille, `stage2_neu_mobil.glb` gesperrt | Spiel läuft weiter, nur die Warnung „Neue Frostbauten fehlen“ | |
| Brille, Rauch und Atem aus `dunst.js` | steigt weich aus Kamin, Ofenrohr, Rüssel und beim Schlittenhund auf | |

Danach geändert und auf der Brille nachgesehen: Der Deckstein des Runensteinkreises liegt jetzt wirklich auf, der Schlittenhund hat keine feste Atemkugel mehr. Nur im Modellbetrachter gesehen: Die Runentafeln laufen tiefer in den Stein.

Nicht geprüft: Laufen und Kollision (macht der Einbau), Koop, und auf einer echten Quest wurde nichts getestet.

## Abgelöst

Nichts. Es kann keine Datei gelöscht werden.

## Bauten und Deko für die Fläche

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Langschiff` | Wikingerlangschiff im Eis: Eingefroren und zur Seite geneigt: Klinkerrumpf mit Leck, Drachenkopf, Schildreihe, Mast mit zerrissenem Streifensegel, das im Wind schlägt, Ruder, Schatztruhen an Deck, aufgetürmtes Packeis; 19 × 8 × 11 m, durchs Leck einsehbar, nicht begehbar | 21.7 × 10.7 m | 8.5 m | nein | 30.9k / 12.1k |
| `Bootswrack` | Halb verschneites Ruderboot: Umgekipptes Ruderboot am Ufer, Netz mit Schwimmern, Ruder; 4,4 × 2,2 × 1,1 m | 4.5 × 2.7 m | 1.3 m | nein | 2.2k / 1.2k |
| `Jagdhuette` | Jagdhütte: Blockhaus mit Vordach, tief verschneit; innen Kamin mit Feuer, Bett mit Fellen, gedeckter Tisch, Trophäen, Laternen. Begehbar, Tür 1,3 × 2,15 m, Boden 0,12 m | 8.7 × 10.5 m | 6.0 m | ja | 35.0k / 14.2k |
| `Wachturm` | Wachturm: Hoher Holzturm: gespreizte Stämme, Andreaskreuze, Leiter, Plattform mit Brüstung, Glocke und Feuerschale unter verschneitem Zeltdach; Fahne weht. Zwischen den Beinen frei | 4.8 × 5.1 m | 11.4 m | nein | 15.1k / 5.8k |
| `Eisfischerhuette` | Eisfischerhütte: Bunte Bretterbude auf Kufen, Tür offen, Fischschild schaukelt, Laterne; innen Hocker und Eisloch | 3.2 × 3.3 m | 3.2 m | nein | 3.5k / 1.8k |
| `Fischgestell` | Fischgestell: Trockengestell aus Stangen, zwei Reihen Dorsche schaukeln im Wind; 3,4 × 1,5 × 2,1 m | 3.8 × 1.9 m | 2.1 m | nein | 5.2k / 2.1k |
| `Eisangelplatz` | Eisangelplatz: Gesägtes Loch mit dunklem Wasser, Angel auf Gabelstöcken mit wippendem Schwimmer, Fellhocker, Eimer voll Fische, Eisbohrer, Laterne; 3 × 2,6 m | 3.1 × 2.6 m | 1.6 m | nein | 3.4k / 2.1k |
| `Schlafhund` | Schlafender Schlittenhund: Husky, zum Kringel gerollt in seiner Schneekuhle, atmet ruhig, Atemwölkchen (weich, über dunst.js); 1 m | 1.2 × 1.2 m | 0.5 m | nein | 3.4k / 2.3k |
| `Hundehuette` | Hundehütte: Kleine Bohlenhütte mit Strohbett, Namensschild, Knochen und schlafendem Husky im Eingang; 1,5 × 1,9 × 1,5 m | 2.6 × 2.0 m | 1.5 m | nein | 5.0k / 3.0k |
| `Hundeschlitten` | Hundeschlitten: Leichter Rennschlitten aus Birkenholz: geschwungene Kufen, Korb mit Fellen, Lenkbogen, Geschirr mit Glöckchen im Schnee; 3,6 × 0,8 × 1,1 m | 5.8 × 1.1 m | 1.1 m | nein | 2.9k / 1.6k |
| `Schlittenlager` | Unterstand der Schlittenführer: Offener Unterstand mit verschneitem Pultdach, Geschirre und Schneeschuhe an der Rückwand, Heuballen, Fässer, Säcke, Skier, Wimpelseil; 5,6 × 3,2 × 3,3 m, vorn offen | 6.6 × 4.3 m | 3.2 m | ja | 8.1k / 4.1k |
| `Skistaender` | Skiständer: Balkenständer mit drei Paar Skiern, Stöcken und Fellmütze; 1,8 × 0,7 × 1,9 m | 2.0 × 1.0 m | 1.9 m | nein | 1.5k / 1.0k |
| `Fellrahmen` | Fellrahmen: Birkenrahmen mit aufgespanntem Rentierfell, Federn wehen; 1,7 × 0,6 × 2 m | 1.9 × 1.1 m | 2.0 m | nein | 2.1k / 0.7k |
| `Fahnenreihe` | Wimpelseil zwischen Masten: Zwei Masten mit Steinhaufen, doppelt gespannte bunte Fähnchen flattern; 9 × 1 × 4,2 m, darunter frei | 9.6 × 1.1 m | 4.2 m | nein | 2.7k / 1.6k |
| `Runensteinkreis` | Runensteinkreis: Neun Menhire mit glimmenden Runenspalten, ein Trilith, Runenring im Pflaster, schwebender Kristall über der Mitte; Durchmesser 13 m, Steine 2,6–4,2 m, Mitte begehbar | 13.1 × 13.1 m | 4.1 m | ja | 15.2k / 5.0k |
| `Frostfall` | Gefrorener Wasserfall: Zwei Stufen gefrorenes Wasser zwischen Felsschultern, dahinter glimmt blaues Licht, Eisorgeln, feines Rieseln; Rückseite Fels; 13 × 6 × 10 m, davor zugefrorenes Becken | 14.1 × 12.2 m | 9.7 m | nein | 29.2k / 9.0k |
| `Eisbogenbruecke` | Eisbogenbrücke: Geschwungener Bogen aus klarem Eis mit Trittbohlen, Eiszinnen als Geländer, Laternenpfeilern an beiden Enden, Zapfen darunter; 14 × 3,4 m, Scheitel 1,67 m, begehbar: y(x) = 1,55·(1 − (x/7)²) + 0,12 | 18.5 × 4.2 m | 2.6 m | ja | 11.4k / 4.1k |
| `Walgerippe` | Walgerippe: Riesiges Walskelett: Schädel mit Unterkieferbögen als Tor, Wirbelsäule auf Rippenbögen, unter denen man hindurchläuft, Flossenknochen, Schwanzwirbel; 21 × 8 × 5,2 m, Gang innen 3,4 m breit, 3,6 m hoch | 22.7 × 11.3 m | 5.5 m | ja | 17.8k / 6.8k |
| `Eisskulptur_Wolf` | Eisskulptur: heulender Wolf: Aus einem Block geschnitten, auf verschneitem Sockel, Leuchtkern; 1,5 × 1,5 × 2,9 m | 1.4 × 1.8 m | 2.8 m | nein | 3.3k / 1.6k |
| `Eislaterne` | Eislaterne: Kerze in einem hohlen Eisblock auf Schneesockel, warmes Flackern; 0,5 × 0,5 × 0,75 m | 0.8 × 0.8 m | 0.6 m | nein | 0.7k / 0.3k |

## Höhlenkit

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Hoehlengang` | Eishöhle: Gang 8 m: Gerades Stück entlang z, von +4 bis −4; Tor 4,7 × 4,0 m; Schmelzmulden, Zapfen, Leuchtkristalle, Schneewehen | 6.3 × 8.9 m | 4.8 m | ja | 6.5k / 2.1k |
| `Hoehlenkurve` | Eishöhle: Kurve 90°: Viertelbogen, Mitte des Gangs mit 6 m Halbmesser: Tor A bei (0, 0, 6) nach +z, Tor B bei (6, 0, 0) nach +x; Leuchtkristall in der Außenkehre | 9.5 × 9.5 m | 4.5 m | ja | 6.9k / 2.2k |
| `Hoehlenrampe` | Eishöhle: Rampe 10 m, 4 m tief: Abstieg: Tor A bei z = +5, y = 0; Tor B bei z = −5, y = −4; begehbare Schräge mit Holzstufen und Seilgeländer links und rechts; y(z) = −4·(0,65·s + 0,35·s²·(3−2s)), s = (5 − z)/10 | 6.4 × 10.9 m | 4.6 m | ja | 8.7k / 3.0k |
| `Hoehlenende` | Eishöhle: Ende: Schließt ein Tor: gefrorener Einsturz aus Blöcken und Kristallen; Tor bei z = 0 nach +z, 3 m tief | 6.0 × 5.2 m | 4.6 m | nein | 9.5k / 2.0k |
| `Hoehlenkammer` | Eishöhle: Kammer, drei Tore: Runder Raum, 11 m weit, 5,6 m hoch; Tore bei 7 m Abstand nach +z, +x und −x; Eisorgel an der Rückwand, gefrorener Teich, Tropfen fallen | 14.9 × 13.7 m | 6.5 m | ja | 13.0k / 4.2k |
| `Hoehlenhalle` | Eishöhle: große Halle, vier Tore: Kuppel, 20 m weit, 9 m hoch; Tore bei 11,5 m Abstand nach ±z und ±x; an der Decke hängt ein leuchtender Kristalllüster aus gewachsenem Eis, Eissäulen, Kristallfelder, schwebender Eisstaub | 23.9 × 23.9 m | 9.7 m | ja | 21.3k / 6.1k |
| `Hoehlensaeule` | Eissäule 4 m: Verwachsener Tropfstein aus Eis vom Boden bis zur Decke (4,1 m), Bodenzapfen ringsum; Ø 2 m am Fuß, 0,7 m in der Mitte | 2.8 × 2.8 m | 4.2 m | nein | 1.4k / 0.3k |
| `Hoehlenzapfen` | Deckenzapfen (Gruppe): Aufhängung y = 0, hängt 1,6 m; Leuchtspitzen, tropft | 1.6 × 1.6 m | 1.6 m hängend | nein | 0.5k / 0.2k |
| `Bodenzapfen` | Bodenzapfen (Gruppe): Sieben Eisstacheln, bis 1,9 m hoch, Fuß im Schnee; Ø 1,8 m | 1.9 × 1.9 m | 1.5 m | nein | 0.3k / 0.2k |
| `Hoehlenkristalle` | Leuchtkristalle, cyan: Große Kristallgruppe, atmet, Funken steigen; Ø 2 m, 2,1 m hoch | 1.9 × 1.9 m | 2.0 m | nein | 1.6k / 0.3k |
| `Hoehlenkristalle_violett` | Leuchtkristalle, violett: Wie die cyanen, violett; Ø 2 m, 2,1 m hoch | 1.9 × 1.9 m | 2.0 m | nein | 1.6k / 0.3k |
| `Eisgeode` | Eisgeode: Aufgebrochene Felskugel, innen mit violetten und cyanen Kristallen ausgekleidet, Licht pulsiert; 2,2 × 1,5 × 2,1 m | 2.2 × 2.3 m | 2.1 m | nein | 6.1k / 1.0k |
| `Eisvorhang` | Eisvorhang: Gefrorener Schleier zum Teilen von Gängen: 4,6 m breit, Aufhängung y = 0, hängt bis 3,2 m, in der Mitte 1,6 m breiter Durchgang; beidseitig | 4.6 × 1.1 m | 3.2 m hängend | nein | 2.4k / 0.8k |
| `Hoehlenteich` | Leuchtender Höhlenteich: Offenes Wasser zwischen Eiskante und Sinterstufen, Leuchtalgen glimmen, Ringe laufen; 4,4 × 3,4 m, nicht begehbar | 5.0 × 3.6 m | 0.8 m | nein | 1.1k / 0.6k |
| `Hoehleneingang` | Eishöhle: Eingang im Gletscherhügel: Felsen und Eis türmen sich zu einem Hügel, Zapfen hängen wie Zähne im Maul, blaues Licht aus der Tiefe, zwei Runensteine. Tor hinten bei z = −3 (y = 0) nach −z passt an Gang oder Rampe; davor Schneerampe | 15.3 × 11.7 m | 8.6 m | ja | 31.0k / 10.0k |
| `Frostmammut` | Mammut im Eis: Ein Mammut, halb aus dem Gletscherblock geschmolzen: Kopf, Rüssel, Stoßzähne und Vorderbeine ragen heraus, das Auge glimmt; 6,4 × 5,6 × 4,8 m, Blick nach +z | 7.2 × 9.1 m | 5.6 m | nein | 19.1k / 8.9k |
| `Eisschatz` | Schatz im Eis: Truhe, Krone und Schwert, halb im Block eingefroren, Münzen davor, goldener Schimmer; 2,4 × 1,8 × 1,7 m | 2.8 × 2.3 m | 1.7 m | nein | 4.0k / 2.2k |
| `Hoehlenmalerei` | Leuchtende Höhlenmalerei: Glatte Felswand mit glimmenden Ritzbildern: Mammutjagd, Hirsche, Sonne, Handabdrücke; das Licht wandert; 3,8 × 0,7 × 2,9 m, Vorderseite +z | 3.6 × 1.7 m | 2.7 m | nein | 3.0k / 1.1k |
| `Knochenhaufen` | Knochenhaufen: Rippen, Schenkel, Schädel und Geweih, überfroren; 2 × 1,6 × 0,8 m | 2.1 × 1.7 m | 1.0 m | nein | 1.9k / 1.0k |
| `Frostfackel` | Blaue Eisfackel: Eiserner Ständer mit kaltblauer Flamme für Höhlenwände und Kammern; 0,5 × 0,5 × 1,9 m | 0.6 × 0.6 m | 1.9 m | nein | 0.4k / 0.3k |

„Begehbar: nein“ heißt, dass man dagegen läuft. Alle Maße mit Schnee, Seilen und Zapfen.
