"""README.md und Katalog.png aus manifest.json schreiben."""
import json, os
from PIL import Image, ImageDraw, ImageFont
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = json.load(open(f'{Z}/manifest.json'))['modelle']; nf = lambda n: f'{n:,}'.replace(',', '.') if n else '–'
G = list(dict.fromkeys(m['gruppe'] for m in M))
def liste():
    o = []
    for g in G:
        o += [f'### {g}', '', '| Modell | Datei | Bewegung | im Schloss | Dreiecke | PC | Quest |', '| --- | --- | --- | --- | --- | --- | --- |']
        for m in M:
            if m['gruppe'] == g: o.append(f"| {m['titel']} | `{m['name']}` | {m['bewegung'] or '–'} | {m['imSchloss'] or '–'} | {nf(m['dreiecke']['einzeln'])} | {nf(m['dreiecke']['pc'])} | {nf(m['dreiecke']['quest'])} |")
        o.append('')
    return '\n'.join(o)
K = f'''# Mondschloss · alle Bausteine des Magierschlosses in High Poly

Ersatz für jedes Modell, das im Hub von Runenwächter 2 (`v2/`) steht: Betten, Bücherregale, Tische, Kamine, Leuchter, Banner, Pflanzen und alles, was bisher aus einfachen Quadern im Code gebaut war (Geländer, Treppen, Balken, Kuppel, Fenster, Rahmen, Fernrohr, Luftschiffe, Händler). {len(M)} Modelle, {sum(bool(m['clips']) for m in M)} davon animiert.

![Katalog](Katalog.png)

| vorher | nachher |
| --- | --- |
| ![Halle vorher](Bilder/halle_vorher.jpg) | ![Halle nachher](Bilder/halle_nachher.jpg) |
| ![Kamin vorher](Bilder/kamin_vorher.jpg) | ![Kamin nachher](Bilder/kamin_nachher.jpg) |
| ![Zimmer vorher](Bilder/bett_vorher.jpg) | ![Zimmer nachher](Bilder/bett_nachher.jpg) |

## Ansehen

Im Paketordner `python3 -m http.server` starten und `http://localhost:8000/Mondschloss.html` öffnen.

## Inhalt

- `Modelle/`: {len(M)} einzelne GLB-Dateien in voller Auflösung, der Händler zusätzlich als Körper und Kopf. Sie teilen sich `MO_Farbe.jpg` und `MO_Relief.jpg` (2048 × 2048), die Bilder müssen im selben Ordner liegen.
- `v2/assets/mondschloss.glb` (13,7 MB, PC) und `mondschloss_mobil.glb` (3,9 MB, Quest): alle Bausteine in einer Datei, fertig gepackt fürs Spiel.
- `v2/js/`: die fünf fertigen Skripte. `Einbau/einbau.diff` zeigt nur die Änderungen.
- `Quelle/`: Bauprogramm in Python. `python3 bauen.py` baut die Einzeldateien, `--leicht --kit` dazu die Quest-Einzelteile und beide Kits im Ordner `Bau/`. Die Kits danach mit `tools/assets/glb_pack.mjs` aus dem Spiel packen. `pruef_alle.py` prüft die Geometrie.
- `manifest.json`: Namen, Maße, Clips, Dreiecke und Anzahl im Schloss.

## Einbauen

Stand des Spiels: Commit `315da4e` auf `main`.

1. `git apply Einbau/einbau.diff` im Spielordner. Ist das Spiel noch auf `315da4e`, kann man stattdessen `v2/js/` kopieren.
2. `Einbau/mondschloss.js` nach `v2/js/` und die beiden Dateien aus `v2/assets/` nach `v2/assets/` kopieren.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen, sonst behalten Browser alte Skripte.

Ursprung, Maße und Ausrichtung entsprechen dem jeweiligen alten Baustein. Fehlen die Kit-Dateien, zeigt das Spiel das bisherige Schloss.

- **Bewegung:** läuft im Shader (`rfmove.js`) über die Daten in `extras`, ohne Skelett. Neu sind die Art `tuch` (10, hängender Stoff) und eine feste Phase als 14. Wert. Die Einzeldateien bringen dieselbe Bewegung als nahtlosen Clip `Idle` mit.
- **Zusatzclips:** Portal `Oeffnen`, Leiter `Rollen`, Händler `Winken`. Sie sind nur in den Einzeldateien, das Spiel löst sie noch nicht aus.
- **Farben:** Material `MO_Farbstoff` lässt sich einfärben (Vorhänge, Banner, Sessel, Teppiche, Luftschiffe, Globusdrachen).

## Leistung

Dreiecke im Bild, gemessen im laufenden Spiel:

| Ansicht | vorher | PC neu | Quest neu | Zeichenaufrufe vorher → PC neu |
| --- | --- | --- | --- | --- |
| Halle | 209.569 | 1.590.103 | 333.549 | 134 → 138 |
| Kamin | 51.142 | 318.191 | 80.543 | 49 → 72 |
| Treppe und Regale | 74.138 | 722.218 | 150.338 | 56 → 78 |
| Laden | 49.427 | 384.974 | 91.676 | 50 → 78 |
| Zimmer | 46.389 | 421.077 | 93.826 | 54 → 73 |
| Zimmer mit Blick in die Halle | 179.658 | 1.515.958 | 305.153 | 128 → 143 |
| Empore | 227.995 | 1.952.441 | 391.130 | 137 → 140 |
| Globus | 146.328 | 1.061.922 | 229.394 | 106 → 119 |

Drei Quest-Ansichten liegen über dem Ziel von 250.000 Dreiecken aus `docs/DESIGN.md`. **Auf einer echten Brille ist das noch nicht getestet.** Ruckelt es dort, hilft ein kleinerer Wert für `LEICHT` in `Quelle/bauen.py`.

## Nicht enthalten

Weltkarte auf dem Globus, Bossfiguren im Bestiarium, Magierfiguren, Zauberstäbe, Trophäen, Gemälde, Boden- und Wandtexturen sowie die Anzeigetafeln. Sie bleiben, wie sie sind.

## Geprüft

- Geometrie aller 100 Bauteile (der Händler besteht im Kit aus Körper und Kopf) in drei Detailstufen: keine Befunde.
- Khronos glTF Validator: 0 Fehler in Einzeldateien und Kits. Hinweise nur, dass die Tangenten zur Laufzeit berechnet werden.
- Schloss in acht Ansichten auf PC- und Quest-Einstellung geladen, ohne Fehler in der Konsole; zusätzlich ohne Kit-Dateien.

## Alle Modelle

'''
open(f'{Z}/README.md', 'w').write(K + liste())
k = Image.open(f'{Z}/Bilder/kacheln.jpg').convert('RGB'); s, h, t = 10, 160, 26
o = Image.new('RGB', (2000, 10 * (h + t)), '#1c2140'); d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
for i, m in enumerate(M):
    x, y = i % s * 200, i // s; o.paste(k.crop((x, y * h, x + 200, y * h + h)), (x, y * (h + t))); n = m['titel']
    while d.textlength(n, f) > 190: n = n[:-2].rstrip() + '…'
    d.text((x + 100, y * (h + t) + h + 11), n, '#f5f3ff', f, 'mm')
o.save(f'{Z}/Katalog.png', optimize=True); print(o.size)
