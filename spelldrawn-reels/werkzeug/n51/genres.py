# genres.py: Stilrichtungen als Bausteine. Jede Funktion: (nb Taktschläge, bpm, ton 'f#', seed, sk Skala, prog Akkordstufen, drop Schlag des Einsatzes, ende Schlag des Schlusses) -> Stueck
import numpy as np, beat, klang as X
from beat import Stueck, st, akk, m
def _mel(seed, sk, prog, takte, dichte=.6, umf=(4, 13), lang=False):
    """Melodie: Motiv über zwei Takte, wird wiederholt und am Ende abgewandelt. Liefert [(Schlag, Stufe, Länge in Sechzehnteln)]"""
    r = np.random.default_rng(seed); R = {False: [(0, 3, 6, 8, 11, 14), (0, 2, 3, 6, 10, 12), (0, 4, 6, 7, 10, 14), (0, 3, 4, 7, 8, 12, 14), (2, 4, 6, 10, 12, 15)], True: [(0, 6, 12), (0, 8), (0, 4, 8, 12), (0, 6, 8, 14)]}[lang]; a, b = R[r.integers(len(R))], R[r.integers(len(R))]; x = int(r.integers(umf[0] + 2, umf[1] - 2)); M = []
    for rh in (a, b):
        z = []
        for i, p in enumerate(rh): x = int(np.clip(x + r.choice((-2, -1, -1, 1, 1, 2, 3, -3)), *umf)); z.append((p, x, (rh[i + 1] if i + 1 < len(rh) else 16) - p))
        M.append(z)
    o = []
    for t in range(takte):
        g = prog[t % len(prog)]
        for p, s, l in M[t % 2]:
            q = s if p % 8 else min((c for c in (g, g + 2, g + 4, g + 7, g + 9, g + 11, g - 3, g - 5, g + 14) if umf[0] <= c <= umf[1]), key=lambda c: abs(c - s), default=s)
            if t % 4 == 3 and p >= 8: q += 2 if s < umf[1] - 2 else -2
            o.append((t * 4 + p / 4, q, l))
    return o
def _rahmen(S, nb, drop, ende, ton, sk, prog, hart=1., auftakt=True):
    K = S.K; S.spur('sfx', -17, h=.2).spur('gross', -14, h=.25)
    if auftakt and drop > 0:
        S.setz('sfx', max(0, drop - 2), K.steig(min(2, drop) * S.b, 300, 9000), .8); S.setz('sfx', 0, X.wusch(.8, 300, 5000), .5)
    S.setz('gross', drop, K.wucht(1.6, 34, 2.4), .9 * hart); S.setz('sfx', drop, K.crash(.9), .45)
    if ende < nb: S.setz('gross', ende, K.wucht(2.2, 31, 2.8), 1.05 * hart); S.setz('sfx', ende, K.crash(1.2), .45)
    return S
