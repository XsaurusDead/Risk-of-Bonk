"""Gegner der Kohlemine: Gruftritter, Laternengeist, Amethystskorpion, Höhlenfledermaus, Truhenschnapper.
Schlagmomente: Ausholzeit der Simulation × 1,2 (das Spiel spielt Angriffe 1,2-fach). Neue Clips: Attack2, Hit, Death, dazu Aufstehen (Ritter, Geist: steigt aus dem Boden, 1,6 s) und Lauern (Truhe)."""
import mimik
import os, numpy as np
import bau
import sdfn as S3
import wesen as WE
from wesen import V3, quats, rm
from wteile import *
from bewegung import bein as beinchen, gelenk, ik, gang, posen, stehen, leer, sin, cos
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
GOLD, KUPF, LI, LI2, LIG, AQ, AQG = '#e8b04a', '#d8843a', '#b06cff', '#f4d8ff', '#a040f0', '#7cffe0', '#28c89c'
glocke = lambda p, m, b: np.exp(-((p - m) / b) ** 2)


class Wesen(WE.Wesen):
    """Wie in der Werkstatt, dazu Kleinteile (klein=True: Nieten, Ringe, Zähnchen), die in der Quest-Fassung entfallen, und eigene Budgets (eigen=Dreiecke) für große glatte Teile: so zerreißt der Vereinfacher dort keinen Schild."""
    def teil(s, m, kn=None, *a, klein=False, eigen=0, **k):
        n = len(s.teile); super().teil(m, kn, *a, **k)
        for q in s.teile[n:]: q['klein'] = klein; q['eigen'] = eigen
    def auge(s, *a, **k):
        n = len(s.teile); super().auge(*a, **k)
        for q in s.teile[n:]: q['eigen'] = s.auge_q if q['m'].tris > s.auge_q else 0
    haut_min, auge_q = 4500, 90
    def netz(s):
        """Lose Krümel, die beim Ausschneiden von Säumen übrig bleiben, fallen weg."""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; alt = WE.SDF.polygonize
        def rein(*a, **k):
            v, f = alt(*a, **k); v, f = np.asarray(v), np.asarray(f); n, l = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v),) * 2), directed=False)
            if n > 1: z = np.bincount(l[f[:, 0]], minlength=n); f = f[z[l[f[:, 0]]] > .004 * len(f)]; us, inv = np.unique(f, return_inverse=True); v, f = v[us], inv.reshape(-1, 3)
            return v, f
        WE.SDF.polygonize = rein; tri = s.tri; s.tri = (max(tri[0], sum(p['m'].tris for p in s.teile) + s.haut_min), tri[1])   # die Haut behält ihr Netz, auch wenn viele harte Teile daraufsitzen; vereinfacht wird danach auf das Budget
        try: return super().netz()
        finally: WE.SDF.polygonize = alt; s.tri = tri


# ------------------------------------------------------------------ Bauteile
def kristallauge(w, kn, p, r, blick, form=(1.5, .62), neig=22, c='#d884ff', kern='#fff4ff', glut='#c860ff', platt=.55): w.auge(kn, p, r, blick, c, kern, c, gross=2.6, pup=.42, schlitz=1.5, form=form, neig=neig, platt=platt, glut=glut, licht=False, spalt=(.13, .50, '#1c0626'))
def fest(w, kn, *L, **k): [w.teil(m, kn, **k) for m in L]


def ringe(P, g, k=265.0, h=.0030):
    """Kettengeflecht: versetzte Reihen kleiner Ringe."""
    u, v = (P[:, 0] + P[:, 2]) * k / np.pi, P[:, 1] * k / np.pi; r = np.floor(v); u = u + .5 * (r % 2); d = np.hypot((u % 1 - .5) * 2, (v % 1 - .5) * 2); q = np.exp(-((d - .68) / .26) ** 2); return h * q, (.50 + .75 * q)[:, None]


def facetten(T, c, stoff='metall', hell=None):
    """Dreiecke (n,3,3) mit harten Flächen; c = Farbe oder (n,3)."""
    T = np.asarray(T, float); V = T.reshape(-1, 3); fn = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); C = np.repeat(np.broadcast_to(lin(c) if isinstance(c, str) else c, (len(T), 3)), 3, 0) * (np.repeat(hell, 3)[:, None] if hell is not None else 1); return M(V, np.repeat(fn, 3, 0), bau.uv(stoff, V[:, 1], V[:, 0] + .5 * V[:, 2], .1), np.clip(C, 0, 1), np.zeros(len(V)), np.arange(len(V)).reshape(-1, 3))


def klinge(Y, W, d, c='#a8b2d0', schneide='#f4f8ff', kehle='#6a3ac0'):
    """Klinge mit Schneiden, Grat und Hohlkehle; Y Höhen, W halbe Breite je Höhe (oder links, rechts)."""
    W = np.asarray(W, float); W = np.stack([W, W], 1) if W.ndim == 1 else W; pr = ((-1, 0), (-.52, .85), (-.17, 1), (0, .35), (.17, 1), (.52, .85), (1, 0)); fa = (schneide, c, kehle, kehle, c, schneide); T, C = [], []
    for z in (1, -1):
        G = np.array([[(x * W[i][0 if x < 0 else 1], y, z * d * h * min(1, W[i].sum() / W.sum(1).max() * 1.6)) for x, h in pr] for i, y in enumerate(Y)])
        for i in range(len(Y) - 1):
            for j in range(6):
                a, b, e, f = G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]
                for t in ((a, b, e), (a, e, f)):
                    if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-9: T.append(t if z > 0 else t[::-1]); C.append(lin(fa[j]))
    return facetten(T, np.array(C))


def zacke(p, q, r, n=6, c='#6a34c8', c1='#e8c8ff', dreh=0.0, spitz=.32, fuss=.80):
    """Kristallstab von p nach q mit geschliffener Spitze und harten Flächen."""
    p, q = a3(p), a3(q); L = np.linalg.norm(q - p); B = basis(q - p); a = np.arange(n) * TAU / n + dreh; k = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); s = 1 + .10 * np.sin(a * 2 + dreh * 5); R0, R1 = k * r * fuss, k * (r * s)[:, None] + [0, L * (1 - spitz), 0]; R1[:, 1] += L * .06 * np.sin(a + dreh * 3); sp = V3(r * .15, L, 0); T, H, Y = [], [], []
    for i in range(n):
        j = (i + 1) % n
        for t in ((R0[i], R1[i], R1[j]), (R0[i], R1[j], R0[j]), (R1[i], sp, R1[j])): T.append(t); H.append(.72 + .45 * ((i * 7) % n) / n); Y.append(np.mean([v[1] for v in t]) / L)
    t = np.clip(np.array(Y), 0, 1)[:, None] ** 1.3; m = facetten(T, lin(c) * (1 - t) + lin(c1) * t, 'kristall', np.array(H)); return m.mat(B).t(*p)


def buschel(w, kn, p, n, L, r, streu=.55, seed=1, c='#6a34c8', c1='#ecd0ff', glut=LIG, anzahl=5):
    """Kristallgruppe, die aus einer Fläche wächst."""
    g = np.random.default_rng(seed); n = norm(a3(n)); B = basis(n)
    for i in range(anzahl):
        a = TAU * i / max(anzahl - 1, 1) + g.uniform(-.3, .3); k = 0 if i == 0 else 1; d = n + B @ V3(np.cos(a), 0, np.sin(a)) * streu * k * g.uniform(.7, 1.2); l = L * (1 if i == 0 else g.uniform(.42, .75)); q = a3(p) + B @ V3(np.cos(a), 0, np.sin(a)) * r * 1.1 * k; w.teil(zacke(q - norm(d) * l * .12, q + norm(d) * l, r * (1 if i == 0 else g.uniform(.55, .8)), 6, c, c1, g.uniform(0, 1)), kn, glut=glut, rund=False)


def nieten(w, kn, L, r=.011, c=GOLD): [w.teil(richten(kugel(1, 7 / S.q, 'metall', c).s_(r, r * .6, r), p, n), kn, klein=True) for p, n in L]


def finger(g, kn, h, s, c, r=.019, k=.008, lang=1.0, griff=True):
    """Vier Finger und Daumen um einen Griff (Hand bei h)."""
    for i in range(4): y = .036 - .024 * i; g.kette(kn, [(*(h + V3(s * .034, y, .020)), r), (*(h + V3(s * .018, y + .002, .058 * lang)), r * .95), (*(h + V3(-s * .022, y + .004, .052 * lang)), r * .85)], c, k=k)
    g.kette(kn, [(*(h + V3(-s * .036, .018, .0)), r), (*(h + V3(-s * .030, .044, .036)), r * .9)], c, k=k)


# ------------------------------------------------------------------ Bewegung der Zweibeiner
def atmen(w, clip='Idle', k=.014, n=2): w.dehn(clip, 'Body', lambda p: (1 + k * .8 * sin(p * TAU * n), 1 + k * 1.2 * sin(p * TAU * n), 1 + k * sin(p * TAU * n)))
def beine2(w): w.boden = [('Death', .55), ('Attack', 2), ('Attack2', 2), ('Hit', 2)]; return {s: beinchen(w, f'Leg{s}', f'Knee{s}', f'Foot{s}') for s in (1, -1)}
def ruhe2(w, kopf=8, arm=3):
    leer(w, 'Idle', 2.8); atmen(w, k=.012); w.dazu('Idle', 'Body', lambda p: (1.2 * sin(p * TAU * 2 + 1), 2 * sin(p * TAU), -1.6 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (2 * sin(p * TAU * 2), kopf * sin(p * TAU), 3 * sin(p * TAU + 1))); [w.dazu('Idle', f'Arm{s}', lambda p, s=s: (arm * sin(p * TAU * 2 + .5 * s), 0, s * (2 + arm * sin(p * TAU * 2)))) for s in (1, -1)]; [w.dazu('Idle', f'Elbow{s}', lambda p, s=s: (-3 + 2.5 * sin(p * TAU * 2 + 1 + s), 0, 0)) for s in (1, -1)]; stehen(w)
def gehen2(w, F, T, schritt, hub, lehn, arm=22, wipp=.02, roll=5, dreh=9, stand=.6, fuss=28, kopf=1.0, zeh=0.0):
    g = w.gr
    def lauf(p): w.schieb('Move', 'Root', lambda p: (roll * .0016 * g * sin(p * TAU + .3), wipp * g * (-1 + cos(p * TAU * 2 - .5)) * .5 - .01 * g, 0)); w.dazu('Move', 'Body', lambda p: (lehn + 2 * sin(p * TAU * 2), -dreh * cos(p * TAU), roll * sin(p * TAU + .3))); w.dazu('Move', 'Head', lambda p: (-lehn * .7 * kopf - 2 * sin(p * TAU * 2 - .6), dreh * .8 * cos(p * TAU), -roll * .8 * sin(p * TAU + .3))); [w.dazu('Move', f'Arm{s}', lambda p, s=s: (s * arm * cos(p * TAU) - 4, 0, s * 5)) for s in (1, -1)]; [w.dazu('Move', f'Elbow{s}', lambda p, s=s: (-14 + s * arm * .45 * cos(p * TAU - .5), 0, 0)) for s in (1, -1)]
    gang(w, 'Move', T, schritt, hub, {F[1]: 0, F[-1]: .5}, stand, fuss, lauf=lauf, zeh=zeh)
def treffer2(w, extra={}): posen(w, 'Hit', .42, [(0, {}), (.09, {'Root.pos': (0, -.03 * w.gr, -.05 * w.gr), 'Body': (-16, 12, 5), 'Head': (-14, -16, 8), 'Arm1': (-24, 0, 26), 'Arm-1': (-20, 0, -22), **extra}), (.42, {'Root.pos': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), 'Arm1': (0, 0, 0), 'Arm-1': (0, 0, 0), **{k: (0, 0, 0) for k in extra}})])


# ------------------------------------------------------------------ Gruftritter (Ausholen 0,5 s → Treffer bei 0,60 s)
def ritter_bewegung(w):
    def posen(w, name, T, L, **k):   # der Schild bleibt aufrecht, wenn der Arm sich hebt
        a = e = 0.0; Q = []
        for t, p in L: a, e = p.get('Arm1', (a,))[0], p.get('Elbow1', (e,))[0]; Q.append((t, {'Schild': (-.82 * (a + e), 0, 0), **p}))
        from bewegung import posen as po; po(w, name, T, Q, **k)
    treffer2 = lambda w, x: posen(w, 'Hit', .42, [(0, {}), (.09, {'Root.pos': (0, -.06, -.10), 'Body': (-16, 12, 5), 'Head': (-14, -16, 8), 'Arm1': (-24, 0, 26), 'Arm-1': (-20, 0, -22), **x}), (.42, {'Root.pos': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), 'Arm1': (0, 0, 0), 'Arm-1': (0, 0, 0), **{k: (0, 0, 0) for k in x}})])
    F = beine2(w); ruhe2(w, 9, 2.5); w.dazu('Idle', 'Kiefer', lambda p: (3 + 2 * sin(p * TAU * 2) + 12 * glocke(p, .62, .03) + 9 * glocke(p, .70, .03), 0, 0)); w.dazu('Idle', 'Weapon', lambda p: (4 * sin(p * TAU * 2), 0, 5 * sin(p * TAU + .5)))
    gehen2(w, F, .82, .215, .13, 9, 20, .030, 6, 10, zeh=.14); w.dazu('Move', 'Weapon', lambda p: (8 * sin(p * TAU * 2), 0, 0)); w.dazu('Move', 'Kiefer', lambda p: (5 + 4 * sin(p * TAU * 2), 0, 0)); f = lambda s, *v: {f'Fuss:{F[s]}': v}; K = lambda a: {'Kiefer': (a, 0, 0)}
    Z = {'Root.pos': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), 'Arm1': (0, 0, 0), 'Arm-1': (0, 0, 0), 'Elbow1': (0, 0, 0), 'Elbow-1': (0, 0, 0), 'Weapon': (0, 0, 0), **K(3), **f(1, 0, 0, 0), **f(-1, 0, 0, 0)}
    # Hieb von oben über die Schulter
    posen(w, 'Attack', 1.2, [(0, {}), (.32, {'Root.pos': (-.02, -.05, -.10), 'Body': (-12, -34, -4), 'Head': (6, 28, 0), 'Arm-1': (-128, 0, -22), 'Elbow-1': (-44, 0, 0), 'Weapon': (-26, 0, 0), 'Arm1': (-34, 0, 12), 'Elbow1': (-34, 0, 0), **K(8), **f(-1, 0, 0, -.10)}), (.48, {'Root.pos': (-.02, -.05, -.12), 'Body': (-15, -40, -5), 'Head': (8, 32, 0), 'Arm-1': (-140, 0, -24), 'Elbow-1': (-54, 0, 0), 'Weapon': (-34, 0, 0), **K(14), **f(1, 0, .09, .10)}),
        (.61, {'Root.pos': (.02, -.12, .20), 'Body': (24, 28, 6), 'Head': (-12, -18, 0), 'Arm-1': (-56, -20, 10), 'Elbow-1': (8, 0, 0), 'Weapon': (96, 14, -24), 'Arm1': (26, 0, 28), 'Elbow1': (-20, 0, 0), **K(24), **f(1, 0, 0, .30)}), (.74, {'Root.pos': (.02, -.14, .21), 'Body': (30, 38, 8), 'Head': (-14, -24, 0), 'Arm-1': (-28, -28, 18), 'Elbow-1': (4, 0, 0), 'Weapon': (94, 20, -26), **K(16)}), (.86, {'Root.pos': (.02, -.13, .20), 'Body': (28, 36, 7), 'Arm-1': (-24, -26, 18), 'Weapon': (88, 18, -24)}), (1.2, Z)])
    # Schildstoß, dann Stich
    posen(w, 'Attack2', 1.2, [(0, {}), (.26, {'Root.pos': (.01, -.07, -.10), 'Body': (4, 26, 0), 'Head': (0, -22, 0), 'Arm1': (-30, 10, 6), 'Elbow1': (-66, 0, 0), 'Arm-1': (32, 0, -14), 'Elbow-1': (-30, 0, 0), 'Weapon': (70, 0, -18), **K(6)}), (.40, {'Root.pos': (0, -.08, .08), 'Body': (10, -30, 0), 'Head': (-4, 26, 0), 'Arm1': (-74, -14, 0), 'Elbow1': (-26, 0, 0), 'Arm-1': (42, 0, -14), 'Elbow-1': (-40, 0, 0), 'Weapon': (78, 0, -18), **K(12), **f(1, 0, .02, .16)}), (.49, {'Root.pos': (0, -.08, .06), 'Body': (8, -36, 0), 'Head': (-2, 32, 0), 'Arm1': (-62, -10, 6), **f(1, 0, 0, .16)}),
        (.61, {'Root.pos': (0, -.12, .26), 'Body': (18, 36, 0), 'Head': (-12, -30, 0), 'Arm1': (22, 0, 34), 'Elbow1': (-26, 0, 0), 'Arm-1': (-66, -30, 2), 'Elbow-1': (44, 0, 0), 'Weapon': (88, 0, -20), **K(26), **f(1, 0, 0, .34)}), (.78, {'Root.pos': (0, -.12, .26), 'Body': (18, 38, 0), 'Arm-1': (-62, -32, 2), 'Weapon': (90, 0, -20), **K(14)}), (1.2, Z)])
    treffer2(w, {'Kiefer': (26, 0, 0), 'Elbow1': (-40, 0, 0), 'Weapon': (-14, 0, -10)})
    A = lambda a, z, e: {'Arm1': (a, 0, z), 'Arm-1': (a, 0, -z), 'Elbow1': (e, 0, 0), 'Elbow-1': (e, 0, 0)}
    # Bricht in die Knie, stützt sich kurz aufs Schwert und kippt nach vorn
    posen(w, 'Death', 1.7, [(0, {}), (.12, {'Root.pos': (0, 0, -.10), 'Body': (-20, 10, 5), 'Head': (-24, -10, 8), **A(-30, 34, -26), **K(34)}), (.46, {'Root.pos': (0, -.30, -.02), 'Body': (14, -8, -4), 'Head': (20, 8, -6), **A(-26, 12, -30), **K(12)}), (.74, {'Root.pos': (0, -.33, 0), 'Body': (20, 4, 3), 'Head': (30, -6, 6), 'Arm-1': (-58, 0, -6), 'Elbow-1': (-20, 0, 0), 'Weapon': (-20, 0, 0), 'Arm1': (4, 0, 14), **K(20)}), (.92, {'Root.pos': (0, -.31, 0), 'Body': (12, 0, 0), 'Head': (-14, 0, 0), **K(38)}), (1.22, {'Root': (80, 0, 0), 'Root.pos': (0, .22, -.10), 'Body': (4, 0, 0), 'Head': (-16, 10, 0), **A(-70, 44, -20), 'Weapon': (40, 0, -20)}), (1.32, {'Root': (74, 0, 0), 'Root.pos': (0, .27, -.10), 'Head': (2, 14, 0)}), (1.44, {'Root': (84, 0, 0), 'Root.pos': (0, .24, -.10), 'Head': (-8, 24, 4), **A(-76, 58, -10), **K(18)}), (1.7, {'Root': (85, 0, 0), 'Root.pos': (0, .23, -.10), 'Head': (-6, 28, 6), **K(10)})], frei=[(0, 0), (.92, 0), (1.18, 1), (1.7, 1)])
    # Steigt aus dem Boden (Hinterhalt und Totenruf: 1,6 s)
    posen(w, 'Aufstehen', 1.95, [(0, {'Root.pos': (0, -2.05, 0), 'Root': (0, -30, 0), 'Body': (20, 0, 0), 'Head': (24, 0, 0), **A(-150, 10, -30)}), (.40, {'Root.pos': (0, -1.42, 0), 'Root': (0, -20, 4), 'Body': (6, 0, 6), 'Head': (-10, 8, 0), **A(-165, 16, -16), **K(20)}), (.62, {'Root.pos': (0, -1.30, 0), 'Root': (0, -12, -5), 'Body': (26, 0, -4), 'Head': (-20, -10, 0), **A(-70, 40, -60)}), (1.05, {'Root.pos': (0, -.62, 0), 'Root': (0, -4, 4), 'Body': (30, 0, 4), 'Head': (-26, 8, 0), **A(-22, 38, -50), **K(30)}), (1.45, {'Root.pos': (0, -.10, 0), 'Root': (0, 0, 0), 'Body': (18, 0, 0), 'Head': (8, 0, 0), **A(-8, 20, -30), **K(8)}), (1.68, {'Root.pos': (0, 0, 0), 'Body': (-12, 0, 0), 'Head': (-16, 0, 0), **A(-14, 36, -40), **K(34)}), (1.95, Z)], frei=[(0, 1), (1.35, 1), (1.55, 0), (1.95, 0)])


