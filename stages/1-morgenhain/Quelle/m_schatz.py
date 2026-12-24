"""Statuen von Fuchs und Hirsch, Runenstein mit Kristall, Schatztruhe, Tränke, Schriftrolle, Schlüssel und Münze."""
from teile import *
from natur import *
from gestein import *
from dach import *
from m_dorf import holz, nieten, ringband, EI, EI2, MM, _dreh
from m_steine import tuffs
from m_haeuser import MITTEL, HELL, DUNKEL
from asset import Motion
import sdf as D
A = lambda *v: np.array(v, float)


def kette_sdf(P, L, k=0.05, sx=1.0, side=(1, 0, 0)):
    """Glatt verbundene Kegelstümpfe entlang [(x, y, z, r), …]."""
    d = None
    for a, b in zip(L[:-1], L[1:]): q = D.cone(P, A(*a[:3]), A(*b[:3]), a[3], b[3], sx, 1.0, side) if sx != 1 else D.cone(P, A(*a[:3]), A(*b[:3]), a[3], b[3]); d = q if d is None else D.smin(d, q, k)
    return d


def fell(P, d, dir_, f=26, amp=0.010, seed=3):
    """Gemeißelte Strähnen: Rillen quer zur Strichrichtung, mit Rauschen verbogen."""
    w = rauschen(P, 3.0, seed, 2); q = P @ norm(A(*dir_)); return d - amp * (0.5 + 0.5 * np.sin(q * f + 5 * w)) * np.clip(0.5 + rauschen(P, 2.0, seed + 1, 2), 0, 1)


def steinfigur(f, lo, hi, vox, tris, c='#cfc6b8', moos=0.4, seed=1):
    m = sdfteil(f, A(*lo), A(*hi), je(voll=vox, pc=vox * 2.0, q=vox * 3.0), 'stein', c, int(tris * je(voll=1, pc=0.19, q=1, pcf=0.02, qf=1)), skal=0.8, leicht=je(voll=1, pc=1, q=0.05, qf=0.02)); n = rauschen(m.P, 2.4, seed, 3); k = np.clip(m.N[:, 1] * 1.3 - 0.45 + 0.55 * n, 0, 1)[:, None] * moos; m.C = m.C * (1 - k) + lin('#8fb04a') * k; r = np.clip(-m.N[:, 1] * 0.5 + 0.25 * n, 0, 1)[:, None] * 0.35; m.C = m.C * (1 - r) + lin('#7a7486') * r * 1.2; return m


