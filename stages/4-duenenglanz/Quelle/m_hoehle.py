"""Höhle und Fels: geschichtete Felsen, Zapfen, Bogen, Nadel, die große Säule, Bernstein, Glutader, Sternenhimmel, Tunnel, Knochen und das Riesengerippe."""
from wueste import *
from m_natur import zier_, felsnetz, felsstock, zapfen, spitzkristall, druse, gruppe_kr, viele, achsen, kanten, an_mass, wackerstein, koerner, sandkorn, gras, staub, FELSC, BERN, DUERR
G = 'Felsen und Höhle'
KN = '#f2e4c4'; DUNKEL = '#7c4a44'


def felsrohr(L, seed=1, n=110, nr=56, ecken=8, lagen=12, stufe=0.16, rau=0.10, bahn=1.3, c=FELSC, sand=0.75, zu=(True, True), twist=0.5):
    """Geschichteter Fels längs eines Pfades L = [(x, y, z, Halbmesser quer, Halbmesser in z)]: Bogen, Gewölbe, Grat. Schichten liegen waagerecht in echter Höhe."""
    g = rng(seed); L = np.asarray(L, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L[:, :3], axis=0), axis=1))]; n = je(voll=n, pc=22, q=11, pcf=8, qf=6); nr = je(voll=nr, pc=9, q=6, pcf=5, qf=4); t = np.linspace(0, 1, n + 1); sp = spline(L, 10); ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp[:, :3], axis=0), axis=1))]; Q = np.stack([np.interp(t * ss[-1], ss, sp[:, j]) for j in range(5)], 1); C_ = Q[:, :3]; T = norm(np.gradient(C_, axis=0)); B = norm(A(0, 0, 1) - T * T[:, 2:3]); O = norm(np.cross(B, T)); w = (np.arange(ecken) + g.uniform(-0.25, 0.25, ecken)) * TAU / ecken; d = 1 + 0.10 * np.cumsum(g.normal(0, 0.35, (n + 1, ecken)), 0) / max(1, (n / 12) ** 0.5) if S.art == 'voll' else 1 + g.uniform(-0.10, 0.10, (n + 1, ecken)); d = np.clip(d, 0.82, 1.14); th = np.linspace(0, TAU, nr + 1); ph = twist * np.sin(t * 7 + g.uniform(0, 6))
    ct = np.cos(th[None, :, None] - w[None, None] - ph[:, None, None]); R = (np.maximum(ct / d[:, None], 0) ** 20).sum(-1) ** (-1 / 20); D = O[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None]; P = C_[:, None] + O[:, None] * (np.cos(th) * R * Q[:, 3:4])[..., None] + B[:, None] * (np.sin(th) * R * Q[:, 4:5])[..., None]; hell = np.zeros(P.shape[:2])
    if S.art == 'voll':
        y0, y1 = P[..., 1].min(), P[..., 1].max(); dy = g.uniform(0.6, 1.5, lagen); ys = y0 + np.r_[0, np.cumsum(dy)] / dy.sum() * (y1 - y0); hs = np.where(np.arange(lagen) % 2, g.uniform(0.7, 1, lagen), g.uniform(0, 0.45, lagen)); y = P[..., 1] + 0.06 * rauschen(P.reshape(-1, 3), 0.8, seed, 2).reshape(P.shape[:2]); k = np.clip(np.searchsorted(ys, y) - 1, 0, lagen - 1); e = np.minimum(y - ys[k], ys[k + 1] - y); f = np.clip(e / 0.05, 0, 1); wa = np.sqrt(np.clip(1 - D[..., 1] ** 2, 0, 1)); gr = Q[:, 3:5].mean(1)[:, None]; n1 = rauschen(P.reshape(-1, 3), 1.6 / gr.mean(), seed + 3, 4).reshape(y.shape); ri = np.exp(-(rauschen(P.reshape(-1, 3), 1.1 / gr.mean(), seed + 9, 2).reshape(y.shape) / 0.05) ** 2); off = -stufe * gr * (1 - hs[k]) * wa * f - 0.03 * gr * (1 - f) * wa + rau * gr * n1 - 0.07 * gr * ri; P = P + D * off[..., None]; hell = 0.5 * (hs[k] - 0.5) + 0.7 * (1 - f) * wa * (hs[k] > 0.5) - 0.6 * ri
    P[:, -1] = P[:, 0]; m, k = P.shape[:2]; p = P.reshape(-1, 3); F = bau._gitter(m, k); aus = np.repeat(C_, k, 0)[F].mean(1); h = hell.reshape(-1)
    for z, i in ((zu[0], 0), (zu[1], m - 1)):
        if z: j = len(p); p = np.vstack([p, C_[i]]); h = np.r_[h, 0]; q = np.arange(k - 1) + i * k; f = np.stack([q, q + 1, 0 * q + j], 1); no = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]).sum(0) @ (T[i] * (-1 if i == 0 else 1)); F = np.vstack([F, f if no > 0 else f[:, ::-1]]); aus = np.vstack([aus, np.repeat([C_[i] - T[i] * (-1 if i == 0 else 1)], len(f), 0)])
    return felsnetz(p, F, bahn, seed, c, h, sand, aus=aus, fuss=0.2)


def tropfen(r=0.035, c='#bfe8f0', mat='aqua'): return dreh(spline([(0, -r), (r * 0.8, -r * 0.5), (r * 0.75, r * 0.2), (0, r * 2.2)], je(voll=4, pc=1, q=1)), je(voll=10, pc=5, q=4) / S.q, 'weiss', c, 0.6, hart=90, laengs=False).stoff(mat)
def tropf(a, p, bob, takt=6, n=2, r=0.04, smin=0.6, **k):
    for i in range(n if S.art in ('voll', 'pc') else 1 if S.art == 'q' else 0): a.teil(tropfen(r, **k).t(*p), p, Motion('tropfen', bob=bob, bob_c=takt, smin=smin, ph=i / max(1, n)))
