"""Armschiene: Lederstulpe mit Goldrand, darauf ein Instrument mit drei Glasröhren (Leben, Ausdauer, Mana), Zeichen aus Edelstein und laufendem Räderwerk.
xy = Oberseite des Unterarms, y läuft zum Ellenbogen, z nach außen; Armachse bei z = −0.0345."""
from schmiede import *
X3 = (-.0205, 0.0, .0205); UNTEN, OBEN, RR = -.0385, .0255, .0066


def herz2d(r, n=28):
    t = np.linspace(0, TAU, n + 1)[:-1]; x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t); return np.stack([x, y + 2.5], 1)[::-1] / 17 * r
def blitz2d(r): return np.array([[-.10, -1.0], [.62, .22], [.12, .16], [.42, 1.0], [-.55, -.16], [-.02, -.10]]) * r
def tropfen2d(r, n=22): t = np.linspace(0, TAU, n + 1)[:-1]; return np.stack([np.cos(t) * .66 * np.clip(1 - np.maximum(0, np.sin(t)) ** 2 * .62, .15, 1), np.where(np.sin(t) > 0, np.sin(t) * 1.15, np.sin(t) * .72) - .12], 1) * r
def zahnrad(r, n, z, d=.0022, farbe=G1):
    a = np.linspace(0, TAU, n * 4 + 1)[:-1]; q = np.where((np.arange(n * 4) % 4) < 2, 1.0, .82); f = np.stack([np.cos(a) * r * q, np.sin(a) * r * q], 1); m = platte(f, d, d * .25, c=farbe, g=.65, unten=False)
    m += ringrohr(r * .62, r * .07, G3, je(24, 16, 8), 5, .8).t(0, 0, d) + kugel((r * .24, r * .24, r * .16), (0, 0, d), G3, 10, 6)
    for i in range(5): m += quader(r * .55, r * .10, d * .5, f=0, c=G3, g=.8).t(r * .32, 0, d).r(0, 0, i * 72)
    return m.t(0, 0, z)


