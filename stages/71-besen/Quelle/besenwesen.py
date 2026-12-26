"""Grundgerüst der Skins, Tiere, Köpfe, Figuren und Kleinteile."""
from besenteile import *
from besenteile import _gitter
from bau import platte, quader, kreis2d, stern2d, mond2d
B3 = lambda *q: A3(*q)
WEISS_ = '#ffffff'


def grund(a, stoff='eiche', c='#8a6440', g=.2, sat=None, bue=None, r=.100, bogen=(.22, .06, 0, 0), knoten=(), wel=.0, mod=None, bis=3.7, von=-1.9, kappe=True, dick=(1.05, 1.0, .92), n=34, y=(-.66, .62)):
    """Stiel, Sattel und Steigbügel. sat = dict für sattel(), bue = dict für buegel(). Gibt den Halbmesser R(y) zurück."""
    a.biegung = standardbogen(*bogen); pr = [(r * .82, von), (r * dick[0] * .97, von + .35), (r * dick[0], -.8), (r * dick[1] * 1.03, 0), (r * dick[1], .8), (r * (dick[1] + dick[2]) / 2, (.8 + bis) / 2), (r * dick[2], bis - .06)] + ([(r * dick[2] * .7, bis - .012), (0, bis)] if kappe else []); R = rad(pr[:7])
    a += koernung(pr, stoff, c, knoten, n, wel, g) if knoten or wel else gl(schaft(pr, stoff, c, n, mod=mod, fein=5), g)
    if sat is not None: a.sitz = sattel(a, **{'y': y, **sat})
    if bue is not None: buegel(a, **bue)
    return R


def zwinge(a, c=GO, y=-1.14, r=1.0, stein=None, n=4, art='glocke', stoff='metall', band=True, h=.50):
    """Fassung am Ansatz des Schweifs."""
    P = [(.10, y), (.158 * r, y - .06), (.186 * r, y - .20), (.166 * r, y - h * .68), (.198 * r, y - h * .90), (.150 * r, y - h)]; m = dreh(spline(P, nq(4, 3, 2)), nq(40, 30, 16) / S.q, stoff, c, hart=50); a += me(m, c) if stoff == 'metall' else gl(m, .4)
    if band: a += zierband(y - .28, y - .14, .186 * r, .180 * r, c, rand=.014)
    if stein: a += summe(auge_stein(ri(w, .190 * r, y - .21), ri(w), .034, stein, c, 8, i) for i, w in enumerate(np.arange(n) * TAU / n + OBEN))


def lappen(U, p, X, Y, c0, c1, rand=None, stoff='bluete', g=.2, woelb=0.0, mat=None, k=None, randb=.12, mitte=None):
    """Flache Form mit Umriss U (Punkte, 2) in der Ebene X/Y, Farbe von der Mitte zum Rand, leicht gewölbt."""
    U = np.asarray(U, float); C = spline([(q[0], q[1], 0) for q in np.vstack([U, U[:1]])], k or nq(4, 3, 1))[:-1, :2]; m0 = C.mean(0) if mitte is None else np.asarray(mitte, float); X, Y = norm(np.asarray(X, float)), norm(np.asarray(Y, float)); N = np.cross(X, Y); t = [0, .55, 1 - randb, 1] if rand and S.art != 'q' else [0, .6, 1]; P = []; F = []; Cc = []; n = len(C)
    fa = {0: lin(c0), 1: lin(c1)}
    for j, q in enumerate(t):
        for i in range(n): v = m0 + (C[i] - m0) * q; P.append(np.asarray(p, float) + X * v[0] + Y * v[1] + N * woelb * (1 - q * q)); Cc.append(lin(rand) if rand and j == len(t) - 1 else fa[0] * (1 - min(1, q * 1.1)) + fa[1] * min(1, q * 1.1))
    for j in range(len(t) - 1):
        for i in range(n): A, B, D, E = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; F += ([(A, B, D)] if j else []) + [(A, D, E)]
    P = np.array(P); F = np.array(F); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) @ N; F = F if fn.sum() > 0 else F[:, ::-1]; Q = np.array([m0 + (C[i] - m0) * q for q in t for i in range(n)]); m = M(P, np.tile(N, (len(P), 1)), uv(stoff, Q[:, 1], Q[:, 0] + .3), None, None, F); m.C = np.clip(np.array(Cc), 0, 1.3); m = gl(m, g); return m.stoff(mat) if mat else m


