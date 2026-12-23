"""Ansage: Sternmedaillon, aus dem zwei Schwingen aus Email und Gold aufklappen, dazu Leisten oben und unten. Maß in Metern, Zeichenfläche 1.7 × 0.498."""
from schmiede import *
W, H = 1.7, .498


def feder2d(l, b, n):
    """Umriss einer Schwungfeder, Kiel im Ursprung, wächst nach +x."""
    t = np.linspace(0, 1, n); o = b * np.sin(np.pi * np.clip(t * .90 + .06, 0, 1)) ** .55 * (1 - .35 * t); u = -b * .62 * np.sin(np.pi * np.clip(t * .94 + .03, 0, 1)) ** .8; x = l * t; kr = .16 * l * t ** 2
    return np.vstack([np.stack([x, u + kr], 1), np.stack([x[::-1][1:-1], (o + kr)[::-1][1:-1]], 1)])
def feder(l, b, i):
    n = je(18, 12, 6); f = feder2d(l, b, n); m = platte(f, .004, .0012, c='#ffffff', g=.85, woelb=0, unten=True); x = np.clip(m.P[:, 0] / l, 0, 1); q = np.clip((m.P[:, 1] - .16 * l * x ** 2) / b, -1, 1); m.C = mix(mix('#34373e', '#a2a6ae', x), '#e8ecf4', np.clip(x * 1.9 - 1.35, 0, 1)) * (1 - .25 * np.abs(np.sin((x * 9 + np.abs(q)) * np.pi)) ** 8)[:, None]; m.G = np.full(len(m.P), .8)
    ki = np.linspace(0, 1, je(12, 8, 4)); g = rohr(np.stack([ki * l * .96, .16 * l * ki ** 2, np.full(len(ki), .0052)], 1), lambda t: .0030 * (1 - t) + .0006, je(8, 6, 4), c=G3, g=.8); r = np.vstack([f, f[:1]]); g += rohr(np.c_[r, np.full(len(r), .0032)], .0011, je(6, 5, 3), geschlossen=True, c=G1, g=.75) if L.stufe != 'q' else M(); return m, g


