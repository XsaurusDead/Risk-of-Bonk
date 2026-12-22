"""Libelle, Ente und Entlein. Vorderseite +Z, Wasserlinie bei y = 0 (Libelle: Ursprung im Brustkorb)."""
from formen import *

def ringuv(stoff, K, LU, u0=0.0): return lambda s, a: streif(stoff, u0 + np.asarray(s) * LU / STREIFEN[stoff][2], pingpong(np.asarray(a) * K))
def je_n(v, p, q): return je(voll=v, pc=p, q=q) / max(S.q, 1e-6)


# ---------------------------------------------------------------- Libelle
def flug(q):
    """Zehn Flügelschläge je Sekunde, vordere und hintere Flügel versetzt, der Körper federt nach."""
    t = np.linspace(0, 1, 81); out = []
    for p in q.teile:
        b = np.stack([0 * t, 0.004 * np.sin(TAU * t * 2), 0 * t], 1); out.append((p['_k'], 'translation', t, p['pivot'] + b))
        if p.get('schlag'): sg, ph = p['schlag']; out.append((p['_k'], 'rotation', t, qfix([quat_axis((0.10, 0, sg), np.radians(4 + 30 * np.sin(TAU * (t_ * 10 + ph)))) for t_ in t])))
        else: out.append((p['_k'], 'rotation', t, qfix([quat_axis((1, 0, 0), np.radians(2.5 * np.sin(TAU * t_ * 2 + 0.8))) for t_ in t])))
    return out


