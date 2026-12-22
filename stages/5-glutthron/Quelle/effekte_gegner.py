"""Angriffseffekte der Gegner von Ebene 5 im RuneFX-Format (gate_<phase>, Gelenke <phase>_<i>, Stoffe Core und Glow): gt_dreizack, gt_biss, gt_faust,
gt_natter, gt_sonne, gt_mal. Vorbild und Grundformen: azgoroth/Quelle/effekte.py. Neu sind Ketten: Ein Netz hängt an mehreren Gelenken entlang seines Laufs,
dadurch wachsen, schwingen und verglühen Bänder, Risse und Flammen der Länge nach, statt nur als Ganzes größer zu werden.
Flug, Stoß und Biss zeigen nach -Z, Flächen haben Radius 1 und liegen bei y = 0; was unter y = 0 liegt, verdeckt der Boden.
Aufruf: python3 effekte_gegner.py [ids]   (BAU, MESHOPT und RW gesetzt; packt mit glb_pack.mjs und legt nach v2/assets/spells/ ab, mit --probe nur nach $BAU)"""
import json, os, sys
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(HIER, '..', '..', '..', 'azgoroth', 'Quelle')))
from gltf import GLB, quat_euler, quat_to_mat, qfix
from sdf import vnormals, worley, rot
import effekte as vb
from effekte import hexc, ease, out, pop, ramp, gridF, kugel

GLUT = [(0, '#fff4c8'), (0.18, '#ffc850'), (0.46, '#ff7a1c'), (0.76, '#e02a08'), (1, '#6a0e04')]
GIFT = [(0, '#fffcd0'), (0.2, '#f6ec5c'), (0.44, '#c4c41c'), (0.70, '#e0700c'), (1, '#6e1404')]
LACHE = [(0, '#fffbd0'), (0.22, '#f8e84e'), (0.45, '#e8920f'), (0.75, '#b03206'), (1, '#3c0c04')]
HAUT = [(0, '#100c06'), (0.45, '#2c2410'), (0.8, '#574a1c'), (1, '#8c7a34')]
SOL = [(0, '#fffbe6'), (0.24, '#ffe680'), (0.54, '#ffb428'), (0.84, '#ff6a10'), (1, '#9a2204')]
rnd = lambda s: np.random.default_rng(s)
sch = lambda u, a, b: float(ease((u - a) / (b - a)))
zu = lambda x: np.clip(x, 0, 1)
S3 = lambda *k: np.array(k, float)


def feder(x, w=11.0, d=5.0):
    """Einschwingen 0 -> 1 mit Überschwung."""
    return 0.0 if x <= 0 else 1 - np.exp(-d * x) * np.cos(w * x)


class N:
    """Netz mit Farbe, Deckung und Laufwert U (0..1) für Ketten."""
    def __init__(s, V, F, C, A=1.0, U=0.0):
        s.V = np.asarray(V, float).reshape(-1, 3); s.F = np.asarray(F, np.int64).reshape(-1, 3); n = len(s.V); f = lambda x, k: np.broadcast_to(np.asarray(x, float), k).copy(); s.C, s.A, s.U = f(C, (n, 3)), f(A, (n,)), f(U, (n,))
    def __add__(s, o): return N(np.vstack([s.V, o.V]), np.vstack([s.F, o.F + len(s.V)]), np.vstack([s.C, o.C]), np.r_[s.A, o.A], np.r_[s.U, o.U])
    def t(s, *d): return N(s.V + np.array(d, float), s.F, s.C, s.A, s.U)
    def s(s, *k): return N(s.V * np.array(k, float), s.F, s.C, s.A, s.U)
    def r(s, x=0, y=0, z=0): return N(s.V @ rot(x, y, z).T, s.F, s.C, s.A, s.U)
    def u(s, f): return N(s.V, s.F, s.C, s.A, f(s.V) if callable(f) else f)
    def a(s, k): return N(s.V, s.F, s.C, s.A * k, s.U)


def V_(m): return N(m.V, m.F, m.C, m.A)          # Netz des Vorbilds übernehmen
def summe(ms):
    ms = list(ms); o = np.cumsum([0] + [len(m.V) for m in ms]); return N(np.vstack([m.V for m in ms]), np.vstack([m.F + k for m, k in zip(ms, o)]), np.vstack([m.C for m in ms]), np.concatenate([m.A for m in ms]), np.concatenate([m.U for m in ms]))
puff = lambda *a, **k: V_(vb.puff(*a, **k)); scheibe = lambda *a, **k: V_(vb.scheibe(*a, **k)); welle = lambda *a, **k: V_(vb.welle(*a, **k))
def zunge(L=1.0, *a, **k): m = V_(vb.zunge(L, *a, **k)); return m.u(zu(m.V[:, 1] / L))


def rahmen(P, oben=None):
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    if oben is not None: S = np.cross(np.broadcast_to(np.asarray(oben, float), P.shape), d); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12; return S, np.cross(d, S)
    x = np.array([0, 1, 0.]) if abs(d[0, 1]) < 0.9 else np.array([1., 0, 0]); S = [np.cross(x, d[0])]; S[0] /= np.linalg.norm(S[0])
    for i in range(1, len(P)): v = S[-1] - d[i] * (S[-1] @ d[i]); S.append(v / (np.linalg.norm(v) + 1e-12))
    S = np.array(S); return S, np.cross(d, S)


def band(P, w, st=GLUT, a=1.0, nv=5, blatt=1, oben=None, quer=0.8, kern=1.6):
    """Leuchtband entlang P; w und a je Punkt; Ränder laufen aus; blatt = gekreuzte Lagen; U = Lauf."""
    P = np.asarray(P, float); n = len(P); S, B = rahmen(P, oben); q = np.linspace(-1, 1, nv); w = np.broadcast_to(np.asarray(w, float), n); a = np.broadcast_to(np.asarray(a, float), n); ms = []; uu = np.repeat(np.linspace(0, 1, n), nv); vv = np.tile(np.abs(q), n)
    for k in range(blatt):
        an = np.pi * k / blatt; s = np.cos(an) * S + np.sin(an) * B; ms.append(N((P[:, None] + s[:, None] * (w[:, None] * q)[..., None]).reshape(-1, 3), gridF(n, nv), ramp(zu(vv * quer + uu * (1 - quer)), st), np.repeat(a, nv) * (1 - vv ** kern), uu))
    return summe(ms)


LICHT = np.array([0.32, 0.84, 0.44]); LICHT /= np.linalg.norm(LICHT)
schein = lambda Nn: 0.42 + 0.62 * np.clip(Nn @ LICHT, 0, 1) + 0.12 * np.clip(-Nn[:, 1], 0, 1)
BAS = [(0, '#120c0c'), (0.4, '#271c1a'), (0.75, '#433430'), (1, '#6e5b51')]


def rausch(P, f=1.0, seed=0):
    r = rnd(seed + 900); return sum(np.sin(P @ (r.normal(size=3) * f * k) + r.uniform(0, 6)) / k for k in (1, 1.9, 3.1, 4.7)) / 2.0


def adern(V, zelle, seed=1, b=0.10):
    """Feine Risslinien (Zellgrenzen), 1 = Mitte der Ader."""
    f1, f2, _ = worley(V + seed * 1.7, zelle, seed); return zu(1 - (f2 - f1) / (b * zelle)) ** 1.3


