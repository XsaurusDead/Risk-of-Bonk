"""Runenkodex: das Zauberbuch in der linken Hand. Lederband mit Goldbeschlägen, Edelsteinen und Schließen (Buch), das Instrument der rechten Seite mit drei
Glasröhren, Phiolen und Münze (Buchwerk) und die Fassung eines Zauberplatzes (Medaillon).
Aufgeschlagen liegt das Buch in xy, die Seiten schauen nach +z. Der rechte Deckel steht still; Rücken und linker Deckel drehen sich beim Zuklappen um y."""
from schmiede import *
from karte import umdreh, rund, pol, schein
from schiene import herz2d, blitz2d, tropfen2d, zahnrad
B, H, D = .150, .212, .0036        # Deckel
XG, ZG = .011, -.012               # Scharnier: Abstand von der Mitte, Innenseite der Deckel
SB, SH = .152, .198                # Seite ab der Mitte
WEIN, WEIN2, BAND = '#7a2338', '#2a0a16', '#c02238'


def seite_z(x): x = np.abs(x); return -.0016 - .0090 * np.exp(-x / .0105) - .0008 * (x / SB) ** 2   # Wölbung der Seite, gleiche Rechnung in kodex.js
def eckig(w, h, r, n=5): return recht2d(w, h, r, n)
def zu(P): return np.vstack([P, P[:1]])
def aussen(m, li):
    """Von der Ansicht auf den geschlossenen Deckel (Mitte im Ursprung, Außenseite bei z = 0) an seinen Platz am offenen Buch."""
    m = m.r(0, 180, 0); return m.t(-XG - B / 2 if li else XG + B / 2, 0, ZG - D)


def leder(w, h, muster, nu, nv, saat=3, tief='#2a0a16', hell=WEIN):
    """Lederfläche mit Prägung: muster(x, y) -> Höhe in m und Dunkelheit der Rille 0…1."""
    u, v = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(-1, 1, nv + 1), indexing='ij'); x, y = u * w / 2, v * h / 2; ho, ril = muster(x, y); P0 = np.stack([x, y, 0 * x], -1); r = rausch(P0, 210, saat, 3); r2 = rausch(P0, 620, saat + 1, 2)
    rand = np.minimum(w / 2 - np.abs(x), h / 2 - np.abs(y)); z = ho + r * .00016 + r2 * .00010 - .0022 * np.clip(1 - rand / .0036, 0, 1) ** 2.2; P = np.stack([x, y, z], -1).reshape(-1, 3); F = bau._gitter(nu + 1, nv + 1); N = normalen(P, F, None)
    if N[:, 2].mean() < 0: F = F[:, ::-1]; N = -N
    C = mix(tief, hell, np.clip(.62 + r * .32 + r2 * .18 - ril * .75 + np.clip(ho / .0009, 0, 1) * .20, 0, 1).reshape(-1)); return M(P, N, None, C, np.full(len(P), .5), F)
def beschlag(s, teil, li, vorn, sx, sy):
    """Eckbeschlag: durchbrochene Goldecke mit Blättern, Kappe um die Kante und Stein."""
    m = M(); q = np.linspace(0, np.pi / 2, je(12, 9, 4)); k = .034; f = np.vstack([[[0, 0]], [[-k, 0]], np.stack([-k + np.sin(q) * k * .86, -np.cos(q) * k * .0 - (1 - np.cos(q)) * k * .86 - .002], 1), [[0, -k]]]); f = f[::-1]
    m += platte(f, .0016, .0006, c=G1, g=.65, unten=False, woelb=.0006)
    for w_, l_ in ((225, .034), (200, .027), (250, .027), (181, .024), (269, .024)): m += blatt(l_, l_ * .27, zack=je(4, 4, 2), dick=.0012).r(0, 0, w_ - 90).t(-.012, -.012, .0010)
    if L.stufe != 'q': m += perlkette([(-k * t_, -.0024, .0021) for t_ in np.linspace(.12, .95, 11)] + [(-.0024, -k * t_, .0021) for t_ in np.linspace(.12, .95, 11)], .00085, G3, 7, 5)
    mq = quader(k * .94, .0030, D + .0032, f=je(.0007, .0006, 0), c='#8a5a24', g=.5).t(-k * .47 + .0008, .0004, -D / 2) + quader(.0030, k * .94, D + .0032, f=je(.0007, .0006, 0), c='#8a5a24', g=.5).t(.0004, -k * .47 + .0008, -D / 2); m += kugel((.0036, .0036, .0034), (-.0004, -.0004, -D / 2), G3, 12, 8)
    a = m.s_(sx, sy, 1).t(sx * B / 2, sy * H / 2, .0004); s.dazu(aussen(a, li), teil, GOLD, w=1.0); s.dazu(aussen(mq.s_(sx, sy, 1).t(sx * B / 2, sy * H / 2, .0004), li), teil, LEDER, w=1.0)
    e = Szene('x', 'x', 1, 1); fassung_stein(e, .0044, '#ff4a62' if vorn else WARM, sx * (B / 2 - .0125), sy * (H / 2 - .0125), .0030, p=.3 + .1 * sx + .2 * sy, krallen=je(6, 5, 4), n=je(10, 8, 6))
    for x in e.St: m2 = M(x['P'], x['N'], None, x['C'], x['G'], x['F']); s.dazu(aussen(m2, li), teil, x['a'], p=x['p'], q=x['q'], w=x['w'])


