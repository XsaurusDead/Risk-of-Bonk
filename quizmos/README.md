# Quizmos – die galaktische Quiz-Party

Ein 3D-Brettspiel im Stil einer Party-Spielreihe, aber im Weltall und mit **Quiz statt Minispielen**, gebaut in
**Unreal Engine 5 (C++)**. 1 bis 4 Spieler, online oder solo; freie Plätze übernehmen Bots.

Man würfelt, fliegt über das Brett (beim eigenen Zug in der **Ego-Perspektive**), wählt an Abzweigungen den Weg,
sammelt Münzen und kauft damit den **goldenen Planeten**. Der erscheint jedes Mal auf einem zufälligen Feld neu. Nach
jeder Runde kommt ein **Quiz mit 7 Fragen** aus einer zufällig ausgelosten Kategorie. Je besser du abschneidest, desto
mehr Münzen bekommst du. Wer am Ende die meisten goldenen Planeten hat, gewinnt.

---

## Schnellstart

**Voraussetzungen**
- Unreal Engine **5.5** (5.4 und 5.6 sollten auch gehen: Rechtsklick auf `Quizmos.uproject` → *Switch Unreal Engine version*)
- Windows: Visual Studio 2022 mit der Workload **„Spieleentwicklung mit C++“**
  (macOS: Xcode, Linux: der Clang aus dem UE-Toolchain-Paket)

**Erster Start**
1. Doppelklick auf `quizmos/Quizmos.uproject`.
2. Die Frage *„The following modules are missing or built with a different engine version … Would you like to rebuild
   them now?“* mit **Ja** beantworten. Der C++-Code wird kompiliert (das dauert beim ersten Mal ein paar Minuten).
3. Der Editor startet. Ein kleines Python-Skript (`Content/Python/init_unreal.py`) richtet einmalig alles ein, was
   nicht als Text in Git liegen kann: drei Materialien, die Soundeffekte samt Musik und die (leere) Map
   `/Game/Quizmos/Maps/Galaxy`. Im *Output Log* stehen dazu Zeilen mit `[Quizmos]`.
   Wenn die Map nicht gleich offen ist: *File → Open Level → Quizmos/Maps/Galaxy*.
4. **Play** drücken. Danach Name eingeben, Figur wählen und auf **Solo-Spiel** klicken, dann in der Lobby auf **Start!**.

Brett, Planeten, Sternenhimmel, Licht und alle Figuren baut der Code beim Start selbst auf. Du musst im Editor nichts
zusammenklicken.

**Mehrspieler im Editor testen:** Pfeil neben *Play* → *Number of Players* = 2–4, *Net Mode* = **Play As Listen
Server**. Alle Fenster landen direkt in derselben Lobby, und das Server-Fenster ist der Host.

> Falls beim Kompilieren ein Fehler auftaucht: Der Code wurde ohne Unreal Engine geschrieben und konnte deshalb nicht
> testweise gebaut werden. Schick einfach die Fehlermeldung aus Visual Studio oder dem Output Log, dann wird das sofort
> korrigiert.

---

## So wird gespielt

### Ablauf
1. **Intro:** Das Brett stellt sich vor, die Zugreihenfolge wird ausgelost und der goldene Planet erscheint.
2. **Runde:** Alle sind nacheinander dran. Du kannst einen Gegenstand einsetzen oder direkt **würfeln (1–10)**, danach
   fliegst du in der Ego-Perspektive über das Brett. An **Abzweigungen** wählst du links, rechts oder geradeaus. Dabei
   siehst du jeweils, wie weit es auf diesem Weg bis zum goldenen Planeten ist.
3. **Quiz:** Nach jeder Runde wird eine Kategorie ausgelost (Roulette), dann kommen **7 Fragen** mit je 15 Sekunden.
   Alle antworten gleichzeitig. Richtig gibt 10 Punkte plus bis zu 5 Bonuspunkte fürs Tempo.
   Wertung: **1. Platz 10 Münzen, 2. Platz 6, 3. Platz 3, 4. Platz 1**, für 7 von 7 richtigen Antworten gibt es 5 Münzen extra.
   Nach jeder Frage erscheint ein **„Wusstest du?“**-Fakt.
