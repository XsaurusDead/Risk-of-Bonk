# Schatzkammer: Beute, Hände, Robe und Schutzhüllen

Alles, was der Spieler aufhebt, trägt und in der Hand hat, ist neu: beide Tränke, vier Schriftrollen nach Seltenheit, Münzen, Schlüssel und Seele. Dazu kommen zwei Handschuhe mit beweglichen Fingern, eine Robe mit Gürtel und drei Schutzhüllen. Das sind 18 Modelle mit zusammen 1,2 Mio. Dreiecken in voller Fassung.

![Alle 18 Teile](Katalog.jpg)

Film aus Ebene 1, in der VR-Hand: `Bilder/film_schatzkammer.mp4`.

## Was sich ändert

- **Beute:** springt mit Schwung heraus, schwebt und dreht sich zum Spieler. Beim Einsammeln fliegt sie im Bogen zur Brust. Seltene Rollen und der Schlüssel haben eine Lichtsäule in ihrer Farbe.
- **Tränke:** hängen in VR mit dem Hals in den Haltern am Gürtel, Heiltränke links, Manatränke rechts, und pendeln. Der Korken löst sich und fällt herunter, beim Trinken sinkt der Saft.
- **Hände:** Die rechte Hand hält den Zauberstab. Die linke hält das Buch oder eine Flasche und ballt sich beim Greifen. 15 Fingergelenke, acht Haltungen, weiche Übergänge. Die Runenadern nehmen die Farbe des Zaubers an.
- **Robe und Gürtel (neu):** Wer an sich herunterschaut, sieht seine Robe in den Farben der Verkleidung. Der Rock schwingt nach, die Stiefel laufen mit, die Oberarme verbinden Schulter und Hand.
- **Schutzhüllen:** Schutzschild als Wabenkugel mit Bannringen, Nachtschleier aus Nebelbändern, Steinhaut aus kreisenden Runenplatten. Vorher waren das drei durchsichtige Kugeln.
- **Ebene 4:** Die 30 Kiesel aus dem alten Bausatz sind durch `DG_Kiesel` ersetzt.

## Inhalt

- `v2/js/beute.js` (neu): lädt die Modelle, `Fundstueck` (Modell mit Bewegung) und `Beutestueck` (Aufspringen, Schweben, Einsammeln).
- `v2/js/haende.js` (neu): `Hand`, die Lagen an Stab, Buch und Flasche und der Stoff mit den Farben der Verkleidung.
- `v2/js/leib.js` (neu): `Leib` mit Robe, Gürtel und Oberarmen.
- `v2/js/main.js`, `rig.js`, `view.js`, `casting.js`, `staebe.js`, `layout4.js`, `vorrat.js`: Anschluss daran.
- `v2/assets/schatzkammer/`: je Modell eine Datei für PC und eine für die Quest (`_mobil`). Farbbild und Relief kommen aus `assets/zauberstaebe/`.
- `Modelle/`: Einzelmodelle in voller Fassung. `Quelle/`: baut Modelle und Dokumentation, benutzt den Baukasten aus `../15-zauberstaebe/Quelle`.

## Einbauen

Der Patch setzt auf dem Paket Zauberstäbe auf (`main` bei `ed9d80c`, dann Stage 5, 4, 3, 2, Bosskampf, Minibosse, Endboss, Sternenwerk, Weltenkarte, Runenmagier, Zauberwerk, Zauberstäbe).

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ist schon neu erzeugt. Nur wenn du seitdem andere Modelle ergänzt hast, `node tools/vorladen.cjs` noch einmal laufen lassen.

- **Regeln unverändert:** Wirkung, Fundmengen und Steuerung bleiben, wie sie waren. Nur die Tränke hängen jetzt an festen Haltern rund um die Hüfte statt frei vor dem Bauch.
- **Fehlt eine Datei,** bleibt das bisherige Modell sichtbar. Fehlen Hände oder Robe, geht es ohne sie weiter.
- **Robe:** wird nur gezeichnet, wenn der Blick nach unten geht. Mitspieler sehen weiterhin den Runenmagier, nicht diese Robe.
- **Neues Fundstück:** Eintrag in `FUND` und `PICK_ART` in `beute.js`, Datei gleichen Namens unter `assets/schatzkammer/`.

## Gemessen

