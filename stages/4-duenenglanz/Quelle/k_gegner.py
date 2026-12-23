"""Kreaturen der versunkenen Wüste: Kheret der Skarabäuskönig (Boss), Sandgolem (Mini-Boss), Schwarmkäfer, Mumie, Grabwächter, Grabgeist, Sandskorpion, Wüstenkobra."""
import mimik
import os, numpy as np
import sdfn as S3
import glyphen as GZ
import wueste as WU
from wesen import Wesen, V3, rotm
from wteile import *
from bewegung import bein as beinchen, gelenk
from k_bewegung import *
import wesen as _ws


BLOCK = 200000


def _stuecke(n): return [slice(i, i + BLOCK) for i in range(0, n, BLOCK)]
def _grundfarbe(g, P, saum, seed=3, _alt=_ws.Gruppe.grundfarbe):
    """Wie Gruppe.grundfarbe, aber in Blöcken: Punkte × Bauteile bei 3072² sprengt sonst den Speicher (Golem 9,8 GB). Die Einflusswerte braucht beim Backen niemand, darum nur bei kleinen Mengen."""
    return _alt(g, P, saum, seed) if len(P) <= BLOCK else (np.concatenate([_alt(g, P[q], saum, seed)[0] for q in _stuecke(len(P))]), None)
def _oberflaeche(g, P, gr, _alt=_ws.oberflaeche):
    if len(P) <= BLOCK: return _alt(g, P, gr)
    T = [_alt(g, P[q], gr) for q in _stuecke(len(P))]; return tuple(np.concatenate([t[k] for t in T]) for k in (0, 1))
def _geblockt(fn):
    if getattr(fn, 'geblockt', 0): return fn
    def f(P, C, N, g): return fn(P, C, N, g) if len(P) <= BLOCK else np.concatenate([fn(P[q], C[q], N[q], g) for q in _stuecke(len(P))])
    f.geblockt = 1; return f
def _backen(s, n, _alt=_ws.Wesen.backen):
    for g in s.gl: g.malen = [_geblockt(f) for f in g.malen]; g.glut = g.glut and _geblockt(g.glut)
    return _alt(s, n)


_ws.Gruppe.grundfarbe, _ws.oberflaeche, _ws.Wesen.backen = _grundfarbe, _oberflaeche, _backen
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt'); LR = ((1, 'L'), (-1, 'R'))
GOLD, GOLDH, GOLDD, LAPIS, LAPISD, TUERKIS, KARNEOL, CREME, NACHT = '#f0b440', '#ffe08a', '#a8661c', '#2a58cc', '#152c74', '#27c4b0', '#d8452c', '#f6e6c4', '#1a1830'
MAG, MAGH, SONNE = '#5af0dc', '#e8fffa', '#ffb52e'


# ------------------------------------------------------------------ gemeinsame Bauteile
def fest(w, kn, *L, **k): [w.teil(m, kn, **k) for m in L]
def leuchtauge(w, kn, p, r, blick, form=(1.4, .75), neig=16, c=MAG, kern=MAGH, glut='#4ae8d4', platt=.6): w.auge(kn, p, r, blick, c, kern, c, gross=2.6, pup=.42, schlitz=1.4, form=form, neig=neig, platt=platt, glut=glut, licht=False, spalt=(.13, .50, '#04222c'))
def linie(x, c, b): return maske(np.abs(np.asarray(x) - c), b, b * .55)
_GB = {}
def glyphen(u, v, namen):
    """Bilderschrift als Maske 0…1: u zählt die Zeichen, v läuft von unten (0) nach oben (1)."""
    namen = tuple(namen); h = 128
    if namen not in _GB:
        from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter
        im = Image.new('L', (h * len(namen), h), 0); d = ImageDraw.Draw(im); q = lambda A, i: [((i + .5 + x * .78) * h, (.93 - y * .86) * h) for x, y in A]
        for i, n in enumerate(namen):
            for P, L in GZ.Z[n]:
                d.polygon(q(P, i), fill=255)
                if L is not None: d.polygon(q(L, i), fill=0)
        _GB[namen] = np.clip((gaussian_filter(np.asarray(im, np.float32) / 255, 1.6) - .25) * 2, 0, 1)
    from scipy.ndimage import map_coordinates as mc
    B = _GB[namen]; u = np.asarray(u, float); v = np.asarray(v, float); m = (v > 0) & (v < 1); o = np.zeros(len(u))
    if m.any(): o[m] = mc(B, [(1 - v[m]) * h - .5, (u[m] % len(namen)) * h - .5], order=1, mode='nearest')
    return o
def federn(r, c):
    """Schuppenfedern wie auf ägyptischen Flügeln: Kennzahl der Reihe, Abstand zur Kante, Höhe, Lage quer."""
    i = np.floor(r); f = r - i; cx = (c + .5 * (i % 2)) % 1 - .5; e = .52 + .46 * np.sqrt(np.clip(1 - (2 * cx) ** 2, 0, 1)); n = f > e; cy = (c + .5 * ((i + 1) % 2)) % 1 - .5; return i + n, np.abs(f - e), np.where(n, f - e, .35 + .65 * f / e), np.where(n, cy, cx)
def binden(P, g, breite, schraeg=.5, seed=3):
    """Gewickelte Leinenbinden längs jeder Form: Höhe 0…1 (Überlappung), Kennzahl der Lage, Lage in der Binde."""
    D = g.einfluss(P)[:, g.add]; j = D.argmin(1); Q = g.Qa[g.add][j]; ke = Q[:, 0] < .5; a = Q[:, 1:4]; d = np.where(ke[:, None], Q[:, 4:7] - a, [[0, 1.0, 0]]); d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); s = np.where(ke[:, None], Q[:, 11:14], [[1.0, 0, 0]]); c = np.cross(d, s); r = P - a; t = (r * d).sum(1); phi = np.arctan2((r * c).sum(1), (r * s).sum(1)); n = S3.nz(P, 1.6 / breite / 6, seed, 2)
    q = t / breite + schraeg * np.sin(phi + j * 1.7) + .22 * n; i = np.floor(q); f = q - i; return f, i + 31 * j, phi, np.minimum(f, 1 - f)
def nahe(g, P, ii, b): D = g.einfluss(P); return maske(D[:, ii].min(1) - D[:, g.add].min(1), b, b * .35)
def hohl(g, farbe, n=1): g.hohl = getattr(g, 'hohl', []) + [(i, farbe) for i in range(len(g.Q) - n, len(g.Q))]
def hohlfarbe(b, st=.92):
    """Ausgehöhltes (Ohrmuscheln, Kapuze) in der eigenen Farbe malen: abgezogene Formen färben sonst nicht."""
    def fn(P, C, N, g):
        D = g.einfluss(P)
        for i, c in g.hohl: C = misch(C, c, st * maske(np.abs(D[:, i]), b, b * .35))
        return C
    return fn
def reihe_perlen(w, kn, L, r, farben, stoff='email'): [w.teil(kugelteil(p, r, farben[i % len(farben)], 7, 'metall' if farben[i % len(farben)] in (GOLD, GOLDH) else stoff), kn) for i, p in enumerate(L)]
def scheibe(p, n, r, d, c, stoff='metall', seg_=26, prof=None): return richten(dreh((prof or [(0, d), (r * .55, d * .92), (r * .9, d * .5), (r, 0), (r * .9, -d * .5), (r * .55, -d * .92), (0, -d)])[::-1], seg_ / S.q, stoff, c, hart=60), p, n)
def ringteil(p, n, R, r, c=GOLD, seg_=30, sz=1.0): return richten(dreh([(R - r, 0), (R - r * .7, -r * .7), (R, -r), (R + r * .7, -r * .7), (R + r, 0), (R + r * .7, r * .7), (R, r), (R - r * .7, r * .7), (R - r, 0)], seg_ / S.q, 'metall', c, hart=80).s_(1, 1, sz), p, n)


# ------------------------------------------------------------------ Käferleib in Einheiten von k (König und Schwarm teilen ihn sich)
ZK = ('ankh', 'sonne', 'falke', 'djed', 'auge', 'was', 'skarab', 'kobra', 'schilf2', 'feder')
def kaefer(w, k, koenig):
    K_ = lambda L: [tuple(k * q for q in p) for p in L]; v = lambda x, y, z: V3(x, y, z) * k; T, D, H = ('#2f3468', '#171a3e', '#4e5ca4') if koenig else ('#2a3a6e', '#172046', '#486ab4')
    w.knochen('Bauch', 'Body', v(0, .62, -.45)); [w.knochen(f'Kiefer{L}', 'Head', v(s * .09, .64, 1.08)) for s, L in LR]; [w.knochen(f'Fuehler{L}', 'Head', v(s * .085, .755, 1.065), (120, 8, 0)) for s, L in LR]; w.spitze = {f'Fuehler{L}': v(s * .16, .12, .16) for s, L in LR}
    g = w.g('leib', 'chitin', k=.03 * k); g.ei('Body', v(0, .62, .12), tuple(v(.47, .23, .50)), T); g.ei('Bauch', v(0, .61, -.42), tuple(v(.45, .23, .46)), T); g.ei('Body', v(0, .50, .10), tuple(v(.30, .17, .42)), D)
    for i in range(5): z = -.16 - .135 * i; R = np.sqrt(max(.05, 1 - ((z + .30) / .66) ** 2)); g.kette('Bauch', K_([(-.40 * R, .60, z, .045), (-.24 * R, .43, z, .05), (0, .385, z, .05), (.24 * R, .43, z, .05), (.40 * R, .60, z, .045)]), H, sy=.7, k=.012 * k)   # Bauchringe
    # Kopf: Grabschaufel mit Zähnen
    g.ei('Head', v(0, .71, .90), tuple(v(.285, .165, .20)), T); g.ei('Head', v(0, .775, .93), tuple(v(.17, .10, .15)), H)
    for i, a in enumerate(np.radians([-62, -37, -12.5, 12.5, 37, 62])): d = V3(np.sin(a), 0, np.cos(a)); c = V3(0, .665, .90); g.kette('Head', K_([(*(c + d * [.16, 0, .12]), .085), (*(c + d * [.27, 0, .20] + [0, -.012, 0]), .062), (*(c + d * [.36, 0, .285] + [0, .012, 0]), .014)]), H, sy=.55, k=.018 * k, seite=(np.cos(a), 0, -np.sin(a)))
    for s, L in LR:
        g.ei('Head', v(s * .185, .775, .985), tuple(v(.075, .055, .07)), D, k=.02 * k); g.kette('Head', K_([(s * .06, .83, 1.04, .022), (s * .17, .855, 1.02, .032), (s * .27, .815, .92, .014)]), H, k=.012 * k)
        g.kette(f'Kiefer{L}', K_([(s * .10, .635, 1.06, .045), (s * .175, .62, 1.18, .038), (s * .12, .625, 1.30, .024), (s * .03, .63, 1.345, .005)]), D, k=.01 * k)
        F = f'Fuehler{L}'; g.kette(F, K_([(s * .080, .750, 1.050, .020), (s * .135, .815, 1.130, .014), (s * .200, .865, 1.200, .016)]), D, k=.008 * k)
        for q in (-1, 0, 1): g.kette(F, K_([(s * .195, .862, 1.195, .014), (s * (.245 + .025 * q), .895 + .035 * q, 1.285 - .02 * abs(q), .020)]), GOLD, sy=.6, k=.006 * k)
        leuchtauge(w, 'Head', v(s * .192, .800, 1.022), .062 * k, (s * .50, .32, .80), (1.35, .80), 14)
    for s, L in LR:
        g.kette('Head', K_([(s * .050, .800, 1.072, .014), (s * .140, .868, 1.045, .022), (s * .245, .868, .965, .018), (s * .290, .820, .880, .010)]), GOLD if koenig else H, sy=.8, k=.012 * k); g.ei('Head', v(s * .215, .715, .985), tuple(v(.060, .040, .060)), H, k=.02 * k)
        if koenig: [w.teil(kugelteil(v(s * (.075 + .040 * i), .728 - .008 * i, 1.082 - .020 * i), .013 * k, (TUERKIS, KARNEOL, TUERKIS)[i], 8, 'email'), 'Head') for i in range(3)]
    if koenig: m0, m1 = stein(v(0, .790, 1.080), (0, .35, 1), (0, 1, 0), .036 * k, .050 * k, .020 * k, MAG, GOLD, .34); w.teil(m0, 'Head', glut='#48e8d4'); w.teil(m1, 'Head')
    def leibfarbe(P, C, N, g):
        x, y, z = (P / k).T; n = S3.nz(P / k, 6, 9, 3); C = misch(C, '#4a78c8' if koenig else '#5a8ae0', .30 * maske(N[:, 1] + .3 * n, .4, 1)); C = misch(C, '#38b8a8', .28 * maske(np.abs(N[:, 0]) + .3 * n, .6, 1.0)); C = misch(C, GOLD, .9 * maske(z + .012 * n, 1.145, 1.175) * maske(y, .60, .64) * maske(np.abs(x), .34, .30) * maske(y, .76, .72)); return C
    g.malen.append(leibfarbe)
    # Halsschild
    h = w.g('schild', 'chitin', anteil=.34 if koenig else .5, amp=.5, k=.03 * k); h.ei('Body', v(0, .80, .50), tuple(v(.515, .30, .315)), LAPIS); h.quader('Body', v(0, .30, .5), tuple(v(1, .36, 1)), .01 * k, D, None, .03 * k, 1); [h.kette('Body', K_([(s * .30, .90, .74, .06), (s * .44, .80, .72, .05), (s * .50, .72, .80, .010)]), LAPIS, k=.04 * k) for s in (1, -1)]
    def sm(P):
        x, y, z = (P / k).T; q = np.abs(x); r = np.sqrt((x / .515) ** 2 + ((z - .50) / .315) ** 2); rand = np.maximum(linie(r, .93, .055), linie(y, .685, .022)); a = np.arctan2(x, z - .40)
        if not koenig: return np.maximum(rand, linie(r, .62, .03) * maske(z, .42, .48)), 0 * x
        gl = glyphen((x - .245 * np.sign(x)) / (.25 * np.sign(x) * -1) + .5, (z - .37) / .25, ('auge',)) * (np.abs(q - .245) < .124) * maske(y, .78, .82); st = maske(np.sin(a * 22), .3, .75) * linie(r, .80, .055) * maske(y, .70, .74); return np.maximum(rand, np.maximum(gl, linie(r, .69, .018) * maske(y, .7, .74))), st
    def schildfarbe(P, C, N, g): m, st = sm(P); n = S3.nz(P / k, 7, 9, 3); C = misch(C, '#3f8fe8', .5 * maske(N[:, 1] + .3 * n, .7, 1.05)); C = misch(C, LAPISD, .6 * maske(-n, .2, .8)); C = misch(C, TUERKIS, st); return misch(C, GOLD, m)
    h.malen.append(schildfarbe)
    def schildfein(P, g): m, st = sm(P); n = S3.nz(P / k, 16, 3, 3); z_ = S3.zellen(P / k, 34, 5); gr = np.clip(1 - z_[:, 0] * 2.6, 0, 1); return k * (.0085 * m + .004 * st + (.0016 * n - .0026 * gr) * (1 - m)), (1 + .10 * n + .10 * m - .18 * gr * (1 - m))[:, None]
    h.fein = schildfein
    # Flügeldecken: zwei hohle Schalen
    def dm(P):
        x, y, z = (P / k).T; q = np.abs(x); l = np.arctan2(q, np.maximum(y - .60, .02)) / (np.pi / 2); zz = (.575 - z) / 1.40; rand = np.maximum(np.maximum(linie(q, .012, .030), maske(l, .895, .915)), maske(zz, .055, .040))
        if koenig:
            gl = glyphen(zz * 9.2 - .55, 1 - (l - .085) / .215, ZK) * (zz > .06) * (zz < .92); r = np.maximum(rand, linie(l, .325, .016)); i, d, ho, cx = federn(zz * 8.5, (l - .34) / .55 * 4.0); fe = maske(l, .335, .35); return np.maximum(r, gl), i, d, ho, cx, fe
        st = np.abs(np.cos(l * np.pi * 7.5)); return rand, 0 * x, 1 + 0 * x, st, 0 * x, 0 * x
    def deckelfarbe(P, C, N, g):
        m, i, d, ho, cx, fe = dm(P); n = S3.nz(P / k, 5, 9, 3); p = P / k; C = misch(C, '#2f9ad8' if koenig else '#35b0d0', (.35 if koenig else .55) * maske(N[:, 1] + .4 * n, .5, 1.05))
        if koenig:
            t = np.stack([lin(LAPIS), lin(TUERKIS), lin('#1f49b8'), lin('#3a86e6'), lin(KARNEOL)])[(i % 5).astype(int)]; t = t * (.62 + .55 * ho)[:, None]; C = C * (1 - fe[:, None]) + t * fe[:, None]; C = misch(C, GOLD, fe * maske(d, .085, .045)); C = misch(C, CREME, .55 * fe * maske(np.abs(cx), .05, .02) * maske(ho, .2, .5)); C = misch(C, LAPISD, .55 * (1 - fe) * (1 - m))
        else: C = misch(C, LAPISD, .75 * maske(ho, .35, .05)); C = misch(C, TUERKIS, .5 * maske(p[:, 2], -.45, -.8))
        return misch(C, GOLD, m) * (1 + .12 * n)[:, None]
    def deckelfein(P, g):
        m, i, d, ho, cx, fe = dm(P); n = S3.nz(P / k, 18, 3, 3); return k * (.0075 * m + (.0075 * ho * fe if koenig else .010 * ho * (1 - m)) + .0012 * n), (1 + .08 * n)[:, None]
    for s, L in LR:
        d = w.g('deckel' + L, 'chitin', anteil=.52 if koenig else .55, k=.01 * k, vox=.0125 * k); B = f'Shell{L}'; d.ei(B, v(0, .80, -.135), tuple(v(.565, .385, .70)), LAPIS if koenig else '#2c58b8'); d.ei(B, v(0, .775, -.135), tuple(v(.515, .345, .645)), D, None, .01 * k, 1); d.quader(B, v(-s * 1.0, .8, 0), tuple(v(.994, 2, 2)), .002 * k, GOLD, None, .008 * k, 1); d.quader(B, v(0, -.34, 0), tuple(v(2, 1, 2)), .002 * k, GOLD, None, .02 * k, 1); d.malen.append(deckelfarbe); d.fein = deckelfein
        # Hautflügel unter der Decke
        W_ = f'Wing{L}'; w.knochen(f'Schwinge{L}', W_, v(s * .20, .90, -.25))
        def fl(a, b, s=s): W = .06 + .36 * np.sin(np.pi * np.clip(a, 0, 1) ** .8) ** .7 * (1 - .25 * a); return np.stack([k * s * (.045 + b * W), k * (.905 - .10 * b ** 2 - .05 * a + .010 * np.sin(b * 9 + a * 4)), k * (.30 - 1.02 * a)], -1)
        m = flaeche(fl, 9 / S.q, 5 / S.q, 'weiss', '#8af0e0', dick=.010 * k)
        def flf(P, N, C, s=s): x, y, z = (P / k).T; a = (.30 - z) / 1.02; b = np.abs(x); q = np.minimum(np.abs(np.sin((b - .045) * 26 * (1 + .6 * a) + 1.2 * a)), 1); C = misch(C * 0 + lin('#4fd8cc'), '#c8fff4', .5 * maske(a, .2, 1)); C = misch(C, GOLD, maske(q, .20, .09)); return misch(C, '#1d8a90', .6 * linie((a * 9) % 1, .5, .07) * maske(b, .1, .16))
        w.teil(m, lambda P, W_=W_, L=L: (lambda t: {W_: 1 - t, f'Schwinge{L}': t})(maske(-P[:, 2] / k, .15, .40)), mal=flf, glut=lambda P, N, C: C * [.10, .42, .38])
        # Beine
        for j, z in enumerate((.40, .0, -.40)):
            dz = (1 - j) * .15; a, b = v(s * .40, .56, z), v(s * .80, .80, z + dz); e = v(s * .95, .004, z + 1.6 * dz); A, Kn = f'Leg{L}{j}', f'Knie{L}{j}'; w.P[A] = a; w.knochen(Kn, A, b); beinchen(w, A, Kn, tuple(e), None, (0, 1, 0)); g.ei('Body', a, tuple(v(.095, .085, .095)), D, k=.03 * k); m1 = a * .45 + b * .55 + v(0, .035, 0); r = k * (1.0 if koenig else 1.05)
            g.kette(A, [(*a, .062 * r), (*m1, .074 * r), (*(a * .06 + b * .94), .044 * r)], [T, T], sy=.82, k=.02 * k); g.ei(Kn, b, .052 * r, H, k=.012 * k); t1 = b * .42 + e * .58; g.kette(Kn, [(*b, .040 * r), (*(b * .72 + e * .28), .058 * r), (*t1, .038 * r)], H, sy=.8, k=.012 * k)
            for q in range(3): u0 = .58 + .12 * q; p0, p1 = b * (1 - u0) + e * u0, b * (.90 - u0) + e * (u0 + .10); g.kette(Kn, [(*p0, .022 * r), (*p1, .034 * r)], D, k=.006 * k)
            ax = norm(b - e); aus = norm(V3(s * 1.0, .2, dz * 2))
            w.teil(reif(b * .55 + e * .45, ax, .050 * r, .030 * r, .014 * r, GOLD, 9 if not koenig else 14), Kn); w.teil(dorn(b, b + aus * .085 * r + v(0, .075, 0), .030 * r, GOLDD, GOLDH, (0, .1, 0), 6, 3, 'metall'), Kn)
            for q in ((.18, .30, .44) if koenig else (.25,)): p0 = b * (1 - q) + e * q + aus * .035 * r; w.teil(dorn(p0, p0 + aus * .075 * r + v(0, -.030, 0), .017 * r, '#1a1c38', GOLDH, (0, .08, 0), 5, 3), Kn)
            for q in (-1, 1): w.teil(dorn(e + v(0, .030, 0), e + v(s * .055, .0, q * .050), .020 * r, '#1a1c38', GOLD, (0, .16, 0), 5, 3, 'metall'), Kn)
    return g


