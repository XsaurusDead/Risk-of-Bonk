"""Bewegungen der Reifkronen-Kreaturen. Das Spiel spielt Angriffe 1,2-fach: Schlagmoment im Clip = Ausholzeit × 1,2 (Wolf 0,54 · Geist 0,60 · Laterne 0,90 · Skorpion 0,72 und 0,54)."""
import numpy as np
from bewegung import *
glocke = lambda p, m, b: np.exp(-((np.asarray(p) - m) / b) ** 2)
stufe = lambda p, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(p, float) - a) / (b - a), 0, 1))
rauf = lambda p, a, b, c, d: stufe(p, a, b) * (1 - stufe(p, c, d))


def haltung(w, name, T, L, k=1.0, frei=None):
    """posen() mit Längen im Maßstab k."""
    posen(w, name, T, [(t, {a: (tuple(np.array(b) * k) if (a.endswith('.pos') or a.startswith('Fuss:')) and not a.endswith(':k') else b) for a, b in p.items()}) for t, p in L], frei=frei)


def alle(w, clip, fn):
    """fn(Name) für jeden Knochen mit diesem Anfang."""
    for b in w.K:
        r = fn(b)
        if r is not None: w.dazu(clip, b, r)


# ------------------------------------------------------------------ Vierbeiner: Wolf (k = 1) und Fuchs (k = 0,49)
OHR = lambda x, z=0: {'Ohr1': (x, 0, z), 'Ohr-1': (x, 0, -z)}
def fuss(w, **a): return {'Fuss:' + w.F[1 if n[1] == '1' else -1, 0 if n[0] == 'v' else 1] + (':k' if n.endswith('k') else ''): v for n, v in a.items()}
NULL4 = {'Hip.pos': (0, 0, 0), 'Hip': (0, 0, 0), 'Chest': (0, 0, 0), 'Neck': (0, 0, 0), 'Head': (0, 0, 0), 'Jaw': (4, 0, 0), 'Tail0': (0, 0, 0), **OHR(0)}
def null4(w): n = (0, 0, 0); return {**NULL4, **fuss(w, v1=n, v2=n, h1=n, h2=n, v1k=0, v2k=0, h1k=0, h2k=0)}


