# Azgoroth · Endboss in zwei Formen für Runenwächter 2

High-Poly-Endboss für Ebene 5 „Der Höllenschlund“: zuerst der **Lavadrache** (`azgor`), nach seinem Tod die **Wiedergeburt**, dann der **Phönixdrache** (`phoenix`), der über der Arena fliegt. Dazu {NFX} Effekte. Alles ist prozedural in Python gebaut, ein eigener Entwurf nach dem Vorbild klassischer roter Drachen. Die Zeiten passen zur Kampflogik in `level5.js`.

![Kopf](Kopf.png)

## Ansehen

- [Azgoroth.html](Azgoroth.html): Galerie mit beiden Formen, allen Bewegungen und Effekten. Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Azgoroth.html` öffnen.
- Bilder: [Posen des Lavadrachen](Posen.png), [Posen des Phönix](Phoenix.png), [Angriffe](Angriffe.png), [Aufnahmen aus dem Spiel](ImSpiel.png).

## Modelle

| Datei in `v2/assets/creatures/` | Dreiecke | Knochen | Größe | Bewegungen |
| --- | --- | --- | --- | --- |
{KT}

Zum Vergleich: Der bisherige `LavaDragon.glb` hat 8.676 Dreiecke und 3 Bewegungen. Die Quest-Fassungen haben dieselben Knochen und Clips.

- **Lavadrache:** verschmolzener Körper mit echten Schuppen und überlappenden Bauchplatten, Hornkrone, Halskrause, Rückenkamm, Zähne, gespaltene Zunge, Flughaut mit vier Fingern, Glutadern in den Fugen.
- **Phönixdrache:** derselbe Körper, neu bemalt in Glutgold, mit Federschwingen in drei Lagen, Federkrone, Mähne, Beinfedern und drei langen Schweiffedern mit eigenen Knochen. Beide Formen teilen sich das Skelett: Das letzte Bild von `Rebirth` ist genau das erste von `Rise`.
- **Format:** ein Skin-Mesh, bis zu vier Gewichte je Ecke, Vertexfarben, Leuchttextur. `loadCreature` lädt es unverändert. Die Netze nutzen `KHR_mesh_quantization`, das versteht der `GLTFLoader` von sich aus.

## Bewegungen

Die Spalte „Ausholen“ ist die Zeit für `setWind`, bei der Bewegung und Treffer genau zusammenfallen (Abspielrate 1,2). Dieselben Werte stehen als `AZGOR_ZEITEN` im Modul.

### Erste Form · `azgor`

| atk | Clip | Angriff | Ausholen |
| --- | --- | --- | --- |
| 0 | `Attack` | Prankenhieb mit Biss | 0,65 s |
| 1 | `Leap` | Sprung mit Flügelschlag und Einschlag | 0,75 s, dann 0,75 s Flug |
| 2 | `Volley` | Glutbälle, zweite Salve 0,55 s später | 0,8 s |
| 3 | `Roar` | Gebrüll: Eruptionen, Meteore, Stufenwechsel | 0,9 bis 1,3 s |
| 4 | `Breath` | Feueratem | 1,05 s, dann 1,7 s aktiv |
| 5 | `Bite` | schneller Biss, Reichweite etwa 4,8 m | 0,45 s |
| 6 | `Combo` | rechts, links, Biss von oben | 0,55 s, weitere Treffer +0,5 s und +1,05 s |
| 7 | `TailSwipe` | Schwanzfeger rundherum | 0,95 s |
| 8 | `WingGust` | zwei Druckwellen nach vorn (gut zum Wegstoßen) | 0,8 s, zweite +0,55 s |
| 9 | `Stomp` | Lavaspur, Erdriss | 0,7 s |
| 10 | `ChargeWind`, dann `Charge` | scharrt, stürmt mit gesenkten Hörnern, etwa 7 m/s | 1,0 s, dann `setActive` bis 4 s |
| 11 | `BreathSweep` | Feuerwalze, schwenkt von rechts nach links (±0,85 rad) | 0,9 s, dann 1,35 s aktiv |

Dazu `Idle`, `Walk`, `Move`, `Hit`, `Rebirth` (stirbt und rollt sich ein) und `Death` (gewöhnlicher Tod, falls gebraucht).

### Zweite Form · `phoenix`

| atk | Clip | Angriff | Ablauf |
| --- | --- | --- | --- |
| 1 | `Dive` | Sturzflug über die Bahn | 1,15 s, dann 0,6 bis 1,1 s aktiv |
| 2 | `FlyVolley` | Feuerspucke, Salven alle 0,45 s | 0,55 s |
| 3 | `FlyRoar` | Schrei: Glutbrut, Stufenwechsel | 0,6 bis 1,0 s |
| 4 | `FlyBreath` | Flammenbahn | Anflug 0,8 s, 1,25 s, dann 1,7 s aktiv |
| 5 | `Sow` | Glutsaat im Kreisflug | bis 4,6 s aktiv |
| 6 | `FireRing` | Feuerkranz, ein Schwingenschlag je Welle (0,55 s) | Anflug 0,9 s, 0,7 s |
| 7 | `Nova` | Sonnennova: hüllt sich ein, bebt, explodiert | Anflug 1,0 s, 2,3 s |
| 8 | `FeatherStorm` | Zugabe: Federhagel, zwei Schläge | 0,7 s, zweiter +0,6 s |
| 9 | `Spin` | Zugabe: Feuerrad | 0,6 s, dann 0,9 s aktiv |
| 10 | `DiveSlam` | Zugabe: Sturzflug mit Einschlag auf der Stelle | 1,2 s |

Dazu `Rise` (Auferstehung, 3,4 s), `Fly`, `Glide`, `TakeOff`, `Land`, `FlyHit`, `DeathFinal` (stürzt ab, flackert auf, erlischt) und die Bodenbewegungen `Idle`, `Move`, `Attack`, `Roar`, `TailSwipe`, `WingGust`, `Hit`. Die Flughöhe kommt immer vom Spiel (`e.fly`).

## Wiedergeburt

`AZGOR_EVENTS.l5rebirth` spielt den ganzen Formwechsel ab, passend zu `REBIRTH = 5.4`:

1. 0 bis 3,3 s: Der Drache bäumt sich auf, bricht zusammen und rollt sich ein (`Rebirth`). Risse, Flammenspiralen, angesaugte Asche und Federn (`wiedergeburt/cast`).
2. ab 2,7 s: Eine Hülle aus Magma wächst um ihn, darin löst sich der alte Körper auf (`wiedergeburt/area`).
3. bei 5,4 s: Die Hülle platzt, Feuerflügel öffnen sich (`wiedergeburt/impact`), der Phönix erscheint mit `Rise` in genau derselben Haltung.

Der Phönix stirbt in der Luft. Das Modul lässt ihn auf den Boden stürzen, zeigt den Einschlag und die letzte Glut (`aschetod`).

## Effekte

{NFX} Effekte mit {NPH} Phasen im RuneFX-Format (`v2/assets/spells/<id>/`), zusammen {FXMB} MB. Flug, Kegel und Linien zeigen nach -Z, Flächen haben Radius 1. Alle IDs sind neu.

| ID | Phasen | Beschreibung |
| --- | --- | --- |
{FT}

**Augenschutz:** Glut blendet zwischen 4,5 m und 0,6 m vor der Kamera aus. Ohne das war im Test das ganze Bild weiß, wenn man im Feueratem stand.

## Einbau

1. `v2/assets/creatures/*.glb`, die Ordner aus `v2/assets/spells/` und `v2/js/azgoroth.js` an dieselben Stellen kopieren. Es wird nichts überschrieben.
2. In `level5.js`:
   - `load()`: `loadAzgor({ loadCreature }, preloadRunes, { light: lightKits() })`, dafür `azgor` und `phoenix` aus `FILES` nehmen und die Umfärbung von `creatures.phoenix` löschen.
   - `register()`: nach `registerBossFx()` `azgorRegister({ registerLooks, registerFx, registerRuneProj })`. Das ersetzt die Looks und die Darstellungen von `l3erupt`, `l3wedge`, `l5rebirth`, `l5trail`, `l5nova` und legt `l5riss`, `l5meteor`, `l5phase`, `l5tornado` neu an.
   - eigene Nummern: Schwanzfeger `atk 7`, Lavaspur `atk 9`, Glutsaat `atk 5`, Feuerkranz `atk 6`, Sonnennova `atk 7`.
   - `eruption()` sendet `l5riss` statt `ring`, `meteors()` sendet `l5meteor` statt `meteor`, bei jedem Stufenwechsel zusätzlich `l5phase`.
3. `view.js` braucht den Aufruf `L.tick?.(this, v, dt)` je Bild.

## Prüfung

- Alle 26 GLB-Dateien bestehen den Khronos glTF Validator ohne Fehler und Warnungen.
- Alle Bewegungen sind auf Bodenkontakt geprüft: Füße, Schwanz und Flügel bleiben über dem Boden.
- In einer Kopie des echten Spiels wurde Ebene 5 im Browser gespielt: Angriffe beider Formen, Wiedergeburt und endgültiger Tod, ohne Fehlermeldungen. Die Bilder stehen in [ImSpiel.png](ImSpiel.png).
- Noch nicht getestet: auf der Quest und im Mehrspielerbetrieb. Biss, Dreierfolge, Flügelsturm, Sturmangriff, Feuerwalze, Federhagel, Feuerrad und Feuertornado sind als Bewegung und Effekt fertig, haben in `level5.js` aber noch keine Spiellogik.

## Neu bauen

`python3 Quelle/build.py`, danach `python3 Quelle/readme.py` (Python 3.12+, numpy, Pillow, scikit-image, fast-simplification). Körper: `koerper.py`, Anbauteile und Flügel: `drache.py`, Phönix: `phoenix.py`, Bewegungen: `anim.py`, Effekte: `effekte.py`.
