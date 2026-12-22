"""Rahmen der Zauberbilder: geschnitzte, vergoldete Leisten mit Perlstab, Eierstab und Blattkante, Eckstücke nach dem Motiv, Krone mit Kristall, Namensschild."""
from kern import *
from PIL import Image, ImageDraw, ImageFont
from skimage.measure import find_contours, approximate_polygon
GOLDT, ALT, HELLG = '#d9a441', '#6b3f14', '#f4cf74'
BR = 0.118   # Breite der Leiste


PROFIL = np.array([[0, -.028], [.0, .010], [.004, .0145], [.010, .016], [.0155, .012], [.018, .010], [.024, .012], [.036, .021], [.046, .034], [.056, .043], [.066, .046], [.076, .043], [.084, .034], [.088, .030], [.092, .031], [.099, .035], [.106, .032], [.112, .022], [.118, .008], [.118, -.03]])


def leisten(w, h, fein=1):
    """Vier Seiten auf Gehrung. Höhe z(x, a): x quer von der Öffnung nach außen, a längs. fein 1: voll, 2: PC (Normalen und Farben der vollen Fassung), 0: glattes Profil, das Schnitzwerk rechnet der Shader."""
    pr = PROFIL; aus = M(); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    if fein == 1: ss = np.linspace(0, s[-1], 46); X = np.interp(ss, s, pr[:, 0]); Z = np.interp(ss, s, pr[:, 1])
    elif fein == 2: q = pr[[0, 1, 3, 5, 7, 8, 9, 10, 11, 12, 13, 15, 17, 18]]; X, Z = q[:, 0], q[:, 1]
    else: q = pr[[0, 1, 5, 8, 10, 13, 16, 18]]; X, Z = q[:, 0], q[:, 1]
    def hoehe(A, XX, L):
        T = np.zeros_like(A); e = np.minimum(1, (L / 2 + XX - np.abs(A)) / 0.012); perl = np.exp(-((XX - .009) / .0052) ** 2); n1 = max(1, round(L / .017)); T += perl * .0052 * (np.sqrt(np.maximum(0, 1 - (((A / L * n1) % 1 - .5) * 2) ** 2)) - .55)
        fl = np.exp(-((XX - .066) / .017) ** 4); n2 = max(1, round(L / .052)); q = ((A / L * n2 + .5 * (n2 % 2 == 0)) % 1 - .5) * 2; ei = np.sqrt(np.maximum(0, 1 - (q / .62) ** 2 - ((XX - .068) / .0175) ** 2)); T += fl * (.010 * ei - .0045 * (ei <= 0) + .005 * np.exp(-((np.abs(q) - 1) / .10) ** 2))
        bl = np.exp(-((XX - .101) / .0075) ** 2); n3 = max(1, round(L / .026)); q3 = ((A / L * n3 + (XX - .1) * 14) % 1); T += bl * .0055 * (np.abs(np.sin(q3 * np.pi)) ** .6 - .6); return T * np.clip(e, 0, 1)
    zq = lambda x: np.interp(x, pr[1:-1, 0], pr[1:-1, 1])
    for k, L in enumerate((w, h, w, h)):
        if fein == 0: u = np.array([-1, 1.0])
        elif fein == 2: n2 = max(1, round(L / .052)); u = np.unique(np.r_[-1, 1, np.clip(((np.arange(-1, n2 + 2)[:, None] + np.array([.12, .32, .5, .68, .88, 1.0]) - 1 + .5 * (n2 % 2 == 0)) / n2 * 2 - 1 + (0 if n2 % 2 else 0)).ravel(), -1, 1)])
        else: u = np.linspace(-1, 1, int(L / 0.0042) + 1)
        A = u[:, None] * (L / 2 + (X[None] if fein != 2 else X[None] * (np.abs(u[:, None]) > .97))); XX = np.broadcast_to(X, A.shape).copy(); T = hoehe(A, XX, L) if fein else np.zeros_like(A); ZZ = np.broadcast_to(Z, A.shape) + T; P = np.stack([A, -(h if k % 2 == 0 else w) / 2 - XX, ZZ], -1).reshape(-1, 3); F = bau._gitter(len(u), len(X)); m = M(P, None, None, None, None, F); m.N = normalen(P, F, None)
        if m.N[:, 2].mean() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
        if fein == 2:   # Neigung aus der feinen Höhe
            d = .0009; a_, x_ = A.reshape(-1), XX.reshape(-1); g = lambda aa, xx: zq(np.clip(xx, .0005, .1175)) + hoehe(aa, xx, L); ga = (g(a_ + d, x_) - g(a_ - d, x_)) / (2 * d); gx = (g(a_, np.clip(x_ + d, 0, .1175)) - g(a_, np.clip(x_ - d, .0005, 1))) / (2 * d); n = np.stack([-ga * .8, gx, np.ones_like(ga)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); inn = (x_ > .0005) & (x_ < .1175); m.N = np.where(inn[:, None], n, m.N)
        hoch = np.clip(T / .008 + .5, 0, 1).reshape(-1) if fein else np.full(len(P), .62); C = mix(ALT, GOLDT, hoch); m.C = mix(C, HELLG, np.clip(hoch * 1.6 - 1.0, 0, 1) * .8); m.G = np.full(len(P), .6); R_ = rot(0, 0, k * 90); m.P = m.P @ R_.T; m.N = m.N @ R_.T; aus = aus + m
    return aus


def blatt(l=.08, b=.022, roll=.9, zack=5, farbe=GOLDT, n=14, dick=.004):
    """Akanthusblatt: wächst nach +y, rollt sich an der Spitze nach vorn (+z)."""
    def fn(u, v):
        t = v; br = b * np.sin(np.pi * np.clip(t * .86 + .12, 0, 1)) ** .8 * (1 - .22 * np.abs(np.sin(t * zack * np.pi)) ** 2); x = (u * 2 - 1); a = roll * t ** 2 * 1.6; y = l * (t - .28 * t ** 3 * roll); z = l * .35 * t ** 2 * roll + .006 * np.sin(t * np.pi); return np.stack([x * br, y, z + b * .35 * (1 - np.abs(x)) ** .7 - np.abs(np.sin(x * 6)) * .0012 + dick * .5], -1)
    m = gitter(fn, 10, n, farbe, um=False) if L.stufe == 'voll' else _blattgrob(fn, je(0, 5, 3)); m.N = normalen(m.P, m.F, None)
    if m.N[:, 2].mean() < 0: m.F = m.F[:, ::-1]; m.N = normalen(m.P, m.F, None)
    r = np.abs(m.U[:, 0]) if L.stufe != 'voll' else np.linspace(-1, 1, 11)[:, None].repeat(n + 1, 1).reshape(-1); m.C = mix(HELLG, ALT, np.clip(np.abs(r) * .55 + .1, 0, 1)); m.G = np.full(len(m.P), .6); return m


def _blattgrob(fn, nv):
    """Blatt aus drei Längsreihen (Rand, Rippe, Rand); Umriss an den breiten Stellen abgetastet."""
    v = np.linspace(0, 1, nv + 1); u = np.array([0, .5, 1.0]); U_, V_ = np.meshgrid(u, v, indexing='ij'); P = fn(U_, V_).reshape(-1, 3); m = M(P, None, np.c_[(U_ * 2 - 1).reshape(-1), V_.reshape(-1)], np.ones((len(P), 3)), None, bau._gitter(3, nv + 1)); return m
def schnecke(r=.045, um=1.6, d=.0075, farbe=GOLDT, seite=1, start=0.0):
    """Volute in der Ebene, dünnt zur Mitte aus und wölbt sich vor; Mitte im Ursprung."""
    t = np.linspace(0, 1, je(46, 20, 10)); a = start + t * um * TAU; q = r * (1 - t) ** .85 + .006 * t; p = np.stack([np.cos(a) * q * seite, np.sin(a) * q, .010 + .012 * t], 1)
    return rohr(p, lambda k: d * (1 - .55 * k), 10, c=farbe, g=.6) + kugel(.0085, p[-1], HELLG, 10, 6)


def stein(r, h, farbe, n=6, spitz=True):
    """Geschliffener Kristall, Spitze nach +z."""
    a = np.arange(n) * TAU / n; P = [np.stack([np.cos(a) * r, np.sin(a) * r, np.zeros(n)], 1), np.stack([np.cos(a + TAU / n / 2) * r * .72, np.sin(a + TAU / n / 2) * r * .72, np.full(n, h * .62)], 1), np.array([[0, 0, h]])]; P = np.vstack(P); F = []
    for i in range(n): j = (i + 1) % n; F += [[i, j, n + i], [j, n + j, n + i], [n + i, n + j, 2 * n]]
    F = np.array(F); PF = P[F].reshape(-1, 3); fn = np.cross(PF[1::3] - PF[::3], PF[2::3] - PF[::3]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); return M(PF, np.repeat(fn, 3, 0), None, np.repeat(lin(farbe)[None] * (0.8 + .4 * R.random((len(F), 1))), 3, 0), np.ones(len(PF)), np.arange(len(PF)).reshape(-1, 3))
def kristall(r, h, farbe, spitz=.35):
    """Bergkristall: sechskantige Säule mit Spitze, wächst nach +y."""
    a = np.arange(6) * TAU / 6 + .3; ri = lambda q, y: np.stack([np.cos(a) * q, np.full(6, y), np.sin(a) * q], 1); P = np.vstack([ri(r * .8, 0), ri(r, h * (1 - spitz)), [[r * .15, h, 0]]]); F = []
    for i in range(6): j = (i + 1) % 6; F += [[i, 6 + i, j], [j, 6 + i, 6 + j], [6 + i, 12, 6 + j]]
    F = np.array(F); PF = P[F].reshape(-1, 3); fn = np.cross(PF[1::3] - PF[::3], PF[2::3] - PF[::3]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); hoch = (PF[:, 1] / h)[:, None]; return M(PF, np.repeat(fn, 3, 0), None, np.clip(lin(farbe) * (.55 + .8 * hoch) * np.repeat(.8 + .45 * R.random((len(F), 1)), 3, 0), 0, 1), np.ones(len(PF)), np.arange(len(PF)).reshape(-1, 3))


def schrift(text, hoehe, d=.003, farbe='#3a1c08', maxb=.3):
    """Text als erhabene Buchstaben, Mitte im Ursprung."""
    f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 96); x0, y0, x1, y1 = f.getbbox(text); I = Image.new('L', (x1 - x0 + 24, y1 - y0 + 24)); ImageDraw.Draw(I).text((12 - x0, 12 - y0), text, 255, font=f); A = np.asarray(I, float) / 255; sk = min(hoehe / 80, maxb / A.shape[1]); m = M()
    import shapely.geometry as sg; from shapely.ops import unary_union
    ko = [approximate_polygon(c, 1.5) for c in find_contours(A, .5)]; ko = [sg.Polygon(c[:, ::-1]) for c in ko if len(c) > 4]; ko.sort(key=lambda p: -p.area); G = []
    for p in ko:
        for q in G:
            if q[0].contains(p.representative_point()): q[1].append(p); break
        else: G.append([p, []])
    import mapbox_earcut as ec
    for p, lo in G:
        ri = [np.array(p.exterior.coords)[:-1]] + [np.array(l.exterior.coords)[:-1] for l in lo]; Q = np.vstack(ri); e = np.cumsum([len(r) for r in ri]).astype(np.uint32); t = ec.triangulate_float64(Q, e).reshape(-1, 3).astype(int); X = np.stack([(Q[:, 0] - A.shape[1] / 2) * sk, (A.shape[0] / 2 - Q[:, 1]) * sk, np.full(len(Q), d)], 1); c = np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]])[:, 2]; t[c < 0] = t[c < 0][:, ::-1]
        m = m + M(X, np.tile([0, 0, 1.], (len(X), 1)), None, np.tile(lin(farbe), (len(X), 1)), None, t)
    return m


