"""Schloss Mondfels: Nacht, Mond, Türme mit Fenstern, die an und aus gehen, Drache, Fahnen, Wolken."""
from kern import *
from rahmen import rahmen, kristall
STEIN, DACH, FEN = '#7f88b2', '#3c4f8c', '#ffc45a'


def mauerstein(P, N, C, saat=1, reihe=.021):
    """Fugen und Steintöne aus der Lage."""
    y = P[:, 1] / reihe; i = np.floor(y); a = np.where(np.abs(N[:, 0]) > np.abs(N[:, 2]), P[:, 2], P[:, 0]); x = a / (reihe * 1.9) + .5 * (i % 2); j = np.floor(x); t = np.sin(i * 12.9 + j * 78.2 + saat) * 43758.5; t = t - np.floor(t); f = (np.abs(y - i - .5) > .43) | (np.abs(x - j - .5) > .45); return C * (.78 + .36 * t)[:, None] * np.where(f, .62, 1)[:, None]


def turm(x, y, z, r, h, dach, eck=0, fen=6, saat=0, zinne=False, farbe=STEIN):
    """Rundturm mit Steinquadern, Gesims, Schindeldach. Gibt (Mauer, Dach, Fenster[(Netz, Takt)], Spitze)."""
    n = 40; ro = max(3, int(h / .020)); th = np.linspace(0, TAU, n + 1); q = M(); prof = [(r * 1.16, 0), (r * 1.10, .02), (r * 1.02, .05)]; ys = np.linspace(.05, h, ro + 1)
    def wand(u, v): yy = v * h; rr = np.interp(yy, [0, .02, .05, h * .86, h * .90, h * .95, h], [r * 1.16, r * 1.1, r * 1.0, r * .95, r * 1.10, r * 1.16, r * 1.16]); re = yy / .021; f = np.abs(re - np.floor(re) - .5) * 2; spa = u * 22 + .5 * (np.floor(re) % 2); g = np.abs(spa - np.floor(spa) - .5) * 2; rr = rr - .0022 * ((f > .86) | (g > .9)); return np.stack([np.cos(u * TAU) * rr, yy, -np.sin(u * TAU) * rr], -1)
    q += faerbe(gitter(wand, 88, max(8, int(h / .0052)), farbe), lambda P, N, C: C * (.76 + .4 * (np.modf(np.sin(np.floor(P[:, 1] / .021) * 12.9 + np.floor(np.arctan2(P[:, 2], P[:, 0]) / TAU * 22 + .5 * (np.floor(P[:, 1] / .021) % 2)) * 78.2 + saat) * 4375.5)[0] % 1))[:, None] * (.7 + .3 * stufe(P[:, 1], 0, .12))[:, None])
    d = M(); hd = r * dach
    if zinne:
        for i in range(10): a = i / 10 * TAU; d += quader(.028, .036, .020, f=.003, c=farbe).r(0, 90 - np.degrees(a), 0).t(np.cos(a) * r * 1.10, h + .016, np.sin(a) * r * 1.10)
        d += gitter(lambda u, v: np.stack([np.cos(u * TAU) * r * 1.1 * v, h + 0 * u, -np.sin(u * TAU) * r * 1.1 * v], -1), 24, 2, '#59608a', um=True)
    else:
        nr = max(8, int(hd / .017)); fn = lambda u, v: None
        def dk(u, v): k = v * nr; st = k - np.floor(k); sch = u * 28 + .5 * (np.floor(k) % 2); w = np.abs(sch - np.floor(sch) - .5) * 2; rr = r * 1.34 * (1 - v) ** 1.12 * (1 + .10 * np.sin(np.clip(v, 0, 1) * np.pi * .9) * -1) + .0055 * (1 - st) * (1 - v) - .0022 * (w > .8) * (1 - v); return np.stack([np.cos(u * TAU) * rr, h - .008 + v * hd - .0035 * (1 - w ** 2) * (st < .25), -np.sin(u * TAU) * rr], -1)
        d += faerbe(gitter(dk, 112, nr * 3, '#ffffff'), lambda P, N, C: mix(dachton(saat)[0], dachton(saat)[1], stufe(P[:, 1], h, h + hd)) * (.75 + .5 * (np.modf(np.sin(np.floor((P[:, 1] - h + .008) / hd * nr) * 7.1 + np.floor(np.arctan2(-P[:, 2], P[:, 0]) / TAU * 28) * 31.7 + saat) * 975.5)[0] % 1))[:, None])
        d += gitter(lambda u, v: np.stack([np.cos(u * TAU) * r * (1 + .34 * v), h - .008 + 0 * u, -np.sin(u * TAU) * r * (1 + .34 * v)], -1), 24, 1, '#22284a')
        d += dreh([(0, 0), (.006, .004), (.0095, .012), (.005, .020), (.0025, .026), (.0018, .060), (0, .064)], 10, c='#e8bb55', g=.8).t(0, h + hd - .012, 0)
    F = []; r2 = np.random.default_rng(saat + 5)
    for i in range(fen):
        yy = h * (.24 + .58 * (i + .5) / fen); a = np.radians(90 + r2.uniform(-62, 62)); R_ = rot(0, 90 - np.degrees(a), 0); p = V(np.cos(a) * r * .985, yy, np.sin(a) * r * .985); b = .0085; hh = .024
        bo = np.vstack([[[-b, 0], [b, 0]], np.stack([np.cos(np.linspace(0, np.pi, 9)) * b, hh * .62 + np.sin(np.linspace(0, np.pi, 9)) * b * 1.5], 1)]); fm = flach(bo, FEN, .003).mat(R_).t(*p); F.append((fm.t(*(R_ @ V(0, 0, .002))), r2.random()))
        ra = rohr(np.c_[np.vstack([bo, bo[:1]]), np.full(len(bo) + 1, .005)], .0026, 6, geschlossen=True, c='#a9b0d0') + quader(.026, .005, .010, f=.0015, c='#a9b0d0').t(0, -.003, .005) + quader(.0016, hh, .0016, f=0, c='#20243c').t(0, hh * .45, .0052) + quader(b * 2, .0016, .0016, f=0, c='#20243c').t(0, hh * .5, .0052); q += ra.mat(R_).t(*p)
    return q.t(x, y, z), d.t(x, y, z), [(f.t(x, y, z), t) for f, t in F], V(x, y + h + (0 if zinne else hd + .045), z)
