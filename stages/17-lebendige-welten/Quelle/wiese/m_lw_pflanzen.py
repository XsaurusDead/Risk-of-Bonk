"""Neue Pflanzen und kleine Orte der Wiese: Trauerweide mit Schaukel, Apfelbaum, Sonnenblumen, Pusteblumen, Lavendel, Feenpilze, Kaninchenbau, Rast, Blumenwagen, Ballon."""
from m_lw_bauten import *
from m_lw_bauten import _pilz, _laterne
from asset import funkelt, Motion
B1 = leihen('m_baeume'); PF = leihen('m_pflanzen'); LAUB, GRUEN = B1.LAUB, PF.GRUEN
WEIDE = ['#4a7a2c', '#86b444', '#bcdc6a', '#ecfa a4'.replace(' ', '')]


@modell('Trauerweide', 'Trauerweide mit Schaukel', 'Pflanzen', stufen=1, ao=1.0, note='Lange Zweige schwingen im Wind, die Schaukel pendelt')
def weide(a):
    pf = [(0, -.3, 0), (.14, .9, .05), (-.10, 2.1, .02), (.10, 3.3, -.05), (.05, 4.6, 0), (0, 5.8, 0)]; ra = [.62, .50, .44, .36, .24, .10]; B = np.vstack([wolken(9, (0, 5.9, 0), (2.1, .9, 2.1), 1.15, 6, .15, .85, .5), [[0, 6.6, 0, 1.7, 1.0, 1.7]]])
    B1.baum(a, pf, ra, B, 5200, .30, .12, WEIDE, 'lanze', rc='#a88058', wurzel=1.3, wh=.6, seed=7, moos='#6a8a34', haengen=.7, grad=.9)
    g = rng(8); n = je(voll=64, pc=46, pcm=26, pcf=15, q=26, qm=16, qf=9); bl = je(voll=54, pc=24, pcm=12, pcf=6, q=12, qm=7, qf=4); gr = (54 / bl) ** .55 * (64 / n) ** .35
    for k in range(n):   # hängende Zweige rundum: Stiel und schmale Blätter, je fünf Zweige ein Windteil
        w = k * 2.39996 + g.uniform(-.1, .1); r = g.uniform(1.7, 3.1); y = 6.2 - .26 * (r - 1.6) ** 1.4 + g.uniform(-.3, .3); d = a3([np.cos(w), 0, np.sin(w)]); l = min(g.uniform(2.4, 4.4), y - .55); vorn = abs(np.arctan2(np.sin(w - np.pi / 2), np.cos(w - np.pi / 2))) < .35
        if vorn: l *= .55
        A = spline([d * r * .55 + [0, y + .25, 0], d * r + [0, y, 0], d * (r + .42) + [0, y - l * .42, 0], d * (r + .50) + [0, y - l, 0]], 5); t = np.linspace(.12, 1, bl) + g.uniform(-.02, .02, bl); P = np.stack([bei(A, min(1, x)) for x in t]); s = norm(np.stack([g.normal(0, 1, bl), np.zeros(bl), g.normal(0, 1, bl)], 1)); L = norm(s * .55 + [0, -1.0, 0] + d * .12)
        zw = blaetter(P, L, norm(np.broadcast_to(d, P.shape) + s * .5 + [0, .25, 0]), .26 * gr, .052 * gr, rampe(WEIDE, .28 + .42 * t + g.normal(0, .09, bl)), 'lanze', None, 'blatt', 'laub', .55, g, licht=norm(np.broadcast_to(d, P.shape) + [0, .55, 0]))
        if nah(): zw = zw + stiel(A[::je(voll=2, pc=4, q=6)], .013, .004, ('#5a6a2a', '#a8c050'), n=5, seg=2, mat='laub')
        a.wiege(zw, d * r + a3([0, y, 0]), g.uniform(2.0, 3.6), 2 + k % 3, (np.sin(w), 0, -np.cos(w)), ph=k * .37 % 1)
    if fern(): return
    # Ast mit Schaukel, zur Vorderseite offen
    a += stamm([(.05, 3.0, .10), (.35, 3.45, .75), (.40, 3.55, 1.55), (.45, 3.45, 2.35)], [.17, .13, .11, .05], 10, 'rinde', '#a88058', rille=.04, seg=3); z = 1.62
    q = holz((-.02, .52, z), (.92, .52, z), .27, .045, HELL, n=(0, 1, 0)); 
    for x in (.06, .84): q = q + rohr([(x, .52, z), (x * .98 + .01, 2.0, z), (x * .5 + .22 if False else x, 3.52, z)], .020, 7, 'seil', '#ffeab8') + kugel(.034, 8 / S.q if S.art == 'q' else 9, 'seil', '#ffeab8').t(x, .48, z)
    a += stamm([(-.15, 3.35, z - .25), (.35, 3.56, z), (1.02, 3.52, z)], [.08, .075, .03], 8, 'rinde', '#a88058', rille=0, seg=2); a.teil(q, (.45, 3.52, z), pendelt(13, 4, (1, 0, 0)))
    if nah(): a.teil(bluete((.06, 1.55, z + .03), (0, .1, 1), .07, 7, ('#e05a78', '#ffb4c0'), 'oval', .1, .6, 1, '#ffd24a', .28, seed=3) + bluete((.84, 1.30, z + .03), (0, .1, 1), .06, 7, ('#f0f0ff', '#ffffff'), 'oval', .1, .6, 1, '#ffd24a', .28, seed=4), (.45, 3.52, z), pendelt(13, 4, (1, 0, 0)))
    tuffs(a, [(.7, 0, .5), (-.6, 0, .4), (-.5, 0, -.6), (.5, 0, -.6)], .34, 12, 41)


