"""Gegner des Höllenschlunds, Paket B: Glutkobra (EmberCobra) und Sonnenauge (SolarWatcher).
Trefferzeiten im Clip: Kobra 0,84 s (Ausholen 0,70 × 1,2), Sonnenauge 0,96 s (0,80 × 1,2). Die Glutkugel wartet im Inneren und kommt erst beim Angriff zum Vorschein."""
import mimik
import os, numpy as np
from numba import njit, prange
from scipy.interpolate import PchipInterpolator as Pc
import sdfn as S3
from wesen import Wesen, V3, quats, rm
from wteile import *
from bewegung import posen, leer, sin, cos
import formen as fo
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
SW, SWH, ROTT, ROTH, AU, AUH, AUD, GL, GLH = '#1b1620', '#4a3d52', '#8e1216', '#d42a1a', '#e8a838', '#ffdc7c', '#a8641c', '#ff6a1c', '#ffd060'
glocke = lambda p, m, b: np.exp(-((p - m) / b) ** 2)
heiss = lambda k=1.0, a=.10, b=.45: (lambda P, N, C: C * k * maske(C[:, 0] - 1.6 * C[:, 2] - .10, a, b)[:, None])   # leuchtet nur, wo die Farbe nach Glut aussieht


def farblauf(stufen, t): x = [a for a, _ in stufen]; c = np.array([lin(b) for _, b in stufen]); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], 1)


# ------------------------------------------------------------------ Schlangenleib: Mittellinie mit Bauchrichtung
@njit(parallel=True, fastmath=True)
def _bahn(P, C, R, B, V, o):
    for i in prange(len(P)):
        best = 1e9
        for j in range(len(C) - 1):
            ax, ay, az = C[j + 1, 0] - C[j, 0], C[j + 1, 1] - C[j, 1], C[j + 1, 2] - C[j, 2]; l2 = ax * ax + ay * ay + az * az; x, y, z = P[i, 0] - C[j, 0], P[i, 1] - C[j, 1], P[i, 2] - C[j, 2]; t = (x * ax + y * ay + z * az) / l2; t = 0.0 if t < 0 else 1.0 if t > 1 else t
            x -= t * ax; y -= t * ay; z -= t * az; d = np.sqrt(x * x + y * y + z * z); e = d - (R[j] + (R[j + 1] - R[j]) * t)
            if e < best:
                best = e; l = np.sqrt(l2); ax /= l; ay /= l; az /= l; bx, by, bz = B[j, 0] + (B[j + 1, 0] - B[j, 0]) * t, B[j, 1] + (B[j + 1, 1] - B[j, 1]) * t, B[j, 2] + (B[j + 1, 2] - B[j, 2]) * t; q = bx * ax + by * ay + bz * az; bx -= q * ax; by -= q * ay; bz -= q * az; n = np.sqrt(bx * bx + by * by + bz * bz) + 1e-9; bx /= n; by /= n; bz /= n
                cx, cy, cz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx; o[i, 0] = V[j] + (V[j + 1] - V[j]) * t; o[i, 1] = np.arctan2(x * cx + y * cy + z * cz, x * bx + y * by + z * bz); o[i, 2] = e; o[i, 3] = j + t


class Bahn:
    def __init__(s, C, R, B, spalten=22, streck=1.45):
        s.C, s.R = np.asarray(C, float), np.asarray(R, float); T = np.gradient(s.C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); s.T = T; B = np.asarray(B, float); B = B - T * (B * T).sum(1, keepdims=True); s.B = B / np.linalg.norm(B, axis=1, keepdims=True); d = np.linalg.norm(np.diff(s.C, axis=0), axis=1); s.L = np.r_[0, np.cumsum(d)]; rm_ = (s.R[1:] + s.R[:-1]) / 2; s.V = np.r_[0, np.cumsum(d / (streck * TAU * rm_ / spalten))]; s.n = spalten
    def __call__(s, P): o = np.empty((len(P), 4)); _bahn(np.ascontiguousarray(P, np.float64), s.C, s.R, s.B, s.V, o); return o[:, 0], o[:, 1], o[:, 2], o[:, 3]
    def ort(s, j, rad=0.0):
        """Punkt auf der Oberfläche bei Knoten j (Kommazahl); rad = Winkel ab Bauchseite. Rückgabe Punkt, Normale, Richtung zum Kopf."""
        i = int(min(j, len(s.C) - 2)); f = j - i; l = lambda A: A[i] * (1 - f) + A[i + 1] * f; T = norm(l(s.T)); B = l(s.B); B = norm(B - T * (B @ T)); Q = np.cross(T, B); n = B * np.cos(rad) + Q * np.sin(rad); return l(s.C) + n * l(s.R[:, None])[0], n, T


def raute(u, v):
    """Rautenschuppen: u Spalten, v Reihen (zum Kopf hin wachsend). Höhe 0…1, Kennzahl."""
    p, q = u + v, u - v; a, b = p % 1 - .5, q % 1 - .5; m = .5 - np.maximum(np.abs(a), np.abs(b)); k = np.clip(m / .13, 0, 1) ** .6; ent = a - b; seit = np.abs(a + b); return np.clip(k * (.62 - .30 * ent) + .16 * k * np.clip(1 - seit * 2.6, 0, 1), 0, 1), np.abs(np.sin(np.floor(p) * 12.9898 + np.floor(q) * 78.233) * 43758.5453) % 1


def kobrabahn():
    K = np.array([(-4.6, .735, .078, .070), (-4.3, .650, .112, .110), (-3.9, .612, .150, .148), (-3.4, .605, .172, .170), (-3.0, .600, .178, .176), (-2.6, .585, .240, .178), (-2.3, .535, .355, .178), (-2.0, .470, .455, .178), (-1.6, .435, .485, .177), (-1.2, .420, .495, .177), (-.9, .390, .510, .177), (-.6, .330, .550, .176), (-.3, .250, .610, .174), (-.06, .200, .665, .172)]); th = np.linspace(-4.6, -.06, 44); f = [Pc(K[:, 0], K[:, i])(th) for i in (1, 2, 3)]; zz = .10; kreis = lambda t, r_, y: (r_ * np.sin(t * np.pi), y, zz + r_ * np.cos(t * np.pi))
    schw = [(*kreis(-4.98, .62, .50), .010), (*kreis(-4.94, .70, .385), .022), (*kreis(-4.88, .765, .25), .034), (*kreis(-4.80, .785, .135), .046), (*kreis(-4.70, .770, .085), .058)]; ring = [(*kreis(t, a, b), c) for t, a, b, c in zip(th, *f)]; hals = [(0, .78, .300, .168), (0, .91, .235, .160), (0, 1.05, .135, .151), (0, 1.19, .055, .143), (0, 1.33, .020, .137), (0, 1.45, .045, .130), (0, 1.54, .115, .118)]
    A = np.array(schw + ring + hals); n0, n1 = len(schw), len(schw) + len(ring); w = np.clip((np.arange(len(A)) - (n1 - 9)) / 10, 0, 1)[:, None]; B = np.array([0, -1.0, 0]) * (1 - w) + np.array([0, .0, 1.0]) * w; aussen = np.stack([A[:, 0], 0 * A[:, 0], A[:, 2] - zz], 1); aussen /= np.linalg.norm(aussen, axis=1, keepdims=True) + 1e-9; B[:n0 - 1] = aussen[:n0 - 1] * .8 + [0, -.6, 0]; return A, B, n0, n1, th


