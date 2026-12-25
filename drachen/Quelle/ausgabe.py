"""Zwischenstand -> GLB: python3 ausgabe.py lava|phoenix pc|mobil <ziel.glb> [ohne]  (ohne = ohne Bewegungen, zum Ansehen)"""
import sys, os, pickle, importlib
import numpy as np
from glb import Glb
ZW = os.environ.get('ZWISCHEN', '/tmp/claude-0/s/770833075347/scratchpad/dr/zw'); NAME = {'koerper': 'Koerper', 'teile': 'Teile', 'haut': 'Haut', 'federn': 'Federn'}


def block(x, n):
    k = x.shape[0] // n; return x if k <= 1 else x.reshape(n, k, n, k, -1).mean((1, 3)).astype(x.dtype)


def schreiben(wer, art, ziel, clips=()):
    z = pickle.load(open(f'{ZW}/{wer}_{art}.pkl', 'rb')); g = Glb(); S = importlib.import_module('skelett'); g.skelett(S.lava() if wer == 'lava' else S.phoenix())
    if art == 'mobil' and wer == 'lava':   # Brille: Teile und Flughaut auf ein gemeinsames Bild, damit der Drache mit zwei Zeichenaufrufen auskommt
        a, b = z['netze'].pop('teile'), z['netze'].pop('haut'); p, q = z['bilder']['teile'], z['bilder']['haut']; f = lambda x, n: np.asarray(x)[::x.shape[0] // n, ::x.shape[1] // n] if x.shape[0] > n else np.asarray(x); hb = [block(x, 1024) for x in q]
        z['bilder']['teile'] = [np.concatenate([block(x, 1024), y], 1) for x, y in zip(p, hb)]; o = len(a['V']); u = np.concatenate([a['uv'] * [.5, 1], b['uv'] * [.5, 1] + [.5, 0]]); z['netze']['teile'] = dict({k: np.concatenate([a[k], b[k]]) for k in ('V', 'N', 'J', 'W', 'C')}, uv=u, T=np.concatenate([a['T'], b['T'] + o]))
    for k, n in z['netze'].items():
        c, e, r = z['bilder'][k]; q = 88 if art == 'pc' else 84
        if art == 'mobil': e = block(e, 512) if e.shape[0] == e.shape[1] else e
        m = g.stoff(NAME[k], g.bild(c, q), g.bild(r, q), g.bild(e, q)); g.haut(NAME[k], g.netz(NAME[k], n['V'], n['N'], n['uv'], n['T'], m, n['J'], n['W'], n['C'], n.get('extra')))
    for c in clips: g.bewegung(*c)
    b = g.schreiben(ziel); print(ziel, b // 1024, 'KB', sum(len(n['T']) for n in z['netze'].values()), 'Dreiecke'); return z


if __name__ == '__main__':
    clips = [] if 'ohne' in sys.argv else importlib.import_module('clips').alle(sys.argv[1], sys.argv[2], [x[4:] for x in sys.argv if x.startswith('nur=')][0].split(',') if any(x.startswith('nur=') for x in sys.argv) else None); schreiben(*sys.argv[1:4], clips)
