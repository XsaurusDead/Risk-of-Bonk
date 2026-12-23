"""Holo-Karte: das Instrument um die Miniaturwelt (Kartenring), die Anzeigetafel dazu und die Zeichen auf der Karte.
xy = Kartenebene (y zeigt nach Norden), z nach oben. Die Karte selbst hat den Halbmesser RK; sie kommt aus holomap.js."""
from schmiede import *
SR = .128   # q des Lichtscheins: Halbmesser / SR
RK, R0, R1 = .42, .430, .486


def schein(s, r, farbe_, ort, teil=0, p=0.0): s.dazu(scheinkarte(r, farbe_).t(*ort), teil, SCHEIN, p=p, q=r / SR, starr=True)
def umdreh(prof, n, farbe=G1, g=.65, w0=0, w1=360, hoch=None):
    """Umlaufendes Profil (r, z) um die Hochachse."""
    prof = np.asarray(prof, float); a = np.radians(np.linspace(w0, w1, n + 1)); P = np.stack([np.cos(a)[:, None] * prof[None, :, 0], np.sin(a)[:, None] * prof[None, :, 0], np.broadcast_to(prof[None, :, 1], (n + 1, len(prof)))], -1).reshape(-1, 3); F = bau._gitter(n + 1, len(prof)); N = normalen(P, F, None)
    if w1 - w0 >= 360: N = N.reshape(n + 1, len(prof), 3); s = N[0] + N[-1]; s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); N[0] = N[-1] = s; N = N.reshape(-1, 3)
    mi = prof.mean(0); aus = np.stack([np.cos(a)[:, None] * (prof[None, :, 0] - mi[0]), np.sin(a)[:, None] * (prof[None, :, 0] - mi[0]), np.broadcast_to(prof[None, :, 1] - mi[1], (n + 1, len(prof)))], -1).reshape(-1, 3)
    if (N[:, 2].sum() * hoch if hoch else (N * aus).sum()) < 0: F = F[:, ::-1]; N = -N
    m = M(P, N, None, None, np.full(len(P), g), F); m.C = farbe(np.broadcast_to(prof[None, :, 0], (n + 1, len(prof))).reshape(-1), P) if callable(farbe) else np.tile(lin(farbe), (len(P), 1)); return m
def rund(pts, n=5):
    """Profil mit weichen Ecken."""
    return spline(np.c_[np.asarray(pts, float), np.zeros(len(pts))], n)[:, :2]
def pol(r, w): return np.cos(np.radians(w)) * r, np.sin(np.radians(w)) * r


