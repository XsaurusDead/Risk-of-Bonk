"""Frostsiegel (ganz und gebrochen), Runenkreis, Torschlüssel, Herzkristall, Portal, Runenstein, Frostaltar und Schwebekristall."""
from frost import *
from asset import Motion
from ding import fern, nah, je
A3 = lambda *v: np.array(v, float)
RUNE, RUNE2, TOT = '#8ff6ff', '#c9a2ff', '#6b84ad'
HELLST = ('#c3d3ea', '#d2dff1', '#b3c6e2', '#dde8f6'); DUNKELST = ('#40629f', '#4a6eae', '#375792', '#567ab8')
N8 = lambda n: n / max(S.q, 1e-6)
LETTER = [[(0, -.5, 0, .5), (0, .5, .30, .22), (0, .16, .30, -.12)], [(-.22, -.5, -.22, .5), (-.22, .5, .25, .12), (.25, .12, .25, -.5)], [(-.14, -.5, -.14, .5), (-.14, .26, .22, 0), (.22, 0, -.14, -.26)], [(0, -.5, 0, .5), (-.28, .20, 0, .5), (0, .5, .28, .20)],
    [(0, -.5, 0, .5), (-.30, .5, 0, .12), (0, .12, .30, .5)], [(-.24, -.5, -.24, .5), (.24, -.5, .24, .5), (-.24, .18, .24, -.12)], [(0, -.5, 0, .5), (-.24, .20, .24, -.10)], [(-.22, .5, .20, .20), (.20, .20, -.20, -.06), (-.20, -.06, .22, -.5)],
    [(-.26, -.5, .26, .5), (.26, -.5, -.26, .5)], [(0, .5, -.25, .22), (0, .5, .25, .22), (-.25, .22, .26, -.5), (.25, .22, -.26, -.5)], [(-.16, -.5, -.16, .5), (-.16, .5, .20, .26), (.20, .26, -.16, 0), (-.16, 0, .24, -.5)], [(-.25, -.5, -.25, .5), (.25, -.5, .25, .5), (-.25, .5, .25, .08), (.25, .5, -.25, .08)]]


# ------------------------------------------------------------------ gemeinsame Formen (auch für m_siegel_gebein)
def facetten(T, c=RUNE, stoff='metall', mat='aqua', g=0.0, licht=(0.4, 0.8, 0.45), tief=0.70):
    """Einzelne ebene Dreiecke (k, 3, 3), jede Fläche mit eigenem Ton – geschliffene Runen und Steine."""
    V = np.asarray(T, float).reshape(-1, 3); fn = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); hell = np.repeat(np.clip(tief + 0.34 * (fn @ np.asarray(licht)), 0, 1.15), 3)
    m = M(V, np.repeat(fn, 3, 0), uv(stoff, V[:, 0], V[:, 1] + 1, 0.2), np.clip(np.repeat(hell[:, None], 3, 1) * lin(c), 0, 1), np.full(len(V), g), np.arange(len(V)).reshape(-1, 3)); return m if mat == 'atlas' else m.stoff(mat)


def striche(L, b, d, c=RUNE, mat='aqua', g=0.0, stoff='metall'):
    """Gemeißelte Striche (x0, y0, x1, y1) mit Grat und spitzen Enden, Vorderseite +z."""
    T = []
    for x0, y0, x1, y1 in L:
        p, q = A3(x0, y0, 0), A3(x1, y1, 0); r = (q - p) / max(1e-9, np.linalg.norm(q - p)); n = A3(-r[1], r[0], 0) * b / 2; e = r * b * 0.5; h = A3(0, 0, d); S0, S1 = p - e, q + e; a, a_, z, z_ = p + n, p - n, q + n, q - n
        T += [(S0, z_ * 0 + S1, z)] * 0 + ([(a_, z_, q + h), (a_, q + h, p + h), (z, a, p + h), (z, p + h, q + h), (S0, a_, p + h), (a, S0, p + h), (z_, S1, q + h), (S1, z, q + h)] if not fern() else [(S0 + h, z_ + h, S1 + h), (S0 + h, S1 + h, a + h)])
    return facetten(T, c, stoff, mat, g)


def rune(k, h=0.3, b=None, d=None, c=RUNE, mat='aqua', bett=True, g=0.0):
    """Runenzeichen k, Höhe h, Mitte im Ursprung; bett = dunkle Kerbe rundherum."""
    b = b or h * 0.12; d = d or h * 0.07; L = [tuple(q * h for q in s) for s in LETTER[k % 12]]; m = striche(L, b, d * 1.25, c, mat, g); return m + striche(L, b * 1.9, d * 0.35, '#2a4676', 'atlas') if bett and S.art in ('voll', 'pc') else m


def rautenstein(b, h, d=0.03, c=RUNE, mat='aqua', rahmen=GOLD, w=0.32):
    """Geschliffener Rautenstein in Goldfassung, Vorderseite +z: sparsam, mit echter Schräge."""
    o, m_, i = [np.array([[b * q, 0], [0, h * q], [-b * q, 0], [0, -h * q]]) for q in (1 + w, 1 + w * 0.55, 1.0)]; P = lambda q, z: A3(*q, z); T, G = [], []
    for k in range(4):
        j = (k + 1) % 4; G += [(P(o[k], 0), P(o[j], 0), P(m_[j], d)), (P(o[k], 0), P(m_[j], d), P(m_[k], d)), (P(m_[k], d), P(m_[j], d), P(i[j], d * 0.55)), (P(m_[k], d), P(i[j], d * 0.55), P(i[k], d * 0.55))]
        if nah(): t0, t1 = i[k] * 0.5, i[j] * 0.5; T += [(P(i[k], d * 0.55), P(i[j], d * 0.55), P(t1, d * 1.5)), (P(i[k], d * 0.55), P(t1, d * 1.5), P(t0, d * 1.5)), (P(t0, d * 1.5), P(t1, d * 1.5), P((0, 0), d * 1.7))]
        else: T += [(P(i[k], d * 0.55), P(i[j], d * 0.55), P((0, 0), d * 1.5))]
    m = facetten(G, rahmen, 'metall', 'atlas', 1.0, tief=0.74) + facetten(T, c, 'metall', mat, 0.0, tief=0.62)
    return m + sum((kugel(b * 0.15, 8, 'metall', rahmen, 1.0).t(x, y, d * 0.6) for x, y in o * 0.98), M()) if S.art == 'voll' else m


def stufe(r0, r1, y0, y1, reihen, n, seed, farben=STEIN, k=8, **q):
    """Vieleckige Stufe (k Seiten, eine zeigt nach +z) aus einzeln behauenen Quadern: Umkreis r0 unten, r1 oben, n Steine je Seite."""
    H = y1 - y0; co, si = np.cos(np.pi / k), np.sin(np.pi / k); m = M(); q = {'vor': 0.010, 'fase': 0.022, 'tiefe': 0.035, 'fuge': 0.010, **q}
    for i in range(k):
        w = TAU * i / k
        def ort(s, y, t, w=w): f = r0 + (r1 - r0) * y / H; R = f * co + t; s = s * f / r0; return np.stack([np.cos(w) * s + np.sin(w) * R, y0 + y, np.cos(w) * R - np.sin(w) * s], -1)
        m = m + steinhaut(ort, 2 * r0 * si, H, reihen, 2 * r0 * si / n * 1.02, seed * 13 + i, farben, **q)
    return m if 'behalten' in q else m + prisma([(r0 * 0.972, y0), (r1 * 0.972, y1)], k, 'stein', farben[2], 0.0, 0.4).f('#c4c8d8')   # Kern: schließt die Fugen an den Ecken


def prisma(P, k, stoff, c, g=0.0, skal=1.0):
    """Mantel mit k ebenen Seiten (dreh kann erst ab sechs): Profil (Umkreis, Höhe) von unten nach oben, eine Seite zeigt nach +z."""
    P = np.asarray(P, float); PP, NN, UU, FF, o = [], [], [], [], 0; s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for i in range(k):
        w0, w1 = TAU * (i - 0.5) / k, TAU * (i + 0.5) / k
        for j in range(len(P) - 1):
            Q = np.array([(np.sin(w) * P[q, 0], P[q, 1], np.cos(w) * P[q, 0]) for w, q in ((w0, j), (w1, j), (w1, j + 1), (w0, j + 1))]); n = np.cross(Q[1] - Q[0], Q[3] - Q[0]) + np.cross(Q[2] - Q[1], Q[3] - Q[1]); l = np.linalg.norm(n)
            if l < 1e-12: continue
            b = np.linalg.norm(Q[1] - Q[0]) / 2; PP.append(Q); NN.append(np.tile(n / l, (4, 1))); UU.append(uv(stoff, np.array([-b, b, b, -b]) + i * 0.37, s_[[j, j, j + 1, j + 1]], 0.1, skal)); FF.append(np.array([[0, 1, 2], [0, 2, 3]]) + o); o += 4
    m = M(np.concatenate(PP), np.concatenate(NN), np.concatenate(UU), None, np.full(o, g), np.concatenate(FF)); return m.f(c)


def sims(P, k=8, c='#d2dff1', stoff='eisstein', g=0.0, hart=20, skal=1.0, mat=None):
    """Vieleckiges Gesims oder Band: Profil (Umkreis, Höhe) von unten nach oben, flache Seiten, eine zeigt nach +z."""
    m = dreh(P, N8(k), stoff, c, g, hart=hart, laengs=False, skal=skal).r(0, 180 / k, 0) if k > 5 else prisma(P, k, stoff, c, g, skal); m = kanten(m) if S.art == 'voll' and stoff != 'metall' else m; return m if mat is None else m.stoff(mat)
def goldsims(r, y, h=0.05, d=0.03, k=8): return sims([(r - 0.02, y - h / 2), (r + d * 0.7, y - h / 2), (r + d, y - h * 0.25), (r + d, y + h * 0.25), (r + d * 0.7, y + h / 2), (r - 0.02, y + h / 2)] if nah() else [(r, y - h / 2), (r + d, y), (r, y + h / 2)], k, GOLD, 'metall', 1.0)