def baue_buch():
    s = Stueck('Buch', 'Runenkodex', 1.0, .014, art='buch'); s.teil('Ruecken', (XG, 0, ZG)); s.teil('DeckelL', (-XG, 0, ZG), (), 'Ruecken')
    for li in (True, False):
        t = 'DeckelL' if li else 0; f = eckig(B, H, .0045, je(5, 4, 2)); s.dazu(aussen(platte(f * .994, D - .0006, .0008, c=WEIN2, g=.4, unten=True).t(0, 0, -D), li), t, LEDER, w=.6)
        # Prägung: doppelter Rahmen, im Feld ein Rautennetz mit Sternen, in der Mitte bleibt Platz für das Medaillon
        def muster(x, y):
            rd = np.minimum(B / 2 - np.abs(x), H / 2 - np.abs(y)); ril = np.exp(-((rd - .0150) / .0008) ** 2) + np.exp(-((rd - .0185) / .0005) ** 2) * .8; ra = (np.abs(np.sin((x + y) * np.pi / .0165)) * np.abs(np.sin((x - y) * np.pi / .0165))) ** .5; feld = stufe(rd, .0195, .0210) * stufe(np.hypot(x, y * .93), .045 if li else .030, .049 if li else .034)
            return -.0008 * ril + feld * (ra - .55) * .0019, np.clip(ril + feld * np.clip(.42 - ra, 0, 1) * 1.7, 0, 1)
        s.dazu(aussen(leder(B, H, muster, je(96, 74, 14), je(134, 104, 20), 3 if li else 8), li), t, LEDER, w=.85)
        if L.stufe != 'q':   # Goldnägel in den Kreuzungen des Rautennetzes
            for a_ in range(-14, 15):
                for b_ in range(-14, 15):
                    x_, y_ = (a_ + b_) * .00825, (a_ - b_) * .00825
                    if min(B / 2 - abs(x_), H / 2 - abs(y_)) > .0215 and np.hypot(x_, y_ * .93) > (.050 if li else .036): s.dazu(aussen(kugel((.0011, .0011, .0008), (x_, y_, -.0008), G3, 7, 5), li), t, GOLD, w=.5)
        # Goldkordel rundum: zwei verdrehte Stränge, dazu eine feine Linie innen
        rp = eckig(B - .0118, H - .0118, .004, je(6, 4, 1)); z_ = zu(rp); lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(z_, axis=0), axis=1))]; n = je(420, 300, 40); q = np.linspace(0, lg[-1], n + 1); K = np.stack([np.interp(q, lg, z_[:, 0]), np.interp(q, lg, z_[:, 1])], 1); dr = np.gradient(K, axis=0); dr /= np.linalg.norm(dr, axis=1, keepdims=True); nr = np.stack([-dr[:, 1], dr[:, 0]], 1)
        for ph in ((0, np.pi) if L.stufe != 'q' else (0,)):
            w_ = q / lg[-1] * TAU * 72 + ph; a_ = .0007 if L.stufe != 'q' else 0; s.dazu(aussen(rohr(np.c_[K + nr * (np.cos(w_) * a_)[:, None], .0010 + np.sin(w_) * a_], .00095 if L.stufe != 'q' else .0015, je(7, 5, 3), geschlossen=True, c=G1 if ph else G3, g=.75), li), t, GOLD, w=.8)
        if L.stufe != 'q': s.dazu(aussen(rohr(np.c_[zu(eckig(B - .0335, H - .0335, .0022, 2)), np.full(len(eckig(B - .0335, H - .0335, .0022, 2)) + 1, .0002)], .00055, 6, geschlossen=True, c=G3, g=.8), li), t, GOLD, w=.6)
        for sx in (1, -1):
            for sy in (1, -1): beschlag(s, t, li, li, sx, sy)
        # Goldlinie auf der Innenseite, neben den Seiten sichtbar
        i_ = zu(eckig(B - .0052, H - .0052, .0030, je(4, 3, 1))); s.dazu(rohr(np.c_[i_ + [(-1 if li else 1) * (XG + B / 2), 0], np.full(len(i_), ZG + .0002)], .0007, je(6, 5, 3), geschlossen=True, c=G3, g=.8), t, GOLD, w=.6)
        # Seitenblock mit Goldschnitt
        k_ = je(20, 16, 6); wg = np.vstack([np.stack([np.linspace(.001, SB, je(26, 20, 7)), np.full(je(26, 20, 7), SH / 2)], 1), np.stack([np.full(je(30, 24, 6), SB), np.linspace(SH / 2, -SH / 2, je(30, 24, 6))], 1), np.stack([np.linspace(SB, .001, je(26, 20, 7)), np.full(je(26, 20, 7), -SH / 2)], 1)]); av = np.vstack([np.tile([0, 1.0], (je(26, 20, 7), 1)), np.tile([1.0, 0], (je(30, 24, 6), 1)), np.tile([0, -1.0], (je(26, 20, 7), 1))]); G_ = []; Cb = []
        for k in range(k_ + 1):
            v = (.0005 if k % 2 else -.0003) * (1 if L.stufe != 'q' else .5) + R.uniform(-.0002, .0002); zt = seite_z(wg[:, 0]) - .0004; z_ = ZG + (zt - ZG) * k / k_; G_.append(np.c_[wg + av * v, z_]); Cb.append(mix(G2, G3, np.full(len(wg), (.86 if k % 2 else .30) + R.uniform(-.1, .1))))
        P = np.concatenate(G_); F = bau._gitter(k_ + 1, len(wg)); N = normalen(P, F, None); AV = np.tile(np.c_[av, np.zeros(len(av))], (k_ + 1, 1))
        if (N * AV).sum() < 0: F = F[:, ::-1]; N = -N
        m = M(P, N, None, np.concatenate(Cb), np.full(len(P), .42), F); s.dazu(m.s_(-1, 1, 1) if li else m, t, GOLD, w=.9)
        # Spiegel (innere Deckelbespannung), falls man zwischen Block und Deckel schaut
        s.dazu(platte(eckig(B - .010, H - .010, .002, 1), .0004, 0, c=BLAU, g=.4, unten=False).t((-1 if li else 1) * (XG + B / 2), 0, ZG - .0002), t, EMAIL, w=.2)
    # ---- Vorderdeckel: Medaillon mit Saphir, Sternenkranz, Mondring, Ranken
    A = lambda m: aussen(m, True); vt = lambda n, b: s.teil(n, (-XG - B / 2, 0, ZG - D), b, 'DeckelL')
    s.dazu(A(umdreh(rund([(.0445, -.0004), (.0440, .0022), (.0420, .0036), (.0395, .0030), (.0380, .0016)], je(4, 3, 2)), je(120, 80, 28), lambda r, P: mix(G1, G3, np.clip(P[:, 2] / .0034, 0, 1)), .75, hoch=1)), 'DeckelL', GOLD, w=1.0); s.dazu(A(umdreh([(.0382, .0016), (.0300, .0010), (.0225, .0014), (.0080, .0016)], je(96, 64, 24), lambda r, P: mix(TIEF, BLAU, np.clip((r - .018) / .020, 0, 1)), .95, hoch=1)), 'DeckelL', EMAIL, w=.7)
    if L.stufe != 'q': s.dazu(A(perlkette([(*pol(.0466, i * 5), .0009) for i in range(72)], .0011, G3, 7, 5)), 'DeckelL', GOLD, w=.6); s.dazu(A(teilung(.0378, 72, .0030, .0017, .0003, .0018, G3, .0004, 6)), 'DeckelL', GOLD, w=.5)
    for i in range(24): a = i * 15 + 7.5; s.dazu(A(platte(stern2d(4, .0005, .0021 if i % 2 else .0013), .0005, 0, c=G3, g=.85, unten=False, woelb=.0005).t(*pol(.0318 if i % 2 else .0285, a), .0013)), 'DeckelL', GOLD, w=.5, nur=('voll', 'pc'))
    t = vt('Mondring', [('d', 2, -.16)])
    for i in range(8):
        a = i * 45; ph = i / 8 * TAU; g_ = kugel(.0040, (0, 0, 0), '#ffffff', je(16, 12, 7), je(10, 8, 5)); hell = .5 + .5 * np.tanh((g_.P[:, 0] * np.sin(ph) + g_.P[:, 2] * np.cos(ph)) / .0040 * 7); g_.C = mix('#0d1f4a', PERLE, hell); g_.G = np.full(len(g_.P), .6); s.dazu(A(g_.t(*pol(.0302, a), .0028)), t, EMAIL, w=1.2); s.dazu(A(ringrohr(.0047, .0007, G3, je(24, 28, 22), 5, .8).t(*pol(.0302, a), .0024)), t, GOLD, w=.8)
    t = vt('Kranz', [('d', 2, .32)]); s.dazu(A(kranz(je(24, 24, 12), .0130, .0250, .0021, .0026, .0014, G3)), t, GOLD, w=1.2); s.dazu(A(umdreh([(.0150, .0024), (.0142, .0046), (.0128, .0050), (.0116, .0040)], je(64, 40, 16), G1, .75, hoch=1)), t, GOLD, w=1)
    e = Szene('x', 'x', 1, 1); fassung_stein(e, .0112, EIS, 0, 0, .0056, p=.6, krallen=8, n=je(16, 12, 8), h=.0072, w=3.5)
    for x in e.St: s.dazu(A(M(x['P'], x['N'], None, x['C'], x['G'], x['F'])), 'DeckelL', x['a'], p=x['p'], q=x['q'], w=x['w'])
    m = scheinkarte(.052, '#1a86a4').t(-XG - B / 2, 0, ZG - D - .014); s.dazu(m, 'DeckelL', SCHEIN, p=.6, q=.052 / .128, starr=True)
    for sy in (1, -1):   # Palmetten und Ranken über und unter dem Medaillon
        m = M()
        for w_, l_ in ((0, .030), (24, .026), (-24, .026), (50, .021), (-50, .021), (78, .016), (-78, .016)): m += blatt(l_, l_ * .26, zack=je(5, 4, 2), dick=.0012).r(0, 0, w_)
        m = m.t(0, .0450, .0002)
        for sx in (1, -1): m += (ranke([(.004, .050, .0010), (.018, .060, .0016), (.036, .055, .0014), (.050, .066, .0010)], .0014, .0005) + rohr(np.stack([.0530 + np.cos(w3 := np.linspace(-2.2, 6.2, je(26, 18, 7))) * (r3 := np.linspace(.0062, .0012, len(w3))), .0705 + np.sin(w3) * r3, 0 * w3 + .0010], 1), .0006, je(7, 5, 3), c=G1, g=.65) + kugel(.0014, (.0530, .0705, .0012), G3, 8, 6) + (sum((blatt(l_, l_ * .28, zack=4, dick=.0008).r(0, 0, w_).t(x_, y_, .0010) for x_, y_, l_, w_ in ((.014, .058, .014, -30), (.024, .0600, .013, 20), (.034, .0560, .012, -160), (.042, .0590, .012, 10))), M()) if L.stufe != 'q' else M())).s_(sx, 1, 1)
        s.dazu(A(m.s_(1, sy, 1)), 'DeckelL', GOLD, w=.8); e = Szene('x', 'x', 1, 1); fassung_stein(e, .0036, '#9fb8ff', 0, sy * .0480, .0026, p=.2 if sy > 0 else .8, krallen=je(6, 5, 4), n=je(8, 8, 6))
        for x in e.St: s.dazu(A(M(x['P'], x['N'], None, x['C'], x['G'], x['F'])), 'DeckelL', x['a'], p=x['p'], q=x['q'], w=x['w'])
    # Rückdeckel: Stern mit fünf Buckeln
    A2 = lambda m: aussen(m, False); s.dazu(A2(umdreh([(.0290, -.0003), (.0280, .0022), (.0262, .0026), (.0248, .0008)], je(90, 60, 22), G1, .7, hoch=1) + platte(stern2d(8, .0110, .0240), .0022, .0008, c=G3, g=.8, unten=False, woelb=.0016) + kugel((.0070, .0070, .0050), (0, 0, .0020), G3, 20, 12)), 0, GOLD, w=.8)
    for sx in (1, -1):
        for sy in (1, -1): s.dazu(A2(kugel((.0052, .0052, .0040), (sx * .036, sy * .062, 0), G1, 16, 10) + umdreh([(.0078, -.0002), (.0070, .0012), (.0054, .0010)], je(28, 20, 10), G3, .7, hoch=1).t(sx * .036, sy * .062, 0)), 0, GOLD, w=.6)
    # ---- Rücken: gewölbt, fünf Bünde, Sterne dazwischen, Kapitalbänder
    nu, nv = je(20, 14, 6), je(120, 84, 14); u, v = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(-1, 1, nv + 1), indexing='ij'); bd = sum(np.exp(-((v * H / 2 - y_) / .0024) ** 2) for y_ in (-.066, -.033, 0, .033, .066)); x = u * (XG + .0014); z = ZG - .0026 - .0062 * np.sqrt(np.clip(1 - (u * .96) ** 2, 0, 1)) - bd * .0016 * (1 - u ** 6); P = np.stack([x, v * H / 2 * .996, z], -1); r = rausch(P, 210, 5, 3); P[..., 2] -= r * .00016; P = P.reshape(-1, 3); F = bau._gitter(nu + 1, nv + 1); N = normalen(P, F, None)
    if N[:, 2].mean() > 0: F = F[:, ::-1]; N = -N
    s.dazu(M(P, N, None, mix(WEIN2, WEIN, np.clip(.55 + r * .4 + bd * .3 - .4 * np.abs(u) ** 4, 0, 1).reshape(-1)), np.full(len(P), .5), F), 'Ruecken', LEDER, w=.8)
    for y_ in (-.066, -.033, 0, .033, .066):
        w_ = np.linspace(-1, 1, je(17, 11, 6))
        for d_ in (-.0042, .0042): s.dazu(rohr(np.stack([w_ * XG, np.full(len(w_), y_ + d_), ZG - .0029 - .0062 * np.sqrt(np.clip(1 - (w_ * .96) ** 2, 0, 1))], 1), .0007, je(7, 5, 3), c=G3, g=.8), 'Ruecken', GOLD, w=.7)
    for y_ in (-.0825, -.0495, -.0165, .0165, .0495, .0825): s.dazu(platte(stern2d(8 if L.stufe != 'q' else 4, .0024, .0060), .0010, .0003, c=G3, g=.85, unten=False, woelb=.0010).r(0, 180, 0).t(0, y_, ZG - .0085), 'Ruecken', GOLD, w=.8)
    for sy in (1, -1): s.dazu(platte(eckig(2 * XG + .0030, .0090, .001, 1), .0016, .0005, c=G1, g=.65, unten=True).r(0, 180, 0).t(0, sy * (H / 2 - .0052), ZG - .0078), 'Ruecken', GOLD, w=.6)
    # Schließen: Bügel vom hinteren Deckel über den Schnitt nach vorn (Stellung: geschlossen). Pivot an der Kante des hinteren Deckels
    XK = XG + B
    for nm, y_ in (('Schliesse1', .030), ('Schliesse2', -.030)):
        t = s.teil(nm, (XK + .0010, y_, ZG - .0010)); q = np.linspace(0, 1, je(22, 15, 7)); bahn = spline([(XK + .0012, y_, ZG - .0030), (XK + .0040, y_, ZG + .0040), (XK + .0042, y_, ZG + .0180), (XK + .0020, y_, ZG + .0262), (XK - .0060, y_, ZG + .0282), (XK - .0165, y_, ZG + .0276)], je(8, 5, 3)); quer = np.array([[-.0060, -.0009], [.0060, -.0009], [.0060, .0009], [-.0060, .0009]])
        s.dazu(rohr(bahn, 1.0, quer=quer * [.82, 1], up=(0, 1, 0), runde=False, c=WEIN, g=.45), t, LEDER, w=.8)
        for a_ in ((0, .34), (.60, 1.0)): i0, i1 = int(a_[0] * (len(bahn) - 1)), int(a_[1] * (len(bahn) - 1)) + 1; s.dazu(rohr(bahn[i0:i1], 1.0, quer=quer * [1.06, 1.7], up=(0, 1, 0), runde=False, c=G1, g=.7), t, GOLD, w=1.1)
        s.dazu(platte(np.array([[-.0110, 0], [-.0040, -.0088], [.0060, -.0070], [.0060, .0070], [-.0040, .0088]]), .0018, .0006, c=G3, g=.8, unten=True, woelb=.0008).t(XK - .0140, y_, ZG + .0280), t, GOLD, w=1.2); s.dazu(schliff(.0034, '#ff4a62', je(10, 8, 6)).t(XK - .0145, y_, ZG + .0308), t, KRISTALL, p=.5, w=2.5); s.dazu(ringrohr(.0040, .0007, G3, je(24, 16, 8), 6, .8).t(XK - .0145, y_, ZG + .0306), t, GOLD, w=.8)
        s.dazu(stab((XK + .0014, y_ - .0085, ZG - .0014), (XK + .0014, y_ + .0085, ZG - .0014), .0021, G3, je(12, 9, 6)) + kugel(.0026, (XK + .0014, y_ - .0088, ZG - .0014), G3, 10, 6) + kugel(.0026, (XK + .0014, y_ + .0088, ZG - .0014), G3, 10, 6), 0, GOLD, w=.8)
        s.dazu(A(platte(eckig(.0130, .0190, .0035, je(4, 3, 1)), .0012, .0005, c=G1, g=.65, unten=False).t(B / 2 - .0095, y_, .0006)), 'DeckelL', GOLD, w=.8)
    # Lesezeichen: drei Reiter am Schnitt, Email in Goldrahmen mit Zeichen. Pivot am Blockrand
    for i, (y_, fa) in enumerate(((.060, '#2a6fd0'), (.0, '#c0303a'), (-.060, '#2f9a5a'))):
        t = s.teil(f'Reiter{i + 1}', (SB - .004, y_, -.0050)); f = np.vstack([[[-.012, -.0140], [.0120, -.0140]], np.stack([.0120 + np.cos(a_ := np.linspace(-np.pi / 2, np.pi / 2, je(14, 10, 5))) * .0088, np.sin(a_) * .0140], 1)[1:-1], [[.0120, .0140], [-.012, .0140]]]); X0 = SB - .001
        s.dazu(platte(f, .0016, .0005, c=G1, g=.65, unten=True).t(X0, y_, -.0066), t, GOLD, w=.8); s.dazu(platte(f * [.86, .86], .0008, .0004, c=fa, g=.95, unten=False, woelb=.0006).t(X0 + .0010, y_, -.0050), t, EMAIL, w=.8); ff = zu(f * [.90, .90]); s.dazu(rohr(np.c_[ff + [X0 + .0006, y_], np.full(len(ff), -.0044)], .0007, je(7, 5, 3), geschlossen=True, c=G3, g=.8), t, GOLD, w=.8)
        if i == 0: g_ = platte(stern2d(8, .0026, .0072), .0010, .0003, c=G3, g=.9, unten=False, woelb=.0010)
        elif i == 1: g_ = platte(np.array([[-.0050, -.0060], [0, .0078], [.0050, -.0060], [0, -.0026]]), .0010, .0003, c=G3, g=.9, unten=False, woelb=.0010) + ringrohr(.0082, .0005, G3, je(28, 18, 9), 5, .8)
        else: g_ = rohr([(-.0045, -.0062, .0008), (-.0045, .0062, .0008), (.0045, -.0062, .0008), (.0045, .0062, .0008)], .0009, je(7, 5, 4), c=G3, g=.85) + kugel(.0015, (-.0045, -.0062, .0008), G3, 8, 6)
        s.dazu(g_.s_(.92, .92, 1).t(X0 + .0100, y_, -.0040), t, GOLD, w=1.0)
    # Lesebändchen: läuft durch den Falz, hängt in drei Gliedern unten heraus, daran ein Anhänger
    def band(y0, y1, z0, z1, n): y = np.linspace(y0, y1, n); return rohr(np.stack([0 * y + .0004, y, np.linspace(z0, z1, n)], 1), 1.0, quer=np.array([[-.0024, -.0002], [.0024, -.0002], [.0024, .0002], [.0012, .0009], [0, .0011], [-.0012, .0009], [-.0024, .0002]]), up=(0, 0, 1), runde=False, c=BAND, g=.8)
    e_ = s.teil('Band0', (0, 0, -.0070)); s.dazu(band(SH / 2, -SH / 2 - .002, -.0072, -.0068, je(14, 10, 4)), e_, LEDER, w=.6); y_ = -SH / 2 - .002
    for k in range(3):
        t = s.teil(f'Band{k + 1}', (0, y_, -.0068), [('s', 5, .10 + .05 * k, .23, k * -.12), ('s', 3, .06 + .05 * k, .17, .3 - k * .1)], e_); e_ = t; s.dazu(band(y_, y_ - .0170, -.0068, -.0068, je(6, 4, 2)), t, LEDER, w=.6); y_ -= .0168
    s.dazu(platte(np.array([[-.0036, .0010], [-.0036, -.0034], [0, -.0064], [.0036, -.0034], [.0036, .0010]]), .0020, .0006, c=G1, g=.7, unten=True).t(0, y_, -.0078), e_, GOLD, w=.9); s.dazu(kugel(.0016, (0, y_ - .0080, -.0068), G3, 8, 6), e_, GOLD, w=.6); s.dazu(tropfen(.0050, .0190, '#ff4a62', je(10, 8, 6)).t(0, y_ - .0090, -.0068), e_, KRISTALL, p=.35, w=2.5)
    return s