def rohr(P, rad, n=8, farbe=None, flach=1.0, rille=0.0, oben=None):
    """Körper entlang P mit Radius je Punkt, flach = Verhältnis der Querachsen, rille = Längsrillen; farbe(u, phi, Normalen, V) -> RGB."""
    P = np.asarray(P, float); m = len(P); S, B = rahmen(P, oben); ph = np.linspace(0, 2 * np.pi, n, endpoint=False); rad = np.broadcast_to(np.asarray(rad, float), m); k = 1 + rille * np.cos(ph * max(2, n // 2))
    V = (P[:, None] + rad[:, None, None] * k[None, :, None] * (np.cos(ph)[None, :, None] * S[:, None] + flach * np.sin(ph)[None, :, None] * B[:, None])).reshape(-1, 3); F = gridF(m, n, True); Nn = vnormals(V, F); u = np.repeat(np.linspace(0, 1, m), n)
    if np.mean(np.sum(Nn * (V - np.repeat(P, n, 0)), 1)) < 0: F = F[:, ::-1]; Nn = -Nn
    return N(V, F, farbe(u, np.tile(ph, m), Nn, V), 1.0, u)


def glueh(k, Nn, st=GLUT, dunkel=BAS, grund=0.5):
    """Basalt/Eisen, das mit k (0..1) in Glut übergeht."""
    k = zu(k)[:, None]; return ramp(np.clip(grund * schein(Nn) + 0.1, 0, 1), dunkel) * (1 - k) + ramp(1 - k[:, 0] ** 0.8, st) * k


def kante(V, F, farbe):
    """Flach schattierte Fassung: jede Fläche mit eigenen Ecken."""
    T = np.asarray(V)[F].reshape(-1, 3); G = np.arange(len(T)).reshape(-1, 3); q = np.cross(T[1::3] - T[::3], T[2::3] - T[::3]); q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-12; return N(T, G, farbe(T, np.repeat(q, 3, 0)))


def splitter(r=0.05, seed=1, heiss=0.5, n=13):
    """Scharfkantiger Basaltsplitter: konvexe Hülle, glühende Bruchflächen."""
    from scipy.spatial import ConvexHull
    g = rnd(seed); P = g.normal(size=(n, 3)); P /= np.linalg.norm(P, axis=1, keepdims=True) * g.uniform(1, 1.35, (n, 1)); P *= np.array([1, 1.5, 0.75]); H = ConvexHull(P); F = H.simplices.copy(); q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); w = np.sum(q * H.equations[:, :3], 1) < 0; F[w] = F[w][:, ::-1]; ax = g.normal(size=3); ax /= np.linalg.norm(ax)
    return kante(P * r, F, lambda T, Q: glueh((np.clip(Q @ ax * 1.6 - 0.35, 0, 1) * heiss + 0.25 * heiss * np.clip(T @ ax / r, 0, 1)), Q))


def saeule(h=0.4, r=0.06, seed=1, kaputt=0.5, heiss=0.42, seg=4, ringe=9, glatt=False):
    """Sechseckige Basaltsäule: gefaste Kanten, Querrisse, schräg gebrochener Kopf, glühender Fuß."""
    g = rnd(seed); n = 6 * seg; ph = np.arange(n) / n * 2 * np.pi; hexr = np.cos(np.pi / 6) / np.cos((ph % (np.pi / 3)) - np.pi / 6); hexr = np.minimum(hexr, 1.0 - 0.035); hexr *= 1 + 0.05 * np.sin(np.floor(ph / (np.pi / 3) + .5) * 2.7 + seed)
    y = np.sort(np.r_[np.linspace(0, 1, ringe), 0.36, 0.38, 0.40, 0.68, 0.70, 0.72]); k = np.ones(len(y)); k[np.isin(np.round(y, 2), (0.38, 0.70))] = 0.93; k *= 1.06 - 0.16 * y; dx = np.cumsum(g.normal(0, 0.012, (len(y), 2)), 0); tilt = g.uniform(-1, 1, 2) * kaputt
    R = [(yy, kk) for yy, kk in zip(y, k)] + [(1.012, k[-1] * 0.9), (1.02, k[-1] * 0.62), (0.985 + 0.05 * g.random(), k[-1] * 0.3), (1.0, 0.001)]; dx = np.vstack([dx, np.repeat(dx[-1:], 4, 0)]); V = []
    for (yy, kk), d in zip(R, dx): x = r * kk * hexr * np.cos(ph) + r * d[0]; z = r * kk * hexr * np.sin(ph) + r * d[1]; V.append(np.stack([x, h * yy + zu(yy * 1.6 - 0.6) * (tilt[0] * x + tilt[1] * z), z], 1))
    V = np.vstack(V); F = gridF(len(R), n, True)[:, ::-1]; Nn = vnormals(V, F); t = V[:, 1] / h; ks = rausch(V / r, 1.2, seed); gl = 0.72 * zu(1 - t / heiss) ** 1.1 * (0.85 + 0.3 * ks); gl = np.maximum(gl, np.where(np.isin(np.repeat(np.round([a for a, _ in R], 2), n), (0.38, 0.70)), 0.75 * zu(1.1 - t), 0))
    return N(V, F, glueh(gl, Nn, grund=0.55 + 0.12 * ks[:, None][:, 0]), 1.0, zu(t))


def funke(L=0.1, w=0.011, st=((0, '#fffbe0'), (0.4, '#ffd060'), (1, '#ff6a14'))): return zunge(L, w, list(st), 1.0, 1, 7, 3, 2, 0.0)


def ausricht(d): d = np.asarray(d, float); d = d / np.linalg.norm(d); return np.degrees(np.arccos(np.clip(d[1], -1, 1))), np.degrees(np.arctan2(d[0], d[2]))


class FX(vb.FX):
    def phase(s, name, dur, loop=False, fps=30):
        p = dict(name=name, dur=dur, loop=loop, fps=fps, pcs=[], j=[]); s.ph.append(p)
        def add(m, glow, fn=None, pv=(0, 0, 0)):
            p['pcs'].append((m, glow, np.full((len(m.V), 2), len(p['j'])), np.tile([1.0, 0.0], (len(m.V), 1)))); p['j'].append((np.asarray(pv, float), fn or (lambda u: {})))
        def kette(m, glow, pv, fn):
            """pv: Drehpunkte (K, 3) entlang des Laufs; fn(u, v) liefert die Lage des Gelenks bei v = k/(K-1)."""
            pv = np.asarray(pv, float); K = len(pv); x = zu(m.U) * (K - 1); i = np.minimum(x.astype(int), K - 2); f = x - i; b = len(p['j']); p['pcs'].append((m, glow, np.stack([i, i + 1], 1) + b, np.stack([1 - f, f], 1)))
            for k in range(K): p['j'].append((pv[k], lambda u, v=k / (K - 1): fn(u, v)))
        add.kette = kette; return add

    def write(s, glb, js):
        g = GLB('RuneFX'); mats = [g.material('Core', rough=1.0, double=True, unlit=True), g.material('Glow', rough=1.0, double=True, unlit=True, blend=True)]; info, gates = {}, {}
        for p in s.ph:
            gate = g.node('gate_' + p['name']); g.j['nodes'][gate]['scale'] = [0, 0, 0]; J = [gate]; M = [np.eye(4)]; tris = 0; prims = []
            for i, (pv, _) in enumerate(p['j']): j = g.node(f"{p['name']}_{i}", t=pv); g.add_child(gate, j); J.append(j); m = np.eye(4); m[3, :3] = -pv; M.append(m)   # spaltenweise abgelegt
            for glow in (False, True):
                sel = [q for q in p['pcs'] if q[1] == glow]
                if not sel: continue
                m = summe(q[0] for q in sel); C = np.hstack([np.clip(m.C, 0, 1) ** 2.2, np.clip(m.A, 0, 1)[:, None]]); F = m.F; F = F[np.linalg.norm(np.cross(m.V[F[:, 1]] - m.V[F[:, 0]], m.V[F[:, 2]] - m.V[F[:, 0]]), axis=1) > 1e-12]; b = np.unique(F); neu = np.zeros(len(m.V), np.int64); neu[b] = np.arange(len(b)); tris += len(F)
                jj = np.zeros((len(m.V), 4), np.uint8); W = np.zeros((len(m.V), 4)); jj[:, :2] = np.vstack([q[2] for q in sel]) + 1; W[:, :2] = np.vstack([q[3] for q in sel]); prims.append({'pos': m.V[b], 'col': C[b], 'col16': True, 'joints': jj[b], 'weights': W[b], 'idx': neu[F], 'mat': mats[glow]})
            assert len(J) < 250, (s.id, p['name'], len(J)); sk = g.skin(J, [m.reshape(-1) for m in M], skeleton=gate); mn = g.node(p['name'], g.mesh(p['name'] + '_mesh', prims), skin=sk); g.j['scenes'][0]['nodes'] += [gate, mn]; gates[p['name']] = (gate, J); info[p['name']] = {'duration': round(p['dur'], 3), 'loop': p['loop'], 'triangles': tris}
        for p in s.ph:
            n = max(2, int(round(p['dur'] * p['fps'])) + 1); T = np.linspace(0, p['dur'], n); ch = [(gt, 'scale', np.array([0, p['dur']]), np.full((2, 3), 1.0 if o == p['name'] else 0.0), 'STEP') for o, (gt, _) in gates.items()]
            for i, (pv, fn) in enumerate(p['j']):
                S = [fn(t / p['dur']) for t in T]; j = gates[p['name']][1][i + 1]
                for pa, vals, ruhe, tol in (('translation', np.array([pv + np.asarray(q.get('t', (0, 0, 0)), float) for q in S]), pv, 4e-4), ('rotation', qfix([q['q'] if 'q' in q else quat_euler(*q.get('r', (0, 0, 0))) for q in S]), (0, 0, 0, 1), 1.5e-3), ('scale', np.array([np.broadcast_to(np.maximum(np.asarray(q.get('s', 1.0), float), 1e-4), 3) for q in S]), (1, 1, 1), 4e-3)):
                    if np.abs(vals - ruhe).max() < 1e-6: continue          # Ruhelage: kein Kanal
                    b = duenn(T, vals, tol); ch.append((j, pa, T[b], vals[b]))
            g.animation(p['name'], ch)
        g.save(glb); json.dump({'id': s.id, 'parts': [p['name'] for p in s.ph], 'frames': {}, 'fps': 30, 'additive': True, 'clips': info, 'blend': {'Core': 'opaque', 'Glow': 'additive'}}, open(js, 'w'), indent=2, ensure_ascii=False); return info


def duenn(T, X, tol):
    """Schlüsselbilder weglassen, die auf der Geraden zwischen ihren Nachbarn liegen."""
    b = {0, len(T) - 1}; st = [(0, len(T) - 1)]
    while st:
        a, e = st.pop()
        if e - a < 2: continue
        f = ((T[a + 1:e] - T[a]) / (T[e] - T[a]))[:, None]; d = np.abs(X[a + 1:e] - (X[a] * (1 - f) + X[e] * f)).max(1); i = int(d.argmax())
        if d[i] > tol: b.add(a + 1 + i); st += [(a, a + 1 + i), (a + 1 + i, e)]
    return np.array(sorted(b))


ALL = []
fx = lambda f: (ALL.append(f), f)[1]


def spruehen(add, n, R, seed, mitte=(0, 0, 0), keil=None, fall=0.8, L=0.09, w=0.011, s0=0.0, t1=0.8, st=None, hoch=0.3):
    """Funken fliegen auseinander, bremsen, fallen und verlöschen. keil = Richtung, um die sie streuen."""
    r = rnd(seed); m0 = np.asarray(mitte, float)
    for i in range(n):
        d = r.normal(size=3)
        if keil is not None: d = d * 0.42 + np.asarray(keil, float)
        else: d[1] = abs(d[1]) * 0.9 + hoch
        d /= np.linalg.norm(d); sp = R * r.uniform(0.45, 1.05); a0 = s0 + r.uniform(0, 0.08); g = r.uniform(0.7, 1.4); pit, yaw = ausricht(d); m = funke(L * g, w * g, *(() if st is None else (st,))).r(pit, 0, 0).r(0, yaw, 0)
        def f(u, d=d, sp=sp, a0=a0): x = zu((u - a0) / t1); return {'t': d * sp * out(x) - np.array([0, fall * x * x * sp, 0]), 's': 1.25 * pop(x, 0, 0.06, 0.4, 1.0)}
        add(m.t(*m0), True, f, m0)


def brocken_flug(add, n, R, seed, r0=(0.025, 0.05), hoehe=0.7, start=0.1, t1=0.75, heiss=0.6, s0=0.0):
    """Basaltsplitter im hohen Bogen: Aufprall, kleiner Hüpfer, versinken."""
    r = rnd(seed)
    for i in range(n):
        an = i / n * 2 * np.pi + r.uniform(-0.25, 0.25); v = R * r.uniform(0.55, 1.05); h = hoehe * r.uniform(0.5, 1.1); g = r.uniform(*r0); dr = r.uniform(-700, 700, 3); e = np.array([np.cos(an), 0, np.sin(an)]); a0 = s0 + r.uniform(0, 0.03)
        def f(u, e=e, v=v, h=h, dr=dr, a0=a0):
            x = zu((u - a0) / t1); y = 4 * h * (x / 0.7) * (1 - x / 0.7) if x < 0.7 else 0.22 * h * 4 * ((x - 0.7) / 0.3) * (1 - (x - 0.7) / 0.3); k = x if x < 0.7 else 0.7 + (x - 0.7) * 0.4
            return {'t': e * (start + (v - start) * k) + np.array([0, y + 0.012 - 0.12 * sch(u, a0 + t1 + 0.02, a0 + t1 + 0.16), 0]), 'r': dr * k, 's': sch(x, 0, 0.05)}
        add(splitter(g, seed * 50 + i, heiss), False, f)


# ------------------------------------------------------------------------------------------------------------------------------------ Dreizack
def zinke(P, B, D, farbe):
    """Klingenspitze mit Widerhaken entlang -Z ab P (Ansatz): rautenförmiger Querschnitt, Hohlkehle."""
    R = [(0.0, .30, .34), (-.10, .28, .34), (-.16, .32, .4), (-.13, .62, .42), (-.05, .98, .30), (-.06, 1.04, .22), (-.16, .93, .5), (-.30, .76, .72), (-.46, .56, .78), (-.62, .39, .66), (-.78, .24, .48), (-.92, .09, .22), (-1.0, .002, .002)]
    q = np.linspace(0, 2 * np.pi, 16, endpoint=False); c, s = np.cos(q), np.sin(q); k = 1 / (np.abs(c) ** 1.25 + np.abs(s) ** 1.25) ** (1 / 1.25); V = np.array([[B * w * k[i] * c[i], D * d * k[i] * s[i], z] for z, w, d in R for i in range(16)]); return V, R


def dreizack_form():
    ms = []; farbe = lambda z0, z1: (lambda u, ph, Nn, V: glueh(zu(zu((z0 - V[:, 2]) / (z0 - z1)) ** 2.6 * 0.55 + 0.75 * adern(V, 0.045, 2, 0.16) * zu(0.25 + 1.2 * (z0 - V[:, 2]) / (z0 - z1))), Nn, grund=0.75))
    f = farbe(0.5, -0.5); z = np.linspace(0.56, -0.12, 40); rr = 0.0135 * np.ones(40); rr[[4, 5, 14, 15, 24, 25, 33, 34]] = 0.021; rr[0] = 0.002; rr[1] = 0.017; rr[-2:] = 0.02; ms.append(rohr(np.stack([0 * z, 0 * z, z], 1), rr, 12, f, 1, 0.05))
    wd = [np.stack([0.0165 * np.cos(z[2:34] * 60 + k), 0.0165 * np.sin(z[2:34] * 60 + k), z[2:34]], 1) for k in (0, np.pi)]; ms += [rohr(w, 0.0045, 5, lambda u, ph, Nn, V: ramp(0.25 + 0.4 * (V[:, 2] + 0.5), GLUT)) for w in wd]       # glühende Wicklung
    for sx in (-1, 1):   # geschwungene Seitenzinken
        t = np.linspace(0, 1, 26); P = np.stack([sx * 0.165 * np.sin(t * np.pi / 2) ** 0.8 * (1 - 0.12 * t ** 4), 0.012 * np.sin(np.pi * t), -0.085 + 0.045 * np.sin(np.pi * t) - 0.225 * t ** 2.2], 1); ms.append(rohr(P, 0.0215 - 0.009 * t + 0.006 * np.exp(-((t - 0.35) / 0.05) ** 2), 10, f, 0.8)); t2 = np.linspace(0, 1, 14)
        for h in (0.38, 0.62): i = int(h * 25); ms.append(rohr(P[i] + np.stack([sx * (0.012 + 0.03 * t2), 0 * t2, 0.012 + 0.05 * t2 ** 1.6], 1), 0.009 * (1 - t2) + 0.0005, 6, f))     # Dornen außen
    ms.append(rohr(np.stack([0 * z[:12], 0 * z[:12], np.linspace(-0.1, -0.33, 12)], 1), np.r_[0.03, 0.032, 0.024, np.full(9, 0.0145)], 12, f)); ms.append(rohr(np.stack([0.022 * np.cos(np.linspace(0, 2 * np.pi, 25)), 0.022 * np.sin(np.linspace(0, 2 * np.pi, 25)), 0 * np.linspace(0, 1, 25) - 0.115], 1), 0.008, 7, f))
    for x, z0, L, B in ((0, -0.31, 0.31, 0.052), (-0.146, -0.295, 0.235, 0.042), (0.146, -0.295, 0.235, 0.042)):
        V, R = zinke(None, B, 0.022, None); V = V * np.array([1, 1, L]) + np.array([x, 0, z0]); F = gridF(len(R), 16, True); Nn = vnormals(V, F); Nn *= np.sign(np.mean(np.sum(Nn * (V - np.array([x, 0, z0 - L / 2])), 1))); mitte = np.exp(-(V[:, 0] - x) ** 2 / 0.00012) * 0.5; ms.append(N(V, F, glueh(zu(0.06 + 0.95 * zu((z0 - V[:, 2]) / L) ** 0.9 + 0.9 * mitte), Nn, grund=0.8)))
    return summe(ms)


@fx
def gt_dreizack():
    f = FX('gt_dreizack', 'Glutdreizack', 'Kegel', 'Stoß des Glutkobolds: Ein glühender Dreizack fährt aus der Faust nach -Z, die Spitzen treffen nach 0,14 s bei 1 m, Glutspiralen und Stoßkegel laufen mit, dann verglüht er vom Schaft zur Spitze (area). impact: drei Einstiche als Sternrisse mit Funken.')
    add = f.phase('area', 0.62); K = 8; m = dreizack_form(); u01 = lambda V: zu((0.56 - V[:, 2]) / 1.18); pv = np.stack([np.zeros(K), np.zeros(K), 0.56 - 1.18 * np.linspace(0, 1, K)], 1)
    stoss = lambda u: 0.42 - 0.80 * float(out((u - 0.02) / 0.21)) + 0.03 * np.sin(zu((u - 0.23) / 0.2) * 3 * np.pi) * (1 - zu((u - 0.23) / 0.2)) + 0.10 * sch(u, 0.45, 0.9)
    weg = lambda u, v: sch(u, 0.0, 0.05) * (1 - sch(u, 0.40 + 0.36 * v, 0.56 + 0.40 * v))
    dreh = lambda u: 0.0 if u > 0.22 else -70 * (1 - float(out(u / 0.22)))
    add.kette(m.u(u01), False, pv, lambda u, v: {'t': (0, 0, stoss(u)), 's': S3(1, 1, 1) * weg(u, v), 'r': (0, 0, dreh(u))})
    vorn = m.F[(m.V[m.F][:, :, 2] < -0.02).all(1)]; h = N(m.V, vorn, m.C).u(u01); Nn = vnormals(h.V, h.F); hue = N(h.V + Nn * np.sign(np.sum(Nn * (h.V * [1, 1, 0]), 1).mean() or 1) * 0.011, h.F, ramp(1 - 0.75 * h.U, GLUT), 0.02 + 0.13 * h.U ** 2, h.U); add.kette(hue, True, pv, lambda u, v: {'t': (0, 0, stoss(u)), 's': S3(1, 1, 1) * weg(u, v), 'r': (0, 0, dreh(u))})
    t = np.linspace(0, 1, 56); wq = np.sin(np.pi * zu(t * 0.96 + 0.02)) ** 0.7       # drei Spiralen auf dem Kegelmantel, ein Lauf
    sp = summe(band(np.stack([(0.045 + 0.30 * t ** 1.3) * np.cos(9.5 * t + k * 2.094), (0.045 + 0.30 * t ** 1.3) * np.sin(9.5 * t + k * 2.094), 0.04 - 1.02 * t], 1), (0.012 + 0.024 * t) * wq, GLUT, 0.85, 5, 2) for k in range(3)); KS = 9; pz = np.stack([np.zeros(KS), np.zeros(KS), 0.04 - 1.02 * np.linspace(0, 1, KS)], 1)
    add.kette(sp, True, pz, lambda u, v: {'s': S3(0.55 + 0.75 * zu((u - 0.2 * v) / 0.5), 0.55 + 0.75 * zu((u - 0.2 * v) / 0.5), 1) * pop(u, 0.02 + 0.20 * v, 0.07 + 0.20 * v, 0.24 + 0.22 * v, 0.50 + 0.26 * v), 'r': (0, 0, 150 * u)})
    t = np.linspace(0, 1, 26); st = summe(band(np.stack([x * (0.35 + 0.65 * t), 0 * t, 0.10 - e * t], 1), 0.026 * np.sin(np.pi * t ** 0.7) ** 0.8, [(0, '#fff8d8'), (0.35, '#ffc04a'), (1, '#f03a0a')], 0.9 * zu(t * 3), 5, 2) for x, e in ((0, 1.12), (-0.155, 0.98), (0.155, 0.98)))       # Stoßstriche der drei Spitzen
    add.kette(st, True, np.stack([np.zeros(6), np.zeros(6), 0.10 - 1.1 * np.linspace(0, 1, 6)], 1), lambda u, v: {'s': S3(1, 1, 1) * pop(u, 0.02 + 0.16 * v, 0.06 + 0.16 * v, 0.12 + 0.2 * v, 0.30 + 0.22 * v)})
    for k, (z, R, a0) in enumerate(((-0.45, 0.20, 0.10), (-0.72, 0.31, 0.16), (-0.97, 0.46, 0.22))):      # Stoßringe quer zur Bahn
        add(welle(1.0, 0.30, GLUT, 0.6, 72, 6, 0.0).r(90, 0, 0), True, lambda u, z=z, R=R, a0=a0: {'t': (0, 0, z - 0.06 * sch(u, a0, a0 + 0.3)), 's': S3(1, 1, 1.5) * R * (0.15 + 0.95 * float(out((u - a0) / 0.26))) * (u > a0) * (1 - sch(u, a0 + 0.12, a0 + 0.32)), 'r': (0, 0, 90 * u)})
    add(puff(0.17, a=0.75, seed=3, n=24, rings=6), True, lambda u: {'t': (0, 0, -1.0), 's': S3(1, 1, 0.7) * pop(u, 0.19, 0.25, 0.27, 0.5)}); spruehen(add, 16, 0.55, 21, (0, 0, -0.92), (0, 0.25, -0.8), 0.7, 0.10, 0.010, 0.2, 0.62); spruehen(add, 8, 0.3, 22, (0, 0, -0.4), None, 0.9, 0.06, 0.008, 0.12, 0.5); r = rnd(4)
    for k in range(9):  # vom Schaft lösen sich Glutflocken
        z = 0.35 - 0.16 * k; x, y = r.uniform(-0.03, 0.03, 2); add(splitter(0.012, k + 40, 1.0, 8), False, lambda u, z=z, x=x, y=y, a=0.42 + 0.05 * k: (lambda w: {'t': (x * (1 + 5 * w), y - 0.02 - 0.28 * w * w, z), 'r': (500 * w, 300 * w, 0), 's': pop(w, 0, 0.1, 0.4, 1.0)})(zu((u - a) / 0.42)))
    add = f.phase('impact', 0.6); t = np.linspace(0, 1, 12)
    for i, (x, g) in enumerate(((0, 1.0), (-0.17, 0.75), (0.17, 0.75))):       # Einstiche: Sternrisse in der XY-Ebene
        r = rnd(i + 7); star = summe(band(np.stack([np.cos(w) * t * l, np.sin(w) * t * l, 0.006 * np.sin(5 * t)], 1), 0.02 * (1 - t) ** 0.8 + 0.001, GLUT, 1 - t ** 3, 5, 1, (0, 0, 1)) for w, l in ((j / 9 * 6.283 + r.uniform(-.25, .25), g * (0.30 if j % 2 else 0.17) * r.uniform(0.8, 1.2)) for j in range(9))); add(star.t(x, 0, 0), True, lambda u, a=0.03 * i: {'s': S3(1, 1, 1) * float(out((u - a) / 0.14)) * (1 - sch(u, 0.42 + a, 0.9))}, (x, 0, 0)); add(welle(0.10 * g, 0.05, GLUT, 0.9, 32, 5, 0.0).r(90, 0, 0).t(x, 0, 0), True, lambda u, a=0.03 * i: {'s': (0.4 + 1.9 * float(out((u - a) / 0.35))) * (1 - sch(u, a + 0.18, a + 0.5))}, (x, 0, 0))
    add(puff(0.34, a=0.55, seed=5, n=28, rings=7), True, lambda u: {'s': (0.25 + 0.95 * float(out(u / 0.2))) * (1 - sch(u, 0.16, 0.6)), 'r': (0, 0, 60 * u)}); spruehen(add, 20, 0.75, 9, (0, 0, 0), None, 1.0, 0.09, 0.010, 0, 0.9, None, 0.1); fl = summe(zunge(0.36, 0.055, GLUT, 0.5, k + 31, 14, 5).r(58 + 24 * (k % 2), 60 * k, 0).r(90, 0, 0) for k in range(6)); add(fl, True, lambda u: {'s': pop(u, 0, 0.16, 0.24, 0.72), 'r': (0, 0, 35 * u)}); return f


# ------------------------------------------------------------------------------------------------------------------------------------ Biss
def bogen(ph, b=0.27, l=0.90): return np.stack([b * np.sign(np.cos(ph)) * np.abs(np.cos(ph)) ** 0.72, 0 * ph, -l * np.abs(np.sin(ph)) ** 0.86], -1)


def zahn(L, r, krumm=0.25, seed=1, n=12, m=14, st=GLUT):
    """Fangzahn nach unten (-Y), Spitze biegt sich nach +Z (zum Rachen): Rillen, dunkle Wurzel, weißglühende Spitze."""
    t = np.linspace(0, 1, m); P = np.stack([0 * t, -L * t, krumm * L * t ** 1.9], 1); return rohr(P, r * (1 - t ** 1.7) ** 0.85 * (1 + 0.18 * np.exp(-(t / 0.12) ** 2)) + 0.0004, n, lambda u, ph, Nn, V: glueh(0.30 + 0.75 * u ** 0.8 + 0.10 * np.cos(ph * n // 2), Nn, st, BAS, 0.8), 0.86, 0.07)


@fx
def gt_biss():
    f = FX('gt_biss', 'Glutbiss', 'Nahkampf', 'Biss des Höllenhunds: Ein Kiefer aus Glut reißt auf, schnappt nach 0,17 s zu, reißt zweimal hin und her und zerfällt Zahn für Zahn (area, 1 m nach -Z, 0,55 m breit). impact: Bisswunde aus zwei Zahnreihen mit Glutfunken.')
    add = f.phase('area', 0.72)
    auf = lambda u: 38 * (sch(u, 0.0, 0.11) - sch(u, 0.14, 0.235)) - 3.0 * np.sin(zu((u - 0.235) / 0.14) * 2 * np.pi) * (1 - zu((u - 0.235) / 0.14)) * (u > 0.235)
    gier = lambda u: 13 * np.sin(zu((u - 0.27) / 0.33) * 4 * np.pi) * (1 - 0.5 * zu((u - 0.27) / 0.33)); vor = lambda u: 0.13 - 0.13 * sch(u, 0.08, 0.235); K = 9
    def lage(p, u, o): R = rot(0, gier(u), 0) @ rot(o * auf(u), 0, 0); return R @ p + np.array([0, 0, vor(u)]), quat_euler_yx(gier(u), o * auf(u))
    def starr(o, p, fall=None, s=lambda u: 1.0):
        p = np.asarray(p, float)
        def g(u): t, q = lage(p, u, o); d = (0, 0, 0) if fall is None else fall(u); return {'t': t - p + np.asarray(d), 'q': q, 's': s(u)}
        return g
    for o in (1, -1):       # Ober- und Unterkiefer
        bk = 1.0 if o > 0 else 0.88; y0 = 0.105 * o; ph = np.linspace(0.02, np.pi - 0.02, 72); P = bogen(ph, 0.27 * bk, 0.90 * (1 if o > 0 else 0.95)); P[:, 1] = y0 + o * (0.045 * np.abs(np.cos(ph)) ** 2 + 0.02 * np.sin(ph) ** 6); rk = 0.019 + 0.016 * np.abs(np.cos(ph)) ** 1.4 + 0.007 * np.exp(-((np.abs(ph - np.pi / 2) - 0.285) / 0.07) ** 2); rk[[0, -1]] = 0.004; rk[[1, -2]] *= 0.7
        hz = lambda V: zu(1.05 * zu((0.030 - o * (V[:, 1] - y0)) / 0.055 - 0.18) ** 1.1 + 0.42 * np.exp(-((np.sin(V[:, 2] * 34 + 9 * V[:, 0] + 30 * o * (V[:, 1] - y0))) / 0.22) ** 2) * zu(0.75 - o * (V[:, 1] - y0) / 0.05)); kn = rohr(P, rk, 12, lambda u, w, Nn, V: glueh(hz(V), Nn, GLUT, BAS, 0.78), 1.55, 0.03, (0, 1, 0)); Ps = []
        for sx in (-1, 1):        # Knochendornen an der Außenkante, nach hinten geneigt
            for q0, l in ((0.62, 0.075), (0.86, 0.095), (1.10, 0.115)): c = bogen(np.array([np.pi / 2 + sx * q0]), 0.27 * bk, 0.90)[0]; t = np.linspace(0, 1, 9); d = np.array([-sx * 0.55, 0.35 * o, 0.8]); Q = c + [0, y0 + 0.02 * o, 0] + (t * l)[:, None] * d + np.stack([0 * t, o * 0.03 * t * t, 0 * t], 1); z = rohr(Q, 0.017 * (1 - t) ** 0.8 + 0.0004, 7, lambda u, w, Nn, V: glueh(u ** 1.8 * 0.9, Nn, GLUT, BAS, 0.95)); z.U[:] = (np.pi / 2 + sx * q0) / np.pi; Ps.append(z)
        kn = summe([kn] + Ps); pk = P[np.linspace(0, 71, K).astype(int)]; weg = lambda u, v: sch(u, 0, 0.06) * (1 - sch(u, 0.50 + 0.30 * abs(2 * v - 1), 0.68 + 0.30 * abs(2 * v - 1)))
        def kn_f(u, v, o=o, pk=pk): return starr(o, pk[int(round(v * (K - 1)))], None, lambda u: weg(u, v))(u)
        add.kette(kn, False, pk, kn_f); 
        zl = [(d * s, L, r) for s in (-1, 1) for d, L, r in ((0.055, 0.085, 0.015), (0.15, 0.10, 0.017), (0.285, 0.25 if o > 0 else 0.21, 0.031), (0.47, 0.095, 0.021), (0.64, 0.115, 0.025), (0.83, 0.12, 0.027), (1.03, 0.10, 0.026))]; r = rnd(3 + o)
        for i, (d, L, rz) in enumerate(zl):
            p = bogen(np.array([np.pi / 2 + d + (0.03 if o < 0 else 0)]), 0.27 * bk, 0.90 * (1 if o > 0 else 0.95))[0]; p[1] = y0 - 0.012 * o; fang = L > 0.2; z = zahn(L * (1.0 if o > 0 else 0.95), rz, 0.30, i, 14 if fang else 10, 18 if fang else 9).r(0, -np.degrees(d) * 0.5, 0)
            if o < 0: z = N(z.V * np.array([1, -1, 1]), z.F[:, ::-1], z.C)
            a0 = 0.56 + 0.05 * r.random() * 4 + (0.10 if fang else 0); dx = r.uniform(-0.05, 0.05); add(z.t(*p), False, starr(o, p, lambda u, a0=a0, dx=dx: (dx * zu((u - a0) / 0.3), -0.55 * zu((u - a0) / 0.3) ** 2, 0), lambda u, a0=a0: sch(u, 0.01, 0.07) * (1 - sch(u, a0 + 0.02, a0 + 0.2))), p)
    t = np.linspace(0, 1, 30); sch_ = [np.stack([x * (0.35 + 0.65 * np.sin(np.pi * zu(0.15 + 0.7 * t)) ** 0.6), 0.16 + h * t ** 0.62 + 0.05 * np.sin(7 * t), -0.86 + 0.84 * t], 1) for x, h in ((-0.12, 0.24), (0.12, 0.24), (-0.23, 0.10), (0.23, 0.10))]      # Schnauze und Schädel als Glutlinien
    sk = summe(band(P, 0.014 * np.sin(np.pi * zu(t * 0.95 + 0.04)) ** 0.5, GLUT, 0.8 * (1 - 0.4 * t), 5, 2) for P in sch_); pk = np.stack([0 * np.linspace(0, 1, 6), 0.16 + 0.25 * np.linspace(0, 1, 6) ** 0.62, -0.86 + 0.84 * np.linspace(0, 1, 6)], 1); kopf = lambda u, v: starr(1, pk[int(round(v * 5))], None, lambda u: sch(u, 0.05 * v, 0.06 + 0.05 * v) * (1 - sch(u, 0.42 + 0.2 * v, 0.6 + 0.2 * v)))(u); add.kette(sk, True, pk, kopf)
    t = np.linspace(0, 1, 24); f_kn = lambda u, w, Nn, V: glueh(0.62 * zu(-Nn[:, 1] * 1.3 + 0.1) + 0.55 * np.exp(-(np.sin(u * 26 + 2.2 * np.cos(2 * w)) / 0.20) ** 2) * zu(1.1 - np.abs(np.cos(w))), Nn, GLUT, BAS, 0.85); weg1 = lambda u: S3(1, 1, 1) * sch(u, 0.0, 0.07) * (1 - sch(u, 0.52, 0.72))
    nase = rohr(np.stack([0 * t, 0.135 + 0.235 * t ** 0.75 + 0.022 * np.sin(np.pi * t * 2) * (1 - t), -0.90 + 0.72 * t], 1), (0.030 + 0.050 * np.sin(np.pi * zu(t * 0.62 + 0.18)) + 0.035 * zu(t * 2 - 1)) * np.sin(np.pi * zu(0.06 + 0.92 * t)) ** 0.4, 14, f_kn, 0.34, 0.05, (0, 1, 0)); ms = [nase]     # Nasenbein und Stirn
    for sx in (-1, 1):
        ms.append(rohr(np.stack([sx * (0.17 + 0.075 * np.sin(np.pi * t)), 0.155 + 0.10 * np.sin(np.pi * t * 0.9) + 0.05 * t, -0.60 + 0.56 * t], 1), 0.017 * (0.45 + np.sin(np.pi * zu(t * 0.9 + 0.05)) ** 0.6), 8, f_kn, 1.2, 0, (0, 1, 0)))       # Jochbogen
        ms.append(rohr(np.stack([sx * (0.085 + 0.10 * t + 0.03 * np.sin(np.pi * t)), 0.36 + 0.20 * t - 0.10 * t ** 3, -0.26 + 0.42 * t ** 1.2], 1), 0.034 * (1 - t) ** 0.75 * (1 + 0.10 * np.sin(t * 60)) + 0.0006, 9, lambda u, w, Nn, V: glueh(zu(1.15 * u ** 2.2 + 0.5 * (np.sin(u * 60) < -0.8) * (1 - u)), Nn, GLUT, BAS, 0.95)))      # Hörner mit Ringen
    add(summe(ms), False, starr(1, (0, 0.25, -0.4), None, weg1), (0, 0.25, -0.4))
    for s in (-1, 1):   # Augen: Mandel mit Schlitz
        q = np.linspace(0, 2 * np.pi, 28, endpoint=False); lid = lambda k: np.stack([0.062 * k * np.cos(q), 0.026 * k * np.sin(q) * (1 - 0.35 * np.cos(q)), 0 * q], 1); m = N(np.vstack([lid(0.03), lid(0.45), lid(0.8), lid(1.0), lid(1.5)]), gridF(5, 28, True), ramp(np.repeat([0, 0.12, 0.35, 0.6, 1.0], 28), GLUT), np.repeat([1, 1, 0.95, 0.6, 0], 28)).r(-20, 0, 28 * s).r(0, 24 * s, 0); add(m.t(0.135 * s, 0.315, -0.42), True, starr(1, (0.135 * s, 0.315, -0.42), None, lambda u: S3(1, 0.15 + 0.85 * sch(u, 0.02, 0.12) - 0.5 * pop(u, 0.2, 0.24, 0.26, 0.34), 1) * (1 - sch(u, 0.62, 0.8))), (0.135 * s, 0.315, -0.42))
    mn = summe(zunge(0.30 + 0.08 * (k % 3), 0.055, GLUT, 0.5, k + 60, 14, 5, 2).r(64 - 26 * abs(np.sin(k)), 0, -14 * (k - 4)).t(0.052 * (k - 4), 0.36 - 0.012 * (k - 4) ** 2, -0.10) for k in range(9)); pm = np.stack([np.zeros(5), 0.32 + 0.16 * np.linspace(0, 1, 5), -0.1 + 0.36 * np.linspace(0, 1, 5)], 1)
    add.kette(mn, True, pm, lambda u, v: {'t': (0.05 * v * np.sin(26 * u - 4 * v) - 0.10 * v * np.sin(np.radians(gier(u)) * 3), 0.30 * np.sin(np.radians(auf(u))) * 0.4, vor(u)), 's': S3(1, 1, 1 + 0.25 * v) * sch(u, 0.02, 0.12) * (1 - sch(u, 0.40 + 0.2 * v, 0.62 + 0.2 * v))})     # Mähne aus Flammen
    ph = np.linspace(0.35, np.pi - 0.35, 60); add.kette(band(bogen(ph, 0.30, 0.94), 0.07 * np.sin(np.linspace(0, np.pi, 60)) ** 0.5, [(0, '#fffbe6'), (0.3, '#ffd468'), (1, '#ff5a10')], 0.85, 7, 2, (0, 1, 0)), True, bogen(np.linspace(0.35, np.pi - 0.35, 7), 0.30, 0.94), lambda u, v: {'s': pop(u, 0.215 + 0.03 * abs(2 * v - 1), 0.245 + 0.03 * abs(2 * v - 1), 0.27, 0.44 + 0.06 * abs(2 * v - 1))})   # Lichtnaht beim Zuschnappen
    add(welle(1.0, 0.34, GLUT, 0.6, 64, 6, 0.0), True, lambda u: {'t': (0, 0, -0.5), 's': S3(0.36, 0.5, 0.56) * (0.3 + 1.0 * float(out((u - 0.225) / 0.22))) * (u > 0.225) * (1 - sch(u, 0.32, 0.52))}); spruehen(add, 18, 0.55, 31, (0, 0, -0.62), None, 0.9, 0.085, 0.010, 0.225, 0.55, None, -0.2); return biss_treffer(f)


def quat_euler_yx(y, x):
    from gltf import qmul, quat_axis
    return qmul(quat_axis((0, 1, 0), np.radians(y)), quat_axis((1, 0, 0), np.radians(x)))


def biss_treffer(f):
    add = f.phase('impact', 0.65); t = np.linspace(0, 1, 14); r = rnd(12)
    for o in (1, -1):       # zwei Zahnreihen als Schnitte, laufen von der Mitte nach außen auf
        ms = []
        for i in range(9): w = np.radians(-62 + 15.5 * i); l = (0.17 if i in (2, 6) else 0.10) * (1 + 0.1 * r.normal()); c = np.array([0.34 * np.sin(w), o * (0.10 + 0.20 * np.cos(w)), 0]); d = np.array([-0.35 * np.sin(w), -o, 0]); m = band(c + d * l * (t[:, None] - 0.35) + np.stack([0.02 * np.sin(3 * t), 0 * t, 0.05 * np.sin(np.pi * t)], 1), 0.021 * np.sin(np.pi * t ** 0.6) ** 0.8, GLUT, 0.95, 5, 1, (0, 0, 1)); m.U[:] = abs(i - 4) / 4; ms.append((m, c))
        for i, (m, c) in enumerate(ms): add(m, True, lambda u, a=0.02 * abs(i - 4): {'s': S3(1, 1, 1) * float(out((u - a) / 0.1)) * (1 - sch(u, 0.45 + a * 2, 0.85 + a)), 't': (0, -0.05 * o * float(out((u - a) / 0.2)) * 0.6, 0)}, c)
    add(puff(0.36, a=0.55, seed=15, n=28, rings=7), True, lambda u: {'s': (0.25 + 0.95 * float(out(u / 0.18))) * (1 - sch(u, 0.14, 0.55)), 'r': (0, 0, 70 * u)}); spruehen(add, 20, 0.7, 14, (0, 0, 0), None, 1.1, 0.085, 0.010, 0, 0.9, None, 0.05)
    for i in range(8): x = r.uniform(-0.3, 0.3); d = r.uniform(0.35, 0.8); add(tropfen(r.uniform(0.012, 0.022), GLUT), False, lambda u, x=x, d=d, a=r.uniform(0.02, 0.2): (lambda w: {'t': (x * (1 + 0.5 * w), 0.10 * np.sin(np.pi * zu(w * 1.4)) - d * w * w, 0.05 * w), 's': S3(1, 1 + 0.9 * w, 1) * pop(w, 0, 0.1, 0.6, 1)})(zu((u - a) / 0.75)))
    return f


def tropfen(r=0.02, st=GLUT, n=9, m=9):
    """Zäher Glutropfen, Spitze nach +Y."""
    q = np.linspace(0, 1, m); y = -np.cos(q * np.pi); return rohr(np.stack([0 * q, r * (y + 0.9 * zu(y) ** 2), 0 * q], 1), r * np.sin(q * np.pi) * (1 - 0.45 * zu(y)) + 1e-4, n, lambda u, ph, Nn, V: ramp(zu(0.62 - 0.5 * schein(Nn) + 0.35 * u), st))


# ------------------------------------------------------------------------------------------------------------------------------------ Faust
def rissnetz(n=8, seed=2, R=0.97, tiefe=2, w0=0.027):
    """Verzweigte Risse am Boden: Liste von (Punkte, Breite); Breite nimmt nach außen und mit jeder Gabel ab."""
    r = rnd(seed); L = []
    def lauf(p, an, l, w, t):
        m = max(5, int(l / 0.045)); a = an + np.cumsum(r.normal(0, 0.17, m)); a -= (a - an) * 0.35; P = np.vstack([p, p + np.cumsum(np.stack([np.cos(a), np.sin(a)], 1) * l / m, 0)]); s = np.linspace(0, 1, m + 1); P = P[np.linalg.norm(P, axis=1) < R]; s = s[:len(P)]
        if len(P) < 4: return
        L.append((P, w * (1 - s) ** 0.65 * (1 + 0.35 * np.sin(s * 23 + p[0] * 40)) + 0.0025))
        if t:
            for q in (0.32, 0.6): i = min(len(P) - 2, int(q * len(P))); lauf(P[i], a[min(i, m - 1)] + r.choice([-1, 1]) * r.uniform(0.45, 0.95), l * r.uniform(0.36, 0.5), w * (1 - q) ** 0.6 * 0.75, t - 1)
    for i in range(n): an = i / n * 6.283 + r.uniform(-0.2, 0.2); lauf(np.array([np.cos(an), np.sin(an)]) * 0.06, an, R * r.uniform(0.78, 1.02), w0, tiefe)
    return L


RISS = [(0, '#ffdc78'), (0.3, '#ff941e'), (0.7, '#e63a08'), (1, '#7a1004')]


def risse_netz(L, st=RISS):
    """Glut im Riss (weich) und aufgeworfene Basaltlippen (fest)."""
    gl, li = [], []; r = rnd(77)
    for P, w in L:
        P3 = np.stack([P[:, 0], np.full(len(P), 0.012), P[:, 1]], 1); m = band(P3, w * 1.8, st, 0.85, 5, 1, (0, 1, 0), 1.0, 1.0); gl.append(m); S, _ = rahmen(P3, (0, 1, 0)); n = len(P)
        for s in (-1, 1):
            j = r.uniform(0.6, 1.5, n); a = P3 + S * (s * w * 0.75)[:, None]; b = a + S * (s * (0.005 + 0.22 * w) * j)[:, None]; c = b + S * (s * (0.009 + 0.36 * w) * j)[:, None]; b[:, 1] = 0.006 + (0.45 * w + 0.004) * j; a[:, 1] = -0.01; c[:, 1] = -0.012; V = np.stack([a, (a + b) / 2 + [0, .004, 0], b, c], 1).reshape(-1, 3); F = gridF(n, 4); F = F if s < 0 else F[:, ::-1]; Nn = vnormals(V, F); Nn *= np.sign(Nn[:, 1].mean() + 1e-9); k = np.tile([0.55, 0.22, 0.02, 0.0], n); li.append(N(V, F, glueh(k, Nn, st, BAS, 0.8)))
    f = lambda m: m.u(lambda V: np.hypot(V[:, 0], V[:, 2])); return f(summe(gl)), f(summe(li))


def platten(n=14, R=0.56, seed=5, d=0.075):
    """Aufgeplatzte Bodenplatten: Voronoi-Zellen mit Fase und Bruchkante."""
    from scipy.spatial import Voronoi
    r = rnd(seed); P = np.array([[np.cos(i * 2.4), np.sin(i * 2.4)] for i in range(n)]) * (R * np.sqrt((np.arange(n) + 0.6) / n))[:, None] + r.normal(0, 0.025, (n, 2)); Q = np.vstack([P] + [P * (2 * R / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-6)) - P]); vo = Voronoi(Q); o = []
    for i in range(n):
        reg = vo.regions[vo.point_region[i]]
        if -1 in reg or len(reg) < 3: continue
        E = vo.vertices[reg]; c = E.mean(0); E = E[np.argsort(np.arctan2(*(E - c).T[::-1]))]; E = c + (E - c) * 0.95; m = 4; K = np.vstack([E[j] + (E[(j + 1) % len(E)] - E[j]) * np.linspace(0, 1, m, endpoint=False)[:, None] for j in range(len(E))]); k = len(K); K = K + r.normal(0, 0.0045, K.shape)
        V, H = [], []
        for y, s, h in ((-d, 0.80, 0.9), (-d * 0.72, 0.93, 0.8), (-d * 0.4, 0.95, 0.5), (-0.010, 0.985, 0.12), (-0.002, 0.95, 0.04), (0.002, 0.80, 0.0), (0.0, 0.45, 0.0), (0.001, 0.002, 0.0)): V.append(np.c_[(K - c) * s, np.full(k, y) + (r.normal(0, 0.003, k) if -d < y < 0.001 else 0)][:, [0, 2, 1]]); H.append(np.full(k, h))
        V = np.vstack(V); F = gridF(8, k, True); Nn = vnormals(V, F); g = 1 if Nn[-k:, 1].mean() > 0 else -1; F = F if g > 0 else F[:, ::-1]; Nn = Nn * g; kr = np.exp(-(rausch(V * 22, 1, i) / 0.10) ** 2) * 0.30 * (np.concatenate(H) < 0.05); o.append((np.array([c[0], 0, c[1]]), N(V, F, glueh(np.concatenate(H) + kr, Nn, GLUT, BAS, 0.72 + 0.12 * rausch(V * 40, 1, i + 9)))))
    return o


@fx
def gt_faust():
    f = FX('gt_faust', 'Magmafaust', 'Fläche', 'Bodenschlag des Magmaschlägers (Radius 1 = Trefferradius). cast: Glut läuft zusammen, der Boden wölbt sich (Ausholen). area: Einschlag sofort, Druckwellen, der Riss läuft nach außen, Platten kippen, Basaltsäulen brechen heraus, Splitter fliegen im Bogen, zuletzt kühlt alles von außen nach innen ab und versinkt.')
    add = f.phase('cast', 0.7); r = rnd(5); L = rissnetz(7, 8, 0.6, 1, 0.022); gl, li = risse_netz(L); K = 6; pk = np.zeros((K, 3)); gl.U = zu(gl.U / 0.6); add.kette(gl, True, pk, lambda u, v: {'t': (0, -0.08 * (1 - sch(u, 0.10 + 0.5 * v, 0.3 + 0.55 * v)), 0)})
    for k in range(3): add(welle(1.0, 0.13 + 0.03 * k, GLUT, 0.8, 96, 7, 0.02), True, lambda u, k=k: (lambda v: {'s': S3(1, 1, 1) * (1.0 - 0.88 * v ** 1.6) * (v > 0) * (1 - sch(v, 0.9, 1.0)), 'r': (0, 60 * v, 0)})(zu((u - 0.2 * k) / 0.58)))
    add(scheibe(0.42, GLUT, 44, 8, 0.7).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': S3(1, 1, 1) * (0.15 + 0.85 * sch(u, 0, 0.95)) * (1 + 0.05 * np.sin(38 * u))})
    for k in range(18): an = k * 2.4; R = r.uniform(0.6, 1.0); a0 = r.uniform(0, 0.5); add(splitter(r.uniform(0.010, 0.022), k + 5, 0.9, 9), False, lambda u, an=an, R=R, a0=a0: (lambda v: {'t': (np.cos(an + v) * R * (1 - v), 0.02 + 0.32 * np.sin(np.pi * v) * R, np.sin(an + v) * R * (1 - v)), 'r': (400 * v, 200 * v, 0), 's': pop(v, 0, 0.15, 0.8, 1.0)})(zu((u - a0) / 0.5)))
    # ------------------------------------------------ Einschlag
    add = f.phase('area', 1.7); L = rissnetz(7, 3, 0.98, 2); gl, li = risse_netz(L); K = 9; pk = np.zeros((K, 3)); auf = lambda u, v: float(out((u - 0.13 * v) / 0.035)); ab = lambda u, v: sch(u, 0.80 - 0.28 * v, 0.97 - 0.24 * v)
    add.kette(gl, True, pk, lambda u, v: {'t': (0, -0.06 * (1 - auf(u, v)) - 0.05 * ab(u, v), 0), 's': S3(1, 1, 1)}); add.kette(li, False, pk, lambda u, v: {'t': (0, -0.075 * (1 - auf(u, v)) - 0.07 * sch(u, 0.80, 0.98), 0)})
    kn = []; q = np.linspace(0, 2 * np.pi, 24, endpoint=False)       # Abdruck der Faust: vier Knöchel und Daumen
    for x, z, a, b, w in ((-0.105, -0.05, 0.034, 0.055, 6), (-0.036, -0.072, 0.036, 0.062, 2), (0.036, -0.070, 0.036, 0.060, -2), (0.103, -0.046, 0.032, 0.052, -7), (-0.02, 0.055, 0.085, 0.030, 14)): c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); kn.append(N(np.vstack([np.stack([x + k * (a * np.cos(q) * c - b * np.sin(q) * s), 0 * q + 0.03, z + k * (a * np.cos(q) * s + b * np.sin(q) * c)], 1) for k in (0.02, 0.5, 0.85, 1.0, 1.35)]), gridF(5, 24, True), ramp(np.repeat([0.05, 0.15, 0.3, 0.5, 1.0], 24), GLUT), np.repeat([0.8, 0.85, 0.95, 0.7, 0], 24)))
    add(summe(kn).s(1.45, 1, 1.45), True, lambda u: {'s': S3(1, 1, 1) * float(out(u / 0.03)) * (1 - sch(u, 0.62, 0.9)), 't': (0, -0.045 * sch(u, 0.62, 0.92), 0)}); add(scheibe(0.62, GLUT, 56, 10, 0.62).r(-90, 0, 0).t(0, 0.022, 0), True, lambda u: {'s': S3(1, 1, 1) * pop(u, 0, 0.03, 0.16, 0.85)})
    ph = np.linspace(0, 2 * np.pi, 132, endpoint=False); prof = [(0.60, 0.006, 0.0, 1.0), (0.78, 0.010, .30, .72), (0.91, 0.026, .70, .42), (0.975, 0.060, .85, .30), (1.005, 0.100, .62, .45), (1.025, 0.150, .34, .66), (1.035, 0.215, .0, .95)]; zk = 0.55 + 0.45 * np.abs(np.sin(15 * ph + 0.8 * np.sin(4 * ph))) ** 1.6 + 0.25 * np.sin(37 * ph) * np.sin(6 * ph + 1)      # Druckwelle mit züngelndem Kamm, oben auslaufend
    kamm = N(np.array([[R_ * np.cos(p + 0.05 * h / 0.2), h * (z if h > 0.05 else 1), R_ * np.sin(p + 0.05 * h / 0.2)] for R_, h, *_ in prof for p, z in zip(ph, zk)]), gridF(7, 132, True), ramp(np.repeat([c for *_, c in prof], 132), GLUT), np.repeat([a for _, _, a, _ in prof], 132)); add(kamm, True, lambda u: {'s': S3(1, 0.25 + 1.5 * pop(u, 0, 0.05, 0.08, 0.24), 1) * (0.10 + 0.92 * float(out(u / 0.17))) * (1 - 0.999 * (u > 0.245)), 'r': (0, 14 * u, 0), 't': (0, -0.14 * sch(u, 0.13, 0.24), 0)})
    add(welle(1.0, 0.30, GLUT, 0.55, 96, 6, 0.02), True, lambda u: {'s': S3(1, 1, 1) * (0.08 + 0.98 * float(out((u - 0.05) / 0.22))) * (u > 0.05) * (1 - sch(u, 0.2, 0.36))}); add(puff(0.46, a=0.75, seed=8, n=36, rings=8), True, lambda u: {'s': S3(1, 0.8, 1) * (0.3 + 0.95 * float(out(u / 0.05))) * (1 - sch(u, 0.05, 0.2)), 'r': (0, 90 * u, 0)})
    r = rnd(31)
    for i, (c, m) in enumerate(platten()):       # Platten: hochreißen, kippen, nachwippen, versinken
        rr = np.hypot(c[0], c[2]); e = c / (rr + 1e-6); a0 = 0.004 + 0.05 * rr; h = 0.055 + 0.09 * r.random() * (1 - 0.6 * rr); kp = (26 - 14 * rr) * r.uniform(0.7, 1.25); dr = r.uniform(-12, 12)
        add(m.t(*c), False, lambda u, e=e, a0=a0, h=h, kp=kp, dr=dr: {'t': (0, -0.012 + h * (1.9 * pop(u, a0, a0 + 0.04, a0 + 0.05, a0 + 0.16) + 0.45 * sch(u, a0 + 0.02, a0 + 0.10)) - (h * 0.45 + 0.12) * sch(u, 0.72, 0.93), 0), 'r': (kp * e[2] * feder((u - a0) * 7), dr * sch(u, a0, a0 + 0.1), -kp * e[0] * feder((u - a0) * 7)), 's': S3(1, 1, 1) * (u > a0)}, c)
    for k in range(18):       # Basaltsäulen brechen schräg nach außen heraus
        an = k / 18 * 2 * np.pi + r.uniform(-0.12, 0.12); g = k % 3; R = (0.62, 0.78, 0.90)[g] + r.uniform(-0.04, 0.04); h = (0.34, 0.25, 0.17)[g] * r.uniform(0.8, 1.2); a0 = 0.03 + 0.12 * R + r.uniform(0, 0.02); ng = r.uniform(18, 40); ax = np.array([np.sin(ng * np.pi / 180) * np.cos(an), np.cos(ng * np.pi / 180), np.sin(ng * np.pi / 180) * np.sin(an)])
        m = saeule(h, (0.048, 0.040, 0.032)[g] * r.uniform(0.85, 1.15), k + 3, 0.7, 0.5, 3, 2).r(0, r.uniform(0, 60), 0).r(np.sin(an) * ng, 0, -np.cos(an) * ng); add(m.t(np.cos(an) * R, 0, np.sin(an) * R), False, lambda u, ax=ax, h=h, a0=a0, dly=0.03 * g: {'t': ax * (-h * 1.18 + h * 1.10 * feder((u - a0) * 9, 9, 6) - h * 1.15 * sch(u, 0.74 - dly, 0.95 - dly)), 's': S3(1, 1, 1) * (u > a0 - 0.01)}, (np.cos(an) * R, 0, np.sin(an) * R))
    brocken_flug(add, 18, 1.08, 41, (0.018, 0.045), 0.62, 0.12, 0.42, 0.7); spruehen(add, 12, 0.95, 42, (0, 0.03, 0), None, 0.9, 0.10, 0.011, 0.0, 0.42)
    fl = summe(zunge(0.34 * r.uniform(0.7, 1.2), 0.05, GLUT, 0.6, k + 90, 12, 5, 2).t(np.cos(k * 1.05) * 0.24 * (1 + k % 2), 0, np.sin(k * 1.05) * 0.24 * (1 + k % 2)) for k in range(6)); add.kette(fl, True, np.stack([np.zeros(5), 0.34 * np.linspace(0, 1, 5), np.zeros(5)], 1), lambda u, v: {'t': (0.05 * v * np.sin(34 * u - 3 * v), 0, 0.05 * v * np.cos(29 * u - 3 * v)), 's': S3(1, 1, 1) * pop(u, 0.02 + 0.03 * v, 0.08 + 0.04 * v, 0.44 - 0.2 * v, 0.80 - 0.2 * v), 'r': (0, 60 * u * v, 0)})       # Flammen aus dem Krater
    for k in range(7): an = k * 0.898 + 0.3; q = r.uniform(0.8, 1.2); add(puff(0.34 * q, [(0, '#5a3426'), (0.5, '#3c2620'), (1, '#1c1210')], 0.17, 60 + k, 12, 4), True, lambda u, an=an, q=q: {'t': (np.cos(an) * (0.35 + 0.62 * float(out(u / 0.4))), 0.05 + 0.34 * u * q, np.sin(an) * (0.35 + 0.62 * float(out(u / 0.4)))), 's': (0.4 + 1.3 * float(out(u / 0.5))) * sch(u, 0.01, 0.06) * (1 - sch(u, 0.3, 0.75)), 'r': (0, 80 * u, 50 * u)})      # Staub
    for k in range(10): an = k * 2.4; R = 0.25 + 0.65 * ((k * 0.618) % 1); a0 = 0.30 + 0.03 * k; add(puff(0.013, GLUT, 1.0, k, 8, 3), True, lambda u, an=an, R=R, a0=a0: (lambda v: {'t': (np.cos(an) * R + 0.05 * np.sin(9 * v + an), 0.02 + 0.55 * v, np.sin(an) * R + 0.05 * np.cos(8 * v)), 's': pop(v, 0, 0.1, 0.6, 1.0)})(zu((u - a0) / 0.4)))      # Nachglut steigt auf
    return f


# ------------------------------------------------------------------------------------------------------------------------------------ Natter
def natter_form(L=1.0, n=84, k=8, sinn=1):
    """Kleine Glutnatter, windet sich nach +Z; Kopf mit Augen, Giftzähnen und Zunge vorn (-Z)."""
    s = np.linspace(0, 1, n); an = sinn * (2 * np.pi * 1.55 * s ** 0.92); R = 0.185 * np.exp(-((s - 0.10) / 0.42) ** 2) + 0.045; R *= zu(s * 14 + 0.62); P = np.stack([R * np.cos(an), R * np.sin(an), -0.20 + (L + 0.20) * s ** 1.12], 1)
    rad = 0.0235 * (0.62 + 0.55 * np.sin(np.pi * zu(s * 0.9 + 0.12)) ** 0.8) * (1 - s ** 3.5) + 0.0004; rad += 0.0125 * np.exp(-((s - 0.035) / 0.022) ** 2); rad[0] = 0.002; rad[1] *= 0.62
    def farbe(u, ph, Nn, V): m = np.sin(u * 150 + 2 * np.cos(ph * 2)) * np.cos(ph * 4 + u * 75); rk = zu(np.cos(ph) * 0.5 + 0.5); return glueh(zu(0.80 * zu(-np.cos(ph)) + 0.75 * np.exp(-(np.sin(u * 44) / 0.30) ** 2) * (0.35 + 0.65 * rk) + 0.10 * m), Nn, GIFT, HAUT, 0.6)
    m = rohr(P, rad, k, farbe, 0.82); S, B = rahmen(P); o = P[3]; d = P[3] - P[0]; d /= np.linalg.norm(d); ms = [m]; Vk, Fk = kugel(1); a = -d
    for x in (-1, 1): ms.append(N(Vk * 0.0075 + P[2] + S[2] * x * 0.0185 + B[2] * 0.014, Fk, hexc('#fffbd0')))
    x0 = np.cross(a, [0.3, 0.8, 0.1]); x0 /= np.linalg.norm(x0); t = np.linspace(0, 1, 7)
    for x in (-1, 1): ms.append(rohr(P[0] + a * 0.004 + np.stack([x0 * x * (0.004 + 0.010 * q ** 2) + a * 0.055 * q for q in t]), 0.0028 * (1 - t) + 0.0004, 4, lambda u, ph, Nn, V: ramp(u * 0.7, GIFT)))
    for q in ms[1:]: q.U[:] = 0.0          # Augen und Zunge hängen am Kopf
    return summe(ms)


def ball(r=0.15, sub=3, seed=4, st=GIFT, warzen=0.10):
    """Zähe Glutgift-Kugel: Blasen als Buckel, dunkle Haut, helle Adern."""
    V, F = kugel(sub); f1, f2, _ = worley(V + seed * 2.1, 0.62, seed); b = zu(1 - f1 / 0.34) ** 1.5; ad = zu(1 - (f2 - f1) / 0.13); P = V * (1 + warzen * b - 0.05 * ad)[:, None] * r; Nn = vnormals(P, F); Nn *= np.sign(np.mean(np.sum(Nn * V, 1))); return N(P, F, ramp(zu(0.98 - 0.80 * ad - 0.62 * b * zu(Nn @ LICHT + 0.35) - 0.16 * schein(Nn)), st))


@fx
def gt_natter():
    f = FX('gt_natter', 'Glutnatter', 'Geschoss', 'Glutgift der Kobra. charge: Gift sammelt sich zwischen den Zähnen (Ausholen). cast: Mündungsspritzer beim Abschuss. flight: zäher Giftball, zwei kleine Glutnattern winden sich darum, dahinter Schweif und Tropfen (nach -Z). impact: Giftkrone, Tropfen, Schwaden. area: Lache am Boden (Radius 1, einmal 2,6 s): breitet sich aus, wirft Blasen, dampft und trocknet ein.'); r = rnd(3)
    add = f.phase('charge', 0.7); add(ball(0.13, 3, 9), False, lambda u: {'s': S3(1 + 0.10 * np.sin(34 * u), 1 - 0.10 * np.sin(34 * u), 1 + 0.08 * np.cos(29 * u)) * (sch(u, 0.12, 0.92)), 'r': (90 * u, 160 * u, 0)}); add(puff(0.30, GIFT, 0.65, 4, 26, 7), True, lambda u: {'s': 0.12 + 0.88 * sch(u, 0, 0.95) + 0.05 * np.sin(44 * u), 'r': (0, 0, 180 * u)})
    for i in range(16):
        d = r.normal(size=3); d /= np.linalg.norm(d); a0 = r.uniform(0, 0.5); pit, yaw = ausricht(d); add(tropfen(r.uniform(0.012, 0.024), GIFT, 7, 7).r(pit, 0, 0).r(0, yaw, 0), False, lambda u, d=d, a0=a0: (lambda v: {'t': d * 0.42 * (1 - v ** 1.8), 's': S3(1, 1, 1) * pop(v, 0, 0.2, 0.85, 1.0)})(zu((u - a0) / 0.45)))
    t = np.linspace(0, 1, 40)
    for k in range(3): add.kette(band(np.stack([0.34 * (1 - 0.75 * t) * np.cos(6.2 * t), 0.34 * (1 - 0.75 * t) * np.sin(6.2 * t), 0.12 * t], 1), 0.020 * np.sin(np.pi * t ** 0.8) ** 0.8, GIFT, 0.8, 5, 2).r(0, 60 * k, 45 * k), True, np.stack([0.34 * (1 - 0.75 * t) * np.cos(6.2 * t), 0.34 * (1 - 0.75 * t) * np.sin(6.2 * t), 0.12 * t], 1)[::13] @ (rot(0, 60 * k, 45 * k)).T, lambda u, v, k=k: {'s': pop(u, 0.08 * k + 0.2 * v, 0.2 + 0.08 * k + 0.2 * v, 0.5 + 0.2 * v, 0.78 + 0.2 * v)})
    add = f.phase('cast', 0.36); add(puff(0.26, GIFT, 0.8, 6, 24, 6), True, lambda u: {'s': S3(1, 1, 1.4) * (0.3 + float(out(u / 0.25))) * (1 - sch(u, 0.2, 0.7)), 't': (0, 0, -0.12 * u)}); add(welle(1.0, 0.34, GIFT, 0.6, 60, 6, 0.0).r(90, 0, 0), True, lambda u: {'t': (0, 0, -0.08 - 0.2 * u), 's': 0.36 * (0.2 + float(out(u / 0.5))) * (1 - sch(u, 0.35, 0.85))})
    add(summe(zunge(0.55, 0.06, GIFT, 0.6, k + 11, 14, 5).r(18 + 6 * (k % 2), 60 * k, 0).r(-90, 0, 0) for k in range(6)), True, lambda u: {'s': S3(1, 1, 1) * pop(u, 0, 0.22, 0.3, 0.9)}); spruehen(add, 10, 0.55, 5, (0, 0, -0.05), (0, 0.1, -1.1), 0.5, 0.07, 0.010, 0, 0.9, GIFT)
    # ------------------------------------------------ Flug
    add = f.phase('flight', 0.8, True); Kz = np.array([[0, 0, z] for z in (-0.15, -0.05, 0.05, 0.15)]); b = ball(); b.U = zu((b.V[:, 2] + 0.16) / 0.32); add.kette(b, False, Kz, lambda u, v: {'s': S3(1, 1, 1) * (1 + 0.11 * np.sin(2 * np.pi * (2 * u - 0.55 * v))), 't': (0.010 * np.sin(2 * np.pi * (u - 0.4 * v)), 0.010 * np.cos(2 * np.pi * (u - 0.4 * v)), 0), 'r': (0, 0, -360 * u)})
    add(puff(0.31, GIFT, 0.55, 5, 26, 7), True, lambda u: {'s': 1 + 0.07 * np.sin(4 * np.pi * u), 'r': (0, 0, 360 * u)}); nt = natter_form(); KN = 7; pn = np.stack([np.zeros(KN), np.zeros(KN), -0.20 + 1.20 * np.linspace(0, 1, KN) ** 1.12], 1)
    for i in (0, 1): add.kette(nt.r(0, 0, 180 * i), False, pn, lambda u, v, i=i: {'r': (0, 0, -360 * u + 26 * np.sin(2 * np.pi * (2 * u - 1.1 * v)) * v), 't': (0.05 * v * np.sin(2 * np.pi * (u - v)), 0.05 * v * np.cos(2 * np.pi * (u - v)), 0.03 * np.sin(2 * np.pi * (2 * u - v + 0.5 * i)))})
    for k in range(5): m = zunge(1.05 - 0.13 * (k % 3), 0.13, GIFT, 0.42, k + 5, 14, 5).r(90, 0, 0).t(0.07 * np.cos(k * 1.257), 0.07 * np.sin(k * 1.257), -0.03); add.kette(m, True, np.stack([np.zeros(4), np.zeros(4), np.linspace(0, 1, 4)], 1), lambda u, v, k=k: {'t': (0.07 * v * np.sin(2 * np.pi * (2 * u - v + 0.2 * k)), 0.07 * v * np.cos(2 * np.pi * (2 * u - v + 0.2 * k)), 0), 's': S3(1, 1, 1 + 0.1 * np.sin(2 * np.pi * (2 * u + 0.2 * k)))})
    for k in range(10): o = (k * 0.618) % 1; a = k * 2.4; m = tropfen(0.011 + 0.006 * (k % 3), GIFT, 7, 6).r(-90, 0, 0) if k % 2 else funke(0.10, 0.011, GIFT).r(90, 0, 0); add(m, k % 2 == 0, lambda u, o=o, a=a: (lambda v: {'t': (np.cos(a) * 0.13 * (1 + 0.9 * v), np.sin(a) * 0.13 * (1 + 0.9 * v) - 0.10 * v * v, 0.05 + 1.15 * v), 's': pop(v, 0, 0.12, 0.35, 1.0)})((u + o) % 1))
    # ------------------------------------------------ Einschlag
    add = f.phase('impact', 0.95); add(puff(0.60, GIFT, 0.6, 9, 36, 8), True, lambda u: {'s': (0.2 + 0.95 * float(out(u / 0.18))) * (1 - sch(u, 0.12, 0.48)), 'r': (0, 80 * u, 30 * u)}); r = rnd(16); K = 5
    for k in range(15):       # Giftkrone: zähe Arme mit Perle, schießen heraus und reißen ab
        y = 1 - 2 * (k + 0.5) / 15; a = k * 2.4; d = np.array([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)]); L = r.uniform(0.45, 0.9); dk = r.uniform(0.55, 1.15); t = np.linspace(0, 1, 18); bg = r.normal(0, 0.22, 3); P = d * (t * L)[:, None] + bg * (t * t)[:, None]; m = rohr(P, dk * (0.046 * (1 - t) ** 1.3 + 0.009 + 0.012 * np.exp(-((t - 0.55) / 0.06) ** 2) + 0.026 * np.sqrt(zu(1 - ((t - 0.92) / 0.085) ** 2)) * (t > 0.8) - 0.0089 * (t > 0.99)), 8, lambda u, ph, Nn, V: ramp(zu(1.02 - 0.78 * schein(Nn) + 0.14 * np.sin(u * 14 + k) - 0.10 * u), GIFT))
        add.kette(m, False, P[np.linspace(0, 17, K).astype(int)], lambda u, v, d=d, L=L, a0=r.uniform(0, 0.05): {'t': -d * v * L * (1 - 0.35 * v * 0 - float(out((u - a0) / 0.24))) * 0.95 + np.array([0, -0.55 * v * v * zu((u - 0.2) / 0.8) ** 2, 0]), 's': S3(1, 1, 1) * sch(u, a0, a0 + 0.04) * (1 - sch(u, 0.22 + 0.34 * v, 0.44 + 0.42 * v))})
    for k in range(20): d = r.normal(size=3); d[1] = abs(d[1]) * 0.8 + 0.2; d /= np.linalg.norm(d); v0 = r.uniform(0.6, 1.15); add(tropfen(r.uniform(0.014, 0.032), GIFT, 8, 7), False, lambda u, d=d, v0=v0, a0=r.uniform(0.02, 0.1): (lambda w: {'t': d * v0 * float(out(w)) - np.array([0, 1.25 * w * w, 0]), 's': S3(1, 1 + 0.6 * w, 1) * pop(w, 0, 0.06, 0.6, 1.0), 'r': (0, 0, 200 * w * d[0])})(zu((u - a0) / 0.85)))
    add(welle(0.75, 0.28, GIFT, 0.5, 72, 6, 0.0).r(90, 0, 0), True, lambda u: {'s': (0.15 + float(out(u / 0.3))) * (1 - sch(u, 0.22, 0.52)), 'r': (0, 0, 60 * u)})
    for k in range(6): a = k * 1.047; q = r.uniform(0.8, 1.2); add(puff(0.36 * q, [(0, '#7a8a24'), (0.5, '#4a4a14'), (1, '#1c1408')], 0.17, 70 + k, 18, 5), True, lambda u, a=a, q=q: {'t': (np.cos(a) * 0.42 * float(out(u)), 0.10 + 0.5 * u * q, np.sin(a) * 0.42 * float(out(u))), 's': (0.35 + 1.1 * float(out(u))) * sch(u, 0.04, 0.14) * (1 - sch(u, 0.45, 1.0)), 'r': (0, 70 * u, 40 * u)})
    spruehen(add, 12, 1.0, 18, (0, 0, 0), None, 0.8, 0.10, 0.012, 0, 0.8, GIFT, 0.1)
    # ------------------------------------------------ Lache
    add = f.phase('area', 2.6); n = 112; ph = np.linspace(0, 2 * np.pi, n, endpoint=False); g = rnd(23); rand = 0.80 + sum(a * np.sin(k * ph + g.uniform(0, 6)) for k, a in ((2, .05), (3, .06), (5, .05), (7, .035), (11, .02))); rand *= 0.97 / rand.max(); Q = np.r_[0.001, np.linspace(.05, .80, 16), .87, .93, .97, 0.995, 1.0]; H = np.r_[np.full(11, .007), .008, .009, .011, .013, .015, .018, .025, .027, .022, .010, -.015]
    V = np.array([[q * w * np.cos(p), h, q * w * np.sin(p)] for q, h in zip(Q, H) for p, w in zip(ph, rand)]); f1, f2, _ = worley(V * np.array([1, 0, 1]) + 5, 0.31, 6); kr = zu((f2 - f1) / 0.11) ** 0.55; V[:, 1] += 0.010 * kr * (np.repeat(Q, n) < 0.9) * (np.repeat(Q, n) > 0.05); F = gridF(len(Q), n, True)[:, ::-1]; Nn = vnormals(V, F); Nn *= np.sign(Nn[:, 1].mean()); qq = np.repeat(Q, n)
    see = N(V, F, glueh(zu(1.05 - 1.10 * kr * (0.35 + 0.65 * qq) + 0.35 * zu(0.30 - qq) + 0.55 * zu(1 - np.abs(qq - 0.965) / 0.045)), Nn, LACHE, HAUT, 0.42), 1.0, zu(qq)); gr = lambda u: float(0.12 + 0.88 * out(u / 0.22)) * (1 + 0.012 * np.sin(24 * u)); weg = lambda u: 1 - 0.45 * sch(u, 0.72, 1.0)
    add.kette(see, False, np.zeros((5, 3)), lambda u, v: {'s': S3(gr(u) * weg(u), 1, gr(u) * weg(u)), 't': (0, -0.045 * sch(u, 0.80 - 0.16 * v, 0.98 - 0.12 * v) + 0.010 * np.sin(20 * u - 7 * v) * (1 - v) * sch(u, 0.05, 0.2), 0)}); add(scheibe(1.0, GIFT, 64, 9, 0.20).r(-90, 0, 0).t(0, 0.045, 0), True, lambda u: {'s': S3(1, 1, 1) * gr(u) * (1 - sch(u, 0.62, 0.95)) * (1 + 0.03 * np.sin(30 * u)), 'r': (0, 40 * u, 0)})
    Vk, Fk = kugel(2); hb = Vk[:, 1] > -0.05; Fb = Fk[hb[Fk].all(1)]
    for k in range(13):       # Blasen: schwellen, zittern, platzen in einen Ring
        a = k * 2.4; R = 0.66 * np.sqrt((k + 0.4) / 13); br = g.uniform(0.045, 0.095) * (1.2 - 0.6 * R); a0 = 0.10 + 0.55 * ((k * 0.618) % 1); add(N(Vk * br, Fb, ramp(zu(0.62 - 0.5 * schein(Vk) - 0.35 * zu(1 - np.linalg.norm(Vk - np.array([0.45, 0.75, 0.45]), axis=1) / 0.35)), GIFT)).t(np.cos(a) * R, 0, np.sin(a) * R), False, lambda u, a0=a0: (lambda v: {'s': S3(1, 0.85 + 0.12 * np.sin(40 * v), 1) * sch(v, 0, 0.75) * (v < 0.86), 't': (0, 0.008, 0)})(zu((u - a0) / 0.17)), (np.cos(a) * R, 0, np.sin(a) * R)); add(welle(1.0, 0.45, GIFT, 0.9, 24, 5, 0.02).s(br * 1.9, br * 1.9, br * 1.9).t(0, 0.03, 0).t(np.cos(a) * R, 0, np.sin(a) * R), True, lambda u, a0=a0 + 0.146: (lambda v: {'s': S3(1, 1 + 3 * np.sin(np.pi * v), 1) * (0.4 + 0.7 * float(out(v))) * (v > 0) * (1 - sch(v, 0.5, 1))})(zu((u - a0) / 0.07)), (np.cos(a) * R, 0, np.sin(a) * R))
    for k in range(5):        # Schwaden kräuseln sich hoch
        a = k * 1.257 + 0.4; m = zunge(0.85, 0.09, [(0, '#b8c83a'), (0.4, '#6a6a1c'), (1, '#241a0a')], 0.30, k + 40, 18, 5); x = np.array([np.cos(a) * 0.42, 0.02, np.sin(a) * 0.42]); add.kette(m.t(*x), True, x + np.stack([np.zeros(5), 0.85 * np.linspace(0, 1, 5), np.zeros(5)], 1), lambda u, v, k=k: {'t': (0.10 * v * np.sin(13 * u - 4 * v + k), 0.10 * u * v, 0.10 * v * np.cos(11 * u - 4 * v + k)), 's': S3(1, 1, 1) * pop(u, 0.06 + 0.10 * v, 0.24 + 0.12 * v, 0.55 + 0.1 * v, 0.88 + 0.1 * v)})
    return f


# ------------------------------------------------------------------------------------------------------------------------------------ Sonne
def kugelf(f):
    """Kugel aus dem Zwanzigflächner, jede Kante in f Teile: 20 f² Dreiecke."""
    V, F = kugel(0); P, T = [], []
    for a, b, c in F:
        o = len(P); idx = {}
        for i in range(f + 1):
            for j in range(f + 1 - i): idx[i, j] = o + len(idx); P.append(V[a] + (V[b] - V[a]) * i / f + (V[c] - V[a]) * j / f)
        for i in range(f):
            for j in range(f - i):
                T.append((idx[i, j], idx[i + 1, j], idx[i, j + 1]))
                if i + j < f - 1: T.append((idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
    P = np.array(P); P /= np.linalg.norm(P, axis=1, keepdims=True); _, erst, inv = np.unique(np.round(P, 6), axis=0, return_index=True, return_inverse=True); return P[erst], inv.ravel()[np.array(T)]


def sonnenball(r=0.17, f=12, seed=5):
    """Kleine Sonne: Granulation, dunkle Flecken mit Hof, zum Rand hin dunkler."""
    V, F = kugelf(f); f1, f2, _ = worley(V + seed, 0.30, seed); g1, _, _ = worley(V * 1.0 + seed * 2, 1.05, seed + 3); ko = zu((f2 - f1) / 0.12); fl = zu(1 - g1 / 0.22) ** 0.5; hof = zu(1 - g1 / 0.34); P = V * (1 + 0.035 * ko + 0.02 * rausch(V, 3, seed) - 0.05 * fl)[:, None] * r
    return N(P, F, ramp(zu(0.86 - 0.70 * ko ** 0.7 + 0.12 * rausch(V, 4, 2) + 0.30 * hof + 0.6 * fl), SOL))


def strahlenkranz(n=12, r0=0.20, L=0.17, wellig=True, st=SOL, a=0.95, d=0.010, nu=15, nur=None):
    """Kranz wie auf einer alten Sonnenscheibe (XY-Ebene): gerade Klingen und geflammte Strahlen im Wechsel, dazwischen Perlen."""
    ms = []; t = np.linspace(0, 1, nu)
    for i in range(n) if nur is None else (nur,):
        an = i / n * 2 * np.pi; ge = i % 2 == 0 or not wellig; l = L * (1.0 if ge else 0.78); q = r0 + l * t; x = np.zeros(nu) if ge else 0.020 * np.sin(t * 11) * (1 - 0.4 * t); w = (0.026 if ge else 0.017) * (1 - t) ** (0.8 if ge else 0.55) * zu(0.55 + 3 * t) + 0.0006; o = np.stack([0 * t, 0 * t, 0 * t + 1.0], 1); P = np.stack([q, x, 0 * t], 1)
        V = np.concatenate([np.stack([P[:, 0], P[:, 1] + s * w, np.zeros(nu) + z], 1)[:, None] for s, z in ((-1, 0), (0, d), (1, 0), (0, -d))], 1).reshape(-1, 3); F = gridF(nu, 4, True); u = np.repeat(t, 4); m = np.tile([1, 0, 1, 0], nu); ms.append(N(V, F, ramp(zu(0.04 + 0.66 * u ** 0.8 + 0.34 * m), st)).r(0, 0, np.degrees(an)))
    return summe(ms)


@fx
def gt_sonne():
    f = FX('gt_sonne', 'Splittersonne', 'Geschoss', 'Geschoss des Sonnenauges. charge: Lichtfäden laufen zusammen, die Sonne geht auf (Ausholen). cast: Aufblitzen beim Abschuss. flight: kleine Sonne mit Granulation, zwei gegenläufigen Strahlenkränzen, Protuberanzen und Lichtschweif (nach -Z). impact: Die Sonne fällt zusammen, dann bersten Strahlen, Kranzsplitter und Lichtringe auseinander.'); r = rnd(8)
    kranz = strahlenkranz(); klein = strahlenkranz(16, 0.215, 0.075, False, GLUT, nu=7); ring = lambda R, w, a: band(np.stack([R * np.cos(np.linspace(0, 2 * np.pi, 73)), R * np.sin(np.linspace(0, 2 * np.pi, 73)), np.zeros(73)], 1), w, SOL, a, 5, 1, (0, 0, 1)); so = sonnenball(); so3 = sonnenball(0.17, 8)
    def protuberanz(R=0.165, b=0.55, h=0.10): t = np.linspace(0, 1, 18); w = (t - 0.5) * b; q = R + h * np.sin(np.pi * t) ** 0.7; return band(np.stack([q * np.sin(w), q * np.cos(w), 0.02 * np.sin(2 * np.pi * t)], 1), 0.010 + 0.010 * np.sin(np.pi * t), GLUT, 0.9, 5, 2)
    add = f.phase('charge', 0.8); add(so, False, lambda u: {'s': feder(zu((u - 0.18) / 0.8) * 1.3, 7, 4) * (1 + 0.03 * np.sin(50 * u)), 'r': (0, 0, 150 * u)}); add(puff(0.36, SOL, 0.6, 3, 32, 8), True, lambda u: {'s': 0.10 + 0.9 * sch(u, 0, 0.95) + 0.05 * np.sin(46 * u), 'r': (0, 0, 160 * u)})
    add(kranz, False, lambda u: {'s': S3(1, 1, 1) * feder(zu((u - 0.45) / 0.5), 9, 5), 'r': (0, 0, -200 * (1 - float(out(u))))}); add(klein, False, lambda u: {'s': S3(1, 1, 1) * feder(zu((u - 0.55) / 0.42), 9, 5), 'r': (0, 0, 240 * (1 - float(out(u))) + 11.25)})
    for k, R in enumerate((0.62, 0.50, 0.40)): add(ring(R, 0.014, 0.85), True, lambda u, k=k: {'s': S3(1, 1, 1) * (1.35 - 0.95 * sch(u, 0.05 * k, 0.75)) * sch(u, 0.05 * k, 0.15 + 0.05 * k) * (1 - sch(u, 0.72, 0.92)), 'r': (70 * (1 - sch(u, 0, 0.7)) * (1, -1, 0.5)[k], 80 * (1 - sch(u, 0, 0.7)) * (0.4, 0.8, -1)[k], 0)})
    t = np.linspace(0, 1, 16)
    for i in range(14):        # Lichtfäden strömen herein
        d = r.normal(size=3); d /= np.linalg.norm(d); q = np.cross(d, [0.2, 1, 0.4]); q /= np.linalg.norm(q); P = lambda x: d * (0.16 + 0.75 * x)[:, None] + q * (0.16 * np.sin(2.6 * x) * x)[:, None]; add.kette(band(P(1 - t), 0.012 * np.sin(np.pi * t) ** 0.7, SOL, 0.9, 4, 2), True, P(1 - np.linspace(0, 1, 4)), lambda u, v, a0=0.045 * i: {'s': pop(u, a0 + 0.10 * v, a0 + 0.06 + 0.10 * v, a0 + 0.09 + 0.10 * v, a0 + 0.20 + 0.10 * v)})
    add = f.phase('cast', 0.38); add(puff(0.34, SOL, 0.85, 6, 28, 7), True, lambda u: {'s': (0.4 + 0.8 * float(out(u / 0.2))) * (1 - sch(u, 0.15, 0.7))}); add(strahlenkranz(16, 0.10, 0.42, True, SOL), True, lambda u: {'s': S3(1, 1, 1) * (0.2 + 0.9 * float(out(u / 0.3))) * (1 - sch(u, 0.25, 0.85)), 'r': (0, 0, 50 * u), 't': (0, 0, -0.05 * u)}); add(ring(0.5, 0.05, 0.8), True, lambda u: {'s': S3(1, 1, 1) * (0.2 + 0.9 * float(out(u / 0.45))) * (1 - sch(u, 0.3, 0.8)), 't': (0, 0, -0.18 * u)}); spruehen(add, 10, 0.5, 6, (0, 0, -0.05), (0, 0.1, -1), 0.3, 0.09, 0.010, 0, 0.9, SOL)
    # ------------------------------------------------ Flug
    add = f.phase('flight', 1.0, True); add(so, False, lambda u: {'r': (0, 0, 360 * u), 's': 1 + 0.02 * np.sin(4 * np.pi * u)}); add(puff(0.34, SOL, 0.55, 5, 26, 6), True, lambda u: {'s': 1 + 0.06 * np.sin(6 * np.pi * u), 'r': (0, 0, -360 * u)})
    add(kranz, False, lambda u: {'r': (0, 0, -120 * u), 's': S3(1, 1, 1) * (1 + 0.06 * np.sin(4 * np.pi * u))}); add(klein.t(0, 0, 0.012), False, lambda u: {'r': (0, 0, 90 * u), 's': S3(1, 1, 1) * (1 + 0.10 * np.sin(4 * np.pi * u + 2.4))}); add(ring(0.205, 0.012, 1.0), True, lambda u: {}); add(ring(0.40, 0.010, 0.75), True, lambda u: {'s': S3(1, 1, 1) * (1 + 0.05 * np.sin(4 * np.pi * u + 1))})
    for k in range(5): o = k / 5; add(protuberanz(b=0.5 + 0.12 * (k % 2), h=0.08 + 0.03 * (k % 3)).r(0, (0, 60, -50, 25, -20)[k], 72 * k), True, lambda u, o=o: (lambda v: {'s': S3(1, 1, 1) * (0.62 + 0.42 * np.sin(np.pi * v)), 'r': (0, 0, -360 * u)})((u + o) % 1))
    t = np.linspace(0, 1, 30)
    for k in range(3): P = lambda t, k=k: np.stack([(0.15 * (1 - t) ** 0.7 + 0.02) * np.cos(4.4 * t + 2.094 * k), (0.15 * (1 - t) ** 0.7 + 0.02) * np.sin(4.4 * t + 2.094 * k), 0.02 + 1.05 * t], 1); add.kette(band(P(t), 0.040 * (1 - t) ** 0.7 * zu(t * 6 + 0.2), SOL, 0.8 * (1 - t ** 2), 5, 2), True, P(np.linspace(0, 1, 5)), lambda u, v, k=k: {'t': (0.045 * v * np.sin(2 * np.pi * (2 * u - v) + 2.094 * k), 0.045 * v * np.cos(2 * np.pi * (2 * u - v) + 2.094 * k), 0), 's': 1 + 0.25 * np.sin(2 * np.pi * (3 * u - 1.5 * v) + k)})
    for k in range(12): o = (k * 0.618) % 1; a = k * 2.4; add(funke(0.10, 0.012, SOL).r(90, 0, 0), True, lambda u, o=o, a=a: (lambda v: {'t': (np.cos(a + v) * 0.17 * (1 + 0.5 * v), np.sin(a + v) * 0.17 * (1 + 0.5 * v), 1.15 * v), 's': pop(v, 0, 0.1, 0.3, 1.0)})((u + o) % 1))
    # ------------------------------------------------ Einschlag
    add = f.phase('impact', 1.0); add(so3, False, lambda u: {'s': (1.0 - 0.72 * sch(u, 0, 0.07) + 1.5 * float(out((u - 0.07) / 0.05)) * (u > 0.07)) * (u < 0.125), 'r': (0, 0, 200 * u)}); add(puff(0.92, SOL, 0.6, 9, 40, 9), True, lambda u: {'s': (0.12 + 0.95 * float(out((u - 0.05) / 0.16)) * (u > 0.05)) * (1 - sch(u, 0.18, 0.55)), 'r': (0, 70 * u, 40 * u)})
    t = np.linspace(0, 1, 16); K = 4
    for k in range(18):         # Lichtlanzen in alle Richtungen: laufen hinaus, reißen von innen ab
        y = 1 - 2 * (k + 0.5) / 18; a = k * 2.4; d = np.array([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)]); L = r.uniform(0.8, 1.15) * (1 if k % 2 else 0.72); P = d * (0.06 + L * t)[:, None]; add.kette(band(P, 0.050 * np.sin(np.pi * t ** 0.55) ** 0.9 + 0.001, SOL, 0.75, 5, 2), True, d * (0.06 + L * np.linspace(0, 1, K))[:, None], lambda u, v: {'s': pop(u, 0.06 + 0.08 * v, 0.10 + 0.08 * v, 0.16 + 0.16 * v, 0.36 + 0.30 * v)})
    for i in range(12):         # der Kranz zerspringt in seine Strahlen
        a = i / 12 * 360; m = strahlenkranz(2, 0.0, 0.24, nur=i % 2).r(0, 0, -180 * (i % 2)).t(-0.10, 0, 0); d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), r.uniform(-0.35, 0.35)]); w = r.uniform(300, 700) * r.choice([-1, 1]); add(m.r(0, 0, a), False, lambda u, d=d, w=w: (lambda v: {'t': d * (0.26 + 0.75 * float(out(v))) * sch(u, 0, 0.02) - np.array([0, 0.55 * v * v, 0]), 'r': (w * v * 0.6, 0.4 * w * v, w * v), 's': 1.15 * (1 - sch(v, 0.60, 1.0))})(zu((u - 0.06) / 0.92)))
    for k, (x, y) in enumerate(((0, 0), (68, 20), (-40, 65))): add(ring(0.9, 0.055, 0.85), True, lambda u, k=k: {'s': S3(1, 1, 1) * (0.08 + 1.0 * float(out((u - 0.06 - 0.03 * k) / 0.32))) * (u > 0.06 + 0.03 * k) * (1 - sch(u, 0.24 + 0.05 * k, 0.55 + 0.05 * k)), 'r': (0, 0, 0)}) if not k else add(ring(0.9 - 0.1 * k, 0.040, 0.7).r(x, y, 0), True, lambda u, k=k: {'s': S3(1, 1, 1) * (0.08 + 1.0 * float(out((u - 0.06 - 0.03 * k) / 0.32))) * (u > 0.06 + 0.03 * k) * (1 - sch(u, 0.24 + 0.05 * k, 0.55 + 0.05 * k)), 'r': (0, 60 * u, 0)})
    spruehen(add, 22, 1.0, 19, (0, 0, 0), None, 0.7, 0.10, 0.011, 0.06, 0.85, SOL, 0.05); return f


