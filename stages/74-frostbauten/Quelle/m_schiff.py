"""Wikingerlangschiff im Eis, dazu Schiffsteile für den Strand."""
from kern import *
from kern import _netz
from m_lager import _aussen


def rumpfform(L=18., B=2.45, H=1.55, kiel=.45):
    """Spanten eines Klinkerrumpfs: Funktion (u entlang −1..1, v 0 Kiel … 1 Reling) → Punkt der Steuerbordseite (z ≥ 0); x entlang."""
    def f(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); b = B * np.clip(1 - np.abs(u) ** 2.6, 0, 1) ** .62; auf = 1.55 * np.abs(u) ** 3.4 + 1.1 * np.clip(np.abs(u) - .82, 0, 1) ** 1.3 * 2.0; tief = kiel * 0 + 1.05 * np.abs(u) ** 4.5
        y = tief + (H + auf - tief) * v ** 1.35; z = b * np.sin(np.clip(v, 0, 1) * np.pi / 2) ** .82 * (1 + .06 * np.sin(np.pi * v)); return np.stack([u * L / 2, y, z], -1)
    return f


def rumpf(f, seite=1, nu=None, gaenge=7, dick=.045, u0=-1., u1=1., loch=None, c=(HOLZ, HOLZ_D, '#a07060')):
    """Geklinkerte Planken einer Seite: jeder Gang überlappt den unteren. loch(U, V) → True, wo Planken fehlen."""
    nu = nu or je(voll=64, pc=40, q=22, pcf=12, qf=8); m = M(); g = rng(int(7800 + seite))
    for i in range(gaenge):
        v0, v1 = i / gaenge, (i + 1.12) / gaenge if i < gaenge - 1 else 1.0; U = np.linspace(u0, u1, nu + 1); P0, P1 = f(U, np.full_like(U, v0)), f(U, np.full_like(U, v1)); N0 = np.cross(np.gradient(P1, axis=0), P1 - P0); N0 = norm(N0 + 1e-9); N0 = N0 * np.where(N0[:, 2:] < 0, -1, 1); N0[:, 2] = np.maximum(N0[:, 2], .15); N0 = norm(N0)
        a_ = P0 + N0 * dick * .9; b_ = P1 + N0 * dick * .15; ob = np.stack([a_, b_], 1); un = np.stack([P0, a_], 1) if nah() else None; ok = np.ones(nu, bool)
        if loch is not None: ok = ~loch((U[:-1] + U[1:]) / 2, (v0 + v1) / 2)
        for Q, h_ in ((ob, .24), (un, .05)):
            if Q is None: continue
            t = _netz(Q, nu + 1, 2, 'eiche', 18 * (u1 - u0) / 2, h_, skal=.9); F = t.F.reshape(-1, 3); k = np.repeat(ok, 2)[:len(F)] if len(F) == 2 * nu else np.ones(len(F), bool); F = F[k]; fn = np.cross(t.P[F[:, 1]] - t.P[F[:, 0]], t.P[F[:, 2]] - t.P[F[:, 0]]).sum(0) @ [0, -.3, 1]; F = F if fn > 0 else F[:, ::-1]; X = t.P * [1, 1, seite]; F = F if seite > 0 else F[:, ::-1]
            s = M(X, normalen(X, F), t.U, np.clip(np.tile(lin(c[(i * 2 + (seite > 0)) % len(c)]), (len(X), 1)) * (.80 + .35 * (i / gaenge)) * (1 + .10 * rauschen(X, 1.1, 7 + i, 2))[:, None], 0, 1), None, F); m = m + (s if Q is un and Q is not ob else s + M(s.P, -s.N, s.U, s.C * .72, None, s.F[:, ::-1]))
    return m


