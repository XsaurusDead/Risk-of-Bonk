"""Höhlenkit: unterirdische Eishöhlen zum Zusammenstecken. Alle Gangstücke haben an den Enden dasselbe Tor: innen 4,5 m breit, 4,0 m hoch, Boden y = 0.
Die Wände sind innen gewölbte Schmelzmulden (von innen sichtbar), an jeder Nahtstelle sitzt eine Eisrippe."""
from kern import *
from kern import _netz
GH = 'Eishöhle'; TW_, TH_ = 4.7, 4.0
BLAU = ('#0c3a78', '#1866b0', '#3a9edc', '#8ad8f6', '#f0fcff'); BODEN = ['#8cc4e8', '#d4ecfa', '#ffffff']


def torbogen(t, w=TW_, h=TH_, aussen=0.):
    """Profil des Gangs: t = 0 linke, 1 rechte Bodenkante; (x, y)."""
    p = np.pi * (1 - np.asarray(t, float)); c, s = np.cos(p), np.sin(p); return np.stack([np.sign(c) * np.abs(c) ** .78 * (w / 2 + aussen), np.maximum(s, 0) ** .78 * (h + aussen)], -1)


def gangnetz(a, ort, lang, seed, nl, blende=(1, 1), boden=True, amp=.42, tiefe=.35, licht=True):
    """Gang entlang ort(s) → (Mitte, rechts, oben); s 0..1. blende: läuft die Wandform am Anfang/Ende ins genaue Tor aus?"""
    nl = max(3, int(round(lang * je(voll=5.5, pc=3.3, q=1.9, pcf=.8, qf=.55)))); nt = je(voll=54, pc=34, q=20, pcf=11, qf=8); s = np.linspace(0, 1, nl + 1); t = np.linspace(0, 1, nt + 1); prof = torbogen(t); aus = np.gradient(prof, axis=0); aus = np.stack([-aus[:, 1], aus[:, 0]], 1); aus /= np.linalg.norm(aus, axis=1, keepdims=True) + 1e-9; aus = aus * np.sign((aus * (prof - [0, 1.2])).sum(1))[:, None]
    O = [ort(q) for q in s]; C = np.array([o[0] for o in O]); R = np.array([o[1] for o in O]); U = np.array([o[2] for o in O]); f = np.minimum(1, np.minimum(s * lang / 1.1 if blende[0] else 1 + 0 * s, (1 - s) * lang / 1.1 if blende[1] else 1 + 0 * s)); f = f * f * (3 - 2 * f)
    B = lambda d: C[:, None] + R[:, None] * (prof[None, :, :1] + d[..., None] * aus[None, :, :1]) + U[:, None] * (prof[None, :, 1:] + d[..., None] * aus[None, :, 1:]); P0 = B(np.zeros((nl + 1, nt + 1))); m1 = mulden(P0, 1.25, seed); m2 = mulden(P0, .62, seed + 1) if nah() else m1; gr = .5 + .5 * rauschen(P0.reshape(-1, 3), .42, seed + 2, 2).reshape(m1.shape)
    k = f[:, None] * np.clip(np.sin(np.pi * t) * 5, 0, 1)[None]; P = B(k * (tiefe * 1.6 * gr + amp * (1 - m1 ** 2) + .12 * (1 - m2))); F = np.clip(.16 + .62 * m1 ** 1.6 * k + .30 * (1 - k) + .14 * m2 + .22 * np.clip(1 - P0[..., 1] * 0 - prof[None, :, 1] / 1.0, 0, 1), 0, 1); mi = np.repeat(C[:, None] + U[:, None] * 1.4, nt + 1, 1); m = eishaut(P, seed, BLAU, 'eis', mulden=F, skal=je(voll=.30, pc=.20, q=.12, pcf=.08, qf=.08)); a += _innen(m, mi.reshape(-1, 3))
    if boden:   # Firnboden, zu den Wänden hin angeweht
        x = np.array([-1.0, -.86, -.5, 0, .5, .86, 1.0]) if nah() else np.array([-1., 0, 1.]); y = np.array([.42, .12, .03, .03, .03, .12, .42]) if nah() else np.array([.2, .03, .2]); hw = TW_ / 2 + .42 * f; Q = C[:, None] + R[:, None] * (x[None, :, None] * hw[:, None, None]) + U[:, None] * (y[None, :, None] * np.where((np.abs(x) > .9)[None, :], (1 + .4 * f * np.sin(s * lang * 1.7 + seed))[:, None], 1.)[..., None]); n = nach_oben(_netz(Q, nl + 1, len(x), 'schnee', lang, TW_, skal=.35)); q = rauschen(n.P, .8, seed + 5, 3); n.C = np.clip(rampe(BODEN, .55 + .45 * q) * (1.0 - .10 * (np.abs(n.P[:, 1]) < .02))[:, None], 0, 1); a += n
    return C, R, U


def _innen(m, mitte):
    """Flächen zur Gangmitte wenden (mitte je Punkt)."""
    f = m.F; n = np.cross(m.P[f[:, 1]] - m.P[f[:, 0]], m.P[f[:, 2]] - m.P[f[:, 0]]); d = (mitte[f].mean(1) - m.P[f].mean(1)); s = (n * d).sum()
    N = normalen(m.P, f if s > 0 else f[:, ::-1]); return M(m.P, N, m.U, m.C, m.G, f if s > 0 else f[:, ::-1], None) if False else _mat(M(m.P, N, m.U, m.C, m.G, f if s > 0 else f[:, ::-1]), m)
def _mat(n, m): n.K = m.K.copy(); return n


def rippe(a, o, r, u, seed, dick=.34, zapfen_=True):
    """Eisrippe am Tor: wulstiger Bogen mit Zapfen, deckt die Naht zweier Stücke."""
    n = je(voll=44, pc=28, q=16, pcf=9, qf=7); t = np.linspace(.0, 1., n + 1); p = torbogen(t, aussen=dick * .62); P = o + r * p[:, :1] + u * p[:, 1:]; g = rng(seed); P[0] -= u * .25; P[-1] -= u * .25
    m = rohr(P, lambda q: dick * (1 + .22 * np.sin(q * 31 + seed) * np.sin(q * 13) + .35 * abs(2 * q - 1) ** 6), je(voll=10, pc=7, q=5, pcf=4, qf=3) / max(S.q, 1e-6), 'eis', None, up=tuple(np.cross(r, u))).stoff('eis'); m.C = np.clip(rampe(list(BLAU[1:]), .52 + .3 * rauschen(m.P, 1.6, seed, 2) + .18 * m.N[:, 1]), 0, 1); a += m
    if zapfen_ and nah():
        for i in range(je(voll=15, pc=10, q=5)): q = g.uniform(.24, .76); x, y = torbogen(q, aussen=.05); a += zapfen(g.uniform(.18, .75) * np.sin(np.pi * q) ** 2, g.uniform(.035, .075), int(g.integers(1e6))).t(*(o + r * x + u * (y + .06)))


def deckenzapfen(a, C, R, U, n, seed, l=(.3, 1.3), rand=.62):
    g = rng(seed)
    if fern(): n = n // je(pcf=3, qf=4)
    for i in range(n):
        k = int(g.integers(1, len(C) - 1)) if len(C) > 2 else 0; x = g.uniform(-rand, rand) * TW_ / 2; y = TH_ * (1 - (2 * abs(x) / TW_) ** 2.5) ** .8 + .18; o = C[k] + R[k] * x + U[k] * y; h = g.uniform(*l) * (1 - .4 * abs(x)); a += zapfen(min(h, y - 2.55 + .0 if abs(x) < 1.2 else h), g.uniform(.05, .13), int(g.integers(1e6))).t(*o)


def leuchtdruse(a, p, s, seed, violett=False, cyc=3, innen=None):
    """Leuchtende Kristallgruppe am Boden, atmet."""
    g = rng(seed); L = [(0, 0, .13 * s, 1.0 * s, 6), (.20 * s, .06 * s, .09 * s, .66 * s, 22), (-.17 * s, .10 * s, .085 * s, .54 * s, 24), (.05 * s, -.18 * s, .07 * s, .42 * s, 30), (-.10 * s, -.13 * s, .055 * s, .34 * s, 34)][:je(voll=5, pc=5, q=4, pcf=3, qf=2)]; m = druse(L, 'lila' if violett else 'aqua', VI3 if violett else CY3, seed).t(*p); regt(a, m, tuple(p), pulst(.035, cyc, ph=g.uniform())); a.licht.append((p[0], p[1] + .6 * s, p[2]))
    if nah(): a += druse([(.30 * s, -.16 * s, .06 * s, .36 * s, 26), (-.32 * s, -.02 * s, .07 * s, .40 * s, 20)], seed=seed + 9).t(*p)


