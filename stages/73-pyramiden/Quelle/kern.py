"""Baukasten der neuen Pyramiden: geböschte Quaderflächen, Hallenwände, Decken und Böden in verschiedenen Stilen. Maße wie die bisherige kleine
Pyramide (S = 24 m): Grundkante 12, Halle bis 9,4, Wandhöhe 2,9, Durchgang 3 × 2,48, Boden der Halle 4 cm über dem Nullpunkt."""
import grund
from wueste import *
MP = grund.leihen('m_pyramiden'); GRAB = grund.leihen('m_grab'); NAT = grund.leihen('m_natur'); SCH = grund.leihen('m_schatz'); LEU = grund.leihen('m_leuchten'); STA = grund.leihen('m_statuen'); TEM = grund.leihen('m_tempel'); LAG = grund.leihen('m_lager')
from m_pyramiden import gang, als_netz, _figur, alles_behalten
from m_tempel import fahne
from wueste import _netz, _wand
S0, H0, HI, WH, TOR, TH = 24., 14.88, 9.4, 2.9, 3., 2.48; TAU = 2 * np.pi


def boesch(w0, w1, hh, reihen, feld, seed=1, tor=0.0, torh=0.0, farben=STEINE, stoff='stein', g=0.0, f=0.05, vor=0.07, mal='mauer', schaden=None):
    """Eine geböschte Seite aus versetzten Steinlagen (Vorderseite +z): halbe Breite w0 unten, w1 oben, Höhe hh. schaden(x, y) → None, 'weg' oder (Tiefe, Farbe)."""
    sl = (w0 - w1) / hh; h = w0; w = lambda y: w0 - sl * y; n = norm(A(0, sl, 1.0)[None])[0]; P3 = lambda x, y, d=0.0: A(x, y, w0 - y * sl) + n * d; r = rng(seed); rh = hh / reihen; reihe = list(range(reihen))
    if S.art not in ('voll', 'pc'):
        k = je(q=3, pcf=6, qf=6); i = 0; m = M()
        while i < len(reihe):
            a = reihe[i] * rh; j = min(len(reihe), i + (k if a >= torh - 1e-6 else max(1, int(round((torh - a) / rh))))); b = min(hh, reihe[j - 1] * rh + rh)
            for s0, s1 in ([(-1, -1), (1, 1)] if tor and a < torh - 1e-6 else [(-1, 1)]):
                xa0, xb0 = (-w(a), w(a)) if s0 != s1 else (-w(a), -tor / 2) if s0 < 0 else (tor / 2, w(a)); xa1, xb1 = (-w(b), w(b)) if s0 != s1 else (-w(b), -tor / 2) if s0 < 0 else (tor / 2, w(b)); m = m + feld4(P3(xa0, a), P3(xb0, a), P3(xb1, b), P3(xa1, b), mal if not g else stoff, farben[0], 3 * rh if not g else rh * 3, 1, g=g, streu=0.0, seed=seed + i, u0=0.37 * i)
            i = j
        return m
    V, N, U, C, Fl = [], [], [], [], []; hv = STREIFEN[stoff][3]; sk = hv / (rh * 1.03 * np.hypot(1, sl)); q = 0
    for i in reihe:
        a, b = i * rh, (i + 1) * rh; zu = tor and a < torh - 1e-6; seiten = [(-w(a), -w(b), -tor / 2, -tor / 2), (tor / 2, tor / 2, w(a), w(b))] if zu else [(-w(a), -w(b), w(a), w(b))]
        for l0, l1, r0, r1 in seiten:
            if r0 - l0 < .05: continue
            m = max(1, int(round((r0 - l0) / feld))); x = np.cumsum(np.r_[0, r.uniform(0.72, 1.28, m)]); x = x / x[-1] * (r0 - l0) + l0; x = x + ((i % 2) * 0.33 * feld if m > 2 else 0) * (np.arange(m + 1) > 0) * (np.arange(m + 1) < m); lo, hi_ = max(l0, l1), min(r0, r1); x = np.r_[l0, x[(x > lo + 0.4) & (x < hi_ - 0.4)], r0]
            for xa, xb in zip(x[:-1], x[1:]):
                xa1 = l1 if xa == l0 else xa; xb1 = r1 if xb == r0 else xb; e = vor * r.uniform(0.35, 1.0) * (1 if r.random() > 0.06 else -0.6); c = lin(farben[int(r.integers(len(farben)))]) * r.uniform(0.90, 1.08); L = [(xa, a), (xb, a), (xb1, b), (xa1, b)]; mi = np.mean(L, 0); ri = [(0.0, 0.0), (f, e)] if S.art == 'pc' else [(0.0, 0.0), (f * 0.45, e * 0.85), (f * 1.1, e)]; ko = r.integers(0, 4) if r.random() < 0.45 else -1; q_ = schaden(mi[0], mi[1]) if schaden else None
                if q_ is not None:
                    if q_ == 'weg': continue
                    e, c = q_[0] * r.uniform(.8, 1.2), lin(q_[1]) * r.uniform(.86, 1.1); ri = [(0., 0.), (f, e)]
                ke = r.uniform(1.5, 4.0); u0 = r.uniform(0, 9); lagen = []
                for ein, d in ri:
                    Q = [A(px + np.sign(mi[0] - px) * min(ein * (ke if j == ko and ein > f * 0.5 else 1), abs(xb - xa) * 0.4), py + np.sign(mi[1] - py) * ein * (0.6 * ke if j == ko and ein > f * 0.5 else 1)) for j, (px, py) in enumerate(L)]; lagen.append([(P3(*k, d), k) for k in Q])
                def flaeche4(E, nn, hell):
                    nonlocal q
                    for p, k in E: V.append(p); N.append(nn); U.append(((k[0] + u0) * sk, (k[1] - a) * sk * np.hypot(1, sl) + 0.01 * hv)); C.append(c * hell)
                    Fl.extend([(q, q + 1, q + 2), (q, q + 2, q + 3)]); q += 4
                for l_, (u_, o_) in enumerate(zip(lagen[:-1], lagen[1:])):
                    for j in range(4): E = [u_[j], u_[(j + 1) % 4], o_[(j + 1) % 4], o_[j]]; nn = np.cross(E[1][0] - E[0][0], E[2][0] - E[0][0]); nn = norm(nn[None])[0]; flaeche4(E, norm((nn * (1 - .5 * l_) + n * (.6 + .5 * l_))[None])[0], (.50 if l_ == 0 else .98) + .20 * max(0, nn[1]))
                flaeche4(lagen[-1], n, 1.0)
    U = np.array(U); return M(np.array(V), np.array(N), uv(stoff, U[:, 0] / STREIFEN[stoff][3] * hv, U[:, 1], 0.0), np.array(C), np.full(len(V), g), np.array(Fl))

