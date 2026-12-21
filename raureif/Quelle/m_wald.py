"""Gruppe 3: Frostwald."""
from common import *
from asset import *
from reg import asset
G = 'Frostwald'


def sway(a, m, k=0.01, cyc=2, kind='wind', y0=0.0):
    a.wave(m, lambda V: np.stack([k * np.maximum(V[:, 1] - y0, 0) ** 2, 0 * V[:, 0], 0 * V[:, 0]], 1),
           lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.4 * k * np.maximum(V[:, 1] - y0, 0) ** 2], 1), cyc=cyc, kind=kind)


def pine(h=8.0, r=2.4, tiers=5, seed=1, snow=True, n=8):
    trunk = cyl(r * 0.1, h * 0.4, 6, r * 0.06, P['rinde']).vary(0.08, seed)
    crown = M()
    rng = np.random.default_rng(seed)
    for i in range(tiers):
        u = i / max(1, tiers - 1)
        y = h * (0.14 + 0.62 * u); rr = r * (1 - u * 0.72); th = h * (0.34 - 0.08 * u)
        tier = lathe([(rr * 0.3, th * 0.18), (rr, 0), (rr * 0.45, th * 0.55), (0, th)], n, P['tanne'], cap0=True, cap1=False, phase=rng.uniform(0, 1))
        rim = np.where(np.abs(tier.V[:, 1]) < 1e-6)[0]
        tier.V[rim[::2], 1] -= th * 0.1; tier.V[rim[::2], 0] *= 1.08; tier.V[rim[::2], 2] *= 1.08
        tier.jitter(rr * 0.05, seed * 10 + i).grad(P['tanne3'], P['tanne2'], lo=-th * 0.1, hi=th).vary(0.07, i)
        crown = crown + tier.t(0, y, 0)
    if snow: crown.snow(0.74, P['schnee'], 'snow', 0.3, seed)
    return trunk + crown


@asset
def tanne_gross():
    a = Asset('RF_TanneGross', 'Große Schneetanne', G, 'Verschneite Tanne, 11 m. Wiegt sich im Wind', dur=8)
    sway(a, pine(11, 3.2, 6, 1), 0.0012, 2)
    return a


@asset
def tanne_mittel():
    a = Asset('RF_TanneMittel', 'Schneetanne', G, 'Verschneite Tanne, 7 m', dur=8)
    sway(a, pine(7, 2.3, 5, 2), 0.002, 2)
    return a


@asset
def tanne_klein():
    a = Asset('RF_TanneKlein', 'Junge Tanne', G, 'Kleine Tanne, fast ganz im Schnee, 3 m', dur=8)
    m = pine(3.2, 1.3, 4, 3, n=6) + blob(1.2, 1, 0.3, 0.15, 3, P['schnee'], 'snow')
    sway(a, m, 0.006, 2)
    return a


@asset
def tanne_kahl():
    a = Asset('RF_TanneKahl', 'Erfrorener Baum', G, 'Kahler, vereister Baum mit Raureif, 7 m')
    m = cyl(0.32, 4.5, 6, 0.12, P['rinde']).jitter(0.05, 2).bend(0.02, 1, 0)
    rng = np.random.default_rng(5)
    for i in range(9):
        y = 1.6 + i * 0.5; L = 2.2 - i * 0.18; ang = i * 137
        br = tube([(0, y, 0), (L * 0.4, y + 0.25, 0), (L * 0.8, y + 0.2 + rng.uniform(-0.2, 0.4), rng.uniform(-0.3, 0.3)), (L, y + 0.6, 0)], 0.09 - i * 0.006, 4, P['rinde'], r_end=0.02).r(0, ang, 0)
        m = m + br
        m = m + icicles([0], y + 0.18, [0.25 + 0.15 * (i % 3)], 0.04, 4).t(L * 0.55, 0, 0).r(0, ang, 0)
    m = m + rock(0.6, 0, 0.6, 0.3, 4, P['rinde'], 'solid').t(0, 0, 0)
    m.snow(0.55, '#dfeefa', 'snow', 0.4, 2)
    a.add(m)
    return a


