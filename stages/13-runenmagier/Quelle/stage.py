"""Runenmagier (Figuren-Paket): Vorsatz und Atlas. Der Atlas borgt seine Streifen aus den fertigen Atlanten der Stages."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
PFX = 'RM'; NAME = 'runenmagier'; TITEL = 'Runenmagier'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
STREIFEN = muster.belegen([('samt', 128, 1.0, 0.0625), ('leder', 48, 0.8, 0.01875), ('metall', 96, 0.8, 0.0375), ('seil', 32, 0.25, 0.012), ('eiche', 256, 1.6, 0.20), ('rinde', 256, 2.4, 0.30), ('blatt', 128, 1.0, 0.0625), ('halm', 64, 1.0, 0.03125), ('papier', 64, 0.8, 0.025),
    ('knochen', 96, 0.8, 0.0375), ('kristall', 96, 1.0, 0.047), ('eisen', 64, 1.0, 0.031), ('eis', 192, 1.6, 0.15), ('weiss', 16, 0.8, 0.00625)])
grund.ALIAS.update(gold='metall', nuss='eiche', schnitz='eiche', seiten='papier', stick='samt', bluete='papier', pilz='papier', moos='blatt')
grund.einrichten(PFX, STREIFEN)
MH, RK, EH = '1-morgenhain/MH', '2-reifkrone/RK', '3-erzherz/EH'
QUELLE = {**{k: (MH, k) for k in ('samt', 'leder', 'metall', 'seil', 'eiche', 'rinde', 'blatt', 'halm', 'papier')}, **{k: (EH, k) for k in ('knochen', 'kristall', 'eisen')}, 'eis': (RK, 'eis')}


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
        for Q, A in ((F, f), (N, r)): Q[y:y + h] = np.asarray(Image.fromarray(A[y0:y0 + h0]).resize((W, h), Image.LANCZOS))
    return F, N


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); os.makedirs(d, exist_ok=True)
    for a, k in ((f, 'Farbe'), (n, 'Relief')): Image.fromarray(a).save(f'{d}/{PFX}_{k}.png')
    print('Atlas fertig', {k: v[:2] for k, v in STREIFEN.items()})
