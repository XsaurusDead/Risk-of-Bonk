"""Tiergesichter (Fuchs, Rabe, Schakal): Schnauze oder Schnabel mit eigenem Unterkiefer, Mundraum, Zunge und Zähnen,
eingelassene Mandelaugen wie bei den Menschen, gerichtetes Fell (Farbe und Relief), echte Fellbüschel und einzelne Federn.
Knochen: Kiefer öffnet das Maul, Winkel1/Winkel-1 ziehen die Mundwinkel, Braue±1, Auge±1, Lid±1, Ohr±1."""
from antlitz import *
from antlitz import _farbe, _mandel, _lid_ort
from haar import haargruppe, feine
MUND = '#8e2c3a'


def kopfgrund(w, mitte, F, art, fest=13000, vox=.0046, k=1.0):
    n0 = w.P['Head']; C0 = n0 + V3(*mitte) * k; H = lambda x, y, z, *r: (C0[0] + x * k, C0[1] + y * k, C0[2] + z * k, *[q * k for q in r]); w.H, w.kk, w.C0, w.hautf = H, k, C0, F
    for s in (1, -1): w.knochen(f'Braue{s}', 'Head', H(s * .085, .100, .170))
    w.knochen('Kiefer', 'Head', H(0, -.060, .045)); g = w.g('gesicht', art, anteil=1.6, vox=vox * k, k=.03, mass=.55, amp=.4, saum=.3); g.fest = fest; g.fein_teil = True; g.fein = strichfell(w); return g


def strichfell(w, dicht=62, lang=7.0, hub=.0011):
    """Fell oder Flaum, das von der Nase nach hinten gestrichen ist."""
    def f(P, g):
        q = (P - w.C0 - V3(0, -.02, 0) * w.kk) / w.kk; phi = np.arctan2(q[:, 0], q[:, 1]); th = np.arccos(np.clip(q[:, 2] / np.linalg.norm(q, axis=1), -1, 1)); wl = S3.nz(P, 14, 3, 2) * .10; o = lambda d, l, s, n: S3.nz(np.stack([np.cos(phi + wl) * d, np.sin(phi + wl) * d, th * l], 1), 1.0, s, n)
        v = .55 * o(dicht * .45, lang * .8, 3, 2) + .45 * o(dicht * 1.25, lang * 1.6, 7, 2); return hub * v * w.kk, (1 + .20 * v + .05 * S3.nz(P, 9, 5, 2))[:, None]
    return f


def lidpaar(w, g, F, ax, ay, az, r, dr=14, schraeg=7, offen=1.0, tief=.028):
    """Augenhöhlen, Lidwulst und Mandelöffnung in die Haut (nach der Schnauze aufrufen)."""
    H, k = w.H, w.kk; w.lidmass = lm = dict(ax=ax, ay=ay, az=az, r=r, dr=dr, offen=offen, schraeg=schraeg)
    for s in (1, -1): g.ei('Head', H(s * ax * 1.10, ay + .008, az + .108), (r * 1.05 * k, r * .72 * k, .044 * k), F, (0, s * 18, 0), tief * k, 1)
    for s in (1, -1): g.ei('Head', H(s * ax, ay, az), (r * 1.150 * k, r * 1.125 * k, r * 1.150 * k), F, None, .013 * k)
    for s in (1, -1): g.kette('Head', [H(*p, r_) for p, r_ in _mandel(s, lm)], F, k=.0045 * k, op=1)
    return lm


def lidfarbe(C, q, lm, rand='#1c0c10', strich=.0062, fluegel=True, innen='#c86a60'):
    """Dunkler Lidstrich mit ausgezogenem Außenwinkel, feuchte Unterlidkante."""
    for s in (1, -1):
        d, e = _lid_ort(q, s, lm); nah = maske(np.linalg.norm(q - [s * lm['ax'], lm['ay'], lm['az']], axis=1), lm['r'] * 1.55, lm['r'] * 1.35) * maske(q[:, 2], .04, .10)
        aus = s * q[:, 0] - lm['ax']; b = strich * (1 + .5 * maske(aus, .02, .05) + .35 * maske(e, 0, 14)); C = misch(C, rand, .92 * maske(d, b, b * .55) * nah)
        if fluegel: C = misch(C, rand, .9 * maske(np.abs(q[:, 1] - lm['ay'] - .010 - .34 * (aus - lm['r'] * .95)), .0011 + .0044 * (1 - np.clip((aus - lm['r'] * .9) / .040, 0, 1)), .0007)   # muss breiter als .0007 bleiben, sonst kehrt sich die Maske um
                * maske(aus, lm['r'] * .82, lm['r'] * .92) * maske(aus, lm['r'] * 1.58, lm['r'] * 1.45) * maske(q[:, 2], .02, .06))
        C = misch(C, innen, .7 * maske(d, .0016, .0004) * maske(-e, 0, 7) * nah); C = misch(C, '#2c0f12', .9 * maske(d, -.0016, -.0050) * nah)
    return C