def _takte(drop, ende): return int(np.ceil((ende - drop) / 4))
def ukg(nb, bpm=132, ton='a', seed=1, sk='moll', prog=(0, 5, 3, 4), drop=4, ende=28):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=1.2, lu=-12); K = S.K; S.spur('kick', -14).spur('sn', -17, h=.15).spur('hat', -25).spur('bass', -14, sc=.3, k=1.2).spur('org', -19, h=.2, sc=.3, lo=180).spur('vox', -21, h=.35, e=.3, lo=300).spur('perc', -27, h=.2); _rahmen(S, nb, drop, ende, ton, sk, prog)
    for p in np.arange(0, drop, 1.5): S.setz('org', p, K.epiano(st(ton + '4', sk, prog[0] + int(p) % 5), .5), .8); S.setz('perc', p + .5, K.shaker(), .7)
    for t in range(_takte(drop, ende)):
        b = drop + 4 * t; g = prog[t % len(prog)]; S.muster('kick', b, 'x.....x...x.....' if t % 2 else 'x.........x..o..', K.kick('kurz' if 0 else 'trap')); S.muster('sn', b, '....x.......x...' if t % 4 < 3 else '....x..o.o..x.o.', K.snare('trap')); S.muster('hat', b, '..x-..x-..x-..xo', K.hat(.03), swing=.28); S.muster('hat', b, '..x...x...x...x.', K.ohat(.08), v=.55); S.muster('perc', b, 'x-xox-xox-xox-xo', K.shaker(), swing=.28)
        for p, l, n in ((0, 3, 0), (3.5, 1.5, 0), (6, 2, 4), (9, 2, 0), (11.5, 3, 2)): S.setz('bass', b + p / 4, K.reese(st(ton + '1', sk, g + n), l / 4 * S.b, 900), 1)
        for p in (.5, 1.75, 2.5, 3.75): S.setz('org', b + p, K.orgel(st(ton + '3', sk, g), .22) + 0 if 0 else K.epiano(st(ton + '3', sk, g + 2), .3), .8); S.setz('org', b + p, K.supersaw(akk(ton + '3', sk, g, 4), .16 * S.b * 1.6, fc=1800, umf=1500), .55)
    for p, n, l in _mel(seed, sk, prog, _takte(drop, ende)): 
        if drop + p < ende: S.setz('vox', drop + p, K.chor([st(ton + '4', sk, n)], l / 4 * S.b * .7, 'a' if n % 2 else 'o', a=.01, r=.08), .9)
    if ende < nb: S.setz('org', ende, K.epiano(st(ton + '3', sk, 0), 2), 1); S.setz('org', ende, K.supersaw(akk(ton + '3', sk, 0, 5), 2 * S.b, fc=2600, r=1), .8); S.setz('bass', ende, K.sub(st(ton + '1', sk, 0), 3 * S.b), 1)
    return S
def phonk(nb, bpm=140, ton='e', seed=1, sk='phr', prog=(0, 0, 1, 0), drop=4, ende=28, langsam=False):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=1.4, lu=-11); K = S.K; S.spur('kick', -12, k=1.3).spur('sn', -17, h=.1).spur('hat', -25).spur('bass', -12, sc=.25, k=2.2).spur('cow', -16, h=.15, e=.15, k=1.4).spur('vox', -23, h=.4).spur('perc', -24, h=.1); _rahmen(S, nb, drop, ende, ton, sk, prog, 1.1)
    M = _mel(seed, sk, prog, 2, umf=(0, 9)); 
    for p, n, l in M:
        if p < drop: S.setz('cow', p, K.cow(st(ton + '4', sk, n), .2), .55)
    for t in range(_takte(drop, ende)):
        b = drop + 4 * t; g = prog[t % len(prog)]; S.muster('kick', b, 'x..x..x.x..x..x.' if t % 2 else 'x..x..x...x.x...', K.kick('trap')); S.muster('sn', b, '....x.......x..o', K.clap()); S.muster('hat', b, 'xoxoxoxoxoxoxoxx', K.hat(.025)); S.muster('perc', b, '..o..o....o..o..', K.tom(m('g3'), .06))
        for p, l in ((0, 3), (3, 3), (6, 2), (8, 3), (11, 3), (14, 2)): S.setz('bass', b + p / 4, K.b808(st(ton + '1', sk, g), l / 4 * S.b, 4.2), 1)
        S.setz('vox', b, K.chor(akk(ton + '3', sk, g, 3), 3.8 * S.b, 'o', a=.05, r=.2), .8)
    for p, n, l in _mel(seed, sk, prog, _takte(drop, ende), umf=(0, 9)):
        if drop + p < ende: S.setz('cow', drop + p, K.cow(st(ton + '4', sk, n), .24), 1)
    if ende < nb: S.setz('bass', ende, K.b808(st(ton + '1', sk, 0), 4 * S.b, 4), 1); S.setz('cow', ende, K.cow(st(ton + '4', sk, 0), .5), 1); S.setz('vox', ende, K.chor(akk(ton + '3', sk, 0, 4), 3 * S.b, 'a', a=.02, r=1), 1.1)
    return S
