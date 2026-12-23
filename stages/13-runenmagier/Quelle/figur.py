"""Baukasten der Runenmagier: Körper, Hände, Stiefel, Robe, Umhang und ein Kopf mit echten Augäpfeln, Lidern und Brauen.
Alles sitzt auf dem alten Skelett (gleiche Knochennamen), dazu kommen Augen, Lider, Brauen, Haar, Hut und Stoffbahnen."""
import os, sys, json
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); ALT = os.path.join(HIER, 'alt')
from wteile import *
from wesen import Wesen, V3, achsen, quats, qm, rm
import sdfn as S3
from bau import rohr, spline, dreh, kugel, quader, platte, flaeche, kristall, stern2d, mond2d, raute2d, kreis2d, recht2d
import bewegung as B
TAU = 2 * np.pi; sin, cos = np.sin, np.cos

# ------------------------------------------------------------------ Farbwelten: A Haupt, D dunkel, L hell, B Umhang, M Metall, MH Metall hell, G Leuchten, GH Leuchten hell, K Leder
_P = lambda A, D, L, B, M, MH, G, GH, K='#6a3a24': dict(A=A, D=D, L=L, B=B, M=M, MH=MH, G=G, GH=GH, K=K)
GO, GOH = '#d89a38', '#ffd98a'
PAL = dict(
    Saphir=_P('#2f5cc0', '#18265e', '#7fa8f0', '#a81c3c', GO, GOH, '#4ae0ff', '#d8faff'), Granat=_P('#b41f42', '#4a1226', '#f0707e', '#1c3658', GO, GOH, '#ffd23a', '#fff6c0'),
    Jade=_P('#23784c', '#12402f', '#a4d84e', '#c8701e', GO, GOH, '#5effb8', '#e0fff0'), Amethyst=_P('#7038b4', '#2f1858', '#c898f4', '#2c2c98', GO, GOH, '#f08cff', '#ffe4ff'),
    Bernstein=_P('#d87422', '#5a2418', '#f8c44c', '#0c6e6a', '#d8a048', '#ffe09a', '#5cf0e4', '#dcfffa'), Perlmutt=_P('#e4dcf6', '#5c4c9e', '#ffffff', '#8438a0', GO, GOH, '#fc60ea', '#ffdcfa', '#5a4a78'),
    Smaragd=_P('#0c8f8a', '#12365a', '#7eecca', '#16366a', '#e0b866', '#fff0b8', '#4cfcfc', '#dcffff'), Glut=_P('#b82c22', '#451220', '#ff9434', '#401626', '#e0a038', '#ffe08c', '#ffc41c', '#fff4b8', '#4a2420'),
    Onyx=_P('#383050', '#1a1428', '#8c5ccc', '#221634', '#b4b8cc', '#f0f2ff', '#bc78ff', '#f0dcff', '#33283c'), Obsidian=_P('#3c3448', '#1e1622', '#ff6c2c', '#64161e', '#c47a48', '#ffc090', '#ff5a1c', '#ffd8a0', '#3a2826'),
    Eisblau=_P('#50b4d8', '#1d4a9c', '#e4f6ff', '#2856bc', '#c4cce4', '#ffffff', '#6af4ff', '#e8ffff', '#3a3a6a'), Elfenbein=_P('#f0dcb0', '#2a3462', '#ffffff', '#0e7e84', '#e0a038', '#ffe496', '#3cfce8', '#dcfffa', '#3c2c3c'),
    Pflaume=_P('#8e2868', '#381234', '#f4a45a', '#482a94', '#d89a6a', '#ffd8b4', '#f880ff', '#ffe0ff'), Sakura=_P('#ee7a9c', '#7e2c54', '#ffd8e6', '#683a9c', '#e8bc84', '#fff0cc', '#ff70c4', '#ffe0f2', '#6a3448'))
WEISSGLUT = {**PAL['Saphir'], 'G': '#ffffff', 'GH': '#ffffff'}
SKINS = dict(Aldren='Saphir Granat Jade Amethyst Bernstein Perlmutt', Brann='Bernstein Smaragd Saphir Glut Onyx Perlmutt', Corvin='Onyx Smaragd Granat Perlmutt Bernstein Saphir', Kael='Glut Obsidian Eisblau Jade Amethyst Elfenbein', Naia='Smaragd Granat Elfenbein Pflaume Saphir Sakura',
    Niva='Eisblau Saphir Sakura Granat Onyx Smaragd', Orin='Elfenbein Onyx Glut Eisblau Jade Pflaume', Sylva='Jade Sakura Bernstein Eisblau Pflaume Obsidian', Tiko='Granat Saphir Jade Sakura Elfenbein Obsidian', Vesper='Amethyst Sakura Smaragd Glut Perlmutt Obsidian')
SKINS = {k: v.split() for k, v in SKINS.items()}


class Magier(Wesen):
    """Wesen mit Farbwelt p und Schmuckstufen (slot 2…6 nur bei diesem Skin sichtbar)."""
    slot = 1
    def __init__(w, name, de, p, tri=(46000, 12500), tex=2048, alt=None, **k):
        super().__init__(name, de, alt or f'{ALT}/{name}.json', 1.9, tri, tex, 2, .016, **k); w.name = name; w.p = p; w.clips = {}; w.spitze = {}; w.hs = w.P.get('Staff'); w.hz = w.P.get('Spell'); w.breit = abs(w.P['Arm1'][0]) / .29
    def teil(w, m, kn=None, *a, **k):
        n = len(w.teile); super().teil(m, kn, *a, **k)
        if len(w.teile) > n: w.teile[-1]['slot'] = w.slot
    def zier(w, L, r, kn, c=None, n=6, stoff='metall', **k): w.teil(rohr(np.asarray(L, float), r, n / S.q, stoff, c or w.p['M'], **k), kn)
    def edel(w, kn, p, n, oben=(0, 1, 0), b=.03, h=.045, d=.02, fd=.42):
        """Leuchtender Edelstein in Metallfassung."""
        a, f = stein(p, n, oben, b, h, d, w.p['GH'], w.p['M'], fd); w.teil(a, kn, glut=lambda P, N, C: lin(w.p['G']) * np.clip(.35 + 1.1 * C.mean(1, keepdims=True), 0, 1.2) * .85, rund=False); w.teil(f, kn, rund=False)
    def tab(w, kn, p, n, r, dick=.006, zacken=4, c=None, dr=90, innen=.36):
        """Aufgesetzter Stern aus Metall."""
        b, o, u = achsen(n); A = np.stack([o, u, b], 1); w.teil(platte(stern2d(zacken, r * innen, r, None, dr), dick, dick * .4, 'metall', c or w.p['MH']).mat(A).t(*(V3(*p) + b * dick * .3)), kn, rund=False)


def farbl(c, f): return np.clip(lin(c) * f, 0, 1)
def farbe(c, f):
    """Farbe heller oder dunkler (linear gerechnet), wieder als Hexwert."""
    v = farbl(c, f); v = np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055); return '#%02x%02x%02x' % tuple(int(round(float(x) * 255)) for x in v)
def stern_uv(u, v, r, n=4, spitz=.42):
    """Sternmaske um (0, 0) in Metern: 1 innen, 0 außen."""
    d = np.hypot(u, v); a = np.arctan2(v, u); k = np.abs(((a / TAU * n) % 1) - .5) * 2; R = r * (spitz * .55 + (1 - spitz * .55) * k ** 3.2); return maske(d - R, .004, -.002)


# ------------------------------------------------------------------ Stoffbahn mit Borte
def bahn(w, form, gew, c, borte=.05, nu=18, nv=14, dick=.010, muster=None, rand=True, r=.0065, unten=True, stoff='samt', innen=None, oben=False):
    """Tuch mit Goldkante: form(u, v) -> Punkte, gew -> Gewichte je Knochen, muster(u, v, C, m) malt darauf (u hinab, v quer, m = Seite)."""
    q = S.q; m, g, uv = tuch(form, gew, nu, nv, dick, stoff); p = w.p
    def mal(P, N, C):
        u, v = uv(P).T; rnd = np.minimum(v, 1 - v); C = C * lin(c); C = C * (1.02 - .18 * u)[:, None]
        if innen is not None: M_ = np.einsum('nj,nj->n', N, _seite(form, u, v)) < 0; C = np.where(M_[:, None], C * 0 + farbl(innen, .9) * (1 - .2 * u)[:, None], C)
        if borte: C = misch(C, p['M'], maske(np.abs(rnd - borte * 1.35), borte * .32, borte * .20)); C = misch(C, farbe(c, .55), .55 * maske(rnd, borte * 1.05, borte * .9)); C = misch(C, p['M'], maske(np.abs(u - 1 + borte * 1.1), borte * .22, borte * .12)) if unten else C
        return muster(u, v, C, P) if muster else C
    w.teil(m, g, mal, rund=False)
    if rand:
        t = np.linspace(0, 1, nu * 2 + 1); L = [form(t, 0 * t), form(t, 0 * t + 1)] + ([form(0 * t + 1, t)] if unten else []) + ([form(0 * t, t)] if oben else [])
        for l in L: w.teil(rohr(l, r, 6 / S.q, 'seil', p['MH']), lambda P, g=g: g(P))
    return uv


def _seite(form, u, v, e=.02):
    a = form(np.clip(u + e, 0, 1), v) - form(np.clip(u - e, 0, 1), v); b = form(u, np.clip(v + e, 0, 1)) - form(u, np.clip(v - e, 0, 1)); return norm(np.cross(b, a))