@wesen('ScarabKing', 'Kheret, der Skarabäuskönig', 'Boss')
def koenig():
    w = Wesen('ScarabKing', 'Kheret, der Skarabäuskönig', f'{ALT}/ScarabKing.json', 4.5, (23500, 7800), 2048, 2, .012); k = 2.6; v = lambda x, y, z: V3(x, y, z) * k; K_ = lambda L: [tuple(k * q for q in p) for p in L]
    for s, L in LR: gelenk(w, f'Ellb{L}', f'Claw{L}', f'Pincer{L}', v(s * .70, .80, 1.24)); w.P[f'Claw{L}'] = v(s * .36, .66, .84); w.P[f'Pincer{L}'] = v(s * .78, .60, 1.60); w.knochen(f'Daumen{L}', f'Pincer{L}', v(s * .69, .60, 1.80))
    w.knochen('Strahlen', 'Sun', w.P['Sun']); w.knochen('Kranz', 'Sun', w.P['Sun']); g = kaefer(w, k, True); T, D, H = '#2f3468', '#171a3e', '#4e5ca4'
    a_ = w.g('scheren', 'chitin', anteil=.62, k=.02 * k)
    for s, L in LR:
        C_, E, P_, D_ = f'Claw{L}', f'Ellb{L}', f'Pincer{L}', f'Daumen{L}'; c, e, p = w.P[C_], w.P[E], w.P[P_]
        a_.ei(C_, c, tuple(v(.11, .10, .11)), D); a_.kette(C_, [(*c, .088 * k), (*(c * .5 + e * .5 + v(0, .02, 0)), .108 * k), (*e, .080 * k)], T, sy=.85); a_.ei(E, e, .088 * k, H); a_.kette(E, [(*e, .078 * k), (*(e * .45 + p * .55), .100 * k), (*p, .070 * k)], T, sy=.85); a_.ei(P_, p, .078 * k, H)
        a_.ei(P_, v(s * .80, .60, 1.78), tuple(v(.165, .115, .215)), T, (0, s * 6, 0), .04 * k); a_.ei(P_, v(s * .83, .685, 1.75), tuple(v(.10, .05, .15)), LAPIS, (0, s * 6, 0), .015 * k)
        a_.kette(P_, K_([(s * .87, .60, 1.90, .092), (s * .965, .605, 2.03, .074), (s * .945, .605, 2.17, .046), (s * .845, .60, 2.262, .008)]), [T, GOLD, GOLD], sy=.75, k=.02 * k)
        a_.kette(D_, K_([(s * .69, .60, 1.80, .074), (s * .605, .60, 1.95, .064), (s * .615, .60, 2.09, .042), (s * .715, .60, 2.205, .007)]), [T, GOLD, GOLD], sy=.75, k=.015 * k)
        for q, (x0, z0) in enumerate(((.915, 1.985), (.905, 2.07), (.885, 2.15))): w.teil(dorn(v(s * x0, .605, z0), v(s * (x0 - .075), .60, z0 + .012), .024 * k, GOLDD, GOLDH, n=6, seg=2, stoff='metall'), P_)
        for q, (x0, z0) in enumerate(((.645, 1.93), (.645, 2.01), (.655, 2.09))): w.teil(dorn(v(s * x0, .605, z0), v(s * (x0 + .062), .60, z0 + .014), .021 * k, GOLDD, GOLDH, n=6, seg=2, stoff='metall'), D_)
        # Panzerplatten und Schmuck an den Armen
        for q, (kn, p0, p1) in enumerate(((C_, c, e), (E, e, p))):
            ax = norm(p1 - p0); mi = p0 * .48 + p1 * .52; w.teil(reif(p0 * .78 + p1 * .22, ax, .098 * k, .038 * k, .020 * k, GOLD, 18), kn); w.teil(reif(p0 * .20 + p1 * .80, ax, .092 * k, .038 * k, .020 * k, GOLD, 18), kn)
            for t in (.32, .50, .68): m = p0 * (1 - t) + p1 * t + v(0, .088, 0); w.teil(dorn(m, m + v(s * .03, .115 - .05 * abs(t - .5), -.03), .036 * k, GOLDD, GOLDH, (0, 0, -.1), 7, 4, 'metall'), kn)
        m0, m1 = stein(v(s * .845, .738, 1.76), (s * .15, 1, .05), (0, 0, 1), .052 * k, .085 * k, .030 * k, KARNEOL, GOLD, .32); w.teil(m0, P_, glut='#a02410'); w.teil(m1, P_)
    def armfarbe(P, C, N, g): x, y, z = (P / k).T; n = S3.nz(P / k, 7, 9, 3); C = misch(C, '#4a78c8', .35 * maske(N[:, 1] + .3 * n, .4, 1)); C = misch(C, '#38b8a8', .25 * maske(n, .1, .7)); return misch(C, GOLDH, .5 * maske(z, 2.12, 2.24))
    a_.malen.append(armfarbe)
    # Goldene Bauchrüstung, Halskragen, Edelsteine
    for i, x in enumerate((-.32, -.17, 0, .17, .32)): z0 = .50 + .315 * np.sqrt(1 - (x / .56) ** 2) * .92; m0, m1 = stein(v(x, .83 - .25 * x * x, z0 + .012), (x * 1.6, .55, 1), (0, 1, -.4), .034 * k, .050 * k, .024 * k, (KARNEOL, TUERKIS, SONNE, TUERKIS, KARNEOL)[i], GOLD, .34); w.teil(m0, 'Body', glut=('#8a2410', '#1c8a7c', '#c07414', '#1c8a7c', '#8a2410')[i]); w.teil(m1, 'Body')
    m0, m1 = stein(v(0, 1.108, .47), (0, 1, .12), (0, 0, 1), .072 * k, .085 * k, .040 * k, SONNE, GOLD, .34); w.teil(m0, 'Body', glut='#ff9a20'); w.teil(m1, 'Body')
    # Krone: goldener Reif, Uräus, geschwungene Hörner, dazwischen die Sonnenscheibe
    c = v(0, .845, .885); w.teil(richten(dreh([(.165 * k, -.02 * k), (.195 * k, -.01 * k), (.185 * k, .03 * k), (.200 * k, .055 * k), (.185 * k, .080 * k), (.205 * k, .115 * k), (.185 * k, .125 * k), (.155 * k, .10 * k), (.150 * k, -.02 * k)][::-1], 30 / S.q, 'metall', GOLD, hart=40).s_(1, 1, .82), c, (0, 1, .12)), 'Crown')
    for i in range(12): a = TAU * i / 12; w.teil(kugelteil(c + v(np.sin(a) * .192, .046 - .02 * np.cos(a), np.cos(a) * .158), .017 * k, (LAPIS, KARNEOL, TUERKIS)[i % 3], 8, 'email'), 'Crown')
    for i in range(7): a = np.radians(-75 + 25 * i); p = c + v(np.sin(a) * .19, .10 - .02 * np.cos(a), np.cos(a) * .155); w.teil(blatt3(p, V3(np.sin(a) * .35, 1, np.cos(a) * .35), V3(np.sin(a), .1, np.cos(a)), .115 * k, .055 * k, LAPIS if i % 2 else KARNEOL, GOLDH, 'oval', 4, .2, -.1, .06, 'email'), 'Crown')
    u = WU.uraeus(.27 * k); w.teil(u.t(*(c + v(0, .07, .155))), 'Crown', rund=False)
    for s, L in LR:
        H_ = spline(K_([(s * .13, .93, .90), (s * .33, 1.12, .915), (s * .485, 1.42, .93), (s * .475, 1.74, .94), (s * .385, 2.02, .95)]), 5); w.teil(rohr(H_, lambda t: k * (.062 * (1 - t) ** .7 + .010), 14 / S.q, 'metall', GOLD), 'Crown')
        for q in (3, 6, 9, 12): t = norm(H_[min(q + 1, len(H_) - 1)] - H_[q - 1]); w.teil(reif(H_[q], t, k * (.062 * (1 - q / 20) ** .7 + .008), .024 * k, .010 * k, (LAPIS, TUERKIS)[(q // 3) % 2], 12, stoff='email'), 'Crown')
        w.teil(rohr(spline(K_([(s * .45, 1.30, .95), (s * .40, 1.42, 1.02), (s * .415, 1.52, 1.06)]), 3), .006 * k, 5, 'metall', GOLD), 'Crown')
    so = V3(*w.P['Sun']); w.teil(scheibe(so, (0, 0, 1), .285 * k, .105 * k, SONNE, 'weiss', 40), 'Sun', glut='#ffa024'); w.teil(ringteil(so, (0, 0, 1), .305 * k, .036 * k, GOLD, 44), 'Sun')
    for z in (1, -1):
        m = WU.zeichen('skarab', .34 * k, .022 * k, GOLD, mitte=True); m = m if z > 0 else m.r(0, 180, 0); w.teil(m.t(*(so + V3(0, 0, z * .098 * k))), 'Sun', rund=False)
        for i in range(12): a = TAU * i / 12; w.teil(kugelteil(so + v(np.cos(a) * .305, np.sin(a) * .305, z * .036), .014 * k, KARNEOL if i % 2 else TUERKIS, 7, 'email'), 'Sun')
    for i in range(16):
        a = TAU * i / 16; d = V3(np.cos(a), np.sin(a), 0); l = .54 if i % 2 == 0 else .455; q = V3(-d[1], d[0], 0); b_ = (.042 if i % 2 == 0 else .030) * k; m = platte(np.array([(-b_, 0), (b_, 0), (b_ * .55, (l - .35) * k * .55), (0, (l - .35) * k), (-b_ * .55, (l - .35) * k * .55)]), .034 * k, .008 * k, 'metall', GOLDH if i % 2 == 0 else GOLD); w.teil(m.mat(np.stack([q, d, np.cross(q, d)], 1)).t(*(so + d * .345 * k)), 'Strahlen', glut='#5a3206')
    w.teil(ringteil(so, (0, 0, 1), .405 * k, .012 * k, GOLDH, 44), 'Kranz')
    for i in range(6): a = TAU * i / 6 + .26; d = V3(np.cos(a), np.sin(a), 0); m0, m1 = stein(so + d * .405 * k, (0, 0, 1), d, .022 * k, .034 * k, .022 * k, MAG, GOLD, .3); w.teil(m0, 'Kranz', glut='#40e0cc'); w.teil(m1, 'Kranz'); m0, m1 = stein(so + d * .405 * k, (0, 0, -1), d, .022 * k, .034 * k, .022 * k, MAG); w.teil(m0, 'Kranz', glut='#40e0cc')
    w.fokus(tuple(v(0, .74, 1.0)), .32 * k, 1.35); koenig_bewegung(w, k); return w


@wesen('SwarmScarab', 'Schwarmkäfer')
def schwarmkaefer():
    w = Wesen('SwarmScarab', 'Schwarmkäfer', f'{ALT}/SwarmScarab.json', .56, (7600, 1900), 1024, 3, .012); kaefer(w, .32, False); kaefer_bewegung(w, .32); w.fokus((0, .24, .32), .11, 1.4); return w


# ------------------------------------------------------------------ Sandgolem
ZG1, ZG2, ZG3 = ('falke', 'sonne', 'wasser3', 'ankh', 'schilf2', 'djed', 'kobra', 'auge', 'was', 'ibis'), ('ankh', 'djed', 'skarab', 'was', 'feder', 'sonne', 'schilf2', 'kueken'), ('auge', 'falke', 'ankh', 'kobra')
def golemzeichen(P):
    x, y, z = P.T; q = np.abs(x); m = np.zeros(len(P)); a = np.arctan2(z, (q - 1.04) * 1.05); s = (q > .72) & (y > 2.88) & (y < 3.26); m = np.where(s, glyphen(-a / TAU * 9 + .25, (y - 2.93) / .27, ZG1), m)
    a = np.arctan2(z, x); m = np.where((y > 1.74) & (y < 2.00) & (q < .72), glyphen(-a / TAU * 14 + .5, (y - 1.76) / .21, ZG1), m)
    s = (np.abs(q - .52) < .115) & (y > 2.42) & (y < 3.02) & (z > .2); t = (3.03 - y) / .205; i = np.floor(t); m = np.where(s, glyphen(i + np.where(x > 0, 0, 4) + .5 + (q - .52) / .23 * np.sign(x), 1 - (t - i), ZG2), m)
    s = (np.abs(q - .43) < .13) & (y > .44) & (y < .90) & (z > .12); t = (.90 - y) / .23; i = np.floor(t); m = np.where(s, glyphen(i + np.where(x > 0, 0, 2) + .5 + (q - .43) / .26 * np.sign(x), 1 - (t - i), ZG3), m)
    a = np.arctan2(z - .06, (q - 1.09)); m = np.where((q > .72) & (y > 1.94) & (y < 2.17), glyphen(-a / TAU * 8 + .3, (y - 1.96) / .19, ZG1), m); return m


@wesen('SandGolem', 'Sandgolem', 'Mini-Boss')
def golem():
    w = Wesen('SandGolem', 'Sandgolem', f'{ALT}/SandGolem.json', 3.2, (24000, 6400), 2048, 2, .010); SA, SB, SC, DK = '#dca765', '#edc283', '#bd8248', '#7c4c2a'; P = w.P; r = np.random.default_rng(7)
    for s, L in LR: P['Arm' + L] = V3(s * .86, 3.02, 0); P['Fore' + L] = V3(s * 1.07, 2.30, .05); P['Leg' + L] = V3(s * .38, 1.78, 0); P['Shin' + L] = V3(s * .43, 1.02, .07); w.knochen('Foot' + L, 'Shin' + L, (s * .45, .30, .02)); w.knochen('Hand' + L, 'Fore' + L, (s * 1.11, 1.66, .09)); w.knochen('Finger' + L, 'Hand' + L, (s * 1.12, 1.34, .36)); beinchen(w, 'Leg' + L, 'Shin' + L, 'Foot' + L)
    P['Head'] = V3(0, 3.14, .12); w.knochen('Ring', 'Core', P['Core']); w.knochen('Schurz', 'Hips', (0, 1.78, .43), (60, 6, 1.2)); w.spitze = {'Schurz': V3(0, -.6, 0)}
    flug = [(-.62, 3.70, -.42, .115), (.70, 3.74, -.36, .095), (-1.18, 3.72, .06, .080), (1.20, 3.70, -.10, .100), (.05, 3.64, -.62, .085)]
    for i, (x, y, z, q) in enumerate(flug): w.knochen(f'Stein{i}', 'Chest', (x, y, z))
    g = w.g('stein', 'stein', k=.030, saum=.10); j = lambda a=3.0: tuple(r.uniform(-a, a, 3)); F = lambda: (SA, SB, SC, SA)[r.integers(0, 4)]
    def B(kn, p, h, d=(0, 0, 0), c=None, f=.045, k=.022): e = j(); g.quader(kn, p, h, f, c or F(), (d[0] + e[0], d[1] + e[1], d[2] + e[2]), k)
    # Kern aus dunklem, feuchtem Sand; Quader liegen darauf wie Mauerwerk
    g.kette(['Hips', 'Chest', 'Chest'], [(0, 1.80, 0, .40), (0, 2.18, 0, .40), (0, 2.62, 0, .56), (0, 2.98, 0, .50)], DK, sx=1.12, sy=.84, k=.10); g.kette(['Chest', 'Head'], [(0, 3.02, .05, .30), (0, 3.22, .12, .24)], DK)
    for y0, n_, rx, rz, h, kn in ((2.08, 9, .46, .36, .105, 'Hips'), (2.30, 9, .52, .40, .105, 'Chest')):
        for i in range(n_): a = TAU * (i + .5 * (y0 > 2.2)) / n_; B(kn, (np.sin(a) * rx, y0, np.cos(a) * rz), (.175, h, .115), (0, np.degrees(a), 0))
    for s, L in LR:
        B('Chest', (s * .47, 2.76, .36), (.30, .33, .24), (-7, s * 16, 0), SB); B('Chest', (s * .46, 2.78, -.34), (.36, .36, .24), (6, -s * 12, 0), SA); B('Chest', (s * .72, 2.62, .02), (.17, .28, .32), (0, 0, s * 8)); B('Chest', (s * .24, 3.10, .26), (.22, .10, .22), (-16, s * 10, -s * 10), SB); B('Chest', (s * .30, 3.12, -.24), (.30, .15, .24), (14, 0, -s * 8)); B('Chest', (s * .20, 2.42, .47), (.17, .10, .10), (6, s * 14, 0)); B('Chest', (s * .28, 2.44, -.44), (.26, .14, .13))
        A_, E, Hd, Fi, L1, L2, Ft = f'Arm{L}', f'Fore{L}', f'Hand{L}', f'Finger{L}', f'Leg{L}', f'Shin{L}', f'Foot{L}'
        # Schulter wie ein kleiner Tempel mit Hohlkehle
        g.quader(A_, (s * 1.04, 3.08, 0), (.335, .235, .365), .03, SB, (0, 0, -s * 3), .02); g.kette(A_, [(s * .70, 3.335, .33, .05), (s * 1.37, 3.30, .33, .05)], SC, k=.02); g.kette(A_, [(s * .70, 3.335, -.33, .05), (s * 1.37, 3.30, -.33, .05)], SC, k=.02); g.kette(A_, [(s * 1.345, 3.30, .33, .05), (s * 1.345, 3.30, -.33, .05)], SC, k=.02); g.quader(A_, (s * 1.035, 3.40, 0), (.395, .052, .425), .02, SB, (0, 0, -s * 3), .03); B(A_, (s * 1.02, 3.49, -.02), (.26, .05, .28), (0, 8, -s * 3), SC, .02)
        g.kette([A_, E], [(s * 1.02, 2.96, 0, .20), (*P[E], .19), (s * 1.10, 1.70, .09, .17)], DK, k=.04); B(A_, (s * 1.05, 2.66, .02), (.245, .175, .255), (0, 0, s * 4), SA); B(A_, (s * 1.20, 2.44, .03), (.10, .10, .17), (0, 0, s * 10)); B(E, (s * 1.08, 2.26, .05), (.215, .11, .22), (0, s * 10, 0), SC)
        g.quader(E, (s * 1.095, 1.98, .065), (.285, .205, .285), .05, SB, (0, 0, 0), .02); B(E, (s * 1.105, 1.74, .08), (.235, .075, .235), (0, 12, 0), SC); B(E, (s * 1.33, 2.02, .06), (.07, .16, .16), (0, 0, s * 4), SA)
        B(Hd, (s * 1.12, 1.50, .13), (.265, .17, .255), (0, 0, 0), SA)   # Faust
        for i, z in enumerate((-.10, .06, .22)): B(Hd, (s * 1.27, 1.33, z + .02), (.105, .12, .073), (0, 0, s * 12)); B(Fi if i == 2 else Hd, (s * 1.10, 1.20, z + .03), (.12, .085, .070), (0, 0, s * 5), SC)
        B(Fi, (s * .93, 1.38, .32), (.085, .15, .085), (-24, 0, s * 10), SC); B(Hd, (s * .92, 1.44, .06), (.07, .12, .18))
        B(L1, (s * .40, 1.52, .0), (.245, .20, .265), (0, 0, s * 3), SA); g.kette([L1, L2], [(s * .36, 1.78, 0, .23), (*P[L2], .18), (s * .45, .30, .02, .19)], DK, k=.04); B(L1, (s * .42, 1.24, .02), (.195, .10, .215), (0, 10, 0), SC); g.quader(L2, (s * .43, 1.03, .20), (.155, .135, .11), .05, SB, (-8, 0, 0), .02)
        g.quader(L2, (s * .435, .67, .05), (.235, .235, .235), .04, SB, (0, s * 4, 0), .02); B(L2, (s * .44, .41, .04), (.265, .055, .265), (0, 0, 0), SC, .02); B(L2, (s * .62, .72, -.02), (.08, .15, .15), (0, 0, s * 4))
        B(Ft, (s * .455, .225, .0), (.255, .135, .28), (0, 0, 0), SA); [B(Ft, (s * (.455 + dx), .115, .36 + dl), (.080, .098, .15), (0, s * dx * 60, 0), SC if i % 2 else SB, .035) for i, (dx, dl) in enumerate(((-.17, .03), (.005, .07), (.175, .02)))]; g.quader(Ft, (s * .455, .055, .10), (.30, .050, .37), .02, SC, (0, 0, 0), .02)
    g.ei('Chest', (0, 2.62, .72), (.245, .245, .30), DK, None, .03, 1); g.quader('Hips', (0, 1.87, 0), (.60, .145, .42), .04, SB, (0, 0, 0), .02)
    for i, (x, y, z, q) in enumerate(flug): B(f'Stein{i}', (x, y, z), (q, q * .8, q * .9), tuple(r.uniform(-40, 40, 3)), None, q * .25)
    # Quader im Rücken: abgebrochene Säule und Mauerkrone
    for i, (x, y, z, h) in enumerate(((-.30, 3.28, -.34, .13), (.02, 3.34, -.38, .17), (.34, 3.26, -.34, .11))): B('Chest', (x, y, z), (.14, h, .14), (6, r.uniform(-20, 20), 0))
    def stfein(P, g):
        n = S3.nz(P, 2.2, 3, 4); s_ = S3.nz(P * [.7, 7.5, .7], 1.0, 11, 3); z = S3.zellen(P + .05 * np.stack([n, n, n], 1), 3.1, 9); ri = np.clip(1 - (z[:, 1] - z[:, 0]) * 11, 0, 1); f = S3.nz(P, 14, 5, 2); po = np.clip(1 - S3.zellen(P, 13, 21)[:, 0] * 3.2, 0, 1); m = golemzeichen(P); return .013 * n + .011 * s_ - .020 * ri * maske(n, -.3, .2) + .0035 * f - .010 * po - .024 * m, (1 + .15 * s_ + .10 * f - .34 * ri * maske(n, -.3, .2) - .22 * po - .30 * m)[:, None]
    g.fein = stfein
    def stfarbe(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 1.8, 9, 3); C = misch(C, '#fbe0a6', .62 * maske(N[:, 1] + .35 * n, .55, .95)); C = misch(C, '#a4602e', .50 * maske(y + .15 * n, .62, .02)); C = misch(C, '#8a5230', .45 * maske(-N[:, 1] + .3 * n, .5, 1.0)); C = misch(C, '#c46a3c', .30 * maske(n, .25, .8)); return misch(C, '#2fd6c4', .92 * golemzeichen(P))
    g.malen.append(stfarbe)
    def stglut(P, C, N, g):
        m = golemzeichen(P); d = np.linalg.norm(P - [0, 2.62, .55], axis=1); z = S3.zellen(P + .05 * np.repeat(S3.nz(P, 2.2, 3, 4)[:, None], 3, 1), 3.1, 9); ri = np.clip(1 - (z[:, 1] - z[:, 0]) * 9, 0, 1); hd = maske(d, .78, .28); return lin('#24c8b6') * (.62 * m)[:, None] + lin('#ff8a18') * np.clip(ri * hd * 1.1 + .55 * maske(d, .36, .24), 0, 1)[:, None]
    g.glut = stglut
    # Kopf: Pharaonengesicht aus Stein mit Nemes-Tuch
    SR = lambda q: (lambda z: np.clip(1 - (z[:, 1] - z[:, 0]) * 12, 0, 1))(S3.zellen(q + .03 * np.repeat(S3.nz(q, 9, 3, 2)[:, None], 3, 1), 5.2, 5)) * maske(S3.nz(q, 4, 9, 2), .0, .25)
    def sandstein(q, C, N):
        x, y, z = q.T; a = np.abs(x); n = S3.nz(q, 8, 9, 4); C = C * (1 + .16 * n + .05 * S3.nz(q * [1, 6, 1], 7, 3, 2))[:, None]; C = misch(C, '#a4602e', .40 * maske(n, .15, .6)); po = np.clip(1 - S3.zellen(q, 34, 21)[:, 0] * 3.0, 0, 1); C = misch(C, '#8a5230', .5 * po); d = np.hypot((a - .094) / 1.32, y - .004 - .10 * np.clip(a - .12, 0, 1)); C = misch(C, '#16204a', .92 * maske(d + .010 * n, .070, .058) * maske(z, .06, .11)); C = misch(C, '#16204a', .92 * maske(np.abs(y + .004 + .12 * (a - .16)), .012, .007) * maske(a, .150, .158) * maske(a, .235, .225) * maske(z, -.02, .02)); return misch(C, '#5a2c12', .85 * SR(q))
    w.rumpf = 'Chest'; ge = mimik.kopf(w, SB, 1.04, mitte=tuple((V3(0, 3.440, .250) - P['Head']) / 1.04), breit=.98, kinn=1.12, nase='kraft', nr=1.05, ohr=0, iris='#ffb020', auge=1.04, mund=-.012, mb=1.05, voll=1.0, braue=LAPIS, bd=1.7, bw=-14, bh=-.002, braustoff='metall', wange='#c07038', wk=.30, lippe='#a8683a', schatten='#7a4020', lidc='#b8793f', offen=.74, hals=0, leucht=1.9, muster=sandstein, aug=dict(weiss='#4a2008', pup=.18, rand='#1a0a04')); ge.fest = 6200; ge.glut = lambda P, C, N, g: lin('#ff8a18') * (.75 * SR((P - w.C0) / w.kk))[:, None]
    h = w.g('kinnbart', 'stein', anteil=.12, amp=.35, k=.03, vox=.018); h.kette('Kiefer', [(0, 3.205, .395, .052), (0, 3.125, .455, .060), (0, 2.96, .515, .058), (0, 2.845, .570, .050)], GOLD, k=.012); h.wfn = mimik.kinn(w, ge)[1]
    def gsfein(P, g): x, y, z = P.T; n = S3.nz(P, 5, 3, 3); b = maske(y, 3.19, 3.17) * maske(z, .36, .40); po = np.clip(1 - S3.zellen(P, 17, 21)[:, 0] * 3.2, 0, 1) * (1 - b); return .0045 * n - .007 * po + .011 * b * np.sin((y - z * .4) * 110), (1 + .10 * n - .2 * po)[:, None]
    h.fein = gsfein
    def gsfarbe(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 4, 9, 3); d = np.sqrt(((q - .118) / .098) ** 2 + ((y - 3.415) / .046) ** 2); C = misch(C, '#16204a', maske(d + .05 * n, 1.25, 1.05) * maske(z, .34, .40)); C = misch(C, '#16204a', maske(np.abs(y - 3.405 + .10 * (q - .2)), .016, .009) * maske(q, .19, .21) * maske(q, .30, .27) * maske(z, .2, .3)); C = misch(C, '#a4602e', .4 * maske(n, .2, .8)); b = maske(y, 3.19, 3.17) * maske(z, .36, .40); return misch(C, LAPIS, .9 * b * maske(np.sin((y - z * .4) * 110), .1, -.3))
    h.malen.append(gsfarbe)
    t = w.g('tuch', 'glatt', anteil=.26, k=.05, vox=.020); t.kopfstueck = (3600, 950); t.ei('Head', (0, 3.545, .12), (.345, .335, .335), LAPIS); t.ei('Head', (0, 3.36, -.02), (.40, .33, .25), LAPIS)
    for s in (1, -1): t.kette('Head', [(s * .285, 3.52, .12, .120), (s * .415, 3.28, .13, .135), (s * .335, 3.03, .36, .115), (s * .315, 2.90, .47, .075)], LAPIS, sy=.55, seite=(1, 0, s * .4), k=.06)
    t.ei('Head', (0, 3.40, .46), (.245, .262, .30), LAPIS, None, .02, 1); t.quader('Head', (0, 3.02, .40), (.20, .24, .4), .02, LAPIS, None, .02, 1); w.haut = 'stein'
    def tstr(P): x, y, z = P.T; q = np.abs(x); o = maske(y, 3.42, 3.36); w1 = np.arctan2(y - 3.30, q + .02) * 9.5; w2 = (y - .25 * z) * 38 / 1.55; return np.sin(np.where(o > .5, w2 * 1.55, np.hypot(z - .05, y - 3.35) * 40 + w1 * 0))
    t.fein = lambda P, g: (.010 * np.clip(tstr(P) * 1.6, -1, 1) + .003 * S3.nz(P, 9, 3, 2), (1 + .10 * S3.nz(P, 6, 3, 3))[:, None])
    t.malen.append(lambda P, C, N, g: misch(misch(C, GOLD, maske(tstr(P), -.05, .20)), '#6a4a30', .35 * maske(S3.nz(P, 3, 8, 3), .2, .7)))
    w.teil(richten(dreh([(.325, -.035), (.352, -.03), (.356, 0), (.352, .03), (.325, .035)][::-1], 34 / S.q, 'metall', GOLD, hart=40).s_(1, 1, 1.02), (0, 3.605, .125), (0, 1, -.22)), 'Head'); w.teil(WU.uraeus(.30).t(0, 3.60, .475), 'Head', rund=False)
    # Sonnenkern in goldener Fassung, umlaufender Strahlenring
    c = V3(0, 2.62, .60); w.teil(kugelteil(c + V3(0, 0, .02), .165, '#ffcf5a', 22), 'Core', glut='#ffae30'); w.teil(ringteil(c + V3(0, 0, .10), (0, 0, 1), .262, .038, GOLD, 36), 'Chest'); w.teil(ringteil(c + V3(0, 0, .13), (0, 0, 1), .205, .014, GOLDH, 30), 'Ring')
    for i in range(12): a = TAU * i / 12; d = V3(np.cos(a), np.sin(a), 0); w.teil(dorn(c + d * .200 + V3(0, 0, .13), c + d * .115 + V3(0, 0, .17), .022, GOLD, GOLDH, n=5, seg=2, stoff='metall'), 'Ring'); w.teil(kugelteil(c + d * .262 + V3(0, 0, .135), .017, (LAPIS, KARNEOL, TUERKIS)[i % 3], 7, 'email'), 'Chest')
    for i in range(8): a = TAU * i / 8 + .39; d = V3(np.cos(a), np.sin(a), 0); w.teil(dorn(c + d * .285 + V3(0, 0, .09), c + d * .385 + V3(0, 0, .06), .030, GOLD, GOLDH, n=5, seg=2, stoff='metall'), 'Chest')
    # Gürtel, Schurz, Armreife
    for y, d in ((2.005, .024), (1.735, .024)): w.teil(richten(quaderring(.625, .445, .040, d, GOLD), (0, y, 0), (0, 1, 0)), 'Hips')
    m = platte(np.array([(-.17, 0), (.17, 0), (.215, -.60), (0, -.72), (-.215, -.60)]), .045, .010, 'email', LAPIS); w.teil(m.t(0, 1.75, .475), 'Schurz'); [w.teil(quader(.36 + .02 * i, .030, .024, 'metall', .006, 1, GOLD).t(0, 1.67 - .040 * i, .528), 'Schurz') for i in range(3)]; w.teil(WU.zeichen('skarab', .30, .022, GOLDH, mitte=True).t(0, 1.33, .518), 'Schurz', rund=False); m0, m1 = stein((0, 1.87, .445), (0, 0, 1), (0, 1, 0), .085, .105, .045, KARNEOL, GOLD, .3); w.teil(m0, 'Hips', glut='#8a2410'); w.teil(m1, 'Hips')
    for s, L in LR:
        for y in (1.835, 2.165): w.teil(richten(quaderring(.302, .302, .040, .022, GOLD), (s * 1.095, y, .065), (0, 1, 0)), f'Fore{L}')
        w.teil(richten(quaderring(.250, .250, .045, .022, GOLD), (s * .435, .90, .05), (0, 1, 0)), f'Shin{L}')
    w.fokus((0, 3.40, .38), .34, 2.0); golem_bewegung(w); mimik.zahm(w, 'Kiefer', .7); return mimik.mimik(w, 62, 8)


def quaderring(a, b, h, d, c, f=.05):
    """Goldband um einen Quader: halbe Breite a, halbe Tiefe b, Höhe h, Dicke d."""
    def um(a, b, f): return np.array([(a - f, -b), (a, -b + f), (a, b - f), (a - f, b), (-a + f, b), (-a, b - f), (-a, -b + f), (-a + f, -b)], float)
    A, I = um(a + d, b + d, f), um(a - .07, b - .07, f); T = []
    L = [(I, h / 2), (A, h / 2 * .8), (A, -h / 2 * .8), (I, -h / 2)]
    for (p, y0), (q, y1) in zip(L[:-1], L[1:]):
        for i in range(8): j = (i + 1) % 8; a0, a1, b0, b1 = (p[i][0], y0, p[i][1]), (p[j][0], y0, p[j][1]), (q[i][0], y1, q[i][1]), (q[j][0], y1, q[j][1]); T += [(a0, a1, b1), (a0, b1, b0)]
    V = np.array(T, float).reshape(-1, 3); n = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); um_ = (n * (V[0::3] * [1, 0, 1] + [0, 0, 0]) + n * [0, 1, 0] * V[0::3] * 9).sum(1) < 0; F = np.arange(len(V)).reshape(-1, 3); F[um_] = F[um_][:, ::-1]; n[um_] *= -1; n = norm(n)
    return M(V, np.repeat(n, 3, 0), bau.uv('metall', V[:, 0] + V[:, 2], V[:, 1] + .02), np.tile(lin(c), (len(V), 1)), np.zeros(len(V)), F)


# ------------------------------------------------------------------ Tuch, Bänder, Kragen
def streifen(P, breite, seite, c='#e6d8b4', c1=None, n=7, spitz=.35, stoff='samt', dick=.006):
    """Loses Band entlang einer Linie."""
    A_ = spline(P, 4); A_ = np.asarray(A_); L = len(A_) - 1; s = norm(V3(*seite))
    def fn(u, v): x = u * L; i = np.clip(np.floor(x).astype(int), 0, L - 1); f = (x - i)[..., None]; p = A_[i] * (1 - f) + A_[i + 1] * f; b = breite * (1 - (1 - spitz) * u) * (1 + .12 * np.sin(u * 17)); return p + s * ((v - .5) * b)[..., None] + np.cross(s, [0, 1, 0]) * (np.sin(v * 3.1) * breite * .10)[..., None]
    return flaeche(fn, n / S.q, 2 / S.q, stoff, c, dick=dick, col=(lambda u, v: (lambda t: lin(c1) / lin(c) * t[..., None] + 1 - t[..., None])(u ** 1.6)) if c1 else None)
def kragen(w, kn, p, r0, r1, fall, sz, ringe, n=30, neig=0.0, perlen=True, auf=None, luft=.010):
    """Breiter Halskragen aus farbigen Perlenringen (Usech)."""
    k = len(ringe); pr = [(r0, .004)] + [(r0 + (r1 - r0) * t, -fall * t ** 1.5 + .010 * r1 / .3) for t in np.linspace(.08, 1, 6)] + [(r1, -fall - .016)]; m = richten(dreh(pr[::-1], n / S.q, 'metall', '#ffffff', hart=60).s_(1, 1, sz), p, (0, 1, neig))
    def mal(P, N, C):
        d = (P - V3(*p)); r = np.hypot(d[:, 0], d[:, 2] / sz); t = np.clip((r - r0) / (r1 - r0), 0, .999) * k; i = t.astype(int); f = t - i; a = np.arctan2(d[:, 0], d[:, 2] / sz); T_ = np.stack([lin(c) for c in ringe])[i]; pe = np.abs(np.sin(a * (16 + 5 * i))); T_ = T_ * (.62 + .5 * pe)[:, None]; return misch(T_, GOLD, np.maximum(maske(f, .20, .10), maske(f, .84, .93)))
    if auf is not None:   # legt sich auf Schultern und Brust: jeder Punkt sinkt, bis er aufliegt oder die Falltiefe erreicht ist
        p_ = V3(*p); auf.Qa = np.asarray(auf.Q, np.float32)
        def ort(a, t, h=luft):
            a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); R = r0 + (r1 - r0) * t; Q = np.stack([np.sin(a) * R, np.full_like(R, .16 * r1), np.cos(a) * R * sz], -1).reshape(-1, 3) + p_; tief = (p_[1] - fall * t ** 1.5 * (1 - .35 * np.abs(np.sin(a)) ** 3) + neig * -np.cos(a) * R).ravel()
            for _ in range(30): Q[:, 1] = np.maximum(Q[:, 1] - np.clip(auf.f(Q) - h, 0, .03) * .8, tief)
            return Q.reshape(a.shape + (3,))
        def fn(u, v): A = u * TAU + np.pi; X = ort(A, v); return X + V3(0, .006, 0) * np.sin(v * np.pi)[..., None]
        m = flaeche(fn, int(2.2 * n / S.q), 9, 'metall', '#ffffff', dick=.010)
    w.teil(m, kn, mal); w.teile[-1]['eigen'] = 380
    if perlen and auf is not None: reihe_perlen(w, kn, [ort(a, 1.0) + V3(np.sin(a) * .006, -.016, np.cos(a) * .006) for a in np.arange(22) * TAU / 22], .012 * r1 / .3, (GOLD, KARNEOL, GOLD, TUERKIS))
    elif perlen: reihe_perlen(w, kn, [V3(*p) + V3(np.sin(a) * r1 * 1.0, -fall - .018 + neig * -np.cos(a) * r1, np.cos(a) * r1 * sz) for a in np.arange(18) * TAU / 18], .013 * r1 / .3, (GOLD, KARNEOL, GOLD, TUERKIS))
def hand5(g, kn, h, s, r, c, vorn=(0, -1, .15), quer=None, l=.085, kn2=None, daumen=True, spitz=None):
    """Faustlose Hand: Handfläche und vier Finger mit Daumen."""
    v = norm(V3(*vorn)); q = norm(np.cross(v, [1, 0, 0])) if quer is None else norm(V3(*quer)); g.ei(kn, h, (r * .75, r * 1.05, r * 1.0), c, None, .012)
    for i, x in enumerate((-.75, -.25, .25, .75)): p = h + v * r * .8 + q * x * r; e = p + v * l * (1 - .18 * abs(x)); m = (p + e) / 2 + V3(-s * .006, 0, .006); g.kette([kn, kn2 or kn], [(*p, r * .30), (*m, r * .27), (*(e + V3(-s * .012, 0, .008)), r * (.20 if spitz is None else spitz))], c, k=.006)
    if daumen: g.kette(kn, [(*(h + q * r * .7), r * .32), (*(h + q * r * 1.35 + v * r * .7), r * .26), (*(h + q * r * 1.35 + v * r * 1.5), r * .20)], c, k=.008)


# ------------------------------------------------------------------ Mumienwache
@wesen('MummyGuard', 'Mumienwache')
def mumie():
    w = Wesen('MummyGuard', 'Mumienwache', f'{ALT}/MummyGuard.json', 1.75, (17500, 4600), 1024, 3, .016); L0, L1, L2, DU = '#e8d9b2', '#cdb888', '#a68a5c', '#5a3626'; P = w.P
    for s, L in LR:
        w.knochen('Foot' + L, 'Shin' + L, (s * .150, .095, .0)); w.knochen('Hand' + L, 'Fore' + L, (s * .408, .930, .045)); w.knochen('Finger' + L, 'Hand' + L, (s * .414, .845, .058)); beinchen(w, 'Leg' + L, 'Shin' + L, 'Foot' + L)
        w.knochen(f'Band{L}', 'Fore' + L, (s * .425, 1.03, -.01), (80, 5, 1.6)); w.knochen(f'Band{L}2', f'Band{L}', (s * .470, .90, -.05), (65, 4.5, 1.6))
    w.knochen('Zopf', 'Head', (-.09, 1.84, -.13), (80, 5, 1.6)); w.knochen('Zopf2', 'Zopf', (-.13, 1.66, -.21), (65, 4.5, 1.6)); w.knochen('Ruecken', 'Chest', (.10, 1.30, -.17), (80, 5, 1.6)); w.knochen('Ruecken2', 'Ruecken', (.14, 1.05, -.24), (65, 4.5, 1.6)); w.knochen('Schurz', 'Hips', (0, .93, .165), (90, 6, 1.4)); w.spitze = {'BandL2': V3(.02, -.16, -.03), 'BandR2': V3(-.02, -.16, -.03), 'Zopf2': V3(-.02, -.18, -.03), 'Ruecken2': V3(0, -.24, -.02), 'Schurz': V3(0, -.3, 0)}
    g = w.g('leinen', 'stoff', k=.035); g.kette(['Hips', 'Hips', 'Chest', 'Chest'], [(0, .945, .0, .150), (0, 1.08, .0, .128), (0, 1.22, .0, .140), (0, 1.38, .0, .175), (0, 1.49, -.005, .155)], L0, sx=1.12, sy=.80, k=.05); g.ei('Chest', (0, 1.505, -.01), (.285, .085, .125), L0, None, .05); g.kette(['Chest', 'Head'], [(0, 1.53, -.005, .072), (0, 1.62, .008, .062), (0, 1.68, .015, .062)], L1)
    for s, L in LR:
        A_, E, Hd, l1, l2, Ft = f'Arm{L}', f'Fore{L}', f'Hand{L}', f'Leg{L}', f'Shin{L}', f'Foot{L}'; h = P[Hd]
        g.ei(A_, (s * .325, 1.500, 0), (.088, .082, .088), L0, (0, 0, -s * 20), .03); g.kette([A_, E], [(s * .335, 1.48, 0, .076), (s * .368, 1.33, .008, .064), (*P[E], .054), (s * .400, 1.08, .032, .056), (*h, .040)], L0, k=.02); hand5(g, Hd, h - V3(0, .035, 0), s, .040, L2 if s > 0 else DU, (0, -1, .10), (0, .1, 1), .085, f'Finger{L}')
        g.kette([l1, l2], [(s * .116, .95, 0, .104), (s * .139, .74, .012, .089), (*P[l2], .072), (s * .150, .36, .012, .080), (s * .150, .13, .0, .054)], L0, k=.02); g.kette(Ft, [(s * .150, .095, -.02, .060), (s * .152, .060, .06, .054), (s * .154, .045, .150, .042)], L1, sy=.85, seite=(1, 0, 0), k=.02)
        for i in range(4): g.ei(Ft, (s * .154 + (i - 1.5) * .024, .030, .195 - .010 * abs(i - 1.2)), (.014, .020, .026), DU if s < 0 else L2, None, .008)
    def luecke(P): n = S3.nz(P, 5.2, 21, 3); return maske(n, .50, .62)
    def bfein(P, g):
        f, i, phi, r = binden(P, g, .052, .55); d = luecke(P); fa = np.sin(P[:, 1] * 900) * .5 + S3.nz(P * [1, 3, 1], 60, 3, 2); kn = S3.nz(P, 11, 5, 3); rip = np.sin(P[:, 1] * 95 + 6 * np.abs(P[:, 0])) * maske(P[:, 1], 1.18, 1.24) * maske(P[:, 1], 1.50, 1.44); h = (1 - d) * (.0078 * f + .0012 * kn * f + .0004 * fa) + d * (.0024 * rip - .003 * np.abs(kn)); ton = (1 - d) * (.74 + .32 * f + .10 * kn - .30 * maske(f, .10, .0)) + d * (.85 + .25 * kn); return h, ton[:, None]
    g.fein = bfein
    def bfarbe(P, C, N, g):
        f, i, phi, r = binden(P, g, .052, .55); z = np.sin(i * 127.1) * .5 + .5; C = C * (.86 + .22 * z)[:, None]; C = misch(C, '#b89a66', .55 * maske(z, .72, .78)); C = misch(C, '#8a6a44', .45 * maske(P[:, 1] + .08 * S3.nz(P, 5, 3, 2), .42, .02)); C = misch(C, DU, .95 * luecke(P)); C = misch(C, '#7a4c30', .35 * maske(S3.nz(P, 3, 14, 3), .3, .8)); q = np.abs(P[:, 0]); d = np.sqrt(((q - .046) / .040) ** 2 + ((P[:, 1] - 1.808) / .026) ** 2); C = misch(C, '#140c12', maske(d, 1.25, 1.0) * maske(P[:, 2], .06, .09)); return misch(C, '#1a0e10', .85 * maske(np.abs(P[:, 1] - 1.728), .013, .006) * maske(P[:, 2], .08, .11) * maske(q, .055, .045))
    g.malen.append(bfarbe)
    # Gesicht: vertrocknete Haut mit glühenden Augen, darüber Binden und die zerbrochene goldene Totenmaske
    def duerr(q, C, N):
        x, y, z = q.T; a = np.abs(x); n = S3.nz(q, 22, 7, 3); C = misch(C, '#2a140e', .92 * maske(np.hypot((a - .092) / 1.25, y - .004), .094, .046) * maske(z, .06, .12)); C = misch(C, '#4a2818', .75 * maske(np.hypot((a - .150) / .75, (y + .080) / 1.4), .052, .014)); f = np.abs(S3.nz(q * [1, .55, 1], 30, 3, 2)); C = misch(C, '#3a1e12', .55 * maske(f, .10, .02)); C = misch(C, '#3a1e12', .65 * maske(np.abs(y + .118 + .004 * n), .030, .012) * maske(np.abs(np.sin(x * 210)), .45, .15) * maske(a, .085, .070)); C = misch(C, '#c89a68', .35 * maske(n + 3 * (y - .05), .3, .9)); li = np.maximum(maske(y, .075, .10), maske(z, .075, .045)); return misch(C, '#bfa878', li * (.80 + .2 * np.sin(y * 190 + 9 * x)))
    w.rumpf = 'Chest'; ge = mimik.kopf(w, '#94663e', .575, mitte=(0, .296, .020), breit=.92, kinn=.86, kinnh=-.004, nase='spitz', nr=.90, ohr=0, iris='#ffb428', auge=1.0, mund=-.012, mb=.98, braue='#2e1a12', bd=.75, bw=-16, bh=-.004, wange='#6a4028', wk=.4, lippe='#54301e', schatten='#24100a', lidc='#6a4228', offen=.78, hals=0, leucht=1.8, muster=duerr, aug=dict(weiss='#2a120a', pup=.20, rand='#120604')); ge.fest = 6200
    B_ = lambda *a, **k: mimik.binde(w, ge, *a, farbe=(L0, L1, '#dccaa0')[k.get('seed', 0) % 3], farbe2=L2, **k)
    B_(.200, .062, (30, 8), seed=1, n=30); B_(.168, .066, (12, -10), seed=2); B_(.128, .062, (6, 7), seed=3, ab=.010); B_(.092, .050, (14, -4), 52, 308, seed=4, ab=.008, n=30); B_(.030, .066, (0, 5), 62, 298, seed=5, n=30); B_(-.030, .066, (6, -5), 66, 294, seed=6, ab=.010, n=30); B_(-.092, .064, (0, 4), 64, 296, seed=7, n=28); B_(-.150, .060, (-8, 0), 70, 290, seed=8, ab=.010, n=26)
    B_(-.076, .052, (4, 10), -95, 16, seed=9, ab=.009, n=26)   # über die rechte Wange und den Nasenrücken, unter dem Auge
    B_(.030, .056, (0, 0), senkrecht=True, seed=10, ab=.013, n=44)   # unter dem Kinn durch und über den Scheitel
    KOHL = '#141a3a'; gravur = lambda P, N, C: misch(misch(misch(C, LAPIS, .92 * maske(np.sin(((P - w.C0) @ V3(-.25, .9, .35)) / w.kk * 128), .10, .35) * maske((P[:, 1] - w.C0[1]) / w.kk, .115, .125)), '#7a4a14', .55 * maske(S3.nz(P / w.kk, 9, 4, 3), .25, .8)), KOHL, .92 * maske(np.abs((P[:, 1] - w.C0[1]) / w.kk - .004 + .10 * np.clip((P[:, 0] - w.C0[0]) / w.kk - .15, 0, 1)), .010, .006) * maske((P[:, 0] - w.C0[0]) / w.kk, .148, .154) * maske(np.arctan2(P[:, 0], P[:, 2] - w.C0[2]), 1.32, 1.24))
    RD = [(-5, 20), (2, 27), (-8, 34), (1, 42), (-6, 50), (12, 60), (34, 63), (54, 58), (70, 50), (84, 36), (91, 18), (88, 0), (90, -16), (78, -28), (66, -26), (60, -40), (50, -36), (45, -24), (36, -27), (30, -17), (21, -20), (17, -12), (9, -15), (4, -8), (-3, -7), (1, 2), (-6, 10)]
    LO = [(33 + 17.5 * np.cos(a), 1.5 + 11.5 * np.sin(a) * (1 if np.sin(a) > 0 else .85) + 1.6 * np.cos(a)) for a in np.linspace(0, TAU, 25)[:-1]]
    p_, linie = mimik.schale(w, ge, RD, LO, GOLD, ab=.013, dick=.011, mal=gravur, nu=110, nv=10, eigen=560)
    for L_, r_, c_ in ((LO + LO[:1], .0055, LAPIS), ([(8, 17), (20, 23), (34, 24), (48, 20), (60, 12)], .0085, LAPIS), ([(-3, 48), (10, 57.5), (34, 60.5), (54, 55.5), (68, 48), (81, 35), (87, 18)], .0060, '#c07a20'), ([(50, -8), (58, -18), (66, -20), (70, -14), (65, -10), (61, -14)], .0045, LAPIS)): w.teil(rohr(linie(L_), r_ * .575 * 1.6, 6, 'email' if c_ == LAPIS else 'metall', c_), 'Head'); w.teile[-1]['eigen'] = 150
    a_, b_ = stein(tuple(V3(*linie([(3, 45)], .026)[0])), (0, .55, .85), (0, 1, 0), .022, .034, .014, KARNEOL, GOLD, .3); w.teil(a_, 'Head', glut='#a02a10', rund=False); w.teil(b_, 'Head', rund=False)
    w.haut = 'leinen'
    # Kragen, Skarabäus, Gürtel, Schurz, Reife
    kragen(w, 'Chest', (0, 1.590, -.004), .090, .255, .160, .76, (LAPIS, TUERKIS, KARNEOL, LAPIS, TUERKIS), 28, auf=g); m_ = WU.skarabaeus(.15, TUERKIS); w.teil(m_.r(-8, 0, 0).t(0, 1.375, .152), 'Chest', glut=lambda P, N, C: C * np.where((C[:, 1:2] > C[:, :1] * 1.4), .75, 0), rund=False)
    w.teil(richten(dreh([(.155, -.040), (.176, -.036), (.182, -.02), (.172, -.010), (.172, .010), (.182, .02), (.176, .036), (.155, .040)][::-1], 28 / S.q, 'metall', GOLD, hart=50).s_(1.05, 1, .84), (0, .985, .0), (0, 1, 0)), 'Hips', lambda P, N, C: misch(C, LAPIS, maske(np.abs(P[:, 1] - .985), .011, .009) * maske(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 18), -.2, .1)))
    w.teil(platte(np.array([(-.062, 0), (.062, 0), (.080, -.30), (0, -.35), (-.080, -.30)]), .014, .004, 'email', LAPIS).t(0, .955, .172), 'Schurz'); [w.teil(quader(.136 + .006 * i, .012, .010, 'metall', .003, 1, GOLD if i % 2 == 0 else KARNEOL).t(0, .90 - .055 * i, .182), 'Schurz') for i in range(5)]; m0, m1 = stein((0, .985, .150), (0, 0, 1), (0, 1, 0), .034, .040, .018, KARNEOL, GOLD, .3); fest(w, 'Hips', m1); w.teil(m0, 'Hips', glut='#8a2410')
    for s, L in LR:
        e, h = P['Fore' + L], P['Hand' + L]; a = norm(e - h); w.teil(reif(h + a * .055, a, .050, .062, .012, GOLD, 16), 'Fore' + L); w.teil(reif(h + a * .055, a, .053, .018, .013, LAPIS, 16, stoff='email', wulst=False), 'Fore' + L); w.teil(reif((s * .150, .165, .004), (0, 1, 0), .060, .050, .012, GOLD, 16), 'Shin' + L); q = P['Arm' + L] * .55 + e * .45; w.teil(reif(q, norm(P['Arm' + L] - e), .066, .032, .010, GOLD, 16), 'Arm' + L)
        for i, (dx, l) in enumerate(((0, .30), (.02, .22))): k_ = lambda P, L=L: (lambda t: {f'Band{L}': 1 - t, f'Band{L}2': t})(maske(P[:, 1], .93, .82)); w.teil(streifen([(s * (.415 + dx), 1.05 - .02 * i, -.015), (s * (.455 + dx), .97, -.04 - .02 * i), (s * (.470 + dx), .86, -.055), (s * (.480 + dx * 1.5), 1.03 - l, -.075)], .040, (0, .2, 1), L0 if i else L1, L2, 6), k_)
        w.teil(streifen([(s * .20, .60, -.07), (s * .225, .52, -.10), (s * .215, .42, -.115)], .035, (1, 0, .2), L1, L2, 4), 'Shin' + L)
    zb = lambda a, b, y0, y1: (lambda P: (lambda t: {a: 1 - t, b: t})(maske(P[:, 1], y0, y1)))
    w.teil(streifen([(-.07, 1.86, -.115), (-.12, 1.76, -.185), (-.125, 1.62, -.215), (-.150, 1.46, -.235)], .046, (1, .1, .1), L0, L2, 8), zb('Zopf', 'Zopf2', 1.70, 1.60)); w.teil(streifen([(-.03, 1.84, -.13), (-.07, 1.74, -.19), (-.06, 1.60, -.225)], .036, (1, .1, 0), L1, L2, 6), zb('Zopf', 'Zopf2', 1.70, 1.60))
    w.teil(streifen([(.08, 1.36, -.135), (.13, 1.20, -.195), (.13, 1.00, -.245), (.16, .78, -.265)], .055, (1, 0, .1), L0, L2, 8), zb('Ruecken', 'Ruecken2', 1.12, .98)); w.teil(streifen([(-.02, 1.30, -.140), (.05, 1.14, -.20), (.04, .94, -.25)], .042, (1, 0, .1), L1, L2, 6), zb('Ruecken', 'Ruecken2', 1.12, .98))
    w.teil(streifen([(-.23, 1.44, .06), (-.08, 1.30, .165), (.10, 1.14, .145), (.17, 1.02, .05)], .050, (.4, .9, .1), L1, L0, 9), 'Chest')
    w.fokus((0, 1.80, .09), .22, 2.2); mumie_bewegung(w); mimik.zahm(w, 'Kiefer', .7); return mimik.mimik(w, 64, 6)


# ------------------------------------------------------------------ Grabwächter (Anubis)
@wesen('TombGuardian', 'Grabwächter')
def waechter():
    w = Wesen('TombGuardian', 'Grabwächter', f'{ALT}/TombGuardian.json', 2.05, (15500, 4300), 1024, 3, .014); H, HL, HD = '#474680', '#6e74b8', '#25234c'; P = w.P
    for s, L in LR: P['Leg' + L] = V3(s * .150, 1.10, 0); P['Shin' + L] = V3(s * .180, .610, .030); w.knochen('Foot' + L, 'Shin' + L, (s * .188, .115, .0)); w.knochen('Hand' + L, 'Fore' + L, (s * .483, 1.085, .046)); beinchen(w, 'Leg' + L, 'Shin' + L, 'Foot' + L); w.knochen('Ohr' + L, 'Head', (s * .070, 2.185, -.03)); w.knochen('Platte' + L, 'Arm' + L, (s * .36, 1.83, 0))
    w.knochen('Schild', 'HandL', (.483, 1.085, .046)); w.knochen('Kiefer', 'Head', (0, 2.020, .10)); w.knochen('Schurz', 'Hips', (0, 1.10, .20), (80, 6, 1.4)); w.knochen('Schurz2', 'Schurz', (0, .86, .235), (70, 5, 1.4)); w.knochen('RockH', 'Hips', (0, 1.08, -.18), (80, 6, 1.4)); w.spitze = {'Schurz2': V3(0, -.25, .01), 'RockH': V3(0, -.45, -.02)}
    g = w.g('leib', 'haut', amp=.6, k=.04); g.kette(['Hips', 'Hips', 'Chest', 'Chest'], [(0, 1.12, 0, .178), (0, 1.27, .0, .150), (0, 1.42, .0, .175), (0, 1.62, -.01, .225), (0, 1.74, -.015, .185)], H, sx=1.18, sy=.74, k=.06); g.ei('Chest', (0, 1.775, -.02), (.330, .105, .150), H, None, .06)
    for s, L in LR:
        g.ei('Chest', (s * .118, 1.660, .100), (.128, .092, .068), H, (0, s * 14, -s * 8), .03); g.ei('Chest', (s * .20, 1.56, -.05), (.085, .17, .10), H, (0, 0, s * 10), .04); g.ei('Chest', (s * .13, 1.66, -.13), (.13, .13, .06), H, (0, 0, s * 20), .04)
        for y, r_ in ((1.52, .040), (1.435, .040), (1.350, .038)): g.ei('Chest' if y > 1.4 else 'Hips', (s * .048, y, .122), (.043, r_, .030), H, None, .014)
        A_, E, Hd, l1, l2, Ft = f'Arm{L}', f'Fore{L}', f'Hand{L}', f'Leg{L}', f'Shin{L}', f'Foot{L}'; a, e, h = P[A_], P[E], P[Hd]
        g.ei(A_, a + V3(s * .010, -.015, 0), (.115, .120, .115), H, (0, 0, -s * 14), .03); g.kette(A_, [(*a, .090), (*(a * .45 + e * .55 + V3(s * .006, 0, .012)), .098), (*e, .066)], H, k=.03); g.kette(E, [(*e, .070), (*(e * .62 + h * .38 + V3(s * .010, 0, 0)), .082), (*h, .050)], H, k=.02); f = V3(s * .483, 1.035, .058); g.ei(Hd, f, (.058, .062, .064), H, None, .015)
        for i, (dy, dz) in enumerate(((.044, .012), (.014, .016), (-.016, .014), (-.044, .006))): g.kette(Hd, [(*(f + V3(s * .046, dy, dz)), .021), (*(f + V3(s * .030, dy, dz + .048)), .020), (*(f + V3(-s * .018, dy, dz + .046)), .017)], H, k=.007)
        g.kette([l1, l1], [(s * .118, 1.03, 0, .120), (s * .160, .86, .018, .122), (*P[l2], .092)], H, k=.03); g.ei(l2, P[l2] + V3(0, .01, .05), (.066, .070, .05), H, None, .025); g.kette(l2, [(*P[l2], .088), (s * .188, .42, -.012, .102), (s * .188, .20, .0, .062), (s * .188, .12, .0, .060)], H, k=.025); g.kette(Ft, [(s * .188, .105, -.035, .064), (s * .192, .070, .07, .062), (s * .196, .050, .175, .050)], H, k=.02)
        for i in range(4): g.kette(Ft, [(s * .196 + (i - 1.5) * .032, .045, .185, .026), (s * .198 + (i - 1.5) * .034, .028, .248 - .012 * abs(i - 1.3), .021)], H, k=.008); w.teil(dorn((s * .198 + (i - 1.5) * .034, .032, .262 - .012 * abs(i - 1.3)), (s * .198 + (i - 1.5) * .035, .008, .298), .012, GOLDD, GOLDH, (0, .1, 0), 5, 2, 'metall'), Ft)
    # Schakalkopf
    g.kette(['Chest', 'Head'], [(0, 1.80, -.01, .105), (0, 1.94, .01, .092), (0, 2.03, .02, .090)], H, k=.04); g.ei('Head', (0, 2.110, .025), (.112, .110, .130), H); g.kette('Head', [(0, 2.095, .120, .078), (0, 2.068, .245, .052), (0, 2.056, .345, .038), (0, 2.053, .392, .030)], H, sx=1.02, k=.03, zieh=.4); g.kette('Kiefer', [(0, 2.012, .100, .052), (0, 1.988, .230, .034), (0, 1.992, .340, .023)], HD, sx=1.15, sy=.8, k=.008, zieh=.4); g.quader('Head', (0, 2.0205, .315), (.10, .009, .18), .002, '#5a2038', None, .004, 1); g.kette('Head', [(0, 2.140, .15, .026), (0, 2.108, .25, .020), (0, 2.085, .35, .012)], HL, k=.02)
    for s, L in LR: g.kette('Head', [(s * .022, 2.128, .170, .016), (s * .066, 2.158, .128, .022), (s * .105, 2.172, .060, .010)], HL, k=.012); g.ei('Head', (s * .075, 2.070, .085), (.045, .045, .07), H, k=.02); O = 'Ohr' + L; g.kette(O, [(s * .068, 2.180, -.020, .058), (s * .096, 2.320, -.030, .052), (s * .112, 2.488, -.040, .005)], H, sy=.40, seite=(1, 0, -s * .2), k=.02, zieh=.7); g.kette(O, [(s * .072, 2.215, .006, .034), (s * .096, 2.315, -.004, .028), (s * .106, 2.400, -.014, .003)], '#a8607c', sy=.5, seite=(1, 0, -s * .2), k=.008, op=1); hohl(g, '#a8607c', 2)
    ZH = ('ankh', 'auge', 'djed', 'falke', 'was', 'sonne', 'kobra', 'schilf2')
    def hz(P):
        x, y, z = P.T; q = np.abs(x); a = np.arctan2(z, q - .42); m = np.where((q > .33) & (y > 1.50) & (y < 1.60), glyphen(-a / TAU * 7, (y - 1.505) / .09, ZH), 0); a = np.arctan2(z - .01, q - .17); m = np.where((y > .70) & (y < .80) & (q > .02), glyphen(-a / TAU * 9, (y - .705) / .09, ZH), m); m = np.where((np.abs(x) < .055) & (z < 0) & (y > 1.30) & (y < 1.66), glyphen(np.floor((1.66 - y) / .09) + .5 + x / .10, 1 - ((1.66 - y) / .09) % 1, ZH), m); return m
    def hfarbe(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 6, 9, 3); C = misch(C, HL, .55 * maske(N[:, 1] + .35 * n, .35, 1)); C = misch(C, '#6a6ab8', .25 * maske(np.abs(N[:, 0]), .7, 1)); C = misch(C, HD, .55 * maske(-N[:, 1] + .3 * n, .3, .9)); C = misch(C, GOLD, hz(P)); d = np.sqrt(((z - .158) / .060) ** 2 + ((y - 2.127 + (z - .158) * .18) / .027) ** 2); C = misch(C, GOLD, maske(d, 1.45, 1.28) * maske(q, .015, .03)); C = misch(C, '#08060e', maske(d, 1.12, .95) * maske(q, .015, .03)); C = misch(C, GOLD, maske(np.abs(y - 2.132 + (z - .08) * .30), .009, .005) * maske(z, .105, .095) * maske(z, .0, .02) * maske(q, .06, .075)); C = misch(C, '#0c0a18', maske(z, .372, .396) * maske(y, 2.03, 2.045)); return misch(C, '#5a2038', .8 * maske(np.abs(y - 2.024 + (z - .1) * .02), .010, .004) * maske(z, .12, .16))
    g.malen += [hfarbe, hohlfarbe(.012)]; g.glut = lambda P, C, N, g: lin('#a86a14') * (.30 * hz(P))[:, None]
    # Nemes-Kopftuch
    t = w.g('tuch', 'glatt', anteil=.30, k=.03, vox=.013); t.ei('Head', (0, 2.120, -.035), (.150, .145, .140), LAPIS); t.kette('Head', [(0, 2.10, -.11, .12), (0, 1.94, -.15, .085), (0, 1.80, -.185, .045)], LAPIS, sy=.6, k=.04)
    for s in (1, -1): t.kette('Head', [(s * .125, 2.11, -.02, .060), (s * .165, 2.00, .01, .064), (s * .150, 1.87, .115, .056), (s * .135, 1.70, .172, .040)], LAPIS, sy=.42, seite=(1, 0, s * .5), k=.03)
    t.ei('Head', (0, 2.085, .175), (.112, .120, .180), LAPIS, None, .012, 1); [t.ei('Head', (s * .098, 2.27, -.03), (.050, .11, .040), LAPIS, None, .012, 1) for s in (1, -1)]
    ts = lambda P: np.sin(np.where(P[:, 1] > 2.09, np.hypot(P[:, 2] - .08, P[:, 1] - 2.07) * 118, P[:, 1] * 118 + np.abs(P[:, 0]) * 30)); t.fein = lambda P, g: (.0042 * np.clip(ts(P) * 1.7, -1, 1) + .001 * S3.nz(P, 12, 3, 2), (1 + .10 * S3.nz(P, 8, 3, 3))[:, None]); t.malen.append(lambda P, C, N, g: misch(C, GOLD, maske(ts(P), .0, .2)))
    # Leinenrock mit Falten
    r_ = w.g('rock', 'stoff', anteil=.34, k=.02, vox=.015); r_.kette('Hips', [(0, 1.085, .0, .205), (0, .93, .008, .245)], CREME, sx=1.12, sy=.88, k=.03); [r_.kette('Leg' + L, [(s * .045, .93, .010, .240), (s * .055, .70, .018, .290)], CREME, sx=1.08, sy=.90, k=.05) for s, L in LR]; r_.quader('Hips', (0, .50, 0), (.6, .165, .6), .01, CREME, None, .012, 1); r_.kette('Hips', [(0, 1.0, .0, .13), (0, .62, .015, .290)], CREME, None, 1.10, .88, op=1)
    fa = lambda P: np.arctan2(P[:, 0], P[:, 2]); r_.fein = lambda P, g: (.0085 * np.abs(np.sin(fa(P) * 21)) * maske(P[:, 1], 1.10, .95), (.70 + .34 * np.abs(np.sin(fa(P) * 21)))[:, None]); r_.malen.append(lambda P, C, N, g: misch(misch(C, GOLD, linie(P[:, 1], .690, .018)), LAPIS, linie(P[:, 1], .735, .013))); w.haut = 'leib'
    for s, L in LR: leuchtauge(w, 'Head', (s * .052, 2.126, .158), .027, (s * .74, .34, .58), (1.45, .72), 14)
    w.teil(kugelteil((0, 2.066, .402), (.026, .020, .018), '#0c0a16', 10), 'Head')
    for s in (1, -1):
        for z, x, l in ((.360, .024, .034), (.31, .033, .017), (.27, .038, .016)): w.teil(dorn((s * x, 2.032, z), (s * x, 2.032 - l, z + .003), l * .22 + .002, '#f0e2c0', '#ffffff', n=5, seg=2, stoff='weiss'), 'Head')
        for z, x, l in ((.338, .016, .026), (.29, .026, .014)): w.teil(dorn((s * x, 2.010, z), (s * x, 2.010 + l, z), l * .22 + .002, '#f0e2c0', '#ffffff', n=5, seg=2, stoff='weiss'), 'Kiefer')
        w.teil(reif((s * .094, 2.30, -.028), (s * .12, 1, -.05), .050, .014, .006, GOLD, 12, .42), 'Ohr' + ('L' if s > 0 else 'R'))
    w.teil(richten(dreh([(.142, -.016), (.158, -.013), (.158, .013), (.142, .016)][::-1], 26 / S.q, 'metall', GOLD, hart=40).s_(1, 1, .98), (0, 2.178, -.030), (0, 1, -.30)), 'Head'); w.teil(WU.uraeus(.135).t(0, 2.185, .112), 'Head', rund=False)
    kragen(w, 'Chest', (0, 1.842, -.015), .112, .335, .150, .66, (LAPIS, TUERKIS, KARNEOL, LAPIS, TUERKIS, LAPIS), 34, .04, auf=g); m0, m1 = stein((0, 1.630, .188), (0, -.1, 1), (0, 1, 0), .050, .070, .030, MAG, GOLD, .34); w.teil(m0, 'Chest', glut='#48e8d4'); w.teil(m1, 'Chest'); fl = WU.fluegel(.20, .11, .012, 2, 7)
    for m in (fl.t(.052, 1.632, .186), fl.sx().t(-.052, 1.632, .186)): w.teil(m, 'Chest', rund=False)
    # Gürtel, Schurzbahn
    w.teil(richten(dreh([(.200, -.045), (.234, -.040), (.242, -.025), (.228, -.012), (.228, .012), (.242, .025), (.234, .040), (.200, .045)][::-1], 32 / S.q, 'metall', GOLD, hart=50).s_(1.06, 1, .84), (0, 1.115, 0), (0, 1, 0)), 'Hips', lambda P, N, C: misch(C, LAPIS, maske(np.abs(P[:, 1] - 1.115), .013, .011) * maske(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 20), -.2, .1))); m0, m1 = stein((0, 1.115, .204), (0, 0, 1), (0, 1, 0), .046, .052, .022, KARNEOL, GOLD, .3); w.teil(m0, 'Hips', glut='#8a2410'); w.teil(m1, 'Hips')
    kb = lambda P: (lambda t, q: {'Schurz': (1 - t) * (1 - q), 'Schurz2': t * (1 - q), 'LegL': q / (1 + np.exp(-22 * P[:, 0])), 'LegR': q / (1 + np.exp(22 * P[:, 0]))})(maske(P[:, 1], .92, .80), .96 * maske(P[:, 1], 1.0, .87)); w.teil(flaeche(lambda u, v: np.stack([(v - .5) * (.165 + .07 * u), 1.085 - .49 * u - .035 * (1 - np.abs(2 * v - 1)) * u ** 8, .256 + .095 * u ** .8 - .02 * np.abs(2 * v - 1) ** 2], -1), 10 / S.q, 4 / S.q, 'email', LAPIS, dick=.012), kb, lambda P, N, C: misch(misch(C * 0 + lin(LAPIS), GOLD, np.maximum(linie(((1.085 - P[:, 1]) / .082) % 1, .5, .15), maske(np.abs(P[:, 0]) / (.082 + (1.085 - P[:, 1]) * .07), .84, .90))), KARNEOL, linie(((1.085 - P[:, 1]) / .082) % 1, 0, .12) * maske(np.abs(P[:, 0]), .062, .055)))
    w.teil(streifen([(0, 1.075, -.212), (0, .90, -.268), (0, .665, -.328)], .15, (1, 0, 0), LAPIS, NACHT, 7, .8), 'RockH')
    # Schulterplatten aus Federn, Armschienen, Beinschienen
    for s, L in LR:
        a = P['Arm' + L]
        for q, (n_, l, y0, c, c1) in enumerate(((6, .175, .010, LAPIS, '#5a90ff'), (5, .125, .035, '#1a9a8c', '#6af0dc'))):
            for i in range(n_): t = np.radians(-72 + 144 * i / (n_ - 1)); d = V3(s * np.cos(t), 0, np.sin(t)); w.teil(blatt3(a + V3(0, .070 + y0, 0) + d * [.055, 0, .055], norm(d + V3(0, -.55, 0)), V3(d[0] * .6, 1, d[2] * .6), l, .088, c, c1, 'oval', 5, -.10, .30, .05, 'email', .04), 'Platte' + L)
        w.teil(kugelteil(a + V3(s * .012, .100, 0), (.074, .036, .074), GOLD, 16, 'metall'), 'Platte' + L)
        e, h = P['Fore' + L], P['Hand' + L]; ax = norm(e - h); w.teil(richten(dreh([(.056, 0), (.068, .010), (.066, .03), (.078, .12), (.092, .175), (.098, .185), (.084, .19)][::-1], 20 / S.q, 'metall', GOLD, hart=50), h + ax * .022, ax), 'Fore' + L, lambda P, N, C, h=h, ax=ax: misch(C, LAPIS, maske(np.abs(((P - h) @ ax) - .10), .034, .030) * maske(np.sin(np.arctan2(P[:, 2] - .04, P[:, 0]) * 14 + ((P - h) @ ax) * 60), 0, .3)))
        w.teil(richten(dreh([(.070, 0), (.080, .008), (.078, .03), (.104, .18), (.110, .265), (.116, .275), (.100, .28)][::-1], 22 / S.q, 'metall', GOLD, hart=50), (s * .188, .155, -.004), (0, 1, 0)), 'Shin' + L, lambda P, N, C, s=s: misch(C, LAPIS, linie(P[:, 1], .30, .045) * maske(np.sin(np.arctan2(P[:, 2], P[:, 0] - s * .188) * 12), .1, .35))); m0, m1 = stein((s * .188, .400, .100), (0, .1, 1), (0, 1, 0), .024, .034, .014, KARNEOL, GOLD); fest(w, 'Shin' + L, m0, m1)
    # Chepesch in der rechten Hand (Schneide leuchtet)
    h0 = V3(-.483, 1.035, .060); Q = np.stack([norm(V3(0, -.24, .97)), norm(V3(0, .97, .24)), V3(-1.0, 0, 0)], 1); ob = lambda m: m.mat(Q).t(*h0)
    w.teil(ob(rohr([(-.15, 0, 0), (.13, 0, 0)], .023, 12 / S.q * .62, 'leder', '#5a2c1e')), 'HandR'); w.teil(ob(kugelteil((-.165, 0, 0), .034, GOLD, 12, 'metall')), 'HandR'); [w.teil(ob(reif((x, 0, 0), (1, 0, 0), .023, .016, .010, GOLD, 12)), 'HandR') for x in (-.12, .10, .135)]
    kl = np.array([(.12, .034), (.40, .040), (.55, .060), (.67, .125), (.78, .245), (.85, .40), (.84, .54), (.77, .645), (.80, .50), (.765, .37), (.68, .25), (.56, .155), (.42, .055 - .10), (.12, -.034)]); w.teil(ob(platte(kl * [1.12, 1.0], .030, .010, 'metall', GOLD)), 'HandR'); sn = np.array([(.66, .115), (.78, .235), (.865, .395), (.858, .545), (.775, .665), (.835, .53), (.838, .40), (.765, .255), (.655, .135)]) * [1.12, 1.0]; w.teil(ob(platte(sn, .014, .004, 'email', MAG)), 'HandR', glut='#3fe0cc')
    for x in (.22, .32, .42): m0, m1 = stein((x, .006, 0), (0, 0, 1), (0, 1, 0), .018, .022, .020, (KARNEOL, LAPIS, KARNEOL)[int(round((x - .22) * 10))]); w.teil(ob(m0), 'HandR'); m0, m1 = stein((x, .006, 0), (0, 0, -1), (0, 1, 0), .018, .022, .020, KARNEOL); w.teil(ob(m0), 'HandR')
    # Schild mit Horusauge am linken Arm: Vorderseite +x
    sc = V3(.575, 1.13, .085); R_ = np.stack([V3(0, 0, -1.0), V3(0, 1.0, 0), V3(1.0, 0, 0)], 1); ob = lambda m: m.mat(R_).t(*sc)
    um = np.vstack([[(-.26, -.30), (-.27, .10)], [(np.cos(a) * .27, .16 + np.sin(a) * .25) for a in np.radians(np.linspace(170, 10, 9))], [(.27, .10), (.26, -.30), (.13, -.42), (0, -.47), (-.13, -.42)]])[::-1]
    w.teil(ob(platte(um * .97, .040, .010, 'email', LAPIS, woelb=.0)), 'Schild', lambda P, N, C: misch(C, TUERKIS, .9 * linie((np.hypot(P[:, 1] - 1.13, P[:, 2] - .085) * 16) % 1, .5, .16) * maske(N[:, 0], .4, .7))); w.teil(ob(rohr(np.c_[um, np.full(len(um), .012)], .021, 8, 'metall', GOLD, geschlossen=True)), 'Schild'); w.teil(ob(ringteil((0, .01, .040), (0, 0, 1), .185, .012, GOLD, 34)), 'Schild'); w.teil(ob(WU.zeichen('auge', .27, .016, GOLDH, mitte=True).t(0, .005, .042)), 'Schild', rund=False); w.teil(ob(kugelteil((-.006, .015, .052), .025, MAG, 12)), 'Schild', glut='#40e0cc')
    for a in range(10): t = np.radians(36 * a + 18); w.teil(ob(kugelteil((np.cos(t) * .226, .0 + np.sin(t) * .245, .040), .012, GOLD, 7, 'metall')), 'Schild')
    w.teil(ob(rohr([(0, -.10, -.02), (0, -.06, -.06), (0, .06, -.06), (0, .10, -.02)], .014, 7, 'leder', '#5a2c1e')), 'Schild')
    w.fokus((0, 2.10, .16), .24, 1.5); waechter_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#3a2f86', auf=38))


