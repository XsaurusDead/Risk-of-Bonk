"""Kochtopf, Schlafplatz, Eisangel, Waffenständer, Zaun, Glocke, Frostfackel, Kerzen, Zauberbuch, Kette, Frostrad, Eisspiegel."""
import frost
from m_lager import *
from m_lager import _aussen, _dreh, _kegelort, _netz
from asset import Motion


# ------------------------------------------------------------------ Lagerplatz
@modell('Kochtopf', 'Kochkessel am Dreibein', 'Lager', 'RF_Kochtopf', stufen=2, ao=0.35, note='Suppe brodelt, Dampf steigt, Kelle schaukelt, Glut unter dem Kessel')
def kochtopf(a):
    for k in range(3): w = k * TAU / 3; d = np.array([np.cos(w), 0, np.sin(w)]); a += stamm_(d * .695 + [0, -.02, 0], d * -.055 + [0, 1.60, 0], .031, '#a8867c', 200 + k, 12); a += rundhaube(.09, .05, 210 + k, .01, .02, 14, 3).t(*(d * .69)) if nah() else M()
    if nah(): a += sum((rohr(rund_(je(voll=20, pc=11, q=7), .062 + .004 * (i % 2), 1.455 + .020 * i), .013, 6, 'seil', SEIL, geschlossen=True) for i in range(je(voll=5, pc=3, q=2))), M())
    T = '#5c6684'; K = M(); n = je(voll=52, pc=24, q=12, qf=8) / max(S.q, 1e-6); y0 = .47
    K = K + dreh(spline([(0, y0), (.13, y0 + .008), (.27, y0 + .07), (.345, y0 + .19), (.350, y0 + .31), (.315, y0 + .41), (.300, y0 + .445), (.33, y0 + .47), (.345, y0 + .485)], je(voll=5, pc=2, q=1)), n, 'metall', T, .6)
    if nah():
        K = K + dreh(np.vstack([[(.286, y0 + .40)], spline([(.345, y0 + .485), (.355, y0 + .497), (.345, y0 + .510), (.322, y0 + .505), (.300, y0 + .47), (.285, y0 + .40)], je(voll=3, pc=1, q=1))]), n, 'metall', '#78829c', .7, hart=180) + reifen(.350, y0 + .245, .034, .008, GOLD, n, 1.0)
        K = K + sum((flocke(.060, .008, GOLD, b=.14).r(-8, 0, 0).t(0, y0 + .335, .345).r(0, w, 0) for w in np.arange(6) * 60 + 30), M()) if S.art in ('voll', 'pc') else K
        for s in (-1, 1): K = K + dreh(spline([(0, .05), (.022, .042), (.030, .02), (.018, 0)], 2), 12, 'metall', GOLD, 1.0).r(0, 0, -90 * s).t(s * .335, y0 + .40, 0)
        K = K + sum((rohr(spline([(.24, y0 + .06, 0), (.30, y0 + .01, 0), (.29, y0 - .055, 0)], 2), lambda t: .026 - .010 * t, 8, 'metall', T, .6).r(0, 120 * k + 40, 0) for k in range(3)), M())
        K = K + rohr([(np.cos(t) * .345, y0 + .40 + np.sin(t) * .36, 0) for t in np.linspace(0, np.pi, je(voll=25, pc=13, q=7))], .011, 8, 'metall', EI, .8)
    def suppe(u, v): t = u * TAU; r = v * .312; return np.stack([np.cos(t) * r, y0 + .452 + (.007 * np.sin(3 * t + 14 * v) + .005 * np.sin(5 * t - 22 * v)) * v, np.sin(t) * r], -1)
    m = flaeche(suppe, je(voll=48, pc=20, q=10, qf=7) / S.q, je(voll=11, pc=3, q=1) / S.q, 'weiss', '#d88434', beid=False, minu=6, minv=1); m = nach_oben(m); m.C = np.clip(m.C * (1 + .5 * rauschen(m.P, 14, 3, 2))[:, None], 0, 1); K = K + m; g = np.random.default_rng(220)
    if nah():
        for i in range(je(voll=16, pc=8, q=3)): w, r = g.uniform(0, TAU), .26 * np.sqrt(g.uniform()); s = g.uniform(.022, .038); c = ['#e85a28', '#7cb848', '#f4d49c', '#a86a44'][i % 4]; K = K + (dreh([(s, -.008), (s, .008), (s * .8, .013), (0, .013)], 12, 'pilz', c) if i % 4 < 1 else quader(s * 1.6, s, s * 1.3, 'pilz', .006, 0, c)).r(g.uniform(-18, 18), g.uniform(0, 360), g.uniform(-18, 18)).t(np.cos(w) * r, y0 + .458, np.sin(w) * r)
    a += K; a += kette((0, 1.47, 0), (0, y0 + .755, 0), .065, EI, .0075, .017) if nah() else rohr([(0, 1.47, 0), (0, y0 + .74, 0)], .014, 4, 'metall', EI, .8)
    if not fern():
        a.teil(rohr(spline([(.05, y0 + .40, .06), (.12, y0 + .56, .04), (.22, y0 + .80, -.02), (.245, y0 + .845, -.03)], 4), lambda t: .013 + .004 * np.sin(t * np.pi), 9, 'eiche', HOLZ_H) + rohr(rund_(je(voll=14, pc=8, q=6), .020, y0 + .855, -.035, .252), .005, 5, 'metall', EI, .8, geschlossen=True), (.05, y0 + .42, .06), Motion('starr', osc=8, osc_c=4, axis=(.3, .9, .3)))
        for i in range(je(voll=4, pc=3, q=0)): w = i * 1.7 + .5; p = (np.cos(w) * .17, y0 + .452, np.sin(w) * .17); a.teil(kugel(.030, je(voll=14, pc=8, q=6) / S.q, 'weiss', '#f0a850').t(*p), p, Motion('starr', smin=.25, smax=1.4, s_c=5 + i, ph=i * .27))
        for i in range(je(voll=3, pc=3, q=2)): w = i * 2.2; p = (np.cos(w) * .10, y0 + .56, np.sin(w) * .10); a.teil(sum((kugel(.085 * f, je(voll=12, pc=7, q=6) / S.q, 'schnee', '#ffffff').s_(1, .85, 1).t(dx, dy, dz) for f, dx, dy, dz in ((1, 0, 0, 0), (.8, .075, .025, .02), (.72, -.06, .035, .035), (.7, .01, .06, -.05))), M()).t(*p), p, dampft(.62, 3, 1.35, ph=i / 3))
    for i in range(je(voll=5, pc=5, q=3, qf=3)): w = i * TAU / 5 + .4; d = np.array([np.cos(w), 0, np.sin(w)]); a += verkohlt(stamm_(d * .40 + [0, .035, 0], d * .04 + [0, .10, 0], .042, '#b88c74', 230 + i, 11), -.02, .32, 235 + i)
    a += glutbett(.26, .03, je(voll=26, pc=12, q=4, qf=0), 240, .05); a += dreh(spline([(.42, .006), (.25, .03), (0, .04)], 2), 24, 'erde', '#a09498', laengs=False)
    if fern(): a += dreh([(.305, y0 + .44), (.345, y0 + .485)], n, 'metall', '#78829c', .7, hohl=True); a += zunge(.32, .085, 245, '#ffb838', '#e03400').t(0, .07, 0)
    if nah(): regt(a, sum((zunge(h, .055, 245 + i, '#ffb838', '#e03400').t(x, .07, z) for i, (x, z, h) in enumerate(((.02, .03, .34), (-.10, .06, .24), (.11, -.06, .26))[:je(voll=3, pc=3, q=2)])), M()), (0, .07, 0), flackert(.14, 22)); a += rundhaube(.045, .035, 250, .01, .01, 10, 3).t(0, 1.585, 0); a.licht.append((0, .25, 0))


