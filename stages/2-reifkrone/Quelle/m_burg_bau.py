"""Schloss, Teil 2: Mauer, Torbau, Bergfried, Prunktreppe, Geländer, Pfosten, Hof, Ruine, Portalbogen."""
from m_burg import *
from m_burg import _netz, _rahmen, _bogenlinie, _kipp, _drehgrob, _r2, _dachschnee, Motion


def wand(w, h, reihen, feld, seed, x=0.0, y=0.0, z=0.0, grad=0, frei=None, farben=STEIN, vor=0.035, gf=(0.72, 0.5), ff=(1.35, 1.8), zelle=0.24, **k):
    """Ebenes Mauerwerk, Außenseite +z, dann um die Hochachse gedreht."""
    if fern(): r, f = max(1, reihen * (0.8 if S.art == 'pcf' else 0.7)), feld * 0.9
    else: r, f = max(1, reihen * je(voll=1, pc=gf[0], q=gf[1])), feld * je(voll=1, pc=ff[0], q=ff[1])
    if S.art == 'q': k.setdefault('moertel', None)   # der Streifen läge 12 mm hinter den Steinen und flimmert von weitem; dunkler Kern genügt
    return steinhaut(gerade(0, 0, 0), w, h, r, f, seed, farben, frei, vor=vor, zelle=0.6 if GROSS else zelle, **k).t(x, y, z).r(0, grad, 0)


def flach(w, h, z=0.0, c=STEIN[1], stoff='eisstein', y=0.0, x=0.0, grad=0):
    """Glatte Wandfläche für die Ferne: ein Viereck, Außenseite +z, Fuß y."""
    sk = STREIFEN[stoff][3] / max(h, 1e-6); P = np.array([[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0]]) + [x, y, z]; m = M(P, np.tile([0, 0, 1.0], (4, 1)), uv(stoff, P[:, 0], (P[:, 1] - y) * 0.99, 0.2, min(1, sk)), np.tile(lin(c), (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]]))
    if fern() and stoff in MITTEL: m.U = uv('weiss', P[:, 0] * 0, P[:, 1] * 0 + 0.0031); m.C = np.tile(fernton(c, stoff), (4, 1)) * np.array([0.93, 0.93, 1.05, 1.05])[:, None]   # in der Ferne nur Eckfarben, zum Fuß hin dunkler
    return m.r(0, grad, 0)


def simsleiste(L, y, z, h=0.16, t=0.14, c=HELL_ST[0], seed=1, schnee=True, gold=False, zapf=0, br=None):
    """Waagrechtes Gesims an der Vorderseite (Hinterkante z): Einzelsteine, Goldleiste, Schnee, Zapfen."""
    g = np.random.default_rng(seed); n = max(1, int(round(L / je(voll=0.9, pc=99 if GROSS else 2.6, q=99)))); b = L / n; m = M()
    for i in range(n): m = m + kasten(b - (0.008 if S.art == 'voll' else 0), h, t, HELL_ST[int(g.integers(4))] if S.art == 'voll' else c, f=0.025).t(-L / 2 + (i + 0.5) * b, y, z + t / 2)
    if gold and nah(): m = m + goldleiste(L, h * 0.34, 0.03).t(0, y - h * 0.12, z + t + 0.008)
    if schnee and nah(): m = m + schneelauf([(-L / 2 + 0.02, y + h / 2 - 0.01, z + t * 0.55), (L / 2 - 0.02, y + h / 2 - 0.01, z + t * 0.55)], t * 0.56, 0.055, seed)
    if zapf and nah(): m = m + zapfenreihe((-L / 2 + 0.1, y - h / 2 + 0.01, z + t * 0.8), (L / 2 - 0.1, y - h / 2 + 0.01, z + t * 0.8), zapf, (0.08, 0.42), 0.032, seed + 1)
    return m


def zinne(w, h, t, seed=1, schnee=0.14):
    """Mauerzinne aus Steinen mit Deckplatte und Schneehaube, Fuß y = 0."""
    seed = abs(int(seed)); g = np.random.default_rng(seed); m = M()
    if GROSS and fern(): return quader(w + 0.1, h + 0.1, t + 0.1, 'schnee', 0, 0, SCHNEE[1], tl=9, skal=0.1).t(0, h / 2, 0)
    if GROSS and S.art == 'q': return kasten(w, h, t, HELL_ST[seed % 4]).t(0, h / 2, 0) + flach(w + 0.10, t + 0.10, 0, SCHNEE[2], 'schnee', y=-(t + 0.10) / 2).r(-90, 0, 0).t(0, h + 0.02, 0)
    if S.art == 'voll' and not GROSS:
        for j in range(2):
            v = 0.5 + (0.12 if j else -0.12)
            for x, b in ((-w / 2 + w * v / 2, w * v), (w / 2 - w * (1 - v) / 2, w * (1 - v))): m = m + stein(b - 0.012, h / 2 - 0.01, t, STEIN[int(g.integers(5))], 0.03, tl=0.2, rau=0.008).t(x, h * (0.25 + 0.5 * j), 0)
    else: m = m + kasten(w, h, t, STEIN[seed % 5], f=0.03).t(0, h / 2, 0)
    return m + kasten(w + 0.12, 0.09, t + 0.12, HELL_ST[seed % 4], f=0.02).t(0, h + 0.045, 0) + decke(w + 0.10, t + 0.10, schnee, seed, 0.02, 0.07, 12, 9).t(0, h + 0.09, 0)