# ------------------------------------------------------------------ Hände (Handschuh), Finger greifen oder tragen
def greifhand(w, g, kn, h, ax, vorn, s, c, r=.030, gr=1.0):
    """Faust um eine Stange: h Mitte der Stange, ax Stangenrichtung (oben), vorn = Richtung der Fingerknöchel, s = Seite des Handrückens."""
    ax = norm(a3(ax)); f = a3(vorn); f = norm(f - ax * (f @ ax)); o = np.cross(ax, f) * s; k = gr; P = lambda x, y, z: tuple(a3(h) + (o * x + ax * y + f * z) * k)
    g.ei(kn, P(.034, .0, -.018), (.034 * k, .056 * k, .048 * k), c, None, .020); g.Q[-1][17:26] = np.stack([o, ax, f], 1).ravel()
    for i, y in enumerate((.042, .014, -.014, -.041)):
        d = r + .017; W = np.radians((20, 75, 135, 190)); L = [(*P(d * cos(a) * 1.02, y - .003 * j, d * sin(a)), q) for j, (a, q) in enumerate(zip(W, (.0185, .0185, .0170, .0145)))]; g.kette(kn, [(*l[:3], l[3] * k) for l in L], c, k=.006)
    g.kette(kn, [(*P(.028, .040, -.034), .020 * k), (*P(-.010, .058, -.044), .0185 * k), (*P(-.040, .054, -.014), .0155 * k)], c, k=.008)


def tragehand(w, g, kn, h, oben, vorn, s, c, gr=1.0, auf=.55):
    """Offene Hand, Handfläche nach oben, Finger leicht gekrümmt."""
    u = norm(a3(oben)); f = a3(vorn); f = norm(f - u * (f @ u)); o = np.cross(u, f) * s; k = gr; P = lambda x, y, z: tuple(a3(h) + (o * x + u * y + f * z) * k)
    g.ei(kn, P(0, 0, 0), (.046 * k, .024 * k, .050 * k), c, None, .018); g.Q[-1][17:26] = np.stack([o, u, f], 1).ravel(); g.ei(kn, P(-.028, .006, -.010), (.022 * k, .022 * k, .034 * k), c, None, .012); g.Q[-1][17:26] = np.stack([o, u, f], 1).ravel()
    for i, (x, l) in enumerate(((-.031, .92), (-.010, 1.0), (.011, .96), (.031, .80))):
        q = lambda a, b: P(x * (1 + .5 * b) + .004 * (i - 1.5) * b, a, .040 + b); g.kette(kn, [(*q(.000, .0), .0165 * k), (*q(.010 + .010 * auf, .034 * l), .0158 * k), (*q(.030 + .026 * auf, .058 * l), .0145 * k), (*q(.054 + .030 * auf, .068 * l), .0118 * k)], c, k=.006)
    g.kette(kn, [(*P(-.034, .004, -.014), .0190 * k), (*P(-.062, .022, .010), .0172 * k), (*P(-.066, .050, .026), .0130 * k)], c, k=.008)


# ------------------------------------------------------------------ Kopf eines Menschen, Elfen oder Zwergs
def kopf(w, haut, k=1.0, mitte=(0, .262, .012), breit=1.0, kinn=1.0, kinnh=0.0, nase='rund', nr=1.0, ohr='rund', iris='#3a86d8', auge=1.0, ax=.093, ay=.004, lippe='#b8604e', mund=.0, braue='#ffffff', bd=1.0, bw=0.0, bh=0.0, wimpern=False, lidc=None, wange='#e07060', wk=.35, mb=1.0, hals=.082, offen=1.0, bruecke=.0, schatten='#7a3a30', leucht=.35, muster=None):
    """mund: Lächeln (Meter, wie weit die Winkel oben stehen); bw: Neigung der Brauen in Grad (+ = freundlich), bh Höhe; offen: wie weit die Lider offen sind."""
    n0 = w.P['Head']; C0 = n0 + V3(*mitte) * k; H = lambda x, y, z, *r: (C0[0] + x * k, C0[1] + y * k, C0[2] + z * k, *[q * k for q in r]); E = lambda p, r, c=haut, kn='Head', **q: g.ei(kn, H(*p), tuple(x * k for x in r), c, **q); w.H, w.kk, w.C0 = H, k, C0; w.hautf = haut
    g = w.g('gesicht', 'haut', anteil=1.7, vox=.0072 * k, k=.03, mass=.55, amp=.55, saum=.5)
    for s in (1, -1):
        w.knochen(f'Braue{s}', 'Head', H(s * .085, .085 + bh, .175))
    w.knochen('Kiefer', 'Head', H(0, -.060, .02))
    E((0, .048, -.022), (.232, .222, .226), k=.05); E((0, -.050, .036), (.190 * breit, .165, .183), k=.05); [E((s * .106 * breit, -.055, .112), (.074, .062, .066), k=.03) for s in (1, -1)]
    g.kette(['Head', 'Kiefer', 'Kiefer', 'Head'], [H(-.158 * breit, -.075, .010, .056), H(-.100 * breit * kinn, -.150, .072, .050), H(.100 * breit * kinn, -.150, .072, .050), H(.158 * breit, -.075, .010, .056)], haut, k=.04 * k); g.ei('Kiefer', H(0, -.166 - kinnh, .118), (.060 * kinn * k, .046 * k, .052 * k), haut, k=.035 * k)
    g.kette('Head', [H(-.150, .066, .150, .028), H(-.070, .078, .186, .029), H(0, .066, .196, .026), H(.070, .078, .186, .029), H(.150, .066, .150, .028)], haut, k=.03 * k); E((0, .125, .120), (.150, .080, .090), k=.05)
    for s in (1, -1): g.ei('Head', H(s * ax, ay, .222), (.066 * auge * k, .050 * auge * k, .050 * k), haut, (0, s * 14, 0), .018 * k, 1)
    # Nase
    N = dict(rund=([(0, .052 + bruecke, .190, .018), (0, .004, .222, .020), (0, -.034, .238, .027)], .026, .018), knolle=([(0, .052, .190, .022), (0, .000, .226, .026), (0, -.036, .244, .040)], .036, .026), spitz=([(0, .055, .190, .016), (0, .004, .222, .016), (0, -.030, .246, .017)], .021, .013), stups=([(0, .044, .192, .015), (0, .000, .218, .0165), (0, -.027, .240, .0225)], .0195, .0150), kraft=([(0, .060, .194, .022), (0, .010, .226, .025), (0, -.036, .238, .031)], .031, .020))[nase]
    g.kette('Head', [H(x, y, z, r * nr) for x, y, z, r in N[0]], haut, k=(.013 if nase == 'stups' else .020) * k); [g.ei('Head', H(s * N[1] * nr, -.040, .212), (N[2] * nr * k, N[2] * .85 * nr * k, .024 * k), haut, None, .010 * k) for s in (1, -1)]
    # Ohren
    for s in (1, -1):
        if ohr == 'rund': E((s * .222 * breit, -.012, -.014), (.026, .054, .036), dreh=(0, s * -18, s * -6), k=.014); g.ei('Head', H(s * .245 * breit, -.008, .000), (.016 * k, .036 * k, .022 * k), haut, (0, s * -18, 0), .008 * k, 1)
        elif ohr: q = ohr; g.kette('Head', [H(s * .205 * breit, -.030, .000, .034), H(s * .275 * breit, .010, -.022, .036), H(s * (.275 * breit + .115 * q), .075 * q + .01, -.055, .006)], haut, sx=1.0, sy=.42, seite=(0, 1, 0), k=.016 * k); g.kette('Head', [H(s * .235 * breit, -.022, .030, .018), H(s * .285 * breit, .012, .008, .020), H(s * (.275 * breit + .070 * q), .055 * q, -.022, .005)], '#c87a60', sy=.5, seite=(0, 1, 0), k=.008 * k, op=1)
    if hals: g.kette(['Body', 'Head'], [(0, n0[1] - .11, -.01, hals), (0, n0[1] + .02, -.004, hals * .96), (0, n0[1] + .13, .0, hals)], haut, k=.03)
    augen(w, H, k, ax, ay, .147, .062 * auge, iris, lidc or haut, offen, haut, leucht, wimpern)
    for s in (1, -1):
        # Braue: überlappende Strähnen
        def bogen(t): X = .026 + .118 * t; Y = .082 + bh + .021 * np.sin(np.pi * np.minimum(1, t * 1.12)) - .016 * t ** 2 + (X - .085) * np.tan(-np.radians(bw)); return np.stack([s * X, Y, np.sqrt(np.maximum(0, .226 ** 2 - (X * .82) ** 2)) - .003 + .005 * np.sin(np.pi * t)], -1)
        Q = np.array([H(*q)[:3] for q in bogen(np.linspace(0, 1, 15))]); w.teil(rohr(Q, lambda x: .0112 * bd * k * (np.clip(x * 5 + .35, 0, 1) ** .6 * (1 - x) ** .62 + .06), 9 / S.q, 'halm', braue, quer=[(cos(a) * .62, sin(a)) for a in np.linspace(0, TAU, 11)[:-1]], up=(0, 0, 1), streu=.05), f'Braue{s}')
        if bd > 1.0:
            for j in range(12): x = j / 11 * .92; q = V3(*H(*bogen(np.array([x]))[0])[:3]) + V3(0, .0036 * ((j * 5) % 3 - 1), .0026) * k * bd; e = V3(s * .046, .013 - .036 * x, .003) * k * (.7 + .3 * bd) * (1 - .3 * x); w.teil(rohr(spline(a3([q - e * .25, q + e * .4 + V3(0, .003, .004) * k, q + e]), 4), lambda y: .0062 * bd * k * np.sin(np.pi * np.clip(y * .84 + .16, 0, 1)) ** .8 + .0006, 6 / S.q, 'halm', braue if j % 2 else farbe(braue, .86), streu=.06), f'Braue{s}')
    def malen(P, C, N, g):
        q = (P - C0) / k; x, y, z = q.T; ax_ = np.abs(x); n = S3.nz(P, 9, 9, 3); C = C * (1 + .05 * n)[:, None]; vorn = maske(z, .04, .12)
        C = misch(C, wange, wk * maske(np.hypot((ax_ - .118) / .062, (y + .052) / .046), 1.15, .1) * vorn); C = misch(C, wange, wk * .8 * maske(np.linalg.norm(q - [0, -.036, .250], axis=1), .055, .012)); C = misch(C, wange, wk * .7 * maske(ax_, .205, .245) * maske(z, .1, .02))
        C = misch(C, schatten, .11 * maske(np.hypot((ax_ - ax) / .080, (y - ay - .012) / .056), 1.10, .75) * vorn)   # Augenhöhle
        for s in (1, -1): C = misch(C, farbe(schatten, .5), .8 * maske(np.linalg.norm((q - [s * .013 * nr, -.052, .238]) * [1, 1.2, .7], axis=1), .0095, .005))
        C = misch(C, farbe(haut, .72), .20 * maske(-y, .16, .24)); return muster(q, C, N) if muster else C
    g.malen.append(malen); w.fokus(H(0, .0, .16)[:3], .26 * k, 1.75)
    if mund is not None: lippen(w, g, H, k, mund, lippe, mb)
    return g