def emblem(art):
    """Motivstück für die Ecken (um den Ursprung, etwa 9 cm groß, wächst nach außen = Diagonale +x+y). Gibt (Gold, Lack, Kristall)."""
    g, l, k = M(), M(), M()
    if art == 'schloss':
        g += platte(mond2d(.040, .5, 20) @ rot(0, 0, 225)[:2, :2].T, .014, .004, c=HELLG, g=.7).t(0, 0, .030); g += platte(stern2d(5, .009, .022), .010, .002, c=HELLG, g=.7, woelb=.006).t(.014, .014, .032)
    elif art == 'wiese':
        for r_, n_, f_, z_ in ((.030, 8, '#f3e6cf', .030), (.021, 7, '#f0b7a8', .035)): 
            for i in range(n_): l += blatt(r_ * 1.35, r_ * .34, .55, 1, f_, 8).f(f_).r(0, 0, i * 360 / n_ + z_ * 700).t(0, 0, z_)
        g += kugel((.011, .011, .008), (0, 0, .043), HELLG, 12, 8)
        for i in range(9): a = i * 2.39996; g += kugel(.0022, (np.cos(a) * .0026 * i ** .5 * 1.1, np.sin(a) * .0026 * i ** .5 * 1.1, .0505), HELLG, 6, 4)
    elif art == 'portrait':
        for q_, n_ in ((.034, 9), (.024, 7)): 
            for i in range(n_): g += blatt(q_, q_ * .3, .9, 3).r(0, 0, i * 360 / n_).t(0, 0, .026 + (.034 - q_) * .7)
        k += stein(.013, .012, '#ff4a5e', 8).t(0, 0, .040)
    elif art == 'mine':
        for s_ in (1, -1):
            p = stab((0, -.040, 0), (0, .036, 0), .0042, '#6a3f1e', 8) + rohr(spline([(-.032, .024, 0), (-.012, .036, 0), (.012, .036, 0), (.032, .024, 0)], 5), lambda t: .0022 + .0055 * np.sin(t * np.pi), 8, c='#c9cdd6', g=.8); g += p.r(0, 0, s_ * 45 - 45).t(0, 0, .034 + .006 * s_)
        for a_, h_ in ((-45, .050), (-20, .036), (-70, .036), (0, .024), (-90, .024)): k += kristall(.0085, h_, '#4fe0d0').r(0, 0, a_).r(18, 0, 0).t(0, 0, .036)
    elif art == 'lava':
        for i, (a_, h_) in enumerate(((-45, .066), (-18, .050), (-72, .050), (8, .036), (-98, .036))):
            sp = spline([(0, 0, 0), (.010, h_ * .35, .006), (-.007, h_ * .7, .012), (.004, h_, .016)], 6); g += rohr(sp, lambda t: max(.0008, .0125 * (1 - t) ** .8), 10, c=HELLG if i == 0 else '#e07a2c', g=.7).r(0, 0, a_).t(0, 0, .026)
        k += stein(.012, .012, '#ff7a1e', 6).t(0, 0, .040)
    else:
        l += kugel(.019, (0, 0, .040), lambda P, N: mix('#3558b0', '#e8c070', .5 + .5 * np.sin(P[:, 1] * 700 + 2 * np.sin(P[:, 0] * 160))), 20, 14); a = np.linspace(0, TAU, 40); g += rohr(np.stack([np.cos(a) * .034, np.sin(a) * .012, np.sin(a) * .020], 1), .0026, 8, geschlossen=True, c=HELLG, g=.7).r(0, 0, -30).t(0, 0, .040); g += platte(stern2d(8, .020, .050), .008, .002, c=GOLDT, g=.6, woelb=.008).t(0, 0, .022)
    return g, l, k