def haar(W, D, l, r, farben, fall=.3, stoff='seil', n=3, kp=None, seed=1, wel=.03, spitze=.15, g=0.0, mat=None):
    """Haarsträhnen: Wurzeln W, Richtungen D."""
    z = np.random.default_rng(seed); W, D = np.asarray(W, float), norm(np.asarray(D, float)); m = len(W); kp = kp or nq(7, 5, 3); t = np.linspace(0, 1, kp); L = np.broadcast_to(np.asarray(l, float), (m,)) * z.uniform(.8, 1.12, m); P = W[:, None] + D[:, None] * (L[:, None] * t[None])[..., None]; P[..., 2] -= fall * L[:, None] * t[None] ** 2; s = norm(np.cross(D, z.normal(size=(m, 3)))); P = P + s[:, None] * (wel * np.sin(t[None] * 5 + z.uniform(0, 6, (m, 1))) * t[None])[..., None]
    c = z.uniform(0, 1, m); return gl(zweige(P, r, r * spitze, rampe(farben, c * .5), rampe(farben, .4 + c * .6), stoff, n, 0, seed, mat), g)


def kreis(n, r, y=0.0, ph=0.0): w = np.arange(n) * TAU / n + ph; return np.stack([cos(w) * r, 0 * w + y, sin(w) * r], 1), np.stack([cos(w), 0 * w, sin(w)], 1)


def auge(p, r, iris='#ffc040', pupille='#0c0604', d=(0, 1, 0), schlitz=0, weiss=None):
    """Glänzendes Auge mit Pupille in Richtung d."""
    d = norm(np.asarray(d, float)); p = np.asarray(p, float); m = kugel(r, 14, 'weiss', weiss or iris).stoff('leucht').t(*p)
    if weiss: m = m + setz(kugel(r * .72, 11, 'weiss', iris).stoff('leucht').s_(1, .45, 1), p + d * r * .74, d)
    pu = kugel(r * (.44 if not schlitz else .98), 10, 'weiss', pupille); pu = pu.s_(1, .5, 1) if not schlitz else pu.s_(.30, .30, .92); return m + gl(setz(pu, p + d * r * (.92 if not schlitz else .80), d), .6) + setz(kugel(r * .17, 6, 'weiss', '#ffffff').stoff('leucht'), p + d * r * 1.02 + B3(r * .18, 0, r * .34), d)


