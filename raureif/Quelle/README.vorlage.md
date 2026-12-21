# Raureif · Frost-Paket für Runenwächter 2

**100 Modelle für die Eisebene, 8 animierte Kreaturen und 17 Angriffseffekte für Ebene 3 „Das Frostschloss“.** Alles ist neu und prozedural erzeugt, im facettierten Low-Poly-Stil der bisherigen Pakete. {NANIM} der 100 Modelle haben einen `Idle`-Clip (∿). Die Kreaturen haben je 5 bis 11 Clips, der Endgegner allein 11, darunter 7 eigene Angriffs-Clips.

## Ansehen

- [Raureif.html](Raureif.html) ist die Galerie. Ziehen dreht, das Mausrad zoomt, die Pfeiltasten wechseln das Modell, die Clip-Knöpfe spielen die Animationen ab. Browser laden GLB-Dateien nicht direkt von der Festplatte. Starte deshalb im Paketordner `python3 -m http.server` und öffne `http://localhost:8000/Raureif.html`. Three.js kommt von jsDelivr.
- Bilder: [Katalog](Katalog.png) aller 100 Modelle, [Gegner](Gegner.png) in ihren Posen und [Angriffe](Angriffe.png) als Momentaufnahmen.
- [manifest.json](manifest.json) enthält Namen, Maße, Dreiecke und Clips.

## Inhalt

| Ordner | Inhalt |
| --- | --- |
| `Modelle/RF_*.glb` | 100 Einzelmodelle, die bewegten mit Clip `Idle` (Drehpunkte, Morph-Wellen) |
| `v2/assets/raureif.glb` | Sammel-Kit für `loadKit`: alle 100 Objekte mit Präfix `RF_`, am selben Ursprung und in Grundpose |
| `v2/assets/creatures/*.glb` | 8 Kreaturen im Format der WizardVR-Gegner |
| `v2/assets/spells/<id>/` | 17 Angriffseffekte im RuneFX-Format (GLB und JSON), spielbar mit dem vorhandenen `RunePlayer` |
| `v2/js/raureif.js` | Datenmodul: Dateien, Looks für `registerLooks` und Effekte je Gegner |
| `Quelle/` | Python-Generatoren, `build.py` baut alles neu |

## Modelle

| Bereich | Modelle (∿ = mit Idle-Clip) |
| --- | --- |
{MODTAB}

Die Gruppen passen zu den Orten in `layout3.js`:
- das Schloss mit Ringmauer, Tor, Bergfried, Thron, vier Hofsäulen und der Prunktreppe mit Balustrade und Goldkandelabern wie im Referenzbild;
- die drei Frostsiegel;
- der gefrorene See mit Schollen und dünnem Eis;
- die Gletscherspalte mit Eisbrücke;
- die Eishöhle mit Zapfen, der Kristallgarten und die Ruine;
- das Expeditionslager mit heilendem Lagerfeuer;
- die heiße Quelle und die Eisgeysire;
- das Riesenskelett und der Steinkreis.

## Kreaturen

| Schlüssel | Name | Datei | Höhe | Dreiecke | Clips | Rolle |
| --- | --- | --- | --- | --- | --- | --- |
{CT}

Das Format ist dasselbe wie bei den übrigen Gegnern:
- ein Skin-Mesh mit starren Gewichten;
- Material `Runes` mit Farbpalette (256 × 16) und Leuchttextur für Augen, Runen und den Herzkristall;
- Vorderseite +Z, Füße auf y = 0.

Die Pflicht-Clips `Idle`, `Move` und `Attack` heißen wie bei den bisherigen Gegnern. Der Polarfuchs folgt den Tieren aus Ebene 1 (`Walk`, `Gallop`, `Eating`, `Death`). Beim Koloss folgen die Angriffs-Clips der Nummerierung des Lavabosses: `attacks: ['Attack', 'Leap', 'Volley', 'Cast', 'Breath', 'Slam', 'Roar']`.

## Angriffe

| ID | Name | Gegner | Phasen | Einsatz |
| --- | --- | --- | --- | --- |
{FT}

Der Aufbau folgt dem RuneFX-Paket:
- je Phase ein Tor-Knoten `gate_<phase>` mit Gelenken `<phase>_<i>` und einem Skin-Mesh;
- die Materialien `Core` (deckend) und `Glow` (additiv);
- Vertexfarben mit Alpha.