def lippen(w, g, H, k, m_, lippe, mb=1.0, y0=-.110):
    """Lippen auf der Haut, dazwischen der Mund: Knochen Mund (Höhe 1 = zu, 7 = weit offen)."""
    g.fertig(); c = V3(*H(0, y0, .19)[:3]); auf = lambda L, e: (lambda Q, N: Q + N * e)(*g.drauf(a3(L), .004, 10)); u = np.linspace(-1, 1, 17); kurve = lambda x: m_ * np.abs(x) ** 2.2 - .0045 * np.exp(-(x / .16) ** 2) + .0030 * np.exp(-((np.abs(x) - .30) / .22) ** 2); L = lambda dy, b: [H(.060 * mb * b * x, y0 + kurve(x * b) + dy, .205 - .035 * x * x)[:3] for x in u]
    mi = auf([H(0, y0 - .004, .2)[:3]], 0)[0]; w.knochen('Mund', 'Head', mi); f = lambda b, h: (lambda s_: h * k * np.clip(1 - np.abs(2 * s_ - 1) ** 2.4, .02, 1) ** .8)
    w.teil(rohr(auf(L(.0048, .98), .0012 * k), f(1, .0072), 8 / S.q, 'weiss', lippe, streu=0), 'Head', lambda P, N, C: C * (1 + .06 * S3.nz(P, 60, 3, 2))[:, None]); w.teil(rohr(auf(L(-.0085, .84), .0020 * k), f(1, .0098), 8 / S.q, 'weiss', farbe(lippe, 1.18), streu=0), 'Kiefer', lambda P, N, C: C * (1 + .06 * S3.nz(P, 60, 3, 2))[:, None])
    for s in (1, -1): q = auf([H(s * .0615 * mb, y0 + kurve(1.02), .17)[:3]], .0004)[0]; w.teil(kugelteil(q, (.0030 * k, .0026 * k, .0026 * k), farbe(lippe, .55), 8), 'Head')
    Q = auf(L(-.0010, .95), .0030 * k); X = Q[:, None] * np.ones((1, 7, 1)); v = np.linspace(-1, 1, 7); hh = .0030 * k * np.sqrt(np.clip(1 - u ** 2, 0, 1)); X[..., 1] += hh[:, None] * v[None]; X[..., 2] += .0012 * k * (1 - v[None] ** 2)
    P = X.reshape(-1, 3); n = 17; F = []; [F.extend([(a, a + 7, a + 8), (a, a + 8, a + 1)]) for z_ in range(n - 1) for a in range(z_ * 7, z_ * 7 + 6)]; F = np.array(F); N = np.tile([0., 0, 1], (len(P), 1)); fn = np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]); F = F if fn[2] > 0 else F[:, ::-1]; vv = np.tile(v, n); uu = np.repeat(u, 7)
    C = lin('#3a0c12') * np.ones((len(P), 1)); C = misch(C, '#fff8ee', maske(vv, .30, .55) * maske(np.abs(uu), .92, .75)); C = misch(C, '#d85a62', .9 * maske(vv, -.25, -.55) * maske(np.abs(uu), .70, .45)); w.teil(M(P, N, np.tile(streif('weiss', .1, .5), (len(P), 1)), C, np.zeros(len(P)), F), 'Mund', rund=False)


def augen(w, H, k, ax, ay, az, r0, iris, lidc, offen=1.0, unterlid=None, leucht=.35, wimpern=False, schraeg=3.0, dreh_=0.0, rand='#2a1418', weiss='#fbf7f2', pup=.30, schlitz=1.0):
    """Zwei runde Augäpfel auf eigenen Knochen (drehbar), Ober- und Unterlid als Kugelschalen."""
    r = r0 * k
    for s in (1, -1):
        w.knochen(f'Auge{s}', 'Head', H(s * ax, ay, az)); w.knochen(f'Lid{s}', 'Head', H(s * ax, ay, az))
        c0 = V3(*H(s * ax, ay, az)); w.auge(f'Auge{s}', c0, r, (0, 0, 1), iris, '#0c0810', weiss, gross=.72, pup=pup, schlitz=schlitz, glut=None); d = w.teile[-1]; mal = d['mal']; ir = lin(iris)
        d['mal'] = lambda P, N, C, mal=mal, c0=c0: _aug(mal(P, N, C), P, c0, r); d['glut'] = (lambda P, N, C, c0=c0: lin(w.p['G']) * _iris(P, c0, r) * leucht * (.4 + 1.2 * C.mean(1, keepdims=True))) if leucht else None; w.teile[-1]['rund'] = True; n0_ = len(w.teile) - 1
        lc = lidc; R = r * 1.085
        def schale(u, v, oben=True, s=s, c0=c0):   # u quer über das Auge, v vom Rand nach hinten oben
            z = (u * 2 - 1) * np.radians(80); ab = np.clip(np.cos(z * 90 / 80), 0, 1) ** .85; aus = s * (u * 2 - 1); e0 = (np.radians(30 * offen + 4) * ab + np.radians(schraeg) * aus * ab + np.radians(5) * np.clip(aus, 0, 1) - np.radians(2)) if oben else (-np.radians(30) * ab + np.radians(5) * np.clip(aus, 0, 1) - np.radians(2)); e1 = np.radians(118 if oben else -100); e = e0 + (e1 - e0) * v; x = np.sin(z) * R; hh = np.cos(z) * R; g_ = np.radians(s * dreh_); zz = np.cos(e) * hh; return np.stack([c0[0] + x * cos(g_) + zz * sin(g_), c0[1] + np.sin(e) * hh, c0[2] - x * sin(g_) + zz * cos(g_)], -1)
        for oben in (True, False):
            lc = lidc if oben else unterlid or lidc; kn = f'Lid{s}' if oben else 'Head'; f = lambda u, v, oben=oben: schale(u, v, oben); m = flaeche(f, 22, 12, 'weiss', '#ffffff', dick=.0045 * k, minu=12, minv=6, streu=0)
            def lm(P, N, C, oben=oben, c0=c0, s=s, lc=lc):
                q = P - c0; g_ = np.radians(s * dreh_); q = np.stack([q[:, 0] * cos(g_) - q[:, 2] * sin(g_), q[:, 1], q[:, 0] * sin(g_) + q[:, 2] * cos(g_)], 1); e = np.arctan2(q[:, 1], q[:, 2]); z = np.arcsin(np.clip(q[:, 0] / R, -1, 1)); ab = np.clip(np.cos(z * 90 / 80), 0, 1) ** .85; C = C * lin(lc); e0 = np.radians(30 * offen + 4) * ab if oben else -np.radians(30) * ab; dd = np.abs(e - e0); C = misch(C, farbe(lc, .62), (.55 if oben else .22) * maske(dd, .55, .15)); return C * (1 + .05 * S3.nz(P, 40, 5, 2))[:, None]
            w.teil(m, kn, lm); u = np.linspace(.015, .985, 25); L = f(u, 0 * u); w.teil(rohr(L, (.0058 if oben else .0032) * k * (1.25 if wimpern else 1), 6 / S.q, 'weiss', rand if oben else farbe(lc, .60), streu=0), kn)
            if wimpern and oben:
                for j in range(6): uu = .5 + s * (.16 + .066 * j); p = f(np.array([uu]), np.array([0.]))[0]; d_ = norm(p - c0); w.teil(dorn(p, p + (norm(d_ * .55 + V3(s * (.35 + .09 * j), .42 - .02 * j, .25)) * (.020 + .0035 * j)) * k, .0036 * k, '#1c0c12', '#1c0c12', (0, -.10, 0), 5, 3, 'weiss', .8), kn)
        for d_ in w.teile[n0_:]: d_['lupe'] = (c0, 1.9)   # Augen beim Vereinfachen schonen


def _winkel(P, c0): d = norm(P - c0); return np.arccos(np.clip(d[:, 2], -1, 1))
def _iris(P, c0, r): a = _winkel(P, c0); return (maske(a, .74, .62) * maske(a, .27, .36))[:, None]
def _aug(C, P, c0, r):
    """Ringe der Iris schärfen, Schatten unter dem Oberlid, feine Äderchen am Rand."""
    a = _winkel(P, c0); q = (P - c0) / r; C = misch(C, C * .30, .75 * maske(np.abs(a - .700), .060, .015)); C = C * (1 - .34 * maske(q[:, 1], .28, .72))[:, None]; return misch(C, '#e8a8a0', .30 * maske(np.abs(q[:, 0]), .55, .95) * maske(a, .75, .9))