def ruhe4(w, T, k, hecheln=4):
    leer(w, 'Idle', T); w.dehn('Idle', 'Chest', lambda p: (1 + .016 * sin(p * TAU * 2), 1 + .020 * sin(p * TAU * 2), 1 + .006 * sin(p * TAU * 2))); w.schieb('Idle', 'Hip', lambda p: (.012 * k * sin(p * TAU), k * (-.005 + .005 * sin(p * TAU * 2)), .006 * k * sin(p * TAU + 1))); w.dazu('Idle', 'Hip', lambda p: (.8 * sin(p * TAU * 2), 1.5 * sin(p * TAU), 1.2 * sin(p * TAU)))
    w.dazu('Idle', 'Neck', lambda p: (2.5 * sin(p * TAU * 2 + .4) + 9 * glocke(p, .56, .10), 9 * sin(p * TAU + .3), 2 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (2 * sin(p * TAU * 2 + .9) + 7 * glocke(p, .56, .08) + 2.5 * sin(p * TAU * 12) * glocke(p, .57, .05), 10 * sin(p * TAU) - 4 * sin(p * TAU * 2), 5 * sin(p * TAU + 1))); w.dazu('Idle', 'Jaw', lambda p: (4 + 2.5 * sin(p * TAU * hecheln), 0, 0)); w.dazu('Idle', 'Tail0', lambda p: (4 * sin(p * TAU * 2), 15 * sin(p * TAU * 2 + .5), 0))
    for s in (1, -1): w.dazu('Idle', f'Ohr{s}', lambda p, s=s: (18 * glocke(p, .34 - .08 * s, .022) + 10 * glocke(p, .40 - .08 * s, .016), 0, s * 16 * glocke(p, .74 + .1 * s, .03)))
    ik(w, 'Idle')


def trab(w, name, T, schritt, hub, k, wipp=.020, kopf=8, stand=.5):
    def lauf(p):
        w.schieb(name, 'Hip', lambda p: (.008 * k * sin(p * TAU), k * (wipp * cos(p * TAU * 2 - .5) - .012), .010 * k * sin(p * TAU * 2))); w.dazu(name, 'Hip', lambda p: (2.2 * sin(p * TAU * 2 + .6), 5 * sin(p * TAU), 3.5 * sin(p * TAU + .4))); w.dazu(name, 'Chest', lambda p: (2 * sin(p * TAU * 2 + 1.4), -8 * sin(p * TAU), -3 * sin(p * TAU + .4))); w.dazu(name, 'Neck', lambda p: (kopf - 4 * sin(p * TAU * 2 + .2), 2 * sin(p * TAU), 0)); w.dazu(name, 'Head', lambda p: (-kopf * .5 + 4 * sin(p * TAU * 2 - .5), 3 * sin(p * TAU), -2 * sin(p * TAU)))
        w.dazu(name, 'Jaw', lambda p: (8 + 5 * sin(p * TAU * 2), 0, 0)); w.dazu(name, 'Tail0', lambda p: (-1 + 5 * sin(p * TAU * 2), 11 * sin(p * TAU), 0)); [w.dazu(name, f'Ohr{s}', lambda p: (-20 + 8 * sin(p * TAU * 2), 0, 0)) for s in (1, -1)]
    F = w.F; gang(w, name, T, schritt * k, hub * k, {F[1, 0]: 0, F[-1, 1]: .04, F[-1, 0]: .5, F[1, 1]: .54}, stand, 40, lauf=lauf, zeh=.15 * k)


def galopp(w, name, T, schritt, hub, k):
    def lauf(p):
        w.schieb(name, 'Hip', lambda p: (0, k * (.045 * sin(p * TAU - .4) + .010), .02 * k * sin(p * TAU))); w.dazu(name, 'Hip', lambda p: (11 * sin(p * TAU + 1.2), 0, 2 * sin(p * TAU))); w.dazu(name, 'Chest', lambda p: (-15 * sin(p * TAU + .7), 0, 0)); w.dazu(name, 'Neck', lambda p: (10 + 6 * sin(p * TAU + 2.0), 0, 0)); w.dazu(name, 'Head', lambda p: (-8 - 6 * sin(p * TAU + 1.6), 0, 0)); w.dazu(name, 'Jaw', lambda p: (10 + 5 * sin(p * TAU), 0, 0)); w.dazu(name, 'Tail0', lambda p: (6 + 11 * sin(p * TAU + 2.4), 5 * sin(p * TAU), 0)); [w.dazu(name, f'Ohr{s}', lambda p: (-34 + 8 * sin(p * TAU), 0, 0)) for s in (1, -1)]
    F = w.F; gang(w, name, T, schritt * k, hub * k, {F[1, 1]: .0, F[-1, 1]: .10, F[1, 0]: .50, F[-1, 0]: .62}, .38, 48, lauf=lauf, zeh=.15 * k)


def tod4(w, T, k, H=.17):
    f = T / 1.4; S_ = lambda *L: [(t * f, p) for t, p in L]
    haltung(w, 'Death', T, S_((0, {}), (.12, {'Hip.pos': (0, .02, -.09), 'Hip': (-9, 6, 4), 'Neck': (-14, 8, 6), 'Head': (-16, 10, 8), 'Jaw': (34, 0, 0), **OHR(-45)}), (.44, {'Hip.pos': (0, -.20, -.05), 'Hip': (7, 4, 6), 'Chest': (5, 0, 0), 'Neck': (10, 6, 8), 'Head': (12, 8, 8), 'Jaw': (18, 0, 0), 'Tail0': (2, 18, 0)}), (.78, {'Root': (0, 0, -86), 'Root.pos': (-.18, H, 0), 'Hip.pos': (0, -.10, 0), 'Hip': (0, 0, 0), 'Chest': (0, 0, -4), 'Neck': (4, 0, -12), 'Head': (4, 0, -10), 'Jaw': (24, 0, 0)}), (.90, {'Root': (0, 0, -80), 'Root.pos': (-.18, H + .03, 0), 'Neck': (2, 0, -2), 'Head': (0, 0, -4)}), (1.05, {'Root': (0, 0, -88), 'Root.pos': (-.18, H, 0), 'Neck': (8, 0, -12), 'Head': (8, 0, -8), 'Jaw': (15, 0, 0), 'Tail0': (-12, -8, 0)}), (1.4, {'Root': (0, 0, -88), 'Root.pos': (-.18, H, 0), 'Neck': (12, 0, -13), 'Head': (10, 0, -9), 'Jaw': (11, 0, 0), 'Tail0': (-16, -8, 0), **OHR(-20)})), k, frei=[(0, 0), (.44 * f, 0), (.72 * f, 1), (T, 1)])


def sprung(w, name, T, k, t0, t1, t2):
    """Sprungangriff: ducken, Absprung bei t0, Biss bei t1, Landung bei t2."""
    n = (0, 0, 0); haltung(w, name, T, [(0, {}), (t0 * .74, {'Hip.pos': (0, -.13, -.13), 'Hip': (6, 0, 0), 'Chest': (6, 0, 0), 'Neck': (10, 0, 0), 'Head': (-12, 0, 0), 'Jaw': (14, 0, 0), 'Tail0': (10, 0, 0), **OHR(-38)}), (t0, {'Hip.pos': (0, -.15, -.16), 'Hip': (8, 0, 0), 'Chest': (7, 0, 0), 'Neck': (12, 0, 0), 'Head': (-15, 0, 0), 'Jaw': (22, 0, 0), **OHR(-42), **fuss(w, v1=n, v2=n, h1=n, h2=n)}),
        (t0 * .62 + t1 * .38, {'Hip.pos': (0, .06, .12), 'Hip': (-20, 0, 0), 'Chest': (-8, 0, 0), 'Neck': (9, 0, 0), 'Head': (6, 0, 0), 'Jaw': (40, 0, 0), 'Tail0': (18, 0, 0), **OHR(-46), **fuss(w, v1=(-.02, .70, .50), v2=(.02, .60, .44), h1=(0, 0, -.08), h2=(0, 0, -.08), v1k=-62, v2k=-56, h1k=46, h2k=46)}), (t1, {'Hip.pos': (0, .13, .26), 'Hip': (-8, 0, 0), 'Chest': (6, 0, 0), 'Neck': (-2, 0, 0), 'Head': (-12, 0, 0), 'Jaw': (46, 0, 0), 'Tail0': (10, 0, 0), **fuss(w, v1=(-.03, .47, .70), v2=(.03, .40, .66), h1=(0, .30, -.34), h2=(0, .24, -.38), v1k=-42, v2k=-36, h1k=72, h2k=72)}),
        (t1 * .62 + t2 * .38, {'Hip.pos': (0, .10, .30), 'Hip': (6, 0, 0), 'Chest': (10, 0, 0), 'Neck': (12, 6, 8), 'Head': (16, 6, 8), 'Jaw': (1, 0, 0), **fuss(w, v1=(0, .14, .40), v2=(0, .11, .37), h1=(0, .16, .12), h2=(0, .18, .12), v1k=8, v2k=8, h1k=30, h2k=30)}), (t2, {'Hip.pos': (0, -.09, .22), 'Hip': (7, 0, 0), 'Chest': (4, 0, 0), 'Neck': (8, -8, -8), 'Head': (6, -8, -10), 'Jaw': (3, 0, 0), 'Tail0': (4, 0, 0), **OHR(-22), **fuss(w, v1=(0, 0, .24), v2=(0, 0, .21), h1=(0, 0, .14), h2=(0, 0, .14), v1k=0, v2k=0, h1k=0, h2k=0)}), (T, null4(w))], k)


def wolf_bewegung(w):
    w.boden = [('Death', .5), ('Attack', 2)]; k = 1.0; n0 = null4(w); n = (0, 0, 0); ruhe4(w, 2.8, k, 5); trab(w, 'Move', .72, .225, .125, k)
    sprung(w, 'Attack', 1.3, k, .54, .84, 1.12)
    haltung(w, 'Attack2', 1.2, [(0, {}), (.40, {'Hip.pos': (-.05, -.05, -.12), 'Hip': (-8, 16, -3), 'Chest': (-4, 12, -3), 'Neck': (0, 12, 6), 'Head': (0, 12, 8), 'Jaw': (20, 0, 0), 'Tail0': (0, -26, 0), **OHR(-35), **fuss(w, v1=(.07, .28, .08), v1k=-40)}), (.54, {'Hip.pos': (-.06, -.04, -.13), 'Hip': (-11, 19, -4), 'Head': (0, 16, 10), 'Jaw': (28, 0, 0), **fuss(w, v1=(.12, .40, .10), v1k=-54)}),
        (.70, {'Hip.pos': (.05, -.05, .18), 'Hip': (3, -14, 5), 'Chest': (6, -16, 4), 'Neck': (6, -8, 0), 'Head': (4, -12, -8), 'Jaw': (32, 0, 0), 'Tail0': (0, 30, 0), **fuss(w, v1=(-.28, .13, .38), v1k=20)}), (.86, {'Hip.pos': (.04, -.08, .17), 'Hip': (4, -10, 4), 'Head': (10, 10, 8), 'Jaw': (3, 0, 0), **fuss(w, v1=(-.18, 0, .22), v1k=0)}), (1.2, n0)], k)
    # Geheul: einatmen, Kopf in den Nacken, Kehle bebt, ausklingen
    leer(w, 'Howl', 2.0); H = lambda p: rauf(p, .16, .36, .74, .95); V_ = lambda p: rauf(p, .32, .40, .70, .82); w.schieb('Howl', 'Hip', lambda p: (0, -.10 * H(p) - .03 * glocke(p, .13, .07), -.06 * H(p))); w.dazu('Howl', 'Hip', lambda p: (-13 * H(p) + 5 * glocke(p, .13, .07), 0, 0)); w.dazu('Howl', 'Chest', lambda p: (-5 * H(p) + 4 * glocke(p, .13, .07), 0, 0)); w.dehn('Howl', 'Chest', lambda p: (1 + .07 * rauf(p, .10, .32, .40, .85), 1 + .06 * rauf(p, .10, .32, .40, .85), 1))
    w.dazu('Howl', 'Neck', lambda p: (12 * glocke(p, .13, .07) - 30 * H(p) + 1.6 * sin(p * TAU * 9) * V_(p), 5 * sin(p * TAU * 2) * H(p), 0)); w.dazu('Howl', 'Head', lambda p: (12 * glocke(p, .13, .07) - 34 * H(p) + 2.0 * sin(p * TAU * 11) * V_(p), 6 * sin(p * TAU * 2 - .5) * H(p), 3 * sin(p * TAU * 2) * H(p))); w.dazu('Howl', 'Jaw', lambda p: (4 + 24 * V_(p) + 3 * sin(p * TAU * 14) * V_(p), 0, 0)); w.dazu('Howl', 'Tail0', lambda p: (22 * H(p) + 3 * sin(p * TAU * 4) * H(p), 0, 0)); [w.dazu('Howl', f'Ohr{s}', lambda p, s=s: (-38 * H(p), 0, -s * 8 * H(p))) for s in (1, -1)]; ik(w, 'Howl')
    haltung(w, 'Hit', .4, [(0, {}), (.09, {'Hip.pos': (.02, -.06, -.12), 'Hip': (-4, -8, 6), 'Chest': (-4, 0, 3), 'Neck': (-10, 12, -8), 'Head': (-10, 10, -10), 'Jaw': (26, 0, 0), 'Tail0': (16, 10, 0), **OHR(-45)}), (.4, n0)], k); tod4(w, 1.4, k)


def fuchs_bewegung(w):
    w.boden = [('Death', .5), ('Attack', 2)]; k = .49; n0 = null4(w); ruhe4(w, 3.0, k, 6); trab(w, 'Walk', .9, .215, .10, k, .012, 5, .58); galopp(w, 'Gallop', .45, .34, .16, k); galopp(w, 'Move', .45, .34, .16, k)
    # Fressen: schnuppern, Schnauze in den Schnee, kauen, kurz aufhorchen
    leer(w, 'Eating', 3.0); H = lambda p: rauf(p, .04, .20, .60, .72) + rauf(p, .78, .86, .92, .99) * .75; w.schieb('Eating', 'Hip', lambda p: (0, -.030 * H(p), .012 * H(p))); w.dazu('Eating', 'Hip', lambda p: (7 * H(p), 0, 0)); w.dazu('Eating', 'Chest', lambda p: (13 * H(p), 2 * sin(p * TAU * 2), 0)); w.dazu('Eating', 'Neck', lambda p: (44 * H(p) + 2 * sin(p * TAU * 8) * H(p), 5 * sin(p * TAU * 3) * H(p) + 14 * glocke(p, .74, .05), 0)); w.dazu('Eating', 'Head', lambda p: (8 * H(p) + 5 * sin(p * TAU * 8 + .5) * H(p), 4 * sin(p * TAU * 3 + 1) * H(p) + 16 * glocke(p, .74, .05), 4 * sin(p * TAU * 4) * H(p) + 9 * glocke(p, .74, .05)))
    w.dazu('Eating', 'Jaw', lambda p: (3 + 11 * np.maximum(0, sin(p * TAU * 10)) * np.clip(H(p) * 1.4, 0, 1) + 6 * np.maximum(0, sin(p * TAU * 12)) * glocke(p, .73, .05), 0, 0)); w.dazu('Eating', 'Tail0', lambda p: (8 * H(p), 16 * sin(p * TAU * 2), 0)); [w.dazu('Eating', f'Ohr{s}', lambda p, s=s: (14 * glocke(p, .74, .04) - 8 * H(p), 0, s * 14 * glocke(p, .36 + .08 * s, .03))) for s in (1, -1)]; ik(w, 'Eating')
    sprung(w, 'Attack', .6, k, .20, .34, .47)
    haltung(w, 'Hit', .4, [(0, {}), (.09, {'Hip.pos': (.02, -.06, -.12), 'Hip': (-4, -8, 6), 'Neck': (-10, 12, -8), 'Head': (-10, 10, -10), 'Jaw': (24, 0, 0), 'Tail0': (16, 10, 0), **OHR(-45)}), (.4, n0)], k); tod4(w, 1.0, k, .15)
    for c in ('Idle', 'Eating'):
        for s in (1, -1): w.dehn(c, f'Eye{s}', lambda p: (1, 1 - .9 * glocke(p, .29, .012) - .9 * glocke(p, .71, .012), 1))
    for s in (1, -1): w.dehn('Death', f'Eye{s}', lambda p: (1, 1 - .82 * stufe(p, .55, .8), 1))


# ------------------------------------------------------------------ Eisskorpion: Attack = Eisdorn spucken (Schuss bei 0,72), Pinch = anspringen und zwicken (Absprung 0,54, Biss um 0,95, Landung 1,14)
def skorpion_bewegung(w):
    w.boden = [('Death', .55), ('Pinch', 2)]; B = {(s, i): f'Knee{s}{i}' for s in (1, -1) for i in range(4)}; G = [f'Tail{i}' for i in range(6)]
    schw = lambda *a: {b: (x, 0, 0) for b, x in zip(G, a)}; zu = lambda a: {'Finger1': (0, a, 0), 'Finger-1': (0, -a, 0)}; ki = lambda a: {'Kiefer1': (0, a, 0), 'Kiefer-1': (0, -a, 0)}
    arm = lambda ax, ay, ex=0, ey=0, px=0, py=0: {k: v for s in (1, -1) for k, v in ((f'Arm{s}', (ax, s * ay, 0)), (f'Elle{s}', (ex, s * ey, 0)), (f'Pincer{s}', (px, s * py, 0)))}
    f = lambda vorn=(0, 0, 0), mitte=(0, 0, 0), hinten=(0, 0, 0): {'Fuss:' + B[s, i]: (s * v[0], v[1], v[2]) for s in (1, -1) for i, v in ((3, vorn), (2, mitte), (1, mitte), (0, hinten))}
    N0 = {'Hip.pos': (0, 0, 0), 'Hip': (0, 0, 0), **schw(0, 0, 0, 0, 0, 0), **zu(0), **ki(0), **arm(0, 0), **f()}
    # Stand: Atmen, Schweif wiegt wie eine Schlange, Scheren öffnen und schließen, einzelne Beine setzen nach
    leer(w, 'Idle', 2.4); w.schieb('Idle', 'Hip', lambda p: (.012 * sin(p * TAU), .012 * sin(p * TAU * 2) - .006, 0)); w.dazu('Idle', 'Hip', lambda p: (1.5 * sin(p * TAU * 2 + 1), 2.5 * sin(p * TAU), 1.5 * sin(p * TAU + .7)))
    for i, b in enumerate(G): w.dazu('Idle', b, lambda p, i=i: ((2.2 + .5 * i) * sin(p * TAU * 2 - .5 * i), (3 + .6 * i) * sin(p * TAU - .55 * i), 0))
    for s in (1, -1): w.dazu('Idle', f'Arm{s}', lambda p, s=s: (3 * sin(p * TAU * 2 + s), s * 5 * sin(p * TAU + .8 * s), 0)); w.dazu('Idle', f'Pincer{s}', lambda p, s=s: (3 * sin(p * TAU * 2 + 1.4), s * 4 * sin(p * TAU + 1), 0)); w.dazu('Idle', f'Finger{s}', lambda p, s=s: (0, s * (20 * rauf(p, .22 + .3 * (s < 0), .34 + .3 * (s < 0), .36 + .3 * (s < 0), .41 + .3 * (s < 0)) + 3 * sin(p * TAU * 2)), 0)); w.dazu('Idle', f'Kiefer{s}', lambda p, s=s: (5 * sin(p * TAU * 5 + s), s * 8 * sin(p * TAU * 5), 0))
    p = np.linspace(0, 1, len(w.clips['Idle']['t'])); ik(w, 'Idle', {B[s, i]: np.stack([.03 * s * glocke(p, .10 + .21 * i + .10 * (s > 0), .032), .09 * glocke(p, .10 + .21 * i + .10 * (s > 0), .030), 0 * p], 1) for s in (1, -1) for i in range(4)})
    def lauf(p):
        w.schieb('Move', 'Hip', lambda p: (.015 * sin(p * TAU), .014 * sin(p * TAU * 2), 0)); w.dazu('Move', 'Hip', lambda p: (2 * sin(p * TAU * 2), 4 * sin(p * TAU), 2.5 * cos(p * TAU)))
        for i, b in enumerate(G): w.dazu('Move', b, lambda p, i=i: (2.5 * sin(p * TAU * 2 - .5 * i), -4 * sin(p * TAU - .5 * i), 0))
        for s in (1, -1): w.dazu('Move', f'Arm{s}', lambda p, s=s: (-4 + 4 * sin(p * TAU * 2 + s), s * 7 * sin(p * TAU + .5 * s), 0)); w.dazu('Move', f'Finger{s}', lambda p, s=s: (0, s * (8 + 7 * sin(p * TAU * 2 + s)), 0)); w.dazu('Move', f'Kiefer{s}', lambda p, s=s: (0, s * 7 * sin(p * TAU * 3), 0))
    gang(w, 'Move', .8, .155, .15, {B[s, i]: (0 if (i % 2 == 0) == (s > 0) else .5) + .04 * i for s in (1, -1) for i in range(4)}, .55, 0, lauf=lauf)
    posen(w, 'Attack', 1.25, [(0, {}), (.42, {'Hip.pos': (0, -.07, -.10), 'Hip': (-7, 0, 0), **schw(-19, -11, -1, 9, 14, -2), **arm(-14, 16, -8, 8), **zu(20), **ki(22), **f((.04, 0, .03))}), (.66, {'Hip.pos': (0, -.09, -.13), 'Hip': (-9, 0, 0), **schw(-25, -14, -1, 12, 19, -4), **arm(-18, 20, -10, 10), **zu(26), **ki(28)}),
        (.76, {'Hip.pos': (0, .02, .13), 'Hip': (8, 0, 0), **schw(17, 15, 14, 12, 6, -28), **arm(6, 12, 4, 4), **zu(8), **ki(-4)}), (.90, {'Hip.pos': (0, .0, .10), 'Hip': (5, 0, 0), **schw(10, 9, 9, 8, 6, -12), **zu(4)}), (1.25, N0)])
    posen(w, 'Pinch', 1.35, [(0, {}), (.36, {'Hip.pos': (0, -.13, -.13), 'Hip': (-6, 0, 0), **schw(-7, -5, -5, -5, -4, -6), **arm(-12, 24, -8, 14, -4, 6), **zu(30), **ki(18), **f((0, 0, 0))}), (.54, {'Hip.pos': (0, -.17, -.17), 'Hip': (-8, 0, 0), **schw(-9, -7, -7, -6, -5, -8), **arm(-16, 28, -10, 16, -5, 8), **zu(36), **ki(24), **f()}),
        (.72, {'Hip.pos': (0, .10, .10), 'Hip': (-14, 0, 0), **schw(8, 6, 6, 5, 4, 4), **arm(-10, 22, -6, 10), **zu(38), **f((-.04, .26, .04), (-.05, .20, -.08), (-.03, .12, -.16))}), (.92, {'Hip.pos': (0, .06, .15), 'Hip': (3, 0, 0), **schw(12, 10, 9, 8, 6, 6), **arm(4, -14, 2, -14, 0, -4), **zu(-13), **ki(-6), **f((-.05, .22, .10), (-.05, .16, .02), (-.03, .14, -.08))}), (1.0, {**arm(5, -10, 3, -12), **zu(-8)}),
        (1.14, {'Hip.pos': (0, -.13, .12), 'Hip': (6, 0, 0), **schw(-6, -5, -5, -4, -4, -4), **arm(6, -4, 4, -6), **zu(-12), **f((.03, 0, .06), (.03, 0, .04), (.03, 0, .03))}), (1.35, N0)])
    posen(w, 'Hit', .4, [(0, {}), (.09, {'Hip.pos': (0, -.10, -.10), 'Hip': (-10, 8, 6), **schw(-9, -7, -9, -9, -9, -12), **arm(-16, 16, -8, 6), **zu(28), **ki(20), **f((.05, .06, -.02))}), (.4, N0)])
    kr = lambda t, y: {'Fuss:' + B[k]: tuple(np.array([-w.beine[B[k]]['e'][0] * t, y, (-w.beine[B[k]]['e'][2] * .8) * t])) for k in B}
    posen(w, 'Death', 1.3, [(0, {}), (.12, {'Hip.pos': (0, .07, -.06), 'Hip': (-14, 0, 9), **schw(-14, -10, -10, -10, -8, -10), **arm(-24, 26, -10, 8), **zu(36), **kr(-.05, .07)}), (.40, {'Hip.pos': (0, -.14, -.02), 'Hip': (7, 6, -12), **schw(10, 8, 6, 6, 4, 10), **arm(12, 6), **zu(14), **kr(-.06, .02)}), (.66, {'Hip.pos': (0, -.16, 0), 'Hip': (2, 8, -6), **schw(-22, -20, -16, 4, 8, 14), **arm(10, 14, 6, 0), **zu(24), **kr(.16, .10)}),
        (.90, {'Hip.pos': (0, -.23, 0), 'Hip': (0, 8, 5), **schw(-46, -38, -36, -20, -4, 4), **arm(12, 18, 6, 4), **zu(6), **ki(10), **kr(.30, .16)}), (1.02, {'Hip.pos': (0, -.21, 0), 'Hip': (0, 8, 4), **schw(-41, -32, -30, -18, -4, 0), **kr(.34, .20)}), (1.3, {'Hip.pos': (0, -.23, 0), 'Hip': (0, 8, 5), **schw(-46, -37, -37, -24, -10, -8), **arm(13, 20, 6, 6), **zu(2), **kr(.36, .17)})])


# ------------------------------------------------------------------ Schneegeist: Cast = aufladen (0 bis 0,60), Attack = Sturzflug mit Krallenhieben (beginnt ausgeholt, Hiebe bei 0,34 und 0,62)
WINKEL = [(np.sin(a), np.cos(a)) for a in np.arange(8) * TAU / 8 + np.pi / 2]
def bahnen(g, name='Veil', f=1.0): return {f'{name}{i}': (-z * g * f, 0, x * g * f) for i, (x, z) in enumerate(WINKEL)}
def kreisen(w, clip, n, wipp=.03):
    """Splitterkranz: sechszählig, darum läuft jede Schleife nahtlos (n × 60 Grad)."""
    w.dazu(clip, 'Kranz', lambda p: (5 * sin(p * TAU), 60 * n * p, 5 * cos(p * TAU))); w.schieb(clip, 'Kranz', lambda p: (0, wipp * sin(p * TAU * 2), 0))


def geist_bewegung(w):
    w.boden = [('Death', .5, .03), ('Cast', 2), ('Move', 2)]; A = lambda a, y, z, e=0, h=0, f=0: {k: v for s in (1, -1) for k, v in ((f'Arm{s}', (a, s * y, s * z)), (f'Elle{s}', (e, 0, 0)), (f'Hand{s}', (h, 0, 0)), (f'Finger{s}', (f, 0, 0)))}; n = (0, 0, 0)
    leer(w, 'Idle', 3.2); w.schieb('Idle', 'Root', lambda p: (.04 * sin(p * TAU), .05 + .05 * sin(p * TAU * 2), .02 * cos(p * TAU))); w.dazu('Idle', 'Hip', lambda p: (3 * sin(p * TAU * 2 + 1), 5 * sin(p * TAU + .5), 3 * sin(p * TAU))); w.dehn('Idle', 'Hip', lambda p: (1 + .012 * sin(p * TAU * 2), 1 + .016 * sin(p * TAU * 2), 1 + .012 * sin(p * TAU * 2))); w.dazu('Idle', 'Head', lambda p: (3 * sin(p * TAU * 2 + .5) + 8 * glocke(p, .60, .07), 12 * sin(p * TAU), 7 * sin(p * TAU + 1.2) + 10 * glocke(p, .62, .06))); w.dazu('Idle', 'Kiefer', lambda p: (4 + 4 * sin(p * TAU * 2) + 12 * glocke(p, .60, .05), 0, 0))
    for s in (1, -1): w.dazu('Idle', f'Arm{s}', lambda p, s=s: (5 * sin(p * TAU * 2 + s * .7) - 4, 0, s * (4 + 5 * sin(p * TAU * 2 + .8)))); w.dazu('Idle', f'Elle{s}', lambda p, s=s: (6 * sin(p * TAU * 2 + 1.4 + s * .5) - 4, s * 6 * sin(p * TAU), 0)); w.dazu('Idle', f'Hand{s}', lambda p, s=s: (10 * sin(p * TAU * 2 + 2.2 + s), 0, s * 8 * sin(p * TAU + 1))); w.dazu('Idle', f'Finger{s}', lambda p, s=s: (16 + 16 * sin(p * TAU * 3 + s), 0, 0))
    for i, (x, z) in enumerate(WINKEL): w.dazu('Idle', f'Veil{i}', lambda p, i=i, x=x, z=z: (-z * 6 * sin(p * TAU * 2 - i * TAU / 8), 0, x * 6 * sin(p * TAU * 2 - i * TAU / 8)))
    kreisen(w, 'Idle', 2)
    leer(w, 'Move', 1.2); w.schieb('Move', 'Root', lambda p: (.03 * sin(p * TAU), .04 + .04 * sin(p * TAU * 2), 0)); w.dazu('Move', 'Hip', lambda p: (15 + 3 * sin(p * TAU * 2), 4 * sin(p * TAU), 5 * sin(p * TAU + .6))); w.dazu('Move', 'Head', lambda p: (-13 + 3 * sin(p * TAU * 2 - .6), -3 * sin(p * TAU), -4 * sin(p * TAU + .6))); w.dazu('Move', 'Kiefer', lambda p: (7 + 5 * sin(p * TAU * 2), 0, 0))
    for s in (1, -1): w.dazu('Move', f'Arm{s}', lambda p, s=s: (14 + 12 * sin(p * TAU + (s < 0) * np.pi), 0, s * (8 + 5 * sin(p * TAU * 2)))); w.dazu('Move', f'Elle{s}', lambda p, s=s: (-10 + 12 * sin(p * TAU + (s < 0) * np.pi - .6), 0, 0)); w.dazu('Move', f'Finger{s}', lambda p, s=s: (22 + 12 * sin(p * TAU * 2 + s), 0, 0))
    for i, (x, z) in enumerate(WINKEL): w.dazu('Move', f'Veil{i}', lambda p, i=i, x=x, z=z: (22 - z * 6 * sin(p * TAU * 2 - i * .8), 0, x * 9 * sin(p * TAU * 2 - i * .8)))
    kreisen(w, 'Move', 1)
    b = lambda g, zug=0: {k: (v[0] + zug, 0, v[2]) for k, v in bahnen(g).items()}
    posen(w, 'Cast', 1.3, [(0, {}), (.30, {'Root.pos': (0, .12, -.10), 'Hip': (-10, 0, 0), 'Head': (12, 0, 0), 'Kiefer': (2, 0, 0), **A(-34, -10, 44, -46, -20, 30), **b(10)}), (.58, {'Root.pos': (0, .18, -.17), 'Hip': (-17, 0, 0), 'Head': (6, 0, 0), 'Kiefer': (10, 0, 0), **A(-52, -16, 58, -64, -34, 44), **b(16)}), (.72, {'Root.pos': (0, .06, .14), 'Hip': (18, 0, 0), 'Head': (-14, 0, 0), 'Kiefer': (38, 0, 0), **A(-62, 10, 10, -6, 16, -14), **b(8, 26)}), (.92, {'Root.pos': (0, .05, .13), 'Hip': (15, 0, 0), 'Head': (-12, 4, 3), 'Kiefer': (32, 0, 0), **A(-56, 12, 14, -8, 12, -8)}), (1.3, {'Root.pos': n, 'Hip': n, 'Head': n, 'Kiefer': n, **A(0, 0, 0), **b(0)})]); kreisen(w, 'Cast', 3)
    aus = {'Root.pos': (0, .16, -.12), 'Hip': (-14, 0, 0), 'Head': (4, 0, 0), 'Kiefer': (12, 0, 0), **A(-50, -16, 54, -58, -30, 40), **b(14)}
    posen(w, 'Attack', 1.5, [(0, aus), (.16, {'Root.pos': (0, .05, .10), 'Hip': (34, 0, 0), 'Head': (-26, 0, 0), 'Kiefer': (40, 0, 0), **A(-86, 6, 34, -20, -22, 10), **b(4, 34)}), (.26, {'Root.pos': (0, .03, .14), 'Hip': (40, -14, -5), 'Head': (-32, 8, 0), 'Arm1': (-128, 20, 30), 'Elle1': (-30, 0, 0), 'Hand1': (-34, 0, 0), 'Finger1': (0, 0, 0), 'Arm-1': (-64, 0, -30), 'Elle-1': (-24, 0, 0), **b(4, 40)}), (.36, {'Hip': (42, 16, 6), 'Head': (-32, -10, 0), 'Arm1': (-48, -34, -8), 'Elle1': (-6, 0, 0), 'Hand1': (24, 0, 0), 'Finger1': (34, 0, 0), 'Arm-1': (-104, -14, -36), 'Elle-1': (-40, 0, 0), 'Hand-1': (-24, 0, 0)}),
        (.52, {'Hip': (42, 20, 6), 'Head': (-32, -14, 0), 'Arm1': (-44, -26, 6), 'Arm-1': (-132, -20, -30), 'Elle-1': (-34, 0, 0), 'Hand-1': (-36, 0, 0), 'Finger-1': (0, 0, 0)}), (.64, {'Hip': (42, -16, -6), 'Head': (-32, 10, 0), 'Kiefer': (34, 0, 0), 'Arm-1': (-48, 34, 8), 'Elle-1': (-6, 0, 0), 'Hand-1': (24, 0, 0), 'Finger-1': (34, 0, 0), 'Arm1': (-70, 0, 22), 'Hand1': (0, 0, 0)}), (.90, {'Root.pos': (0, .03, .12), 'Hip': (36, -4, 0), 'Head': (-28, 0, 0), 'Kiefer': (20, 0, 0), **A(-72, 4, 24, -18, -6, 18), **b(4, 34)}), (1.20, {'Root.pos': (0, .06, .06), 'Hip': (20, 0, 0), 'Head': (-14, 0, 0), 'Kiefer': (8, 0, 0), **A(-24, 0, 16, -14, 0, 20), **b(6, 14)}), (1.5, {'Root.pos': n, 'Hip': n, 'Head': n, 'Kiefer': n, **A(0, 0, 0), **b(0)})]); kreisen(w, 'Attack', 3)
    posen(w, 'Hit', .4, [(0, {}), (.09, {'Root.pos': (0, .06, -.15), 'Hip': (-20, 14, 7), 'Head': (-16, -16, 12), 'Kiefer': (30, 0, 0), **A(-26, 0, 38, -20, -20, -10), **b(16)}), (.4, {'Root.pos': n, 'Hip': n, 'Head': n, 'Kiefer': n, **A(0, 0, 0), **b(0)})]); kreisen(w, 'Hit', 1)
    posen(w, 'Death', 1.4, [(0, {}), (.14, {'Root.pos': (0, .14, -.12), 'Hip': (-22, 0, 0), 'Head': (-26, 0, 10), 'Kiefer': (44, 0, 0), **A(-60, 0, 62, -30, -30, -12), **b(20)}), (.46, {'Root.pos': (0, .12, -.06), 'Root': (0, 70, 0), 'Hip': (10, 0, 6), 'Head': (14, 10, -10), 'Kiefer': (30, 0, 0), **A(-140, 0, 34, -20, 10, 30), **b(6)}), (.80, {'Root.pos': (0, -.62, 0), 'Root': (0, 100, 0), 'Hip': (30, 0, 6), 'Hip.scl': (1.05, .92, 1.05), 'Head': (30, 0, 8), 'Kiefer': (14, 0, 0), **A(-60, 0, 40, -10, 20, 40), **b(74)}),
        (1.02, {'Root.pos': (0, -.84, .04), 'Root': (0, 106, 0), 'Hip': (62, 0, 9), 'Hip.scl': (1.10, .76, 1.10), 'Head': (32, 10, 12), **A(-96, 0, 34, 14, 26, 46), **b(96)}), (1.4, {'Root.pos': (0, -.92, .06), 'Root': (0, 108, 0), 'Hip': (76, 0, 10), 'Hip.scl': (1.14, .62, 1.14), 'Head': (22, 16, 14), 'Kiefer': (8, 0, 0), **A(-112, 0, 40, 10, 20, 34), **b(100)})]); w.dazu('Death', 'Kranz', lambda p: (0, 260 * p, 0)); w.dehn('Death', 'Kranz', lambda p: (1 + .35 * glocke(p, .28, .10) - .55 * stufe(p, .45, .85),) * 3); w.schieb('Death', 'Kranz', lambda p: (0, -.10 * stufe(p, .5, .9), 0))


# ------------------------------------------------------------------ Frostlaterne: Attack = Deckel hebt sich, Flamme schwillt, Schuss bei 0,90
def laterne_bewegung(w):
    w.boden = [('Death', .55, .03), ('Attack', 2), ('Move', 2)]; n = (0, 0, 0)
    def flackern(c, k=1.0, m=1):
        w.dehn(c, 'Flame', lambda p: (1 - .022 * k * sin(p * TAU * 5 * m), 1 + .035 * k * sin(p * TAU * 5 * m) + .02 * k * sin(p * TAU * 3 * m + 1), 1 - .022 * k * sin(p * TAU * 5 * m))); w.dehn(c, 'Zunge', lambda p: (1, 1 + .16 * k * sin(p * TAU * 7 * m) + .10 * k * sin(p * TAU * 4 * m + 2), 1)); w.dazu(c, 'Zunge', lambda p: (12 * k * sin(p * TAU * 3 * m), 0, 14 * k * sin(p * TAU * 4 * m + 1)))
    def wellen(c, g, m, zug=0): [w.dazu(c, f'Veil{i}', lambda p, i=i, x=x, z=z: (zug - z * g * sin(p * TAU * m - i * TAU / 8), 0, x * g * sin(p * TAU * m - i * TAU / 8))) for i, (x, z) in enumerate(WINKEL)]
    leer(w, 'Idle', 3.0); w.schieb('Idle', 'Root', lambda p: (.03 * sin(p * TAU), .05 + .045 * sin(p * TAU * 2), 0)); w.dazu('Idle', 'Hip', lambda p: (3 * sin(p * TAU * 2 + 1), 7 * sin(p * TAU), 4.5 * sin(p * TAU + .4))); w.dazu('Idle', 'Ring', lambda p: (22 * sin(p * TAU * 2 + 1.6), 0, 4 * sin(p * TAU))); w.dazu('Idle', 'Lid', lambda p: (3 * glocke(p, .46, .03) * sin(p * 170), 0, 2.5 * glocke(p, .46, .04))); w.schieb('Idle', 'Lid', lambda p: (0, .022 * glocke(p, .46, .03) + .014 * glocke(p, .54, .02), 0)); w.dazu('Idle', 'Flame', lambda p: (3 * sin(p * TAU * 2), 6 * sin(p * TAU * 1 + 1), 2 * sin(p * TAU * 2 + .5))); w.dazu('Idle', 'Zahn1', lambda p: (7 + 6 * sin(p * TAU * 3), 0, 0)); [w.dazu('Idle', f'Hand{s}', lambda p, s=s: (0, 0, s * 9 * glocke(p, .30 + .4 * (s > 0), .03))) for s in (1, -1)]; flackern('Idle'); wellen('Idle', 7, 2)
    leer(w, 'Move', 1.5); w.schieb('Move', 'Root', lambda p: (.03 * sin(p * TAU), .05 + .05 * sin(p * TAU * 2), 0)); w.dazu('Move', 'Hip', lambda p: (13 + 6 * sin(p * TAU * 2 + .8), 5 * sin(p * TAU), 6 * sin(p * TAU + .4))); w.dazu('Move', 'Ring', lambda p: (-16 + 24 * sin(p * TAU * 2 + 1.8), 0, 6 * sin(p * TAU))); w.dazu('Move', 'Flame', lambda p: (-7 + 3 * sin(p * TAU * 2), 3 * sin(p * TAU), 0)); w.dazu('Move', 'Zahn1', lambda p: (8 + 7 * sin(p * TAU * 2), 0, 0)); flackern('Move', 1.2); wellen('Move', 9, 2, 18)
    A = lambda a, z, h=0: {'Arm1': (a, 0, z), 'Arm-1': (a, 0, -z), 'Hand1': (h, 0, 0), 'Hand-1': (h, 0, 0)}; v = lambda g, zug=0: {k: (q[0] + zug, 0, q[2]) for k, q in bahnen(g).items()}
    zu = {'Root.pos': n, 'Hip': n, 'Lid.pos': n, 'Lid': n, 'Ring': n, 'Flame.scl': (1, 1, 1), 'Flame': n, 'Zunge.scl': (1, 1, 1), 'Zahn1': n, **A(0, 0), **v(0)}
    posen(w, 'Attack', 1.35, [(0, {}), (.30, {'Root.pos': (0, -.03, -.06), 'Hip': (-7, 0, 0), 'Flame.scl': (.86, .80, .86), 'Flame': (4, 0, 0), 'Zunge.scl': (1, .7, 1), 'Zahn1': (2, 0, 0), 'Ring': (-24, 0, 0), **A(3, 0), **v(12)}), (.62, {'Root.pos': (0, .07, -.13), 'Hip': (-14, 0, 0), 'Lid.pos': (0, .07, -.02), 'Lid': (-13, 0, 0), 'Flame.scl': (1.10, 1.16, 1.10), 'Zunge.scl': (1.2, 1.7, 1.2), 'Zahn1': (20, 0, 0), 'Ring': (14, 0, 0), **v(26)}), (.84, {'Root.pos': (0, .10, -.17), 'Hip': (-19, 0, 0), 'Lid.pos': (0, .11, -.04), 'Lid': (-22, 0, 0), 'Flame.scl': (1.20, 1.30, 1.20), 'Zunge.scl': (1.3, 2.1, 1.3), 'Zahn1': (30, 0, 0), **A(-3, 3), **v(34)}),
        (.94, {'Root.pos': (0, .02, .16), 'Hip': (20, 0, 0), 'Lid.pos': (0, .13, -.06), 'Lid': (-32, 0, 0), 'Flame.scl': (1.02, .92, 1.16), 'Flame': (12, 0, 0), 'Zunge.scl': (1, .8, 1), 'Zahn1': (38, 0, 0), 'Ring': (-40, 0, 0), **v(10, -26)}), (1.08, {'Root.pos': (0, .02, .08), 'Hip': (9, 0, 0), 'Lid.pos': (0, .03, -.01), 'Lid': (-6, 0, 0), 'Flame.scl': (.90, .84, .90), 'Zahn1': (12, 0, 0), 'Ring': (20, 0, 0), **v(9, -8)}), (1.18, {'Root.pos': (0, .05, .03), 'Hip': (2, 0, 0), 'Lid.pos': n, 'Lid': (3, 0, 0), **v(7, -3)}), (1.35, zu)])
    posen(w, 'Hit', .4, [(0, {}), (.09, {'Root.pos': (0, .02, -.14), 'Hip': (-20, 12, 9), 'Lid.pos': (0, .06, 0), 'Lid': (-12, 0, 8), 'Flame.scl': (.88, .76, .88), 'Flame': (-6, 0, -6), 'Zahn1': (24, 0, 0), 'Ring': (34, 0, 0), **v(18)}), (.22, {'Hip': (7, -4, -4), 'Lid.pos': n, 'Lid': n, 'Ring': (-24, 0, 0)}), (.4, zu)])
    posen(w, 'Death', 1.2, [(0, {}), (.12, {'Root.pos': (0, .10, -.10), 'Hip': (-16, 0, 8), 'Lid.pos': (0, .10, 0), 'Lid': (-18, 0, 0), 'Flame.scl': (1.25, 1.35, 1.25), 'Zahn1': (36, 0, 0), 'Ring': (30, 0, 0), **v(30)}), (.34, {'Root.pos': (0, .08, -.04), 'Hip': (8, 40, -10), 'Lid.pos': (0, .04, 0), 'Lid': (-6, 0, 10), 'Flame.scl': (.62, .58, .62), 'Flame': (0, 0, 8), 'Ring': (-30, 0, 0), **v(10)}), (.62, {'Root': (0, 0, -52), 'Root.pos': (-.35, -.30, 0), 'Hip': (4, 60, 0), 'Lid.pos': (0, .06, 0), 'Lid': (0, 0, 14), 'Flame.scl': (.42, .34, .42), 'Zahn1': (10, 0, 0), **v(24)}),
        (.76, {'Root': (0, 0, -92), 'Root.pos': (-.6, .42, 0), 'Hip': (0, 66, 0), 'Lid.pos': (0, .15, .02), 'Lid': (0, 0, 26), 'Flame.scl': (.30, .22, .30), 'Ring': (40, 0, 0), **v(14)}), (.88, {'Root': (0, 0, -82), 'Root.pos': (-.6, .52, 0), 'Hip': (0, 72, 0), 'Lid': (0, 0, 16), 'Ring': (-20, 0, 0)}), (1.0, {'Root': (0, 0, -90), 'Root.pos': (-.6, .42, 0), 'Hip': (0, 78, 0), 'Lid.pos': (0, .13, .02), 'Lid': (0, 0, 24), 'Flame.scl': (.16, .12, .16), 'Ring': (50, 0, 0), **v(10)}), (1.2, {'Root': (0, 0, -90), 'Root.pos': (-.6, .42, 0), 'Hip': (0, 76, 0), 'Flame.scl': (.08, .06, .08), 'Ring': (62, 0, 0), **v(8)})]); flackern('Attack', .8); flackern('Hit', 1, 1)