X3, UNTEN, OBEN, RR = (-.0385, 0.0, .0385), -.0085, .0500, .0082
def phiole(farbe):
    """Kleines bauchiges Fläschchen, steht aufrecht (y), Boden im Ursprung."""
    n = je(12, 10, 7)
    pr = np.array([(.0001, .0002), (.0040, .0004), (.0060, .0024), (.0065, .0052), (.0053, .0088), (.0030, .0114), (.0024, .0134)]); a = np.linspace(0, TAU, n + 1); P = np.stack([np.cos(a)[None] * pr[:, :1], np.broadcast_to(pr[:, 1:], (len(pr), n + 1)), np.sin(a)[None] * pr[:, :1]], -1).reshape(-1, 3); F = bau._gitter(len(pr), n + 1); N = normalen(P, F, None)
    if (N * (P - [0, .006, 0])).sum() < 0: F = F[:, ::-1]; N = -N
    PF = P[F].reshape(-1, 3); N4 = np.repeat(np.repeat((lambda f_: f_ / np.maximum(np.linalg.norm(f_, axis=1, keepdims=True), 1e-12))(np.cross(P[F[::2, 1]] - P[F[::2, 0]], P[F[::2, 2]] - P[F[::2, 0]])), 2, 0), 3, 0); glas = M(PF, N4, None, mix(farbe, '#ffffff', np.clip((PF[:, 1] - .0085) / .003, 0, 1) * .55), np.ones(len(PF)), np.arange(len(PF)).reshape(-1, 3)); q = np.linspace(0, TAU, je(19, 13, 7)); g = M()
    for r_, y_, d_ in ((.0029, .0128, .0008), (.0060, .0024, .0006)): g += rohr(np.stack([np.cos(q) * r_, 0 * q + y_, np.sin(q) * r_], 1), d_, je(7, 5, 3), geschlossen=True, c=G3, g=.8)
    kork = stab((0, .0130, 0), (0, .0170, 0), .0021, '#9a6a3c', je(10, 8, 6), .0028) + kugel((.0028, .0009, .0028), (0, .0170, 0), '#b07c48', 10, 6); return glas, g, kork


