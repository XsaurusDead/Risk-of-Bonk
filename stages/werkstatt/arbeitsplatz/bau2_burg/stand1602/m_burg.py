"""Schloss, Teil 1: gemeinsame Bauteile (Rundturm, Gesimse, Fenster, Schneekränze, Fahnen) und die Türme."""
from frost import *
from frost import _netz, _rahmen, _bogenlinie, _kipp

HELL_ST = ('#d3e0f2', '#c4d5ec', '#dfe9f6', '#b6cae6')                     # Gesimse, Lisenen, Gewände
NAVY_ST = ('#35589c', '#2e4d8a', '#3f66b0', '#294680')                     # Bänder aus blauem Stein
ROT, ROT2 = '#b8263c', '#7c1428'


def ringprofil(P, n=48, c=HELL_ST[0], stoff='eisstein', g=0.0, hart=35, rep=1):
    """Gesims oder Sockel: Profil (r, y) ringsum, der Streifen liegt einmal über dem ganzen Profil."""
    return dreh(P, n, stoff, c, g, hart=hart, laengs=False, band=rep)


def stein(sx, sy, sz, c=STEIN[1], f=0.02, stoff='eisstein', tl=0.3, rau=0.004, ax=None):
    """Einzelner Werkstein, Mitte im Ursprung: der Streifen passt genau über die Höhe."""
    d = sorted((sx, sy, sz)); m = quader(sx, sy, sz, stoff, f if S.art in ('voll', 'pc') else 0, ax, c, tl=tl, bs=1, streu=0.05, skal=min(1, STREIFEN[stoff][3] / d[1]) if d[1] > 1e-6 else 1); return wackel(m, rau, 5) if S.art == 'voll' and rau else m


def kasten(sx, sy, sz, c=STEIN[1], stoff='eisstein', f=0.02):
    """Leichter Werkstein: pc acht Längsflächen mit Fase, sonst glatter Quader."""
    if S.art == 'voll': return stein(sx, sy, sz, c, f, stoff)
    ax = int(np.argmax((sx, sy, sz))); d = sorted((sx, sy, sz)); sk = min(1, STREIFEN[stoff][3] / d[1])
    if S.art != 'pc': return quader(sx, sy, sz, stoff, 0, ax, c, tl=9, skal=sk)
    if ax == 0: return kantholz(sx, sy, sz, f, stoff, c, skal=sk)
    if ax == 1: return kantholz(sy, sx, sz, f, stoff, c, skal=sk).mat(np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]]))
    return kantholz(sz, sy, sx, f, stoff, c, skal=sk).mat(np.array([[0, 0, -1.0], [0, 1, 0], [1, 0, 0]]))


def goldleiste(l, h=0.05, d=0.03): return leiste(l, h, d, GOLD) if S.art == 'voll' else quader(l, h, d, 'metall', 0, 0, GOLD, g=1.0, tl=9)