@wesen('EmberCobra', 'Glutkobra')
def kobra():
    w = Wesen('EmberCobra', 'Glutkobra', f'{ALT}/EmberCobra.json', 1.9, (12000, 3900), 1024, 2, 0.014); w.clips = {}; r = S.rng; A, B, n0, n1, th = kobrabahn(); bahn = Bahn(A[:, :3], A[:, 3], B); w.bahn = bahn
    for k, v in dict(Root=(0, 0, 0), Body=(0, .660, .300), Head=(0, 1.500, .085), Jaw=(0, 1.500, .150)).items(): w.P[k] = V3(*v)
    ein = lambda n, vor, e, p: (w.K.insert(w.K.index(vor), n), w.E.__setitem__(n, e), w.P.__setitem__(n, V3(*p)))
    ein('Hals1', 'Wing-1', 'Body', (0, .860, .250)); ein('Hals2', 'Wing-1', 'Hals1', (0, 1.130, .085)); w.E['Head'] = 'Hals2'
    for s in (1, -1): w.E[f'Wing{s}'] = 'Hals2'; w.P[f'Wing{s}'] = V3(s * .085, 1.24, .025)
    rk = np.array([-4.35, -3.8, -3.3, -2.8, -2.3, -1.75, -1.2, -.7, -.22]); w.rk = rk
    for i, t in enumerate(rk): j = n0 + np.interp(t, th, np.arange(len(th))); w.knochen(f'Ring{i}', 'Root', bahn.ort(j)[0] * 0 + np.array([np.interp(j, np.arange(len(A)), A[:, k]) for k in range(3)]))
    w.knochen('Schwanz0', 'Ring0', A[n0 - 1, :3]); w.knochen('Schwanz1', 'Schwanz0', A[2, :3]); w.knochen('Zunge0', 'Jaw', (0, 1.468, .230)); w.knochen('Zunge1', 'Zunge0', (0, 1.462, .400)); w.knochen('Glut', 'Head', (0, 1.560, .100)); w.knochen('Kette1', 'Hals1', (0, .775, .470), (60, 5, 3)); w.knochen('Kette2', 'Kette1', (0, .690, .480), (55, 5, 3)); w.spitze = {'Kette2': V3(0, -.10, 0)}
    g = w.g('leib', 'schuppen', k=.05, vox=.0135); kn = []
    for j in range(len(A) - 1): kn.append('Schwanz1' if j < 2 else 'Schwanz0' if j < n0 - 1 else f'Ring{np.abs(rk - th[j - n0]).argmin()}' if j < n1 - 1 else ('Body', 'Body', 'Hals1', 'Hals1', 'Hals2', 'Hals2', 'Head')[min(j - n1 + 1, 6)])
    L = [tuple(a) for a in A]
    for j in range(len(A) - 1): g.kette(kn[j], [L[j], L[j + 1]], SW, k=.012 if j < n1 - 4 else .05, zieh=1.0 if j < n1 - 2 else 2.2 if kn[j] != 'Head' else 1.3)
    for s in (1, -1):   # Nackenschild
        W = f'Wing{s}'; g.ei(W, (s * .235, 1.300, -.020), (.300, .430, .042), ROTT, (0, -s * 16, -s * 7), .07); g.ei(W, (s * .170, 1.050, .010), (.190, .260, .045), ROTT, (0, -s * 12, s * 16), .07); g.kette(W, [(s * .13, 1.63, -.02, .030), (s * .36, 1.64, .030, .026), (s * .515, 1.42, .065, .024), (s * .500, 1.20, .062, .022), (s * .36, .98, .045, .020), (s * .17, .83, .060, .016)], SW, k=.035)
    # Kopf: breiter Keil mit Backenmuskeln, Brauenwulst, offenem Rachen
    H = '#2a2230'; g.ei('Head', (0, 1.595, .170), (.160, .100, .190), H); g.kette('Head', [(0, 1.590, .240, .122), (0, 1.565, .390, .096), (0, 1.545, .485, .070)], H, sx=1.18, sy=.80, k=.05); g.kette('Head', [(0, 1.655, .20, .045), (0, 1.625, .47, .030)], H, k=.04)
    for s in (1, -1):
        g.ei('Head', (s * .118, 1.560, .125), (.080, .080, .140), H, (0, s * 10, 0), .04); g.kette('Head', [(s * .050, 1.652, .400, .022), (s * .118, 1.688, .300, .034), (s * .172, 1.700, .160, .022), (s * .190, 1.715, .060, .008)], H, k=.018); g.kette('Head', [(s * .062, 1.505, .475, .026), (s * .118, 1.512, .330, .032), (s * .150, 1.500, .160, .034)], H, k=.022); g.ei('Head', (s * .040, 1.588, .535), (.022, .016, .020), H, k=.018)
    g.ei('Head', (0, 1.462, .340), (.100, .052, .260), ROTT, k=.015, op=1)
    g.kette('Jaw', [(0, 1.470, .130, .090), (0, 1.425, .300, .072), (0, 1.408, .435, .050)], H, sx=1.45, sy=.55, k=.022)
    for s in (1, -1): g.kette('Jaw', [(s * .125, 1.470, .150, .036), (s * .095, 1.440, .320, .026), (s * .040, 1.428, .455, .020)], H, k=.016)
    def zonen(P):
        x, y, z = P.T; n = np.abs(x); kopf = maske(1.18 - np.sqrt((x / .235) ** 2 + ((y - 1.565) / .165) ** 2 + ((z - .255) / .315) ** 2), .0, .16); haube = maske(n, .135, .175) * maske(y, .80, .86) * maske(z, .135, .10) * (1 - kopf); return kopf, haube
    def schuppe(P, g=None):
        v, ph, d, j = bahn(P); kopf, hb = zonen(P); h1, id1 = raute(ph / TAU * bahn.n, v); bauch = maske(-np.abs(ph), -.98, -.86) * maske(j, 0, 6); f = (v * .62) % 1; hq = np.clip(f / .10, 0, 1) ** .5 * (1 - .55 * f) * np.clip((1 - f) / .05, 0, 1); h2, id2 = raute(P[:, 0] / .058 + 40, P[:, 1] / .082); z = S3.zellen(P * [1, 1, .8], 19, 5); h3 = np.clip((z[:, 1] - z[:, 0]) * 2.6, 0, 1) ** .5 * .8 + .2 * z[:, 2]
        h = h1 * (1 - bauch) + hq * bauch; i = id1 * (1 - bauch) + .5 * bauch; h = h * (1 - hb) + h2 * .75 * hb; i = i * (1 - hb) + id2 * hb; h = h * (1 - kopf) + h3 * kopf; i = i * (1 - kopf) + .5 * kopf; return h, i, v, ph, j, bauch * (1 - hb) * (1 - kopf), hb, kopf
    def fein(P, g): h, i, *_, hb, kopf = schuppe(P); return (.0105 * (1 - .45 * hb) * (1 - .35 * kopf)) * h + .002 * S3.nz(P, 6, 3, 2), (.60 + .46 * h + .16 * (i - .5))[:, None]
    g.fein = fein
    def schildmuster(P):   # Vorderseite: Rippen und Glutauge
        q = np.abs(P[:, 0]); y = P[:, 1]; a = np.arctan2(y - 1.02, q - .02); ri = np.abs(np.sin(a * 11)); d = np.abs(q - .305) / .105 + np.abs(y - 1.335) / .205; rand = np.sqrt(((q - .235) / .30) ** 2 + ((y - 1.30) / .43) ** 2); return q, y, ri, d, rand
    def malen(P, C, N, g):
        h, i, v, ph, j, bauch, hb, kopf = schuppe(P); x, y, z = P.T; n = S3.nz(P, 5, 9, 3); s_ = np.interp(j, np.arange(len(bahn.L)), bahn.L); b = np.abs((s_ / .47) % 1 - .5) * 2 + .30 * np.cos(ph) + .05 * n; band = maske(-b, -.42, -.36) * maske(j, 3, 6); gold = maske(-np.abs(b - .43), -.050, -.022) * maske(j, 3, 6); nack = maske(y, .84, .98) * maske(j, n1 - 2, n1 - 1) * (1 - kopf); band = band * (1 - nack); gold = gold * (1 - nack); wr = np.abs(x) / (.040 + .034 * np.abs(np.cos(y * 21))); nr = nack * maske(-N[:, 2], -.05, .25)
        C = misch(lin(SW) * np.ones((len(P), 1)), SWH, .75 * h ** 3 * (.5 + i)); C = misch(C, '#2f1a3c', .5 * maske(n, .1, .8)); C = misch(C, ROTT, band * (.75 + .25 * i)); C = misch(C, ROTH, band * .5 * maske(h, .55, .95)); C = misch(C, AU, gold * (.35 + .65 * h)); C = misch(C, ROTT, nr * maske(-wr, -1.05, -.92)); C = misch(C, ROTH, .7 * nr * maske(-wr, -.60, -.42)); C = misch(C, AU, .9 * nr * maske(-np.abs(wr - 1.12), -.16, -.08)); u = farblauf([(0, '#6a1a10'), (.35, '#c2451a'), (.75, '#f08a2c'), (1, '#ffb04a')], np.clip(h * .75 + .25 * maske(y, .5, 1.3) - .1 * np.abs(ph), 0, 1)); C = C * (1 - bauch[:, None]) + u * bauch[:, None]
        q, y_, ri, d, rand = schildmuster(P); vorn = maske(N[:, 2], -.15, .15); F = farblauf([(0, '#c6281a'), (.5, '#9a1418'), (.85, '#4a0c14'), (1, SW)], np.clip(rand + .06 * n, 0, 1)); F = misch(F, '#e8551c', .55 * maske(ri, .72, .98) * maske(rand, .98, .5)); F = misch(F, SW, .55 * maske(-ri, -.22, -.05) * maske(rand, .25, .5)); F = misch(F, SW, maske(-d, -1.30, -1.18)); F = misch(F, AU, maske(-np.abs(d - 1.18), -.075, -.035)); F = misch(F, '#ff7a1c', maske(-d, -.92, -.80)); F = misch(F, '#ffe890', maske(-d, -.52, -.38)); F = misch(F, SW, maske(-d, -.20, -.14)); F = misch(F, AU, maske(-np.abs(rand - .93), -.040, -.018)); H_ = misch(misch(lin(SW) * np.ones((len(P), 1)), SWH, .8 * h ** 2), ROTT, .8 * maske(-np.abs(d - 1.0), -.32, -.24)); H_ = misch(H_, AU, maske(-np.abs(d - 1.33), -.060, -.03)); H_ = misch(H_, '#ff8a2c', maske(-d, -.32, -.24)); C = C * (1 - hb[:, None]) + (F * (.72 + .4 * h[:, None]) * vorn[:, None] + H_ * (1 - vorn[:, None])) * hb[:, None]
        K = misch(lin('#231c2a') * np.ones((len(P), 1)), '#57485e', .55 * h ** 2); q = np.abs(x); K = misch(K, ROTT, .9 * maske(-np.abs(q - (.045 + .25 * np.clip(.45 - z, 0, 1) * .55)), -.026, -.014) * maske(N[:, 1], .2, .6)); K = misch(K, ROTH, .7 * maske(-np.abs(y - 1.505 - .02 * n), -.035, -.015) * maske(N[:, 1], .5, -.1)); K = misch(K, '#c8601c', .75 * maske(-y, -1.425, -1.395) * maske(z, .1, .2)); mund = np.maximum(maske(-N[:, 1], .25, .6) * maske(-y, -1.545, -1.53) * maske(y, 1.47, 1.49), maske(N[:, 1], .25, .6) * maske(-y, -1.472, -1.462)) * maske(-q, -.108, -.092) * maske(z, .12, .17); K = misch(K, farblauf([(0, '#ff8a2c'), (.4, '#b02418'), (1, '#5a0c18')], np.clip((z - .10) / .32, 0, 1)), mund); K = misch(K, '#08060a', maske(-np.linalg.norm((np.c_[q, y, z] - [.044, 1.592, .553]), axis=1), -.018, -.011))
        K = misch(K, '#0a0608', maske(-np.linalg.norm((np.c_[q, y, z] - [.128, 1.625, .330]) * [.9, 1.5, .8], axis=1), -.072, -.05)); return C * (1 - kopf[:, None]) + K * kopf[:, None]
    g.malen.append(malen)
    def glut(P, C, N, g):
        h, i, v, ph, j, bauch, hb, kopf = schuppe(P); x, y, z = P.T; q, y_, ri, d, rand = schildmuster(P); vorn = maske(N[:, 2], -.15, .15); E = lin('#ff6a18') * ((1 - maske(h, .10, .40)) * bauch * maske(y, .55, .95))[:, None]; E = E + lin('#ff9a30') * (.40 * bauch * maske(y, .9, 1.35) * h)[:, None]; s_ = np.interp(j, np.arange(len(bahn.L)), bahn.L); b = np.abs((s_ / .47) % 1 - .5) * 2 + .30 * np.cos(ph); E = E + lin('#ff3208') * (.8 * (1 - maske(h, .12, .45)) * maske(-b, -.36, -.28) * (1 - bauch) * (1 - hb) * (1 - kopf))[:, None]
        E = E + C * (hb * vorn * (.95 * maske(-d, -.92, -.80) * (1 - maske(-d, -.20, -.14)) + .30 * maske(ri, .72, .98) * maske(rand, .95, .5)) + hb * (1 - vorn) * .8 * maske(-d, -.32, -.24))[:, None]; E = E + C * (.9 * kopf * maske(C[:, 0] - 1.6 * C[:, 2], .3, .7) * maske(-np.abs(x), -.1, -.08) * maske(-np.abs(y - 1.5), -.05, -.03))[:, None]; return E
    g.glut = glut
    for s in (1, -1):   # Augen, Hörner, Zähne, Dornen am Schildrand
        p = V3(s * .124, 1.632, .318); w.auge('Head', p, .046, (s * .80, .16, .58), '#ff8a1c', '#120404', '#ffe070', gross=1.7, pup=.42, schlitz=.30, form=(1.18, .82), neig=20, platt=.8, glut='#ffb030'); w.lid(g, 'Head', p, .046, (s * .80, .16, .58), H, .74, 24, k=.006, form=(1.2, .9), dick=1.12)
        w.teil(fo.horn([(s * .105, 1.665, .100), (s * .160, 1.755, -.005), (s * .215, 1.835, -.130), (s * .225, 1.905, -.275), (s * .190, 1.945, -.385)], .042, (SW, '#3a1c20', '#a8341c', '#ffb850'), 9, seg=3), 'Head', glut=heiss(.9)); w.teil(fo.horn([(s * .165, 1.575, .070), (s * .255, 1.575, -.045), (s * .310, 1.615, -.160), (s * .315, 1.670, -.250)], .028, (SW, '#3a1c20', '#a8341c', '#ffb850'), 7, seg=3), 'Head', glut=heiss(.9)); w.teil(reif((s * .150, 1.740, .012), (s * .55, .86, -.95), .037, .030, .010, AU, 11), 'Head')
        w.teil(dorn((s * .066, 1.520, .455), (s * .062, 1.372, .418), .0175, '#efe0bc', '#fffaf0', (0, 0, .14), 8, 5, 'knochen', .7), 'Head'); w.teil(reif((s * .066, 1.503, .452), (0, 1, .1), .0165, .018, .006, AU, 9), 'Head'); [w.teil(dorn((s * x, 1.512, z), (s * x * .97, 1.512 - l, z - .010), .008, '#efe0bc', '#fffaf0', (0, 0, .1), 5, 2, 'knochen'), 'Head') for x, z, l in ((.098, .390, .040), (.115, .330, .036), (.128, .270, .032))]; [w.teil(dorn((s * x, 1.440, z), (s * x * .98, 1.440 + l, z - .006), .0085, '#efe0bc', '#fffaf0', (0, 0, .1), 5, 2, 'knochen'), 'Jaw') for x, z, l in ((.046, .452, .055), (.076, .390, .030), (.092, .330, .028))]
        for q, (x, y, z, dx, dy, l) in enumerate(((.270, 1.690, .000, .30, .95, .125), (.410, 1.600, .035, .72, .70, .150), (.505, 1.450, .060, .97, .24, .165), (.520, 1.290, .062, .98, -.18, .150), (.455, 1.120, .055, .85, -.52, .125), (.345, .975, .045, .70, -.71, .095))): p = V3(s * x, y, z); d = norm(V3(s * dx, dy, .28)); w.teil(dorn(p - d * .02, p + d * l, .026, SW, '#ffb040' if q % 2 == 0 else '#e8521c', (0, .06, .06), 6, 4, 'horn'), f'Wing{s}', glut=heiss(.8)); w.teil(reif(p + d * .018, d, .023, .018, .008, AU, 6, 1.0, 'metall', False), f'Wing{s}')
        for t in (.0, .55, 1.0): p = V3(s * (.150 + .020 * t), 1.545 - .02 * t, .10 - .07 * t); d = norm(V3(s * .8, -.25 - .3 * t, -.75)); w.teil(dorn(p, p + d * (.10 - .02 * t), .016, SW, '#e8521c', (0, .05, 0), 5, 3, 'horn'), 'Head', glut=heiss(.8))
    for i, j in enumerate(np.linspace(n0 + 9, len(A) - 3.2, 24)):   # Rückenkamm aus Vulkanglas mit glühenden Spitzen
        p, n, T = bahn.ort(j, np.pi); l = (.085 + .055 * np.sin(i * 1.7) ** 2) * (1.25 if j > n1 else 1); hals = 'Body' if j < n1 + 1 else 'Hals1' if j < n1 + 3 else 'Hals2'; w.teil(dorn(p - n * .02, p + norm(n * .85 - T * .55) * l, .026, '#241c30', '#ff7a24' if i % 2 else '#c8341c', tuple(n * .06), 5, 3, 'obsidian', .8), hals if j > n1 - 2 else None, anker=p, glut=heiss(.8))
    a, b = stein((0, 1.682, .300), (0, .95, .32), (0, -.3, .95), .034, .060, .024, '#ff8a2c', AU); w.teil(a, 'Head', glut='#ff7a1c'); w.teil(b, 'Head')
    for s in (1, -1): w.teil(blatt3((s * .020, 1.690, .250), (s * .45, .45, -.8), (0, .9, .4), .150, .045, AUD, AUH, 'lanze', 4, .25, -.10, .05, 'metall'), 'Head'); w.teil(blatt3((s * .012, 1.665, .365), (s * .30, .06, .95), (0, 1, .2), .085, .030, AUD, AUH, 'lanze', 3, .25, .15, .05, 'metall'), 'Head')
    # Eiserner Halsreif mit Goldrand, Glutstein und gesprengter Kette
    c, T = V3(0, .825, .268), norm(V3(0, .92, -.40)); R = .174; w.teil(reif(c, T, R, .082, .020, '#5a5262', 30, 1.0, 'eisen', False), 'Hals1'); [w.teil(reif(c + T * k, T, R, .018, .032, AU, 30, 1.0, 'metall', False), 'Hals1') for k in (-.040, .040)]; X, Z = V3(1, 0, 0), np.cross(V3(1, 0, 0), T)
    for i in range(10):
        a_ = TAU * (i + .5) / 10; d = Z * np.cos(a_) + X * np.sin(a_); w.teil(dorn(c + d * (R + .010), c + d * (R + .075), .017, '#6a6272', '#c8c0d0', (0, 0, 0), 5, 2, 'eisen'), 'Hals1')
    d = Z * (1 if Z[2] > 0 else -1); a, b = stein(c + d * (R + .024), d, T, .034, .044, .022, '#ff8a2c', AU); w.teil(a, 'Hals1', glut='#ff7a1c'); w.teil(b, 'Hals1')
    for i, (kn_, y, q) in enumerate((('Kette1', .748, 0), ('Kette1', .700, 90), ('Kette2', .652, 0), ('Kette2', .606, 90))): w.teil(rohr([(np.cos(t) * .020, np.sin(t) * .032, 0) for t in np.arange(11) * TAU / 10], .0075, 6, 'eisen', '#8a8294', geschlossen=True).r(0, q, 0).t(0, y, .492 - .004 * i), kn_)
    # Zunge, Glutkugel, Schwanzrassel
    zu = '#e8301c'; w.teil(rohr([(0, 1.468, .215), (0, 1.466, .300), (0, 1.463, .400)], lambda t: .0135 - .002 * t, 6, 'weiss', zu).s_(1.5, 1, 1), 'Zunge0', glut='#5a0c04'); w.teil(rohr([(0, 1.463, .395), (0, 1.462, .470), (0, 1.463, .520)], lambda t: .0115 - .002 * t, 6, 'weiss', '#ff4a1c').s_(1.5, 1, 1), 'Zunge1', glut='#8a1c06')
    for s in (1, -1): w.teil(rohr(spline([(s * .003, 1.463, .512), (s * .020, 1.466, .560), (s * .046, 1.482, .610)], 3), lambda t: .0085 - .006 * t, 5, 'weiss', '#ff8a2c'), 'Zunge1', glut='#c84a10')
    w.teil(kugel(.052, 12 / S.q, 'weiss', '#ffb040').t(0, 1.560, .100), 'Glut', lambda P, N, C: farblauf([(0, '#ff5a10'), (.5, '#ffb030'), (1, '#fff4b0')], np.clip(.55 + .6 * S3.nz(P, 34, 3, 3), 0, 1)), lambda P, N, C: C)
    for i, j in enumerate((3.6, 2.9, 2.2)): p, n, T = bahn.ort(j, 0); w.teil(reif(p - n * np.interp(j, np.arange(len(A)), A[:, 3]), T, .058 - .010 * i - .010, .030, .014, AU if i % 2 == 0 else '#5a5262', 12, 1.0, 'metall'), 'Schwanz0' if j > 2.5 else 'Schwanz1')
    e = A[0, :3]; t0 = norm(A[0, :3] - A[1, :3])
    for i in range(5): a_ = TAU * i / 5; q = norm(np.cross(t0, [.3, .2, .9])); u = np.cross(t0, q); d = q * np.cos(a_) + u * np.sin(a_); w.teil(blatt3(A[1, :3] + d * .012, norm(t0 + d * .45), d, .20 - .02 * (i % 2), .060, '#c8240c', '#ffd860', 'lanze', 4, .2, -.15, .05), 'Schwanz1', glut=heiss(1.0))
    w.teil(kugelteil(e + t0 * .02, (.028, .040, .028), '#ffd060', 9), 'Schwanz1', glut='#ffa030')
    w.fokus((0, 1.56, .33), .30, 1.7); kobra_bewegung(w); fo.zaehme(w, ('Kette1', 'Kette2')); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#4a1c26', auf=40))