def _strang(q, L, breit=1.0):
    """Abstand zu einer Kette aus Kugeln (x, y, z, r); breit: Querschnitt in x gestreckt."""
    d = np.full(len(q), 9.0); q = q / np.array([breit, 1, 1])
    for a, b in zip(L[:-1], L[1:]): p, v = V3(*a[:3]), V3(*b[:3]) - V3(*a[:3]); t = np.clip((q - p) @ v / (v @ v), 0, 1); d = np.minimum(d, np.linalg.norm(q - p - np.outer(t, v), axis=1) - a[3] - (b[3] - a[3]) * t)
    return d


def winkelzug(w, g, ecke, weit=(.036, .030, .045)):
    """Mundwinkelknochen in die Haut einhängen."""
    k, C0 = w.kk, w.C0
    for s in (1, -1): w.knochen(f'Winkel{s}', 'Head', w.H(s * ecke[0], ecke[1], ecke[2]))
    def wfn(P, W, kn):
        q = (P - C0) / k; W = W / W.sum(1, keepdims=True); D = np.stack([.85 * np.exp(-(((q - [s * ecke[0], ecke[1], ecke[2]]) / weit) ** 2).sum(1)) for s in (1, -1)], 1); return np.concatenate([W * (1 - np.minimum(D.sum(1, keepdims=True), 1)), D], 1), list(kn) + ['Winkel1', 'Winkel-1']
    g.wfn = wfn


def kiefer(w, J, F, art, fest=1900, stoff=None, glatt=False, spalt=.0024, zunge=True, breit=1.0):
    """Unterkiefer als eigener Körper: untere Hälfte des Strangs J, oben Mundboden mit Zunge. J von hinten nach vorn."""
    H, k = w.H, w.kk; u = w.g('kiefer', art, vox=.0040 * k, k=.012 * k, mass=.55, amp=.3, saum=.12); u.fest = fest; u.fein_teil = True
    if not glatt: u.fein = strichfell(w)
    a, b = V3(*J[0][:3]), V3(*J[-1][:3]); steig = np.degrees(np.arctan2(b[1] - a[1], b[2] - a[2])); h = V3(0, np.cos(np.radians(steig)), -np.sin(np.radians(steig)))
    u.kette('Kiefer', [H(*q) for q in J], F, k=.012 * k, sx=breit)
    if not glatt: u.kette('Kiefer', [H(*(V3(*q[:3]) - h * t), q[3] + .0014) for q, t in zip([J[0], J[1], [(x + y) / 2 for x, y in zip(J[1], J[2])]], (.0062, .0058, .0012))], F, k=.006 * k, sx=breit)   # Kinn: steht unten über die Schnittkante der Kehle
    m = (a + b) / 2 + h * (.10 + .0035); u.quader('Kiefer', H(*m)[:3], (.2 * k, .10 * k, .3 * k), .001, MUND, (-steig, 0, 0), .003 * k, 1)
    def boden(P, C, N, g): q = (P - w.C0) / k; o = (q - a) @ h; return misch(C, MUND, maske(N @ h, .55, .85) * maske(o, -.006, -.001))
    u.malen.append(boden); w.kieferlage = (a, b, h, steig)
    if zunge: L = np.linalg.norm(b - a); r = J[-1][3]; w.teil(kugelteil((0, 0, 0), (r * 1.05 * breit ** .5 * k, .0062 * k, L * .40 * k), '#e2727c', 16, 'weiss').r(-steig, 0, 0).t(*H(*(a * .42 + b * .58 + h * .0040))[:3]), 'Kiefer', lambda P, N, C: C * (1 - .32 * maske(np.abs(P[:, 0] - w.C0[0]) / k, .0030, .0004) + .06 * S3.nz(P, 70, 3, 2))[:, None]); w.teile[-1]['gesicht'] = True
    return u


def zahn(w, kn, p, d, l, r, c='#fff8ec'):
    H = w.H; p, d = V3(*p), norm(V3(*d)); w.teil(rohr([H(*(p + d * l * t))[:3] for t in (0, .3, .6, .85, 1)], lambda t: r * w.kk * (1 - t ** 1.6 * .93), 8 / S.q, 'weiss', c), kn); w.teile[-1]['gesicht'] = True


