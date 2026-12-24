"""Bemalung des Lavadrachen: Schuppen, Bauchplatten, Lavaadern, Maul; dazu die Tafel der Anbauteile und die Flughaut."""
import numpy as np
from scipy.spatial import cKDTree
from kern import *
from lava_form import S, K, KS, KIEFER, HJ
RNG = np.random.default_rng
FAD = 3


# ================================================================ Schuppen verteilen
def groesse(feld, V):
    """Abstand der Schuppen (m) je Ort und Laufrichtung (nach hinten bzw. zu den Zehen)."""
    D, Q = feld.gruppen(V); s, x, b = Q.T; L = feld.lofts[0]; smax = L[-1, 6]; g = D.argmin(1); t = s / smax; t_ = np.stack([np.interp(s, L[:, 6], L[:, 8]), np.interp(s, L[:, 6], L[:, 7])], 1); R = np.zeros_like(V); R[:, 1:] = -t_
    d = np.interp(t, [0, .1, .3, .48, .6, .72, .8, .9, 1], [.030, .042, .068, .092, .10, .10, .080, .064, .052]); up = np.degrees(np.arctan2(np.abs(x) + 1e-6, b)); d *= np.interp(up, [0, 60, 120, 180], [1.05, 1.0, .82, .75])
    z = (V[:, 2] - K[2]) / KS; m = g == 1; d[m] = np.interp(z[m], [-.1, .3, .7, 1.1, 1.4], [.050, .040, .034, .028, .022]); R[m] = [0, .10, -1]; m = g == 2; d[m] = np.interp(z[m], [-.1, .3, .7, 1.2], [.050, .042, .034, .026]); R[m] = [0, .35, -1]
    for gi, p, dd in ((3, [S['ArmL'], S['ForeL'], S['HandL'], S['FingersL'], (1.04, .12, 1.95)], [.080, .062, .048, .036, .026]), (4, [S['ThighL'], S['ShinL'], S['FootL'], S['ToesL'], (1.07, .12, -.55)], [.092, .070, .050, .038, .028]), (5, [S['WingL'], S['WingForeL'], S['WingHandL'], S.hand + [.5, 0, -.4]], [.080, .055, .042, .034])):
        m = g == gi
        if not m.any(): continue
        p = np.array(p, float); o = 0; best = np.full(m.sum(), 1e9); u = np.zeros(m.sum()); r = np.zeros((m.sum(), 3)); q = V[m]
        for i, (a, e) in enumerate(zip(p, p[1:])): h = np.clip((q - a) @ (e - a) / ((e - a) @ (e - a)), 0, 1); l = np.linalg.norm(q - a - h[:, None] * (e - a), axis=1); w = l < best; best[w] = l[w]; u[w] = i + h[w]; r[w] = unit(e - a)
        d[m] = np.interp(u, np.arange(len(dd)), dd); R[m] = r
    return d, R, g, D, Q


def verteilen(feld, V, T, saat=3, mal=1.0):
    """Schuppenmitten auf dem halben Körper, dichter Blaurausch, dann auseinandergeschoben."""
    r = RNG(saat); A = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2; d0 = groesse(feld, V[T].mean(1))[0] * mal; w = A / d0 ** 2; n = int(w.sum() * 7); i = r.choice(len(T), n, p=w / w.sum()); a = r.random((n, 2)); m = a.sum(1) > 1; a[m] = 1 - a[m]; P = V[T[i, 0]] + a[:, :1] * (V[T[i, 1]] - V[T[i, 0]]) + a[:, 1:] * (V[T[i, 2]] - V[T[i, 0]]); d = groesse(feld, P)[0] * mal
    baum = cKDTree(P); nah = baum.query_pairs(d.max(), output_type='ndarray'); ab = np.linalg.norm(P[nah[:, 0]] - P[nah[:, 1]], axis=1); nah = nah[ab < (d[nah[:, 0]] + d[nah[:, 1]]) / 2 * .92]; weg = _streichen(n, nah[np.argsort(nah[:, 1], kind='stable')]); P, d = P[~weg], d[~weg]
    for _ in range(6):
        b = cKDTree(P); q, j = b.query(P, 7, workers=FAD); v = P[:, None] - P[j[:, 1:]]; l = q[:, 1:, None]; so = ((d[:, None] + d[j[:, 1:]]) / 2)[..., None]; P = P + (v / np.maximum(l, 1e-9) * np.clip(so - l, -.0, .5)).sum(1) * .22; P[:, 0] = np.maximum(P[:, 0], 0); P = feld.auf(P, 2); P[:, 0] = np.maximum(P[:, 0], 0)
    m = P[:, 0] < d * .45; P[m, 0] = 0   # Mittelreihe genau auf die Spiegelebene
    d, R, *_ = groesse(feld, P); d *= mal; N = feld.normal(P); N[P[:, 0] == 0, 0] = 0; N = unit(N); U = unit(R - N * (R * N).sum(1)[:, None]); W = np.cross(N, U)
    m = P[:, 0] > 1e-6; C, U, W, d = np.r_[P, P[m] * [-1, 1, 1]], np.r_[U, U[m] * [-1, 1, 1]], np.r_[W, W[m] * [-1, 1, 1]], np.r_[d, d[m]]; return dict(C=C, U=U, W=W, G=np.c_[d * 1.12, d * .74], d=d, zahl=r.random(len(C)), baum=cKDTree(C))


