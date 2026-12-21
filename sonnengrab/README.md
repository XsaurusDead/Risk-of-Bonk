# Sonnengrab · Wüsten-Paket für Runenwächter 2

**100 Modelle für die unterirdische Wüste, 10 animierte Kreaturen und 20 Angriffseffekte für Ebene 4 „Die versunkene Wüste“.** Alles ist neu und prozedural erzeugt, im facettierten Low-Poly-Stil von Raureif und den älteren Paketen. Alle 100 Modelle bewegen sich: Flammen flackern, Sand rieselt, Banner wehen, Sonnenscheiben und Skarabäen drehen sich, Weihrauch steigt auf. Dazu gibt es Kreaturen mit 5 bis 10 Clips, den Boss mit 6 eigenen Angriffs-Clips und den Sandgolem als Mini-Boss.

## Ansehen

- [Sonnengrab.html](Sonnengrab.html) ist die Galerie. Ziehen dreht, das Mausrad zoomt, die Pfeiltasten wechseln das Modell, die Clip-Knöpfe spielen die Animationen ab. Browser laden GLB-Dateien nicht direkt von der Festplatte. Starte deshalb im Paketordner `python3 -m http.server` und öffne `http://localhost:8000/Sonnengrab.html`. Three.js kommt von jsDelivr.
- Bilder: [Katalog](Katalog.png) aller 100 Modelle, [Gegner](Gegner.png) in ihren Posen und [Angriffe](Angriffe.png) als Momentaufnahmen.
- [manifest.json](manifest.json) enthält Namen, Maße, Dreiecke und Clips.

## Inhalt

| Ordner | Inhalt |
| --- | --- |
| `Modelle/SG_*.glb` | 100 Einzelmodelle, alle mit Clip `Idle` (12 s, nahtlos) |
| `v2/assets/sonnengrab.glb` | Sammel-Kit für `loadKit`: alle 100 Objekte mit Präfix `SG_`, in Grundpose, bewegte Teile mit `extras.bewegung`, `extras.drehpunkt` und `extras.mov` |
| `v2/assets/creatures/*.glb` | 10 Kreaturen im Format der WizardVR-Gegner |
| `v2/assets/spells/<id>/` | 20 Angriffseffekte im RuneFX-Format (GLB und JSON), spielbar mit dem vorhandenen `RunePlayer` |
| `v2/js/sonnengrab.js` | Datenmodul: Dateien, Looks für `registerLooks`, Effekte je Gegner und Ereignis, Bewegungstabelle, Lader |
| `Quelle/` | Python-Generatoren, `build.py` baut alles neu |

## Modelle

| Bereich | Modelle |
| --- | --- |
| Pyramide und Tempel (28) | Große Pyramide, Begehbare Pyramide, Stufenpyramide, Tempelpylon, Obelisk, Sphinx, Pharaonenkoloss, Lotussäule, Gestürzte Säule, Tempelwand, Säulengang, Tempeltreppe, Pharaonenthron, Sonnenstein, Geflügelte Sonne, Königsbanner, Götterrelief, Anubiswächter, Falkenstatue, Grabtor, Widdersphinx, Hallensäule, Einsturzboden, Rotes Portal, Glühender Durchgang, Pfeilwand, Rastendes Kamel, Gerippe des Sandwurms |
| Grabkammer (20) | Steinsarkophag, Goldener Sarg, Offener Sarkophag, Mumie auf der Bahre, Kanopenkrüge, Versiegelte Grabtür, Goldschrein, Totenbuch, Schriftrollen-Regal, Opfertisch, Räucherständer, Sonnenbarke, Uschebti-Kasten, Seelenwaage, Wandfackel, Feuerschale, Öllampen, Knochen mit Skarabäen, Druckplatte, Speerfalle |
| Höhle und Wüste (19) | Sanddüne, Sandhaufen, Sandfall, Treibsand, Höhlenfels, Felsbrocken, Hängender Tropfstein, Stalagmiten, Felssäule, Bernsteinkristalle, Lichtschacht, Felsbogen, Sandsteinnadel, Geröllhalde, Behauene Blöcke, Glutpilze, Sandteufel, Höhlenwand, Grabtunnel |
| Oase und Lager (16) | Dattelpalme, Junge Palme, Palmenhain, Oasenteich, Papyrusstauden, Dornbusch, Lotusbecken, Nomadenzelt, Lagerfeuer, Amphoren, Rastplatz, Kisten und Säcke, Ziehbrunnen, Handkarren, Händlerstand, Messinglaterne |
| Schatz und Magie (17) | Pharaonenschatz, Grabtruhe, Goldene Totenmaske, Krummstab und Geißel, Schwebendes Ankh, Skarabäus-Idol, Schwebendes Horusauge, Skarabäus-Schlüssel, Salbgefäße, Lotuskelch, Schmuckständer, Bastet-Statue, Sonnensiegel, Sonnenportal, Sonnenkreis, Sternenuhr, Tempelgong |

