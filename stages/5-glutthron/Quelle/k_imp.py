"""Gegner Paket A: Glutkobold (CinderImp). Dazu die gemeinsamen Helfer für Höllenhund (k_imp_hund.py) und Magmagolem (k_imp_golem.py):
Glutrisse als Relief, Farbe und Leuchten, Flughaut mit Gewichten, Rüstungsteile in schwarzem Eisen mit Goldrand, Schritte und Stürze.
Die Treffer liegen fest: Ausholen der Simulation × 1,2 (das Spiel spielt Angriffe 1,2-fach): Kobold 0,50 s, Hund 0,46 s, Golem 0,84 s."""
import os, numpy as np
import sdfn as S3
import wesen as WE
from wesen import Wesen, V3, Gruppe, oberflaeche
from wteile import *
from bewegung import bein as beinchen, gelenk, ik, gang, posen, stehen, leer, sin, cos
import formen as Fo
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
FE, FEH, AU, AUD, AUH = '#3c373f', '#8d8792', '#e8a838', '#a8641c', '#ffdc7c'
glocke = lambda p, m, b: np.exp(-((p - m) / b) ** 2)


class Glutwesen(Wesen):
    """Wesen mit feinerem Grundnetz: die volle Fassung bekommt mehr Dreiecke als die PC-Fassung, die daraus vereinfacht wird. teil_ sagt, wie rund harte Teile werden."""
    basis = 15400
    def __init__(s, *a, q=.95, **k): super().__init__(*a, **k); S.q = q; s.klein, s.fest = [], []
    def zier(s, *a, **k): s.klein.append(len(s.teile)); s.teil(*a, **k)   # Nieten, schmale Goldkanten, kleine Zähne: fallen in der Quest-Fassung weg
    def bauen(s, *a, **k):
        alt = WE.vereinfachen; WE.vereinfachen = lambda P, N, UV, F, ziel: s._schlank(alt, P, N, UV, F, ziel)
        try: return super().bauen(*a, **k)
        finally: WE.vereinfachen = alt
    def _schlank(s, alt, P, N, UV, F, ziel):
        """Vor dem Vereinfachen Punkte verschmelzen, die sich nur in der Normale unterscheiden (harte Kanten sperren sonst); danach bekommt jede Ecke die Normale zurück, die zu ihrer Fläche passt."""
        quest = ziel == s.tri[1]; koerper = s.FG < 1000; fest = np.isin(s.FG, 1000 + np.array(s.fest, int)); weg = np.isin(s.FG, 1000 + np.array(s.klein, int)) & quest; teile = ~koerper & ~fest & ~weg; frei = ziel - fest.sum(); lb = int(frei * (s.leibanteil if quest else .5)); a = s._weniger(alt, P, N, UV, F[koerper], lb); b = s._weniger(alt, P, N, UV, F[teile], max(300, frei - len(a))); return np.concatenate([a, b, F[fest]])
    leibanteil = .58
    def _weniger(s, alt, P, N, UV, F, ziel):
        if len(F) <= ziel: return F
        _, inv = np.unique(np.c_[np.round(P * 2e5), np.round(UV * 5e4)].astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1); n = inv.max() + 1; er = np.zeros(n, int); er[inv[::-1]] = np.arange(len(P))[::-1]; M_ = np.zeros((n, 3)); np.add.at(M_, inv, N); f = inv[F]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; o = alt(P[er], norm(M_ + 1e-9), UV[er], f, ziel)
        od = np.argsort(inv, kind='stable'); st = np.searchsorted(inv[od], np.arange(n)); an = np.bincount(inv, minlength=n); k = min(12, an.max()); T = np.stack([od[st + np.minimum(i, an - 1)] for i in range(k)], 1); X = P[er][o]; fn = norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]) + 1e-12); c = T[o]; return np.take_along_axis(c, np.einsum('fckd,fd->fck', N[c], fn).argmax(2)[..., None], 2)[..., 0]
    def netz(s): t = s.tri; s.tri = (max(s.basis, t[0]), t[1]); super().netz(); s.tri = t
    def feiner(s, n):
        """Winzige Zierteile (Nieten, Goldkanten) sind schon rund genug und werden für die volle Fassung nicht weiter geteilt."""
        m = np.isin(s.FG, 1000 + np.array(s.klein, int))
        if n == 1 or not m.any(): return super().feiner(n)
        F, G = s.F, s.FG; s.F, s.FG = F[~m], G[~m]
        try: P, N, UV, FF, PG = super().feiner(n)
        finally: s.F, s.FG = F, G
        us, inv = np.unique(F[m], return_inverse=True); f = inv.reshape(-1, 3); pg = np.zeros(len(us), PG.dtype); pg[f.ravel()] = np.repeat(G[m], 3); return np.concatenate([P, s.V[us]]), np.concatenate([N, s.N[us]]), np.concatenate([UV, s.UV[us]]), np.concatenate([FF, f + len(P)]), np.concatenate([PG, pg])


# ------------------------------------------------------------------ Glut
def riss(P, f, seed=3, b=.10, ver=.55, dicht=(-.25, .35)):
    """Glutrisse 0…1: verbogene Zellkanten, stellenweise geschlossen, mit wechselnder Breite."""
    Q = P + ver / f * np.stack([S3.nz(P, f * 1.3, seed + 11 * i, 3) for i in range(3)], 1); z = S3.zellen(Q, f, seed); a = maske(S3.nz(P, f * .42, seed + 5, 2), *dicht); return np.clip(1 - (z[:, 1] - z[:, 0]) / (b * (.35 + .9 * a) + 1e-6), 0, 1) * a
def glow(h, k=1.0): h = np.clip(np.asarray(h, float), 0, 1).reshape(-1, 1); return np.clip(k * (lin('#ff3c08') * h * 1.05 + lin('#ffb43a') * h ** 3 * .9), 0, 1)
def heiss(C, h): h = np.clip(np.asarray(h, float), 0, 1); C = misch(C, '#3a0c06', .75 * maske(h, .02, .30)); C = misch(C, '#d2380a', maske(h, .30, .70)); return misch(C, '#ff9a34', maske(h, .72, 1.0))
def mit_riss(w, g, fn, tief=.004, art=None):
    """Oberfläche der Art, dazu eingetiefte Glutrisse fn(P) in Relief, Farbe und Leuchtbild."""
    def fein(P, g_):
        g.fein = None; a = g.art; g.art = art or a
        try: h, t = oberflaeche(g, P, w.gr)
        finally: g.fein = fein; g.art = a
        r = fn(P); return h * (1 - r) - tief * maske(r, 0, .8), t * (1 - .25 * r[:, None])
    g.fein = fein; g.malen.append(lambda P, C, N, g_: heiss(C, fn(P))); g.glut = lambda P, C, N, g_: glow(fn(P)); return g
def spitzenglut(p, q, ab=.45, k=1.0):
    """Leuchten für Dornen, Hörner, Klingen: von ab (Anteil der Strecke p→q) bis zur Spitze heller."""
    p, q = a3(p), a3(q); d = (q - p) / ((q - p) @ (q - p)); return lambda P, N, C: glow(maske((P - p) @ d, ab, 1.0), k)
