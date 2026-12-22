"""Bauteile für Frostkoloss, Frostriese und Frostritter: Eiskristalle mit hellen Kanten, gebördelte Panzerplatten, Schneeflocken, Pelz, Gletscherhaut, Hände, Posen."""
import os, numpy as np
import sdfn as S3
from wesen import Wesen, V3, vereinfachen
from wteile import *
from bewegung import bein as beinchen, gelenk, ik, gang, posen, stehen, leer, sin, cos
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
GOLD, KR, SCHNEE, GLUT = '#efb650', '#9df6ff', '#f2f9ff', '#38cdf0'
glocke = lambda p, m, b: np.exp(-((p - m) / b) ** 2)
leucht = lambda k: (lambda P, N, C: C * k)
LOD = {'q': False}   # Quest-Fassung wird mit gröberen Teilen eigens gebaut


class Boss(Wesen):
    """Wie Wesen, aber die Grundform darf mehr Dreiecke haben als die PC-Fassung, und die Quest-Fassung entsteht aus eigens gebauten, gröberen Teilen (sauberer als nachträgliches Vereinfachen)."""
    hell = 1.5; eben = .001; netz0 = 0; leib0, leib1 = 7500, 2400   # Dreiecke des verschmolzenen Leibs in der Grundform
    def __init__(s, *a, **k): super().__init__(*a, **k); s.platten = {}
    def backen(s, n):   # Schatten und Atlas drücken die Blautöne: Farbe weich anheben, Weiß bleibt Weiß
        super().backen(n); from k_boss_metall import metall_malen; metall_malen(s, n); c = np.clip(s.farbe, 0, 1) ** 2.2; s.farbe = (s.hell * c / (1 + (s.hell - 1) * c)) ** (1 / 2.2)

    def versenkt(s):
        """Wie tief jeder Eckpunkt der Grundform nach innen darf: nur was ganz verdeckt liegt. Sonst sticht die untere Platte durch die vereinfachte obere."""
        from scipy.spatial import cKDTree as KD; G = np.zeros(len(s.V), int); G[s.F.ravel()] = np.repeat(s.FG, 3); N = norm(s.N); ao = np.asarray(s.ao(s.V, N, s.F, G)).reshape(-1); t = np.clip((.50 - ao) / .25, 0, 1) * .014 * s.gr; t[(G >= 1000) & ~np.isin(G, list(s.platten))] = 0; L = .03 * s.gr; k = np.where(G < 1000, 0, G)[:, None] * 10. * s.gr
        d = KD(np.c_[s.V, N * L, k]).query(np.c_[s.V, -N * L, k])[0]; t = np.minimum(t, .35 * d); iv = np.unique(np.round(s.V / s.gr * 4e4).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); kl = np.full(iv.max() + 1, 9.); np.minimum.at(kl, iv, t); t = kl[iv]   # Nahtpunkte gleich tief, sonst reißt die Haut auf
        return t, KD(np.c_[s.V / s.gr, s.UV])   # dünne Bleche, Tuch, Augen und Leuchtendes bleiben, wo sie sind

    def unterschieben(s, P, N, F, i):
        """Vereinfachte Platten sind eckiger als die feinen: was in der feinen Form unter einem Teil lag, wird bis knapp unter dessen vereinfachte Fläche geschoben."""
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh; f4 = np.float32; g = s.gr; L = .035 * g; rand = .0045 * g
        if getattr(s, '_deck', None) is None or len(s._deck[0]) != len(s.V):
            G = np.zeros(len(s.V), int); G[s.F.ravel()] = np.repeat(s.FG, 3); G[G < 1000] = 0; dk = np.full(len(s.V), -1); N0 = norm(s.N); sc = rtcs.EmbreeScene(); TriangleMesh(sc, s.V[s.F].astype(f4)); r = sc.run((s.V + N0 * .0006 * g).astype(f4), N0.astype(f4), query='INTERSECT', output=True); k = r['primID']; q = np.where(k >= 0, s.FG[np.maximum(k, 0)], 0); m = (k >= 0) & (r['tfar'] < .055 * g) & np.isin(q, [k_ for k_, v_ in s.platten.items() if v_ == 0]) & (q != G) & ((G == 0) | np.isin(G, list(s.platten))); dk[m] = q[m]; s._deck = dk, G
        dk, G = s._deck[0][i], s._deck[1][i]; T = G[np.asarray(F).reshape(-1, 3)[:, 0]]; F = np.asarray(F).reshape(-1, 3); n = 0
        for _ in range(2):
            for x in np.unique(dk[dk >= 0]):
                v = np.where(dk == x)[0]; f = F[T == x]
                if not len(f): continue
                sc = rtcs.EmbreeScene(); TriangleMesh(sc, P[f].astype(f4)); t = sc.run((P[v] - N[v] * L).astype(f4), N[v].astype(f4), query='DISTANCE'); m = (t < L + rand) & (t > rand); P[v[m]] -= N[v[m]] * (L + rand - t[m])[:, None]; n += m.sum()
        s.zeit['untergeschoben'] = s.zeit.get('untergeschoben', 0) + int(n); return P

    def export(s, pfad, P, N, UV, F, J, W, bilder, mime):
        P = np.c_[P[:, 0], np.maximum(P[:, 1], -.055), P[:, 2]]   # ebene Sohle
        if len(P) <= len(s.V):   # pc und Quest
            if getattr(s, '_tief', None) is None or len(s._tief[0]) != len(s.V): s._tief = s.versenkt()
            i = s._tief[1].query(np.c_[P / s.gr, UV])[1]; P = s.unterschieben(P - norm(N) * s._tief[0][i][:, None], norm(N), F, i)
            T = s._deck[1][i][F[:, 0]]; soll, ist = np.bincount(s.FG[s.FG >= 1000], minlength=1000 + len(s.teile)), np.bincount(T, minlength=1000 + len(s.teile)); kl = np.array([False] * 1000 + [1000 + j not in s.platten and np.ptp(p['m'].P, axis=0).max() < .05 * s.gr for j, p in enumerate(s.teile)]); F = F[~(kl[T] & (soll[T] >= 8) & (ist[T] < 4))]   # von Nieten übrig gebliebene Einzelsplitter weg
        return super().export(pfad, P, N, UV, F, J, W, bilder, mime)

    def feiner(s, n):
        """Nur teilen, wo es etwas bringt: Leib und gewölbte Flächen. Ebene Kristallfacetten bleiben ganz (ihre Kanten liegen fest, es entstehen keine Risse)."""
        F, FG = s.F, s.FG; V, N = s.V[F], norm(s.N)[F]; ab = np.zeros(len(F))
        for a, b in ((0, 1), (1, 2), (2, 0)): X = (V[:, a] + V[:, b]) / 2; e = .65 * .5 * sum(-((X - V[:, k]) * N[:, k]).sum(1, keepdims=True) * N[:, k] for k in (a, b)); ab = np.maximum(ab, np.linalg.norm(e, axis=1))
        rund = np.array([p['rund'] for p in s.teile] or [True]); hart = FG >= 1000; glatt = hart & ((ab < s.eben * s.gr) | ~rund[np.where(hart, FG - 1000, 0)])
        s.F, s.FG = F[~glatt], FG[~glatt]
        try: P, Nn, U, Ff, PG = super().feiner(n)
        finally: s.F, s.FG = F, FG
        us, iv = np.unique(F[glatt], return_inverse=True); g = np.zeros(len(s.V), int); g[F[glatt].ravel()] = np.repeat(FG[glatt], 3)
        return np.concatenate([P, s.V[us]]), np.concatenate([Nn, norm(s.N)[us]]), np.concatenate([U, s.UV[us]]), np.concatenate([Ff, iv.reshape(-1, 3) + len(P)]), np.concatenate([PG, g[us]])

    def netz(s):
        import fast_simplification as fs; alt = fs.simplify; t = s.tri; tt = sum(p['m'].tris for p in s.teile); s.tri = (tt + max(s.leib0, 1500), t[1])
        def genau(v, f, target_reduction, agg=3):   # die sanfte Vereinfachung bleibt oft weit über dem Ziel: dann nachfassen
            z = len(f) * (1 - target_reduction)
            for a in (agg, 5, 7, 9):
                if len(f) > 1.12 * z: v, f = alt(v, f, target_reduction=1 - z / len(f), agg=a)
            return v, f
        fs.simplify = genau
        try: super().netz()
        finally: fs.simplify = alt; s.tri = t
        s.verdeckt(); s.zeit['grund'] = len(s.F) / 1000
    def verdeckt(s):
        """Dreiecke streichen, die ganz unter einer Platte am selben starren Knochen liegen: sie sind nie zu sehen und stechen sonst beim Vereinfachen durch."""
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        sc = rtcs.EmbreeScene(); TriangleMesh(sc, s.V[s.F].astype(np.float32)); ki = {b: i for i, b in enumerate(s.K)}; tk = np.array([ki.get(p['kn'], -1) if isinstance(p['kn'], str) else -1 for p in s.teile] + [-1]); fl = np.array([s.platten.get(1000 + i) == 0 for i in range(len(s.teile))] + [False]); G = np.zeros(len(s.V), int); G[s.F.ravel()] = np.repeat(s.FG, 3); J, W = s.haut_gewichte(s.V, G); starr = np.where(W[:, 0] > .97, J[:, 0].astype(int), -2)
        N = norm(s.N); a = np.where(np.abs(N[:, :1]) > .9, [0, 1., 0], [1., 0, 0]); X = norm(np.cross(a, N)); Y = np.cross(N, X); O = (s.V + N * .0006 * s.gr).astype(np.float32); zu = starr >= 0
        for d in [N] + [N + .8 * (X * np.cos(w) + Y * np.sin(w)) for w in np.arange(6) * TAU / 6]:
            D = norm(d).astype(np.float32); r = sc.run(O, D, query='INTERSECT', output=True); i, t = r['primID'], r['tfar']; tr = (i >= 0) & (t < .055 * s.gr); g = np.where(tr, s.FG[np.maximum(i, 0)], 0); h = tr & (g >= 1000) & (g != G); zu &= h & (tk[np.where(h, g - 1000, -1)] == starr) & fl[np.where(h, g - 1000, -1)]
        weg = zu[s.F].all(1); s.F, s.FG = s.F[~weg], s.FG[~weg]; s.zeit['verdeckt'] = int(weg.sum())
    def trennen(s, von='leib', nach='arme', kn=('Arm', 'Elbow'), anteil=.42):
        """Glieder als eigenen Leib führen: sonst verschmilzt der Arm mit der Flanke und zieht beim Heben Haut wie eine Flughaut mit."""
        g = s.gruppen[von]; z = s.g(nach, g.art, mass=g.mass, anteil=g.anteil * anteil, vox=g.vox, k=g.k0, amp=g.amp, saum=g.saum); g.anteil *= 1 - anteil; z.grob, z.fein, z.glut, z.frei, z.malen = g.grob, g.fein, g.glut, g.frei, g.malen; ab = [k.rstrip('-1') in kn for k in g.knochen]
        for f in ('Q', 'knochen', 'farbe', 'zieh'): L = getattr(g, f); setattr(z, f, [x for x, m in zip(L, ab) if m]); setattr(g, f, [x for x, m in zip(L, ab) if not m])
        return z
    def wurzel(s, k='Hip'): s.K.insert(0, 'Root'); s.E['Root'] = None; s.P['Root'] = V3(0, 0, 0); s.E[k] = 'Root'; s.clips = {}; return s
    def bauen(s, ov, ok, tex_voll=None):
        import io; from PIL import Image
        z = super().bauen(ov, ok, tex_voll); LOD['q'] = True
        try: w = REG[s.name]['fn']()
        finally: LOD['q'] = False
        w.leib0 = s.leib1; w.unter = 2
        for g in w.gruppen.values(): g.vox = (g.vox or .0085 * w.gr) * 1.35
        w.netz(); w.abwickeln(); w.clips = s.clips; w.fein = w.feiner(2); P, N, UV, F, PG = w.fein; w.aov = w.ao(P, N, F, PG); n = s.tex // 2; w.backen(n); im = lambda A, k: Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)).resize((k, k), Image.LANCZOS)
        def jp(A, k, q): b = io.BytesIO(); im(A, k).save(b, 'WEBP', quality=q, method=5); return b.getvalue()
        G1 = np.zeros(len(w.V), int); G1[w.F.ravel()] = np.repeat(w.FG, 3); J, W = w.haut_gewichte(w.V, G1); Fq = vereinfachen(w._warp(w.V) / w.gr, w.N, w.UV, w.F, s.tri[1]) if len(w.F) > 1.05 * s.tri[1] else w.F; us, iv = np.unique(Fq, return_inverse=True); z['q'] = w.export(f'{ok}/{s.name}Quest.glb', w.V[us], w.N[us], w.UV[us], iv.reshape(-1, 3), J[us], W[us], [jp(w.farbe, n, 82), None, jp(w.glut, n // 2, 80) if w.glut is not None else None], 'image/webp'); s.tab = z; return z


# ------------------------------------------------------------------ schlanke Fassungen der Grundteile (Quest-Fassung noch gröber)
import wteile as _W, bau as _B
_rohr, _dreh = _B.rohr, _B.dreh
def rohr(pfad, r=.01, n=10, stoff='metall', c=None, **k):
    A = a3(pfad)
    if LOD['q'] and k.get('quer') is None:
        n = max(3 / S.q, n * .5)
        if len(A) > 4: i = np.unique(np.r_[np.arange(0, len(A) - 1, 2 if len(A) < 30 else 3), len(A) - 1]); A = A[i]
    elif LOD['q'] and len(A) > 12: A = A[np.unique(np.r_[np.arange(0, len(A) - 1, 3), len(A) - 1])]
    return _rohr(A, r, n, stoff, c, **k)
def dreh(prof, n=32, *a, **k): return _dreh(prof, n * (.5 if LOD['q'] else 1), *a, **k)
def _hell(m, stoff):
    if stoff == 'fell': m.C = np.clip(m.C * 1.75, 0, 1.6)   # der Fellstreifen ist mittelgrau
    return m
def dorn(p, q, r, c0, c1, bieg=(0, 0, 0), n=7, seg=5, stoff='rinde', ab=.75, spitz=.04): return _hell(_W.dorn(p, q, r, c0, c1, bieg, 3 if LOD['q'] else max(5, n - 1), 2 if LOD['q'] else max(3, seg - 1), stoff, ab, spitz), stoff)
def reif(p, achse, R, h, d, c=GOLD, n=16, sz=1.0, stoff='metall', wulst=True, vorn=(0, 0, 1)): return _W.reif(p, achse, R, h, d, c, max(6, n * .5) if LOD['q'] else n * .85, sz, stoff, wulst and not LOD['q'], vorn)
def blatt3(P, L, O, l, b, c0, c1, form='spitz', nu=5, falz=.2, haeng=.25, dick=.035, stoff='blatt', *a, **k):
    if not LOD['q'] or stoff != 'fell': return _hell(_W.blatt3(P, L, O, l, b, c0, c1, form, 2 if LOD['q'] else nu, falz, haeng, dick, stoff, *a, **k), stoff)
    P, L, O = (np.atleast_2d(a3(x)) for x in (P, L, O)); n = max(len(P), len(L), len(O)); P, L, O = (np.broadcast_to(x, (n, 3)) for x in (P, L, O)); l, b = (np.broadcast_to(x, n).astype(float)[:, None] for x in (l, b)); L = norm(L); Y = norm(np.cross(O, L)); Z = np.cross(L, Y); V = np.stack([P + Z * .05 * l, P + L * l * .42 + Y * b * .55 + Z * .04 * l, P + L * l - Z * haeng * l, P + L * l * .42 - Y * b * .55 + Z * .04 * l], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4; F = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]]); N = np.repeat(Z, 4, 0) + np.stack([0 * Y, Y * .7, L * .4, -Y * .7], 1).reshape(-1, 3); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); um = (fn * N[F[:, 0]]).sum(1) < 0; F[um] = F[um][:, ::-1]
    x = np.tile([0, .42, 1, .42], n); C = (lin(c0) * (1 - x[:, None]) + lin(c1) * x[:, None]) * np.repeat(S.rng.uniform(.9, 1.1, n), 4)[:, None]; return _hell(M(V, norm(N), streif(stoff, np.repeat(S.rng.integers(0, 8, n), 4) / 8 + x * .11, np.tile([.5, .95, .5, .05], n)), C, np.zeros(len(V)), F), stoff)