4. **Brett-Ereignis:** Je nach Brett passiert alle 3 bis 4 Runden etwas Großes (siehe unten).
5. **Endspurt:** In den letzten 3 Runden zählen blaue und rote Felder doppelt.
6. **Finale:** Es gibt drei Bonus-Planeten: **Quiz-Genie** (die meisten richtigen Antworten), **Münzmagnet** (die meisten
   gesammelten Münzen) und **Sternenwanderer** (die meisten gelaufenen Felder). Es gewinnt, wer die meisten Planeten
   hat, bei Gleichstand entscheiden die Münzen.

### Der goldene Planet
Sobald du über sein Feld fliegst oder darauf landest, kannst du ihn für **20 Münzen** kaufen. Danach springt er an
einen weit entfernten Ort. Ereignisse können den Preis senken (*Preissturz*) oder erhöhen (*Inflation*,
*Schwarzes Loch*).

### Felder
| Feld | Wirkung |
|---|---|
| **Sternenstaub** (blau, +3) | +3 Münzen |
| **Meteor** (rot, −3) | −3 Münzen |
| **Ereignis** (grün, ?) | Zufallsereignis: Raketen-Boost, Spendengala, Kometen-Lotterie, Robin Hood, der Planet flieht, Gravitationsanomalie (Plätze tauschen), Meteoritenhagel, Wurmloch-Sturm, Preissturz/Inflation – oder ein **Quiz-Blitz** (Bonusfrage nur für dich) |
| **Frachtkiste** (orange) | Ein zufälliger Gegenstand |
| **Komet** (gold) | Glücks-Roulette: +10 Münzen, seltener Gegenstand, Sprung direkt vor den Planeten, alle zahlen dir 3, +5 auf den nächsten Wurf |
| **Schwarzes Loch** (lila) | Pech-Roulette: −10 Münzen, Gegenstand weg, einmal aussetzen, an alle zahlen, Münztausch mit dem Ärmsten, selten sogar −1 Planet |
| **Quiz-Duell** (pink, VS) | Du forderst jemanden heraus: eine Frage, wer schneller richtig liegt, kassiert bis zu 5 Münzen |
| **Raumstation** (türkis, SHOP) | Wird im Vorbeiflug angesteuert und zählt nicht als Schritt. Dort kannst du Gegenstände kaufen |
| **Wurmloch** (violett) | Teleportiert dich zum Partner-Wurmloch |
| **Meteor-Falle** (rote Stacheln) | Von einem Spieler gelegt: Wer hier landet, zahlt ihm 10 Münzen |

### Gegenstände (max. 3)
| Gegenstand | Preis | Wirkung |
|---|---|---|
| Doppel-Rakete | 5 | 2 Würfel |
| Hyperantrieb | 10 | 3 Würfel |
| Navi-Würfel | 8 | Augenzahl selbst wählen (1–10). Das Spiel zeigt an, welche Zahl genau zum Planeten führt |
| Traktorstrahl | 8 | Einem Mitspieler bis zu 10 Münzen klauen |
| Gravitations-Kralle | 30 | Einem Mitspieler einen goldenen Planeten klauen |
| Warp-Tausch | 6 | Platz mit einem Mitspieler tauschen |
| Plasma-Schild | 7 | Passiv: blockt den nächsten Diebstahl bzw. Schaden (Traktorstrahl, Kralle, Falle, Schwarzes Loch, Meteoritenhagel, Sonneneruption) |
| 50:50-Chip | 4 | Im Quiz: zwei falsche Antworten verschwinden |
| Genie-Serum | 6 | Im Quiz: doppelte Punkte für den Rest des Quiz |
| Meteor-Falle | 5 | Falle aufs eigene Feld legen |
| Sternen-Kompass | 18 | Teleport direkt vor den goldenen Planeten |

### Die Spielbretter
| Brett | Besonderheit | Brett-Ereignis |
|---|---|---|
| **Mondbasis Selene** | Schwebende Mondinsel mit Kuppeln und Rakete; Kraterrand-Umweg und Basis-Korridor-Abkürzung mit zweiter Station | **Mondbeben** (alle 4 Runden): Der Planet springt, 6 Felder verwandeln sich |
| **Asteroidengürtel Ceres** | Felder auf schwebenden Felsbrocken, Kometenbrücke hoch über dem Gürtel, zwei Wurmloch-Paare | **Meteoritenschauer** (alle 3 Runden): 5 blaue Felder werden bis zum nächsten Schauer rot |
| **Ereignishorizont** | Zwei Ringe um ein Schwarzes Loch mit rotierender Akkretionsscheibe; der innere Ring ist riskanter und lukrativer | **Raum-Zeit-Riss** (alle 3 Runden): Erster und Letzter tauschen die Plätze |
| **Sonnenschmiede Helios** | Werft um eine kleine Sonne mit Protuberanzen; zwei schnelle Korona-Abkürzungen | **Sonneneruption** (alle 4 Runden): Wer auf einer Korona-Abkürzung steht, verliert 5 Münzen |

