"""Was zur Karte gehört, aber kein Baustein der Welt ist: der schwebende Felssockel (je Ebene anders), Wolken und Vögel.
Maße in Metern auf der Karte: Halbmesser 0,42, Oberkante des Sockels bei y = 0. Gleiches Datenformat wie miniatur.einer()."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), '/home/user/Risk-of-Bonk/stages/0-zauberbilder/Quelle']
import numpy as np
from skimage.measure import marching_cubes
from kern import rausch, Ton, lin
import miniatur as mi
from strahlen import ao
TAU = 2 * np.pi; RK = .42
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: (lin(a) if isinstance(a, str) else a) * (1 - np.asarray(t)[..., None]) + (lin(b) if isinstance(b, str) else b) * np.asarray(t)[..., None]
# Schichten von oben nach unten: (Tiefe, Farbe), Fugenfarbe, Kristallfarbe, Tiefe des Sockels, Rauheit
ART = {
    1: dict(s=[(.000, '#6f9a3a'), (.010, '#5a4326'), (.030, '#7a5a36'), (.052, '#8d7a62'), (.085, '#a29684'), (.120, '#847a70'), (.170, '#a89c8c')], k='#5fe0a8', tief=.235, rau=1.0),
    2: dict(s=[(.000, '#ffffff'), (.014, '#d8ecff'), (.032, '#9cc8ee'), (.060, '#c4e2fa'), (.090, '#6fa6d8'), (.130, '#a8d4f4'), (.180, '#5a90c8')], k='#8ff0ff', tief=.240, rau=.8),
    3: dict(s=[(.000, '#4a4038'), (.012, '#2e2824'), (.036, '#1d1b1e'), (.050, '#4c4640'), (.086, '#322d2c'), (.104, '#17161a'), (.120, '#54493e'), (.170, '#38322f')], k='#ffb43c', tief=.225, rau=1.25),
    4: dict(s=[(.000, '#f0cd84'), (.012, '#dcae62'), (.034, '#c48a44'), (.058, '#ecc67e'), (.082, '#b0743a'), (.115, '#e0b06a'), (.160, '#a4683a')], k='#ffd45a', tief=.230, rau=.9),
    5: dict(s=[(.000, '#3a2c30'), (.016, '#241c22'), (.050, '#3c3038'), (.090, '#1c161c'), (.140, '#30262e'), (.190, '#181218')], k='#ff5a1e', tief=.240, rau=1.4)}


def bloecke(P, e, zahl=260, flach=.42):
    """Kantige Felsblöcke: (Versatz je Block −1…1, Abstand zur Fuge)."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(70 + e); a = r.uniform(0, TAU, zahl); q = np.sqrt(r.uniform(.02, 1, zahl)) * .43; y = -r.uniform(0, .34, zahl); K = np.stack([np.cos(a) * q, y * flach, np.sin(a) * q], 1); sh = P.shape[:-1]; W = P + .010 * np.stack([rausch(P, 25, e + k, 2) for k in (60, 61, 62)], -1); d, i = cKDTree(K).query((W * [1, flach, 1]).reshape(-1, 3), k=2); w = r.uniform(-1, 1, zahl)
    return w[i[:, 0]].reshape(sh), (d[:, 1] - d[:, 0]).reshape(sh)