@njit(cache=True)
def _streichen(n, nah):
    weg = np.zeros(n, np.bool_)
    for k in range(len(nah)):
        a, b = nah[k]
        if not weg[a] and not weg[b]: weg[max(a, b)] = True
    return weg


# ================================================================ Körper
GLUT = [(0, '#000000'), (.10, '#180200'), (.30, '#7c1200'), (.55, '#ff4a06'), (.80, '#ffa526'), (1.0, '#fff0b0')]


def bauch(feld, Q, g, N):
    """0..1: wie sehr ein Punkt zu den Bauchplatten gehört, dazu Lage quer (-1..1)."""
    s, x, b = Q.T; L = feld.lofts[0]; t = s / L[-1, 6]; w = np.interp(s, L[:, 6], L[:, 2]); hd = np.interp(s, L[:, 6], L[:, 4]); a = np.degrees(np.arctan2(np.abs(x) / w, -b / hd)); lim = np.interp(t, [0, .10, .30, .48, .6, .74, .80, .97], [0, 26, 34, 36, 40, 46, 50, 52]); return ss(lim + 7, lim - 5, a) * (g == 0), a / np.maximum(lim, 1)


def adern(P, t, up, g):
    """Lavaadern: Abstand zur nächsten Ader (m) und Stärke 0..1. Zellränder, in Inseln unterbrochen."""
    V = P + .06 * np.stack([np.sin(P[:, 1] * 7 + P[:, 2] * 3), np.sin(P[:, 2] * 6 + 1), np.sin(P[:, 0] * 8 + P[:, 1] * 4)], 1) + .03 * np.stack([np.sin(P[:, 2] * 19), np.sin(P[:, 0] * 23 + 2), np.sin(P[:, 1] * 21)], 1); z1 = zellen(V, .62, 11); z2 = zellen(V, .27, 23); n = rausch(P, 1.1, 3, 5); n2 = rausch(P, 2.6, 2, 9)
    zone = np.where(g == 0, np.interp(t, [.20, .42, .56, .74, .80, .95], [.0, .45, .8, 1.0, 1.0, .55]), np.where(g == 3, .85, np.where(g == 4, .85, np.where(g == 5, .7, 0.10)))) * np.interp(up, [0, 25, 60, 130, 180], [.45, .8, 1, 1, .8])
    a1 = zone * ss(.36, .58, n); a2 = zone * ss(.50, .68, n) * ss(.42, .60, n2); return z1[:, 1] * .62, a1, z2[:, 1] * .27, a2


def maul(P, N, g):
    """Lage im Maul: 0 außen, 1 innen; dazu Tiefe zum Rachen 0..1."""
    p = (P - K) / KS; o = np.array([(.25, .20), (.225, .46), (.185, .74), (.155, 1.0), (.10, 1.24), (.0, 1.36)]); wi = np.interp(p[:, 2], o[:, 1], o[:, 0]); ga = (g == 1) * ss(.02, -.04, np.abs(p[:, 0]) - wi) * ss(-.05, -.35, N[:, 1]) * (p[:, 2] > .12) * (p[:, 1] < .06)
    R = drehung(-KIEFER); q = ((P - HJ) @ R.T + HJ - K) / KS; Nq = N @ R.T; u = np.array([(.21, .20), (.185, .52), (.150, .84), (.118, 1.08), (.0, 1.26)]); wu = np.interp(q[:, 2], u[:, 1], u[:, 0]); un = (g == 2) * ss(.02, -.04, np.abs(q[:, 0]) - wu) * ss(.05, .35, Nq[:, 1]) * (q[:, 2] > .1); ra = (p[:, 2] < .42) * (p[:, 2] > -.35) * (np.abs(p[:, 0]) < .2) * (p[:, 1] < .0) * (p[:, 1] > -.42); return np.maximum(ga, un), ss(.75, .05, p[:, 2]), ra