def sockel(a, r=0.52, h=1.68, c='#c8beb0', seed=5):
    q = np.sqrt(2); n = 4 / max(S.q, 1e-6); P = [(0, 0), (r, 0), (r, 0.20), (r * 0.97, 0.225), (r * 0.90, 0.24), (r * 0.88, 0.25), (r * 0.88, 0.76), (r * 0.92, 0.775), (r, 0.79), (r, 0.94), (r * 1.03, 0.955), (r * 1.03, 0.985), (r * 0.98, 1.0), (r * 0.99, 1.10)] + [(r * (0.985 - 0.10 * np.sin(np.pi * t)), 1.10 + 0.36 * t) for t in np.linspace(0, 1, je(voll=11, pc=6, q=3))[1:]] + [(r * 1.0, 1.50), (r * 1.0, h - 0.06), (r * 1.10, h - 0.045), (r * 1.10, h - 0.005), (r * 1.08, h), (0, h)]
    for k in range(4):   # vier Seiten als fein geteilte Flächen, damit Kerben und Moos hineinpassen
        def fn(u, v, P=P): i = np.interp(v, np.linspace(0, 1, len(P)), np.arange(len(P))); R = np.interp(i, np.arange(len(P)), [p[0] for p in P]); Y = np.interp(i, np.arange(len(P)), [p[1] for p in P]); return np.stack([(u - 0.5) * 2 * R, Y, R], -1)
        nu, nv = je(voll=22, pc=8, q=2), len(P) - 1; PP = fn(*np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij')).reshape(-1, 3); i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); a0 = (i * (nv + 1) + j).ravel(); F = np.concatenate([np.stack([a0, a0 + nv + 1, a0 + nv + 2], 1), np.stack([a0, a0 + nv + 2, a0 + 1], 1)]); s = np.r_[0, np.cumsum(np.hypot(np.diff([p[0] for p in P]), np.diff([p[1] for p in P])))]; m = M(PP, np.tile([0, 0, 1.0], (len(PP), 1)), uv('stein', PP[:, 0] + k, np.tile(s, nu + 1), 0.1 * k, 0.55), None, None, F)
        m = kanten(m) if S.art != 'voll' else m
        if S.art == 'voll':
            t = m.kopie(); w = rauschen(PP + 7 * k, 6, seed, 3); e = np.clip(np.abs(PP[:, 0]) / np.maximum(PP[:, 2], 1e-6) - 0.9, 0, 1) * 10; ab = np.clip(w - 0.10, 0, 1) * e * 0.05; m.P = PP - np.c_[np.sign(PP[:, 0]) * ab, 0 * ab, ab + 0.004 * np.abs(w)]; m.N = normalen(m.P, F); g_ = np.where(np.abs(m.N @ [0, 0, 1.0]) < 0.5, 1.12, 1.0); m.C = m.C * g_[:, None]
        n_ = rauschen(m.P + 3 * k, 2.6, seed + 2, 3); q_ = np.clip((0.35 - m.P[:, 1]) * 1.6 + 0.8 * n_, 0, 1)[:, None] * 0.75 + np.clip(m.N[:, 1] * 1.2 - 0.5 + 0.7 * n_, 0, 1)[:, None] * 0.6; q_ = np.clip(q_, 0, 1); m.C = m.C * lin(c) * (1 - q_) + lin('#8fb04a') * m.C * q_; a += m.r(0, 90 * k, 0)
        if nah():   # Blattkranz im Feld
            a += sum((leiste(l, 0.022, 0.020, '#ddd4c6', 'stein', 0).r(0, 0, w_).t(x, y, r * 0.885) for l, w_, x, y in ((r * 1.4, 0, 0, 0.30), (r * 1.4, 0, 0, 0.71), (0.41, 90, -r * 0.69, 0.505), (0.41, 90, r * 0.69, 0.505))), M()).r(0, 90 * k, 0)
            if S.art == 'voll': a += sum((platte(np.array([[0, 0], [0.045, 0.02], [0.10, 0.0], [0.045, -0.02]]), 0.016, 0.005, 'stein', '#e4dccf').r(0, 0, wi).t(np.cos(np.radians(w_)) * 0.10, 0.505 + np.sin(np.radians(w_)) * 0.10, r * 0.885) for w_ in range(0, 360, 30) for wi in (w_ + 60,)), M()).r(0, 90 * k, 0)


@modell('StatueFox', 'Fuchsstatue', 'Ruinen', ersetzt='StatueFox', stufen=2, ao=0.45, note='Aus Stein gemeißelt, bemoost, mit Efeu')
def fuchs(a):
    sockel(a)
    def f(P):
        p = P - A(0, 1.68, 0); s = p.copy(); s[:, 0] = np.abs(s[:, 0])
        d = kette_sdf(p, [(0, 0.42, -0.36, 0.33), (0, 0.80, -0.08, 0.29), (0, 1.14, 0.16, 0.235), (0, 1.44, 0.24, 0.175), (0, 1.68, 0.28, 0.155)], 0.10)   # Rumpf, Hals
        d = D.smin(d, D.ellipsoid(p, (0, 1.02, 0.30), (0.20, 0.30, 0.15)), 0.10)   # Brustfell
        d = D.smin(d, D.ellipsoid(s, (0.24, 0.32, -0.20), (0.15, 0.31, 0.33), D.rot(14, 0, 0)), 0.07); d = D.smin(d, kette_sdf(s, [(0.27, 0.13, -0.05, 0.085), (0.27, 0.07, 0.22, 0.070), (0.27, 0.06, 0.34, 0.072)], 0.04), 0.05)   # Schenkel, Hinterpfote
        d = D.smin(d, kette_sdf(s, [(0.14, 0.92, 0.26, 0.115), (0.145, 0.55, 0.36, 0.080), (0.145, 0.20, 0.39, 0.063), (0.145, 0.08, 0.41, 0.075)], 0.04), 0.06); d = D.smin(d, D.ellipsoid(s, (0.145, 0.055, 0.47), (0.072, 0.060, 0.115)), 0.03)   # Vorderlauf
        for k in (-0.030, 0.0, 0.030): d = D.smax(d, -D.cone(s, A(0.145 + k, 0.075, 0.60), A(0.145 + k, 0.02, 0.55), 0.006, 0.006), 0.012)
        h = D.ellipsoid(p, (0, 1.80, 0.30), (0.185, 0.165, 0.20)); h = D.smin(h, kette_sdf(p, [(0, 1.77, 0.42, 0.105), (0, 1.80, 0.60, 0.066), (0, 1.815, 0.72, 0.044)], 0.05), 0.06); h = D.smin(h, D.ellipsoid(s, (0.135, 1.72, 0.30), (0.085, 0.10, 0.12)), 0.05)   # Kopf, Schnauze, Backen
        h = D.smin(h, D.sphere(p, (0, 1.84, 0.755), 0.032), 0.012); h = D.smax(h, -D.cone(s, A(0.0, 1.772, 0.75), A(0.075, 1.755, 0.52), 0.008, 0.008), 0.014); h = D.smax(h, -D.ellipsoid(s, (0.098, 1.865, 0.475), (0.040, 0.026, 0.032)), 0.012); h = np.minimum(h, D.ellipsoid(s, (0.090, 1.862, 0.462), (0.030, 0.024, 0.026)))
        o = D.cone(s, A(0.115, 1.88, 0.22), A(0.185, 2.055, 0.20), 0.085, 0.012, 1.0, 0.45, (1, 0, 0.35)); o = D.smax(o, -D.cone(s, A(0.120, 1.88, 0.275), A(0.180, 2.03, 0.228), 0.058, 0.006, 1.0, 0.5, (1, 0, 0.35)), 0.010); h = D.smin(h, o, 0.025); d = D.smin(d, h, 0.06)
        t = kette_sdf(p, [(0.02, 0.24, -0.58, 0.10), (0.30, 0.20, -0.60, 0.16), (0.52, 0.18, -0.36, 0.185), (0.56, 0.17, -0.04, 0.165), (0.50, 0.13, 0.22, 0.10), (0.44, 0.10, 0.36, 0.030)], 0.10); d = D.smin(d, fell(P, t, (0.6, 0.8, 0.3), 34, 0.018, 9), 0.04)
        fz = np.clip((p[:, 1] - 0.35) * 2, 0, 1) * np.clip((1.72 - p[:, 1]) * 5, 0, 1); d = d - fz * 0.012 * np.maximum(0, np.sin(p[:, 0] * 46 + 6 * rauschen(P, 3, 5, 2))) * np.clip(1.2 * p[:, 2] + 0.55, 0, 1); d = d + 0.006 * rauschen(P, 7, 8, 2); return np.maximum(d, -p[:, 1])
    a += steinfigur(f, (-0.62, 1.66, -0.92), (0.80, 3.78, 0.82), 0.0125, 42000); a += dreh([(0, 1.68)], 4, 'stein') if False else M(); tuffs(a, [(0.62, 0, 0.3), (-0.6, 0, 0.42), (-0.3, 0, -0.62)], 0.30); a.wiege(efeu([(-0.55, 0.1, 0.54), (-0.42, 0.55, 0.52), (-0.15, 0.9, 0.55), (0.1, 1.3, 0.52), (0.35, 1.62, 0.58)], 110, 2001, streu=0.08), (0, 0.8, 0.55), 0.4, 3)


@modell('StatueStag', 'Hirschstatue', 'Ruinen', ersetzt='StatueStag', stufen=2, ao=0.55, note='Steigender Hirsch aus Stein, bemoostes Geweih')
def hirsch(a):
    sockel(a, 0.52, 1.68)
    def f(P):
        p = P - A(0, 1.68, 0); s = p.copy(); s[:, 2] = np.abs(s[:, 2])
        d = kette_sdf(p, [(0.20, 1.28, 0, 0.25), (-0.10, 1.46, 0, 0.27), (-0.45, 1.70, 0, 0.29), (-0.72, 1.90, 0, 0.25)], 0.10); d = D.smin(d, D.ellipsoid(s, (0.18, 1.25, 0.10), (0.23, 0.30, 0.17)), 0.08)
        d = D.smin(d, kette_sdf(p, [(-0.72, 1.98, 0, 0.23), (-0.86, 2.24, 0, 0.165), (-0.90, 2.48, 0, 0.125)], 0.08), 0.08); d = D.smin(d, D.ellipsoid(p, (-0.95, 2.02, 0), (0.11, 0.27, 0.13), D.rot(0, 0, -12)), 0.08)   # Hals mit Mähne
        for z, L in ((0.17, [(0.22, 1.14, 0.17, 0.195), (0.36, 0.88, 0.17, 0.115), (0.44, 0.62, 0.17, 0.066), (0.42, 0.32, 0.16, 0.050), (0.44, 0.10, 0.16, 0.052)]), (-0.17, [(0.10, 1.14, -0.17, 0.195), (0.04, 0.84, -0.17, 0.115), (0.02, 0.56, -0.17, 0.066), (-0.18, 0.30, -0.16, 0.050), (-0.32, 0.10, -0.16, 0.052)])): d = D.smin(d, kette_sdf(p, L, 0.035), 0.05); e = L[-1]; d = D.smin(d, kette_sdf(p, [(e[0] - 0.01, 0.09, z * 0.94, 0.052), (e[0] - 0.09, 0.035, z * 0.94, 0.045)], 0.02), 0.02)
        for z, L in ((0.16, [(-0.72, 1.84, 0.15, 0.15), (-0.98, 1.80, 0.16, 0.088), (-1.22, 1.88, 0.16, 0.058), (-1.46, 1.70, 0.16, 0.044), (-1.60, 1.54, 0.16, 0.044), (-1.66, 1.46, 0.16, 0.040)]), (-0.16, [(-0.70, 1.78, -0.15, 0.15), (-0.94, 1.62, -0.16, 0.088), (-1.20, 1.62, -0.16, 0.058), (-1.38, 1.36, -0.16, 0.044), (-1.44, 1.18, -0.16, 0.044), (-1.50, 1.10, -0.16, 0.040)])): d = D.smin(d, kette_sdf(p, L, 0.03), 0.05)
        d = D.smin(d, kette_sdf(p, [(0.40, 1.42, 0, 0.055), (0.48, 1.28, 0, 0.055), (0.50, 1.14, 0, 0.022)], 0.03), 0.04)
        h = kette_sdf(p, [(-0.90, 2.56, 0, 0.125), (-1.04, 2.57, 0, 0.105), (-1.22, 2.56, 0, 0.068), (-1.32, 2.55, 0, 0.056)], 0.04); h = D.smin(h, D.ellipsoid(s, (-0.97, 2.51, 0.055), (0.09, 0.075, 0.06)), 0.03); h = D.smax(h, -D.ellipsoid(s, (-1.045, 2.605, 0.090), (0.034, 0.022, 0.022)), 0.010); h = np.minimum(h, D.ellipsoid(s, (-1.040, 2.603, 0.080), (0.026, 0.020, 0.020))); h = D.smax(h, -D.cone(s, A(-1.365, 2.528, 0.0), A(-1.20, 2.520, 0.075), 0.006, 0.006), 0.010); h = D.smax(h, -D.sphere(s, (-1.365, 2.575, 0.022), 0.011), 0.008)
        o = D.cone(s, A(-0.86, 2.62, 0.10), A(-0.72, 2.66, 0.27), 0.052, 0.012, 1.0, 0.5, (1, 0.4, 0)); d = D.smin(d, D.smin(h, o, 0.02), 0.05)
        g = kette_sdf(s, [(-0.90, 2.66, 0.06, 0.036), (-0.80, 2.74, 0.17, 0.032), (-0.60, 2.70, 0.32, 0.029), (-0.34, 2.60, 0.44, 0.025), (-0.10, 2.50, 0.50, 0.021), (0.03, 2.47, 0.48, 0.010)], 0.02)
        for L in ([(-0.84, 2.71, 0.12, 0.028), (-0.98, 2.80, 0.18, 0.020), (-1.02, 2.93, 0.20, 0.008)], [(-0.68, 2.72, 0.26, 0.027), (-0.72, 2.84, 0.34, 0.019), (-0.80, 2.93, 0.38, 0.008)], [(-0.44, 2.64, 0.40, 0.025), (-0.46, 2.76, 0.49, 0.018), (-0.54, 2.86, 0.55, 0.008)], [(-0.18, 2.54, 0.48, 0.022), (-0.12, 2.66, 0.55, 0.016), (-0.14, 2.77, 0.59, 0.007)]): g = D.smin(g, kette_sdf(s, L, 0.012), 0.02)
        d = D.smin(d, g, 0.02); mz = np.clip(1 - np.abs(p[:, 1] - 2.12) / 0.38, 0, 1) * np.clip((-0.72 - p[:, 0]) * 6, 0, 1); d = d - 0.016 * mz * (0.5 + 0.5 * np.sin(p[:, 2] * 60 + 5 * rauschen(P, 4, 6, 2))); return d + 0.005 * rauschen(P, 7, 8, 2)
    a += steinfigur(f, (-1.75, 1.66, -0.66), (0.66, 4.68, 0.66), 0.0135, 46000); tuffs(a, [(0.62, 0, 0.3), (-0.6, 0, 0.42), (-0.3, 0, -0.62)], 0.30); a.wiege(efeu([(0.52, 0.1, 0.55), (0.40, 0.5, 0.52), (0.52, 0.95, 0.55), (0.36, 1.3, 0.52), (0.1, 1.62, 0.58)], 110, 2002, streu=0.08), (0.3, 0.8, 0.55), 0.4, 3)


def raute_gold(b, h, d=0.018, w=0.016): R = [(0, h), (b, 0), (0, -h), (-b, 0), (0, h)]; return sum((leiste(np.hypot(x1 - x0, y1 - y0) + w * 0.8, w, d, GOLD).r(0, 0, np.degrees(np.arctan2(y1 - y0, x1 - x0))).t((x0 + x1) / 2, (y0 + y1) / 2, 0) for (x0, y0), (x1, y1) in zip(R[:-1], R[1:])), M())


@modell('Menhir', 'Runentor mit Kristall', 'Ruinen', stufen=2, ao=0.5, note='Kristall schwebt und dreht sich, Runen pulsieren, Funken steigen')
def menhir(a):
    g = np.random.default_rng(2100)
    for i in range(13): w = i * TAU / 13 + g.uniform(-0.1, 0.1); r = 1.03 + g.uniform(-0.05, 0.03); s = g.uniform(0.15, 0.21); a += brocken((s * 1.15, s * 0.75, s * 0.95), 2110 + i, 7, 14, 6, 0.10, (0.85, 1.0), 0.03, ['#b0a4a6', '#988c9a', '#c0b4aa'][i % 3], moos=MOOS, mh=0.45, unten=0.4).r(0, g.uniform(0, 360), 0).t(np.cos(w) * r, s * 0.40, np.sin(w) * r * 0.97)
    for k, (r0, r1, y0, y1, c) in enumerate(((0.96, 0.92, 0.0, 0.30, '#cabcae'), (0.74, 0.70, 0.30, 0.47, '#b4a4b0'))):
        n = 8
        for i in range(n):
            w = np.radians(45 * i + 22.5); ap = (r0 + r1) / 2 * np.cos(np.pi / 8); l = 2 * (r0 + r1) / 2 * np.sin(np.pi / 8); a += brocken((l / 2 * 0.985, (y1 - y0) / 2, 0.16), 2140 + 20 * k + i, 8, 20, 2, 0.03, (0.94, 1.04), 0.02, c, moos=MOOS, mh=0.72, unten=0.3).r(0, 90 - np.degrees(w), 0).t(np.cos(w) * (ap - 0.16), (y0 + y1) / 2, np.sin(w) * (ap - 0.16))
        a += dreh([(r1 * 0.90, y1 - 0.012), (0, y1 - 0.012)][::1], 8 / max(S.q, 1e-6), 'moos', '#a8c860', laengs=False) if k else dreh([(r1 * 0.90, y1 - 0.012), (0.5, y1 - 0.012)], 8 / max(S.q, 1e-6), 'stein', c, laengs=False)
    runen = M()
    for s in (-1, 1):
        K = brocken((0.185, 0.88, 0.245), 2180 + s, 12, 20, 3, 0.03, (0.94, 1.03), 0.018, '#a890b0', c2='#8a7490', moos=MOOS, mh=0.92, unten=0.25).r(0, 0, s * 4.0).t(s * 0.395, 1.32, 0); a += K
        a += brocken((0.185, 0.215, 0.235), 2185 + s, 8, 18, 3, 0.04, (0.92, 1.02), 0.02, '#ddcfbf', moos=MOOS, mh=0.7).r(0, 0, s * 24).t(s * 0.375, 2.36, 0)
        for y in (0.65, 1.95): a += quader(0.41, 0.095, 0.54, 'metall', 0.014, 0, GOLD, g=1.0).r(0, 0, s * 3).t(s * (0.45 - 0.045 * (y - 0.65) / 1.3), y, 0); a += nieten([((s * (0.45 - 0.045 * (y - 0.65) / 1.3) + x, y, 0.27), (0, 0, 1)) for x in (-0.14, 0, 0.14)], 0.017, '#fff0b0')
        for z in (1, -1):
            for y in (1.0, 1.31, 1.62): x = s * (0.42 - 0.03 * (y - 1.0) / 0.6); a += raute_gold(0.072, 0.100).r(0, 0 if z > 0 else 180, 0).t(x, y, z * 0.262); runen = runen + stern(0.038, 0.012, 8, '#a8fff0').stoff('aqua').r(0, 0 if z > 0 else 180, 0).t(x, y, z * 0.262)
    a.teil(runen, (0, 1.31, 0), pulst(0.03, 4, 0.0))
    k = dreh([(0, -0.62), (0.24, 0.0), (0, 0.62)], je(voll=8, pc=6, q=4) / max(S.q, 1e-6), 'metall', '#7cf4e4', hart=5, streu=0).stoff('aqua'); k.C = np.clip(k.C * (0.55 + 0.75 * np.clip(k.N[:, 1:2] * 0.7 + 0.35 + 0.25 * k.N[:, :1], 0, 1)), 0, 1); k = k + sum((rohr([(np.cos(w) * 0.262, 0, np.sin(w) * 0.262), (0, 0.40, 0) if False else (np.cos(w) * 0.10, 0.42, np.sin(w) * 0.10)], 0.011, 6, 'metall', GOLD, 1.0) + rohr([(np.cos(w) * 0.262, 0, np.sin(w) * 0.262), (np.cos(w) * 0.10, -0.42, np.sin(w) * 0.10)], 0.011, 6, 'metall', GOLD, 1.0) for w in np.radians([0, 90, 180, 270])), M()) + rohr([(np.cos(w) * 0.265, 0, np.sin(w) * 0.265) for w in np.linspace(0, TAU, je(voll=33, pc=17, q=9))], 0.013, 7, 'metall', GOLD, 1.0, geschlossen=True)
    a.teil(k.t(0, 1.50, 0), (0, 1.50, 0), Motion('starr', spin=2, bob=0.045, bob_c=3)); a.licht.append((0, 1.5, 0))
    if nah():
        for i in range(6): w = i * TAU / 6; a.teil(kugel(0.016, 8, 'metall', '#b8fff4').stoff('aqua').t(np.cos(w) * 0.34, 0.95, np.sin(w) * 0.30), (np.cos(w) * 0.34, 0.95, np.sin(w) * 0.30), funkelt(1.1, 3, ph=i / 6))
    tuffs(a, [(np.cos(w) * 1.0, 0.10, np.sin(w) * 0.98) for w in np.linspace(0.3, 6.0, 9)], 0.26)


# ---------------------------------------------------------------- Schatztruhe
def kopf_(L, r=0.012, c=GOLD): return sum((dreh([(0, r * 0.66), (r * 0.62, r * 0.50), (r, 0.0)], je(voll=12, pc=7) / max(S.q, 1e-6), 'metall', c, 1.0, hart=180).r(90, 0, 0).mat(_dreh(n)).t(*p) for p, n in L), M()) if nah() else M()
def blatt_(l, b, c=GOLD, d=0.006):
    """Goldenes Blatt mit Mittelrippe, Stiel im Ursprung, Spitze nach +y, Vorderseite +z."""
    t = np.linspace(0, 1, je(voll=9, pc=5))[1:-1]; w = b * np.sin(np.pi * t ** 0.8) ** 0.85; P = np.vstack([[0, 0], np.c_[w, t * l], [0, l], np.c_[-w, t * l][::-1]]); return platte(P, d, 0.0018 if S.art == 'voll' else 0, 'metall', c, 1.0, woelb=b * 0.42, unten=False)
def ranke_(s=1):
    """Goldranke mit drei Blättern und eingerollter Spitze, etwa 0,13 breit und 0,24 hoch; s spiegelt."""
    P = spline([(-0.040, -0.115, 0), (0.010, -0.085, 0), (0.036, -0.030, 0), (0.012, 0.030, 0), (-0.028, 0.066, 0), (-0.030, 0.108, 0), (0.008, 0.120, 0), (0.026, 0.094, 0), (0.008, 0.076, 0)], je(voll=5, pc=3)); m = rohr(P, lambda t: 0.0088 * (1 - 0.42 * t), je(voll=9, pc=6) / max(S.q, 1e-6), 'metall', GOLD, 1.0).s_(1, 1, 0.8) + kugel(0.0120, je(voll=14, pc=7) / max(S.q, 1e-6), 'metall', GOLD, 1.0).t(0.008, 0.077, 0.001)
    for x, y, w, l, b in ((0.034, -0.050, -62, 0.050, 0.022), (0.018, 0.018, 58, 0.062, 0.023), (-0.026, 0.060, -48, 0.056, 0.021), (-0.018, -0.103, 40, 0.050, 0.018)): m = m + blatt_(l, b).r(0, 0, w).t(x, y, 0.0)
    return m if s > 0 else m.sx()


def truhe_unten(a):
    for i, (y0, y1) in enumerate(((0.035, 0.155), (0.158, 0.278), (0.281, 0.398))):
        for s in (-1, 1): a += holz((-0.445, (y0 + y1) / 2, s * 0.272), (0.445, (y0 + y1) / 2, s * 0.272), y1 - y0, 0.026, [HELL, '#f0cc9c', '#ffeccc'][i]); a += holz((s * 0.442, (y0 + y1) / 2, -0.268), (s * 0.442, (y0 + y1) / 2, 0.268), y1 - y0, 0.026, ['#f0cc9c', HELL, '#ffeccc'][i], n=(s, 0, 0))
    a += quader(0.88, 0.02, 0.54, 'eiche', 0, 0, MITTEL, bs=1).t(0, 0.045, 0)
    for x in (-0.27, 0.27): a += quader(0.062, 0.37, 0.020, 'metall', 0.007, 1, EI, g=0.7).t(x, 0.215, 0.292); a += quader(0.062, 0.37, 0.016, 'metall', 0.006, 1, EI, g=0.7).t(x, 0.215, -0.290); a += kopf_([((x, y, 0.302), (0, 0, 1)) for y in (0.065, 0.165, 0.265, 0.365)], 0.0125)
    for sx in (-1, 1):
        for sz in (-1, 1): a += quader(0.075, 0.035, 0.075, 'metall', 0.01, 0, EI2, g=0.6).t(sx * 0.42, 0.018, sz * 0.255); a += quader(0.095, 0.09, 0.022, 'metall', 0.007, 0, EI, g=0.7).t(sx * 0.412, 0.355, sz * 0.288); a += quader(0.022, 0.09, 0.095, 'metall', 0.007, 2, EI, g=0.7).t(sx * 0.456, 0.355, sz * 0.248); a += quader(0.03, 0.27, 0.03, 'metall', 0.008, 1, EI, g=0.7).t(sx * 0.448, 0.185, sz * 0.278)
        a += rohr([(sx * (0.462 + 0.045 * np.sin(t)), 0.25 - 0.055 * np.sin(t), 0.07 * np.cos(t)) for t in np.linspace(0, np.pi, je(voll=15, pc=8, q=5))], 0.010, 8, 'metall', EI2, 0.7); a += sum((quader(0.02, 0.045, 0.045, 'metall', 0.006, 1, EI, g=0.7).t(sx * 0.460, 0.255, z * 0.07) for z in (-1, 1)), M())
    a += quader(0.135, 0.15, 0.024, 'metall', 0.010, 1, GOLD, g=1.0).t(0, 0.315, 0.294) + dreh([(0.0, 0.004), (0.020, 0.0)], 12, 'metall', '#2a2030').r(90, 0, 0).t(0, 0.325, 0.3065) + quader(0.014, 0.045, 0.004, 'metall', 0, 1, '#2a2030').t(0, 0.300, 0.3065); a += stern(0.030, 0.006).t(0, 0.365, 0.306) if nah() else M()
    if nah():   # Goldschmuck: Ranken um das Schloss, Smaragd darunter, Eckbeschläge unten, Profilleisten, Stern an den Seiten
        for s in (-1, 1): a += ranke_(s).t(s * 0.158, 0.225, 0.2860); a += rohr([(-0.405, 0.392 if s > 0 else 0.048, 0.2885), (0.405, 0.392 if s > 0 else 0.048, 0.2885)], 0.0062, 6 / max(S.q, 1e-6), 'metall', GOLD, 1.0)
        a += juwel(0.026, 0.036, 'gruen', '#5cf08c', 0.010).t(0, 0.155, 0.2855); a += kopf_([((x, y, 0.3065), (0, 0, 1)) for x in (-0.052, 0.052) for y in (0.256, 0.374)], 0.0075, '#fff0b8')
        for sx in (-1, 1):
            a += stern(0.052, 0.007).r(0, 90 * sx, 0).t(sx * 0.4555, 0.130, 0); a += kopf_([((sx * 0.4672, y, z), (sx, 0, 0)) for y in (0.330, 0.380) for z in (-0.268, -0.228, 0.228, 0.268)], 0.0085)
            for sz in (-1, 1): a += quader(0.095, 0.075, 0.022, 'metall', 0.007, 0, EI, g=0.7).t(sx * 0.412, 0.068, sz * 0.288); a += quader(0.022, 0.075, 0.095, 'metall', 0.007, 2, EI, g=0.7).t(sx * 0.456, 0.068, sz * 0.248); a += kopf_([((sx * x, y, sz * 0.2992), (0, 0, sz)) for x in (0.386, 0.438) for y in (0.050, 0.086, 0.330, 0.380)], 0.0085)
    # Goldhaufen
    def hf(u, v): w = u * TAU; r = v; x, z = np.cos(w) * 0.415 * r, np.sin(w) * 0.245 * r; h = 0.10 + 0.20 * (1 - r ** 1.6); return np.stack([x, h, z], -1)
    m = flaeche(hf, je(voll=44, pc=18, q=9), je(voll=16, pc=7, q=3), 'metall', '#ffd048', minu=9, minv=3); m = m if m.N[:, 1].sum() > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1]); m.G[:] = 1.0; a += m; g = np.random.default_rng(2200)
    mz = lambda: dreh([(0.0, 0.0045), (0.020, 0.0045), (0.023, 0.007), (0.026, 0.006), (0.027, 0.0), (0.026, -0.004)], je(voll=16, pc=8, q=6) / max(S.q, 1e-6), 'metall', ['#ffd860', '#ffc838', '#ffe890'][int(g.integers(3))], 1.0, laengs=False)
    for i in range(je(voll=150, pc=46, q=12)): r = np.sqrt(g.uniform(0, 1)) * 0.94; w = g.uniform(0, TAU); p = A(np.cos(w) * 0.405 * r, 0.112 + 0.20 * (1 - r ** 1.6), np.sin(w) * 0.235 * r); a += mz().s_(1.1, 1.1, 1.1).r(g.uniform(-28, 28) + 35 * np.sin(w) * r, 0, g.uniform(-28, 28) - 35 * np.cos(w) * r).t(*p)
    for x, z, c, r in ((0.15, 0.06, '#ff5070', 0.036), (-0.16, 0.08, '#70e0ff', 0.032), (0.02, -0.08, '#80ff98', 0.034)): a += dreh([(0, 0.7 * r), (0.62 * r, 0.62 * r), (r, 0.15 * r), (0, -r)], 8 / max(S.q, 1e-6), 'weiss', c, hart=5).r(18, 0, 14).t(x, 0.29, z)


