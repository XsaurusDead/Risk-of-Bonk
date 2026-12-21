# Azgoroth · Endboss in zwei Formen für Runenwächter 2

High-Poly-Endboss für Ebene 5 „Der Höllenschlund“: zuerst der **Lavadrache** (`azgor`), nach seinem Tod die **Wiedergeburt**, dann der **Phönixdrache** (`phoenix`), der in der Luft und am Boden kämpft. Dazu 22 Effekte. Alles ist prozedural in Python gebaut, ein eigener Entwurf nach dem Vorbild klassischer roter Drachen. Nummern und Zeiten passen zur Kampflogik in `level5.js` und `feuerkampf.js`.

![Kopf](Kopf.png)

## Ansehen

- [Azgoroth.html](Azgoroth.html): Galerie mit beiden Formen, allen Bewegungen und Effekten. Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Azgoroth.html` öffnen.
- Bilder: [Posen des Lavadrachen](Posen.png), [Posen des Phönix](Phoenix.png), [Angriffe](Angriffe.png), [Aufnahmen aus dem Spiel](ImSpiel.png).

## Modelle

| Datei in `v2/assets/creatures/` | Dreiecke | Knochen | Größe | Bewegungen |
| --- | --- | --- | --- | --- |
| `Azgoroth.glb` | 144.430 | 49 | 4.6 MB | 19 |
| `AzgorothPhoenix.glb` | 226.784 | 61 | 8.6 MB | 30 |
| `AzgorothQuest.glb` | 56.773 | 49 | 1.7 MB | 19 |
| `AzgorothPhoenixQuest.glb` | 65.116 | 61 | 3.0 MB | 30 |

Zum Vergleich: Der bisherige `LavaDragon.glb` hat 8.676 Dreiecke und 3 Bewegungen. Die Quest-Fassungen haben dieselben Knochen und Clips.

- **Lavadrache:** verschmolzener Körper mit echten Schuppen und überlappenden Bauchplatten, Hornkrone, Halskrause, Rückenkamm, Zähne, gespaltene Zunge, Flughaut mit vier Fingern, Glutadern in den Fugen.
- **Phönixdrache:** derselbe Körper, neu bemalt in Glutgold, mit Federschwingen in drei Lagen, Federkrone, Mähne, Beinfedern und drei langen Schweiffedern mit eigenen Knochen. Beide Formen teilen sich das Skelett: Das letzte Bild von `Rebirth` ist genau das erste von `Rise`.
- **Format:** ein Skin-Mesh, bis zu vier Gewichte je Ecke, Vertexfarben, Leuchttextur. `loadCreature` lädt es unverändert. Die Netze nutzen `KHR_mesh_quantization`, das versteht der `GLTFLoader` von sich aus.

## Bewegungen

Die Spalte „Ausholen“ ist die Zeit für `setWind`, bei der Bewegung und Treffer genau zusammenfallen (Abspielrate 1,2). Dieselben Werte stehen als `AZGOR_ZEITEN` im Modul.

Die Nummern (`atk`) sind dieselben wie in `level5.js` und `feuerkampf.js`, dort muss an der Kampflogik nichts geändert werden.

### Erste Form · `azgor`

| atk | Clip | Angriff | Ausholen |
| --- | --- | --- | --- |
| 0 | `Attack` | Prankenhieb mit Biss | 0,65 s |
| 1 | `Leap` | Sprung mit Flügelschlag und Einschlag | 0,75 s, dann 0,75 s Flug |
| 2 | `Volley` | Glutbälle, zweite Salve 0,55 s später | 0,8 s |
| 3 | `Roar` | Gebrüll: Eruptionen, Meteore, Stufenwechsel | 0,9 bis 1,3 s |
| 4 | `Breath` | Feueratem | 1,05 s, dann 1,7 s aktiv |
| 5 | `TailSwipe` | Schwanzfeger rundherum | 0,95 s |
| 6 | `Stomp` | Lavaspur, Erdriss | 0,7 s |
| 7 | `Bite` | Zugabe: schneller Biss, Reichweite etwa 4,8 m | 0,45 s |
| 8 | `Combo` | Zugabe: Krallenfolge aus drei Hieben | 0,7 s, dann je 0,2 s nachsetzen und 0,45 s (Takt von `claw()`) |
| 9 | `WingGust` | Zugabe: zwei Druckwellen nach vorn (gut zum Wegstoßen) | 0,8 s, zweite +0,55 s |
| 10 | `ChargeWind`, dann `Charge` | Zugabe: scharrt und stürmt mit gesenkten Hörnern | 1,0 s, dann aktiv wie `charge()` |
| 11 | `BreathSweep` | Zugabe: Feuerwalze, der Kopf schwenkt von rechts nach links (±0,85 rad) | 0,9 s, dann 1,35 s aktiv |

Dazu `Idle`, `Walk`, `Move`, `Hit`, `Rebirth` (stirbt und rollt sich ein) und `Death` (gewöhnlicher Tod, falls gebraucht).

### Zweite Form · `phoenix`

| atk | Clip | Muster | Ablauf |
| --- | --- | --- | --- |
| 0 | `Combo` | Krallenfolge am Boden | 0,7 s, dann je 0,2 s und 0,45 s |
| 1 | `Dive` | Sturzflug über die Bahn | 1,15 s, dann 0,6 bis 1,1 s aktiv |
| 2 | `FlyVolley` / `Salvo` | Feuerspucke im Stand / Salve im Bogenflug (ohne Ausholen) | 0,55 s / bis 3,6 s aktiv |
| 3 | `FlyRoar` | Ruf der Glutbrut, Stufenwechsel | 0,6 bis 1,0 s |
| 4 | `FlyBreath` | Flammenbahn | Anflug 0,8 s, 1,25 s, dann 1,7 s aktiv |
| 5 | `FireRing` | Feuerkranz, ein Schwingenschlag je Welle (0,6 s) | Anflug 0,9 s, 0,7 s |
| 6 | `Nova` | Sonnennova: hüllt sich ein, bebt, explodiert | Anflug 0,9 s, 2,5 s |
| 7 | `Sow` | Glutsaat im Kreisflug | bis 4,4 s aktiv |
| 8 | `ChargeWind`, dann `Charge` | Sturmlauf | 1,0 s, dann aktiv |
| 9 | `WingStorm` | Flügelsturm, ein Schlag je Welle (0,55 s) | 0,7 s |
| 10 | `TailSwipe` | Schwanzfeger | 0,85 s |
| 11 | `Breath` | Feueratem am Boden, das Spiel schwenkt | 1,1 s, dann 1,9 s aktiv |
| 12 | `Quake` | Stampfer, ein bis drei Schläge | 0,75 s, weitere je 0,8 s |
| 13 | `SkyFall` / `Land` | Himmelssturz / Landung nach dem Sturzflug | Anflug 1,0 s, 0,75 s, 0,25 s Sturz |
| 14 | `TakeOff` | Abheben | 0,85 s |
| 15 | `Stagger` | benommen nach dem Aufprall an einer Säule | 3 s |
| 16 | `FeatherStorm` | Zugabe: Federhagel, zwei Schläge | 0,7 s, zweiter +0,6 s |
| 17 | `Spin` | Zugabe: Feuerrad | 0,6 s, dann 0,9 s aktiv |

Dazu `Rise` (Auferstehung, 3,4 s), `Fly`, `Glide`, `FlyHit`, `DeathFinal` (stürzt ab, flackert auf, erlischt) und am Boden `Idle`, `Walk`, `Move`, `Hit`. Die Flughöhe kommt immer vom Spiel (`e.fly`).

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
| `drachenhieb` | area 0.6 s, impact 0.6 s | Prankenhieb und Krallenfolge: vier glühende Krallenspuren reißen von rechts nach links durch die Luft (area, Radius 1, vorn = -Z) und Treffer mit Funken (impact). |
| `drachensturz` | area 1.8 s, cast 0.9 s | Landung nach Sprung, Sturzflug und Stampfer: Druckwelle, aufbrechende Basaltzacken, glühende Risse und hochspritzende Lavabrocken (area, Radius 1 = Trefferradius, im Spiel 4,4) sowie die Staubwolke beim Absprung (cast). |
| `hoellenglut` | cast 0.8 s, flight 0.6 s, impact 1.0 s | Glutbälle: Glut sammelt sich im Maul (cast), der Lavaball fliegt mit langem Flammenschweif (flight, Projektil hglut) und zerplatzt (impact). |
| `hoellenatem` | cast 1.05 s, area 0.8 s, impact 1.4 s | Feueratem beider Formen: Glutfunken strömen ins Maul (cast, 1,05 s Ausholen), dann der Feuerstrom als Kegel nach -Z (area, Schleife, 1 m lang und am Ende 0,45 m Radius; im Spiel scale = [12, 12, 12]) und züngelnde Flammen am Boden (impact). |
| `lavaeruption` | cast 1.2 s, impact 1.5 s, area 2.0 s | Eruption (Ruf, Lavaspur, Glutsaat): der Boden reißt auf und blubbert (cast, Ansage, Radius 1; im Spiel 2,7), dann schießt eine Lavafontäne hoch (impact) und ein Glutsee bleibt stehen (area, Schleife; im Spiel 2,2). |
| `hoellenmeteor` | area 1.2 s, flight 0.6 s, impact 1.6 s | Meteorregen in der letzten Stufe: Ansage mit zusammenlaufendem Glutring (area, Radius 1; im Spiel 3), der brennende Fels mit Feuerschweif (flight, fällt nach -Z, also dir nach unten) und der Einschlag (impact). |
| `drachengebruell` | cast 1.4 s, area 1.8 s | Brüllen beim Phasenwechsel (66 % und 33 %): Schallwellen aus Glut aus dem Maul nach -Z (cast) und Druckringe mit Flammenkranz um den Drachen (area, Radius 1). |
| `atembann` | area 1.0 s | Ansage des Feueratems: glühender Keil am Boden nach -Z (area, Schleife, 1 m lang, halber Öffnungswinkel 0,42 rad; im Spiel scale = [12, 1, 12]). Ersetzt l3wedge. |
| `schwanzfeger` | area 0.75 s, impact 0.5 s | Schwanzfeger beider Formen: der Schwanz fegt einmal rundherum (area, Radius 1; im Spiel etwa 7), Glutbogen, Funken und Staub laufen mit; dazu der Treffer (impact). |
| `fluegelsturm` | area 1.0 s | Flügelsturm und Federhagel: Druckwelle der Schwingen nach -Z (area, einmalig, 1 m lang, am Ende 0,6 m breit; im Spiel scale = [12, 12, 12]) mit Glutfetzen, Windschlieren und rollendem Staub. |
| `erdriss` | area 1.9 s | Lavaspur: vom Aufstampfen läuft ein Riss nach -Z (area, einmalig, 1 m lang, 0,16 m breit; im Spiel scale = [14, 14, 14] oder mehrere Risse im Fächer), Basaltzacken brechen auf, Lava schießt hoch. |
| `glutspur` | cast 0.6 s, area 1.2 s | Sturmlauf: Bugwelle aus Feuer vor den Hörnern (cast als Schleife, nach -Z, mit follow mitführen) und brennende Fußspuren hinter dem Sturmangriff (area, Schleife, Radius 1). |
| `wiedergeburt` | cast 3.0 s, area 1.6 s, impact 2.8 s | Zwischen den beiden Formen: der sterbende Körper verglüht, Asche und Funken werden angesaugt (cast, 3 s), eine Hülle aus Magma schließt sich und pulsiert (area, Schleife, Radius 1; im Spiel etwa 3,4) und sprengt auf: Splitter, Lichtsäule, Flügel aus Feuer, wirbelnde Glutfedern (impact, 2,8 s). |
| `phoenixaura` | area 2.4 s | Dauerwirkung der zweiten Form (area, Schleife, Radius 1; mit follow an den Rumpf hängen, im Spiel etwa 2,6): züngelnde Flammen, aufsteigende Funken, treibende Glutfedern. |
| `glutfeder` | cast 0.8 s, flight 0.4 s, impact 1.3 s | Federhagel aus der Luft: die Schwingen laden sich auf (cast), einzelne brennende Feder (flight, nach -Z) und der Einschlag mit steckender, verglühender Feder (impact). |
| `sturzfeuer` | flight 0.5 s, impact 1.8 s | Sturzflug des Phönix: Feuerkeil um den Körper (flight, Schleife, nach -Z, mit follow mitführen), Einschlag mit Flammenkrone und Federn (impact, Radius 1; im Spiel etwa 5). |
| `feuerkranz` | area 1.6 s, flight 0.5 s | Flammenring, der sich vom Phönix weg ausbreitet und übersprungen werden kann (area, einmalig 1,6 s, Radius wächst gleichmäßig von 0 auf 1; im Spiel life = Laufzeit). Als Geschosskranz: einzelnes Ringsegment (flight, nach -Z, 1 m breit). |
| `feuerrad` | area 0.6 s | Drehangriff in der Luft: kreisende Flammenklingen (area, Schleife, Radius 1; im Spiel etwa 6, mit follow mitführen). |
| `feuertornado` | cast 1.0 s, area 1.0 s, impact 0.9 s | Wandernde Feuersäule (area, Schleife, Radius 1, Höhe 4,5; im Spiel etwa 1,6) mit Ansagekreis (cast) und Verpuffen (impact). |
| `sonnennova` | cast 1.6 s, area 1.2 s, impact 2.4 s | Stärkster Angriff des Phönix: Licht und Feuer werden zur Sonne verdichtet (cast, 1,6 s, um den Körper), Sonnenrad als Warnung am Boden (area, Schleife, Radius 1; im Spiel 14) mit grün leuchtender sicherer Mitte (Radius 0,329, im Spiel 4,6) und die Explosion (impact, Radius 1). |
| `aschetod` | impact 5.0 s | Endgültiger Tod des Phönix: Licht bricht aus dem Körper, Federn und Funken steigen auf, Asche rieselt, am Ende bleibt ein verglühender Kreis (impact, 5 s, Radius 1; im Spiel etwa 4). |
| `phoenixglut` | flight 0.4 s, impact 0.6 s | Leichtes Geschoss für viele gleichzeitige Kugeln (Feuerspucke und Feuerkranz, Projektil phglut): glühender Kern mit kurzem Schweif (flight), kleiner Einschlag (impact). |

**Augenschutz:** Glut blendet zwischen 4,5 m und 0,6 m vor der Kamera aus. Sonnennova und Schlüpfen leuchten von innen nur mit 35 %. Ohne das war im Test das ganze Bild weiß, wenn man im Feueratem oder im sicheren Kreis der Nova stand.

## Einbau

1. `v2/assets/creatures/*.glb`, die Ordner aus `v2/assets/spells/` und `v2/js/azgoroth.js` an dieselben Stellen kopieren. Es wird nichts überschrieben.
2. In `level5.js`:
   - `azgor` und `phoenix` aus `FILES` nehmen und den Aufruf `phoenixColors(creatures.phoenix)` löschen.
   - in `load({ loadCreature, loadKit, light })` zusätzlich `loadAzgor({ loadCreature }, preloadRunes, { light })` abwarten.
   - `register()` **ganz am Ende**, also nach `registerBossFx()` und nach den Darstellungen von `l3erupt` und `l3wedge`: `azgorRegister({ registerLooks, registerFx, registerRuneProj })`. Die letzte Anmeldung gewinnt. Das ersetzt beide Looks und die Darstellungen von `l3erupt`, `l3wedge`, `l5rebirth`, `l5trail`, `l5nova`, `l5wave` und legt `l5riss`, `l5meteor`, `l5phase`, `l5tornado` neu an.
   - beim Stufenwechsel zusätzlich `{ t: 'fx', k: 'l5phase', x: e.x, z: e.z }` senden.
3. In `feuerkampf.js`:
   - `eruption()` sendet `l5riss` statt `ring`, `meteors()` sendet `l5meteor` statt `meteor` (gleiche Felder).
   - beim Stufenwechsel ebenfalls `l5phase` senden.

`registerRuneProj` kommt aus `rune-bridge.js`, `preloadRunes` aus `rune-player.js`.

## Prüfung

- Alle 26 GLB-Dateien bestehen den Khronos glTF Validator ohne Fehler und Warnungen.
- Bodenkontakt aller Bewegungen gemessen: Füße, Schwanz und Flügel bleiben über dem Boden. Ausnahme sind kurze Berührungen der Unterarme beim Schlüpfen (`Rise`, bis 0,3 m) und beim Zusammenbrechen (`DeathFinal`, bis 0,2 m).
- In einer Kopie des veröffentlichten Spiels (Stand fb3eb53) mit genau diesen Einbauschritten im Browser gespielt: alle sieben Angriffe der ersten Form, alle 15 Kampfmuster des Phönix, Abheben, Wiedergeburt und endgültiger Tod, ohne Fehlermeldungen. Der Großteil lief mit den Quest-Fassungen, Feueratem, Wiedergeburt und Ruf auch mit den vollen Modellen. Aufnahmen: [ImSpiel.png](ImSpiel.png).
- Alle Effekte der 12 und 18 Angriffe enden sauber, nichts läuft danach weiter.
- Noch nicht getestet: auf der Quest und im Mehrspielerbetrieb.
- Die Zugaben (erste Form 7 bis 11, zweite Form 16 und 17, `l5tornado`) sind als Bewegung und Effekt fertig, haben im Spiel aber noch keine Kampflogik.

## Neu bauen

`python3 Quelle/build.py`, danach `python3 Quelle/readme.py` (Python 3.12+, numpy, Pillow, scikit-image, fast-simplification). Körper: `koerper.py`, Anbauteile und Flügel: `drache.py`, Phönix: `phoenix.py` (nach Änderungen an den Flügeln `federkanten.py` aufrufen), Bewegungen: `anim.py`, Effekte: `effekte.py`.
