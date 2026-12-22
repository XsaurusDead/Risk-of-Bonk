# Dünenglanz · Ebene 4 in High Poly

Ersatz für jedes Modell in der Versunkenen Wüste von Runenwächter 2 (`v2/`): Pyramiden mit Gruft und Thronhalle, Tempel, Standbilder, Grabbeigaben, Leuchten, Fallen, Truhe und Beute, Palmen und Oasenufer, Höhlenschmuck, Tiere, Gegner und Kheret, der Skarabäuskönig, dazu 20 Angriffseffekte. 134 Modelle, davon 128 mit Bewegung, zusammen 7,3 Mio. Dreiecke.

![Katalog](Katalog.jpg)

| vorher | nachher |
| --- | --- |
| ![Ankunft vorher](Bilder/start_vorher.jpg) | ![Ankunft nachher](Bilder/start_nachher.jpg) |
| ![Große Pyramide vorher](Bilder/pyramide_vorher.jpg) | ![Große Pyramide nachher](Bilder/pyramide_nachher.jpg) |
| ![Thronhalle vorher](Bilder/halle_vorher.jpg) | ![Thronhalle nachher](Bilder/halle_nachher.jpg) |
| ![Oase vorher](Bilder/oase_vorher.jpg) | ![Oase nachher](Bilder/oase_nachher.jpg) |
| ![Gruft vorher](Bilder/gruft_vorher.jpg) | ![Gruft nachher](Bilder/gruft_nachher.jpg) |
| ![Karawanenlager vorher](Bilder/lager_vorher.jpg) | ![Karawanenlager nachher](Bilder/lager_nachher.jpg) |

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Duenenglanz.html` öffnen.

## Inhalt

- `Modelle/`: einzelne GLB-Dateien in voller Auflösung, die Tiere und Gegner liegen in `Modelle/Kreaturen/`. Die Bausteine teilen sich die Bilder `DG_Farbe.jpg` und `DG_Relief.jpg`, die im selben Ordner liegen müssen.
- `v2/assets/`: die fertigen Spieldateien. `duenenglanz.glb` und `duenenglanz_mobil.glb` enthalten alle festen Bausteine (PC und Quest), die `_fern.bin` dazu die Dreieckslisten für die Entfernung. Kreaturen, Sandboden und Höhlenfels liegen im Unterordner `duenenglanz/`, die Angriffseffekte in `spells/`.
- `v2/js/`: die geänderten und neuen Skripte. `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: das Bauprogramm dieser Ebene. Der gemeinsame Baukasten liegt in `../werkstatt/`, der Ablauf steht dort in `ANLEITUNG.md`. Entscheidungen und Wasserflächen stehen in `Quelle/NOTIZ.md`.
- `manifest.json`: Namen, Maße, Bewegungen, Dreiecke und Anzahl in der Ebene.

## Einbauen

Stand des Spiels: Commit `9d88c9d`.

Neu gegenüber der ersten Fassung, die dort schon live ist: Grabhallen mit gemalter, leuchtender Sternendecke (die Sterne funkeln einzeln), helleres Licht in allen vier Stimmungen, Höhlendecke mit sichtbarem Fels und offenen Glutadern, ein echtes Ufer aus einzelnen Steinen, Kies und Schilf an der Wasserlinie, Sandfall und Sandteufel aus durchscheinenden Schleiern, Fernstufen für Figuren, Laufclips mit passender Schrittlänge. Die alten Bausätze `sonnengrab`, `sonnenfeuer` und `glutkrone` werden in dieser Ebene nur noch geladen, wenn das neue Kit fehlt.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. `v2/js/vorrat.js` mit `tools/vorladen.cjs` neu erzeugen, weil Dateien dazukommen und andere wegfallen.
4. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