# ------------------------------------------------------------------ Bewegung der Kobra
def maulpunkt(w, clip, t, p=(0, 1.485, .500)):
    c = w.clips[clip]; R, T = w.welt(c); i = int(round(t * 30)); return T['Head'][i] + R['Head'][i] @ (V3(*p) - w.P['Head'])


def kobra_bewegung(w):
    w.boden = [('Death', 2)]; RN = [f'Ring{i}' for i in range(9)]; aus = {b: norm((w.P[b] - [0, 0, .10]) * [1, 0, 1]) for b in RN}
    def welle(name, amp, hub, n=1, ph=.17):   # Muskelwelle läuft durch die Windungen
        for i, b in enumerate(RN): d = aus[b]; w.schieb(name, b, lambda p, i=i, d=d: (d[0] * amp * sin(TAU * (p * n - i * ph)), hub * (1 + sin(TAU * (p * n - i * ph) + 1.2)) * .5, d[2] * amp * sin(TAU * (p * n - i * ph))))
    leer(w, 'Idle', 2.8); welle('Idle', .012, .010); w.dazu('Idle', 'Body', lambda p: (2.5 * sin(p * TAU * 2), 0, 4.5 * sin(p * TAU))); w.dazu('Idle', 'Hals1', lambda p: (-2.5 * sin(p * TAU * 2 + .5), 3 * sin(p * TAU + .6), 3.5 * sin(p * TAU - .5))); w.dazu('Idle', 'Hals2', lambda p: (2 * sin(p * TAU * 2 + 1), 3 * sin(p * TAU), -5 * sin(p * TAU - .8))); w.dazu('Idle', 'Head', lambda p: (-2 * sin(p * TAU * 2 + .6), 9 * sin(p * TAU + .4), -4 * sin(p * TAU - .4)))
    z = lambda p: glocke(p, .20, .045) + glocke(p, .30, .045) + glocke(p, .72, .05); w.dazu('Idle', 'Jaw', lambda p: (-11 + 5 * z(p) + 1.5 * sin(p * TAU * 2), 0, 0)); w.schieb('Idle', 'Zunge0', lambda p: (0, .004 * z(p), -.150 + .170 * np.clip(z(p), 0, 1))); w.dazu('Idle', 'Zunge1', lambda p: (26 * sin(p * TAU * 14) * np.clip(z(p), 0, 1), 0, 0)); w.dehn('Idle', 'Hals2', lambda p: (1 + .015 * sin(p * TAU * 2), 1, 1 + .02 * sin(p * TAU * 2)))
    for s in (1, -1): w.dazu('Idle', f'Wing{s}', lambda p, s=s: (0, s * (7 - 9 * glocke(p, .5, .16) + 3 * sin(p * TAU * 2)), 0)); w.dehn('Idle', f'Wing{s}', lambda p: (.94 + .07 * glocke(p, .5, .16) + .015 * sin(p * TAU * 2), 1 + .01 * sin(p * TAU * 2), 1))
    w.dazu('Idle', 'Schwanz0', lambda p: (0, 8 * sin(p * TAU), 7 * sin(p * TAU + .7))); w.dazu('Idle', 'Schwanz1', lambda p: (8 * sin(p * TAU * 2), 12 * sin(p * TAU - .8), 14 * sin(p * TAU * 20) * glocke(p, .5, .10)))
    leer(w, 'Move', .82); welle('Move', .034, .030); w.schieb('Move', 'Root', lambda p: (.045 * sin(p * TAU), .0, .02 * sin(p * TAU * 2))); w.dazu('Move', 'Root', lambda p: (0, 7 * cos(p * TAU), 0)); w.dazu('Move', 'Body', lambda p: (-14 + 3 * sin(p * TAU * 2), -5 * cos(p * TAU), 9 * sin(p * TAU + .5))); w.dazu('Move', 'Hals1', lambda p: (30 + 3 * sin(p * TAU * 2 - .6), 0, -9 * sin(p * TAU - .3))); w.dazu('Move', 'Hals2', lambda p: (12 - 3 * sin(p * TAU * 2 - .9), -4 * cos(p * TAU), -7 * sin(p * TAU - 1.0))); w.dazu('Move', 'Head', lambda p: (-24 - 2 * sin(p * TAU * 2 - 1.2), 3 * cos(p * TAU), 7 * sin(p * TAU - .9))); w.dazu('Move', 'Jaw', lambda p: (-8 + 3 * sin(p * TAU * 2), 0, 0)); w.schieb('Move', 'Zunge0', lambda p: (0, 0, -.150 + .150 * glocke(p, .5, .13))); w.dazu('Move', 'Zunge1', lambda p: (24 * sin(p * TAU * 5), 0, 0))
    for s in (1, -1): w.dazu('Move', f'Wing{s}', lambda p, s=s: (0, s * (24 + 5 * sin(p * TAU * 2)), 0)); w.dehn('Move', f'Wing{s}', lambda p: (.84 + .03 * sin(p * TAU * 2), 1, 1))
    w.dazu('Move', 'Schwanz0', lambda p: (0, 16 * sin(p * TAU - .6), 0)); w.dazu('Move', 'Schwanz1', lambda p: (0, 24 * sin(p * TAU - 1.6), 0))
    HB = lambda y, x: {'Wing1': (0, y, 0), 'Wing-1': (0, -y, 0), 'Wing1.scl': (x, 1, 1), 'Wing-1.scl': (x, 1, 1)}; ZU = {'Zunge0.pos': (0, 0, -.150)}; RU = {'Root.pos': (0, 0, 0), 'Body.pos': (0, 0, 0), 'Root': (0, 0, 0), 'Body': (0, 0, 0), 'Hals1': (0, 0, 0), 'Hals2': (0, 0, 0), 'Head': (0, 0, 0), 'Jaw': (-11, 0, 0), 'Schwanz0': (0, 0, 0), 'Schwanz1': (0, 0, 0), 'Glut.pos': (0, 0, 0), 'Glut.scl': (1, 1, 1), 'Hals2.scl': (1, 1, 1), 'Body.scl': (1, 1, 1), 'Ring8.pos': (0, 0, 0), **HB(7, .94), **ZU}; leerkugel = {'Glut.pos': (0, 0, 0), 'Glut.scl': (.04, .04, .04)}
    stoss = {'Body.pos': (0, -.07, -.13), 'Body': (-45, 0, 0), 'Hals1': (50, 0, 0), 'Hals2': (59, 0, 0), 'Head': (-57, 0, 0)}   # Haltung beim Ausspeien: Maul vor der Mitte auf Schusshöhe
    posen(w, 'Attack', 1.35, [(0, RU), (.16, {'Body': (6, 0, 0), 'Hals1': (6, 0, 0), 'Hals2': (6, 0, 0), 'Head': (-8, 0, 0), 'Jaw': (-6, 0, 0), **HB(-2, 1.0)}), (.44, {'Root.pos': (0, 0, -.05), 'Body': (-13, 0, 0), 'Hals1': (-20, 0, 0), 'Hals2': (-16, 0, 0), 'Head': (48, 0, 0), 'Jaw': (0, 0, 0), 'Hals2.scl': (1.13, 1, 1.16), 'Schwanz0': (0, 0, 14), 'Schwanz1': (0, 14, 26), **HB(-16, 1.10)}), (.64, {'Root.pos': (0, 0, -.08), 'Body': (-16, 0, 0), 'Hals1': (-26, 0, 0), 'Hals2': (-20, 0, 0), 'Head': (56, 0, 0), 'Jaw': (22, 0, 0), 'Hals2.scl': (1.05, 1, 1.05), 'Glut.pos': (0, -.045, .20), 'Glut.scl': (1.25, 1.25, 1.25), 'Schwanz1': (0, -14, 30), **HB(-20, 1.14)}),
        (.76, {'Root.pos': (0, 0, -.02), 'Body': (-16, 0, 0), 'Hals1': (22, 0, 0), 'Hals2': (14, 0, 0), 'Head': (-14, 0, 0), 'Jaw': (34, 0, 0), 'Hals2.scl': (1, 1, 1), 'Glut.pos': (0, -.055, .30), 'Glut.scl': (1.6, 1.6, 1.6)}), (.84, {'Root.pos': (0, 0, 0), **stoss, 'Jaw': (40, 0, 0), 'Glut.pos': (0, -.060, .42), 'Glut.scl': (1.75, 1.75, 1.75), **HB(-24, 1.16)}), (.88, {'Glut.pos': (0, -.06, .56), 'Glut.scl': (.10, .10, .10)}), (.93, {'Root.pos': (0, 0, .05), 'Body.pos': (0, -.02, -.02), 'Body': (-24, 0, 0), 'Hals1': (52, 0, 0), 'Hals2': (50, 0, 0), 'Head': (-72, 0, 0), 'Jaw': (36, 0, 0), **leerkugel}), (1.08, {'Root.pos': (0, 0, .02), 'Body.pos': (0, 0, 0), 'Body': (-10, 0, 3), 'Hals1': (40, 0, 0), 'Hals2': (22, 0, 4), 'Head': (-46, 0, -5), 'Jaw': (6, 0, 0), **HB(-4, 1.0), 'Schwanz0': (0, 0, 0), **leerkugel}), (1.35, RU)])
    # zweiter Angriff: pendelt seitlich hoch, peitscht quer herüber
    posen(w, 'Attack2', 1.35, [(0, RU), (.24, {'Root': (0, 14, 0), 'Body': (-4, 10, -13), 'Hals1': (-6, 12, -16), 'Hals2': (4, 8, -8), 'Head': (8, -32, 22), 'Jaw': (-10, 0, 0), **HB(16, .80)}), (.54, {'Root': (0, 24, 0), 'Body': (-10, 16, -24), 'Hals1': (-8, 20, -26), 'Hals2': (10, 16, -14), 'Head': (8, -62, 40), 'Jaw': (6, 0, 0), 'Glut.pos': (0, -.045, .20), 'Glut.scl': (1.2, 1.2, 1.2), 'Hals2.scl': (1.08, 1, 1.10), 'Schwanz0': (0, -20, 10), 'Schwanz1': (0, -26, 24), **HB(22, .74)}), (.68, {'Root': (0, 26, 0), 'Body': (-12, 18, -25), 'Hals1': (-2, 22, -26), 'Hals2': (12, 18, -14), 'Head': (4, -66, 40), 'Jaw': (26, 0, 0), 'Glut.scl': (1.4, 1.4, 1.4), **HB(-10, 1.05)}),
        (.84, {'Root': (0, 0, 0), **stoss, 'Head': (-57, 0, -14), 'Jaw': (42, 0, 0), 'Hals2.scl': (1, 1, 1), 'Glut.pos': (0, -.060, .42), 'Glut.scl': (1.75, 1.75, 1.75), **HB(-24, 1.16)}), (.88, {'Glut.pos': (0, -.06, .56), 'Glut.scl': (.10, .10, .10)}), (.95, {'Root': (0, -16, 0), 'Body.pos': (0, -.02, -.02), 'Body': (-10, -16, 12), 'Hals1': (48, -12, 14), 'Hals2': (32, -10, 8), 'Head': (-68, 22, -16), 'Jaw': (30, 0, 0), 'Schwanz0': (0, 18, 0), 'Schwanz1': (0, 24, 0), **leerkugel}), (1.10, {'Root': (0, -12, 0), 'Body': (-8, -8, 8), 'Hals1': (22, -8, 8), 'Hals2': (12, -4, 4), 'Head': (-24, 12, -8), 'Jaw': (2, 0, 0), **HB(0, 1.0), **leerkugel}), (1.35, RU)])
    posen(w, 'Hit', .42, [(0, RU), (.09, {'Root.pos': (0, 0, -.06), 'Body': (-12, 8, 6), 'Hals1': (-20, 10, 8), 'Hals2': (-16, 6, 6), 'Head': (22, -26, -16), 'Jaw': (26, 0, 0), 'Schwanz1': (0, 20, 30), **HB(30, .74)}), (.20, {'Body': (-5, 3, 2), 'Hals1': (4, 0, -3), 'Hals2': (6, 0, -3), 'Head': (2, -8, -4), 'Jaw': (4, 0, 0), **HB(18, .84)}), (.42, RU)])
    fl = {f'Ring{i}.pos': tuple(aus[RN[i]] * (.035 if i < 5 else .05) + V3(0, (0, 0, 0, 0, -.01, -.04, -.05, -.07, -.08)[i], 0)) for i in range(9)}
    posen(w, 'Death', 1.4, [(0, RU), (.12, {'Body': (-14, 6, 4), 'Hals1': (-18, 6, 6), 'Hals2': (-14, 0, 6), 'Head': (-14, -14, -8), 'Jaw': (34, 0, 0), **HB(-14, 1.10), 'Schwanz1': (0, 0, 40)}), (.40, {'Body': (-8, 14, 10), 'Hals1': (-10, 16, 14), 'Hals2': (6, 0, 12), 'Head': (24, 24, 10), 'Jaw': (20, 0, 0), **HB(34, .70)}), (.72, {'Body': (12, 0, -34), 'Hals1': (16, 0, -42), 'Hals2': (10, 0, -22), 'Head': (14, 0, -12), 'Jaw': (26, 0, 0), **HB(40, .62), **fl, 'Body.pos': (0, -.06, 0)}), (.90, {'Body': (14, 0, -46), 'Hals1': (14, 0, -50), 'Hals2': (4, 0, -16), 'Head': (-4, 0, 12), 'Jaw': (30, 0, 0)}), (1.02, {'Body': (14, 0, -43), 'Hals1': (14, 0, -46), 'Hals2': (4, 0, -14), 'Head': (4, 0, 4), 'Jaw': (22, 0, 0)}), (1.4, {'Body': (14, 0, -46), 'Hals1': (14, 0, -50), 'Hals2': (4, 0, -17), 'Head': (-2, 6, 12), 'Jaw': (16, 0, 0), 'Zunge0.pos': (0, 0, .02), 'Schwanz0': (0, 0, -10), 'Schwanz1': (0, 0, -30), **HB(42, .60)})])


