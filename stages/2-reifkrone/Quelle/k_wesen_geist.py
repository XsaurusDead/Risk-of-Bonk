"""Kreaturen der Reifkrone, Teil 3: Schneegeist und Frostlaterne (beide schweben)."""
import mimik
from k_wesen import *
from bau import rohr, spline, dreh, kugel, platte
def tuchfein(P, g):
    """Schwerer Winterstoff: senkrechte Falten, feine Fasern, kein Webmuster (das flimmert in der Spieltextur)."""
    f = S3.nz(P * [1, .28, 1], 9, 3, 3); q = S3.nz(P * [1, .5, 1], 34, 5, 2); return .0085 * f + .0018 * q, (1 + .20 * f + .07 * q)[:, None]
RING = [(np.sin(a), np.cos(a)) for a in np.arange(8) * TAU / 8 + np.pi / 2]   # Winkel wie die Knochen Veil0…7 (0 = +x, 2 = +z)


@wesen('SnowWraith', 'Schneegeist')
def schneegeist():
    w = Wesen('SnowWraith', 'Schneegeist', f'{ALT}/SnowWraith.json', 2.1, (15000, 4800), 1024, 3, .018); wurzel(w); w.rumpf = 'Hip'; N_, D, H, R_, G = '#1c3f78', '#0c1c3c', '#4d8ac4', '#dff2fd', '#9fdcf2'
    w.knochen('Haube', 'Head', (0, 2.080, -.130), (120, 7, .8)); w.knochen('Kranz', 'Hip', (0, 1.330, 0)); w.spitze = {'Haube': V3(0, .16, -.20)}
    for s in (1, -1):
        gelenk_ = w.knochen(f'Elle{s}', f'Arm{s}', (s * .430, 1.330, .060)); w.knochen(f'Hand{s}', f'Elle{s}', (s * .520, 1.245, .300)); w.knochen(f'Finger{s}', f'Hand{s}', (s * .545, 1.225, .385)); w.knochen(f'Aermel{s}', f'Elle{s}', (s * .500, 1.200, .200), (75, 6, 1.4)); w.spitze[f'Aermel{s}'] = V3(s * .02, -.24, -.02); w.knochen(f'Schal{s}', 'Hip', (s * .060, 1.610, -.200), (70, 5, 1.0)); w.knochen(f'Schal{s}b', f'Schal{s}', (s * .110, 1.330, -.290), (60, 5, 1.0)); w.spitze[f'Schal{s}b'] = V3(s * .03, -.28, -.08)
    for i, (x, z) in enumerate(RING): w.feder.append((f'Veil{i}', (85, 6, .8))); w.knochen(f'VeilB{i}', f'Veil{i}', (x * .345, .620, z * .345), (60, 5, 1.0)); w.spitze[f'VeilB{i}'] = V3(x * .02, -.40, z * .02)
    g = w.g('robe', 'stoff', amp=1.7, anteil=1.2); m = w.g('mantel', 'stoff', amp=1.5, anteil=.9); f = w.g('pelz', 'fell', amp=1.5, anteil=.8); e = w.g('eis', 'haut', amp=.8, anteil=.9); w.haut = 'robe'; g.fein = m.fein = tuchfein
    # Robe: Leib, Rock aus acht Bahnen mit zerrissenen Säumen
    g.kette('Hip', [(0, 1.620, -.010, .150), (0, 1.450, 0, .180), (0, 1.270, 0, .150), (0, 1.140, 0, .185)], N_, sy=.86, seite=(1, 0, 0), k=.05); r = S.rng
    for i, (x, z) in enumerate(RING):
        V_, B_ = f'Veil{i}', f'VeilB{i}'; t = (z, 0, -x); q = lambda R, y, o=0: (x * R + z * o, y, z * R - x * o); tief = (0, .10, .02, .14, .05, .12, 0, .08)[i]; g.kette(['Hip', V_, B_, B_], [(*q(.150, 1.130), .095), (*q(.262, .960), .114), (*q(.345, .640), .096), (*q(.375, .330), .056), (*q(.385, .042 + tief, .025), .005)], [N_, N_, H, G], sx=1.20, sy=.36, seite=t, k=.016)
        for o, y0, y1, r0 in ((.085, .62, .20 + .5 * tief, .062), (-.090, .70, .30 + .4 * tief, .058), (.040, .40, .135 + .6 * tief, .046)): g.kette(B_, [(*q(.342, y0, o), r0 * .85), (*q(.368, (y0 + y1) / 2, o * 1.30), r0 * .55), (*q(.378, y1, o * 1.60), .005)], [H, G], sy=.42, seite=t, k=.012)
    g.ei('Hip', (0, .600, 0), (.255, .56, .255), D, None, .03, 1)
    # Schultermantel, lagenweise spitz auslaufend
    m.kette('Hip', [(0, 1.700, -.01, .135), (0, 1.610, -.01, .245)], N_, sy=.78, seite=(1, 0, 0), k=.05); [m.ei('Hip', (s * .245, 1.565, 0), (.135, .100, .135), N_, (0, 0, -s * 22), .05) for s in (1, -1)]
    for i in range(16):
        a = TAU * (i + .5) / 16; x, z = np.sin(a), np.cos(a); lang = .30 + .08 * (i % 2) + .10 * max(0, -z); sx, sz = 1.36 + .20 * abs(x), 1.0; p = V3(x * .175 * sx, 1.600 - .02 * abs(x), z * .185 * sz); d = V3(x * .10 * sx, -lang * .6, z * .10); m.kette('Hip', [(*p, .070), (*(p + d), .062), (*(p + d * 1.72), .006)], [N_, H], sx=1.05, sy=.36, seite=(z, 0, -x), k=.022)
    for s in (1, -1):   # Schalenden im Rücken
        S0, S1 = f'Schal{s}', f'Schal{s}b'; m.kette([S0, S0, S1, S1], [(s * .050, 1.640, -.170, .055), (s * .075, 1.500, -.260, .075), (s * .110, 1.330, -.290, .082), (s * .135, 1.150, -.320, .066), (s * .140, 1.000, -.350, .006)], [H, H, G, R_], sy=.26, seite=(1, 0, 0), k=.02)
    # Kragen aus Frostpelz
    for i in range(20): a = TAU * i / 20; x, z = np.sin(a), np.cos(a); p = V3(x * .175, 1.690 - .035 * z, z * .150 - .015); f.ei('Hip', p, (.055, .050, .055), R_, None, .03); zottel(f, 'Hip', p, V3(x, -.35 + .5 * (i % 2), z), .125 + .03 * (i % 3), .040, R_, .02, .5)
    # Kapuze mit offener Front
    g2 = w.g('haube', 'stoff', amp=1.7, anteil=1.05); g2.kopfstueck = (3000, 700); g2.fein = tuchfein; g2.ei('Head', (0, 1.870, -.020), (.230, .255, .245), N_, None, .04); g2.kette('Head', [(0, 1.960, -.03, .200), (0, 2.080, -.120, .135)], N_, k=.05); g2.kette(['Haube', 'Haube'], [(0, 2.080, -.130, .125), (0, 2.190, -.260, .070), (0, 2.170, -.390, .006)], [N_, H], k=.04); g2.kette('Head', [(0, 2.050, .03, .100), (0, 2.185, .015, .075), (0, 2.310, -.06, .006)], N_, k=.05)
    g2.kette('Head', [(0, 2.040, .200, .080), (0, 1.900, .245, .128), (0, 1.740, .235, .110), (0, 1.640, .220, .06)], D, sx=1.12, k=.02, op=1); g2.ei('Head', (0, 1.850, .090), (.165, .200, .180), D, None, .02, 1)
    # Gesicht: blasse Frostkönigin im Dunkel der Kapuze, mit Raureif auf den Wangen und langen Eissträhnen
    def reif_(q, C, N):
        x, y, z = q.T; a = np.abs(x); n = S3.nz(q, 26, 9, 3); C = misch(C, '#2f6fb0', .60 * maske(np.hypot((a - .095) / 1.25, y - .010), .098, .050) * maske(z, .06, .12)); f = flocke_ab(a - .128, y + .062, .044); C = misch(C, '#f4fdff', .95 * maske(f, .0062, .0026) * maske(z, .04, .08)); d = np.abs(a - .032 - .10 * np.clip(y - .09, 0, 1) - .004 * n) ; C = misch(C, '#3f86c4', .75 * maske(d, .0075, .0030) * maske(y, .085, .100) * maske(y, .190, .160)); C = misch(C, '#3f86c4', .70 * maske(np.hypot(x / .010, (y - .118) / .020), 1.1, .75) * maske(z, .1, .14)); return misch(C, '#ffffff', .55 * maske(n + 3 * (y - .16), .1, .7))
    ge = mimik.kopf(w, '#a9d6f0', .60, mitte=(0, .398, .062), breit=.92, kinn=.70, kinnh=.010, nase='stups', nr=.92, ohr=0, iris='#22c8ff', auge=1.04, mund=-.006, mb=.80, voll=.95, braue='#e6f8ff', bd=.95, bw=-24, bh=-.004, wimpern=True, wk=.30, wange='#5c9ed8', lippe='#3a78b8', schatten='#1c3f78', lidc='#3f7fc0', offen=.70, hals=0, leucht=1.3, muster=reif_, aug=dict(weiss='#b4dcfa', pup=.24, rand='#0c2450')); ge.fest = 6200; ge.glut = lambda P, C, N, g: C * [.03, .14, .20] * .8; g_ = w.H(0, -.20, .02)
    ge.kette('Head', [(*w.H(0, -.12, -.02)[:3], .060), (*(w.P['Head'] + V3(0, .02, -.01)), .058)], '#8fc4e6', k=.02)
    L_ = [(k_, [(*(w.H(s * x0, .150 - .02 * j, .060 - .05 * j)[:3]), .020), (*(w.H(s * (x0 + .075), .02, .085 - .05 * j)[:3]), .024), (*(w.H(s * (.245 + .02 * j), -.17, .115 - .05 * j)[:3]), .021), (s * (.150 + .020 * j), 1.640, .185 - .02 * j, .020), (s * (.128 + .034 * j), 1.520 - .03 * j, .262 - .02 * j, .015), (s * (.120 + .038 * j), 1.400 - .05 * j, .290 - .02 * j, .002)]) for s in (1, -1) for j, x0, k_ in ((0, .10, ['Head', 'Head', 'Head', 'Head', 'Hip', 'Hip']), (1, .145, ['Head', 'Head', 'Head', 'Head', 'Hip', 'Hip']), (2, .175, ['Head', 'Head', 'Head', 'Head', 'Hip', 'Hip']))]; mimik.straehnen(w, L_, ('#d8f0ff', '#b4dcf6', '#f2fbff'), n=22, m=8)
    for s in (1, -1): [zacke(w, 'Head', w.H(s * x, y, .125 - x * .35)[:3], w.H(s * (x + .03), y + l, .135 - x * .35)[:3], .0125, n=5, c=('#8fd4f0', '#d8f6ff', '#ffffff'), glow=.3) for x, y, l in ((.035, .182, .120), (.085, .172, .090), (.130, .150, .070))]
    zacke(w, 'Head', w.H(0, .178, .150)[:3], w.H(0, .345, .165)[:3], .0165, n=5, c=('#8fd4f0', '#d8f6ff', '#ffffff'), glow=.4)
    # Goldsaum der Kapuze, auf die Kante gelegt
    g2.fertig(); an = np.radians(np.linspace(-148, 148, 37)); K = np.stack([np.sin(an) * (.185 - .02 * np.abs(an) / np.pi), 1.870 + np.cos(an) * .215 + .03 * np.exp(-(an / .35) ** 2), .165 + .035 * np.cos(an * .5)], 1); K, KN = g2.drauf(K, .004, 6); K = K + KN * .004
    for _ in range(3): K[1:-1] = K[1:-1] * .5 + (K[:-2] + K[2:]) * .25
    w.teil(rohr(spline(K, 2), lambda t: .0165 + .004 * np.sin(t * 36 * np.pi) ** 2, 8 / S.q, 'metall', GOLD), 'Head')
    for i in (4, 9, 27, 32): fassung(w, 'Head', K[i] + KN[i] * .012, KN[i] + V3(0, 0, .8), V3(0, 1, 0), .016, .024, .011)
    fassung(w, 'Head', K[18] + V3(0, .012, .016), (0, .30, .95), (0, 1, 0), .034, .062, .024, fd=.40)
    for i, l in ((7, .11), (12, .07), (24, .08), (29, .12), (2, .14), (34, .13)): zacke(w, 'Head', K[i] + V3(0, .004, .004), K[i] + V3(0, -l, .012), .014, n=5)
    # Arme, Trichterärmel, Knochenhände mit Eiskrallen
    for s in (1, -1):
        A, E, Hd, Fi, Ae = (f'{b}{s}' for b in ('Arm', 'Elle', 'Hand', 'Finger', 'Aermel')); a, el, h = w.P[A], w.P[E], w.P[Hd]; q = lambda x, y, z: V3(s * x, y, z)
        g.kette([A, A, E, E], [(*q(.215, 1.590, 0), .098), (*q(.340, 1.450, .020), .094), (*el, .090), (*q(.480, 1.275, .195), .118), (*q(.512, 1.240, .272), .138)], [N_, N_, N_, H], k=.03); g.kette(E, [(*q(.490, 1.262, .215), .090), (*q(.530, 1.222, .330), .128)], D, k=.012, op=1)
        for o, l in ((-.075, .17), (-.030, .25), (.022, .29), (.072, .20)): p = q(.497 + o * .8, 1.150, .215 + abs(o) * .3); g.kette(Ae, [(*p, .046), (*(p + V3(0, -l * .5, -.02)), .038), (*(p + V3(s * .01, -l, -.03)), .005)], [H, G], sy=.42, seite=(1, 0, 0), k=.022)
        e.kette(E, [(*q(.470, 1.290, .170), .034), (*q(.514, 1.248, .292), .030)], G, k=.012); e.ei(Hd, q(.528, 1.238, .338), (.042, .028, .056), G, (18, s * 14, 0), .014)
        for j, (dx, dy, l) in enumerate(((-.034, .010, .150), (-.011, .016, .178), (.013, .012, .168), (.036, .002, .138))): b0 = q(.530 + dx, 1.232 + dy, .380); b1 = b0 + q(dx * .5, .016, l * .42); b2 = b1 + q(dx * .3, -.034, l * .40); e.kette(Fi, [(*b0, .0145), (*b1, .0125), (*b2, .0095)], G, k=.006); e.ei(Fi, b1, (.0155,) * 3, R_, k=.005); zacke(w, Fi, b2 - q(0, .002, .008), b2 + q(dx * .1, -.062, l * .30), .0125, n=5, sch=.35, fuss=.9, glow=.5, klein=False)
        b0 = q(.490, 1.225, .345); b1 = b0 + q(-.050, -.004, .048); e.kette(Hd, [(*b0, .015), (*b1, .012)], G, k=.008); zacke(w, Hd, b1, b1 + q(-.018, -.038, .062), .0125, n=5, sch=.35, fuss=.9, glow=.5, klein=False)
        ax = norm(q(.530, 1.222, .330) - q(.490, 1.262, .215)); w.teil(richten(dreh([(.118, -.012), (.140, -.010), (.147, .004), (.140, .018), (.122, .018)][::-1], 24 / S.q, 'metall', GOLD), q(.514, 1.238, .280), ax), E); fassung(w, E, q(.520, 1.378, .305), norm(q(.06, .92, .38)), (0, 0, 1), .018, .028, .011)
        for x, y, z, dx, dy, dz, l, r_ in ((.265, 1.640, -.010, .42, .88, -.18, .30, .046), (.320, 1.605, .035, .78, .60, .18, .21, .037), (.325, 1.600, -.065, .72, .55, -.42, .22, .037), (.225, 1.665, .055, .15, .92, .32, .17, .031), (.215, 1.665, -.085, .18, .85, -.50, .20, .032), (.365, 1.555, -.010, .97, .22, -.05, .14, .028)): d = norm(q(dx, dy, dz)); p = q(x, y, z); zacke(w, 'Hip', p - d * .05, p + d * l, r_, glow=.45)
    # Brustraute, Gürtel, Schärpe, Ketten
    fassung(w, 'Hip', (0, 1.440, .318), (0, .10, 1), (0, 1, 0), .070, .118, .046, fd=.42); w.teil(reif((0, 1.205, 0), (0, 1, 0), .168, .060, .020, GOLD, 30, .87), 'Hip'); fassung(w, 'Hip', (0, 1.205, .166), (0, 0, 1), (0, 1, 0), .036, .052, .022)
    for a in np.radians((38, -38, 75, -75, 115, -115, 155, -155)): n_ = V3(np.sin(a), 0, np.cos(a) / .87); w.teil(richten(kugelteil((0, 0, 0), (.013, .008, .013), KR, 8), V3(np.sin(a) * .190, 1.205, np.cos(a) * .166), n_), 'Hip', glut=GLUT)
    for s in (1, -1):
        L = spline([(s * .045, 1.175, .190), (s * .105, 1.085, .235), (s * .190, 1.095, .200), (s * .215, 1.180, .110)], 4)
        for i in range(0, len(L) - 1): t_ = norm(L[min(i + 1, len(L) - 1)] - L[i]); o = V3(0, 0, 1) if i % 2 else norm(np.cross(t_, [0, 0, 1])); w.teil(reif(L[i] + V3(0, 0, .012), o, .012, .008, .005, GOLD, 6, wulst=False), 'Hip')
        fassung(w, 'Hip', L[len(L) // 2] + V3(0, -.040, .020), (0, 0, 1), (0, 1, 0), .014, .028, .010)
    # Rückgrat aus Eis im Inneren des Rocks und kreisende Splitter
    for i in range(6): y = 1.02 - .135 * i; zacke(w, 'Hip', (0, y + .02, 0), (0, y - .150, 0), .062 - .007 * i, n=6, sch=.35, glow=.8); [zacke(w, 'Hip', (s * .025, y, 0), (s * (.150 - .016 * i), y - .055, .055), .016, n=4, glow=.6) for s in (1, -1)]
    for i in range(6): a = TAU * i / 6; c, s_ = np.cos(a), np.sin(a); p = V3(c * .635, 1.330, s_ * .635); zacke(w, 'Kranz', p + V3(0, 0, 0), p + V3(0, .105, 0), .030, n=5, sch=.45, fuss=.9, glow=.6, klein=False); zacke(w, 'Kranz', p + V3(0, .004, 0), p - V3(0, .085, 0), .029, n=5, sch=.35, fuss=.9, glow=.6, klein=False); a += TAU / 12; p = V3(np.cos(a) * .660, 1.350, np.sin(a) * .660); zacke(w, 'Kranz', p, p + V3(0, .055, 0), .015, n=4, glow=.6); zacke(w, 'Kranz', p, p - V3(0, .050, 0), .015, n=4, glow=.6)
    def zeichen(P): x, y, z = P.T; a = np.arctan2(x, z); d = flocke_ab(a * .345, y - .660, .098); return np.where((z > .1) & (np.abs(a) < .6), d, 9)
    def saum(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 5, 9, 3); n2 = S3.nz(P, 16, 4, 2); C = misch(C, D, .55 * maske(n, .05, .6) * maske(y, .5, .9)); C = misch(C, '#d9f6ff', .85 * maske(y + .05 * n + .03 * n2, .34, .16)); C = misch(C, '#e6f6ff', .45 * maske(N[:, 1] + .4 * n2, .55, 1.0)); ri = np.abs(np.sin(np.arctan2(x, z) * 28 + 3 * n)); C = C * (1 - .16 * maske(ri, .35, .05) * maske(y, 1.12, 1.0))[:, None]; d = zeichen(P); return misch(C, '#d8fbff', maske(d, .0125, .006))
    g.malen.append(saum); g.glut = lambda P, C, N, g: lin(GLUT) * np.clip(maske(zeichen(P), .0125, .006) + .22 * maske(zeichen(P), .045, 0) + .30 * maske(P[:, 1] + .05 * S3.nz(P, 5, 9, 3), .26, .08), 0, 1)[:, None]
    def rand(P, C, N, g): x, y, z = P.T; n = S3.nz(P, 9, 9, 3); C = misch(C, '#e9f8ff', .75 * maske(N[:, 1] + .45 * n, .55, 1.0)); return misch(C, '#d9f3fd', .70 * maske(y + .02 * n, 1.32, 1.24) * maske(z, -.24, -.18))
    m.malen.append(rand)
    def haubenton(P, C, N, g): x, y, z = P.T; n = S3.nz(P, 8, 9, 3); C = misch(C, '#e9f8ff', .55 * maske(N[:, 1] + .5 * n, .75, 1.1)); C = misch(C, D, .5 * maske(n, .1, .6)); inn = maske(np.sqrt((x / .185) ** 2 + ((y - 1.86) / .22) ** 2), 1.04, .90) * maske(z, -.10, -.02); return misch(C, '#050b18', .9 * inn)
    g2.malen.append(haubenton)
    e.glut = lambda P, C, N, g: C * [.05, .30, .45] * .5
    w.fokus((0, 1.87, .13), .24, 2.2); geist_bewegung(w); mimik.zahm(w, 'Kiefer', .55); return mimik.mimik(w, 64, 5)


@wesen('FrostLantern', 'Frostlaterne')
def frostlaterne():
    w = Wesen('FrostLantern', 'Frostlaterne', f'{ALT}/FrostLantern.json', 2.0, (13000, 4000), 1024, 3, .016); w.qteil = .52; wurzel(w); N_, D, H, G = '#1d4480', '#0d2044', '#4d8ac4', '#8fe6f8'; KU = '#c8783c'
    w.knochen('Ring', 'Lid', (0, 2.030, 0)); w.knochen('Zunge', 'Flame', (0, 1.440, 0), (130, 6, -1.2)); w.spitze = {'Zunge': V3(0, .22, 0)}; w.knochen('Zapfen', 'Hip', (0, .930, 0), (160, 6, 2))
    w.spitze['Zapfen'] = V3(0, -.3, 0); w.knochen('Zahn1', 'Flame', (0, 1.235, .10))
    for s in (1, -1): w.knochen(f'Arm{s}', 'Flame', (s * .110, 1.270, .070)); w.knochen(f'Hand{s}', f'Arm{s}', (s * .150, 1.225, .310))
    for i, (x, z) in enumerate(RING): w.feder.append((f'Veil{i}', (90, 6, 1.2))); w.knochen(f'VeilB{i}', f'Veil{i}', (x * .370, .520, z * .370), (60, 5, 1.2)); w.spitze[f'VeilB{i}'] = V3(-x * .03, -.35, -z * .03)
    tr = [(x, z) for x, z in RING[1::2]]; [(w.knochen(f'Troepfchen{i}', 'Lid', (x * .425, 1.655, z * .425), (110, 5, 3)), w.spitze.update({f'Troepfchen{i}': V3(0, -.16, 0)})) for i, (x, z) in enumerate(tr)]
    # Gestell: Boden, Ringe, gedrehte Säulen, geschweiftes Dach
    n8 = 32 / S.q; d_ = lambda pr, c, kn, stoff='metall', n=n8, **k: w.teil(dreh(pr, n, stoff, c, **k), kn)
    d_([(0, .930), (.10, .935), (.225, .955), (.300, .985), (.395, .995), (.420, 1.010), (.424, 1.035), (.400, 1.050), (.385, 1.060), (.385, 1.075), (.402, 1.085), (.402, 1.100), (.370, 1.112), (.330, 1.108), (.300, 1.095), (0, 1.090)][::-1], GOLD, 'Hip'); d_([(.385, 1.050), (.405, 1.056), (.405, 1.080), (.385, 1.086)][::-1], '#2d62a8', 'Hip', 'weiss'); d_([(.115, .945), (.150, .905), (.120, .865), (.060, .835), (.0, .828)], GOLD, 'Hip')
    d_([(.300, 1.640), (.385, 1.632), (.412, 1.645), (.412, 1.672), (.385, 1.690), (.300, 1.690)][::-1], GOLD, 'Lid')
    for i in range(16): a = TAU * i / 16; w.teil(kugelteil((np.sin(a) * .424, 1.022, np.cos(a) * .424), .0115, '#ffd98a', 6, 'metall'), 'Hip'); w.teil(kugelteil((np.sin(a) * .414, 1.658, np.cos(a) * .414), .010, '#ffd98a', 6, 'metall'), 'Lid')
    dach = [(.445, 1.668), (.455, 1.688), (.405, 1.735), (.330, 1.790), (.250, 1.850), (.185, 1.915), (.150, 1.965), (.140, 1.985), (0, 1.990)]; d_(dach[::-1], N_, 'Lid', 'ziegel', 48 / S.q)
    rd = lambda y: np.interp(y, [q[1] for q in dach[1:]], [q[0] for q in dach[1:]])
    for i in range(8):   # Dachgrate, Säulen, Eckkristalle
        a = TAU * i / 8 + TAU / 16; x, z = np.sin(a), np.cos(a); L = [(x * (rd(y) + .006), y, z * (rd(y) + .006)) for y in (1.690, 1.735, 1.790, 1.850, 1.915, 1.965)]; w.teil(rohr(spline(L, 2), .0125, 7 / S.q, 'metall', GOLD), 'Lid'); w.teil(kugelteil((x * .462, 1.684, z * .462), (.020, .018, .020), '#ffd98a', 9, 'metall'), 'Lid')
        S_ = [(x * R, y, z * R) for R, y in ((.362, 1.100), (.338, 1.200), (.345, 1.350), (.338, 1.500), (.362, 1.640))]; w.teil(rohr(spline(S_, 3), lambda t: .0165 + .005 * abs(np.cos(t * np.pi)) ** 4, 4, 'metall', KU, quer=[(1, 0), (.42, .42), (0, 1), (-.42, .42), (-1, 0), (-.42, -.42), (0, -1), (.42, -.42)], dreh_=1.25), 'Hip')
        for y in (1.350,): R = np.interp(y, [1.1, 1.2, 1.35, 1.5, 1.64], [.362, .338, .345, .338, .362]); w.teil(kugelteil((x * R, y, z * R), (.027, .018, .027), GOLD, 9, 'metall'), 'Hip')
        d = norm(V3(x, 1.05, z)); p = V3(x * .395, 1.700, z * .395); zacke(w, 'Lid', p - d * .02, p + V3(x * (.146 + .245 * abs(x)), .335 + .03 * (i % 2), z * (.146 + .245 * abs(x))), .050, glow=.5); [zacke(w, 'Lid', p + V3(z * o, .005, -x * o), p + V3(z * o * 2.0 + x * .13, .165, -x * o * 2.0 + z * .13), .026, n=5, glow=.45) for o in (.045, -.045)]
        y = 1.108; o = (-1) ** i * .035; p = V3(x * .325, y, z * .325); zacke(w, 'Hip', p + V3(z * o, -.02, -x * o), p + V3(z * o * 1.4 - x * .02, .13 + .05 * (i % 3), -x * o * 1.4 - z * .02), .021, n=5, glow=.5); zacke(w, 'Hip', p - V3(z * o, .02, -x * o), p + V3(-z * o * 1.6, .085, x * o * 1.6), .015, n=4, glow=.5)
        for k_, l in ((-.10, .07), (.0, .12), (.11, .055)): b = a + TAU / 16 + k_ * 1.6; p = V3(np.sin(b) * .432, 1.672, np.cos(b) * .432); zacke(w, 'Lid', p, p - V3(0, l, 0), .012, n=5)
        a0 = a + TAU / 16; x, z = np.sin(a0), np.cos(a0); fassung(w, 'Lid', V3(x * (rd(1.785) + .004), 1.785, z * (rd(1.785) + .004)), (x, .95, z), (0, 1, 0), .026, .044, .014)
    # Schnee auf dem Dach, Knauf, Tragering
    sn = w.g('schnee', 'moos', amp=.9, anteil=.55)
    for i in range(11):   # Schneezungen laufen vom Knauf über das Dach
        a = TAU * i / 11 + .2 * np.sin(i * 5.0); x, z = np.sin(a), np.cos(a); yu = (1.76, 1.86, 1.715, 1.83, 1.79, 1.70, 1.87)[i % 7]; Y = np.linspace(1.965, yu, 5); r0 = (.046, .038, .050, .042)[i % 4]; sn.kette('Lid', [(x * (rd(y) + .002), y + .004, z * (rd(y) + .002), r0 * f) for y, f in zip(Y, (1.0, 1.0, .92, .95, .80))], '#f3faff', sy=.62, seite=(z, 0, -x), k=.045)
        if i % 3 == 0: a += .28; x, z = np.sin(a), np.cos(a); sn.kette('Lid', [(x * (rd(y) + .004), y + .006, z * (rd(y) + .004), .030) for y in (1.735, 1.700)] + [(x * .462, 1.672, z * .462, .020)], '#f3faff', k=.03)
    sn.ei('Lid', (0, 1.985, 0), (.150, .030, .150), '#f3faff', None, .05)
    d_([(0, 1.980), (.085, 1.985), (.095, 2.005), (.060, 2.020), (.034, 2.030), (.040, 2.050), (.024, 2.066), (0, 2.068)][::-1], GOLD, 'Lid', n=24 / S.q); Rg = [(np.sin(a) * .108, 2.150 - np.cos(a) * .108, 0) for a in np.linspace(0, TAU, 29)]; w.teil(rohr(Rg, lambda t: .0165 + .0055 * np.cos(t * TAU) ** 2, 9 / S.q, 'metall', GOLD, geschlossen=True, up=(0, 0, 1)), 'Ring'); [w.teil(reif((s * .070, 2.232, 0), (s * -.62, .62, 0), .020, .016, .006, '#2d62a8', 12, 1, 'weiss'), 'Ring') for s in (1, -1)]
    # Eisgeist im Inneren: Flammenleib, Grimasse, Hände an den Stäben
    e = w.g('geist', 'glatt', anteil=1.25, k=.035); e.kette('Flame', [(0, 1.130, 0, .175), (0, 1.260, .010, .178), (0, 1.390, .005, .128), (0, 1.440, 0, .100)], G, k=.05); e.kette('Zunge', [(0, 1.430, 0, .100), (.010, 1.540, -.015, .055), (-.020, 1.640, 0, .006)], '#dffcff', k=.04)
    for i in range(9): a = TAU * i / 9 + .35; x, z = np.sin(a), np.cos(a); h = (.27, .18, .24)[i % 3]; e.kette('Flame' if i % 3 else 'Zunge', [(x * .120, 1.200 + .05 * (i % 2), z * .120, .062), (x * .188, 1.300 + h * .35, z * .188, .036), (x * .165, 1.300 + h * .9, z * .165, .004)], ['#6fd8f4', '#dffcff'], k=.03)
    for s in (1, -1):
        e.kette('Flame', [(s * .022, 1.330, .172, .015), (s * .066, 1.362, .152, .024), (s * .118, 1.385, .105, .009)], '#dffcff', k=.014); e.ei('Flame', (s * .068, 1.312, .172), (.044, .027, .040), D, (0, s * 18, s * 26), .008, 1); eisauge(w, 'Flame', (s * .067, 1.311, .142), .032, (s * .34, 0, .94), (1.45, .80), 26, '#ffd85a', '#fffbe0', '#ffcf50', .75)
        A, Hd = f'Arm{s}', f'Hand{s}'; b = a_ = V3(s * np.sin(TAU / 16) * .345, 1.225, np.cos(TAU / 16) * .345); e.kette([A, A, Hd], [(s * .095, 1.270, .080, .036), (s * .190, 1.215, .180, .026), (*(b + V3(s * .022, 0, -.050)), .021), (*(b + V3(s * .012, .005, -.024)), .024)], '#a8f0fb', k=.018)
        for j in range(3): y = 1.225 + (j - 1) * .030; e.kette(Hd, [(*(b + V3(s * .020, (j - 1) * .022, -.026)), .0125), (*(b + V3(-s * .022, (j - 1) * .030, -.012)), .0115), (*(b + V3(-s * .024, (j - 1) * .030 - .004, .022)), .0095), (*(b + V3(s * .004, (j - 1) * .030 - .006, .030)), .0075)], '#c8f6fd', k=.006)
    e.kette('Flame', [(-.082, 1.243, .165, .009), (-.040, 1.224, .188, .020), (0, 1.228, .194, .022), (.040, 1.224, .188, .020), (.082, 1.243, .165, .009)], D, k=.006, op=1)
    for i, x in enumerate((-.060, -.036, -.012, .012, .036, .060)): z = .186 - 5 * x * x; zacke(w, 'Flame', (x, 1.254, z - .008), (x, 1.226 - .008 * (i % 2), z), .0095, n=4, c=('#dffcff', '#ffffff', '#ffffff'), glow=.6); zacke(w, 'Zahn1', (x * .9, 1.203, z - .010), (x * .9, 1.229, z - .004), .0085, n=4, c=('#dffcff', '#ffffff', '#ffffff'), glow=.6)
    def flamme(P, C, N, g): x, y, z = P.T; n = S3.nz(P * [1, .5, 1], 9, 9, 3); C = bunt([(0, '#0f4f9c'), (.30, '#1f8ed2'), (.62, '#56d0f0'), (.88, '#b4f4fd'), (1, '#f4ffff')], np.clip((y - 1.08) / .56 + .22 * n, 0, 1)); d = np.sqrt((np.abs(x) - .067) ** 2 + ((y - 1.311) * 1.5) ** 2); C = misch(C, '#073050', .95 * maske(d, .066, .046) * maske(z, .08, .12)); return misch(C, '#04203c', .95 * maske(np.abs(y - 1.226 - 2.6 * x * x), .026, .014) * maske(np.abs(x), .088, .076) * maske(z, .10, .14))
    e.malen.append(flamme); e.glut = lambda P, C, N, g: np.clip(C ** 1.3 * [.22, .42, .50], 0, 1)
    for i in range(7): a = TAU * i / 7; zacke(w, 'Hip', (np.sin(a) * .150, 1.080, np.cos(a) * .150), (np.sin(a) * .245, 1.185 + .02 * (i % 2), np.cos(a) * .245), .030, n=5, glow=.8)
    # acht Stoff- und Kettenbahnen mit Eiskrallen, unten der Eiszapfen
    g = w.g('bahnen', 'stoff', amp=1.5, anteil=1.3); g.fein = tuchfein
    for i, (x, z) in enumerate(RING):
        V_, B_ = f'Veil{i}', f'VeilB{i}'; q = lambda R, y, o=0: V3(x * R + z * o, y, z * R - x * o); L = [q(.262, .965), q(.345, .770), q(.372, .520), q(.350, .300), q(.300, .150)]; g.kette([V_, V_, B_, B_], [(*p, r_) for p, r_ in zip(L, (.072, .070, .056, .044, .026))], [N_, N_, H, G], sx=1.12, sy=.40, seite=(z, 0, -x), k=.02); [g.kette(B_, [(*q(.368, .470, o), .034), (*q(.366, .330, o * 1.5), .022), (*q(.350, y, o * 1.8), .004)], [H, G], sy=.45, seite=(z, 0, -x), k=.012) for o, y in ((.034, .225), (-.036, .180 + .04 * (i % 2)))]
        for k_, (p, u_, r_, kn) in enumerate(((L[0] * .55 + L[1] * .45, L[1] - L[0], .072, V_), (L[2] * .94 + L[3] * .06, L[3] - L[2], .060, B_), (L[4], L[4] - L[3], .030, B_))): w.teil(richten(dreh([(.92, -.55), (1.16, -.35), (1.16, .35), (.92, .55)][::-1], 10 / S.q, 'metall', GOLD).s_(r_, .022 if k_ < 2 else .018, r_ * .46), p, u_, (x, 0, z)), kn)
        fassung(w, V_, L[0] * .55 + L[1] * .45 + V3(x, .15, z) * .040, (x, .3, z), (0, 1, 0), .018, .030, .012); zacke(w, B_, L[4] + V3(0, .012, 0), q(.235, .035 + .03 * (i % 2)), .030, n=5, sch=.30, fuss=.8, glow=.6)
    zacke(w, 'Zapfen', (0, .860, 0), (0, .420, 0), .075, sch=.30, fuss=.8, glow=.9); [zacke(w, 'Zapfen', (np.sin(a) * .035, .850, np.cos(a) * .035), (np.sin(a) * .105, .640 - .03 * (i % 2), np.cos(a) * .105), .030, n=5, sch=.35, glow=.7) for i, a in enumerate(np.arange(5) * TAU / 5)]
    for i, (x, z) in enumerate(tr):   # Kettchen mit Tropfen
        for j in range(3): w.teil(reif((x * .432, 1.640 - .022 * j, z * .432), (x, 0, z) if j % 2 else (z, 0, -x), .0095, .007, .004, GOLD, 6, wulst=False), f'Troepfchen{i}')
        p = V3(x * .432, 1.555, z * .432); fassung(w, f'Troepfchen{i}', p + V3(x, 0, z) * .008, (x, 0, z), (0, 1, 0), .022, .036, .015); fassung(w, f'Troepfchen{i}', p - V3(x, 0, z) * .008, (-x, 0, -z), (0, 1, 0), .022, .036, .015)
    def tuch(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 9, 9, 3); C = misch(C, '#dff6ff', .8 * maske(y + .05 * n, .34, .20)); a = np.arctan2(x, z); k_ = (a / (TAU / 8)); o = np.abs(k_ - np.round(k_)) * (TAU / 8) * np.hypot(x, z); C = misch(C, GOLD, .85 * maske(np.abs(o - .058), .008, .003) * maske(y, .55, .60)); return misch(C, '#9fe8fa', .9 * maske(flocke_ab((k_ - np.round(k_)) * (TAU / 8) * .36, y - .665, .040), .007, .003))
    g.malen.append(tuch); g.glut = lambda P, C, N, g: lin(GLUT) * (.9 * maske(flocke_ab((lambda k_: (k_ - np.round(k_)) * (TAU / 8) * .36)(np.arctan2(P[:, 0], P[:, 2]) / (TAU / 8)), P[:, 1] - .665, .040), .007, .003))[:, None]
    Z = {(832, 'Hip'): 200, (192, 'Hip'): 64, (320, 'Lid'): 100, (528, 'Lid'): 130, (288, 'Lid'): 70, (504, 'Ring'): 120, (144, 'Hip'): 36, (84, 'Lid'): 14, (360, 'Flame'): 56, (18, 'Lid'): 0, (15, 'Lid'): 0, (15, 'Hip'): 0, (15, 'Veil'): 0, (18, 'Zapfen'): 0, (15, 'Zapfen'): 0, (12, 'Flame'): 0, (12, 'Zahn1'): 0}   # Quest: Dreiecke je Teil, 0 = unverändert
    K_ = [(t['m'].tris, 'Veil' if t['kn'].startswith('Veil') else t['kn'], np.linalg.norm(np.ptp(t['m'].P, axis=0))) for t in w.teile]; w.qeinzeln = {i: Z[t, kn] for i, (t, kn, l) in enumerate(K_) if (t, kn) in Z and (t != 15 or l > .14)}
    w.haut = 'geist'; w.fokus((0, 1.29, .15), .20, 1.7); laterne_bewegung(w); return w
