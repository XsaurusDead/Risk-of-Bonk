# Quizmos – die galaktische Quiz-Party (Browser)

Ein 3D-Brettspiel im Weltall für 1 bis 4 Spieler, mit **Quiz statt Minispielen**. Läuft im Browser auf PC und
Handy, ohne Installation, online mit Lobbys oder solo gegen Bots.

Man würfelt (1–10) und fliegt über das Brett, beim eigenen Zug in der **Ego-Perspektive**. Die Bretter haben
mehrere Ebenen (Krater, Turmspirale, Achterbahn über sich selbst, Trichter mit Lift, zwei Decks mit Rampen und
Rutschen). An Abzweigungen wählt man den Weg, manche Abkürzungen kosten Maut, und Weichen schalten jede Runde um. Man sammelt Münzen und kauft damit den **goldenen Planeten**. Der springt danach an
einen neuen Ort. Nach jeder Runde gibt es ein **Quiz mit 7 Fragen** aus einer ausgelosten Kategorie, und wer am
besten abschneidet, bekommt die meisten Münzen. Wer am Ende die meisten Planeten hat, gewinnt.

Reines JavaScript mit Three.js (aus `../vendor`), ohne Build-Schritt. Die Unreal-Engine-Version derselben Spielidee
liegt in [`../quizmos-unreal`](../quizmos-unreal/README.md).

## Starten

```bash
# im Repo-Hauptordner (nicht in quizmos/, weil ../vendor gebraucht wird)
python3 -m http.server 8000
```

Dann <http://localhost:8000/quizmos/> öffnen. Auf GitHub Pages liegt das Spiel nach dem Deploy (Push auf `main`)
unter `…/quizmos/`.

Testhilfen in der URL: `?speed=4` lässt alles schneller laufen, `?board=0..3` wählt das Brett vor.

## Online spielen

- **Online spielen → Lobby eröffnen:** Name und optional ein Passwort vergeben. Alle auf dem Online-Bildschirm sehen
  offene Lobbys **live**. Beitreten geht per Klick, per **Raum-Code** oder per **Einladungslink**
  (`?room=CODE`, Knopf „Link kopieren“).
- Mit einem Tipp auf einen freien Platz setzt man sich hin. Auf dem eigenen Platz wechselt ein Tipp die Figur. Der
  Host besetzt freie Plätze mit **Bots**, wählt Brett, Rundenzahl und Bot-Stärke und startet das Spiel.
- **Ausfälle:** Wer geht, wird durch einen Bot ersetzt und bekommt seinen Platz zurück, wenn er wieder beitritt.
  Verlässt der Host das Spiel, übernimmt der nächste Spieler mit dem aktuellen Spielstand. Lief gerade eine
  Quizfrage, kommt eine neue.
- Wer 45 Sekunden lang nichts entscheidet, bekommt automatisch die Standardwahl.

**Technik:** Supabase-Realtime-Broadcast-Kanäle, dasselbe öffentliche Projekt wie bei den anderen Spielen im Repo
(`js/config.js`). Es gibt keinen eigenen Spielserver: Der Host führt die Regeln aus (`js/engine.js`) und würfelt mit
`crypto.getRandomValues`. Die anderen schicken nur Wünsche (Auswahl, Antwort, Joker) und bekommen nach jedem Schritt
den Spielstand. Die richtige Antwort verlässt den Host erst bei der Auflösung, mitlesen ist also nicht möglich. Das
Passwort geht nur als gesalzener SHA-256-Hash über das Netz.

## Spielregeln