def tierkopf(a, name, p, s, eltern='Stab', c=('#8a6a4a', '#e8d8c0'), kopf=(.058, .066, .054), schnauze=(.06, .034, .022), ohren=('spitz', .06, '#e0a090'), nase='#201418', augen='#ffc040', pupille='#140a04', stoff='samt', g=.1, zahn=None, maul=(-3, -20), ap=(.036, .098, .030), ar=.0125, hals=(.050, .10), extra=None, vox=.0048, lenk=KOPFLENK, schlitz=0, weiss=None, nr=.011, ab=.0, tris=3400, maske=None, ruhe=None):
    """Säugetier-, Echsen- oder Fabelkopf: Schnauze (Länge, Halbmesser hinten, vorn), ohren (spitz, rund, lang | None). Gibt (Knochen, O) zurück."""
    O = lambda m: ort(m, p, s); L, r0, r1 = schnauze; k = a.kn(name, p, eltern, ruhe=ruhe or dict(r=[(Z_, 6, 1, 0), (X_, 3, 3, .2)]), auf=dict(r=[(X_, 6)]), stoss=dict(r=[(X_, 14)]), lenk=lenk); ve = .098 + L
    def kf(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); f = sdf.smin(sdf.ellipsoid(Q, B3(0, .058, .012), B3(*kopf)), sdf.cone(Q, B3(0, -hals[1], -.018), B3(0, .03, .0), hals[0] * 1.06, hals[0]), .03); f = sdf.smin(f, sdf.cone(Q, B3(0, .086, -.004), B3(0, ve, -.010 - ab), r0, r1), .022); f = sdf.smin(f, sdf.cone(Q, B3(ap[0] - .010, ap[1] + .010, ap[2] + ar * 1.25), B3(ap[0] + .010, ap[1] - .024, ap[2] + ar * 1.1), .007, .009), .012)
        f = sdf.smax(f, -sdf.ellipsoid(Q, B3(ap[0] + ar * .8, ap[1] + ar * .35, ap[2]), B3(ar * 1.05, ar * 1.25, ar * 1.1)), .006); return extra(f, Q) if extra else f
    w = max(kopf[0], hals[0]) + .03; m = weichform(kf, (-w, -hals[1] - .06, -.10), (w, ve + r1 + .02, .12), vox, tris, 'atlas', '#ffffff', stoff, pc=.55, q=.15); o = np.clip((m.P[:, 2] + .012) / .035 + .5, 0, 1); m.C = m.C * misch(c[1], c[0], o)
    if maske: m.C = maske(m, m.C)
    a.teil(O(gl(m, g)), k); ks = a.kn(name + 'kiefer', p + B3(0, .066, -.026) * s, k, auf=dict(r=[(X_, maul[1])]), stoss=dict(r=[(X_, -14)]), extra={'Idle': lambda q: dict(r=[(X_, maul[0] - 8 * np.maximum(0, sin(TAU * q * 2)) ** 6)])})
    uk = lambda P: sdf.cone(np.c_[np.abs(P[:, 0]), P[:, 1:]], B3(0, .070, -.030), B3(0, ve - .010, -.010 - ab - r1 * .95), r0 * .72, r1 * .66); m = weichform(uk, (-.05, .02, -.09 - ab), (.05, ve + .02, .01), vox * 1.1, int(tris * .32), 'atlas', '#ffffff', stoff, pc=.5, q=.14); m.C = m.C * lin(c[1]); a.teil(O(gl(m, g)), ks)
    if nase: a.teil(O(gl(kugel(nr, 10, 'horn', nase).s_(1.25, .8, .9).t(0, ve + r1 * .82, -.004 - ab + r1 * .35), .6)), k)
    for q in (1, -1):
        d = norm(B3(q * .85, .50, .16)); a.teil(O(auge((q * ap[0], ap[1], ap[2]), ar, augen, pupille, d, schlitz, weiss)), k)
        if ohren:
            t, gr, ci = ohren; e = a.kn(name + 'ohr' + ('r' if q > 0 else 'l'), p + B3(q * kopf[0] * .62, .030, kopf[2] * .82) * s, k, ruhe=dict(r=[(Y_, q * 5, 3, .1 * q), (X_, 4, 2, .3 * q)]), auf=dict(r=[(X_, 26)]), extra={'Ladung': lambda u, q=q: dict(r=[(X_, 5 * sin(TAU * (u * 6 + .1 * q)))])}); b = B3(q * kopf[0] * .62, .028, kopf[2] * .74)
            if t == 'rund': a.teil(O(gl(kugel(gr * .5, 14, stoff, c[0]).s_(1, .36, 1).t(*(b + B3(q * gr * .22, 0, gr * .30))), g) + gl(kugel(gr * .36, 12, stoff, ci).s_(1, .30, 1).t(*(b + B3(q * gr * .22, gr * .10, gr * .30))), g)), e)
            else:
                l = gr * (2.1 if t == 'lang' else 1.0); sp = b + B3(q * gr * .30, -gr * (.55 if t == 'lang' else .12), l); a.teil(O(gl(lappen([(-.44, 0), (-.40, .40), (-.10, .92), (0, 1), (.12, .90), (.42, .38), (.44, 0), (0, -.10)], b, B3(1, 0, 0) * 1, sp - b, ci, c[0], c[0], stoff, g, 0, mitte=(0, .30)).kopie() if False else lappen(np.array([(-.40, 0), (-.38, .40), (-.12, .90), (0, 1), (.12, .90), (.38, .40), (.40, 0), (0, -.08)]) * [gr * .80, l], b, (1, q * .5, 0), sp - b, ci, c[0], c[0], stoff, g, -gr * .22, mitte=(0, l * .28)), g)), e)
        if zahn:
            n = nq(5, 4, 3)
            for i in range(n): y = .098 + (L - .004) * (i + .4) / n; x = r0 + (r1 - r0) * (i + .4) / n; gr = 1.9 if i == n - 1 else 1; a.teil(O(gl(dorn([(q * x * .74, y, -.014 - ab * (i / n) - x * .52), (q * x * .76, y + .003, -.014 - ab * (i / n) - x * .52 - .010 * gr)], .0040, .0004, 5, 'knochen', (zahn, '#ffffff'), 1, rille=0), .5)), k)
    return k, O


def maus(a, p, s, eltern='Stab', c=('#9a7a5a', '#f0e0d0'), name='Maus', ohr=('rund', .075, '#f0a8a0')):
    """Kleines Tier, das vorn auf dem Stiel sitzt: Körper, Kopf mit Ohren, Pfoten, Schwanz."""
    k = a.kn(name, p, eltern, ruhe=dict(s=[((.04, 0, .05), 3, 0)]), auf=dict(r=[(X_, -14)]), stoss=dict(r=[(X_, 12)])); O = lambda m: ort(m, p, s); a.teil(O(gl(kugel(.070, 18, 'samt', c[0]).s_(.9, 1.25, .92).t(0, -.01, .058), .05) + gl(kugel(.052, 14, 'samt', c[1]).s_(.9, 1.1, .8).t(0, .028, .040), .05)), k)
    tierkopf(a, name + 'kopf', np.asarray(p, float) + B3(0, .055, .105) * s, s * .95, k, c, kopf=(.050, .055, .046), schnauze=(.030, .026, .012), ohren=ohr, augen='#2a1408', pupille='#000000', ap=(.030, .092, .022), ar=.0095, hals=(.036, .03), nase='#e87a80', nr=.0075, tris=1700, maul=(-2, -10))
    for q in (1, -1): a.teil(O(gl(kugel(.020, 9, 'samt', c[1]).s_(.8, 1.5, .7).t(q * .040, .066, .010), 0) + gl(kugel(.030, 9, 'samt', c[0]).s_(.7, 1.4, .8).t(q * .058, -.028, .022), 0)), k)
    a.entlang(O(gl(rohr(kurve([(0, -.085, .030), (.02, -.15, .035), (-.02, -.22, .06), (.02, -.28, .05)]), lambda t: .009 * (1 - .7 * t), nq(7, 6, 4) / S.q, 'samt', '#f0b0a8'), 0)), a.kette(name + 'schwanz', [np.asarray(p, float) + B3(0, -.085 - .09 * i, .03) * s for i in range(2)], k, fn=lambda j: dict(ruhe=dict(r=[(Z_, 14, 2, -j * .2)]), extra={'Ladung': lambda q, j=j: dict(r=[(Z_, 16 * sin(TAU * (q * 7 - j * .2)))])}))); return k