### Quiz-Kategorien (16 Kategorien, 224 Fragen)
Sternenkunde · Planet Erde · Tierisch verrückt · Zeitreise · Laborkittel · Körperwelten · Galaktische Küche ·
Erfinderwerkstatt · Sprachgewirr · Sportarena · Mythen und Legenden · Zahlenzauber · Pixel und Joystick · Kinogalaxie ·
Ohrwurm · Rekorde und Kurioses

Die Kategorien wiederholen sich erst, wenn einige andere dran waren, und einzelne Fragen erst, wenn eine Kategorie
aufgebraucht ist.

### Steuerung
| Taste | Funktion |
|---|---|
| Maus | Alle Buttons |
| **Leertaste / Enter** | Standardwahl (z. B. Würfeln, Planet kaufen) |
| **1–9, 0** | Auswahl in Entscheidungen (Abzweigung, Shop, Ziel …) |
| **1–4 oder A–D** | Quiz-Antwort |
| **F / G** | 50:50-Chip / Genie-Serum im Quiz |
| **M** | Kartenansicht (ganzes Brett von oben) |
| **Esc** | Menü (Weiterspielen / Karte / Hauptmenü) |

Wer 45 Sekunden lang nichts entscheidet, bekommt automatisch die Standardwahl. Verlässt jemand ein laufendes
Online-Spiel, übernimmt ein Bot dessen Figur mitsamt Münzen und Planeten.

---

## Online spielen

- **Online-Lobby hosten:** Der Host erstellt eine Lobby, alle anderen klicken auf **Online-Lobbys suchen** und treten
  bei. Freie Plätze werden beim Start mit Bots gefüllt (einstellbar: *Spieler gesamt* 2–4, *Bot-Stärke*, *Runden*).
- Standardmäßig ist das **Null-Subsystem** aktiv. Damit findet die Suche Lobbys **im lokalen Netzwerk**.
- **Per IP beitreten** geht immer, auch übers Internet: Der Host gibt **UDP-Port 7777** in seinem Router frei, und
  die anderen tragen seine öffentliche IP ein. In der Lobby wird die lokale IP des Hosts angezeigt.
- **Internet-Lobbys über Steam:** In `Quizmos.uproject` das Plugin `OnlineSubsystemSteam` auf `true` setzen und den
  auskommentierten Steam-Block in `Config/DefaultEngine.ini` einkommentieren (App-ID 480 ist Valves Test-App „Spacewar“).
  Steam muss dafür laufen, und das Spiel muss als Standalone bzw. gepackt gestartet werden, nicht im Editor-Viewport.

Das Spiel ist **server-autoritativ**: Würfel, Fragen, Antworten und Münzen entscheidet der Host. Die Clients schicken
nur ihre Eingaben.

---

## Eigene Fragen hinzufügen

Jede Kategorie ist eine JSON-Datei in `Content/Quizmos/Data/Questions/`. Eine neue Datei dort wird automatisch zu einer
neuen Kategorie:

```json
{
 "id": "weltraumtechnik",
 "name": "Weltraumtechnik",
 "tagline": "Raketen, Satelliten und Raumstationen",
 "color": "#FF7A00",
 "questions": [
  { "q": "Wie heißt die Internationale Raumstation abgekürzt?", "a": ["ISS", "IRS", "IRA", "SSI"], "d": 1, "f": "Sie umrundet die Erde etwa alle 90 Minuten." }
 ]
}
```

- `a`: genau **4 Antworten**, die **erste ist richtig** (die Reihenfolge wird im Spiel gemischt)
- `d`: Schwierigkeit 1–3 (Bots liegen bei schweren Fragen öfter daneben)
- `f`: optionaler Fun Fact nach der Auflösung
- Die Dateien werden beim Packen automatisch mitgenommen (`DirectoriesToAlwaysStageAsUFS`).

---

## Grafik aufwerten: Assets aus dem Internet

