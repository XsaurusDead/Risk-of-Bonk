"""Einrichtung, Kleinteile und Beute der Kohlemine: Fässer, Kisten, Fundstücke, Schilder, Truhe, Trank, Rolle, Möbel, Spinnweben, Runenplatte, Irrlicht und Splitter."""
from gruben import *
from asset import Motion
import bau

GO, GO2 = '#ffc850', '#ffe496'; KUP = '#e08a54'; LED, LED2 = '#9a5c34', '#6a3c24'; SCHW = '#262630'; PAP = '#fff0cc'; WACHS = '#fff2d4'
A = lambda *v: np.array(v, float)


# ---------------------------------------------------------------- Bauteile dieses Pakets
def dr(prof, n=(40, 14, 9, 7, 6), stoff='metall', c=MESSING, g=0.9, hart=38, sp=0, ecken=(), **k):
    """Drehkörper mit festen Eckenzahlen je Stufe (voll, pc, q, pcf, qf); sp = Zwischenpunkte der weichen Linie."""
    if sp: prof = spline(prof, je(voll=sp, pc=max(1, sp // 2), q=1), ecken)
    k.setdefault('laengs', False); return dreh(prof, voll_(je(**dict(zip(('voll', 'pc', 'q', 'pcf', 'qf'), n)))), stoff, c, g, hart=hart, **k)
def ro(pts, r, n=(10, 6, 4, 4, 4), stoff='eisen', c=EIS, g=0.4, **k):
    if not n: n = (8, 6, 4, 4, 4)   # eigener Querschnitt
    return rohr(pts, r, voll_(je(**dict(zip(('voll', 'pc', 'q', 'pcf', 'qf'), n)))), stoff, c, g, **k)
def q_(x, y, z, stoff='eiche', c=HOLZ, f=0.004, g=0.0, ax=None, **k): return quader(x, y, z, stoff, f if S.art == 'voll' else 0, ax, c, g=g, **k)
def brett(x, y, z, c=HOLZ, stoff='eiche', f=0.006, ax=None, seed=0):
    """Brett mit gefasten Kanten; in der Einzeldatei leicht uneben."""
    m = quader(x, y, z, stoff, min(f, min(x, y, z) * 0.35) if S.art == 'voll' else 0, ax, c, tl=0.09, kante=0.45); return wackel(m, min(x, y, z) * 0.05, 7.0, seed or None) if S.art == 'voll' else m
def bogen_(r, a0, a1, n=(17, 9, 5, 4, 3), y=0.0): return [(np.cos(t) * r, y, np.sin(t) * r) for t in np.linspace(a0, a1, je(**dict(zip(('voll', 'pc', 'q', 'pcf', 'qf'), n))))]
def ring_(r, d, y=0.0, n=(41, 15, 9, 7, 6), k=(8, 5, 4, 4, 4), stoff='metall', c=MESSING, g=0.9): return ro(bogen_(r, 0, TAU, n, y), d, k, stoff, c, g, geschlossen=True)
def raute_(b, h, w=0.30, d=0.006, c=MESSING, stoff='metall', g=0.95):
    """Rautenrahmen (Zeichen der Grube), Vorderseite +z."""
    o, i = raute2d(b, h), raute2d(b * (1 - w), h * (1 - w)); return sum((platte(np.array([o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]]), d, min(0.0015, d * 0.3) if S.art == 'voll' else 0, stoff, c, g, unten=False) for k in range(4)), M())
def raute_fein(b, h, br, d, c, k, stoff='samt'):
    """Rautenrahmen aus kurzen Stücken (folgt einem gewellten Tuch), Vorderseite +z."""
    o, i = raute2d(b, h), raute2d(b - br, h - br * h / b); m = M(); t = np.linspace(0, 1, k + 1)
    for s in range(4): O, I = o[s] + (o[(s + 1) % 4] - o[s]) * t[:, None], i[s] + (i[(s + 1) % 4] - i[s]) * t[:, None]; m = m + sum((platte(np.array([O[q], O[q + 1], I[q + 1], I[q]]), d, 0, stoff, c, 0, unten=False) for q in range(k)), M())
    return m
def stein_(b, h, d, mat='aqua', c=AQ2, cc=None):
    """Geschliffener Rautenkristall, Vorderseite +z."""
    o = raute2d(b, h); i = o * 0.45; V, C = [], []
    for k in range(4): a0, a1, b0, b1 = o[k], o[(k + 1) % 4], i[k], i[(k + 1) % 4]; V += [[*a0, 0], [*a1, 0], [*b1, d], [*a0, 0], [*b1, d], [*b0, d]]; C += [[0.95, 0.70, 0.52, 0.80][k]] * 6
    V += [[*i[0], d], [*i[1], d], [*i[2], d], [*i[0], d], [*i[2], d], [*i[3], d]]; C += [1.0] * 6; V = np.array(V); F = np.arange(len(V)).reshape(-1, 3); n = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); return M(V, np.repeat(n, 3, 0), uv('kristall', V[:, 0], V[:, 1] + 1), np.repeat(np.array(C)[:, None], 3, 1), None, F).f(c).stoff(mat)
def nagel(L, r=0.008, c=EIS3): return bolzen(L, r, c)


def stiel_(p, q, r=0.017, c=HOLZ2, seg=None, schwung=0.006, dick=(1.25, 0.92, 1.0, 1.30)):
    """Werkzeugstiel: ovales Rundholz, am Griff und unter dem Kopf dicker, leicht geschwungen."""
    p, q = A(*p), A(*q); n = je(voll=26, pc=5, q=2, pcf=2, qf=2); t = np.linspace(0, 1, n); H = drehen(q - p); P = p + (q - p) * t[:, None] + H[:, 0] * (np.sin(t * TAU) * schwung)[:, None]; a = np.linspace(0, TAU, je(voll=17, pc=8, q=6, pcf=5, qf=5))[:-1]; Q = np.stack([np.cos(a) * 0.86, np.sin(a) * 1.16], 1)
    return rohr(P, lambda k: r * float(np.interp(k, [0, 0.12, 0.6, 1], dick)), 8, 'eiche', c, quer=Q)


def hackenkopf(l=0.60, r=0.026, c=STAHL, hoehe=0.105):
    """Pickelkopf entlang x: links Spitze, rechts Schneide, Auge in der Mitte (Ursprung), Arme nach unten gebogen."""
    x = np.linspace(-1, 1, je(voll=41, pc=9, q=5, pcf=3, qf=3)); P = np.stack([x * l / 2, -hoehe * np.abs(x) ** 1.9, 0 * x], 1); a = 0.62; Q = np.array([[a, -1], [1, -a], [1, a], [a, 1], [-a, 1], [-1, a], [-1, -a], [-a, -1]]) if S.art in ('voll', 'pc') else np.array([[1, -1], [1, 1], [-1, 1], [-1, -1]]); m = M()
    for s in (-1, 1):
        w = x[x * s >= -1e-9]; w = w if s > 0 else w[::-1]; pp = np.stack([w * l / 2, -hoehe * np.abs(w) ** 1.9, 0 * w], 1); br = (lambda t: 1 - 0.93 * t ** 1.25) if s < 0 else (lambda t: 1 - 0.30 * t); tt = np.abs(w); k = len(Q); rr = np.array([br(float(t)) for t in tt]) * r; ho = rr if s < 0 else r * (1 - 0.88 * tt ** 1.3)
        T = norm(np.gradient(pp, axis=0)); N = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); Z = A(0, 0, 1.0); V = pp[:, None] + N[:, None] * (Q[:, 1][None] * ho[:, None])[..., None] + Z * (Q[:, 0][None] * rr[:, None] * (1.0 if s < 0 else 1.0))[..., None]; V = np.concatenate([V, V[:, :1]], 1); F = bau._gitter(len(w), k + 1); X = V.reshape(-1, 3); e = M(X, normalen(X, F), uv('eisen', X[:, 0], X[:, 1] + X[:, 2] + 1), None, np.full(len(X), 0.6), F); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); mi = np.repeat(pp, k + 1, 0)[F].mean(1); e.F = F if (fn * (X[F].mean(1) - mi)).sum() > 0 else F[:, ::-1]
        col = lin(c) * np.ones((len(X), 3)); u = np.repeat(tt, k + 1); col = col * (1 - 0.30 * np.exp(-(u / 0.35) ** 2))[:, None] + 0.18 * np.clip((u - 0.72) / 0.28, 0, 1)[:, None]; e.C = np.clip(col, 0, 1); m = m + kanten(e)
        if s > 0: b = V[-1, :-1]; q = q_(0.004, max(0.008, 2 * ho[-1]), 2 * rr[-1], 'eisen', '#e8ecf4', 0, 0.8).t(*pp[-1]) if S.art == 'voll' else M(); m = m + q
    m = m + quader(r * 2.9, r * 2.7, r * 2.7, 'eisen', r * 0.4 if S.art == 'voll' else 0, 0, EIS, g=0.45); return m


def hacke(p, q, l=0.60, c=HOLZ2, r=0.018, kopf=STAHL, n=(0, 0, 1)):
    """Ganze Spitzhacke: Stiel von p (Griff) nach q (Kopf); n = Blickrichtung der Breitseite."""
    p, q, n = A(*p), A(*q), A(*n); y = norm(q - p); z = norm(n - y * (n @ y)); R = np.stack([np.cross(y, z), y, z], 1); L = np.linalg.norm(q - p); m = hackenkopf(l, r * 1.45, kopf).t(0, L - 0.05, 0)
    if S.art in ('voll', 'pc'): m = m + quader(r * 1.3, 0.012, r * 1.0, 'metall', 0.002 if S.art == 'voll' else 0, 0, STAHL, g=0.8).t(0, L + 0.004, 0) + sum((ring_(r * 1.32, 0.0045, L - 0.115 - i * 0.012, (17, 8, 0), (5, 4, 4), 'leder', LED2, 0) for i in range(je(voll=5, pc=1, q=0))), M())
    return stiel_((0, 0, 0), (0, L, 0), r, c).__add__(m).mat(R).t(*p)


def kreuzhacken(s, d=0.01, c=MESSING, stoff='metall', g=0.95, fein=True):
    """Gekreuzte Hacken als flaches Zeichen (Höhe etwa 2 s), Vorderseite +z."""
    m = M(); k = je(voll=13, pc=5, q=3, pcf=3, qf=3); f = min(0.0015, d * 0.3) if S.art == 'voll' else 0
    for e in (-1, 1):
        x = np.linspace(-1, 1, k); o = np.stack([x * 0.62 * s, 0.10 * s - 0.30 * s * np.abs(x) ** 1.8], 1); u = np.stack([x * 0.62 * s, -0.10 * s - 0.24 * s * np.abs(x) ** 1.8], 1)[::-1]; h = platte(np.vstack([u[::-1], o[::-1]]), d, f, stoff, c, g, unten=False).t(0, 0.72 * s, 0) + quader(0.13 * s, 1.75 * s, d, stoff, f, 1, c, g=g).t(0, -0.02 * s, d / 2); m = m + h.r(0, 0, e * 40).t(0, 0, 0.45 * d * (e > 0))
    return m


def flamme_(a, x, y, z, h=0.09, r=0.016, ph=0.0, licht=True, mat='flamme'):
    """Lampenflamme: äußere Hülle und heller Kern, flackert um den Docht."""
    f = dr([(0, -0.10 * h), (r * 0.8, h * 0.08), (r, h * 0.26), (r * 0.62, h * 0.58), (r * 0.20, h * 0.85), (0, h)] if nah() else [(0, -0.10 * h), (r * 1.2, h * 0.28), (0, h)], (16, 7, 5, 4, 4), 'metall', '#ffb04a', 0, 180, 4 if nah() else 0).stoff(mat).verlauf('#ffe88c', '#ff7a18'); f = f + dr([(0, 0), (r * 0.5, h * 0.12), (r * 0.52, h * 0.24), (0, h * 0.55)], (10, 5, 4, 4, 4), 'metall', '#fff8d8', 0, 180, 3).stoff(mat).t(0, 0, r * 0.5) if S.art == 'voll' else f
    a.teil(f.t(x, y, z), (x, y, z), flackert(0.13, 20 + int(ph * 7) % 5 * 2, ph=ph % 1)); a.licht.append((x, y + h * 0.4, z)) if licht else None


def dauben(a, H, r, bauch, n=(18, 12, 9, 8, 6), dick=0.022, c=(HOLZ, HOLZ2, '#cfae94', '#e6cdb8'), innen=True, seed=1, lagen=(14, 4, 3, 2, 2), unten=0.0):
    """Fassmantel aus einzelnen, leicht gewölbten Dauben. r = Halbmesser an den Enden (oben, unten), bauch = Zuschlag in der Mitte."""
    g = np.random.default_rng(seed); z, l = je(**dict(zip(('voll', 'pc', 'q', 'pcf', 'qf'), n))), je(**dict(zip(('voll', 'pc', 'q', 'pcf', 'qf'), lagen))); r0, r1 = (r, r) if np.isscalar(r) else (r[1], r[0]); R = lambda y: r0 + (r1 - r0) * y / H + bauch * np.sin(np.clip(y / H, 0, 1) * np.pi) ** 0.92; fein = S.art == 'voll'
    for i in range(z):
        w0, dw = i * TAU / z, TAU / z; sp = 0.006 if fein else 0.0; h1, h0 = g.uniform(-0.005, 0.004, 2) if fein else (0, 0); k = g.uniform(0.86, 1.06); u0 = g.uniform(); col = c[int(g.integers(len(c)))]
        def fn(u, v, s=0): t = w0 + sp + (dw - 2 * sp) * u; y = v * (H + h1 - h0) + h0; rr = R(y) - (0.007 * np.abs(2 * u - 1) ** 6 if fein else 0) - s; return np.stack([np.sin(t) * rr, y + unten, np.cos(t) * rr], -1)
        nu = 5 if fein else 1
        for s in ((0, dick) if innen and nah() else (0,)):
            m = flaeche(lambda u, v: fn(u, v, s), voll_(nu), voll_(l), 'eiche', None, beid=False, minu=1, minv=1, uvfn=lambda u, v: uv('eiche', v * H, (u + i % 3) * 0.09, u0), streu=0); aus = (m.N[:, [0, 2]] * m.P[:, [0, 2]]).sum() > 0; m = m if aus == (s == 0) else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1]); m = m.f(col); m.C = m.C * k * (0.55 if s else 1); a += m
        if innen and nah():
            t = np.array([w0 + sp, w0 + dw - sp]); y = H + h1 + unten; P = np.array([[np.sin(q) * e, y, np.cos(q) * e] for q in t for e in (R(H), R(H) - dick)]); F = np.array([[0, 2, 1], [1, 2, 3]]); F = F if np.cross(P[2] - P[0], P[1] - P[0])[1] > 0 else F[:, ::-1]; a += M(P, np.tile([0, 1.0, 0], (4, 1)), uv('eiche', P[:, 0], P[:, 2] + 1), None, None, F).f(BLASS)
            if fein:
                for q in t:   # Fugen
                    yy = np.linspace(0, H, 6); P = np.array([[np.sin(q) * (R(v) - e), v + unten, np.cos(q) * (R(v) - e)] for v in yy for e in (0.005, dick)]); F = bau._gitter(6, 2); nn = A(np.cos(q), 0, -np.sin(q)) * (1 if q == t[1] else -1); fn_ = np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]); a += M(P, np.tile(nn, (len(P), 1)), uv('eiche', P[:, 1], P[:, 0] + 1), None, None, F if fn_ @ nn > 0 else F[:, ::-1]).f('#4a2c1c')
    return R


def reifen(a, R, y, h=0.045, c=EIS, d=0.007, n=(54, 12, 9, 8, 6), niet=8, ph=0.0, unten=0.0):
    """Eisenreif, der dem Bauch folgt, mit Überlappung und Nieten."""
    p = [(R(y - h / 2) - 0.004, y - h / 2 + unten), (R(y - h / 2) + d, y - h / 2 + unten), (R(y) + d * 1.25, y + unten), (R(y + h / 2) + d, y + h / 2 + unten), (R(y + h / 2) - 0.004, y + h / 2 + unten)] if S.art == 'voll' else [(R(y - h / 2) - 0.002, y - h / 2 + unten), (R(y - h / 2) + d, y - h / 2 + unten), (R(y + h / 2) + d, y + h / 2 + unten), (R(y + h / 2) - 0.002, y + h / 2 + unten)]
    if fern(): p = p[1:-1]
    a += dr(p, n, 'eisen', c, 0.45, 30).r(0, -90, 0)   # Ecken liegen auf den Fugen der Dauben
    if S.art == 'voll':
        z = R(y) + d; w = ph; a += quader(0.10, h * 0.86, 0.006, 'eisen', 0.002, 0, EIS3, g=0.45).t(0, y + unten, z).r(0, np.degrees(w), 0) + sum((bolzen([((0.032 * s, y + unten, z + 0.003), (0, 0, 1))], 0.009, STAHL).r(0, np.degrees(w), 0) for s in (-1, 1)), M()) + sum((bolzen([((0, y + unten, z + 0.001), (0, 0, 1))], 0.007, EIS3).r(0, np.degrees(w) + 360 * (i + 0.5) / niet, 0) for i in range(niet)), M())


def deckbretter(r, y, n=5, d=0.02, c=HOLZ, dreh_=0.0, stoff='eiche'):
    """Runder Boden aus Brettern, Oberseite bei y."""
    if not nah() : return dr([(r, y), (0, y)], (0, 0, 0, 7, 6), stoff, c, 0)
    m = M(); n = je(voll=n, pc=n, q=3); g = np.random.default_rng(int(r * 900)); w = 2 * r / n
    for i in range(n): x0, x1 = -r + i * w, -r + (i + 1) * w - (0.003 if S.art == 'voll' else 0.0); t = np.linspace(x0, x1, je(voll=7, pc=3, q=2)); z = np.sqrt(np.clip(r * r - t * t, 0, 1)); z = np.maximum(z, r * 0.10); m = m + platte(np.vstack([np.c_[t, -z], np.c_[t[::-1], z[::-1]]]), d, 0.003 if S.art == 'voll' else 0, stoff, c, unten=False).r(-90, 0, 0).r(0, 90, 0).t(0, y - d + (g.uniform(-0.003, 0.001) if S.art == 'voll' else 0), 0).an([(0, 0, 0)])
    m.C = m.C * 1.0; return m.r(0, dreh_, 0)


# ---------------------------------------------------------------- Fässer, Eimer, Kisten
def fassreifen(a, R, H=0.99):
    for i, (y, h) in enumerate(((0.050, 0.062), (0.285, 0.050), (H - 0.285, 0.050), (H - 0.050, 0.062))):
        if S.art == 'qf' and i in (1,): continue
        reifen(a, R, y, h, EIS if i in (0, 3) else EIS2, ph=0.6 + i * 1.3)


@modell('Barrel', 'Pulverfass der Grube', 'Einrichtung', 'EL_Barrel', stufen=2, ao=0.25, note='Gewölbte Dauben, Eisenreifen mit Nieten, Spund und Rautentafel')
def fass(a):
    H = 0.998; R = dauben(a, H, 0.306, 0.080, innen=S.art == 'voll', seed=11); fassreifen(a, R, H); a += deckbretter(0.285, H - 0.030, 5, 0.02, HOLZ, 0) if S.art == 'voll' else deckbretter(0.298, H - 0.012, 4, 0.004, HOLZ)
    if S.art == 'voll': a += quader(0.52, 0.018, 0.055, 'eiche', 0.004, 0, HOLZ2).r(0, 90, 0).t(0, H - 0.022, 0)
    if nah(): a += dr([(0, 0.032), (0.026, 0.030), (0.030, 0.022), (0.034, 0.0)], (18, 7, 5), 'eiche', BLASS, 0).t(0.15, H - 0.030 + 0.004 * (S.art != 'voll'), 0.06)
    if S.art in ('voll', 'pc'):
        z = R(0.5) - 0.004; a += quader(0.17, 0.20, 0.012, 'eisen', 0.004 if S.art == 'voll' else 0, 1, '#343a50', g=0.35).t(0, 0.495, z + 0.004); a += raute_(0.052, 0.074, 0.32, 0.007).t(0, 0.495, z + 0.010); a += bolzen([((sx * 0.068, 0.495 + sy * 0.083, z + 0.010), (0, 0, 1)) for sx in (-1, 1) for sy in (-1, 1)], 0.0095, MESSING)
    if S.art == 'voll': a += ro([(0.15 + 0.040 * np.cos(t), H - 0.024, 0.06 + 0.040 * np.sin(t)) for t in np.linspace(0, TAU, 25)], 0.0035, (6,), 'metall', MESSING, 0.9, geschlossen=True)


@modell('Barrel_2', 'Offenes Kohlefass', 'Einrichtung', stufen=2, ao=0.25, note='Randvoll mit Glanzkohle, Handschaufel steckt darin; Staubfunken')
def fass2(a):
    H = 0.998; R = dauben(a, H, 0.306, 0.080, innen=True, seed=23, c=(DUNKEL, HOLZ, '#c0a08a')); fassreifen(a, R, H); a += haufen(je(voll=46, pc=40, q=28), *je(voll=(0.268, 0.268), pc=(0.235, 0.235), q=(0.20, 0.20)), 0.12, je(voll=(0.036, 0.075), pc=(0.032, 0.058), q=(0.030, 0.046)), 31, kern=S.art == 'voll').t(0, H - 0.075, 0) if nah() else M(); a += dr([(0.285, H - 0.075), (0.22, H - 0.02), (0.10, H + 0.03), (0, H + 0.045)], (24, 12, 9, 8, 6), 'kohle', KOHLE, 0.4, 20) if S.art != 'voll' else M()
    if S.art in ('voll', 'pc'):
        b = flaeche(lambda u, v: np.stack([(u - 0.5) * 0.15 * (1 - 0.35 * v ** 3), 0.03 * np.cos((u - 0.5) * 3.0) + 0.012 * v, -v * 0.20], -1), voll_(je(voll=12, pc=4, q=2)), voll_(je(voll=12, pc=3, q=1)), 'eisen', EIS3, 0.55, dick=0.004, minu=2, minv=1)
        a += (b + ro([(0, 0.028, -0.02), (0, 0.035, 0.05), (0, 0.050, 0.09)], 0.010, (10, 5, 4), 'eisen', EIS, 0.5) + stiel_((0, 0.046, 0.075), (0, 0.095, 0.24), 0.014, HOLZ2, schwung=0.0) + ro([(-0.045, 0.100, 0.262), (-0.040, 0.104, 0.30), (0, 0.108, 0.318), (0.040, 0.104, 0.30), (0.045, 0.100, 0.262), (0, 0.094, 0.238), (-0.045, 0.100, 0.262)], 0.0085, (9, 5, 4), 'eisen', EIS3, 0.5)).r(-24, 0, 0).r(0, 40, 0).t(0.02, H + 0.055, -0.02)
    if S.art in ('voll', 'pc'): z = R(0.5) - 0.004; a += quader(0.17, 0.20, 0.012, 'eisen', 0.004 if S.art == 'voll' else 0, 1, '#343a50', g=0.35).r(0, 0, 5).t(0, 0.495, z + 0.004); a += raute_(0.052, 0.074, 0.32, 0.007, ROT, 'lack', 0.2).r(0, 0, 5).t(0, 0.495, z + 0.010)


