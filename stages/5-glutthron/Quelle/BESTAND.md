# Bestand · Ebene 5, Der Höllenschlund

Stand vor dem Umbau, ausgelesen aus `level5.js`, `world5.js`, `layout5.js`, `fauna.js`, `view.js` und `glutkrone.glb`. Die Karte ist fest (Startwert 9031), jede Runde sieht gleich aus. Alle Maße in Metern.

## Orte
| Ort | Lage | Maße |
| --- | --- | --- |
| Spawnraum | (0, 128) | r 8,5 · Boden 2,6 · Decke etwa 6,7 darüber |
| Gang | 7 Stücke von (0, 120) bis (0, 67) | halbe Breite 1,9 · Decke etwa 5,1 |
| Vorsprung | (0, 61,5) | r 8 · Höhe 2,6 |
| Damm Süd / Nord | z 45,2–54,2 / 23,2–33,8 | halbe Breite 2,3 |
| Insel | (0, 39,5) | r 6,5 · Höhe 1,2 · zwei Truhen |
| Plattform | (0, 0) | r 24 · Höhe 0 · 7 Säulengruppen, 7 Lavabecken, Bosstruhe, Heimportal |
| Halle | (0, 0) | r 72 am Lavaspiegel (−2,6), Kuppel 58 hoch · 22 Lavafälle |

## Glutkrone (GK_*), 36 Bausteine und 7 Fernfassungen
Dreiecke · Maß (B × H × T) · Einsätze in Ebene 5 · Rolle

| Baustein | Dreiecke | Maß | Einsätze | Rolle |
| --- | --- | --- | --- | --- |
| Ankunft / Heimkehr | 2.414 | 5,9 × 5,9 × 1,3 | 1 / 1 | Portalbögen, Ring dreht sich |
| DammTor | 2.520 | 8,5 × 9,4 × 2,3 | 1 | Torbogen mit Drachenkopf über dem Süddamm |
| Thron | 2.352 | 6 × 9 × 5 | 1 (2,48fach) | Drachenthron hinter der Plattform |
| FallMaul | 484 | 3,2 × 3 × 2,1 | 12 (2,3–4,3fach) | Drachenmaske über den großen Lavafällen |
| Turm | 596 | 5,7 × 15,5 × 5,7 | 4 | Leuchttürme im See, 4 Flammen |
| Fackel | 410 | 0,9 × 2,9 × 0,9 | 10 + rund 14 im Gang | Flamme bei y 1,98 |
| Becken | 596 | 2,3 × 3,2 × 2,3 | 7 | Feuerbecken, Flamme bei y 1,18 |
| Banner | 412 | 2,3 × 4,5 × 1,2 | 6 | Tuch schwingt |
| Siegel | 428 | 2,5 × 3,2 × 1,9 | 2 | Sockel mit schwebender Rune |
| Kette / Rad | 766 / 1.328 | 3,7 lang / r 3,1 | 3 / 3 | Zahnräder an Ketten unter der Kuppel |
| Kaefig | 654 | 1,1 × 3 × 1,1 | 2 | Laternenkäfig, pendelt |
| Deckung / Kern | 696 / 530 | Einheitssäule, gestreckt | 5 / 2 | Deckung im Kampf, Kollision r und h fest |
| Saum | 32 | Einheitssäule, gestreckt | rund 230 | Säulenkranz um alle Ränder, Sockel |
| Zapfen | 136 | Einheit, gestreckt | rund 50 | Deckenzapfen, Tropfen |
| Stalagmit, Splitter, Scholle, Geysir, Schlot, Druse, Lilie | 204–608 | 1–3 | 2, 5, 25, 8, 2, 4, 7 | Kulisse am und im See |
| Rippen, Schaedel, Truemmer, Urne, Helm, Klinge | 168–722 | 0,6–3 | 3, 7, 4, 3, 2, 2 | Funde |
| Altar, Amboss, Hammer, Schild, Ei, Kelch | 100–808 | 0,9–2,5 | je 1 | Drachenschmiede am Vorsprung |

## Im Code gebaut
Hallenwand und Kuppel (88 × 18 Felder), rund 70 Felsbrocken aus Zwanzigflächnern, Säulenbündel im See (9 × 11 Sechskantprismen), Kästen für Gangwände und Decke (0,75 m Raster), Rumpf unter Plattform, Insel, Vorsprung und Dämmen, gemalter Sechseckboden (512²), Steinkränze um die Becken, Rissbänder, Lavasee, Lavabecken und 22 Lavafälle (Rauschen im Shader), Portalscheiben, Funken, Leuchtpunkte, Kontaktschatten.

## Beute und Truhen
`Truhe_Korpus` + `Truhe_Deckel` (3 Truhen, Deckel dreht um y 0,40 / z −0,28), `Trank` + `Trank_Korken`, `Zauberrolle`, `KeyGold`, `Muenze`.

## Kreaturen (alle mit Clips Idle 2,8 s, Move 0,82 s, Attack 0,89 s; kein Hit, kein Death)
| Schlüssel | Datei | Knochen | Dreiecke | Ausholen | Reichweite | Trefferpunkt |
| --- | --- | --- | --- | --- | --- | --- |
| imp | CinderImp | 17 | 3.744 | 0,42 s | 1,4 | Dreizack |
| spitter | EmberCobra | 6 | 2.194 | 0,70 s | 12 | Glutball ab y 0,95, 0,5 vor der Mitte |
| hound | HellHound | 13 | 3.402 | 0,38 s | 1,6 | Biss |
| brute | MagmaBrute | 13 | 3.096 | 0,70 s | 2,1 | Faust |
| watcher | SolarWatcher | 4 | 2.448 | 0,80 s | 13 | Glutball, schwebt 0,9 |

Angriffsclips laufen mit Tempo 1,2: Der Treffer liegt im Clip bei Ausholen × 1,2 (0,50 / 0,84 / 0,46 / 0,84 / 0,96 s).
Tiere (`fauna.js`): fire_wing 11 Knochen, ember_newt 29, cinder_crab 17, ash_kite 10; Clips Idle, Fly bzw. Walk, Death.
Azgoroth und Phönixdrache: schon High Poly, bleiben mit allen Effekten unverändert.

## Effekte der übrigen Gegner
`hglut` (RuneFX `hoellenglut`, teilt sich die Salve mit Azgoroth) ist das einzige Geschoss; Nahkämpfer hatten gar keinen Effekt. Bodenzeichen (`l3wedge`, `l3erupt`, `ring` …) gehören alle zu Azgoroth.

## Gemessen vor dem Umbau (Dreiecke / Zeichenaufrufe, volle Qualität)
Start 150.340 / 28 · Raum 150.342 / 29 · Gang 71.061 / 16 · Mündung 142.145 / 27 · Vorsprung 144.469 / 28 · Insel 138.924 / 26 · Plattform 123.292 / 29 · Thron 140.932 / 34 · Becken 148.927 / 32
