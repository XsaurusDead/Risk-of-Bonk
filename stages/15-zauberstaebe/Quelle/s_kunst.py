"""Kunstvolle Stäbe: Laterne, Mond, Kirschblüte und Uhrwerk."""
from stabteile import *
from s_holz import aus, ri, kralle
from s_elemente import y3, s3


def fledermaus(a, name, p, w, eltern, gr=1.0, c=('#6a48a0', '#b07af0')):
    """Kleine Fledermaus mit zwei schlagenden Flügeln, fliegt in Richtung der Tangente."""
    t = A3(-np.sin(w), 0, np.cos(w)); o = UP; r = ri(w); k = a.kn(name, p, eltern, ruhe=dict(t=[((0, .016, 0), 2, w)])); a.teil(gl(setz(kugel(.013 * gr, 10, 'samt', c[0]).s_(.9, 1.5, .9), p, t) + setz(kugel(.0095 * gr, 9, 'samt', c[0]), p + t * .020 * gr, t) + sum(setz(dorn([(0, 0, 0), (0, .012 * gr, 0)], .0045 * gr, .0005, 5, 'samt', c, 1, rille=0), p + t * .022 * gr + r * q * .006 * gr + o * .004, o + r * q * .4) for q in (1, -1)), .2) + sum(kugel(.0026 * gr, 6, 'weiss', '#ff80ff').stoff('leucht').t(*(p + t * .030 * gr + r * q * .005 * gr + o * .003 * gr)) for q in (1, -1)), k)
    for q in (1, -1):
        kf = a.kn(name + ('r' if q > 0 else 'l'), p + r * q * .008 * gr, k, ruhe=dict(r=[(t, q * 42, 10, 0)])); L = [(0, .010), (.022, .026), (.050, .022), (.044, .004), (.034, -.012), (.026, -.004), (.018, -.018), (.010, -.006), (0, -.012)]; P = np.array([p + r * q * (.006 + x) * gr + t * y * gr for x, y in L]); m_ = P.mean(0) + o * .004; Q = np.vstack([P, m_]); n = len(P); F = np.array([(i, (i + 1) % n, n) for i in range(n)]); N = np.tile(o, (n + 1, 1)); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]) @ o; F = F if fn.sum() > 0 else F[:, ::-1]; from bau import uv; m = M(Q, N, uv('samt', Q[:, 0], Q[:, 2]), None, None, F).f(c[1], .2); a.teil(beidseits(m, .001), kf)


