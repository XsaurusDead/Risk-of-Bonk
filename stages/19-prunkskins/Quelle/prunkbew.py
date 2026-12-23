"""Bewegungen der Prunk-Skins. Jeder Skin wählt einen Stil je Gelegenheit: ruhe, lauf, stoss, jubel, auftritt, pose; dazu hoch = Schwebehöhe in Metern.
Clips: Idle, Move, Attack, Winken, Jubel, Reden, Nicken, Fallen wie bisher, neu Auftritt (beim Anlegen) und Pose (im Laden)."""
from bewegung import *
import figbew as FB
from figbew import NULL, RAND, arme, rock, schweben, blinzeln, blick, brauen, mund, atmen, huegel, fuss, hat
sanft = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
beide = lambda w, o, u, stab=(-.22, 1, .10): {**arme(w, 1, o, u), **arme(w, -1, (-o[0], *o[1:]), (-u[0], *u[1:]), stab)}
F_ = lambda a, b=None: {'Fuss:Foot1': a, 'Fuss:Foot-1': b if b is not None else (-a[0], a[1], a[2])}
def frei_beine(w, clip, v=0.0, h=8, knie=26, fuss_=30, weg=6, wippen=5, m=1):
    """Hängende Beine beim Schweben: eines leicht angewinkelt, Zehen nach unten."""
    c = w.clips[clip]; [c['rot'].pop(f'{b}{s}', None) for b in ('Leg', 'Knee', 'Foot') for s in (1, -1)]
    for s in (1, -1): q = 1.0 if s > 0 else 0.35; w.dazu(clip, f'Leg{s}', lambda p, s=s, q=q: (v - h * q + wippen * sin(p * TAU * m + s), 0 * p, s * weg)); w.dazu(clip, f'Knee{s}', lambda p, s=s, q=q: (knie * (.4 + .6 * q) + wippen * sin(p * TAU * m + s - .8), 0 * p, 0 * p)); w.dazu(clip, f'Foot{s}', lambda p, s=s: (fuss_ + wippen * sin(p * TAU * m + s - 1.4), 0 * p, 0 * p))
def gesicht(w, c, zu=(), hoch=0, neig=0, auf=None, mitte=.45, b=.25, froh=None):
    blinzeln(w, c, zu); brauen(w, c, lambda p: hoch * huegel(p, mitte, b), (lambda p: neig * huegel(p, mitte, b)) if neig else None)
    if auf or froh: mund(w, c, auf, froh)
    if froh: FB.lachlider(w, c, lambda p: .8 * np.maximum(froh(p) - .3, 0))