def baue_schwingen():
    s = Stueck('Schwingen', 'Ansage mit Schwingen', 1.0, .05, w=W, h=H, art='ansage'); y0 = H / 2 + .012
    # Medaillon
    n = je(48, 34, 16); a = np.linspace(0, TAU, je(57, 37, 17)); b = platte(kreis2d(.066, n), .018, .004, c=G1, g=.65, unten=True)
    for r_, d_, z_ in ((.0645, .0030, .0180), (.0520, .0020, .0186), (.0300, .0024, .0190)): b += rohr(np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + z_], 1), d_, je(9, 7, 4), geschlossen=True, c=G3, g=.8)
    b += teilung(.0625, je(60, 48, 20), .0080, .0045, .0007, .0186); s.dazu(b.t(0, y0, .012), art=GOLD); e = platte(kreis2d(.0505, n), .002, .0006, c=NACHT, g=.95, unten=False); s.dazu(e.t(0, y0, .0298), art=EMAIL)
    t = s.teil('Kranz', (0, y0, .03), [('d', 2, .35)]); s.dazu(kranz(je(16, 16, 8), .024, .049, .0060, .0310, .003, G3).t(0, y0, 0), t, GOLD, w=1.2); t = s.teil('Kranz2', (0, y0, .008), [('d', 2, -.18)]); s.dazu(kranz(je(24, 24, 12), .060, .096, .0070, .0060, .003, G1).t(0, y0, 0), t, GOLD, w=1.0)
    fassung_stein(s, .0225, '#ffffff', 0, y0, .036, p=.2, n=je(12, 10, 8), krallen=je(8, 6, 4)); s.dazu(scheinkarte(.17, '#30606a').t(0, y0, .052), art=SCHEIN, starr=True)
    # Schwingen: je sieben Federn, jede ein Teil mit Gelenk am Medaillon; dahinter eine Reihe Deckfedern
    for v in (1, -1):
        for i in range(7):
            l = (.44, .40, .355, .31, .265, .22, .17)[i]; w = 4 + i * 11.5; m, g = feder(l, .034 + .002 * (3 - abs(i - 2)), i); p = (v * .046, y0 - .004 + i * .004, -.006 + i * .0032); t = s.teil(f'Feder{"R" if v > 0 else "L"}{i}', p, [('s', 5, .018 * v, .42, i * .09)])
            for q, a_ in ((m, FEDER), (g, GOLD)): s.dazu(q.r(0, 0, w).s_(v, 1, 1).t(*p), t, a_, p=.1 * i, q=.5, w=1.0)
        for i in range(4):
            l = (.20, .175, .15, .12)[i]; w = 10 + i * 17; m, g = feder(l, .026, i); m.C = mix(G1, G3, np.clip(m.P[:, 0] / l, 0, 1)); p = (v * .044, y0 + i * .003, .012 + i * .002); t = s.teil(f'Deck{"R" if v > 0 else "L"}{i}', p, [('s', 5, .022 * v, .42, .3 + i * .09)])
            for q in (m, g): s.dazu(q.r(0, 0, w).s_(v, 1, 1).t(*p), t, GOLD, p=.1 * i, w=1.0)
    # Leisten: oben links und rechts vom Medaillon, unten durchgehend mit Rauten
    for v in (1, -1):
        t = s.teil('LeisteO' + ('R' if v > 0 else 'L'), (v * .10, y0 - .030, .0), []); z = ranke([(.085, 0, 0), (.22, -.006, .004), (.40, .004, .004), (.58, -.004, .003), (.76, .002, 0)], .0060, .0012, G1, 8, 8) + ranke([(.10, -.014, 0), (.24, -.018, .003), (.42, -.010, .003), (.60, -.016, .002), (.70, -.010, 0)], .0026, .0008, G3, 8, 6)
        for x_, w_, l_ in ((.20, -78, .040), (.27, -104, .036), (.38, -76, .034), (.46, -106, .030), (.56, -74, .026), (.64, -104, .022)): z += blatt(l_, l_ * .24, zack=je(4, 3, 2), dick=.002).r(0, 0, w_).t(x_, -.002, -.002)
        z += kugel(.0068, (.765, .002, 0), G3, 12, 8); s.dazu(z.s_(v, 1, 1).t(0, y0 - .030, 0), t, GOLD, w=.8); s.dazu(platte(stern2d(8, .007, .020, .013), .005, .0012, c=G3, g=.85, woelb=.004).t(v * .795, y0 - .028, -.002), t, GOLD, w=1.2)
        t = s.teil('LeisteU' + ('R' if v > 0 else 'L'), (v * .03, -H / 2, .0), []); z = ranke([(.030, 0, 0), (.20, .005, .004), (.42, -.004, .003), (.62, .002, 0)], .0052, .0011, G1, 8, 8) + schnecke(.018, 1.5, .0034, seite=1, start=2.4).t(.10, .016, -.004)
        for x_, w_, l_ in ((.15, -76, .036), (.24, -106, .032), (.34, -74, .028), (.44, -104, .024), (.53, -76, .020)): z += blatt(l_, l_ * .24, zack=je(4, 3, 2), dick=.002).r(0, 0, w_).t(x_, .001, -.002)
        s.dazu(z.s_(v, 1, 1).t(0, -H / 2, 0), t, GOLD, w=.8)
    fassung_stein(s, .0145, EIS, 0, -H / 2, .004, p=.6, n=je(10, 8, 6), krallen=4); s.dazu(kranz(8, .017, .034, .0055, 0, .003, G3).t(0, -H / 2, 0), art=GOLD); t = s.teil('Tropfen', (0, -H / 2 - .018, .004), [('s', 5, .20, .4, 0)]); s.dazu(kette((0, -H / 2 - .018, .004), (0, -H / 2 - .038, .004), 4, .0014), t, GOLD); s.dazu(tropfen(.0120, .040, EIS, je(10, 8, 6)).t(0, -H / 2 - .038, .004), t, KRISTALL, p=.4, w=2)
    for i in range(22): s.dazu(karo(.0030 + .0024 * R.random(), '#ffe2a0' if i % 2 else '#bff6ff'), art=STAUB, p=(i + .5) / 22, starr=True)
    return s