def dnb(nb, bpm=172, ton='c', seed=1, sk='moll', prog=(0, 5, 2, 6), drop=8, ende=48, hell=True):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=2.4, lu=-12); K = S.K; S.spur('kick', -14).spur('sn', -15, h=.12).spur('hat', -24).spur('bass', -14, sc=.35).spur('pad', -20, h=.4, sc=.3, lo=200).spur('kl', -19, h=.4, e=.3, lo=200).spur('vox', -22, h=.5, e=.2); _rahmen(S, nb, drop, ende, ton, sk, prog, .8)
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[(t // 2) % len(prog)]
        if t % 2 == 0: S.setz('pad', b, K.pad(akk(ton + '3', sk, g, 4), 8 * S.b, fc=1800 if b >= drop else 900, a=.3, r=.5), 1)
        if b < drop: continue
        S.muster('kick', b, 'x.........x.....' if t % 2 == 0 else 'x..x......x..x..', K.kick('trap')); S.muster('sn', b, '....x.......x...' if t % 4 < 3 else '....x..o.o..x.xo', K.snare('trap')); S.muster('hat', b, 'x-oxx-ox-xoxx-ox', K.hat(.028)); S.muster('hat', b, '..x...x...x...x.', K.ride(.15), v=.5)
        for p, l, n in (((0, 6, 0), (6, 4, 0), (10, 3, 4), (13, 3, 2)) if t % 2 == 0 else ((0, 4, 0), (5, 3, 6), (8, 6, 4))): S.setz('bass', b + p / 4, K.reese(st(ton + '1', sk, g + n), l / 4 * S.b, 500, 1.5), 1)
    for p, n, l in _mel(seed, sk, [q for q in prog for _ in '12'], int(np.ceil(ende / 4)), lang=not hell):
        if p < ende: S.setz('kl', p, K.klavier(st(ton + '4', sk, n), max(.5, l / 4 * S.b)), .9 if p >= drop else .6)
    for b in range(drop, int(ende) - 7, 16): S.setz('vox', b, K.chor(akk(ton + '4', sk, prog[0], 3), 6 * S.b, 'a', a=.3, r=.8), .7)
    if ende < nb: S.setz('pad', ende, K.pad(akk(ton + '3', sk, 0, 5), 4 * S.b, fc=2400, a=.02, r=1.5), 1.2); S.setz('kl', ende, K.klavier(st(ton + '4', sk, 0), 3), 1); S.setz('bass', ende, K.sub(st(ton + '1', sk, 0), 4 * S.b), 1)
    return S
def house(nb, bpm=124, ton='g', seed=1, sk='moll', prog=(0, 3, 5, 4), drop=4, ende=28, afro=False):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=1.8, lu=-12); K = S.K; S.spur('kick', -13).spur('clap', -18, h=.2).spur('hat', -25).spur('perc', -22, h=.25).spur('bass', -15, sc=.5, k=1.1).spur('akk', -18, h=.3, e=.25, sc=.5, lo=180).spur('mel', -19, h=.35, e=.35, lo=250); _rahmen(S, nb, drop, ende, ton, sk, prog)
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[t % len(prog)]; an = b >= drop
        for p in ((0, .75, 1.5, 2.25, 3) if not afro else (0, 1.5, 2.5, 3.25)): S.setz('akk', b + p, K.pluck(st(ton + '3', sk, g + (0, 2, 4, 7, 4)[int(p * 2) % 5]), .3, umf=3200) if not an else K.supersaw(akk(ton + '3', sk, g, 4), .22, fc=2600, umf=2200), .9 if an else .6)
        if not an: S.muster('perc', b, 'o..o..o.o..o..o.', K.log(m('c4'), .12)); continue
        S.muster('kick', b, 'x...x...x...x...', K.kick('trap')); S.muster('clap', b, '....x.......x...', K.clap()); S.muster('hat', b, '..x...x...x...x.', K.ohat(.1)); S.muster('hat', b, 'x-x-x-x-x-x-x-xo', K.hat(.025), v=.6); S.muster('perc', b, 'x..o..x.o..x..o.' if afro else '...o..o....o.o..', lambda i: K.log(m('c4') + (0, 3, 7, 5)[i % 4], .14) if afro else K.rim())
        for p, l, n in ((.5, 1.5, 0), (1.5, 1, 0), (2.5, 1, 4), (3.5, .5, 6)) if not afro else ((0, 2, 0), (1.75, 1, 0), (2.75, 1.25, 4)): S.setz('bass', b + p, K.log(st(ton + '1', sk, g + n) + 12, l * S.b) if afro else K.acid(st(ton + '1', sk, g + n) + 12, l * S.b * .8, 300, 900, 3), 1)
    for p, n, l in _mel(seed, sk, prog, _takte(drop, ende)):
        if drop + p < ende: S.setz('mel', drop + p, K.glocke(st(ton + '4', sk, n), .5) if afro else K.pluck(st(ton + '4', sk, n), max(.18, l / 4 * S.b * .7), umf=6000), .9)
    if ende < nb: S.setz('akk', ende, K.supersaw(akk(ton + '3', sk, 0, 5), 2 * S.b, fc=3600, r=1), 1); S.setz('mel', ende, K.glocke(st(ton + '5', sk, 0), 1.5), .8); S.setz('bass', ende, K.sub(st(ton + '1', sk, 0), 3 * S.b), 1)
    return S
def techno(nb, bpm=140, ton='f', seed=1, sk='phr', prog=(0, 0, 1, 0), drop=4, ende=32):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=2.6, lu=-11.5); K = S.K; S.spur('kick', -11, k=1.6).spur('rumpel', -20, sc=.8, h=.2).spur('hat', -23).spur('clap', -20, h=.3).spur('acid', -16, e=.2, sc=.4, lo=90).spur('hoov', -19, h=.3, sc=.4, lo=150).spur('sirene', -24, h=.4); _rahmen(S, nb, drop, ende, ton, sk, prog, 1.1)
    r = np.random.default_rng(seed); Q = [(int(r.choice((0, 0, 0, 3, 5, 7, 1))), r.random() < .75, r.random()) for _ in range(16)]
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[t % len(prog)]; an = b >= drop
        for i, (n, on, a) in enumerate(Q):
            if on and b + i / 4 < ende: S.setz('acid', b + i / 4, K.acid(st(ton + '2', sk, g + n), .22 * S.b, 260 + (900 if an else 100) * a, 1500 + 3500 * a * (1 if an else .3), 9), .9 if an else .55)
        if not an: continue
        S.muster('kick', b, 'x...x...x...x...', K.kick('trap')); S.muster('hat', b, '..x...x...x...x.', K.ohat(.09)); S.muster('hat', b, '-x-x-x-x-x-x-xxx', K.hat(.02), v=.6); S.muster('rumpel', b, '..xx..xx..xx..xx', K.sub(st(ton + '1', sk, g), .1)); S.muster('clap', b, '....x.......x...', K.clap()) if t % 2 else None
        if t % 2 == 1: S.setz('hoov', b, K.hoover([st(ton + '3', sk, g), st(ton + '3', sk, g + 4)], 1.2 * S.b), 1); S.setz('hoov', b + 2.5, K.hoover([st(ton + '3', sk, g + 1)], .6 * S.b), .8)
    if ende < nb: S.setz('hoov', ende, K.hoover(akk(ton + '3', sk, 0, 3), 2 * S.b), 1); S.setz('rumpel', ende, K.sub(st(ton + '1', sk, 0), 3 * S.b), 1.2)
    return S