@wesen('CryptKnight', 'Gruftritter')
def ritter():
    w = Wesen('CryptKnight', 'Gruftritter', f'{ALT}/CryptKnight.json', 1.95, (12400, 3800), 1024, 2, .015); ST, SH, NA, VI, KN = '#59627e', '#8a95b6', '#2b3048', '#4c2092', '#e6d6b4'
    w.knochen('Umhang1', 'Body', (0, 1.17, -.20), (85, 6, 1.0)); w.knochen('Umhang2', 'Umhang1', (0, .87, -.27), (70, 5.5, 1.0)); w.knochen('Umhang3', 'Umhang2', (0, .56, -.32), (60, 5, 1.0)); w.knochen('Busch1', 'Head', (0, 1.735, -.03), (150, 8, .2)); w.knochen('Busch2', 'Busch1', (0, 1.84, -.17), (90, 6, .6)); w.knochen('Schurz1', 'Body', (0, .72, .20), (90, 6, 1.0)); w.knochen('Schurz2', 'Schurz1', (0, .51, .23), (70, 5, 1.0)); w.knochen('Kiefer', 'Head', (0, 1.355, .06)); w.knochen('Schild', 'Elbow1', (.515, .800, .300))
    w.spitze = {'Umhang3': V3(0, -.30, -.05), 'Busch2': V3(0, -.10, -.22), 'Schurz2': V3(0, -.21, .02)}
    k = w.g('kette', 'stoff', anteil=.7, vox=.014); k.fein = ringe; p = w.g('ruestung', 'metall', anteil=2.0, amp=1.6, vox=.0105, k=.008, saum=.12); t = w.g('tuch', 'stoff', anteil=.75, vox=.012, k=.02); b = w.g('schaedel', 'haut', anteil=.42, vox=.0085, k=.014, amp=1.2, mass=.5); w.haut = 'kette'
    # Kettenhemd
    k.kette('Body', [(0, .66, 0, .150), (0, .85, 0, .145), (0, 1.08, 0, .180)], '#4a5068', sx=1.05, sy=.82, k=.04); k.kette('Head', [(0, 1.20, -.01, .110), (0, 1.32, -.02, .120)], '#4a5068', k=.03)
    # Brustharnisch, Bauchreifen, Kragen
    p.ei('Body', (0, 1.035, .005), (.248, .200, .190), ST, None, .03); [p.ei('Body', (s * .105, 1.070, .098), (.128, .120, .096), ST, (0, s * 12, 0), .03) for s in (1, -1)]; p.kette('Body', [(0, 1.18, .158, .016), (0, 1.02, .200, .028), (0, .89, .186, .018)], SH, k=.015)
    for y, R in ((.875, .208), (.815, .202), (.755, .210), (.695, .226)): p.ei('Body', (0, y, .002), (R, .046, R * .83), ST)
    p.kette('Body', [(0, 1.205, -.005, .135), (0, 1.262, .0, .150)], ST, sy=.92, k=.012); p.ei('Body', (0, 1.33, -.0), (.135, .11, .125), ST, None, .01, 1)
    for s in (1, -1):
        A, E, L, Kn, F = f'Arm{s}', f'Elbow{s}', f'Leg{s}', f'Knee{s}', f'Foot{s}'; a, e, l, kn, fu = (w.P[q] for q in (A, E, L, Kn, F)); h = V3(-.521, .812, .311) if s < 0 else V3(.515, .800, .300)
        k.kette([A, A, E], [(s * .22, 1.115, 0, .085), (*a, .092), (*e, .066), (*(e * .4 + h * .6), .052)], '#4a5068', k=.02); k.kette([L, L, Kn], [(s * .11, .70, 0, .120), (*l, .118), (*kn, .078), (*fu, .060)], '#4a5068', k=.03)
        # Schulterplatten in drei Lagen
        for (dx, y, z, rx, ry, rz) in ((.405, 1.165, 0, .150, .098, .158), (.440, 1.088, .004, .126, .066, .140), (.462, 1.020, .012, .106, .054, .120)): p.ei(A, (s * dx, y, z), (rx, ry, rz), ST, (0, 0, -s * 22), .004)
        p.kette(A, [(s * .39, 1.255, -.09, .018), (s * .42, 1.268, 0, .024), (s * .39, 1.255, .09, .018)], SH, k=.02); w.teil(dorn((s * .425, 1.235, -.01), (s * .585, 1.500, -.03), .058, '#3c4258', '#e8eefc', (-s * .05, -.05, 0), 9, 6, 'eisen', .8), A); w.teil(reif((s * .436, 1.252, -.01), (s * .5, 1, 0), .052, .026, .012, GOLD, 14), A, eigen=50)
        buschel(w, A, (s * .400, 1.232, .085), (s * .35, .9, .35), .17 if s > 0 else .10, .028 if s > 0 else .018, seed=3 + s, anzahl=6 if s > 0 else 4)
        ax = norm(e - h); p.ei(E, e + V3(s * .012, 0, -.018), (.082, .078, .080), SH); w.teil(dorn(e + V3(s * .04, .01, -.075), e + V3(s * .10, .03, -.165), .026, '#3c4258', '#e8eefc', n=7, seg=3, stoff='eisen'), E)
        p.kette(E, [(*(e * .74 + h * .26), .070), (*(e * .42 + h * .58), .066), (*(e * .20 + h * .80), .086)], ST, k=.01); w.teil(reif(e * .20 + h * .80, ax, .080, .020, .012, GOLD, 18), E, eigen=60); w.teil(reif(e * .70 + h * .30, ax, .066, .018, .010, KUPF, 16), E, klein=True)
        p.ei(E, h + V3(s * .008, .004, -.012), (.052, .056, .054), NA); finger(p, E, h, s, ST, .020, .004)
        # Beine: Tassette, Kniekachel, Beinröhre, Eisenschuh
        p.ei('Body', (s * .148, .610, .098), (.098, .118, .045), ST, (-10, s * 30, -s * 6)); p.ei('Body', (s * .205, .615, -.02), (.045, .110, .105), ST, (0, 0, s * 12)); p.ei(L, (s * .205, .52, .040), (.105, .100, .098), ST, (0, 0, s * 8))
        p.ei(Kn, kn + V3(0, .005, .030), (.090, .092, .084), SH); p.kette(Kn, [(*(kn * .72 + fu * .28 + V3(0, 0, .010)), .086), (*(kn * .40 + fu * .60 + V3(0, 0, .004)), .084), (*(kn * .10 + fu * .90), .070)], ST, k=.012); p.kette(Kn, [(*(kn * .75 + fu * .25 + V3(0, 0, .085)), .014), (*(kn * .15 + fu * .85 + V3(0, 0, .076)), .012)], SH, k=.015)
        w.teil(dorn(kn + V3(0, .02, .095), kn + V3(s * .01, .070, .200), .030, '#3c4258', '#e8eefc', (0, -.06, 0), 7, 4, 'eisen'), Kn); w.teil(reif(kn * .82 + fu * .18 + V3(0, 0, .008), (0, 1, .14), .090, .024, .012, GOLD, 18), Kn, eigen=60); w.teil(reif(kn * .12 + fu * .88, (0, 1, .1), .070, .022, .012, KUPF, 16), Kn, klein=True)
        fx, fz = fu[0], fu[2]
        for i, (y, z, r_) in enumerate(((.105, -.02, .082), (.088, .055, .080), (.074, .115, .070), (.058, .170, .056), (.044, .222, .036))): p.ei(F, (fx + s * .004 * i, y * .92, fz + z), (r_ * 1.06, r_ * .86, r_ * .92), ST)
        p.quader(F, (fx + s * .006, .014, fz + .075), (.070, .014, .134), .012, NA, k=.004); w.teil(dorn((fx + s * .018, .046, fz + .235), (fx + s * .024, .060, fz + .315), .024, SH, '#ffffff', n=7, seg=3, stoff='eisen'), F)
        nieten(w, A, [((s * (.445 + .02 * np.cos(q)), 1.115 - .02 * abs(np.sin(q)), .150 * np.sin(q)), (s * np.cos(q), .3, np.sin(q))) for q in np.radians((-64, -30, 30, 64))]); nieten(w, 'Body', [((s * .195, 1.16 - .072 * i, .115 + .012 * i), (s * .7, .1, 1)) for i in range(4)]); nieten(w, Kn, [(kn + V3(q * .078, .0, .055), (q, 0, .7)) for q in (1, -1)])
    # Helm mit Gesichtsöffnung, Nasenband, Wangenklappen und Kamm
    p.ei('Head', (0, 1.505, -.012), (.210, .212, .222), ST, None, .02); p.kette('Head', [(0, 1.43, -.035, .196), (0, 1.335, -.050, .200)], ST, sy=.98, k=.02); p.ei('Head', (0, 1.395, .215), (.152, .128, .170), NA, None, .008, 1); p.ei('Head', (0, 1.25, .02), (.17, .15, .20), NA, None, .01, 1); p.kette('Head', [(-.195, 1.515, .080, .024), (-.11, 1.492, .190, .030), (0, 1.478, .222, .032), (.11, 1.492, .190, .030), (.195, 1.515, .080, .024)], SH, k=.008); p.kette('Head', [(0, 1.60, .188, .020), (0, 1.735, .05, .030), (0, 1.74, -.08, .030), (0, 1.62, -.215, .020)], SH, k=.012); p.kette('Head', [(0, 1.49, .225, .024), (0, 1.40, .238, .020), (0, 1.352, .230, .010)], SH, sx=.8, sy=.7, k=.008)
    for s in (1, -1):
        p.kette('Head', [(s * .180, 1.445, .085, .046), (s * .160, 1.345, .125, .042), (s * .098, 1.262, .165, .016)], ST, sy=.62, seite=(0, 0, 1), k=.01); w.teil(dorn((s * .185, 1.565, .010), (s * .425, 1.775, .075), .060, '#7a3818', '#ffdc9c', (s * .13, -.10, 0), 12, 9, 'knochen', .8), 'Head', eigen=84); w.teil(reif((s * .196, 1.572, .012), (s * 1, .55, .1), .062, .042, .014, GOLD, 16), 'Head', eigen=56); w.teil(reif((s * .285, 1.612, .025), (s * 1, .42, .2), .046, .016, .009, KUPF, 14), 'Head', klein=True)
        nieten(w, 'Head', [((s * x, y, z), (s * x, .1, z)) for x, y, z in ((.120, 1.522, .188), (.172, 1.535, .125), (.175, 1.40, .128), (.158, 1.32, .150), (.060, 1.512, .216))], .0105)
        w.teil(blatt3((s * .10, 1.560, .165), (s * .85, .52, -.30), (s * .3, .3, .9), .155, .052, '#7a4418', '#ffd884', 'lanze', 4, .20, .04, .06, 'metall'), 'Head')   # Schwingen am Helm
    a, q = stein((0, 1.565, .214), (0, .32, .95), (0, 1, 0), .034, .062, .028, LI2, GOLD); w.teil(a, 'Head', glut=LIG, rund=False); w.teil(q, 'Head', rund=False)
    # Schädel im Helm mit beweglichem Kiefer
    b.ei('Head', (0, 1.430, .045), (.140, .130, .135), KN); b.kette('Head', [(-.10, 1.385, .125, .026), (0, 1.352, .168, .030), (.10, 1.385, .125, .026)], KN); b.ei('Head', (0, 1.382, .195), (.017, .026, .03), '#1a1018', None, .006, 1); b.kette('Kiefer', [(-.105, 1.352, .060, .024), (-.078, 1.282, .125, .026), (0, 1.262, .166, .030), (.078, 1.282, .125, .026), (.105, 1.352, .060, .024)], KN, k=.012)
    for s in (1, -1): b.ei('Head', (s * .062, 1.432, .180), (.044, .038, .052), '#160c20', None, .010, 1); kristallauge(w, 'Head', (s * .062, 1.432, .155), .031, (s * .15, 0, 1), (1.20, .80), 14)
    for i in range(7): x = (i - 3) * .021; z = .188 - 6 * x * x; w.teil(dorn((x, 1.350, z), (x * 1.02, 1.318, z + .004), .0105, '#d8c49a', '#fff8e4', n=5, seg=2, stoff='knochen'), 'Head'); w.teil(dorn((x, 1.282, z - .008), (x * 1.0, 1.312, z - .002), .0095, '#d8c49a', '#fff8e4', n=5, seg=2, stoff='knochen'), 'Kiefer')
    # Federbusch
    for i in range(18):
        u = i / 17; q = V3((i % 3 - 1) * .018, 1.752 - .10 * max(0, u - .55), .075 - .24 * u); d = norm(V3((i % 3 - 1) * .16, 1.0 - .55 * u, -.38 - .55 * u)); w.teil(blatt3(q, d, V3(.0 + (i % 3 - 1) * .3, .5, 1), .205 + .13 * np.sin(np.pi * (.25 + .6 * u)), .060, '#36107a', ('#a868f4', '#d0a0ff', '#8a48e0')[i % 3], 'lanze', 6, .20, .42, .05, 'samt'), 'Busch1' if u < .35 else 'Busch2')
    # Umhang, Schurz, Gürtel
    t.kette(['Umhang1', 'Umhang2', 'Umhang3'], [(0, 1.16, -.195, .185), (0, .87, -.265, .220), (0, .56, -.315, .260), (0, .20, -.355, .285)], VI, sx=1.0, sy=.095, k=.05); [t.quader('Umhang3', (-.36 + .09 * i, .035, -.36), (.046, .046, .14), .004, VI, (0, 0, 45), .006, 1) for i in range(9)]; t.quader('Umhang3', (0, -.09, -.36), (.4, .13, .2), .01, VI, None, .01, 1)
    t.grob = lambda P, g: .016 * np.cos(P[:, 0] * 34 + 2.2 * np.sin(P[:, 1] * 4)) * maske(-P[:, 2], .12, .22) * maske(-P[:, 1], -1.15, -.75); t.kette(['Schurz1', 'Schurz2'], [(0, .735, .185, .078), (0, .51, .232, .085), (0, .335, .240, .080), (0, .235, .240, .012)], VI, sy=.20, k=.02); t.kette('Umhang1', [(-.23, 1.215, -.10, .045), (0, 1.225, -.190, .055), (.23, 1.215, -.10, .045)], VI, k=.03)
    def tuch(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 9, 5, 3); C = C * (1 + .16 * n[:, None]); r_ = maske(-z, .1, .2); C = misch(C, GOLD, .9 * r_ * maske(np.abs(y - .165), .012, .006)); C = misch(C, GOLD, .9 * r_ * maske(np.abs(np.abs(((x + .27) % .09) - .045) + np.abs(y - .215) * .8 - .024), .008, .003) * maske(y, .18, .19) * maske(y, .25, .24)); C = misch(C, '#7a40d8', .5 * maske(N[:, 1], .2, .8)); C = misch(C, '#1c0a3c', .75 * maske(y, .95, .20) * maske(-z, .1, .2)); v = maske(z, .1, .15); d = np.abs(x) / .036 + np.abs(y - .47) / .075; C = misch(C, GOLD, v * maske(np.abs(d - 1.15), .22, .10)); C = misch(C, LI2, v * maske(d, .62, .50)); return misch(C, GOLD, v * maske(np.abs(np.abs(x) - .062), .009, .004) * maske(y, .28, .32))
    t.malen.append(tuch); w.teil(reif((0, .728, .002), (0, 1, 0), .232, .056, .016, '#6a3a22', 26, .86, 'leder', False), 'Body'); a, q = stein((0, .728, .208), (0, 0, 1), (0, 1, 0), .046, .050, .024, LI, GOLD); w.teil(a, 'Body', glut=LIG, rund=False); w.teil(q, 'Body', rund=False)
    for s in (1, -1): w.teil(quader(.075, .080, .045, 'leder', .012, 1, '#8a5030').r(0, s * 55, 0).t(s * .200, .690, .115), 'Body'); w.teil(kugelteil((s * .220, .690, .140), .010, GOLD, 6, 'metall'), 'Body')
    a, q = stein((0, 1.085, .206), (0, .05, 1), (0, 1, 0), .050, .078, .036, LI2, GOLD); w.teil(a, 'Body', glut=LIG, rund=False); w.teil(q, 'Body', rund=False); w.teil(reif((0, 1.268, 0), (0, 1, 0), .146, .022, .013, GOLD, 26, .92), 'Body')
    [w.teil(rohr(spline([(s * .055, 1.10, .205), (s * .13, 1.135, .185), (s * .21, 1.20, .105)], 4), .009, 7, 'metall', GOLD), 'Body') for s in (1, -1)]
    def blech(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 7, 9, 4); m = S3.nz(P, 26, 4, 2); C = C * (1 + .20 * n[:, None]); C = misch(C, '#b8c4e4', .55 * maske(N[:, 1] + .35 * n, .55, 1.05)); C = misch(C, '#1c1e30', .55 * maske(-N[:, 1] + .3 * n, .35, .95)); C = misch(C, '#7a4630', .50 * maske(n + .5 * m, .55, .95) * maske(-N[:, 1], -.4, .3)); return misch(C, '#e8f0ff', .7 * maske(np.abs(np.sin(x * 60 + y * 46 + 7 * n)), .045, .0) * maske(m, .15, .5))   # Rost in den Tiefen, Kratzer
    p.malen.append(blech); b.malen.append(lambda P, C, N, g: misch(misch(C, '#8a6a4a', .6 * maske(S3.nz(P, 14, 3, 3), .05, .6)), '#1a0e22', maske(np.linalg.norm((np.c_[np.abs(P[:, 0]), P[:, 1], P[:, 2]] - [.062, 1.432, .150]) * [1, 1.1, .8], axis=1), .056, .038)))
    # Schwert in der rechten Hand
    h0 = V3(-.521, .812, .311); r_ = norm(V3(-.36, .92, .13)); Q = basis(r_, (-.75, -.3, .6)); m = lambda x: x.mat(Q).t(*h0); Y = [.085, .13, .30, .55, .80, .93, 1.03]; w.teil(m(klinge(Y, [.030, .046, .043, .046, .040, .028, .001], .0125)), 'Weapon', rund=False)
    for z in (1, -1):
        for i, y in enumerate((.20, .36, .52, .68)): w.teil(m(stein((0, y, .0085 * z), (0, 0, z), (0, 1, 0), .010, .030, .010, LI2)[0]), 'Weapon', glut=LIG, rund=False)
        a, q = stein((0, .062, .022 * z), (0, 0, z), (0, 1, 0), .024, .034, .016, LI2, GOLD); w.teil(m(a), 'Weapon', glut=LIG, rund=False); w.teil(m(q), 'Weapon', rund=False)
    w.teil(m(rohr(spline([(-.150, .125, 0), (-.118, .078, 0), (-.050, .058, 0), (0, .062, 0), (.050, .058, 0), (.118, .078, 0), (.150, .125, 0)], 4), lambda u: .013 + .012 * np.exp(-((u - .5) / .16) ** 2) + .004 * np.cos(u * TAU * 3), 10, 'metall', GOLD)), 'Weapon'); [w.teil(m(kugelteil((x, .130, 0), .020, GOLD, 9, 'metall')), 'Weapon') for x in (-.152, .152)]
    w.teil(m(rohr([(0, -.115, 0), (0, -.03, 0), (0, .05, 0)], .0165, 10, 'leder', '#4a2238')), 'Weapon'); [w.teil(m(reif((0, y, 0), (0, 1, 0), .0165, .008, .004, GOLD, 10)), 'Weapon', klein=True) for y in (-.095, -.06, .045)]; w.teil(m(zacke((0, -.105, 0), (0, -.185, 0), .024, 6, LI, LI2)), 'Weapon', glut=LIG, rund=False); w.teil(m(reif((0, -.118, 0), (0, 1, 0), .022, .020, .008, GOLD, 12)), 'Weapon', klein=True)
    # Schild am linken Arm
    n = norm(V3(.46, .03, .88)); c = V3(.575, .790, .395); Q2 = np.stack([norm(np.cross([0, 1, 0], n)), norm(np.cross(n, norm(np.cross([0, 1, 0], n)))), n], 1); m2 = lambda x: x.mat(Q2).t(*c); br = lambda v: np.where(v > .62, .262 + .018 * np.sin((v - .62) / .38 * np.pi), .262 * np.clip(v / .62, 0, 1) ** .62); hh = lambda u, v: -.40 + .76 * v + .05 * (1 - np.abs(u) ** 1.4) * maske(v, .8, 1.0); zz = lambda x, y: .070 * (1 - (x / .28) ** 2) + .018 * np.exp(-(x / .03) ** 2)
    def flach(u, v): u = u * 2 - 1; x = u * np.maximum(br(v), .004); y = hh(u, v); return np.stack([x, y, zz(x, y)], -1)
    def feld(P, N, C):
        q = (P - c) @ Q2; x, y = q[:, 0], q[:, 1]; n_ = S3.nz(P, 8, 5, 3); C = lin('#33284e') * (1 + .25 * n_[:, None]) * C / np.maximum(C.mean(), .2); C = misch(C, '#5a2ea0', .85 * maske(x * np.sign(y - .04), .0, .012)); C = misch(C, '#241a38', .7 * maske(np.abs(x), .016, .008)); C = misch(C, '#241a38', .7 * maske(np.abs(y - .04), .016, .008)); r0 = np.abs(np.abs(x) - .86 * br(np.clip((y + .40) / .78, 0, 1))); C = misch(C, GOLD, maske(r0, .007, .003) * maske(y, -.36, -.30)); C = misch(C, GOLD, maske(np.abs(y - .315), .006, .003) * maske(np.abs(x), .23, .22)); return misch(C, '#b8a8e8', .6 * maske(np.abs(np.sin(x * 50 + y * 90 + 9 * n_)), .05, 0) * maske(n_, .0, .4))
    w.teil(m2(flaeche(flach, 14 / S.q, 18 / S.q, 'metall', '#ffffff', dick=.022)), 'Schild', feld, eigen=190); v = np.linspace(1, .02, 12); rand = [(u, 1.0) for u in np.linspace(-1, 1, 11)] + [(1.0, x) for x in v[1:]] + [(0, 0)] + [(-1.0, x) for x in v[::-1][:-1]]; R = [flach(np.array((u + 1) / 2), np.array(x)) for u, x in rand]; w.teil(m2(rohr(np.array(R + [R[0]]), .0175, 8, 'metall', KUPF, geschlossen=True)), 'Schild', eigen=230)
    for i in range(2, len(R), 3): w.teil(m2(kugelteil(R[i] * [.90, .92, 1] + [0, 0, .012], (.012, .012, .008), GOLD, 7, 'metall')), 'Schild', klein=True)
    a, q = stein((0, .04, .098), (0, 0, 1), (0, 1, 0), .078, .135, .050, LI2, GOLD, .24); w.teil(m2(a), 'Schild', glut=LIG, rund=False); w.teil(m2(q), 'Schild', rund=False)
    for x, y, dx, dy in ((0, .20, 0, 1), (0, -.12, 0, -1), (.10, .04, 1, 0), (-.10, .04, -1, 0)): w.teil(m2(blatt3((x, y, zz(x, y) + .012), (dx, dy, -.10), (0, 0, 1), .125, .046, KUPF, '#ffe09a', 'lanze', 4, .22, .06, .08, 'metall')), 'Schild')
    w.teil(m2(quader(.15, .040, .020, 'leder', .006, 0, '#6a3a22').t(0, .02, .020)), 'Schild'); w.fokus((0, 1.42, .14), .24, 1.5); ritter_bewegung(w); return w


