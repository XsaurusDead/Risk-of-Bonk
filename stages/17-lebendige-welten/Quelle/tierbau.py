"""Gemeinsames Gerüst für friedliche Tiere: Vierbeiner und Zweibeiner mit Skelett, Atmen, Blinzeln, Umschauen, Fressen, Gehen und Laufen.
Knochen Vierbeiner: Root > Hinten > Body > Neck > Head > Kiefer, Ear±1, Eye±1; Hinten > Tail0…; Läufe V±1/VK±1/VF±1 (vorn), H±1/HK±1/HF±1 (hinten).
Knochen Zweibeiner: Root > Body > Neck > Head > Kiefer, Eye±1; Body > Wing±1 > Spitze±1, Tail; Beine B±1/K±1/F±1."""
import numpy as np
import sdfn as S3
from wesen import Wesen, V3
from wteile import *
from natur import norm
from bewegung import bein, ik, gang, posen, leer, sin, cos
TAU = 2 * np.pi
SEITEN = (1, -1)
def glocke(p, m, b): return np.exp(-((np.asarray(p) - m) / b) ** 2)
def sp(s, p): return (s * p[0], p[1], p[2])


def vierbein(name, de, gr, G, tri=(6500, 2000), tex=1024, weich=.026, unter=3):
    L = [('Root', None, (0, 0, 0)), ('Hinten', 'Root', (0, *G['hi'])), ('Body', 'Hinten', (0, *G['br'])), ('Neck', 'Body', (0, *G['ha'])), ('Head', 'Neck', (0, *G['ko']))]
    if 'ki' in G: L.append(('Kiefer', 'Head', (0, *G['ki'])))
    for s in SEITEN:
        L.append((f'Eye{s}', 'Head', sp(s, G['auge'])))
        if 'ohr' in G: L.append((f'Ear{s}', 'Head', sp(s, G['ohr'])))
        if 'ohr2' in G: L.append((f'Ear2{s}', f'Ear{s}', sp(s, G['ohr2'])))
        for k, e, q in (('V', 'Body', G['v']), ('H', 'Hinten', G['h'])): L += [(f'{k}{s}', e, sp(s, q[0])), (f'{k}K{s}', f'{k}{s}', sp(s, q[1])), (f'{k}F{s}', f'{k}K{s}', sp(s, q[2]))]
    for i, p in enumerate(G.get('schw', ())): L.append((f'Tail{i}', f'Tail{i - 1}' if i else 'Hinten', (0, *p) if len(p) == 2 else p))
    for i, p in enumerate(G.get('ruessel', ())): L.append((f'Nase{i}', f'Nase{i - 1}' if i else 'Head', (0, *p)))
    b = G.get('box') or [[-.5 * gr, 0, -.8 * gr], [.5 * gr, 1.1 * gr, .8 * gr]]; w = Wesen(name, de, skelett(name, L, b), gr, tri, tex, unter, weich, 'Pelt'); w.G = G; w.nschw = len(G.get('schw', ())); w.nr = len(G.get('ruessel', ()))
    for s in SEITEN:
        for k in 'VH': bein(w, f'{k}{s}', f'{k}K{s}', f'{k}F{s}')
    return w


def zweibein(name, de, gr, G, tri=(6000, 1900), tex=1024, weich=.026, unter=3):
    L = [('Root', None, (0, 0, 0)), ('Body', 'Root', (0, *G['br'])), ('Neck', 'Body', (0, *G['ha'])), ('Head', 'Neck', (0, *G['ko'])), ('Kiefer', 'Head', (0, *G['ki'])), ('Tail', 'Body', (0, *G['schw']))]
    for s in SEITEN: L += [(f'Eye{s}', 'Head', sp(s, G['auge'])), (f'Wing{s}', 'Body', sp(s, G['fl'][0])), (f'Spitze{s}', f'Wing{s}', sp(s, G['fl'][1])), (f'B{s}', 'Body', sp(s, G['b'][0])), (f'K{s}', f'B{s}', sp(s, G['b'][1])), (f'F{s}', f'K{s}', sp(s, G['b'][2]))]
    b = G.get('box') or [[-.6 * gr, 0, -.7 * gr], [.6 * gr, 1.1 * gr, .7 * gr]]; w = Wesen(name, de, skelett(name, L, b), gr, tri, tex, unter, weich, 'Pelt'); w.G = G
    for s in SEITEN: bein(w, f'B{s}', f'K{s}', f'F{s}', pol=G.get('pol', (0, 0, -1)))
    return w