# ------------------------------------------------------------------ Ruhe
def ruhe(w, art='stolz', T=5.6):
    if art == 'stolz': FB.ruhe(w, T); w.dazu('Idle', 'Body', lambda p: (-3 + 0 * p, 0 * p, 0 * p)); w.dazu('Idle', 'Head', lambda p: (-3 + 0 * p, 0 * p, 0 * p)); return
    leer(w, 'Idle', T); c = 'Idle'; k = {'schwebt': (1.0, 1), 'finster': (.8, 1), 'anmut': (1.0, 1), 'wild': (1.6, 3)}[art]; atmen(w, c, 2 if art != 'wild' else 4, .012 * k[0])
    if art == 'schwebt':
        w.schieb(c, 'Root', lambda p: (.012 * sin(p * TAU), .035 * sin(p * TAU * 2), 0 * p)); w.dazu(c, 'Body', lambda p: (-4 + 2.5 * sin(p * TAU * 2 + 1), 5 * sin(p * TAU), -2.5 * sin(p * TAU))); w.dazu(c, 'Head', lambda p: (2 + 2 * sin(p * TAU * 2), 9 * huegel(p, .28, .10) - 10 * huegel(p, .74, .10), 3 * sin(p * TAU + 1)))
        for s in (1, -1): w.dazu(c, f'Arm{s}', lambda p, s=s: (-6 + 4 * sin(p * TAU * 2 + s), 0 * p, s * (12 + 5 * sin(p * TAU * 2 - .4)))); w.dazu(c, f'Elbow{s}', lambda p, s=s: (4 * sin(p * TAU * 2 + 1 + s), 0 * p, 0 * p))
        frei_beine(w, c, m=2)
    if art == 'finster':
        w.dazu(c, 'Body', lambda p: (7 + 1.4 * sin(p * TAU * 2 + 1), 4 * sin(p * TAU), -1.5 * sin(p * TAU))); w.dazu(c, 'Head', lambda p: (7 + 1.4 * sin(p * TAU * 2) - 9 * huegel(p, .62, .12), 12 * huegel(p, .28, .10) - 14 * huegel(p, .76, .09), -6 * huegel(p, .28, .1) + 7 * huegel(p, .76, .1)))
        w.dazu(c, 'Arm1', lambda p: (-10 + 2.5 * sin(p * TAU * 2) - 10 * huegel(p, .62, .12), 0 * p, 5 + 2 * sin(p * TAU * 2))); w.dazu(c, 'Elbow1', lambda p: (-8 - 14 * huegel(p, .62, .12), 0 * p, 0 * p)); w.dazu(c, 'Arm-1', lambda p: (2 * sin(p * TAU * 2 + 1), 0 * p, -4 + 0 * p)); stehen(w, c, .008, .014); brauen(w, c, lambda p: -.007 + 0 * p, lambda p: -9 - 5 * huegel(p, .62, .12))
    if art == 'anmut':
        w.dazu(c, 'Body', lambda p: (-2 + 1.2 * sin(p * TAU * 2), 5 * sin(p * TAU), 4.0 * sin(p * TAU + .4))); w.dazu(c, 'Head', lambda p: (1.4 * sin(p * TAU * 2) + 4 * huegel(p, .5, .1), 10 * huegel(p, .24, .10) - 10 * huegel(p, .74, .10), -5 * sin(p * TAU + .2)))
        w.dazu(c, 'Arm1', lambda p: (-4 + 3 * sin(p * TAU * 2), 0 * p, 9 + 6 * sin(p * TAU))); w.dazu(c, 'Elbow1', lambda p: (5 * sin(p * TAU * 2 + 1), 0 * p, 5 * sin(p * TAU))); w.dazu(c, 'Arm-1', lambda p: (2 * sin(p * TAU * 2), 0 * p, -4 - 3 * sin(p * TAU + 1))); stehen(w, c, .006, .022); brauen(w, c, lambda p: .009 * huegel(p, .24, .08))
    if art == 'wild':
        w.dazu(c, 'Body', lambda p: (12 + 2.5 * sin(p * TAU * 4 + 1), 7 * sin(p * TAU), -2 * sin(p * TAU))); w.dazu(c, 'Head', lambda p: (-9 + 2 * sin(p * TAU * 4) - 8 * huegel(p, .55, .06), 16 * huegel(p, .26, .07) - 18 * huegel(p, .76, .07), 4 * sin(p * TAU * 2)))
        for s in (1, -1): w.dazu(c, f'Arm{s}', lambda p, s=s: (4 * sin(p * TAU * 4 + s), 0 * p, s * (10 + 4 * sin(p * TAU * 4)))); w.dazu(c, f'Elbow{s}', lambda p, s=s: (-6 + 4 * sin(p * TAU * 4 + 1), 0 * p, 0 * p))
        w.schieb(c, 'Root', lambda p: (0 * p, -.045 + 0 * p, 0 * p)); stehen(w, c, .010, .014); brauen(w, c, lambda p: -.005 + 0 * p, lambda p: -7 + 0 * p)
    mund(w, c, (lambda p: .30 + .06 * sin(p * TAU * 4)) if art == 'wild' else None, lambda p, f=dict(schwebt=.25, finster=-.30, anmut=.35, wild=-.35)[art]: f + (.50 if f > 0 else -.25) * huegel(p, .30, .11))
    w.dazu(c, 'Staff', lambda p: (1.6 * sin(p * TAU * 2 + 1), 0 * p, 2 * sin(p * TAU))); blinzeln(w, c, (.75, 2.35, 4.3, 4.62) if art != 'finster' else (1.4, 4.3)); blick(w, c, lambda p: (0 * p - 4 * huegel(p, .74, .08), 13 * (huegel(p, .26, .07) - huegel(p, .75, .07)))); rock(w, c); schweben(w, c)