def male_koerper(feld, P, SCH, ao):
    """Farbe, Glut und Normale für Punkte auf dem Körper (linke Seite)."""
    P = np.maximum(P, [0, -9, -99]); P = feld.auf(P, 2); P[:, 0] = np.maximum(P[:, 0], 0); N = feld.normal(P, .006); d, R, g, D, Q = groesse(feld, P); s, x, b = Q.T; L = feld.lofts[0]; t = s / L[-1, 6]; up = np.degrees(np.arctan2(np.abs(x) + 1e-6, b)); up = np.where(g == 0, up, np.degrees(np.arccos(np.clip(N[:, 1] * .8 + .15, -1, 1)))); bf, bq = bauch(feld, Q, g, N)
    mi, tief, ra = maul(P, N, g); mi = np.maximum(mi, ra * ss(.45, .22, ao)); _, idx = SCH['baum'].query(P, 9, workers=FAD, distance_upper_bound=.35)
    def hoehe(P, s, Q):
        o = schuppen(P, N, idx, SCH['C'], SCH['U'], SCH['W'], SCH['G'], 1.9, 0); j = o[:, 3].astype(int); gr = np.where(j >= 0, SCH['d'][np.maximum(j, 0)], d); kante = 1 - (1 - np.clip(o[:, 1], 0, 1)) ** 2.5; h1 = gr * (.27 * o[:, 0] * kante + .05 * o[:, 2]); h1 = np.where(j < 0, -.04 * d, h1)
        sp = .24; sb = s + sp * .62 * (np.abs(Q[:, 1]) / np.interp(s, L[:, 6], L[:, 2])) ** 2; u = np.mod(sb / sp, 1.0); fuge = np.minimum(ss(0, .11, u), ss(1.0, .975, u)); kl = np.interp(t, [.2, .5, .75, 1], [.6, 1, .85, .6]); h2 = kl * (.034 * fuge * (.55 + .45 * (1 - u)) + .010 * ss(.30, .22, np.abs(u - .55)) * ss(.35, .0, np.abs(np.abs(Q[:, 1]) / np.interp(s, L[:, 6], L[:, 2]) - .30))) + .0025 * rausch(P * [1, 6, 6], 9, 2, 8)
        f = rausch(P, 38, 2, 3) * .0016 + rausch(P, 11, 2, 4) * .004; return mix(h1, h2, bf) * (1 - mi) + mi * (.010 * np.sin(P[:, 2] * 70 + np.abs(P[:, 0]) * 20) * .5) + f, o, u, fuge
    h0, o, ub, fuge = hoehe(P, s, Q); a1, i1, a2, i2 = adern(P, t, up, g); kern_ = np.maximum(i1 * ss(.020, .004, a1), i2 * ss(.011, .002, a2)) * (1 - bf) * (1 - mi); hof = np.maximum(i1 * np.exp(-(a1 / .055) ** 2), i2 * np.exp(-(a2 / .028) ** 2)) * (1 - bf) * (1 - mi)
    # Normale aus dem Höhenfeld
    e = .0022; t1 = unit(np.where(np.abs(N[:, 1:2]) < .8, np.cross(N, [0, 1.0, 0]), np.cross(N, [1.0, 0, 0]))); t2 = np.cross(N, t1); G = []
    for q in (t1, t2):
        P2 = P + q * e; _, Q2 = feld.gruppen(P2); a1b, _, a2b, _ = adern_nur(P2); k2 = np.maximum(i1 * ss(.020, .004, a1b), i2 * ss(.011, .002, a2b)) * (1 - bf) * (1 - mi); G.append((hoehe(P2, Q2[:, 0], Q2)[0] - .022 * k2 - h0 + .022 * kern_) / e)
    Z = unit(N - (t1 * G[0][:, None] + t2 * G[1][:, None]) * 1.15)
    # ---- Farbe
    j = np.maximum(o[:, 3].astype(int), 0); zu = SCH['zahl'][j]; n1 = rausch(P, 1.7, 3, 41); n2 = rausch(P, 7, 3, 42); ruecken = ss(75, 20, up + (n1 - .5) * 70); c = verlauf(ss(0, 180, up + (n1 - .5) * 50), (0, '#2a0f10'), (.18, '#4a1213'), (.42, '#8a1c14'), (.70, '#a8301a'), (1, '#96341c')); c = mixc(c, hexc('#1d1417'), ruecken * .72)
    dunkel = np.where(g >= 3, ss(1.25, .25, P[:, 1]), 0) * np.where(g == 5, 0, 1); dunkel = np.maximum(dunkel, np.where(g == 0, ss(.34, .02, t), 0) * .8); dunkel = np.maximum(dunkel, np.where((g == 1) | (g == 2), .35 + .4 * ss(.7, 1.3, (P[:, 2] - K[2]) / KS), 0)); c = mixc(c, hexc('#1f1214'), dunkel * .80); c = c * (.86 + .66 * zu)[:, None]
    c = mixc(c, c * 1.75 + .045, ss(.62, .98, o[:, 0]) * ss(.10, .5, o[:, 1]) * .55); c = c * (.30 + .70 * ss(0, .34, o[:, 1]))[:, None]; c = c * (.82 + .36 * n2)[:, None]   # helle Schuppenenden, dunkle Fugen
    pl = verlauf(ub, (0, '#2a120e'), (.14, '#5c2e1c'), (.50, '#8e5a34'), (.90, '#c08a52'), (1, '#e0b070')); pl = mixc(pl, hexc('#5a2416'), ss(.55, 1.0, bq) * .7); pl = pl * (.40 + .60 * fuge)[:, None] * (.8 + .4 * n2)[:, None]; pl = mixc(pl, hexc('#4a2016'), ss(.62, .30, t) * .55); c = mixc(c, pl, bf)
    kohle = ss(.70, .92, np.mod(zu * 7.31 + n1 * .5, 1.0)) * (.35 + .65 * ruecken) * (1 - bf); c = mixc(c, hexc('#2b2024') * (.7 + .6 * zu)[:, None], kohle * .72)   # einzelne verkohlte Schuppen
    lu = (c @ np.array([.34, .46, .20]))[:, None]; c = mixc(c, lu * np.array([1.42, .92, .72]) + .012, (.34 + .16 * n1) * (1 - bf * .7)); c = mixc(c, c * [1.10, 1.32, 1.05] + [.03, .022, .008], ss(.55, 1.0, o[:, 0]) * ss(.15, .6, o[:, 1]) * (1 - bf) * .55)   # Kupferglanz auf den Schuppenspitzen
    kruste = np.maximum(i1 * np.exp(-(a1 / .085) ** 2), i2 * np.exp(-(a2 / .045) ** 2)) * (1 - bf); c = mixc(c, hexc('#120b0c'), kruste * .85); m_ = verlauf(tief, (0, '#8a2a2a'), (.5, '#6a1614'), (1, '#3a0a08')); c = mixc(c, m_, mi)
    lippe = np.where((g == 1) | (g == 2), 1, 0) * ss(.55, .85, np.abs(N[:, 0])) * 0; c = mixc(c, hexc('#2a1012'), lippe); c = c * (.34 + .66 * ao ** .85)[:, None]
    # ---- Glut: Ader selbst, dazu Schein aus den Schuppenfugen ringsum; Bauchfugen an Brust und Kehle; Rachen
    ofen = np.interp(t, [.40, .56, .66, .78, .90, 1.0], [0, .55, 1.0, 1.0, .85, .7]); fg = np.maximum(1 - fuge, .55 * np.exp(-(np.minimum(ub, 1 - ub * .0 + 0 * ub) / .13) ** 2)) * bf * ofen; schein = hof * (1 - ss(.02, .42, o[:, 1])) * .85; E = np.maximum.reduce([kern_ * (.72 + .28 * n2), schein * .78, fg * (.55 + .45 * n1) * (1 - ss(.7, 1.15, bq)), mi * tief ** 1.6 * .95, bf * ofen * .13 * (1 - ss(.3, 1, bq))]); em = verlauf(E, *GLUT) * np.minimum(1, E * 2.2)[:, None]
    return np.clip(c, 0, 1), np.clip(em, 0, 1), Z, dict(up=up, bf=bf, mi=mi)