@stab('Nachtwache', 'Nachtwache', '#c454ff', note='Gotische Laterne mit einer Geisterflamme, die ein Gesicht hat. Geladen klappen die sechs Glastüren auf, und Fledermäuse kreisen um die Türme.')
def _(a):
    ST, S2, LI, SA = '#8078a8', '#c4b8ec', '#7a2ac8', '#3a1a70'; pr = [(.098, -.62), (.112, -.46), (.120, -.22), (.112, .04), (.102, .24), (.094, .34)]; R = rad(pr); a += gl(schaft(pr, 'samt', SA, 36), .1) + kreuzband(-.40, .17, lambda y: R(y) + .004, 1.5, .0085, 'metall', SI, g=1.0) + sum(auge_stein(ri(w, R(y) + .012, y), ri(w), .013, ('#6a1ad0', '#e8a8ff'), SI, 8, i) for i, (y, w) in enumerate([(-.21, 0), (-.21, np.pi), (-.02, np.pi / 2), (-.02, -np.pi / 2)]))
    a += zierband(-.52, -.43, .116, .119, S2) + zierband(.19, .30, .114, .106, S2) + knauf(-.55, .104, S2, stein=('#5a10c0', '#f0a8ff'))
    for i in range(6): w = i * TAU / 6; a += me(dorn(kurve([ri(w, .098, -.575), ri(w, .130, -.62), ri(w, .122, -.70)]), .017, .001, 8, 'metall', (ST, S2), 3, rille=0), '#ffffff')
    # Schaft: vier Silberstreben umfassen schwebende Amethyste
    a += me(ringe(.345, .100, .016, .020, S2, art='kordel'), S2) + me(schaft([(.090, .34), (.072, .42), (.040, .47), (.030, .48), (0, .48)], 'metall', ST, 28), ST)
    for i in range(4):
        w0 = i * TAU / 4; y = np.linspace(.40, 1.72, 13); r = .060 + .028 * np.sin((y - .40) / 1.32 * np.pi * 3) ** 2; P = np.stack([np.cos(w0 + (y - .4) * 1.5) * r, y, np.sin(w0 + (y - .4) * 1.5) * r], 1); a += me(rohr(spline([tuple(p) for p in P], je(voll=4, pc=3, q=1)), .0135, je(voll=10, pc=7, q=4) / S.q, 'metall', S2), S2)
    for i, y in enumerate((.84, 1.28)): a += me(ringe(y, .062, .014, .020, S2, art='stufe'), S2) + sum(me(dorn([ri(w, .068, y), ri(w, .108, y + .012), ri(w, .118, y + .05)], .012, .001, 7, 'metall', (ST, S2), 2, rille=0), '#ffffff') for w in np.arange(4) * TAU / 4 + i * .4)
    for i, y in enumerate((.62, 1.06, 1.50)): k = a.kn(f'Amethyst{i}', (0, y, 0), auf=dict(s0=.92, s=1.18), ruhe=dict(t=[((0, .012, 0), 2, i * .33)]), dreh=((0, 1, 0), .07 * (-1) ** i, .5 * (-1) ** i, 1.3 * (-1) ** i, 3), stoss=dict(s=1.3)); a.teil(tropfenstein(.044, .20, 7, ('#4a0cc0', '#f088ff'), i + 2).t(0, y, 0), k)
    a += me(dreh(spline([(.060, 1.70), (.084, 1.74), (.070, 1.79), (.090, 1.84), (.150, 1.90), (.158, 1.93), (.140, 1.95), (0, 1.95)], je(voll=4, pc=3, q=1)), 36, 'metall', ST, mod=lambda w, y: 1 + .05 * np.cos(6 * w) * np.clip((y - 1.8) * 12, 0, 1)), ST) + me(ringe(1.915, .156, .010, .012, S2, art='perl'), S2)
    # Laternenhaus: sechs Säulen, Spitzbögen, Dach mit Türmchen
    k = 6; H0, H1 = 1.94, 2.26; RL = .128
    for i in range(k):
        w = (i + .5) * TAU / k; p0 = ri(w, RL, H0); a += me(rohr([ri(w, RL, H0), ri(w, RL, H1)], .0105, je(voll=9, pc=7, q=4) / S.q, 'metall', S2), S2) + me(ringe(0, .011, .006, .012, ST).t(*ri(w, RL, H0 + .02)) + ringe(0, .011, .006, .012, ST).t(*ri(w, RL, H1 - .05)), ST)
        a += me(dorn(kurve([ri(w, RL - .01, H1 - .02), ri(w, RL + .040, H1 + .01), ri(w, RL + .052, H1 + .07)]), .015, .001, 8, 'metall', (ST, S2), 3, rille=0), '#ffffff')   # Wasserspeier
        # Türmchen
        a += me(schaft([(.016, H1), (.016, H1 + .055), (.024, H1 + .062), (0, H1 + .150)], 'metall', ST, 6, fein=1), ST).t(*ri(w, RL * .92)) + me(kugel(.006, 7, 'metall', S2).t(*ri(w, RL * .92, H1 + .152)), S2)
    # Türen aus violettem Glas (Spitzbogenfenster), klappen nach außen
    for i in range(k):
        w = i * TAU / k; ap = RL * np.cos(np.pi / k); hw = RL * np.sin(np.pi / k) - .010; bg = np.array([(-hw, 0), (hw, 0), (hw, .17), (hw * .72, .225), (0, .285), (-hw * .72, .225), (-hw, .17)]); kn = a.kn(f'Tuer{i}', ri(w, ap, H0 + .008), auf=dict(r=[(aus(w), 62)]), ruhe=dict(r=[(aus(w), 1.6, 2, i / 6)]), stoss=dict(r=[(aus(w), 26)]), von=.12 * (i % 3)); g_ = platte(bg * .86 + [0, .014], .006, 0, 'kristall', LI, unten=True).stoff('leucht'); g_.C = g_.C * (.5 + .7 * np.clip(g_.P[:, 1:2] / .28, 0, 1)); rahm = me(rohr([(x, y, .003) for x, y in bg], .0065, je(voll=7, pc=6, q=4) / S.q, 'metall', S2, geschlossen=True), S2) + me(sum(rohr([(x0, y0, .005), (x1, y1, .005)], .0034, 5, 'metall', S2) for x0, y0, x1, y1 in ((0, 0, 0, .28), (-hw, .09, hw, .09), (-hw * .95, .17, 0, .225), (hw * .95, .17, 0, .225))), S2); a.teil((g_ + rahm).r(0, 90 - np.degrees(w), 0).t(*ri(w, ap, H0 + .008)), kn)
    a += me(dreh([(RL + .018, H1 - .012), (RL + .022, H1), (RL + .008, H1 + .012), (.090, H1 + .045), (.052, H1 + .110), (.026, H1 + .180), (.014, H1 + .225), (.022, H1 + .235), (.010, H1 + .245), (0, H1 + .245)], 6, 'metall', ST, hart=40), ST)
    for i in range(k): w = (i + .5) * TAU / k; a += me(rohr(kurve([ri(w, RL + .012, H1 + .004), ri(w, .094, H1 + .045), ri(w, .054, H1 + .112), ri(w, .022, H1 + .190)]), .0058, 6, 'metall', S2), S2) + sum(me(kugel(.007, 7, 'metall', S2).t(*ri(w, r, y)), S2) for r, y in ((.104, H1 + .036), (.074, H1 + .078), (.043, H1 + .134)))
    a.kn('Spitze', (0, H1 + .26, 0), auf=dict(t=(0, .025, 0), s0=1, s=1.3), dreh=((0, 1, 0), .08, .6, 1.6, 4), stoss=dict(s=1.4)); a.teil(tropfenstein(.018, .070, 6, ('#6a14e0', '#f8a8ff'), 3).t(0, H1 + .256, 0), 'Spitze')
    # Geisterflamme mit Gesicht
    kg = a.kn('Geist', (0, 2.00, 0), auf=dict(s0=.95, s=1.25), ruhe=dict(s=[((.05, .09, .05), 3, 0)], r=[((0, 1, 0), 26, 1, 0)], t=[((0, .008, 0), 2, .2)]), stoss=dict(s=(1.2, 1.5, 1.2))); g_ = dreh(spline([(.0, 1.965), (.040, 1.985), (.054, 2.03), (.046, 2.08), (.028, 2.13), (.012, 2.18), (0, 2.205)], je(voll=5, pc=4, q=2)), 26, 'weiss', '#b040ff', mod=lambda w, y: 1 + .10 * np.sin(3 * w + y * 40) * np.clip((y - 2.03) * 9, 0, 1)).stoff('leucht'); g_.C = misch('#7010e0', '#ffa8ff', np.clip((g_.P[:, 1] - 1.97) / .20, 0, 1)); a.teil(g_ + sum(kugel(.0095, 10, 'weiss', '#fff4ff').s_(.8, 1.5, .5).stoff('leucht').r(0, q * 22, 0).t(q * .018, 2.050, .046) for q in (1, -1)) + kugel(.0075, 8, 'weiss', '#fff4ff').s_(1.5, .8, .5).stoff('leucht').t(0, 2.022, .0515) + sum(flammen(ri(i * TAU / 4, .022, 2.0), (0, 1, 0), .30 - .06 * (i % 2), .090, '#b030ff', 2, 0, i + 2) for i in range(3)), kg)
    a.kn('Schein', (0, 2.08, 0), auf=dict(s0=.9, s=1.15), ruhe=dict(s=[(.05, 3, .3)])); a.teil(schein((0, 2.09, 0), .24, '#a030ff', (0, 0, 1)) + schein((0, 2.09, 0), .24, '#a030ff', (1, 0, 0)), 'Schein')
    # Fledermäuse auf zwei Bahnen
    for j, (r, y, u, n) in enumerate([(.225, 2.14, .16, 2), (.190, 2.40, -.20, 2)]): kb = a.kn(f'Schwarm{j}', (0, y, 0), auf=dict(s0=.92, s=1.12), dreh=((0, 1, 0), -u, -u * 3, -u * 6, -u * 12), stoss=dict(s=1.4)); [fledermaus(a, f'Maus{j}{i}', ri(i * TAU / n + j, r, y), i * TAU / n + j, kb, 1.75 - .3 * j) for i in range(n)]


