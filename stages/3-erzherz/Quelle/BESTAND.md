# Erzherz (Stage 3, Die Kohlemine) – Bestand und Aufteilung

Vorsatz `EH`, Kit `erzherz`. Alte Bausteine: `erzlicht.glb` (EL_*), `stage2.glb`, dazu alles, was `world3.js` selbst aus Kästen baut. Maße alt (min, max in m) stehen vollständig in `$S/bau3/altmasse.json`.
Alte Ansichten: `$S/outh/e_alt12.png` (alle Bausteine), `$S/outh/e_kalt.png` (Kreaturen), `$S/outh/e0a7.jpg` (im Spiel).

## Gestaltung
Warm beleuchtete, geheimnisvolle Grube: grob behauenes, orangebraunes Holz mit dunklem, geschmiedetem Eisen, Messing-/Goldbeschläge mit Rautenzeichen, petrolfarben lackierte Maschinen mit Abplatzern, Glanzkohle, türkise Leuchtkristalle und Pilze, violette Geode, Goldadern.
Atlas-Streifen (`stage.py`): `eiche` (Grubenholz), `altholz` (grau, rissig), `stein`, `kohle`, `eisen` (geschmiedet, Rostflecken), `metall` (glatt; Messing, Gold mit g=0.8–1), `lack` (Maschinenlack, tönbar, mit Abplatzern), `knochen`, `erz` (Goldadern), `kristall`, `samt` (Tuch), `chitin`, `pilz`, `leder`, `papier`, `erde` (Kohlengrus), `seil`, `lamelle`, `weiss`. Leuchtstoffe: `flamme`, `aqua`, `lila`, `gruen` (tragen Textur, also UV setzen: `kristall` oder `weiss`), `licht` (warmes Lampenlicht, ohne Textur), `gluehen`, `glanz`, `farbe`, `inhalt`.
Gemeinsame Bauteile in `gruben.py` (zuerst lesen!): Farben HOLZ HOLZ2 DUNKEL BLASS / ALTH ALTH2 MORSCH / EIS EIS2 EIS3 STAHL MESSING ROT PETROL PETROL2 / FELS FELS2 NAVY KOHLE / AQ AQ2 AQT LI LI2 LIT; `kante(p,q,b,d,c,n)` Kantholz, `stempel(p,q,r0,r1,…,splitter)` Rundholz mit Rissen und Jahresringen, `beschlag` Eisenband, `bolzen([(Ort,Richtung)],r,c,form)`, `seil(pts,r)`, `windung`, `kette`, `glied`, `brocken_` Kohle, `haufen`, `stab`/`druse` Kristalle, `tropfstein`, `fels` (statt klotz, sparsamer), `rad`, `tafel` (Rautentafel), `funken`, `grob(voll='q',…)`, `voll_(n)`, `je(…)`.

## Stufen und Budget (sehr dichter Innenraum, daher knapper als Stage 1)
Dreiecke je Modell: Einzeldatei 5–60 k (Maschinen bis 120 k) · PC nah 0,6–3 k (Maschinen bis 9 k) · Quest nah 0,2–0,9 k (Maschinen bis 3 k) · Ferne pcf/qf 30–300. `stufen=2` für alles, was mehr als zweimal vorkommt; Einzelstücke ohne `stufen`.
Ursprung, Maße (±3 %), Blickrichtung wie alt. Wandteile (Erzader, Werkzeug, Leiter, Dampfrohr, Marken) zeigen mit der Schauseite nach **−Z**, die Wand liegt bei z = 0. Lore: Nase −Z, Lampe bei (0, 0.716, −0.87).

## Paket Haupt: Fels, Wände, Einbau (m_fels.py)
Fels_1–5, Geroell, Kohlehaufen, Erzader, Stalagmit/_2, Stalaktit/_2, Kristall/_2, Amethyst, Felssaeule, Felswand, Leuchtpilz/_2, Knochen, Skull · Kohleflöz-Stücke, Tropfstein-Falle (hängt vom Ursprung 1,7 m nach unten, r 0,3), Portalbogen, Eingangsbogen, Geode · Bodenrelief, Wandtextur, Lichtfeld, `erzherz.js`, Einbau in world3/level3.

