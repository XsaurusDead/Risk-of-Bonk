"""Azgoroth, der Lavadrache: setzt Körper, Kopf, Flügel und Anbauteile zusammen, bemalt und gewichtet sie."""
import os, hashlib, pickle, tempfile
import numpy as np
import koerper as KP
from koerper import *
from teile import *

RED = dict(back='#7a1f17', side='#ae3826', warm='#cc5c38', dark='#4a0f0b', belly='#e2b985', belly2='#c98650', groove='#6b3018')
HORN = [(0, '#3a1712'), (0.18, '#7a5236'), (0.55, '#cbb28a'), (0.85, '#efe2c2'), (1, '#fbf4df')]
SPIKE = [(0, '#6a120d'), (0.35, '#a2401f'), (0.7, '#d9b27a'), (1, '#f3e6c4')]
CLAW = [(0, '#4a3226'), (0.35, '#2a1f1c'), (1, '#0f0b0a')]
TOOTH = [(0, '#b89a6a'), (0.3, '#eadfc2'), (1, '#fffaf0')]
mixc = lambda a, b, t: a + (b - a) * np.asarray(t)[:, None]


def raw():
    """Rohnetze, zwischengespeichert nach dem Inhalt der Quelldateien."""
    h = hashlib.sha1()
    for f in ('koerper.py', 'sdf.py'): h.update(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), 'rb').read())
    h.update(repr([(n, x.tolist(), p) for n, x, p in BONES[:N_LAVA]]).encode())
    p = os.path.join(tempfile.gettempdir(), f'azgoroth_{h.hexdigest()[:12]}.npz')
    if not os.path.exists(p):
        ms = KP.build_raw(); np.savez(p, **{f'{k}{i}': a for i, m in enumerate(ms) for k, a in zip('VF', m)})
    z = np.load(p); return [(z[f'V{i}'], z[f'F{i}']) for i in range(3)]


def occlusion(f, V, N):
    """Verschattung aus dem Distanzfeld: Falten, Achseln und Unterseiten werden dunkler."""
    a = np.ones(len(V))
    for d, w in ((0.05, 0.35), (0.16, 0.35), (0.4, 0.3)): a -= w * np.clip(1 - f(V + N * d) / d, 0, 1)
    return np.clip(a, 0, 1)


def paint(V, N):
    """Farbe und Glut des Körpers."""
    D, grp = region(V); s, Q, _ = centerline(V); bf = belly_factor(V, N, grp, s, Q)
    cell = np.where(grp == 3, 0.055, np.where(grp >= 4, 0.07, 0.1)); e = np.zeros(len(V)); rnd = np.zeros(len(V))
    for c in np.unique(cell):
        m = cell == c; f1, f2, i = worley(V[m], c, 7); e[m] = np.clip((f2 - f1) / (0.3 * c), 0, 1); rnd[m] = (i % 997) / 997
    r = V - Q; up = r[:, 1] / np.maximum(np.linalg.norm(r, axis=1), 1e-6)
    up = np.where(grp == 1, -r[:, 2] / np.maximum(np.linalg.norm(r, axis=1), 1e-6), np.where(grp >= 4, N[:, 1] * 0.5 - 0.1, up))
    col = mixc(hexc(RED['side'])[None], hexc(RED['back'])[None], ss(0.05, 0.85, up))
    col = mixc(col, hexc(RED['warm'])[None], 0.75 * ss(0.15, -0.6, up) if False else 0.75 * (1 - ss(-0.6, 0.15, up)))
    col *= (0.82 + 0.36 * rnd)[:, None]
    col = mixc(hexc(RED['dark'])[None], col, 0.35 + 0.65 * ss(0, 1, e))
    # Bauchplatten
    pw = np.where(grp == 1, 0.14, np.where(grp == 2, 0.13, 0.17)); u = (s / pw) % 1.0
    pl = mixc(hexc(RED['belly2'])[None], hexc(RED['belly'])[None], ss(0.1, 0.75, u))
    pl = mixc(hexc(RED['groove'])[None], pl, ss(0.0, 0.14, np.minimum(u, (1 - u) * 1.3)))
    col = mixc(col, pl, ss(0.25, 0.7, bf))
    # Beine nach unten, Schwanz nach hinten und Schnauze dunkler
    col = mixc(col, hexc(RED['dark'])[None], 0.6 * (1 - ss(0.0, 0.55, V[:, 1])) * (grp >= 4) + 0.55 * ss(9.0, 12.5, s) * (grp == 2))
    # Maul innen
    front = V[:, 2] > HB[2] + 0.2; pd = plane(V, M0, MN)
    inner = front & (grp == 3) & (((pd < 0.012) & (N @ MN < -0.5)) | ((N @ MN < -0.05) & (np.abs(V[:, 0]) < 0.15) & (pd < 0.09)))
    col[inner] = hexc('#6e1a18'); 
    col *= (0.5 + 0.5 * occlusion(KP.body, V, N))[:, None]
    # Glutadern: grobes Zellmuster auf Brust, Hals und Flanken, dazu Spalten zwischen den Brustplatten
    f1, f2, i = worley(V + 0.05 * np.sin(V[:, [1, 2, 0]] * 9), 0.62, 3)
    zone = np.where(np.isin(grp, [0, 1]), 1.0, np.where(grp == 2, 1 - ss(6.2, 8.0, s), np.where(np.isin(grp, [4, 5]), 0.7 * ss(0.7, 1.5, V[:, 1]), 0)))
    vein = (1 - ss(0.006, 0.034, f2 - f1)) * zone * (1 - ss(0.2, 0.5, bf)) * (0.55 + 0.45 * (i % 3 > 0))
    chest = ss(0.6, 0.95, bf) * np.isin(grp, [0, 1]) * (1 - ss(0.0, 0.1, np.minimum(u, 1 - u))) * np.exp(-((s - 3.5) / 1.1) ** 2)
    G = np.maximum(0.55 * vein, 0.62 * chest)
    nos = np.minimum(*[np.linalg.norm(V - hp(sx * 0.11, 0.07, 1.31), axis=1) for sx in (1, -1)]); G = np.maximum(G, 0.6 * (1 - ss(0.018, 0.045, nos)))
    G = np.maximum(G, np.where(inner, 0.42 * (1 - ss(0.25, 0.75, V[:, 2] - HB[2])), 0))
    return col, G


