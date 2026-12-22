"""Kleintiere der Kohlemine: Grubenmaus, Schachtratte, Geodenschnecke, Lampenassel. Gebaut in handlicher Größe, gespeichert in Metern (mal = Vergrößerung beim Bauen)."""
import os, numpy as np
import bau
import sdfn as S3
from wesen import V3
from wteile import *
from bewegung import sin, cos
from k_gegner import Wesen, glocke, zacke, buschel, facetten, GOLD, KUPF, LI, LI2, LIG, AQ, AQG
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
LR = ((1, 'L'), (-1, 'R'))


def leben(w, ohren=True, tief=.012):
    """Atmen, Blinzeln, zuckende Ohren – auf die vorhandenen Bewegungen gelegt."""
    w.boden = [('Death', .7), ('Putzen', 2)]
    for n in [c for c in w.clips if c in ('Idle',)]:
        w.dehn(n, 'Body', lambda p: (1 + tief * sin(p * TAU * 4), 1 + tief * 1.5 * sin(p * TAU * 4), 1 + 0 * p))
        for s in (1, -1):
            if f'Eye{s}' in w.K: w.dehn(n, f'Eye{s}', lambda p: (1, 1 - .9 * glocke(p, .31, .010) - .9 * glocke(p, .36, .010) - .9 * glocke(p, .78, .010), 1))
            if ohren: w.dazu(n, f'Ear{s}', lambda p, s=s: (10 * glocke(p, .22 + .05 * s, .02) * sin(p * 220), s * 16 * glocke(p, .55 - .18 * s, .05), 0 * p))


def strecke(P, L):
    """Lage entlang eines Linienzugs (Meter ab Anfang) für jeden Punkt."""
    L = np.asarray(L, float); d = np.linalg.norm(np.diff(L, axis=0), axis=1); s0 = np.r_[0, np.cumsum(d)]; best = np.full(len(P), 9e9); out = np.zeros(len(P))
    for i in range(len(L) - 1): e = (L[i + 1] - L[i]) / d[i]; t = np.clip((P - L[i]) @ e, 0, d[i]); q = np.linalg.norm(P - L[i] - t[:, None] * e, axis=1); m = q < best; best[m] = q[m]; out[m] = s0[i] + t[m]
    return out