## Paket B: Bergwerkstechnik (m_technik.py)
| Name | alt (m) | Hinweis |
|---|---|---|
| Tuerstock_1, _2, _3 | lichte Breite 3.2 (Pfostenachsen x = ±1.6), Kappe Mitte y ≈ 3.0, Pfosten ~0.20 dick, Tiefe ~0.24, Kopfbänder schräg | „neu“: Eisenbänder, Keile, drei Varianten; world3.js Funktion `frame` (kind `neu`) als Maß |
| Tuerstock_B1, _B2 | wie oben, Breite 4.0 | |
| Tuerstock_Alt_1–3 (3.2), _AltB1–2 (4.0) | Kind `alt`: grau, rissig, geflickt, schief | |
| Tuerstock_Bruch_1–2 (3.2), _BruchB (4.0), _BruchS (2.4) | Kind `bruch`: Kappe gebrochen, Splitter | |
| Strecke | ±2.119, 0–3.188, −0.231–0.294 | Prunkrahmen mit Rautentafel |
| Verzug_1, _2 (3.2 breit), _B (4.0), _Alt (3.2), _AltB (4.0) | Deckenbohlen auf den Kappen, 2.5 m lang in z, liegen bei y 3.1 (Ursprung = Boden) | 5–7 ungleiche Bohlen, Lücken |
| Gleis | ±0.525, 0–0.156, ±1.2 | muss lückenlos aneinander passen (z ±1.2) |
| Gleis_Bruch | ±0.556, −0.739–0.172, −1.173–1.2 | verbogene Schienen |
| Drehplatte ±0.952/0.167 · Druckplatte ±0.867/0.094 · Prellbock ±0.655, 0–0.978, −0.203–0.923 | | |
| Lore ±0.538, 0–1.03, ±0.839 · Lore_Ladung −0.314–0.361, 0.769–1.3, −0.603–0.612 · Schubkarre ±0.389, 0–0.762, −0.696–0.85 | | Räder als eigene Teile (Achse x) |
| Dampfwinde −1.32–1.54, 0–2.077, −0.66–0.818 | | Schwungrad dreht, Trommel dreht, Kolben, Dampf (`dampft`) – alles als Teile mit Bewegung |
| Bohrer ±0.855, 0–1.657, −2.324–0.871 | | Bohrkopf (−Z) dreht mit Meißelzähnen, Ketten, Kessel, Rauch |
| Dampfrohr ±1.29, 0–1.385, −0.619–0.025 | | Wandteil; Düse bei y 1.15; Handrad dreht, Zeiger zittert |
| Foerderkorb ±1.116, 0–5.29, ±1.0 | | Gitterkorb am Seil, pendelt leicht |
| Grubenlampe, Grubenlampe_Gruen, Grubenlampe_Kristall ±0.14, −0.54–0 | hängt vom Ursprung | pendelt um den Ursprung, Flamme flackert, Glas (`glas` gibt es nicht: Scheibe im Stoff `licht`/`gruen`/`aqua`) |
| Feuerkorb ±0.49, 0–1.698 | | Flammen (`flackert`), Funken |
| Kette ±0.1, −1.283–0, ±0.075 · Seilrolle −0.305–0.56, 0–0.218, ±0.32 · Leiter ±0.281, 0–2.7, ±0.04 · Holzstapel ±1.27, 0–0.645, ±0.577 · Balkenschutt −1.258–1.11, 0–0.484, −1.207–0.863 | | |
| Pendelbeil | Drehpunkt = Ursprung, Stange 2.1 m nach unten, Klinge 1.24 breit bei y −2.18 | Falle: Halbmondklinge, Bolzen, Kette; dazu Pendel_Balken (2.8×0.22×0.24, Mitte im Ursprung) |
| Bruecke_Bohle_1, _2 (Bohle 1 m breit in x, 0.24 in z, 0.05 dick, Mitte im Ursprung), Bruecke_Bock (Stützbock 2.4 breit, von y 0 bis −7), Boden_Bohle (Einzelbohle 1.6 × 0.24) | | für Gruben und einstürzende Böden |

