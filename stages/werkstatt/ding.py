"""Modell-Klasse der Stage-Pakete: wie Asset (Mondschloss), dazu wiegende Pflanzenteile, Fernstufen und Punkte am Holz (für Nester)."""
import numpy as np
import bau, asset
from bau import M, S, MATS, lin, TAU
from asset import Asset, Motion, DUR, STOFFE, pendelt
from gltf import GLB, qfix

# Stufe -> (Feinheit S.q, Anteil der Blätter und Halme). voll = Einzeldatei; pc / q = nah; ..m = mittlere Entfernung; ..f = Ferne
STUFEN = {'voll': (1.0, 1.0), 'pc': (0.62, 0.30), 'pcm': (0.30, 0.11), 'pcf': (0.14, 0.030), 'q': (0.30, 0.10), 'qm': (0.20, 0.045), 'qf': (0.12, 0.013)}
S.art = 'voll'; S.misch = 0.0   # misch: feinere Quest-Fassung zwischen q (0) und pc (1), gesetzt von bauen.py (MISCH=0.5)


def anteil(): return STUFEN[S.art][1]
def fern(): return S.art in ('pcf', 'qf')
def mittel(): return S.art in ('pcm', 'qm')
def nah(): return S.art in ('voll', 'pc', 'q')
def je(**k):
    """Wert je Stufe: je(voll=9, pc=6, q=3) – fehlt eine Stufe, gilt die nächstgröbere bekannte."""
    for n in {'voll': ('voll',), 'pc': ('pc', 'voll'), 'pcm': ('pcm', 'q', 'pc', 'voll'), 'pcf': ('pcf', 'pcm', 'q', 'pc', 'voll'), 'q': ('q', 'pcm', 'pc', 'voll'), 'qm': ('qm', 'pcm', 'q', 'pc', 'voll'), 'qf': ('qf', 'pcf', 'qm', 'q', 'pc', 'voll')}[S.art]:
        if n in k:
            w = k[n]; p = k.get('pc', k.get('voll'))
            if S.misch and S.art == 'q' and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (w, p)): z = w + (p - w) * S.misch; return int(round(z)) if isinstance(w, int) and isinstance(p, int) else z
            return w
    return next(iter(k.values()))


class Ding(Asset):
    def __init__(s, *a, **k): s.schatten = k.pop('schatten', True); super().__init__(*a, **k); s.wiegt = []; s.holz = []
    def wiege(s, m, pivot=(0, 0, 0), grad=1.5, cyc=3, axis=(0, 0, 1), ph=0.0):
        """Teil, das der Wind im Spiel über den Shader bewegt; in der Einzeldatei bekommt es einen eigenen Knoten im Clip „Idle“."""
        s.wiegt.append(dict(m=m, pivot=np.asarray(pivot, float), mo=pendelt(grad, cyc, axis, ph=ph))); return s
    def netze(s): return super().netze() + [w['m'] for w in s.wiegt]
    @property
    def bewegt(s): return bool(s.teile or s.tuecher or s.wiegt)
    def arten(s): return sorted(set(super().arten()) | ({'wind'} if s.wiegt else set()))
    def backen(s, strahlen=40):
        """Umgebungsschatten; Laub und Gras bekommen ihn nur zu gut einem Drittel (ihr Licht ist schon in den Farben angelegt)."""
        if not s.schatten: return s
        N = s.netze(); vor = [m.C.copy() for m in N]; super().backen(strahlen); gr = [MATS.index(k) for k in ('laub', 'gras')]
        for m, c in zip(N, vor):
            if not len(m.F): continue
            i = np.zeros(len(m.P), bool); i[m.F[np.isin(m.K, gr)].ravel()] = True; m.C[i] = c[i] * 0.62 + m.C[i] * 0.38; f = np.zeros(len(m.P), bool); f[m.F[m.K == MATS.index('fenster')].ravel()] = True; m.C[f] = c[f]   # Scheibenfarbe bleibt genau (daran erkennt das Spiel die Fenster)
        return s

    def ausmisten(s, strahlen=26):
        if not s.schatten: return 0
        w = s.wiegt; s.wiegt = []; f = s.fest; s.fest = f + sum((x['m'] for x in w), M()) if w else f; n = super().ausmisten(strahlen)
        return n   # Wiegendes liegt danach im festen Teil (so erwartet es das Kit)

    def knoten(s, g, cache, clip=False, name=None):
        n0 = s.name; w = s.wiegt; f = s.fest
        if name: s.name = name
        if clip: s.teile = s.teile + [dict(m=x['m'], pivot=x['pivot'], mo=x['mo'], name=f'{asset.PFX}{s.name}_Wind{i}') for i, x in enumerate(w)]
        elif w: s.fest = f + sum((x['m'] for x in w), M())
        s.wiegt = []; r = super().knoten(g, cache, clip)
        if s.holz: g.j['nodes'][r].setdefault('extras', {})['holz'] = [[round(float(q), 2) for q in p] for p in s.holz]
        s.wiegt = w; s.fest = f; s.name = n0
        if clip and w: s.teile = s.teile[:-len(w)]
        return r

    def einzeln(s, pfad):
        g = SchlankGLB(); tx = {}; P = asset.PFX; alt = {k: STOFFE[k]['double'] for k in ('laub', 'gras')}
        for k in alt: STOFFE[k]['double'] = False
        sich = s.wiegt, s.fest; s.wiegt = [{**w, 'm': beidseitig(w['m'])} for w in s.wiegt]; s.fest = beidseitig(s.fest)
        def tex(n):
            if n not in tx: tx[n] = g.textur(uri=n + '.jpg', name=n)
            return tx[n]
        s.knoten(g, stoffe(g, lambda: tex(P + 'Farbe'), lambda: tex(P + 'Relief')), clip=True); s.wiegt, s.fest = sich
        for k, v in alt.items(): STOFFE[k]['double'] = v
        return g.save(pfad)