def baue_buchwerk():
    s = Stueck('Buchwerk', 'Instrument im Buch', 1.0, .012, art='buch'); s.extra.update(x=X3, u=UNTEN, o=OBEN, r=RR)
    # Kartusche: Goldrahmen mit Nachtemail und Sternen
    y0, y1, w = -.0365, .0800, .0625; f = np.vstack([np.stack([np.cos(a := np.linspace(-.15, np.pi + .15, je(41, 27, 11))) * w, np.sin(a) * .0150 + y1 - .0150], 1), np.stack([np.cos(b_ := np.linspace(np.pi - .15, TAU + .15, je(41, 27, 11))) * w, np.sin(b_) * .0100 + y0 + .0100], 1)]); mi = f.mean(0); fr = zu(f)
    s.dazu(platte(f, .0022, .0009, c=G1, g=.65, unten=False), art=GOLD, w=.9); s.dazu(rohr(np.c_[(fr - mi) * [.985, .990] + mi, np.full(len(fr), .0026)], .0013, je(9, 7, 4), geschlossen=True, c=G3, g=.8), art=GOLD, w=1.0); s.dazu(platte((f - mi) * [.945, .960] + mi, .0008, .0002, c=NACHT, g=.95, unten=False).t(0, 0, .0020), art=EMAIL, w=.7); zf = .0030
    if L.stufe != 'q': s.dazu(perlkette([(*((p - mi) * [.962, .974] + mi), .0030) for p in fr[::je(2, 1, 1)]], .0008, G3, 7, 5), art=GOLD, w=.6)
    for i in range(je(44, 32, 0)): x, y = R.uniform(-.056, .056), R.uniform(y0 + .006, y1 - .006); s.dazu(platte(stern2d(4, .0002, .0008 + .0009 * R.random()), .0002, 0, c=G3, g=.8, unten=False, woelb=.0002).t(x, y, zf - .0002), art=GOLD, w=.5)
    for i, x in enumerate(X3):
        n = je(20, 16, 8); w_ = np.linspace(-np.pi * .08, np.pi * 1.08, n + 1); ys = np.linspace(0, 1, je(9, 5, 2)); P = np.array([[x + np.cos(q) * RR, UNTEN + y * (OBEN - UNTEN), zf + .0022 + np.sin(q) * RR] for y in ys for q in w_]); N = np.array([[np.cos(q), 0, np.sin(q)] for y in ys for q in w_]); F = bau._gitter(len(ys), n + 1)
        if np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]) @ N[F[0, 0]] < 0: F = F[:, ::-1]
        s.dazu(M(P, N, None, np.ones((len(P), 3)), np.ones(len(P)), F), art=FLUESS, p=np.repeat(ys, n + 1), q=(i * 64 + .5) / 255, starr=True)
        for y, h, b in ((UNTEN - .0010, .0036, 1.18), (OBEN + .0010, .0036, 1.18)) + tuple((UNTEN + (OBEN - UNTEN) * q, .0011, 1.07) for q in ((.25, .5, .75) if L.stufe != 'q' else (.5,))):
            k = dreh([(RR * b * .94, -h), (RR * b, -h * .7), (RR * b * 1.05, 0), (RR * b, h * .7), (RR * b * .94, h)], je(28, 20, 10), c=G3, g=.8, hohl=False) if h > .002 else dreh([(RR * b * .97, -h * .6), (RR * b, 0), (RR * b * .97, h * .6)], je(28, 20, 10), c=G3, g=.8); s.dazu(k.t(x, y, zf + .0022), art=GOLD, w=.9)
        if L.stufe != 'q':
            for j in range(11): lg = .0030 if j % 5 == 0 else .0018; s.dazu(quader(lg, .00040, .0003, f=0, c=G3, g=.8).t(x + RR * 1.30 + lg / 2, UNTEN + (OBEN - UNTEN) * j / 10, zf + .0001), art=GOLD, w=.4, nur=('voll', 'pc'))
        y = OBEN + .0135; t = s.teil(('Herz', 'Blitz', 'Tropfen')[i], (x, y, zf + .0045), [('s', 6, .035, .9, i * .3), ('s', 4, .16, .17, i * .33)]); f_ = (herz2d(.0074, je(30, 24, 14)), blitz2d(.0092), tropfen2d(.0088, je(24, 18, 10)))[i]; far = ('#ff4a62', '#ffc23c', '#48aaff')[i]
        s.dazu(platte(f_, .0014, .0008, c=far, g=1, unten=False, woelb=.0024).t(x, y, zf + .0042), t, KRISTALL, p=.1 + i * .3, w=2.5); q_ = zu(f_) * 1.10; s.dazu(rohr(np.c_[q_, np.zeros(len(q_))] + [x, y, zf + .0046], .00070, je(7, 5, 3), geschlossen=True, c=G3, g=.8), t, GOLD, w=1.0)
        s.dazu(platte(kreis2d(.0105, je(32, 24, 12)), .0030, .0010, c=G1, g=.65, unten=False).t(x, y, zf - .0004) + ringrohr(.0098, .0007, G3, je(48, 54, 40), 5, .8).t(x, y, zf + .0027), art=GOLD, w=.8); schein(s, .0180, ('#8a1424', '#7a4e0c', '#1048a0')[i], (x, y, zf + .0070), p=i * .3)
        # Schildchen für die Zahl unter der Röhre
        s.dazu(platte(acht(.0290, .0120, .0028), .0010, .0004, c=G1, g=.65, unten=False).t(x, UNTEN - .0140, zf - .0002), art=GOLD, w=.7); s.dazu(platte(acht(.0268, .0100, .0024), .0004, 0, c=TIEF, g=.95, unten=False).t(x, UNTEN - .0140, zf + .0008), art=EMAIL, w=.5)
    # Räderwerk zwischen den Röhren
    for k, (x, r_, n, v) in enumerate(((-.0192, .0062, 14, .9), (.0192, .0062, 14, -.9))): t = s.teil(f'Rad{k}', (x, UNTEN + .004, zf), [('d', 2, v)]); s.dazu(zahnrad(r_, je(16, 14, 8), 0, .0014).t(x, UNTEN + .004, zf - .0004), t, GOLD, w=.9)
    # Fächer für die Tränke: je drei Mulden mit Goldring, darin die Phiolen; dazwischen die Münze
    for j, (fa, nm) in enumerate((('#ff3a56', 'Heil'), ('#3c9cff', 'Mana'))):
        for k in range(3):
            x = (-1 if j == 0 else 1) * (.0560 - k * .0160) if j == 0 else .0240 + k * .0160; y = -.0720; s.dazu(platte(eckig(.0140, .0215, .0040, je(5, 4, 2)), .0008, .0003, c=G1, g=.6, unten=False).t(x, y + .0082, 0), art=GOLD, w=.6); s.dazu(platte(eckig(.0122, .0197, .0034, je(5, 4, 2)), .0003, 0, c='#1a1230', g=.9, unten=False).t(x, y + .0082, .0008), art=EMAIL, w=.4)
            glas, gold, kork = phiole(fa); t = s.teil(f'{nm}{k + 1}', (x, y + .0070, .0060), [('s', 5, .05, .4, k * .3 + j * .5)]); s.dazu(glas.t(x, y, .0060), t, KRISTALL, p=.1 + k * .2, w=1.6); s.dazu(gold.t(x, y, .0060), t, GOLD, w=.8); s.dazu(kork.t(x, y, .0060), t, LEDER, w=.6); schein(s, .0150, '#7a1020' if j == 0 else '#0c3a8a', (x, y + .0060, .0100), t, p=k * .3)
    t = s.teil('Muenze', (0, -.0600, .0080), [('d', 1, 1.1)]); q = np.linspace(0, TAU, je(33, 23, 11)); m = platte(kreis2d(.0085, je(36, 26, 12)), .0016, .0005, c=G1, g=.7, unten=True).t(0, 0, -.0008) + rohr(np.stack([np.cos(q) * .0080, np.sin(q) * .0080, 0 * q], 1), .0011, je(8, 6, 4), geschlossen=True, c=G3, g=.8)
    for v in (0, 180): m += platte(stern2d(8, .0022, .0056), .0006, .0002, c=G3, g=.85, unten=False, woelb=.0006).t(0, 0, .0009).r(0, v, 0)
    s.dazu(m.t(0, -.0600, .0080), t, GOLD, w=1.2); s.dazu(platte(kreis2d(.0095, je(30, 22, 10)), .0006, .0002, c='#1a1230', g=.9, unten=False).t(0, -.0600, .0002), art=EMAIL, w=.4); s.dazu(ringrohr(.0098, .0007, G3, je(48, 54, 40), 5, .8).t(0, -.0600, .0006), art=GOLD, w=.6)
    return s