def wandwehen(a, C, R, U, seed, h=.34):
    for s in (-1, 1): k = np.linspace(0, len(C) - 1, je(voll=9, pc=6, q=4, pcf=3, qf=2)).round().astype(int); a += schneelauf([C[i] + R[i] * s * (TW_ / 2 - .05) + U[i] * .02 for i in k], .42, h, seed + s, 2, .35, .25)


def gerade(L): return lambda s: (A3(0, 0, L / 2 - L * s), A3(-1, 0, 0) if False else A3(1, 0, 0), A3(0, 1, 0))


@modell('Hoehlengang', 'Eishöhle: Gang 8 m', GH, stufen=2, ao=1.6, note='Gerades Stück entlang z, von +4 bis −4; Tor 4,7 × 4,0 m; Schmelzmulden, Zapfen, Leuchtkristalle, Schneewehen')
def hoehlengang(a):
    C, R, U = gangnetz(a, gerade(8.), 8., 8500, 0); rippe(a, C[0], R[0], U[0], 8501); rippe(a, C[-1], R[-1], U[-1], 8502); rippe(a, A3(.0, 0, .3), A3(1, 0, .06), A3(0, 1, 0), 8503, .26) if S.art != 'qf' else None; deckenzapfen(a, C, R, U, je(voll=26, pc=18, q=9, pcf=12, qf=8), 8504); wandwehen(a, C, R, U, 8505); leuchtdruse(a, (-2.15, .1, 1.7), 1.0, 8506); leuchtdruse(a, (2.2, .1, -2.0), .8, 8507, True, 2)
    if nah(): glitzer(a, [(-2.2, 1.6, .2), (2.2, 2.0, 1.8), (1.6, 2.9, -1.2), (-1.7, 2.7, -2.6)], .03, .1, 8508); tropfen_(a, [(.7, 3.6, -1.0), (-.9, 3.6, 2.2)], 3.5, 8509)


def tropfen_(a, P, h, seed):
    """Wassertropfen fallen von der Decke, unten breitet sich ein Ring aus."""
    for i, p in enumerate(P if nah() else ()): a.teil(kugel(.022, 6 / S.q, 'weiss', '#d8f6ff', sy=1.7).stoff('aqua').t(*p), tuple(p), Motion('tropfen', bob=h / 2, bob_c=4 + i, smin=.7, ph=(i * .41) % 1)); q = (p[0], .03, p[2]); a.teil(dreh([(.10, 0), (.115, .008), (.13, 0)], je(voll=20, pc=12, q=8) / S.q, 'weiss', '#c8f0fc', hart=180, laengs=False).t(*q), q, Motion('starr', smin=.3, smax=1.6, s_c=4 + i, sy=0, ph=(i * .41 + .5) % 1))


@modell('Hoehlenkurve', 'Eishöhle: Kurve 90°', GH, stufen=2, ao=1.6, note='Viertelbogen, Mitte des Gangs mit 6 m Halbmesser: Tor A bei (0, 0, 6) nach +z, Tor B bei (6, 0, 0) nach +x; Leuchtkristall in der Außenkehre')
def hoehlenkurve(a):
    o = lambda s: (A3(6 - 6 * np.cos(s * np.pi / 2), 0, 6 - 6 * np.sin(s * np.pi / 2)), A3(np.cos(s * np.pi / 2), 0, np.sin(s * np.pi / 2)), A3(0, 1, 0)); C, R, U = gangnetz(a, o, 9.4, 8520, 0); rippe(a, *o(0), 8521); rippe(a, *o(1), 8522); rippe(a, *o(.5), 8523, .26) if S.art != 'qf' else None; deckenzapfen(a, C, R, U, je(voll=28, pc=20, q=10, pcf=12, qf=8), 8524); wandwehen(a, C, R, U, 8525); e = 6 - 8.35 * np.sin(np.pi / 4); leuchtdruse(a, (e, .1, e), 1.35, 8526); q = 6 - 3.75 * np.cos(.45), 6 - 3.75 * np.sin(.45); leuchtdruse(a, (q[0], .08, q[1]), .6, 8527, True, 2)
    if nah(): tropfen_(a, [(1.9, 3.5, 2.0)], 3.4, 8528); glitzer(a, [(.2, 1.9, 2.8), (2.6, 2.2, .3), (1.5, 3.1, 1.6)], .03, .1, 8529)


def rampe_y(s, H=4.): s = np.asarray(s, float); return -H * (s * s * (3 - 2 * s) * .35 + s * .65)
@modell('Hoehlenrampe', 'Eishöhle: Rampe 10 m, 4 m tief', GH, stufen=2, ao=1.6, note='Abstieg: Tor A bei z = +5, y = 0; Tor B bei z = −5, y = −4; begehbare Schräge mit Holzstufen und Seilgeländer links und rechts; y(z) = −4·(0,65·s + 0,35·s²·(3−2s)), s = (5 − z)/10')
def hoehlenrampe(a):
    o = lambda s: (A3(0, rampe_y(s), 5 - 10 * s), A3(1, 0, 0), A3(0, 1, 0)); C, R, U = gangnetz(a, o, 10.8, 8540, 0); rippe(a, *o(0), 8541); rippe(a, *o(1), 8542); rippe(a, *o(.5), 8543, .26) if S.art != 'qf' else None; deckenzapfen(a, C, R, U, je(voll=26, pc=18, q=9, pcf=12, qf=8), 8544); wandwehen(a, C, R, U, 8545); n = je(voll=20, pc=20, q=14, pcf=0, qf=0)
    for i in range(n): s = (i + .5) / n; a += quader(1.9 + .1 * np.sin(i * 2.3), .10, .30, 'eiche', .01 if pc_() else 0, 0, (HOLZ, HOLZ_H, HOLZ_D)[i % 3], tl=.6).t(.05 * np.sin(i * 1.7), rampe_y(s) + .015, 5 - 10 * s)
    for x in (-1.75, 1.75):   # Seilgeländer an Eishaken
        k = je(voll=6, pc=6, q=5, pcf=3, qf=3); E = [(x, rampe_y(s) + .95, 5 - 10 * s) for s in np.linspace(.06, .94, k)]; a += sum((rund_h((p[0], p[1] - 1.0, p[2]), (p[0], p[1] + .10, p[2]), .045, HOLZ_D, 8546 + i, 8, enden=nah()) for i, p in enumerate(E)), M()); t = np.linspace(0, k - 1, (k - 1) * je(voll=6, pc=4, q=2, pcf=1, qf=1) + 1); P = np.array([A3(E[min(k - 1, int(q))]) * (1 - q % 1) + A3(E[min(k - 1, int(q) + 1)]) * (q % 1) - [0, .14 * 4 * (q % 1) * (1 - q % 1), 0] for q in t]); a += rohr(P, .028, je(voll=7, pc=5, q=4, pcf=3, qf=3), 'seil', SEIL)
    leuchtdruse(a, (-2.2, rampe_y(.5) + .1, 0), 1.0, 8550); leuchtdruse(a, (2.2, rampe_y(.85) + .1, -3.5), .8, 8551, True, 2); lampe(a, (1.75, rampe_y(.06) + 1.85, 4.4), .11, .22, 4, 3) if False else None


@modell('Hoehlenende', 'Eishöhle: Ende', GH, stufen=2, ao=1.6, note='Schließt ein Tor: gefrorener Einsturz aus Blöcken und Kristallen; Tor bei z = 0 nach +z, 3 m tief')
def hoehlenende(a):
    nl, nt = je(voll=12, pc=8, q=5, pcf=3, qf=2), je(voll=40, pc=26, q=16, pcf=9, qf=7); s, t = np.linspace(0, 1, nl + 1), np.linspace(0, 1, nt + 1); p = torbogen(t); k = np.sqrt(np.clip(1 - s ** 2, 0, 1)); P = np.stack([p[None, :, 0] * k[:, None], np.broadcast_to(p[None, :, 1] * (1 - .55 * s[:, None] ** 3) * np.maximum(k[:, None], .02), (nl + 1, nt + 1)), np.broadcast_to(-3. * s[:, None], (nl + 1, nt + 1))], -1); f = np.clip(s * 4, 0, 1)[:, None]; P = P + (.25 * rauschen(P.reshape(-1, 3), .9, 8560, 2).reshape(P.shape[:2]) * f)[..., None] * A3(0, 0, 1); a += _innen(eishaut(P, 8560, BLAU, 'eis', mulden=np.clip(.2 + .5 * mulden(P, 1., 8561), 0, 1), skal=.2), np.tile(A3(0, 1.4, .3), (P.shape[0] * P.shape[1], 1)))
    rippe(a, A3(0, 0, 0), A3(1, 0, 0), A3(0, 1, 0), 8562); g = rng(8563); a += scheibe(2.6, .03, 'schnee', None, .3, 26, 8564, 1., BODEN).t(0, 0, -.6) if not fern() else scheibe(2.6, .03, 'schnee', '#e8f4fc', .3, 26).t(0, 0, -.6)
    for i in range(je(voll=16, pc=13, q=9, pcf=6, qf=4)): q = g.uniform(.45, .95) * (1.2 if fern() else 1); a += klotz((q, q * .75, q * .85), 8565 + i, je(voll=11, pc=9, q=8, pcf=6, qf=6), '#c8ecfc', '#4c9cd4', stoff='eis', g=1).r(g.uniform(-25, 25), g.uniform(0, 360), g.uniform(-20, 20)).t(g.uniform(-1.6, 1.6), (.35, 1.2, 2.2, 3.0)[i % 4] * .95, -1.5 - .4 * (i % 4) * .6 + g.uniform(-.2, .3))
    leuchtdruse(a, (-1.3, .1, -.5), .9, 8585); leuchtdruse(a, (1.35, .1, -.7), .6, 8586, True, 2)