@modell('Libelle', 'Schillernde Libelle', 'Tiere am Wasser', None, ao=0.015, boden=False, note='Schwirrt: vier Flügel schlagen versetzt (Clip „Fliegen“), im Kit über Schwingdaten')
def libelle(a):
    X = [0, .04, .10, .18, .26, .31, .36, .60, .82, .93, 1.0]; L = 0.115; HW = [.030, .052, .074, .084, .070, .040, .030, .024, .026, .030, .012]; blau, tuerkis, dunkel = lin('#1c62e8'), lin('#34d8c8'), lin('#0e1c34'); T = asset.PFX + a.name
    def col(s, w, Q, N):
        ab = np.clip((s - 0.31) / 0.05, 0, 1); r = (s - 0.34) / 0.66 * 9; band = np.clip(np.abs((r % 1) - 0.5) * 6 - 2.0, 0, 1) * ab; st = np.clip(np.cos(Q[:, 0] / (L * 0.084) * 7 + 0.4) * 2.2 - 0.3, 0, 1) * (1 - ab); c = tuerkis * (1 - ab)[:, None] + blau * ab[:, None]; c = c + (lin('#8cf4ff') - c) * (0.45 * np.clip(N[:, 1], 0, 1) ** 3)[:, None]; d = np.maximum(band, st * 0.85)[:, None]; return c * (1 - d) + dunkel * d
    def rel(s, w): r = (s - 0.34) / 0.66 * 9; return 0.004 * np.sin(np.pi * (r % 1)) ** 0.5 * (s > 0.34) + 0.003 * np.sin(w * TAU * 6) * (s < 0.30)
    m = koerper(X, [0, .004, .010, .012, .008, .004, .002, .000, -.004, -.006, -.006], HW, [h * 1.05 for h in HW], [h * 1.10 for h in HW], je(voll=150, pc=58, q=9), je(voll=36, pc=12, q=5), ringuv('metall', 2, 0.3), 1.0, farbe=lambda s, w, Q, N: col(s, w, Q * L, N), relief=rel if S.art != 'q' else None); m.P = m.P * L; m.P[:, 2] -= L * 0.30
    kopf = np.array([0, 0.0025, L * 0.215]); m = m + kugel(L * 0.052, je_n(24, 10, 4), 'metall', '#1c8c8c', sy=0.85).t(*kopf)
    for sg in (-1, 1):
        e = kugel(L * 0.052, je_n(34, 12, 5), 'weiss', '#ffffff'); d = norm(e.P); e.C = rampe(['#2c1040', '#a01c5c', '#f0603c', '#ffd080'], 0.25 + 0.65 * d[:, 1] + 0.25 * d[:, 2])
        if S.art == 'voll': e.C = np.clip(e.C * (1 + 0.16 * np.sign(np.sin(d[:, 1] * 46) * np.sin(np.arctan2(d[:, 0], d[:, 2]) * 26)))[:, None], 0, 1)
        m = m + e.s_(0.85, 1.05, 1.0).t(sg * L * 0.046, kopf[1] + L * 0.012, kopf[2] + L * 0.004)
        if S.art != 'q':
            m = m + rohr([kopf + [sg * L * 0.012, L * 0.03, L * 0.035], kopf + [sg * L * 0.03, L * 0.065, L * 0.075]], lambda t: L * 0.005 * (1 - 0.7 * t), je_n(6, 4, 3), 'weiss', '#141c2c', zu=False)
            for k, (z, l) in enumerate(((0.155, 0.9), (0.10, 1.05), (0.04, 1.2))): p = np.array([sg * L * 0.045, -L * 0.06, L * z]); q1 = p + np.array([sg * 0.085, -0.055, 0.03 - 0.03 * k]) * L * l; q2 = q1 + np.array([sg * 0.01, -0.10, 0.03 - 0.02 * k]) * L * l; q3 = q2 + np.array([-sg * 0.02, -0.035, 0.05]) * L * l; m = m + rohr(np.array([p, q1, q2, q3]), lambda t: L * 0.0075 * (1 - 0.65 * t), je_n(7, 4, 3), 'weiss', '#141c2c', zu=False)
            m = m + rohr([(sg * L * 0.012, -L * 0.004, -L * 0.79), (sg * L * 0.030, 0, -L * 0.845)], lambda t: L * 0.008 * (1 - 0.6 * t), je_n(6, 4, 3), 'weiss', '#141c2c')
    a.teil(m, (0, 0, 0), Motion('starr', bob=0.006, bob_c=9, osc=2.0, osc_c=6, axis=(1, 0, 0)), name=T + '_Koerper')
    for i, (z, l, c, pf, y) in enumerate(((0.155, 0.070, 0.0165, 0.10, 0.080), (0.075, 0.064, 0.0205, -0.16, 0.070))):
        for sg in (-1, 1):
            p = np.array([sg * L * 0.030, L * y, L * z])
            def fn(u, v): b = c * np.clip(0.30 + 1.1 * u ** 0.7, 0, 1) * np.clip((1.02 - u) * 7, 0, 1) ** 0.45 * (1.0 if i == 0 else 1.10 - 0.25 * u); x = l * u; zz = pf * x + (1 - v - 0.30) * b; w = (0.0009 * np.sin(u * 40) * np.sin(v * 9) * (S.art == 'voll') + 0.0012 * np.sin(v * np.pi)) * np.clip(u * 5, 0, 1); return np.stack([sg * x, 0.07 * x - 0.02 * x * u + w, zz], -1) + p
            f = flaeche(fn, je_n(34, 9, 3), je_n(12, 3, 1), 'fluegel', None, beid=False, minu=3, minv=1, streu=0, uvfn=lambda u, v: streif('fluegel', (i * 2 + (sg > 0) + 0.02 + 0.96 * u) / 8, v), col=lambda u, v: rampe(['#ffdc9c', '#c4f4f4', '#d4c8ff', '#a8f4e4', '#f4d8ff'], u * 0.9 + 0.1 * v)); fnn = np.cross(f.P[f.F[:, 1]] - f.P[f.F[:, 0]], f.P[f.F[:, 2]] - f.P[f.F[:, 0]])
            if fnn[:, 1].sum() < 0: f.F = f.F[:, ::-1]
            f.N = norm(np.abs(normalen(f.P, f.F)) * [0, 1, 0] + [0, 0.2, 0]); f = f.stoff('schiller')
            if S.art == 'voll': f = f + rohr(np.stack([fn(np.array([[u]]), np.array([[0.0]]))[0, 0] for u in np.linspace(0, 0.97, 16)]), lambda t: 0.00055 * (1.2 - 0.7 * t), 6, 'weiss', '#1c2c3c')
            a.teil(f, tuple(p), Motion('starr', osc=30, osc_c=114, axis=(0.10, 0, sg), bob=0.006, bob_c=9, ph=0.0 if i == 0 else 0.35), schlag=(sg, 0.0 if i == 0 else 0.35), name=T + ('_FluegelVorn' if i == 0 else '_FluegelHinten') + ('Links' if sg > 0 else 'Rechts'))
    a.clips.append(('Fliegen', flug))