# ------------------------------------------------------------------ Körper
def koerper(w, taille=1.0, bauch=0.0, brust=0.0, rocklang=.30, rockweit=1.0, stiefel=None, hand=None, aermel=1.0, kragen=True, umhang=.24, zipfel=8, guertel=None, muster='stern', schulter='mantel', offen=26, innen=None, schuerze=True, revers='D', greif=True, hosen=None):
    """Robe mit Falten und Stoffbahnen, Gürtel, Ärmel, Handschuhe, Stiefel, Schulterkragen, Umhang."""
    p = w.p; revers = p.get(revers, revers); hp, ch, hd = w.P['Body'], w.P['Arm1'], w.P['Head']; b = w.breit; hy, sy_ = hp[1], ch[1]; T = sy_ - hy; stiefel = stiefel or p['K']; hand = hand or farbe(p['D'], .85); unten = rocklang; w.mu = muster
    # Knochen für Rock, Umhang
    for nm, x, z in (('RockV1', .10, .10), ('RockV-1', -.10, .10), ('RockS1', .17, 0), ('RockS-1', -.17, 0), ('RockH1', .10, -.10), ('RockH-1', -.10, -.10)): w.knochen(nm, 'Body', (x * b, hy + .02, z))
    w.knochen('Schurz', 'Body', (0, hy + .02, .165 * b)); w.knochen('Schurz2', 'Schurz', (0, hy * .62 + unten * .38, .20 * b), (150, 9, .8)); w.spitze['Schurz2'] = V3(0, -(hy - unten) * .45, .02)
    r = w.g('robe', 'stoff', anteil=1.5, amp=1.2, k=.03, saum=.25); w.haut = 'robe'; d = w.g('unter', 'stoff', anteil=.7, amp=1.0, k=.03)
    # Rumpf
    ta = .168 * b * taille; r.kette('Body', [(0, hy - .02, 0, .186 * b), (0, hy + T * .28, 0, ta), (0, hy + T * .66, .004, .192 * b), (0, sy_ - .035, -.004, .178 * b)], p['A'], sx=1.14, sy=.86, k=.05); r.kette('Body', [(-.17 * b, sy_ - .015, -.006, .095), (.17 * b, sy_ - .015, -.006, .095)], p['A'], k=.05); r.kette('Body', [(0, sy_ - .03, -.006, .135 * b), (0, hd[1] - .015, -.004, .098)], p['D'], k=.04)
    [w.teil(kugelteil((0, y, (.168 * b * taille + (.05 * bauch if y < hy + T * .55 else .02)) * .86 + .030), (.0135, .0135, .009), p['MH'], 10, 'metall'), 'Body') for y in ()]
    if bauch: r.ei('Body', (0, hy + T * .30, .055), (.235 * b * bauch, .215 * bauch, .205 * bauch), p['A'], None, .06)
    if brust: r.kette('Body', [(0, hy + T * .2, 0, .1), (0, hy + T * .3, 0, .1)], p['A']); [r.ei('Body', (s * .078 * b, hy + T * .70, .095), (.088 * brust, .082 * brust, .080 * brust), p['A'], None, .045) for s in (1, -1)]
    # Rock: Falten aus dicht stehenden Bahnen, vorne offen; darunter der dunkle Unterrock
    def ring(g, n, y1, R0, R1, c, q0, q1, frei, sz=.88, kk=.022, zack=0.0, hoch=.0):
        for i in range(n):
            a = (i + .5) / n * TAU; aw = (a + np.pi) % TAU - np.pi
            if abs(np.degrees(aw)) < frei: continue
            kn = ('RockV' if abs(aw) < 1.05 else 'RockS' if abs(aw) < 2.1 else 'RockH') + ('1' if np.sin(a) > 0 else '-1'); e = V3(np.sin(a), 0, np.cos(a) * sz); yy = y1 + zack * (i % 2); ym = (hy + yy) / 2; t = (cos(a), 0, -sin(a) * sz); g.kette(['Body', kn, kn], [(*(e * R0 + V3(0, hy + .035 + hoch, 0)), q0), (*(e * (R0 * .62 + R1 * .38) + V3(0, hy * .72 + yy * .28, 0)), q0 * .7 + q1 * .3), (*(e * (R0 * .25 + R1 * .75) + V3(0, hy * .32 + yy * .68, 0)), q1 * .95), (*(e * R1 + V3(0, yy, 0)), q1 * 1.05)], c, k=kk, sx=1.0, sy=.52, seite=t)
    ring(d, 14, unten - .040, .108 * b, .268 * b * rockweit, p['D'], .050 * b, .066 * b * rockweit, 0, kk=.012); ring(r, 18, unten - .020, .146 * b, .318 * b * rockweit, p['A'], .044 * b, .060 * b * rockweit, offen, kk=.012)
    for g, y0, R in ((d, unten + .015, .262), (r, unten + .040, .312)): g.quader('Body', (0, y0 - .25, 0), (1.2, .25, 1.2), .001, p['D'], k=.004, op=1); g.kette('Body', [(0, y0 - .10, 0, (R + .005) * b * rockweit), (0, y0 + (hy - y0) * .62, 0, .105 * b)], p['D'], k=.012, op=1, sy=.86)
    d.kette('Body', [(0, hy + .03, 0, .13 * b), (0, hy - .10, 0, .12 * b)], p['D'], sx=1.1, sy=.8)
    y0r, y1r = hy, unten + .040
    def robenfarbe(P, C, N, g, dunkel=False):
        x, y, z = P.T; n = S3.nz(P, 6, 3, 3); C = C * (1 + .06 * n)[:, None]; a = np.arctan2(x, z)
        if not dunkel and revers: X_ = np.abs(x); o = .030 * b + .115 * b * np.clip((y - gy_) / (sy_ - gy_), 0, 1.2) ** 1.3; m = maske(z, .02, .07) * maske(y, gy_, gy_ + .02) * maske(X_, .20 * b, .18 * b); C = misch(C, revers, maske(X_ - o, .003, -.003) * m); C = misch(C, p['M'], maske(np.abs(X_ - o - .004), .0085, .0055) * m); C = misch(C, p['M'], maske(np.abs(X_ - o - .020), .0030, .0016) * m); C = misch(C, p['MH'], _motiv(muster, X_ - o * .5 - .002, (y - gy_ - .055) % .075 - .0375, .014) * m * maske(o, .035 * b, .045 * b))
        C = misch(C, p['D'], .55 * maske(y, y1r + .22, y1r - .02) * (not dunkel) * maske(y, hy + .1, hy)); u = (y - y1r)
        C = misch(C, p['M'], maske(np.abs(u - (.012 if not dunkel else .008)), .013, .009) * maske(y, hy, hy - .05)); C = misch(C, p['M'], maske(np.abs(u - .044), .0045, .0025) * maske(y, hy, hy - .05))
        if not dunkel:
            i = np.round(a / (TAU / 16)); m = (a - i * TAU / 16) * np.hypot(x, z); o = .092 + .030 * (i % 2); C = misch(C, p['MH'], _motiv(muster, m, u - o, .026) * maske(y, hy, hy - .05))
        return C
    r.fein = lambda P, g: _falten_stoff(w, P, g, gy_); d.fein = r.fein; gy_ = hy + .045
    r.malen.append(lambda P, C, N, g: robenfarbe(P, C, N, g)); d.malen.append(lambda P, C, N, g: robenfarbe(P, C, N, g, True))
    # Ärmel, Hände, Stulpen
    hg = w.g('hand', 'leder', anteil=.75, vox=.0075, amp=.7, mass=.5, k=.01); st = w.g('stiefel', 'leder', anteil=.7, amp=.38, mass=.6, k=.02)
    for s in (1, -1):
        A, E = f'Arm{s}', f'Elbow{s}'; a, e = w.P[A], w.P[E]; h = w.handR if s < 0 else w.handL; ax = norm(h - e); m1 = e * .35 + h * .65; m2 = e * .22 + h * .78
        r.kette([A, A, E, E], [(s * .20 * b, sy_ - .015, 0, .098 * b), (*(a + V3(0, .0, 0)), .108 * b), (*e, .090 * b), (*(e * .55 + h * .45), .098 * b * aermel), (*m2, .118 * b * aermel)], p['A'], k=.03)
        r.kette(E, [(*(m2 - ax * .015), .096 * b * aermel), (*(m2 + ax * .16), .125 * b * aermel)], p['D'], k=.012, op=1); d.kette(E, [(*(e * .5 + h * .5), .066 * b), (*(e * .12 + h * .88), .056 * b)], p['D'], k=.01)
        w.teil(reif(m2 + ax * .004, ax, .114 * b * aermel, .030, .009, p['M'], 26, 1.0, 'metall'), E); w.teil(reif(m2 - ax * .050, ax, .103 * b * aermel, .010, .006, p['MH'], 24, 1.0, 'seil', False), E); w.teil(reif(e * .10 + h * .90, ax, .056 * b, .036, .008, p['M'], 18), E)
        # Zierblatt auf dem Ärmel
        q = e * .62 + h * .38; o = norm(np.cross(ax, V3(0, 0, 1))) * s; o = o if o[1] > 0 else -o; w.edel(E, q + o * .098 * b * aermel, o, -ax, .015, .024, .010)
        # Bein und Stiefel
        L, Kn, F = f'Leg{s}', f'Knee{s}', f'Foot{s}'; l, kn, f = w.P[L], w.P[Kn], w.P[F]; hc = hosen or farbe(p['D'], .75); d.kette([L, L, Kn], [(s * .085 * b, hy - .04, 0, .072 * b), (*l * [.9, 1, 1] - V3(0, .10, 0), .080 * b), (*kn, .072 * b), (*(kn * .4 + f * .6), .062 * b)], hc, k=.02)
        c = kn * .62 + f * .38; g0 = f[1]; st.kette([Kn, Kn], [(*(kn * .62 + f * .38), .086 * b), (*(kn * .30 + f * .70), .074 * b), (f[0], g0 * .95, f[2] + .005, .076 * b)], stiefel, k=.02); st.kette(Kn, [(*(kn * .72 + f * .28), .098 * b), (*(kn * .58 + f * .42), .094 * b)], farbe(stiefel, 1.25), k=.008)
        st.ei(F, (f[0], g0 * .62, f[2] + .020), (.080 * b, g0 * .60, .098 * b), stiefel, None, .025); st.ei(F, (f[0] + s * .008, g0 * .50, f[2] + .115 * b), (.076 * b, g0 * .50, .098 * b), stiefel, (4, s * 6, 0), .03); st.quader(F, (f[0] + s * .005, g0 * .115, f[2] + .066 * b), (.077 * b, g0 * .115, .150 * b), .012, '#2a1a18', (0, s * 5, 0), .006)
        w.teil(reif(kn * .65 + f * .35, (0, 1, .1), .097 * b, .030, .008, p['M'], 22), Kn); w.teil(reif((f[0], g0 * 1.02, f[2] + .008), (0, 1, .25), .078 * b, .020, .007, farbe(stiefel, .7), 18, 1.05, 'leder', False), F); q = V3(f[0], g0 * .98, f[2] + .086 * b); w.teil(platte(recht2d(.036, .030, .006, 2), .008, .002, 'metall', p['M']).r(-12, 0, 0).t(*q), F); w.edel(Kn, kn * .65 + f * .35 + V3(0, 0, .104 * b), (0, 0, 1), (0, 1, 0), .016, .026, .010)
    greifhand(w, hg, 'Elbow-1', w.handR, w.stabax, (.25, 0, 1), -1, hand) if greif else tragehand(w, hg, 'Elbow-1', w.handR, (.90, .15, .25), (.1, -.75, .75), -1, hand, auf=.25); tragehand(w, hg, 'Elbow1', w.handL, w.handauf, (.25, .1, 1), 1, hand)
    for s, h in ((-1, w.handR), (1, w.handL)): e = w.P[f'Elbow{s}']; hg.kette(f'Elbow{s}', [(*(e * .25 + h * .75), .046 * b), (*(e * .06 + h * .94), .040 * b)], hand, k=.012)
    # Schürze (Stola) vorn mit Stickerei, spitze Seitenbahnen
    Rv = lambda y: np.interp(y, [unten, hy - .05, hy + .05, hy + T * .45, sy_ - .05], [.318 * b * rockweit, .215 * b, .172 * b, .168 * b, .175 * b]) * .90 + .020 + (.05 * bauch if bauch else 0) * maske(y, hy - .1, hy + .1)
    gwS = lambda u, v: {'Body': np.clip(1 - u / .12, 0, 1), 'Schurz': np.clip(u / .12, 0, 1) * np.clip(1 - (u - .40) / .25, 0, 1), 'Schurz2': np.clip((u - .40) / .25, 0, 1)}
    if schuerze:
        def fo(u, v): x = v * 2 - 1; y = hy + .012 - u * (hy - unten - .035) - .055 * (1 - np.abs(x)) * u; return np.stack([x * (.052 + .034 * u) * b, y, Rv(y) + .004 - .020 * x ** 2 + .008 * np.sin(u * 9) * u], -1)
        bahn(w, fo, gwS, p['A'] if offen else p['L'], .085, 18, 10, muster=lambda u, v, C, P: _stola(w, u, v, C, (hy - unten), .15 * b))
    for s in (1, -1):
        for j, (a0, l, br, c) in enumerate(((24, .80, .050, p['L']), (47, .66, .058, p['B'] if zipfel > 4 else p['L']))[:max(0, zipfel // 2)]):
            t = np.radians(a0) * s; yb = hy + .01
            def fz(u, v, t=t, l=l, br=br): x = v * 2 - 1; y = yb - u * (hy - unten) * l; w_ = br * b * (1.0 - .80 * maske(u, .62, 1.0)) * (.62 + .5 * u); R = np.interp(y, [unten, hy - .05, hy + .05], [.362 * b * rockweit, .235 * b, .182 * b]) + .012; tt = t + x * w_ / R; return np.stack([np.sin(tt) * R, y, np.cos(tt) * R * .90 + .012 * u], -1)
            K_ = f'RockV{s}' if a0 < 40 else f'RockS{s}'; bahn(w, fz, lambda u, v, K_=K_: {'Body': np.clip(1 - u / .15, 0, 1), K_: np.clip(u / .15, 0, 1)}, c, .12, 14, 8, r=.0050, muster=lambda u, v, C, P, l=l: misch(C, p['MH'], _motiv(muster, (v - .5) * .085, (u - .66) * .34, .022)))
    # Gürtel
    gc = guertel or p['K']; gR = (.176 + .03 * (bauch or 0)) * b * max(taille, .92) + .012; gy = hy + .045; w.teil(reif((0, gy, .004 + .02 * (bauch or 0)), (0, 1, 0), gR * 1.10, .062, .016, gc, 34, .82, 'leder', False), 'Body'); [w.teil(rohr([(np.sin(a) * (gR * 1.10 + .017), gy + q * .030, .004 + .02 * (bauch or 0) + np.cos(a) * (gR * 1.10 + .017) * .82) for a in np.linspace(0, TAU, 41)[:-1]], .0058, 6 / S.q, 'metall', p['M'], geschlossen=True), 'Body') for q in (1, -1)]; gz = (gR * 1.10 + .016) * .82 + .004 + .02 * (bauch or 0); w.gz, w.gy = gz, gy
    w.teil(platte(np.array(raute2d(.054, .062)), .014, .004, 'metall', p['M']).t(0, gy, gz + .002), 'Body', rund=False); w.edel('Body', (0, gy, gz + .012), (0, 0, 1), (0, 1, 0), .030, .042, .018)
    # Schulterkragen oder Mantel
    if schulter == 'mantel':
        def krag(u, v): t = u * TAU + np.pi; R = .098 + (.186 * b - .0) * v ** .85; ell = 1.18; y = hd[1] + .030 - .185 * v ** 1.5 - .018 * np.abs(np.sin(t)) * v + .016 * np.abs(np.sin(t * 4)) * v ** 5; return np.stack([np.sin(t) * R * ell, y, np.cos(t) * R * .98 - .004], -1)
        m = flaeche(krag, 88, 14, 'samt', '#ffffff', dick=.010, minu=44, minv=6, streu=.02)
        def km(P, N, C): x, y, z = P.T; t = np.arctan2(x / 1.18, z); R = np.hypot(x / 1.18, z); v = np.clip((R - .098) / (.186 * b), 0, 1.1); C = C * lin(p['A']) * (1.05 - .2 * v)[:, None]; C = misch(C, p['B'], maske(np.abs(v - .60), .24, .22)); [None for _ in ()]; C = misch(C, p['M'], maske(np.abs(np.abs(v - .60) - .245), .022, .014)); i = np.round(t / (TAU / 12)); return misch(C, p['MH'], _motiv(muster, (t - i * TAU / 12) * R, (.60 - v) * .19 * b, .027))
        w.teil(m, lambda P: _schulter(w, P), km, rund=False); u = np.linspace(0, 1, 97)[:-1]; w.teil(rohr(krag(u, 0 * u + 1), .0085, 6 / S.q, 'seil', p['MH'], geschlossen=True), lambda P: _schulter(w, P)); w.krag = krag
        w.edel('Body', krag(np.array([.5]), np.array([.90]))[0] + V3(0, -.022, .020), (0, .22, 1), (0, 1, 0), .036, .052, .022); z0 = krag(np.array([.5]), np.array([.90]))[0]; w.tab('Body', z0 + V3(0, -.022, .006), (0, .22, 1), .084, .008, 8, p['M'])
    if kragen:
        w.teil(dreh(spline([(.094, hd[1] - .015), (.112, hd[1] + .020), (.128, hd[1] + .060), (.121, hd[1] + .064), (.102, hd[1] + .026), (.088, hd[1] - .005)], 3), 44 / S.q * S.q, 'samt', p['B'], laengs=False).s_(1.05, 1, 1.0).t(0, 0, -.006), 'Body'); w.teil(rohr([(np.sin(a) * .1305, hd[1] + .061, np.cos(a) * .1245 - .006) for a in np.linspace(0, TAU, 45)[:-1]], .0060, 6 / S.q, 'seil', p['MH'], geschlossen=True), 'Body')
    # Umhang
    if umhang is not None:
        w.knochen('Umh2', 'Train', (0, hy * .85 + .10, -.30), (105, 7.5, 1.0)); w.knochen('Umh3', 'Umh2', (0, hy * .42 + .10, -.36), (85, 6.2, 1.0)); w.spitze['Umh3'] = V3(0, -.30, -.04); yo = sy_ + .055
        def uf(u, v): x = v * 2 - 1; br = np.interp(u, [0, .10, .45, 1], [.175, .245, .315, .425]) * b; h = yo - u * (yo - umhang) - .012 * np.abs(x) * (1 - u) + .020 * np.cos(x * 10) * u ** 5; z = np.interp(u, [0, .10, .30, .6, 1], [-.110, -.170, -.225, -.290, -.375]) * (.9 + .1 * b) + .115 * x ** 2 * (1 - .35 * u); fal = maske(u, .03, .6); return np.stack([x * br + .010 * np.sin(x * 14) * fal, h, z + (.026 * np.cos(x * 12.5) + .012 * np.cos(x * 24 + 1)) * fal], -1)
        def ug(u, v): t = np.clip(1 - u / .10, 0, 1); a = np.clip((u - .34) / .16, 0, 1); c = np.clip((u - .66) / .16, 0, 1); return {'Body': t, 'Train': (1 - t) * (1 - a), 'Umh2': (1 - t) * a * (1 - c), 'Umh3': (1 - t) * c}
        bahn(w, uf, ug, p['B'], .040, 26, 30, .012, muster=lambda u, v, C, P: _umhang(w, u, v, C, yo - umhang, .74 * b), r=.0075, innen=p['D']); w.uf, w.ug = uf, ug
        for s in (1, -1): w.teil(kugelteil((s * .155 * b, sy_ + .062, .092), (.030, .030, .018), p['M'], 14, 'metall'), 'Body'); w.edel('Body', (s * .155 * b, sy_ + .062, .108), (s * .15, .1, 1), (0, 1, 0), .014, .018, .010)
        q = np.linspace(-.155, .155, 13); w.teil(rohr([(x * b, sy_ + .062 - .050 * (1 - (x / .155) ** 2) , .100 + .085 * (1 - (x / .155) ** 2)) for x in q], .0060, 6 / S.q, 'seil', p['MH']), 'Body')


def _falten_stoff(w, P, g, gy):
    """Gewebe, dazu Faltenwurf: um die Ellbogen, vom Gürtel aufwärts und längs am Rock."""
    f = 1 / 1.9; n = S3.nz(P, 4 * f, 3, 3); n2 = S3.nz(P, 3.1, 8, 3); web = np.sin(P[:, 1] * 420) * np.sin((P[:, 0] + P[:, 2]) * 420); h = .0030 * n + .0005 * web; a = np.arctan2(P[:, 0], P[:, 2]); arm = 0
    for s in (1, -1):
        A, E = w.P[f'Arm{s}'], w.P[f'Elbow{s}']; H = w.handR if s < 0 else w.handL
        for p, q, u0, u1 in ((A, E, .30, 1.15), (H, E, .35, 1.15)):
            d = E - p; l = np.linalg.norm(d); d = d / l; v = P - p; t = v @ d / l; R = np.linalg.norm(v - np.outer(v @ d, d), axis=1); m = maske(R, .16 * w.breit, .13 * w.breit) * maske(t, u0 - .15, u0 + .2) * maske(t, u1 + .05, u1 - .15); arm = np.maximum(arm, m); k = np.sin(t * l * 88 + 3.2 * n2 + 1.3 * np.arctan2(v[:, 2], v[:, 1])); h = h + m * .0085 * (np.maximum(k, -.35) - .2) * (.55 + .6 * n2)
    y = P[:, 1]; t = maske(np.abs(P[:, 0]), .26 * w.breit, .20 * w.breit) * (1 - arm); h = h + t * maske(y, gy, gy + .03) * maske(y, gy + .24, gy + .05) * .0075 * np.maximum(np.sin(a * 13 + 2.6 * n2), -.3); h = h + t * maske(y, gy - .02, gy - .10) * .0050 * np.sin(a * 30 + 2.2 * n2 + y * 5)
    return h, (1 + .09 * n + 9 * np.clip(h, -.012, .012))[:, None]


def _schulter(w, P):
    x = np.abs(P[:, 0]); a = maske(x, .19 * w.breit, .30 * w.breit) * .45; return {'Body': 1 - a, 'Arm1': a * (P[:, 0] > 0), 'Arm-1': a * (P[:, 0] < 0)}


def _motiv(art, u, v, r):
    d = np.hypot(u, v)
    if art == 'stern': return stern_uv(u, v, r * 1.15)
    if art == 'mond': return maske(d, r, r - .003) * maske(np.hypot(u - r * .42, v - r * .18), r * .80 - .003, r * .80)
    if art == 'flamme': y = v / r; return maske(np.abs(u) / r - .55 * np.clip(1 - np.abs(y + .15) ** 1.6, 0, 1) * (1 + .25 * sin(y * 5)), .10, -.02)
    if art == 'blatt': y = v / r; return maske(np.abs(u) / r - .62 * np.clip(1 - y * y, 0, 1), .08, -.02) * (1 - .8 * maske(np.abs(u) / r, .10, .04))
    if art == 'welle': return maske(np.abs(v - r * .35 * sin(u / r * 3.1)), .0042, .0022) + maske(np.abs(v + r * .55 - r * .35 * sin(u / r * 3.1)), .0032, .0016)
    if art == 'flocke':
        a = np.arctan2(v, u); k = ((a / TAU * 6) % 1 - .5) * TAU / 6; x, y = d * cos(k), np.abs(d * sin(k)); return np.clip(maske(y, .0036, .0016) * maske(x, r * 1.1, r * 1.02) + maske(np.abs(y - (x - r * .5) * .8), .0032, .0014) * maske(x, r * .85, r * .8) * (x > r * .5), 0, 1)
    if art == 'sonne': a = np.arctan2(v, u); return np.clip(maske(np.abs(d - r * .42), .0045, .002) + maske(np.abs(sin(a * 4)), .5, .1) * maske(d, r * 1.05, r) * maske(d, r * .58, r * .64), 0, 1)
    if art == 'feder': y = v / r; return maske(np.abs(u - .12 * r * y) / r - .34 * np.clip(1 - np.abs(y) ** 3, 0, 1), .06, -.02) * (1 - .8 * maske(np.abs(u - .12 * r * y) / r, .07, .02))
    if art == 'rune': return np.clip(maske(np.abs(u), .0045, .0022) * maske(np.abs(v), r, r - .002) + maske(np.abs(v - np.abs(u) * .9 - r * .1), .0045, .0022) * maske(np.abs(u), r * .7, r * .66), 0, 1)
    if art == 'fuchs': return np.clip(maske(np.maximum(np.abs(u) + np.abs(v) * .62, np.abs(v)) - r * .72, .003, -.001) - maske(np.maximum(np.abs(u) + np.abs(v) * .62, np.abs(v)) - r * .40, .003, -.001), 0, 1)
    return stern_uv(u, v, r)


def _stola(w, u, v, C, l, b):
    p = w.p; x = (v - .5) * b; y = u * l
    for i, t in enumerate((.20, .42, .64, .84)): C = misch(C, p['MH'] if i % 2 == 0 else p['L'], _motiv(w.mu, x, y - t * l, .026 if i % 2 == 0 else .016))
    return misch(C, p['M'], maske(np.abs(np.abs(x) - .030 - .006 * sin(y * 60)), .0032, .0016) * maske(y, .02, .04))


def _umhang(w, u, v, C, l, b):
    p = w.p; x = (v - .5) * b * (.6 + .6 * u); y = u * l; C = C * (.86 + .20 * cos((v * 2 - 1) * 12.5))[:, None]; q = y - .40 * l; d = np.hypot(x, q); R = .100 * w.breit
    C = misch(C, p['M'], np.clip(maske(np.abs(d - R), .0075, .0045) + maske(np.abs(d - R * 1.18), .0035, .0018), 0, 1)); C = misch(C, p['MH'], _motiv(w.mu, x / 2.6, -q / 2.6, .030))
    for i in range(12): a = i * TAU / 12; C = misch(C, p['M'], maske(np.hypot(x - cos(a) * R * 1.36, q - sin(a) * R * 1.36), .0075, .005))
    k = np.round(x / .085); return misch(C, p['M'], _motiv(w.mu, x - k * .085, (y - l * .905), .024) * (np.abs(k) < 5) * maske(v, .03, .06) * maske(1 - v, .03, .06))


# ------------------------------------------------------------------ Haarsträhnen, Bart
def straehne(g, kn, L, c, k=.012, sx=1.0, sy=.62, seite=(1, 0, 0)): g.kette(kn, L, c, k=k, sx=sx, sy=sy, seite=seite)


def bart(w, c, laenge=.42, breit=1.0, spitz=.35, schnurr=True, n=19, c2=None, k=1.0, y0=-.052, flecht=False):
    """Voller Bart aus vielen Strähnen, zwei federnde Knochen; Schnurrbart mit geschwungenen Enden."""
    H = w.H; g = w.g('bart', 'fell', anteil=1.0, vox=.0075, k=.010, amp=1.1, mass=.8, saum=.15); c2 = c2 or farbe(c, .80); w.knochen('Bart', 'Kiefer', H(0, -.17, .10)[:3], (170, 10, .7)); w.knochen('Bart2', 'Bart', H(0, -.17 - laenge * .45, .135)[:3], (120, 8, .7)); w.spitze['Bart2'] = V3(0, -laenge * .5, -.01) * w.kk
    zc = w.P['Body'][2] + .205 * w.breit
    for lage in range(2):
        m = n - lage * 4
        for i in range(m):
            u = 2 * (i + .5) / m - 1; a = u * 1.62; R = .183 - .010 * lage; p0 = V3(np.sin(a) * R * breit, y0 - .050 * np.cos(a) ** 2 - .062 * (1 - abs(u)) + .030 * abs(u) ** 2, .018 + np.cos(a) * (.150 + .012 * lage)); l = laenge * (1 - .62 * abs(u) ** 1.5) * (1 - .10 * (i % 3) + .06 * (i % 2)) * (1 - .22 * lage)
            p1 = p0 + V3(p0[0] * .10, -l * .30, .034 + .014 * lage); p2 = V3(p0[0] * (.78 - .2 * spitz), p0[1] - l * .66, p0[2] + .030 + .030 * (1 - abs(u))); p3 = V3(p0[0] * (.55 - spitz) + .008 * np.sin(i * 2.1), p0[1] - l, p0[2] + .012 + .010 * np.sin(i * 1.3))
            straehne(g, ['Kiefer', 'Bart', 'Bart2'], [H(*p0, .026), H(*p1, .031), H(*p2, .025), H(*p3, .005)], c if (i + lage) % 3 else c2, .009 * w.kk, 1.0, .72)
    if schnurr:
        for s in (1, -1):
            for j in range(4): q = j * .008; straehne(g, 'Kiefer', [H(s * .006, -.066 - q * .8, .226 - q * .4, .013), H(s * .042, -.080 - q, .216 - q * .3, .0165), H(s * .096, -.098 - q * 1.4, .176, .0135), H(s * (.142 + q), -.084 - q * 2.4, .136, .0040)], c if j % 2 else farbe(c, 1.05), .006 * w.kk, 1, .8, (0, 1, 0))
    return g


# ------------------------------------------------------------------ Hut mit Krempe und geknickter Spitze
def spitzhut(w, y=.108, krempe=.200, hoch=.46, knick=(.10, .10, -.16), kipp=-6, band=None, welle=.030, c=None, innen=None, breite=1.0, spitz_anh=True):
    p = w.p; H = w.H; k = w.kk; c = c or p['A']; h = w.g('hut', 'stoff', anteil=.9, amp=1.5, k=.02, vox=.0095); kx, ky, kz = knick; R0 = .238 * breite; X = lambda x, yy, z: H(*(rotm_(kipp) @ V3(x, yy, z) + V3(0, y, -.012)))[:3]
    P_ = [(0, .0, 0), (0, hoch * .28, -.004), (kx * .18, hoch * .56, kz * .22), (kx * .62, hoch * .82, kz * .62), (kx * 1.35, hoch * .86 + ky * .3, kz * 1.15), (kx * 2.0, hoch * .66 + ky, kz * 1.55)]; rr = [R0, .190 * breite, .128 * breite, .080, .047, .012]
    KAPP = lambda: h.quader('Head', X(0, -.292, 0), (.5, .285, .5), .005, c, (kipp, 0, 0), .006, 1)
    w.knochen('Hut1', 'Head', X(*P_[1])); w.knochen('Hut2', 'Hut1', X(*P_[3]), (150, 7, .5)); w.spitze['Hut2'] = (V3(*X(*P_[5])) - V3(*X(*P_[3])))
    h.kette(['Head', 'Head', 'Hut1', 'Hut2', 'Hut2'], [(*X(*q), r * k) for q, r in zip(P_, rr)], c, k=.03); [h.ei('Hut1' if i > 1 else 'Head', X(*(V3(*P_[1]) * (1 - t) + V3(*P_[3]) * t + V3(0, 0, .0))), tuple(q * k for q in (rr[1] * (1 - t) + rr[3] * t + .012, .016, rr[1] * (1 - t) + rr[3] * t + .012)), c, (kipp + 14 * (-1) ** i, 0, 12 * (-1) ** i), .018) for i, t in enumerate((.05, .32, .58, .85))]; KAPP()
    def kr(u, v): t = u * TAU + np.pi; R = R0 * .96 + krempe * v; yy = .012 + (welle * np.cos(2 * t) + welle * 1.2 * np.cos(t) * .6 - welle * .35 * np.sin(3 * t)) * v ** 1.6 - .026 * v * (1 - v) * 2; Q = np.stack([np.sin(t) * R * 1.03, yy, np.cos(t) * R], -1); A = rotm_(kipp); return np.asarray(Q @ A.T + V3(0, y, -.012)) * k + w.C0
    m = flaeche(kr, 84, 12, 'samt', '#ffffff', dick=.012 * k, minu=44, minv=5, streu=.02)
    def km(P, N, C): q = (P - w.C0) / k; ob = maske(N[:, 1], -.1, .1)[:, None]; r_ = np.hypot(q[:, 0], q[:, 2]); C = C * (lin(c) * ob + farbl(innen or p['B'], .95) * (1 - ob)); t = np.arctan2(q[:, 0], q[:, 2]); C = C * (.9 + .12 * cos(t * 24))[:, None]; return misch(C, p['M'], maske(np.abs(r_ - R0 - krempe * .80), .006, .003))
    w.teil(m, 'Head', km, rund=False); u = np.linspace(0, 1, 97)[:-1]; w.teil(rohr(kr(u, 0 * u + 1), .0095 * k, 7 / S.q, 'seil', p['MH'], geschlossen=True), 'Head')
    # Hutband mit Schließe
    A = rotm_(kipp); Rb = lambda yy: np.interp(yy, [0, hoch * .28], [R0, .190 * breite]); ring = lambda yy, dr: [tuple(X(np.sin(a) * (Rb(yy) + dr), yy, np.cos(a) * (Rb(yy) + dr))) for a in np.linspace(0, TAU, 49)[:-1]]
    w.teil(dreh([(Rb(.018) + .012, .016), (Rb(.03) + .019, .026), (Rb(.07) + .019, .068), (Rb(.08) + .010, .078)], 52, 'samt', band or p['B'], laengs=False).s_(k, k, k).mat(A).t(*(w.C0 + V3(0, y, -.012) * k)), 'Head'); [w.teil(rohr(ring(yy, .018), .0055 * k, 6 / S.q, 'metall', p['M'], geschlossen=True), 'Head') for yy in (.022, .074)]
    v = norm(A @ V3(0, .25, 1)); q = V3(*X(0, .050, Rb(.05) + .022)); w.tab('Head', q, v, .074 * k, .012, 5, p['MH'], 90, .46); w.edel('Head', q + v * .012, v, (0, 1, 0), .017 * k, .021 * k, .012)
    def hm(P, C, N, g):
        q = (P - w.C0) / k; n = S3.nz(P, 7, 3, 3); C = C * (1 + .08 * n)[:, None]; hh = q[:, 1] - y; C = misch(C, p['D'], .45 * maske(n + .3 * sin(hh * 40), .3, 1.0)); t = np.arctan2(q[:, 0], q[:, 2])
        for (a, b, r) in ((.62, .16, .030), (-.75, .21, .024), (1.9, .18, .030), (-2.0, .15, .026), (2.95, .22, .030), (.05, .27, .020), (-1.35, .30, .018), (1.25, .29, .020)): dt = (t - a + np.pi) % TAU - np.pi; C = misch(C, p['MH'], _motiv(w.mu, dt * np.hypot(q[:, 0], q[:, 2]), hh - b, r))
        return C
    h.malen.append(hm); w.hutspitze = V3(*X(*P_[5])); w.kr = kr; w.hx = X
    if spitz_anh: e = w.hutspitze; w.teil(rohr([e, e + V3(.004, -.05, 0) * k], .0028 * k, 5 / S.q, 'seil', p['MH']), 'Hut2'); w.edel('Hut2', e + V3(.004, -.078, 0) * k, (0, 0, 1), (0, 1, 0), .018 * k, .032 * k, .014); w.edel('Hut2', e + V3(.004, -.078, 0) * k, (0, 0, -1), (0, 1, 0), .018 * k, .032 * k, .014)


def rotm_(x, y=0, z=0): import sdf; return sdf.rot(x, y, z)


# ------------------------------------------------------------------ Stab (Schaft), Schwebendes
def schaft(w, ax=None, oben=.92, unten=.86, r=.0195, c='#7a4426', stoff='eiche', kn='Staff', bandc=None, krumm=.0):
    """Schaft durch die rechte Hand: gibt die Spitze zurück."""
    p = w.p; ax = norm(a3(ax if ax is not None else w.stabax)); h = w.handR; q = norm(np.cross(ax, V3(0, 0, 1))); t = np.linspace(-unten, oben, 17); L = [h + ax * y + q * krumm * np.sin(y * 4.2) for y in t]; w.teil(rohr(spline(a3(L), 3), lambda x: r * (1.06 - .18 * x) * (1 + .05 * np.sin(x * 40)), 12 / S.q, stoff, c, skal=.8), kn)
    for y in (-unten + .05, -unten + .10, -.115, .115, oben - .07, oben - .03): w.teil(reif(h + ax * y + q * krumm * np.sin(y * 4.2), ax, r * 1.02, .024, .008, p['M'], 14), kn)
    b = h - ax * unten; w.teil(dorn(b + ax * .03, b - ax * .085, .026, p['M'], p['MH'], n=8, seg=4, stoff='metall'), kn)
    w.teil(rohr([h + ax * y + (q * np.cos(y * 95) + np.cross(ax, q) * np.sin(y * 95)) * r * 1.12 for y in np.linspace(-.095, .095, 60)], .0052, 5 / S.q, 'leder', farbe(p['K'], .8)), kn); return h + ax * oben, ax, q


# ------------------------------------------------------------------ Kristall, Flamme, Schmuck je Stufe
def flach(V, F, C, stoff='weiss'):
    """Dreiecke mit harten Kanten: V Punkte, F Dreiecke, C Farbe je Dreieck."""
    V, F = a3(V), np.asarray(F); T = V[F]; fn = norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) + 1e-12); mi = V.mean(0); um = np.einsum('ij,ij->i', fn, T.mean(1) - mi) < 0; T[um] = T[um][:, ::-1]; fn[um] *= -1; n = len(F)
    return M(T.reshape(-1, 3), np.repeat(fn, 3, 0), np.tile(streif(stoff, .1, .5), (3 * n, 1)), np.repeat(np.clip(C, 0, 1), 3, 0), np.zeros(3 * n), np.arange(3 * n).reshape(-1, 3))


def kris(p, q, r, n=6, c0='#5aa8d8', c1='#e8ffff', bauch=.62, fuss=.55, dreh_=.0):
    """Kristall von p nach q: unten schmal, oben Spitze, Flächen mit eigener Helligkeit."""
    p, q = a3(p), a3(q); d = q - p; l = np.linalg.norm(d); A = basis(d / l); a = np.arange(n) * TAU / n + dreh_; ring = lambda y, R: a3([p + A @ V3(cos(x) * R, y * l, sin(x) * R) for x in a]); V = np.concatenate([[p - d * .02], ring(.0, r * fuss), ring(bauch, r), [q]]); F = []; H = []; L_ = norm(V3(.35, .8, .5))
    for i in range(n):
        j = (i + 1) % n; F += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 1 + n + j), (1 + i, 1 + n + j, 1 + n + i), (1 + n + i, 1 + n + j, 1 + 2 * n)]; H += [.15, .30 + .22 * (i % 2), .48 + .22 * (i % 2), .86 + .14 * (i % 2)]
    H = np.array(H)[:, None]; return flach(V, F, (lin(c0) * (1 - H) + lin(c1) * H) * (.85 + .5 * H), 'kristall' if 'kristall' in bau_streifen() else 'weiss')