def kugelteil(p, r, c, n=14, stoff='weiss'):
    """Kleine Kugeln als Achtflächner mit weichen Normalen: die volle Fassung rundet sie beim Teilen aus."""
    r = a3(r) if np.ndim(r) else a3([r, r, r])
    if n > 7: return _W.kugelteil(p, r, c, 6 if LOD['q'] else n, stoff)
    if LOD['q'] and r.max() < KLEIN[0]: return M()
    E = a3([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]); F = np.array([(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)]); return M(E * r * 1.12 + a3(p), E, streif(stoff, .3 + .02 * E[:, 0], .5 + .3 * E[:, 1]), np.tile(lin(c), (6, 1)), np.zeros(6), F)
KLEIN = [.036]
def quader(*a, **k): return M() if LOD['q'] else _B.quader(*a, **k)
def platte(form, d=.02, f=.003, *a, **k): return _B.platte(form, d, 0 if LOD['q'] else f, *a, **k)
def stein(p, normale, oben, b, h, d, c='#7fe8f0', fassung=None, fd=.35, tief=.3):
    if not LOD['q']: return _W.stein(p, normale, oben, b, h, d, c, fassung, fd, tief)
    n = norm(a3(normale)); o = a3(oben); o = norm(o - n * (o @ n)); x = np.cross(o, n); A = np.stack([x, o, n], 1)
    def spitz(k, z0, z1, c, st): R = a3([(b * k, 0, z0), (0, h * k, z0), (-b * k, 0, z0), (0, -h * k, z0)]); V = np.concatenate([[R[i], R[(i + 1) % 4], (0, 0, z1)] for i in range(4)]); fn = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); return M(V, np.repeat(fn, 3, 0), np.tile(streif(st, .1, .5), (12, 1)), np.clip(lin(c) * np.repeat(.75 + .4 * np.clip(fn @ norm(a3([.4, .75, .5])), -.3, 1), 3)[:, None], 0, 1), np.zeros(12), np.arange(12).reshape(-1, 3)).mat(A).t(*p)
    return spitz(1, d * .35, d * 1.05, c, 'weiss'), spitz(1 + fd, 0, d * .42, fassung, 'metall') if fassung else M()