# ------------------------------------------------------------------ Sonnenauge
M0 = V3(0, .69, 0)


def schweissen(m):
    """Gleiche Punkte zusammenlegen, damit die Quest-Fassung Kanten einsparen kann."""
    K = np.round(np.c_[m.P * 1e5, m.N * 50, m.C * 100]).astype(np.int64); _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); return M(m.P[i], m.N[i], m.U[i], m.C[i], m.G[i], inv.reshape(-1)[m.F])


def strahl(l, b, wellen=0, c0='#c8301c', c1='#ffe08a', d=.022, n=7):
    """Klinge des Sonnenkranzes nach +y: gerade Lanze (wellen = 0) oder geflammt, mit Mittelgrat."""
    t = np.linspace(0, 1, n + 1); wd = b / 2 * np.where(t < .18, .62 + 2.1 * t, np.clip((1 - t) / .82, 0, 1) ** .85); x = wellen * np.sin(t * np.pi * 2.2) * t ** .5 * b * .55; V, F, C = [], [], []; f = farblauf([(0, c0), (.45, '#f0801c'), (1, c1)], t)
    for sg in (1, -1):
        a = np.stack([x - wd, t * l, 0 * t], 1); m = np.stack([x, t * l, sg * d * np.clip(1.15 - t, .12, 1)], 1); e = np.stack([x + wd, t * l, 0 * t], 1)
        for P0, P1, h in ((a, m, 1.12), (m, e, .82)):
            k = len(V) * (n + 1) * 2; V.append(np.concatenate([P0, P1])); C.append(np.tile(f * h, (2, 1))); i = np.arange(n); q = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)]); F.append((q if sg > 0 else q[:, ::-1]) + k)
    V, F, C = np.concatenate(V), np.concatenate(F), np.concatenate(C); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; return M(V, norm(N + 1e-12), bau.uv('metall', V[:, 1], V[:, 0] + .03), np.clip(C, 0, 1), np.zeros(len(V)), F)


