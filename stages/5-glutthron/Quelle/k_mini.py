"""Vharok, der Glutritter: Minibosse-Gegner der Ebene 5. Trefferzeit im Clip = Ausholzeit im Spiel × 1,2 (v2/js/minibosse.js)."""
import mimik
from k_imp import *
from bau import M, normalen
from natur import rampe
SW, OB, OBH, GL, GLH = '#221c22', '#4b4450', '#827a88', '#ff7a1c', '#ffd27a'
HR, HL = V3(-.76, 1.20, .22), V3(.76, 1.20, .20)             # Hände in Ruhe


def _skelett():
    L = [('Root', None, (0, 0, 0)), ('Becken', 'Root', (0, 1.28, 0)), ('Body', 'Becken', (0, 1.42, 0)), ('Head', 'Body', (0, 2.24, .03)), ('Kern', 'Body', (0, 1.90, .22)), ('Helm0', 'Head', (0, 2.66, -.06)), ('Helm1', 'Helm0', (0, 2.84, -.24)), ('Helm2', 'Helm1', (0, 2.88, -.50))]
    for s in (1, -1): L += [(f'Arm{s}', 'Body', (s * .46, 2.04, -.02)), (f'Elbow{s}', f'Arm{s}', (s * .66, 1.62, -.07)), (f'Leg{s}', 'Becken', (s * .19, 1.22, 0)), (f'Knee{s}', f'Leg{s}', (s * .24, .70, .05)), (f'Foot{s}', f'Knee{s}', (s * .27, .16, -.05))]
    L += [('Weapon', 'Elbow-1', tuple(HR)), ('Lohe0', 'Weapon', tuple(_kl(.62))), ('Lohe1', 'Weapon', tuple(_kl(1.04))), ('Lohe2', 'Weapon', tuple(_kl(1.46))), ('Schurz0', 'Becken', (0, 1.24, .20)), ('Schurz1', 'Schurz0', (0, .92, .27))]
    for j, x in enumerate((-.30, 0, .30)): L += [(f'Um{j}0', 'Body', (x, 2.06, -.24)), (f'Um{j}1', f'Um{j}0', (x * 1.15, 1.52, -.38)), (f'Um{j}2', f'Um{j}1', (x * 1.3, .92, -.50))]
    return skelett('EmberKnight', L, [[-1.2, 0, -1.0], [1.2, 3.2, 1.0]])


AX = norm(V3(-.10, .95, .26)); KB = basis(AX, (0, 0, 1))      # Schwertachse und Klingenlage (Breite quer, Fläche nach vorn)
def _kl(y, x=0, z=0): return HR + KB @ V3(x, y, z)


def facetten(T, C, stoff='eisen'):
    T = np.asarray(T, float); V = T.reshape(-1, 3); fn = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]) + 1e-12); return M(V, np.repeat(fn, 3, 0), bau.uv(stoff, V[:, 1], V[:, 0] + .5 * V[:, 2], .1), np.clip(np.repeat(np.asarray(C, float), 3, 0), 0, 1), np.zeros(len(V)), np.arange(len(V)).reshape(-1, 3))


def grossklinge():
    """Klinge in Ortslage (y entlang der Klinge): gezackte Schneiden, Hohlkehle mit Lava."""
    Y = [.24, .30, .42, .56, .60, .74, .90, .95, 1.10, 1.28, 1.33, 1.50, 1.66, 1.80, 1.92, 2.04]; W = [.070, .118, .134, .150, .118, .122, .138, .106, .110, .124, .094, .098, .108, .082, .050, .0]; pr = ((-1, 0), (-.62, .72), (-.26, 1), (0, .28), (.26, 1), (.62, .72), (1, 0)); fa = ('#e8a070', OB, '#5a1408', '#5a1408', OB, '#e8a070'); d = .026; T, C = [], []
    for z in (1, -1):
        G = np.array([[(x * wi, y - .05 * abs(x) * (1 if i not in (4, 7, 10) else -.2), z * d * h * min(1, wi / .09)) for x, h in pr] for i, (y, wi) in enumerate(zip(Y, W))])
        for i in range(len(Y) - 1):
            for j in range(6):
                a, b, e, f = G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]
                for t in ((a, b, e), (a, e, f)):
                    if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-9: T.append(t if z > 0 else t[::-1]); C.append(lin(fa[j]))
    return facetten(T, C)


def flamme(p, d, o, l, b, seed=0):
    """Züngelnde Flamme aus drei Blättern."""
    p, d, o = a3(p), norm(a3(d)), a3(o); q = np.cross(d, norm(o)); return [blatt3(p + q * dx * b, d + q * dx * .5 + a3(o) * .05 * k, o, l * lk, b * bk, '#a01c04', '#e87818', 'lanze', 6, .12, hg, .10, 'weiss') for k, (dx, lk, bk, hg) in enumerate(((0, 1, .62, .10), (-.42, .68, .44, -.16), (.42, .74, .44, .20)))]
def flammglut(p, d, l): return lambda P, N, C: np.clip(lin('#f03004') * .85 + (lin('#ff9a1c') - lin('#f03004')) * np.clip(((P - a3(p)) @ norm(a3(d))) / l, 0, 1)[:, None], 0, 1)


