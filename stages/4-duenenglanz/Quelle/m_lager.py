"""Karawanenlager: Zelt, Feuer, Krüge, Teppich, Kisten, Brunnen, Karren, Marktstand, Laterne und das Kamel."""
from wueste import *
from wueste import _netz
from dach import balken
import wueste as _w
def seg(voll, pc, q=None, pcf=None, qf=None): return _w.seg(voll, pc, max(3, int(pc * 0.55 + 0.5)) if q is None else q, pcf or max(3, (q or pc) - 1), qf or 3)
from m_natur import zier_, viele, achsen, wackerstein, koerner, felsstock, an_mass, pad, rein
G = 'Karawanenlager'
HOLZ, HOLZD, HOLZH = '#b0703c', '#7a4826', '#d49a5c'; LEIN = '#f6e8c8'; WEIN = '#8e1a30'; ROTT = '#e0304a'; TUER = '#18a89c'; MESS = GOLD
KORDEL = '#e6c07a'


# ------------------------------------------------------------------ Bauteile
def brett(p, q, b, d, c=HOLZ, n=(0, 0, 1), f=0.006, **k): return balken(p, q, b, d, c, n, f if S.art in ('voll', 'pc') else 0.0, **k)
def bahn(fn, nx, ny, c, aus=(0, 0, 1), beid=True, stoff='samt', g=0.0, innen=0.80):
    """Stoffbahn aus fn(u, v), beidseitig."""
    u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing='ij'); m = _netz(np.asarray(fn(u, v), float), stoff, c, g, None, 1.0, aus); return m + M(m.P, -m.N, m.U, m.C * innen, m.G, m.F[:, ::-1]) if beid else m
def streifenbahn(fn, farben, nx, ny, aus=(0, 1, 0), beid=True): k = len(farben); return sum((bahn(lambda u, v, i=i: fn((i + u) / k, v), nx, ny, c, aus, beid) for i, c in enumerate(farben)), M())
def seil(L, r=0.012, c=KORDEL, n=None): return rohr(spline(np.asarray(L, float), je(voll=6, pc=2, q=1)), r, je(voll=7, pc=4, q=3, pcf=3, qf=3) / S.q, 'seil', c, zu=False)
def quaste(p, l=0.12, c=KARNEOL, r=0.02):
    m = kugel(r, seg(10, 5, 4), 'metall', GOLD, 1.0).t(*p); p = A(*p)
    if S.art == 'voll': w = np.arange(14) * 2.4; q = np.sqrt((np.arange(14) + 0.5) / 14) * r; return m + sum((rohr([p + A(np.cos(v) * k * 0.6, -r * 0.6, np.sin(v) * k * 0.6), p + A(np.cos(v) * k * 1.5, -l, np.sin(v) * k * 1.5)], 0.0045, 4, 'samt', c) for v, k in zip(w, q)), M())
    return m + dreh([(r * 1.4, -l), (r * 0.5, -r * 0.5)], seg(8, 5, 3), 'samt', c, laengs=False).t(*p)
def nagel(P, r=0.014, n=(0, 0, 1), c=GOLD): return viele(kugel(r, seg(9, 5, 4), 'metall', c, 1.0).s_(1, 0.6, 1), P, np.repeat(achsen(n), len(P), 0)) if S.art in ('voll', 'pc') else M()
def pfosten(p, h, r, c=HOLZ, baender=True, neig=(0, 0)):
    """Runder Pfosten mit bemalten Ringen und Knauf."""
    q = A(*p) + A(neig[0], h, neig[1]); m = rohr([p, A(*p) * 0.5 + q * 0.5, q] if S.art in ('voll', 'pc') else [p, q], lambda t: r * (1.05 - 0.18 * t), seg(16, 7, 5, 4, 4), 'eiche', c)
    if baender and nah():
        for t, f, b in ((0.10, LAPIS, 0.09), (0.16, GOLD, 0.02), (0.62, KARNEOL, 0.06), (0.665, GOLD, 0.02), (0.90, LAPIS, 0.08), (0.95, GOLD, 0.025))[slice(None) if S.art == 'voll' else slice(0, 5, 2) if S.art == 'pc' else slice(0, 5, 4)]: e = A(*p) + (q - A(*p)) * t; st, g = lack(f); m = m + dreh([(r * 1.10, -b / 2), (r * 1.16, 0), (r * 1.10, b / 2)], seg(18, 7, 5), st, f, g, laengs=False).t(*e)
    return m + kugel(r * 1.35, seg(14, 6, 4), 'metall', GOLD, 1.0).t(*q) if not fern() else m