def bau_streifen(): import bau; return bau.STREIFEN
def glas(w, c, r):
    """Leuchtendes Glas: innen Farbe, Lichtbogen und Glanzpunkt."""
    c = a3(c); p = w.p
    def mal(P, N, C): q = (P - c) / r; d = np.linalg.norm(q, axis=1); K = lin(p['G']) * (.95 - .50 * np.clip(d, 0, 1) ** 2)[:, None]; K = K + lin(p['GH']) * (.40 * maske(d, .55, .0))[:, None]; return np.clip(misch(misch(K, '#ffffff', .85 * maske(np.linalg.norm(q - [-.36, .42, 0], axis=1) , .30, .16)), '#ffffff', .30 * maske(np.abs(np.linalg.norm(q - [.15, -.15, 0], axis=1) - .72), .07, .02)), 0, 1)
    return mal
def leucht(w, k=1.0): p = w.p; return lambda P, N, C: lin(p['G']) * np.clip((.30 + .95 * C.mean(1, keepdims=True)) * k, 0, 1.1)


def kopfschmuck(w, r=.25, oben=.13, tief=-.02):
    """Zierteile der sechs Aussehen: 2 Federn, 3 Blätterkette, 4 Flügel am Kopf, 5 Kristalle, 6 Heiligenschein mit Sternen."""
    p = w.p; H = w.H; k = w.kk; b = w.breit; X = lambda *q: V3(*H(*q)[:3]); sy_ = w.P['Arm1'][1]
    w.slot = 2
    for s in (1, -1):
        for j, (l, a, c0, c1) in enumerate(((.30, 34, p['B'], p['L']), (.25, 56, p['M'], p['MH']), (.21, 78, p['L'], p['MH']))): w.teil(blatt3(X(s * r * .96, oben - .02 - .035 * j, tief - .03), (s * np.sin(np.radians(a)), np.cos(np.radians(a)), -.55), (s * .5, .2, 1), l * k, .075 * k, c0, c1, 'lanze', 9, .20, .22, .04, 'halm', zick=.10), 'Head', rund=False)
        w.edel('Head', X(s * (r + .012), oben - .055, tief - .01), (s, .1, .25), (0, 1, 0), .020 * k, .026 * k, .014)
    w.slot = 3
    for s in (1, -1):
        for j in range(5): a = np.radians(30 + 27 * j); q = V3(s * (.205 + .075 * np.sin(a)) * b, sy_ + .085 - .010 * j, .13 * np.cos(a)); w.teil(blatt3(q, (s * np.sin(a), -.15, np.cos(a) * .8), (s * .3, 1, .2), .135, .072, p['D'], p['L'], 'spitz', 6, .25, .55, .05), lambda P: _schulter(w, P), rund=False)
        w.teil(kugelteil((s * .20 * b, sy_ + .098, .105), .020, p['MH'], 10, 'metall'), 'Body')
    q = np.linspace(-.2, .2, 15); f = lambda x: V3(x * b, sy_ + .095 - .16 * (1 - (x / .2) ** 2), .125 + .085 * (1 - (x / .2) ** 2)); w.zier([f(x) for x in q], .0055, 'Body', p['MH']); [w.teil(kugelteil(f(x), .0125, p['M'], 8, 'metall'), 'Body') for x in q[1:-1:2]]; w.edel('Body', f(0) + V3(0, -.040, .012), (0, .1, 1), (0, 1, 0), .026, .040, .016)
    w.slot = 4
    for s in (1, -1):
        for j in range(6): a = np.radians(12 + 17 * j); l = (.34 - .042 * j) * k; w.teil(blatt3(X(s * (r + .005), oben - .045 - .014 * j, tief - .02 - .006 * j), (s * np.sin(a) * .75, np.cos(a), -.42 - .05 * j), (s * .75, .15, .65), l, (.070 - .004 * j) * k, p['M'], p['MH'], 'lanze', 7, .16, .16, .06, 'metall'), 'Head', rund=False)
        w.edel('Head', X(s * (r + .020), oben - .075, tief + .0), (s, .1, .3), (0, 1, 0), .024 * k, .030 * k, .016)
    w.slot = 5
    for s in (1, -1):
        for j, (x, z, l, a) in enumerate(((.30, .02, .17, 22), (.25, -.07, .13, 6), (.345, -.03, .12, 44), (.27, .08, .10, 30))): d = V3(s * np.sin(np.radians(a)), np.cos(np.radians(a)), z * 1.5); q = V3(s * x * b, sy_ + .055 - .10 * max(0, x - .27), z); w.teil(kris(q, q + d * l, .028, 6, p['G'], p['GH']), f'Arm{s}' if x > .29 else 'Body', glut=leucht(w, .8), rund=False)
        a = np.radians(52) * s; w.teil(kris((np.sin(a) * (w.gz + .03), w.gy - .035, np.cos(a) * w.gz), (np.sin(a) * (w.gz + .055), w.gy - .175, np.cos(a) * (w.gz + .03)), .026, 6, p['G'], p['GH'], .35, .8), 'Body', glut=leucht(w, .8), rund=False); w.teil(reif((np.sin(a) * (w.gz + .03), w.gy - .035, np.cos(a) * w.gz), (0, 1, 0), .022, .026, .007, p['M'], 12), 'Body')
    w.slot = 6; R = (r + .115) * k; c = X(0, oben + .05, -.20); w.knochen('Schein', 'Head', c)
    w.teil(rohr([c + V3(np.sin(a) * R, np.cos(a) * R, 0) for a in np.linspace(0, TAU, 65)[:-1]], .0135 * k, 8 / S.q, 'metall', p['MH'], geschlossen=True), 'Schein', glut=lambda P, N, C: lin(p['G']) * .55 + 0 * C); w.teil(rohr([c + V3(np.sin(a) * R * .88, np.cos(a) * R * .88, 0) for a in np.linspace(0, TAU, 65)[:-1]], .0050 * k, 6 / S.q, 'metall', p['M'], geschlossen=True), 'Schein')
    for i in range(12):
        a = i * TAU / 12; e = V3(np.sin(a), np.cos(a), 0); gross = i % 3 == 0
        if gross: [w.teil(_stern3(.050 * k, .018 * k, 4, p['GH']).mat(np.diag([1, 1, z])).t(*(c + e * R * 1.05)), 'Schein', glut=leucht(w), rund=False) for z in (1, -1)]
        else: w.teil(dorn(c + e * R, c + e * (R + .062 * k), .012 * k, p['M'], p['MH'], n=6, seg=3, stoff='metall'), 'Schein')
    w.slot = 1


