"""Skins des Rangs selten."""
from besenwesen import *


def ketten(KE, w): return KE[int(((w % TAU) / TAU) * len(KE)) % len(KE)]


@besen('selten', 1, 'Eisvogel', '#20b8ff', fq=.3, note='Ein Eisvogel schießt über den Bach: langer Schnabel, türkise Schwingen, die im Sturzflug anliegen, Rohrkolben am Stiel und ein Fisch, der hinterherspringt.')
def _(a):
    R = grund(a, 'eiche', '#6a5a3a', .15, dict(c='#0a6a98', rand='#ff9a40', stoff='leder', randstoff='metall', muster='raute', nieten='#ffc080', g=.3), dict(c='#ff9a48', riemen='#12465a', zier='#30d0ff'), bogen=(.26, .06), bis=3.3)
    for i in range(nq(12, 10, 6)): w = i * 2.4; y = .85 + 1.7 * ((i * .37) % 1); a += blatt1(ri(w, R(y), y), ri(w, .35, 1), .62, .05, ('#2f6a2a', '#a8c850'), ri(w), 'lanze', i)
    for i, (w, y) in enumerate(((2.2, 1.1), (.9, 1.35), (1.9, 1.7))): p = ri(w, R(y), y); q = p + ri(w, .26, .62); k = a.kn(f'Rohr{i}', p, ruhe=dict(r=[(X_, 5, 2, i * .2)]), auf=dict(r=[(X_, 18)])); d = norm(q - p); a.teil(rohr(kurve([p, p + ri(w, .10, .3), q]), .012, 4, 'blatt', '#7a9a40') + gl(setz(dreh([(0, -.02), (.040, .0), (.044, .20), (.036, .26), (.010, .28), (.006, .36), (0, .37)], nq(12, 9, 6) / S.q, 'samt', '#6a3a1c'), q, d), 0), k)
    k = vogelkopf(a, 'Kopf', B3(0, 3.42, .02), 3.1, oben='#1090d0', unten='#ff9a48', schnabel=('#4a4a58', '#1c1c26'), auge='#201008', haken=.02, lang=2.5, kamm='#50e0ff', g=.5, bart='#0a4a90')
    for j in range(3):
        n = nq(12, 11, 7); y = 3.28 - .30 * j
        for i in range(n): w = (i + .5 * (j % 2)) * TAU / n; u = sin(w) < -.2; a.teil(gl(feder(ri(w, .125 - .012 * j, y + .1), ri(w, .16, -1), ri(w), .42, .13, ('#e07018', '#ffc080') if u else ('#0868b0', '#50e8ff'), '#c0f8ff', .10, n=nq(10, 6, 3), seed=i + j * 9), .5), 'Stab')
    for q in (1, -1): federfluegel(a, 'Schwinge', q, B3(q * .09, 2.72, .04), 1.35, schwung=('#0a4a9a', '#30c0f0'), deck=('#18a0d8', '#80f8ff'), kiel='#c0f8ff', haut='#1080c0', nh=(9, 8, 5), breit=.25, laenge=.72, hoch=.16, vor=-.02, g=.5, lagen=2, b=dict(idle=(12, 5), fahrt=(6, 7), kraft=52, fege=40, ruhe=4))
    zwinge(a, '#ffa050', stein=('#0a70c0', '#a0f8ff')); w0, KE, en = reisig(a, -1.5, 1.7, .34, n=(110, 74, 32), farben=('#0a3050', '#1878a8', '#60d8f0'), stoff='horn', form=SCHLANK, wirr=.5, g=.35, seed=31)
    for i in range(nq(14, 12, 7)): n = nq(14, 12, 7); w = (i + .5) * TAU / n; f = feder(ri(w, .15, -1.52), ri(w, .20, -1), ri(w), 1.75 - .3 * (i % 2), .25, [('#0860b0', '#40e0ff'), ('#1898d0', '#a0fff8'), ('#e07018', '#ffc890')][i % 3], '#d0ffff', .15, n=nq(20, 12, 6), seed=i + 60, schlitz=3); a.entlang(gl(f, .5), ketten(KE, w))
    # Fisch springt nebenher
    kf = a.kn('Fisch', (.62, 1.7, -.35), extra={n: (lambda t, z=z: dict(t=np.stack([0 * t, .5 * sin(TAU * t * z), .55 * np.abs(cos(TAU * t * z)) - .1], 1), r=[(X_, 50 * cos(TAU * t * z))], s=np.where(cos(TAU * t * z) > -.2, 1, .004))) for n, z in (('Idle', 2), ('Ladung', 1), ('Wirken', 1))})
    fi = kugel(.085, 14, 'schuppe', '#ffffff').s_(.55, 2.1, 1); fi.C = fi.C * misch('#d0e8f0', '#4080a0', np.clip(fi.P[:, 2] / .085 * .5 + .5, 0, 1)); a.teil(ort(gl(fi, .8) + flosse((0, -.15, 0), (0, -1, 0), .16, .20, ('#4080a0', '#c0f0ff'), Z_, 5, .02, gabel=.5, n=(6, 5, 3)) + flosse((0, .03, .07), (0, -.6, 1), .09, .12, ('#4080a0', '#c0f0ff'), Y_, 4, .01, n=(5, 4, 3)) + summe(auge((q * .036, .115, .025), .015, '#fff0a0', '#000000', (q, .2, .1)) for q in (1, -1)), (.62, 1.7, -.35)), kf)


@besen('selten', 2, 'Flusslibelle', '#40ffb8', fq=.3, note='Der ganze Besen ist eine Libelle: riesige Facettenaugen, gegliederter Leib und vier schimmernde Flügel, die in Fahrt surren.')
def _(a):
    a.biegung = standardbogen(.20, .10); ring_ = lambda y: np.exp(-((((y + 12.0) % .42) - .21) / .03) ** 2); D = [(.095, -1.2), (.110, -.7), (.112, .7), (.125, 1.4), (.160, 1.9), (.215, 2.35), (.215, 2.75), (.150, 3.05), (.110, 3.2)]; R = rad(D); st = schaft(D, 'lack', '#ffffff', 34, fein=6, mod=lambda w, y: 1 - .07 * ring_(y)); y = st.P[:, 1]; st.C = st.C * misch('#0a7a78', '#50ffb0', .5 + .5 * sin(y * 4 + st.P[:, 2] * 6)) * (1 - .55 * ring_(y))[:, None]; a += gl(st, .85)
    a += summe(gl(rohr(kurve([ri(OBEN + q * .5, R(y) * 1.0, y) for y in np.linspace(1.5, 2.9, 6)]), lambda t: .020 * sin(pi * min(1, t + .1)), 5, 'lack', '#0a2a30'), .7) for q in (1, -1))
    sattel(a, '#12585a', '#70ffc8', 'leder', 'metall', muster='streif', nieten='#a0ffe0', z0=.125, g=.4); buegel(a, '#70e8c0', '#0c3a40', zier='#40ffb8')
    # Kopf mit Facettenaugen
    k = a.kn('Kopf', (0, 3.20, 0), ruhe=dict(r=[(Y_, 9, 2, 0), (Z_, 6, 1, .2)]), auf=dict(r=[(X_, 6)]), stoss=dict(r=[(Y_, 40)]), lenk=KOPFLENK); m = gl(kugel(.15, 18, 'lack', '#2ab888').s_(1.1, .9, 1).t(0, 3.36, -.02), .8) + gl(dorn(kurve([(0, 3.44, -.08), (0, 3.54, -.12), (0, 3.55, -.18)]), .06, .02, 9, 'lack', ('#ffd860', '#a08020'), 1, rille=0), .5)
    def aug(q):
        t = kug(nq(90, 60, 24)); e = kugel(.185, nq(24, 18, 11) / S.q, 'weiss', '#ffffff').s_(.92, 1, 1.05); e.C = misch('#7a1040', '#0a9a78', np.clip(e.P[:, 2] / .19 * .5 + .5, 0, 1)) * (.55 + .30 * np.abs(sin(e.P[:, 0] * 90) * sin(e.P[:, 1] * 90 + e.P[:, 2] * 60)))[:, None]; return gl(e, .95).t(q * .150, 3.40, .06) + kugel(.030, 8, 'weiss', '#d0fff0').stoff('leucht').t(q * .20, 3.50, .17)
    a.teil(m + aug(1) + aug(-1) + summe(gl(kugel(.030, 8, 'lack', '#ffd860').t(x, 3.52, .13), .8) for x in (0,)) + summe(rohr(kurve([(q * .04, 3.50, .15), (q * .08, 3.62, .26), (q * .13, 3.78, .28)]), .007, 4, 'horn', '#0a2a30') for q in (1, -1)), k)
    # vier Flügel
    U = np.array([(0, .02), (.25, .10), (.75, .17), (1.25, .20), (1.62, .13), (1.72, 0), (1.60, -.13), (1.10, -.20), (.60, -.16), (.20, -.07)])
    for i, (y, sp, w0) in enumerate(((2.68, 1.0, 14), (2.32, .92, -12))):
        for q in (1, -1):
            s = f'Fluegel{i}' + ('r' if q > 0 else 'l'); p = B3(q * .10, y, .16); k = a.kn(s, p, extra={n: (lambda t, q=q, z=z, A=A, i=i: dict(r=[(Y_, -q * (6 + A * sin(TAU * (t * z + .25 * i))))])) for n, z, A in (('Idle', 24, 20), ('Ladung', 13, 30), ('Wirken', 6, 40))}, lenk=dict(k=(Y_, 14), s=(X_, 8), z=.3), auf=dict(r=[(Z_, -q * 10)])); X = norm(B3(q, sin(np.radians(w0)), .10)); Y = norm(np.cross(Z_, X)) * q
            m = lappen(U * [sp, 1.15], p, X, Y if q > 0 else Y, '#20c0a8', '#a0fff0', '#0a4a50', 'fahne', .6, .02, 'leucht' if False else None, mitte=(.7, 0)); m.C = m.C * misch('#60ffd0', '#c090ff', np.clip(np.abs(m.P[:, 0] - p[0]) / 1.7, 0, 1)); a.teil(m, k)
            V = lambda x, z: p + X * x * sp + Y * z * 1.15 + B3(0, 0, .012); a.teil(summe(rohr(kurve([V(.05, 0), V(.6, z1), V(1.2 + .25 * (abs(z1) < .1), z2)]), .0065, 3, 'horn', '#0a4a50') for z1, z2 in ((.10, .15), (.02, .02), (-.08, -.12))) + (summe(rohr([V(x, -.12), V(x + .04, .14)], .004, 3, 'horn', '#0a4a50') for x in np.linspace(.3, 1.4, 9)) if S.art != 'q' else M()) + lappen(np.array([(0, 0), (.10, .02), (.10, .06), (0, .05)]), V(1.36, .09), X, Y, '#ffe060', '#ffe060', None, 'lack', .8), k)
    for q in (1, -1):
        for j in range(3): y = 2.75 - .28 * j; P = kurve([(q * .12, y, -.13), (q * .28, y + .06, -.30), (q * .20, y + .14, -.44)]); a += gl(dorn(P, .020, .008, 5, 'horn', ('#0a2a30', '#2a6a60'), 2, rille=0), .6)
    # Hinterleib in Gliedern, daran Schilfgras
    a += me(ringe(-1.18, .110, .020, .03, '#70ffc8'), '#70ffc8'); w0, KE, en = reisig(a, -1.24, 1.9, .30, n=(130, 88, 38), farben=('#0c3a34', '#1f9a78', '#a0ffd8'), stoff='horn', form=SCHLANK, wirr=.4, g=.4, seed=32)
    for i in range(nq(12, 10, 6)): n = nq(12, 10, 6); w = (i + .5) * TAU / n; f = lambda u, v, w=w: np.stack([cos(w) * (.12 + .30 * sin(v * 2.4)), -1.25 - 2.0 * v, sin(w) * (.12 + .30 * sin(v * 2.4))], -1) + ri(w + pi / 2)[None, None] * ((u - .5) * .22 * sin(pi * np.clip(v * .92 + .06, 0, 1)) ** .7)[..., None]; m = flaeche(f, 4 / S.q, nq(16, 10, 6) / S.q, 'fahne', '#ffffff', dick=0, col=lambda u, v: misch('#107a78', '#90ffe0', v.ravel()).reshape(*u.shape, 3)); a.entlang(gl(m, .6), ketten(KE, w))
    kreisend(a, 'Tau', -2.0, .62, nq(6, 6, 4), lambda i: facetten([(0, -.05, 0), (.036, 0, 0), (0, .05, 1)], 6, '#20e0b0', '#e0fff8', seed=i), (.08, .5), w0)