def rundum(fn, tor=True):
    """fn(seite) viermal um die Achse; Seite 0 schaut nach +z (dort ist der Eingang)."""
    return sum((fn(i).r(0, i * 90, 0) for i in range(4)), M())
def auf_boeschung(m, w0, sl, y, d=0.0, x=0.0):
    """Ein nach +z schauendes Teil auf die geböschte Seite legen (Höhe y, Abstand d)."""
    n = norm(A(0, sl, 1.0)[None])[0]; p = A(x, y, w0 - y * sl) + n * d; return m.r(-np.degrees(np.arctan(sl)), 0, 0).t(*p)
def absatz(w, wi, y, stoff='sand', c=SANDF, bahn=None):
    """Waagerechte Terrasse zwischen den Quadraten w (außen) und wi (innen), schaut nach oben."""
    b = bahn or je(voll=.5, pc=1.2, q=2.4, pcf=3, qf=4); return rundum(lambda i: feld4((-w, y, w), (w, y, w), (wi, y, wi), (-wi, y, wi), stoff, c, b, je(voll=8, pc=2, q=1), seed=i))
def ringe4(L, bahn=None, nu=None):
    """Innenflächen eines quadratischen Raums aus Ringen (halbe Weite, Höhe, Stoff, Farbe, Glanz, Material) von unten nach oben; schaut nach innen und unten."""
    m = M()
    for i, ((r0, y0, *_), (r1, y1, st, c, g, mat)) in enumerate(zip(L[:-1], L[1:])):
        if abs(r0 - r1) + abs(y0 - y1) < 1e-4: continue
        for k in range(4): m = m + feld4((r0, y0, r0), (-r0, y0, r0), (-r1, y1, r1), (r1, y1, r1), st, c, bahn or je(voll=.6, pc=1.4, q=2.6), nu or je(voll=10, pc=4, q=2), g, seed=i * 4 + k).r(0, k * 90, 0).stoff(mat)
    return m