- **Austausch je Ebene:** `v2/js/duenenglanz.js` meldet das Paket über `hd.js` für Ebene 4 an. Fehlt eine Paketdatei, zeigt das Spiel das bisherige Modell.
- **Entfernung:** Bauten, Kleinkram, Innenräume und Deckenschmuck wechseln in zwei Schritten auf schlankere Fassungen. Die Grenzen stehen in `GRENZEN` in `duenenglanz.js`.
- **Boden und Höhle:** Windrippeln, Kiesel und geklüfteter Fels kommen als Feinstruktur auf die gemalte Karte, auf dem PC mit Relief.
- **Wasser:** Dieses Paket baut keine Wasserfläche. Der Oasensee kommt aus dem gemeinsamen Modul `v2/js/wasser.js`; von hier sind Ufersteine, Kies, Schilf und Papyrus; `world4.js` setzt sie einzeln an die wirkliche Wasserlinie und lässt Lücken als Strand.
- **Bewegung:** Wind, Stoff, Flammen, Sand und lose Teile laufen im Shader. Gegner haben Skelette und dieselben Clip-Namen wie bisher.

## Gegner im Spiel

Gemessen an den Spieldateien. Das Spiel spielt Angriffe mit 1,2-fachem Tempo ab, sobald das Ausholen beginnt; der Treffer fällt am Ende des Zeitfensters. „Schlag im Clip“ ist der Zeitpunkt der schnellsten Bewegung bis zur weitesten Reichweite. „Schritt“ ist das Tempo, bei dem die Füße am Boden stehen bleiben, wenn der Clip einfach schnell läuft (Größe im Spiel eingerechnet). Mumie, Schakal, Grabwächter und Golem laufen über `gangart()` mit größeren Schritten. Bei den übrigen spielt `level4.js` den Clip schneller (`LAUF`), damit die Füße weniger gleiten; ganz passt es bei Mumie, Skorpion und kleinem Skarabäus nicht, weil das Spiel sie schneller bewegt, als die Figur schreiten kann.

Wechselnde Angriffe (`LOOK_FX` in `level4.js`): Der Sandskorpion wechselt `Attack` und `Pinch` ab, der Grabwächter spielt `Attack`, `Attack`, `Sweep` und zeigt bei gut einem Drittel der Treffer `Block` statt `Hit`. Kobra und Grabgeist nehmen aus der Nähe `Bite` und `Claw`. Auftritte: Mumie `Rise`, Sandskorpion `Emerge`. Sterbeclips laufen zu Ende; `LIEGEN` in `level4.js` sagt, wann sich der Körper auflöst.