# ------------------------------------------------------------------ Laternengeist (schleudert ein Irrlicht: Ausholen 0,75 s → Wurf bei 0,90 s)
def laternengeist_bewegung(w):
    w.boden = [('Death', .8)]; H = .07; A = lambda a, y, z, e=0, s=0: {f'Arm{s}' if s else 'Arm1': (a, y * (s or 1), z * (s or 1)), f'Elbow{s}' if s else 'Elbow1': (e, 0, 0)}; B = lambda a, y, z, e=0: {**A(a, y, z, e, 1), **A(a, y, z, e, -1)}; N0 = {'Root.pos': (0, H, 0), 'Root': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), **B(0, 0, 0), 'Hand1': (0, 0, 0), 'Hand-1': (0, 0, 0), 'Flamme.scl': (1, 1, 1)}
    flak = lambda n: w.dehn(n, 'Flamme', lambda p: (1 + .10 * sin(p * TAU * 9), 1 + .16 * sin(p * TAU * 7 + 1) + .08 * sin(p * TAU * 13), 1 + .10 * sin(p * TAU * 9)))
    leer(w, 'Idle', 2.8); w.schieb('Idle', 'Root', lambda p: (.025 * sin(p * TAU), H + .035 * sin(p * TAU * 2), 0)); w.dazu('Idle', 'Body', lambda p: (3 * sin(p * TAU * 2 + 1), 4 * sin(p * TAU), 2.5 * sin(p * TAU + .6))); w.dazu('Idle', 'Head', lambda p: (4 * sin(p * TAU * 2), 14 * sin(p * TAU + .4), 6 * sin(p * TAU + 1.2))); flak('Idle')
    for s in (1, -1): w.dazu('Idle', f'Arm{s}', lambda p, s=s: (5 * sin(p * TAU * 2 + s * .6), 0, s * 4 * sin(p * TAU * 2 + .8))); w.dazu('Idle', f'Elbow{s}', lambda p, s=s: (-4 + 5 * sin(p * TAU * 2 + 1.4 + s), 0, 0)); w.dazu('Idle', f'Hand{s}', lambda p, s=s: (8 * sin(p * TAU * 3 + s), 0, s * 5 * sin(p * TAU * 2)))
    leer(w, 'Move', .82); w.schieb('Move', 'Root', lambda p: (0, H + .05 + .03 * sin(p * TAU), 0)); w.dazu('Move', 'Root', lambda p: (13, 0, 4 * sin(p * TAU))); w.dazu('Move', 'Head', lambda p: (-9 + 2 * sin(p * TAU), 3 * sin(p * TAU), -3 * sin(p * TAU))); w.dazu('Move', 'Rock1', lambda p: (22 + 5 * sin(p * TAU - 1), 0, 0)); [w.dazu('Move', f'Arm{s}', lambda p, s=s: (-8 + 7 * sin(p * TAU + s), 0, s * (8 + 5 * sin(p * TAU + .4)))) for s in (1, -1)]; flak('Move')
    # Laterne heben, die Flamme schwillt an, dann schleudern
    posen(w, 'Attack', 1.45, [(0, N0), (.40, {'Root.pos': (0, H + .06, -.08), 'Body': (-8, -20, 0), 'Head': (4, 18, 0), **A(-46, -6, 24, -22, -1), **A(-30, 14, -6, -30, 1), 'Flamme.scl': (1.25, 1.3, 1.25)}), (.78, {'Root.pos': (0, H + .12, -.14), 'Root': (-9, 0, 0), 'Body': (-14, -30, 0), 'Head': (8, 28, 0), **A(-76, -8, 34, -34, -1), **A(-52, 10, -10, -40, 1), 'Hand1': (-30, 0, 0), 'Flamme.scl': (1.6, 1.85, 1.6)}),
        (.91, {'Root.pos': (0, H + .02, .16), 'Root': (12, 0, 0), 'Body': (18, 22, 0), 'Head': (-14, -18, 0), **A(-34, -28, 6, 14, -1), **A(20, 0, 34, -20, 1), 'Flamme.scl': (.45, .5, .45)}), (1.06, {'Root.pos': (0, H, .18), 'Root': (13, 0, 0), 'Body': (22, 30, 0), 'Head': (-16, -24, 0), **A(-18, -30, 2, 10, -1), 'Flamme.scl': (.6, .6, .6)}), (1.45, N0)])
    # Beide Hände formen das Irrlicht vor der Brust und stoßen es fort
    posen(w, 'Attack2', 1.45, [(0, N0), (.36, {'Root.pos': (0, H - .02, -.04), 'Body': (10, 0, 0), 'Head': (14, 0, 0), **B(-26, -26, -6, -14), 'Hand1': (-20, 0, 0), 'Hand-1': (-20, 0, 0)}), (.78, {'Root.pos': (0, H + .10, -.14), 'Root': (-10, 0, 0), 'Body': (-8, 0, 0), 'Head': (-6, 0, 0), **B(-48, -34, -10, -46), 'Hand1': (-46, 0, 0), 'Hand-1': (-46, 0, 0), 'Flamme.scl': (1.4, 1.6, 1.4)}), (.91, {'Root.pos': (0, H + .02, .16), 'Root': (10, 0, 0), 'Body': (10, 0, 0), 'Head': (-12, 0, 0), **B(-62, -12, 8, 34), 'Hand1': (-70, 0, 0), 'Hand-1': (-70, 0, 0), 'Flamme.scl': (.6, .6, .6)}), (1.08, {'Root.pos': (0, H, .17), **B(-52, 6, 22, 26)}), (1.45, N0)])
    posen(w, 'Hit', .42, [(0, N0), (.09, {'Root.pos': (0, H + .03, -.12), 'Root': (-16, 12, 6), 'Head': (-20, -16, 12), **B(-34, 0, 36, -20), 'Flamme.scl': (.5, .4, .5)}), (.42, N0)])
    # Vergeht: bäumt sich auf, dreht sich ein und sinkt als leeres Tuch zusammen
    posen(w, 'Death', 1.7, [(0, N0), (.16, {'Root.pos': (0, H + .14, -.12), 'Root': (-18, 0, 0), 'Head': (-28, 0, 10), **B(-70, 0, 56, -30), 'Flamme.scl': (1.7, 1.9, 1.7)}), (.55, {'Root.pos': (0, H + .22, -.08), 'Root': (0, 130, 0), 'Head': (10, 0, -8), **B(-140, 0, 26, -20), 'Flamme.scl': (.8, .9, .8)}), (.95, {'Root.pos': (0, H - .14, 0), 'Root': (10, 300, 4), 'Body': (16, 0, 0), 'Head': (34, 0, 8), **B(-30, 0, 14, -10), 'Body.scl': (1, 1, 1), 'Rock1': (-30, 0, 0), 'Rock2': (-70, 0, 0), 'Flamme.scl': (.4, .4, .4)}), (1.30, {'Root.pos': (0, -.46, .02), 'Root': (20, 350, 8), 'Body': (44, 0, 6), 'Head': (40, 10, 12), **B(-20, 0, 50, -12), 'Body.scl': (1.10, .62, 1.10), 'Rock1': (-60, 0, 0), 'Rock2': (-110, 0, 0), 'Flamme.scl': (.12, .12, .12)}), (1.7, {'Root.pos': (0, -.52, .04), 'Root': (22, 356, 8), 'Body': (54, 0, 8), 'Head': (30, 16, 16), **B(-10, 0, 66, -8), 'Body.scl': (1.18, .46, 1.18), 'Rock1': (-64, 0, 0), 'Rock2': (-120, 0, 0), 'Flamme.scl': (.05, .05, .05)})])
    posen(w, 'Aufstehen', 1.95, [(0, {**N0, 'Root.pos': (0, -1.95, 0), 'Root': (0, -200, 0), **B(-160, 0, 8, -20), 'Head': (20, 0, 0)}), (.80, {'Root.pos': (0, -.75, 0), 'Root': (0, -90, 6), **B(-150, 0, 20, -20)}), (1.35, {'Root.pos': (0, H + .20, 0), 'Root': (-8, 0, 0), **B(-60, 0, 60, -30), 'Head': (-20, 0, 0), 'Flamme.scl': (1.5, 1.7, 1.5)}), (1.95, N0)])