def deckel(r, y, st='stein', c=ST, g=0., mat='atlas', nu=None): return feld4((-r, y, -r), (r, y, -r), (r, y, r), (-r, y, r), st, c, je(voll=.6, pc=1.4, q=2.6), nu or je(voll=10, pc=4, q=2), g).stoff(mat)


def torfrei(tor, torh):
    def frei(x0, x1, y0, y1):
        if not tor or y0 >= torh - 0.02: return [(x0, x1, y0, y1)]
        L = []; y2 = min(y1, torh)
        if x0 < -tor / 2: L.append((x0, min(x1, -tor / 2), y0, y1))
        if x1 > tor / 2: L.append((max(x0, tor / 2), x1, y0, y1))
        if y1 > torh + 0.02 and x1 > -tor / 2 and x0 < tor / 2: L.append((max(x0, -tor / 2), min(x1, tor / 2), torh, y1))
        return L
    return frei
def kacheln(b, h, nx, ny, farben, seed=1, frei=None, fuge=.018, z=0., stoff='email', g=.35, grund_='#1c2a44', streu=.14, versatz=0.0):
    """Glasierte Kacheln auf dunklem Grund (Vorderseite +z, Unterkante 0). Jede hat ihren eigenen Ton; auf der Brille größer."""
    fr = frei or (lambda *q: [q]); r = rng(seed); nx = max(2, int(nx * je(voll=1, pc=1, q=.45, pcf=.2, qf=.15))); ny = max(1, int(round(ny * je(voll=1, pc=1, q=.5, pcf=.2, qf=.2)))); m = sum((feld4((a, c, z - .012), (d_, c, z - .012), (d_, e, z - .012), (a, e, z - .012), 'weiss', grund_, 9, 1) for a, d_, c, e in fr(-b / 2, b / 2, 0, h)), M()) if S.art in ('voll', 'pc') else M(); V, N, U, C, F = [], [], [], [], []; q = 0; k = STREIFEN[stoff][3]
    dx, dy = b / nx, h / ny
    for j in range(ny):
        for i in range(-1 if versatz else 0, nx):
            x0 = -b / 2 + (i + versatz * (j % 2)) * dx
            for a, e, c0, d in fr(max(-b / 2, x0), min(b / 2, x0 + dx), j * dy, (j + 1) * dy):
                if e - a < .04: continue
                c = lin(farben[int(r.integers(len(farben)))]) * r.uniform(1 - streu, 1 + streu); f2 = fuge / 2 if S.art in ('voll', 'pc') else 0; u0 = r.uniform(0, 9); s = min(1, k / (d - c0)) if stoff != 'mauer' else k / (d - c0); neig = r.normal(0, .05, 2) if S.art in ('voll', 'pc') else (0, 0); nn = norm(A(neig[0], neig[1], 1)[None])[0]
                ecken_ = [(a + f2, c0 + f2), (e - f2, c0 + f2), (e - f2, d - f2), (a + f2, d - f2)]
                if S.art == 'voll':
                    fa = min(.02, (e - a) * .1); inn = [(a + f2 + fa, c0 + f2 + fa), (e - f2 - fa, c0 + f2 + fa), (e - f2 - fa, d - f2 - fa), (a + f2 + fa, d - f2 - fa)]
                    for t in range(4):
                        o, p = ecken_[t], ecken_[(t + 1) % 4]; o2, p2 = inn[t], inn[(t + 1) % 4]; n2 = norm(A(*[(0, -.8), (.8, 0), (0, .8), (-.8, 0)][t], .7)[None])[0]
                        for (x, y), zz in ((o, 0), (p, 0), (p2, .012), (o2, .012)): V.append((x, y, z + zz)); N.append(n2); U.append(((x + u0) * s, (y - c0) * s)); C.append(c * 1.12)
                        F.extend([(q, q + 1, q + 2), (q, q + 2, q + 3)]); q += 4
                    ecken_ = inn
                for x, y in ecken_: V.append((x, y, z + (.012 if S.art == 'voll' else 0))); N.append(nn); U.append(((x + u0) * s, (y - c0) * s)); C.append(c)
                F.extend([(q, q + 1, q + 2), (q, q + 2, q + 3)]); q += 4
    U = np.array(U); return m + M(np.array(V, float), np.array(N, float), uv(stoff, U[:, 0], np.clip(U[:, 1], 0, k * .999), 0.0), np.clip(np.array(C), 0, 1), np.full(len(V), g), np.array(F))