def adern_nur(P):
    V = P + .06 * np.stack([np.sin(P[:, 1] * 7 + P[:, 2] * 3), np.sin(P[:, 2] * 6 + 1), np.sin(P[:, 0] * 8 + P[:, 1] * 4)], 1) + .03 * np.stack([np.sin(P[:, 2] * 19), np.sin(P[:, 0] * 23 + 2), np.sin(P[:, 1] * 21)], 1); return zellen(V, .62, 11)[:, 1] * .62, 0, zellen(V, .27, 23)[:, 1] * .27, 0


# ================================================================ Tafel der Anbauteile: feste Rechtecke (x, y, Breite, Höhe) in 0..1, u läuft nach rechts
TAFEL = {('horn', 0): (0, 0, .5, .125), ('horn', 1): (.5, 0, .5, .125), ('horn', 2): (0, .125, .5, .125), ('kralle', 0): (.5, .125, .25, .0625), ('zahn', 0): (.75, .125, .125, .0625), ('zunge', 0): (.5, .1875, .25, .0625), ('auge', 0): (.875, .125, .125, .125), ('lid', 0): (.75, .1875, .125, .0625), ('klinge', 0): (0, .25, .5, .25), ('schlot', 0): (.5, .25, .25, .25), ('finger', 0): (.75, .25, .25, .0625), ('finger', 1): (.75, .3125, .25, .0625), ('finger', 2): (.75, .375, .25, .0625), ('finger', 3): (.75, .4375, .25, .0625)}
for i in range(4): TAFEL['platte', i] = (.25 * i, .5, .25, .25)
for i in range(6): TAFEL['schild', i] = (1 / 6 * i, .75, 1 / 6, .25)
MASS = {'horn': (1.6, .62), 'kralle': (.42, .5), 'zahn': (.12, .11), 'zunge': (1.0, .4), 'auge': (.26, .5), 'lid': (.14, .5), 'klinge': (1.75, 1.3), 'schlot': (.45, .8), 'finger': (4.6, .38), 'platte': (.8, 1.1), 'schild': (.4, .3)}