@wesen('EmberKnight', 'Vharok, der Glutritter', 'Minibosse')
def glutritter():
    w = Glutwesen('EmberKnight', 'Vharok, der Glutritter', _skelett(), 2.7, (17500, 5200), 1024, 2, .018, q=.70); w.basis = 21000; r = S.rng
    w.feder = [(f'Um{j}{i}', (k, d, 1.0)) for j in range(3) for i, (k, d) in enumerate(((95, 7), (75, 6), (62, 5.2)))] + [('Helm0', (150, 8, 0)), ('Helm1', (100, 6, 0)), ('Helm2', (80, 5, 0)), ('Lohe0', (420, 24, 0)), ('Lohe1', (330, 20, 0)), ('Lohe2', (260, 17, 0)), ('Schurz0', (95, 7, 1.0)), ('Schurz1', (75, 6, 1.0))]
    w.spitze = {**{f'Um{j}2': V3((j - 1) * .05, -.66, -.08) for j in range(3)}, 'Helm2': V3(0, -.10, -.30), 'Schurz1': V3(0, -.36, .04), **{f'Lohe{i}': AX * .34 for i in range(3)}}
    k = w.g('haut', 'leder', anteil=.55, vox=.018, k=.03, mass=.6); p = w.g('ruestung', 'metall', anteil=2.0, amp=1.4, vox=.0145, k=.012, saum=.10); w.haut = 'haut'; ri = lambda P: riss(P, 4.6, 5, .034, .50, (.10, .55)); mit_riss(w, p, ri, .005); mit_riss(w, k, lambda P: riss(P, 6.5, 9, .060, .55, (-.35, .30)), .003)
    # ---- Unterzeug aus verkohltem Leder, Leib mit Glut in den Fugen
    k.kette('Becken', [(0, 1.16, 0, .20), (0, 1.34, 0, .20)], SW, sx=1.12, sy=.84); k.kette('Body', [(0, 1.36, 0, .19), (0, 1.62, 0, .205), (0, 1.94, -.01, .28)], SW, sx=1.10, sy=.82, k=.05); k.kette('Head', [(0, 2.12, 0, .14), (0, 2.27, -.02, .125)], SW)
    # ---- Brustharnisch: gewölbte Brust, Bauchschienen, Halsberge, Rückenplatte
    p.ei('Body', (0, 1.92, .01), (.385, .275, .290), OB, None, .04); [p.ei('Body', (s * .165, 1.955, .165), (.195, .165, .130), OB, (0, s * 16, s * 4), .035) for s in (1, -1)]; p.ei('Body', (0, 1.90, .325), (.135, .135, .11), SW, None, .014, 1); p.kette('Body', [(0, 2.11, .215, .020), (0, 2.055, .262, .030)], OBH, k=.02); p.ei('Body', (0, 1.90, .325), (.120, .120, .10), SW, None, .012, 1)
    for y, R in ((1.690, .292), (1.600, .272), (1.510, .262), (1.425, .274)): p.ei('Body' if y > 1.45 else 'Becken', (0, y, .004), (R, .062, R * .82), OB if y != 1.60 else '#2e2932')
    p.kette('Body', [(0, 2.110, -.02, .215), (0, 2.165, -.030, .240)], OB, sy=.80, k=.014); p.ei('Body', (0, 2.30, .02), (.220, .165, .225), SW, None, .012, 1)
    g_ = a3([[np.cos(a) * .125, 1.90 + np.sin(a) * .125, .262 + .020 * abs(np.cos(a)) ** 2] for a in np.linspace(0, TAU, 25)[:-1]]); w.teil(rohr(g_, .024, 6, 'metall', AU, geschlossen=True), 'Kern'); w.teil(kugelteil((0, 1.90, .205), (.105, .105, .060), '#ffb03a', 16, 'weiss'), 'Kern', glut='#ff8a20')
    for a in np.radians((45, 135, 0, 90)): d = V3(np.cos(a), np.sin(a), 0) * .125; w.teil(rohr(np.array([V3(0, 1.90, .268) - d, V3(0, 1.90, .300), V3(0, 1.90, .268) + d]), .0125, 5, 'eisen', OB), 'Kern')
    for a in np.radians(np.arange(8) * 45 + 22.5): d = V3(np.cos(a), np.sin(a), .1); q = V3(0, 1.90, .262) + d * [.138, .138, 0]; heissdorn(w, 'Kern', q, q + d * [.085, .085, .45], .022, AUD, AUH, (0, 0, .05), 5, 3, 'metall', von=.7, k=.6)
    # ---- Gürtel mit Dämonenfratze, Tassetten
    w.teil(reif((0, 1.335, .003), (0, 1, 0), .262, .085, .026, '#5a3020', 26, .84, 'leder', False), 'Becken'); [w.zier(rohr([(np.sin(a) * .287, 1.335 + q * .038, .003 + np.cos(a) * .287 * .84) for a in np.linspace(0, TAU, 27)[:-1]], .011, 4, 'metall', AU, geschlossen=True), 'Becken') for q in (1, -1)]
    w.teil(platte(np.array([(-.10, .06), (-.13, .13), (-.06, .085), (.06, .085), (.13, .13), (.10, .06), (.085, -.045), (.03, -.115), (-.03, -.115), (-.085, -.045)]), .035, .008, 'metall', AU).t(0, 1.335, .245), 'Becken'); [w.teil(kugelteil((s * .042, 1.352, .284), (.022, .013, .010), '#ffd060', 8, 'weiss'), 'Becken', glut='#ff9a20') for s in (1, -1)]; [w.teil(dorn((x, 1.296, .282), (x * 1.05, 1.250, .290), .011, '#f0dcb0', '#fff8e8', n=6, seg=2, stoff='knochen'), 'Becken') for x in (-.040, -.014, .014, .040)]
    for s in (1, -1):
        for (x, y, z, rx, ry, rz, a) in ((.150, 1.150, .165, .135, .165, .055, 24), (.262, 1.150, .02, .060, .170, .150, 0), (.150, 1.160, -.165, .135, .150, .050, -24)): p.ei(f'Leg{s}' if x > .2 else 'Becken', (s * x, y, z), (rx, ry, rz), OB, (-8 if z > .1 else 8 if z < -.1 else 0, s * a, -s * 7), .010)
        A, E, L, Kn, F = f'Arm{s}', f'Elbow{s}', f'Leg{s}', f'Knee{s}', f'Foot{s}'; a, e, l, kn, fu = (w.P[q] for q in (A, E, L, Kn, F)); h = HL if s > 0 else HR
        k.kette([A, A, E], [(s * .30, 2.00, -.01, .13), (*a, .125), (*e, .088), (*(e * .3 + h * .7), .070)], SW, k=.03); k.kette([L, L, Kn], [(s * .17, 1.24, 0, .165), (*(l * .6 + kn * .4), .155), (*kn, .105), (*fu, .080)], SW, k=.04)
        # Arm: Oberarmröhre, Ellbogenkachel mit Dorn, Unterarm, Panzerfaust
        p.kette(A, [(*(a * .62 + e * .38), .122), (*(a * .20 + e * .80), .108)], OB, k=.01); p.ei(E, e + V3(s * .015, 0, -.02), (.112, .108, .110), OBH); heissdorn(w, E, e + V3(s * .06, .01, -.09), e + V3(s * .15, .06, -.27), .040, '#2a252c', '#ff8a2c', (0, .06, 0), 7, 4, 'eisen'); ax = norm(e - h)
        p.kette(E, [(*(e * .74 + h * .26), .096), (*(e * .46 + h * .54), .100), (*(e * .18 + h * .82), .122)], OB, k=.012); eisenreif(w, E, e * .20 + h * .80, ax, .110, .040, .016, n=18, dornen=5, dl=.060); eisenreif(w, E, e * .70 + h * .30, ax, .090, .026, .012, n=16)
        for j, t in enumerate((.36, .50, .64)): q = e * (1 - t) + h * t + V3(s * .085, .02, -.04); heissdorn(w, E, q, q + V3(s * .09, .07, -.07), .021, '#2a252c', '#ff8a2c', (0, .06, 0), 5, 3, 'eisen')
        p.ei(E, h + V3(s * .004, .008, -.012), (.078, .085, .080), SW)
        if s < 0:
            for i in range(4): q = h + KB @ V3(0, .062 - .041 * i, 0); P_ = [q + KB @ V3(np.sin(t), 0, np.cos(t)) * .052 for t in np.radians((-140, -70, 0, 70))]; p.kette(E, [(*P_[0], .025), (*P_[1], .026), (*P_[2], .025), (*P_[3], .020)], OB if i % 2 else OBH, k=.006)
            p.kette(E, [(*(h + KB @ V3(.055, .055, -.02)), .026), (*(h + KB @ V3(.03, .062, .055)), .022)], OBH, k=.006)
        else:
            for i, (dx, dz) in enumerate(((-.052, .052), (-.018, .070), (.018, .068), (.050, .048))): b0 = h + V3(dx, -.05, dz * .5); b1 = h + V3(dx * 1.35, -.105, dz * 1.15); b2 = h + V3(dx * 1.45, -.165, dz * 1.10); p.kette(E, [(*b0, .026), (*b1, .024), (*b2, .019)], OB if i % 2 else OBH, k=.006); heissdorn(w, E, b2, b2 + V3(dx * .2, -.075, .012), .018, '#2a252c', '#ff9a40', (0, 0, .1), 6, 4, 'eisen', von=.25)
            b0 = h + V3(-.062, -.01, .02); b1 = h + V3(-.098, -.055, .060); p.kette(E, [(*b0, .027), (*b1, .022)], OBH, k=.006); heissdorn(w, E, b1, b1 + V3(-.010, -.070, .030), .017, '#2a252c', '#ff9a40', (0, 0, .1), 6, 4, 'eisen', von=.25)
        # Schulter: vier Schalen, Glutdorne
        schulterplatte(w, A, (s * .505, 2.120, -.01), (s * .62, .80, .02), .245, lagen=4); [heissdorn(w, A, V3(s * .53, 2.20, z), V3(s * (.66 + .02 * abs(z)), 2.46, z * 2.1), .036, '#2a252c', '#ff8a2c', (0, .06, 0), 7, 4, 'eisen') for z in (.115, -.135)]
        # Bein: Oberschenkelplatte, Kniekachel, Beinröhre, Eisenschuh
        p.ei(L, (s * .215, 1.00, .045), (.150, .185, .140), OB, (0, 0, s * 5)); p.ei(Kn, kn + V3(0, .01, .040), (.122, .125, .115), OBH); w.teil(platte(np.array([(0, .16), (.075, .06), (.06, -.06), (0, -.13), (-.06, -.06), (-.075, .06)]), .024, .006, 'metall', AU).t(*(kn + V3(0, .02, .140))), Kn); heissdorn(w, Kn, kn + V3(0, .05, .155), kn + V3(s * .01, .16, .30), .036, '#2a252c', '#ff8a2c', (0, -.06, 0), 7, 4, 'eisen')
        p.kette(Kn, [(*(kn * .74 + fu * .26 + V3(0, 0, .012)), .118), (*(kn * .42 + fu * .58 + V3(0, 0, .002)), .116), (*(kn * .08 + fu * .92), .096)], OB, k=.014); p.kette(Kn, [(*(kn * .78 + fu * .22 + V3(0, 0, .115)), .018), (*(kn * .14 + fu * .86 + V3(0, 0, .098)), .015)], OBH, k=.02); eisenreif(w, Kn, kn * .84 + fu * .16 + V3(0, 0, .010), (0, 1, .1), .120, .034, .014, n=18); eisenreif(w, Kn, kn * .10 + fu * .90, (0, 1, .1), .096, .030, .013, n=16)
        [heissdorn(w, Kn, kn * (1 - t) + fu * t + V3(s * .10, 0, -.02), kn * (1 - t) + fu * t + V3(s * .20, .075, -.06), .021, '#2a252c', '#ff8a2c', (0, .06, 0), 5, 3, 'eisen') for t in (.34, .52)]
        for i, (y, z, r_) in enumerate(((.150, -.03, .108), (.128, .070, .106), (.108, .150, .094), (.086, .225, .076), (.066, .292, .050))): p.ei(F, (fu[0] + s * .005 * i, y * .92, fu[2] + z), (r_ * 1.06, r_ * .86, r_ * .92), OB if i % 2 else OBH)
        p.quader(F, (fu[0] + s * .008, .018, fu[2] + .10), (.092, .018, .185), .014, SW, k=.004); heissdorn(w, F, (fu[0] + s * .024, .060, fu[2] + .310), (fu[0] + s * .030, .080, fu[2] + .420), .032, '#2a252c', '#ff8a2c', n=7, seg=3, stoff='eisen')
        # Nieten an Brust und Gürtel
        [w.zier(kugelteil((s * (.30 - .012 * i), 2.06 - .085 * i, .165 + .012 * i), .014, AUH, 6, 'metall'), 'Body') for i in range(4)]
    # ---- Verkohltes Gesicht mit Glutrissen in einem offenen Helm: Stirnkamm, Wangenklappen, zwei Hörner, Flammenbusch
    KR_ = lambda q: riss(q, 5.4, 44, .060, .55, (-.05, .40)) * maske(np.hypot(np.abs(q[:, 0]) - .094, (q[:, 1] - .004) * 1.5), .060, .095) * maske(np.hypot(q[:, 0] * 1.2, q[:, 1] + .055), .030, .060)
    def kohle(q, C, N):
        x, y, z = q.T; n = S3.nz(q, 9, 9, 4); C = C * (1 + .22 * n + .06 * S3.nz(q * [1, 5, 1], 8, 3, 2))[:, None]; C = misch(C, '#8a7a7c', .34 * maske(n + .5 * N[:, 1], .35, .9)); d = np.hypot((np.abs(x) - .094) / 1.30, y - .004); C = misch(C, '#0c0608', .80 * maske(d + .012 * n, .088, .058) * maske(z, .04, .09)); C = misch(C, '#0c0608', .5 * maske(y, -.15, -.24)); r_ = KR_(q); return misch(misch(C, '#5a1208', .8 * maske(r_, .05, .4)), '#ff9a34', maske(r_, .55, .95))
    w.rumpf = 'Body'; ge = mimik.kopf(w, '#54464a', .90, mitte=tuple((V3(0, 2.425, .050) - w.P['Head']) / .90), breit=.94, kinn=1.06, nase='kraft', nr=.95, ohr=0, iris='#ff6a08', auge=1.0, mund=-.014, mb=1.12, voll=.55, braue='#1a1012', bd=1.25, bw=-16, bh=-.010, wange='#6a1c10', wk=.35, lippe='#2a1618', schatten='#0c0608', lidc='#3a2c30', offen=.64, hals=0, leucht=1.5, muster=kohle, aug=dict(weiss='#4a1004', pup=.30, schlitz=.45, rand='#120404')); ge.fest = 6200; ge.glut = lambda P, C, N, g: glow(KR_((P - w.C0) / w.kk), .85)
    h_ = w.g('helm', 'metall', anteil=.42, amp=1.2, vox=.0125, k=.012, saum=.08); h_.kopfstueck = (4600, 1150); mit_riss(w, h_, lambda P: riss(P, 4.6, 5, .034, .50, (.10, .55)), .004)
    h_.ei('Head', (0, 2.500, .006), (.238, .262, .272), OB, None, .02); h_.kette('Head', [(0, 2.40, -.03, .205), (0, 2.26, -.02, .185)], OB, sy=1.0, k=.03)
    for s in (1, -1): h_.kette('Head', [(s * .185, 2.44, .075, .052), (s * .180, 2.33, .115, .058), (s * .155, 2.225, .155, .040), (s * .128, 2.170, .195, .016)], OB, sx=.75, k=.03)
    h_.ei('Head', (0, 2.395, .235), (.162, .150, .230), SW, None, .014, 1); h_.kette('Head', [(0, 2.31, .26, .128), (0, 2.14, .28, .110)], SW, k=.014, op=1)
    h_.kette('Head', [(-.215, 2.590, .095, .026), (-.110, 2.560, .222, .036), (0, 2.528, .272, .040), (.110, 2.560, .222, .036), (.215, 2.590, .095, .026)], OBH, k=.010); h_.kette('Head', [(0, 2.535, .272, .028), (0, 2.462, .292, .015)], OBH, k=.012); h_.kette('Head', [(0, 2.62, .225, .024), (0, 2.752, .07, .036), (0, 2.750, -.10, .036), (0, 2.58, -.250, .022)], OBH, k=.02)
    for s in (1, -1):
        hornteil(w, 'Head', [(s * .185, 2.560, -.01), (s * .33, 2.61, -.04), (s * .46, 2.72, -.02), (s * .50, 2.90, .06), (s * .42, 3.08, .16), (s * .33, 3.16, .22)], .080, 11, 5); eisenreif(w, 'Head', V3(s * .238, 2.576, -.020), norm(V3(s * 1, .32, -.18)), .086, .040, .016, n=14)
        heissdorn(w, 'Head', (s * .168, 2.235, .125), (s * .235, 2.130, .175), .024, '#2a252c', '#ff8a2c', n=6, seg=3, stoff='eisen')
    h_.fertig(); gh = lambda L, r_: w.teil(rohr((lambda Q, N: Q + N * .006)(*h_.drauf(spline(a3(L), 6), .005, 10)), r_, 6, 'metall', AU), 'Head')
    for s in (1, -1): gh([(s * .170, 2.530, .150), (s * .170, 2.40, .155), (s * .160, 2.30, .175), (s * .126, 2.19, .205)], .0100)
    g_ = lambda L, r_, kn, q=.010: w.zier(rohr((lambda Q, N: Q + N * q)(*p.drauf(spline(a3(L), 5), .005, 10)), r_, 5, 'metall', AU), kn); p.fertig()
    gh([(-.222, 2.616, .11), (-.115, 2.592, .255), (0, 2.562, .31), (.115, 2.592, .255), (.222, 2.616, .11)], .0105)
    for s in (1, -1): g_([(s * .03, 2.10, .30), (s * .18, 2.13, .26), (s * .32, 2.08, .20)], .0095, 'Body'); g_([(s * .02, 1.755, .32), (s * .16, 1.775, .30), (s * .30, 1.83, .22), (s * .36, 1.93, .14)], .0095, 'Body'); g_([(s * .12, 1.13, .22), (s * .20, 1.02, .22), (s * .30, 1.10, .16)], .009, f'Leg{s}')
    glutstein(w, 'Head', (0, 2.655, .240), (0, .55, .83), (0, 1, 0), .036, .070, .030); w.fokus((0, 2.42, .20), .30, 1.6)
    for i, (y, z, dy, dz, l, b, kn) in enumerate(((2.66, .06, 1, .10, .34, .16, 'Helm0'), (2.68, -.06, 1, -.35, .42, .18, 'Helm0'), (2.72, -.16, .8, -.7, .46, .18, 'Helm1'), (2.80, -.28, .62, -.9, .46, .17, 'Helm1'), (2.84, -.42, .40, -1, .42, .15, 'Helm2'), (2.80, -.54, .10, -1, .36, .13, 'Helm2'))):
        for x in (0, .035, -.035): [w.teil(m, kn, glut=flammglut((x, y, z), (x * 4, dy, dz), l), rund=False) for m in flamme((x, y, z), (x * 5, dy, dz), (1, .1 * i, 0), l * (1 if x == 0 else .72), b, i)[:3 if x == 0 else 1]]
    # ---- Umhang: drei Bahnen, Saum glüht und ist zerfetzt
    def um_form(u, v):
        x = v * 2 - 1; h = np.interp(u, [0, .12, .5, 1], [2.10, 1.98, 1.24, .20]) + (.07 * np.sin(x * 9.4) + .05 * np.sin(x * 17 + 1)) * u ** 4 - .05 * np.abs(x) * (1 - u); br = np.interp(u, [0, .15, .5, 1], [.43, .47, .58, .70]); z = np.interp(u, [0, .12, .5, 1], [-.20, -.29, -.44, -.62]) + .14 * x ** 2 * (1 - .4 * u) * maske(u, .0, .15); fal = maske(u, .04, .55); return np.stack([x * br + .018 * np.sin(x * 15 + .6) * fal, h, z + (.045 * np.cos(x * 12.6) + .022 * np.cos(x * 23 + 1.4)) * fal], -1)
    def um_gew(u, v):
        x = (v * 2 - 1) * .45; c = np.exp(-((np.array([-.30, 0, .30])[:, None] - x[None]) / .17) ** 2); c = c / c.sum(0); B = np.clip(1 - u / .12, 0, 1); S_ = [np.clip(1 - np.abs(u - m) / .34, 0, 1) for m in (.16, .50, .86)]; S_[2] = np.where(u > .86, 1, S_[2]); t = sum(S_) + 1e-6; return {'Body': B, **{f'Um{j}{i}': (1 - B) * c[j] * S_[i] / t for j in range(3) for i in range(3)}}
    um, ug, uf = tuch(um_form, um_gew, 18, 30, .012)
    def umal(P, N, C): u, v = uf(P).T; n = S3.nz(P, 9, 5, 3); C = C * rampe(('#5a1216', '#8c1a1c', '#6a1214', '#3a0a0c'), u); C = C * (.80 + .30 * np.cos((v * 2 - 1) * 12.6))[:, None]; C = misch(C, '#120a0c', .85 * maske(u + .05 * n, .80, .93)); C = misch(C, '#ff8a2c', maske(u + .045 * n, .945, .985)); return misch(C, AU, .9 * maske(np.abs(u - .055), .022, .012))
    def uglut(P, N, C): u, v = uf(P).T; n = S3.nz(P, 9, 5, 3); return glow(maske(u + .045 * n, .93, .99) + .5 * maske(np.abs(u + .05 * n - .88), .03, .0))
    w.teil(um, ug, umal, uglut); [w.teil(kugelteil((s * .36, 2.115, -.115), (.050, .050, .030), AU, 12, 'metall'), 'Body') for s in (1, -1)]
    # Lendenschurz
    def sz(u, v): x = v * 2 - 1; return np.stack([x * (.115 + .02 * u), 1.27 - u * (.68 + .09 * (1 - np.abs(x)) + .03 * np.sin(x * 14)), .240 + .085 * u + .012 * np.cos(x * 11) * u - .02 * x ** 2], -1)
    sm, sg_, sf = tuch(sz, lambda u, v: {'Becken': np.clip(1 - u / .15, 0, 1), 'Schurz0': np.clip(u / .15, 0, 1) * np.clip(1 - (u - .45) / .2, 0, 1), 'Schurz1': np.clip((u - .45) / .2, 0, 1)}, 12, 10, .012)
    w.teil(sm, sg_, lambda P, N, C: misch(misch(C * rampe(('#7c1a1c', '#8c1a1c', '#4a0c0e'), sf(P)[:, 0]), '#120a0c', .85 * maske(sf(P)[:, 0], .80, .93)), '#ff8a2c', maske(sf(P)[:, 0] + .04 * S3.nz(P, 9, 5, 3), .95, .99)), lambda P, N, C: glow(maske(sf(P)[:, 0] + .04 * S3.nz(P, 9, 5, 3), .93, .99)))
    # ---- Großschwert
    lok = lambda P: (P - HR) @ KB
    def sglut(P, N, C): q = lok(P); x, y = np.abs(q[:, 0]), q[:, 1]; n = S3.nz(P, 7, 5, 3); return glow(maske(x, .034, .010) * maske(y, 1.92, 1.80) * (.75 + .35 * n) + .75 * maske(x / np.maximum(np.interp(y, [.24, .56, .90, 1.28, 1.66, 2.04], [.07, .15, .138, .124, .108, .01]), .01), .78, 1.0) * maske(y, .30, .60), 1.0)
    w.teil(grossklinge().mat(KB).t(*HR), 'Weapon', glut=sglut, rund=False); w.teil(dreh([(.030, -.40), (.034, -.20), (.030, .0), (.034, .16), (.030, .20)][::-1], 10, 'leder', '#6a2a1c').mat(KB).t(*HR), 'Weapon'); [w.zier(reif(_kl(y), AX, .033, .014, .008, AU, 10), 'Weapon') for y in (-.34, -.24, -.14, .14)]
    w.teil(dreh([(0, -.52), (.045, -.50), (.062, -.45), (.045, -.40), (0, -.39)][::-1], 12, 'metall', AU).mat(KB).t(*HR), 'Weapon'); glutstein(w, 'Weapon', _kl(-.45, 0, .052), KB[:, 2], AX, .024, .038, .018)
    for s in (1, -1): hornteil(w, 'Weapon', [_kl(.20, s * .03), _kl(.215, s * .14), _kl(.250, s * .24), _kl(.335, s * .31)], .040, 9, 4, ('#5a3a18', AUD, AU, '#ffb040'), stoff='metall', ab=.70)
    w.teil(platte(np.array([(0, -.09), (.075, -.02), (.085, .06), (.035, .13), (-.035, .13), (-.085, .06), (-.075, -.02)]), .080, .012, 'metall', AUD).t(0, 0, -.040).mat(KB).t(*_kl(.205)), 'Weapon'); [w.teil(kugelteil(_kl(.225, x, z), (.018, .012, .010), '#ffd060', 7, 'weiss'), 'Weapon', glut='#ff9a20') for x in (-.034, .034) for z in (.044, -.044)]
    for i, y in enumerate((.62, 1.04, 1.46)):
        for s in (1, -1): q, d = _kl(y - .06, s * .085), KB @ V3(s * .48, 1, 0); [w.teil(m, f'Lohe{i}', glut=flammglut(q, d, .30), rund=False) for m in flamme(q, d, KB[:, 2], .34 - .05 * i, .13 - .015 * i, i)[:2]]
    ritter_bewegung(w); mimik.zahm(w, 'Kiefer', .7); return mimik.mimik(w, 62, 12)


