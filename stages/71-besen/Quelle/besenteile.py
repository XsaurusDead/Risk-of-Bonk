"""Bausteine der Besen: Reisig, Sattel, Steigbügel, Köpfe, Flügel, Bänder, Laternen. y = Flugrichtung, z = oben, x = rechts, 4 Einheiten = 1 m."""
from stabteile import *
import stabteile, natur
stabteile.beidseits = lambda m, d=.004: m   # im Spiel sind die Flächen beidseitig, Rückseiten brauchen keine eigenen Dreiecke
beidseits = stabteile.beidseits
from besenbau import besen
from s_holz import aus, ri, kralle
from s_kunst import zahnrad
from s_elemente import flocke
from bau import pingpong, _gitter, uv
from natur import rampe
OBEN = TAU / 4
sin, cos, pi = np.sin, np.cos, np.pi
glatt01 = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
summe = lambda g: sum(g, M())


def ringe(y, R, b=.020, h=.026, c=GO, n=None, art='rund', stoff='metall', g=1.0):
    """Zierring, sparsam: rund oder als Kordel."""
    if art == 'kordel': um = max(4, round(TAU * R / (b * 9))); a = np.linspace(0, TAU, um * nq(8, 6, 4) + 1); w = np.linspace(0, TAU, nq(9, 7, 5))[:-1]; m = rohr(np.stack([np.cos(a) * (R + b * .7), 0 * a, np.sin(a) * (R + b * .7)], 1), 1.0, stoff=stoff, c=c, quer=np.stack([np.cos(w), .62 * np.sin(w)], 1) * b * 1.12, dreh_=um, up=(0, 1, 0))
    else: q = nq([(-b, -h), (b * .45, -h), (b * .95, -h * .5), (b * .95, h * .5), (b * .45, h), (-b, h)], [(-b * .5, -h), (b * .8, -h * .62), (b * .8, h * .62), (-b * .5, h)], [(-b * .5, -h), (b * .9, 0), (-b * .5, h)]); m = reif(R + b * .4, q, n or (nq(44, 28, 14) if R < .3 else nq(56, 38, 22)), stoff, c, fl=True)
    return (me(m, c) if stoff == 'metall' else gl(m, g)).t(0, y, 0)


def zierband(y0, y1, R0, R1=None, c=GO, stoff='zier', wdh=1.0, rand=.014, n=None, bauch=0.0, randc=None):
    """Graviertes Band um den Stiel mit Randstegen."""
    R1 = R0 if R1 is None else R1; t = np.linspace(0, 1, nq(5, 4, 3) if bauch else 2); m = dreh([(R0 + (R1 - R0) * q + bauch * np.sin(q * np.pi), y0 + (y1 - y0) * q) for q in t], n or nq(48, 30, 16), stoff, c, band=wdh, hart=60); return me(m, c) + ringe(y0, R0, rand * .8, rand, randc or c) + ringe(y1, R1, rand * .8, rand, randc or c)


stabteile.ringe, stabteile.zierband = ringe, zierband


def feder(p, d, o, l, b, c=('#c02010', '#ffb030'), kiel='#f8d890', bieg=.18, n=None, schlitz=0, seed=1, stoff='fahne', k=None, **_):
    """Feder: zwei Fahnen zum Kiel hin gefaltet, abgerundete Spitze; d = Richtung, o = Oberseite."""
    n = n or nq(14, 8, 4); k = k or nq(4, 3, 2); g = np.random.default_rng(seed); t = np.linspace(0, 1, n + 1); D = norm(np.asarray(d, float)); X = norm(np.cross(D, np.asarray(o, float))); R = np.stack([X, D, np.cross(X, D)], 1); y0, hs, lu, hv = STREIFEN[stoff]; m = M(); u0 = g.uniform(); w = b / 2 * np.interp(t, [0, .06, .22, .60, .86, .96, 1], [.16, .42, .80, 1, .86, .52, .10]); v = np.linspace(0, 1, k); kf = lin(kiel)
    ks = set(g.choice(np.arange(2, n), min(schlitz, max(0, n - 3)), replace=False)) if S.art != 'q' and schlitz else set(); ein = np.array([.80 if i in ks else 1.0 for i in range(n + 1)])[:, None]
    for s in (1, -1):
        X = s * w[:, None] * (1 if s > 0 else .84) * v[None] * np.where(v[None] > .5, ein, 1); Y = l * t[:, None] + v[None] * b * .30 * (1 - t[:, None]) - (1 - ein) * .3 * l / n * v[None]; Z = -bieg * l * t[:, None] ** 2 - .13 * b * v[None] ** 1.4 * np.ones_like(X); Q = np.stack([X, Y, Z], -1); du, dv = np.gradient(Q, axis=0), np.gradient(Q, axis=1); N = np.cross(dv, du) * s; N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); N = np.where(N[..., 2:] < 0, -N, N)
        U = np.stack([u0 + Y / lu, (y0 + 2 + np.clip(.5 + .5 * v[None] * np.ones_like(X), 0, 1) * (hs - 4)) / 2048], -1); C = misch(c[0], c[1], np.clip(t[:, None] * .95 + .16 * v[None], 0, 1).ravel()) * (1 + .09 * np.sin(np.arange(n + 1) * 2.1 + seed)[:, None] * np.ones((1, k))).reshape(-1, 1); mitte = (np.tile(v, n + 1) == 0)[:, None] * .75; C = C * (1 - mitte) + kf * mitte
        F = _gitter(n + 1, k); q = M(Q.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), None, None, F); q.C = np.clip(C, 0, 1.3); fn = np.cross(q.P[F[:, 1]] - q.P[F[:, 0]], q.P[F[:, 2]] - q.P[F[:, 0]]); q.F = F if (fn * q.N[F[:, 0]]).sum() > 0 else F[:, ::-1]; m = m + q
    if S.art != 'q' and l > .3: tt = np.linspace(0, .92, max(3, n // 2 + 1)); m = m + rohr(np.stack([0 * tt, l * tt, -bieg * l * tt ** 2 + b * .010], 1), lambda q: b * .034 * (1 - .82 * q), 3, 'horn', kiel)
    m = m.mat(R); m.P = m.P + np.asarray(p, float); return m


X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def nq(v, p, q):
    """Feinheit je Fassung; auf der Brille wird das freie Budget genutzt: S.fq = Anteil auf dem Weg zur PC-Fassung"""
    if S.art != 'q' or not isinstance(q, int) or not isinstance(p, int) or q == 0: return je(voll=v, pc=p, q=q)
    return int(round(q + max(0, p - q) * S.fq))


def standardbogen(hoch=.16, tief=.05, wx=0.0, wz=0.0, ph=.4):
    """Der Stiel steigt nach vorn leicht an und senkt sich hinten; wx, wz = krumm gewachsen."""
    return lambda y: (wx * sin(y * 1.15 + ph), hoch * np.clip((y - .9) / 3, 0, 2) ** 2 - tief * np.clip((-y - .7) / 2, 0, 2) ** 1.6 + wz * sin(y * 1.7 + ph * 2))


# ------------------------------------------------------------------ Reisig
def zweige(PF, r0, r1, C0, C1, stoff='rinde', n=4, g=0.0, seed=1, mat=None, dick=None):
    """Viele dünne Zweige auf einmal: PF (Zweige, Punkte, 3)."""
    z = np.random.default_rng(seed); m, k = PF.shape[:2]; T = norm(np.gradient(PF, axis=1)); X = norm(np.cross(T, norm(z.normal(size=(m, 1, 3))))); Y = np.cross(T, X); t = np.linspace(0, 1, k); r = (r0 * (1 - t) ** .75 + r1)[None] * (z.uniform(.75, 1.25, (m, 1)) if dick is None else dick[:, None]); a = np.arange(n) * TAU / n
    D = X[:, :, None] * cos(a)[None, None, :, None] + Y[:, :, None] * sin(a)[None, None, :, None]; P = PF[:, :, None] + D * r[..., None, None]; y0, h, LU, HV = STREIFEN[stoff]; s = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(PF, axis=1), axis=2), 1)], 1); vb = min(.9, pi * r0 / HV * 1.6); v = z.uniform(0, 1 - vb, (m, 1, 1)) + vb * pingpong(2 * np.arange(n) / n)[None, None]
    U = np.stack([(s / LU + z.uniform(0, 1, (m, 1)))[:, :, None] * np.ones((1, 1, n)), (y0 + 2 + v * np.ones((1, k, 1)) * (h - 4)) / 2048], -1); C = (np.asarray(C0)[:, None] * (1 - t[None, :, None]) + np.asarray(C1)[:, None] * t[None, :, None])[:, :, None] * np.ones((1, 1, n, 1)); i = np.arange(m * k * n).reshape(m, k, n); j = np.roll(i, -1, 2); A, B, E, G = i[:, :-1].ravel(), j[:, :-1].ravel(), j[:, 1:].ravel(), i[:, 1:].ravel(); F = np.concatenate([np.stack([A, B, E], 1), np.stack([A, E, G], 1)])
    q = M(P.reshape(-1, 3), D.reshape(-1, 3), U.reshape(-1, 2), np.clip(C, 0, 1.3).reshape(-1, 3), np.full(m * k * n, float(g)), F); fn = np.cross(q.P[F[:, 1]] - q.P[F[:, 0]], q.P[F[:, 2]] - q.P[F[:, 0]]); q.F = F if (fn * q.N[F[:, 0]]).sum() > 0 else F[:, ::-1]; return q.stoff(mat) if mat else q