@modell('Schlafplatz', 'Schlaflager', 'Lager', 'RF_Schlafplatz', stufen=2, ao=0.30, note='Fellmatte, Steppdecke mit Zopfborte, Kissen; der Deckenzipfel regt sich im Wind')
def schlafplatz(a):
    a += pelz([(-.95, -.44), (0, -.48), (.95, -.44), (1.00, 0), (.95, .44), (0, .48), (-.95, .44), (-1.00, 0)], .13, FELL_D, 251, .11, wellig=.006)
    hoch = lambda x, z: .125 + .115 * np.clip(1 - np.abs(z / .43) ** 3.0, 0, 1) ** .6 * (1 + .10 * np.cos(x * 3.1)) * np.clip((.97 - x) * 9, 0, 1) ** .5
    def decke_(u, v): x = -.50 + 1.46 * u; z = (v - .5) * 1.00; f = np.abs(np.sin((x + z) * 14)) ** .5 * np.abs(np.sin((x - z) * 14)) ** .5 if S.art in ('voll', 'pc') else 1; y = hoch(x, z) + .020 * f * np.clip(1.05 - np.abs(z) / .48, 0, 1) - .10 * np.clip(np.abs(z) - .41, 0, 1) * 10 * .11; return np.stack([x, np.maximum(y, .035), z * (1 - .03 * (np.abs(z) > .45))], -1)
    m = nach_oben(flaeche(decke_, je(voll=130, pc=44, q=14, qf=6) / S.q, je(voll=84, pc=24, q=9, qf=5) / S.q, 'samt', ROT, beid=False, minu=3, minv=3)); x = m.P[:, 0]; st = (np.abs(x + .34) < .055) | (np.abs(x - .08) < .055) | (np.abs(x - .50) < .055); st2 = (np.abs(np.abs(x + .34) - .075) < .012) | (np.abs(np.abs(x - .08) - .075) < .012) | (np.abs(np.abs(x - .50) - .075) < .012); m.C = np.where(st[:, None], lin(CR) * m.C.mean(1, keepdims=True) * 2.2, np.where(st2[:, None], lin(NAVY2) * 1.1, m.C)); m.C = np.clip(m.C, 0, 1); a += m
    if nah():
        def um(u, v): w = v * np.pi; z = (u - .5) * .98; q = hoch(np.full_like(z, -.45), z); return np.stack([-.47 - .055 * np.sin(w) + .10 * (1 - np.cos(w)) * .5, q + .012 + .030 * np.sin(w) * 1.0 + .018 * (1 - np.cos(w)), z], -1)
        q = flaeche(um, je(voll=34, pc=14, q=6) / S.q, je(voll=10, pc=4, q=2) / S.q, 'fell', '#ffffff', beid=False, minu=3, minv=2); a += nach_oben(q); n = je(voll=70, pc=26, q=8); z = np.linspace(-.47, .47, n); a += zotteln(np.c_[0 * z - .40, hoch(-.40 + 0 * z, z) + .055, z], np.c_[0 * z - 1, 0 * z + .3, 0 * z], (0, 1, 0), .085, je(voll=.035, pc=.08, q=.2), FELL_W, 252, .35); a += zotteln(np.c_[0 * z - .37, hoch(-.37 + 0 * z, z) + .055, z], np.c_[0 * z + 1, 0 * z + .3, 0 * z], (0, 1, 0), .075, je(voll=.035, pc=.08, q=.2), FELL_W, 253, .35)
        for s in (-1, 1): n = je(voll=46, pc=20, q=0); x = np.linspace(-.44, .92, max(n, 1)); a += sum((rohr([(q, .050, s * .488), (q + .006, .030, s * .520), (q - .004, .012, s * .545)], .0075, 5, 'seil', SEIL) for q in x), M()) if n else M()
    a += kissen(.44, .66, .19, 'samt', CR, je(voll=30, pc=14, q=7) / S.q, falten=.010, naht=GOLD, seed=254).r(-90, 0, 0).r(0, 90 * 0, -9).t(-.72, .235, 0) if S.art != 'qf' else quader(.42, .15, .64, 'samt', 0, 0, CR).t(-.72, .22, 0)
    if S.art in ('voll', 'pc'): a += flocke(.10, .006, NAVY2, 0, 'samt', b=.13).r(-90, 0, 0).r(0, 30, -9).t(-.70, .332, 0)
    # Zusammengerolltes Fell am Fußende
    t = np.linspace(0, 1, je(voll=54, pc=24, q=10, qf=6)); w = t * 2.2 * TAU; r = .045 + .125 * t; X, Y = np.cos(w) * r, np.sin(w) * r; R = zwei(flaeche(lambda u, v: np.stack([np.interp(u, t, X), np.interp(u, t, Y), (v - .5) * .84], -1), len(t) - 1, je(voll=8, pc=3, q=1), 'fell', None, beid=False, minu=len(t) - 1, minv=1)); R.C = rampe(list(FELL_H), .5 + .35 * rauschen(R.P, 7, 5, 2)); a += R.t(.86, .315, 0) if nah() else dreh([(0, -.42), (.165, -.42), (.165, .42), (0, .42)], je(voll=8, pcf=8, qf=6) / max(S.q, 1e-6), 'fell', FELL_H[1], laengs=False, hart=40).r(90, 0, 0).t(.86, .315, 0); g = np.random.default_rng(255)
    if nah():
        n = je(voll=420, pc=90, q=18); w = g.uniform(-.6, 3.7, n); z = g.uniform(-.42, .42, n); a += zotteln(np.c_[.86 + np.cos(w) * .160, .315 + np.sin(w) * .160, z], np.c_[-np.sin(w), np.cos(w) - .4, .25 * np.sign(z)], np.c_[np.cos(w), np.sin(w), 0 * w], .085, je(voll=.032, pc=.065, q=.14), FELL_H, 256, .2)
        for z in (-.22, .22): a += rohr(rund_(je(voll=26, pc=13, q=8), .185).dot(np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.0]])) + [.86, .315, z], .013, 6, 'leder', GURT, geschlossen=True); a += quader(.05, .02, .045, 'metall', .006, 0, GOLD, g=1.0).t(.86, .503, z)
        P = lambda u, v: np.stack([.18 + .30 * u, .085 - .075 * v, .478 + .022 * np.sin(u * 7) * v + .050 * v], -1); q = flaeche(P, je(voll=12, pc=6, q=3) / S.q, je(voll=8, pc=4, q=2) / S.q, 'samt', CR, beid=True, minu=2, minv=2); a.tuch(q, .025, 5, (0, .2, 1), oben=.09)
    for x, z, r, s in ((-.95, .36, .13, 1), (.55, -.46, .12, 2), (1.0, .30, .09, 3)) if nah() else (): a += rundhaube(r * .8, .05, 257 + s, .02, .03, 18, 4).t(x, .10, z) if S.art != 'q' else M()
    a.fest = a.fest.s_(1, 1.085, 1)   # Höhe wie beim alten Lager
    for w in a.tuecher: w['m'] = w['m'].s_(1, 1.085, 1); w['oben'] *= 1.085