def dachton(s): return [('#2f3f7a', '#5a74bc'), ('#5a2f6a', '#9a62ae'), ('#244f66', '#4d92a8')][s % 3]


def fahne(l=.10, h=.035, c='#d8405a'):
    m = gitter(lambda u, v: np.stack([u * l, (v - .5) * h * (1 - .55 * u), .004 * np.sin(u * 9)], -1), 14, 5, c); m = faerbe(m, lambda P, N, C: np.where((np.abs(P[:, 1]) < h * .12)[:, None], lin('#ffd36a'), C)); return m


def drache(k=1.0, f1='#3f9a5c', f2='#c8e08a'):
    """Kleiner fliegender Drache, Blick nach +x, Spannweite etwa 0,34·k. Gibt Rumpf, linken Flügel (Drehpunkt 0)."""
    t = Ton(.012); t.kette([(-.055, 0, 0), (-.02, .004, 0), (.03, .006, 0), (.062, .018, 0), (.085, .036, 0)], [.012, .024, .021, .012, .010], f1); t.ei((.103, .043, 0), (.021, .012, .012), f1, dreh=(0, 0, -12)); t.kap((.112, .036, 0), (.130, .030, 0), .007, .004, f1)
    sw = spline([(-.055, 0, 0), (-.10, -.006, 0), (-.145, .010, .004), (-.185, .030, 0)], 5); t.kette(sw, np.linspace(.012, .0022, len(sw)), f1, .006); t.ei((.01, -.012, 0), (.04, .014, .014), f2)
    for z in (1, -1): t.kette([(-.025, -.006, z * .014), (-.045, -.024, z * .018), (-.062, -.020, z * .018)], [.009, .006, .003], f1); t.kette([(.035, -.004, z * .013), (.040, -.024, z * .016), (.052, -.028, z * .016)], [.006, .004, .002], f1)
    m = t.netz(.0032, 6000); m = streu(m, .25, 180, 3)
    for i in range(15): x = -.15 + i * .0165; y = np.interp(x, [-.15, -.10, -.055, 0, .03, .062, .085], [.014, .004, .012, .027, .026, .030, .046]); q = .011 if -.06 < x < .06 else .007; m += platte(np.array([[-q * .5, 0], [q * .5, 0], [-q * .4, q * 1.2]]), .0024, 0, c='#f0c060').t(x, y - .001, -.0012)
    for z in (1, -1): m += rohr(spline([(.095, .050, z * .007), (.080, .064, z * .011), (.066, .070, z * .013)], 4), lambda u: .0034 * (1 - u) + .0005, 7, c='#f3dfa8') + kugel(.0032, (.110, .047, z * .0098), '#ffd040', 8, 6)
    m += platte(np.array([[0, -.012], [.026, 0], [0, .012], [.008, 0]]) * -1, .002, 0, c='#f0c060').r(0, 0, -30).t(-.180, .028, 0)
    fi = [V(.040, .02, .165), V(-.005, .012, .172), V(-.050, .006, .145), V(-.070, .004, .085)]; el = V(.034, .034, .070); fl = M()   # Flügel nach +z
    fl += rohr([(.022, .012, .008), el, fi[0]], lambda u: .0046 * (1 - u) + .0012, 7, c=f1)
    for p in fi[1:]: fl += rohr(spline([el, (el + p) / 2 + V(0, .008, 0), p], 4), lambda u: .003 * (1 - u) + .0006, 6, c=f1)
    ra = [V(-.052, .006, .010)] + fi[::-1]
    for a, b in zip(ra[:-1], ra[1:]):
        def hf(u, v, a=a, b=b): r_ = a + (b - a) * u[..., None]; r_ = r_ + (el - r_) * (.20 * np.sin(u * np.pi))[..., None]; bas = el if a is not ra[0] else el; p = bas + (r_ - bas) * v[..., None]; p[..., 1] += .008 * np.sin(v * np.pi) * np.sin(u * np.pi); return p
        q = gitter(hf, 6, 6, lambda P, N: mix('#e8a04a', '#b8503a', stufe(P[:, 2], .02, .16))); fl += q
    fl += gitter(lambda u, v: V(.022, .012, .008) + (V(-.052, .006, .010) - V(.022, .012, .008)) * u[..., None] + ((el - V(.022, .012, .008)) * (1 - u[..., None])) * v[..., None], 5, 4, '#d88a44')
    return m.s_(k), fl.s_(k)