def heissdorn(w, kn, p, q, r, c0='#241a1e', c1='#ff8a2c', bieg=(0, 0, 0), n=7, seg=5, stoff='horn', ab=.75, von=.45, k=1.0): w.teil(dorn(p, q, r, c0, c1, bieg, max(5, n - 1), max(2, seg - 1), stoff, ab), kn, glut=spitzenglut(p, q, von, k))
def hornteil(w, kn, pfad, r, n=9, seg=4, farben=('#17100f', '#2c1a18', '#6e2414', '#ff8a30'), ab=.62, ringe=.09, k=1.0, stoff='horn', platt=1.0):
    """Gekrümmtes Horn mit Wülsten, dessen Spitze glüht."""
    A = spline(np.asarray(pfad, float), seg); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; L = t[-1]; t /= L; m = max(3, int(L / (r * .62))); T = np.linspace(0, 1, len(A)); A = np.stack([np.interp(T, t, A[:, q]) for q in range(3)], 1)
    o = rohr(A, lambda x: r * ((1 - x) ** .78 * .97 + .03), n / S.q, stoff, '#ffffff', streu=.03, skal=.6); i = np.linalg.norm(o.P[:, None] - A[None], axis=2).argmin(1); u = T[i]; o.C = np.clip(rampe(farben, u) * (1 + .06 * sin(u * m * TAU))[:, None], 0, 1)
    def bahn(P): d = np.linalg.norm(P[:, None] - A[None], axis=2) if len(P) < 60000 else np.concatenate([np.linalg.norm(Q[:, None] - A[None], axis=2) for Q in np.array_split(P, len(P) // 60000 + 1)]); w_ = np.exp(-(d / (L / len(A) * .8)) ** 2) + 1e-12; return (w_ @ T) / w_.sum(1)
    def mal(P, N, C): u = bahn(P); s = np.abs(sin(u * m * np.pi)) ** .5; return C * (1 - (.55 * (1 - s) * maske(u, .95, .55)))[:, None] * (1 + .15 * S3.nz(P, 3 / r, 5, 2))[:, None]
    w.teil(o, kn, mal, lambda P, N, C: glow(maske(bahn(P), ab, 1.0) ** 1.3 + .8 * maske(bahn(P), ab - .25, ab) * (1 - np.abs(sin(bahn(P) * m * np.pi)) ** .35), k))
def klingenplatte(form, d, f, c0, c1, Q, p, y0, y1, stoff='eisen'):
    m = platte(np.asarray(form, float), d, f, stoff, '#ffffff'); m.P[:, 2] -= d / 2; m = m.verlauf(c0, c1, y0, y1); return m.mat(Q).t(*p)


# ------------------------------------------------------------------ Flughaut
class Feld:
    """Werte an Netzpunkten, weich auf beliebige Punkte in der Nähe übertragen (Gewichte, Lage auf der Haut)."""
    def __init__(s, P, A): from scipy.spatial import cKDTree; s.T, s.A = cKDTree(P), np.asarray(A, float)
    def __call__(s, P): d, i = s.T.query(P, k=min(4, len(s.A))); w = 1 / (d + 1e-5) ** 2; w /= w.sum(1, keepdims=True); return np.einsum('nk,nkj->nj', w, s.A[i])


def haut(bahnen, knochen, nu=7, nv=4, bogen=.16, bausch=.02, dick=.004, c=('#3a0a0e', '#a81c18', '#e8501c'), hin=(0, 0, -1), stoff='leder'):
    """Flughaut zwischen Fingerbahnen (je Stützpunkte gleicher Teilung). knochen: je Bahn fn(u) -> {Knochen: Gewicht}. Rückgabe: Netz, Gewichtsfunktion, Feld (u, v-Mitte)."""
    kn = sorted({b for f in knochen for b in f(np.array([0., .5, 1.]))}); PP, NN, UU, CC, FF, WW, LL = [], [], [], [], [], [], []; off = 0; u = np.linspace(0, 1, nu + 1); v = np.linspace(0, 1, nv + 1); hin = a3(hin)
    def an(A, x): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; s /= s[-1]; return np.stack([np.interp(x, s, A[:, q]) for q in range(3)], -1)
    for A, B, fa, fb in zip(bahnen[:-1], bahnen[1:], knochen[:-1], knochen[1:]):
        U_, V_ = np.meshgrid(u, v, indexing='ij'); R = U_ * (1 - bogen * 4 * V_ * (1 - V_)); X = an(A, R) * (1 - V_[..., None]) + an(B, R) * V_[..., None]; X = X + hin * (bausch * sin(np.pi * V_) * R ** .8)[..., None]; du, dv = np.gradient(X, axis=0), np.gradient(X, axis=1); N = np.cross(du, dv); N = norm(np.where(np.linalg.norm(N, axis=-1, keepdims=True) < 1e-10, hin, N)); W = np.zeros(R.shape + (len(kn),))
        for f, q in ((fa, 1 - V_), (fb, V_)):
            for b, w_ in f(R).items(): W[..., kn.index(b)] += w_ * q
        i = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); a_, b_, c_, d_ = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); F = np.r_[np.c_[a_, b_, c_], np.c_[a_, c_, d_]]; rand = np.abs(V_ * 2 - 1); K = (lin(c[0]) * (rand ** 3)[..., None] + lin(c[1]) * (1 - rand ** 3)[..., None]); K = K * (1 - .5 * R[..., None] ** 3) + lin(c[2]) * .5 * R[..., None] ** 3
        for sg in (1, -1): PP.append((X + N * dick / 2 * sg).reshape(-1, 3)); NN.append((N * sg).reshape(-1, 3)); UU.append(bau.uv(stoff, (R * .4).ravel(), (V_ * .08).ravel(), .1)); CC.append(K.reshape(-1, 3)); FF.append((F if sg > 0 else F[:, ::-1]) + off); WW.append(W.reshape(-1, len(kn))); LL.append(np.stack([U_, V_], -1).reshape(-1, 2)); off += R.size
    P = np.concatenate(PP); m = M(P, np.concatenate(NN), np.concatenate(UU), np.clip(np.concatenate(CC), 0, 1), np.zeros(len(P)), np.concatenate(FF)); G = Feld(P, np.concatenate(WW)); return m, lambda Q: {b: x for b, x in zip(kn, G(Q).T)}, Feld(P, np.concatenate(LL))


# ------------------------------------------------------------------ Rüstung
def schulterplatte(w, kn, p, n, R, vorn=(0, 0, 1), lagen=3, sp=True, sz=1.0):
    """Gewölbte Eisenschalen übereinander, Goldrand, Nieten, Dorn."""
    n = norm(a3(n)); B = basis(n, vorn)
    for i in range(lagen):
        q = R * (1 - .06 * i); ab = -.42 * R * i; pr = [(q * .30, q * .55), (q * .66, q * .42), (q * .92, q * .12), (q * 1.02, -q * .16), (q * .97, -q * .18), (q * .70, 0)] if i else [(0, q * .62), (q * .36, q * .56), (q * .70, q * .36), (q * .95, q * .02), (q * 1.02, -q * .14), (q * .96, -q * .16), (q * .70, 0)]
        w.teil(dreh(pr[::-1], 12 / S.q, 'eisen', FE if i % 2 == 0 else '#322d35').s_(1, 1, sz).mat(B).t(*(a3(p) + B[:, 1] * ab)), kn); w.teil(rohr([(cos(a) * q * 1.01, -q * .15, sin(a) * q * 1.01 * sz) for a in np.linspace(0, TAU, 14)[:-1]], q * .055, 4, 'metall', AU, geschlossen=True).mat(B).t(*(a3(p) + B[:, 1] * ab)), kn)
    if sp: q = a3(p) + n * R * .55; w.teil(dreh([(R * .30, 0), (R * .32, R * .08), (R * .22, R * .16)][::-1], 10, 'metall', AU).mat(B).t(*q), kn); heissdorn(w, kn, q, q + n * R * .95, R * .19, '#2a252c', '#ff8a2c', (0, .06, -.05), 7, 4, 'eisen')
def eisenreif(w, kn, p, achse, R, h, d, sz=1.0, n=18, dornen=0, dl=.05, vorn=(0, 0, 1), start=0.0, bogen=360, nieten=0):
    """Eiserner Reif mit zwei Goldkanten, auf Wunsch mit Dornen oder Nieten."""
    a = norm(a3(achse)); B = basis(a, vorn); w.teil(reif(p, a, R, h, d, FE, n, sz, 'eisen', False, vorn), kn)
    for q in (1, -1): w.zier(rohr([(cos(t) * (R + d * .85), q * h * .46, sin(t) * (R + d * .85) * sz) for t in np.linspace(0, TAU, max(10, int(n)) + 1)[:-1]], d * .42, 4, 'metall', AU, geschlossen=True).mat(B).t(*p), kn)
    for i in range(dornen):
        t = np.radians(start + bogen * (i + .5) / dornen); r = B @ V3(sin(t), 0, cos(t) * 1.0); q = a3(p) + B @ V3(sin(t) * (R + d * .7), 0, cos(t) * (R + d * .7) * sz); w.teil(dorn(q, q + r * dl + a * dl * .12, dl * .24, '#4a444c', '#d8d0d0', (0, .05, 0), 5, 2, 'metall', .8), kn)
    for i in range(nieten): t = np.radians(start + bogen * (i + .5) / nieten); w.zier(kugelteil(a3(p) + B @ V3(sin(t) * (R + d), 0, cos(t) * (R + d) * sz), d * .55, AUH, 6, 'metall'), kn)
def glutstein(w, kn, p, n, oben, b, h, d, c='#ff9a30', fassung=AU, fd=.35): a, f = stein(p, n, oben, b, h, d, c, fassung, fd); w.teil(a, kn, glut='#ff7a1c', rund=False); w.teil(f, kn, rund=False)


# ------------------------------------------------------------------ Bewegung für Zweibeiner
def atmen(w, clip='Idle', k=.014, n=2): w.dehn(clip, 'Body', lambda p: (1 + k * .8 * sin(p * TAU * n), 1 + k * 1.2 * sin(p * TAU * n), 1 + k * sin(p * TAU * n)))
def beine2(w, ab=.55): w.boden = [('Death', ab)]; return {s: beinchen(w, f'Leg{s}', f'Knee{s}', f'Foot{s}') for s in (1, -1)}
def gehen2(w, F, T, schritt, hub, lehn, arm=22, wipp=.02, roll=5, dreh=9, stand=.6, fuss=28, kopf=1.0, zeh=0.0):
    g = w.gr
    def lauf(p): w.schieb('Move', 'Root', lambda p: (roll * .0016 * g * sin(p * TAU + .3), wipp * g * (-1 + cos(p * TAU * 2 - .5)) * .5 - .01 * g, 0)); w.dazu('Move', 'Body', lambda p: (lehn + 2 * sin(p * TAU * 2), -dreh * cos(p * TAU), roll * sin(p * TAU + .3))); w.dazu('Move', 'Head', lambda p: (-lehn * .7 * kopf - 2 * sin(p * TAU * 2 - .6), dreh * .8 * cos(p * TAU), -roll * .8 * sin(p * TAU + .3))); [w.dazu('Move', f'Arm{s}', lambda p, s=s: (s * arm * cos(p * TAU) - 4, 0, s * 5)) for s in (1, -1)]; [w.dazu('Move', f'Elbow{s}', lambda p, s=s: (-14 + s * arm * .45 * cos(p * TAU - .5), 0, 0)) for s in (1, -1)]
    gang(w, 'Move', T, schritt, hub, {F[1]: 0, F[-1]: .5}, stand, fuss, lauf=lauf, zeh=zeh)
def ruhe2(w, kopf=8, arm=3):
    leer(w, 'Idle', 2.8); atmen(w, k=.012); w.dazu('Idle', 'Body', lambda p: (1.2 * sin(p * TAU * 2 + 1), 2 * sin(p * TAU), -1.6 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (2 * sin(p * TAU * 2), kopf * sin(p * TAU), 3 * sin(p * TAU + 1))); [w.dazu('Idle', f'Arm{s}', lambda p, s=s: (arm * sin(p * TAU * 2 + .5 * s), 0, s * (2 + arm * sin(p * TAU * 2)))) for s in (1, -1)]; [w.dazu('Idle', f'Elbow{s}', lambda p, s=s: (-3 + 2.5 * sin(p * TAU * 2 + 1 + s), 0, 0)) for s in (1, -1)]; stehen(w)


# ================================================================== Glutkobold
@wesen('CinderImp', 'Glutkobold')
def kobold():
    w = Glutwesen('CinderImp', 'Glutkobold', f'{ALT}/CinderImp.json', 1.25, (11500, 3600), 1024, 2, .018, q=.55); w.basis = 16500; RO, RD, RH, SW, BA = '#a81c1c', '#5a0c14', '#e0442a', '#2a2026', '#d8603a'; r = S.rng
    w.knochen('Kiefer', 'Head', (0, .838, .030)); [w.knochen(f'Ohr{s}', 'Head', (s * .150, .900, -.005), (190, 9, 0)) for s in (1, -1)]; w.knochen('Tail1', 'Tail0', (.030, .345, -.235), (80, 6, .3)); w.knochen('Tail2', 'Tail1', (.140, .285, -.335), (70, 5.5, .3)); w.knochen('Tail3', 'Tail2', (.285, .400, -.355), (60, 5, .2))
    for s in (1, -1):
        w.knochen(f'Schwinge{s}', f'Wing{s}', (s * .395, .975, -.165)); [w.knochen(f'Fing{s}_{i}', f'Schwinge{s}', (s * .395, .975, -.165)) for i in (1, 2, 3)]
    w.spitze = {'Tail3': V3(.03, .20, .01), 'Ohr1': V3(.18, .08, -.05), 'Ohr-1': V3(-.18, .08, -.05)}
    g = w.g('leib', 'schuppen', mass=.62, amp=1.1, k=.030, vox=.0078, saum=.30, anteil=1.25)
    # Rumpf: schmales Becken, Bauchmuskeln, breite Brust, Schulterblätter
    g.ei('Body', (0, .458, -.004), (.108, .072, .086), RO); g.kette('Body', [(0, .47, -.002, .086), (0, .555, .004, .092), (0, .645, -.004, .112)], RO, sx=1.10, sy=.86)
    for s in (1, -1):
        g.ei('Body', (s * .054, .648, .066), (.062, .046, .040), RH, (0, s * 14, s * 8), .016); g.ei('Body', (s * .072, .655, -.066), (.060, .066, .038), RD, (0, 0, s * 18), .020); g.ei('Body', (s * .092, .545, .028), (.030, .060, .050), RD, (0, 0, s * 14), .018)
        for y, q in ((.582, 1), (.543, .95), (.505, .85)): g.ei('Body', (s * .027, y, .084 * q + .002), (.026, .018, .018), BA, None, .009)
    g.kette('Body', [(0, .70, -.070, .020), (0, .60, -.088, .022), (0, .49, -.088, .018)], RD, k=.016)
    # Kopf mit Brauenwulst, Hakennase, hohen Wangen und eigenem Unterkiefer
    g.kette(['Body', 'Head'], [(0, .680, -.010, .066), (0, .745, -.004, .058), (0, .800, .000, .064)], RO); g.ei('Head', (0, .915, -.012), (.166, .138, .156), RO); g.ei('Head', (0, .955, .030), (.118, .080, .112), RO, None, .03); g.ei('Head', (0, .862, .060), (.128, .066, .096), RO, None, .03)
    g.kette('Head', [(0, .950, .138, .022), (0, .920, .178, .018), (0, .888, .208, .015), (0, .864, .200, .007)], RH, k=.012); [g.kette('Head', [(-.070, y - .010, z - .020, .006), (0, y, z, .009), (.070, y - .010, z - .020, .006)], RO, k=.010) for y, z in ((.990, .132), (1.010, .118), (1.028, .100))]
    for s in (1, -1):
        g.ei('Head', (s * .023, .882, .178), (.014, .012, .020), RH, (0, s * 20, s * -20), .007); g.ei('Head', (s * .021, .874, .190), (.006, .005, .010), '#2a0a0c', None, .003, 1); g.kette('Head', [(s * .018, .934, .156, .021), (s * .080, .962, .142, .030), (s * .148, 1.004, .074, .016)], RD, k=.012); g.ei('Head', (s * .108, .868, .092), (.048, .034, .046), RH, (0, s * 30, s * 20), .018); g.kette('Head', [(s * .036, .872, .150, .012), (s * .082, .846, .136, .014), (s * .122, .862, .090, .008)], RD, k=.010)
        g.ei('Head', (s * .080, .914, .162), (.050, .029, .036), '#1c0c10', (0, s * 22, s * 20), .012, 1)
        O = f'Ohr{s}'; se = (s * -.25, 1, .1); g.kette(O, [(s * .142, .900, .002, .040), (s * .225, .935, -.022, .043), (s * .335, .992, -.058, .004)], [RO, RD], sy=.34, seite=se, k=.022); g.kette(O, [(s * .175, .912, .022, .020), (s * .238, .938, .008, .025), (s * .305, .974, -.030, .004)], '#4a0a10', sy=.45, seite=se, k=.008, op=1); g.kette(O, [(s * .228, .912, -.022, .016), (s * .262, .892, -.044, .003)], RD, k=.008)
    g.kette('Kiefer', [(-.106, .842, .062, .026), (-.056, .800, .120, .026), (0, .788, .138, .026), (.056, .800, .120, .026), (.106, .842, .062, .026)], RO, k=.016); g.ei('Kiefer', (0, .806, .070), (.088, .024, .070), RD, None, .016); g.kette('Kiefer', [(0, .786, .150, .018), (0, .748, .176, .005)], RD, k=.012)
    g.kette('Head', [(-.104, .858, .092, .013), (-.055, .838, .148, .014), (0, .842, .163, .013), (.055, .838, .148, .014), (.104, .858, .092, .013)], RH, k=.008)
    # Arme, rechte Faust um den Schaft, linke Hand mit gespreizten Krallen
    h0 = V3(-.327, .572, .181); t = norm(V3(-.19, 1, .055)); u_ = norm(np.cross(t, [0, 0, 1])); 
    for s in (1, -1):
        A, E = f'Arm{s}', f'Elbow{s}'; a, e = w.P[A], w.P[E]; ha = h0 + V3(.018, -.004, -.016) if s < 0 else V3(.330, .512, .150); g.kette([A, A], [(s * .128, .668, -.004, .050), (*a, .056), (*(a * .45 + e * .55 + V3(s * .006, 0, .008)), .046), (*e, .038)], RO, k=.022); g.ei(A, a + V3(s * .010, .004, 0), (.056, .060, .058), RD, None, .018); g.kette(E, [(*e, .040), (*(e * .62 + ha * .38 + V3(0, .006, 0)), .046), (*(e * .15 + ha * .85), .030)], [RD, SW], k=.02); g.kette(E, [(*(e + V3(0, -.004, -.012)), .026), (*(e + V3(s * .010, -.012, -.062)), .004)], SW, k=.014)
        g.ei(E, ha, (.036, .030, .036), SW, None, .016)
        if s > 0:
            for i, (dx, dy, dz) in enumerate(((-.034, .012, .060), (-.004, .020, .070), (.026, .012, .062))): p0 = ha + V3(dx * .7, .004, .022); p1 = ha + V3(dx * 1.25, dy, dz * .92); p2 = ha + V3(dx * 1.45, dy - .026, dz + .024); g.kette(E, [(*p0, .0155), (*p1, .0145), (*p2, .0120)], SW, k=.008); heissdorn(w, E, p2 - V3(0, -.004, .004), p2 + V3(dx * .12, -.038, .026), .0115, '#1a1214', '#ff9a40', (0, .16, .05), 6, 4, von=.35)
            p0 = ha + V3(-.024, -.004, .004); p1 = ha + V3(-.052, -.010, .030); p2 = ha + V3(-.060, -.026, .050); g.kette(E, [(*p0, .016), (*p1, .0145), (*p2, .0115)], SW, k=.008); heissdorn(w, E, p2, p2 + V3(-.004, -.034, .020), .0105, '#1a1214', '#ff9a40', (0, .16, .05), 6, 4, von=.35)
        else:
            v_ = np.cross(u_, t)
            for i, dy in enumerate((.030, .002, -.026)):
                P_ = [h0 + t * dy + (u_ * cos(x) + v_ * sin(x)) * .027 for x in np.radians((200, 130, 60, -10))]; g.kette(E, [(*P_[0], .0150), (*P_[1], .0150), (*P_[2], .0140), (*P_[3], .0115)], SW, k=.007); d = norm(P_[3] - P_[2]); heissdorn(w, E, P_[3], P_[3] + d * .030 - V3(0, .006, 0), .0100, '#1a1214', '#ff9a40', (0, .1, .1), 6, 3, von=.35)
            P_ = [h0 + t * .040 + (u_ * cos(x) + v_ * sin(x)) * .027 for x in np.radians((210, 270, 330))]; g.kette(E, [(*P_[0], .0145), (*P_[1], .0135), (*P_[2], .0110)], SW, k=.007)
        # Beine: Oberschenkel, Schienbein, Ferse hinten, drei Krallenzehen
        L, K, F = (w.P[f'{q}{s}'] for q in ('Leg', 'Knee', 'Foot')); H_ = V3(s * .124, .132, -.052); g.kette([f'Leg{s}'] * 2, [(*(L + V3(0, .012, 0)), .068), (s * .104, .350, .034, .062), (*K, .043)], RO, k=.024); g.ei(f'Knee{s}', K + V3(0, 0, .018), (.030, .036, .024), SW, None, .014); g.kette(f'Knee{s}', [(*K, .042), (*(K * .55 + H_ * .45 + V3(0, 0, -.010)), .040), (*H_, .027)], [RD, SW], k=.018); g.kette(f'Knee{s}', [(*H_, .026), (*F, .029)], SW, k=.012); g.kette(f'Foot{s}', [(*F, .030), (F[0], .040, F[2] + .034, .034)], SW, k=.014); heissdorn(w, f'Knee{s}', H_ + V3(0, 0, -.018), H_ + V3(0, .024, -.075), .015, '#1a1214', '#ff8a30', (0, -.1, 0), 6, 4)
        for dx, dz in ((-.036, .100), (.002, .122), (.040, .098)): p1 = V3(F[0] + s * dx, .036, F[2] + dz * .62); p2 = V3(F[0] + s * dx * 1.35, .022, F[2] + dz); g.kette(f'Foot{s}', [(F[0] + s * dx * .5, .040, F[2] + .030, .026), (*p1, .0235), (*p2, .0175)], SW, k=.010); heissdorn(w, f'Foot{s}', p2 + V3(0, .004, .004), p2 + V3(s * dx * .22, -.018, .046), .0135, '#1a1214', '#ff9a40', (0, .22, 0), 6, 4, von=.4)
    # Schwanz
    g.kette(['Tail0', 'Tail1', 'Tail2', 'Tail3'], [(0, .478, -.070, .046), (.030, .345, -.235, .032), (.140, .285, -.335, .025), (.285, .400, -.355, .019), (.330, .545, -.335, .012)], [RO, RO, RD, SW], k=.022)
    # Flügelarm
    f = w.g('schwinge', 'schuppen', mass=.45, amp=.6, vox=.0075, anteil=.32, k=.018)
    for s in (1, -1): f.kette(f'Wing{s}', [(s * .080, .672, -.062, .036), (s * .170, .775, -.105, .032), (s * .300, .925, -.150, .024), (s * .395, .975, -.165, .025)], [RD, SW, SW]); f.ei(f'Schwinge{s}', (s * .398, .980, -.166), (.032, .030, .028), SW, None, .012); f.kette(f'Schwinge{s}', [(s * .398, .985, -.160, .017), (s * .412, 1.035, -.145, .013)], SW, k=.010)
    # Oberfläche: feine Schuppen, glattes Gesicht, Glutrisse an Armen, Beinen, Rücken und Hornansatz
    def zone(P): x, y, z = P.T; q = np.abs(x); ge = maske(z, .015, .06) * maske(y, .75, .77) * maske(q, .175, .15); ba = maske(z, .035, .06) * maske(q, .105, .080) * maske(y, .44, .46) * maske(y, .72, .69); return ge, ba
    def fr(P):
        x, y, z = P.T; q = np.abs(x); ge, ba = zone(P); st = np.clip(maske(q, .19, .27) * maske(y, .80, .74) + maske(y, .34, .22) + .9 * maske(z, -.04, -.08) * maske(y, .75, .70) + maske(y, 1.0, 1.03) * maske(q, .13, .10) * .9 + .55 * ba * maske(np.abs(y - .60), .10, .04), 0, 1); return riss(P, 15, 4, .13) * st * (1 - ge)
    mit_riss(w, g, fr, .0045); alt_fein = g.fein
    def fein(P, g_):
        ge, ba = zone(P); h, c = alt_fein(P, g_); g.fein = fein; n = S3.nz(P, 26, 3, 3); m = np.clip(ge + .75 * ba, 0, 1); fa = S3.nz(P * [1, 2.6, 1], 34, 8, 2); return h * (1 - m) + m * (.0011 * n - .0016 * np.abs(fa) * ge), c * (1 - m[:, None]) + m[:, None] * (1 + .12 * n - .14 * np.abs(fa) * ge)[:, None]
    g.fein = fein
    def malen(P, C, N, g_):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 11, 9, 3); ge, ba = zone(P); C = misch(C, '#3a0810', .55 * maske(-N[:, 1] + .3 * n, .25, .9) * (1 - ge)); C = misch(C, '#f07a48', .55 * ba * maske(N[:, 2], .3, .8)); C = misch(C, '#1a0a0e', .92 * maske(np.linalg.norm((np.c_[q, y, z] - [.080, .915, .150]) * [.80, 1.35, .7], axis=1), .056, .036) * ge)
        C = misch(C, '#6a1016', .6 * ge * maske(np.abs(sin((y + .25 * q) * 95 + 2.5 * n)), .82, .98) * maske(y, .95, .97)); C = misch(C, '#ff7a4a', .30 * ge * maske(np.linalg.norm((np.c_[q, y, z] - [.108, .872, .125]), axis=1), .045, .012)); C = misch(C, '#200a0c', .9 * maske(z, .06, .09) * maske(np.abs(y - .823 - .30 * q ** 1.6), .013, .006) * maske(q, .112, .098)); return C
    g.malen.insert(0, malen); alt_glut = g.glut
    def glut(P, C, N, g_): x, y, z = P.T; q = np.abs(x); return np.clip(alt_glut(P, C, N, g_) + glow(.85 * maske(z, .045, .08) * maske(z, .158, .135) * maske(np.abs(y - .823 - .30 * q ** 1.6), .012, .004) * maske(q, .106, .085)) + lin('#ff5a10') * (.10 * maske(np.linalg.norm((np.c_[q, y, z] - [.080, .915, .150]), axis=1), .060, .02))[:, None], 0, 1)
    g.glut = glut
    # Gesicht: Glutaugen, Fangzähne, Zahnreihe, Bart
    for s in (1, -1):
        w.auge('Head', (s * .079, .914, .132), .039, (s * .22, -.02, 1), '#ffc02a', '#200604', '#fff2a0', gross=1.7, pup=.42, schlitz=.26, form=(1.18, .78), neig=20, platt=.80, glut='#ffb020', licht=False)
        w.lid(g, 'Head', (s * .079, .914, .132), .039, (s * .22, -.02, 1), RD, .86, 20, (1.18, .78), .008, 1.10)
        w.teil(dorn((s * .050, .836, .144), (s * .056, .778, .172), .0130, '#f0dcb0', '#fffdf0', (s * .05, 0, .10), 7, 5, 'weiss', .7), 'Head')
        for x, z, l in ((.014, .160, .017), (.032, .158, .020), (.072, .138, .018), (.088, .124, .014)): w.zier(dorn((s * x, .838, z), (s * x, .838 - l * 1.25, z + .003), .0082, '#f0dcb0', '#fffdf0', (0, 0, .1), 5, 2, 'weiss'), 'Head')
        for x, z, l in ((.022, .140, .017), (.042, .134, .020), (.060, .122, .024)): w.zier(dorn((s * x, .802, z), (s * x * 1.02, .806 + l * 1.15, z + .004), .0080, '#f0dcb0', '#fffdf0', (0, 0, .1), 5, 2, 'weiss'), 'Kiefer')
        hornteil(w, 'Head', [(s * .088, 1.005, -.002), (s * .150, 1.075, -.022), (s * .205, 1.170, -.012), (s * .188, 1.290, .040)], .046, 11, 4); w.teil(reif((s * .108, 1.030, -.009), (s * .75, .85, -.25), .044, .020, .008, AU, 14), 'Head')
        for i, (x, y, z, l) in enumerate(((.156, .960, -.045, .060), (.162, .905, -.075, .050), (.150, .845, -.085, .042))): heissdorn(w, 'Head', (s * x * .94, y, z), (s * (x + l * .75), y + l * .35, z - l * .8), .014, '#2a1216', '#ff7a24', (0, .08, 0), 6, 3, von=.5)
        w.zier(reif((s * .243, .918, -.022), (s * .4, -.2, 1), .014, .006, .0045, AU, 10), f'Ohr{s}')
    for i, z in enumerate((.075, .030, -.020, -.070, -.115)): h = (.040, .055, .062, .055, .042)[i]; p = V3(0, (1.026, 1.046, 1.046, 1.026, .986)[i], z); heissdorn(w, 'Head', p, p + V3(0, h, -h * .75), .013, '#2a1216', '#ff8a2c', (0, .10, -.08), 6, 4, von=.35)
    for i, (y, z) in enumerate(((.690, -.075), (.645, -.098), (.598, -.106), (.550, -.106), (.500, -.104))): h = (.034, .046, .046, .040, .030)[i]; heissdorn(w, 'Body', (0, y, z), (0, y + h * .55, z - h), .012, '#2a1216', '#ff8a2c', (0, .10, 0), 6, 3, von=.35)
    for k, (a_, b_, kn) in enumerate((((.022, .372, -.205), (.030, .420, -.232), 'Tail0'), ((.078, .328, -.292), (.066, .372, -.318), 'Tail1'), ((.182, .328, -.352), (.166, .356, -.388), 'Tail2'))): heissdorn(w, kn, a_, b_, .0095, '#2a1216', '#ff8a2c', (0, .08, 0), 5, 3, von=.3)
    # Schwanzspitze: Klinge mit Glutrand
    ts = norm(V3(.045, .145, .020)); Q = basis(ts, (.3, .1, 1)); p = V3(.330, .540, -.335); w.teil(klingenplatte([(0, .140), (-.020, .098), (-.050, .052), (-.056, .018), (-.030, .026), (-.012, 0), (.012, 0), (.030, .026), (.056, .018), (.050, .052), (.020, .098)], .020, .007, '#2a1a1c', '#ff9a38', Q, p, .02, .13), 'Tail3', glut=lambda P, N, C: glow(maske((P - p) @ ts, .02, .13) ** 1.2 * .9 + .25)); w.teil(reif(p + ts * .004, ts, .012, .016, .007, AU, 10), 'Tail3')
    # Rüstung und Schmuck
    for s in (1, -1):
        a = w.P[f'Arm{s}']; e = w.P[f'Elbow{s}']; ha = h0 if s < 0 else V3(.330, .512, .150); schulterplatte(w, f'Arm{s}', a + V3(s * .020, .040, 0), (s * .66, .75, 0), .073, lagen=2)
        eisenreif(w, f'Elbow{s}', e * .42 + ha * .58, ha - e, .043, .056, .007, n=14, dornen=0); [heissdorn(w, f'Elbow{s}', e * q + ha * (1 - q) + V3(s * .036, .022, -.010), e * q + ha * (1 - q) + V3(s * .076, .052, -.022), .011, '#4a444c', '#ff9a40', (0, .05, 0), 6, 3, 'eisen') for q in (.55, .30)]
        K, F = w.P[f'Knee{s}'], w.P[f'Foot{s}']; H_ = V3(s * .124, .132, -.052); eisenreif(w, f'Knee{s}', K * .22 + H_ * .78, K - H_, .032, .034, .006, n=13, nieten=6)
    eisenreif(w, 'Body', (0, .478, -.002), (0, 1, 0), .104, .034, .009, .86, 22, nieten=12); glutstein(w, 'Body', (0, .478, .098), (0, 0, 1), (0, 1, 0), .025, .031, .016)
    for i in range(8):   # Schurz aus Eisenlamellen mit Goldkante
        a = TAU * i / 8; d = V3(sin(a), 0, cos(a) * .86); q = V3(0, .466, 0) + d * .106; vh = abs(d[2]) > .5; l = .125 if vh else .085; o = norm(d + V3(0, .25, 0)); y = norm(d * .30 + V3(0, -1, 0)); Bq = np.stack([norm(np.cross(-y, o)), -y, norm(np.cross(norm(np.cross(-y, o)), -y))], 1); fo = np.array([(-.032, 0), (.032, 0), (.036, -l * .62), (0, -l), (-.036, -l * .62)])
        w.teil(klingenplatte(fo * 1.10, .005, .001, AUD, AU, Bq, q - o * .001, -l, 0, 'metall'), 'Body'); w.teil(klingenplatte(fo * .90, .010, .003, '#5a1016' if i % 2 else FE, '#2a2026', Bq, q + o * .0015, -l, 0, 'leder' if i % 2 else 'eisen'), 'Body'); w.zier(kugelteil(q + y * l * .74 + o * .008, .0052, AUH, 6, 'metall'), 'Body')
    ke = [V3(sin(a) * .098, .722 - .052 * (1 + cos(a)) * .5, .012 + cos(a) * .094) for a in np.radians(np.linspace(0, 360, 19)[:-1])]; g.fertig(); ke, kn_ = g.drauf(np.array(ke), .004, 8); ke = ke + kn_ * .004; w.teil(rohr(ke, .0066, 5, 'metall', AU, geschlossen=True), 'Body'); glutstein(w, 'Body', (0, .636, .120), (0, .12, 1), (0, 1, 0), .021, .029, .015)
    # Flügel: Finger, Haut, Daumenkralle
    for s in (1, -1):
        m_ = lambda L: spline([(s * x, y, z) for x, y, z in L], 4); W = (.395, .975, -.165); B1 = m_([W, (.52, 1.000, -.200), (.720, .930, -.215), (.876, .775, -.195)]); B2 = m_([W, (.49, .935, -.225), (.640, .790, -.255), (.735, .585, -.235)]); B3 = m_([W, (.445, .885, -.225), (.520, .690, -.250), (.545, .480, -.225)]); B4 = m_([W, (.400, .870, -.205), (.380, .660, -.215), (.345, .470, -.180)]); B5 = np.array([(s * x, y, z) for x, y, z in (W, (.300, .925, -.150), (.170, .775, -.105), (.092, .665, -.090), (.088, .580, -.092), (.086, .500, -.095))])
        FI, SW_, WI = [f'Fing{s}_{i}' for i in (1, 2, 3)], f'Schwinge{s}', f'Wing{s}'; an_ = lambda b: (lambda u, b=b: {SW_: 1 - maske(u, 0, .12), b: maske(u, 0, .12)}); arm = lambda u: {SW_: 1 - maske(u, 0, .10), WI: maske(u, 0, .10) * (1 - maske(u, .62, .80)), 'Body': maske(u, .62, .80)}
        hm, hw, hf = haut([B1, B2, B3, B4, B5], [an_(FI[0]), an_(FI[1]), an_(FI[2]), an_(FI[2]), arm], 5, 4, .17, .022, .004)
        def hautfarbe(P, N, C, hf=hf): u, v = hf(P).T; ad = np.clip(1 - np.abs(S3.nz(P * [1, .55, 1], 13, 6, 3)) / .10, 0, 1) * maske(u, .05, .2); ra = maske(u, .90, 1.0); C = C * (1 + .18 * S3.nz(P, 40, 3, 2))[:, None]; C = misch(C, '#4a0a0c', .65 * ad); return heiss(C, .85 * ra * (.6 + .5 * S3.nz(P, 60, 4, 2)))
        def hautglut(P, N, C, hf=hf): u, v = hf(P).T; ad = np.clip(1 - np.abs(S3.nz(P * [1, .55, 1], 13, 6, 3)) / .10, 0, 1); q = 4 * v * (1 - v); return np.clip(lin('#c82a08') * (.16 * q * maske(u, .1, .7) * (1 - .8 * ad))[:, None] + glow(.8 * maske(u, .90, 1.0) * np.clip(.55 + .6 * S3.nz(P, 60, 4, 2), 0, 1)), 0, 1)
        w.fest.append(len(w.teile)); w.teil(hm, hw, hautfarbe, hautglut)
        for i, B_ in enumerate((B1, B2, B3, B4)):
            kn = FI[min(i, 2)]; w.teil(rohr(B_, lambda x: .0135 * (1 - x) ** .6 * .72 + .0040, 6, 'horn', '#3a2024'), kn); e = B_[-1]; d = norm(B_[-1] - B_[-2]); heissdorn(w, kn, e - d * .008, e + d * .034 + V3(0, -.006, 0), .0075, '#1a1214', '#ffa040', (0, .1, 0), 6, 3, von=.2)
            for q in (.36, .70): k_ = int(q * (len(B_) - 1)); w.zier(kugelteil(B_[k_], (.012, .012, .012) if q < .5 else .0095, '#2c1a1e', 7, 'horn'), kn)
        heissdorn(w, SW_, (s * .410, 1.028, -.147), (s * .436, 1.108, -.090), .0140, '#1a1214', '#ffa040', (s * .10, .06, -.12), 7, 5, von=.35); w.teil(reif((s * .340, .945, -.156), (s * .82, .50, -.1), .027, .018, .006, AU, 12), WI)
    # Dreizack: gedrehter Eisenschaft, Lederwicklung, Krone mit Glutstein, drei Widerhakenspitzen in Weißglut
    Q = basis(t, (0, 0, 1)); m = lambda x: x.mat(Q).t(*h0); dz_ = lambda P: (P - h0) @ t
    w.teil(m(rohr([(0, -.415, 0), (0, -.2, 0), (0, .05, 0), (0, .30, 0), (0, .455, 0)], .0118, 7, 'eisen', '#4a444c')), 'Weapon'); w.teil(m(rohr([(cos(a) * .0128, y, sin(a) * .0128) for a, y in zip(np.linspace(0, TAU * 4, 33), np.linspace(.075, .41, 33))], .0040, 3, 'metall', AU)), 'Weapon'); w.zier(m(rohr([(cos(a) * .0125, y, sin(a) * .0125) for a, y in zip(np.linspace(0, TAU * 4, 33), np.linspace(-.075, .065, 33))], .0085, 3, 'leder', '#6a3020')), 'Weapon')
    for y, R in ((-.405, .017), (-.095, .018), (.078, .018), (.425, .021)): w.teil(m(dreh([(.009, y - .014), (R, y - .008), (R * 1.12, y), (R, y + .008), (.009, y + .014)][::-1], 10, 'metall', AU)), 'Weapon')
    heissdorn(w, 'Weapon', h0 - t * .415, h0 - t * .475, .012, '#4a444c', '#ff8a30', (0, 0, 0), 6, 2, 'eisen'); w.fest.append(len(w.teile)); w.teil(m(rohr(spline([(-.098, .580, 0), (-.100, .520, 0), (-.072, .468, 0), (0, .448, 0), (.072, .468, 0), (.100, .520, 0), (.098, .580, 0)], 2), .0112, 5, 'eisen', '#4a444c')), 'Weapon')
    for s in (1, -1): w.zier(m(rohr(spline([(s * .018, .440, 0), (s * .052, .420, 0), (s * .066, .440, 0), (s * .054, .452, 0)], 3), lambda x: .0065 * (1 - .5 * x), 5, 'metall', AU)), 'Weapon')
    zk = np.array([(0, .130), (-.014, .070), (-.026, .022), (-.024, .006), (-.009, .024), (-.007, 0), (.007, 0), (.009, .024), (.024, .006), (.026, .022), (.014, .070)])
    for x, y, f_ in ((-.098, .570, .82), (.098, .570, .82), (0, .555, 1.18)): w.teil(klingenplatte(zk * f_ + [x, y], .019 * f_, .008, '#3a2a2c', '#ffc060', Q, h0, y + .01, y + .12 * f_), 'Weapon', glut=lambda P, N, C, y=y, f_=f_: glow(.25 + .9 * maske(dz_(P), y, y + .11 * f_))); w.teil(m(kugelteil((x, y + .004, 0), .0140, AU, 8, 'metall')), 'Weapon')
    w.teil(m(rohr([(0, .43, 0), (0, .57, 0)], .0115, 6, 'eisen', '#4a444c')), 'Weapon')
    for z in (1, -1): a, b = stein((0, .470, .012 * z), (0, 0, z), (0, 1, 0), .017, .024, .013, '#ffa030', AU); w.teil(m(a), 'Weapon', glut='#ff8a20', rund=False); w.teil(m(b), 'Weapon', rund=False)
    w.fokus((0, .90, .13), .20, 1.7); kobold_bewegung(w); return w


def kobold_bewegung(w):
    F = beine2(w); L = lambda z, y=0, falt=0, x=0, sch=0: {'Wing1': (x, y, z), 'Wing-1': (x, -y, -z), 'Schwinge1': (0, 0, sch), 'Schwinge-1': (0, 0, -sch), **{f'Fing{s}_{i}': (0, 0, -s * falt * k) for s in (1, -1) for i, k in ((1, 1.0), (2, .62), (3, .22))}}
    def fluegel(clip, n, hub, ph=0.0, falt=8, mitte=0.0):
        for s in (1, -1): w.dazu(clip, f'Wing{s}', lambda p, s=s: (0, 0, s * (mitte + hub * sin(p * TAU * n + ph)))); w.dazu(clip, f'Schwinge{s}', lambda p, s=s: (0, 0, s * hub * .55 * sin(p * TAU * n + ph - .8))); [w.dazu(clip, f'Fing{s}_{i}', lambda p, s=s, i=i: (0, s * 5 * sin(p * TAU * n + ph - 1.2 - .3 * i), -s * falt * (1.1 - .3 * i) * (.5 - .5 * sin(p * TAU * n + ph - 1.0)))) for i in (1, 2, 3)]
    ruhe2(w, 11, 4); fluegel('Idle', 2, 9, 0, 14); w.dazu('Idle', 'Tail0', lambda p: (4 * sin(p * TAU * 2), 20 * sin(p * TAU), 0)); w.dazu('Idle', 'Kiefer', lambda p: (3 + 3 * sin(p * TAU * 2) + 10 * glocke(p, .62, .06), 0, 0)); w.dazu('Idle', 'Weapon', lambda p: (4 * sin(p * TAU * 2), 0, 5 * sin(p * TAU + .5))); [w.dazu('Idle', f'Ohr{s}', lambda p, s=s: (0, 0, s * (26 * glocke(p, .30 - .10 * s, .025) + 4 * sin(p * TAU * 2)))) for s in (1, -1)]
    w.schieb('Idle', 'Head', lambda p: (0, .004 * sin(p * TAU * 2), 0))
    gehen2(w, F, .82, .150, .105, 13, 24, .045, 8, 13, .55, 34, zeh=.06); fluegel('Move', 2, 24, .6, 26, 4); w.dazu('Move', 'Tail0', lambda p: (-12 + 5 * sin(p * TAU * 2), 18 * sin(p * TAU), 0)); w.dazu('Move', 'Weapon', lambda p: (12 + 7 * sin(p * TAU * 2), 0, 12)); w.dazu('Move', 'Kiefer', lambda p: (7 + 5 * sin(p * TAU * 2), 0, 0))
    f = lambda s, *v: {f'Fuss:{F[s]}': v}; Z = {k: (0, 0, 0) for k in ('Root.pos', 'Body', 'Head', 'Arm1', 'Arm-1', 'Elbow1', 'Elbow-1', 'Weapon', 'Kiefer', 'Tail0')}; Z = {**Z, **L(0), **f(1, 0, 0, 0), **f(-1, 0, 0, 0)}; K = lambda a: {'Kiefer': (a, 0, 0)}
    # Stoß: weit zurückziehen, bei 0,50 s mit Ausfallschritt durchstoßen
    posen(w, 'Attack', .89, [(0, {}), (.30, {'Root.pos': (-.01, -.045, -.075), 'Body': (-4, -40, 0), 'Head': (4, 34, 0), 'Arm-1': (38, 14, -20), 'Elbow-1': (-24, 0, 0), 'Weapon': (72, 0, 0), 'Arm1': (-62, -18, 6), 'Elbow1': (10, 0, 0), 'Tail0': (0, -24, 0), **K(4), **L(26, 10, -8, 0, 14), **f(-1, 0, 0, -.07)}), (.40, {'Root.pos': (-.01, -.055, -.095), 'Body': (-6, -46, 0), 'Head': (4, 40, 0), 'Arm-1': (46, 16, -22), 'Elbow-1': (-28, 0, 0), 'Weapon': (72, 0, 0), **K(10), **L(34, 12, -12, 0, 18), **f(1, 0, .05, .05)}),
        (.50, {'Root.pos': (.02, -.070, .175), 'Body': (17, 34, 0), 'Head': (-12, -28, 0), 'Arm-1': (-72, -32, 4), 'Elbow-1': (56, 0, 0), 'Weapon': (84, 0, 0), 'Arm1': (36, 0, 34), 'Elbow1': (-10, 0, 0), 'Tail0': (-16, 26, 0), **K(30), **L(-30, -16, 30, 0, -16), **f(1, 0, 0, .21)}), (.60, {'Root.pos': (.02, -.066, .180), 'Body': (19, 38, 0), 'Head': (-12, -30, 0), 'Arm-1': (-74, -36, 4), 'Elbow-1': (58, 0, 0), 'Weapon': (86, 0, 0), **K(24), **L(-24, -12, 26, 0, -12)}), (.89, Z)])
    # Sprung mit Stich von oben: Flügelschlag hebt ihn an, bei 0,50 s fährt der Dreizack in den Boden
    posen(w, 'Attack2', .89, [(0, {}), (.12, {'Root.pos': (0, -.085, -.03), 'Body': (16, 0, 0), 'Head': (-12, 0, 0), 'Arm-1': (24, 0, -14), 'Weapon': (20, 0, 0), 'Arm1': (26, 0, 18), **L(40, 0, -10, 0, 20), **K(3)}), (.32, {'Root.pos': (0, .215, .02), 'Body': (-20, 0, 0), 'Head': (12, 0, 0), 'Arm-1': (-140, 0, 4), 'Elbow-1': (50, 0, 0), 'Weapon': (196, 0, 0), 'Arm1': (-120, 0, 14), 'Elbow1': (44, 0, 0), 'Tail0': (26, 0, 0), **K(26), **L(-28, 0, 24, 0, -18), **f(1, 0, .20, -.05), **f(-1, 0, .17, -.10)}), (.40, {'Root.pos': (0, .235, .06), 'Body': (-22, 0, 0), 'Head': (16, 0, 0), 'Arm-1': (-150, 0, 4), 'Elbow-1': (46, 0, 0), 'Weapon': (232, 0, 0), **K(32), **L(6, 0, 6, 0, 8), **f(1, 0, .22, .02), **f(-1, 0, .19, -.06)}),
        (.50, {'Root.pos': (0, -.125, .10), 'Body': (36, 8, 0), 'Head': (-20, -6, 0), 'Arm-1': (-64, 6, 14), 'Elbow-1': (26, 0, 0), 'Weapon': (127, 0, 0), 'Arm1': (-44, 0, 26), 'Elbow1': (-20, 0, 0), 'Tail0': (-34, 0, 0), **K(34), **L(46, 0, -14, 0, 26), **f(1, 0, 0, .13), **f(-1, 0, 0, -.05)}), (.62, {'Root.pos': (0, -.115, .10), 'Body': (33, 6, 0), 'Weapon': (125, 0, 0), **K(16), **L(38, 0, -8, 0, 18)}), (.89, {**Z, 'Weapon': (0, 0, 0)})])
    posen(w, 'Hit', .42, [(0, {}), (.09, {'Root.pos': (0, -.035, -.065), 'Body': (-18, 16, 6), 'Head': (-16, -20, 10), 'Arm1': (-34, 0, 34), 'Arm-1': (-16, 0, -24), 'Weapon': (-14, 0, -10), 'Tail0': (22, 0, 0), **K(26), **L(30, 14, 30, 0, 10)}), (.42, {k: v for k, v in Z.items() if not k.startswith('Fuss')})])
    A = lambda a, z, e=-20: {'Arm1': (a, 0, z), 'Arm-1': (a, 0, -z), 'Elbow1': (e, 0, 0), 'Elbow-1': (e, 0, 0)}
    posen(w, 'Death', 1.3, [(0, {}), (.12, {'Root.pos': (0, .02, -.07), 'Body': (-22, 10, 6), 'Head': (-26, -10, 8), **A(-40, 40), **K(34), **L(44, 0, -14, 0, 20)}), (.44, {'Root.pos': (0, -.17, -.09), 'Body': (18, -10, -6), 'Head': (26, 0, -10), **A(-12, 14), 'Weapon': (0, 0, 30), **K(10), **L(-22, 0, 40, 0, -12)}), (.80, {'Root': (-80, 0, 0), 'Root.pos': (0, .10, -.12), 'Body': (-6, 0, 0), 'Head': (-14, 0, 6), **A(-46, 58, -10), 'Weapon': (-10, 0, 58), **K(24), **L(-8, 0, 20, 0, 0)}), (.92, {'Root': (-72, 0, 0), 'Root.pos': (0, .12, -.12), 'Head': (12, 0, 4), **A(-20, 66, -10), 'Weapon': (-14, 0, 64), **L(6, 0, 26, 0, 4)}), (1.04, {'Root': (-86, 0, 0), 'Root.pos': (0, .11, -.12), 'Body': (-3, 0, 0), 'Head': (-6, 14, 10), **A(-4, 74, -6), 'Weapon': (-18, 0, 70), **K(14), **L(-2, 0, 34, 0, 0)}), (1.3, {'Root': (-87, 0, 0), 'Root.pos': (0, .11, -.12), 'Head': (-4, 20, 12), **A(0, 76, -4), 'Weapon': (-18, 0, 72), **K(10), **L(-6, 0, 42, 0, -4)})], frei=[(0, 0), (.44, 0), (.76, 1), (1.3, 1)])