BUSCH = lambda t: np.interp(t, [0, .10, .28, .50, .72, .90, 1], [0, .34, .86, 1.0, .82, .48, .22])      # bauchig, läuft zur Spitze zusammen
FAECHER = lambda t: np.interp(t, [0, .2, .5, .8, 1], [0, .30, .66, .92, 1.0])                             # weit offen
SCHLANK = lambda t: np.interp(t, [0, .12, .35, .6, .85, 1], [0, .55, 1.0, .85, .42, .10])                   # Tropfen


def schweifknochen(a, y0, l, R, name='R', sek=None, glied=3, eltern='Stab', ruhig=1.0, eng=.17, kurve_=13, flach=1.0, tempo=(6, 9)):
    """Wurzel des Schweifs (schwingt gegen die Kurve) und je Sektor eine Kette, die im Fahrtwind flattert."""
    sek = sek or nq(8, 8, 6); g = nq(glied, glied, 2); w0 = a.kn(name + 'wurzel', (0, y0, 0), eltern, lenk=dict(k=(Z_, kurve_), s=(X_, kurve_ * .8), z=.75), ruhe=dict(r=[(Z_, 1.4 * ruhig, 1, 0), (X_, 1.2 * ruhig, 2, .3)])); ketten = []
    for i in range(sek):
        w = (i + .5) * TAU / sek; pf = [ri(w, eng * .7, y0), ri(w, R * .62, y0 - l * .36), ri(w, R * .60, y0 - l * .68)][:g] if g > 2 else [ri(w, eng * .7, y0), ri(w, R * .62, y0 - l * .48)]
        def b(j, w=w, i=i): f = tempo[i % 2]; ph = i * .31 - j * .17; return dict(ruhe=dict(r=[(aus(w), 1.6 * ruhig * (1 + j), 2, ph), (aus(w + pi / 2), 1.3 * ruhig * (1 + j), 3, ph * 1.7)]), auf=dict(r=[(aus(w), 2.2 * (1 + j * .6))]), stoss=dict(r=[(aus(w), -9 - 5 * j)]), extra={'Ladung': lambda p, w=w: dict(r=[(aus(w), 2.0 * ruhig * (.7 + j) * sin(TAU * (p * f + ph))), (aus(w + pi / 2), 1.5 * ruhig * (.7 + j) * sin(TAU * (p * (f + 1) + ph * 1.3)))])}, von=.1 * (i % 3))
        ketten.append(a.kette(f'{name}{i}_', pf, w0, fn=b))
    return w0, ketten


def reisig(a, y0=-1.42, l=2.0, R=.46, n=(260, 170, 74), farben=('#3a2414', '#7a5230', '#c89a5c'), stoff='rinde', r=.0165, form=BUSCH, eng=.155, wirr=1.0, kern='#2e1c10', seed=1, name='R', drall=.0, seiten=(5, 4, 3), g=0.0, streu=(.80, 1.06), flach=1.0, mat=None, knochen=None, spitze=.12, **k):
    """Schweif aus einzelnen Zweigen. Gibt (Wurzelknochen, Ketten, Spitzen je Sektor) zurück."""
    w0, KE = knochen or schweifknochen(a, y0, l, R, name, eng=eng, **k); z = np.random.default_rng(seed); m = nq(*n); kp = nq(9, 7, 4); t = np.linspace(0, 1, kp); w = np.arange(m) * 2.399963 + z.uniform(0, .5, m); lay = np.sqrt(z.uniform(.10, 1, m)); lay[: int(m * .42)] = z.uniform(.90, 1.04, int(m * .42)); L = l * z.uniform(*streu, m)
    rad_ = (eng * (.35 + .65 * lay))[:, None] * (1 - t)[None] ** 1.5 + (R * lay)[:, None] * form(t)[None] * z.uniform(.86, 1.12, m)[:, None]; ww = w[:, None] + drall * t[None] + z.normal(0, .16 * wirr, (m, 1)) * t[None] ** 1.5; P = np.stack([cos(ww) * rad_, y0 - L[:, None] * t[None], sin(ww) * rad_ * flach], -1); no = z.normal(0, .020 * wirr, (m, kp, 3)); no[:, :1] = 0; P = P + np.cumsum(no, 1) * [1, .3, 1]
    c = z.uniform(0, 1, m); C0 = rampe(farben, .05 + .35 * c) * (.55 + .5 * lay[:, None]); C1 = rampe(farben, .55 + .45 * c); se = np.floor(((w % TAU) / TAU) * len(KE)).astype(int) % len(KE); enden = {i: [] for i in range(len(KE))}
    for i, kt in enumerate(KE):
        q = se == i
        if q.any(): a.entlang(zweige(P[q], r * nq(1, 1.12, 1.75), r * spitze, C0[q], C1[q], stoff, nq(*seiten), g, seed + i, mat), kt); enden[i] = P[q][:, -1]
    if kern:   # gerillter Kern: füllt das Bündel und trägt zwischen den Zweigen die Reliefs weiterer Ruten
        tt = np.linspace(0, 1, nq(16, 11, 7)); zu = lambda x: 1 - .97 * glatt01((x - .62) / .38); rk = lambda x: max(.012, (eng * .82 * (1 - x) ** 1.5 + R * .87 * float(form(x))) * zu(x)); f = nq(26, 19, 11); km = dreh([(rk(x), y0 - l * .97 * x) for x in tt][::-1], f * 2 / max(S.q, .01) if S.art == 'q' else f * 2 / S.q, stoff, '#ffffff', laengs=True, hohl=False, mod=lambda w, y: 1 + .075 * cos(f * w + drall * 2 + 2.2 * sin(y * 2.1)))
        km.C = km.C * 0 + rampe(farben, np.clip((y0 - km.P[:, 1]) / l * .55 + .10, 0, 1)) * (.62 + .30 * glatt01((np.hypot(km.P[:, 0], km.P[:, 2]) / np.maximum([rk(min(1, max(0, (y0 - q) / (l * .97)))) for q in km.P[:, 1]], 1e-3) - .93) / .14))[:, None]; km = gl(km.s_(1, 1, flach), g * .6); kt0 = w0; a.teil(km, kt0)
    return w0, KE, enden