def laterne(w, kn, o, k=1.0, c='#8affd0', glut='#58ffc0', flamme=None):
    """Grubenlaterne, hängt am Punkt o: Bügel, Haube mit Zugloch, Glas zwischen Stäben, Sockel."""
    o = a3(o); m = lambda x: x.s_(k).t(*o); EI = '#5a4a44'
    fest(w, kn, m(rohr([(np.cos(a) * .085, -.12 + np.sin(a) * .105, 0) for a in np.linspace(0, np.pi, 9)], .0085, 7, 'metall', GOLD)), m(dreh([(0, -.105), (.018, -.108), (.022, -.125), (.050, -.135), (.052, -.150), (.034, -.156), (.060, -.180), (.118, -.205), (.122, -.222), (.09, -.226), (0, -.226)][::-1], 14, 'eisen', EI, hart=30)), m(dreh([(0, -.425), (.105, -.425), (.122, -.412), (.122, -.396), (.100, -.382), (.090, -.366), (0, -.366)], 14, 'eisen', EI, hart=30)))
    w.teil(m(reif((0, -.216, 0), (0, 1, 0), .118, .018, .008, GOLD, 16)), kn); w.teil(m(reif((0, -.404, 0), (0, 1, 0), .118, .018, .008, GOLD, 16)), kn); w.teil(m(reif((0, -.143, 0), (0, 1, 0), .048, .012, .006, GOLD, 12)), kn, klein=True)
    for i in range(6): a = TAU * i / 6; q = V3(np.cos(a) * .102, 0, np.sin(a) * .102); w.teil(m(rohr([q + [0, -.224, 0], q * 1.06 + [0, -.30, 0], q + [0, -.384, 0]], .0085, 6, 'metall', GOLD)), kn); w.teil(m(kugelteil(q * 1.12 + [0, -.404, 0], .0095, KUPF, 6, 'metall')), kn, klein=True)
    w.teil(m(dreh([(.050, -.372), (.082, -.350), (.090, -.30), (.080, -.245), (.050, -.226)], 14, 'weiss', c)), kn, glut=lambda P, N, C: C * 0 + lin(glut) * (.42 + .5 * maske(np.abs((P[:, 1] - o[1]) / k + .30), .08, .0))[:, None])
    w.teil(m(dreh([(0, -.375), (.046, -.352), (.054, -.325), (.030, -.27), (0, -.205)], 10, 'weiss', '#f4fff4').t(0, 0, 0).s_(1.9, 1.0, 1.9)), flamme or kn, glut='#e8fff0')


@wesen('LanternWraith', 'Laternengeist')
def laternengeist():
    w = Wesen('LanternWraith', 'Laternengeist', f'{ALT}/LanternWraith.json', 1.85, (15500, 4000), 1024, 2, .022); MA, VI, HE, GE = '#2a1d44', '#4a2688', '#7a4cc8', '#4fe0c0'
    for s in (1, -1): w.knochen(f'Elbow{s}', f'Arm{s}', (s * .400, .870, .120)); w.knochen(f'Hand{s}', f'Elbow{s}', (s * .500, .845, .340))
    w.knochen('Rock1', 'Body', (0, .56, 0), (75, 6, .8)); w.knochen('Rock2', 'Rock1', (0, .30, -.01), (55, 5, .8)); w.knochen('Zipfel1', 'Head', (0, 1.60, -.11), (110, 7, .8)); w.knochen('Zipfel2', 'Zipfel1', (.015, 1.73, -.215), (70, 5, 1.0)); w.knochen('Laterne', 'Hand-1', (-.500, .800, .385), (55, 2.6, 4.0)); w.knochen('Flamme', 'Laterne', (-.500, .455, .385)); w.knochen('Kette', 'Body', (.17, .70, .20), (60, 3, 3.0)); w.spitze = {'Rock2': V3(0, -.28, 0), 'Zipfel2': V3(.03, .02, -.17), 'Laterne': V3(0, -.32, 0), 'Kette': V3(0, -.22, .02)}
    m = w.g('mantel', 'stoff', anteil=1.5, vox=.0125, k=.03); h = w.g('kapuze', 'stoff', anteil=1.0, vox=.0125, k=.03); g = w.g('geist', 'glatt', anteil=.8, vox=.011, k=.018); w.haut = 'mantel'
    m.kette(['Body', 'Body', 'Rock1', 'Rock2'], [(0, 1.02, 0, .185), (0, .78, 0, .195), (0, .54, 0, .235), (0, .30, 0, .270), (0, .12, -.01, .295)], MA, sy=.88, k=.05); m.kette(['Rock1', 'Rock2'], [(0, .50, 0, .150), (0, .28, 0, .225), (0, -.12, 0, .300)], MA, sy=.86, k=.02, op=1); m.quader('Rock2', (0, -.13, 0), (.5, .15, .5), .01, MA, None, .01, 1)
    for i in range(14): a = TAU * i / 14; hh = .055 + .05 * ((i * 5) % 7) / 7; m.quader('Rock2', (np.sin(a) * .29, .02, np.cos(a) * .255), (.036, hh, .10), .004, MA, (0, np.degrees(a), 0), .012, 1)
    m.ei('Body', (0, 1.055, -.005), (.300, .120, .205), VI, None, .05)
    def falten(P, g): a = np.arctan2(P[:, 0], P[:, 2] * 1.1); q = maske(-P[:, 1], -.95, -.45) * maske(np.hypot(P[:, 0], P[:, 2]), .12, .17); return .020 * q * np.cos(a * 9 + 1.3 * np.sin(P[:, 1] * 6)) + .008 * q * np.cos(a * 17 + 2)
    m.grob = falten
    for s in (1, -1):
        A, E, Hd = f'Arm{s}', f'Elbow{s}', f'Hand{s}'; hd = w.P[Hd]; m.kette([A, E], [(s * .235, 1.050, 0, .105), (s * .395, .885, .110, .102), (s * .480, .825, .300, .135)], VI, sy=1.0, k=.03); m.ei(E, (s * .480, .730, .285), (.080, .110, .075), VI, (-20, 0, 0), .05); m.kette(E, [(s * .435, .855, .190, .052), (s * .500, .820, .395, .118)], MA, k=.012, op=1)
        for i, (dx, l) in enumerate(((-.06, .17), (0, .24), (.06, .19))): m.kette(E, [(s * .480 + dx, .730, .305 - .02 * i, .042), (s * .490 + dx * 1.3, .700 - l, .290, .005)], VI, sy=.35, k=.02)   # zerfranste Ärmel
        g.kette([E, Hd], [(s * .430, .865, .180, .036), (s * .488, .845, .315, .036), (s * .500, .840, .370, .042)], GE); griff = s < 0
        for i in range(4):
            if griff: y = .030 - .022 * i; p0 = hd + V3(s * .030 - s * .020 * i, .010, .060); g.kette(Hd, [(*(p0 + V3(0, 0, -.02)), .017), (*(p0 + V3(0, -.012, .030)), .015), (*(p0 + V3(0, -.055, .020)), .011)], GE, k=.008)
            else: f = (i - 1.5) / 1.5; b = V3(s * .500 + f * .036, .848 - .010 * abs(f), .400); q = b + V3(f * .035 + s * .01, .030, .055); e = q + V3(f * .02, -.002 - .02 * abs(f), .055); g.kette(Hd, [(*b, .017), (*q, .014), (*e, .010)], GE, k=.008); w.teil(dorn(e - V3(0, 0, .005), e + V3(f * .008, -.022, .048), .0095, '#8affe0', '#f4fffc', (0, .1, 0), 6, 3, 'weiss'), Hd, glut='#50e8c0')
        g.kette(Hd, [(*(hd + V3(-s * .034, .004, .040)), .016), (*(hd + V3(-s * .060, .020, .078)), .012)], GE, k=.008); w.teil(reif((s * .462, .855, .240), norm(V3(s * .4, -.15, 1)), .050, .030, .009, GOLD, 14), E); a, b = stein((s * .468, .908, .248), (0, 1, .15), (0, 0, 1), .014, .020, .010, AQ, GOLD); w.teil(a, E, glut=AQG, rund=False, klein=True); w.teil(b, E, rund=False, klein=True)
    # Kapuze mit hängendem Zipfel, dunkle Öffnung, Geistergesicht
    h.ei('Head', (0, 1.365, -.030), (.238, .262, .242), MA); h.kette('Head', [(0, 1.18, -.02, .205), (0, 1.09, -.01, .235)], MA, sy=.86); h.kette(['Head', 'Zipfel1', 'Zipfel2'], [(0, 1.53, -.060, .150), (.005, 1.655, -.140, .098), (.020, 1.765, -.235, .058), (.055, 1.790, -.330, .010)], MA, k=.05); ra = [(np.sin(a) * (.196 - .030 * max(0, -np.cos(a))), 1.372 + np.cos(a) * (.212 if np.cos(a) > 0 else .205), .166 + .012 * np.cos(a)) for a in np.linspace(-2.62, 2.62, 25)]; h.kopfstueck = (3400, 760); h.kette('Head', [(x * .97, 1.36 + (y - 1.36) * .97, z - .050, .046) for x, y, z in ra], MA, k=.03); h.kette('Head', [(*q, .030 + .010 * max(0, (q[1] - 1.40) / .18)) for q in ra], VI, k=.014)
    h.ei('Head', (0, 1.345, .190), (.160, .215, .215), MA, None, .015, 1); h.ei('Head', (0, 1.33, .02), (.178, .205, .185), MA, None, .01, 1)
    h.grob = lambda P, g: .010 * np.cos(np.arctan2(P[:, 0], P[:, 1] - 1.30) * 11) * maske(-P[:, 2], -.02, .12) + .008 * np.cos(P[:, 1] * 46 + P[:, 0] * 8) * maske(-P[:, 2], .06, .16)
    # Gesicht des alten Laternenwächters: hohle Wangen, buschige Brauen, Irrlicht-Augen und ein langer Bart aus Geisterlicht
    from figur import bart
    def greis(q, C, N):
        x, y, z = q.T; a = np.abs(x); n = S3.nz(q, 24, 7, 3); C = misch(C, '#0b3a44', .80 * maske(np.hypot((a - .092) / 1.2, y - .006), .092, .044) * maske(z, .06, .12)); C = misch(C, '#0f4650', .60 * maske(np.hypot((a - .150) / .7, (y + .075) / 1.5), .048, .012)); f = np.minimum(np.abs(y - .128 - .010 * np.cos(a * 30)), np.abs(y - .158 - .012 * np.cos(a * 26 + .5))); C = misch(C, '#135058', .62 * maske(f, .0052, .0018) * maske(a, .115, .085)); k_ = np.abs(a - .058 - .35 * np.clip(-.028 - y, 0, 1) ** 1.05); C = misch(C, '#0f4650', .70 * maske(k_, .0065, .0020) * maske(y, -.110, -.085) * maske(y, -.030, -.045) * maske(z, .08, .12)); r_ = np.min([np.hypot(a - .128 - .022 * np.cos(i), (y - .030 * i + .035) * 1.0) for i in range(-1, 2)], 0); return misch(misch(C, '#0f4650', .30 * maske(r_, .006, .002)), '#7fe8d4', .35 * maske(n + 2.5 * (y - .14), .2, .8))
    ge = mimik.kopf(w, '#2f9c90', .62, mitte=(0, .436, .066), breit=.90, kinn=.84, kinnh=-.006, nase='kobold', nr=.98, ohr=0, iris='#20d8c0', auge=1.0, mund=-.010, mb=.95, braue='#e4fff8', bd=1.75, bw=-14, bh=.004, wange='#2a9a90', wk=.25, lippe='#1f7a78', schatten='#06262e', lidc='#1d6e6a', offen=.80, hals=0, leucht=1.5, muster=greis, aug=dict(weiss='#0a3a48', pup=.15, rand='#02141a')); ge.fest = 6200; ge.glut = lambda P, C, N, g: C * [.10, .30, .24] * .9
    g.kette(['Head', 'Head', 'Body'], [(0, 1.262, .020, .056), (0, 1.170, .010, .060), (0, 1.06, 0, .070)], '#2a8c84', k=.02)
    b_ = bart(w, '#c8fff0', .34, .98, .42, n=15, c2='#5fd8c0'); b_.glut = lambda P, C, N, g: C * [.12, .55, .42] * (.16 + .60 * maske(P[:, 1], 1.22, 1.08))[:, None]; b_.malen.append(lambda P, C, N, g: misch(C, '#38c8b0', .55 * maske(P[:, 1], 1.16, 1.07)))
    hr = mimik.straehnen(w, [('Head', [w.H(s * (.190 - .012 * i), .080 - .055 * i, .045 - .012 * i, .020), w.H(s * (.225 - .004 * i), -.050 - .05 * i, .070 - .02 * i, .026), w.H(s * (.215 + .010 * i), -.200 - .05 * i, .085 - .02 * i, .020), w.H(s * (.240 + .012 * i), -.330 - .04 * i, .100 - .02 * i, .002)]) for s in (1, -1) for i in range(4)], ('#c8fff0', '#8ceed8', '#e4fff8'), 'schlaefen', n=14, m=7, welle=.25); hr.glut = lambda P, C, N, g: C * [.06, .24, .19]
    def gmal(P, C, N, g): n = S3.nz(P, 11, 3, 3); u = maske(P[:, 1], .62, .05); C = misch(C, '#bffff0', .35 * maske(n, .1, .6)); return misch(C, '#e8fff8', .5 * u * maske(n, -.2, .5))
    def gglut(P, C, N, g): k = maske(P[:, 1], 1.12, 1.18); s = maske(P[:, 1], .62, .30); n = S3.nz(P, 9, 7, 3); return lin('#2ce0b4') * (.30 + .16 * n + .30 * s)[:, None] * (1 - .86 * k)[:, None]
    g.malen.append(gmal); g.glut = gglut
    g.kette(['Rock1', 'Rock1', 'Rock2'], [(0, .62, 0, .120), (.02, .40, .01, .125), (-.03, .20, -.01, .085), (.03, .03, .01, .012)], GE, k=.03); [g.kette('Rock2', [(np.cos(a) * .07, .34, np.sin(a) * .07, .05), (np.cos(a + .5) * .13, .17, np.sin(a + .5) * .12, .032), (np.cos(a + .9) * .10, .015 + .02 * i, np.sin(a + .9) * .10, .005)], GE, k=.03) for i, a in enumerate((.3, 2.4, 4.5))]
    def saum(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 7, 5, 3); C = C * (1 + .20 * n[:, None]); C = misch(C, HE, .30 * maske(N[:, 1] + .3 * n, .3, 1.0)); C = misch(C, '#0c0818', .55 * maske(y + .05 * n, .50, .12)); C = misch(C, '#2ab898', .50 * maske(y + .06 * n, .16, .06)); return misch(C, GOLD, maske(np.abs(np.abs(x) - .018 - .05 * maske(-y, -.95, -.2)), .008, .004) * maske(z, .10, .14) * maske(y, .30, .36) * maske(y, .98, .95))
    m.malen.append(saum); h.malen.append(lambda P, C, N, g: misch(misch(C * (1 + .20 * S3.nz(P, 7, 5, 3)[:, None]), HE, .25 * maske(N[:, 1], .3, 1.0)), '#050309', maske(P[:, 2], .16, .10) * maske(np.linalg.norm((P - [0, 1.34, .03]) * [1, .87, 1], axis=1), .225, .205)))
    # Tuchfetzen, Pelerine, Schmuck
    r = S.rng
    for j, (y, R, l, n_, kn, c0, c1) in enumerate(((.86, .175, .38, 9, 'Body', MA, VI), (.60, .215, .42, 11, 'Rock1', '#1c1230', '#3c2070'), (.38, .245, .36, 11, 'Rock2', VI, '#2c8a88'))):
        for i in range(n_):
            a = TAU * (i + .5 * (j % 2)) / n_; d = V3(np.sin(a), 0, np.cos(a) * .88)
            if j == 0 and abs(np.sin(a)) < .35 and d[2] > 0: continue
            w.teil(blatt3(V3(0, y, 0) + d * R * 1.12, d * .30 + V3(r.uniform(-.1, .1), -1, 0), d + V3(0, .3, 0), l * r.uniform(.8, 1.15), .125, c0, c1, 'lanze', 6, .22, -.10, .04, 'samt', zick=.10), kn)
    for i in range(13): a = np.radians(-150 + 300 * i / 12); d = V3(np.sin(a), 0, np.cos(a) * .72); w.teil(blatt3(V3(0, 1.120, -.005) + d * V3(.215, 0, .205), d * .62 + V3(0, -.75, 0), d + V3(0, .7, 0), .185, .110, VI, HE, 'spitz', 5, .22, .10, .04, 'samt'), 'Body')
    for s in (1, -1): [w.teil(kugelteil((s * (.05 + .045 * i), 1.075 + .012 * i - .02 * np.sin(i), .205 - .012 * i * i * .5), .015, GOLD, 7, 'metall'), 'Body', klein=i > 1) for i in range(4)]; w.teil(blatt3((s * .035, 1.600, .200), (s * .92, .10, -.35), (s * .1, .4, .9), .150, .040, '#7a4418', '#ffd884', 'lanze', 5, .2, .20, .06, 'metall'), 'Head')
    a, b = stein((0, 1.080, .215), (0, .10, 1), (0, 1, 0), .046, .074, .032, AQ, GOLD); w.teil(a, 'Body', glut=AQG, rund=False); w.teil(b, 'Body', rund=False); a, b = stein((0, 1.612, .218), (0, .30, .95), (0, 1, 0), .032, .060, .026, AQ, GOLD); w.teil(a, 'Head', glut=AQG, rund=False); w.teil(b, 'Head', rund=False)
    w.teil(rohr([(np.sin(a) * .222, .70 + .018 * np.cos(a * 2), np.cos(a) * .200) for a in np.linspace(0, TAU, 21)], .0165, 7, 'seil', '#c89050', geschlossen=True), 'Body')
    for i in range(5): w.teil(rohr([(np.cos(t) * .014, np.sin(t) * .023, 0) for t in np.linspace(0, TAU, 9)], .0055, 5, 'metall', GOLD, geschlossen=True).r(0, 90 * (i % 2), 0).t(.170, .672 - .036 * i, .212), 'Kette', klein=True)
    for q in (-18, 14): w.teil((rohr([(np.cos(t) * .022, np.sin(t) * .022, 0) for t in np.linspace(0, TAU, 9)], .0065, 5, 'metall', KUPF, geschlossen=True) + rohr([(0, -.022, 0), (0, -.110, 0)], .0065, 5, 'metall', KUPF) + quader(.026, .010, .007, 'metall', .001, 0, KUPF).t(.014, -.100, 0) + quader(.020, .010, .007, 'metall', .001, 0, KUPF).t(.012, -.080, 0)).r(0, q * 2, q).t(.170, .500, .214), 'Kette')
    laterne(w, 'Laterne', (-.500, .838, .385), .98, flamme='Flamme'); w.teil(rohr([(-.500 + np.cos(t) * .026, .826 + np.sin(t) * .030, .385) for t in np.linspace(0, TAU, 11)], .007, 6, 'metall', GOLD, geschlossen=True), 'Hand-1')
    w.fokus((0, 1.34, .12), .26, 2.2); laternengeist_bewegung(w); return mimik.mimik(w, 66, 15)