# ------------------------------------------------------------------ Grabgeist: schwebende Königsrobe mit Goldmaske
@wesen('TombWraith', 'Grabgeist')
def geist():
    w = Wesen('TombWraith', 'Grabgeist', f'{ALT}/TombWraith.json', 1.9, (17000, 4600), 1024, 3, .020); R0, R1, RD, KN = '#3a4e98', '#5a78c6', '#1a2250', '#d8c69c'; P = w.P
    for s, L in LR:
        P['Hand' + L] = V3(s * .485, 1.23, .20); w.knochen('Finger' + L, 'Hand' + L, (s * .500, 1.135, .255)); w.knochen('Aermel' + L, 'Arm' + L, (s * .45, 1.27, .10), (70, 5, 1.0)); w.knochen('Fetzen' + L, 'Tail1', (s * .20, .62, -.10), (55, 4, .6)); w.knochen('Bahn' + L, 'Head', (s * .115, 1.72, .15), (90, 7, 1.0))
    w.knochen('Fetzen', 'Tail1', (0, .60, -.20), (55, 4, .6)); w.knochen('Kreis', 'Body', (0, 1.36, 0)); w.spitze = {'AermelL': V3(.04, -.25, -.04), 'AermelR': V3(-.04, -.25, -.04), 'FetzenL': V3(.03, -.34, -.08), 'FetzenR': V3(-.03, -.34, -.08), 'Fetzen': V3(0, -.36, -.12), 'BahnL': V3(0, -.35, .03), 'BahnR': V3(0, -.35, .03)}
    g = w.g('robe', 'stoff', k=.05, vox=.017); g.kette(['Body', 'Body', 'Tail0', 'Tail0', 'Tail1', 'Tail1'], [(0, 1.66, .0, .165), (0, 1.42, .01, .190), (0, 1.20, .0, .205), (0, .98, -.03, .245), (0, .74, -.08, .275), (0, .52, -.12, .285), (0, .36, -.14, .270)], R0, sx=1.10, sy=.86, k=.05); g.ei('Body', (0, 1.690, -.01), (.300, .110, .160), R0, None, .06)
    g.kette('Tail1', [(0, .70, -.09, .18), (0, .30, -.145, .285), (0, .15, -.16, .34)], RD, None, 1.12, .88, op=1)
    for i in range(11): a = TAU * (i + .5) / 11; h = .30 + .13 * (i * 7 % 5) / 4; x, z = np.sin(a) * .31, np.cos(a) * .255 - .13; g.kette('Tail1', [(x, h + .14, z, .010), (x * 1.02, h, z, .034), (x * 1.06, .05, z, .070)], RD, k=.012, op=1)
    # Kapuze
    g.ei('Head', (0, 2.010, -.030), (.205, .250, .225), R0, None, .03); g.kette('Head', [(0, 2.12, -.08, .15), (0, 2.215, -.15, .09), (0, 2.235, -.26, .030)], R0, k=.05); g.kette(['Head', 'Body'], [(0, 1.93, -.03, .20), (0, 1.74, -.01, .20)], R0, k=.05); g.ei('Head', (0, 1.990, .130), (.146, .205, .200), RD, None, .020, 1); hohl(g, '#0c1024')
    for s, L in LR:
        A_ = 'Arm' + L; g.kette(A_, [(s * .24, 1.69, .0, .100), (s * .36, 1.50, .045, .098), (s * .44, 1.34, .120, .128), (s * .475, 1.25, .155, .150)], R0, k=.04); g.kette(['Aermel' + L], [(s * .455, 1.28, .10, .085), (s * .475, 1.14, .055, .055), (s * .49, 1.00, .03, .012)], R0, sx=.75, k=.05); g.kette(A_, [(s * .43, 1.40, .10, .055), (s * .485, 1.23, .165, .124), (s * .51, 1.12, .20, .150)], RD, None, op=1)
    def fw(P): x, y, z = P.T; return np.arctan2(x, z + .05) * 13 + 2.4 * S3.nz(P * [1, .35, 1], 4, 5, 2) + y * 1.5
    def zipf(P): return maske(P[:, 1] + .05 * S3.nz(P, 9, 3, 2), .80, .32)
    ZR = ('auge', 'ankh', 'was', 'djed', 'kobra', 'sonne', 'feder', 'falke')
    def runen(P):
        x, y, z = P.T; a = np.arctan2(x, z + .03 + .10 * maske(y, 1.2, .5)); m = np.where((y > .80) & (y < .92) & (np.abs(x) < .40), glyphen(a / TAU * 14 + .5, (y - .805) / .11, ZR), 0); q = np.abs(x); return np.where((q > .35) & (y < 1.40) & (y > 1.0), 0, m)
    def rfarbe(P, C, N, g):
        x, y, z = P.T; f = np.sin(fw(P)); n = S3.nz(P, 5, 9, 3); C = misch(C, R1, .55 * maske(f + .3 * n, .2, 1)); C = misch(C, RD, .60 * maske(-f + .3 * n, .3, 1.1)); C = misch(C, '#2a9c98', .80 * zipf(P)); C = misch(C, '#7ff0dc', .7 * maske(P[:, 1] + .04 * n, .46, .26)); C = misch(C, GOLD, .92 * np.maximum(linie(y, .955, .012), linie(y, .765, .012)) * (np.abs(x) < .40)); C = misch(C, GOLD, .9 * maske(np.abs(np.sqrt((x / .152) ** 2 + ((y - 1.99) / .212) ** 2) - 1.06), .10, .06) * maske(z, .04, .08) * maske(y, 1.78, 1.82)); r = np.hypot(y - 1.23 + .05, np.abs(x) - .49); C = misch(C, GOLD, .9 * maske(np.abs(x), .40, .43) * linie(y - (z - .16) * .5, 1.195, .016) * maske(z, .02, .05)); return misch(C, MAG, runen(P))
    g.malen += [rfarbe, hohlfarbe(.012)]; g.fein = lambda P, g: (.0125 * np.sin(fw(P)) * maske(np.abs(P[:, 1] - 2.0), .10, .30) + .0045 * np.sin(fw(P) * 2.3 + 2) + .0010 * np.sin(P[:, 1] * 700), (1 + .16 * np.sin(fw(P)))[:, None]); g.glut = lambda P, C, N, g: lin('#2fd8c4') * (.85 * runen(P) + .55 * maske(P[:, 1] + .05 * S3.nz(P, 8, 4, 2), .52, .22) + .10 * zipf(P))[:, None]; w.haut = 'robe'
    # Goldene Totenmaske
    MR = lambda q: (lambda z: np.clip(1 - (z[:, 1] - z[:, 0]) * 13, 0, 1))(S3.zellen(q * [1, .8, 1] + .02 * np.repeat(S3.nz(q, 12, 3, 2)[:, None], 3, 1), 6.2, 13)) * maske(S3.nz(q, 5, 21, 2), -.05, .25)
    def antlitz_(q, C, N):
        x, y, z = q.T; a = np.abs(x); C = C * (1 + .10 * S3.nz(q, 9, 3, 3))[:, None]; C = misch(C, LAPIS, .95 * maske(np.sin(np.arctan2(x, y + .10) * 22), -.05, -.25) * maske(y, .135, .145)); C = misch(C, GOLDH, maske(np.abs(y - .138), .008, .005) * maske(z, .0, .05))
        d = np.hypot((a - .094) / 1.32, y - .004 - .10 * np.clip(a - .12, 0, 1)); C = misch(C, '#101a4a', .95 * maske(d, .064, .056) * maske(z, .06, .11)); C = misch(C, '#101a4a', .95 * maske(np.abs(y + .004 + .12 * (a - .16)), .010, .006) * maske(a, .150, .158) * maske(a, .225, .215) * maske(z, -.02, .02)); C = misch(C, '#101a4a', .9 * maske(np.abs(np.hypot(a - .152, y + .055) - .020), .0065, .004) * maske(z, .02, .06) * maske(y, -.030, -.045)); C = misch(C, '#8a5216', .35 * maske(-N[:, 1], .2, .8)); return misch(C, '#123c4c', .9 * MR(q))
    ge = mimik.kopf(w, '#eab64a', .565, mitte=tuple((V3(0, 1.998, .070) - P['Head']) / .565), breit=.90, kinn=.80, kinnh=.004, nase='spitz', nr=.95, ohr=0, iris='#58ffe6', auge=1.06, mund=.004, mb=.90, voll=1.0, braue=LAPIS, bd=1.35, bw=-6, bh=.004, braustoff='metall', wange='#d88a30', wk=.25, lippe='#b0601c', schatten='#8a5216', lidc='#1f8f94', offen=.80, hals=0, leucht=2.0, muster=antlitz_, aug=dict(weiss='#0e1c44', pup=.18, rand='#060a20')); ge.fest = 6200; ge.glut = lambda P, C, N, g: C * [.10, .07, .02] + lin('#2fe8d0') * (1.1 * MR((P - w.C0) / w.kk))[:, None]
    kb_, _ = mimik.kinn(w, ge); w.teil(rohr([(0, 1.900, .132), (0, 1.872, .164), (0, 1.830, .206), (0, 1.800, .238), (0, 1.790, .260)], .017, 8, 'metall', LAPIS), kb_); [w.teil(reif((0, y, z), (0, 1, -.3), .017, .010, .006, GOLD, 9), kb_) for y, z in ((1.866, .170), (1.842, .194), (1.818, .219))]; w.teil(WU.uraeus(.105).t(0, 2.150, .150), 'Head', rund=False)
    w.teil(richten(dreh([(.108, -.012), (.121, -.010), (.121, .010), (.108, .012)][::-1], 22 / S.q, 'metall', GOLD, hart=40).s_(1, 1, .95), (0, 2.108, .070), (0, 1, .22)), 'Head')
    kragen(w, 'Body', (0, 1.765, .0), .165, .325, .130, .70, (LAPIS, TUERKIS, KARNEOL, LAPIS, TUERKIS), 30, auf=g, luft=.026); m0, m1 = stein((0, 1.555, .205), (0, .1, 1), (0, 1, 0), .046, .062, .028, MAG, GOLD, .34); w.teil(m0, 'Body', glut='#48e8d4'); w.teil(m1, 'Body'); fl = WU.fluegel(.17, .095, .011, 2, 6); [w.teil(q, 'Body', rund=False) for q in (fl.t(.048, 1.556, .200), fl.sx().t(-.048, 1.556, .200))]
    w.teil(richten(dreh([(.180, -.026), (.206, -.022), (.212, 0), (.206, .022), (.180, .026)][::-1], 28 / S.q, 'metall', GOLD, hart=50).s_(1.10, 1, .90), (0, 1.300, .004), (0, 1, 0)), 'Body', lambda P, N, C: misch(C, LAPIS, linie(P[:, 1], 1.30, .011) * maske(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 18), -.2, .1)))
    zb = lambda a, b, y0, y1: (lambda P: (lambda t: {a: 1 - t, b: t})(maske(P[:, 1], y0, y1)))
    for s, L in LR:
        w.teil(streifen([(s * .112, 1.765, .206), (s * .135, 1.60, .264), (s * .130, 1.44, .256), (s * .125, 1.28, .262)], .058, (1, 0, -s * .3), LAPIS, TUERKIS, 7, .85), 'Bahn' + L, lambda P, N, C: misch(C, GOLD, linie((P[:, 1] / .055) % 1, .5, .17)))
        for i, (dx, l, c) in enumerate(((0, .36, R0), (.07, .28, R1), (-.09, .31, R0))): w.teil(streifen([(s * (.20 + dx), .58, .05 - .10 * i), (s * (.225 + dx), .46, .02 - .12 * i), (s * (.225 + dx), .34, -.02 - .12 * i), (s * (.25 + dx), .58 - l, -.05 - .12 * i)], .075, (1, 0, -s * .8), c, MAG, 7, .25), zb('Tail1', 'Fetzen' + L, .58, .48), glut=lambda P, N, C: lin('#1fa898') * maske(P[:, 1], .48, .24)[:, None])
        # Knochenhand
        h = P['Hand' + L]; F = 'Finger' + L; v = norm(V3(s * .06, -.62, .72)); q = norm(np.cross(v, [s * .9, 0, .1])); q = norm(V3(s * .30, .45, .80) - v * (V3(s * .30, .45, .80) @ v)); aus = np.cross(v, q); w.teil(rohr([P['Arm' + L] * .13 + h * .87, h - v * .02], .017, 7, 'weiss', KN), 'Hand' + L)
        for i, x in enumerate((-.036, -.012, .012, .036)): a, b = h + q * x * .7, h + v * .075 + q * x * 1.15; w.teil(rohr([a, b], .0095, 6, 'weiss', KN), 'Hand' + L); w.teil(kugelteil(b, .0135, KN, 7), F); c = b + v * .060 + q * x * .20; w.teil(rohr([b, c], .0085, 6, 'weiss', KN), F); w.teil(kugelteil(c, .0115, KN, 6), F); w.teil(dorn(c, c + v * .078 + V3(0, -.018, 0), .0105, '#e6dcc0', GOLD, (0, .10, .06), 6, 4), F)
        a = h + q * .040 + v * .015; b = a + q * .042 + v * .035; w.teil(rohr([h, a, b], .0095, 6, 'weiss', KN), 'Hand' + L); w.teil(dorn(b, b + v * .062, .010, '#e6dcc0', GOLD, (0, .06, 0), 6, 3), 'Hand' + L); w.teil(reif(h - v * .035, v, .030, .030, .010, GOLD, 14), 'Hand' + L); w.teil(kugelteil(h - v * .035 + V3(0, .036, .012), .014, KARNEOL, 8, 'email'), 'Hand' + L)
    w.teil(streifen([(0, .56, -.36), (.03, .42, -.40), (-.02, .30, -.40), (.02, .21, -.375)], .11, (1, 0, 0), R0, MAG, 7, .3), 'Fetzen', glut=lambda P, N, C: lin('#1fa898') * maske(P[:, 1], .46, .22)[:, None])
    # Kreisende Zauberzeichen
    for i in range(8): a = TAU * i / 8; d = V3(np.sin(a), 0, np.cos(a)); w.teil(WU.zeichen(('ankh', 'auge', 'djed', 'sonne')[i % 4], .115, .012, MAG, mitte=True).r(0, np.degrees(a), 0).t(*(V3(0, 1.36 + .03 * (-1) ** i, 0) + d * [.565, 0, .345])), 'Kreis', glut='#48e8d4', rund=False)
    w.teil(ringteil((0, 1.36, 0), (0, 1, 0), .585, .007, MAG, 40, .62), 'Kreis', glut='#38d8c4'); w.fokus((0, 1.99, .13), .22, 2.2); geist_bewegung(w); mimik.zahm(w, 'Kiefer', .6); return mimik.mimik(w, 64, 12)


