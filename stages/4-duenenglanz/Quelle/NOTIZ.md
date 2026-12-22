# Notizen zum Bau von Dünenglanz (Stage 4)

## Wasserflächen (baut die Hauptsitzung zentral, hier nur Ufer, Seerosen, Schilf und Steine)
Alle Stellen beziehen sich auf den Stand vor diesem Umbau, `v2/js/world4.js` und `v2/js/layout4.js`.
| Fläche | Stelle | Maße | Höhe des Wasserspiegels |
|---|---|---|---|
| Oasensee | world4.js Zeile 131: `instantiate('SZ_Oasensee')`, Maßstab `(oasis.r + 0.5) / 10` in x und z, y unverändert; Zeile 132: Ersatz `CircleGeometry(oasis.r + 0.5, 48)` mit `waterMat` (ShaderMaterial, Zeilen 118–129, Uhr `waterMat.uniforms.t` in Zeile 227) | Kreis, Radius `L.oasis.r + 0.5`, `oasis.r` 9–12 m (layout4.js Zeile 82) | alter Baustein: `oasis.y + 0.08` + 0 (flache Kanten), Ersatzfläche `oasis.y + 0.25`; `oasis.y = -0.9` (layout4.js Zeile 83) |
| Quellbecken `SG_Oase` | Baustein aus `L.items` (layout4.js Zeile 364), ein Stück 8,5–10,5 m hinter dem Ufer | Kreis, Radius 2,71 m (Stoff `SG_Wasser`), dazu ein kleiner Zierring | 0,125 m über dem Fuß des Bausteins, folgt dem Hang (`LIEGT`) |
| Brunnen `SG_Brunnen` | Baustein aus `L.items` (layout4.js Zeile 364), ein Stück | Kreis, Radius 0,75 m (Stoff `SG_Wasser`) | 0,479 m über dem Fuß |

Weitere Wasserflächen gibt es in Ebene 4 nicht. Treibsand, Sandfälle und Sandwirbel sind kein Wasser und bleiben bei diesem Paket.
Dieses Paket baut keine Wasserfläche: der See behält im Spiel seine bisherige Fläche, neu ist nur der Baustein `Oasenufer` darum herum.
`Oase` und `Brunnen` tragen an der alten Stelle eine schlichte, ebene Scheibe im Stoff `DG_Wasser` (Platzhalter, am Stoffnamen zu erkennen).

## Entscheidungen
- Der Auftrag nennt den TombGuardian als Mini-Boss. Im Spiel ist er ein starker Gegner (120 Leben); der Mini-Boss am dritten Sonnenstein ist der SandGolem (440 Leben). Beide bekommen deshalb ein reichliches Budget, der Golem das größere.
- `GK_`-Bausteine setzt die Ebene nicht (siehe BESTAND.md), es gibt also keine eigene Fassung davon.

## Einbau