def rahmen(s, art, titel, lack='#1b2a5a', edel='#7ad0ff'):
    w, h = s.w, s.h
    for fein, nur in ((1, ('voll',)), (2, ('pc',)), (0, ('q', 'fern'))): s.dazu(leisten(w, h, fein), art=GOLD, q=0.0 if fein else 1.0, nur=nur)
    for i in range(4):   # lackierte Kehle zwischen Perlstab und Eierstab
        L = (w, h)[i % 2]; x0, x1 = .0205, .037; q = np.array([[-L / 2 - x0, -x0], [L / 2 + x0, -x0], [L / 2 + x1, -x1], [-L / 2 - x1, -x1]]); q[:, 1] -= (h, w)[i % 2] / 2; P = np.c_[q, [.0125, .0125, .0235, .0235]] @ rot(0, 0, i * 90).T; m = M(P, np.tile(rot(0, 0, i * 90) @ V(0, .55, .83), (4, 1)), None, np.tile(lin(lack), (4, 1)), np.full(4, .8), np.array([[0, 2, 1], [0, 3, 2]]))
        if np.cross(P[2] - P[0], P[1] - P[0])[2] < 0: m.F = m.F[:, ::-1]
        s.dazu(m, art=LACK, starr=True)
    ex, ey = w / 2 + BR * .5, h / 2 + BR * .5; g0, l0, k0 = emblem(art)
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        S2 = lambda q: q.s_(sx, sy, 1).t(sx * (ex + .004), sy * (ey + .004), 0)
        b = platte(np.stack([np.cos(np.linspace(0, TAU, je(33, 25, 17))[:-1]), np.sin(np.linspace(0, TAU, je(33, 25, 17))[:-1])], 1) * (.062 + .006 * np.cos(np.linspace(0, TAU, je(33, 25, 17))[:-1] * 8))[:, None], .026, .008, c='#a5702a', g=.55, unten=False); a = np.linspace(0, TAU, je(33, 21, 9)); b += rohr(np.stack([np.cos(a) * .050, np.sin(a) * .050, 0 * a + .027], 1), .0042, 8, geschlossen=True, c=HELLG, g=.65); s.dazu(S2(b), art=GOLD, w=.8)
        for d_, v_ in ((0, 1), (1, -1)):   # Ranken laufen von der Ecke in beide Leisten
            z = schnecke(.030, 1.4, .0062, seite=v_, start=.4).t(-.112, .012 * 0 + .010, .030); z += rohr(spline([(-.048, .004, .030), (-.075, -.012, .040), (-.105, -.022, .044), (-.150, -.006, .050), (-.185, .010, .046), (-.205, .002, .044)], 6), lambda t: .0075 * (1 - t) + .0018, 8, c=GOLDT, g=.6)
            z += blatt(.060, .017).r(0, 0, 100).t(-.130, -.006, .042) + blatt(.046, .013).r(0, 0, 62).t(-.098, -.010, .040) + blatt(.040, .012).r(0, 0, 118).t(-.165, .000, .044)
            s.dazu(S2(z if d_ == 0 else z.mat([[0, 1, 0], [1, 0, 0], [0, 0, 1]])), art=GOLD, w=.6)
        for q, a_ in ((g0, GOLD), (l0, LACK), (k0, KRISTALL)): s.dazu(S2(q), art=a_, p=.13 * (sx + 2 * sy + 3), w=.9)
    # Krone: Kristall zwischen zwei Voluten und Blattfächer
    y = h / 2 + BR * .62; kr = M()
    for v_ in (1, -1):
        kr += schnecke(.036, 1.5, .0075, seite=v_, start=-.6).t(v_ * .072, .012, .032) + rohr(spline([(v_ * .10, -.006, .034), (v_ * .135, .010, .040), (v_ * .175, -.004, .044), (v_ * .215, -.010, .042)], 6), lambda t: .0072 * (1 - t) + .0015, 8, c=GOLDT, g=.6)
        for a_, l_ in ((24, .070), (48, .058), (78, .052)): kr += blatt(l_, l_ * .27).r(0, 0, -v_ * a_).t(v_ * .012, .016, .034)
    kr += blatt(.078, .020).t(0, .018, .032); a = np.linspace(0, TAU, je(33, 21, 11)); kr += rohr(np.stack([np.cos(a) * .024, np.sin(a) * .032, 0 * a + .046], 1), .0045, 8, geschlossen=True, c=HELLG, g=.7) + kugel((.023, .031, .012), (0, 0, .040), '#7a4a1a', 20, 10); s.dazu(kr.t(0, y, 0), art=GOLD, w=1.0); s.dazu(stein(.020, .020, edel, 8).s_(1, 1.35, 1).t(0, y, .048), art=KRISTALL, p=.2, w=3)
    # Namensschild unten
    y = -h / 2 - BR * .60; b = .15; q = recht2d(2 * b, .052, .012, je(5, 5, 2)); s.dazu(platte(q, .012, .004, c='#c89038', g=.65, unten=False).t(0, y, .048), art=GOLD, w=1.0, starr=je(0, 0, 1) == 1); pl = rohr(np.c_[np.vstack([q, q[:1]]) * [.955, .84], np.full(len(q) + 1, .0125)], .0022, 6, geschlossen=True, c=HELLG, g=.7)
    for v_ in (1, -1): pl += schnecke(.020, 1.4, .0052, seite=v_, start=2.6).t(v_ * (b + .012), 0, -.004) + kugel(.0038, (v_ * (b - .012), 0, .013), HELLG, 8, 5)
    s.dazu(pl.t(0, y, .048), art=GOLD, w=1.0); s.dazu(schrift(titel, .024, maxb=2 * b - .045).t(0, y, .0608), art=LACK, w=1.6, starr=True, nur=('voll', 'pc', 'q'))
    for i in range(14): s.dazu(karo(.0022 + .0016 * R.random(), '#ffd98a'), art=STAUB, p=(i + .5) / 14, w=1.0)
