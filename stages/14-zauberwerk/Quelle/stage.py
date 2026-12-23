"""Zauberwerk (alle Zauber): Vorsatz, Atlas und Stoffe. Der Atlas borgt seine Streifen aus den fertigen Atlanten der fünf Stages."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
PFX = 'ZW'; NAME = 'zauberwerk'; TITEL = 'Zauberwerk'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([('rinde', 192, 2.4, 0.225), ('moos', 80, 1.2, 0.047), ('blatt', 128, 1.0, 0.0625), ('pilz', 64, 0.8, 0.025), ('eis', 192, 1.6, 0.15), ('stein', 192, 1.6, 0.15), ('kristall', 96, 1.0, 0.047), ('knochen', 96, 0.8, 0.0375),
    ('eisen', 64, 1.0, 0.031), ('lack', 96, 1.0, 0.047), ('metall', 96, 0.8, 0.0375), ('sandstein', 192, 1.6, 0.15), ('goldschrift', 128, 1.6, 0.10), ('obsidian', 128, 1.6, 0.10), ('lava', 192, 1.6, 0.15), ('eiche', 96, 1.6, 0.075), ('weiss', 16, 0.8, 0.00625)])
grund.ALIAS.update(halm='blatt', bluete='pilz', papier='weiss', samt='pilz', leder='eiche', seil='eiche', erde='moos', stroh='rinde', gold='metall', nuss='eiche', schnitz='eiche', seiten='weiss', stick='pilz')
# leucht: alles, was glüht (Eis, Kristall, Lava, Sterne): das Spiel macht das Leuchten aus der Eckfarbe. geist: durchscheinende Wesen und Lichtklingen,
# ihre Farbe kommt ganz aus der Farbwelt des Zaubers, die Eckfarbe gibt nur die Helligkeit vor (v2/js/zauberwerk.js)
grund.einrichten(PFX, STREIFEN, {'leucht': dict(name='ZW_Leucht', tex=True, rough=0.22, emissive=(0.05, 0.05, 0.05)), 'geist': dict(name='ZW_Geist', rough=0.3, emissive=(0.12, 0.10, 0.18))})
import textur; textur.STREIFEN.setdefault('erde', STREIFEN['moos'])
QUELLE = {'rinde': ('1-morgenhain/MH', 'rinde'), 'moos': ('1-morgenhain/MH', 'moos'), 'blatt': ('1-morgenhain/MH', 'blatt'), 'pilz': ('1-morgenhain/MH', 'pilz'), 'eis': ('2-reifkrone/RK', 'eis'), 'stein': ('3-erzherz/EH', 'stein'), 'kristall': ('3-erzherz/EH', 'kristall'),
    'knochen': ('3-erzherz/EH', 'knochen'), 'eisen': ('3-erzherz/EH', 'eisen'), 'lack': ('3-erzherz/EH', 'lack'), 'metall': ('3-erzherz/EH', 'metall'), 'eiche': ('3-erzherz/EH', 'eiche'), 'sandstein': ('4-duenenglanz/DG', 'stein'), 'goldschrift': ('4-duenenglanz/DG', 'gold'),
    'obsidian': ('5-glutthron/GT', 'obsidian'), 'lava': ('5-glutthron/GT', 'lava')}


def _lage(pfad):
    """Streifentabelle einer anderen Stage aus deren stage.py lesen, ohne sie auszuführen."""
    import re; d, p = pfad.split('/'); t = open(os.path.join(ZIEL, '..', d, 'Quelle', 'stage.py'), encoding='utf8').read(); i = t.index('muster.belegen(['); return muster.belegen([(n, int(h), 0, 0) for n, h in re.findall(r"\('(\w+)', (\d+), [\d.]+, [\d.]+\)", t[i:t.index('])', i) + 2])])


def atlas():
    import numpy as np; from PIL import Image; W = 2048; F = np.full((W, W, 3), 255, np.uint8); N = np.zeros((W, W, 3), np.uint8); N[:] = (128, 128, 255); cache = {}
    for n, (y, h, _, _) in STREIFEN.items():
        if n not in QUELLE: continue
        p, q = QUELLE[n]
        if p not in cache: d, v = p.split('/'); cache[p] = _lage(p), *[np.asarray(Image.open(os.path.join(ZIEL, '..', d, 'Texturen', f'{v}_{k}.png')).convert('RGB')) for k in ('Farbe', 'Relief')]
        L, f, r = cache[p]; y0, h0 = L[q][:2]
        if h0 < h: raise SystemExit(f'{n}: Streifen {q} ist nur {h0} hoch')
        o = y0 + (h0 - h) // 2 if n not in ('blatt', 'pilz', 'goldschrift') else y0; F[y:y + h] = f[o:o + h]; N[y:y + h] = r[o:o + h]
    return F, N


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); os.makedirs(d, exist_ok=True); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
    print('Atlas fertig')