def vogel(a, name, p, s, eltern='Stab', c=('#2a2a34', '#5a5a70'), bauch='#c0b8c8', schnabel='#e8a030', schlag_=(38, 12, 5), auge_='#1a0c08', d=0.0, sitzt=False):
    """Kleiner Vogel (Flug nach +y). schlag_ = Grad, Schläge je Idle-Durchlauf und in Fahrt."""
    k = a.kn(name, p, eltern, ruhe=dict(t=[((0, 0, .03 * s), 4, 0)], r=[(Z_, 6, 2, .1)]) if not sitzt else dict(r=[(Z_, 9, 2, .1), (X_, 5, 3, 0)]), auf=dict(r=[(X_, -14)] if sitzt else [])); O = lambda m: ort(m, p, s); f = nq(8, 5, 3)
    a.teil(O(gl(kugel(.055, 16, 'gefieder', c[0]).s_(.86, 1.6, .86), .2) + gl(kugel(.046, 12, 'gefieder', bauch).s_(.86, 1.5, .8).t(0, .010, -.014), .1) + gl(kugel(.040, 14, 'gefieder', c[0]).t(0, .092, .030), .2) + gl(dorn([(0, .122, .030), (0, .172, .022)], .014, .001, 7, 'horn', (schnabel, schnabel), 2, rille=0), .5)), k)
    for q in (1, -1):
        a.teil(O(auge((q * .030, .108, .040), .0085, auge_, '#000000', (q * .8, .5, .2))), k); w = a.kn(name + 'fl' + ('r' if q > 0 else 'l'), np.asarray(p, float) + B3(q * .034, .02, .022) * s, k, extra={'Idle': lambda t, q=q: dict(r=[(Y_, -q * ((8 + schlag_[0] * sin(TAU * t * schlag_[1])) if not sitzt else -55 + 30 * np.maximum(0, sin(TAU * t * 9)) * (np.sin(TAU * t * 2) > .8)))]), 'Ladung': lambda t, q=q: dict(r=[(Y_, -q * (8 + schlag_[0] * .8 * sin(TAU * t * schlag_[2])))]), 'Wirken': lambda t, q=q: dict(r=[(Y_, -q * (10 + schlag_[0] * 1.2 * sin(TAU * t * 3)))])})
        n = nq(8, 6, 4); m = M()
        for i in range(n): t = i / (n - 1); m = m + feder((q * (.03 + .11 * t), .02 + .01 * t, .022), (q * (.15 + 1.2 * t ** 1.4), -1 + .5 * t, 0), (0, 0, 1), .13 + .03 * sin(t * 3), .046, c, c[1], .06, n=f, seed=i)
        a.teil(O(gl(m + summe(feder((q * (.03 + .11 * (i + .5) / 4), .03, .030), (q * .5, -1, 0), (0, 0, 1), .070, .042, (c[1], c[0]), c[1], .06, n=nq(5, 4, 2), seed=i + 9) for i in range(nq(4, 4, 3))), .25)), w)
    a.teil(O(gl(summe(feder((0, -.065, .004), (u, -1, .05), (0, 0, 1), .13, .040, c, c[1], .04, n=f, seed=30 + i) for i, u in enumerate(np.linspace(-.35, .35, nq(5, 4, 3)))), .2)), k); return k


FALTER_O = np.array([(0, 0), (.25, .55), (.62, .95), (.98, 1.0), (.92, .60), (.66, .22), (.30, -.05)]); FALTER_U = np.array([(0, .02), (.34, .02), (.66, -.16), (.70, -.52), (.46, -.82), (.30, -.62), (.12, -.40)])
def falter(a, name, p, s, eltern='Stab', c=('#ff70b0', '#7a30d0'), rand='#1a0c24', schlag_=(52, 14, 7), leucht=False, uo=FALTER_O, uu=FALTER_U, leib=True, ruhe=12, stoff='bluete'):
    """Schmetterling (Flug nach +y) mit schlagenden Flügeln."""
    k = a.kn(name, p, eltern, ruhe=dict(t=[((0, 0, .05 * s), 3, 0), ((.03 * s, 0, 0), 2, .2)])); O = lambda m: ort(m, p, s); mt = 'leucht' if leucht else None
    if leib: a.teil(O(gl(kugel(.05, 12, 'samt', rand).s_(.7, 3.2, .7), .2) + summe(rohr(kurve([(q * .015, .15, .02), (q * .07, .26, .08), (q * .11, .30, .06)]), .006, 4, 'horn', rand) for q in (1, -1))), k)
    for q in (1, -1):
        w = a.kn(name + ('r' if q > 0 else 'l'), p, k, extra={n: (lambda t, q=q, z=z: dict(r=[(Y_, -q * (ruhe + schlag_[0] * sin(TAU * t * z)))])) for n, z in (('Idle', schlag_[1]), ('Ladung', schlag_[2]), ('Wirken', 3))}); a.teil(O(lappen(uo * [q * .62, .62], (0, .02, .02), X_, Y_, c[0], c[1], rand, stoff, .3, .02, mt) + lappen(uu * [q * .62, .62], (0, .02, .0), X_, Y_, c[1], c[0], rand, stoff, .3, .02, mt)), w)
    return k