def body_parts(q, paint=None):
    paint = paint or globals()['paint']
    (Vb, Fb), (Vh, Fh), (Vj, Fj) = raw(); out = []
    for (V, F), n in (((Vb, Fb), 46000), ((Vh, Fh), 15000)):
        V, _, _ = displace(V, F); V, F = simplify(V, F, int(n * q)); N = vnormals(V, F)
        col, G = paint(V, N); D, _ = region(V); out.append(Teil(V, F, N, col, G, skin_weights(V, D)))
    V, F = simplify(Vj, Fj, int(5000 * q)); N = vnormals(V, F); pd = plane(V, M0, MN)
    f1, f2, i = worley(V, 0.055, 7); e = np.clip((f2 - f1) / 0.0165, 0, 1)
    if q > 0.6: V = V + N * ((np.where(pd < -0.03, 1, 0) * (0.5 * (1 - np.clip(f1 / 0.034, 0, 1) ** 2) - (1 - ss(0, 1, e)))) * 0.005)[:, None]; N = vnormals(V, F)
    col = mixc(hexc('#a82c1c')[None] * (0.85 + 0.3 * ((i % 997) / 997))[:, None], hexc(RED['belly2'])[None], ss(0.35, 0.95, -N[:, 1])) * (0.45 + 0.55 * ss(0, 1, e))[:, None]
    inner = (N @ MN > 0.35) & (pd > -0.09) & ((pd > -0.02) | (np.abs(V[:, 0]) < 0.17)); col[inner] = hexc('#6e1a18')
    G = np.where(inner, 0.42 * (1 - ss(0.25, 0.75, V[:, 2] - HB[2])), 0)
    out.append(Teil(V, F, N, col, G).bind('Jaw'))
    return out


def march(f, o, d, lo=0.0, hi=1.5, n=60):
    """Austrittspunkt eines Strahls aus dem Körper (f < 0 innen)."""
    t = np.linspace(lo, hi, n); v = f(o + t[:, None] * d); k = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    if not len(k): return None
    k = k[-1]; a = t[k] + (t[k + 1] - t[k]) * (-v[k]) / (v[k + 1] - v[k]); return o + a * d


def skin_like(t, at):
    """Teil starr an die Gewichte der Körperstelle 'at' hängen."""
    w, i = None, None; idx, ww = top4(skin_weights(np.asarray(at, float)[None])); t.W[:] = 0
    for j, x in zip(idx[0], ww[0]): t.W[:, j] += x
    return t