def _gesicht(w, n, ohr=16, zeiten=(.31, .74), lid=.90):
    """Blinzeln und Ohrenzucken auf einen vorhandenen Clip legen."""
    for s in SEITEN:
        w.dehn(n, f'Eye{s}', lambda p: (1, 1 - lid * sum(glocke(p, z, .012 * 4 / w.clips[n]['t'][-1]) for z in zeiten), 1))
        if f'Ear{s}' in w.K: w.dazu(n, f'Ear{s}', lambda p, s=s: (ohr * .7 * glocke(p, .22 + .05 * s, .03) * sin(p * 160), s * ohr * glocke(p, .55 - .18 * s, .05), s * -ohr * .4 * glocke(p, .84, .05)))


def _schwanz(w, n, wedel, takte, kipp=0.0, nach=.5):
    for i in range(w.nschw): w.dazu(n, f'Tail{i}', lambda p, i=i: (kipp + 2.0 * sin(p * TAU * 2 - i * nach), wedel * sin(p * TAU * takte - i * nach), 0 * p))


def vier_leben(w, T=4.0, atem=.016, blick=16, nick=5, wedel=10, takte=3, ohr=16, fressen=(32, 24), kau=9, geh=None, lauf=None, fress_t=3.6, pos=None):
    """Clips Idle, Eating, Walk, Run. geh/lauf = dict(T, schritt, hub, art='schritt'|'trab'|'hopp'|'kriech', stand, fuss, wipp, kipp)."""
    g = w.gr; idl = lambda n, f=1.0: (w.dehn(n, 'Body', lambda p: (1 + atem * sin(p * TAU * 2), 1 + atem * 1.3 * sin(p * TAU * 2), 1)), w.schieb(n, 'Hinten', lambda p: (.008 * g * f * sin(p * TAU), .005 * g * (sin(p * TAU * 2) - 1), 0 * p)))
    leer(w, 'Idle', T); idl('Idle'); sch = lambda p: blick * (glocke(p, .30, .10) - 1.1 * glocke(p, .68, .09)); w.dazu('Idle', 'Neck', lambda p: (1.5 * sin(p * TAU * 2 + .6), .45 * sch(p), 0 * p)); w.dazu('Idle', 'Head', lambda p: (nick * .4 * sin(p * TAU * 2 + 1) - nick * glocke(p, .48, .05), .65 * sch(p), .25 * sch(p))); _gesicht(w, 'Idle', ohr); _schwanz(w, 'Idle', wedel, takte); ik(w, 'Idle')
    if 'Kiefer' in w.K: w.dazu('Idle', 'Kiefer', lambda p: (1.5 + 2 * glocke(p, .5, .06), 0 * p, 0 * p))
    if fressen:
        a, b = fressen; leer(w, 'Eating', fress_t); idl('Eating', .5); ab = lambda p: 1 - .55 * glocke(p, .78, .09); w.dazu('Eating', 'Neck', lambda p: (a * ab(p), 5 * sin(p * TAU), 0 * p)); w.dazu('Eating', 'Head', lambda p: (b * ab(p) + 3 * sin(p * TAU * 6), 6 * sin(p * TAU + .7), 0 * p)); _gesicht(w, 'Eating', ohr * .7, (.20, .80)); _schwanz(w, 'Eating', wedel, takte)
        if pos: w.schieb('Eating', 'Hinten', lambda p: tuple(x * ab(p) for x in pos))
        if 'Kiefer' in w.K: w.dazu('Eating', 'Kiefer', lambda p: (kau * (.5 - .5 * cos(p * TAU * 7)), 3 * sin(p * TAU * 7), 0 * p))
        ik(w, 'Eating')
    ph = dict(schritt={'H1': 0, 'V1': .25, 'H-1': .5, 'V-1': .75}, trab={'V1': 0, 'H-1': .04, 'V-1': .5, 'H1': .54}, hopp={'H1': 0, 'H-1': .03, 'V1': .46, 'V-1': .53}, kriech={'V1': 0, 'H-1': .10, 'V-1': .5, 'H1': .60}, galopp={'H1': 0, 'H-1': .10, 'V1': .42, 'V-1': .54})
    for n, q in (('Walk', geh), ('Run', lauf)):
        if not q: continue
        q = {**dict(art='schritt', stand=.62, fuss=26, wipp=.02, kipp=0, seit=0, zeh=0.0, nick=3), **q}
        def koerper(p, q=q, n=n):
            f = 1 if q['art'] in ('hopp', 'galopp') else 2; h = q['wipp'] * g
            if f == 1: w.schieb(n, 'Hinten', lambda p: (0 * p, h * (.5 + .5 * sin(p * TAU - 1.1)) - h * .25, .15 * h * cos(p * TAU))); w.dazu(n, 'Hinten', lambda p: (q['kipp'] * sin(p * TAU + .5), 0 * p, 0 * p)); w.dazu(n, 'Body', lambda p: (-q['kipp'] * 1.25 * sin(p * TAU + .9), 0 * p, 0 * p)); w.dazu(n, 'Neck', lambda p: (-q['kipp'] * .55 * sin(p * TAU + .4), 0 * p, 0 * p))
            else: w.schieb(n, 'Hinten', lambda p: (.4 * h * sin(p * TAU), h * .5 * (cos(p * TAU * 2) - 1), 0 * p)); w.dazu(n, 'Hinten', lambda p: (.6 * sin(p * TAU * 2), 3 * sin(p * TAU) + q['seit'] * sin(p * TAU), 2.2 * sin(p * TAU))); w.dazu(n, 'Body', lambda p: (0 * p, -2 * q['seit'] * sin(p * TAU) - 4 * sin(p * TAU), -2.2 * sin(p * TAU))); w.dazu(n, 'Neck', lambda p: (q['nick'] * sin(p * TAU * 2 + .8), q['seit'] * sin(p * TAU), 0 * p)); w.dazu(n, 'Head', lambda p: (-q['nick'] * .6 * sin(p * TAU * 2 + .5), 0 * p, 0 * p))
            for s in SEITEN:
                if f'Ear{s}' in w.K: w.dazu(n, f'Ear{s}', lambda p, s=s: (-ohr * .5 * (1 if f == 2 else 1.6) * (.6 + .4 * sin(p * TAU * f)), 0 * p, 0 * p))
            _schwanz(w, n, wedel * .8, 1 if f == 1 else 2, -6)
        gang(w, n, q['T'], q['schritt'], q['hub'], {f'{k[0]}F{k[1:]}': v for k, v in ph[q['art']].items()}, q['stand'], q['fuss'], lauf=koerper, zeh=q['zeh'])
    for n in w.clips:
        for i in range(w.nr): w.dazu(n, f'Nase{i}', lambda p, i=i: ((4 + 1.6 * i) * sin(p * TAU * 2 - i * .55) + (10 + 7 * i) * glocke(p, .5, .12) * (n == 'Idle') + (-9 + 6 * i) * (n == 'Eating'), (5 + 1.5 * i) * sin(p * TAU - i * .5), 0 * p))
    return w