def topf(prof, c, n, baender=(), stoff='email', g=0.35, henkel=None):
    """Gefäß fürs PC-Spiel ohne Zwischenringe; alle anderen Stufen wie wueste.gefaess."""
    if S.art != 'pc': return gefaess(prof, c, n, baender, stoff, g, henkel)
    P = np.asarray(prof, float); k = max(8, n // 3); i = int(np.argmax(P[:, 1])) + 1; R = lambda y: float(np.interp(y, P[:i, 1], P[:i, 0])); m = ohne_unten(dreh(P, k / S.q, stoff, c, g, hart=70, laengs=False))
    for y, b, f in baender:
        if f in STREIFEN: m = m + friesring(R(y - b / 2) + 0.005, y, b, f, k, R(y + b / 2) + 0.005)
        else: st, gg = lack(f); m = m + dreh([(R(y - b / 2) + 0.004, y - b / 2), (R(y + b / 2) + 0.004, y + b / 2)], k / S.q, st, f, gg, hart=80, laengs=False)
    for L, d in henkel or (): q = rohr([(x, y, 0) for x, y in L], d, 4 / S.q, 'metall' if not edel(c) else 'email', GOLD if not edel(c) else LAPIS, 1.0); m = m + q + q.sx()
    return m
def krug(h, art=0, c=KARNEOL, b1='borte', b2=GOLD, n=34, henkel=True, voll_=None, glatt=False):
    """Bemalte Amphore der Höhe h, Fuß im Ursprung."""
    F = [[(0, 0), (.09, 0), (.10, .03), (.07, .06), (.20, .28), (.265, .50), (.235, .70), (.12, .82), (.085, .88), (.085, .94), (.125, .985), (.12, 1.0), (.09, .985), (.07, .92), (.07, .84)], [(0, 0), (.14, 0), (.15, .03), (.25, .20), (.31, .42), (.27, .66), (.15, .80), (.12, .86), (.17, .97), (.165, 1.0), (.13, .97), (.10, .86)], [(0, 0), (.10, 0), (.11, .02), (.22, .12), (.36, .38), (.36, .56), (.24, .78), (.15, .84), (.16, .93), (.22, .98), (.21, 1.0), (.16, .97), (.12, .84)]][art]; F = F if S.art == 'voll' else [f for i, f in enumerate(F) if i not in (2, 3, 9, 13)] if S.art == 'pc' and art == 0 else F if S.art == 'pc' else [(0, 0), (.09, 0), (.26 + .05 * art, .48 - .04 * art), (.10, .84), (.14, .98), (.06, .90)]; P = np.array(F, float) * h; r = lambda y: float(np.interp(y * h, P[:int(np.argmax(P[:, 1])) + 1, 1], P[:int(np.argmax(P[:, 1])) + 1, 0])); hk = [([(r(.90) * .95, .90 * h), (r(.66) * 1.05 + .05 * h, .92 * h), (r(.62) + .10 * h, .80 * h), (r(.64) * .98, .64 * h)], .020 * h)] if henkel else None; st, g = lack(c)
    if fern(): q = 0.27 + 0.04 * art; R_ = [(0.09, 0), (q, 0.40), (q, 0.60), (0.11, 0.84), (0.13, 1.0)] if S.art == 'pcf' else [(0.10, 0), (q, 0.5), (0.11, 1.0)]; return dreh(np.array(R_) * h, seg(7, 7, 6, 6, 5), st, c, g, hart=80, laengs=False) + (dreh([(q * h * 1.03, 0.42 * h), (q * h * 1.03, 0.58 * h)], seg(7, 7, 6, 6, 5), 'samt', b2 if c != b2 else LAPIS, laengs=False) if S.art == 'pcf' else M())
    n = n if S.art == 'voll' else min(n, 24)
    return (gefaess if glatt else topf)(P, c, n, [(.52 * h, .13 * h, b1)] + ([(.44 * h, .022 * h, b2), (.60 * h, .022 * h, b2)] if S.art != 'q' or glatt else []) + ([(.30 * h, .05 * h, LAPIS if c != LAPIS else TUERKIS), (.905 * h, .03 * h, b2)] if S.art in ('voll', 'pc') or glatt and nah() else []), st, g, hk) + (dreh([(r(.98) * 0.8, .93 * h), (0, .95 * h)], seg(14, 7, 5), 'samt', voll_, laengs=False) if voll_ and nah() else M())
def sack(s, seed=1, c='#d8b888'):
    """Praller Leinensack mit Schnürung, Fuß im Ursprung."""
    g = rng(seed); ph = g.uniform(0, 6, 3); m = dreh(spline([(0, 0), (.34, .01), (.44, .14), (.42, .40), (.28, .62), (.11, .72), (.10, .76), (.20, .88), (.19, .90), (0, .82)], je(voll=4, pc=2, q=1)), seg(28, 10, 6), 'samt', c, hart=80, mod=(lambda t, y: 1 + .05 * np.sin(5 * t + ph[0] + 4 * y) + .03 * np.sin(11 * t + ph[1]) + .02 * np.sin(17 * t)) if S.art in ('voll', 'pc') else None).s_(s); return m + (dreh([(.115, .71), (.135, .74), (.115, .77)], seg(14, 7, 5), 'seil', KORDEL, laengs=False).s_(s) if nah() else M())


# ------------------------------------------------------------------ Lager
@modell('Zelt', 'Karawanenzelt', G, 'SG_Zelt', stufen=2, ao=0.7, note='Gestreiftes Dach mit Volants, Banner mit Ankh, innen Teppich, Kissen und Lampe; Stoff weht')
def zelt(a):
    X, Zv, Zh, Hh, Hf = 1.72, 1.52, -1.78, 1.70, 2.42; nx = je(voll=6, pc=1, q=1); ny = je(voll=22, pc=5, q=3, pcf=2, qf=1); FB = [LEIN, TUER, LEIN, WEIN, ROTT, LEIN, TUER, ROTT, LEIN, WEIN, LEIN, TUER][:12] if S.art in ('voll', 'pc') else [LEIN, TUER, ROTT, LEIN, WEIN, TUER] if S.art == 'q' else [LEIN, ROTT, TUER]
    dachh = lambda x, z: Hf - (Hf - Hh) * np.abs(x) / X - 0.10 * np.sin(np.pi * np.clip(np.abs(x) / X, 0, 1)) - 0.06 * np.sin(np.pi * np.clip((z - Zh) / (Zv - Zh), 0, 1)) * (0.4 + 0.6 * (1 - np.abs(np.abs(x) / X - 0.0)))
    for s in (-1, 1):
        ue = 1.10; T = streifenbahn(lambda u, v: np.stack([s * v * X * ue, dachh(v * X * ue, Zh + (Zv - Zh) * u), (Zh - 0.10) + (Zv - Zh + 0.26) * u], -1), FB, nx, ny)
        zb = je(voll=16, pc=9, q=6, pcf=0); xk = s * X * ue
        if zb:
            nk = je(voll=6, pc=2, q=1); T = T + sum((bahn(lambda u, v, i=i: np.stack([xk + s * 0.012 + 0.02 * s * v * np.sin(u * 6), dachh(X * ue, Zh + (Zv - Zh) * (i + u) / zb) - v * (0.10 + 0.13 * np.sin(np.pi * u) ** 0.7), (Zh - 0.10) + (Zv - Zh + 0.26) * (i + u) / zb], -1), nk, je(voll=3, pc=1, q=1), [ROTT, LEIN, TUER][i % 3], (s, 0, 0)) for i in range(zb)), M())
            if S.art == 'voll': T = T + rohr([(xk + s * 0.016, dachh(X * ue, z) - 0.005, z + 0.0) for z in np.linspace(Zh - 0.08, Zv + 0.14, 24)], 0.013, 6, 'metall', GOLD, 1.0)
        a.tuch(T, 0.016, 3, (s * 0.4, 1, 0), 0.4)
    # vorderer Volant am Giebel
    if S.art not in ('pcf', 'qf'):
        zb = je(voll=14, pc=8, q=6); zf = Zv + 0.165; V = M()
        for i in range(zb): V = V + bahn(lambda u, v: (lambda x: np.stack([x, dachh(x, Zv) + 0.01 - v * (0.13 + 0.15 * np.sin(np.pi * u) ** 0.7), 0 * x + zf + 0.02 * v * np.sin(u * 5)], -1))((-1 + 2 * (i + u) / zb) * X * 1.10), je(voll=6, pc=2, q=1), je(voll=3, pc=1, q=1), [ROTT, LEIN, TUER][i % 3], (0, 0, 1))
        a.tuch(V, 0.022, 4, (0, 0, 1), 2.4)
    dk = '#a02a3c'; falt = lambda u, v, k, am: am * np.sin(u * k) * (0.35 + 0.65 * v)
    for s in (-1, 1): a += streifenbahn(lambda u, v: np.stack([s * (X - 0.02) + falt(u, v, 34, 0.030), Hh - 0.03 - (Hh - 0.05) * v, Zh + (Zv - Zh) * u], -1), [dk, WEIN, dk] if nah() else [dk], je(voll=16, pc=4, q=2, pcf=1), je(voll=12, pc=2, q=1), (s, 0, 0))
    a += streifenbahn(lambda u, v: (lambda x: np.stack([x, 0.02 + (dachh(x, Zh) - 0.05) * (1 - v), Zh + falt(u, v, 40, 0.028)], -1))((u * 2 - 1) * X), [WEIN, dk, LAPIS, dk, WEIN, dk] if nah() else [dk, dk], je(voll=8, pc=3, q=1), je(voll=12, pc=2, q=1), (0, 0, -1))
    # Gestänge
    for s in (-1, 1): a += pfosten((s * X, -0.05, Zv), Hh + 0.09, 0.050) + pfosten((s * X, -0.05, Zh), Hh + 0.05, 0.045, baender=False) + brett((s * X, Hh, Zh), (s * X, Hh, Zv), 0.05, 0.05, HOLZD)
    a += pfosten((0, -0.05, Zh + 0.05), Hf + 0.02, 0.05, baender=False) + brett((0, Hf - 0.05, Zh - 0.05), (0, Hf - 0.05, Zv + 0.12), 0.07, 0.06, HOLZ, (1, 0, 0)) + brett((-X, Hh - 0.02, Zv), (X, Hh - 0.02, Zv), 0.055, 0.05, HOLZ); a += ankh(0.24, 0.024).t(0, Hf + 0.0, Zv + 0.10) if S.art in ('voll', 'pc') else M()
    if nah(): a += brett((0, Hh, Zv), (0, Hf - 0.06, Zv), 0.05, 0.05, HOLZ)
    for s in (-1, 1):   # Abspannseile, Heringe
        for z, zz in ((Zv, 1.98), (Zh, -2.08)): p = A(s * X, Hh - 0.02, z); q = A(s * 2.38, 0.03, zz); a += seil([p, (p + q) / 2 - A(0, 0.05, 0), q] if nah() else [p, q], 0.013); a += rohr([q + A(s * 0.03, 0.10, 0), q - A(s * 0.04, 0.26, 0)], lambda t: 0.028 - 0.015 * t, seg(8, 4, 3), 'eiche', HOLZH) if nah() else M()
    for s in (-1, 1): fahne_(a, 0.78, 1.42, (s * 1.16, Hh - 0.06, Zv + 0.05), LAPIS, 5 + s)
    # Türklappe in der Mitte, schwingt
    m = fahnennetz(0.44, 0.98, LAPIS, 9, 'ankh'); a.teil(m.t(0, Hh - 0.05, Zv + 0.045), (0, Hh - 0.05, Zv + 0.045), pendelt(7, 3, (1, 0, 0)))
    if S.art in ('voll', 'pc', 'q'):   # Einrichtung
        a += teppich_(2.3, 1.7, 3, je(voll=12, pc=8)).t(0, 0.012, -0.10)
        if S.art != 'q':
            for i, (x, z, w, c) in enumerate(((-1.05, -1.15, 25, ROTT), (-0.45, -1.30, -8, TUER), (0.95, -1.20, -22, LAPIS), (1.20, -0.45, 70, '#f0a830'))[:je(voll=4, pc=2)]): a += polster(0.52, 0.17, 0.42, c, 20 + i).r(0, w, 0).t(x, 0.10, z)
            a += dreh([(0, 0.24), (0.27, 0.24), (0.27, 0.27), (0, 0.27)], seg(30, 8), 'metall', GOLD, 1.0, hart=30, laengs=False).t(0.10, 0, -0.55) + sum((rohr([(0.10 + np.cos(w) * 0.20, 0.0, -0.55 + np.sin(w) * 0.20), (0.10 + np.cos(w) * 0.16, 0.24, -0.55 + np.sin(w) * 0.16)], 0.018, seg(8, 4), 'eiche', HOLZD) for w in (0.5, 2.6, 4.7)), M()) + krug(0.24, 1, TUERKIS, n=je(voll=34, pc=18)).t(0.12, 0.27, -0.58) + (krug(0.13, 1, KARNEOL, henkel=False).t(-0.05, 0.27, -0.45) if S.art == 'voll' else dreh([(0.018, 0), (0.040, 0.05), (0.022, 0.10), (0.03, 0.125)], 7 / S.q, 'email', KARNEOL, 0.3, laengs=False).t(-0.05, 0.27, -0.45)); a += krug(0.62, 0, KARNEOL).t(1.35, 0, -1.45) + krug(0.50, 2, LAPIS, b1='gold').t(-1.38, 0, -0.55)
            a.teil(haengelampe(0.30).t(0, 1.98, -0.2) + rohr([(0, 1.98, -0.2), (0, 2.30, -0.2)], 0.006, 4, 'metall', GOLD, 1.0), (0, 2.30, -0.2), pendelt(5, 2, (0, 0, 1)))
    an_mass(a, (-2.44, -0.30, -2.16), (2.44, 2.62, 2.16)); 
    if nah():   # angewehter Sand: lange, ungleiche Wehen an den Tuchwänden und um die Heringe, der Eingang bleibt frei
        for i, (x, z, w, lx, lz, h) in enumerate(((1.86, -0.35, 88, 1.55, 0.40, 0.15), (-1.88, 0.15, 93, 1.35, 0.36, 0.13), (-0.55, -1.86, 3, 1.45, 0.29, 0.14), (1.25, -1.84, -10, 0.95, 0.30, 0.11), (-1.62, 1.62, -32, 0.62, 0.26, 0.09), (1.70, 1.60, 38, 0.55, 0.24, 0.08))[:je(voll=6, pc=4, q=2)]):
            a.fest = a.fest + wehe(lx, lz, h, 31 + i, grat=0.1, nu=je(voll=40, pc=8, q=5), nv=je(voll=22, pc=4, q=2)).r(0, w, 0).t(x, -0.02, z)


def fahnennetz(w, h, c=LAPIS, seed=1, bild='ankh', rand=GOLD):
    """Banner mit Spitze, Türkissaum, Goldborte, Zeichen und Quasten; Oberkante im Ursprung, beidseitig."""
    nx, ny = je(voll=12, pc=4, q=2, pcf=2, qf=2), je(voll=20, pc=4, q=3, pcf=1, qf=1); un = lambda x: h - 0.34 * w * np.abs(x); falt = lambda x, y: 0.026 * w * np.sin(x * 7 + seed) * (0.3 + 0.7 * y)
    lage = lambda z0, x0, x1, y0, y1: lambda u, v: (lambda x, y: np.stack([x * w / 2, -y * un(x), falt(x, y) + z0], -1))(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)
    T = bahn(lage(0, -1, 1, 0, 0.80), nx, ny, c) + bahn(lage(0, -1, 1, 0.80, 1), nx, je(voll=4, pc=1, q=1), TUER)
    if nah():
        for x0, x1 in ((-0.99, -0.86), (0.86, 0.99)): T = T + bahn(lage(0.006, x0, x1, 0, 1), 1, ny, rand, beid=False, g=0.4)
        T = T + bahn(lage(0.007, -0.99, 0.99, 0.775, 0.815), nx, 1, rand, beid=False, g=0.4) + bahn(lage(0.007, -0.99, 0.99, 0.01, 0.07), nx, 1, rand, beid=False, g=0.4); z = zeichen(bild, w * 0.66, 0.006, rand, 'samt', 0.4, 0); z = z.t(0, -h * 0.60, 0); z.P[:, 2] += falt(z.P[:, 0] / (w / 2), -z.P[:, 1] / h) + 0.008; T = T + z
        if S.art in ('voll', 'pc'): T = T + sum((quaste((x * w / 2, -un(x) - 0.012, falt(x, 1)), 0.10 * w / 0.5 ** 0.5, KARNEOL, 0.016) for x in (-0.98, 0, 0.98)), M())
    return T
def fahne_(a, w, h, p, c, seed, bild='ankh'):
    a += rohr([(p[0] - w * 0.56, p[1], p[2]), (p[0] + w * 0.56, p[1], p[2])], 0.018, seg(10, 5, 4), 'metall', GOLD, 1.0) + (sum((kugel(0.034, seg(12, 6, 4), 'metall', GOLD, 1.0).t(p[0] + s * w * 0.58, p[1], p[2]) for s in (-1, 1)), M()) if nah() else M()); a.tuch(fahnennetz(w, h, c, seed, bild).t(*p), 0.035, 3, (0, 0, 1), p[1])
def polster(w, h, d, c, seed=1):
    """Sitzkissen mit Naht und Quasten."""
    m = kissen(w, h, d, 'samt', c, je(voll=18, pc=6, q=3)); m = m if S.art == 'q' else m + sum((quaste((sx * w * 0.47, 0.0, sz * d * 0.47), 0.05, GOLD, 0.014) for sx in (-1, 1) for sz in (-1, 1)), M()) if S.art == 'voll' else m; return m
def teppich_(w, d, seed=1, fransen=26, welle=0.004):
    """Knüpfteppich: Grund, Doppelborte, Zackenrand, Sternmedaillon, Eckzwickel, Fransen. Unterkante 0, liegt in xz."""
    n = je(voll=26, pc=2, q=1); welle = welle if S.art == 'voll' else 0.0; hoe = lambda x, z: welle * np.sin(x * 5 + seed) * np.cos(z * 6)
    def fl(x0, x1, z0, z1, y, c, stoff='samt', nx=None, nz=None): return bahn(lambda u, v: (lambda x, z: np.stack([x, hoe(x, z) + y, z], -1))(x0 + (x1 - x0) * u, z0 + (z1 - z0) * v), nx or n, nz or max(1, int(n * 0.6)), c, (0, 1, 0), False, stoff)
    m = fl(-w / 2, w / 2, -d / 2, d / 2, 0.016, WEIN); e = 0.0015 if S.art == 'voll' else 0.003
    for i, (r, c) in enumerate(((0.030, GOLD), (0.050, LAPIS), (0.155, GOLD), (0.175, ROTT))): m = m + fl(-w / 2 + r, w / 2 - r, -d / 2 + r, d / 2 - r, 0.016 + e * (i + 1), c)
    if nah():
        for s in (-1, 1):   # Lotusborte zwischen den Goldlinien
            for lx in (True, False): l = (w if lx else d) - 0.12; b = fries(l, 0.092, 'borte', 0.0, je(voll=16, pc=4, q=1)).r(-90, 0, 0); b = b.r(0, 0 if lx else 90, 0).t(0 if lx else s * (w / 2 - 0.103), 0.016 + e * 5, s * (d / 2 - 0.103) if lx else 0); b.P[:, 1] += hoe(b.P[:, 0], b.P[:, 2]); m = m + b
        def stern_(r, k, c, y, inn=0.62, drehung=0.0): v = np.arange(2 * k) * TAU / (2 * k) + drehung; q = np.where(np.arange(2 * k) % 2 == 0, 1, inn) * r; P = np.vstack([[0, 0, 0], np.stack([np.cos(v) * q, 0 * v, np.sin(v) * q], 1)]); i = np.arange(2 * k); P[:, 1] = y + hoe(P[:, 0], P[:, 2]); return M(P, np.tile([0, 1.0, 0], (len(P), 1)), uv('samt', P[:, 0], P[:, 2]), None, None, np.stack([0 * i, 1 + (i + 1) % (2 * k), 1 + i], 1)).f(c)
        R = d * 0.30
        for i, (r, c, k, inn) in enumerate(((1.0, GOLD, 12, 0.80), (0.94, LAPIS, 12, 0.79), (0.72, GOLD, 8, 0.74), (0.66, TUER, 8, 0.72), (0.44, LEIN, 8, 0.6), (0.36, KARNEOL, 8, 0.6), (0.16, GOLD, 6, 0.8))[:je(voll=7, pc=7, q=4)]): m = m + stern_(R * r, k, c, 0.016 + e * (5 + i), inn, 0.13 * (i % 2))
        if S.art in ('voll', 'pc'):
            for sx in (-1, 1):
                for sz in (-1, 1):
                    for j, (r, c) in enumerate(((0.17, GOLD), (0.145, TUER), (0.08, LEIN))): m = m + stern_(r * d / 1.6, 5, c, 0.016 + e * (5 + j), 0.55, j * 0.2).t(sx * (w / 2 - 0.36 * d / 1.6 - 0.03), 0, sz * (d / 2 - 0.32 * d / 1.6 - 0.02))
                    m = m + stern_(0.05, 4, GOLD, 0.016 + e * 5, 0.45).t(sx * w * 0.26, 0, sz * d * 0.12)
    if S.art == 'voll': m = m + sum((rohr([(s * w / 2, 0.012, z), (s * (w / 2 + 0.05), 0.008, z + 0.006 * np.sin(z * 90)), (s * (w / 2 + 0.105), 0.006, z + 0.012 * np.sin(z * 70))], lambda t: 0.007 + 0.003 * t, 4, 'seil', LEIN) for s in (-1, 1) for z in np.linspace(-d / 2 + 0.012, d / 2 - 0.012, fransen * 2)), M())
    elif nah(): k = je(pc=14, q=0); m = m + sum((quader(0.10, 0.008, d / k * 0.5, 'seil', 0, 0, LEIN).t(s * (w / 2 + 0.05), 0.008, z) for s in (-1, 1) for z in (np.arange(k) + 0.5) / k * d - d / 2), M()) if k else m
    return m
def haengelampe(h=0.4, c=GOLD, glas='#ffb040'):
    """Durchbrochene Laterne mit leuchtendem Glas; Oberkante im Ursprung."""
    r = h * 0.30; n = 6 / S.q; m = dreh([(r * 0.95, -h * 0.30), (r * 1.10, -h * 0.28), (r * 0.80, -h * 0.17), (r * 0.30, -h * 0.05), (r * 0.10, 0)], seg(24, 8, 6), 'metall', c, 1.0, hart=40, laengs=False) + dreh([(0, -h), (r * 0.35, -h * 0.97), (r * 0.95, -h * 0.86), (r * 1.05, -h * 0.83), (r * 0.95, -h * 0.80)], seg(24, 8, 6), 'metall', c, 1.0, hart=40, laengs=False)
    m = m + dreh([(r * 0.62, -h * 0.82), (r * 0.80, -h * 0.55), (r * 0.62, -h * 0.29)], seg(18, 8, 5), 'weiss', glas, laengs=False).stoff('sonne')
    if nah():
        k = je(voll=6, pc=6, q=4)
        for i in range(k): w = i * TAU / k; L = [(np.cos(w) * r * 0.95, -h * 0.83, np.sin(w) * r * 0.95), (np.cos(w) * r * 1.0, -h * 0.55, np.sin(w) * r * 1.0), (np.cos(w) * r * 0.95, -h * 0.29, np.sin(w) * r * 0.95)]; m = m + (rohr(L, h * 0.018, seg(7, 4, 3), 'metall', c, 1.0) if S.art == 'voll' else rohr(L, h * 0.021, quer=np.array([(1, 0), (-0.5, 0.87), (-0.5, -0.87)]), stoff='metall', c=c, g=1.0, zu=False))
        if S.art == 'voll':
            for i in range(k):
                w0 = (i + 0.5) * TAU / k; th = np.linspace(0, TAU, 17); dw = 0.30 * np.cos(th); y = -h * 0.55 + h * 0.13 * np.sin(th); m = m + rohr(np.stack([np.cos(w0 + dw) * r * 0.97, y, np.sin(w0 + dw) * r * 0.97], 1), h * 0.010, 5, 'metall', c, 1.0, zu=False)
                for sg in (-1, 1): m = m + rohr([(np.cos(w0 - TAU / k / 2) * r * 0.96, -h * 0.55 + sg * h * 0.24, np.sin(w0 - TAU / k / 2) * r * 0.96), (np.cos(w0) * r * 0.97, -h * 0.55 + sg * h * 0.13, np.sin(w0) * r * 0.97), (np.cos(w0 + TAU / k / 2) * r * 0.96, -h * 0.55 + sg * h * 0.24, np.sin(w0 + TAU / k / 2) * r * 0.96)], h * 0.009, 5, 'metall', c, 1.0)
        m = m + quaste((0, -h * 1.02, 0), h * 0.26, KARNEOL, h * 0.04) if S.art in ('voll', 'pc') else m
    return m


def rauchfahne(h, r, seed=1):
    """Gekräuselte, durchscheinende Rauchfahne: ineinander gedrehte, spitz auslaufende Schwaden; Mitte im Ursprung."""
    g = rng(seed); m = M(); k = je(voll=22, pc=7, q=5); t = np.linspace(0, 1, k + 1)
    for j in range(je(voll=3, pc=2, q=1)):
        ph = j * 2.3 + g.uniform(0, TAU); w = ph + 5.2 * t; R = r * (0.5 + 1.5 * t); y = h * ((t - 0.5) * (1 - 0.16 * j) + 0.06 * j); s = rohr(np.stack([np.cos(w) * R, y, np.sin(w) * R], 1), lambda q: r * (0.10 + 0.95 * np.sin(np.pi * np.clip(q, 0, 1)) ** 0.8 * (0.65 + 0.5 * q)), seg(12, 5, 4), 'weiss', None); s.C = rampe(['#8c8078', '#c4b8ac', '#f0e8dc'], np.clip((s.P[:, 1] / h + 0.5) * 0.8 + 0.25 * s.N[:, 1], 0, 1)); m = m + s.stoff('dunst')
    return m


@modell('Lagerfeuer', 'Lagerfeuer', G, 'SG_Lagerfeuer', stufen=2, ao=0.35, note='Steinkranz, verkohlte Scheite, Glut; Flammen, Rauch und Funken')
def lagerfeuer(a):
    g = rng(41); n = je(voll=13, pc=12, q=9, pcf=7, qf=6)
    for i in range(n): w = (i + g.uniform(-0.18, 0.18)) * TAU / n; a += wackerstein(g.uniform(0.17, 0.23) * je(voll=1, pc=1, q=1.15, pcf=1.3, qf=1.4), 42 + i, ['#ffe8d0', '#e0b898', '#f4d0a8'][i % 3], 0.60, ecken=je(voll=7, pc=7, q=6, pcf=5, qf=5), dbahn=je(voll=1, pc=1, q=1.5, pcf=2.5, qf=2.5)).r(g.uniform(-8, 8), np.degrees(-w), g.uniform(-8, 8)).t(np.cos(w) * 0.76, 0.02, np.sin(w) * 0.76)
    a += sandflaeche(lambda u, v: np.stack([np.cos(u * TAU) * v * 0.72, 0.075 * (1 - v ** 2) + 0.012 * np.sin(7 * u * TAU + 9 * v) * v, np.sin(u * TAU) * v * 0.72], -1), je(voll=48, pc=14, q=8), je(voll=12, pc=3, q=1), 43, '#6a5448') if S.art != 'qf' else M()
    if nah(): z = je(voll=54, pc=16, q=6); w = g.uniform(0, TAU, z); r = 0.46 * np.sqrt(g.uniform(0, 1, z)); hs = g.uniform(0, 1, z) < 0.6; k = brocken_(1.0, 44, '#ffffff', 0.7, ab=3) if S.art == 'voll' else kristall(1.0, 1.4, 5, 'atlas', '#ffffff'); P = np.stack([np.cos(w) * r, 0.085 + g.uniform(0, 0.03, z), np.sin(w) * r], 1); s = g.uniform(0.028, 0.055, z); a += viele(k, P[~hs], achsen(g.normal(0, 1, ((~hs).sum(), 3))), s[~hs], np.tile(lin('#3a2c28'), ((~hs).sum(), 1))); a += viele(k.stoff('gluehen'), P[hs], achsen(g.normal(0, 1, (hs.sum(), 3))), s[hs], rampe(['#e03408', '#ffae38'], g.uniform(0, 1, hs.sum())))
    for i in range(je(voll=6, pc=6, q=5, pcf=4, qf=3)):   # Scheite lehnen zusammen
        w = i * TAU / 6 + 0.3; d = A(np.cos(w), 0, np.sin(w)); q = A(d[2], 0, -d[0]); L = [d * 0.62 + A(0, 0.06, 0), d * 0.36 + A(0, 0.20, 0) + q * 0.02, d * 0.06 + A(0, 0.36 + 0.05 * (i % 3), 0) - q * 0.09]; s = rohr(spline(L, je(voll=5, pc=1, q=1)), lambda t: 0.060 - 0.016 * t, seg(12, 6, 4), 'rinde', None); h = np.clip(s.P[:, 1] / 0.42, 0, 1); br = np.clip(1.25 - 1.7 * np.abs(h - 0.05) + 0.4 * rauschen(s.P, 9, 45 + i, 2), 0, 1)[:, None]; s.C = rampe(['#8a5a34', '#c89058'], h) * (1 - br) + lin('#2a1c18') * br; a += s
        if S.art == 'voll': e = L[-1]; t = norm(e - L[-2]); a += dreh([(0.044, 0), (0.026, 0.004), (0, 0.005)], 14, 'eiche', '#f0c890', laengs=False).mat(achsen(t)[0]).t(*e)
    if S.art in ('voll', 'pc'): a += rohr([(-0.95, 0.05, 0.10), (-0.55, 0.10, 0.62), (-0.30, 0.05, 0.92)], 0.035, seg(9, 5), 'rinde', '#b07c4c').r(0, 100, 0).t(0.05, 0, -0.02)
    an_mass(a, (-0.94, -0.16, -0.97), (0.96, 0.44, 0.95)); feuer(a, (0, 0.12, 0), 0.40, 0.98, 46, funken=2); nr = je(voll=3, pc=3, q=1)
    for i in range(nr if nah() else 0): p = (0.05, 1.0, 0); a.teil(rauchfahne(0.42, 0.042, 48 + i).t(*p), p, Motion('dampf', bob=0.62, bob_c=3, smax=1.7, ph=i / nr))


@modell('Amphoren', 'Amphoren', G, 'SG_Amphoren', stufen=2, ao=0.25, misch=1.3, note='Bemalte Krüge mit Goldhenkeln, einer liegt zerbrochen; einer kippelt')
def amphoren(a):
    L = [(-0.52, 0.10, 1.12, 0, TUERKIS, 'borte', GOLD), (0.02, 0.42, 1.10, 0, KARNEOL, 'gold', GOLD), (-0.30, -0.50, 1.02, 0, '#c86a3a', 'borte', LAPIS), (0.22, -0.72, 0.70, 1, LAPIS, 'gold', GOLD), (-0.78, 0.58, 0.46, 2, '#e8a840', 'borte', LAPIS)]; na = je(voll=40, pc=30, q=30)
    for i, (x, z, h, ar, c, b1, b2) in enumerate(L[:je(voll=5, pc=5, q=4, pcf=4, qf=3)]): a += krug(h, ar, c, b1, b2, na, glatt=True, voll_='#e8c070' if i in (0, 4) else None).r(0, 40 * i, 0).t(x, 0, z)
    if S.art in ('voll', 'pc'):   # Scherben und verschüttetes Korn
        g = rng(51); r = lambda t, y: 0.17 + 0.02 * np.sin(5 * t)
        for i in range(je(voll=5, pc=3)): w = g.uniform(0, 1.6); sc = dreh([(0.17, 0), (0.20, 0.10), (0.17, 0.20)], seg(24, 9), 'email', '#d0703c', 0.3, laengs=False); th = np.arctan2(sc.P[:, 0], sc.P[:, 2]); k = (np.abs(th[sc.F]) < 0.55 + 0.1 * i).all(1); u_, i_ = np.unique(sc.F[k], return_inverse=True); sc = M(sc.P[u_], sc.N[u_], sc.U[u_], sc.C[u_], sc.G[u_], i_.reshape(-1, 3), sc.K[k]); sc = sc + M(sc.P * [0.94, 1, 0.94], -sc.N, sc.U, sc.C * 0.55, sc.G, sc.F[:, ::-1]); a += sc.t(0, 0, -0.18).r(-90 + g.uniform(-14, 14), 0, 0).r(0, i * 75, 0).t(0.62 + 0.24 * np.cos(i * 1.3), 0.035, 0.52 + 0.22 * np.sin(i * 1.3))
        a += viele(kristall(0.010, 0.022, 4, 'atlas', '#f0c870'), np.stack([0.62 + g.normal(0, 0.11, je(voll=150, pc=22)), np.abs(g.normal(0, 0.02, je(voll=150, pc=22))) + 0.008, 0.50 + g.normal(0, 0.11, je(voll=150, pc=22))], 1), achsen(g.normal(0, 1, (je(voll=150, pc=22), 3)))); a += wehenkreis(0.55, 0.40, 0.10, 52) if S.art == 'voll' else M()
    a.teil(krug(0.78, 2, '#c05a34', 'borte', GOLD, na).t(0.62, 0, -0.18), (0.62, 0.02, -0.18), pendelt(4.5, 3, (1, 0, 0.4))); an_mass(a, (-1.04, 0, -0.98), (1.06, 1.22, 0.87))


@modell('Teppich', 'Teppich mit Teegeschirr', G, 'SG_Teppich', stufen=2, ao=0.2, note='Geknüpftes Sternmuster, Fransen, Kissen, Goldtablett; aus der Kanne steigt Dampf')
def teppich(a):
    a += teppich_(2.40, 1.59, 1, 30, 0.007)
    if S.art != 'qf': a += krug(0.46, 1, GOLD, 'borte', LAPIS, 34, glatt=True).t(0.28, 0.03, 0)
    if nah():
        a += dreh([(0, 0.035), (0.27, 0.035), (0.31, 0.055), (0.30, 0.06), (0.26, 0.045), (0, 0.045)], seg(44, 14, 8), 'metall', GOLD, 1.0, hart=40, laengs=False).t(0.20, 0, 0.02)
        for i, (x, z, c) in enumerate(((0.06, 0.16, TUERKIS), (0.02, -0.08, KARNEOL), (0.26, 0.24, LAPIS))[:je(voll=3, pc=3, q=1)]): a += gefaess([(0, 0), (0.025, 0), (0.045, 0.03), (0.050, 0.07), (0.046, 0.068), (0.03, 0.02)], c, 18, [(0.055, 0.012, GOLD)]).t(x, 0.045, z)
    if S.art in ('voll', 'pc'): a += polster(0.46, 0.16, 0.40, LAPIS, 61).r(0, 12, 0).t(-0.74, 0.10, -0.42) + polster(0.44, 0.15, 0.38, TUER, 62).r(0, -20, 0).t(-0.72, 0.10, 0.38); a += sum((kugel(0.032, seg(10, 6), 'bluete', c).s_(1, 1.15, 1).t(x, 0.07, z) for x, z, c in ((0.36, 0.14, '#8a3a1c'), (0.40, 0.08, '#a8501c'), (0.37, -0.12, '#d8482c'), (0.33, 0.185, '#a8501c'), (0.42, 0.02, '#d8482c'))), M())
    for i in range(3 if nah() else 0): p = (0.28, 0.50, 0); a.teil(kugel(0.032, seg(8, 5, 4), 'weiss', '#fff4e4').t(*p), p, Motion('dampf', bob=0.288, bob_c=4, smax=1.8, ph=i / 3))
    an_mass(a, (-1.31, 0, -0.80), (1.31, 0.52, 0.80)) if S.art not in ('q', 'pcf', 'qf') else None


ZEDER = ['#fff4e4', '#ffe6c8', '#f2d2ac', '#fffaf0', '#f8dcb8']; ZEDERD = '#e2b88c'; SCHLIFF = '#f2c088'
def abgewetzt(m, c=SCHLIFF, hell=0.10):
    """Runde Kanten achsparalleler Hölzer hell scheuern: Fasendreiecke bekommen blanke, trockene Holzfarbe statt der Lasur."""
    if not len(m.F): return m
    y0, hh, *_ = STREIFEN['eiche']; q = np.abs(m.N[m.F].mean(1)); q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); k = (q.max(1) < 0.93) & (m.K == 0)
    if not k.any(): return m
    a = m.kopie(); a.F = m.F[~k]; a.K = m.K[~k]; b = m.kopie(); b.F = m.F[k]; b.K = m.K[k]; u, i = np.unique(b.F, return_inverse=True); P = m.P[u]; o = np.argsort(-np.ptp(P, 0))
    b = M(P, m.N[u], uv('knochen', P[:, 0] + P[:, 1] + P[:, 2], 0.6 * (P[:, 0] - P[:, 2]) + 0.2 * P[:, 1], None), lin(c) * (0.88 + hell + 0.16 * rauschen(P, 9, 5, 2)[:, None]), None, i.reshape(-1, 3), b.K); return a + b