@modell('Mauer', 'Ringmauer', 'Schloss', 'RF_Mauer', stufen=2, ao=0.5, note='Mauerstück 7,75 m: Quader beidseitig, Pfeiler mit Rautenkristall, Wehrgang mit Zinnen, Schnee und Zapfen; die Kristalle glimmen, vom Gesims rieselt Schnee')
def mauer_(a):
    L = 7.74; D = 0.66
    if fern():
        for gr in (0, 180): a += wand(L, 4.0, 5, 1.3, 3 + gr, y=0.7, z=0.70, grad=gr) + flach(L, 5.6, 0.70, STEIN[2], grad=gr) if S.art == 'pcf' else flach(L, 4.0, 0.74, STEIN[1], y=0.7, grad=gr); a += flach(L, 0.7, 0.74, DUNKEL_ST[0], grad=gr) + flach(L, 0.92, 0.74, NAVY_ST[1], y=4.7, grad=gr)
        a += quader(L, 0.08, 1.6, 'schnee', 0, 0, SCHNEE[2], tl=9).t(0, 5.64, 0) + flach(1.48, 5.62, L / 2, STEIN[4], grad=90) + flach(1.48, 5.62, L / 2, STEIN[4], grad=270)
        for gr in (0, 180): a += sum((flach(0.44, 3.55, 0.80, NAVY_ST[1], x=x, y=0.85, grad=gr) for x in (-2.44, 0, 2.44)), M())   # Pfeiler
        for i in range(5): a += quader(0.92, 0.86, 1.5, 'schnee', 0, 0, SCHNEE[1], tl=9, skal=0.1).t(-3.12 + i * 1.56, 6.08, 0)
        return
    for gr in (0, 180):
        a += flach(L - 0.1, 5.3, D - 0.14, '#2c3f70', y=0.1, grad=gr) if S.art != 'voll' else M()
        a += wand(L, 3.95, 9, 0.86, 3 + gr, y=0.78, z=D - 0.02, grad=gr) + wand(L, 0.66, 2, 1.05, 5 + gr, z=0.73, grad=gr, farben=DUNKEL_ST, vor=0.045)
        a += (simsleiste(L, 0.72, 0.66, 0.12, 0.13, HELL_ST[1], 7 + gr) + simsleiste(L, 4.78, 0.62, 0.14, 0.16, HELL_ST[2], 8 + gr, gold=True)).r(0, gr, 0) + wand(L, 0.56, 1.4, 1.1, 9 + gr, y=4.86, z=0.745, grad=gr, farben=NAVY_ST, gf=(0.7, 0.7)) + simsleiste(L, 5.49, 0.62, 0.15, 0.185, HELL_ST[0], 11 + gr, zapf=26 if not gr else 18).r(0, gr, 0)
        for i, x in enumerate((-2.44, 0, 2.44)):   # Pfeiler
            p = kasten(0.44, 3.55, 0.17, NAVY_ST[i % 4], f=0.035).t(x, 2.62, D + 0.055) + kasten(0.58, 0.30, 0.24, HELL_ST[2], f=0.03).t(x, 0.93, D + 0.07) + kasten(0.56, 0.16, 0.24, HELL_ST[0], f=0.03).t(x, 4.40, D + 0.07)
            if S.art != 'q' or not gr: p = p + raute(0.155, 0.27, d=0.05).t(x, 3.73, D + 0.142)
            if S.art == 'voll': p = p + goldleiste(0.50, 0.05, 0.03).t(x, 1.12, D + 0.15) + goldleiste(0.50, 0.05, 0.03).t(x, 4.27, D + 0.15) + flocke(0.17, 0.012, HELL_ST[2], 0.3, 'eisstein').t(x, 2.35, D + 0.138) + schneelauf([(x - 0.26, 1.075, D + 0.13), (x + 0.26, 1.075, D + 0.13)], 0.07, 0.06, i)
            a += p.r(0, gr, 0)
    for s in (-1, 1): a += quader(0.04, 5.5, 1.3, 'eisstein', 0, 1, STEIN[4], tl=9, skal=0.19).t(s * (L / 2 - 0.02), 2.75, 0)
    a += decke(L, 1.18, 0.09, 4, 0.0, 0.02, 40, 9).t(0, 5.555, 0)
    for i in range(5): a += zinne(0.86, 0.66, 1.34, 20 + i).t(-3.12 + i * 1.56, 5.58, 0)
    glimmen(a, 0.12, 3)
    rieseln(a, [(x, 5.36, z) for x, z in je(voll=((-2.95, .86), (-1.22, .86), (1.22, .86), (2.95, .86), (-2.9, -.86), (-0.9, -.86), (1.5, -.86), (2.95, -.86)), pc=((-1.22, .86), (2.8, .86), (-2.8, -.86), (1.3, -.86)), q=((-1.3, -.86),))], 3.6, 3, 3, 0.30); sparen(a)


@modell('Pfosten', 'Treppenpfeiler', 'Schloss', 'RF_Pfosten', stufen=2, ao=0.25, note='Achteckpfeiler mit Eiskristall auf dem Kopf; Runensteine am Schaft und Splitter in der Druse pulsieren')
def pfosten(a):
    n = 8 / max(S.q, 1e-6) if S.art != 'qf' else 6 / S.q; ob = lambda P, c, st='eisstein', g=0.0: dreh(P, n, st, c, g, hart=20, laengs=False, band=1).r(0, 22.5, 0)
    if fern(): a += felder([(0.49, 0, 0.49, 0.14, DUNKEL_ST[0]), (0.49, 0.14, 0.32, 0.32, HELL_ST[0]), (0.32, 0.32, 0.29, 1.12, STEIN[1]), (0.29, 1.12, 0.48, 1.30, HELL_ST[1]), (0.48, 1.30, 0.48, 1.42, HELL_ST[0]), (0.48, 1.42, 0, 1.44, SCHNEE[2])], je(pcf=8, qf=6), 3, 0.05, np.pi / 8); a += eiskristall(0.17, 0.42, 3, 6).t(0, 1.40, 0); return
    v = S.art == 'voll'; a += ob([(0.46, 0), (0.49, 0.025), (0.49, 0.125), (0.465, 0.15), (0.42, 0.155)] if v else [(0.49, 0), (0.49, 0.14), (0.42, 0.155)], DUNKEL_ST[0]) + ob([(0.44, 0.15), (0.44, 0.19), (0.38, 0.27), (0.35, 0.30), (0.33, 0.31)] if v else [(0.44, 0.15), (0.34, 0.31)], HELL_ST[0]) + ob([(0.33, 0.30), (0.345, 0.32), (0.345, 0.37), (0.30, 0.39)], NAVY_ST[0])
    a += goldreif(0.435, 0.175, 0.035, 0.018, n) + goldreif(0.30, 0.405, 0.03, 0.022, n); a += ob([(0.297, 0.39), (0.285, 1.10)], STEIN[1]) if not v else M()
    for i in range(8):
        if v: a += (stein(0.185, 0.70, 0.05, STEIN[i % 5], 0.022).t(0, 0.745, 0.268) + (flocke(0.07, 0.010, HELL_ST[2], 0.2, 'eisstein') if i % 2 else raute(0.028, 0.05, d=0.012)).t(0, 0.80, 0.292)).r(0, 45 * i, 0) + kasten(0.045, 0.72, 0.05, HELL_ST[2], f=0.012).t(0, 0.745, 0.288).r(0, 45 * i + 22.5, 0)
        elif S.art == 'pc': a += quader(0.05, 0.71, 0.04, 'eisstein', 0, 1, HELL_ST[2], tl=9).t(0, 0.745, 0.300).r(0, 45 * i + 22.5, 0)
    a += dreh([(0, 0.4), (0.26, 0.4), (0.26, 1.1), (0, 1.1)], 8 / S.q, 'eisstein', DUNKEL_ST[1], hart=20).r(0, 22.5, 0) if v else M()
    a += goldreif(0.30, 1.095, 0.03, 0.022, n) + ob([(0.30, 1.10), (0.34, 1.13), (0.34, 1.18), (0.32, 1.20)], NAVY_ST[1]) + ob(spline([(0.31, 1.19), (0.33, 1.22), (0.42, 1.29), (0.48, 1.32), (0.485, 1.40), (0.46, 1.425), (0, 1.43)], 2, (3, 4, 5)) if v else [(0.31, 1.19), (0.48, 1.31), (0.48, 1.42), (0, 1.43)], HELL_ST[1])
    a += rundhaube(0.44, 0.07, 3, 0.03, 0.05, 30, 5).t(0, 1.425, 0) + zapfenkranz(0.46, 1.33, 14, (0.05, 0.24), 0.022, 2)
    a += druse([(0, 0, 0.115, 0.40, 0), (0.10, 0.03, 0.05, 0.22, 24), (-0.07, 0.08, 0.055, 0.25, 22), (-0.04, -0.11, 0.045, 0.19, 28)] if S.art != 'q' else [(0, 0, 0.13, 0.40, 0), (0.10, 0.05, 0.06, 0.24, 22)], seed=5, farbe=['#3aa8d0', '#7fe0f4', '#c8f8ff', '#ffffff']).t(0, 1.41, 0)
    if not v: a += sum((raute(0.045, 0.085, d=0.025).t(0, 0.78, 0.276).r(0, w, 0) for w in je(pc=(0, 90, 180, 270), q=(0, 180))), M())
    a += sum((kristall(0.042, 0.30, je(voll=6, pc=5, q=4), 'aqua', CYAN).r(ne * np.cos(np.radians(w)), 0, -ne * np.sin(np.radians(w))).t(np.sin(np.radians(w)) * 0.15, 1.53, np.cos(np.radians(w)) * 0.15) for w, ne in ((20, 22), (150, 26), (265, 24))[:je(voll=3, pc=3, q=2)]), M()); glimmen(a, 0.13, 3); sparen(a)