# ------------------------------------------------------------------ Fortbewegung
def lauf(w, art='lauf', T=.82):
    c = 'Move'
    if art == 'lauf': return FB.laufen(w, T)
    def flattern(k=1.0):
        if hat(w, 'Train'): w.dazu(c, 'Train', lambda p: (20 * k + 4 * sin(p * TAU * 2), 3 * sin(p * TAU), 0 * p)); w.dazu(c, 'Umh2', lambda p: (16 * k + 8 * sin(p * TAU * 2 - 1.2), 0 * p, 0 * p)); w.dazu(c, 'Umh3', lambda p: (12 * k + 11 * sin(p * TAU * 2 - 2.4), 0 * p, 0 * p))
        for a in ('H', 'S', 'V'):
            for s in (1, -1): w.dazu(c, f'Rock{a}{s}', lambda p, a=a, s=s: ({'H': 22, 'S': 14, 'V': 9}[a] * k + 5 * sin(p * TAU * 2 - s), 0 * p, 0 * p)) if hat(w, f'Rock{a}{s}') else None
        hat(w, 'Schurz') and w.dazu(c, 'Schurz', lambda p: (10 * k + 5 * sin(p * TAU * 2), 0 * p, 0 * p))
    if art in ('gleiten', 'flug'):
        T = 1.6; n = {'gleiten': 12, 'flug': 24}[art]; leer(w, c, T); w.schieb(c, 'Root', lambda p: (.018 * sin(p * TAU), .030 * sin(p * TAU * 2) + (.05 if art == 'flug' else 0), 0 * p)); w.dazu(c, 'Body', lambda p: (n + 2.5 * sin(p * TAU * 2), 5 * sin(p * TAU), 5 * sin(p * TAU + .5))); w.dazu(c, 'Head', lambda p: (-n * .85 - 2 * sin(p * TAU * 2 - .6), -4 * sin(p * TAU), -4 * sin(p * TAU + .5)))
        a = arme(w, 1, (.80, -.50, -.30) if art == 'gleiten' else (.72, -.30, -.62), (.62, .10, .75) if art == 'gleiten' else (.60, -.20, -.35)); b = arme(w, -1, (-.55, -.62, .45), (-.35, .15, .92), (-.18, .92, .42) if art == 'gleiten' else (-.12, .55, .85)); [w.dazu(c, k, lambda p, v=v: (v[0] + 4 * sin(p * TAU * 2), v[1] + 0 * p, v[2] + 3 * sin(p * TAU * 2 + 1))) for k, v in {**a, **b}.items()]
        frei_beine(w, c, 10 + n * .6, 12, 24 if art == 'gleiten' else 16, 42, 4, 6); flattern(1.1 if art == 'flug' else .8)
    if art == 'huepf':
        P = [(0, {**NULL, 'Root.pos': (0, -.075, 0), 'Body': (16, -6, 0), 'Head': (-10, 5, 0), 'Arm1': (14, 0, 10), 'Arm-1': (6, 0, -8), **F_((0, 0, .06))})]
        for i in range(2): d = 1 - 2 * i; t0 = i * T / 2; P += [(t0 + T * .16, {'Root.pos': (0, .085, 0), 'Body': (5, 9 * d, 3 * d), 'Head': (-8, -6 * d, -3 * d), 'Arm1': (-30, 0, 24), 'Arm-1': (-14, 0, -16), **F_((0, .05, -.13), (0, .08, -.17))}), (t0 + T * .30, {'Root.pos': (0, .120, 0), 'Body': (9, 7 * d, 2 * d), 'Head': (-12, -4 * d, 0), 'Arm1': (-20, 0, 22), 'Arm-1': (-10, 0, -14), **F_((0, .10, .03))}), (t0 + T * .5, {'Root.pos': (0, -.075, 0), 'Body': (16, 6 * d, 0), 'Head': (-10, -5 * d, 0), 'Arm1': (14, 0, 10), 'Arm-1': (6, 0, -8), **F_((0, 0, .06))})]
        posen(w, c, T, P); flattern(.5); rock(w, c, .8)
    if art == 'stampf':
        T = .94; k = w.P['Leg1'][1] / .75
        def f(p): w.schieb(c, 'Root', lambda p: (.026 * sin(p * TAU + .3), .044 * k * (-1 + cos(p * TAU * 2 - .5)) * .5 - .030, 0 * p)); w.dazu(c, 'Body', lambda p: (11 + 4 * sin(p * TAU * 2 - .4), -13 * cos(p * TAU), 6 * sin(p * TAU + .3))); w.dazu(c, 'Head', lambda p: (-6 - 4 * sin(p * TAU * 2 - .9), 10 * cos(p * TAU), -4 * sin(p * TAU + .3))); w.dazu(c, 'Arm1', lambda p: (30 * cos(p * TAU) - 4, 0 * p, 14 + 3 * sin(p * TAU * 2))); w.dazu(c, 'Elbow1', lambda p: (-22 + 12 * cos(p * TAU - .5), 0 * p, 0 * p)); w.dazu(c, 'Arm-1', lambda p: (-20 * cos(p * TAU) - 6, 0 * p, -10 + 0 * p)); w.dazu(c, 'Elbow-1', lambda p: (-9 - 8 * cos(p * TAU - .5), 0 * p, 0 * p)); w.dazu(c, 'Staff', lambda p: (12 + 8 * sin(p * TAU * 2), 0 * p, 4 * cos(p * TAU)))
        gang(w, c, T, .185 * k, .135 * k, {'Foot1': 0, 'Foot-1': .5}, .56, 30, seit=.02, lauf=f); flattern(.6); rock(w, c, 1.0)
    if art == 'reitet':   # Brettstand auf dem fliegenden Teppich: seitlich, Knie gebeugt, in den Kurven neigen
        T = 1.6; leer(w, c, T); w.schieb(c, 'Root', lambda p: (.020 * sin(p * TAU), -.050 + .020 * sin(p * TAU * 2), 0 * p)); w.dazu(c, 'Body', lambda p: (13 + 3 * sin(p * TAU * 2), 30 + 6 * sin(p * TAU), 6 * sin(p * TAU))); w.dazu(c, 'Head', lambda p: (-8 - 2 * sin(p * TAU * 2), -28 - 5 * sin(p * TAU), -5 * sin(p * TAU)))
        a = arme(w, 1, (.86, -.20, -.35), (.80, .25, -.10)); b = arme(w, -1, (-.70, -.45, .45), (-.45, .30, .80), (-.22, .90, .30)); [w.dazu(c, k, lambda p, v=v: (v[0] + 6 * sin(p * TAU + 1), v[1] + 0 * p, v[2] + 7 * sin(p * TAU))) for k, v in {**a, **b}.items()]; ik(w, c, {'Foot1': np.array([.03, 0, -.17]), 'Foot-1': np.array([-.03, 0, .19])}); flattern(.9)
    blinzeln(w, c, (.4,), .05); schweben(w, c)