def zwei_leben(w, T=4.0, atem=.02, blick=26, picken=(46, 40), geh=None, lauf=None, watschel=0.0, fluegel=5, dreh=0, ruck=True, schwanz=5):
    """Clips Idle, Eating (picken), Walk, Run für Vögel. dreh > 0: Kopf dreht wie bei einer Eule weit herum."""
    g = w.gr; leer(w, 'Idle', T); w.dehn('Idle', 'Body', lambda p: (1 + atem * sin(p * TAU * 2), 1 + atem * .8 * sin(p * TAU * 2), 1 + atem * sin(p * TAU * 2))); st = lambda p, a, b, h: maske(p, a, a + .025) - maske(p, b, b + .025) if ruck else glocke(p, (a + b) / 2, (b - a) / 2)
    w.dazu('Idle', 'Head', lambda p: (0 * p - 6 * st(p, .42, .55, 1), blick * (st(p, .12, .34, 1) - st(p, .60, .82, 1)) + dreh * (glocke(p, .30, .09) - glocke(p, .70, .09)), 12 * st(p, .20, .34, 1) - 9 * st(p, .70, .82, 1))); w.dazu('Idle', 'Neck', lambda p: (2 * sin(p * TAU * 2), .2 * blick * (st(p, .12, .34, 1) - st(p, .60, .82, 1)), 0 * p)); _gesicht(w, 'Idle', 0, (.12, .47, .83)); w.dazu('Idle', 'Tail', lambda p: (schwanz * sin(p * TAU * 2) + 2 * schwanz * glocke(p, .5, .03) * sin(p * 150), 0 * p, 0 * p))
    for s in SEITEN: w.dazu('Idle', f'Wing{s}', lambda p, s=s: (0 * p, 0 * p, s * (fluegel * .3 * sin(p * TAU * 2) + 3 * fluegel * glocke(p, .92, .035) * np.abs(sin(p * 120)))))
    w.schieb('Idle', 'Body', lambda p: (.012 * g * sin(p * TAU), .004 * g * (sin(p * TAU * 2) - 1), 0 * p)); ik(w, 'Idle')
    if picken:
        leer(w, 'Eating', 2.8); a, b = picken; f = lambda p: sum(glocke(p, m, .045) for m in (.16, .30, .44)) + .9 * sum(glocke(p, m, .045) for m in (.70, .82)); w.dazu('Eating', 'Body', lambda p: (a * .45 * np.clip(f(p), 0, 1), 0 * p, 0 * p)); w.dazu('Eating', 'Neck', lambda p: (a * f(p), 0 * p, 0 * p)); w.dazu('Eating', 'Head', lambda p: (b * .4 * f(p), 8 * sin(p * TAU), 0 * p)); w.dazu('Eating', 'Kiefer', lambda p: (12 * np.abs(sin(p * TAU * 9)) * glocke(p, .57, .06), 0 * p, 0 * p)); w.dazu('Eating', 'Tail', lambda p: (-10 * f(p), 0 * p, 0 * p)); _gesicht(w, 'Eating', 0, (.57, .93)); ik(w, 'Eating')
    for n, q in (('Walk', geh), ('Run', lauf)):
        if not q: continue
        q = {**dict(stand=.60, fuss=34, wipp=.03, zeh=0.0, nick=6, fl=0), **q}
        def koerper(p, q=q, n=n):
            h = q['wipp'] * g; w.schieb(n, 'Body', lambda p: (.35 * h * sin(p * TAU) * (1 + watschel * .1), h * .5 * (cos(p * TAU * 2) - 1), 0 * p)); w.dazu(n, 'Body', lambda p: (q['nick'] * .35 * sin(p * TAU * 2) + q.get('vor', 0), 4 * sin(p * TAU), (2 + watschel) * sin(p * TAU))); w.dazu(n, 'Neck', lambda p: (q['nick'] * 1.6 * (sin(p * TAU * 2 + .7)) - q.get('vor', 0) * .6, 0 * p, -.7 * watschel * sin(p * TAU))); w.dazu(n, 'Head', lambda p: (-q['nick'] * 1.6 * sin(p * TAU * 2 + .7), -4 * sin(p * TAU), 0 * p)); w.dazu(n, 'Tail', lambda p: (0 * p, (4 + watschel) * sin(p * TAU + .6), 0 * p))
            for s in SEITEN: w.dazu(n, f'Wing{s}', lambda p, s=s: (0 * p, 0 * p, s * (fluegel * (.5 + .5 * sin(p * TAU * 2)) + q['fl'] * (.6 + .4 * sin(p * TAU * 4)))))
        gang(w, n, q['T'], q['schritt'], q['hub'], {'F1': 0, 'F-1': .5}, q['stand'], q['fuss'], lauf=koerper, zeh=q['zeh'])
    return w