# ------------------------------------------------------------------ Maus und Ratte
def nager(name, de, ratte):
    w = Wesen(name, de, f'{ALT}/{name}.json', 2.2, (4400, 1400), 512, 3, .020, 'Pelt', 9.55 if ratte else 15.0); O, D, H, W, RO = ('#4c4668', '#2c2844', '#706a92', '#a49cb8', '#d08a84') if ratte else ('#a87650', '#74482e', '#cc9c70', '#f2ddc0', '#f0a898')
    for s in (1, -1): w.P[f'Eye{s}'] = V3(s * .232, .875, 1.085)
    w.knochen('Nase', 'Head', (0, .725, 1.44)); [w.knochen(f'Bart{s}', 'Nase', (s * .09, .720, 1.36)) for s in (1, -1)]; w.knochen('Kiefer', 'Head', (0, .665, 1.12)); g = w.g('leib', 'fell', amp=1.0, vox=.020, k=.05); h = w.g('haut', 'haut', amp=.8, vox=.017, anteil=.75, k=.02)
    g.kette('Body', [(0, .60, -.72, .30), (0, .68, -.38, .400), (0, .67, .12, .350), (0, .69, .48, .285)], O, sx=.94, k=.10); g.kette(['Neck', 'Head'], [(0, .70, .48, .280), (0, .76, .78, .275), (0, .80, .95, .265)], O, k=.08); g.ei('Head', (0, .90, .92), (.205, .175, .24), O, k=.06); g.kette('Head', [(0, .775, 1.12, .195), (0, .745, 1.30, .125)], O, sx=1.0, k=.06); g.kette('Nase', [(0, .745, 1.28, .118), (0, .728, 1.45, .066)], H, k=.04)
    g.kette('Kiefer', [(0, .660, 1.08, .110), (0, .660, 1.30, .058)], W, k=.03); [g.ei('Head', (s * .135, .715, 1.16), (.115, .100, .165), W, k=.05) for s in (1, -1)]
    for i in range(3 if ratte else 2): g.kette('Body', [(0, 1.02 - .02 * i, .10 - .34 * i, .070), (0, 1.09 - .03 * i, -.10 - .34 * i, .008)], D if ratte else O, k=.06)   # struppiger Rücken
    for s in (1, -1): [g.kette('Head', [(s * .19, y, z, .085), (s * (.19 + dx), y + dy, z - .16, .008)], H if ratte else O, k=.05) for y, z, dx, dy in ((.72, .95, .13, -.05), (.64, .90, .10, -.10))]
    for s, L in LR:
        E = f'Ear{s}'; c = V3(s * .440, 1.275, .640); g.kette(E, [(s * .205, .99, .700, .090), (s * .300, 1.075, .640, .060)], O, sy=.6, k=.04); h.ei(E, c, (.285, .300, .060), RO, (-8, s * 22, -s * 22), .03); h.kette(E, [(s * .27, 1.06, .690, .080), (s * .37, 1.18, .655, .11)], RO, sy=.45, k=.04); h.ei(E, c + V3(s * .02, -.005, .050), (.225, .240, .040), '#f8c0ac' if not ratte else '#b86a78', (-8, s * 22, -s * 22), .012, 1)
        if ratte and s < 0: h.quader(E, c + V3(s * .20, .17, 0), (.05, .05, .2), .01, RO, (0, 0, 30), .008, 1)   # eingerissenes Ohr
        x = s * .33; Hd, KH, FH = f'Hind{L}', f'KneeHind{L}', f'FootHind{L}'; g.ei(Hd, (s * .265, .555, -.56), (.165, .255, .275), O, (20, 0, 0), .06); g.kette(Hd, [(s * .30, .46, -.50, .150), (x, .36, -.45, .095)], O); g.kette(KH, [(x, .355, -.455, .088), (x, .21, -.66, .062)], D if ratte else O, k=.03); h.kette(KH, [(x, .235, -.62, .050), (x, .105, -.83, .046)], RO)
        F, KF, FF = f'Fore{L}', f'KneeFore{L}', f'FootFore{L}'; g.ei(F, (s * .245, .560, .40), (.125, .195, .165), O, (-10, 0, 0), .05); g.kette(F, [(s * .29, .47, .36, .100), (x, .36, .27, .070)], O); g.kette(KF, [(x, .35, .275, .066), (x, .22, .38, .048)], D if ratte else O, k=.03); h.kette(KF, [(x, .235, .365, .042), (x, .105, .475, .038)], RO)
        for fb, z, l, n_ in ((FH, -.84, .30, 4), (FF, .47, .15, 4)):
            h.kette(fb, [(x, .070, z, .050), (x + s * .01, .050, z + l * .55, .052)], RO, sx=1.15, k=.02)
            for i in range(n_): dx = (i - (n_ - 1) / 2) * .038; q = V3(x + s * .01 + dx, .045, z + l * .60); e = q + V3(dx * .75, -.012, .115 - .02 * abs(i - 1.5)); h.kette(fb, [(*q, .024), (*((q + e) / 2 + V3(0, .014, 0)), .021), (*e, .018)], RO, k=.012); w.teil(dorn(e + V3(0, .002, .005), e + V3(dx * .1, -.022, .055), .011, '#e8d8c0', '#fffdf4', (0, .12, 0), 5, 3, 'weiss'), fb, klein=True)
    T = [w.P[f'Tail{i}'] for i in range(6)]; ende = T[5] + V3(.150, .035, .200); ra = [.092, .074, .060, .047, .036, .026]; h.kette([f'Tail{i}' for i in range(6)], [(*(T[0] + V3(0, 0, .16)), .10)] + [(*p, q) for p, q in zip(T[1:], ra[1:])] + [(*ende, .009)], RO, k=.02, zieh=1.6); h.fein = None
    def schwanz(P, C, N, h_): s = strecke(P, [T[0] + V3(0, 0, .16), *T[1:], ende]); m = maske(P[:, 2], -.98, -1.06); q = .5 + .5 * cos(s * TAU / .058); return C * (1 - .34 * (m * q ** 4))[:, None]
    def relief(P, g_): s = strecke(P, [T[0] + V3(0, 0, .16), *T[1:], ende]); m = maske(P[:, 2], -.98, -1.06); n = S3.nz(P, 6, 3, 3); return -.010 * m * (.5 + .5 * cos(s * TAU / .058)) ** 4 + .004 * n, (1 + .08 * n)[:, None]
    h.malen.append(schwanz); h.fein = relief
    def malen(P, C, N, g_):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 5, 9, 3); C = misch(C, D, .65 * maske(N[:, 1] + .25 * n, .5, 1.0) * maske(z, 1.2, .8)); C = misch(C, W, (.55 if ratte else .85) * maske(-N[:, 1] + .22 * n, .30, .80) * maske(y, .62, .46)); C = misch(C, D, .55 * maske(q + .02 * n, .06, .015) * maske(z, 1.0, 1.25) * maske(N[:, 1], .1, .5)); d = np.linalg.norm((np.c_[q, y, z] - [.232, .875, 1.085]) * [1, 1.15, .85], axis=1); C = misch(C, '#1a1216', maske(d, .136, .118)); C = misch(C, H, .6 * maske(np.abs(d - .165), .025, .010) * maske(y, .88, .95))
        return misch(C, '#141018', .55 * maske(n + .5 * S3.nz(P, 13, 4, 2), .35, .75) * maske(y, .75, .35)) if not ratte else misch(C, '#8a70c8', .35 * maske(n, .2, .7) * maske(N[:, 1], .2, .7))   # Kohlestaub
    g.malen.append(malen)
    for s in (1, -1):
        w.lid(g, f'Eye{s}', (s * .236, .885, 1.085), .108, (s * .80, .16, .58), O, 1.12, 5 if ratte else -12); w.auge(f'Eye{s}', (s * .236, .885, 1.085), .112, (s * .80, .16, .58), '#8a2a3c' if ratte else '#4a2a1c', '#080406', gross=1.45, pup=.95, platt=.92)
        for i, (dy, dz, l) in enumerate(((.05, 0, .46), (.02, -.03, .52), (-.02, -.05, .50), (-.055, -.02, .40), (.075, -.05, .36))): p = V3(s * .080, .725 + dy * .5, 1.385 + dz); w.teil(dorn(p, p + V3(s * l, dy * 3.0 + .03, -.12 - .04 * i), .0062, '#f4ecdc', '#ffffff', (0, .08, 0), 3, 5, 'weiss', .5), f'Bart{s}')
        w.teil(dorn((s * .017, .680, 1.395), (s * .015, .590, 1.408), .018, '#f0dca0', '#fffbe8', n=6, seg=2, stoff='knochen'), 'Head')
    w.teil(kugelteil((0, .742, 1.510), (.050, .040, .038), '#e87a80' if not ratte else '#c05a68', 14, 'pilz'), 'Nase'); [w.teil(kugelteil((s * .024, .736, 1.540), (.012, .010, .008), '#5a1c28', 6), 'Nase', klein=True) for s in (1, -1)]
    if ratte:   # Ohrring mit Kristall, Halstuch, Kristalle auf dem Rücken
        p = V3(.590, 1.090, .665); w.teil(rohr([p + V3(np.cos(t) * .012, np.sin(t) * .072 - .055, np.cos(t) * .072) for t in np.linspace(0, TAU, 17)], .0135, 7, 'metall', GOLD, geschlossen=True), 'Ear1'); w.teil(zacke(p + V3(0, -.135, 0), p + V3(0, -.265, .01), .034, 6, '#3cc8c0', '#e8fffa'), 'Ear1', glut=AQG, rund=False)
        t = w.g('tuch', 'stoff', anteil=.35, vox=.018, k=.02); t.kette('Neck', [(np.sin(a) * .315, .70 - .10 * np.cos(a), .60 + .10 * np.cos(a), .062) for a in np.linspace(0, TAU, 13)], '#b8283c', sy=.6, k=.02); t.kette('Neck', [(0, .520, .760, .105), (0, .370, .790, .015)], '#b8283c', sy=.35, k=.03); t.malen.append(lambda P, C, N, g_: misch(C, '#f0c060', .85 * maske(S3.zellen(P, 11, 3)[:, 0], .26, .18)))
        buschel(w, 'Body', (.02, 1.04, -.30), (.05, 1, -.35), .235, .048, .5, 31, anzahl=6); buschel(w, 'Body', (-.10, .97, -.62), (-.25, 1, -.6), .150, .034, .5, 32, anzahl=4)
    else:       # Winziger Grubenhelm mit Kristalllampe
        k = lambda m: m.r(8, 0, 0).t(0, 1.085, .905); w.teil(k(dreh([(.225, 0), (.262, -.012), (.268, .004), (.222, .026), (.205, .075), (.165, .135), (.085, .172), (0, .180)], 26, 'metall', '#d8983c').s_(.92, 1, 1.05)), 'Head'); w.teil(k(rohr([(0, .176 * np.sin(a) + .014, .222 * np.cos(a)) for a in np.linspace(.12, np.pi - .12, 11)], .018, 7, 'metall', '#8a5228')), 'Head'); w.teil(k(reif((0, .026, 0), (0, 1, 0), .208, .026, .012, '#8a5228', 24, 1.1)), 'Head')
        w.teil(k(dreh([(0, 0), (.062, 0), (.068, .020), (.068, .050), (.054, .058), (.050, .046), (0, .046)], 16, 'metall', GOLD).r(78, 0, 0).t(0, .080, .188)), 'Head'); w.teil(k(kugel(1, 12 / bau.S.q, 'weiss', '#fff4c0').s_(.050, .050, .026).t(0, .070, .240)), 'Head', glut='#ffd870'); w.teil(rohr(spline([(-.215, 1.075, .90), (-.262, .86, .96), (-.15, .640, 1.02), (0, .585, 1.04), (.15, .640, 1.02), (.262, .86, .96), (.215, 1.075, .90)], 3), .013, 6, 'leder', '#5a3020'), 'Head'); [w.teil(kugelteil((s * .236, 1.080, .95), (.020, .020, .020), GOLD, 7, 'metall'), 'Head', klein=True) for s in (1, -1)]
    w.fokus((0, .82, 1.10), .42, 1.6); leben(w)
    # Schnuppern: Nase und Schnurrhaare zittern in jeder Ruhepause, beim Laufen wippen sie
    sn = lambda p: maske(np.abs(p - .20), .13, .09) + maske(np.abs(p - .66), .16, .11); w.dazu('Idle', 'Nase', lambda p: (5 * sn(p) * sin(p * TAU * 26), 3 * sn(p) * sin(p * TAU * 13), 0)); w.dehn('Idle', 'Nase', lambda p: (1 + .04 * sn(p) * sin(p * TAU * 26), 1, 1 - .04 * sn(p) * sin(p * TAU * 26))); [w.dazu('Idle', f'Bart{s}', lambda p, s=s: (4 * sn(p) * sin(p * TAU * 26 + 1), s * 9 * sn(p) * sin(p * TAU * 26), 0)) for s in (1, -1)]; w.dazu('Idle', 'Kiefer', lambda p: (6 * maske(np.abs(p - .66), .12, .08) * np.abs(sin(p * TAU * 13)), 0, 0)); [w.dazu('Walk', f'Bart{s}', lambda p, s=s: (0, s * (12 + 6 * sin(p * TAU * 2)), 0)) for s in (1, -1)]
    # Männchen machen und Pfoten putzen (zusätzlicher Clip)
    P = lambda b, x=0, y=0, z=0: {b: (x, y, z)}; auf = {'Body': (-52, 0, 0), 'Body.pos': (0, .30, -.34), 'Neck': (18, 0, 0), 'Head': (24, 0, 0), 'HindL': (50, 0, 0), 'HindR': (50, 0, 0), 'ForeL': (-6, -20, 0), 'ForeR': (-6, 20, 0), 'KneeForeL': (-46, 0, 0), 'KneeForeR': (-46, 0, 0), 'Tail0': (46, 0, 0), 'Tail1': (8, 0, 0)}; L = [(0, {}), (.16, auf)]
    for i in range(6): k = 1 if i % 2 else -1; L.append((.24 + .09 * i, {'Head': (30 + 6 * k, 10 * k, 6 * k), 'ForeL': (-22 - 14 * k, -22, 0), 'ForeR': (-22 + 14 * k, 22, 0), 'KneeForeL': (-62 + 10 * k, 0, 0), 'KneeForeR': (-62 - 10 * k, 0, 0)}))
    w.neu('Putzen', 2.6, L + [(.82, auf), (1, {k: (0, 0, 0) for k in auf})]); return w