def stab(p, q, r0, r1=0.0, c='#ffffff', stoff='eis', n=4):
    """Vierkantiger Stab, bei r1 = 0 mit Spitze: für Schneeflocken und feine Zeichen."""
    p, q = a3(p), a3(q); n = 3 if LOD['q'] else n; d = norm(q - p); B = basis(d, (.13, .21, 1)); a = np.arange(n) * TAU / n + .4; K = np.stack([np.cos(a), 0 * a, np.sin(a)], 1) @ B.T; V = np.concatenate([p + K * r0, q + K * max(r1, 1e-4)] if r1 > 0 else [p + K * r0, q[None]]); N = np.concatenate([K, K] if r1 > 0 else [K, d[None]]); i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.stack([i, i + n, j], 1), np.stack([j, i + n, j + n], 1)]) if r1 > 0 else np.stack([i, 0 * i + n, j], 1)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); um = (fn * N[F[:, 0]]).sum(1) < 0; F[um] = F[um][:, ::-1]; return M(V, N, streif(stoff, .3 + .1 * (V - p) @ d, .5 + .2 * (N @ B[:, 0])), np.tile(lin(c), (len(V), 1)), np.zeros(len(V)), F)


def fest(w, kn, *L, **k):
    for i, m in enumerate(L): n = len(w.teile); w.teil(m, kn, **k); w.platten.update({1000 + j: i for j in range(n, len(w.teile))})   # 0 Platte, 1 Rand