def baue_schiene():
    s = Stueck('Schiene', 'Armschiene mit Glasröhren', 1.0, .012, art='schiene'); ax, az, am = .0535, .0430, np.radians(82); L2 = .066
    # Stulpe: gewölbtes Leder mit geprägten Sternen und Naht, vorn schmaler
    breit = lambda v: 1.0 - .13 * v
    def haut(u, v, h=0.0): a = (u * 2 - 1) * am * (1 - .10 * np.abs(v * 2 - 1) ** 6); k = breit(v); return np.stack([np.sin(a) * (ax * k + h), (v - .5) * 2 * L2 * (1 - .09 * np.cos(a * 1.5) ** 2 * np.abs(v * 2 - 1) ** 3 * -1), np.cos(a) * (az * k + h) - .0345 - .0095], -1)
    nu, nv = je((64, 72), (44, 40), (14, 8)); u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P0 = haut(u, v); r = rausch(P0, 260, 3, 3); naht = np.minimum(np.abs(np.minimum(u, 1 - u) - .055) * 6, np.abs(np.minimum(v, 1 - v) - .06)); praeg = np.exp(-(naht / .012) ** 2)
    raute = np.abs(np.sin((u * 5 + v * 5) * np.pi)) ** .3 * np.abs(np.sin((u * 5 - v * 5) * np.pi)) ** .3; innen = (np.minimum(u, 1 - u) > .10) & (np.minimum(v, 1 - v) > .10); hoch = r * .00022 - praeg * .0007 + np.where(innen, (raute - .7) * .0007, 0); P = haut(u, v, hoch).reshape(-1, 3); F = bau._gitter(nu + 1, nv + 1); N = normalen(P, F, None)
    if (N[:, 2]).mean() < 0: F = F[:, ::-1]; N = -N
    C = mix('#2a1626', '#6a3a3c', np.clip(.45 + r * .35 + np.where(innen, (raute - .8) * .45, 0), 0, 1).reshape(-1)) * (1 - .55 * praeg.reshape(-1))[:, None]; s.dazu(M(P, N, None, C, np.full(len(P), .45), F), art=LEDER, w=.6); s.dazu(M(P - N * .0016, -N, None, C * .35, None, F[:, ::-1]), art=LEDER, w=.15)
    # Goldrand ringsum mit Perlen
    k = je(40, 28, 10); rand = np.vstack([haut(np.linspace(0, 1, k), np.zeros(k), .0006), haut(np.ones(k), np.linspace(0, 1, k), .0006), haut(np.linspace(1, 0, k), np.ones(k), .0006), haut(np.zeros(k), np.linspace(1, 0, k), .0006)]); s.dazu(rohr(rand, .0021, je(10, 7, 4), geschlossen=True, c=G1, g=.7), art=GOLD, w=.9)
    if L.stufe != 'q': s.dazu(perlkette([p for p in haut(np.linspace(.06, .94, 27), np.full(27, .030), .0012)] + [p for p in haut(np.linspace(.06, .94, 27), np.full(27, .970), .0012)], .0011, G3, 7, 5), art=GOLD, w=.6)
    for sg in (1, -1):   # Riemen mit Schnallen an den Flanken
        for vv in (.24, .76):
            q = haut(np.full(9, .5 + sg * .5) - sg * np.linspace(-.02, .22, 9), np.full(9, vv), .0012); s.dazu(rohr(q, 1.0, quer=np.array([[-.0045, -.0008], [.0045, -.0008], [.0045, .0008], [-.0045, .0008]]), up=(0, 1, 0), runde=False, c='#3a1d22', g=.4), art=LEDER, w=.5)
            b = haut(np.array([.5 + sg * .38]), np.array([vv]), .0030)[0]; w = np.degrees(np.arctan2(b[0], b[2] + .044)); s.dazu((rohr(np.c_[recht2d(.0125, .0135, .003, 3)[np.r_[0:len(recht2d(.0125, .0135, .003, 3)), 0]], np.zeros(len(recht2d(.0125, .0135, .003, 3)) + 1)], .0011, je(8, 6, 4), geschlossen=True, c=G3, g=.8) + stab((-.006, 0, .0006), (.006, 0, .0012), .0008, G3, 6)).r(0, w, 0).t(*b), art=GOLD, w=.8)
    # Instrument: Grundplatte, Emailfeld, Zierkante
    z0 = .0010; form = np.vstack([np.stack([np.cos(a := np.linspace(-.25, np.pi + .25, je(31, 21, 9))) * .0345, np.sin(a) * .0150 + .0345], 1), np.stack([np.cos(b_ := np.linspace(np.pi - .25, TAU + .25, je(31, 21, 9))) * .0345, np.sin(b_) * .0120 - .0445], 1)]); pl = platte(form, .0055, .0016, c=G1, g=.65, unten=False); rnd = np.vstack([form, form[:1]]); pl += rohr(np.c_[rnd * [.955, .972], np.full(len(rnd), .0057)], .0009, je(8, 6, 4), geschlossen=True, c=G3, g=.8); s.dazu(pl.t(0, 0, z0 - .003), art=GOLD, w=1.0)
    s.dazu(platte(form * [.925, .955], .0010, .0004, c=NACHT, g=.95, unten=False).t(0, 0, z0 + .0022), art=EMAIL, w=.8); zf = z0 + .0032
    for i in range(je(26, 18, 0)): x, y = R.uniform(-.030, .030), R.uniform(-.052, .046); s.dazu(platte(stern2d(4, .0002, .0007 + .0007 * R.random()), .0002, 0, c=G3, g=.8, unten=False, woelb=.0002).t(x, y, zf), art=GOLD, w=.6)
    # drei Röhren
    for i, x in enumerate(X3):
        n = je(18, 14, 7); w = np.linspace(-np.pi * .08, np.pi * 1.08, n + 1); ys = np.linspace(0, 1, je(9, 5, 2)); P = np.array([[x + np.cos(q) * RR, UNTEN + y * (OBEN - UNTEN), zf + .0020 + np.sin(q) * RR] for y in ys for q in w]); N = np.array([[np.cos(q), 0, np.sin(q)] for y in ys for q in w]); F = bau._gitter(len(ys), n + 1)
        if np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]) @ N[F[0, 0]] < 0: F = F[:, ::-1]
        s.dazu(M(P, N, None, np.ones((len(P), 3)), np.ones(len(P)), F), art=FLUESS, p=np.repeat(ys, n + 1), q=(i * 64 + .5) / 255, starr=True)
        for y, h, b in ((UNTEN - .0010, .0034, 1.18), (OBEN + .0010, .0034, 1.18)) + tuple((UNTEN + (OBEN - UNTEN) * q, .0011, 1.07) for q in ((.25, .5, .75) if L.stufe != 'q' else (.5,))):
            k = dreh([(RR * b * .94, -h), (RR * b, -h * .7), (RR * b * 1.05, 0), (RR * b, h * .7), (RR * b * .94, h)], je(28, 20, 10), c=G3, g=.8, hohl=False) if h > .002 else dreh([(RR * b * .97, -h * .6), (RR * b, 0), (RR * b * .97, h * .6)], je(28, 20, 10), c=G3, g=.8); s.dazu(k.t(x, y, zf + .0020), art=GOLD, w=.9)
        s.dazu(dreh([(0, -.0052), (.0022, -.0045), (.0030, -.0032), (.0070, -.0022), (.0072, 0)], je(20, 16, 8), c=G1, g=.7).t(x, UNTEN - .0022, zf + .0020), art=GOLD, w=.8)
        if L.stufe != 'q':   # Striche neben der Röhre
            for j in range(11): lg = .0024 if j % 5 == 0 else .0014; s.dazu(quader(lg, .00032, .0003, f=0, c=G3, g=.8).t(x + RR * 1.28 + lg / 2, UNTEN + (OBEN - UNTEN) * j / 10, zf + .0002), art=GOLD, w=.4, nur=('voll', 'pc'))
        # Zeichen aus Edelstein in Fassung, sitzt oben auf der Röhre
        y = OBEN + .0125; t = s.teil(('Herz', 'Blitz', 'Tropfen')[i], (x, y, zf + .0045), [('s', 6, .035, .9, i * .3), ('s', 4, .16, .17, i * .33)]); f = (herz2d(.0066, je(30, 24, 14)), blitz2d(.0082), tropfen2d(.0078, je(24, 18, 10)))[i]; far = ('#ff4a62', '#ffc23c', '#48aaff')[i]
        s.dazu(platte(f, .0014, .0008, c=far, g=1, unten=False, woelb=.0022).t(x, y, zf + .0042), t, KRISTALL, p=.1 + i * .3, w=2.5); fr = np.vstack([f, f[:1]]) * 1.10; s.dazu(rohr(np.c_[fr, np.zeros(len(fr))] + [x, y, zf + .0046], .00062, je(7, 5, 3), geschlossen=True, c=G3, g=.8), t, GOLD, w=1.0)
        s.dazu(platte(kreis2d(.0092, je(32, 24, 12)), .0030, .0010, c=G1, g=.65, unten=False).t(x, y, zf - .0004) + ringrohr(.0086, .0006, G3, je(32, 24, 12), 5, .8).t(x, y, zf + .0027), art=GOLD, w=.8); s.dazu(scheinkarte(.0145, ('#a01828', '#8a5a10', '#1450a0')[i]).t(x, y, zf + .0060), art=SCHEIN, p=i * .3, starr=True)
    # Räderwerk unten: zwei Zahnräder greifen ineinander, darüber ein Mondscheibchen
    y = -.0485; t = s.teil('RadL', (-.0085, y, zf), [('d', 2, .9)]); s.dazu(zahnrad(.0068, je(16, 14, 8), 0).t(-.0085, y, zf - .0004), t, GOLD, w=1.0); t = s.teil('RadR', (.0060, y - .0002, zf), [('d', 2, -.9 * 14 / 12)]); s.dazu(zahnrad(.0060, je(14, 12, 7), 0).t(.0060, y, zf - .0001), t, GOLD, w=1.0)
    for sx in (1, -1): s.dazu((ranke([(.012, 0, .001), (.017, .004, .002), (.023, .002, .002), (.027, .006, .001)], .0011, .0004) + blatt(.010, .0026, zack=3, dick=.0006).r(0, 0, -70).t(.016, .003, .0004) + kugel(.0010, (.0275, .0065, .001), G3, 7, 5)).s_(sx, 1, 1).t(sx * 0, y, zf), art=GOLD, w=.7)
    # Kopfstück mit Saphir und Blättern
    y = .0545; k = M()
    for w_, l_ in ((0, .013), (34, .011), (-34, .011), (66, .010), (-66, .010)): k += blatt(l_, l_ * .28, zack=je(4, 3, 2), dick=.0008).r(0, 0, w_).t(0, y - .003, zf - .0012)
    s.dazu(k, art=GOLD, w=.9); fassung_stein(s, .0042, EIS, 0, y - .0035, zf + .0010, p=.7, krallen=je(6, 6, 4), n=je(8, 8, 6)); return s