# ------------------------------------------------------------------ Sandskorpion
@wesen('SandScorpion', 'Sandskorpion')
def skorpion():
    w = Wesen('SandScorpion', 'Sandskorpion', f'{ALT}/SandScorpion.json', 1.75, (13500, 3800), 1024, 3, .014); T, D, H, B = '#9a5520', '#47230e', '#cf8c34', '#f0d08a'; P = w.P
    P['Tail0'] = V3(0, .56, -.52); P['Tail1'] = V3(0, .78, -.84); P['Tail2'] = V3(0, 1.12, -.98); P['Tail3'] = V3(0, 1.44, -.88); P['Tail4'] = V3(0, 1.62, -.62); P['Sting'] = V3(0, 1.62, -.34)
    g = w.g('leib', 'chitin', k=.03); g.ei('Body', (0, .455, .22), (.300, .165, .300), T); g.ei('Body', (0, .500, .26), (.225, .150, .22), H, None, .05); g.ei('Body', (0, .40, -.10), (.27, .12, .46), D)
    for i in range(6): z = -.03 - .105 * i; r = (.335, .340, .325, .290, .240, .180)[i]; g.ei('Body', (0, .465 + .008 * i, z), (r, .148 - .008 * i, .082), T if i % 2 else H, (10, 0, 0), .012)
    for i in range(3): g.ei('Body', (0, .30, .10 - .16 * i), (.16, .035, .07), B, None, .012)
    sw = [P[f'Tail{i}'] for i in range(5)] + [P['Sting']]
    for i in range(5): a, b = sw[i], sw[i + 1]; r = (.135, .128, .120, .112, .102)[i]; g.kette(f'Tail{i}', [(*(a * .92 + b * .08), r * .72), (*(a * .55 + b * .45), r * 1.05), (*(a * .16 + b * .84), r)], [T, H], sx=1.08, sy=.92, k=.012); g.ei(f'Tail{i}', a * .1 + b * .9, r * .74, D, k=.015)
    st = P['Sting']; g.ei('Sting', st + V3(0, -.005, .075), (.115, .112, .135), H, (12, 0, 0), .02); g.kette('Sting', [(*(st + V3(0, -.03, .16)), .070), (*(st + V3(0, -.10, .245)), .036), (*(st + V3(0, -.215, .270)), .006)], D, k=.03)
    for s, L in LR:
        w.knochen('Daumen' + L, 'Pincer' + L, (s * .500, .47, 1.17)); w.knochen('Kiefer' + L, 'Body', (s * .055, .42, .50)); C_, Pn, Da = 'Claw' + L, 'Pincer' + L, 'Daumen' + L; P[Pn] = V3(s * .56, .44, .95)
        g.ei('Kiefer' + L, (s * .060, .415, .545), (.050, .055, .085), H, (0, s * 8, 0), .012); w.teil(dorn((s * .070, .40, .60), (s * .030, .375, .70), .026, D, '#1c0e08', (s * .02, 0, 0), 7, 3), 'Kiefer' + L)
        g.kette(C_, [(s * .22, .43, .40, .080), (s * .42, .50, .56, .088), (s * .55, .52, .74, .072)], [T, H], k=.02); g.kette(C_, [(s * .55, .50, .74, .078), (s * .56, .45, .92, .070)], T, k=.012)
        g.ei(Pn, (s * .575, .44, 1.115), (.155, .125, .185), T, (0, -s * 6, 0), .02); g.ei(Pn, (s * .585, .50, 1.09), (.115, .09, .14), H, None, .03); g.kette(Pn, [(s * .655, .44, 1.20, .085), (s * .680, .43, 1.36, .060), (s * .615, .42, 1.50, .036), (s * .535, .415, 1.565, .008)], [T, T, D], sy=.9, k=.02); g.kette(Da, [(s * .490, .45, 1.17, .066), (s * .435, .44, 1.32, .054), (s * .455, .43, 1.45, .034), (s * .505, .425, 1.525, .008)], [H, T, D], sy=.9, k=.015)
        for q in (.18, .42, .66): p = V3(s * (.625 - .03 * q), .44, 1.24 + .30 * q); g.ei(Pn, p, (.020, .024, .022), B, k=.008); p = V3(s * (.490 + .01 * q), .44, 1.24 + .28 * q); g.ei(Da, p, (.018, .022, .020), B, k=.008)
        for t, h_ in ((.2, .055), (.5, .070), (.8, .050)): p = V3(s * (.24 + .30 * t), .53 + .06 * t, .42 + .32 * t); w.teil(dorn(p, p + V3(s * .02, h_, -.03), .018, D, GOLDH, (0, .06, 0), 6, 3), C_)
        w.teil(reif((s * .557, .475, .83), (0, -.25, 1), .078, .044, .014, GOLD, 16), C_); w.teil(reif((s * .557, .475, .83), (0, -.25, 1), .082, .014, .013, LAPIS, 16, stoff='email', wulst=False), C_)
        for j in range(4):
            z = (.25, .05, -.15, -.35)[j]; dz = (.24, .06, -.13, -.34)[j]; a, b, e = V3(s * .28, .42, z * .9), V3(s * (.62, .68, .68, .62)[j], (.74, .80, .80, .74)[j], z + dz * .6), V3(s * (.88, 1.0, 1.0, .86)[j], .006, z + dz * 1.8); A, Kn = f'Leg{L}{j}', f'Knie{L}{j}'
            if j == 3: w.knochen(A, 'Body', a)
            P[A] = a; w.knochen(Kn, A, b); beinchen(w, A, Kn, tuple(e), None, (0, 1, 0)); m1 = a * .5 + b * .5 + V3(0, .03, 0); g.ei('Body', a, (.075, .06, .06), D, k=.02); g.kette(A, [(*a, .050), (*m1, .062), (*(a * .06 + b * .94), .040)], [T, H], sy=.85, k=.015); g.ei(Kn, b, .046, H, k=.01); t1 = b * .55 + e * .45; g.kette(Kn, [(*b, .038), (*(b * .75 + e * .25), .050), (*t1, .034)], T, sy=.85, k=.010); g.kette(Kn, [(*t1, .036), (*(b * .22 + e * .78), .026), (*e, .004)], D, k=.008)
            ax = norm(b - e); aus = norm(V3(s, .25, dz)); w.teil(reif(b * .55 + e * .45, ax, .040, .022, .010, GOLD, 10), Kn); w.teil(dorn(b, b + aus * .05 + V3(0, .06, 0), .020, D, GOLDH, (0, .08, 0), 5, 3), Kn)
            for q in (.22, .38): p0 = b * (1 - q) + e * q + aus * .03; w.teil(dorn(p0, p0 + aus * .045 + V3(0, -.02, 0), .010, D, GOLDH, (0, .06, 0), 4, 2), Kn)
    def pan(P): i, d, ho, cx = federn(P[:, 2] * 9 + .3, P[:, 0] * 9 + .5); return ho
    def fuge(P):
        x, y, z = P.T; f = np.abs(((z + .03 + .02 * np.cos(x * 6)) / .105) % 1 - .0); f = np.minimum(f, 1 - f); return maske(f, .16, .04) * maske(y, .40, .46) * maske(z, .04, .0) * maske(z, -.66, -.60) * maske(np.abs(x), .36, .32) * maske(y, .64, .62)
    def ruecken(P): x, y, z = P.T; return maske(np.maximum(glyphen(x / .26 + .5, (z - .06) / .24, ('skarab',)) * (np.abs(x) < .13), glyphen((np.abs(x) - .205) / .12 + .5, (z - .10) / .14, ('auge',)) * (np.abs(np.abs(x) - .205) < .06)) * maske(y, .53, .56) * (z > .05) * (z < .32), .3, .6)
    def mal(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 7, 9, 3); C = misch(C, B, .26 * maske(N[:, 1] + .35 * n, .65, 1.15)); C = misch(C, D, .75 * maske(-N[:, 1] + .3 * n, .25, .85)); C = misch(C, '#7a3a18', .55 * maske(S3.nz(P, 4, 21, 2), .15, .55) * maske(N[:, 1], .1, .5)); C = misch(C, D, .8 * fuge(P)); C = misch(C, '#3cf0b0', ruecken(P)); C = misch(C, GOLD, .9 * maske(np.abs((z + .03 + .02 * np.cos(x * 6)) / .105 % 1 - .26), .10, .05) * maske(y, .52, .56) * maske(z, -.03, -.06) * maske(z, -.62, -.58) * maske(np.abs(x), .27, .24)); C = misch(C, '#1c0e08', maske(z, 1.40, 1.54) * .8); d = np.linalg.norm(P - (st + V3(0, .0, .085)), axis=1); return misch(C, '#d6f05a', .85 * maske(np.abs(np.sin(np.arctan2(x, P[:, 1] - 1.62) * 3)), .35, .1) * maske(d, .155, .13) * maske(z, -.36, -.30))
    g.malen.append(mal)
    def sfein(P, g): n = S3.nz(P, 15, 3, 3); z_ = S3.zellen(P, 44, 5); k_ = np.clip(1 - z_[:, 0] * 2.0, 0, 1); return .0026 * k_ + .0012 * n - .009 * fuge(P) + .003 * ruecken(P), (.86 + .20 * k_ + .12 * n)[:, None]
    g.fein = sfein; g.glut = lambda P, C, N, g: lin('#38e8a4') * (.55 * ruecken(P))[:, None] + lin('#86d828') * (.6 * maske(np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1] - 1.62) * 3)), .35, .1) * maske(np.linalg.norm(P - (st + V3(0, .0, .085)), axis=1), .155, .13) * maske(P[:, 2], -.36, -.30))[:, None]; w.haut = 'leib'
    for i in range(5): a, b = sw[i], sw[i + 1]; ax = norm(b - a); r = (.135, .128, .120, .112, .102)[i]; w.teil(reif(a * .10 + b * .90, ax, r * .98, .030, .014, GOLD, 18, .92), f'Tail{i}'); o = norm(V3(0, 1, 0) - ax * ax[1]) if i < 1 else norm(np.cross(ax, [1, 0, 0])) * (-1 if np.cross(ax, [1, 0, 0]) @ V3(0, .3, -1) < 0 else 1); m = a * .5 + b * .5; [w.teil(dorn(m + o * r * .82 + V3(q * .055, 0, 0), m + o * (r + .065) + V3(q * .075, 0, 0) - ax * .02, .022, D, GOLDH, (0, .06, 0), 6, 3), f'Tail{i}') for q in (-1, 1)]
    gi = '#a8e83c'; w.teil(dorn(st + V3(0, -.075, .225), st + V3(0, -.245, .268), .034, '#7ad83a', '#f2ffc0', (0, 0, .03), 9, 5, 'email', .8), 'Sting', glut='#86d828'); w.teil(kugelteil(st + V3(0, .060, .095), (.055, .050, .070), gi, 12, 'email'), 'Sting', glut='#7ac824'); w.teil(kugelteil(st + V3(0, -.262, .270), .014, '#e8ffb0', 8, 'email'), 'Sting', glut='#a8f040'); w.teil(ringteil(st + V3(0, .055, .095), (0, 1, .1), .062, .011, GOLD, 18, 1.2), 'Sting')
    for s in (1, -1):
        w.teil(kugelteil((s * .050, .640, .390), .040, '#3cf0b0', 14, 'email'), 'Body', glut='#38e8a4'); w.teil(ringteil((s * .050, .632, .385), (s * .3, 1, .35), .040, .010, GOLD, 14), 'Body'); [w.teil(kugelteil((s * (.155 + .028 * i), .560 - .022 * i, .435 - .030 * i), .017, '#3cf0b0', 8, 'email'), 'Body', glut='#38e8a4') for i in range(3)]
        for i in range(4): p = V3(s * (.27 - .01 * i), .50, -.03 - .13 * i); w.teil(dorn(p, p + V3(s * .085, .045, -.045), .024, D, GOLDH, (0, .06, 0), 6, 3), 'Body')
    for i in range(5): z = -.03 - .105 * i; w.teil(dorn((0, .600 - .004 * i, z), (0, .665 - .006 * i, z - .045), .024, D, GOLDH, (0, .05, 0), 6, 3), 'Body')
    w.fokus((0, .55, .42), .28, 1.35); skorpion_bewegung(w); return w