# ------------------------------------------------------------------------------------------------------------------------------------ Bodenzeichen
RUNEN = [[(0, 0, 0, 1), (0, .55, .5, .95), (0, .3, .42, .62)], [(0, 0, 0, 1), (0, 1, .5, .62), (.5, .62, .5, 0)], [(0, 0, 0, 1), (0, .8, .42, .55), (.42, .55, 0, .3)], [(0, 0, 0, 1), (0, 1, .5, .72), (0, .7, .5, .42)], [(0, 0, 0, 1), (0, 1, .45, .75), (.45, .75, 0, .5), (0, .5, .5, 0)], [(.5, 1, 0, .5), (0, .5, .5, 0)], [(0, 0, .55, 1), (0, 1, .55, 0)], [(0, 0, 0, 1), (.5, 0, .5, 1), (0, .65, .5, .35)],
         [(.25, 0, .25, 1), (0, .65, .5, .35)], [(.25, 0, .25, 1), (.25, 1, 0, .78), (.25, 0, .5, .22)], [(.25, 0, .25, 1), (.25, .55, 0, 1), (.25, .55, .5, 1)], [(.5, 1, .08, .7), (.08, .7, .5, .38), (.5, .38, .08, 0)], [(.25, 0, .25, 1), (.25, 1, 0, .7), (.25, 1, .5, .7)], [(0, 0, 0, 1), (0, 1, .4, .75), (.4, .75, 0, .5), (0, .5, .4, .25), (.4, .25, 0, 0)], [(0, 0, 0, 1), (.55, 0, .55, 1), (0, 1, .28, .68), (.28, .68, .55, 1)], [(.25, 1, 0, .68), (0, .68, .25, .36), (.25, .36, .5, .68), (.5, .68, .25, 1), (.25, .36, 0, 0), (.25, .36, .5, 0)]]