def spines(q):
    out = []; s = 1.05
    while s < CUM[-1] - 0.12:
        i = min(np.searchsorted(CUM, s, side='right') - 1, len(_segs()) - 1); d = _segs()[i] / np.linalg.norm(_segs()[i])
        # weich gemittelte Richtung
        P0 = np.array([np.interp(s, CUM, CL[:, k]) for k in range(3)]); a = np.array([np.interp(s - 0.25, CUM, CL[:, k]) for k in range(3)]); b = np.array([np.interp(s + 0.25, CUM, CL[:, k]) for k in range(3)])
        d = (b - a) / np.linalg.norm(b - a); up = np.cross([1, 0, 0], d); up /= np.linalg.norm(up)
        base = march(KP.body, P0, up, 0, 1.2)
        L = float(np.interp(s, [1.0, 1.6, 2.8, 4.2, 6.0, 8.5, 12.5], [0.2, 0.36, 0.44, 0.38, 0.34, 0.24, 0.08]))
        if base is not None:
            m = spike(base - up * 0.06, up * 0.9 + d * 0.55, L, L * 0.34, d * L * 0.55, rings=max(4, int(9 * q)), seg=max(5, int(10 * q)), stops=SPIKE, flat=0.36, flat_dir=(1, 0, 0), power=0.85)
            out.append(skin_like(m, base - up * 0.03))
        s += 0.12 + L * 0.42
    # Schwanzspitze: Klingenkranz
    T = TAIL_TIP; d = (TAIL_TIP - TAIL[-1]) / np.linalg.norm(TAIL_TIP - TAIL[-1]); side = np.cross([0, 1, 0], d); side /= np.linalg.norm(side)
    out.append(spike(T - d * 0.1, d, 0.6, 0.07, (0, 0.08, 0), rings=max(5, int(12 * q)), seg=max(6, int(12 * q)), stops=SPIKE, flat=0.5, flat_dir=(0, 1, 0)).bind('Tail8'))
    for back, L in ((0.02, 0.42), (0.2, 0.34), (0.38, 0.26)):
        for k in (1, -1): out.append(spike(T - d * back, d * 0.55 + side * k, L, 0.055, d * L * 0.4, rings=max(4, int(9 * q)), seg=max(5, int(10 * q)), stops=SPIKE, flat=0.5, flat_dir=(0, 1, 0)).bind('Tail8'))
    return out


def _segs(): return np.diff(CL, axis=0)