@modell('BucketWooden_1', 'Grubeneimer', 'Einrichtung', 'EL_BucketWooden_1', stufen=2, ao=0.18, note='Dauben mit Eisenreifen, Bügel schaukelt, Tropfwasser zieht Ringe')
def eimer(a):
    H = 0.420; R = dauben(a, H, (0.236, 0.186), 0.004, (14, 10, 8, 7, 6), 0.020, seed=41, lagen=(8, 1, 1, 1, 1), unten=0.004)
    for y, h, c in ((0.055, 0.036, EIS), (0.225, 0.030, EIS2), (0.370, 0.040, EIS)):
        if fern() and c == EIS2: continue
        reifen(a, R, y, h, c, 0.007, (42, 10, 8, 7, 6), 6, y * 9, 0.004)
    if nah():
        w = dr([(0.216, 0.315), (0.14, 0.317), (0.07, 0.316), (0, 0.317)], (36, 12, 8), 'metall', '#2c5a68', 0.9, 180); a += w
        for i, (r, ph) in enumerate(((0.10, 0.0), (0.055, 0.5))[:je(voll=2, pc=1, q=0)]): a.teil(ring_(r, 0.0032, 0.318, (33, 14, 8), (6, 4, 4), 'metall', '#9ad4dc', 0.9).t(0.03, 0, 0.02), (0.03, 0.318, 0.02), pulst(0.45, 6, 0.0, ph=ph))
        for s in (-1, 1): a += quader(0.012, 0.110, 0.045, 'eisen', 0.003 if S.art == 'voll' else 0, 1, EIS3, g=0.5).t(s * 0.238, 0.395, 0); a += bolzen([((s * 0.244, 0.362, 0), (s, 0, 0)), ((s * 0.244, 0.436, 0), (s, 0, 0))], 0.012, STAHL)
    y0 = 0.435; t = np.linspace(0, np.pi, je(voll=31, pc=9, q=6, pcf=5, qf=4)); b = ro(np.stack([np.cos(t) * 0.236, y0 + np.sin(t) ** 0.62 * 0.212, 0 * t], 1), 0.0095 if nah() else 0.014, (10, 5, 4, 4, 4), 'eisen', EIS3, 0.5)
    if nah(): b = b + dr([(0.012, -0.075), (0.021, -0.070), (0.024, -0.03), (0.024, 0.03), (0.021, 0.070), (0.012, 0.075)], (18, 7, 5), 'eiche', HOLZ2, 0, laengs=True).r(0, 0, 90).t(0, y0 + 0.212, 0); b = b + sum((dr([(0.0245, y), (0.0265, y + 0.004), (0.0245, y + 0.008)], (16, 7, 5), 'metall', MESSING, 0.9).r(0, 0, 90).t(0, y0 + 0.212, 0) for y in (-0.055, 0.047)), M()) if S.art == 'voll' else b
    a.teil(b, (0, y0, 0), pendelt(5, 3, (1, 0, 0))) if nah() else a.__iadd__(b)


def kistenseite(w, h, n, d=0.026, strebe=1, seed=1, c=(HOLZ, HOLZ2, '#d2b298'), rahmen=HOLZ2):
    """Kistenwand mit Brettern, Rahmenhölzern und Diagonalstrebe, Vorderseite +z, Unterkante y = 0."""
    g = np.random.default_rng(seed); m = M(); b = 0.085
    if fern(): return quader(w, h, 0.012, 'eiche', 0, 0, HOLZ).t(0, h / 2, 0) + (quader(w * 1.18, b, 0.012, 'eiche', 0, 0, HOLZ2).r(0, 0, strebe * np.degrees(np.arctan2(h, w))).t(0, h / 2, 0.012) if S.art == 'pcf' else M())
    n = je(voll=n, pc=n, q=3)
    for i in range(n): m = m + brett(h, w / n - (0.005 if S.art == 'voll' else 0.004), d, c[int(g.integers(len(c)))], ax=0, seed=seed * 10 + i).r(0, 0, 90).t(-w / 2 + (i + 0.5) * w / n, h / 2, -d / 2 + g.uniform(-0.002, 0.002))
    for y in (b / 2, h - b / 2): m = m + brett(w, b, 0.024, rahmen, ax=0, seed=seed + 50).t(0, y, 0.012)
    for s in (-1, 1): m = m + brett(h - 2 * b, b, 0.024, rahmen, ax=0, seed=seed + 60).r(0, 0, 90).t(s * (w / 2 - b / 2), h / 2, 0.012)
    if strebe: iw, ih = w - 2 * b, h - 2 * b; m = m + brett(np.hypot(iw, ih) - 0.055, b * 0.92, 0.020, rahmen, ax=0, seed=seed + 70).r(0, 0, strebe * np.degrees(np.arctan2(ih, iw))).t(0, h / 2, 0.010)
    if S.art == 'voll': m = m + bolzen([((x * (w / 2 - b / 2 - 0.05), y, 0.024), (0, 0, 1)) for x in (-1, -0.4, 0.4, 1) for y in (b / 2, h - b / 2)], 0.0065, EIS3)
    return m


def eckwinkel(a, x, y, z, oben=1, l=0.085, c=EIS):
    """Eisenecke mit Bolzen an drei Seiten."""
    sx, sz = np.sign(x), np.sign(z); d = 0.010; k = je(voll=3, pc=2, q=2)
    a += quader(l, l, d, 'eisen', 0.003 if S.art == 'voll' else 0, 0, c, g=0.4).t(x - sx * l / 2, y - oben * l / 2, z - sz * d / 2) + quader(d, l, l, 'eisen', 0.003 if S.art == 'voll' else 0, 2, c, g=0.4).t(x - sx * d / 2, y - oben * l / 2, z - sz * l / 2) + (quader(l, d, l, 'eisen', 0.003, 0, c, g=0.4).t(x - sx * l / 2, y - oben * d / 2, z - sz * l / 2) if k > 2 else M())
    a += bolzen([((x - sx * l * 0.5, y - oben * l * 0.5, z), (0, 0, sz)), ((x, y - oben * l * 0.5, z - sz * l * 0.5), (sx, 0, 0))], 0.013, MESSING, 'rund')


@modell('CrateWooden', 'Grubenkiste', 'Einrichtung', 'EL_CrateWooden', stufen=2, ao=0.25, note='Rahmenhölzer, Eisenecken, Rautentafel, Seilgriffe schwingen leicht')
def kiste(a):
    X, Z, H = 0.448, 0.478, 0.725; y0 = 0.018
    for k, (w, off, ang) in enumerate(((2 * X, Z, 0), (2 * Z, X, 90), (2 * X, Z, 180), (2 * Z, X, 270))): a += kistenseite(w - 0.002, H, 5, strebe=(1, -1, 1, -1)[k], seed=71 + k).t(0, y0, off - 0.0).r(0, ang, 0)
    if fern(): a += quader(2 * X + 0.05, 0.06, 2 * Z + 0.05, 'eiche', 0, 0, HOLZ2).t(0, 0.768, 0); return
    n = je(voll=6, pc=5, q=3); g = np.random.default_rng(77); w = (2 * Z + 0.05) / n
    for i in range(n): a += brett(2 * X + 0.046, 0.030, w - 0.005, (HOLZ, HOLZ2, '#d6b69c')[i % 3], ax=0, seed=80 + i).t(0, y0 + H + 0.016 + (g.uniform(-0.002, 0.001) if S.art == 'voll' else 0), -Z - 0.025 + (i + 0.5) * w)
    for s in (-1, 1): a += brett(0.085, 0.024, 2 * Z + 0.046, HOLZ2, ax=2, seed=90).t(s * 0.36, y0 + H + 0.043, 0) if S.art in ('voll', 'pc') else M()
    for sx in (-1, 1):
        for sz in (-1, 1): eckwinkel(a, sx * 0.474, y0 + 0.002, sz * 0.504, -1); eckwinkel(a, sx * 0.4745, 0.775, sz * 0.5055, 1)
    a += tafel(0.235, 0.255, 0.014, '#343a50', MESSING, 0.092).t(0, 0.385, Z + 0.024)
    for s in (-1, 1):
        t = np.linspace(-1, 1, je(voll=21, pc=7, q=4)); b = seil(np.stack([s * (0.456 + 0.008 * (1 - t ** 2)), 0.555 - 0.095 * (1 - np.abs(t) ** 2.4), t * 0.115], 1), 0.0125) if S.art != 'q' else M()
        if S.art == 'voll': b = b + sum((dr([(0, 0.020), (0.018, 0.016), (0.022, 0), (0.018, -0.016), (0, -0.020)], (14,), 'seil', '#d8b888', 0).t(s * 0.455, 0.555, e * 0.115) for e in (-1, 1)), M())
        if len(b.F): a.teil(b, (s * 0.474, 0.555, 0), pendelt(4, 2, (0, 0, 1), ph=0.3 * s % 1))


def patrone(l=0.21, r=0.0165, c='#d8432e'):
    """Sprengpatrone: Papierhülse, gefaltete Enden, Zündschnur."""
    m = dr([(0, 0), (r * 0.9, 0.0), (r, 0.004), (r, l - 0.004), (r * 0.9, l), (0, l)], (16, 6, 5), 'papier', c, 0, laengs=True); m = m + dr([(r * 1.01, l * 0.40), (r * 1.04, l * 0.42), (r * 1.04, l * 0.60), (r * 1.01, l * 0.62)], (16, 6, 5), 'papier', PAP, 0) if S.art != 'q' else m
    return m + ro([(0, l, 0), (0.004, l + 0.02, 0.002), (0.016, l + 0.045, 0.0), (0.012, l + 0.065, 0.008)], 0.0028, (6, 4, 4), 'seil', '#f0e0c0', 0) if S.art == 'voll' else m