def biene(a, name, p, s, eltern='Stab'):
    k = a.kn(name, p, eltern, ruhe=dict(t=[((0, 0, .04 * s), 5, 0), ((.03 * s, 0, 0), 4, .3)], r=[(Z_, 12, 3, 0)])); O = lambda m: ort(m, p, s); m = kugel(.06, 16, 'samt', '#ffc020').s_(.85, 1.45, .85); t = (sin(m.P[:, 1] * 95) > .1)[:, None]; m.C = m.C * np.where(t, 1, .06); a.teil(O(gl(m, .2) + gl(kugel(.042, 12, 'samt', '#2a1c10').t(0, .095, .01), .2) + summe(auge((q * .026, .118, .022), .014, '#ffffff', '#000000', (q * .5, .8, .2)) for q in (1, -1)) + gl(dorn([(0, -.08, 0), (0, -.125, -.005)], .010, .001, 5, 'horn', ('#2a1c10', '#000000'), 1, rille=0), .4) + summe(rohr([(q * .012, .12, .045), (q * .03, .155, .085)], .005, 4, 'horn', '#2a1c10') for q in (1, -1))), k)
    for q in (1, -1): w = a.kn(name + ('r' if q > 0 else 'l'), np.asarray(p, float) + B3(q * .02, .02, .045) * s, k, extra={n: (lambda t, q=q, z=z: dict(r=[(Y_, -q * (24 + 34 * sin(TAU * t * z)))])) for n, z in (('Idle', 25), ('Ladung', 11), ('Wirken', 5))}); a.teil(O(lappen(np.array([(0, 0), (.06, .05), (.15, .05), (.17, 0), (.12, -.045), (.05, -.03)]) * [q, 1], (q * .02, .02, .045), X_, Y_, '#ffffff', '#c8e8ff', '#90b0d0', 'bluete', .5, .01)), w)
    return k


def totenkopf(s=1.0, c=('#8a7a60', '#fff4dc'), auge_='#ff5020', kiefer=False):
    """Schädel (Blick nach +y); ohne Unterkiefer, der ist das zweite Teil."""
    def kf(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); f = sdf.smin(sdf.ellipsoid(Q, B3(0, -.02, .055), B3(.098, .115, .098)), sdf.ellipsoid(Q, B3(0, .060, -.035), B3(.058, .046, .050)), .04); f = sdf.smin(f, sdf.cone(Q, B3(.050, .070, -.004), B3(.088, .020, .004), .017, .014), .02); f = sdf.smax(f, -sdf.ellipsoid(Q, B3(.040, .098, .032), B3(.027, .034, .025)), .010); return sdf.smax(f, -sdf.ellipsoid(Q, B3(0, .112, -.018), B3(.012, .020, .017)), .006)
    m = weichform(kf, (-.13, -.16, -.10), (.13, .13, .17), .0085, 3600, 'atlas', '#ffffff', 'knochen', pc=.5, q=.14); m.C = m.C * misch(c[0], c[1], np.clip(np.linalg.norm(m.P * [1, .8, 1] - [0, -.02, .03], axis=1) / .105 - .35, 0, 1)); m = gl(m, .35)
    m = m + gl(summe(quader(.013, .012, .022, 'knochen', .003, c=c[1]).t(sin(u) * .042, .058 + cos(u) * .040, -.086) for u in np.linspace(-.85, .85, nq(7, 6, 4))), .4)
    if auge_: m = m + summe(kugel(.013, 9, 'weiss', auge_).stoff('leucht').t(q * .040, .082, .032) for q in (1, -1))
    if kiefer:
        w = np.linspace(-1.35, 1.35, 9); m = m + gl(rohr(np.stack([sin(w) * .066, .010 + cos(w) * .080, -.120 + 0 * w + .05 * (np.abs(w) / 1.35) ** 4], 1), .017, 7, 'knochen', c[1]) + summe(quader(.012, .011, .018, 'knochen', .003, c=c[1]).t(sin(u) * .044, .052 + cos(u) * .036, -.103) for u in np.linspace(-.8, .8, nq(6, 5, 3))), .35)
    return m.s_(s, s, s)