def kuppel(a, R, H, seed, tore, tor_z):
    """Runder Höhlenraum mit Toren in Richtung der Winkel tore (Grad, 0 = +z, 90 = +x); Tor auf Abstand tor_z."""
    nw, nv = je(voll=120, pc=80, q=44, pcf=22, qf=16), je(voll=36, pc=24, q=13, pcf=7, qf=5); w = np.linspace(0, TAU, nw + 1); v = np.linspace(0, 1, nv + 1); W, V = np.meshgrid(w, v, indexing='ij'); r = np.cos(V * np.pi / 2) ** .62 * R; y = np.sin(V * np.pi / 2) ** .92 * H; P0 = np.stack([np.sin(W) * r, y, np.cos(W) * r], -1); m1 = mulden(P0, 2.1, seed); m2 = mulden(P0, 1.0, seed + 1); gr = .5 + .5 * rauschen(P0.reshape(-1, 3), .22, seed + 2, 2).reshape(m1.shape); m1[-1] = m1[0]; m2[-1] = m2[0]; gr[-1] = gr[0]
    d = norm(P0 - A3(0, H * .30, 0) + 1e-9); k = np.clip(V * 8, 0, 1) * np.clip((1 - V) * 6 + .3, 0, 1); P = P0 + d * (k * (.9 * gr + .75 * (1 - m1 ** 2) + .22 * (1 - m2)))[..., None]; F = np.clip(.10 + .60 * m1 ** 1.6 + .16 * m2 + .22 * np.clip(1 - y / 1.4, 0, 1), 0, 1); m = _innen(eishaut(P, seed, BLAU, 'eis', mulden=F, skal=je(voll=.24, pc=.16, q=.10, pcf=.07, qf=.06)), np.tile(A3(0, H * .35, 0), (P.shape[0] * P.shape[1], 1)))
    c = m.P[m.F]; weg = np.zeros(len(m.F), bool)
    for t in tore: ri = A3(np.sin(np.radians(t)), 0, np.cos(np.radians(t))); q = A3(ri[2], 0, -ri[0]); x = np.abs(c @ q); z = c @ ri; h = TH_ * np.clip(1 - (x / (TW_ / 2 + .02)) ** 2.4, 0, 1) ** .8; weg |= ((z > R * .4) & (x < TW_ / 2 + .02) & (c[..., 1] < h)).any(1)
    m.F, m.K = m.F[~weg], m.K[~weg]; a += m
    for i, t in enumerate(tore):
        ri = A3(np.sin(np.radians(t)), 0, np.cos(np.radians(t))); q = A3(ri[2], 0, -ri[0]); z0 = R * .92; o = lambda s: (ri * (tor_z + (z0 - tor_z) * s), q, A3(0, 1, 0)); gangnetz(a, o, tor_z - z0, seed + 20 + i, 0, (1, 1), True, .1, .1); rippe(a, *o(0), seed + 30 + i, zapfen_=False); rippe(a, ri * (R * .985), q, A3(0, 1, 0), seed + 40 + i, .72)
    b = scheibe(R * 1.03, .03, 'eis', None, je(voll=.16, pc=.12, q=.08, pcf=.06, qf=.06), 60, seed + 50, 1., ['#4ca4dc', '#9cd4f2', '#e4f6ff', '#ffffff'], None, .28); a += b
    g = rng(seed + 60); ph = [q for q in np.linspace(0, 360, je(voll=15, pc=15, q=11, pcf=8, qf=6), endpoint=False) if min(abs((q - t + 180) % 360 - 180) for t in tore) > np.degrees(np.arcsin(min(.95, (TW_ / 2 + .5) / R)))]
    for i, q in enumerate(ph): u = np.radians(q); a += rundhaube(1.5 * g.uniform(.8, 1.25), g.uniform(.35, .7), seed + 61 + i, .05, .04, je(voll=30, pc=18, q=10, pcf=6, qf=5), je(voll=6, pc=4, q=3, pcf=2, qf=2), oval=.7, wild=.4).r(0, q, 0).t(np.sin(u) * R * .95, -.05, np.cos(u) * R * .95)
    return ph


@modell('Hoehlenkammer', 'Eishöhle: Kammer, drei Tore', GH, stufen=2, ao=2.0, note='Runder Raum, 11 m weit, 5,6 m hoch; Tore bei 7 m Abstand nach +z, +x und −x; Eisorgel an der Rückwand, gefrorener Teich, Tropfen fallen')
def hoehlenkammer(a):
    ph = kuppel(a, 5.5, 5.6, 8600, (0, 90, -90), 7.); g = rng(8690)
    for i in range(je(voll=34, pc=24, q=12, pcf=8, qf=5)): w = g.uniform(0, TAU); r = 4.6 * g.uniform(.05, .95) ** .5; y = 5.6 * (1 - (r / 6.3) ** 2.4) ** .75; a += zapfen(g.uniform(.4, 1.5), g.uniform(.07, .16), int(g.integers(1e6))).t(np.sin(w) * r, y + .15, np.cos(w) * r)
    for i in range(je(voll=16, pc=13, q=7, pcf=3, qf=3)): w = i * 2.4; r = .30 * np.sqrt(i); a += zapfen((1.7 - .6 * r) * g.uniform(.6, 1.), .20 - .06 * r, 8730 + i).t(np.cos(w) * r, 6.05 - .1 * r, np.sin(w) * r)   # Zapfentraube im Scheitel
    for i in range(je(voll=13, pc=11, q=8, pcf=5, qf=4)): w = np.radians(180 + (i - je(voll=6, pc=5, q=3.5, pcf=2, qf=1.5)) * 78 / je(voll=13, pc=11, q=8, pcf=5, qf=4)); h = 1.8 + 1.5 * abs(np.sin(i * 1.9)); a += saeuleneis(A3(np.sin(w) * 5.2, 0, np.cos(w) * 5.2), .30, h, 8691 + i) if False else eiskristall(.30, h, 8691 + i, 7, (0, 0), 'eis').t(np.sin(w) * 5.05, -.05, np.cos(w) * 5.05)
    a += scheibe(1.9, .06, 'eis', None, .2, 30, 8705, .8, ['#2c80c4', '#58b0e0', '#a8e0f8'], 'eis').t(-.6, 0, -1.9); a += schneelauf([(np.cos(w) * 2.0 - .6, 0, np.sin(w) * 1.6 - 1.9) for w in np.linspace(0, TAU, je(voll=28, pc=18, q=11, pcf=8, qf=6))], .24, .12, 8706, 2, .4, .3)
    leuchtdruse(a, (3.6, .05, -3.3), 1.4, 8707); leuchtdruse(a, (-3.9, .05, -3.0), 1.1, 8708, True, 2)
    if nah(): tropfen_(a, [(-.4, 4.6, -1.8), (-1.2, 4.4, -2.1), (1.5, 4.5, .8)], 4.5, 8709); glitzer(a, [(4.4, 1.9, -2.0), (-4.5, 2.2, -1.8), (1.0, 4.0, -3.4), (0, 1.6, -4.6)], .035, .12, 8710)