def tafel_uv(t):
    x, y, w, h = TAFEL.get((t.art, t.nr)) or TAFEL[t.art, 0]; r = .006; return np.c_[x + r * w + t.P[:, 0] * w * (1 - 2 * r), y + r * h + t.P[:, 1] * h * (1 - 2 * r)]


def male_tafel(n):
    col = np.zeros((n, n, 3), np.float32) + .1; emi = np.zeros((n, n, 3), np.float32); nor = np.zeros((n, n, 3), np.float32); nor[..., 2] = 1
    for (art, nr), (x, y, w, h) in TAFEL.items():
        x0, x1, y0, y1 = round(x * n), round((x + w) * n), round(y * n), round((y + h) * n); nx, ny = x1 - x0, y1 - y0; u = np.clip(((np.arange(nx) + .5) / nx - .006) / .988, 0, 1); v = np.clip(((np.arange(ny) + .5) / ny - .006) / .988, 0, 1); U, W = np.meshgrid(u, v); L, C = MASS[art]; a = W * 2 * np.pi; Lw = L * U; sa = nr * 17 + len(art) * 5
        zyl = np.stack([Lw, np.cos(a) * C / 6.283, np.sin(a) * C / 6.283], -1).reshape(-1, 3) + nr * 3.7; flach = np.stack([Lw, W * C, W * 0 + nr * 2.3], -1).reshape(-1, 3); rs = lambda f, o=3, s=1, st=(1, 1, 1), fl=False: rausch((flach if fl else zyl) * st, f, o, sa + s).reshape(ny, nx); E = np.zeros((ny, nx))
        if art == 'horn':
            fas = rs(26, 3, 1, (.12, 1, 1)); ring = np.sin(U * (30 if nr == 0 else 22) * 6.283 * (1 - .25 * U) + rs(6) * 2.2); f = np.clip(U + (rs(7) - .5) * .18, 0, 1); c = verlauf(f, (0, '#1a1214'), (.22, '#33221f'), (.50, '#6e543f'), (.80, '#b89a72'), (1, '#e6d3ac')) if nr != 2 else verlauf(f, (0, '#140e11'), (.6, '#2a2024'), (1, '#5a4a4c')); c = c * (.70 + .5 * fas + .10 * ring)[..., None]; H = .006 * ring * (1 - U) + .010 * fas; E = ss(.10, .0, U) * ss(.5, .75, rs(16)) * .55
        elif art == 'kralle': fas = rs(40, 3, 1, (.15, 1, 1)); c = verlauf(np.clip(U + (rs(9) - .5) * .15, 0, 1), (0, '#2c1c18'), (.3, '#171113'), (.8, '#0c0a0c'), (1, '#3a3032')) * (.7 + .6 * fas)[..., None]; H = .0035 * fas
        elif art == 'zahn': c = verlauf(U + (rs(40) - .5) * .15, (0, '#7a4a2a'), (.25, '#c8a878'), (.6, '#ece0c0'), (1, '#fff8e4')); H = .0012 * rs(90, 2, 1, (.2, 1, 1))
        elif art == 'zunge': c = verlauf(U, (0, '#5a1210'), (.5, '#a8302a'), (1, '#c84a38')) * (.75 + .5 * rs(30))[..., None]; H = .004 * rs(60, 2) - .010 * np.exp(-((W - .25) / .02) ** 2); c = c * (1 - .5 * np.exp(-((W - .25) / .025) ** 2))[..., None]
        elif art == 'auge':   # U = Winkel von der Blickachse (0..180 Grad); W rundum: 0 und 0,5 quer, 0,25 und 0,75 oben/unten
            w_ = U ** 2 * np.pi; px, py = np.sin(w_) * np.cos(a), np.sin(w_) * np.sin(a); ir = ss(.80, .74, w_); st = rs(3, 3, 2) * 0 + rausch(np.stack([np.cos(a) * 3, np.sin(a) * 3, w_ * 1.2], -1).reshape(-1, 3), 5, 3, 77).reshape(ny, nx); c = verlauf(np.clip(w_ / .80 + (st - .5) * .5, 0, 1), (0, '#fff2a0'), (.35, '#ffc02c'), (.7, '#ff7408'), (1, '#a81c02')); c = mixc(hexc('#2a0a06'), c, ir); spalt = np.abs(px) / (.085 * np.sqrt(np.clip(1 - (py / .62) ** 2, 0, 1)) + 1e-4); pu = ss(1.25, .85, spalt) * (np.abs(py) < .62) * (w_ < 1.4); c = c * (1 - pu)[..., None]; E = None; em = c * (.92 * ir * (1 - pu))[..., None]; H = U * 0
            gl = np.exp(-(((px - .20) ** 2 + (py - .26) ** 2) / .006)); c = np.clip(c + gl[..., None], 0, 1); em = np.clip(em + gl[..., None] * .7, 0, 1)
        elif art == 'lid': z = zellen(np.c_[U.ravel() * 10, W.ravel() * 22, U.ravel() * 0], 1.0, 5); k_ = np.clip(z[:, 1] * 3, 0, 1).reshape(ny, nx); c = verlauf(k_, (0, '#1c0a0a'), (1, '#7a2016')); H = .005 * k_
        elif art in ('platte', 'klinge'):   # gebrochener Obsidian: Muschelbruch, glühender Fuß, helle Schneide
            q = np.stack([Lw, np.mod(W, .5) * 2 * C, (W > .5) * 9.1 + nr * 5.3], -1).reshape(-1, 3); z = zellen(q + rausch(q, 4, 2, sa)[:, None] * .05, .20 if art == 'platte' else .26, sa); z1 = z[:, 1].reshape(ny, nx); fa = z[:, 2].reshape(ny, nx); br = np.sin((z[:, 0].reshape(ny, nx)) * 26 + fa * 9) * .5 + .5; m = np.abs(np.mod(W, .5) * 4 - 1); c = verlauf(np.clip(U * .8 + fa * .25, 0, 1), (0, '#1a0f12'), (.5, '#2b2228'), (1, '#5b4f58')) * (.65 + .55 * fa + .22 * br)[..., None]; c = mixc(c, hexc('#a89498'), ss(.86, .99, m) * .65); H = .016 * np.clip(z1 * 4, 0, 1) + .003 * br + .012 * fa; fug = ss(.16, .02, z1); hei = np.clip(1.15 - U * (2.0 if art == 'platte' else 1.25), 0, 1) ** 1.4; E = np.clip(fug * hei * 1.05 + ss(.20, .0, U) * .75, 0, 1) * (1 - ss(.85, .97, m) * .7)
        elif art == 'schild': q = np.abs(W - .5) * 2; rd = ss(1.0, .80, q) * ss(1.0, .86, U); n_ = rs(16, 3, 1, (1, 1, 1), True); ri = np.sin((U * 1.0 + q ** 2 * .25) * 34 + n_ * 3) * .5 + .5; kr = zellen(flach, .13, sa); c = verlauf(np.clip(U * .9 + (n_ - .5) * .5, 0, 1), (0, '#34161a'), (.5, '#64201a'), (1, '#9a3e26')); c = mixc(c, hexc('#2a1c20'), .22 + .30 * (nr % 3) / 2); c = c * (.62 + .55 * n_ + .16 * ri)[..., None]; c = mixc(c, hexc('#b07a58'), (1 - rd) * ss(.3, .9, U) * .5); H = .0045 * ri + .008 * n_ + .012 * np.clip(1 - q * 4, 0, 1); k_ = kr[:, 1].reshape(ny, nx) * .13; H = H - .010 * ss(.008, 0, k_) * ss(.58, .70, n_); E = ss(.006, .001, k_) * ss(.58, .70, n_) * .6 + ss(.10, 0, U) * .2
        elif art == 'schlot': n_ = rs(14); ri = np.sin(a * 11 + n_ * 5) * .5 + .5; c = verlauf(U, (0, '#241517'), (.5, '#2f2325'), (.62, '#4a3a38'), (.72, '#1a0c0a'), (1, '#2a0800')) * (.6 + .8 * n_)[..., None]; H = .02 * n_ + .012 * ri * (U < .6); E = np.clip(ss(.62, .80, U) * 1.1 + ss(.55, .72, n_) * ss(.1, .5, U) * .8, 0, 1)
        elif art == 'finger': n_ = rs(9); z = zellen(np.c_[Lw.ravel() / .085, W.ravel() * 6, np.zeros(nx * ny)] * np.array([1, 1, 1]), 1.0, sa); k_ = np.clip(z[:, 1] * 3.2, 0, 1).reshape(ny, nx); zu = z[:, 2].reshape(ny, nx); c = verlauf(U, (0, '#5a1812'), (.5, '#3a1414'), (1, '#1c1012')) * ((.30 + .70 * k_) * (.75 + .5 * zu))[..., None]; H = .008 * k_ * (.6 + .4 * zu); E = ss(.25, 0, k_) * ss(.52, .7, n_) * .6 * ss(.8, .3, U)
        if art != 'auge': em = verlauf(np.clip(E, 0, 1), *GLUT) * np.minimum(1, np.clip(E, 0, 1) * 2.2)[..., None]
        gx = np.gradient(H, axis=1) * nx / L; gy = np.gradient(H, axis=0) * ny / C; m_ = np.stack([-gx, -gy, np.ones_like(gx)], -1); nor[y0:y1, x0:x1] = unit(m_); col[y0:y1, x0:x1] = np.clip(c, 0, 1); emi[y0:y1, x0:x1] = np.clip(em, 0, 1)
    return col, emi, nor * .5 + .5