def drachenkopf(s=1., seed=1):
    """Geschnitzter Drachenkopf auf gebogenem Hals: Hals beginnt im Ursprung und steigt nach +x, +y."""
    A = spline([(0, 0, 0), (.34, .50, 0), (.42, 1.05, 0), (.25, 1.62, 0), (.30, 2.10, 0), (.58, 2.38, 0)], je(voll=8, pc=4, q=3, pcf=2, qf=2)); m = rohr(A, lambda t: .235 - .07 * t, je(voll=16, pc=10, q=7, pcf=5, qf=5) / max(S.q, 1e-6), 'eiche', HOLZ, zu=False)
    if nah():
        for i in range(je(voll=20, pc=16, q=9)): t = (i + .5) / je(voll=20, pc=16, q=9); p = bei(A, t); q = bei(A, min(1, t + .02)) - bei(A, max(0, t - .02)); n = norm(np.cross([0, 0, 1], q)); r = .235 - .07 * t; a_ = p + n * r * .9; m = m + facetten_([(a_ - norm(q) * .07 + A3(0, 0, .02), a_ + n * .16 + norm(q) * .03, a_ + norm(q) * .08), (a_ - norm(q) * .07 - A3(0, 0, .02), a_ + norm(q) * .08, a_ + n * .16 + norm(q) * .03)], ROT)
        for i in range(je(voll=9, pc=7, q=4)): t = .08 + .8 * i / je(voll=9, pc=7, q=4); p = bei(A, t); m = m + ringum(p, bei(A, min(1, t + .03)) - bei(A, max(0, t - .03)), .248 - .07 * t, .014, 'metall', GOLD, 1.)
    def f(P):
        q = P.copy(); q[:, 2] = np.abs(q[:, 2]); d = D.ellipsoid(P, (.0, .0, 0), (.28, .22, .19)); d = D.smin(d, D.cone(P, A3(.10, .03, 0), A3(.62, .02, 0), .165, .105), .06); d = D.smin(d, D.cone(q, A3(.05, .14, .10), A3(.30, .19, .10), .07, .045), .04); d = D.smin(d, D.ellipsoid(q, (.60, .08, .06), (.07, .06, .05)), .03); d = D.smax(d, -D.sphere(q, (.17, .10, .185), .055), .015)
        k = D.smin(D.cone(P, A3(-.02, -.12, 0), A3(.50, -.27, 0), .10, .06), D.ellipsoid(P, (.50, -.26, 0), (.09, .05, .07)), .04); return np.minimum(d, k)
    k = formteil(f, (-.35, -.42, -.30), (.75, .35, .30), .013, 7000, 'eiche', HOLZ, pc=.18, q=.10)
    if nah():
        for z in (-1, 1): k = k + kugel(.042, je(voll=14, pc=9, q=6) / S.q, 'weiss', '#ffd040').t(.18, .10, z * .165); k = k + horn([(-.08, .16, z * .10), (-.32, .34, z * .16), (-.55, .38, z * .20), (-.70, .56, z * .20)], .055, 7810, 12, 8); k = k + rohr([(-.10, .05, z * .17), (-.30, .10, z * .30), (-.42, .20, z * .34)], lambda t: .05 * (1 - .9 * t), 7, 'eiche', ROT)
        for i in range(je(voll=7, pc=6, q=4)): x = .22 + .06 * i * je(voll=1, pc=1.15, q=1.7); k = k + sum((zahn(.075, .018, n=6).r(180, 0, 0).t(x, -.055, z * (.115 - .06 * (x - .2))) + zahn(.06, .016, n=6).t(x - .02, -.155 - .13 * (x - .2), z * .055) for z in (-1, 1)), M())
        k = k + rohr(spline([(.05, -.12, 0), (.35, -.16, 0), (.62, -.12, 0), (.80, -.20, 0)], je(voll=4, pc=2, q=1)), lambda t: .035 * (1 - .8 * t), 6, 'samt', '#e03848')
    e = A[-1]; return (m + k.r(0, 0, -14).t(e[0] + .06, e[1] + .02, 0)).s_(s)


def facetten_(T, c): return SI.facetten(T, c, 'eiche', 'atlas', 0.)