# ------------------------------------------------------------------ Zauberstoß: Treffer bei 0,24 s, Dauer 0,89 s
def stoss(w, art='stoss', T=.89):
    c = 'Attack'
    if art == 'stoss': return FB.zaubern(w, T)
    A1, A_ = lambda o, u: arme(w, 1, o, u), lambda o, u, s: arme(w, -1, o, u, s); E = (T, {**NULL, **RAND}); fr = None; vor = A_((-.45, .12, .90), (-.20, .22, .96), (-.06, .55, .84))
    if art == 'schwung': P = [(0, NULL), (.10, {'Root.pos': (-.03, -.05, -.03), 'Body': (-4, -52, 4), 'Head': (2, 42, 0), **A_((-.95, .15, -.10), (-.80, .45, .05), (-.75, .62, -.20)), **A1((.40, -.55, .75), (-.35, .15, .90)), 'Spell.scl': (1.4,) * 3, **F_((.02, 0, .04), (-.03, 0, -.08))}), (.24, {'Root.pos': (.02, -.08, .09), 'Body': (16, 34, -5), 'Head': (-12, -30, 0), **vor, **A1((.90, -.20, -.35), (.80, .30, -.20)), 'Spell.scl': (.7,) * 3, **F_((.02, 0, .15), (-.04, 0, -.05))}), (.38, {'Root.pos': (.03, -.07, .08), 'Body': (14, 62, -8), 'Head': (-8, -48, 0), **A_((.25, .05, .95), (.55, .25, .80), (.55, .60, .60)), **A1((.92, .05, -.35), (.85, .45, -.10)), 'Spell.scl': (.85,) * 3}), E]
    if art == 'drehung': P = [(0, NULL), (.07, {'Root.pos': (0, -.07, 0), 'Root': (0, 34, 0), 'Body': (6, 14, 0), **A_((-.80, -.30, .40), (-.55, .40, .70), (-.35, .90, .0)), **A1((.80, -.30, .40), (.55, .30, .75)), 'Spell.scl': (1.3,) * 3, **F_((0, 0, 0))}), (.24, {'Root.pos': (0, .10, .07), 'Root': (0, -344, 0), 'Body': (12, 16, 0), 'Head': (-10, -14, 0), **vor, **A1((.95, .15, -.15), (.90, .40, .05)), 'Spell.scl': (.8,) * 3, **F_((.02, .10, -.08), (0, .05, .05))}), (.42, {'Root.pos': (0, -.075, .07), 'Root': (0, -360, 0), 'Body': (15, 14, 0), 'Head': (-12, -12, 0), **vor, **A1((.88, -.25, -.25), (.75, .30, .35)), 'Spell.scl': (.9,) * 3, **F_((.03, 0, -.10), (0, 0, .10))}), (T, {**NULL, **RAND, 'Root': (0, -360, 0)})]; fr = [(0, 0), (.06, 0), (.13, 1), (.30, 1), (.40, 0), (T, 0)]
    if art == 'erhebung': o = beide(w, (.72, .62, .10), (.35, .92, .10)); P = [(0, NULL), (.11, {'Root.pos': (0, .10, -.05), 'Body': (-16, 0, 0), 'Head': (-14, 0, 0), **o, 'Spell.scl': (1.7,) * 3, **F_((.02, .10, -.03))}), (.24, {'Root.pos': (0, .07, .10), 'Body': (18, 4, 0), 'Head': (-14, -4, 0), **vor, **A1((.45, .10, .90), (.20, .28, .94)), 'Spell.scl': (1.1,) * 3, **F_((.02, .10, -.12), (-.02, .06, -.08))}), (.42, {'Root.pos': (0, .05, .08), 'Body': (13, 3, 0), 'Head': (-11, -3, 0), **vor, **A1((.60, .05, .80), (.45, .30, .84)), 'Spell.scl': (.8,) * 3, **F_((.02, .08, -.10), (-.02, .05, -.07))}), E]
    if art == 'stampfer': P = [(0, NULL), (.12, {'Root.pos': (0, .05, -.05), 'Body': (-15, -8, 0), 'Head': (-8, 6, 0), **A_((-.55, .78, .15), (-.15, .95, .20), (-.12, 1, -.12)), **A1((.75, .35, .10), (.40, .85, .30)), 'Spell.scl': (1.4,) * 3, **F_((.02, .12, .05), (-.02, 0, 0))}), (.24, {'Root.pos': (0, -.13, .10), 'Body': (30, 10, 0), 'Head': (-24, -8, 0), **A_((-.50, -.25, .82), (-.25, -.35, .90), (-.06, .72, .70)), **A1((.85, -.30, -.35), (.70, .15, -.10)), 'Spell.scl': (.7,) * 3, **F_((.05, 0, .19), (-.05, 0, -.10))}), (.46, {'Root.pos': (0, -.12, .09), 'Body': (26, 9, 0), 'Head': (-21, -7, 0), **A_((-.50, -.30, .80), (-.25, -.30, .92), (-.06, .75, .66)), **A1((.80, -.40, -.30), (.65, .10, .20)), 'Spell.scl': (.8,) * 3, **F_((.05, 0, .19), (-.05, 0, -.10))}), E]
    posen(w, c, T, P, frei=fr); rock(w, c, .9); schweben(w, c, hoch=.01); gesicht(w, c, (), -.010, -14, lambda p: .85 * huegel(p, .32, .13), .30, .17, lambda p: -.75 * huegel(p, .30, .20))


