"""Bewegungen der Runenmagier. Idle, Move und Attack heißen wie bisher (Move 0,82 s, Attack 0,89 s), dazu Winken, Jubel, Reden, Nicken und Fallen.
Augen, Lider und Brauen bewegen sich auch hier; im Spiel übernimmt danach blick.js den Blick."""
from bewegung import *
from wesen import weichkurve, zwischen
KREISE = {'Bahn': 2, 'Stern': 1, 'Schein': 0, 'Muenze': 2}   # Umdrehungen je Ruhezyklus
FREI = {}


def huegel(p, m, b): return np.exp(-((np.asarray(p) - m) / b) ** 2)
def fuss(w): w.beine = {}; bein(w, 'Leg1', 'Knee1', 'Foot1'); bein(w, 'Leg-1', 'Knee-1', 'Foot-1')
def hat(w, k): return k in w.P


def _eul(R): return tuple(np.degrees([np.arcsin(np.clip(-R[1, 2], -1, 1)), np.arctan2(R[0, 2], R[2, 2]), np.arctan2(R[1, 0], R[1, 1])]))
def _um(a, g): a = norm(np.array(a, float)); g = np.radians(g) / 2; return rm(np.array([[*(a * np.sin(g)), np.cos(g)]]))[0]
def arme(w, s, ober, unter, stab=None, dreh=0, halt=1.0):
    """Arm in Richtungen des Körpers stellen: Oberarm, Unterarm, Stab (oder Schwebendes) bleibt aufrecht. dreh = Hand um den Unterarm drehen."""
    a, e, h = w.P[f'Arm{s}'], w.P[f'Elbow{s}'], w.handR if s < 0 else w.handL; z = lambda x, y: rm(zwischen(norm(x), norm(np.array(y, float)))[None])[0]; A = z(e - a, ober); E = _um(unter, dreh) @ z(h - e, unter); r = {f'Arm{s}': _eul(A), f'Elbow{s}': _eul(A.T @ E)}
    if s < 0 and w.name != 'Haendler': r['Staff'] = _eul(E.T @ z(w.stabax, stab if stab is not None else w.stabax))
    elif s > 0 and w.name != 'Haendler': r['Spell'] = _eul(E.T)
    return r