def kristallauge(w, kn, p, r, blick, form=(1.5, .62), neig=22, c='#58ecff', kern='#f4ffff', glut='#6ce8ff', platt=.55): w.auge(kn, p, r, blick, c, kern, c, gross=2.6, pup=.42, schlitz=1.5, form=form, neig=neig, platt=platt, glut=glut, licht=False)


# ------------------------------------------------------------------ Eis
def zapfen(p, q, r, n=6, c=('#2f86c4', '#86dcf4', '#ffffff'), spitz=.36, rand=0.0, doppelt=False, schief=.12, platt=1.0):
    """Eiskristall von p nach q: harte Flächen, bei rand > 0 gebrochene helle Kanten; doppelt = Spitze auch unten."""
    if LOD['q']: n, rand = (lambda g: 5 if g > 4 else 4 if g > 1.2 else 3)(r * np.linalg.norm(a3(q) - a3(p)) / (.027 * (KLEIN[0] / .036) ** 2)), 0.0
    elif rand > 0 and r * np.linalg.norm(a3(q) - a3(p)) < .055 * (KLEIN[0] / .036) ** 2: rand = 0.0
    p, q = a3(p), a3(q); L = np.linalg.norm(q - p); B = basis(q - p, (.2, .3, 1)); z = S.rng; ph = z.uniform(0, TAU); a = ph + np.arange(n) * TAU / n + z.uniform(-.16, .16, n); rr = r * z.uniform(.86, 1.12, n); ob = z.uniform(-.10, .10, n); K = lambda k, y, st=0: np.stack([np.cos(a) * rr * k, np.full(n, y) + ob * st * L, np.sin(a) * rr * k * platt], 1)
    ringe = [K(.92, .26 * L, .4), K(.90, (1 - spitz) * L, 1)] if doppelt else [K(.86, 0), K(.88, (1 - spitz) * L, 1)] if LOD['q'] else [K(.74, 0), K(1.0, .30 * L), K(.84, (1 - spitz) * L, 1)]; sp = V3(schief * r * z.uniform(-1, 1), L, schief * r * z.uniform(-1, 1)); T, H = [], []; c = [lin(x) for x in c]
    def farbe(V): t = np.clip(V[:, 1:2] / L, 0, 1); return np.where(t < .55, c[0] * (1 - t / .55) + c[1] * t / .55, c[1] * (1 - (t - .55) / .45) + c[2] * (t - .55) / .45)
    def flach(V):   # Vieleck mit hellem Rand
        V = a3(V); f = z.uniform(.84, 1.10); k = len(V)
        if rand <= 0: [(T.append(V[[0, i, i + 1]]), H.append(np.full((3, 2), (f, 0.0)))) for i in range(1, k - 1)]; return
        m = V.mean(0); I = V + (m - V) * rand; [(T.append(I[[0, i, i + 1]]), H.append(np.full((3, 2), (f, 0.0)))) for i in range(1, k - 1)]
        for i in range(k): j = (i + 1) % k; T.append(np.stack([V[i], V[j], I[j]])); H.append(np.array([[f, 1], [f, 1], [f, .25]])); T.append(np.stack([V[i], I[j], I[i]])); H.append(np.array([[f, 1], [f, .25], [f, .25]]))
    for u, v in zip(ringe[:-1], ringe[1:]): [flach([u[i], v[i], v[(i + 1) % n], u[(i + 1) % n]]) for i in range(n)]
    [flach([ringe[-1][i], sp, ringe[-1][(i + 1) % n]]) for i in range(n)]
    if doppelt: [flach([ringe[0][(i + 1) % n], V3(0, 0, 0), ringe[0][i]]) for i in range(n)]
    V = np.concatenate(T); H = np.concatenate(H); fn = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); mi = (V[0::3] + V[1::3] + V[2::3]) / 3; um = (fn * (mi - [0, L * .5, 0]) * [1, .02, 1]).sum(1) < 0; F = np.arange(len(V)).reshape(-1, 3); F[um] = F[um][:, ::-1]; fn[um] *= -1; N = np.repeat(fn, 3, 0); C = farbe(V) * H[:, :1]; C = C + (1.25 - C) * H[:, 1:] * .62
    return M(V, N, uv_('eis', V[:, 0] + V[:, 2] * .7, V[:, 1]), np.clip(C, 0, 1.4), np.zeros(len(V)), F).mat(B).t(*p)