# ------------------------------------------------------------------ Jubel
def jubel(w, art='sprung'):
    c = 'Jubel'
    if art == 'sprung': return FB.jubel(w)
    A1, A_ = lambda o, u: arme(w, 1, o, u), lambda o, u, s=(-.22, 1, .10): arme(w, -1, o, u, s); hoch_ = beide(w, (.80, .55, .15), (.35, .95, .15)); weit = beide(w, (.96, .22, .10), (.88, .46, .15)); fr = None
    if art == 'pirouette':
        T = 2.4; P = [(0, NULL), (.22, {'Root.pos': (0, -.10, 0), 'Root': (0, 40, 0), 'Body': (8, 14, 0), **A_((-.70, -.55, .40), (-.20, .20, .95)), **A1((.70, -.55, .40), (-.20, .20, .95))}), (.55, {'Root.pos': (0, .13, 0), 'Root': (0, -160, 0), 'Body': (-4, 0, 0), 'Head': (-8, 0, 0), **weit, **F_((-.07, .03, .0), (.09, .20, -.10))}), (.95, {'Root.pos': (0, .16, 0), 'Root': (0, -470, 0), **hoch_, 'Head': (-12, 0, 0)}), (1.30, {'Root.pos': (0, .02, 0), 'Root': (0, -690, 0), 'Body': (-6, 0, 0), **weit, **F_((0, 0, 0))}), (1.60, {'Root.pos': (0, -.06, 0), 'Root': (0, -720, 0), 'Body': (-9, 0, 5), 'Head': (-8, 0, -6), **A1((.55, .80, .10), (.10, .98, .10)), **A_((-.92, .0, .25), (-.75, .60, .25)), **F_((.02, 0, .10), (0, 0, -.05))}), (2.0, {'Body': (-7, 0, 4)}), (T, {**NULL, 'Root': (0, -720, 0)})]; fr = [(0, 0), (.20, 0), (.36, 1), (1.15, 1), (1.40, 0), (T, 0)]
    if art == 'bruellen': T = 2.4; P = [(0, NULL), (.30, {'Root.pos': (0, -.15, -.02), 'Body': (30, 0, 0), 'Head': (20, 0, 0), **beide(w, (.45, -.70, .55), (-.25, -.10, .95)), 'Spell.scl': (.5,) * 3, **F_((.05, 0, .02))}), (.58, {'Root.pos': (0, .02, .03), 'Body': (-20, 0, 0), 'Head': (-24, 0, 0), **beide(w, (.90, .10, -.35), (.80, .55, .15), (-.35, .92, .0)), 'Spell.scl': (1.5,) * 3})] + [(.70 + .14 * i, {'Body': (-19 + 3 * (i % 2), 3 * (-1) ** i, 0), 'Head': (-24 - 4 * (i % 2), -3 * (-1) ** i, 4 * (-1) ** i)}) for i in range(7)] + [(T, {**NULL, **RAND})]
    if art == 'schweben': T = 3.0; P = [(0, NULL), (.30, {'Root.pos': (0, -.08, 0), 'Body': (8, 0, 0), **beide(w, (.60, -.70, .30), (.0, .0, 1))}), (1.10, {'Root.pos': (0, .34, 0), 'Root': (0, 120, 0), 'Body': (-10, 0, 0), 'Head': (-14, 0, 0), **weit, 'Spell.scl': (1.6,) * 3}), (1.90, {'Root.pos': (0, .40, 0), 'Root': (0, 270, 0), 'Body': (-12, 0, 0), 'Head': (-16, 0, 0), **hoch_, 'Spell.scl': (1.8,) * 3}), (2.55, {'Root.pos': (0, .04, 0), 'Root': (0, 360, 0), 'Body': (-3, 0, 0), 'Head': (-4, 0, 0), **weit, 'Spell.scl': (1.2,) * 3}), (2.72, {'Root.pos': (0, -.05, 0), 'Body': (5, 0, 0)}), (T, {**NULL, **RAND, 'Root': (0, 360, 0)})]; fr = [(0, 0), (.45, 0), (.75, 1), (2.3, 1), (2.6, 0), (T, 0)]
    if art == 'tanz':
        T = 2.8; P = [(0, NULL)]
        for i in range(6): d = 1 - 2 * (i % 2); P.append((.25 + .38 * i, {'Root.pos': (.075 * d, .03, 0), 'Root': (0, 12 * d, 0), 'Body': (-4, 10 * d, -9 * d), 'Head': (-5, -8 * d, 13 * d), **A1((.80, .45 if d > 0 else -.20, .30), (.10 if d > 0 else .60, .85 if d > 0 else .35, .50)), **A_((-.80, .45 if d < 0 else -.20, .30), (-.10 if d < 0 else -.60, .85 if d < 0 else .35, .50), (-.22 - .18 * d, 1, .10)), **F_((.02, .10 if d < 0 else 0, .04), (-.02, .10 if d > 0 else 0, .04))})); P.append((.25 + .38 * i + .19, {'Root.pos': (.045 * d, -.055, 0)}))
        P = P[:-1] + [(T, NULL)]
    if art == 'salut': T = 2.6; P = [(0, NULL), (.34, {'Root.pos': (0, -.02, 0), 'Body': (-6, 12, 0), 'Head': (-6, -8, 0), **A_((-.50, .80, .10), (-.10, .98, .12), (-.10, 1, .0)), **A1((.95, .10, .20), (.88, .40, .25))}), (.80, {**A_((-.45, .85, .10), (-.08, .99, .10), (-.05, 1, .0)), **A1((.60, .10, .75), (-.55, .10, .80)), 'Body': (-8, 14, 0)}), (1.25, {'Root.pos': (0, -.09, -.05), 'Body': (40, 4, 0), 'Head': (12, 0, 0), **A_((-.92, -.05, -.20), (-.90, .25, .05), (-.45, .88, .10)), **A1((.35, -.45, .82), (-.72, .05, .68)), **F_((.02, 0, .13), (-.02, 0, -.07))}), (1.75, {'Body': (38, 4, 0), 'Head': (10, 4, 4)}), (2.15, {'Root.pos': (0, 0, 0), 'Body': (-5, 0, 0), 'Head': (-6, 0, 0), **weit}), (T, NULL)]
    posen(w, c, T, P, frei=fr); rock(w, c); schweben(w, c); gesicht(w, c, (T * .35, T * .8), .015, -10 if art == 'bruellen' else 0, lambda p: np.clip(huegel(p, .38, .14) + .8 * huegel(p, .62, .12), 0, 1) * (1.0 if art in ('bruellen', 'tanz') else .7), froh=(lambda p: -.6 * huegel(p, .5, .3)) if art == 'bruellen' else (lambda p: np.clip(1.6 * huegel(p, .5, .32), 0, 1)))