- Beide Hände brauchen auf der Quest 21.000 Dreiecke und vier Zeichenaufrufe, am PC 106.000. Robe, Gürtel und Oberarme kommen nur beim Blick nach unten dazu: 22.000 Dreiecke auf der Quest, 97.000 am PC.
- Quest-Fassung mit Blick nach vorn: Ebene 4 mit 231.000 Dreiecken und 94 Aufrufen, Ebene 1 am Start mit 466.000 und 116. Dort waren es vorher schon 442.000. Ebene 1 bekommt in einem der nächsten Pakete eine leichtere Quest-Fassung.
- PC: Ebene 2 mit 647.000 Dreiecken und 114 Aufrufen, Ebene 1 am Start mit 1,22 Mio. und 123.

## Geprüft

- Mit nachgestellter VR-Hand: Trank vom Gürtel genommen, entkorkt, getrunken und abgezogen. Buch zu und offen in der Hand, alle Beutearten in der Welt, alle drei Schutzhüllen.
- PC im Schloss und in Ebene 2, Quest-Fassung in den Ebenen 1, 3 und 4, ohne Fehlermeldung.
- Ohne den Ordner `schatzkammer` erscheinen die alten Modelle, das Spiel läuft weiter.
- Patch auf einer frischen Kopie eingespielt: Ergebnis gleicht der geprüften Fassung Datei für Datei.
- **Nicht geprüft:** echte Brille und Mehrspieler mit zwei Geräten. Ob die Tränke am Gürtel bequem zu greifen sind, zeigt erst die Brille.

## Alle Modelle

### Beute

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Goldener Schlüssel | `SK_Schluessel` | Schwingen schlagen, Steine drehen sich | 46.074 | 29.900 | 7.876 |
| Schriftrolle | `SK_Rolle_0` | Pergament rollt sich ein und aus | 30.376 | 18.324 | 4.296 |
| Seltene Schriftrolle | `SK_Rolle_1` | Pergament und Bänder wehen, Zeichen leuchten | 68.360 | 39.560 | 9.680 |
| Epische Schriftrolle | `SK_Rolle_2` | Amethyste kreisen, Krallen und Bänder bewegen sich | 86.586 | 44.664 | 10.392 |
| Legendäre Schriftrolle | `SK_Rolle_3` | Vier Schwingen schlagen, Bänder wehen | 81.046 | 48.000 | 11.840 |
| Münzen | `SK_Muenzen` | Drei Münzen kreisen und drehen sich, Glanz blitzt | 77.352 | 10.944 | 4.044 |
| Seele | `SK_Seele` | Schwebt, blinzelt und flackert | 27.050 | 8.994 | 1.155 |
| Lichtsäule | `SK_Strahl` | Bänder winden sich, Sterne steigen | 7.088 | 2.756 | 726 |

### Tränke und Gürtel

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Heiltrank | `SK_Heiltrank` | Saft schwappt und wirbelt, Bläschen steigen, der Korken lässt sich ziehen | 45.796 | 24.326 | 5.849 |
| Manatrank | `SK_Manatrank` | Saft wirbelt, zwei Ringe kreisen, Bläschen steigen | 23.600 | 14.121 | 4.681 |
| Magiergürtel | `SK_Guertel` | Sonnenschnalle dreht sich, Beutel, Buch und Schärpen schwingen mit dem Schritt | 112.684 | 33.894 | 9.659 |

### Hände und Robe

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Rechter Handschuh | `SK_Hand_R` | 15 Fingergelenke, acht Haltungen, schwingender Ärmel | 146.418 | 52.996 | 10.554 |
| Linker Handschuh | `SK_Hand_L` | 15 Fingergelenke, acht Haltungen, schwingender Ärmel | 146.418 | 52.996 | 10.554 |
| Magierrobe | `SK_Robe` | Rock schwingt mit, Stiefel laufen mit | 270.052 | 39.199 | 7.189 |
| Puffärmel | `SK_Oberarm` | Streckt sich mit dem Arm | 37.328 | 11.904 | 2.467 |

### Schutzhüllen

| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |
| --- | --- | --- | --- | --- | --- |
| Schutzhülle | `SK_Huelle_Schild` | Waben drehen sich, zwei Bannringe kreisen | 10.904 | 6.340 | 2.128 |
| Nachtschleier | `SK_Huelle_Schleier` | Nebelbänder winden sich, Monde und Federn treiben | 7.464 | 3.752 | 715 |
| Steinhaut | `SK_Huelle_Stein` | Runenplatten und Brocken kreisen | 9.076 | 8.082 | 4.511 |