@modell('Gelaender', 'Balustrade', 'Schloss', 'RF_Gelaender', stufen=2, ao=0.2, note='Geländerstück 2,6 m mit gedrechselten Docken, Goldringen, Schneepolster und Zapfen; von den Spitzen tropft es')
def gelaender(a):
    L = 2.6
    if fern():
        a += quader(L, 0.17, 0.42, 'schnee', 0, 0, SCHNEE[2], tl=9, skal=0.2).t(0, 1.09, 0) + (quader(L, 0.18, 0.42, 'eisstein', 0, 0, NAVY_ST[0], tl=9).t(0, 0.09, 0) if S.art == 'pcf' else sum((flach(L, 0.18, 0.21, NAVY_ST[0], y=0, grad=q) for q in (0, 180)), M()))   # vier Seiten je Pfosten
        for i in range(6 if S.art == 'pcf' else 3): x = -1.08 + i * 0.432 if S.art == 'pcf' else -0.86 + i * 0.86; b = 0.17 if S.art == 'pcf' else 0.28; a += sum((flach(b, 0.86, 0.06, HELL_ST[1], y=0.17, grad=q) if q % 180 == 0 else flach(0.12, 0.86, b / 2, HELL_ST[3], y=0.17, grad=q) for q in (0, 90, 180, 270)), M()).t(x, 0, 0)
        return
    v = S.art == 'voll'
    if v:
        for i in range(3): a += stein(L / 3 - 0.008, 0.13, 0.43, NAVY_ST[i], 0.02).t((i - 1) * L / 3, 0.065, 0) + stein(L / 3 - 0.008, 0.10, 0.34, HELL_ST[i], 0.018).t((i - 1) * L / 3, 0.175, 0) + stein(L / 3 - 0.008, 0.115, 0.40, HELL_ST[(i + 1) % 4], 0.022).t((i - 1) * L / 3, 1.085, 0) + stein(L / 3 - 0.008, 0.06, 0.32, NAVY_ST[(i + 1) % 4], 0.012).t((i - 1) * L / 3, 1.005, 0)
        for s in (-1, 1): a += goldleiste(L, 0.028, 0.02).r(0, 90 - 90 * s, 0).t(0, 1.005, s * 0.168) + goldleiste(L, 0.022, 0.02).r(0, 90 - 90 * s, 0).t(0, 0.137, s * 0.185)
    else: a += kasten(L, 0.17, 0.42, NAVY_ST[0], f=0.02).t(0, 0.085, 0) + kasten(L, 0.16, 0.38, HELL_ST[1], f=0.02).t(0, 1.06, 0)
    p = [(0.105, 0.22), (0.115, 0.25), (0.105, 0.28), (0.062, 0.31), (0.066, 0.34), (0.118, 0.47), (0.122, 0.55), (0.085, 0.70), (0.058, 0.80), (0.062, 0.84), (0.095, 0.875), (0.10, 0.92), (0.085, 0.975)] if v else je(pc=[(0.11, 0.17), (0.062, 0.32), (0.12, 0.52), (0.058, 0.81), (0.10, 0.92), (0.10, 0.98)], q=[(0.10, 0.17), (0.12, 0.52), (0.07, 0.98)])
    for i in range(6):
        x = -1.08 + i * 0.432; d = dreh(spline(p, 3) if v else p, je(voll=18, pc=7 / 0.62, q=4 / 0.3), 'eisstein', HELL_ST[i % 4], hart=60 if v else 90, laengs=False, band=1, mod=(lambda th, y: 1 + 0.045 * np.cos(8 * th) * np.exp(-((y - 0.50) / 0.13) ** 2)) if v else None)
        if v: d = d + goldring(0.060, 0.325, 0.026, 0.018, 16) + goldring(0.058, 0.822, 0.026, 0.018, 16) + stein(0.24, 0.045, 0.24, HELL_ST[(i + 2) % 4], 0.012, rau=0.002).t(0, 0.238, 0) + schneestreu([(0.07, 0.262, 0.06), (-0.06, 0.262, 0.08)], 0.035, i)
        a += d.t(x, 0, 0)
    a += decke(L, 0.40, 0.088, 5, 0.012, 0.055, je(voll=40, pc=16, q=10), je(voll=8, pc=4, q=4)).t(0, 1.137, 0)
    if S.art != 'q':
        for s in (-1, 1): a += zapfenreihe((-1.25, 1.03, s * 0.19), (1.25, 1.03, s * 0.19), je(voll=11, pc=5), (0.04, 0.20), 0.016, 4 + s)
    for x, z, l in ((0.62, 0.19, 0.24), (-0.70, -0.19, 0.20), (-0.20, 0.19, 0.18))[:je(voll=3, pc=2, q=1)]: a += zapfen(l, 0.022 * je(voll=1, pc=1.2, q=1.5), 3, 9, 0.0).t(x, 1.04, z); tropft(a, [(x, 1.04 - l, z)], 0.98 - l, 8 + int(x * 4))
    sparen(a)