def baue_kartenring():
    s = Stueck('Kartenring', 'Kartenring', 1.0, .020, art='ring', r=RK); n = je(240, 144, 60)
    # Hauptring: außen Wulst, Emailkehle mit Goldsternen, innen Perlkante
    aussen = [(R1 - .012, -.0050), (R1 - .010, .0040), (R1 - .006, .0078), (R1 + .000, .0088), (R1 + .006, .0070), (R1 + .009, .0020), (R1 + .008, -.0050), (R1 + .002, -.0105), (R1 - .008, -.0110), (R1 - .012, -.0050)]
    innen = [(R0 - .0045, -.0080), (R0 - .0050, .0000), (R0 - .0020, .0056), (R0 + .0030, .0066), (R0 + .0072, .0042), (R0 + .0080, -.0020), (R0 + .0030, -.0100), (R0 - .0045, -.0080)]
    s.dazu(umdreh(rund(aussen, je(5, 3, 1)) if L.stufe != 'q' else aussen[::2] + aussen[-1:], n, lambda r, P: mix(mix(G2, G1, np.clip((P[:, 2] + .008) / .012, 0, 1)), G3, np.clip((P[:, 2] - .005) / .004, 0, 1) * .8)), art=GOLD, w=1.0)
    s.dazu(umdreh(rund(innen, je(5, 3, 1)) if L.stufe != 'q' else innen[::2] + innen[-1:], n, lambda r, P: mix(mix(G2, G1, np.clip((P[:, 2] + .006) / .009, 0, 1)), G3, np.clip((P[:, 2] - .003) / .003, 0, 1) * .8)), art=GOLD, w=1.0)
    s.dazu(umdreh([(R0 + .0070, .0008), (R0 + .0140, -.0006), ((R0 + R1) / 2, -.0010), (R1 - .0160, -.0006), (R1 - .0095, .0014)], n, lambda r, P: mix(TIEF, BLAU, np.clip(np.abs(r - (R0 + R1) / 2) / .020, 0, 1) ** 1.5), .95, hoch=1), art=EMAIL, w=.6)
    s.dazu(umdreh([(R1 - .0095, -.0070), (R0 + .0070, -.0070)], n, G2, .4, hoch=-1), art=GOLD, w=.3)
    if L.stufe != 'q': s.dazu(perlkette([(*pol(R0 + .0105, i * 360 / 180), .0020) for i in range(180)], .0017, G3, je(8, 6, 5), je(5, 4, 4)), art=GOLD, w=.5)
    if L.stufe != 'q': s.dazu(teilung(R1 - .0118, 360, .0075, .0040, .00045, .0012, G3, .0006, 5), art=GOLD, w=.5)
    if L.stufe != 'q':
        for i in range(48):
            for v in (-1, 1): s.dazu(kugel(.0011, (*pol((R0 + R1) / 2 - .001 + v * .0052, i * 7.5), 0), G3, 7, 5), art=GOLD, w=.4)
    for i in range(je(48, 48, 24)):   # Sterne im Email
        a = (i + .5) * 360 / je(48, 48, 24); s.dazu(platte(stern2d(8 if i % 2 else 4, .0026 if i % 2 else .0016, .0100 if i % 2 else .0066), .0009, 0, c=G3, g=.85, unten=False, woelb=.0012).r(0, 0, a).t(*pol((R0 + R1) / 2 - .001, a), -.0006), art=GOLD, w=.6)
    # 60 Steine: der Nebel-Timer. Reihenfolge ab Norden im Uhrzeigersinn, q ≈ 0.3 sagt dem Shader: an, solange p unter dem Füllstand liegt
    for i in range(60):
        a = 90 - (i + .5) * 6; gross = i % 5 == 0; r_ = .0112 if gross else .0076; x, y = pol(R1 + .0225, a); f = M(); q = np.linspace(0, TAU, je(21, 13, 7)); f += rohr(np.stack([np.cos(q) * r_ * 1.16, np.sin(q) * r_ * 1.16, 0 * q], 1), r_ * .20, je(7, 5, 3), geschlossen=True, c=G3, g=.8)
        if L.stufe != 'q': f += sum((rohr([(np.cos(z_) * r_ * 1.28, np.sin(z_) * r_ * 1.28, -r_ * .1), (np.cos(z_) * r_ * 1.2, np.sin(z_) * r_ * 1.2, r_ * .3), (np.cos(z_) * r_ * .9, np.sin(z_) * r_ * .9, r_ * .46)], lambda u: r_ * (.13 - .05 * u), 6, c=G3, g=.8) for z_ in np.arange(4) * TAU / 4 + .785), M())
        if L.stufe != 'q': f += umdreh([(r_ * 1.2, -.001), (r_ * .8, -.0050), (0.0001, -.0060)], je(16, 10, 6), G1, .6)
        f += quader(.0130, .0070 if gross else .0045, .0040, f=.0006 if L.stufe != 'q' else 0, c=G1, g=.6).r(0, 0, a).t(*[-v for v in pol(.0135, a)], -.0030); s.dazu(f.t(x, y, .0006), art=GOLD, w=.8)
        s.dazu(schliff(r_, '#ffffff', je(8, 8, 6), r_ * .75).t(x, y, .0008), art=KRISTALL, p=(i + .5) / 60, q=.30, w=2.5)
    # Himmelsrichtungen: im Norden ein großer Stern mit Saphir, sonst Palmetten; dazwischen Blattranken
    for k in range(4):
        a = 90 - k * 90; m = M(); nord = k == 0; d = R1 + (.040 if not nord else .044)
        for w_, l_ in (((0, .100), (22, .074), (-22, .074), (46, .058), (-46, .058), (72, .046), (-72, .046), (100, .036), (-100, .036)) if nord else ((0, .066), (26, .052), (-26, .052), (54, .040), (-54, .040), (84, .032), (-84, .032))): m += blatt(l_, l_ * .27, zack=je(5, 4, 2), dick=.0022).r(0, 0, w_)
        m += platte(kreis2d(.0205 if nord else .0155, je(32, 24, 12)), .0060, .0018, c=G1, g=.65, unten=False).t(0, 0, -.0010); s.dazu(m.r(0, 0, a - 90).t(*pol(d, a), .0010), art=GOLD, w=.9)
        fassung_stein(s, .0145 if nord else .0104, EIS if nord else '#9fb8ff', *pol(d, a), .0062, p=.1 + k * .2, krallen=je(6, 6, 4), n=je(12, 8, 6))
        if nord: schein(s, .050, '#1c7f9a', (*pol(d, a), .012), p=.1)
    if L.stufe != 'q':
        for k in range(8):
            a = 45 + (k // 2) * 90; v = 1 if k % 2 else -1; m = ranke([(.004 * v, .004, .003), (.030 * v, .022, .006), (.062 * v, .010, .007), (.094 * v, .020, .005)], .0036, .0010) + schnecke(.0105, 1.4, .0022, seite=v, start=2.0).t(.102 * v, .023, .004)
            for x_, y_, l_, w_ in ((.014, .012, .034, 10), (.030, .021, .032, -20), (.044, .018, .026, -150), (.056, .013, .030, -30), (.074, .011, .024, 12), (.086, .015, .022, -40)): m += blatt(l_, l_ * .28, zack=je(5, 4, 2), dick=.0016).r(0, 0, w_ * v).t(x_ * v, y_, .003)
            P_ = m.P.copy(); w_ = np.radians(a) - P_[:, 0] / (R1 + .034); r_ = R1 + .034 + P_[:, 1]; m.P = np.stack([np.cos(w_) * r_, np.sin(w_) * r_, P_[:, 2]], 1); d_ = w_ - np.pi / 2; N_ = m.N.copy(); m.N = np.stack([np.cos(d_) * N_[:, 0] - np.sin(d_) * N_[:, 1], np.sin(d_) * N_[:, 0] + np.cos(d_) * N_[:, 1], N_[:, 2]], 1)
            s.dazu(m.t(0, 0, -.0020), art=GOLD, w=.8)
        for k in range(4): a = 45 + k * 90; s.dazu(sum((blatt(l_, l_ * .27, zack=je(5, 4, 2), dick=.0018).r(0, 0, w_) for w_, l_ in ((0, .050), (30, .038), (-30, .038))), M()).r(0, 0, a - 90).t(*pol(R1 + .036, a), 0), art=GOLD, w=.8); fassung_stein(s, .0085, WARM, *pol(R1 + .038, a), .0050, p=.15 + k * .2, krallen=je(6, 4, 4), n=je(10, 8, 6))
    # Gradring: dreht sich langsam außen herum, mit Mondphasen
    t = s.teil('Gradring', (0, 0, 0), [('d', 2, .035)]); ra = .585; s.dazu(umdreh([(ra - .0100, -.0135), (ra - .0092, -.0085), (ra - .0066, -.0072), (ra - .0050, -.0088), (ra + .0050, -.0088), (ra + .0066, -.0072), (ra + .0092, -.0085), (ra + .0100, -.0135), (ra + .0060, -.0160), (ra - .0060, -.0160), (ra - .0100, -.0135)], n, lambda r, P: mix(G2, G3, np.clip((P[:, 2] + .0100) / .0026, 0, 1)), .65), t, GOLD, w=.8)
    for i in range(12):
        a = i * 30; x, y = pol(ra, a); ph = i / 12 * TAU; g_ = kugel(.0125, (0, 0, 0), '#ffffff', je(20, 14, 8), je(12, 9, 5)); hell = .5 + .5 * np.tanh((g_.P[:, 0] * np.sin(ph) + g_.P[:, 2] * np.cos(ph)) / .0125 * 7); g_.C = mix('#0d1f4a', PERLE, hell); g_.G = np.full(len(g_.P), .6); s.dazu(g_.t(x, y, -.0050), t, EMAIL, w=1.2)
        q = np.linspace(0, TAU, je(25, 17, 9)); s.dazu(rohr(np.stack([np.cos(q) * .0148, np.sin(q) * .0148, 0 * q], 1), .0021, je(7, 5, 3), geschlossen=True, c=G3, g=.8).t(x, y, -.0062), t, GOLD, w=.8)
        if L.stufe != 'q':
            for j in range(1, 6): s.dazu(platte(stern2d(4, .0011, .0058 if j == 3 else .0036), .0008, 0, c=G3, g=.85, unten=False, woelb=.0008).t(ra, 0, -.0088).r(0, 0, a + j * 5), t, GOLD, w=.4)
    # Korb darunter: sechs Bögen laufen zum Kristall, darum zwei Reifen
    for k, (nm, v) in enumerate((('Korb1', .05), ('Korb2', -.07))):
        t = s.teil(nm, (0, 0, 0), [('d', 2, v)])
        for j in range(3):
            w = np.linspace(.02, .93, je(30, 20, 8)); a = j * 120 + k * 60; r_ = (.440 if k else .452) * np.cos(w * np.pi / 2) ** .62; z_ = -.018 - (.245 if k else .262) * np.sin(w * np.pi / 2) ** 1.25; pf = np.stack([np.cos(np.radians(a + w * 34 * (1 if k else -1))) * r_, np.sin(np.radians(a + w * 34 * (1 if k else -1))) * r_, z_], 1); s.dazu(rohr(pf, lambda u: .0052 - .0020 * u, je(9, 7, 4), c=G1, g=.65), t, GOLD, w=.8)
            if L.stufe != 'q': s.dazu(perlkette(pf[3::je(4, 3, 3)], .0072, G3, 8, 6), t, GOLD, w=.6)
        q = np.linspace(0, TAU, je(61, 41, 17)); r_ = .300 if k else .190; s.dazu(rohr(np.stack([np.cos(q) * r_, np.sin(q) * r_, 0 * q - (.200 if k else .247)], 1), .0042, je(10, 8, 4), geschlossen=True, c=G3, g=.75), t, GOLD, w=.7)
    # Projektionskristall mit Goldfassung
    t = s.teil('Kristall', (0, 0, -.315), [('d', 2, .5), ('s', 2, .008, .35, 0)]); m_ = je(10, 8, 6); s.dazu(tropfen(.026, .070, EIS, m_).r(90, 0, 0).t(0, 0, -.310), t, KRISTALL, p=.6, w=3); s.dazu(tropfen(.026, .034, EIS, m_).r(-90, 0, 0).t(0, 0, -.312), t, KRISTALL, p=.4, w=3)
    s.dazu(umdreh([(.0265, -.004), (.0300, -.002), (.0305, .002), (.0265, .004)], je(40, 28, 10), G3, .8).t(0, 0, -.330), t, GOLD, w=.9); schein(s, .105, '#1a86a4', (0, 0, -.325), p=.6)
    # Zeiger auf dem Ring: Blickrichtung (Rose) und Richtung zum Ziel (Weiß)
    for nm, fa, gr in (('Blick', '#ff48c8', 1.35), ('Ziel', '#ffffff', 1.1)):
        t = s.teil(nm, (0, 0, 0)); m = platte(np.array([[-.0105, -.0065], [0, .0165], [.0105, -.0065], [0, -.0015]]) * gr, .0032, .0010, c=G3, g=.85, unten=False, woelb=.0014).t(0, R0 + .024, .0062); s.dazu(m, t, GOLD, w=1.4); s.dazu(platte(np.array([[-.0052, -.0028], [0, .0098], [.0052, -.0028], [0, -.0002]]) * gr, .0020, .0008, c=fa, g=1, unten=False, woelb=.0022).t(0, R0 + .024, .0094), t, KRISTALL, p=.2, w=2.5); schein(s, .017 * gr, '#8a1666' if nm == 'Blick' else '#4a6a7a', (0, R0 + .024, .0125), t, p=.3)
    # Sonne und Mond auf ihrer Bahn um die Karte
    t = s.teil('Sonne', (0, 0, 0)); s.dazu(kranz(je(16, 16, 8), .0150, .0275, .0034, 0, .0018, G3), t, GOLD, w=1.3); s.dazu(kugel(.0148, (0, 0, 0), '#ffce5e', je(28, 20, 10), je(18, 12, 7)), t, GLUT, p=.2, w=1.2); schein(s, .062, '#8a5410', (0, 0, 0), t, p=.2)
    t = s.teil('Mond', (0, 0, 0)); s.dazu(platte(mond2d(.0185, .45, je(30, 24, 12)), .0056, .0020, c=PERLE, g=.85, unten=True, woelb=.002).r(90, 0, 0), t, SILBER, w=1.4); s.dazu(platte(stern2d(4, .0018, .0066), .0020, .0004, c='#ffffff', g=.9, unten=True, woelb=.001).r(90, 0, 0).t(.0085, 0, 0), t, KRISTALL, p=.7, w=2); schein(s, .050, '#2a4c80', (0, 0, 0), t, p=.6)
    return s


def baue_kartenschild():
    """Schwebende Anzeige für den Nebel: Goldrahmen, Emailgrund. Die Schrift legt das Spiel davor. Bildebene xy."""
    s = Stueck('Kartenschild', 'Kartenanzeige', 1.0, .010, w=.268, h=.094); w, h = .268, .094; f = acht(w, h, .018); s.dazu(platte(f, .0060, .0016, c=NACHT, g=.95, unten=True).t(0, 0, -.0060), art=EMAIL, w=.5)
    zu = np.vstack([f, f[:1]]); dicht = np.concatenate([np.linspace(a, b, je(9, 6, 2))[:-1] for a, b in zip(zu[:-1], zu[1:])] + [zu[-1:]])
    s.dazu(rohr(np.c_[dicht, np.zeros(len(dicht))], .0042, je(12, 9, 5), geschlossen=True, c=G1, g=.7), art=GOLD, w=1); s.dazu(rohr(np.c_[dicht * [.962, .895], np.full(len(dicht), .0012)], .0013, je(8, 6, 4), geschlossen=True, c=G3, g=.8), art=GOLD, w=.7)
    if L.stufe != 'q': s.dazu(perlkette([(*p, .0040) for p in dicht[::je(2, 2, 2)]], .0017, G3, 8, 5), art=GOLD, w=.6)
    for sx in (1, -1):
        m = M()
        for w_, l_ in ((0, .040), (28, .030), (-28, .030), (58, .022), (-58, .022)): m += blatt(l_, l_ * .27, zack=je(4, 4, 2), dick=.0014).r(0, 0, w_)
        s.dazu(m.r(0, 0, -90 * sx).t(sx * (w / 2 + .002), 0, .0004), art=GOLD, w=.9); fassung_stein(s, .0070, EIS, sx * (w / 2 + .003), 0, .0040, p=.2 if sx > 0 else .7, krallen=je(6, 6, 4), n=je(8, 8, 6))
    k = M()
    for w_, l_ in ((0, .034), (30, .026), (-30, .026), (60, .022), (-60, .022), (88, .020), (-88, .020)): k += blatt(l_, l_ * .28, zack=je(4, 4, 2), dick=.0014).r(0, 0, w_)
    s.dazu(k.t(0, h / 2 + .001, .0004), art=GOLD, w=.9); t = s.teil('Stern', (0, h / 2 + .006, .006), [('d', 2, .5)]); s.dazu(platte(stern2d(8, .0045, .0125), .0030, .0008, c=G3, g=.85, unten=False, woelb=.0018).t(0, h / 2 + .006, .0040), t, GOLD, w=1.2); s.dazu(schliff(.0050, '#ffffff', je(8, 8, 6)).t(0, h / 2 + .006, .0072), t, KRISTALL, p=.4, q=1.0, w=2.5); schein(s, .030, '#7a4a10', (0, h / 2 + .006, .010), p=.4)
    for x_ in (-.09, 0, .09): s.dazu(kette((x_, -h / 2 - .003, 0), (x_, -h / 2 - .014, 0), je(3, 3, 2), .0009) + kugel(.0024, (x_, -h / 2 - .003, 0), G3, 8, 5), art=GOLD, w=.5); t = s.teil(f'Tropfen{round(x_ * 100)}', (x_, -h / 2 - .014, 0), [('s', 5, .16, .27, x_ * 9), ('s', 3, .10, .21, x_ * 5)]); s.dazu(tropfen(.0048, .017, EIS if not x_ else '#9fb8ff', je(8, 8, 6)).t(x_, -h / 2 - .014, 0), t, KRISTALL, p=.4 + x_, w=2.5)
    return s


# ---------------------------------------------------------------- Zeichen auf der Karte. Fuß im Ursprung, z nach oben. p > 0.5: dreht sich
def dachform(w, d, h, r=6):
    a = np.linspace(0, np.pi, r + 1); return np.stack([np.cos(a) * w / 2, np.sin(a) * h], 1)
def baue_kartentruhe():
    s = Stueck('Kartentruhe', 'Truhe', 1.0, .004); B, T_, H_ = .0190, .0130, .0068; z0 = .0105
    k = quader(B, T_, H_, f=je(.0009, .0008, 0), c='#7a4420', g=.4).t(0, 0, H_ / 2); a = np.linspace(0, np.pi, je(17, 11, 6)); pr = np.vstack([np.stack([np.cos(a) * T_ / 2, np.sin(a) * .0058], 1)]); d = platte(pr, B, .0005, c='#8c5026', g=.4, unten=True).r(90, 0, 0).r(0, 0, 90).t(-B / 2, 0, H_)
    d = d.t(*[-(d.P[:, 0].min() + d.P[:, 0].max()) / 2, 0, 0]); s.dazu((k + d).t(0, 0, z0), art=LEDER, p=.8, w=1)
    for x in (-B * .36, 0, B * .36):
        w = .0026 if x else .0036; b = quader(w, T_ * 1.06, H_, f=0, c=G1, g=.7).t(x, 0, H_ / 2); q = np.stack([np.zeros(len(a)), np.cos(a) * T_ * .53, np.sin(a) * .0063 + H_], 1); b += rohr(q, 1.0, quer=np.array([[-w / 2, -.0003], [w / 2, -.0003], [w / 2, .0004], [-w / 2, .0004]]), up=(1, 0, 0), runde=False, c=G3, g=.75).t(x, 0, 0); s.dazu(b.t(0, 0, z0), art=GOLD, p=.8, w=1.2)
    for sx in (1, -1): s.dazu(quader(.0011, T_ * 1.08, H_ * 1.02, f=0, c=G1, g=.7).t(sx * B / 2, 0, H_ / 2 + z0), art=GOLD, p=.8, w=.9)
    s.dazu(quader(B * 1.05, T_ * 1.09, .0013, f=.0003 if L.stufe != 'q' else 0, c=G3, g=.8).t(0, 0, H_ + z0), art=GOLD, p=.8, w=1)
    for v in (1, -1): s.dazu(schliff(.0021, '#ffffff', je(8, 6, 5)).r(-90 * v, 0, 0).t(0, v * T_ * .545, H_ + z0), art=KRISTALL, p=.8, w=2)
    s.dazu(umdreh([(.0085, .0004), (.0098, .0012), (.0112, .0004)], je(36, 24, 12), G1, .7), art=GOLD, p=.2, w=.8); schein(s, .026, '#a06a14', (0, 0, z0 + .006), p=.3); return s
def baue_kartenfreund():
    s = Stueck('Kartenfreund', 'Mitspieler', 1.0, .004); s.dazu(umdreh([(.0078, 0), (.0080, .0010), (.0074, .0018), (.0052, .0024), (.0030, .0042), (.0025, .0064), (.0034, .0072), (.0044, .0080), (.0034, .0088), (.0001, .0090)], je(32, 24, 10), lambda r, P: mix(G1, G3, np.clip(P[:, 2] / .009, 0, 1)), .75), art=GOLD, p=.2, w=1.2)
    k = lambda pr, n_: sum((M(P_ := np.array([[*pol(pr[a][0], b * 360 / n_ + a * 180 / n_), pr[a][1]] for a, b in q_]), np.tile((lambda f_: f_ / np.linalg.norm(f_))(np.cross(P_[1] - P_[0], P_[2] - P_[0])), (3, 1)), None, np.tile(lin('#ffffff') * (.75 + .25 * R.random()), (3, 1)), np.ones(3), np.array([[0, 1, 2]])) for a_ in range(len(pr) - 1) for b_ in range(n_) for q_ in ([(a_, b_), (a_, b_ + 1), (a_ + 1, b_)], [(a_, b_ + 1), (a_ + 1, b_ + 1), (a_ + 1, b_)])), M())
    s.dazu(k([(.0012, .0088), (.0050, .0112), (.0068, .0158), (.0050, .0214), (.0018, .0242)], je(9, 8, 6)), art=KRISTALL, p=.8, w=2); s.dazu(k([(.0010, .0246), (.0042, .0270), (.0046, .0296), (.0026, .0328), (.0002, .0336)], je(9, 8, 6)), art=KRISTALL, p=.8, w=2)
    for i in range(3): s.dazu(umdreh([(.0116, .0004), (.0126, .0014), (.0137, .0004)], je(14, 10, 5), '#ffffff', 1.0, i * 120 + 10, i * 120 + 100, hoch=1), art=KRISTALL, p=.8, w=.8)
    schein(s, .024, '#2c6a22', (0, 0, .018), p=.3); return s
def baue_kartenich():
    """Der eigene Pfeil: rosa Kristall in Goldfassung, Spitze nach +y."""
    s = Stueck('Kartenich', 'Eigener Standort', 1.0, .005); f = np.array([[-.0150, -.0130], [0, .0240], [.0150, -.0130], [0, -.0055]]); t = s.teil('Pfeil', (0, 0, .020), [('s', 2, .0022, .55, 0)]); z = .020
    s.dazu(platte(f * 1.10, .0044, .0012, c=G1, g=.7, unten=True).t(0, 0, z - .0022), t, GOLD, w=1); fr = np.vstack([f, f[:1]]) * 1.08; s.dazu(rohr(np.c_[fr, np.full(5, z + .0024)], .0014, je(9, 7, 4), geschlossen=True, c=G3, g=.85), t, GOLD, w=1.2)
    m = platte(f * .93, .0036, .0016, c='#ff3cc0', g=1, unten=False, woelb=.0052); hz = np.clip((m.P[:, 2] - .002) / .006, 0, 1); lk = np.clip(.5 + m.P[:, 0] / .012, 0, 1); m.C = mix(mix('#c01088', '#ff48c4', lk), '#ffc8f0', hz * .75); s.dazu(m.t(0, 0, z + .0012), t, GLUT, p=.2, w=3); s.dazu(perlkette([(*(q_[:2]), z + .0030) for q_ in np.c_[np.vstack([f[k] + (f[(k + 1) % 4] - f[k]) * u_ for k in range(4) for u_ in np.linspace(0, 1, je(9, 7, 3))[:-1]]) * 1.20, np.zeros(4 * (je(9, 7, 3) - 1))]], .0011, G3, 7, 5), t, GOLD, w=.6); schein(s, .036, '#6a0c50', (0, 0, z + .006), t, p=.3)
    t = s.teil('Kreis', (0, 0, 0), [('d', 2, -.6)])
    for i in range(3): s.dazu(umdreh([(.0230, .0006), (.0250, .0022), (.0272, .0006)], je(24, 16, 6), '#ff5ccc', 1.0, i * 120 + 12, i * 120 + 98, hoch=1), t, GLUT, p=.4, w=1)
    return s
def zacke(d, l, r, farbe='#ffffff', n=4, w0=.785):
    """Geschliffene Spitze vom Ursprung in Richtung d."""
    d = V(*d) / np.linalg.norm(d); u = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.arange(n) * TAU / n + w0; K = np.cos(a)[:, None] * u * r + np.sin(a)[:, None] * v * r; P = []
    for i in range(n): P += [K[i], K[(i + 1) % n], d * l]
    P = np.array(P); F = np.arange(3 * n).reshape(-1, 3); fn = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); fl = (fn * P.reshape(-1, 3, 3).mean(1)).sum(1) < 0; F[fl] = F[fl][:, ::-1]; fn[fl] *= -1; return M(P, np.repeat(fn, 3, 0), None, np.repeat(lin(farbe)[None] * (.8 + .4 * R.random((n, 1))), 3, 0).clip(0, 1), np.ones(3 * n), F)