def fels(e, saat=5):
    A = ART[e]; r = np.random.default_rng(saat + e); h = .0052; g = [np.arange(-.44, .44 + h, h), np.arange(-A['tief'] - .14, .014, h), np.arange(-.44, .44 + h, h)]; P = np.stack(np.meshgrid(*g, indexing='ij'), -1)
    x, y, z = P[..., 0], -P[..., 1], P[..., 2]; rr = np.hypot(x, z); wi = np.arctan2(z, x); t = np.clip(y / A['tief'], 0, 1); n1 = rausch(P * [1, .55, 1], 13, e, 2); n2 = 1 - 2 * np.abs(rausch(P, 34, e + 7, 3)); n3 = rausch(P * [1, 0, 1], 9, e + 20, 2)
    stufe = ((y + .006 * n1) / .0185) % 1; rho = .4185 * np.clip(1 - t ** 1.12, 0, 1) ** .86 * (1 + .14 * n3 * sm(0, .35, t)); bw, bf = bloecke(P, e); rho = rho + (.012 * n1 + .006 * n2 * A['rau'] + .034 * A['rau'] * bw - .012 * sm(.012, .0, bf)) * sm(0.0, .09, t) - .0050 * sm(.75, 1, stufe) * sm(.03, .12, t) - .07 * sm(.80, 1.06, y / A['tief']); d = (rr - rho) * .62
    for i in range(15):   # hängende Zapfen
        a = r.uniform(0, TAU); q = r.uniform(.05, .33); tt = q / .4185; y0 = A['tief'] * np.clip(1 - tt ** 1.16, 0, 1) ** .9; l = r.uniform(.030, .070) * (1.2 - tt); w = r.uniform(.014, .030); cx, cz = np.cos(a) * q, np.sin(a) * q; u = (y - (y0 - .035)) / (l + .035); dk = (np.hypot(x - cx, z - cz) - w * np.clip(1 - u, 0, 1) ** .85 * (1 + .25 * n2)) * .7; dk = np.maximum(dk, np.maximum(-u * .05, (u - 1) * .05)); k = .012; q_ = np.clip(.5 + .5 * (d - dk) / k, 0, 1); d = d * (1 - q_) + dk * q_ - k * q_ * (1 - q_)
    d = np.maximum(d, -y + .0005); V, F, _, _ = marching_cubes(d, 0.0); V = V * h + [g[0][0], g[1][0], g[2][0]]; F = F[:, ::-1].astype(int); vol = np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum(); F = F if vol > 0 else F[:, ::-1]; V = mi.glatt(V, F, 1); return V, F
def felsfarbe(e, V, N):
    A = ART[e]; bw, bf = bloecke(V, e); y = -V[:, 1] + .006 * bw + .010 * rausch(V, 14, e + 3, 2) + .003 * rausch(V, 60, e, 2); C = np.tile(lin(A['s'][0][1]), (len(V), 1))
    for t, f in A['s'][1:]: C = mix(C, f, sm(t - .0022, t + .0022, y))
    C = C * (1 + .16 * rausch(V, 70, e + 9, 2) + .16 * bw - .35 * sm(.006, 0, bf))[:, None]; G = np.zeros(len(V))
    if e in (1, 4): C = mix(C, '#86a84a' if e == 1 else '#f8dc9c', .55 * sm(.35, .8, N[:, 1]) * sm(.10, .02, -V[:, 1]))
    if e == 2: C = mix(C, '#ffffff', .8 * sm(.25, .7, N[:, 1]))
    if e == 3: a = sm(.0048, .0012, bf) * sm(-.1, .5, rausch(V, 9, 41, 2)); C = mix(C, '#e0a030', a * .9); G = np.maximum(G, a * .45)
    if e == 5: gl = sm(-.25, .45, rausch(V, 8, 77, 2)); a = sm(.0046, .0010, bf) * sm(.004, .03, -V[:, 1]) * gl; C = mix(mix(C, '#a02004', sm(.012, .003, bf) * .6 * gl * sm(.0, .03, -V[:, 1])), '#ffb23c', a); G = np.maximum(G, a)
    return C, G