# ------------------------------------------------------------------ Bewegungen
def ritter_bewegung(w):
    F = beine2(w, .8); f = lambda s, x=0, y=0, z=0, n=0: {f'Fuss:{F[s]}': (x, y, z), f'Fuss:{F[s]}:k': n}; R = lambda a, y=0, z=0, e=0, eq=0: {'Arm-1': (a, -y, -z), 'Elbow-1': (e, -eq, 0)}; L_ = lambda a, y=0, z=0, e=0, eq=0: {'Arm1': (a, y, z), 'Elbow1': (e, eq, 0)}; W = lambda a, y=0, z=0: {'Weapon': (a, y, z)}
    ruh = {**R(6, 0, 6, -34), **W(-34, 0, -8), **L_(4, 0, 8, -18)}; Z = {'Root': (0, 0, 0), 'Root.pos': (0, 0, 0), 'Becken': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), 'Becken.pos': (0, 0, 0), **ruh, **f(1), **f(-1)}; start = (0, dict(ruh))
    # ---- Ruhe: Schwert auf der Schulter, schwerer Atem, Blick streift
    leer(w, 'Idle', 3.2); atmen(w, k=.012); [w.dazu('Idle', b, (lambda v: lambda p: v)(v)) for b, v in ruh.items()]
    w.dazu('Idle', 'Body', lambda p: (1.5 * sin(p * TAU * 2 + 1), 3 * sin(p * TAU), -1.5 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (2 * sin(p * TAU * 2) + 4, 14 * sin(p * TAU), 3 * sin(p * TAU + 1))); w.dazu('Idle', 'Arm-1', lambda p: (2 * sin(p * TAU * 2), 0, 1.5 * sin(p * TAU * 2))); w.dazu('Idle', 'Arm1', lambda p: (3 * sin(p * TAU * 2 + .6), 0, 3 * sin(p * TAU * 2))); w.dazu('Idle', 'Elbow1', lambda p: (4 * sin(p * TAU * 2 + 1.2) - 14 * glocke(p, .62, .06), 0, 0)); w.dazu('Idle', 'Weapon', lambda p: (3 * sin(p * TAU * 2 + .5), 0, 0)); w.dehn('Idle', 'Kern', lambda p: (1 + .10 * sin(p * TAU * 4),) * 3); stehen(w)
    # ---- Schreiten
    def lauf(p):
        g = w.gr; w.schieb('Move', 'Root', lambda p: (.022 * sin(p * TAU + .3), .030 * (-1 + cos(p * TAU * 2 - .5)) - .02, 0)); [w.dazu('Move', b, (lambda v: lambda p: v)(v)) for b, v in ruh.items()]; w.dazu('Move', 'Becken', lambda p: (0, 5 * cos(p * TAU), 2 * sin(p * TAU + .3))); w.dazu('Move', 'Body', lambda p: (9 + 2 * sin(p * TAU * 2), -11 * cos(p * TAU), 3 * sin(p * TAU + .3))); w.dazu('Move', 'Head', lambda p: (-6 - 2 * sin(p * TAU * 2 - .6), 6 * cos(p * TAU), -4 * sin(p * TAU + .3)))
        w.dazu('Move', 'Arm1', lambda p: (24 * cos(p * TAU) - 4, 0, 4)); w.dazu('Move', 'Elbow1', lambda p: (-14 + 10 * cos(p * TAU - .5), 0, 0)); w.dazu('Move', 'Arm-1', lambda p: (-8 * cos(p * TAU), 0, 0)); w.dazu('Move', 'Weapon', lambda p: (4 * sin(p * TAU * 2), 0, 0))
    gang(w, 'Move', .90, .34, .17, {F[1]: 0, F[-1]: .5}, .58, 26, lauf=lauf, zeh=.12)
    # ---- Schwerthieb (Treffer 0,66): weit ausgeholt, schräg von rechts oben
    posen(w, 'Attack', 1.45, [start, (.36, {'Root.pos': (-.04, -.06, -.14), 'Becken': (0, -14, 0), 'Body': (-10, -36, -5), 'Head': (4, 40, 0), **R(-142, 0, 24, -46), **W(124, 0, 0), **L_(-40, 0, 14, -40), **f(1, 0, .10, .10), **f(-1, 0, 0, -.12)}), (.53, {'Root.pos': (-.04, -.07, -.16), 'Body': (-13, -42, -6), **R(-152, 0, 26, -54), **W(134, 0, 0), **f(1, 0, .14, .22)}),
        (.66, {'Root.pos': (.02, -.17, .26), 'Becken': (4, 16, 0), 'Body': (22, 26, 7), 'Head': (-14, -26, 0), **R(-62, 24, -4, 2), **W(88, 0, 16), **L_(34, 0, 26, -34), **f(1, .02, 0, .44)}), (.82, {'Root.pos': (.02, -.19, .27), 'Body': (28, 42, 9), 'Head': (-14, -34, 0), **R(-34, 36, -12, 0), **W(94, 0, 22)}), (1.04, {'Root.pos': (.01, -.14, .20), 'Body': (18, 28, 6), 'Head': (-8, -20, 0), **R(-24, 24, -4, -10), **W(70, 0, 14)}), (1.45, Z)])
    # ---- Dreierfolge (0,60 · 1,08 · 1,68): waagrecht, zurück, dann senkrecht in den Boden
    q1 = {'Root.pos': (0, -.10, .16), 'Becken': (2, 16, 0), 'Body': (8, 34, 3), 'Head': (-4, -40, 0), **R(-66, 46, -6, 0), **W(82, 0, 58), **L_(20, 0, 34, -30)}; q2 = {'Root.pos': (0, -.10, .36), 'Becken': (2, -16, 0), 'Body': (8, -36, -3), 'Head': (-4, 40, 0), **R(-72, -52, 14, 0), **W(82, 0, -58), **L_(-24, 0, 30, -44)}
    posen(w, 'Attack_Dreier', 2.45, [start, (.32, {'Root.pos': (-.03, -.07, -.10), 'Becken': (0, -18, 0), 'Body': (2, -44, 0), 'Head': (0, 50, 0), **R(-58, -52, 34, -30), **W(70, 0, -50), **L_(-30, 0, 12, -50)}), (.47, {'Root.pos': (-.03, -.08, -.12), 'Body': (2, -52, 0), **R(-60, -60, 38, -36), **W(72, 0, -58), **f(1, 0, .10, .14)}), (.60, {**q1, 'Body': (8, 8, 2), 'Head': (-4, -14, 0), **R(-70, 4, 0, 0), **W(86, 0, 0), **f(1, 0, 0, .32)}), (.74, q1), (.92, {**q1, 'Body': (6, 46, 3), 'Head': (-2, -50, 0), **R(-64, 56, -10, -20), **W(78, 0, 66), **f(-1, 0, .10, .14)}),
        (1.08, {**q2, 'Body': (8, 0, 0), 'Head': (-4, 0, 0), **R(-72, 2, 0, 0), **W(86, 0, 0), **f(-1, 0, 0, .34)}), (1.20, q2), (1.46, {'Root.pos': (0, .02, .28), 'Becken': (-4, 0, 0), 'Body': (-20, -8, 0), 'Head': (6, 8, 0), **R(-172, 0, 8, -36), **W(150, 0, 0), **L_(-160, 0, -14, -44), **f(1, 0, .16, .52)}), (1.56, {'Root.pos': (0, .04, .28), 'Body': (-24, -8, 0), **R(-178, 0, 8, -44), **W(160, 0, 0), **L_(-166, 0, -14, -50), **f(1, 0, .20, .62)}),
        (1.68, {'Root.pos': (0, -.30, .58), 'Becken': (8, 0, 0), 'Body': (36, 4, 0), 'Head': (-24, -4, 0), **R(-64, 14, 2, 4), **W(92, 0, 0), **L_(-52, -20, -2, -20), **f(1, 0, 0, .86), **f(-1, 0, .04, .36, 24)}), (1.92, {'Root.pos': (0, -.31, .58), 'Body': (38, 4, 0), **W(94, 0, 0)}), (2.14, {'Root.pos': (0, -.12, .28), 'Becken': (2, 0, 0), 'Body': (14, 0, 0), 'Head': (-6, 0, 0), **R(-30, 6, 4, -20), **W(40, 0, 0), **L_(-14, 0, 8, -20), **f(1, 0, .06, .36), **f(-1, 0, 0, .10)}), (2.45, Z)])
    # ---- Flammenschnitt (0,84 und 1,32): zwei weite Schnitte, aus denen Feuer läuft
    posen(w, 'Attack_Flamme', 2.1, [start, (.48, {'Root.pos': (-.03, -.12, -.10), 'Becken': (0, -20, 0), 'Body': (8, -48, 6), 'Head': (-6, 52, 0), **R(18, -34, 20, -40), **W(114, 0, -20), **L_(-50, -10, 6, -60)}), (.70, {'Root.pos': (-.03, -.14, -.12), 'Body': (10, -56, 8), **R(24, -40, 22, -46), **W(118, 0, -24)}), (.84, {'Root.pos': (.02, -.06, .18), 'Becken': (-2, 12, 0), 'Body': (-6, 20, -8), 'Head': (0, -22, 0), **R(-96, 20, 8, 0), **W(168, 0, 10), **L_(28, 0, 36, -24), **f(1, 0, 0, .30)}), (.96, {'Root.pos': (.02, -.02, .20), 'Body': (-12, 44, -10), 'Head': (4, -44, 0), **R(-146, 34, 4, -10), **W(146, 0, 20)}),
        (1.16, {'Root.pos': (.02, .0, .16), 'Body': (-14, 52, -8), 'Head': (4, -50, 0), **R(-160, 26, 0, -40), **W(134, 0, 14), **f(-1, 0, .12, .20)}), (1.32, {'Root.pos': (0, -.16, .40), 'Becken': (4, -12, 0), 'Body': (22, -22, 6), 'Head': (-12, 24, 0), **R(-58, -30, 10, 4), **W(86, 0, -20), **L_(-30, 0, 34, -30), **f(-1, 0, 0, .46)}), (1.46, {'Body': (28, -42, 8), 'Head': (-12, 40, 0), **R(-24, -46, 20, 0), **W(92, 0, -30)}), (1.70, {'Root.pos': (0, -.08, .20), 'Body': (10, -20, 3), 'Head': (-4, 18, 0), **R(-10, -16, 12, -20), **W(40, 0, -14)}), (2.1, Z)])
    # ---- Sprunghieb (Absprung 0,84, Landung 1,68)
    posen(w, 'Attack_Sprung', 2.4, [start, (.46, {'Root.pos': (0, -.40, -.10), 'Becken': (10, 0, 0), 'Body': (24, -20, 0), 'Head': (-24, 18, 0), **R(30, 0, 18, -30), **W(-104, 0, 0), **L_(36, 0, 24, -30)}), (.74, {'Root.pos': (0, -.48, -.12), 'Body': (30, -24, 0), **R(38, 0, 20, -34), **W(-112, 0, 0)}), (.84, {'Root.pos': (0, .04, .12), 'Becken': (-4, 0, 0), 'Body': (-8, 0, 0), 'Head': (0, 0, 0), **R(-90, 0, 14, -30), **W(52, 0, 0), **L_(-80, 0, 6, -40), **f(1, 0, .06, -.10, 40), **f(-1, 0, .06, -.14, 40)}), (1.10, {'Root.pos': (0, .10, .10), 'Body': (-24, 0, 0), 'Head': (10, 0, 0), **R(-174, 0, 8, -44), **W(158, 0, 0), **L_(-166, 0, -14, -50), **f(1, .04, .62, .16, 10), **f(-1, -.04, .40, -.24, 50)}), (1.44, {'Root.pos': (0, .10, .12), 'Body': (-28, 0, 0), 'Head': (14, 0, 0), **R(-182, 0, 8, -52), **W(174, 0, 0), **f(1, .04, .56, .26, 0), **f(-1, -.04, .44, -.20, 50)}),
        (1.68, {'Root.pos': (0, -.42, .30), 'Becken': (10, 0, 0), 'Body': (40, 0, 0), 'Head': (-28, 0, 0), **R(-58, 12, 2, 4), **W(92, 0, 0), **L_(-46, -18, -2, -20), **f(1, .06, 0, .50), **f(-1, -.06, .05, -.16, 34)}), (1.90, {'Root.pos': (0, -.43, .30), 'Body': (42, 0, 0), **W(93, 0, 0)}), (2.10, {'Root.pos': (0, -.18, .16), 'Becken': (3, 0, 0), 'Body': (16, 0, 0), 'Head': (-8, 0, 0), **R(-24, 6, 6, -20), **W(40, 0, 0), **L_(-10, 0, 8, -20), **f(1, .03, .04, .22), **f(-1, 0, 0, 0)}), (2.4, Z)])
    # ---- Schwertwirbel (Beginn 0,84, vier Umdrehungen bis 2,64)
    dr = {'Body': (10, -14, -4), 'Head': (-8, 12, 0), **R(-34, -20, 68, 0), **W(84, 0, -8), **L_(-10, 0, 62, -14)}
    posen(w, 'Attack_Wirbel', 3.2, [start, (.48, {'Root.pos': (0, -.16, 0), 'Becken': (0, 20, 0), 'Body': (8, 44, 0), 'Head': (-6, -44, 0), **R(-60, 40, -6, -20), **W(82, 0, 50), **L_(20, 0, 40, -30)}), (.70, {'Root.pos': (0, -.20, 0), 'Body': (10, 54, 0), **R(-62, 50, -10, -24), **W(82, 0, 60)}), (.84, {'Root': (0, -40, 0), 'Root.pos': (0, -.03, 0), 'Becken': (0, 0, 0), **dr}), (1.00, {'Root': (0, -160, 4), **dr})] + [(1.00 + .20 * i, {'Root': (0, -160 - 144 * i, 4 * np.cos(i * 2.2)), 'Root.pos': (.03 * np.sin(i * 2.2), .0, 0)}) for i in range(1, 8)] + [(2.64, {'Root': (0, -1340, 0), **dr}), (2.84, {'Root': (0, -1452, 0), 'Root.pos': (0, -.24, 0), 'Body': (22, -30, 0), 'Head': (-10, 26, 0), **R(-20, -30, 30, -10), **W(80, 0, -30), **L_(-20, 0, 20, -40)}), (3.2, {**Z, 'Root': (0, -1440, 0)})], frei=[(0, 0), (.70, 0), (.92, 1), (2.66, 1), (2.84, 0), (3.2, 0)])
    # ---- Glutpflug (Start 1,08): Schwert schleift am Boden, Sturmlauf, Hochreißen am Ende
    pf = {'Becken': (10, 0, 0), 'Body': (24, -22, 0), 'Head': (-26, 18, 0), **R(34, 0, 22, -10), **W(-166, 0, 0), **L_(-50, 0, 6, -70)}; Q = [start, (.50, {'Root.pos': (0, -.26, -.14), **pf, 'Body': (16, -30, 0), **f(1, 0, 0, .14), **f(-1, 0, 0, -.20)}), (.92, {'Root.pos': (0, -.32, -.20), **pf, 'Body': (20, -34, 0), **R(40, 0, 24, -14)})]; t = 1.08; s = 1
    while t < 2.60: Q += [(t, {**pf, 'Root.pos': (0, -.10, .06), **f(s, 0, .30, .42, -10), **f(-s, 0, .04, -.40, 44)}), (t + .13, {**pf, 'Root.pos': (0, -.18, .04), 'Body': (26, -22 + 8 * s, 3 * s), **f(s, 0, 0, .16), **f(-s, 0, .26, -.18, 60)})]; t += .26; s = -s
    posen(w, 'Attack_Sturm', 3.3, Q + [(2.80, {'Root.pos': (.02, -.17, .20), 'Becken': (4, 12, 0), 'Body': (22, 24, 7), 'Head': (-14, -24, 0), **R(-62, 24, -4, 2), **W(88, 0, 16), **L_(30, 0, 36, -20), **f(1, 0, 0, .30), **f(-1, 0, 0, -.16)}), (2.96, {'Body': (27, 34, 9), **R(-38, 32, -10, 0), **W(92, 0, 20)}), (3.3, Z)])
    # ---- Feuerregen (Schwert in den Boden 1,08, Beschwörung bis 2,6)
    st = {'Root.pos': (0, -.22, .10), 'Becken': (4, 0, 0), 'Body': (14, -10, 0), 'Head': (-20, 8, 0), **R(-62, 10, 0, -26), **W(-112, 0, 0)}
    posen(w, 'Attack_Feuerregen', 3.0, [start, (.46, {'Root.pos': (0, .02, -.08), 'Body': (-14, -10, 0), 'Head': (2, 8, 0), **R(-150, 0, 10, -30), **W(6, 0, 0), **L_(-20, 0, 20, -40), **f(1, 0, .06, .10)}), (.90, {'Root.pos': (0, .06, -.10), 'Body': (-18, -12, 0), **R(-168, 0, 10, -26), **W(30, 0, 0), **L_(-30, 0, 24, -50), **f(1, 0, .16, .20)}), (1.08, {**st, 'Body': (20, -8, 0), **L_(20, 0, 30, -20), **f(1, 0, 0, .34)}), (1.40, {**st, 'Body': (-2, 6, 0), 'Head': (-26, -4, 0), **L_(-176, 0, 14, -10)}), (1.80, {**st, 'Body': (-4, 8, 0), 'Head': (-30, -6, 0), **L_(-172, 0, 24, -24)}), (2.20, {**st, 'Body': (-2, 6, 0), 'Head': (-26, 0, 0), **L_(-178, 0, 12, -8)}), (2.44, {**st, 'Body': (16, -4, 0), 'Head': (-8, 0, 0), **L_(-60, 0, 16, -20)}), (2.70, {'Root.pos': (0, -.06, 0), 'Becken': (0, 0, 0), 'Body': (-6, -10, 0), 'Head': (0, 8, 0), **R(-120, 0, 12, -30), **W(-30, 0, 0), **L_(-10, 0, 14, -24), **f(1, 0, .06, .16)}), (3.0, Z)])
    # ---- Glutfaust (Würfe 0,78 · 1,20 · 1,62): linke Hand schleudert Feuerbälle
    def wurf(t0, a, b): return [(t0 - .24, {'Root.pos': (0, -.06, -.06), 'Body': (-8, 34, 4), 'Head': (0, -30, 0), **L_(*a), **f(1, 0, .04, .06)}), (t0, {'Root.pos': (0, -.10, .14), 'Body': (14, -26, -4), 'Head': (-8, 24, 0), **L_(*b), **f(1, 0, 0, .22)}), (t0 + .10, {'Body': (16, -32, -4), 'Head': (-8, 28, 0)})]
    posen(w, 'Attack_Faust', 2.2, [start, (.36, {'Root.pos': (0, -.04, -.08), 'Body': (-6, 30, 4), 'Head': (0, -28, 0), **L_(50, 0, 30, -70), **R(14, 0, 20, -40), **W(-20, 0, -14)})] + wurf(.78, (-120, 0, 40, -80), (-78, -10, -4, -4)) + wurf(1.20, (20, 0, 70, -70), (-84, -30, 10, -2)) + wurf(1.62, (-160, 0, 20, -70), (-66, 0, -6, 0)) + [(2.2, Z)])
    # ---- Schrei zum Kampfbeginn (Höhepunkt 1,08): Schwert hoch, Glut bricht aus
    posen(w, 'Schrei', 2.4, [start, (.42, {'Root.pos': (0, -.20, -.04), 'Becken': (6, 0, 0), 'Body': (26, 0, 0), 'Head': (16, 0, 0), **R(10, 0, 16, -60), **W(30, 0, 0), **L_(-10, 0, 14, -90)}), (.92, {'Root.pos': (0, .02, -.04), 'Becken': (-4, 0, 0), 'Body': (-24, 0, 0), 'Head': (-26, 0, 0), **R(-158, 0, 30, -8), **W(182, 0, 6), **L_(-60, 0, 74, -50), **f(1, .10, 0, .06), **f(-1, -.10, 0, .02)}), (1.08, {'Body': (-27, 5, 0), 'Head': (-30, 8, 5), **R(-164, 0, 32, -4), **L_(-54, 0, 80, -40)}), (1.26, {'Body': (-26, -5, 0), 'Head': (-28, -8, -5), **R(-158, 0, 28, -8)}), (1.44, {'Body': (-27, 5, 0), 'Head': (-30, 8, 5), **R(-164, 0, 32, -4)}), (1.66, {'Body': (-24, 0, 0), 'Head': (-26, 0, 0), **R(-160, 0, 30, -6), **W(184, 0, 6)}), (1.96, {'Root.pos': (0, -.08, 0), 'Body': (4, 0, 0), 'Head': (0, 0, 0), **R(-70, 0, 14, -40), **W(60, 0, 0)}), (2.4, Z)])
    posen(w, 'Hit', .45, [start, (.10, {'Root.pos': (0, -.07, -.12), 'Body': (-15, 14, 5), 'Head': (-14, -18, 8), **R(-10, 0, 24, -50), **W(-46, 0, -14), **L_(-34, 0, 34, -40)}), (.45, Z)])
    # ---- Tod: auf die Knie, stützt sich aufs Schwert, der Kopf sinkt, kippt zur Seite
    posen(w, 'Death', 2.6, [start, (.16, {'Root.pos': (0, 0, -.14), 'Body': (-24, 14, 6), 'Head': (-28, -12, 8), **R(-30, 0, 40, -30), **W(-30, 0, -20), **L_(-40, 0, 46, -30)}), (.56, {'Root.pos': (0, -.46, .02), 'Becken': (6, 0, 0), 'Body': (16, -6, -4), 'Head': (18, 8, -6), **R(-84, 0, 6, -30), **W(-84, 0, 0), **L_(-10, 0, 16, -30)}), (.86, {'Root.pos': (0, -.56, .04), 'Body': (26, 4, 3), 'Head': (30, -6, 6), **R(-88, 0, 2, -24), **W(-92, 0, 0), **L_(-60, -20, -10, -40)}), (1.10, {'Root.pos': (0, -.55, .04), 'Body': (18, 0, 0), 'Head': (-10, 0, 0)}), (1.40, {'Root.pos': (0, -.57, .04), 'Body': (30, 4, 4), 'Head': (36, 0, 8)}),
        (1.86, {'Root': (0, 0, 78), 'Root.pos': (.20, .20, .10), 'Body': (16, 0, 8), 'Head': (20, 0, 14), **R(-60, 0, 30, -40), **W(-60, 0, -20), **L_(-40, 0, 20, -50)}), (2.00, {'Root': (0, 0, 72), 'Root.pos': (.20, .24, .10)}), (2.14, {'Root': (0, 0, 84), 'Root.pos': (.20, .20, .10), 'Head': (26, 0, 20)}), (2.6, {'Root': (0, 0, 83), 'Root.pos': (.20, .20, .10), 'Head': (28, 0, 22)})], frei=[(0, 0), (1.40, 0), (1.80, 1), (2.6, 1)])