def beidseitig(m):
    """Blätter und Halme von beiden Seiten zeigen, mit derselben Normale (sonst sind die Rückseiten in Betrachtern fast schwarz)."""
    i = np.isin(m.K, [MATS.index(k) for k in ('laub', 'gras')])
    if not i.any(): return m
    m = m.kopie(); m.F = np.vstack([m.F, m.F[i][:, ::-1]]); m.K = np.r_[m.K, m.K[i]]; return m


class SchlankGLB(GLB):
    """Normalen in 8 Bit (KHR_mesh_quantization) und Eckfarben in 8 Bit: ein Drittel kleinere Dateien, überall lesbar."""
    def mesh(s, name, prims):
        for p in prims: p['schlank'] = True
        return super().mesh(name, prims)
    def acc(s, arr, ctype=5126, normalized=False, target=None, minmax=False):
        a = np.asarray(arr)
        if target == 34962 and not minmax and ctype == 5126 and a.ndim == 2 and a.shape[1] == 3 and s._normale(a):
            b = np.zeros((len(a), 4), np.int8); l = np.linalg.norm(a, axis=1, keepdims=True); b[:, :3] = np.round(a / np.maximum(l, 1e-9) * 127); v = s._view(b.tobytes(), target); s.j['bufferViews'][v]['byteStride'] = 4
            s.ext.add('KHR_mesh_quantization'); s.req.add('KHR_mesh_quantization'); s.j['accessors'].append({'bufferView': v, 'componentType': 5120, 'normalized': True, 'count': len(a), 'type': 'VEC3'}); return len(s.j['accessors']) - 1
        if target == 34962 and normalized and ctype == 5123: return super().acc(np.round(a / 257.0), 5121, True, target, minmax) if a.shape[1] == 4 else super().acc(arr, ctype, normalized, target, minmax)
        return super().acc(arr, ctype, normalized, target, minmax)
    @staticmethod
    def _normale(a): q = a[:: max(1, len(a) // 64)]; return bool(np.all(np.abs(np.linalg.norm(q, axis=1) - 1) < 1e-3))


def stoffe(g, farbe, relief=None):
    c = {}
    def f(k):
        if k not in c:
            d = STOFFE[k]; t = d.get('tex'); c[k] = g.material(d['name'], emissive=d.get('emissive', (0, 0, 0)), rough=d['rough'], double=d.get('double', False), base_tex=farbe() if t else None, normal_tex=relief() if t and relief and not d.get('glatt') else None)
        return c[k]
    return f