def baue_kartenstern():
    """Ziel der Ebene: geschliffener Kristallstern über einem Goldring."""
    s = Stueck('Kartenstern', 'Ziel', 1.0, .005); z = .040; m = M(); g = M()
    for d, l in (((0, 0, 1), .0230), ((0, 0, -1), .0230), ((1, 0, 0), .0165), ((-1, 0, 0), .0165), ((0, 1, 0), .0165), ((0, -1, 0), .0165)): m += zacke(d, l, .0054)
    for x_ in (1, -1):
        for y_ in (1, -1):
            for z_ in (1, -1): g += zacke((x_, y_, z_), .0112, .0032, G3)
    s.dazu(m.t(0, 0, z), art=KRISTALL, p=.8, w=3); s.dazu(g.t(0, 0, z), art=GOLD, p=.8, w=2); an = np.linspace(0, TAU, je(49, 33, 17))
    for r_, zz, d_ in ((.0175, .0012, .0012), (.0205, .0008, .0007)): s.dazu(rohr(np.stack([np.cos(an) * r_, np.sin(an) * r_, 0 * an + zz], 1), d_, je(8, 6, 4), geschlossen=True, c=G1, g=.75), art=GOLD, p=.2, w=.9)
    for i in range(je(12, 12, 6)): s.dazu(schliff(.0019, '#ffffff', 6).t(*pol(.0191, i * 360 / je(12, 12, 6)), .0010), art=KRISTALL, p=.8, w=2)
    schein(s, .050, '#5a7484', (0, 0, z), p=.4); return s