def uv_(stoff, u, v, skal=1.0): import bau; return bau.uv(stoff, u, v, None, skal)
def strauss(P, N, R, l, n, breite=.75, r=.13, rand=0.0, **k):
    """Kristallgruppe auf Punkt P mit Achse N: mittlerer großer Kristall, kleinere ringsum."""
    B = basis(N, (.1, .2, 1)); out = M(); z = S.rng
    for i in range(n): a = i * 2.39996 + z.uniform(-.3, .3); u = np.sqrt(i / n); d = B @ norm(V3(np.cos(a) * u * breite, 1, np.sin(a) * u * breite)); o = B @ V3(np.cos(a) * u * R, 0, np.sin(a) * u * R); h = l * (1 - .62 * u) * z.uniform(.85, 1.12); out = out + zapfen(a3(P) + o - d * .10 * l, a3(P) + o + d * h, r * l * (1 - .45 * u), 6 if i < 3 else 5, rand=rand if i < 4 else 0, **k)
    return out


def flocke(R, r=.02, c='#c8f8ff', zweige=((.42, .30), (.68, .22)), n=4, stoff='eis', arme=6):
    """Schneeflocke in der xy-Ebene, Mitte im Ursprung."""
    out = M()
    for i in range(arme):
        a = TAU * i / arme + np.pi / 2; d = V3(np.cos(a), np.sin(a), 0); out = out + stab(d * R * .04, d * R, r, r * .35, c, stoff, n)
        for t, l in (zweige[-1:] if LOD['q'] else zweige):
            for s in (1, -1): b = a + s * np.pi / 3; e = V3(np.cos(b), np.sin(b), 0); out = out + stab(d * R * t, d * R * t + e * R * l, r * .85, 0, c, stoff, n)
    return out