def wolke(r=.2, n=9, c='#ffffff', seed=1, flach=.7, unten='#a8b8d8', stoff='samt'):
    """Bauschige Wolke um den Ursprung."""
    z = np.random.default_rng(seed); K = [(B3(0, 0, 0), .60)] + [(B3(cos(w := i * 2.4) * z.uniform(.5, .85), sin(w) * z.uniform(.5, 1.0), z.uniform(-.10, .38)), z.uniform(.30, .48)) for i in range(n)]
    def kf(P): f = sdf.sphere(P, K[0][0] * r, K[0][1] * r); return __import__('functools').reduce(lambda u, q: sdf.smin(u, sdf.sphere(P, q[0] * r, q[1] * r), r * .10), K[1:], f)
    e = 1.5 * r; m = weichform(kf, (-e, -e, -e * .7), (e, e, e), r * .075, 2600, 'atlas', '#ffffff', stoff, pc=.42, q=.13); m.C = m.C * misch(unten, c, np.clip(m.P[:, 2] / r * .7 + .55, 0, 1)); return gl(m.s_(1, 1, flach), .05)


def kuerbis(r=.2, c=('#8a3204', '#ff9020'), gesicht=True, n=10):
    """Kürbis um den Ursprung (Gesicht nach +y, Stiel nach +z)."""
    m = dreh([(0, -.72), (.30, -.76), (.72, -.58), (.98, -.10), (.96, .22), (.70, .58), (.34, .70), (.10, .58), (0, .56)], nq(60, 40, 22) / S.q, 'lack', '#ffffff', mod=lambda w, y: 1 - .11 * np.abs(cos(n / 2 * w)) ** 6).s_(r, r, r); w = np.arctan2(m.P[:, 2], m.P[:, 0]); m.C = m.C * misch(c[0], c[1], 1 - .75 * np.abs(cos(n / 2 * w)) ** 5); m = gl(m.r(90, 0, 0), .4) + gl(dorn(kurve([(0, 0, .56 * r), (.02 * r, 0, .80 * r), (.16 * r, 0, 1.0 * r)]), .13 * r, .08 * r, 7, 'rinde', ('#5a6a2a', '#8a9a40'), 2), .1)
    if gesicht:
        def fl(U): U = np.array(U, float) * r; y = np.sqrt(np.maximum(0, (1.0 * r) ** 2 - U[:, 0] ** 2 * 1.0 - (U[:, 1] * 1.05) ** 2)); P = np.stack([U[:, 0], y * 1.005 + .004, U[:, 1]], 1); c_ = P.mean(0) + B3(0, .02 * r, 0); Q = np.vstack([P, c_]); k = len(P); F = np.array([(i, (i + 1) % k, k) for i in range(k)]); N = np.tile([0., 1, 0], (k + 1, 1)); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]])[:, 1]; F = F if fn.sum() > 0 else F[:, ::-1]; q = M(Q, N, uv('weiss', Q[:, 0], Q[:, 2]), None, None, F).f('#ffb020', 0); q.C[-1] = lin('#fff0a0'); return q.stoff('leucht')
        m = m + fl([(-.50, .08), (-.16, .10), (-.30, .42)]) + fl([(.16, .10), (.50, .08), (.30, .42)]) + fl([(-.08, -.08), (.08, -.08), (0, .06)]) + summe(fl(q) for q in ([(-.62, -.14), (-.36, -.30), (-.40, -.52)], [(-.36, -.30), (-.12, -.36), (-.20, -.58), (-.40, -.52)], [(-.12, -.36), (.12, -.36), (.08, -.54), (-.08, -.54)], [(.12, -.36), (.36, -.30), (.40, -.52), (.20, -.58)], [(.36, -.30), (.62, -.14), (.40, -.52)]))
    return m


def gliederkette(A, B, r=.030, c=SI, d=.009, n=None, durch=0.0):
    """Kette aus Gliedern von A nach B."""
    A, B = np.asarray(A, float), np.asarray(B, float); l = np.linalg.norm(B - A); n = n or max(2, int(l / (r * 2.3))); D = (B - A) / l; X = norm(np.cross(D, [.31, .9, .2])); Y = np.cross(D, X); m = M(); w = np.linspace(0, TAU, nq(12, 9, 6) + 1)[:-1]
    for i in range(n): t = (i + .5) / n; o = A + (B - A) * t + B3(0, 0, -durch * 4 * t * (1 - t)); E = X if i % 2 else Y; m = m + me(rohr(o + D * (sin(w) * l / n * .72)[:, None] + E * (cos(w) * r * .72)[:, None], d, nq(6, 5, 3) / S.q, 'metall', c, geschlossen=True), c)
    return m


