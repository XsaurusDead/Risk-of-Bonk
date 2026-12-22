"""Schloss, Teil 4: Hof, Ruine, Portalbogen."""
from m_burg_zier import *
from m_burg_zier import _netz, _rahmen, _bogenlinie, _kipp


def ringpflaster(r0, r1, y, reihen, feld, seed, farben, **k):
    """Pflaster im Kreis: Steinhaut um den Mittelpunkt gebogen."""
    rm = (r0 + r1) / 2; ort = lambda s, q, t: np.stack([np.sin(-s / rm) * (r0 + q), y + t, np.cos(-s / rm) * (r0 + q)], -1)
    return steinhaut(ort, TAU * rm, r1 - r0, reihen, feld, seed, farben, umlauf=True, hinten=False, **k)


@modell('Hof', 'Schlosshof', 'Schloss', 'NZ_Hof', stufen=2, ao=0.10, note='Rundes Hofpflaster mit Runenring, zwölf eingelegten Schneeflocken, Kristallzinnen und verwehtem Rand; Eissplitter schweben über dem Ring')
def hof(a):
    v = S.art == 'voll'; sch = lambda r, y, c, n: dreh([(r, y), (0, y)], n, 'eisstein', c, hart=30, laengs=False, skal=0.06)
    if fern():
        n = je(pcf=22, qf=14); fl, dk = '#cdd1d6', '#aab1bb'
        a += felder([(17.0, -0.3, 17.0, 0.02, HELL_ST[1]), (17.0, 0.02, 16.3, 0.10, SCHNEE[2]), (16.3, 0.10, 16.25, 0.33, NAVY_ST[1]), (16.25, 0.33, 15.6, 0.33, SCHNEE[2]), (15.6, 0.33, 15.5, 0.02, NAVY_ST[1]), (15.5, 0.02, 13.7, 0.02, fl), (13.7, 0.02, 10.9, 0.02, dk), (10.9, 0.02, 5.6, 0.02, fl), (5.6, 0.02, 0, 0.02, '#8d95a2')], n, 4, 0.06) + flachring(13.7, 14.0, 0.03, 0.03, CYAN, 'metall', n / S.q, 0, 'aqua')
        a += sum((kristall(0.2, 1.3, 4, 'aqua', CYAN).t(0, 0.7, 15.1).r(0, 360 * i / je(pcf=12, qf=8), 0) for i in range(je(pcf=12, qf=8))), M()); return
    a += sch(15.52, 0.0, '#737c8a', je(voll=72, pc=48 / .62, q=36 / .3))   # Grund unter den Fugen
    fl = ['#d6d9dc', '#c6cad0', '#e2e4e6', '#ced3d8', '#babfc8']; dk = ['#b2b8c2', '#a5acb7', '#bcc2cb', '#9ba3af']; k = dict(vor=0.014, tiefe=0.03, zelle=0.75, rau=0.004, moertel='#5f6877')   # grauer Eisstein wie die Mauern; der Himmel färbt liegende Flächen von selbst blau
    if S.art == 'q':   # Quest: glatte Ringe, je Platte eine Farbe
        g = np.random.default_rng(4); n = 36; w = np.linspace(0, TAU, n + 1); HV = STREIFEN['eisstein'][3]
        for j, (r0, r1, F) in enumerate(((5.6, 6.9, fl), (6.9, 8.2, fl), (8.2, 9.5, dk), (9.5, 10.9, fl), (10.9, 12.3, dk), (12.3, 13.7, dk), (14.0, 15.5, fl))):
            P, U, C = [], [], []; fg = 0.018
            for i in range(n):   # je Platte eigene Farbe und Textur in Metern, Fugen zeigen den dunklen Grund
                u, o = w[i] + fg / r1, w[i + 1] - fg / r1; h = r1 - r0 - 2 * fg; b = r1 * (o - u); d = b * (1 - r0 / r1) / 2; sk = HV / h * 0.97; u0 = g.uniform(0, 1); y = 0.022 + 0.006 * g.uniform(0, 1)
                P += [[np.sin(t) * r, y, np.cos(t) * r] for t, r in ((u, r0 + fg), (o, r0 + fg), (o, r1 - fg), (u, r1 - fg))]; U.append(uv('eisstein', np.array([d, b - d, b, 0.0]), np.array([0.0, 0.0, h, h]) + 0.002, u0, sk)); C += [lin(F[int(g.integers(len(F)))]) * g.uniform(0.90, 1.08)] * 4
            q = np.arange(n) * 4; a += nach_oben(M(np.array(P), np.tile([0., 1., 0.], (4 * n, 1)), np.concatenate(U), np.array(C), None, np.concatenate([np.stack([q, q + 1, q + 2], 1), np.stack([q, q + 2, q + 3], 1)])))
        a.fest.N = np.where((np.abs(a.fest.N[:, 1:2]) > 0.99) & (a.fest.P[:, 1:2] > 0.0), [0.0, 1.0, 0.0], a.fest.N)
    else:
        f = je(voll=1, pc=2.0)
        a += ringpflaster(5.6, 8.2, 0.012, 3, 1.05 * f, 3, fl, **k) + ringpflaster(8.2, 9.1, 0.014, 1, 1.5 * f, 5, dk, **k) + ringpflaster(9.1, 10.9, 0.012, 2, 1.25 * f, 7, fl, **k) + ringpflaster(10.9, 13.10, 0.012, 2, je(voll=1.7, pc=2.6), 9, dk, **k) + ringpflaster(13.10, 13.70, 0.016, 1, 1.0 * f, 11, fl, **k) + ringpflaster(14.0, 15.5, 0.012, 2, 1.3 * f, 13, fl, **k)
    a += flachring(13.70, 14.0, 0.0, 0.05, GOLD, n=je(voll=144, pc=54 / .62, q=36 / .3)) + flachring(13.77, 13.93, 0.03, 0.035, CYAN, 'metall', je(voll=144, pc=54 / .62, q=36 / .3), 0, 'aqua') + (flachring(9.02, 9.12, 0.01, 0.03, GOLD, n=je(voll=120, pc=44 / .62, q=9)) + flachring(10.84, 10.94, 0.01, 0.03, GOLD, n=je(voll=120, pc=44 / .62, q=9)) if S.art != 'q' else M())
    for i in range(12):
        q = flocke(0.92, 0.035, '#7fb4ea', 0.0, 'eisstein', b=0.085, aeste=2 if S.art != 'q' else 1).r(-90, 0, 0).t(0, 0.034, 0)
        if not v: o = q.N[q.F].mean(1)[:, 1] > 0.5; q.F, q.K = q.F[o], q.K[o]   # eingelegt: nur die Oberseite
        if v: q = q + flachring(0.98, 1.03, 0.02, 0.025, GOLD, n=40) + kristall(0.07, 0.05, 6, 'aqua', CYAN).t(0, 0.075, 0)
        a += q.t(0, 0, 12.0).r(0, 30 * i + 15, 0)
    # Kranz: blauer Steinring mit Kristallzinnen
    P = [(16.32, 0.02), (16.30, 0.30), (16.24, 0.36), (15.62, 0.36), (15.55, 0.30), (15.52, 0.0)] if v else [(16.30, 0.02), (16.27, 0.35), (15.58, 0.35), (15.52, 0.0)]
    if v: a += sum((stein(TAU * 15.92 / 60 - 0.02, 0.36, 0.74, NAVY_ST[i % 4], 0.03, tl=0.4, rau=0.006).t(0, 0.18, 15.92).r(0, 6 * i, 0) for i in range(60)), M()) + dreh([(16.26, 0.0), (16.26, 0.30), (15.58, 0.30), (15.58, 0.0)], 90, 'eisstein', '#24407c', hart=30, laengs=False, band=1)
    else: a += dreh(P, je(pc=60 / .62, q=30 / .3), 'eisstein', NAVY_ST[1], hart=30, laengs=False, band=1)
    n = je(voll=36, pc=36, q=18)
    for i in range(n):
        w = 360 * i / n + 5
        if i % 2 or S.art == 'q': q = eiskristall(0.15, 1.26, i % 7, je(voll=6, pc=5, q=4), farbe=EISF)
        else: q = kristall(0.13, 0.86, je(voll=6, pc=4), 'aqua', CYAN).t(0, 0.52, 0) + dreh([(0.24, 0), (0.24, 0.10), (0.15, 0.22), (0, 0.22)] if v else [(0.22, 0), (0.12, 0.22)], je(voll=8, pc=5 / .62), 'eisstein', HELL_ST[1], hart=30, laengs=False, band=1)
        if v and i % 2: q = q + eiskristall(0.07, 0.6, i % 5 + 3, 5, farbe=EISF).r(12, 0, 14).t(0.13, 0, 0.05) + eiskristall(0.06, 0.45, i % 5 + 9, 5, farbe=EISF).r(-8, 0, -18).t(-0.13, 0, 0.04)
        a += q.t(0, 0.0, 15.10).r(0, w, 0)
    # Rand: Platten, Schneewehen
    a += dreh([(17.0, -0.30), (17.0, 0.0), (16.94, 0.04), (16.26, 0.05)] if v else [(17.0, -0.30), (17.0, 0.02), (16.26, 0.05)], je(voll=120, pc=60 / .62, q=30 / .3), 'eisstein', HELL_ST[1], hart=30, laengs=False, band=1)
    if S.art != 'q': a += schneekranz(16.62, 0.04, 0.30, 0.16, 5, je(voll=200, pc=80), 0.0, lueckig=0.25) + schneekranz(15.93, 0.35, 0.22, 0.09, 8, je(voll=200, pc=80), 0.0, lueckig=0.55)
    else: a += dreh([(16.95, 0.02), (16.62, 0.16), (16.30, 0.05)], 30 / .3, 'schnee', '#eef5fc', hart=60, laengs=False, band=1)
    if v: a += schneestreu([(np.sin(w) * r, 0.03, np.cos(w) * r) for w, r in ((0.3, 14.7), (1.1, 13.3), (2.0, 14.8), (2.9, 9.9), (3.8, 14.6), (4.6, 13.4), (5.5, 14.7), (0.9, 9.6))], 0.10, 4, 0.5)
    for j in range(je(voll=3, pc=3, q=1)):   # Eissplitter über dem Kranz, alle Teile einer Gruppe zusammen
        m = sum((kristall(0.07, 0.34, je(voll=6, pc=4, q=4), 'aqua', CYAN).r(12, 0, 9).t(0, 1.05 + 0.10 * np.sin(i * 2.1 + j), 15.92).r(0, 360 * (i + j / 3) / 6, 0) for i in range(6)), M()); a.teil(m, (0, 1.0, 0), schwebt(0.10, 2, ph=j / 3))
    if S.art == 'pc': sparen(a)


