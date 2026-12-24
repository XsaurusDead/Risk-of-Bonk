"""Federn und Anbauteile des Phönixdrachen. Jede Feder ist ein eigener Streifen mit Umriss, Vorder- und Rückseite (das Spiel zeigt nur Vorderseiten und kennt keine durchsichtigen Ränder).
Gewichte, Rückenlinie und Panzerung kommen aus lava_teile, das dafür ein zweites Mal mit der Gestalt des Phönix geladen wird."""
import sys, importlib.util, os
import numpy as np
from kern import *
from teile import *
import phoenix_form as PF
from phoenix_form import S, K, KS, KIEFER, unterkiefer, AUGE, ZEHEN


def mit_phoenix(datei):
    """Modul des Lavadrachen ein zweites Mal laden, diesmal auf den Phönix bezogen."""
    alt = sys.modules.get('lava_form'); sys.modules['lava_form'] = PF
    try: sp = importlib.util.spec_from_file_location('ph_' + datei, os.path.join(os.path.dirname(os.path.abspath(__file__)), datei + '.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
    finally:
        if alt is None: del sys.modules['lava_form']
        else: sys.modules['lava_form'] = alt


LT = mit_phoenix('lava_teile'); gewichte, vier, dicht, fingerkurve, kurve, finger_w, NB, I = LT.gewichte, LT.vier, LT.dicht, LT.fingerkurve, LT.kurve, LT.finger_w, LT.NB, LT.I
QUER = np.array([0, 0, -1.0])


# ================================================================ eine Feder
FORM = {'schwinge': ([0, .06, .30, .62, .82, .94, 1], [.16, .52, .88, 1.0, .86, .50, .0]), 'arm': ([0, .06, .30, .70, .88, .97, 1], [.20, .60, .95, 1.0, .88, .45, .0]), 'deck': ([0, .10, .45, .75, .92, 1], [.30, .70, 1.0, .92, .58, .0]), 'blatt': ([0, .12, .50, .80, .94, 1], [.35, .75, 1.0, .80, .45, .0]), 'flamme': ([0, .10, .35, .60, .82, 1], [.30, .75, 1.0, .72, .34, .0]), 'lang': ([0, .05, .5, .9, 1], [.30, .8, 1, .8, .0])}


def feder(C, Q, N, breite, form='deck', art='deck', nr=0, W=None, schaft=.5, woelb=.10, nv=4, beide=True, kerben=(), dick=.004, rollen=0.0):
    """C: Mittellinie (nu,3), Q: Querrichtung zur hinteren Fahne, N: Oberseite; breite in Metern; kerben: (Lage u, Seite -1/1, Tiefe, Länge) als Risse in der Fahne; W: Knochen -> Wert je Reihe oder Zahl."""
    nu = len(C); u = np.linspace(0, 1, nu); w = np.linspace(0, 1, nv); b = np.interp(u, *FORM[form]) * breite; T_ = unit(np.gradient(C, axis=0)); Q = unit(Q - T_ * (Q * T_).sum(1)[:, None]); N0 = np.cross(T_, Q); N0 *= np.sign((N0 * N).sum(1).mean() or 1)
    if rollen: r = np.radians(rollen); Q, N0 = Q * np.cos(r) + N0 * np.sin(r), N0 * np.cos(r) - Q * np.sin(r)
    x = (w - schaft)[None] * b[:, None]
    for u0, sd, tief, la in kerben: m = np.clip(1 - (u - u0) / la, 0, 1) * (u >= u0 - 1e-6); s_ = (np.sign(w - schaft) == sd) * np.abs(w - schaft) / (schaft if sd < 0 else 1 - schaft); x = x * (1 - tief * m[:, None] * s_[None])
    y = -woelb * x ** 2 / max(breite, 1e-6) * 4; V = C[:, None] + Q[:, None] * x[..., None] + N0[:, None] * y[..., None]; V = V.reshape(-1, 3); T = raster_t(nu, nv); n = normalen(V, T); hoch = np.repeat(N0, nv, 0)
    if (n * hoch).sum() < 0: T = T[:, ::-1].copy(); n = -n
    P = np.stack([np.repeat(u, nv), np.tile(w, nu)], 1); W = {k: (np.repeat(np.broadcast_to(v, nu), nv) if np.ndim(v) == 0 or len(v) == nu else v) for k, v in (W or {}).items()}
    o = Teil(V + n * dick, T, n, P, art, W, nr=nr)
    if not beide: return o
    return Teil(np.r_[V + n * dick, V - n * dick], np.r_[T, T[:, ::-1] + len(V)], np.r_[n, -n], np.r_[P, P], art, {k: np.r_[v, v] for k, v in W.items()}, nr=nr)


def misch(*paare):
    """Gewichte mischen: (Faktor je Reihe, Wörterbuch)."""
    o = {}
    for f, w in paare:
        for k, v in w.items(): o[k] = o.get(k, 0) + np.asarray(f) * v
    return o


# ================================================================ Schwingen
def strahl(s, u, S_=S):
    """Lage auf dem Fächer der Finger: s 0..3 zwischen den vier Strahlen, u längs."""
    k = min(2, int(s)); f = s - k; return kurve(fingerkurve(k), u)[0] * (1 - f) + kurve(fingerkurve(k + 1), u)[0] * f, misch((1 - f, finger_w(k, u)), (f, finger_w(k + 1, u)))


def schwingen(q, r):
    """Vordere Schwinge links: Handschwingen, Armschwingen, Schulterfedern, darüber und darunter Reihen von Deckfedern."""
    out = []; g = lambda n, m: max(m, int(round(n * q ** .5))); nu, nv = g(20, 5), g(5, 3); a, e, h = S['WingL'], S['WingForeL'], S['WingHandL']; oben = np.array([0, 1.0, 0]); HB = [(0, 0, 0)]
    def eins(C, Wt, br, form, art, nr, schaft=.36, roll=-9, woelb=.10, hub=0.0, n_=None, beide=True, tief=0):
        m = len(C); t = unit(np.gradient(C, axis=0)); N = np.repeat(oben[None], m, 0); Q = np.cross(N, t); Q = Q * np.sign((Q @ QUER).mean() or 1); C = C + oben * hub; ke = [(r.uniform(.30, .85), r.choice([-1, 1], p=[.25, .75]), r.uniform(.25, .55), r.uniform(.03, .07)) for _ in range(tief)] if m > 12 else (); out.append(feder(C, Q, N, br, form, art, nr, Wt, schaft, woelb, n_ or nv, beide, ke, rollen=roll))
    # ---- Handschwingen: Fächer über die vier Fingerstrahlen; vorn schmal und lang, wie gespreizte Finger
    nh = 12
    for i in range(nh): s = 3 * (i / (nh - 1)) ** .92; u = np.linspace(.03, 1, nu); C, Wt = strahl(s, u); C = C + (C[-1] - C[0])[None] * 0; eins(C, Wt, np.interp(i, [0, 3, nh - 1], [.46, .66, .74]), 'schwinge', 'schwinge', i % 3, schaft=np.interp(i, [0, 5], [.28, .40]), tief=3)
    # ---- Armschwingen: vom Handgelenk zum Ellbogen
    na = 15; ab = lambda p, z, u, b=.10: (p[None] * (1 - u[:, None]) + z[None] * u[:, None]) - oben * (b * np.sin(np.pi * u) * -1)[:, None] - oben * (.10 * u ** 2)[:, None]
    za = lambda t: np.array([np.interp(t, [0, .35, .7, 1], [4.42, 3.45, 2.45, 1.75]), 3.66 - .10 * t, np.interp(t, [0, .3, .7, 1], [-4.34, -4.05, -3.70, -3.45])]); w4 = lambda u: finger_w(3, np.clip(u, 0, 1))
    for i in range(na): t = (i + .5) / na; u = np.linspace(0, 1, nu); p = h + (e - h) * t + [0, 0, -.02]; C = ab(p, za(t), u); f = np.clip(1 - t * 3.2, 0, 1); eins(C, misch((f, w4(u)), (1 - f, {'PlumeBL': np.ones(nu)})), .62, 'arm', 'arm', i % 2, schaft=.42, tief=2)
    # ---- Schulterfedern
    ns = 9; zs = lambda t: np.array([np.interp(t, [0, 1], [1.62, .62]), np.interp(t, [0, 1], [3.55, 3.12]), np.interp(t, [0, 1], [-3.30, -2.05])])
    for i in range(ns): t = (i + .5) / ns; u = np.linspace(0, 1, nu); p = e + (a - e) * t * .92 + [0, 0, -.02]; f = np.clip(1 - t * 2.5, 0, 1) * .5; k_ = np.clip(t * 2.2 - 1.3, 0, 1) * .45 * u; eins(ab(p, zs(t), u), misch((f * (1 - k_), {'PlumeBL': np.ones(nu)}), ((1 - f) * (1 - k_), {'PlumeAL': np.ones(nu)}), (k_, {'Spine2': np.ones(nu)})), .60, 'arm', 'arm', i % 2, schaft=.45, tief=1)
    # ---- Deckfedern: je Reihe kürzer und höher; unten zwei Reihen
    nd, wd = g(10, 4), g(5, 3)
    for seite, reihen in ((1, ((.56, .040, 1.0, 'deck', .10), (.38, .075, .95, 'deck', .07), (.24, .105, .85, 'rot', .04), (.13, .125, .72, 'rot', .02))), (-1, ((.44, -.040, .95, 'brust', .08), (.22, -.080, .85, 'brust', .03)))):
        for rn, (la, hub, bf, art, ver) in enumerate(reihen):
            n1, n2, n3 = [max(4, int(round(x * (1 + .16 * rn) * min(1, .55 + .45 * q)))) for x in (15, 15, 9)]
            for i in range(n1): s = 3 * ((i + .5 * (rn % 2)) / n1) ** .92; u = np.linspace(-.0, la * .94, nd) + .03; C, Wt = strahl(min(2.999, s), u); eins(C, Wt, .56 * bf, 'deck', art, r.integers(4), .5, -6 * seite, .14 * seite, hub, wd, seite > 0)
            for i in range(n2): t = (i + .5 * (rn % 2) + .25) / n2; u = np.linspace(0, la, nd); C = ab(h + (e - h) * t + [0, 0, .02 + ver], za(t), u); f = np.clip(1 - t * 3.2, 0, 1); eins(C, misch((f, w4(u)), (1 - f, {'PlumeBL': np.ones(nd)})), .60 * bf, 'deck', art, r.integers(4), .5, -6 * seite, .14 * seite, hub, wd, seite > 0)
            for i in range(n3): t = (i + .5 * (rn % 2) + .25) / n3; u = np.linspace(0, la, nd); C = ab(e + (a - e) * t * .95 + [0, 0, .02 + ver], zs(t), u); f = np.clip(1 - t * 2.5, 0, 1) * .5; eins(C, misch((f, {'PlumeBL': np.ones(nd)}), (1 - f, {'PlumeAL': np.ones(nd)})), .60 * bf, 'deck', art, r.integers(4), .5, -6 * seite, .14 * seite, hub, wd, seite > 0)
    # ---- Bug: kleine Schuppenfedern über die Vorderkante, von oben nach unten umgelegt
    p = np.array([a + (e - a) * .12, e, h, S.finger[0][1], S.finger[0][2]]); gl = LT.gelenke(p); nb = max(14, int(46 * min(1, .4 + .6 * q)))
    for i in range(nb):
        z = gl[-1] * (i + .5) / nb * .80; k = np.searchsorted(gl, z, 'right') - 1; f = (z - gl[k]) / (gl[k + 1] - gl[k]); c = p[k] + (p[k + 1] - p[k]) * f; ri = unit(p[k + 1] - p[k]); vo = unit(np.cross(ri, oben)); vo = vo * np.sign(vo[2]); rad = np.interp(z, [0, gl[1], gl[2], gl[-1]], [.23, .15, .10, .02]); l = np.interp(z, [0, gl[2], gl[-1]], [.50, .38, .24]); Wt = {('WingL', 'WingForeL', 'WingHandL', 'Finger1L')[k]: 1.0}
        for up in (1, -1): ph = np.linspace(-.10, 1, max(4, nd - 3)); an = ph * 1.25; C = c + vo * (np.cos(an) * (rad + .04) - np.maximum(0, ph - .75) * l * .8)[:, None] + oben * (up * np.sin(an) * (rad + .035))[:, None] - vo * (l * np.maximum(ph, 0) ** 1.5)[:, None] + ri * (l * .55 * ph)[:, None]; N = vo * np.cos(an)[:, None] + oben * (up * np.sin(an))[:, None]; out.append(feder(C, np.repeat(ri[None], len(C), 0), N, l * .62, 'blatt', 'rot' if up > 0 else 'brust', int(r.integers(4)), Wt, .5, .10, 3, False))
    return out


def hinterschwingen(q, r):
    """Zweites Schwingenpaar an der Hüfte (links)."""
    out = []; g = lambda n, m: max(m, int(round(n * q ** .5))); nu, nv = g(16, 5), g(4, 3); a, e, h = S['PlumeW1L'], S['PlumeW2L'], S['PlumeW3L']; oben = np.array([0, 1.0, 0])
    def eins(p, z, br, form, art, nr, Wt, la=1.0, hub=0.0, n=None, sf=.4, beide=True, sg=1):
        n = n or nu; u = np.linspace(0, la, n)[:, None]; C = p * (1 - u) + z * u + oben * (.07 * np.sin(np.pi * u) - .12 * u ** 2 + hub); t = unit(np.gradient(C, axis=0)); N = np.repeat(oben[None], n, 0); Q = np.cross(N, t); Q = Q * np.sign((Q @ QUER).mean() or 1); out.append(feder(C, Q, N, br, form, art, nr, Wt, sf, .11 * sg, nv, beide, [(r.uniform(.4, .85), 1, r.uniform(.2, .5), .06)] if n > 12 else (), rollen=-8 * sg))
    sp = lambda t: np.stack([np.interp(t, np.linspace(0, 1, 6), x) for x in ([4.95, 4.85, 4.35, 3.55, 2.60, 1.75], [2.98, 2.95, 2.92, 2.90, 2.88, 2.85], [-1.95, -3.05, -4.05, -4.75, -4.95, -4.75])]); sa = lambda t: np.stack([np.interp(t, [0, .5, 1], x) for x in ([1.65, 1.05, .52], [2.86, 2.82, 2.74], [-4.70, -4.25, -3.55])])
    for i in range(9): t = i / 8; eins(h + (e - h) * t * .30, sp(t), np.interp(t, [0, .4, 1], [.38, .50, .54]), 'schwinge', 'schwinge', i % 3, {'PlumeW3L': 1.0} if t < .7 else {'PlumeW3L': .7, 'PlumeW2L': .3})
    for i in range(8): t = (i + .5) / 8; p = h + (e - h) * (.35 + .65 * min(1, t * 1.6)) if t < .62 else e + (a - e) * (t - .62) / .38 * .8; f = float(np.clip((t - .55) * 3, 0, 1)); eins(p, sa(t), .48, 'arm', 'arm', i % 2, {'PlumeW2L': 1 - f, 'PlumeW1L': f} if f > 0 else {'PlumeW2L': 1.0})
    for sg, reihen in ((1, ((.52, .035, .44, 'deck'), (.34, .065, .40, 'deck'), (.18, .09, .34, 'rot'))), (-1, ((.36, -.035, .42, 'brust'),))):
        for rn, (la, hub, br, art) in enumerate(reihen):
            n = max(6, int(round(19 * min(1, .5 + .5 * q)))); 
            for i in range(n):
                t = (i + .5 * (rn % 2) + .2) / n
                if t < .5: x = t / .5; eins(h + (e - h) * x * .4, sp(x), br, 'deck', art, int(r.integers(4)), {'PlumeW3L': 1.0}, la, hub, g(9, 4), .5, sg > 0, sg)
                else: x = (t - .5) / .5; f = float(np.clip((x - .5) * 3, 0, 1)); eins(h + (e - h) * (.4 + x) if x < .6 else e + (a - e) * (x - .6) / .4 * .8, sa(x), br, 'deck', art, int(r.integers(4)), {'PlumeW2L': 1 - f, 'PlumeW1L': f} if f > 0 else {'PlumeW2L': 1.0}, la, hub, g(9, 4), .5, sg > 0, sg)
    for i in range(max(8, int(20 * min(1, .4 + .6 * q)))):   # Vorderkante
        n = max(8, int(20 * min(1, .4 + .6 * q))); z = (i + .5) / n * 1.9; A, B_ = (a, e) if z < 1 else (e, h); f = z % 1; c = A + (B_ - A) * f; ri = unit(B_ - A); vo = unit(np.cross(ri, oben)); vo = vo * np.sign(vo[2]); rad = np.interp(z, [0, 1, 1.9], [.16, .10, .06]); l = np.interp(z, [0, 1.9], [.36, .26]); 
        for up in (1, -1): ph = np.linspace(-.1, 1, 5); an = ph * 1.25; C = c + vo * (np.cos(an) * (rad + .03))[:, None] + oben * (up * np.sin(an) * (rad + .03))[:, None] - vo * (l * np.maximum(ph, 0) ** 1.5)[:, None] + ri * (l * .55 * ph)[:, None]; N = vo * np.cos(an)[:, None] + oben * (up * np.sin(an))[:, None]; out.append(feder(C, np.repeat(ri[None], len(C), 0), N, l * .62, 'blatt', 'rot' if up > 0 else 'brust', int(r.integers(4)), {'PlumeW1L' if z < 1 else 'PlumeW2L': 1.0}, .5, .10, 3, False))
    return out


# ================================================================ Schweife, Krone, Kranz
def schweife(q, r):
    """Fünf Flammenschweife mit Pfauenauge. Rückgabe (links, Mitte)."""
    li, mi = [], []; g = lambda n, m: max(m, int(round(n * q ** .5)))
    for k, G in S.schweif.items():
        z = li if k else mi; G = np.array(G); hin = unit(G[-1] - G[0]); L = np.linalg.norm(G[-1] - G[0]); nm = [f'PlumeT{k}_{j + 1}' + ('L' if k else '') for j in range(5)]; seit = unit(np.cross([0, 1.0, 0], hin)); hoch = np.cross(hin, seit); br = (.34, .30, .27)[k]
        def wt(s):   # weiche Zuordnung längs der fünf Glieder
            s = np.asarray(s, float) * 5; o = {}
            for j, n in enumerate(nm): o[n] = np.clip(1 - np.abs(s - j - .5), 0, 1) if 0 < j < 4 else np.clip(1 - (s - .5), 0, 1) if j == 0 else np.clip(s - 3.5, 0, 1)
            return o
        nu = g(44, 11); u = np.linspace(-.02, 1.0, nu); C = G[0] + hin * (u * L)[:, None] + seit * (.05 * np.sin(u * 9 + k) * u)[:, None]; b0 = br * (.55 + .45 * np.sin(np.clip(u * 1.1, 0, 1) * np.pi) ** .6) * 1.0
        z.append(feder(C, np.repeat(seit[None], nu, 0), np.repeat(hoch[None], nu, 0), br, 'lang', 'schweif', k % 2, wt(u), .5, .22, g(6, 3), True, [(x, sd, .55, .035) for x in np.arange(.08, .98, .07) for sd in (-1, 1)] if q > .6 else ()))
        # Fiedern an der Seite: Flammenzungen, die nach hinten stehen
        nf = max(6, int(round((26 - 4 * k) * min(1, .30 + .70 * q))))
        for i in range(nf):
            s = .05 + .82 * i / (nf - 1); l = np.interp(s, [0, .25, .8, 1], [.42, .70, .52, .4]) * (1 - .10 * k) * r.uniform(.85, 1.12); p = G[0] + hin * s * L
            for sd in (1, -1): n = g(8, 4); w = np.linspace(0, 1, n); d = seit * sd; C = p + (hin * (l * w ** .9)[:, None] + d * (l * .62 * w * (1 - .35 * w))[:, None] + hoch * ((.05 + .05 * (i % 2)) * np.sin(w * 2.6) + .012 * sd)[:, None]); z.append(feder(C, np.repeat(np.cross(hoch, unit(hin + d * .5))[None], n, 0), np.repeat(hoch[None], n, 0), l * .30, 'flamme', 'zunge', int(r.integers(3)), {a: np.full(n, float(v)) for a, v in wt(s).items() if v > 0}, .5, .12, 3))
        # Pfauenauge: großes Blatt, darüber ein kleineres Blatt und ein gewölbter Kern, ringsum kurze Flammen
        e = G[-1] - hin * .16; lg = (1.35, 1.15, 1.0)[k]; W5 = {nm[-1]: 1.0}; n = g(20, 7); u = np.linspace(0, 1, n); C = e + hin * (u * lg)[:, None]; S_ = np.repeat(seit[None], n, 0); H_ = np.repeat(hoch[None], n, 0); z.append(feder(C, S_, H_, lg * .74, 'blatt', 'pfau', 0, W5, .5, .10, g(9, 5)))
        c = e + hin * lg * .52
        for sd in (1, -1): t = kugel(c + hoch * sd * .012, 1.0, g(10, 5), g(20, 8), 'kern', hoch * sd); v = t.V - (c + hoch * sd * .012); v = np.outer(v @ hin, hin) * lg * .155 + np.outer(v @ seit, seit) * lg * .115 + np.outer(v @ hoch, hoch) * .05; v += c + hoch * sd * .012; m = ((t.V - c) @ (hoch * sd)) > -.2; t.V = v; T = t.T[m[t.T].all(1)]; t.T = T; t.N = unit(np.outer(t.N @ hin, hin) * .5 + np.outer(t.N @ seit, seit) * .6 + np.outer(t.N @ hoch, hoch) * 2.0); t.W = {nm[-1]: np.ones(len(t.V))}; z.append(t)
        nk = max(5, int(round(13 * min(1, .3 + .7 * q))))
        for i in range(nk): an = np.pi * (-.80 + 1.60 * i / (nk - 1)); d = hin * np.cos(an) + seit * np.sin(an); p = c + (hin * np.cos(an) * lg * .36 + seit * np.sin(an) * lg * .27); l = lg * (.40 if i % 2 == 0 else .28) * (1.0 + .35 * np.cos(an)); n = g(7, 4); w = np.linspace(0, 1, n); C = p + d * (l * w)[:, None] + hin * (l * .35 * w ** 2)[:, None] - hoch * .008; z.append(feder(C, np.repeat(np.cross(hoch, d)[None], n, 0), np.repeat(hoch[None], n, 0), l * .42, 'flamme', 'zunge', i % 3, W5, .5, .12, 3))
    return li, mi


def krone(q, r):
    """Federkrone, Wangenfedern, Strahlenkranz und Ring hinter dem Kopf. Rückgabe (links, Mitte)."""
    li, mi = [], []; g = lambda n, m: max(m, int(round(n * q ** .5))); k = lambda *p: np.array(p, float) * KS + K
    def lang(pts, br, kn, art='krone', nr=0, seit=(1, 0, 0), ziel=li, tropfen=True):
        n = g(18, 7); C, t, _, _, L = bahn(pts, n); u = np.linspace(0, 1, n); Q = np.repeat(np.asarray(seit, float)[None], n, 0); N = np.cross(t, Q); W = kn(u) if callable(kn) else kn; ziel.append(feder(C, Q, N, br, 'lang', art, nr, W, .5, .10, 3))
        if tropfen: e = C[-1]; d = t[-1]; l = br * 5.4; m = g(11, 5); w = np.linspace(0, 1, m); We = {a: float(v if np.ndim(v) == 0 else v[-1]) for a, v in W.items()}; C2 = e - d * l * .15 + d * (l * w)[:, None] + N[-1] * (-.10 * l * w ** 2)[:, None]; ziel.append(feder(C2, np.repeat(Q[-1:], m, 0), np.repeat(N[-1:], m, 0), l * .62, 'blatt', 'tropfen', nr, We, .5, .12, g(5, 3)))
    c12 = lambda u: {'PlumeC1': 1 - ss(.30, .60, u), 'PlumeC2': ss(.30, .60, u)}
    lang([k(0, .20, .06), k(0, .62, -.16), k(0, 1.02, -.62), k(0, 1.20, -1.30)], .062, c12, nr=0, ziel=mi); lang([k(0, .24, -.10), k(0, .50, -.38), k(0, .74, -.88), k(0, .78, -1.52)], .058, c12, nr=1, ziel=mi)
    for x, y0, l, h_ in ((.07, .21, 1.30, .92), (.13, .19, 1.22, .70), (.18, .15, 1.10, .46)): lang([k(x, y0, 0), k(x * 1.9, y0 + h_ * .46, -.24), k(x * 2.7, y0 + h_ * .86, -.66 * l), k(x * 3.3, y0 + h_, -1.12 * l)], .054, c12, nr=int(x * 100) % 2, seit=(1, 0, 0))
    for y, z_, l, a in ((.10, -.04, .92, .55), (.0, -.02, .80, .72), (-.10, .0, .62, .85)): lang([k(.27, y, z_), k(.27 + a * .42 * l, y + .10 * l, z_ - .36 * l), k(.27 + a * .72 * l, y + .16 * l, z_ - .92 * l)], .050, {'PlumeDL': 1.0}, nr=0, seit=(.2, 1, 0), tropfen=l > .7)
    # ---- Ring: schmales Goldband, das sich langsam dreht; Strahlen als Flammenklingen in der oberen Hälfte
    c = S['PlumeRad']; nu, nv = g(72, 24), g(8, 4)
    for R0, rx, rz, kn, art in ((.60, .036, .018, 'PlumeRad', 'ring'), (.485, .012, .012, 'PlumeRad', 'ring')):
        a = np.linspace(0, 2 * np.pi, nu + 1); b = np.linspace(0, 2 * np.pi, nv + 1); A, B_ = np.meshgrid(a, b, indexing='ij'); rr = R0 + rx * np.cos(B_); V = c + np.stack([np.sin(A) * rr, np.cos(A) * rr, rz * np.sin(B_)], -1); N = np.stack([np.sin(A) * np.cos(B_) / rx, np.cos(A) * np.cos(B_) / rx, np.sin(B_) / rz], -1); N = unit(N.reshape(-1, 3)); V = V.reshape(-1, 3); T = raster_t(nu + 1, nv + 1)
        if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0: T = T[:, ::-1].copy()
        mi.append(Teil(V, T, N, np.stack([np.mod(A.ravel() / (2 * np.pi) * 4 * .9999, 1.0) if False else A.ravel() / (2 * np.pi), B_.ravel() / (2 * np.pi)], 1), art).an(kn))
    for i in range(12):
        an = 2 * np.pi * i / 12; d = np.array([np.sin(an), np.cos(an), 0]); p = c + d * .60; t = kugel(p, .048 if i % 3 == 0 else .028, g(8, 4), g(12, 6), 'kern', (0, 0, 1)).an('PlumeRad'); mi.append(t)
    for i in range(15):
        an = np.radians(-105 + 210 * i / 14); d = np.array([np.sin(an), np.cos(an), 0]); s_ = np.array([np.cos(an), -np.sin(an), 0]); l = (.62 if i % 2 == 0 else .36) * (1.0 + .25 * np.cos(an)); n = g(14, 6); w = np.linspace(0, 1, n); C = c + [0, 0, -.03] + d * (.655 + l * w)[:, None] + s_ * (.045 * np.sin(w * 6.3) * (1 if i % 2 else -1))[:, None] - np.array([0, 0, 1]) * (.10 * w ** 2)[:, None]; mi.append(feder(C, np.repeat(s_[None], n, 0), np.repeat(np.array([[0, 0, 1.0]]), n, 0), l * .30, 'flamme', 'strahl', i % 2, {'Head': 1.0}, .5, -.18, 3, dick=.008))
    return li, mi


# ================================================================ Gefieder auf dem Körper
def gefieder(feld, punkte, q, r):
    """Federn auf der Haut: folgen dem Strich, liegen am Rumpf an, stehen an Hals, Schultern, Schenkeln und Schwanz ab."""
    P, U, d, zahl = punkte; N = feld.normal(P); D, Q = feld.gruppen(P); g = D.argmin(1); L = feld.lofts[0]; smax = L[-1, 6]; t = Q[:, 0] / smax; up = np.degrees(np.arctan2(np.abs(Q[:, 1]) + 1e-6, Q[:, 2])); W = gewichte(feld, P); out = []; z = (P[:, 2] - K[2]) / KS; HEISS = {}
    for i in range(len(P)):
        gi = g[i]; p, n, u = P[i], N[i], U[i]; art = 'rot'; l = .30; hub, ruhig = .10, .45; beide = False; bf = 1.0
        if gi in (1, 2, 5, 6): 
            au = np.linalg.norm((p - K - AUGE) / [.12, .125, .20])
            if gi == 1 and z[i] < .34 and au > 1 and p[1] > K[1] - .16: l, hub, art = np.interp(z[i], [-.2, .34], [.25, .13]), .14, 'rot' if p[1] > K[1] + .05 else 'deck'
            elif gi == 2 and z[i] < .20: l, hub, art = .18, .12, 'deck'
            else: continue
        if gi == 3 and p[1] < 1.15 or gi == 4 and p[1] < 1.02: continue
        if gi == 0:
            l = np.interp(t[i], [0, .12, .3, .45, .62, .76, .86, .97], [.42, .52, .46, .40, .42, .46, .40, .26]); vorn = ss(105, 150, up[i]); art = 'brust' if vorn > .5 and t[i] > .5 else 'deck' if up[i] > 62 or t[i] < .3 else 'rot'
            if t[i] < .42: hub = .16 + .10 * ss(.42, .1, t[i]) * ss(130, 60, up[i]); beide = up[i] > 45
            if t[i] > .70 and up[i] < 70: l *= 1.30; hub = .34 * ss(75, 25, up[i]) + .12; beide = True   # Mähne
            if t[i] > .5 and vorn > .02: l *= np.interp(vorn, [0, 1], [.95, .78]); hub = .055; ruhig = 1.0
        elif gi == 3: l = np.interp(p[1], [1.1, 2.6], [.34, .42]); art = 'deck'; hub = .16; beide = p[1] < 1.6
        elif gi == 4: l = np.interp(p[1], [1.0, 1.7, 2.6], [.44, .50, .42]); art = 'deck'; hub = .18; beide = p[1] < 1.8
        l *= 1 + (zahl[i] - .5) * .24 * (1 - ruhig * .7); bf = 1 + .30 * ruhig; l *= 1.18 if gi == 0 else 1.12; hub *= .62; m = max(3, int(round(6 * min(1, .4 + .6 * q)))); w = np.linspace(0, 1, m); u = unit(u - n * (u @ n)); C = p - n * .015 + u * (l * w)[:, None] + n * (l * (hub * w + (.10 - hub * .35) * w ** 2) + .012 + .010 * (i % 3))[:, None]; s_ = np.cross(n, u); w8 = {S.N[j]: float(W[i, j]) for j in np.nonzero(W[i] > .02)[0]}; out.append((p[0] < 1e-6, feder(C, np.repeat(s_[None], m, 0), np.repeat(n[None], m, 0), l * bf * r.uniform(.46, .52), 'blatt', art, int(r.integers(4)), w8, .5, .20, 3, beide, rollen=r.uniform(-5, 5) * (1 - ruhig))))
    return [f for m, f in out if not m], [f for m, f in out if m]


def schwanzfedern(feld, q, r):
    """Lange Deckfedern beiderseits des Schwanzes (Bürzel)."""
    out = []; g = lambda n, m: max(m, int(round(n * q ** .5))); n = max(9, int(round(24 * min(1, .4 + .6 * q)))); T_ = np.array(S.schwanz); gl = LT.gelenke(T_)
    for rn, (h_, lf, wi) in enumerate(((.0, 1.0, 30), (.05, .72, 24), (.10, .5, 18))):
        for i in range(n):
            s = (i + .5 * (rn % 2)) / n; z = gl[-1] * s * .97; k = min(len(T_) - 2, np.searchsorted(gl, z, 'right') - 1); p = T_[k] + (T_[k + 1] - T_[k]) * (z - gl[k]) / (gl[k + 1] - gl[k]); hin = unit(T_[k + 1] - T_[k]); a = np.radians(np.interp(s, [0, 1], [wi + 10, wi - 8])); d = hin * np.cos(a) + np.array([np.sin(a), 0, 0]); l = np.interp(s, [0, .5, 1], [1.15, 1.25, 1.05]) * lf; rad = np.interp(-p[2], [1.85, 3.2, 5, 6.5], [.40, .26, .13, .06]); m = g(12, 5); w = np.linspace(0, 1, m); C = p + [rad * .8, h_ + rad * .15, 0] + d * (l * w)[:, None] + np.array([0, 1.0, 0]) * (.05 * np.sin(w * 2.8) - .10 * w ** 2)[:, None]; Q = np.cross([0, 1.0, 0], d); out.append(feder(C, np.repeat(Q[None], m, 0), np.repeat([[0, 1.0, 0]], m, 0), l * .34, 'arm' if rn == 0 else 'deck', 'arm' if rn == 0 else 'deck', int(r.integers(2 if rn == 0 else 4)), {f'Tail{k + 1}': 1.0}, .5, .12, g(4, 3)))
    return out


# ================================================================ Hörner, Krallen, Zähne, Augen, Zunge
def fest(feld, q):
    li, mi = [], []; k = lambda *p: np.array(p, float) * KS + K; g = lambda n, m=3: max(m, int(round(n * q ** .6))); H = lambda pts, r_, **a: horn([k(*p) for p in pts], r_ * KS, **a).an('Head')
    li.append(H([(.215, .22, .04), (.33, .36, -.26), (.47, .44, -.66), (.56, .58, -1.12), (.53, .82, -1.50), (.45, 1.10, -1.74)], .112, nu=g(40), nv=g(16, 6), ringe=13, tief=.05, riefen=6, rtief=.05, nr=0, wulst=.18)); li.append(H([(.285, .04, -.02), (.44, .05, -.28), (.58, .06, -.64), (.64, .18, -.98), (.62, .34, -1.20)], .070, nu=g(26), nv=g(12, 5), ringe=8, tief=.05, nr=1, wulst=.18))
    for z_, l, r_ in ((.46, .16, .026), (.31, .23, .034), (.15, .31, .042)): y = np.interp(z_, [0, .18, .40, .56], [.255, .272, .236, .186]); x = np.interp(z_, [0, .18, .40, .56], [.262, .285, .242, .172]); li.append(H([(x, y, z_), (x + .30 * l, y + .52 * l, z_ - .40 * l), (x + .42 * l, y + .80 * l, z_ - 1.05 * l)], r_, nu=g(12), nv=g(10, 5), nr=0, wulst=.2))   # Brauendornen
    for z_, l in ((.10, .26), (.30, .20), (.48, .14)): x = np.interp(z_, [0, .4, .7], [.25, .21, .14]); q3 = [unterkiefer(np.array(v, float) * KS) for v in ((x, -.27, z_), (x + .32 * l, -.27 - .40 * l, z_ - .40 * l), (x + .42 * l, -.27 - .50 * l, z_ - 1.05 * l))]; li.append(horn(q3, .034 * (l / .25) ** .5, nu=g(12), nv=g(10, 5), nr=0, wulst=.2).an('Jaw'))   # Kieferdornen
    ol = np.array([(.262, -.108, .30), (.232, -.112, .42), (.190, -.112, .60), (.150, -.108, .80), (.118, -.120, .98), (.074, -.152, 1.14)]); ul = np.array([(.212, -.128, .28), (.176, -.128, .46), (.136, -.128, .70), (.100, -.128, .90), (.055, -.122, 1.06)])
    def reihe(li_, pts, n, lg, um, kn):
        u = (np.arange(n) + .5) / n; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; p = np.stack([np.interp(u * s[-1], s, pts[:, c]) for c in range(3)], 1)
        for i in range(n): l = lg(u[i]) * (1 + .18 * np.sin(i * 2.7)); b = p[i] - [0, um * .02, 0]; e = b + np.array([.04 * l, um * l, -.30 * l]); m = (b + e) / 2 + [0, um * l * .05, .08 * l]; q3 = [np.array(x, float) * KS + K if kn == 'Head' else unterkiefer(np.array(x, float) * KS) for x in (b, m, e)]; li_.append(horn(q3, .021 * (l / .10) ** .55 * KS, nu=g(9), nv=g(8, 4), art='zahn').an(kn))
    reihe(li, ol, max(6, int(12 * min(1, .4 + .6 * q))), lambda u: np.interp(u, [0, .5, .82, .9, 1], [.045, .07, .12, .10, .07]), -1, 'Head'); reihe(li, ul, max(5, int(10 * min(1, .4 + .6 * q))), lambda u: np.interp(u, [0, .5, .85, 1], [.04, .06, .10, .07]), 1, 'Jaw')
    for kn, zz in (('FingersL', ZEHEN['F']), ('ToesL', ZEHEN['H'])):
        for j, (p, d, rr) in enumerate(zz): l = .42 if j < 3 else .30; q_ = unit(np.asarray(d) * [1, 0, 1]); li.append(horn([p - d * .05, p + q_ * l * .40 + [0, .075, 0], p + q_ * l * .84 + [0, .0, 0], p + q_ * l + [0, -.11, 0]], rr * 1.12, nu=g(20, 5), nv=g(12, 5), art='kralle', wulst=.18, flach=.72, spitz=1.5).an(kn if j < 3 else ('HandL' if kn[0] == 'F' else 'FootL')))
    c = k(*(AUGE - [.040, .004, .010])); vor = unit(np.array([.80, .02, .60])); li.append(kugel(c, .062, g(18, 8), g(26, 11), vorn=vor).an('Head')); R = .069; e = kugel(c, R, g(20, 8), g(22, 9), 'lid', vorn=(0, 1, 0))
    m = e.P[e.T][..., 0].max(1) <= .52; e.T = e.T[m]; ax = unit(np.cross([0, 1, 0], vor)); an = np.radians(-34); M = np.eye(3) * np.cos(an) + (1 - np.cos(an)) * np.outer(ax, ax) + np.sin(an) * np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); e.V = (e.V - c) @ M.T + c; e.N = e.N @ M.T; li.append(e.an('LidL'))
    # Zunge
    n, m = g(16, 6), g(8, 4); u = np.linspace(0, 1, n); C = np.stack([0 * u, np.interp(u, [0, .5, 1], [-.17, -.20, -.21]), np.interp(u, [0, 1], [.10, .98])], 1); C = unterkiefer(C * KS); b = .075 * KS * np.interp(u, [0, .2, .7, .92, 1], [.9, 1, .8, .45, .02]); w = np.linspace(0, 2 * np.pi, m + 1); hz = drehung(KIEFER) @ np.array([0, 1.0, 0]); V = C[:, None] + np.array([1.0, 0, 0]) * (np.cos(w)[None] * b[:, None])[..., None] + hz * (np.sin(w)[None] * b[:, None] * .35)[..., None]; V = V.reshape(-1, 3); T = raster_t(n, m + 1); N = normalen(V, T)
    if (N * (V - np.repeat(C, m + 1, 0))).sum() < 0: T = T[:, ::-1].copy(); N = -N
    f = np.repeat(ss(.42, .62, u), m + 1); mi.append(Teil(V, T, N, np.stack([np.repeat(u, m + 1), np.tile(w / (2 * np.pi), n)], 1), 'schlund', {'Tongue1': 1 - f, 'Tongue2': f})); return li, mi


def bauen(feld, punkte, q=1.0):
    """Alle Anbauteile: (links, Mitte)."""
    r = np.random.default_rng(11); li, mi = fest(feld, q); li += schwingen(q, r) + hinterschwingen(q, r) + schwanzfedern(feld, q, r)
    for f in (schweife, krone): a, b = f(q, r); li += a; mi += b
    a, b = gefieder(feld, punkte, q, r); return li + a, mi + b


if __name__ == '__main__':
    import time, schau; t0 = time.time(); q = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; FA = mit_phoenix('lava_farbe'); f = PF.koerper(); V, T = netz(f, *PF.gitter(.7)); print('Netz', round(time.time() - t0, 1)); X = FA.verteilen(f, V, T, mal=1.55 if q > .8 else 2.6); m = X['C'][:, 0] >= 0; pu = X['C'][m][:len(X['C'])], X['U'][m], X['d'][m], X['zahl'][m]; li, mi = bauen(f, pu, q); z = {}
    for t in li: z[t.art] = z.get(t.art, 0) + 2 * len(t.T)
    for t in mi: z[t.art] = z.get(t.art, 0) + len(t.T)
    print(len(li), len(mi), sum(z.values()), z, round(time.time() - t0, 1), 's'); V2, T2, N2, _ = spiegeln(V, T, (f.normal(V), 'v')); alle = li + mi + [t.spiegel() for t in li]
    FB = {'schwinge': ('#ffe090', '#8a1020'), 'arm': ('#ffc050', '#b02018'), 'deck': ('#c83818', '#ffb040'), 'rot': ('#7a1018', '#ff7a28'), 'brust': ('#ffa840', '#fff0c0'), 'schweif': ('#ffd060', '#d03018'), 'zunge': ('#ff9030', '#ffe080'), 'kern': ('#e0f8ff', '#60b0ff'), 'krone': ('#ffd878', '#ff8030'), 'tropfen': ('#ff5020', '#ffe8a0'), 'ring': ('#f0c050', '#f0c050'), 'strahl': ('#fff0b0', '#ff8020'), 'horn': ('#6a3a18', '#ffe0a0'), 'kralle': ('#e0b050', '#3a2010'), 'zahn': ('#f0e4c8',) * 2, 'auge': ('#401000', '#ffd040'), 'lid': ('#7a1418',) * 2, 'pfau': ('#a01838', '#ffc040'), 'schlund': ('#b03030',) * 2}
    A, o = [[V2], [T2], [N2], [np.tile(hexc('#b03818'), (len(V2), 1))]], len(V2)
    for t in alle: A[0].append(t.V); A[1].append(t.T + o); A[2].append(t.N); c0, c1 = FB[t.art]; A[3].append(hexc(c0) * (1 - t.P[:, :1]) + hexc(c1) * t.P[:, :1]); o += len(t.V)
    A = [np.concatenate(x) for x in A]; b = lambda von, auf, weit=35: schau.bild(A[0], A[1], von, auf, 900, 600, weit, N=A[2], C=A[3])
    schau.blatt([b((10, 8, 12), (0, 3, -2.5), 60), b((13, 5, -9), (0, 3, -3.5), 60), b((0, 16, -3), (0, 3, -3.6), 62), b((2.6, 5.9, 6.4), (0, 5.3, 2.4), 38), b((0, 5.0, 8.5), (0, 4.6, 2.3), 34), b((6, 1.2, 3.4), (0, 3, -1), 60)], 2, sys.argv[1]); print(round(time.time() - t0, 1), 's')