def bernstein_(a, p, R, rk, hk, n, seed, grad=0.05, takt=3, dreh_=None, **k):
    m = druse(gruppe_kr(je(voll=n, pc=max(3, int(n * 0.6)), q=max(2, n // 3), pcf=2, qf=1), R, rk, hk, seed, **k), seed); m = m.mat(dreh_) if dreh_ is not None else m; a.teil(m.t(*p), p, pulst(grad, takt, ph=seed * 0.13 % 1))
def grus(n, R, r, seed, y=0.0, ri=0.0):
    """Splitt im Ring um einen Stein."""
    if not nah(): return M()
    g = rng(seed); n = je(voll=n, pc=n // 5, q=0); w = g.uniform(0, TAU, n); q = ri + (R - ri) * np.sqrt(g.uniform(0, 1, n)); return viele(brocken_(1.0, seed, '#ffffff', 0.65, ab=2) if S.art == 'voll' else kristall(1.0, 1.3, 5, 'atlas', '#ffffff'), np.stack([np.cos(w) * q, 0 * w + y, np.sin(w) * q], 1), achsen(g.normal(0, 0.5, (n, 3)) + [0, 1, 0], g.uniform(0, 6, n)), g.uniform(0.5, 1.3, n) * r, rampe(['#a06440', '#e8bc90', '#fff0dc'], g.uniform(0, 1, n))) if n else M()


# ------------------------------------------------------------------ Felsen
@modell('FelsGross', 'Großer Schichtfels', G, 'SG_FelsGross', stufen=2, ao=0.7, misch=.7, note='Harte und weiche Lagen, Klüfte, Sand auf den Absätzen; Bernstein glimmt')
def fels_gross(a):
    a += felsstock(2.50, 1.55, 1.45, 201, 8, 8, lambda t: 1.0 - 0.28 * t ** 1.6, 0.11, 0.05, -0.05, 1.5).t(0.12, 0, -0.10); a += felsstock(1.62, 0.95, 0.85, 202, 5, 7, y0=-0.05, bahn=1.2, nth=72).t(-1.12, 0, 0.62)
    if S.art != 'qf': a += felsstock(1.05, 0.82, 0.80, 203, 4, 7, y0=-0.05, bahn=1.1, nth=64, fein=0.6 if S.art == 'pc' else 1).t(1.45, 0, 0.75)
    if nah(): a += sum((wackerstein(s, 204 + i, flach=0.62).r(0, i * 70, 0).t(x, 0, z) for i, (x, z, s) in enumerate(((-1.75, -0.75, 0.46), (0.25, 1.62, 0.44), (1.55, -1.10, 0.52), (-0.55, 1.85, 0.24), (2.05, 1.35, 0.22), (-0.6, -1.75, 0.36))[:je(voll=6, pc=5, q=2)])), M()); a += grus(60, 2.25, 0.05, 210, 0.02, 1.5); gras(a, [(-0.25, 0, 1.55), (1.95, 0, 0.25)], 0.5, 211, 16, DUERR, 0.016) if S.art in ('voll', 'pc') else None
    if S.art == 'voll': a += wehenkreis(1.55, 0.55, 0.16, 212)
    an_mass(a, (-2.28, -0.05, -2.29), (2.45, 2.60, 2.20)); bernstein_(a, (-0.78, 1.62, 0.98), 0.20, 0.10, 0.46, 7, 213, dreh_=achsen((-0.35, 0.75, 0.6))[0])


@modell('FelsKlein', 'Kleiner Schichtfels', G, 'SG_FelsKlein', stufen=2, ao=0.45, misch=.7, note='Ein Skarabäus zieht oben auf dem Stein seine Kreise')
def fels_klein(a):
    a += felsstock(0.89, 0.72, 0.68, 221, 5, 7, lambda t: 1 - 0.22 * t ** 1.8, 0.10, 0.05, -0.02, 0.8, nth=80, fein=0.8)
    if S.art != 'qf': a += sum((wackerstein(s, 222 + i, flach=0.62).r(0, i * 80, 0).t(x, 0, z) for i, (x, z, s) in enumerate(((-0.66, 0.42, 0.28), (0.55, -0.62, 0.30), (0.30, 0.76, 0.15), (-0.55, -0.66, 0.17))[:je(voll=4, pc=3, q=1)])), M())
    a += grus(34, 0.92, 0.028, 226, 0.01, 0.62); an_mass(a, (-0.965, -0.02, -0.94), (0.91, 0.89, 0.93))
    if nah(): k = skarabaeus(0.20, LAPIS).r(-90, 0, 0).r(0, 180, 0); a.teil(k.t(0.36, 0.895, 0), (0, 0, 0), dreht(-2))


@modell('Kiesel', 'Kieselgruppe', G, 'Pebble_Round_2', stufen=2, ao=0.15, note='Drei flache Kiesel mit Adern und etwas Splitt')
def kiesel(a):
    for i, (x, z, s, f, c) in enumerate(((0.0, 0.0, 0.30, 0.52, '#e8c8a8'), (0.27, 0.17, 0.17, 0.55, '#c88a68'), (-0.20, 0.24, 0.13, 0.6, '#f4e2c4'))[:je(voll=3, pc=3, q=2, pcf=2, qf=1)]):
        P, F = wuerfelkugel(je(voll=18, pc=4, q=2, pcf=2, qf=1)); P = norm(P); e = 1 + 0.10 * rauschen(P, 1.0, 230 + i, 2) if nah() else np.ones(len(P)); P = P * e[:, None] * A(s, s * f, s * 0.82) @ rot(0, 40 * i, 0).T; ad = np.exp(-((rauschen(P / s, 1.6, 240 + i, 2)) / 0.06) ** 2) * (S.art == 'voll'); a += felsnetz(P, F, 0.42, 230 + i, c, ad * 0.8, 0.0, 70, oben=None, aus=np.zeros(3), dunkel=0.8).t(x, s * f * 0.62, z)
    a += grus(16, 0.42, 0.016, 246, 0.006, 0.1)


@modell('Geroell', 'Geröllhaufen', G, 'SG_Geroell', stufen=2, ao=0.4, note='Lose Brocken; der oberste wackelt')
def geroell(a):
    L = ((-0.90, -0.55, 0.46), (0.10, -0.98, 0.50), (1.02, -0.50, 0.48), (0.98, 0.55, 0.42), (0.05, 0.92, 0.45), (-0.95, 0.52, 0.42), (-0.10, -0.05, 0.62), (0.62, 1.12, 0.24), (-1.25, -0.02, 0.24), (-0.55, 1.12, 0.20), (1.40, 0.05, 0.22), (-0.55, -1.22, 0.24)); g = rng(250)
    for i, (x, z, s) in enumerate(L[:je(voll=12, pc=10, q=7, pcf=6, qf=4)]): a += wackerstein(s, 251 + i, ['#fff2e2', '#e8c4a8', '#ffdcb8'][i % 3], 0.60).r(g.uniform(-9, 9), i * 70, g.uniform(-9, 9)).t(x, 0.02, z)
    a += grus(80, 1.5, 0.045, 264, 0.02, 0.4) + (wehenkreis(0.5, 1.0, 0.16, 265) if S.art == 'voll' else M()); a.teil(wackerstein(0.36, 266, '#ffe6cc', 0.62).r(6, 30, -5).t(0.24, 0.60, 0.16), (0.24, 0.52, 0.16), pendelt(6, 4, (1, 0, 1))); an_mass(a, (-1.493, 0, -1.607), (1.72, 0.96, 1.467))


@modell('Felsnadel', 'Felsnadel', G, 'SG_Felsnadel', stufen=2, ao=0.6, misch=.9, note='Schlanke Nadeln mit Deckstein, Sand weht um die Spitze')
def felsnadel(a):
    pf = lambda t: np.interp(t, [0, 0.10, 0.24, 0.45, 0.62, 0.74, 0.80, 0.86, 0.94, 1], [1.0, 0.92, 0.66, 0.50, 0.46, 0.40, 0.42, 0.72, 0.66, 0.34]); a += felsstock(5.75, 0.92, 0.88, 271, 17, 7, pf, 0.13, 0.05, -0.30, 1.2, nth=76, neig=(0.012, 0.0), kuppe=0.10, fein=0.55 if S.art == 'pc' else 1)
    for i, (x, z, h, r) in enumerate(((-0.72, 0.42, 3.1, 0.42), (0.55, 0.62, 2.35, 0.40), (0.42, -0.72, 3.5, 0.40), (-0.55, -0.62, 1.9, 0.40), (0.0, 0.92, 1.25, 0.30))[:je(voll=5, pc=4, q=3, pcf=2, qf=1)]): a += felsstock(h, r, r * 0.95, 272 + i, 8, 6, lambda t: 1 - 0.72 * t ** 1.1 + 0.18 * np.exp(-((t - 0.9) / 0.08) ** 2), 0.13, 0.05, -0.30, 0.9, nth=52, neig=(x * -0.04, z * -0.04), fein=0.55).t(x, 0, z)
    if nah(): a += sum((wackerstein(s, 280 + i, flach=0.6).t(x, 0, z) for i, (x, z, s) in enumerate(((0.80, 0.05, 0.24), (-0.95, -0.15, 0.26), (0.3, 1.0, 0.16)))), M()) + grus(40, 1.2, 0.03, 284, 0.01, 0.8)
    an_mass(a, (-1.29, -0.33, -1.28), (1.01, 5.78, 1.23))
    for i, y in enumerate((1.6, 3.4, 5.3) if nah() else ()): g = rng(285 + i); z = je(voll=26, pc=9, q=3); w = g.uniform(0, 4.2, z); r = 0.85 + g.uniform(-0.12, 0.2, z); a.teil(viele(kristall(1.0, 3.0, 4, 'atlas', SANDH), np.stack([np.cos(w) * r, y + 0.10 * w + g.normal(0, 0.05, z), np.sin(w) * r], 1), achsen(np.stack([-np.sin(w), 0 * w + 0.1, np.cos(w)], 1)), g.uniform(0.010, 0.024, z)), (0, y, 0), Motion('starr', spin=2 + i, bob=0.10, bob_c=2 + i, ph=i / 3))


@modell('Felsbogen', 'Naturbogen', G, 'SG_Felsbogen', stufen=2, ao=0.9, note='Verwitterter Bogen mit Schichten und Zäpfchen, es tropft')
def felsbogen(a):
    a += felsrohr([(-4.72, 0.0, 0.05, 1.05, 1.35), (-4.50, 1.0, 0.0, 0.98, 1.22), (-3.80, 2.65, -0.05, 0.88, 1.05), (-2.35, 3.95, 0.0, 0.86, 0.98), (-0.45, 4.50, 0.04, 0.80, 0.92), (1.35, 4.32, 0.02, 0.84, 0.95), (3.05, 3.40, 0.0, 0.92, 1.02), (4.15, 1.95, 0.05, 0.96, 1.15), (4.60, 0.6, 0.05, 1.02, 1.30), (4.72, 0.0, 0.05, 1.06, 1.35)], 291, 150, 54, bahn=1.4)
    for i, (x, z, h, r) in enumerate(((-4.75, 0.55, 1.25, 0.85), (4.80, -0.45, 1.45, 0.82), (-4.95, -0.62, 0.85, 0.66), (4.85, 0.72, 0.80, 0.70))[:je(voll=4, pc=4, q=2, pcf=2, qf=0)]): a += felsstock(h, r, r * 0.9, 292 + i, 4, 7, y0=-0.05, bahn=1.2, nth=64, fein=0.6).t(x, 0, z)
    if nah():
        a += felsstock(5.50, 1.25, 0.62, 297, 2, 9, lambda t: 1 - 0.40 * t, 0.10, 0.03, 4.95, 1.3, nth=84, fein=0.6).t(0.15, 0, 0) + felsstock(4.95, 0.60, 0.5, 298, 2, 6, lambda t: 1 - 0.2 * t, 0.08, 0.03, 4.55, 1.2, nth=52, fein=0.5).t(-2.15, 0, 0.1)
        for i, (x, y, z, h) in enumerate(((0.05, 3.80, 0.05, 0.42), (-0.55, 3.82, -0.25, 0.26), (0.95, 3.68, 0.20, 0.34), (-1.55, 3.45, 0.15, 0.30), (1.75, 3.35, -0.2, 0.28), (0.45, 3.78, 0.35, 0.18))[:je(voll=6, pc=4, q=2)]): a += zapfen(h, h * 0.24, 300 + i, True, nr=20, ny=14, fein=0.7).t(x, y, z)
        a += grus(90, 1.0, 0.05, 306, 0.02, 0.5).t(-4.0, 0, 0.6) + grus(90, 1.0, 0.05, 307, 0.02, 0.5).t(4.0, 0, 0.5); gras(a, [(-3.75, 0, 1.15), (3.9, 0, 1.2)], 0.5, 308, 16, DUERR, 0.016)
        if S.art == 'voll': a += wehe(1.7, 1.4, 0.32, 309).t(-4.4, -0.02, 0.3) + wehe(1.6, 1.4, 0.30, 310).t(4.3, -0.02, 0.3)
    an_mass(a, (-5.64, -0.12, -1.52), (5.63, 5.64, 1.64)); tropf(a, (0.05, 3.35, 0.05), 1.65, 6, 2, 0.045)


@modell('Felssaeule', 'Große Felssäule', G, 'SG_Felssaeule', stufen=2, ao=1.6, misch=.3, note='32 Meter bis zur Decke, unten Felsstufen, oben Zapfen; Sand rieselt, Bernstein glimmt')
def felssaeule(a):
    pf = lambda t: np.interp(t * 32.4 - 0.4, [0, 2, 4, 6, 8, 10, 12, 16, 20, 22, 24, 26, 28, 30, 32], [4.55, 4.35, 4.1, 3.9, 3.7, 3.35, 3.0, 2.75, 2.95, 3.3, 3.95, 4.7, 5.5, 6.4, 7.6]) / 4.55; a += felsstock(32.0, 4.55, 4.45, 321, je(voll=25, pc=20, q=22), je(voll=10, pc=10, q=9, pcf=8), pf, 0.11, 0.045, -0.45, 2.6 * je(voll=1, pc=1.25, q=1.35, pcf=1.6), nth=120, rau=0.014, versatz=0.03, deckel=False, streck=0.06, fein=0.55 if S.art == 'pc' else 1)
    g = rng(322); L = [(5.0, 0.2, 9.0, 1.35), (4.6, 1.1, 6.2, 1.55), (5.1, 2.1, 3.6, 1.45), (4.7, 3.2, 7.4, 1.50), (5.2, 4.2, 2.6, 1.25), (4.9, 5.1, 5.0, 1.50), (6.1, 0.7, 1.6, 1.0), (6.2, 2.7, 1.3, 1.05), (6.0, 4.7, 1.5, 1.1), (6.1, 5.7, 1.9, 0.95)]
    for i, (r, w, h, k) in enumerate(L[:je(voll=10, pc=7, q=5, pcf=3, qf=3)]): a += felsstock(h, k, k * 0.95, 323 + i, max(3, int(h / je(voll=0.95, pc=1.35, q=1.5))), 7, y0=-0.4, bahn=2.0 * je(voll=1, pc=1.3, q=1.6, pcf=2), nth=84 if S.art == 'voll' else 60, fein=0.5).t(np.cos(w) * r, 0, np.sin(w) * r)
    for i in range(je(voll=22, pc=9, q=4, pcf=0)): w = i * 2.399963; q = 3.4 + 4.0 * ((i * 0.618) % 1); y = np.interp(q, [2.75, 3.3, 3.95, 4.7, 5.5, 6.4, 7.6], [18, 22, 24, 26, 28, 30, 32]) + 0.4; h = g.uniform(1.6, 3.8) * (1.0 - 0.05 * q); a += zapfen(h, h * 0.17, 340 + i, True, nr=26, ny=22, bahn=1.4 * je(voll=1, pc=1.5, q=2.5), fein=0.7 if S.art != 'pc' else 0.6).t(np.cos(w) * q, y, np.sin(w) * q)
    if nah():
        for k, (w, y, r) in enumerate(((1.15, 11.0, 3.35), (3.6, 7.0, 4.0), (5.5, 14.5, 2.95))[:je(voll=3, pc=2, q=1)]): d = A(np.cos(w), 0.55, np.sin(w)); bernstein_(a, (np.cos(w) * r * 0.93, y, np.sin(w) * r * 0.93), 0.55, 0.26, 1.35, 9, 370 + k, dreh_=achsen(d)[0])
        a += grus(120, 7.2, 0.12, 380, 0.05, 5.0); a += wehenkreis(4.6, 2.4, 0.9, 381)
        for i in range(3): p = (3.3, 22.0, (i - 1) * 0.35); a.teil(koerner(je(voll=30, pc=8, q=3), (0.14, 1.1, 0.14), 0.06, SANDF, 382 + i).t(*p), p, Motion('tropfen', bob=8.64, bob_c=3, smin=0.5, ph=i / 3))
    an_mass(a, (-7.59, -0.45, -7.75), (7.75, 32.2, 7.82))


# ------------------------------------------------------------------ Zapfen und Kristalle
def zapfengruppe(L, seed, haeng, **k): return sum((zapfen(h, r, seed + i, haeng, neig=(x * 0.05, z * 0.05), **k).t(x, 0.0, z) for i, (x, z, h, r) in enumerate(L)), M())


@modell('Tropfstein', 'Hängende Zapfen', G, 'SG_Tropfstein', stufen=2, boden=False, ao=0.5, note='Gerippte Zapfen mit Sinterfahnen, Tropfen fallen')
def tropfstein(a):
    L = [(0.10, 0.05, 4.05, 0.52), (-0.78, 0.35, 2.75, 0.44), (0.62, 0.72, 2.25, 0.40), (-0.35, -0.80, 2.55, 0.42), (0.68, -0.55, 1.65, 0.36), (-0.98, -0.45, 1.25, 0.30), (-0.15, 0.98, 1.35, 0.30), (0.98, 0.12, 0.95, 0.24), (-0.45, 0.02, 1.10, 0.20), (0.30, -1.05, 0.90, 0.22)]; a += zapfengruppe(L[:je(voll=10, pc=7, q=5, pcf=4, qf=3)], 401, True, nr=48, ny=44)
    pl = felsstock(0.62, 1.22, 1.20, 411, 2, 8, lambda t: 1 - 0.30 * t, 0.10, 0.04, -0.10, 1.1, nth=72, kuppe=0.12, sand=0.0, fein=0.6); pl.P = pl.P * [1, -1, 1] + [0, 0.28, 0]; pl.N = pl.N * [1, -1, 1]; pl.F = pl.F[:, ::-1]; pl.P[:, 1] = np.where(pl.P[:, 1] < -0.05, pl.P[:, 1] * 0.6, pl.P[:, 1]); a += pl
    if S.art == 'voll': g = rng(412); z = 22; w = g.uniform(0, TAU, z); r = np.sqrt(g.uniform(0, 1, z)) * 1.1; a += viele(zapfen(1.0, 0.055, 413, True, nr=9, ny=9), np.stack([np.cos(w) * r, 0 * w - 0.06, np.sin(w) * r], 1), None, np.stack([0 * w + 1, g.uniform(0.25, 0.9, z), 0 * w + 1], 1))
    an_mass(a, (-1.48, -4.16, -1.44), (1.18, 0.32, 1.48)); tropf(a, (0.21, -4.14, 0.04), 1.44, 6, 2, 0.040)


@modell('Stalagmit', 'Stehende Zapfen', G, 'SG_Stalagmit', stufen=2, ao=0.45, misch=.9, note='Tropfsteine auf Sinterstufen mit pulsierendem Bernstein')
def stalagmit(a):
    L = [(-0.05, -0.08, 2.95, 0.46), (-0.62, 0.32, 1.75, 0.36), (0.45, -0.55, 2.25, 0.38), (0.52, 0.42, 1.15, 0.30), (-0.45, -0.68, 1.35, 0.32), (0.02, 0.78, 0.80, 0.24), (-0.85, -0.25, 0.75, 0.20), (0.78, -0.10, 0.62, 0.18)]; a += zapfengruppe(L[:je(voll=8, pc=6, q=4, pcf=3, qf=2)], 421, False, nr=48, ny=40)
    if S.art != 'qf': a += felsstock(0.20, 1.0, 1.02, 431, 2, 8, lambda t: 1 - 0.25 * t, 0.10, 0.03, -0.25, 0.9, nth=70, fein=0.6)
    a += grus(36, 1.05, 0.03, 432, 0.16, 0.5); an_mass(a, (-1.08, -0.25, -1.16), (0.92, 3.04, 1.16)); bernstein_(a, (0.22, 0.16, 0.66), 0.20, 0.085, 0.46, 8, 433, 0.08, 4)
    if nah(): bernstein_(a, (-0.30, 0.16, 0.45), 0.10, 0.05, 0.24, 5, 434, 0.08, 4)


@modell('Bernstein', 'Bernsteinhort', G, 'SG_Bernstein', stufen=2, ao=0.25, note='Leuchtende Kristallsäulen auf Fels, der Kern pulsiert, Funken steigen auf')
def bernstein(a):
    a += felsstock(0.16, 0.66, 0.64, 441, 3, 8, lambda t: 1 - 0.20 * t, 0.12, 0.05, -0.21, 0.7, nth=70, fein=0.6); L = gruppe_kr(je(voll=30, pc=14, q=8, pcf=6, qf=4), 0.52, 0.155, 1.15, 442, 0.85, 0.9); a += druse(L[1:], 443).t(0, 0.10, 0); a.teil(spitzkristall(0.21, 1.72, 444).r(0, 0, -3).t(-0.02, 0.10, 0) + (spitzkristall(0.13, 1.15, 445).r(8, 0, 9).t(-0.12, 0.10, 0.10) if S.art != 'qf' else M()), (0, 0.5, 0), pulst(0.05, 4)); a += grus(24, 0.78, 0.03, 446, 0.0, 0.5); an_mass(a, (-0.82, -0.21, -0.80), (0.655, 1.88, 0.79)); g = rng(447)
    for i in range(3 if nah() else 0): w = i * 2.1; p = (0.42 * np.cos(w), 0.55, 0.42 * np.sin(w)); a.teil(viele(kristall(0.013, 0.03, 4, 'sonne', '#ffe08a'), g.uniform(-0.22, 0.22, (je(voll=6, pc=3, q=1), 3)) + p), p, Motion('funken', bob=0.6, bob_c=3, ph=i / 3))


@modell('Deckenzapfen', 'Große Deckenzapfen', G, 'SZ_Deckenzapfen', stufen=2, boden=False, ao=0.8, note='Bis sieben Meter lange Zapfen, Tropfen fallen')
def deckenzapfen(a):
    L = [(0.25, 0.10, 6.8, 0.78), (-0.95, 0.45, 5.0, 0.66), (0.85, 0.95, 4.1, 0.60), (-0.35, -1.0, 4.6, 0.62), (1.10, -0.65, 3.1, 0.52), (-1.30, -0.50, 2.4, 0.46), (-0.20, 1.30, 2.6, 0.46), (1.45, 0.25, 1.7, 0.36), (-0.55, 0.05, 2.0, 0.34)]; a += zapfengruppe(L[:je(voll=9, pc=6, q=5, pcf=4, qf=3)], 451, True, nr=48, ny=56, bahn=1.5)
    if S.art == 'voll': g = rng(461); z = 26; w = g.uniform(0, TAU, z); r = np.sqrt(g.uniform(0, 1, z)) * 1.6; a += viele(zapfen(1.0, 0.075, 462, True, nr=9, ny=10), np.stack([np.cos(w) * r, 0 * w, np.sin(w) * r], 1), None, np.stack([0 * w + 1, g.uniform(0.3, 1.5, z), 0 * w + 1], 1))
    if nah(): pl = felsstock(0.60, 1.66, 1.60, 463, 2, 9, lambda t: 1 - 0.25 * t, 0.10, 0.04, -0.05, 1.5, nth=80, sand=0.0, fein=0.6); pl.P = pl.P * [1, -1, 1] + [0, 0.05, 0]; pl.N = pl.N * [1, -1, 1]; pl.F = pl.F[:, ::-1]; a += pl
    an_mass(a, (-1.981, -6.976, -1.89), (1.981, 0.111, 1.89)); tropf(a, (0.55, -6.95, 0.12), 2.4, 4, 1, 0.06) if S.art in ('voll', 'pc') else None


@modell('Glutader', 'Glutader', G, 'SZ_Glutader', stufen=2, boden=False, ao=0.4, note='Aufgerissene Felskruste, darin fließt glühender Bernstein; Verzweigungen pulsieren')
def glutader(a):
    def grat(L, seed, n):
        L = np.asarray(L, float); g = rng(seed); sp = spline(L, 8); ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp[:, :2], axis=0), axis=1))]; n = max(2, int(n)); t = np.linspace(0, 1, n + 1); Q = np.stack([np.interp(t * ss[-1], ss, sp[:, j]) for j in range(3)], 1); C_ = np.c_[Q[:, 0], 0 * t, Q[:, 1]]; T = norm(np.gradient(C_, axis=0)); B = np.cross(T, A(0, 1, 0)); br = Q[:, 2]; za = lambda s, f: 1 + f * (rauschen(np.c_[t * ss[-1], 0 * t + 3 * s, 0 * t], 1.7, seed + s, 3) if S.art == 'voll' else g.uniform(-0.6, 0.6, n + 1)); out = M(); gl = M()
        for s in (-1, 1):
            z1, z2 = za(1 + s, 0.55), za(5 + s, 0.45); prof = [(0.20 * z1, 0.10), (0.24 * z1, 0.34 * z2), (0.36 * z1, 0.42 * z2), (0.62 * z2, 0.24 * z1), (0.80 * z1, 0.20 * z2), (1.15 * z2, -0.30), (1.25 * z2, -0.8)] if S.art == 'voll' else [(0.20 * z1, 0.08), (0.30 * z1, 0.40 * z2), (0.72 * z2, 0.20 * z1), (1.20 * z2, -0.7)] if S.art == 'pc' else [(0.20 * z1, 0.08), (0.32 * z1, 0.40 * z2), (1.20 * z2, -0.6)]
            PP = np.stack([C_ + B * (s * x * br)[:, None] + A(0, 1, 0) * (y * np.minimum(br, 1.3) * np.ones(n + 1))[:, None] for x, y in prof], 1)
            if S.art == 'voll': PP = PP + (rauschen(PP.reshape(-1, 3), 3.0, seed + 11, 3).reshape(PP.shape[:2]) * 0.07)[..., None] * A(0.3, 1, 0.3)
            k = PP.shape[1]; p = PP.reshape(-1, 3); F = bau._gitter(n + 1, k); h = np.tile(np.interp(np.arange(k), [0, 1, 2, k - 1], [1.4, 0.7, 0.2, -0.3]), n + 1); no = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]])[:, 1].sum(); F = F if no > 0 else F[:, ::-1]; m = felsnetz(p, F, 1.1, seed, DUNKEL, h, 0.0, 30, oben=None, dunkel=0.9); q = np.linalg.norm(m.P - np.stack([np.interp(m.P[:, 0], *(lambda i: (C_[i, 0], C_[i, j]))(np.argsort(C_[:, 0]))) for j in range(3)], 1), axis=1)[:, None]; m.C = np.clip(m.C * (1 + np.exp(-q / 0.22) * (lin('#ff9a3a') * 3.2 - 0.3)), 0, 1); out = out + m
        w = np.linspace(-1, 1, je(voll=7, pc=5, q=3, pcf=3, qf=3)); PP = C_[:, None] + B[:, None] * (w[None] * (0.36 if nah() else 0.55) * br[:, None])[..., None] + A(0, 1, 0) * ((0.16 + 0.44 * (1 - w[None] ** 2)) * np.minimum(br, 1.3)[:, None] + 0.03 * np.sin(t[:, None] * 60 + w[None] * 2) * (S.art == 'voll'))[..., None]; p = PP.reshape(-1, 3); F = bau._gitter(n + 1, len(w)); N = normalen(p, F)
        if N[:, 1].sum() < 0: F = F[:, ::-1]; N = -N
        hz = np.tile(1 - np.abs(w) * 0.75, n + 1) * (0.8 + 0.2 * np.sin(np.repeat(t, len(w)) * 40 + seed)); return out, M(p, N, uv('weiss', p[:, 0], p[:, 2]), rampe(['#8a1c00', '#ff5a0c', '#ffa634'], hz), None, F).stoff('sonne')
    H = [(-15.3, -1.6, 0.75), (-12.2, -0.4, 0.95), (-9.0, -1.9, 0.85), (-5.6, -0.6, 1.05), (-2.4, -1.4, 0.95), (1.2, 0.5, 1.10), (4.6, -0.3, 0.95), (8.0, 1.2, 0.90), (13.2, 0.4, 0.70)]; V = [([(-9.0, -1.8, 0.75), (-8.0, 0.2, 0.55), (-6.6, 1.4, 0.40), (-5.4, 2.7, 0.22)], 24), ([(1.2, 0.4, 0.75), (2.2, -1.6, 0.50), (2.0, -3.0, 0.34), (3.0, -3.6, 0.2)], 24), ([(-12.2, -0.5, 0.6), (-13.2, 1.0, 0.4), (-13.0, 2.2, 0.22)], 16), ([(4.6, -0.2, 0.7), (5.4, 1.4, 0.5), (5.0, 2.8, 0.25)], 18), ([(8.0, 1.1, 0.6), (9.4, -0.6, 0.42), (9.6, -2.0, 0.22)], 18), ([(-5.6, -0.7, 0.6), (-5.0, -2.4, 0.4), (-5.8, -3.6, 0.22)], 18)]
    r, g1 = grat(H, 471, je(voll=170, pc=34, q=18, pcf=12, qf=8)); a += r; g2 = M()
    for i, (L, n) in enumerate(V[:je(voll=6, pc=6, q=3, pcf=0)]): r, q = grat(L, 472 + i, n * je(voll=1.4, pc=0.25, q=0.16)); a += r; g2 = g2 + q
    a.teil(g1, (0, 0, 0), pulst(0.012, 3, sy=6)); a.teil(g2, (0, 0, 0), pulst(0.012, 4, sy=7, ph=0.4)) if len(g2.P) else None; an_mass(a, (-15.471, -0.8, -3.803), (13.421, 0.56, 3.119))
    if S.art in ('voll', 'pc'): a += viele(brocken_(1.0, 480, DUNKEL, 0.6, ab=2) if S.art == 'voll' else kristall(1.0, 1.2, 5, 'atlas', DUNKEL), (lambda g, z: np.stack([g.uniform(-14, 12, z), 0 * g.uniform(0, 1, z) - 0.05, g.uniform(-3, 2.6, z)], 1))(rng(481), je(voll=60, pc=12)), None, rng(482).uniform(0.08, 0.22, je(voll=60, pc=12)))