def rosette_(r, seed=1, glas=True):
    """Große Schneeflocken-Rosette (Mitte im Ursprung, Vorderseite +z): Steinring, Goldreifen, Strahlen, leuchtendes Glas, Flocke."""
    n = je(voll=56, pc=20, q=12, pcf=9, qf=6 if GROSS else 7) / max(S.q, 1e-6); lg = lambda m: m.r(90, 0, 0); v = S.art == 'voll'
    m = lg(dreh([(0, 0.02), (r * 0.98, 0.02)], n, 'weiss', None, hart=180, laengs=False)); m.N = np.tile([0, 0, 1.0], (len(m.P), 1)); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); m.F = np.where((f[:, 2] < 0)[:, None], m.F[:, ::-1], m.F); m.C = np.tile(SCHEIBE if glas else lin('#2a5fae'), (len(m.P), 1)); m = ruhig(m.stoff('fenster' if glas else 'atlas'))
    if fern() and GROSS:   # Goldscheibe, davor die leuchtende Scheibe; pcf mit Fase zur Wand
        k = je(pcf=10, qf=8); w = np.arange(k) * TAU / k + np.pi / k; F = np.array([(0, i, i + 1) for i in range(1, k - 1)]); N = np.tile([0, 0, 1.0], (k, 1)); sch = lambda q, z, st, C: M(np.c_[-np.sin(w) * q, np.cos(w) * q, np.full(k, z)], N, uv(st, w * 0, w * 0 + 0.0031), np.tile(C, (k, 1)), None, F)
        return sch(r * 0.95, 0.07, 'weiss', SCHEIBE).stoff('fenster') + (sch(r * 1.10, 0.03, 'metall', lin(GOLD)) if S.art == 'qf' else lg(dreh([(r * 0.93, 0.08), (r * 1.12, 0.0)], k / S.q, 'metall', GOLD, 0.8, hart=90, laengs=False)))
    if fern(): return m + lg(dreh([(r * 0.92, 0.04), (r * 1.02, 0.10), (r * 1.10, 0.0)], n, 'metall', GOLD, 0.8, hart=90, laengs=False))
    m = m + lg(dreh(spline([(r * 0.93, 0.03), (r * 0.95, 0.10), (r * 1.0, 0.13), (r * 1.06, 0.10), (r * 1.08, 0.0)], 2) if v else [(r * 0.93, 0.03), (r * 1.0, 0.13), (r * 1.08, 0.0)], n, 'metall', GOLD, 1.0, hart=60, laengs=False)) + lg(dreh([(r * 0.70, 0.03), (r * 0.72, 0.065), (r * 0.755, 0.065), (r * 0.775, 0.03)] if v else [(r * 0.70, 0.03), (r * 0.74, 0.07), (r * 0.78, 0.03)], n, 'metall', GOLD2, 1.0, hart=40, laengs=False))
    if S.art != 'q':
        for i in range(12): m = m + quader(0.035 * r ** 0.5, r * 0.24, 0.05, 'metall', 0, 1, GOLD, g=1.0, tl=9, bs=1).t(0, r * 0.85, 0.045).r(0, 0, i * 30)
    if v: m = m + sum((raute(0.05 * r ** 0.5, 0.08 * r ** 0.5, d=0.03).t(0, r * 1.0, 0.13).r(0, 0, i * 30) for i in range(12)), M())
    return m + flocke(r * 0.90, 0.05, '#eaf8ff', 0.0, 'eisstein', b=0.085, aeste=2 if S.art != 'q' else 1).t(0, 0, 0.065)


def bogenleibung(w, h, d, spitz, n=10, c=STEIN[1], y0=0.0):
    """Innenfläche eines Durchgangs (Tiefe d, Mitte z = 0): folgt dem Spitzbogen."""
    L = _bogenlinie(w, h, spitz, je(voll=n, pc=6, q=4, pcf=3, qf=2)); L = np.vstack([[L[0, 0], y0], [L[0, 0], h * 0.3]] + [L[1:-1]] + [[L[-1, 0], h * 0.3], [L[-1, 0], y0]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; k = je(voll=6, pc=2, q=1); zz = np.linspace(-d / 2, d / 2, k + 1); P = np.stack([np.stack([np.full(len(L), 0) + L[:, 0], L[:, 1], np.full(len(L), z)], 1) for z in zz], 1)
    m = _netz(P, len(L), k + 1, 'eisstein', s[-1], d, skal=min(1, 0.25 / (d / k))).f(c); mi = np.array([0, h * 0.4, 0]); fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])
    if (fn * (mi - m.P[m.F].mean(1))).sum() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    return m


@modell('Tor', 'Schlosstor', 'Schloss', 'RF_Tor', stufen=2, ao=0.6, note='Torbau 13 m: Spitzbogen aus Keilsteinen, Rosette mit leuchtendem Glas, zwei Türme, fünf Spitzen; der Runenkristall im Schlussstein pulst, Glimmerreif dreht sich')
def tor(a):
    with grossbau(): _tor(a)


