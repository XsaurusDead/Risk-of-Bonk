"""Gemeinsame Handgriffe der Lebendigen Welten: Latten, Ringe, weiche Formen, Körbe, Mützen, fliegende Funken."""
import os, sys
from teile import *
from natur import *
from gestein import *
from dach import *
from asset import dreht, pendelt, schwebt, dampft, flackert, funkelt, pulst, Motion
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'azgoroth', 'Quelle'))
def a3(p): return np.asarray(p, float)
def qn(): return S.q if nah() else 1.0
def n_(voll, pc, q, pcf=None, qf=None, pcm=None, qm=None): v = je(voll=voll, pc=pc, q=q, pcf=pcf or max(4, q * .6), qf=qf or max(4, q * .5), pcm=pcm or q, qm=qm or max(4, q * .7)); return v / (S.q if nah() else 1)   # tatsächliche Teilung je Fassung


def latte(p, q, b=.08, d=.04, c='#c89058', n=(0, 0, 1), stoff='eiche', f=.006, g=0.0):
    """Brett von p nach q, Breite b, Dicke d entlang n."""
    p, q, n = a3(p), a3(q), a3(n); u = q - p; l = np.linalg.norm(u); u = u / l; z = norm(n - u * (n @ u)) if np.linalg.norm(np.cross(n, u)) > 1e-3 else norm(np.cross(u, [.3, .8, .5])); x = np.cross(u, z); return quader(b, l, d, stoff, f if S.art == 'voll' else 0, 1, c, bs=1 if not nah() else 2, g=g).mat(np.stack([x, u, z], 1)).t(*((p + q) / 2))


def ring(r, y, d, c, stoff='metall', g=0.0, n=(41, 25, 13), oval=1.0, z=8): return rohr([(np.cos(t) * r, y, np.sin(t) * r * oval) for t in np.linspace(0, TAU, int(je(voll=n[0], pc=n[1], q=n[2], pcf=9, qf=7, pcm=n[2], qm=9)))], d, z / (S.q if S.art == 'q' else 1), stoff, c, g, geschlossen=True)


def form(L, k=.05, vox=.03, stoff='stein', c=None, tris=4000, pc=.22, q=.07, pf=.03, qf=.02, skal=1.0, g=0.0):
    """Weiche Skulptur aus Kegeln ('k', a, b, ra, rb) und Eiern ('e', Mitte, Halbmesser[, (rx, ry, rz)]); 'm' vorn = abziehen."""
    import sdf
    R = lambda t: sdf.rot(*t[3]) if len(t) > 3 else None
    def f(P):
        d = None
        for t in L:
            w = t[1:] if t[0] == 'm' else t; e = sdf.cone(P, a3(w[1]), a3(w[2]), w[3], w[4]) if w[0] == 'k' else sdf.ellipsoid(P, a3(w[1]), a3(w[2]), R(w))
            d = e if d is None else (sdf.smax(d, -e, k * .5) if t[0] == 'm' else sdf.smin(d, e, k))
        return d
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for t in L:
        if t[0] == 'm': continue
        if t[0] == 'k': A, r = np.stack([a3(t[1]), a3(t[2])]), max(t[3], t[4])
        else: A, r = a3(t[1])[None], np.max(t[2])
        lo, hi = np.minimum(lo, A.min(0) - r - k), np.maximum(hi, A.max(0) + r + k)
    alt = S.art; return sdfteil(f, lo, hi, vox, stoff, c, tris, skal, g, je(voll=1, pc=pc, q=q, pcf=pf, qf=qf, pcm=q, qm=pf))