# ---------------------------------------------------------------- Ente
XE = [0, .03, .09, .20, .34, .50, .66, .80, .91, 1.0]
ENTE = dict(Y=[.060, .055, .045, .035, .030, .032, .050, .085, .125, .160], HW=[.020, .080, .140, .188, .208, .200, .160, .100, .055, .012], HO=[.025, .080, .125, .155, .168, .160, .125, .078, .040, .010], HU=[.025, .090, .140, .165, .172, .160, .130, .085, .048, .012])


def rot_achse(ax, w): x, y, z = norm(np.asarray(ax, float)); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + np.sin(w) * K + (1 - np.cos(w)) * K @ K
def _weich(t, a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def gruendeln(q):
    """Kopf und Brust tauchen ab, das Heck steht senkrecht und wackelt, die Füße paddeln; danach auftauchen, Kopf schütteln."""
    t = np.linspace(0, 5, 101); L = q.masse; n1 = np.maximum(t - 3.9, 0); im = _weich(t, 1.0, 1.3) - _weich(t, 3.0, 3.3); kipp = np.radians(82) * (_weich(t, 0.3, 1.1) - _weich(t, 3.2, 3.9)) + np.radians(9) * np.exp(-n1 * 2.2) * np.sin(n1 * 7) - np.radians(7) * np.exp(-((t - 0.18) / 0.10) ** 2); roll = np.radians(7) * np.sin(t * 9) * im + np.radians(6) * np.sin(n1 * 5) * np.exp(-n1 * 1.5) * _weich(5 - t, 0, 0.4); sink = -0.05 * L * im + 0.03 * L * np.sin(t * 6) * im; c = np.array([0, 0.03 * L, -0.05 * L]); out = []; kipp = kipp - kipp[0] * (1 - t / 5) - kipp[-1] * t / 5
    for p in q.teile:
        R_, T_ = [], []; n = p.get('name') or ''
        for i, x in enumerate(t):
            R = rot_achse((0, 0, 1), roll[i]) @ rot_achse((1, 0, 0), kipp[i]); r = qmul(quat_axis((0, 0, 1), roll[i]), quat_axis((1, 0, 0), kipp[i]))
            if 'Kopf' in n: s = np.radians(24) * np.sin(x * 16) * np.exp(-((x - 4.35) / 0.25) ** 2); r = qmul(r, qmul(quat_axis((0, 1, 0), s), quat_axis((1, 0, 0), np.radians(38) * im[i] + np.radians(10) * im[i] * np.sin(x * 11))))
            if 'Schwanz' in n: r = qmul(r, quat_axis((0, 1, 0), np.radians(16) * np.sin(x * 22) * max(im[i], np.exp(-((x - 4.3) / 0.35) ** 2))))
            if 'Fuss' in n: r = qmul(r, quat_axis((1, 0, 0), np.radians(28) * np.sin(x * 12 + (np.pi if 'Links' in n else 0)) * (0.3 + 0.7 * im[i])))
            R_.append(r); T_.append(c + R @ (p['pivot'] - c) + [0, sink[i], 0])
        out += [(p['_k'], 'rotation', t, qfix(R_)), (p['_k'], 'translation', t, np.array(T_))]
    return out


def schwimmen(q):
    t = np.linspace(0, 2, 49); w = np.pi * t; out = []; c = np.array([0, 0.02 * q.masse, 0]); L = q.masse
    for p in q.teile:
        R_, T_ = [], []; n = p.get('name') or ''
        for x in w:
            ro, gi = np.radians(4.0) * np.sin(x), np.radians(3.0) * np.cos(x); r = qmul(quat_axis((0, 0, 1), ro), quat_axis((0, 1, 0), gi)); R = rot_achse((0, 0, 1), ro) @ rot_achse((0, 1, 0), gi); pos = c + R @ (p['pivot'] - c) + [0, 0.012 * L * np.sin(2 * x), 0]
            if 'Kopf' in n: r = qmul(quat_axis((1, 0, 0), np.radians(5) * np.sin(2 * x + 0.6)), quat_axis((0, 1, 0), -gi * 0.6)); pos = pos + [0, 0, 0.022 * L * np.sin(2 * x)]
            if 'Schwanz' in n: r = qmul(r, quat_axis((0, 1, 0), np.radians(10) * np.sin(2 * x + 1)))
            if 'Fuss' in n: r = qmul(r, quat_axis((1, 0, 0), np.radians(34) * np.sin(2 * x + (np.pi if 'Links' in n else 0))))
            R_.append(r); T_.append(pos)
        out += [(p['_k'], 'rotation', t, qfix(R_)), (p['_k'], 'translation', t, np.array(T_))]
    return out


def feder(P, L, O, la, br, c, g, form='oval'): return blaetter(np.atleast_2d(P), np.atleast_2d(L), np.atleast_2d(O), la, br, np.atleast_2d(c), form, je(voll=3, pc=2, q=0), 'blatt', 'atlas', 0.55, g, falz=-0.16, haeng=0.06, verl=(0.86, 1.10))


def ente(a, L, kueken=False):
    g = np.random.default_rng(91 if kueken else 90); P0 = ENTE; K = je(voll=8, pc=8, q=4); a.masse = L; T = asset.PFX + a.name; HWf = [q * (1.12 if kueken else 1) for q in P0['HW']]; haut_ = 'samt' if kueken else 'gefieder'; kopfhaut = 'samt'; g0, g1, w0, w1 = (0.20, 0.62, 20, 82) if not kueken else (0.30, 0.40, 40, 52)
    braun, grau_, weiss, schwarz = lin('#7c4426'), lin('#d4cdc2'), lin('#fbf8f0'), lin('#20222c'); gelb, ocker = lin('#ffe070'), lin('#a4702c')
    def col(s, w, Q, N):
        y = N[:, 1]
        if kueken: r = np.clip((y - 0.25) * 2.2 + 0.4 * np.sin(s * 22), 0, 1)[:, None] * np.clip(s * 5 - 0.6, 0, 1)[:, None]; return (gelb * (1 - r) + ocker * r) * (1 + 0.06 * np.sin(s * 60 + w * 50))[:, None]
        b = np.clip((0.235 + 0.02 * np.sin(w * 40) - s) / 0.05, 0, 1)[:, None]; h = np.clip((s - 0.80 + 0.06 * np.clip(-y, 0, 1)) / 0.04, 0, 1)[:, None]; u = np.clip(-y * 1.6, 0, 1)[:, None]; c = grau_ * (1 - u) + weiss * u; c = c * (1 - b) + braun * b; return c * (1 - h) + schwarz * h
    def rel(s, w): h, _ = schuppen(s, w, 26, 22); return 0.010 * (h - 0.6) * np.clip((s - 0.03) * 12, 0, 1) * np.clip((1 - s) * 9, 0, 1) * L
    rumpf = koerper(XE, P0['Y'], HWf, P0['HO'], P0['HU'], je(voll=120, pc=30, q=9), je(voll=96, pc=24, q=8), ringuv(haut_, K, L * 1.5), L, 2.1, farbe=col, relief=rel if S.art == 'voll' and not kueken else None)
    # Flügel: gewölbte Decke, drei Reihen Deckfedern, Spiegel und lange Schwingen
    for sg in (-1, 1):
        def fl(u, v, sg=sg, d=0.0): s = g0 + g1 * u; w = np.radians(w0 + w1 * v * (1 - 0.45 * u ** 2) - 6 * u); hw, ho, y = (linie(XE, q, s) for q in (HWf, P0['HO'], P0['Y'])); dick = 0.036 * np.sin(np.pi * np.clip(u * 0.90 + 0.02, 0, 1)) ** 0.6 * np.sin(np.pi * np.clip(v * 0.96, 0, 1)) ** 0.55 - 0.004 + d; return np.stack([sg * (hw * np.sin(w) + dick * np.sin(w)), y + ho * np.cos(w) + dick * np.cos(w), 0.5 - s], -1) * L
        def fcol(u, v):
            if kueken: return rampe(['#ffec84', '#d8a048'], np.clip(0.4 + 0.5 * np.sin(u * 5), 0, 1))
            sp = (u > 0.55) & (u < 0.80) & (v > 0.52) & (v < 0.90); bo = (u > 0.52) & (u < 0.83) & (v > 0.46) & (v < 0.94) & ~sp; c = rampe(['#a89c90', '#8c8278', '#5c5450'], u); return np.where(sp[..., None], rampe(['#2c50e8', '#5c34d0', '#20a0c8'], v * 1.4 - 0.5), np.where(bo[..., None], lin('#f8f6f0'), c))
        w = flaeche(fl, je_n(44, 14, 4), je_n(28, 8, 2), haut_, None, beid=False, minu=3, minv=2, streu=0, uvfn=lambda u, v: streif(haut_, u * 0.30, pingpong(v * 2)), col=fcol); fn = np.cross(w.P[w.F[:, 1]] - w.P[w.F[:, 0]], w.P[w.F[:, 2]] - w.P[w.F[:, 0]])
        if (fn[:, 0] * sg).sum() < 0: w.F = w.F[:, ::-1]
        w.N = normalen(w.P, w.F); rumpf = rumpf + w
        if not kueken:
            pr = je(voll=9, pc=6, q=2); E1 = lambda x: np.array([x])   # Schwingen hinten, leicht gekreuzt
            for k in range(pr): v = 0.10 + 0.75 * k / max(1, pr - 1); p = fl(E1(0.86), E1(v), d=0.004 + 0.003 * (pr - k))[0]; d = np.array([-sg * (0.30 - 0.20 * v), 0.16 + 0.10 * (1 - v), -1.0]); o = np.array([sg * (0.35 + 0.6 * v), 0.9 - 0.5 * v, 0.1]); rumpf = rumpf + feder(p, d, o, L * (0.27 - 0.09 * v), L * (0.055 if pr > 2 else 0.12), lin('#4a4448') * (1.2 - 0.3 * (k % 2)), g)
            if S.art == 'voll':
                for r_, u in enumerate((0.16, 0.30, 0.44, 0.56)):
                    for k in range(8): v = 0.08 + 0.84 * (k + 0.5 * (r_ % 2)) / 8; p = fl(E1(u), E1(v), d=0.004)[0]; q = fl(E1(u + 0.06), E1(v), d=0.006)[0]; o = norm(fl(E1(u), E1(v), d=0.05)[0] - p); rumpf = rumpf + feder(p, q - p, o, L * 0.115, L * 0.060, lin(('#a89c90', '#9a8e84', '#b4aaa0', '#8c8078')[r_]) * g.uniform(0.9, 1.12), g)
    if S.art == 'voll' and not kueken:   # Flankenfedern
        for k in range(60): s = g.uniform(0.28, 0.76); sg = 1 if k % 2 else -1; w = np.radians(g.uniform(104, 128)); hw, hu, y = (float(linie(XE, q, np.array([s]))[0]) for q in (HWf, P0['HU'], P0['Y'])); o = np.array([sg * np.sin(w), np.cos(w), 0]); p = np.array([sg * hw * np.sin(w), y + hu * np.cos(w), 0.5 - s]) * L; rumpf = rumpf + feder(p + o * 0.002, np.array([0, 0.05, -1.0]), o, L * 0.08, L * 0.045, lin('#dcd6cc') * g.uniform(0.88, 1.08), g)
    z = je(voll=3600, pc=0, q=0) if kueken else 0
    if z: i = g.integers(0, len(rumpf.F), z); q = rumpf.P[rumpf.F[i]].mean(1); o = norm(rumpf.N[rumpf.F[i]].mean(1)); c = rumpf.C[rumpf.F[i, 0]]; k = q[:, 1] > -0.02 * L; q, o, c = q[k], o[k], c[k]; rumpf = rumpf + blaetter(q - o * 0.002, norm(o * 0.34 + np.array([0, 0.02, -0.9]) + g.normal(0, 0.14, o.shape)), o, L * 0.062, L * 0.0085, np.clip(c * g.uniform(0.95, 1.2, (len(q), 1)), 0, 1), 'nadel', 0, 'weiss', 'atlas', 0.8, g)   # Flaum
    mo = lambda **k: Motion('starr', bob=0.012 * L, bob_c=4, **k); a.teil(rumpf, (0, 0, 0), mo(osc=2.6, osc_c=4, axis=(0.15, 0.25, 1)), name=T + '_Rumpf')
    # Hals und Kopf
    kg = 1.28 if kueken else 1.0; hk = 0.86 if kueken else 1.0; pf = np.array([(0, 0.020, 0.270), (0, 0.130, 0.330), (0, 0.215 * hk, 0.372), (0, 0.300 * hk, 0.385), (0, 0.390 * hk, 0.380), (0, 0.440 * hk, 0.385)]) * L; ra = np.array([0.165, 0.142, 0.096, 0.064, 0.058, 0.050]) * L * (1.06 if kueken else 1)
    ha = rohr(spline(pf, je(voll=12, pc=4, q=1)), lambda t: float(linie([0, 0.285, 0.50, 0.70, 0.89, 1.0], ra, t)), je_n(48, 20, 8), kopfhaut, None, zu=False, skal=1.4); t = ha.P[:, 1] / L
    if kueken: ha.C = rampe(['#ffe070', '#ffe67c', '#ffea88'], (t - 0.05) / 0.35)
    else: gr = rampe(['#0c5c3c', '#18a060', '#2cc88c'], 0.4 + 0.45 * ha.N[:, 2] + 0.25 * ha.N[:, 1]); ha.C = np.where((t < 0.240)[:, None], braun, np.where((t < 0.275)[:, None], weiss, gr))
    hz = 0.405 * L; hy = 0.455 * hk * L; X2 = [0, .06, .18, .36, .56, .76, .92, 1.0]; kk = koerper(X2, [-.02, -.02, .0, .03, .05, .04, .02, .01], [.10, .19, .28, .335, .345, .29, .17, .06], [.09, .16, .27, .36, .38, .31, .18, .06], [.10, .18, .25, .30, .31, .27, .17, .06], je(voll=60, pc=18, q=7), je(voll=64, pc=20, q=8), ringuv(kopfhaut, je(voll=8, pc=4, q=2), 0.30), 0.205 * L * kg, 2.0)
    if kueken: r = np.clip(kk.N[:, 1] * 2.2 - 1.0, 0, 1)[:, None]; kk.C = lin('#ffea88') * (1 - r) + lin('#b07c34') * r
    else: kk.C = rampe(['#07402c', '#0f8a54', '#24c890', '#5cb8f0'], 0.30 + 0.42 * kk.N[:, 1] + 0.18 * kk.N[:, 2] + 0.10 * np.abs(kk.N[:, 0]))
    ko = ha + kk.t(0, hy, hz); X3 = [0, .10, .30, .60, .85, 1.0]; bc = '#f4b41c' if not kueken else '#e08a3c'; bl = 0.150 * L * (0.78 if kueken else 1); bz = hz + 0.0925 * L * kg + bl * 0.42; by = hy - 0.012 * L
    ob = koerper(X3, [.0, .02, .015, .03, .08, .13], [.10, .22, .25, .20, .20, .21], [.015, .05, .065, .10, .17, .22], [.015, .03, .03, .035, .04, .05], je(voll=36, pc=12, q=4), je(voll=36, pc=12, q=6), ringuv('pilz', 2, 0.1), bl, 2.4).f(bc); ob.C = np.clip(ob.C * (0.80 + 0.30 * np.clip(ob.N[:, 1:2] + 0.3, 0, 1)), 0, 1); ko = ko + ob.t(0, by, bz)
    if S.art != 'q':
        ub = koerper(X3, [-.045, -.05, -.05, -.05, -.05, -.05], [.07, .19, .22, .175, .17, .17], [.01, .015, .015, .015, .015, .015], [.01, .03, .045, .055, .06, .06], je(voll=30, pc=8), je(voll=28, pc=8), ringuv('pilz', 2, 0.1), bl * 0.95, 2.4).f('#d8861c' if not kueken else '#c4702c'); ko = ko + ub.t(0, by, bz - bl * 0.02) + kugel(0.010 * L, je_n(10, 6, 4), 'pilz', '#5c4a28', sy=0.5).t(0, by + bl * 0.02, bz + bl * 0.475)
        for sg in (-1, 1): ko = ko + dreh([(0, 0.6), (0.6, 0.45), (1, 0)], je_n(10, 5, 4), 'weiss', '#5c3414', hart=180).s_(0.0065 * L, 0.005 * L, 0.011 * L).r(0, 0, -sg * 52).t(sg * 0.108 * bl, by + 0.118 * bl, bz + 0.12 * bl)
    for sg in (-1, 1): ko = ko + auge((sg * 0.0585 * L * kg, hy + 0.022 * L * kg, hz + 0.038 * L * kg), 0.0195 * L * (1.25 if kueken else 1), sg, '#3c2414' if not kueken else '#241810', '#08080c')
    if kueken and S.art == 'voll':   # Flaum an Hals und Kopf
        i = g.integers(0, len(ha.F), 1100); q = ha.P[ha.F[i]].mean(1); o = norm(ha.N[ha.F[i]].mean(1)); ko = ko + blaetter(q - o * 0.001, norm(o * 0.36 + np.array([0, -0.75, -0.35]) + g.normal(0, 0.16, o.shape)), o, L * 0.052, L * 0.0082, np.clip(ha.C[ha.F[i, 0]] * g.uniform(0.98, 1.15, (len(q), 1)), 0, 1), 'nadel', 0, 'weiss', 'atlas', 0.8, g)
    if kueken and S.art == 'voll': i = g.integers(0, len(kk.F), 2000); q = kk.P[kk.F[i]].mean(1) + [0, hy, hz]; o = norm(kk.N[kk.F[i]].mean(1)); ok = (q[:, 2] < hz + 0.078 * L) & ~((np.abs(q[:, 1] - hy - 0.022 * L * kg) < 0.03 * L) & (np.abs(q[:, 2] - hz - 0.038 * L * kg) < 0.035 * L)); ko = ko + blaetter(q[ok] - o[ok] * 0.001, norm(o[ok] * 0.42 + np.array([0, 0.10, -0.8]) + g.normal(0, 0.15, o[ok].shape)), o[ok], L * np.interp(q[ok][:, 2], [hz, hz + 0.078 * L], [0.048, 0.022]), L * 0.0080, np.clip(kk.C[kk.F[i, 0]][ok] * 1.08, 0, 1), 'nadel', 0, 'weiss', 'atlas', 0.8, g)
    a.teil(ko, (0, 0.13 * L, 0.33 * L), mo(osc=5.0, osc_c=3, axis=(0.35, 1, 0.3)), name=T + '_Kopf')
    # Schwanz mit Erpellocken
    sz = np.array([0, 0.115 * L, -0.40 * L]); n = je(voll=9, pc=7, q=3) if not kueken else je(voll=5, pc=3, q=2); sw = M()
    for x in np.linspace(-1, 1, n): sw = sw + feder(sz + [x * 0.035 * L, -0.012 * L * abs(x), 0], np.array([x * 0.42, 0.42 - 0.1 * abs(x), -1.0]), np.array([x * 0.25, 1.0, 0.35]), L * (0.20 - 0.03 * abs(x)) * (0.55 if kueken else 1), L * (0.075 if n > 3 else 0.12), lin('#f4f0e8') if not kueken else lin('#d8a03c'), g)
    sw = sw + M(sw.P.copy(), -sw.N, sw.U, sw.C * 0.8, sw.G, sw.F[:, ::-1])
    if not kueken and S.art != 'q':
        for k in range(3): q = np.linspace(0, 1, je(voll=18, pc=7)); w_ = q * 4.4; rr = 0.045 * L * (1 - 0.45 * q); A = np.stack([np.full_like(q, (k - 1) * 0.022 * L), 0.195 * L - np.cos(w_) * rr, -0.43 * L - np.sin(w_) * rr], 1); sw = sw + rohr(A, lambda t: 0.011 * L * (1.05 - 0.75 * t), je_n(8, 5, 3), 'weiss', '#1c2030')
    a.teil(sw, tuple(sz), mo(osc=7, osc_c=6, axis=(0, 1, 0.3), ph=0.2), name=T + '_Schwanz')
    if S.art != 'q':
        for sg, nm in ((-1, 'Rechts'), (1, 'Links')):
            h = np.array([sg * 0.075, -0.10, -0.02]) * L; f_ = h + np.array([sg * 0.01, -0.105, -0.02]) * L; c = '#f08a24' if not kueken else '#d88a3c'; b = rohr([h, (h + f_) / 2 + [0, 0, -0.01 * L], f_], 0.012 * L, je_n(12, 6, 4), 'pilz', c)
            def web(u, v, f_=f_): w = (np.asarray(u) - 0.5) * 1.25; r = 0.125 * L * v * (1 - 0.13 * np.abs(np.sin(u * TAU)) * (v > 0.6)); return np.stack([f_[0] + np.sin(w) * r, f_[1] - 0.012 * L * np.sin(np.pi * np.clip(v, 0, 1)) + 0.004 * L * np.cos(u * 2 * TAU), f_[2] + np.cos(w) * r], -1)
            b = b + flaeche(web, je_n(24, 8, 4), je_n(8, 3, 1), 'pilz', c, dick=0.006 * L, minu=4, minv=1) + sum((rohr(web(np.full(4, u), np.linspace(0, 1.06, 4)), lambda t: 0.0075 * L * (1.1 - 0.6 * t), je_n(8, 4, 3), 'pilz', c) for u in (0.0, 0.5, 1.0)), M()); a.teil(b, tuple(h), mo(osc=24, osc_c=12, axis=(1, 0, 0), ph=0.0 if sg < 0 else 0.5), name=T + '_Fuss' + nm)
    a.clips += [('Schwimmen', schwimmen), ('Gruendeln', gruendeln)]


modell('Ente', 'Stockente (Erpel)', 'Tiere am Wasser', None, ao=0.05, boden=False, note='Schwimmt, wackelt mit Kopf und Schwanz, paddelt; Clips „Schwimmen“ und „Gruendeln“ (Kopf unter Wasser)')(lambda a: ente(a, 0.52))
modell('Entlein', 'Entlein', 'Tiere am Wasser', None, ao=0.03, boden=False, note='Küken mit Flaum; Clips „Schwimmen“ und „Gruendeln“')(lambda a: ente(a, 0.21, True))
