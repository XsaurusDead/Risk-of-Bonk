"""Hrimgar, der Frostkoloss: Gletscherleib mit glühenden Rissen, blauer Panzer in Goldfassung, Eisbart, Kronenreif, Schneeflocken-Halo, schwebende Splitter."""
import mimik
from k_boss_teile import *
from k_boss_bewegung import koloss_bewegung
PL, PD, NA, ICE = '#3b7ac4', '#2a5696', '#2c4a94', '#57b4e4'


@wesen('FrostColossus', 'Hrimgar, der Frostkoloss', 'Boss')
def koloss():
    w = Boss('FrostColossus', 'Hrimgar, der Frostkoloss', f'{ALT}/FrostColossus.json', 6.2, (28000, 9000), 2048, 2, 0.018).wurzel(); w.leib0, w.leib1, w.eben = 8500, 2500, .0012; KLEIN[0] = .038; r = S.rng; r_ = r.uniform
    w.P['Jaw'] = V3(0, 5.32, .30); w.P['Shards'] = V3(0, 4.55, -.85); HM = V3(0, 5.42, -1.02)
    w.knochen('Halo', 'Shards', HM); w.knochen('Bart', 'Jaw', (0, 5.02, .92), (95, 8, .5)); [w.knochen(f'Braue{s}', 'Head', (s * .30, 5.86, .92)) for s in (1, -1)]
    for i, (x, z) in enumerate(((0, .85), (0, -.85), (1.0, 0), (-1.0, 0))): w.knochen(f'Schurz{i}', 'Hip', (x, 2.78, z), (75, 7, .6))
    for j, x in enumerate((-.78, 0, .78)):
        for i, (y, z) in enumerate(((4.62, -.98), (3.45, -1.18), (2.35, -1.40))): w.knochen(f'Mantel{j}{i}', 'Chest' if i == 0 else f'Mantel{j}{i - 1}', (x * (1 + .16 * i), y, z), (85 - 14 * i, 7, .35))
    SP = [V3(s * x, y, z) for x, y, z in ((2.16, 5.40, -.42), (1.98, 6.28, -.62), (2.36, 4.30, -.72)) for s in (1, -1)]; [w.knochen(f'Splitter{i}', 'Chest', p) for i, p in enumerate(SP)]
    w.spitze = {'Bart': V3(0, -.9, .1), **{f'Schurz{i}': V3(0, -1.0, 0) for i in range(4)}, **{f'Mantel{j}2': V3(0, -1.0, -.2) for j in range(3)}}
    # ---------------- Leib aus Gletschereis
    g = w.g('leib', 'stein', saum=.5, vox=.042, k=.10); g.fein = gletscher(2.1, .070); g.malen.append(eishaut(y0=.62)); T, D, H = '#2f78b8', '#1c4f8e', '#7cc6ea'
    g.glut = risse(2.1, wo=lambda P, N: maske(P[:, 1], .55, .9) * maske(-P[:, 1], -5.0, -4.7))
    g.kette('Hip', [(0, 2.45, .0, .60), (0, 2.95, .02, .70)], D, sx=1.18, sy=.88, k=.2); g.kette('Chest', [(0, 3.02, .02, .70), (0, 3.60, .05, .84), (0, 4.25, .03, .98), (0, 4.62, -.04, .80)], T, sx=1.18, sy=.84, k=.2); g.ei('Chest', (0, 4.35, -.42), (1.10, .62, .52), D, None, .2); g.kette(['Chest', 'Head'], [(0, 4.60, .06, .52), (0, 5.05, .22, .44), (0, 5.30, .30, .40)], D, k=.12)
    for s in (1, -1):
        A, E, Hd, L, K, F = (f'{n}{s}' for n in ('Arm', 'Elbow', 'Hand', 'Leg', 'Knee', 'Foot')); a, e, h, l, kn, f = (w.P[q] for q in (A, E, Hd, L, K, F)); g.ei('Chest', (s * .52, 4.30, .50), (.56, .42, .40), T, (0, s * 14, 0), .12); g.ei('Chest', (s * 1.02, 4.42, -.02), (.42, .56, .46), D, None, .16)
        g.kette([A, A], [(s * .98, 4.52, 0, .50), (*a, .56), (*e, .37)], T, k=.12); g.ei(A, a * .52 + e * .48 + V3(s * .06, 0, .07), (.44, .52, .44), H, (0, 0, s * 20), .10); g.ei(E, e + V3(0, -.02, -.06), (.36, .34, .36), H, None, .08); g.kette(E, [(*e, .36), (*(e * .55 + h * .45), .44), (*h, .30)], T, k=.10)
        g.kette([L, L], [(s * .46, 2.62, 0, .50), (*l, .52), (*(kn + V3(0, .05, 0)), .39)], T, k=.12); g.kette(K, [(*kn, .38), (*(kn * .55 + f * .45 + V3(0, 0, -.05)), .43), (*(f + V3(0, .10, .03)), .33)], D, k=.10)
        hand(w, w.g('haende', 'stein', saum=.4, vox=.030, anteil=.55, k=.04), g_ := s, E, Hd, 1.0, H, ('#5fb4e0', '#c9f3ff', '#ffffff'), PD)
    w.gruppen['haende'].fein = gletscher(3.4, .030, seed=11); w.gruppen['haende'].malen.append(eishaut(y0=.7, f=3.2, seed=11)); w.haut = 'leib'; w.trennen()
    # ---------------- Kopf
    k = w.g('kopf', 'stein', saum=.35, vox=.030, anteil=.62, k=.06); k.fein = gletscher(3.6, .024, seed=5); FH, FD = '#66b4de', '#265f9e'
    k.ei('Head', (0, 5.72, .34), (.66, .62, .60), FD); k.ei('Head', (0, 5.44, .62), (.46, .34, .36), FH); k.kette('Head', [(0, 5.98, .80, .16), (0, 5.82, .97, .085), (0, 5.60, 1.12, .115), (0, 5.52, 1.10, .085)], FH, k=.05)
    for s in (1, -1):
        k.kette('Head', [(s * .05, 5.80, .98, .075), (s * .27, 5.86, .92, .105), (s * .52, 6.00, .64, .070)], FH, k=.05); k.ei('Head', (s * .255, 5.665, .955), (.205, .095, .15), '#0c2448', (0, s * 22, s * 18), .035, 1); k.kette('Head', [(s * .17, 5.46, 1.00, .085), (s * .40, 5.54, .84, .105), (s * .60, 5.72, .46, .060)], FH, k=.05); k.ei('Head', (s * .085, 5.525, 1.13), (.065, .050, .065), FH, k=.025); k.ei('Head', (s * .050, 5.485, 1.165), (.026, .022, .05), '#0c2448', k=.01, op=1)
        k.kette('Head', [(s * .10, 5.42, 1.02, .070), (s * .34, 5.36, .88, .075), (s * .46, 5.26, .66, .05)], FH, k=.04)   # Oberlippe
        k.kette('Jaw', [(s * .54, 5.36, .34, .12), (s * .42, 5.10, .72, .13), (s * .16, 5.00, .95, .13), (0, 4.99, .98, .13)], FD, k=.05)
    k.ei('Head', (0, 5.26, .86), (.33, .115, .34), '#081a36', None, .03, 1)
    def gesicht(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 5, 9, 3); d = np.sqrt(((q - .255) / .215) ** 2 + ((y - 5.665 - (q - .255) * .33) / .105) ** 2); C = misch(C, '#0a2348', maske(d + .06 * n, 1.18, .96) * maske(z, .72, .80)); C = misch(C, '#c8efff', .60 * maske(N[:, 1] + .45 * n, .45, .95)); C = misch(C, '#0f3468', .6 * maske(-N[:, 1] + .3 * n, .2, .8)); return misch(C, '#0a1c38', maske(np.abs(y - 5.255) + .3 * np.maximum(q - .30, 0), .075, .045) * maske(z, .62, .80) * maske(q, .40, .33))
    k.malen.append(gesicht); k.glut = lambda P, C, N, g: lin('#1f9fd0') * (maske(np.linalg.norm((P - [0, 5.26, .70]) / [.36, .13, .30], axis=1), 1.05, .72))[:, None]
    for s in (1, -1):
        kristallauge(w, 'Head', (s * .245, 5.672, .885), .118, (s * .34, .02, .94), (1.55, .60), 20, platt=.5)
        for i, (x0, y0, z0, x1, y1, z1, R) in enumerate(((.03, 5.80, 1.05, .34, 5.97, 1.04, .075), (.22, 5.88, 1.00, .56, 6.10, .80, .080), (.42, 5.98, .82, .74, 6.24, .54, .070))): w.teil(zapfen((s * x0, y0, z0), (s * x1, y1, z1), R, 6, ('#4a9ed4', '#a8e8fa', '#ffffff'), .45, .16), f'Braue{s}', rund=False)
        # Hauer und Zähne
        w.teil(dorn((s * .27, 5.10, .93), (s * .40, 5.54, 1.10), .082, '#c9a878', '#fffaf0', (s * .16, -.05, .12), 9, 8, 'knochen', .62), 'Jaw'); w.teil(reif((s * .287, 5.165, .965), (s * .15, 1, .22), .076, .055, .020, GOLD, 12), 'Jaw')
        for x, l, R in ((.055, .085, .032), (.13, .11, .034), (.205, .13, .036), (.275, .10, .030)): w.teil(dorn((s * x, 5.345, 1.03 - x * .55), (s * x, 5.345 - l, 1.045 - x * .55), R, '#e6d8c0', '#ffffff', (0, 0, .06), 6, 3, 'knochen'), 'Head')
        for x, l in ((.05, .07), (.12, .08), (.19, .07)): w.teil(dorn((s * x, 5.115, 1.00 - x * .4), (s * x, 5.115 + l, 1.01 - x * .4), .028, '#e6d8c0', '#ffffff', (0, 0, .04), 6, 3, 'knochen'), 'Jaw')
        # Hörner: gewundenes Eis mit Goldreifen
        H_ = spline([(s * .50, 6.02, .22), (s * .86, 6.10, .14), (s * 1.18, 6.32, .22), (s * 1.34, 6.66, .42), (s * 1.30, 6.98, .66)], 7); m = rohr(H_, lambda t: .205 * (1 - t) ** .72 * (1 + .055 * np.cos(t * TAU * 11)) + .008, 12 / S.q, 'eis', '#ffffff', streu=.03); q = np.clip((m.P[:, 1:2] - 6.0) / .95, 0, 1); m.C = m.C * (lin('#8a5a3c') * (1 - q) + lin('#d9f6ff') * q) * 1.1; w.teil(m, 'Head', glut=lambda P, N, C: C * (.22 * np.clip((P[:, 1:2] - 6.35) / .6, 0, 1)))
        for t, R in ((2, .185), (9, .155), (15, .118)): i = min(t, len(H_) - 2); w.teil(reif(H_[i], norm(H_[i + 1] - H_[i]), R * .98, .085, .028, GOLD, 14), 'Head')
        for z, y, x in ((.05, 5.62, .66), (-.10, 5.80, .64)): w.teil(zapfen((s * x, y, z), (s * (x + .34), y + .10, z - .30), .085, 5, ('#3f97d0', '#a8e8fa', '#ffffff')), 'Head', rund=False)
    # Kronenreif mit Zacken, Steinen und Eisspitzen
    kr = um((0, 6.00, .315), (0, 6.24, .285)); m, rd = panzer(lambda u, v: kr(-180 + 360 * u, v, .650 + .02 * np.sin(v * np.pi), 1.03, .97), 30, 2, .05, GOLD, '#ffd98a', '#fff0b8', .022, seiten='ou'); fest(w, 'Crown', m, rd)
    for i in range(11):
        a = -150 + 30 * i if i < 11 else 0; gross = i % 2 == 1; h = (.44 if gross else .26) + (.16 if i == 5 else 0); p = kr(a, .9, .655, 1.03, .97); o = norm(p - V3(0, 6.2, .29)) * [1, 0, 1]; b = .115 if gross else .085; w.teil(platte(np.array([(-b, 0), (b, 0), (b * .62, h * .34), (b * .80, h * .52), (0, h), (-b * .80, h * .52), (-b * .62, h * .34)]), .040, .012, 'metall', '#ffcf6a').mat(basis(V3(0, 1, 0) + o * .20, o)).t(*(p - o * .015 - V3(0, .03, 0))), 'Crown')
        if gross: q, f_ = raute(p + V3(0, h * .40, 0) + o * .055, o, (0, 1, 0), .042, .075, .03, KR, None); w.teil(q, 'Crown', glut=GLUT, rund=False); w.teil(zapfen(p - o * .08 - V3(0, .10, 0), p + o * .10 + V3(0, h + .20 - (.12 if i == 5 else 0), 0), .075, 6, ('#3f97d0', '#a8e8fa', '#ffffff'), .5), 'Crown', rund=False, glut=leucht(.18))
        else: w.teil(kugelteil(p + V3(0, h * 1.0, 0), .036, '#ffe6a0', 7, 'metall'), 'Crown')
    q, f_ = raute((0, 6.165, 1.005), (0, .10, 1), (0, 1, 0), .105, .19, .075, KR, GOLD, .42); w.teil(q, 'Crown', glut=GLUT, rund=False); w.teil(f_, 'Crown', rund=False)
    # Bart: Eiszapfen in drei Lagen, Schnauzbart, Mähne
    for j, (R, y, z0, l, n, bo) in enumerate(((.46, 5.02, .42, 1.05, 11, 'Bart'), (.40, 5.02, .52, .82, 10, 'Bart'), (.33, 5.00, .62, .58, 8, 'Jaw'))):
        for i in range(n):
            t = -1 + 2 * (i + .5) / n; a = t * 1.35; p = V3(np.sin(a) * R * 1.05, y + .16 * abs(t) ** 2, z0 + np.cos(a) * R * .92); L_ = l * (1 - .55 * abs(t) ** 1.5) * r_(.86, 1.1); d = norm(V3(np.sin(a) * .28, -1, .10 + .16 * j)); w.teil(dorn(p, p + d * L_, .098 - .012 * j, ('#8fc4e8', '#b4dcf4', '#e4f4ff')[j], '#ffffff', (r_(-.05, .05), 0, .07 + .02 * j), 6, 6, 'eis' if j == 0 else 'fell', .55), bo, glut=leucht(.10) if j == 0 else None)
    for s in (1, -1):
        for d_, l, R in (((.55, -.35, .22), .52, .085), ((.42, -.80, .22), .66, .080)): p = V3(s * .07, 5.45, 1.10); w.teil(dorn(p, p + norm(V3(s * d_[0], d_[1], d_[2])) * l, R, '#dceeff', '#ffffff', (s * .10, .16, .10), 7, 7, 'fell', .6), 'Head')
        for i in range(5): a = np.radians(62 + 12 * i); p = V3(s * np.sin(a) * .56, 5.36 - .02 * i, .30 + np.cos(a) * .50); w.teil(dorn(p, p + norm(V3(s * .5, -.95, .05 - .1 * i)) * (.62 - .04 * i), .085, '#a8d0f0', '#ffffff', (s * .09, 0, .03), 6, 5, 'fell', .55), 'Head')
    for i in range(3): p = V3((i - 1) * .20, 4.52 - .10 * (i == 1), 1.03); w.teil(reif(p, (0, 1, -.12), .078, .10, .022, GOLD, 12), 'Bart')
    n = 13; a = np.radians(np.linspace(100, 260, n)); P = np.stack([np.sin(a) * .58, np.full(n, 6.02), .30 + np.cos(a) * .54], 1); O = np.stack([np.sin(a), 0 * a + .2, np.cos(a)], 1); pelz(w, 'Head', P, O * .35 + [0, -1, 0], O, r_(1.25, 1.65, n), .34, '#88b8e0', '#ffffff', 5, .10, .10); pelz(w, 'Head', P + O * .06 + [0, .02, 0], O * .55 + [0, -1, 0], O, r_(.75, 1.0, n), .30, '#a8d0f0', '#ffffff', 4, .16, .10)
    # ---------------- Brustpanzer
    br = um((0, 2.95, .02), (0, 4.85, .02)); nu = lambda u: (u + .0)
    for s in (1, -1):
        fn = lambda u, v, s=s: br(s * (5 + 80 * u), .46 + .42 * v + .07 * np.sin(np.pi * u) * (1 - v) * -1 + .05 * u * v, .985 + .13 * np.sin(np.pi * np.clip(u * 1.1, 0, 1)) * np.sin(np.pi * np.clip(v * .9 + .08, 0, 1)) + .02, 1.22, .92); m, rd = panzer(fn, 9, 6, .07, PD, PL, GOLD, .030); fest(w, 'Chest', m, rd); [w.teil(nieten(fn, 6, v_, .026), 'Chest') for v_ in (.10, .90)]
        fi = lambda u, v, s=s: br(s * (17 + 50 * u), .535 + .27 * v, 1.10 + .10 * np.sin(np.pi * u) * np.sin(np.pi * v), 1.16, .92); t_ = np.linspace(0, TAU, 17); w.teil(rohr(fi(.5 + .46 * np.cos(t_), .5 + .42 * np.sin(t_)), .013, 4 / S.q, 'metall', KR, geschlossen=True), 'Chest', glut='#1c86b0')   # Runenbogen auf der Brust
        q = flocke(.20, .014, zweige=((.55, .32),)).mat(basis((0, 1, 0), norm(V3(s * .55, .05, .85)))).t(*fi(np.array([.5]), np.array([.5]))[0]); w.teil(q, 'Chest', glut='#2c9cc4')
        q, f_ = raute((s * .98, 4.66, .74), (s * .45, .25, .86), (-s * .2, 1, 0), .125, .20, .085, KR, GOLD, .40); w.teil(q, 'Chest', glut=GLUT, rund=False); w.teil(f_, 'Chest', rund=False)
        K_ = spline([(s * .90, 4.50, .86), (s * .62, 4.28, 1.12), (s * .36, 4.12, 1.24), (s * .20, 4.04, 1.27)], 4); [w.teil(kugelteil(p, (.050, .036, .036) if i % 2 else (.030, .046, .040), GOLD if i % 2 else '#ffdf90', 7, 'metall'), 'Chest') for i, p in enumerate(K_)]
    for i in range(3):   # Bauchschienen
        fn = lambda u, v, i=i: br(-66 + 132 * u, .435 - .135 * i - .165 * v - .035 * (1 - np.abs(2 * u - 1)) * v, .905 - .035 * i + .045 * v + .03 * np.cos((u - .5) * np.pi), 1.19, .93); m, rd = panzer(fn, 12, 2, .055, PL if i % 2 == 0 else ICE, PD if i % 2 == 0 else PL, GOLD, .022); fest(w, 'Chest' if i < 2 else 'Hip', m, rd); w.teil(nieten(fn, 7, .5, .024, '#ffdf90'), 'Chest' if i < 2 else 'Hip')
    m, rd = panzer(lambda u, v: br(115 + 130 * u, .20 + .66 * v, .98 + .03 * np.sin(np.pi * v), 1.20, .92), 10, 4, .06, PD, PL, GOLD, .026); fest(w, 'Chest', m, rd)
    # Herzkristall
    q, f_ = raute((0, 4.03, 1.13), (0, .04, 1), (0, 1, 0), .235, .36, .17, '#b8fbff', GOLD, .34); w.teil(q, 'Heart', glut='#7cecff', rund=False); w.teil(f_, 'Heart', rund=False)
    for i in range(8): a = TAU * i / 8 + TAU / 16; d = V3(np.cos(a) * .72, np.sin(a), 0); p = V3(0, 4.03, 1.13) + d * .30; w.teil(zapfen(p, p + d * (.20 if i % 2 else .15) + V3(0, 0, .03), .035, 5, ('#ffcf6a', '#ffe6a0', '#fff6d8')), 'Heart', rund=False)
    for x, y in ((.29, 0), (-.29, 0), (0, .46), (0, -.46)): w.teil(kugelteil((x, 4.03 + y, 1.20), .044, '#ffdf90', 8, 'metall'), 'Heart')
    w.teil(flocke(.52, .017, zweige=((.62, .26), (.80, .16))).t(0, 4.03, 1.135), 'Heart', glut='#2c9cc4')
    # Pelzkragen
    for j, (R, y, l, n) in enumerate(((1.00, 4.82, .62, 26), (.80, 4.98, .50, 22), (.62, 5.06, .40, 16))): a = TAU * (np.arange(n) + .5 * (j % 2)) / n + r_(-.05, .05, n); O = np.stack([np.sin(a), 0 * a + .55, np.cos(a)], 1); P = np.stack([np.sin(a) * R * 1.16, y - .10 * np.cos(a), .06 + np.cos(a) * R * .80], 1); pelz(w, 'Chest', P, O * [1, 0, 1] + [0, -.72 + .18 * j, 0], O, l * r_(.85, 1.15, n), .32, '#6d9ccc' if j == 0 else '#94c0e4', '#ffffff', 4, .22, .16)
    # ---------------- Gürtel und Schurz
    m, rd = panzer(lambda u, v: br(-180 + 360 * u, -.085 + .115 * v, .80 + .02 * np.sin(np.pi * v), 1.17, .92), 28, 2, .06, '#6a4028', '#8a5836', GOLD, .024, 'leder', 'ou'); fest(w, 'Hip', m, rd)
    for i in range(16):
        if i % 16 == 0: continue
        p = br(i * 22.5, -.028, .845, 1.17, .92); w.teil(kugelteil(p, .044, GOLD, 7, 'metall'), 'Hip')
    q, f_ = raute((0, 2.89, .80), (0, 0, 1), (0, 1, 0), .20, .20, .10, '#8fe6f8', GOLD, .46); w.teil(q, 'Hip', glut='#2390b8', rund=False); w.teil(f_, 'Hip', rund=False); w.teil(flocke(.13, .012, '#ffffff', ((.55, .34),)).t(0, 2.89, .905), 'Hip')
    for j, (n, l, R1, c, c2) in enumerate(((13, .74, 1.06, NA, '#3a6ab8'), (13, .56, 1.03, '#6a86d8', '#9cc8f4'))):
        for i in range(n):
            a = 360 * (i + .5 * j) / n; d = (a + 180) % 360 - 180; kn_ = 'Schurz0' if abs(d) < 46 else 'Schurz1' if abs(d) > 134 else 'Schurz2' if d > 0 else 'Schurz3'
            if j == 0: m, rd, fn = gewand(br, a - 16.5, a + 16.5, -.05, -.05 - l * (1.08 if abs(d) < 46 else .95), .80, R1, c, c2, '#ffd27a', .019, .20, 3, 5, .035, 1.17, .95, .02); fest(w, kn_, m, rd); q, f_ = raute(fn(np.array([.5]), np.array([.80]))[0] + (fn(np.array([.5]), np.array([.80]))[0] - V3(0, 1.8, 0)) * [.035, 0, .035], br.x * np.sin(np.radians(a)) + br.z * np.cos(np.radians(a)), (0, 1, 0), .060, .105, .035, KR, GOLD, .4); w.teil(q, kn_, glut='#1c86b0', rund=False); w.teil(f_, kn_, rund=False)
            else: p = br(a, -.05, .84, 1.17, .95); o = norm((p - V3(0, 2.85, .02)) * [1, 0, 1]); [w.teil(blatt3(p + V3(0, .02, 0) + np.cross([0, 1, 0], o) * x, o * .42 + V3(0, -1, 0), o, .46 * r_(.85, 1.15), .27, '#86b2dc', '#ffffff', 'spitz', 4, .2, .05, .15, 'fell'), kn_) for x in (-.13, .13)]
    # ---------------- Arme, Schultern, Beine
    for s in (1, -1):
        A, E, Hd, L, K, F = (f'{n}{s}' for n in ('Arm', 'Elbow', 'Hand', 'Leg', 'Knee', 'Foot')); a, e, h, l, kn, f = (w.P[q] for q in (A, E, Hd, L, K, F)); sch = um((s * 1.04, 5.10, 0), (s * 1.80, 3.96, -.02), (s * .83, .55, 0)); Rb = lambda t: .80 * np.sqrt(np.clip(1 - ((t * 1.37 - .60) / 1.02) ** 2, .02, 1))
        for i in range(3):
            t0, t1 = (.02, .27, .52)[i], (.44, .69, .93)[i]; fn = lambda u, v, t0=t0, t1=t1, i=i: sch(-128 + 256 * u, t0 + (t1 - t0) * v + .07 * v * (1 - np.abs(2 * u - 1) ** 1.3), Rb(t0 + (t1 - t0) * v) * (1.0 - .03 * i) * (.42 + .58 * np.sqrt(np.clip(v * 2.0, 0, 1)) if i == 0 else 1.0) + .075 * v ** 2, 1.0, 1.0); m, rd = panzer(fn, 14, 4, .06, (PD, PL, ICE)[i], (PL, ICE, PL)[i], GOLD, .029, innen=True); fest(w, A, m, rd); w.teil(nieten(fn, 8, .78, .030, '#ffdf90'), A)
            if i == 2:
                for u in np.linspace(.12, .88, 8): p = fn(np.array([u]), np.array([1.0]))[0]; w.teil(zapfen(p + V3(0, .05, 0), p + V3(s * .02, -r_(.22, .46), 0), .055, 5, ('#8fd4f0', '#c8f2ff', '#ffffff'), .75), A, rund=False)
        C_ = V3(s * 1.47, 5.05, -.02); w.teil(strauss(C_, (s * .50, .86, -.12), .34, (.98, .80)[s < 0], 9, .80, .145, .15, c=('#2f8ccc', '#8fe0f6', '#ffffff')), A, rund=False, glut=leucht(.22)); w.g('schnee', 'moos', amp=.45, anteil=.30, vox=.045, k=.10).ei(A, C_ + V3(-s * .02, -.08, 0), (.52, .20, .56), SCHNEE, (0, 0, -s * 30)); w.g('schnee').ei(A, C_ + V3(s * .30, -.28, .10), (.30, .15, .40), SCHNEE, (0, 0, -s * 52))
        w.teil(reif(a * .28 + e * .72, norm(e - a), .425, .13, .045, GOLD, 18), A); q, f_ = raute(a * .28 + e * .72 + V3(s * .30, .08, .38), (s * .6, .2, .75), (0, 1, 0), .075, .115, .05, KR, GOLD, .4); w.teil(q, A, glut=GLUT, rund=False); w.teil(f_, A, rund=False)
        ua = um(e, h, (s * .62, .72, .45)); Ru = lambda t: .44 + .075 * np.sin(np.pi * np.clip(t * 1.05, 0, 1)) - .05 * t   # Unterarmschiene
        for i, (t0, t1) in enumerate(((.02, .42), (.34, .74), (.66, 1.02))): fn = lambda u, v, t0=t0, t1=t1, i=i: ua(-138 + 276 * u, t0 + (t1 - t0) * v + .07 * v * (1 - np.abs(2 * u - 1)), Ru(t0 + (t1 - t0) * v) + .035 * (1 - v) + .012 * i, 1, 1); m, rd = panzer(fn, 12, 3, .05, (PD, PL, PD)[i], (PL, ICE, PL)[i], GOLD, .025, innen=True); fest(w, E, m, rd); w.teil(nieten(fn, 6, .24, .026, '#ffdf90'), E)
        w.teil(rohr([ua(np.array([0.]), np.array([t]), Ru(t) + .10)[0] for t in np.linspace(.10, .95, 7)], .018, 5 / S.q, 'eis', KR), E, glut=GLUT); w.teil(flocke(.17, .015, zweige=((.55, .34),)).mat(np.stack([ua.x, ua.y, ua.z], 1)).t(*ua(np.array([0.]), np.array([.54]), Ru(.54) + .125)[0]), E, glut=GLUT)
        for i, (t, w_, l_, R) in enumerate(((.0, 0, 1.0, .15), (.24, 16, .76, .125), (.22, -24, .70, .115), (.48, -4, .50, .095))): p = ua(np.array([float(w_)]), np.array([t]), Ru(t) - .02)[0]; o = norm(ua(np.array([float(w_)]), np.array([t]), 1.0)[0] - (e + (h - e) * t)); w.teil(zapfen(p, p + norm(o * .75 - ua.y * .80) * l_ * (1.0 if s > 0 else .72), R, 6, ('#2f8ccc', '#8fe0f6', '#ffffff'), .5, .15), E, rund=False, glut=leucht(.20))
        w.teil(reif(h - ua.y * .02, ua.y, .345, .12, .04, GOLD, 18), E)
        # Beinschienen, Kniebuckel, Stiefel
        sc = um(kn + V3(0, -.10, .0), f + V3(0, .02, .02)); fn = lambda u, v: sc(-108 + 216 * u, v, .46 + .07 * np.sin(np.pi * np.clip(v * .9, 0, 1)) - .06 * v + .05 * np.exp(-((u - .5) / .07) ** 2), 1, 1); m, rd = panzer(fn, 14, 5, .055, PD, PL, GOLD, .026); fest(w, K, m, rd); w.teil(rohr([sc(np.array([0.]), np.array([t]), .575 + .05 * np.sin(np.pi * t) - .055 * t)[0] for t in np.linspace(.16, .84, 6)], .016, 5 / S.q, 'eis', KR), K, glut=GLUT); [w.teil(nieten(fn, 2, v_, .030, '#ffdf90', .10, .90), K) for v_ in (.15, .5, .85)]
        fn = lambda u, v: um(kn + V3(0, .26, .02), kn + V3(0, -.24, .06))(-86 + 172 * u, v, .44 + .10 * np.sin(np.pi * v) * np.sin(np.pi * u), 1, 1); m, rd = panzer(fn, 9, 4, .055, PL, ICE, GOLD, .025); fest(w, K, m, rd); q, f_ = raute(kn + V3(0, .02, .58), (0, .05, 1), (0, 1, 0), .15, .24, .13, '#9fe8f8', GOLD, .34); w.teil(q, K, glut='#2390b8', rund=False); w.teil(f_, K, rund=False)
        for x, l_ in ((0, .42), (.17, .30), (-.17, .30)): p = kn + V3(x, .22, .42); w.teil(zapfen(p, p + V3(x * .8, l_, .16), .075, 6, ('#3f97d0', '#a8e8fa', '#ffffff'), .5), K, rund=False)
        b = w.g('stiefel', 'leder', anteil=.24, vox=.04, k=.08); b.ei(F, f + V3(0, -.10, .02), (.37, .36, .42), '#27457e'); b.kette(F, [(f[0], .205, -.22, .22), (f[0], .232, .22, .26), (f[0] + s * .02, .172, .62, .20)], '#27457e', sx=1.32); b.quader(F, (f[0] + s * .01, .062, .20), (.36, .055, .60), .04, '#1b2c50', k=.03)
        n = 15; a_ = TAU * np.arange(n) / n; O = np.stack([np.sin(a_), 0 * a_ + .3, np.cos(a_)], 1); pelz(w, F, f + O * [.34, 0, .36] + [0, .18, .0], O * [.55, 0, .55] + [0, -.85, 0], O, r_(.32, .42, n), .23, '#86b2dc', '#ffffff', 3, .15, .18)
        fs = um((f[0] + s * .01, .02, -.12), (f[0] + s * .03, .02, .86), (0, 1, 0))
        for i in range(4): t0 = .20 + .185 * i; fn = lambda u, v, t0=t0, i=i: fs(-92 + 184 * u, t0 + .26 * v + .05 * v * (1 - np.abs(2 * u - 1)), (.47 - .062 * i) + .022 * (1 - v), .86 + .03 * i, .92); m, rd = panzer(fn, 8, 2, .045, (PD, PL)[i % 2], (PL, ICE)[i % 2], GOLD, .020, seiten='u'); fest(w, F, m, rd)
        for i, x in enumerate((-.27, -.09, .09, .27)): p = V3(f[0] + x * 1.02, .13, .74 - abs(x) * .38); w.teil(zapfen(p, p + V3(x * .30, -.085, .33 - abs(x) * .2), .078, 6, ('#6fc0e8', '#d0f4ff', '#ffffff'), .6), F, rund=False)
        w.g('schnee').ei(F, (f[0], .50, .20), (.22, .07, .16), SCHNEE)
    # ---------------- Umhang, Rückenkristalle, Halo, Splitter
    def tuch(u, v): x = (2 * u - 1) * (1.02 + .42 * v); return np.stack([x, 4.86 - (3.55 + .22 * np.cos(u * TAU * 4.5) * v) * v - .10 * (2 * u - 1) ** 2, -.92 - .62 * v + .30 * (2 * u - 1) ** 2 * (1 - .4 * v) - (.03 + .09 * v) * np.cos(u * TAU * 4)], -1)
    def mantel(P):
        t = np.clip((4.62 - P[:, 1]) / 1.13, 0, 1.999); i = np.floor(t).astype(int); fy = t - i; x = np.clip((P[:, 0] / (.78 * (1 + .12 * t)) + 1), 0, 1.999); j = np.floor(x).astype(int); fx = x - j; W = {f'Mantel{a}{b}': np.zeros(len(P)) for a in range(3) for b in range(3)}
        for dj, wx in ((0, 1 - fx), (1, fx)):
            for di, wy in ((0, 1 - fy), (1, fy)):
                for q in range(len(P)): W[f'Mantel{j[q] + dj}{i[q] + di}'][q] += wx[q] * wy[q]
        return W
    m, rd = panzer(tuch, 20, 9, .035, '#38589f', '#243f80', '#cfeeff', .024, 'samt', 'url', beid=True); w.teil(m, mantel); w.teil(rd, mantel)
    for v_ in (.80, .86): u = np.linspace(.01, .99, 28); w.teil(rohr(tuch(u, 0 * u + v_) - V3(0, 0, .035), .015, 4 / S.q, 'metall', '#ffd27a'), mantel)
    for x in (.18, .5, .82): w.teil(flocke(.27, .017, '#c8f4ff').sz().t(*(tuch(np.array([x]), np.array([.58]))[0] - V3(0, 0, .075))), mantel, glut='#1c86b0')
    for i in range(17): u = (i + .5) / 17; p = tuch(np.array([u]), np.array([1.0]))[0]; w.teil(zapfen(p + V3(0, .06, 0), p - V3(0, r_(.20, .46), 0), .052, 5, ('#8fd4f0', '#c8f2ff', '#ffffff'), .75), mantel, rund=False)
    for i in range(11): t = (i - 5) / 5; d = norm(V3(t * 1.15, 1.0 - .30 * abs(t), -.38)); p = V3(t * .62, 4.52 + .12 * (1 - abs(t)), -.86); w.teil(zapfen(p, p + d * (1.95 - .72 * abs(t)) * (1 if i % 2 else .78), .185 - .05 * abs(t), 6, ('#2478bc', '#74d2f0', '#ffffff'), .42, .14), 'Shards', rund=False, glut=leucht(.22))
    Hq = lambda m: m.t(*HM); ri = lambda R: np.array([(np.cos(a) * R, np.sin(a) * R, 0) for a in np.linspace(0, TAU, 49)]); w.teil(Hq(rohr(ri(1.66), 1.0, quer=np.array([(-.030, -.055), (.030, -.055), (.044, 0), (.030, .055), (-.030, .055), (-.044, 0)])[::-1], stoff='metall', c=GOLD, geschlossen=True)), 'Halo'); w.teil(Hq(rohr(ri(1.50), .017, 4 / S.q, 'eis', KR, geschlossen=True)), 'Halo', glut=GLUT)
    w.teil(Hq(flocke(1.49, .036, '#c8f4ff', ((.40, .20), (.60, .30), (.79, .20)), 5)), 'Halo', glut='#2fa6d0')
    for i in range(12):
        a = TAU * i / 12 + np.pi / 2; d = V3(np.cos(a), np.sin(a), 0); g_ = i % 2 == 0; S.rng = np.random.default_rng(9 + i % 2); w.teil(Hq(zapfen(d * 1.60, d * (1.755 if g_ else 1.75), .10 if g_ else .06, 6, ('#5fc4ec', '#a8f0ff', '#ffffff'), .7, doppelt=False)), 'Halo', rund=False, glut=leucht(.45)); w.teil(Hq(zapfen(d * 1.62, d * (1.28 if g_ else 1.42), .065, 5, ('#5fc4ec', '#a8f0ff', '#ffffff'), .7)), 'Halo', rund=False, glut=leucht(.45)); w.teil(Hq(kugelteil(d * 1.655, (.10, .10, .075), '#ffdf90', 6, 'metall') if LOD['q'] else richten(dreh([(.0, -.07), (.10, -.07), (.115, 0), (.10, .07), (0, .07)], 8 / S.q, 'metall', '#ffdf90'), d * 1.655, (0, 0, 1))), 'Halo')
    S.rng = r
    for i, p in enumerate(SP): l_ = (.42, .34, .38)[i // 2]; d = norm(V3(r_(-.2, .2), 1, r_(-.2, .2))); w.teil(zapfen(p - d * l_, p + d * l_, l_ * .36, 6, ('#3fa4dc', '#a8ecfc', '#ffffff'), .42, .18, doppelt=True), f'Splitter{i}', rund=False, glut=leucht(.42))
    w.fokus((0, 5.55, .70), .80, 1.55); koloss_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#3f7fc8', auf=32))