Die Modelle passen zu den Orten in `layout4.js`:
- **Die große Pyramide** (`SG_Pyramide`) ist begehbar und hat genau die Maße von `L.great`: Grundseite 60 m, Höhe 40 m, Tür 4,2 m breit. Der Eingangsgang führt bis zur Halle, die Innenwände stehen bei `hi = S/2 − 4 = 26`. Im Boden der Halle liegt das Loch bei (0, −4) mit 4,6 m Radius und einem 16 m tiefen Schacht. Außen tragen die Wände Steinlagen, Glyphenbänder, einen Goldmantel unter der Spitze, das Horusauge, ein Säulenportal mit zwei goldenen Pharaonen, Obelisken, die geflügelte Sonne und eine Rampe. Innen gibt es Glyphenbänder, 104 goldene Sterne an der Decke und 8 Wandfackeln. Bewegt sind die leuchtende Spitze, die Sonnenscheibe, die Feuerschalen und die Banner.
- **Die kleinen Pyramiden** (`SG_PyramideKlein`) für Relikt, Schatz und Gruft: gebaut für S = 24, H = 0,62 · S, Tür 3 m auf +Z, Innenwände bei `S/2 − 2,6`. Für andere Größen gleichmäßig mit `S/24` skalieren.
- **Säulenhalle**: 8 `SG_Hallensaeule` (16 m) im Kreis r = 15, `SG_Thron`, Statuen, `SG_Feuerschale`, drei `SG_Druckplatte` mit `SG_Pfeilfalle` im Gang.
- **Relikte**: `SG_Sonnenstein` ersetzt den Altar; geladen schickt er mit `reliktstrahl` einen Lichtstrahl nach oben.
- **Einsturz und Portal**: `SG_Einsturzboden` deckt das Loch ab (12 Platten, Radius 4,6), `SG_Hoellenportal` liegt unten im Schacht, `SG_Ankunft` ist der rot glühende Durchgang zur Lavaebene.
- **Die Höhle**: `SG_Felssaeule` (32 m) trägt die Decke, dazu Tropfsteine, Sandfälle, Lichtschächte, Felsbögen, Dünen und Treibsand.
- **POIs**: Karawane (Zelt, Kamel, Lagerfeuer, Marktstand, Kisten), Obelisken, Säulenhalle, Riesengerippe, Bernsteinkristalle, Treibsand, Sphinx und Widdersphinx, Oase mit Palmen und Brunnen.
- **Platzhalter in `world4.js`**: `_statue` → `SG_Kolossstatue`, `_sarkophag` → `SG_Sarkophag` / `SG_Goldsarg` / `SG_SarkophagOffen`, `_zelt` → `SG_Zelt`, `_obelisk` → `SG_Obelisk`, `_saeule_bruch` → `SG_SaeuleBruch`, `_sphinx` → `SG_Sphinx`, `_busch` → `SG_Wuestenbusch`, `_knochen` → `SG_Knochen`.

## Kreaturen

| Schlüssel | Name | Datei | Höhe | Dreiecke | Clips | Rolle |
| --- | --- | --- | --- | --- | --- | --- |
| `mumie` | Mumie | `MummyGuard.glb` | 1.98 m | 630 | Idle, Move, Attack, Rise, Hit, Death | Wankt langsam, schlägt mit Binden; kann aus dem Sarg steigen (Rise) |
| `sandskorpion` | Sandskorpion | `SandScorpion.glb` | 1.76 m | 964 | Idle, Move, Attack, Pinch, Emerge, Hit, Death | Springt an, sticht und kneift; bricht aus dem Sand (Emerge) |
| `wuestenkobra` | Wüstenkobra | `SandCobra.glb` | 2.25 m | 706 | Idle, Move, Attack, Bite, Hit, Death | Spuckt Gift im Bogen (w4gift), beißt aus der Nähe |
| `schakal` | Schakal | `DesertJackal.glb` | 1.51 m | 720 | Idle, Move, Walk, Gallop, Attack, Howl, Eating, Hit, Death | Schneller Rudeljäger mit Goldkragen, heult |
| `grabgeist` | Grabgeist | `TombWraith.glb` | 2.32 m | 750 | Idle, Move, Attack, Claw, Hit, Death | Schwebender Fluchgeist, schießt Flüche (w4fluch), kratzt |
| `grabwaechter` | Grabwächter | `TombGuardian.glb` | 2.5 m | 1068 | Idle, Move, Attack, Sweep, Block, Hit, Death | Anubis-Krieger mit Chepesch und Horus-Schild |
| `skarabaeus_klein` | Skarabäus | `SwarmScarab.glb` | 0.38 m | 954 | Idle, Move, Attack, Death, Hit | Schwarmkäfer, vom Boss gerufen |
| `sandgolem` | Sandgolem | `SandGolem.glb` | 3.89 m | 2036 | Idle, Move, Attack, Stomp, Roar, Hit, Death | Mini-Boss aus Sandstein mit Sonnenkern: Faust, Stampfen, Brüllen |
| `skarabaeus` | Kheret, der Skarabäuskönig | `ScarabKing.glb` | 6.34 m | 1994 | Idle, Move, Attack, Burrow, Volley, Whirl, Swarm, Roar, Hit, Death | Endgegner: Riesenkäfer mit Goldscheren, Krone und Sonnenscheibe |
| `fennek` | Fennek | `Fennec.glb` | 0.74 m | 612 | Idle, Move, Walk, Gallop, Attack, Eating, Hit, Death | Tier (Critter), läuft, frisst |