def questkranz(w, zh):
    """Eigene, sparsame Formen des Sonnenkranzes für die Quest-Fassung. Das feine Netz des Kranzes lässt sich nicht vereinfachen, ohne dass die Ringe zulaufen. Liefert Listen (Knochen, P, N, uv, Streifen, F)."""
    c = M0 + V3(0, 0, zh); aus = []; ez = V3(0, 0, 1); ri = lambda a: V3(np.sin(a), np.cos(a), 0); ta = lambda a: V3(np.cos(a), -np.sin(a), 0)
    def dazu(kn, P, N, uv, st, F):
        P, N, F = np.array(P, float), norm(np.array(N, float)), np.array(F, int); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (f * N[F].sum(1)).sum(1) < 0; F[um] = F[um][:, ::-1]; aus.append((kn, P, N, np.array(uv, float), st, F))
    def band(kn, n, prof, st):   # Ring aus n Stücken, Querschnitt prof = [(Radius, z)]
        q = len(prof); mr, mz = np.mean([p[0] for p in prof]), np.mean([p[1] for p in prof])
        for i in range(n):
            P, N, uv = [], [], []
            for e in (0, 1):
                a = TAU * (i + e) / n
                for k in range(q + 1): r_, z = prof[k % q]; P.append(c + ri(a) * r_ + ez * z); N.append(ri(a) * (r_ - mr) + ez * (z - mz)); uv.append((e if i % 2 == 0 else 1 - e, k / q))
            dazu(kn, P, N, uv, st(i), [t for k in range(q) for t in ((k, k + 1, q + 1 + k), (k + 1, q + 2 + k, q + 1 + k))])
    def spitz(kn, o, reihen, spitze, st):   # Rautenklinge: Reihen aus (Mitte, Breite, Dicke), dann die Spitze
        P, N, uv, F = [], [], [], []; l = np.linalg.norm(spitze - o); b_ = norm(np.cross(norm(spitze - o), ez))
        for m, b, d in reihen: P += [m + b_ * b, m + ez * d, m - b_ * b, m - ez * d, m + b_ * b]; N += [b_ + ez * .2, ez, -b_ + ez * .2, -ez, b_ + ez * .2]; uv += [(min(1, np.linalg.norm(m - o) / l), k / 4) for k in range(5)]
        n = len(reihen); P += [spitze] * 4; N += [b_ + ez, -b_ + ez, -b_ - ez, b_ - ez]; uv += [(1, (k + .5) / 4) for k in range(4)]
        for r_ in range(n - 1): F += [t for k in range(4) for t in ((r_ * 5 + k, r_ * 5 + k + 1, r_ * 5 + 5 + k), (r_ * 5 + k + 1, r_ * 5 + 6 + k, r_ * 5 + 5 + k))]
        dazu(kn, P, N, uv, st, F + [((n - 1) * 5 + k, (n - 1) * 5 + k + 1, n * 5 + k) for k in range(4)])
    def raute(kn, p, a, b, h, d, sg, st): P = [p + ta(a) * b, p + ri(a) * h, p - ta(a) * b, p - ri(a) * h, p + ez * sg * d]; dazu(kn, P, [ta(a) + ez * sg, ri(a) + ez * sg, -ta(a) + ez * sg, -ri(a) + ez * sg, ez * sg], [(0, .5)] * 4 + [(1, .5)], st, [(k, (k + 1) % 4, 4) for k in range(4)])
    band('Halo', 28, [(.499, 0), (.472, .019), (.443, 0), (.472, -.019)], lambda i: 'gold')
    for i in range(12):
        a = TAU * i / 12; lang = i % 3 == 0; o = c + ri(a) * .488; l, b = (.200, .035) if lang else (.127, .027); w_ = 0 if lang else (.018 if i % 3 == 1 else -.018); spitz('Halo', o, [(o, b * .62, .010), (o + ri(a) * l * .38 + ta(a) * w_, b, .014)], o + ri(a) * l - ta(a) * w_ * 1.3, 'strahl' if lang else 'flamme')
        for sg in (1, -1):
            if lang: p = c + ri(a + sg * .062) * .488; spitz('Halo', p, [(p, .015, .009)], p + norm(ri(a) + ta(a) * sg * .44) * .105, 'strahl'); raute('Halo', c + ri(a) * .470 + ez * sg * .010, a, .029, .046, .014, sg, 'gold')
            if lang or sg > 0: raute('Halo', c + ri(a) * .470 + ez * sg * .013, a, .021 if lang else .016, .034 if lang else .026, .022, sg, 'rot' if lang else 'orange')
    band('Halo2', 24, [(.398, -.012), (.376, .004), (.354, -.012), (.376, -.028)], lambda i: 'reif' if i % 3 == 1 else 'eisen')
    for i in range(8): a = TAU * i / 8; p = c + ri(a) * .384 - ez * .012; spitz('Halo2', p, [(p, .013, .010)], p + ri(a) * .048 + ta(a) * .05, 'dorn'); raute('Halo2', c + ri(a) * .376 + ez * .001, a, .014, .022, .013, 1, 'orange')
    return aus


# Farbstreifen dafür: Farbe und Glut längs der Form (0 = Ansatz, 1 = Spitze)
QUESTFARBEN = {'gold': ([(0, '#f6d488'), (.10, '#d0942e'), (.55, '#dca238'), (.88, '#c4882a'), (1, '#a86c1c')], [(0, '#000000'), (1, '#000000')]), 'strahl': ([(0, '#c98420'), (.4, '#f0b040'), (1, '#fff6c8')], [(0, '#1c0a02'), (.4, '#6a3a0c'), (1, '#c89a50')]), 'flamme': ([(0, '#c83a18'), (.45, '#f07a24'), (1, '#ffdc70')], [(0, '#5a1006'), (.45, '#b84a10'), (1, '#ffc050')]),
    'rot': ([(0, '#b81c10'), (1, '#ff6a3c')], [(0, '#7a1408'), (1, '#e8381c')]), 'orange': ([(0, '#e8701c'), (1, '#ffd070')], [(0, '#a84a10'), (1, '#ff9a30')]), 'eisen': ([(0, '#4a4252'), (.5, '#6a6272'), (1, '#4a4252')], [(0, '#000000'), (1, '#000000')]), 'reif': ([(0, '#5a5262'), (.30, '#5a5262'), (.34, '#d89a2c'), (.5, '#ffd878'), (.66, '#d89a2c'), (.70, '#5a5262'), (1, '#5a5262')], [(0, '#000000'), (1, '#000000')]), 'dorn': ([(0, '#5a5262'), (1, '#e8c878')], [(0, '#000000'), (1, '#000000')])}