@modell('CrateWooden_2', 'Sprengkiste, aufgebrochen', 'Einrichtung', stufen=2, ao=0.25, note='Deckel verschoben, Sprengpatronen in Holzwolle, Zündschnur glimmt')
def kiste2(a):
    X, Z, H = 0.448, 0.478, 0.60; y0 = 0.018
    for k, (w, off, ang) in enumerate(((2 * X, Z, 0), (2 * Z, X, 90), (2 * X, Z, 180), (2 * Z, X, 270))): a += kistenseite(w - 0.002, H, 4, strebe=0 if k % 2 == 0 else 1, seed=101 + k, c=(DUNKEL, '#c0a08a', HOLZ), rahmen='#ccac92').t(0, y0, off).r(0, ang, 0)
    if fern(): a += quader(2 * X, 0.03, 2 * Z, 'erde', 0, 0, '#c8a060').t(0, 0.60, 0) + quader(0.60, 0.035, 0.90, 'eiche', 0, 2, HOLZ2).r(0, -7, 13).t(0.155, 0.70, 0); return
    for k, (w, off, ang) in enumerate(((2 * X, Z, 0), (2 * Z, X, 90), (2 * X, Z, 180), (2 * Z, X, 270))): a += quader(w - 0.05, H * 0.35, 0.004, 'eiche', 0, 0, DUNKEL).t(0, y0 + H * 0.80, -off + 0.030).r(0, ang, 0)
    g = np.random.default_rng(110)
    m = flaeche(lambda u, v: np.stack([(u - 0.5) * 0.85, 0.505 + 0.018 * np.sin(u * 19 + 4 * v) * np.cos(v * 15), (v - 0.5) * 0.91], -1), voll_(je(voll=16, pc=4, q=1)), voll_(je(voll=16, pc=4, q=1)), 'seil', '#c8a468', beid=False, minu=1, minv=1); a += m if m.N[:, 1].sum() > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1])
    if S.art != 'q':   # Holzwolle
        for i in range(je(voll=150, pc=16)): x, z = g.uniform(-0.40, 0.40), g.uniform(-0.43, 0.43); w0 = g.uniform(0, TAU); r = g.uniform(0.02, 0.05); t = np.linspace(0, g.uniform(3, 7), je(voll=10, pc=5)); a += ro(np.stack([x + np.cos(t + w0) * r, 0.515 + 0.004 * t + 0.012 * np.sin(t * 2), z + np.sin(t + w0) * r * 0.8], 1), 0.0028 if S.art == 'voll' else 0.005, (4, 4), 'seil', ('#f0d090', '#dcb468', '#fff0c0')[i % 3], 0, zu=False)
    for i in range(je(voll=11, pc=6, q=4)): a += patrone(c=('#d8432e', '#c43828', '#e85a3c')[i % 3]).r(90, 0, 0).r(g.uniform(-8, 8), g.uniform(-14, 14), 0).t(-0.385 + (i % 4) * 0.058, 0.552 + 0.004 * (i % 3), -0.40 + 0.255 * (i // 4) + g.uniform(-0.02, 0.02))
    # verschobener Deckel
    d = sum((brett(0.150, 0.026, 0.99, (HOLZ, HOLZ2, '#d2b298', DUNKEL)[i], ax=2, seed=120 + i).t(-0.235 + i * 0.156, 0, (0.012, -0.010, 0.006, -0.004)[i]) for i in range(4)), M()) + sum((brett(0.62, 0.022, 0.075, '#ccac92', ax=0, seed=130).t(0, 0.024, s * 0.36) for s in (-1, 1)), M()); d = d + bolzen([((-0.235 + i * 0.156, 0.035, s * 0.36), (0, 1, 0)) for i in range(4) for s in (-1, 1)], 0.008, EIS3)
    if S.art != 'q': d = d + kreuzhacken(0.10, 0.004, '#3a2018', 'weiss', 0).r(-90, 0, 0).t(0, 0.013, 0.0)
    a += d.r(0, -7, 0).r(0, 0, 13).t(0.155, 0.700, 0.0)
    for sx in (-1, 1):
        for sz in (-1, 1): eckwinkel(a, sx * 0.474, y0 + 0.002, sz * 0.504, -1); eckwinkel(a, sx * 0.4745, y0 + H, sz * 0.5055, 1)
    for s in (0,):   # Warntafel
        a += quader(0.36, 0.17, 0.008, 'lack', 0.003 if S.art == 'voll' else 0, 0, '#e8b83c', g=0.2).t(0, 0.325, Z + 0.004); a += sum((platte(np.array([[x, -0.085], [x + 0.045, -0.085], [x + 0.075, -0.045], [x + 0.03, -0.045]]) if True else 0, 0.003, 0, 'weiss', SCHW, unten=False).t(0, 0.325, Z + 0.0082) for x in np.arange(-0.175, 0.11, 0.09)), M()) if S.art != 'q' else M(); fz = [(0, 0.062), (0.03, 0.02), (0.022, -0.012), (-0.022, -0.012), (-0.03, 0.02)]; a += platte(np.array(fz)[::-1] * 1.05, 0.004, 0, 'lack', '#c8301c', 0.2, unten=False).t(0, 0.342, Z + 0.0082); a += bolzen([((x * 0.165, 0.325 + y * 0.072, Z + 0.008), (0, 0, 1)) for x in (-1, 1) for y in (-1, 1)], 0.008, MESSING)
    z = spline([(-0.32, 0.56, 0.12), (-0.38, 0.63, 0.32), (-0.36, 0.632, 0.45), (-0.37, 0.55, 0.503), (-0.33, 0.40, 0.506)], 6); a += ro(z, 0.0045, (7, 4, 4), 'seil', '#f0e4c8', 0) if S.art != 'q' else M(); a.teil(kugel(0.011, voll_(je(voll=10, pc=6, q=5)), 'metall', '#ff9a30').stoff('gluehen').t(-0.33, 0.395, 0.507), (-0.33, 0.395, 0.507), pulst(0.35, 14)); funken(a, [(-0.33, 0.40, 0.507)] * 3, 'flamme', '#ffd070', 0.006, 0.16, 8, 5)


# ---------------------------------------------------------------- Fundstücke
def wachskerze(a, x, z, h, r, seed=0):
    """Dicke Talgkerze auf Zinnteller: Schmelzmulde, Wachsnasen, Dochtglut."""
    g = np.random.default_rng(400 + seed); ph = g.uniform(0, TAU, 3); mod = (lambda th, y: 1 + (0.035 * np.sin(3 * th + ph[0]) + 0.022 * np.sin(7 * th + ph[1] + 9 * y)) * np.clip(y / h, 0.2, 1)) if S.art == 'voll' else None
    k = dr([(r * 1.16, 0.006), (r * 1.06, 0.018), (r, 0.05), (r * 0.97, h * 0.6), (r * 0.98, h - 0.012), (r * 0.90, h), (r * 0.72, h - 0.008), (r * 0.45, h - 0.017), (0, h - 0.020)] if nah() else [(r * 1.08, 0.0), (r * 0.96, h), (0, h - 0.01)], (40, 11, 7, 6, 5), 'papier', WACHS, 0, 60, 3, mod=mod); u = np.clip(k.P[:, 1:2] / h, 0, 1); rad = np.hypot(k.P[:, 0:1], k.P[:, 2:3]) / r; k.C = np.clip(k.C * (0.70 + 0.34 * u ** 1.5) * np.array([1, 0.97 + 0 * 1, 0.90]) + np.array([0.22, 0.10, 0.0]) * np.clip(u - 0.72, 0, 1) * 2.2 * (rad < 0.85), 0, 1); a += k.t(x, 0, z)
    for i in range(je(voll=9, pc=4, q=0, pcf=0, qf=0)):
        w = i * TAU / je(voll=9, pc=4) + g.uniform(-0.25, 0.25); l = h * g.uniform(0.22, 0.75); t = np.linspace(0, 1, je(voll=9, pc=3)); c, s = np.cos(w), np.sin(w); d = r * g.uniform(0.09, 0.15); a += ro(np.stack([x + c * (r * 0.97 + 0 * t), h - 0.004 - l * t, z + s * (r * 0.97 + 0 * t)], 1), (lambda q, d=d: d * (0.8 + 0.7 * q ** 3)), (8, 4), 'papier', WACHS, 0); a += kugel(d * 1.6, voll_(je(voll=10, pc=5)), 'papier', WACHS, sy=1.25).t(x + c * r * 0.97, h - 0.004 - l, z + s * r * 0.97) if S.art == 'voll' else M()
    a += ro([(x, h - 0.022, z), (x + 0.002, h + 0.006, z), (x + 0.006, h + 0.016, z)], 0.0032, (6, 4, 4), 'seil', '#2a1c18', 0) if nah() else M(); flamme_(a, x + 0.004, h + 0.010, z, 0.098, 0.017, 0.31 * seed)


def _teller(a, x, z, r, teller):
    a += dr([(0, 0.0), (r * 1.28, 0.0), (r * teller + 0.004, 0.026), (r * teller, 0.030), (r * 1.22, 0.010), (r * 1.10, 0.006), (0, 0.006)], (40, 12, 8), 'metall', '#b8805a', 0.7, 30, 2).t(x, 0, z)


@modell('Kerzen', 'Bergmannskerzen', 'Fundstücke', 'EL_Kerzen', stufen=2, ao=0.12, note='Wachsnasen, Zinnteller, drei flackernde Flammen')
def kerzen(a):
    for i, (x, z, h, r) in enumerate(((-0.074, 0.058, 0.232, 0.058), (0.028, -0.112, 0.335, 0.056), (0.112, 0.052, 0.165, 0.058))):
        if nah(): _teller(a, x, z, r, 1.42)
        wachskerze(a, x, z, h, r, seed=i)


@modell('Helm', 'Grubenhelm mit Lampe', 'Fundstücke', 'EL_Helm', stufen=2, ao=0.12, note='Genietete Schale mit Kamm, Lampe glimmt und flackert, Riemen')
def helm(a):
    f = lambda y: 1.0; k = dr([(0.176, 0.050), (0.180, 0.075), (0.174, 0.125), (0.150, 0.185), (0.105, 0.232), (0.050, 0.254), (0, 0.259)], (56, 15, 10, 8, 6), 'lack', '#f0a02c', 0.35, 90, 4).s_(1.0, 1, 1.10); a += k
    kr = dr([(0.165, 0.056), (0.200, 0.046), (0.228, 0.024), (0.236, 0.010), (0.232, 0.002), (0.200, 0.022), (0.165, 0.040)], (56, 15, 10, 8, 6), 'leder', '#a8522c', 0.12, 60, 3 if S.art == 'voll' else 0); kr.P[:, 1] += 0.016 * np.abs(kr.P[:, 0] / 0.236) ** 2 - 0.004 * 0; a += kr
    if fern(): a += dr([(0, 0.05), (0.05, 0.05), (0.05, 0), (0, 0)], (0, 0, 0, 6, 5), 'eisen', EIS3, 0.5).r(90, 0, 0).t(0, 0.115, 0.205); a += dr([(0, 0.004), (0.038, 0.0)], (0, 0, 0, 6, 5), 'weiss', '#ffe2a0', 0).stoff('licht').r(90, 0, 0).t(0, 0.115, 0.256); return
    a += dr([(0.1815, 0.052), (0.186, 0.056), (0.186, 0.078), (0.1815, 0.082)], (56, 15, 10), 'leder', LED2, 0.1, 30).s_(1, 1, 1.10)
    t = np.linspace(-1.42, 1.42, je(voll=33, pc=9, q=5)); a += ro(np.stack([0 * t, 0.070 + 0.192 * np.cos(t), np.sin(t) * 0.190], 1), 1, 0, 'eisen', EIS, 0.45, quer=np.array([[-0.017, -0.004], [0.017, -0.004], [0.013, 0.007], [-0.013, 0.007]]), up=(1, 0, 0)) if S.art != 'q' else M()   # Kamm
    if S.art == 'voll':
        a += sum((ro(np.stack([0.012 * 0 + np.sin(t) * 0.180, 0.070 + 0.190 * np.cos(t), 0 * t], 1), 0.0035, (6,), 'eisen', EIS2, 0.4) for _ in (0,)), M()); a += bolzen([((e * 0.0, 0.070 + 0.199 * np.cos(q), np.sin(q) * 0.197), (0, np.cos(q), np.sin(q))) for q in np.linspace(-1.2, 1.0, 9) for e in (1,)], 0.0065, MESSING) + bolzen([((np.cos(w) * 0.187, 0.067, np.sin(w) * 0.205), (np.cos(w), 0, np.sin(w))) for w in np.arange(18) * TAU / 18], 0.0055, MESSING)
    # Lampe
    l = dr([(0, -0.050), (0.030, -0.050), (0.040, -0.040), (0.044, -0.006), (0.054, 0.004), (0.056, 0.018), (0.050, 0.022), (0.046, 0.014), (0.030, 0.0), (0.0, -0.010)], (32, 11, 7), 'metall', MESSING, 0.9, 32, 2 if S.art == 'voll' else 0).r(90, 0, 0); l = l + dr([(0.052, 0.018), (0.062, 0.020), (0.062, 0.028), (0.052, 0.030)], (32, 11, 7), 'eisen', EIS3, 0.6, 30).r(90, 0, 0); l = l + sum((ro([(np.cos(w) * 0.05, np.sin(w) * 0.05, 0.030), (0, 0, 0.040), (-np.cos(w) * 0.05, -np.sin(w) * 0.05, 0.030)], 0.0022, (6, 4), 'eisen', EIS2, 0.5) for w in (0.78, 2.36)), M()) if S.art != 'q' else l
    a += l.r(-6, 0, 0).t(0, 0.128, 0.222) + quader(0.040, 0.062, 0.030, 'eisen', 0.004 if S.art == 'voll' else 0, 1, EIS2, g=0.4).t(0, 0.128, 0.186); s = dr([(0, 0.014), (0.022, 0.012), (0.046, 0.0)], (24, 9, 7), 'weiss', '#ffdc90', 0, 180).verlauf('#ffb850', '#fff6d0').stoff('licht').r(90, 0, 0).r(-6, 0, 0).t(0, 0.1265, 0.240); a.teil(s, (0, 0.1265, 0.240), Motion('flackern', smin=0.93, smax=1.06, s_c=18, sy=1.0)); a.licht.append((0, 0.127, 0.262))
    if S.art == 'voll': a += ro(spline([(0.03, 0.10, 0.185), (0.09, 0.085, 0.185), (0.150, 0.088, 0.145), (0.186, 0.095, 0.06), (0.182, 0.093, -0.06), (0.12, 0.092, -0.165)], 7), 0.0042, (7,), 'leder', '#3a2a24', 0.1)
    if S.art != 'q':   # Kinnriemen liegt neben dem Rand
        b = spline([(-0.165, 0.045, 0.06), (-0.205, 0.012, 0.12), (-0.165, 0.004, 0.19), (-0.09, 0.004, 0.225), (-0.03, 0.005, 0.232)], 6); a += ro(b, 1, 0, 'leder', LED2, 0.1, quer=np.array([[-0.0095, -0.002], [0.0095, -0.002], [0.0095, 0.002], [-0.0095, 0.002]]), up=(0, 1, 0)); a += (ro([(-0.014, 0, 0), (0.014, 0, 0), (0.014, 0, 0.022), (-0.014, 0, 0.022), (-0.014, 0, 0)], 0.0022, (6, 4), 'metall', MESSING, 0.9)).t(-0.035, 0.007, 0.222) if S.art == 'voll' else M()
    a += raute_(0.018, 0.026, 0.36, 0.004).r(0, 90, 0).t(0.177, 0.115, 0.0) if S.art == 'voll' else M()


@modell('Vesper', 'Vesperdose und Flasche', 'Fundstücke', 'EL_Vesper', stufen=2, ao=0.12, note='Lackierte Blechdose mit Schnallen, Kupferflasche, angebissenes Brot und Käse, Tee dampft')
def vesper(a):
    fein = S.art == 'voll'; f = 0.012 if fein else 0; x0 = -0.062
    a += quader(0.318, 0.150, 0.196, 'lack', f, 0, PETROL, g=0.25).t(x0, 0.082, 0.0); a += quader(0.330, 0.010, 0.208, 'eisen', 0.003 if fein else 0, 0, EIS2, g=0.4).t(x0, 0.006, 0) if nah() else M()
    th = np.linspace(0, np.pi, je(voll=15, pc=6, q=4, pcf=4, qf=3)); p = np.stack([np.cos(th) * 0.102, 0.010 + np.sin(th) ** 0.7 * 0.052], 1); p = np.vstack([p, [[-0.102, 0]], [[0.102, 0]]]); d = platte(p[::-1] if False else p, 0.330, 0.004 if fein else 0, 'lack', PETROL2 if False else '#8fa0ac', 0.45).t(0, 0, -0.165).r(0, 90, 0).t(x0, 0.158, 0); a += d
    if fern(): a += dr([(0, 0), (0.046, 0.0), (0.050, 0.14), (0.02, 0.19), (0.018, 0.24), (0, 0.24)], (0, 0, 0, 6, 5), 'metall', KUP, 0.8).t(0.240, 0, 0.02); return
    for s in (-1, 1):
        a += quader(0.026, 0.066, 0.010, 'metall', 0.003 if fein else 0, 1, MESSING, g=0.9).t(x0 + s * 0.095, 0.152, 0.103); a += ro([(x0 + s * 0.095 - 0.016, 0.128, 0.108), (x0 + s * 0.095 - 0.016, 0.110, 0.112), (x0 + s * 0.095 + 0.016, 0.110, 0.112), (x0 + s * 0.095 + 0.016, 0.128, 0.108)], 0.0028, (6, 4), 'metall', MESSING, 0.9) if S.art != 'q' else M()
        a += quader(0.028, 0.020, 0.012, 'eisen', 0.002 if fein else 0, 1, EIS3, g=0.5).t(x0 + s * 0.07, 0.216, 0)
    t = np.linspace(-1, 1, je(voll=19, pc=7, q=4)); gr = ro(np.stack([x0 + t * 0.072, 0.222 + 0.034 * (1 - np.abs(t) ** 3), 0 * t], 1), 1, 0, 'leder', LED, 0.1, quer=np.array([[-0.014, -0.004], [0.014, -0.004], [0.012, 0.005], [-0.012, 0.005]]), up=(0, 1, 0)); a.teil(gr, (x0, 0.222, 0), pendelt(4, 2, (1, 0, 0))) if S.art != 'q' else a.__iadd__(gr)
    a += raute_(0.028, 0.040, 0.32, 0.005).t(x0, 0.082, 0.098); a += bolzen([((x0 + sx * 0.145, y, 0.098), (0, 0, 1)) for sx in (-1, 1) for y in (0.025, 0.135)], 0.006, MESSING)
    fl = dr([(0, 0), (0.044, 0.0), (0.050, 0.008), (0.050, 0.150), (0.046, 0.172), (0.026, 0.200), (0.0195, 0.215), (0.0195, 0.238), (0.024, 0.242), (0.024, 0.250), (0, 0.252)], (36, 11, 8), 'metall', KUP, 0.85, 45, 3 if fein else 0); fl = fl + dr([(0.0505, 0.040), (0.0525, 0.043), (0.0525, 0.102), (0.0505, 0.105)], (36, 11, 8), 'leder', LED2, 0.1, 30); fl = fl + dr([(0, 0.316), (0.012, 0.315), (0.017, 0.306), (0.0155, 0.250), (0, 0.250)][::-1], (16, 7, 5), 'eiche', BLASS, 0, 40); a += fl.t(0.240, 0, 0.020)
    a += ro(np.stack([0.240 + np.cos(q := np.linspace(-0.5, 2.6, je(voll=17, pc=6, q=3))) * 0.030, 0.232 + 0.030 * np.sin(q) - 0.0 * q, 0.020 + 0 * q], 1), 0.0022, (6, 4, 4), 'eisen', EIS3, 0.5) if fein else M()
    if S.art != 'q':
        becher = dr([(0, 0.004), (0.022, 0.004), (0.025, 0.0), (0.030, 0.052), (0.0325, 0.055), (0.0315, 0.057), (0.028, 0.053), (0.024, 0.040), (0, 0.040)], (28, 9), 'metall', '#c4ccd8', 0.7, 30); becher.C[(becher.P[:, 1] > 0.0395) & (np.hypot(becher.P[:, 0], becher.P[:, 2]) < 0.0245) & (becher.P[:, 1] < 0.041)] = lin('#6a3414'); a += (becher + ro([(0.030, 0.045, 0), (0.046, 0.040, 0), (0.046, 0.020, 0), (0.028, 0.013, 0)], 0.003, (6, 4), 'metall', '#c4ccd8', 0.7)).r(0, 25, 0).t(0.155, 0, 0.098)
        for i in range(2): p = (0.153 + 0.005 * i, 0.072 + 0.022 * i, 0.098); a.teil(kugel(0.0075 - 0.002 * i, voll_(je(voll=10, pc=5)), 'papier', '#f4f4ff', sy=1.9).t(*p), p, Motion('starr', bob=0.007, bob_c=3, smin=0.55, smax=1.25, s_c=3, sy=1.6, ph=0.45 * i))
    if fein:   # Brotkanten und Käse vor der Dose
        a += brocken((0.036, 0.017, 0.020), 610, 10, 8, 3, 0.1, c='#c88a4c', c2='#e8bc7c', stoff='leder', hell=0.1).t(-0.150, 0.017, 0.115) + platte(np.array([[0, 0], [0.052, 0.006], [0.050, 0.022], [0, 0.034]]), 0.022, 0.003, 'papier', '#ffcc50').r(-90, 0, 0).t(-0.095, 0.0, 0.134)


@modell('Vermessung', 'Markscheider-Kompass', 'Fundstücke', 'EL_Vermessung', stufen=2, ao=0.10, note='Nadel zittert und sucht Norden, Windrose, Gradkranz, Rautenkristall als Lager')
def kompass(a):
    n = (72, 20, 12, 8, 6); a += dr([(0, 0.0), (0.205, 0.0), (0.222, 0.008), (0.228, 0.022), (0.220, 0.040), (0.232, 0.052), (0.232, 0.064), (0.224, 0.074), (0.206, 0.076), (0.200, 0.068), (0.200, 0.050)], n, 'metall', MESSING, 0.95, 32, 2 if S.art == 'voll' else 0); a += dr([(0.201, 0.050), (0, 0.050)], n, 'lack', '#222a44', 0.2, 180)
    if fern(): a.fest = a.fest + platte(np.array([[-0.024, 0], [0, -0.17], [0.024, 0], [0, 0.17]]), 0.006, 0, 'metall', '#e8e0d0', 0.6, unten=False).r(-90, 0, 0).r(0, 28, 0).t(0, 0.056, 0); return
    z = je(voll=72, pc=12, q=8)
    for i in range(z): gr = i % (z // 4) == 0; mi = i % (z // 12 or 1) == 0; l = 0.026 if gr else 0.018 if mi else 0.010; a += quader(0.0055 if gr else 0.0035 if mi else 0.0018, 0.0026, l, 'metall', 0, 2, GO2 if gr or mi else MESSING, g=0.9).t(0, 0.0515, 0.192 - l / 2).r(0, 360 * i / z, 0)
    r = lambda L, b, d, c1, c2: sum((platte(np.array([[0, 0], [b, b], [0, L]]) if e > 0 else np.array([[0, 0], [0, L], [-b, b]]), d, 0, 'metall', c1 if e > 0 else c2, 0.8, unten=False).r(-90, 0, 0).r(0, 90 * k, 0) for k in range(4) for e in (-1, 1)), M())
    a += r(0.142, 0.026, 0.0034, GO, '#9c6a24').t(0, 0.050, 0); a += r(0.098, 0.020, 0.0022, '#7fb8c0', PETROL2).r(0, 45, 0).t(0, 0.050, 0) + ring_(0.150, 0.0016, 0.0508, (61, 20), (6, 4)) + ring_(0.060, 0.0014, 0.053, (41, 14), (6, 4)) if S.art != 'q' else M()
    nd = sum((platte(np.array([[-0.017, 0], [0.017, 0], [0.004, 0.158], [0, 0.166], [-0.004, 0.158]]), 0.0055, 0.0015 if S.art == 'voll' else 0, 'lack', c, 0.3).r(-90, 0, 0).r(0, k, 0) for k, c in ((0, '#e8402c'), (180, '#f0ece0'))), M()); nd = nd + platte(raute2d(0.009, 0.020), 0.003, 0, 'metall', GO2, 1.0).r(-90, 0, 0).t(0, 0.005, -0.085) if S.art == 'voll' else nd
    nd = nd.t(0, 0.064, 0) + dr([(0, 0.082), (0.010, 0.080), (0.016, 0.072), (0.016, 0.062), (0, 0.062)][::-1], (20, 8, 6), 'metall', MESSING, 0.95, 35); a.teil(nd.r(0, -28, 0), (0, 0.066, 0), Motion('starr', osc=11, osc_c=7)); a.teil(dr([(0, 0.012), (0.0075, 0.004), (0, 0)][::-1], (6, 6, 6), 'kristall', AQ2, 0, 5).stoff('aqua').t(0, 0.081, 0), (0, 0.085, 0), pulst(0.12, 5))
    a += ring_(0.030, 0.0065, 0, (29, 11, 7), (9, 5, 4)).r(-12, 0, 0).t(0, 0.034, -0.266) + quader(0.030, 0.026, 0.026, 'metall', 0.004 if S.art == 'voll' else 0, 0, MESSING, g=0.95).t(0, 0.036, -0.232)
    if S.art == 'voll':   # Visier, Perlrand, Schrauben, Fußpunkte
        a += sum((kugel(0.0035, 8, 'metall', GO2, 1.0).t(np.cos(w) * 0.2155, 0.0755, np.sin(w) * 0.2155) for w in np.arange(72) * TAU / 72), M()); a += quader(0.030, 0.006, 0.016, 'metall', 0.002, 0, MESSING, g=0.95).t(0, 0.077, 0.214) + sum((quader(0.0035, 0.026, 0.010, 'metall', 0.001, 1, MESSING, g=0.95).t(s * 0.009, 0.092, 0.214) for s in (-1, 1)), M()); a += bolzen([((np.cos(w) * 0.2285, 0.058, np.sin(w) * 0.2285), (np.cos(w), 0, np.sin(w))) for w in np.arange(8) * TAU / 8 + 0.3], 0.006, GO2)


@modell('Proben', 'Kasten mit Gesteinsproben', 'Fundstücke', 'EL_Proben', stufen=2, ao=0.18, note='Kohle, Golderz und Leuchtkristalle in Fächern, Zettel, Lupe; Kristalle funkeln')
def proben(a):
    X, Z = 0.305, 0.210; h = 0.095
    for s in (-1, 1): a += brett(2 * X, h, 0.018, HOLZ, ax=0, seed=701).t(0, h / 2, s * (Z - 0.009)); a += brett(2 * Z - 0.036, h, 0.018, HOLZ2, ax=0, seed=703).r(0, 90, 0).t(s * (X - 0.009), h / 2, 0)
    a += quader(2 * X - 0.03, 0.012, 2 * Z - 0.03, 'eiche', 0, 0, DUNKEL).t(0, 0.012, 0)
    if fern(): a += quader(0.17, 0.06, 0.36, 'kohle', 0, 0, KOHLE).t(-0.19, 0.05, 0) + quader(0.17, 0.06, 0.36, 'erz', 0, 0, '#ffe0a0').t(0, 0.05, 0) + quader(0.17, 0.06, 0.36, 'kristall', 0, 0, AQ).stoff('aqua').t(0.19, 0.05, 0); return
    for x in (-0.100, 0.100): a += brett(2 * Z - 0.036, h - 0.012, 0.012, HOLZ, ax=0, seed=705).r(0, 90, 0).t(x, h / 2, 0)
    g = np.random.default_rng(700)
    if S.art == 'voll': a += bolzen([((sx * (X - 0.009), y, sz * Z), (0, 0, sz)) for sx in (-1, 1) for sz in (-1, 1) for y in (0.022, 0.072)], 0.005, MESSING); a += sum((quader(0.036, h * 0.9, 0.003, 'eisen', 0.001, 1, EIS, g=0.4).t(sx * (X - 0.020), h / 2, sz * (Z + 0.001)) for sx in (-1, 1) for sz in (-1, 1)), M())
    for i in range(je(voll=13, pc=6, q=3)): a += brocken_((g.uniform(0.030, 0.046), g.uniform(0.024, 0.036), g.uniform(0.028, 0.044)), 710 + i, 8, (KOHLE, '#4c4a5c')[i % 2]).r(0, g.uniform(0, 360), 0).t(-0.200 + 0.048 * (i % 2 * 2 - 1) * (0.9 if i < 8 else 0.4), 0.042 + 0.034 * (i >= 8), -0.145 + 0.29 * ((i % 8) // 2 + 0.5) / je(voll=4, pc=3, q=2) if i < 8 else g.uniform(-0.1, 0.1))
    for i in range(je(voll=9, pc=5, q=3)): a += brocken_((g.uniform(0.034, 0.050), g.uniform(0.028, 0.040), g.uniform(0.032, 0.046)), 740 + i, 8, ('#fff0c0', '#ffe0a0')[i % 2], stoff='erz', glanz_=0.55).r(0, g.uniform(0, 360), 0).t(0.040 * (i % 2 * 2 - 1) * (1 if i < 6 else 0.3), 0.046 + 0.034 * (i >= 6), -0.13 + 0.26 * ((i % 6) // 2 + 0.5) / 3)
    a += sum((brocken_((s := g.uniform(0.008, 0.014), s * 0.8, s), 780 + i, 6, GO, stoff='metall', glanz_=1.0).t(g.uniform(-0.065, 0.065), 0.092 + g.uniform(-0.016, 0.004), g.uniform(-0.11, 0.10)) for i in range(je(voll=16, pc=5, q=2))), M())   # Goldkörner im Erz
    a += sum((brocken_((0.040, 0.020, 0.050), 760 + i, 6, '#5a6a72', stoff='stein').t(0.2 + 0.03 * (i % 2 * 2 - 1), 0.030, -0.10 + i * 0.10) for i in range(je(voll=3, pc=2, q=1))), M())
    L = [(0.170, 0.040, -0.120, 0.016, 0.110, 14, 20), (0.225, 0.040, -0.085, 0.013, 0.080, 28, 120), (0.200, 0.040, -0.010, 0.019, 0.124, 6, 200), (0.155, 0.040, 0.020, 0.012, 0.075, 32, 260), (0.235, 0.040, 0.050, 0.014, 0.090, 26, 80), (0.185, 0.040, 0.115, 0.017, 0.105, 12, 330), (0.232, 0.040, 0.135, 0.011, 0.070, 30, 60), (0.150, 0.038, 0.140, 0.010, 0.060, 30, 230), (0.150, 0.038, -0.160, 0.009, 0.055, 24, 230)][:je(voll=9, pc=5, q=3)]
    with grob(q='pcf'): a.teil(druse(L, 77), (0.2, 0.04, 0), pulst(0.03, 4))
    funken(a, [(0.17, 0.13, -0.12), (0.2, 0.15, 0.0), (0.19, 0.13, 0.11)], 'aqua', AQ2, 0.006, 0.22, 3, 9)
    if S.art != 'q':
        for i, x in enumerate((-0.2, 0.0, 0.2)): a += quader(0.070, 0.036, 0.0022, 'metall', 0, 0, MESSING, g=0.9).t(x, 0.050, Z + 0.001) + quader(0.060, 0.026, 0.0012, 'papier', 0, 0, PAP).t(x, 0.050, Z + 0.0025); a += sum((quader(0.040 - 0.012 * (k % 2), 0.0018, 0.0006, 'weiss', 0, 0, '#5a3a28').t(x - 0.004 * (k % 2), 0.057 - k * 0.0065, Z + 0.0034) for k in range(3)), M()) if S.art == 'voll' else M()
        a += (ring_(0.034, 0.0045, 0, (33, 13), (8, 5)) + dr([(0.031, 0), (0.016, 0.003), (0, 0.004)], (24, 10), 'weiss', '#c4f0f0', 0.9, 180) + ro([(0.036, 0, 0), (0.052, 0, 0)], 0.0045, (8, 5), 'metall', MESSING, 0.9) + dr([(0.0050, 0), (0.0075, 0.012), (0.0065, 0.035), (0.0080, 0.058), (0, 0.062)], (14, 6), 'eiche', LED, 0, 60, 2).r(0, 0, -90).t(0.050, 0, 0)).r(0, 25, 0).r(0, 0, 9).t(-0.045, 0.108, 0.115)


def marke(c, z, nr=0):
    """Fahrmarke am Ring: gelochte Blechscheibe mit geprägter Raute, hängt vom Ursprung nach unten; Vorderseite +z."""
    n = voll_(je(voll=30, pc=8, q=6)); m = ro([(np.cos(t) * 0.011, -0.011 + np.sin(t) * 0.011, 0) for t in np.linspace(0, TAU, je(voll=17, pc=7, q=5))], 0.0018, (6, 4, 4), 'eisen', EIS3, 0.6, geschlossen=True) if S.art != 'q' else M()
    m = m + dr([(0, 0.0045), (0.024, 0.0045), (0.028, 0.0062), (0.032, 0.0055), (0.0335, 0.002), (0.0335, -0.002), (0, -0.002)][::-1] if S.art == 'voll' else [(0, -0.002), (0.0335, -0.002), (0.0335, 0.0045), (0, 0.0045)], (30, 9, 6), 'metall', c, 0.9, 30).r(90, 0, 0).t(0, -0.052, 0)
    if S.art == 'voll': m = m + raute_(0.011, 0.016, 0.34, 0.0022, GO2 if c != GO2 else '#a87428').t(0, -0.052, 0.0045) + dr([(0.003, 0.007), (0.0052, 0.007), (0.0052, 0.0)], (12,), 'metall', '#5a4028', 0.6).r(90, 0, 0).t(0, -0.027, -0.001) + sum((quader(0.0016, 0.0045, 0.001, 'metall', 0, 1, '#5a4028', g=0.4).t(np.cos(w) * 0.0205, -0.052 + np.sin(w) * 0.0205, 0.005) for w in np.arange(12) * TAU / 12), M())
    return m.t(0, 0, z)


@modell('Marken', 'Markentafel', 'Fundstücke', 'EL_Marken', stufen=2, ao=0.15, note='Fahrmarken der Bergleute pendeln an ihren Haken, eine fehlt; Schauseite +Z wie bisher')
def marken(a):
    X, H = 0.327, 0.560; b = 0.050
    if fern():
        a += quader(2 * X, H, 0.03, 'eiche', 0, 0, HOLZ2).t(0, H / 2, 0) + quader(2 * X - 2 * b, H - 2 * b, 0.006, 'samt', 0, 0, '#4a2830').t(0, H / 2, 0.017); a += sum((quader(0.055, 0.055, 0.008, 'metall', 0, 0, c, g=0.8).t(x, y, 0.024) for x, y, c in ((-0.16, 0.38, MESSING), (0, 0.38, PETROL), (0.16, 0.38, MESSING), (-0.08, 0.19, PETROL), (0.1, 0.19, MESSING))), M()); return
    for y in (b / 2, H - b / 2): a += brett(2 * X, b, 0.034, HOLZ2, ax=0, seed=801).t(0, y, 0.006)
    for s in (-1, 1): a += brett(H - 2 * b, b, 0.030, HOLZ, ax=0, seed=803).r(0, 0, 90).t(s * (X - b / 2), H / 2, 0.005)
    a += quader(2 * X - 2 * b, H - 2 * b, 0.012, 'leder', 0, 0, '#6a3034').t(0, H / 2, -0.004)
    if S.art != 'q': a += bolzen([((sx * (X - b / 2), y, 0.023), (0, 0, 1)) for sx in (-1, 1) for y in (b / 2, H - b / 2)], 0.013, MESSING); a += tafel(0.15, 0.040, 0.005, '#343a50', MESSING, 0.017).t(0, H - b / 2, 0.023)
    a += sum((quader(0.05, 0.014, 0.10, 'eiche', 0.003 if S.art == 'voll' else 0, 2, HOLZ).t(s * 0.24, 0.007, 0.035) for s in (-1, 1)), M())
    g = np.random.default_rng(810); L = []; reihen = (0.468, 0.346, 0.224)
    for j, y in enumerate(reihen):
        a += brett(2 * X - 2 * b - 0.01, 0.018, 0.012, HOLZ, ax=0, seed=812 + j).t(0, y + 0.004, 0.008) if S.art != 'q' else M(); n = (5, 5, 5)[j]
        for i in range(n):
            x = -0.21 + i * 0.105
            if S.art != 'q': a += ro([(x, y + 0.006, 0.012), (x, y + 0.004, 0.030), (x, y - 0.006, 0.034), (x, y - 0.004, 0.040), (x, y + 0.004, 0.041)], 0.0024, (6, 4), 'metall', MESSING, 0.9)
            if (j, i) in ((0, 3), (2, 1), (2, 4), (1, 0)): continue
            L.append((x, y - 0.002, int(g.integers(4))))
    grp = {}
    for k, (x, y, c) in enumerate(L): m = marke((MESSING, PETROL, KUP, GO2)[c], 0.0).r(0, 0, g.uniform(-5, 5)).t(x, y, 0.036); grp.setdefault(k if S.art == 'voll' else k % 3, []).append((m, x, y))
    for k, q in grp.items(): m = sum((e[0] for e in q), M()); piv = (float(np.mean([e[1] for e in q])), max(e[2] for e in q), 0.036); a.teil(m, piv, pendelt(5.0 if S.art == 'voll' else 1.2, 3 + k % 3, (0, 0, 1), ph=(k * 0.37) % 1)) if S.art != 'q' else a.__iadd__(m)
    a += quader(0.40, 0.075, 0.0016, 'papier', 0, 0, PAP).r(0, 0, -1.5).t(0.0, 0.098, 0.004) if S.art != 'q' else M()
    if S.art == 'voll': a += sum((quader(g.uniform(0.07, 0.15), 0.003, 0.0008, 'weiss', 0, 0, '#5a3a28').r(0, 0, -1.5).t(-0.10 + 0.19 * (k % 2), 0.118 - (k // 2) * 0.011, 0.0052) for k in range(8)), M()) + nagel([((x, 0.098, 0.004), (0, 0, 1)) for x in (-0.185, 0.185)], 0.006, MESSING)


# ---------------------------------------------------------------- Werkzeug und Schilder
def schaufel(p, q, n=(0, 0, 1), c=HOLZ2):
    """Kohlenschaufel: p = Blattspitze, q = Griff."""
    p, q, n = A(*p), A(*q), A(*n); y = norm(q - p); z = norm(n - y * (n @ y)); R = np.stack([np.cross(y, z), y, z], 1); L = np.linalg.norm(q - p); w = 0.118
    def fn(u, v): x = (u - 0.5) * 2; b = w * (np.clip(v / 0.30, 0, 1) ** 0.42) * (1 - 0.10 * v); return np.stack([x * b, v * 0.30, 0.030 * x ** 2 * np.clip(v * 2, 0, 1) - 0.012 * np.sin(v * np.pi)], -1)
    b = flaeche(fn, voll_(je(voll=18, pc=4, q=2, pcf=1, qf=1)), voll_(je(voll=18, pc=4, q=2, pcf=2, qf=1)), 'eisen', EIS3, 0.55, dick=0.006, minu=1, minv=1); m = b
    m = m + ro([(0, 0.255, -0.010), (0, 0.32, -0.012), (0, 0.44, -0.014)], (lambda t: 0.024 - 0.005 * t) if nah() else 0.02, (12, 6, 5, 4, 4), 'eisen', EIS, 0.45) if not fern() else m
    m = m + stiel_((0, 0.38 if nah() else 0.28, -0.014), (0, L - 0.09, -0.010), 0.0165, c)
    if nah(): m = m + ro([(-0.052, L - 0.012, -0.010), (-0.050, L - 0.055, -0.010), (-0.020, L - 0.095, -0.010), (0.020, L - 0.095, -0.010), (0.050, L - 0.055, -0.010), (0.052, L - 0.012, -0.010)], 0.0085, (9, 5, 4), 'eisen', EIS2, 0.45) + dr([(0.010, -0.062), (0.0165, -0.056), (0.0145, 0), (0.0165, 0.056), (0.010, 0.062)], (14, 6, 5), 'eiche', c, 0, laengs=True).r(0, 0, 90).t(0, L - 0.012, -0.010)
    if S.art == 'voll': m = m + bolzen([((0, y_, 0.008), (0, 0, 1)) for y_ in (0.33, 0.40)], 0.0055, EIS3)
    return m.mat(R).t(*p)


@modell('Werkzeug', 'Hacke, Schaufel und Fäustel', 'Einrichtung', 'EL_Werkzeug', stufen=2, ao=0.12, note='Lehnt an der Wand (z = 0), Schauseite −Z; geschliffene Schneiden, Lederwicklung')
def werkzeug(a):
    a += hacke((-0.150, 0.0, -0.345), (-0.335, 1.362, -0.082), 0.60, HOLZ2, 0.0185, n=(0, 0, -1))
    a += schaufel((0.115, 0.0, -0.290), (0.145, 1.235, -0.050), (0, 0, -1), HOLZ)
    p, q = A(0.340, 0.0, -0.355), A(0.540, 1.275, -0.105); y = norm(q - p); z = norm(A(0, 0, -1) - y * -y[2]); R = np.stack([np.cross(y, z), y, z], 1); L = np.linalg.norm(q - p); m = stiel_((0, 0, 0), (0, L, 0), 0.0195, HOLZ2)
    k = quader(0.270, 0.128, 0.120, 'eisen', 0.018 if S.art == 'voll' else 0.012, 0, EIS3, g=0.5, lf=S.art == 'pc') if nah() else quader(0.27, 0.128, 0.12, 'eisen', 0, 0, EIS3, g=0.5); m = m + k.t(0, L - 0.052, 0)
    if S.art != 'q' and nah(): m = m + sum((quader(0.018, 0.136, 0.128, 'eisen', 0.004 if S.art == 'voll' else 0, 1, EIS2, g=0.4).t(s * 0.088, L - 0.052, 0) for s in (-1, 1)), M()) + quader(0.03, 0.014, 0.012, 'metall', 0, 0, STAHL, g=0.8).t(0, L + 0.006, 0) + sum((ring_(0.0255, 0.0045, L - 0.175 - i * 0.0125, (17, 8, 0), (5, 4, 4), 'leder', LED2, 0) for i in range(je(voll=6, pc=2))), M())
    a += m.mat(R).t(*p)
    if S.art == 'voll':   # Kohlengrus an den Füßen
        g = np.random.default_rng(850); a += sum((brocken_((s := g.uniform(0.008, 0.020), s * 0.7, s), 851 + i, 5).r(0, g.uniform(0, 360), 0).t(g.uniform(-0.24, 0.42), 0.006, g.uniform(-0.35, -0.24)) for i in range(16)), M())


@modell('Warnschild', 'Warnschranke', 'Einrichtung', 'EL_Warnschild', stufen=2, ao=0.18, note='Tafel mit rotem Kreuz schwingt an Ketten, Warnlampe flackert')
def warnschild(a):
    for s in (-1, 1):
        for e in (-1, 1): a += kante((s * 0.60 - 0.0, 0.0, e * 0.246), (s * 0.545, 1.19, e * 0.010), 0.085, 0.060, HOLZ if s * e > 0 else DUNKEL, n=(0, 0, 1), f=0.010)
        if nah(): a += kante((s * 0.59, 0.36, -0.185), (s * 0.59, 0.36, 0.185), 0.050, 0.030, DUNKEL, n=(1, 0, 0), f=0.006); a += quader(0.105, 0.060, 0.105, 'eisen', 0.004 if S.art == 'voll' else 0, 0, EIS, g=0.4).t(s * 0.547, 1.128, 0); a += bolzen([((s * 0.547, 1.128, e * 0.0525), (0, 0, e)) for e in (-1, 1)], 0.016, EIS3, 'sechs')
    for y, z, c, k in ((0.955, 0.075, HOLZ2, 1.2), (0.330, 0.155, HOLZ, -1.0)): a += kante((-0.768, y - 0.012 * k, z), (0.768, y + 0.012 * k, z), 0.105, 0.030, c, f=0.008, krumm=0.004); a += bolzen([((s * 0.575 + e * 0.025, y + e * 0.02, z + 0.016), (0, 0, 1)) for s in (-1, 1) for e in (-1, 1)], 0.012, EIS3)
    b = M(); w, h, yo = 0.560, 0.470, 0.845; z0 = 0.150
    if fern(): b = quader(w, h, 0.03, 'altholz', 0, 0, '#4a4452').t(0, yo - h / 2, z0) + sum((quader(0.58, 0.08, 0.008, 'lack', 0, 0, ROT).r(0, 0, e * 40).t(0, yo - h / 2, z0 + 0.018 + 0.002 * e) for e in (-1, 1)), M()); a += b; return
    n = je(voll=4, pc=4, q=2)
    for i in range(n): b = b + brett(w + (0.012 * (-1) ** i if S.art == 'voll' else 0), h / n - 0.004, 0.026, ('#565064', '#4c4658', '#605a6e', '#504a5c')[i], 'altholz', ax=0, seed=870 + i).t(0.004 * (-1) ** i, yo - (i + 0.5) * h / n, z0)
    for x in (-0.21, 0.21): b = b + (quader(0.036, h + 0.02, 0.010, 'eisen', 0.003 if S.art == 'voll' else 0, 1, EIS, g=0.4).t(x, yo - h / 2, z0 + 0.017) if S.art != 'q' else M()); b = b + bolzen([((x, yo - q * h, z0 + 0.022), (0, 0, 1)) for q in (0.12, 0.37, 0.63, 0.88)], 0.010, EIS3)
    for e in (-1, 1): b = b + brett(0.585, 0.082, 0.012, '#ff5a34', 'lack', 0.004, 0, 880 + e).r(0, 0, e * 39.5).t(0, yo - h / 2, z0 + 0.027 + 0.006 * e)
    b = b + bolzen([((0, yo - h / 2, z0 + 0.039), (0, 0, 1))] + [((x * 0.19, yo - h / 2 + y * 0.157, z0 + 0.034), (0, 0, 1)) for x in (-1, 1) for y in (-1, 1)], 0.014, MESSING)
    for x in (-0.21, 0.21): b = b + (kette(0.965, 0.845, 0.050, 0.030, 0.0052).t(x, 0, 0.125) if S.art != 'q' else quader(0.012, 0.13, 0.012, 'eisen', 0, 1, EIS3).t(x, 0.905, 0.125))
    a.teil(b, (0, 0.965, 0.125), pendelt(3.5, 3, (1, 0, 0)))
    # Warnlampe auf dem oberen Holm
    x, y, z = 0.40, 1.010, 0.068; l = dr([(0, 0), (0.040, 0.0), (0.044, 0.012), (0.034, 0.018), (0, 0.018)], (26, 9, 7), 'eisen', EIS2, 0.5) + dr([(0.036, 0.110), (0.042, 0.112), (0.030, 0.135), (0.012, 0.150), (0, 0.152)], (26, 9, 7), 'eisen', EIS2, 0.5) + ro([(np.cos(t) * 0.020, 0.150 + np.sin(t) * 0.022, 0) for t in np.linspace(0, np.pi, je(voll=11, pc=5, q=4))], 0.0035, (6, 4, 4), 'eisen', EIS3, 0.5)
    l = l + (sum((ro([(np.cos(w_) * 0.036, 0.014, np.sin(w_) * 0.036), (np.cos(w_) * 0.040, 0.06, np.sin(w_) * 0.040), (np.cos(w_) * 0.036, 0.112, np.sin(w_) * 0.036)], 0.0028, (6, 4), 'eisen', EIS3, 0.5) for w_ in np.arange(4) * TAU / 4 + 0.78), M()) if S.art != 'q' else M()); a += l.t(x, y, z)
    a.teil(dr([(0, 0.018), (0.026, 0.020), (0.032, 0.06), (0.026, 0.108), (0, 0.112)], (18, 7, 6), 'metall', '#ff5a30', 0, 90, 2).verlauf('#d81408', '#ff5030').stoff('gluehen').t(x, y, z), (x, y + 0.06, z), Motion('flackern', smin=0.90, smax=1.05, s_c=12, sy=0.5)); a.licht.append((x, y + 0.06, z))


@modell('Wegweiser', 'Grubenwegweiser', 'Einrichtung', 'EL_Wegweiser', stufen=2, ao=0.18, note='Pfeil +X, petrol lackiert; Tafel und Laterne schaukeln an Ketten')
def wegweiser(a):
    a += stempel((0, -0.02, 0), (0, 1.86, 0), 0.066, 0.054, HOLZ, 900, 0.012, n=je(voll=24, pc=9, q=7, pcf=5, qf=4), seg=je(voll=30, pc=3, q=1, pcf=1, qf=1))
    a += dr([(0, 1.911), (0.030, 1.890), (0.066, 1.862), (0.068, 1.846), (0.058, 1.842)], (24, 9, 7, 5, 4), 'metall', MESSING, 0.95, 30)
    if nah():
        for y in (0.10, 0.70, 1.32): a += dr([(0.055, y - 0.020), (0.073, y - 0.020), (0.073, y + 0.020), (0.055, y + 0.020)], (24, 9, 7), 'eisen' if y > 0.2 else 'metall', EIS if y > 0.2 else MESSING, 0.6, 30)
        for i in range(je(voll=7, pc=4, q=2)): w = i * TAU / je(voll=7, pc=4, q=2); a += brocken_((0.052, 0.038, 0.046), 905 + i, 7, FELS, stoff='stein').r(0, i * 50, 0).t(np.cos(w) * 0.075, 0.018, np.sin(w) * 0.075)
        a += kante((-0.37, 1.735, 0.0), (0.44, 1.735, 0.0), 0.050, 0.044, HOLZ2, f=0.006); a += kante((0.045, 1.56, 0), (0.20, 1.72, 0), 0.034, 0.030, DUNKEL, f=0.004) if S.art != 'q' else M(); a += bolzen([((0, 1.735, 0.060), (0, 0, 1))], 0.015, EIS3, 'sechs')
    y, h, z = 1.545, 0.215, 0.085; P = np.array([[-0.400, -h / 2], [0.400, -h / 2], [0.400, h / 2], [-0.400, h / 2], [-0.350, 0]]); b = M()
    if fern(): b = platte(P, 0.03, 0, 'lack', PETROL, 0.2, unten=False).t(0, y, z - 0.015) + platte(P, 0.03, 0, 'lack', PETROL, 0.2, unten=False).r(0, 180, 0).sx().t(0, y, z - 0.015) if False else quader(0.80, h, 0.03, 'lack', 0, 0, PETROL, g=0.2).t(0, y, z); b = b + platte(np.array([[0.40, -0.165], [0.640, 0], [0.40, 0.165]]), 0.034, 0, 'metall', MESSING, 0.9).t(0, y, z - 0.017); a += b; return
    for i, (u, o) in enumerate(((-h / 2, -0.004), (0.004, h / 2))): b = b + platte(np.array([[-0.454 + 0.055 * i, u], [0.430, u], [0.430, o], [-0.454 + 0.055 * (1 - i), o]]), 0.026, 0.004 if S.art == 'voll' else 0, 'lack', (PETROL, '#259a90')[i], 0.2).t(0, y, z - 0.013)
    sp = np.array([[0.415, -0.030], [0.415, -0.168], [0.644, 0], [0.415, 0.168], [0.415, 0.030], [0.455, 0]]); b = b + platte(sp, 0.036, 0.005 if S.art == 'voll' else 0, 'metall', MESSING, 0.95).t(0, y, z - 0.018)
    for i in range(3 if S.art != 'q' else 2):
        x = -0.235 + i * 0.165; c = np.array([[x, -0.066], [x + 0.045, -0.066], [x + 0.105, 0], [x + 0.045, 0.066], [x, 0.066], [x + 0.060, 0]]); b = b + platte(c, 0.005, 0.001 if S.art == 'voll' else 0, 'lack', '#fff4dc', 0.1, unten=False).t(0, y, z + 0.0132); b = b + (platte(c * [1, 1], 0.005, 0, 'lack', '#fff4dc', 0.1, unten=False).sz().t(0, y, z - 0.0132) if S.art != 'q' else M())
    if S.art != 'q':
        for x in (-0.30, 0.33): b = b + quader(0.034, h + 0.03, 0.042, 'eisen', 0.003 if S.art == 'voll' else 0, 1, EIS, g=0.4).t(x, y, z); b = b + bolzen([((x, y + s * 0.07, z + 0.021), (0, 0, 1)) for s in (-1, 1)], 0.010, MESSING)
    for x in (-0.30, 0.33): b = b + (kette(1.735, y + h / 2 + 0.005, 0.042, 0.026, 0.0045).t(x, 0, 0.050) if S.art != 'q' else quader(0.012, 0.09, 0.012, 'eisen', 0, 1, EIS3).t(x, 1.69, 0.055))
    a.teil(b, (0, 1.735, 0.045), pendelt(2.6, 3, (1, 0, 0)))
    # kleine Laterne am Balkenende
    x, yo = -0.345, 1.715; l = ro([(0, 0, 0), (0, -0.030, 0)], 0.003, (6, 4, 4), 'eisen', EIS3, 0.5) + dr([(0, -0.028), (0.014, -0.034), (0.044, -0.062), (0.046, -0.070), (0.036, -0.072)][::-1], (20, 7, 6), 'metall', MESSING, 0.9, 30) + dr([(0, -0.185), (0.036, -0.185), (0.042, -0.176), (0.036, -0.164), (0, -0.164)], (20, 7, 6), 'metall', MESSING, 0.9, 30); l = l + (sum((ro([(np.cos(w) * 0.037, -0.070, np.sin(w) * 0.037), (np.cos(w) * 0.037, -0.166, np.sin(w) * 0.037)], 0.0028, (6, 4), 'eisen', EIS2, 0.5) for w in np.arange(4) * TAU / 4), M()) if S.art != 'q' else M())
    l = l + dr([(0, -0.162), (0.012, -0.150), (0.015, -0.125), (0.007, -0.095), (0, -0.078)], (14, 6, 5), 'metall', '#ffc060', 0, 180, 2).verlauf('#ff8a28', '#fff0b0').stoff('licht'); a.teil(l.t(x, yo, 0.0), (x, yo, 0), pendelt(7, 4, (1, 0, 0.35), ph=0.3)); a.licht.append((x, yo - 0.12, 0))


# ---------------------------------------------------------------- Truhe
def truhe_unten(a):
    fein = S.art == 'voll'; X, Z = 0.440, 0.272; g = np.random.default_rng(1000); B = ((0.030, 0.150), (0.153, 0.273), (0.276, 0.396)); q3 = S.art == 'q'
    for i, (y0, y1) in enumerate(B):
        for s in (-1, 1): a += brett(2 * X, y1 - y0, 0.030, ('#cfae94', HOLZ, HOLZ2)[i], ax=0, seed=1001 + i).t(0, (y0 + y1) / 2, s * (Z - 0.004)); a += brett(2 * Z - 0.02, y1 - y0, 0.028, (HOLZ, '#cfae94', HOLZ2)[i], ax=0, seed=1010 + i).r(0, 90, 0).t(s * (X - 0.010), (y0 + y1) / 2, 0)
    for x in (-0.268, 0.268): a += quader(0.066, 0.385, 0.012, 'eisen', 0.004 if fein else 0, 1, EIS, g=0.45).t(x, 0.205, Z + 0.017); a += quader(0.066, 0.385, 0.012, 'eisen', 0.004 if fein else 0, 1, EIS, g=0.45).t(x, 0.205, -Z - 0.014) if not q3 else M(); a += bolzen([((x, y, Z + 0.023), (0, 0, 1)) for y in (0.065, 0.205, 0.345)], 0.0135, MESSING)
    for sx in (-1, 1):
        for sz in (-1, 1):
            a += dr([(0, 0.032), (0.040, 0.030), (0.044, 0.016), (0.034, 0.0), (0, 0.0)][::-1], (16, 7, 5), 'eisen', EIS2, 0.5, 40).t(sx * 0.402, 0, sz * 0.236)
            a += quader(0.085, 0.385, 0.012, 'eisen', 0.004 if fein else 0, 1, EIS2, g=0.4).t(sx * 0.4155, 0.208, sz * (Z + 0.0165) - (0.0 if sz > 0 else 0.0)) + quader(0.012, 0.385, 0.085, 'eisen', 0.004 if fein else 0, 1, EIS2, g=0.4).t(sx * 0.4520, 0.208, sz * 0.2465)
            a += bolzen([((sx * 0.415, y, sz * (Z + 0.0225)), (0, 0, sz)) for y in (0.05, 0.37)] + [((sx * 0.458, y, sz * 0.247), (sx, 0, 0)) for y in (0.05, 0.37)], 0.011, EIS3)
        t = np.linspace(0, np.pi, je(voll=19, pc=7, q=4)); gr = ro(np.stack([sx * (0.452 + 0.008 * np.sin(t)), 0.245 - 0.062 * np.sin(t) ** 0.7, 0.078 * np.cos(t)], 1), 0.0085, (9, 5, 4), 'eisen', EIS3, 0.55); a += gr; a += sum((quader(0.012, 0.045, 0.036, 'eisen', 0.003 if fein else 0, 1, EIS, g=0.4).t(sx * 0.4515, 0.252, z * 0.078) for z in (-1, 1)), M()) if not q3 else M()
    # Schlossplatte mit Raute und Kristall
    P = np.array([[0.080, -0.070], [0.095, 0.0], [0.080, 0.070], [-0.080, 0.070], [-0.095, 0], [-0.080, -0.070], [0, -0.115]]); a += platte(P[::-1], 0.010, 0.003 if fein else 0, 'metall', MESSING, 0.95, unten=False).t(0, 0.305, Z + 0.011); a += raute_(0.040, 0.056, 0.30, 0.008, GO2).t(0, 0.300, Z + 0.019) if not q3 else M(); a += stein_(0.026, 0.037, 0.013, 'aqua').t(0, 0.300, Z + 0.020); a += bolzen([((x, y, Z + 0.021), (0, 0, 1)) for x, y in ((-0.070, 0.358), (0.070, 0.358), (-0.070, 0.250), (0.070, 0.250))], 0.0075, GO2)
    if S.art in ('voll', 'pc'):   # Schmuck: gekreuzte Hacken, Messingleisten, Bodenbalken, Kristalle an zwei Ecken, Hängelampe-Raute an den Seiten
        for s in (-1, 1): a += (kreuzhacken(0.062, 0.010, GO2) + ring_(0.0080, 0.0030, 0, (13, 9, 7), (6, 4, 4), 'metall', GO).r(90, 0, 0).t(0, -0.004, 0.012)).t(s * 0.170, 0.188, Z + 0.0115); a += raute_(0.058, 0.080, 0.24, 0.009, MESSING).r(0, 90 * s, 0).t(s * 0.4465, 0.115, 0) + stein_(0.022, 0.032, 0.013, 'lila', LI2).r(0, 90 * s, 0).t(s * 0.4465, 0.115, 0)
        for y in (0.036, 0.388): a += ro([(-0.374, y, Z + 0.0160), (0.374, y, Z + 0.0160)], 0.0068, (9, 6), 'metall', MESSING, 0.95)
        a += sum((quader(0.070, 0.030, 0.007, 'metall', 0.002 if fein else 0, 0, MESSING, g=0.95).t(x, y, Z + 0.0265) for x in (-0.268, 0.268) for y in (0.036, 0.375)), M())
        for sx in (-1, 1): a += sum((ro([(sx * 0.4155 + d - 0.0425, 0.050 + 0.0, Z + 0.0235), (sx * 0.4155 + d - 0.0425, 0.372, Z + 0.0235)], 0.0042, (7, 5), 'metall', MESSING, 0.95) for d in (0.004, 0.081)), M()); a += bolzen([((sx * 0.4155, y, Z + 0.0225), (0, 0, 1)) for y in (0.130, 0.210, 0.290)], 0.0095, MESSING)
        a += druse([(-0.392, 0.030, Z + 0.020, 0.024, 0.115, 26, 155), (-0.352, 0.018, Z + 0.024, 0.017, 0.078, 40, 120), (-0.424, 0.018, Z + 0.016, 0.017, 0.085, 36, 205), (-0.450, 0.018, Z - 0.030, 0.015, 0.070, 48, 240)], 107); a += druse([(0.446, 0.020, -0.190, 0.020, 0.100, 34, 20), (0.440, 0.014, -0.150, 0.014, 0.065, 48, 60), (0.440, 0.014, -0.235, 0.014, 0.070, 40, 340)], 108, 'lila', (LIT, LI, LI2))
    # Inhalt: Golderz, Münzen, Kristalle
    a += quader(2 * X - 0.05, 0.02, 2 * Z - 0.05, 'eiche', 0, 0, DUNKEL).t(0, 0.05, 0) if fein else M(); hy = lambda x, z: 0.200 + 0.120 * (1 - np.clip((x / 0.44) ** 2 + (z / 0.27) ** 2, 0, 1) ** 0.8)
    m = flaeche(lambda u, v: np.stack([(u - 0.5) * 0.83, hy((u - 0.5) * 0.83, (v - 0.5) * 0.505) + 0.006 * np.sin(u * 40) * np.cos(v * 27), (v - 0.5) * 0.505], -1), voll_(je(voll=30, pc=8, q=5)), voll_(je(voll=20, pc=5, q=3)), 'metall', '#f0b838', 1.0, beid=False, minu=2, minv=2); a += m if m.N[:, 1].sum() > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1])
    mz = lambda c: dr([(0, 0.0045), (0.019, 0.0045), (0.022, 0.0068), (0.026, 0.0058), (0.027, 0.0), (0.025, -0.004)] if fein else [(0, 0.005), (0.024, 0.005), (0.027, -0.004)], (18, 7, 6), 'metall', c, 1.0, 30)
    for i in range(je(voll=120, pc=26, q=9)): x, z = g.uniform(-0.38, 0.38), g.uniform(-0.225, 0.225); a += mz((GO, GO2, '#f0b030')[i % 3]).r(g.uniform(-34, 34), 0, g.uniform(-34, 34)).t(x, hy(x, z) + 0.004, z)
    for i in range(je(voll=16, pc=6, q=2)): x, z = g.uniform(-0.34, 0.34), g.uniform(-0.19, 0.19); s = g.uniform(0.020, 0.038); a += brocken_((s, s * 0.8, s * 0.9), 1040 + i, 7, '#ffe0a0', stoff='erz', glanz_=0.6).t(x, hy(x, z) + s * 0.4, z)
    if fein: a += sum((kugel(0.0085, 10, 'papier', '#fff4ec', 0.3).t(-0.16 + 0.052 * np.cos(w) * 1.6, hy(-0.16 + 0.083 * np.cos(w), 0.09 + 0.05 * np.sin(w)) + 0.012, 0.09 + 0.05 * np.sin(w)) for w in np.linspace(0, 5.6, 26)), M())
    with grob(q='pcf'): a += druse([(0.18, 0.27, 0.06, 0.022, 0.100, 34, 60), (0.215, 0.28, 0.02, 0.016, 0.075, 48, 100), (0.16, 0.28, 0.02, 0.014, 0.070, 20, 200)][:je(voll=3, pc=3, q=2)], 105); a += druse([(-0.20, 0.27, -0.05, 0.020, 0.095, 30, 250), (-0.17, 0.28, -0.08, 0.014, 0.070, 38, 190)][:je(voll=2, pc=2, q=1)], 106, 'lila', (LIT, LI, LI2))


def truhe_oben(a):
    """Gewölbter Deckel, Scharnierachse im Ursprung, reicht nach +z."""
    fein = S.art == 'voll'; q3 = S.art == 'q'; n = je(voll=7, pc=6, q=5); w = np.linspace(0, np.pi, n + 1); R = [(0.287 - 0.287 * np.cos(t), 0.196 * np.sin(t) ** 0.8) for t in w]
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(R[:-1], R[1:])):
        l = np.hypot(z1 - z0, y1 - y0); no = norm(A(0, z1 - z0, -(y1 - y0))); wi = np.degrees(np.arctan2(-(y1 - y0), z1 - z0)); a += brett(0.875, 0.026, l - (0.003 if fein else 0), (HOLZ, HOLZ2, '#d6b69c')[i % 3], ax=0, seed=1101 + i).r(wi, 0, 0).t(*(A(0, (y0 + y1) / 2, (z0 + z1) / 2) - no * 0.014))
    for s in (-1, 1): q = np.array([(z, max(y - 0.014, 0)) for z, y in R]); a += platte(q, 0.022, 0.003 if fein else 0, 'eiche', '#cfae94').r(0, -90, 0).t(s * 0.425 + 0.011, 0, 0)
    for x, b in ((-0.268, 0.066), (0.268, 0.066), (-0.428, 0.052), (0.428, 0.052)):
        for (z0, y0), (z1, y1) in zip(R[:-1], R[1:]): l = np.hypot(z1 - z0, y1 - y0); no = norm(A(0, z1 - z0, -(y1 - y0))); wi = np.degrees(np.arctan2(-(y1 - y0), z1 - z0)); a += quader(b, 0.010, l + 0.004, 'eisen', 0.003 if fein else 0, 2, EIS if abs(x) < 0.3 else EIS2, g=0.45).r(wi, 0, 0).t(*(A(x, (y0 + y1) / 2, (z0 + z1) / 2) + no * 0.004))
        a += bolzen([((x, y + 0.012 * y / 0.2, z + 0.010 * (z - 0.287) / 0.287), (0, y / 0.2 + 0.1, (z - 0.287) / 0.287)) for z, y in R[1:-1]], 0.0125, MESSING if abs(x) < 0.3 else EIS3)
        if abs(x) < 0.3: a += dr([(0, -0.036), (0.013, -0.036), (0.013, 0.036), (0, 0.036)], (14, 6, 5), 'eisen', EIS3, 0.6, 30).r(0, 0, 90).t(x, 0.0, -0.004 + 0.004) if not q3 else M()
    for y, z in ((0.014, 0.572),): a += quader(0.875, 0.036, 0.012, 'eisen', 0.003 if fein else 0, 0, EIS2, g=0.4).t(0, y + 0.002, z + 0.004)
    a += platte(np.array([[-0.042, 0.055], [-0.046, -0.030], [0, -0.070], [0.046, -0.030], [0.042, 0.055]]), 0.010, 0.003 if fein else 0, 'metall', MESSING, 0.95).t(0, 0.000, 0.579); a += dr([(0, 0.006), (0.0085, 0.006), (0.0105, 0.0)], (14, 7, 5), 'metall', '#2a2430', 0.4).r(90, 0, 0).t(0, -0.018, 0.588) if not q3 else M(); a += raute_(0.018, 0.026, 0.34, 0.003, GO2).t(0, 0.022, 0.588) if fein else M()
    if S.art in ('voll', 'pc'):   # Deckelschmuck: Hackenwappen im Messingring auf der Schräge, Messingkanten, Nieten und Rauten auf den Bändern
        def auf(m, x, u, h): z, y = 0.287 - 0.287 * np.cos(u), 0.196 * np.sin(u) ** 0.8; no = norm(A(0, np.sin(u) * 1.15, -np.cos(u))); e = A(1, 0, 0); return m.mat(np.stack([e, np.cross(no, e), no], 1)).t(x, y + no[1] * h, z + no[2] * h)
        a += auf(kreuzhacken(0.062, 0.010, GO2).t(0, -0.006, 0.003) + ring_(0.074, 0.0062, 0, (41, 22), (8, 5), 'metall', MESSING).r(90, 0, 0).t(0, 0, 0.004) + dr([(0, 0.004), (0.070, 0.003), (0.074, 0.0)], (40, 22), 'eisen', EIS2, 0.5, 40).r(90, 0, 0), 0, np.radians(132), 0.003)
        for s in (-1, 1): a += auf(sum((bolzen([((x * s, 0, 0.0), (0, 0, 1))], 0.0095, MESSING) for x in (0.0, 0.055, 0.110)), M()), s * 0.105, np.radians(132), 0.002); a += ro([(s * 0.4545, y + 0.005 * (y > 0.01), z) for z, y in R], 0.0058, (8, 5), 'metall', MESSING, 0.95)
        a += ro([(-0.40, 0.036, 0.5815), (0.40, 0.036, 0.5815)], 0.0052, (8, 5), 'metall', MESSING, 0.95); a += bolzen([((x, 0.014, 0.5820), (0, 0, 1)) for x in np.linspace(-0.405, 0.405, 15) if abs(x) > 0.06], 0.0072, EIS3)
    # Kristallknauf auf dem Scheitel
    a += dr([(0, 0.205), (0.030, 0.203), (0.034, 0.196), (0, 0.194)][::-1], (20, 8, 6), 'metall', MESSING, 0.95).t(0, 0.0, 0.287); a += stein_(0.030, 0.045, 0.012, 'aqua').r(-90, 0, 0).t(0, 0.200, 0.287)


def deckel_auf(q):
    p = next(t for t in q.teile if t.get('name') == 'EH_Truhe_Deckel'); t = np.array([0, 0.18, 0.30, 0.62, 0.95, 1.2, 1.5]); w = np.radians([0, 5, 1, -74, -113, -103, -108]); return [(p['_k'], 'rotation', t, [quat_axis(A(1, 0, 0), x) for x in w])]


@modell('Truhe', 'Grubentruhe', 'Beute', 'Truhe_Korpus', kit='einzeln', ao=0.3, note='Clip „Öffnen“: Deckel ruckt und springt auf; Golderz, Münzen, Kristalle')
def truhe(a): truhe_unten(a); b = Ding('d', '', ''); truhe_oben(b); a.teil(b.fest.t(0, 0.4, -0.28), (0, 0.4, -0.28), None, name='EH_Truhe_Deckel'); a.clips.append(('Oeffnen', deckel_auf))


from ding import Ding
modell('Truhe_Korpus', 'Grubentruhe, Korpus', 'Beute', 'Truhe_Korpus', kit='kit', ao=0.3)(truhe_unten)
modell('Truhe_Deckel', 'Grubentruhe, Deckel', 'Beute', 'Truhe_Deckel', kit='kit', boden=False, ao=0.12)(truhe_oben)


# ---------------------------------------------------------------- Beute
@modell('KeyGold', 'Grubenschlüssel', 'Beute', 'KeyGold', boden=False, ao=0.02, note='Rautenreide mit Leuchtkristall, Bart als Hackenkopf')
def schluessel(a):
    n = (14, 7, 5); R = [(0, -0.0485), (0.0195, -0.0325), (0, -0.0145), (-0.0195, -0.0325), (0, -0.0485)]; a += sum((ro([(R[k][0] + (R[k + 1][0] - R[k][0]) * q, 0, R[k][1] + (R[k + 1][1] - R[k][1]) * q) for q in je(voll=(0, 0.24, 0.32, 0.5, 0.68, 0.76, 1), pc=(0, 0.28, 0.72, 1), q=(0, 0.3, 0.7, 1))], 0.0033, n, 'metall', GO, 1.0) for k in range(4)), M())
    a += sum((kugel(0.0044, voll_(je(voll=16, pc=7, q=5)), 'metall', GO2, 1.0).t(x, 0, z) for x, z in R[:4]), M()); a += sum((ring_(0.0050, 0.0016, 0, (21, 9, 7), (8, 4, 4), 'metall', GO, 1.0).t(s * 0.0232, 0, -0.0325) for s in (-1, 1)), M())
    a.teil((stein_(0.0088, 0.0118, 0.0045, 'aqua') + stein_(0.0088, 0.0118, 0.0045, 'aqua').r(0, 180, 0)).r(-90, 0, 0).t(0, 0, -0.0335), (0, 0, -0.0335), pulst(0.10, 6)); a += sum((ro([(np.cos(q) * 0.0085, 0, -0.0335 + np.sin(q) * 0.0110), (np.cos(q) * 0.0185, 0, -0.0335 + np.sin(q) * 0.0145)], 0.0011, (6, 4), 'metall', GO, 1.0) for q in (0, np.pi)), M()) if S.art != 'q' else M()
    a += dr([(0.0030, -0.0150), (0.0066, -0.0120), (0.0040, -0.0085), (0.0072, -0.0050), (0.0040, -0.0010), (0.0032, 0.004), (0.0031, 0.030), (0.0052, 0.0325), (0.0052, 0.0360), (0.0032, 0.0385), (0.0032, 0.0640), (0.0044, 0.0660), (0.0028, 0.0700), (0, 0.0712)], (24, 9, 6), 'metall', GO, 1.0, sp=3).r(90, 0, 0)
    B = np.array([[0.002, 0.0420], [0.0215, 0.0395], [0.0225, 0.0445], [0.0135, 0.0475], [0.0135, 0.0520], [0.0235, 0.0525], [0.0235, 0.0570], [0.0135, 0.0585], [0.0100, 0.0640], [0.0020, 0.0640]]); a += platte(B, 0.0046, 0.0009 if S.art == 'voll' else 0, 'metall', GO, 1.0).t(0, 0, -0.0023).r(90, 0, 0); a += platte((np.array([[0.002, 0.050], [0.0125, 0.0495], [0.0125, 0.0565], [0.002, 0.057]]) * [-1, 1]), 0.0040, 0.0008 if S.art == 'voll' else 0, 'metall', GO, 1.0).t(0, 0, -0.0020).r(90, 0, 0)
    if S.art == 'voll': t = np.linspace(0, 1, 90); a += ro(np.stack([np.cos(t * TAU * 6) * 0.0033, np.sin(t * TAU * 6) * 0.0033, 0.006 + t * 0.022], 1), 0.0006, (5,), 'metall', GO2, 1.0)


@modell('Muenze', 'Grubentaler', 'Beute', 'Muenze', boden=False, ao=0.05, note='Gekreuzte Hacken in der Raute, Perlrand, Rändelung; dreht sich')
def muenze(a):
    m = M(); k = dr([(0, 0.046), (0.262, 0.046), (0.272, 0.060), (0.290, 0.084), (0.330, 0.089), (0.356, 0.076), (0.366, 0.050), (0.366, -0.050)], (120, 30, 14), 'metall', '#ffc840', 1.0, 40, 2 if S.art == 'voll' else 0, mod=(lambda t, y: 1 + 0.010 * np.sign(np.sin(60 * t)) * (np.abs(y) < 0.055)) if S.art == 'voll' else None)
    for s in (0, 180):
        q = k.r(90, 0, 0) + kreuzhacken(0.128, 0.024, GO2).t(0, -0.012, 0.045)
        if S.art != 'q': q = q + raute_(0.222, 0.246, 0.16, 0.022, '#ffe48c').t(0, 0, 0.045); z = je(voll=32, pc=12); q = q + sum((kugel(0.0125, voll_(je(voll=10, pc=4)), 'metall', GO2, 1.0).t(np.cos(w) * 0.250, np.sin(w) * 0.250, 0.049) for w in np.arange(z) * TAU / z + 0.1), M())
        q = q + stein_(0.022, 0.030, 0.014, 'aqua').t(0, 0.185, 0.050); m = m + q.r(0, s, 0)
    a.teil(m, (0, 0, 0), dreht(3))


def flakon(a, c='#ff3048'):
    """Kantig geschliffene Phiole in Kupferfassung; Füllung im Stoff inhalt (das Spiel färbt sie um)."""
    fein = S.art == 'voll'; n8 = voll_(8); f = dreh([(0, 0.006), (0.030, 0.006), (0.0425, 0.018), (0.0450, 0.036), (0.0400, 0.058), (0.0290, 0.071), (0, 0.071)], n8, 'kristall', c, 0.0, hart=5, laengs=False).stoff('inhalt'); f.C = np.clip(lin(c) * (0.52 + 0.62 * np.clip(f.P[:, 1:2] / 0.07, 0, 1) + 0.16 * np.clip(f.N @ A(0.5, 0.6, 0.6), -1, 1)[:, None]), 0, 1); a += f
    if fein: a += sum((ro([(np.cos(w) * r, y, np.sin(w) * r) for r, y in ((0.0305, 0.0062), (0.0430, 0.018), (0.0455, 0.036), (0.0405, 0.058), (0.0295, 0.0715))], 0.0008, (5, 4), 'weiss', '#ff6a5c', 0) for w in np.arange(8) * TAU / 8), M()).stoff('gluehen')   # leuchtende Schliffkanten (werfen keinen Schatten auf die Füllung)
    a += dr([(0, 0), (0.0310, 0), (0.0350, 0.004), (0.0330, 0.010), (0.0290, 0.0125)], (40, 12, 8), 'metall', KUP, 0.95, 38, 2 if fein else 0) + dr([(0.0275, 0.0690), (0.0325, 0.0715), (0.0310, 0.0760), (0.0240, 0.0800)], (40, 12, 8), 'metall', KUP, 0.95, 38, 2 if fein else 0)
    a += dr([(0.0250, 0.0780), (0.0190, 0.0880), (0.0175, 0.1050), (0.0185, 0.1180), (0.0225, 0.1250), (0.0215, 0.1300), (0.0160, 0.1300), (0.0150, 0.1200)], (36, 11, 7), 'weiss', '#c8ecec', 0.6, 60, 3 if fein else 0); a += dr([(0.0178, 0.0940), (0.0215, 0.0950), (0.0225, 0.0980), (0.0215, 0.1010), (0.0178, 0.1020)], (36, 11, 7), 'metall', KUP, 0.95, 40)
    for k in range(4 if S.art != 'q' else 2): w = k * TAU / (4 if S.art != 'q' else 2) + TAU / 16; a += ro([(np.cos(w) * r, y, np.sin(w) * r) for r, y in ((0.0340, 0.0060), (0.0430, 0.0200), (0.0455, 0.0370), (0.0410, 0.0570), (0.0310, 0.0725))], 0.0017, (6, 4, 4), 'metall', KUP, 0.95)
    a += platte(raute2d(0.0145, 0.0200) if S.art == 'q' else np.array([[np.cos(t) * 0.0135, np.sin(t) * 0.0175] for t in np.linspace(0, TAU, je(voll=29, pc=9))[:-1]]), 0.0022, 0.0007 if fein else 0, 'papier', PAP, unten=False).r(-4, 0, 0).t(0, 0.0390, 0.0418); H = np.array([[np.sin(t) ** 3, (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16] for t in np.linspace(0, TAU, je(voll=33, pc=13, q=9))[:-1]]) * 0.0082; a += platte(H[::-1], 0.0016, 0, 'weiss', '#e0405a', unten=False).r(-4, 0, 0).t(0, 0.0395, 0.0440)
    if fein:   # Blasen in der Phiole und Anhänger
        a += (quader(0.013, 0.018, 0.0014, 'metall', 0.0004, 1, MESSING, g=0.95).t(0, -0.012, 0) + ro([(0, -0.003, 0), (0, 0.004, 0.002)], 0.0008, (5,), 'seil', '#e8d0a0', 0)).r(0, 40, 0).t(0.0165, 0.0925, 0.0165)


def korken(a):
    a += dr([(0, 0.1120), (0.0140, 0.1120), (0.0152, 0.1290), (0.0195, 0.1320), (0.0200, 0.1430), (0.0170, 0.1490), (0, 0.1500)], (28, 10, 7), 'leder', '#d8985c', 0, 50, 2 if S.art == 'voll' else 0); a += dr([(0.0195, 0.1340), (0.0218, 0.1370), (0.0195, 0.1400)], (28, 10, 7), 'seil', '#ffe8b0', 0); a += stein_(0.0085, 0.0110, 0.0055, 'aqua').r(-90, 0, 0).t(0, 0.1492, 0) if S.art != 'q' else M()


@modell('Trank_Ganz', 'Heiltrank', 'Beute', 'Trank', kit='einzeln', ao=0.02, note='Phiole in Kupferfassung mit Herzetikett; Korken ruckelt, Glitzer kreist')
def trank(a):
    flakon(a); b = Ding('k', '', ''); korken(b); a.teil(b.fest, (0, 0.112, 0), Motion('starr', bob=0.0009, bob_c=6))
    a.teil(sum((bau.kristall(0.0016, 0.0050, 4, 'aqua', AQ2, 0.4).t(np.cos(w) * 0.054, 0.030 + 0.045 * ((k * 0.38) % 1), np.sin(w) * 0.054) for k, w in enumerate(np.arange(7) * TAU / 7)), M()), (0, 0.05, 0), Motion('starr', spin=2, bob=0.004, bob_c=3))


modell('Trank', 'Trank, Phiole', 'Beute', 'Trank', kit='kit', ao=0.02)(flakon)
modell('Trank_Korken', 'Trank, Korken', 'Beute', 'Trank_Korken', kit='kit', boden=False, ao=0.02)(korken)


@modell('Zauberrolle', 'Zauberrolle', 'Beute', 'Zauberrolle', boden=False, ao=0.03, note='Pergament mit Goldrand auf geschmiedeten Stäben, Kristallsiegel pulsiert')
def zauberrolle(a):
    fein = S.art == 'voll'; t = np.linspace(0, 1, je(voll=100, pc=26, q=11)); w = t * 2.6 * TAU; r = 0.0125 + 0.0120 * t; L = 0.108; Q = np.c_[np.cos(w) * r, np.sin(w) * r]
    m = flaeche(lambda u, v: np.stack([(v - 0.5) * 2 * L * (1 + 0.010 * np.sin(u * 37)), np.interp(u, t, Q[:, 0]), np.interp(u, t, Q[:, 1])], -1), voll_(len(t) - 1), voll_(je(voll=24, pc=8, q=4)), 'papier', PAP, beid=False, minu=9, minv=2); x = np.abs(m.P[:, 0]); m.C = np.where(((x > L * 0.72) & (x < L * 0.90))[:, None], lin('#d88c28') * 1.15, m.C); b = m.kopie(); b.F = b.F[:, ::-1]; b.N = -b.N; a += m + b
    a += ro([(-0.128, 0, 0), (0.128, 0, 0)], 0.0080, (14, 7, 5), 'eiche', LED, 0)
    for s in (-1, 1): a += dr([(0.0080, 0.1090), (0.0170, 0.1110), (0.0190, 0.1160), (0.0130, 0.1200), (0.0100, 0.1240), (0.0135, 0.1290), (0.0100, 0.1330), (0, 0.1340)], (24, 9, 6), 'metall', MESSING, 0.95, sp=2 if fein else 0).r(0, 0, -90 * s); a += kristall(0.0085, 0.022, 6, 'aqua', AQ2, 0.5).r(0, 0, 90).t(s * 0.1350, 0, 0) if S.art != 'q' else M()
    a += dr([(0.0250, -0.0100), (0.0278, -0.0100), (0.0278, 0.0100), (0.0250, 0.0100)], (36, 14, 8), 'leder', '#a83a3a', 0.05, 30).r(0, 0, 90); a += platte(raute2d(0.0150, 0.0190), 0.0030, 0.0008 if fein else 0, 'metall', MESSING, 0.95, unten=False).t(0, 0, 0.0262); a.teil(stein_(0.0100, 0.0130, 0.0040, 'aqua').t(0, 0, 0.0290), (0, 0, 0.0290), pulst(0.12, 5))
    for s in (-1, 1): a += platte(np.array([[-0.0055, 0], [-0.0068, -0.0270], [0, -0.0215], [0.0068, -0.0270], [0.0055, 0]]), 0.0013, 0, 'leder', '#a83a3a').r(8, 0, s * 15).t(s * 0.003, -0.0150, 0.0225)
    if fein: a += sum((platte(np.array([[0.0045, 0], [0, 0.0062], [-0.0045, 0], [0, -0.0062]]), 0.0008, 0, 'metall', MESSING, 0.9).r(0, 0, 90).t(x, 0, 0.0246) for x in (-0.062, -0.040, 0.040, 0.062)), M())


# ---------------------------------------------------------------- Spinnweben (Wand z = 0, Ecke oben im Ursprung, Raum nach +x, −y, −z)
def faden(P, b=0.0042, c='#e6ecf2', durch=0.0, n=None):
    """Spinnfaden: in der Einzeldatei runder Strang, im Spiel schmales Band zur Raumseite."""
    P = np.asarray(P, float)
    if len(P) == 2: k = n or je(voll=9, pc=3, q=2, pcf=1, qf=1); t = np.linspace(0, 1, k + 1); P = P[0] + (P[1] - P[0]) * t[:, None]; P[:, 1] -= durch * 4 * t * (1 - t)
    if S.art == 'voll': return rohr(P, b * 0.34, voll_(5), 'weiss', c, zu=False).stoff('gras')
    t = norm(np.gradient(P, axis=0)); n_ = norm(A(0.25, 0.1, -1.0)); q = norm(np.cross(t, n_)) * b * je(pc=0.62, q=0.95, pcf=1.6, qf=2.0); V = np.concatenate([P - q, P + q]); k = len(P); i = np.arange(k - 1); F = np.concatenate([np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)]); fn = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); F = F if fn @ n_ > 0 else F[:, ::-1]
    return M(V, np.tile(n_, (len(V), 1)), uv('weiss', V[:, 0], 0 * V[:, 0] + 0.002), None, None, F).f(c).stoff('gras')


def netz(nabe, enden, ringe, durch=0.06, seed=1, luecke=0.0, r0=0.14):
    """Radnetz: Speichen von der Nabe zu den Enden, dazwischen durchhängende Fangfäden; luecke = Anteil gerissener Fäden."""
    g = np.random.default_rng(seed); nabe = A(*nabe); E_ = np.array(enden, float); m = M(); tr = []
    for e in E_: m = m + faden([e, nabe + (e - nabe) * 0.02], 0.0046, '#f2f6fa', 0.010)
    ringe = je(voll=ringe, pc=int(ringe * 0.72), q=max(3, int(ringe * 0.45)), pcf=2, qf=2)
    for k in range(ringe):
        f = r0 + (0.93 - r0) * (k / max(ringe - 1, 1)) ** 0.92
        for i in range(len(E_) - 1):
            if g.uniform() < luecke * (0.4 + f): continue
            p, q = (nabe + (E_[j] - nabe) * f * g.uniform(0.985, 1.015) for j in (i, i + 1)); s = je(voll=7, pc=2, q=2, pcf=1, qf=1); t = np.linspace(0, 1, s + 1); P = p + (q - p) * t[:, None]; P = P + (nabe - (p + q) / 2) * (durch * 2.6 * 4 * t * (1 - t) * (0.55 + f))[:, None]; P[:, 1] -= 0.012 * f * 4 * t * (1 - t); m = m + faden(P, 0.0034, '#d8e2ec')
            if S.art == 'voll' and g.uniform() < 0.34: u = int(g.integers(1, len(P) - 1)); tr.append(kugel(g.uniform(0.0030, 0.0052), 7, 'weiss', '#dff6ff', 0.8, sy=1.15).stoff('glanz').t(*(P[u] - [0, 0.003, 0])))
    return m + sum(tr, M())


def spinne(r=0.022, c='#2c2430'):
    """Kleine Grubenspinne, Fadenansatz im Ursprung, hängt kopfüber."""
    m = kugel(r, voll_(je(voll=20, pc=8, q=6)), 'chitin', c, 0.3, sy=1.25).t(0, -r * 1.3, 0) + kugel(r * 0.62, voll_(je(voll=16, pc=7, q=5)), 'chitin', '#43364a', 0.3).t(0, -r * 2.9, 0); m = m + stein_(r * 0.42, r * 0.62, r * 0.20, 'lila', LI).r(0, 180, 0).t(0, -r * 1.35, -r * 0.92) if S.art != 'q' else m
    for s in (-1, 1):
        for k in range(4): w = 0.9 - k * 0.62; m = m + ro([(s * r * 0.4, -r * 2.7, 0), (s * r * 1.9, -r * (2.7 - 1.5 * np.sin(w)) + r * 0.5, -r * 0.5), (s * r * 2.5, -r * (2.9 - 2.9 * np.sin(w)), -r * 0.2), (s * r * 2.2, -r * (3.0 - 4.1 * np.sin(w)), r * 0.1)], r * 0.12, (6, 4, 4), 'chitin', c, 0.2)
    return m


@modell('Spinnweben_1', 'Spinnwebe in der Ecke', 'Ausstattung', None, boden=False, wand=True, stufen=2, ao=0.0, schatten=False, note='Radnetz flach vor der Wand (z = 0), Ecke oben im Ursprung, 1 × 1 m nach +X und −Y; schwingt im Luftzug, Tautropfen')
def web1(a):
    E_ = [(1.0, 0, -0.02), (0.74, -0.005, -0.01), (0.46, 0, -0.01), (0.19, -0.004, -0.008), (0.004, -0.17, -0.008), (0, -0.44, -0.01), (0.005, -0.70, -0.01), (0, -1.0, -0.02), (0.22, -0.735, -0.05), (0.46, -0.50, -0.065), (0.72, -0.24, -0.05), (1.0, 0, -0.02)]
    m = netz((0.33, -0.335, -0.075), E_, 13, 0.055, 1301, 0.10); m = m + faden([(1.0, 0, -0.02), (0.72, -0.24, -0.05), (0.46, -0.50, -0.065), (0.22, -0.735, -0.05), (0, -1.0, -0.02)], 0.0052, '#f2f6fa'); a.teil(m, (0, 0, 0), pendelt(1.0, 3, (1, 0, 0)))
    if nah(): a.teil(faden([(0.46, -0.50, -0.065), (0.462, -0.62, -0.068), (0.455, -0.74, -0.066), (0.47, -0.83, -0.066)], 0.0040), (0.46, -0.50, -0.065), pendelt(6, 4, (0, 0, 1), ph=0.4))


@modell('Spinnweben_2', 'Trichternetz im Raumeck', 'Ausstattung', None, boden=False, wand=True, stufen=2, ao=0.0, schatten=False, note='Spannt zwischen Rückwand (z = 0), Seitenwand (x = 0) und Firste (y = 0); mehrere Lagen')
def web2(a):
    m = netz((0.21, -0.23, -0.21), [(0.98, 0, 0), (0.80, 0, -0.30), (0.52, 0, -0.58), (0.26, 0, -0.82), (0, 0, -0.98), (0, -0.28, -0.80), (0, -0.56, -0.54), (0, -0.82, -0.26), (0, -1.0, 0), (0.28, -0.80, 0), (0.58, -0.54, 0), (0.80, -0.28, 0), (0.98, 0, 0)], 11, 0.075, 1311, 0.08); a.teil(m, (0, 0, 0), pendelt(0.8, 2, (1, 0, 1)))
    if nah():
        a.teil(netz((0.12, -0.13, -0.12), [(0.50, 0, 0), (0.28, 0, -0.26), (0, 0, -0.50), (0, -0.28, -0.26), (0, -0.52, 0), (0.28, -0.27, 0), (0.50, 0, 0)], 6, 0.09, 1312, 0.12), (0, 0, 0), pendelt(1.6, 4, (1, 0, 1), ph=0.35))
        k = dr([(0, -0.045), (0.016, -0.030), (0.021, 0.0), (0.014, 0.032), (0, 0.045)], (16, 6, 5), 'papier', '#f4efe2', 0, 180, 3, laengs=True); a.teil(sum((k.r(0, 0, w).t(*p) for w, p in ((24, (0.20, -0.20, -0.17)), (-38, (0.13, -0.26, -0.20)), (70, (0.27, -0.14, -0.15)))), M()), (0.21, -0.1, -0.2), pendelt(2, 5, (0, 0, 1)))


@modell('Spinnweben_3', 'Zerrissene Spinnwebe', 'Ausstattung', None, boden=False, wand=True, stufen=2, ao=0.0, schatten=False, note='Fetzen und lose Fäden wehen, eine kleine Spinne seilt sich ab')
def web3(a):
    m = netz((0.30, -0.24, -0.10), [(1.0, 0, -0.02), (0.70, 0, -0.01), (0.40, 0, -0.01), (0.12, 0, -0.01), (0, -0.20, -0.01), (0, -0.50, -0.01), (0, -0.92, -0.02), (0.17, -0.60, -0.06)], 10, 0.075, 1321, 0.42); a.teil(m, (0, 0, 0), pendelt(1.4, 3, (1, 0, 0))); g = np.random.default_rng(1322)
    if not nah(): return
    for i, (x, y, l) in enumerate(((0.72, -0.01, 0.62), (0.52, -0.01, 0.38), (0.30, -0.24, 0.55), (0.08, -0.40, 0.42), (0.86, 0.0, 0.30))[:je(voll=5, pc=4, q=2)]):
        t = np.linspace(0, 1, je(voll=14, pc=5, q=3)); P = np.stack([x + 0.03 * np.sin(t * 5 + i) * t, y - l * t, -0.05 - 0.03 * np.cos(t * 4 + i) * t], 1); f = faden(P, 0.0044); f = f + sum((faden([P[int(k * (len(P) - 1))], P[int(k * (len(P) - 1))] + A(g.uniform(-0.07, 0.07), -g.uniform(0.04, 0.10), 0)], 0.0034) for k in (0.4, 0.7)), M()) if S.art != 'q' else f; a.teil(f, (x, y, -0.05), pendelt(5 + i, 2 + i % 3, (0.4, 0, 1), ph=i * 0.23))
    x, y, z = 0.44, -0.30, -0.12; a.teil(faden([(x, 0.0, z), (x, y - 0.02, z)], 0.0030) + spinne().t(x, y, z), (x, 0.0, z), Motion('starr', osc=2.5, osc_c=3, axis=(0, 0, 1), bob=0.055, bob_c=2))


# ---------------------------------------------------------------- Möbel und Geräte für Kammern
def wandteil(a, fn, *args):
    """Mit der Schauseite nach +z gebautes Wandstück nach −Z drehen, samt bewegten Teilen und Lichtpunkten."""
    b = Ding('w', '', ''); fn(b, *args); R = np.diag([-1.0, 1, -1]); a += b.fest.r(0, 180, 0)
    for p in b.teile: mo = p['mo']; mo.axis = R @ mo.axis; a.teile.append({**p, 'm': p['m'].r(0, 180, 0), 'pivot': R @ p['pivot']})
    for w in b.tuecher: a.tuecher.append({**w, 'm': w['m'].r(0, 180, 0), 'axis': R @ w['axis']})
    a.licht += [tuple(R @ np.array(l)) for l in b.licht]


def raster(n, knoten):
    """Verteilt die n Felder so, dass Farbkanten auf Gitterlinien fallen: knoten = Werte, die je eine Linie bekommen; Rest gleichmäßig."""
    k = sorted(set([0.0, 1.0] + list(knoten)))
    while len(k) - 1 < n: i = int(np.argmax(np.diff(k))); k.insert(i + 1, (k[i] + k[i + 1]) / 2)
    k = np.array(k); return lambda u: np.interp(u, np.linspace(0, 1, len(k)), k)


def stoffbahn(fn, nu, nv, c, stoff='samt', col=None, dick=0.006):
    m = flaeche(fn, voll_(nu), voll_(nv), stoff, c, dick=dick if S.art == 'voll' else 0, beid=True, minu=2, minv=1, col=col); return m


@modell('Feldbett', 'Feldbett des Steigers', 'Ausstattung', None, stufen=2, ao=0.25, note='Leinwand auf Scherenbeinen, Wolldecke mit Falten, der Zipfel weht; Stiefel darunter')
def feldbett(a):
    X, Z, H = 0.95, 0.345, 0.430; z_ = lambda u: np.sin(np.pi * u)
    for s in (-1, 1): a += stempel((-X - 0.03, H, s * Z), (X + 0.03, H, s * Z), 0.024, 0.023, HOLZ2, 1400 + s, 0.004, risse=1, n=je(voll=18, pc=7, q=5, pcf=4, qf=4), seg=je(voll=24, pc=2, q=1))
    for x in (-0.80, 0.0, 0.80)[:: 1 if nah() else 2]:
        for s in (-1, 1): a += kante((x + s * 0.017, 0.0, -s * 0.31), (x + s * 0.017, H - 0.01, s * 0.335), 0.042, 0.026, HOLZ if s > 0 else DUNKEL, n=(1, 0, 0), f=0.005)
        a += bolzen([((x + s * 0.031, H * 0.49, 0.013), (s, 0, 0)) for s in (-1, 1)], 0.014, MESSING); a += ro([(x, 0.10, -0.24), (x, 0.10, 0.24)], 0.010, (10, 5, 4), 'eiche', DUNKEL, 0) if S.art in ('voll', 'pc') else M()
    lw = stoffbahn(lambda u, v: np.stack([(u - 0.5) * 1.84, H + 0.026 - 0.070 * z_(v) * (1 - 0.35 * np.abs(np.sin((u * 2) * np.pi)) ** 0.0 * 0) + 0.006 * np.sin(u * 23) * z_(v), (v - 0.5) * 2 * (Z + 0.010)], -1), je(voll=40, pc=6, q=3, pcf=1, qf=1), je(voll=20, pc=5, q=3, pcf=2, qf=2), '#c8b890'); a += lw
    if S.art == 'voll': a += sum((quader(0.012, 0.004, 0.034, 'leder', 0.001, 2, LED2).t(x, H + 0.026, s * (Z - 0.012)) for x in np.arange(-0.86, 0.9, 0.115) for s in (-1, 1)), M())
    if nah():
        k = kissen(0.40, 0.50, 0.115, 'samt', '#e8dcc0', je(voll=30, pc=10, q=6), naht=None, seed=3) if S.art != 'q' else quader(0.38, 0.46, 0.09, 'samt', 0, 0, '#e8dcc0'); a += k.r(-90, 0, 0).r(0, 0, 4).t(-0.70, H + 0.030, 0.01)
    nu = je(voll=60, pc=16, q=9, pcf=2, qf=1); gu = raster(nu, (0.055, 0.060, 0.115, 0.120) + ((0.880, 0.885, 0.940, 0.945) if S.art in ('voll', 'pc') else ())) if nah() else (lambda u: u); sf = lambda u, v: np.where((((gu(u) > 0.0575) & (gu(u) < 0.1175)) | ((gu(u) > 0.8825) & (gu(u) < 0.9425) & (S.art in ('voll', 'pc'))))[..., None] & nah(), lin('#f0cc78')[None, None], lin(PETROL)[None, None])
    def decke(u, v): x = -0.40 + 1.28 * u; w = (v - 0.30) / 0.70; z = -0.33 + 0.72 * np.clip(v / 0.70, 0, 1); ho = H + 0.050 - 0.058 * np.sin(np.pi * np.clip(v / 0.70, 0, 1)) + 0.016 * np.sin(u * 17 + 3 * v) * np.sin(v * 9 + u * 4) + 0.014 * np.sin(u * 7 - v * 5); return np.stack([x + 0.015 * np.sin(v * 6), ho, z], -1)
    a += stoffbahn(lambda u, v: decke(gu(u), v), nu, je(voll=30, pc=6, q=3, pcf=2, qf=1), None, col=sf, dick=0.012)
    def saum(u, v): x = -0.40 + 1.28 * u; return np.stack([x, H + 0.050 + 0.016 * np.sin(u * 17 + 3) * np.sin(9 + u * 4) + 0.014 * np.sin(u * 7 - 5) - 0.245 * v * (1 + 0.10 * np.sin(u * 5)), 0.392 + 0.030 * np.sin(v * np.pi * 0.5) + 0.018 * np.sin(u * 26) * v], -1)
    b = stoffbahn(lambda u, v: saum(gu(u), v), nu, je(voll=14, pc=3, q=1, pcf=1, qf=1), None, col=sf, dick=0.010); a.tuch(b, 0.020, 3, (0, 0, 1)) if nah() else a.__iadd__(b)
    if S.art in ('voll', 'pc'):   # Grubenstiefel
        for s in (-1, 1):
            st = dr([(0.050, 0.05), (0.054, 0.10), (0.050, 0.17), (0.058, 0.235), (0.060, 0.245), (0.052, 0.245), (0.046, 0.17)], (22, 8), 'leder', LED2, 0.1, 60, 2 if S.art == 'voll' else 0) + dr([(0, 0.0), (0.044, 0.0), (0.050, 0.012), (0.049, 0.045), (0.036, 0.075), (0, 0.084)], (22, 8), 'leder', LED2, 0.1, 60, 2 if S.art == 'voll' else 0).s_(1.0, 1, 2.15).t(0, 0.012, 0.055) + dr([(0, 0), (0.048, 0), (0.052, 0.012), (0, 0.014)], (22, 8), 'leder', '#2a1c18', 0).s_(1.02, 1, 2.15).t(0, 0, 0.055); a += st.r(0, 14 * s - 4, 0).t(0.52 + s * 0.075, 0, 0.30 + 0.02 * s)


@modell('Kohleofen', 'Kohleofen', 'Ausstattung', None, stufen=2, ao=0.25, note='Glut pulsiert hinter dem Rost, Funken, Kessel dampft und der Deckel klappert; Schauseite +Z, Rohr bis 2,2 m')
def ofen(a):
    fein = S.art == 'voll'; n = (56, 15, 10, 7, 6); E1, E2 = '#4c5468', '#363c50'
    a += dr([(0, 0.170), (0.215, 0.170), (0.245, 0.190), (0.245, 0.215), (0.205, 0.235), (0.235, 0.330), (0.258, 0.450), (0.250, 0.560), (0.205, 0.680), (0.190, 0.730), (0.215, 0.745), (0.262, 0.755), (0.262, 0.785), (0.250, 0.790), (0, 0.792)] if S.art != 'q' else [(0.205, 0.180), (0.245, 0.200), (0.205, 0.235), (0.258, 0.450), (0.250, 0.560), (0.190, 0.730), (0.262, 0.760), (0.262, 0.785), (0, 0.792)], n, 'eisen', E1, 0.45, 30, 2 if fein else 0)
    a += dr([(0.064, 0.790), (0.064, 1.20), (0.072, 1.205), (0.072, 1.235), (0.064, 1.24), (0.064, 1.72), (0.072, 1.725), (0.072, 1.755), (0.064, 1.76), (0.064, 2.20)] if S.art != 'q' else [(0.066, 0.79), (0.066, 2.20)], (26, 9, 7, 5, 4), 'eisen', E2, 0.4, 30).t(0, 0, -0.12)
    if not nah(): a += quader(0.20, 0.13, 0.03, 'gluehen' if False else 'eisen', 0, 0, '#ff8a30').stoff('gluehen').t(0, 0.45, 0.245); return
    a += dr([(0.064, 0.792), (0.098, 0.794), (0.092, 0.806), (0.066, 0.815)], (30, 10, 7), 'eisen', EIS, 0.5).t(0, 0, -0.12)
    for w in np.arange(4) * TAU / 4 + 0.785: a += rohr([(np.cos(w) * 0.185, 0.205, np.sin(w) * 0.185), (np.cos(w) * 0.245, 0.175, np.sin(w) * 0.245), (np.cos(w) * 0.255, 0.085, np.sin(w) * 0.255), (np.cos(w) * 0.235, 0.030, np.sin(w) * 0.235), (np.cos(w) * 0.265, 0.0, np.sin(w) * 0.265)][::2 if S.art == 'q' else 1], lambda t: 0.026 - 0.010 * t + 0.010 * (t > 0.9), voll_(je(voll=12, pc=5, q=3)), 'eisen', E2, 0.45)
    for y, r in ((0.238, 0.210), (0.690, 0.207))[:je(voll=2, pc=2, q=0)]: a += dr([(r, y - 0.008), (r + 0.012, y), (r, y + 0.008)], n, 'metall', MESSING, 0.9, 40)
    # Tür mit Rost
    t = M(); al = np.linspace(-0.44, 0.44, je(voll=13, pc=5, q=3)); zr = lambda x, y: np.sqrt(max(1e-6, float(np.interp(y, [0.33, 0.45, 0.56], [0.235, 0.258, 0.250])) ** 2 - x * x)); W, Y0, Y1 = 0.115, 0.345, 0.560
    a += quader(0.190, 0.165, 0.004, 'weiss', 0, 0, '#1a0e0c').t(0, 0.455, 0.2505)
    gl = flaeche(lambda u, v: np.stack([(u - 0.5) * 0.185, 0.375 + 0.155 * v, 0.2545 + 0 * u], -1), voll_(je(voll=16, pc=5, q=2)), voll_(je(voll=12, pc=4, q=2)), 'kohle', None, beid=False, minu=1, minv=1); gl = gl if gl.N[:, 2].sum() > 0 else M(gl.P, -gl.N, gl.U, gl.C, gl.G, gl.F[:, ::-1]); k = np.clip((0.53 - gl.P[:, 1]) / 0.155 + 0.28 * rauschen(gl.P * [1, 1, 0], 34, 5, 2), 0, 1); gl.C = rampe(['#7a1804', '#e8480c', '#ff9a28', '#ffe08c'], k); a.teil(gl.stoff('gluehen'), (0, 0.455, 0.2545), Motion('flackern', smin=0.985, smax=1.02, s_c=10, sy=1.0)); a.licht.append((0, 0.45, 0.34))
    for y, h in ((Y0, 0.030), (Y1, 0.030)): t = t + quader(2 * W + 0.03, h, 0.026, 'eisen', 0.005 if fein else 0, 0, E2, g=0.5).t(0, y, 0.262)
    for s in (-1, 1): t = t + quader(0.030, Y1 - Y0, 0.026, 'eisen', 0.005 if fein else 0, 1, E2, g=0.5).t(s * W, (Y0 + Y1) / 2, 0.262)
    for i in range(je(voll=6, pc=5, q=3)): z = je(voll=6, pc=5, q=3); t = t + quader(0.011, Y1 - Y0, 0.012, 'eisen', 0.002 if fein else 0, 1, EIS2, g=0.5).t(-0.085 + 0.17 * i / (z - 1), (Y0 + Y1) / 2, 0.264)
    t = t + quader(0.19, 0.014, 0.014, 'eisen', 0, 0, EIS2, g=0.5).t(0, 0.455, 0.266) + (raute_(0.036, 0.048, 0.34, 0.006).t(0, 0.455, 0.272) if S.art != 'q' else M()); a += t
    a += (sum((dr([(0, -0.024), (0.011, -0.024), (0.011, 0.024), (0, 0.024)], (12, 6, 4), 'eisen', EIS3, 0.6).t(-0.140, y, 0.252) for y in (0.385, 0.520)), M()) if S.art != 'q' else M()) + ro([(0.122, 0.455, 0.274), (0.128, 0.455, 0.300), (0.128, 0.425, 0.305), (0.128, 0.405, 0.305)], 0.006, (8, 5, 4), 'metall', MESSING, 0.95)
    a += quader(0.15, 0.040, 0.014, 'eisen', 0.004 if fein else 0, 0, E2, g=0.5).t(0, 0.285, 0.236) + dr([(0, 0.016), (0.008, 0.012), (0.006, 0)], (12, 6, 4), 'metall', MESSING, 0.95).r(90, 0, 0).t(0, 0.285, 0.243)
    a += bolzen([((np.cos(w) * 0.262, 0.770, np.sin(w) * 0.262), (np.cos(w), 0, np.sin(w))) for w in np.arange(je(voll=12, pc=7, q=1)) * TAU / je(voll=12, pc=7, q=1) + 0.2], 0.009, EIS3)
    funken(a, [(-0.05, 0.42, 0.285), (0.03, 0.40, 0.285), (0.07, 0.44, 0.285), (-0.02, 0.46, 0.285)], 'flamme', '#ffc060', 0.005, 0.35, 5, 31)
    # Kessel
    x, z, y = 0.03, 0.095, 0.792; kp = dr([(0, 0.0), (0.090, 0.0), (0.108, 0.020), (0.106, 0.060), (0.080, 0.098), (0.050, 0.108), (0.050, 0.114)], (36, 11, 7), 'metall', KUP, 0.9, 60, 3 if fein else 0); kp = kp + ro([(0.085, 0.045, 0), (0.125, 0.060, 0), (0.140, 0.095, 0), (0.160, 0.112, 0)], lambda t: 0.020 - 0.011 * t, (12, 6, 4), 'metall', KUP, 0.9) + ro([(-0.070, 0.095, 0), (-0.072, 0.160, 0), (-0.03, 0.190, 0), (0.03, 0.190, 0), (0.072, 0.160, 0), (0.070, 0.095, 0)], 0.0055, (8, 5, 4), 'eisen', EIS3, 0.6); a += kp.r(0, -32, 0).t(x, y, z)
    a.teil((dr([(0.054, 0.0), (0.050, 0.010), (0.020, 0.022), (0.006, 0.024), (0.011, 0.034), (0, 0.042)], (28, 9, 6), 'metall', KUP, 0.9, 50, 2 if fein else 0)).t(x, y + 0.112, z), (x + 0.05, y + 0.112, z), Motion('starr', osc=2.2, osc_c=24, axis=(0, 0, 1), bob=0.0015, bob_c=18))
    for i in range(je(voll=4, pc=3, q=2)): p = (x + 0.160 * np.cos(np.radians(32)), y + 0.118, z + 0.160 * np.sin(np.radians(32))); a.teil(kugel(0.018, voll_(je(voll=9, pc=6, q=4)), 'papier', '#f2f4ff', sy=1.3).t(*p), p, dampft(0.34, 4, 1.7, ph=i / 4))
    # Kohlenschütte und Schürhaken
    g = np.random.default_rng(1450); sch = dr([(0, 0.004), (0.085, 0.004), (0.095, 0.010), (0.125, 0.170), (0.131, 0.175), (0.121, 0.172), (0.092, 0.016)] if S.art == 'voll' else [(0.090, 0.004), (0.129, 0.175), (0.092, 0.100), (0, 0.100)], (30, 9, 7), 'eisen', E2, 0.5, 40); a += sch.t(0.44, 0, 0.12); a += sum((brocken_((0.036, 0.028, 0.034), 1460 + i, je(voll=7, pc=6, q=5)).r(0, i * 70, 0).t(0.44 + np.cos(i * 2.4) * 0.065 * (i > 0), 0.150 + 0.022 * (i % 3 == 0), 0.12 + np.sin(i * 2.4) * 0.065 * (i > 0)) for i in range(je(voll=11, pc=5, q=2))), M()); a += ro([(0.328, 0.165, 0.12), (0.345, 0.260, 0.12), (0.44, 0.305, 0.12), (0.535, 0.260, 0.12), (0.552, 0.165, 0.12)], 0.0055, (8, 4, 3), 'eisen', EIS3, 0.5)
    if S.art != 'q': a += ro([(-0.325, 0.0, 0.10), (-0.268, 0.66, 0.03), (-0.262, 0.72, 0.022)], 0.0075, (8, 5), 'eisen', EIS, 0.5) + ring_(0.022, 0.005, 0, (17, 8), (7, 4), 'eisen', EIS3, 0.5).r(90, 0, 0).t(-0.260, 0.745, 0.020)


@modell('Lampentisch', 'Tisch des Markscheiders', 'Ausstattung', None, stufen=2, ao=0.22, note='Grubenriss, Zirkel, Öllampe mit flackernder Flamme, Leuchtkristall als Briefbeschwerer')
def tisch(a):
    X, Z, H = 0.56, 0.32, 0.760; fein = S.art == 'voll'; n = je(voll=5, pc=4, q=3, pcf=1, qf=1)
    for i in range(n): a += brett(2 * X + (0.014 * (-1) ** i if fein else 0), 0.036, 2 * Z / n - 0.004, (HOLZ, HOLZ2, '#d2b298')[i % 3], ax=0, seed=1500 + i).t(0, H - 0.018, -Z + (i + 0.5) * 2 * Z / n)
    for sx in (-1, 1):
        for sz in (-1, 1): a += kante((sx * 0.49, 0, sz * 0.265), (sx * 0.47, H - 0.03, sz * 0.245), 0.062, 0.062, DUNKEL, f=0.008)
        if nah(): a += kante((sx * 0.482, 0.17, -0.24), (sx * 0.482, 0.17, 0.24), 0.044, 0.030, HOLZ, n=(1, 0, 0), f=0.005); a += quader(0.026, 0.085, 0.47, 'eiche', 0, 2, DUNKEL).t(sx * 0.474, H - 0.080, 0)
    a += quader(0.90, 0.085, 0.022, 'eiche', 0.004 if fein else 0, 0, DUNKEL).t(0, H - 0.080, 0.256) + quader(0.90, 0.085, 0.022, 'eiche', 0.004 if fein else 0, 0, DUNKEL).t(0, H - 0.080, -0.256)
    if nah(): a += kante((-0.482, 0.17, 0), (0.482, 0.17, 0), 0.040, 0.028, HOLZ, f=0.005); a += bolzen([((sx * 0.45, H - 0.08, 0.267), (0, 0, 1)) for sx in (-1, 1)], 0.012, EIS3)
    # Karte
    kt = lambda x, z: 0.0022 + 0.010 * np.clip(np.abs(x) / 0.27 - 0.80, 0, 1) ** 1.2 * 4 * (np.abs(x) > 0) * (0.7 + 0.3 * np.sign(x)); K = stoffbahn(lambda u, v: np.stack([(u - 0.5) * 0.56, kt((u - 0.5) * 0.56, v) + 0.0016 * np.sin(u * 14) * np.sin(v * 9), (v - 0.5) * 0.40], -1), je(voll=36, pc=8, q=3, pcf=1, qf=1), je(voll=16, pc=2, q=1, pcf=1, qf=1), PAP, 'papier', dick=0.0014); D = lambda m: m.r(0, 9, 0).t(-0.13, H + 0.001, 0.02); a += D(K)
    if not nah(): a += dr([(0, 0), (0.07, 0), (0.05, 0.05), (0.05, 0.16), (0.02, 0.26), (0, 0.26)], (0, 0, 0, 6, 5), 'metall', MESSING, 0.9).t(0.36, H, -0.10); a += dr([(0, 0), (0.045, 0.04), (0, 0.12)], (0, 0, 0, 5, 4), 'weiss', '#ffd890', 0).stoff('licht').t(0.36, H + 0.06, -0.10); return
    if S.art != 'q':
        L = [[(-0.22, -0.12), (-0.10, -0.12), (-0.04, -0.04), (0.10, -0.04), (0.20, -0.12)], [(-0.04, -0.04), (-0.08, 0.06), (0.02, 0.13), (0.15, 0.12)], [(0.10, -0.04), (0.14, 0.04), (0.22, 0.05)], [(-0.10, -0.12), (-0.18, 0.0), (-0.20, 0.12)]]; ln = M()
        for q in L:
            for (x0, z0), (x1, z1) in zip(q[:-1], q[1:]): ln = ln + quader(np.hypot(x1 - x0, z1 - z0) + 0.004, 0.0012, 0.0052, 'weiss', 0, 0, '#7a3c24').r(0, -np.degrees(np.arctan2(z1 - z0, x1 - x0)), 0).t((x0 + x1) / 2, 0.0052, (z0 + z1) / 2)
        ln = ln + sum((quader(0.018, 0.0012, 0.018, 'weiss', 0, 0, '#b83a24').r(0, 45, 0).t(x, 0.0056, z) for x, z in ((0.15, 0.12), (0.22, 0.05), (-0.20, 0.12))), M()); a += D(ln)
        if fein: a += D(sum((quader(0.05, 0.001, 0.0016, 'weiss', 0, 0, '#8a6a4a').t(0.20, 0.0048, 0.10 + 0.009 * i) for i in range(7)), M()) + kreuzhacken(0.022, 0.0012, '#7a3c24', 'weiss', 0).r(-90, 0, 0).t(-0.23, 0.0045, 0.165))
        z = M()   # Zirkel und Stift
        for s in (-1, 1): z = z + ro([(0, 0, 0), (s * 0.026, 0, 0.105), (s * 0.034, -0.001, 0.140)], lambda t: 0.0045 - 0.003 * t, (8, 4), 'metall', MESSING, 0.95)
        a += (z + kugel(0.0085, voll_(je(voll=12, pc=6)), 'metall', MESSING, 0.95)).r(0, 38, 0).t(-0.16, H + 0.014, -0.06); a += (dr([(0, 0), (0.0045, 0.0), (0.0045, 0.115), (0.001, 0.132), (0, 0.133)], (7, 6), 'lack', ROT, 0.1, 20)).r(90, 0, 0).r(0, -60, 0).t(0.10, H + 0.010, 0.13)
        a += (dr([(0, 0.004), (0.036, 0.004), (0.039, 0.0), (0.042, 0.085), (0.045, 0.088), (0.038, 0.086), (0.036, 0.062), (0, 0.062)], (28, 9), 'metall', '#b8c0cc', 0.7, 30) + ro([(0.041, 0.074, 0), (0.066, 0.068, 0), (0.066, 0.030, 0), (0.040, 0.020, 0)], 0.0042, (7, 4), 'metall', '#b8c0cc', 0.7)).r(0, 40, 0).t(0.27, H, 0.17)
    with grob(q='pcf'): a.teil(druse([(0, 0, 0, 0.020, 0.095, 8, 30), (0.025, 0, 0.010, 0.013, 0.060, 34, 70), (-0.022, 0, 0.012, 0.012, 0.055, 32, 290), (0.0, 0, -0.022, 0.010, 0.045, 36, 180)][:je(voll=4, pc=3, q=2)], 151).t(-0.42, H, -0.16), (-0.42, H, -0.16), pulst(0.03, 4)); funken(a, [(-0.42, H + 0.1, -0.16)] * 2, 'aqua', AQ2, 0.005, 0.22, 3, 15)
    # Öllampe mit Reflektor
    x, z = 0.36, -0.10; l = dr([(0, 0), (0.072, 0), (0.076, 0.010), (0.060, 0.018), (0.052, 0.050), (0.030, 0.064), (0.024, 0.074), (0.040, 0.080), (0.040, 0.088), (0, 0.090)], (36, 12, 8), 'metall', MESSING, 0.95, 40, 2 if fein else 0) + dr([(0.040, 0.215), (0.044, 0.216), (0.034, 0.240), (0.016, 0.252), (0.014, 0.268), (0, 0.270)], (36, 11, 7), 'metall', MESSING, 0.95, 40, 2 if fein else 0); w_ = np.arange(4) * TAU / 4 + 0.78
    l = l + (sum((ro([(np.cos(q) * 0.038, 0.086, np.sin(q) * 0.038), (np.cos(q) * 0.052, 0.140, np.sin(q) * 0.052), (np.cos(q) * 0.040, 0.217, np.sin(q) * 0.040)], 0.0026, (6, 4), 'metall', MESSING, 0.95) for q in w_), M()) if S.art != 'q' else M()) + ro([(np.cos(t) * 0.030, 0.262 + np.sin(t) * 0.034, 0) for t in np.linspace(0, np.pi, je(voll=15, pc=6, q=4))], 0.0032, (7, 4, 4), 'metall', MESSING, 0.95); a += l.t(x, H, z); flamme_(a, x, H + 0.098, z, 0.095, 0.021, 0.4)
    a += dr([(0, 0.0), (0.0065, 0.0), (0.0065, 0.018), (0, 0.018)], (10, 5, 4), 'seil', '#4a3424', 0).t(x, H + 0.086, z)


def telefon_(a):
    fein = S.art == 'voll'; W, HH, T = 0.250, 0.400, 0.120
    a += platte(recht2d(W + 0.05, HH + 0.12, 0.03), 0.022, 0.005 if fein else 0, 'eiche', DUNKEL) + (quader(W, HH, T, 'eiche', 0.008 if fein else 0, 1, HOLZ).t(0, -0.010, 0.020 + T / 2))
    if fern(): a += dr([(0, 0), (0.045, 0.02), (0, 0.035)], (0, 0, 0, 6, 5), 'metall', MESSING, 0.9).r(90, 0, 0).t(0, 0.10, 0.14); a += quader(0.05, 0.20, 0.05, 'eisen', 0, 1, SCHW).t(-0.165, 0.02, 0.09); return
    zf = 0.020 + T; a += kante((-0.105, -0.232, 0.10), (0.105, -0.232, 0.10), 0.030, 0.18, DUNKEL, n=(0, 0, 1), f=0.005); a += sum((quader(0.010, HH + 0.004, T + 0.004, 'metall', 0.002 if fein else 0, 1, MESSING, g=0.9).t(s * (W / 2 - 0.004), -0.010, 0.020 + T / 2) for s in (-1, 1)), M()) if S.art != 'q' else M()
    # Glocken mit Klöppel
    for s in (-1, 1): a += dr([(0.052, 0.0), (0.050, 0.014), (0.036, 0.032), (0.010, 0.040), (0, 0.040)], (34, 10, 7), 'metall', MESSING, 1.0, 60, 2 if fein else 0).r(90, 0, 0).t(s * 0.058, 0.225, 0.060) + dr([(0, 0.048), (0.006, 0.046), (0.008, 0.036), (0, 0.036)][::-1], (12, 6, 4), 'eisen', EIS3, 0.7).r(90, 0, 0).t(s * 0.058, 0.225, 0.060)
    a.teil(ro([(0, 0.165, 0.085), (0, 0.232, 0.088)], 0.0030, (6, 4, 4), 'eisen', EIS3, 0.6) + kugel(0.010, voll_(je(voll=12, pc=6, q=5)), 'metall', MESSING, 1.0).t(0, 0.235, 0.088), (0, 0.165, 0.085), Motion('starr', osc=9, osc_c=48, axis=(0, 0, 1)))
    # Sprechtrichter auf Gelenkarm
    a += dr([(0, 0), (0.026, 0), (0.026, 0.012), (0.012, 0.018), (0.012, 0.050), (0.018, 0.056), (0.022, 0.060), (0.040, 0.100), (0.052, 0.118), (0.055, 0.118)], (32, 10, 7), 'metall', '#3c3a46', 0.8, 40, 2 if fein else 0).r(78, 0, 0).t(0, 0.045, zf)
    i = dr([(0.0, 0.070), (0.012, 0.074), (0.030, 0.098), (0.0555, 0.1185)], (32, 10, 7), 'metall', '#8a7a58', 0.8, 40, 2 if fein else 0); f = np.cross(i.P[i.F[:, 1]] - i.P[i.F[:, 0]], i.P[i.F[:, 2]] - i.P[i.F[:, 0]])[:, 1] < 0; i.F[f] = i.F[f][:, ::-1]; i.N = np.where(i.N[:, 1:2] < 0, -i.N, i.N); a += i.r(78, 0, 0).t(0, 0.045, zf)   # Trichter innen, Flächen zum Hörenden gedreht
    a += tafel(0.150, 0.080, 0.008, '#343a50', MESSING, 0.030).t(0, -0.120, zf) if S.art != 'q' else raute_(0.022, 0.030, 0.36, 0.006).t(0, -0.12, zf); a += bolzen([((x * 0.108, y, zf), (0, 0, 1)) for x in (-1, 1) for y in (-0.19, 0.17)], 0.010, MESSING)
    # Kurbel rechts, Hörer links an der Gabel
    k = ro([(0.125, -0.030, 0.085), (0.168, -0.030, 0.085)], 0.008, (10, 6, 4), 'metall', MESSING, 0.95) + ro([(0.165, -0.030, 0.085), (0.170, 0.035, 0.085)], 0.0065, (8, 5, 4), 'metall', MESSING, 0.95) + dr([(0, 0), (0.010, 0.0), (0.013, 0.016), (0.010, 0.040), (0, 0.044)], (14, 6, 5), 'eiche', '#5a3420', 0, 60, 2 if fein else 0).r(0, 0, -90).t(0.168, 0.035, 0.085); a.teil(k, (0.150, -0.030, 0.085), dreht(2, (1, 0, 0)))
    a += ro([(-0.120, 0.085, 0.085), (-0.150, 0.085, 0.085), (-0.165, 0.092, 0.110), (-0.170, 0.108, 0.120)], 0.0055, (8, 4, 4), 'metall', MESSING, 0.95) + ro([(-0.150, 0.085, 0.085), (-0.165, 0.092, 0.060), (-0.170, 0.108, 0.050)], 0.0055, (8, 4, 4), 'metall', MESSING, 0.95)
    h = dr([(0, 0.095), (0.012, 0.095), (0.015, 0.080), (0.013, 0.020), (0.016, -0.020), (0.034, -0.055), (0.036, -0.066), (0.028, -0.068), (0.010, -0.060), (0, -0.058)], (26, 9, 6), 'metall', '#3c3a46', 0.8, 40, 2 if fein else 0) + dr([(0.0152, 0.060), (0.0185, 0.066), (0.0152, 0.072)], (26, 9, 6), 'metall', MESSING, 0.95); sn = spline([(0, 0.093, 0), (0.012, 0.13, 0.03), (0.045, 0.06, 0.055), (0.030, -0.13, 0.050), (0.045, -0.23, 0.020), (0.060, -0.16, 0.0)], 7)
    a.teil(h.t(-0.170, 0.085, 0.085) + (ro(np.array(sn) * [1, 1, 1] + [-0.170, 0.080, 0.085], 0.0040, (7, 4), 'seil', '#6a4a38', 0) if S.art != 'q' else M()), (-0.170, 0.110, 0.085), pendelt(2.2, 3, (0, 0, 1)))
    a.teil(stein_(0.012, 0.016, 0.008, 'aqua').t(0, -0.060, zf), (0, -0.060, zf), pulst(0.22, 9)); a.licht.append((0, -0.06, zf + 0.03))


modell('Grubentelefon', 'Grubentelefon', 'Ausstattung', None, boden=False, wand=True, stufen=2, ao=0.12, note='Wandteil: Mitte im Ursprung, Wand z = 0, Schauseite −Z; Klöppel schlägt, Kurbel dreht, Hörer pendelt')(lambda a: wandteil(a, telefon_))


def zahnrad(r, z, d, c=MESSING, speichen=4):
    """Flaches Zahnrad, Achse z, Mitte im Ursprung."""
    n = z if S.art != 'q' else max(8, z // 2); P = []
    for i in range(n):
        for w, q in ((0.0, 0.86), (0.18, 1.0), (0.46, 1.0), (0.64, 0.86)): t = (i + w) * TAU / n; P.append((np.cos(t) * r * q, np.sin(t) * r * q))
    if S.art == 'voll': i2 = [(np.cos(t) * r * 0.66, np.sin(t) * r * 0.66) for t in np.linspace(0, TAU, len(P) + 1)[:-1]]; m = ring(np.array(P), np.array(i2), d, 0.0005, stoff='metall', c=c, g=0.95); m = m + sum((quader(r * 0.62, r * 0.12, d * 0.7, 'metall', 0, 0, c, g=0.95).t(r * 0.36, 0, d / 2).r(0, 0, 360 * k / speichen) for k in range(speichen)), M())
    else: m = platte(np.array(P), d, 0, 'metall', c, 0.95, unten=False)
    return m + dr([(0, d * 1.6), (r * 0.16, d * 1.5), (r * 0.18, 0)], (14, 6, 5), 'metall', GO2, 1.0).r(90, 0, 0)


def uhr_(a):
    fein = S.art == 'voll'; W, Hh, T = 0.300, 0.560, 0.125; y0 = -0.13
    if fern(): a += quader(W, Hh, T, 'eiche', 0, 1, HOLZ).t(0, y0 + 0.03, T / 2) + platte(np.array([[-0.19, 0], [0.19, 0], [0, 0.13]]), T + 0.02, 0, 'eiche', DUNKEL).t(0, 0.18, 0) + dr([(0.115, 0), (0, 0.004)], (0, 0, 0, 8, 6), 'papier', PAP, 0).r(90, 0, 0).t(0, 0.03, T + 0.002); return
    a += quader(W, Hh, 0.016, 'eiche', 0, 1, DUNKEL).t(0, y0 + 0.03, 0.008)
    for s in (-1, 1): a += brett(Hh, 0.020, T, HOLZ, ax=0, seed=1600).r(0, 0, 90).t(s * (W / 2 - 0.010), y0 + 0.03, T / 2)
    for y in (y0 + 0.03 - Hh / 2 + 0.012, y0 + 0.03 + Hh / 2 - 0.012): a += quader(W + 0.036, 0.026, T + 0.016, 'eiche', 0.005 if fein else 0, 0, HOLZ2).t(0, y, T / 2 + 0.008)
    a += platte(np.array([[-0.185, 0], [0.185, 0], [0.150, 0.045], [0.060, 0.075], [0, 0.135], [-0.060, 0.075], [-0.150, 0.045]]), T, 0.006 if fein else 0, 'eiche', HOLZ).t(0, 0.178, 0); a += raute_(0.026, 0.036, 0.34, 0.006).t(0, 0.232, T) + stein_(0.015, 0.021, 0.009, 'aqua').t(0, 0.232, T); a += dr([(0, 0.04), (0.010, 0.034), (0.014, 0.018), (0.008, 0.006), (0.012, 0)], (16, 7, 5), 'metall', MESSING, 0.95, sp=2 if fein else 0).t(0, 0.312, 0.06)
    # Zifferblatt: Kranz, Ziffernstriche, offenes Räderwerk
    zy = 0.030; a += quader(W - 0.04, 0.262, 0.010, 'eiche', 0, 0, DUNKEL).t(0, zy, 0.088); a += dr([(0.128, 0.0), (0.134, 0.010), (0.126, 0.018), (0.112, 0.012), (0.110, 0.004)], (56, 18, 11), 'metall', MESSING, 0.95, 40, 2 if fein else 0).r(90, 0, 0).t(0, zy, 0.094); a += dr([(0.113, 0.004), (0.076, 0.004)], (56, 18, 11), 'papier', PAP, 0).r(90, 0, 0).t(0, zy, 0.094) + dr([(0.077, 0.002), (0, 0.002)], (56, 12, 8), 'metall', '#5a3c28', 0.6).r(90, 0, 0).t(0, zy, 0.093)
    for i in range(je(voll=60, pc=12, q=4)): gr = S.art != 'voll' or i % 5 == 0; w = i * TAU / je(voll=60, pc=12, q=4); a += quader(0.0055 if gr else 0.0014, 0.021 if gr else 0.007, 0.001, 'weiss', 0, 1, '#3a2420').t(0, 0.095 if gr else 0.105, 0).r(0, 0, np.degrees(-w)).t(0, zy, 0.0990)
    for i, (x, y, r, z, v, ph) in enumerate(((-0.026, 0.020, 0.040, 20, 3, 0), (0.034, -0.012, 0.030, 15, -4, 0.5), (-0.012, -0.040, 0.024, 12, 5, 0.2))[:je(voll=3, pc=2, q=1)]): a.teil(zahnrad(r, z, 0.004, (MESSING, KUP, GO2)[i]).t(x, zy + y, 0.0955 + 0.0015 * i), (x, zy + y, 0.0955), dreht(v, (0, 0, 1)))
    zg = lambda l, b: platte(np.array([[-b * 0.5, -0.016], [b * 0.5, -0.016], [b, l * 0.62], [0, l], [-b, l * 0.62]]), 0.0016, 0, 'metall', '#2c3a58', 0.7, unten=False); a += zg(0.062, 0.009).r(0, 0, -50).t(0, zy, 0.1030); a.teil(zg(0.094, 0.0065).r(0, 0, 40).t(0, zy, 0.1052), (0, zy, 0.1052), dreht(-1, (0, 0, 1)))
    a += dr([(0, 0.010), (0.006, 0.008), (0.008, 0.0)], (14, 6, 5), 'metall', GO2, 1.0).r(90, 0, 0).t(0, zy, 0.1045)
    # Pendelkasten
    a += quader(W - 0.04, 0.012, 0.012, 'metall', 0, 0, MESSING, g=0.95).t(0, -0.110, 0.108); p = ro([(0, -0.055, 0.060), (0, -0.315, 0.060)], 0.0038, (7, 4, 4), 'metall', MESSING, 0.95) + dr([(0, 0.012), (0.036, 0.009), (0.046, 0.0), (0.036, -0.009), (0, -0.012)], (36, 11, 8), 'metall', GO, 1.0, 60, 2 if fein else 0).r(90, 0, 0).t(0, -0.315, 0.060) + raute_(0.017, 0.023, 0.36, 0.004, KUP).t(0, -0.315, 0.0705); a.teil(p, (0, -0.055, 0.060), Motion('starr', osc=7, osc_c=12, axis=(0, 0, 1)))
    if S.art != 'q':
        for s in (-1, 1): a += kette(-0.10, -0.24 - 0.05 * s, 0.020, 0.012, 0.0020).t(s * 0.106, 0, 0.055) if fein else ro([(s * 0.106, -0.10, 0.055), (s * 0.106, -0.24 - 0.05 * s, 0.055)], 0.003, (6, 4), 'metall', EIS3, 0.7); y = -0.24 - 0.05 * s; a.teil(dr([(0, 0), (0.012, -0.004), (0.017, -0.018), (0.017, -0.072), (0.010, -0.084), (0, -0.086)][::-1], (18, 7), 'metall', MESSING, 0.95, 40, 2 if fein else 0).t(s * 0.106, y, 0.055), (s * 0.106, y, 0.055), schwebt(0.010, 1, ph=0.5 * (s > 0)))


modell('Uhr', 'Schichtuhr', 'Ausstattung', None, boden=False, wand=True, stufen=2, ao=0.15, note='Wandteil: Ursprung nahe der Blattmitte, Wand z = 0, Schauseite −Z; Pendel, Zahnräder, Zeiger und Gewichte laufen')(lambda a: wandteil(a, uhr_))


@modell('Spitzhacke_Einzeln', 'Spitzhacke im Fels', 'Ausstattung', None, stufen=2, ao=0.22, note='Steckt schräg im goldgeäderten Stein, Splitter ringsum, ein Kristall glimmt')
def hacke_fels(a):
    a += fels((0.30, 0.21, 0.24), 1701, je(voll=13, pc=10, q=8), FELS, FELS2, 0.08).r(0, 24, 0).t(0, 0.18, 0); a += fels((0.13, 0.09, 0.11), 1702, je(voll=9, pc=7), FELS2, NAVY, 0.09, klein=True).t(0.29, 0.07, 0.13) + fels((0.10, 0.07, 0.09), 1703, je(voll=9, pc=7), FELS, FELS2, 0.09, klein=True).t(-0.25, 0.055, 0.17) if S.art in ('voll', 'pc') else M()
    a += brocken_((0.10, 0.085, 0.09), 1704, 9, '#ffe4ac', stoff='erz', glanz_=0.55).t(-0.12, 0.33, 0.04)
    a += hacke_schraeg()
    with grob(q='pcf'): a.teil(druse([(0.17, 0.26, 0.14, 0.022, 0.115, 34, 50), (0.205, 0.23, 0.11, 0.015, 0.080, 46, 80), (0.14, 0.24, 0.17, 0.014, 0.075, 40, 20)][:je(voll=3, pc=3, q=2, pcf=1, qf=1)], 171), (0.17, 0.26, 0.14), pulst(0.04, 4))
    if nah(): g = np.random.default_rng(1710); a += sum((brocken_((s := g.uniform(0.014, 0.034), s * 0.7, s * 0.9), 1711 + i, 6, FELS if i % 3 else '#ffe4ac', stoff='stein' if i % 3 else 'erz').r(0, i * 47, 0).t(np.cos(i * 2.4) * g.uniform(0.28, 0.42), s * 0.45, np.sin(i * 2.4) * g.uniform(0.24, 0.36)) for i in range(je(voll=14, pc=6, q=2))), M()); funken(a, [(0.18, 0.34, 0.16), (0.12, 0.36, 0.12)], 'aqua', AQ2, 0.007, 0.3, 3, 17)


def hacke_schraeg():
    """Hacke, deren Spitze im Stein steckt; Stiel ragt schräg nach oben hinten."""
    L = 0.92; m = stiel_((0, -L + 0.05, 0), (0, 0.05, 0), 0.018, HOLZ2) + hackenkopf(0.58, 0.026, STAHL); return m.r(0, 0, 118).r(0, -28, 0).t(-0.02, 0.60, 0.0)


def seilhaken_(a):
    fein = S.art == 'voll'; a += platte(raute2d(0.060, 0.090), 0.012, 0.003 if fein else 0, 'eisen', EIS, 0.45).t(0, 0, 0) if nah() else M(); a += ro([(0, 0.010, 0.010), (0, 0.006, 0.060), (0, -0.022, 0.095), (0, -0.030, 0.130), (0, 0.000, 0.152), (0, 0.030, 0.150)], (lambda t: 0.0105 - 0.005 * t), (10, 5, 4, 4, 4), 'eisen', EIS3, 0.5); a += bolzen([((0, s * 0.055, 0.012), (0, 0, 1)) for s in (-1, 1)], 0.011, MESSING); g = np.random.default_rng(1800); m = M()
    for i in range(je(voll=7, pc=4, q=2, pcf=1, qf=1)):
        z = je(voll=7, pc=4, q=2, pcf=1, qf=1); u = i / max(z - 1, 1) - 0.5; b, h = 0.135 + g.uniform(-0.012, 0.012), 0.200 + g.uniform(-0.016, 0.016); t = np.linspace(0, TAU, je(voll=49, pc=14, q=9, pcf=7, qf=6)); x = np.sin(t) * b * (0.55 + 0.45 * np.clip((1 - np.cos(t)) / 1.2, 0, 1)); y = -0.012 + (np.cos(t) - 1) * h; P = np.stack([x, y, 0.105 + u * 0.075 + 0.012 * np.sin(t * 2 + i)], 1); m = m + seil(P, je(voll=0.0125, pc=0.016, q=0.024, pcf=0.034, qf=0.036), ('#d8b888', '#e4c898', '#ccaa78')[i % 3], geschlossen=True)
    if nah(): w = je(voll=5, pc=3, q=2); u = np.linspace(0, 1, je(voll=24, pc=9, q=7) * w + 1); m = m + seil(np.stack([np.cos(u * w * TAU) * (0.074 + 0.020 * u), -0.085 - 0.075 * u, 0.105 + np.sin(u * w * TAU) * 0.062], 1), je(voll=0.0105, pc=0.0135, q=0.018), '#c8a470'); e = spline([(0.040, -0.17, 0.140), (0.070, -0.30, 0.145), (0.050, -0.46, 0.120), (0.062, -0.56, 0.115)], 6); m = m + seil(e, je(voll=0.0120, pc=0.013, q=0.014)) + dr([(0, 0), (0.012, -0.004), (0.019, -0.045), (0.010, -0.050), (0, -0.040)][::-1], (12, 6, 5), 'seil', '#ecd4a4', 0, laengs=True).t(0.062, -0.555, 0.115) + (sum((ring_(0.0135, 0.004, -0.548 + 0.007 * i, (15, 7), (6, 4), 'seil', '#a8804c', 0).t(0.062, 0, 0.115) for i in range(3)), M()) if S.art != 'q' else M())
    a.teil(m, (0, 0.0, 0.105), pendelt(2.4, 3, (0, 0, 1)))


modell('Seil_Haken', 'Seil am Wandhaken', 'Ausstattung', None, boden=False, wand=True, stufen=2, ao=0.12, note='Wandteil: Haken im Ursprung, Wand z = 0, Schauseite −Z; Seilbund pendelt')(lambda a: wandteil(a, seilhaken_))


def fahne_(a):
    fein = S.art == 'voll'; W, L, z0 = 0.62, 1.15, 0.085
    a += stempel((-W / 2 - 0.09, 0, z0), (W / 2 + 0.09, 0, z0), 0.019, 0.019, DUNKEL, 1900, 0.003, risse=1, n=je(voll=16, pc=7, q=5, pcf=4, qf=4), seg=je(voll=16, pc=1, q=1))
    for s in (-1, 1): a += dr([(0, 0.052), (0.012, 0.045), (0.023, 0.022), (0.014, 0.004), (0.022, 0.0), (0.022, -0.012), (0, -0.012)], (22, 8, 6, 4, 4), 'metall', MESSING, 0.95, 40, 2 if fein else 0).r(0, 0, -90 * s).t(s * (W / 2 + 0.095), 0, z0)
    if nah(): a += sum((ro([(s * 0.20, 0.055, 0.004), (s * 0.20, 0.050, 0.060), (s * 0.20, 0.026, z0 + 0.012), (s * 0.20, -0.020, z0 + 0.030), (s * 0.20, -0.030, z0), (s * 0.20, -0.012, z0 - 0.026)], 0.0062, (8, 4, 4), 'eisen', EIS3, 0.5) + quader(0.044, 0.085, 0.010, 'eisen', 0.003 if fein else 0, 1, EIS, g=0.4).t(s * 0.20, 0.052, 0.005) for s in (-1, 1)), M())
    unten = lambda u: L * (0.80 + 0.20 * (1 - np.abs(2 * u - 1)) ** 0.9); wel = lambda x, y: 0.016 * np.sin(x * 21 + 1.5 * y) * np.clip(-y * 2.2, 0, 1); fl = lambda u, v: np.stack([(u - 0.5) * W, 0.012 - unten(u) * v, z0 + 0.022 + wel((u - 0.5) * W, 0.012 - unten(u) * v)], -1)
    nu, nv = je(voll=54, pc=14, q=8, pcf=5, qf=5), je(voll=60, pc=9, q=5, pcf=3, qf=3); gu, gv = raster(nu, (0.072, 0.080, 0.920, 0.928)), raster(nv, (0.936, 0.944)); saum = lambda u, v: ((gu(u) < 0.076) | (gu(u) > 0.924) | (gv(v) > 0.940))[..., None]
    f = stoffbahn(lambda u, v: fl(gu(u), gv(v)), nu, nv, None, col=lambda u, v: np.where(saum(u, v), lin('#e8a83c')[None, None], lin(PETROL2)[None, None]), dick=0.004)
    def drauf(m, dz=0.0035): m = m.kopie(); m.P[:, 2] += z0 + 0.022 + wel(m.P[:, 0], m.P[:, 1]) + dz; return m
    if nah():
        ab = je(voll=0.008, pc=0.013, q=0.019); f = f + drauf(raute_fein(0.190, 0.270, 0.026, 0.003, '#f0b848', je(voll=12, pc=4, q=2)).t(0, -0.44, 0), ab) + drauf(kreuzhacken(0.125, 0.003, '#fff0cc', 'samt', 0).t(0, -0.455, 0), ab); f = f + drauf(stein_(0.018, 0.026, 0.004, 'aqua').t(0, -0.27, 0), ab + 0.003)
        z = je(voll=25, pc=9, q=5); u = np.linspace(0.03, 0.97, z)
        for q in u: y = 0.012 - unten(q); x = (q - 0.5) * W; f = f + (dr([(0.004, 0.0), (0.0075, -0.012), (0.0065, -0.040), (0, -0.042)][::-1], (9, 5, 4), 'seil', '#ffd880', 0, laengs=True).t(x, y + 0.003, z0 + 0.022 + wel(x, y)))
        f = f + sum((quader(0.052, 0.050, 0.052, 'samt', 0.006 if fein else 0, 0, PETROL2).t(x, 0.000, z0 + 0.001) for x in np.linspace(-0.265, 0.265, 4)), M())
    a.tuch(f, 0.045, 3, (0, 0, 1), oben=0.02)


modell('Fahne', 'Grubenfahne', 'Ausstattung', None, boden=False, wand=True, stufen=2, ao=0.12, note='Wandteil: Stange im Ursprung, hängt 1,15 m, Wand z = 0, Schauseite −Z; Tuch weht')(lambda a: wandteil(a, fahne_))


# ---------------------------------------------------------------- Falle, Geschosse
def weiten(a, k):
    """Ganzes Modell in x und z strecken, samt Drehpunkten."""
    a.fest = a.fest.s_(k, 1, k)
    for p in a.teile: p['m'] = p['m'].s_(k, 1, k); p['pivot'] = p['pivot'] * [k, 1, k]


@modell('Runenplatte', 'Runenplatte', 'Falle', None, stufen=2, ao=0.12, note='Auslöser am Boden: Dreieckszeichen und Runen pulsieren, Funken steigen')
def runenplatte(a):
    n = 8; r8 = lambda r: [(np.cos(w) * r, np.sin(w) * r) for w in np.arange(n) * TAU / n + TAU / 16]; ap = np.cos(np.pi / 8); fein = S.art == 'voll'
    if fern(): a += dreh([(0.592, 0.0), (0.565, 0.066), (0, 0.075)], voll_(8), 'stein', NAVY, hart=10, laengs=False).r(0, 22.5, 0)
    else:
        for i in range(n):
            w = i * 45; l = 2 * 0.592 * np.sin(np.pi / 8); s = platte(np.array([[-l / 2 + 0.004, 0], [l / 2 - 0.004, 0], [l / 2 * 0.755 - 0.004, 0.142], [-l / 2 * 0.755 + 0.004, 0.142]]), 0.070 + 0.006 * (i % 3 == 0), 0.014 if fein else 0.009, 'stein', (FELS2, NAVY, '#6a6680')[i % 3], 0.05, unten=False).r(-90, 0, 0); s = wackel(s, 0.004, 9.0, 1950 + i) if fein else s; a += s.t(0, 0, 0.592 * ap).r(0, w, 0)
        a += dreh([(0.442, 0.0), (0.438, 0.066), (0.426, 0.074), (0, 0.074)] if S.art != 'q' else [(0.442, 0.0), (0.436, 0.072), (0, 0.074)], voll_(8), 'stein', '#4c5270', hart=10, laengs=False).r(0, 22.5, 0)
    y = 0.074; T = lambda r, w0=90: np.array([[np.cos(np.radians(w0 + 120 * k)) * r, np.sin(np.radians(w0 + 120 * k)) * r] for k in range(3)]); o, i_ = T(0.350), T(0.268); m = M()
    for k in range(3): m = m + platte(np.array([o[k], o[(k + 1) % 3], i_[(k + 1) % 3], i_[k]]), 0.0075, 0.002 if fein else 0, 'kristall', AQ, unten=False)
    m = m + platte(T(0.095, -90), 0.0075, 0.002 if fein else 0, 'kristall', AQ2, unten=False) if nah() else m; m = m.stoff('aqua').r(-90, 0, 0).t(0, y - 0.001, 0.035); a.teil(m, (0, y, 0.035), pulst(0.035, 5)) if nah() else a.__iadd__(m); a.licht.append((0, 0.16, 0))
    if nah():
        R = M()   # Runen auf den Randsteinen
        for k in range(8):
            z = ([(-0.026, -0.042), (-0.026, 0.042)], [(0.028, 0.042), (-0.026, 0.0), (0.028, -0.042)], [(-0.03, 0.026), (0.03, -0.026)])[:]; Z_ = [z[0], z[1]] if k % 2 else [z[2], [(-0.03, -0.042), (0.0, 0.042), (0.03, -0.042)]]
            for q in Z_:
                for (x0, y0_), (x1, y1_) in zip(q[:-1], q[1:]): R = R + quader(np.hypot(x1 - x0, y1_ - y0_) + 0.005, 0.0095, 0.004, 'kristall', 0, 0, AQ).r(0, 0, np.degrees(np.arctan2(y1_ - y0_, x1 - x0))).t((x0 + x1) / 2, (y0_ + y1_) / 2, 0).r(-90, 0, 0).t(0, 0.0705 + 0.0035 * fein + 0.006 * (k % 3 == 0), 0.485).r(0, 45 * k, 0)
        if S.art == 'q': fn = np.cross(R.P[R.F[:, 1]] - R.P[R.F[:, 0]], R.P[R.F[:, 2]] - R.P[R.F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); o = fn[:, 1] > 0.9; R.F, R.K = R.F[o], R.K[o]   # Quest: nur die Oberseiten der Striche
        a.teil(R.stoff('aqua'), (0, 0.07, 0), pulst(0.012, 3, ph=0.5))
        a += sum((quader(0.052, 0.030, 0.080, 'metall', 0.004 if fein else 0, 2, MESSING, g=0.9).t(0, 0.064, 0.445).r(0, 22.5 + 90 * k, 0) for k in range(4)), M()); a += bolzen([((np.sin(np.radians(22.5 + 90 * k)) * 0.445, 0.079, np.cos(np.radians(22.5 + 90 * k)) * 0.445), (0, 1, 0)) for k in range(4)], 0.012, GO2)
        for k in range(3): w = np.radians(90 + 120 * k); a += dr([(0, 0.018), (0.022, 0.012), (0.030, 0.0)], (12, 6, 5), 'metall', MESSING, 0.9).t(np.cos(w) * 0.375, y, -np.sin(w) * 0.375 + 0.035); a.teil(kristall(0.013, 0.034, 6, 'aqua', AQ2, 0.4).t(np.cos(w) * 0.375, y + 0.012, -np.sin(w) * 0.375 + 0.035), (np.cos(w) * 0.375, y + 0.012, -np.sin(w) * 0.375 + 0.035), Motion('starr', smin=0.85, smax=1.1, s_c=5, ph=k / 3))
        if S.art != 'q': a += dr([(0.394, y), (0.398, y + 0.0035), (0.404, y + 0.0035), (0.408, y)], (72, 18), 'metall', MESSING, 0.9, 30) + dr([(0.120, y), (0.123, y + 0.003), (0.127, y + 0.003), (0.130, y)], (48, 14), 'metall', MESSING, 0.9, 30).t(0, 0, 0.035)
        if fein: a += sum((quader(0.0055, 0.004, 0.022, 'metall', 0, 2, MESSING, g=0.9).t(0, y + 0.001, 0.380).r(0, i * 7.5, 0) for i in range(48)), M()) + sum((dr([(0, 0.012), (0.010, 0.008), (0.013, 0)], (12,), 'metall', GO2, 0.9).t(0, y - 0.002, 0.510).r(0, 22.5 + 45 * i, 0) for i in range(8)), M())
        funken(a, [(np.cos(w) * 0.25, y + 0.02, np.sin(w) * 0.25 + 0.03) for w in np.arange(6) * TAU / 6], 'aqua', AQ2, 0.008, 0.45, 3, 19)
        if S.art != 'q': g = np.random.default_rng(1960); a += sum((brocken_((s := g.uniform(0.010, 0.022), s * 0.7, s), 1961 + i, 5, FELS, stoff='stein').t(np.cos(i * 2.1) * 0.530, 0.006, np.sin(i * 2.1) * 0.530) for i in range(je(voll=10, pc=4))), M())
    weiten(a, 1.095)


@modell('Irrlicht', 'Irrlicht', 'Geschoss', None, boden=False, ao=0.0, schatten=False, stufen=2, note='Flug nach −Z: Geistergesicht, Flammenzungen wirbeln gegenläufig, Funkenschweif')
def irrlicht(a):
    g = np.random.default_rng(2000); C0, C1, C2 = '#0c6a48', '#38e89a', '#e4ffee'
    k = dr([(0, -0.170), (0.060, -0.150), (0.102, -0.095), (0.108, -0.040), (0.074, 0.040), (0.034, 0.120), (0.012, 0.200), (0, 0.230)], (36, 11, 8, 6, 5), 'weiss', '#ffffff', 0, 180, 4 if S.art == 'voll' else 0).r(90, 0, 0); u = np.clip((k.P[:, 2] + 0.170) / 0.40, 0, 1); k.C = rampe([C2, '#a4ffd0', C1, C0], u ** 0.8); k = k.stoff('gruen')
    if nah():   # Gesicht: Augenhöhlen und Mund liegen als flache Kuppen auf der Hülle und pulsieren mit ihr
        PR = np.array([(0, -0.170), (0.030, -0.164), (0.060, -0.150), (0.084, -0.124), (0.102, -0.095), (0.108, -0.040)])
        def hoehle(x, y, b, h, w, c, dom, mat='weiss', ab=0.0):
            n = je(voll=22, pc=10, q=8); m = dreh([(1, 0), (0.72, 0.62), (0, 1.0)], voll_(n), 'weiss', c, 0.1, hart=180, laengs=False); q = np.radians(w); X, Y = m.P[:, 0] * b, m.P[:, 2] * h; X, Y = x + X * np.cos(q) - Y * np.sin(q), y + X * np.sin(q) + Y * np.cos(q); Z = np.interp(np.hypot(X, Y), PR[:, 0], PR[:, 1]) - 0.002 - ab - dom * m.P[:, 1]; m.P = np.stack([X, Y, Z], 1); fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])[:, 2].sum(); m.F = m.F[:, ::-1] if fn > 0 else m.F; m.N = normalen(m.P, m.F); return m.stoff(mat) if mat != 'weiss' else m
        for s in (-1, 1): k = k + hoehle(s * 0.043, 0.020, 0.021, 0.038, s * -24, '#04241c', 0.004) + hoehle(s * 0.039, 0.010, 0.0075, 0.0095, 0, '#c8ff9a', 0.003, 'gluehen', 0.004)
        k = k + hoehle(0, -0.058, 0.017, 0.030, 0, '#04241c', 0.004)
    a.teil(k, (0, 0, 0), pulst(0.07, 9)); a.licht.append((0, 0, 0))
    for lage, (z, r0, l, spin, br) in enumerate(((je(voll=8, pc=6, q=4, pcf=3, qf=3), 0.118, 0.40, 9, 0.034), (je(voll=6, pc=4, q=3, pcf=0, qf=0), 0.185, 0.27, -6, 0.020))):
        m = M()
        for i in range(z):
            t = np.linspace(0, 1, je(voll=16, pc=6, q=4, pcf=3, qf=2)); w = i * TAU / z + t * 2.3 * np.sign(spin) + g.uniform(-0.1, 0.1); r = r0 * (np.sin(np.clip(t * 1.25 + 0.18, 0, 1) * np.pi * 0.5) ** 0.7) * (1 - 0.55 * t ** 1.5) * (1 + 0.16 * np.sin(t * 7 + i)) + 0.012; L_ = l * g.uniform(0.85, 1.05); P = np.stack([np.cos(w) * r, np.sin(w) * r, -0.100 + 0.05 * lage + L_ * t], 1); q = rohr(P, (lambda e, b=br: b * np.sin(np.clip(e * 0.93 + 0.05, 0, 1) * np.pi) ** 0.8 * (1 - 0.45 * e) + 0.0012), voll_(je(voll=8, pc=5, q=4, pcf=4, qf=4)), 'weiss', None); uq = np.clip((q.P[:, 2] + 0.100) / l, 0, 1); q.C = rampe(['#e8fff0', '#7affc0', C1, '#12a070'], uq); m = m + q
        if z: a.teil(m.stoff('gruen'), (0, 0, 0), dreht(spin, (0, 0, 1)))
    if nah(): sp = sum((bau.kristall(s := g.uniform(0.007, 0.013), s * 3, 4, 'gruen', C2, 0.3).r(g.uniform(0, 90), 0, g.uniform(0, 90)).t(np.cos(i * 2.4) * g.uniform(0.17, 0.27), np.sin(i * 2.4) * g.uniform(0.17, 0.27), g.uniform(-0.10, 0.28)) for i in range(je(voll=16, pc=8, q=4))), M()); a.teil(sp, (0, 0, 0), dreht(4, (0, 0, 1)))


def splitter(p, q, b, d, seed, c=HOLZ, zacken=(0.05, 0.12), n=(0, 0, 1)):
    """Abgerissenes Bohlenstück: gespaltene Fasern an beiden Enden, helles Bruchholz."""
    g = np.random.default_rng(seed); k = je(voll=11, pc=5, q=3, pcf=2, qf=2); L = np.linalg.norm(A(*q) - A(*p)); y = np.linspace(-b / 2, b / 2, k + 1); z = lambda s: np.where(np.arange(2 * k + 1) % 2, g.uniform(0.2, 1.0, 2 * k + 1), g.uniform(0.0, 0.35, 2 * k + 1)) * s; yy = np.linspace(-b / 2, b / 2, 2 * k + 1); l, r = -L / 2 + zacken[0] - z(zacken[0]) , L / 2 - zacken[1] + z(zacken[1]); P = np.vstack([np.c_[r, yy], np.c_[l, yy][::-1]]); m = platte(P, d, min(0.003, d * 0.25) if S.art == 'voll' else 0, 'eiche', c).t(0, 0, -d / 2)
    e = np.clip((np.abs(m.P[:, 0]) - (L / 2 - max(zacken) * 1.05)) / (max(zacken)), 0, 1)[:, None] ** 0.8; m.C = m.C * (1 - e) + lin(BLASS) * e * 1.05; m.C = np.clip(m.C, 0, 1); w = 0.10 * d * np.sin(m.P[:, 0] * 14 + seed); m.P[:, 2] += w; return m.mat(laengs(p, q)).t(*(0.5 * (A(*p) + A(*q))))


def spleissen(n, l, seed, c=BLASS, r=0.0055):
    """Feine Holzspleißen."""
    g = np.random.default_rng(seed); m = M()
    for i in range(je(voll=n, pc=max(1, n // 3), q=max(1, n // 6), pcf=0, qf=0)): w, e = g.uniform(0, TAU), g.uniform(-0.5, 0.5); k = g.uniform(0.5, 1.0) * l; d = A(np.cos(w) * np.cos(e), np.sin(e), np.sin(w) * np.cos(e)); p = A(*g.uniform(-0.35, 0.35, 3)) * l * [1.2, 0.5, 0.6]; m = m + rohr([p - d * k / 2, p + [0, 0.004, 0], p + d * k / 2], lambda t: r * np.sin(np.clip(0.1 + t * 0.88, 0, 1) * np.pi) ** 0.7 + 0.0004, voll_(je(voll=5, pc=4, q=4)), 'eiche', c)
    return m


@modell('Holzsplitter_1', 'Holzsplitter, langer Span', 'Geschoss', None, boden=False, stufen=2, ao=0.10, note='Mitte im Ursprung; langer gespaltener Span mit Nagel')
def split1(a): a += splitter((-0.21, -0.01, 0), (0.21, 0.015, 0.01), 0.075, 0.030, 2101, HOLZ, (0.07, 0.20)) + splitter((-0.17, 0.018, 0.018), (0.09, 0.030, 0.022), 0.034, 0.018, 2102, DUNKEL, (0.05, 0.11)); a += spleissen(8, 0.13, 2103); a += (dr([(0, 0.055), (0.0085, 0.053), (0.0085, 0.050), (0.0028, 0.049), (0.0022, -0.040), (0, -0.052)][::-1], (9, 5, 4), 'eisen', EIS3, 0.5)).r(18, 0, 0).t(-0.10, 0.0, 0.022).r(12, 0, 0) if nah() else M()


@modell('Holzsplitter_2', 'Holzsplitter, Bohlenstück', 'Geschoss', None, boden=False, stufen=2, ao=0.10, note='Mitte im Ursprung; gebrochene Bohle mit Eisenband')
def split2(a): a += splitter((-0.15, 0, 0), (0.15, 0, 0), 0.150, 0.036, 2111, HOLZ2, (0.09, 0.11)); a += beschlag((-0.02, 0, 0), (1, 0.05, 0), 0.150, 0.038, 0.040, EIS, 0.006) if nah() else M(); a += spleissen(7, 0.10, 2113).t(0.05, 0.02, 0.02)


@modell('Holzsplitter_3', 'Holzsplitter, Bündel', 'Geschoss', None, boden=False, stufen=2, ao=0.10, note='Mitte im Ursprung; drei verkeilte Späne')
def split3(a):
    for i, (w, l, b, c) in enumerate(((0, 0.34, 0.046, HOLZ), (58, 0.27, 0.038, HOLZ2), (-47, 0.24, 0.034, DUNKEL))): r = np.radians(w); d = A(np.cos(r), np.sin(r), 0.18 * (i - 1)) * l / 2; o = A(0.01 * i, -0.008 * i, 0.017 * (i - 1)); a += splitter(o - d, o + d, b, 0.022, 2121 + i, c, (0.06, 0.12))
    a += spleissen(9, 0.11, 2125)