@modell('Apfelbaum', 'Apfelbaum mit Leiter', 'Pflanzen', stufen=1, ao=.9, note='Äpfel pendeln, Laub wiegt sich, Korb und Leiter stehen bereit')
def apfel(a):
    B = np.vstack([wolken(9, (.05, 3.95, 0), (1.75, .95, 1.7), .98, 13, .15, .82, .7), [[0, 4.6, 0, 1.35, 1.0, 1.35], [0, 3.9, 0, 1.4, 1.0, 1.4]]])
    B1.baum(a, [(0, -.3, 0), (.14, .7, .04), (-.12, 1.5, .02), (.06, 2.3, -.04), (.02, 3.4, 0), (0, 4.4, 0)], [.46, .36, .31, .26, .17, .06], B, 6400, .23, .15, ['#2a6420', '#549a34', '#9acc48', '#dcf084'], 'oval', rc='#a87854', wurzel=1.2, wh=.5, seed=15, moos='#6a8a34')
    g = rng(16); d = fib(60, .4); d = d[d[:, 1] < .35]; z = je(voll=24, pc=20, pcm=12, pcf=8, q=11, qm=8, qf=6)
    for k in range(z):
        b = B[k % 9]; o = d[(k * 7) % len(d)]; p = b[:3] + o * b[3:] * 1.02; r = .105 * (1.25 if not nah() else 1) * g.uniform(.85, 1.1)
        if np.linalg.norm((p - B[:, :3]) / B[:, 3:], axis=1).min() < .82: p = p + norm(p - a3([0, 4, 0])) * .35
        a.wiege(_apfel(r).t(*p), p + a3([0, .25, 0]), 5, 3 + k % 2, ph=k * .23)
    if fern(): return
    # Leiter und Körbe
    for x in (-.20, .20): a += holz((1.52 + x * .2, -.05, 1.05 + x), (.72 + x * .16, 3.0, .55 + x * .7), .075, .06, MITTEL, f=.014)
    for i in range(1, je(voll=9, pc=9, q=6)): t = i / je(voll=9, pc=9, q=6); a += rohr([(1.52 - .80 * t - .05, 3.05 * t - .05, 1.05 - .50 * t - .22), (1.52 - .80 * t + .05, 3.05 * t - .05, 1.05 - .50 * t + .22)], .022, 8, 'eiche', HELL)
    for x, zz, s in ((-1.05, .95, 1.0), (-.55, 1.30, .8)):
        a += _korb().s_(s).t(x, 0, zz)
        for k in range(je(voll=11, pc=9, q=5)): w = k * 2.4; rr = .19 * np.sqrt(k / 11); a += _apfel(.088, k).t(x + np.cos(w) * rr * s, (.33 + .06 * (k % 3 == 0) - .10 * (1 - s) * 3) * 1.0, zz + np.sin(w) * rr * s)
    for x, zz in ((.35, 1.35), (.95, -1.0), (-1.3, -.35), (-.1, 1.75)): a += _apfel(.092).r(40, 30 * x, 20).t(x, .075, zz)
    tuffs(a, [(.5, 0, .3), (-.45, 0, .3), (-.3, 0, -.5), (1.6, 0, 1.2)], .30, 11, 43)


def _apfel(r, k=0):
    n = je(voll=18, pc=9, q=6, pcm=5, pcf=4, qm=4, qf=4) / (S.q if S.q > .2 else 1); m = dreh(spline([(0, .78), (.22, .98), (.70, .90), (1.0, .25), (.86, -.45), (.45, -.92), (0, -.80)], je(voll=4, pc=2, q=1, pcm=1)), n, 'weiss', '#e8342a' if k % 4 else '#f0a43a', hart=170).s_(r); u = np.clip((m.P[:, 0] + m.P[:, 1]) / r * .5 + .1, 0, 1)[:, None]; m.C = m.C * (1 - .45 * u) + lin('#ffd25a') * .45 * u
    if nah() and S.art != 'q': m = m + rohr([(0, r * .75, 0), (r * .12, r * 1.35, 0)], r * .07, 5, 'rinde', '#6a4a30') + blaetter(np.array([[r * .08, r * 1.15, 0]]), np.array([[1.0, .4, .3]]), np.array([[0, 1.0, 0]]), r * .95, r * .5, lin('#6cae40')[None], 'oval', None, 'blatt', 'atlas', .4)
    return m


def _korb(r=.27, h=.32):
    n = je(voll=9, pc=6, q=4); k = je(voll=61, pc=37, q=17); m = dreh([(r * .74, 0), (0, 0)][::-1] if False else [(0, .015), (r * .76, .015)], 20, 'stroh', '#b88040')
    for i in range(n): t = (i + .5) / n; m = m + rohr([(np.cos(w) * r * (.78 + .22 * t) * (1 + .018 * np.sin(w * 12 + i * np.pi)), h * t, np.sin(w) * r * (.78 + .22 * t) * (1 + .018 * np.sin(w * 12 + i * np.pi))) for w in np.linspace(0, TAU, k)], h / n * .60, je(voll=7, pc=6, q=4) / S.q, 'stroh', ['#d8a050', '#c08838'][i % 2], geschlossen=True)
    m = m + rohr([(np.cos(w) * r * 1.03, h, np.sin(w) * r * 1.03) for w in np.linspace(0, TAU, k)], .024, 7, 'stroh', '#e8b868', geschlossen=True); return m + rohr([(r * np.cos(t), h + r * 1.05 * np.sin(t), 0) for t in np.linspace(0, np.pi, je(voll=19, pc=11, q=7))], .018, 7, 'stroh', '#e8b868')