# ------------------------------------------------------------------ Amethystskorpion (Stachel: Ausholen 0,45 s → Treffer bei 0,54 s)
def skorpion_bewegung(w):
    w.boden = [('Death', .5), ('Attack', 2)]; B = {(i, s): f'Knie{i}' + ('R' if s > 0 else 'L') for i in range(4) for s in (1, -1)}
    Tl = lambda a, b, c, d, e=0: {'Tail0': (a, 0, 0), 'Tail1': (b, 0, 0), 'Tail2': (c, 0, 0), 'Tail3': (d, 0, 0), 'Stachel': (e, 0, 0)}; kl = lambda y, z, f: {'Claw1': (0, -y, 0), 'Claw-1': (0, y, 0), 'Schere1': (z, 0, 0), 'Schere-1': (z, 0, 0), 'Finger1': (0, f, 0), 'Finger-1': (0, -f, 0)}
    leer(w, 'Idle', 2.8); w.dehn('Idle', 'Body', lambda p: (1 + .015 * sin(p * TAU * 2), 1 + .025 * sin(p * TAU * 2), 1 + .010 * sin(p * TAU * 2))); w.schieb('Idle', 'Body', lambda p: (.008 * sin(p * TAU), .008 * sin(p * TAU * 2), 0)); w.dazu('Idle', 'Head', lambda p: (3 * sin(p * TAU * 2), 7 * sin(p * TAU), 0))
    for i in range(4): w.dazu('Idle', f'Tail{i}', lambda p, i=i: (3 * sin(p * TAU * 2 - .5 * i), 0, 4.5 * sin(p * TAU - .55 * i)))
    w.dazu('Idle', 'Stachel', lambda p: (6 * sin(p * TAU * 2 - 2), 0, 0))
    for s in (1, -1): w.dazu('Idle', f'Claw{s}', lambda p, s=s: (3 * sin(p * TAU * 2 + s), s * 4 * sin(p * TAU + s), 0)); w.dazu('Idle', f'Finger{s}', lambda p, s=s: (0, s * (6 + 5 * sin(p * TAU * 2 + s) + 20 * glocke(p, .45 + .12 * s, .03) + 16 * glocke(p, .52 + .12 * s, .025)), 0)); w.dazu('Idle', f'Fang{s}', lambda p, s=s: (0, 0, s * 9 * sin(p * TAU * 4 + s)))
    p = np.linspace(0, 1, len(w.clips['Idle']['t'])); ik(w, 'Idle', {B[i, s]: np.stack([0 * p, .07 * glocke(p, .10 + .23 * i + .07 * s, .028), .025 * glocke(p, .10 + .23 * i + .07 * s, .028)], 1) for i in range(4) for s in (1, -1)})
    def lauf(p):
        w.schieb('Move', 'Root', lambda p: (.008 * sin(p * TAU), .010 * sin(p * TAU * 2), 0)); w.dazu('Move', 'Body', lambda p: (2 * sin(p * TAU * 2), 4 * sin(p * TAU), 2 * cos(p * TAU))); w.dazu('Move', 'Head', lambda p: (0, -4 * sin(p * TAU), 0)); [w.dazu('Move', f'Tail{i}', lambda p, i=i: (3 * sin(p * TAU * 2 - .6 * i), 0, 6 * sin(p * TAU - .6 * i))) for i in range(4)]
        for s in (1, -1): w.dazu('Move', f'Claw{s}', lambda p, s=s: (4 * sin(p * TAU * 2 + s), s * 5 * sin(p * TAU + s), 0)); w.dazu('Move', f'Finger{s}', lambda p, s=s: (0, s * (10 + 8 * sin(p * TAU * 2 + s)), 0)); w.dazu('Move', f'Fang{s}', lambda p, s=s: (0, 0, s * 8 * sin(p * TAU * 2)))
    gang(w, 'Move', .82, .130, .13, {B[i, s]: (0 if (i % 2 == 0) == (s > 0) else .5) + .03 * i for i in range(4) for s in (1, -1)}, .55, 0, lauf=lauf)
    v = lambda y, z, i=0: {'Fuss:' + B[i, s]: (0, y, z) for s in (1, -1)}; Z = {'Root.pos': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), **Tl(0, 0, 0, 0), **kl(0, 0, 6), **v(0, 0)}
    posen(w, 'Attack', 1.1, [(0, Z), (.30, {'Root.pos': (0, -.05, -.10), 'Body': (-8, 0, 0), 'Head': (-4, 0, 0), **Tl(-16, -14, -10, -8, -20), **kl(22, -12, 30)}), (.43, {'Root.pos': (0, -.06, -.13), 'Body': (-10, 0, 0), **Tl(-22, -18, -14, -10, -26), **kl(28, -14, 34)}), (.545, {'Root.pos': (0, -.01, .14), 'Body': (10, 0, 0), 'Head': (8, 0, 0), **Tl(66, 3, -29, -5, -14), **kl(-6, 6, 2)}), (.66, {'Root.pos': (0, -.03, .15), 'Body': (12, 0, 0), **Tl(71, 3, -27, -4, -6), **kl(-8, 8, 0)}), (.78, {'Root.pos': (0, -.02, .10), **Tl(34, 0, -14, -2, -4)}), (1.1, Z)])
    posen(w, 'Attack2', 1.1, [(0, Z), (.30, {'Root.pos': (0, -.04, -.09), 'Body': (-6, 0, 0), **Tl(-6, -6, -4, -4), **kl(34, -22, 42), **v(.10, .02)}), (.43, {'Root.pos': (0, -.05, -.12), 'Body': (-8, 0, 0), **Tl(-8, -8, -6, -4), **kl(42, -26, 46), **v(.14, .03)}), (.545, {'Root.pos': (0, -.02, .19), 'Body': (6, 0, 0), 'Head': (6, 0, 0), **Tl(10, 8, 4, 4), **kl(-24, 6, -4), **v(0, .10)}), (.64, {'Root.pos': (0, -.02, .19), **kl(-26, 8, -8)}), (.76, {'Root.pos': (0, 0, .12), 'Body': (-4, 0, 0), **kl(-20, -10, -8)}), (1.1, Z)])
    posen(w, 'Hit', .42, [(0, Z), (.09, {'Root.pos': (0, -.09, -.09), 'Body': (-10, 8, 6), 'Head': (-12, -10, 0), **Tl(-18, -14, -16, -10), **kl(26, -16, 40), **v(.08, -.05)}), (.42, Z)])
    kr = lambda t, y: {'Fuss:' + B[i, s]: tuple(np.array([-w.beine[B[i, s]]['e'][0] * t, y, (-w.beine[B[i, s]]['e'][2] - .05) * t])) for i in range(4) for s in (1, -1)}
    posen(w, 'Death', 1.6, [(0, Z), (.12, {'Root.pos': (0, .06, -.06), 'Body': (-12, 0, 8), **Tl(-26, -20, -20, -16), **kl(34, -20, 40), **kr(-.05, .05)}), (.42, {'Root.pos': (0, -.12, -.02), 'Body': (6, 0, -6), **Tl(10, 18, 22, 20, 20), **kl(10, 6, 10), **kr(.05, .02)}), (.72, {'Root.pos': (0, -.19, 0), 'Root': (0, 0, 10), 'Body': (4, 0, 4), 'Head': (12, 0, 0), **Tl(-14, -20, -26, -10), **kl(20, 10, 20), **kr(-.12, 0)}), (1.05, {'Root.pos': (0, -.20, 0), 'Root': (0, 0, 14), **{f'Tail{i}': ((-30, -26, -20, -8)[i], 0, (22, 16, 12, 8)[i]) for i in range(4)}, **kl(24, 12, 4), **kr(-.16, 0)}), (1.18, {**{f'Tail{i}': ((-26, -22, -18, -6)[i], 0, (26, 18, 14, 8)[i]) for i in range(4)}}), (1.6, {'Root.pos': (0, -.21, 0), 'Root': (0, 0, 15), 'Head': (16, 0, 0), **{f'Tail{i}': ((-31, -27, -20, -8)[i], 0, (28, 20, 14, 8)[i]) for i in range(4)}, **kl(26, 13, 0), **kr(-.18, 0)})])


@wesen('AmethystScorpion', 'Amethystskorpion')
def skorpion():
    w = Wesen('AmethystScorpion', 'Amethystskorpion', f'{ALT}/AmethystScorpion.json', 1.3, (12000, 3600), 1024, 2, .010); T, D, H, V, R = '#3a3a58', '#1e1c32', '#6a6a98', '#7434c8', '#b888f4'
    for s in (1, -1): w.knochen(f'Schere{s}', f'Claw{s}', (s * .500, .285, .560)); w.knochen(f'Finger{s}', f'Schere{s}', (s * .535, .285, .745)); w.knochen(f'Fang{s}', 'Head', (s * .055, .285, .365))
    w.knochen('Stachel', 'Tail3', (0, 1.150, -.130)); g = w.g('leib', 'chitin', anteil=1.5, vox=.0095, k=.012, amp=1.2); b = w.g('beine', 'chitin', mass=.6, anteil=1.3, vox=.009, k=.012); w.haut = 'leib'
    # Rücken aus überlappenden Platten
    g.kette('Body', [(0, .315, .20, .150), (0, .310, -.05, .190), (0, .325, -.36, .120)], D, sx=1.12, sy=.72, k=.04)
    for i, (z, rx, ry, rz, y) in enumerate(((.105, .235, .125, .165, .355), (-.035, .252, .130, .110, .365), (-.140, .245, .127, .100, .370), (-.240, .225, .120, .095, .372), (-.330, .190, .108, .090, .372), (-.405, .145, .092, .080, .372))): g.ei('Body', (0, y, z), (rx, ry, rz), T, (10, 0, 0), .006)
    g.ei('Head', (0, .345, .245), (.180, .105, .140), T, (-6, 0, 0), .01); g.kette('Head', [(-.115, .415, .300, .022), (0, .432, .335, .030), (.115, .415, .300, .022)], H, k=.02); g.ei('Head', (0, .300, .315), (.125, .070, .080), D)
    P = [w.P[f'Tail{i}'] for i in range(4)] + [w.P['Stachel']]; R_ = (.098, .092, .088, .084, .076); pts = [P[0], P[0] * .45 + P[1] * .55 + V3(0, -.035, -.045), P[1], P[1] * .5 + P[2] * .5 + V3(0, 0, -.055), P[2], P[2] * .5 + P[3] * .5 + V3(0, .05, -.03), P[3], P[3] * .5 + P[4] * .5 + V3(0, .045, .02), P[4]]
    for i in range(8):
        a, c = pts[i], pts[i + 1]; kn = f'Tail{i // 2}'; m_ = (a + c) / 2; d = norm(c - a); rr = .100 - .0045 * i; l = np.linalg.norm(c - a) / 2; B = basis(d, (1, 0, 0)); g.ei(kn, m_, (rr * .86, l * 1.12, rr * .86), D, k=.006); g.Q[-1][17:26] = B.ravel(); g.ei(kn, m_ - d * l * .15, (rr * 1.02, l * .72, rr * 1.02), T, k=.006); g.Q[-1][17:26] = B.ravel()
        o = norm(np.cross(d, [1, 0, 0])); o = o if o @ (m_ - V3(0, .75, -.25)) > 0 else -o; w.teil(reif(c - d * l * .10, d, rr * .72, .020, .012, R if i % 2 else GOLD, 14), kn)
        if i in (1, 3, 5): buschel(w, kn, m_ + o * rr * .85, o + d * .3, .125, .026, .5, 20 + i, anzahl=4)
        else: w.teil(zacke(m_ + o * rr * .7, m_ + o * (rr + .065) + d * .035, .020, 5, '#4a2690', R), kn, glut='#4a18a0', rund=False)
        [w.teil(dorn(m_ + V3(s * rr * .8, 0, 0), m_ + V3(s * (rr + .050), 0, 0) + d * .03, .014, D, '#b8a0e8', n=6, seg=3, stoff='chitin'), kn, klein=True) for s in (1, -1)]
    q = P[4]; g.ei('Stachel', q + V3(0, -.020, .050), (.085, .080, .100), T, (30, 0, 0), .01); w.teil(reif(q + V3(0, .0, .012), norm(V3(0, -.4, 1)), .068, .024, .014, GOLD, 16), 'Stachel'); w.teil(zacke(q + V3(0, -.045, .075), q + V3(0, -.225, .200), .058, 6, '#8a48e0', '#ffe8ff', .2, .55), 'Stachel', glut='#c050f0', rund=False); [w.teil(zacke(q + V3(s * .045, -.03, .080), q + V3(s * .085, -.115, .165), .024, 5, '#6a34c8', LI2, .3), 'Stachel', glut=LIG, rund=False) for s in (1, -1)]; w.teil(zacke(q + V3(0, .03, .05), q + V3(0, .150, .085), .026, 5, '#6a34c8', LI2, .1), 'Stachel', glut=LIG, rund=False)
    # Beine mit Knie, Schienen und Krallen
    for i, z in enumerate((.159, .014, -.131, -.276)):
        for n, s in (('L', -1), ('R', 1)):
            bn, kn = f'Bug{i}{n}', f'Knie{i}{n}'; a = V3(s * .19, .334, z); K = V3(s * (.52, .62, .62, .53)[i], (.60, .66, .66, .62)[i], (.40, .10, -.22, -.55)[i]); E = V3(s * (.67, .845, .845, .69)[i], .006, (.60, .16, -.34, -.80)[i]); w.knochen(kn, bn, K); beinchen(w, bn, kn, tuple(E), None, (0, 1, 0)); mi = a * .45 + K * .55 + V3(0, .04, 0); u = K * .62 + E * .38 + V3(s * .018, .02, 0)
            b.kette(bn, [(*a, .058), (*(a * .8 + K * .2 + V3(0, .02, 0)), .052)], D, k=.02); b.kette(bn, [(*(a * .86 + K * .14 + V3(0, .02, 0)), .040), (*mi, .050), (*K, .034)], T, sx=.8); b.ei(kn, K, (.048, .046, .048), H); b.kette(kn, [(*(K * .95 + E * .05), .034), (*(K * .78 + u * .22), .048), (*u, .032)], T, sx=.8); b.kette(kn, [(*(u * .94 + K * .06), .038), (*(u * .5 + E * .5), .026), (*E, .004)], V, k=.008)
            w.teil(reif(u, norm(K - E), .034, .026, .010, GOLD, 12), kn); w.teil(reif(a * .72 + K * .28 + V3(0, .032, 0), norm(K - a), .042, .018, .008, R, 12), bn, klein=True); d = norm(K - a)
            w.teil(zacke(K + V3(0, .02, 0), K + V3(s * .035, .125, -.02), .022, 5, '#5a2cb0', LI2, i * .3), kn, glut='#7a2cd0', rund=False)
            for t, h_ in ((.38, .050), (.62, .045)): p = a * (1 - t) + K * t + V3(0, .040 * 4 * t * (1 - t) + .034, 0); w.teil(dorn(p, p + V3(s * .025, h_, 0), .012, D, R, (0, .05, 0), 5, 3, 'chitin'), bn, klein=True)
            for t in (.25, .55): p = u * (1 - t) + E * t; w.teil(dorn(p, p + V3(s * .040, .018, 0), .010, D, R, n=5, seg=2, stoff='chitin'), kn, klein=True)
    # Scheren: Handfläche mit festem und beweglichem Finger, gezähnt
    for s in (1, -1):
        C_, Sc, Fi = f'Claw{s}', f'Schere{s}', f'Finger{s}'; b.kette(C_, [(s * .200, .300, .215, .070), (s * .345, .345, .345, .064), (s * .420, .330, .445, .052)], T, sx=.85); b.ei(C_, (s * .425, .328, .450), (.058, .056, .058), H); b.kette(C_, [(s * .425, .325, .460, .050), (s * .500, .288, .555, .056)], T); w.teil(reif((s * .490, .293, .543), norm(V3(s * .5, -.3, .8)), .056, .022, .012, GOLD, 14), C_)
        b.ei(Sc, (s * .515, .278, .680), (.115, .088, .145), T, (0, s * 6, 0)); b.ei(Sc, (s * .505, .320, .670), (.085, .062, .115), H, None, .01); b.kette(Sc, [(s * .455, .272, .770, .062), (s * .395, .262, .895, .044), (s * .425, .258, 1.020, .007)], T, sy=.9); b.kette(Fi, [(s * .560, .284, .745, .056), (s * .610, .278, .880, .042), (s * .535, .268, 1.025, .006)], V, sy=.9)
        for t in (.25, .5, .75): p = V3(s * .400, .262, .800 + .20 * t); w.teil(dorn(p + V3(-s * .0, 0, 0), p + V3(s * .045, 0, .012), .014, '#a888e0', '#fff0ff', n=6, seg=2, stoff='knochen'), Sc, klein=t > .6); p = V3(s * .600 - s * .03 * t, .275, .80 + .19 * t); w.teil(dorn(p, p + V3(-s * .050, 0, .010), .014, '#a888e0', '#fff0ff', n=6, seg=2, stoff='knochen'), Fi, klein=t > .6)
        buschel(w, Sc, (s * .535, .350, .650), (s * .35, 1, -.15), .135, .027, .55, 40 + s, anzahl=5); w.teil(dorn((s * .612, .290, .660), (s * .700, .325, .640), .024, D, R, (0, 0, -.1), 7, 4, 'chitin'), Sc); nieten(w, Sc, [((s * .44, .345, .60 + .05 * i), (-s * .6, .8, 0)) for i in range(3)])
        # Kieferklauen, Augen
        w.teil(dorn((s * .060, .290, .355), (s * .022, .215, .470), .030, '#8a60d8', '#fff4ff', (s * .20, .04, .14), 8, 6, 'knochen', .7), f'Fang{s}'); w.teil(reif((s * .061, .282, .372), norm(V3(-s * .1, -.6, 1)), .029, .018, .007, GOLD, 10), f'Fang{s}', klein=True)
        for x, y, z, r_ in ((.058, .398, .362, .030), (.118, .378, .335, .022), (.030, .432, .345, .017), (.092, .420, .322, .016)): w.auge('Head', (s * x, y, z), r_, (s * x * 4, .35, .9), '#f08cff', '#fff4ff', '#e070ff', gross=2.4, pup=.40, glut='#e060ff', licht=False)
        for i, (z, x) in enumerate(((.06, .225), (-.09, .235), (-.20, .220), (-.30, .190))): w.teil(dorn((s * x * .90, .365, z), (s * (x + .075), .405 + .01 * i, z - .050), .024, D, R, (0, .06, 0), 7, 4, 'chitin'), 'Body')
    buschel(w, 'Body', (.02, .475, -.055), (.1, 1, -.25), .270, .052, .50, 5, anzahl=7); buschel(w, 'Body', (-.085, .465, -.215), (-.35, 1, -.3), .165, .034, .5, 6, anzahl=5); buschel(w, 'Body', (.105, .455, -.25), (.45, 1, -.3), .145, .030, .5, 7, anzahl=4); a, c = stein((0, .447, .305), (0, .8, .6), (0, .6, -.8), .028, .048, .020, LI2, GOLD); w.teil(a, 'Head', glut=LIG, rund=False); w.teil(c, 'Head', rund=False)
    def panzer(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 9, 9, 3); q = S3.zellen(P, 9, 3); C = misch(C, '#5c5c8c', .45 * maske(N[:, 1] + .25 * n, .55, 1.0)); r = np.clip((q[:, 1] - q[:, 0]) * 6, 0, 1); C = misch(C, V, .75 * (1 - r) * maske(n, -.25, .25)); return misch(C, '#0c0a18', .6 * maske(-N[:, 1] + .2 * n, .3, .9))
    def adern(P, C, N, g): q = S3.zellen(P, 9, 3); n = S3.nz(P, 9, 9, 3); r = np.clip((q[:, 1] - q[:, 0]) * 7, 0, 1); return lin('#8a30e0') * (.55 * (1 - r) ** 2 * maske(n, -.1, .35))[:, None]
    g.malen.append(panzer); b.malen.append(panzer); g.glut = adern; b.glut = adern; w.fokus((0, .37, .32), .22, 1.5); skorpion_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#2a2440', auf=42, welche=lambda p, r: r > .025))