# ================================================================ Flughaut: Felder nebeneinander (x, y, Breite, Höhe), u (vom Arm zum Rand) nach rechts
HAUT = {'haut3': (0, 0, .5, .5), 'haut0': (.5, 0, .5, .25), 'haut1': (.5, .25, .5, .25), 'haut2': (0, .5, .5, .25), 'haut4': (.5, .5, .5, .125)}
HMASS = {'haut0': (4.6, 2.3), 'haut1': (4.4, 2.3), 'haut2': (4.1, 2.1), 'haut3': (4.4, 4.2), 'haut4': (4.0, .9)}


def haut_uv(t): x, y, w, h = HAUT[t.art]; r = .004; return np.c_[x + w * (r + t.P[:, 0] * (1 - 2 * r)), y + h * (r + t.P[:, 1] * (1 - 2 * r))]


def male_haut(n):
    """Flughaut: Adern, die sich vom Finger zum Rand verästeln, Falten, versengter Rand mit Glutsaum. Nur die obere 3/4 der Tafel sind belegt."""
    col = np.zeros((n, n, 3), np.float32) + .1; emi = np.zeros((n, n, 3), np.float32); nor = np.zeros((n, n, 3), np.float32); nor[..., 2] = 1
    for nr, (art, (x, y, w, h)) in enumerate(HAUT.items()):
        x0, x1, y0, y1 = round(x * n), round((x + w) * n), round(y * n), round((y + h) * n); nx, ny = x1 - x0, y1 - y0; u = np.clip(((np.arange(nx) + .5) / nx - .004) / .992, 0, 1); v = np.clip(((np.arange(ny) + .5) / ny - .004) / .992, 0, 1); U, W = np.meshgrid(u, v); L, C = HMASS[art]; q = np.stack([U * L, (W - .5) * C * (.25 + .75 * U) if art != 'haut3' else (W - .5) * C, U * 0 + nr * 4.1], -1).reshape(-1, 3); R = lambda f, o=3, s=1, st=(1, 1, 1): rausch(q * st, f, o, 100 + nr * 9 + s).reshape(ny, nx)
        n1, n2 = R(.9), R(3.5, 4, 2); A = _aeste(U, W, L, C, nr, n1); rand = 1 - U + (n2 - .5) * .10; an = np.minimum(W, 1 - W) * C * (.25 + .75 * U); fing = np.exp(-(an / .10) ** 2); falten = np.sin(W * 34 + n1 * 9 + U * 3) * .5 + .5; fein = R(22, 3, 5)
        c = verlauf(np.clip(U * .75 + (n1 - .5) * .6 + .08, 0, 1), (0, '#3a0d10'), (.30, '#6a1512'), (.65, '#982615'), (1, '#7a1c12')); c = c * (.72 + .30 * falten * U + .28 * fein + .25 * (n2 - .5))[..., None]; c = mixc(c, hexc('#250a0c'), np.clip(A * .85 + fing * .55, 0, 1)); saum = ss(.15, .015, rand) if art != 'haut4' else U * 0; c = mixc(c, hexc('#140809'), saum * .9)
        gl = np.clip(ss(.026, .003, np.abs(rand - .016)) * .82 * (art != 'haut4') + A * ss(.35, .9, n2 + .25 * n1) * .42 + saum * ss(.60, .72, R(9, 3, 7)) * .9, 0, 1); warm = .10 * (1 - fing) * ss(0, .4, U) * (1 - saum); em = verlauf(gl, *GLUT) * np.minimum(1, gl * 2)[..., None] + (warm * (.6 + .8 * n1))[..., None] * hexc('#ff4a10') * .55
        H = .018 * A + .010 * falten * U + .003 * fein + .02 * fing; gx = np.gradient(H, axis=1) * nx / L; gy = np.gradient(H, axis=0) * ny / C; nor[y0:y1, x0:x1] = unit(np.stack([-gx, -gy, np.ones_like(gx)], -1)); col[y0:y1, x0:x1] = np.clip(c, 0, 1); emi[y0:y1, x0:x1] = np.clip(em, 0, 1)
    return col, emi, nor * .5 + .5