def schnauze(w, g, F, FH, M_, POL, J, ecke, lippe='#2a1414', breit=1.0):
    """Oberschnauze M_ (Strang), Lefzenpolster POL (x, y, z, rx, ry, rz), Fuge für den Unterkiefer J, Mundwinkel ecke. Die Lippenlinie kommt nach g.fertig() mit lefzen()."""
    H, k = w.H, w.kk; g.kette('Head', [H(*q) for q in M_], F, k=.045 * k, sy=.92)
    for s in (1, -1): g.ei('Head', H(s * POL[0], POL[1], POL[2]), tuple(x * k for x in POL[3:]), FH, (0, s * 10, 0), .016 * k)
    a, b = V3(*J[0][:3]), V3(*J[1][:3]); g.kette('Kiefer', [H(*(a + (b - a) * u + V3(0, -.0030 - .0050 * (1 - u), 0)), J[0][3] + (J[1][3] - J[0][3]) * u + .0060 * (1 - u)) for u in (-.55, .1, .55, 1.0)], FH, k=.020 * k, sx=1 + (breit - 1) * .7)   # Kehle: umschließt den Kieferansatz und geht mit
    fuge = [(x, y, z, r + .0024) for x, y, z, r in J]; g.kette('Head', [H(*q) for q in fuge], MUND, k=.006 * k, op=1, sx=breit)
    for s in (1, -1): g.kette('Head', [H(s * (r * breit + .0030), y + .0125, z, .0082) for x, y, z, r in [[J[0][i] + (J[1][i] - J[0][i]) * t for i in range(4)] for t in (.35, .7, 1.0)]] + [H(s * (POL[0] + POL[3] * .55), J[1][1] + .016, POL[2] - .018, .0078)], FH, k=.009 * k)   # Lefze: hängt seitlich über den Unterkiefer bis zum Mundwinkel
    winkelzug(w, g, ecke); ax = [V3(*q[:3]) for q in J]
    def malen(P, C, N, g_):
        q = (P - w.C0) / k; d = _strang(q, fuge, breit); mi = np.stack([np.interp(q[:, 2], [a_[2] for a_ in ax], [a_[e_] for a_ in ax]) for e_ in range(3)], 1); innen = maske(((mi - q) * N).sum(1), -.004, .006) * maske(d, .0032, .0016)
        C = misch(C, lippe, .90 * maske(d, .0105, .0040) * maske(q[:, 1], J[0][1] + .006, J[0][1] + .012) * maske(q[:, 2], ecke[2] - .01, ecke[2] + .03) * (1 - innen)); C = misch(C, MUND, innen); return misch(C, '#2a0810', .85 * innen * maske(J[1][2] - q[:, 2], .0, .06))
    return malen


def lefzen(w, g, L, rinne, ecke, c='#1c0c10', r=.0030):
    """Dunkle Lippenlinie von der Nase über die Lefzen bis zum Mundwinkel; liegt auf der Haut und zieht mit dem Lächeln."""
    k, C0 = w.kk, w.C0; weit = (.036, .030, .045)
    def kn(P): q = (P - C0) / k; D = {f'Winkel{s}': .85 * np.exp(-(((q - [s * ecke[0], ecke[1], ecke[2]]) / weit) ** 2).sum(1)) for s in (1, -1)}; return {'Head': 1 - D['Winkel1'] - D['Winkel-1'], **D}
    def strich(P, dick):
        from haar import glattbahn
        P = spline(a3(P), 5); n = len(P); Q, N = g.drauf(np.array([w.H(*p)[:3] for p in P]), .0025, 14); Q, N = g.drauf(glattbahn(Q, 1.5), .0025, 6); Q = glattbahn(Q, .8) + norm(glattbahn(N, 1.3)) * .12 * r * k; w.teil(rohr(Q, lambda t: dick(np.asarray(t)) * k, 8 / S.q, 'weiss', c), kn, lambda P, N, C: C * (1 + .8 * maske(N[:, 1], .2, .9))[:, None]); w.teile[-1]['gesicht'] = True
    strich([(-x, y, z) for x, y, z in L[:0:-1]] + list(L), lambda t: r * (1 - .72 * np.abs(2 * t - 1) ** 2.2)); strich(rinne, lambda t: r * (.62 + .38 * t))


def nase(w, p, gr, c='#1e1216'):
    """Feuchte Tiernase mit Nasenlöchern und Glanz."""
    H, k = w.H, w.kk; x, y, z = p; n = w.g('nase', 'leder', vox=.0030 * k, k=.006 * k, mass=.35, amp=.35, saum=.1); n.fest = 1100; n.fein_teil = True; e = lambda q, r, **o: n.ei('Head', H(*q), tuple(v * gr * k for v in r), c, **o)
    e((x, y, z), (.0310, .0195, .0230)); e((x, y - .0135 * gr, z + .001), (.0165, .0150, .0190), k=.008); [e((s * .0175 * gr, y + .002 * gr, z + .004), (.0160, .0150, .0175), k=.006) for s in (1, -1)]
    for s in (1, -1): n.kette('Head', [H(s * .0110 * gr, y - .0030 * gr, z + .0235 * gr, .0046 * gr), H(s * .0195 * gr, y + .0015 * gr, z + .0215 * gr, .0052 * gr), H(s * .0300 * gr, y - .0035 * gr, z + .0130 * gr, .0022 * gr)], '#050304', k=.003 * k, op=1)
    n.kette('Head', [H(0, y - .008 * gr, z + .026 * gr, .0016), H(0, y - .030 * gr, z + .018 * gr, .0020)], '#0a0608', k=.004 * k, op=1)
    def glanz(P, C, N, g): q = (P - w.C0) / k; return np.clip(C + (.34 * maske(np.hypot((q[:, 0] + .006 * gr) / (.016 * gr), (q[:, 1] - y - .0115 * gr) / (.0050 * gr)), 1, .1) * maske(N[:, 1], .1, .6))[:, None], 0, 1)
    n.malen.append(glanz); return n


def barthaare(w, L, c='#fff8ec', r=.0013):
    for s in (1, -1):
        for a, b, d in L: w.teil(rohr(spline(a3([w.H(s * x, y, z)[:3] for x, y, z in (a, b, d)]), 6), lambda t: r * w.kk * (1.02 - t), 5 / S.q, 'halm', c), 'Head'); w.teile[-1]['gesicht'] = True