@modell('Ruine', 'Mauerruine', 'Schloss', 'NZ_Ruine', stufen=2, ao=0.45, note='Gestuft abgebrochene Quadermauer mit blauem Band, Resten eines Spitzfensters, Schnee auf jeder Stufe; Eisadern pulsen')
def ruine(a):
    v = S.art == 'voll'; g = np.random.default_rng(11); R = 7; H = 3.40; h = H / R; re = [3.08, 3.02, 2.45, 1.45, 0.45, -0.75, -1.85]; li = [-3.22, -3.18, -3.22, -3.12, -3.20, -3.05, -3.14]
    if fern():
        for i in range(0, R, 2): a += quader(re[i] - li[i], min(2, R - i) * h, 0.9, 'eisstein', 0, 0, STEIN[i % 5], tl=9, skal=0.25).t((re[i] + li[i]) / 2, (i + min(2, R - i) / 2) * h, 0) + (quader(min(1.4, re[i] - li[i]), 0.10, 0.8, 'schnee', 0, 0, '#f2f7fd', tl=9, skal=0.1).t(re[i] - 0.7, (i + 2) * h + 0.03, 0) if i < 6 else M())
        a.fest.P[:, 1] = np.minimum(a.fest.P[:, 1], 3.43); return
    fx, fw, f0, f1 = -1.95, 0.80, 2, 6   # Fensteröffnung: Mitte, Breite, Reihen
    for i in range(R):
        x = li[i]; y = (i + 0.5) * h; z = 0.93 - 0.02 * i; band = i == 1; j = 0
        while x < re[i] - 0.12:
            l = min(g.uniform(0.62, 1.10) * je(voll=1, pc=1.05, q=1.7), re[i] - x); l = re[i] - x if re[i] - x - l < 0.3 else l; x1 = x + l
            if f0 <= i < f1 and x < fx - fw / 2 < x1 - 0.02: x1 = fx - fw / 2; l = x1 - x
            letzter = x1 >= re[i] - 0.02
            if l > 0.10:
                c = (NAVY_ST if band else STEIN)[int(g.integers(4))]; dz = g.uniform(-0.03, 0.03)
                if S.art == 'q': q = quader(l, h, z, 'eisstein', 0, 0, c, tl=9, skal=0.5)
                elif v: q = stein(l - 0.02, h - 0.018, z, c, 0.035, tl=0.13, rau=0.012)
                else: q = kasten(l - 0.012, h - 0.012, z, c, f=0.03)
                if letzter and v: q = bruch(q, l / 2 - 0.16, i * 3 + 2, 0.26, 0)
                a += q.t(x + l / 2, y, dz)
            x = x1; j += 1
            if f0 <= i < f1 and abs(x - (fx - fw / 2)) < 0.01: x = fx + fw / 2
    # Fensterrest
    for s in (0, 180): a += gewaende(fw, 1.62, 0.16, 0.14, je(voll=11, pc=7, q=5), HELL_ST, 3, tl=0.6).t(0, f0 * h, 0.40).r(0, s, 0).t(fx, 0, 0) if s == 0 or S.art != 'q' else M()
    a += quader(fw * 1.45, 0.11, 1.08, 'eisstein', 0.02 if v else 0, 0, HELL_ST[1], tl=0.5, bs=1).t(fx, f0 * h, 0)
    if S.art != 'q': a += sum((quader(0.07, l, 0.09, 'eisstein', 0.014 if v else 0, 0, HELL_ST[0], tl=0.5, bs=1).r(0, 0, w).t(fx + x, f0 * h + l / 2 + 0.05, 0) for x, l, w in ((-0.13, 0.75, 2), (0.14, 0.42, -5))), M())
    # Schnee auf den Stufen
    for i in range(1, R):
        o = re[i + 1] if i + 1 < R else li[i] - 0.05
        if re[i] - o > 0.25: a += schneelauf([(o - 0.02, (i + 1) * h - 0.01, 0.02), ((o + re[i]) / 2, (i + 1) * h - 0.01, -0.02), (re[i] - 0.10, (i + 1) * h - 0.02, 0.03)], 0.40, 0.14 if i < R - 1 else 0.11, i + 4, seg=je(voll=4, pc=2, q=1)) + (zapfenreihe((o + 0.1, (i + 1) * h - 0.02, 0.46), (re[i] - 0.15, (i + 1) * h - 0.02, 0.46), je(voll=7, pc=4, q=2), (0.06, 0.30), 0.024, i + 3) if S.art != 'q' or i % 2 else M())
    if S.art != 'q': a += schneelauf([(fx - 0.4, f0 * h + 0.05, 0.36), (fx + 0.4, f0 * h + 0.05, 0.36)], 0.12, 0.08, 9) + goldleiste(5.6, 0.05, 0.03).t(-0.2, 2 * h, 0.475)
    a += truemmer([(2.62, 0.30, 0.17, 30), (1.9, 0.38, 0.12, 70), (-2.6, 0.38, 0.11, 15), (0.6, 0.40, 0.09, 50)], 8); a += druse([(0, 0, 0.09, 0.62, 6), (0.16, 0.05, 0.07, 0.42, 20), (-0.14, 0.05, 0.06, 0.36, 22), (0.05, -0.1, 0.05, 0.30, 26)][:je(voll=4, pc=3, q=2)], seed=6, farbe=EISF).t(2.75, 2 * h, 0)
    P = np.array([(-0.75, 0.1), (-0.55, 0.62), (-0.18, 0.95), (-0.05, 1.45), (0.28, 1.75)]); m = M()   # leuchtende Eisader in der Fuge
    for q in (P, np.array([(-0.18, 0.95), (0.25, 1.05), (0.62, 1.38)])): m = m + rohr([(x, y, 0.475) for x, y in (spline(np.c_[q, 0 * q[:, 0]], 4)[:, :2] if v else q)], lambda t: 0.030 * (1 - 0.7 * t), je(voll=6, pc=4 / .62, q=3 / .3), 'eis', CYAN)
    a.teil(m.stoff('aqua'), (0, 1.0, 0.46), pulst(0.02, 3)); a.fest.P[:, 1] = np.clip(a.fest.P[:, 1], -0.01, 3.53); a.fest.P[:, 2] = np.clip(a.fest.P[:, 2], -0.60, 0.62); sparen(a)