def _aeste(U, W, L, C, nr, n1):
    """Verästelte Adern als Abstand zu zufällig wachsenden Zweigen."""
    r = RNG(50 + nr); st = []
    def zweig(p, d, l, w, t):
        a = p
        for _ in range(int(l / .10)):
            d = d + r.normal(0, .07); b = a + .10 * np.array([np.cos(d), np.sin(d)])
            if not (-.02 < b[1] / C + .5 < 1.02) or b[0] > L: break
            st.append((*a, *b, w)); a = b; w *= .985
            if t < 3 and r.random() < .11: zweig(a, d + r.choice([-1, 1]) * r.uniform(.25, .55), l * r.uniform(.35, .7), w * .62, t + 1)
    for s_ in (-1, 1):
        for x in np.arange(.25, L * .9, .62): zweig(np.array([x + r.uniform(-.1, .1), s_ * C / 2]), -s_ * r.uniform(.22, .42), r.uniform(1.2, 2.8), .017, 0)
    for y in np.linspace(-.35, .35, 4): zweig(np.array([.05, y * C]), r.uniform(-.1, .1), L * .9, .020, 0)
    return _strecken(U * L, (W - .5) * C, np.array(st))


@njit(parallel=True, fastmath=True, cache=True)
def _strecken(X, Y, S_):
    o = np.zeros(X.shape); nz = 48; L = X.max() + 1e-6; Z = [[0 for _ in range(0)] for _ in range(nz)]
    for j in prange(X.shape[0]):
        for i in range(X.shape[1]):
            x, y = X[j, i], Y[j, i]; m = 0.0
            for k in range(S_.shape[0]):
                ax, ay, bx, by, w = S_[k, 0], S_[k, 1], S_[k, 2], S_[k, 3], S_[k, 4]
                if x < min(ax, bx) - .07 or x > max(ax, bx) + .07 or y < min(ay, by) - .07 or y > max(ay, by) + .07: continue
                dx, dy = bx - ax, by - ay; h = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-12))); d = sqrt((x - ax - h * dx) ** 2 + (y - ay - h * dy) ** 2); m = max(m, exp(-(d / w) ** 2))
            o[j, i] = m
    return o
