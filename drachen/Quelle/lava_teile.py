"""Anbauteile des Lavadrachen: Hörner, Krallen, Zähne, Augen, Zunge, Rückenkamm, Panzerschilde, Schwanzklinge, Schlote, Flügel. Dazu die Hautgewichte des Körpers."""
import numpy as np
from kern import *
from teile import *
import lava_form as LF
from lava_form import S, K, KS, KIEFER, unterkiefer, AUGE, ZEHEN
NB = len(S.B); I = S.I


# ================================================================ Hautgewichte
def kette_w(s, stuetz, namen, weich=0.42):
    """Weiche Zuordnung entlang einer Kette: s je Ecke, stuetz: Lage der Gelenke, namen: Knochen ab jedem Gelenk."""
    W = np.zeros((len(s), NB)); st = np.asarray(stuetz, float); r = np.ones(len(s))
    for i in range(len(st) - 1, 0, -1):
        b = weich * min(st[i] - st[i - 1], (st[i + 1] - st[i]) if i + 1 < len(st) else 9e9); t = ss(st[i] - b, st[i] + b, s); W[:, I[namen[i]]] += r * t; r = r * (1 - t)
    W[:, I[namen[0]]] += r; return W


def lauf(V, pts):
    """Lauflänge des nächsten Punktes auf einem Streckenzug."""
    p = np.asarray(pts, float); o = 0; best = np.full(len(V), 1e9); s = np.zeros(len(V))
    for a, b in zip(p, p[1:]): d = b - a; l = np.linalg.norm(d); h = np.clip((V - a) @ d / l ** 2, 0, 1); q = np.linalg.norm(V - a - h[:, None] * d, axis=1); m = q < best; best[m] = q[m]; s[m] = o + h[m] * l; o += l
    return s


def gelenke(pts): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.asarray(pts, float), axis=0), axis=1))]


def gewichte(feld, V):
    """Hautgewichte je Ecke (Ecken x Knochen) für Punkte auf dem Körper, linke Seite (x >= 0)."""
    D, Q = feld.gruppen(V); s = Q[:, 0]; L = feld.lofts[0]
    def sz(n): p = S[n]; return L[np.argmin((L[:, 0] - p[2]) ** 2 + (L[:, 1] - p[1]) ** 2), 6]
    ri = [f'Tail{i}' for i in range(10, 0, -1)] + ['Hips', 'Spine', 'Spine2', 'Chest'] + [f'Neck{i}' for i in range(1, 6)] + ['Head']
    # Schwanz läuft rückwärts: das Gelenk Tail_i begrenzt die Knochen Tail_i (hinten) und Tail_(i-1) (vorn)
    st = [-1] + [sz(f'Tail{i}') for i in range(9 + 1, 0, -1)] + [sz(n) for n in ri[11:]]; nm = ri
    T = kette_w(s, st, nm); W = np.zeros_like(T); R = D - D.min(1, keepdims=True); tau = np.array([.075, .06, .045, .075, .085, .075, .06])[:D.shape[1]]; g = np.exp(-(R / tau) ** 1.3)
    # Kopf und Hals trennt die Lauflänge, nicht der Abstand
    g /= g.sum(1, keepdims=True); W += T * g[:, :1]; W[:, I['Head']] += g[:, 1]; W[:, I['Jaw']] += g[:, 2]
    sh = np.exp(-(np.linalg.norm((V - S['ClavL'] - [.25, -.05, -.1]) / [.55, .5, .55], axis=1)) ** 2) * .55 * g[:, 0]; W *= (1 - sh / np.maximum(W.sum(1), 1e-9))[:, None]; W[:, I['ClavL']] += sh
    for gi, kn, ende, wo in ((3, ['ArmL', 'ForeL', 'HandL', 'FingersL'], S['FingersL'] + [0, -.06, .6], 'ClavL'), (4, ['ThighL', 'ShinL', 'FootL', 'ToesL'], S['ToesL'] + [0, -.07, .76], 'Hips'), (5, ['WingL', 'WingForeL', 'WingHandL'], S.hand + (S.hand - S['WingForeL']) * .3, 'Chest'), *getattr(LF, 'GLIEDER', ())):
        p = [S[n] for n in kn] + [np.array(ende)]; gl = gelenke(p); W += kette_w(lauf(V, p), gl[:-1], kn, .30 if gi != 5 else .34) * g[:, gi:gi + 1]
    for n, r_, m in (('Kehle', (.45, .62, .50), .75), ('Brust', (1.0, 1.0, 1.05), .60)):   # Anteil, der sich mit aufbläht
        w = np.exp(-(np.linalg.norm((V - S[n]) / r_, axis=1)) ** 2 * 1.4) * m * g[:, 0]; W *= (1 - w / np.maximum(W.sum(1), 1e-9))[:, None]; W[:, I[n]] += w
    return W / W.sum(1, keepdims=True)