def questbau(w, formen, weg):
    """Bau wie üblich, danach die Quest-Fassung neu: Teile an den Knochen weg fallen heraus, dafür kommen die eigenen Formen mit eigenen Farbstreifen in den frei gewordenen Platz der Textur."""
    import wesen; from PIL import Image; normal = w.bauen
    def bauen(ordner_voll, ordner_kit, tex_voll=None):
        z = normal(ordner_voll, ordner_kit, tex_voll); G1 = np.zeros(len(w.V), int); G1[w.F.ravel()] = np.repeat(w.FG, 3); J, W = w.haut_gewichte(w.V, G1); raus = np.array([1000 + i for i, p in enumerate(w.teile) if p['kn'] in weg]); nf = sum(len(f[5]) for f in formen)
        apfel = np.isin(w.FG, [1000 + i for i, p in enumerate(w.teile) if p['kn'] == 'Augapfel']); X = w.F[apfel]; X = X[w.V[X].mean(1)[:, 2] > w.P['Augapfel'][2] - .05]; Vw = w._warp(w.V) / w.gr; Fq = np.concatenate([wesen.vereinfachen(Vw, w.N, w.UV, X, 560) if len(X) > 640 else X, wesen.vereinfachen(Vw, w.N, w.UV, w.F[~np.isin(w.FG, raus) & ~apfel], w.tri[1] - nf - 420)]); us, inv = np.unique(Fq, return_inverse=True); n = w.tex // 2; gross = lambda A, m: Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGB').resize((m, m), Image.LANCZOS); fa, gl = gross(w.farbe, n), gross(w.glut, n)
        from scipy.ndimage import binary_dilation; tid = np.full((n, n), -1, np.int64); S3.raster(w.UV, Fq, n, tid, np.zeros((n, n, 3), np.float32)); S_ = np.pad(np.cumsum(np.cumsum(binary_dilation(tid >= 0, iterations=3), 0), 1), ((1, 0), (1, 0))); k = len(QUESTFARBEN); platz = None
        for hs, b in ((12, 64), (10, 48), (8, 40), (8, 24), (6, 24), (6, 16), (4, 12)):   # größter freier Platz
            h = hs * k; frei = np.argwhere(S_[h:, b:] - S_[:-h, b:] - S_[h:, :-b] + S_[:-h, :-b] == 0)
            if len(frei): platz = (*frei[0], hs, b); break
        assert platz, 'kein freier Platz für die Farbstreifen'
        y0, x0, hs, b = platz; bilder = [np.asarray(fa).copy(), np.asarray(gl).copy()]; t = (np.arange(b) - 1.5) / max(b - 4, 1); hexf = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
        for i, paar in enumerate(QUESTFARBEN.values()):
            for bild, stufen in zip(bilder, paar): x = [q for q, _ in stufen]; C = np.array([hexf(q) for _, q in stufen]); bild[y0 + i * hs:y0 + (i + 1) * hs, x0:x0 + b] = np.stack([np.interp(t, x, C[:, e]) for e in range(3)], 1)[None]
        P, N, UV, F, JJ, WW = [w.V[us]], [w.N[us]], [w.UV[us]], [inv.reshape(-1, 3)], [J[us]], [W[us]]; off = len(us); st = list(QUESTFARBEN)
        for kn, p, n_, uv, s_, f in formen: P.append(p); N.append(n_); UV.append(np.stack([(x0 + 2 + uv[:, 0] * (b - 4)) / n, (y0 + (st.index(s_) + .35 + .3 * uv[:, 1]) * hs) / n], 1)); F.append(f + off); off += len(p); j = np.zeros((len(p), J.shape[1]), J.dtype); j[:, 0] = list(w.K).index(kn); g = np.zeros((len(p), W.shape[1])); g[:, 0] = 1; JJ.append(j); WW.append(g)
        z['q'] = w.export(f'{ordner_kit}/{w.name}Quest.glb', *(np.concatenate(a) for a in (P, N, UV, F, JJ, WW)), [wesen._bild(Image.fromarray(bilder[0]), 'WEBP', 82), None, wesen._bild(Image.fromarray(bilder[1]), 'WEBP', 82)], 'image/webp'); w.tab = z; return z
    w.bauen = bauen


