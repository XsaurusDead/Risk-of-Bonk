# Angriffe der Kohlemine: Clips und Effekte

## Regeln zum Einbau
- Effekte liegen unter `v2/assets/spells/<id>/<id>.glb|.json` im RuneFX-Format, Übersicht in `v2/assets/spells/erzherz.json`. Die Kennungen haben **keinen Unterstrich** (`ehhieb`, nicht `eh_hieb`), weil `loadRune()` nur `[a-z0-9]` annimmt.
- Jeden Effekt gibt es zweimal mit gleichen Phasen und Zeiten: `<id>` für den PC, `<id>q` für die Quest. Auswahl beim Laden: `const E = (id) => leicht ? id + 'q' : id`.
- Zum Clip passt der Faktor 1,2 (view.js spielt Angriffe so ab): **Treffer im Clip = Ausholen der Simulation × 1,2**. Die Clips sind darauf gebaut, das Tempo bitte nicht ändern.
- `area` läuft im Player ohne Angabe als Schleife. Wo unten „einmal“ steht, `loop: false` mitgeben; wo „Schleife“ steht, `life` mitgeben.
- Vorn ist bei allen Effekten −Z, bei den Figuren +Z: `yaw: v.root.rotation.y + Math.PI`, Geschosse und Kegel über `dir`.

## Morl, der Grubenwächter (`SkeletonCoalMiner`, look `waechter`)
```js
waechter: { idle: 'Idle', walk: 'Move', run: 'Move', attack: 'Attack', hit: 'Hit', death: 'Death',
  attacks: ['Attack_Hieb', 'Attack_Sprung', 'Attack_Wirbel', 'Attack_Totenruf', 'Attack_Steinschlag', 'Attack_Raserei'] }
```
Die Reihenfolge entspricht `e.atk` in level3.js. Die alten Clipnamen `Idle`, `Move`, `Attack` gibt es weiter (`Attack` = `Attack_Hieb`).

| e.atk | Angriff | Clip (Dauer) | Treffer im Clip | Effekt / Phase | Wann | Ort und Maß |
|---|---|---|---|---|---|---|
| 0 | Hieb | `Attack_Hieb` 1,35 s | 0,78 s | `ehhieb/area` (einmal), `ehhieb/impact` | bei „swing“ | area am Boss, y +0,9, scale 3,8; impact 2,6 m davor am Boden, scale 1,4 |
| 1 | Sprung | `Attack_Sprung` 2,35 s | Absprung 0,90, Landung 1,74 s | `ehsprung/cast`, `ehsprung/area` (einmal) | cast beim Wechsel auf Zuschlagen, area bei „thud“ r 3,8 | cast am Absprungort, scale 2; area am Ziel, scale 3,8 |
| 2 | Wirbel | `Attack_Wirbel` 2,05 s | 1,32 s | `ehwirbel/area` (Schleife, life 0,65), `ehwirbel/impact` | area 0,45 s nach Beginn des Ausholens, impact bei „thud“ r 5,2 | am Boss, area scale [4.2, 3, 4.2], impact scale 5,2 |
| 2 in Raserei | Wirbel, zweite Welle | `Attack_Wirbel_Raserei` 3,15 s | 1,32 und 2,52 s | wie oben, dazu zweites `ehwirbel/impact` | zweites „thud“ r 8,4 | scale 8,4 |
| 3 | Totenruf | `Attack_Totenruf` 2,6 s | 1,44 s | `ehtotenruf/area` (einmal), je Kumpel `ehtotenruf/impact` | area beim Ausholen, impact bei „rise“ | area am Boss, scale 4; impact am Grabort, scale 1 |
| 4 | Steinschlag | `Attack_Steinschlag` 1,95 s | 1,08 s | `ehsteinschlag/area` (Schleife, life = d), `/flight` (Schleife), `/impact` | „steinschlag“ mit d; flight in den letzten 0,45 s; impact bei „thud“ r 2,1 | area scale 2,1; flight mit `dir` (0, −1, 0) von der Firste, scale 1,5; impact scale 2,1 |
| 5 | Raserei (50 %) | `Attack_Raserei` 2,9 s | 1,68 s | `ehraserei/cast`, `ehraserei/area` (einmal) | cast beim Ausholen, area beim Ende des Ausholens | cast scale 3,1 (Körperhöhe); area scale 6 |
| – | Schrei / Auftritt | `Schrei` 2,3 s | 0,74 s | `ehschrei/cast`, `ehschrei/area` (einmal) | bei „roar“ | cast am Mund (y +2,2 × look.s) mit `dir` nach vorn, scale 1,3; area scale 5 |
| – | Treffer | `Hit` 0,5 s | – | – | – | – |
| – | Tod | `Death` 3,2 s | Aufprall 2,06 s | wahlweise `ehsprung/cast` | 2,06 s nach Beginn | scale 1,6 |

