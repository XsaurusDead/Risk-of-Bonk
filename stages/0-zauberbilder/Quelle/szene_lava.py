"""Zwei Feuerbilder: der ausbrechende Aschenberg und der schlafende Drache auf seinem Hort."""
from dinge import *
from szene_schloss import drache


def baue_vulkan():
    s = Szene('Vulkan', 'Zorn des Aschenbergs', 1.3, .95, 1.5, sonne=[.10, .30, .90], licht='#ff9a58', schatten='#3a1c30', himmel='#c0482a', nebel='#5a1e1c', dunst=.42, rand=.9, art=2, hell=1.08); q = np.random.default_rng(3)
    himmel(s, [(-.6, '#c84818'), (-.05, '#f07a28'), (.14, '#a83424'), (.38, '#4a1a2c'), (1.0, '#170c1c')])
    # Vulkan mit Lavarinnen
    X, Z, H = .04, -1.02, .47; Y0 = -.34; ri = [(-.35, .0), (.55, .3), (1.55, .6), (2.35, .9)]
    def rinne(a, v): return sum(np.exp(-((np.angle(np.exp(1j * (a - (w + .22 * np.sin(v * 7 + p * 9))))) ) / (.050 + .05 * v)) ** 2) for w, p in ((.95, 0), (1.75, .4), (2.45, .8), (1.32, .6)))
    def berg(u, v): a = -.35 + u * (np.pi + .7); r = .085 + .46 * v ** 1.55 + .012 * np.sin(a * 5 + v * 9); y = H * (1 - v) ** 1.25 - .02 * (v < .04); P = np.stack([np.cos(a) * r * 1.12, y, np.sin(a) * r], -1); ru = .055 * v ** .5 * (knitter(P * [1, .35, 1], 8, 5) - .4) + .014 * rausch(P, 34, 3, 2) - .020 * np.clip(rinne(a, v), 0, 1); n = np.stack([np.cos(a), .5 + 0 * a, np.sin(a)], -1); return P + n * ru[..., None] + V(X, Y0, Z)
    def bf(P, N): c = mix('#2a1a24', '#6a4644', stufe(rausch(P * [1, 2, 1], 13, 3, 3) + .4 * N[:, 1], -.7, .8)); return mix(c, '#d84a1a', np.exp(-(Y0 + H - P[:, 1]) / .05) * .7)
    s.dazu(land(berg, 150, 80, bf, (0, .4, .9)), w=1.6)
    for w, p, b in ((.95, 0, 1), (1.75, .4, 1.2), (2.45, .8, .9), (1.32, .6, .7)):
        def fl(u, v): a = w + .22 * np.sin(v * 7 + p * 9) + (u - .5) * (.115 + .12 * v) * b; r = .085 + .46 * v ** 1.55; Pp = berg((a + .35) / (np.pi + .7), v); n = np.stack([np.cos(a), .5 + 0 * a, np.sin(a)], -1); return Pp + n * (.010 + .012 * np.sin(u * np.pi))[..., None]
        s.dazu(land(fl, 6, 60, lambda P, N: mix('#ff6a14', '#ffd050', stufe(P[:, 1], Y0, Y0 + H)), (0, .4, .9)), art=FLUSS, g=1.0, w=1.3)
    s.dazu(gitter(lambda u, v: np.stack([X + np.cos(u * TAU) * .094 * v * 1.12, Y0 + H - .012 + .02 * (1 - v), Z + np.sin(u * TAU) * .094 * v], -1), 26, 3, '#ffb030', um=True), art=GLUT, p=.3, q=.7)
    for i, (r_, c) in enumerate(((.10, '#ff8a28'), (.15, '#d8501c'), (.21, '#9a3020'))): s.dazu(gitter(lambda u, v, r_=r_: np.stack([X + np.cos(u * np.pi) * r_ * v * 1.3, Y0 + H + np.sin(u * np.pi) * r_ * v * 1.2 - .01, Z - .12 - i * .02 + 0 * u], -1), 24, 2, c), art=GLUT, p=.2, q=.5)
    # Ausbruch: Funken, Lavabrocken auf Wurfbahnen, Aschewolke
    funken(s, X, Y0 + H, Z, 46, '#ffc040', .0058, .55, saat=1); funken(s, X, Y0 + H, Z + .02, 26, '#ff7a28', .0085, .42, saat=2)
    for i in range(3):
        d = 5.5 + i * 1.3; w = [-.42, .30, .52][i]; K_ = [[0, 0, 0, 0, 0, 0, 0, 0]] + [[.05 + 1.7 * t, w * t, 1.35 * t - 1.55 * t * t, .30 * t, 6 * t, 0, 5 * t, 1] for t in np.linspace(0, 1, 9)] + [[1.85, w * 1.02, -.25, .3, 0, 0, 0, 0], [d, w, -.25, .3, 0, 0, 0, 0]]; T = s.teil(f'Bombe{i}', (X, Y0 + H, Z), [('k', d, i * .31, 0, K_)]); s.dazu(faerbe(fels(.020 + .005 * i, i, '#ff8a28', ziel=500), lambda P, N, C: mix('#5a1c10', '#ffb038', stufe(rausch(P, 90, i), -.1, .5))).t(X, Y0 + H, Z), T, GLUT, .3, .5, w=1.6)
    key = s.teil('Asche', (0, 0, 0), [('k', 1, 0, 0, [[0, X, Y0 + H + .01, Z - .03, 0, 0, 0, 2.0]])])
    for i in range(13): m = Ton(.016).ei((0, 0, 0), .040); [m.ei(q.normal(size=3) * .026, q.uniform(.022, .036)) for _ in range(7)]; k = m.netz(.0075, 1100); k = faerbe(k, lambda P, N, C: mix('#ff7a30', '#3a2632', stufe(N[:, 1] + .3, -.6, .5)) if i % 1 == 0 else C); s.dazu(k, key, RAUCH, (i + .5) / 13, .38, w=1.6)
    # Lavasee, Schollen, Basaltsäulen, Ruine
    WY = -.352; s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 1.5, WY + .004 * np.sin(u * 50 + v * 14), -1.1 + 1.06 * v], -1), 40, 30, '#ff8420'), art=FLUSS, g=1.0, w=.8)
    for i in range(24):
        x, z = q.uniform(-.85, .85), q.uniform(-.80, -.14); r_ = q.uniform(.025, .075); n = 7; a = np.sort(q.uniform(0, TAU, n)); Q = np.stack([np.cos(a) * r_, np.sin(a) * r_ * .7], 1)
        if abs(x) < .16 and z > -.35: continue
        T = 0; m = platte(Q, .016, .005, c='#3a2228').r(-90, 0, 0); s.dazu(faerbe(m, lambda P, N, C: mix(C, '#ff6a1c', stufe(.010 - P[:, 1], 0, .012) * .8)).t(x, WY + .002, z), T, w=.8)
    # Ufer vorn: schroffer Basalt, am Lavarand glühend
    X_ = np.linspace(-1.2, 1.2, je(121, 61, 31)); ufer = lambda x, v: WY - .034 + .062 * v + .050 * stufe(np.abs(x), .25, .9) * v + .030 * (1 - 2.2 * np.abs(rausch(np.stack([x * 4, v * .8, 0 * x], -1), 2.0, 5, 3))) * (.35 + .65 * v)
    s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 1.2, ufer((u * 2 - 1) * 1.2, v), -.34 + .31 * v], -1), 120, 14, lambda P, N: mix('#ff7a20', mix('#2a1c26', '#6a484a', stufe(rausch(P, 22, 3) + .6 * N[:, 1], -.4, 1.0)), stufe(P[:, 1], WY - .004, WY + .012))), w=1.4)
    s.dazu(rand_(np.stack([X_, ufer(X_, 0 * X_ + 1.0), 0 * X_ - .029], 1), 0, '#4a3036'), starr=True, beid=True)
    def saeulen(x0, z0, n, hh, saat):
        r2 = np.random.default_rng(saat); m = M()
        for i in range(n): a, r_ = i * 2.4, .030 * i ** .5; h_ = hh * (1.05 - .11 * i ** .7) * r2.uniform(.75, 1.1); c = mix('#2e2028', '#5a4048', V(r2.random()))[0]; p = np.stack([np.cos(np.arange(6) * TAU / 6 + .2), np.sin(np.arange(6) * TAU / 6 + .2)], 1) * .0285; k = platte(p, h_, .0045, c='#ffffff').r(-90, 0, 0); k.C = k.C * c; k = faerbe(k, lambda P, N, C: mix(C, '#e8561c', np.exp(-P[:, 1] / .05) * .65) * (.85 + .3 * (np.sin(P[:, 1] * 160 + i) > .92))[:, None]); m += k.t(x0 + np.cos(a) * r_, WY - .02, z0 + np.sin(a) * r_)
        return m
    for i, (x, z, n, h_) in enumerate(((-.62, -.30, 17, .42), (.66, -.34, 15, .34), (-.46, -.58, 11, .20), (.44, -.62, 10, .17), (.80, -.20, 9, .52), (-.84, -.20, 9, .60))): s.dazu(saeulen(x, z, n, h_, i), w=1.0)
    br = M()   # zerbrochene Brücke mit Torbogen
    for i in range(17): t = i / 16; x = -.46 + t * .92; w_ = .10 * np.sin(np.pi * t); 
    qu = lambda b, h, t, c: quader(b, h, t, f=.004, c=c) if L.stufe == 'voll' else klotz(b, h, t, c)
    for i in range(15):
        a = np.pi * i / 14; 
        if i in (8, 9): continue
        br += qu(.040, .030, .075, ['#6a525e', '#584450', '#7a6068'][i % 3]).r(0, 0, np.degrees(a) - 90).t(np.cos(a) * .19, WY + .02 + np.sin(a) * .13, -.46)
    for i in range(11): x = -.25 + i * .05; br += (qu(.047, .022, .090, ['#7a6068', '#6a525e'][i % 2]).r(0, 0, q.uniform(-3, 3)).t(x, WY + .172 - (.0 if i not in (5, 6) else .3), -.46) if i not in (5, 6) else M())
    for x in (-.255, .255): br += kiste((x - .032, WY - .02, -.51), (x + .032, WY + .20, -.41), '#54424c', .005) + kiste((x - .038, WY + .20, -.516), (x + .038, WY + .214, -.404), '#7a6068', .004); 
    s.dazu(br, art=FEST, w=1.3, starr=L.stufe != 'voll')
    for x in (-.255, .255): s.dazu(dreh([(.010, 0), (.022, .014), (.024, .022), (.020, .022), (0, .016)], 14, c='#3a2a30', g=.6).t(x, WY + .214, -.46)); [s.dazu(Ton(.004).kap((0, 0, 0), (dx, h_, 0), .0095, .0010).netz(.0024, 500).f(c).t(x, WY + .232, -.46 + dz), art=GLUT, p=x + .5 + dx * 9, q=.9, w=2) for dx, h_, c, dz in ((.002, .042, '#ff9a28', 0), (-.008, .028, '#ff6a18', .004), (.008, .025, '#ffd060', .006))]
    # Böschung vorn: Basaltbrocken, glühende Risse, Dornranken
    for i in range(je(26, 26, 13)): x = -.80 + 1.6 * (i + q.random()) / je(26, 26, 13); s.dazu(faerbe(fels(q.uniform(.028, .060), i + 70, '#4a343c', (1.2, .8, .7), 700), lambda P, N, C: mix(C, '#ff6a20', stufe(-N[:, 1] - .1, 0, .9) * .7) * (.8 + .5 * stufe(N[:, 1], 0, 1))[:, None]).t(x, float(ufer(x, 1.0)) - q.uniform(.0, .13), -.045), w=1.2)
    for i in range(je(16, 14, 8)):
        x = -.72 + 1.44 * (i + q.random()) / je(16, 14, 8); y = float(ufer(x, 1.0)) - .01; z_ = [V(x, y, -.0255)]
        for k in range(4): z_.append(z_[-1] + V(q.uniform(-.045, .045), -q.uniform(.025, .045), .0004))
        s.dazu(rohr(z_, lambda t: .0050 * (1 - .75 * t), 4, c='#ffa030'), art=GLUT, p=q.random(), q=.6, w=1.5)
    # Phönix kreist, Glutfunken schweben, vorn Felsen
    ru, fl = drache(.80, '#e8501c', '#ffd060'); ru = faerbe(ru, lambda P, N, C: C * 1.0); flieger(s, 'Feuerdrache', ru, fl, ((.0, .20, -.78), [('o', .44, .05, .20, .06, .55, .12), ('s', 1, .012, .9, 0)]), 1.25, .72, 2.0)
    for x, z in ((-.30, -.25), (.25, -.30), (0, -.55)): funken(s, x, WY + .01, z, 8, '#ffb040', .0032, .50, saat=int(abs(x) * 99) + 7)
    for i, (x, z, r_) in enumerate(((-.50, -.10, .11), (.52, -.10, .12), (-.74, -.08, .16), (.76, -.08, .15), (.30, -.09, .06), (-.27, -.09, .05))): s.dazu(faerbe(fels(r_, i + 40, '#2e1e26', (1.2, .8, .7), 3500), lambda P, N, C: mix(C, '#c8481c', stufe(-N[:, 2] - .2, 0, 1) * .5)).t(x, -.46, z), w=.9)
    for i, (x, z, h_) in enumerate(((-.60, -.13, .34), (.62, -.12, .26))): s.dazu(faerbe(stamm(h_, .016, '#3a262c', 9, i + 3, .25), lambda P, N, C: mix(C, '#ff7a28', stufe(rausch(P, 60, 2), .45, .7) * .8)).t(x, -.42, z), w=1.2)
    rahmen(s, 'lava', 'Zorn des Aschenbergs', '#4a120c', '#ff7a28'); return s