def _tor(a):
    W, D, ow, oh = 13.0, 0.66, 3.5, 5.0; bg = oeffnung(0, 0, ow, oh, 0.36)[0]; hin = lambda f, y0: (lambda s0, s1, u, o: [(p, q, r - y0, t - y0) for p, q, r, t in f(s0, s1, u + y0, o + y0)])
    for gr in (0, 180):
        if fern():
            for s in (-1, 1): a += (flach(4.75, 4.75, D, STEIN[1], x=s * 4.125) + flach(4.75, 0.9, D + 0.1, NAVY_ST[1], x=s * 4.125, y=4.7)).r(0, gr, 0)
            a += flach(ow, 0.9, D, STEIN[1], y=4.2).r(0, gr, 0) if S.art == 'pcf' else M(); s = 1 if gr else -1; a += flach(2 * D, 4.75, s * W / 2 * s, STEIN[4], grad=s * 90) + flach(2 * D + 0.2, 0.86, W / 2, NAVY_ST[1], y=4.74, grad=s * 90) + flach(2 * D, 4.3 if S.art == 'pcf' else 4.75, -ow / 2, DUNKEL_ST[1], grad=s * 90)
            continue
        a += wand(W, 3.98, 9, 0.88, 3 + gr, y=0.74, z=D, grad=gr, frei=hin(bg, 0.74))
        for s in (-1, 1): a += (wand(4.75, 0.66, 2, 1.0, 5 + s + gr, x=s * 4.125, z=0.73, farben=DUNKEL_ST, vor=0.045) + simsleiste(4.75, 0.72, 0.66, 0.12, 0.13, HELL_ST[1], 7 + s).t(s * 4.125, 0, 0) + simsleiste(3.9, 4.78, 0.62, 0.14, 0.16, HELL_ST[2], 8 + s, gold=True).t(s * 4.55, 0, 0) + wand(3.9, 0.56, 1.4, 1.1, 9 + s, x=s * 4.55, y=4.86, z=0.745, farben=NAVY_ST, gf=(0.7, 0.7)) + simsleiste(3.9, 5.49, 0.62, 0.15, 0.185, HELL_ST[0], 11 + s, zapf=12).t(s * 4.55, 0, 0)).r(0, gr, 0)
        a += gewaende(ow, oh, 0.46, 0.20, je(voll=21, pc=13, q=9), HELL_ST, 5, 0.36).t(0, 0, D - 0.02).r(0, gr, 0)
        if S.art != 'q': L = _bogenlinie(ow + 0.98, oh + 0.46, 0.36, je(voll=10, pc=5)); L = L[1:-1]; a += _rahmen(L, 0.07, 0.24, GOLD).t(0, 0, D - 0.02).r(0, gr, 0)
    if nah(): a += bogenleibung(ow, oh, 2 * D, 0.36, 10, STEIN[0])
    for s in (-1, 1): a += (quader(0.04, 5.5, 1.3, 'eisstein', 0, 1, STEIN[4], tl=9, skal=0.19).t(s * (W / 2 - 0.02), 2.75, 0) if nah() else M()) + (decke(3.9, 1.18, 0.09, 4 + s, 0.0, 0.02, 24, 9) if nah() else quader(3.9, 0.06, 1.5, 'schnee', 0, 0, SCHNEE[2], tl=9)).t(s * 4.55, 5.57, 0) + zinne(1.0, 0.72, 1.30, 3 + s).t(s * 5.75, 5.58, 0)
    # Mittelbau über dem Bogen
    b, y0, h = 5.3, 4.86, 2.30
    for s in (-1, 1): a += quader(0.04, h, 1.70, 'eisstein', 0, 1, NAVY_ST[1], tl=9, skal=0.14).t(s * (b / 2 - 0.02), y0 + h / 2, 0)
    for gr in (0, 180): a += flach(b - 0.1, h - 0.05, 0.62, '#2c3f70', y=y0, grad=gr) if S.art in ('pc', 'q') else M()
    for s in (-1, 1): a += (flach(4.6, 5.35, D - 0.12, '#2c3f70', y=0.05, x=s * 4.10) + flach(4.6, 5.35, D - 0.12, '#2c3f70', y=0.05, x=s * 4.10, grad=180)) if S.art in ('pc', 'q') else M()
    for gr in (0, 180):
        if fern(): a += flach(b, h, 0.86, NAVY_ST[2]).t(0, y0, 0).r(0, gr, 0)
        else: a += wand(b, h, 6, 0.72, 40 + gr, y=y0, z=0.84, grad=gr, farben=NAVY_ST, frei=hin(kette_frei(*[oeffnung(s * 1.62, 5.55, 0.56, 1.25, 0.45)[0] for s in (-1, 1)]), y0) if not gr and S.art != 'q' else None) + simsleiste(b + 0.1, y0 + h + 0.06, 0.80, 0.16, 0.18, HELL_ST[0], 42, gold=True, zapf=12).r(0, gr, 0)
        if nah(): a += simsleiste(b + 0.06, y0 - 0.02, 0.80, 0.12, 0.13, HELL_ST[2], 43).r(0, gr, 0)
    a += (decke(b, 1.62, 0.1, 9, 0.02, 0.03, 26, 9) if nah() else quader(b, 0.14, 1.8, 'schnee', 0, 0, SCHNEE[2], tl=9).t(0, -0.06, 0)).t(0, y0 + h + 0.13, 0)
    if nah(): a += quader(b, 0.05, 1.62, 'eisstein', 0, 0, STEIN[2], tl=0.8, skal=0.15).t(0, y0 - 0.02, 0)
    for s in (-1, 1): a += (bfenster(0.58, 1.25, 7 + s) if nah() else fernfenster(0.72, 1.35)).t(s * 1.62, 5.55, 0.90 if S.art == 'q' or fern() else 0.84)
    a += rosette_(0.80, 3).t(0, 6.05, 0.88)
    for x, k in ((-2.0, 0.78), (-1.02, 0.95), (0, 1.12), (1.02, 0.95), (2.0, 0.78)):
        r = 0.40 * k ** 0.5; z0 = y0 + h + 0.14; a += (dreh([(r * 0.86, 0), (r * 0.80, 0.08), (r * 0.80, 0.36), (r * 0.95, 0.44)], 10 / max(S.q, 1e-6) if S.art == 'voll' else 20, 'eisstein', HELL_ST[1], hart=30, laengs=False, band=1) if nah() else M()).t(x, z0, 0) + (in_art('pc' if S.art == 'voll' else S.art, 0.62 if S.art == 'voll' else S.q, kegeldach, r * 1.06, 1.55 * k, je(voll=11, pc=5, q=5), je(voll=20, pc=11, q=10), int(x * 9) + 60, schnee=0.45, zapfen_=S.art == 'voll', spitze=0.07, knauf=S.art in ('voll', 'pc'), kante=S.art != 'q', rund_=je(voll=1.3, pc=0.6, q=0.6)) if nah() else ferndach([(r * 1.06, -0.52), (0.01, 1.55 * k)], je(pcf=5, qf=4), 0.45, 5, np.pi / 4)).t(x, z0 + 0.43, 0)
    fen = [(3.0, g, 0.34, 1.15) for g in (0, 180)] + [(8.05, g, 0.40, 1.45) for g in (0, 72, 144, 216, 288)]
    for s in (-1, 1): a += leichter(0.50, rundturm, 0.98, 7.35, 10.15, 11.05, 1.35, 11.35, 2.95, 60 + s, 1.24, 0.72, 8, fen, je(voll=0.60, pc=0.46), je(voll=0.42, pc=0.33), 16, 36, zapf=12, kons=14, knauf=0.10, n=44, fein=je(voll=1, pc=1.6, q=0.8), schlicht=True).t(s * 3.69, 0, 0)
    # Schlussstein mit pulsendem Runenkristall
    if nah(): a += platte(raute2d(0.42, 0.66), 0.12, 0.02 if S.art == 'voll' else 0, 'metall', GOLD, 1.0, unten=False).t(0, 5.22, 0.84) + (platte(raute2d(0.33, 0.54), 0.03, 0, 'eisstein', NAVY, unten=False).t(0, 5.22, 0.955) if S.art != 'q' else M())
    a.teil(kristall(0.20, 0.72, 6, 'aqua', CYAN).s_(1, 1, 0.8).t(0, 5.22, 1.10), (0, 5.22, 1.10), pulst(0.10, 4))
    if nah(): L = M(); L = sum((kristall(0.045, 0.17, 4 if S.art != 'voll' else 6, 'aqua', CYAN).t(0, 1.02, 0).r(0, 0, i * 45) for i in range(8)), M()); a.teil(L.t(0, 6.05, 1.05), (0, 6.05, 1.05), dreht(1, (0, 0, 1)))
    sparen(a)
    if fern(): y_, t_ = (4.2, 1.32) if S.art == 'pcf' else (4.86, 1.72); a += flach(ow, t_, 0, DUNKEL_ST[2], y=-t_ / 2).r(90, 0, 0).t(0, y_, 0)   # Unterseite über der Durchfahrt (erst nach dem Ausmisten)