@modell('Sternenhimmel', 'Sternenhimmel', G, 'SZ_Sternenhimmel', stufen=2, boden=False, ao=0.0, note='Goldene Sterne und Sternbilder an der Höhlendecke, funkeln gruppenweise')
def sternenhimmel(a):
    g = rng(491); n = je(voll=190, pc=110, q=60, pcf=34, qf=20); w = np.arange(n) * 2.399963; r = 11.2 * np.sqrt((np.arange(n) + 0.5) / n); P = np.stack([np.cos(w) * r, g.uniform(0.0, 0.9, n) * (1 - (r / 14) ** 2), np.sin(w) * r], 1) + g.normal(0, 0.25, (n, 3)) * [1, 0, 1]; s = 0.055 + 0.13 * g.uniform(0, 1, n) ** 3; s *= je(voll=1, pc=1.1, q=1.35, pcf=1.7, qf=2.1)
    def st(z, inn=0.40):   # flacher Stern, leuchtet nach +y
        k = 2 * z; v = np.arange(k) * TAU / k; q = np.where(np.arange(k) % 2 == 0, 1.0, inn); R = np.stack([np.cos(v) * q, 0 * v, np.sin(v) * q], 1); T = []
        for i in range(k): T += [(R[i], A(0, 0.28, 0), R[(i + 1) % k])]
        X = np.array(T).reshape(-1, 3); f = np.arange(len(X)).reshape(-1, 3); no = norm(np.cross(X[1::3] - X[0::3], X[2::3] - X[0::3])); 
        if no[:, 1].sum() < 0: f = f[:, ::-1]; no = -no
        m = M(X, np.repeat(no, 3, 0), uv('weiss', X[:, 0], X[:, 2]), None, None, f); m.C = rampe(['#ff9a2c', '#fff2b8'], X[:, 1] / 0.28); return m.stoff('sonne')
    gross = st(je(voll=5, pc=5, q=4, pcf=4, qf=3)); klein = st(4 if nah() and S.art != 'q' else 3, 0.35)
    for k in range(je(voll=5, pc=4, q=3, pcf=2, qf=1)):
        i = np.arange(k, n, je(voll=5, pc=4, q=3, pcf=2, qf=1)); b = s[i] > 0.10 * je(voll=1, pc=1.1, q=1.35, pcf=1.7, qf=2.1); m = viele(gross, P[i[b]], achsen(g.normal(0, 0.12, (b.sum(), 3)) + [0, 1, 0], g.uniform(0, 6, b.sum())), s[i[b]] * 1.7) + viele(klein, P[i[~b]], None, s[i[~b]]); a.teil(m, (0, 0.3, 0), pulst(0.010, 4 + k, sy=14, ph=k * 0.23))
    if S.art in ('voll', 'pc'):   # Sternbilder: feine Goldlinien zwischen hellen Sternen
        B = [[(-6, 2), (-5, 3.4), (-3.6, 3.2), (-3.0, 4.6), (-1.6, 5.4), (-2.4, 6.8)], [(3.0, -5.6), (4.4, -4.8), (5.8, -5.4), (5.2, -6.9), (3.6, -7.0), (3.0, -5.6)], [(5.0, 3.0), (6.4, 4.2), (7.6, 3.6), (6.4, 4.2), (6.0, 6.0), (4.6, 6.8)], [(-7.0, -3.6), (-5.6, -4.8), (-4.0, -4.4), (-3.2, -5.8), (-4.4, -7.2)]]; m = M()
        for L in B:
            q = [A(x, 0.35, z) for x, z in L]
            for p, e in zip(q[:-1], q[1:]): d = norm(e - p); m = m + rohr([p + d * 0.3, e - d * 0.3], 0.014, 3, 'weiss', '#ffc860', zu=False)
            m = m + viele(st(6), q, None, 0.26)
        a.teil(m.stoff('sonne'), (0, 0.35, 0), pulst(0.008, 2, sy=10))