@modell('Hoehlenhalle', 'Eishöhle: große Halle, vier Tore', GH, stufen=2, ao=2.4, note='Kuppel, 20 m weit, 9 m hoch; Tore bei 11,5 m Abstand nach ±z und ±x; an der Decke hängt ein leuchtender Kristalllüster aus gewachsenem Eis, Eissäulen, Kristallfelder, schwebender Eisstaub')
def hoehlenhalle(a):
    ph = kuppel(a, 10., 9.0, 8720, (0, 90, 180, -90), 11.5); g = rng(8790)
    for i in range(je(voll=60, pc=42, q=20, pcf=12, qf=8)): w = g.uniform(0, TAU); r = 8.6 * g.uniform(.10, .95) ** .5; y = 9.0 * (1 - (r / 11.2) ** 2.4) ** .78; a += zapfen(g.uniform(.6, 2.2), g.uniform(.10, .24), int(g.integers(1e6))).t(np.sin(w) * r, y + .25, np.cos(w) * r)
    # Lüster
    L = [(0, 0, .42, 3.4, 0)] + [(np.cos(w) * .55, np.sin(w) * .55, .24, 2.3 + .4 * np.sin(3 * w), 14) for w in np.linspace(0, TAU, 7)[:-1]] + [(np.cos(w) * 1.05, np.sin(w) * 1.05, .17, 1.4, 30) for w in np.linspace(.4, TAU + .4, je(voll=9, pc=9, q=6, pcf=1, qf=1))[:-1]]; m = druse(L, 'aqua', CY3, 8791).r(180, 0, 0).t(0, 9.3, 0); regt(a, m, (0, 9.2, 0), pulst(.02, 2)); a.licht += [(0, 6.4, 0)]
    if nah(): a.teil(sum((eiskristall(.05, .20, 8792 + i, 5, (0, 0), 'aqua', CY3).r(14 * i, 0, 20).t(np.cos(TAU * i / 9) * 1.9, 5.7 + .3 * np.sin(i * 2.1), np.sin(TAU * i / 9) * 1.9) for i in range(je(voll=9, pc=9, q=6))), M()), (0, 5.7, 0), dreht(1, bob=.15, bob_c=2))
    for i, t in enumerate((45, 135, 225, 315)):   # Säulen und Kristallfelder in den Diagonalen
        u = np.radians(t + 6 * (-1) ** i); p = A3(np.sin(u) * 7.0, 0, np.cos(u) * 7.0); saeule_(a, p, 7.6, .55, 8800 + 9 * i); q = p * 1.22 + A3(np.cos(u), 0, -np.sin(u)) * 1.3; leuchtdruse(a, tuple(q + [0, .1, 0]), 1.7, 8840 + i, i % 2 == 1, 2 + i % 2)
    if nah(): glitzer(a, [(np.sin(w) * 6 * k, 1.5 + 2.2 * k, np.cos(w) * 6 * k) for w, k in zip(np.linspace(0, TAU, 9)[:-1], (.4, .8, .5, 1., .6, .9, .3, .7))], .04, .3, 8850); tropfen_(a, [(2.4, 7.2, 1.6), (-3.0, 6.8, -1.4), (1.2, 7.4, -3.2)], 7.1, 8851); funken(a, [(3 * np.cos(i * 2.4), .4, 3 * np.sin(i * 2.4)) for i in range(je(voll=8, pc=6, q=3))], 4.0, 2, .022)


def saeule_(a, p, h, r, seed):
    """Eissäule vom Boden zur Decke: oben und unten breit, in der Mitte schlank, gerieft."""
    n = je(voll=26, pc=16, q=10, pcf=7, qf=5) / max(S.q, 1e-6); m = dreh(spline([(r * 2.6, -.1), (r * 1.7, h * .06), (r * 1.05, h * .20), (r * .70, h * .46), (r * .95, h * .72), (r * 1.7, h * .90), (r * 3.0, h * 1.02)], je(voll=6, pc=4, q=2, pcf=1, qf=1)), n, 'eis', None, laengs=True); w = np.arctan2(m.P[:, 2], m.P[:, 0]); y = m.P[:, 1]; q = np.hypot(m.P[:, 0], m.P[:, 2]); f = 1 + .13 * np.abs(np.sin(w * 3.5 + .5 * np.sin(y + seed))) + .10 * np.sin(y * 2.3 + seed) * np.cos(w + seed); m.P[:, [0, 2]] *= f[:, None]; m.P[:, 0] += .18 * np.sin(y * .7 + seed); m.P[:, 2] += .18 * np.cos(y * .6 + seed)
    m.N = normalen(m.P, m.F); s_ = (m.N * (m.P - A3(0, 0, 0) * 1) * [1, 0, 1]).sum(); m.N = m.N if s_ > 0 else -m.N; m.U = uv('eis', y, w * r * 1.2, .3, je(voll=.4, pc=.3, q=.2, pcf=.1, qf=.1)); m.C = np.clip(rampe(list(BLAU[1:]), .30 + .55 * np.abs(np.sin(w * 3.5 + .5 * np.sin(y + seed))) + .15 * rauschen(m.P, .8, seed, 2)), 0, 1); a += m.stoff('eis').t(*p); g = rng(seed)
    for i in range(je(voll=7, pc=6, q=4, pcf=2, qf=0)): w = g.uniform(0, TAU); d = r * g.uniform(1.7, 2.5); a += zapfen(g.uniform(.3, .9) * min(1, h / 5), g.uniform(.06, .12), seed + i).r(180, 0, 0).t(p[0] + np.cos(w) * d, p[1] - .03, p[2] + np.sin(w) * d)


@modell('Hoehlensaeule', 'Eissäule 4 m', GH, stufen=2, ao=.5, note='Verwachsener Tropfstein aus Eis vom Boden bis zur Decke (4,1 m), Bodenzapfen ringsum; Ø 2 m am Fuß, 0,7 m in der Mitte')
def hoehlensaeule(a): saeule_(a, A3(0, 0, 0), 4.1, .42, 8860); leuchtdruse(a, (.75, 0, .45), .5, 8861)


@modell('Hoehlenzapfen', 'Deckenzapfen (Gruppe)', GH, stufen=2, ao=.3, boden=False, note='Aufhängung y = 0, hängt 1,6 m; Leuchtspitzen, tropft')
def hoehlenzapfen(a):
    g = rng(8870); a += rundhaube(.80, .26, 8871, .05, .10, je(voll=24, pc=15, q=9, pcf=6, qf=5), 3, wild=.5).r(180, 0, 0).t(0, .06, 0)
    for i in range(je(voll=15, pc=12, q=8, pcf=5, qf=4)): w = i * 2.4; r = .20 * np.sqrt(i); a += zapfen((1.6 - .55 * r) * g.uniform(.45, 1.), .16 - .05 * r, 8872 + i).t(np.cos(w) * r, -.14, np.sin(w) * r)
    if nah(): p = (0, -1.45, 0); a.teil(eiskristall(.045, .30, 8890, 6, (0, 0), 'aqua', CY3).r(180, 0, 0).t(0, -1.25, 0), (0, -1.3, 0), pulst(.08, 3)); a.teil(kugel(.02, 6 / S.q, 'weiss', '#d8f6ff', sy=1.7).stoff('aqua').t(*p), p, Motion('tropfen', bob=1.1, bob_c=4, smin=.6))


@modell('Bodenzapfen', 'Bodenzapfen (Gruppe)', GH, stufen=2, ao=.35, note='Sieben Eisstacheln, bis 1,9 m hoch, Fuß im Schnee; Ø 1,8 m')
def bodenzapfen(a):
    g = rng(8895); a += rundhaube(.95, .16, 8896, .04, .05, je(voll=26, pc=16, q=9, pcf=6, qf=5), 3, wild=.5).t(0, -.04, 0)
    for i in range(je(voll=10, pc=9, q=7, pcf=5, qf=4)): w = i * 2.4; r = .24 * np.sqrt(i); a += zapfen((1.9 - 1.0 * r) * g.uniform(.6, 1.), .20 - .07 * r, 8897 + i).r(180, 0, 0).r(g.uniform(-6, 6), 0, g.uniform(-6, 6)).t(np.cos(w) * r, -.03, np.sin(w) * r)


@modell('Hoehlenkristalle', 'Leuchtkristalle, cyan', GH, stufen=2, ao=.35, note='Große Kristallgruppe, atmet, Funken steigen; Ø 2 m, 2,1 m hoch')
def hoehlenkristalle(a): leuchtdruse(a, (0, 0, 0), 2.0, 8910); _krkranz(a, 8911)
@modell('Hoehlenkristalle_violett', 'Leuchtkristalle, violett', GH, stufen=2, ao=.35, note='Wie die cyanen, violett; Ø 2 m, 2,1 m hoch')
def hoehlenkristalle_v(a): leuchtdruse(a, (0, 0, 0), 2.0, 8915, True, 2); _krkranz(a, 8916)
def _krkranz(a, seed):
    g = rng(seed); a += rundhaube(.95, .14, seed, .04, .05, je(voll=26, pc=16, q=9, pcf=6, qf=5), 3, wild=.5).t(0, -.05, 0)
    for i in range(je(voll=9, pc=7, q=5, pcf=3, qf=2)): w = i * 2.4 + .5; a += eiskristall(g.uniform(.06, .12), g.uniform(.35, .85), seed + 2 + i, 6, (g.uniform(-22, 22), g.uniform(-22, 22)), 'eis').t(np.cos(w) * .72, -.02, np.sin(w) * .72)
    if nah(): funken(a, [(.5 * np.cos(i * 2.4), .6, .5 * np.sin(i * 2.4)) for i in range(5)], 1.6, 3, .02)