# ------------------------------------------------------------------ Auftritt: beim Anlegen im Laden und beim Betreten
def auftritt(w, art='landung', T=2.6):
    c = 'Auftritt'; A1, A_ = lambda o, u: arme(w, 1, o, u), lambda o, u, s=(-.22, 1, .10): arme(w, -1, o, u, s); weit = beide(w, (.96, .22, .10), (.88, .46, .15)); held = {'Root.pos': (0, 0, .01), 'Body': (-9, 8, 0), 'Head': (-7, -6, 0), **A_((-.62, .72, .15), (-.22, .96, .12), (-.12, 1, .0)), **A1((.92, -.10, .25), (.75, .60, .25))}; E = (T, {**NULL, **RAND, 'Root.scl': (1, 1, 1)})
    if art == 'landung': P = [(0, {**NULL, 'Root.pos': (0, 1.55, 0), 'Root.scl': (.30, .55, .30), 'Body': (12, 0, 0), **beide(w, (.75, .60, -.10), (.45, .88, .0)), **F_((.02, 1.50, -.15), (0, 1.62, .05))}), (.30, {'Root.pos': (0, .42, 0), 'Root.scl': (.95, 1.08, .95), **F_((.03, .40, -.10), (-.02, .52, .08))}), (.44, {'Root.pos': (0, -.20, 0), 'Root.scl': (1.05, .94, 1.05), 'Body': (40, 14, 0), 'Head': (12, -6, 0), **A_((-.88, .20, .10), (-.80, .55, .10), (-.55, .82, .10)), **A1((.55, -.70, .45), (.10, -.80, .58)), 'Spell.scl': (.3,) * 3, **F_((.05, 0, .16), (-.05, 0, -.13))}), (.95, {'Root.pos': (0, -.19, 0), 'Root.scl': (1, 1, 1), 'Body': (38, 12, 0), 'Head': (4, -6, 0)}), (1.45, {**held, 'Spell.scl': (1.6,) * 3, **F_((.03, 0, .05), (-.03, 0, -.03))}), (2.05, {'Body': (-10, 9, 0), 'Head': (-8, -7, 0), 'Spell.scl': (1.3,) * 3}), E]; fr = [(0, 1), (.30, 1), (.42, 0), (T, 0)]
    if art == 'wirbel': P = [(0, {**NULL, 'Root.pos': (0, .75, 0), 'Root': (0, 1080, 0), 'Root.scl': (.05, .25, .05), **beide(w, (.40, -.85, .20), (-.40, -.30, .85))}), (.35, {'Root.pos': (0, .62, 0), 'Root': (0, 760, 0), 'Root.scl': (.65, .95, .65)}), (.80, {'Root.pos': (0, .30, 0), 'Root': (0, 330, 0), 'Root.scl': (1, 1, 1), **weit, 'Body': (-4, 0, 0)}), (1.20, {'Root.pos': (0, -.09, 0), 'Root': (0, 24, 0), 'Body': (10, -10, 0), 'Head': (-2, 6, 0), **weit}), (1.60, {**held, 'Root': (0, 0, 0), 'Spell.scl': (1.6,) * 3}), (2.1, {'Body': (-8, 6, 0)}), E]; fr = [(0, 1), (.95, 1), (1.18, 0), (T, 0)]
    if art == 'schwebt': T = 3.0; P = [(0, {**NULL, 'Root.pos': (0, 1.30, 0), 'Root.scl': (.25,) * 3, 'Body': (-12, 0, 0), 'Head': (12, 0, 0), **beide(w, (.70, -.60, .30), (-.45, .20, .85))}), (.45, {'Root.pos': (0, 1.0, 0), 'Root.scl': (1, 1, 1)}), (1.10, {'Root.pos': (0, .62, 0), 'Body': (-15, 0, 0), 'Head': (-6, 0, 0), **weit, 'Spell.scl': (1.7,) * 3}), (1.95, {'Root.pos': (0, .10, 0), 'Body': (-10, 0, 0), 'Head': (-6, 0, 0), **beide(w, (.90, .35, .15), (.72, .66, .20))}), (2.35, {'Root.pos': (0, -.05, 0), 'Body': (6, 0, 0), 'Head': (6, 0, 0), **beide(w, (.72, -.50, .40), (.20, .35, .90)), 'Spell.scl': (1.2,) * 3}), (T, {**NULL, **RAND, 'Root.scl': (1, 1, 1)})]; fr = [(0, 1), (1.9, 1), (2.3, 0), (T, 0)]
    if art == 'aufstieg': P = [(0, {**NULL, 'Root.pos': (0, -.05, 0), 'Root': (0, -200, 0), 'Root.scl': (.10, .04, .10), 'Body': (55, 0, 0), 'Head': (30, 0, 0), **beide(w, (.45, -.75, .45), (-.50, -.10, .85))}), (.45, {'Root': (0, -70, 0), 'Root.scl': (1.05, .72, 1.05), 'Root.pos': (0, -.16, 0)}), (.80, {'Root': (0, -8, 0), 'Root.pos': (0, -.14, 0), 'Root.scl': (1, 1, 1), 'Body': (44, 0, 0), 'Head': (24, 0, 0)}), (1.18, {'Root': (0, 0, 0), 'Root.pos': (0, .06, 0), 'Body': (-19, 0, 0), 'Head': (-22, 0, 0), **beide(w, (.88, .25, -.25), (.70, .70, .10), (-.35, .92, .0)), 'Spell.scl': (1.9,) * 3, **F_((.03, 0, 0))}), (1.42, {'Root.pos': (0, 0, 0), 'Body': (-17, 3, 0), 'Head': (-22, 0, 4)}), (1.66, {'Body': (-19, -3, 0), 'Head': (-24, 0, -4)}), (2.0, {**held}), E]; fr = None
    posen(w, c, T, P, frei=fr); rock(w, c, .9); schweben(w, c); gesicht(w, c, (T * .8,), .010, -8, lambda p: .8 * huegel(p, .46, .10), .5, .2, lambda p: .85 * huegel(p, .74, .18) - .3 * huegel(p, .40, .12))