| Gegner | Angriff (Länge) | Schlag im Clip | Zeitfenster im Spiel → Clipzeit | Schritt | Lauf im Spiel, Clip-Tempo | Hit | Death (Länge → löst sich auf nach) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mumie | Attack (1,10 s) | 0,64–0,70 s | 0,60 s → 0,72 s | 0,33 m/s | 2,4 m/s, 2,0× | 0,45 s | fällt nach vorn (1,60 s → 1,95 s) |
| Sandskorpion | Attack (1,00 s), Pinch (0,80 s) | 0,48–0,63 s, 0,47–0,53 s | 0,45 s → 0,54 s | 0,87 m/s | 3,4 m/s, 2,4× | 0,40 s | rollt auf den Rücken (1,30 s → 1,65 s) |
| Wüstenkobra | Attack = Spucken (1,10 s), Bite (0,80 s) | 0,79–0,92 s, 0,55–0,67 s | 0,70 s → 0,84 s, Biss 0,53 s → 0,63 s | gleitet | 2,4 m/s, 1× | 0,40 s | Hals und Kopf sinken auf die Schlingen (1,40 s → 1,75 s) |
| Schakal | Attack (0,90 s) | 0,55–0,57 s | 0,42 s → 0,50 s | Walk 0,45, Move 1,29, Gallop 3,09 m/s | 4,8 m/s, 1,55× | 0,40 s | fällt auf die Seite (1,40 s → 1,75 s) |
| Grabgeist | Attack = Fluch (1,20 s), Claw (1,00 s) | 0,82–1,00 s, 0,38–0,60 s | 0,75 s → 0,90 s, Klaue 0,56 s → 0,68 s | schwebt | 2,6 m/s, 1× | 0,40 s | sinkt im Clip selbst zu Boden (Höhe 2,3 → 0,4 m) (1,40 s → 1,70 s) |
| Grabwächter | Attack (1,00 s), Sweep (1,10 s) | 0,62–0,70 s, 0,61–0,66 s | 0,60 s → 0,72 s | 0,92 m/s | 2,8 m/s, 2,0× | 0,40 s | stürzt rücklings (1,50 s → 1,85 s) |
| Sandgolem | Attack (1,40 s), Stomp (1,50 s), Roar (2,20 s) | 0,82–0,84 s, Stampfer 0,98 s | 0,75 s → 0,90 s, 0,90 s → 1,08 s, 1,40 s → 1,68 s | 0,90 m/s | 2,5 m/s, 1,7× | 0,50 s | zerfällt zu Sand (3,9 → 0,2 m) (2,60 s → 2,80 s) |
| Kleiner Skarabäus | Attack (0,60 s) | 0,41–0,46 s | 0,30 s → 0,36 s | 0,93 m/s | 4,2 m/s, 2,6× | 0,30 s | rollt auf den Rücken (0,80 s → 1,10 s) |
| Kheret | Attack (1,30 s), Burrow (3,00 s), Volley (1,50 s), Whirl (1,80 s), Swarm (2,00 s), Roar (2,20 s) | Scherenhieb 0,71–0,74 s, Salve 0,78 s, Wirbel ab 0,42 s | 0,65 s → 0,78 s, 0,90 s → 1,08 s, 0,70 s → 0,84 s, 0,90 s → 1,08 s, 0,80 s → 0,96 s, 1,20 s → 1,44 s | 1,55 m/s | 3,2 m/s, 1,8× | 0,50 s | bricht zusammen (6,3 → 3,6 m) (2,60 s → 2,90 s) |
| Fennek (Tier) | keiner im Spiel | | | Walk 0,21, Gallop 1,44 m/s | | 0,40 s | fällt auf die Seite (1,40 s → 1,70 s) |

## Leistung

Dreiecke im Bild und Zeichenaufrufe, gemessen im laufenden Spiel (Karte 7). Auf einer echten Quest ist das noch nicht getestet.

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Ankunft | 591.516 | 59 | 690.362 | 88 | 209.563 | 82 |
| Große Pyramide | 192.471 | 44 | 446.910 | 71 | 113.102 | 66 |
| Thronhalle | 126.850 | 31 | 374.149 | 48 | 118.275 | 44 |
| Oase | 435.921 | 58 | 686.814 | 84 | 175.143 | 77 |
| Gruft | 136.030 | 22 | 415.582 | 42 | 104.386 | 39 |
| Karawanenlager | 160.291 | 23 | 352.829 | 39 | 92.794 | 36 |

## Alle Modelle

### Endgegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Kheret, der Skarabäuskönig | `ScarabKing` | Idle, Move, Attack, Burrow, Volley, Whirl, Swarm, Roar, Hit, Death | 127.684 | 23.498 | 7.800 |

### Gegner

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Grabwächter | `TombGuardian` | Idle, Move, Attack, Sweep, Block, Hit, Death | 138.643 | 15.405 | 4.300 |
| Grabgeist | `TombWraith` | Idle, Move, Attack, Claw, Hit, Death | 116.442 | 12.938 | 4.000 |
| Mumienwache | `MummyGuard` | Idle, Move, Attack, Rise, Hit, Death | 112.431 | 12.493 | 3.599 |
| Wüstenkobra | `SandCobra` | Idle, Move, Attack, Bite, Hit, Death | 111.610 | 12.403 | 3.600 |
| Sandskorpion | `SandScorpion` | Idle, Move, Attack, Pinch, Emerge, Hit, Death | 120.828 | 13.429 | 3.799 |
| Wüstenschakal | `DesertJackal` | Idle, Move, Walk, Gallop, Attack, Howl, Eating, Hit, Death | 102.050 | 11.339 | 3.399 |
| Schwarmkäfer | `SwarmScarab` | Idle, Move, Attack, Death, Hit | 68.936 | 7.662 | 1.899 |