def augen(w, g, p, r, blick, iris, lidfarbe=None, auf=.62, neig=6, **k):
    for s in SEITEN:
        q, b = sp(s, p), (s * blick[0], blick[1], blick[2])
        if lidfarbe: w.lid(g, f'Eye{s}', q, r, b, lidfarbe, auf, neig, k=.006)
        w.auge(f'Eye{s}', q, r, b, iris, **{**dict(gross=1.22, pup=.72, platt=.86), **k})


def gefieder(w, g, P, D, l, b, c, kn, auf=.16, form='oval', nu=4, tief=.10, zeich=None, leicht=False):
    """Dachziegelartig liegende Federn: P Punkte (werden auf die Haut gezogen), D Richtung, l Länge, c Farbe je Feder (c0, c1).
    zeich = (Farbe der Querbinden, Stärke, Farbe des Kiels): gemalte Zeichnung. leicht: eigene Quest-Form je Feder (Umriss bleibt oval; 'beide' = auch von hinten, für Flügel), jede zweite Feder liegt etwas höher, damit sich Nachbarn nicht durchdringen."""
    g.fertig(); P = np.atleast_2d(a3(P)).copy(); D = np.broadcast_to(np.atleast_2d(a3(D)), P.shape); l = np.broadcast_to(l, len(P)).astype(float); b = np.broadcast_to(b, len(P)).astype(float); Q, N = g.drauf(P, 0.004 * w.gr, 14)
    for i in range(len(P)):
        n = N[i]; d = D[i] - n * (D[i] @ n); d = norm(norm(d) + n * auf); q = c[i % len(c)] if isinstance(c, list) else c; fuss = Q[i] - n * (tief - (.045 * (i % 2) if leicht else 0)) * l[i]; mal = None
        if zeich:
            quer = norm(np.cross(n, d))
            def mal(P_, N_, C, fuss=fuss, d=d, quer=quer, l_=l[i], b_=b[i] / 2):
                x = (P_ - fuss) @ d / l_; y = np.abs((P_ - fuss) @ quer) / b_; band = lambda m, br: np.exp(-((x + .10 * y ** 2 - m) / br) ** 4); fein = .82 + .18 * sin(x * 46 + y * 9)   # Binden leicht gebogen, feine Äste
                C = C * fein[:, None]; C = misch(C, zeich[0], zeich[1] * np.maximum(band(.50, .060), band(.78, .055)) * np.clip((1.02 - y) / .12, 0, 1)); return misch(C, zeich[2], .48 * np.exp(-(y / .085) ** 2) * (x > .12))
        w.teil(blatt3(fuss, d, n, float(l[i]), float(b[i]), q[0], q[1], form, nu, .10, .12, .05, 'weiss', .05), kn(Q[i]) if callable(kn) else kn, mal=mal)
        if leicht: w.teile[-1]['feder'] = (nu, leicht == 'beide')