def rune(i, g=0.11, w=0.0085, st=GLUT, y=0.014):
    """Rune aus Strichen mit spitzen Enden, liegt in der XZ-Ebene, Kopf nach außen (-Z), Mitte im Ursprung."""
    t = np.linspace(0, 1, 7); ms = []
    for x0, y0, x1, y1 in RUNEN[i % 16]: P = np.stack([(x0 + (x1 - x0) * t - 0.26) * g, 0 * t + y, -(y0 + (y1 - y0) * t - 0.5) * g], 1); ms += [band(P, w * (0.35 + np.sin(np.pi * (0.1 + 0.8 * t)) ** 0.5), [(0, '#fffbe6'), (0.4, '#ffc850'), (1, '#ff6a14')], 0.95, 5, 1, (0, 1, 0)), band(P - [0, 0.004, 0], w * 2.9, GLUT, 0.32, 5, 1, (0, 1, 0), 1.0)]
    return summe(ms)


def kreis(R, w, a=0.95, n=120, y=0.012, st=GLUT, von=0, bis=2 * np.pi): p = np.linspace(von, bis, n + 1); return band(np.stack([R * np.cos(p), 0 * p + y, R * np.sin(p)], 1), w, st, a, 5, 1, (0, 1, 0))


@fx
def gt_mal():
    f = FX('gt_mal', 'Glutmal', 'Bodenzeichen', 'Runenkreis aus Glut am Boden (Radius 1), Ansage für alles, was gleich einschlägt. cast: Der Kreis schreibt sich von zwei Seiten, die 16 Runen springen nacheinander an, der Stern wächst hinein. area: Schleife, Kränze drehen gegenläufig, Flammen lecken am Rand, ein Puls läuft nach innen. impact: Runen steigen auf, der Kreis bricht auf und erlischt.')
    st7 = [np.array([np.sin(2 * np.pi * k / 7), 0, -np.cos(2 * np.pi * k / 7)]) * 0.60 for k in range(7)]
    def stern(): t = np.linspace(0, 1, 16)[:, None]; return summe(band(st7[k] * (1 - t) + st7[(k + 3) % 7] * t + [0, 0.010 + 0.002 * (k % 2), 0], 0.013 * (0.55 + 0.45 * np.abs(np.linspace(-1, 1, 16))), GLUT, 0.72, 5, 1, (0, 1, 0)) for k in range(7))
    def flamme_boden():   # Sigel in der Mitte: Drachenauge aus Mandel, Schlitz und sieben Wimpern
        q = np.linspace(0, 1, 26); ms = []
        for s in (-1, 1): ms.append(band(np.stack([-0.19 + 0.38 * q, 0 * q + 0.014, s * 0.095 * np.sin(np.pi * q) ** 0.8], 1), 0.013 * np.sin(np.pi * (0.06 + 0.88 * q)) ** 0.5, GLUT, 0.95, 5, 1, (0, 1, 0)))
        ms += [kreis(0.066, 0.009, 0.9, 40, 0.014), band(np.stack([0 * q, 0 * q + 0.016, -0.062 + 0.124 * q], 1), 0.014 * np.sin(np.pi * q) ** 0.8, SOL, 1.0, 5, 1, (0, 1, 0))]
        for k in range(7): a = np.radians(-60 + 20 * k); p = np.array([np.sin(a), 0, -np.cos(a)]); l = 0.05 + 0.03 * (k % 2); t = np.linspace(0, 1, 8)[:, None]; ms += [band(z * p * (0.145 + l * t) * np.array([1.25, 0, 1]) + [0, 0.013, 0], 0.009 * (1 - t[:, 0]) + 0.001, GLUT, 0.85, 5, 1, (0, 1, 0)) for z in (1, -1)]
        return summe(ms)
    zacken = summe(band(np.array([np.cos(a), 0, np.sin(a)]) * (np.linspace(0.875, 0.965 if k % 4 else 1.0, 6)[:, None]) + [0, 0.013, 0], np.linspace(1, 0.05, 6) * 0.010, GLUT, 0.9, 3, 1, (0, 1, 0)) for k, a in enumerate(np.arange(64) / 64 * 2 * np.pi)); perlen = summe(scheibe(0.012 if k % 2 else 0.019, GLUT, 9, 3, 1.0, 0.8, 0.0).r(-90, 0, 0).t(0.665 * np.cos(k / 28 * 6.2832), 0.014, 0.665 * np.sin(k / 28 * 6.2832)) for k in range(28))
    aussen = kreis(0.985, 0.012) + kreis(0.985, 0.040, 0.35, st=GLUT) + kreis(0.868, 0.008) + zacken; innen = kreis(0.70, 0.008, 0.9, 96) + kreis(0.63, 0.010, 0.9, 96) + perlen; ste = stern() + summe(scheibe(0.034, GLUT, 20, 5, 0.9, 0.9, 0.0).r(-90, 0, 0).t(p[0], 0.014, p[2]) for p in st7); auge = flamme_boden()
    rp = lambda k: np.array([np.sin(2 * np.pi * k / 16) * 0.782, 0, -np.cos(2 * np.pi * k / 16) * 0.782]); rn = [rune(k).r(0, -22.5 * k, 0).t(*rp(k)) for k in range(16)]
    def flammen(s0, n, h): r = rnd(s0); return summe(zunge(h * r.uniform(0.6, 1.25), 0.030, GLUT, 0.62, s0 + k, 10, 5, 2, 0.12).t(0.985 * np.cos((k + r.uniform(-.2, .2)) / n * 6.2832), 0.0, 0.985 * np.sin((k + r.uniform(-.2, .2)) / n * 6.2832)) for k in range(n))
    Kf = lambda h: np.stack([np.zeros(4), h * np.linspace(0, 1, 4), np.zeros(4)], 1)
    # ------------------------------------------------ Schreiben
    add = f.phase('cast', 0.75); K = 15
    for s in (0, 1):
        p = np.linspace(0, 1, K); hb = kreis(0.985, 0.013, 0.95, 60, von=0, bis=np.pi) + kreis(0.985, 0.040, 0.35, 60, von=0, bis=np.pi) + kreis(0.868, 0.008, 0.95, 60, von=0, bis=np.pi); hb = hb.r(0, 180 * s, 0); pv = np.stack([0.93 * np.cos(np.pi * p), 0 * p + 0.012, 0.93 * np.sin(np.pi * p)], 1) @ rot(0, 180 * s, 0).T; add.kette(hb, True, pv, lambda u, v: {'s': S3(1, 1, 1) * sch(u, 0.42 * v, 0.42 * v + 0.10)})
        add(puff(0.055, SOL, 1.0, 5 + s, 14, 5), True, lambda u, s=s: (lambda a: {'t': (0.985 * np.cos(a), 0.03, 0.985 * np.sin(a)), 's': pop(u, 0, 0.05, 0.42, 0.55)})(np.pi * (zu(u / 0.44) - s)))     # Glutspitze, die schreibt
    add(zacken + kreis(0.70, 0.008, 0.9, 96) + kreis(0.63, 0.010, 0.9, 96) + perlen, True, lambda u: {'s': S3(1, 1, 1) * (0.4 + 0.6 * float(out((u - 0.35) / 0.4))) * (u > 0.35), 'r': (0, -80 * (1 - float(out((u - 0.35) / 0.5))), 0)})
    for k in range(16): a0 = 0.16 + 0.40 * (min(k, 16 - k) / 8); add(rn[k], True, lambda u, a0=a0: {'s': S3(1, 1, 1) * feder((u - a0) * 7, 10, 5), 't': (0, 0.10 * pop(u, a0, a0 + 0.06, a0 + 0.07, a0 + 0.2), 0)}, rp(k))
    add(ste, True, lambda u: {'s': S3(1, 1, 1) * float(out((u - 0.42) / 0.45)) * (u > 0.42), 'r': (0, 130 * (1 - float(out((u - 0.42) / 0.55))), 0)}); add(auge, True, lambda u: {'s': S3(1, 1, float(zu((u - 0.72) / 0.12))) * (u > 0.70)}); add(scheibe(1.0, GLUT, 56, 9, 0.34).r(-90, 0, 0).t(0, 0.008, 0), True, lambda u: {'s': S3(1, 1, 1) * sch(u, 0.2, 1.0)})
    # ------------------------------------------------ Schleife: Kränze nur um ganze Teilungen gedreht, damit sie nahtlos läuft
    add = f.phase('area', 3.2, True); add(aussen, True, lambda u: {'r': (0, 22.5 * u, 0)}); add(innen, True, lambda u: {'r': (0, -360 / 14 * 2 * u, 0)}); add(ste, True, lambda u: {'r': (0, -360 / 7 * u, 0), 's': S3(1, 1, 1) * (1 + 0.02 * np.sin(4 * np.pi * u))}); add(auge, True, lambda u: {'s': S3(1 + 0.05 * np.sin(4 * np.pi * u), 1, 1 - 0.92 * pop((u * 1.0) % 1, 0.44, 0.475, 0.485, 0.53))})       # blinzelt einmal
    for k in range(16): add(rn[k], True, lambda u, k=k: (lambda w: {'s': S3(1, 1, 1) * (1 + 0.24 * w), 't': (0, 0.035 * w, 0)})(max(0, np.cos(2 * np.pi * (2 * u - k / 16))) ** 6), rp(k))        # ein Glimmen läuft durch die Runen
    add(scheibe(1.0, GLUT, 56, 9, 0.36).r(-90, 0, 0).t(0, 0.007, 0), True, lambda u: {'s': S3(1, 1, 1) * (0.97 + 0.03 * np.sin(4 * np.pi * u))})
    for k in range(2): add(welle(1.0, 0.10, GLUT, 0.6, 88, 6, 0.012), True, lambda u, k=k: (lambda v: {'s': S3(1, 1, 1) * (1.0 - 0.90 * v) * sch(v, 0, 0.05) * (1 - sch(v, 0.92, 0.995))})((2 * u + 0.5 * k) % 1))
    for g, (n, h) in enumerate(((13, 0.24), (10, 0.17), (11, 0.12))): add.kette(flammen(100 + 40 * g, n, h).r(0, 9 * g, 0), True, Kf(h * 1.25), lambda u, v, g=g: {'r': (0, 3.6 * v * np.sin(2 * np.pi * (4 * u - 0.45 * v) + 2.1 * g), 0), 's': S3(1 + 0.018 * v * np.sin(2 * np.pi * (3 * u - 0.4 * v) + g), 1, 1 + 0.018 * v * np.sin(2 * np.pi * (3 * u - 0.4 * v) + g)), 't': (0, h * v * 0.28 * np.sin(2 * np.pi * (4 * u - 0.2 * v) + 2.1 * g), 0)})
    for k in range(14): o = (k * 0.618) % 1; a = k * 2.4; R = 0.95 * np.sqrt((k + 0.5) / 14); add(puff(0.011 + 0.004 * (k % 3), GLUT, 1.0, k, 8, 3), True, lambda u, o=o, a=a, R=R: (lambda v: {'t': (np.cos(a) * R + 0.05 * np.sin(2 * np.pi * v + a), 0.01 + 0.5 * v, np.sin(a) * R + 0.05 * np.cos(2 * np.pi * v)), 's': pop(v, 0, 0.12, 0.5, 1.0)})((2 * u + o) % 1))
    # ------------------------------------------------ Auslösen
    add = f.phase('impact', 0.85)
    for k in range(16): d = rp(k) / 0.782; add(rn[k], True, lambda u, d=d, k=k: (lambda v: {'t': d * 0.18 * float(out(v)) + np.array([0, 0.62 * float(out(v)), 0]), 'q': kipp(d, 80 * float(out(v))), 's': 1.0 + 0.5 * float(out(v)) - 1.5 * sch(v, 0.42, 0.95)})(zu((u - 0.01 * (k % 4)) / 0.9)), rp(k))
    add(aussen, True, lambda u: {'s': S3(1, 1, 1) * (1 + 0.10 * float(out(u / 0.3))) * (1 - 0.999 * (u > 0.5)), 't': (0, 0.05 * np.sin(np.pi * zu(u / 0.3)) - 0.06 * sch(u, 0.3, 0.5), 0), 'r': (0, 30 * float(out(u)), 0)}); add(innen + ste, True, lambda u: {'s': S3(1, 1, 1) * (1 - 0.98 * sch(u, 0.05, 0.42)), 'r': (0, -200 * u * u, 0)}); add(auge, True, lambda u: {'s': S3(1, 1, 1 - sch(u, 0.0, 0.10)) * (1 + u)})
    add(puff(0.42, a=0.8, seed=8, n=36, rings=8), True, lambda u: {'s': S3(1, 1.2, 1) * pop(u, 0.10, 0.24, 0.26, 0.7), 'r': (0, 80 * u, 0)}); add(welle(1.0, 0.30, GLUT, 0.85, 110, 7, 0.02), True, lambda u: {'s': S3(1, 1, 1) * (0.1 + 1.0 * float(out((u - 0.14) / 0.3))) * (u > 0.14) * (1 - sch(u, 0.35, 0.62))}); m = flammen(300, 26, 0.62).s(1, 1, 1); add.kette(m, True, Kf(0.75), lambda u, v: (lambda k: {'s': S3(1, max(k, 1e-3), 1), 'r': (0, 34 * u * v, 0), 't': (0, 0.75 * v * (k - 1) - 0.06 * sch(u, 0.58, 0.74), 0)})(1.15 * pop(u, 0.03, 0.22, 0.26, 0.66))); spruehen(add, 20, 0.9, 15, (0, 0.02, 0), None, 0.5, 0.09, 0.010, 0.12, 0.7); return f