Damit das Projekt ohne Downloads sofort läuft, ist alles aus Unreal-Grundformen gebaut (Figuren, Raumstationen,
Planeten, Kometen …). Für schönere Modelle bieten sich diese kostenlosen Quellen an:

| Quelle | Was | Lizenz |
|---|---|---|
| [Kenney – Space Kit](https://kenney.nl/assets/space-kit) | Raumschiffe, Figuren, Gelände-Teile, Raketen (glTF/FBX/OBJ) | CC0 |
| [Kenney – Space Station Kit](https://kenney.nl/assets/space-station-kit) | Module für Raumstationen | CC0 |
| [Quaternius – Ultimate Space Kit](https://opengameart.org/content/ultimate-space-kit-by-quaternius) | Low-Poly-Weltraum-Assets | CC0 |
| [Fab](https://www.fab.com) (Epics Marktplatz) | Quixel-Megascans und regelmäßig kostenlose Pakete, z. B. Sci-Fi-Umgebungen und Weltraum-Hintergründe | Fab-Lizenz |

**Eigene Figuren einbauen, ganz ohne Code:** Importiere ein Modell als Static Mesh und speichere es als
`/Game/Quizmos/Characters/SM_Character0` (Astronautin), `SM_Character1` (Alien), `SM_Character2` (Roboter) oder
`SM_Character3` (Sternenqualle). Das Spiel nimmt es automatisch statt der eingebauten Figur, skaliert es auf 1,5 m und
stellt es auf das Feld. Für animierte Charaktere (Skeletal Meshes) wäre eine kleine Code-Erweiterung in `QZFigure.cpp`
nötig.

**Licht und Helligkeit** stehen in `AQZBoard::BuildEnvironment` (`QZBoard.cpp`): feste Belichtung (`AutoExposureBias`),
Sonne mit 3,2 Lux und ein bläuliches Fülllicht. Ist es auf deinem Bildschirm zu dunkel oder zu hell, passt du dort an.

---

## Projektaufbau

```
quizmos/
├── Quizmos.uproject
├── Config/                     Engine-, Spiel- und Online-Einstellungen
├── Content/
│   ├── Python/init_unreal.py   erzeugt Materialien, importiert Sounds, legt die Map an (beim Editor-Start)
│   └── Quizmos/Data/Questions/ die 16 Quiz-Kategorien als JSON
├── RawAssets/Audio/            WAV-Sounds (von Tools/make_sounds.py synthetisiert, frei verwendbar)
├── Tools/
│   ├── make_sounds.py          erzeugt alle Soundeffekte und den Musik-Loop neu
│   └── escape_source.py        hält den C++-Code ASCII-sauber (Umlaute in Strings → \uXXXX)
└── Source/Quizmos/
    ├── QZGameMode.*            Spielregeln (Server): Lobby, Züge, Felder, Gegenstände, Ereignisse, Quiz, Bots, Finale
    ├── QZGameState.*           alles, was die Clients anzeigen (repliziert)
    ├── QZPlayerState.*         Münzen, Planeten, Gegenstände, Quiz-Punkte, Statistiken
    ├── QZBoard.*               Brett und Umgebung (Licht, Sterne, Planeten, Felder, goldener Planet)
    ├── QZBoardLayouts.cpp      die vier Spielbretter (deterministisch auf Server und Clients)
    ├── QZFigure.*              Spielfiguren mit Lauf-, Teleport- und Jubel-Animation und 3D-Würfel
    ├── QZPlayerController.*    Kamera (Übersicht, Verfolger, Ego-Perspektive), Tasten, Server-RPCs
    ├── QZGameInstance.*        Profil und Online-Sessions (Hosten, Suchen, Beitreten)
    ├── QZQuizDatabase.*        lädt die JSON-Fragen
    ├── QZVisuals.*             Mesh-, Material- und Sound-Helfer
    ├── QZTypes.*               Enums, Strukturen, Daten zu Gegenständen und Feldern
    └── UI/QZHUDWidget.*        komplette Oberfläche in C++ (Menü, Lobby, Karten, Quiz, Ergebnis)
```

**Spiel packen:** *Platforms → Windows → Package Project*. Map, Materialien, Sounds und die Fragen werden über
`Config/DefaultGame.ini` automatisch mitgenommen.

**Texte im Code ändern:** Danach `python3 Tools/escape_source.py` ausführen. Das Skript wandelt Umlaute in
Escape-Sequenzen um, damit jeder Compiler sie gleich liest.