def baue():
    s = Szene('Schloss', 'Schloss Mondfels', 1.5, 1.05, 1.5, sonne=[-.55, .55, .62], licht='#c9d6ff', schatten='#252a5c', himmel='#5a6cc0', nebel='#3a3f86', dunst=.42, rand=.5, art=1, hell=1.12)
    def him(P): t = stufe(P[:, 1], -.35, .95); return mix(mix('#b0648e', '#4a4496', stufe(t, 0, .35)), '#0c1440', stufe(t, .3, 1))
    s.dazu(kuppel(him, n=40, m=24), art=HIMMEL)
    s.dazu(flach([(-3.2, -1.6), (3.2, -1.6), (3.2, -.22), (-3.2, -.22)], '#2b2f6e', -1.42), art=FEST, starr=True, beid=True)   # dunkler Grund hinter den Bergen, sonst scheint der Abendhimmel durch
    # Mond mit Kratern und Hof
    mo = V(.47, .30, -1.22); s.dazu(faerbe(kugel(.125, (0, 0, 0), '#fff3cf', 40, 26) if je(1, 1, 0) else gitter(lambda u, v: np.stack([np.cos(u * TAU) * .125 * v, np.sin(u * TAU) * .125 * v, .04 + 0 * u], -1), 84, 12, '#fff3cf', um=True), lambda P, N, C: C * (1 - .30 * stufe(rausch(P, 22, 4, 2), .1, .6))[:, None]).t(*mo), art=GLUT, w=1.2, starr=je(0, 0, 1) == 1)
    for i in range(3): r0 = .13 + i * .035; s.dazu(gitter(lambda u, v, r0=r0: np.stack([np.cos(u * TAU) * (r0 + .034 * v), np.sin(u * TAU) * (r0 + .034 * v), -.02 * v - .01 * i], -1), 40, 1, ['#6f74b4', '#575ea2', '#474d92'][i]).t(*(mo + V(0, 0, -.03))), art=GLUT)
    # Wolkenbänke ziehen vor dem Mond
    for i, (x, y, z, k, v_) in enumerate(((.1, .27, -1.06, 1.0, .010), (-.7, .40, -1.10, .8, .008), (.75, .14, -1.12, 1.1, .0065))):
        t = Ton(.05); r2 = np.random.default_rng(i)
        for j in range(17): u = (j - 8) / 8; q_ = r2.uniform(.030, .058) * (1.15 - abs(u) * .65); t.ei((u * .27, q_ * .55 + r2.uniform(-.004, .012) * (1 - abs(u)), r2.uniform(-.03, .03)), (q_ * 1.1, q_, q_ * .8), '#8f97d8')
        t.k = .012; t.L = [e[:5] + (.014,) + e[6:] for e in t.L]; m = t.netz(.0075, 9000, lambda P: .007 * rausch(P, 45, i, 2)); m = faerbe(m.s_(k), lambda P, N, C: mix('#4a4f9a', '#c6cbf4', stufe(N[:, 1] * .7 - N[:, 0] * .2 + .3, 0, 1))); T = s.teil(f'Wolke{i}', (x, y, z), [('k', 1 / v_ * .9, .35 + i * .3, 0, [[0, -1.5 - x, 0, 0, 0, 0, 0, 1], [1 / v_ * .9, 1.5 - x, 0, 0, 0, 0, 0, 1]])]); s.dazu(m.t(x, y, z), T)
    # Berge, Burgfels, Hügel
    def berg(z, y0, amp, f, c1, c2, saat, ntief=8, breit=2.4):
        r2 = np.random.default_rng(saat)
        def fn(u, v): x = (u * 2 - 1) * breit; P = np.stack([x, 0 * x, 0 * x + z], -1); g = np.abs(rausch(P, f, saat, 4)); k = y0 + amp * (1.1 - g * 1.6); zz = z + .22 * v; hh = k * (1 - v ** 1.2) + (-.75) * v ** 1.2 + .035 * rausch(np.stack([x, v * .6, 0 * x], -1), 14, saat + 1, 3) * np.sin(v * np.pi); return np.stack([x, hh, zz], -1)
        return land(fn, 110, ntief, lambda P, N: mix(c1, c2, stufe(P[:, 1], -.5, y0 + amp)) * (.8 + .4 * stufe(rausch(P, 25, saat, 2), -.5, .5))[:, None])
    s.dazu(berg(-1.27, -.10, .20, 4.5, '#4a4a94', '#7d7cc4', 3), w=.8); s.dazu(berg(-1.12, -.26, .15, 5.5, '#30366f', '#5a5fa8', 8), w=.8)
    f = Ton(.05); f.ei((0, -.52, -.72), (.42, .26, .24), '#5a6090').ei((-.24, -.56, -.62), (.20, .20, .17), '#5a6090').ei((.28, -.58, -.60), (.22, .20, .16), '#5a6090').kap((0, -.6, -.7), (0, -.30, -.74), .26, .20, '#5a6090')
    m = f.netz(.013, 26000, lambda P: -.045 * knitter(P * [1, .55, 1], 9, 5) + .014 * rausch(P, 40, 6, 2), rand=(V(-.8, -.75, -1.05), V(.8, 0, -.35))); s.dazu(faerbe(m, lambda P, N, C: mix(C * (.7 + .5 * stufe(rausch(P * [1, 4, 1], 12, 3), -.6, .6))[:, None], '#4c7a5c', stufe(N[:, 1], .55, .85) * .85)), w=1.2)
    # Burg: Türme, Mauern, Tor, Brücke
    TU = [(-.27, -.40, -.70, .062, .34, 2.1, 5, 0, False), (-.10, -.36, -.80, .080, .47, 2.0, 7, 1, False), (.105, -.36, -.74, .060, .60, 2.5, 8, 0, False), (.27, -.40, -.68, .070, .28, 0, 4, 2, True), (.02, -.38, -.62, .046, .26, 2.2, 3, 2, False), (-.185, -.40, -.60, .038, .20, 2.2, 3, 1, False), (.185, -.40, -.60, .036, .23, 2.4, 3, 1, False), (.36, -.44, -.74, .044, .22, 2.3, 3, 0, False)]
    sp = []
    for t in TU:
        a, d, F, q = turm(*t[:6], fen=t[6], saat=t[7], zinne=t[8]); s.dazu(a, art=MAUER, p=t[7] / 5, w=1.1); s.dazu(d, art=SCHINDEL, w=1.2); sp.append(q)
        for fm, ta in F: s.dazu(fm, art=FENSTER, p=ta, w=3, starr=True)
    for (x0, z0), (x1, z1), h in (((-.27, -.68), (-.185, -.58), .12), ((-.185, -.58), (.185, -.58), .13), ((.185, -.58), (.27, -.66), .12), ((.27, -.68), (.36, -.72), .11)):
        L = np.hypot(x1 - x0, z1 - z0); a = np.degrees(np.arctan2(-(z1 - z0), x1 - x0)); w = gitter(lambda u, v: np.stack([(u - .5) * L, v * h, .016 - .0025 * ((np.abs(v * h / .018 % 1 - .5) > .42) | (np.abs((u * L / .034 + .5 * np.floor(v * h / .018)) % 1 - .5) > .46))], -1), int(L / .004), int(h / .0045), STEIN); w = faerbe(w, lambda P, N, C: mauerstein(P, N, C, 2, .018)) + quader(L, .012, .05, f=.002, c='#8f98c4').t(0, h, 0)
        for i in range(int(L / .034)): w += quader(.018, .022, .018, f=.002, c='#98a1cc').t(-L / 2 + .02 + i * .034, h + .016, .014)
        s.dazu(w.r(0, a, 0).t((x0 + x1) / 2, -.40, (z0 + z1) / 2), art=MAUER, w=1.1)
    bo = lambda b, h: np.vstack([[[-b, 0], [b, 0]], np.stack([np.cos(np.linspace(0, np.pi, 13)) * b, h + np.sin(np.linspace(0, np.pi, 13)) * b * 1.2], 1)])
    s.dazu(platte(bo(.030, .045), .004, 0, c='#1a1626', unten=False).t(-.09, -.40, -.562)); s.dazu(rohr(np.c_[np.vstack([bo(.030, .045)[1:], bo(.030, .045)[:1]]), np.zeros(15)], .006, 7, c='#aab2d8').t(-.09, -.40, -.556))
    for i in range(6): s.dazu(stab((-.115 + i * .010, -.398, -.555), (-.115 + i * .010, -.335, -.555), .0014, '#8a6a4a', 5))
    for k in (-1, 1): s.dazu(kugel(.006, (-.09 + k * .044, -.345, -.548), '#ffb050', 10, 8), art=GLUT, p=.3 + k * .1, q=.6, w=3)
    # Bäume am Fels, Weg mit Laternen, vorn dunkle Kiefern
    r2 = np.random.default_rng(12)
    def kiefer(h, c1, c2):
        q = stab((0, -.02, 0), (0, h * .5, 0), h * .035, '#3a2a30', 6)
        for i in range(6): y = h * (.16 + .135 * i); ra = h * .27 * (1 - i / 7.5); q += gitter(lambda u, v: np.stack([np.cos(u * TAU) * ra * (1 - v) * (1 + .18 * np.sin(u * TAU * 7 + i)), y + v * h * .27 - (1 - v) * h * .05 * (1 + .5 * np.sin(u * TAU * 7 + i)), -np.sin(u * TAU) * ra * (1 - v) * (1 + .18 * np.sin(u * TAU * 7 + i))], -1), 28, 3, lambda P, N: mix(c1, c2, stufe(P[:, 1], y - h * .05, y + h * .2)))
        return q
    for i in range(26):
        x = r2.uniform(-.75, .75); z = r2.uniform(-.62, -.42); y = -.56 + .10 * np.exp(-((x) / .3) ** 2) + (-.42 - z) * .35; h = r2.uniform(.08, .14)
        if abs(x + .09) < .05: continue
        s.dazu(kiefer(h, '#1d3a4a', '#4f8a80').t(x, y, z), art=WIND, p=r2.random(), q=np.full(1, .25)[0], w=.7)
    s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 1.6, -.56 + .05 * np.sin(u * 14) + .03 * np.sin(u * 33 + v * 5) - .06 * (v * 2 - .6) ** 2, -.62 + v * .52], -1), 90, 22, lambda P, N: mix('#26405a', '#3f6e68', stufe(rausch(P, 14, 2), -.6, .6))), w=.8)
    X_ = np.linspace(-1.2, 1.2, je(91, 41, 21)); Y_ = -.56 + .05 * np.sin((X_ / 3.2 + .5) * 14) + .03 * np.sin((X_ / 3.2 + .5) * 33 + 5) - .06 * 1.4 ** 2; s.dazu(rand_(np.stack([X_, np.maximum(Y_, -.60), 0 * X_ - .10], 1), 0, '#1c3048'), starr=True, beid=True)
    for x, z, h in ((-.68, -.20, .52), (-.54, -.26, .38), (.70, -.18, .60), (.58, -.27, .36), (.80, -.28, .46), (-.82, -.30, .44)): s.dazu(kiefer(h, '#101c36', '#2f5668').t(x, -.62, z), art=WIND, p=r2.random(), q=.5, w=.8)
    for x, z in ((-.13, -.40), (-.05, -.30), (-.19, -.22)): s.dazu(stab((x, -.60, z), (x, -.50, z), .003, '#20243c', 6) + dreh([(0, .022), (.008, .012), (.006, .010)], 8, c='#20243c').t(x, -.50, z)); s.dazu(kugel(.0065, (x, -.497, z), '#ffbe62', 10, 8), art=GLUT, p=x + .5, q=.5, w=3)
    # Fahnen, Drache, Sternschnuppe
    for i in (0, 1, 2, 4, 7): u = np.linspace(0, 1, 1); f_ = fahne(.075, .030, ['#e0485e', '#4a7ae0', '#e0485e', '#e8b84a', '#4a7ae0'][i % 5]); q = sp[i] - V(0, .012, 0); s.dazu(f_.t(*q), art=FAHNE, p=np.clip(f_.P[:, 0] / .075, 0, 1), q=i / 9, w=2, beid=True); s.dazu(M(f_.P, -f_.N, None, f_.C, None, f_.F[:, ::-1]).t(*q), art=FAHNE, p=np.clip(f_.P[:, 0] / .075, 0, 1), q=i / 9, w=2, beid=True)
    D = s.teil('Drache', (0, .16, -.72), [('o', .46, .07, .20, -.055, .1, .18)]); ru, fl = drache(.95); s.dazu(ru.r(0, -90, 0).t(0, .16, -.72), D, w=2)
    for n, k in (('FluegelL', 1), ('FluegelR', -1)):
        T = s.teil(n, (.0 - .008 * k, .172, -.70), [('s', 5, .75 * k, 1.15, 0)], D); q = fl.r(0, -90, 0) if k > 0 else fl.sz().r(0, -90, 0); q = q.t(0, .16, -.72); s.dazu(q, T, w=1.6, beid=True); s.dazu(M(q.P, -q.N, None, q.C * .8, None, q.F[:, ::-1]), T, w=1.6, beid=True)
    T = s.teil('Sternschnuppe', (0, 0, 0), [('k', 11, .2, 0, [[0, -.9, .62, -1.2, 0, 0, 0, 0], [.08, -.8, .60, -1.2, 0, 0, 0, 1], [1.0, .30, .22, -1.2, 0, 0, 0, .7], [1.15, .45, .18, -1.2, 0, 0, 0, 0], [11, .45, .18, -1.2, 0, 0, 0, 0]])]); s.dazu(rohr([(-.16, .056, 0), (-.05, .018, 0), (0, 0, 0)], lambda t: .0004 + .0045 * t ** 2, 8, c='#fff6da') + karo(.010, '#ffffff'), T, GLUT, w=3)
    for i in range(16): x, y = r2.uniform(-1.0, 1.0), r2.uniform(.05, .6); s.dazu(karo(r2.uniform(.004, .009), '#eef2ff').t(x, y, -1.24), art=STERN, p=r2.random())
    rahmen(s, 'schloss', 'Schloss Mondfels', '#16235c', '#7ab8ff'); return s