Das Format ist dasselbe wie bei den übrigen Gegnern:
- ein Skin-Mesh mit starren Gewichten;
- Material `Runes` mit Farbpalette (256 × 16) und Leuchttextur für Augen, Glyphen, Gift und den Sonnenkern;
- Vorderseite +Z, Füße auf y = 0. Der Grabgeist schwebt schon von selbst 0,2 m über dem Boden.

Die Pflicht-Clips `Idle`, `Move`, `Attack`, `Hit` und `Death` heißen wie bei den bisherigen Gegnern. Schakal und Fennek haben zusätzlich `Walk`, `Gallop` und `Eating` wie die Tiere aus Ebene 1.

Beim Boss folgen die Angriffs-Clips der Nummerierung aus `level4.js`: `attacks: ['Attack', 'Burrow', 'Volley', 'Whirl', 'Swarm', 'Roar']`, also 0 Scherenhieb, 1 Eingraben und Hervorbrechen, 2 Giftsalve, 3 Sandwirbel, 4 Skarabäenschwarm und 5 Brüllen beim Phasenwechsel (66 % und 33 %). Mit `s: 0.8` passt er zum Radius 1,8 aus `level4.js`.

## Angriffe

| ID | Name | Nutzer | Phasen | Einsatz |
| --- | --- | --- | --- | --- |
| `mumienhieb` | Mumienhieb | MummyGuard | impact 0.6 s | Schlag der Mumie: Binden peitschen, Grabstaub wirbelt (impact). |
| `skorpionstich` | Skorpionstich | SandScorpion | impact 0.5 s | Giftstich des Sandskorpions: grüner Spritzer und Tropfen (impact). |
| `kobragift` | Kobragift | SandCobra | cast 0.45 s, flight 0.5 s, impact 1.2 s | Gespuckter Giftklumpen der Wüstenkobra (Bogenflug, Projektil w4gift): Aufladen im Maul (cast), Flug (flight), Lache am Boden (impact). |
| `schakalbiss` | Schakalbiss | DesertJackal | impact 0.45 s | Biss des Schakals: zwei goldene Sicheln schnappen zu (impact). |
| `grabfluch` | Grabfluch | TombWraith | cast 0.55 s, flight 0.6 s, impact 0.6 s | Fluchgeschoss des Grabgeists (gerade, Projektil w4fluch): violette Glyphen sammeln sich (cast), Totenkopf-Irrlicht fliegt (flight), Fluchring beim Treffer (impact). |
| `chepesch` | Chepesch-Hieb | TombGuardian | cast 0.45 s, area 0.55 s, impact 0.45 s | Sichelschwert des Grabwächters: goldene Hiebsichel (cast, Clip Attack), Rundhieb (area, Clip Sweep), Funken (impact). |
| `golemfaust` | Golemfaust | SandGolem | impact 0.8 s | Faustschlag des Sandgolems: Sandexplosion mit Brocken (impact). |
| `golemstampf` | Sandstampfen | SandGolem | area 1.2 s, impact 0.7 s | Stampfen des Sandgolems: Schockwelle mit aufbrechenden Sandsteinzacken (area, Radius 1) und Staub (impact). |
| `kaeferbiss` | Käferbiss | SwarmScarab | impact 0.35 s | Biss eines Schwarmskarabäus: kleine türkise Funken (impact, klein). |
| `scherenhieb` | Scherenhieb | ScarabKing | area 0.7 s, impact 0.55 s | Scherenhieb des Skarabäuskönigs (Angriff 0): zwei goldene Scheren schnappen über den Boden (area, Radius 1 vor dem Boss) mit Treffer (impact). |
| `eingraben` | Eingraben | ScarabKing | area 1.4 s, impact 1.0 s | Eingraben und Hervorbrechen (Angriff 1): Sandstrudel, wo Kheret versinkt (area, Radius 1), und Ausbruch mit Sandfontäne, wo er auftaucht (impact). |
| `giftsalve` | Giftsalve | ScarabKing | cast 0.7 s, flight 0.5 s, impact 1.0 s | Giftsalve (Angriff 2): grünes Glühen im Maul (cast), mehrere Giftkugeln im Fächer (flight), grüne Lache (impact). |
| `sandwirbel` | Sandwirbel | ScarabKing | area 1.6 s | Sandwirbel (Angriff 3): kreisender Sandsturm um Kheret (area, Radius 1, Höhe 2,5). |
| `kaeferschwarm` | Skarabäenschwarm | ScarabKing | flight 0.8 s, area 1.6 s | Skarabäenschwarm (Angriff 4): eine Wolke surrender Käfer fliegt nach -Z (flight) und fällt über das Ziel her (area, Radius 1). |
| `sandregen` | Sandregen | ScarabKing | area 1.2 s, flight 0.5 s, impact 0.8 s | Phase 2 (66 %): Sand und Brocken fallen von der Höhlendecke. Warnkreis am Boden (area), fallender Sandklumpen (flight, nach unten ausrichten), Aufprall (impact). |
| `totenruf` | Totenruf | ScarabKing | area 1.8 s | Phase 3 (33 %, „Kheret ruft die Toten!“): ein Kreis aus violetten Glyphen bricht auf, Geisterlicht steigt (area, Radius 1, einmalig). Auch für das Erscheinen der gerufenen Mumien. |
| `sandbann` | Sandbann | alle | area 1.0 s | Warnkreis für Flächenangriffe der Wüste (Radius 1): Sandglyphen kreisen, der Innenring zieht sich zusammen. Mit der Ansagezeit als life abspielen. |
| `pfeilfalle` | Pfeilfalle | Falle | flight 0.4 s, impact 0.4 s | Pfeil aus der Pfeilwand im Eingangsgang (flight nach -Z) mit Einschlag (impact). Für fx f4pfeil. |
| `reliktstrahl` | Reliktstrahl | SG_Sonnenstein | area 2.0 s, beam 0.6 s | Aufgeladener Sonnenstein: Lichtsäule nach oben durch die Pyramidenspitze (beam entlang +Y, Länge 1, mit at/to spannen) und Ladekreis am Altar (area, Radius 1, 16 s laden). |
| `einsturz` | Bodeneinsturz | SG_Einsturzboden | impact 2.0 s | Der Hallenboden bricht ein (Radius 1 = Lochrand, im Spiel auf 4,6 skalieren): Staubwolke, fallende Brocken, rote Glut von unten (impact, 2 s). |