def vier(W):
    """Stärkste vier Gewichte je Ecke."""
    j = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, j, 1); w[w < .004] = 0; w /= w.sum(1, keepdims=True); j[w == 0] = 0; return j, w


def dicht(t):
    W = np.zeros((len(t.V), NB), np.float32)
    for k, w in t.W.items(): W[:, I[k]] += w
    return W


# ================================================================ Anbauteile (linke Seite und Mitte)
def mitte_oben(feld, s, w=0.0):
    """Punkt, Normale und Laufrichtung (nach hinten) auf dem Rücken bei Lauflänge s, um w Grad zur Seite gekippt."""
    L = feld.lofts[0]; f = lambda k: np.interp(s, L[:, 6], L[:, k]); z, y, b, hu, tz, ty = f(0), f(1), f(2), f(3), f(7), f(8); n = unit(np.array([0, tz, -ty])); a = np.radians(w); p = np.array([0, y, z]) + n * hu * np.cos(a) + np.array([1, 0, 0]) * b * np.sin(a)
    p = feld.auf(p[None])[0] if w else feld.auf(np.array([[1e-4, p[1], p[2]]]))[0] * [0, 1, 1]; nn = feld.normal(p[None])[0] if w else n; return p, nn, -np.array([0, ty, tz])


def bauen(feld, q=1.0):
    """q: Feinheit (1 = PC). Rückgabe: (Teile nur links, Teile in der Mitte)."""
    r = np.random.default_rng(7); li, mi = [], []; k = lambda *p: np.array(p, float) * KS + K; g = lambda n, m=3: max(m, int(round(n * q)))
    # ---- Hörner
    H = lambda pts, r_, **a: horn([k(*p) for p in pts], r_ * KS, **a).an('Head')
    li.append(H([(.225, .27, .04), (.32, .43, -.24), (.45, .53, -.62), (.52, .66, -1.02), (.48, .92, -1.36), (.40, 1.18, -1.52)], .118, nu=g(46), nv=g(20, 7), ringe=15, tief=.055, riefen=7, rtief=.05, nr=0, wulst=.18))
    li.append(H([(.315, .14, -.02), (.47, .17, -.28), (.61, .15, -.62), (.67, .22, -.94), (.65, .36, -1.18)], .080, nu=g(36), nv=g(16, 6), ringe=11, tief=.055, riefen=6, rtief=.05, nr=1, wulst=.18))
    li.append(H([(.330, -.05, -.04), (.45, -.09, -.26), (.55, -.11, -.52), (.58, -.07, -.76)], .058, nu=g(26), nv=g(12, 5), ringe=7, tief=.05, nr=1, wulst=.18))
    for z, l, r_ in ((.44, .15, .030), (.29, .22, .040), (.13, .30, .050)): y = np.interp(z, [-.1, .2, .45], [.33, .345, .325]); x = np.interp(z, [0, .45], [.30, .262]); li.append(H([(x, y, z), (x + .30 * l, y + .62 * l, z - .30 * l), (x + .42 * l, y + 1.0 * l, z - .95 * l)], r_, nu=g(12), nv=g(10, 5), nr=1, wulst=.2))   # Brauenstacheln
    for z, l, r_ in ((1.02, .13, .040), (.80, .17, .046), (.56, .14, .042)): y = np.interp(z, [.5, .8, 1.05], [.30, .20, .152]); mi.append(H([(0, y, z), (0, y + .55 * l, z + .02), (0, y + l, z - .45 * l)], r_, nu=g(12), nv=g(10, 5), nr=1, wulst=.25, flach=.7))   # Nasenhörner
    U = lambda pts, r_, **a: horn([unterkiefer(np.array(p, float) * KS) for p in pts], r_ * KS, **a).an('Jaw')
    for z, l in ((.06, .30), (.26, .25), (.46, .19), (.66, .14)): x = np.interp(z, [0, .4, .7], [.305, .27, .205]); li.append(U([(x, -.33, z), (x + .32 * l, -.33 - .45 * l, z - .38 * l), (x + .42 * l, -.33 - .60 * l, z - 1.0 * l)], .040 * (l / .25) ** .5, nu=g(12), nv=g(10, 5), nr=1, wulst=.2))   # Kieferstacheln
    for x, z, l in ((.055, 1.20, .20), (.10, 1.04, .13)): li.append(U([(x, -.35, z), (x + .1 * l, -.35 - .55 * l, z + .02), (x + .15 * l, -.35 - l, z - .30 * l)], .036, nu=g(12), nv=g(10, 5), nr=1, wulst=.2))   # Kinnstacheln
    # ---- Zähne: obere Reihe auf der Lefzenlinie, untere greift dazwischen
    ol = np.array([(.300, -.108, .38), (.262, -.122, .52), (.225, -.120, .68), (.192, -.102, .86), (.170, -.100, 1.04), (.140, -.125, 1.20), (.080, -.160, 1.33), (.018, -.168, 1.375)]); ul = np.array([(.250, -.140, .38), (.214, -.142, .54), (.180, -.142, .76), (.155, -.140, .98), (.125, -.135, 1.14), (.070, -.128, 1.235), (.018, -.128, 1.262)])
    def reihe(linie, n, lang, dick, unten):
        l = gelenke(linie); x = np.linspace(0, l[-1], n)
        for i, a in enumerate(x):
            p = np.array([np.interp(a, l, linie[:, c]) for c in range(3)]); t = a / l[-1]; gr = lang(t) * r.uniform(.85, 1.12); d = dick * (gr / .10) ** .55; aus = unit(np.array([p[0], 0, .1 * t])) * .18 * gr
            s = 1 if unten else -1; bas = p - np.array([0, s * .035, 0]); spit = p + np.array([0, s * gr, -.10 * gr]) + aus * .6; m = p + np.array([0, s * gr * .5, .03 * gr]) + aus; f = U if unten else H; li.append(f([bas, m, spit], d, nu=g(9), nv=g(8, 4), art='zahn', nr=0, spitz=1.25))
    reihe(ol, 15, lambda t: .075 + .085 * np.exp(-((t - .78) / .06) ** 2) + .05 * np.exp(-((t - .42) / .10) ** 2), .019, False); reihe(ul, 13, lambda t: .062 + .075 * np.exp(-((t - .86) / .07) ** 2) + .035 * np.exp(-((t - .5) / .12) ** 2), .018, True)
    # ---- Augen und Lider
    c = k(*(AUGE - [.050, .004, .010])); vor = unit(np.array([.80, .02, .60])); li.append(kugel(c, .066 * KS, g(18, 9), g(26, 12), vorn=vor).an('Head')); R = .073 * KS; e = kugel(c, R, g(20, 9), g(22, 10), 'lid', vorn=(0, 1, 0))
    # Lid: obere Halbkugel; Achse quer zum Blick. In Ruhe nach hinten oben gekippt, dreht sich beim Schließen nach vorn
    m = e.P[e.T][..., 0].max(1) <= .52; e.T = e.T[m]; ax = unit(np.cross([0, 1, 0], vor)); M = np.eye(3) * np.cos(np.radians(-34)) + (1 - np.cos(np.radians(-34))) * np.outer(ax, ax) + np.sin(np.radians(-34)) * np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); e.V = (e.V - c) @ M.T + c; e.N = e.N @ M.T; LF.LIDACHSE = ax; li.append(e.an('LidL'))
    mi.append(horn([k(0, .10, 1.10), k(0, .22, 1.19), k(0, .36, 1.20), k(0, .47, 1.13)], .062 * KS, nu=g(22), nv=g(14, 6), ringe=7, tief=.05, nr=0, wulst=.25, flach=.8, spitz=1.3).an('Head'))   # Nasenhorn
    # ---- Zunge
    z = [unterkiefer(np.array(p) * KS) for p in ((0, -.165, .18), (0, -.135, .42), (0, -.120, .68), (0, -.128, .92), (0, -.118, 1.08))]; t = horn(z, .072 * KS, nu=g(26), nv=g(14, 6), flach=.42, art='zunge', quer=(1, 0, 0), spitz=2.6); w = ss(.35, .62, t.P[:, 0]); w0 = 1 - ss(.02, .22, t.P[:, 0]); t.W = {'Jaw': w0, 'Tongue1': (1 - w0) * (1 - w), 'Tongue2': (1 - w0) * w}; mi.append(t)
    # ---- Krallen
    for vh, kn in (('F', 'FingersL'), ('H', 'ToesL')):
        for i, (p, d, rr) in enumerate(ZEHEN[vh]): l = (.36 if i < 3 else .26) * (1.08 if vh == 'H' else 1); q_ = unit(d * [1, 0, 1]); li.append(horn([p - d * .05, p + q_ * l * .42 + [0, .055, 0], p + q_ * l * .86 + [0, -.015, 0], p + q_ * l + [0, -.10, 0]], rr * 1.10, nu=g(18), nv=g(12, 6), flach=.72, art='kralle', wulst=.12, spitz=1.6).an(kn if i < 3 else ('HandL' if vh == 'F' else 'FootL')))
    # Ellbogen, Ferse
    for p, d, l, kn in (((1.03, 1.44, .30), (0.05, .25, -1), .42, 'ForeL'), ((1.03, 1.14, .52), (.05, .1, -1), .26, 'ForeL'), ((1.04, .90, -1.92), (0, .55, -1), .34, 'ShinL')): d = unit(np.array(d)); p = np.array(p); li.append(horn([p, p + d * l * .5 + [0, -.02, 0], p + d * l + [0, .06, 0]], .075, nu=g(16), nv=g(12, 5), ringe=5, tief=.05, nr=1, wulst=.2).an(kn))
    # ---- Rückenkamm: Obsidianplatten von der Stirn bis zur Schwanzspitze
    L = feld.lofts[0]; smax = L[-1, 6]; hz = lambda s_: np.interp(s_ / smax, [.06, .20, .40, .56, .66, .72, .80, .90, .985], [.20, .34, .52, .66, .84, .92, .74, .50, .30]); s_ = smax * .985; n = 0; laub = lambda b, lehn: (lambda u: (-b * (1 - u) ** .85 * (1 + .25 * np.sin(u * 3.1)) + lehn * u ** 1.3, b * (1 - u) ** .7 * (1 + .30 * np.sin(u * 3.1)) + lehn * u ** 1.3))
    while s_ > smax * .055:
        h = hz(s_) * (1.0 if n % 2 == 0 else .72) * r.uniform(.94, 1.06); b = h * .36; p, nn, ru = mitte_oben(feld, s_); hoch = unit(nn + ru * .28); t = klinge(laub(b, h * .42), h * .085 + .012, p - nn * h * .10, ru, hoch * h, nu=g(13, 5), nv=g(9, 5), nr=n % 4, zacken=h * .018, saat=n); W = gewichte(feld, np.array([p + [1e-4, 0, 0]]))[0]; t.W = {S.N[j]: np.full(len(t.V), W[j]) for j in np.nonzero(W > .01)[0]}; mi.append(t); s_ -= (b * 2) * .93 + .03; n += 1
    # zweite Reihe seitlich
    for w0, a_, b_, gr in ((24, .50, .90, .40), (46, .54, .82, .30)):
        s_ = smax * b_; n = 1
        while s_ > smax * a_: h = gr * r.uniform(.85, 1.15) * np.interp(s_ / smax, [a_, a_ + .08, b_ - .08, b_], [.55, 1, 1, .6]); b = h * .36; p, nn, ru = mitte_oben(feld, s_, w0); t = klinge(laub(b, h * .45), h * .09 + .012, p - nn * h * .10, ru, unit(nn + ru * .40) * h, nu=g(10, 4), nv=g(7, 5), nr=(n + 1) % 4, zacken=h * .018, saat=n + int(w0)); W = gewichte(feld, p[None])[0]; t.W = {S.N[j]: np.full(len(t.V), W[j]) for j in np.nonzero(W > .01)[0]}; li.append(t); s_ -= b * 2 * 1.02 + .05; n += 1
    # ---- Schwanzklinge: Hellebarde aus Obsidian
    e = S.schwanz[9]; hin = unit(S.schwanz[10] - S.schwanz[9]); A = S.schwanz[10] + hin * .15
    mi.append(klinge(lambda u: (-.30 * np.sin(np.clip(u * 1.02, 0, 1) * np.pi) ** .55 * (1 - u * .45) - .02, .30 * np.sin(np.clip(u * 1.02, 0, 1) * np.pi) ** .55 * (1 - u * .45) + .02), .075, A - hin * .15, (0, 1, 0), hin * 1.75, nu=g(26, 8), nv=g(11, 5), art='klinge', nr=0, zacken=.012, saat=3).an('Tail10'))
    for i, (sx, l, st) in enumerate(((.55, .95, .1), (.95, .70, -.25))): d = unit(hin + np.array([sx, .10, 0])); li.append(horn([A + hin * st, A + hin * (st + l * .40) + np.array([.26 * sx, .02, 0]), A + hin * (st + l * .85) + np.array([.62 * sx, .06, 0]), A + hin * (st + l * 1.18) + np.array([.62 * sx, .10, 0])], .085 - .015 * i, nu=g(22), nv=g(12, 5), flach=.45, quer=(0, 1, 0), art='horn', nr=2, wulst=.2).an('Tail10'))
    for sy in (1, -1): mi.append(horn([A, A + hin * .42 + [0, sy * .30, 0], A + hin * .90 + [0, sy * .52, 0]], .07, nu=g(18), nv=g(12, 5), flach=.45, quer=(1, 0, 0), art='horn', nr=2, wulst=.2).an('Tail10'))
    # ---- Schlote auf den Schultern: kleine Vulkane, aus denen das Spiel Rauch und Glut steigen lässt
    LF.SCHLOTE = []
    for x, z, h, rr in ((.44, .66, .30, .15), (.62, .22, .22, .115), (.40, -.02, .17, .09)):
        p = feld.auf(np.array([[x, 3.4, z]]))[0]; nn = unit(feld.normal(p[None])[0] + [0, .5, -.25]); C = p - nn * .05; nu, nv = g(12, 6), g(18, 8); prof = np.array([(1.35, 0), (1.12, .22), (.92, .5), (.78, .8), (.70, .98), (.60, 1.0), (.50, .93), (.40, .70), (.0, .60)]); u = np.linspace(0, 1, nu); ra = np.interp(u, np.linspace(0, 1, len(prof)), prof[:, 0]) * rr; hh = np.interp(u, np.linspace(0, 1, len(prof)), prof[:, 1]) * h; a = unit(np.cross(nn, [1, 0, 0])); b = np.cross(nn, a); v = np.linspace(0, 2 * np.pi, nv + 1); rau = 1 + .10 * np.sin(v * 5 + x * 9) + .06 * np.sin(v * 9 + z * 7)
        V = C + nn * hh[:, None, None] + (np.cos(v)[None, :, None] * a + np.sin(v)[None, :, None] * b) * (ra[:, None] * rau)[..., None]; V = V.reshape(-1, 3); T = raster_t(nu, nv + 1); N = normalen(V, T)
        if (N[:nv + 1] * (V[:nv + 1] - C)).sum() < 0: T = T[:, ::-1].copy(); N = -N
        G = N.reshape(nu, nv + 1, 3); G[:, 0] = G[:, -1] = unit(G[:, 0] + G[:, -1]); t = Teil(V, T, G.reshape(-1, 3), np.stack([np.repeat(u, nv + 1), np.tile(v / (2 * np.pi), nu)], 1), 'schlot', fl=(h * 2, rr * 6)); W = gewichte(feld, p[None])[0]; t.W = {S.N[j]: np.full(len(t.V), W[j]) for j in np.nonzero(W > .01)[0]}; li.append(t); LF.SCHLOTE.append((C + nn * h, nn))
    # ---- Panzerschilde
    li += schilde(feld, r, q); a, b = fluegel(q); return li, mi, a, b


