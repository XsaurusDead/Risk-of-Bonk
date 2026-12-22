"""Kreaturen der Reifkrone, Teil 1: Bauteile (Eiszacken, Zotteln, Flockenzeichen) und die Vierbeiner Frostwolf und Polarfuchs."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sdfn as S3
import wesen as WE
from wesen import V3
from wteile import *
from natur import streif
from bewegung import bein as beinchen, gelenk
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
GOLD, KR, NACHT, BLAU, HELL, REIF, TIEF = '#e8b04a', '#8ff4ff', '#14284e', '#2a5ca6', '#7fb2dc', '#e9f6ff', '#0b1730'
GLUT = '#36cdf0'
EIS = ('#1c74c4', '#6fd0ee', '#f2fdff')


class Wesen(WE.Wesen):
    """Wie in der Werkstatt; für Quest bekommen Körper und harte Teile getrennte Dreiecksmengen. Passt es nicht, fallen die kleinsten Teile weg (Gesicht ausgenommen), sonst fressen die Zacken den Körper auf."""
    qteil = .42
    def qauswahl(s, P, N, UV, F, tn, zt):
        """Teile, die in die Quest-Fassung kommen, auf etwa zt Dreiecke vereinfacht; tn = Nummer des Teils je Dreieck."""
        E = getattr(s, 'qeinzeln', None)
        if E is not None:   # jedes Teil für sich: Ringe bleiben offen, Texturnähte heil; was nicht genannt ist, fällt weg
            s.qweg = [i for i in range(len(s.teile)) if i not in E]; return np.concatenate([F[tn == i] if not z or z >= (tn == i).sum() else streng(P, N, UV, F[tn == i], z) for i, z in E.items()])
        gr = np.array([np.linalg.norm(np.ptp(p['m'].P, axis=0)) for p in s.teile]); mi = np.array([(p['m'].P.max(0) + p['m'].P.min(0)) / 2 for p in s.teile])
        if s.fok is not None: gr[np.linalg.norm(mi - s.fok[0], axis=1) < 1.1 * s.fok[1]] += 9
        gr[getattr(s, 'fest', [])] += 9; weg = list(getattr(s, 'klein', [])); rest = [i for i in np.argsort(gr) if i not in set(weg) and gr[i] < 9]
        while True:
            T = F[~np.isin(tn, weg)]; T = WE_EINFACH(P, N, UV, T, zt) if len(T) > 1.05 * zt else T
            if len(T) <= 1.06 * zt or not rest: s.qweg = weg; return T
            m = max(2, int(len(rest) * .06)); weg += rest[:m]; rest = rest[m:]
    def bauen(s, *a, **k):
        def neu(P, N, UV, F, ziel):
            if ziel != s.tri[1]: return WE_EINFACH(P, N, UV, F, ziel)
            t = s.FG >= 1000; T = s.qauswahl(P, N, UV, F[t], s.FG[t] - 1000, int(s.qteil * ziel)); r = max(ziel - len(T), int(.45 * ziel)); K = WE_EINFACH(P, N, UV, F[~t], r)
            if len(K) > 1.05 * r: K = min((K, WE_EINFACH(P, N, UV, F[~t], int(.75 * r))), key=len)
            print(f'  {s.name} Quest: Teile {len(T)}, Körper {len(K)} (Ziel {r}), weggelassen {len(s.qweg)} von {len(s.teile)}', flush=True); return np.concatenate([T, K])
        WE.vereinfachen = neu; WE.oberflaeche = stueckweise(WE_FLAECHE, 1)
        for g in s.gruppen.values(): g.grundfarbe = (lambda f: lambda P, *b, **c: (stueckweise(lambda Q, *d, **e: f(Q, *d, **e)[0], 0)(P, *b, **c), None))(g.grundfarbe)
        try: return super().bauen(*a, **k)
        finally: WE.vereinfachen = WE_EINFACH; WE.oberflaeche = WE_FLAECHE
WE_EINFACH = WE.vereinfachen; WE_FLAECHE = WE.oberflaeche
def stueckweise(f, nr, n=150000):
    """Punktweise Rechnung in Blöcken; nr = Stelle der Punkte. Sonst braucht das Backen mit 2048er Textur über 6 GB."""
    def g(*a, **k):
        P = a[nr]
        if len(P) <= n: return f(*a, **k)
        R = [f(*a[:nr], P[i:i + n], *a[nr + 1:], **k) for i in range(0, len(P), n)]; return tuple(np.concatenate(x) for x in zip(*R)) if isinstance(R[0], tuple) else np.concatenate(R)
    return g
STRENG = """import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url'; const { MeshoptSimplifier: M } = await import(pathToFileURL(path.resolve(process.env.MESHOPT, 'meshopt_simplifier.module.js')).href); await M.ready; M.useExperimentalFeatures = true;
const d = process.env.ORDNER, z = +process.env.ZIEL, r = (n) => { const b = fs.readFileSync(d + '/' + n); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); }, P = new Float32Array(r('p')), A = new Float32Array(r('a')), I = new Uint32Array(r('i')); let o = I;
for (const e of [0.02, 0.05, 0.12, 0.3, 0.6]) { o = M.simplifyWithAttributes(I, P, 3, A, 5, [0.1, 0.1, 0.1, 0.3, 0.3], null, z * 3, e, [])[0]; if (o.length <= z * 3.1) break; } fs.writeFileSync(d + '/o', new Uint8Array(o.buffer, o.byteOffset, o.byteLength));"""
def streng(P, N, UV, F, ziel):
    """Ein einzelnes Teil vereinfachen, ohne Nähte zu öffnen oder Löcher zu schließen."""
    import tempfile, subprocess
    u, i = np.unique(F, return_inverse=True)
    with tempfile.TemporaryDirectory() as d: P[u].astype(np.float32).tofile(f'{d}/p'); np.c_[N[u], UV[u]].astype(np.float32).tofile(f'{d}/a'); i.astype(np.uint32).tofile(f'{d}/i'); subprocess.run(['node', '--input-type=module', '-e', STRENG], check=True, env={**os.environ, 'MESHOPT': WE.MESHOPT, 'ORDNER': d, 'ZIEL': str(ziel)}); return u[np.fromfile(f'{d}/o', np.uint32).astype(np.int64)].reshape(-1, 3)


def bunt(stops, t): x = [a for a, _ in stops]; c = np.array([lin(b) for _, b in stops]); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], 1)


def zacke(w, kn, p, q, r, c=EIS, n=6, sch=.60, fuss=.72, flach=1.0, vorn=(0, 0, 1), glow=.35, schief=.18, seed=None, klein=None):
    """Eiskristall von p nach q: sechs harte Flächen, schiefe Spitze; helle Kanten, Risse und inneres Leuchten kommen in die Textur."""
    p, q = a3(p), a3(q); h = np.linalg.norm(q - p); Q = basis(q - p, vorn); g = np.random.default_rng(int(abs(p @ [917.0, 331.0, 577.0]) * 1000) % 99991 if seed is None else seed); a = np.arange(n) * TAU / n + g.uniform(-.13, .13, n) + g.uniform(0, 1); k = g.uniform(.88, 1.1, n); ys = np.clip(sch * (1 + g.uniform(-.12, .12, n)), .2, .92); ring = lambda f, y: np.stack([np.cos(a) * r * f * k, y * h * np.ones(n), np.sin(a) * r * f * k * flach], 1); U, O = ring(fuss, 0), ring(1.0, 0); O[:, 1] = ys * h; T = V3(g.uniform(-schief, schief) * r, h, g.uniform(-schief, schief) * r * flach); V, C = [], []
    for i in range(n):
        j = (i + 1) % n; f = .80 + .26 * g.random()
        for t, l in (((U[i], O[i], U[j]), 0), ((U[j], O[i], O[j]), 0), ((O[i], T, O[j]), .14)): V += list(t); C += [f + l] * 3
    V = np.array(V); fn = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); fn = norm(fn + 1e-15); um = (fn * (V[0::3] + V[1::3] + V[2::3] - 3 * V3(0, h * .4, 0))).sum(1) < 0; F = np.arange(len(V)).reshape(-1, 3); F[um] = F[um][:, ::-1]; fn[um] *= -1
    m = M(V @ Q.T + p, np.repeat(fn @ Q.T, 3, 0), np.tile(streif('weiss', .1, .5), (len(V), 1)), np.repeat(np.array(C)[:, None], 3, 1), np.zeros(len(V)), F); fr = 3.2 / max(r, 1e-4)
    def mal(P, N, C):
        L = (P - p) @ Q; t = np.clip(L[:, 1] / h, 0, 1); an = np.arctan2(L[:, 2] / flach, L[:, 0]); d = np.abs((an[:, None] - a[None] + np.pi) % TAU - np.pi); i = d.argmin(1); R = np.hypot(L[:, 0], L[:, 2]); kante = maske(d.min(1) * R, .20 * r, .05 * r); kante = np.maximum(kante, maske(np.abs(t - np.interp(d.min(1), [0, TAU / n / 2], [0, 0]) - ys[i]) * h, .13 * r, .03 * r) * .8)
        nz = S3.nz(L, fr * .35, 3, 3); riss = maske(np.abs(S3.nz(L * [1, .45, 1], fr * .5, 11, 2)), .10, .015) * maske(nz, -.2, .4); f = np.clip(C.mean(1) / .93, .5, 1.4); X = bunt([(0, c[0]), (.45, c[1]), (1, c[2])], np.clip(t ** .9 * .92 + .13 * nz + .10, 0, 1)); X = X * (f ** 1.6)[:, None]; return np.clip(misch(X, '#ffffff', np.clip(.72 * kante + .40 * riss, 0, .9)), 0, 1)
    def gl(P, N, C): t = np.clip(((P - p) @ Q)[:, 1] / h, 0, 1); return np.clip(C * [.10, .62, .95] * (glow * (.35 + .85 * (1 - t) ** 1.3))[:, None], 0, 1)
    w.teil(m, kn, mal, gl if glow else None, rund=False)
    if klein is False: w.fest = getattr(w, 'fest', []) + [len(w.teile) - 1]
    if klein or (klein is None and h < getattr(w, 'schwelle', .050) * w.gr): w.klein = getattr(w, 'klein', []) + [len(w.teile) - 1]
    return w


def zottel(g, kn, p, d, l, r, c, k=None, haeng=.10):
    """Fellzottel: läuft spitz aus und hängt leicht."""
    p = a3(p); d = norm(a3(d)); g.kette(kn, [(*p, r), (*(p + d * l * .5 + V3(0, -haeng * l * .3, 0)), r * .66), (*(p + d * l + V3(0, -haeng * l, 0)), r * .09)], c, k=k if k is not None else r * .55)


def flocke_ab(x, y, R):
    """Abstand zu den Linien einer sechsarmigen Schneeflocke mit Halbmesser R."""
    a = np.arctan2(y, x) % (np.pi / 3); a = np.minimum(a, np.pi / 3 - a); r = np.hypot(x, y); u, v = r * np.cos(a), r * np.sin(a); d = np.where(u < R, v, np.hypot(u - R, v)); e = V3(.5, np.sqrt(3) / 2, 0)
    for s, l in ((.38, .30), (.66, .24)): du, dv = u - s * R, v; t = np.clip(du * e[0] + dv * e[1], 0, l * R); d = np.minimum(d, np.hypot(du - t * e[0], dv - t * e[1]))
    return d


def fassung(w, kn, p, n, o, b, h, d, c=KR, f=GOLD, glut=GLUT, fd=.35, tief=.3): a, g = stein(p, n, o, b, h, d, c, f, fd, tief); w.teil(a, kn, glut=glut); w.teil(g, kn)
def eisauge(w, kn, p, r, blick, form=(1.5, .62), neig=22, c='#58ecff', kern='#f4ffff', glut='#48dff0', platt=.55): w.auge(kn, p, r, blick, c, kern, c, gross=2.6, pup=.42, schlitz=1.5, form=form, neig=neig, platt=platt, glut=glut, licht=False)
def perlauge(w, kn, p, r, blick, c='#ffd23a', pup='#5a1808'):
    """Kleines Nebenauge mit wenigen Dreiecken: Farbe, Pupille und Glanz gemalt."""
    p, b = a3(p), norm(a3(blick)); l = norm(b + V3(.1, .45, .1)); mal = lambda P, N, C: misch(misch(lin(c) * np.clip(.55 + .6 * (N @ b), .2, 1.1)[:, None], pup, maske(norm(P - p) @ b, .90, .95)), '#ffffff', maske(norm(P - p) @ l, .955, .98)); w.teil(kugelteil(p, r, '#ffffff', 9), kn, mal, lambda P, N, C: C * [1.0, .8, .3] * .8)
def wurzel(w): w.K.insert(0, 'Root'); w.E['Root'] = None; w.P['Root'] = V3(0, 0, 0); w.E['Hip'] = 'Root'; w.clips = {}; return w


def vierbeiner(w, hals, jaw):
    """Gemeinsames Skelett von Wolf und Fuchs: Wurzel, Hals, Ohren, Beine mit festen Pfoten."""
    wurzel(w); gelenk(w, 'Neck', 'Chest', 'Head', hals); w.P['Jaw'] = V3(*jaw); w.F = {}
    for s in (1, -1):
        for q in (0, 1): w.F[s, q] = beinchen(w, f'Leg{s}{q}', f'Knee{s}{q}', f'Foot{s}{q}')
from k_wesen_bew import *


@wesen('FrostWolf', 'Frostwolf')
def frostwolf():
    w = Wesen('FrostWolf', 'Frostwolf', f'{ALT}/FrostWolf.json', 1.5, (12000, 4000), 1024, 3, .022); g = w.g('leib', 'fell', amp=1.25); A, D, W, F_, G = '#2f62a4', '#1b3868', '#e6f2fb', '#8fb6d8', '#4f86bf'
    vierbeiner(w, (0, .800, .335), (0, .880, .640)); [w.knochen(f'Ohr{s}', 'Head', (s * .100, 1.085, .530)) for s in (1, -1)]; w.knochen('Amulett', 'Chest', (0, .606, .530), (150, 7, 3)); w.P['Tail2'] = V3(.03, .500, -1.150); w.feder += [('Tail1', (120, 9, .4)), ('Tail2', (95, 8, .5))]; w.spitze = {'Tail2': V3(0, -.05, -.30), 'Amulett': V3(0, -.12, .02)}
    # Rumpf, Hals, Kopf
    g.kette('Hip', [(0, .690, -.42, .150), (0, .675, -.22, .158)], A); g.kette(['Hip', 'Chest', 'Chest'], [(0, .675, -.22, .158), (0, .665, .02, .180), (0, .690, .22, .215), (0, .730, .34, .200)], A, sx=.95); g.ei('Chest', (0, .570, .27), (.150, .185, .185), F_); g.kette(['Neck', 'Neck'], [(0, .790, .36, .190), (0, .880, .46, .168), (0, .955, .545, .150)], A)
    g.ei('Head', (0, .995, .600), (.172, .140, .164), A); g.ei('Head', (0, 1.055, .590), (.100, .062, .115), D, k=.03); g.kette('Head', [(0, .965, .700, .120), (0, .940, .850, .090), (0, .932, .990, .077), (0, .930, 1.070, .060)], [W, W, W], sx=1.08, k=.028); g.kette('Head', [(0, 1.042, .730, .050), (0, 1.002, .880, .042), (0, .982, 1.030, .036)], G, k=.022)
    g.kette('Jaw', [(0, .865, .640, .078), (0, .838, .820, .060), (0, .842, .975, .045)], W, sx=1.22, k=.012); g.kette('Jaw', [(0, .835, .74, .040), (0, .770, .80, .008)], W, k=.025)
    for s in (1, -1):
        g.ei('Head', (s * .120, .935, .610), (.075, .078, .105), F_, k=.03); g.kette('Head', [(s * .026, 1.040, .765, .024), (s * .086, 1.078, .715, .036), (s * .145, 1.102, .620, .018)], D, k=.012); g.kette('Head', [(s * .050, .945, .800, .030), (s * .046, .930, .960, .027), (s * .034, .925, 1.060, .024)], W, k=.014)
        E = f'Ohr{s}'; se = (1, 0, -s * .3); g.kette(E, [(s * .100, 1.070, .535, .078), (s * .128, 1.185, .515, .064), (s * .165, 1.385, .490, .005)], [A, D], sy=.42, seite=se, k=.03); g.kette(E, [(s * .106, 1.115, .575, .046), (s * .132, 1.195, .548, .037), (s * .158, 1.315, .520, .004)], D, sy=.5, seite=se, k=.010, op=1)
        for x, y, z, dx, dy, dz, l, r, c in ((.115, .930, .600, .75, -.35, -.55, .20, .052, W), (.125, .985, .575, .80, .05, -.60, .20, .050, F_), (.105, .880, .600, .55, -.75, -.35, .18, .048, W), (.115, 1.035, .555, .70, .30, -.65, .16, .042, A)): zottel(g, 'Head', (s * x, y, z), (s * dx, dy, dz), l, r, c)   # Backenbart
        for x, y, z, dx, dy, dz, l, c, kn in ((.155, .900, .455, .60, -.10, -.80, .24, A, 'Neck'), (.150, .820, .445, .65, -.50, -.60, .24, F_, 'Neck'), (.185, .800, .300, .55, -.05, -.85, .27, A, 'Chest'), (.190, .700, .320, .55, -.55, -.62, .26, F_, 'Chest'), (.110, .960, .430, .45, .42, -.80, .22, D, 'Neck'), (.120, .905, .300, .42, .32, -.85, .25, D, 'Chest'), (.185, .690, .100, .45, -.20, -.88, .22, A, 'Chest')): zottel(g, kn, (s * x, y, z), (s * dx, dy, dz), l, .066, c)   # Halsmähne
        for x, y, z, l in ((.050, .660, .455, .21), (.105, .600, .400, .19), (.045, .520, .400, .17), (.085, .480, .280, .14)): zottel(g, 'Chest', (s * x, y, z), (s * .25, -.85, .32), l, .058, W)   # Brustzotteln
        for x, y, z, l in ((.090, .560, -.02, .13), (.085, .580, -.16, .12), (.095, .600, -.30, .12)): zottel(g, 'Chest' if z > -.1 else 'Hip', (s * x, y, z), (s * .18, -.75, -.55), l, .050, F_)
        # Beine
        Lv, Kv, Fv, Lh, Kh, Fh = (f'{a}{s}{b}' for b in (0, 1) for a in ('Leg', 'Knee', 'Foot')); x = s * .157
        g.ei(Lv, (s * .135, .660, .300), (.095, .180, .130), A, (-10, 0, s * 5)); g.kette([Lv, Kv, Kv], [(s * .150, .570, .335, .088), (x, .410, .314, .062), (x, .270, .340, .047), (x, .150, .368, .046)], [G, W, W]); zottel(g, Kv, (x, .400, .295), (s * .1, -.25, -.9), .10, .032, F_)
        g.ei(Lh, (s * .125, .630, -.325), (.105, .185, .165), A, (14, 0, s * 5)); g.kette([Lh, Lh, Kh, Kh], [(s * .140, .560, -.300, .112), (s * .152, .425, -.205, .074), (x, .395, -.200, .062), (x, .275, -.295, .044), (x, .165, -.375, .046)], [A, G, W, W]); zottel(g, Kh, (x, .200, -.385), (0, .45, -.85), .09, .030, F_); zottel(g, Lh, (s * .165, .52, -.42), (s * .15, -.55, -.75), .15, .055, F_)
        for F, fz in ((Fv, .368), (Fh, -.376)):
            g.kette(F, [(x, .150, fz, .046), (x, .075, fz + .030, .056)], W, k=.02); g.ei(F, (x, .058, fz + .075), (.074, .052, .090), W, k=.02)
            for dx in (-.050, -.017, .017, .050): g.ei(F, (x + dx, .036, fz + .142 + (.014 if abs(dx) < .03 else 0)), (.0205, .034, .038), W, k=.007)
            for a in (-60, 0, 60, 150, 210): t = np.radians(a); zottel(g, F, (x + np.sin(t) * .030, .150, fz + np.cos(t) * .030), (np.sin(t) * .6, -.75, np.cos(t) * .6 - .1), .080, .026, W)
    # Schweif
    T = [w.P[f'Tail{i}'] for i in range(3)]; g.kette(['Tail0', 'Tail0', 'Tail1', 'Tail2', 'Tail2'], [(0, .715, -.470, .082), (0, .690, -.660, .112), (*T[1], .142), (*T[2], .122), (.03, .455, -1.320, .070), (.03, .440, -1.475, .008)], [A, A, A, F_, W], k=.05, zieh=1.5)
    for i in range(11): a = i * 2.4; z = -.68 - i * .062; kn = 'Tail0' if z > -.84 else 'Tail1' if z > -1.12 else 'Tail2'; y = np.interp(-z, [.47, .862, 1.167, 1.4], [.715, .628, .49, .45]); d = V3(np.cos(a), np.sin(a) * .9 - .1, 0); zottel(g, kn, V3(0, y, z) + d * .085, d * .62 + V3(0, 0, -.8), .20, .060, (A, F_, G)[i % 3] if z > -1.15 else W)
    def malen(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 8, 9, 3); n2 = S3.nz(P, 22, 4, 2); C = misch(C, D, .62 * maske(N[:, 1] + .3 * n, .40, .95) * maske(z, .60, .3)); C = misch(C, W, .70 * maske(-N[:, 1] + .3 * n, .30, .80) * maske(y, .42, .50) * maske(y, .70, .60)); m = maske(N[:, 1] + .34 * n + .42 * n2 + .20 * S3.nz(P * [1, 1, .35], 46, 8, 2), .62, 1.25) * maske(y, .55, .7); C = misch(C, '#f4fbff', .72 * m)   # Reif auf dem Rücken
        C = misch(C, W, .9 * maske(z, .74, .84) * maske(y + .012 * n - .16 * maske(z, .92, .72), .972, .940)); C = misch(C, '#0c1a33', .92 * maske(np.abs(y - .893 + .02 * maske(z, .8, 1.05)), .016, .006) * maske(z, .70, .76)); C = misch(C, '#0c1424', maske(z, 1.090, 1.115) * maske(y, .895, .915))
        for s in (1, -1):
            d = np.linalg.norm((P - [s * .088, 1.030, .742]) * [.85, 1.55, .7], axis=1); C = misch(C, '#0c1a36', maske(d, .088, .058)); C = misch(C, '#f4fbff', .8 * maske(np.abs(d - .102), .014, .004) * maske(y, 1.00, 1.03)); C = misch(C, '#7fc8ea', .7 * maske(np.linalg.norm((P - [s * .132, 1.18, .55]) * [1, .55, 1.4], axis=1), .075, .035) * maske(N[:, 2], .3, .6))
        s = np.sin(z * 30 + 3.2 * n + 6 * y); C = C * (1 + .20 * (s * maske(y, .52, .62) * maske(z, .42, .25) * maske(z, -.50, -.40))[:, None]); r, _ = rune(P); return misch(C, '#d8fbff', r)
    def rune(P): q = np.abs(P[:, 0]); d = flocke_ab(P[:, 2] - .235, P[:, 1] - .700, .085); return maske(d, .0115, .006) * maske(q, .12, .15) * (P[:, 1] > .55), d   # Flockenzeichen auf der Schulter
    def glueht(P, C, N, g): r, d = rune(P); return lin(GLUT) * np.clip(r + .20 * maske(d, .040, .0) * maske(np.abs(P[:, 0]), .12, .15) * (np.abs(P[:, 2] - .235) < .14), 0, 1)[:, None]
    g.malen.append(malen); g.glut = glueht
    # Eiskamm vom Nacken bis zum Schweif, Eisbüschel auf den Schultern
    for i, (y, z, h, kn) in enumerate(((1.105, .530, .11, 'Head'), (1.060, .455, .17, 'Neck'), (.985, .360, .22, 'Neck'), (.925, .250, .25, 'Chest'), (.875, .130, .23, 'Chest'), (.845, .015, .20, 'Chest'), (.828, -.100, .18, 'Hip'), (.828, -.215, .16, 'Hip'), (.830, -.325, .14, 'Hip'), (.820, -.430, .11, 'Hip'))):
        zacke(w, kn, (0, y - .045, z), (0, y + h * .78, z - h * .72), .030 + h * .055, flach=.75, glow=.45)
        for s in (1, -1): zacke(w, kn, (s * .050, y - .055, z - .035), (s * (.060 + h * .42), y + h * .46, z - .04 - h * .62), .020 + h * .040, n=5, flach=.8)
    for s in (1, -1):
        for x, y, z, dx, dy, dz, h, r in ((.185, .800, .280, .70, .62, -.35, .20, .034), (.200, .770, .345, .85, .30, -.10, .14, .027), (.200, .765, .200, .72, .35, -.62, .17, .028), (.175, .835, .215, .45, .80, -.50, .14, .024), (.150, .775, -.330, .62, .62, -.48, .15, .028), (.160, .735, -.400, .70, .20, -.70, .12, .023), (.165, .745, -.270, .82, .40, -.20, .10, .021)): d = norm(V3(s * dx, dy, dz)); p = V3(s * x, y, z) - d * .045; zacke(w, 'Chest' if z > 0 else 'Hip', p, p + d * (h + .045), r, n=5)
        eisauge(w, 'Head', (s * .086, 1.028, .738), .036, (s * .45, .06, .88), (1.5, .68), 22)
        for z, x, l in ((1.030, .052, .080), (.985, .064, .034), (.94, .068, .030), (.89, .073, .028), (.84, .078, .026)): w.teil(dorn((s * x, .902, z), (s * x * .96, .902 - l, z + .006), l * .19 + .004, '#dcecf6', '#ffffff', (s * .04, 0, .08), 6, 3, 'weiss'), 'Head')
        for z, x, l in ((.995, .040, .056), (.95, .050, .026), (.90, .057, .024), (.85, .062, .024)): w.teil(dorn((s * x, .868, z - .02), (s * x * 1.05, .868 + l, z - .016), l * .20 + .004, '#dcecf6', '#ffffff', (0, 0, .05), 6, 3, 'weiss'), 'Jaw')
        for i, (dy, dz) in enumerate(((0, 0), (-.018, -.03), (.018, -.03))): p = V3(s * .068, .945 + dy, 1.01 + dz); w.teil(dorn(p, p + V3(s * .19, .015 + dy * 2.4, -.07 - .02 * i), .0042, '#e8f6ff', '#ffffff', (0, .05, 0), 3, 3, 'weiss', .5), 'Head')
        for q, fz in ((0, .368), (1, -.376)):
            F, L, x = f'Foot{s}{q}', f'Knee{s}{q}', s * .157; z0 = .357 if q == 0 else -.322; ax = (0, 1, -.22) if q == 0 else (0, 1, .85); y0 = .205 if q == 0 else .232; w.teil(reif((x, y0, z0), ax, .046, .050, .015, GOLD, 16), L); w.teil(reif((x, y0 + .042, z0 + (-.006 if q == 0 else .034)), ax, .049, .020, .009, '#27497e', 16, 1, 'leder', False), L); fassung(w, L, V3(x + s * .058, y0, z0), (s, 0, 0), (0, 1, 0), .017, .024, .010)
            for dx in (-.050, -.017, .017, .050): p = V3(x + dx, .044, fz + .168 + (.014 if abs(dx) < .03 else 0)); w.teil(dorn(p, p + V3(dx * .1, -.038, .066), .0145, '#4aa8dc', '#f2fdff', (0, .20, 0), 6, 4, 'weiss'), F, glut='#0c4a66'); w.fest = getattr(w, 'fest', []) + [len(w.teile) - 1]
            for a, h in ((-1.0, .075), (.0, .095), (1.0, .075)): d = V3(s * np.cos(a), .42, np.sin(a) - .2); p = V3(x, y0 + .045, z0) + norm(d) * .035; zacke(w, L, p, p + norm(d) * h, .014, n=4)
    # Halsband mit Rautenamulett
    N_ = V3(0, .86, .52); hb = [(np.sin(a) * .212, .790 - .172 * np.cos(a), .395 + .118 * np.cos(a)) for a in np.linspace(0, TAU, 33)]; w.teil(rohr(hb, 1.0, stoff='leder', c='#1d3c70', quer=[(-.012, -.026), (.012, -.026), (.012, .026), (-.012, .026)], geschlossen=True, up=norm(N_)), 'Neck')
    for a in np.linspace(0, TAU, 13)[:-1]: p = V3(np.sin(a) * .226, .790 - .183 * np.cos(a), .395 + .126 * np.cos(a)); w.teil(kugelteil(p, .0125, GOLD, 7, 'metall'), 'Neck')
    w.teil(reif((0, .604, .528), (1, 0, 0), .018, .010, .006, GOLD, 12), 'Neck'); fassung(w, 'Amulett', (0, .535, .540), (0, .10, 1), (0, 1, 0), .046, .072, .028, fd=.42); w.teil(kugelteil((0, .454, .543), .012, GOLD, 8, 'metall'), 'Amulett'); zacke(w, 'Amulett', (0, .450, .543), (0, .395, .546), .010, n=5)
    for i, x in enumerate((-.045, 0, .045)): zacke(w, 'Jaw', (x * .8, .815, .79 + .02 * (i == 1)), (x * .9, .735 - .035 * (i == 1), .795), .012, n=5)   # Eisbart
    w.teil(blatt3((0, .888, .70), (0, .02, 1), (0, 1, 0), .30, .080, '#3c78c0', '#8fd0f0', 'rund', 6, .14, -.02, .05, 'weiss'), 'Jaw'); w.teil(kugelteil((0, .962, 1.115), (.050, .038, .036), '#0c1322', 12), 'Head'); w.teil(kugelteil((.012, .982, 1.141), (.012, .007, .007), '#c8dcec', 6), 'Head'); fassung(w, 'Head', (0, 1.092, .688), (0, .55, .83), (0, 1, 0), .026, .048, .020); w.fokus((0, 1.0, .78), .30, 1.6)
    wolf_bewegung(w); return w


@wesen('PolarFox', 'Polarfuchs', 'Tier')
def polarfuchs():
    w = Wesen('PolarFox', 'Polarfuchs', f'{ALT}/PolarFox.json', .74, (7600, 2500), 1024, 3, .022, 'Pelt'); g = w.g('leib', 'fell', amp=1.45); W, S_, B, D = '#f7fbff', '#c3d5ea', '#93aed0', '#5d7aa6'
    vierbeiner(w, (0, .372, .155), (0, .436, .325)); [w.knochen(f'Ohr{s}', 'Head', (s * .062, .560, .262)) for s in (1, -1)]; w.P['Tail2'] = V3(.02, .262, -.650); w.feder += [('Tail1', (110, 9, .5)), ('Tail2', (85, 8, .6))]; w.spitze = {'Tail2': V3(0, .02, -.20)}
    g.kette('Hip', [(0, .335, -.205, .094), (0, .330, -.10, .096)], W); g.kette(['Hip', 'Chest', 'Chest'], [(0, .330, -.10, .096), (0, .326, .02, .100), (0, .335, .12, .112), (0, .350, .18, .104)], W); g.ei('Chest', (0, .285, .150), (.080, .092, .095), W); g.kette('Neck', [(0, .375, .175, .100), (0, .425, .225, .090), (0, .468, .262, .082)], W)
    g.ei('Head', (0, .490, .292), (.096, .080, .086), W); g.ei('Head', (0, .520, .285), (.064, .040, .062), W, k=.02); g.kette('Head', [(0, .474, .345, .062), (0, .461, .410, .043), (0, .456, .470, .032), (0, .455, .498, .025)], W, k=.020); g.kette('Jaw', [(0, .431, .335, .038), (0, .424, .400, .027), (0, .427, .455, .019)], W, sx=1.18, k=.007)
    for s in (1, -1):
        g.ei('Head', (s * .062, .458, .305), (.044, .042, .054), W, k=.02); g.kette('Head', [(s * .018, .514, .372, .010), (s * .046, .528, .350, .015), (s * .074, .530, .305, .010)], W, k=.010)
        E = f'Ohr{s}'; se = (1, 0, -s * .3); g.kette(E, [(s * .062, .548, .268, .052), (s * .078, .610, .258, .050), (s * .092, .668, .250, .024)], [W, W], sy=.46, seite=se, k=.018); g.kette(E, [(s * .067, .570, .298, .030), (s * .079, .612, .286, .029), (s * .089, .650, .274, .012)], B, sy=.55, seite=se, k=.006, op=1)
        for x, y, z, dx, dy, dz, l in ((.070, .460, .295, .80, -.30, -.45, .095), (.074, .490, .280, .85, .02, -.50, .085), (.062, .430, .300, .60, -.72, -.25, .090), (.060, .520, .268, .70, .30, -.62, .070)): zottel(g, 'Head', (s * x, y, z), (s * dx, dy, dz), l, .030, W)
        for x, y, z, dx, dy, dz, l, kn in ((.076, .430, .215, .60, -.15, -.75, .115, 'Neck'), (.072, .385, .225, .55, -.62, -.45, .115, 'Neck'), (.094, .370, .130, .55, -.05, -.82, .115, 'Chest'), (.094, .320, .140, .50, -.58, -.60, .110, 'Chest'), (.050, .465, .195, .40, .45, -.78, .095, 'Neck'), (.050, .435, .110, .35, .32, -.86, .105, 'Chest'), (.090, .330, .010, .45, -.30, -.82, .100, 'Chest'), (.084, .345, -.100, .45, -.10, -.86, .100, 'Hip'), (.085, .300, -.200, .40, -.45, -.76, .100, 'Hip')): zottel(g, kn, (s * x, y, z), (s * dx, dy, dz), l, .036, W if y > .34 else S_)
        for x, y, z, l in ((.024, .330, .240, .105), (.052, .300, .210, .095), (.022, .262, .205, .085), (.045, .240, .130, .075), (.045, .245, .02, .070), (.040, .255, -.08, .065)): zottel(g, 'Chest' if z > -.05 else 'Hip', (s * x, y, z), (s * .25, -.85, .30 if z > .1 else -.45), l, .030, W if z > .1 else S_)
        Lv, Kv, Fv, Lh, Kh, Fh = (f'{a}{s}{b}' for b in (0, 1) for a in ('Leg', 'Knee', 'Foot')); x = s * .077
        g.ei(Lv, (s * .068, .322, .148), (.050, .090, .066), W, (-10, 0, s * 5)); g.kette([Lv, Kv, Kv], [(s * .074, .278, .164, .048), (x, .200, .154, .036), (x, .135, .167, .029), (x, .076, .180, .028)], [W, W, S_])
        g.ei(Lh, (s * .064, .310, -.160), (.058, .094, .084), W, (14, 0, s * 5)); g.kette([Lh, Lh, Kh, Kh], [(s * .070, .275, -.148, .060), (s * .076, .208, -.100, .042), (x, .194, -.098, .036), (x, .135, -.145, .027), (x, .082, -.183, .028)], [W, W, W, S_]); zottel(g, Kh, (x, .100, -.188), (0, .45, -.85), .045, .017, S_)
        for F, fz in ((Fv, .180), (Fh, -.184)):
            g.kette(F, [(x, .074, fz, .028), (x, .038, fz + .012, .033)], W, k=.01); g.ei(F, (x, .030, fz + .036), (.040, .028, .046), W, k=.01)
            for dx in (-.026, -.009, .009, .026): g.ei(F, (x + dx, .019, fz + .070 + (.007 if abs(dx) < .015 else 0)), (.0115, .018, .020), W, k=.004)
            for a in (-70, 0, 70, 180): t = np.radians(a); zottel(g, F, (x + np.sin(t) * .017, .076, fz + np.cos(t) * .017), (np.sin(t) * .6, -.75, np.cos(t) * .6 - .1), .042, .015, W)
            for dx in (-.026, -.009, .009, .026): p = V3(x + dx, .020, fz + .084 + (.007 if abs(dx) < .015 else 0)); w.teil(dorn(p, p + V3(0, -.015, .022), .0055, '#3a4660', '#8a9ab8', (0, .15, 0), 5, 2, 'weiss'), F)
        b = (s * .55, .08, .83); w.knochen(f'Eye{s}', 'Head', (s * .055, .500, .358)); w.lid(g, f'Eye{s}', (s * .055, .500, .358), .0268, b, W, .92, 6, k=.006); w.auge(f'Eye{s}', (s * .055, .500, .358), .0268, b, '#ffae34', gross=1.15, pup=.62, platt=.85, form=(1.10, 1))
        for i, (dy, dz) in enumerate(((0, 0), (-.007, -.009), (.007, -.008))): p = V3(s * .028, .459 + dy, .462 + dz); w.teil(dorn(p, p + V3(s * .100, .008 + dy * 2.4, -.028 - .008 * i), .0018, '#ffffff', '#ffffff', (0, .05, 0), 3, 3, 'weiss', .5), 'Head')
        for z, x, l in ((.468, .0205, .020), (.443, .026, .010), (.418, .030, .010)): w.teil(dorn((s * x, .443, z), (s * x, .443 - l, z + .002), l * .20 + .0015, '#f0f6fc', '#ffffff', (0, 0, .08), 5, 2, 'weiss'), 'Head')
    T = [w.P[f'Tail{i}'] for i in range(3)]; g.kette(['Tail0', 'Tail0', 'Tail1', 'Tail2', 'Tail2'], [(0, .350, -.225, .048), (0, .335, -.320, .074), (*T[1], .098), (*T[2], .092), (.02, .262, -.780, .062), (.02, .285, -.890, .010)], W, k=.03, zieh=1.5)
    for i in range(16): a = i * 2.4; z = -.30 - i * .034; kn = 'Tail0' if z > -.40 else 'Tail1' if z > -.62 else 'Tail2'; y = np.interp(-z, [.225, .422, .65, .85], [.35, .308, .262, .27]); d = V3(np.cos(a), np.sin(a) * .9 - .05, 0); zottel(g, kn, V3(0, y, z) + d * .058, d * .62 + V3(0, 0, -.8), .115, .036, (W, S_, W)[i % 3])
    def malen(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 16, 9, 3); C = misch(C, S_, .55 * maske(-N[:, 1] + .3 * n, .15, .85) * maske(z, .40, .30)); C = misch(C, B, .38 * maske(n, .15, .65) * maske(N[:, 1], .2, .9) * maske(z, .26, .15)); C = misch(C, '#a9c6e6', .55 * maske(z + .05 * n, -.68, -.86)); C = misch(C, S_, .45 * maske(q + .01 * n, .028, .008) * maske(z, .34, .42) * maske(N[:, 1], .2, .5))
        C = misch(C, '#2a3042', .92 * maske(np.abs(y - .4425 + .010 * maske(z, .39, .48)), .0062, .0024) * maske(z, .365, .39)); C = misch(C, '#1a1c28', maske(z, .500, .510) * maske(y, .440, .448))
        for s in (1, -1): d = np.linalg.norm((P - [s * .058, .500, .362]) * [1, 1.30, .8], axis=1); C = misch(C, '#1e2438', maske(d, .0360, .0310)); C = misch(C, '#e8b8bc', .75 * maske(np.linalg.norm((P - [s * .076, .612, .275]) * [1, .55, 1.4], axis=1), .040, .018) * maske(N[:, 2], .3, .6)); C = misch(C, D, .5 * maske(y, .650, .690) * maske(q, .06, .07))
        return C
    g.malen.append(malen); w.teil(kugelteil((0, .468, .518), (.0185, .0145, .0135), '#12141c', 12), 'Head'); w.teil(kugelteil((.004, .476, .528), (.0045, .0026, .0026), '#e4ecf6', 6), 'Head'); w.teil(blatt3((0, .438, .36), (0, .02, 1), (0, 1, 0), .135, .030, '#c8566c', '#f090a0', 'rund', 5, .14, -.02, .05, 'weiss'), 'Jaw')
    w.fokus((0, .485, .36), .16, 1.75); fuchs_bewegung(w); return w