def saalwand(b=2 * HI, h=WH, tor=0., torh=TH, seed=1, farben=(ST, HELLS), cm=HELLS, baender=(), kehle=None, figuren=(), fig_farben=(GOLD, CREME_, TUERKIS), rock_d=.06, kachel=None, reihen=5):
    """Hallenwand im gewählten Stil. baender = (Mitte, Höhe, Streifen, Farbe), kachel = (y0, y1, Farben, nx, ny), figuren = Folge aus figur()-Köpfen oder None."""
    frei = torfrei(tor, torh); out = quaderwand(b, h, reihen, 2.2, seed, list(farben), .10, .02, frei=frei, cm=cm, fein=.2, ab=0, grob=True); teile_ = [(0, b)] if not tor else [(s * (b / 2 + tor / 2) / 2, (b - tor) / 2) for s in (-1, 1)]
    for x, w in teile_:
        if kachel: y0, y1, fa, nx, ny = kachel; out = out + kacheln(w, y1 - y0, max(3, int(nx * w / b)), ny, fa, seed + int(x), z=.035).t(x, y0, 0)
        for y, hh, st, c in baender:
            out = out + fries(w, hh, st, c=c).t(x, y, .055)
            if nah(): out = out + sum((zier(w, .045, .06, GOLD).t(0, y + s * (hh / 2 + .015), .035) for s in (-1, 1)), M()).t(x, 0, 0)
        if figuren and nah():
            n = max(1, int(w / je(voll=2.6, pc=3.2, q=6.4)))
            for i in range(n):
                k = figuren[(i + seed) % len(figuren)]; xx = x + (i + .5 - n / 2) * w / n
                if k: ff = _figur(k, 1.55, rock_d, ('sonne', 'federn', None)[i % 3], stab=k != 'mensch', rock=fig_farben[i % len(fig_farben)]); out = out + (ff if xx < 0 else ff.sx()).t(xx, .56, .045)
    if kehle: out = out + hohlkehle(b, .40, .15, farben=kehle, blatt=je(voll=.40, pc=.7), geh=(0, 0), rundstab=nah()).t(0, h - .40, .02) if not fern() else out
    return out