def schopf(w, g, hg, kn, fuss, ricok, l, r, c, zahl=4, faecher=.42, **o):
    """Mehrere schlanke Strähnen, die aus einer Wurzel auffächern; die mittlere ist die längste."""
    d = norm(V3(*ricok)); q = norm(np.cross(d, V3(0, 0, 1)) + 1e-6); z = np.cross(q, d); rg = hg.rng
    for j in range(zahl): u = (j - (zahl - 1) / 2) / max(1, (zahl - 1) / 2); bueschel(w, g, hg, kn, V3(*fuss) + q * u * r * .75, d + q * u * faecher + z * rg.uniform(-.12, .12), l * (1 - .26 * abs(u)) * rg.uniform(.92, 1.08), r * (.62 - .10 * abs(u)), c if j % 2 else _farbe(c, .93), **o)


def bueschel(w, g, hg, kn, fuss, ricok, l, r, c, flach=.55, fall=(0, -.25, 0), seite=None, heb=.35, **o):
    """Ein Fellbüschel auf der Haut: liegt erst an und hebt sich dann in die Richtung ricok."""
    p = a3(w.H(*fuss)[:3])[None]; p, n = (v[0] for v in g.drauf(p, .004, 10)); d = norm(V3(*ricok)); t = norm(d - n * (d @ n) + 1e-9); l, r = l * w.kk, r * w.kk; f = V3(*fall) * l; s = tuple(np.cross(n, t)) if seite is None else seite
    L = [(*(p - t * l * .12 - n * r * .5), r * .5), (*(p + t * l * .22 + n * r * flach * .35), r), (*(p + (t * (1 - heb) + d * heb) * l * .60 + n * r * .3 + f * .35), r * .80), (*(p + (t * (1 - heb) + d * heb) * l + f), .0006)]; hg.locke(kn, L, c, flach=flach, seite=s, **o); return L


def ohrpaar(w, g, fuss, spitze, r, c, innen, dunkel, flaum, fed=(330, 15, 0), vorn=.12):
    """Große Ohren mit tiefer Muschel, dunkler Spitze und Flaum am inneren Rand; je ein federnder Knochen."""
    H, k = w.H, w.kk; hg = haargruppe(w, 'pelz')
    for s in (1, -1):
        a, b = a3(H(s * fuss[0], *fuss[1:])[:3]), a3(H(s * spitze[0], *spitze[1:])[:3]); kn = w.knochen(f'Ohr{s}', 'Head', a, fed); w.spitze[kn] = b - a; ax = b - a; v = norm(V3(s * vorn, 0, 1)); t = norm(np.cross(ax, v)); o = norm(np.cross(t, ax)); o = o if o @ v > 0 else -o; R = r * k; q = lambda u, h=0.0, b_=0.0: a + ax * u + o * R * h + t * R * b_
        g.kette(kn, [(*q(-.10), R * .92), (*q(.24, .02), R * 1.0), (*q(.55, .04), R * .74), (*q(.82, .02), R * .36), (*q(1.0), .006 * k)], c, k=.022 * k, sx=1.0, sy=.46, seite=tuple(t)); g.kette(kn, [(*q(.08, .46), R * .56), (*q(.30, .50), R * .70), (*q(.56, .42), R * .50), (*q(.84, .24), .010 * k)], innen, k=.008 * k, sx=1.0, sy=.52, seite=tuple(t), op=1); g.farbe[-1] = lin(innen); l2 = ax @ ax
        def mal(P, C, N, g_, a=a, ax=ax, t=t, o=o, l2=l2):
            p = P - a; y = p @ ax / l2; p = p - np.outer(y, ax); q_ = p @ t; h = p @ o; nah = maske(np.linalg.norm(p, axis=1), R * 1.6, R * 1.4) * maske(y, .02, .12); br = R * np.interp(y, (0, .3, .56, .84, 1), (.56, .70, .50, .10, .0)); m = maske(np.abs(q_), br, br * .86 - 1e-4) * maske(N @ o, .05, .30) * nah; C = misch(C, dunkel, .94 * maske(y + .05 * S3.nz(P, 24, 4, 2), .66, .80) * nah * (1 - m)); C = misch(C, innen, m); return C * (1 - .30 * m * maske(y, .5, .1))[:, None]
        g.malen.append(mal)
        for j in range(16):   # Flaum am inneren Rand und am Fuß der Muschel
            i = j % 8; u = .05 + .050 * i; sd = 1 if j < 8 else -1; p = q(u, .16, sd * (.66 - .035 * i)); d = norm(norm(ax) * (.95 + .12 * (i % 3)) + t * (-sd) * (.62 - .07 * i) + o * (.22 + .10 * (i % 2))); l = (.105 - .008 * i) * R / .092; hg.locke(kn, [(*p, R * .035), (*(p + d * l * .30 + o * R * .05), R * .068), (*(p + d * l * .68 + o * R * .05 + norm(ax) * l * .05), R * .045), (*(p + d * l * .95 + norm(ax) * l * .16), .0004)], flaum if i % 3 else _farbe(flaum, .92), flach=.55, seite=tuple(t), n=7, m=4, wurzel=.88)