@modell('Lichtschacht', 'Lichtschacht', G, 'SG_Lichtschacht', stufen=2, ao=0.0, note='Sonnenstrahlen durch ein Loch in der Decke, Staub glitzert im Licht')
def lichtschacht(a):
    def kegel(r0, r1, h0, h1, n, seed, c, falt=0.05, innen=False):
        n = max(5, int(n)); th = np.linspace(0, TAU, n + 1); f = 1 + falt * np.sin(5 * th + seed) + falt * 0.7 * np.sin(9 * th + 2 * seed); ys = np.linspace(0, 1, je(voll=9, pc=4, q=2)); R = r0 + (r1 - r0) * ys; P = np.stack([np.stack([np.cos(th) * f * r, 0 * th + h0 + (h1 - h0) * y, np.sin(th) * f * r], 1) for r, y in zip(R, ys)], 1).reshape(-1, 3); F = bau._gitter(n + 1, len(ys)); N = norm(P * [1, 0, 1]); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        if (fn * N[F[:, 0]]).sum() < 0: F = F[:, ::-1]
        return M(P, N, uv('weiss', P[:, 0], P[:, 1]), lin(c) * np.interp(np.tile(ys, n + 1), [0, 0.5, 1], [0.30, 0.75, 1.0])[:, None], None, F).stoff('strahl')
    a += kegel(1.60, 1.02, 0.02, 14.0, je(voll=48, pc=18, q=10, pcf=7, qf=6), 1, '#ffe2a0', 0.03); g = rng(501)
    if nah():
        for i in range(2): m = sum((kegel(0.30 * q, 0.16 * q, 0.03, 13.9, je(voll=14, pc=7, q=5), i * 3 + j, '#ffd890', 0.12).t(np.cos(j * 2.1 + i) * 0.72 * (0.7 + 0.3 * i), 0, np.sin(j * 2.1 + i) * 0.72 * (0.7 + 0.3 * i)) for j, q in enumerate((1.0, 1.25, 0.8)[:je(voll=3, pc=2, q=1)])), M()); a.teil(m, (0, 0, 0), dreht(1 if i else -1))
        kr = felsrohr([(np.cos(w) * 1.36, 14.02, np.sin(w) * 1.36, 0.24, 0.24) for w in np.linspace(0, TAU, 9)], 502, 80, 20, 6, 3, 0.12, 0.10, 0.8, zu=(False, False)) if S.art in ('voll', 'pc') else M(); kr.P[:, 1] = np.clip(kr.P[:, 1], 13.76, 14.25); a += kr
        for i in range(6): w = i * TAU / 6; p = (np.cos(w) * 0.75, 1.0 + 1.3 * i, np.sin(w) * 0.75); a.teil(viele(kristall(0.016, 0.034, 4, 'sonne', '#fff0b0'), g.uniform(-0.5, 0.5, (je(voll=10, pc=4, q=2), 3)) * [1, 2.4, 1] + p), p, Motion('dampf', bob=2.88, bob_c=2, smax=1.0, ph=i / 6))
    if S.art in ('voll', 'pc'): a += sandflaeche(lambda u, v: np.stack([np.cos(u * TAU) * v * 1.45, 0.045 * (1 - v ** 2) + 0.008 * np.sin(9 * u * TAU + 8 * v) * v * (1 - v) * 4, np.sin(u * TAU) * v * 1.45], -1), je(voll=60, pc=16), je(voll=14, pc=4), 503, '#fff0c8')
    an_mass(a, (-1.71, -0.01, -1.71), (1.71, 14.25, 1.71))