def _stern3(r, d, n, c):
    K = stern2d(n, r * .42, r, None, 90); T = [((*K[i], 0), (*K[(i + 1) % len(K)], 0), (0, 0, d)) for i in range(len(K))]; V = a3(T).reshape(-1, 3); m = flach(np.r_[V, [[0, 0, -.001]]], np.arange(len(V)).reshape(-1, 3), np.ones((len(K), 3))); h = .62 + .50 * np.clip(m.N @ norm(V3(.4, .75, .5)), -.2, 1); m.C = np.clip(h[:, None] * lin(c), 0, 1); return m


def zopf(g, kn, L, r, c, c2=None, n=None, k=.006):
    """Geflochtener Zopf entlang L (Punkte), kn = Knochen je Punktabschnitt."""
    A = spline(a3(L), 8); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; n = n or int(s[-1] / (r * .92)); c2 = c2 or farbe(c, .78)
    for i in range(n):
        t = (i + .5) / n; p = np.array([np.interp(t * s[-1], s, A[:, j]) for j in range(3)]); q = np.array([np.interp(min(1, t + .02) * s[-1], s, A[:, j]) for j in range(3)]); d = norm(q - p); o = norm(np.cross(d, V3(0, 0, 1) if abs(d[2]) < .9 else V3(1, 0, 0))); z = np.cross(o, d); sg = 1 if i % 2 else -1; rr = r * (1 - .45 * max(0, t - .55) / .45); K_ = kn if isinstance(kn, str) else kn[min(len(kn) - 1, int(t * len(kn)))]
        a = p - o * sg * rr * .72 - d * rr * .55 + z * rr * .30; e = p + o * sg * rr * .50 + d * rr * .95 + z * rr * .10; g.kette(K_, [(*a, rr * .50), (*((a + e) / 2 + z * rr * .30), rr * .68), (*e, rr * .42)], c if i % 3 else c2, k=k, sy=.82)