@asset
def frostbirke():
    a = Asset('RF_Frostbirke', 'Frostbirke', G, 'Weiße Birke mit eisblauem Laub, 8 m', dur=8)
    tr = cyl(0.22, 6.0, 6, 0.1, P['birke']).bend(0.015, 1, 2)
    for k in range(9): tr = tr + box(0.25, 0.06, 0.1, '#3d3a3a').t(0, 0.6 + k * 0.6, 0.2 if k % 2 else -0.2).r(0, k * 70, 0)
    crown = M()
    rng = np.random.default_rng(6)
    for i in range(7):
        c = ico(rng.uniform(0.9, 1.4), 1, P['eis'], 'ice').jitter(0.12, i).s(1, 0.8, 1)
        c.grad(P['eis3'], '#d9f3ff', lo=-1, hi=1).vary(0.07, i)
        crown = crown + c.t(rng.uniform(-1.3, 1.3), 4.6 + rng.uniform(-0.8, 1.6), rng.uniform(-1.3, 1.3) + 0.5)
    for k in range(4):
        tr = tr + tube([(0, 3.2 + k * 0.5, 0.15), (0.6, 3.8 + k * 0.5, 0.3), (1.1, 4.4 + k * 0.4, 0.4)], 0.07, 4, P['birke'], r_end=0.03).r(0, k * 90 + 20, 0)
    crown.snow(0.7, P['schnee'], 'snow', 0.3)
    sway(a, tr + crown, 0.002, 2)
    return a


def catmull(pts, k=6):
    P_ = np.asarray(pts, float); out = []
    P2 = np.vstack([P_[0], P_, P_[-1]])
    for i in range(1, len(P2) - 2):
        p0, p1, p2, p3 = P2[i - 1], P2[i], P2[i + 1], P2[i + 2]
        for t in np.linspace(0, 1, k, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P_[-1]); return np.array(out)


@asset
def rankenbaum():
    a = Asset('RF_Rankenbaum', 'Rankenbaum', G, 'Märchenbaum mit eingerollten, verschneiten Ästen wie am Schlossweg, 7 m', dur=10)
    bark = '#c9dbee'
    m = tube(catmull([(0, 0, 0), (0.25, 1.4, 0.1), (-0.15, 2.8, 0), (0.1, 4.2, -0.1), (-0.1, 5.6, 0.05), (0.1, 6.6, 0)], 4), 0.6, 7, bark, r_end=0.12)
    for k in range(5):
        m = m + tube([(0, 0.4, 0), (0.6, 0.15, 0), (1.1, 0.0, 0)], 0.22, 5, bark, r_end=0.06).r(0, k * 72 + 20, 0)
    for i in range(9):
        y0 = 1.8 + i * 0.5; ang = i * 137.5; L = 2.9 - i * 0.17; up = 0.9 - i * 0.04
        ctrl = [(0.2, y0, 0), (L * 0.45, y0 + up, 0.05), (L * 0.85, y0 + up * 1.15, 0.1), (L * 1.08, y0 + up * 0.75, 0.05),
                (L * 1.02, y0 + up * 0.3, 0), (L * 0.84, y0 + up * 0.38, -0.02), (L * 0.83, y0 + up * 0.62, 0), (L * 0.95, y0 + up * 0.6, 0)]
        pts = catmull(ctrl, 3)
        R = rotmat(0, ang, 0)
        br = tube(pts, 0.2 - i * 0.012, 5, bark, r_end=0.035).rm(R)
        m = m + br
        # Schneepolster auf dem Ast und Zapfenbart darunter
        for j in (4, 8, 12):
            p = R @ pts[min(j, len(pts) - 1)]
            m = m + blob(0.28 - i * 0.012, 0, 0.45, 0.15, i * 3 + j, P['schnee'], 'snow').t(p[0], p[1] + 0.12, p[2])
            m = m + icicles([0], p[1] - 0.1, [0.25 + 0.2 * ((i + j) % 3)], 0.04, 4).t(p[0], 0, p[2])
    m = m + blob(0.7, 1, 0.6, 0.15, 3, P['schnee'], 'snow').t(0.05, 6.5, 0)
    m.vary(0.05, 3)
    m.snow(0.6, P['schnee'], 'snow', 0.3)
    sway(a, m, 0.0016, 2)
    return a


@asset
def busch():
    a = Asset('RF_Busch', 'Schneebusch', G, 'Verschneiter Busch, 1,6 m', dur=8)
    m = M()
    for i in range(6):
        m = m + ico(0.45 + 0.08 * (i % 3), 1, P['tanne2']).jitter(0.08, i).t(np.sin(i * 1.9) * 0.55, 0.35 + (i % 2) * 0.35, np.cos(i * 1.9) * 0.5)
    m.grad(P['tanne3'], P['tanne2'], lo=0, hi=1.2).vary(0.07, 2)
    m.snow(0.45, P['schnee'], 'snow', 0.35, 4)
    sway(a, m, 0.04, 2)
    return a


