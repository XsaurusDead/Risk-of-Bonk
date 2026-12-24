"""Die Hallensäule des Schlosses: kannelierter Unterteil, Sternband, gewundener Schaft mit Goldfäden, Kapitell aus zwei Blattkränzen mit Goldschnecken.
Drei feste Feinheiten (Einzeldatei, PC, Quest): Die Kanten des Netzes folgen den Rillen, darum bleibt die Form auch mit wenigen Dreiecken klar."""
from teile import *
from m_moebel import band_rund
from m_licht import wulst
import bau as _b
from asset import pulst

STEIN = '#f2e8d8'


def fein(voll_, pc, quest): return voll_ if ganz() else pc if voll() else quest


def mantel(R, W, Y, stoff='stein', rep=3, c=STEIN, streu=0.0, u0=0.31):
    """Rundum geschlossenes Netz: R, W (Winkel) als Felder [Umlauf+1, Reihe], Y je Reihe. Die Spiegelkanten der Textur liegen auf Netzkanten, wenn der Umlauf durch 2·rep teilbar ist."""
    nt, ny = R.shape[0] - 1, R.shape[1]; Yb = np.broadcast_to(Y, R.shape); P = np.stack([np.cos(W) * R, Yb, np.sin(W) * R], -1); j = np.arange(nt + 1)[:, None] * np.ones((1, ny))
    F = _b._gitter(nt + 1, ny); U = uv(stoff, Yb, j / nt * rep * 2 * STREIFEN[stoff][3], u0); Q = P.reshape(-1, 3); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]])
    if (fn * (Q[F[:, 0]] * [1, 0, 1])).sum() < 0: F = F[:, ::-1]
    m = M(Q, np.zeros_like(Q), U.reshape(-1, 2), np.ones((len(Q), 3)), np.zeros(len(Q)), F); m.N = normalen(Q, F); return m.f(c)


def weich(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


GLOCKE = np.array([(3.40, 0.189), (3.47, 0.196), (3.55, 0.211), (3.62, 0.235), (3.68, 0.266), (3.72, 0.289), (3.748, 0.294)])
def glocke(y): return np.interp(y, GLOCKE[:, 0], GLOCKE[:, 1])


def akanthus(y0, h, b, aus, k):
    """Ein Kapitellblatt: liegt unten an der Glocke an, rollt oben nach außen und unten zurück. Rand gelappt, Mittelrippe, Spitze vergoldet."""
    nu, nv = fein(8, 4, 2), fein(22, 8, 3); s = np.linspace(0, 1, nv + 1) if ganz() else np.array([0, 0.2, 0.36, 0.5, 0.63, 0.74, 0.83, 0.91, 1.0]) if voll() else np.array([0, 0.55, 0.82, 1.0]); q = np.array([(glocke(y0) + 0.003, y0), (glocke(y0 + 0.45 * h) + 0.010, y0 + 0.45 * h), (glocke(y0 + 0.75 * h) + 0.024, y0 + 0.76 * h), (glocke(y0 + 0.8 * h) + 0.052 * aus, y0 + 0.95 * h), (glocke(y0 + 0.8 * h) + 0.088 * aus, y0 + 0.985 * h), (glocke(y0 + 0.8 * h) + 0.108 * aus, y0 + 0.90 * h), (glocke(y0 + 0.8 * h) + 0.098 * aus, y0 + 0.82 * h)])
    K = spline([tuple(p) for p in q], 12); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; L /= L[-1]; r, y = np.interp(s, L, K[:, 0]), np.interp(s, L, K[:, 1]); T = np.gradient(np.stack([r, y], -1), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); aussen = np.stack([T[:, 1], -T[:, 0]], -1)   # weg von der Säule
    w = b * (0.62 + 0.38 * np.sin(np.pi * np.clip(s * 0.92 + 0.06, 0, 1))) * (1 - 0.90 * np.clip((s - 0.55) / 0.45, 0, 1) ** 2.2); w = w * (1 + (0.17 if voll() else 0) * np.cos(TAU * (s * 4.0 + 0.5)) * (1 - s))
    x = np.linspace(-1, 1, nu + 1)[:, None]; hoch = 0.016 * (1 - x ** 2) * np.sin(np.pi * np.clip(s * 0.8 + 0.15, 0, 1))[None] + (0.006 * np.exp(-(x / 0.16) ** 2) if voll() else 0.004 * (x == 0)); hoch = hoch - 0.007 * (np.abs(x) ** 4) * (voll() * np.cos(TAU * (s * 4.0 + 0.5)))[None] * (1 - s[None])
    X = x * w[None]; Rr = r[None] + aussen[:, 0][None] * hoch; Yy = y[None] + aussen[:, 1][None] * hoch; P = np.stack([X, Yy, Rr], -1)   # Blatt zeigt nach +z
    Q = P.reshape(-1, 3); F = _b._gitter(nu + 1, nv + 1); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = F if fn[:, 2].sum() > 0 else F[:, ::-1]
    su, xu = np.broadcast_to(s, X.shape), np.broadcast_to(x, X.shape); U = uv('blatt', 0.10 + 0.80 * su, xu * 0.46 + 0.5, 0.25 * (k % 4), band=True)
    g = np.clip(weich(su, 0.50, 0.86) + weich(np.abs(xu), 0.80, 1.0) * weich(su, 0.1, 0.45) * 0.75, 0, 1).reshape(-1); tief = (0.62 + 0.46 * weich(su, 0.0, 0.45) - 0.14 * (1 - np.abs(xu)) ** 8).reshape(-1, 1); C = (lin('#ffddaa') * 1.75 * (1 - g[:, None]) + lin('#ffa834') * 1.9 * g[:, None]) * tief
    m = M(Q, normalen(Q, F), U.reshape(-1, 2), C, g, F); i = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); ab = fein(10, 4, 2); R = _b._gitter(nu + 1, nv + 1 - ab); R = i[:, ab:].ravel()[R]; R = R if fn[:, 2].sum() < 0 else R[:, ::-1]
    n, inv = np.unique(R, return_inverse=True); return m + M(Q[n] - 0.0004 * m.N[n], -m.N[n], m.U[n], m.C[n] * 0.92, m.G[n], inv.reshape(-1, 3))


