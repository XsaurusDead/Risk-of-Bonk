"""Große Bauten aus Stein, Eis und Knochen: Runensteinkreis, gefrorener Wasserfall, Eisbogenbrücke, Walgerippe, Eisskulpturen."""
from kern import *
from kern import _netz
from m_siegel_gebein import _breit


# ================================================================ Runensteinkreis
@modell('Runensteinkreis', 'Runensteinkreis', G, stufen=2, ao=.45, note='Neun Menhire mit glimmenden Runenspalten, ein Trilith, Runenring im Pflaster, schwebender Kristall über der Mitte; Durchmesser 13 m, Steine 2,6–4,2 m, Mitte begehbar')
def runensteinkreis(a):
    g = rng(8000); R = 5.4; n = 9; LE = []; KO = {}
    for i in range(n):
        w = TAU * (i + .5) / n; h = (3.3, 2.7, 3.0, 3.4, 2.6, 3.1, 2.8, 3.4, 3.3)[i]; b = g.uniform(1.0, 1.35); neig = g.uniform(-4, 4); p = A3(np.sin(w) * R, 0, np.cos(w) * R); m, r = menhir(h, b, g.uniform(.55, .75), 8001 + 3 * i, [(i * 3 + j) % 12 for j in range(4 if h > 2.9 else 3)], (FELS, FELS2, FELS3)[i % 3], glyph=.42, g=1, schnee=i not in (0, 8)); k = lambda q: q.r(neig * .6, 0, neig).r(0, np.degrees(w) + 180, 0).t(*p)
        a += k(m); KO[i] = k(m).P; LE.append((k(r), p + [0, h * .5, 0])); a += schneeboden(.95, .16, 8040 + i).t(*(p * 1.04))
        if S.art != 'qf': a += sum((klotz((q, q * .6, q * .8), 8060 + 3 * i + j, je(voll=9, pc=8, q=7, pcf=6), FELS[0], FELS[1], g=2).r(0, g.uniform(0, 360), 0).t(*(p + A3(g.uniform(-.9, .9), .05, g.uniform(-.7, .7)))) for j, q in enumerate(g.uniform(.12, .26, je(voll=3, pc=2, q=1, pcf=0)))), M())
    # Deckstein auf den Hohen 8 und 0: aufgesetzt auf die wirklichen Steinköpfe, Zapfen an der wirklichen Unterseite
    for i, j in ((8, 0),): p, q = [A3(np.sin(TAU * (k + .5) / n) * R, 3.30, np.cos(TAU * (k + .5) / n) * R) for k in (i, j)]; d = q - p; w = np.degrees(np.arctan2(-d[2], d[0])); l = np.linalg.norm(d); D = klotz((l / 2 + .55, .33, .50), 8090, je(voll=16, pc=14, q=10, pcf=7, qf=6), FELS2[0], FELS2[1], schnitt=(.85, .97), fase=.04, g=1, moos=SCHNEE, mh=.45, moosdick=.0).r(0, w, 2).t(*((p + q) / 2)); T = [KO[i][np.argmax(KO[i][:, 1])] for i in (i, j)]; D = D.t(0, min(o[1] - .10 - (unten_y(D, o[0], o[2]) or 3.0) for o in T), 0); a += D
    if nah():
        for t in np.linspace(.20, .80, je(voll=13, pc=9, q=5)): x = p + d * t + norm(-(p + q) * [1, 0, 1]) * (.10 + .16 * np.sin(t * 40)); y = unten_y(D, x[0], x[2]); a += zapfen(.18 + .42 * abs(np.sin(t * 23)), .035, int(t * 1e4)).t(x[0], y + .015, x[2]) if y else M()
    for k in range(je(voll=3, pc=3, q=2, pcf=1, qf=1)): L = LE[k::je(voll=3, pc=3, q=2, pcf=1, qf=1)]; m = sum((q for q, _ in L), M()); (a.teil(m, (0, 1.6, 0), pulst(.0035, 2, ph=k / 3)) if nah() else None)
    # Pflaster: Ring aus Platten, im Kreis eingelassene Leuchtlinie
    a += scheibe(6.55, .03, 'schnee', None, .12, 40, 8098, farben=['#d4e4f6', '#ffffff']); N = je(voll=22, pc=18, q=12, pcf=0, qf=0)
    for i in range(N): w0, w1 = TAU * i / N + .012, TAU * (i + 1) / N - .012; q = [(np.cos(w) * r, np.sin(w) * r) for r, W in ((3.42, np.linspace(w0, w1, 4)), (2.38, np.linspace(w1, w0, 3))) for w in W]; a += platte(np.array(q), .10 + g.uniform(-.012, .012), .02 if pc_() else 0, 'stein', ('#a4acc4', '#8c94b0', '#b4bccf')[int(g.integers(3))], unten=False).r(-90, 0, 0).t(0, -.04, 0)
    a += nach_oben(dreh([(2.40, .04), (2.36, .055), (2.08, .055), (2.04, .04)], je(voll=60, pc=36, q=20, pcf=10, qf=8) / max(S.q, 1e-6), 'stein', '#4c5a84', laengs=False)); a += scheibe(2.05, .055, 'eisstein', None, .25, 40, 8099, farben=['#8cb0d8', '#c4dcf2', '#ffffff']) if not fern() else scheibe(3.45, .06, 'stein', '#a4acc4', .2, 40)
    if nah(): rk = je(voll=16, pc=12, q=9); a.teil(sum((rune(i * 5, .24, None, .010, CYAN, bett=False).r(-90, 0, 0).t(0, .062, 2.22).r(0, 360 / rk * i, 0) for i in range(rk)), M()), (0, .06, 0), pulst(.003, 3))
    st = doppelkristall(.30, 1.05) if False else (eiskristall(.24, .62, 8095, 6, (0, 0), 'aqua', CY3) + eiskristall(.24, .42, 8095, 6, (0, 0), 'aqua', CY3).r(180, 0, 0)); a.teil(st.t(0, 2.0, 0), (0, 2.0, 0), dreht(2, bob=.12, bob_c=2)); a.licht.append((0, 2.0, 0))
    if nah(): a.teil(sum((eiskristall(.05, .16, 8096 + i, 5, (0, 0), 'aqua', CY3).r(20 * (-1) ** i, 0, 30).t(np.cos(TAU * i / 5) * .75, 2.0 + .12 * (-1) ** i, np.sin(TAU * i / 5) * .75) for i in range(5)), M()), (0, 2.0, 0), dreht(-3)); funken(a, [(np.cos(i * 2.4) * 1.4, .2, np.sin(i * 2.4) * 1.4) for i in range(je(voll=7, pc=5, q=3))], 2.0, 3, .02)


