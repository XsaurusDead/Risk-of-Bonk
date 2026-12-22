"""Formen für Lebewesen im Wasser: Körper aus Querschnitten, Flossen mit Strahlen, gewölbte Blütenblätter; dazu die Schwimmwelle für Einzeldateien."""
import numpy as np
from teile import *
from natur import *
from gestein import wuerfelkugel, rauschen
import asset, ding
from ding import Ding
from gltf import quat_axis, qfix, qmul
from haut import schuppen


def hart(m): return m.P, m.F
def linie(X, Y, s):
    """Weiche Linie durch Stützpunkte ohne Überschwingen."""
    from scipy.interpolate import PchipInterpolator; return PchipInterpolator(X, Y)(s)


def koerper(X, Y, HW, HO, HU, nz, na, uvf, L=1.0, eckig=2.0, farbe=None, relief=None, zu=True, dicht=None):
    """Körper entlang +Z (X = 0 vorn … 1 hinten): Y Mitte, HW halbe Breite, HO/HU Höhe über/unter der Mitte, alles mal L. uvf(s, a) -> (u, v) im Atlas, a = 0..1 ab Bauch."""
    s = np.linspace(0, 1, nz + 1); s = s if dicht is None else dicht(s); a = np.linspace(0, 1, na + 1); w = (a * 2 - 1) * np.pi; y, hw, ho, hu = (linie(X, q, s) for q in (Y, HW, HO, HU)); si, co = np.sin(w), np.cos(w); e = 2 / eckig
    x = np.sign(si) * np.abs(si) ** e; c = np.sign(co) * np.abs(co) ** e; P = np.stack([hw[:, None] * x[None], y[:, None] + np.where(c[None] > 0, ho[:, None], hu[:, None]) * c[None], np.repeat((0.5 - s)[:, None], na + 1, 1)], -1) * L; F = bau._gitter(nz + 1, na + 1)
    S_, A_ = np.meshgrid(s, a, indexing='ij'); Q = P.reshape(-1, 3); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); mi = np.repeat(np.stack([0 * s, y * L, (0.5 - s) * L], 1), na + 1, 0)
    if (fn * (Q - mi)[F].sum(1)).sum() < 0: F = F[:, ::-1]
    N = normalen(Q, F)
    if relief is not None: Q = Q + N * relief(S_, A_).reshape(-1, 1); N = normalen(Q, F)
    C = np.ones((len(Q), 3)) if farbe is None else np.asarray(farbe(S_.ravel(), A_.ravel(), Q, N)).reshape(-1, 3); m = M(Q, N, uvf(S_, A_).reshape(-1, 2), C, np.zeros(len(Q)), F)
    if zu:
        for i, z in ((0, 1.0), (nz, -1.0)):
            r = np.arange(na + 1) + i * (na + 1); mitte = Q[r].mean(0) + [0, 0, z * 0.004 * L]; PP = np.vstack([mitte, Q[r]]); f = np.stack([np.zeros(na, int), np.arange(1, na + 1), np.arange(2, na + 2)], 1)
            if (np.cross(PP[f[:, 1]] - mitte, PP[f[:, 2]] - mitte)[:, 2] * z).sum() < 0: f = f[:, ::-1]
            m = m + M(PP, np.vstack([[0, 0, z], N[r]]), np.vstack([m.U[r].mean(0), m.U[r]]), np.vstack([C[r].mean(0), C[r]]), np.zeros(na + 2), f)
    return m


def hautslot(streifen, k, n=4): return lambda s, a: streif(streifen, (k + 0.012 + 0.976 * np.clip(s, 0, 1)) / n, np.clip(a, 0, 1))