def saalboden(hi=HI, n=10, farben=(HELLS, OCKER), seed=1, stoff='stein', g=0., muster_=None, y=.04, einlage=None):
    """Plattenboden; muster_(i, j, n) → Farbe. einlage(m) legt Schmuck darauf."""
    r = rng(seed); f = 2 * hi / n; V, N, U, C, F = [], [], [], [], []; k = STREIFEN[stoff][3] / (f * 1.02); q = 0
    for i in range(n):
        for j in range(n):
            x, z = -hi + (i + .5) * f, -hi + (j + .5) * f; c = lin(muster_(i, j, n) if muster_ else farben[(i + j) % len(farben)]) * r.uniform(.9, 1.07); a = f / 2; u0 = r.uniform(0, 9)
            R = [(a, y - .028, .55), (a - .028, y, 1.05)] if S.art in ('voll', 'pc') else [(a, y, 1.)]; q0 = q
            for b, yy, hell in R:
                for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): V.append((x + sx * b, yy, z + sz * b)); N.append((0, 1, 0)); U.append((u0 + sx * b * k, (b * sz + a) * k)); C.append(c * hell); q += 1
            if len(R) > 1: F += [t for s in range(4) for t in ((q0 + s, q0 + (s + 1) % 4, q0 + 4 + (s + 1) % 4), (q0 + s, q0 + 4 + (s + 1) % 4, q0 + 4 + s))]; q0 += 4
            F += [(q0, q0 + 1, q0 + 2), (q0, q0 + 2, q0 + 3)]
    U = np.array(U); m = M(np.array(V, float), np.array(N, float), uv(stoff, U[:, 0], U[:, 1], 0.), np.clip(np.array(C), 0, 1), np.full(len(V), g), np.array(F))
    return m + (einlage() if einlage and nah() else M())
def scheibe_(r, y, st, c, g=0., r0=0., n=(48, 26, 12), mat='atlas'): return dreh([(r, y), (r0, y)], seg(*n), st, c, g, laengs=False, hohl=False).stoff(mat)


def gang2(seed=1, farben=(ST, HELLS), cm=HELLS, baender=((2.03, .34, 'gold', '#ffffff'), (.25, .24, 'borte', '#ffffff')), decke=('email', '#23409c', .2), boden=ST, z0=HI, z1=13.6, stoff='stein'):
    """Gang durch die Mauer: Wände, Boden und eine Decke, die nach unten schaut."""
    L = z1 - z0; zm = (z0 + z1) / 2; m = M()
    for s in (-1, 1):
        w = quaderwand(L, TH, 4, 1.4, seed + s, list(farben), cm=cm, fein=.3, grob=True)
        for y, hh, st, c in baender: w = w + fries(L, hh, st, c=c).t(0, y, .03) + (sum((zier(L, .035, .045, GOLD).t(0, y + e * hh / 2, .02) for e in (-1, 1)), M()) if nah() else M())
        m = m + w.r(0, -s * 90, 0).t(s * TOR / 2, 0, zm)
    return m + feld4((-TOR / 2, TH, z0), (TOR / 2, TH, z0), (TOR / 2, TH, z1), (-TOR / 2, TH, z1), decke[0], decke[1], 3., 1, decke[2]) + feld4((-TOR / 2, .012, z1), (TOR / 2, .012, z1), (TOR / 2, .012, z0), (-TOR / 2, .012, z0), 'mauer', boden, 2.4, 1)