def eckkeil(l, h, t, seed=1):
    """Sand in einer Kehle: liegt auf y = 0 und an z = 0 an, läuft nach +z und zu den Enden aus. Länge in x."""
    p = rng(seed).uniform(0, 6, 2); hoehe = lambda x: (0.55 + 0.30 * np.sin(5 * x + p[0]) + 0.15 * np.sin(11 * x + p[1])) * np.clip(1 - np.abs(x) ** 3, 0, 1)
    return sandflaeche(lambda u, v: np.stack([(u - 0.5) * l, h * hoehe(2 * u - 1) * (1 - v) ** 1.5 + 0.002, t * v * (0.4 + 0.6 * hoehe(2 * u - 1))], -1), je(voll=18, pc=5, q=3), je(voll=5, pc=2, q=1), seed, '#f6dcae')
def eckhaufen(r, h, seed=1):
    """Vom Wind in eine Ecke gelegter Sand (Ecke im Ursprung, offen nach +x und +z)."""
    p = rng(seed).uniform(0, 6, 2); return sandflaeche(lambda u, v: np.stack([np.sin(u * np.pi / 2) * r * v * (0.85 + 0.2 * np.sin(5 * u + p[0])), h * (1 - v) ** 1.4 + 0.002, np.cos(u * np.pi / 2) * r * v * (0.85 + 0.2 * np.sin(5 * u + p[0]))], -1), je(voll=12, pc=4, q=2), je(voll=6, pc=2, q=1), seed, '#f6dcae')