### Mini-Boss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Sandgolem | `SandGolem` | Idle, Move, Attack, Stomp, Roar, Hit, Death | 77.666 | 19.420 | 5.799 |

### Tiere

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Fennek | `Fennec` | Idle, Move, Walk, Gallop, Attack, Eating, Hit, Death | 16.380 | 4.095 | 1.300 |

### Grabkammer

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Steinsarkophag | `DG_Sarkophag` | bewegte Teile | 57.689 | 9.059 | 746 |
| Goldener Sarg | `DG_Goldsarg` | bewegte Teile | 66.170 | 4.887 | 4.887 |
| Offener Sarkophag | `DG_SarkophagOffen` | bewegte Teile | 120.177 | 11.414 | 1.699 |
| Mumie auf der Bahre | `DG_Mumie` | Stoff weht | 75.361 | 6.583 | 1.678 |
| Kanopenkrüge | `DG_Kanopen` | Funken steigen | 52.805 | 4.166 | 4.166 |
| Goldschrein | `DG_Schrein` | bewegte Teile | 64.934 | 9.822 | 2.080 |
| Totenbuch | `DG_Totenbuch` | bewegte Teile | 17.768 | 4.516 | 4.516 |
| Schriftrollen-Regal | `DG_Schriftrollen` | bewegte Teile | 79.250 | 9.449 | 2.296 |
| Opfertisch | `DG_Opfertisch` | bewegte Teile | 38.912 | 4.407 | 1.668 |
| Räucherständer | `DG_Weihrauch` | bewegte Teile | 11.382 | 2.751 | 750 |
| Sonnenbarke | `DG_Sonnenbarke` | bewegte Teile | 95.396 | 13.992 | 3.028 |
| Uschebti-Kasten | `DG_Uschebti` | bewegte Teile | 60.063 | 5.306 | 1.720 |
| Seelenwaage | `DG_Seelenwaage` | bewegte Teile | 34.202 | 3.121 | 1.000 |

### Oase und Pflanzen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Dattelpalme | `DG_PalmeGross` | Wiegt sich im Wind | 56.664 | 3.672 | 590 |
| Junge Palme | `DG_PalmeKlein` | Wiegt sich im Wind | 49.452 | 2.872 | 460 |
| Palmenhain | `DG_Palmengruppe` | Wiegt sich im Wind | 170.080 | 5.960 | 1.268 |
| Wüstenagave | `DG_Wuestenbusch` | Wiegt sich im Wind | 14.490 | 708 | 168 |
| Papyrusstaude | `DG_Papyrus` | Wiegt sich im Wind | 12.472 | 540 | 226 |
| Lotusblüten | `DG_Lotus` | bewegte Teile | 14.136 | 692 | 282 |
| Quellbecken | `DG_Oase` | Wiegt sich im Wind | 73.682 | 4.008 | 812 |
| Ufersteine, Gruppe | `DG_Uferstein1` | – | 19.314 | 2.004 | 512 |
| Uferplatten, gestuft | `DG_Uferstein2` | – | 17.616 | 1.925 | 512 |
| Ufersteine, klein | `DG_Uferstein3` | – | 20.150 | 2.173 | 592 |
| Schilf mit Rohrkolben | `DG_Schilfguertel` | Wiegt sich im Wind | 9.156 | 2.292 | 642 |
| Wüstenrose | `DG_Wuestenrose` | – | 13.494 | 696 | 208 |
| Hängende Wurzeln | `DG_Wurzelhang` | bewegte Teile | 20.094 | 2.086 | 398 |
| Glutpilze | `DG_Glutpilze` | Funken steigen | 24.176 | 2.220 | 559 |
| Sanddüne | `DG_Duene` | Funken steigen, Wiegt sich im Wind | 42.264 | 2.274 | 424 |
| Rieselhaufen | `DG_Sandhaufen` | bewegte Teile | 16.378 | 1.348 | 577 |
| Sandfall | `DG_Sandfall` | bewegte Teile | 90.640 | 5.991 | 1.418 |
| Treibsand | `DG_Treibsand` | bewegte Teile | 37.422 | 2.188 | 658 |
| Sandteufel | `DG_Sandwirbel` | bewegte Teile | 69.480 | 4.924 | 970 |