# ------------------------------------------------------------------ Gebautes im Fels
@modell('Steinbloecke', 'Gestapelte Quader', G, 'SG_Steinbloecke', stufen=2, ao=0.5, note='Behauene Blöcke mit eingelassenen Zeichen, Seil und Steinmetzkeil; ein Skarabäus krabbelt')
def steinbloecke(a):
    L = [(-1.30, 0.50, -0.02, 1.24, 1.00, 1.36, -3, '#e8b48c', 'skarab'), (0.0, 0.50, 0.06, 1.20, 1.00, 1.36, 2, '#fff0d4', 'ankh'), (1.32, 0.50, 0.00, 1.22, 1.00, 1.36, 5, '#dca480', 'falke'), (-0.62, 1.54, 0.0, 1.22, 1.04, 1.30, 4, '#dca480', 'auge'), (0.66, 1.54, 0.05, 1.20, 1.04, 1.30, -4, '#fff0d4', 'was'), (0.05, 2.58, 0.0, 1.20, 1.00, 1.20, -8, '#eec09a', 'sonne')]; g = rng(511)
    for i, (x, y, z, w, h, t, d, c, zk) in enumerate(L):
        b = block(w, h, t, 512 + i, c, 0.05, je(voll=9, pc=3, q=0), 'stein', ohne='-y' if i < 3 else '', bahn=1.05, lf=S.art == 'q'); b = b + (inschrift(0.42, 0.76, 520 + i, 1, c, LAPIS if i % 2 else KARNEOL, 0.02, 0.12, spalten=True).t(0, 0, t / 2 + 0.004) if S.art == 'q' else M())
        if S.art in ('voll', 'pc'):
            f = t / 2; b = b + zeichen(zk, 0.50, 0.018, GOLD if i % 2 else LAPIS, *(('metall', 1.0) if i % 2 else ('email', 0.35)), mitte=True).t(0, 0, f + 0.002); tw = np.linspace(0, TAU, je(voll=41, pc=13)); rk = lack(TUERKIS); b = b + rohr([(0.29 * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** 0.55, 0.37 * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** 0.75, f + 0.006) for q in tw], 0.017, je(voll=6, pc=4), rk[0], TUERKIS, rk[1], zu=False)
        a += b.r(0, d, 0).t(x, y, z)
    if S.art in ('voll', 'pc'):
        a += rohr(spline([(0.68, 3.09, 0.62), (0.66, 3.02, 0.72), (0.70, 2.4, 0.74), (0.72, 2.09, 0.78), (0.90, 1.99, 0.86), (1.10, 1.4, 0.80), (1.06, 1.02, 0.84), (1.35, 1.0, 0.95), (1.38, 0.55, 0.92)], je(voll=8, pc=3)), 0.028, je(voll=9, pc=4), 'seil', '#e8c890'); a += rohr([(-0.30, 0, 0), (0.30, 0, 0)], 0.028, 8, 'eiche', '#b8824c').t(-0.25, 3.10, 0.25) + block(0.24, 0.12, 0.12, 530, '#d8c0a0', 0.02, 1).t(-0.52, 3.12, 0.25)
        a += sum((brocken_(s, 531 + i, '#f0d0b0', 0.6).r(0, 40 * i, 0).t(x, s * 0.5, z) for i, (x, z, s) in enumerate(((-0.75, 0.90, 0.12), (-0.45, 0.98, 0.07), (0.78, 0.93, 0.10), (1.75, 0.85, 0.08), (0.25, 0.95, 0.05)))), M())
    if S.art == 'voll': a += wehenring(1.90, 0.68, 0.20, 0.16, 536) + koerner(60, (0.5, 0.01, 0.4), 0.012, SANDH, 537).t(0.1, 3.09, 0)
    an_mass(a, (-1.96, 0, -0.84), (1.96, 3.16, 1.05))
    if nah(): a.teil(skarabaeus(0.17, TUERKIS).r(-90, 0, 0).t(-0.62, 2.10, 0.55), (-0.95, 2.10, 0.45), Motion('starr', osc=34, osc_c=2, axis=(0, 1, 0)))