@modell('Eisgeode', 'Eisgeode', GH, stufen=2, ao=.5, note='Aufgebrochene Felskugel, innen mit violetten und cyanen Kristallen ausgekleidet, Licht pulsiert; 2,2 × 1,5 × 2,1 m')
def eisgeode(a):
    nu, nv = je(voll=44, pc=26, q=15, pcf=8, qf=7), je(voll=20, pc=12, q=7, pcf=4, qf=3); w = np.linspace(0, TAU, nu + 1); v = np.linspace(.0, .56, nv + 1) * np.pi; W, V = np.meshgrid(w, v, indexing='ij'); zack = 1 + 0 * W; d = np.stack([np.sin(V) * np.cos(W), np.sin(V) * np.sin(W), -np.cos(V) * zack], -1)
    r = 1.05 + .10 * rauschen(d.reshape(-1, 3), 2.0, 8920, 3).reshape(W.shape); r[-1] = r[0]; A_ = d * r[..., None]; I = d * (r[..., None] - .15); j_ = (.10 * np.sin(w * 7 + 1) + .07 * np.sin(w * 11) + .05 * np.sin(w * 3))[:, None] * np.clip((v - 1.35) / .4, 0, 1)[None]; A_[..., 2] += j_; I[..., 2] += j_ * .8; m = _netz(A_, nu + 1, nv + 1, 'stein', 6.6, 2, skal=.4); s = 1 if (m.N * m.P).sum() > 0 else -1; m = m if s > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1]); m.C = np.clip(rampe([FELS[1], FELS[0], '#c4cce0'], .5 + .5 * rauschen(m.P, 1.8, 8921, 2)), 0, 1); q = _netz(I, nu + 1, nv + 1, 'eis', 6, 2, skal=.4); s = -1 if (q.N * q.P).sum() > 0 else 1; q = q if s > 0 else M(q.P, -q.N, q.U, q.C, q.G, q.F[:, ::-1]); q.C = np.tile(lin('#7c64d8'), (len(q.P), 1)); rd = _netz(np.stack([A_[:, -1], I[:, -1]], 1), nu + 1, 2, 'eisstein', 6, .2); rd = rd if rd.N[:, 2].sum() > 0 else M(rd.P, -rd.N, rd.U, rd.C, rd.G, rd.F[:, ::-1]); rd.C = np.clip(rampe(['#5c5480', '#a49cd0', '#e8e0ff'], .5 + .5 * rauschen(rd.P, 5, 8929, 2)), 0, 1)
    K = lambda x: x.r(-28, 0, 0).t(0, 1.02, -.1); a += K(m + q + rd); g = rng(8922); H, B = M(), M()
    for i in range(je(voll=64, pc=46, q=24, pcf=10, qf=6)):
        z = np.arccos(1 - g.uniform(0, 1.12)); w = g.uniform(0, TAU); n = A3(np.sin(z) * np.cos(w), np.sin(z) * np.sin(w), -np.cos(z)); kk = eiskristall(g.uniform(.05, .12), g.uniform(.18, .62) * (.6 + .4 * np.sin(z)), 8923 + i, 6, (0, 0), 'lila' if i % 3 else 'aqua', VI3 if i % 3 else CY3); e = -n; B_ = np.stack([norm(np.cross(e, [.3, .1, .9])), e, np.cross(norm(np.cross(e, [.3, .1, .9])), e)], 1); kk = kk.mat(B_).t(*(n * .90)); H = H + kk
    regt(a, K(H), (0, 1.0, -.1), pulst(.012, 3)); a.licht.append((0, 1.2, .6)); a += schneelauf([(np.cos(w) * .75, -.02, np.sin(w) * .65) for w in np.linspace(0, TAU, je(voll=18, pc=12, q=8, pcf=6, qf=5))], .42, .30, 8990, 2, .4, .3)
    if nah(): funken(a, [(.3 * i - .6, 1.1, .5) for i in range(5)], 1.3, 3, .018)


@modell('Eisvorhang', 'Eisvorhang', GH, stufen=2, ao=.4, boden=False, note='Gefrorener Schleier zum Teilen von Gängen: 4,6 m breit, Aufhängung y = 0, hängt bis 3,2 m, in der Mitte 1,6 m breiter Durchgang; beidseitig')
def eisvorhang(a):
    nx, ny = je(voll=70, pc=44, q=24, pcf=12, qf=9), je(voll=16, pc=10, q=6, pcf=3, qf=2); x = np.linspace(-2.3, 2.3, nx + 1); g = rng(9000); l = np.clip(.75 + 1.05 * np.clip((np.abs(x) - .75) * 2.4, 0, 1) + .35 * np.sin(x * 7) * np.sin(x * 3 + 1) + .3 * np.clip(np.abs(x) - 1.2, 0, 2), .25, 3.2) * 1.18; v = np.linspace(0, 1, ny + 1); X, V = np.meshgrid(x, v, indexing='ij'); d = (.17 + .10 * np.sin(X * 6.1) ** 2) * (1 - V ** 2 * .9)
    for s in (-1, 1): P = np.stack([X, -V * l[:, None], s * d + .28 * np.sin(X * 1.5) + .06 * np.sin(X * 9 + V * 3) * V], -1); m = eishaut(P, 9001, ('#1c6cb4', '#58b4e4', '#b4e8fa', '#ffffff'), 'eis', um=(0, -1, 40 * s), mulden=np.clip(.30 + .35 * np.sin(X * 6.1 + 1.5) ** 2 + .3 * V, 0, 1), skal=.3); a += m
    for i in range(je(voll=30, pc=20, q=11, pcf=5, qf=0)): q = int(g.integers(1, nx)); a += zapfen(g.uniform(.2, .6), .05, 9002 + i).t(x[q], -l[q] + .12, .28 * np.sin(x[q] * 1.5))
    if nah(): glitzer(a, [(-1.8, -1.4, .4), (1.6, -1.0, .4), (.4, -.5, .4)], .03, -.1 if False else .08, 9040)


@modell('Hoehlenteich', 'Leuchtender Höhlenteich', GH, stufen=2, ao=.35, note='Offenes Wasser zwischen Eiskante und Sinterstufen, Leuchtalgen glimmen, Ringe laufen; 4,4 × 3,4 m, nicht begehbar')
def hoehlenteich(a):
    n = je(voll=60, pc=36, q=20, pcf=12, qf=9); w = np.linspace(0, TAU, n + 1); r = 1 + .14 * np.sin(3 * w + 1) + .07 * np.sin(5 * w); r[-1] = r[0]; rg = lambda q, y: np.stack([np.cos(w) * 2.0 * r * q, 0 * w + y, np.sin(w) * 1.5 * r * q], -1)
    P = np.stack([rg(q, y) for q, y in ((1.14, -.05), (1.08, .13), (1.0, .18), (.94, .12), (.91, -.02), (.86, -.10))], 1) if nah() else np.stack([rg(q, y) for q, y in ((1.14, -.05), (1.02, .17), (.90, -.05))], 1); m = eishaut(P, 9050, ('#58b4e4', '#b4e8fa', '#ffffff'), 'eis', um=(0, 30, 0), mulden=np.clip(.45 + .4 * rauschen(P.reshape(-1, 3), 2, 9051, 2).reshape(P.shape[:2]), 0, 1), skal=.3); a += m
    b = nach_oben(_netz(np.stack([rg(q, .07) for q in (.92, .55, .02)], 1), n + 1, 3, 'eis', 9, 2, skal=.2)); q = np.hypot(b.P[:, 0] / 2, b.P[:, 2] / 1.5); b.C = np.clip(rampe(['#58f0f0', '#1c8cc8', '#0c3c80'], q), 0, 1); a += b.stoff('aqua')
    if nah():
        for i, (x, z) in enumerate(((-.6, .2), (.8, -.3), (.1, .7))): p = (x, .085, z); a.teil(dreh([(.16, 0), (.18, .01), (.20, 0)], je(voll=26, pc=16, q=10) / S.q, 'weiss', '#c8fcff', hart=180, laengs=False).t(*p), p, Motion('starr', smin=.25, smax=1.8, s_c=4 + i, sy=0, ph=i / 3))
        funken(a, [(1.2 * np.cos(i * 2.4), .1, .8 * np.sin(i * 2.4)) for i in range(6)], 1.2, 2, .018)
    a.licht.append((0, .5, 0)); a += druse([(-1.9, -1.1, .12, .8, 10), (-2.1, -.8, .08, .5, 20), (1.9, 1.0, .10, .6, 14)], seed=9060)