def bund(a, y0, R, art='seil', c='#c8a468', c2=None, n=5, b=.026, eltern='Stab', luecke=.052):
    """Bindung, die den Schweif am Stiel hält. y0 = Mitte."""
    m = M(); L = n * luecke
    if art == 'seil':
        m = m + gl(schaft([(R * .96, y0 - L * .5), (R * .96, y0 + L * .5)], 'leder', '#3a2818', 24), 0) + rohr(helix(y0 - L * .5, y0 + L * .5, R + b * .55, n, n=nq(26, 18, 9) * n), b, nq(9, 7, 4) / S.q, 'seil', c)
    elif art == 'metall':
        m = m + zierband(y0 - L * .5, y0 + L * .5, R, R, c, rand=.022) + ringe(y0 - L * .5 - .03, R, .024, .022, c2 or c, art='kordel') + ringe(y0 + L * .5 + .03, R, .024, .022, c2 or c, art='kordel')
    elif art == 'leder':
        m = m + gl(schaft([(R, y0 - L * .5), (R + .012, y0), (R, y0 + L * .5)], 'leder', c, 30), .25) + ringe(y0 - L * .42, R + .01, .012, .016, c2 or GO) + ringe(y0 + L * .42, R + .01, .012, .016, c2 or GO)
    a.teil(m, eltern); return m


def koernung(prof, stoff='rinde', c='#8a6440', knoten=(), n=34, wel=.05, g=0.0, dr=1.6):
    """Stiel aus gewachsenem Holz: leicht unrund, mit Astknoten [(Winkel, y, Höhe, Weite)]."""
    def f(w, y):
        r = 1 + wel * (.6 * cos(3 * w + y * dr) + .4 * cos(5 * w - y * 2.3 * dr + 1) + .5 * sin(y * 4.1))
        for wk, yk, h, b in knoten: d = np.angle(np.exp(1j * (w - wk))); r = r + h * np.exp(-(d / .62) ** 2 - ((y - yk) / b) ** 2)
        return r
    return gl(schaft(prof, stoff, c, n, mod=f, fein=5), g)


# ------------------------------------------------------------------ Sattel und Bügel
def sattel(a, c='#6a3c20', rand='#d8b070', stoff='leder', randstoff='seil', y=(-.66, .62), w=(.40, .15), z0=.115, hoch=.10, heck=.15, nase=.06, g=.22, muster=None, nieten=None, knopf=None, eltern='Stab', drape=1.28, dick=.026, seed=1, naht=True):
    """Gewölbter Sattel: hinten breit mit aufgestelltem Rand, vorn schmal. muster: 'raute' (gesteppt), 'streif'."""
    ya, yb = y; nu, nv = nq(26, 14, 7), nq(26, 14, 7)
    B = lambda v: np.interp(v, [0, .10, .30, .58, .84, 1], [w[0] * .72, w[0] * .97, w[0], (w[0] * .45 + w[1] * .55), w[1] * 1.02, w[1] * .74]); H = lambda v: z0 + hoch * (.62 + .38 * cos((v - .5) * 2)) + heck * np.clip(1 - v / .30, 0, 1) ** 2.1 + nase * np.clip((v - .74) / .26, 0, 1) ** 2
    def ob(u, v, off=0.0):
        x = (u - .5) * 2; e = x * drape; b = B(v); X = sin(e) / sin(drape) * b * (1 + .06 * np.abs(x)); Z = H(v) - b * .62 * (1 - cos(e)) - .020 * (1 - np.abs(x)) * sin(v * pi); st = 0
        if muster == 'raute': p = np.abs(sin((x * 1.5 + v * 4.2) * pi)) * np.abs(sin((x * 1.5 - v * 4.2) * pi)); st = .020 * p ** .45 * (1 - np.abs(x) ** 6)
        elif muster == 'streif': st = .014 * np.abs(sin(v * pi * 9)) ** .5 * (1 - np.abs(x) ** 6)
        return np.stack([X, ya + (yb - ya) * v, Z + st + off], -1)
    m = gl(flaeche(ob, nu / S.q, nv / S.q, stoff, c, dick=dick * 1.6, beid=True), g); t = np.linspace(0, 1, nq(30, 16, 7)); o = lambda u, v: ob(np.asarray(u, float), np.asarray(v, float), -dick * .4)
    P = np.vstack([o(0 * t + 0.0, t), o(t, 0 * t + 1)[1:-1], o(0 * t + 1, t[::-1]), o(t[::-1], 0 * t)[1:-1]]); m = m + gl(rohr(P, .017, nq(8, 5, 3) / S.q, randstoff, rand, geschlossen=True), 1.0 if randstoff == 'metall' else .1)
    if naht and S.art != 'q': P2 = np.vstack([ob(0 * t + .10, .06 + .88 * t, dick * 1.02), ob(.10 + .80 * t, 0 * t + .94, dick * 1.02)[1:-1], ob(0 * t + .90, .94 - .88 * t, dick * 1.02), ob(.90 - .8 * t, 0 * t + .06, dick * 1.02)[1:-1]]); m = m + rohr(P2, .0065, 4 / S.q, 'seil', rand, geschlossen=True)
    if muster == 'raute':   # Steppnähte über Kreuz
        k = nq(9, 7, 5); g_ = lambda u, v: ob(u, v, dick * 1.02)
        for i in range(-2, nq(5, 5, 4)):
            for q in (1, -1): u = np.linspace(.12, .88, k); v = .14 + (i + (u if q > 0 else 1 - u) * 1.9) * .17; j = (v > .07) & (v < .93); m = m + (gl(rohr(g_(u[j], v[j]), .0055, 3, 'seil', rand), .2) if j.sum() > 2 else M())
    if nieten and S.art != 'q':
        for v in np.linspace(.06, .94, 9):
            for u in (.045, .955): m = m + me(kugel(.018, 8, 'metall', nieten).t(*ob(np.array(u), np.array(v), dick * .75)), nieten)
    if knopf: m = m + auge_stein(ob(np.array(.5), np.array(.05), dick * .7), (0, -.6, 1), .036, knopf, rand, 9)
    # Unterbau und Riemen um den Stiel
    m = m + gl(schaft([(.128, ya + .20), (.140, ya + .26), (.140, ya + .34), (.128, ya + .40)], 'leder', c, 24), g) + gl(schaft([(.122, yb - .36), (.134, yb - .30), (.134, yb - .22), (.122, yb - .16)], 'leder', c, 24), g)
    a.teil(m, eltern); return lambda u, v, h=0.0: ob(np.array(float(u)), np.array(float(v)), h)