### Felsen und Höhle

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Großer Schichtfels | `DG_FelsGross` | Wiegt sich im Wind | 43.610 | 3.918 | 444 |
| Kleiner Schichtfels | `DG_FelsKlein` | bewegte Teile | 16.974 | 1.726 | 441 |
| Kieselgruppe | `DG_Kiesel` | – | 14.568 | 878 | 96 |
| Geröllhaufen | `DG_Geroell` | bewegte Teile | 27.384 | 1.706 | 464 |
| Felsnadel | `DG_Felsnadel` | bewegte Teile | 61.904 | 3.211 | 1.015 |
| Naturbogen | `DG_Felsbogen` | Wiegt sich im Wind | 67.414 | 5.194 | 753 |
| Große Felssäule | `DG_Felssaeule` | bewegte Teile | 139.918 | 5.927 | 1.489 |
| Hängende Zapfen | `DG_Tropfstein` | bewegte Teile | 54.915 | 2.146 | 496 |
| Stehende Zapfen | `DG_Stalagmit` | bewegte Teile | 40.515 | 2.129 | 466 |
| Bernsteinhort | `DG_Bernstein` | Funken steigen | 7.168 | 1.110 | 304 |
| Große Deckenzapfen | `DG_Deckenzapfen` | bewegte Teile | 62.023 | 2.050 | 513 |
| Glutader | `DG_Glutader` | bewegte Teile | 22.302 | 2.262 | 326 |
| Sternenhimmel | `DG_Sternenhimmel` | bewegte Teile | 2.362 | 1.672 | 394 |
| Lichtschacht | `DG_Lichtschacht` | bewegte Teile | 9.302 | 1.542 | 232 |
| Gestapelte Quader | `DG_Steinbloecke` | bewegte Teile | 17.140 | 3.079 | 1.048 |
| Höhlenwand | `DG_Hoehlenwand` | bewegte Teile | 124.434 | 5.951 | 1.332 |
| Tunnelportal | `DG_Tunnel` | Flammen flackern, Funken steigen | 100.997 | 5.900 | 1.503 |
| Knochenreste | `DG_Knochen` | bewegte Teile | 31.337 | 2.611 | 698 |
| Riesengerippe | `DG_Riesengerippe` | bewegte Teile | 98.258 | 6.014 | 1.515 |

### Karawanenlager

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Karawanenzelt | `DG_Zelt` | Stoff weht | 91.556 | 6.003 | 1.393 |
| Lagerfeuer | `DG_Lagerfeuer` | Flammen flackern, Funken steigen | 37.944 | 3.432 | 925 |
| Amphoren | `DG_Amphoren` | bewegte Teile | 40.956 | 2.798 | 1.082 |
| Teppich mit Teegeschirr | `DG_Teppich` | bewegte Teile | 22.168 | 1.896 | 550 |
| Handelskisten | `DG_Kisten` | Stoff weht | 142.864 | 5.937 | 1.211 |
| Papyrusbrunnen | `DG_Brunnen` | bewegte Teile | 41.010 | 5.938 | 1.420 |
| Handkarren | `DG_Handkarren` | bewegte Teile | 28.284 | 4.064 | 616 |
| Marktstand | `DG_Marktstand` | Stoff weht | 60.007 | 6.004 | 1.254 |
| Weglaterne | `DG_Laterne` | bewegte Teile | 7.436 | 1.080 | 530 |
| Lastkamel | `DG_Kamel` | Stoff weht | 91.445 | 6.100 | 1.527 |

