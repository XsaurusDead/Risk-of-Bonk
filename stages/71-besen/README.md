# Paket 71: Flugbesen, sechs Grundformen (Auftrag 1a)

![Links Ruhe, rechts volle Fahrt](Bilder.jpg)

## Was drin ist

| Rang | Name | Form | Eigene Bewegung | Schweif |
|---|---|---|---|---|
| `gewoehnlich` | Reisigbesen | krummer Haselstock, Birkenreisig, Strohkissen mit Flicken | Laterne pendelt, Zweig biegt sich im Wind | Windstreifen, Herbstblätter |
| `selten` | Silberschweif | blau gebeizte Eiche, Silberdraht, Mauersegler am Bug | vier Federflossen steuern mit, Kopf blickt in die Kurve, Schnabel | blaue Windbänder, Federn |
| `episch` | Amethystkralle | Dornenranken um einen Lichtkern, Kristallschweif | Kralle öffnet sich in Fahrt, Amethyst schwebt, Splitter kreisen | Blitze, Splitter |
| `legendaer` | Phönixschwinge | Goldphönix mit Federkrone | große Schwingen schlagen, Krone legt sich an | Feuer |
| `mythisch` | Drachenwyrm | der Besen ist ein Drache | Hautflügel, Kiefer reißt in Fahrt auf, Glut im Rachen, Beine legen sich an | dunkles Feuer, Glut |
| `goettlich` | Himmelsthron | Elfenbein und Gold, Heiligenschein | vier Himmelsreife kreisen um eine Sonne, sechs Schwingen | Goldseide, Sterne |

Alle haben Sattel und zwei Steigbügel (pendeln, legen sich im Wind nach hinten). Der Schweif schwingt gegen die Kurve und flattert je nach Tempo.

## Einbauen (gegen main `824c816`)

1. `Einbau/v2/js/besenbild.js` kopieren (ersetzt den Platzhalter; **neu im Vorrat**).
2. `Einbau/code.diff` anwenden: nur `staebe.js`, zwei Zeilen (`Funkenflug` und `istLeicht` werden exportiert).
3. `Einbau/v2/assets/besen/` kopieren (12 Dateien, 4,9 MB, Meshopt, noch ohne RWZ1).
4. `vorrat.js` und Fassung neu erzeugen. Wer möchte: die Besen nicht in den Vorrat nehmen, geladen wird nur der gerittene.

## Aufruf

```js
import { macheBesen, ladeBesen, SKINS, RAENGE } from './besenbild.js';
const b = macheBesen('legendaer', 0);        // skin 0 = Grundform, 1–10 = Skins
szene.add(b.root);                           // root ist sofort da, das Modell kommt nach (b.bereit)
b.update(dt, t, { v, steig, kurve, auf });   // jedes Bild; t = dieselbe Uhr wie bei den Stäben (time)
b.schub();                                   // Schub von Hand, z. B. beim Beschleunigen
b.dispose();
```

- **Maße:** Flug nach −Z, Sitz im Ursprung, Oberseite des Sattels bei y ≈ +0,05 m, Länge rund 1,95 m, Steigbügel bis y = −0,33 m.
- `v` 0..1, `steig` −1..1 (hoch ist +), `kurve` −1..1 (**rechts ist +**), `auf` 0..1. Fehlende Werte: `auf` = 1, sonst 0.
- `auf` von 0 nach 1: Der Besen wächst, rollt sich ein, steigt 30 cm hoch und löst bei 0,6 den Schub aus. Rückwärts genauso, so verschwindet er. Schön sind etwa 0,7 s.
- Das Modell neigt sich selbst um bis zu 14° in die Kurve und 6° in den Steigflug. Bitte nur dazugeben, was darüber hinausgehen soll. Die Kamera hängt nicht daran.
- Funken und Schweifband hängen am `root`, liegen aber in Weltkoordinaten. Sie laufen also richtig nach, auch bei Mitspielern. Nach einem Sprung über 4 m beginnt das Band neu.
- Steht der Besen (Laden, Museum) und `v` ist über 0, weht der Schweif trotzdem. Für die Auslage reicht `update(dt, t, { v: 0.6 })`.
- `SKINS[rang]` enthält schon **alle elf Namen und Farben**. Die Modelle 1–10 kommen mit Paket 72. Bis dahin zeigt ein Skin die Grundform mit seinem eigenen Schweif (dabei je eine 404-Zeile in der Konsole).
- **Vorwärmen:** Das Schweifband ist ein neuer Shader. Ein Besen im `warmer.run({ more: … })` erspart den Ruckler beim ersten Aufsteigen: `const p = macheBesen('goettlich'); await p.bereit; p.update(.1, time, { v: 1 }); p.update(.1, time + .1, { v: 1 });`

## Technik

- Je Besen vier Zeichenbefehle: Körper, Licht, Funken, Schweifband. Stoffe, Bilder und Shader sind die der Zauberstäbe, es kommt **keine Textur** dazu.
- Brille 8.000 bis 11.300 Dreiecke, PC 18.000 bis 46.000. Brille 23 bis 41 Knochen.
- Kein Shader benutzt `cameraPosition`.

## Geprüft

- PC-Fassung: alle sechs in Ruhe, Fahrt, Kurve, Steigflug, Aufsteigen und aus der Sicht des Reiters, ohne Fehler und Warnungen. Brillenfassung: alle sechs in Ruhe (nachgeholt mit Paket 72).
- Nicht geprüft: im laufenden Spiel (dort baut gerade der CEO), VR-Turbo, echte Quest.

## Neu bauen

`cd Quelle; BAU=<Ordner> python3 besenbau.py '*_0'`, danach `glb_pack_fein.mjs` aus `Quelle` (Lagen und UV 14 Bit, Normalen 8 Bit). `zaehl.py <Name> q` zeigt, wohin die Dreiecke gehen.