@wesen('SolarWatcher', 'Sonnenauge')
def auge():
    w = Wesen('SolarWatcher', 'Sonnenauge', f'{ALT}/SolarWatcher.json', 1.4, (12000, 3800), 1024, 2, 0.012); w.clips = {}; w.P['Root'] = V3(0, 0, 0); c = M0; RA = .285; RE = .222; ce = c + V3(0, 0, .072); DK = '#241a26'
    for n, e, p in (('Augapfel', 'Head', ce), ('LidO', 'Head', ce), ('LidU', 'Head', ce), ('Glut', 'Augapfel', ce), ('Halo2', 'Body', c)): w.knochen(n, e, p)
    RK = [(-.150, .475, -.02, -.16, .05), (.150, .475, -.02, .16, .05), (-.085, .430, -.10, -.09, -.06), (.085, .430, -.10, .09, -.06), (0, .410, .03, .0, .04)]
    w.spitze = {}
    for i, (x, y, z, dx, dz) in enumerate(RK): w.knochen(f'Ranke{i}a', 'Body', (x, y, z)); w.knochen(f'Ranke{i}b', f'Ranke{i}a', (x + dx * .35, y - .16, z + dz * .5), (75, 7, 2.2)); w.knochen(f'Ranke{i}c', f'Ranke{i}b', (x + dx * .55, y - .28, z + dz * .9), (60, 6, 2.2)); w.spitze[f'Ranke{i}c'] = V3(dx * .10, -.11, dz * .2)
    g = w.g('leib', 'stein', k=.05, vox=.0105); g.ei('Head', c + V3(0, 0, -.030), (RA + .010, RA + .010, RA), DK); g.kette('Head', [(0, .69, -.20, .16), (0, .70, -.36, .035)], DK, k=.10)
    for s in (1, -1): g.kette('Head', [(s * .035, .860, .245, .034), (s * .120, .912, .222, .044), (s * .205, .918, .150, .038), (s * .272, .890, .035, .020)], DK, k=.045); g.kette('Head', [(s * .02, .470, .175, .030), (s * .14, .485, .165, .042), (s * .235, .550, .100, .036)], DK, k=.04); g.kette('Head', [(s * .255, .69, .115, .036), (s * .285, .69, .02, .060), (s * .295, .70, -.10, .020)], DK, k=.04)
    g.ei('Head', ce + V3(0, 0, .02), (RE + .022, RE + .022, RE + .020), DK, None, .015, 1); g.ei('Head', ce + V3(0, 0, .16), (.250, .190, .20), DK, None, .03, 1)
    for s in (1, -1):  # Brauendornen auf dem Wulst
        for x, y, z, l_ in ((.085, .935, .252, .070), (.150, .950, .215, .085), (.215, .945, .150, .070)): p = V3(s * x, y - .012, z - .008); w.teil(dorn(p, p + norm(V3(s * .45, .85, .15)) * l_, .017, SW, '#ff9a3c', (0, .05, -.06), 5, 2, 'horn'), 'Head', glut=heiss(.7))
    rk = w.g('ranken', 'schuppen', mass=.55, anteil=.55, vox=.0075, k=.02)
    for i, (x, y, z, dx, dz) in enumerate(RK):
        P = [V3(x, y + .05, z), V3(x + dx * .20 - .022 * (-1) ** i, y - .07, z + dz * .3 + .02), w.P[f'Ranke{i}b'], V3(x + dx * .50 + .026 * (-1) ** i, y - .23, z + dz * .75 - .015), w.P[f'Ranke{i}c'], V3(x + dx * .62, y - .335, z + dz), V3(x + dx * .55, y - .385, z + dz * 1.1)]; R = (.044, .032, .025, .021, .017, .013, .009); kn = (f'Ranke{i}a',) * 2 + (f'Ranke{i}b',) * 2 + (f'Ranke{i}c',) * 2; rk.kette(list(kn), [(*p, r_) for p, r_ in zip(P, R)], ['#3a1420', '#5a1418', '#7a1a18', '#9a2418', '#c8401c', '#ff8a2c'])
        for t, (a, b, r_, q) in enumerate(((0, 1, .040, 'a'), (1, 2, .032, 'a'), (2, 3, .027, 'b'), (4, 5, .019, 'c'))): p = (P[a] + P[b]) / 2; an = 1.3 * i + 2.1 * t; d = norm(V3(np.cos(an), .35, np.sin(an))); w.teil(dorn(p + d * r_ * .6, p + d * (r_ + .055 - .008 * t), .013, SW, '#ff9a3c', (0, .10, 0), 5, 2, 'horn'), f'Ranke{i}{q}', glut=heiss(.8))
        w.teil(reif(P[2], norm(P[2] - P[3]), .030, .024, .009, AU, 8, 1.0, 'metall', False), f'Ranke{i}b'); e = P[-1]; w.teil(richten(kugel(1, 7 / S.q, 'weiss', '#ffc050').s_(.022, .036, .022), e - [0, .018, 0], (dx, 1, 0)), f'Ranke{i}c', glut='#ff9a30')
    def spalt(P): z = S3.zellen(P + .012 * np.stack([S3.nz(P, 9, k, 2) for k in (3, 5, 7)], 1), 8.5, 4); q = z[:, 1] - z[:, 0]; tief = maske(-q, -.13, -.03); offen = maske(S3.nz(P, 3.1, 21, 2), -.35, .25); return q, tief, offen, z[:, 2]
    def fein(P, g): q, t, o, i = spalt(P); n = S3.nz(P, 14, 3, 3); return .013 * (1 - t) * (.75 + .25 * i) + .0035 * n, (.78 + .20 * (1 - t) + .20 * n + .14 * i)[:, None]
    g.fein = fein
    def malen(P, C, N, g):
        q, t, o, i = spalt(P); x, y, z = (P - c).T; n = S3.nz(P, 7, 9, 3); C = misch(C, '#5a4a62', .55 * maske(N[:, 1] + .3 * n, .1, .9)); C = misch(C, '#4a1218', .55 * maske(n, .0, .6)); m = np.sqrt((x / .245) ** 2 + (y / .190) ** 2); lid = maske(z, .10, .17) * maske(-m, -1.32, -1.10); C = misch(C, '#8a1a16', .85 * lid); C = misch(C, '#3a0a0e', maske(z, .0, .04) * maske(-np.linalg.norm(P - ce, axis=1), -.262, -.245)); return misch(C, '#ff7a20', t * o)
    g.malen.append(malen); g.glut = lambda P, C, N, g: (lambda q, t, o, i: lin('#ff6414') * (1.0 * t * o * maske(np.linalg.norm(P - ce, axis=1), .235, .262))[:, None])(*spalt(P))
    # Lider: Schalen, die sich um den Augapfel drehen
    for nm, s in (('LidO', 1), ('LidU', -1)):
        l = w.g(nm, 'leder', k=.012, vox=.0085, anteil=.30, mass=.8); l.ei(nm, ce, (RE + .031,) * 3, '#7a1a1a'); l.ei(nm, ce, (RE + .010,) * 3, '#7a1a1a', None, .004, 1); h = .118 if s > 0 else .128; l.quader(nm, ce + V3(0, h - .5, 0) * [1, s, 1], (.6, .5, .6), .01, '#7a1a1a', (s * -6, 0, 0), .012, 1); l.quader(nm, ce - V3(0, 0, .62), (.6, .6, .60), .01, '#7a1a1a', None, .01, 1)
        l.malen.append(lambda P, C, N, g, s=s, h=h: misch(misch(misch(C, '#2a0c14', .8 * maske((P[:, 1] - ce[1]) * s, .16, .23)), '#ff8a2c', .5 * maske(np.sin(np.arctan2(P[:, 0], P[:, 2] - ce[2]) * 26 + 2 * S3.nz(P, 12, 3, 2)), .75, 1)), AU, .8 * maske(-(P[:, 1] - ce[1]) * s, -h - .014, -h - .004)))
        for i, a in enumerate(np.radians(np.linspace(-58, 58, 9 if s > 0 else 7))): ph = np.arcsin((h + .006) / (RE + .03)); d = V3(np.sin(a) * np.cos(ph), s * np.sin(ph), np.cos(a) * np.cos(ph)); p = ce + d * (RE + .022); l_ = (.108 if s > 0 else .062) * (1 - .3 * abs(a)); w.teil(dorn(p, p + norm(V3(np.sin(a) * .9, s * .75, np.cos(a) * .75)) * l_, .0115, SW, '#ffb850', (0, s * .10, 0), 5, 3, 'horn'), nm, glut=heiss(.6))
    # Augapfel: Sonneniris mit Schlitzpupille, Glutadern im Weiß
    def iris(P):
        d = norm(P - ce); x, y, z = d.T; wi = np.arccos(np.clip(z, -1, 1)); a = np.arctan2(y, x); return x, y, z, wi, a, S3.nz(np.c_[np.cos(a) * 7, np.sin(a) * 7, wi * 2.2], 1.4, 5, 3)
    def malauge(P, N, C):
        x, y, z, wi, a, st = iris(P); fl = .72 + .055 * np.cos(a * 16) * (np.abs(np.cos(a * 16)) ** .3) + .05 * st; ader = np.abs(S3.nz(np.c_[np.cos(a) * 2.6, np.sin(a) * 2.6, wi * 1.1], 2.2, 8, 3)); K = farblauf([(0, '#ffb060'), (.30, '#d8501c'), (1, '#4a0c12')], np.clip((wi - .72) / .75, 0, 1)); K = misch(K, '#ff5a18', .85 * maske(-ader, -.10, -.02) * maske(wi, .75, .95)); I = farblauf([(0, '#fff6c0'), (.30, '#ffd850'), (.62, '#ff8a1c'), (.88, '#c8240c'), (1, '#4a0808')], np.clip(wi / fl + .10 * st, 0, 1)); I = I * (.80 + .35 * np.clip(.5 + st, 0, 1))[:, None]; K = K * (1 - maske(-wi, -fl - .02, -fl + .02)[:, None]) + I * maske(-wi, -fl - .02, -fl + .02)[:, None]; K = misch(K, '#1a0406', .85 * maske(-np.abs(wi - fl), -.045, -.015))
        s_ = np.sqrt((x / .34) ** 2 + (y / 1.0) ** 2) / .46; K = misch(K, '#fffbe0', maske(-s_, -1.32, -1.08)); K = misch(K, '#0a0204', maske(-s_, -1.03, -.95)); g1 = np.linalg.norm(norm(P - ce) - norm(V3(-.34, .42, .84)), axis=1); K = misch(K, '#ffffff', maske(-g1, -.135, -.115)); return misch(K, '#ffffff', .7 * maske(-np.linalg.norm(norm(P - ce) - norm(V3(.30, -.34, .88)), axis=1), -.060, -.045))
    def glutauge(P, N, C): x, y, z, wi, a, st = iris(P); return C * (.80 * maske(-wi, -.80, -.68) + .30 * maske(C[:, 0] - 1.6 * C[:, 2], .3, .8) * maske(wi, .72, .8))[:, None]
    w.teil(kugel(RE, 30 / S.q, 'weiss', '#ffffff').r(90, 0, 0).t(*ce), 'Augapfel', malauge, glutauge); w.teil(kugel(.075, 14 / S.q, 'weiss', '#ffb040').t(*ce), 'Glut', lambda P, N, C: farblauf([(0, '#ff5a10'), (.5, '#ffb030'), (1, '#fff4b0')], np.clip(.55 + .6 * S3.nz(P, 26, 3, 3), 0, 1)), lambda P, N, C: C)
    # Dornenkrone nach hinten: große Hörner mit Goldreif, dazwischen Vulkanglas
    for i, (az, el, l, r_) in enumerate(((0, 62, .30, .044), (38, 50, .26, .040), (-38, 50, .26, .040), (78, 30, .23, .036), (-78, 30, .23, .036), (118, 12, .20, .032), (-118, 12, .20, .032), (156, 8, .19, .030), (-156, 8, .19, .030))):
        a = np.radians(az); o = V3(np.sin(a), np.cos(a), 0); d = norm(o * np.sin(np.radians(el)) - V3(0, 0, np.cos(np.radians(el)))); p = c + V3(0, 0, -.03) + d * RA * .93; q = p + norm(d + V3(0, 0, -.55)) * l; w.teil(fo.horn([p, p * .55 + q * .45 + o * .035, q + o * .02], r_, (SW, '#3a1a20', '#b0341a', '#ffc058'), 9, seg=4), 'Head', glut=heiss(.9)); w.teil(reif(p + norm(q - p) * .040, norm(q - p + o * .04), r_ * .92, .026, .009, AU, 10, 1.0, 'metall'), 'Head')
    for i in range(16): z = -.20 - .75 * (i + .5) / 16; a = i * 2.39996 + .4; r_ = np.sqrt(1 - z * z); d = V3(r_ * np.cos(a), r_ * np.sin(a), z); p = c + V3(0, 0, -.03) + d * RA * .95; w.teil(dorn(p, p + norm(d + V3(0, 0, -.4)) * (.075 + .045 * (i % 3) / 2), .019, '#2a2036', '#ff7a24', (0, 0, -.06), 5, 2, 'obsidian'), 'Head', glut=heiss(.8))
    # Sonnenkranz: Goldring mit zwölf Strahlen, Glutsteinen und Perlschnur
    zh = -.035; ring = lambda R, r_, col, n=44, st='metall', q=6: rohr([(np.cos(a) * R, np.sin(a) * R, 0) for a in np.arange(n + 1) * TAU / n], r_, q, st, col, geschlossen=True).t(0, .69, zh)
    w.teil(ring(.470, .0165, AU, 40, q=5), 'Halo'); w.teil(ring(.447, .0080, AUD, 32, q=3), 'Halo'); w.teil(ring(.494, .0080, '#ffe49a', 32, q=3), 'Halo')
    for i in range(12):
        a = TAU * i / 12; lang = i % 3 == 0; Rz = lambda m: m.r(0, 0, -np.degrees(a)).t(0, .69, zh); w.teil(Rz(strahl(.198 if lang else .125, .070 if lang else .056, 0 if lang else (1 if i % 3 == 1 else -1), AU if lang else '#e0481c', '#fff6c8' if lang else '#ffdc70', .017, 7).t(0, .490, 0)), 'Halo', glut=heiss(.62 if lang else 1.0))
        if lang: [w.teil(Rz(strahl(.105, .030, 0, '#b8641c', '#ffe08a', .010, 4).r(0, 0, s * 24).t(-s * .030, .488, 0)), 'Halo', glut=heiss(.4)) for s in (1, -1)]
        o = V3(np.sin(a), np.cos(a), 0)
        for sg in ((1, -1) if lang else (1,)): x_, f_ = stein(c + V3(0, 0, zh + sg * .013) + o * .470, (0, 0, sg), o, .021 if lang else .015, .034 if lang else .023, .014, '#ff3a1c' if lang else '#ff8a2c', AU if lang else None, .35); w.teil(x_, 'Halo', glut='#c8200c' if lang else '#d85a14'); w.teil(f_, 'Halo')
        a2 = a + TAU / 24; w.teil(kugelteil(c + V3(np.sin(a2) * .470, np.cos(a2) * .470, zh), .021, AUH, 7, 'metall'), 'Halo')
    # innerer Reif aus schwarzem Eisen, dreht gegenläufig
    w.teil(dreh([(.360, -.012), (.392, -.012), (.398, 0), (.392, .012), (.360, .012), (.354, 0)][::-1], 40 / S.q * .62, 'eisen', '#5a5262', hohl=True).r(90, 0, 0).t(0, .69, zh - .012), 'Halo2')
    for i in range(8):
        a = TAU * i / 8; o = V3(np.sin(a), np.cos(a), 0); t_ = V3(np.cos(a), -np.sin(a), 0); p = c + V3(0, 0, zh - .012) + o * .376; w.teil(dorn(p + o * .012 - t_ * .02, p + o * .052 + t_ * .045, .012, '#5a5262', '#e8c878', tuple(o * .10), 5, 3, 'eisen'), 'Halo2'); x_, _ = stein(p + V3(0, 0, .010), (0, 0, 1), o, .012, .020, .010, '#ffa03c'); w.teil(x_, 'Halo2', glut='#ff8a24'); a2 = a + TAU / 16; w.teil(reif(c + V3(np.sin(a2) * .376, np.cos(a2) * .376, zh - .012), (np.cos(a2), -np.sin(a2), 0), .0215, .018, .007, AU, 8, 1.0, 'metall', False), 'Halo2')
    a, b = stein((0, .905, .262), (0, .55, .84), (0, 1, 0), .030, .046, .024, '#ff8a2c', AU); w.teil(a, 'Head', glut='#ff7a1c'); w.teil(b, 'Head')
    w.fokus(c + V3(0, 0, .24), .26, 1.45); auge_bewegung(w); fo.zaehme(w, [f'Ranke{i}{q}' for i in range(5) for q in 'bc']); questbau(w, questkranz(w, zh), ('Halo', 'Halo2')); return w