def dubstep(nb, bpm=140, ton='e', seed=1, sk='phr', prog=(0, 0, 5, 1), drop=8, ende=32):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=2.2, lu=-11.5); K = S.K; S.spur('kick', -12).spur('sn', -13, h=.15).spur('hat', -26).spur('growl', -13, sc=.3, k=1.4).spur('sub', -15, sc=.3).spur('str', -20, h=.4, lo=180).spur('vox', -21, h=.4); _rahmen(S, nb, drop, ende, ton, sk, prog, 1.2); r = np.random.default_rng(seed)
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[t % len(prog)]
        if b < drop:
            for i in range(8): S.setz('str', b + i / 2, K.streich([st(ton + '4', sk, g + (0, 2, 4, 2, 7, 4, 2, 1)[i])], .35 * S.b, kurz=True), .5 + .05 * (i + 8 * t))
            S.setz('vox', b, K.chor(akk(ton + '3', sk, g, 3), 3.8 * S.b, 'o', a=.6, r=.3), .7); continue
        S.muster('kick', b, 'x.....x.........' if t % 2 == 0 else 'x..x......x.....', K.kick('trap')); S.muster('sn', b, '........x.......', K.snare('gross')); S.muster('hat', b, 'x-x-x-x-x-xox-xx', K.hat(.025)); S.setz('sub', b, K.sub(st(ton + '1', sk, g), 3.8 * S.b), 1); p = 0
        while p < 16: l = int(r.choice((2, 2, 3, 4, 1, 1))); l = min(l, 16 - p); S.setz('growl', b + p / 4, K.growl(st(ton + '1', sk, g + int(r.choice((0, 0, 0, 1, 4)))) + (12 if r.random() < .25 else 0), l / 4 * S.b * .92, float(r.choice((2, 4, 6, 8, 12))), 4.5, 200, float(r.choice((1800, 2600, 4200)))), 1) if r.random() < .86 else None; p += l
    if ende < nb: S.setz('growl', ende, K.growl(st(ton + '1', sk, 0), 2 * S.b, 1.5, 4), 1); S.setz('vox', ende, K.chor(akk(ton + '3', sk, 0, 4), 3 * S.b, 'a', a=.02, r=1), 1.2); S.setz('sub', ende, K.sub(st(ton + '1', sk, 0), 3 * S.b), 1)
    return S