# ------------------------------------------------------------------ Fuchs
def fuchs(w, F='#ec6a1c', FH='#fff2dc', FD='#4a2018', iris='#f0a81c', ohren=1.0, haube=True, braue=None):
    g = kopfgrund(w, (0, .235, .010), F, 'fell'); H, k = w.H, w.kk; E = lambda q, r, c, **o: g.ei('Head', H(*q), r, c, **o)
    E((0, .038, -.020), (.238, .216, .218), F, k=.05); E((0, -.035, .040), (.205, .140, .165), F, k=.05)
    for s in (1, -1): g.kette('Head', [H(s * .110, -.060, .085, .078), H(s * .190, -.078, .020, .056), H(s * .236, -.096, -.018, .026)], F, k=.04)
    J = [(0, -.0850, .095, .0350), (0, -.0820, .180, .0305), (0, -.0770, .249, .0195)]; ecke = (.104, -.036, .150)
    lp = schnauze(w, g, F, FH, [(0, .004, .140, .086), (0, -.022, .215, .056), (0, -.030, .284, .0315)], (.0265, -.058, .246, .0345, .0270, .0440), J, ecke, breit=1.42)
    lm = lidpaar(w, g, F, .097, .020, .147, .0605, 14, 5); ohrpaar(w, g, (.142, .160, -.020), (.142 + .083 * ohren, .160 + .310 * ohren, -.040), .094, F, '#8a3a34', FD, FH); g.fertig(); lefzen(w, g, [(0, -.0640, .306), (.0105, -.0760, .292), (.0265, -.0840, .272), (.0440, -.0800, .245), (.0590, -.0735, .215), (.0750, -.0625, .188), (.0920, -.0480, .165), (.1060, -.0290, .146)], [(0, -.034, .314), (0, -.048, .312), (0, -.0640, .306)], ecke)
    u = kiefer(w, J, FH, 'fell', breit=1.42); u.fertig(); nase(w, (0, -.0165, .304), 1.0); [zahn(w, 'Head', (s * .0165, -.050, .257), (s * .05, -1, .06), .021, .0036) for s in (1, -1)]; [zahn(w, 'Kiefer', (s * .0130, -.074, .250), (0, 1, .1), .010, .0028) for s in (1, -1)]
    augen(w, H, k, .097, .020, .147, .0605, iris, _farbe(F, .86), 1.0, F, .5, False, schraeg=5.0, dreh_=14, rand='#1c0c10', haut_lider=True); brauen(w, g, H, k, braue or FD, 1.12, 17, .032, False)
    barthaare(w, [((.036, -.050, .268), (.120, -.040 - .012 * j, .262 - .008 * j), (.215, -.030 - .040 * j, .205 - .012 * j)) for j in range(3)])
    # Fellbüschel: Backenbart, Haarschopf
    hg = haargruppe(w, 'pelz')
    for s in (1, -1):
        for j, (y, z, l, r, ab, c) in enumerate(((-.010, .010, .080, .024, .05, F), (-.038, .022, .105, .028, -.10, F), (-.070, .032, .120, .030, -.30, FH), (-.100, .046, .110, .028, -.55, FH), (-.128, .064, .088, .024, -.80, FH), (-.146, .086, .064, .019, -1.05, FH))):
            for q in (0, 1): schopf(w, g, hg, 'Head', (s * (.215 - .010 * j + .016 * q), y - .012 * q, z + .030 * q - .012), (s * 1.0, ab - .12 * q, -.62 + .20 * q), l * (1.05 - .30 * q), r * (1.05 - .20 * q), c if (j + q) % 3 else _farbe(c, .94), 4 - q, n=8, m=5, wurzel=.90, spitze=1.08, heb=.50, fall=(0, -.20, 0), flach=.50)
    if haube:
        for j, (x, l, dx) in enumerate(((0, .105, .10), (.034, .092, .55), (-.032, .096, -.45), (.062, .070, .95), (-.060, .072, -.90), (.014, .072, .30), (-.018, .066, -.25))): schopf(w, g, hg, 'Head', (x, .235, .045 + .022 * (j > 4)), (dx, .60, .80), l * 1.12, .021 - .0015 * (j > 2), F if j % 3 else _farbe(F, 1.15), 3, .30, n=9, m=5, heb=.70, fall=(0, -.30, .16), spitze=1.25)
    def malen(P, C, N, g_):
        q = (P - w.C0) / k; x, y, z = q.T; a = np.abs(x); n = S3.nz(P, 16, 4, 3); n2 = S3.nz(P, 46, 8, 2); r = .012 * n + .009 * n2
        C = misch(C, F, maske(y, -.02, .02)); unten = maske(y + r - (.42 * np.clip(a - .060, 0, .2) - .046 - .10 * maske(a, .19, .24)), .004, -.016) * maske(z, -.06, .02); C = misch(C, FH, .97 * unten); C = misch(C, _farbe(F, 1.12), .35 * maske(a, .030, .010) * maske(z, .16, .22) * maske(y, -.03, -.01))
        C = misch(C, FD, .62 * maske(np.abs(a - .046 - .30 * np.clip(.0 - y, 0, .1)) + .3 * np.abs(r), .013, .003) * maske(y, -.048, -.034) * maske(y, .012, .0) * maske(z, .15, .18)); C = misch(C, FH, .92 * maske(a + r * .5, .024, .012) * maske(y, .075, .105) * maske(y, .235, .19) * maske(z, .02, .08))
        C = misch(C, _farbe(F, .72), .40 * maske(np.hypot((a - .100) / .085, (y - .030) / .064), 1.25, .7) * maske(z, .06, .12) * (1 - unten)); return lp(P, lidfarbe(C, q, lm), N, g_)
    g.malen.append(malen); w.fokus(H(0, -.01, .19)[:3], .26, 1.8); return g