### Leuchten und Geräte

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Wandfackel | `DG_Wandfackel` | Flammen flackern, Funken steigen | 12.016 | 1.918 | 370 |
| Feuerschale | `DG_Feuerschale` | Flammen flackern, Funken steigen | 32.474 | 3.684 | 680 |
| Öllampe | `DG_Oellampe` | Flammen flackern | 17.746 | 1.808 | 506 |
| Glutbecken | `DG_Glutbecken` | Flammen flackern, Funken steigen | 29.358 | 3.984 | 976 |
| Lotuslaterne | `DG_Lotuslaterne` | Funken steigen | 11.102 | 2.236 | 2.236 |
| Schlangenfackel | `DG_Schlangenfackel` | Flammen flackern, Funken steigen | 15.620 | 2.174 | 842 |
| Schreiberpult | `DG_Schreiberpult` | bewegte Teile | 22.328 | 3.914 | 1.144 |
| Sonnenkristall | `DG_Sonnenkristall` | bewegte Teile | 18.976 | 7.552 | 1.232 |
| Sonnenuhr | `DG_Sonnenuhr` | bewegte Teile | 13.757 | 4.775 | 774 |
| Sonnenzeichen | `DG_Sonnenzeichen` | bewegte Teile | 8.412 | 1.580 | 1.580 |
| Tempelgong | `DG_Gong` | bewegte Teile | 57.040 | 6.730 | 1.410 |

### Pyramide und Tempel

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Obelisk | `DG_Obelisk` | bewegte Teile | 15.506 | 7.990 | 1.516 |
| Papyrussäule | `DG_Saeule` | bewegte Teile | 10.874 | 1.624 | 1.624 |
| Umgestürzte Säule | `DG_SaeuleBruch` | bewegte Teile | 13.696 | 2.142 | 525 |
| Tempelwand mit Reliefs | `DG_Tempelwand` | Flammen flackern | 89.379 | 20.203 | 1.683 |
| Wandrelief mit Horusauge | `DG_Wandrelief` | bewegte Teile | 48.803 | 9.958 | 676 |
| Versiegelte Tür | `DG_Siegeltuer` | bewegte Teile | 29.060 | 6.846 | 1.033 |
| Tor des Pharaonengrabs | `DG_Grabtor` | bewegte Teile | 59.008 | 9.911 | 1.009 |
| Kolonnade mit Bannern | `DG_Kolonnade` | Stoff weht | 73.529 | 16.420 | 1.522 |
| Wandbanner | `DG_Banner` | Stoff weht | 3.296 | 491 | 213 |
| Sonnenstein | `DG_Sonnenstein` | bewegte Teile | 19.550 | 5.402 | 1.032 |
| Flügelsonne | `DG_Sonnenscheibe` | bewegte Teile | 25.732 | 1.138 | 1.138 |
| Thron des Pharaos | `DG_Thron` | bewegte Teile | 77.712 | 7.354 | 1.962 |
| Tempeltreppe | `DG_Treppe` | bewegte Teile | 32.682 | 5.770 | 1.468 |
| Tempelpylon | `DG_Pylon` | bewegte Teile | 130.892 | 30.711 | 1.998 |
| Stufenpyramide | `DG_Stufenpyramide` | Flammen flackern, Funken steigen | 165.016 | 24.752 | 868 |
| Hallensäule | `DG_Hallensaeule` | bewegte Teile | 34.478 | 4.308 | 4.308 |
| Sonnentor | `DG_Sonnentor` | bewegte Teile | 41.838 | 5.303 | 1.183 |
| Zwischenwand der Gruft | `DG_Zwischenwand` | – | 20.930 | 11.348 | 180 |
| Große Pyramide | `DG_Pyramide` | Flammen flackern, Funken steigen, Stoff weht | 691.032 | 103.287 | 18.734 |
| Begehbare Pyramide | `DG_PyramideKlein` | Flammen flackern | 251.668 | 30.955 | 7.321 |