def pilz(p, d, s=1.0, hut=('#c01c14', '#ff5030'), stiel_='#f4e8d0', punkte='#fff4e0', leucht=False, seed=1, spitz=.5):
    """Pilz mit gewölbtem Hut; d = Wuchsrichtung."""
    h = .16 * s; r = .10 * s; m = gl(dreh([(.030 * s, 0), (.024 * s, h * .5), (.020 * s, h)], nq(12, 9, 5) / S.q, 'samt', stiel_), 0); H = dreh(spline([(0, h * (1.25 + spitz)), (r * .55, h * (1.12 + spitz * .8)), (r * .95, h * (1.0 + spitz * .25)), (r, h * .92), (r * .86, h * .90), (.02 * s, h * 1.02)][::-1], nq(3, 2, 1)), nq(24, 16, 9) / S.q, 'lack', '#ffffff'); H.C = H.C * misch(hut[0], hut[1], np.clip((H.P[:, 1] / h - .95) / (.3 + spitz), 0, 1)); m = m + (H.stoff('leucht') if leucht else gl(H, .45)); g = np.random.default_rng(seed)
    if punkte: m = m + summe(kugel(g.uniform(.10, .19) * r, 7, 'samt', punkte).s_(1, .5, 1).t(cos(w) * r * q, h * (1 + spitz * (1 - q ** 2) * 1.02 + .22 * (1 - q)), sin(w) * r * q) for i, q in enumerate(np.linspace(.15, .80, nq(8, 7, 4))) for w in [i * 2.4])
    return setz(m, p, d)


def stern(r, c=('#ffb020', '#fff8c0'), n=5, d=.16, leucht=True):
    """Plastischer Stern in der Ebene x/z (Blick nach ±y)."""
    a_ = np.arange(2 * n) * pi / n + pi / 2; R = np.where(np.arange(2 * n) % 2 == 0, r, r * .46); P = np.stack([cos(a_) * R, 0 * a_, sin(a_) * R], 1); T = [(P[i], P[(i + 1) % (2 * n)], B3(0, q * r * d, 0)) for i in range(2 * n) for q in (1, -1)]; T = np.array(T); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s = np.sign(fn[:, 1]) * np.sign(T[:, 2, 1]) < 0; T[s] = T[s][:, ::-1]; fn[s] *= -1; fn = norm(fn); Q = T.reshape(-1, 3); m = M(Q, np.repeat(fn, 3, 0), uv('weiss', Q[:, 0], Q[:, 2]), None, None, np.arange(len(Q)).reshape(-1, 3)); m.C = misch(c[0], c[1], np.clip(np.abs(Q[:, 1]) / (r * d), 0, 1)) * np.repeat(.8 + .35 * np.clip(fn[:, 0] * .5 + fn[:, 2] * .7, -.5, 1), 3)[:, None]; m.G = np.full(len(Q), 0.0); return m.stoff('leucht') if leucht else gl(m, .9)


def kugelstern(p, r, c, sch=2.6): return ort(facetten([(0, -r, 0), (r * .8, -r * .55, 0), (r, 0, 1), (r * .8, r * .55, 2), (0, r, 2)], 8, c, '#ffffff', seed=3), p) + schein(p, r * sch, c, Y_) + schein(p, r * sch, c, X_)


def strang(a, name, P, eltern='Stab', amp=(8, 14), hz=(2, 6), quer=X_, lenk=(0, 0), lag=.16, z=.5, seit=.7, streck=0.0, ph=0.0):
    """Kette, die wie ein Tentakel schlängelt."""
    return a.kette(name, P, eltern, fn=lambda j: dict(extra={'Idle': lambda t, j=j: dict(r=[(quer, amp[0] * (.5 + .4 * j) * sin(TAU * (t * hz[0] - j * lag + ph))), (Z_ if abs(quer[2]) < .5 else X_, amp[0] * seit * (.5 + .4 * j) * sin(TAU * (t * (hz[0] + 1) - j * lag + ph * 1.7)))]), 'Ladung': lambda t, j=j: dict(r=[(quer, streck + amp[1] * (.4 + .3 * j) * sin(TAU * (t * hz[1] - j * lag + ph))), (Z_ if abs(quer[2]) < .5 else X_, amp[1] * seit * (.4 + .3 * j) * sin(TAU * (t * (hz[1] - 1) - j * lag + ph)))]), 'Wirken': lambda t, j=j: dict(r=[(quer, 26 * sin(TAU * (t * 1.5 - j * lag)) * (1 - t))])}, lenk=dict(k=(Z_, lenk[0]), s=(X_, lenk[1]), z=z) if lenk[0] or lenk[1] else None))