# ================================================================ Eingang
@modell('Hoehleneingang', 'Eishöhle: Eingang im Gletscherhügel', GH, stufen=2, ao=.8, note='Felsen und Eis türmen sich zu einem Hügel, Zapfen hängen wie Zähne im Maul, blaues Licht aus der Tiefe, zwei Runensteine. Tor hinten bei z = −3 (y = 0) nach −z passt an Gang oder Rampe; davor Schneerampe')
def hoehleneingang(a):
    C, R, U = gangnetz(a, lambda s: (A3(0, 0, 3.4 - 6.4 * s), A3(1, 0, 0), A3(0, 1, 0)), 6.4, 9100, 0, amp=.20, tiefe=.10); rippe(a, C[0], R[0], U[0], 9101, .62); rippe(a, C[-1], R[-1], U[-1], 9102); deckenzapfen(a, C, R, U, je(voll=20, pc=14, q=7, pcf=8, qf=6), 9103, (.3, .9)); g = rng(9104)
    for i in range(je(voll=17, pc=13, q=9, pcf=7, qf=5)): t = .24 + .52 * i / je(voll=16, pc=12, q=8, pcf=6, qf=4); x, y = torbogen(t, aussen=-.02); a += zapfen(g.uniform(.45, 1.25) * (.6 + .5 * abs(2 * t - 1)), g.uniform(.09, .16), 9110 + i).t(x, y + .10, 3.75)
    B = [(-4.1, 1.9, 1.9, 1.9, 2.7, 2.1), (4.2, 1.7, 2.0, 1.9, 2.5, 2.0), (-3.3, 4.6, .8, 2.0, 1.7, 2.6), (3.4, 4.5, .7, 2.0, 1.6, 2.5), (0, 5.75, .9, 2.8, 1.35, 2.6), (-4.3, 1.8, -1.9, 2.1, 2.7, 2.3), (4.4, 1.7, -2.0, 2.0, 2.6, 2.2), (0, 5.85, -1.9, 3.4, 1.4, 2.0), (-5.9, .8, 1.2, 1.3, 1.5, 1.6), (6.0, .7, .9, 1.2, 1.4, 1.5)]
    for i, (x, y, z, rx, ry, rz) in enumerate(B): a += _tunnelfrei(klotz((rx, ry, rz), 9130 + i, je(voll=20, pc=16, q=12, pcf=8, qf=7), *((FELS, FELS2)[i % 2]), stoff='stein', schnitt=(.80, .95), fase=.05, moos=SCHNEE, mh=.42, moosdick=.16).t(x, y, z))
    for i, (x, y, z, q, h) in enumerate(((-2.95, 0, 4.2, .42, 2.4), (-3.6, 0, 4.6, .28, 1.5), (3.0, 0, 4.3, .40, 2.1), (3.6, 0, 4.7, .26, 1.3), (-1.9, 6.6, 1.6, .30, 1.5), (1.4, 6.8, 1.2, .36, 1.9), (2.1, 6.5, 1.7, .22, 1.1))): a += eiskristall(q, h, 9150 + i, 6, (6 * (-1) ** i, -5 if x < 0 else 5), 'eis').t(x, y - .1, z)
    nt = je(voll=44, pc=28, q=16, pcf=9, qf=7); t = np.linspace(0, 1, nt + 1); ri = np.array([.1, .55, 1.1, 1.75, 2.3]) if nah() else np.array([.1, 1.1, 2.2]); P = np.stack([np.concatenate([torbogen(t, aussen=q), np.full((nt + 1, 1), 3.35 - .16 * q * q)], 1) for q in ri], 1); n = rauschen(P.reshape(-1, 3), 1.1, 9105, 2).reshape(P.shape[:2]); P[..., 2] += .22 * n; P[0, :, 1] -= .2; P[-1, :, 1] -= .2   # Kragen aus Firneis schließt die Fugen zwischen Tor und Felsen
    a += eishaut(P, 9106, BLAU[1:], 'eis', um=(0, 2, 60), mulden=np.clip(.45 + .35 * n + .25 * ri[None] / 2.3, 0, 1), skal=je(voll=.24, pc=.16, q=.10, pcf=.08, qf=.08))
    leuchtdruse(a, (-2.0, .1, 1.2), .9, 9160); leuchtdruse(a, (2.1, .1, -.8), 1.0, 9161, True, 2)
    for s in (-1, 1): m, r = menhir(2.3, .85, .5, 9170 + s, (3 + s, 6, 9 - s), FELS, 1, glyph=.36); k = lambda q: q.r(0, -s * 16, 0).t(s * 3.7, 0, 6.3); a += k(m); regt(a, k(r), (s * 3.7, 1.3, 6.3), pulst(.006, 3, ph=s * .25))
    for i, (x, z, q, h, o) in enumerate(((-5.4, 3.6, 1.8, .8, .7), (5.6, 3.5, 1.7, .7, .7), (-5.6, -2.6, 2.0, .9, .8), (5.7, -3.0, 1.9, .8, .8), (0, -3.9, 2.4, .0, .5))): a += rundhaube(q, h, 9180 + i, .06, .04, je(voll=34, pc=20, q=12, pcf=7, qf=6), je(voll=6, pc=4, q=3, pcf=2, qf=2), oval=o, wild=.4).t(x, -.1, z) if h else M()
    a += _netzboden(5.0, 3.4, 7.2, 9190)
    if nah(): riesel(a, [(-.8, 4.2, 3.9), (1.3, 4.1, 3.9)], 4.0, 9191); p = (0, .3, 3.0); glitzer(a, [(-2.6, 2.0, 4.6), (2.8, 1.8, 4.7), (1.5, 7.6, 1.4)], .035, .12, 9192)


def _netzboden(b, z0, z1, seed): x, z = np.linspace(-b / 2, b / 2, 5), np.linspace(z0, z1, 4); X, Z = np.meshgrid(x, z, indexing='ij'); n = nach_oben(_netz(np.stack([X, .04 + .01 * np.cos(X) - .05 * (Z > z1 - .1), Z], -1), 5, 4, 'schnee', b, z1 - z0, skal=.3)); n.C = np.clip(rampe(BODEN, .7 + .3 * rauschen(n.P, .8, seed, 2)), 0, 1); return n
def _tunnelfrei(m):
    """Punkte, die in den Gang ragen würden, nach außen vor die Wand schieben."""
    x, y = m.P[:, 0], m.P[:, 1]; b = TW_ / 2 + 1.05; h = TH_ + 1.05; r = np.sqrt((x / b) ** 2 + (np.maximum(y, 0) / h) ** 2); w = (r < 1.) & (m.P[:, 2] < 5); k = np.where(w, 1 / np.maximum(r, .35), 1.); m.P[:, 0] *= k; m.P[:, 1] = np.where(w, y * k, y); return m