def schneering(r0, r1, y, d=0.07, seed=1, k=8, lappen=0.06, voll_=0.62, n=112, wmin=None):
    """Schnee auf einer ringförmigen Stufe (Umkreis r0 innen, r1 außen): verweht, stellenweise frei, hängt in Lappen über die Kante."""
    g = np.random.default_rng(seed); n = je(voll=n, pc=int(n * 0.36), q=max(12, int(n * 0.16)), pcf=8, qf=8); z = je(voll=8, pc=4, q=3, pcf=2, qf=2); th = np.linspace(0, TAU, n + 1); ph = g.uniform(0, TAU, 6); s_ = np.pi / k; eck = np.cos(s_) / np.cos((th + s_) % (2 * s_) - s_) if k else np.ones(n + 1)
    da = np.clip(voll_ + 0.42 * np.sin(2 * th + ph[0]) + 0.30 * np.sin(5 * th + ph[1]) + 0.14 * np.sin(11 * th + ph[2]), 0, 1); ue = 0.5 + 0.5 * np.sin(7 * th + ph[3]) * np.cos(4 * th + ph[4]); P = np.zeros((n + 1, z + 2, 3))
    for j in range(z + 2):
        t = min(1, j / z); r = r0 + (r1 - r0) * t; h = d * np.clip(1 - abs(2 * t - 1) ** 3.0, 0, 1) ** 0.5 if 0 < j < z else d * (0.75 if j == 0 else 0.30); yy = y + (h * (0.35 + 0.9 * da) + 0.012) * np.clip(da * 6, 0, 1) - 0.03 * (da < 0.05)
        if j == z: r = r1 + 0.028 * da - 0.02
        if j == z + 1: r = r1 + 0.012 * da - 0.02; yy = y - lappen * (0.1 + ue) * da - 0.01
        P[:, j] = np.stack([np.sin(th) * r * eck, yy * np.ones(n + 1), np.cos(th) * r * eck], 1)
    return schneeton(nach_oben(_netz_(P, n + 1, z + 2, TAU * r1 * 0.7, (r1 - r0) + 0.1)))


def _netz_(P, nu, nv, LU, LV):
    import frost; return frost._netz(P, nu, nv, 'schnee', LU, LV, zu=True)


def doppelkristall(r, ho, hu, seed=1, mat='eis', n=6, farbe=None, schulter=0.34):
    """An beiden Enden zugespitzter Kristall, Gürtel bei y = 0."""
    if fern(): k = dreh([(0, -hu), (r, 0), (0, ho)], N8(4), 'eis', None, hart=5, streu=0).stoff(mat); return eiston(k) if farbe is None else k.f(farbe if isinstance(farbe, str) else farbe[1])
    o = eiskristall(r, ho, seed, n, mat=mat, farbe=farbe, schulter=schulter, fuss=1.0); return o + eiskristall(r, hu, seed, n, mat=mat, farbe=farbe, schulter=schulter, fuss=1.0).mat(np.diag([1, -1, 1.0]))


def splitter(r, h, seed=1, mat='eis', n=6, c=None):
    """Kleiner Doppelkristall aus ebenen Flächen, für Stückzahl."""
    g = np.random.default_rng(seed); n = n if S.art == 'voll' else 4 if nah() else 3; a = np.arange(n) * TAU / n + g.uniform(0, 1); U, O = [np.stack([np.cos(a) * r * f, 0 * a + y, np.sin(a) * r * f], 1) for f, y in ((0.86, -0.10 * h), (1.0, 0.12 * h))]; t, b = A3(0, h / 2, 0), A3(0, -h / 2, 0); T = []
    for i in range(n):
        j = (i + 1) % n; T += [(O[j], O[i], t), (U[i], U[j], b)] + ([(U[j], U[i], O[i]), (U[j], O[i], O[j])] if nah() else [])
        if not nah(): T[-1] = (O[i], O[j], b)
    return facetten(T, c or '#bff4ff', 'eis', mat, tief=0.74)


def reif(r, h=0.09, d=0.028, seed=1, runen=12, kristalle=6, kl=0.26, seg=96, c=NAVY2, tot=False):
    """Goldener Runenreif um die Hochachse: zwei Wülste, Emailband, Runen, Krallen mit Kristallen. Liefert (fest, leuchtend)."""
    n = N8(je(voll=seg, pc=int(seg * 0.42), q=int(seg * 0.24), pcf=12, qf=10)); gc = GOLD if not tot else '#a88a54'
    if S.art == 'voll': P = [(r - d * 0.5, -h / 2), (r + d * 0.7, -h / 2), (r + d * 1.25, -h * 0.44), (r + d * 1.25, -h * 0.36), (r + d * 0.7, -h * 0.29), (r + d * 0.45, -h * 0.27), (r + d * 0.45, h * 0.27), (r + d * 0.7, h * 0.29), (r + d * 1.25, h * 0.36), (r + d * 1.25, h * 0.44), (r + d * 0.7, h / 2), (r - d * 0.5, h / 2), (r - d * 0.8, h * 0.3), (r - d * 0.8, -h * 0.3), (r - d * 0.5, -h / 2)]
    elif S.art == 'pc': P = [(r - d * 0.6, -h / 2), (r + d, -h / 2), (r + d, -h * 0.30), (r + d * 0.45, -h * 0.26), (r + d * 0.45, h * 0.26), (r + d, h * 0.30), (r + d, h / 2), (r - d * 0.6, h / 2), (r - d * 0.6, -h / 2)]
    else: P = [(r - d * 0.6, -h / 2), (r + d, -h / 2), (r + d, h / 2), (r - d * 0.6, h / 2), (r - d * 0.6, -h / 2)]
    m = dreh(P, n, 'metall', gc, 1.0, hart=32, laengs=False); L = M()
    if nah(): m = m + dreh([(r + d * (0.52 if S.art != 'q' else 1.06), -h * 0.265), (r + d * (0.52 if S.art != 'q' else 1.06), h * 0.265)], n, 'weiss', c, laengs=False)
    if nah():
        for k in range(runen): w = 360 / runen * (k + 0.5); L = L + rune(k * 5 + seed, h * 0.46, h * 0.10, h * 0.05, TOT if tot else RUNE, 'atlas' if tot else 'aqua', False).t(0, 0, r + d * (0.54 if S.art != 'q' else 1.1)).r(0, w, 0)
    for k in range(kristalle):
        w = 360 / kristalle * k; L = L + splitter(kl * 0.17, kl, seed + k, 'aqua' if not tot else 'eis').t(0, 0.0, r + d * 1.2 + kl * 0.17).r(0, w, 0)
        if nah():   # Krallen um den Kristallgürtel
            z0 = r + d * 1.2 + kl * 0.17; f = dreh([(kl * 0.185, -kl * 0.05), (kl * 0.235, 0), (kl * 0.185, kl * 0.05)], N8(je(voll=14, pc=8, q=5)), 'metall', gc, 1.0, hart=50, laengs=False)
            if S.art == 'voll': f = f + sum((rohr([(np.cos(q) * kl * 0.20, s * kl * 0.02, np.sin(q) * kl * 0.20), (np.cos(q) * kl * 0.20, s * kl * 0.16, np.sin(q) * kl * 0.20), (np.cos(q) * kl * 0.11, s * kl * 0.30, np.sin(q) * kl * 0.11)], lambda t: kl * 0.028 * (1 - 0.7 * t), 5, 'metall', gc, 1.0) for q in (0.5, 2.6, 4.7) for s in (-1, 1)), M())
            m = m + f.t(0, 0, z0).r(0, w, 0)
    if S.art == 'voll': m = m + sum((niete(h * 0.075, gc).t(0, s * h * 0.40, r + d * 1.22).r(0, 360 / 36 * k, 0) for k in range(36) for s in (-1, 1)), M())
    return m, L


def bogenstueck(m, w0, w1):
    """Ausschnitt eines Reifs zwischen zwei Winkeln (Grad ab +z nach +x)."""
    c = m.P[m.F].mean(1); w = np.degrees(np.arctan2(c[:, 0], c[:, 2])) % 360; k = (w >= w0) & (w <= w1); i, inv = np.unique(m.F[k], return_inverse=True); return M(m.P[i], m.N[i], m.U[i], m.C[i], m.G[i], inv.reshape(-1, 3), m.K[k])


def funken(a, P, h=1.0, cyc=3, r=0.022, ph=0.0, c='#c8fbff', mat='aqua'):
    """Gruppe aufsteigender Lichtsplitter (ein bewegtes Teil)."""
    if fern(): return
    P = np.asarray(P, float); a.teil(sum((splitter(r * (0.8 + 0.4 * (i % 3) / 2), r * 3.4, i + 1, mat, 4, c).t(*p) for i, p in enumerate(P)), M()), tuple(P.mean(0)), funkelt(h, cyc, ph=ph))