def schilde(feld, r, q):
    """Große Schilde auf Schulter, Schenkel, Unterarm, Halsseite, Stirn: folgen der Körperfläche und bewegen sich mit der Haut."""
    out = []; g = lambda n, m=3: max(m, int(round(n * q))); L = feld.lofts[0]; smax = L[-1, 6]
    def setz(c, lf, l, b, d, **a):
        t = schild(feld, c, lf, l, b, d, nu=g(9, 4), nv=7 if q > .6 else 3, nr=len(out) % 6, **a); W = gewichte(feld, np.maximum(t.V, [1e-3, -9, -99])); t.W = {S.N[j]: W[:, j] for j in np.nonzero(W.max(0) > .01)[0]}; out.append(t)
    # Rücken- und Halsreihen neben dem Kamm
    for w, a, b, gr in ((64, .47, .86, .20), (82, .50, .80, .19), (100, .52, .76, .17), (34, .86, .97, .115), (58, .85, .965, .11), (36, .18, .49, .15), (62, .22, .49, .14)):
        s_ = b * smax; i = 0
        while s_ > a * smax: gg = gr * np.interp(s_ / smax, [.18, .45, .6, .8, .97], [.55, .95, 1.05, 1.0, .8]); p, n, ru = mitte_oben(feld, s_, w + r.uniform(-2, 2)); setz(p, ru, gg, gg * .74, .055 * gg / .16 * .8); s_ -= gg * 1.62; i += 1
    # Oberarm, Schulter, Schenkel, Unterarm, Schienbein: Reihen entlang der Glieder, außen
    for (p0, p1), n, (ga, gb), dr in ((((.95, 2.86, .98), (1.30, 1.62, .72)), 6, (.26, .16), (0, .0)), (((.80, 2.90, 1.25), (1.22, 1.75, .98)), 5, (.20, .14), (0, 0)), (((1.18, 2.66, -1.35), (1.36, 1.62, -.80)), 6, (.30, .18), (0, 0)), (((1.10, 2.62, -.95), (1.30, 1.75, -.58)), 5, (.22, .15), (0, 0)), (((1.05, 2.52, -1.80), (1.20, 1.72, -1.35)), 4, (.22, .16), (0, 0)),
                                       (((1.30, 1.42, .72), (1.20, .58, 1.12)), 6, (.13, .09), (0, 0)), (((1.02, 1.36, .92), (1.03, .55, 1.24)), 6, (.12, .085), (0, 0)), (((1.32, 1.36, -.80), (1.20, .86, -1.58)), 6, (.13, .09), (0, 0)), (((1.06, 1.66, -.36), (1.06, .98, -1.10)), 4, (.13, .10), (0, 0)), (((1.08, .72, -1.52), (1.07, .34, -1.02)), 4, (.095, .085), (0, 0)), (((1.03, .34, 1.32), (1.03, .26, 1.60)), 2, (.10, .08), (0, 0)), (((1.08, .33, -1.02), (1.08, .27, -.74)), 2, (.10, .08), (0, 0))):
        p0, p1 = np.array(p0), np.array(p1)
        for i in range(n): t = i / max(1, n - 1); gg = ga + (gb - ga) * t; setz(p0 + (p1 - p0) * t, p1 - p0, gg, gg * .80, .062 * gg / .2)
    # Stirn, Nasenrücken seitlich, Wangen
    k = lambda *p: np.array(p, float) * KS + K
    for x, y, z, l in ((.10, .36, .30, .10), (.12, .37, .10, .12), (.13, .34, -.12, .13), (.085, .28, .52, .085), (.075, .21, .70, .07), (.075, .17, .88, .062), (.20, .37, .02, .10), (.36, .02, .10, .11), (.33, -.12, .12, .11), (.31, -.22, -.04, .12), (.36, .12, .14, .09), (.27, .10, .62, .075), (.23, .07, .78, .062), (.21, .05, .93, .056)): setz(k(x, y, z), (.15, .05, -1), l * KS, l * .78 * KS, .024, heb=.22, ein=.05)
    return out


