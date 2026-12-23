"""Lebensbalken: großer Boss-Balken mit Drachenhörnern und Phasenring, Miniboss-Balken in Silber, kleiner Balken über Gegnern, Zeigerstern. Maß in Metern."""
from schmiede import *


def liegend(s, x0, x1, r, n, m=2, z=0.0, y=0.0):
    """Halbe Glasröhre von x0 nach x1; p = Lage längs, q = 192/255: waagrecht."""
    w = np.linspace(-.12, np.pi + .12, n + 1); xs = np.linspace(0, 1, m); P = np.array([[x0 + (x1 - x0) * t, y + np.cos(q) * r, z + np.sin(q) * r * .8] for t in xs for q in w]); N = np.array([[0, np.cos(q), np.sin(q)] for t in xs for q in w]); F = bau._gitter(m, n + 1)
    if np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]) @ N[F[0, 0]] < 0: F = F[:, ::-1]
    s.dazu(M(P, N, None, np.ones((len(P), 3)), np.ones(len(P)), F), art=FLUESS, p=np.repeat(xs, n + 1), q=192.4 / 255, starr=True)
def manschette(x, r, b, farbe=G1, n=None):
    """Goldring um die Röhre."""
    k = dreh([(r * .98, -b), (r * 1.10, -b * .8), (r * 1.18, -b * .35), (r * 1.13, 0), (r * 1.18, b * .35), (r * 1.10, b * .8), (r * .98, b)] if L.stufe != 'q' else [(r * .98, -b), (r * 1.17, 0), (r * .98, b)], n or je(36, 26, 12), c=farbe, g=.75).r(0, 0, 90); k.P[:, 2] *= .8; return k.t(x, 0, 0)
def horn(pts, r, farbe, g=.55, n=7):
    p = spline(pts, je(n + 2, n, 3)); m = rohr(p, lambda t: r * (1 - t) ** .8 * (1 + .10 * np.sin(t * 46) * (1 - t)) + .002, je(16, 11, 6), c='#ffffff', g=g); y = np.linalg.norm(m.P - p[0], axis=1); y /= y.max(); m.C = mix(farbe[0], farbe[1], np.clip(y * 1.25 - .1, 0, 1)); return m


