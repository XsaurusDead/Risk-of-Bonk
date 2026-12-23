# Endboss · Azgoroth, Lavadrache und Phönix

Der Endboss der Ebene 5 hat sechs neue Angriffe, drei je Gestalt. Alles andere am Kampf ist geblieben: Er muss einmal ganz besiegt werden und steht dann als Phönix mit vollem Leben wieder auf. Zum Paket gehören 9 Modelle (beide Gestalten und die Teile der neuen Angriffe) mit zusammen 0,5 Mio. Dreiecken.

![Azgoroth im Kampf](Bilder/uebersicht.jpg)

![Katalog](Katalog.jpg)

Filme aus dem laufenden Kampf: `Bilder/film_azgoroth.mp4`, `Bilder/film_phoenix.mp4`.

## Die neuen Angriffe

| Gestalt | Angriff | Was passiert | So weicht man aus |
| --- | --- | --- | --- |
| Lavadrache | Erdspalter | Zwei Schläge auf den Boden, ab der zweiten Stufe drei. Jeder reißt vier Keile auf, 15 m weit, aus denen Stacheln brechen | In die Lücke gehen, beim nächsten Schlag in die andere |
| Lavadrache | Speerbann | Fünf Speere fliegen vom Schwanz in einen Ring um den Spieler, Glutseile verbinden sie zum Stern, der Stern explodiert. Ab der zweiten Stufe bricht danach Feuer an den Speeren aus | In die Mitte oder nach außen, nicht auf die Linien |
| Lavadrache, ab der zweiten Stufe | Obsidianpanzer | Schuppen schließen sich zur Kuppel, daraus fliegen Glutkugeln | Zusammen angreifen: Bei genug Schaden (5,5 % seines Lebens) zerbricht sie und er ist 3,4 Sekunden benommen. Sonst sprengt er sie: weg aus dem Kreis, dann durch eine Lücke in der Welle |
| Phönix, in der Luft | Feuergeister | Drei bis vier Feuervögel rasen nacheinander über angezeigte Bahnen, ab der zweiten Stufe kommen sie zurück | Zwischen die Bahnen |
| Phönix, in der Luft | Sonnenfinsternis | Die Halle wird dunkel, eine schwarze Sonne wächst 3,45 Sekunden lang und stürzt herab | Hinter eine Säule, die türkisen Pfeile zeigen den sicheren Platz |
| Phönix, am Boden | Flammensicheln | Drei Flügelschläge mit je einem Fächer aus Flammenbögen, der dritte über Kreuz | Zwischen den Bögen durch oder dahinter |

Damit hat der Lavadrache 17 Angriffe und der Phönix 21. Angriffe, die in diesem Kampf noch nicht dran waren, kommen bevorzugt. Rennt der Drache beim Sturmlauf gegen eine Säule, sieht man ihm die Benommenheit jetzt auch an.

## Inhalt

- `v2/js/level5.js`, `feuerkampf.js`: die sechs Angriffe und die Auswahl.
- `v2/js/bosskampf.js`, `bosswerk.js`: neue Bausteine und Zeichner (Speere, Panzer, Feuergeister, Sonne).
- `v2/js/azgoroth.js`: Zuordnung der Bewegungen, Staub und Funken dazu.
- `v2/js/main.js`: eine Zeile, damit die Sonnenfinsternis das Bild abdunkeln kann. Danach stimmt die Helligkeit wieder mit der Einstellung überein.
- `v2/assets/creatures/Azgoroth*.glb`: beide Gestalten mit acht neuen Bewegungen (Lavadrache 24, Phönix 33), je für PC und Quest.
- `v2/assets/bosswerk*.glb` und `.bin`: der gemeinsame Bausatz mit sieben neuen Teilen.
- `Modelle/`: die neuen Teile einzeln in voller Auflösung. Die beiden Gestalten sind Verweise auf den Ordner `azgoroth/`.
- `Quelle/`: baut die Teile, Baukasten in `../werkstatt/`. Die Bewegungen stehen in `azgoroth/Quelle/anim.py`, `clipneu.py` daneben rechnet einzelne neu.

## Einbauen

Der Patch setzt auf dem Paket Minibosse auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Es gibt keine neuen Dateinamen.

- **Alle Spieler einer Runde brauchen dieselbe Fassung,** weil sich die Kampflogik ändert.
- **Fehlt `bosswerk.glb`,** läuft der Kampf mit einfacheren Effekten weiter.
- **Zum Prüfen:** `sim.boss.nur = 'panzer'` legt den Endboss auf einen Angriff fest. Lavadrache: `spalter`, `speere`, `panzer`. Phönix: `geister`, `finster` (in der Luft), `sicheln` (am Boden).

## Geprüft

- Alle sechs Angriffe einzeln im Spiel ausgelöst und Bild für Bild angesehen, auf PC und mit der Quest-Fassung. Der Panzer in beiden Ausgängen.
- Ganze Kämpfe von Anfang bis Sieg mit Wiedergeburt, PC und Quest-Fassung, danach zweimal zurück ins Schloss: keine Fehler, der Speicher bleibt gleich, die Helligkeit auch.
- Ohne `bosswerk.glb` und `.bin` gestartet: Der Kampf läuft bis zum Sieg.
- Quest-Fassung, alle sechs Angriffe aus Augenhöhe des Spielers gemessen: 190.000 bis 272.000 Dreiecke, bis 89 Aufrufe.
- Alle Dateien sind im glTF-Prüfer von Khronos fehlerfrei.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten.

## Alle Modelle

### Endboss

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Azgoroth, der Lavadrache | `Azgoroth` | Idle, Walk, Move, Attack, Leap, Volley, Roar, Breath, Hit, Death, Bite, Combo, TailSwipe, WingGust, Stomp, ChargeWind, Charge, BreathSweep, Rebirth, Stagger, Cleave, SpearCast, Shell, ShellBurst | 144.430 | 144.430 | 56.773 |
| Azgoroth, der Phönix | `AzgorothPhoenix` | Idle, Walk, Move, Breath, Hit, Combo, TailSwipe, ChargeWind, Charge, Fly, Glide, Rise, TakeOff, Land, FlyVolley, FlyBreath, FeatherStorm, Dive, SkyFall, Salvo, Quake, WingStorm, Sow, FireRing, Spin, Nova, FlyRoar, FlyHit, DeathFinal, Stagger, SpiritCall, WingBlades, Eclipse | 226.784 | 226.784 | 65.116 |
| Obsidianspeer | `BW_G_Speer` | – | 8.373 | 1.981 | 711 |
| Panzerschuppe | `BW_G_Platte1` | – | 13.484 | 1.691 | 799 |
| Panzerschuppe mit Dornen | `BW_G_Platte2` | – | 13.217 | 1.789 | 716 |
| Feuergeist | `BW_G_Geist` | – | 6.388 | 1.388 | 389 |
| Feuergeist, linke Schwinge | `BW_G_GeistL` | – | 1.824 | 442 | 86 |
| Feuergeist, rechte Schwinge | `BW_G_GeistR` | – | 1.824 | 443 | 88 |
| Finstersonne | `BW_G_Sonne` | – | 55.408 | 9.146 | 3.427 |