def baue_medaillon():
    """Fassung eines Zauberplatzes. Farbe der Steine und des Scheins kommt vom Zauber. p > 0.5 dreht sich."""
    s = Stueck('Medaillon', 'Zauberplatz', 1.0, .006); n = je(64, 40, 18)
    s.dazu(umdreh([(.0168, .0004), (.0120, .0000), (.0001, -.0002)], n, lambda r, P: mix(BLAU, TIEF, np.clip(r / .015, 0, 1)), .95, hoch=1).t(0, 0, .0010), art=EMAIL, p=.1, w=.8)
    s.dazu(umdreh(rund([(.0212, .0000), (.0210, .0020), (.0200, .0034), (.0186, .0036), (.0174, .0028), (.0166, .0010)], je(4, 3, 1)) if L.stufe != 'q' else [(.0212, 0), (.0200, .0034), (.0166, .0010)], n, lambda r, P: mix(G2, G3, np.clip(P[:, 2] / .0034, 0, 1)), .75, hoch=1), art=GOLD, p=.1, w=1.2)
    s.dazu(kranz(je(24, 24, 10), .0190, .0262, .0017, .0002, .0008, G3), art=GOLD, p=.8, w=1.0)
    for i in range(je(12, 12, 6)): a = i * 360 / je(12, 12, 6); s.dazu(schliff(.0013, '#ffffff', je(8, 6, 5)).t(*pol(.0193, a), .0033), art=KRISTALL, p=.1 + (i % 4) * .1, w=2)
    if L.stufe != 'q': s.dazu(perlkette([(*pol(.0163, i * 10), .0013) for i in range(36)], .00065, G3, 6, 4), art=GOLD, p=.1, w=.5)
    schein(s, .0350, '#4e4e4e', (0, 0, .0052), p=.2); return s