@besen('selten', 3, 'Wolkenbruch', '#90b8ff', fq=.3, note='Vorn ein Regenschirm, der sich in voller Fahrt schließt, hinten eine Gewitterwolke, aus der es regnet und blitzt.')
def _(a):
    R = grund(a, 'nuss' if False else 'eiche', '#4a3424', .35, dict(c='#2a4a8a', rand='#c8d8f0', stoff='leder', randstoff='metall', muster='raute', nieten='#e0ecff', knopf=('#2060c0', '#c0e8ff'), g=.35), dict(c='#d0dcf0', riemen='#22304a', zier='#70b0ff'), bogen=(.22, .04), bis=3.72, r=.088, dick=(1.12, 1.05, .70))
    a += me(ringe(.80, .098, .014, .04, SI), SI) + me(ringe(1.72, .085, .018, .06, SI), SI) + me(dreh([(.05, 3.60), (.045, 3.80), (.022, 3.98), (.008, 4.22), (0, 4.23)], nq(12, 9, 6) / S.q, 'metall', SI), SI)
    # Schirm: acht Felder, jede Rippe ein Knochen
    n = 8; H = B3(0, 3.62, 0); L = 1.18; al = np.radians(58)
    schieb = a.kn('Schieber', (0, 2.6, 0), auf=dict(t=(0, -.42, 0)), stoss=dict(t=(0, .42, 0))); a.teil(me(ringe(2.62, .078, .018, .06, SI), SI) + me(ringe(2.55, .082, .014, .02, SI), SI), schieb); KN = []
    for i in range(n): w = i * TAU / n + pi / 8; KN.append(a.kn(f'Rippe{i}', H, ruhe=dict(r=[(aus(w), 3, 2, i / n)]), auf=dict(r=[(aus(w), 40)]), stoss=dict(r=[(aus(w), -46)]), extra={'Ladung': lambda t, w=w, i=i: dict(r=[(aus(w), 2.5 * sin(TAU * (t * 6 + i * .3)))])}))
    pkt = lambda w, v: H + ri(w, sin(al) * L * v, -cos(al) * L * v + .17 * L * (v ** 2 - v) * 0) + B3(0, .10 * L * sin(pi * v) , 0)
    for i in range(n):
        w0, w1 = i * TAU / n + pi / 8, (i + 1) * TAU / n + pi / 8; P0, P1 = [np.array([pkt(w, v) for v in np.linspace(0, 1, nq(9, 7, 5))]) for w in (w0, w1)]
        fn = lambda u, v, P0=P0, P1=P1: (lambda A, B: (A * (1 - u)[..., None] + B * u[..., None]) + B3(0, 1, 0) * ((.10 * v ** 6 * sin(pi * u)))[..., None])(*[np.stack([np.interp(v, np.linspace(0, 1, len(Q)), Q[:, j]) for j in range(3)], -1) for Q in (P0, P1)])
        m = gl(flaeche(fn, nq(7, 5, 4) / S.q, nq(9, 7, 5) / S.q, 'samt', '#ffffff', dick=0), .1); r = np.linalg.norm(m.P[:, [0, 2]], axis=1) / (sin(al) * L); m.C = m.C * (misch('#16307a', '#4a80d8', np.clip(r, 0, 1)) if i % 2 else misch('#5a88d8', '#e0ecff', np.clip(r, 0, 1))); A, B = KN[i], KN[(i + 1) % n]
        a.netze.append([m, ([A, B], lambda Q, w0=w0: (lambda u: np.stack([1 - u, u], 1))(np.clip(((np.arctan2(Q[:, 2], Q[:, 0]) - w0) % TAU) / (TAU / n), 0, 1) * ((np.arctan2(Q[:, 2], Q[:, 0]) - w0) % TAU < pi)))])
        a.teil(me(rohr(P0 - B3(0, .012, 0), .010, 4, 'metall', SI), SI) + me(kugel(.022, 7, 'metall', SI).t(*pkt(w0, 1.0)), SI), KN[i]); ks = a.kn(f'Strebe{i}', pkt(w0, .52) - B3(0, .02, 0), KN[i], auf=dict(r=[(aus(w0), -66)]), stoss=dict(r=[(aus(w0), 70)])); a.teil(me(rohr([pkt(w0, .52) - B3(0, .02, 0), B3(0, 2.66, 0) + ri(w0, .08)], .008, 3, 'metall', SI), SI), ks)
    # Schweif: Gewitterwolke
    zwinge(a, SI, stein=('#2060c0', '#c0e8ff')); w0, KE = schweifknochen(a, -1.55, 1.6, .5)[0], [[f'R{i}_{j}' for j in range(nq(3, 3, 2))] for i in range(nq(8, 8, 6))]
    kw = a.kn('Wolke', (0, -2.2, 0), w0, ruhe=dict(s=[((.04, -.03, .04), 2, 0)]), stoss=dict(s=1.2)); a.teil(ort(wolke(.62, 15, '#e8f0ff', 4, 1.0, '#4a5a80'), (0, -2.15, .05)) + ort(wolke(.36, 9, '#c0cce8', 7, 1.0, '#3a4668'), (.12, -2.85, -.02)), kw)
    kb = a.kn('Blitz', (0, -2.3, -.3), w0, auf=dict(s0=.004, s=1), stoss=dict(s=1.5), extra={'Ladung': lambda t: dict(s=np.where(np.sin(TAU * t * 7) > .1, 1, .3)), 'Idle': lambda t: dict(s=np.where(np.sin(TAU * t * 9) > .93, 60, 1))}); a.teil(summe(blitz((x, y, -.25), (x * 2.2, y - .55, -.75), .10, '#fff0a0', i, .3, 6) for i, (x, y) in enumerate(((.15, -2.1), (-.2, -2.4), (.05, -2.8)))) + blitz((0, -2.7, 0), (.1, -3.9, .1), .12, '#c0e0ff', 5, .3, 7), kb)
    for i in range(nq(26, 20, 11)): w = i * 2.4; r = .12 + .36 * np.sqrt((i + .5) / nq(26, 20, 11)); p = B3(cos(w) * r, -2.2 - .55 * sin(w), -.32); kt = a.kn(f'Tropfen{i}', p, w0, extra={nn: (lambda t, i=i, z=z: (lambda f: dict(t=np.stack([0 * f, -.35 * f, -.95 * f], 1), s=np.clip(sin(pi * f) * 1.6, .004, 1)))((t * z + i * .37) % 1)) for nn, z in (('Idle', 8), ('Ladung', 3), ('Wirken', 2))}); a.teil(facetten([(0, -.07, 0), (.022, .0, 0), (.016, .025, 0), (0, .035, 0)], 5, '#5aa0ff', '#e0f4ff', seed=i).r(90, 0, 0).t(*p) if False else ort(facetten([(0, -.035, 0), (.020, -.012, 0), (.014, .02, 0), (0, .075, 0)], 5, '#3a80f0', '#e0f4ff', seed=i).r(90, 0, 0), p), kt)