def buegel(a, c=GO, riemen='#4a2c18', y=-.10, tief=1.12, x=.27, art='metall', eltern='Stab', br=.15, zier=None):
    """Zwei Steigbügel an Lederriemen; pendeln, legen sich im Fahrtwind nach hinten."""
    for q in (1, -1):
        s = 'r' if q > 0 else 'l'; P0 = A3(q * x * .72, y, .06); P1 = A3(q * (x + .05), y - .02, -tief * .52); P2 = A3(q * (x + .06), y - .03, -tief)
        k0 = a.kn('Riemen' + s, P0, eltern, ruhe=dict(r=[(X_, 2.4, 2, .1 * q), (Y_, 1.6, 3, .2 * q)]), auf=dict(r=[(X_, -17)]), stoss=dict(r=[(X_, -16)]), lenk=dict(k=(Y_, 16), s=(X_, 12), z=.6)); k1 = a.kn('Buegel' + s, P1, k0, ruhe=dict(r=[(X_, 3, 2, .1 * q - .12), (Z_, 7, 1, .3)]), auf=dict(r=[(X_, -9)]), extra={'Ladung': lambda p, q=q: dict(r=[(X_, 2.2 * sin(TAU * (p * 5 + q * .1)))])})
        bd = lambda A, B, b=.075: gl(rohr([A, (A + B) / 2 + A3(q * .012, 0, 0), B], 1.0, stoff='leder', c=riemen, quer=[(-.011, -b / 2), (.011, -b / 2), (.011, b / 2), (-.011, b / 2)], up=(0, 1, 0), runde=False), .15)
        a.teil(bd(P0, P1), k0); a.teil(bd(P1, P2), k1); a.teil(me(rohr([P1 + A3(q * .016, dy, dz) for dy, dz in ((-.055, -.03), (.055, -.03), (.055, .05), (-.055, .05))], .010, 5, 'metall', c, geschlossen=True), c), k0)
        if art == 'metall':   # Bügel: Bogen mit Trittplatte
            w = np.linspace(-.12, pi + .12, nq(18, 13, 7)); m = me(rohr(np.stack([0 * w + P2[0], P2[1] + cos(w) * br, P2[2] - br * 1.25 + sin(w) * br * 1.22], 1), lambda t: .020 + .010 * np.abs(2 * t - 1) ** 2, nq(9, 7, 4) / S.q, 'metall', c), c) + me(rohr([P2 + A3(0, -br * 1.08, -br * 1.36), P2 + A3(0, br * 1.08, -br * 1.36)], 1.0, stoff='metall', c=c, quer=[(-.055, -.014), (.055, -.014), (.055, .014), (-.055, .014)], up=(0, 0, 1), runde=False), c)
            m = m + me(kugel(.026, 9, 'metall', zier or c).t(*P2), zier or c)
        else:   # Seilschlaufe mit Holztritt
            w = np.linspace(0, pi, nq(16, 12, 6)); m = rohr(np.stack([0 * w + P2[0], P2[1] + cos(w) * br * .92, P2[2] - br * 1.3 + sin(w) * br * 1.25], 1), .017, nq(7, 6, 4) / S.q, 'seil', c) + gl(rohr([P2 + A3(0, -br * 1.2, -br * 1.32), P2 + A3(0, br * 1.2, -br * 1.32)], .036, nq(12, 9, 5) / S.q, 'eiche', zier or '#a8784a'), .1)
        a.teil(m, k1)


# ------------------------------------------------------------------ Köpfe (Nacken im Ursprung, blicken nach +y)
def ort(m, p, s=1.0): m = m.kopie(); m.P = m.P * s + np.asarray(p, float); m.U = m.U * [max(1., s), 1]; return m   # Stoff bleibt beim Vergrößern gleich fein
KOPFLENK = dict(k=(Z_, -16), s=(X_, 12), z=.25)


def vogelkopf(a, name, p, s, eltern='Stab', oben='#c8843a', unten='#fff0d4', schnabel=('#f0b040', '#2a2024'), auge='#ffb010', stoff='gefieder', haken=1.0, lang=1.0, kamm=None, g=.35, bart='#4a2a14', nick=0, oeffnen=10, hals=True):
    """Greifvogelkopf (haken=1), Rabe (haken .35, lang 1.4) … mit beweglichem Schnabel. p = Nacken, s = Größe."""
    O = lambda m: ort(m, p, s); B = lambda *q: A3(*q); k = a.kn(name, p, eltern, ruhe=dict(r=[(Z_, 5, 1, 0), (X_, 3, 3, .2)]), auf=dict(r=[(X_, 7 + nick)]), stoss=dict(r=[(X_, 12)]), lenk=KOPFLENK)
    def kf(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); f = sdf.smin(sdf.ellipsoid(Q, B(0, .075, .014), B(.054, .062, .050)), sdf.cone(Q, B(0, -.06, -.004), B(0, .02, .006), .050, .050), .03); f = sdf.smin(f, sdf.ellipsoid(Q, B(0, .124, .004), B(.028, .028, .026)), .025); f = sdf.smin(f, sdf.cone(Q, B(.030, .060, .046), B(.036, .114, .036), .010, .007), .012); return sdf.smax(f, -sdf.ellipsoid(Q, B(.058, .092, .024), B(.016, .018, .015)), .008)
    m = weichform(kf, (-.09, -.12, -.07), (.09, .18, .10), .0045, 2800, 'atlas', '#ffffff', stoff, pc=.55, q=.17); o = np.clip((m.P[:, 2] - .010) / .025 + .5, 0, 1); bt = np.exp(-(((m.P[:, 1] - .075) / .012) ** 2)) * (np.abs(m.P[:, 0]) > .03) * (m.P[:, 2] < .018); m.C = misch(unten, oben, o) * m.C; m.C = m.C * (1 - bt[:, None] * .75) + lin(bart) * bt[:, None] * .75; a.teil(O(gl(m, g)), k)
    h = haken; a.teil(O(gl(dorn(kurve([(0, .128, .010), (0, .128 + .036 * lang, .014), (0, .128 + .058 * lang, .014 - .016 * h), (0, .128 + (.060 - .008 * h) * lang, .010 - .036 * h)]), .0195, .0015, 13, 'horn', schnabel, 4, rille=0), .65) + gl(kugel(.018, 12, 'horn', schnabel[0]).s_(1, .7, .9).t(0, .130, .010), .5)), k)
    ks = a.kn(name + 'schnabel', p + A3(0, .115, -.008) * s, k, auf=dict(r=[(X_, -oeffnen)]), stoss=dict(r=[(X_, -26)]), extra={'Idle': lambda q: dict(r=[(X_, -16 * np.maximum(0, sin(TAU * q * 9)) * np.exp(-((q - .62) / .05) ** 2))])}); a.teil(O(gl(dorn(kurve([(0, .112, -.008), (0, .112 + .036 * lang, -.010), (0, .112 + .048 * lang, -.016)]), .0130, .002, 9, 'horn', (schnabel[0], '#3a2a20'), 3, rille=0), .6)), ks)
    for q in (1, -1): a.teil(O(kugel(.0150, 14, 'weiss', auge).stoff('leucht').t(q * .0435, .092, .024) + kugel(.0080, 9, 'weiss', '#140a04').t(q * .0518, .096, .026)), k)
    if hals:
        for j in range(nq(4, 3, 2)):
            n = nq(13, 11, 7); y = -.075 + .034 * j * nq(3, 4, 6) / 4; r = .050 + .004 * j
            for i in range(n): w = (i + .5 * (j % 2)) * TAU / n; a.teil(O(gl(feder(ri(w, r, y + .034), ri(w, .20, -1), ri(w), .074, .042, (unten, oben) if sin(w) < -.2 else (oben, kamm or unten), kamm or unten, .10, n=nq(6, 4, 2), seed=i + j * 17), g * .8)), k)
    for i in range(nq(5, 5, 3)): u = (i - (nq(5, 5, 3) - 1) / 2) / 2; a.teil(O(gl(feder((u * .024, .078, .056 - .012 * abs(u)), (u * .3, -1, .34 - .1 * abs(u)), (u * .3, .3, 1), .13 - .02 * abs(u), .046, (oben, kamm or unten), kamm or unten, -.10, n=nq(8, 6, 4), seed=i + 60, schlitz=0), .4)), k)
    return k