def baue_kartenboss():
    """Bosswappen: gehörnter Schädel mit glühenden Augen über einem Dornenring."""
    s = Stueck('Kartenboss', 'Bosswappen', 1.0, .005); z = .030; T = Ton(.0016); T.ei((0, 0, z), (.0088, .0092, .0086)).ei((0, -.0035, z - .0062), (.0058, .0052, .0046)); [T.ei((v * .0036, -.0082, z + .0002), (.0027, .0030, .0026), minus=True, k=.0008) for v in (1, -1)]; T.ei((0, -.0092, z - .0038), (.0010, .0020, .0016), minus=True, k=.0005); [T.kap((x, -.0075, z - .0092), (x, -.0068, z - .0118), .0011, .0008, k=.0006) for x in (-.0030, -.0010, .0010, .0030)]
    m = T.netz(je(.00055, .0007, .0009), je(5200, 2600, 500)); m.C = mix('#8a5a3a', '#fff0d0', np.clip((m.P[:, 2] - z) / .012 + .62, 0, 1)); m.G = np.full(len(m.P), .55); s.dazu(m, art=EMAIL, p=.2, w=1.5)
    for v in (1, -1):
        s.dazu(rohr(spline([(v * .0060, 0, z + .0050), (v * .0125, .0010, z + .0082), (v * .0165, .0000, z + .0150), (v * .0140, -.0030, z + .0215)], je(8, 6, 3)), lambda u: .0027 * (1 - u) ** .8 + .0002, je(10, 8, 5), c='#3a1a22', g=.7), art=EMAIL, p=.2, w=1.3); s.dazu(kugel(.0019, (v * .0036, -.0066, z + .0002), '#ff5a20', 8, 6), art=GLUT, p=.2)
        if L.stufe != 'q': s.dazu(ringrohr(.0030, .0006, G3, 14, 5, .8).r(0, v * 55, 0).t(v * .0100, .0006, z + .0070), art=GOLD, p=.2, w=.6)
    s.dazu(umdreh([(.0165, .0004), (.0180, .0024), (.0202, .0004)], je(48, 32, 14), '#7a1c1c', .8), art=EMAIL, p=.2, w=.9)
    for i in range(12): x, y = pol(.0200, i * 30); s.dazu(rohr([(0, 0, 0), (0, .0058 if i % 2 else .0088, .0016)], lambda u: .0019 * (1 - u) + .0001, je(6, 5, 4), c=G1, g=.7).r(0, 0, i * 30 - 90).t(x, y, .0008), art=GOLD, p=.8, w=.8)
    schein(s, .046, '#8a2208', (0, 0, z), p=.4); return s