# ------------------------------------------------------------------ Höhlenfledermaus (Biss: Ausholen 0,3 s → Treffer bei 0,36 s)
def fledermaus_bewegung(w):
    Fl = lambda a, h, f=0: {**{f'Wing{s}': (0, s * f, s * a) for s in (1, -1)}, **{f'Hand{s}': (0, s * f * .8, s * h) for s in (1, -1)}}; O = lambda a, b=0: {f'Ohr{s}': (a, 0, s * b) for s in (1, -1)}
    def schlag(n, z, oben, unten, ph=0, sweep=8):
        """Flügelschlag: Unterarm führt, Hand folgt verzögert und faltet beim Hochziehen."""
        w.dazu(n, 'Wing1', lambda p: (6 * sin(p * TAU * z + ph), sweep * cos(p * TAU * z + ph), (oben - unten) / 2 + (oben + unten) / 2 * sin(p * TAU * z + ph))); w.dazu(n, 'Wing-1', lambda p: (6 * sin(p * TAU * z + ph), -sweep * cos(p * TAU * z + ph), -(oben - unten) / 2 - (oben + unten) / 2 * sin(p * TAU * z + ph)))
        for s in (1, -1): w.dazu(n, f'Hand{s}', lambda p, s=s: (0, s * 14 * maske(cos(p * TAU * z + ph), -.2, .9), s * (-10 + 26 * sin(p * TAU * z + ph - 1.0)))); w.dazu(n, f'Spitze{s}', lambda p, s=s: (0, 0, s * (-4 + 18 * sin(p * TAU * z + ph - 1.7))))
        w.schieb(n, 'Root', lambda p: (0, .055 * sin(p * TAU * z + ph + 2.6), 0))
    leer(w, 'Idle', 1.15); schlag('Idle', 2, 40, 34); w.schieb('Idle', 'Root', lambda p: (.03 * sin(p * TAU), 0, .02 * cos(p * TAU))); w.dazu('Idle', 'Body', lambda p: (5 * sin(p * TAU * 2 + 1), 0, 3 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (4 * sin(p * TAU * 2), 10 * sin(p * TAU), 5 * sin(p * TAU + 1))); w.dazu('Idle', 'Kiefer', lambda p: (5 + 4 * sin(p * TAU * 2) + 14 * glocke(p, .5, .06), 0, 0)); w.dazu('Idle', 'Fuesse', lambda p: (10 * sin(p * TAU * 2 - 1), 0, 0)); [w.dazu('Idle', f'Ohr{s}', lambda p, s=s: (6 * sin(p * TAU * 2 + 2) - 16 * glocke(p, .4 + .15 * s, .05), 0, s * 14 * glocke(p, .4 + .15 * s, .05))) for s in (1, -1)]
    leer(w, 'Move', .82); schlag('Move', 2, 44, 40, 0, 12); w.dazu('Move', 'Root', lambda p: (22, 0, 4 * sin(p * TAU))); w.dazu('Move', 'Body', lambda p: (5 * sin(p * TAU * 2 + 1), 0, 0)); w.dazu('Move', 'Head', lambda p: (-18 + 3 * sin(p * TAU * 2), 0, -3 * sin(p * TAU))); w.dazu('Move', 'Kiefer', lambda p: (9 + 5 * sin(p * TAU * 2), 0, 0)); w.dazu('Move', 'Fuesse', lambda p: (40 + 8 * sin(p * TAU * 2 - 1), 0, 0)); [w.dazu('Move', f'Ohr{s}', lambda p, s=s: (-26 + 6 * sin(p * TAU * 2 + 2), 0, s * 4)) for s in (1, -1)]
    Z = {'Root.pos': (0, 0, 0), 'Root': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), 'Kiefer': (5, 0, 0), 'Fuesse': (0, 0, 0), **O(0), **Fl(6, 0)}
    posen(w, 'Attack', .9, [(0, Z), (.18, {'Root.pos': (0, .13, -.16), 'Root': (-26, 0, 0), 'Head': (-14, 0, 0), 'Kiefer': (30, 0, 0), 'Fuesse': (-20, 0, 0), **O(-24), **Fl(52, 18, 16)}), (.27, {'Root.pos': (0, .15, -.19), 'Root': (-30, 0, 0), 'Head': (-16, 0, 0), 'Kiefer': (44, 0, 0), **Fl(60, 26, 18)}), (.365, {'Root.pos': (0, -.10, .26), 'Root': (26, 0, 0), 'Head': (8, 0, 0), 'Kiefer': (4, 0, 0), 'Fuesse': (-46, 0, 0), **O(-34), **Fl(-26, -26, -34)}), (.46, {'Root.pos': (0, -.10, .28), 'Root': (24, 0, 10), 'Head': (10, 12, 14), 'Kiefer': (2, 0, 0), **Fl(-32, -20, -38)}), (.62, {'Root.pos': (0, .06, .12), 'Root': (-14, 0, 0), 'Head': (0, 0, 0), 'Kiefer': (12, 0, 0), **Fl(44, 6, 8)}), (.76, {'Root.pos': (0, .02, .02), **Fl(-22, 10, 0)}), (.9, Z)])
    # Klauenstoß mit den Füßen voran
    posen(w, 'Attack2', .9, [(0, Z), (.18, {'Root.pos': (0, .16, -.14), 'Root': (16, 0, 0), 'Head': (-8, 0, 0), 'Kiefer': (24, 0, 0), 'Fuesse': (30, 0, 0), **O(-20), **Fl(46, 14, 10)}), (.27, {'Root.pos': (0, .20, -.16), 'Root': (10, 0, 0), 'Fuesse': (36, 0, 0), **Fl(58, 26, 14)}), (.365, {'Root.pos': (0, .02, .22), 'Root': (-44, 0, 0), 'Head': (26, 0, 0), 'Kiefer': (40, 0, 0), 'Fuesse': (-52, 0, 0), **O(-30), **Fl(30, -14, -22)}), (.46, {'Root.pos': (0, .0, .24), 'Root': (-48, 0, 0), 'Head': (30, 0, 0), **Fl(10, -20, -26)}), (.64, {'Root.pos': (0, .08, .08), 'Root': (-10, 0, 0), 'Head': (4, 0, 0), 'Kiefer': (10, 0, 0), 'Fuesse': (0, 0, 0), **Fl(46, 8, 6)}), (.78, {**Fl(-20, 8, 0)}), (.9, Z)])
    posen(w, 'Hit', .42, [(0, Z), (.09, {'Root.pos': (.02, -.08, -.14), 'Root': (-24, 14, 16), 'Head': (-20, -16, 10), 'Kiefer': (40, 0, 0), **O(-36), 'Wing1': (0, 20, 34), 'Wing-1': (0, -6, -10), 'Hand1': (0, 24, 30), 'Hand-1': (0, -10, 10)}), (.24, {'Root.pos': (.01, -.04, -.06), 'Root': (4, 0, -8), **Fl(-24, -8)}), (.42, Z)])
    # Trudelt zu Boden (das Spiel senkt sie nicht selbst: der Clip fällt 1,1 m)
    posen(w, 'Death', 1.4, [(0, Z), (.12, {'Root.pos': (0, .06, -.10), 'Root': (-30, 0, 20), 'Head': (-26, 0, 14), 'Kiefer': (44, 0, 0), **O(-36), **Fl(48, 26, 12)}), (.36, {'Root.pos': (.06, -.22, -.04), 'Root': (10, 150, 40), 'Head': (10, 0, -10), 'Wing1': (0, 30, 62), 'Wing-1': (0, 0, -14), 'Hand1': (0, 40, 50), 'Hand-1': (0, 0, -20)}), (.62, {'Root.pos': (-.04, -.62, .02), 'Root': (50, 320, -30), 'Wing1': (0, 20, 20), 'Wing-1': (0, -20, -58), 'Hand1': (0, 10, 10), 'Hand-1': (0, -30, -46)}), (.84, {'Root.pos': (0, -.97, .04), 'Root': (82, 400, 0), 'Head': (-20, 0, 12), 'Kiefer': (20, 0, 0), **Fl(20, 4, -4), 'Fuesse': (30, 0, 0)}), (.96, {'Root.pos': (0, -.89, .04), 'Root': (74, 404, 0), **Fl(30, 14, -8)}), (1.08, {'Root.pos': (0, -.96, .04), 'Root': (84, 404, 0), 'Head': (-26, 16, 12), **Fl(6, -4, 0), **O(-10, 10)}), (1.4, {'Root.pos': (0, -.96, .04), 'Root': (85, 404, 0), 'Head': (-24, 20, 12), 'Kiefer': (12, 0, 0), **Fl(2, -8, 2), **O(-6, 14)})])