@besen('selten', 4, 'Papierdrache', '#ff6a5a', fq=.3, note='Ein bunter Lenkdrachen trägt den Besen. Hinten flattern lange Schleifenbänder, ein Schwarm gefalteter Kraniche schlägt mit den Flügeln.')
def _(a):
    R = grund(a, 'eiche', '#e0b878', .3, dict(c='#f8f0e0', rand='#e83a40', stoff='samt', randstoff='seil', muster='raute', w=(.42, .20), heck=.10, g=0), dict(c='#40a0e0', riemen='#e83a40', art='metall', zier='#ffd040'), bogen=(.20, .05), bis=3.95, r=.085); a += gl(kugel(.088, nq(18, 14, 9) / S.q, 'eiche', '#c89858').s_(1, .7, 1).t(0, 3.93, 0), .3)
    FB = ['#e83440', '#ff9a20', '#ffd830', '#30b860', '#2890e8', '#9048d0']
    # Drachen: Raute aus vier Feldern mit Rippen, leicht gewölbt; Flügelspitzen federn
    V, HI, SE, Z0 = 4.30, 1.70, 1.42, .16; q0 = B3(0, 3.35, Z0)
    for q in (1, -1):
        s = 'r' if q > 0 else 'l'; k0 = a.kn('Segel' + s, (0, 3.2, Z0), ruhe=dict(r=[(Y_, -q * 5, 3, 0)]), auf=dict(r=[(Y_, -q * 9)]), stoss=dict(r=[(Y_, q * 26)]), extra={'Ladung': lambda t, q=q: dict(r=[(Y_, -q * 3.5 * sin(TAU * t * 9))])}, lenk=dict(k=(Y_, 14), s=(X_, 6), z=.3)); k1 = a.kn('Spitze' + s, (q * .75, 3.2, Z0 + .1), k0, ruhe=dict(r=[(Y_, -q * 7, 3, -.15)]), extra={'Ladung': lambda t, q=q: dict(r=[(Y_, -q * 7 * sin(TAU * (t * 9 - .15)))])})
        def pt(u, v):   # u: Mitte -> Spitze, v: hinten -> vorn
            yv, yh = V + (3.35 - V) * u, HI + (3.35 - HI) * u; return np.stack([q * SE * u, yh + (yv - yh) * v, Z0 + .26 * u ** 1.4 + .10 * sin(pi * v) * (1 - u)], -1)
        def bahn(f0, f1, vorn, c):
            Y1 = V if vorn else HI; nu_ = nq(12, 9, 5)
            def fn(u, v): f = f0 + (f1 - f0) * v; x = f * u; yy = 3.35 + (Y1 - 3.35) * f * (1 - u); w = np.clip((yy - HI) / (V - HI), 0, 1); return np.stack([q * SE * x, yy, Z0 + .26 * x ** 1.4 + .10 * sin(pi * w) * (1 - x)], -1)
            return flaeche(fn, nu_ / S.q, 3 / S.q, 'samt', c, dick=0)
        FF = [0, .2, .42, .64, .84, 1.0]
        for i in range(5):
            for vo in (True, False): a.entlang(gl(bahn(FF[i], FF[i + 1], vo, FB[i] if vo else FB[(i + 1) % 6]), .1), [k0, k1])
        for A_, B_ in (((0, V), (1, 3.35)), ((0, HI), (1, 3.35))): P = np.stack([q * SE * (t := np.linspace(0, 1, nq(9, 7, 5))), A_[1] + (B_[1] - A_[1]) * t, Z0 + .26 * t ** 1.4 + .01], 1); a.entlang(rohr(P, .018, 5, 'seil', '#fff8f0'), [k0, k1])
        t = np.linspace(0, 1, nq(9, 7, 5)); a.entlang(gl(rohr(np.stack([q * SE * t, 3.35 + 0 * t, Z0 + .26 * t ** 1.4 - .025], 1), .020, 5, 'eiche', '#c89858'), .3), [k0, k1])
        e = B3(q * SE, 3.35, Z0 + .26); [wimpel(a, f'Zipfel{s}{j}_', e, .85 - .2 * j, .10, (FB[j], FB[j + 3]), k1, 3, d=(q * .25, -1, -.12 + .2 * j), ph=.2 * j + .1 * q, kraft=.7) for j in range(2)]
    a += gl(rohr([(0, HI, Z0 + .01), (0, V, Z0 + .01)], .022, 6, 'eiche', '#c89858'), .3) + kreuzband(3.28, 3.42, lambda y: .115, .5, .014, 'seil', '#e83a40', 4) + kreuzband(1.70, 1.84, lambda y: .110, .5, .014, 'seil', '#e83a40', 4)
    # lachendes Gesicht
    zz = lambda x, y: B3(x, y, Z0 + .26 * (abs(x) / SE) ** 1.4 + .125); a += summe(gl(kugel(.075, 12, 'lack', '#201828').s_(1, 1.3, .25).t(*zz(q * .22, 3.42)), .6) + gl(kugel(.07, 10, 'samt', '#ff8a90').s_(1, .7, .2).t(*zz(q * .40, 3.22)), 0) + kugel(.02, 6, 'weiss', '#ffffff').stoff('leucht').t(*(zz(q * .22, 3.42) + B3(.02, .04, .02))) for q in (1, -1)) + gl(rohr([zz(x, 3.10 + .9 * x * x * 1.6) for x in np.linspace(-.24, .24, 9)], .018, 5, 'lack', '#201828'), .5)
    # Schleifenbänder
    bund(a, -1.36, .115, 'seil', '#e83a40', n=5); w0, KE, en = reisig(a, -1.30, 1.45, .30, n=(110, 74, 32), farben=('#b88a48', '#e8c080', '#fff0c8'), stoff='blatt', wirr=1.0, seed=34)
    for i in range(6):
        w = i * TAU / 6 + .3; c = (FB[i], FB[(i + 2) % 6]); p = ri(w, .16, -1.55); ks = wimpel(a, f'Band{i}_', p, 2.35 - .3 * (i % 2), .12, c, w0, 5, d=ri(w, .20, -1), ph=i * .17, quer=ri(w + pi / 2), kraft=.8)
        for j in (1, 2, 3):
            o = p + norm(ri(w, .20, -1)) * (.47 - .06 * (i % 2)) * (j + .02); X = ri(w + pi / 2); a.teil(summe(lappen(np.array([(0, 0), (.10, .07), (.20, .08), (.20, -.08), (.10, -.07)]) * [q, 1], o, X, Y_, FB[(i + j) % 6], FB[(i + j + 1) % 6], '#fff8f0', 'samt', .1, .02) for q in (1, -1)) + kugel(.030, 7, 'samt', '#fff8f0').t(*o), f'Band{i}_{j}')
    # Origami-Kraniche
    def kranich(nm, p, s, c, eltern):
        k = a.kn(nm, p, eltern, ruhe=dict(t=[((0, 0, .07), 3, p[0])], r=[(Z_, 7, 2, p[1])])); T = lambda L: (lambda P: (lambda f: (lambda q: q)(M(P, np.repeat(f, 3, 0), uv('bluete', P[:, 0], P[:, 1]), None, None, np.arange(len(P)).reshape(-1, 3))))(norm(np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]))))(np.asarray(L, float).reshape(-1, 3) * s + p)
        def dop(L, f): L = np.asarray(L, float).reshape(-1, 3, 3); m = T(L) + T(L[:, ::-1]); m.C = np.repeat(lin(f)[None], len(m.P), 0) * np.repeat(np.random.default_rng(3).uniform(.8, 1.12, len(m.P) // 3), 3)[:, None]; return gl(m, .1)
        a.teil(dop([[(0, .16, .02), (.05, 0, .06), (0, 0, -.08)], [(0, .16, .02), (0, 0, -.08), (-.05, 0, .06)], [(0, -.16, .02), (0, 0, -.08), (.05, 0, .06)], [(0, -.16, .02), (-.05, 0, .06), (0, 0, -.08)], [(0, .10, .0), (0, .30, .20), (.02, .16, .04)], [(0, .10, .0), (-.02, .16, .04), (0, .30, .20)], [(0, .30, .20), (0, .40, .13), (.012, .29, .17)], [(0, -.10, .0), (.02, -.16, .04), (0, -.34, .18)], [(0, -.10, .0), (0, -.34, .18), (-.02, -.16, .04)]], c), k)
        for q in (1, -1): f = a.kn(nm + ('r' if q > 0 else 'l'), np.asarray(p, float) + B3(q * .03, 0, .05) * s, k, extra={n_: (lambda t, q=q, z=z: dict(r=[(Y_, -q * (8 + 34 * sin(TAU * (t * z + p[1]))))])) for n_, z in (('Idle', 10), ('Ladung', 5), ('Wirken', 3))}); a.teil(dop([[(q * .03, .13, .05), (q * .34, .02, .12), (q * .03, 0, .06)], [(q * .03, 0, .06), (q * .34, .02, .12), (q * .03, -.13, .05)]], c), f)
    for i in range(nq(6, 5, 4)): w = i * TAU / 5 + .4; kranich(f'Kranich{i}', ri(w, .74 + .12 * (i % 2), -1.7 - .42 * i), 1.0 - .06 * i, ['#ffffff', FB[0], FB[4], FB[2], FB[3], FB[5]][i], 'Stab')


@besen('selten', 5, 'Uhrwerk', '#ffb868', fq=.3, note='Messing, Kupfer und Dampf: ein Uhrgesicht mit laufenden Zeigern, Zahnräder am Stiel, ein Aufziehschlüssel und Kessel mit Auspuffrohren.')
def _(a):
    a.biegung = standardbogen(.16, .03); ME, KU, DU_ = '#f0c060', '#e8a47c', '#7a5a30'; pr = [(.085, -1.2), (.100, -.9), (.102, .7), (.090, .8), (.090, 2.9), (.10, 3.0)]; R = rad(pr); a += me(schaft(pr, 'metall', DU_, 26, fein=2), '#9a7440') + zierband(.70, .84, .112, .112, ME) + summe(me(ringe(y, .092, .014, .030, KU), KU) for y in (1.5, 2.2, 2.9))
    for q in (1, -1): a += me(rohr(kurve([(q * .09, .80, -.05), (q * .19, 1.0, -.07), (q * .19, 2.5, -.05), (q * .16, 2.85, 0), (q * .22, 3.12, .0)]), .034, nq(9, 7, 5) / S.q, 'metall', KU), KU) + summe(me(ort(ringe(0, .034, .012, .03, ME), (q * .19, y, -.06)), ME) for y in (1.25, 1.85, 2.35))
    sattel(a, '#5a3020', ME, 'leder', 'metall', muster='raute', nieten=ME, knopf=('#c06010', '#ffe0a0'), g=.3); buegel(a, ME, '#4a2818', zier='#ffb040')
    for i, (y, x, r, z, v, c) in enumerate(((1.05, .02, .24, 14, .10, ME), (1.42, -.04, .17, 10, -.14, KU), (1.72, .05, .20, 12, .1167, ME), (2.08, -.02, .22, 13, -.1077, '#c8a050'), (2.42, .06, .16, 9, .1556, KU))):   # Räderwerk über dem Stiel, waagrecht
        k = a.kn(f'Rad{i}', (x, y, .15 + .03 * (i % 2)), dreh=(Z_, v, v, v * 6, v * 14)); a.teil(ort(zahnrad(r, z, .036, c, speichen=4 if S.art == 'q' else 5).r(90, 0, 0), (x, y, .15 + .03 * (i % 2))), k); a += me(rohr([(x, y, .05), (x, y, .20)], .022, 6, 'metall', ME), ME)
    # Uhr als Bug
    p = B3(0, 3.42, .05); d = norm(B3(0, .55, .84)); k = a.kn('Uhr', p, ruhe=dict(r=[(X_, 3, 2, 0)]), auf=dict(r=[(X_, 8)]), stoss=dict(s=1.12), lenk=KOPFLENK); W = lambda m: setz(m, p, d); a += me(rohr(kurve([(0, 2.95, 0), (0, 3.2, -.02), (0, 3.36, -.02)]), .085, 12, 'metall', ME), ME)
    zi = dreh([(0, .05), (.40, .05), (.42, .045)], nq(36, 28, 16) / S.q, 'horn', '#fff4dc', hart=30); a.teil(W(me(dreh([(0, -.14), (.26, -.14), (.40, -.08), (.47, .0), (.50, .05), (.47, .10), (.42, .09), (.41, .05)], nq(44, 30, 18) / S.q, 'metall', ME, hart=50), ME) + gl(zi, .4) + summe(me(quader(.016 if i % 3 else .028, .012, .055 if i % 3 else .085, 'metall', .003, c='#3a2410').t(0, .055, .35).r(0, i * 30, 0), '#3a2410') for i in range(12)) + me(ringe(.052, .22, .006, .008, '#8a6430'), '#8a6430')), k)
    P0 = None; rot_ = lambda v: dict(dreh=(d, -v, -v, -v * 5, -v * 12))
    for nm, l, b, v in (('Minute', .33, .024, .10), ('Stunde', .22, .034, .0083)): kk = a.kn(nm, p, k, **rot_(v)); a.teil(W(me(platte(np.array([(-b * .6, -.06), (b * .6, -.06), (b, l * .55), (0, l), (-b, l * .55)]), .012, .003, 'metall', '#1a1430').t(0, .066, 0) if False else quader(b, .010, l, 'metall', .003, c='#2a1a40').t(0, .068, l * .42), '#2a1a40')), kk)
    a.teil(W(me(kugel(.035, 10, 'metall', ME).s_(1, .6, 1).t(0, .075, 0), ME)), k); ku_ = a.kn('Unruh', p, k, extra={'Idle': lambda t: dict(r=[(d, 28 * sin(TAU * t * 8))]), 'Ladung': lambda t: dict(r=[(d, 40 * sin(TAU * t * 7))])}); a.teil(W(zahnrad(.13, 9, .016, KU, speichen=3, nab=.2).t(0, .058, -.18)), k)
    for q in (1, -1):   # Glocken des Weckers
        g_ = p + d * .0 + B3(q * .30, .22, .0) * 1.0 + np.cross(X_, d) * -.0; kg = a.kn('Glocke' + ('r' if q > 0 else 'l'), p, k, extra={'Ladung': lambda t, q=q: dict(r=[(d, 4 * sin(TAU * t * 9 + q))])}); a.teil(W(me(dreh([(0, .0), (.06, -.004), (.12, -.05), (.135, -.10), (.12, -.10), (.0, -.06)][::-1], nq(18, 14, 9) / S.q, 'metall', KU).r(90, 0, 0).r(0, q * -34, 0).t(q * .30, -.02, .53) if False else ort(dreh([(.135, -.10), (.12, -.05), (.06, -.004), (0, 0)], nq(18, 14, 9) / S.q, 'metall', KU).r(90, 0, 0).r(0, q * 34, 0), (q * .34, 0, -.56)), KU)), kg)
    # Aufziehschlüssel auf dem Rücken hinter dem Sattel
    y = -.98; k = a.kn('Schluessel', (0, y, .1), dreh=(Z_, .16, .16, 1.0, 3)); a.teil(ort(me(rohr([(0, 0, 0), (0, 0, .32)], .030, 8, 'metall', ME) + rohr(np.stack([np.sin(t := np.linspace(0, TAU, nq(26, 20, 12) + 1)[:-1]) * .24, 0 * t, .45 + sin(2 * t) * .0 + cos(t) * .10 * (1 + 0 * t)], 1) * [1, 1, 1], .030, nq(8, 6, 5) / S.q, 'metall', ME, geschlossen=True), ME), (0, y, .10)), k)
    # Kessel und Rohre
    a += me(dreh(spline([(.10, -1.14), (.22, -1.20), (.27, -1.34), (.27, -1.86), (.22, -2.0), (.12, -2.06)], nq(4, 3, 2)), nq(36, 28, 16) / S.q, 'metall', KU, hart=40), KU) + summe(me(ringe(yy, .272, .016, .04, ME), ME) for yy in (-1.36, -1.60, -1.84)) + summe(me(kugel(.020, 7, 'metall', ME).t(*ri(w, .285, yy)), ME) for yy in (-1.36, -1.84) for w in np.arange(nq(12, 10, 6)) * TAU / nq(12, 10, 6))
    a += setz(dreh([(0, .02), (.09, .02), (.11, .0), (.11, .05), (.09, .05), (.085, .03)], nq(18, 14, 9) / S.q, 'metall', ME), ri(OBEN, .27, -1.60), ri(OBEN)).f(ME, 1) + setz(kugel(.085, 12, 'weiss', '#ff9020').s_(1, .25, 1).stoff('leucht'), ri(OBEN, .29, -1.60), ri(OBEN))
    w0 = a.kn('R', (0, -1.95, 0), lenk=dict(k=(Z_, 10), s=(X_, 8), z=.6))
    for i in range(7):
        w = i * TAU / 6 if i else 0; r0 = .15 if i else 0; l = 1.35 + .28 * (i % 2) if i else 1.7; ks = a.kn(f'Rohr{i}', ri(w, r0, -1.95), w0, ruhe=dict(r=[(aus(w), 2, 3, i * .2)]), auf=dict(r=[(aus(w), 9 if i else 0)]), stoss=dict(s=(1.15, .9, 1.15)), extra={'Ladung': lambda t, w=w, i=i: dict(r=[(aus(w), 3 * sin(TAU * (t * 10 + i * .3)))])}); P = kurve([ri(w, r0, -1.92), ri(w, r0 * 1.7, -1.92 - l * .4), ri(w, r0 * 2.1, -1.92 - l)]); a.teil(me(rohr(P, lambda t: .052 + .012 * t, nq(12, 9, 6) / S.q, 'metall', [KU, ME, '#b8a080'][i % 3]), [KU, ME, '#b8a080'][i % 3]) + setz(me(dreh([(.066, 0), (.10, .14), (.105, .15), (.085, .14), (.05, .02)], nq(14, 10, 7) / S.q, 'metall', ME), ME), P[-1], P[-1] - P[-2]) + summe(setz(me(ringe(0, .056, .012, .03, ME), ME), P[int(len(P) * f)], P[int(len(P) * f)] - P[int(len(P) * f) - 1]) for f in (.35, .7)), ks)
        kf = a.kn(f'Glut{i}', P[-1], ks, auf=dict(s0=(.3, .1, .3), s=1), stoss=dict(s=1.5), extra={'Ladung': lambda t, i=i: dict(s=1 + .18 * sin(TAU * (t * 8 + i * .27)))}); a.teil(flammen(P[-1], P[-1] - P[-2], .95, .22, '#ff9a30', 2, 0, i), kf)
    for q in (1, -1): kd = a.kn('Ventil' + ('r' if q > 0 else 'l'), ri(OBEN + q * .75, .28, -1.5), ruhe=dict(t=[((0, 0, .03), 6, q * .25)]), extra={'Ladung': lambda t, q=q: dict(t=np.stack([0 * t, 0 * t, .05 * np.abs(sin(TAU * t * 6 + q))], 1))}); a.teil(setz(me(dreh([(.03, 0), (.03, .12), (.055, .13), (.055, .17), (0, .19)], 10 / S.q, 'metall', ME), ME), ri(OBEN + q * .75, .26, -1.5), ri(OBEN + q * .75)), kd)


@besen('selten', 6, 'Harfenklang', '#ffd890', fq=.35, note='Vorn wächst aus dem Stiel eine goldene Harfe. Ihre Saiten schwingen, in Fahrt fliegen Noten heraus, und der Schweif ist aus Seidenbändern.')
def _(a):
    R = grund(a, 'eiche', '#f0e0c0', .4, dict(c='#2a3a7a', rand=GO, stoff='samt', randstoff='metall', muster='raute', nieten=GO, knopf=('#3060d0', '#d0e8ff'), g=.1), dict(c=GO, riemen='#3a2a50', zier='#a0c8ff'), bogen=(.10, .05), bis=3.75, kappe=False)
    a += zierband(.72, .92, R(.8) + .012, None, GO) + summe(me(rohr(helix(.95, 3.0, lambda y: R(y) + .005, 1.8, n=nq(60, 40, 18), ph=s / 2), lambda t: .013 * (.4 + .6 * sin(t * pi)), 5, 'metall', GO), GO) for s in range(2))
    # Harfe: Säule vorn, geschwungener Hals, Resonanzkörper = Stiel
    S1 = kurve([(0, 3.66, .02), (0, 3.86, .40), (0, 3.90, .90), (0, 3.78, 1.36), (0, 3.94, 1.62), (0, 4.16, 1.66), (0, 4.22, 1.52), (0, 4.12, 1.44)]); HL = kurve([(0, 3.80, 1.40), (0, 3.45, 1.30), (0, 3.05, 1.02), (0, 2.60, .92), (0, 2.10, .86), (0, 1.62, .52), (0, 1.36, .12)])
    a += me(rohr(S1, lambda t: .085 - .055 * t ** 2, nq(16, 12, 7) / S.q, 'metall', GO), GO) + me(rohr(HL, lambda t: .060 + .045 * sin(pi * t), nq(14, 11, 7) / S.q, 'metall', GO), GO); a += ort(vogel_(), (0, 0, 0)) if False else M()
    a += summe(me(blaetter(np.array([[0, S1[int(len(S1) * f)][1], S1[int(len(S1) * f)][2]]]) + [[q * .05, 0, 0]], norm(B3(q * .9, .5, .3))[None], B3(0, 0, 1)[None], .24, .12, lin(GO)[None], 'spitz', 2, 'metall', 'atlas', weich=.2), '#ffffff') for f in (.15, .3, .45) for q in (1, -1))
    a += auge_stein((0, 4.05, 1.56), (0, .3, 1), .06, ('#2050d0', '#c0e0ff'), GO, 9) + summe(auge_stein((q * .095, 2.6, .92), (q, 0, 0), .040, ('#2050d0', '#c0e0ff'), GO, 8) for q in (1, -1))
    n = nq(13, 11, 7); al = np.linspace(0, 1, len(HL))
    for i in range(n):
        t = (i + .5) / n; y = 3.62 - 2.05 * t; j = np.argmin(np.abs(HL[:, 1] - y)); z1 = HL[j, 2] - .05; k = a.kn(f'Saite{i}', (0, y, (z1 + .1) / 2), extra={nn: (lambda p, i=i, z=z, A=A: dict(t=np.stack([A * sin(TAU * p * z) * np.maximum(0, sin(TAU * (p * w_ - i / n))) ** 3, 0 * p, 0 * p], 1))) for nn, z, A, w_ in (('Idle', 20, .035, 2), ('Ladung', 9, .06, 2), ('Wirken', 5, .09, 1))}); P = np.stack([0 * (q := np.linspace(0, 1, 5)), y + 0 * q, .09 + (z1 - .09) * q], 1); m = rohr(P, .0085, 4, 'weiss', ['#fff0c0', '#ffffff', '#a0c8ff'][i % 3]).stoff('leucht')
        def gw(Q, P=P): f = np.clip((Q[:, 2] - P[0, 2]) / (P[-1, 2] - P[0, 2]), 0, 1); w = sin(pi * f); return np.stack([1 - w, w], 1)
        a.netze.append([m, (['Stab', k], gw)])
    def note(h=1.0, c='#ffe8b0', dopp=False): m = gl(kugel(.055, 10, 'lack', c).s_(1.25, .5, .9).r(0, 20, 0), .5) + rohr([(.055, 0, .01), (.055, 0, .30)], .010, 4, 'lack', c) + (lappen(np.array([(0, 0), (.09, -.07), (.10, -.18), (.07, -.10), (0, -.08)]), (.055, 0, .30), X_, Z_, c, c, None, 'lack', .4) if not dopp else gl(kugel(.055, 10, 'lack', c).s_(1.25, .5, .9).r(0, 20, 0).t(.22, 0, .03), .5) + rohr([(.275, 0, .04), (.275, 0, .33)], .010, 4, 'lack', c) + rohr([(.055, 0, .295), (.275, 0, .325)], .022, 4, 'lack', c)); return m.stoff('leucht').s_(h, h, h)
    kr = a.kn('Noten', (0, 1.2, .4), auf=dict(s0=1, s=1.1))
    for i in range(nq(7, 6, 4)): p = B3(.42 * sin(i * 2.4), 2.6 - .45 * i, .55 + .25 * cos(i * 1.7)); kt = a.kn(f'Note{i}', p, kr, extra={nn: (lambda t, i=i, z=z: (lambda f: dict(t=np.stack([.18 * sin(f * 9 + i), -1.6 * f, .35 * sin(f * 5)], 1), s=np.clip(sin(pi * f) * 1.5, .004, 1), r=[(Y_, 25 * sin(f * 12))]))((t * z + i * .29) % 1)) for nn, z in (('Idle', 2), ('Ladung', 1), ('Wirken', 1))}); a.teil(ort(note(1.0, ['#ffd870', '#c0d8ff', '#ffffff'][i % 3], i % 2 == 1), p), kt)
    zwinge(a, GO, stein=('#2050d0', '#c0e0ff'), n=5); w0, KE, en = reisig(a, -1.52, 1.5, .30, n=(100, 66, 28), farben=('#a07828', '#e8c060', '#fff4c0'), stoff='metall', g=.8, form=SCHLANK, wirr=.4, seed=36)
    for i in range(nq(10, 9, 7)): n = nq(10, 9, 7); w = (i + .5) * TAU / n; wimpel(a, f'Seide{i}_', ri(w, .15, -1.55), 2.3 - .35 * (i % 2), .26, [('#2a3a8a', '#90b0ff'), ('#f8f0ff', '#ffffff'), ('#d8a030', '#fff0b0')][i % 3], w0, 4, d=ri(w, .22, -1), ph=i * .13, quer=ri(w + pi / 2), saum=GO, kraft=.8)


@besen('selten', 7, 'Koi', '#ff7a48', fq=.3, note='Ein Koi schwimmt durch die Luft: Kopf mit Barteln und klappendem Maul, Leib aus Schuppen, wehende Schleierflossen und Seerosen.')
def _(a):
    a.biegung = lambda y: (.05 * sin(y * 1.3), .24 * np.clip((y - .7) / 3, 0, 1) ** 1.7 - .06 * np.clip((-y - .7) / 2, 0, 2) ** 1.6); D = [(.10, -1.7), (.120, -1.2), (.118, -.6), (.118, .6), (.150, 1.1), (.215, 1.7), (.265, 2.3), (.27, 2.8), (.235, 3.2)]; R = rad(D); st = schaft(D, 'schuppe', '#ffffff', 40, fein=6, mod=lambda w, y: 1 + (.10 * np.abs(sin(w)) - .06) * np.clip((y - .8) / 1.2, 0, 1))
    def muster(P): f = sin(P[:, 1] * 2.1 + 1.3 * sin(P[:, 0] * 9 + 1)) + .55 * sin(P[:, 1] * 4.7 + P[:, 0] * 11 + 2) + .5 * np.clip(P[:, 2] * 5, -1.6, 1); c = misch('#fff6ee', '#f04a14', np.clip(f * 5 + .2, 0, 1)); s = np.clip((sin(P[:, 1] * 3.3 + 2.2) * sin(P[:, 0] * 13 + P[:, 1] * 5) - .55) * 9, 0, 1) * np.clip(P[:, 2] * 12, 0, 1); return c * (1 - s[:, None]) + lin('#201818') * s[:, None]
    st.C = st.C * muster(st.P); a += gl(st, .55); sattel(a, '#e84a18', '#fff0e0', 'leder', 'metall', muster='raute', nieten=GO, z0=.130, g=.35); buegel(a, GO, '#8a2a14', zier='#ff9a70')
    p = B3(0, 3.18, 0); k = a.kn('Kopf', p, ruhe=dict(r=[(Z_, 7, 2, 0)]), lenk=KOPFLENK, stoss=dict(r=[(X_, 8)]))
    def kf(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); f = sdf.smin(sdf.ellipsoid(Q, B3(0, .06, 0), B3(.235, .34, .25)), sdf.ellipsoid(Q, B3(0, .36, -.03), B3(.13, .13, .11)), .10); return sdf.smax(f, -sdf.ellipsoid(Q, B3(0, .56, -.07), B3(.085, .16, .035)), .02)
    m = weichform(kf, (-.29, -.32, -.30), (.29, .55, .30), .017, 3800, 'atlas', '#ffffff', 'schuppe', pc=.5, q=.16); m.C = m.C * muster(m.P + p * [1, 1, 1] * [0, .8, 0]); m.C = m.C * (1 - .7 * np.exp(-(np.linalg.norm((m.P - [0, .47, -.07]) * [1, 1, 1.6], axis=1) / .075) ** 4))[:, None]; a.teil(ort(gl(m, .6), p), k)
    a.teil(ort(summe(auge((q * .200, .20, .07), .050, '#ffd060', '#000000', (q, .25, .15)) + gl(rohr(kurve([(q * .13, .10, -.20), (q * .225, .06, -.08), (q * .235, .02, .06), (q * .19, .0, .16)]), .018, 5, 'schuppe', '#d83a10'), .5) for q in (1, -1)), p), k)
    for q in (1, -1):
        for j in range(2): kb = strang(a, f'Bartel{j}{"r" if q > 0 else "l"}', [p + B3(q * (.09 + .03 * j), .44 - .10 * j, -.10), p + B3(q * (.15 + .05 * j), .46 - .16 * j, -.24)], k, (9, 14), (2, 5), X_, ph=.2 * j); a.entlang(gl(dorn(kurve([p + B3(q * (.09 + .03 * j), .43 - .10 * j, -.09), p + B3(q * (.15 + .05 * j), .46 - .16 * j, -.22), p + B3(q * (.20 + .05 * j), .36 - .16 * j, -.34)]), .016, .003, 5, 'samt', ('#ff9a60', '#fff0e0'), 2, rille=0), .4), kb)
    # Flossen
    for q in (1, -1):
        for y, l, b, z in ((2.70, .95, .80, -.10), (1.55, .60, .50, -.08)): s = f'Brust{int(y * 10)}{"r" if q > 0 else "l"}'; A = B3(q * R(y) * .85, y, z); ks = a.kn(s, A, ruhe=dict(r=[(Y_, q * 14, 3, 0), (Z_, q * 8, 2, .2)]), auf=dict(r=[(Z_, -q * 14)]), stoss=dict(r=[(Y_, q * 40)]), extra={'Ladung': lambda t, q=q: dict(r=[(Y_, q * 13 * sin(TAU * t * 5))])}, lenk=dict(k=(Y_, 18), s=(X_, 12), z=.4)); a.teil(flosse(A, (q * 1, -.75, -.25), l, b, ('#ff6a28', '#fff4ea'), (q * .6, 1, 0), 9, .06, .55), ks)
    ks = strang(a, 'Ruecken', [(0, 2.5, .22), (0, 2.0, .24), (0, 1.5, .18)], 'Stab', (3, 5), (2, 4), Y_); fn = lambda u, v: np.stack([.03 * v * sin(u * 9 + v * 3), 2.62 - 1.35 * u - .30 * v, np.interp(2.62 - 1.35 * u, [d[1] for d in D], [d[0] for d in D]) * .95 + .48 * v * sin(pi * np.clip(u * .85 + .16, 0, 1)) ** .7], -1); a.entlang(gl(flaeche(fn, nq(26, 18, 10) / S.q, nq(6, 4, 3) / S.q, 'bluete', '#ffffff', dick=0, col=lambda u, v: misch('#f04a14', '#fff4ea', np.clip(v.ravel() * .8 + .2 * cos(u.ravel() * 60), 0, 1)).reshape(*u.shape, 3)), .35), ks)
    # Seerosen am Ansatz
    for i, w in enumerate((OBEN + 1.0, OBEN - 1.0)): q = ri(w, .16, -1.25); a += natur.bluete(q, ri(w, 1, .2), .19, 9, ('#ff80b0', '#fff0f8'), 'spitz', auf=.40, lagen=3, mitte='#ffd040', seed=i, mat='atlas') + setz(gl(flaeche(lambda u, v: np.stack([cos(.35 + u * 5.6) * v * .24, .02 * v * v + .012 * sin(u * 30) * v, sin(.35 + u * 5.6) * v * .24], -1), nq(20, 15, 10) / S.q, 3 / S.q, 'blatt', '#3a9a48', dick=0), .3), q - ri(w, .02), ri(w, 1, .1))
    # Schleierschwanz
    w0 = a.kn('R', (0, -1.4, 0), lenk=dict(k=(Z_, 16), s=(X_, 13), z=.6), extra={nn: (lambda t, z=z, A=A: dict(r=[(Z_, A * sin(TAU * t * z))])) for nn, z, A in (('Idle', 3, 9), ('Ladung', 5, 8))}); n = nq(9, 8, 6)
    for i in range(n):
        w = (i + .5) * TAU / n; r0 = .07; d = ri(w, .34, -1); A = ri(w, r0, -1.55); ks = strang(a, f'Schleier{i}_', [A + norm(d) * x for x in (0, .55, 1.1, 1.65)][:nq(4, 4, 3)], w0, (6, 10), (2, 5), ri(w + pi / 2), ph=i * .11, lag=.14, streck=0); a.entlang(flosse(A, d, 2.35 - .3 * (i % 2), (.10, .95), [('#f04a14', '#ffc8a0'), ('#ff8a50', '#fff8f0'), ('#fff0e8', '#ffffff')][i % 3], ri(w + pi / 2), 7, .07, .72, g=.3, n=(8, 10, 5)), ks)
    kreisend(a, 'Blase', 2.2, .62, nq(6, 5, 3), lambda i: facetten([(0, -.05, 0), (.045, -.02, 0), (.045, .02, 1), (0, .05, 1)], 8, '#70c0f0', '#ffffff', seed=i), (.07, .4))


@besen('selten', 8, 'Frostkufe', '#9ae8ff', fq=.3, note='Ein Rennschlitten für die Luft: zwei Eiskufen, ein Bug aus geschwungenem Silber mit drehender Schneeflocke, Schellen und ein Schweif aus Eiszapfen.')
def _(a):
    a.biegung = standardbogen(.12, .03); HB = '#e4ecf8'; pr = [(.085, -1.9), (.100, -.9), (.102, .7), (.092, 2.2), (.088, 3.1)]; R = rad(pr); a += gl(schaft(pr, 'eiche', '#5a7aa8', 30, fein=3), .3) + summe(zierband(y0, y0 + .16, R(y0) + .012, None, SI) for y0 in (.74, 1.95))
    sattel(a, '#f4f8ff', SI, 'samt', 'metall', muster=None, w=(.42, .20), heck=.18, g=0); buegel(a, SI, '#3a5a88', zier='#80e0ff')
    g = np.random.default_rng(4); n = nq(230, 150, 54); u = g.uniform(-1, 1, n); y = g.uniform(-.66, .62, n); y[:n // 2] = np.where(g.uniform(0, 1, n // 2) < .5, -.68, .62) + g.uniform(-.05, .05, n // 2); w_ = .40 + (.15 - .40) * np.clip((y + .66) / 1.28, 0, 1) ** .7; W = np.array([a.sitz_(uu, yy) if hasattr(a, 'sitz_') else (uu * ww * .62, yy, .155 - .20 * abs(uu) ** 2.2 * (ww / .4) + .10 * np.clip((-yy - .3) / .4, 0, 1) ** 2) for uu, yy, ww in zip(u, y, w_)]); a += haar(W, np.stack([u * 1.2, np.sign(y) * .4 - .3, .6 + 0 * u], 1), .13, .022, ('#c8dcf0', '#ffffff'), .5, 'samt', 3, 3, 2)   # Pelzbesatz
    # Kufen
    for q in (1, -1):
        P = kurve([(q * .22, -1.15, -.62), (q * .25, -.4, -.80), (q * .27, .8, -.86), (q * .27, 2.0, -.80), (q * .24, 2.9, -.56), (q * .18, 3.45, -.02), (q * .12, 3.40, .46), (q * .09, 3.08, .56), (q * .07, 2.96, .36), (q * .07, 3.10, .26)], nq(7, 5, 3)); a += me(rohr(P, 1.0, stoff='metall', c=SI, quer=[(-.020, -.048), (.020, -.048), (.026, .035), (-.026, .035)], up=X_), SI) + rohr(P[:int(len(P) * .52)] + [0, 0, -.055], .020, 5, 'weiss', '#8ae8ff').stoff('leucht')
        for yy in (-.92, 1.05, 2.45): z1 = float(np.interp(yy, P[:int(len(P) * .55), 1], P[:int(len(P) * .55), 2])); a += me(rohr(kurve([(q * .06, yy - .05, -.05), (q * .20, yy, -.24), (q * .25, yy + .06, z1)]), .024, nq(7, 6, 4) / S.q, 'metall', SI), SI) + ort(facetten([(0, -.05, 0), (.035, 0, 0), (0, .05, 1)], 6, '#40b0f0', '#e8fcff'), (q * .20, yy, -.24))
        for i in range(nq(9, 7, 4)): yy = -.6 + 2.6 * i / nq(9, 7, 4); z1 = float(np.interp(yy, P[:int(len(P) * .5), 1], P[:int(len(P) * .5), 2])); a += spitze((q * .26, yy, z1 - .04), (0, -.45, -1), .12 + .12 * ((i * .37) % 1), .028, 5, ('#3a98e0', '#e0fbff'), 'eis', 'leucht', i, ringe=2)
    # Bug: Flocke im Silberring, Schellen
    p = B3(0, 3.42, .12); a += me(rohr(kurve([(0, 3.05, 0), (0, 3.25, .02), (0, 3.30, .08)]), .06, 9, 'metall', SI), SI); k = a.kn('Flocke', p, dreh=(Y_, .05, .05, .8, 2.5), auf=dict(s0=1, s=1.12), stoss=dict(s=1.3)); a.teil(ort(flocke(.44, b=.034), p + B3(0, .10, 0)), k); k2 = a.kn('Flocke2', p, dreh=(Y_, -.08, -.08, -1.1, -3)); a.teil(ort(flocke(.24, '#ffffff', '#ffffff', b=.022).r(0, 30, 0), p + B3(0, .17, 0)) + schein(p + B3(0, .10, 0), .5, '#70d8ff', Y_), k2); a += me(ort(ringe(0, .47, .022, .03, SI), p + B3(0, .08, 0)), SI) + summe(me(rohr([p + ri(w, .02), p + ri(w, .46, .06)], .012, 4, 'metall', SI), SI) for w in np.arange(3) * TAU / 3 + OBEN)
    for i in range(nq(6, 6, 4)):
        q = 1 if i % 2 else -1; y = 1.15 + .32 * (i // 2); pp = B3(q * .10, y, -.02); kk = pendel(a, f'Schelle{i}_', pp, .2, glied=1, staerke=1.4); a.teil(me(kugel(.055, 12, 'metall', GO).t(*(pp + B3(q * .03, 0, -.09))), GO) + me(rohr([pp + B3(q * .03, .05, -.115), pp + B3(q * .03, -.05, -.115)], .010, 3, 'metall', '#402a10'), '#2a1c10') + rohr([pp, pp + B3(q * .03, 0, -.04)], .010, 4, 'leder', '#c83040'), kk[0])
    laterne(a, 'Licht', (0, 2.75, -.09), .9, c=SI, c2=SI, glas='#c0f0ff', flamme='#80e0ff', kette=.10)
    zwinge(a, SI, stein=('#2090e0', '#d0f8ff'), n=6); w0, KE, en = reisig(a, -1.52, 1.6, .32, n=(100, 66, 28), farben=('#3a6a9a', '#9ad0f0', '#ffffff'), stoff='eis', g=.3, form=SCHLANK, wirr=.5, seed=38)
    for i in range(nq(40, 30, 15)): w = i * 2.39996; t = g.uniform(0, 1); y = -1.54 - .8 * t; rr = .10 + .17 * sin(pi * min(1, t + .2)); kt = ketten(KE, w); a.teil(spitze(ri(w, rr, y), ri(w, .36 - .16 * t, -1), g.uniform(.6, 1.25), g.uniform(.035, .062), 5, ('#2a88e0', '#e8fdff') if i % 3 else ('#80c8f8', '#ffffff'), 'eis', 'leucht', i, ringe=3), kt[min(len(kt) - 1, int(t * 1.6))])
    kreisend(a, 'Flocken', -2.2, .66, nq(6, 5, 3), lambda i: flocke(.11, b=.011), (.10, .6), w0)


@besen('selten', 9, 'Feuerwerk', '#ff5080', fq=.3, note='Auf eine große gestreifte Rakete sind kleinere geschnallt. Die Lunten glimmen, in voller Fahrt zünden alle Düsen, hinten sprühen Funkenräder.')
def _(a):
    a.biegung = standardbogen(.14, .03); R = lambda y: .09; a += gl(schaft([(.075, -1.4), (.090, -.9), (.092, .8), (.092, 2.0)], 'eiche', '#c89a60', 26, fein=2), .3); sattel(a, '#2a2a6a', '#ffd040', 'samt', 'metall', muster='raute', nieten='#ffd040', knopf=('#e01850', '#ffc0d0'), g=.1); buegel(a, '#ffd040', '#c01a48', zier='#60e0ff')
    def rakete(p0, l, r, c, nase, n=(12, 10, 8), dr=2.6):
        P = np.stack([0 * (t := np.linspace(0, 1, 9)), p0[1] + l * t, 0 * t], 1) + [p0[0], 0, p0[2]]; m = streifenrohr(P, r, c, dr / r * .28, n, 'bluete', .2) + gl(dreh(spline([(r * 1.16, 0), (r * 1.0, r * .9), (r * .62, r * 2.0), (r * .10, r * 3.0), (0, r * 3.05)], nq(4, 3, 2)), nq(26, 18, 10) / S.q, 'lack', nase).t(p0[0], p0[1] + l, p0[2]), .5) + gl(dreh([(0, 0), (r * .98, 0), (r * 1.16, 0.0)], nq(26, 18, 10) / S.q, 'bluete', '#f8e8c8').t(p0[0], p0[1] + l, p0[2]), .1); z = ort(ringe(0, r * 1.01, .012, .05, '#ffd040') + ringe(l, r * 1.01, .010, .03, '#ffd040') if False else ringe(0, r * 1.01, .012, .05, '#ffd040'), p0) + ort(ringe(0, r * 1.01, .012, .05, '#ffd040'), (p0[0], p0[1] + l * .97, p0[2])); return m + z + ort(dreh([(r * .55, -.16), (r * .45, -.02), (r * .5, .0)][::1], nq(16, 12, 7) / S.q, 'metall', '#5a5a68').f('#5a5a68', .9), p0)
    RT, WS, BL = '#e01840', '#fff8f0', '#2848c0'
    a += rakete((0, 1.75, 0), 1.45, .24, [RT, WS, RT, WS, RT, WS, RT, WS, RT, WS] if False else ([RT, RT, WS, WS] if S.art == 'q' else [RT, WS]), '#ffd040', (12, 12, 8))
    a += summe(stern(.075, n=5).t(*ri(w, .247, y)).r(0, 0, 0) if False else setz(stern(.07, ('#ffe060', '#fffce0')), ri(w, .25, y), ri(w)) for w, y in ((OBEN, 2.0), (OBEN, 2.5), (OBEN, 3.0), (OBEN + 1.9, 2.25), (OBEN - 1.9, 2.25), (OBEN + 1.9, 2.75), (OBEN - 1.9, 2.75)))
    for i in range(4):   # Leitflossen der großen Rakete
        w = OBEN + pi / 4 + i * pi / 2; a += setz(M(), (0, 0, 0), Y_) + lappen(np.array([(0, .42), (.30, .05), (.34, -.22), (.10, -.10), (0, -.12)]), ri(w, .22, 1.95), ri(w), Y_, BL, '#6a90ff', '#ffd040', 'lack', .4)
    KN = []
    for i, (w, y, c, nn) in enumerate(((OBEN + 1.75, .95, ['#20a860', '#fff8f0'], '#ff80b0'), (OBEN - 1.75, .95, ['#2870e0', '#ffe060'], '#ff5030'), (OBEN + 2.6, 1.15, ['#a030d0', '#fff8f0'], '#40e0ff'), (OBEN - 2.6, 1.15, ['#ff7a20', '#fff8f0'], '#60e060'))):
        p = ri(w, .22, y); k = a.kn(f'Rakete{i}', p, ruhe=dict(r=[(X_, 2, 3, i * .2)]), extra={'Ladung': lambda t, i=i: dict(t=np.stack([0 * t, .025 * sin(TAU * (t * 11 + i * .3)), 0 * t], 1))}, stoss=dict(t=(0, .12, 0))); a.teil(rakete(p, .80, .085, c, nn, (6, 6, 4), 1.6), k); f = a.kn(f'Duese{i}', p - B3(0, .15, 0), k, auf=dict(s0=(.004,) * 3, s=1), stoss=dict(s=1.5), extra={'Ladung': lambda t, i=i: dict(s=1 + .2 * sin(TAU * (t * 9 + i * .3)))}); a.teil(flammen(p - B3(0, .12, 0), (0, -1, 0), .75, .16, ['#60ffa0', '#60b0ff', '#e080ff', '#ffb040'][i], 2, 0, i), f)
    a += kreuzband(1.35, 1.47, lambda y: .315, .6, .014, 'seil', '#ffd040', 6) + me(ringe(1.40, .30, .012, .06, '#ffd040'), '#ffd040')
    v = kurve([(0, 3.85, .02), (.03, 3.98, .04), (-.02, 4.10, .10), (.05, 4.20, .14)]); a += gl(rohr(v, .014, 5, 'seil', '#6a5a50'), 0); k = a.kn('Lunte', v[-1], ruhe=dict(s=[(.3, 13, 0), (.2, 17, .3)]), dreh=(Y_, .5, 1, 2, 4), stoss=dict(s=2)); a.teil(summe(facetten([(0, 0, 0), (.012, .05, 0), (0, .17, 0)], 4, '#ff9020', '#fffce0', seed=i).r(*(47 * i % 360, 0, 83 * i % 360)) for i in range(nq(9, 7, 5))).t(*v[-1]) + schein(v[-1], .28, '#ffc040', Y_) + schein(v[-1], .28, '#ffc040', X_), k)
    # Schweif: Bündel Raketenstöcke, Funkenräder
    a += gl(dreh([(.09, -1.12), (.20, -1.18), (.24, -1.30), (.24, -1.72), (.19, -1.72), (.17, -1.4), (0, -1.4)], nq(30, 22, 12) / S.q, 'lack', RT, hart=30), .5) + summe(me(ringe(y, .242, .012, .05, '#ffd040'), '#ffd040') for y in (-1.32, -1.68)) + summe(setz(stern(.065, ('#ffe060', '#fffce0')), ri(w, .25, -1.50), ri(w)) for w in np.arange(6) * TAU / 6 + OBEN)
    w0, KE, en = reisig(a, -1.55, 1.5, .34, n=(90, 60, 26), farben=('#8a3a50', '#e07090', '#ffd0b0'), stoff='bluete', form=SCHLANK, wirr=.6, seed=39)
    for i in range(nq(12, 10, 7)):
        n = nq(12, 10, 7); w = (i + .5) * TAU / n; c = [RT, '#ffd040', '#20b868', '#2870e0', '#d040c0', '#ff7a20'][i % 6]; kt = ketten(KE, w); P = kurve([ri(w, .14, -1.5), ri(w, .30, -2.1), ri(w, .36, -2.6 - .25 * (i % 3))]); a.entlang(gl(rohr(P, .014, 4, 'eiche', '#c89a60'), .2), kt); d = norm(P[-1] - P[-2]); a.teil(setz(gl(dreh([(0, -.22), (.045, -.22), (.045, .10), (.055, .10), (.0, .26)], nq(9, 7, 5) / S.q, 'bluete', c), .3) + ringe(-.18, .047, .006, .025, '#ffffff', stoff='lack', g=.4), P[-1], d) + kugelstern(P[-1] + d * .30, .030, ['#ff80a0', '#80e0ff', '#ffe080'][i % 3], 4), kt[-1])
    for i in range(3): w = i * TAU / 3 + .5; p = ri(w, .52, -1.95); k = a.kn(f'Funkenrad{i}', p, w0, dreh=(ri(w), .4 * (-1) ** i, .6, 2.2 * (-1) ** i, 4), auf=dict(s0=.55, s=1.15)); a.teil(summe(setz(facetten([(0, 0, 0), (.022, .10, 0), (0, .30 if j % 2 else .20, 0)], 4, ['#ff3070', '#30c0ff', '#ffb020'][i], '#ffffff', seed=j), p, ri(w + pi / 2) * cos(j * TAU / 9) + B3(0, 1, 0) * sin(j * TAU / 9)) for j in range(9)) + schein(p, .34, ['#ff5080', '#50c8ff', '#ffc040'][i], ri(w)), k); a.teil(rohr([ri(w, .15, -1.75), p], .012, 4, 'eiche', '#c89a60'), w0)
    k = a.kn('Haupt', (0, -1.72, 0), auf=dict(s0=(.25, .06, .25), s=1), stoss=dict(s=(1.3, 1.6, 1.3)), extra={'Ladung': lambda t: dict(s=1 + .12 * sin(TAU * t * 9))}); a.teil(summe(flammen(ri(i * TAU / 5, .08, -1.7), ri(i * TAU / 5, .20, -1), 1.9, .36, ['#ff5080', '#ffb040', '#ff70c0', '#60a0ff', '#ffe060'][i], 2, 0, i) for i in range(nq(5, 4, 3))), k)


@besen('selten', 10, 'Waldgeist', '#70f0a0', fq=.3, note='Ein Hirschgeist aus Holz und Moos mit leuchtendem Geweih. Kleine Baumgeister sitzen auf dem Stiel und drehen klappernd die Köpfe, der Schweif ist aus Laub und Licht.')
def _(a):
    R = grund(a, 'rinde', '#5a4a3a', .05, dict(c='#2a5a40', rand='#a0f0b8', stoff='moos', randstoff='seil', w=(.42, .22), heck=.12, g=0), dict(c='#b0c8a0', riemen='#3a3024', art='seil', zier='#70f0a0'), bogen=(.34, .06, .06, .04), knoten=[(.8, 1.1, .4, .12), (2.8, 2.0, .4, .12)], wel=.10, bis=3.2, kappe=False); LI = '#50ff9a'
    v, _p = ranke(.8, 3.1, R, 1.7, .026, .016, 'rinde', '#6a5a40', seed=2, wob=.004); a += v; v, _p = ranke(.8, 3.1, lambda y: R(y) - .006, -1.3, .011, .008, 'weiss', LI, seed=5); a += v.stoff('leucht')
    p = B3(0, 3.30, .05); s = 3.0; k, O = tierkopf(a, 'Hirsch', p, s, c=('#7a6248', '#d8e8c8'), kopf=(.052, .070, .052), schnauze=(.095, .034, .022), ohren=('spitz', .085, '#a0d8a0'), nase='#1c2418', augen=LI, pupille='#083018', stoff='rinde', maul=(-1, -10), ap=(.040, .092, .026), ar=.0125, hals=(.052, .12), ab=.012)
    def ast(P, r0, r1, kn): m = dorn(kurve(P), r0, r1, nq(8, 7, 5), 'knochen', ('#6a5a40', '#c8ffd8'), 3, rille=.05); a.teil(gl(m, .3), kn)
    for q in (1, -1):   # Geweih mit Lichtperlen und Blättern
        g_ = a.kn('Geweih' + ('r' if q > 0 else 'l'), p + B3(q * .025, .02, .055) * s, k, ruhe=dict(r=[(Y_, q * 1.5, 2, 0)])); H = [B3(.022, .010, .055), B3(.085, -.055, .150), B3(.165, -.060, .245), B3(.185, -.015, .345), B3(.150, .040, .420)]; T = lambda v: p + v * [q, 1, 1] * s; ast([T(h) for h in H], .055, .010, g_); L = [T(H[-1])]
        for a0, a1, a2 in ((B3(.060, -.030, .115), B3(.085, .050, .150), B3(.070, .095, .215)), (B3(.135, -.062, .205), B3(.220, -.060, .225), B3(.270, -.030, .300)), (B3(.178, -.045, .285), B3(.120, -.085, .340), B3(.110, -.090, .405)), (B3(.183, -.010, .350), B3(.245, .015, .390), B3(.260, .050, .450))): ast([T(a0), T(a1), T(a2)], .034, .006, g_); L.append(T(a2))
        a.teil(summe(kugelstern(l, .034, LI, 3.2) for l in L) + summe(blatt1(L[i % len(L)] - B3(q * .02, .04, .10), (q * .8, sin(i * 2.), cos(i * 2.) * .6), .20, .11, ('#2a7a3a', '#b0ff90'), (0, .3, 1), 'oval', i) for i in range(nq(9, 8, 5))), g_)
        for j in range(2): pp = T(B3(.17, -.05, .25)) if j else T(B3(.21, .0, .36)); n = pendel(a, f'Perle{j}{"r" if q > 0 else "l"}', pp, .30, g_, glied=1); a.teil(rohr([pp, pp + B3(0, 0, -.24)], .006, 3, 'seil', '#c8ffd8') + ort(tropfenstein(.034, .11, 6, ('#18a860', '#d0ffe0'), j).r(90, 0, 0), pp + B3(0, 0, -.29)), n[0])
    a.teil(auge_stein(p + B3(0, .075, .066) * s, (0, .5, 1), .055, ('#10a050', '#d0ffe0'), '#c8d8a0', 8), k)
    W, D = [], []; g = np.random.default_rng(3)
    for i in range(nq(70, 50, 22)): w = i * 2.4; W.append(p + B3(cos(w) * .050, -.02 - .10 * ((i * .618) % 1), sin(w) * .050 - .015) * s); D.append(ri(w, .5, -1.0))
    a.teil(haar(W, D, .42, .026, ('#3a5a2a', '#8ab858', '#d0f0a0'), .25, 'moos', 3, 4, 5), 'Stab')
    # Baumgeister
    for i, (w, y, sc) in enumerate(((OBEN - .25, 1.15, 1.0), (OBEN + .55, 1.62, .8), (OBEN - .35, 2.10, .9))):
        q = ri(w, R(y) * .9, y); k = a.kn(f'Geist{i}', q, ruhe=dict(r=[(X_, 4, 2, i * .3)]), auf=dict(r=[(X_, 16)])); O2 = lambda m: ort(m, q, sc * 2.3); a.teil(O2(gl(dreh([(.034, 0), (.026, .04), (.022, .075), (.0, .078)], 9 / S.q, 'samt', '#e8fff0').r(90, 0, 0), .1).stoff('leucht').f('#c8f0d4') if False else gl(dreh([(.034, 0), (.026, .04), (.022, .075), (.0, .078)], 9 / S.q, 'samt', '#d8f4e0').r(90, 0, 0), .1)), k)
        kk = a.kn(f'Geistkopf{i}', q + B3(0, 0, .085) * sc * 2.3, k, extra={'Idle': lambda t, i=i: dict(r=[(Y_, 70 * np.clip(sin(TAU * (t * 2 + i * .3)) * 4, -1, 1) * (1 - .15 * np.abs(sin(TAU * t * 22))))]), 'Ladung': lambda t, i=i: dict(r=[(Y_, 360 * t * (1 if i % 2 else -1))])}); m = kugel(.055, 14, 'samt', '#f0fff4').s_(1.0, .95, .92); a.teil(O2(ort(gl(m, .1) + summe(gl(kugel(.013, 7, 'samt', '#0a1a10').s_(1, .5, 1).t(x, .049, z), .1) for x, z in ((.020, .012), (-.022, .006), (.0, -.016))), (0, .008, .115))), kk)
    bund(a, -1.42, .150, 'seil', '#8a9a60', n=5); w0, KE, en = reisig(a, -1.36, 1.8, .42, n=(170, 115, 50), farben=('#22301c', '#4a6a34', '#a8d070'), wirr=1.3, seed=40)
    for i in range(nq(60, 44, 22)): w = i * 2.4; t = g.uniform(0, 1); kt = ketten(KE, w); a.teil(blatt1(ri(w, .20 + .26 * sin(pi * (.15 + .7 * t)), -1.55 - 1.5 * t), ri(w, .7 - .3 * t, -1), .24, .13, [('#1f6a30', '#90e070'), ('#3a8a3a', '#d0ff90'), ('#107a50', '#70f0b0')][i % 3], ri(w), 'oval', i), kt[min(len(kt) - 1, int(t * len(kt)))])
    for i in range(nq(9, 8, 5)): w = i * TAU / nq(9, 8, 5); kt = ketten(KE, w); l = 1.9; t = np.linspace(0, 1, 7); a.entlang(rohr(np.stack([cos(w) * (.14 + .42 * sin(t * 2.3)), -1.4 - l * t, sin(w) * (.14 + .42 * sin(t * 2.3))], 1), lambda t: .012 * (1 - .6 * t), 4, 'weiss', LI).stoff('leucht'), kt)
    kreisend(a, 'Irrlicht', -1.9, .72, nq(6, 5, 3), lambda i: kugelstern((0, 0, 0), .030, LI, 3.6), (.09, .5))