# ------------------------------------------------------------------ Schakal
def schakal(w, F='#3c3450', F2='#6a5a74', iris='#40d8c8', ohr=1.0):
    p = w.p; g = kopfgrund(w, (0, .245, .000), F, 'fell'); H, k = w.H, w.kk; E = lambda q, r, c, **o: g.ei('Head', H(*q), r, c, **o); M_ = p['M']
    E((0, .035, -.015), (.198, .205, .205), F, k=.05); E((0, -.040, .040), (.160, .128, .158), F, k=.05); [E((s * .105, -.052, .075), (.062, .058, .072), F, k=.045) for s in (1, -1)]; g.kette(['Body', 'Head'], [(0, w.P['Head'][1] - .08, 0, .10), (0, w.P['Head'][1] + .06, 0, .11), (0, w.P['Head'][1] + .15, .0, .13)], F, k=.03)
    J = [(0, -.090, .095, .034), (0, -.0855, .220, .0325), (0, -.0820, .342, .0165)]; ecke = (.083, -.046, .150)
    lp = schnauze(w, g, F, F2, [(0, .004, .140, .078), (0, -.026, .255, .0500), (0, -.040, .372, .0300)], (.0225, -.063, .325, .0290, .0245, .0520), J, ecke, '#0e080e', breit=1.32)
    lm = lidpaar(w, g, F, .090, .020, .134, .0575, 14, 9); ohrpaar(w, g, (.100, .180, -.010), (.100 + .062 * ohr, .180 + .345 * ohr, -.034), .072, F, '#c88a5a', _farbe(F, .6), F2, vorn=.15); g.fertig(); lefzen(w, g, [(0, -.0700, .398), (.0090, -.0800, .384), (.0225, -.0880, .350), (.0350, -.0880, .305), (.0460, -.0850, .255), (.0600, -.0740, .205), (.0760, -.0580, .165), (.0880, -.0390, .143)], [(0, -.046, .403), (0, -.058, .402), (0, -.0700, .398)], ecke, '#0c0810', .0026)
    # Kinn in der Farbe der Kehle, nur die Spitze etwas dunkler
    u = kiefer(w, J, F, 'fell', breit=1.32); u.malen.insert(0, lambda P, C, N, g_: misch(C, F2, .62 - .22 * maske(((P - w.C0) / k)[:, 2], .325, .355))); u.fertig(); nase(w, (0, -.0290, .394), .92, '#120c12'); [zahn(w, 'Head', (s * .0140, -.060, .344), (s * .05, -1, .06), .019, .0034) for s in (1, -1)]; [zahn(w, 'Kiefer', (s * .0105, -.080, .336), (0, 1, .1), .011, .0026) for s in (1, -1)]
    augen(w, H, k, .090, .020, .134, .0575, iris, _farbe(F, 1.15), 1.0, F, .7, False, schraeg=9.0, dreh_=14, rand=M_, weiss='#fff6e4', haut_lider=True); brauen(w, g, H, k, M_, .80, 8, .024, True, 'metall')
    def malen(P, C, N, g_):
        q = (P - w.C0) / k; x, y, z = q.T; a = np.abs(x); vo = maske(z, .02, .07); C = misch(C, F2, .60 * maske(y + .012 * S3.nz(P, 16, 4, 3), -.052, -.080) * vo); C = C * (1 + .12 * maske(a, .04, .01) * maske(z, .15, .2))[:, None]; C = lidfarbe(C, q, lm, '#0c0810', .0042, False, '#8a4a50'); G = np.zeros(len(P)); lin_ = lambda L, b0, b1: np.max([maske(_strang(q * [1, 1, 0], [(*L[i], 0, b0 + (b1 - b0) * i / (len(L) - 1)), (*L[i + 1], 0, b0 + (b1 - b0) * (i + 1) / (len(L) - 1))]), .0010, -.0010) for i in range(len(L) - 1)], axis=0)
        for s in (1, -1):   # Augenlinie des Horus: Rand, Flügel, Träne und Schnecke
            d, e = _lid_ort(q, s, lm); G = np.maximum(G, maske(np.abs(d - .0072), .0032, .0014) * maske(np.linalg.norm(q - [s * .090, .020, .134], axis=1), .105, .095)); t_ = np.linspace(0, 1, 26); sp = [(s * (.112 + .046 * t + .0125 * weich((t - .45) / .3) * np.sin(9.0 * max(t - .45, 0))), -.026 - .050 * np.sin(np.pi * .62 * t) + .0125 * weich((t - .45) / .3) * (np.cos(9.0 * max(t - .45, 0)) - .2)) for t in t_]
            G = np.maximum(G, lin_([(s * .146, .036), (s * .166, .040), (s * .190, .036)], .0042, .0012)); G = np.maximum(G, lin_([(s * .090, -.026), (s * .091, -.050), (s * .086, -.078)], .0044, .0008)); G = np.maximum(G, lin_(sp, .0036, .0018))
        C = misch(C, M_, .96 * G * vo * maske(z, .23, .20)); return lp(P, misch(C, M_, .92 * maske(np.abs(a - .0055 - .010 * maske(y, .06, .10)), .0030, .0012) * maske(y, .045, .055) * maske(z, .05, .09)), N, g_)
    g.malen.append(malen); g.glut = None; w.fokus(H(0, -.01, .19)[:3], .27, 1.8); hg = haargruppe(w, 'pelz')
    for s in (1, -1):
        for j, (y, z, l, r) in enumerate(((-.030, .060, .060, .018), (-.060, .070, .070, .020), (-.090, .080, .062, .018), (-.115, .095, .050, .015))): schopf(w, g, hg, 'Head', (s * (.170 - .012 * j), y, z), (s * .7, -.75 - .15 * j, -.50), l * .95, r * .9, F2 if j % 2 else F, 4, n=7, m=5, heb=.22, flach=.45)
    return g