@asset
def frostbeeren():
    a = Asset('RF_Frostbeeren', 'Frostbeerenstrauch', G, 'Strauch mit leuchtend blauen Frostbeeren, 1,4 m', dur=8)
    m = M()
    rng = np.random.default_rng(3)
    for i in range(7):
        ang = i * 51; L = rng.uniform(0.8, 1.3)
        m = m + tube([(0, 0, 0), (0.2 * L, 0.5 * L, 0), (0.45 * L, 0.95 * L, 0.05)], 0.04, 4, P['holz2'], r_end=0.015).r(0, ang, 0)
        for j in range(4):
            p = rotmat(0, ang, 0) @ np.array([0.2 * L + j * 0.08 * L, 0.5 * L + j * 0.14 * L, rng.uniform(-0.1, 0.1)])
            m = m + ico(0.12, 0, P['tanne2']).s(1, 0.5, 1.4).t(*p)
            if j % 2 == 0: m = m + ico(0.055, 0, P['beere'], 'rune').t(p[0], p[1] - 0.08, p[2] + 0.05)
    m.snow(0.75, P['schnee'], 'snow', 0.3)
    sway(a, m, 0.05, 2)
    return a


@asset
def eisblume():
    a = Asset('RF_Eisblume', 'Eisblume', G, 'Leuchtende Kristallblüte, 0,9 m. Öffnet und schließt sich langsam', dur=8)
    stem = tube([(0, 0, 0), (0.05, 0.35, 0), (0, 0.7, 0.03)], 0.025, 4, P['tanne2'], r_end=0.015)
    for sx in (-1, 1): stem = stem + extrude([(0, 0), (0.25, 0.08), (0.3, 0.14), (0.05, 0.06)], 0.01, P['tanne2']).r(0, 0, 25).s(sx, 1, 1).t(0, 0.2 + 0.1 * sx, 0)
    a.add(stem)
    bloom = M()
    for k in range(6):
        petal = crystal(0.05, 0.32, 4, 0.5, 0.1, P['eis2'] if k % 2 else P['rune'], 'ice' if k % 2 else 'rune').r(55, 0, 0).r(0, k * 60, 0)
        bloom = bloom + petal
    bloom = bloom + ico(0.06, 0, P['runeh'], 'rune')
    a.part(bloom.t(0, 0.72, 0.03), (0, 0.72, 0.03), combo(pulse(0.12, 2), spin((0, 1, 0), 1)), 'pulsieren')
    return a


@asset
def frostfarn():
    a = Asset('RF_Frostfarn', 'Frostfarn', G, 'Farnwedel mit Raureif, 1,1 m', dur=8)
    m = M()
    for k in range(7):
        L = 0.9 + 0.15 * (k % 3); pts_r, pts_l = [], []
        for j in range(9):
            u = j / 8; w = 0.2 * np.sin(np.pi * min(1, u * 1.15)) * (1 - u * 0.3)
            pts_r.append((w * (1.0 if j % 2 else 0.55), u * L)); pts_l.append((-w * (1.0 if j % 2 else 0.55), u * L))
        poly = [(0.015, 0)] + pts_r[1:-1] + [(0, L)] + pts_l[1:-1][::-1] + [(-0.015, 0)]
        fr = extrude(poly, 0.012, P['tanne2']).grad(P['tanne2'], '#d6eef6', lo=0, hi=L)
        m = m + fr.bend(0.45, 1, 2).r(0, k * 51, 0)
    sway(a, m, 0.06, 2)
    return a


@asset
def schneegras():
    a = Asset('RF_Schneegras', 'Schneegras', G, 'Bereiftes Grasbüschel, 0,7 m', dur=6)
    m = M()
    rng = np.random.default_rng(2)
    for k in range(14):
        h = rng.uniform(0.35, 0.75); ang = rng.uniform(0, 360); x, z = rng.uniform(-0.25, 0.25, 2)
        bl = extrude([(-0.03, 0), (0.03, 0), (0.005, h)], 0.01, '#9fb8a0').r(rng.uniform(-15, 15), ang, rng.uniform(-20, 20)).t(x, 0, z)
        bl.grad('#6f8f7a', '#e8f3fa', lo=0, hi=0.7)
        m = m + bl
    sway(a, m, 0.25, 3)
    return a


@asset
def leuchtpilze():
    a = Asset('RF_Leuchtpilze', 'Eislichtpilze', G, 'Gruppe blau leuchtender Pilze, 0,6 m', dur=8)
    m = M(); caps = M()
    for i, (x, z, h, r) in enumerate([(0, 0, 0.5, 0.2), (0.25, 0.15, 0.32, 0.14), (-0.2, 0.2, 0.25, 0.11), (0.1, -0.25, 0.4, 0.16), (-0.25, -0.12, 0.18, 0.08)]):
        m = m + cyl(r * 0.25, h, 5, r * 0.2, '#e8f1f8').t(x, 0, z)
        caps = caps + lathe([(r * 0.3, 0), (r, 0.02), (r * 0.8, r * 0.45), (0, r * 0.65)], 7, P['rune'], 'rune').t(x, h, z)
        caps = caps + ico(r * 0.12, 0, '#ffffff', 'rune').t(x + r * 0.4, h + r * 0.4, z)
    m = m + blob(0.45, 1, 0.25, 0.15, 3, P['schnee'], 'snow')
    a.add(m)
    a.part(caps, (0, 0, 0), pulse(0.03, 4), 'pulsieren')
    return a