@wesen('mine_mouse', 'Grubenmaus', 'Kleintier')
def maus(): return nager('mine_mouse', 'Grubenmaus', False)


@wesen('pit_rat', 'Schachtratte', 'Kleintier')
def ratte(): return nager('pit_rat', 'Schachtratte', True)


# ------------------------------------------------------------------ Geodenschnecke
@wesen('geode_snail', 'Geodenschnecke', 'Kleintier')
def schnecke():
    w = Wesen('geode_snail', 'Geodenschnecke', f'{ALT}/geode_snail.json', 1.6, (4400, 1400), 512, 3, .022, 'Pelt', 10.0); HA, HD, HL, SC, SD = '#2f9c94', '#17605e', '#8ce8d4', '#5a34a4', '#2a1656'
    [w.knochen(f'Fuehler{s}', 'Head', (s * .085, .330, .860)) for s in (1, -1)]; g = w.g('leib', 'haut', amp=2.0, vox=.013, k=.05); h = w.g('haus', 'glatt', vox=.013, k=.012, anteil=1.3)
    g.kette('Body', [(0, .060, -1.18, .030), (0, .120, -.85, .165), (0, .160, -.40, .265), (0, .170, .05, .285), (0, .170, .42, .250)], HA, sx=1.12, sy=.80, k=.05); g.kette('Body', [(0, .045, -1.17, .035), (0, .050, -.60, .300), (0, .050, .0, .355), (0, .050, .46, .300)], HD, sx=1.28, sy=.24, k=.03); g.kette('Body', [(0, .22, .30, .240), (0, .40, .02, .225), (0, .46, -.20, .20)], HA, k=.08)
    g.kette('Head', [(0, .200, .40, .225), (0, .345, .600, .215), (0, .450, .730, .190)], HA, k=.08); g.ei('Head', (0, .390, .830), (.150, .120, .110), HL, None, .05); g.kette('Head', [(-.10, .345, .890, .022), (0, .322, .930, .024), (.10, .345, .890, .022)], HD, k=.02); g.quader('Body', (0, -.10, -.2), (1, .10, 2), .01, HD, None, .01, 1)
    g.grob = lambda P, g_: .0075 * np.cos(P[:, 2] * 30 + 2 * np.sign(P[:, 0])) * maske(P[:, 1], .13, .05) * maske(np.abs(P[:, 0]), .10, .24)   # gewellter Saum der Sohle
    for s in (1, -1): g.kette(f'Antenna{s}', [(s * .095, .520, .760, .058), (s * .170, .700, .850, .042), (s * .270, .905, .945, .040)], HA, k=.02); g.ei(f'Antenna{s}', (s * .280, .930, .955), (.072, .070, .070), HL, k=.02); g.kette(f'Fuehler{s}', [(s * .075, .345, .850, .034), (s * .140, .285, .960, .024), (s * .165, .275, 1.005, .026)], HL, k=.015); w.auge(f'Eye{s}', (s * .288, .955, .975), .088, (s * .30, .12, .95), '#ffd860', '#0a0614', gross=1.10, pup=.72, schlitz=1.25, platt=.92)
    GE = V3(.250, .845, -.640)   # Mitte der Geodenhöhle
    # Haus: Spirale in der y-z-Ebene, nach innen gewunden
    M_, b_, R1, n_ = V3(0, .935, -.330), .178, .490, 46; th = np.linspace(.80, .80 + 2.55 * TAU, n_); ro = R1 * np.exp(-b_ * (th - th[0])); L = [(.0, M_[1] + r_ * np.sin(-t), M_[2] + r_ * np.cos(-t), r_ * .50) for t, r_ in zip(th, ro)]; h.kette('Shell', L, SC, sx=1.30, seite=(1, 0, 0), k=.004); [h.ei('Shell', (s * .11, *M_[1:]), (.11, .095, .095), SC, None, .02) for s in (1, -1)]
    def spir(P): y, z = P[:, 1] - M_[1], P[:, 2] - M_[2]; r_ = np.maximum(np.hypot(y, z), 1e-4); t = -np.arctan2(y, z); w_ = np.log(R1 / r_) / b_ + th[0]; k = np.round((w_ - t) / TAU); u = t + k * TAU; return u, (w_ - t) / TAU - k, r_   # Winkel entlang der Windung, Lage quer dazu
    def hausfein(P, g_): u, q, r_ = spir(P); ri = np.abs(sin(u * 11)) ** 6; n = S3.nz(P, 5, 3, 4); return (-.011 * ri * np.minimum(1, r_ / .3) + .006 * n), (1 + .20 * n - .22 * ri)[:, None]
    h.fein = hausfein
    def hausfarbe(P, C, N, g_):
        u, q, r_ = spir(P); n = S3.nz(P, 6, 5, 3); sei = np.abs(N[:, 0]); C = misch(C, '#8a5ae0', .7 * maske(n + .5 * sin(u * 5.5), .1, .9)); C = misch(C, SD, .75 * maske(np.abs(q), .30, .46)); C = misch(C, '#58e4d4', maske(np.abs(np.abs(q + .02 * n) - .17), .055, .035) * maske(sei, .2, .45)); C = misch(C, '#e8fffa', .8 * maske(np.abs(np.abs(q + .02 * n) - .17), .020, .008) * maske(sei, .2, .45)); d = np.linalg.norm((P - GE) * [.75, 1, 1], axis=1); C = misch(C, GOLD, .9 * maske(np.abs(d - .172 + .02 * n), .026, .010)); return misch(C, '#30104c', maske(d, .150, .130))
    def hausglut(P, C, N, g_): u, q, r_ = spir(P); return lin('#28b8a4') * (.55 * maske(np.abs(np.abs(q) - .17), .05, .02) * maske(np.abs(N[:, 0]), .2, .45))[:, None]
    h.malen.append(hausfarbe); h.glut = hausglut; h.ei('Shell', GE, (.190, .140, .140), SD, None, .012, 1)
    r = S.rng; c = GE + V3(-.02, 0, 0)   # aufgebrochene Geode: Kristalle wachsen in die Höhle
    for i in range(17): a = i * 2.4; e = np.sqrt((i + .5) / 17); d = norm(V3(-.55, -.10, -.10) + V3(0, np.cos(a), np.sin(a)) * e * 1.3); p = c + d * [.170, .140, .140]; w.teil(zacke(p, p + V3(r.uniform(.10, .19), 0, 0) - d * [0, .035, .035], r.uniform(.020, .034), 5, '#7a3cd8', LI2, r.uniform(0, 1)), 'Shell', glut=LIG, rund=False, klein=i > 10)
    buschel(w, 'Shell', (-.03, 1.275, -.350), (-.05, 1, -.10), .425, .072, .55, 51, '#4a28a8', '#c8fff4', '#6048e0', 7); buschel(w, 'Shell', (-.08, 1.200, -.570), (-.25, .9, -.65), .200, .042, .55, 52, '#4a28a8', '#c8fff4', '#6048e0', 5); buschel(w, 'Shell', (.02, 1.205, -.160), (.05, .95, .45), .165, .036, .5, 53, '#4a28a8', '#c8fff4', '#6048e0', 4)
    def haut(P, C, N, g_): x, y, z = P.T; n = S3.nz(P, 7, 5, 3); q = S3.zellen(P, 9, 3); C = misch(C, HL, .55 * maske(N[:, 1] + .3 * n, .5, 1.0) * maske(z, .1, .4)); C = misch(C, '#c8fff0', .85 * maske(q[:, 0], .22, .14) * maske(y, .10, .16)); return misch(C, HD, .6 * maske(-N[:, 1] + .2 * n, .3, .9))
    g.malen.append(haut); g.glut = lambda P, C, N, g_: lin('#30d0b0') * (.55 * maske(S3.zellen(P, 9, 3)[:, 0], .22, .12) * maske(P[:, 1], .10, .16))[:, None]
    w.fokus((0, .75, .85), .42, 1.4); leben(w, False, .010); [w.dazu(n, f'Fuehler{s}', lambda p, s=s: (14 * sin(p * TAU * 3 + s), s * 12 * sin(p * TAU * 2), 0)) for n in ('Idle', 'Walk') for s in (1, -1)]
    w.dehn('Walk', 'Body', lambda p: (1 - .02 * sin(p * TAU * 2), 1 - .02 * sin(p * TAU * 2), 1 + .05 * sin(p * TAU * 2))); return w