- `Attack_Wirbel_Raserei` ist ein Zusatz. Dafür braucht die Raserei einen eigenen Index, zum Beispiel `e.atk = rage ? 6 : 2` in `aiWaechter` und den Clip als siebten Eintrag in `attacks`. Ohne diese Änderung läuft in Raserei der einfache Wirbel, die zweite Welle ist dann nur Effekt.
- Beim Sprung hebt weiter das Spiel die Figur an (`e.jump`), der Clip bewegt nur den Körper.
- Bewegliche Zusatzknochen (Laterne, Kiepe, Halstuch, Taschen, Schlüsselbund) sind in den Clips fertig ausgerechnet, es ist kein Code nötig.

## Übrige Gegner
| Gegner | Effekt / Phase | Wann | Ort und Maß |
|---|---|---|---|
| Kumpel (`CryptKnight`) | `ehgruftschlag/area` (einmal), `/impact` | Zuschlagen nach 0,5 s | area am Gegner y +0,8, scale 1,8; impact 1,1 m davor, y +1 |
| Kumpel bricht aus dem Boden | `ehtotenruf/impact` | „rise“ (1,6 s) | am Ort, scale 0,9 |
| Laternengeist (`LanternWraith`) | `ehirrlicht/cast`, `/flight` (Schleife), `/impact` | Ausholen 0,75 s, Geschoss `irrlicht`, Treffer | cast an der Laterne, scale 0,8; flight als Geschoss (Kern 0,17 m), scale 1,2; impact scale 0,9 |
| Amethystskorpion | `ehstich/cast`, `/impact` | Ausholen 0,45 s, Treffer | cast vom Stachel mit `dir` zum Ziel, scale 1,2; impact scale 0,8 |
| Höhlenfledermaus (`CaveBat`) | `ehbiss/cast`, `/impact` | Ausholen 0,3 s, Treffer | am Maul mit `dir` nach vorn, scale 0,7 |
| Truhenschnapper (`VaultMimic`) | `ehschnapp/cast`, `/impact` | Ausholen 0,4 s, Treffer | 0,8 m davor, y +0,6 |

## Gefahren und Warnungen
| Ereignis | Effekt / Phase | Maß |
|---|---|---|
| `ring` (r, d) | `ehbann/area` (Schleife, life = d) | scale r; bei Steinschlag stattdessen `ehsteinschlag/area` |
| `m2dampf` | `ehdampf/cast` (Schleife) als Vorwarnung, `ehdampf/area` (Schleife) als Strahl | scale = Länge des Strahls, `dir` = Richtung |
| Lore prallt auf (`m2lore`) | `ehbruch/impact` | scale 1,5 |
| Einbrechender Bohlenboden (`m2knarren`) | `ehbruch/area` (einmal) | scale = Halbmesser des Felds |
| Falle, Tropfstein (`thud`) | `ehsteinschlag/impact` | scale r |

## Hinweise zum Modell
- `k_boss.py` baut mit `wesenbau.py` alle drei Fassungen; die Quest-Fassung entsteht aus einem eigenen, sparsamen Formensatz (`morl(quest=True)`), nicht durch Vereinfachen der PC-Fassung.
- Ohne laufenden Clip lodern die Flammen in der Kiepe voll. In den Clips steuert sie der Knochen `Korbglut`: aus im Alltag, hoch in Raserei, Schrei und Totenruf. Ebenso leben Augenfeuer (`Wisch±1`), Kerzen (`Kerze0–2`) und das Erzherz (`Herz`) in jedem Clip.
- Im Tod fallen Helm, Hacke und Laterne auf eigenen Bahnen neben den Körper. Vor dem Auflösen also mindestens die 3,2 s des Clips abwarten.