# ------------------------------------------------------------------ Platten
def um(a, b, vorn=(0, 0, 1)):
    """Zylinderkoordinaten um ein Glied: f(Winkel in Grad ab vorn, t 0…1 von a nach b, Radius, sx, sz)."""
    a, b = a3(a), a3(b); L = np.linalg.norm(b - a); y = (b - a) / L; z = a3(vorn); z = norm(z - y * (z @ y)); x = np.cross(y, z)
    def f(w, t, R, sx=1.0, sz=1.0): w, t, R = np.broadcast_arrays(np.radians(np.asarray(w, float)), np.asarray(t, float), np.asarray(R, float)); return a + y * (t * L)[..., None] + x * (np.sin(w) * R * sx)[..., None] + z * (np.cos(w) * R * sz)[..., None]
    f.L = L; f.x, f.y, f.z = x, y, z; return f


def panzer(fn, nu, nv, dick, c='#2f66a8', c2=None, saum=GOLD, sr=.02, stoff='metall', seiten='rundum', eck=3, skal=1.0, beid=False, innen=False):
    """Gewölbte Platte fn(u, v) mit gebördeltem Rand. Ohne beid nur die Außenseite (innen liegt sie am Körper an). Rückgabe (Platte, Rand)."""
    if LOD['q']: nu, nv, eck = max(2, int(round(nu * .5))), max(1, int(round(nv * .5))), 3
    sei = ('orul' if seiten == 'rundum' else seiten) if saum and LOD['q'] else ''
    if sei:   # Quest: die äußersten Streifen der Platte selbst sind golden (nichts liegt übereinander, nichts flimmert)
        Q = np.asarray(fn(*(x.reshape(1, -1) for x in np.meshgrid([0, .5, 1], [0, .5, 1])))).reshape(3, 3, 3); eu, ev = (min(.24, 2.6 * sr / max(x, 1e-6)) for x in (np.linalg.norm(Q[1, 2] - Q[1, 0]), np.linalg.norm(Q[2, 1] - Q[0, 1])))
        def linien(n, e, a, b): L = np.linspace(0, 1, n + 1); L = L[((L == 0) | (L > 1.6 * e * a)) & ((L == 1) | (L < 1 - 1.6 * e * b))]; return np.unique(np.r_[L, [e] * a, [1 - e] * b])
        lu, lv = linien(nu, eu, 'l' in sei, 'r' in sei), linien(nv, ev, 'o' in sei, 'u' in sei); nu, nv = len(lu) - 1, len(lv) - 1; fn = lambda a, b, f=fn: f(np.interp(a, np.linspace(0, 1, len(lu)), lu), np.interp(b, np.linspace(0, 1, len(lv)), lv))
    k0, k1 = lin(c), lin(c2 or c); beid = beid or not saum; m = flaeche(fn, nu / S.q, nv / S.q, stoff, None, dick=dick if beid else 0, beid=False, skal=skal, streu=.03, minu=1, minv=1, col=lambda u, v: k0 * (1 - v.reshape(-1, 1)) + k1 * v.reshape(-1, 1)); rd = M()
    if not beid:
        P_ = m.P - m.P.mean(0)
        if (P_ * m.N).sum() < 0: m.N = -m.N; m.F = m.F[:, ::-1]
        ab_ = M(m.P - m.N * dick * .25, -m.N, m.U, m.C * [.42, .46, .56], m.G, m.F[:, ::-1], m.K) if innen else None; m.P = m.P + m.N * dick * .5
    if LOD['q']: m.P = m.P + norm(m.N) * .8 * KLEIN[0]   # der grobe Leib drückt sonst durch
    if sei:
        nn = (nu + 1) * (nv + 1); f = m.F % nn; a, b = (f // (nv + 1)).min(1), (f % (nv + 1)).min(1); go = (m.F >= 2 * nn).any(1) | (('o' in sei) & (b == 0)) | (('u' in sei) & (b == nv - 1)) | (('l' in sei) & (a == 0)) | (('r' in sei) & (a == nu - 1))
        def nur(w, gold=False): v, iv = np.unique(m.F[w], return_inverse=True); n = len(v); return M(m.P[v], m.N[v], streif('metall', v // (nv + 1) * .08, .2 + .6 * (v % 2)) if gold else m.U[v], np.tile(lin(saum), (n, 1)) if gold else m.C[v], m.G[v], iv.reshape(-1, 3), m.K[w])
        m, rd = nur(~go), nur(go, True)
    if innen and not beid: m = m + ab_   # Innenseite: beim gehobenen Arm schaut man von unten in die Schulterplatte
    if sei: return m, rd
    if saum:
        u, v = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1); e = {'o': (u, 0 * u), 'r': (0 * v + 1, v), 'u': (u[::-1], 0 * u + 1), 'l': (0 * v, v[::-1])}
        if seiten == 'rundum': U = np.concatenate([e[k][0][:-1] for k in 'orul'] + [[0]]); V = np.concatenate([e[k][1][:-1] for k in 'orul'] + [[0]]); rd = _rohr(np.asarray(fn(U, V)), sr, eck / S.q, 'metall', saum, geschlossen=True, streu=.03)
        else:
            for k in seiten: rd = rd + _rohr(np.asarray(fn(*e[k])), sr, eck / S.q, 'metall', saum, streu=.03, zu=False)
    return m, rd


def nieten(fn, n, v, r, c=GOLD, u0=.08, u1=.92):
    if LOD['q']: return M()
    U = np.linspace(u0, u1, n); V = np.full(n, float(v)); f = lambda a, b: np.asarray(fn(a, b)); N = norm(np.cross(f(U + .01, V) - f(U - .01, V), f(U, V + .02) - f(U, V - .02))); P = f(U, V); g = np.meshgrid([0, .5, 1], [0, .5, 1]); N *= np.sign(((P - f(g[0].ravel(), g[1].ravel()).mean(0)) * N).sum()) or 1
    return sum((kugelteil(p + q * r * .8, r, c, 6, 'metall') for p, q in zip(P, N)), M())   # sitzen auf der Platte
def raute(p, n, oben, b, h, d, c=KR, fassung=GOLD, fd=.34): return stein(p, n, oben, b, h, d, c, fassung, fd)


def pelz(w, kn, P, D, O, l, b, c0='#6f98c4', c1='#f6fbff', nu=3, haeng=.25, dick=.13, stoff='fell', form='spitz', **k): w.teil(blatt3(P, D, O, l, b, c0, c1, form, nu, .22, haeng, dick, stoff, .12), kn, **k)


def gewand(f, a0, a1, y0, y1, R0, R1, c, c2, saum, sr, spitz=.2, nu=4, nv=6, dick=.03, sx=1.0, sz=1.0, falte=0.0, stoff='samt'):
    """Hängende Stoff- oder Lederbahn um ein Glied (f aus um()), unten spitz."""
    def fn(u, v): t = y0 + (y1 - y0) * v * (1 - spitz * np.abs(2 * u - 1) ** 1.2 * v); return f(a0 + (a1 - a0) * u, t, R0 + (R1 - R0) * v ** .8 + falte * np.cos((u - .5) * TAU) * (.3 + v), sx, sz)
    m, r = panzer(fn, nu, nv, dick, c, c2, saum, sr, stoff, beid=not LOD['q']); return m, r, fn


# ------------------------------------------------------------------ Gletscherhaut
def gletscher(f, hoch, klein=2.6, streck=(1, .72, 1), seed=3):
    """Schollenhaut: Bruchflächen auf verschiedener Höhe mit weichen Kanten, dazu feine Splitter."""
    def fein(P, g):
        W = P + .10 / f * np.stack([S3.nz(P, 2 * f, 5 + i, 2) for i in range(3)], 1); z = S3.zellen(W * streck, f, seed); k = np.clip((z[:, 1] - z[:, 0]) * 5, 0, 1); k = k * k * (3 - 2 * k); y = S3.zellen(W * streck, f * klein, seed + 4); j = np.clip((y[:, 1] - y[:, 0]) * 4, 0, 1); n = S3.nz(P, 3 * f, 9, 3)
        return hoch * (k * (.75 + .45 * z[:, 2]) + .30 * j * (.7 + .5 * y[:, 2]) + .12 * n), (.80 + .20 * k + .10 * z[:, 2] * k + .08 * y[:, 2] * j + .07 * n)[:, None]
    return fein


def risse(f, seed=3, breite=.055, farbe=GLUT, wo=None, klein=(1, .72, 1), dichte=.05):
    """Glühende Risse genau zwischen den Schollen von gletscher()."""
    def glut(P, C, N, g): W = P + .10 / f * np.stack([S3.nz(P, 2 * f, 5 + i, 2) for i in range(3)], 1); z = S3.zellen(W * klein, f, seed); m = maske(z[:, 1] - z[:, 0], breite, breite * .25) * maske(S3.nz(P, f * .45, 21, 2), dichte, dichte + .35); m = m * wo(P, N) if wo else m; return lin(farbe) * m[:, None]
    return glut


def eishaut(tief='#123f78', hell='#bfeaff', reif=SCHNEE, y0=.6, f=2.0, seed=3, streck=(1, .72, 1)):
    def mal(P, C, N, g): n = S3.nz(P, f * .8, 9, 3); W = P + .10 / f * np.stack([S3.nz(P, 2 * f, 5 + i, 2) for i in range(3)], 1); z = S3.zellen(W * streck, f, seed); d = z[:, 1] - z[:, 0]; C = misch(C, tief, .62 * maske(-N[:, 1] + .35 * n, .0, .8)); C = misch(C, hell, .55 * maske(d, .22, .10) * maske(d, .03, .09)); return misch(C, reif, .85 * maske(N[:, 1] + .40 * n, y0, y0 + .32))
    return mal


# ------------------------------------------------------------------ Hände: vier Finger mit zwei Gelenken, Daumen
def hand(w, g, s, E, H, m, c, kralle=None, platte=None, faust=0.0, klaue=1.0):
    """E, H = Knochen Unterarm und Hand; m = Maßstab (Handbreite etwa 0,6 m · m). Finger beugen sich um +x."""
    e, h = w.P[E], w.P[H]; d = norm(h - e); rx = np.degrees(np.arctan2(-d[1], d[2])); R = lambda a: V3(d[0] * .6, -np.sin(np.radians(rx + a)), np.cos(np.radians(rx + a))); q = lambda p, l, a: p + norm(R(a)) * l
    g.quader(H, h + d * .20 * m, (.27 * m, .125 * m, .22 * m), .09 * m, c, (rx, 0, 0), .05 * m); g.kette(H, [(*(h - d * .10 * m), .20 * m), (*(h + d * .10 * m), .20 * m)], c, k=.05 * m); f1, f2 = f'Finger{s}', f'FingerB{s}'; b = h + d * .40 * m; w.knochen(f1, H, b); w.knochen(f2, f1, q(b, .24 * m, 28 + 40 * faust)); w.knochen(f'Daumen{s}', H, h + d * .16 * m + V3(-s * .22 * m, -.03 * m, .02 * m))
    for i, x in enumerate((-.205, -.068, .068, .205)):
        o = V3(x * m, 0, 0); l = (.94, 1.06, 1.0, .82)[i if s > 0 else 3 - i]; a = b + o + V3(0, .01 * m, 0); k = q(a, .24 * m * l, 28 + 40 * faust); t = q(k, .21 * m * l, 74 + 45 * faust); g.kette(f1, [(*a, .078 * m), (*k, .074 * m)], c, k=.018 * m); g.kette(f2, [(*k, .072 * m), (*t, .060 * m)], c, k=.018 * m)
        if kralle: w.teil(zapfen(t - R(74 + 45 * faust) * .03 * m, q(t, .17 * m * klaue, 96 + 45 * faust), .050 * m, 5, kralle), f2)
        if platte: up = norm(np.cross(R(28 + 40 * faust), V3(1, 0, 0))); up = up if up[1] > 0 else -up; w.teil(quader(.122 * m, .055 * m, .17 * m, 'metall', .016 * m, 2, platte).mat(basis(up, R(28 + 40 * faust))).t(*((a + k) / 2 + up * .066 * m)), f1); w.teil(kugelteil(a + up * .070 * m, (.052 * m, .044 * m, .052 * m), GOLD, 7, 'metall'), f1)
    p0 = w.P[f'Daumen{s}']; p1 = p0 + V3(-s * .10, -.10, .15) * m; p2 = p1 + V3(s * .02, -.13, .11) * m; g.kette(f'Daumen{s}', [(*p0, .092 * m), (*p1, .080 * m), (*p2, .062 * m)], c, k=.02 * m)
    if kralle: w.teil(zapfen(p2 - V3(0, -.02, .02) * m, p2 + V3(s * .04, -.13, .07) * m * klaue, .050 * m, 5, kralle), f'Daumen{s}')
    return d


# ------------------------------------------------------------------ Posen
def clip(w, name, T, L, **k):
    """posen() mit selbsttätiger Rückkehr: letzte Pose None = alles auf Ruhe."""
    ks = {q for _, p in L if p for q in p}; null = {q: 0 if q.endswith(':k') else (1, 1, 1) if q.endswith('.scl') else (0, 0, 0) for q in ks}; L = [(t, null if p is None else p) for t, p in L]; posen(w, name, T, L, **k)
def arme(a=None, b=None, z=0, e=None, y=0, h=None):
    """Beide Arme gleich: a vor/hoch, z abspreizen, e Ellbogen, h Hand."""
    o = {}
    for s in (1, -1):
        if a is not None: o[f'Arm{s}'] = (a, s * y, s * z)
        if e is not None: o[f'Elbow{s}'] = (e, 0, 0)
        if h is not None: o[f'Hand{s}'] = (h, 0, 0)
    return o
def finger(x, s=None):
    """x > 0 schließt die Faust, x < 0 spreizt."""
    return {k: v for t in ((1, -1) if s is None else (s,)) for k, v in {f'Finger{t}': (x, 0, 0), f'FingerB{t}': (x * 1.1, 0, 0), f'Daumen{t}': (x * .3, t * x * .5, 0)}.items()}
def fuss(s, x=0, y=0, z=0, k=None): o = {f'Fuss:Foot{s}': (x, y, z)}; o.update({f'Fuss:Foot{s}:k': k} if k is not None else {}); return o
