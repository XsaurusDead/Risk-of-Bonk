"""Dreiecke je Bauzeile: python3 zaehl.py Name art"""
import sys, traceback, collections, glob, importlib, os, numpy as np, zlib
import besenbau; from besenbau import *
for f in sorted(glob.glob(HIER + '/g_*.py')): importlib.import_module(os.path.basename(f)[:-3])
n, art = sys.argv[1:3]; e = besenbau.REG[n]; S.art = art; S.q = {'voll': 1.0, 'pc': e.get('pc', .72), 'q': e.get('q', .40)}[art]; S.fq = e.get('fq', .3); S.rng = np.random.default_rng(zlib.crc32(n.encode())); Z = collections.Counter(); alt = Stab.teil, Stab.__iadd__, Besen.entlang
def merke(m):
    t = [q for q in traceback.extract_stack() if 'besenteile' in q.filename or '/g_' in q.filename]; Z[' > '.join(f'{os.path.basename(q.filename)[:2]}{q.lineno}' for q in t[-2:]) + ' ' + t[-1].name] += len(m.F)
def teil(s, m, k): merke(m); return alt[0](s, m, k)
def iadd(s, m): merke(m); return alt[1](s, m)
def ent(s, m, *a, **k): merke(m); return alt[2](s, m, *a, **k)
Besen.teil, Besen.__iadd__, Besen.entlang = teil, iadd, ent; a = Besen(n, e['de'], e['farbe'], 'Besen', e['note']); e['fn'](a); print(sum(Z.values())); [print(v, k) for k, v in Z.most_common(16)]