def baue_drachenhort():
    s = Szene('Drachenhort', 'Smargar träumt', 1.25, .90, 1.4, sonne=[-.25, .65, .70], licht='#ffd890', schatten='#3a1e3c', himmel='#d8743a', nebel='#2a1020', dunst=.5, rand=.7, art=2, hell=1.06); q = np.random.default_rng(14); G1, G2 = '#c8861e', '#ffd860'
    himmel(s, [(-.8, '#3a1410'), (.6, '#180a18')])
    def hoehle(u, v): a = -.4 + u * (np.pi + .8); z = -.03 - 1.32 * v; e = 1 - .42 * v ** 2; P = np.stack([np.cos(a) * 1.35 * e, -.30 + np.sin(a) * 1.34 * e, z], -1); n = np.stack([np.cos(a), np.sin(a), 0 * a], -1); return P - n * (.11 * knitter(P, 5, 8) + .03 * rausch(P, 19, 2, 3))[..., None]
    def hf(P, N): c = mix('#3a2030', '#7a4a44', stufe(rausch(P * [1, 2, 1], 8, 3), -.6, .7)); return mix(c, '#d8642a', np.exp(-(P[:, 1] + .42) / .16) * .45)
    h = gitter(hoehle, 130, 80, hf)
    if (h.P * h.N)[:, :2].sum() > 0: h.F = h.F[:, ::-1]; h.N = -h.N
    def decke(x, z): o_ = h.P[:, 1] > .05; Q_ = h.P[o_]; return Q_[(np.abs(Q_[:, [0, 2]] - [x, z])).sum(1).argmin(), 1]
    h.C = hf(h.P, h.N); s.dazu(h, w=1.0); s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 1.1, -.18 - .26 * v + .22 * rausch(np.stack([u * 3, v, 0 * u], -1), 3, 5) * .25, -1.25 + .1 * v], -1), 50, 8, hf), w=.6)
    X_ = np.linspace(-1.1, 1.1, je(121, 51, 25))
    # Goldberg: Hügel aus Münzen
    hg = lambda x, z: -.40 + .16 * np.exp(-((x + .05) / .55) ** 2 - ((z + .85) / .35) ** 2) + .05 * np.exp(-((x - .50) / .20) ** 2 - ((z + .45) / .22) ** 2) + .06 * np.exp(-((x + .55) / .22) ** 2 - ((z + .38) / .2) ** 2) + .010 * np.sin(x * 17 + z * 11) - .06 * stufe(z, -.16, 0.0)
    s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 1.05, hg((u * 2 - 1) * 1.05, -1.25 + 1.23 * v) + .004 * np.abs(np.sin(u * 190) * np.sin(v * 120)), -1.25 + 1.23 * v], -1), 130, 90, lambda P, N: mix('#8a4e10', '#f0b03a', stufe(rausch(P, 60, 3, 2), -.6, .6))), g=.8, w=1.0)
    s.dazu(rand_(np.stack([X_, hg(X_, 0 * X_ - .03) + .002, 0 * X_ - .029], 1), 0, '#a8701c'), starr=True, beid=True); mu = dreh([(0, 0), (.0125, 0), (.014, .0015), (.0125, .0032), (.0105, .0026), (0, .0028)], 14, c='#ffffff', g=.95, hart=60); haufen = [M() for _ in range(14)]; ne_ = je(0, 8, 6); wi_ = np.arange(max(ne_, 1)) * TAU / max(ne_, 1); mk = mu if L.stufe == 'voll' else flach(np.stack([np.cos(wi_), np.sin(wi_)], 1) * .0142, '#ffffff', .003).r(-90, 0, 0)
    for i in range(je(900, 800, 190)): z = -.10 - 1.0 * q.random() ** 1.5; x = q.uniform(-.85, .85); k = q.uniform(.75, 1.15) * je(1, 1.05, 1.6); c = [G2, '#f0b838', '#ffe890', '#e8e8f4'][q.choice(4, p=[.4, .4, .14, .06])]; haufen[i % 14] += mk.f(c).r(q.normal() * 26, q.uniform(0, 360), q.normal() * 26).s_(k).t(x, hg(x, z) + .003, z)
    for i in range(je(260, 240, 60)): x = q.uniform(-.80, .80); t_ = q.random(); haufen[i % 14] += mk.f([G2, '#f0b838', '#ffe890'][i % 3]).r(52 + q.normal() * 16, 0, q.normal() * 24).s_(q.uniform(.8, 1.2) * je(1, 1.1, 1.7)).t(x, float(hg(x, -.03)) - .16 * t_, -.024)
    for m in haufen: s.dazu(m, g=.95, w=1.1, starr=L.stufe != 'voll')
    for i in range(34): x, z = q.uniform(-.7, .7), q.uniform(-.65, -.10); c = ['#ff3a5a', '#3affa0', '#4a9aff', '#d86aff', '#ffffff'][i % 5]; s.dazu(stein(.010, .012, c, 8).r(-70 + q.normal() * 20, q.uniform(0, 90), 0).t(x, hg(x, z) + .006, z), art=GLUT, p=q.random(), q=.3, w=1.0)
    # Drache: Kopf ruht vorn auf dem Gold, Hals und Rücken bogenförmig dahinter
    D1, D2, D3 = '#a8242c', '#d8563a', '#f0b878'; B = V(.10, -.18, -.80); LE = s.teil('Leib', B + V(0, -.12, 0), [('s', 6, .022, .16, 0), ('s', 1, .004, .16, 0)]); t = Ton(.05)
    t.kette([tuple(p) for p in spline([(-.50, -.32, -.62), (-.46, -.20, -.80), (-.22, -.06, -.92), (.08, .02, -.90), (.36, -.08, -.80), (.52, -.24, -.62), (.44, -.32, -.44)], 4)], np.r_[np.linspace(.055, .16, 9), np.linspace(.17, .19, 6), np.linspace(.17, .045, 10)], D1); t.ei((.30, -.16, -.68), (.12, .13, .10), D1).ei((-.20, -.20, -.74), (.13, .12, .10), D1)
    def schuppen(m, f=1.0): return faerbe(m, lambda P, N, C: C * (.62 + .55 * np.abs(np.sin(P[:, 0] * 95 * f + 1.5 * np.sin(P[:, 1] * 60 * f)) * np.sin((P[:, 1] + P[:, 2] * .8) * 95 * f)) ** .6)[:, None])
    s.dazu(schuppen(t.netz(.0105, 26000, lambda P: .004 * np.sin(P[..., 0] * 95 + 1.5 * np.sin(P[..., 1] * 60)) * np.sin((P[..., 1] + P[..., 2] * .8) * 95), rand=(V(-.8, -.45, -1.15), V(.8, .3, -.2)))), LE, w=1.6)
    rueck = spline([(-.46, -.05, -.80), (-.22, .10, -.92), (.08, .20, -.90), (.36, .10, -.80), (.54, -.10, -.66)], 5); z_ = M()
    for i, p in enumerate(rueck): k = .030 + .040 * np.sin(np.pi * i / (len(rueck) - 1)); z_ += rohr(spline([p - V(0, je(.03, .04, .075), 0), p + V(.006, k * .5, -.004), p + V(-.012, k * 1.4, -.014)], 3), lambda u: k * .34 * (1 - u) ** .9 + .0006, 8, c='#f0c070')
    s.dazu(z_, LE, g=.5, w=1.2)
    # zusammengelegter Flügel
    el = V(-.02, .20, -.76); fi = [V(.44, -.10, -.56), V(.30, -.20, -.50), V(.12, -.24, -.50), V(-.08, -.20, -.56)]; f_ = rohr([V(-.22, .06, -.80), el], lambda u: .018 - .006 * u, 9, c=D1) + sum(rohr(spline([el, (el + p) / 2 + V(0, .05, .05), p], 6), lambda u: .010 * (1 - u) + .002, 8, c=D2) for p in fi) + kugel(.017, el, D2, 12, 8) + rohr([el, el + V(-.01, .045, .012)], lambda u: .009 * (1 - u) + .0005, 7, c='#f0c070')
    for a, b in zip(fi[:-1], fi[1:]):
        def hf2(u, v, a=a, b=b): r_ = a + (b - a) * u[..., None]; r_ = r_ + (el - r_) * (.16 * np.sin(u * np.pi))[..., None]; p = el + (r_ - el) * v[..., None]; p[..., 1] += .05 * np.sin(v * np.pi); p[..., 2] += .05 * np.sin(v * np.pi) - .018 * np.sin(u * np.pi) * v; return p
        f_ += zwei(land(hf2, 10, 14, lambda P, N: mix('#7a1c34', '#e8803a', stufe(rausch(P, 16, 4) + P[:, 1] * 2, -.7, .6)), (0, .2, 1)))
    s.dazu(f_, LE, w=1.4, beid=True, starr=L.stufe != 'voll')
    KP = V(-.20, -.275, -.42); KO = s.teil('Drachenkopf', KP + V(.10, -.03, -.06), [('s', 1, .0035, .16, .05), ('s', 5, .010, .16, .05)]); R_ = rot(0, -152, 0) ; an = lambda m: m.r(0, 20, 0).t(*KP)   # Schnauze zeigt nach vorn links (−x, +z)
    # Kopf in eigenen Achsen: Schnauze −x … hier nach +x gebaut und gespiegelt
    t = Ton(.026); t.kette([(.24, .06, -.16), (.17, .045, -.06), (.08, .040, .0)], [.095, .080, .066], D1); t.ei((.03, .040, .02), (.085, .062, .072), D1).kap((-.02, .022, .03), (-.155, -.004, .045), .056, .036, D1).ei((-.165, .010, .046), (.036, .028, .036), D2, k=.018).kap((.03, -.030, .02), (-.15, -.040, .045), .042, .028, D2).ei((.075, .0, .075), (.040, .038, .030), D1).ei((.075, .0, -.035), (.040, .038, .030), D1)
    for z in (.082, -.036): t.kap((-.010, .078, z), (-.062, .060, z * .9 + .004), .017, .012, D2, k=.014).ei((-.045, .046, z + (.010 if z > 0 else -.010)), (.024, .017, .012), D1, k=.008, minus=True)
    for z in (.066, .026): t.ei((-.196, .022, z), (.010, .007, .008), '#3a0c14', k=.006, minus=True).ei((-.180, .034, z), (.013, .008, .010), D2, k=.010)
    kopf = t.netz(.0050, 30000, lambda P: .0018 * np.sin(P[..., 0] * 170 + 1.5 * np.sin(P[..., 1] * 90)) * np.sin((P[..., 1] + P[..., 2]) * 170)); kopf = faerbe(schuppen(kopf, 1.8), lambda P, N, C: mix(C, D3, stufe(-P[:, 1], .035, .065) * .7)); s.dazu(an(kopf), KO, w=3.0)
    ho = M()
    for z, sg in ((.075, 1), (-.030, -1)):
        ho += rohr(spline([(.060, .075, z), (.120, .125, z + sg * .020), (.200, .150, z + sg * .040), (.275, .135, z + sg * .045), (.320, .165, z + sg * .040)], 7), lambda u: .0195 * (1 - u) ** .8 * (1 + .08 * np.sin(u * 70)) + .0010, 12, c='#f6e0b0')
        for j, (x, y, l) in enumerate(((.105, .030, .070), (.110, -.005, .055), (.095, -.035, .045))): ho += rohr(spline([(x, y, z + sg * .010), (x + l * .5, y + .004, z + sg * .030), (x + l, y + .014, z + sg * .040)], 4), lambda u: .010 * (1 - u) + .0005, 8, c='#f0c890')
        for j in range(8): x = -.045 - j * .017; ho += rohr([(x, -.012 - .002 * j, z * .55 + .012 + sg * (.030 - .001 * j)), (x - .003, -.036 - .002 * j, z * .55 + .012 + sg * (.033 - .001 * j))], lambda u: .0046 * (1 - u) + .0003, 6, c='#fff6e0')
    for j in range(7): x = -.10 + j * .042; ho += rohr([(x, .060 + .020 * min(1, j / 3), .030 - .004 * j), (x + .022, .092 + .024 * min(1, j / 3), .028 - .006 * j)], lambda u: .0105 * (1 - u) + .0006, 8, c='#f0c070')
    s.dazu(an(ho), KO, g=.5, w=1.6)
    # Auge (dem Betrachter zu) mit Lid
    AP0 = V(-.040, .049, .078); AP = an(M(AP0[None], np.zeros((1, 3)))).P[0]; r_ = .0225
    def af(P, N): n = P / r_; w = np.degrees(np.arccos(np.clip(n[:, 2], -1, 1))); c = mix('#ff8a10', '#ffe85a', stufe(w, 10, 34)); c = mix(c, '#c83a10', stufe(w, 36, 48)); c[w > 50] = lin('#2a0a10'); sl = np.abs(n[:, 0]) < .13 * np.sqrt(np.clip(1 - (n[:, 1] / .72) ** 2, 0, 1)); c[sl & (n[:, 2] > 0)] = lin('#0a0408'); return c
    ug = kugel(r_, (0, 0, 0), '#ffffff', 72, 48); ug.C = af(ug.P, ug.N); AU = s.teil('Auge', AP, [], KO); s.dazu(ug.t(*AP), AU, g=1.0, w=4.0); s.dazu(kugel(.0028, AP + V(-.007, .009, .0205), '#ffffff', 7, 5), AU, GLUT, starr=True)
    def lidn(v0, v1, u_): 
        def fn(u, v): p = np.radians(v0 + (v1 - v0) * v); w = np.radians((u * 2 - 1) * 84); return np.stack([np.sin(w), np.cos(w) * np.sin(p), np.cos(w) * np.cos(p)], -1) * (r_ + .0016 + .0016 * np.exp(-(v / .10) ** 2))[..., None]
        m = gitter(fn, 26, 14, '#ffffff'); F = m.F; w = (np.cross(m.P[F[:, 1]] - m.P[F[:, 0]], m.P[F[:, 2]] - m.P[F[:, 0]]) * m.P[F[:, 0]]).sum(1) < 0; m.F = np.where(w[:, None], F[:, ::-1], F); m.N = m.P / np.linalg.norm(m.P, axis=1, keepdims=True); m.C = mix(D1, D2, stufe(rausch(m.P, 260, 3), -.5, .6)) * (.7 + .4 * np.abs(np.sin(m.P[:, 0] * 420)))[:, None]; return m
    LI = s.teil('Lid', AP, [], KO); s.dazu(lidn(-24, 120, 0).t(*AP), LI, w=3.0); s.dazu(lidn(-22, -120, 0).t(*AP), KO, w=2.0)
    # Vorderpranke, Schwanzspitze, Rauch aus den Nüstern
    t = Ton(.02).kette([(.30, -.24, -.52), (.18, -.32, -.34), (.06, -.355, -.24)], [.070, .052, .042], D1); 
    for j in range(4): t.kette([(.06 - .02, -.36, -.24 + (j - 1.5) * .030), (-.005, -.352, -.215 + (j - 1.5) * .036), (-.040, -.372, -.195 + (j - 1.5) * .040)], [.022, .019, .014], D2, .01)
    s.dazu(schuppen(t.netz(.0065, 9000), 1.4), w=1.4); s.dazu(sum(rohr(spline([(-.040, -.368, -.195 + (j - 1.5) * .040), (-.064, -.366, -.186 + (j - 1.5) * .042), (-.080, -.392, -.180 + (j - 1.5) * .043)], 4), lambda u: .0095 * (1 - u) + .0006, 8, c='#f6e6c0') for j in range(4)), g=.6, w=1.4)
    SW = s.teil('Schwanz', V(.50, -.34, -.40), [('s', 4, .16, .13, 0), ('s', 4, .05, .41, .3)]); sp = spline([(.52, -.33, -.44), (.60, -.33, -.32), (.52, -.335, -.22), (.38, -.34, -.18), (.30, -.32, -.16)], 6); t = Ton(.012).kette([tuple(p) for p in sp], np.linspace(.040, .007, len(sp)), D1); s.dazu(schuppen(t.netz(.0055, 6000), 1.6) + zwei(flach([(-.045, 0), (.0, .024), (.03, 0), (.0, -.024)], '#f0a050')).r(-20, 20, 20).t(.27, -.315, -.155), SW, w=1.4)
    for z in (.066, .026): p = an(M(np.array([[-.205, .024, z]]), np.zeros((1, 3)))).P[0]; k = s.teil(f'Nuester{int(z * 1000)}', (0, 0, 0), [('k', 1, 0, 0, [[0, *p, 0, 0, .5, .8]])]); [s.dazu(_kn(.020, i), k, RAUCH, (i + (.5 if z > .05 else .0)) / 5, .26, w=1.6) for i in range(5)]
    # Schätze: Truhe, Krone, Kelche, Schwert, Kerzen
    tr = kiste((-.085, 0, -.052), (.085, .068, .052), '#7a4422', .004); s.dazu(tr.r(0, -24, 0).t(.44, -.385, -.24), art=HOLZ, w=1.2); g_ = sum(quader(.012, .072, .108, f=.002, c=G2, g=.9).t(x, .034, 0) for x in (-.062, 0, .062)) + rohr([(-.088, .070, .054), (.088, .070, .054)], .005, 7, c=G2, g=.9) + rohr([(-.088, .004, .054), (.088, .004, .054)], .005, 7, c=G2, g=.9) + quader(.026, .030, .010, f=.003, c='#ffe890', g=.9).t(0, .052, .056); de = gitter(lambda u, v: np.stack([(u - .5) * .176, np.sin(v * np.pi) * .046, -np.cos(v * np.pi) * .056], -1), 14, 14, '#8a5028'); de = zwei(de) + sum(rohr([(x, np.sin(v) * .048, -np.cos(v) * .058) for v in np.linspace(0, np.pi, 13)], .0056, 7, c=G2, g=.9) for x in (-.064, 0, .064)); s.dazu((g_ + de.r(-62, 0, 0).t(0, .078, -.052) + sum(mu.f(G2).r(q.normal() * 30, 0, q.normal() * 30).t(q.uniform(-.07, .07), .070 + q.uniform(0, .014), q.uniform(-.04, .04)) for _ in range(42))).r(0, -24, 0).t(.44, -.385, -.24), g=.9, w=1.4)
    kr = gitter(lambda u, v: np.stack([np.cos(u * TAU) * .040, v * (.022 + .020 * np.abs(np.sin(u * TAU * 3.5)) ** 1.6), np.sin(u * TAU) * .040], -1), 84, 5, G2); s.dazu((zwei(kr) + ringrohr(.0405, .0036, '#ffe890', 32, 7, .9).r(90, 0, 0) + sum(kugel(.0048, (np.cos(a) * .040, .044, np.sin(a) * .040), '#ffffff', 8, 6) for a in (np.arange(7) + .5) * TAU / 7)).r(14, 0, -12).t(.17, -.335, -.13), g=.95, w=1.6); s.dazu(sum(stein(.0062, .006, c, 8).r(0, np.degrees(a), 0).t(np.sin(a) * .040, .012, np.cos(a) * .040) for a, c in ((-.9, '#ff3a5a'), (0, '#4ac8ff'), (.9, '#4affa0'))).r(14, 0, -12).t(.17, -.335, -.13), art=GLUT, p=.4, q=.3, w=2)
    for i, (x, z, w_, k) in enumerate(((-.50, -.22, 8, 1.2), (-.36, -.16, 74, 1.0), (.30, -.30, -12, 1.0))): s.dazu((dreh([(0, 0), (.022, 0), (.023, .004), (.006, .010), (.005, .030), (.010, .034), (.024, .046), (.027, .074), (.0245, .074), (.021, .048), (0, .040)], 22, c=G2, g=.95, hart=55) + sum(kugel(.0036, (np.cos(a) * .0262, .060, np.sin(a) * .0262), '#ff4a6a' if j % 2 else '#4ac8ff', 7, 5) for j, a in enumerate(np.arange(8) * TAU / 8))).s_(k).r(0, 0, w_).t(x, float(hg(x, z)) + .002 + (.02 if w_ > 50 else 0), z), g=.95, w=1.4)
    s.dazu((platte(np.array([[-.009, 0], [.009, 0], [.007, .20], [0, .23], [-.007, .20]]), .006, .002, c='#dfe6f4', g=1.0) + quader(.066, .010, .012, f=.003, c=G2, g=.9).t(0, 0, .003) + stab((0, 0, .003), (0, -.044, .003), .0055, '#7a2a2a', 9) + kugel(.0095, (0, -.052, .003), G2, 12, 8)).s_(1, -1, 1).r(6, 20, 14).t(-.405, -.155, -.20), g=.9, w=1.5, starr=je(0, 1, 1) == 1)
    for i, (x, y, z) in enumerate(((-.62, -.19, -.50), (-.58, -.24, -.46), (.62, -.20, -.52), (.66, -.27, -.46))): s.dazu(dreh([(.012, -.12), (.013, 0), (.009, .003), (0, 0)], 12, c='#f0dcb8').t(x, y, z) + dreh([(0, -.16), (.03, -.16), (.03, -.155), (.008, -.145), (.008, -.125), (.022, -.12), (0, -.12)], 16, c=G2, g=.9).t(x, y, z)); s.dazu(kugel((.0062, .017, .0062), (x, y + .018, z), lambda P, N: mix('#ff8a28', '#fff0a8', stufe(P[:, 1], y + .004, y + .03)), 9, 7), art=GLUT, p=x + .7, q=.8, w=2)
    funken(s, -.2, -.36, -.30, 12, '#ffd870', .0026, .55, saat=9); funken(s, .35, -.36, -.45, 10, '#ffd870', .0026, .55, saat=10)
    for i in range(14): x, z = q.uniform(-.7, .7), q.uniform(-.6, -.18); l = q.uniform(.10, .26); s.dazu(faerbe(dreh([(0, -l), (.005, -l * .8), (.012, -l * .4), (.026, 0), (.030, .07)], 9, c='#5a3840', hart=80, mod=lambda a, y: 1 + .15 * np.sin(a * 3 + y * 60)), lambda P, N, C: mix(C, '#a86a58', stufe(-P[:, 1], 0, l))).s_(1.3, 1.5, 1.3).t(x, decke(x, z) - .02, z), w=.7)
    rahmen(s, 'lava', 'Smargar träumt', '#3a0c1c', '#ffb030'); return s
def _kn(r, saat): q = np.random.default_rng(saat); t = Ton(r * .3).ei((0, 0, 0), r * .7, '#d8b8b0'); [t.ei(q.normal(size=3) * r * .45, r * q.uniform(.4, .65), '#d8b8b0') for _ in range(4)]; return t.netz(r * .17, 400)