def schweben(w, clip, n=1, hoch=.022):
    """Schwebendes, Ringe und Flammen: läuft in jedem Clip gleichmäßig weiter."""
    T = w.clips[clip]['t'][-1]; n = max(1, round(T / 2.8))
    if hat(w, 'Spell') and w.name != 'Haendler': w.schieb(clip, 'Spell', lambda p: (.006 * sin(p * TAU * n), hoch * sin(p * TAU * n), 0 * p))
    for k, r in KREISE.items():
        if hat(w, k) and r: m = max(1, round(r * T / 5.6)); w.dazu(clip, k, lambda p, m=m: (0 * p, 360 * m * p, 0 * p)) if not (k == 'Stern' and w.name in ('Orin',)) else w.dazu(clip, k, lambda p, m=m: (0 * p, 0 * p, 360 * m * p))
    if hat(w, 'Schein'): w.dazu(clip, 'Schein', lambda p, m=max(1, round(T / 5.6)): (0 * p, 0 * p, -360 * m * p))
    for i, k in enumerate(('Flamme', 'Flamme2')):
        if hat(w, k): m = max(2, round(T * 2.1)); w.dehn(clip, k, lambda p, i=i, m=m: (1 + .07 * sin(p * TAU * m + i), 1 + .13 * sin(p * TAU * m * 2 + 1 + i) * (.6 + .4 * sin(p * TAU * max(1, m // 3))), 1 + .07 * cos(p * TAU * m + i))); w.dazu(clip, k, lambda p, i=i, m=m: (5 * sin(p * TAU * m + i), 0 * p, 6 * cos(p * TAU * m + 2 * i)))
    if hat(w, 'Seite'): m = max(1, round(T / 2.8)); q = lambda p: ((p * m) % 1); w.dazu(clip, 'Seite', lambda p: (0 * p, 0 * p, np.where(q(p) < .45, 0, 172 * (lambda u: u * u * (3 - 2 * u))(np.clip((q(p) - .45) / .5, 0, 1)))))


def blinzeln(w, clip, zeiten, b=.055):
    T = w.clips[clip]['t'][-1]; f = lambda p: sum(np.clip(1.25 - np.abs(np.asarray(p) * T - z) / b * .62, 0, 1) for z in zeiten)
    for s in (1, -1): w.dazu(clip, f'Lid{s}', lambda p: (66 * f(p), 0 * p, 0 * p))
def blick(w, clip, fn):
    """fn(p) -> (hoch, seitlich) in Grad, beide Augen gleich."""
    for s in (1, -1): w.dazu(clip, f'Auge{s}', lambda p: (-fn(p)[0], fn(p)[1], 0 * p)); w.dazu(clip, f'Lid{s}', lambda p: (-fn(p)[0] * .7, 0 * p, 0 * p))
def brauen(w, clip, hoch=None, neig=None):
    for s in (1, -1):
        if hoch: w.schieb(clip, f'Braue{s}', lambda p: (0 * p, hoch(p) * w.kk, 0 * p))
        if neig: w.dazu(clip, f'Braue{s}', lambda p, s=s: (0 * p, 0 * p, s * neig(p)))
def mund(w, clip, auf=None, froh=None, spitz=None):
    """auf(p) 0…1 senkt den Kiefer, froh(p) −1…1 zieht die Mundwinkel hoch (Lächeln) oder herunter, spitz(p) 0…1 rundet die Lippen (o, u)."""
    null = lambda p: 0 * np.asarray(p, float); auf, froh, spitz, k = auf or null, froh or null, spitz or null, w.kk
    w.dazu(clip, 'Kiefer', lambda p: (12 * auf(p), 0 * p, 0 * p))
    if hat(w, 'Mund'): w.schieb(clip, 'Mund', lambda p: (0 * p, .0034 * auf(p) * k, .0030 * spitz(p) * k))
    for s in (1, -1):
        if hat(w, f'Winkel{s}'): w.schieb(clip, f'Winkel{s}', lambda p, s=s: (s * (.0068 * np.maximum(froh(p), 0) - .0016 * np.maximum(-froh(p), 0) - .0125 * spitz(p) - .0022 * auf(p)) * k, (.0092 * froh(p) - .0034 * auf(p)) * k, (-.0036 * np.maximum(froh(p), 0) + .0040 * spitz(p)) * k))
def lachlider(w, clip, f):
    """Beim Lächeln schieben die Wangen die Lider ein Stück zu."""
    for s in (1, -1): w.dazu(clip, f'Lid{s}', lambda p: (11 * np.clip(f(p), 0, 1), 0 * p, 0 * p))
def atmen(w, clip, n, k=.012): w.dehn(clip, 'Body', lambda p: (1 + k * .5 * sin(p * TAU * n), 1 + k * sin(p * TAU * n), 1 + k * sin(p * TAU * n))); w.dehn(clip, 'Head', lambda p: (1 / (1 + k * .5 * sin(p * TAU * n)), 1 / (1 + k * sin(p * TAU * n)), 1 / (1 + k * sin(p * TAU * n))))
def tier(w, clip, n=1):
    """Fuchsschwänze und Ohren."""
    T = w.clips[clip]['t'][-1]; m = max(1, round(T / 1.9))
    for s in (1, -1):
        for i in range(4):
            if hat(w, f'Schw{s}{i}'): w.dazu(clip, f'Schw{s}{i}', lambda p, s=s, i=i: (5 * sin(p * TAU * m + s - i * .7), (9 + 4 * i) * sin(p * TAU * m + s * .8 - i * .75), 6 * sin(p * TAU * m * 1 - i * .6 + 1)))
        if hat(w, f'Ohr{s}'): w.dazu(clip, f'Ohr{s}', lambda p, s=s: (0 * p, 0 * p, s * (2 * sin(p * TAU * m) - 20 * huegel(p, .42 - .1 * s, .022) - 14 * huegel(p, .47 - .1 * s, .018))))


def ruhe(w, T=5.6):
    leer(w, 'Idle', T); atmen(w, 'Idle', 2)
    w.dazu('Idle', 'Body', lambda p: (1.0 * sin(p * TAU * 2 + 1), 2.6 * sin(p * TAU), -1.8 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (1.4 * sin(p * TAU * 2) + 4 * huegel(p, .72, .08), 9 * huegel(p, .28, .10) - 11 * huegel(p, .74, .10) - 2.4 * sin(p * TAU), 2.4 * sin(p * TAU + 1) + 3 * huegel(p, .30, .1)))
    for s in (1, -1): w.dazu('Idle', f'Arm{s}', lambda p, s=s: (1.8 * sin(p * TAU * 2 + .5 * s), 0 * p, s * (1.0 + 1.6 * sin(p * TAU * 2 - .4)))); w.dazu('Idle', f'Elbow{s}', lambda p, s=s: (-1.5 + 1.8 * sin(p * TAU * 2 + 1 + s), 0 * p, 0 * p))
    w.dazu('Idle', 'Staff', lambda p: (1.2 * sin(p * TAU * 2 + 1), 0 * p, 1.4 * sin(p * TAU))); blinzeln(w, 'Idle', (.75, 2.35, 4.3, 4.62)); blick(w, 'Idle', lambda p: (0 * p - 4 * huegel(p, .74, .08), 13 * (huegel(p, .26, .07) - huegel(p, .72, .07)))); brauen(w, 'Idle', lambda p: .007 * huegel(p, .28, .08), None); mund(w, 'Idle', None, lambda p: .22 + .55 * huegel(p, .32, .11) - .20 * huegel(p, .72, .08)); stehen(w, 'Idle'); schweben(w, 'Idle'); tier(w, 'Idle')


def laufen(w, T=.82):
    g = w.gr; l = w.P['Leg1'][1]; k = l / .75
    def lauf(p):
        w.schieb('Move', 'Root', lambda p: (.012 * sin(p * TAU + .3), .030 * k * (-1 + cos(p * TAU * 2 - .5)) * .5 - .012, 0 * p)); w.dazu('Move', 'Body', lambda p: (9 + 2 * sin(p * TAU * 2), -8 * cos(p * TAU), 3.5 * sin(p * TAU + .3))); w.dazu('Move', 'Head', lambda p: (-7 - 2 * sin(p * TAU * 2 - .6), 6 * cos(p * TAU), -3 * sin(p * TAU + .3)))
        w.dazu('Move', 'Arm1', lambda p: (20 * cos(p * TAU) - 4, 0 * p, 7 + 3 * sin(p * TAU * 2))); w.dazu('Move', 'Elbow1', lambda p: (-12 + 9 * cos(p * TAU - .5), 0 * p, 0 * p)); w.dazu('Move', 'Arm-1', lambda p: (-13 * cos(p * TAU) - 6, 0 * p, -5)); w.dazu('Move', 'Elbow-1', lambda p: (-6 - 6 * cos(p * TAU - .5), 0 * p, 0 * p)); w.dazu('Move', 'Staff', lambda p: (10 + 5 * sin(p * TAU * 2), 0 * p, 3 * cos(p * TAU)))
        if hat(w, 'Train'): w.dazu('Move', 'Train', lambda p: (15 + 4 * sin(p * TAU * 2), 3 * sin(p * TAU), 0 * p)); w.dazu('Move', 'Umh2', lambda p: (12 + 7 * sin(p * TAU * 2 - 1.2), 0 * p, 0 * p)); w.dazu('Move', 'Umh3', lambda p: (10 + 10 * sin(p * TAU * 2 - 2.4), 0 * p, 0 * p))
    gang(w, 'Move', T, .175 * k, .095 * k, {'Foot1': 0, 'Foot-1': .5}, .54, 32, lauf=lauf); rock(w, 'Move', 1.0); schweben(w, 'Move'); tier(w, 'Move'); blinzeln(w, 'Move', (.4,), .05); mund(w, 'Move', lambda p: .16 + .07 * sin(p * TAU * 2), lambda p: .15 + 0 * p)


NULL = {**{k: (0, 0, 0) for k in ('Body', 'Head', 'Arm1', 'Arm-1', 'Elbow1', 'Elbow-1', 'Root.pos', 'Root', 'Staff', 'Spell')}, 'Fuss:Foot1': (0, 0, 0), 'Fuss:Foot-1': (0, 0, 0)}
RAND = {'Spell.scl': (1, 1, 1)}


def rock(w, clip, k=1.0):
    """Rock und Umhang folgen den Beinen und dem Schwung."""
    c = w.clips[clip]; R, T = w.welt(c)
    for s in (1, -1):
        d = T[f'Knee{s}'] - T[f'Leg{s}']; ru = w.P[f'Knee{s}'] - w.P[f'Leg{s}']; d = np.einsum('nji,nj->ni', R['Body'], d); a = np.degrees(np.arctan2(d[:, 2], -d[:, 1]) - np.arctan2(ru[2], -ru[1])); a = np.clip(a, -70, 70); n = len(a); v = np.zeros((n, 3)); v[:, 0] = -np.clip(a, 0, 70) * 1.10 * k; h = np.zeros((n, 3)); h[:, 0] = np.clip(-a, 0, 70) * .6 * k + 2; q = np.zeros((n, 3)); q[:, 0] = -np.clip(a, 0, 70) * .78 * k; q[:, 2] = s * (2 + .06 * np.abs(a))
        for b, x in ((f'RockV{s}', v), (f'RockH{s}', h), (f'RockS{s}', q)): c['rot'][b] = qm(c['rot'].get(b, np.tile([0, 0, 0, 1.0], (n, 1))), quats(x))
        c['_v%d' % s] = np.clip(a, 0, 70)
    m = np.maximum(c.pop('_v1'), c.pop('_v-1')); x = np.zeros((len(m), 3)); x[:, 0] = -m * .92 * k; c['rot']['Schurz'] = qm(c['rot'].get('Schurz', np.tile([0, 0, 0, 1.0], (len(m), 1))), quats(x))


def zaubern(w, T=.89):
    """Stabstoß nach vorn: kurzes Ausholen, Stoß bei 0,24 s."""
    z = {'Spell.scl': (1.35, 1.35, 1.35)}
    posen(w, 'Attack', T, [(0, NULL), (.11, {'Root.pos': (0, -.030, -.035), 'Body': (-9, -20, 0), 'Head': (6, 16, 0), **arme(w, -1, (-.8, -.35, -.45), (-.15, .55, .60), (-.25, 1, -.35)), **arme(w, 1, (.55, -.75, .35), (.1, .35, .9)), 'Fuss:Foot-1': (0, 0, -.07), 'Fuss:Foot1': (0, 0, .03), **z}),
        (.24, {'Root.pos': (0, -.055, .085), 'Body': (15, 26, 0), 'Head': (-12, -20, 0), **arme(w, -1, (-.55, .10, .85), (-.25, .25, .95), (-.10, .62, .80)), **arme(w, 1, (.85, -.45, -.25), (.55, .10, .75)), 'Spell.scl': (.75, .75, .75), 'Fuss:Foot1': (0, 0, .13)}), (.40, {'Root.pos': (0, -.050, .080), 'Body': (13, 22, 0), 'Head': (-10, -17, 0), **arme(w, -1, (-.55, .04, .85), (-.25, .20, .95), (-.10, .70, .72)), **arme(w, 1, (.80, -.55, -.20), (.50, .10, .80)), 'Spell.scl': (.85, .85, .85)}), (T, {**NULL, **RAND})]); rock(w, 'Attack'); schweben(w, 'Attack', hoch=.01); tier(w, 'Attack'); brauen(w, 'Attack', lambda p: -.010 * huegel(p, .30, .16), lambda p: -14 * huegel(p, .30, .18)); mund(w, 'Attack', lambda p: .8 * huegel(p, .32, .12), lambda p: -.75 * huegel(p, .30, .20))


def winken(w, T=2.6, s=1):
    """Arm s hebt sich, die Hand winkt viermal; das Schwebende verschwindet solange."""
    t = np.linspace(.42, T - .50, 9); A = lambda b, e: arme(w, s, (s * .95, .06 + b, .34), (s * (.42 + .013 * e), .88, .28), dreh=s * (105 if s > 0 else 62))
    P = [(0, NULL), (.16, {'Body': (2, 0, -s * 2), **arme(w, s, (s * .85, -.55, .30), (s * .25, .35, .85), dreh=s * 45), 'Spell.scl': (.01, .01, .01) if s > 0 else (1, 1, 1)})] + [(a, {**A(.10 * (i % 2), 26 if i % 2 else -26), 'Body': (-2, -s * 5, s * (4 + (i % 2))), 'Head': (-5, s * 4, -s * (7 + 3 * (i % 2))), 'Root.pos': (-s * .018, 0, 0), 'Spell.scl': (.01, .01, .01) if s > 0 else (1, 1, 1)}) for i, a in enumerate(t)] + [(T, {**NULL, **RAND})]
    posen(w, 'Winken', T, P); atmen(w, 'Winken', 1); schweben(w, 'Winken'); tier(w, 'Winken'); blinzeln(w, 'Winken', (.35, 1.7)); brauen(w, 'Winken', lambda p: .014 * huegel(p, .45, .30)); mund(w, 'Winken', lambda p: .62 * huegel(p, .42, .20) * (.75 + .25 * sin(p * TAU * 5)), lambda p: 1.0 * np.clip(1.6 * huegel(p, .50, .28), 0, 1)); lachlider(w, 'Winken', lambda p: huegel(p, .55, .22))


def jubel(w, T=2.2):
    """Zwei Freudensprünge mit erhobenen Armen."""
    H = {**arme(w, 1, (.80, .55, .15), (.35, .95, .15)), **arme(w, -1, (-.80, .55, .15), (-.35, .90, .25), (-.22, 1, .10))}; U = {**arme(w, 1, (.75, -.65, -.25), (.30, .15, .85)), **arme(w, -1, (-.75, -.65, -.25), (-.30, .10, .85))}; f = lambda y, z: {'Fuss:Foot1': (.02, y, z), 'Fuss:Foot-1': (-.02, y * .8, -z)}; P = [(0, NULL)]
    for i, t0 in enumerate((.10, .98)): d = 1 if i == 0 else -1; P += [(t0 + .12, {'Root.pos': (0, -.115, 0), 'Body': (14, 0, 0), 'Head': (4, 0, 0), **U, **f(0, 0)}), (t0 + .38, {'Root.pos': (0, .200, 0), 'Body': (-8, 10 * d, 5 * d), 'Head': (-14, 0, -6 * d), **H, **f(.17, .05 * d)}), (t0 + .62, {'Root.pos': (0, -.075, 0), 'Body': (7, 4 * d, 0), 'Head': (-4, 0, 4 * d), **H, **f(0, 0)}), (t0 + .78, {'Root.pos': (0, -.010, 0), 'Body': (-2, 0, 0), 'Head': (-6, 0, 0), **H})]
    posen(w, 'Jubel', T, P + [(T, NULL)]); rock(w, 'Jubel'); schweben(w, 'Jubel'); tier(w, 'Jubel'); blinzeln(w, 'Jubel', (.55, 1.4), .12); brauen(w, 'Jubel', lambda p: .016 * huegel(p, .5, .35)); mund(w, 'Jubel', lambda p: .95 * np.clip(huegel(p, .25, .16) + huegel(p, .64, .16), 0, 1), lambda p: np.clip(1.7 * huegel(p, .48, .34), 0, 1)); lachlider(w, 'Jubel', lambda p: huegel(p, .5, .28))


def reden(w, T=4.0, links=True):
    """Sprechen mit Mund, Kopf und Hand."""
    r = np.random.default_rng(7); q = np.linspace(0, 1, 41); v = r.uniform(.05, 1, 41) * (np.arange(41) % 2 * .75 + .25); v[[0, 1, 19, 20, 38, 39, 40]] = 0; u = np.clip(r.uniform(-.8, 1.1, 41), 0, 1); auf = lambda p: np.interp(p, q, v)
    P = [(0, NULL)] + [(T * a, {'Body': (b, c, d), 'Head': (e, f, g), **({'Arm1': (h, 0, i), 'Elbow1': (j, 0, k_)} if links else {'Arm-1': (h, 0, -i), 'Elbow-1': (j, 0, -k_)})}) for a, b, c, d, e, f, g, h, i, j, k_ in ((.12, 2, -3, 0, 3, 5, 3, -14, 10, -16, 8), (.26, 3, -5, 1, -4, 8, -3, -26, 18, -26, 20), (.38, 1, -2, 0, 5, 2, 2, -12, 26, -20, 34), (.52, 0, 3, -1, -3, -6, 5, -6, 14, -10, 6), (.66, 3, 4, 0, 4, -8, -3, -30, 12, -34, 10), (.80, 2, 0, 0, -4, 0, 4, -18, 28, -22, 30))] + [(T, NULL)]
    posen(w, 'Reden', T, P); atmen(w, 'Reden', 2); schweben(w, 'Reden'); tier(w, 'Reden'); mund(w, 'Reden', auf, lambda p: .30 + .45 * huegel(p, .16, .07) + .55 * huegel(p, .90, .08) - .25 * huegel(p, .45, .07), lambda p: np.interp(p, q, u) * auf(p)); blinzeln(w, 'Reden', (.7, 2.1, 3.4)); brauen(w, 'Reden', lambda p: .012 * (huegel(p, .26, .06) + huegel(p, .66, .06)) - .005 * huegel(p, .45, .06), lambda p: 6 * huegel(p, .45, .07))


def nicken(w, T=1.5): posen(w, 'Nicken', T, [(0, NULL), (.22, {'Head': (-5, 0, 0)}), (.44, {'Head': (17, 0, 2), 'Body': (3, 0, 0)}), (.66, {'Head': (1, 0, 0)}), (.88, {'Head': (13, 0, -1)}), (1.10, {'Head': (0, 0, 0), 'Body': (0, 0, 0)}), (T, NULL)]); schweben(w, 'Nicken'); tier(w, 'Nicken'); blinzeln(w, 'Nicken', (.46,), .12); brauen(w, 'Nicken', lambda p: .008 * huegel(p, .3, .2)); mund(w, 'Nicken', None, lambda p: .22 + .60 * huegel(p, .5, .22))


def fallen(w, T=1.5):
    """Getroffen: taumeln, Knie geben nach, auf den Rücken fallen und liegen bleiben."""
    h = w.P['Body'][1]; A = lambda a, z, e=-16: {'Arm1': (a, 0, z), 'Arm-1': (a, 0, -z), 'Elbow1': (e, 0, 0), 'Elbow-1': (e, 0, 0)}
    W = lambda r, l, stab, lr=(.6, .3, .7): {**arme(w, -1, *r, stab), **arme(w, 1, l, lr)}
    posen(w, 'Fallen', T, [(0, NULL), (.13, {'Root.pos': (0, -.02, -.08), 'Body': (-18, 14, 6), 'Head': (-20, -12, 8), **W(((-.80, .10, .45), (-.45, .55, .70)), (.85, .10, .40), (-.30, .92, .25), (.45, .70, .50))}), (.42, {'Root.pos': (0, -.15 * h, -.10), 'Body': (14, -10, -6), 'Head': (20, 0, -10), **W(((-.75, -.55, .35), (-.35, .10, .90)), (.70, -.65, .30), (-.42, .86, .28), (.2, -.2, .95))}), (.80, {'Root': (-82, 0, 0), 'Root.pos': (0, .24, -.14), 'Body': (-6, 0, 0), 'Head': (-12, 0, 6), **W(((-.88, .10, .45), (-.80, .15, .58)), (.85, .25, .45), (-.22, .97, .10), (.75, .35, .55))}),
        (.94, {'Root': (-74, 0, 0), 'Root.pos': (0, .27, -.14), 'Body': (0, 0, 0), 'Head': (8, 0, 4), **W(((-.92, .02, .28), (-.88, .05, .30)), (.90, .20, .22), (-.26, .96, .05), (.85, .35, .30))}), (1.08, {'Root': (-87, 0, 0), 'Root.pos': (0, .24, -.14), 'Head': (-4, 10, 8), **W(((-.95, -.02, .00), (-.96, .02, .02)), (.92, .30, .00), (-.30, .95, .00), (.80, .58, .04))}), (T, {'Root': (-88, 0, 0), 'Root.pos': (0, .24, -.14), 'Head': (-3, 14, 10), **W(((-.95, -.04, -.03), (-.97, .02, .00)), (.92, .30, -.03), (-.31, .95, -.01), (.78, .60, .02))})], frei=[(0, 0), (.42, 0), (.76, 1), (T, 1)])
    rock(w, 'Fallen', .6); t = w.clips['Fallen']['t']; zu = lambda p: np.clip((np.asarray(p) * T - .62) / .2, 0, 1)
    for s in (1, -1): w.dazu('Fallen', f'Lid{s}', lambda p: (66 * zu(p), 0 * p, 0 * p))
    mund(w, 'Fallen', lambda p: .85 * huegel(p, .18, .14) + .22 * zu(p), lambda p: -.9 * huegel(p, .25, .20) - .35 * zu(p)); brauen(w, 'Fallen', lambda p: .012 * huegel(p, .1, .1)); w.boden = [('Fallen', .52)]


def bewegungen(w): fuss(w); ruhe(w); laufen(w); zaubern(w); winken(w); jubel(w); reden(w); nicken(w); fallen(w)


def haendler(w):
    fuss(w); ruhe(w); winken(w, 2.8, -1); reden(w, 4.4, False); nicken(w); H = lambda *a: a
    # Zeigen: mit der freien Hand auf die Ware weisen, zurück zum Kunden schauen
    posen(w, 'Zeigen', 2.4, [(0, NULL), (.20, {'Body': (2, 6, 0), 'Arm-1': (-10, 0, -14)}), (.55, {'Body': (2, -24, 2), 'Head': (-2, -26, -3), 'Arm-1': (-52, 40, -50), 'Elbow-1': (-22, 0, 0)}), (1.15, {'Body': (2, -22, 2), 'Head': (-3, 6, 5), 'Arm-1': (-56, 40, -54), 'Elbow-1': (-14, 0, 0)}), (1.65, {'Body': (2, -20, 1), 'Head': (4, 12, 4), 'Arm-1': (-50, 36, -48), 'Elbow-1': (-24, 0, 0)}), (2.4, NULL)]); blinzeln(w, 'Zeigen', (.5, 1.3)); brauen(w, 'Zeigen', lambda p: .014 * huegel(p, .6, .16)); mund(w, 'Zeigen', lambda p: .6 * huegel(p, .5, .22) * (.6 + .4 * sin(p * TAU * 6)) ** 2)
    # Lachen: Bauch hüpft, Kopf im Nacken, Hand am Bauch
    P = [(0, NULL), (.25, {'Body': (6, 0, 0), 'Head': (8, 0, 0), 'Arm-1': (-24, 34, 4), 'Elbow-1': (-58, 30, 0)})] + [(.50 + .15 * i, {'Body': (-11 + 4 * (i % 2), 0, 2), 'Head': (-15 + 5 * (i % 2), 0, 4 - 2 * (i % 2)), 'Root.pos': (0, -.012 * (i % 2), 0), 'Arm-1': (-28, 38, 6), 'Elbow-1': (-66, 34, 0)}) for i in range(9)] + [(2.6, NULL)]; posen(w, 'Lachen', 2.6, P)
    for s in (1, -1): w.dazu('Lachen', f'Lid{s}', lambda p: (42 * np.clip(huegel(p, .45, .24) * 1.3, 0, 1), 0 * p, 0 * p))
    brauen(w, 'Lachen', lambda p: .013 * huegel(p, .45, .28)); mund(w, 'Lachen', lambda p: huegel(p, .45, .25) * (.75 + .25 * sin(p * TAU * 8.7)), lambda p: np.clip(1.5 * huegel(p, .5, .30), 0, 1))
    # Münzwurf: schnippen, hoch, auffangen; der Blick folgt der Münze
    posen(w, 'Muenzwurf', 1.9, [(0, NULL), (.22, {'Arm1': (10, 0, 4), 'Elbow1': (12, 0, 0), 'Root.pos': (0, -.015, 0)}), (.36, {'Arm1': (-22, 0, 8), 'Elbow1': (-30, 0, 0), 'Head': (-12, 12, 0), 'Root.pos': (0, 0, 0)}), (.75, {'Arm1': (-8, 0, 6), 'Elbow1': (-10, 0, 0), 'Head': (-24, 14, 0)}), (1.12, {'Arm1': (-10, 0, 6), 'Elbow1': (-12, 0, 0), 'Head': (-4, 12, 0)}), (1.24, {'Arm1': (8, 0, 4), 'Elbow1': (8, 0, 0), 'Head': (8, 10, 0)}), (1.9, NULL)])
    w.schieb('Muenzwurf', 'Muenze', lambda p: (0 * p, np.where((p > .185) & (p < .625), .70 * 4 * np.clip((p - .185) / .44, 0, 1) * (1 - np.clip((p - .185) / .44, 0, 1)), 0), 0 * p)); w.dazu('Muenzwurf', 'Muenze', lambda p: (-360 * 5 * np.clip((p - .185) / .44, 0, 1), 360 * p, 0 * p)); blick(w, 'Muenzwurf', lambda p: (24 * huegel(p, .40, .14), 10 * huegel(p, .40, .30))); brauen(w, 'Muenzwurf', lambda p: .012 * huegel(p, .4, .15)); mund(w, 'Muenzwurf', lambda p: .35 * huegel(p, .40, .12), lambda p: .25 + .7 * huegel(p, .78, .18), lambda p: .8 * huegel(p, .40, .12)); blinzeln(w, 'Muenzwurf', (1.5,))
    # Staunen: beide Brauen hoch, kurzer Schritt zurück
    [schweben(w, c) for c in ('Zeigen', 'Lachen')]; [atmen(w, c, 1) for c in ('Zeigen',)]