def head_parts(q):
    out = []; R = lambda n: max(4, int(n * q)); H = lambda x, y, z: hp(x, y, z)
    for sx in (1, -1):
        # Haupthörner mit Ringen
        rr = lambda t: 0.115 * (1 - t) ** 0.8 * (1 + 0.07 * np.sin(t * 60) * (t < 0.7)) + 0.006
        out.append(tube([H(sx * 0.2, 0.24, 0.12), H(sx * 0.3, 0.46, -0.12), H(sx * 0.43, 0.62, -0.5), H(sx * 0.5, 0.86, -0.86), H(sx * 0.46, 1.16, -1.06)], rr, R(40), R(16), HORN).bind('Head'))
        out.append(tube([H(sx * 0.27, 0.1, 0.1), H(sx * 0.44, 0.17, -0.12), H(sx * 0.58, 0.2, -0.42), H(sx * 0.62, 0.34, -0.7)], lambda t: 0.08 * (1 - t) ** 0.8 * (1 + 0.06 * np.sin(t * 45) * (t < 0.7)) + 0.005, R(26), R(14), HORN).bind('Head'))
        # Brauendornen und Wangendornen
        for x, y, z, L in ((0.25, 0.36, 0.2, 0.2), (0.22, 0.31, 0.42, 0.14), (0.19, 0.25, 0.62, 0.1)):
            out.append(spike(H(sx * x, y - 0.03, z), (sx * 0.45, 0.85, -0.45), L, 0.045, (0, 0, -L * 0.4), R(8), R(9), HORN).bind('Head'))
        for y, z, L in ((-0.02, 0.62, 0.12), (-0.05, 0.46, 0.17)):
            out.append(spike(H(sx * 0.31, y, z), (sx * 0.8, -0.12, -0.6), L, 0.038, (0, 0, -L * 0.4), R(8), R(9), HORN).bind('Head'))
        # Halskrause: Strahlen mit Haut dazwischen
        rays = []
        for k, (y, z, dy, L) in enumerate(((0.16, 0.06, 0.5, 0.62), (0.03, 0.08, 0.12, 0.72), (-0.1, 0.12, -0.28, 0.66), (-0.2, 0.2, -0.66, 0.5))):
            b = H(sx * 0.27, y, z); d = np.array([sx * 0.78, dy, -0.72]); d /= np.linalg.norm(d); bend = np.array([sx * -0.1, 0.05, -0.16])
            rays.append(np.array([b + d * L * t + bend * t * t for t in np.linspace(0, 1, 9)]))
            out.append(spike(b, d, L * 1.12, 0.036, bend * 1.25, R(12), R(9), HORN).bind('Head'))
        nu, nv = R(12), R(9)
        for a, b in zip(rays[:-1], rays[1:]):
            g = np.zeros((nu, nv, 3)); vv = np.linspace(0, 1, nv)
            for j, v in enumerate(vv):
                smax_ = 0.94 - 0.3 * np.sin(np.pi * v)
                for i, u in enumerate(np.linspace(0, smax_, nu)):
                    A = np.array([np.interp(u, np.linspace(0, 1, 9), a[:, k]) for k in range(3)]); B = np.array([np.interp(u, np.linspace(0, 1, 9), b[:, k]) for k in range(3)])
                    g[i, j] = A * (1 - v) + B * v
            tt = np.repeat(np.linspace(0, 1, nu), nv); w = np.zeros((nu * nv, NB)); w[:, IDX['Head']] = 1
            c1 = ramp(tt, [(0, '#5a100c'), (0.6, '#a5301a'), (1, '#c9632e')]); c2 = ramp(tt, [(0, '#8a2a18'), (0.6, '#cf7a42'), (1, '#e0a060')])
            out.append(sheet(g, 0.006, c1, c2, w))
        # Augen: glühende Iris mit Schlitz
        e = EYE * [sx, 1, 1]; ph, th = np.meshgrid(np.linspace(0, 2 * np.pi, R(56), endpoint=False), np.linspace(0, np.pi, R(36)), indexing='ij')
        ax = np.array([sx * 0.93, 0.1, 0.35]); ax /= np.linalg.norm(ax); a2 = np.cross([0, 1, 0], ax); a2 /= np.linalg.norm(a2); a3 = np.cross(ax, a2)
        dirs = np.cos(th)[..., None] * ax + np.sin(th)[..., None] * (np.cos(ph)[..., None] * a2 + np.sin(ph)[..., None] * a3); n1, n2 = ph.shape
        V = (e + dirs * EYE_R).reshape(-1, 3); F = []
        for i in range(n1):
            for j in range(n2 - 1): a, b = i * n2 + j, ((i + 1) % n1) * n2 + j; F += [(a, a + 1, b), (b, a + 1, b + 1)]
        F = np.array(F); vol = np.einsum('ij,ij->i', V[F[:, 0]] - e, np.cross(V[F[:, 1]] - e, V[F[:, 2]] - e)).sum(); F = F if vol > 0 else F[:, ::-1]
        dd = dirs.reshape(-1, 3); x2, x3 = dd @ a2, dd @ a3; rad = np.sqrt(x2 ** 2 + x3 ** 2); slit = (np.abs(x2) < 0.17 * np.sqrt(np.clip(1 - (x3 / 0.72) ** 2, 0, 1))) & (dd @ ax > 0)
        G = np.where(slit, 0.0, np.where(dd @ ax > 0, 0.98 - 0.35 * rad, 0.4)); C_ = np.where(slit[:, None], hexc('#0a0403'), hexc('#ffb030'))
        out.append(Teil(V, F, dd, C_, G).bind('Head'))
        ln = np.array([sx * 0.3, 0.88, 0.42]); ln /= np.linalg.norm(ln); fm = (dd[F] @ ln).mean(1) > 0.42; u_, inv = np.unique(F[fm], return_inverse=True)   # Oberlid, nach vorn geneigt
        out.append(Teil(e + dd[u_] * EYE_R * 1.13, inv.reshape(-1, 3), dd[u_], hexc('#7a2016') * (0.75 + 0.35 * np.clip(dd[u_] @ ln, 0, 1))[:, None]).bind('Head'))
        # Zähne: oben am Mundrand des Oberkopfs, unten am Kiefer
        for f, sg, bn, zs, off in ((KP.body, -1, 'Head', np.linspace(0.42, 1.36, 13), 0.012), (KP.jaw, 1, 'Jaw', np.linspace(0.45, 1.24, 11), -0.02)):
            for k, z in enumerate(zs):
                o = M0 + MD * ((HB[2] + z - M0[2]) / MD[2]) + MN * off; r_ = march(f, o + [sx * 0.05, 0, 0] if False else o * [0, 1, 1], np.array([sx, 0, 0]), 0, 0.5, 90)
                if r_ is None: continue
                L = (0.17 if (bn == 'Head' and k in (10, 6)) or (bn == 'Jaw' and k == 9) else 0.075 + 0.035 * ((k * 7) % 3) / 2)
                out.append(spike(r_ - [sx * 0.032, 0, 0] - MN * sg * 0.015, MN * sg + [sx * 0.12, 0, 0.05], L, 0.014 + L * 0.1, (sx * -0.01, 0, -L * 0.2), R(7), R(8), TOOTH).bind(bn))
        # Bartdornen am Unterkiefer
        for z, L in ((0.45, 0.2), (0.68, 0.17), (0.9, 0.14), (1.1, 0.11)):
            out.append(spike(H(sx * (0.2 - 0.09 * (z - 0.45)), -0.29, z), (sx * 0.35, -0.75, -0.55), L, 0.034, (0, 0, -L * 0.35), R(8), R(9), HORN).bind('Jaw'))
    out.append(spike(H(0, 0.1, 1.2), (0, 0.9, 0.12), 0.2, 0.055, (0, 0, -0.07), R(10), R(10), HORN).bind('Head'))   # Nasenhorn
    out.append(spike(H(0, 0.17, 0.98), (0, 0.9, -0.1), 0.12, 0.042, (0, 0, -0.05), R(8), R(9), HORN).bind('Head'))
    # Zunge (gespalten) und Glut im Rachen
    ton = [(0, '#5a1412'), (0.6, '#a8332a'), (1, '#c4504a')]
    t = tube([H(0, -0.2, 0.3), H(0, -0.165, 0.6), H(0, -0.18, 0.9), H(0, -0.17, 1.06)], lambda t: 0.075 * (1 - 0.6 * t), R(16), R(12), ton, flat=1.0, flat_dir=(0, 1, 0)); t.V[:, 1] = -0.0 + t.V[:, 1]; out.append(t.bind('Jaw'))
    for sx in (1, -1): out.append(tube([H(sx * 0.012, -0.17, 1.02), H(sx * 0.035, -0.165, 1.12), H(sx * 0.065, -0.15, 1.2)], lambda t: 0.028 * (1 - t) + 0.004, R(8), R(8), [(0, '#c4504a'), (1, '#d8706a')]).bind('Jaw'))
    c = head('Throat'); g = np.array([[np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)] for a in np.linspace(0, np.pi, R(12)) for b in np.linspace(0, 2 * np.pi, R(18), endpoint=False)])
    n1, n2 = R(12), R(18); F = [f for i in range(n1 - 1) for j in range(n2) for f in ((i * n2 + j, i * n2 + (j + 1) % n2, (i + 1) * n2 + j), ((i + 1) * n2 + j, i * n2 + (j + 1) % n2, (i + 1) * n2 + (j + 1) % n2))]
    V = c + g * [0.12, 0.075, 0.12]; F = np.array(F); F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-9]
    if np.einsum('ij,ij->i', V[F[:, 0]] - c, np.cross(V[F[:, 1]] - c, V[F[:, 2]] - c)).sum() < 0: F = F[:, ::-1]
    out.append(Teil(V, F, g, hexc('#ff8a2a'), 0.55 + 0.35 * np.clip(g[:, 2], 0, 1)).bind('Throat'))
    return out