def truhe_oben(a, dreh_=0):
    """Deckel, Scharnierachse bei (0,0,0); reicht nach +z."""
    w = np.linspace(0, np.pi, 8); R = [(0.287 - 0.287 * np.cos(t), 0.205 * np.sin(t) ** 0.85) for t in w]
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(R[:-1], R[1:])): l = np.hypot(z1 - z0, y1 - y0); n = norm(A(0, z1 - z0, -(y1 - y0))); a += balken((-0.445, (y0 + y1) / 2, (z0 + z1) / 2), (0.445, (y0 + y1) / 2, (z0 + z1) / 2), l - 0.004, 0.024, [HELL, '#f0cc9c', '#ffeccc'][i % 3], n=n, fein=True).t(*(-n * 0.020))
    for s in (-1, 1):
        q = np.array([(z, y - 0.012 * (y > 0.02)) for z, y in R]); a += platte(q[::-1], 0.024, 0.004 if S.art == 'voll' else 0, 'eiche', '#f0cc9c').r(0, -90, 0).t(s * 0.432 + 0.012, 0, 0)
    for x, b in ((-0.27, 0.062), (0.27, 0.062), (-0.440, 0.036), (0.440, 0.036)):
        for (z0, y0), (z1, y1) in zip(R[:-1], R[1:]): l = np.hypot(z1 - z0, y1 - y0); n = norm(A(0, z1 - z0, -(y1 - y0))); a += balken((x, y0, z0), (x, y1, z1), b, 0.011, EI, n=n, stoff='metall', f=0.004).t(*(n * 0.001))
        nn = lambda z, y: norm(A(0, y / 0.2, (z - 0.287) / 0.287)); a += kopf_([(A(x, y, z) + nn(z, y) * 0.0085, nn(z, y)) for z, y in R[1:-1]], 0.0125 if abs(x) < 0.3 else 0.0085)
    a += quader(0.085, 0.13, 0.020, 'metall', 0.008, 1, GOLD, g=1.0).t(0, 0.000, 0.586); a += stern(0.026, 0.005).t(0, 0.02, 0.597) if nah() else M()
    if nah():   # Deckelschmuck: Blätterkranz mit Sternrubin auf der Schräge, Goldleisten an Rand und First, Perlen an der Vorderkante
        def auf(m, x, u, h=0.012): z, y = 0.287 - 0.287 * np.cos(u), 0.205 * np.sin(u) ** 0.85; n = norm(A(0, np.sin(u) * 1.15, -np.cos(u))); e = A(1, 0, 0); return m.mat(np.stack([e, np.cross(n, e), n], 1)).t(x, y + n[1] * h, z + n[2] * h)
        um = np.radians(128); k = stern(0.050, 0.008) + juwel(0.015, 0.021, 'aqua', '#8ff6ff', 0.012).t(0, 0, 0.006)
        for w in (-1, 1): k = k + sum((blatt_(0.048 - 0.006 * j, 0.015).r(0, 0, w * (-90 + (24 if j % 2 else -20))).t(w * (0.052 + 0.034 * j), (0.010 if j % 2 else -0.008), -0.001) for j in range(4)), M()) + rohr([(w * 0.045, 0, 0), (w * 0.110, 0.004, 0), (w * 0.176, 0, 0)], 0.0045, 6 / max(S.q, 1e-6), 'metall', GOLD, 1.0)
        a += auf(k, 0, um, 0.004)
        a += rohr([(-0.425, 0.012, 0.5835), (0.425, 0.012, 0.5835)], 0.0068, 6 / max(S.q, 1e-6), 'metall', GOLD, 1.0); a += kopf_([((x, 0.026, 0.584), (0, 0.25, 1)) for x in np.linspace(-0.225, 0.225, 10) if abs(x) > 0.05], 0.0075)
        for x in (-0.4615, 0.4615): a += rohr([(x, y + 0.004 * (y > 0.01), z) for z, y in R], 0.0060, 6 / max(S.q, 1e-6), 'metall', GOLD, 1.0)
    a += rohr([(-0.40, 0, -0.004), (0.40, 0, -0.004)], 0.011, 8, 'metall', EI2, 0.7)