## Paket C: Einrichtung, Kleinteile, Beute (m_einrichtung.py)
| Name | alt (m) | Hinweis |
|---|---|---|
| Barrel ±0.393, 0–1.004 · Barrel_2 (offen, mit Kohle) · BucketWooden_1 ±0.251, 0–0.674, ±0.245 · CrateWooden ±0.474, 0–0.798, ±0.506 (Deckel bei y 0.8 trägt Fundstücke) · CrateWooden_2 (Zweitform) | | |
| Kerzen −0.158–0.195, 0–0.445, −0.192–0.157 · Helm ±0.236, 0–0.276, −0.236–0.266 (Lampe +Z, leuchtet) · Vesper −0.227–0.294, 0–0.316, −0.124–0.136 · Vermessung ±0.232, 0–0.105, −0.306–0.232 (Kompassnadel zittert) · Proben ±0.305, 0–0.167, ±0.21 · Marken ±0.327, 0–0.564, −0.035–0.1 | | Fundstücke, dürfen filigran sein |
| Werkzeug −0.628–0.682, 0–1.38, −0.36– −0.021 (lehnt an der Wand z=0, Schauseite −Z) · Warnschild ±0.77, 0–1.22, ±0.275 · Wegweiser −0.455–0.646, 0–1.911, ±0.119 (Pfeil +X, `farbstoff`-frei, petrol) | | |
| Truhe_Korpus ±0.462, 0–0.4, −0.292–0.308 · Truhe_Deckel ±0.456, −0.07–0.211, 0–0.59 (Scharnier = Ursprung, liegt im Spiel bei (0, 0.4, −0.28)) | | Grubentruhe mit Raute und Kristall |
| KeyGold ±0.029, ±0.006, −0.051–0.071 · Muenze ±0.368, ±0.369, ±0.091 · Trank ±0.048, 0–0.13 und Trank_Korken (Inhalt im Stoff `inhalt`) · Zauberrolle ±0.145, −0.043–0.031, ±0.031 | | Vorbild `1-morgenhain/Quelle/m_schatz.py` |
| Spinnweben_1–3 (Eckweben, 1×1 m, Ursprung in der Ecke oben an der Wand, Stoff `gras` = beidseitig) · Feldbett, Kohleofen, Lampentisch, Grubentelefon, Uhr, Spitzhacke_Einzeln, Seil_Haken, Fahne | neu | Ausstattung für Kammern, je ≤ 2 k PC |
| Runenplatte ±0.6, 0–0.1 (Auslöser am Boden, Dreieckszeichen leuchtet) · Irrlicht (Geschoss, Flug −Z, ±0.3) · Holzsplitter_1–3 | neu | Falle und Geschoss |

## Paket A: Gegner, Boss, Kleintiere, Angriffe (k_gegner.py, k_boss.py, k_tiere.py, m_angriffe.py)
Alte Skelette mit Clipnamen und Dauern: `Quelle/alt/*.json`. Knochen ohne Ruhedrehung, Blick +Z.
| Datei | Höhe, Kasten | Clips alt | im Spiel |
|---|---|---|---|
| CryptKnight | ±0.9, 0–1.96 | Idle 2.8, Move .82, Attack .89 | „Kumpel“: Schlag, Ausholen 0.5 s |
| LanternWraith | ±0.68, 0–1.85 | Idle, Move, Attack | „Grubengeist“: schießt Irrlicht, Ausholen 0.75 s |
| AmethystScorpion | ±0.89, 0–1.32, −0.875–1.048 | Idle, Move, Attack | Stich, Ausholen 0.45 s |
| CaveBat | ±1.146, 0–0.94 | Idle 1.15, Move, Attack | fliegt 1.1 m hoch, Biss 0.3 s |
| VaultMimic | ±0.645, 0–1.14, −0.458–0.959 | Idle, Move, Attack | steht still als Truhe, Biss 0.4 s |
| SkeletonCoalMiner | −2.525–1.383, 0–3.65, ±0.97 | Idle, Move 1.25, Attack 1.35 | **Endgegner „Morl“**: Hieb 0.65 s, Sprung 0.75 + 0.7 Flug, Wirbel 1.1 (zweite Welle nach 1.0), Totenruf 1.2, Steinschlag 0.9, Raserei 1.4 |
| mine_mouse, pit_rat, geode_snail, lamp_louse | klein | Idle, Walk, Death | Kleintiere |
Das Spiel spielt Angriffe mit 1.2-facher Geschwindigkeit: Trefferzeitpunkt im Clip = Ausholen × 1.2. Neue Clips: Hit, Death, Attack2 je Gegner; Boss: Attack_Hieb, Attack_Sprung, Attack_Wirbel, Attack_Totenruf, Attack_Steinschlag, Attack_Raserei, Schrei.
Bilder der alten Kreaturen: `$S/outh/e_kalt.png`.