def drachenkopf(a, name, p, s, eltern='Stab', haut=('#2a1016', '#6a1c1c', '#c86a3a'), horn=('#1a1216', '#d8b890'), auge='#ffc020', stoff='schuppe', g=.4, zahn='#f8ecd0', rachen='#ff5010', hoerner=2, maul=(-7, -26), lenk=KOPFLENK, stachel=True, pc=.42):
    """Drachenkopf mit Kiefer, Zähnen, Hörnern und Glut im Rachen."""
    O = lambda m: ort(m, p, s); B = lambda *q: A3(*q); k = a.kn(name, p, eltern, ruhe=dict(r=[(Z_, 4, 1, 0), (X_, 2.5, 2, .2)]), auf=dict(r=[(X_, 4)]), stoss=dict(r=[(X_, 12)]), lenk=lenk)
    def kf(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); f = sdf.smin(sdf.ellipsoid(Q, B(0, .13, .035), B(.135, .20, .115)), sdf.cone(Q, B(0, .20, .015), B(0, .54, -.004), .112, .070, 1.08, .86), .06); f = sdf.smin(f, sdf.cone(Q, B(0, -.16, -.03), B(0, .06, .0), .110, .120), .05); f = sdf.smin(f, sdf.ellipsoid(Q, B(.105, .08, -.02), B(.055, .12, .075)), .04)
        f = sdf.smin(f, sdf.ellipsoid(Q, B(.046, .565, .034), B(.030, .040, .026)), .022); f = sdf.smin(f, sdf.cone(Q, B(.076, .345, .086), B(.124, .110, .128), .016, .032), .024); f = sdf.smin(f, sdf.cone(Q, B(0, .26, .108), B(0, .50, .058), .020, .012), .022)
        f = sdf.smax(f, -sdf.ellipsoid(Q, B(.112, .245, .066), B(.036, .046, .028)), .010); f = sdf.smax(f, -sdf.ellipsoid(Q, B(.052, .600, .042), B(.012, .016, .012)), .006); f = sdf.smax(f, -sdf.ellipsoid(Q, B(0, .42, -.125), B(.13, .34, .085)), .018); return f + .0018 * sin(Q[:, 1] * 95) * sin(Q[:, 0] * 80 + Q[:, 2] * 60)
    m = weichform(kf, (-.22, -.30, -.17), (.22, .66, .20), .0085, 11000, 'atlas', '#ffffff', stoff, pc=pc, q=.13); h = np.clip((m.P[:, 2] + .06) / .18 + .25 * m.N[:, 2], 0, 1); m.C = m.C * rampe(haut[::-1], h) * (.86 + .28 * glatt01((m.P[:, 1] + .1) / .5))[:, None]; a.teil(O(gl(m, g)), k)
    kk = a.kn(name + 'kiefer', p + A3(0, .055, -.055) * s, k, auf=dict(r=[(X_, maul[1])], s0=1), ruhe=dict(r=[(X_, -2.2, 2, .1)]), stoss=dict(r=[(X_, -16)]), extra={'Idle': lambda q: dict(r=[(X_, maul[0] - 9 * np.maximum(0, sin(TAU * q)) ** 5)])})
    def uk(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); f = sdf.smin(sdf.cone(Q, B(.092, .05, -.070), B(.040, .50, -.082), .040, .024), sdf.ellipsoid(Q, B(0, .515, -.086), B(.050, .046, .026)), .03); f = sdf.smin(f, sdf.ellipsoid(Q, B(0, .30, -.104), B(.080, .24, .024)), .03); return f
    m = weichform(uk, (-.17, -.05, -.17), (.17, .60, .0), .0085, 5200, 'atlas', '#ffffff', stoff, pc=pc, q=.13); h = np.clip((m.P[:, 2] + .13) / .08, 0, 1); m.C = m.C * rampe(haut[::-1], h * .75); a.teil(O(gl(m, g) + gl(flaeche(lambda u, v: np.stack([(u - .5) * .10 * (1 - .55 * v), .16 + v * .30, -.070 + .018 * sin(v * 3) + .010 * cos((u - .5) * 3)], -1), 5 / S.q, 6 / S.q, 'bluete', '#c03a4a'), .5)), kk)
    for q in (1, -1):
        n = nq(8, 7, 4)
        for i in range(n):
            y = .27 + .28 * i / (n - 1); x = .082 - .040 * i / (n - 1); gr = 1.5 if i in (n - 2,) else 1.0; a.teil(O(gl(dorn([(q * x, y, -.040), (q * (x + .004), y + .006, -.040 - .036 * gr)], .0125 * (1.25 if S.art == 'q' else 1), .001, 6, 'knochen', (zahn, '#ffffff'), 1, rille=0), .4)), k); a.teil(O(gl(dorn([(q * (x - .012), y - .02, -.076), (q * (x - .010), y - .016, -.076 + .034 * gr)], .0115 * (1.25 if S.art == 'q' else 1), .001, 6, 'knochen', (zahn, '#ffffff'), 1, rille=0), .4)), kk)
        a.teil(O(kugel(.029, 16, 'weiss', auge).stoff('leucht').t(q * .104, .243, .064) + kugel(.029, 12, 'weiss', '#100404').s_(1.05, .30, 1.0).t(q * .104, .246, .064)), k)
        for i in range(hoerner): f = 1 - .30 * i; a.teil(O(gl(dorn(kurve([(q * (.075 + .030 * i), .055 - .05 * i, .110 - .045 * i), (q * (.130 + .06 * i), -.10, .200 - .06 * i), (q * (.165 + .08 * i), -.28 * f - .02, .235 - .08 * i), (q * (.140 + .10 * i), -.46 * f - .02, .285 - .08 * i)]), .037 * f, .003, 13, 'horn', horn, 4, seed=6 + i, rille=.10), .45)), k)
        if stachel:
            for i in range(nq(5, 4, 2)): w = -.35 + i * .42; a.teil(O(gl(dorn([(q * .125, .03 - .03 * i, .03 - .055 * i), (q * (.205 + .012 * i), -.08 - .03 * i, .045 - .085 * i)], .020, .002, 7, 'horn', horn, 1, seed=i, rille=.05), .4)), k)
    if stachel:
        for i in range(nq(5, 5, 3)): y = .20 - .085 * i; a.teil(O(gl(dorn([(0, y, .135 - .012 * i), (0, y - .075, .215 - .010 * i)], .022, .002, 7, 'horn', horn, 1, seed=i + 9, rille=0), .4)), k)
    if rachen:
        kf_ = a.kn(name + 'glut', p + A3(0, .20, -.05) * s, k, auf=dict(s0=.10, s=1.0), stoss=dict(s=1.6)); a.teil(O(summe(flammen((0, .16, -.050), (.10 * sin(i * 2.1), 1, -.10 + .08 * cos(i * 2.1)), .62 - .1 * (i % 2), .17, rachen, 2, 0, 3 + i) for i in range(nq(3, 3, 2))) + schein((0, .20, -.05), .16, rachen, Y_)), kf_)
    return k