@modell('Eisangel', 'Eisloch mit Angel', 'Lager', 'RF_Eisangel', stufen=2, ao=0.25, note='Rute wippt, Pose tanzt, Ringe laufen über das Wasser, zwei gefrorene Fische')
def eisangel(a):
    n = je(voll=17, pc=17, q=12, qf=7); g = np.random.default_rng(261)
    def rand(u, v): w = u * TAU; q = 1 + .035 * np.sin(5 * w + 1) + .025 * np.sin(9 * w); R = np.interp(v, [0, .12, .22, .50, .82, 1], [.655, .665, .70, .80, .92, .975]) * q; y = np.interp(v, [0, .12, .22, .50, .82, 1], [-.10, .045, .085, .105, .070, -.015]) * (1 + .20 * np.sin(7 * w + 2 * v)); return np.stack([np.cos(w) * R, y, np.sin(w) * R], -1)
    m = nach_oben(flaeche(rand, je(voll=108, pc=40, q=18, qf=10) / S.q, je(voll=16, pc=5, q=5) / S.q, 'schnee', None, beid=False, minu=8, minv=4)); q = np.linalg.norm(m.P[:, [0, 2]], axis=1); k = np.clip((.73 - q) / .05, 0, 1)[:, None]; m = schneeton(m); m.C = m.C * (1 - k) + rampe(EISB, .55 + 3.5 * m.P[:, 1]) * k; a += m
    for i in range(n): w = (i + g.uniform(-.2, .2)) * TAU / n; r = g.uniform(.72, .90); s = g.uniform(.055, .115); a += kiesel((s, s * .55, s * .8), 262 + i, 7, '#bfe8fa', '#7cc0e4', stoff='eis', mat='eis', tief=-2).r(g.uniform(-20, 20), g.uniform(0, 360), 0).t(np.cos(w) * r, .10, np.sin(w) * r) if S.art != 'qf' else M()
    W = dreh([(.70, .030), (.42, .030), (0, .030)], 36, 'weiss', '#2f7cae', hart=180, laengs=False); r = np.linalg.norm(W.P[:, [0, 2]], axis=1)[:, None] / .69; W.C = np.clip(lin('#174a7c') * (1 - r) + lin('#58b4d8') * r, 0, 1); a += nach_oben(W)
    P0 = np.array([-.25, .030, .40])
    if nah():
        for i in range(je(voll=2, pc=2, q=1)): a.teil(sum((dreh([(R - .010, 0), (R, .006), (R + .010, 0)], je(voll=36, pc=18, q=10) / S.q, 'weiss', '#c8f0fc', hart=180, laengs=False) for R in ((.07, .13, .20) if S.art == 'voll' else (.08, .17))), M()).t(*(P0 + [0, .003 + .002 * i, 0])), tuple(P0), Motion('starr', smin=.5, smax=1.6, s_c=6, sy=0, ph=.5 * i))
    # Angel: Pivot (0,75 | 0,25 | 0,4)
    A = spline([(.82, .02, .42), (.75, .25, .40), (.52, .68, .40), (.22, .95, .40), (-.06, 1.06, .40), (-.25, 1.075, .40)], je(voll=6, pc=3, q=2, qf=1)); R = rohr(A, lambda t: .022 - .015 * t, 9, 'eiche', HOLZ)
    if nah():
        R = R + rohr(A[:max(2, len(A) // 5 + 1)], .031, 10, 'leder', GURT) + sum((rohr(rund_(je(voll=12, pc=8, q=6), .018).dot(np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.0]])) + bei(A, t) - [0, .022, 0], .0035, 5, 'metall', EI, .8, geschlossen=True) for t in (.45, .65, .82, .99)), M()) + (dreh([(.0, -.03), (.055, -.03), (.055, -.018), (.030, -.014), (.030, .014), (.055, .018), (.055, .03), (0, .03)], 20, 'metall', GOLD, 1.0).r(90, 0, 0).t(.70, .315, .40) + rohr([(.70, .315, .43), (.70, .36, .445), (.70, .365, .475)], .007, 6, 'metall', EI, .8) if S.art != 'q' else M())
    R = R + rohr([A[-1] - [0, .005, 0], P0 + [0, .06, 0]], .0035 if nah() else .008, 4, 'seil', '#f4f4fc'); L = kugel(.042, 14, 'weiss', '#e83848', sy=1.2); L.C = np.where((L.P[:, 1] < -.004)[:, None], lin('#fff8f0'), L.C); R = R + L.t(*(P0 + [0, .025, 0])) + rohr([P0 + [0, .06, 0], P0 + [0, .105, 0]], .006, 5, 'weiss', '#e83848'); regt(a, R, (.75, .25, .40), pendelt(2.6, 4, (0, 0, 1)))
    a += holz((.90, -.02, .42), (.86, .30, .42), .055, .055, HOLZ_D); a += holz((.70, .02, .47), (.86, .22, .44), .045, .045, HOLZ_D) if nah() else M()
    for i, (x, z, w, s) in enumerate(((-.58, .60, -48, 1.0), (-.27, .81, -22, .82)) if S.art != 'qf' else ()):   # Fische auf dem Schnee
        F = spline([(-.150, .0), (-.125, .020), (-.06, .042), (.02, .046), (.09, .026), (.125, .012)], je(voll=5, pc=2, q=1)); f = dreh(np.c_[np.maximum(F[:, 1], 0), F[:, 0]], je(voll=20, pc=10, q=6) / S.q, 'lamelle' if False else 'metall', '#8cb4d8', .5, hart=180).r(0, 0, -90).s_(1, 1.0, .62); f.C = np.clip(f.C * (.75 + 7 * np.clip(.03 - f.P[:, 1:2], -.05, .06)), 0, 1); fl = lambda P: platte(np.array(P), .007, .002, 'halm', '#e07050').t(0, 0, -.0035); f = f + fl([(.11, 0), (.185, -.055), (.165, 0), (.185, .055)]) + (fl([(-.02, .042), (.055, .032), (.05, .070), (.01, .078)]) + fl([(-.02, -.042), (-.01, -.070), (.03, -.062), (.03, -.040)]) + kugel(.0085, 8, 'weiss', '#182038').t(-.112, .008, .015) + kugel(.0085, 8, 'weiss', '#182038').t(-.112, .008, -.015) if S.art != 'q' else M()); a += f.s_(s).r(90, 0, 0).r(0, w, 4).t(x, .115, z)


# ------------------------------------------------------------------ Waffen
def kegeldach(*k, **w):
    """Kegeldach aus frost mit gerade liegenden Ziegeln: Dort gilt das Quermaß x einer Reihe für zwei verschiedene Halbmesser, dadurch verdrehen sich die Ziegel mit wachsendem Winkel und stehen ab. Hier zählt der Winkel."""
    alt = frost.ziegeldach
    def gerade(ort, laenge, l, *a, breite=None, **b):
        B = [l]
        def br(q): B[0] = breite(q)[1]; return breite(q)
        return alt(lambda q, x: ort(q, x / B[0] * TAU * ort(q, 0.0)[0][2]), laenge, l, *a, breite=br, **b)
    frost.ziegeldach = gerade
    try: return frost.kegeldach(*k, **w)
    finally: frost.ziegeldach = alt


def eisschwert(h, b, seed=1, griff=.36):
    """Runenschwert aus Eis, Knauf bei y = 0, Spitze oben: Klinge mit Hohlkehle, Goldparier, Ledergriff."""
    y0 = griff; L = h - y0; k = je(voll=26, pc=8, q=4, qf=2); t = np.linspace(0, 1, k + 1); br = b * np.interp(t, [0, .04, .10, .75, 1], [.86, 1.0, .84, .72, .0]) * (1 + (.03 * np.sin(t * 40 + seed) if S.art == 'voll' else 0)); d = b * .28 * np.interp(t, [0, .8, 1], [1, .7, .0]); X = np.array([-1, -.62, -.22, 0, .22, .62, 1.0]) if nah() else np.array([-1, 0, 1.0]); Z = np.array([0, .62, 1.0, .55, 1.0, .62, 0]) if nah() else np.array([0, 1.0, 0]); m = M()
    for s in (1, -1):
        P = np.stack([X[:, None] * br[None], np.broadcast_to(y0 + L * t, (len(X), k + 1)), s * Z[:, None] * d[None]], -1); q = _netz(P, len(X), k + 1, 'eis', b * 2, L); f = np.cross(q.P[q.F[:, 1]] - q.P[q.F[:, 0]], q.P[q.F[:, 2]] - q.P[q.F[:, 0]])
        if f[:, 2].sum() * s < 0: q.F = q.F[:, ::-1]; q.N = -q.N
        ok = np.linalg.norm(f, axis=1) > 1e-13; q.F, q.K = q.F[ok], q.K[ok]; e = np.abs(q.P[:, 0]) / np.maximum(np.interp(q.P[:, 1], y0 + L * t, br), 1e-4); q.C = np.clip(rampe(EISB, .24 + .34 * (q.P[:, 1] - y0) / L + .45 * np.clip(e - .55, 0, 1) * 2 - .16 * (e < .15)), 0, 1); m = m + q.stoff('eis')
    if S.art in ('voll', 'pc'): m = m + sum((raute(b * .13, b * .24, d=.008).r(0, 0 if s > 0 else 180, 0).t(0, y0 + L * v, s * b * .19 * (1 - v * .25)) for s in (-1, 1) for v in (.14, .28, .42, .56)), M())
    G = np.vstack([spline([(-b * 1.75, .06), (-b * 1.5, -.015), (-b * .6, -.035), (0, -.05), (b * .6, -.035), (b * 1.5, -.015), (b * 1.75, .06)], je(voll=4, pc=2, q=1)), spline([(b * 1.62, .085), (b * 1.25, .045), (b * .5, .030), (0, .045), (-b * .5, .030), (-b * 1.25, .045), (-b * 1.62, .085)], je(voll=4, pc=2, q=1))]); m = m + platte(G, b * .72, b * .12 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, y0, -b * .36)
    if nah(): m = m + sum((raute(b * .30, b * .42, d=.016).r(0, 0 if s > 0 else 180, 0).t(0, y0 + .0, s * b * .36) for s in (-1, 1)), M())
    m = m + rohr([(0, .05, 0), (0, y0 - .02, 0)], b * .27, 10, 'leder', '#5a4668')
    if S.art == 'voll': q = np.linspace(0, 1, 90); m = m + rohr(np.c_[np.cos(q * 7 * TAU) * b * .28, .06 + q * (y0 - .11), np.sin(q * 7 * TAU) * b * .28], .006, 5, 'metall', GOLD, 1.0)
    return m + dreh(spline([(0, -.012), (b * .30, .0), (b * .42, .03), (b * .30, .06), (b * .16, .072)], je(voll=3, pc=1, q=1)), 14, 'metall', GOLD, 1.0)


@modell('Waffenstaender', 'Waffenständer', 'Lager', 'RF_Waffenstaender', stufen=2, ao=0.25, note='Drei Runenschwerter aus Eis, Funkeln läuft über die Klingen')
def waffenstaender(a):
    for s in (-1, 1):
        a += holz((s * .755, .0, -.12), (s * .755, 1.98, -.12), .13, .12, HOLZ_D, f=.022); a += holz((s * .755, .055, -.29), (s * .755, .055, .37), .15, .11, HOLZ, n=(0, 1, 0)); a += holz((s * .755, .10, .30), (s * .755, .52, -.08), .07, .07, HOLZ, n=(1, 0, 0))
        if nah(): a += quader(.15, .06, .14, 'metall', .012, 1, GOLD, g=1.0).t(s * .755, 1.95, -.12); a += quader(.15, .05, .14, 'metall', .012, 1, EI, g=.7).t(s * .755, .34, -.12); a += dreh([(0, .12), (.075, .02), (.085, 0), (0, 0)], 4 / max(S.q, 1e-6), 'metall', NAVY2, .3, hart=5).r(0, 45, 0).t(s * .755, 1.98, -.12); a += rundhaube(.09, .05, 270 + s, .015, .03, 14, 3).t(s * .755, 2.02, -.12); a += rundhaube(.075, .05, 272 + s, .01, .03, 14, 3, oval=1.4).t(s * .755, .11, .28)
    for y, b in ((.44, .13), (1.48, .12)): a += holz((-.86, y, -.10), (.86, y, -.10), b, .09, HOLZ); a += nieten([((s * .755, y + dy, -.052), (0, 0, 1)) for s in (-1, 1) for dy in (-.03, .03)], .016, GOLD)
    a += holz((-.70, .20, .06), (.70, .20, .06), .10, .14, HOLZ_D, n=(0, 1, 0)); L = ((-.47, 2.08, .098, .27), (0, 2.27, .122, .22), (.47, 2.02, .098, .27))
    for i, (x, h, b, y) in enumerate(L):
        a += eisschwert(h, b, 280 + i).r(-2.5, 0, (-1, 0, 1)[i] * -1.0).t(x, y, .09)
        if nah(): a += rohr(spline([(x - .095, 1.44, -.06), (x - .115, 1.45, .09), (x, 1.455, .150), (x + .115, 1.45, .09), (x + .095, 1.44, -.06)], je(voll=5, pc=3, q=1)), .014, 7, 'leder', GURT); a += dreh([(.045, 0), (.075, 0), (.080, .05), (.050, .05)], 12, 'metall', EI2, .7).t(x, .205 + .06 * 0, .085) if S.art != 'q' else M()
    a += schneelauf([(-.84, 1.54, -.10), (.84, 1.54, -.10)], .045, .045, 290); a += zapfenreihe((-.68, 1.42, -.055), (.68, 1.42, -.055), 15, (.03, .18), .012, 291) if S.art in ('voll', 'pc') else M()
    if nah():
        for i, (x, h, b, y) in enumerate(L[:je(voll=3, pc=3, q=1)]): p = (x, y + h * .55, .20); a.teil(flocke(.040, .006, '#e8ffff', 0, 'metall', 'aqua', b=.16).t(*p), p, funkelt(.75, 4 + i, ph=i * .33))


@modell('Zaun', 'Schneezaun', 'Lager', 'RF_Zaun', stufen=2, ao=0.25, note='Behauene Pfosten, Riegel mit Seil verbunden, Schnee und Zapfen')
def zaun(a):
    for i, (x, h) in enumerate(((-1.42, 1.50), (0, 1.46), (1.42, 1.51))):
        a += holz((x, -.0, 0), (x + (.02, -.015, -.02)[i], h, 0), .165, .165, HOLZ_D, f=.030); a += rundhaube(.105, .095, 300 + i, .025, .05, 20, 5, spitz=.02).t(x + (.02, -.015, -.02)[i], h - .005, 0); a += rundhaube(.15, .06, 304 + i, 0, .02, 20, 4, spitz=.08, e=2.0, oval=.92).t(x, 0, 0).s_(1, 1, .92) if nah() else M()
    for j, (y, k) in enumerate(((1.12, .015), (.62, -.018))):
        a += holz((-1.57, y + k, .055), (1.57, y - k, .055), .135, .065, (HOLZ, HOLZ_H)[j], krumm=(.018, -.014)[j]); a += schneelauf([(-1.55, y + k + .066, .055), (1.55, y - k + .066, .055)], .038, .055, 308 + j, enden=.3); a += zapfenreihe((-1.5, y + k - .065, .07), (1.5, y - k - .065, .07), 34, (.03, .20), .013, 310 + j) if nah() else M()
        if S.art == 'voll':
            for x in (-1.42, 0, 1.42): a += sum((rohr([(x - .10, y - .09 + q, .092), (x, y + q, .100), (x + .10, y + .09 + q, .092)], .012, 6, 'seil', SEIL) + rohr([(x - .10, y + .09 + q, .092), (x, y + q, .106), (x + .10, y - .09 + q, .092)], .012, 6, 'seil', SEIL) for q in (-.013, .013)), M())
        elif S.art == 'pc': a += sum((quader(.03, .20, .016, 'seil', 0, 1, SEIL).r(0, 0, w).t(x, y, .096) for x in (-1.42, 0, 1.42) for w in (45, -45)), M())
    if nah():   # rotes Halstuch am Mittelpfosten, weht; Reif glitzert, Schnee rieselt vom Riegel
        a += sum((quader(.205, .055, .012, 'samt', .004, 0, ROT).r(0, w, 0).t(-.012 + np.sin(np.radians(w)) * .098, 1.285, np.cos(np.radians(w)) * .098) for w in (0, 90, 180, 270)), M()); a += kissen(.070, .070, .045, 'samt', ROT_D, je(voll=12, pc=5, q=3) / S.q).t(-.05, 1.285, .118)
        T = sum((zwei(flaeche(lambda u, v, x=x, l=l, k=k: np.stack([x + (u - .5) * (.055 + .055 * v) + k * v, 1.285 - l * v + .03 * np.abs(u - .5) * v, .124 + .012 * np.sin(u * 6 + k * 9) * v + .018 * v], -1), je(voll=8, pc=4, q=2) / S.q, je(voll=16, pc=7, q=4) / S.q, 'samt', ROT, beid=False, minu=2, minv=3)) for x, l, k in ((-.065, .34, -.05), (-.035, .27, .06))), M()); q = np.clip((T.P[:, 1] - .985) * 40, 0, 1)[:, None]; T.C = np.where((np.abs(T.P[:, 1] - 1.035) < .014)[:, None], lin(CR), T.C); a.tuch(T, .055, 5, (.35, 0, 1), oben=1.285)
        glitzer(a, [(-1.42, 1.63, .02), (-.70, 1.24, .06), (.02, 1.60, .03), (.75, 1.22, .06), (1.40, 1.64, 0), (.35, .72, .06)][:je(voll=6, pc=5, q=3)], .020, .08, 312); riesel(a, [(-.95, 1.14, .10), (.55, 1.12, .10), (1.05, .62, .10)][:je(voll=3, pc=3, q=2)], .95, 313)


# ------------------------------------------------------------------ Glocke
@modell('Glocke', 'Schlossglocke', 'Schloss', 'RF_Glocke', stufen=2, ao=0.45, note='Schwingt im Joch, der Klöppel schlägt nach')
def glocke(a):
    n8 = lambda: je(voll=8, pc=8, q=8, qf=6) / max(S.q, 1e-6)
    for s in (-1, 1):
        x = s * 1.24; K = M()
        for P, c, st, g in (([(0, 0), (.36, 0), (.36, .13), (.33, .16), (.29, .20), (0, .20)], STEIN[3], 'eisstein', 0), ([(.285, .20), (.285, .42), (.25, .47), (.215, .50)], DUNKEL_ST[1], 'eisstein', 0), ([(.215, .50), (.205, 1.9), (.200, 2.92)], STEIN[1], 'eisstein', 0), ([(.200, 2.92), (.27, 3.02), (.29, 3.04), (.29, 3.12), (0, 3.12)], DUNKEL_ST[3], 'eisstein', 0)): K = K + dreh(P, n8(), st, c, g, hart=20, laengs=False)
        if nah():
            for y, r in ((.205, .287), (.505, .222), (2.88, .206), (1.70, .210)): K = K + dreh([(r - .01, y - .025), (r + .012, y - .025), (r + .020, y), (r + .012, y + .025), (r - .01, y + .025)], n8(), 'metall', GOLD, 1.0, hart=20, laengs=False)
            for i in range(8): w = (i + .5) * TAU / 8; q = np.cos(np.pi / 8); K = K + (raute(.034, .056).mat(_dreh((np.cos(w), 0, np.sin(w)))).t(np.cos(w) * .288 * q, .325, np.sin(w) * .288 * q) if S.art in ('voll', 'pc') else M()); K = K + (quader(.012, 1.0, .10, 'eisstein', .004, 1, STEIN[3]).mat(np.stack([_dreh((np.cos(w), 0, np.sin(w)))[:, 2], [0, 1, 0], -_dreh((np.cos(w), 0, np.sin(w)))[:, 0]], 1)).t(np.cos(w) * .207 * q, 2.28, np.sin(w) * .207 * q) + quader(.012, 1.0, .10, 'eisstein', .004, 1, STEIN[3]).mat(np.stack([_dreh((np.cos(w), 0, np.sin(w)))[:, 2], [0, 1, 0], -_dreh((np.cos(w), 0, np.sin(w)))[:, 0]], 1)).t(np.cos(w) * .212 * q, 1.12, np.sin(w) * .212 * q) if S.art == 'voll' else M())
        a += K.t(x, 0, 0); a += kegeldach(.335, .60, je(voll=7, pc=4, q=4), je(voll=24, pc=9, q=8), 320 + s, spitze=.040, schnee=.55).t(x, 3.415, 0); a += rundhaube(.36, .08, 322 + s, .03, .05, 26, 4, spitz=.04, e=2).t(x, .0, 0) if False else M()
        a += schneelauf([(x + np.cos(w) * .335, .155, np.sin(w) * .335) for w in np.linspace(0, TAU, je(voll=26, pc=13, q=8))], .045, .045, 324 + s, 1, .35, .0) if nah() else M()
        a += holz((x - s * .16, 2.62, 0), (x - s * .52, 3.13, 0), .10, .09, HOLZ_H, krumm=.02 * s)
    a += holz((-1.58, 3.27, 0), (1.58, 3.27, 0), .29, .27, HOLZ, f=.035); a += sum((quader(.09, .32, .30, 'metall', .014, 1, GOLD, g=1.0).t(x, 3.27, 0) for x in (-1.53, -.88, .88, 1.53)), M()) if nah() else M(); a += nieten([((x, 3.27 + dy, z * .152), (0, 0, z)) for z in (-1, 1) for x in (-1.53, -.88, .88, 1.53) for dy in (-.10, .10)], .020, '#fff0b0')
    for s in (-1, 1): a += schneelauf([(s * .90, 3.42, 0), (0, 3.42, 0)], .125, .10, 326 + s, enden=.15) if s > 0 else M()
    a += schneelauf([(-.90, 3.415, 0), (.90, 3.415, 0)], .13, .11, 328, enden=.25); a += zapfenreihe((-.80, 3.13, .11), (.80, 3.13, .11), 20, (.05, .30), .018, 329) if S.art in ('voll', 'pc') else M()
    for x in (-.17, .17): a += quader(.06, .26, .16, 'metall', .014, 1, EI2, g=.7).t(x, 3.05, 0)
    n = je(voll=64, pc=26, q=14, qf=9) / max(S.q, 1e-6); B = '#f0b050'; G = dreh(spline([(.845, .80), (.858, .835), (.815, .93), (.690, 1.16), (.600, 1.45), (.555, 1.78), (.525, 2.05), (.445, 2.28), (.27, 2.40), (.10, 2.43), (0, 2.43)], je(voll=6, pc=2, q=1), (1,)), n, 'metall', B, 1.0, hart=50); G.C = G.C * (.72 + .28 * np.clip((G.P[:, 1:2] - .8) / 1.0, 0, 1))
    if nah():
        G = G + dreh(spline([(.845, .80), (.76, .82), (.70, .95), (.56, 1.40), (.50, 1.95), (.38, 2.25), (0, 2.34)], je(voll=3, pc=1, q=1)), n, 'metall', '#a8703c', .6, hohl=True, laengs=False)
        for y, r, h in ((.955, .800, .040), (1.075, .730, .022), (1.86, .548, .022), (1.94, .541, .040), (2.02, .531, .022)): G = G + dreh([(r - .02, y - h / 2), (r + .012, y - h / 2 + .004), (r + .018, y), (r + .006, y + h / 2 - .004), (r - .02, y + h / 2)], n, 'metall', '#ffd880', 1.0, hart=60, laengs=False)
        for i in range(je(voll=4, pc=4, q=2)): w = i * TAU / je(voll=4, pc=4, q=2) + np.pi / 2; nn = np.array([np.cos(w) * .97, .24, np.sin(w) * .97]); G = G + flocke(.215, .020, NAVY2, .5, b=.11).mat(_dreh(nn)).t(np.cos(w) * .588, 1.46, np.sin(w) * .588); G = G + (raute(.030, .042, d=.02).mat(_dreh(nn)).t(np.cos(w) * .600, 1.465, np.sin(w) * .600) if S.art != 'q' else M())
        if S.art == 'voll': G = G + sum((raute(.022, .034).mat(_dreh((np.cos(w), .45, np.sin(w)))).t(np.cos(w) * .765, 1.012, np.sin(w) * .765) for w in np.arange(16) * TAU / 16), M()); G = G + schneelauf([(np.cos(w) * .30, 2.375, np.sin(w) * .30) for w in np.linspace(0, TAU, 26)], .12, .07, 331, 1, .3, 0) if False else G
        for w in (0, 90): G = G + rohr([(np.cos(t) * .115, 2.44 + np.sin(t) * .30, 0) for t in np.linspace(0, np.pi, je(voll=15, pc=8, q=5))], .036, 8, 'metall', B, 1.0).r(0, w, 0)
        G = G + zapfenreihe((-.0, .0, 0), (.01, 0, 0), 2, (.01, .02), .001, 1) if False else G
        g = np.random.default_rng(332); G = G + (sum((zapfen(g.uniform(.05, .17), .014, 333 + i, 7).t(np.cos(w) * .838, .815, np.sin(w) * .838) for i, w in enumerate(np.arange(je(voll=22, pc=10)) * TAU / je(voll=22, pc=10) + .1) if np.sin(2 * w + 1) > -.3), M()) if S.art != 'q' else M())
    G = G + rohr([(-.24, 3.05, 0), (.24, 3.05, 0)], .050, 12, 'metall', EI, .8) + quader(.22, .42, .12, 'eiche', .02, 1, HOLZ_D).t(0, 2.92, 0); regt(a, G, (0, 3.05, 0), pendelt(11, 6, (1, 0, 0)))
    if nah(): regt(a, rohr([(0, 2.32, 0), (0, .98, 0)], .026, 8, 'metall', EI2, .7) + dreh(spline([(0, .66), (.05, .67), (.09, .78), (.115, .86), (.085, .96), (.03, 1.02)], je(voll=4, pc=2, q=1)), 18, 'metall', EI, .8), (0, 3.05, 0), pendelt(14, 6, (1, 0, 0), ph=.90))


# ------------------------------------------------------------------ Licht
@modell('Frostfackel', 'Frostfackel', 'Schloss', 'RF_Frostfackel', stufen=2, boden=False, wand=True, ao=0.12, note='Kristalle glimmen, kalte Flamme flackert, Reif funkelt')
def frostfackel(a):
    A = lambda m: m.r(33, 0, 0).t(0, -.13, .03)   # Achse der Fackel, oben nach vorn geneigt
    if nah(): a += quader(.15, .36, .030, 'metall', .012, 1, EI2, g=.6).t(0, .06, -.018); a += platte(raute2d(.095, .135)[:, :], .016, .003 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, .06, -.002); a += raute(.034, .052).t(0, .06, .012) if S.art != 'q' else M(); a += nieten([((0, y, -.002), (0, 0, 1)) for y in (-.095, .215)], .014); a += rohr(spline([(0, .02, .0), (0, .0, .10), (0, .09, .165)], 3), .017, 8, 'metall', EI, .8)
    n = je(voll=18, pc=10, q=7, qf=5) / max(S.q, 1e-6); F = dreh(spline([(0, -.055), (.022, -.045), (.034, -.02), (.024, .02), (.028, .10), (.034, .40), (.040, .56)], je(voll=4, pc=2, q=1)), n, 'eiche', HOLZ_D)
    if nah():
        F = F + dreh(spline([(.0, -.085), (.022, -.07), (.036, -.045), (.030, -.018)], 2), n, 'metall', GOLD, 1.0) + sum((reifen(.031 + .008 * y, y, .030, .008, GOLD, n, 1.0) for y in (.06, .44)), M())
        if S.art == 'voll': q = np.linspace(0, 1, 80); F = F + rohr(np.c_[np.cos(q * 8 * TAU) * .034, .14 + q * .20, np.sin(q * 8 * TAU) * .034], .007, 5, 'leder', '#5a4668')
    F = F + dreh(spline([(.042, .55), (.075, .575), (.100, .62), (.112, .66), (.124, .672), (.124, .700), (.108, .706), (.092, .68), (0, .665)], je(voll=3, pc=1, q=1)), n, 'metall', GOLD, 1.0, hart=40)
    if S.art in ('voll', 'pc'): F = F + sum((platte(np.vstack([spline([(-.024, 0), (-.030, .05), (0, .115)], 3), spline([(0, .115), (.030, .05), (.024, 0)], 3)[1:]])[::-1], .010, .002, 'metall', GOLD, 1.0).r(16, 0, 0).t(0, .685, .104).r(0, w, 0) for w in np.arange(6) * 60), M()) + sum((raute(.012, .018, d=.007).r(10, 0, 0).t(0, .635, .108).r(0, w + 30, 0) for w in np.arange(6) * 60), M())
    F = F + rundhaube(.10, .03, 340, 0, .005, 16, 3).t(0, .675, 0) if nah() else F; a += A(F)
    top = np.array([0, .69 * np.cos(np.radians(33)) - .13, .69 * np.sin(np.radians(33)) + .03]); D = [(0, 0, .050, .60, 0), (.045, .02, .032, .39, 12), (-.040, .035, .028, .29, 14), (.0, -.050, .028, .31, 12)][:je(voll=4, pc=4, q=3, qf=1)]; K = druse(D, 'aqua', ['#58c8e8', '#a0ecfa', '#e0ffff', '#ffffff'], 341, spitze=0)
    if S.art == 'voll': K = K + druse([(np.cos(w) * .07, np.sin(w) * .07, .014, .10 + .05 * (i % 3), 24) for i, w in enumerate(np.arange(7) * .9)], 'aqua', ['#58c8e8', '#a0ecfa', '#e0ffff', '#ffffff'], 345)
    regt(a, K.r(2, 0, 0).t(*top), tuple(top), flackert(.035, 9, ph=.2))
    if nah(): regt(a, sum((zunge(h, r, 350 + i, '#e8ffff', '#38b8f0', 'aqua').t(x, .02, z) for i, (x, z, h, r) in enumerate(((-.055, .03, .24, .036), (.06, -.03, .21, .034), (.01, .06, .17, .030))[:je(voll=3, pc=2, q=1)])), M()).t(*top), tuple(top), flackert(.16, 22, ph=.5))
    if S.art in ('voll', 'pc'): a += zapfenreihe((-.09, top[1] - .06, top[2] + .02), (.09, top[1] - .06, top[2] + .02), 7, (.03, .10), .009, 352); p = tuple(top + [0, .18, .02]); a.teil(flocke(.028, .004, '#e8ffff', 0, 'metall', 'aqua', b=.17).t(*p), p, funkelt(.55, 5))
    a.licht.append(tuple(top + [0, .2, 0]))


@modell('Kerzen', 'Kerzengruppe', 'Schloss', 'RF_Kerzen', stufen=2, ao=0.18, note='Vier Flammen flackern, Wachsnasen, Goldteller')
def kerzen(a):
    for i, (x, z, h, r) in enumerate(((-.25, .05, .685, .062), (0, -.05, .835, .065), (.22, .08, .585, .060), (.10, .155, .490, .058))):
        R = r * 1.62; n = je(voll=30, pc=14, q=8, qf=6) / max(S.q, 1e-6); a += dreh([(0, 0), (R * .8, 0), (R, .06), (r, .05), (r, h), (0, h)], n, 'papier', '#fff6e0').t(x, 0, z) + kristall(.026, .15, 4, 'flamme', '#ffd070').t(x, h + .02, z) if S.art == 'qf' else M(); a += M() if S.art == 'qf' else dreh(spline([(0, 0), (R * .75, 0), (R * .80, .012), (R * .55, .024), (R * .62, .036), (R, .050), (R * 1.04, .062), (R * .96, .064), (r * 1.1, .046), (0, .046)], je(voll=3, pc=1, q=1)), n, 'metall', GOLD, 1.0, hart=45).t(x, 0, z); S.art == 'qf' or kerze(a, x, .044, z, h - .044 - r * .0, r, '#fff6e0', .155, i)
        if S.art == 'voll': g = np.random.default_rng(360 + i); a += sum((dreh(spline([(.0, .0), (r * .42, .004), (r * .30, .014), (0, .018)], 2), 10, 'papier', '#fff6e0').t(x + np.cos(w) * r * 1.15, .046, z + np.sin(w) * r * 1.15) for w in g.uniform(0, TAU, 5)), M()); a += sum((raute(.010, .015, d=.006).r(-28, 0, 0).t(0, .044, R * .83).r(0, w, 0).t(x, 0, z) for w in np.arange(5) * 72 + 10), M())


# ------------------------------------------------------------------ Schloss: Buchpult, Kette, Rad, Spiegel
@modell('Zauberbuch', 'Buch des Winters', 'Schloss', 'RF_Zauberbuch', stufen=2, ao=0.30, note='Eine Seite blättert um, Kristall dreht sich über dem Buch, Flocken steigen')
def zauberbuch(a):
    n8 = lambda: je(voll=8, pc=8, q=8, qf=6) / max(S.q, 1e-6); K = lambda P, c, st='eisstein', g=0: dreh(P, n8(), st, c, g, hart=20, laengs=False)
    a += K([(0, 0), (.345, 0), (.345, .10), (.315, .125), (.285, .16), (.25, .175), (0, .175)], STEIN[3]) + K([(.245, .175), (.245, .235), (.205, .27)], DUNKEL_ST[1]) + K([(.205, .27), (.190, .95)], STEIN[1]) + K([(.190, .95), (.235, 1.00), (.285, 1.06), (.30, 1.075), (.30, 1.115), (0, 1.115)], DUNKEL_ST[1])
    if nah():
        for y, r in ((.112, .335), (.275, .212), (.955, .196), (1.095, .300)): a += dreh([(r - .01, y - .014), (r + .008, y - .014), (r + .014, y), (r + .008, y + .014), (r - .01, y + .014)], n8(), 'metall', GOLD, 1.0, hart=20, laengs=False)
        for i in range(8): w = (i + .5) * TAU / 8; q = np.cos(np.pi / 8); A = _dreh((np.cos(w), 0, np.sin(w))); a += (flocke(.055, .008, GOLD, b=.14) if i % 2 else raute(.022, .036)).mat(A).t(np.cos(w) * .198 * q, .62, np.sin(w) * .198 * q) if S.art in ('voll', 'pc') else M(); a += (leiste(.44, .010, .008, STEIN[3], 'eisstein', 0).r(0, 0, 90).t(-.045, 0, 0) + leiste(.44, .010, .008, STEIN[3], 'eisstein', 0).r(0, 0, 90).t(.045, 0, 0)).mat(A).t(np.cos(w) * .196 * q, .62, np.sin(w) * .196 * q) if S.art == 'voll' else M()
        a += schneelauf([(np.cos(w) * .315, .122, np.sin(w) * .315) for w in np.linspace(0, TAU, je(voll=26, pc=13, q=8))], .035, .035, 370, 1, .4, 0)
    a += quader(.80, .050, .60, 'metall', .014, 0, NAVY2, g=.3, tl=.12).t(0, 1.140, 0); a += quader(.70, .02, .50, 'eisstein', .006, 0, STEIN[3]).t(0, 1.172, 0) if nah() else M(); a += sum((quader(.05, .062, .05, 'metall', .008, 0, GOLD, g=1.0).t(sx * .385, 1.140, sz * .285) for sx in (-1, 1) for sz in (-1, 1)), M()) if S.art != 'qf' else M()
    if nah(): B, prof, w, tt = MM.offenes_buch(.74, .54, .085, NAVY, S.art != 'q'); y = 1.182; a += B.t(0, y, 0); regt(a, MM.buchseite(prof, w, tt).t(0, y, 0), (0, y + float(prof(0.0)), 0), blaettert(83, 2, (0, 0, 1)))
    else: a += quader(.74, .10, .54, 'papier', 0, 0, '#fffaf0').t(0, 1.23, 0)
    k = kristall(.075, .31, 6 if nah() else 4, 'aqua', '#b8fbff', .35).t(0, 1.695, 0); k = k + (rohr(rund_(je(voll=40, pc=18, q=10), .125, 1.695), .0055, 6, 'metall', GOLD, 1.0, geschlossen=True) + sum((kugel(.011, 8, 'metall', '#fff0b0', 1.0).t(np.cos(w) * .125, 1.695, np.sin(w) * .125) for w in np.arange(6) * TAU / 6), M()) if S.art in ('voll', 'pc') else M()); regt(a, k, (0, 1.695, 0), Motion('starr', spin=3, bob=.018, bob_c=4)); a.licht.append((0, 1.6, 0))
    if S.art in ('voll', 'pc'):
        for i in range(je(voll=4, pc=2)): x, z = ((-.20, .06), (.18, -.08), (.10, .16), (-.12, -.14))[i]; a.teil(flocke(.026, .004, '#e0ffff', 0, 'metall', 'aqua', b=.17).t(x, 1.32, z), (x, 1.32, z), funkelt(.42, 4 + i, ph=i * .27))


@modell('Kette', 'Frostkette', 'Schloss', 'RF_Kette', stufen=2, boden=False, ao=0.05, note='Pendelt; geschmiedete Glieder mit Reif und Zapfen')
def frostkette(a):
    n = je(voll=17, pc=17, q=17, qf=9); H = 3.15; l = H / (n - .32); t = np.linspace(0, TAU, je(voll=25, pc=11, q=7, qf=5)); d = l * .5 * 1.34 - .024; g = np.random.default_rng(380); m = M()
    G = np.c_[.088 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .75, d * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .85, 0 * t]
    for i in range(n):
        y = .03 - .024 - d - i * l; q = rohr(G, .024, je(voll=12, pc=6, q=4, qf=3) / max(S.q, 1e-6), 'metall', GOLD if i % 2 else EI2, 1.0 if i % 2 else .7, geschlossen=True)
        if S.art == 'voll': f = np.clip(rauschen(q.P + i, 14, 3, 2) + .75 * q.N[:, 1] - .15, 0, 1)[:, None]; q.C = q.C * (1 - f) + lin('#eaf6ff') * f; q = q + dreh([(.025, -.013), (.032, -.009), (.032, .009), (.025, .013)], 10, 'metall', '#fff0b0' if i % 2 else EI, .9).t(.088, 0, 0) + dreh([(.025, -.013), (.032, -.009), (.032, .009), (.025, .013)], 10, 'metall', '#fff0b0' if i % 2 else EI, .9).t(-.088, 0, 0)
        m = m + q.r(0, 90 * (i % 2) + g.uniform(-7, 7), 0).t(0, y, 0)
        if S.art in ('voll', 'pc') and i % 2 == 0: m = m + sum((zapfen(g.uniform(.04, .11), .010, int(g.integers(1e6)), 6).t(s * .07, y - d * .72, 0) for s in (-1, 1)[: 2 if i % 4 else 1]), M()) + (rundhaube(.028, .022, 382 + i, .004, .01, 10, 3).t(0, y + d + .012, 0) if S.art == 'voll' else M())
    regt(a, m, (0, 0, 0), pendelt(4.5, 3, (.3, 0, 1)))


@modell('Frostrad', 'Gefrorenes Wasserrad', 'Schloss', 'RF_Frostrad', stufen=2, ao=0.35, note='Dreht sich, Eis hängt an Schaufeln und Kranz')
def frostrad(a):
    n = je(voll=52, pc=28, q=16, qf=12) / max(S.q, 1e-6); W = M()
    for z in ((-.24, .24) if nah() else (0,)):
        b = .055 if nah() else .27; W = W + dreh([(1.40, z - b / 2), (1.62, z - b / 2), (1.62, z + b / 2), (1.40, z + b / 2), (1.40, z - b / 2)], n, 'eiche', HOLZ, hart=30, laengs=False)
        if nah(): s = np.sign(z); W = W + dreh([(1.455, z + s * .026), (1.455, z + s * .036), (1.565, z + s * .036), (1.565, z + s * .026)] if s > 0 else [(1.565, z + s * .026), (1.565, z + s * .036), (1.455, z + s * .036), (1.455, z + s * .026)], n, 'metall', GOLD, 1.0, laengs=False, hart=30)
    if S.art == 'voll':
        for z in (-.27, .27): W = W + sum((quader(.045, .008, .235, 'metall', .003, 2, EI2, g=.7).t(0, 0, 0).t(0, z + np.sign(z) * .004, 1.51).r(0, w, 0) for w in np.arange(12) * 30 + 15), M())
    W = W.r(90, 0, 0)
    for i in range(16 if S.art != 'qf' else 8):   # Schaufeln
        w = i * 360 / (16 if S.art != 'qf' else 8); s = quader(.30, .055, .62, 'eiche', .010, 2, [HOLZ_H, HOLZ_D, '#d8ac88'][i % 3], tl=.10).t(1.565, 0, 0) + (quader(.085, .075, .64, 'metall', .008, 2, EI2, g=.6).t(1.700, 0, 0) if S.art in ('voll', 'pc') and i % 2 == 0 else M())
        if S.art in ('voll', 'pc') and i % 3 != 1: s = s + rundhaube(.10, .055, 390 + i, .01, .03, 14, 3, oval=2.0, mat='atlas').t(1.60, .028, 0) + zapfenreihe((1.50, -.02, -.28), (1.50, -.02, .28), 7, (.05, .19), .016, 392 + i, mat='eis').r(0, 0, 0)
        W = W + s.r(0, 0, w)
    for i in range(12 if S.art != 'qf' else 6):
        w = i * 360 / (12 if S.art != 'qf' else 6) + 15; W = W + (holz((.20, 0, 0), (1.44, 0, 0), .095, .085, HOLZ if i % 2 else HOLZ_H, f=.014) + (quader(.09, .115, .10, 'metall', .010, 0, GOLD, g=1.0).t(1.36, 0, 0) if S.art in ('voll', 'pc') else M())).r(0, 0, w)
    N = dreh(spline([(0, -.33), (.10, -.33), (.17, -.29), (.27, -.20), (.29, -.12), (.29, .12), (.27, .20), (.17, .29), (.10, .335), (0, .335)], je(voll=3, pc=1, q=1), (5, 4)), je(voll=32, pc=16, q=9, qf=6) / max(S.q, 1e-6), 'metall', NAVY2, .35, hart=40)
    if nah(): N = N + sum((reifen(.288, y, .035, .012, GOLD, je(voll=32, pc=16, q=9) / S.q, 1.0) for y in (-.10, .10)), M())
    W = W + N.r(90, 0, 0) + (raute(.085, .125, d=.05).t(0, 0, .325) + (flocke(.20, .014, GOLD, b=.12).t(0, 0, .292) if S.art != 'q' else M()) if nah() else M()); g = np.random.default_rng(395)
    if S.art in ('voll', 'pc'):   # Eiskruste am Kranz
        for i in range(je(voll=20, pc=6)): w = g.uniform(0, TAU); r = g.uniform(1.42, 1.60); W = W + druse([(0, 0, g.uniform(.025, .05), g.uniform(.10, .22), g.uniform(-20, 20)), (.04, .02, .022, .10, 25)], 'eis', None, 396 + i).r(90, 0, 0).t(np.cos(w) * r, np.sin(w) * r, .27)
    k = 1.0; regt(a, W.t(0, 1.80, .10), (0, 1.80, .10), dreht(1, (0, 0, 1)))
    for s in (-1, 1):   # Bock dahinter
        a += holz((s * 1.86, .02, -.31), (s * .10, 1.86, -.31), .17, .12, HOLZ_D, f=.022); a += holz((s * 1.02, .06, -.33), (s * .92, .90, -.33), .10, .09, HOLZ) if nah() else M(); a += kiesel((.20, .10, .17), 420 + s, 11, *FELS, unten=.4).t(s * 1.79, .095, -.20); a += rundhaube(.17, .07, 422 + s, .01, .04, 18, 4).t(s * 1.79, .145, -.20) if nah() else M()
        a += schneelauf([(s * 1.66, .325, -.31), (s * .42, 1.62, -.31)], .055, .05, 424 + s) if nah() else M()
    a += holz((-1.12, .74, -.33), (1.12, .74, -.33), .12, .09, HOLZ); a += rohr([(0, 1.80, -.36), (0, 1.80, .0)], .085, 12, 'metall', EI2, .7); a += quader(.36, .30, .13, 'metall', .02, 0, EI2, g=.6).t(0, 1.80, -.30)
    if nah(): a += schneelauf([(-1.08, .80, -.33), (1.08, .80, -.33)], .045, .05, 428); a += rundhaube(.17, .07, 430, .02, .05, 18, 4, oval=.5).t(0, 1.945, -.30); a += zapfenreihe((-1.05, .68, -.30), (1.05, .68, -.30), 20, (.04, .24), .015, 431) if S.art != 'q' else M()


@modell('Eisspiegel', 'Eisspiegel', 'Schloss', 'RF_Eisspiegel', stufen=2, ao=0.35, note='Lichtschein wandert über das Spiegeleis, Flocken steigen auf', misch=1)
def eisspiegel(a):
    n8 = lambda: je(voll=8, pc=8, q=8, qf=5) / max(S.q, 1e-6); H0, H1, B = .32, 2.62, .555
    def eisfl(u, v): x = (u - .5) * 2 * B; y = H0 + (H1 - H0) * v; return np.stack([x, y + 0 * u, .085 + .004 * np.sin(x * 9 + y * 4)], -1)
    m = flaeche(eisfl, je(voll=60, pc=16, q=5, qf=1) / S.q, je(voll=120, pc=32, q=9, qf=2) / S.q, 'eis', None, beid=False, minu=1, minv=1, skal=.35); m.N = np.where((m.N[:, 2:3] < 0), -m.N, m.N); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); m.F = m.F if f[:, 2].sum() > 0 else m.F[:, ::-1]
    x, y = m.P[:, 0], m.P[:, 1]; rd = np.minimum(B - np.abs(x), np.minimum(y - H0, H1 - y)); fr = np.clip(1 - rd / (.16 + .12 * rauschen(m.P, 4, 5, 3) + .10 * np.abs(np.sin(x * 11) * np.sin(y * 9))), 0, 1); sp = np.clip(.5 + .5 * np.sin((x * .9 + y) * 2.4 + 1), 0, 1); m.C = np.clip(rampe(['#1f78b4', '#4fb4e0', '#b8ecfa', '#ffffff'], .18 + .30 * sp + .75 * fr + .14 * (y - H0) / (H1 - H0)), 0, 1); a += m.stoff('eis'); a += quader(1.22, 2.42, .15, 'eisstein', .02, 1, DUNKEL_ST[2], tl=.4).t(0, 1.47, .002)
    # Rahmen: Stein, Gold, Rankenwerk aus Reif
    for s in (-1, 1): a += quader(.105, 2.40, .22, 'metall', .022, 1, NAVY2, g=.35, tl=.2).t(s * .575, 1.47, .02); a += quader(.030, 2.32, .035, 'metall', .008, 1, GOLD, g=1.0, tl=.3).t(s * .515, 1.47, .115) if nah() else M()
    a += quader(1.26, .14, .25, 'metall', .025, 0, NAVY2, g=.35, tl=.2).t(0, 2.66, .02); a += quader(1.34, .20, .30, 'eisstein', .03, 0, STEIN[1], tl=.2).t(0, .20, .02); a += quader(1.10, .035, .040, 'metall', .008, 0, GOLD, g=1.0, tl=.3).t(0, .335, .115) + quader(1.10, .035, .040, 'metall', .008, 0, GOLD, g=1.0, tl=.3).t(0, 2.575, .115) if nah() else M()
    G = np.vstack([spline([(-.60, 2.73), (-.48, 2.75), (-.36, 2.86), (-.22, 2.90), (-.14, 3.02)], je(voll=5, pc=2, q=1)), spline([(.14, 3.02), (.22, 2.90), (.36, 2.86), (.48, 2.75), (.60, 2.73)], je(voll=5, pc=2, q=1))]); a += platte(G[::-1], .12, .016 if S.art == 'voll' else 0, 'eisstein', STEIN[3]).t(0, 0, -.04); a += juwel(.115, .185, 'aqua', CYAN, .055).t(0, 2.945, .085)
    for s in (-1, 1):   # Säulen
        K = lambda P, c, st='eisstein', g=0: dreh(P, n8(), st, c, g, hart=20, laengs=False).t(s * .725, 0, .02); a += K([(0, 0), (.125, 0), (.125, .10), (.105, .13), (.085, .17)], STEIN[3]) + K([(.082, .17), (.072, 1.78)], STEIN[1]) + K([(.072, 1.78), (.105, 1.85), (.115, 1.87), (.115, 1.92), (0, 1.92)], NAVY2, 'metall', .35) + K([(.075, 1.92), (.060, 1.98), (.012, 2.26), (0, 2.27)], NAVY, 'metall', .3)
        if nah(): a += sum((dreh([(r - .01, y - .014), (r + .007, y - .014), (r + .012, y), (r + .007, y + .014), (r - .01, y + .014)], n8(), 'metall', GOLD, 1.0, hart=20, laengs=False).t(s * .725, 0, .02) for y, r in ((.172, .085), (.95, .079), (1.785, .075), (1.93, .078))), M()); a += dreh(spline([(0, 2.36), (.010, 2.32), (.022, 2.285), (.012, 2.25)], 2), 10, 'metall', GOLD, 1.0).t(s * .725, 0, .02); a += rundhaube(.105, .05, 440 + s, .02, .04, 16, 3).t(s * .725, 1.915, .02) if False else M(); a += schneelauf([(s * .725 + np.cos(w) * .108, .125, .02 + np.sin(w) * .108) for w in np.linspace(0, TAU, je(voll=17, pc=9, q=6))], .026, .028, 442 + s, 1, .4, 0)
        if S.art in ('voll', 'pc'):
            for y in (.70, 1.30, 1.90, 2.40): a += raute(.024, .040, d=.014).t(s * .575, y, .130)
            for j in range(je(voll=9, pc=3)): y = .45 + 2.05 * j / je(voll=9, pc=3); a += flocke(.05 + .02 * (j % 2), .006, '#f4fcff', .2, b=.13).r(0, 0, 13 * j).t(s * (.47 - .04 * (j % 2)), y, .092)
    a += auflage(lambda A, B_: (np.stack([A * .60, np.interp(np.abs(A * .60), [.14, .22, .36, .48, .60], [3.02, 2.90, 2.86, 2.75, 2.73]), .02 + B_ * .11], -1), np.stack([A * .45, 0 * A + .9, 0 * A], -1)), .070, 30, 10, 445) if False else schneelauf([(-.60, 2.735, .02), (-.44, 2.775, .02), (-.30, 2.885, .02), (-.17, 2.95, .02)], .075, .055, 445) + schneelauf([(.17, 2.95, .02), (.30, 2.885, .02), (.44, 2.775, .02), (.60, 2.735, .02)], .075, .055, 446)
    if nah(): a += zapfenreihe((-.56, 2.60, .13), (.56, 2.60, .13), 17, (.03, .20), .013, 447) if S.art != 'q' else M(); a += schneelauf([(-.60, .30, .12), (.60, .30, .12)], .045, .045, 448); a += druse([(-.50, 0, .045, .30, -10), (-.38, .03, .030, .19, 10), (.46, .02, .040, .26, 12), (.56, .04, .026, .15, 14)], 'eis', None, 449).t(0, .0, .22)
    s_ = platte(np.array([[-.115, -.62], [-.045, -.62], [.115, .62], [.045, .62]]), .004, 0, 'weiss', '#d8f8ff', unten=False).stoff('aqua') + platte(np.array([[-.005, -.52], [.015, -.52], [.150, .50], [.130, .50]]), .004, 0, 'weiss', '#d8f8ff', unten=False).stoff('aqua'); regt(a, s_.t(0, 1.45, .094), (0, 1.45, .094), Motion('schimmern', bob=.40, bob_c=2, slide=.30)) if nah() else M()
    if S.art in ('voll', 'pc'):
        for i in range(3): p = ((-.30, .18, 1)[i] if i < 2 else .02, (.9, 1.3, 1.8)[i], .15); a.teil(flocke(.036, .005, '#f0ffff', 0, 'metall', 'aqua', b=.16).t(*p), p, funkelt(.6, 3 + i, ph=i * .33))