# ------------------------------------------------------------------ Pose: gehaltene Schaustellung
def pose(w, art='held', T=3.2):
    c = 'Pose'; A1, A_ = lambda o, u: arme(w, 1, o, u), lambda o, u, s=(-.22, 1, .10): arme(w, -1, o, u, s)
    H = dict(
        held={'Root.pos': (0, -.01, .02), 'Body': (-10, 16, 0), 'Head': (-8, -13, 0), **A_((-.55, .80, .15), (-.15, .97, .12), (-.08, 1, .0)), **A1((.90, -.35, .10), (.60, .55, .55)), **F_((.05, 0, .10), (-.04, 0, -.06))},
        herrscher={'Root.pos': (0, .0, 0), 'Body': (-13, 0, 0), 'Head': (-10, 0, 0), **beide(w, (.97, .18, .05), (.86, .50, .10), (-.42, .90, .05)), **F_((.04, 0, .02))},
        finster={'Root.pos': (0, -.09, .03), 'Body': (18, -22, 0), 'Head': (4, 20, -6), **A_((-.92, -.10, -.15), (-.80, .45, .10), (-.42, .88, .10)), **A1((.55, .05, .85), (.10, .62, .78)), **F_((.05, 0, .16), (-.05, 0, -.10))},
        anmut={'Root.pos': (-.03, -.02, 0), 'Body': (-6, 12, 10), 'Head': (-4, -8, -12), **A1((.55, .82, .10), (-.35, .92, .15)), **A_((-.95, -.12, .15), (-.88, .40, .20), (-.35, .92, .10)), **F_((.02, .02, .12), (0, 0, -.04))},
        kampf={'Root.pos': (0, -.13, .02), 'Body': (16, 30, 0), 'Head': (-8, -26, 0), **A_((-.60, .05, .82), (-.30, .10, .95), (-.12, .62, .78)), **A1((.80, .10, -.55), (.70, .70, -.10)), **F_((.07, 0, .20), (-.06, 0, -.15))},
        frech={'Root.pos': (.05, -.02, 0), 'Body': (-4, -14, -10), 'Head': (4, 14, 15), **A1((.70, .30, .60), (-.25, .85, .45)), **A_((-.80, -.50, .20), (-.55, .60, .55), (-.40, .90, .15)), **F_((0, 0, .02), (.02, .06, .12))})[art]
    H2 = {k: (tuple(x * 1.06 + (1.5 if i == 0 else -1.2 if i == 1 else 0) for i, x in enumerate(v)) if k in ('Body', 'Head') else v) for k, v in H.items()}; aus = {'Root.pos': (0, -.05, 0), 'Body': (9, -8, 0), 'Head': (4, 6, 0)}
    posen(w, c, T, [(0, NULL), (.28, aus), (.66, {**H, 'Spell.scl': (1.5,) * 3}), (.86, {**H2, 'Spell.scl': (1.35,) * 3}), (1.7, {**H, 'Spell.scl': (1.45,) * 3}), (2.5, {**H2, 'Spell.scl': (1.4,) * 3}), (T, {**NULL, **RAND})]); rock(w, c, .8); schweben(w, c); atmen(w, c, 2, .010); gesicht(w, c, (1.15,), .010 if art not in ('finster', 'kampf') else -.008, 0 if art not in ('finster', 'kampf') else -14, (lambda p: .40 * huegel(p, .45, .18)) if art in ('held', 'frech') else None, froh=lambda p: dict(held=.75, herrscher=.45, finster=-.45, anmut=.80, kampf=-.65, frech=1.0).get(art, .5) * np.clip(1.5 * huegel(p, .5, .26), 0, 1))