# ================================================================ Gefrorener Wasserfall
@modell('Frostfall', 'Gefrorener Wasserfall', G, stufen=2, ao=.45, note='Zwei Stufen gefrorenes Wasser zwischen Felsschultern, dahinter glimmt blaues Licht, Eisorgeln, feines Rieseln; Rückseite Fels; 13 × 6 × 10 m, davor zugefrorenes Becken')
def frostfall(a):
    g = rng(8100); B = 7.0; nu = je(voll=120, pc=72, q=40, pcf=20, qf=14); nv = je(voll=60, pc=36, q=20, pcf=10, qf=8); u = np.linspace(0, 1, nu + 1); v = np.linspace(0, 1, nv + 1); X = (u - .5) * B
    # Profil: Oberlauf, Sturz, Zwischenstufe, zweiter Sturz, Fuß (z nach vorn)
    pt = np.array([0, .07, .13, .30, .47, .53, .60, .66, .84, .96, 1.]); pz = np.array([-2.6, -1.5, -.75, -.50, -.42, .10, .75, 1.15, 1.28, 1.55, 2.2]); py = np.array([9.2, 9.12, 8.75, 7.0, 4.9, 4.45, 4.30, 3.75, 1.5, .25, .02])
    Z, Y = np.interp(v, pt, pz), np.interp(v, pt, py); falt = .5 + .5 * np.sin(X * 4.3 + 1.7 * np.sin(X * 1.1 + 1)); fein = .5 + .5 * np.sin(X * 11.0 + 2 * np.sin(X * 2.3)); st = np.interp(v, [0, .10, .20, .46, .56, .66, .75, .92, 1], [.05, .25, 1, 1.05, .35, .45, 1, 1.0, .2])
    U, V = np.meshgrid(u, v, indexing='ij'); ph = np.sin(X * 3.1)[:, None] * .12; rs = rauschen(np.stack([U * 9, V * 16, 0 * U], -1).reshape(-1, 3), 1.0, 8101, 3).reshape(U.shape); aus = st[None] * (.46 * falt[:, None] + .15 * fein[:, None] + .20 * rs) ; bogen = -.9 * np.abs(2 * U - 1) ** 3; P = np.stack([X[:, None] * (1 + .10 * V), Y[None] + .10 * rs * st[None] + ph * (np.abs(V - .57) < .06), Z[None] + aus + bogen], -1)
    m = eishaut(P, 8102, ('#1a5fa8', '#3c96d0', '#80cdf0', '#c4eefc', '#ffffff'), 'eis', um=(0, 7, 30), mulden=np.clip(.17 + .52 * falt[:, None] * st[None] + .18 * fein[:, None] + .28 * rs + .45 * (st[None] < .4), 0, 1), skal=.35); a += m
    # Schnee auf Oberlauf und Zwischenstufe
    for (v0, v1, br, hh, sd) in ((.0, .10, .92, .16, 1), (.51, .62, .86, .20, 2)): k = np.linspace(-.5, .5, 7) * B * br; vv = (v0 + v1) / 2; a += schneelauf([(x, np.interp(vv, pt, py) + .06 + .05 * np.sin(x * 2), np.interp(vv, pt, pz) + .22 - .9 * abs(2 * x / B) ** 3) for x in k], .52, hh, 8103 + sd, 2, .4, .2)
    # leuchtender Spalt hinter dem oberen Vorhang
    a += zapfenreihe((-2.9, 4.75, .55), (2.9, 4.75, .55), je(voll=30, pc=24, q=12, pcf=7, qf=0), (.5, 1.7), .085, 8110) + zapfenreihe((-3.1, 8.65, -.05), (3.1, 8.65, -.05), je(voll=34, pc=26, q=13, pcf=7, qf=0), (.6, 2.4), .10, 8111); a += zapfenreihe((-3.2, 3.95, 1.75), (3.2, 3.95, 1.75), je(voll=30, pc=22, q=11, pcf=0, qf=0), (.4, 1.6), .08, 8112)
    K = [(-2.6, 1.6, 1.0), (-1.9, 2.4, .6), (2.3, 1.8, 1.05), (2.9, 1.3, .8), (.4, 2.9, .5)]
    if nah(): a.teil(sum((eiskristall(.13 * q, .8 * q, 8115 + i, 6, (8, 6), 'aqua', CY3).t(x, z * 0 + .05, z + .6) for i, (x, z, q) in enumerate(K)), M()), (0, .6, 2.2), pulst(.012, 3))
    a.licht.append((0, 2.2, 2.4))
    # Felsschultern und Rückwand
    F = [(-4.9, 3.6, -.6, 2.0, 4.1, 2.0), (4.9, 3.4, -.5, 2.0, 3.9, 2.1), (-4.5, 7.4, -1.6, 1.7, 2.3, 1.6), (4.6, 7.2, -1.7, 1.7, 2.3, 1.6), (-5.6, 1.3, 1.6, 1.4, 1.7, 1.3), (5.7, 1.2, 1.5, 1.3, 1.6, 1.3), (0, 4.0, -3.2, 4.6, 4.9, 1.7), (-2.6, 8.3, -3.4, 2.2, 1.0, 1.3), (2.8, 8.2, -3.5, 2.2, 1.0, 1.3)]
    for i, (x, y, z, rx, ry, rz) in enumerate(F): m = klotz((rx, ry, rz), 8120 + i, je(voll=20, pc=17, q=12, pcf=8, qf=7), FELS[0], FELS[1], stoff='stein', schnitt=(.80, .95), fase=.05, moos=SCHNEE, mh=.50, moosdick=.12); a += m.t(x, y, z)
    # Becken: gefrorene Fläche mit Eisrand, Schollen, Schnee
    a += scheibe(3.95, .045, 'eis', None, .16, 44, 8139, .62, ['#5cb4e0', '#a4def6', '#e8faff'], 'eis').s_(1.2, 1, 1).t(0, 0, 4.0)
    ph = np.linspace(-.15, np.pi + .15, je(voll=30, pc=20, q=11, pcf=7, qf=5)); a += schneelauf(np.c_[np.cos(ph) * 4.75, 0 * ph - .02, 4.0 + np.sin(ph) * 2.5], .50, .26, 8140, 2, .4, .2)
    for i in range(je(voll=9, pc=7, q=4, pcf=0, qf=0)): w = i * 2.4; q = g.uniform(.2, .5); a += klotz((q, q * .35, q * .8), 8141 + i, 8, '#dff4ff', '#84c4ea', stoff='eis', g=2).r(g.uniform(-15, 15), g.uniform(0, 360), 0).t(np.cos(w) * 3.4, .08, 3.2 + abs(np.sin(w)) * 1.6)
    if nah():
        riesel(a, [(x, 8.6, .1) for x in (-2.0, .3, 2.2)], 7.5, 8150, .02); glitzer(a, [(-2.4, 6.0, .6), (1.2, 7.2, .55), (2.0, 2.4, 2.1), (-1.0, 2.0, 2.2), (.2, 5.4, .7)], .035, .15, 8151)


