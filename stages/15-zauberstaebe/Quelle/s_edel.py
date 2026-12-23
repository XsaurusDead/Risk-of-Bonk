"""Drachenhorn, Gold, Sternenholz und die Stäbe aus Metall und Licht."""
from stabteile import *
from s_holz import aus, ri, kralle


def flammenherz(a, kn, y, r, c, n=5, h=.30, seed=1):
    """Flammenkranz um einen Kern."""
    a.teil(sum(flammen(ri(i * TAU / n, r, y), ri(i * TAU / n, .25, 1), h * (1 - .22 * (i % 2)), r * 1.5, c, 2, 0, seed + i) for i in range(n)), kn)


@stab('Drachenhorn', 'Drachenhorn', '#ff8a20', note='Gewundenes Horn mit Glutrissen, gehalten von einer Drachenklaue. Die fünf Finger lassen den Feuerstein los, sobald ein Zauber einrastet, und Flammen schlagen heraus.')
def _(a):
    HO, H2 = '#2a1412', '#7a2a1c'; pr = [(.100, -.62), (.114, -.44), (.128, -.20), (.120, .06), (.100, .26), (.092, .36)]; R = rad(pr); g = schaft(pr, 'schuppe', '#6a1c16', 44, g=.35); a += gl(g, .45)
    a += gl(dreh(spline([(.100, -.60), (.124, -.625), (.122, -.665), (.086, -.705), (0, -.715)][::-1], je(voll=4, pc=3, q=1)), 32, 'horn', '#3a1c18', hart=70), .5) + auge_stein((0, -.700, 0), (0, -1, 0), .050, ('#d83a04', '#ffc850'), GO, 10) + sum(gl(dorn(kurve([ri(w, .105, -.60), ri(w, .150, -.63), ri(w, .150, -.70)]), .022, .0015, 9, 'horn', ('#3a1814', '#e8b890'), 3, seed=int(w * 9), rille=.06), .4) for w in np.arange(5) * TAU / 5)
    # Schuppenreihen am Griff
    for j in range(je(voll=7, pc=7, q=0)):
        y = -.40 + j * .105; n = 12
        for i in range(n): w = (i + .5 * (j % 2)) * TAU / n; s = platte([(-.030, .02), (0, -.012), (.030, .02), (.024, .075), (0, .105), (-.024, .075)], .012, .003, 'schuppe', ['#8a2418', '#6a1a14', '#a03420'][(i * 7 + j * 3) % 3], woelb=.010, unten=False); a += gl(s.r(-7, 0, 0).t(0, y, R(y + .05) - .002).r(0, np.degrees(w), 0), .5)
    a += ringe(-.455, .116, .018, .024, SCH, art='stufe') + ringe(.335, .100, .020, .026, SCH, art='stufe') + sum(me(dorn([ri(w, .10, .335), ri(w, .150, .345), ri(w, .175, .385)], .020, .002, 8, 'eisen', ('#4a4456', '#c8c0d0'), 3, rille=0), '#ffffff') for w in np.arange(6) * TAU / 6)
    # Horn: gedreht, geriffelt, mit Glutrissen
    y = np.linspace(.32, 2.00, 15); P = np.stack([.020 * np.sin(y * 3.4), y, .020 * np.cos(y * 3.4)], 1); P[0, [0, 2]] = 0; P[-1, [0, 2]] = 0
    m = stamm(P, np.interp(y, [.32, .9, 1.6, 2.0], [.092, .080, .062, .056]), 30, 'horn', '#ffffff', rille=0, seed=2, seg=je(voll=9, pc=7, q=2), dunkel=1.0, mat='atlas'); d = m.P * [1, 0, 1]; w = np.arctan2(m.P[:, 2], m.P[:, 0]); rf = 1 + .10 * np.sin(m.P[:, 1] * 46 + w * 2) * (S.art != 'q') + .07 * np.cos(3 * w - m.P[:, 1] * 5); m.P = m.P * np.stack([rf, np.ones_like(rf), rf], 1); from bau import normalen; m.N = normalen(m.P, m.F, m.N); m.C = m.C / m.C.mean() * misch(HO, H2, np.clip((m.P[:, 1] - .4) / 1.6, 0, 1)) * (1.15 + .5 * np.sin(m.P[:, 1] * 46 + w * 2))[:, None] ; m.C = np.clip(m.C, 0, 1.2); a += gl(m, .42)
    for i in range(6): y0 = .50 + i * .24; w0 = i * 2.2; a += adern(m, [(np.cos(w0 + t * .9) * .05, y0 + t * .20 + .02 * np.sin(t * 9 + i), np.sin(w0 + t * .9) * .05) for t in np.linspace(0, 1, 6)], ri(w0 + .45), .0085, '#ff6a14', tol=.03)
    # Dornenkamm, stellt sich auf
    for i in range(6):
        y0 = .62 + i * .225; w = i * 1.05 + .5; p = ri(w, .055, y0); k = a.kn(f'Dorn{i}', p, auf=dict(r=[(aus(w), 26)]), ruhe=dict(r=[(aus(w), 2, 2, i * .15)]), stoss=dict(r=[(aus(w), 18)]), von=.1 * i); a.teil(gl(dorn(kurve([p, p + ri(w, .055, .035), p + ri(w, .085, .110)]), .026, .002, 11, 'horn', ('#3a1814', '#e8b890'), 4, seed=i, rille=.06), .4), k)
    # Klaue: Handballen und fünf Finger mit zwei Gliedern und Kralle
    a += gl(dreh(spline([(.056, 1.94), (.082, 1.99), (.100, 2.05), (.092, 2.10), (.050, 2.12), (0, 2.12)], je(voll=5, pc=3, q=1)), 32, 'schuppe', '#7a2018', mod=lambda w, y: 1 + .08 * np.cos(5 * w + .4)), .45) + ringe(1.945, .058, .014, .018, GO, art='kordel')
    for i in range(5):
        w = i * TAU / 5 + .08; A, B, C, E = ri(w, .082, 2.05), ri(w, .160, 2.15), ri(w, .152, 2.29), ri(w, .070, 2.43); k0 = a.kn(f'Finger{i}a', A, auf=dict(r=[(aus(w), 20)]), ruhe=dict(r=[(aus(w), 2, 2, i * .2)]), stoss=dict(r=[(aus(w), 16)]), von=.08 * i); k1 = a.kn(f'Finger{i}b', B, k0, auf=dict(r=[(aus(w), 16)]), ruhe=dict(r=[(aus(w), 2, 3, i * .2)]), stoss=dict(r=[(aus(w), 14)]), von=.1 + .08 * i); k2 = a.kn(f'Finger{i}c', C, k1, auf=dict(r=[(aus(w), 30)]), ruhe=dict(r=[(aus(w), 3, 3, .3 + i * .2)]), stoss=dict(r=[(aus(w), 22)]), von=.2 + .08 * i)
        a.teil(gl(setz(kugel(.042, 16, 'schuppe', '#8a2a1c').s_(.9, 1.1, .9), B, B - A), .45), k1); a.entlang(gl(rohr(kurve([A, B, C]), lambda t: .034 - .009 * t + .006 * np.cos(t * TAU * 2), je(voll=16, pc=13, q=6) / S.q, 'schuppe', '#8a2a1c'), .45), [k0, k1], .4); a.teil(gl(setz(kugel(.031, 14, 'schuppe', '#9a3420'), C, C - B), .45), k2)
        a.teil(gl(dorn(kurve([C, C + ri(w, -.018, .060), E, E + ri(w, -.020, .045)]), .029, .0015, 12, 'horn', ('#1c1010', '#d8a070'), 4, seed=i, rille=.04), .55), k2)
        a.teil(sum(gl(platte([(-.020, 0), (.020, 0), (.012, .03), (0, .045), (-.012, .03)], .008, .002, 'schuppe', '#b04428', woelb=.008, unten=False), .5).r(-20 + 10 * q, 90 - np.degrees(w), 0).t(*(A + (B - A) * (.25 + .35 * q) + ri(w, .030, -.012))) for q in range(2)), k0)
    a.kn('Glut', (0, 2.26, 0), auf=dict(t=(0, .025, 0), s0=1, s=1.10), ruhe=dict(s=[(.03, 3, 0)], t=[((0, .005, 0), 2, 0)]), dreh=((0, 1, 0), .05, .5, 1.4, 3), stoss=dict(s=1.3)); a.teil(facetten([(0, 2.10, 0), (.070, 2.17, 0), (.098, 2.25, 1), (.074, 2.35, 2), (.030, 2.44, 3), (0, 2.51, 3)], 7, '#ff5a10', '#ffd860', 'lava', seed=4) + schein((0, 2.28, 0), .22, '#ff6a10', (0, 0, 1)) + schein((0, 2.28, 0), .22, '#ff6a10', (1, 0, 0)), 'Glut')
    a.kn('Feuer', (0, 2.18, 0), auf=dict(s0=.42, s=1.15), ruhe=dict(s=[(.10, 5, 0)]), dreh=((0, 1, 0), -.04, -.2, -.5, -1), stoss=dict(s=(1.3, 1.7, 1.3))); flammenherz(a, 'Feuer', 2.16, .075, '#ff7a1c', 6, .36, 3)


