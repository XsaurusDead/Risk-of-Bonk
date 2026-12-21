"""Azgoroth, zweite Form: der Phönixdrache. Gleiches Skelett und gleicher Körper wie die Lavaform (der Formwechsel ist dadurch
nahtlos), aber neue Bemalung, Federschwingen statt Flughaut, Federkrone, Mähne, Beinfedern und drei lange Schweiffedern."""
import numpy as np
import koerper as KP
import drache as D
from koerper import *
from teile import *
from drache import mixc, march, skin_like, occlusion, finger_curve, _segs

FED = [(0, '#5e0e08'), (0.22, '#b3240c'), (0.5, '#ee5f10'), (0.78, '#ffae26'), (1, '#fff0b0')]
FED2 = [(0, '#7a1408'), (0.35, '#d8440c'), (0.7, '#ff9a20'), (1, '#ffe694')]
GOLD = [(0, '#5a2308'), (0.2, '#b06312'), (0.55, '#f0b234'), (0.85, '#ffe28a'), (1, '#fffbe6')]
KLAUE = [(0, '#6a3208'), (0.4, '#2a120a'), (0.8, '#120806'), (1, '#ff9a2a')]


def paint(V, N):
    """Glutgold statt Dunkelrot: Schuppen von Scharlach am Rücken bis Gold am Bauch, die Fugen glühen."""
    De, grp = region(V); s, Q, _ = centerline(V); bf = belly_factor(V, N, grp, s, Q)
    cell = np.where(grp == 3, 0.055, np.where(grp >= 4, 0.07, 0.1)); e = np.zeros(len(V)); rnd = np.zeros(len(V))
    for c in np.unique(cell): m = cell == c; f1, f2, i = worley(V[m], c, 7); e[m] = np.clip((f2 - f1) / (0.3 * c), 0, 1); rnd[m] = (i % 997) / 997
    r = V - Q; ln = np.maximum(np.linalg.norm(r, axis=1), 1e-6); up = np.where(grp == 1, -r[:, 2] / ln, np.where(grp >= 4, N[:, 1] * 0.5 - 0.05, r[:, 1] / ln))
    col = ramp(np.clip(0.5 - 0.5 * up + 0.16 * (rnd - 0.5), 0, 1), [(0, '#9c1c0a'), (0.35, '#d93c0c'), (0.65, '#ff7e18'), (1, '#ffc040')])
    pw = np.where(grp == 1, 0.14, np.where(grp == 2, 0.13, 0.17)); u = (s / pw) % 1.0; gr = ss(0.0, 0.14, np.minimum(u, (1 - u) * 1.3))
    col = mixc(col, mixc(hexc('#e07a1c')[None], ramp(ss(0.1, 0.8, u), [(0, '#ffb840'), (1, '#fff0c0')]), gr), ss(0.25, 0.7, bf))
    low = (1 - ss(0.0, 0.6, V[:, 1])) * (grp >= 4); col = mixc(col, hexc('#4a1408')[None], 0.75 * low)
    front = V[:, 2] > HB[2] + 0.2; pd = plane(V, M0, MN); inner = front & (grp == 3) & (((pd < 0.012) & (N @ MN < -0.5)) | ((N @ MN < -0.05) & (np.abs(V[:, 0]) < 0.15) & (pd < 0.09))); col[inner] = hexc('#a8300e')
    col = mixc(hexc('#6a1606')[None], col, 0.45 + 0.55 * np.where(bf > 0.4, 1, ss(0, 1, e))) * (0.58 + 0.42 * occlusion(KP.body, V, N))[:, None]
    G = 0.42 * (1 - ss(0.0, 0.8, e)) * (1 - ss(0.2, 0.5, bf)) * (0.4 + 0.6 * ss(-0.5, 0.6, up)) + 0.55 * ss(0.5, 0.9, bf) * (1 - gr) * np.isin(grp, [0, 1, 2])
    f1, f2, i = worley(V + 0.05 * np.sin(V[:, [1, 2, 0]] * 9), 0.7, 3); G = np.maximum(G, 0.72 * (1 - ss(0.004, 0.04, f2 - f1)) * np.isin(grp, [0, 1, 4, 5]) * (1 - ss(0.2, 0.5, bf)) * (V[:, 1] > 0.5))
    G = np.maximum(G, 0.45 * low * (1 - ss(0, 0.7, e))); nos = np.minimum(*[np.linalg.norm(V - hp(sx * 0.11, 0.07, 1.31), axis=1) for sx in (1, -1)]); G = np.maximum(G, 0.8 * (1 - ss(0.018, 0.05, nos)))
    return col, np.maximum(G, np.where(inner, 0.7 * (1 - ss(0.3, 0.95, V[:, 2] - HB[2])), 0))