# ---------------------------------------------------------------- Blumen
@modell('Sonnenblumen', 'Sonnenblumen', 'Pflanzen', stufen=2, ao=.35, note='Blüten nicken im Wind, Kerne in Spiralen')
def sonnenblumen(a):
    g = rng(21)
    for i, (x, z, h, r) in enumerate(((0, 0, 2.05, .30), (.52, .20, 1.62, .25), (-.48, .26, 1.78, .27), (.18, -.50, 2.25, .28), (-.62, -.38, 1.40, .22), (.80, -.42, 1.86, .25), (-.10, .62, 1.12, .20))):
        n_ = norm(a3([x * .35 + .1, .42, 1.0])); K = a3([x, h, z]); A = [(x * .92, -.05, z * .92), (x + .02, h * .5, z - .03), K - n_ * .05]; m = stiel(A, .034, .020, ('#4a7a2c', '#8ab84a'), n=8, seg=5); f = [('#f0a010', '#ffe04a'), ('#e87818', '#ffc83a')][i % 3 == 2]
        m = m + bluete(K, n_, r, je(voll=19, pc=15, q=11, pcf=8, qf=6), f, 'lanze', .10, .36, 2, None, .3, seed=30 + i); X = norm(np.cross(n_, [0, 1.0, 0])); Y = np.cross(X, n_); dm = np.stack([X, n_, -Y], 1); s = kugel(r * .48, je(voll=22, pc=12, q=7, pcf=5, qf=5) / (S.q if not fern() else 1), 'pilz', '#5a3418', sy=.36).mat(dm).t(*K); s.C = s.C * (.75 + .5 * np.clip(np.linalg.norm(s.P - K, axis=1) / (r * .48), 0, 1))[:, None] ** 1.5; m = m + s.stoff('gras')
        if nah() and S.art != 'q':
            z_ = 90 if S.art == 'voll' else 30; k = np.arange(z_); q = r * .46 * np.sqrt((k + .5) / z_); w = k * 2.39996
            for u, v, j in zip(q, w, k): p = K + X * np.cos(v) * u + Y * np.sin(v) * u + n_ * (r * .175 * np.sqrt(max(0, 1 - (u / (r * .49)) ** 2))); m = m + dreh([(0, .010), (.007 * (r / .28) * (1.0 if S.art == 'voll' else 1.5), 0), (0, -.004)], 5 / S.q, 'pilz', ['#2c1810', '#8a5a28', '#c8902c'][int(3 * (u / (r * .47)) ** 1.6) % 3], hart=170).mat(dm).t(*p).stoff('gras')
        z_ = je(voll=7, pc=6, q=4, pcf=2, qf=2); t = np.linspace(.18, .84, z_); w = np.arange(z_) * 2.4 + i; d = np.stack([np.cos(w), 0 * w + .10, np.sin(w)], 1); P = np.stack([bei(a3(A), q) for q in t]); m = m + blaetter(P + d * .05, d, norm(np.c_[-d[:, 0] * .3, np.ones(z_), -d[:, 2] * .3]), .44 * (1.15 - .5 * t), .30 * (1.15 - .5 * t), rampe(GRUEN['busch'], .35 + .4 * t), 'spitz', None, 'blatt', 'gras', .4, g, falz=.2, haeng=.45)
        a.wiege(m, (x, 0, z), 2.0, 2 + i % 3, (.6, 0, 1), ph=i * .17)


@modell('Pusteblumen', 'Pusteblumen', 'Pflanzen', stufen=2, ao=.2, note='Schirmchen lösen sich und steigen auf')
def pusteblumen(a):
    g = rng(31)
    for i, (x, z, h, r) in enumerate(((0, 0, .52, .085), (.24, .12, .42, .075), (-.22, .10, .46, .080), (.10, -.26, .60, .090), (-.16, -.22, .34, .070), (.34, -.14, .50, .078))):
        K = a3([x, h, z]); m = stiel([(x * .9, -.02, z * .9), (x + .01, h * .5, z), K], .008, .006, ('#6a8a3a', '#b8c878'), n=6, seg=4)
        if i == 4: m = m + bluete(K, (.1, 1, .2), .075, 16, ('#f0b010', '#ffe85a'), 'lanze', .15, .30, 2, '#ffd83a', .3, seed=5)
        else:
            n = je(voll=58, pc=26, q=12, pcf=7, qf=6); d = fib(n, i); gr = (58 / n) ** .5; m = m + kugel(r * .20, 7, 'pilz', '#a89468').t(*K).stoff('gras'); X = norm(np.cross(d, g.normal(0, 1, (n, 3))))
            for q in range(je(voll=3, pc=2, q=2, pcf=1, qf=1)): t = norm(X * np.cos(q * 1.047) + np.cross(d, X) * np.sin(q * 1.047)); m = m + blaetter(K + d * r - t * r * .30 * gr, t, d, r * .60 * gr, r * .10 * gr, np.tile(lin('#ffffff'), (n, 1)), 'lanze', 0, 'halm', 'gras', .8, g, haeng=-.10)
            if nah(): m = m + blaetter(K + d * r * .16, d, X, r * .86, r * .030 * gr, np.tile(lin('#efe8d0'), (n, 1)), 'lanze', 0, 'halm', 'gras', .7, g, haeng=0, falz=0)
        a.wiege(m, (x, 0, z), 4.0, 2 + i % 3, (.4, 0, 1), ph=i * .21)
    if nah():
        for i in range(je(voll=7, pc=5, q=3)): x, z = g.uniform(-.3, .3, 2); p = a3([x, .55 + .08 * i, z]); a.teil(_schirm().t(*p), p, funkelt(.9, 1, ph=i / 7))
    k = je(voll=16, pc=9, q=5, pcf=3, qf=3); w = np.arange(k) * 2.4; P = np.stack([np.cos(w) * .10, 0 * w, np.sin(w) * .10], 1); a.wiege(halme(P, np.stack([np.cos(w), 0 * w, np.sin(w)], 1), .22, .035, GRUEN['gras'], .95, seed=6), (0, 0, 0), 1, 3)


def _schirm(): n = je(voll=9, pc=6, q=5); w = np.arange(n) * TAU / n; d = np.stack([np.cos(w), 0 * w + .35, np.sin(w)], 1); return blaetter(np.zeros((n, 3)), d, np.tile([0, 1.0, 0], (n, 1)), .040, .008, np.tile(lin('#ffffff'), (n, 1)), 'lanze', 0, 'halm', 'atlas', .8) + dreh([(0, 0), (.0022, -.01), (.0022, -.050), (.0045, -.058), (0, -.068)][::-1], 4 / S.q, 'halm', '#c8b890')