def kiste(w, h, d, seed=1, c=0, offen=False):
    """Bretterkiste aus trockenem Zedernholz: einzelne Bretter mit Maserung und blanken Kanten, Rahmen, Streben, Lapisbänder, Messingecken, Sand in den Ecken; Boden im Ursprung."""
    g = rng(seed); m = M(); st, gl = lack(LAPIS); x0, z0 = w / 2, d / 2; voll_ = S.art == 'voll'; ton_ = lambda: ZEDER[(c + int(g.integers(len(ZEDER)))) % len(ZEDER)]; o = 0.8
    if fern():
        m = block(w - 0.02, h, d - 0.02, seed, '#f4d8b4', 0.0, 0, 'eiche', ohne='-y', bahn=0.30, lf=True).t(0, h / 2, 0)
        return m + sum((block(0.055, h + 0.012, d + 0.006, 3, LAPIS, 0, 0, st, ohne='-y', g=gl, bahn=0.4).t(s * w * 0.36, h / 2 + 0.006, 0) for s in (-1, 1)), M()) if S.art == 'pcf' else m
    n = je(voll=5, pc=4, q=0); H_ = M()
    if voll_ or S.art == 'pc':
        bh = h / n; H_ = H_ + (quader(w - 0.06, h - 0.03, d - 0.06, 'eiche', 0, 0, ZEDERD).f('#6a5040').t(0, h / 2 - 0.006, 0) if not offen else M())
        for s in (-1, 1):   # Bretter ringsum: jedes mit eigenem Ton und eigener Maserung, leicht verzogen
            for i in range(n):
                y = (i + 0.5) * bh; dv = g.uniform(-0.004, 0.004, 2); b_ = bh - 0.009 - g.uniform(0, 0.006); f_ = je(voll=0.007, pc=0.0)
                if voll_: H_ = H_ + quader(w - 0.04, b_, 0.022, 'eiche', f_, 0, ton_(), tl=0.12, skal=o, lf=True).t(0, y + dv[0], s * (z0 - 0.020)) + quader(0.022, b_, d - 0.05, 'eiche', f_, 2, ton_(), tl=0.12, skal=o, lf=True).t(s * (x0 - 0.020), y + dv[1], 0)
                else: H_ = H_ + block(w - 0.04, b_, 0.022, seed + i, ton_(), 0, 0, 'eiche', ohne='-x +x ' + ('-z' if s > 0 and not offen else '+z' if s < 0 and not offen else '-y'), bahn=0.12).t(0, y + dv[0], s * (z0 - 0.020)) + block(0.022, b_, d - 0.05, seed + 9 + i, ton_(), 0, 0, 'eiche', ohne='-z +z ' + ('-x' if s > 0 and not offen else '+x' if s < 0 and not offen else '-y'), bahn=0.12).t(s * (x0 - 0.020), y + dv[1], 0)
        if not offen:
            for i in range(n): z = (i + 0.5) / n * d - z0; H_ = H_ + (quader(w - 0.01, 0.024, d / n - 0.010, 'eiche', 0.007, 0, ton_(), tl=0.12, skal=o, lf=True) if voll_ else block(w - 0.01, 0.024, d / n - 0.010, seed + 20 + i, ton_(), 0, 0, 'eiche', ohne='-y', bahn=0.12)).t(0, h - 0.012 + g.uniform(-0.002, 0.002), z)
    elif offen: H_ = H_ + block(w - 0.03, h - 0.09, d - 0.03, seed, ton_(), 0.0, 0, 'eiche', ohne='-y', bahn=0.30).t(0, h / 2 - 0.045, 0) + sum((block(w - 0.03, 0.10, 0.03, seed + 1, ton_(), 0, 0, 'eiche', ohne='-x +x -y', bahn=0.12).t(0, h - 0.05, k * (z0 - 0.03)) + block(0.03, 0.10, d - 0.03, seed + 2, ton_(), 0, 0, 'eiche', ohne='-z +z -y', bahn=0.12).t(k * (x0 - 0.03), h - 0.05, 0) for k in (-1, 1)), M())
    else: H_ = H_ + block(w - 0.03, h - 0.004, d - 0.03, seed, ton_(), 0.0, 0, 'eiche', ohne='-y', bahn=0.30).t(0, h / 2 - 0.002, 0)
    def leiste(l, b, t, ax, f=0.008): q = (l, b, t) if ax == 0 else (b, l, t) if ax == 1 else (t, b, l); return quader(*q, 'eiche', f, ax, ZEDERD if ax == 1 else ton_(), tl=0.14, skal=o, lf=True) if voll_ else kantholz_(q, f if S.art == 'pc' else 0, ZEDERD if ax == 1 else ZEDER[2], seed + ax)
    for s in (-1, 1):   # Rahmen
        H_ = H_ + sum((leiste(h - 0.006, 0.075, 0.030, 1).t(x * (x0 - 0.037), h / 2, s * (z0 - 0.004)) for x in (-1, 1)), M()) + sum((leiste(w - 0.15, 0.062, 0.026, 0).t(0, y, s * (z0 - 0.006)) for y in (0.036, h - 0.036)), M())
        if nah() and S.art != 'q': H_ = H_ + sum((leiste(d - 0.05, 0.062, 0.024, 2).t(s * (x0 - 0.006), y, 0) for y in (0.036, h - 0.036)), M())
    m = m + abgewetzt(H_)
    if nah():
        for s in ((-1, 1) if S.art != 'q' else (1,)): m = m + sum((abgewetzt(balken((-x0 + 0.08, 0.07 if q else h - 0.07, 0), (x0 - 0.08, h - 0.07 if q else 0.07, 0), 0.052, 0.013 + 0.004 * q, ZEDER[3 * q], (0, 0, s), je(voll=0.006, pc=0.0), skal=o)).t(0, 0, s * (z0 - 0.009)) for q in (0, 1)), M())
    for x in (-0.36, 0.36): m = m + (block(0.050, h + 0.018, d + 0.044, 3, LAPIS, je(voll=0.004, pc=0.004, q=0), 0, st, ohne='-y', g=gl, bahn=0.3 if nah() and S.art != 'q' else 1.0).t(x * w, h / 2 + 0.009, 0) if not offen else sum((block(0.050, h + 0.012, 0.014, 3, LAPIS, je(voll=0.004, pc=0, q=0), 0, st, g=gl, bahn=je(voll=0.3, pc=0.3, q=1.0), ohne='-y').t(x * w, h / 2 + 0.002, s * (z0 + 0.015)) for s in (-1, 1)), M()))
    if S.art != 'q': m = m + nagel([(x * w, y, s * (z0 + 0.024)) for x in (-0.36, 0.36) for y in (0.05, h * 0.5, h - 0.04) for s in ((-1, 1) if voll_ else (1,))], 0.011)
    for sx in (-1, 1):   # Messingecken, um die Kante gebogen
        for sz in (-1, 1): m = m + sum(((block(0.10, 0.10, 0.012, 5, GOLD, 0, 0, 'metall', ohne='-x +x -y +y ' + ('-z' if sz > 0 else '+z'), g=1.0, bahn=0.2) if S.art == 'q' else quader(0.10, 0.10, 0.012, 'metall', je(voll=0.003, pc=0), 0, GOLD, g=1.0)).t(sx * (x0 - 0.046), y, sz * (z0 + 0.014)) for y in (0.055, h - 0.045)), M()) + (sum((quader(0.012, 0.10, 0.10, 'metall', je(voll=0.003, pc=0, q=0), 1, GOLD, g=1.0).t(sx * (x0 + 0.002), y, sz * (z0 - 0.030)) for y in (0.055, h - 0.045)), M()) if S.art != 'q' else M())
    # Sand: auf den unteren Leisten, in den Kehlen des Rahmens, auf dem Deckel in den Ecken
    for s in (-1, 1): m = m + eckkeil(w - 0.17, 0.060, 0.024, seed + 30 + s).r(0, 0 if s > 0 else 180, 0).t(0, 0.067, s * (z0 - 0.009))
    if not offen and S.art != 'q': m = m + sum((eckhaufen(r_, h_, seed + 40 + k).r(0, w_, 0).t(px * (x0 - 0.02), h + 0.004, pz * (z0 - 0.02)) for k, (px, pz, w_, r_, h_) in enumerate(((-1, -1, 0, 0.26, 0.030), (1, -1, -90, 0.20, 0.024), (-1, 1, 90, 0.17, 0.020)))), M())
    return rein(m)