def fallen(w): FB.fallen(w)


ZAUBER = ('Rad', 'Zahn', 'Zeiger', 'Zifferblatt', 'Korona', 'Lotus', 'Fl1', 'Fl-1', 'Falt', 'Sp1', 'Sp-1', 'Band', 'Schl', 'Bogen', 'Gast', 'Teppich', 'Sitz')
def alle(w, ruhe_='stolz', lauf_='lauf', stoss_='stoss', jubel_='sprung', auftritt_='landung', pose_='held', hoch=0.0):
    """Alle Clips, dann die angemeldeten Bewegungen der Teile, Schwebehöhe und das Verlöschen beim Umfallen."""
    fuss(w); ruhe(w, ruhe_); lauf(w, lauf_); stoss(w, stoss_); FB.winken(w); jubel(w, jubel_); FB.reden(w); FB.nicken(w); fallen(w); auftritt(w, auftritt_); pose(w, pose_)
    if hoch: [w.schieb(c, 'Root', (lambda p: (0 * p, hoch * (1 - sanft(p / .30)), 0 * p)) if c == 'Fallen' else (lambda p: (0 * p, hoch + 0 * p, 0 * p))) for c in w.clips]
    if hoch > .05 and lauf_ != 'reitet': [w.dazu(c, f'Foot{s}', (lambda p: (24 * (1 - sanft(p / .3)), 0 * p, 0 * p)) if c == 'Fallen' else (lambda p: (24 + 0 * p, 0 * p, 0 * p))) for c in w.clips if c not in ('Idle', 'Move') or (c == 'Idle' and ruhe_ != 'schwebt') for s in (1, -1)]
    for c in w.clips: [f(c) for f in w.takt]
    weg = sorted({k for k in [*w.zauber, *[k for k in w.K if k.startswith(ZAUBER)]] if k in w.P}); weg = [k for k in weg if not any(e in weg for e in _ahnen(w, k))]
    for k in weg: w.dehn('Fallen', k, lambda p: (np.maximum(.004, 1 - sanft((p - .06) / .34)),) * 3)
def _ahnen(w, k):
    e = w.E[k]
    while e: yield e; e = w.E[e]