# ================================================================ Gefrorene Kreaturen und Fundstücke
@modell('Frostmammut', 'Mammut im Eis', GH, stufen=2, ao=.55, note='Ein Mammut, halb aus dem Gletscherblock geschmolzen: Kopf, Rüssel, Stoßzähne und Vorderbeine ragen heraus, das Auge glimmt; 6,4 × 5,6 × 4,8 m, Blick nach +z')
def frostmammut(a):
    def f(P):
        s = P.copy(); s[:, 0] = np.abs(s[:, 0]); d = D.ellipsoid(P, (0, 2.55, -1.5), (1.15, 1.25, 1.9)); d = D.smin(d, D.ellipsoid(P, (0, 3.35, -.35), (.80, .72, .85)), .35); d = D.smin(d, D.ellipsoid(P, (0, 3.45, .75), (.68, .82, .66)), .25); d = D.smin(d, D.ellipsoid(P, (0, 4.12, .62), (.40, .34, .40)), .2); d = D.smin(d, D.ellipsoid(s, (.36, 3.0, 1.05), (.32, .42, .36)), .15)
        R_ = [(0, 3.02, 1.32, .36), (0, 2.45, 1.70, .28), (0, 1.80, 1.85, .225), (0, 1.15, 1.80, .185), (0, .62, 1.92, .16), (0, .42, 2.25, .135), (.04, .58, 2.50, .11)]; d = D.smin(d, kette_(P, R_, .06), .14)
        d = D.smin(d, D.cone(s, A3(.62, 2.2, -.35), A3(.60, 1.05, .10), .50, .34), .25); d = D.smin(d, D.cone(s, A3(.60, 1.1, .10), A3(.60, .22, .05), .33, .37), .12); d = D.smax(d, -(P[:, 1] - .02), .03); d = D.smin(d, D.ellipsoid(s, (.84, 3.40, .42), (.12, .50, .40), D.rot(0, 28, -14)), .08)
        zot = np.abs(rauschen(P * [2.4, .55, 2.4], 1.9, 9200, 2)) * .10 + .05 * np.abs(rauschen(P * [3, .5, 3], 4.0, 9201, 1)); return d + zot * np.clip((P[:, 1] - .3) * 1.2, 0, 1) * np.where(P[:, 2] > 1.35, .35, 1) - .05
    m = formteil(f, (-1.9, -.1, -2.4), (1.9, 4.7, 2.8), .055, 30000, 'fell', None, pc=.26, q=.16) if nah() else formteil(f, (-1.9, -.1, -2.4), (1.9, 4.7, 2.8), .055, 30000, 'fell', None); m.U = uv('fell', m.P[:, 1] * 1.0, np.arctan2(m.P[:, 0], m.P[:, 2] + .6) * 1.2 + 9, .1, je(voll=.5, pc=.35, q=.25, pcf=.12, qf=.12)); h = .42 + .25 * m.N[:, 1] + .35 * rauschen(m.P * [1.6, .5, 1.6], 1.6, 9202, 3); m.C = np.clip(rampe(['#5c3c30', '#94644c', '#cc9870', '#f0d0a4'], np.clip(h, 0, 1)) * 1.25, 0, 1.4); a += schneepolster(m, .72, .06, 9203, 1.6) if S.art in ('voll', 'pc') else m
    for s in (-1, 1): a += horn([(s * .40, 2.72, 1.45), (s * .72, 2.0, 2.05), (s * 1.12, 1.35, 2.75), (s * 1.35, 1.25, 3.45), (s * 1.22, 1.65, 3.95), (s * .85, 2.10, 4.05)], .185, 9205 + s, 18, 26, ['#a07c58', '#e0c090', '#fff4dc', '#ffffff'], .08, .05)
    if nah():
        for s in (-1, 1): a.teil(kugel(.075, je(voll=14, pc=9, q=6) / S.q, 'weiss', '#8ff6ff').stoff('aqua').t(s * .60, 3.42, 1.12), (s * .60, 3.42, 1.12), pulst(.25, 3)); a += rohr([(s * .55, 3.56, 1.16), (s * .66, 3.50, 1.08), (s * .70, 3.40, .98)], .05, 6, 'fell', '#7c5440')
        for s in (-1, 1): a += sum((quader(.15, .11, .10, 'knochen', .03 if pc_() else 0, 0, '#e8dcc0').t(s * .60 + (i - 1) * .19, .09, .42 - .05 * abs(i - 1)) for i in range(3)), M())
    # Eisblock: große Kristallflächen hinter der Schulter, gesplitterter Rand
    E = [(0, 2.3, -2.2, 2.6, 2.6, 1.7), (-2.0, 1.7, -1.1, 1.0, 2.0, 1.2), (2.0, 1.6, -1.2, 1.0, 1.9, 1.2), (0, 4.4, -1.6, 1.6, .75, 1.3)]
    for i, (x, y, z, rx, ry, rz) in enumerate(E): a += klotz((rx, ry, rz), 9210 + i, je(voll=20, pc=17, q=12, pcf=8, qf=7), '#d0f0fe', '#3c94d4', stoff='eis', schnitt=(.80, .95), fase=.06, moos=SCHNEE, mh=.62, moosdick=.14).t(x, y, z)
    K = [(-1.5, 0, .1, .34, 2.6, 14), (1.5, 0, .0, .36, 2.3, -14), (-2.3, 0, .2, .26, 1.6, 22), (2.3, 0, .1, .24, 1.5, -22), (-1.25, 3.5, -.6, .24, 1.5, 24), (1.25, 3.5, -.7, .24, 1.4, -24), (-.5, 4.6, -.9, .22, 1.0, 8), (.6, 4.6, -1.0, .20, .9, -12), (-2.9, 0, -.9, .30, 1.4, 26), (2.9, 0, -1.0, .30, 1.5, -26)]
    for i, (x, y, z, r, h, n) in enumerate(K): a += eiskristall(r, h, 9220 + i, 6, (10, n), 'eis').t(x, y, z)
    a.licht += [(0, 2.0, .6)]; g = rng(9230)
    for i in range(je(voll=11, pc=8, q=5, pcf=2, qf=0)): q = g.uniform(.15, .42); w = g.uniform(0, np.pi); a += klotz((q, q * .6, q * .8), 9231 + i, 8, '#e0f6ff', '#7cc4ec', stoff='eis', g=2).r(g.uniform(-20, 20), g.uniform(0, 360), 0).t(np.cos(w) * g.uniform(1.6, 2.9), .08, .7 + np.sin(w) * 1.6)
    for i, (x, z, r, h) in enumerate(((-1.8, 1.2, 1.2, .3), (1.9, 1.0, 1.2, .3), (0, -3.6, 1.9, .5))): a += rundhaube(r, h, 9250 + i, .05, .04, je(voll=28, pc=17, q=10, pcf=6, qf=5), 3, oval=.7, wild=.4).t(x, -.06, z)
    if nah(): tropfen_(a, [(.86, 2.02, 4.0)], 1.95, 9260); glitzer(a, [(-1.6, 2.4, .5), (1.7, 2.1, .4), (0, 5.2, -1.0)], .035, .12, 9261)


@modell('Eisschatz', 'Schatz im Eis', GH, stufen=2, ao=.45, note='Truhe, Krone und Schwert, halb im Block eingefroren, Münzen davor, goldener Schimmer; 2,4 × 1,8 × 1,7 m')
def eisschatz(a):
    a += klotz((1.15, .62, .70), 9300, je(voll=18, pc=15, q=11, pcf=8, qf=7), '#d0f0fe', '#3c94d4', stoff='eis', schnitt=(.80, .95), fase=.05).t(0, .52, -.35); a += kistchen(.95, .52, .62, 9301, HOLZ, ROT).r(-10, 12, 6).t(-.15, .13, .34); a += eiskristall(.22, 1.5, 9302, 6, (-6, 12), 'eis').t(-.9, 0, -.4) + eiskristall(.18, 1.2, 9303, 6, (-4, -14), 'eis').t(.95, 0, -.5) + eiskristall(.12, .8, 9304, 6, (8, -22), 'eis').t(1.15, 0, .1)
    a += rohr([(.50, .20, .30), (.86, 1.52, .34)], 1., quer=recht2d(.10, .022), stoff='metall', c='#dfe8f8', g=.95, up=(0, 0, 1), runde=False) + rohr([(.70, 1.46, .32), (1.00, 1.38, .34)], .03, 7, 'metall', GOLD, 1.) + rohr([(.86, 1.42, .33), (.93, 1.66, .39)], .024, 7, 'leder', GURT) + kugel(.045, 9 / max(S.q, 1e-6), 'metall', GOLD, 1.).t(.94, 1.70, .40) if nah() else M()
    if nah():
        k = je(voll=24, pc=15, q=10); a += (dreh([(.15, 0), (.155, .07), (.14, .07), (.135, 0)], k / S.q, 'metall', GOLD, 1.) + sum((rohr([(np.cos(w) * .148, .06, np.sin(w) * .148), (np.cos(w) * .165, .15, np.sin(w) * .165)], lambda t: .022 * (1 - .8 * t), 5, 'metall', GOLD, 1.) for w in np.linspace(0, TAU, 8)[:-1]), M())).r(-4, 0, 10).t(-.18, .75, .30); g = rng(9305)
        a += sum((dreh([(.055, 0), (.055, .014), (0, .016)], 9 / S.q, 'metall', '#ffd868', 1., laengs=False).r(g.uniform(-20, 20), 0, g.uniform(-20, 20)).t(g.uniform(-.9, .8), .03 + .03 * (i % 3), g.uniform(.45, 1.0)) for i in range(je(voll=26, pc=16, q=7))), M()); glitzer(a, [(-.1, .95, .45), (.3, .1, .8), (-.5, .1, .75), (.9, 1.7, .45)], .035, .15, 9306, '#fff0a8')
    a += sum((klotz((q, q * .7, q * .8), 9310 + i, je(voll=11, pc=9, q=8, pcf=6, qf=6), '#d8f4fe', '#58acdc', stoff='eis', g=2).r(0, 70 * i, 12).t(x, q * .35, z) for i, (x, z, q) in enumerate(((-.78, .45, .26), (.52, .52, .22), (.12, .72, .16), (.95, .25, .30)))), M()); a.licht.append((0, .9, .6)); a += rundhaube(1.25, .12, 9307, .04, .04, je(voll=28, pc=17, q=10, pcf=6, qf=5), 3, oval=.75).t(0, -.05, .25)