### Magie und Mechanik

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Sonnenportal | `DG_Portal` | Funken steigen | 55.467 | 9.240 | 2.040 |
| Rotes Portal | `DG_Hoellenportal` | Funken steigen | 13.926 | 4.750 | 3.520 |
| Sonnenkreis | `DG_Sonnenkreis` | bewegte Teile | 8.124 | 2.376 | 1.473 |
| Einsturzboden | `DG_Einsturzboden` | bewegte Teile | 9.422 | 2.688 | 1.541 |

### Höhle

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Glühender Durchgang | `DG_Ankunft` | Flammen flackern, Funken steigen | 34.364 | 18.263 | 4.684 |

### Standbilder

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Sphinx | `DG_Sphinx` | bewegte Teile | 122.528 | 19.716 | 1.991 |
| Pharaonenkoloss | `DG_Kolossstatue` | Flammen flackern, Funken steigen | 135.657 | 18.139 | 2.725 |
| Anubiswächter | `DG_Anubis` | bewegte Teile | 53.618 | 6.808 | 6.808 |
| Falkenstatue | `DG_Horus` | bewegte Teile | 48.971 | 3.503 | 1.170 |
| Widdersphinx | `DG_Widdersphinx` | bewegte Teile | 66.782 | 8.256 | 1.046 |

### Fallen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Druckplatte | `DG_Druckplatte` | bewegte Teile | 11.192 | 2.618 | 702 |
| Speerfalle | `DG_Speerfalle` | bewegte Teile | 31.556 | 6.932 | 1.218 |
| Pfeilfalle | `DG_Pfeilfalle` | bewegte Teile | 53.804 | 10.054 | 1.181 |

### Schatz und Magie

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Pharaonenschatz | `DG_Schatzhaufen` | Funken steigen | 109.419 | 10.164 | 1.950 |
| Goldene Totenmaske | `DG_Goldmaske` | Funken steigen | 40.277 | 3.564 | 3.564 |
| Krummstab und Geißel | `DG_Insignien` | Funken steigen | 9.054 | 2.946 | 1.180 |
| Schwebendes Ankh | `DG_Ankh` | bewegte Teile | 14.954 | 3.214 | 592 |
| Skarabäus-Idol | `DG_Skarabaeus` | bewegte Teile | 46.110 | 5.358 | 5.358 |
| Schwebendes Horusauge | `DG_HorusAuge` | Funken steigen | 7.646 | 2.760 | 578 |
| Skarabäus-Schlüssel | `DG_Schluessel` | bewegte Teile | 8.924 | 2.984 | 598 |
| Salbgefäße | `DG_Salbgefaesse` | Funken steigen | 22.922 | 3.116 | 974 |
| Lotuskelch | `DG_Kelch` | Funken steigen | 13.502 | 2.038 | 2.038 |
| Schmuckständer | `DG_Schmuck` | bewegte Teile | 20.602 | 5.072 | 1.692 |
| Bastet-Statue | `DG_Bastet` | bewegte Teile | 35.193 | 3.501 | 3.501 |
| Sonnensiegel | `DG_Siegelstein` | bewegte Teile | 23.038 | 4.984 | 1.070 |
| Sternenuhr | `DG_Sternkarte` | bewegte Teile | 22.340 | 7.386 | 7.386 |
| Grabtruhe | `DG_Truhe` | bewegte Teile | 84.655 | 7.269 | 860 |

### Beute

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Zauberrolle der Pharaonen | `DG_Schriftrolle` | bewegte Teile | 11.718 | 1.291 | 682 |
| Lotostrank | `DG_Trank_Ganz` | bewegte Teile | 11.260 | 1.538 | 1.538 |
| Pharaonenmünze | `DG_Muenze` | bewegte Teile | 9.054 | 1.662 | 662 |
| Münzhäufchen | `DG_Muenzen` | Funken steigen | 15.762 | 2.387 | 1.109 |
| Fallenpfeil | `DG_Pfeil` | bewegte Teile | 1.552 | 316 | 274 |

