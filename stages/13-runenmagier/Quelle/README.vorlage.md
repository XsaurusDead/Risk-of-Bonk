# Runenmagier: Figuren, Gesichter und Blick

Die zehn spielbaren Magier und der Händler sind neu gebaut und schauen dich an, ohne zu schielen. Zum Paket gehören @ANZAHL@ Figuren mit zusammen @MIO@ Mio. Dreiecken in voller Fassung, @ANIMIERT@ davon bewegt.

![Katalog](Katalog.jpg)

Filme aus dem laufenden Spiel: `Bilder/film_haendler.mp4` und `Bilder/film_magier.mp4`. Alle 60 Skins: `Bilder/skins.jpg`.

## Vorher und nachher

@BILDER@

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

@SICHT@

Alle 60 Skins zweimal nacheinander angezogen: Der Speicher bleibt gleich.

## Geprüft

- Blick des Händlers aus acht Richtungen, von klein bis groß und von nah bis weit, dazu Puppe und Spiegelbild, auf PC und mit der Quest-Fassung.
- Drei Mitspieler in VR- und PC-Haltung: laufen, zaubern, fallen, wieder aufstehen.
- Beide Rückfälle mit fehlenden Dateien.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

@LISTE@