def anlegen(m, grund, hub=0.0):
    """Zeichen auf eine unebene Vorderfläche (+z) schmiegen."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator; s = grund.N[:, 2] > 0.35; Q = np.round(grund.P[s], 5); _, i = np.unique(Q[:, :2], axis=0, return_index=True); Q = Q[i]; z = LinearNDInterpolator(Q[:, :2], Q[:, 2])(m.P[:, :2]); f = np.isnan(z); z[f] = NearestNDInterpolator(Q[:, :2], Q[:, 2])(m.P[f, :2]) if f.any() else 0; m = m.kopie(); m.P[:, 2] += z + hub; return m


def kristallkranz(r, y, n, h, seed, neig=22, rr=0.10, k=8, mat='eis', auf=1.0, zwei=True):
    """Gewachsene Eiskristalle rund um eine Kante, nach außen geneigt, abwechselnd groß und klein."""
    g = np.random.default_rng(seed); m = M()
    for i in range(n):
        w = TAU * (i + 0.5) / n + g.uniform(-0.06, 0.06); f = (1.0 if i % 2 == 0 or not zwei else 0.62) * g.uniform(0.88, 1.1); m = m + eiskristall(rr * f, h * f, seed * 7 + i, mat=mat, schulter=0.74).mat(_kipp_(w, neig * g.uniform(0.8, 1.15))).t(np.sin(w) * r, y, np.cos(w) * r)
        if S.art == 'voll':
            for j in (-1, 1): v = w + j * rr * 1.1 / r; m = m + eiskristall(rr * f * 0.5, h * f * g.uniform(0.35, 0.55), seed * 11 + i * 3 + j, mat=mat).mat(_kipp_(v, neig * 1.4)).t(np.sin(v) * r * 1.02, y, np.cos(v) * r * 1.02)
    return m


def _kipp_(w, grad): import frost; return frost._kipp(np.pi / 2 - w, grad)


def fels(*a, **k):
    """klotz, in den Spielfassungen eine Stufe sparsamer unterteilt."""
    alt = S.art; S.art = {'voll': 'pc', 'pc': 'pcm', 'q': 'qm'}.get(alt, alt)
    try: return klotz(*a, **k)
    finally: S.art = alt


def geroell(L, seed=1, farben=STEIN, schnee=True):
    """Bruchstücke behauener Steine: L = [(x, y, z, Größe)]."""
    g = np.random.default_rng(seed); m = M()
    for i, (x, y, z, s) in enumerate(L): h = A3(s * g.uniform(0.9, 1.35), s * g.uniform(0.6, 0.85), s * g.uniform(0.75, 1.1)); c, c2 = farben[i % len(farben)], farben[(i + 1) % len(farben)]; m = m + brocken(h, seed * 17 + i, je(voll=12, pc=7), 13, 5, 0.12, (0.80, 1.0), 0.02, c, c2, stoff='eisstein', moos=SCHNEE if schnee else None, mh=0.35, unten=0.8, nmin=1 if fern() else 2, moosdick=0.10 if S.art == 'voll' else 0.0).r(0, g.uniform(0, 360), g.uniform(-9, 9)).t(x, y + h[1] * 0.72, z)
    return m


# ------------------------------------------------------------------ Sockel von Siegel, Herz- und Schwebekristall
def rundsockel(a, r=1.66, r2=1.30, y1=0.40, y2=1.00, seed=1, tot=False, schmuck=True, schnee=0.62):
    """Zweistufiger Achtecksockel aus Quadern: Goldbänder, Rautensteine und Runen in den Feldern, Schnee, Eiszapfen. Oberkante y2 + 0.12."""
    a += stufe(r, r * 0.985, 0, y1 - 0.09, 1, 2, seed, STEIN); a += sims([(r * 0.98, y1 - 0.10), (r * 1.0, y1 - 0.085), (r * 1.0, y1 - 0.03), (r * 0.965, y1), (r2 * 0.94, y1 + 0.004)], 8, HELLST[1], skal=0.7)
    a += goldsims(r2 * 1.015, y1 + 0.045, 0.075, 0.035); a += stufe(r2, r2 * 0.95, y1 + 0.08, y2, 2, 2, seed + 1, DUNKELST); a += goldsims(r2 * 0.955, y2 + 0.005, 0.045, 0.035)
    a += sims([(r2 * 0.95, y2 + 0.02), (r2 * 1.03, y2 + 0.045), (r2 * 1.03, y2 + 0.095), (r2 * 0.99, y2 + 0.12), (r2 * 0.6, y2 + 0.125), (0, y2 + 0.125)], 8, HELLST[3], skal=0.5)
    a += schneering(r2 * 1.0, r * 0.985, y1, 0.09, seed + 2, voll_=schnee); a += schneering(r2 * 0.70, r2 * 1.02, y2 + 0.12, 0.06, seed + 3, voll_=schnee - 0.12); L = M(); co = np.cos(np.pi / 8)
    if schmuck and nah():
        for i in range(8):
            z = (r2 * 0.975) * co + 0.012; y = (y1 + 0.08 + y2) / 2
            if i % 2 == 0: a += rautenstein(0.085, 0.145, 0.035, RUNE if not tot else '#4c6a98', 'aqua' if not tot else 'atlas').r(-2, 0, 0).t(0, y, z).r(0, 45 * i, 0)
            else: L = L + rune(seed + i * 5, 0.29, 0.034, 0.024, RUNE if not tot else TOT, 'aqua' if not tot else 'atlas').t(0, y, z + 0.004).r(0, 45 * i, 0)
            if S.art == 'voll':   # Eckbeschläge und Nägel auf dem Goldband
                e = 45 * i + 22.5; a += rohr([(0, y1 + 0.08, r2 * 1.0), (0, y2, r2 * 0.955)], 0.030, quer=[(-1, -0.4), (-0.6, 0.7), (0, 1.0), (0.6, 0.7), (1, -0.4)][::-1], c=HELLST[0], stoff='eisstein', up=(0, 0, 1)).r(0, e, 0) if False else quader(0.075, y2 - y1 - 0.08, 0.05, 'eisstein', 0.018, 1, HELLST[0]).r(-2.2, 0, 0).t(0, y, r2 * 0.965).r(0, e, 0); a += sum((niete(0.016, GOLD).t(x, y1 + 0.045, r2 * 1.015 * co + 0.034) for x in (-0.36, -0.12, 0.12, 0.36)), M()).r(0, 45 * i, 0)
    if S.art in ('voll', 'pc'):
        g = np.random.default_rng(seed + 9)
        for i in range(8):
            if g.random() < 0.7: w = np.radians(45 * i); t, n_ = A3(np.cos(w), 0, -np.sin(w)), A3(np.sin(w), 0, np.cos(w)); c = n_ * r2 * 1.03 * co + A3(0, y2 + 0.05, 0); l = r2 * 0.30; a += zapfenreihe(c - t * l * g.uniform(0.2, 1), c + t * l * g.uniform(0.2, 1), 7, (0.05, 0.24), 0.020, seed * 5 + i)
    return L


def kaefig(r, ho, hu, n=6, d=0.012, w0=0.0):
    """Goldener Gürtel mit Streben, die sich an einen Kristall schmiegen."""
    if fern(): return M()
    m = dreh([(r * 0.98, -d * 2.2), (r * 1.05, -d * 1.6), (r * 1.09, 0), (r * 1.05, d * 1.6), (r * 0.98, d * 2.2)], N8(je(voll=36, pc=18, q=10)), 'metall', GOLD, 1.0, hart=30, laengs=False)
    if S.art == 'q': return m
    for i in range(n):
        w = w0 + TAU * i / n; c, s = np.cos(w), np.sin(w)
        for h in (ho, -hu): m = m + rohr(spline([(c * r * 1.05, 0, s * r * 1.05), (c * r * 1.04, h * 0.22, s * r * 1.04), (c * r * 0.86, h * 0.46, s * r * 0.86), (c * r * 0.74, h * 0.52, s * r * 0.74)], je(voll=5, pc=1)), lambda t: d * (1.05 - 0.7 * t), je(voll=8, pc=5), 'metall', GOLD, 1.0)
        if S.art == 'voll': m = m + kugel(d * 1.9, 10, 'metall', GOLD, 1.0).t(c * r * 1.09, 0, s * r * 1.09)
    return m


# ------------------------------------------------------------------ Frostsiegel
YO, HO, R0, R1 = 1.12, 2.86, 0.66, 0.44


def obelisk(y0, h, r0, r1, seed, reihen=9, tot=False, **k):
    """Vierseitiger Schaft aus Quaderlagen mit hellen Eckleisten."""
    m = stufe(r0, r1, y0, y0 + h, reihen, 2, seed, DUNKELST, 4, **k); q = r1 / r0
    if nah() and 'behalten' not in k:
        for i in range(4): w = np.radians(45 + 90 * i); p = [A3(np.sin(w) * r * 0.985, y, np.cos(w) * r * 0.985) for r, y in ((r0, y0), (r1, y0 + h))]; m = m + rohr([p[0] + (p[1] - p[0]) * t for t in np.linspace(0, 1, je(voll=13, pc=2, q=2))], lambda t: 0.052 * (1 - 0.25 * t), quer=[(1, 0), (0.5, 0.75), (-0.5, 0.75), (-1, 0), (-0.5, -0.75), (0.5, -0.75)] if S.art == 'voll' else [(1, 0), (0, 1), (-1, 0), (0, -1)], stoff='eisstein', c=HELLST[1], runde=S.art == 'voll', up=(np.sin(w), 0, np.cos(w)))
    return m


@modell('Siegel', 'Frostsiegel', 'Magie', 'RF_Siegel', stufen=2, ao=0.5, note='Runenreife kreisen gegenläufig, Runen pulsieren, Spitze schwebt, Funken steigen')
def siegel(a):
    L = rundsockel(a, 1.66, 1.30, 0.40, 1.00, 11); a += obelisk(YO, HO, R0, R1, 21); neig = np.degrees(np.arctan((R0 - R1) * 0.7071 / HO)); hw = lambda y: (R0 + (R1 - R0) * (y - YO) / HO) * 0.7071
    for y, b in ((YO + 0.10, 0.17), (YO + 1.40, 0.07), (YO + HO - 0.05, 0.11)): a += goldsims(hw(y) / 0.7071 * 1.045, y, b, 0.055, 4)
    if nah():
        for f in range(4):
            for j, y in enumerate((1.62, 2.10, 2.85, 3.33)): L = L + rune(f * 4 + j, 0.36, 0.042, 0.030).r(-neig, 0, 0).t(0, y, hw(y) + 0.016).r(0, 90 * f, 0)
            a += rautenstein(0.07, 0.11, 0.03).t(0, YO + 1.40, hw(YO + 1.4) + 0.045).r(0, 90 * f, 0)
            if S.art == 'voll': a += sum((niete(0.018, GOLD).t(x, YO + 0.10 + s * 0.055, hw(YO + 0.10) + 0.052) for x in (-0.36, -0.18, 0, 0.18, 0.36) for s in (-1, 1)), M()).r(0, 90 * f, 0)
    a.teil(L, (0, 2.3, 0), pulst(0.012, 4, 0.0)) if nah() else None
    a += eiskristall(0.42, 0.62, 5, 4, schulter=0.30, fuss=1.0).r(0, 0, 0).t(0, YO + HO, 0); a += kristallkranz(0.60, YO, je(voll=9, pc=7), 0.52, 31, 26, 0.075)
    if S.art == 'voll': a += kristallkranz(0.36, YO + HO - 0.02, 6, 0.26, 33, 18, 0.045)
    for y, r, h, n, k, s, m_ in ((2.42, 1.22, 0.12, 14, 6, 3, Motion('starr', spin=1, bob=0.035, bob_c=2)), (3.42, 0.98, 0.10, 12, 4, 8, Motion('starr', spin=-2, bob=0.03, bob_c=3, ph=0.4))):
        g, l = reif(r, h, 0.026, s, n, k, 0.34); g2 = dreh([(r * 0.90, -0.010), (r * 0.905, 0.0), (r * 0.90, 0.010)], N8(je(voll=80, pc=30, q=16)), 'metall', RUNE, laengs=False).stoff('aqua') if nah() else M(); a.teil((g + l + g2).r(4 if s == 3 else -5, 0, 3).t(0, y, 0), (0, y, 0), m_)
    t = doppelkristall(0.21, 0.42, 0.34, 7, 'aqua', farbe=['#2fb4d8', '#7ff0ff', '#d8feff', '#ffffff']) + kaefig(0.21, 0.42, 0.34, 6, 0.011) + sum((splitter(0.035, 0.17, 40 + i).r(0, 0, 14).t(0.36, 0.05 * (-1) ** i, 0).r(0, 90 * i, 0) for i in range(4)), M()); a.teil(t.t(0, 4.86, 0), (0, 4.86, 0), Motion('starr', spin=2, bob=0.05, bob_c=3)); a.licht.append((0, 3.6, 0))
    funken(a, [(np.cos(w) * 0.95, 1.2 + 0.1 * (i % 3), np.sin(w) * 0.95) for i, w in enumerate(np.linspace(0, 5.6, 9))], 1.4, 2)


@modell('SiegelBruch', 'Gebrochenes Siegel', 'Magie', 'RF_SiegelBruch', stufen=2, ao=0.5, note='Schaft gespalten, Runen erloschen, letzte Funken steigen aus dem Bruch')
def siegelbruch(a):
    L = rundsockel(a, 1.66, 1.30, 0.40, 1.00, 11, tot=True); a += L; g = np.random.default_rng(41); zack = lambda s, y: y < 0.84 - 0.62 * abs(s - 0.16) ** 0.8 or y < 0.36
    a += obelisk(YO, HO, R0, R1, 21, tot=True, behalten=zack, moertel=None); a += goldsims(R0 * 1.005, YO + 0.10, 0.17, 0.045, 4)
    a += brocken((0.425, 0.42, 0.425), 42, je(voll=16, pc=9), 16, 4, 0.04, (0.90, 1.0), 0.02, DUNKELST[2], '#5f80ba', stoff='eisstein', moos=SCHNEE, mh=0.5).t(0, YO + 0.36, 0)   # Mauerkern hinter der Quaderschale
    a += fels((0.37, 0.62, 0.37), 43, je(voll=12, pc=8, q=6), DUNKELST[0], '#6f92cc', stoff='eisstein', moos=SCHNEE, mh=0.6, moosdick=0.07).t(0.02, YO + 0.55, -0.02); a += fels((0.20, 0.42, 0.22), 47, je(voll=10, pc=7, q=5), '#6f92cc', DUNKELST[1], stoff='eisstein', moos=SCHNEE, mh=0.6, moosdick=0.07).r(0, 30, 8).t(-0.09, YO + 0.98, 0.02)
    if fern(): r = R0 + (R1 - R0) * 0.82 / HO; a += dreh([(r * 1.06, 0), (r * 0.55, 0.20), (0, 0.34)], 4 / S.q, 'schnee', SCHNEE[2], hart=30, laengs=False).r(0, 45, 0).t(0, YO + 0.82, 0)   # Schnee schließt den Stumpf nach oben
    # abgebrochene Spitze lehnt am Sockel
    k = obelisk(0, 1.30, 0.55, 0.44, 23, 4, True) + goldsims(0.46, 1.26, 0.11, 0.04, 4) + eiskristall(0.42, 0.52, 5, 4, schulter=0.30, fuss=1.0).t(0, 1.30, 0) + fels((0.34, 0.16, 0.34), 49, je(voll=10, pc=6, q=5), DUNKELST[2], '#6f92cc', stoff='eisstein', tief=-2).t(0, 0.0, 0)
    if nah(): k = k + sum((rune(f * 4 + j, 0.34, 0.042, 0.028, TOT, 'atlas').t(0, 0.38 + 0.46 * j, 0.375 - 0.03 * j).r(0, 90 * f, 0) for f in range(4) for j in range(2)), M())
    a += k.r(0, 20, 0).r(0, 0, 62).r(0, -38, 0).t(1.52, 0.34, 1.02) if False else k.r(0, 12, 0).r(0, 0, 66).r(0, 28, 0).t(1.42, 0.62, 0.98); a += schneelauf([(1.05, 1.10, 1.16), (0.55, 1.33, 1.42), (0.18, 1.49, 1.60)], 0.16, 0.08, 51)
    # zerbrochene Reife
    q, l = reif(1.10, 0.12, 0.026, 3, 14, 6, 0.30, tot=True); q = q + l; a += bogenstueck(q, 128, 338).r(-5, 0, 3).t(0.02, 1.27, -0.02)   # der untere Reif liegt um den Stumpf, Stücke lehnen am Sockel
    for (w0, w1, M_, p) in ((20, 82, (0, 0, 64), (-1.50, 0.52, 0.62)), (84, 126, (78, 0, 12), (0.52, 0.52, 1.36))): m = bogenstueck(q, w0, w1); c = m.P.mean(0); a += m.t(*-c).r(*M_).t(*p)
    a += geroell([(1.62, 0, -0.45, 0.24), (1.22, 0, -1.22, 0.28), (0.30, 0, -1.72, 0.22), (-0.70, 0, -1.60, 0.26), (-1.55, 0, -0.75, 0.24), (-1.72, 0, 0.25, 0.20), (-1.35, 0, 1.22, 0.27), (-0.45, 0, 1.70, 0.21), (0.45, 0, 1.74, 0.17), (0.35, 0.40, 1.22, 0.13), (-0.90, 0.40, -0.95, 0.15), (-0.55, 1.12, 0.45, 0.13), (0.50, 1.12, 0.35, 0.11), (1.80, 0, 0.20, 0.15)][:je(voll=14, pc=14, q=12, pcf=9, qf=8)], 53, STEIN + DUNKELST)
    for i, (x, y, z, w, n_) in enumerate(((-1.25, 0.42, 0.95, 20, 70), (1.05, 0.42, -0.98, 200, 62), (-0.2, 1.14, -0.62, 80, 74), (1.66, 0.05, 0.62, 300, 80))): a += eiskristall(0.10, 0.62, 60 + i).r(n_, 0, 0).r(0, w, 0).t(x, y + 0.06, z)
    a.teil(rune(3, 0.36, 0.042, 0.030).t(0, 1.52, R0 * 0.7071 - 0.02) + rune(7, 0.30, 0.036, 0.026).t(0, 1.50, R0 * 0.7071 - 0.02).r(0, 180, 0), (0, 1.5, 0), flackert(0.05, 26)) if nah() else None
    funken(a, [(0.0, 2.0, 0.1), (0.15, 1.8, -0.1), (-0.18, 1.7, 0.05), (0.05, 1.75, 0.2)], 0.9, 3, 0.020)


# ------------------------------------------------------------------ Runenkreis
def flachring(r0, r1, h=0.022, seg=128, c=RUNE, mat='aqua'):
    n = N8(je(voll=seg, pc=int(seg * 0.44), q=int(seg * 0.25), pcf=16, qf=12)); b = (r1 - r0) * 0.28; return dreh([(r1, 0), (r1 - b, h), (r0 + b, h), (r0, 0)] if S.art in ('voll', 'pc') else [(r1, h), (r0, h)], n, 'metall', c, hart=30, laengs=False).stoff(mat)


def liegend(m): return m.r(-90, 0, 0)


@modell('Runenkreis', 'Runenkreis', 'Magie', 'RF_Runenkreis', stufen=2, ao=0.0, note='Drei Kreise aus Runen, Stern und Schneeflocke drehen gegenläufig')
def runenkreis(a):
    y = 0.052; o = flachring(2.47, 2.53) + flachring(2.02, 2.05, 0.018) + flachring(2.40, 2.42, 0.014, c=RUNE2, mat='lila'); z = je(voll=24, pc=24, q=16, pcf=0, qf=0)
    for k in range(z): o = o + liegend(rune(k * 7 + k // 5, 0.27, 0.034, 0.016, bett=False)).t(0, 0, 2.225).r(0, 360 / z * k, 0)
    if fern(): o = o + flachring(2.15, 2.28)
    if nah():
        n = je(voll=72, pc=36, q=12); o = o + sum((facetten([((-0.010, 0, 2.05), (0.010, 0, 2.05), (0, 0.012, 2.05 + (0.09 if k % 3 == 0 else 0.05)))]).r(0, 360 / n * k, 0) for k in range(n)), M())
        o = o + sum((liegend(rautenstein(0.045, 0.075, 0.014, RUNE2, 'lila', '#bfe9ff')).t(0, 0, 2.50).r(0, 45 * k + 22.5, 0) for k in range(8)), M())
    a.teil(o.t(0, y, 0), (0, y, 0), dreht(0.5)) if False else a.teil(o.t(0, y, 0), (0, y, 0), dreht(1))
    m = flachring(1.52, 1.56, 0.018) + flachring(1.90, 1.92, 0.014); R = lambda w, r: (np.sin(np.radians(w)) * r, np.cos(np.radians(w)) * r)
    m = m + liegend(striche([(*R(w, 1.88), *R(w + 120, 1.88)) for w in range(0, 360, 60)], 0.030, 0.014, RUNE))   # Sechsstern
    if nah():
        m = m + liegend(striche([(*R(w + 30, 1.50), *R(w + 90, 1.50)) for w in range(0, 360, 60)], 0.020, 0.012, RUNE2, 'lila'))
        for k in range(6): m = m + (flachring(0.155, 0.185, 0.016, 40) + liegend(rune(k * 5 + 2, 0.19, 0.026, 0.014, bett=False))).t(0, 0, 1.72).r(0, 60 * k + 30, 0)
        if S.art == 'voll': m = m + sum((flachring(0.020, 0.036, 0.014, 16).t(0, 0, 1.40).r(0, 15 * k, 0) for k in range(24)), M())
    a.teil(m.t(0, y, 0), (0, y, 0), dreht(-1))
    k = liegend(flocke(1.02, 0.020, RUNE, 0.0, 'metall', 'aqua', 0.050, 2, 0.13)) + flachring(1.10, 1.13, 0.018)
    if nah(): k = k + liegend(flocke(0.52, 0.016, RUNE2, 0.0, 'metall', 'lila', 0.07, 1, 0.2)).r(0, 30, 0).t(0, 0.004, 0) + sum((liegend(rautenstein(0.035, 0.065, 0.014, RUNE, 'aqua', '#bfe9ff')).t(0, 0, 1.21).r(0, 30 * i + 15, 0) for i in range(12)), M()) + flachring(0.30, 0.325, 0.022, 48)
    a.teil(k.t(0, y, 0), (0, y, 0), dreht(2))


# ------------------------------------------------------------------ Torschlüssel
@modell('Schluessel', 'Torschlüssel', 'Magie', 'RF_Schluessel', ao=0.06, note='Eis und Gold, Flocke in der Reide, dreht sich und schwebt')
def schluessel(a):
    y = 1.00; R = 0.168; seg = lambda n: N8(je(voll=n, pc=int(n * 0.45), q=int(n * 0.26))); m = M(); Z = lambda r, d, n=64, c=GOLD, rr=8: rohr([(np.cos(w) * r, np.sin(w) * r, 0) for w in np.linspace(0, TAU, je(voll=n, pc=int(n * 0.45), q=int(n * 0.25)) + 1)], d, je(voll=rr, pc=6, q=6), 'metall', c, 1.0, geschlossen=True)
    m += Z(R + 0.018, 0.020, 72, GOLD, 12) + Z(R - 0.010, 0.009, 60, '#fff0b8') + (Z(R + 0.018, 0.0225, 72, GOLD2, 6).s_(1, 1, 0.45) if False else M())
    if S.art != 'q':   # Kordelrand, Blattzacken und Perlen
        n = je(voll=48, pc=24); m += sum((kugel(0.0065, 7, 'metall', '#ffe9a0', 1.0).t(np.cos(w) * (R + 0.018), np.sin(w) * (R + 0.018), s * 0.0185) for w in np.linspace(0, TAU, n + 1)[:-1] for s in (-1, 1)), M()) if S.art == 'voll' else M()
        for k in range(8):
            w = np.radians(45 * k + 90)
            if k != 4: m += platte(np.array([[-0.020, 0], [0.020, 0], [0.013, 0.016], [0, 0.036], [-0.013, 0.016]]), 0.016, 0.003, 'metall', GOLD, 1.0).t(0, 0, -0.008).r(0, 0, 45 * k).t(np.cos(w) * (R + 0.030), np.sin(w) * (R + 0.030), 0) if abs(np.cos(w)) < 0.95 else M()
    fl = flocke(0.158, 0.013, '#c6f6ff', 0.0, 'eis', 'aqua', 0.075, 2, 0.2).t(0, 0, 0.001); m += fl + fl.r(0, 180, 0); m += (rautenstein(0.026, 0.040, 0.010, '#e8ffff') + rautenstein(0.026, 0.040, 0.010, '#e8ffff').r(0, 180, 0).t(0, 0, 0)).t(0, 0, 0) if S.art == 'q' else sum((rautenstein(0.028, 0.040, 0.009, '#e8ffff').t(0, 0, 0.013).r(0, w, 0) for w in (0, 180)), M())
    m = m.t(0, y, 0)
    # Schaft: gedrehtes Eis zwischen Goldmanschetten
    m += rohr([(0, t, 0) for t in np.linspace(0.44, 0.80, je(voll=34, pc=10, q=4))], 0.0215, quer=[(np.cos(w) * (1 if i % 2 == 0 else 0.74), np.sin(w) * (1 if i % 2 == 0 else 0.74)) for i, w in enumerate(np.linspace(0, TAU, 13)[:-1])] if S.art != 'q' else [(1, 0), (0, 1), (-1, 0), (0, -1)], stoff='eis', c='#9fe8ff', dreh_=1.6 if S.art != 'q' else 0).stoff('eis')
    prof = lambda y0, h, r: dreh(spline([(r * 0.62, y0), (r * 0.98, y0 + h * 0.12), (r * 0.80, y0 + h * 0.32), (r, y0 + h * 0.5), (r * 0.80, y0 + h * 0.68), (r * 0.98, y0 + h * 0.88), (r * 0.62, y0 + h)], je(voll=4, pc=1, q=1)), seg(28), 'metall', GOLD, 1.0, hart=60)
    m += prof(0.785, 0.055, 0.036) + prof(0.625, 0.030, 0.029) + prof(0.415, 0.045, 0.031) + dreh([(0.022, 0.42), (0.018, 0.405), (0, 0.39)], seg(20), 'metall', GOLD, 1.0)
    # Bart: zwei Blätter mit Runenschlitz, Eiskante
    for y0, l, h in ((0.525, 0.175, 0.052), (0.445, 0.200, 0.060)):
        F = np.array([[0.012, 0], [l * 0.52, 0], [l * 0.52, h * 0.30], [l * 0.66, h * 0.30], [l * 0.66, 0], [l - 0.012, 0], [l, h * 0.22], [l, h * 0.80], [l - 0.014, h], [0.012, h]]); m += platte(F, 0.026, 0.004, 'metall', GOLD, 1.0).t(0, y0, -0.013); m += sum((striche([(l * 0.18, h * 0.5, l * 0.44, h * 0.5), (l * 0.74, h * 0.25, l * 0.74, h * 0.78)], 0.010, 0.005).t(0, y0, 0.013).mat(np.diag([1, 1, 1.0])) if s > 0 else striche([(-l * 0.18, h * 0.5, -l * 0.44, h * 0.5), (-l * 0.74, h * 0.25, -l * 0.74, h * 0.78)], 0.010, 0.005).t(0, y0, 0.013).r(0, 180, 0) for s in (1, -1)), M())
        if S.art == 'voll': m += sum((niete(0.0045, '#fff0b8').t(l * q, y0 + h * 0.5, 0.0135) for q in (0.10, 0.90)), M())
    if S.art != 'q': m += zapfenreihe((0.03, 0.448, 0), (0.18, 0.448, 0), 5, (0.02, 0.05), 0.0055, 3)
    a.teil(m, (0, 0.80, 0), Motion('starr', spin=2, bob=0.04, bob_c=3)); a.licht.append((0, 1.0, 0))
    funken(a, [(0.14, 0.62, 0.05), (-0.12, 0.55, -0.08), (0.02, 0.5, 0.14), (-0.06, 0.7, -0.14)], 0.5, 4, 0.009)


# ------------------------------------------------------------------ Herzkristall
@modell('Herzkristall', 'Herzkristall', 'Magie', 'RF_Herzkristall', stufen=0, ao=0.5, note='Das Herz pocht, Goldreif und Splitter kreisen, Runen und Funken')
def herzkristall(a):
    a_ = rundsockel(a, 2.02, 1.58, 0.42, 1.02, 61, schnee=0.55); y = 1.14; a += goldsims(1.36, y + 0.015, 0.05, 0.04)
    a += kristallkranz(1.42, y - 0.03, 14, 0.95, 63, 24, 0.13); a += kristallkranz(0.62, y - 0.02, 7, 0.34, 65, 30, 0.07) if S.art != 'q' else M()
    # Runenring auf der Sockelplatte
    L = a_ + (flachring(1.12, 1.16, 0.018, 96) + flachring(0.76, 0.79, 0.018, 80)).t(0, y + 0.004, 0)
    for k in range(12): L = L + liegend(rune(k * 7 + 1, 0.22, 0.030, 0.016, bett=False)).t(0, y + 0.006, 0.955).r(0, 30 * k, 0)
    a.teil(L, (0, 1.0, 0), pulst(0.010, 6, 0.0))
    # Das Herz: leuchtender Kern, von Eisschilden umwachsen, dazwischen offene Spalten
    F = ['#1f9fd0', '#5fe6ff', '#c8fcff', '#ffffff']; h = doppelkristall(0.46, 1.36, 0.98, 71, 'aqua', farbe=F, schulter=0.40); g = np.random.default_rng(72); S1 = M()
    for i in range(6):
        w = TAU * i / 6 + 0.3; hh = 1.16 * g.uniform(0.80, 1.12); S1 = S1 + (doppelkristall(0.235 * g.uniform(0.9, 1.1), hh, hh * 0.78, 73 + i, 'eis', 6)).mat(_kipp_(w, 13)).t(np.sin(w) * 0.47, -0.10 + 0.10 * (i % 2), np.cos(w) * 0.47)
        if S.art != 'q': S1 = S1 + doppelkristall(0.10, 0.52, 0.40, 90 + i, 'eis').mat(_kipp_(w + 0.52, 24)).t(np.sin(w + 0.52) * 0.66, -0.16 - 0.08 * (i % 3), np.cos(w + 0.52) * 0.66)
    if S.art == 'voll':
        for i in range(26): w, q = g.uniform(0, TAU), g.uniform(-0.62, 0.55); S1 = S1 + doppelkristall(0.036, g.uniform(0.12, 0.24), 0.10, 100 + i, 'eis').mat(_kipp_(w, g.uniform(40, 85))).t(np.sin(w) * 0.60 * (1 - abs(q) * 0.5), q, np.cos(w) * 0.60 * (1 - abs(q) * 0.5))
    b = M()   # goldene Spange mit Rauten
    if S.art != 'q': b = dreh([(0.70, -0.05), (0.735, -0.04), (0.745, 0), (0.735, 0.04), (0.70, 0.05), (0.69, 0), (0.70, -0.05)], N8(je(voll=72, pc=30)), 'metall', GOLD, 1.0, hart=30, laengs=False)
    b = b + sum((rautenstein(0.13, 0.20, 0.05).t(0, 0, 0.735).r(0, 60 * i, 0) for i in range(6)), M()); a.teil((h + S1 + b).t(0, 2.56, 0), (0, 2.56, 0), Motion('starr', spin=1, smin=0.975, smax=1.035, s_c=11)); a.licht.append((0, 2.6, 0))
    g1, l1 = reif(1.50, 0.13, 0.032, 5, 18, 0, 0.3, 120); n = 9
    for i in range(n):
        w = 360 / n * i; d = splitter(0.085, 0.54, 120 + i, 'eis').t(0, 0, 0) + (dreh([(0.090, -0.05), (0.110, 0), (0.090, 0.05)], N8(je(voll=16, pc=8, q=5)), 'metall', GOLD, 1.0, hart=50, laengs=False)); g1 = g1 + d.t(0, 0, 1.66).r(0, w, 0)
        if S.art == 'voll': g1 = g1 + sum((rohr([(s * 0.05, 0.0, 1.53), (s * 0.075, 0.17, 1.60), (s * 0.02, 0.30, 1.66)], lambda t: 0.013 * (1 - 0.6 * t), 6, 'metall', GOLD, 1.0) + rohr([(s * 0.05, 0.0, 1.53), (s * 0.075, -0.17, 1.60), (s * 0.02, -0.30, 1.66)], lambda t: 0.013 * (1 - 0.6 * t), 6, 'metall', GOLD, 1.0) for s in (-1, 1)), M()).r(0, w, 0)
    a.teil((g1 + l1).r(5, 0, -4).t(0, 2.46, 0), (0, 2.46, 0), Motion('starr', spin=-1, bob=0.05, bob_c=2))
    z = je(voll=16, pc=12, q=8); a.teil(sum((splitter(0.045 + 0.02 * (i % 3), 0.20 + 0.08 * (i % 4), 140 + i, ['aqua', 'eis', 'lila'][i % 3], c=[RUNE, None, RUNE2][i % 3]).r(0, 0, 25 * (-1) ** i).t(0, 0.42 * np.sin(i * 2.4), 1.10 + 0.12 * (i % 3)).r(0, 360 / z * i, 0) for i in range(z)), M()).t(0, 3.10, 0), (0, 3.10, 0), Motion('starr', spin=2, bob=0.07, bob_c=3, ph=0.3))
    funken(a, [(np.cos(w) * 0.9, 1.3 + 0.15 * (i % 3), np.sin(w) * 0.9) for i, w in enumerate(np.linspace(0, 5.7, 12))], 2.0, 2, 0.030)


# ------------------------------------------------------------------ Schwebekristall
@modell('Schwebekristall', 'Schwebekristall', 'Magie', 'RF_Schwebekristall', stufen=0, ao=0.45, note='Großkristall schwebt über dem Sockel, Goldreif mit Zacken kreist')
def schwebekristall(a):
    L = rundsockel(a, 1.10, 0.86, 0.34, 0.92, 161, schnee=0.55); y = 1.04; a += goldsims(0.72, y + 0.012, 0.04, 0.03); a += kristallkranz(0.76, y - 0.03, 10, 0.62, 163, 20, 0.085)
    L = L + flachring(0.50, 0.53, 0.016, 72).t(0, y + 0.004, 0) + sum((liegend(rune(k * 5 + 3, 0.17, 0.024, 0.014, bett=False)).t(0, y + 0.006, 0.39).r(0, 45 * k, 0) for k in range(8)), M()); a.teil(L, (0, 0.8, 0), pulst(0.012, 5, 0.0))
    k = doppelkristall(0.40, 1.30, 1.02, 171, 'eis', schulter=0.42) + kaefig(0.405, 1.30, 1.02, 6, 0.018, 0.4) + (doppelkristall(0.13, 0.50, 0.36, 174, 'aqua').mat(_kipp_(0.6, 16)).t(0.30, 0.10, 0.36) + doppelkristall(0.10, 0.42, 0.30, 175, 'aqua').mat(_kipp_(2.9, 18)).t(0.10, -0.14, -0.42) + doppelkristall(0.11, 0.40, 0.34, 176, 'aqua').mat(_kipp_(4.6, 18)).t(-0.42, 0.05, -0.04))
    if S.art == 'voll':
        g = np.random.default_rng(177)
        for i in range(22): w, q = g.uniform(0, TAU), g.uniform(-0.7, 0.62); k = k + doppelkristall(0.028, g.uniform(0.09, 0.19), 0.08, 180 + i, 'eis').mat(_kipp_(w, g.uniform(45, 85))).t(np.sin(w) * 0.38 * (1 - abs(q) * 0.55), q, np.cos(w) * 0.38 * (1 - abs(q) * 0.55))
    if nah(): k = k + sum((rautenstein(0.055, 0.09, 0.026).t(0, 0, 0.425).r(0, 60 * i + 7, 0) for i in range(6)), M())
    a.teil(k.t(0, 2.62, 0), (0, 2.62, 0), Motion('starr', spin=1, bob=0.05, bob_c=2)); a.licht.append((0, 2.6, 0))
    g1, l1 = reif(0.78, 0.10, 0.026, 4, 12, 0, 0.3, 84)
    for i in range(6): g1 = g1 + (splitter(0.062, 0.46, 200 + i, 'atlas', 6, GOLD) if False else (facetten_gold(0.055, 0.44, i) + splitter(0.030, 0.17, 210 + i, 'aqua').t(0, 0, 0.062))).t(0, 0, 0.90).r(0, 60 * i, 0)
    a.teil((g1 + l1).r(-5, 0, 4).t(0, 2.50, 0), (0, 2.50, 0), Motion('starr', spin=-2, bob=0.03, bob_c=3)); funken(a, [(np.cos(w) * 0.55, 1.15 + 0.1 * (i % 3), np.sin(w) * 0.55) for i, w in enumerate(np.linspace(0, 5.7, 8))], 1.5, 3, 0.022)


def facetten_gold(r, h, seed=1):
    """Goldzacke: geschliffene Doppelspitze."""
    m = splitter(r, h, seed, 'atlas', 6, GOLD); m.U = uv('metall', m.P[:, 0] + m.P[:, 2], m.P[:, 1] + 1, 0.3); m.G[:] = 1.0; return m


# ------------------------------------------------------------------ Portal
@modell('Portal', 'Heimkehrportal', 'Magie', 'RF_Portal', stufen=0, ao=0.45, note='Runenring aus Eisstein, der Wirbel dreht sich in zwei Lagen, Schnee und Zapfen am Scheitel')
def portal(a):
    cy, ri, ra, t = 2.05, 1.76, 2.26, 0.27; z = 26; g = np.random.default_rng(221); P = lambda w, r, z_=0.0: A3(np.sin(w) * r, cy + np.cos(w) * r, z_)
    for i in range(z):   # Keilsteine; der oberste trägt die Flocke
        w = TAU * i / z; key = i == 0; l = np.pi * (ri + ra) / z; m = brocken((l / 2 * 1.03, (ra - ri) / 2 * (1.16 if key else g.uniform(0.96, 1.05)), t * (1.16 if key else g.uniform(0.95, 1.04))), 230 + i, je(voll=10, pc=6), 16, 3, 0.04, (0.92, 1.03), 0.016, HELLST[1] if key else DUNKELST[int(g.integers(4))], stoff='eisstein', hell=0.30)
        k = np.clip(1 + (m.P[:, 1]) / ((ri + ra) / 2), 0.6, 1.4); m.P[:, 0] *= k; a += m.r(0, 0, -np.degrees(w)).t(*P(w, (ri + ra) / 2))
    ring = lambda r, z_, d, n, c, mat='atlas', g_=1.0, q=8: rohr([P(w, r, z_) for w in np.linspace(0, TAU, je(voll=n, pc=int(n * 0.34), q=int(n * 0.22)) + 1)], d, je(voll=q, pc=4, q=4) / max(S.q, 1e-6), 'metall', c, g_, geschlossen=True).stoff(mat)
    for s in (-1, 1): a += ring(ri - 0.005, s * t * 0.86, 0.032, 120, GOLD) + (ring(ra + 0.01, s * t * 0.82, 0.026, 120, GOLD) if S.art != 'q' else M())
    m = dreh([(ri - 0.004, -t * 0.82), (ri - 0.03, -t * 0.5), (ri - 0.03, t * 0.5), (ri - 0.004, t * 0.82)], N8(je(voll=96, pc=40, q=24)), 'eisstein', HELLST[0], hart=30, laengs=False).r(90, 0, 0).t(0, cy, 0)
    if ((m.P * [1, 1, 0] - [0, cy, 0]) * m.N).sum() > 0: m.F = m.F[:, ::-1]; m.N = -m.N   # Laibung: schaut zur Mitte
    a += m
    L = M()
    for i in range(1, z):
        w = TAU * i / z
        for s in ((1, -1) if S.art != 'q' else (1,)): L = L + (rune(i * 7, 0.27, 0.034, 0.024).t(0, (ri + ra) / 2, t * 1.03).r(0, 0, -np.degrees(w)) if s > 0 else rune(i * 5, 0.27, 0.034, 0.024).t(0, (ri + ra) / 2, t * 1.03).r(0, 0, np.degrees(w)).r(0, 180, 0)).t(0, cy, 0)
    a.teil(L, (0, cy, 0), pulst(0.008, 4)); a += flocke(0.22, 0.03, GOLD).t(0, cy + (ri + ra) / 2, t * 1.16) + flocke(0.22, 0.03, GOLD).t(0, cy + (ri + ra) / 2, t * 1.16).r(0, 180, 0)
    # Schwelle und Pfeiler
    a += stufe(1.0, 0.97, 0, 0.16, 1, 5, 243, STEIN, 4).s_(2.62, 1, 0.70).t(0, -0.06, 0) if False else M()
    for s in (-1, 1):
        x = s * 2.30; T = M(); T += stufe(0.62, 0.61, -0.10, 0.14, 1, 1, 251 + s, STEIN); T += sims([(0.60, 0.13), (0.62, 0.15), (0.62, 0.19), (0.57, 0.23), (0.40, 0.24)], 8, HELLST[1]); T += goldsims(0.48, 0.27, 0.06, 0.03); T += stufe(0.45, 0.40, 0.29, 1.70, 5, 1, 253 + s, HELLST); T += goldsims(0.41, 1.71, 0.06, 0.035)
        T += sims([(0.40, 1.72), (0.47, 1.78), (0.56, 1.86), (0.56, 1.95), (0.53, 1.99), (0, 2.0)], 8, DUNKEL_ST[0], skal=0.6); T += schneering(0.12, 0.55, 1.99, 0.09, 257 + s, voll_=0.8, n=64); T += schneering(0.45, 0.61, 0.23, 0.05, 259 + s, n=64)
        for i in range(8):
            if nah() and S.art != 'q' or i in (0, 7, 1): T += rautenstein(0.050, 0.085, 0.022).t(0, 1.02, 0.425 * np.cos(np.pi / 8) + 0.006).r(0, 45 * i, 0)
        a += T.t(x, 0, 0); a += druse([(0.0, 0.0, 0.13, 1.25, 4), (0.20 * s, 0.06, 0.09, 0.85, 14), (-0.05 * s, 0.22, 0.08, 0.70, 16), (0.02, -0.24, 0.085, 0.78, 16), (0.24 * s, -0.16, 0.06, 0.48, 24), (0.18 * s, 0.24, 0.06, 0.44, 26)][:je(voll=6, pc=6, q=4)], seed=261 + s).t(x + 0.02 * s, 1.98, 0)
        a += geroell([(x + 0.32 * s * 0.6, -0.08, 0.52, 0.11), (x - 0.42 * s, -0.10, 0.50, 0.13), (x - 0.38 * s, -0.10, -0.48, 0.12)], 263 + s) if S.art != 'q' else M()
    # Schnee auf dem Scheitel, Zapfen am inneren Bogen
    a += schneelauf([P(w, ra + 0.015) for w in np.linspace(-0.86, 0.80, 11)], 0.27, 0.15, 271, 5, 0.25, 0.6)
    if S.art != 'q':
        for i in range(je(voll=26, pc=12)): w = -0.95 + 1.9 * (i + 0.5) / je(voll=26, pc=12) + g.uniform(-0.03, 0.03); a += zapfen(g.uniform(0.08, 0.34), 0.028, 280 + i).t(*(P(w, ri - 0.01, g.uniform(-0.18, 0.18))))
    # Wirbel: Spiralarme, die zur Mitte hin schmaler werden
    def arme(n, r0, r1, um, br, c, mat, z_, ph=0.0, k=1.0):
        q = je(voll=44, pc=15, q=10); u = np.linspace(0, 1, q + 1); T = M()
        for i in range(n):
            w = ph + TAU * i / n + um * TAU * u ** 0.8; r = r0 + (r1 - r0) * u; b = br * np.sin(np.pi * np.clip(u * 0.94 + 0.05, 0, 1)) ** 0.8 * (1 - 0.55 * u) + 0.004; R = np.stack([np.cos(w), np.sin(w), 0 * w], 1); X = R * r[:, None]; o = np.stack([X + R * b[:, None] / 2, X + [0, 0, 1] * (b * 0.35)[:, None], X - R * b[:, None] / 2, X - [0, 0, 1] * (b * 0.35)[:, None]], 1); V = o.reshape(-1, 3); F = []
            for s in range(4): j = np.arange(q) * 4; F += [np.stack([j + s, j + (s + 1) % 4, j + 4 + (s + 1) % 4], 1), np.stack([j + s, j + 4 + (s + 1) % 4, j + 4 + s], 1)]
            F = np.concatenate(F); N = norm(V - np.repeat(X, 4, 0)); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); um_ = (fn * N[F].sum(1)).sum(1) < 0; F[um_] = F[um_][:, ::-1]; T = T + M(V, N, uv('metall', V[:, 0], V[:, 1] + 2, 0.1), np.clip(lin(c) * (0.62 + 0.45 * np.repeat(u, 4))[:, None], 0, 1), None, F).stoff(mat)
        return T.t(0, 0, z_)
    a.teil((arme(6, 1.70, 0.10, 0.62, 0.17, '#5fdcff', 'aqua', 0.05) + arme(6, 1.70, 0.34, 0.50, 0.07, '#d6fdff', 'aqua', 0.09, 0.42) + dreh([(0, -0.16), (0.15, 0), (0, 0.16)], N8(je(voll=16, pc=8, q=6)), 'metall', '#f0ffff', hart=5).stoff('aqua')).t(0, cy, 0), (0, cy, 0), dreht(-3, (0, 0, 1)))
    a.teil((arme(5, 1.66, 0.22, 0.42, 0.15, RUNE2, 'lila', -0.07, 0.2) + sum((splitter(0.030 + 0.014 * (i % 3), 0.15 + 0.03 * (i % 4), 300 + i, ['aqua', 'lila'][i % 2], c=[RUNE, RUNE2][i % 2]).r(0, 0, i * 47).t(*(np.cos(i * 2.4) * (0.45 + 1.15 * ((i * 0.37) % 1)), np.sin(i * 2.4) * (0.45 + 1.15 * ((i * 0.37) % 1)), 0.0)) for i in range(je(voll=26, pc=18, q=9))), M())).t(0, cy, 0), (0, cy, 0), dreht(-2, (0, 0, 1))); a.licht.append((0, cy, 0))


# ------------------------------------------------------------------ Runenstein
@modell('Runenstein', 'Runenstein', 'Magie', 'RF_Runenstein', stufen=2, ao=0.5, note='Menhir mit pulsierender Rune, Schneehaube und Eiskristallen')
def runenstein(a):
    a += stufe(0.84, 0.82, 0, 0.24, 1, 1, 311, STEIN); a += sims([(0.82, 0.23), (0.84, 0.25), (0.84, 0.30), (0.80, 0.34), (0.45, 0.345)], 8, HELLST[1], skal=0.7); a += goldsims(0.70, 0.37, 0.05, 0.03); a += stufe(0.68, 0.64, 0.39, 0.60, 1, 1, 313, DUNKELST); a += sims([(0.64, 0.59), (0.67, 0.61), (0.67, 0.65), (0.62, 0.69), (0.2, 0.69)], 8, HELLST[0], skal=0.7); a += schneering(0.66, 0.83, 0.34, 0.07, 315, n=80)
    st = brocken((0.545, 1.30, 0.32), 321, 34, 13, 7, 0.14, (0.86, 1.0), 0.020, '#5a77aa', '#42598a', stoff='stein', moos=SCHNEE, mh=0.62, unten=0.55, hell=0.40, risse=0.03, moosdick=0.07, fuss='#ffffff').t(0, 1.90, 0); a += st
    roh = brocken((0.545, 1.30, 0.32), 321, 34, 13, 7, 0.14, (0.86, 1.0), 0.020).t(0, 1.90, 0); hub = je(voll=0.004, pc=0.010, q=0.03, qf=0.05); L = M(); H = M()
    L = L + anlegen(flocke(0.30, 0.030, RUNE, 0.0, 'metall', 'aqua', 0.085, 2, 0.2).t(0, 2.30, 0), roh, hub)
    if nah():
        for j, (x, y, h) in enumerate(((-0.26, 1.62, 0.27), (0, 1.62, 0.27), (0.26, 1.62, 0.27), (-0.13, 1.22, 0.24), (0.13, 1.22, 0.24))): L = L + anlegen(rune(j * 5 + 1, h, h * 0.13, 0.024, bett=False).t(x, y, 0), roh, hub); H = H + (anlegen(rune(j * 5 + 1, h, h * 0.24, 0.008, '#2c4474', 'atlas', False).t(x, y, 0), roh, hub * 0.6) if S.art == 'voll' else M())
        rk = [(-0.40, 0.95), (-0.42, 1.9), (-0.38, 2.62), (-0.18, 2.84), (0.18, 2.84), (0.38, 2.62), (0.42, 1.9), (0.40, 0.95)]; B = np.array(rk + rk[:1]); R = [(*B[i], *B[i + 1]) for i in range(8)]
        fein = [tuple(np.r_[A3(x0, y0) + (A3(x1, y1) - A3(x0, y0)) * t / n, A3(x0, y0) + (A3(x1, y1) - A3(x0, y0)) * (t + 1) / n]) for x0, y0, x1, y1 in R for n in [max(1, int(np.hypot(x1 - x0, y1 - y0) / je(voll=0.14, pc=0.22, q=0.50)))] for t in range(n)] if False else [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n, x0 + (x1 - x0) * (t + 1) / n, y0 + (y1 - y0) * (t + 1) / n) for x0, y0, x1, y1 in R for n in [max(1, int(np.hypot(x1 - x0, y1 - y0) / je(voll=0.14, pc=0.22, q=0.50)))] for t in range(n)]
        H = H + anlegen(striche(fein, 0.036, 0.026, HELLST[1], 'atlas', stoff='weiss'), roh, hub * je(voll=0.8, pc=1.2, q=0.6)); a += H
        if S.art != 'q': a += anlegen(rune(4, 0.42, 0.05, 0.03, '#2f4b80', 'atlas', False).r(0, 0, 0).t(0, 2.0, 0), roh.r(0, 180, 0), hub).r(0, 180, 0)
    a.teil(L, (0, 1.9, 0.3), pulst(0.018, 5, 0.6)); a += rundhaube(0.43, 0.10, 331, 0.05, 0.09, 40, 7, spitz=0.08, oval=0.66).t(0.0, 3.10, -0.01); a += rundhaube(0.60, 0.16, 332, 0.03, 0.03, 46, 6, wild=0.5, oval=0.92).t(0, 0.67, 0.02)
    a += druse([(0.56, 0.20, 0.085, 0.98, 6), (0.44, 0.40, 0.06, 0.52, 12), (0.66, 0.02, 0.055, 0.44, 16), (-0.56, 0.18, 0.075, 0.76, 7), (-0.62, -0.06, 0.05, 0.40, 16), (-0.42, 0.42, 0.045, 0.34, 18), (0.40, -0.40, 0.07, 0.70, 8), (-0.38, -0.42, 0.06, 0.50, 12)][:je(voll=8, pc=8, q=5, pcf=3, qf=2)], seed=333).t(0, 0.62, 0); funken(a, [(0.35, 0.9, 0.42), (-0.3, 0.8, 0.45), (0.05, 0.75, 0.50), (-0.5, 1.0, 0.2)], 1.6, 2, 0.022)


# ------------------------------------------------------------------ Frostaltar
@modell('Frostaltar', 'Frostaltar', 'Magie', 'RF_Frostaltar', stufen=0, ao=0.4, note='Eiskugel schwebt über dem Runenkreis der Goldplatte, blaue Flammen, Zapfen an der Kante')
def frostaltar(a):
    for sx in (-1, 1):
        for x in (sx * 0.78,):
            T = stufe(0.44, 0.43, 0, 0.13, 1, 1, 341 + sx, STEIN) + sims([(0.42, 0.12), (0.44, 0.14), (0.44, 0.17), (0.39, 0.21), (0.2, 0.215)], 8, HELLST[1]) + goldsims(0.33, 0.24, 0.05, 0.03) + stufe(0.31, 0.27, 0.26, 0.84, 3, 1, 343 + sx, HELLST) + goldsims(0.28, 0.85, 0.045, 0.03) + sims([(0.27, 0.86), (0.33, 0.91), (0.42, 0.97), (0.42, 1.03), (0.2, 1.04)], 8, DUNKEL_ST[1])
            if nah(): T = T + sum((rautenstein(0.040, 0.075, 0.018).t(0, 0.55, 0.292 * np.cos(np.pi / 8)).r(0, 45 * i, 0) for i in ((0, 1, 2, 3, 4, 5, 6, 7) if S.art == 'voll' else (0, 1, 7))), M())
            a += T.t(x, 0, 0); a += schneering(0.34, 0.43, 0.21, 0.04, 345 + sx, n=56).t(x, 0, 0)
    # Rückwand mit Runen zwischen den Stützen
    a += sum((steinhaut(gerade(0.0, 0, 0.02), 1.02, 0.98, 4, 0.34, 351 + k, DUNKELST, vor=0.012, fase=0.02).t(0, 0, 0.14).r(0, 180 * k, 0) for k in (0, 1)), M()); L = M()
    if nah(): L = sum((rune(k * 5 + 2, 0.34, 0.042, 0.026).t(-0.30 + 0.30 * k, 0.52, 0.158) for k in range(3)), M())
    # Platte: Quaderkranz, Goldrahmen, Goldspiegel
    b, t, y = 2.44, 1.36, 1.04
    for w, l, d in ((0, b, t), (180, b, t), (90, t, b), (270, t, b)): a += steinhaut(gerade(d / 2 - 0.02, 0, y), l - 0.03, 0.27, 1, 0.50, 361 + w, DUNKELST, vor=0.012, fase=0.026).r(0, w, 0)
    a += quader(b - 0.04, 0.04, t - 0.04, 'eisstein', 0.01, 0, DUNKELST[0]).t(0, y + 0.02, 0); gr = lambda w, h, d, yy, c, st='metall', g=1.0, f=0.012: quader(w, h, d, st, f, 0, c, g=g, bs=2, lf=True, tl=je(voll=0.12, pc=1.3)).t(0, yy, 0)
    # Goldrahmen aus vier Leisten: Ein ganzes Rechteck gälte bei der Verdeckungsprüfung als verdeckt und fiele weg
    kr = lambda w, h, d, yy, br: sum((gr(br, h, d, yy, GOLD).t(sx * (w - br) / 2, 0, 0) + gr(w - 2 * br + 0.004, h, br, yy, GOLD).t(0, 0, sx * (d - br) / 2) for sx in (-1, 1)), M())
    a += kr(b + 0.06, 0.055, t + 0.06, y + 0.29, 0.07) + gr(b - 0.02, 0.05, t - 0.02, y + 0.325, HELLST[3], 'eisstein', 0.0) + kr(b - 0.26, 0.022, t - 0.26, y + 0.352, 0.045) + gr(b - 0.32, 0.024, t - 0.32, y + 0.354, HELLST[1], 'eisstein', 0.0, 0.004); a += kr(b + 0.03, 0.035, t + 0.03, y + 0.005, 0.07)
    yt = y + 0.367
    if S.art == 'voll': a += sum((niete(0.016, '#fff0b8').t(-b / 2 + 0.09 + i * (b - 0.18) / 13, y + 0.29, t / 2 + 0.031).r(0, w, 0) for i in range(14) for w in (0, 180)), M())
    a += dreh([(0.56, yt), (0.55, yt + 0.022), (0.49, yt + 0.022), (0.48, yt)], N8(je(voll=80, pc=32, q=16)), 'metall', GOLD, 1.0, hart=30, laengs=False)
    L = L + (flachring(0.40, 0.42, 0.014, 72) + flachring(0.20, 0.215, 0.014, 56) + sum((liegend(rune(k * 7 + 2, 0.135, 0.020, 0.012, bett=False)).t(0, 0.002, 0.31).r(0, 36 * k, 0) for k in range(10)), M())).t(0, yt + 0.002, 0); a.teil(L, (0, 1.0, 0), pulst(0.010, 5, 0.0))
    a += rautenstein(0.155, 0.24, 0.07).t(0, y + 0.10, t / 2 + 0.012); a += sum((rautenstein(0.055, 0.085, 0.025).t(x, y + 0.135, t / 2 + 0.006) for x in (-0.98, -0.66, -0.36, 0.36, 0.66, 0.98)), M()) if nah() else M()
    # Schnee, Zapfen, Kristalle, Kerzenschalen mit kalter Flamme
    a += decke(0.62, 0.50, 0.07, 371, 0.03, 0.07, 16, 12).t(-0.90, yt - 0.03, -0.42) + decke(0.52, 0.42, 0.06, 372, 0.03, 0.07, 14, 10).t(0.96, yt - 0.03, -0.44) + decke(0.34, 0.26, 0.045, 373, 0.02, 0.05, 10, 8).t(1.03, yt - 0.02, 0.52)
    if S.art != 'q': a += zapfenreihe((-1.2, y, t / 2 - 0.02), (-0.25, y, t / 2 - 0.02), 15, (0.05, 0.26), 0.021, 375) + zapfenreihe((0.28, y, t / 2 - 0.02), (1.2, y, t / 2 - 0.02), 13, (0.05, 0.22), 0.020, 376) + zapfenreihe((-1.15, y, -t / 2 + 0.02), (1.15, y, -t / 2 + 0.02), 20, (0.05, 0.24), 0.020, 377)
    a += druse([(-0.98, -0.30, 0.065, 0.62, 8), (-0.84, -0.42, 0.05, 0.42, 10), (-1.08, -0.12, 0.045, 0.32, 18), (1.0, -0.36, 0.06, 0.52, 9), (0.86, -0.48, 0.042, 0.33, 12)], seed=379).t(0, yt, 0); fl = M()
    for s in (-1, 1):
        x, z = s * 0.86, 0.30; a += dreh(spline([(0, 0), (0.085, 0.0), (0.080, 0.02), (0.030, 0.04), (0.026, 0.09), (0.060, 0.12), (0.100, 0.17), (0.104, 0.185), (0.090, 0.18), (0, 0.15)], je(voll=3, pc=1, q=1)), N8(je(voll=28, pc=12, q=7)), 'metall', GOLD, 1.0, hart=50).t(x, yt, z)
        f = dreh(spline([(0, 0), (0.050, 0.05), (0.058, 0.11), (0.030, 0.21), (0, 0.32)], je(voll=5, pc=2, q=1)), N8(je(voll=16, pc=8, q=5)), 'metall', '#b8f6ff', hart=180).stoff('aqua').verlauf('#e8ffff', '#38c4f0'); fl = fl + f.t(x, yt + 0.14, z)
        if S.art == 'voll': fl = fl + sum((f.s_(0.42, 0.55, 0.42).r(0, 0, q * 16).t(x + q * 0.035, yt + 0.14, z + 0.02) for q in (-1, 1)), M())
    for s in (-1, 1): i = np.sign(fl.P[:, 0]) == s; k = i[fl.F].all(1); u, inv = np.unique(fl.F[k], return_inverse=True); a.teil(M(fl.P[u], fl.N[u], fl.U[u], fl.C[u], fl.G[u], inv.reshape(-1, 3), fl.K[k]), (s * 0.86, yt + 0.14, 0.30), flackert(0.13, 21 + 2 * s, ph=0.3 * s))
    o = doppelkristall(0.235, 0.42, 0.34, 381, 'eis', 8, schulter=0.45) + kaefig(0.24, 0.42, 0.34, 8, 0.012) + sum((splitter(0.030, 0.15, 390 + i, 'aqua').r(0, 0, 20).t(0, 0.04 * (-1) ** i, 0.36).r(0, 60 * i, 0) for i in range(6)), M()); a.teil(o.t(0, 1.97, 0), (0, 1.97, 0), Motion('starr', spin=2, bob=0.035, bob_c=3)); a.licht.append((0, 1.95, 0))
    funken(a, [(np.cos(w) * 0.34, yt + 0.04, np.sin(w) * 0.34) for w in np.linspace(0, 5.2, 6)], 0.7, 3, 0.016)