@wesen('CaveBat', 'Höhlenfledermaus')
def fledermaus():
    w = Wesen('CaveBat', 'Höhlenfledermaus', f'{ALT}/CaveBat.json', 1.1, (9500, 3000), 1024, 2, .016); T, D, H, V, R = '#4c4270', '#2a2446', '#8272b0', '#5a2aa0', '#c088f8'
    w.auge_q = 220; EL, WR = lambda s: V3(s * .400, .640, -.070), lambda s: V3(s * .640, .805, -.030); FT = lambda s: [V3(s * 1.140, .640, -.020), V3(s * 1.030, .300, -.075), V3(s * .800, .130, -.105), V3(s * .520, .090, -.110)]; HU = lambda s: V3(s * .085, .200, -.075)
    for s in (1, -1): w.knochen(f'Hand{s}', f'Wing{s}', WR(s)); w.knochen(f'Spitze{s}', f'Hand{s}', (s * .90, .68, -.030)); w.knochen(f'Ohr{s}', 'Head', (s * .095, .660, -.010))
    w.knochen('Kiefer', 'Head', (0, .455, .055)); w.knochen('Fuesse', 'Body', (0, .190, .0)); g = w.g('leib', 'fell', amp=1.25, vox=.0085, k=.025)
    g.kette('Body', [(0, .175, -.030, .075), (0, .270, -.015, .125), (0, .380, 0, .135)], T, sx=1.0, sy=.92); g.ei('Head', (0, .545, .020), (.172, .148, .150), T); g.ei('Head', (0, .490, .110), (.105, .072, .080), H, None, .03); g.ei('Head', (0, .520, .185), (.034, .026, .022), '#5a2a50', k=.012); g.kette('Kiefer', [(0, .452, .070, .062), (0, .440, .135, .046)], D, sx=1.2, k=.012); g.kette('Head', [(-.12, .612, .100, .020), (0, .575, .150, .026), (.12, .612, .100, .020)], D, k=.015)
    for i, (a, y, l) in enumerate(((-60, .420, .13), (-30, .405, .15), (0, .395, .165), (30, .405, .15), (60, .420, .13), (-45, .330, .11), (-15, .315, .12), (15, .315, .12), (45, .330, .11))): d = V3(np.sin(np.radians(a)), 0, np.cos(np.radians(a))); q = V3(0, y, 0) + d * .100; g.kette('Body', [(*q, .045), (*(q + d * .035 + V3(0, -l, 0)), .004)], H if i < 5 else T, k=.02)   # Halskrause
    for s in (1, -1):
        O = f'Ohr{s}'; se = (1, 0, -s * .35); g.kette(O, [(s * .095, .640, -.005, .072), (s * .150, .760, -.020, .080), (s * .225, .935, -.050, .004)], [T, D], sy=.36, seite=se, k=.02); g.kette(O, [(s * .102, .672, .036, .046), (s * .152, .765, .020, .056), (s * .208, .890, -.022, .004)], '#7a3a90', sy=.44, seite=se, k=.008, op=1); [w.teil(rohr(spline([(s * .108, .680 + .02 * i, .016), (s * (.150 + .012 * i), .755 + .035 * i, .004), (s * (.180 + .014 * i), .80 + .04 * i, -.010)], 3), .0045, 5, 'weiss', R), O, klein=True) for i in range(3)]
        for (y, z, dx, dy) in ((.56, .03, .12, -.02), (.51, .04, .11, -.07), (.61, .0, .10, .04)): g.kette('Head', [(s * .145, y, z, .038), (s * (.145 + dx), y + dy, z - .06, .004)], T, k=.02)
        kristallauge(w, 'Head', (s * .084, .560, .118), .056, (s * .34, .04, .94), (1.10, .95), 12, '#ff9cf4', '#fff4ff', '#f070ff', .7); g.ei('Head', (s * .060, .484, .165), (.036, .026, .030), H, k=.014)
        w.teil(dorn((s * .046, .472, .168), (s * .042, .375, .176), .0165, '#e8dcc0', '#fffdf4', (0, 0, .10), 8, 5, 'knochen', .7), 'Head'); w.teil(dorn((s * .018, .470, .185), (s * .018, .440, .190), .008, '#e8dcc0', '#fffdf4', n=5, seg=2, stoff='knochen'), 'Head', klein=True); w.teil(dorn((s * .036, .455, .158), (s * .034, .505, .172), .010, '#e8dcc0', '#fffdf4', n=6, seg=3, stoff='knochen'), 'Kiefer')
        # Flügel: Arm, Finger, gewölbte Haut mit gezacktem Saum
        W0, Hd, Sp = f'Wing{s}', f'Hand{s}', f'Spitze{s}'; sh, el, wr, ft, hu = V3(s * .115, .400, -.045), EL(s), WR(s), FT(s), HU(s); g.kette([W0, W0], [(*sh, .058), (*el, .034), (*wr, .026)], T, k=.015); w.teil(rohr(spline([sh, el * .5 + sh * .5 + V3(0, .02, 0), el, el * .5 + wr * .5 + V3(-s * .012, .008, 0), wr], 3), lambda t: .024 - .008 * t, 8, 'chitin', '#4a4068'), W0)
        gew = lambda P, s=s: (lambda x: {f'Wing{s}': 1 - maske(x, .50, .72), f'Hand{s}': maske(x, .50, .72) * (1 - maske(x, .80, .98)), f'Spitze{s}': maske(x, .80, .98)})(P[:, 0] * s)
        for i, f_ in enumerate(ft): mi = wr * .5 + f_ * .5 + V3(s * (.05 - .035 * i), .045 - .02 * i, .018); w.teil(rohr(spline([wr, mi, f_], 6), lambda t: .0165 * (1 - .72 * t), 7, 'chitin', '#54487a'), gew); w.teil(kugelteil(mi, .0165, H, 7, 'chitin'), gew, klein=True); w.teil(dorn(f_, f_ + norm(f_ - mi) * .060, .010, '#d090f8', '#fff0ff', (0, 0, .05), 6, 3, 'knochen'), gew)
        kn = [(wr * .5 + f_ * .5 + V3(s * (.05 - .035 * i), .045 - .02 * i, .018)) for i, f_ in enumerate(ft)]
        def finger_(i, u, kn=kn, ft=ft, wr=wr): u = u[..., None]; return wr * (1 - u) ** 2 + (2 * kn[i] - .5 * wr - .5 * ft[i]) * 2 * u * (1 - u) + ft[i] * u ** 2
        def haut(i):
            def fn(u, v):
                A, B_ = finger_(i, u), finger_(i + 1, u); k = np.sin(np.pi * v); P = A * (1 - v[..., None]) + B_ * v[..., None]; zu = wr - P; return P + zu * (.20 * k * u ** 3)[..., None] + np.stack([0 * u, 0 * u, -.050 * k * u], -1)
            return fn
        def innen(u, v, sh=sh, el=el, wr=wr, ft=ft, hu=hu, s=s):
            k = v[..., None]; oben = np.where(k < .5, sh * (1 - 2 * k) + el * 2 * k, el * (2 - 2 * k) + wr * (2 * k - 1)); F3 = finger_(3, np.ones(1))[0]; sag = np.sin(np.pi * v)[..., None]; unten = hu * (1 - k) + F3 * k + (V3(0, .085, 0)) * sag; P = oben * (1 - u[..., None]) + unten * u[..., None]; rand = finger_(3, u); t = maske(v, .55, 1.0)[..., None]; P = P * (1 - t) + (P * (1 - k) + rand * k) * t; return P + np.stack([0 * u, 0 * u, -.055 * np.sin(np.pi * v) * np.sin(np.pi * np.clip(u, 0, 1) * .8)], -1)
        def ader(P, N, C, s=s, wr=wr, ft=ft, hu=hu):
            x, y = P[:, 0] * s, P[:, 1]; r = np.hypot(x - .64, y - .805); n = S3.nz(P, 7, 5, 3); C = misch(lin('#2a1a4c') * np.ones((len(P), 1)), V, .85 * maske(r + .10 * n, .15, .55)); C = misch(C, R, .55 * maske(r + .08 * n, .52, .75) * maske(x, .45, .7)); q = S3.zellen(P * [1, 1, .1], 11, 5); C = misch(C, '#1a0c34', .55 * maske(q[:, 1] - q[:, 0], .10, .02)); return C * (1 + .16 * n[:, None])
        for i in range(3): w.teil(flaeche(haut(i), 9 / S.q, 8 / S.q, 'leder', '#ffffff', dick=.007), gew, ader, glut=lambda P, N, C: C * .16)
        w.teil(flaeche(innen, 8 / S.q, 12 / S.q, 'leder', '#ffffff', dick=.007), gew, ader, glut=lambda P, N, C: C * .16)
        w.teil(dorn(wr + V3(0, .01, .01), wr + V3(-s * .015, .120, .055), .020, '#a060e8', '#fff0ff', (s * .1, 0, .1), 8, 5, 'knochen'), Hd); w.teil(reif(wr, norm(wr - el), .029, .026, .010, GOLD, 14), Hd); buschel(w, W0, el + V3(0, .020, .010), (s * -.3, 1, .3), .075, .017, .5, 60 + s, anzahl=3)
        # Füße mit Krallen
        g.kette('Fuesse', [(s * .050, .165, -.005, .034), (s * .062, .090, .020, .022), (s * .066, .055, .040, .020)], D, k=.012)
        for j, dx in enumerate((-.024, 0, .024)): w.teil(dorn((s * .066 + dx * .7, .058, .046), (s * .066 + dx * 1.5, .008, .078), .0105, '#c8b8a0', '#fffaf0', (0, .12, .14), 6, 4, 'knochen'), 'Fuesse')
    for i, x in enumerate((0, -.014, .014)): w.teil(blatt3((x * 1.2, .525, .196), (x * 14, 1, .10), (0, 0, 1), .062 - .014 * (i > 0), .034, '#6a2c58', '#d07ab0', 'spitz', 3, .2, .05, .08, 'leder'), 'Head', klein=i > 0)   # Nasenblatt
    a, b = stein((0, .640, .132), (0, .55, .85), (0, 1, 0), .024, .042, .020, LI2, GOLD); w.teil(a, 'Head', glut=LIG, rund=False); w.teil(b, 'Head', rund=False); buschel(w, 'Body', (0, .400, -.120), (0, .7, -1), .135, .026, .55, 9, anzahl=5)
    w.teil(blatt3((0, .462, .085), (0, -.02, 1), (0, 1, 0), .085, .040, '#a02850', '#f06a90', 'rund', 5, .14, .02, .06, 'weiss'), 'Kiefer')
    def fell(P, C, N, g): x, y, z = P.T; n = S3.nz(P, 9, 9, 3); C = misch(C, '#8a7cb8', .45 * maske(N[:, 1] + .3 * n, .5, 1.0) * maske(y, .45, .55)); C = misch(C, '#160f26', maske(np.linalg.norm((np.c_[np.abs(x), y, z] - [.082, .558, .150]) * [1, 1.1, .7], axis=1), .080, .060)); return misch(C, '#12081c', .85 * maske(np.abs(y - .470 - .2 * x * x), .010, .004) * maske(z, .10, .14) * maske(np.abs(x), .08, .06))
    g.malen.append(fell); w.fokus((0, .53, .10), .20, 1.5); fledermaus_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#4a3470', auf=44))


# ------------------------------------------------------------------ Truhenschnapper (Biss: Ausholen 0,4 s → Treffer bei 0,48 s)
AUF = 29.0   # so weit steht der Deckel im Grundmodell offen


def truhe_bewegung(w):
    ZU = AUF; D = lambda a: {'Lid': (ZU - a, 0, 0)}; Zu = lambda a, b=0, c=0, k=1.0: {'Zunge0': (a, 0, 0), 'Zunge1': (b, 0, 0), 'Zunge2': (c, 0, 0), 'Zunge0.scl': (min(1, .55 + .45 * k), min(1, .55 + .45 * k), k)}; Au = lambda q: {'Auge1.scl': (1, q, 1), 'Auge-1.scl': (1, q, 1)}; Be = lambda k: {f'Tatze{x}{z}.scl': (.55 + .45 * k, k, .55 + .45 * k) for x in (1, -1) for z in (1, -1)}
    w.boden = [(n, 2) for n in ('Death', 'Move', 'Attack', 'Attack2', 'Hit')]
    # Idle: getarnt als Truhe; der Deckel hebt sich zum Atmen einen Spalt, die Zunge leckt kurz heraus, ein Auge blinzelt
    n = 'Idle'; leer(w, n, 3.6); sp = lambda p: 2.5 + 1.6 * sin(p * TAU * 2) + 9 * glocke(p, .52, .055) + 5 * glocke(p, .64, .03); w.dazu(n, 'Lid', lambda p: (ZU - sp(p), 0, 0)); w.schieb(n, 'Root', lambda p: (.006 * sin(p * TAU * 30) * glocke(p, .64, .035), -.055, 0)); w.dazu(n, 'Root', lambda p: (0, 0, 1.2 * sin(p * TAU * 22) * glocke(p, .64, .035))); w.dehn(n, 'Body', lambda p: (1 + .006 * sin(p * TAU * 2), 1 + .010 * sin(p * TAU * 2), 1 + .006 * sin(p * TAU * 2))); w.dehn(n, 'Zunge0', lambda p: (.62, .55, .20 + .30 * glocke(p, .52, .05))); w.dazu(n, 'Zunge0', lambda p: (8, 0, 0)); w.dazu(n, 'Zunge1', lambda p: (-44 * glocke(p, .52, .08), 12 * sin(p * TAU * 6) * glocke(p, .52, .06), 0)); w.dazu(n, 'Zunge2', lambda p: (-18 * glocke(p, .52, .08), 0, 0))
    for s in (1, -1): w.dehn(n, f'Auge{s}', lambda p, s=s: (1, .10 + (.75 * maske(np.abs(p - .52), .10, .06) + (.55 * maske(np.abs(p - .22), .05, .03) if s > 0 else 0)) * (1 - .9 * glocke(p, .50, .012)), 1)); w.dazu(n, f'Auge{s}', lambda p: (0, 16 * sin((p - .42) * TAU * 5) * maske(np.abs(p - .52), .10, .06), 0))
    for x in (1, -1):
        for z in (1, -1): w.dehn(n, f'Tatze{x}{z}', lambda p: (.55 + 0 * p, .16 + 0 * p, .55 + 0 * p))
    # Move: läuft auf vier Tatzen, Deckel klappert, Zunge schlenkert
    n = 'Move'; H = .085; leer(w, n, .82); F = {(x, z): f'Tatze{x}{z}' for x in (1, -1) for z in (1, -1)}
    w.schieb(n, 'Root', lambda p: (0, H + .045 * np.abs(sin(p * TAU)) , 0)); w.dazu(n, 'Root', lambda p: (5 * cos(p * TAU * 2), 3 * sin(p * TAU), 5 * sin(p * TAU))); w.dazu(n, 'Lid', lambda p: (ZU - 24 + 11 * cos(p * TAU * 2 + .8), 0, 0)); w.dazu(n, 'Zunge0', lambda p: (6 * sin(p * TAU * 2), 9 * sin(p * TAU), 0)); w.dazu(n, 'Zunge1', lambda p: (12 * sin(p * TAU * 2 - .9), 14 * sin(p * TAU - .8), 0)); w.dazu(n, 'Zunge2', lambda p: (16 * sin(p * TAU * 2 - 1.8), 18 * sin(p * TAU - 1.6), 0))
    for (x, z), k in F.items(): ph = 0 if x * z > 0 else .5; w.dazu(n, k, lambda p, ph=ph: (-15 * cos((p + ph) * TAU), 0, 0)); w.schieb(n, k, lambda p, ph=ph, k=k: (0, -.050 + .085 * np.maximum(sin((p + ph) * TAU), 0) - .045 * np.abs(sin(p * TAU)), .05 * cos((p + ph) * TAU + np.pi)))
    Z = {'Root.pos': (0, -.055, 0), 'Root': (0, 0, 0), 'Head': (0, 0, 0), **D(3), **Zu(8, 0, 0, .2), **Au(.12), **Be(.16)}
    posen(w, 'Attack', 1.1, [(0, Z), (.22, {'Root.pos': (0, .02, -.13), 'Root': (-14, 0, 0), **D(46), **Zu(-10, -20, -26, .8), **Au(1), **Be(.8)}), (.38, {'Root.pos': (0, .03, -.18), 'Root': (-19, 0, 0), **D(66), **Zu(-14, -26, -34, .7), **Au(1.1), **Be(1)}), (.49, {'Root.pos': (0, .06, .30), 'Root': (15, 0, 0), **D(6), **Zu(0, -20, -10, .28), **Au(.55), **Be(1)}), (.56, {'Root.pos': (0, .02, .32), 'Root': (12, 0, 0), **D(16), **Au(.8), **Be(.7)}), (.64, {'Root.pos': (0, 0, .31), 'Root': (8, 0, 5), **D(4), **Au(.6)}), (.74, {'Root.pos': (0, 0, .28), 'Root': (4, 0, -5), **D(12), **Zu(6, 0, 0, .2), **Au(.9)}), (1.1, Z)])
    # Zungenpeitsche
    posen(w, 'Attack2', 1.1, [(0, Z), (.22, {'Root.pos': (0, -.02, -.08), 'Root': (-8, 0, 0), **D(40), **Zu(-24, -46, -60, .7), **Au(1), **Be(.5)}), (.38, {'Root.pos': (0, 0, -.12), 'Root': (-12, 0, 0), **D(52), **Zu(-32, -58, -76, .7), **Au(1.15), **Be(.7)}), (.485, {'Root.pos': (0, .02, .10), 'Root': (8, 0, 0), **D(44), **Zu(-6, 4, 6, 1.75), **Au(.8), **Be(.8)}), (.60, {'Root.pos': (0, .01, .10), 'Root': (6, 0, 0), **D(40), **Zu(-2, 6, 10, 1.5)}), (.80, {**D(26), **Zu(2, -10, -20, .7), **Au(1), **Be(.5)}), (1.1, Z)])
    posen(w, 'Hit', .42, [(0, {**Z, **D(10), **Au(.8)}), (.09, {'Root.pos': (0, .06, -.12), 'Root': (-14, 8, 6), **D(44), **Zu(-8, -14, 10, .8), **Au(.15), **Be(.6)}), (.26, {'Root.pos': (0, 0, -.03), 'Root': (3, 0, -3), **D(8), **Au(.5)}), (.42, {**Z, **D(10), **Au(.8)})])
    # Spuckt sich leer: Deckel fliegt auf, kippt nach hinten, Zunge fällt heraus, Augen erlöschen
    posen(w, 'Death', 1.6, [(0, {**Z, **D(20), **Au(1)}), (.14, {'Root.pos': (0, .10, -.10), 'Root': (-20, 6, 8), **D(76), **Zu(-20, -30, -20, 1.0), **Au(1.25), **Be(1)}), (.42, {'Root.pos': (0, .02, .02), 'Root': (10, -6, -9), **D(24), **Zu(4, 8, 20, 1.1), **Au(.7), **Be(.7)}), (.70, {'Root.pos': (0, .0, -.02), 'Root': (-6, 0, 5), **D(88), **Zu(8, 18, 34, 1.3), **Au(1), **Be(.4)}), (.98, {'Root.pos': (0, -.055, 0), 'Root': (0, 0, -2), **D(104), **Zu(10, 34, 40, 1.35), **Au(.4), **Be(.16)}), (1.10, {**D(96), 'Root': (0, 0, 0), **Au(.2)}), (1.6, {'Root.pos': (0, -.055, 0), **D(102), **Zu(12, 40, 44, 1.35), **Au(.06), **Be(.16)})])
    # Lauern: ganz reglos und geschlossen (für Truhen, die noch niemand bemerkt hat)
    n = 'Lauern'; leer(w, n, 4.0); w.dazu(n, 'Lid', lambda p: (ZU - 1.2 - 5 * glocke(p, .7, .04), 0, 0)); w.schieb(n, 'Root', lambda p: (0 * p, -.055, 0)); w.dehn(n, 'Zunge0', lambda p: (.62, .55, .20 + 0 * p)); [w.dehn(n, f'Auge{s}', lambda p: (1, .06 + .3 * glocke(p, .7, .03), 1)) for s in (1, -1)]; [w.dehn(n, k, lambda p: (.55 + 0 * p, .16 + 0 * p, .55 + 0 * p)) for k in F.values()]