def deckel_auf(q):
    p = next(t for t in q.teile if t.get('name') == 'MH_Truhe_Deckel'); t = np.array([0, 0.25, 0.6, 1.0, 1.25, 1.5]); w = np.radians([0, 4, -70, -112, -104, -108]); return [(p['_k'], 'rotation', t, [quat_axis(A(1, 0, 0), x) for x in w])]


@modell('Truhe', 'Schatztruhe', 'Schatz', 'Truhe_Korpus', kit='einzeln', ao=0.3, note='Clip „Öffnen“: Deckel springt auf, Münzen und Edelsteine')
def truhe(a): truhe_unten(a); b = Ding('d', '', ''); truhe_oben(b); a.teil(b.fest.t(0, 0.4, -0.28), (0, 0.4, -0.28), None, name='MH_Truhe_Deckel'); a.clips.append(('Oeffnen', deckel_auf))


modell('Truhe_Korpus', 'Schatztruhe, Korpus', 'Schatz', 'Truhe_Korpus', kit='kit', ao=0.3)(truhe_unten)
modell('Truhe_Deckel', 'Schatztruhe, Deckel', 'Schatz', 'Truhe_Deckel', kit='kit', boden=False, ao=0.12)(truhe_oben)


# ---------------------------------------------------------------- Beute
def flakon(a, c='#ff3048'):
    n = je(voll=48, pc=20, q=11) / max(S.q, 1e-6); f = dreh(spline([(0, 0.004), (0.030, 0.004), (0.044, 0.022), (0.0465, 0.042), (0.040, 0.062), (0.030, 0.073), (0, 0.073)], je(voll=5, pc=2, q=1), (1,)), n, 'weiss', c, hart=180, streu=0).stoff('inhalt'); f.C = np.clip(f.C * (0.62 + 9.0 * np.clip(f.P[:, 1:2] - 0.01, 0, 0.07)), 0, 1); a += f
    a += dreh(spline([(0.0295, 0.0735), (0.0235, 0.083), (0.0185, 0.092), (0.0175, 0.105), (0.0180, 0.118), (0.0215, 0.126), (0.0205, 0.131), (0.0160, 0.131), (0.0150, 0.122)], je(voll=4, pc=2, q=1)), n, 'weiss', '#d8f0f4', hart=180, streu=0); a += dreh([(0.0170, 0.0915), (0.0212, 0.0915), (0.0222, 0.0940), (0.0212, 0.0965), (0.0170, 0.0965)], n, 'metall', GOLD, 1.0, laengs=False) + dreh([(0.031, 0.0705), (0.0345, 0.0735), (0.030, 0.0765)], n, 'metall', GOLD, 1.0, laengs=False) + dreh(spline([(0, 0.0), (0.033, 0.0), (0.0375, 0.004), (0.035, 0.010), (0.030, 0.012)], 2), n, 'metall', GOLD, 1.0, laengs=False)
    for k in range(4 if nah() else 2): w = k * TAU / (4 if nah() else 2) + 0.4; r = [(0.036, 0.010), (0.0462, 0.022), (0.0486, 0.042), (0.0420, 0.063), (0.0320, 0.074)]; a += rohr([(np.cos(w) * x, y, np.sin(w) * x) for x, y in r], 0.0016, 6, 'metall', GOLD, 1.0)
    a += platte(np.array([[np.cos(t) * 0.016, np.sin(t) * 0.016] for t in np.linspace(0, TAU, je(voll=25, pc=13, q=7))[:-1]]), 0.0022, 0.0008, 'papier', '#fff4d8').t(0, 0.042, 0.0470); H = np.array([[np.sin(t) ** 3, (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16] for t in np.linspace(0, TAU, je(voll=29, pc=13, q=9))[:-1]]) * 0.0095; a += platte(H[::-1], 0.0016, 0, 'weiss', '#e8506a').t(0, 0.0425, 0.0492)


def korken(a): n = je(voll=24, pc=12, q=8) / max(S.q, 1e-6); a += dreh(spline([(0, 0.112), (0.0145, 0.112), (0.0155, 0.130), (0.0200, 0.133), (0.0205, 0.148), (0.0180, 0.155), (0, 0.156)], je(voll=3, pc=1, q=1), (1, 3)), n, 'stein', '#e0a868', hart=50); a += dreh([(0.0195, 0.1365), (0.0218, 0.1395), (0.0195, 0.1425)], n, 'seil', '#ffeab8', laengs=False)


@modell('Trank_Ganz', 'Heiltrank', 'Schatz', 'Trank', kit='einzeln', ao=0.02, note='Herzetikett, Goldfassung; im Spiel wird er entkorkt')
def trank(a): flakon(a); b = Ding('k', '', ''); korken(b); a.teil(b.fest, (0, 0.112, 0), Motion('starr', bob=0.0008, bob_c=6))


modell('Trank', 'Trank, Flakon', 'Schatz', 'Trank', kit='kit', ao=0.02)(flakon)
modell('Trank_Korken', 'Trank, Korken', 'Schatz', 'Trank_Korken', kit='kit', boden=False, ao=0.02)(korken)


@modell('Zauberrolle', 'Zauberrolle', 'Schatz', 'Zauberrolle', boden=False, ao=0.03, note='Pergament mit Goldrand, Holzstäbe, Kristallsiegel')
def zauberrolle(a):
    n = je(voll=40, pc=18, q=9); t = np.linspace(0, 1, je(voll=90, pc=36, q=12)); w = t * 2.6 * TAU; r = 0.013 + 0.0125 * t; Q = np.c_[np.cos(w) * r, np.sin(w) * r]; L = 0.108
    def fn(u, v): return np.stack([(v - 0.5) * 2 * L, np.interp(u, t, Q[:, 0]), np.interp(u, t, Q[:, 1])], -1)
    m = flaeche(fn, len(t) - 1, je(voll=12, pc=4, q=2), 'papier', '#fff0c8', minu=11, minv=2); x = np.abs(m.P[:, 0]); m.C = np.where(((x > L * 0.90) & (x < L * 0.955))[:, None], lin('#e0a030') * 1.2, m.C); r2 = m.kopie(); r2.F = r2.F[:, ::-1]; r2.N = -r2.N; a += m + r2
    a += rohr([(-0.140, 0, 0), (0.140, 0, 0)], 0.0085, je(voll=14, pc=8, q=6) / max(S.q, 1e-6), 'eiche', DUNKEL)
    for s in (-1, 1): a += dreh(spline([(0.0085, 0.108), (0.0165, 0.111), (0.0185, 0.117), (0.0120, 0.121), (0.0100, 0.126), (0.0145, 0.134), (0.0125, 0.142), (0.0050, 0.148), (0, 0.149)], 2), je(voll=20, pc=10, q=6) / max(S.q, 1e-6), 'metall', GOLD, 1.0).r(0, 0, -90 * s)
    a += dreh([(0.0262, -0.0085), (0.0285, -0.0085), (0.0285, 0.0085), (0.0262, 0.0085)], je(voll=32, pc=16, q=9) / max(S.q, 1e-6), 'samt', '#d83a50', laengs=False, hart=30).r(0, 0, 90); a += dreh(spline([(0, 0.006), (0.010, 0.0055), (0.0135, 0.003), (0.0140, 0.0)], 2), 14 / max(S.q, 1e-6) * je(voll=1.6, pc=1, q=0.6), 'metall', GOLD, 1.0, laengs=False).r(90, 0, 0).t(0, 0, 0.0275); a += dreh([(0, 0.0055), (0.0065, 0.0025), (0.0085, 0)], 8 / max(S.q, 1e-6), 'metall', '#8ff6ff', hart=5).stoff('aqua').r(90, 0, 0).t(0, 0, 0.0325)
    for s in (-1, 1): a += platte(np.array([[-0.0055, 0], [-0.0065, -0.024], [0, -0.019], [0.0065, -0.024], [0.0055, 0]]), 0.0012, 0, 'samt', '#d83a50').r(0, 0, s * 14).t(s * 0.003, -0.012, 0.0275)


@modell('KeyGold', 'Goldener Schlüssel', 'Schatz', 'KeyGold', boden=False, ao=0.02, note='Reide als Kleeblatt, mit Kristall')
def schluessel(a):
    n = je(voll=14, pc=8, q=6) / max(S.q, 1e-6); k = je(voll=41, pc=19, q=10); t = np.linspace(0, TAU, k); ring = lambda x, z, r, d: rohr(np.c_[x + np.cos(t) * r, 0 * t, z + np.sin(t) * r], d, n, 'metall', GOLD, 1.0, geschlossen=True)
    a += ring(0, -0.0335, 0.0165, 0.0030); a += sum((ring(s * 0.0195, -0.0225, 0.0085, 0.0022) for s in (-1, 1)), M()); a += dreh([(0, 0.006), (0.0052, 0.0022), (0.0070, 0.0), (0.0052, -0.0022), (0, -0.006)], 8 / max(S.q, 1e-6), 'metall', '#8ff6ff', hart=5).stoff('aqua').t(0, 0, -0.0335); a += sum((rohr([(np.cos(w) * 0.007, 0, -0.0335 + np.sin(w) * 0.007), (np.cos(w) * 0.0150, 0, -0.0335 + np.sin(w) * 0.0150)], 0.0010, 5, 'metall', GOLD, 1.0) for w in np.radians([0, 90, 180, 270])), M()) if nah() else M()
    a += dreh(spline([(0.0030, -0.018), (0.0062, -0.0135), (0.0038, -0.0105), (0.0070, -0.0065), (0.0040, -0.002), (0.0034, 0.0), (0.0032, 0.035), (0.0050, 0.037), (0.0050, 0.040), (0.0032, 0.042), (0.0032, 0.064), (0.0015, 0.071), (0, 0.0715)], je(voll=3, pc=1, q=1)), je(voll=20, pc=10, q=6) / max(S.q, 1e-6), 'metall', GOLD, 1.0).r(90, 0, 0)
    B = np.array([[0.002, 0.042], [0.019, 0.042], [0.019, 0.050], [0.013, 0.050], [0.013, 0.0535], [0.019, 0.0535], [0.019, 0.066], [0.010, 0.066], [0.010, 0.060], [0.006, 0.060], [0.006, 0.066], [0.002, 0.066]])
    for s in (1, -1): Q = B * [s, 1]; Q = Q if s > 0 else Q[::-1]; a += platte(Q, 0.0045, 0.0008 if nah() else 0, 'metall', GOLD, 1.0).t(0, 0, -0.00225).r(90, 0, 0)


@modell('Muenze', 'Goldmünze', 'Schatz', 'Muenze', boden=False, ao=0.05, note='Geprägter Kristallstern, Perlrand, geriffelte Kante; dreht sich')
def muenze(a):
    n = je(voll=96, pc=32, q=14) / max(S.q, 1e-6); m = M()
    k = dreh(spline([(0, 0.045), (0.262, 0.045), (0.275, 0.060), (0.290, 0.085), (0.330, 0.088), (0.358, 0.075), (0.366, 0.050), (0.366, -0.050)], je(voll=2, pc=1, q=1)), n, 'metall', '#ffd048', 1.0, laengs=False, mod=(lambda t, y: 1 + 0.010 * np.sign(np.sin(48 * t)) * (np.abs(y) < 0.055)) if S.art == 'voll' else None)
    for s in (0, 180):
        q = k + stern(0.215, 0.030, 8, '#ffe890', woelb=0.05 if False else None).r(-90, 0, 0).t(0, 0.045, 0)
        if nah(): q = q + sum((kugel(0.013, je(voll=8, pc=5, q=4), 'metall', '#fff0b0', 1.0).t(np.cos(w) * 0.252, 0.048, np.sin(w) * 0.252) for w in np.arange(24 if S.art == 'voll' else 12) * TAU / (24 if S.art == 'voll' else 12)), M())
        m = m + q.r(90, 0, 0).r(0, s, 0)
    a.teil(m, (0, 0, 0), dreht(3))