# ------------------------------------------------------------------ Lampenassel
@wesen('lamp_louse', 'Lampenassel', 'Kleintier')
def assel():
    w = Wesen('lamp_louse', 'Lampenassel', f'{ALT}/lamp_louse.json', 2.2, (4800, 1600), 512, 2, .016, 'Pelt', 20.0); PA, PD, PH, BL = '#1c6a80', '#123248', '#48a8b0', '#0e1c2e'
    w.haut_min = 2600; [w.knochen(f'Spitze{s}', f'Antenna{s}', (s * .40, 1.17, 1.13), (120, 8, .2)) for s in (1, -1)]; w.spitze = {f'Spitze{s}': V3(s * .14, .14, .16) for s in (1, -1)}; g = w.g('leib', 'chitin', amp=1.4, vox=.018, k=.010, anteil=1.4); b = w.g('beine', 'chitin', vox=.0165, k=.015, anteil=1.0, mass=.6)
    g.kette('Body', [(0, .42, -.95, .26), (0, .42, 0, .42), (0, .42, .62, .30)], BL, sx=1.15, sy=.62, k=.05); pr = lambda z: np.sqrt(max(0, 1 - ((z + .16) / 1.42) ** 2))
    for i in range(7):
        z = -.96 + .26 * i; f = pr(z); kn = f'Shield{i}'; g.ei(kn, (0, .50, z), (.760 * f, .660 * f, .225), PA, (-7 + 2.2 * i, 0, 0), .006)
        for s in (1, -1): g.kette(kn, [(s * .60 * f, .56, z, .115), (s * .770 * f, .330, z - .035, .060), (s * .80 * f, .255, z - .070, .014)], PA, sy=.75, seite=(0, 0, 1), k=.03)
        a = V3(0, .50 + .665 * f, z - .02)
        for s in (1, -1): x = s * .42 * f; q = V3(x, .50 + .660 * f * np.sqrt(1 - (.42 / .76) ** 2) - .012, z + .02); no = norm(V3(x / .58, (q[1] - .5) / .44, 0)); w.teil(richten(kugel(1, 7 / bau.S.q, 'weiss', '#d0fff6').s_(.062, .042, .062), q, no), kn, glut='#58ffe0'); w.teil(reif(q - no * .004, no, .062, .020, .013, GOLD, 7), kn, klein=True)
        for x in ((-.13, 0, .13) if i % 2 else (-.07, .07)): q = V3(x, .50 + .660 * f * np.sqrt(max(0, 1 - (x / (.76 * f)) ** 2)) + .002, z + .01); w.teil(blatt3(q - V3(0, 0, .055), (0, .06, 1), (x, 1, 0), .115, .060, '#a8641c', '#ffd470', 'oval', 2, .16, 0, .10, 'metall'), kn, klein=x != 0)
    g.quader('Body', (0, -.24, 0), (1.2, .45, 2), .02, BL, None, .02, 1)
    g.ei('Head', (0, .560, .78), (.440, .360, .330), PD, None, .02); g.kette('Head', [(-.34, .70, .90, .06), (0, .82, 1.02, .075), (.34, .70, .90, .06)], PA, k=.03); g.ei('Head', (0, .43, 1.03), (.19, .13, .12), BL)
    for s in (1, -1):
        w.P[f'Eye{s}'] = V3(s * .285, .680, 1.010); w.auge(f'Eye{s}', (s * .285, .680, 1.010), .135, (s * .45, .15, .88), '#f8a83c', '#100810', '#fff0d0', gross=1.25, pup=.66, platt=.92); A = f'Antenna{s}'; b.kette(A, [(s * .155, .800, .960, .052), (s * .270, 1.010, 1.040, .036), (s * .400, 1.170, 1.130, .042)], PD, k=.02); b.kette(f'Spitze{s}', [(s * .400, 1.170, 1.130, .038), (s * .475, 1.245, 1.225, .028), (s * .535, 1.285, 1.300, .026)], PH, k=.015); w.teil(kugelteil((s * .555, 1.300, 1.330), .072, '#c8fff4', 9), f'Spitze{s}', glut='#58ffe0'); w.teil(reif((s * .528, 1.280, 1.292), norm(V3(s * .5, .35, .8)), .036, .030, .012, GOLD, 9), f'Spitze{s}', klein=True)
        w.teil(dorn((s * .10, .420, 1.10), (s * .025, .330, 1.205), .040, '#5a3a1c', '#ffd890', (s * .18, 0, .10), 7, 5, 'knochen'), 'Head')
        for j in range(3): w.teil(kugelteil((s * (.10 + .10 * j), .862 - .035 * j, 1.015 - .035 * j), (.026, .020, .026), GOLD, 7, 'metall'), 'Head', klein=j > 0)
        for i in range(6):
            kn = f'Leg{i}{s}'; z = w.P[kn][2]; a = V3(s * .42, .40, z); m = V3(s * .860, .470, z * 1.16); t = V3(s * 1.030, .200, z * 1.30); e = V3(s * 1.150, .035, z * 1.40); b.kette(kn, [(*a, .080), (*(a * .4 + m * .6 + V3(0, .02, 0)), .070), (*m, .056)], PD, k=.02); b.ei(kn, m, (.066, .062, .066), PH); b.kette(kn, [(*m, .054), (*t, .046), (*e, .026)], PA, k=.015); w.teil(reif(t, norm(m - t), .044, .022, .009, GOLD, 7), kn, klein=True)
            w.teil(dorn(e, e + V3(s * .062, -.020, z * .03), .026, '#5a3a1c', '#ffd890', (0, .15, 0), 4, 2, 'knochen'), kn, klein=True); w.teil(dorn((m + t) / 2 + V3(s * .035, .02, 0), (m + t) / 2 + V3(s * .125, .055, 0), .017, PD, PH, n=4, seg=1, stoff='chitin'), kn, klein=True)
    [w.teil(dorn((s * .10, .40, -1.18), (s * .24, .43, -1.42), .045, PD, PH, (s * .1, .1, 0), 7, 5, 'chitin'), 'Shield0') for s in (1, -1)]
    def panzer(P, C, N, g_):
        x, y, z = P.T; n = S3.nz(P, 4, 9, 3); i = (z + .96) / .26; r_ = i - np.floor(i + .5); q = maske(y, .42, .52); C = misch(C, PH, .50 * maske(N[:, 1] + .25 * n, .55, 1.0) * q); C = misch(C, '#2a9ca0', .8 * q * maske(np.abs(r_ - .34), .10, .04) * maske(z, .72, .66)); C = misch(C, '#0a1626', .75 * maske(np.abs(np.abs(r_) - .5), .10, .02) * maske(z, .74, .70)); return misch(C, '#7ae0d8', .55 * maske(np.abs(x), .045, .015) * maske(y, .9, 1.0) * maske(z, .72, .66))
    g.malen.append(panzer); w.fokus((0, .70, 1.0), .50, 1.45); leben(w, False, .010); return w