def kristalle(e, V, N, n, saat=9):
    """Kristallgruppen, die aus dem Fels wachsen."""
    r = np.random.default_rng(saat + e); ok = np.nonzero((V[:, 1] < -.035) & (np.hypot(V[:, 0], V[:, 2]) > .10))[0]; aus = []
    for _ in range(n):
        i = r.choice(ok); d0 = N[i] * .8 + [0, -.25, 0]
        for k in range(r.integers(3, 6)):
            d = d0 + r.normal(size=3) * .42; d /= np.linalg.norm(d); l = r.uniform(.014, .040) * (1 if k else 1.4); b = l * r.uniform(.14, .20); u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(d, u); p0 = V[i] + (u * r.normal() + v * r.normal()) * .006 - d * .006; a = np.arange(6) * TAU / 6; K = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
            R0, R1, sp = p0 + K * b * .8, p0 + K * b + d * l * .72, p0 + d * l; P = []
            for q in range(6): w = (q + 1) % 6; P += [R0[q], R0[w], R1[w], R0[q], R1[w], R1[q], R1[q], R1[w], sp]
            P = np.array(P); f = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); f /= np.linalg.norm(f, axis=1, keepdims=True); F = np.arange(len(P)).reshape(-1, 3); fl = (f * (P.reshape(-1, 3, 3).mean(1) - p0 - d * l * .4)).sum(1) < 0; F[fl] = F[fl][:, ::-1]; f[fl] *= -1; c = lin(ART[e]['k']); C = np.clip(c[None] * (.45 + .75 * ((P - p0) @ d / l)[:, None]) + .12 * ((P - p0) @ d / l)[:, None], 0, 1); aus.append(dict(P=P, N=np.repeat(f, 3, 0), C=C, G=np.full(len(P), .75), F=F))
    return aus
def rohre(pts, r0, c, n=6):
    from bau import rohr, spline
    m = rohr(spline(pts, 4), lambda t: r0 * (1 - t) ** .7 + .0004, n, c=c); return dict(P=m.P, N=m.N, C=m.C, G=np.zeros(len(m.P)), F=m.F)
def saum(e, n, saat=3):
    """Rand: Gras und Wurzeln, Eiszapfen, Balken und Laternen, Sandkanten, Lavazungen."""
    r = np.random.default_rng(saat); aus = []
    for i in range(n):
        a = i / n * TAU + r.uniform(-.5, .5) * TAU / n; o = np.array([np.cos(a), 0, np.sin(a)]); t = np.array([-np.sin(a), 0, np.cos(a)]); p = o * .414
        if e == 1 and i % 4 == 0: q = [p + [0, -.012, 0]]; [q.append(q[-1] + o * r.uniform(-.018, .006) + t * r.uniform(-.014, .014) + [0, -r.uniform(.010, .022), 0]) for _ in range(4)]; aus.append(rohre(q, .0028, '#6a4a2c'))
        elif e in (1, 4, 3): 
            if e == 3 and i % 5: continue
            if e == 4 and i % 3: continue
            if e == 1:
                for k in range(3): w = .0016; l = r.uniform(.008, .016); d = o * r.uniform(.3, .9) + [0, r.uniform(-.7, .5), 0] + t * r.normal() * .3; d /= np.linalg.norm(d); b = p + t * r.normal() * .005 + [0, -.002, 0]; P = np.array([b - t * w, b + t * w, b + d * l]); nn = np.array([0, 1.0, 0]) * .7 + o * .6; aus.append(dict(P=np.vstack([P, P]), N=np.vstack([np.tile(nn, (3, 1)), np.tile(nn, (3, 1))]), C=np.vstack([lin('#4c7a28')] * 2 + [lin('#a8d85a')] + [lin('#4c7a28')] * 2 + [lin('#a8d85a')]), G=np.zeros(6), F=np.array([[0, 1, 2], [4, 3, 5]])))
            else: q = [p + [0, -.010, 0], p + o * .003 + t * r.uniform(-.02, .02) + [0, -.028, 0], p * .95 + [0, -r.uniform(.05, .075), 0]]; aus.append(rohre(q, .0036, '#5a3c22' if e == 3 else '#e8bc6a'))
        else:
            l = r.uniform(.016, .048) if e == 2 else r.uniform(.012, .040); b = p + t * r.normal() * .004 + [0, -.004, 0]; m = rohre([b, b + [0, -l * .5, 0] + o * .001, b + [0, -l, 0]], .0042 if e == 2 else .0036, '#d8f2ff' if e == 2 else '#ff8a1e', 6)
            if e == 5: m['G'][:] = .95; m['C'] = np.clip(mix('#ffd05a', '#e03808', np.clip((b[1] - m['P'][:, 1]) / l, 0, 1)), 0, 1)
            if e == 2: m['G'][:] = .18
            aus.append(m)
    return aus