def trap(nb, bpm=146, ton='g', seed=1, sk='hm', prog=(0, 5, 3, 4), drop=4, ende=28, inst='glocke'):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=1.8, lu=-12); K = S.K; S.spur('kick', -14).spur('sn', -16, h=.12).spur('hat', -23).spur('bass', -12, sc=.2, k=1.6).spur('mel', -17, h=.3, e=.25, lo=220).spur('pad', -23, h=.4, lo=200, sc=.2); _rahmen(S, nb, drop, ende, ton, sk, prog); f = dict(glocke=lambda n, d: K.glocke(n, .6), klavier=lambda n, d: K.klavier(n, max(.4, d)), saite=lambda n, d: K.saite(n, .9), lead=lambda n, d: K.lead(n, max(.15, d * .9)), pluck=lambda n, d: K.pluck(n, .3, umf=5200))[inst]; r = np.random.default_rng(seed + 5)
    for t in range(_takte(drop, ende)):
        b = drop + 4 * t; g = prog[t % len(prog)]; S.muster('kick', b, 'x......x..x.....' if t % 2 == 0 else 'x..x...x......x.', K.kick('trap')); S.muster('sn', b, '........x.......' if t % 4 < 3 else '........x...o.xx', K.snare('trap')); S.muster('sn', b, '........x.......', K.clap(), v=.6)
        for i in range(8):
            w = r.random(); S.setz('hat', b + i / 2, K.hat(.03), .9)
            if w < .3: [S.setz('hat', b + i / 2 + k / 8 * .5 * 2 / 2, K.hat(.02), .5) for k in (1, 2, 3)]
            elif w < .8: S.setz('hat', b + i / 2 + .25, K.hat(.025), .6)
        for p, l, n in ((0, 5, 0), (7, 3, 0), (10, 5, 0)) if t % 2 == 0 else ((0, 3, 0), (3, 4, 0), (7, 5, 4), (14, 2, 6)): S.setz('bass', b + p / 4, K.b808(st(ton + '1', sk, g + n), l / 4 * S.b, 3.0), 1)
    for t in range(int(np.ceil(ende / 4))): S.setz('pad', 4 * t, K.pad(akk(ton + '3', sk, prog[t % len(prog)], 3), 4 * S.b, fc=1300, a=.2, r=.4), 1)
    for p, n, l in _mel(seed, sk, prog, int(np.ceil(ende / 4))):
        if p < ende: S.setz('mel', p, f(st(ton + '4', sk, n), l / 4 * S.b), .95 if p >= drop else .75)
    if ende < nb: S.setz('bass', ende, K.b808(st(ton + '1', sk, 0), 4 * S.b, 2.6), 1); S.setz('mel', ende, f(st(ton + '4', sk, 7), 1.5), 1); S.setz('pad', ende, K.pad(akk(ton + '3', sk, 0, 4), 3 * S.b, fc=2000, a=.02, r=1.2), 1.4)
    return S