@modell('Hoehlenwand', 'Höhlenwand', G, 'SG_Hoehlenwand', stufen=2, ao=0.9, misch=.3, note='Felspfeiler mit Absätzen; Bernsteinadern pulsieren in den Klüften')
def hoehlenwand(a):
    L = [(-4.55, -0.35, 8.3, 1.02, 1.30), (-3.05, -0.10, 7.2, 1.06, 1.35), (-1.55, -0.45, 8.5, 1.05, 1.35), (0.00, -0.05, 7.6, 1.05, 1.45), (1.55, -0.40, 6.4, 1.08, 1.35), (3.10, -0.05, 7.1, 1.05, 1.42), (4.65, -0.35, 5.6, 1.08, 1.32)]; g = rng(541)
    for i, (x, z, h, rx, rz) in enumerate(L): a += felsstock(h, rx, rz, 542 + i, je(voll=11, pc=9, q=9), je(voll=7, pc=7, q=6, pcf=5, qf=5), lambda t: 1 - 0.18 * t ** 2, 0.10, 0.045, -0.05, 2.0 * je(voll=1, pc=1.25, q=1.3, pcf=1.25), nth=48, fein=0.5 if S.art == 'pc' else 1, versatz=0.05).t(x, 0, z)
    for i, (x, z, h, r) in enumerate(((-3.85, 1.10, 2.3, 0.62), (-0.70, 1.22, 3.1, 0.58), (2.35, 1.15, 1.9, 0.62), (4.9, 0.95, 1.5, 0.55), (-2.3, 1.25, 1.1, 0.5))[:je(voll=5, pc=4, q=2, pcf=0)]): a += felsstock(h, r, r * 0.9, 550 + i, max(3, int(h * 1.5)), 6, y0=-0.05, bahn=1.4, nth=72, fein=0.5).t(x, 0, z)
    if nah(): a += block(9.4, 5.0, 0.5, 556, '#c08a68', 0.0, 0, 'schicht', bahn=2.0, ohne='-y', lf=True).t(0.05, 2.5, -1.10) + grus(je(voll=110, pc=60), 1.4, 0.06, 557, 0.03).s_(3.4, 1, 0.6).t(0, 0, 1.15); a += sum((zapfen(h, h * 0.22, 558 + i, nr=30, ny=22, fein=0.8 if S.art != 'pc' else 0.6, bahn=je(voll=None, pc=0.8, q=1.0)).t(x, 0, z) for i, (x, z, h) in enumerate(((-1.9, 1.62, 0.9), (1.25, 1.55, 0.75), (3.9, 1.5, 0.6), (0.4, 1.7, 0.42))[:je(voll=4, pc=3, q=1)])), M()); a += wehe(5.4, 0.9, 0.42, 562, nu=je(voll=90, pc=18, q=10)).t(0, -0.02, 1.15) if S.art != 'q' else M()
    an_mass(a, (-5.51, -0.05, -2.01), (5.76, 8.57, 2.00))
    for i, (x, y, z, k) in enumerate(((-3.80, 3.0, 0.92, 1.0), (-0.80, 4.3, 0.80, 1.2), (0.78, 2.2, 1.02, 0.9), (2.35, 3.6, 0.90, 1.1), (3.88, 1.9, 0.98, 0.8))[:je(voll=5, pc=4, q=3, pcf=2, qf=2)]): bernstein_(a, (x, y, z), 0.42 * k, 0.15 * k, 0.72 * k, 11, 565 + i, 0.03, 3, achsen((0.05, 0.45, 1))[0])