- `v2/js/duenenglanz.js` meldet das Paket über `hd.js` für Ebene 4 an: `DG_<Name>` tritt an die Stelle von `SG_<Name>` oder `SZ_<Name>`, Beute an die Stelle von `Zauberrolle`, `Muenze`, `Trank`. Layout, Kollision und Spielregeln sind unverändert.
- Das Sonnentor fährt im Spiel über denselben Weg wie der Clip „Open“ (`torweg`): erst ein Ruck, dann 5,6 m nach unten. So liegt es im selben Kit und braucht keinen eigenen Mischer.
- Den Oasensee (Wasser, Kois, Seerosen, Lotus) baut die Hauptsitzung mit `wasser.js`; aus diesem Paket kommt nur `DG_Oasenufer` mit Steinen, Schilf und Papyrus. Es steht auf `oasis.y + 0,16`. Solange im Spiel noch das alte `SZ_Oasensee` liegt, bleibt davon nur die Wasserfläche stehen, und das Ufer rückt auf `oasis.y + 0,08`.
- Sandboden und Höhlendecke bleiben die gemalten und gerechneten Netze der Karte; dazu kommt Feinstruktur (`DG_Boden`, `DG_Fels`, je mit Relief) über einen Zusatz im Shader. Die Decke ist jetzt glatt schattiert und hat Buckel (`deckenbuckel`), auf dem PC feiner unterteilt.
- Warnkreis und Pfeil aus einfachen Körpern standen nur als Ersatz im Code, falls ein Effekt fehlt; auch dafür gibt es jetzt Modelle (`DG_Warnkreis`, `DG_Pfeil`).
- Umschaltgrenzen je Batch stehen in `GRENZEN`; Innenräume schalten früher um als Bauten im Freien.
- Truhendeckel: `L.chestLid` zeigt auf `DG_Truhe_Teil0` (Drehpunkt 0 / 0,6 / −0,375). Goldschlüssel als Beute (`KeyGold`) gibt es nur in Ebene 1; hier wird keiner gebraucht.
- Felswände (`Hoehlenwand`) stehen am Hang so tief, dass auch die talseitige Kante im Sand steckt.
- Flammen, Glut und Sonnen leuchten im Spiel in ihren Eckfarben (`glutstoff` in `duenenglanz.js`). Mit einer einzigen Leuchtfarbe und den Lichtern der Feuer daneben liefen sie in der Tonkurve zu Creme aus. In den GLB-Dateien selbst steht dafür eine satt orange Leuchtfarbe (`stage.py`).
- `LAUF` in `level4.js` spielt die Laufclips schneller, damit die Füße weniger gleiten. Bei Mumie, Skorpion und kleinem Skarabäus bleibt ein Rest, weil das Spiel sie schneller bewegt, als sie schreiten können.

## Bauweise

- `entzerren.py`: Drehkörper und Rohre bekommen eine Kachelzahl, bei der die Spiegelkanten auf Ecken fallen; danach werden Dreiecke, deren Textur noch gestreckt ist, neu aufgetragen (ohne ein Dreieck mehr). Vorher waren an groben Stufen bis zu 100 Prozent der Fläche verschmiert, jetzt 0, außer an Blättern (Lotus, Papyrus, Wüstenbusch), wo die Längsfaser gewollt ist. Greift nur beim Bauen (`bauen.py` oder `ENTZERREN=1`).
- `QUEST_FEIN` in `wueste.py`: Bei diesen Modellen nimmt die Quest aus der Nähe die PC-Form, weil sonst Gesicht, Bemalung oder Zeichen verschwinden (Goldsarg, Goldmaske, Säulen, Anubis …). Alles andere ist auf der Quest gröber. `OHNE_FEIN=1` schaltet das zum Vergleich ab.
- Stoffe mit eigener Aufgabe haben eigene Namen (`DG_Sonne`, `DG_Flamme`, `DG_Glut`, `DG_Staub`, `DG_Strahl`, `DG_Wasser`), Gold bleibt im Atlas und leuchtet nie.
- Sandeffekte (`fx_kern.py`, `SAND`, `STAUB`) sind dunkler und wärmer als gemalt gedacht: Effekte bekommen im Spiel kein Licht und wirkten sonst weiß.
- Alle Sandverwehungen kommen aus `wehen` (`wueste.py`) und sinken am Rand unter den Boden.
- `eigenlicht.py`: Nach dem Bau der Kreaturen kommt ein schwacher Anteil der Farbe in ihr Leuchtbild (dunkle Stellen mehr, helle kaum). Im roten Licht von „Glutsand“ stand Kheret sonst als schwarzer Schattenriss in der Halle. Nur in den Spieldateien, `Modelle/Kreaturen/` ist unverändert.
- Eingegraben senkt das Spiel Kheret 5,5 m ab (vorher 4), weil die Sonnenscheibe bis 5,1 m hoch reicht und sonst aus dem Boden ragte.
- `liegen` (Sekunden bis zum Auflösen) steht je Figur in `LIEGEN` (`level4.js`); `view.js` liest den Wert in derselben Zeile wie bei Stage 2. Vorher löste sich jeder Körper nach 0,9 s auf und schnitt die Sterbeclips ab.