Der Aufbau folgt dem RuneFX-Paket:
- je Phase ein Tor-Knoten `gate_<phase>` mit Gelenken `<phase>_<i>` und einem Skin-Mesh;
- die Materialien `Core` (deckend) und `Glow` (additiv);
- Vertexfarben mit Alpha.

Geschosse zeigen nach -Z, der Schweif nach +Z. Flächen haben 1 m Radius und werden mit `scale: [r, 1, r]` auf den Angriff gebracht. Der Reliktstrahl läuft 1 m entlang +Y. Nach `preloadRunes(DESERT_FX_IDS)` spielt zum Beispiel `runePlayer.play('kobragift', 'flight', { at, dir })` das Giftgeschoss ab. `DESERT_EVENT_FX` in `sonnengrab.js` schlägt zu jedem `fx`- und `obj`-Ereignis aus `level4.js` (`f4ring`, `f4sand`, `f4wirbel`, `f4pfeil`, `w4relikt`, `w4einsturz`) einen Effekt vor. Alle IDs sind neu und überschneiden sich nicht mit den vorhandenen Zaubern oder mit Raureif.

## Einbau

Das Paket ändert keine Spieldateien. An der Ebene selbst (`layout4.js`, `world4.js`, `level4.js`) wird gerade in einer eigenen Sitzung gearbeitet. So bindest du das Paket dort ein:

