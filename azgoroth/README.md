# Azgoroth · Endboss in zwei Formen für Runenwächter 2

High-Poly-Endboss für Ebene 5 „Der Höllenschlund“: zuerst der **Lavadrache** (`azgor`), nach seinem Tod die **Wiedergeburt**, dann der **Phönixdrache** (`phoenix`), der über der Arena fliegt. Dazu 22 Effekte. Alles ist prozedural in Python gebaut, ein eigener Entwurf nach dem Vorbild klassischer roter Drachen. Die Zeiten passen zur Kampflogik in `level5.js`.

![Kopf](Kopf.png)

## Ansehen

- [Azgoroth.html](Azgoroth.html): Galerie mit beiden Formen, allen Bewegungen und Effekten. Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Azgoroth.html` öffnen.
- Bilder: [Posen des Lavadrachen](Posen.png), [Posen des Phönix](Phoenix.png), [Angriffe](Angriffe.png), [Aufnahmen aus dem Spiel](ImSpiel.png).

## Modelle

| Datei in `v2/assets/creatures/` | Dreiecke | Knochen | Größe | Bewegungen |
| --- | --- | --- | --- | --- |
| `Azgoroth.glb` | 144.430 | 49 | 4.6 MB | 19 |
| `AzgorothPhoenix.glb` | 226.784 | 61 | 8.2 MB | 24 |
| `AzgorothQuest.glb` | 56.773 | 49 | 1.7 MB | 19 |
| `AzgorothPhoenixQuest.glb` | 65.116 | 61 | 2.7 MB | 24 |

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

22 Effekte mit 46 Phasen im RuneFX-Format (`v2/assets/spells/<id>/`), zusammen 17 MB. Flug, Kegel und Linien zeigen nach -Z, Flächen haben Radius 1. Alle IDs sind neu.

| ID | Phasen | Beschreibung |
| --- | --- | --- |
| `drachenhieb` | area 0.6 s, impact 0.6 s | Atk 0: vier glühende Krallenspuren reißen von rechts nach links durch die Luft (area, Radius 1, vorn = -Z) und Treffer mit Funken (impact). |
| `drachensturz` | area 1.8 s, cast 0.9 s | Atk 1, Landung nach dem Sprung: Druckwelle, aufbrechende Basaltzacken, glühende Risse und hochspritzende Lavabrocken (area, Radius 1 = Trefferradius, im Spiel 4,4) sowie die Staubwolke beim Absprung (cast). |
| `hoellenglut` | cast 0.8 s, flight 0.6 s, impact 1.0 s | Atk 2: Glut sammelt sich im Maul (cast), der Lavaball fliegt mit langem Flammenschweif (flight, Projektil hglut) und zerplatzt (impact). |
| `hoellenatem` | cast 1.05 s, area 0.8 s, impact 1.4 s | Atk 4: Glutfunken strömen ins Maul (cast, 1,05 s Ausholen), dann der Feuerstrom als Kegel nach -Z (area, Schleife, 1 m lang und am Ende 0,45 m Radius; im Spiel scale = [12, 12, 12]) und züngelnde Flammen am Boden (impact). |
| `lavaeruption` | cast 1.2 s, impact 1.5 s, area 2.0 s | Atk 3: der Boden reißt auf und blubbert (cast, Ansage, Radius 1; im Spiel 2,7), dann schießt eine Lavafontäne hoch (impact) und ein Glutsee bleibt stehen (area, Schleife; im Spiel 2,2). |
| `hoellenmeteor` | area 1.2 s, flight 0.6 s, impact 1.6 s | Atk 3 in der letzten Phase: Ansage mit zusammenlaufendem Glutring (area, Radius 1; im Spiel 3), der brennende Fels mit Feuerschweif (flight, fällt nach -Z, also dir nach unten) und der Einschlag (impact). |
| `drachengebruell` | cast 1.4 s, area 1.8 s | Brüllen beim Phasenwechsel (66 % und 33 %): Schallwellen aus Glut aus dem Maul nach -Z (cast) und Druckringe mit Flammenkranz um den Drachen (area, Radius 1). |
| `atembann` | area 1.0 s | Ansage des Feueratems: glühender Keil am Boden nach -Z (area, Schleife, 1 m lang, halber Öffnungswinkel 0,42 rad; im Spiel scale = [12, 1, 12]). Ersetzt l3wedge. |
| `schwanzfeger` | area 0.75 s, impact 0.5 s | Atk 7: der Schwanz fegt einmal rundherum (area, Radius 1; im Spiel etwa 7), Glutbogen, Funken und Staub laufen mit; dazu der Treffer (impact). |
| `fluegelsturm` | area 1.0 s | Atk 8: Druckwelle der Schwingen nach -Z (area, einmalig, 1 m lang, am Ende 0,6 m breit; im Spiel scale = [12, 12, 12]) mit Glutfetzen, Windschlieren und rollendem Staub. |
| `erdriss` | area 1.9 s | Atk 9: vom Aufstampfen läuft ein Riss nach -Z (area, einmalig, 1 m lang, 0,16 m breit; im Spiel scale = [14, 14, 14] oder mehrere Risse im Fächer), Basaltzacken brechen auf, Lava schießt hoch. |
| `glutspur` | cast 0.6 s, area 1.2 s | Atk 10: Bugwelle aus Feuer vor den Hörnern (cast als Schleife, nach -Z, mit follow mitführen) und brennende Fußspuren hinter dem Sturmangriff (area, Schleife, Radius 1). |
| `wiedergeburt` | cast 3.0 s, area 1.6 s, impact 2.8 s | Zwischen den beiden Formen: der sterbende Körper verglüht, Asche und Funken werden angesaugt (cast, 3 s), eine Hülle aus Magma schließt sich und pulsiert (area, Schleife, Radius 1; im Spiel etwa 3,4) und sprengt auf: Splitter, Lichtsäule, Flügel aus Feuer, wirbelnde Glutfedern (impact, 2,8 s). |
| `phoenixaura` | area 2.4 s | Dauerwirkung der zweiten Form (area, Schleife, Radius 1; mit follow an den Rumpf hängen, im Spiel etwa 2,6): züngelnde Flammen, aufsteigende Funken, treibende Glutfedern. |
| `glutfeder` | cast 0.8 s, flight 0.4 s, impact 1.3 s | Federhagel aus der Luft: die Schwingen laden sich auf (cast), einzelne brennende Feder (flight, nach -Z) und der Einschlag mit steckender, verglühender Feder (impact). |
| `sturzfeuer` | flight 0.5 s, impact 1.8 s | Sturzflug des Phönix: Feuerkeil um den Körper (flight, Schleife, nach -Z, mit follow mitführen), Einschlag mit Flammenkrone und Federn (impact, Radius 1; im Spiel etwa 5). |
| `feuerkranz` | area 1.6 s, flight 0.5 s | Flammenring, der sich vom Phönix weg ausbreitet und übersprungen werden kann (area, einmalig 1,6 s, Radius wächst gleichmäßig von 0 auf 1; im Spiel life = Laufzeit). Als Geschosskranz: einzelnes Ringsegment (flight, nach -Z, 1 m breit). |
| `feuerrad` | area 0.6 s | Drehangriff in der Luft: kreisende Flammenklingen (area, Schleife, Radius 1; im Spiel etwa 6, mit follow mitführen). |
| `feuertornado` | cast 1.0 s, area 1.0 s, impact 0.9 s | Wandernde Feuersäule (area, Schleife, Radius 1, Höhe 4,5; im Spiel etwa 1,6) mit Ansagekreis (cast) und Verpuffen (impact). |
| `sonnennova` | cast 1.6 s, area 1.2 s, impact 2.4 s | Stärkster Angriff des Phönix: Licht und Feuer werden zur Sonne verdichtet (cast, 1,6 s, um den Körper), Sonnenrad als Warnung am Boden (area, Schleife, Radius 1; im Spiel 14) mit grün leuchtender sicherer Mitte (Radius 0,286, im Spiel 4) und die Explosion (impact, Radius 1). |
| `aschetod` | impact 5.0 s | Endgültiger Tod des Phönix: Licht bricht aus dem Körper, Federn und Funken steigen auf, Asche rieselt, am Ende bleibt ein verglühender Kreis (impact, 5 s, Radius 1; im Spiel etwa 4). |
| `phoenixglut` | flight 0.4 s, impact 0.6 s | Leichtes Geschoss für viele gleichzeitige Kugeln (Feuerspucke und Feuerkranz, Projektil phglut): glühender Kern mit kurzem Schweif (flight), kleiner Einschlag (impact). |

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