def auge_bewegung(w):
    H = .14; leise = lambda n, k=1.0: (w.dazu(n, 'Augapfel', lambda p: (k * 3 * sin(p * TAU * 2 + 1), 0, 0)))
    leer(w, 'Idle', 2.8); w.schieb('Idle', 'Root', lambda p: (.012 * sin(p * TAU), H + .045 * sin(p * TAU), 0)); w.dazu('Idle', 'Body', lambda p: (2.5 * sin(p * TAU + 1), 3 * sin(p * TAU + .5), 3 * sin(p * TAU - .6))); w.dazu('Idle', 'Head', lambda p: (0, 5 * sin(p * TAU), 0)); w.dazu('Idle', 'Halo', lambda p: (4 * sin(p * TAU), 5 * cos(p * TAU), -90 * p)); w.dazu('Idle', 'Halo2', lambda p: (-5 * cos(p * TAU), 6 * sin(p * TAU), 90 * p)); w.dehn('Idle', 'Halo', lambda p: (1 + .012 * sin(p * TAU * 2),) * 2 + (1,))
    st = lambda p, a, b: maske(p, a, a + .02) * maske(-p, -b - .02, -b); bl = lambda p: glocke(p, .64, .020) + glocke(p, .69, .016)   # Blick springt, zweimal blinzeln
    w.dazu('Idle', 'Augapfel', lambda p: (-7 * st(p, .18, .30) + 5 * st(p, .40, .55), 15 * st(p, .18, .30) - 17 * st(p, .40, .55), 0)); w.dazu('Idle', 'LidO', lambda p: (3 + 36 * bl(p) + 3 * sin(p * TAU * 2) - 5 * st(p, .18, .30), 0, 0)); w.dazu('Idle', 'LidU', lambda p: (-2 - 26 * bl(p), 0, 0))
    leer(w, 'Move', .82); w.schieb('Move', 'Root', lambda p: (0, H + .035 * sin(p * TAU), 0)); w.dazu('Move', 'Root', lambda p: (11 + 2 * sin(p * TAU + .5), 0, 5 * sin(p * TAU))); w.dazu('Move', 'Head', lambda p: (-6, 0, -3 * sin(p * TAU))); w.dazu('Move', 'Halo', lambda p: (-7, 4 * sin(p * TAU), -90 * p)); w.dazu('Move', 'Halo2', lambda p: (-5, 0, 90 * p)); w.dazu('Move', 'LidO', lambda p: (13 + 2 * sin(p * TAU), 0, 0)); w.dazu('Move', 'LidU', lambda p: (-6, 0, 0)); w.dazu('Move', 'Augapfel', lambda p: (0, 3 * sin(p * TAU), 0))
    for i in range(5): w.dazu('Idle', f'Ranke{i}a', lambda p, i=i: (6 * sin(p * TAU + i * 1.3), 0, 7 * sin(p * TAU * 2 + i * 1.7))); w.dazu('Move', f'Ranke{i}a', lambda p, i=i: (26 + 9 * sin(p * TAU + i * 1.3), 0, 7 * sin(p * TAU + i * 1.7)))
    L = lambda o, u: {'LidO': (o, 0, 0), 'LidU': (-u, 0, 0)}; G = lambda z, k, y=0: {'Glut.pos': (0, y, z), 'Glut.scl': (k, k, k)}; HS = lambda a, b: {'Halo.scl': (a, a, 1), 'Halo2.scl': (b, b, 1)}; ra = lambda a: {f'Ranke{i}a': (a, 0, (14 if i in (1, 3) else -14 if i in (0, 2) else 0) * abs(a) / 40) for i in range(5)}
    RU = {'Root.pos': (0, H, 0), 'Root': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), 'Halo': (0, 0, 0), 'Halo2': (0, 0, 0), 'Halo.pos': (0, 0, 0), 'Halo2.pos': (0, 0, 0), 'Augapfel': (0, 0, 0), 'Augapfel.scl': (1, 1, 1), **L(3, 2), **G(0, 1), **HS(1, 1), **ra(0)}; T_ = -.64   # Schusshöhe 0,95 in der Welt (Schweben 0,9): Augenmitte sinkt auf 0,05
    ende = lambda a, b: RU | {'Halo': (0, 0, a), 'Halo2': (0, 0, b)}
    posen(w, 'Attack', 1.45, [(0, RU), (.34, {'Root.pos': (0, H + .13, -.10), 'Root': (-10, 0, 0), **L(24, 18), 'Halo': (8, 0, 40), 'Halo2': (0, 0, -40), **HS(.86, .94), 'Augapfel': (4, 0, 0), **ra(-14)}), (.60, {'Root.pos': (0, H - .25, -.10), 'Root': (6, 0, 0), **L(14, 12), 'Halo': (0, 0, 10), 'Halo2': (0, 0, 0), **HS(.92, .96), **G(.24, 1.0), **ra(20)}), (.84, {'Root.pos': (0, T_ + .02, -.04), 'Root': (0, 0, 0), **L(-10, -8), 'Halo': (0, 0, -170), 'Halo2': (0, 0, 150), **HS(1.10, 1.04), **G(.31, 1.45), 'Augapfel.scl': (1.03, 1.03, 1.03), **ra(8)}),
        (.96, {'Root.pos': (0, T_, .02), 'Root': (3, 0, 0), **L(-16, -14), 'Halo': (-4, 0, -290), 'Halo2': (0, 0, 260), **HS(1.20, 1.10), **G(.40, 1.75), 'Augapfel.scl': (1.05, 1.05, 1.05), **ra(-6)}), (1.0, {**G(.52, .08), 'Root.pos': (0, T_ + .02, -.03)}), (1.05, {'Root.pos': (0, T_ + .09, -.15), 'Root': (-17, 0, 0), **L(30, 22), 'Halo': (10, 0, -335), 'Halo2': (0, 0, 310), **HS(1.05, 1.0), **G(0, .05), 'Augapfel.scl': (.97, .97, .97), **ra(-34)}), (1.20, {'Root.pos': (0, T_ + .42, -.08), 'Root': (-4, 0, 0), **L(6, 4), **G(0, .05), **HS(1, 1), **ra(16)}), (1.45, ende(-360, 360))])
    # zweiter Angriff: Kranz kippt waagerecht wie eine Säge, das Auge wirbelt einmal herum und schnappt nach vorn
    posen(w, 'Attack2', 1.45, [(0, RU), (.28, {'Root.pos': (0, H + .05, -.05), 'Body': (0, -40, 10), 'Head': (0, 34, -8), **L(20, 14), 'Halo': (-40, 0, 30), 'Halo2': (36, 0, -30), **HS(.95, .95), **ra(10)}), (.56, {'Root.pos': (0, H - .22, -.10), 'Body': (0, 90, 8), 'Head': (0, 0, -4), **L(34, 26), 'Halo': (-84, 0, -120), 'Halo2': (70, 0, 120), **HS(1.12, 1.0), **ra(-30)}), (.80, {'Root.pos': (0, T_ + .05, -.08), 'Body': (0, 300, -10), 'Head': (0, 20, 6), **L(8, 8), 'Halo': (-70, 0, -330), 'Halo2': (50, 0, 320), **HS(1.16, 1.06), **G(.26, 1.2), **ra(-38)}),
        (.96, {'Root.pos': (0, T_, .04), 'Body': (0, 360, 0), 'Head': (0, 0, 0), **L(-16, -14), 'Halo': (0, 0, -480), 'Halo2': (0, 0, 460), **HS(1.24, 1.12), **G(.38, 1.75), 'Augapfel.scl': (1.05, 1.05, 1.05), **ra(12)}), (1.0, {**G(.52, .08), 'Root.pos': (0, T_ + .02, -.02)}), (1.06, {'Root.pos': (0, T_ + .10, -.14), 'Body': (-12, 372, -8), **L(28, 20), 'Halo': (0, 0, -520), 'Halo2': (0, 0, 500), **HS(1.02, 1), **G(0, .05), 'Augapfel.scl': (.97, .97, .97), **ra(-24)}), (1.22, {'Root.pos': (0, T_ + .45, -.06), 'Body': (0, 358, 3), **L(4, 4), **G(0, .05), **ra(12)}), (1.45, ende(-540, 540) | {'Body': (0, 360, 0)})])
    posen(w, 'Hit', .42, [(0, RU), (.08, {'Root.pos': (0, H + .02, -.12), 'Root': (-18, 12, 9), **L(40, 28), 'Augapfel.scl': (.95, .95, .95), 'Halo': (14, -12, 24), 'Halo2': (-16, 10, -20), **HS(.93, .95), **ra(-30)}), (.20, {'Root.pos': (0, H - .02, -.05), 'Root': (6, -5, -4), **L(14, 10), 'Augapfel': (-6, 14, 0), 'Halo': (-5, 5, 8), 'Halo2': (5, -4, -6), **ra(14)}), (.42, RU)])
    B = -.9 + .285 - .69; w.boden = [('Death', .62, -.9)]   # Boden der Welt liegt 0,9 unter dem Modell (Schwebehöhe)
    lieg = lambda k: {'Ranke1a': (0, 0, 82 * k), 'Ranke0a': (0, 0, -82 * k), 'Ranke2a': (72 * k, 0, -38 * k), 'Ranke3a': (72 * k, 0, 38 * k), 'Ranke4a': (-84 * k, 0, 0)}
    posen(w, 'Death', 1.5, [(0, RU), (.12, {'Root.pos': (0, H + .10, -.08), 'Root': (-20, 0, 12), **L(-18, -16), 'Augapfel': (0, 0, 0), 'Augapfel.scl': (1.06, 1.06, 1.06), 'Halo': (16, -14, 40), 'Halo2': (-20, 14, -40), **HS(1.16, 1.08), **ra(-30)}), (.42, {'Root.pos': (0, H + .02, -.06), 'Root': (-8, 0, -12), 'Head': (0, 0, -14), **L(16, 10), 'Augapfel': (-34, 0, 0), 'Augapfel.scl': (1, 1, 1), 'Halo': (40, 10, 70), 'Halo2': (-46, 0, -60), 'Halo.pos': (0, -.05, 0), **HS(1, 1), **ra(24)}), (.80, {'Root.pos': (0, B + .02, .05), 'Root': (6, 0, 4), 'Head': (14, 0, -44), **L(30, 20), 'Augapfel': (-46, 0, 0), 'Halo': (74, 0, 90), 'Halo2': (-74, 0, -80), 'Halo.pos': (0, -.10, .02), **lieg(.8)}), (.92, {'Root.pos': (0, B + .13, .07), 'Root': (3, 0, -5), 'Head': (4, 0, -52), 'Halo': (70, 6, 100), 'Halo.pos': (0, -.12, .02), **lieg(.65)}), (1.08, {'Root.pos': (0, B, .08), 'Root': (0, 0, 0), 'Head': (-4, 0, -58), **L(48, 32), 'Halo': (86, 3, 110), 'Halo2': (-84, 0, -90), 'Halo.pos': (0, -.235, .0), 'Halo2.pos': (0, -.16, .0), **lieg(1)}), (1.5, {'Root.pos': (0, B, .08), 'Head': (-6, 0, -62), **L(56, 36), 'Halo': (87, 2, 113), 'Halo2': (-86, 0, -92), 'Halo.pos': (0, -.245, .0), 'Halo2.pos': (0, -.17, .0), **lieg(1.03)})])