# ================================================================ Flügel
def fingerkurve(k): a, m, e = S.finger[k]; return [S.hand, S.hand + (m - S.hand) * .5 + (m - (S.hand + e) / 2) * .35, m, e]


def kurve(pts, u):
    C, t, _, _, L = bahn(pts, np.asarray(u, float)); return C, t


def finger_w(k, u):
    """Gewichte entlang eines Fingers (u 0..1)."""
    g = gelenke(fingerkurve(k)); m = g[2] / g[-1]; t = ss(m - .10, m + .10, u); h = 1 - ss(0, .06, u); return {'WingHandL': h, f'Finger{k + 1}L': (1 - h) * (1 - t), f'Finger{k + 1}bL': (1 - h) * t}


def fluegel(q=1.0):
    """Flughaut (Ober- und Unterseite getrennt) und Fingerstrahlen der linken Seite. Haut: art 'haut0'..'haut4' (Feld), P = (längs, quer) im Feld."""
    g = lambda n, m=4: max(m, int(round(n * q))); haut, knochen = [], []; rng = np.random.default_rng(5); dick = .011
    def seiten(P0, uv, W, art):
        nu, nv = P0.shape[:2]; T = raster_t(nu, nv); V = P0.reshape(-1, 3); N = normalen(V, T)
        if N[:, 1].mean() < 0: T = T[:, ::-1].copy(); N = -N
        haut.append(Teil(V + N * dick, T, N, uv.reshape(-1, 2), art, W, nr=0)); haut.append(Teil(V - N * dick, T[:, ::-1].copy(), -N, uv.reshape(-1, 2), art, W, nr=1))
    def zack(s, saat, st=.03):
        x = np.asarray(s) * 9.7 + saat * 3.1; return st * (np.abs(np.modf(x)[0] - .5) * 2 - .5) * np.sin(x * 1.7) + st * .7 * np.sin(x * 4.3 + 1)
    nu, nv = g(30, 9), g(22, 7); u = np.linspace(0, 1, nu); s = np.linspace(0, 1, nv)
    for k in range(3):   # zwischen den Fingern
        U = np.repeat(u[:, None], nv, 1); Sx = np.repeat(s[None], nu, 0); bogen = 1 - (.24 + .03 * k) * (4 * Sx * (1 - Sx)) ** .72 * 1.0 + zack(Sx, k) * (4 * Sx * (1 - Sx)); R = U * bogen; A, B = fingerkurve(k), fingerkurve(k + 1)
        Pa = kurve(A, R.ravel().clip(0, 1))[0]; Pb = kurve(B, R.ravel().clip(0, 1))[0]; X = Sx.ravel()[:, None]; P0 = Pa * (1 - X) + Pb * X; P0[:, 1] += -.20 * np.sin(np.pi * Sx.ravel()) * np.sin(np.pi * np.clip(R.ravel() * .95, 0, 1)) + .015 * np.sin(Sx.ravel() * 6 * np.pi) * R.ravel(); W = {}
        for kk, f in ((k, 1 - Sx.ravel()), (k + 1, Sx.ravel())):
            for n, w in finger_w(kk, R.ravel()).items(): W[n] = W.get(n, 0) + w * f
        seiten(P0.reshape(nu, nv, 3), np.stack([U, Sx], -1), W, f'haut{k}')
    # großes Feld zwischen viertem Finger, Arm und Flanke
    nu, nv = g(32, 10), g(36, 11); u = np.linspace(0, 1, nu); s = np.linspace(0, 1, nv); a, e, h = S['WingL'], S['WingForeL'], S['WingHandL']; flanke = np.array([(.50, 3.02, .30), (.66, 2.92, -.35), (.70, 2.78, -1.15), (.60, 2.62, -2.05), (.46, 2.46, -2.95)])
    ob = np.array([h, e + (h - e) * .5 + [0, 0, .02], e + [0, 0, -.06], a + (e - a) * .5 + [0, 0, -.06], flanke[0]]); go = gelenke(ob); top = np.stack([np.interp(s, go / go[-1], ob[:, c]) for c in range(3)], 1); un = np.stack([mix(S.finger[3][2][c], flanke[-1][c], s) for c in range(3)], 1); b = (4 * s * (1 - s)) ** .75
    un[:, 2] += 1.55 * b + zack(s, 7, .10) * b; un[:, 0] += .0; li, _ = kurve(fingerkurve(3), u); re, _ = kurve(flanke, u); U, Sx = np.meshgrid(u, s, indexing='ij'); X, Y = Sx[..., None], U[..., None]
    P0 = (1 - X) * li[:, None] + X * re[:, None] + (1 - Y) * top[None] + Y * un[None] - ((1 - X) * (1 - Y) * top[0] + X * (1 - Y) * top[-1] + (1 - X) * Y * un[0] + X * Y * un[-1]); P0[..., 1] -= .30 * np.sin(np.pi * Sx) * np.sin(np.pi * np.clip(U * .9, 0, 1))
    # Gewichte: links Finger 4, oben Arm, rechts Flanke, unten Finger 4b -> Hüfte
    W = {}
    def dazu(n, w): W[n] = W.get(n, 0) + w.ravel()
    fl = finger_w(3, U.ravel()); X, Y = Sx, U; wl, wr, wo = (1 - X) ** 1.6 * (Y ** .5), X ** 2.2 * (Y ** .35), (1 - Y) ** 1.8; su = wl + wr + wo + 1e-6; wl, wr, wo = wl / su, wr / su, wo / su
    for n, w in fl.items(): dazu(n, w.reshape(X.shape) * wl)
    kn = go / go[-1]; t1 = ss(kn[2] - .10, kn[2] + .10, X); t0 = ss(0, .10, X); t2 = ss(.90, 1.0, X); dazu('WingHandL', wo * (1 - t0)); dazu('WingForeL', wo * t0 * (1 - t1)); dazu('WingL', wo * t0 * t1 * (1 - t2)); dazu('Chest', wo * t0 * t1 * t2)
    z = [ss(0.05, .28, Y), ss(.28, .5, Y), ss(.5, .75, Y)]; dazu('Chest', wr * (1 - z[0])); dazu('Spine2', wr * z[0] * (1 - z[1])); dazu('Spine', wr * z[1] * (1 - z[2])); dazu('Hips', wr * z[2]); seiten(P0, np.stack([U, Sx], -1), W, 'haut3')
    # Vorderhaut zwischen Schulter, Ellbogen und Handgelenk
    nu, nv = g(26, 8), g(9, 4); u = np.linspace(0, 1, nu); s = np.linspace(0, 1, nv); vorn, _ = kurve([a + [-.10, .02, .55], a + [1.0, .12, .72], e + (h - e) * .42 + [-.05, .03, .55], h + [-.02, .02, .06]], u); hin = np.stack([np.interp(u, gelenke([a, e, h]) / gelenke([a, e, h])[-1], np.array([a, e, h])[:, c]) for c in range(3)], 1); U, Sx = np.meshgrid(u, s, indexing='ij'); P0 = vorn[:, None] * (1 - Sx[..., None]) + hin[:, None] * Sx[..., None]; P0[..., 1] += .05 * np.sin(np.pi * Sx)
    ke = gelenke([a, e, h]); ke = ke[1] / ke[-1]; t = ss(ke - .16, ke + .16, U); c = (1 - ss(0, .16, U)) * (1 - Sx * .6); W = {'Chest': (c * .8).ravel(), 'WingL': ((1 - t) * (1 - c * .8)).ravel(), 'WingForeL': (t * (1 - ss(.9, 1, U)) * (1 - c * .8)).ravel(), 'WingHandL': (t * ss(.9, 1, U) * (1 - c * .8)).ravel()}; seiten(P0, np.stack([U, Sx], -1), W, 'haut4')
    # Fingerstrahlen: Rohr mit Gelenkwülsten, am Ende eine Kralle
    for k in range(4):
        nu, nv = g(34, 10), g(10, 5); u = np.linspace(0, 1, nu); C, t, qa, qb, Lg = bahn(fingerkurve(k), u); gk = gelenke(fingerkurve(k)); m = gk[2] / gk[-1]; r_ = np.interp(u, [0, .08, .5, .9, 1], [.092, .078, .052, .030, .010]) * (1 + .28 * np.exp(-((u - m) / .018) ** 2) + .14 * np.exp(-((u - m * .5) / .015) ** 2) + .16 * np.exp(-((u - (m + 1) / 2) / .015) ** 2)); v = np.linspace(0, 2 * np.pi, nv + 1)
        V = C[:, None] + (np.cos(v)[None, :, None] * qa[:, None] + np.sin(v)[None, :, None] * qb[:, None]) * r_[:, None, None]; V = V.reshape(-1, 3); T = raster_t(nu, nv + 1); N = unit(V - np.repeat(C, nv + 1, 0))
        if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0: T = T[:, ::-1].copy()
        uu = np.repeat(u, nv + 1); W = finger_w(k, uu); knochen.append(Teil(V, T, N, np.stack([uu, np.tile(v / (2 * np.pi), nu)], 1), 'finger', W, nr=k, fl=(Lg, .4)))
        d = t[-1]; e_ = C[-1]; knochen.append(horn([e_ - d * .12, e_ + d * .12 + [0, .02, 0], e_ + d * .30 + [0, -.05, 0]], .034, nu=g(10), nv=g(8, 5), art='kralle').an(f'Finger{k + 1}bL'))
    # Daumenkralle am Handgelenk
    knochen.append(horn([h + [-.04, .05, .02], h + [.04, .16, .30], h + [.18, .16, .56], h + [.34, .04, .66]], .085, nu=g(20), nv=g(12, 6), art='kralle', ringe=4, tief=.04, wulst=.2).an('WingHandL')); knochen.append(horn([h + [-.10, .06, .0], h + [-.14, .24, .10], h + [-.10, .42, .04]], .05, nu=g(14), nv=g(10, 5), art='kralle', wulst=.2).an('WingHandL'))
    return haut, knochen