FACKELN = ((9., 4.7, -90), (9., -4.7, -90), (-4.7, -9., 0), (4.7, -9., 0), (-9., 0., 90))   # Plätze der Lichter in layout4.js
def leuchte(a, art, x, z, w, seed=1, y=1.8, c=GOLD):
    """Wandleuchte in fünf Bauarten; w = Blickrichtung der Wand."""
    g = rng(seed); t = np.radians(w); d = A(np.sin(t), 0, np.cos(t)); q = A(x, y, z); an = q - d * .40
    if art == 'lotus':
        a += rohr(spline([an - [0, .35, 0], q - d * .2 - [0, .42, 0], q - [0, .26, 0]], je(voll=5, pc=2, q=1)), .035, seg(8, 5, 3), 'metall', c, 1.) + sum((lochplatte(np.array([(-.06, 0), (.06, 0), (.085, .16), (0, .32), (-.085, .16)]), [], 0, 'email', [LAPIS, TUERKIS][i % 2], g=.4).r(-28, 0, 0).t(0, -.24, .06).r(0, i * 45, 0) for i in range(8)), M()).t(*q) + dreh([(0, -.27), (.09, -.25), (.11, -.12), (0, -.10)], seg(14, 7, 5), 'metall', c, 1., laengs=False).t(*q)
        a.teil(kugel(.105, seg(16, 9, 6), 'weiss', '#fff0b8').stoff('licht').t(*q), tuple(q), pulst(.10, 3, ph=g.random()))
    elif art == 'mond':
        L = mond2d(.34, .4, je(voll=16, pc=9, q=5)); a += rohr([an, q - d * .06], .03, seg(8, 5, 3), 'metall', c, 1.) + platte(L, .05, .008, 'metall', c, 1.).r(0, w, 0).t(*(q + d * .02)); a.teil(kugel(.10, seg(16, 9, 6), 'weiss', '#fff6da').stoff('licht').t(*(q + d * .08)), tuple(q + d * .08), pulst(.08, 2, ph=g.random()))
    elif art == 'loewe':
        a += GRAB.loewenkopf(.62, (4000, 260, 90, 30, 20)).r(0, w, 0).t(*(an + d * .06 - [0, .42, 0])) + rohr(spline([an - [0, .28, 0], q - d * .02 - [0, .36, 0], q - [0, .20, 0]], 3), .04, seg(8, 5, 3), 'metall', c, 1.) + dreh([(0, -.22), (.10, -.18), (.22, 0), (.18, .02), (0, -.05)], seg(18, 9, 6), 'metall', c, 1., laengs=False).t(*q); feuer(a, tuple(q), .16, .85, seed, glut_=False, funken=1)
    elif art == 'kristall':
        a += block(.22, .55, .10, seed, '#241c34', .02, 1).r(0, w, 0).t(*(an - [0, .1, 0])); a.teil(sum((kristall(.05 + .02 * (i == 0), .42 - .1 * i, 6, 'lila', ['#c08cff', '#8f5cff', '#e0b8ff'][i]).r(0, 0, [0, 28, -30][i]).t(0, 0, 0) for i in range(3)), M()).r(20, 0, 0).r(0, w, 0).t(*(an + d * .16 + [0, .06, 0])), tuple(an + d * .16), pulst(.05, 2, ph=g.random()))
    elif art == 'oel':
        a += LAG.haengelampe(.42, '#b98a4a').t(*(q - [0, .15, 0])) if False else rohr([an + [0, .35, 0], q + [0, .35, 0]], .025, seg(7, 4, 3), 'eiche', '#8a5a34') + rohr([q + [0, .35, 0], q + [0, .1, 0]], .008, 4, 'seil', KORDEL) + dreh([(0, -.12), (.10, -.11), (.13, -.04), (.07, .04), (.03, .10), (0, .11)], seg(14, 8, 5), 'metall', '#a87838', 1., laengs=False).t(*q); a.teil(zunge(.22, .055, seed).t(*(q + d * .1)), tuple(q + d * .1), flackert(.16, 24, ph=g.random()))


def sterne(a_, r, y, n, seed=1, gr=.16, mat='stern', c=('#ffd98a', '#ffe9b8', '#ffc968')):
    """Goldsterne an einer waagerechten Decke (halbe Weite r, Höhe y)."""
    g = rng(seed); m = M(); n = int(n * je(voll=1, pc=1, q=.45))
    for i in range(n): s = gr * g.uniform(.7, 1.3) * je(voll=1, pc=1, q=1.25); m = m + lochplatte(np.array(stern2d(5, s, s * .42)), [], 0, 'weiss', c[i % 3]).r(90, 0, 0).r(0, g.uniform(0, 90), 0).t(g.uniform(-r, r), y - .03, g.uniform(-r, r))
    return m.stoff(mat)