def verein(L):
    o = 0; F = []
    for x in L: F.append(x['F'] + o); o += len(x['P'])
    return dict({k: np.concatenate([x[k] for x in L]) for k in 'PNCG'}, F=np.concatenate(F))
def sockel(e):
    V, F = fels(e); N = mi.nk(V, F); rest = kristalle(e, V, N, 11) + saum(e, 96); aus = {}
    for st, z in (('voll', 60000), ('pc', 17000), ('q', 1900)):
        W, H = mi.kuerzer(V, F, z); n = mi.nk(W, H); u = H[(n[H][:, :, 1].mean(1) < .9) | (W[H][:, :, 1].mean(1) < -.004)]; i, inv = np.unique(u, return_inverse=True); W, n, H = W[i], n[i], inv.reshape(-1, 3); C, G = felsfarbe(e, W, n); L = [dict(P=W, N=n, C=C, G=G, F=H)] + (rest if st != 'q' else kristalle(e, V, N, 7) + saum(e, 96)[::3 if e != 1 else 4]); m = verein(L)
        a = ao(m['P'], m['N'], m['F'], .05, n=48, eps=5e-4); m['C'] = mi.saettig(m['C'], 1.1, 1.05) * (.25 + .75 * a * (1 - m['G']) + .75 * m['G'])[:, None]; aus[st] = m
    return aus
def wolke(i):
    r = np.random.default_rng(40 + i); T = Ton(.010); L_ = r.uniform(.05, .07)
    for k in range(9 + i * 2): x = r.uniform(-1, 1); q = (1 - abs(x) ** 1.6) * .024 + .008; T.ei((x * L_, q * .55 + r.uniform(0, .006), r.uniform(-.018, .018)), (q * r.uniform(.8, 1.2), q * .8, q * r.uniform(.8, 1.1)))
    aus = {}
    for st, z in (('voll', 6000), ('pc', 1500), ('q', 260)): P, F = T._roh(.0030, None, None, None); P, F = mi.kuerzer(P, F, z); N = mi.nk(P, F); y = (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1]); aus[st] = dict(P=P, N=N, C=mix('#b8cbe6', '#ffffff', sm(0, .55, y)), G=np.full(len(P), .10), F=F)
    return aus
def vogel():
    """Leib und zwei Flügel; die Flügel schlagen im Shader nach |x|."""
    P = np.array([[0, .0004, .0030], [.0007, 0, 0], [-.0007, 0, 0], [0, .0006, -.0034], [0, -.0006, 0], [.0004, .0002, .0012], [.0046, .0002, .0002], [.0002, .0002, -.0014], [.0086, 0, -.0022], [-.0004, .0002, .0012], [-.0046, .0002, .0002], [-.0002, .0002, -.0014], [-.0086, 0, -.0022]]); F = np.array([[0, 1, 2], [2, 1, 3], [0, 4, 1], [0, 2, 4], [1, 4, 3], [2, 3, 4], [5, 6, 7], [7, 6, 5], [6, 8, 7], [7, 8, 6], [9, 11, 10], [10, 11, 9], [10, 11, 12], [12, 11, 10]])
    m = dict(P=P * 1.35, N=np.tile([0, 1.0, 0], (len(P), 1)), C=np.tile(lin('#f4f8ff'), (len(P), 1)), G=np.full(len(P), .2), F=F); return dict(voll=m, pc=m, q=m)
def extra(e): return [('Sockel', sockel(e))] + ([(f'Wolke_{i + 1}', wolke(i)) for i in range(3)] + [('Vogel', vogel())] if e in (1, 2) else [])
if __name__ == '__main__':
    import json
    aus = [(f'Sockel{e}', sockel(e)) for e in range(1, 6)] + [('Wolke', wolke(1))]; [print(n, {k: len(v['F']) for k, v in r.items()}) for n, r in aus]
    json.dump([dict(n=n + '/' + k, **{q: np.round(np.asarray(v[q], float).ravel(), 5).tolist() if q != 'F' else v[q].ravel().tolist() for q in 'PNCF'}) for n, r in aus for k in ('pc', 'q') for v in [r[k]]], open('/tmp/claude-0/s/770833075347/scratchpad/mini/probe.json', 'w'))