if __name__ == '__main__':
    import sys, time, schau, pickle, os
    t0 = time.time(); f = LF.koerper(); X, Y, Z = LF.gitter(.8); V, T = netz(f, X, Y, Z); N = f.normal(V); V2, T2, N2, _ = spiegeln(V, T, (N, 'v')); li, mi, ha, kn = bauen(f, 1.0); print('Teile', len(li), len(mi), 'Dreiecke links', sum(len(t.T) for t in li), 'Mitte', sum(len(t.T) for t in mi), 'Haut', sum(len(t.T) for t in ha), 'Finger', sum(len(t.T) for t in kn), round(time.time() - t0, 1), 's')
    alle = li + mi + ha + kn + [t.spiegel() for t in li + ha + kn]; FA = {'horn': '#8a7560', 'zahn': '#e8dcc0', 'kralle': '#2a2220', 'platte': '#2c2628', 'klinge': '#332a2c', 'schild': '#4a2a26', 'auge': '#ffb020', 'lid': '#5a1a14', 'zunge': '#b03030', 'schlot': '#40302c', 'finger': '#5a2018'}
    Vs, Ts, Ns, Cs = [V2], [T2], [N2], [np.tile(hexc('#7a2a20'), (len(V2), 1))]; o = len(V2)
    for t in alle: Vs.append(t.V); Ts.append(t.T + o); Ns.append(t.N); Cs.append(np.tile(hexc(FA.get(t.art, '#a83c20')), (len(t.V), 1))); o += len(t.V)
    A = [np.concatenate(x) for x in (Vs, Ts, Ns, Cs)]; pickle.dump(A, open(sys.argv[1] + '.pkl', 'wb')); b = lambda von, auf, weit=35: schau.bild(A[0], A[1], von, auf, 760, 500, weit, N=A[2], C=A[3])
    schau.blatt([b((11, 6.5, 12), (0, 2.6, -1), 56), b((15, 5, -4), (0, 2.6, -2.5), 56), b((2.4, 5.6, 7.2), (0, 4.75, 3.3), 32), b((4.4, 4.9, 3.6), (0, 4.75, 3.3), 34), b((.4, 4.7, 8.0), (0, 4.5, 3.4), 24), b((5.6, 3.2, 3.2), (.5, 2.4, .0), 44)], 2, sys.argv[1]); print(round(time.time() - t0, 1), 's')