def segel(b, h, seed, streifen=7, fetzen=True, bauch=.55, nx=None, ny=None):
    """Rahsegel, Rah bei y = 0, hängt nach −y, bläht nach +x; Streifen längs, unten zerrissen. In der yz-Ebene."""
    nx = nx or je(voll=42, pc=28, q=14, pcf=7, qf=7); ny = ny or je(voll=22, pc=14, q=8, pcf=4, qf=3); g = rng(seed); T = .16 * np.abs(rauschen(np.c_[np.linspace(0, 9, nx + 1), np.zeros((nx + 1, 2))], 1.0, seed, 3)) + .22 * (g.uniform(0, 1, nx + 1) > .8) if fetzen else np.zeros(nx + 1)
    U, V = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing='ij'); l = h * (1 - T[:, None]); P = np.stack([bauch * np.sin(np.pi * np.clip(V * .92, 0, 1)) * (1 - .55 * (2 * U - 1) ** 2) + .05 * np.sin(U * streifen * np.pi) ** 2, -V * l, (U - .5) * b * (1 - .06 * V)], -1)
    m = _netz(P, nx + 1, ny + 1, 'samt', b, h, skal=.4); st = (np.floor(U.ravel() * streifen + 1e-6).astype(int) % 2)[:, None]; m = kanten(m); u = m.P[m.F].mean(1)[:, 2] / b + .5; k = np.zeros(len(m.P), int); k[m.F.ravel()] = np.repeat(np.floor(np.clip(u, 0, .999) * streifen).astype(int) % 2, 3); m.C = np.clip(np.where(k[:, None] == 0, lin('#d04050'), lin('#f8ecd4')) * (1 + .12 * rauschen(m.P, 1.4, seed, 2))[:, None], 0, 1)
    if fetzen and pc_():   # Löcher
        c = m.P[m.F].mean(1); w = np.zeros(len(c), bool)
        for y, z, r in ((-h * .55, b * .28, .30), (-h * .72, -b * .20, .42), (-h * .35, -b * .36, .20)): w |= (np.hypot(c[:, 1] - y, c[:, 2] - z) < r * (1 + .4 * np.sin(3 * np.arctan2(c[:, 1] - y, c[:, 2] - z))))
        m.F, m.K = m.F[~w], m.K[~w]
    return zwei(m)