# ================================================================ Eisbogenbrücke
def bruecke_y(x, L=14., H=1.55): return H * (1 - (2 * np.asarray(x, float) / L) ** 2) + .12
@modell('Eisbogenbruecke', 'Eisbogenbrücke', G, stufen=2, ao=.4, note='Geschwungener Bogen aus klarem Eis mit Trittbohlen, Eiszinnen als Geländer, Laternenpfeilern an beiden Enden, Zapfen darunter; 14 × 3,4 m, Scheitel 1,67 m, begehbar: y(x) = 1,55·(1 − (x/7)²) + 0,12')
def eisbogenbruecke(a):
    L, B = 14., 3.0; g = rng(8200); n = je(voll=56, pc=40, q=22, pcf=12, qf=8); x = np.linspace(-L / 2, L / 2, n + 1); y = bruecke_y(x)
    dicke = .42 + 1.25 * (2 * np.abs(x) / L) ** 2.2; q = [(-B / 2, 0), (-B / 2, -.35), (-B / 2 * .75, -.8), (0, -1.), (B / 2 * .75, -.8), (B / 2, -.35), (B / 2, 0)]; P = np.stack([np.stack([x, y + dicke * h - (0 if h == 0 else 0), np.full_like(x, z)], -1) for z, h in q], 1); P[:, 1:-1, 1] += (.10 * rauschen(P[:, 1:-1].reshape(-1, 3), 1.2, 8201, 2)).reshape(n + 1, -1); a += eishaut(P, 8202, um=None, mulden=np.clip(.55 + .4 * rauschen(P.reshape(-1, 3), .9, 8203, 3).reshape(P.shape[:2]), 0, 1)) if False else _bruch(P, 8202)
    a += nach_oben(_netz(np.stack([np.stack([x, y, 0 * x + z], -1) for z in (-B / 2, -B / 2 + .4, B / 2 - .4, B / 2)], 1), n + 1, 4, 'schnee', L, B))
    m = je(voll=40, pc=32, q=18, pcf=9, qf=7)   # Bohlen im Bogen
    for i in range(m): xx = -L / 2 + .25 + (L - .5) * (i + .5) / m; w = np.degrees(np.arctan2(-1.55 * 2 * xx / 49, 1)); a += quader((L - .5) / m - .03, .06, 2.05 + g.uniform(-.06, .06), 'eiche', .008 if pc_() else 0, 2, (HOLZ, HOLZ_H, '#a8867c', HOLZ_D)[int(g.integers(4))], tl=.6).r(0, g.uniform(-1.2, 1.2), w).t(xx, bruecke_y(xx) + .012, 0)
    # Geländer: Eispfosten, dazwischen dicke Seile mit Reif
    k = je(voll=9, pc=9, q=9, pcf=7, qf=5); XP = np.linspace(-L / 2 + .55, L / 2 - .55, k)
    for z in (-1, 1):
        for i, xp in enumerate(XP): a += eiskristall(.15, .92, 8210 + i, 6, (2, 1), 'eis').t(xp, bruecke_y(xp) - .10, z * (B / 2 - .16)); a += rundhaube(.14, .07, 8230 + i, .02, .03, je(voll=14, pc=10, q=6), 3).t(xp, bruecke_y(xp) + .70, z * (B / 2 - .16)) if pc_() else M()
        t = np.linspace(XP[0], XP[-1], (k - 1) * je(voll=6, pc=4, q=2, pcf=1, qf=1) + 1); d = np.abs(((t - XP[0]) / (XP[1] - XP[0]) + .5) % 1 - .5) * 2; a += rohr(np.c_[t, bruecke_y(t) + .62 - .12 * (1 - (1 - d) ** 2), 0 * t + z * (B / 2 - .16)], .035, je(voll=8, pc=6, q=4, pcf=3, qf=3), 'seil', SEIL)
        a += zapfenreihe((-4.4, bruecke_y(-4.4) - .42, z * 1.38), (0, bruecke_y(0) - .15, z * 1.42), je(voll=22, pc=16, q=8, pcf=0, qf=0), (.12, .6), .05, 8240 + z) + zapfenreihe((0, bruecke_y(0) - .15, z * 1.42), (4.4, bruecke_y(4.4) - .42, z * 1.38), je(voll=22, pc=16, q=8, pcf=0, qf=0), (.12, .6), .05, 8250 + z)
    for sx in (-1, 1):   # Pfeiler mit Laternen
        for z in (-1, 1):
            p = A3(sx * (L / 2 - .05), 0, z * (B / 2 + .22)); a += klotz((.34, 1.0, .34), 8260 + sx + 3 * z, je(voll=14, pc=12, q=9, pcf=7, qf=6), FELS[0], FELS[1], schnitt=(.84, .96), fase=.04, g=1).t(p[0], .70, p[2]); a += rundhaube(.36, .16, 8265 + sx + z, .03, .06, je(voll=20, pc=13, q=8, pcf=6, qf=5), 3).t(p[0], 1.66, p[2])
            if nah(): a.teil(rune(3 + sx + z, .36, None, None, CYAN, bett=False).t(0, .95, .33).r(0, 90 * sx, 0).t(p[0], 0, p[2]), (p[0], .95, p[2]), pulst(.01, 3))
            a += rohr(spline([(p[0], 1.7, p[2]), (p[0], 2.3, p[2]), (p[0] + sx * .16, 2.55, p[2]), (p[0] + sx * .36, 2.52, p[2])], je(voll=4, pc=2, q=1, pcf=1, qf=1)), .03, je(voll=8, pc=6, q=4, pcf=3, qf=3), 'metall', EI, .7); lampe(a, (p[0] + sx * .36, 2.50, p[2]), .13, .26, 6, 3, ph=(sx + z) * .2)
        a += schneeboden(1.7, .16, 8270 + sx, .9).t(sx * (L / 2 + .5), -.03, 0)
    if nah(): glitzer(a, [(-3, 1.2, 1.5), (2.4, 1.3, 1.5), (0, 1.1, -1.5)], .03, .12, 8280)