def lofi(nb, bpm=84, ton='d', seed=1, sk='dur', prog=(0, 5, 1, 4), drop=0, ende=16):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=1.4, damp=3500, ziel='weich', lu=-15); K = S.K; S.spur('kick', -17, hi=4000).spur('sn', -21, h=.15, hi=7000).spur('hat', -30).spur('bass', -18, sc=.2).spur('ep', -17, h=.25, hi=5000).spur('mel', -20, h=.35, e=.3).spur('knist', -38); S.spur('sfx', -20, h=.2).spur('gross', -22, h=.3); r = np.random.default_rng(seed); S.setz('knist', 0, X.regen(min(nb * S.b, 14)), 1)
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[t % len(prog)]; [S.setz('ep', b + .02 * i, K.epiano(n, 2.6 * S.b), .8) for i, n in enumerate(akk(ton + '3', sk, g, 4))]; [S.setz('ep', b + 2.5 + .02 * i, K.epiano(n, 1.2 * S.b), .55) for i, n in enumerate(akk(ton + '3', sk, g, 4))]
        S.muster('kick', b, 'x......xx.......', K.kick('trap'), swing=.2); S.muster('sn', b, '....x.......x...', K.rim() if t % 2 and 0 else K.snare('trap'), v=.8); S.muster('hat', b, 'x-x-x-xox-x-x-x-', K.hat(.03), swing=.3); S.setz('bass', b, K.sub(st(ton + '1', sk, g) + 12, 1.6 * S.b), 1); S.setz('bass', b + 2.5, K.sub(st(ton + '1', sk, g + 4), 1.2 * S.b), .8)
    for p, n, l in _mel(seed, sk, prog, int(np.ceil(ende / 4)), lang=True):
        if p < ende: S.setz('mel', p + r.normal(0, .015), K.saite(st(ton + '4', sk, n), .9, .4), .8)
    if ende < nb: [S.setz('ep', ende + .04 * i, K.epiano(n, 3 * S.b), .9) for i, n in enumerate(akk(ton + '3', sk, 0, 5))]; S.setz('bass', ende, K.sub(st(ton + '1', sk, 0) + 12, 3 * S.b), 1)
    return S
def kino(nb, bpm=100, ton='d', seed=1, sk='moll', prog=(0, 5, 2, 6), drop=8, ende=28, chor=True):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=3.2, damp=4500, ziel='kino', lu=-13); K = S.K; S.spur('taiko', -14, h=.3).spur('str', -18, h=.35, lo=150).spur('blech', -16, h=.35).spur('chor', -19, h=.5, lo=150).spur('kl', -21, h=.4).spur('sub', -17); _rahmen(S, nb, drop, ende, ton, sk, prog, 1.2)
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[t % len(prog)]; an = b >= drop; ln = min(1, .45 + .55 * b / max(1, drop))
        for i in range(16 if an else 8): S.setz('str', b + i * (.25 if an else .5), K.streich([st(ton + '4', sk, g + (0, 2, 4, 7, 4, 2, 0, 2)[i % 8])], .2 * S.b if an else .4 * S.b, kurz=True), ln * (1 if i % 4 == 0 else .7))
        if not an: S.setz('kl', b, K.klavier(st(ton + '3', sk, g), 3.5 * S.b), .8); S.setz('kl', b + 2, K.klavier(st(ton + '4', sk, g + 4), 1.8 * S.b), .6); continue
        S.setz('blech', b, K.blech(akk(ton + '2', sk, g, 3) + [st(ton + '3', sk, g)], 3.6 * S.b), 1); S.setz('sub', b, K.sub(st(ton + '1', sk, g), 3.8 * S.b), 1); S.muster('taiko', b, 'x..o..x.o.x...oo' if t % 2 else 'x..o..x...x.o...', lambda i: K.taiko(36 + (i % 3) * 3, .45))
        if chor: S.setz('chor', b, K.chor(akk(ton + '4', sk, g, 3), 3.8 * S.b, 'a', a=.08, r=.3), 1)
    for p, n, l in _mel(seed, sk, prog, _takte(drop, ende), lang=True, umf=(3, 11)):
        if drop + p < ende: S.setz('blech', drop + p, K.blech([st(ton + '4', sk, n)], l / 4 * S.b * .95), .8)
    if ende < nb: S.setz('blech', ende, K.blech(akk(ton + '2', sk, 0, 4), 3 * S.b, r=1), 1.1); S.setz('chor', ende, K.chor(akk(ton + '4', sk, 0, 4), 3 * S.b, 'a', a=.02, r=1.4), 1.1); S.setz('sub', ende, K.sub(st(ton + '1', sk, 0), 4 * S.b), 1); S.setz('taiko', ende, K.taiko(34, .9), 1)
    return S