def baue_bossbalken():
    s = Stueck('Bossbalken', 'Lebensbalken für Bosse', 1.0, .10, art='boss'); LA, r = 1.5, .108; liegend(s, -LA, LA, r, je(22, 16, 8), je(9, 5, 2))
    # hintere Schale und Leisten
    k = M(); n = je(24, 16, 8)
    for y in (1, -1): k += rohr([(-LA, y * r * 1.06, -.02), (0, y * r * 1.06, -.02), (LA, y * r * 1.06, -.02)], .018, je(10, 8, 5), c=G1, g=.7) + rohr([(-LA, y * r * 1.26, -.03), (0, y * r * 1.26, -.03), (LA, y * r * 1.26, -.03)], .010, je(8, 6, 4), c=G3, g=.8)
    s.dazu(k, art=GOLD, w=.7); s.dazu(quader(2 * LA, 2.4 * r, .02, f=0, c=TIEF, g=.9).t(0, 0, -.09), art=EMAIL, starr=True)
    for i in range(je(25, 25, 11)):   # Zähnung an den Leisten
        x = -LA + .12 + (2 * LA - .24) * i / (je(25, 25, 11) - 1)
        if abs(x) < .14: continue
        for y in (1, -1): s.dazu(platte([[-.022, 0], [.022, 0], [.0, .034 if i % 2 else .050]], .012, .003, c=G3, g=.8, unten=False, woelb=.004).s_(1, y, 1).t(x, y * r * 1.30, -.032), art=GOLD, w=.6)
    for x in (-.75, .75): s.dazu(manschette(x, r, .030), art=GOLD, w=.9); fassung_stein(s, .020, '#ffcf6a', x, 0, r * .8 + .016, p=.3 + x * .2, n=je(8, 8, 6), krallen=4)
    # Phasenring in der Mitte: der Strich bei halbem Leben, mit großem Stein
    t = s.teil('Strich', (0, 0, 0), []); m = manschette(0, r, .034) + manschette(-.050, r * 1.03, .014, G3) + manschette(.050, r * 1.03, .014, G3)
    for y in (1, -1):
        m += platte([[-.062, 0], [.062, 0], [.030, .070], [0, .150], [-.030, .070]], .030, .008, c=G1, g=.7, unten=True, woelb=.010).s_(1, y, 1).t(0, y * r * 1.12, -.030)
        for v in (1, -1): m += blatt(.105, .028, zack=je(5, 4, 2), dick=.006).r(0, 0, -v * 52).t(v * .036, 0, 0).s_(1, y, 1).t(0, y * r * 1.20, -.020)
    s.dazu(m, t, GOLD, w=1.4); s.dazu(schliff(.052, '#ffffff', je(12, 10, 8), .042).s_(.80, 1.75, 1).t(0, 0, r * .8 + .012), t, KRISTALL, p=.5, q=1.0, w=3); a = np.linspace(0, TAU, je(33, 23, 13)); s.dazu(rohr(np.stack([np.cos(a) * .046, np.sin(a) * .098, 0 * a + r * .8 + .010], 1), .0085, je(8, 6, 4), geschlossen=True, c=G3, g=.8), t, GOLD, w=1.2)
    for y in (1, -1): s.dazu(schliff(.024, '#ffffff', 6, .018).t(0, y * (r * 1.12 + .066), .012), t, KRISTALL, p=.8, q=1.0, w=2)
    s.dazu(scheinkarte(.30, '#604018').t(0, 0, r + .05), t, SCHEIN, p=.4, starr=True)
    # Enden: Drachenhörner, Klauen und Stein
    for v in (1, -1):
        q = M(); q += dreh([(r * .9, 0), (r * 1.32, .010), (r * 1.42, .045), (r * 1.30, .080), (r * 1.44, .110), (r * 1.20, .165), (r * .82, .200), (r * .60, .245), (0, .262)], je(36, 26, 12), c=G1, g=.7).r(0, 0, -90); q.P[:, 2] *= .85; s.dazu(q.s_(v, 1, 1).t(v * LA, 0, 0), art=GOLD, w=1.1)
        h = horn([(.05, .10, 0), (.12, .24, -.01), (.26, .34, -.01), (.44, .36, .01), (.58, .46, .03), (.60, .60, .05)], .050, ('#3a1c14', '#f0dcb0')) + horn([(.08, -.10, 0), (.14, -.20, 0), (.26, -.27, 0), (.38, -.26, .02), (.46, -.32, .04)], .036, ('#3a1c14', '#f0dcb0')) + horn([(.20, .06, 0), (.32, .12, .01), (.44, .13, .02), (.52, .20, .04)], .026, ('#3a1c14', '#f0dcb0')); s.dazu(h.s_(v, 1, 1).t(v * LA, 0, 0), art=LEDER, w=1.0)
        z = M()
        for x_, y_, l_, w_ in ((.03, .10, .15, 18), (-.06, .12, .13, 42), (.03, -.10, .13, 162), (-.06, -.12, .11, 138), (.10, .05, .12, -50), (.10, -.05, .11, -128)): z += blatt(l_, l_ * .28, zack=je(6, 5, 3), dick=.006).r(0, 0, w_).t(x_, y_, .02)
        z += ranke([(-.05, .15, .0), (-.20, .185, .01), (-.36, .165, .01), (-.52, .175, 0)], .013, .003, G1, 8, 8) + ranke([(-.05, -.15, .0), (-.20, -.185, .01), (-.36, -.165, .01), (-.52, -.175, 0)], .013, .003, G1, 8, 8); s.dazu(z.s_(v, 1, 1).t(v * LA, 0, 0), art=GOLD, w=.8)
        fassung_stein(s, .050, '#ff5a3a', v * (LA + .10), 0, r * 1.10, p=.1 + .4 * (v > 0), n=je(12, 10, 8), krallen=je(8, 6, 4)); s.dazu(scheinkarte(.19, '#7a2410').t(v * (LA + .10), 0, r * 1.5), art=SCHEIN, p=.2 + .5 * (v > 0), starr=True)
    # Namensschild mit Krone
    y = .415; b = .95; a = np.linspace(0, 1, je(9, 7, 4)); f = np.array([[-b, -.130], [b, -.130], [b + .095, 0], [b, .130], [.22, .130], [.13, .165], [-.13, .165], [-.22, .130], [-b, .130], [-b - .095, 0]]); g = platte(f, .040, .012, c=G1, g=.65, unten=True); fr = np.vstack([f, f[:1]]); g += rohr(np.c_[fr * [.985, .90], np.full(len(fr), .042)], .0065, je(8, 6, 4), geschlossen=True, c=G3, g=.8, runde=False); s.dazu(g.t(0, y, -.045), art=GOLD, w=1.0); s.dazu(platte(f * [.965, .80], .006, .002, c=NACHT, g=.95, unten=False).t(0, y, -.007), art=EMAIL, starr=True)
    kr = M(); q = np.linspace(-1, 1, je(41, 27, 13)); kr += rohr(np.stack([q * .135, .180 + .010 * (1 - q ** 2) * -1, .02 * np.sqrt(1 - q ** 2 * .9)], 1), .013, je(9, 7, 4), c=G3, g=.8)
    for x_, h_ in ((0, .135), (-.052, .105), (.052, .105), (-.105, .118), (.105, .118)): kr += platte([[-.024, 0], [.024, 0], [.014, h_ * .5], [0, h_], [-.014, h_ * .5]], .014, .004, c=G1, g=.75, unten=True, woelb=.006).t(x_, .178, .0) + kugel(.011, (x_, .178 + h_, .008), G3, 12, 8)
    s.dazu(kr.t(0, y, -.025), art=GOLD, w=1.1); fassung_stein(s, .021, '#ff5a3a', 0, y + .215, .004, p=.9, n=je(8, 8, 6), krallen=4)
    for v in (1, -1):
        z = ranke([(.0, 0, 0), (.10, .035, .01), (.20, .015, .01), (.30, .045, 0)], .013, .003, G1, 8, 8) + schnecke(.030, 1.5, .0065, seite=1, start=2.2).t(.33, .055, -.01)
        for x_, w_, l_ in ((.02, -60, .12), (.05, -96, .11), (.14, -58, .09), (.22, -110, .08)): z += blatt(l_, l_ * .27, zack=je(5, 4, 2), dick=.005).r(0, 0, w_).t(x_, .01, 0)
        s.dazu(z.s_(v, 1, 1).t(v * (b + .05), y, -.03), art=GOLD, w=.8)
    for i in range(16): s.dazu(karo(.010 + .006 * R.random(), '#ff9a4a'), art=STAUB, p=(i + .5) / 16, starr=True)
    s.extra.update(w=3.6, h=.8); return s