def fledermaus(a, name, p, w, eltern, gr=1.0, c=('#6a48a0', '#b07af0')):
    """Kleine Fledermaus mit zwei schlagenden Flügeln, fliegt in Richtung der Tangente."""
    t = A3(-np.sin(w), 0, np.cos(w)); o = UP; r = ri(w); k = a.kn(name, p, eltern, ruhe=dict(t=[((0, .016, 0), 2, w)])); a.teil(gl(setz(kugel(.013 * gr, 10, 'samt', c[0]).s_(.9, 1.5, .9), p, t) + setz(kugel(.0095 * gr, 9, 'samt', c[0]), p + t * .020 * gr, t) + sum(setz(dorn([(0, 0, 0), (0, .012 * gr, 0)], .0045 * gr, .0005, 5, 'samt', c, 1, rille=0), p + t * .022 * gr + r * q * .006 * gr + o * .004, o + r * q * .4) for q in (1, -1)), .2) + sum(kugel(.0026 * gr, 6, 'weiss', '#ff80ff').stoff('leucht').t(*(p + t * .030 * gr + r * q * .005 * gr + o * .003 * gr)) for q in (1, -1)), k)
    for q in (1, -1):
        kf = a.kn(name + ('r' if q > 0 else 'l'), p + r * q * .008 * gr, k, ruhe=dict(r=[(t, q * 42, 10, 0)])); L = [(0, .010), (.022, .026), (.050, .022), (.044, .004), (.034, -.012), (.026, -.004), (.018, -.018), (.010, -.006), (0, -.012)]; P = np.array([p + r * q * (.006 + x) * gr + t * y * gr for x, y in L]); m_ = P.mean(0) + o * .004; Q = np.vstack([P, m_]); n = len(P); F = np.array([(i, (i + 1) % n, n) for i in range(n)]); N = np.tile(o, (n + 1, 1)); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]) @ o; F = F if fn.sum() > 0 else F[:, ::-1]; m = M(Q, N, uv('samt', Q[:, 0], Q[:, 2]), None, None, F).f(c[1], .2); a.teil(beidseits(m, .001), kf)



def streifenrohr(P, r, farben, drall=7.5, n=(14, 12, 8), stoff='lack', g=.5, grad=24, ph=0.0):
    """Rohr mit scharf begrenzten, schraubenförmigen Streifen (Zuckerstange). farben: Farbe je Segment, reihum; drall: Grad im Bogenmaß je Einheit."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]; m = max(len(P) // 2, int(abs(drall) * L / np.radians(je(voll=grad * .8, pc=grad, q=grad * 1.75)))) + 1; ss = np.linspace(0, L, m); C = np.stack([np.interp(ss, s, P[:, j]) for j in range(3)], 1); T = norm(np.gradient(C, axis=0)); X = np.zeros_like(C); x = norm(np.cross(T[0], [.31, .2, .93]))
    for i in range(m): x = norm(x - T[i] * (x @ T[i])); X[i] = x
    Y = np.cross(T, X); n = nq(*n); rr = np.array([r(t) for t in ss / L]) if callable(r) else np.full(m, r); Q = []; N = []; F = []; K = []; U = []
    for j in range(n):
        o = j * 2 * m
        for e in (0, 1): w = (j + e) * TAU / n + ph + ss * drall; d = X * cos(w)[:, None] + Y * sin(w)[:, None]; Q.append(C + d * rr[:, None]); N.append(d); U.append(np.stack([ss, np.full(m, (j + e) * TAU / n * float(np.mean(rr)))], 1)); K.append(np.tile(lin(farben[j % len(farben)]), (m, 1)))
        i = np.arange(m - 1); F.append(np.concatenate([np.stack([o + i, o + i + 1, o + m + i], 1), np.stack([o + i + 1, o + m + i + 1, o + m + i], 1)]))
    Q, N, U, F, K = map(np.concatenate, (Q, N, U, F, K)); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = np.where((fn * N[F[:, 0]]).sum(1)[:, None] < 0, F[:, ::-1], F); m_ = M(Q, N, uv(stoff, U[:, 0], U[:, 1]), None, None, F); m_.C = K; return gl(m_, g)


def flosse(A, D, l, b, c, quer=X_, strahlen=9, wel=.05, spitz=.6, g=.35, gabel=0.0, n=(12, 8, 5), stoff='bluete', dick=0):
    """Weiche Flosse: Ansatz A, Richtung D, Länge l, Breite b (Ansatz bis Saum) in Richtung quer."""
    A = np.asarray(A, float); D = norm(np.asarray(D, float)); Q = norm(np.asarray(quer, float)); Q = norm(Q - D * (Q @ D)); O = np.cross(D, Q); b0, b1 = b if isinstance(b, tuple) else (b * .3, b)
    def fn(u, v): e = 1 - gabel * (1 - np.abs(2 * u - 1)) ** 1.2 + (1 - gabel) * 0; h = 1 - (1 - spitz) * np.abs(2 * u - 1) ** 2 * (gabel <= 0); x = (u - .5) * (b0 + (b1 - b0) * v ** .8); return A + D * (l * v * e * h)[..., None] + Q * x[..., None] + O * (wel * v * sin(v * 5 + u * 6) + .012 * v * cos(u * strahlen * TAU))[..., None]
    return gl(flaeche(fn, nq(*n) / S.q * 1.2, nq(*n) / S.q, stoff, '#ffffff', dick=dick, col=lambda u, v: misch(c[0], c[1], np.clip(v.ravel() ** 1.3 * .85 + .15 * cos(u.ravel() * strahlen * TAU), 0, 1)).reshape(*u.shape, 3)), g)