@modell('Tunnel', 'Tunnelportal', G, 'SG_Tunnel', stufen=2, ao=0.7, note='Portal mit Inschriften und Flügelsonne im Fels, zwei Feuerschalen flackern')
def tunnel(a):
    for s in (-1, 1):   # Fels links und rechts, Pfeiler mit Inschrift, Laibung
        a += felsstock(4.72 if s < 0 else 4.45, 1.42, 2.30, 571 + s, je(voll=8, pc=7, q=7), 8, lambda t: 1 - 0.05 * t ** 2, 0.08, 0.045, -0.05, 1.8 * je(voll=1, pc=1.25, q=1.5, pcf=2.4), nth=76, fein=0.55 if S.art == 'pc' else 1).t(s * 3.03, 0, -1.80)
        a += block(0.62, 4.02, 0.92, 575 + s, HELLS, 0.035, je(voll=8, pc=2, q=0), 'stein', ohne='-y', bahn=je(voll=1.3, pc=2.1, q=4.2, pcf=4.2, qf=4.2), lf=S.art == 'q').t(s * 1.82, 2.01, 0.28)
        a += block(1.15, 4.75, 0.50, 583 + s, '#d8a880', 0.0, 0, 'mauer', ohne='-y', bahn=je(voll=1.2, pc=1.2, q=4.8, pcf=4.8, qf=4.8)).t(s * 2.12, 2.375, -0.20)   # Rücklage: schließt den Spalt zwischen Pfeiler und Fels
        if S.art in ('voll', 'pc', 'q'): a += inschrift(0.40, 3.1, 577 + s, je(voll=7, pc=3, q=3), HELLS, LAPIS, 0.02, 0.10, spalten=True).t(s * 1.82, 2.15, 0.748)
        if S.art in ('voll', 'pc'): a += zier_(0.60, 0.10, 0.05, GOLD).t(s * 1.82, 0.42, 0.76) + zier_(0.60, 0.10, 0.05, TUERKIS).t(s * 1.82, 3.84, 0.76); a += tafel(4.0, 4.0, 'mauer', '#b88c68', 1.0).r(0, -s * 90, 0).t(s * 1.51, 0.02, -1.95)
        else: a += feld4((s * 1.51, 0, 0 if s < 0 else -4.0), (s * 1.51, 0, -4.0 if s < 0 else 0), (s * 1.51, 4.0, -4.0 if s < 0 else 0), (s * 1.51, 4.0, 0 if s < 0 else -4.0), 'mauer', '#8a6448', 4.1)
    a += block(4.46, 0.86, 1.06, 580, HELLS, 0.04, je(voll=10, pc=2, q=0), 'stein', ohne='', bahn=je(voll=1.1, pc=1.1, q=2.4, pcf=2.4, qf=2.4), lf=S.art == 'q').t(0, 4.44, 0.24); a += inschrift(4.0, 0.46, 581, je(voll=12, pc=5, q=5), HELLS, LAPIS, 0.02).t(0, 4.24, 0.778) if nah() else M()
    if S.art in ('voll', 'pc'): f = fluegelsonne(2.6, 0.50, 0.05, n=je(voll=8, pc=5), schlangen=S.art == 'voll'); a += sum((q for q in f if q is not None), M()).t(0, 4.68, 0.80)
    a += hohlkehle(4.46, 0.42, 0.20).t(0, 4.86, 0.77) if nah() else M()
    for i, (x, z, h, rx, rz) in enumerate(((-2.05, -1.98, 5.33, 2.45, 2.25), (1.95, -1.90, 5.12, 2.45, 2.10), (0.0, -2.25, 5.24, 1.9, 1.75))[:je(voll=3, pc=2, q=2, pcf=2, qf=2)]):   # Deckfels in Lagen über Laibung und Seiten
        a += felsstock(h, rx, rz, 588 + i, 3, je(voll=8, pc=8, q=7, pcf=6, qf=6), lambda t: 0.96 + 0.06 * np.sin(np.pi * t) - 0.08 * t ** 3, 0.09, 0.04, 3.98, 1.8 * je(voll=1, pc=1.25, q=1.3, pcf=1.5), kuppe=0.05, nth=100, versatz=0.02, streck=0.10, fuss=0.05, fein=0.55 if S.art == 'pc' else 1).t(x, 0, z)
    du = feld4((-1.52, 0.0, -3.95), (1.52, 0.0, -3.95), (1.52, 4.02, -3.95), (-1.52, 4.02, -3.95), 'weiss', '#140c0a', 5.0); a += du.stoff('farbe') if hasattr(du, 'stoff') else du; a += feld4((-1.52, 4.01, -3.95), (1.52, 4.01, -3.95), (1.52, 4.01, 0.0), (-1.52, 4.01, 0.0), 'mauer', '#7a5840', je(voll=1.3, pc=1.3, q=4.1, pcf=4.1, qf=4.1))
    if nah(): a += feld4((-1.52, 0.01, 0.75), (1.52, 0.01, 0.75), (1.52, 0.01, -3.95), (-1.52, 0.01, -3.95), 'mauer', '#c8a078', 1.3)
    if nah(): a += sum((wackerstein(s_, 585 + i, flach=0.62).t(x, 0, z) for i, (x, z, s_) in enumerate(((-4.05, 0.40, 0.50), (4.0, 0.25, 0.52), (-2.62, 0.62, 0.30), (2.66, 0.60, 0.26), (-4.2, -3.3, 0.45), (4.1, -3.2, 0.45))[:je(voll=6, pc=2, q=1)])), M())
    if S.art in ('voll', 'pc'): a += viele(brocken_(1.0, 592, '#ffffff', 0.65, ab=2) if S.art == 'voll' else kristall(1.0, 1.3, 5, 'atlas', '#ffffff'), *(lambda g, z: (np.stack([np.concatenate([g.uniform(-4.4, -1.7, z // 2), g.uniform(1.7, 4.3, z - z // 2)]), np.full(z, 0.02), g.uniform(0.70, 1.52, z)], 1), achsen(g.normal(0, 0.5, (z, 3)) + [0, 1, 0], g.uniform(0, 6, z)), g.uniform(0.025, 0.065, z), rampe(['#a06440', '#e8bc90', '#fff0dc'], g.uniform(0, 1, z))))(rng(592), je(voll=70, pc=12)))
    an_mass(a, (-4.72, -0.05, -4.37), (4.61, 5.35, 1.55))
    for s in (-1, 1):
        if S.art != 'qf': a += (staender(1.12, 0.30, 0.26, 593 + s, NACHTS, je(voll=8, pc=6, q=6, pcf=5, qf=5), ringe=S.art != 'q') + gefaess([(0, 0), (0.12, 0.02), (0.30, 0.12), (0.34, 0.22), (0.30, 0.22), (0.10, 0.12), (0, 0.10)] if S.art in ('voll', 'pc') else [(0, 0), (0.12, 0.02), (0.34, 0.22), (0, 0.14)], GOLD, 30, stoff='metall', g=1.0).t(0, 1.12, 0)).t(s * 3.3, 0, 1.15)
        if S.art == 'pc': a += dreh([(0.27, 0.20), (0.12, 0.25), (0, 0.26)], 9 / S.q, 'weiss', '#ff7a2c', laengs=False).stoff('gluehen').t(s * 3.3, 1.10, 1.15)
        feuer(a, (s * 3.3, 1.28, 1.15), 0.24, 0.62, 595 + s, S.art == 'voll', n=je(voll=8, pc=5, q=2, pcf=1, qf=1))


# ------------------------------------------------------------------ Knochen
def knochenstab(l, r, seed=1):
    """Röhrenknochen längs x mit Gelenkköpfen, Mitte im Ursprung."""
    if S.art not in ('voll', 'pc'): return rohr([(-l / 2, 0, 0), (-l * 0.3, 0, 0), (l * 0.3, 0, 0), (l / 2, 0, 0)], lambda t: r * (1.0 + 1.0 * (abs(t - 0.5) > 0.4)), je(q=5, pcf=4, qf=3) / S.q, 'knochen', KN)
    m = rohr(spline([(-l / 2, 0, 0), (0, 0.04 * l, 0), (l / 2, 0, 0)], je(voll=6, pc=3)), lambda t: r * (0.85 + 0.55 * abs(2 * t - 1) ** 3), je(voll=14, pc=6) / S.q, 'knochen', KN); k = kugel(1.0, je(voll=14, pc=6) / S.q, 'knochen', KN); return m + viele(k, [(s * l / 2, 0, z * r * 0.8) for s in (-1, 1) for z in (-1, 1)], None, np.tile([[r * 1.35, r * 1.25, r * 1.15]], (4, 1)))
def schaedel(a_, s=1.0, tri=(9000, 700, 160, 60, 40), horn=True, seed=1):
    """Gazellenschädel, Schnauze nach +z, Unterkante y = 0."""
    g = gruppe(0.05 * s); c = '#ffffff'
    g.kette('k', [(0, 0.27 * s, -0.16 * s, 0.150 * s), (0, 0.25 * s, 0.02 * s, 0.150 * s), (0, 0.18 * s, 0.22 * s, 0.092 * s), (0, 0.12 * s, 0.42 * s, 0.062 * s)], c, k=0.05 * s, sx=0.92)
    for q in (-1, 1): g.kette('k', [(q * 0.12 * s, 0.24 * s, -0.05 * s, 0.045 * s), (q * 0.145 * s, 0.17 * s, 0.10 * s, 0.032 * s), (q * 0.08 * s, 0.13 * s, 0.24 * s, 0.03 * s)], c, k=0.03 * s); g.ei('k', (q * 0.085 * s, 0.34 * s, -0.10 * s), 0.055 * s, c, k=0.03 * s); g.kette('k', [(q * 0.09 * s, 0.09 * s, -0.10 * s, 0.030 * s), (q * 0.075 * s, 0.045 * s, 0.08 * s, 0.032 * s), (q * 0.03 * s, 0.04 * s, 0.36 * s, 0.026 * s)], c, k=0.02 * s)
    for q in (-1, 1): g.ei('k', (q * 0.135 * s, 0.25 * s, 0.045 * s), (0.055 * s, 0.062 * s, 0.062 * s), c, k=0.012 * s, op=1); g.ei('k', (q * 0.024 * s, 0.155 * s, 0.445 * s), (0.016 * s, 0.026 * s, 0.05 * s), c, k=0.008 * s, op=1)
    def malen(P, N, C, Gl): d = np.minimum(np.linalg.norm(P - A(0.135, 0.25, 0.045) * s, axis=1), np.linalg.norm(P - A(-0.135, 0.25, 0.045) * s, axis=1)); n = np.linalg.norm((P - A(0, 0.155, 0.45) * s) * [1, 1, 0.6], axis=1); f = np.clip((d - 0.040 * s) / (0.035 * s), 0.10, 1) * np.clip(n / (0.05 * s), 0.15, 1); return lin(KN) * f[:, None] * (0.86 + 0.22 * np.clip(N[:, 1:2], 0, 1)), Gl
    m = bildwerk(g, (-0.24 * s, -0.02 * s, -0.36 * s), (0.24 * s, 0.46 * s, 0.52 * s), 0.013 * s, tri, 'knochen', 0.8, None, malen, 0.10, seed)
    if horn and S.art != 'qf': m = m + sum((rohr(spline([(q * 0.08 * s, 0.36 * s, -0.12 * s), (q * 0.15 * s, 0.56 * s, -0.24 * s), (q * 0.26 * s, 0.68 * s, -0.46 * s), (q * 0.22 * s, 0.84 * s, -0.64 * s)], je(voll=14, pc=4, q=2)), lambda t: s * (0.044 * (1 - t) ** 0.8 + 0.004) * (1 + 0.10 * np.sin(t * 90) * (S.art == 'voll') * (t < 0.7)), je(voll=14, pc=6, q=4, pcf=3) / S.q, 'knochen', '#a88a64') for q in (-1, 1)), M())
    if S.art == 'voll': z = 8; m = m + viele(block(0.014, 0.034, 0.020, 3, '#fff6e0', 0.004, 0, 'weiss'), [(q * (0.062 - 0.020 * i / z) * s, (0.085 - 0.002 * i) * s, (0.08 + 0.030 * i) * s) for q in (-1, 1) for i in range(z)], None, s)
    return m


@modell('Knochen', 'Knochenreste', G, 'SG_Knochen', stufen=2, ao=0.25, misch=1.0, note='Gazellenschädel mit Hörnern, Rippen und Türkise; ein Skarabäus kreist')
def knochen(a):
    a += schaedel(a, 0.92, je(voll=1, pc=1, q=1) * np.array((9000, 640, 150, 60, 40)), S.art in ('voll', 'pc', 'q')).r(-6, 24, 8).t(-0.02, -0.02, 0.0); g = rng(601)
    for i, (x, z, w, l, r) in enumerate(((-0.42, 0.42, 35, 0.62, 0.032), (0.55, 0.28, -28, 0.60, 0.034), (0.42, -0.48, 40, 0.70, 0.032), (-0.50, -0.38, -62, 0.52, 0.028), (0.12, 0.60, 82, 0.36, 0.024))[:je(voll=5, pc=5, q=4, pcf=3, qf=2)]): a += knochenstab(l, r, 602 + i).r(0, w, g.uniform(-5, 5)).t(x, 0.045, z)
    if S.art in ('voll', 'pc'):
        for i in range(je(voll=5, pc=3)): a += rohr(spline([(0, 0.0, 0), (0.06, 0.20, 0.02), (0.22, 0.32, 0.03), (0.40, 0.24, 0.02), (0.46, 0.05, 0)], je(voll=6, pc=2)), lambda t: 0.017 * (1 - 0.5 * t), je(voll=9, pc=4) / S.q, 'knochen', KN).r(0, 180 + 6 * i, 0).t(-0.22 - 0.02 * i, 0.0, -0.62 + 0.13 * i)
        a += viele(kugel(1.0, je(voll=10, pc=5) / S.q, 'knochen', KN), np.array([(0.30 + 0.085 * i, 0.04, -0.10 - 0.05 * i) for i in range(6)]), None, np.tile([[0.042, 0.036, 0.052]], (6, 1))); a += grus(30, 0.85, 0.018, 608, 0.008, 0.2) + (wehenkreis(0.18, 0.55, 0.09, 609) if S.art == 'voll' else M())
        for i, (x, z) in enumerate(((0.30, 0.42), (-0.62, 0.02))): a += edelstein(0.05, TUERKIS).r(-78, 30 * i, 0).t(x, 0.035, z)
    an_mass(a, (-0.78, -0.02, -0.93), (0.90, 0.56, 0.75)); a.teil(skarabaeus(0.12, TUERKIS).r(-90, 0, 0).r(0, 180, 0).t(0.66, 0.02, 0), (0, 0, 0), dreht(-2)) if nah() else None


@modell('Riesengerippe', 'Riesengerippe', G, 'SG_Riesengerippe', stufen=2, ao=0.9, misch=.7, note='Skelett eines Sandwurms: Schädel mit Horn, Wirbel mit Dornen, Rippen im Sand; Sand rieselt, in den Augen glimmt es')
def riesengerippe(a):
    S_ = spline(np.array([(-8.1, 1.75, -0.30), (-6.5, 2.15, -0.55), (-4.0, 2.75, -0.30), (-1.0, 3.05, 0.35), (2.0, 2.75, 0.60), (4.8, 1.95, 0.35), (7.0, 1.05, -0.15), (8.8, 0.45, -0.30), (10.2, 0.12, 0.05)], float), 10); ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S_, axis=0), axis=1))]; n = je(voll=30, pc=20, q=12, pcf=6, qf=4); tt = np.linspace(0, 1, 201); gk = np.interp(tt, [0, 0.25, 0.6, 0.85, 1], [0.80, 1.0, 0.95, 0.6, 0.30]); kum = np.r_[0, np.cumsum(2 / (gk[1:] + gk[:-1]))]; kum /= kum[-1]; t = np.interp((np.arange(n) + 0.5) / n, kum, tt); at = lambda q: np.stack([np.interp(q * ss[-1], ss, S_[:, j]) for j in range(3)], -1); P = at(t); T = norm(at(np.minimum(1, t + 0.01)) - at(np.maximum(0, t - 0.01))); gr = np.interp(t, [0, 0.25, 0.6, 0.85, 1], [0.80, 1.0, 0.95, 0.6, 0.30]); B = norm(np.cross(T, A(0, 1, 0))); O = np.cross(B, T); X = np.stack([T, O, B], -1)
    if S.art in ('voll', 'pc'):   # Wirbel: Körper, Dorn, Querfortsätze
        k = je(voll=18, pc=6); w = dreh([(0, -0.27), (0.25, -0.27), (0.19, -0.10), (0.19, 0.10), (0.25, 0.27), (0, 0.27)] if S.art == 'voll' else [(0.24, -0.27), (0.18, 0), (0.24, 0.27)], k / S.q, 'knochen', KN, hart=40).r(0, 0, 90); w = w + rohr(spline([(0.0, 0.10, 0), (0.06, 0.55, 0), (0.24, 1.05, 0)], je(voll=5, pc=2)), lambda q: 0.105 - 0.07 * q, quer=recht2d(1.7, 0.7) if S.art != 'voll' else np.stack([1.6 * np.cos(np.linspace(0, TAU, 11)[:-1]), 0.6 * np.sin(np.linspace(0, TAU, 11)[:-1])], 1), stoff='knochen', c=KN) + sum((rohr([(0, 0.08, q * 0.12), (0.04, 0.16, q * 0.42), (0.10, 0.10, q * 0.62)], lambda q_: 0.085 - 0.045 * q_, je(voll=9, pc=4) / S.q, 'knochen', KN) for q in (-1, 1)), M()); a += viele(w, P, X, np.stack([np.gradient(t) * ss[-1] * 0.86 / 0.54, gr, gr], 1))
    else: a += rohr(P, lambda q: 0.24 * np.interp(q, [0, 0.6, 1], [0.8, 0.95, 0.3]), je(q=5, pcf=4, qf=3) / S.q, 'knochen', KN); d = rohr([(0, 0.1, 0), (0.2, 1.0, 0)], lambda q: 0.13 - 0.09 * q, quer=np.array([(1.3, 0), (-0.7, 0.6), (-0.7, -0.6)]), stoff='knochen', c=KN, zu=False); a += viele(d, P, X, gr)
    nr = je(voll=17, pc=13, q=8, pcf=6, qf=5); g = rng(621)
    for i, q in enumerate(np.linspace(0.09, 0.70, nr)):
        p = at(q); f = np.interp(q, [0.09, 0.3, 0.55, 0.70], [0.72, 1.0, 0.92, 0.55]); wd = 2.45 * f; te = norm(at(q + 0.01) - at(q - 0.01)); se = norm(np.cross(te, A(0, 1, 0)))
        for s in (-1, 1):
            if S.art == 'voll' and i in (5, 11) and s > 0: ab = 0.62
            else: ab = 1.0
            L = np.array([p + se * s * 0.15, p + se * s * wd * 0.55 + A(0.12, 0.22, 0), p + se * s * wd * 0.98 + A(0.28, -p[1] * 0.30, 0), p + se * s * wd * 0.92 + A(0.38, -p[1] * 0.72, 0), p * [1, 0, 1] + se * s * wd * 0.62 + A(0.42, -0.14, 0)]); L = spline(L, je(voll=8, pc=3, q=1)) if nah() else L[[0, 2, 4]]; L = L[:max(3, int(len(L) * ab))]; b = 0.115 * f * je(voll=1, pc=1.05, q=1.15, pcf=1.35, qf=1.6); qv = np.stack([1.25 * np.cos(np.linspace(0, TAU, 13)[:-1]), 0.72 * np.sin(np.linspace(0, TAU, 13)[:-1])], 1) if S.art == 'voll' else None
            a += rohr(L, lambda u: b * (1.15 - 0.35 * u + 0.35 * np.exp(-u / 0.06)), quer=qv, stoff='knochen', c=KN) if qv is not None else rohr(L, lambda u: b * (1.1 - 0.35 * u), je(pc=4, q=3, pcf=3, qf=3) / S.q, 'knochen', KN, zu=False)
    # Schädel: SDF, Schnauze nach −x
    g_ = gruppe(0.22); c = '#ffffff'; g_.kette('k', [(-7.75, 1.75, -0.30, 0.62), (-8.55, 1.75, -0.30, 0.80), (-9.35, 1.42, -0.28, 0.56), (-10.15, 1.08, -0.26, 0.36)], c, k=0.25)
    for s in (-1, 1): g_.kette('k', [(-8.0, 1.75, -0.3 + s * 0.62, 0.20), (-8.75, 1.60, -0.3 + s * 0.78, 0.17), (-9.6, 1.12, -0.28 + s * 0.42, 0.15)], c, k=0.12); g_.kette('k', [(-7.8, 1.15, -0.3 + s * 0.60, 0.20), (-8.7, 0.42, -0.3 + s * 0.60, 0.20), (-9.7, 0.30, -0.28 + s * 0.34, 0.16), (-10.35, 0.42, -0.26 + s * 0.08, 0.13)], c, k=0.10); g_.ei('k', (-8.80, 1.95, -0.3 + s * 0.72), (0.34, 0.27, 0.30), c, k=0.06, op=1); g_.ei('k', (-10.30, 1.24, -0.26 + s * 0.15), (0.17, 0.10, 0.08), c, k=0.04, op=1)
    def malen(P_, N, C, Gl): d = np.minimum(*(np.linalg.norm((P_ - A(-8.80, 1.95, -0.3 + s * 0.72)) / A(0.34, 0.27, 0.30), axis=1) for s in (-1, 1))); return lin(KN) * np.clip((d - 0.7) / 0.5, 0.14, 1)[:, None] * (0.84 + 0.22 * np.clip(N[:, 1:2], 0, 1)), Gl
    a += bildwerk(g_, (-10.8, 0.0, -1.5), (-7.0, 2.8, 0.9), 0.052, (15000, 1000, 290, 90, 60), 'knochen', 0.7, None, malen, 0.12, 622)
    a += rohr(spline([(-8.9, 2.45, -0.30), (-8.3, 3.05, -0.30), (-7.0, 3.62, -0.45), (-5.4, 3.80, -0.75), (-4.2, 3.62, -1.00)], je(voll=16, pc=5, q=2)), lambda q: (0.24 * (1 - q) ** 0.85 + 0.015) * (1 + 0.07 * np.sin(q * 110) * (S.art == 'voll')), je(voll=18, pc=7, q=4, pcf=4, qf=3) / S.q, 'knochen', '#b08a5c')
    if nah():
        z = je(voll=11, pc=7, q=4); zP, zD, zs = [], [], []
        for s in (-1, 1):
            for i in range(z): u = i / z; zP += [(-10.15 + 1.5 * u, 0.86 + 0.42 * u, -0.27 + s * (0.20 + 0.45 * u)), (-10.25 + 1.5 * u, 0.50 - 0.0 * u, -0.27 + s * (0.12 + 0.44 * u))]; zD += [(0.15, -1, 0), (0.15, 1, 0)]; zs += [0.34 - 0.14 * u, 0.28 - 0.10 * u]
        a += viele(dreh(spline([(0, 0), (0.17, 0), (0.10, 0.5), (0, 1.0)], 2) if S.art == 'voll' else [(0.17, 0), (0, 1.0)], je(voll=9, pc=4, q=3) / S.q, 'weiss', '#fff4d8', 0.3, hart=60), zP, achsen(zD), zs)
        for s in (-1, 1): a.teil(kristall(0.10, 0.26, je(voll=8, pc=6, q=4), 'sonne', '#ffb040').t(-8.72, 1.94, -0.3 + s * 0.52), (-8.72, 1.94, -0.3 + s * 0.52), pulst(0.18, 3, ph=0.1))
    W = [(-2.6, -1.35, 7.6, 3.95, 0.50), (2.2, 1.45, 7.9, 3.85, 0.52), (-8.6, 0.1, 2.05, 2.3, 0.42), (7.7, -0.3, 2.60, 2.0, 0.50)]
    for i, (x, z, lx, lz, h) in enumerate(W[:je(voll=4, pc=4, q=3, pcf=2, qf=2)]): a += wehe(lx, lz, h, 630 + i, nu=je(voll=70, pc=14, q=8, pcf=6, qf=5), nv=je(voll=36, pc=7, q=4, pcf=3, qf=2)).t(x, -0.04, z)
    a += grus(130, 1.0, 0.07, 636, 0.03).s_(8.5, 1, 4.6) if S.art == 'voll' else M()
    for i, (x, z) in enumerate(((-3.7, 1.75), (-0.5, 2.5), (2.7, 2.6)) if nah() else ()): p = (x, 2.45, z); a.teil(koerner(je(voll=20, pc=5, q=2), (0.06, 0.40, 0.06), 0.035, SANDF, 637 + i).t(*p), p, Motion('tropfen', bob=1.2, bob_c=6, smin=0.6, ph=i / 3))
    an_mass(a, (-10.66, -0.10, -5.36), (10.33, 3.81, 5.36))