@modell('Bergfried', 'Bergfried', 'Schloss', 'RF_Bergfried', stufen=2, ao=0.8, note='Hauptburg aus sieben Türmen, 27,8 m: Fensterfront, große Rosette, Lisenen, Gesimse, Schnee auf jedem Dach; Fahnen wehen, der Glimmerreif der Rosette dreht sich')
def bergfried(a):
    with grossbau(): _bergfried(a)


def _bergfried(a):
    B, T, H = 10.4, 4.02, 11.3; F_ = [(x, 1.95, 0.72, 2.35) for x in (-3.06, -1.53, 0, 1.53, 3.06)] + [(x, 6.05, 0.82, 3.0) for x in (-3.06, -1.53, 0, 1.53, 3.06)]
    if fern():
        for gr, b, t in ((0, B, T), (180, B, T), (90, 2 * T, B / 2), (-90, 2 * T, B / 2)): a += flach(b, H * 0.9, t, STEIN[1], grad=gr) + flach(b + 0.2, H * 0.1, t + 0.1, NAVY_ST[1], y=H * 0.9, grad=gr) if S.art == 'pcf' or gr != 180 else flach(b, H, t, STEIN[1], grad=gr)
        a += flach(B + 0.2, 2 * T + 0.2, 0, SCHNEE[2], 'schnee', y=-T - 0.1).r(-90, 0, 0).t(0, H, 0)
        for x, y, w, h in F_: a += fernfenster(w * 1.25, h * 1.08).t(x, y, T + 0.12)
    else:
        kw = dict(schlicht=True, **(dict(moertel=None) if S.art == 'q' else {})); kv = dict(moertel=None) if S.art == 'q' else {}; frei = lambda y0: (lambda f: lambda s0, s1, u, o: [(p, q, r - y0, t - y0) for p, q, r, t in f(s0, s1, u + y0, o + y0)])(kette_frei(*[oeffnung(x, y, w, h, 0.45)[0] for x, y, w, h in F_]))
        for gr, b, t, q in ((0, 8.4, T, 1), (180, 9.0, T, 0), (90, 4.4, B / 2, 0), (270, 4.4, B / 2, 0)):
            fw = je(voll=0.88, pc=1.10, q=1.15 if q else 1.9); wand_ = wand if q or S.art != 'pc' else (lambda *u, **v: in_art('q', 0.30, wand, *u, **v)); gf = (0.48, 0.40) if q else (0.32, 0.28); a += flach(b, 11.15, t - 0.10, '#2c3f70' if S.art != 'q' else '#8296b8', y=0.02, grad=gr) if S.art != 'voll' else M(); a += wand_(b, 4.40, je(voll=10, pc=12), fw,  3 + gr, y=0.80, z=t, grad=gr, frei=frei(0.80) if q and S.art != 'q' else None, gf=gf, ff=(1.9, 2.3), **(kv if q else kw)) + wand_(b, 4.75, je(voll=10, pc=12), fw,  5 + gr, y=5.45, z=t, grad=gr, frei=frei(5.45) if q and S.art != 'q' else None, gf=gf, ff=(1.9, 2.3), **(kv if q else kw)) + wand_(b, 0.72, 2, 1.0, 7 + gr, z=t + 0.12, grad=gr, farben=DUNKEL_ST, vor=0.05, **kw)
            a += (simsleiste(b, 0.78, t, 0.14, 0.18, HELL_ST[1], 9, schnee=S.art != 'q') + simsleiste(b, 5.30, t - 0.02, 0.20, 0.26, HELL_ST[0], 10, gold=bool(q) or S.art != 'q', zapf=20 if q and S.art != 'q' else 0) + simsleiste(b, 10.28, t - 0.02, 0.18, 0.22, HELL_ST[2], 11, gold=bool(q) or S.art != 'q', schnee=bool(q) or S.art != 'q') + wand_(b, 0.80, 2, 1.0, 12 + gr, y=10.38, z=t + 0.10, farben=NAVY_ST, gf=(0.6, 0.5), **kw) + (sum((simsleiste(b / 2 - 2.14, 11.26, t, 0.18, 0.32, HELL_ST[0], 13 + u, zapf=10 if S.art != 'q' else 0).t(u * (b / 4 + 1.07), 0, 0) for u in (-1, 1)), M()) if q else simsleiste(b, 11.26, t, 0.18, 0.32, HELL_ST[0], 13))).r(0, gr, 0)
        for i, x in enumerate((-3.82, -2.295, -0.765, 0.765, 2.295, 3.82)):   # Strebepfeiler der Front
            z = T; p = kasten(0.34, 4.3, 0.24, HELL_ST[i % 4], f=0.04).t(x, 3.0, z + 0.10) + kasten(0.46, 0.55, 0.34, DUNKEL_ST[i % 4], f=0.04).t(x, 0.98, z + 0.14) + kasten(0.28, 4.4, 0.20, HELL_ST[(i + 1) % 4], f=0.035).t(x, 7.75, z + 0.08) + kasten(0.40, 0.26, 0.30, NAVY_ST[i % 4], f=0.03).t(x, 10.05, z + 0.12)
            if S.art == 'q': p = kasten(0.32, 9.5, 0.24, HELL_ST[i % 4]).t(x, 5.40, z + 0.09) + kasten(0.44, 0.55, 0.34, DUNKEL_ST[i % 4]).t(x, 0.98, z + 0.14)
            if S.art != 'q': p = p + raute(0.09, 0.15, d=0.03).t(x, 5.02, z + 0.225) + (goldleiste(0.36, 0.05, 0.03).t(x, 1.30, z + 0.225) + goldleiste(0.42, 0.05, 0.03).t(x, 9.88, z + 0.24) if S.art == 'voll' else M())
            if S.art == 'voll': p = p + schneelauf([(x - 0.21, 1.27, z + 0.22), (x + 0.21, 1.27, z + 0.22)], 0.10, 0.08, i) + flocke(0.12, 0.012, GOLD, aeste=1).t(x, 10.05, z + 0.275)
            a += p
        for i, (x, y, w, h) in enumerate(F_): a += (bfenster(w, h, 70 + i, stufe=0.5) if S.art != 'q' else questfenster(w, h)).t(x, y, T - 0.01 if S.art != 'q' else T + 0.03)
        a += decke(B - 0.4, 2 * T, 0.16, 8, 0.0, 0.03, 34, 22).t(0, H + 0.04, 0)
        for s in (-1, 1):   # Zinnen an Seiten und Rückseite
            for z in (-1.6, 0, 1.6): a += zinne(0.62, 0.55, 0.5, int(z * 3) + 30 + s).r(0, 90, 0).t(s * (B / 2 + 0.05), H + 0.05, z)
        for x in (-3.0, -1.0, 1.0, 3.0): a += zinne(0.72, 0.55, 0.5, int(x) + 40).t(x, H + 0.05, -T - 0.05) + zinne(0.72, 0.55, 0.5, int(x) + 50).t(x, H + 0.05, T + 0.05) if abs(x) > 2 else zinne(0.72, 0.55, 0.5, int(x) + 40).t(x, H + 0.05, -T - 0.05)
    # Rosette in steinernem Rund
    if nah(): a += dreh([(2.02, -0.30), (2.05, 0.14), (2.16, 0.20), (2.34, 0.18), (2.42, 0.08), (2.42, -0.30)] if S.art != 'q' else [(2.02, 0.05), (2.10, 0.19), (2.42, 0.08), (2.42, -0.30)], je(voll=60, pc=22, q=12) / S.q, 'eisstein', HELL_ST[0], hart=35, laengs=False, band=1).r(90, 0, 0).t(0, 12.35, T + 0.12) + schneekranz_bogen(2.44, 0.16, 3).t(0, 12.35, T + 0.10)
    a += rosette_(1.90, 5).t(0, 12.35, T + 0.20); a += dreh([(0, -0.16), (2.3, -0.16)][::-1], je(voll=40, pc=16, q=10, pcf=6, qf=5) / S.q, 'eisstein', STEIN[1], hart=180, laengs=False, skal=0.1).r(90, 0, 0).t(0, 12.35, T)
    if nah(): a.teil(sum((kristall(0.085, 0.34, 6 if S.art == 'voll' else 4, 'aqua', CYAN).t(0, 1.56, 0).r(0, 0, i * 30) for i in range(12)), M()).t(0, 12.35, T + 0.30), (0, 12.35, T + 0.30), dreht(1, (0, 0, 1)))
    # Türme: vorn, hinten, seitlich, Mitte
    kt = dict(schlicht=True, fein=je(voll=1, pc=1.5, q=0.7), feld=je(voll=0.82, pc=0.66), reihe=je(voll=0.54, pc=0.44))
    for s in (-1, 1):
        w = lambda *g: g if s > 0 else tuple(-x for x in g)
        a += leichter(0.46, rundturm, 1.52, 8.35, 12.0, 13.0, 2.02, 13.3, 4.0, 70 + s, 1.86, 0.9, 10, [(9.15, g, 0.50, 1.75) for g in w(0, 72, -72, 144)] + [(4.6, g, 0.46, 1.6) for g in w(36, 108)], dreihen=17, dspalten=46, zapf=14, kons=18, knauf=0.13, **kt).t(s * 5.45, 0, 3.15)
        a += leichter(0.46, rundturm, 1.58, 10.4, 14.7, 15.8, 2.04, 16.15, 4.35, 74 + s, 1.92, 0.9, 10, [(11.6, g, 0.52, 1.85) for g in w(36, 108, 180, 252)] + [(5.4, g, 0.48, 1.7) for g in w(108, 180)], dreihen=17, dspalten=46, zapf=12, kons=18, knauf=0.13, fernfen=(), **kt).t(s * 5.48, 0, -3.18)
        a += leichter(0.46, rundturm, 1.20, 15.6, 18.6, 19.5, 1.62, 19.8, 3.1, 78 + s, 1.4, 0.7, 8, [(16.35, g, 0.44, 1.6) for g in w(0, 60, 120, 180)], dreihen=14, dspalten=38, zapf=10, kons=14, knauf=0.11, von=11.3, **kt).t(s * 3.58, 0, 0)
        a += stange(1.55, 0.034, 17.15).t(s * 5.45, 0, 3.15); a.teil(fahne(2.24, 1.12, 3 + s).t(s * 5.45 + 0.04, 18.55, 3.15), (s * 5.45, 18, 3.15), pendelt(10, 5, (0, 1, 0), ph=0.2 + 0.2 * s))
    a += leichter(0.50, rundturm, 2.18, 17.6, 21.3, 22.55, 3.12, 22.95, 4.2, 90, 2.6, 0.8, 12, [(14.0, g, 0.62, 2.2) for g in (0, 180)] + [(18.6, g, 0.64, 2.0) for g in (0, 60, 120, 180, 240, 300)], dreihen=20, dspalten=64, kr=2.86, zapf=22, kons=26, knauf=0.21, von=11.3, n=64, **kt)
    glimmen(a, 0.12, 3); sparen(a, 20)