# ------------------------------------------------------------------ Flügel
def schlag(q, idle=(9, 2), fahrt=(7, 4), kraft=46, v=0.0, fege=0, ruhe=0):
    """Bewegung einer Schwinge (q = 1 rechts): Schlag um die Längsachse. ruhe = Anstellung in Ruhe nach oben, fege = Pfeilung in Fahrt."""
    f = lambda A, n: lambda p: dict(r=[(Y_, -q * (ruhe + A * sin(TAU * (p * n - v))))]); return dict(auf=dict(r=[(Z_, -q * fege)]), extra={'Idle': f(*idle), 'Ladung': f(*fahrt), 'Wirken': lambda p: dict(r=[(Y_, -q * (ruhe + kraft * sin(np.clip(p * 1.35 - v * .4, 0, 1) * TAU) * (1 - p) ** .5))])}, lenk=dict(k=(Y_, 15 if v == 0 else 7), s=(Y_, -q * (8 if v == 0 else 4)), z=.35))


def federfluegel(a, name, q, A, spann=1.5, eltern='Stab', schwung=('#8a4e22', '#e8b878'), deck=('#b0702e', '#f8d090'), kiel='#f8e0a8', haut='#c08a4a', nh=(10, 9, 6), breit=.22, laenge=.80, hoch=.10, vor=.12, g=.2, stoff='fahne', lagen=2, b=None, spitz=None, stein=None):
    """Vogelschwinge: Oberarm, Unterarm mit Hand- und Armschwingen, dazu Deckfedern. A = Schulter, spann = Länge einer Seite."""
    s = 'r' if q > 0 else 'l'; b = b or {}; E = A + A3(q * .36, -.10, hoch) * spann; W = A + A3(q * .74, vor, hoch * 1.25) * spann; T = A + A3(q * .90, vor * .55, hoch) * spann
    k0 = a.kn(name + s, A, eltern, **schlag(q, **b)); b1 = {**b, 'v': b.get('v', 0) + .13, 'ruhe': 0}; b1['idle'] = tuple(np.multiply(b.get('idle', (9, 2)), (.8, 1))); b1['fahrt'] = tuple(np.multiply(b.get('fahrt', (7, 4)), (.9, 1))); b1['kraft'] = b.get('kraft', 46) * .7; k1 = a.kn(name + 'arm' + s, E, k0, **schlag(q, **b1))
    a.teil(gl(rohr(kurve([A, (A + E) / 2 + A3(0, .02, .01) * spann, E]), lambda t: (.046 - .012 * t) * spann ** .5, nq(12, 8, 5) / S.q, 'gefieder', deck[0]), .3), k0); a.teil(gl(rohr(kurve([E, (E + W) / 2 + A3(0, .03, .01) * spann, W, T]), lambda t: (.034 - .025 * t) * spann ** .5, nq(12, 8, 5) / S.q, 'gefieder', deck[0]), .3), k1); n1 = nq(*nh); n0 = max(3, int(n1 * .62)); fn = nq
    for i in range(n1):   # Handschwingen: fächern von hinten nach außen
        t = i / (n1 - 1); p = E + (W - E) * min(1, .10 + t * 1.15) + (T - W) * max(0, (t - .78) / .22); d = norm(A3(q * (.10 + 1.55 * t ** 1.5), -1 + .62 * t ** 2, .04 * t)); l = laenge * spann * (.72 + .36 * sin(pi * min(1, t * .80 + .12)) - .10 * t ** 6); o = norm(A3(q * .10, .05, 1)); a.teil(gl(feder(p + A3(0, 0, .006 * i), d, o, l, breit * spann ** .5 * .92, schwung, kiel, .07, n=fn(18, 9, 5), seed=i + 5, schlitz=2), g), k1)
        if spitz: a.teil(tropfenstein(.022, .10, 6, spitz, i).t(*(p + d * l * .98 - o * .07 * l)), k1)
    for i in range(n0):
        t = i / (n0 - 1); p = A + (E - A) * (.08 + .90 * t); d = norm(A3(q * (.02 + .10 * t), -1, 0)); a.teil(gl(feder(p, d, (q * .1, .05, 1), laenge * spann * (.56 + .14 * t), breit * spann ** .5 * .98, schwung, kiel, .07, n=fn(14, 7, 4), seed=i + 25, schlitz=1), g), k0)
    for L in range(lagen):
        n = nq(11, 9, 5) - L; l = laenge * spann * (.44 - .15 * L); z = .022 + .018 * L
        for i in range(n):
            t = (i + .5 * (L % 2)) / (n - .5); aussen = t > .42; p = A + (E - A) * min(1, t / .42) if not aussen else E + (W - E) * ((t - .42) / .58) + (T - W) * max(0, (t - .92) / .08); d = norm(A3(q * (.05 + .75 * max(0, t - .42) ** 1.2), -1, .02)); a.teil(gl(feder(p + A3(0, .02, z), d, (q * .1, .12, 1), l * (1 + .15 * sin(pi * t)), breit * spann ** .5 * (.96 - .14 * L), deck if L == 0 else (deck[1], kiel), kiel, .06, n=fn(9, 5, 3), seed=i + 45 + L * 20, schlitz=0), g + .1), k1 if aussen else k0)
    n = nq(15, 12, 7)
    for i in range(n):
        t = (i + .3) / n; p = A + (E - A) * t / .42 if t < .42 else E + (W - E) * min(1, (t - .42) / .50) + (T - W) * max(0, (t - .92) / .08); d = norm(A3(q * (.25 + .55 * t), -1, .10)); a.teil(gl(feder(p + A3(0, .055, .052 - .018 * t) * spann ** .5, d, (0, .35, 1), .22 * spann ** .7 * (1 - .25 * t), breit * spann ** .5 * .62, (deck[0], deck[1]), kiel, .30, n=fn(7, 4, 2), seed=i + 90), g + .15), k1 if t > .42 else k0)
    if stein: a.teil(auge_stein(E + A3(0, .02, .075) * spann ** .5, (0, .1, 1), .05 * spann ** .5, stein, kiel, 9), k0)
    return k0, k1