1. Kopiere `v2/assets/sonnengrab.glb`, `v2/assets/creatures/*.glb`, die 20 Ordner aus `v2/assets/spells/` und `v2/js/sonnengrab.js` unter denselben Pfaden in die Arbeitskopie. Alle Namen sind neu, es wird nichts überschrieben.
2. In `level4.js` ersetzt `DESERT_FILES` die Platzhalter in `FILES`, und `registerLooks(DESERT_LOOKS)` ersetzt die Looks. Die Figuren sind schon farbig, `TINT` entfällt für sie. `load()` lädt alles mit `await loadDesert({ loadCreature, loadKit }, preloadRunes)`. Werte, KI und Schaden der Gegner legt die Ebene selbst fest.
3. Bausteine setzt du im Weltaufbau mit `instantiate('SG_Obelisk')` oder `StaticBatch.add(...)`. Bewegte Teile heißen `SG_<Name>_Teil<i>` und tragen im Kit `extras.bewegung` (`starr`, `flackern`, `wind`, `fahne`, `dampf`, `funken`, `tropfen`, `schimmern`, `blaettern`), `extras.drehpunkt` und neu `extras.mov`. `mov` hat dasselbe Format wie die Einträge der `MOV`-Tabelle in `rfmove.js`. `Object.assign(MOV, desertMov(kit))` übernimmt also alle Wüsten-Bewegungen, ohne sie aus Clips herauszurechnen. Die Einzel-GLBs enthalten dieselben Bewegungen als glTF-Clip `Idle` für einen `AnimationMixer`.
4. Die Wände der begehbaren Pyramiden liegen auf den Maßen von `L.great` und der kleinen Pyramiden in `layout4.js`, die Kollision von dort passt also. Bitte im Spiel einmal ablaufen, vor allem Tür und Gang. Den Einsturzboden blendest du bei `w4einsturz` aus oder lässt seine 12 Platten fallen. Der 16 m tiefe Schacht darunter ist schon Teil der Pyramide, `SG_Hoellenportal` setzt du auf seinen Grund.

## Maße und Materialien

Alle Modelle sind in Metern angelegt, Y oben, Vorderseite +Z, Ursprung unten mittig. Ausnahmen:
- `SG_Tropfstein` hängt am oberen Ursprung;
- `SG_Wandfackel`, `SG_Sonnenscheibe` und `SG_Wandrelief` sitzen an der Wand;
- `SG_Speerfalle` versenkt ihre Spitzen 0,5 m im Boden;
- die große Pyramide reicht mit dem Schacht 16 m unter den Boden.

Es gibt zehn gemeinsame Materialien: `SG_Stein`, `SG_Sand`, `SG_Gold`, `SG_Lapis`, `SG_Flamme`, `SG_Skarabaeus`, `SG_Sonne`, `SG_Wasser`, `SG_Hoellenglut` und `SG_Lichtstrahl` (durchscheinend). Flamme, Skarabäus, Sonne, Höllenglut und Lichtstrahl leuchten, Gold, Lapis und Wasser schimmern schwach. Die Farben stehen als Vertexfarben in den Modellen, Texturen haben nur die Kreaturen.

Das Kit hat zusammen 99.921 Dreiecke. Die große Pyramide allein hat etwa 25.000, weil sie innen und außen voll geschmückt und begehbar ist. Die meisten anderen Modelle bleiben unter 1.500.

## Prüfung

- Alle 131 GLB-Dateien sind mit dem Khronos glTF Validator geprüft: keine Fehler und keine Warnungen.
- Alles lädt mit dem Three.js-Loader auf den Ladewegen des Spiels:
  - das Kit wie bei `loadKit` mit 100 Bausteinen, 208 bewegte Teile mit gültigem `extras.mov`;
  - alle 100 Idle-Clips;
  - alle Kreaturen wie bei `loadCreature` und `spawnCreature`, mit jedem Clip;
  - alle Effekte, registriert und abgespielt über das originale `rune-player.js` (36 Phasen).
- Noch nicht getestet: im laufenden Spiel, auf der Quest und im Mehrspielerbetrieb.

## Neu bauen

`python3 Quelle/build.py` erzeugt alle Modelle, Kreaturen, Effekte und das Manifest neu (Python 3.10+, numpy, Pillow). `python3 Quelle/readme.py` schreibt danach diese Datei.

Die Modelle stehen nach Gruppen in `m_tempel.py`, `m_grab.py`, `m_hoehle.py`, `m_oase.py`, `m_schatz.py` und `m_wueste4.py`, die begehbaren Pyramiden in `walkin.py`, die Kreaturen in `m_gegner.py` und die Effekte in `m_angriffe.py`. Der GLB-Schreiber (`gltf.py`) und die Geometrie (`geo.py`) brauchen nur numpy.
