# Dünenglanz · Ebene 4 in High Poly

Ersatz für jedes Modell in der Versunkenen Wüste von Runenwächter 2 (`v2/`): Pyramiden mit Gruft und Thronhalle, Tempel, Standbilder, Grabbeigaben, Leuchten, Fallen, Truhe und Beute, Palmen und Oasenufer, Höhlenschmuck, Tiere, Gegner und Kheret, der Skarabäuskönig, dazu 20 Angriffseffekte. @ANZAHL@ Modelle, davon @ANIMIERT@ mit Bewegung, zusammen @MIO@ Mio. Dreiecke.

![Katalog](Katalog.jpg)

@BILDER@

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

@SICHT@

## Alle Modelle

@LISTE@