def hautfluegel(a, name, q, A, s=1.0, eltern='Stab', haut=('#5a1218', '#a83a20'), knochen=('#2a1418', '#6a3030'), kralle_='#e8d0a8', finger=4, ader='#ff5a18', b=None, stoff='leder', g=.12, hoch=.18):
    """Drachen- oder Fledermausflügel: Arm, Finger, gespannte Haut mit gebogtem Saum."""
    si = 'r' if q > 0 else 'l'; b = b or {}; V = lambda x, y, z: A + A3(q * x, y, z) * s; E, W = V(.46, -.20, hoch), V(.86, .16, hoch * 1.35); tips = [V(1.86, -.10, hoch * .6), V(1.72, -.72, hoch * .1), V(1.30, -1.10, -.04), V(.86, -1.18, -.05)][:finger]; k0 = a.kn(name + si, A, eltern, **schlag(q, **b)); b1 = {**b, 'v': b.get('v', 0) + .14, 'ruhe': 0, 'idle': (b.get('idle', (9, 2))[0] * .8, b.get('idle', (9, 2))[1]), 'fahrt': (b.get('fahrt', (7, 4))[0] * .8, b.get('fahrt', (7, 4))[1]), 'kraft': b.get('kraft', 46) * .7}; k1 = a.kn(name + 'hand' + si, E, k0, **schlag(q, **b1))
    a.teil(gl(dorn(kurve([A, (A + E) / 2 + A3(0, .03, .02) * s, E]), .070 * s ** .6, .034 * s ** .6, 12, 'schuppe', knochen, 3, rille=.04), .35), k0); a.teil(gl(dorn(kurve([E, (E + W) / 2 + A3(0, .02, .02) * s, W]), .056 * s ** .6, .028 * s ** .6, 12, 'schuppe', knochen, 3, rille=.04), .35) + gl(kugel(.050 * s ** .6, 12, 'schuppe', knochen[0]).t(*E), .35) + gl(dorn(kurve([W, W + A3(q * .02, .12, .05) * s, W + A3(q * .06, .20, .0) * s]), .030, .002, 9, 'horn', (kralle_, '#ffffff'), 3, rille=0), .5), k1)
    ku = [kurve([W, W + (t - W) * .5 + A3(q * .10, .05, .05) * s * (1 - i * .2), t]) for i, t in enumerate(tips)]
    for i, c in enumerate(ku): a.teil(gl(dorn(c, .026 * s ** .6, .004, 8, 'schuppe', knochen, 2, seed=i, rille=0), .35), k1)
    def auf_(C, v): x = np.linspace(0, 1, len(C)); return np.stack([np.interp(v, x, C[:, j]) for j in range(3)], -1)
    def feld(C1, C2, boge, sack):
        def fn(u, v): e = 1 - boge * sin(pi * u) ** .8; vv = v * e; R = auf_(C1, vv) * (1 - u)[..., None] + auf_(C2, vv) * u[..., None]; R[..., 2] -= sack * s * sin(pi * u) * sin(pi * np.clip(v * .8, 0, 1)); return R
        return flaeche(fn, nq(9, 7, 4) / S.q, nq(14, 9, 5) / S.q, stoff, '#ffffff', dick=0, u0=.2)
    def farb(m): t = np.clip(np.linalg.norm(m.P - W, axis=1) / (1.3 * s), 0, 1); m.C = m.C * misch(haut[1], haut[0], glatt01(t * 1.05)) * (.88 + .24 * np.abs(sin(t * 21)))[:, None]; return gl(m, g)
    for i in range(len(ku) - 1): a.teil(farb(feld(ku[i], ku[i + 1], .24, .07)), k1)
    letz = kurve([W, E, A + (E - A) * .4 + A3(0, -.02, 0) * s, A]); inn = kurve([tips[-1], V(.56, -1.00, -.05), V(.10, -.92, -.02)]); arm = np.vstack([W, E, A + A3(q * .03, -.02, 0) * s])
    def fn(u, v): O_ = auf_(arm, u); U_ = auf_(np.vstack([tips[-1], V(.52, -.98, -.04), V(.08, -1.02, -.02)]), u); e = 1 - .14 * sin(pi * np.clip(u * 2, 0, 1)) - .12 * sin(pi * np.clip(u * 2 - 1, 0, 1)); R = O_ * (1 - v * e)[..., None] + U_ * (v * e)[..., None]; R[..., 2] -= .05 * s * sin(pi * v) * sin(pi * u); return R
    m = farb(flaeche(fn, nq(16, 12, 6) / S.q, nq(12, 8, 4) / S.q, stoff, '#ffffff', dick=0, u0=.2)); a.entlang(m, [k0, k1], 1.0)
    if ader:
        for i, c in enumerate(ku[:-1] if S.art != 'q' else []): d = auf_(ku[i + 1], np.linspace(.1, .72, 6)) * .5 + auf_(c, np.linspace(.1, .72, 6)) * .5; d[:, 2] += .012; a.teil(rohr(spline(d, 3), lambda t: .009 * (1 - .7 * t), 4 / S.q, 'weiss', ader).stoff('leucht'), k1)
    return k0, k1


# ------------------------------------------------------------------ Bänder, Laternen, Kreisendes
def wimpel(a, name, p, l=1.2, b=.22, c=('#c01a2a', '#f08040'), eltern='Stab', glied=4, stoff='samt', licht=None, d=(0, -1, -.35), saum=None, quer=(1, 0, 0), gabel=.25, tempo=5, ph=0.0, g=.1, kraft=1.0):
    """Flatterndes Band aus Stoff (oder Licht: licht = Art), hängt in Ruhe schräg herab und steht in Fahrt waagerecht nach hinten."""
    gl_ = nq(glied, glied, max(2, glied - 1)); D = norm(np.asarray(d, float)); P = [np.asarray(p, float) + D * l * i / gl_ for i in range(gl_)]; Q = np.asarray(quer, float); N = norm(np.cross(D, Q)); win = np.degrees(np.arctan2(-D[2], -D[1])) if abs(D[0]) < .9 else 0
    n = a.kette(name, P, eltern, fn=lambda j: dict(ruhe=dict(r=[(Q, 5.5 * kraft, 2, ph - j * .16), (Z_, 4 * kraft, 1, ph - j * .13)]), auf=dict(r=[(Q, -win * (.86 if j == 0 else 0))]), stoss=dict(r=[(Q, -8)]), extra={'Ladung': lambda q, j=j: dict(r=[(Q, (4 + 5 * j) * kraft * sin(TAU * (q * tempo * 2 - j * .19 + ph))), (Z_, (2 + 3 * j) * kraft * sin(TAU * (q * tempo - j * .15 + ph)))])}, lenk=dict(k=(Z_, 11), s=(X_, 8), z=.7)))
    if licht is not None: a.entlang(lichtband(np.asarray(p, float) + D * np.linspace(0, l, nq(16, 12, 6))[:, None], lambda t: b * (.5 + .5 * sin(pi * min(1, t * 1.2))), c[0], licht, Q), n); return n
    def fn(u, v): x = (u - .5) * b * (1 - .15 * v); y = v * l * (1 - gabel * (1 - np.abs(2 * u - 1)) * np.clip((v - .7) / .3, 0, 1)); w = .014 * sin(v * 16 + ph) * v; return np.asarray(p, float) + Q * x[..., None] + D * y[..., None] + N * w[..., None]
    m = flaeche(fn, nq(8, 6, 4) / S.q, nq(24, 16, 8) / S.q, stoff, '#ffffff', dick=0); t = np.clip((m.P - p) @ D / l, 0, 1); m.C = m.C * misch(c[0], c[1], t)
    if saum: x = np.abs((m.P - p) @ Q) / (b / 2); w = glatt01((x - .72) / .12)[:, None]; m.C = m.C * (1 - w) + lin(saum) * w; m.G = np.maximum(m.G, w[:, 0] * .8)
    else: m = gl(m, g)
    a.entlang(m, n); return n