| Feld | Wirkung |
|---|---|
| 🔵 Sternenstaub | +3 Münzen (im Endspurt +6) |
| 🔴 Meteor | −3 Münzen (im Endspurt −6) |
| 🟢 Ereignis | Raketen-Boost, Spendengala, Weltraumschrott, Kometen-Lotterie, Robin Hood, der Planet flieht, Gravitationsanomalie, Meteoritenhagel, Wurmloch-Sturm, Preissturz/Inflation oder **Quiz-Blitz** (Bonusfrage nur für dich) |
| 🟠 Frachtkiste | ein zufälliger Gegenstand |
| 🟡 Komet | Glücks-Roulette |
| 🟣 Schwarzes Loch | Pech-Roulette (das Plasma-Schild schützt) |
| 🩷 Quiz-Duell | eine Frage gegen einen Gegner deiner Wahl, wer schneller richtig liegt, kassiert bis zu 5 Münzen |
| 🩵 Raumstation | Shop im Vorbeiflug, zählt nicht als Schritt |
| 🟪 Wurmloch | Teleport zum Partner-Wurmloch |

**Gegenstände (max. 3):** Doppel-Rakete, Hyperantrieb, Navi-Würfel, Traktorstrahl, Gravitations-Kralle, Warp-Tausch,
Plasma-Schild, Meteor-Falle, Sternen-Kompass sowie die Quiz-Joker 50:50-Chip und Genie-Serum.

**Quiz:** 7 Fragen, je 15 Sekunden. Eine richtige Antwort bringt 10 Punkte plus bis zu 5 Punkte fürs Tempo. Die
Plätze 1 bis 4 bekommen 10 / 6 / 3 / 1 Münzen, und wer alle 7 Fragen richtig hat, bekommt 5 Münzen extra. Nach der
Auflösung gibt es einen „Wusstest du?“-Fakt. Insgesamt gibt es **23 Kategorien mit fast 4000 Fragen**: 20 Kategorien
in `assets/data/questions.json` (handgeschriebene Fragen plus Fragen aus Faktentabellen, siehe unten) und drei, die
beim Laden erzeugt werden (`js/quizgen.js`: Rechenrakete, Zahlenrätsel, Uhr und Kalender). Der Host bevorzugt Fragen,
die auf seinem Gerät in früheren Partien noch nicht dran waren.

**Bretter:**

| Brett | Besonderheit | Brett-Ereignis |
|---|---|---|
| Mondbasis Selene | Kraterrand, Weg hinab durch den Krater, Spirale um das Observatorium und Himmelsbrücke zurück | Mondbeben (der Planet springt, Felder verwandeln sich) |
| Asteroidengürtel Ceres | Acht, die sich selbst überkreuzt, Kometenbogen gegen Maut, Weiche ins Trümmerfeld, zwei Wurmloch-Paare | Meteoritenschauer (5 blaue Felder werden rot) |
| Ereignishorizont | Ring um einen Gravitationstrichter, Weiche in die Spirale nach unten, Gravitationslift zurück, Mautbrücke | Raum-Zeit-Riss (Erster und Letzter tauschen die Plätze) |
| Sonnenschmiede Helios | Unter- und Oberdeck um eine Sonne, Rampen (eine mit Maut, eine hinter einer Weiche) und Rutschen | Sonneneruption (−5 Münzen auf Oberdeck, Rampen und Rutschen) |

**Maut:** Das erste Feld mancher Abkürzungen kostet Münzen (Tor mit Preisschild). **Weichen:** Sie fragen nicht,
sondern schicken alle in die gleiche Richtung (der Pfeil zeigt wohin) und schalten ab Runde 2 jede Runde um.

**Endspurt:** In den letzten 3 Runden zählen blaue und rote Felder doppelt. **Finale:** Bonus-Planeten gibt es
für Quiz-Genie, Münzmagnet und Sternenwanderer.

**Steuerung:** Maus oder Touch. Tastatur: Leertaste = Standardwahl, 1–9 = Auswahl, 1–4 / A–D = Antwort,
F = 50:50, G = Genie-Serum, M = Karte, Esc = Menü.

## Grafik und Sound

