# Runenmagier: Figuren, Gesichter und Blick

Die zehn spielbaren Magier und der Händler sind neu gebaut und schauen dich an, ohne zu schielen. Zum Paket gehören 11 Figuren mit zusammen 1,9 Mio. Dreiecken in voller Fassung, 11 davon bewegt.

![Katalog](Katalog.jpg)

Filme aus dem laufenden Spiel: `Bilder/film_haendler.mp4` und `Bilder/film_magier.mp4`. Alle 60 Skins: `Bilder/skins.jpg`.

## Vorher und nachher

| vorher | nachher |
| --- | --- |
| ![Gesicht des Händlers vorher](Bilder/gesicht_vorher.jpg) | ![Gesicht des Händlers nachher](Bilder/gesicht_nachher.jpg) |
| ![Fünf Magier am Globus vorher](Bilder/magier_vorher.jpg) | ![Fünf Magier am Globus nachher](Bilder/magier_nachher.jpg) |

## Blick und Gesicht

- **Kein Schielen mehr:** Beide Augen zielen auf denselben Punkt und drehen sich dabei höchstens 1,6° nach innen. Gemessen beim Händler aus acht Richtungen: Jedes Auge trifft dich auf 0,6° bis 4,5° genau.
- **Natürlich:** Zuerst schauen die Augen, dann folgt der Kopf. Dazu kleine Blicksprünge, Blinzeln alle 2 bis 6 Sekunden und Lider, die mit dem Blick mitgehen.
- **Grenzen:** Stehst du hinter einer Figur, verdreht sie nicht die Augen, sondern schaut wieder nach vorn.
- **Wer dich anschaut:** Händler, Puppe und Spiegelbild im Schloss und alle Mitspieler.

## Figuren

- **Magier:** eigene Gesichter, Frisuren, Hüte, Kronen, Geweihe, Flossen, bestickte Gewänder, Umhang, Stab und ein schwebendes Zauberding. Umhang, Rock, Zöpfe und Schweif schwingen nach.
- **60 Skins:** eigene Farben und eigenes Leuchten. Ab dem zweiten Skin kommt eigener Schmuck dazu (Federn, Blätter, Flügel, Kristalle, Heiligenschein).
- **Bewegungen:** Stehen, Gehen, Laufen, Zaubern, Winken, Jubeln, Umfallen und Nicken oder Reden. Fällt ein Mitspieler, kippt die Figur nicht mehr steif um.
- **Händler Mirko:** begrüßt dich, zeigt auf seine Ware, lacht und wirft eine Münze. Nach einem Kauf freut er sich.

## Inhalt

- `v2/js/blick.js` (neu): Blick, Blinzeln und Kopfdrehung für jede Figur.
- `v2/js/haendler.js` (neu): Händler Mirko.
- `v2/js/mages.js`, `hub.js`, `hubui.js`, `main.js`, `vorrat.js`: Anschluss daran.
- `v2/assets/magier/`: 11 Figuren in je zwei Fassungen (PC und `_mobil` für die Quest) und die Farbbilder der Skins. Geladen wird nur, was gerade zu sehen ist.
- `Modelle/Kreaturen/`: alle Figuren einzeln in voller Fassung.
- `Quelle/`: baut Figuren, Bewegungen und Verzeichnis.

## Einbauen

Der Patch setzt auf dem Paket Weltenkarte auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse, Endboss, Sternenwerk, Weltenkarte).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ist schon neu erzeugt. Nur wenn du seitdem andere Modelle ergänzt hast, `node tools/vorladen.cjs` noch einmal laufen lassen.

- **Spielstände bleiben gültig.** Die gespeicherten Skin-Pfade (`assets/mages/…`) ordnet `mages.js` den neuen Dateien zu.
- **`assets/mages/` bitte behalten:** Fehlt eine neue Datei, erscheint das alte Modell. Das ist geprüft.
- **Figuren nicht mit gltf-transform bearbeiten.** Blick und Skins suchen Knochen und Stoffe über ihre Namen.
- **Eigene NPCs mit Blick:** `new Blick(modell, {kopf})`, dann je Bild `vor()`, Mischer, `merke()`, `nach(dt, ziel)`. Das Modell braucht die Knochen `Head`, `Auge1`, `Auge-1`, `Lid1`, `Lid-1`.

## Gemessen

Dreiecke und Zeichenaufrufe beim selben Blick, vorher und nachher auf dem PC, daneben die Quest-Fassung.

| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |
| --- | --- | --- | --- | --- | --- | --- |
| Vor dem Händler | 276.388 | 79 | 371.415 | 69 | 101.006 | 69 |
| Zauberladen | 332.911 | 81 | 427.938 | 71 | 112.384 | 71 |
| Fünf Magier am Globus | 531.571 | 123 | 811.820 | 119 | 236.396 | 116 |

Alle 60 Skins zweimal nacheinander angezogen: Der Speicher bleibt gleich.

## Geprüft

- Blick des Händlers aus acht Richtungen, von klein bis groß und von nah bis weit, dazu Puppe und Spiegelbild, auf PC und mit der Quest-Fassung.
- Drei Mitspieler in VR- und PC-Haltung: laufen, zaubern, fallen, wieder aufstehen.
- Beide Rückfälle mit fehlenden Dateien.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

### Magier

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Aldren, der Sternenmagier | `Aldren` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 197.307 | 45.999 | 12.500 |
| Kael, der Glutrufer | `Kael` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 186.272 | 46.569 | 12.500 |
| Niva, die Frostweberin | `Niva` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 170.620 | 42.659 | 12.500 |
| Sylva, die Waldhüterin | `Sylva` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 171.306 | 42.827 | 12.500 |
| Vesper, die Mondhexe | `Vesper` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 180.365 | 45.095 | 12.500 |
| Naia, die Flutsängerin | `Naia` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 176.144 | 44.037 | 12.500 |
| Brann, der Runenschmied | `Brann` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 183.291 | 45.825 | 12.500 |
| Tiko, der Glücksfuchs | `Tiko` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 162.501 | 40.626 | 12.499 |
| Corvin, der Rabengelehrte | `Corvin` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 166.481 | 41.622 | 12.500 |
| Orin, der Sonnenpriester | `Orin` | Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen | 167.615 | 41.905 | 12.499 |

### Händler

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Mirko, der fahrende Händler | `Haendler` | Idle, Winken, Reden, Nicken, Zeigen, Lachen, Muenzwurf | 183.141 | 45.786 | 12.499 |