def pendel(a, name, p, l=.3, eltern='Stab', glied=2, staerke=1.0):
    """Knochenkette für etwas Hängendes: pendelt, wird in Fahrt nach hinten gedrückt und folgt der Kurve."""
    return a.kette(name, [np.asarray(p, float) + A3(0, 0, -l * i / glied) for i in range(glied)], eltern, fn=lambda j: dict(ruhe=dict(r=[(X_, 5 * staerke, 2, -j * .12), (Y_, 4 * staerke, 3, .2 - j * .12)]), auf=dict(r=[(X_, -26 / (1 + j))]), stoss=dict(r=[(X_, -24)]), extra={'Ladung': lambda q, j=j: dict(r=[(X_, 4 * staerke * sin(TAU * (q * 4 - j * .15))), (Y_, 3 * staerke * sin(TAU * (q * 3 - j * .1)))])}, lenk=dict(k=(Y_, 24), s=(X_, 14), z=.6)))


def laterne(a, name, p, s=1.0, eltern='Stab', c='#4a4048', c2=BR, glas='#ffd890', flamme='#ffa030', kette=.22, seiten=6):
    """Hängelaterne mit Flamme an kurzer Kette; p = Aufhängung."""
    n = pendel(a, name, p, kette * 2, eltern); m = M(); k = nq(4, 3, 2)
    for i in range(k): z = -(i + .5) * kette / k; m = m + me(rohr(np.stack([(cos(w := np.linspace(0, TAU, nq(12, 9, 6) + 1)[:-1]) * .026 * s) * (i % 2 == 0), (cos(w) * .026 * s) * (i % 2), z + sin(w) * .034 * s], 1), .0075 * s, 5 / S.q, 'metall', c2, geschlossen=True), c2)
    a.teil(ort(m, p), n[0]); q = np.asarray(p, float) + A3(0, 0, -kette); H = lambda m: ort(m.r(90, 0, 0), q)   # +y des Bausteins zeigt nach oben (z)
    m = me(dreh([(0, 0), (.020 * s, -.004 * s), (.030 * s, -.030 * s), (.105 * s, -.085 * s), (.112 * s, -.100 * s), (0, -.100 * s)][::-1], seiten, 'metall', c, hart=30), c) + me(dreh([(0, -.330 * s), (.110 * s, -.330 * s), (.112 * s, -.312 * s), (.090 * s, -.296 * s), (0, -.296 * s)], seiten, 'metall', c, hart=30), c)
    for i in range(seiten): w = i * TAU / seiten; m = m + me(rohr([ri(w, .092 * s, -.100 * s), ri(w, .092 * s, -.300 * s)], .0085 * s, 5, 'metall', c2), c2)
    m = m + dreh([(.076 * s, -.298 * s), (.080 * s, -.20 * s), (.076 * s, -.100 * s)], seiten, 'kristall', glas, hart=10, hohl=False).stoff('leucht') + me(kugel(.020 * s, 8, 'metall', c2).t(0, -.345 * s, 0), c2); a.teil(H(m), n[1]); a.teil(ort(summe(flammen((0, 0, -.28 * s), (0, 0, 1), .24 * s, .14 * s, flamme, 2, 0, i) for i in range(1)) + schein((0, 0, -.20 * s), .34 * s, flamme, Y_) + schein((0, 0, -.20 * s), .34 * s, flamme, X_), q), n[1]); return n


def fahrtlicht(a, y0, l, R, c, n=6, b=.09, art=BAND, eltern='Stab', name='Wind', w0=0.0, drall=1.0, r0=.16):
    """Lichtbänder, die erst in Fahrt aufleuchten und den Schweif umströmen."""
    k = a.kn(name, (0, y0, 0), eltern, auf=dict(s0=(.02, .02, .02), s=(1, 1, 1)), stoss=dict(s=(1.2, 1.5, 1.2)), lenk=dict(k=(Z_, 16), s=(X_, 13), z=.8), extra={'Ladung': lambda p: dict(r=[(Y_, 360 * p)])}); m = M(); n = nq(n, n, max(2, n // 2)); t = np.linspace(0, 1, nq(20, 14, 7))
    for i in range(n): w = w0 + i * TAU / n + t * drall; r = r0 + (R - r0) * sin(pi * np.clip(t * .85, 0, 1)) ** .8; P = np.stack([cos(w) * r, y0 - l * t, sin(w) * r], 1); m = m + lichtband(P, lambda q: b * (.4 + .8 * sin(pi * min(1, q * 1.1))), c if isinstance(c, str) else c[i % len(c)], art, ri(w0 + i * TAU / n + pi / 2 + .5))
    a.teil(m, k); return k


def kreisend(a, name, y, R, n, teil, tempo=(.10, .55), eltern='Stab', kipp=0.0, wipp=.03, achse=Y_, mitte=None):
    """n Teile, die den Stiel umkreisen. teil(i) -> Netz um den Ursprung."""
    m = mitte if mitte is not None else A3(0, y, 0); k = a.kn(name, m, eltern, dreh=(achse, tempo[0], tempo[0], tempo[1], tempo[1] * 2), auf=dict(s0=1, s=.92), stoss=dict(s=1.35)); X1 = norm(np.cross(achse, [.31, .2, .93])); Y1 = np.cross(achse, X1)
    for i in range(n): w = i * TAU / n; p = m + (X1 * cos(w) + Y1 * sin(w)) * R; q = a.kn(f'{name}{i}', p, k, ruhe=dict(t=[(np.asarray(achse, float) * wipp, 2, i / n)], r=[(X_, 14, 1, i / n), (Z_, 14, 1, i / n + .25)])); a.teil(ort(teil(i), p), q)
    return k


def blatt1(p, d, l, b, c=('#2f6a2a', '#a8d850'), o=(0, 0, 1), form='oval', seed=1): return blatt(p, norm(np.asarray(d, float)), norm(np.asarray(o, float)), l, b, c, form, seed=seed)
def adern_rund(m, n, y0, y1, r, c, seed=1, wob=.5):
    """Leuchtende Risse, die auf dem Stiel m nach vorn laufen."""
    g = np.random.default_rng(seed); q = M()
    for i in range(n): w0 = g.uniform(0, TAU); ya = g.uniform(y0, y1 - .3); L = g.uniform(.3, .7); t = np.linspace(0, 1, 6); q = q + adern(m, [(cos(w0 + wob * x) * .06, ya + L * x + .03 * sin(x * 11 + i), sin(w0 + wob * x) * .06) for x in t], ri(w0 + wob * .5), r, c, tol=.05)
    return q