@modell('Hoehlenmalerei', 'Leuchtende Höhlenmalerei', GH, stufen=2, ao=.35, note='Glatte Felswand mit glimmenden Ritzbildern: Mammutjagd, Hirsche, Sonne, Handabdrücke; das Licht wandert; 3,8 × 0,7 × 2,9 m, Vorderseite +z')
def hoehlenmalerei(a):
    a += klotz((1.95, 1.5, .34), 9320, je(voll=20, pc=16, q=12, pcf=8, qf=7), FELS2[0], FELS2[1], stoff='stein', schnitt=(.84, .96), fase=.05, schief=.05, moos=SCHNEE, mh=.62, moosdick=.10).t(0, 1.35, 0); a += platte(np.array([(-1.62, .35), (1.55, .28), (1.66, 1.5), (1.40, 2.45), (-.2, 2.58), (-1.5, 2.40), (-1.72, 1.4)]), .10, .03 if pc_() else 0, 'stein', '#7888b4', unten=False).t(0, 0, .27)
    if fern(): return
    Z = .385; st = lambda L, b=.032: striche_([(x0, y0, x1, y1) for x0, y0, x1, y1 in L], b)
    mam = [(-1.15, 1.30, -1.22, .78), (-.95, 1.25, -.98, .78), (-.55, 1.25, -.50, .78), (-.38, 1.32, -.32, .78), (-1.25, 1.42, -1.02, 1.72), (-1.02, 1.72, -.62, 1.80), (-.62, 1.80, -.38, 1.68), (-.38, 1.68, -.22, 1.92), (-.22, 1.92, -.02, 1.82), (-.02, 1.82, .02, 1.52), (.02, 1.52, .0, 1.05), (.0, 1.05, .12, .92), (-.05, 1.45, .22, 1.22), (.22, 1.22, .34, 1.40), (-1.25, 1.42, -1.15, 1.30), (-1.0, 1.22, -.5, 1.22), (-.25, 1.35, -.10, 1.50)]
    hir = lambda x, y, s: [(x + p * s, y + q * s, x + u * s, y + v * s) for p, q, u, v in ((-.25, 0, .15, .04), (-.22, 0, -.28, -.30), (-.12, 0, -.10, -.30), (.08, .02, .06, -.28), (.14, .03, .20, -.28), (.15, .04, .28, .24), (.28, .24, .40, .20), (.27, .25, .20, .46), (.22, .38, .10, .44), (.30, .25, .36, .48), (.34, .40, .46, .46))]
    men = lambda x, y: [(x, y, x, y + .22), (x, y, x - .07, y - .18), (x, y, x + .08, y - .17), (x, y + .17, x - .12, y + .24), (x - .20, y + .14, x - .05, y + .36)]
    so = [(1.0 + np.cos(w) * .16, 2.05 + np.sin(w) * .16, 1.0 + np.cos(w) * .28, 2.05 + np.sin(w) * .28) for w in np.linspace(0, TAU, 9)[:-1]]; ri = [(1.0 + np.cos(w) * .10, 2.05 + np.sin(w) * .10, 1.0 + np.cos(v) * .10, 2.05 + np.sin(v) * .10) for w, v in zip(np.linspace(0, TAU, 9)[:-1], np.linspace(0, TAU, 9)[1:])]
    a.teil(st(mam).t(0, 0, Z), (0, 1.4, Z), pulst(.006, 3)); a.teil(st(so + ri + men(.62, .72) + men(.92, .66), .028).t(0, 0, Z), (.9, 1.4, Z), pulst(.006, 3, ph=.33)); a.teil(st(hir(1.05, 1.30, .62) + hir(-.95, 2.15, .48), .026).t(0, 0, Z), (0, 1.8, Z), pulst(.006, 3, ph=.66)); a.licht.append((0, 1.4, 1.0))
    for x, y in ((.45, 2.22), (.40, .48), (1.38, .72)) if pc_() else (): a += (sum((rohr([(0, 0, 0), (np.sin(w) * .10, np.cos(w) * .10, 0)], .013, 4, 'weiss', CYAN) for w in (-.7, -.3, .05, .4)), M()) + kugel(.045, 7 / S.q, 'weiss', CYAN).s_(1, 1, .3)).stoff('aqua').t(x, y, Z)
    if S.art != 'qf': a += rundhaube(1.6, .14, 9330, .04, .04, je(voll=26, pc=16, q=9), 3, oval=.5).t(0, -.05, .35)


def striche_(L, b): return SI.striche(L, b, .02, CYAN)


@modell('Knochenhaufen', 'Knochenhaufen', GH, stufen=2, ao=.5, note='Rippen, Schenkel, Schädel und Geweih, überfroren; 2 × 1,6 × 0,8 m')
def knochenhaufen(a):
    g = rng(9340); a += rundhaube(1.05, .30, 9341, .05, .05, je(voll=30, pc=18, q=10, pcf=7, qf=5), 4, oval=.8, wild=.5).t(0, -.06, 0); m = M()
    for i in range(je(voll=20, pc=14, q=8, pcf=4, qf=3)):
        l = g.uniform(.35, .8); r = g.uniform(.03, .055); k = rohr([(-l / 2, 0, 0), (0, .02, .01), (l / 2, 0, 0)], lambda t: r * (.75 + 1.4 * abs(2 * t - 1) ** 4), je(voll=9, pc=7, q=5, pcf=3, qf=3), 'knochen'); w = g.uniform(0, TAU); q = g.uniform(0, .75); m = m + knochenton(k, 9342 + i, f=3).r(g.uniform(-30, 30), g.uniform(0, 360), g.uniform(-28, 28)).t(np.cos(w) * q, .22 - .15 * q + .02 * i * (1 - q), np.sin(w) * q * .8)
    for i in range(je(voll=5, pc=4, q=3, pcf=0, qf=0)): A = spline([(0, 0, 0), (.12, .38, .1), (.0, .70, .25), (-.28, .86, .38)], je(voll=5, pc=3, q=2)); m = m + knochenton(rohr(A, lambda t: .035 * (1.1 - .6 * t), 6, 'knochen'), 9370 + i, f=3).r(0, -40 + 34 * i, 0).t(-.35 + .16 * i, .12, -.25)
    def f(P): s = P.copy(); s[:, 0] = np.abs(s[:, 0]); d = D.smin(D.ellipsoid(P, (0, .16, -.05), (.15, .14, .17)), D.cone(P, A3(0, .12, .08), A3(0, .05, .36), .10, .055), .05); d = D.smax(d, -D.sphere(s, (.085, .17, .10), .05), .015); return D.smax(d, -D.ellipsoid(P, (0, .10, .37), (.035, .04, .05)), .01)
    m = m + knochenton(formteil(f, (-.2, -.02, -.25), (.2, .35, .45), .014, 4000, pc=.14, q=.08), 9380, f=3).r(-14, 25, 0).t(.30, .26, .38); a += m; a += geweih(.6, 9381, brett=False).r(-60, 25, 0).t(.24, .48, .30) if nah() else M(); a += druse([(-.7, .3, .07, .5, 16), (-.85, .15, .05, .32, 24)], seed=9382)


@modell('Frostfackel', 'Blaue Eisfackel', GH, stufen=2, ao=.3, note='Eiserner Ständer mit kaltblauer Flamme für Höhlenwände und Kammern; 0,5 × 0,5 × 1,9 m')
def frostfackel(a):
    for i in range(3): w = i * TAU / 3; a += rohr(spline([(np.cos(w) * .24, 0, np.sin(w) * .24), (np.cos(w) * .08, .35, np.sin(w) * .08), (0, .8, 0)], 2), .02, je(voll=7, pc=6, q=4, pcf=3, qf=3), 'metall', EI, .7)
    a += rohr([(0, .5, 0), (0, 1.35, 0)], .026, je(voll=9, pc=7, q=5, pcf=4, qf=3), 'metall', EI, .7) + dreh([(.03, 1.30), (.13, 1.42), (.16, 1.55), (.13, 1.55), (.0, 1.42)], je(voll=18, pc=12, q=7, pcf=5, qf=4) / max(S.q, 1e-6), 'metall', EI, .7)
    for i in range(je(voll=3, pc=2, q=2, pcf=1, qf=1)): m = eisflamme(.42 - .07 * i, .10 - .015 * i, 9390 + i).t(.03 * np.cos(i * 2.1), 1.48, .03 * np.sin(i * 2.1)); regt(a, m, (0, 1.48, 0), flackert(.14, 17 + 4 * i, ph=i * .3))
    a.licht.append((0, 1.75, 0)); a += rundhaube(.30, .06, 9395, .02, .03, je(voll=16, pc=10, q=7, pcf=5, qf=4), 2).t(0, -.03, 0)
    if nah(): funken(a, [(0, 1.7, 0), (.05, 1.75, .03)], 1.0, 4, .016)


def eisflamme(h, r, seed): m = zunge(h, r, seed); m.C = np.clip(rampe(['#2c8cf0', '#7ce4ff', '#f4ffff'], np.clip(1 - (m.P[:, 1] - m.P[:, 1].min()) / h, 0, 1)), 0, 1); return m.stoff('aqua')