def kipp(d, w):
    from gltf import quat_axis
    return quat_axis(np.cross([0, 1, 0], -d), np.radians(-w))


def bauen(i):
    f = ALL[i](); d = os.environ['BAU']; info = f.write(f'{d}/{f.id}.glb', f'{d}/{f.id}.json'); return f.id, f.name, f.kind, f.desc, info, {p['name']: len(p['j']) for p in f.ph}


if __name__ == '__main__':
    import multiprocessing as mp, shutil, subprocess
    aus = [a for a in sys.argv[1:] if not a.startswith('--')]; wahl = [i for i, q in enumerate(ALL) if not aus or q.__name__ in aus]; B = os.environ['BAU']; os.makedirs(B, exist_ok=True)
    with mp.get_context('fork').Pool(int(os.environ.get('PROZ', 2))) as p: R = p.map(bauen, wahl, chunksize=1)
    for i, *_, info, ge in R: print(f'{i:12s} {os.path.getsize(f"{B}/{i}.glb") / 1024:5.0f} KB', {k: (v['duration'], v['triangles'], ge[k]) for k, v in info.items()})
    if '--ablegen' in sys.argv:       # packen, ablegen, Einträge ergänzen (nur eigene IDs)
        RW = os.environ['RW']; ZIEL = os.path.join(HIER, '..', 'v2', 'assets', 'spells'); eigen = {}
        for i, name, art, _, info, _ in R:
            t = f'{B}/gepackt_{i}.glb'; shutil.copy(f'{B}/{i}.glb', t); subprocess.run(['node', f'{RW}/tools/assets/glb_pack.mjs', t], check=True, capture_output=True)
            eigen[i] = dict(name=name, el='feuer', kind={'Geschoss': 'bolt', 'Kegel': 'cone', 'Fläche': 'nova', 'Nahkampf': 'cone', 'Bodenzeichen': 'zone'}[art], enemy=True, clips=info, bytes=os.path.getsize(t), default='flight' if 'flight' in info else 'area', accent={'gt_natter': '#c8e020', 'gt_sonne': '#ffb428'}.get(i, '#ff6a20'))
            for z in (ZIEL, f'{RW}/v2/assets/spells'): os.makedirs(f'{z}/{i}', exist_ok=True); shutil.copy(t, f'{z}/{i}/{i}.glb'); shutil.copy(f'{B}/{i}.json', f'{z}/{i}/{i}.json')
        for z in (ZIEL, f'{RW}/v2/assets/spells'):
            m = f'{z}/manifest.json'; M = json.load(open(m)) if os.path.exists(m) else {}; fremd = {k: v for k, v in M.items() if k not in eigen}; M.update(eigen); assert all(M[k] == v for k, v in fremd.items()); open(m, 'w').write(json.dumps(M, indent=2, ensure_ascii=False)); print(m, len(M), 'Einträge')