# ---------------------------------------------------------------- Federn
_TOPO = {}


def _topo(n, m):
    if (n, m) not in _TOPO:
        F = []
        for i in range(n - 1):
            for j in range(m - 1): a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j, (i + 1) * m + j + 1; F += [(a, b, d), (a, d, c)] if (j < m // 2) else [(a, b, c), (b, d, c)]
        _TOPO[(n, m)] = np.array(F)
    return _TOPO[(n, m)]


def feder(root, d, nrm, L, w, w_bones, st=FED, curve=0.12, side=0.0, n=10, m=5, glow=(0.08, 0.8), tone=1.0, spitz=0.75, auge=False):
    """Eine Feder: Schaft mit Fahne, leicht gekielt und gebogen, ausgefranster Rand, glühende Spitze. nrm = Oberseite."""
    root = np.asarray(root, float); d = np.asarray(d, float); d = d / np.linalg.norm(d); nrm = np.asarray(nrm, float); nrm = nrm - d * (nrm @ d); nrm /= max(1e-9, np.linalg.norm(nrm)); s = np.cross(nrm, d)
    u = np.linspace(0, 1, n); v = np.linspace(-1, 1, m); wid = w * np.clip(np.sin(np.pi * np.clip(0.1 + 0.9 * u, 0, 1) ** 1.25), 0, 1) ** spitz + 0.006
    if auge: wid = wid * 0.45 + w * 1.25 * np.exp(-((u - 0.86) / 0.1) ** 2)
    C_ = root + d * (L * u)[:, None] - nrm * (curve * L * u ** 2)[:, None] + s * (side * L * u ** 2)[:, None]
    fr = 1 + (0.0 if auge else 0.1) * np.where(np.arange(n) % 2, 1, -1)[:, None] * np.abs(v)[None] ** 3
    P = C_[:, None] + s * (wid[:, None] * v[None] * fr)[..., None] - nrm * (0.22 * wid[:, None] * np.abs(v)[None] ** 1.5)[..., None] - d * (0.28 * wid[:, None] * np.abs(v)[None] ** 2 * 0.6)[..., None]
    P = P.reshape(-1, 3); F = _topo(n, m); uu = np.repeat(u, m); av = np.tile(np.abs(v), n); N = vnormals(P, F)
    if (N @ nrm).mean() < 0: F = F[:, ::-1]; N = -N
    c = ramp(np.clip(uu * 0.92 + 0.1 * av, 0, 1), st) * (tone * (0.82 + 0.18 * (1 - av)))[:, None]; schaft = np.exp(-(av / 0.12) ** 2); c = mixc(c, hexc('#ffd878')[None], 0.75 * schaft * (1 - 0.3 * uu)); g = glow[0] + (glow[1] - glow[0]) * uu ** 2.6 + 0.18 * av ** 3 * uu
    if auge: r2 = np.sqrt(((uu - 0.86) / 0.085) ** 2 + (av / 0.8) ** 2); c = np.where((r2 < 0.55)[:, None], hexc('#a01408'), np.where((r2 < 1.0)[:, None], hexc('#fff2b8'), c)); g = np.where(r2 < 0.55, 0.45, np.where(r2 < 1.0, 1.0, g))
    W = np.zeros((2 * len(P), NB))
    for b, x in w_bones.items(): W[:, IDX[b]] = x
    return Teil(np.vstack([P + N * 0.004, P - N * 0.004]), np.vstack([F, F[:, ::-1] + len(P)]), np.vstack([N, -N]), np.vstack([c, c * 0.92]), np.r_[g, g * 0.9], W)


def schwingen(q):
    out = []; k = lambda n: max(5, int(round(n * q ** 0.6))); n, m = (12, 5) if q > 0.8 else (8, 3)
    # Arm, Krallen und Fingerstrahlen von der Lavaform übernehmen und vergolden
    for t in D.wings(q):
        st = getattr(t, 'st', '-')
        if st == '-': continue                               # Flughäute weglassen
        if st is None: t.C = ramp(np.clip(t.C.sum(1) / 1.1, 0, 1), [(0, '#7a1a08'), (0.45, '#d8480e'), (1, '#ffb84a')]); t.G = 0.4 * (1 - np.clip(t.C[:, 0] * 1.4 - 0.4, 0, 1))
        else: neu = KLAUE if st == D.CLAW else GOLD; t.C = ramp(t.t, neu); t.G = 0.25 * t.t ** 2 + (0.5 * (t.t > 0.85) if neu is KLAUE else 0)
        out.append(t)
    for sx, s in ((1, 'L'), (-1, 'R')):
        W0, E, S0 = head('WingHand' + s), head('WingFore' + s), head('Wing' + s); tips = [np.array(p) * [sx, 1, 1] - W0 for p in FINGER_TIPS]; nw = np.cross(tips[0], tips[3]); nw /= np.linalg.norm(nw); nw *= np.sign(nw @ [sx * 0.4, 0.8, 0.3]); f4 = tips[3]; dE = np.array([-sx * 0.12, -0.62, -0.78]); dS = np.array([sx * 0.02, -0.28, -0.96])

        def hand(x):   # x: 0 = erster Finger .. 3 = vierter Finger
            a = min(2, int(x)); f = x - a; return tips[a] * (1 - f) + tips[a + 1] * f, {f'Finger{a + 1}{s}': 1 - f, f'Finger{a + 2}{s}': f}
        for row, (cnt, len_, wid, off, base) in enumerate(((k(19), 1.2, 0.3, 0.0, 0.1), (k(18), 0.72, 0.25, 0.035, 0.1), (k(16), 0.42, 0.19, 0.06, 0.06))):   # Handschwingen und Deckfedern
            for i in range(cnt):
                x = 3 * i / (cnt - 1); v, w = hand(x); L = np.linalg.norm(v); d = v / L
                for sd in ((1,) if row == 0 else (1, -1)): out.append(feder(W0 + d * base * L + nw * (sd * off + 0.0035 * i), d, nw * sd, L * len_, wid, w, FED if row == 0 else FED2, 0.05 * (sd if row else 1), 0.03 * sx, *((n, m) if row == 0 else (n * 2 // 3, 3)), (0.06, 0.92 if row == 0 else 0.45), 1.0 if row == 0 else 0.92))
        for row, (cnt, len_, wid, off) in enumerate(((k(17), 1.0, 0.3, 0.0), (k(15), 0.58, 0.23, 0.05), (k(14), 0.32, 0.17, 0.085))):   # Armschwingen
            for i in range(cnt):
                u = i / (cnt - 1); p = W0 + (E - W0) * u; d = f4 / np.linalg.norm(f4) * (1 - u) + dE * u; L = (4.7 * (1 - u) ** 1.5 + 2.2 * (1 - (1 - u) ** 1.5)) * len_; b = 0.85 * (1 - u) ** 1.6
                for sd in ((1,) if row == 0 else (1, -1)): out.append(feder(p + nw * (sd * off - 0.003 * i), d, nw * sd, L, wid, {f'Finger4{s}': b, 'WingFore' + s: 1 - b}, FED if row == 0 else FED2, 0.06, 0, *((n, m) if row == 0 else (n * 2 // 3, 3)), (0.06, 0.8 if row == 0 else 0.4), 1.0 if row == 0 else 0.9))
        for row, (cnt, len_, wid, off) in enumerate(((k(11), 1.0, 0.28, 0.0), (k(11), 0.55, 0.22, 0.055), (k(10), 0.3, 0.17, 0.1))):   # Schirmfedern am Oberarm
            for i in range(cnt):
                u = i / (cnt - 1); p = E + (S0 - E) * u; d = dE * (1 - u) + dS * u; L = (2.15 * (1 - u) + 1.35 * u) * len_; c = 0.75 * u ** 1.5
                for sd in ((1,) if row == 0 else (1, -1)): out.append(feder(p + nw * (sd * off - 0.003 * i), d, nw * sd, L, wid, {'WingFore' + s: 0.5 * (1 - u) ** 2, 'Wing' + s: (1 - 0.5 * (1 - u) ** 2) * (1 - c), 'Chest': (1 - 0.5 * (1 - u) ** 2) * c}, FED if row == 0 else FED2, 0.08, 0, *((n, m) if row == 0 else (n * 2 // 3, 3)), (0.06, 0.7 if row == 0 else 0.35), 1.0 if row == 0 else 0.9))
        for i in range(k(34)):   # Schulterfedern auf dem Arm
            u = i / (k(34) - 1); p = S0 + (E - S0) * (u / 0.45) if u < 0.45 else E + (W0 - E) * ((u - 0.45) / 0.55); b = {'Wing' + s: 1.0} if u < 0.42 else {'WingFore' + s: 1.0}
            for j in (-0.6, 0.0, 0.6): out.append(feder(p + nw * 0.12 + np.array([0, 0.02, 0.1 * -j]), dE * 0.7 + np.array([sx * 0.35, -0.1, -0.3 + 0.3 * j]), nw, 0.42, 0.11, b, FED2, 0.25, 0, 7 if q > 0.8 else 5, 3, (0.05, 0.4), 0.9))
    return out


def maehne(q):
    """Federkamm von Kopf bis Schwanz, Krone, Ohr- und Beinfedern."""
    out = []; n, m = (9, 5) if q > 0.8 else (6, 3); s = 0.98; idx = 0
    while s < CUM[-1] - 0.5:
        P0 = np.array([np.interp(s, CUM, CL[:, j]) for j in range(3)]); a = np.array([np.interp(s - 0.25, CUM, CL[:, j]) for j in range(3)]); b = np.array([np.interp(s + 0.25, CUM, CL[:, j]) for j in range(3)]); d = (b - a) / np.linalg.norm(b - a); up = np.cross([1, 0, 0], d); up /= np.linalg.norm(up); L = float(np.interp(s, [1, 2.2, 3.4, 5.5, 8, 12.5], [0.55, 0.85, 0.75, 0.6, 0.5, 0.34]))
        for an, lk, ln in ((0, 0.62, 1.0), (24, 0.42, 0.86), (-24, 0.42, 0.86), (46, 0.26, 0.7), (-46, 0.26, 0.7)):
            if abs(an) > 30 and s > 6.5: continue
            r = np.radians(an + 5 * np.sin(idx * 1.7)); o = up * np.cos(r) + np.array([1, 0, 0]) * np.sin(r); p = march(KP.body, P0, o, 0, 1.2, 40)
            if p is not None: out.append(skin_like(feder(p - o * 0.05, d + o * lk, o, L * ln, 0.1 + 0.07 * L, {'Chest': 1}, FED if idx % 2 else FED2, 0.3, 0, n, m, (0.1, 0.85)), p))
        s += (0.13 + 0.1 * L) / (1 if q > 0.8 else 0.7); idx += 1
    for i, (an, el, L) in enumerate(((0, 62, 1.75), (14, 55, 1.6), (-14, 55, 1.6), (30, 46, 1.45), (-30, 46, 1.45), (48, 36, 1.2), (-48, 36, 1.2))):   # Krone mit Augenfedern
        a, e = np.radians(an), np.radians(el); d = np.array([np.sin(a) * np.cos(e) * 0.9, np.sin(e), -np.cos(a) * np.cos(e)]); out.append(feder(hp(0.13 * np.sin(a), 0.3, 0.05), d, np.array([0, 0.3, 1.0]), L, 0.13, {'Head': 1}, FED2, 0.22, 0, 30 if q > 0.8 else 14, 9 if q > 0.8 else 5, (0.15, 0.6), 1.0, 0.75, True))
    for sx in (1, -1):
        for i in range(10): y = 0.2 - 0.045 * i; out.append(feder(hp(sx * 0.29, y, 0.1 + 0.01 * i), (sx * (0.55 + 0.03 * i), 0.55 - 0.13 * i, -0.85), (sx * 0.8, 0.35, 0.5), 0.72 - 0.02 * abs(i - 4), 0.09, {'Head': 1}, FED2 if i % 2 else FED, 0.15, 0, n, m, (0.1, 0.8)))
        s_ = 'L' if sx > 0 else 'R'
        for bn, base, cnt, L, dd in (('Fore', head('Fore' + s_), 9, 0.5, (0.0, 0.15, -1)), ('Shin', head('Foot' + s_), 10, 0.55, (0, 0.35, -1)), ('Thigh', head('Thigh' + s_) + [sx * 0.3, -0.35, -0.1], 12, 0.5, (0.1 * sx, -0.75, -0.7))):
            for i in range(cnt): a = (i / (cnt - 1) - 0.5) * 1.9; o = np.array([np.sin(a), 0, -np.cos(a)]) if bn != 'Thigh' else np.array([sx * np.cos(a), 0.1, np.sin(a)]); out.append(feder(base + o * (0.1 if bn != 'Thigh' else 0.12) + [0, 0.12 * np.cos(i * 2.1), 0], np.array(dd) + o * 0.55, o + [0, 0.4, 0], L * (0.8 + 0.2 * np.cos(i * 1.7)), 0.085, {bn + s_: 1}, FED if i % 2 else FED2, 0.2, 0, n, m, (0.08, 0.8)))
    return out


def schweif(q):
    """Drei lange Schweiffedern: Schaft mit Fiederpaaren und Auge am Ende, beweglich über die Knochen Plume*."""
    out = []; n, m = (8, 4) if q > 0.8 else (5, 3)
    for a, P_ in PLUME.items():
        c = spline(P_, 60); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)

        def gew(t):
            x = np.clip(t * 4 - 0.5, 0, 2.999); j = int(x); f = float(ss(0, 1, np.array([x - j]))[0]); return {f'Plume{a}{j + 1}': 1 - f, f'Plume{a}{j + 2}': f}
        sh = tube(P_, lambda t: 0.05 * (1 - 0.75 * t), 44 if q > 0.8 else 20, 8, GOLD)
        for i, t in enumerate(sh.t):
            for b, x in gew(t).items(): sh.W[i, IDX[b]] = x
        sh.G = 0.2 + 0.4 * sh.t; out.append(sh); cnt = 34 if q > 0.8 else 18
        for i in range(cnt):
            t = i / (cnt - 1) * 0.95; j = int(t * 59); L = 0.62 * np.sin(np.pi * (0.16 + 0.72 * t)) ** 0.8; si = np.cross([0, 1, 0], T[j]); si /= np.linalg.norm(si)
            for k in (1, -1): out.append(feder(c[j], T[j] * 0.85 + si * k * 0.75, np.array([0, 1, 0]) + si * k * 0.25, L, 0.075, gew(t), FED2 if i % 2 else FED, 0.1, 0, n, m, (0.15, 0.95)))
        for k in range(-3, 4): si = np.cross([0, 1, 0], T[-1]); out.append(feder(c[-2], T[-1] + si * k * 0.24, (0, 1, 0), 0.85 - 0.05 * abs(k), 0.12, gew(1), FED2, 0.08, 0, 18 if q > 0.8 else 10, 7 if q > 0.8 else 5, (0.3, 0.9), 1.0, 0.75, True))
    return out


def kopf(q):
    out = []
    for t in D.head_parts(q):
        st = getattr(t, 'st', '-')
        if st == '-' and t.W[:, IDX['Head']].any() and t.G.max() < 0.01 and t.C[:, 0].max() < 0.95 and len(t.V) > 60 and np.ptp(t.V, 0).max() > 0.2: continue   # Halskrause entfällt, dort sitzen Federn
        if st == D.HORN: t.C = ramp(t.t, GOLD); t.G = 0.55 * t.t ** 3
        elif st == '-' and t.G.max() > 0.9: t.C = np.where((t.C[:, 1:2] > 0.3), hexc('#ffb020'), t.C); t.G = np.where(t.G > 0.1, 0.84 * t.G, 0)
        elif st == '-' and t.G.max() < 0.01: t.C = np.tile(hexc('#6a1406'), (len(t.V), 1)) if len(t.V) < 1500 and np.ptp(t.V, 0).max() < 0.2 else mixc(hexc('#a83210')[None], hexc('#f08a24')[None], np.clip(t.C[:, 0] * 1.6 - 0.2, 0, 1))
        out.append(t)
    return out


def krallen(q):
    out = []
    for t in D.claws(q): t.C = ramp(t.t, KLAUE); t.G = 0.75 * ss(0.6, 1.0, t.t); out.append(t)
    return out


def build(q=1.0):
    return dict(koerper=join(D.body_parts(q, paint)), kopf=join(kopf(q)), krallen=join(krallen(q)), schwingen=join(schwingen(q)), maehne=join(maehne(q)), schweif=join(schweif(q)))


if __name__ == '__main__':
    import time
    t = time.time(); P = build()
    for k, v in P.items(): print(f'{k:10s} {len(v.F):7d} Dreiecke {len(v.V):7d} Ecken')
    print('gesamt', sum(len(v.F) for v in P.values()), f'{time.time() - t:.1f} s')