@stab('Gold', 'Goldener Zauberstab', '#fff2c0', note='Massives Gold mit gravierten Ranken und Edelsteinen. In der Krone laufen drei ineinander liegende Reife wie eine Himmelskugel um ein weißes Licht.')
def _(a):
    pr = [(.104, -.60), (.116, -.46), (.120, -.30), (.114, -.10), (.112, .10), (.104, .26), (.096, .34)]; R = rad(pr); a += me(schaft(pr, 'metall', GO, 48, mod=lambda w, y: 1 + .035 * np.abs(np.cos(8 * w + y * 5)) * np.clip((y + .42) * 9, 0, 1) * np.clip((.22 - y) * 9, 0, 1)), GO)
    a += zierband(-.55, -.45, .118, .118, '#ffdf98') + zierband(.215, .325, .112, .102, '#ffdf98') + knauf(-.55, .110, GO, stein=('#c8c0a0', '#ffffff')) + ringe(-.10, .118, .012, .016, '#ffdf98', art='perl')
    st = [('#c00828', '#ff4060'), ('#0830d0', '#4a88ff'), ('#008a38', '#30e880')]
    for i in range(6): w = i * TAU / 6; a += auge_stein(ri(w, .110, .270), ri(w), .021, st[i % 3], n=8, seed=i)
    prs = [(.090, .34), (.066, .42), (.062, .60), (.060, .90), (.056, 1.30), (.050, 1.70), (.054, 1.90), (.072, 1.97)]; RS = rad(prs); a += me(schaft(prs, 'metall', GO, 40, mod=lambda w, y: 1 + .10 * np.cos(4 * w + y * 11) * np.clip((y - .50) * 5, 0, 1) * np.clip((1.78 - y) * 6, 0, 1)), GO)
    for i, y in enumerate([.46, .88, 1.30, 1.72]): a += zierband(y - .045, y + .045, RS(y) + .010, None, '#ffdf98', rand=.010, wdh=1) + sum(auge_stein(ri(w, RS(y) + .012, y), ri(w), .016, st[(i + j) % 3], n=8, seed=i * 4 + j) for j, w in enumerate(np.arange(4) * TAU / 4 + i * .4))
    # Lorbeer am Hals, breitet sich aus
    for i in range(10):
        w = i * TAU / 10; o = i % 2; k = a.kn(f'Lorbeer{i}', ri(w, .058, 1.90), auf=dict(r=[(aus(w), 30 if o else 14)]), ruhe=dict(r=[(aus(w), 2, 2, o * .5)]), stoss=dict(r=[(aus(w), 16)]), von=.2 * o); l = .24 if o else .29
        P = [ri(w, .056 + .055 * np.sin(t * 2.2) + (.035 * t if o else 0), 1.90 + l * t) for t in np.linspace(0, 1, 5)]; m = me(rohr(kurve(P), lambda t: .0055 * (1 - .6 * t), 6, 'metall', GO), GO)
        for j in range(1, 5):
            for q in ((1, -1) if j < 4 else (0,)): p = A3(P[j]) * .5 + A3(P[j - 1]) * .5 if q else A3(P[4]) * .98 + A3(P[3]) * .02; s = norm(np.cross(UP, ri(w))) * q; m = m + me(beidseits(blaetter(p[None], norm(A3(0, 1, 0) + s * .75 + ri(w) * .25)[None], ri(w)[None], .085, .034, lin('#ffd878')[None], 'oval', je(voll=4, pc=3, q=1), 'metall', 'atlas', weich=.4, falz=.18, haeng=.15), .003), '#ffd878')
        a.teil(m, k)
    a += me(dreh(spline([(.070, 1.97), (.086, 2.0), (.060, 2.04), (.030, 2.07), (.026, 2.10), (0, 2.12)], je(voll=5, pc=3, q=1)), 32, 'metall', GO), GO) + ringe(1.985, .080, .010, .012, '#ffdf98', art='perl')
    # Himmelskugel: drei Reife ineinander, Mitte y = 2.32
    def reifen(r, b, n=3):
        m = me(torus(r, b, 52, 8, stoff='metall', c=GO), GO); m = me(reif(r, profil(b * 1.0, b * 2.0, .3), 52, 'metall', GO), GO)
        return m + sum((me(kugel(b * 1.8, 10, 'metall', '#ffdf98'), '#ffdf98') if i % 2 else brillant(b * 2.0, 8, st[(i // 2) % 3], i).r(0, 0, -90)).t(r + b * .7, 0, 0).r(0, i * 360 / (n * 2), 0) for i in range(n * 2)) + (sum(rune(q, b * 2.6, b * .32, '#fff0b0').t(0, 0, r + b * 1.0).r(0, (i + .5) * 60, 0) for i, q in enumerate(['gamma', 'raute', 'sigma', 'omega', 'pfeil', 'stufe'])) if S.art != 'q' else M())
    a.kn('Achse', (0, 2.31, 0), auf=dict(t=(0, .012, 0)), stoss=dict(s=1.12)); a.kn('Reif1', (0, 2.31, 0), 'Achse', dreh=((1, .35, 0), .07, .5, 1.2, 2.5)); a.teil(reifen(.215, .0100).r(90, 0, 0).t(0, 2.31, 0), 'Reif1')
    a.kn('Reif2', (0, 2.31, 0), 'Reif1', dreh=((0, 1, .4), -.09, -.6, -1.5, -3)); a.teil(reifen(.172, .0085).t(0, 2.31, 0), 'Reif2'); a.kn('Reif3', (0, 2.31, 0), 'Reif2', dreh=((0, .3, 1), .12, .8, 1.9, 3.5)); a.teil(reifen(.132, .0072).r(0, 0, 90).t(0, 2.31, 0), 'Reif3')
    a.kn('Licht', (0, 2.31, 0), auf=dict(s0=.92, s=1.18), ruhe=dict(s=[(.03, 3, 0)]), dreh=((.2, 1, 0), .08, .5, 1.2, 3), stoss=dict(s=1.35)); a.teil(facetten([(0, -.092, 0), (.052, -.062, 0), (.084, 0, 1), (.052, .062, 2), (0, .092, 2)], 9, '#ff9c10', '#ffe898', seed=3).t(0, 2.31, 0) + schein((0, 2.31, 0), .24, '#ffd880', (0, 0, 1)) + schein((0, 2.31, 0), .24, '#ffd880', (1, 0, 0)), 'Licht')
    # Pol mit Stern
    a.kn('Pol', (0, 2.525, 0), 'Achse', dreh=((0, 1, 0), .08, .4, 1, 2)); a.teil(sum(me(stern(.046, .010, 4, '#ffdf98'), '#ffdf98').t(0, 0, -.005).r(0, q, 0) for q in (0, 90, 180, 270)).t(0, 2.505, 0), 'Pol')


@stab('Sternenholz', 'Sternenholz', '#d8e8ff', note='Nachtblaues Holz mit Sternbildern aus Silberdraht. Um den achtstrahligen Stern kreisen Planeten auf zwei Bahnen und ein Komet; geladen entfaltet sich der Stern.')
def _(a):
    NA, N2 = '#1c2a6a', '#3a4a9a'; pr = [(.100, -.62), (.112, -.46), (.124, -.24), (.116, .02), (.102, .24), (.092, .34), (.074, .56), (.070, .90), (.064, 1.35), (.058, 1.75), (.064, 1.94)]; R = rad(pr); a += gl(schaft(pr, 'eiche', NA, 44, mod=lambda w, y: 1 + .022 * np.cos(6 * w + y * 3) * np.clip((y - .5) * 6, 0, 1)), .55)
    a += wickel(-.34, .14, R, .060, .012, 'samt', '#2a2a6a', naht='#c8d8f8') + zierband(-.50, -.40, .118, .120, SI) + zierband(.200, .300, .110, .102, SI) + knauf(-.55, .106, SI, stein=('#3a60c0', '#e8f4ff'))
    # Sternbilder: Sterne und Drähte auf dem Schaft
    g = np.random.default_rng(12); bilder_ = [(.62, .3, [(0, 0), (.10, .22), (.02, .5), (.16, .72), (-.10, .80)]), (.95, 2.4, [(0, 0), (.14, .16), (.28, .10), (.20, .36), (.36, .52), (.10, .60)]), (1.32, 4.4, [(0, 0), (.16, .10), (.10, .34), (.26, .46), (.20, .70)]), (.70, 4.2, [(0, 0), (-.18, .2), (-.10, .44), (.08, .52)]), (1.40, 1.2, [(0, 0), (.2, .2), (.0, .36), (.2, .52), (.04, .7)])]
    for y0, w0, L in bilder_:
        P = [ri(w0 + u * 4.2, R(y0 + v * .5) + .002, y0 + v * .5) for u, v in L]
        for i in range(len(P) - 1): q = np.linspace(0, 1, 6); a += rohr([ri(w0 + (L[i][0] + (L[i + 1][0] - L[i][0]) * t) * 4.2, R(y0 + (L[i][1] + (L[i + 1][1] - L[i][1]) * t) * .5) + .001, y0 + (L[i][1] + (L[i + 1][1] - L[i][1]) * t) * .5) for t in q], .0030, 5, 'weiss', '#90b8ff').stoff('leucht')
        for i, p in enumerate(P): w = np.arctan2(p[2], p[0]); a += (platte(stern2d(4, .006, .020 + .006 * (i % 2)), .006, 0, 'weiss', '#e8f2ff', woelb=.004, unten=False).stoff('leucht')).r(0, 90 - np.degrees(w), 0).t(*p)
    a += ringe(.56, .076, .010, .014, SI, art='kordel') + ringe(1.22, .066, .009, .012, SI) + ringe(1.90, .062, .012, .016, SI, art='perl')
    # Mondkelch mit vier Sicheln
    a += me(dreh(spline([(.060, 1.92), (.084, 1.97), (.092, 2.02), (.060, 2.05), (0, 2.05)], je(voll=5, pc=3, q=1)), 32, 'metall', SI), SI)
    for i in range(4): w = i * TAU / 4 + .4; k = a.kn(f'Sichel{i}', ri(w, .080, 2.02), auf=dict(r=[(aus(w), 24)]), ruhe=dict(r=[(aus(w), 1.6, 2, i * .25)]), stoss=dict(r=[(aus(w), 18)]), von=.1 * i); a.teil(kralle(w, .078, 2.01, .165, 2.34, .098, .020, SI, haken=.012, yb=2.17) + auge_stein(ri(w, .176, 2.17), ri(w), .013, ('#3a60c0', '#e8f4ff'), SI, 8, i) + rohr(kurve([ri(w, .150, 2.10), ri(w + .16, .178, 2.14), ri(w + .20, .190, 2.20), ri(w + .08, .186, 2.22)]), lambda t: .006 * (1 - .6 * t), 6, 'metall', SI, 1.0), k)
    # Achtstrahliger Stern: vier lange, vier kurze Strahlen, klappen auf
    a.kn('Stern', (0, 2.29, 0), auf=dict(t=(0, .025, 0)), ruhe=dict(t=[((0, .008, 0), 2, 0)]), dreh=((0, 1, 0), .06, .4, 1.1, 3), stoss=dict(s=1.25)); a.teil(facetten([(0, -.060, 0), (.050, -.025, 0), (.050, .025, 1), (0, .060, 1)], 8, '#6a90f0', '#e8f4ff', seed=2).t(0, 2.29, 0) + tropfenstein(.030, .26, 4, ('#5a80f0', '#ffffff'), 1).t(0, 2.41, 0) + tropfenstein(.028, .20, 4, ('#5a80f0', '#ffffff'), 2).t(0, 2.18, 0), 'Stern')
    for i in range(8):
        w = i * TAU / 8; el = 0 if i % 2 == 0 else (38 if i % 4 == 1 else -38); d = norm(ri(w, np.cos(np.radians(el)), np.sin(np.radians(el)))); k = a.kn(f'Strahl{i}', A3(0, 2.29, 0) + d * .03, 'Stern', auf=dict(t=d * .035, s0=.72, s=1.22), ruhe=dict(s=[(.05, 3, i / 8)]), stoss=dict(t=d * .05)); a.teil(setz(tropfenstein(.019, .15 if i % 2 == 0 else .12, 4, ('#5a80f0', '#ffffff'), i + 5), A3(0, 2.29, 0) + d * .095, d), k)
    a.teil(schein((0, 2.30, 0), .21, '#8ab0ff', (0, 0, 1)) + schein((0, 2.30, 0), .21, '#8ab0ff', (1, 0, 0)), 'Stern')
    # Bahnen mit Planeten
    for j, (r, ne, u) in enumerate([(.225, 16, (.06, .35, .8, 2)), (.275, -24, (-.045, -.28, -.6, -1.5))]):
        k0 = a.kn(f'Neige{j}', (0, 2.25, 0), auf=dict(t=(0, .03, 0), s0=.84, s=1.02), ruhe=dict(r=[((1, 0, 0), 6, 2, j * .5), ((0, 0, 1), 6, 2, .25 + j * .5)])); k = a.kn(f'Bahn{j}', (0, 2.25, 0), k0, dreh=((np.sin(np.radians(-ne)), np.cos(np.radians(-ne)), 0), *u)); m = me(torus(r, .0042, 56, 6, stoff='metall', c=SI), SI)
        for q, (w, rr, c) in enumerate([[(0, .024, '#e8a058'), (2.2, .016, '#58c8e8'), (4.1, .019, '#c878e8')], [(.8, .021, '#58a0f0'), (3.6, .026, '#f0d080')]][j]):
            pl = gl(kugel(rr, 18, 'stein', c), .5); m = m + (pl + (me(reif(rr * 1.7, [(-rr * .35, -.0015), (rr * .35, -.0015), (rr * .35, .0015), (-rr * .35, .0015)], 24, 'metall', '#fff0c8'), '#fff0c8').r(24, 0, 0) if q == j else M())).t(*ri(w, r))
        a.teil(m.r(0, 0, ne).t(0, 2.25, 0), k)
    a.kn('Komet', (0, 2.30, 0), auf=dict(s0=.70, s=1.05), dreh=((.3, 1, .2), .16, .9, 1.8, 4)); q = np.linspace(-1.9, 0, je(voll=14, pc=10, q=6)); ax = norm(A3(.3, 1, .2)); u = norm(np.cross(ax, [1, 0, 0])); v = np.cross(ax, u); PP = np.array([A3(0, 2.30, 0) + (u * np.cos(t) + v * np.sin(t)) * .19 for t in q]); a.teil(lichtband(PP[::-1], lambda t: .050 * (1 - t) + .004, '#a8c8ff', BAND, ax) + setz(tropfenstein(.016, .06, 5, ('#8ab0ff', '#ffffff'), 3), PP[-1], PP[-1] - PP[-2]), 'Komet')