# ------------------------------------------------------------------ Rabe
def rabe(w, F='#2c2838', F2='#4c3a6a', iris='#b478f0', schnabel=1.0, sc='#e8c890', scheibe=None, zmin=.055):
    p = w.p; g = kopfgrund(w, (0, .250, .005), F, 'federn', 9000); g.fein = strichfell(w, 34, 5.0, .0014); H, k = w.H, w.kk; l = schnabel; E = lambda q, r, c, **o: g.ei('Head', H(*q), r, c, **o)
    E((0, .030, -.010), (.210, .210, .210), F, k=.05); E((0, -.055, .040), (.160, .135, .158), F, k=.05); g.kette(['Body', 'Head'], [(0, w.P['Head'][1] - .08, 0, .10), (0, w.P['Head'][1] + .06, 0, .115), (0, w.P['Head'][1] + .16, .0, .13)], F, k=.03)
    if scheibe: [E((s * .092, .006, .128), (.120, .142, .076), scheibe, dreh=(0, s * 16, 0), k=.02) for s in (1, -1)]
    lm = lidpaar(w, g, scheibe or F, .096, .022, .139, .0625, 12, 5); g.kette('Head', [H(0, -.018, .150, .074), H(0, -.022, .180, .060)], F, k=.03); g.fertig()
    # Schnabel: Ober- und Unterschnabel als eigene Körper
    zz = lambda t: .155 + (.245 * l) * t; U = [(0, -.064, zz(-.10), .044), (0, -.060, zz(.32), .0325), (0, -.062, zz(.60), .0195), (0, -.072, zz(.76), .0060)]
    b = w.g('schnabel', 'haut', vox=.0040 * k, k=.012 * k, mass=.5, amp=.25, saum=.12); b.fest = 3600; b.fein_teil = True; O = [(0, -.012, zz(-.08), .060), (0, -.012, zz(.28), .0520), (0, -.028, zz(.60), .0385), (0, -.060, zz(.86), .0205), (0, -.104, zz(1.0), .0045)]; b.kette('Head', [H(*q) for q in O], sc, k=.030 * k, sx=.80); b.kette('Head', [H(0, .040, zz(.0), .012), H(0, .034, zz(.30), .011), H(0, .006, zz(.62), .009), H(0, -.044, zz(.89), .006)], sc, k=.022 * k)
    b.kette('Head', [H(x, y, z, r + .0020) for x, y, z, r in U], MUND, k=.003 * k, op=1); [b.kette('Head', [H(s * .0365, .010, zz(.20), .0062), H(s * .0350, .008, zz(.32), .0050), H(s * .0320, .003, zz(.42), .0022)], '#2a1a14', k=.005 * k, op=1) for s in (1, -1)]; b.fertig(); u = kiefer(w, U, _farbe(sc, .74), 'haut', 1500, glatt=True); u.fertig()
    def horn(P, C, N, g_):
        q = (P - w.C0) / k; t = (q[:, 2] - .155) / (.245 * l); a = np.arctan2(q[:, 0], q[:, 1] + .05); st = S3.nz(np.stack([np.cos(a) * 22, np.sin(a) * 22, t * 3], 1), 1.0, 5, 3); C = C * (1 + .13 * st + .05 * np.sin(t * 60 + 2 * st))[:, None]; C = misch(C, _farbe(sc, .34), .85 * maske(t + .05 * st, .58, .98)); C = misch(C, _farbe(sc, 1.25), .45 * maske(np.abs(q[:, 0]), .010, .002) * maske(N[:, 1], .2, .7) * maske(t, .85, .55)); C = misch(C, _farbe(sc, .55), .55 * maske(t, .10, -.02))
        d = _strang(q, [(x, y, z, r + .002) for x, y, z, r in U]); C = misch(C, _farbe(sc, .22), .85 * maske(np.abs(d), .0030, .0006) * (g_ is b)) ; return misch(C, MUND, maske(d, -.0008, -.0050)) if g_ is b else C
    b.malen.append(horn); u.malen.insert(0, horn); augen(w, H, k, .096, .022, .139, .0625, iris, _farbe(F, 1.5), 1.0, F, .7, False, schraeg=5.0, dreh_=12, rand='#14101c', weiss='#f0ecf8', haut_lider=True)
    # Federkleid: von der Schnabelwurzel nach hinten geschichtet
    hg = haargruppe(w, 'gefieder'); rg = np.random.default_rng(11); n = 430; i = np.arange(n) + .5; ph = i * np.pi * (3 - 5 ** .5); cz = 1 - 1.30 * i / n; R_ = np.stack([np.sqrt(1 - np.clip(cz, -1, 1) ** 2) * np.cos(ph), np.sqrt(1 - np.clip(cz, -1, 1) ** 2) * np.sin(ph), cz], 1); Q, N_ = g.drauf(w.C0 + (R_ * .215 + V3(0, -.012, .0)) * k, .004, 14); q = (Q - w.C0) / k; B = V3(0, -.030, .230); D = np.linalg.norm(q - B, axis=1); L_ = p['L']
    for j in np.argsort(-D):   # hinten zuerst
        x = q[j]; e = min(_lid_ort(x[None], s, lm)[0][0] for s in (1, -1))
        if x[2] < zmin or np.hypot(x[0], x[1] + .02) < .056 or e < .012 or x[1] < -.19: continue
        d = norm(x - B); nn = N_[j]; t = norm(d - nn * (d @ nn)); f = np.clip((D[j] - .06) / .16, 0, 1); gl = (.036 + .042 * f) * (1 + .15 * rg.uniform(-1, 1)); r = .0105 + .0060 * f; gl = min(gl, max(.026, e * 1.0 + .020)) if x[1] < .02 and abs(x[0]) < .07 else gl; pp = x + .0008 * nn; c = (F, _farbe(F, 1.35), _farbe(F2, .72), F, F2)[rg.integers(5)] if not scheibe or e > .055 else scheibe; pts = [(*(pp - t * gl * .25 - nn * .004), r * .5), (*(pp + t * gl * .10 + nn * .0016), r * .92), (*(pp + t * gl * .55 + nn * .0040), r), (*(pp + t * gl * .85 + nn * .0056), r * .66), (*(pp + t * gl + nn * .0062), .0012)]; hg.locke('Head', [H(*v) for v in pts], c if c != L_ else _farbe(L_, .55), flach=.13, seite=tuple(np.cross(nn, t)), n=7, m=4, wurzel=.50, spitze=1.45, rillen=1)
    for s in (1, -1):
        for j in range(5): hg.locke('Head', [H(s * (.012 + .010 * j), .048 - .009 * j, .168, .005), H(s * (.016 + .010 * j), .052 - .011 * j, zz(.12), .0062), H(s * (.014 + .009 * j), .040 - .010 * j, zz(.27 - .02 * j), .0008)], F2 if j % 2 else F, flach=.6, n=7, m=5, spitze=1.3)   # Borsten über den Nasenlöchern
        for j in range(8):   # Brauenfedern
            t = j / 7; hg2 = haargruppe(w, 'braue'); hg2.gesicht = True; P0 = V3(s * (.040 + .098 * t), .088 + .020 * np.sin(np.pi * min(1, t * 1.05)) - .010 * t, .205 - .060 * t ** 1.4); d = norm(V3(s * 1.0, .62 - .30 * t, -.30)); gl = .050 + .012 * np.sin(np.pi * t); a, n_ = (v[0] for v in g.drauf(a3(H(*P0)[:3])[None], .004, 10)); a = a + n_ * .005; hg2.locke(f'Braue{s}', [(*(a - d * gl * .25), .006), (*(a + d * gl * .15 + n_ * .003), .0115), (*(a + d * gl * .6 + n_ * .006), .0092), (*(a + d * gl * 1.05 + n_ * .008), .0008)], (_farbe(F2, 1.25), _farbe(L_, .8), F2)[j % 3], flach=.34, seite=tuple(np.cross(n_, d)), n=8, m=6, wurzel=.62, spitze=1.35)
    for j in range(15): a = np.radians(-70 + 140 * ((j * 7) % 15) / 14); y = -.125 - .022 * (j % 3); schopf(w, g, hg, 'Head', (np.sin(a) * .15, y, .02 + np.cos(a) * .15), (np.sin(a) * .5, -1, .30 - .1 * (j % 3)), .105, .0150, (F, F2, _farbe(L_, .42))[j % 3], 3, .24, n=8, m=5, flach=.34, heb=.30, wurzel=.6, spitze=1.3)
    g.malen.append(lambda P, C, N, g_: lidfarbe(misch(C, L_, .16 * maske(S3.nz(P, 5, 3, 3), .1, .8)), (P - w.C0) / k, lm, '#0c0812', .0075, False, '#3c2438')); w.fokus(H(0, 0, .20)[:3], .27, 1.7); return g