def wave_(nb, bpm=112, ton='a', seed=1, sk='moll', prog=(0, 5, 6, 4), drop=4, ende=24):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=2.4, lu=-12.5); K = S.K; S.spur('kick', -13).spur('sn', -15, h=.3).spur('hat', -26).spur('bass', -15, sc=.4).spur('arp', -20, h=.25, e=.3, sc=.3, lo=200).spur('pad', -21, h=.35, sc=.3, lo=160).spur('lead', -18, h=.35, e=.3, lo=250); _rahmen(S, nb, drop, ende, ton, sk, prog, .9)
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[t % len(prog)]; an = b >= drop; S.setz('pad', b, K.supersaw(akk(ton + '3', sk, g, 4), 3.9 * S.b, fc=2200 if an else 900, a=.15, r=.3), 1)
        for i in range(16): S.setz('arp', b + i / 4, K.pluck(st(ton + '4', sk, g + (0, 2, 4, 7, 9, 7, 4, 2)[i % 8]), .16, umf=4200 if an else 1500), .8 if an else .6)
        if not an: continue
        S.muster('kick', b, 'x.......x.x.....' if t % 2 else 'x.......x.......', K.kick('trap')); S.muster('sn', b, '....x.......x...', K.snare('gross')); S.muster('hat', b, 'x-x-x-x-x-x-x-x-', K.hat(.03))
        for i in range(8): S.setz('bass', b + i / 2, K.acid(st(ton + '1', sk, g) + 12 * (i % 2), .4 * S.b, 350, 1100, 2), .9)
    for p, n, l in _mel(seed, sk, prog, _takte(drop, ende), lang=True):
        if drop + p < ende: S.setz('lead', drop + p, K.lead(st(ton + '4', sk, n), l / 4 * S.b * .95), .9)
    if ende < nb: S.setz('pad', ende, K.supersaw(akk(ton + '3', sk, 0, 5), 3 * S.b, fc=3400, r=1.3), 1.2); S.setz('bass', ende, K.sub(st(ton + '1', sk, 0), 3 * S.b), 1)
    return S
def hard(nb, bpm=155, ton='f#', seed=1, sk='moll', prog=(0, 5, 2, 6), drop=8, ende=40):
    S = Stueck(bpm, nb * 60 / bpm, seed, t60=1.8, lu=-11); K = S.K; S.spur('kick', -10, k=2.2).spur('clap', -19, h=.2).spur('hat', -24).spur('lead', -14, h=.3, e=.2, sc=.55, lo=180).spur('akk', -18, h=.3, sc=.55, lo=150).spur('kl', -18, h=.4, lo=150); _rahmen(S, nb, drop, ende, ton, sk, prog, 1.0)
    M = _mel(seed, sk, prog, int(np.ceil(ende / 4)), umf=(3, 11))
    for p, n, l in M:
        if p < drop: S.setz('kl', p, K.klavier(st(ton + '4', sk, n), .6), .8)
        elif p < ende: S.setz('lead', p, K.supersaw([st(ton + '4', sk, n), st(ton + '3', sk, n)], l / 4 * S.b * .9, fc=6500, umf=2500), 1)
    for t in range(int(np.ceil(ende / 4))):
        b = 4 * t; g = prog[t % len(prog)]; S.setz('akk', b, K.supersaw(akk(ton + '3', sk, g, 4), 3.8 * S.b, fc=1200 if b < drop else 3000, a=.03, r=.2), 1)
        if b < drop: continue
        for i in range(4): S.setz('kick', b + i, K.kick('trap'), 1); S.setz('kick', b + i + .02, K.b808(st(ton + '1', sk, g), .75 * S.b, 6), .55); S.pump.append((b + i) * S.b)
        S.muster('clap', b, '....x.......x...', K.clap()); S.muster('hat', b, '..x...x...x...x.', K.ohat(.09))
    if ende < nb: S.setz('lead', ende, K.supersaw(akk(ton + '3', sk, 0, 5), 3 * S.b, fc=6000, r=1.2), 1); S.setz('kick', ende, K.b808(st(ton + '1', sk, 0), 3 * S.b, 5), .9)
    return S
