"""Alle Modelle prüfen: verkehrte Dreiecke, kaputte Zahlen, Farben, Bewegungen (Clip nahtlos). python3 pruef_alle.py [Stufe]"""
import sys, warnings; warnings.filterwarnings('ignore')
import numpy as np, multiprocessing as mp, bauen, teile
def eins(j):
    n, q = j; _, _, a, _ = bauen.eins(j); f = []
    for i, m in enumerate(a.netze()):
        if not len(m.F): continue
        blatt = any(p['m'] is m and p['mo'] and p['mo'].kind == 'blaettern' for p in a.teile) and q < 0.9
        fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); l = np.linalg.norm(fn, axis=1); s = (fn * m.N[m.F].sum(1)).sum(1) / np.maximum(l, 1e-15)
        k = int((s[l > 1e-9] < -0.6).sum()); f += [f'{k} verkehrt in Netz {i}'] if k and not blatt else []
        if not (np.isfinite(m.P).all() and np.isfinite(m.N).all() and np.isfinite(m.U).all() and np.isfinite(m.C).all()): f.append(f'NaN in Netz {i}')
        if m.C.min() < 0 or m.C.max() > 1: f.append(f'Farbe außerhalb in Netz {i}')
        g = np.abs(np.linalg.norm(m.N[np.unique(m.F)], axis=1) - 1).max(); f += [f'Normale {g:.2f} in Netz {i}'] if g > 0.02 else []
    for p in a.teile:
        if p['mo'] and p['mo'].kind not in ('dampf', 'funken', 'tropfen'):
            x, y = p['mo'](0.0), p['mo'](12.0); d = max(np.abs(np.asarray(x[k]) - np.asarray(y[k])).max() if k != 'r' else min(np.abs(np.asarray(x[k]) - np.asarray(y[k])).max(), np.abs(np.asarray(x[k]) + np.asarray(y[k])).max()) for k in x); f += [f'Clip springt um {d:.3f}'] if d > 1e-3 else []
    return n, a.tris(), len(a.teile) + len(a.tuecher), f
if __name__ == '__main__':
    q = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    with mp.get_context('fork').Pool(2 if q < 0.9 else 3) as p: R = p.map(eins, [(n, q) for n in teile.REG], 4)
    for n, t, b, f in R:
        if f: print(n, f)
    print('Stufe', q, 'Modelle', len(R), 'Dreiecke', sum(r[1] for r in R), 'bewegte Teile', sum(r[2] for r in R), 'mit Fund', sum(bool(r[3]) for r in R))