@modell('Lavendel', 'Lavendel', 'Pflanzen', stufen=2, ao=.35, note='Rispen wiegen sich in Wellen, Hummel sucht Nektar')
def lavendel(a):
    g = rng(41); n = je(voll=70, pc=40, q=26, pcf=14, qf=10); gr = (70 / n) ** .5
    for s in range(5):
        P, L, C, la, m = [], [], [], [], M(); hf = halme
        for k in range(s, n, 5):
            w = k * 2.39996; r = .26 * np.sqrt((k + .5) / n); d = a3([np.cos(w), 0, np.sin(w)]); h = g.uniform(.50, .74); f = d * (r * 1.0); e = d * (r * 2.0 + .05) + [0, h, 0]; m = m + (stiel([f, f * 1.1 + [0, h * .5, 0], e], .006, .004, ('#5a7a4a', '#9ab888'), n=4, seg=2) if S.art != 'q' and not fern() else halme(f[None], d[None], h * 1.0, .02, ['#5a7a4a', '#9ab888'], .35, seg=1))
            q = je(voll=9, pc=5, q=3, pcf=2, qf=1); u = norm(e - f)
            for j in range(q):
                for v in range(je(voll=5, pc=3, q=2, pcf=2, qf=2)): b = v * TAU / je(voll=5, pc=3, q=2, pcf=2, qf=2) + j * .8; o = a3([np.cos(b), .55, np.sin(b)]); P.append(e - u * (.20 * (1 - j / q))); L.append(o if q > 4 else o * .55 + u * .9); C.append(.12 + .75 * j / q + g.uniform(-.1, .15)); la.append((.052 - .018 * j / q) * gr * (1.0 if q > 4 else 1.7))
        if P: P, L, la = a3(P), norm(a3(L)), a3(la); m = m + blaetter(P, L, norm(L * .2 + [0, 1.0, 0]), la, la * je(voll=.62, pc=.62, q=.42), rampe(['#4a3a9a', '#7a5cd0', '#a88cf0', '#e0d0ff'], a3(C)), 'oval', je(voll=1, pc=0, q=0), 'bluete', 'gras', .5, g)
        a.wiege(m, (0, 0, 0), 3.2, 2 + s % 3, (np.cos(s), 0, np.sin(s)), ph=s * .2)
    k = je(voll=60, pc=26, q=10, pcf=5, qf=4); w = np.arange(k) * 2.4; r = .20 * np.sqrt(np.arange(k) / k); P = np.stack([np.cos(w) * r, 0 * w, np.sin(w) * r], 1); a.wiege(halme(P, np.stack([np.cos(w), 0 * w, np.sin(w)], 1), .26, .016 * (60 / k) ** .5, ['#5a7a5a', '#8aa88a', '#c0d4bc'], .7, seed=7), (0, 0, 0), 1.2, 3)
    if nah(): a.teil(biene(1.25).t(.42, .70, 0), (0, .70, 0), Motion('starr', spin=-2, axis=(.06, 1, 0), bob=.06, bob_c=5))


@modell('Feenpilze', 'Leuchtende Feenpilze', 'Pflanzen', stufen=2, ao=.35, note='Hüte atmen, Sporen steigen auf, leuchten von unten')
def feenpilze(a):
    g = rng(51); nq = S.q if not fern() else 1
    for i, (x, z, h, r) in enumerate(((0, 0, 1.45, .58), (.70, .28, .92, .38), (-.62, .35, 1.08, .42), (.30, -.62, .70, .30), (-.42, -.48, .52, .24), (.95, -.35, .46, .20), (-1.0, -.10, .40, .18), (.12, .72, .36, .17))):
        n = max(5, je(voll=40, pc=24, q=13, pcf=8, qf=6) * (.55 + .45 * r / .58)) / nq; b = a3([x * .16, 0, z * .16]); m = rohr(spline([(x, -.05, z), (x - b[0], h * .45, z - b[2]), (x, h * .92, z)], je(voll=5, pc=3, q=2, pcf=1)), lambda t: r * (.24 - .13 * np.sin(np.pi * min(1, t * 1.05)) + .04 * t), max(5, n * .45), 'pilz', '#e8f4f0').verlauf('#8ab0b8', '#f4fffa')
        kp = spline([(0, .52), (.35, .47), (.72, .27), (.95, .02), (1.0, -.10), (.93, -.13)], je(voll=5, pc=3, q=1, pcf=1)); hut = dreh([(p[0] * r, h + p[1] * r) for p in kp], n, 'pilz', ['#4a78e8', '#8a5cf0', '#38b0c8'][i % 3], hart=170); y = hut.P[:, 1:2]; hut.C = hut.C * (.50 + .75 * np.clip((y - h + .1 * r) / (.6 * r), 0, 1)); q = hut
        for k in range(je(voll=11, pc=8, q=4, pcf=0, qf=0)): w = k * 2.4; u = [.25, .5, .75, .9][k % 4]; yy = np.interp(u, [0, .35, .72, .95], [.52, .47, .27, .02]); q = q + kugel(1, je(voll=8, pc=6, q=5) / nq, 'pilz', '#d8fbff').s_(r * .085, r * .03, r * .075).r(0, 0, -55 * u).t(r * u, h + yy * r, 0).r(0, np.degrees(w), 0).stoff('aqua')
        q = q + dreh([(r * .93, h - .13 * r), (r * .55, h - .02 * r), (r * .14, h - .10 * r)], n, 'lamelle', '#b8fff4', hart=170).stoff('aqua'); q = q + rohr([(x_ * r * .30 + 0, h - .22 * r, z_ * r * .30) for x_, z_ in ((np.cos(t), np.sin(t)) for t in np.linspace(0, TAU, je(voll=21, pc=13, q=7, pcf=5, qf=5)))], r * .035, 6 / nq if S.art == 'q' else 6, 'pilz', '#f4fffa', geschlossen=True)
        a += m; a.teil(q.t(x, 0, z), (x, h * .9, z), pulst(.035, 2 + i % 2, sy=1.6, ph=i * .19))
    if nah():
        for i in range(je(voll=9, pc=7, q=4)): w = i * 2.4; p = a3([np.cos(w) * .55, .35 + .12 * (i % 4), np.sin(w) * .5]); a.teil(kugel(.022, 6 / S.q, 'weiss', '#c8fff4').stoff('aqua').t(*p), p, funkelt(1.3, 1 + i % 3, ph=i / 9))
    a.licht.append((0, 1.1, 0)) if False else None; tuffs(a, [(.4, 0, .5), (-.35, 0, .15), (.55, 0, -.2), (-.8, 0, .5)], .22, 9, 47)