def flosse(basis, richt, laenge, strahlen, farben, bieg=(0, 0, 0), welle=0.0, seed=1, nv=(12, 4, 2), nu=None, zacken=0.10, ph=0.0, mat='atlas', kamm=0.004, u0=None, stoff='flosse', weich=2.0):
    """Flosse als Fächer: basis(u), richt(u), laenge(u) für u = 0..1; Haut mit erhabenen Strahlen, Saum zwischen den Strahlen eingezogen."""
    g = np.random.default_rng(seed); n = je(voll=strahlen * 4, pc=strahlen, pcf=3, q=max(3, strahlen // 3), qf=2) if nu is None else je(voll=nu[0], pc=nu[1], q=nu[2]); mv = je(voll=nv[0], pc=nv[1], q=nv[2]); lm = 1.0; bi = np.asarray(bieg, float); sc = S.q; u0 = g.uniform(0, 1) if u0 is None else u0
    def fn(u, v):
        B, D, l = basis(u), norm(richt(u)), np.asarray(laenge(u), float); k = np.abs(np.sin(np.pi * strahlen * u)) if S.art == 'voll' else 1.0; l = l * (1 - zacken * (1 - k)) if S.art == 'voll' else l; P = B + D * (l * v)[..., None] + bi * (l * v ** weich)[..., None]
        q = norm(np.cross(np.gradient(basis(np.clip(u, 0, 1)) + D * 0.3 * (l * 0 + 1)[..., None], axis=0), D) + 1e-9); return P + q * (l * welle * np.sin(u * 7 + v * 5.5 + ph) * v)[..., None] + (q * (kamm * l * np.cos(TAU * strahlen * u) * v ** 0.5)[..., None] if S.art == 'voll' else 0)
    m = flaeche(fn, n / max(sc, 1e-6) / (0.72 if S.spar and voll() else 1), mv / max(sc, 1e-6), stoff, None, beid=(mat == 'atlas'), minu=2, minv=1, streu=0.0, uvfn=lambda u, v: streif(stoff, u0 + u * strahlen / 64, v), col=lambda u, v: rampe(farben, v ** 0.8)); m.N = norm(m.N * 0.55 + np.array([0, 0.62, 0])); return m.stoff(mat)


def auge(p, r, seite, iris='#f0c04c', c='#0c0c12'):
    """Fischauge: Kugel mit Pupille, Goldring und Glanzpunkt, blickt zur Seite."""
    n = je(voll=26, pc=12, q=6) / max(S.q, 1e-6); m = dreh([(0, 1.0), (0.30, 0.955), (0.52, 0.855), (0.58, 0.82), (0.80, 0.60), (0.97, 0.22), (1.0, 0.0), (0.9, -0.35)] if nah() and S.art != 'q' else [(0, 1.0), (0.56, 0.82), (1.0, 0.0)], n, 'weiss', None, hart=180, streu=0); d = np.linalg.norm(m.P[:, [0, 2]], axis=1)
    m.C = np.where((d < 0.54)[:, None], lin(c), np.where((d < 0.86)[:, None], lin(iris), lin('#2c2430'))) if S.art != 'q' else np.where((d < 0.6)[:, None], lin(c), lin(iris)); m = m.s_(r, r * 0.75, r).r(0, 0, -90 * seite)
    if S.art != 'q': m = m + kugel(r * 0.17, 8, 'weiss', '#ffffff').t(seite * r * 0.70, r * 0.30, r * 0.25)
    return m.t(*p)


# ------------------------------------------------------------------ Blütenblätter
def kranz(n, l, b, auf, farben, seed=1, cup=0.55, spitz=1.0, y=0.0, r0=0.0, stoff='bluete', mat='bluet', fein=None, streu=0.06, rueck=0.25, dreh_=0.0, fuss=0.35):
    """n gewölbte Blütenblätter im Kreis. l Länge, b Breite, auf = Steilheit in Grad (0 flach, 90 senkrecht), rueck = Spitze biegt sich zurück oder (negativ) nach innen."""
    g = np.random.default_rng(seed); nu, nv = fein or je(voll=(14, 10), pc=(5, 4), q=(3, 2), pcf=(2, 2), qf=(1, 2)); t = np.linspace(0, 1, nu + 1); q = np.linspace(-1, 1, nv + 1); T, Q = np.meshgrid(t, q, indexing='ij'); w = (fuss + (1 - fuss) * np.sin(np.pi * np.clip(T, 0, 1) ** 0.75)) * np.clip((1 - T ** (3.2 / spitz)), 0, 1) ** 0.62; out = M()
    for i in range(n):
        a = i * TAU / n + g.uniform(-streu, streu) + dreh_; e = np.radians(auf + g.uniform(-4, 4)); ll = l * g.uniform(0.94, 1.05); bb = b * g.uniform(0.94, 1.06) / 2; kr = np.cumsum(np.r_[0, np.full(nu, 1.0 / nu)]) ; win = e + rueck * -1.0 * (t ** 1.6) + 0.35 * np.sin(np.pi * t) * cup; dx = np.r_[0, np.cumsum(np.cos((win[1:] + win[:-1]) / 2) / nu)]; dy = np.r_[0, np.cumsum(np.sin((win[1:] + win[:-1]) / 2) / nu)]
        X = r0 + ll * dx[:, None] - cup * bb * w * Q ** 2 * np.sin(win)[:, None] * 1.0; Y = y + ll * dy[:, None] + cup * bb * w * Q ** 2 * np.cos(win)[:, None]; Z = bb * w * Q; P = np.stack([X, Y, Z], -1); P = P.reshape(-1, 3) @ rot(0, -np.degrees(a), 0).T; F = bau._gitter(nu + 1, nv + 1); N = normalen(P, F)
        if (N[:, 1].sum() if auf < 80 else -(N[:, 0] * np.cos(a) + N[:, 2] * np.sin(a)).sum()) < 0: F = F[:, ::-1]; N = -N
        k = g.integers(0, 8); U = streif(stoff, (k + 0.02 + 0.96 * T) / 8, 0.5 + 0.48 * Q); C = rampe(farben, np.clip(T + g.uniform(-0.05, 0.05), 0, 1)) * g.uniform(0.95, 1.05); aus = norm(np.array([np.cos(a) * 0.5, 0.9, np.sin(a) * 0.5])); m = M(P, norm(N * (0.50 if auf < 80 else 0.75) + aus * (0.50 if auf < 80 else 0.25)), U.reshape(-1, 2), np.clip(C, 0, 1).reshape(-1, 3), np.zeros(len(P)), F); out = out + m
    return out.stoff(mat)


def knospenform(R, H, blaetter_, kelch, seed=1, mat='bluet', reihen=2):
    """Geschlossene Knospe: tropfenförmiger Kern, darüber Schalen, die sich dachziegelartig überlappen, unten Kelchblätter. Fuß im Ursprung, Spitze oben."""
    g = np.random.default_rng(seed); rf = lambda t: R * np.sin(np.pi * np.clip(t, 0, 1) ** 0.72) ** 0.80 * (1 - 0.25 * t) * 1.08; m = M(); L = []
    for j in range(reihen if S.art != 'q' else 1):
        n = 5; L += [(k * TAU / n + j * 0.63, 0.80, 0.97 + 0.045 * j + 0.012 * (k % 2), 0.02, 1.0 - 0.10 * j, blaetter_, 'bluete', 0.75) for k in range(n)]
    L += [(k * TAU / 4 + 0.3, 0.62, 1.09, 0.0, 0.62, kelch, 'blatt', 0.9) for k in range(4 if S.art != 'q' else 3)]
    for a0, br, f, t0, t1, fa, st, sp in L:
        def fn(u, v): t = t0 + (t1 - t0) * u; w = a0 + (v * 2 - 1) * br * np.clip(1 - u ** 3.2, 0, 1) ** sp * (0.75 + 0.35 * np.sin(np.pi * u)); r = rf(t) * f * (1 + 0.05 * (v - 0.5) - 0.03 * np.abs(v * 2 - 1) ** 3) + R * 0.03 * u; return np.stack([np.cos(w) * r, t * H, np.sin(w) * r], -1)
        k = g.integers(0, 8); q = flaeche(fn, je(voll=16, pc=6, q=3) / S.q, je(voll=12, pc=4, q=2) / S.q, st, None, beid=False, minu=2, minv=2, streu=0.04, uvfn=lambda u, v, k=k: streif(st, (k + 0.02 + 0.96 * u) / 8, 0.02 + 0.96 * v), col=lambda u, v: rampe(fa, u * 0.95 + 0.10 * np.abs(v * 2 - 1))); fnn = np.cross(q.P[q.F[:, 1]] - q.P[q.F[:, 0]], q.P[q.F[:, 2]] - q.P[q.F[:, 0]])
        if (fnn * (q.P[q.F[:, 0]] * [1, 0, 1])).sum() < 0: q.F = q.F[:, ::-1]
        N = normalen(q.P, q.F); q.N = norm(N * 0.8 + np.array([0, 0.25, 0])); m = m + q
    return m.stoff(mat if mat != 'atlas' else 'bluet')


def tropfen(P, r, g=1):
    """Wassertropfen: flache, glänzende Kuppen."""
    if S.art not in ('voll', 'pc'): return M()
    m = M(); n = je(voll=14, pc=6) / S.q
    for p, q in zip(P, np.broadcast_to(r, len(P))): m = m + dreh([(0, 0.62), (0.45, 0.52), (0.82, 0.25), (1.0, 0.0)] if S.art == 'voll' else [(0, 0.6), (0.75, 0.32), (1.0, 0.0)], n, 'weiss', '#c4eaf4', 1.0, hart=180, streu=0).s_(q).t(*p)
    return m


# ------------------------------------------------------------------ Modellklasse mit Schwimmwelle
class WasserDing(Ding):
    """schwimm = dict(L, amp, welle, fl): In der Einzeldatei läuft eine Welle durch den Körper (zwei Formziele, sin und cos), ein drittes bewegt die Brustflossen. Im Kit bleibt das Netz ruhig."""
    schwimm = None

    def backen(s, strahlen=40):
        """Blüten nehmen nur wenig Umgebungsschatten an (dünne Blätter lassen Licht durch) und sind danach von beiden Seiten gleich hell."""
        N = s.netze(); vor = [m.C.copy() for m in N]; super().backen(strahlen); hell = [MATS.index(k) for k in ('bluet', 'nacht', 'schiller')]
        for m, c in zip(N, vor):
            if not len(m.F): continue
            k = np.isin(m.K, hell); i = np.zeros(len(m.P), bool); i[m.F[k].ravel()] = True; m.C[i] = c[i] * 0.80 + m.C[i] * 0.20
            if k.any(): m.F = np.vstack([m.F, m.F[k][:, ::-1]]); m.K = np.r_[m.K, m.K[k]]
        return s

    def knoten(s, g, cache, clip=False, name=None):
        if not (clip and s.schwimm): return super().knoten(g, cache, clip, name)
        w = s.schwimm; L = w['L']; pr = s._prims(s.fest, cache); n = asset.PFX + s.name
        for q in pr:
            P = q['pos']; t = np.clip(0.5 - P[:, 2] / L, 0, 1.15); A = L * w['amp'] * (0.16 + 0.10 * np.exp(-t / 0.08) + 1.0 * t ** 2.2); k = TAU * t / w['welle']; z = np.zeros((len(P), 3)); a, b, c = z.copy(), z.copy(), z.copy(); a[:, 0] = A * np.sin(k); b[:, 0] = -A * np.cos(k)
            hw = w['breite'](t); u = np.clip((np.abs(P[:, 0]) - hw) / (0.12 * L), 0, 1.3) * (t < 0.62); c[:, 1] = u * L * 0.050; c[:, 2] = u * L * 0.022; q['targets'] = [(a, None), (b, None), (c, None)]
        nd = g.node(n + '_Koerper', g.mesh(n, pr)); r = g.node(n, None, children=[nd], extras={'schwimmen': {'laenge': L, 'welle': w['welle'], 'ausschlag': w['amp']}}, root=True)
        for nm, dauer, zyk, st in (('Schwimmen', 2.0, 3, 1.0), ('Idle', 4.0, 2, 0.45)): zt = np.linspace(0, dauer, 49); p = TAU * zyk * zt / dauer; g.animation(nm, [(nd, 'weights', zt, np.stack([np.cos(p) * st, np.sin(p) * st, np.sin(p * (1 if zyk < 3 else 2) + 0.6)], 1))])
        return r
    @property
    def bewegt(s): return bool(s.schwimm) or bool(s.teile or s.tuecher or s.wiegt)
    def arten(s): return ['schwimmwelle'] if s.schwimm else super().arten()


ding.Ding = WasserDing
