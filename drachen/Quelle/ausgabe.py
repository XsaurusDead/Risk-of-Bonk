"""Zwischenstand -> GLB: python3 ausgabe.py lava|phoenix pc|mobil <ziel.glb> [ohne]  (ohne = ohne Bewegungen, zum Ansehen)"""
import sys, os, pickle, importlib
import numpy as np
from glb import Glb
ZW = os.environ.get('ZWISCHEN', '/tmp/claude-0/s/770833075347/scratchpad/dr/zw'); NAME = {'koerper': 'Koerper', 'teile': 'Teile', 'haut': 'Haut', 'federn': 'Federn'}


def schreiben(wer, art, ziel, clips=()):
    z = pickle.load(open(f'{ZW}/{wer}_{art}.pkl', 'rb')); g = Glb(); S = importlib.import_module('skelett'); g.skelett(S.lava() if wer == 'lava' else S.phoenix())
    for k, n in z['netze'].items():
        c, e, r = z['bilder'][k]; q = 88 if art == 'pc' else 84
        if art == 'mobil': e = e[::2, ::2] if e.shape[0] > 1024 else e
        m = g.stoff(NAME[k], g.bild(c, q), g.bild(r, q), g.bild(e, q)); g.haut(NAME[k], g.netz(NAME[k], n['V'], n['N'], n['uv'], n['T'], m, n['J'], n['W'], n['C'], n.get('extra')))
    for c in clips: g.bewegung(*c)
    b = g.schreiben(ziel); print(ziel, b // 1024, 'KB', sum(len(n['T']) for n in z['netze'].values()), 'Dreiecke'); return z


if __name__ == '__main__':
    clips = [] if 'ohne' in sys.argv else importlib.import_module('clips').alle(sys.argv[1], sys.argv[2]); schreiben(*sys.argv[1:4], clips)