def _bruch(P, seed):
    """Gletscherunterseite: Punktgitter mit Farbe nach Tiefe, von unten und den Seiten sichtbar."""
    nu, nv = P.shape[:2]; Q = P.reshape(-1, 3); F = bau._gitter(nu, nv); N = normalen(Q, F); mitte = np.repeat(P.mean(1, keepdims=True) + [0, .25, 0], nv, 1).reshape(-1, 3)
    if (N * (Q - mitte)).sum() < 0: F, N = F[:, ::-1], -N
    U = np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))], nv); V = np.tile(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[nu // 2], axis=0), axis=1))], nu); t = np.clip(.62 + .30 * rauschen(Q, .9, seed, 3) - .25 * (N[:, 1] < -.5), 0, 1); return M(Q, N, uv('eis', U, V, 0, .45), np.clip(rampe(['#1c62a8', '#48a0d8', '#98daf4', '#ecfbff'], t), 0, 1), None, F).stoff('eis')


# ================================================================ Walgerippe
@modell('Walgerippe', 'Walgerippe', G, stufen=2, ao=.55, note='Riesiges Walskelett: Schädel mit Unterkieferbögen als Tor, Wirbelsäule auf Rippenbögen, unter denen man hindurchläuft, Flossenknochen, Schwanzwirbel; 21 × 8 × 5,2 m, Gang innen 3,4 m breit, 3,6 m hoch')
def walgerippe(a):
    g = rng(8300); kn = M(); N = je(voll=24, pc=22, q=18, pcf=11, qf=8); y = lambda x: 4.35 * np.clip(1 - (np.maximum(0, -x - 1.0) / 10.2) ** 1.7, 0, 1) - .012 * np.clip(x, 0, 9) ** 2 + .25
    # Wirbelsäule x = +6 … −11
    def wirbel(P):
        s = P.copy(); s[:, 2] = np.abs(s[:, 2]); d = D.cone(P, A3(-.24, 0, 0), A3(.24, 0, 0), .25, .25) + .03 * np.clip(1 - np.abs(P[:, 0]) / .15, 0, 1); d = D.smin(d, D.cone(P, A3(0, .2, 0), A3(-.18, .82, 0), .10, .06, 1., .45, (1, .3, 0)), .07); return D.smin(d, D.cone(s, A3(0, .05, .2), A3(-.05, -.02, .72), .10, .07, 1., .5, (1, 0, 0)), .07)
    W = formteil(wirbel, (-.40, -.36, -.85), (.40, .95, .85), .020, 1500, pc=.16, q=.09) if nah() else quader(.42, .5, .5, 'knochen', 0, 0, KN[1]) + quader(.2, .6, .07, 'knochen', 0, 1, KN[1]).t(-.05, .5, 0) + quader(.2, .10, 1.3, 'knochen', 0, 2, KN[1])
    X = np.linspace(5.9, -11.0, N)
    for i, x in enumerate(X): s = np.interp(x, [-11, -7, 0, 6], [.28, .72, 1.05, .95]) * 1.0; wi = np.degrees(np.arctan2(y(x + .1) - y(x - .1), .2)); kn = kn + knochenton(W.s_(min(1.55, s * 18.0 / N * 1.0), s, s).r(g.uniform(-3, 3), 0, wi).t(x, y(x), 0), 8301 + i, f=1.4)
    # Rippen: großer Bogen bis zum Boden
    n = je(voll=11, pc=11, q=9, pcf=7, qf=5); quer = np.array([(np.cos(t), np.sin(t) * .55) for t in np.linspace(0, TAU, je(voll=13, pc=8, q=6, pcf=5, qf=4) + 1)[:-1]]); rp = M(); eis = M()
    for i in range(n):
        x = 4.6 - 8.8 * i / (n - 1); s = .70 + .42 * np.sin(np.pi * (i + 1.0) / (n + 1.6)); h = y(x)
        for z in (-1, 1):
            ab = {(3, 1): .62, (7, -1): .55}.get((int(round(i * 10 / (n - 1))), z), 1.); A = spline([(x, h - .05, z * .18), (x + .05, h + .02, z * 1.0 * s), (x + .12, h - .55 * s, z * 2.35 * s), (x + .20, h * .55, z * 2.95 * s), (x + .22, h * .22, z * 2.70 * s), (x + .15, -.25, z * 2.15 * s)], je(voll=6, pc=3, q=2, pcf=1, qf=1)); A = A[:max(3, int(len(A) * ab))]
            r = .165 * (.8 + .35 * s) * je(voll=1, pc=1, q=1, pcf=1.15, qf=1.3); rp = rp + knochenton(rohr(A, lambda t: r * (1.1 - .35 * t), quer=quer, stoff='knochen', up=(1, 0, .001)), 8330 + 2 * i + z, f=1.2); rp = rp + schneelauf(ausschnitt(A, .06, .42, 4) + [0, r * .6, 0], r * .9, r * .8, 8350 + 2 * i + z, 2, .3, .4)
            if pc_(): eis = eis + sum((zapfen(g.uniform(.15, .7), .035, int(g.integers(1e6))).t(*(A[int(len(A) * q)] - [0, r * .6, 0])) for q in g.uniform(.12, .5, je(voll=5, pc=3))), M())
    a += rp + eis
    # Schädel (nach +x), Unterkieferbögen stehen seitlich als Tor
    def f(P):
        s = P.copy(); s[:, 2] = np.abs(s[:, 2]); d = D.ellipsoid(P, (0, .15, 0), (1.0, .85, 1.15)); d = D.smin(d, D.cone(P, A3(.3, .15, 0), A3(4.4, -.62, 0), .62, .16, 1., 1., (0, 0, 1)), .35); d = D.smin(d, D.cone(s, A3(.1, -.15, .95), A3(1.3, -.55, 1.10), .33, .16), .2); d = D.smax(d, -D.ellipsoid(s, (.95, .10, 1.05), (.42, .34, .40)), .10); d = D.smax(d, -D.ellipsoid(P, (.85, .92, 0), (.55, .30, .30)), .10); d = D.smax(d, -D.cone(s, A3(1.6, .28, .30), A3(3.8, -.30, .12), .10, .05), .06); return d + .03 * rauschen(P, 2.2, 8371, 3)
    sk = knochenton(formteil(f, (-1.3, -1.1, -1.7), (4.8, 1.3, 1.7), .048, 22000, pc=.12, q=.06), 8372, f=1.0); sk = sk.r(0, 0, -4).t(6.9, 3.95, 0); a += schneepolster(sk, .6, .10, 8373, 1.2)
    for z in (-1, 1): A = spline([(6.6, 3.4, z * 1.35), (7.6, 2.3, z * 2.2), (9.0, 1.1, z * 2.35), (10.4, .25, z * 1.55), (11.3, -.25, z * .55)], je(voll=8, pc=5, q=3, pcf=2, qf=1)); a += knochenton(rohr(A, lambda t: .30 - .12 * t, je(voll=14, pc=9, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'knochen'), 8374 + z, f=1.0); a += schneelauf(ausschnitt(A, .35, .95, 5) + [0, .20, 0], .24, .16, 8376 + z, 2, .3, .3)
    # Flossenhände
    for z in (-1, 1):
        o = A3(4.4, .35, z * 3.4); a += knochenton(rohr([o + [0, .3, -z * .5], o + [.1, .12, z * .5]], .17, 8, 'knochen'), 8380 + z)
        for j in range(4 if nah() else 2): d = A3(np.cos(.5 + .28 * j) * .8 - .5, 0, z * np.sin(.7 + .3 * j)); q = o + [.1, .10, z * .55]; a += sum((knochenton(rohr([q + d * (.12 + .55 * k), q + d * (.60 + .55 * k)], lambda t: .075 - .010 * k + .02 * abs(t - .5), 6 / max(S.q, 1e-6) if False else 6, 'knochen'), 8385 + j) for k in range(je(voll=4, pc=3, q=2, pcf=1, qf=1))), M())
    a += kn if fern() else schneepolster(kn, .62, .07, 8390)
    for i, (x, z, r, h, o) in enumerate(((3.0, 3.3, 1.9, .42, .45), (-1.5, -3.2, 2.2, .45, .42), (-6.5, .9, 1.8, .36, .5), (8.6, -2.6, 1.5, .4, .7), (-9.8, -.4, 1.4, .3, .7), (-3.8, 2.6, 1.4, .34, .5))): a += rundhaube(r, h, 8391 + i, .06, .04, je(voll=34, pc=20, q=12, pcf=7, qf=6), je(voll=6, pc=4, q=3, pcf=2, qf=2), oval=o, wild=.4).t(x, -.10, z)
    a += druse([(-2.4, -2.9, .13, 1.1, 12), (-2.8, -2.6, .08, .7, 20), (5.8, 2.6, .12, 1.0, 14), (6.1, 2.9, .07, .6, 22)], seed=8398)
    for k in range(2): funken(a, [(-4 + 3 * i + k, .8 + .2 * i, 1.2 * np.sin(i * 2.3)) for i in range(4)], 2.2, 2, .026, ph=.5 * k)


# ================================================================ Eisskulpturen, Laternen
@modell('Eisskulptur_Wolf', 'Eisskulptur: heulender Wolf', G, stufen=2, ao=.3, note='Aus einem Block geschnitten, auf verschneitem Sockel, Leuchtkern; 1,5 × 1,5 × 2,9 m')
def eiswolf(a):
    a += klotz((.72, .36, .72), 8400, je(voll=14, pc=12, q=9, pcf=7, qf=6), FELS[0], FELS[1], schnitt=(.86, .96), fase=.04, g=1).t(0, .32, 0) + rundhaube(.66, .14, 8401, .03, .08, je(voll=30, pc=18, q=10, pcf=7, qf=6), 4).t(0, .62, 0)
    def f(P):
        s = P.copy(); s[:, 0] = np.abs(s[:, 0]); d = D.cone(P, A3(0, .42, -.28), A3(0, .88, .10), .25, .24); d = D.smin(d, D.ellipsoid(s, (.15, .20, -.30), (.14, .24, .24)), .08); d = D.smin(d, D.cone(P, A3(0, .95, .12), A3(0, 1.42, .16), .19, .13), .10); d = D.smin(d, D.ellipsoid(P, (0, 1.52, .20), (.13, .14, .14)), .06); d = D.smin(d, D.cone(P, A3(0, 1.58, .24), A3(0, 1.76, .375), .082, .045), .05)
        for t in (0, 1): d = D.smin(d, D.cone(s, A3(.12, .75, .16), A3(.13, .04, .26), .085, .055), .05); d = D.smin(d, D.ellipsoid(s, (.13, .03, .31), (.07, .05, .11)), .03)
        d = D.smin(d, D.ellipsoid(s, (.17, .04, -.10), (.08, .06, .16)), .04); d = D.smin(d, D.cone(s, A3(.07, 1.60, .12), A3(.10, 1.70, -.08), .05, .012), .03); d = D.smin(d, kette_(P, [(0, .22, -.50, .10), (0, .12, -.72, .12), (.10, .10, -.86, .10), (.22, .12, -.90, .05)], .04), .05); return d + .022 * np.abs(rauschen(P * [1, .7, 1], 6, 8402, 1))
    m = formteil(f, (-.5, -.05, -1.05), (.5, 2.0, .65), .020, 9000, 'eis', None, pc=.26, q=.15); m = kanten(m) if True else m; m.C = np.clip(rampe(['#4aa4dc', '#a4dcf6', '#f0fcff'], .45 + .35 * m.N[:, 1] + .2 * rauschen(m.P, 3, 8403, 2)), 0, 1); m = m.stoff('eis').s_(1.15).t(0, .72, 0); a += m; regt(a, sum((eiskristall(.05, .22, 8404 + i, 6, (0, 0), 'aqua', CY3).r(0, 0, 25 * (i - 1)).t(.42 * np.cos(i * 2.1), .70, .42 * np.sin(i * 2.1)) for i in range(3)), M()), (0, .75, 0), pulst(.05, 3)); glitzer(a, [(.2, 1.9, .4), (-.2, 1.4, .3), (0, 2.7, .7)], .026, .1, 8405)


@modell('Eislaterne', 'Eislaterne', G, stufen=2, ao=.3, note='Kerze in einem hohlen Eisblock auf Schneesockel, warmes Flackern; 0,5 × 0,5 × 0,75 m')
def eislaterne(a):
    k = je(voll=14, pc=12, q=8, pcf=5, qf=5) / max(S.q, 1e-6); a += rundhaube(.36, .16, 8410, .03, .04, je(voll=22, pc=14, q=8, pcf=6, qf=5), 3).t(0, -.03, 0)
    a += dreh([(.20, .08), (.23, .12), (.22, .52), (.19, .58), (.14, .58), (.15, .50), (.15, .16), (0, .15)], k, 'eis', '#d8f4ff', hart=20).stoff('eis'); a += dreh([(.045, .15), (.045, .36), (0, .36)], je(voll=12, pc=8, q=6, pcf=4, qf=4) / max(S.q, 1e-6), 'papier', '#fff0d0'); w = dreh([(.152, .17), (.148, .50)], k, 'weiss', '#ffc070', hart=20); a += M(w.P, -w.N, w.U, w.C, w.G, w.F[:, ::-1]).stoff('fenster')
    feuer(a, (0, .37, 0), .20, .035, 8411, 1)