@asset
def stumpf():
    a = Asset('RF_Stumpf', 'Baumstumpf', G, 'Verschneiter Baumstumpf mit Wurzeln, 1,2 m')
    m = cyl(0.55, 0.9, 8, 0.48, P['rinde']).jitter(0.04, 2)
    m = m + disc(0.47, 8, P['holz3'], 'solid', 0.9)
    for k in range(5):
        m = m + tube([(0, 0.35, 0), (0.55, 0.2, 0), (0.95, 0.0, 0)], 0.16, 5, P['rinde'], r_end=0.05).r(0, k * 72 + 10, 0)
    m = m + blob(0.55, 1, 0.35, 0.12, 4, P['schnee'], 'snow').t(0, 0.9, 0)
    m.vary(0.06, 3)
    a.add(m)
    return a


@asset
def baumstamm():
    a = Asset('RF_Baumstamm', 'Liegender Stamm', G, 'Umgestürzter, verschneiter Stamm, 5 m')
    m = cyl(0.42, 5.0, 8, 0.34, P['rinde']).r(0, 0, 90).t(2.5, 0.38, 0).jitter(0.04, 2)
    m = m + disc(0.42, 8, P['holz3'], 'solid').r(0, 0, 90).t(-2.5, 0.38, 0).s(-1, 1, 1)
    m = m + disc(0.34, 8, P['holz3'], 'solid').r(0, 0, -90).t(2.5, 0.38, 0)
    m = m + tube([(1.0, 0.6, 0), (1.3, 1.2, 0.3), (1.5, 1.6, 0.2)], 0.08, 4, P['rinde'], r_end=0.02)
    m.vary(0.06, 2)
    m.snow(0.6, P['schnee'], 'snow', 0.25)
    m = m + blob(0.5, 1, 0.3, 0.1, 5, P['schnee'], 'snow').s(4.6, 1, 0.9).t(0, 0.72, 0)
    a.add(m)
    return a


@asset
def fels_gross():
    a = Asset('RF_FelsGross', 'Verschneiter Fels', G, 'Großer Granitfels mit Schneekappe, 3,5 m')
    m = rock(1.8, 1, 0.7, 0.25, 301, P['fels']).vary(0.08, 2) + rock(0.9, 1, 0.8, 0.25, 302, P['fels2']).t(1.5, 0, 0.6)
    m.grad(P['fels2'], P['fels3'], lo=0, hi=2.4)
    m.snow(0.45, P['schnee'], 'snow', 0.35, 3)
    a.add(m)
    return a


@asset
def fels_klein():
    a = Asset('RF_FelsKlein', 'Kleiner Fels', G, 'Kleiner Fels mit Schnee, 1 m')
    m = rock(0.6, 1, 0.75, 0.25, 311, P['fels3']).vary(0.08, 2)
    m.snow(0.45, P['schnee'], 'snow', 0.35, 4)
    a.add(m)
    return a


@asset
def trittsteine():
    a = Asset('RF_Trittsteine', 'Trittsteine', G, 'Flache Trittsteine für Pfade, 2,4 m')
    m = M()
    for i, (x, z) in enumerate([(-0.9, -0.5), (0, 0.1), (0.9, -0.3), (0.3, 0.9)]):
        st = rock(0.42, 1, 0.25, 0.15, 320 + i, P['fels3']).t(x, 0, z)
        m = m + st
    m.snow(0.6, P['schnee2'], 'snow', 0.6, 3)
    a.add(m)
    return a


@asset
def eisschilf():
    a = Asset('RF_Eisschilf', 'Eisschilf', G, 'Gefrorenes Schilf am Seeufer, 1,6 m', dur=6)
    m = M()
    rng = np.random.default_rng(12)
    for k in range(11):
        h = rng.uniform(0.9, 1.6); x, z = rng.uniform(-0.35, 0.35, 2)
        st = cyl(0.018, h, 4, 0.01, '#8fa58c').t(x, 0, z).r(rng.uniform(-6, 6), 0, rng.uniform(-8, 8))
        m = m + st
        if k % 3 == 0: m = m + cyl(0.045, 0.22, 5, col=P['holz']).t(x, h * 0.78, z)
        m = m + lathe([(0.02, 0), (0, -0.12)], 4, P['eis2'], 'ice').t(x, h * 0.45, z)
    m = m + disc(0.6, 8, P['eis3'], 'ice', 0.02)
    sway(a, m, 0.04, 3)
    return a