def schneekranz_bogen(r, d, seed=1):
    """Schnee auf der oberen Hälfte eines stehenden Rings (Mitte im Ursprung, Achse z)."""
    n = je(voll=26, pc=9, q=5); w = np.linspace(-1.15, 1.15, n); return schneelauf([(np.sin(x) * r, np.cos(x) * r, d * 0.3) for x in w], d * 1.2, 0.12, seed, seg=2)


@modell('Treppe', 'Prunktreppe', 'Schloss', 'RF_Treppe', stufen=2, ao=0.35, note='15 Stufen aus einzelnen Werksteinen, blauer Läufer mit Goldborte und gestickten Flocken, Wangen mit Schnee; Runensteine neben dem Läufer leuchten auf und ab')
def treppe(a):
    N, dy, dz, B = 15, 2.6 / 15, 5.5 / 15, 4.38; v = S.art == 'voll'; g = np.random.default_rng(3)
    def stufig(x0, x1, hoch, c, stoff, vorn=0.0, n=N, nx=1):
        """Treppenzug als Band: Setz- und Trittflächen, hoch über den Stufen."""
        P, Nn, U, F = [], [], [], []; X = np.linspace(x0, x1, nx + 1); k = 0; HV = STREIFEN[stoff][3]; st = N // n
        for i in range(n):
            y0, y1, z = i * dy * st + (hoch if i else 0), (i + 1) * dy * st + hoch, -i * dz * st + vorn; z1 = z - dz * st
            for (ya, za), (yb, zb), no in (((y0, z), (y1, z), (0, 0, 1.0)), ((y1, z), (y1, z1), (0, 1.0, 0))):
                l = np.hypot(yb - ya, zb - za); P += [np.c_[X, np.full(nx + 1, ya), np.full(nx + 1, za)], np.c_[X, np.full(nx + 1, yb), np.full(nx + 1, zb)]]; Nn.append(np.tile(no, (2 * nx + 2, 1))); u0 = g.uniform(0, 1); U += [uv(stoff, X, 0 * X + 0.002, u0, min(1, HV / l * 0.98)), uv(stoff, X, 0 * X + l, u0, min(1, HV / l * 0.98))]; j = np.arange(nx) + k; F += [np.stack([j, j + 1, j + nx + 2], 1), np.stack([j, j + nx + 2, j + nx + 1], 1)]; k += 2 * nx + 2
        return M(np.concatenate(P), np.concatenate(Nn), np.concatenate(U), None, None, np.concatenate(F)).f(c)
    n = je(voll=N, pc=N, q=N, pcf=5, qf=3)
    if v:
        for i in range(N):
            for s in (-1, 1):   # Werksteine links und rechts des Läufers
                xs = np.r_[0, np.cumsum(g.uniform(0.8, 1.2, 4))]; xs = 1.42 + xs / xs[-1] * (B - 1.42)
                for p, q in zip(xs[:-1], xs[1:]): a += stein(q - p - 0.012, dy + 0.05, dz + 0.09, STEIN[int(g.integers(5))], 0.022, tl=0.22, rau=0.006).t(s * (p + q) / 2, (i + 1) * dy - dy / 2 - 0.025, -i * dz - dz / 2 - 0.03 + 0.0)
            a += quader(2.9, dy, dz, 'eisstein', 0, 0, STEIN[1], tl=9, bs=1).t(0, (i + 0.5) * dy, -(i + 0.5) * dz)
        g2 = np.random.default_rng(7)
        for i in range(N):   # Schneereste in den Ecken der Stufen
            for s in (-1, 1): l = g2.uniform(0.7, 2.2); a += schneelauf([(s * (B - 0.02), (i + 1) * dy, -(i + 1) * dz + 0.07), (s * (B - l), (i + 1) * dy, -(i + 1) * dz + 0.05)], 0.09, 0.07, i * 2 + s + 1, seg=3, enden=0.9)
    else: a += sum((stufig(s * 2.9 - 1.5, s * 2.9 + 1.5, 0, STEIN[1] if s > 0 else STEIN[0], 'eisstein', 0, n, je(pc=2, q=1)) for s in (-1, 1)), M())
    # Läufer
    a += stufig(-1.42, 1.42, 0.022, '#2f7cc4', 'samt', 0.022, n, je(voll=10, pc=2, q=1)) 
    if nah():
        for s in (-1, 1): a += stufig(s * 1.42 - 0.055, s * 1.42 + 0.055, 0.034, GOLD, 'metall', 0.034, n); a += stufig(s * 1.27 - 0.03, s * 1.27 + 0.03, 0.026, '#a8dcf4', 'samt', 0.026, n) if S.art != 'q' else M()
    if v:
        for i in range(N): a += rohr([(-1.5, (i + 1) * dy + 0.035, -(i + 1) * dz + 0.04), (1.5, (i + 1) * dy + 0.035, -(i + 1) * dz + 0.04)], 0.014, 7, 'metall', GOLD2, 1.0) + kugel(0.028, 9, 'metall', GOLD, 1.0).t(-1.5, (i + 1) * dy + 0.035, -(i + 1) * dz + 0.04) + kugel(0.028, 9, 'metall', GOLD, 1.0).t(1.5, (i + 1) * dy + 0.035, -(i + 1) * dz + 0.04)
    if S.art in ('voll', 'pc'):
        for i in range(1, N, 4): a += flocke(0.155, 0.010, '#e8f6ff', 0.2, 'samt', aeste=2 if v else 1).r(-90, 0, 0).t(0, (i + 1) * dy + 0.024, -(i + 0.5) * dz)
    if nah():   # Runensteine an den Setzstufen
        for i in range(0, N, je(voll=1, pc=1, q=3)): a += sum((in_art('pc' if v else S.art, S.q, raute, 0.095, 0.064, d=0.034).t(s * 1.70, (i + 0.5) * dy, -i * dz + (0.012 if v else 0.0)) for s in (-1, 1)), M())
    glimmen(a, 0.15, 3)
    # Wangen: abgetreppte Quader mit Deckplatte, Schnee und Zapfen
    m_ = je(voll=N, pc=5, q=5, pcf=3, qf=2); st = N / m_
    for s in (-1, 1):
        for i in range(m_):
            y1 = (i + 1) * dy * st; z = -(i + 0.5) * dz * st; x = s * (B + 0.255)
            if v:
                y = 0; j = 0
                while y < y1 - 0.08: h = min(0.34, y1 - y); a += stein(0.44, h - 0.01, dz - 0.01, DUNKEL_ST[(i + j) % 4] if j else DUNKEL_ST[0], 0.022, tl=0.3, rau=0.006).t(x, y + h / 2, z); y += h; j += 1
                a += stein(0.52, 0.075, dz + 0.02, HELL_ST[i % 4], 0.018, tl=0.25).t(x, y1 + 0.02, z) + decke(0.50, dz + 0.03, 0.06, i * 3 + s + 1, 0.012, 0.05, 9, 7).t(x, y1 + 0.055, z)
            else: a += kasten(0.50, y1, dz * st, DUNKEL_ST[0]).t(x, y1 / 2, z) + (decke(0.50, dz * st, 0.07, i * 3 + s + 1, 0.012, 0.05, 6, 6) if nah() else quader(0.5, 0.04, dz * st, 'schnee', 0, 2, SCHNEE[2], tl=9)).t(x, y1, z)
    sparen(a)