def claws(q):
    out = []; R = lambda n: max(4, int(n * q))
    for b, ts in TOES.items():
        for k, (a, tip) in enumerate(ts):
            d = tip - a; d /= np.linalg.norm(d); back = k == 3; L = 0.15 if back else 0.25
            bn = b if not (back and b.startswith('Fingers')) else 'Hand' + b[-1]
            m = spike(tip - d * 0.035 + [0, 0.02, 0], d + [0, 0.35, 0], L, 0.05 if not back else 0.036, (0, -0.55 * L, 0), R(11), R(11), CLAW, flat=0.72, flat_dir=(1, 0, 0), power=0.75)
            m.V[:, 1] = np.maximum(m.V[:, 1], 0.004); m.N = vnormals(m.V, m.F); out.append(m.bind(bn))
    return out


# ---------------------------------------------------------------- Flügel
def finger_curve(sx, k, n=24):
    w = np.array([2.7, 4.55, 0.55]); t = np.array(FINGER_TIPS[k]); d = t - w; up = np.array([0.12, 0.5, 0.35]) * np.linalg.norm(d) * 0.16
    P = np.array([w + d * u + up * 4 * u * (1 - u) * (1 - 0.35 * u) for u in np.linspace(0, 1, n)]); return P * [sx, 1, 1]