# ------------------------------------------------------------------ Wüstenkobra
@wesen('SandCobra', 'Wüstenkobra')
def kobra():
    w = Wesen('SandCobra', 'Wüstenkobra', f'{ALT}/SandCobra.json', 1.85, (12500, 3600), 1024, 3, .035); T, D, H, B = '#c88a3c', '#6e3c18', '#ecc070', '#f8e6b4'; P = w.P; P['Tail0'] = V3(.42, .19, -.28); P['Neck0'] = V3(-.06, .55, .20)
    for s, L in LR: w.knochen('Haube' + L, 'Neck2', (s * .10, 1.62, .27))
    w.knochen('Zunge', 'Jaw', (0, 1.945, .50)); w.knochen('Zunge2', 'Zunge', (0, 1.940, .62), (120, 6, 1)); w.spitze = {'Zunge2': V3(0, 0, .10)}
    LI = [(.12, .055, -2.16, .012, 0), (-.02, .085, -1.98, .040, 0), (-.13, .105, -1.80, .062, 0), (-.29, .130, -1.45, .092, 0), (-.13, .150, -1.24, .108, 0), (.12, .160, -1.05, .122, 0), (.34, .170, -.70, .142, 0), (.445, .180, -.36, .160, 0), (.455, .185, .02, .172, 0), (.32, .190, .32, .180, 0), (.02, .195, .455, .184, 0), (-.29, .200, .33, .186, 0), (-.435, .205, .02, .186, 0), (-.32, .215, -.28, .184, 0), (-.04, .255, -.38, .180, 0), (.20, .330, -.26, .176, 0), (.29, .420, .0, .172, .1), (.17, .500, .215, .168, .35), (-.02, .600, .235, .162, .7), (-.075, .760, .175, .156, 1), (-.02, .960, .185, .150, 1), (.0, 1.20, .235, .144, 1), (0, 1.45, .270, .138, 1), (0, 1.70, .290, .128, 1), (0, 1.90, .310, .118, 1), (0, 2.02, .345, .110, 1)]
    A_ = spline([q[:3] for q in LI], 14); A_ = np.asarray(A_, float); u = np.linspace(0, len(LI) - 1, len(A_)); R_ = np.interp(u, range(len(LI)), [q[3] for q in LI]); auf = np.interp(u, range(len(LI)), [q[4] for q in LI]); T_ = norm(np.gradient(A_, axis=0)); S_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A_, axis=0), axis=1))]; rad = A_ * [1, 0, 1]; ob = norm(V3(0, 1, 0) * (1 - auf[:, None]) + V3(0, 0, -1) * auf[:, None]); ob = norm(ob - T_ * (ob * T_).sum(1, keepdims=True)); qu = np.cross(T_, ob)
    from scipy.spatial import cKDTree; kd = cKDTree(A_)
    def lage(P): j = kd.query(P)[1]; d = P - A_[j]; s = S_[j] + (d * T_[j]).sum(1); a = np.arctan2((d * qu[j]).sum(1), (d * ob[j]).sum(1)); return s, a, R_[j], j
    g = w.g('leib', 'schuppen', k=.02); idx = np.linspace(0, len(A_) - 1, 48).astype(int); Q = [(*A_[i], R_[i]) for i in idx]
    def kn(i): z, y, uu = A_[idx[i]][2], A_[idx[i]][1], u[idx[i]]; return ('Tail4' if uu < 2 else 'Tail3' if uu < 3.4 else 'Tail2' if uu < 4.8 else 'Tail1' if uu < 6.2 else 'Tail0' if uu < 7.6 else 'Body') if uu < 17.6 else ('Neck0' if y < .92 else 'Neck1' if y < 1.52 else 'Neck2')
    g.kette([kn(i) for i in range(len(Q) - 1)], Q, T, k=.010)
    # Haube
    for s, L in LR:
        Ha = 'Haube' + L; se = (s * 1.0, 0, -.28)
        g.kette(['Neck2', Ha, Ha, Ha, 'Neck2'], [(s * .06, 1.20, .235, .10), (s * .17, 1.38, .250, .155), (s * .235, 1.60, .255, .200), (s * .215, 1.80, .265, .165), (s * .10, 1.94, .285, .10)], [T], sx=1.0, sy=.24, seite=se, k=.05); g.kette(Ha, [(s * .26, 1.44, .215, .10), (s * .345, 1.62, .205, .105), (s * .30, 1.80, .225, .08)], T, sx=1.0, sy=.24, seite=(s, 0, -.45), k=.05)
    # Kopf
    g.ei('Head', (0, 2.065, .390), (.150, .098, .180), T); g.kette('Head', [(0, 2.070, .46, .108), (0, 2.045, .585, .072)], T, sx=1.20, sy=.80, k=.04); g.kette('Jaw', [(0, 1.965, .40, .080), (0, 1.962, .50, .066), (0, 1.970, .585, .044)], B, sx=1.35, sy=.55, k=.008); g.ei('Head', (0, 1.985, .50), (.090, .022, .115), '#a02c3c', None, .006, 1); hohl(g, '#a02c3c')
    for s in (1, -1): g.kette('Head', [(s * .045, 2.125, .555, .020), (s * .100, 2.140, .480, .030), (s * .130, 2.120, .380, .022)], H, k=.014); g.ei('Head', (s * .125, 2.015, .37), (.050, .055, .09), T, k=.03); g.ei('Head', (s * .030, 2.075, .645), (.010, .008, .012), D, None, .004, 1)
    def bau(P): s, a, r, j = lage(P); return np.where(P[:, 1] > 1.955, maske(P[:, 1], 2.020, 1.985), np.where(P[:, 1] > 1.18, maske(P[:, 2] - np.interp(P[:, 1], [1.2, 1.5, 1.7, 1.9, 2.0], [.235, .27, .285, .31, .40]), .010, .040), maske(np.abs(a), 2.05, 2.35))), s, a, r
    def auge_(P): x, y, z = P.T; q = np.abs(x); return np.maximum(glyphen((q - .245) / .30 + .5, (y - 1.50) / .28, ('auge',)) * (np.abs(q - .245) < .15), 0) * maske(z, .24, .20)
    def muster(P):
        b, s, a, r = bau(P); ri = maske(np.abs((s / .235) % 1 - .5), .20, .15); x, y, z = P.T; q = np.abs(x); ha = maske(q, .13, .16) * maske(y, 1.24, 1.30) * maske(y, 2.02, 1.985); return b, s, a, r, ri, ha
    def mal(P, C, N, g):
        b, s, a, r, ri, ha = muster(P); x, y, z = P.T; n = S3.nz(P, 6, 9, 3); C = misch(C, H, .45 * maske(N[:, 1] + .3 * n, .4, 1)); kopf = maske(y, 1.96, 2.02); C = misch(C, D, .88 * ri * (1 - b) * (1 - ha) * (1 - kopf)); C = misch(C, GOLD, .85 * linie(np.abs((s / .235) % 1 - .5), .215, .035) * (1 - b) * (1 - ha) * (1 - kopf)); q = np.abs(x); vo = maske(z, .245, .285)
        C = misch(C, B, .92 * b * (1 - ha * (1 - vo))); C = misch(C, '#d89a4c', .5 * b * maske(np.abs((s / .058) % 1 - .5), .36, .5)); hb = ha * (1 - vo * .0); st = np.sin(np.arctan2(q - .10, y - 1.36) * 26); C = misch(C, LAPIS, .92 * hb * maske(st, -.1, .1)); C = misch(C, TUERKIS, .92 * hb * maske(-st, -.1, .1)); C = misch(C, GOLD, hb * maske(np.abs(st), .30, .12)); C = misch(C, GOLD, .95 * hb * maske(np.sqrt(((q - .245) / .165) ** 2 + ((y - 1.63) / .175) ** 2), 1.10, 1.0) * (1 - vo) * 0 + 0 * q)
        hi = maske(z, .245, .215); C = misch(C, GOLD, auge_(P) * hi); C = misch(C, KARNEOL, .9 * hb * vo * maske(np.sqrt(((q - .245) / .060) ** 2 + ((y - 1.64) / .080) ** 2), 1.05, .92)); C = misch(C, GOLD, .95 * hb * vo * linie(np.sqrt(((q - .245) / .060) ** 2 + ((y - 1.64) / .080) ** 2), 1.18, .16))
        d = np.linalg.norm((P - [0, 2.078, .505]) * [1, 1.6, .8] * [1, 1, 1] - np.c_[np.sign(x) * .098, 0 * x, 0 * x], axis=1); C = misch(C, '#2a1410', .9 * maske(d, .066, .050)); C = misch(C, D, .7 * maske(np.abs(q - .055 - .35 * (.50 - z)), .018, .008) * maske(N[:, 1], .4, .7) * kopf * maske(z, .60, .55)); return misch(C, '#7a2434', .85 * maske(np.abs(y - 2.000 + (z - .5) * .05), .010, .004) * maske(z, .42, .47))
    g.malen += [mal, hohlfarbe(.008)]
    def kfein(P, g):
        b, s, a, r, ri, ha = muster(P); n = np.maximum(np.round(TAU * r / .040), 6); i, d, ho, cx = federn(s / .036, a / TAU * n); kopf = maske(P[:, 1], 1.96, 2.02); b = b * (1 - ha); qu_ = np.abs((s / .058) % 1); h = (1 - b) * (.0062 * ho + .0016 * maske(np.abs(cx), .10, .02)) + b * .0085 * qu_; z_ = S3.zellen(P, 24, 5); h = h * (1 - kopf) + kopf * .0045 * np.clip(1.2 - z_[:, 0] * 1.8, 0, 1); return h, ((1 - b) * (.70 + .38 * ho) + b * (.84 + .20 * qu_))[:, None]
    g.fein = kfein; g.glut = lambda P, C, N, g: lin('#d08a20') * (.35 * auge_(P) * maske(P[:, 2], .245, .215) * maske(P[:, 1], 1.3, 1.35))[:, None]; w.haut = 'leib'
    for s in (1, -1):
        w.auge('Head', (s * .108, 2.085, .500), .032, (s * .88, .22, .42), '#ffb020', '#120608', '#ffdf70', gross=1.35, pup=.80, schlitz=.26, glut='#c86a10', form=(1.15, 1), licht=True)
        w.teil(dorn((s * .052, 2.000, .585), (s * .050, 1.905, .575), .014, '#fff4dc', '#ffffff', (0, 0, -.12), 8, 5, 'weiss'), 'Head'); w.teil(kugelteil((s * .050, 1.900, .576), .008, '#c8f05a', 7, 'email'), 'Head', glut='#90d030'); [w.teil(dorn((s * (.085 + .010 * i), 1.998, .53 - .055 * i), (s * (.085 + .010 * i), 1.972, .53 - .055 * i), .006, '#fff4dc', '#ffffff', n=5, seg=2, stoff='weiss'), 'Head') for i in range(3)]; [w.teil(dorn((s * (.050 + .014 * i), 1.985, .57 - .05 * i), (s * (.050 + .014 * i), 2.008, .568 - .05 * i), .006, '#fff4dc', '#ffffff', n=5, seg=2, stoff='weiss'), 'Jaw') for i in range(3)]
        w.teil(rohr([(s * .002, 1.940, .62), (s * .010, 1.940, .67), (s * .030, 1.948, .725)], [.0062, .0055, .001], 6, 'weiss', '#c02844'), 'Zunge2')
    w.teil(rohr([(0, 1.945, .46), (0, 1.942, .54), (0, 1.940, .625)], .0072, 7, 'weiss', '#c02844'), 'Zunge')
    # Goldschmuck: Stirnreif mit Sonnenscheibe, Halsreife, Schwanzringe
    w.teil(scheibe((0, 2.185, .415), (0, .25, 1), .058, .014, GOLDH), 'Head', glut='#7a4a10'); w.teil(ringteil((0, 2.185, .415), (0, .25, 1), .062, .010, GOLD, 22), 'Head'); [w.teil(dorn((s * .050, 2.140, .415), (s * .085, 2.245, .395), .016, GOLD, GOLDH, (s * .20, 0, 0), 8, 5, 'metall'), 'Head') for s in (1, -1)]; m0, m1 = stein((0, 2.150, .490), (0, .75, .65), (0, 0, 1), .024, .034, .016, KARNEOL, GOLD); w.teil(m0, 'Head', glut='#8a2410'); w.teil(m1, 'Head')
    for y, kn_, c in ((1.04, 'Neck1', LAPIS), (1.115, 'Neck1', TUERKIS)): j = int(np.argmin(np.abs(A_[:, 1] - y) + 9 * (u < 18))); w.teil(reif(A_[j], T_[j], R_[j] * 1.02, .040, .016, GOLD, 24), kn_); w.teil(reif(A_[j], T_[j], R_[j] * 1.05, .014, .016, c, 24, stoff='email', wulst=False), kn_)
    j = int(np.argmin(np.abs(A_[:, 1] - 1.078) + 9 * (u < 18))); m0, m1 = stein(A_[j] + V3(0, 0, R_[j] * 1.05), (0, .1, 1), (0, 1, 0), .036, .050, .022, MAG, GOLD); w.teil(m0, 'Neck1', glut='#48e8d4'); w.teil(m1, 'Neck1')
    for uu, kn_ in ((1.6, 'Tail4'), (1.15, 'Tail4'), (3.0, 'Tail3'), (5.6, 'Tail1')): j = int(np.argmin(np.abs(u - uu))); w.teil(reif(A_[j], T_[j], R_[j] * 1.03, .034, .011, GOLD, 16), kn_)
    p = A_[0]; w.teil(dorn(p + V3(-.02, .004, .03), p + V3(.05, .02, -.06), .022, GOLD, GOLDH, (0, .05, 0), 8, 4, 'metall'), 'Tail4')
    w.fokus((0, 2.05, .46), .22, 1.5); kobra_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#c89a50', auf=42))