def baue_minibalken():
    """Silberner Balken ohne Phasenring: Klingen an den Enden, blaue Steine."""
    s = Stueck('Minibalken', 'Lebensbalken für Minibosse', 1.0, .08, art='mini'); LA, r = 1.0, .078; liegend(s, -LA, LA, r, je(18, 14, 7), je(5, 3, 2)); si = lambda m: m.f('#d8e4f4'); S1, S2, S3 = '#aebfd8', '#5a6a86', '#f2f8ff'
    k = M()
    for y in (1, -1): k += rohr([(-LA, y * r * 1.08, -.015), (0, y * r * 1.08, -.015), (LA, y * r * 1.08, -.015)], .014, je(10, 8, 5), c=S1, g=.75) + rohr([(-LA, y * r * 1.30, -.022), (0, y * r * 1.30, -.022), (LA, y * r * 1.30, -.022)], .007, je(8, 6, 4), c=S3, g=.85)
    s.dazu(k, art=SILBER, w=.7); s.dazu(quader(2 * LA, 2.4 * r, .014, f=0, c=TIEF, g=.9).t(0, 0, -.068), art=EMAIL, starr=True)
    for x in (-.5, 0, .5): s.dazu(manschette(x, r, .018, S1), art=SILBER, w=.9)
    for v in (1, -1):
        q = dreh([(r * .9, 0), (r * 1.32, .008), (r * 1.40, .032), (r * 1.28, .058), (r * 1.36, .080), (r * .9, .125), (r * .5, .155), (0, .162)], je(32, 22, 10), c=S1, g=.75).r(0, 0, -90); q.P[:, 2] *= .85; s.dazu(q.s_(v, 1, 1).t(v * LA, 0, 0), art=SILBER, w=1.1)
        z = M()
        for w_, l_, b_ in ((-62, .30, .034), (-28, .24, .030), (-104, .24, .030), (-138, .20, .026)): z += platte([[-b_, 0], [b_, 0], [b_ * .7, l_ * .6], [0, l_], [-b_ * .5, l_ * .5]], .014, .004, c=S3, g=.9, unten=True, woelb=.010).r(0, 0, w_).t(.05, 0, -.02)
        for x_, y_, l_, w_ in ((.02, .07, .10, 24), (-.05, .08, .09, 48), (.02, -.07, .10, 156), (-.05, -.08, .09, 132)): z += blatt(l_, l_ * .27, zack=je(5, 4, 2), dick=.004).f('#c0d4f0').r(0, 0, w_).t(x_, y_, .014)
        z.C = np.clip(z.C.mean(1, keepdims=True) * lin('#dfeaff') * 1.4, 0, 1); s.dazu(z.s_(v, 1, 1).t(v * LA, 0, 0), art=SILBER, w=.9); fassung_stein(s, .032, '#58b8ff', v * (LA + .065), 0, r * 1.08, p=.1 + .4 * (v > 0), n=je(10, 8, 6), krallen=je(6, 6, 4))
    y = .310; b = .72; f = np.array([[-b, -.100], [b, -.100], [b + .070, 0], [b, .100], [-b, .100], [-b - .070, 0]]); g = platte(f, .030, .009, c=S1, g=.7, unten=True); fr = np.vstack([f, f[:1]]); g += rohr(np.c_[fr * [.985, .88], np.full(len(fr), .031)], .005, je(8, 6, 4), geschlossen=True, c=S3, g=.85, runde=False); s.dazu(g.t(0, y, -.034), art=SILBER, w=1.0); s.dazu(platte(f * [.965, .78], .005, .0015, c=NACHT, g=.95, unten=False).t(0, y, -.006), art=EMAIL, starr=True)
    for v in (1, -1): s.dazu(platte(stern2d(4, .010, .042), .010, .002, c=S3, g=.9, woelb=.008).t(v * (b + .110), y, -.024), art=SILBER, w=1.0)
    s.dazu(platte(stern2d(8, .016, .048, .032), .012, .003, c=S3, g=.9, woelb=.010).t(0, y + .106, -.016), art=SILBER, w=1.0); s.extra.update(w=2.4, h=.6); return s