def kantholz_(q, f, c, seed=1):
    """Leiste fürs Spiel: Kasten, im PC-Spiel mit schräg geschnittenen Längskanten."""
    ax = int(np.argmax(q)); b, t = [q[i] / 2 for i in range(3) if i != ax]; f = min(f, b * 0.6, t * 0.6); R = np.array([(b, t), (b, -t), (-b, -t), (-b, t)]) if not f else np.array([(b - f, t), (b, t - f), (b, f - t), (b - f, -t), (f - b, -t), (-b, f - t), (-b, t - f), (f - b, t)]); P, N, U, F, C, K = [], [], [], [], [], []; l = q[ax] / 2; v = 0.0; o = [i for i in range(3) if i != ax]; r = rng(seed); u0, v0 = r.uniform(0, 9), r.uniform(0, 0.1); n = 0; T = 1 + r.uniform(-0.08, 0.08)
    for i in range(len(R)):
        a, e = R[i], R[(i + 1) % len(R)]; L = np.linalg.norm(e - a); no = np.array([(a - e)[1], (e - a)[0]]) / max(L, 1e-9); no = no if no @ (a + e) > 0 else -no; E_ = np.zeros((4, 3)); E_[:, ax] = [-l, l, l, -l]; E_[:, o] = [a, a, e, e]; nn = np.zeros(3); nn[o] = no; f_ = np.array([[0, 1, 2], [0, 2, 3]]); f_ = f_ if np.cross(E_[1] - E_[0], E_[2] - E_[0]) @ nn > 0 else f_[:, ::-1]; kante = f > 0 and i % 2 == 0
        P.append(E_); N.append(np.tile(nn, (4, 1))); U.append(uv('knochen' if kante else 'eiche', np.array([-l, l, l, -l]), np.array([0, 0, L, L]) * (1.0 if kante else 0.8) + v0 + v, u0)); C.append(np.tile(lin(SCHLIFF) if kante else lin(c) * T, (4, 1))); F.append(f_ + n); n += 4; v += L
    return M(np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(C), None, np.concatenate(F))


@modell('Kisten', 'Handelskisten', G, 'SG_Kisten', stufen=2, ao=0.3, misch=.8, note='Kisten aus trockenem Zedernholz mit blanken Kanten, Lapisbändern und Messingecken, Sand in den Ecken; offene Kiste mit Papyrusrollen; Tuch weht')
def kisten(a):
    a += kiste(0.94, 0.66, 0.94, 71, 0).r(0, 3, 0).t(-0.98, 0, 0.0) + kiste(0.90, 0.64, 0.92, 72, 1, offen=nah()).r(0, -4, 0).t(1.00, 0, 0.02); a += kiste(0.92, 0.65, 0.92, 73, 2).t(0.0, 0, -0.03); a += kiste(0.90, 0.63, 0.88, 74, 3).r(0, -3, 0).t(-0.42, 0.665, -0.02)
    if nah():
        a += sandflaeche(lambda u, v: np.stack([(u - 0.5) * 0.80, je(voll=0.13, pc=0.13, q=0.56) + 0.05 * np.sin(5 * u + 1) * np.sin(4 * v) + 0.07 * np.abs(2 * u - 1) ** 3 + 0.05 * np.abs(2 * v - 1) ** 3, (v - 0.5) * 0.82], -1), je(voll=20, pc=5, q=2), je(voll=20, pc=5, q=2), 70, '#f0d2a0').r(0, -4, 0).t(1.0, 0, 0.02); g = rng(75)
        for i in range(je(voll=15, pc=5, q=4)): p = A(1.0 + g.uniform(-0.26, 0.26), je(voll=0.24, pc=0.24, q=0.50) + 0.09 * (i % 4) * je(voll=1, pc=1, q=0.4), 0.02 + g.uniform(-0.24, 0.24)); w = g.uniform(0, 180); l = g.uniform(0.40, 0.60); q = rohr([(-l / 2, 0, 0), (l / 2, 0, 0)], je(voll=0.045, pc=0.045, q=0.055), seg(14, 6, 5), 'papier', '#f6e2b0') + (sum((dreh([(0.046, -0.02), (0.052, 0), (0.046, 0.02)], seg(14, 6), 'samt', [KARNEOL, LAPIS, TUER][i % 3], laengs=False).r(0, 0, 90).t(x, 0, 0) for x in (-0.03, 0.03)), M()) if S.art != 'q' else M()); a += q.r(0, w, g.uniform(-22, 32) * je(voll=1, pc=1, q=0.5)).t(*p)
        a += krug(0.42, 0, TUERKIS).r(-14, 0, 12).t(1.25, je(voll=0.30, pc=0.30, q=0.48), -0.18); a += sack(0.42, 76).t(0.42, 0.66, -0.12)
        if S.art != 'q': a += seil([(-1.30, 0.67, 0.46), (-1.32, 0.40, 0.55), (-1.22, 0.10, 0.56), (-1.05, 0.012, 0.58), (-0.85, 0.015, 0.60)], 0.014)
        a += sum((eckkeil(l, 0.10, t, 80 + k).r(0, w, 0).t(x, -0.004, z) for k, (l, t, w, x, z) in enumerate(((1.30, 0.12, 2, -0.72, 0.46), (0.86, 0.13, -4, 0.98, 0.475), (0.80, 0.12, 90, 1.44, 0.03), (2.60, 0.13, 180, 0.0, -0.475), (0.80, 0.11, -90, -1.45, 0.0)))), M())
    x0 = -0.42; T = bahn(lambda u, v: np.stack([x0 + (u - 0.5) * 0.52, 1.318 + 0.004 * np.sin(u * 9), -0.42 + 0.86 * v], -1), je(voll=8, pc=2, q=1), je(voll=8, pc=2, q=1), LAPIS, (0, 1, 0), False); a += T if nah() else M(); a.tuch(fahnennetz(0.52, 0.52, LAPIS, 77).t(x0, 1.316, 0.455), 0.022, 3, (0, 0, 1), 1.316); an_mass(a, (-1.48, -0.02, -0.53), (1.48, 1.33, 0.63))