Geschosse zeigen nach -Z, der Schweif nach +Z. Flächen haben 1 m Radius und werden mit `scale: [r, 1, r]` auf den Angriff gebracht. Frostatem, Geisterhauch und Eisdornen laufen 1 m entlang -Z. Nach `preloadRunes(FROST_FX_IDS)` spielt zum Beispiel `runePlayer.play('frostfunke', 'flight', { at, dir })` das Geschoss ab.

## Einbau

Das Paket ändert keine Spieldateien. An der Ebene selbst (`layout3.js`, `world3.js`, `level3.js`) wird gerade in einer eigenen Sitzung gearbeitet. So bindest du das Paket dort ein:

1. Kopiere `v2/assets/raureif.glb`, `v2/assets/creatures/*.glb`, die 17 Ordner aus `v2/assets/spells/` und `v2/js/raureif.js` unter denselben Pfaden in die Arbeitskopie. Alle Namen sind neu, es wird nichts überschrieben.
2. In `level3.js` lädt `load()` die Kreaturen, das Kit und die Effekte mit `await loadFrost({ loadCreature, loadKit }, preloadRunes)` aus `raureif.js`. In `register()` übernimmt `registerLooks(FROST_LOOKS)` die Looks. Werte, KI und Schaden der Gegner legt die Ebene selbst fest.
3. Bausteine setzt du im Weltaufbau mit `instantiate('RF_Bergfried')` oder `StaticBatch.add(...)`. Bewegliche Teile tragen im Kit `extras.bewegung` (`drehen`, `pendeln`, `flackern`, `fahne`, `wind` usw.) und `extras.drehpunkt`. Die Einzel-GLBs enthalten dieselben Bewegungen als glTF-Clip `Idle` für einen `AnimationMixer`.
4. Der Frost-Shader in `assets.js` legt zusätzlich Schnee auf die Oberseiten, die Modelle haben aber schon eigene Schneehauben. Wirkt es zu weiß, senkst du für das Kit-Material `RF_Schnee` die Stärke über `userData.frost`.

## Maße und Materialien

Alle Modelle sind in Metern angelegt, Y oben, Vorderseite +Z, Ursprung unten mittig. Ausnahmen: Eiszapfen, Kronleuchter und Kette hängen am oberen Ursprung, Frostfackel und Frostrad sitzen an der Wand.

Es gibt sieben gemeinsame Materialien: `RF_Fels`, `RF_Eis`, `RF_Schnee`, `RF_Runen` (leuchtend), `RF_Flamme` (leuchtend), `RF_Polar` (leuchtend) und `RF_Gold`. Die Farben stehen als Vertexfarben in den Modellen, Texturen haben nur die Kreaturen.

Das Kit hat zusammen {KITTRIS} Dreiecke. Das größte Modell ist der Bergfried mit etwa 8.000 Dreiecken, die meisten bleiben unter 1.000.

## Prüfung

- Alle 126 GLB-Dateien sind mit dem Khronos glTF Validator geprüft: keine Fehler und keine Warnungen.
- Alles lädt mit dem Three.js-Loader auf den Ladewegen des Spiels:
  - das Kit wie bei `loadKit` mit 100 Bausteinen;
  - alle {NANIM} Idle-Clips;
  - alle Kreaturen wie bei `loadCreature` und `spawnCreature`, mit jedem Clip;
  - alle Effekte, registriert und abgespielt über das originale `rune-player.js` ({NPHASE} Phasen).
- Noch nicht getestet: im laufenden Spiel, auf der Quest und im Mehrspielerbetrieb. Die Ebene selbst gab es beim Bau des Pakets noch nicht.

## Neu bauen

`python3 Quelle/build.py` erzeugt alle Modelle, Kreaturen, Effekte und das Manifest neu (Python 3.10+, numpy, Pillow). `python3 Quelle/readme.py` schreibt danach diese Datei.

Die Modelle stehen nach Gruppen in `m_schloss.py`, `m_eis.py`, `m_wald.py`, `m_lager.py` und `m_magie.py`, die Kreaturen in `m_gegner.py`, die Effekte in `m_angriffe.py`. Der GLB-Schreiber (`gltf.py`) und die Geometrie (`geo.py`) brauchen nur numpy.