def sterne_schraeg(r0, y0, r1, y1, n, seed=1, gr=.16, mat='stern', c=('#ffd98a', '#ffe9b8', '#ffc968')):
    """Goldsterne auf den vier Schrägen zwischen zwei Quadraten."""
    g = rng(seed); m = M(); al = np.degrees(np.arctan2(y1 - y0, r0 - r1)); n = int(n * je(voll=1, pc=1, q=.45))
    for k in range(4):
        for i in range(n): t = g.uniform(.05, .95); r = r0 + (r1 - r0) * t; s = gr * g.uniform(.7, 1.3) * je(voll=1, pc=1, q=1.25); m = m + lochplatte(np.array(stern2d(5, s, s * .42)), [], 0, 'weiss', c[i % 3]).r(0, 180, 0).r(al - 90, 0, 0).t(g.uniform(-.92, .92) * r, y0 + (y1 - y0) * t - .03, r - .04).r(0, k * 90, 0)
    return m.stoff(mat)


def wasserfall(a, p, b, h, seed=1, aus=.25, c=('#1d7ba8', '#d8f6ff'), n=None):
    """Fallendes Wasser: stehender Schleier aus Strähnen, davor drei Lagen fallender Tropfenbahnen, unten Gischt. p = Mitte der Kante oben, fällt nach unten, Vorderseite +z."""
    g = rng(seed); n = n or je(voll=34, pc=20, q=10, pcf=5, qf=4); w = b / n; V = M()
    for i in range(n):
        x = -b / 2 + (i + .5) * w; t = np.linspace(0, 1, je(voll=12, pc=8, q=5, pcf=2, qf=2)); br = w * g.uniform(.50, .95); z0 = g.uniform(0, .10); P = np.array([[(x + s * br, -h * u ** 1.0, z0 + aus * np.sqrt(u) + .03 * np.sin(u * 9 + i)) for s in (-1, 1)] for u in t]); m = _netz(P, 'weiss', '#ffffff', .4, None, .2, (0, 0, 1)); u_ = -m.P[:, 1] / h; q = np.clip((0., .55, .15, .95, .3, .08, .7)[(i * 3 + seed) % 7] * (.55 + .45 * np.sin(u_ * 11 + i * 2.3)) + .75 * np.clip(u_ - .72, 0, 1) / .28 + .5 * np.clip(.10 - u_, 0, 1) / .10, 0, 1); m.C = lin(c[0]) * (1 - q[:, None]) + lin(c[1]) * q[:, None]; V = V + m
    a.tuch(V.stoff('aqua').t(*p), .05, 6, (0, 0, 1), p[1])
    if fern(): return
    for k in range(3):
        m = M()
        for i in range(je(voll=16, pc=8, q=4)): x = g.uniform(-.48, .48) * b; u = g.uniform(0, .9); m = m + rohr([(x, -h * u * .5, .05 + aus * np.sqrt(u * .5)), (x, -h * u * .5 - h * .16, .05 + aus * np.sqrt(u * .5 + .16))], lambda t: .028 * np.sin(np.pi * np.clip(t, .05, .95)), je(voll=6, pc=4, q=3) / S.q, 'weiss', '#f4fdff')
        a.teil(m.stoff('licht').t(*p), p, Motion('tropfen', bob=h * .28, bob_c=9, smin=.7, ph=k / 3))
    q = (p[0], p[1] - h + .06, p[2] + aus)
    for k in range(je(voll=4, pc=3, q=2)): a.teil(sum((kugel(g.uniform(.05, .11), seg(8, 5, 4), 'weiss', '#eefaff').t(g.uniform(-.5, .5) * b, g.uniform(0, .1), g.uniform(-.12, .2)) for _ in range(je(voll=9, pc=5, q=3))), M()).t(*q), q, Motion('dampf', bob=.16, bob_c=8, smax=1.6, ph=k / 4))