| Was | Woher | Lizenz |
|---|---|---|
| Spielfiguren (Astronautin, Alien, Roboter, Sternenqualle) und ihre Porträts (`assets/ui`), Felder, Observatorium, Mauttor, Weichensignal, Gravitationslift, Raumstation, Rakete, Kuppel, Satellitenschüssel, Felsbrocken, Frachtkiste, Mondinsel | in Blender gebaut: `tools/blender/build_assets.py`, mit `tools/pack-models.sh` (gltfpack/meshopt) komprimiert | CC0 |
| Nebel-Himmel (2×) und Planetenoberflächen (4×) | in Blender (Cycles) gerendert, ebenfalls `build_assets.py` | CC0 |
| Münze, Startflagge | Kenney *Starter Kit 3D Platformer* (`assets/models/kenney`) | CC0 |
| Raumschiffe (kreisen um jedes Brett) | Kenney *Space Kit 1.0* über [OpenGameArt](https://opengameart.org/content/space-kit), mit `tools/blender/import_kenney.py` nach GLB umgewandelt (`assets/models/kenney/space`) | CC0 |
| Straßen, Symbole, Würfel, Sterne, Sonne, Gravitationstrichter, Akkretionsscheibe, goldener Planet | prozedural in `js/scene.js` (Geometrie, Canvas, Shader) | – |
| Soundeffekte (Würfel, Münzen, Jingles, Fanfare …) | „400 Sounds Pack“ aus diesem Repo (`../assets/music/Sound effects`), nach MP3 umgewandelt | wie das Paket |
| Tick, Whoosh und Musik | synthetisiert mit `../quizmos-unreal/Tools/make_sounds.py` | CC0 |
| Schriften Fredoka und Nunito | Google Fonts, lokal in `assets/fonts` | SIL OFL 1.1 |

Modelle neu bauen (Blender 4.2+ oder das Python-Modul `bpy`):

```bash
pip install bpy            # oder: blender -b -P tools/blender/build_assets.py --
python quizmos/tools/blender/build_assets.py              # alles
python quizmos/tools/blender/build_assets.py --only robot --preview   # einzelnes Modell + Vorschaubild
sh quizmos/tools/pack-models.sh                           # danach komprimieren (braucht npx)
```

Materialien mit dem Namen `Accent` bzw. `AccentGlow` färbt das Spiel in der jeweiligen Spielerfarbe ein.

## Code

| Datei | Inhalt |
|---|---|
| `js/engine.js` | Spielregeln als fortsetzbare Schrittkette (läuft nur beim Host), dazu die Bots |
| `js/boards.js` | die vier Bretter (deterministische Geometrie, Wege, Abzweigungen, Entfernungen) |
| `js/data.js` | Felder, Gegenstände, Figuren, Farben |
| `js/session.js` | Lobby, Host-Schleife, Bots, Online-Nachrichten, Host-Wechsel, Wiederverbinden |
| `js/net.js` | Realtime-Kanäle, Raumverzeichnis, Passwort-Hash (wie bei Rauswurf) |
| `js/scene.js` | 3D-Szene: Bretter, Deko, Figuren, Kamera (Übersicht, Verfolger, Ego), Effekte |
| `js/main.js` | Bildschirme, HUD, Quiz-Overlay, Ereignis-Warteschlange |
| `js/audio.js` | Soundeffekte und Musik |
| `js/quizgen.js` | erzeugte Quiz-Kategorien (fester Seed, damit alle Mitspieler dieselben Fragen haben) |
| `tools/test-engine.mjs` | spielt hunderte Bot-Partien auf allen Brettern und prüft die Regeln (läuft beim Deploy) |
| `tools/check-boards.mjs` | prüft die Bretter: Abstände, Überschneidungen, Zusammenhang |
| `tools/questions/` | baut `assets/data/questions.json` aus `handwritten.json` und den Faktentabellen `data_*.py` |

```bash
node quizmos/tools/test-engine.mjs 400
node quizmos/tools/check-boards.mjs
python3 quizmos/tools/questions/build.py
```

Eigene Fragen kommen in `tools/questions/handwritten.json` (je Kategorie: `name`, `tagline`, `color`, `questions` mit
`q`, `a` mit 4 Antworten, die erste ist richtig, `d` = Schwierigkeit 1–3, `f` = optionaler Fakt) oder als Zeilen in
die Tabellen `tools/questions/data_*.py`; danach `build.py` laufen lassen.