@stab('Mondweber', 'Mondweber', '#57ceff', note='Zwischen den Hörnern des Mondes spannt sich ein Netz aus Licht. Beim Laden fächert die Sichel zu einer ganzen Kugel aus Monden auf, in deren Mitte ein Stern hängt.')
def _(a):
    NB, LB = '#1c2c7a', '#7ab8ff'; pr = [(.098, -.62), (.112, -.46), (.120, -.22), (.112, .04), (.102, .24), (.094, .34)]; R = rad(pr); a += gl(schaft(pr, 'leder', NB, 36), .25) + kreuzband(-.40, .17, lambda y: R(y) + .003, 1.5, .0085, 'metall', SI, g=1.0) + kreuzband(-.40, .17, lambda y: R(y) + .002, 1.5, .0055, 'metall', LB, g=1.0, ph=.25)
    a += zierband(-.52, -.43, .116, .119, SI) + zierband(.19, .30, .114, .106, SI) + knauf(-.55, .104, SI, stein=('#1a60d0', '#c8f0ff')) + sum(auge_stein(ri(w, .118, .245), ri(w), .016, ('#1a60d0', '#c8f0ff'), SI, 8, i) for i, w in enumerate(np.arange(4) * TAU / 4))
    # Geflochtener Schaft aus drei Strängen mit Lichtfaden in der Mitte
    y = np.linspace(.32, 1.90, je(voll=110, pc=70, q=30)); u = (y - .32) / 1.58; hue = .030 + .010 * np.sin(np.pi * u)
    for s in range(3): f = u * TAU * 5 + s * TAU / 3; P = np.stack([np.sin(f) * hue * 1.35, y, np.sin(2 * f) * hue * .75], 1); P[:, [0, 2]] *= np.clip(np.minimum(u, 1 - u) * 14, .55, 1)[:, None]; a += (me(rohr(P, .0245, je(voll=11, pc=8, q=5) / S.q, 'metall', [SI, '#b8c8f0', '#8898d8'][s]), [SI, '#b8c8f0', '#8898d8'][s]) if s != 2 else gl(rohr(P, .0255, je(voll=11, pc=8, q=5) / S.q, 'samt', '#2a48b8'), .35))
    a += rohr(np.stack([.056 * np.cos(u * TAU * 3.5), y, .056 * np.sin(u * TAU * 3.5)], 1), .0055, 5, 'weiss', '#48b8ff').stoff('leucht')
    a += me(ringe(.335, .100, .016, .020, SI, art='kordel'), SI) + sum(me(ringe(q, .062, .010, .016, SI), SI) + sum(auge_stein(ri(w, .070, q), ri(w), .011, ('#1a60d0', '#c8f0ff'), SI, 8, i) for i, w in enumerate(np.arange(4) * TAU / 4)) for q in (.86, 1.38)) + me(dreh(spline([(.050, 1.86), (.078, 1.91), (.070, 1.96), (.040, 1.99), (.026, 2.02), (0, 2.02)], je(voll=5, pc=3, q=1)), 32, 'metall', SI), SI) + me(ringe(1.905, .076, .010, .012, SI, art='perl'), SI)
    # Sichelfächer: fünf Monde auf der Stabachse, liegen in Ruhe hintereinander, drehen sich beim Laden zur Kugel auf
    my, mr = 2.272, .262
    def sichel(dick, c0, c1, zier=True):   # Halbring von unten nach oben, dickste Stelle bei +z, Querschnitt klingenförmig
        n = je(voll=40, pc=30, q=14); t = np.linspace(-1, 1, n) * 1.47; br = .080 * np.cos(t * np.pi / 2 / 1.54) ** .80 + .003; q = je(voll=14, pc=10, q=6); f = np.linspace(0, TAU, q + 1)[:-1]; P = []; 
        for i in range(n): d = A3(0, np.sin(t[i]), np.cos(t[i])); c = A3(0, my, 0) + d * (mr - br[i]); P.append([c + d * np.cos(e) * br[i] + A3(1, 0, 0) * np.sin(e) * dick * (br[i] / .08) ** .5 * (1 - .55 * abs(np.cos(e)) ** 3) for e in f])
        P = np.array(P); from bau import normalen, uv; k = len(f); F = np.array([z for i in range(n - 1) for j in range(k) for z in ((i * k + j, i * k + (j + 1) % k, (i + 1) * k + j), (i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))]); Q = P.reshape(-1, 3); c = np.repeat(P.mean(1), k, 0); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = F if (fn * (Q[F[:, 0]] - c[F[:, 0]])).sum() > 0 else F[:, ::-1]; N = normalen(Q, F, Q - c); m = M(Q, N, uv('metall', Q[:, 1], Q[:, 2]), None, None, F); m = m.f('#ffffff', 1.0); m.C = m.C * misch(c0, c1, np.repeat((np.cos(f)[None] * .5 + .5) * np.ones((n, 1)), 1, 0).ravel())
        if zier and S.art != 'q':
            for e in np.linspace(-.95, .95, 7): d = A3(0, np.sin(e), np.cos(e)); b = float(np.interp(abs(e), [0, 1.32], [.078, .010])); o = A3(0, my, 0) + d * (mr - b * 1.05); m = m + sum(setz(me(kugel(.011 * (1 - .4 * abs(e)), 9, 'metall', '#ffffff').s_(1, .5, 1), '#dce8ff') if abs(e) > .1 else brillant(.017, 8, ('#1a70e0', '#8adcff'), 3), o + A3(q, 0, 0) * dick * .86, (q, 0, 0)) for q in (1, -1))
        return m
    a.kn('Mond', (0, my, 0), auf=dict(t=(0, .01, 0)), ruhe=dict(r=[((0, 1, 0), 7, 1, 0)]), dreh=((0, 1, 0), 0, 0, .35, 1.4), stoss=dict(s=1.12)); a.teil(sichel(.034, '#a8b8e8', '#ffffff'), 'Mond')
    for i, g in enumerate((72, -72, 144, -144)): kf = a.kn(f'Phase{i}', (0, my, 0), 'Mond', auf=dict(r=[((0, 1, 0), g)], s0=.955 - .03 * (i // 2), s=1.0), ruhe=dict(r=[((0, 1, 0), 3 * np.sign(g), 2, i * .2)]), stoss=dict(r=[((0, 1, 0), g * .3)]), von=.15 * (i // 2)); a.teil(sichel(.020 - .003 * (i // 2), ['#5a78c8', '#5a78c8', '#3a58b0', '#3a58b0'][i], '#c8dcff', False), kf)
    # Lichtnetz zwischen den Hörnern und hängender Stern
    kw = a.kn('Netz', (0, my, 0), 'Mond', auf=dict(s0=1, s=(1, 1.02, 1)), ruhe=dict(s=[((.10, 0, .03), 2, 0)])); n = 7; 
    for i in range(n): e = np.linspace(-1.12, 1.12, n)[i]; e2 = np.linspace(-1.12, 1.12, n)[(i + 3) % n]; p = A3(0, my + np.sin(e) * .20, np.cos(e) * .13); q = A3(0, my + np.sin(e2) * .20, np.cos(e2) * .13); a.teil(lichtband([p, (p + q) / 2 + A3(0, 0, -.045), q], .012, '#58c8ff', FADEN, (1, 0, 0), wellen=0) + lichtband([p, (p + q) / 2 + A3(0, 0, -.045), q], .012, '#58c8ff', FADEN, (0, .5, 1), wellen=0), kw)
    kh = a.kn('Faden', (0, 2.505, -.004), 'Mond', ruhe=dict(r=[((1, 0, 0), 7, 2, 0), ((0, 0, 1), 6, 2, .25)]), stoss=dict(r=[((1, 0, 0), 20)])); a.teil(me(rohr([(0, 2.505, -.004), (0, 2.37, -.004)], .0032, 5, 'metall', SI), SI) + me(sum(kugel(.0070, 8, 'metall', SI).t(0, y_, -.004) for y_ in (2.47, 2.43, 2.39)), SI), kh)
    ks = a.kn('Stern', (0, 2.29, -.004), kh, auf=dict(s0=1, s=1.45), dreh=((0, 1, 0), .10, .7, 1.8, 4), stoss=dict(s=1.4)); a.teil(sum(setz(tropfenstein(.022 if i % 2 == 0 else .016, .155 if i % 2 == 0 else .10, 4, ('#1a80f0', '#8adcff'), i), (0, 2.29, -.004), (np.sin(i * TAU / 8), np.cos(i * TAU / 8), 0)) for i in range(4)) + tropfenstein(.034, .070, 8, ('#1a80f0', '#8adcff'), 5).t(0, 2.29, -.004) + schein((0, 2.29, -.004), .22, '#38b0ff', (0, 0, 1)) + schein((0, 2.29, -.004), .22, '#38b0ff', (1, 0, 0)), ks)
    # Seidenschleier, die am Hals wehen
    for i in range(3):
        w = i * TAU / 3 + .6; p = ri(w, .070, 1.90); n_ = a.kette(f'Schleier{i}_', [p, p + ri(w, .07, -.10), p + ri(w + .2, .10, -.26), p + ri(w + .4, .09, -.44)], fn=lambda j, w=w, i=i: dict(ruhe=dict(r=[(aus(w), -7 - 4 * j, 2, i * .33 - j * .16), ((0, 1, 0), 9, 3, i * .2 - j * .12)]), auf=dict(r=[(aus(w), 12 - 4 * j)]), stoss=dict(r=[(aus(w), 30 - 8 * j)]))); P = kurve([p, p + ri(w, .07, -.10), p + ri(w + .2, .10, -.26), p + ri(w + .4, .09, -.44), p + ri(w + .5, .06, -.58)]); P = np.asarray(P); tt = np.linspace(0, 1, len(P))
        def sv(u_, v_, P=P, w=w): e = np.stack([np.interp(v_, tt, P[:, j]) for j in range(3)], -1); b = .060 * np.sin(np.pi * np.clip(v_ * .80 + .10, 0, 1)); s = (u_ - .5) * 2; return e + s[..., None] * b[..., None] * ri(w + np.pi / 2) + (.012 * np.sin(v_ * 16 + s * 2))[..., None] * ri(w)
        m = flaeche(sv, je(voll=9, pc=6, q=4), je(voll=30, pc=20, q=9), 'samt', '#ffffff', dick=.004); m.C = m.C * misch('#c8e4ff', '#2a5ad0', np.clip((p[1] - m.P[:, 1]) / .58, 0, 1)); a.entlang(gl(m, .45), n_, 1.0); a.teil(tropfenstein(.012, .045, 6, ('#1a80f0', '#8adcff'), i).t(*(p + ri(w + .5, .06, -.60))), n_[-1])


@stab('Kirschklang', 'Kirschklang', '#ff8da9', note='Rot lackiertes Tempeldach mit Glöckchen an jeder Ecke. Beim Zeichnen klingen sie, geladen gehen die Kirschblüten auf und die Papierlaterne glüht.')
def _(a):
    RO, SW, EL = '#d01c24', '#1a1418', '#f8e8d0'; pr = [(.098, -.62), (.110, -.46), (.120, -.22), (.112, .04), (.102, .24), (.094, .34)]; R = rad(pr); a += gl(schaft(pr, 'lack', RO, 36), .75)
    for s in range(4): P = helix(-.40, .17, lambda y: R(y) + .003, .8, n=je(voll=40, pc=26, q=13), ph=s / 4); a += (gl(rohr(P, .012, 6, 'lack', SW, quer=np.array([(1.8, 0), (0, .5), (-1.8, 0), (0, -.5)]) * .012, up=None), .7) if s % 2 == 0 else me(rohr(P, .0065, 6, 'metall', GO), GO))
    a += zierband(-.52, -.43, .115, .118, GO) + zierband(.19, .30, .114, .106, GO) + knauf(-.55, .102, GO, stein=('#e03060', '#ffd0dc'))
    # Schaft: Elfenbein zwischen rotem Lack, Goldringe, gemalter Zweig
    prs = [(.092, .34), (.076, .42), (.070, .56), (.066, .9), (.060, 1.4), (.058, 1.66)]; RS = rad(prs); a += gl(schaft(prs[:3], 'lack', RO, 32), .75) + gl(schaft([(.070, .56), (.068, .75), (.066, .95), (.063, 1.16)], 'knochen', EL, 32), .5) + gl(schaft([(.063, 1.16), (.060, 1.4), (.058, 1.66)], 'lack', RO, 32), .75) + sum(me(ringe(y, RS(y) + .004, .011, .016, GO, art=k), GO) for y, k in ((.345, 'kordel'), (.56, 'rund'), (1.16, 'rund'), (1.40, 'perl'), (1.63, 'rund')))
    # Kirschzweig: Ranke mit Knospen, die aufblühen
    a += ranke(.40, 1.62, RS, 2.2, .018, .008, 'rinde', '#6a4030', ph=.1, seed=3, n=9, rille=.12, wob=.002)[0]
    n = je(voll=11, pc=11, q=6)
    for i in range(n):
        t = (i + .5) / n; y = .46 + t * 1.12; w = TAU * (.1 + 2.2 * (y - .40) / 1.22) + .1; p = ri(w, RS(y) + .022, y); d = norm(ri(w + .3 * (-1) ** i, 1, .5 * (-1) ** i)); q = p + d * .040; a += rohr([p - d * .012, p + d * .020, q], .0042, 5, 'rinde', '#6a4030'); k = a.kn(f'Bluete{i}', q, auf=dict(s0=.42, s=1.15, r=[(d, 70)]), ruhe=dict(r=[(aus(w), 6, 2, i * .13)]), stoss=dict(s=1.25), von=(i % 5) * .15); g = np.random.default_rng(i)
        m = M()
        for j in range(5): b = rosenblatt(.056, .054, .010, '#ff6a98', '#ffe4ec', .25, .0035, je(voll=8, pc=5, q=3), je(voll=7, pc=4, q=2), .0, j); m = m + b.r(62 + 10 * (j % 2), 0, 0).r(0, j * 72, 0)
        m = m + kugel(.0085, 8, 'bluete', '#ffd850') + sum((rohr([(0, 0, 0), tuple(ri(j * TAU / 7, .016, .022))], .0016, 4, 'bluete', '#ffe890') for j in range(je(voll=7, pc=3, q=0))), M()); a.teil(setz(m, q, d), k)
        if i % 3 == 0: kb = a.kn(f'Trieb{i}', p, ruhe=dict(r=[(aus(w), 7, 3, i * .2)]), auf=dict(r=[(aus(w), 14)])); a.teil(blatt([p, p], [ri(w + 1.2, 1, .8), ri(w - 1.0, 1, .4)], [UP, UP], [.085, .070], [.036, .032], ('#4a8a2c', '#c8e870'), 'spitz', seed=i), kb)
    # Pagode: zwei geschwungene Dächer, Papierlaterne dazwischen
    def dach(y, r, h, ri_, c='#b01824'):
        n4 = 4; nu, nv = je(voll=16, pc=9, q=5), je(voll=12, pc=6, q=3); m = M()
        for s in range(n4):
            w0 = s * TAU / 4 + TAU / 8
            def fn(u, v, w0=w0): e = (u - .5) * 2; rr = ri_ + (r - ri_) * v; tx, tz = np.cos(w0), np.sin(w0); ex = rr * e; ey = y + h * (1 - v) ** 1.45 + .050 * np.abs(e) ** 3 * v ** 2.2; return np.stack([tx * rr - tz * ex, ey, tz * rr + tx * ex], -1)
            m = m + gl(flaeche(fn, nu, nv, 'lack', c, dick=.012), .7)
            if S.art != 'q':
                for e in np.linspace(-.8, .8, je(voll=7, pc=5)): q = np.linspace(.04, 1, 6); P = fn(np.full(6, .5 + e / 2), q) + UP * .003; m = m + gl(rohr(P, .0065, 6, 'lack', '#e84038'), .8)
            for v0 in (1.0,): u_ = np.linspace(0, 1, je(voll=18, pc=12, q=6)); m = m + me(rohr(fn(u_, np.full(len(u_), 1.0)), .0078, 6, 'metall', GO), GO)
            q = np.linspace(0, 1.0, je(voll=12, pc=9, q=5)); P = fn(np.ones(len(q)), q) + UP * .006; e_ = P[-1] - P[-2]; m = m + me(rohr(np.vstack([P, P[-1] + norm(e_ + UP * .02) * .030 + UP * .012]), lambda t: .0105 * (1 - .35 * t), je(voll=8, pc=6, q=4) / S.q, 'metall', GO), GO)
        return m, [fn(1.0 * np.ones(1), np.ones(1))[0] if False else np.array([np.cos(s * TAU / 4) * r * np.sqrt(2), y + .050, np.sin(s * TAU / 4) * r * np.sqrt(2)]) for s in range(4)]
    a += gl(schaft([(.058, 1.66), (.074, 1.69), (.090, 1.72), (.072, 1.75), (.060, 1.76), (.060, 1.80)], 'lack', RO, 28), .75) + me(ringe(1.72, .090, .008, .010, GO, art='perl'), GO)
    m, E1 = dach(1.785, .150, .175, .040); a += m; m, E2 = dach(2.215, .118, .170, .020); a.kn('Dach', (0, 2.23, 0), auf=dict(t=(0, .045, 0)), ruhe=dict(t=[((0, .004, 0), 2, 0)]), stoss=dict(t=(0, .06, 0))); a.teil(m, 'Dach')
    for i in range(4): w = i * TAU / 4 + TAU / 8; a += gl(rohr([ri(w, .086, 1.90), ri(w, .080, 2.235)], .0095, 8, 'lack', RO), .75) + me(ringe(0, .010, .005, .010, GO).t(*ri(w, .0855, 1.93)) + ringe(0, .010, .005, .010, GO).t(*ri(w, .0815, 2.20)), GO); a += gl(rohr([ri(w, .084, 1.985), ri(w + TAU / 4, .084, 1.985)], .0055, 6, 'lack', RO), .75)
    a += me(schaft([(.044, 1.89), (.062, 1.90), (.062, 1.915), (.040, 1.925), (0, 1.925)], 'metall', GO, 24, fein=1), GO)
    # Papierlaterne mit Rippen
    kl = a.kn('Laterne', (0, 2.07, 0), auf=dict(s0=1, s=1.10, t=(0, .018, 0)), ruhe=dict(s=[((.02, 0, .02), 3, 0)]), dreh=((0, 1, 0), .03, .25, .7, 2), stoss=dict(s=1.15)); g_ = dreh([(r, y) for r, y in zip(*(lambda t: (.034 + .034 * np.sin(np.pi * t) ** .7 + .0025 * np.cos(t * TAU * 8), 1.955 + .235 * t))(np.linspace(0, 1, je(voll=49, pc=33, q=9))))], 28, 'weiss', '#ff6a80').stoff('leucht'); g_.C = misch('#ff2a50', '#ffd0b0', np.clip(1 - np.abs(g_.P[:, 1] - 2.07) / .11, 0, 1)); a.teil(g_ + sum(rune(n_, .060, .0065, '#fff8e8').t(0, 2.07, .069).r(0, w, 0) for n_, w in (('haus', 0), ('omega', 180))) + me(ringe(1.955, .036, .008, .012, GO) + ringe(2.19, .036, .008, .012, GO), GO), kl)
    a.kn('Schein', (0, 2.1, 0), auf=dict(s0=.9, s=1.2), ruhe=dict(s=[(.04, 3, .2)])); a.teil(schein((0, 2.09, 0), .24, '#ff4a70', (0, 0, 1)) + schein((0, 2.09, 0), .24, '#ff4a70', (1, 0, 0)), 'Schein')
    # Glöckchen an allen acht Ecken, unten mit Quasten
    def glocke(s=1.0): return me(dreh(spline([(.0085, .0), (.016, -.006), (.020, -.020), (.022, -.034), (.029, -.044)], je(voll=4, pc=2, q=1)), je(voll=20, pc=14, q=10) / S.q, 'metall', GO), GO).s_(s) + me(ringe(-.044, .028, .003, .005, GO), GO).s_(s) + me(torus(.007, .0022, 10, 4, stoff='metall', c=GO).r(90, 0, 0).t(0, .006, 0), GO).s_(s) + me(kugel(.0085, je(voll=9, pc=7, q=5) / S.q, 'metall', '#fff0b0').t(0, -.050, 0), '#fff0b0').s_(s)
    for j, (E, par, s) in enumerate([(E1, 'Stab', 1.25), (E2, 'Dach', .95)]):
        for i, p in enumerate(E):
            w = np.arctan2(p[2], p[0]); p = p + A3(0, -.010, 0) + ri(w, .010); q = p + A3(0, -.030 * s, 0); kl_ = lambda p_, i=i: dict(r=[(aus(w), 15 * np.sin(TAU * (p_ * 4 + i * .27))), (ri(w), 12 * np.sin(TAU * (p_ * 5 + i * .31)))]); k = a.kn(f'Glocke{j}{i}', p, par, ruhe=dict(r=[(aus(w), 7, 3, i * .23), (ri(w), 6, 2, i * .31)]), auf=dict(r=[(aus(w), 12)]), stoss=dict(r=[(aus(w), 46)]), extra={'Zeichnen': kl_, 'Ladung': kl_}); a.teil(rohr([p, q], .0028, 5, 'seil', '#ffe0a0') + glocke(s).t(*(q + A3(0, -.004, 0))), k)
            if j == 0: z = q + A3(0, -.062 * s, 0); k2 = a.kn(f'Quaste{i}', z, k, ruhe=dict(r=[(aus(w), 9, 3, i * .23 - .12), (ri(w), 8, 2, i * .31 - .1)]), stoss=dict(r=[(aus(w), 30)])); a.teil(rohr([z, z - UP * .040], .0024, 5, 'seil', '#d01c24') + gl(kugel(.0105, 10, 'lack', RO), .7).t(*(z - UP * .045)) + sum(rohr(kurve([z + ri(g_w, .005) - UP * .052, z + ri(g_w, .012) - UP * .085, z + ri(g_w, .010) - UP * .130], 3), lambda t: .0042 * (1 - .4 * t), 5, 'seil', ['#e02430', '#ff5a60'][g_i % 2]) for g_i, g_w in enumerate(np.arange(je(voll=10, pc=7, q=3)) * TAU / je(voll=10, pc=7, q=3))) + me(ringe(0, .010, .003, .008, GO), GO).t(*(z - UP * .057)), k2)
    # Dachspitze: Juwel in Goldblüte
    a.teil(me(schaft([(.024, 2.36), (.030, 2.372), (.014, 2.386), (.014, 2.400), (.024, 2.410), (.010, 2.422), (0, 2.424)], 'metall', GO, 20), GO) + sum(me(blatt([ri(w, .014, 2.405)], [ri(w, .9, 1)], [UP], .060, .034, ('#e8a83c', '#ffe08a'), 'oval', haeng=-.25, seed=1), '#ffffff') for w in np.arange(5) * TAU / 5), 'Dach'); a.kn('Juwel', (0, 2.48, 0), 'Dach', auf=dict(s0=1, s=1.25), ruhe=dict(t=[((0, .006, 0), 2, 0)]), dreh=((0, 1, 0), .08, .6, 1.6, 4), stoss=dict(s=1.35)); a.teil(tropfenstein(.028, .115, 7, ('#f02060', '#ffc0d0'), 4).t(0, 2.485, 0), 'Juwel')


def zahnrad(r, z, d, c=GO, tief=.16, loch=.45, speichen=5, stoff='metall', nab=.18):
    """Zahnrad in der Ebene x/z mit Speichen und Nabe."""
    n = z; P = [(np.cos(q) * rr, np.sin(q) * rr) for i in range(n) for q, rr in (((i + .06) * TAU / n, r * (1 - tief)), ((i + .20) * TAU / n, r), ((i + .52) * TAU / n, r), ((i + .66) * TAU / n, r * (1 - tief)))]; ro = r * (1 - tief) * 1.0; ri_ = r * (1 - tief) * .78
    m = me(reif((ro + ri_) / 2, profil((ro - ri_) / 2, d / 2, .2), max(24, z * 2), stoff, c, fl=True), c)
    for i in range(n): w = (i + .36) * TAU / n; m = m + me(quader(r * tief * 1.25, d * .9, TAU * r / n * .46, stoff, d * .12, c=c), c).t(r * (1 - tief * .55), 0, 0).r(0, -np.degrees(w), 0)
    for i in range(speichen): w = i * TAU / speichen; m = m + me(rohr(kurve([ri(w, r * nab * .8), ri(w + .16, r * .42), ri(w, ri_ * 1.03)], 3), lambda t: d * .30, 6, stoff, c), c)
    return m if not nab else m + me(dreh([(0, -d * .62), (r * nab, -d * .62), (r * nab, d * .62), (r * nab * .55, d * .75), (0, d * .75)], 16, stoff, c, hart=40), c)


@stab('Sonnenwerk', 'Sonnenwerk', '#ff9e14', note='Mechanische Sonne: Zahnräder greifen ineinander, Zeiger wandern, und beim Laden klappen zwölf Strahlen auf wie ein Sonnenaufgang.')
def _(a):
    MA, ME, KU_, HG = '#7a2a1c', '#e8b04c', '#c8703a', '#ffd878'; pr = [(.098, -.62), (.110, -.46), (.122, -.22), (.114, .04), (.102, .24), (.094, .34)]; R = rad(pr); a += gl(schaft(pr, 'eiche', MA, 40), .6)
    for i in range(6): w = (i + .5) * TAU / 6; a += me(rohr(kurve([ri(w, R(y) + .001, y) for y in (-.40, -.25, -.10, .05, .17)], 3), lambda t: .010 * np.sin(np.pi * np.clip(t, .05, .95)) + .001, 6, 'metall', ME), ME) + sum(me(setz(kugel(.0075, 8, 'metall', HG).s_(1, .5, 1), ri(w + TAU / 12, R(y) + .001, y), ri(w)), HG) for y in (-.34, -.10, .12))
    a += zierband(-.52, -.43, .115, .118, ME) + zierband(.19, .30, .114, .106, ME) + knauf(-.60, .096, ME, stein=('#e06a04', '#ffe890')); ka = a.kn('Kronrad', (0, -.565, 0), dreh=((0, 1, 0), .04, .3, .8, 3)); a.teil(zahnrad(.132, 18, .040, HG, .13, speichen=0, nab=.70).t(0, -.565, 0), ka)
    # Gehäuse mit offenem Räderwerk
    a += me(ringe(.345, .102, .018, .024, ME, art='stufe'), ME) + gl(schaft([(.090, .34), (.070, .40), (.058, .46)], 'eiche', MA, 32), .6) + me(schaft([(.028, .44), (.028, 1.80)], 'metall', KU_, 14, fein=1), KU_) + me(ringe(.47, .064, .016, .020, ME, art='stufe'), ME) + me(ringe(1.12, .060, .014, .022, ME, art='stufe'), ME) + gl(schaft([(.058, 1.14), (.060, 1.30), (.058, 1.46), (.054, 1.60)], 'eiche', MA, 32), .6) + zierband(1.31, 1.41, .062, .060, ME) + me(ringe(1.60, .056, .014, .020, ME, art='kordel'), ME)
    for i in range(4): w = (i + .5) * TAU / 4; a += me(rohr(kurve([ri(w, .062, .47), ri(w, .092, .56), ri(w, .094, .80), ri(w, .090, 1.03), ri(w, .060, 1.12)]), .0095, je(voll=9, pc=7, q=4) / S.q, 'metall', ME), ME)
    for i, (y, r, z, u, c) in enumerate([(.60, .076, 14, .18, ME), (.76, .064, 12, -.24, KU_), (.92, .078, 15, .15, HG)]): k = a.kn(f'Rad{i}', (0, y, 0), dreh=((0, 1, 0), u, u * 5, u * 11, u * 26)); a.teil(zahnrad(r, z, .026, c, .17).t(0, y, 0), k)
    for i, (y, w, r, u) in enumerate([(.68, .3, .036, -.5), (.84, 2.4, .034, .55), (.68, 3.6, .036, -.5)]): p = ri(w, .078, y); d = ri(w); k = a.kn(f'Ritzel{i}', p, dreh=(d, u, u * 4, u * 9, u * 20)); a.teil(setz(zahnrad(r, 9, .014, HG, .22, speichen=3), p, d), k)
    # Kolben, die beim Zeichnen pumpen
    for i in range(3): w = i * TAU / 3 + .3; a += me(rohr([ri(w, .074, 1.46), ri(w, .074, 1.62)], .015, 10, 'metall', KU_), KU_) + me(ringe(0, .015, .004, .010, HG).t(*ri(w, .074, 1.62)), HG); k = a.kn(f'Kolben{i}', ri(w, .074, 1.62), auf=dict(t=(0, .045, 0)), ruhe=dict(t=[((0, .012, 0), 3, i / 3)]), extra={'Zeichnen': lambda p_, i=i: dict(t=y3(.024 * np.sin(TAU * (p_ * 4 + i / 3)))), 'Ladung': lambda p_, i=i: dict(t=y3(.020 * np.sin(TAU * (p_ * 6 + i / 3))))}); a.teil(me(rohr([ri(w, .074, 1.50), ri(w, .074, 1.74)], .0085, 8, 'metall', SI), SI) + me(kugel(.014, 10, 'metall', HG).t(*ri(w, .074, 1.75)), HG), k)
    a += me(dreh(spline([(.050, 1.60), (.058, 1.70), (.050, 1.80), (.070, 1.86), (.090, 1.89), (.074, 1.93), (.030, 1.95), (0, 1.95)], je(voll=5, pc=3, q=1)), 32, 'metall', ME), ME) + me(ringe(1.89, .090, .008, .010, HG, art='perl'), HG)
    # Sonnenrad: großes Zahnrad quer zum Stab, zwölf Strahlen daran
    yy = 2.13; ks = a.kn('Sonnenrad', (0, yy, 0), auf=dict(t=(0, .015, 0)), dreh=((0, 1, 0), .05, .3, .8, 2.2), stoss=dict(s=1.10)); rg = .180; a.teil(zahnrad(.212, 28, .034, ME, .10, speichen=0, nab=0).t(0, yy, 0) + me(reif(.158, profil(.010, .010, .3), 48, 'metall', HG), HG).t(0, yy, 0) + sum(auge_stein(ri(i * TAU / 12, .176, yy + .016), UP, .012, ('#e06a04', '#ffe890'), HG, 8, i) for i in range(12)) + (sum(rune(q, .024, .0032, '#ff9a10').r(-90, 0, 0).t(0, yy + .019, .158).r(0, i * 45 + 15, 0) for i, q in enumerate(['gamma', 'raute', 'sigma', 'omega', 'pfeil', 'stufe', 'haken', 'emm'])) if S.art != 'q' else M()), ks)
    for i in range(6): w = i * TAU / 6 + .2; a += me(rohr(kurve([ri(w, .070, 1.90), ri(w, .112, 1.96), ri(w, .118, 2.04), ri(w, .090, 2.10)]), lambda t: .010 * (1 - .3 * t), je(voll=9, pc=7, q=4) / S.q, 'metall', KU_), KU_)
    for i in range(12):
        w = i * TAU / 12; o = i % 2; p = ri(w, .200, yy); k = a.kn(f'Strahl{i}', p, ks, auf=dict(r=[(aus(w), 54 if not o else 66)]), ruhe=dict(r=[(aus(w), 2.2, 2, i / 6)]), stoss=dict(r=[(aus(w), 14)], s=(1, 1.25, 1)), von=.5 * o); l = .30 if not o else .215
        if o: m = dorn(kurve([p, p + ri(w, .004, l * .35), p + ri(w, -.022, l * .7), p + ri(w, -.030, l)]), .019, .001, 10, 'metall', (KU_, HG), 4, rille=0); m = me(m, '#ffffff')
        else: m = facetten([(.020, 0, 0), (.026, l * .18, 0), (.018, l * .55, 0), (0, l, 0)], 4, '#e89a30', '#ffcc58', 'metall', 'atlas', seed=i, streu=.05).r(0, 45, 0).r(0, 0, 0); m = me(setz(m, p, ri(w, -.12, 1)), '#ffffff'); m = m + setz(tropfenstein(.0085, .055, 5, ('#e85a04', '#ffe060'), i), p + ri(w, .010, l * .30), ri(w, -.12, 1))
        a.teil(m + me(setz(rohr([(-.018, 0, 0), (.018, 0, 0)], .010, 8, 'metall', HG), p, ri(w)), HG), k)
    # Gegenlauf: innerer Ring mit Zeigern
    kg = a.kn('Zeiger', (0, yy + .05, 0), auf=dict(t=(0, .05, 0)), dreh=((0, 1, 0), -.08, -.5, -1.4, -4), stoss=dict(s=1.2)); a.teil(zahnrad(.118, 20, .016, KU_, .14, speichen=0, nab=0).t(0, yy + .05, 0) + sum(me(setz(platte([(-.008, 0), (.008, 0), (.013, l * .62), (0, l), (-.013, l * .62)], .006, .0015, 'metall', HG), (0, yy + .062, 0), ri(w)), HG) for w, l in ((0, .115), (2.3, .080), (4.0, .095))), kg)
    # Sonne
    kk = a.kn('Sonne', (0, 2.30, 0), auf=dict(t=(0, .03, 0), s0=.92, s=1.18), ruhe=dict(s=[(.025, 3, 0)], t=[((0, .006, 0), 2, 0)]), dreh=((.15, 1, 0), .06, .4, 1.2, 3), stoss=dict(s=1.35)); a.teil(facetten([(0, -.078, 0), (.046, -.056, 0), (.076, -.008, 1), (.070, .030, 2), (.038, .062, 3), (0, .078, 3)], 9, '#f06a00', '#ffe870', seed=3, streu=.10).t(0, 2.30, 0) + schein((0, 2.30, 0), .25, '#ff9010', (0, 0, 1)) + schein((0, 2.30, 0), .25, '#ff9010', (1, 0, 0)), kk)
    kf = a.kn('Korona', (0, 2.28, 0), auf=dict(s0=.35, s=1.1), ruhe=dict(s=[(.08, 5, 0)]), dreh=((0, 1, 0), .06, .3, .7, 2), stoss=dict(s=1.5)); a.teil(sum(flammen(ri(i * TAU / 8, .050, 2.28), ri(i * TAU / 8, 1, .8), .20, .085, '#ff9a1c', 1, 0, i + 1) for i in range(8)), kf)
    a.kn('Nadel', (0, 2.44, 0), auf=dict(t=(0, .035, 0)), dreh=((0, 1, 0), -.1, -.6, -1.8, -4), stoss=dict(s=1.3)); a.teil(tropfenstein(.022, .13, 6, ('#f06a00', '#fff080'), 6).t(0, 2.472, 0) + me(ringe(2.425, .020, .004, .008, HG), HG), 'Nadel')