def wings(q):
    out = []; R = lambda n: max(4, int(n * q))
    BONEC = [(0, '#8a1c15'), (0.5, '#a82a1c'), (1, '#5a120e')]
    for sx, s in ((1, 'L'), (-1, 'R')):
        S0, E, W0 = head('Wing' + s), head('WingFore' + s), head('WingHand' + s); inn = np.array([-sx * 0.22, -0.25, -0.02])
        # Arm mit Muskeln: eine durchgehende Röhre, am Ellbogen weich gewichtet
        L1 = np.linalg.norm(E - S0) + 0.33; L2 = np.linalg.norm(W0 - E); te = L1 / (L1 + L2)
        rr = lambda t: np.interp(t, [0, 0.2, te * 0.75, te, te + 0.12, 0.8, 0.95, 1], [0.27, 0.235, 0.17, 0.15, 0.165, 0.115, 0.13, 0.1])
        arm = tube([S0 + inn, S0, (S0 + E) / 2 + [0, 0.05, 0.03], E, (E + W0) / 2 + [0, 0.02, 0.05], W0], rr, R(44), R(20), None); N = arm.N
        f1, f2, i = worley(arm.V, 0.085, 5); e = np.clip((f2 - f1) / 0.026, 0, 1); arm.V = arm.V + N * (0.55 * (1 - np.clip(f1 / 0.053, 0, 1) ** 2) - (1 - e))[:, None] * 0.008
        arm.N = vnormals(arm.V, arm.F); arm.C = mixc(hexc(RED['dark'])[None], mixc(hexc(RED['side'])[None], hexc(RED['back'])[None], ss(-0.2, 0.8, N[:, 1])) * (0.85 + 0.3 * (i % 997) / 997)[:, None], 0.3 + 0.7 * e)
        dS = (arm.V - S0) @ ((E - S0) / np.linalg.norm(E - S0)); kE = ss(-0.16, 0.16, (arm.V - E) @ ((W0 - S0) / np.linalg.norm(W0 - S0))); kC = 1 - ss(-0.18, 0.1, dS)
        arm.W[:, IDX['Wing' + s]] = (1 - kE) * (1 - kC); arm.W[:, IDX['WingFore' + s]] = kE; arm.W[:, IDX['Chest']] = kC * (1 - kE); out.append(arm)
        # Daumenkralle und Handgelenk
        out.append(spike(W0 + [0, 0.0, 0.02], (sx * -0.1, 0.75, 0.65), 0.55, 0.09, (0, -0.14, 0.26), R(14), R(12), CLAW, power=0.8).bind('WingHand' + s))
        out.append(spike(W0 + [sx * 0.05, 0.02, 0.0], (sx * 0.5, 0.8, 0.2), 0.3, 0.06, (0, -0.05, 0.12), R(10), R(10), CLAW).bind('WingHand' + s))
        for a_, L in ((0.35, 0.2), (0.65, 0.17)):
            p = E + (W0 - E) * a_; out.append(spike(p + [0, 0.05, 0.03], (sx * -0.2, 0.8, 0.4), L, 0.05, (0, 0, -0.05), R(8), R(9), SPIKE).bind('WingFore' + s))
        out.append(spike(E + [0, 0.05, -0.05], (sx * -0.1, 0.55, -0.8), 0.32, 0.075, (0, 0.05, -0.08), R(10), R(10), SPIKE).bind('WingFore' + s))
        fc = [finger_curve(sx, k) for k in range(4)]
        for k, c in enumerate(fc):
            ext = c[-1] + (c[-1] - c[-3]) / np.linalg.norm(c[-1] - c[-3]) * 0.16
            kn = lambda t: (0.085 - 0.066 * t ** 0.8) * (1 + 0.35 * np.exp(-((t - 0.36) / 0.035) ** 2) + 0.3 * np.exp(-((t - 0.68) / 0.03) ** 2))
            out.append(tube(list(c[::3]) + [ext], kn, R(40), R(11), [(0, '#a02a1c'), (0.8, '#74190f'), (0.93, '#2a1f1c'), (1, '#0f0b0a')]).bind(f'Finger{k + 1}{s}'))
        BL = [np.array(p) * [sx, 1, 1] for p in WING_BODY]; at = lambda c, u: np.array([np.interp(u, np.linspace(0, 1, len(c)), c[:, k]) for k in range(3)]).T
        lines = {f'Finger{k + 1}{s}': fc[k] for k in range(4)}; lines['Wing' + s] = [S0, E]; lines['WingFore' + s] = [E, W0]
        body_l = {'Chest': [BL[0], (BL[0] + BL[1]) / 2], 'Spine': [(BL[0] + BL[1]) / 2, (BL[1] + BL[2]) / 2], 'Hips': [(BL[1] + BL[2]) / 2, BL[2]]}

        def weights(P, names):
            w = np.zeros((len(P), NB))
            for nme in names:
                d = poly_dist(P, (lines | body_l)[nme]); w[:, IDX[nme]] = 1 / (d + 0.012) ** 2.2
            return w / w.sum(1, keepdims=True)

        def inner_weights(P):
            """Innere Haut: Finger 4, Arm und Rumpf teilen sich die Ecke; Arm und Rumpf wechseln ihren Knochen in schmalen,
            getrennten Bändern, damit nie mehr als vier Knochen ziehen (sonst reißt die Fläche beim Kürzen auf vier Gewichte)."""
            w = np.zeros((len(P), NB)); d = lambda L: 1 / (poly_dist(P, L) + 0.012) ** 2.2
            f4, arm_, bod = d(fc[3]), d([S0, E, W0]), d(BL); n = f4 + arm_ + bod; ax = (W0 - S0) / np.linalg.norm(W0 - S0); k = ss(-0.12, 0.3, (P - E) @ ax); m = ss(-1.05, -0.45, P[:, 2])
            w[:, IDX['Finger4' + s]] = f4 / n; w[:, IDX['WingFore' + s]] = k * arm_ / n; w[:, IDX['Wing' + s]] = (1 - k) * arm_ / n; w[:, IDX['Chest']] = m * bod / n; w[:, IDX['Hips']] = (1 - m) * bod / n
            return w

        def skin(g, names, edge, flip):
            """edge: 0 am Knochen .. 1 am freien Rand (für den Farbverlauf)."""
            if flip: g = g[:, ::-1]; edge = edge[:, ::-1]
            P = g.reshape(-1, 3); ed = edge.reshape(-1); w = inner_weights(P) if 'Hips' in names else weights(P, names); near = np.min([poly_dist(P, (lines | body_l)[k]) for k in names if k in lines], 0)
            f1, f2, _ = worley(P + 0.1 * np.sin(P[:, [2, 0, 1]] * 5), 0.34, 11); v = 1 - ss(0.0, 0.05, f2 - f1); f1, f2, _ = worley(P, 1.1, 4); big = f1
            top = ramp(ed, [(0, '#8c1d15'), (0.55, '#b23325'), (0.9, '#96271b'), (1, '#4e120d')]); bot = ramp(ed, [(0, '#c25a38'), (0.22, '#f0b27c'), (0.75, '#ffd09a'), (1, '#b45a36')])
            k1 = 1 - 0.08 * v; k2 = 1 - 0.05 * v; sh = 0.7 + 0.3 * ss(0.0, 0.22, near); var = 0.9 + 0.16 * np.clip(big, 0, 1)
            return sheet(g, 0.007, top * (k1 * sh * var)[:, None], bot * (k2 * sh * var)[:, None], w, 0.17 * ss(0.03, 0.4, near))
        nu, nv = R(34), R(18); cen = np.array([sx * 2.0, 3.0, -0.6])
        for a in range(3):   # Haut zwischen den Fingern, Rand eingebuchtet
            g = np.zeros((nu, nv, 3)); ed = np.zeros((nu, nv)); vv = np.linspace(0, 1, nv)
            n_ = np.cross(fc[a][-1] - W0, fc[a + 1][-1] - W0); n_ /= np.linalg.norm(n_); n_ *= np.sign(n_ @ [sx * 0.4, 0.8, 0.3])
            for j, v in enumerate(vv):
                um = np.linspace(0, 0.985 - 0.2 * np.sin(np.pi * v) ** 0.85, nu)
                g[:, j] = at(fc[a], um) * (1 - v) + at(fc[a + 1], um) * v + n_ * (0.13 * np.sin(np.pi * v) * np.sin(np.pi * np.linspace(0.02, 0.8, nu)))[:, None]; ed[:, j] = np.linspace(0, 1, nu)
            out.append(skin(g, [f'Finger{a + 1}{s}', f'Finger{a + 2}{s}'], ed, sx > 0))
        # innere Haut: zwischen Arm, viertem Finger und Rumpf (Coons-Fläche)
        nu, nv = R(40), R(30); u = np.linspace(0, 1, nu); v = np.linspace(0, 1, nv)
        armc = np.array([W0, E, S0]); lu = np.array([0, L2, L2 + L1 - 0.33]); lu /= lu[-1]; A = np.array([np.interp(u, lu, armc[:, k]) for k in range(3)]).T
        C4 = at(fc[3], v * 0.985); lb = np.linspace(0, 1, 3); Dv = np.array([np.interp(v, lb, np.array(BL)[:, k]) for k in range(3)]).T
        B0, B1 = C4[-1], Dv[-1]; mid = (C4[0] * 0.2 + A[len(A) // 2] * 0.8); B = B0 + u[:, None] * (B1 - B0) + ((mid - (B0 + B1) / 2) * 0.27)[None] * np.sin(np.pi * u)[:, None]
        g = np.zeros((nu, nv, 3)); ed = np.zeros((nu, nv))
        for i in range(nu):
            for j in range(nv):
                g[i, j] = (1 - v[j]) * A[i] + v[j] * B[i] + (1 - u[i]) * C4[j] + u[i] * Dv[j] - ((1 - u[i]) * (1 - v[j]) * A[0] + u[i] * (1 - v[j]) * A[-1] + (1 - u[i]) * v[j] * B0 + u[i] * v[j] * B1)
                ed[i, j] = v[j] * np.sin(np.pi * u[i]) ** 0.4
        g += (np.array([sx * 0.1, 0.55, -0.35]) * 0.2)[None, None] * (np.sin(np.pi * u)[:, None] * np.sin(np.pi * v * 0.9)[None])[..., None]
        out.append(skin(g, [f'Finger4{s}', 'Wing' + s, 'WingFore' + s, 'Chest', 'Spine', 'Hips'], ed, sx < 0))
        # Vorderhaut zwischen Schulter und Handgelenk
        nu, nv = R(26), R(7); g = np.zeros((nu, nv, 3)); ed = np.zeros((nu, nv)); F0 = S0 + [0, 0.05, 0.32]
        for i, uu in enumerate(np.linspace(0, 1, nu)):
            a = np.array([np.interp(uu, lu, armc[:, k]) for k in range(3)]); b = W0 + (F0 - W0) * uu + np.array([0, -0.18, 0.0]) * np.sin(np.pi * uu) + [0, 0, 0.12 * np.sin(np.pi * uu)]
            for j, vv_ in enumerate(np.linspace(0, 1, nv)): g[i, j] = a + (b - a) * vv_; ed[i, j] = vv_
        out.append(skin(g, ['Wing' + s, 'WingFore' + s], ed, sx > 0))
    return out


def build(q=1.0):
    """q = Detailstufe (1 = volle Auflösung)."""
    return dict(koerper=join(body_parts(q)), stacheln=join(spines(q)), kopf=join(head_parts(q)), krallen=join(claws(q)), fluegel=join(wings(q)))


def five(t):
    """Anteil der Ecken, bei denen das Kürzen auf vier Gewichte mehr als 2 % wegwirft."""
    W = np.sort(t.W / t.W.sum(1, keepdims=True), 1); return float((W[:, :-4].sum(1) > 0.02).mean())


if __name__ == '__main__':
    import time
    t = time.time(); P = build()
    for k, v in P.items(): print(f'{k:10s} {len(v.F):7d} Dreiecke {len(v.V):7d} Ecken')
    print('gesamt', sum(len(v.F) for v in P.values()), f'{time.time() - t:.1f} s')