# ---------------------------------------------------------------- Kaninchenbau, Rast, Blumenwagen
@modell('Kaninchenbau', 'Kaninchenbau', 'Orte', stufen=2, ao=.5, note='Nasen schauen aus den Löchern, Möhrenbeet')
def bau_(a):
    nq = S.q if not fern() else 1; LO = ((.45, .72, .27, 0), (-.72, .60, .23, 0)); n = je(voll=74, pc=36, q=18, pcf=9, qf=7)
    def h(x, z): r = np.hypot(x / 1.55, z / 1.25); return .92 * np.clip(1 - r ** 2.2, 0, 1) ** .9 * (1 + .10 * np.sin(x * 4 + 1) * np.cos(z * 3.4)) - .04
    m = flaeche(lambda u, v: np.stack([np.cos(u * TAU) * v * 1.62, h(np.cos(u * TAU) * v * 1.62, np.sin(u * TAU) * v * 1.32), np.sin(u * TAU) * v * 1.32], -1), n / nq, n * .32 / nq, 'moos', None, minu=n if fern() else 8, minv=3 if fern() else 5); y = m.P[:, 1]; m.C = rampe(['#4a8a2c', '#6cb03a', '#9cd050'], np.clip(.35 + .5 * y + .25 * np.sin(m.P[:, 0] * 7) * np.sin(m.P[:, 2] * 6), 0, 1)); a += m
    def lage_(x, zz):   # Öffnung liegt auf der Böschung, schaut schräg nach außen
        e = .03; n0 = norm(a3([h(x - e, zz) - h(x + e, zz), 2 * e, h(x, zz - e) - h(x, zz + e)])); aus = norm(a3([n0[0], 0, n0[2]])); Z = norm(n0 + aus * .06); X = norm(np.cross([0, 1.0, 0], Z)); Y = np.cross(Z, X); return a3([x, h(x, zz), zz]) + Z * .07, np.stack([X, Y, Z], 1)
    for x, zz, r, _ in LO:
        p, R_ = lage_(x, zz); q = platte(kreis2d(r * 1.04, je(voll=26, pc=18, q=12, pcf=8, qf=7)), .02, 0, 'weiss', '#1c100c').t(0, 0, -.045)
        q = q + rohr([(np.cos(t) * r * 1.04, np.sin(t) * r * 1.0, .02 * np.sin(5 * t)) for t in np.linspace(0, TAU, je(voll=33, pc=19, q=11, pcf=7, qf=7))], lambda t: r * (.24 + .05 * np.sin(t * 25)), 8 / nq if S.art == 'q' else 8, 'erde', '#ffe0b4', geschlossen=True)
        if nah(): q = q + sum((stamm([(np.cos(t) * r * 1.25, r * 1.18 * np.sin(t), .02), (np.cos(t) * r * 1.02, r * .95 * np.sin(t), .12), (np.cos(t) * r * .82, r * (.62 * np.sin(t) - .10), .09)], [.022, .018, .005], 6, 'rinde', '#a87850', rille=0, seg=3) for t in (.75, 1.35, 2.1, 2.6)), M())
        a += q.mat(R_).t(*p); o = norm(a3([R_[0, 2], 0, R_[2, 2]]))
        def zunge(u, v, p=p, o=o, r=r): X = a3([o[2], 0, -o[0]]); q = p + o * (r * (.25 + 1.5 * v))[..., None] + X * ((u - .5) * 2 * r * (.80 + .45 * v) * np.sqrt(np.clip(1.02 - v ** 3, 0, 1)))[..., None]; q[..., 1] = np.vectorize(h)(q[..., 0], q[..., 2]).clip(0) + .055 * np.sin(np.pi * u) ** .6 * np.sin(np.pi * np.clip(.15 + .85 * v, 0, 1)) + .012 * np.sin(u * 17) * np.sin(v * 13) - .012; return q
        zu = flaeche(zunge, je(voll=16, pc=10, q=6, pcf=3, qf=3) / nq, je(voll=16, pc=10, q=6, pcf=3, qf=3) / nq, 'erde', '#ffe0b4', minu=3, minv=3); a += zu
    if nah():
        for (x, zz, r, _), ph in zip(LO, (0, .5)): p, R_ = lage_(x, zz); a.teil(_haeschen().r(8, 0, 0).mat(R_).t(*(p + R_[:, 2] * .03 - a3([0, r * .28, 0]))), p, Motion('starr', osc=6, osc_c=3, axis=(1, 0, .3), bob=.030, bob_c=2, ph=ph))
    g = rng(61); n_ = je(voll=260, pc=120, q=46, pcf=16, qf=9); w = g.uniform(0, TAU, n_); r = np.sqrt(g.uniform(0, 1, n_)); P = np.stack([np.cos(w) * r * 1.5, 0 * w, np.sin(w) * r * 1.2], 1); P[:, 1] = h(P[:, 0], P[:, 2]) - .01; ok = np.all([np.hypot(P[:, 0] - x * 1.12, P[:, 2] - z * 1.14) > r_ * 1.45 for x, z, r_, _ in LO], axis=0); P = P[ok]; a.wiege(halme(P, np.stack([np.cos(w), 0 * w, np.sin(w)], 1)[ok], g.uniform(.14, .30, len(P)), .030 * (260 / n_) ** .5, GRUEN['gras'], .6, seed=9), (0, 0, 0), 1.0, 3)
    for i in range(je(voll=7, pc=7, q=5, pcf=0, qf=0)):   # Möhrenbeet
        x, zz = -1.45 + .26 * (i % 4), 1.32 + .24 * (i // 4); a += dreh([(0, .06), (.035, .05), (.042, .01), (.03, -.06)], 10 / nq if S.art == 'q' else 12, 'weiss', '#f4822c', hart=170).t(x, .04, zz) + dreh([(0, .035), (.09, .02), (.12, -.01)], 9, 'erde', '#a87850', hart=170).t(x, 0, zz); w = np.arange(6) * 1.05; a.wiege(halme(np.tile([x, .09, zz], (6, 1)), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), .24, .040, GRUEN['hell'], .5, seed=i), (x, 0, zz), 4, 3, ph=i * .15)
    for i, (x, zz) in enumerate(((1.2, .8), (-1.15, .2), (.9, -.75))): a.wiege(stiel([(x, h(x, zz) - .02, zz), (x, h(x, zz) + .26, zz)], .007, .005) + bluete((x, h(x, zz) + .27, zz), (0, .8, .6), .07, 8, ('#f0f0ff', '#ffffff'), 'oval', .15, .5, 1, '#ffc830', .34, seed=i), (x, 0, zz), 3, 3, ph=i * .3)


def _haeschen():
    q = S.q; n = lambda v, p, r: je(voll=v, pc=p, q=r) / q; c = '#b88a60'; m = kugel(1, n(20, 12, 8), 'samt', c).s_(.105, .095, .115) + kugel(1, n(12, 8, 6), 'samt', '#f4e4cc').s_(.052, .042, .045).t(0, -.030, .088) + kugel(.016, 7, 'weiss', '#e88a8a').t(0, -.004, .128)
    for s in (-1, 1): m = m + kugel(1, n(14, 9, 6), 'samt', c).s_(.028, .115, .018).t(0, .10, 0).r(-14, 0, -s * 13).t(s * .042, .060, -.02) + kugel(1, n(10, 7, 5), 'samt', '#f0b0a0').s_(.016, .085, .010).t(0, .10, .013).r(-14, 0, -s * 13).t(s * .042, .060, -.02) + kugel(.017, 9, 'weiss', '#1c0f0c').t(s * .070, .022, .076) + kugel(.005, 5, 'weiss', '#ffffff').t(s * .078, .030, .090)
    return m


@modell('Picknick', 'Rast auf der Wiese', 'Orte', stufen=2, ao=.25, note='Schmetterling kreist, Deckenzipfel weht, Dampf über dem Tee')
def picknick(a):
    n = je(voll=54, pc=30, q=14, pcf=8, qf=6) / (S.q if not fern() else 1); m = flaeche(lambda u, v: np.stack([(u - .5) * 2.1, .035 + .014 * np.sin(u * 13 + v * 4) * np.sin(v * 9) + .05 * np.clip(np.abs(u - .5) * 2 - .8, 0, 1) * np.sin(v * 14), (.5 - v) * 1.7], -1), n, n, 'samt', None, dick=.012); k = ((np.floor((m.P[:, 0] + 5) / .21) % 2) + (np.floor((m.P[:, 2] + 5) / .21) % 2))[:, None] / 2; m.C = lin('#fff2e4') * (1 - k) + lin('#d84040') * k; a += m
    if fern(): a += quader(.44, .3, .3, 'stroh', 0, 0, '#c89048', bs=1).t(-.55, .18, -.35); return
    # Korb mit Deckel
    KO = _korb(.26, .26).s_(1.25, 1, 1); a += KO.t(-.55, .045, -.40); a += platte(kreis2d(.29, 24, .24), .03, .006, 'stroh', '#e8b868').r(-68, 0, 0).t(-.55, .42, -.62)
    a += rohr(spline([(-.66, .30, -.42), (-.60, .42, -.34), (-.52, .56, -.26)], 3), lambda t: .038 * np.sin(np.pi * (.12 + .8 * t)) ** .5, 9, 'pilz', '#e8a850'); a += dreh(spline([(.045, 0), (.05, .02), (.05, .20), (.016, .27), (.016, .36), (.022, .37), (0, .37)], 2)[::-1], 14, 'weiss', '#2c7a50', hart=60).r(16, 0, 10).t(-.44, .16, -.44)
    a += quader(.46, .025, .30, 'eiche', .008, 0, HELL).t(.32, .062, -.20); kaese = platte(np.array([(0, 0), (.20, 0), (.16, .11), (.06, .13)]), .10, .008, 'weiss', '#ffd04a').r(-90, 0, 0).t(.14, .078, -.12); a += kaese + sum((kugel(.016, 7, 'weiss', '#e0a020').t(.20 + .04 * i, .170 if i % 2 else .13, -.12 + .0 * i) for i in range(3)), M())
    a += dreh(spline([(0, .10), (.06, .09), (.10, .055), (.105, .02), (0, 0)], 3), 18, 'pilz', '#d8944a', hart=170).t(.45, .075, -.24)
    a += sum((_apfel(.05, i + 1).t(.05 + .10 * i, .09, .22 + .05 * (i % 2)) for i in range(3)), M())
    for x, z, w in ((.55, .28, 20), (-.18, .42, 200)):
        a += (dreh(spline([(.030, 0), (.045, .010), (.055, .05), (.060, .085), (.054, .085), (.045, .03), (0, .02)], 2)[::-1], 18, 'weiss', '#8ad0e0', hart=60) + dreh([(0, .068), (.052, .068)], 14, 'weiss', '#b8682c') + rohr([(.055 + .030 * np.sin(t), .048 + .026 * np.cos(t), 0) for t in np.linspace(0, np.pi, 9)], .008, 6, 'weiss', '#8ad0e0') + dreh([(0, .004), (.075, .006), (.085, .014), (.075, 0), (0, 0)], 18, 'weiss', '#f4fbff')).r(0, w, 0).t(x, .055, z)
        if nah(): a.teil(kugel(.022, 7, 'weiss', '#f8f8f8').s_(1, 1.6, 1).t(x, .17, z), (x, .17, z), dampft(.34, 4, 1.9, ph=x % 1))
    a += quader(.17, .028, .12, 'papier', .004, 0, '#3c6ab0').r(0, 24, 0).t(.80, .062, -.02) + quader(.155, .020, .11, 'papier', 0, 0, '#fff4dc').r(0, 24, 0).t(.803, .066, -.018)
    F = (platte(np.array([(0, .004), (.055, .055), (.075, .020), (.05, -.012), (.045, -.050), (.012, -.035)]), .002, 0, 'bluete', '#ffb02c').r(-90, 0, 0)); a.teil((F + F.sx() + kugel(.007, 6, 'weiss', '#3a2418').s_(1, 1, 4.2)).r(-20, 0, 12).t(.50, .62, 0), (0, .55, 0), Motion('starr', spin=-1.0, axis=(.08, 1, .05), bob=.12, bob_c=5))
    tuffs(a, [(1.15, 0, .5), (-1.15, 0, .3), (.5, 0, -.98), (-1.05, 0, -.85)], .24, 9, 53)


@modell('Blumenwagen', 'Alter Wagen voller Blumen', 'Orte', stufen=2, ao=.5, note='Blüten wiegen sich, Schmetterlinge flattern')
def blumenwagen(a):
    g = rng(71); nq = S.q if not fern() else 1; Y = .62
    for i in range(5): a += holz((-.98, Y, -.40 + .20 * i), (.98, Y, -.40 + .20 * i), .185, .045, [HELL, MITTEL][i % 2], n=(0, 1, 0))
    for z in (-.50, .50):
        for k in range(2): a += holz((-1.0, Y + .12 + .19 * k, z), (1.0, Y + .12 + .19 * k + .01, z), .165, .035, [MITTEL, HELL][k])
        for x in (-.92, 0, .92): a += holz((x, Y - .10, z * 1.06), (x, Y + .46, z * 1.10), .075, .05, DUNKEL)
    for x in (-1.0, 1.0): a += sum((holz((x, Y + .12 + .19 * k, -.48), (x, Y + .12 + .19 * k, .48), .165, .035, [HELL, MITTEL][k], n=(1, 0, 0)) for k in range(2)), M())
    def rad(R): 
        q = rohr([(np.cos(t) * R, np.sin(t) * R, 0) for t in np.linspace(0, TAU, je(voll=41, pc=25, q=15, pcf=9, qf=8))], .042, 8, 'eiche', MITTEL, geschlossen=True) + rohr([(np.cos(t) * (R + .035), np.sin(t) * (R + .035), 0) for t in np.linspace(0, TAU, je(voll=41, pc=25, q=15, pcf=9, qf=8))], .020, 6, 'metall', EI2, .6, geschlossen=True) + dreh([(0, .09), (.05, .085), (.075, .03), (.075, -.05), (0, -.05)], 14, 'eiche', DUNKEL).r(90, 0, 0)
        return q + sum((holz((0, 0, 0), (np.cos(w) * R, np.sin(w) * R, 0), .055, .04, HELL) for w in np.arange(8) * TAU / 8), M())
    for x, z, k in ((-.62, .62, 0), (.62, .62, 6), (-.62, -.62, 20)): a += rad(.40).r(0, 0 if z > 0 else 180, k).t(x, .42, z)
    a += rad(.40).r(-74, 0, 12).t(.95, .13, -1.02); a += rohr([(.62, .42, -.55), (.62, .42, .55)], .035, 8, 'eiche', DUNKEL) + rohr([(-.62, .42, -.55), (-.62, .42, .55)], .035, 8, 'eiche', DUNKEL); a += brocken((.17, .21, .17), 72, 12, 18, 4, moos=MOOS, c='#b8a898', mh=.6).t(.62, .19, -.60)
    a += holz((-1.0, .56, 0), (-1.95, .10, .10), .09, .08, MITTEL); a += quader(1.92, .22, .94, 'erde', .02, 0, '#8a6448', bs=2).t(0, Y + .20, 0)
    # Blumenfülle, in Büscheln für den Wind
    F = [('#d83a1c', '#ff8050'), ('#e05a78', '#ffb4c0'), ('#f0f0ff', '#ffffff'), ('#6a50d0', '#b8a0ff'), ('#f0a010', '#ffe04a')]; z_ = je(voll=46, pc=34, q=15, pcf=8, qf=6)
    for s in range(4):
        m = M(); xs = -.72 + .48 * s
        for k in range(s, z_, 4): x, zz, h = xs + g.uniform(-.24, .24), g.uniform(-.44, .44), g.uniform(.14, .42); o = norm(a3([(x - 0) * .35 + g.normal(0, .15), .85, zz * .7])); p0 = a3([x, Y + .30, zz]); p = p0 + o * h; m = m + stiel([p0, (p0 + p) / 2 + [0, .02, 0], p], .007, .005, n=5, seg=2) + bluete(p, o, g.uniform(.075, .12) * (1 if nah() else 1.5), [6, 8, 9, 5, 7][k % 5], F[k % 5], ['oval', 'keil', 'oval', 'rund', 'spitz'][k % 5], .2, .6, 1 + (k % 5 == 1), '#ffd24a', .26, seed=k)
        L = je(voll=150, pc=60, q=22, pcf=9, qf=6); P = np.stack([xs + g.uniform(-.27, .27, L), Y + .30 + g.uniform(0, .16, L), g.uniform(-.50, .50, L)], 1); d = norm(np.stack([g.normal(0, .5, L), g.uniform(-.2, .9, L), g.normal(0, .5, L) + P[:, 2] * 1.6], 1)); q = (150 / L) ** .42; m = m + blaetter(P, d, norm(d * .2 + [0, 1.0, 0]), .15 * q, .085 * q, rampe(GRUEN['busch'], g.uniform(.2, .95, L)), 'oval', None, 'blatt', 'gras', .5, g); a.wiege(m, (xs, Y + .2, 0), 2.0, 2 + s % 3, (.5, 0, 1), ph=s * .25)
    for i, (x, zz, l) in enumerate(((-.5, .54, .42), (.3, .54, .52), (.8, .54, .36), (0, -.54, .45))): a.wiege(efeu([(x, Y + .42, zz), (x + .06, Y + .2, zz * 1.06), (x - .04, Y + .40 - l, zz * 1.08)], 40, 80 + i, .085, .075, akzent='#ffb4c0', akz=.12, streu=.05), (x, Y + .42, zz), 1.5, 3, ph=i * .3)
    if nah():
        for i, (x, y, c) in enumerate(((-.3, 1.35, '#5aa8ff'), (.45, 1.25, '#ffb02c'))): F_ = platte(np.array([(0, .004), (.055, .055), (.075, .020), (.05, -.012), (.045, -.050), (.012, -.035)]), .002, 0, 'bluete', c).r(-90, 0, 0); a.teil((F_ + F_.sx() + kugel(.007, 6, 'weiss', '#3a2418').s_(1, 1, 4.2)).r(-15, 180 * i, 10).t(x + .35, y, 0), (x, y, 0), Motion('starr', spin=1 - 2 * i, axis=(.1, 1, .1), bob=.10, bob_c=4 + i))
    tuffs(a, [(-1.2, 0, .6), (1.15, 0, .5), (0, 0, .85), (-.2, 0, -.8), (1.5, 0, -1.1)], .34, 12, 57)


# ---------------------------------------------------------------- Ballon am Himmel
@modell('Ballon', 'Heißluftballon', 'Himmel', stufen=2, ao=.6, note='Schwebt über die Wiese, Brenner flackert, Wimpel wehen')
def ballon(a):
    nq = S.q if not fern() else 1; n = je(voll=96, pc=48, q=24, pcf=24, qf=24); kv = [(0, 9.9), (1.3, 9.72), (2.6, 8.9), (3.25, 7.5), (3.10, 6.1), (2.25, 4.55), (1.25, 3.35), (.80, 2.75), (.78, 2.70)]; h = dreh(spline(kv, je(voll=7, pc=4, q=2)) if not fern() else kv[::2], n / nq, 'samt', '#ffffff', hart=170, skal=.5)
    if S.art != 'voll': J = h.F.ravel(); h = M(h.P[J], h.N[J], h.U[J], h.C[J], h.G[J], np.arange(len(J)).reshape(-1, 3), h.K)   # Bahnen scharf getrennt: jedes Dreieck hat eine Farbe
    w = np.arctan2(h.P[:, 2], h.P[:, 0]); r = np.hypot(h.P[:, 0], h.P[:, 2]); k = np.abs(np.cos(w * 6)); f = 1 - .055 * (1 - k ** .5); h.P[:, 0] *= f; h.P[:, 2] *= f; mw = w if S.art == 'voll' else np.repeat(np.arctan2(h.P[:, 2].reshape(-1, 3).mean(1), h.P[:, 0].reshape(-1, 3).mean(1)), 3); s = np.floor((mw / TAU + 1) * 12 + .5) % 4; F = [lin(c) for c in ('#e84a30', '#ffd04a', '#3c9ab8', '#fff2dc')]; h.C = np.select([(s == i)[:, None] for i in range(4)], F) * (.80 + .28 * k)[:, None]
    y = h.P[:, 1]; b = (np.abs(y - 6.75) < .42)[:, None]; h.C = np.where(b, lin('#2c4a8a') * (.85 + .2 * k)[:, None], h.C); a += h
    for i in range(je(voll=12, pc=12, q=6, pcf=0, qf=0)): q = platte(stern2d(5, .12, .30), .03, 0, 'metall', GOLD, 1.0).t(0, 6.75, 3.26); a += q.r(0, 360 * i / je(voll=12, pc=12, q=6) + 15, 0)
    for yy, rr in ((6.32, 3.19), (7.18, 3.22), (2.72, .82)): a += rohr([(np.cos(t) * rr, yy, np.sin(t) * rr) for t in np.linspace(0, TAU, je(voll=61, pc=37, q=17, pcf=11, qf=9))], .045, 7 / nq if S.art == 'q' else 7, 'metall', GOLD, 1.0, geschlossen=True)
    # Korb
    kn = je(voll=11, pc=7, q=4, pcf=2, qf=2); k_ = je(voll=49, pc=29, q=13, pcf=9, qf=7)
    for i in range(kn): t = (i + .5) / kn; a += rohr([(np.cos(u) * (.58 + .10 * t) * (1 + .016 * np.sin(u * 12 + i * np.pi)), .92 * t, np.sin(u) * (.58 + .10 * t) * (1 + .016 * np.sin(u * 12 + i * np.pi))) for u in np.linspace(0, TAU, k_)], .92 / kn * .60, 6 / nq if not fern() else 4, 'stroh', ['#c88a40', '#a86c2c'][i % 2], geschlossen=True)
    a += rohr([(np.cos(u) * .72, .94, np.sin(u) * .72) for u in np.linspace(0, TAU, k_)], .065, 8 / nq if S.art == 'q' else 8, 'leder', '#8a4a34', geschlossen=True); a += dreh([(0, .03), (.6, .03)], 16, 'eiche', HELL)
    for i in range(8 if not fern() else 4): u = i * TAU / (8 if not fern() else 4) + .39; a += rohr([(np.cos(u) * .70, .94, np.sin(u) * .70), (np.cos(u) * .80, 2.74, np.sin(u) * .80)], .016, 5, 'seil', '#ffeab8')
    a += dreh([(.10, 1.86), (.13, 1.84), (.13, 1.70), (.05, 1.64), (0, 1.64)], 12, 'metall', EI, .8) + sum((rohr([(np.cos(u) * .74, 1.75, np.sin(u) * .74), (0, 1.72, 0)], .014, 5, 'metall', EI, .8) for u in np.arange(4) * TAU / 4 + .39), M())
    if not fern():
        a.teil(dreh(spline([(0, .62), (.05, .40), (.10, .16), (.07, 0), (0, 0)], 2), 9, 'weiss', '#ffb040', hart=170).stoff('flamme').t(0, 1.86, 0), (0, 1.86, 0), flackert(.16, 18))
        for i in range(4): u = i * TAU / 4; a += dreh(spline([(0, .34), (.05, .33), (.10, .24), (.11, .10), (.07, 0), (0, 0)], 2), 9, 'samt', '#d8b070', hart=170).t(np.cos(u) * .74, .42, np.sin(u) * .74)
        for i in range(8): u0, u1 = i * TAU / 8, (i + 1) * TAU / 8; a += rohr(spline([(np.cos(u0) * .75, .90, np.sin(u0) * .75), (np.cos((u0 + u1) / 2) * .80, .76, np.sin((u0 + u1) / 2) * .80), (np.cos(u1) * .75, .90, np.sin(u1) * .75)], 3), .020, 5, 'samt', ['#e84a30', '#ffd04a'][i % 2])
        for i in range(4): u = i * TAU / 4 + .8; b = a3([np.cos(u), 0, np.sin(u)]); X = a3([-np.sin(u), 0, np.cos(u)]); a.tuch(flaeche(lambda p, q, b=b, X=X: (b * .83)[None, None] + X * ((p - .5) * .34 * (1 - q * .999))[..., None] + a3([0, 1.0, 0]) * (2.66 - .62 * q)[..., None], 5 / nq, 7 / nq, 'samt', ['#e84a30', '#ffd04a', '#3c9ab8', '#fff2dc'][i], dick=.006, minu=2, minv=3), .07, 4, b, oben=2.66)