def korb(r=.27, h=.32, c=('#d8a050', '#c08838'), rand='#e8b868', stoff='stroh', henkel=True):
    n = int(je(voll=9, pc=6, q=4, pcf=2, qf=2)); k = int(je(voll=61, pc=37, q=17, pcf=9, qf=7)); m = dreh([(0, .015), (r * .76, .015)], n_(20, 12, 8), stoff, c[1])
    for i in range(n): t = (i + .5) / n; m = m + rohr([(np.cos(w) * r * (.78 + .22 * t) * (1 + .018 * np.sin(w * 12 + i * np.pi)), h * t, np.sin(w) * r * (.78 + .22 * t) * (1 + .018 * np.sin(w * 12 + i * np.pi))) for w in np.linspace(0, TAU, k)], h / n * .60, n_(7, 6, 4), stoff, c[i % len(c)], geschlossen=True)
    m = m + ring(r * 1.03, h, .024, rand, stoff, z=7); return m + rohr([(r * np.cos(t), h + r * 1.05 * np.sin(t), 0) for t in np.linspace(0, np.pi, int(je(voll=19, pc=11, q=7, pcf=5, qf=5)))], .018, 7 / qn() if S.art == 'q' else 7, stoff, rand) if henkel else m


def rauch(a, p, r=.13, hoch=1.6, n=3, takt=2, c='#f4f0ea', g=1.9):
    if nah():
        for i in range(n): a.teil(kugel(r, n_(12, 8, 6), 'weiss', c).s_(1, .85, 1).t(*p), p, dampft(hoch, takt, g, ph=i / n))


def funken(a, P, r=.02, c='#c8fff4', mat='aqua', hoch=1.2, takt=2):
    if nah():
        for i, p in enumerate(P): a.teil(kugel(r, n_(8, 6, 5), 'weiss', c).stoff(mat).t(*p), tuple(p), funkelt(hoch, takt + i % 3, ph=(i * .382) % 1))


def faerbe(m, fn):
    """Eckfarbe mit fn(P, N) -> Faktor oder (n,3) malnehmen."""
    f = np.asarray(fn(m.P, m.N), float); m.C = np.clip(m.C * (f[:, None] if f.ndim == 1 else f), 0, 1); return m


def misch_(m, c, w): w = np.clip(np.asarray(w, float), 0, 1)[:, None]; m.C = m.C * (1 - w) + lin(c) * w; return m


def flamme_(a, p, h, r, c='#ffb040', mat='flamme', takt=18):
    if nah(): a.teil(dreh(spline([(0, h), (r * .45, h * .62), (r, h * .24), (r * .7, 0), (0, 0)], 2), n_(12, 9, 6), 'weiss', c, hart=170).stoff(mat).t(*p), p, flackert(.16, takt))
    else: a += dreh([(0, h), (r, h * .24), (0, 0)], 4, 'weiss', c).stoff(mat).t(*p)


def vogel_(c='#5a7ac0', b='#ff9a50'):
    m = kugel(1, n_(16, 10, 6), 'weiss', c).s_(.050, .052, .070).t(0, .055, 0); misch_(m, b, np.clip((m.P[:, 2] + m.P[:, 1] * .4 - .045) * 60, 0, 1)); k = kugel(1, n_(14, 9, 6), 'weiss', c).s_(.040, .038, .040).t(0, .118, .034); misch_(k, b, np.clip((k.P[:, 2] - .050) * 90, 0, 1)); m = m + k + dreh([(0, .035), (.010, 0), (0, 0)], n_(7, 6, 4), 'weiss', '#4a3428').r(92, 0, 0).t(0, .112, .070)
    for s in (-1, 1): m = m + kugel(.0085, n_(7, 5, 4), 'weiss', '#140c0a').t(s * .028, .128, .056) + kugel(1, n_(10, 7, 5), 'weiss', c).s_(.012, .030, .058).r(-14, 0, 0).t(s * .048, .062, -.012)
    return m + quader(.040, .010, .090, 'weiss', 0, 2, c).r(8, 0, 0).t(0, .058, -.092)


def kuppel_ring(P, d, c, stoff='metall', g=0.0, z=6): return rohr(P, d, z / (S.q if S.art == 'q' else 1), stoff, c, g)
def spirale(r0, r1, w, n, z=0.0): t = np.linspace(0, 1, n); a = t * w * TAU; r = r0 * (r1 / r0) ** t; return np.stack([np.cos(a) * r, np.sin(a) * r, z + 0 * t], 1)