# ------------------------------------------------------------------ Brunnen, Karren, Stand
def ringmauer(r0, r1, y0, y1, n, seed, farben, versatz=0.0, f=0.018):
    """Ring aus Keilsteinen."""
    g = rng(seed); n = je(voll=n, pc=n, q=max(7, n // 2), pcf=7, qf=6); m = M(); rm = (r0 + r1) / 2; b = TAU * rm / n; h = y1 - y0
    f = f if S.art == 'voll' or (f > 0.025 and S.art == 'pc') else 0.0
    for i in range(n):
        q = block(b * (0.985 if S.art in ('voll', 'pc') else 1.0), h - (0.010 if nah() else 0), r1 - r0, seed + i, farben[i % len(farben)], f, je(voll=5, pc=1, q=0), 'stein', ohne='-y', bahn=je(voll=0.8, pc=0.8, q=2.4, pcf=2.4, qf=2.4), fein=0.4); q.P[:, 0] *= (rm + q.P[:, 2]) / rm
        if S.art == 'voll': q.P[:, 2] += (np.sqrt(np.maximum(0, 1 - (q.P[:, 0] / (rm + q.P[:, 2] * 0.5)) ** 2)) - np.cos(np.pi / n)) * r1 * 0.0
        m = m + q.t(0, y0 + h / 2, rm * np.cos(np.pi / n) + g.uniform(-0.006, 0.006) * nah()).r(0, np.degrees((i + versatz) * TAU / n), 0)
    return m


@modell('Brunnen', 'Papyrusbrunnen', G, 'SG_Brunnen', stufen=2, ao=0.4, misch=1.2, note='Eimer schwingt am Seil über der Winde; Wasser als eigenes Teil „DG_Brunnen_Wasser“')
def brunnen(a):
    F = ['#fff2dc', '#f0d4b0', '#e8c8a4']; a += ringmauer(0.69, 0.938, 0, 0.26, 14, 81, ['#dca880', '#c88c64', '#e4b890']) + ringmauer(0.71, 0.908, 0.26, 0.52, 14, 82, F, 0.5) + ringmauer(0.69, 0.943, 0.52, 0.70, 14, 83, F, 0.0, 0.03) if nah() else dreh([(0.93, 0), (0.93, 0.70), (0.70, 0.70), (0.70, 0.45)], seg(12, 12, 10, 10, 8), 'stein', '#e8c4a0', hart=30, laengs=False) + (dreh([(0.945, 0.31), (0.945, 0.47)], seg(12, 12, 10, 10, 8), lack(TUERKIS)[0], TUERKIS, laengs=False) if S.art == 'pcf' else M())
    if nah():
        a += friesring(0.938, 0.39, 0.15, 'borte', je(voll=56, pc=20, q=12), g=0.3); st, gl = lack(TUERKIS)
        for y in (0.30, 0.48): a += dreh([(0.905, y - 0.018), (0.948, y - 0.012), (0.948, y + 0.012), (0.905, y + 0.018)], seg(56, 20, 12), st, TUERKIS, gl, hart=30, laengs=False)
        a += dreh([(0.715, 0.05), (0.715, 0.55)], seg(44, 16, 10), 'mauer', '#a87c5c', hohl=True, laengs=False)
    for s in (-1, 1):
        a += saeule(1.72, 0.105, 84 + s, stiele=6).t(s * 0.80, 0.66, 0) if nah() else rohr([(s * 0.8, 0.6, 0), (s * 0.8, 2.4, 0)], 0.09, 4 / S.q, 'stein', HELLS)
    a += block(1.98, 0.16, 0.30, 86, '#c07c48', 0.02, je(voll=5, pc=2, q=0), 'eiche', bahn=0.3, lf=S.art == 'q').t(0, 2.46, 0) + block(1.80, 0.22, 0.24, 87, HOLZD, 0.02, je(voll=4, pc=1, q=0), 'eiche', bahn=0.3).t(0, 2.64, 0)
    if nah():
        a += fluegelsonne_(1.10, 0.20).t(0, 2.64, 0.125) if S.art in ('voll', 'pc') else M(); a += sum((zier_(1.98, 0.03, 0.02, GOLD).t(0, y, 0.155) for y in (2.40, 2.52)), M()) + zier_(1.84, 0.035, 0.27, GOLD).t(0, 2.765, 0)
        a += rohr([(-0.70, 2.18, 0), (0.70, 2.18, 0)], 0.030, seg(12, 6, 4), 'eiche', HOLZH) + rohr([(-0.13, 2.18, 0), (0.13, 2.18, 0)], 0.055, seg(16, 8, 5), 'eiche', HOLZ); a += sum((dreh([(0.055, -0.012), (0.085, 0), (0.055, 0.012)], seg(16, 8, 5), 'metall', GOLD, 1.0, laengs=False).r(0, 0, 90).t(s * 0.14, 2.18, 0) for s in (-1, 1)), M())
        if S.art == 'voll': th = np.linspace(0, TAU * 7, 100); a += rohr(np.stack([-0.10 + 0.20 * th / th[-1], 2.18 + 0.064 * np.cos(th), 0.064 * np.sin(th)], 1), 0.012, 6, 'seil', KORDEL)
    ei = gefaess([(0, 0), (0.105, 0), (0.115, 0.02), (0.150, 0.24), (0.158, 0.25), (0.150, 0.255), (0.135, 0.24), (0.10, 0.04)], '#c8783c', 30, [(0.06, 0.025, GOLD), (0.20, 0.025, GOLD)], 'eiche', 0.0) + dreh([(0.135, 0.19), (0, 0.19)], seg(18, 8, 5), 'weiss', '#58c8cc', 0.6, laengs=False)
    ei = ei + rohr([(0.150 * np.cos(t), 0.235 + 0.13 * np.sin(t), 0) for t in np.linspace(0, np.pi, je(voll=15, pc=7, q=4))], 0.009, seg(7, 4, 3), 'metall', GOLD, 1.0); a.teil(ei.t(0, 1.02, 0) + seil([(0, 1.38, 0), (0, 1.75, 0), (0, 2.14, 0)], 0.014) + (kugel(0.026, seg(10, 5, 4), 'seil', KORDEL).t(0, 1.40, 0) if nah() else M()), (0, 2.16, 0), pendelt(5, 2, (1, 0, 0)))
    n = je(voll=48, pc=18, q=12, pcf=8, qf=6); w = np.linspace(0, TAU, n + 1)[:-1]; P = np.vstack([[0, 0.479, 0], np.stack([np.cos(w) * 0.73, 0 * w + 0.479, np.sin(w) * 0.73], 1)]); i = np.arange(n); a.teil(M(P, np.tile([0, 1.0, 0], (n + 1, 1)), uv('weiss', P[:, 0], P[:, 2]), np.vstack([lin('#1f94a8'), np.tile(lin('#5cd0d0'), (n, 1))]), None, np.stack([0 * i, 1 + (i + 1) % n, 1 + i], 1)).stoff('wasser'), (0, 0.479, 0), None, name='DG_Brunnen_Wasser')
def fluegelsonne_(b, h): return sum((q for q in fluegelsonne(b, h, 0.02, 'atlas', False, 7) if q is not None), M())


def speichenrad(r, b=0.08, n=8, c=HOLZ):
    """Speichenrad in der xy-Ebene mit Messingreifen und verzierter Nabe, Mitte im Ursprung."""
    k = seg(48, 20, 9, 7, 6)
    if S.art in ('q', 'pcf', 'qf'): return dreh([(r * .80, -b / 2), (r, -b / 2), (r, b / 2), (r * .80, b / 2)], k, 'eiche', c, hart=30, laengs=False).r(90, 0, 0) + sum((block(r * .84, r * .075, b * .6, 3, HOLZH, 0, 0, 'eiche', bahn=.2).t(r * .45, 0, 0).r(0, 0, np.degrees(w)) for w in np.arange(n) * TAU / n), M()) + (dreh([(r * .15, -b), (r * .15, b), (0, b)], seg(18, 8, 5), 'eiche', HOLZH, laengs=False).r(90, 0, 0) if nah() else M())
    m = dreh([(r * .82, -b / 2), (r * .955, -b / 2), (r * .955, b / 2), (r * .82, b / 2), (r * .82, -b / 2)], k, 'eiche', c, hart=30) + dreh([(r * .95, -b * .56), (r, -b * .52), (r, b * .52), (r * .95, b * .56)], k, 'metall', '#b08850', .8, hart=30, laengs=False) + dreh(spline([(0, -b), (r * .10, -b * .95), (r * .17, -b * .6), (r * .17, b * .6), (r * .10, b * .95), (0, b)], je(voll=3, pc=1, q=1)), seg(18, 8, 5), 'eiche', HOLZH, hart=60)
    if nah(): m = m + sum((dreh([(r * .172, y - .012), (r * .195, y), (r * .172, y + .012)], seg(18, 8, 5), 'metall', GOLD, 1.0, laengs=False) for y in (-b * .35, b * .35)), M())
    m = m.r(90, 0, 0); m = m + sum((rohr([(np.cos(w) * r * .12, np.sin(w) * r * .12, 0), (np.cos(w) * r * .5, np.sin(w) * r * .5, 0), (np.cos(w) * r * .86, np.sin(w) * r * .86, 0)], lambda t: r * (.048 - .014 * np.sin(t * np.pi)), seg(9, 5, 3), 'eiche', HOLZH) for w in np.arange(n) * TAU / n), M())
    if S.art == 'voll': m = m + viele(kugel(0.011, 7, 'metall', GOLD, 1.0), [(np.cos(w) * r * .89, np.sin(w) * r * .89, z * b * .5) for w in (np.arange(n) + .5) * TAU / n for z in (-1, 1)]) + sum((rohr([(np.cos(w) * r * q, np.sin(w) * r * q, 0) for q in (.44, .56)], r * .052, 9, 'samt', [KARNEOL, LAPIS, TUER, KARNEOL][i % 4]) for i, w in enumerate(np.arange(n) * TAU / n)), M())
    return m


@modell('Handkarren', 'Handkarren', G, 'SG_Handkarren', stufen=2, ao=0.3, note='Speichenräder, Ladung aus Säcken, Krug und Teppichrolle; Laterne schaukelt, Räder ruckeln')
def handkarren(a):
    hx0, hx1, y0 = -0.60, 0.62, 0.60; g = rng(91)
    for z in np.linspace(-0.36, 0.36, je(voll=6, pc=4, q=2, pcf=1, qf=1)): b = 0.88 / je(voll=6, pc=4, q=2, pcf=1, qf=1); a += brett((hx0, y0, z if nah() else 0), (hx1, y0, z if nah() else 0), b * 0.97, 0.03, [HOLZ, HOLZH, '#a4683a'][int(g.integers(3))], (0, 1, 0))
    for s in (-1, 1):
        k = je(voll=3, pc=2, q=1); hb = 0.34 / k
        for i in range(k): a += brett((hx0, y0 + 0.05 + (i + 0.5) * hb, s * 0.44), (hx1, y0 + 0.05 + (i + 0.5) * hb, s * 0.44), hb * 0.94, 0.024, [HOLZH, HOLZ][i % 2], (0, 0, s))
        if nah(): a += sum((brett((x, y0 - 0.04, s * 0.465), (x, y0 + 0.42, s * 0.465), 0.055, 0.026, HOLZD, (0, 0, s)) for x in (hx0 + 0.06, 0.0, hx1 - 0.06)), M()) + nagel([(x, y, s * 0.488) for x in (hx0 + 0.06, 0.0, hx1 - 0.06) for y in (y0 + 0.10, y0 + 0.34)], 0.012); a += (zier(1.22, 0.030, 0.012, GOLD).r(0, 0 if s > 0 else 180, 0).t(0.01, y0 + 0.405, s * 0.455) if S.art != 'q' else M())
        a += rohr(spline([(-0.45, y0 - 0.06, s * 0.36), (0.55, y0 - 0.05, s * 0.36), (1.10, y0 - 0.03, s * 0.31), (1.58, y0 + 0.02, s * 0.28)][::je(voll=1, pc=1, q=1, pcf=3, qf=3)], je(voll=5, pc=1, q=1)), lambda t: 0.036 - 0.010 * t, seg(12, 6, 4), 'eiche', HOLZD); a += rohr([(1.42, y0 + 0.004, s * 0.292), (1.60, y0 + 0.022, s * 0.28)], 0.032, seg(12, 6, 4), 'leder', '#a05030') if nah() else M()
        a.teil(speichenrad(0.525, 0.075, je(voll=8, pc=8, q=6, pcf=4, qf=4)).t(0, 0.495, s * 0.555), (0, 0.495, s * 0.555), pendelt(3, 2, (0, 0, 1)))
    for x in (hx0, hx1): a += brett((x, y0 + 0.16, -0.44), (x, y0 + 0.16, 0.44), 0.26, 0.024, HOLZ, (np.sign(x), 0, 0))
    a += rohr([(0, 0.495, -0.60), (0, 0.495, 0.60)], 0.030, seg(10, 5, 4), 'eiche', HOLZD) + (sum((brett((x, y0 - 0.03, -0.42), (x, y0 - 0.03, 0.42), 0.06, 0.05, HOLZD, (0, 1, 0)) for x in (-0.4, 0.0, 0.45)), M()) if nah() else M())
    if nah(): a += brett((0.70, 0.0, 0.0), (0.66, y0 - 0.04, 0.0), 0.05, 0.05, HOLZD)
    if S.art in ('voll', 'pc'):
        a += sack(0.40, 92).t(-0.38, y0 + 0.02, 0.20) + sack(0.38, 93, '#c8a070').t(-0.36, y0 + 0.02, -0.20) + krug(0.42, 0, TUERKIS).r(0, 30, 0).t(0.08, y0 + 0.02, 0.24); ro = M()
        for i, (r, c) in enumerate(((0.095, ROTT), (0.078, LEIN), (0.060, LAPIS), (0.040, GOLD))): ro = ro + rohr([(-0.40 - 0.004 * i, 0, 0), (0.40 + 0.004 * i, 0, 0)], r, seg(22, 9), 'samt', c)
        ro = ro + sum((rohr([(x + 0.012 * np.cos(t * 0), 0.099 * np.sin(t), 0.099 * np.cos(t)) for t in np.linspace(0, TAU, je(voll=17, pc=8))], 0.010, 5, 'seil', KORDEL, zu=False) for x in (-0.2, 0.2)), M()); a += ro.r(0, 82, 10).t(0.42, y0 + 0.13, -0.02)
        a.teil(haengelampe(0.24).t(-0.63, 0.86, 0.36) + seil([(-0.63, 0.86, 0.36), (-0.63, 0.955, 0.36)], 0.006), (-0.63, 0.955, 0.36), pendelt(8, 3, (0, 0, 1))); a += rohr([(-0.58, 0.94, 0.42), (-0.645, 0.965, 0.36)], 0.010, 6, 'metall', GOLD, 1.0)
    an_mass(a, (-0.72, -0.03, -0.622), (1.616, 1.08, 0.632))


@modell('Marktstand', 'Marktstand', G, 'SG_Marktstand', stufen=2, ao=0.35, note='Gewürze, Früchte, Krüge und Waage unter gestreiftem Tuch; Dach weht, Waage und Lampe pendeln')
def marktstand(a):
    X, Zt, Hh, Hf = 1.06, 0.55, 1.98, 2.40; dachh = lambda x: Hf - (Hf - Hh) * np.abs(x) / X - 0.045 * np.sin(np.pi * np.clip(np.abs(x) / X, 0, 1))
    for sx in (-1, 1):
        for sz in (-1, 1): a += pfosten((sx * X, 0, sz * Zt), Hh, 0.036)
    for s in (-1, 1): a += brett((-X, Hh - 0.03, s * Zt), (X, Hh - 0.03, s * Zt), 0.045, 0.04, HOLZD) if nah() else M(); a += brett((s * X, Hh - 0.03, -Zt), (s * X, Hh - 0.03, Zt), 0.045, 0.04, HOLZD) if nah() else M()
    a += brett((0, Hf - 0.03, -0.62), (0, Hf - 0.03, 0.62), 0.05, 0.04, HOLZ, (1, 0, 0)); a += sum((brett((0, Hh - 0.03, s * Zt), (0, Hf - 0.05, s * Zt), 0.04, 0.035, HOLZD) for s in (-1, 1)), M()) if nah() else M()
    FB = [LEIN, TUER, WEIN, ROTT, LEIN, TUER] if nah() else [LEIN, ROTT, TUER]; T = M()
    for s in (-1, 1): T = T + streifenbahn(lambda u, v: np.stack([s * u * X * 1.075, dachh(u * X * 1.075), (-0.67 + 1.34 * v) + 0 * u], -1), FB, je(voll=4, pc=2, q=1), je(voll=14, pc=4, q=1), (0, 1, 0))
    if nah():
        zb = je(voll=8, pc=5, q=4); vi = je(voll=6, pc=2, q=1); vj = je(voll=3, pc=1, q=1)
        for s in (-1, 1):
            for i in range(zb): T = T + bahn(lambda u, v: np.stack([0 * u + s * X * 1.076 + s * 0.006 + 0.014 * s * v * np.sin(u * 6), dachh(X * 1.075) - v * (0.05 + 0.11 * np.sin(np.pi * u) ** 0.7), -0.67 + 1.34 * (i + u) / zb], -1), vi, vj, [ROTT, LEIN, TUER][i % 3], (s, 0, 0))
            for i in range(je(voll=12, pc=9, q=6)): k = je(voll=12, pc=9, q=6); T = T + bahn(lambda u, v: (lambda x: np.stack([x, dachh(x) - v * (0.05 + 0.10 * np.sin(np.pi * u) ** 0.7), 0 * x + s * (0.675 + 0.010 * v * np.sin(u * 6))], -1))((-1 + 2 * (i + u) / k) * X * 1.075), vi, vj, [ROTT, LEIN, TUER][i % 3], (0, 0, s))
        if S.art == 'voll': T = T + sum((rohr([(x, dachh(x) + 0.004, s * 0.680) for x in np.linspace(-X * 1.075, X * 1.075, 33)], 0.010, 6, 'metall', GOLD, 1.0) for s in (-1, 1)), M())
    a.tuch(T, 0.016, 3, (0, 1, 0.3), 1.2)
    a += block(2.06, 0.055, 1.02, 101, HOLZH, 0.008, je(voll=4, pc=1, q=0), 'eiche', bahn=0.34, lf=S.art == 'q').t(0, 0.925, 0)
    for s in (-1, 1): a += feld4((-1.0, -0.075, 0), (1.0, -0.075, 0), (1.0, 0.075, 0), (-1.0, 0.075, 0), 'hiero', HELLS, 0.15, 1, streu=0).r(0, 180, 0).t(0, 0.82, -0.50) if s < 0 and S.art == 'pc' else inschrift(2.0, 0.15, 102 + s, je(voll=15, pc=7), HELLS, LAPIS, 0.010).r(0, 0 if s > 0 else 180, 0).t(0, 0.82, s * 0.50) if S.art not in ('pcf', 'qf') else M(); a += block(0.02, 0.15, 1.0, 5, LAPIS, 0, 0, 'email', bahn=0.4).t(s * 1.0, 0.82, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): a += dreh([(0.11, 0), (0.115, 0.04), (0.075, 0.12), (0.060, 0.45), (0.085, 0.68), (0.11, 0.75)] if S.art in ('voll', 'pc') else [(0.11, 0), (0.07, 0.4), (0.11, 0.75)], seg(20, 8, 5, 4, 3), lack(LAPIS)[0], LAPIS, lack(LAPIS)[1], hart=50, laengs=False).t(sx * 0.86, 0, sz * 0.36)
    y = 0.955
    if S.art in ('voll', 'pc', 'q'):
        la = bahn(lambda u, v: np.stack([(u - 0.5) * 0.62, 0.957 + 0 * u, -0.515 + 1.03 * v], -1), 2, 4, ROTT, (0, 1, 0), False); a += la; a.tuch(fahnennetz(0.62, 0.42, ROTT, 105, 'sonne').t(0, 0.957, 0.522), 0.020, 4, (0, 0, 1), 0.957); g = rng(106)
        for i, (x, z, c, c2) in enumerate(((-0.86, 0.30, '#e8481c', '#ffb03c'), (-0.60, 0.33, '#f0b020', '#ffe88a'), (-0.36, 0.30, '#5a9a34', '#c8e07a'), (-0.74, 0.08, '#8a3a1c', '#d89058'))[:je(voll=4, pc=4, q=2)]):   # Gewürzschalen
            a += topf([(0, 0), (0.05, 0), (0.105, 0.045), (0.118, 0.075), (0.108, 0.072), (0.06, 0.03)], HOLZH if i % 2 else TUERKIS, je(voll=24, pc=16), [(0.055, 0.014, GOLD)] if S.art in ('voll', 'pc') else []).t(x, y, z); ko = dreh(spline([(0.108, 0.062), (0.075, 0.105), (0.030, 0.155), (0, 0.165)], je(voll=3, pc=1, q=1)), seg(24, 9, 6), 'sand', c, laengs=False); ko.C = ko.C * 0 + rampe([c, c2], (ko.P[:, 1] - 0.06) / 0.10); a += ko.t(x, y, z)
        for i, (x, z, h, ar, c) in enumerate(((0.80, 0.24, 0.40, 0, KARNEOL), (0.58, 0.30, 0.34, 1, TUERKIS), (0.84, -0.08, 0.46, 0, GOLD), (0.60, -0.26, 0.30, 2, LAPIS), (-0.84, -0.28, 0.42, 0, '#c86a3a'), (-0.56, -0.30, 0.28, 2, KARNEOL))[:je(voll=6, pc=4, q=1)]): a += krug(h, ar, c, 'borte' if i % 2 else 'gold', GOLD if c != GOLD else LAPIS, je(voll=24, pc=20)).r(0, 50 * i, 0).t(x, y, z)
        if S.art != 'q':
            a += topf([(0, 0), (0.09, 0), (0.17, 0.045), (0.185, 0.07), (0.172, 0.068), (0.10, 0.03)], '#c8904c', je(voll=26, pc=20), [(0.05, 0.016, GOLD)], 'seil').t(0.02, y, -0.18); z = je(voll=14, pc=10); w = np.arange(z) * 2.4; r = 0.032 * np.sqrt(np.arange(z)); a += viele(kugel(0.042, seg(12, 6), 'bluete', '#ffffff') + (dreh([(0.010, 0.038), (0.018, 0.056)], 6, 'bluete', '#e8a060', laengs=False) if S.art == 'voll' else M()), np.stack([0.02 + np.cos(w) * r, y + 0.115 - 0.36 * r, -0.18 + np.sin(w) * r], 1), achsen(g.normal(0, 0.3, (z, 3)) + [0, 1, 0]), 1.0, rampe(['#a81c30', '#e8503c', '#f0983c'], g.uniform(0, 1, z)))
            for i in range(4): a += kugel(0.075, seg(16, 7), 'bluete', '#e0a458').s_(1.25, 0.55, 1).t(0.22 + 0.05 * (i % 2), y + 0.03 + 0.045 * (i // 2), 0.28 - 0.13 * (i % 2))
    if S.art in ('voll', 'pc'):   # Waage und Lampe hängen am Balken
        p = (0.36, Hh - 0.05, 0.50); w = rohr([(0.36 - 0.17, 1.62, 0.50), (0.36 + 0.17, 1.62, 0.50)], 0.008, 6, 'metall', GOLD, 1.0) + seil([(0.36, 1.62, 0.50), (0.36, 1.92, 0.50)], 0.005)
        for s in (-1, 1): q = A(0.36 + s * 0.165, 1.62, 0.50); w = w + sum((rohr([q, q + A(np.cos(v) * 0.075, -0.20, np.sin(v) * 0.075)], 0.0035, 3, 'metall', GOLD, 1.0) for v in (0.5, 2.6, 4.7)), M()) + dreh([(0, 0), (0.06, 0.010), (0.082, 0.032), (0.076, 0.030), (0, 0.010)], seg(20, 8), 'metall', GOLD, 1.0, laengs=False).t(*(q - A(0, 0.225, 0)))
        a.teil(w, p, pendelt(6, 3, (0, 0, 1))); a.teil(haengelampe(0.30).t(-0.45, 1.72, 0.50) + seil([(-0.45, 1.72, 0.50), (-0.45, 1.93, 0.50)], 0.006), (-0.45, 1.93, 0.50), pendelt(7, 2, (0, 0, 1), ph=0.3))
        for i, x in enumerate((-0.86, -0.72, 0.80)[:je(voll=3, pc=2)]):   # Bünde aus Zwiebeln und Kräutern
            for j in range(je(voll=7, pc=3)): v = j * 2.4; a += kugel(0.030, seg(10, 5), 'bluete', ['#e8c890', '#b84838', '#f0d8a0'][i]).s_(1, 1.2, 1).t(x + np.cos(v) * 0.026, 1.86 - 0.036 * j, 0.50 + np.sin(v) * 0.026)
    an_mass(a, (-1.166, 0, -0.697), (1.166, 2.444, 0.697))


@modell('Laterne', 'Weglaterne', G, 'SG_Laterne', stufen=2, ao=0.2, note='Lapissockel, bemalter Pfosten, durchbrochene Goldlaterne schaukelt und leuchtet')
def laterne(a):
    a += staender(0.36, 0.23, 0.17, 111, LAPIS, 8, stoff='email'); a += pfosten((0, 0.32, 0), 2.38, 0.055, HOLZ); a += rohr(spline([(-0.10, 2.60, 0), (0.25, 2.62, 0), (0.55, 2.66, 0), (0.70, 2.72, 0), (0.745, 2.68, 0), (0.70, 2.65, 0)] if S.art in ('voll', 'pc') else [(-0.10, 2.62, 0), (0.70, 2.70, 0)], je(voll=6, pc=2, q=1)), lambda t: 0.034 - 0.018 * t, seg(12, 6, 4), 'metall', GOLD, 1.0); a += rohr(spline([(0.05, 2.12, 0), (0.12, 2.36, 0), (0.42, 2.62, 0)], je(voll=6, pc=2, q=1)), 0.020, seg(10, 5, 3), 'metall', GOLD, 1.0)
    if S.art in ('voll', 'pc'): a += uraeus(0.26).r(0, 90, 0).t(0.085, 2.22, 0) + rohr([(0.13 + 0.035 * np.cos(t), 2.52 + 0.035 * np.sin(t), 0) for t in np.linspace(0, TAU, 13)], 0.008, 5, 'metall', GOLD, 1.0, zu=False)
    if S.art == 'voll': a += viele(edelstein(0.022, TUERKIS), [(np.sin(w) * 0.062, 1.30, np.cos(w) * 0.062) for w in np.arange(4) * TAU / 4], np.stack([rot(0, np.degrees(w), 0) for w in np.arange(4) * TAU / 4])) + wehenkreis(0.22, 0.12, 0.05, 112)
    L = haengelampe(je(voll=0.56, pc=0.56, q=0.56), GOLD).t(0.60, 2.54, 0) + (sum((rohr([(0.60 + 0.016 * np.cos(t) * (i % 2), 2.555 + 0.030 * i + 0.022 * np.sin(t), 0.016 * np.cos(t) * ((i + 1) % 2)) for t in np.linspace(0, TAU, 9)], 0.005, 5, 'metall', GOLD, 1.0, zu=False) for i in range(5)), M()) if S.art == 'voll' else rohr([(0.60, 2.53, 0), (0.60, 2.68, 0)], 0.008, 3 / S.q, 'metall', GOLD, 1.0)); a.teil(L, (0.60, 2.68, 0), pendelt(6, 2, (0, 0, 1))); an_mass(a, (-0.27, 0, -0.26), (0.77, 2.77, 0.26))


@modell('Kamel', 'Lastkamel', G, 'SG_Kamel', stufen=2, ao=0.45, note='Kaut, dreht den Kopf, wedelt mit dem Schwanz und zuckt mit den Ohren; Sattel, Decke, Krüge und Quasten')
def kamel(a):
    F1, F2, F3 = '#e0a864', '#f6d8a4', '#a86c38'
    def malen(P, N, C, Gl): y = P[:, 1]; b = np.clip((0.95 - y) / 0.35, 0, 1) * np.clip(-N[:, 1] + 0.4, 0, 1); k = np.exp(-((y - 0.44) / 0.05) ** 2) * 0.55 + np.clip((0.09 - y) / 0.04, 0, 1) * 0.7 + 0.45 * np.clip((y - 1.36) / 0.15, 0, 1) * (np.abs(P[:, 2]) < 0.6); k = np.clip(k, 0, 1)[:, None]; b = b[:, None]; c = lin(F1) * (1 - b) + lin(F2) * b; c = c * (1 - k) + lin(F3) * k; return c * (0.90 + 0.14 * np.clip(N[:, 1:2], -1, 1) + 0.10 * rauschen(P, 9, 121, 3)[:, None]), Gl
    fell = (lambda P: 0.010 * rauschen(P * [1.6, 0.6, 1.0], 11, 122, 3) + 0.022 * np.clip((P[:, 1] - 1.22) / 0.2, 0, 1) * rauschen(P * [1.5, 0.7, 1.5], 9, 123, 2)) if S.art == 'voll' else None
    g = gruppe(0.10); c = '#ffffff'; g.kette('k', [(0, 1.00, -0.60, 0.225), (0, 1.02, -0.25, 0.285), (0, 0.98, 0.15, 0.300), (0, 0.98, 0.48, 0.245)], c, k=0.12, sx=0.92); g.kette('k', [(0, 1.18, -0.12, 0.23), (0, 1.36, -0.08, 0.15), (0, 1.44, -0.07, 0.075)], c, k=0.14); g.ei('k', (0, 0.90, 0.60), (0.17, 0.20, 0.17), c, k=0.12)
    for s in (-1, 1):
        g.kette('k', [(s * 0.14, 0.94, 0.42, 0.135), (s * 0.165, 0.68, 0.44, 0.085), (s * 0.17, 0.44, 0.43, 0.066), (s * 0.17, 0.41, 0.435, 0.060), (s * 0.17, 0.12, 0.42, 0.040), (s * 0.17, 0.06, 0.44, 0.045)], c, k=0.05); g.kette('k', [(s * 0.13, 0.98, -0.52, 0.165), (s * 0.165, 0.72, -0.50, 0.110), (s * 0.17, 0.50, -0.60, 0.068), (s * 0.17, 0.45, -0.62, 0.062), (s * 0.17, 0.12, -0.55, 0.042), (s * 0.17, 0.06, -0.53, 0.045)], c, k=0.05)
        for z in (0.48, -0.49): g.ei('k', (s * 0.17, 0.028, z), (0.070, 0.034, 0.095), c, k=0.03)
    a += bildwerk(g, (-0.42, -0.01, -0.90), (0.42, 1.60, 0.82), 0.020, (24000, 1560, 420, 170, 100), 'samt', 0.9, fell, malen, 0.0, 124)
    # Hals und Kopf: ein Teil, Drehpunkt an der Brust
    h = gruppe(0.06); h.kette('k', [(0, 0.98, 0.50, 0.165), (0, 0.90, 0.78, 0.135), (0, 1.02, 1.02, 0.108), (0, 1.32, 1.17, 0.088), (0, 1.56, 1.22, 0.085)], c, k=0.08, sx=0.88); h.kette('k', [(0, 1.60, 1.22, 0.110), (0, 1.62, 1.36, 0.100), (0, 1.575, 1.54, 0.072), (0, 1.545, 1.68, 0.066)], c, k=0.06, sx=0.90); h.ei('k', (0, 1.55, 1.73), (0.058, 0.048, 0.052), c, k=0.04)
    for s in (-1, 1): h.ei('k', (s * 0.062, 1.665, 1.36), (0.036, 0.030, 0.055), c, k=0.04); h.ei('k', (s * 0.095, 1.625, 1.385), 0.030, c, k=0.015, op=1); h.ei('k', (s * 0.028, 1.575, 1.775), (0.010, 0.016, 0.012), c, k=0.008, op=1)
    h.quader('k', (0, 1.505, 1.70), (0.10, 0.006, 0.10), 0.003, c, k=0.01, op=1)
    def malk(P, N, C, Gl): k = np.clip((P[:, 2] - 1.58) / 0.12, 0, 1) * 0.55; au = np.exp(-(np.minimum(np.linalg.norm(P - A(0.095, 1.625, 1.385), axis=1), np.linalg.norm(P - A(-0.095, 1.625, 1.385), axis=1)) / 0.045) ** 2) * 0.6; o = np.clip((P[:, 1] - 1.67) / 0.05, 0, 1) * (P[:, 2] < 1.40) * 0.6; q = np.clip(np.maximum(k * 0.4, np.maximum(au, o)), 0, 1)[:, None]; v = np.clip((0.95 - P[:, 1]) / 0.3, 0, 1)[:, None] * 0.5; col = lin(F1) * (1 - q) + lin(F3) * q; col = col * (1 - v * 0.4) + lin(F2) * v * 0.4; col = col * (1 - k[:, None]) + lin('#eac090') * k[:, None]; return col * (0.90 + 0.14 * np.clip(N[:, 1:2], -1, 1) + 0.10 * rauschen(P, 11, 125, 3)[:, None]), Gl
    kopf = bildwerk(h, (-0.22, 0.70, 0.28), (0.22, 1.80, 1.84), 0.0125, (15000, 950, 220, 80, 50), 'samt', 0.9, (lambda P: 0.007 * rauschen(P * [1.6, 0.7, 1.0], 13, 126, 3)) if S.art == 'voll' else None, malk, 0.0, 127, kein_unten=False)
    PIV = (0, 0.95, 0.55); AX = norm(A(0.45, 1.0, 0.0)); dreh_ = lambda **k: Motion('starr', osc=9, osc_c=1, axis=tuple(AX), **k)
    if nah():
        for s in (-1, 1): kopf = kopf + kugel(0.027, seg(16, 7, 5), 'weiss', '#241410', 0.9).t(s * 0.083, 1.627, 1.388) + (kugel(0.007, 7, 'weiss', '#ffffff', 1.0).t(s * 0.107, 1.640, 1.398) if S.art == 'voll' else M()); 
        if S.art == 'voll':   # Lider, Wimpern
            for s in (-1, 1): kopf = kopf + rohr([(s * 0.092, 1.625 + 0.028 * np.sin(t), 1.388 - 0.036 * np.cos(t)) for t in np.linspace(0.1, np.pi - 0.1, 11)], 0.011, 7, 'samt', F1); w = np.linspace(0.4, np.pi - 0.4, 12); kopf = kopf + sum((rohr([(s * 0.100, 1.627 + 0.034 * np.sin(t), 1.388 - 0.040 * np.cos(t)), (s * 0.128, 1.640 + 0.036 * np.sin(t), 1.390 - 0.052 * np.cos(t))], lambda q: 0.0028 * (1 - q) + 0.0006, 4, 'samt', '#5a341c') for t in w), M())
        hb = lambda P_, r, c_: rohr(P_, r, seg(8, 4, 3), 'leder' if c_ == KARNEOL else 'metall', c_, 0.2 if c_ == KARNEOL else 1.0, zu=False); ri = lambda y0, z0, rx, ry, t0, n: [(np.cos(t) * rx, y0 + np.sin(t) * ry * np.cos(t0), z0 + np.sin(t) * ry * np.sin(t0)) for t in np.linspace(0, TAU, n)]
        n = je(voll=33, pc=11, q=7); kopf = kopf + hb(ri(1.578, 1.555, 0.078, 0.084, 0.2, n), 0.0095, KARNEOL) + (hb(ri(1.62, 1.27, 0.112, 0.128, -0.15, n), 0.0095, KARNEOL) + sum((hb([(s * 0.076, 1.590, 1.555), (s * 0.100, 1.590, 1.42), (s * 0.110, 1.615, 1.28)], 0.0085, KARNEOL) for s in (-1, 1)), M()) if S.art != 'q' else M())
        if S.art in ('voll', 'pc'):
            kopf = kopf + sum((edelstein(0.020, TUERKIS).r(0, s * 90, 0).t(s * 0.108, 1.612, 1.28) for s in (-1, 1)), M()) + edelstein(0.022, KARNEOL).r(-50, 0, 0).t(0, 1.700, 1.42) + quaste((0, 1.49, 1.50), 0.10, KARNEOL, 0.014); kr = [(np.cos(t) * 0.150, 1.02 + np.sin(t) * 0.125, 0.90 + np.sin(t) * -0.085) for t in np.linspace(0, TAU, je(voll=41, pc=13))]; kopf = kopf + rohr(kr, 0.020, seg(9, 5), 'samt', LAPIS, zu=False) + sum((quaste((p[0], p[1] - 0.012, p[2] + 0.02), 0.09, [KARNEOL, TUER, GOLD][i % 3], 0.014) for i, p in enumerate(kr[len(kr) // 2 + 1:-1:je(voll=2, pc=2)])), M()) + kugel(0.032, seg(16, 7), 'metall', GOLD, 1.0).t(0, 0.845, 1.035)
        if S.art == 'voll':   # Haarschopf und Kehlbart
            r = rng(128); z = 90; P = np.stack([r.uniform(-0.055, 0.055, z), 1.70 + r.uniform(-0.01, 0.012, z), r.uniform(1.17, 1.32, z)], 1); O = np.stack([r.normal(0, 0.5, z), 0.5 + 0 * P[:, 0], -0.7 + r.normal(0, 0.3, z)], 1); kopf = kopf + blaetter(P, O, np.tile([0, 1.0, 0.3], (z, 1)), r.uniform(0.05, 0.09, z), np.full(z, 0.012), rampe([F3, F1], r.uniform(0, 1, z)), 'nadel', 1, 'samt', 'gras', 0.5, r, haeng=0.8); z = 130; t = r.uniform(0, 1, z); P = np.stack([r.uniform(-0.05, 0.05, z), np.interp(t, [0, 0.4, 0.75, 1], [0.795, 0.93, 1.22, 1.46]), np.interp(t, [0, 0.4, 0.75, 1], [0.86, 1.09, 1.245, 1.30])], 1); O = np.stack([r.normal(0, 0.2, z), -1 + 0 * t, 0.25 + r.normal(0, 0.2, z)], 1); kopf = kopf + blaetter(P, O, np.tile([0, 0.2, 1.0], (z, 1)), r.uniform(0.06, 0.12, z), np.full(z, 0.014), rampe([F3, F1, F2], r.uniform(0, 1, z)), 'nadel', 1, 'samt', 'gras', 0.5, r, haeng=0.3)
    a.teil(kopf, PIV, dreh_())
    # Unterkiefer folgt dem Kopf und kaut dabei
    if nah():
        u = gruppe(0.03); u.kette('k', [(0, 1.545, 1.42, 0.050), (0, 1.505, 1.56, 0.046), (0, 1.485, 1.70, 0.042)], c, k=0.03, sx=0.95); u.ei('k', (0, 1.480, 1.735), (0.044, 0.026, 0.034), c, k=0.03); ki = bildwerk(u, (-0.09, 1.40, 1.34), (0.09, 1.62, 1.80), 0.010, (2600, 240, 70, 40, 20), 'samt', 0.9, None, lambda P, N, C, Gl: (np.tile(lin('#e4b27c'), (len(P), 1)) * (0.9 + 0.14 * N[:, 1:2]), Gl), 0.0, 129, kein_unten=False); a.teil(ki, PIV, dreh_(bob=0.011, bob_c=15))
        for i, s in enumerate((-1, 1)):   # Ohren
            oh = dreh(spline([(0, 0), (0.024, 0.02), (0.030, 0.05), (0.016, 0.085), (0, 0.105)], je(voll=4, pc=1, q=1)), seg(12, 6, 4), 'samt', F1, laengs=False).s_(1, 1, 0.55) + (dreh(spline([(0, 0.012), (0.018, 0.025), (0.022, 0.05), (0.010, 0.078), (0, 0.09)], 3), 10, 'samt', '#f0b090', laengs=False).s_(1, 1, 0.45).t(0, 0, 0.008) if S.art == 'voll' else M()); a.teil(oh.r(-25, s * 30, -s * 38).t(s * 0.075, 1.685, 1.215), PIV, dreh_(bob=0.004, bob_c=9, ph=0.0))
    sw = rohr(spline([(0, 1.05, -0.80), (0, 0.98, -0.95), (0, 0.78, -1.02), (0.01, 0.62, -1.04)], je(voll=5, pc=2, q=1)), lambda t: 0.034 - 0.016 * t, seg(10, 5, 3), 'samt', F1)
    if S.art in ('voll', 'pc'): r = rng(130); z = je(voll=110, pc=16); w = r.uniform(0, TAU, z); sw = sw + blaetter(np.stack([0.01 + np.cos(w) * 0.014, 0.66 + r.uniform(-0.05, 0.05, z), -1.035 + np.sin(w) * 0.014], 1), np.stack([np.cos(w) * 0.25, -1 + 0 * w, np.sin(w) * 0.25 - 0.1], 1), np.stack([np.cos(w), 0.2 + 0 * w, np.sin(w)], 1), r.uniform(0.12, 0.24, z), np.full(z, je(voll=0.014, pc=0.035)), rampe(['#5a341c', F3], r.uniform(0, 1, z)), 'nadel', je(voll=1, pc=0), 'samt', 'gras', 0.5, r, haeng=0.2)
    else: sw = sw + dreh([(0.012, 0.66), (0.045, 0.52), (0, 0.42)], seg(8, 5, 3), 'samt', F3, laengs=False).t(0.01, 0, -1.04)
    a.teil(sw, (0, 1.04, -0.80), pendelt(16, 4, (0, 0, 1))) if S.art not in ('pcf', 'qf') else a.__iadd__(sw)
    # Decke, Sattel, Krüge
    ob = lambda x: 1.40 - 0.0 * x; nz, nu = je(voll=20, pc=6, q=3, pcf=2, qf=1), je(voll=40, pc=11, q=7, pcf=5, qf=4)
    def decke(k, y_ab, off): return lambda u, v: (lambda w, z: np.stack([np.sin(w) * np.interp(np.abs(w), [0, 0.7, 1.5, 2.2], [0.20, 0.30, 0.345, 0.375]) + 0 * z, np.where(np.abs(w) < 1.45, 1.02 + np.cos(w) * np.interp(np.abs(w), [0, 0.8, 1.45], [0.43, 0.40, 0.34]) * np.interp(np.abs(z + 0.08), [0, 0.18, 0.40], [1.0, 0.92, 0.72]), 1.02 + np.cos(1.45) * 0.34 - (np.abs(w) - 1.45) * y_ab) + off, z + 0.012 * np.sin(w * 6)], -1))((u * 2 - 1) * 2.05, -0.08 + k * (v * 2 - 1))
    dk = bahn(decke(0.40, 0.52, 0.030), nu, nz, WEIN, (0, 1, 0)); dk = dk + (bahn(decke(0.35, 0.44, 0.038), nu, nz, LAPIS, (0, 1, 0), False) + bahn(decke(0.28, 0.36, 0.044), nu, nz, ROTT, (0, 1, 0), False) if nah() else M()); a.tuch(dk, 0.010, 3, (1, 0, 0), 1.45)
    if S.art in ('voll', 'pc'):
        fz = decke(0.40, 0.52, 0.030); k = je(voll=17, pc=5)
        for uu in (0.0, 1.0):
            for vv in np.linspace(0.01, 0.99, k): p = fz(np.array(uu), np.array(vv)); a += quaste((p[0], p[1] - 0.008, p[2]), 0.075, [GOLD, KARNEOL, TUER][int(vv * k) % 3], 0.010)
        for s in (-1, 1): z_ = zeichen('auge', 0.15, 0.005, GOLD, 'samt', 0.5, 0, mitte=True).r(0, s * 90, 0); a += z_.t(s * 0.372, 0.83, -0.08)
    if nah():   # Lastsattel: zwei Bögen, Längshölzer, Kissen, Krüge an Seilen
        for z in (-0.30, 0.16): a += sum((rohr(spline([(s * 0.36, 1.12, z), (s * 0.27, 1.38, z), (s * 0.05, 1.56, z), (-s * 0.06, 1.62, z)], je(voll=5, pc=2, q=1)), lambda t: 0.024 - 0.008 * t, seg(10, 5, 3), 'eiche', HOLZ) for s in (-1, 1)), M())
        for s in (-1, 1):
            a += rohr([(s * 0.345, 1.18, -0.38), (s * 0.345, 1.18, 0.24)], 0.020, seg(10, 5, 3), 'eiche', HOLZD); a += (krug(0.54, 0, TUERKIS if s > 0 else LAPIS, 'gold' if s > 0 else 'borte', GOLD, je(voll=26, pc=20), henkel=S.art != 'q')).t(s * 0.555, 0.60, -0.08); a += (sum((seil([(s * 0.355, 1.18, z), (s * 0.48, 1.12, z * 0.6 - 0.03), (s * 0.555, 1.04, -0.08 + (z + 0.08) * 0.35)], 0.010) for z in (-0.28, 0.12)), M()) + dreh([(0.098, 0.88), (0.110, 0.90), (0.098, 0.92)], seg(16, 7), 'seil', KORDEL, laengs=False).t(s * 0.555, 0.155 * 0, -0.08) if S.art != 'q' else M())
        a += rohr([(-0.30, 0, 0), (0.30, 0, 0)], 0.085, seg(20, 9, 5), 'samt', TUER).r(0, 90, 0).t(0, 1.60, -0.07) + sum((rohr([(np.cos(t) * 0.090, 1.60 + np.sin(t) * 0.090, z) for t in np.linspace(0, TAU, je(voll=17, pc=8, q=5))], 0.010, seg(6, 4, 3), 'leder', '#8a4a28', zu=False) for z in (-0.25, 0.11)), M())
        a += rohr([(np.cos(t) * 0.285, 0.965 + np.sin(t) * 0.315, 0.36) for t in np.linspace(np.pi * 0.98, TAU + 0.05, je(voll=21, pc=7, q=4))], 0.016, seg(7, 4, 3), 'leder', KARNEOL, zu=False)
    an_mass(a, (-0.747, -0.03, -1.20), (0.744, 1.88, 1.81))