@modell('Langschiff', 'Wikingerlangschiff im Eis', G, stufen=2, ao=.45, note='Eingefroren und zur Seite geneigt: Klinkerrumpf mit Leck, Drachenkopf, Schildreihe, Mast mit zerrissenem Streifensegel, das im Wind schlägt, Ruder, Schatztruhen an Deck, aufgetürmtes Packeis; 19 × 8 × 11 m, durchs Leck einsehbar, nicht begehbar')
def langschiff(a):
    f = rumpfform(); L = 18.; s = Samm(); leck = lambda U, v: (np.abs(U - .30) < .075 + .03 * np.sin(v * 9)) & (.30 < v < .86)
    s += rumpf(f, 1, loch=leck) + rumpf(f, -1); n = je(voll=40, pc=28, q=16, pcf=9, qf=7); U = np.linspace(-1, 1, n + 1)
    for z in (-1, 1): s += rohr(f(U, np.ones(n + 1)) * [1, 1, z] + [0, .03, 0], .065, je(voll=10, pc=7, q=5, pcf=4, qf=3) / max(S.q, 1e-6), 'eiche', HOLZ_H)
    s += rohr(np.vstack([f(U, np.zeros(n + 1)) + [0, -.05, 0]]), 1., quer=recht2d(.16, .24), stoff='eiche', c=HOLZ_D, up=(0, 0, 1), runde=False)
    # Steven: Drachenkopf vorn (+x), Schwanzspirale hinten (−x)
    v_ = f(1., 1.); s += drachenkopf(1.15, 1).t(v_[0] - .30, v_[1] - .55, 0); h_ = f(-1., 1.); t = np.linspace(0, 1, je(voll=40, pc=24, q=14, pcf=8, qf=6)); w = t * TAU * 1.35; R = .62 * (1 - t * .80); s += rohr(np.vstack([[(h_[0] + .30, h_[1] - .9, 0), (h_[0] - .12, h_[1] - .2, 0), (h_[0] - .30, h_[1] + .6, 0)], np.c_[h_[0] + .32 - np.cos(w) * R, h_[1] + 1.0 + np.sin(w) * R, 0 * t]]), lambda q: .19 - .12 * q, je(voll=14, pc=9, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'eiche', HOLZ)
    # Deck mit Ruderbänken
    n = je(voll=30, pc=24, q=12, pcf=5, qf=4)
    for i in range(n): u = -.80 + 1.60 * (i + .5) / n; b = 2 * f(u, .55)[2] * .97; y = f(u, .55)[1] - .02; s += quader(L * .8 / n - .015, .05, b, 'eiche', .006 if S.art == 'voll' else 0, 2, (HOLZ, HOLZ_H, '#a8867c')[i * 5 % 3], tl=.8).t(u * L / 2, y, 0) if i % 11 != 7 or fern() else M()
    if nah():
        for u in np.linspace(-.62, .62, je(voll=9, pc=8, q=5)): p = f(u, .82); s += quader(.26, .06, 2 * p[2], 'eiche', .008 if pc_() else 0, 2, HOLZ_D, tl=.8).t(u * L / 2, p[1], 0) if abs(u - .02) > .08 else M(); s += sum((rohr(f(np.full(5, u + .04), np.linspace(.02, 1, 5)) * [1, 1, z] * [1, 1, .975], .05, 5, 'eiche', HOLZ_D) for z in (-1, 1)), M())
    # Schilde außen an der Reling
    ns = je(voll=11, pc=11, q=10, pcf=7, qf=6)
    for z in (-1, 1):
        for i in range(ns):
            u = -.60 + 1.2 * i / (ns - 1); p = f(u, .88) * [1, 1, z]
            if z > 0 and abs(u - .30) < .09: continue
            s += schild(.46, ((ROT, CR), (NAVY2, CR), (GOLD, ROT), ('#3c8c70', CR))[(i + (z > 0)) % 4], 1).r(-10, 0 if z > 0 else 180, 0).t(p[0], p[1] + .10, p[2] + z * .13)
    # Ruder, teils gebrochen, liegen im Eis
    for i, u in enumerate((-.45, -.25, -.05, .15, .48) if S.art != 'qf' else (-.35, .1)):
        p = f(u, .80); q = p + A3(.5 * (-1) ** i, -.80, 3.0 - .5 * (i % 2)); s += rohr([p + [0, 0, -.3], q], .045, je(voll=9, pc=7, q=5, pcf=4, qf=3), 'eiche', HOLZ_H); d = norm(q - p); s += rohr([q, q + d * .9], 1., quer=recht2d(.24, .035), stoff='eiche', c=ROT if i % 2 else HOLZ_H, up=(1, 0, 0), runde=False)
    # Mast, Rah, Segel, Tauwerk
    my = f(.02, .5)[1]; mt = A3(.2, 9.2, 0); s += rohr([(.2, my - .4, 0), mt], lambda t: .17 - .07 * t, je(voll=14, pc=10, q=7, pcf=5, qf=4) / max(S.q, 1e-6), 'eiche', HOLZ); s += rohr([(.38, 7.6, -3.2), (.38, 7.75, 0), (.38, 7.6, 3.2)], lambda t: .10 - .10 * abs(t - .5), je(voll=12, pc=8, q=6, pcf=4, qf=4) / max(S.q, 1e-6), 'eiche', HOLZ_D); s += kugel(.17, 12 / max(S.q, 1e-6), 'metall', GOLD, 1.).t(*mt)
    if nah(): s += sum((rohr(rund_(je(voll=12, pc=8, q=6), .14).dot(A3([1, 0, 0], [0, 0, 1], [0, 1, 0])).dot(rot(0, 90, 0).T) + [.38, 7.66, z], .02, 5, 'seil', SEIL, geschlossen=True) for z in np.linspace(-2.7, 2.7, je(voll=9, pc=7, q=4))), M())
    sg = segel(5.6, 4.6, 7820).t(.42, 7.52, 0); (s.__iadd__(sg) if fern() else s.tuecher.append((sg, dict(weg=.16, cyc=3, axis=(1, 0, 0), oben=7.52))))
    for x, z in ((8.0, 0), (-8.2, 0), (-.8, 2.2), (-.8, -2.2), (1.4, 2.2), (1.4, -2.2)) if S.art != 'qf' else ((8.0, 0), (-8.2, 0)): u = np.clip(x / 9, -.97, .97); s += rohr([mt - [0, .35, 0], (x, f(u, 1.)[1] if z == 0 else f(u, 1.)[1], z)], .022 if nah() else .03, je(voll=6, pc=4, q=3, pcf=3, qf=3), 'seil', SEIL)
    if nah():   # Ladung
        y = f(-.3, .55)[1]; s += kistchen(1.0, .60, .66, 7830).r(0, 20, 0).t(-2.6, y, .3) + fass_(.32, .85, HOLZ, True, 7831).t(-3.7, y, -.6) + fass_(.32, .85, HOLZ_H, True, 7832).r(90, 30, 0).t(-3.9, y + .32, .75) + sack(.5, 7833).t(3.2, y, -.7) + sum((kugel(.05, 6 / S.q, 'metall', GOLD, 1., sy=.3).t(-2.0 + .3 * np.cos(i * 2.4) * (i / 14) ** .5, y + .03, .75 + .3 * np.sin(i * 2.4) * (i / 14) ** .5) for i in range(je(voll=14, pc=9, q=4))), M())
        s += decke(4.2, 2.6, .20, 7834, .02, .02, 24, 14, wild=.5).t(4.0, y - .04, 0) + decke(3.2, 1.8, .16, 7835, .02, .02, 18, 10, wild=.5).t(-6.0, f(-.66, .55)[1] - .04, 0); lampe(s, (7.6, f(.84, 1.)[1] + .9, 0), .15, .30, 7, 4) if False else None
        s += zapfenreihe((.38, 7.56, -3.0), (.38, 7.56, 3.0), je(voll=24, pc=18, q=9), (.12, .7), .035, 7836)
        for z in (-1, 1): s += sum((zapfen(rng(7840 + i).uniform(.15, .6), .035, 7840 + i).t(*(f(u, 1.) * [1, 1, z] + [0, -.03, z * .06])) for i, u in enumerate(np.linspace(-.85, .85, je(voll=26, pc=18, q=8)))), M())
    # Neigung, dann Packeis
    ne = lambda m: m.r(0, 0, -5).r(11, 0, 0).t(0, -.62, 0); Rm = rot(11, 0, 0) @ rot(0, 0, -5); a += ne(s.fest)
    for m, k in s.tuecher: a.tuch(ne(m), k['weg'], k['cyc'], (0, 0, 1) if False else k['axis'], oben=ne(m).P[:, 1].max())
    for m, p, mo, k in s.teile: a.teil(ne(m), tuple(Rm @ A3(*p) + [0, -.62, 0]), mo, **k)
    a.licht += [tuple(Rm @ A3(*l) + [0, -.62, 0]) for l in s.licht]
    g = rng(7850); n = je(voll=34, pc=26, q=16, pcf=12, qf=9)
    for i in range(n):   # Eisschollen, vom Rumpf aufgeschoben
        u = -1.08 + 2.16 * ((i * .618) % 1); z = (1 if i % 2 else -1); b0 = f(np.clip(u, -.98, .98), .45)[2]; q = g.uniform(.6, 1.5); p = A3(u * 9, g.uniform(-.1, .25), z * (b0 + q * .62 + .40)); a += klotz((q, q * .22, q * .8), 7851 + i, je(voll=9, pc=8, q=7, pcf=6, qf=6), '#dff4ff', '#84c4ea', stoff='eis', g=2).r(z * g.uniform(18, 48), g.uniform(-30, 30), 0).t(*p)
    for i, (x, z, r, h, o) in enumerate(((-6.2, 2.6, 2.6, .8, .5), (3.6, -2.9, 3.0, .9, .5), (7.4, 1.8, 2.0, .7, .7), (-2., -2.8, 2.4, .6, .45), (0.6, 3.2, 2.2, .5, .5), (-8.4, -1.2, 1.8, .7, .8))): a += rundhaube(r, h, 7890 + i, .06, .04, je(voll=40, pc=24, q=13, pcf=8, qf=6), je(voll=7, pc=5, q=3, pcf=2, qf=2), oval=o, wild=.4).t(x, -.12, z)
    a += druse([(8.6, 2.4, .16, 1.5, 12), (9.0, 2.0, .10, .9, 20), (-7.0, -2.6, .15, 1.3, 14), (-7.5, -2.2, .09, .8, 20)], seed=7900) if S.art != 'qf' else M()
    if nah(): riesel(a, [(2.0, 6.9, 1.2), (-1.2, 3.0, 2.6)], 3.0, 7901); glitzer(a, [(3, 1.2, 3.2), (-4, 1.1, 3.0), (6, 1.4, 2.6)], .03, .12, 7902)


@modell('Bootswrack', 'Halb verschneites Ruderboot', G, stufen=2, ao=.4, note='Umgekipptes Ruderboot am Ufer, Netz mit Schwimmern, Ruder; 4,4 × 2,2 × 1,1 m')
def bootswrack(a):
    f = rumpfform(4.4, .78, .72); m = rumpf(f, 1, je(voll=26, pc=16, q=10, pcf=7, qf=6), 5, .03, c=(NAVY2, '#5674b0', CR)) + rumpf(f, -1, je(voll=26, pc=16, q=10, pcf=7, qf=6), 5, .03, c=(NAVY2, '#5674b0', CR)); U = np.linspace(-1, 1, je(voll=24, pc=16, q=10, pcf=7, qf=6))
    for z in (-1, 1): m = m + rohr(f(U, np.ones(len(U))) * [1, 1, z], .035, 6, 'eiche', HOLZ_H)
    m.P[:, 1] = np.where(m.P[:, 1] > .72, .72 + (m.P[:, 1] - .72) * .28, m.P[:, 1]) if False else m.P[:, 1]; m = m + sum((quader(.20, .03, 2 * f(u, .8)[2], 'eiche', 0, 2, HOLZ).t(u * 2.2, f(u, .8)[1], 0) for u in (-.4, .1, .5)), M()); a += m.s_(1, .62, 1).r(118, 0, 0).t(0, .72, 0)
    a += rohr([(-1.6, .05, 1.3), (1.2, .30, .95)], .028, 7, 'eiche', HOLZ_H) + rohr([(-2.0, .03, 1.35), (-1.6, .05, 1.3)], 1., quer=recht2d(.17, .03), stoff='eiche', c=HOLZ_H, up=(0, 1, 0), runde=False)
    a += schneelauf([(-1.9, .02, -.55), (0, .08, -.60), (1.9, .0, -.5)], .55, .42, 7910, 3, .35, .15) + schneeboden(1.7, .10, 7911, .6).t(0, 0, .5); g = rng(7912)
    if nah():
        for i in range(je(voll=9, pc=7, q=4)): p = A3(1.5 + g.uniform(-.4, .5), .11, 1.0 + g.uniform(-.3, .4)); a += kugel(.055, 8 / S.q, 'eiche', ('#e0a050', ROT)[i % 2]).t(*p)
        for i in range(je(voll=16, pc=10, q=5)): p = A3(1.55, .10, 1.0); q = g.uniform(-.6, .6, 2); a += rohr(spline([p + [q[0], 0, q[1]], p + [q[0] * .2, .10, q[1] * .3], p + [-q[1] * .8, 0, q[0] * .8]], 2), .007, 3, 'seil', '#8c9cac')