@wesen('VaultMimic', 'Truhenschnapper')
def truhe():
    quader = lambda *a, **k: bau.quader(*a, **{'tl': 9.0, 'bs': 1, **k})   # Bretter sparsam: das Netz gehört Maul, Zunge und Tatzen
    w = Wesen('VaultMimic', 'Truhenschnapper', f'{ALT}/VaultMimic.json', 1.3, (12000, 3600), 1024, 2, .02); HO, HH, DU, EI, FL, ZG = '#c07c50', '#e8b080', '#7a4a30', '#4c5268', '#8a1c3a', '#d82848'
    LG = w.P['Lid']; Rm = bau.rot(-AUF, 0, 0); L_ = lambda p: LG + Rm @ (a3(p) - LG); lm = lambda m: m.t(*-LG).mat(Rm).t(*LG); ld = lambda d: Rm @ a3(d)
    for s in (1, -1):
        w.knochen(f'Auge{s}', 'Lid', L_((s * .285, .695, .345)))
        for z in (1, -1): w.knochen(f'Tatze{s}{z}', 'Root', (s * .430, .150, z * .260))
    w.knochen('Zunge0', 'Head', (0, .455, .02)); w.knochen('Zunge1', 'Zunge0', (-.190, .515, .360)); w.knochen('Zunge2', 'Zunge1', (-.255, .360, .610)); g = w.g('fleisch', 'haut', amp=1.6, vox=.0115, k=.02, anteil=1.0); z_ = w.g('zunge', 'haut', amp=2.2, vox=.0095, k=.012, anteil=.55); b = w.g('tatzen', 'schuppen', amp=1.2, vox=.0105, k=.015, anteil=.7); w.haut = 'fleisch'
    # Korpus aus Bohlen, x ±0,60, z −0,42…0,40, y 0,07…0,50
    X, Z0, Z1 = .575, -.400, .385; r = S.rng
    for i, (y, h) in enumerate(((.145, .135), (.285, .132), (.422, .130))):
        c = (HO, HH, HO)[i]; dz = r.uniform(-.006, .006, 4)
        w.teil(quader(2 * X, h, .050, 'eiche', .012, 0, c).t(0, y, Z1 - .02 + dz[0]), 'Body'); w.teil(quader(2 * X, h, .050, 'eiche', .012, 0, c).t(0, y, Z0 + .02 + dz[1]), 'Body'); [w.teil(quader(.050, h, Z1 - Z0 - .02, 'eiche', .012, 2, c).t(s * (X - .02) + s * dz[2], y, (Z0 + Z1) / 2), 'Body') for s in (1, -1)]
    w.teil(quader(2 * X - .02, .040, Z1 - Z0 - .02, 'eiche', .008, 0, DU).t(0, .080, (Z0 + Z1) / 2), 'Body')
    for s in (1, -1):
        for z in (Z0 + .005, Z1 - .005): w.teil(quader(.110, .455, .085, 'eisen', .014, 1, EI, kante=.6).t(s * (X - .035), .290, z), 'Body'); nieten(w, 'Body', [((s * (X - .035) + dx, y, z + np.sign(z) * .045), (0, 0, np.sign(z))) for dx, y in ((-.03, .11), (.03, .11), (-.03, .46), (.03, .46), (0, .285))], .0145); w.teil(reif((s * (X - .035), .080, z), (0, 1, 0), .058, .050, .012, GOLD, 12, .85), 'Body')
        w.teil(quader(.022, .060, Z1 - Z0 + .02, 'eisen', .006, 2, EI, kante=.6).t(s * (X + .012), .285, (Z0 + Z1) / 2), 'Body'); w.teil(rohr(spline([(s * (X + .030), .330, -.10), (s * (X + .062), .270, -.085), (s * (X + .070), .235, 0), (s * (X + .062), .270, .085), (s * (X + .030), .330, .10)], 4), .0165, 9, 'metall', GOLD), 'Body'); [w.teil(kugelteil((s * (X + .025), .335, z), (.022, .032, .032), GOLD, 9, 'metall'), 'Body') for z in (-.10, .10)]
    for y in (.205, .352): w.teil(quader(2 * X + .04, .030, .016, 'eisen', .005, 0, EI, kante=.6).t(0, y, Z1 + .010), 'Body')
    w.teil(quader(2 * X + .060, .052, .075, 'metall', .014, 0, GOLD).t(0, .492, Z1 - .012), 'Body'); w.teil(quader(2 * X + .060, .052, .070, 'metall', .014, 0, GOLD).t(0, .492, Z0 + .012), 'Body'); [w.teil(quader(.075, .052, Z1 - Z0 - .06, 'metall', .014, 2, GOLD).t(s * (X - .012), .492, (Z0 + Z1) / 2), 'Body') for s in (1, -1)]
    # Schloss mit Rautentafel
    w.teil(platte(np.array([(-.120, .100), (.120, .100), (.135, .0), (.085, -.120), (0, -.175), (-.085, -.120), (-.135, 0)]), .030, .008, 'metall', GOLD).t(0, .365, Z1 + .012), 'Body'); w.teil(platte(np.array([(-.090, .074), (.090, .074), (.100, .0), (.062, -.092), (0, -.132), (-.062, -.092), (-.100, 0)]), .012, .004, 'eisen', '#3a3c52').t(0, .365, Z1 + .040), 'Body'); q = V3(0, .372, Z1 + .058); w.teil(kugelteil(q, (.026, .026, .012), '#0a0508', 12), 'Body'); w.teil(platte(np.array([(-.010, 0), (.010, 0), (.020, -.070), (-.020, -.070)]), .008, .001, 'weiss', '#0a0508').t(*(q + V3(0, -.005, -.002))), 'Body'); w.teil(reif(q, (0, 0, 1), .030, .012, .007, GOLD, 14), 'Body')
    for s in (1, -1): a, c = stein((s * .062, .420, Z1 + .050), (0, 0, 1), (0, 1, 0), .013, .020, .012, LI2, GOLD); w.teil(a, 'Body', glut=LIG, rund=False, klein=True); w.teil(c, 'Body', rund=False, klein=True)
    # Deckel: gewölbte Bohlen auf Reifen; geschlossen gebaut, dann um das Scharnier geöffnet
    My, Mz, Ry, Rz = .520, (Z0 + Z1) / 2, .330, (Z1 - Z0) / 2 + .010; bo = lambda a, k=1.0: V3(0, My + np.sin(a) * Ry * k, Mz + np.cos(a) * Rz * k); nb = 8
    for i in range(nb): a = np.pi * (i + .5) / nb; p0, p1 = bo(np.pi * i / nb), bo(np.pi * (i + 1) / nb); br = np.linalg.norm(p1 - p0) * .97; m_ = (p0 + p1) / 2; n_ = norm(V3(0, np.sin(a) / Ry, np.cos(a) / Rz)); Q = np.stack([V3(1, 0, 0), n_, np.cross(V3(1, 0, 0), n_)], 1); w.teil(lm(quader(2 * X, .048, br, 'eiche', .012, 0, (HO, HH, '#b87448')[i % 3]).mat(Q).t(*(m_ - n_ * .018 + V3(0, r.uniform(-.003, .003), 0)))), 'Lid')
    for s in (1, -1):
        w.teil(lm(platte(np.array([(np.cos(a) * (Rz - .018), np.sin(a) * (Ry - .018)) for a in np.linspace(0, np.pi, 15)]), .040, .006, 'eiche', HO).r(0, 90, 0).t(s * (X - .02) - .02, My, Mz)), 'Lid')
        for x, d_, c in ((s * (X - .005), .030, GOLD), (s * .098, .020, EI)):
            A = np.array([bo(a, 1.035) + V3(x, 0, 0) for a in np.linspace(0, np.pi, 13)]); w.teil(lm(rohr(A, 1.0, 6, 'metall' if c == GOLD else 'eisen', c, quer=np.array([(-.042, -.012), (.042, -.012), (.042, .010), (.034, d_ * .75), (-.034, d_ * .75), (-.042, .010)]), up=(1, 0, 0))), 'Lid')
            nieten(w, 'Lid', [(L_(bo(a, 1.035 + d_ * 2.0) + V3(x, 0, 0)), ld((0, np.sin(a), np.cos(a)))) for a in np.linspace(.35, np.pi - .35, 6)], .0145)
        w.teil(lm(rohr([(s * (X - .06), .520, Z0 - .005), (s * (X - .20), .520, Z0 - .005)], .026, 10, 'eisen', EI)), 'Lid'); nieten(w, 'Lid', [(L_((s * x, .530, Z1 + .034)), ld((0, 0, 1))) for x in (.12, .24, .36, .48)], .0125)
    w.teil(lm(quader(2 * X + .070, .062, .080, 'metall', .016, 0, GOLD).t(0, .532, Z1 - .006)), 'Lid'); w.teil(lm(quader(2 * X + .060, .050, .060, 'metall', .014, 0, GOLD).t(0, .532, Z0 + .012)), 'Lid'); [w.teil(lm(quader(.080, .050, Z1 - Z0 - .08, 'metall', .014, 2, GOLD).t(s * (X - .010), .532, Mz)), 'Lid') for s in (1, -1)]; w.teil(lm(platte(np.array([(-.060, .030), (.060, .030), (.050, -.090), (0, -.125), (-.050, -.090)]), .026, .007, 'metall', GOLD).t(0, .540, Z1 + .052)), 'Lid'); a, c = stein(L_((0, .505, Z1 + .080)), ld((0, 0, 1)), ld((0, 1, 0)), .034, .052, .026, LI2, GOLD); w.teil(a, 'Lid', glut=LIG, rund=False); w.teil(c, 'Lid', rund=False)
    # Augen im Deckel: Höhlen, Wülste, bewegliche Augäpfel
    for s in (1, -1):
        a_ = .545; c = V3(s * .285, 0, 0) + bo(a_, 1.015); nv = norm(V3(0, np.sin(a_) / Ry, np.cos(a_) / Rz)); tv = norm(np.cross(nv, V3(1, 0, 0))) * (1 if np.cross(nv, V3(1, 0, 0))[1] > 0 else -1); auf = lambda x, a, k=1.05, s=s: bo(a, k) + V3(s * x, 0, 0); A = f'Auge{s}'; bl = ld(norm(V3(s * .14, .22, .97)))
        g.ei('Lid', L_(c - nv * .045), (.120, .092, .062), '#1c0a14', (-AUF - 34, 0, 0), .02); w.auge(A, L_(c - nv * .022), .098, bl, '#ffc020', '#2a0a04', '#fff0a8', gross=1.05, pup=.60, schlitz=.32, form=(1.12, .88), neig=-10, platt=.70, glut='#c88410')
        w.teil(lm(rohr([c + V3(np.cos(t) * .130, 0, 0) + tv * np.sin(t) * .100 + nv * .012 for t in np.linspace(0, TAU, 19)[:-1]], .021, 8, 'metall', GOLD, geschlossen=True)), 'Lid', eigen=130); nieten(w, 'Lid', [(L_(c + V3(np.cos(t) * .130, 0, 0) + tv * np.sin(t) * .100 + nv * .032), ld(nv)) for t in np.arange(6) * TAU / 6 + .5], .0105)
        w.teil(lm(rohr(spline([auf(.120, .78, 1.10), auf(.235, .98, 1.13), auf(.345, 1.08, 1.12), auf(.455, 1.02, 1.06)], 5), lambda t: .012 + .030 * np.sin(np.pi * min(1, .25 + t * .75)), 8, 'altholz', '#6a3c22')), 'Lid', eigen=120); [w.teil(lm(dorn(auf(.19 + .085 * i, 1.02 + .05 * min(i, 1), 1.12), auf(.20 + .115 * i, 1.30 + .02 * i, 1.24), .017, '#5a3420', '#d8a878', n=6, seg=3, stoff='altholz')), 'Lid', klein=i > 1) for i in range(3)]
    # Maul: Gaumen, Zahnfleisch, Schlund, Zunge
    g.quader('Body', (0, .300, Mz), (X - .055, .165, Rz - .065), .03, '#4a0c22', k=.02); g.kette('Body', [(0, .44, -.10, .115), (0, .50, -.04, .085)], FL, k=.05); g.ei('Body', (0, .500, -.22), (.17, .07, .13), '#12040a', None, .03, 1); g.kette('Body', [(-X + .075, .468, Z0 + .10, .036), (-X + .075, .474, Z1 - .080, .042), (0, .478, Z1 - .075, .044), (X - .075, .474, Z1 - .080, .042), (X - .075, .468, Z0 + .10, .036)], '#b03058', k=.02)
    g.ei('Lid', L_((0, .545, Mz)), (X - .065, .215, Rz - .055), '#4a0c22', (-AUF, 0, 0), .02); g.quader('Lid', L_((0, .400, Mz)), (.62, .135, .50), .01, FL, (-AUF, 0, 0), .02, 1); g.kette('Lid', [L_(p).tolist() + [q] for p, q in (((-X + .075, .548, Z0 + .10), .034), ((-X + .075, .545, Z1 - .080), .042), ((0, .545, Z1 - .075), .044), ((X - .075, .545, Z1 - .080), .042), ((X - .075, .548, Z0 + .10), .034))], '#b03058', k=.02)
    for i in range(5): z = Z0 + .16 + .11 * i; g.kette('Lid', [L_((x, .585 + .085 * np.cos(x * 3.1), z)).tolist() + [.016] for x in (-.40, -.2, 0, .2, .40)], '#c04068', k=.02)
    for i in range(11):   # vordere Zähne
        x = (i - 5) * .098; h_ = (.125, .070, .100, .062, .088)[abs(i - 5) % 5]; rr = .020 + h_ * .10
        if abs(i - 5) > 0: w.teil(dorn((x, .485, Z1 - .065), (x * 1.01, .485 + h_ * 1.05, Z1 - .035), rr, '#c8b48c', '#fffbe8', (0, 0, -.08), 7, 3, 'knochen', .7), 'Body')
        w.teil(lm(dorn((x + .049 * (1 if x <= 0 else -1), .528, Z1 - .060), (x + .049 * (1 if x <= 0 else -1), .528 - h_ * 1.15, Z1 - .025), rr, '#c8b48c', '#fffbe8', (0, 0, -.08), 7, 3, 'knochen', .7)), 'Lid')
    for s in (1, -1):
        for i in range(5): z = Z1 - .145 - .105 * i; h_ = (.080, .110, .064, .090, .058)[i]; w.teil(dorn((s * (X - .072), .480, z), (s * (X - .055), .480 + h_, z), .017 + h_ * .10, '#c8b48c', '#fffbe8', n=6, seg=3, stoff='knochen', ab=.7), 'Body'); w.teil(lm(dorn((s * (X - .072), .530, z - .05), (s * (X - .055), .530 - h_ * .9, z - .05), .016 + h_ * .09, '#c8b48c', '#fffbe8', n=6, seg=3, stoff='knochen', ab=.7)), 'Lid')
    z_.kette(['Zunge0', 'Zunge0', 'Zunge1', 'Zunge2'], [(0, .440, -.05, .085), (-.100, .530, .180, .105), (-.185, .540, .355, .108), (-.245, .385, .585, .100), (-.290, .275, .850, .058)], ZG, sx=1.0, sy=.42, k=.03); z_.kette(['Zunge2'], [(-.290, .275, .840, .055), (-.255, .262, .930, .012)], ZG, sy=.45, k=.02); z_.kette(['Zunge2'], [(-.290, .275, .840, .055), (-.355, .262, .915, .012)], ZG, sy=.45, k=.02)
    def zmal(P, C, N, g): n = S3.nz(P, 12, 5, 3); C = misch(C, '#7a1030', .7 * maske(np.abs(P[:, 0] - np.interp(P[:, 2], [-.05, .18, .355, .585, .85], [0, -.10, -.185, -.245, -.290]) + .01 * n), .016, .004) * maske(N[:, 1], -.1, .4)); C = misch(C, '#ff7a90', .5 * maske(N[:, 1] + .2 * n, .5, 1.0) * maske(P[:, 2], .1, .6)); return misch(C, '#7a1838', .6 * maske(-N[:, 1], .2, .8))
    z_.malen.append(zmal); g.malen.append(lambda P, C, N, g: C * (1 + .25 * S3.nz(P, 9, 5, 3)[:, None])); [w.teil(dorn((x, .505, z), (x * .98, .390, z + .01), .008, '#c0e8d0', '#f4fff8', n=5, seg=3, stoff='weiss'), 'Zunge0', klein=True) for x, z in ((-.09, .30), (-.22, .28))]
    # Tatzen mit Krallen
    for s in (1, -1):
        for z in (1, -1):
            kn = f'Tatze{s}{z}'; b.kette(kn, [(s * .430, .160, z * .260, .074), (s * .455, .085, z * .270 + .010, .066), (s * .460, .042, z * .270 + .035, .058)], '#5a2438', k=.02); [b.kette(kn, [(s * .460 + dx, .045, z * .270 + .050, .032), (s * .460 + dx * 1.35, .030, z * .270 + .105, .025)], '#7a3450', k=.012) for dx in (-.040, 0, .040)]
            for dx in (-.040, 0, .040): p = V3(s * .460 + dx * 1.4, .032, z * .270 + .115); w.teil(dorn(p, p + V3(dx * .2, -.026, .062), .016, '#c8b48c', '#fffbe8', (0, .16, 0), 6, 3, 'knochen'), kn)
    # Gold und Kristalle im Maul und auf dem Deckel
    for i in range(16): a = i * 2.4; q = .10 + .24 * ((i * 7) % 10) / 10; w.teil(dreh([(0, .006), (.034, .006), (.040, .009), (.043, .0), (.040, -.008), (0, -.008)], 9, 'metall', '#f4c050').r(r.uniform(-40, 40), 0, r.uniform(-40, 40)).t(np.cos(a) * q * 1.25, .478 + .012 * (i % 3), .02 + np.sin(a) * q * .75), 'Body', klein=i % 3 > 0)
    buschel(w, 'Lid', L_((-.43, .795, -.02)), ld((-.30, 1, -.1)), .155, .034, .55, 12, anzahl=6); buschel(w, 'Lid', L_((.40, .800, -.16)), ld((.35, 1, -.3)), .115, .026, .55, 13, anzahl=5); buschel(w, 'Body', (X + .005, .420, -.27), (1, .5, -.3), .095, .022, .5, 14, anzahl=4)
    w.fokus(L_((0, .66, .33)), .30, 1.3); truhe_bewegung(w); return w