@modell('Portalbogen', 'Stollenportal', 'Schloss', 'NZ_Portalbogen', stufen=2, ao=0.4, note='Schweres Balkentor mit Eisenbändern, Goldnägeln, Streben, Zapfen und Schneelast; die Laterne schwingt')
def portalbogen(a):
    v = S.art == 'voll'; H1, H2, H3 = '#6e4a34', '#5c3c2a', '#80583e'; kw = dict(stoff='eiche')
    holz = lambda l, b, d, c, f=0.03: kantholz(l, b, d, f, 'eiche', c, teil=je(voll=max(1, int(l * 3)), pc=1, q=1, pcf=1, qf=1), skal=min(1, STREIFEN['eiche'][3] / max(b, d))) if S.art in ('voll', 'pc') else quader(l, b, d, 'eiche', 0, 0, c, tl=9, skal=min(1, STREIFEN['eiche'][3] / max(b, d)))
    for s in (-1, 1):
        n = je(voll=2, pc=1, q=1, pcf=1, qf=1)
        for k in range(n):
            for z in ((-0.19, 0.19) if v else (0,)): a += holz(3.52, 0.56 / n - 0.008 * v, 0.76 / (2 if v else 1), (H1, H2, H3)[(k + int(z > 0) + (s > 0)) % 3]).r(0, 0, 90).t(s * (2.105 + 0.28 / n + k * 0.56 / n), 1.76, z)
        if nah():
            a += kasten(0.74, 0.22, 0.96, HELL_ST[1], f=0.03).t(s * 2.385, 0.11, 0)
            for y in ((0.42, 2.75, 3.12) if S.art != 'q' else (0.42, 2.95)):
                a += kasten(0.62, 0.13, 0.84, EISEN, 'metall', f=0.012).t(s * 2.385, y, 0)
                if S.art != 'q': a += sum((niete(0.034, c=GOLD).t(s * 2.385 + x, y, 0.42) if v else raute(0.03, 0.03, d=0.02).t(s * 2.385 + x, y, 0.42) for x in ((-0.22, 0, 0.22) if v else (-0.18, 0.18))), M())
            a += holz(1.18, 0.24, 0.26, H3).r(0, 0, -s * 45).t(s * 1.72, 3.10, 0.0)
            a += schneekranz(0.40, 0.02, 0.17, 0.17, 5 + s, 36, 0.0, oval=1.05).t(s * 2.385, 0, 0) if S.art != 'q' else M()
            if v: a += flocke(0.19, 0.02, GOLD, aeste=1).t(s * 2.385, 1.75, 0.395)
    nb = je(voll=2, pc=1, q=1, pcf=1, qf=1)
    for k in range(nb):
        for z in ((-0.25, 0.25) if v else (0,)): a += holz(5.76, 0.60 / nb - 0.008 * v, 1.0 / (2 if v else 1), (H2, H1, H3)[(k + int(z > 0)) % 3]).t(0, 3.50 + 0.30 / nb + k * 0.60 / nb, z)
    if nah():
        for s in (-1, 1):
            for x in ((2.62, 1.30) if S.art != 'q' else (2.62,)): a += kasten(0.12, 0.66, 1.06, EISEN, 'metall', f=0.012).t(s * x, 3.80, 0) + (sum((niete(0.034, c=GOLD).t(s * x, y, 0.53) for y in (3.62, 3.80, 3.98)), M()) if v else M())
        a += schneelauf([(-2.80, 4.07, 0), (-1.2, 4.08, 0.04), (0.4, 4.07, -0.03), (2.80, 4.07, 0.02)], 0.48, 0.17, 6, seg=je(voll=6, pc=3, q=1)) + zapfenreihe((-2.75, 3.51, 0.46), (2.75, 3.51, 0.46), je(voll=30, pc=16, q=8), (0.08, 0.46), 0.036, 5) + (zapfenreihe((-1.9, 3.51, -0.42), (1.9, 3.51, -0.42), je(voll=16, pc=7), (0.08, 0.36), 0.034, 7) if S.art != 'q' else M())
        a += raute(0.30, 0.42, d=0.10).t(0, 3.80, 0.52) + kristall(0.13, 0.42, 6, 'aqua', CYAN).s_(1, 1, 0.6).t(0, 3.80, 0.62)
    else: a += quader(5.6, 0.14, 0.9, 'schnee', 0, 0, '#f2f7fd', tl=9, skal=0.09).t(0, 4.15, 0)
    # Laterne
    x, z, o = -1.62, 0.56, 3.46; L = M()
    if nah():
        a += rohr([(x, 3.60, 0.48), (x, 3.62, z), (x, 3.50, z)], 0.020, je(voll=8, pc=4 / .62, q=3 / .3), 'metall', EISEN)
        L = rohr([(x, o + 0.02, z), (x, 3.27, z)], 0.012, je(voll=7, pc=4 / .62, q=3 / .3), 'metall', EISEN) + dreh([(0.15, 3.15), (0.14, 3.17), (0.05, 3.27), (0.0, 3.30)] if v else [(0.15, 3.15), (0.0, 3.29)], 6 / S.q, 'metall', GOLD, 1.0, hart=30, laengs=False).t(x, 0, z) + dreh([(0, 2.84), (0.11, 2.84), (0.13, 2.87), (0.12, 2.90), (0, 2.90)] if v else [(0, 2.84), (0.12, 2.87), (0, 2.90)], 6 / S.q, 'metall', GOLD, 1.0, hart=30, laengs=False).t(x, 0, z)
        if S.art != 'q': L = L + sum((rohr([(np.sin(w) * 0.105, 2.89, np.cos(w) * 0.105), (np.sin(w) * 0.115, 3.16, np.cos(w) * 0.115)], 0.010, je(voll=6, pc=3 / .62), 'metall', EISEN).t(x, 0, z) for w in np.arange(6) * TAU / 6), M())
        L = L + flamme(0.19, 0.055).t(x, 2.91, z); a.teil(L, (x, o, z), pendelt(7, 4, (0.5, 0, 1))); a.licht.append((x, 3.0, z))
    a.fest.P[:, 1] = np.clip(a.fest.P[:, 1], 0, 4.29); sparen(a)