def baue_kleinbalken():
    """Balken über Gegnern: Länge 1, die Kappen gehen über das Ende hinaus."""
    s = Stueck('Kleinbalken', 'Lebensbalken für Gegner', 1.0, .05, art='klein'); r = .034; liegend(s, -.5, .5, r, je(12, 9, 4), 2); k = M()
    for y in (1, -1): k += rohr([(-.5, y * r * 1.10, -.006), (.5, y * r * 1.10, -.006)], .0062, je(8, 6, 3), c=G1, g=.7)
    for v in (1, -1): q = dreh([(r * .9, 0), (r * 1.35, .006), (r * 1.40, .020), (r * 1.10, .036), (r * .5, .060), (0, .078)] if L.stufe != 'q' else [(r * 1.0, 0), (r * 1.38, .014), (0, .074)], je(20, 14, 6), c=G1, g=.75).r(0, 0, -90); k += q.s_(v, 1, 1).t(v * .5, 0, 0)
    s.dazu(k, art=GOLD, w=1.0); s.dazu(M(np.array([[-.5, -r * 1.2, -.030], [.5, -r * 1.2, -.030], [.5, r * 1.2, -.030], [-.5, r * 1.2, -.030]]), np.tile([0, 0, 1.], (4, 1)), None, np.tile(lin(TIEF), (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]])), art=EMAIL, starr=True); return s


def baue_zeiger():
    """Zeigerstern: Kristallstern im Goldring, Radius 1."""
    s = Stueck('Zeiger', 'Zeigerstern', 1.0, .3, art='zeiger'); t = s.teil('Stern', (0, 0, 0), [('d', 2, .8)]); s.dazu(platte(stern2d(4, .13, .62), .10, .02, c=EIS, g=1, unten=False, woelb=.16), t, KRISTALL, starr=True); t = s.teil('Ring', (0, 0, 0), [('d', 2, -.5)]); g = ringrohr(.78, .055, G3, je(48, 60, 40), je(8, 6, 4), .85)
    for i in range(4): g += platte([[.80, -.12], [1.12, 0], [.80, .12]], .07, .015 if L.stufe != 'q' else 0, c=G3, g=.85, unten=False, woelb=.05).r(0, 0, i * 90)
    s.dazu(g, t, GOLD, starr=True); s.dazu(scheinkarte(1.15, '#2a7a80'), art=SCHEIN, starr=True); return s