def reif(r, y, h, d, n):
    """Goldring um die Säule; am PC und auf der Quest mit wenigen Kanten, aber weich beleuchtet."""
    if ganz(): return wulst(r, y, h, d, n)
    q = [(r - d, y - h), (r + d * 0.62, y - h * 0.62), (r + d, y), (r + d * 0.62, y + h * 0.62), (r - d, y + h)] if voll() else [(r - d, y - h), (r + d, y - h * 0.25), (r + d, y + h * 0.25), (r - d, y + h)]
    w = np.linspace(0, TAU, n + 1)[:, None]; A = np.array(q); m = mantel(np.ones((n + 1, 1)) * A[:, 0][None], w * np.ones((1, len(q))), A[:, 1], 'metall', 2, GOLD); m.G = np.ones(len(m.P)); return m


def goldfaden(R, dreh, y0, y1, phase, rad):
    y = np.linspace(y0, y1, fein(44, 13, 2)); w = phase - dreh * (y - y0); r = R(y); return rohr(np.stack([np.cos(w) * r, y, np.sin(w) * r], -1), rad, 5 / S.q / (0.72 if S.spar and voll() else 1), 'metall', GOLD, 1.0, zu=False)


@modell('ColumnRound', 'Gewundene Sternensäule', 'Architektur', anzahl=16, ao=0.5, note='Kannelierter Fuß, Sternband, gewundener Schaft mit Goldfäden, Kapitell aus 16 Blättern mit Goldschnecken; Kristalle am Sockel pulsen')
def saeule(a):
    S.spar = True; sk = 1.0 if voll() else 0.45; nr = fein(64, 32, 16); ring = lambda r, y, h, d, n=nr: reif(r, y, h, d, n)
    # Sockel und Fuß (attische Form: zwei Wülste, dazwischen eine Kehle)
    a += quader(0.640, 0.20, 0.640, 'stein', 0.020, 0, '#e6dac8', tl=0.4, skal=sk, lf=True).t(0, 0.10, 0); a += quader(0.560, 0.07, 0.560, 'stein', 0.014, 0, STEIN, tl=0.4, skal=sk).t(0, 0.234, 0)
    fuss = [(0.262, 0.268), (0.292, 0.276), (0.306, 0.300), (0.302, 0.328), (0.280, 0.346), (0.262, 0.352), (0.246, 0.372), (0.242, 0.392), (0.254, 0.410), (0.264, 0.414), (0.276, 0.430), (0.274, 0.450), (0.256, 0.464), (0.238, 0.468), (0.226, 0.500)]
    if not voll(): fuss = [(0.270, 0.268), (0.306, 0.300), (0.284, 0.345), (0.246, 0.375), (0.250, 0.408), (0.277, 0.438), (0.238, 0.468), (0.226, 0.500)]
    fuss = fuss if ganz() or not voll() else [fuss[i] for i in (0, 1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 14)]; pr = np.array(spline(fuss, 3) if ganz() else fuss); w = np.linspace(0, TAU, nr + 1)[:, None]; a += mantel(np.ones((nr + 1, 1)) * pr[:, 0][None], w * np.ones((1, len(pr))), pr[:, 1], rep=2 if nr % 6 else 3)
    a += ring(0.248, 0.383, 0.010, 0.008) if voll() else M()
    # unterer Schaft: senkrechte Kanneluren, oben und unten rund auslaufend
    RU = lambda y: np.interp(y, [0.50, 1.0, 1.56], [0.224, 0.222, 0.214]); nt = fein(128, 64, 32); y = np.array([0.50, 0.53, 0.55, 0.58, 0.63, 0.9, 1.15, 1.42, 1.47, 1.50, 1.52, 1.56]) if ganz() else np.array([0.50, 0.535, 0.56, 0.62, 1.43, 1.49, 1.515, 1.56]) if voll() else np.array([0.50, 0.55, 1.50, 1.56]); W = np.linspace(0, TAU, nt + 1)[:, None] * np.ones((1, len(y)))
    tief = np.sqrt(np.clip(np.minimum((y - 0.53) / 0.10, (1.52 - y) / 0.10), 0, 1)) if voll() else np.array([0, 1, 1, 0.0]); rille = tief[None] * np.abs(np.sin(8 * W)) ** 0.75; m = mantel(RU(y)[None] * (1 - 0.10 * rille), W, y, rep=4); m.C = m.C * (1 - 0.42 * rille.reshape(-1, 1) ** 1.5); a += m
    # Sternband zwischen zwei Goldringen
    a += band_rund(0.2205, 1.625, 0.128, n=nr / S.q / (0.72 if voll() else 1)); 
    for yy in (1.556, 1.694): a += ring(0.216, yy, 0.014, 0.012)
    # oberer Schaft: acht Wülste winden sich nach oben, in jeder zweiten Rille liegt ein Goldfaden
    y0, y1, um = 1.69, 3.385, 2.35; RO = lambda y: np.interp(y, [y0, 2.4, y1], [0.216, 0.206, 0.190]); nt = fein(96, 40, 24); ny = fein(56, 14, 7); y = np.r_[y0, y0 + 0.02, np.linspace(y0 + 0.07, y1 - 0.07, ny), y1 - 0.02, y1] if voll() else np.r_[y0, np.linspace(y0 + 0.06, y1 - 0.06, ny), y1]; ph = np.linspace(0, TAU, nt + 1)[:, None] + np.pi / 8
    au = np.sqrt(np.clip(np.minimum((y - y0 - 0.015) / 0.09, (y1 - 0.015 - y) / 0.09), 0, 1)); lob = np.abs(np.cos(4 * ph)) ** 0.62; R = RO(y)[None] * (1 + (0.050 * lob - 0.150 * (1 - lob)) * au[None]); W = ph - um * (y - y0)[None]; m = mantel(R, W, y, rep=4 if nt % 8 == 0 else 3); m.C = m.C * (1 - 0.46 * ((1 - lob) * au[None]).reshape(-1, 1) ** 1.3)
    a += m
    if not voll():   # Quest: Goldfaden als schmales Band in jeder zweiten Rille
        yb = y[1:-1]; b = 0.011
        for k in range(4):
            w0 = np.pi / 8 + k * np.pi / 2 - um * (yb - y0); rr = RO(yb) * 0.876; Q = np.concatenate([np.stack([np.cos(w0 + s * b / rr) * rr, yb + s * b * 0.45, np.sin(w0 + s * b / rr) * rr], -1) for s in (-1, 1)]); N = np.tile(np.stack([np.cos(w0), 0 * yb, np.sin(w0)], -1), (2, 1)); F = _b._gitter(2, len(yb)); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = F if (fn * N[F[:, 0]]).sum() > 0 else F[:, ::-1]
            a += M(Q, N, uv('metall', np.tile(yb, 2), np.repeat([0.01, 0.03], len(yb)), 0.2), np.ones((len(Q), 3)) * lin(GOLD) * 1.15, np.ones(len(Q)), F)
    if voll():
        for k in range(4): a += goldfaden(lambda y: RO(y) * 0.866, um, y0 + 0.10, y1 - 0.10, np.pi / 8 + k * np.pi / 2 - um * 0.10, 0.0095)
        for k in range(4 if ganz() else 0):
            for yy in (y0 + 0.10, y1 - 0.10): wk = np.pi / 8 + k * np.pi / 2 - um * (yy - y0); a += kugel(0.0125, 8, 'metall', GOLD, 1.0).t(np.cos(wk) * RO(yy) * 0.885, yy, np.sin(wk) * RO(yy) * 0.885)
    # Hals, Kapitell mit zwei Blattkränzen, Schnecken unter den Ecken der Platte
    for yy, r in ((0.503, 0.228), (3.392, 0.194)): a += ring(r, yy, 0.016, 0.012)
    pg = GLOCKE[:, ::-1] if ganz() else GLOCKE[[0, 2, 4, 5, 6], ::-1] if voll() else GLOCKE[[0, 3, 6], ::-1]; a += mantel(np.ones((nr + 1, 1)) * pg[:, 0][None], w * np.ones((1, len(pg))), pg[:, 1], rep=2 if nr % 6 else 3, c='#e6d8c4')
    for k in range(8): a += akanthus(3.398, 0.185, 0.066, 0.80, k).r(0, k * 45 + 22.5, 0)
    for k in range(8): a += akanthus(3.425, 0.300, 0.074, 1.0 if k % 2 == 0 else 1.18, k + 2).r(0, k * 45, 0)
    for k in range(4):
        if voll(): v = schnecke(0.050, 1.45, n=fein(30, 30, 8), d=0.0115) + (niete(0.014).t(0, 0, 0.004) + niete(0.014).r(0, 180, 0).t(0, 0, -0.004) if ganz() else M()); v = v.r(0, -90, 0).t(0, 3.690, 0.372)
        else: v = dreh([(0.0, -0.014), (0.046, -0.010), (0.046, 0.010), (0.0, 0.014)], 7 / S.q, 'metall', GOLD, 1.0, hart=20).r(0, 0, 90).t(0, 3.695, 0.368)
        a += v.r(0, 45 + k * 90, 0)
    a += quader(0.600, 0.075, 0.600, 'stein', 0.018, 0, STEIN, tl=0.4, skal=sk).t(0, 3.782, 0); a += quader(0.658, 0.105, 0.658, 'stein', 0.022, 0, '#e6dac8', tl=0.4, skal=sk, lf=True).t(0, 3.872, 0); a += quader(0.620, 0.070, 0.620, 'stein', 0.010, 0, STEIN, tl=0.4, skal=sk).t(0, 3.955, 0)
    for k in range(4):
        a += stern(0.047, 0.008).t(0, 3.872, 0.330).r(0, k * 90, 0)
        if voll():
            a += leiste(0.560, 0.010, 0.008).t(0, 3.822, 0.303).r(0, k * 90, 0); a += leiste(0.520, 0.010, 0.008).t(0, 0.262, 0.2815).r(0, k * 90, 0)
            for s in (-1, 1) if ganz() else (): a += niete(0.011).t(s * 0.245, 3.872, 0.330).r(0, k * 90, 0)
        an = np.radians(k * 90); a.teil(juwel(0.040, 0.060, d=0.014).t(0, 0.115, 0.3215).r(0, k * 90, 0), (np.sin(an) * 0.3215, 0.115, np.cos(an) * 0.3215), pulst(0.05, 4))