def schneekranz(r, y, br=0.08, h=0.07, seed=1, n=72, lappen=0.05, wild=0.35, oval=1.0, lueckig=0.0, a0=0.0, a1=TAU):
    """Schnee auf einem runden Sims: gewölbte Wulst mit weichen Lappen an der Außenkante."""
    g = np.random.default_rng(seed); n = max(6, int(round(n * je(voll=1, pc=0.34, q=0.18, pcf=0.1, qf=0.09)))); K = je(voll=[(-1, -0.05), (-0.86, 0.5), (-0.3, 0.95), (0.3, 1.0), (0.8, 0.66), (1.04, 0.1), (0.98, -1)], pc=[(-1, 0), (-0.4, 0.95), (0.6, 0.85), (1.0, -1)], q=[(-1, 0), (0.1, 1.0), (1.0, -1)]); th = np.linspace(a0, a1, n + 1); ph = g.uniform(0, TAU, 5); k1, k2, k3 = max(2, round(r * 5)), max(3, round(r * 9)), max(5, round(r * 17)); voll_ = a1 - a0 > TAU - 1e-6
    f = lambda k, p: np.sin((k if voll_ else k) * th + p); H = 1 + wild * (0.6 * f(k1, ph[0]) + 0.4 * f(k2, ph[1])); lp = 0.55 + 0.30 * f(k2, ph[2]) + 0.25 * f(k3, ph[3]); H = H * np.clip(1 - lueckig * (0.5 + 0.6 * f(max(1, k1 // 2), ph[4])), 0.05, 2)
    P = np.stack([np.stack([np.sin(th) * (r + dr * br * (1 + 0.10 * f(k1, ph[1]))), y + (dy * h * H if dy > -0.5 else -lappen * np.clip(lp, 0.1, 1.4)), np.cos(th) * (r + dr * br * (1 + 0.10 * f(k1, ph[1]))) * oval], -1) for dr, dy in K], 1); return schneeton(nach_oben(_netz(P, n + 1, len(K), 'schnee', (a1 - a0) * r, br * 3, zu=voll_)))


def zapfenkranz(r, y, n, l=(0.12, 0.4), dick=0.035, seed=1, oval=1.0, a0=0.0, a1=TAU):
    """Eiszapfen rings unter einem Sims, in Gruppen."""
    if fern(): return M()
    g = np.random.default_rng(seed); n = max(4, int(round(n * je(voll=1, pc=0.42, q=0.2)))); out = M(); gr = je(voll=1, pc=1.25, q=1.7)
    for i in range(n): w = a0 + (a1 - a0) * (i + g.uniform(0.1, 0.9)) / n; q = np.clip(0.5 + 0.5 * np.sin(3 * w + seed) + g.uniform(-0.3, 0.35), 0, 1); L = l[0] + (l[1] - l[0]) * q; out = out + zapfen(L, dick * gr * (0.55 + 0.6 * q), int(g.integers(1e6))).t(np.sin(w) * r, y, np.cos(w) * r * oval)
    return out


def sparen(a, strahlen=20):
    """In den Spielfassungen alles streichen, was von nirgends zu sehen ist (Rückseiten der Quader, Verdecktes in den Türmen)."""
    if S.art != 'voll': a.heilen(); a.weg = a.ausmisten(strahlen)


def bfenster(w=0.5, h=1.3, seed=1, laibung=True, bank=True, stufe=1.0):
    """Schlossfenster (Fuß y = 0, Wand z = 0): Keilsteine, Goldrahmen, Maßwerk, leuchtende Scheibe, Bank mit Schnee."""
    if S.art == 'voll' and stufe < 1: m = spitzfenster(w, h, seed, 0.06, False) + gewaende(w * 1.06, h * 1.02, 0.13 * w ** 0.5, 0.11, 11, HELL_ST, seed, tl=0.9) + quader(w * 1.5, 0.08, 0.14, 'eisstein', 0.012, 0, HELL_ST[0], tl=0.9, bs=1).t(0, -0.04, 0.06) + schneelauf([(-w * 0.72, 0, 0.09), (w * 0.72, 0, 0.09)], 0.065, 0.06, seed, seg=1); return m
    if S.art == 'voll': m = spitzfenster(w, h, seed, 0.06, bank); return m + gewaende(w * 1.06, h * 1.02, 0.13 * w ** 0.5, 0.11, 11 if h / w < 2.6 else 13, HELL_ST, seed, tl=0.24 if stufe >= 1 else 0.9) if laibung else m
    if fern(): return spitzfenster(w * 1.25, h * 1.08, seed)
    if S.art == 'pc' and stufe < 1:   # wie Quest nah: Scheibe, Rahmen, Steg
        S.art = 'q'; m = spitzfenster(w, h, seed, 0.06, False); S.art = 'pc'; return m + (_rahmen(_bogenlinie(w * 1.10, h * 1.03, 0.45, 4), 0.13 * w ** 0.5, 0.075, HELL_ST[0], 'eisstein', 0.0) if laibung else M())
    m = spitzfenster(w, h, seed, 0.06, False)
    if S.art == 'pc' and laibung: m = m + _rahmen(_bogenlinie(w * 1.10, h * 1.03, 0.45, 5), 0.13 * w ** 0.5, 0.075, HELL_ST[0], 'eisstein', 0.0)
    if bank and S.art == 'pc': m = m + quader(w * 1.5, 0.08, 0.14, 'eisstein', 0, 0, HELL_ST[0]).t(0, -0.04, 0.06) + decke(w * 1.5, 0.14, 0.06, seed, 0.012, 0.03, 5, 4).t(0, 0, 0.06)
    return m


def anwand(m, R, y, grad, dz=0.0): return m.t(0, y, R + dz).r(0, grad, 0)


def konsolen(R, y, n, h=0.34, b=0.15, t=0.24, c=HELL_ST, seed=1):
    """Kragsteine rings unter dem Kranzgesims: geschwungene Volute je Stein."""
    if S.art not in ('voll', 'pc'): return M()
    g = np.random.default_rng(seed); n = n if S.art == 'voll' else max(6, int(n * 0.6)); f = np.array([(0, 0), (t * 0.18, h * 0.05), (t * 0.35, h * 0.30), (t * 0.62, h * 0.52), (t * 0.98, h * 0.70), (t, h), (0, h)]) if S.art == 'voll' else np.array([(0, 0), (t, h * 0.75), (t, h), (0, h)])
    q = platte(f, b, 0.012 if S.art == 'voll' else 0, 'eisstein', None, skal=0.8).t(0, 0, -b / 2).r(0, -90, 0); out = M()
    for i in range(n): out = out + q.f(c[int(g.integers(len(c)))]).t(0, y, R - 0.02).r(0, 360 * (i + 0.5) / n, 0)
    return out


def goldreif(r, y, h=0.07, d=0.035, n=48, c=GOLD): return goldring(r, y, h, d, n, c) if nah() else M()


def lisenen(R, y0, y1, n, b=0.17, t=0.09, versatz=0.5, seed=1, c=HELL_ST, schlicht=False):
    """Senkrechte Rippen am Turm: Schaft mit Basis und kleinem Kapitell."""
    if fern(): return M()
    H = y1 - y0; g = np.random.default_rng(seed); out = M()
    for i in range(n):
        if schlicht or S.art == 'q':   # weit weg: glatter Pfeiler, in der vollen Fassung mit Fase und Fuß
            f_ = S.art == 'voll'; q = quader(b, H, t, 'eisstein', 0.022 if f_ else 0, 1, c[int(g.integers(len(c)))], tl=1.1, bs=1, skal=1.0).t(0, (y0 + y1) / 2, R + t / 2 - 0.02) + (quader(b * 1.45, 0.18, t * 1.5, 'eisstein', 0.02, 0, HELL_ST[2], tl=9, bs=1).t(0, y0 + 0.09, R + t * 0.6) if f_ else M()); out = out + q.r(0, 360 * (i + versatz) / n, 0); continue
        q = kasten(b, H, t, c[int(g.integers(len(c)))], f=0.03).t(0, (y0 + y1) / 2, R + t / 2 - 0.02)
        if S.art == 'voll': q = q + stein(b * 1.45, 0.16, t * 1.5, HELL_ST[2], 0.02).t(0, y0 + 0.08, R + t * 0.6) + stein(b * 1.3, 0.06, t * 1.35, GOLD, 0.012, 'metall', rau=0).t(0, y0 + 0.19, R + t * 0.55) + stein(b * 1.45, 0.12, t * 1.5, HELL_ST[2], 0.02).t(0, y1 - 0.07, R + t * 0.6)
        elif S.art == 'pc': q = q + quader(b * 1.45, 0.16, t * 1.5, 'eisstein', 0, 0, HELL_ST[2]).t(0, y0 + 0.08, R + t * 0.6)
        out = out + q.r(0, 360 * (i + versatz) / n, 0)
    return out


def wandring(R, y0, y1, reihen, feld, seed, fenster=(), farben=STEIN, vor=0.035, **k):
    """Mauerring aus Quadern zwischen y0 und y1 mit ausgesparten Fenstern [(y, grad, w, h)]."""
    L = TAU * R; F = []
    for y, gr, w, h in fenster:
        for o in (-1, 0, 1): F.append(oeffnung(np.radians(gr) * R + o * L, y - y0, w * 0.98, h * 0.99, 0.45)[0])
    return steinhaut(rund(R, y0), L, y1 - y0, reihen, feld, seed, farben, kette_frei(*F) if F else None, umlauf=True, vor=vor, zelle=0.15, **k)


def rundturm(R, y1, y2, y3, dr, dy, dh, seed=1, sr=None, sh=0.72, rippen=10, fen=(), feld=0.56, reihe=0.36, dreihen=20, dspalten=44, kr=None, schnee=0.62, zapf=18, kons=20, unten=True, y0=0.0, knauf=None, n=56, fein=1.0, schlicht=False, von=None):
    """Runder Schlossturm. R Schaft, y1 mittleres Band, y2 Beginn der Auskragung, y3 Oberkante Kranz, dr/dy/dh Dach. fen = [(y, grad, w, h)].
    fein < 1: gröberes Mauerwerk in pc und q (für Bauten aus vielen Türmen)."""
    sr = sr or R * 1.20; kr = kr or dr * 0.93; ys = y0 + sh; ya = ys + (sr - R) * 1.3
    if fern():   # eine Drehfigur mit gemalten Zonen
        A = [(sr, y0), (sr, ys), (R * 1.03, ya), (R, y1 - 0.2), (R * 1.10, y1 - 0.1), (R * 1.10, y1 + 0.2), (R, y1 + 0.3), (R * 0.98, y2), (kr, (y2 + y3) / 2), (kr, dy)] if S.art == 'pcf' else [(sr, y0), (R * 1.03, ya), (R, y2), (kr, (y2 + y3) / 2), (kr, dy)]
        m = dreh(A, je(pcf=9, qf=7) / S.q, 'eisstein', None, hart=70, laengs=False, band=1); y = m.P[:, 1]; C = np.tile(lin(STEIN[1]), (len(y), 1)); C = C * 0.80; C[y < ys + 0.02] = lin(DUNKEL_ST[1]); C[y > (y2 + y3) / 2 - 0.01] = lin(NAVY_ST[0]); C[np.abs(y - y1 - 0.05) < 0.2] = lin(HELL_ST[2]); m.C = m.C * C
        for y, gr, w, h in fen[::2 if schlicht else 1]: m = m + anwand(bfenster(w, h), R, y, gr, 0.05)
        return m + kegeldach(dr, dh, seed=seed, schnee=schnee).t(0, dy, 0)
    kw = dict(schlicht=schlicht); n = n * je(voll=0.8, pc=0.62, q=0.62) if schlicht else n; rippen = int(round(rippen * je(voll=1, q=0.5))) if schlicht else rippen; gd = not (schlicht and S.art == 'q'); dspalten = dspalten * je(voll=0.75, pc=0.85, q=1) if schlicht else dspalten; dreihen = dreihen * je(voll=0.85, pc=1) if schlicht else dreihen; y0_ = max(von or -9, ya); gf = je(voll=1, pc=0.60 * fein, q=0.40 * fein); br = lambda h: max(2, h / reihe * gf); fl = feld * je(voll=1, pc=1.55 / fein ** 0.5, q=1.9); m = M()
    if unten and von is None: m = m + steinhaut(rund(sr, y0), TAU * sr, sh, max(1, 2 * gf), fl * 1.15, seed, DUNKEL_ST, umlauf=True, vor=0.05, zelle=0.17, **kw)
    if von is None: m = m + ringprofil(spline([(sr - 0.02, ys - 0.03), (sr + 0.045, ys - 0.02), (sr + 0.05, ys + 0.06), (sr * 0.985, ys + 0.11), (R * 1.07, ya - 0.05), (R * 1.05, ya + 0.02), (R * 0.97, ya + 0.05)], 2) if S.art == 'voll' else [(sr, ys - 0.02), (sr + 0.04, ys + 0.04), (R * 1.05, ya), (R * 0.97, ya + 0.04)], n, HELL_ST[1]) + schneekranz((sr + R) / 2 + 0.03, ys + 0.10, (sr - R) * 0.5, 0.07, seed + 1, 80, 0.06, lueckig=0.5)
    qs = schlicht and S.art == 'q' and S.q < 0.4   # echte Quest-Fassung an Großbauten: das Wenigste
    if qs: fl *= 1.3; reihe *= 1.35; rippen = 0; dreihen *= 0.72; dspalten *= 0.76
    if S.art != 'voll': m = m + dreh([(R - min(0.30, 0.2 * R), y0_), (R - min(0.30, 0.2 * R), y2 + 0.1)], je(pc=12, q=10) / S.q, 'eisstein', '#2c3f70', hart=60, laengs=False, band=1)   # Kern: hinter Fugen und Fensterlaibungen bleibt es dicht
    m = m + wandring(R, y0_, y1 - 0.12, br(y1 - y0_), fl, seed + 2, fen, **kw) + wandring(R * 0.985, y1 + 0.20, y2, br(y2 - y1), fl, seed + 3, fen, **kw)
    b = [(R * 0.96, y1 - 0.20), (R * 1.03, y1 - 0.19), (R * 1.05, y1 - 0.12), (R * 1.105, y1 - 0.05), (R * 1.115, y1 + 0.12), (R * 1.07, y1 + 0.18), (R * 0.96, y1 + 0.24)]; m = m + ringprofil(b if S.art == 'voll' else [b[0], b[3], b[4], b[6]], n, HELL_ST[2]) + (goldreif(R * 1.11, y1 + 0.035, 0.075, 0.03, n) + schneekranz(R * 1.055, y1 + 0.17, R * 0.07, 0.055, seed + 4, 48 if schlicht else 80, 0.07, lueckig=0.35) if gd else M())
    if S.art == 'voll':
        k = max(8, rippen); m = m + sum(raute(0.05, 0.085, d=0.018).t(0, y1 + 0.035, R * 1.11 + 0.032).r(0, 360 * i / k, 0) for i in range(k)) if False else m
    m = m + lisenen(R, y0_, y1 - 0.14, rippen, 0.17 * (R / 1.4) ** 0.5, 0.10, 0.5, seed, **kw) + lisenen(R * 0.985, y1 + 0.2, y2 + 0.02, rippen, 0.15 * (R / 1.4) ** 0.5, 0.09, 0.5, seed + 1, **kw)
    # Auskragung: Kragsteine, blauer Steinring, Goldreifen
    ym = y2 + (y3 - y2) * 0.42; m = m + konsolen(R * 0.985, ym - 0.34, kons, 0.34, 0.15, kr - R + 0.04, seed=seed) + ringprofil([(R * 0.95, y2 - 0.02), (R * 1.0, y2), (kr, ym), (kr, ym + 0.02)] if S.art != 'voll' else spline([(R * 0.95, y2 - 0.03), (R * 1.02, y2 - 0.02), (R * 1.03, y2 + 0.05), (R * 1.0, y2 + 0.10), ((R + kr) / 2 - 0.02, (y2 + ym) / 2 + 0.05), (kr - 0.01, ym - 0.02), (kr, ym + 0.02)], 3), n, STEIN[0])
    if S.art != 'q': m = m + steinhaut(rund(kr - 0.02, ym), TAU * kr, y3 - ym, max(1, 1.6 * gf * 1.4), fl * 1.05, seed + 5, NAVY_ST, umlauf=True, vor=0.03, zelle=0.17, **kw)
    else: m = m + ringprofil([(kr, ym), (kr, y3)], n, NAVY_ST[0])
    m = m + ringprofil([(kr - 0.05, y3 - 0.05), (kr + 0.03, y3 - 0.04), (kr + 0.07, y3 + 0.03), (kr + 0.07, y3 + 0.12), (kr - 0.03, y3 + 0.16), (kr - 0.08, dy + 0.05)] if S.art == 'voll' else [(kr - 0.02, y3 - 0.04), (kr + 0.06, y3 + 0.03), (kr + 0.06, y3 + 0.12), (kr - 0.06, dy + 0.05)], n, HELL_ST[0]) + (goldreif(kr + 0.01, ym + 0.03, 0.08, 0.035, n) if gd else M()) + goldreif(kr + 0.055, y3 + 0.07, 0.06, 0.03, n)
    def fe(w, h, k):
        if not qs: return bfenster(w, h, k, stufe=0.5 if schlicht else 1)
        S.art = 'qf'; f = bfenster(w, h); S.art = 'q'; return f.t(0, 0, 0.05)
    if qs: zapf = 0
    for y, gr, w, h in fen: m = m + anwand(fe(w, h, seed + int(gr % 360)), R if y < y1 else R * 0.985, y, gr, -0.01 if S.art == 'voll' else 0.0)
    return m + (zapfenkranz(kr + 0.03, y3 - 0.03, zapf, (0.15, 0.62), 0.045, seed + 6) if zapf else M()) + kegeldach(dr, dh, dreihen * je(voll=1, pc=0.62 * max(fein, 0.8), q=0.70), dspalten * je(voll=1, pc=0.66 * max(fein, 0.8), q=0.66), seed, schnee=schnee, spitze=knauf, rund_=je(voll=0.8, pc=0.75, q=0.85) if schlicht else 1.0).t(0, dy, 0)


def leichter(q, fn, *a, **k):
    """Bauteil in der PC-Fassung nach dem Schnitt der Quest-Fassung bauen (q = Feinheit der Rundungen): für Türme an Großbauten."""
    if S.art != 'pc': return fn(*a, **k)
    alt = S.q; S.art, S.q = 'q', q
    try: return fn(*a, **k)
    finally: S.art, S.q = 'pc', alt


def fahne(l=2.0, h=0.95, seed=1, c=ROT, wappen=True):
    """Wehende Fahne an der Stange (Stange bei x = 0, Oberkante y = 0): Wellen, Goldsaum, Schneeflocke, Schwalbenschwanz."""
    nx, ny = je(voll=34, pc=12, q=7, pcf=3, qf=2), je(voll=12, pc=4, q=2, pcf=1, qf=1); z = lambda x, y: 0.10 * (x / l) ** 0.8 * np.sin(x * 4.6 + 0.8 * y + seed) * l * 0.5 + 0.02 * np.sin(x * 9 + y * 4)
    def fn(u, v): y = -h * v * (1 - 0.10 * u); x = l * u * (1 - 0.20 * (1 - np.abs(2 * v - 1)) * u ** 3); return np.stack([x, y - 0.10 * u ** 2 * h, z(x, y)], -1)
    def col(u, v): s = ((v < 0.10) | (v > 0.90) | (u > 0.95)) & (ny > 3); C = np.where(s[..., None], lin(GOLD), np.where((np.abs(v - 0.5) < 0.24)[..., None], lin(c), lin(ROT2))); return C * (0.86 + 0.22 * np.cos(u * l * 4.6 + 0.9))[..., None]
    m = flaeche(fn, nx / max(S.q, 1e-6), ny / max(S.q, 1e-6), 'samt', None, dick=0.014 if S.art == 'voll' else 0, beid=True, col=col, minu=nx, minv=ny, skal=min(1, STREIFEN['samt'][3] / (h / ny)))
    if wappen and S.art == 'voll':
        for s in (1, -1): f = flocke(h * 0.23, 0.012, '#fff2cc', 0.8, aeste=1 if S.art == 'pc' else 2); f = f if s > 0 else f.r(0, 180, 0); f = f.t(l * 0.42, -h * 0.5, 0.018 * s); f.P[:, 2] += z(f.P[:, 0], f.P[:, 1]); m = m + f
    return m


def stange(h, r=0.035, y=0.0):
    return rohr([(0, y, 0), (0, y + h, 0)], r, 10, 'metall', GOLD, 1.0) + (kugel(r * 2.0, 12, 'metall', GOLD, 1.0).t(0, y + h, 0) if nah() else M())


@modell('Turm', 'Spitzturm', 'Schloss', 'RF_Turm', stufen=2, ao=0.5, note='Rundturm aus behauenen Eissteinen, Lisenen, Goldbänder, Ziegeldach mit Schnee; die Fahne weht')
def turm_(a):
    fen = [(4.05, g, 0.44, 1.42) for g in (0, 72, 144, 216, 288)] + [(7.45, g, 0.46, 1.55) for g in (0, 72, 144, 216, 288)]
    a += rundturm(1.40, 6.72, 9.45, 10.55, 1.86, 10.92, 4.25, 2, 1.68, 0.70, 10, fen, knauf=0.14); a += stange(1.62, 0.032, 15.72)
    a.teil(fahne(2.02, 0.98, 1).t(0.04, 17.30, 0), (0, 16.8, 0), pendelt(11, 5, (0, 1, 0))); sparen(a)


@modell('Mauerturm', 'Mauerturm', 'Schloss', 'RF_Mauerturm', stufen=2, ao=0.6, note='Wehrturm mit fünf Erkerfenstern unter eigenen Dächlein')
def mauerturm(a):
    fen = [(3.30, g, 0.62, 1.42) for g in (0, 72, 144, 216, 288)]; a += rundturm(1.98, 5.55, 8.05, 8.85, 2.56, 9.12, 3.42, 7, 2.34, 0.64, 10, fen, feld=0.62, reihe=0.38, dreihen=19, dspalten=58, kr=2.36, zapf=26, kons=26, knauf=0.19)
    for i in range(5):   # Erker
        e = M(); b, h = 0.92, 1.42; y = 6.02
        if not fern():
            for s in (-1, 1): e = e + kasten(0.13, h, 0.34, HELL_ST[i % 4]).t(s * b / 2, y + h / 2, 0.12)
            e = e + kasten(b + 0.24, 0.14, 0.46, HELL_ST[2]).t(0, y - 0.05, 0.14) + kasten(b + 0.24, 0.12, 0.46, NAVY_ST[0]).t(0, y + h + 0.04, 0.14) + bfenster(0.62, 1.18, i, False, False).t(0, y + 0.10, 0.20)
            if S.art != 'q': e = e + goldleiste(b + 0.26, 0.05, 0.03).t(0, y + h + 0.04, 0.375) + quader(b, h, 0.06, 'eisstein', 0, 1, NAVY_ST[2], skal=0.27, tl=9).t(0, y + h / 2, 0.15) + sum((kasten(0.14, 0.26, 0.20, HELL_ST[1]).t(s * 0.33, y - 0.24, 0.08) for s in (-1, 1)), M()) + decke(b + 0.26, 0.2, 0.06, i, 0.01, 0.05, 9, 3).t(0, y + 0.02, 0.29)
            if S.art == 'voll': e = e + zapfenreihe((-b / 2, y - 0.12, 0.35), (b / 2, y - 0.12, 0.35), 9, (0.06, 0.26), 0.022, i)
        d = kegeldach(0.60, 0.78, je(voll=8, pc=4, q=5), je(voll=22, pc=12, q=12), 40 + i, schnee=0.55, zapfen_=False, spitze=0.05, knauf=S.art == 'voll', kante=S.art != 'q', rund_=0.6) if nah() else M(); a += (e + d.s_(1, 1, 0.62).t(0, y + h + 0.10, 0.06)).t(0, 0, 1.96).r(0, 72 * i, 0)
    sparen(a)


@modell('Tuermchen', 'Ecktürmchen', 'Schloss', 'RF_Tuermchen', stufen=2, ao=0.3, note='Kleiner Turm auf der Mauerkrone')
def tuermchen(a):
    fen = [(3.12, g, 0.26, 0.78) for g in (0, 90, 180, 270)]
    a += rundturm(0.545, 2.82, 4.05, 4.42, 0.75, 4.55, 1.40, 31, 0.68, 0.32, 8, fen, feld=0.30, reihe=0.23, dreihen=12, dspalten=26, kr=0.68, zapf=14, kons=12, knauf=0.055, n=36, fein=0.8); sparen(a)
