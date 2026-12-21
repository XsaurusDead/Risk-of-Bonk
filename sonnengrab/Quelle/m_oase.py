"""Gruppe 4: Oase und Lager."""
from common import *
from reg import asset
G = 'Oase und Lager'


def palm(h=7.0, lean=0.06, n=8, seed=1):
    pts = [(lean * h * (t ** 2) * 3, t * h, 0) for t in np.linspace(0, 1, 7)]
    trunk = tube(pts, 0.28, 6, P['stamm'], r_end=0.16).vary(0.08, seed)
    for k in range(7): trunk = trunk + lathe([(0.3 - k * 0.02, 0), (0.34 - k * 0.02, 0.12)], 6, P['holz']).t(*pts[k]).t(0, -0.05, 0)
    top = np.array(pts[-1]); crown = ico(0.3, 0, P['holz2']).t(*top)
    rng = np.random.default_rng(seed)
    for i in range(n):
        ang = i / n * 360 + rng.uniform(-10, 10); L = rng.uniform(2.4, 3.2)
        pts_r, pts_l = [], []
        for j in range(13):
            u = j / 12; w = 0.42 * np.sin(np.pi * min(1, u * 1.1 + 0.04)) * (1.0 if j % 2 else 0.55)
            pts_r.append((u * L, w)); pts_l.append((u * L, -w))
        poly = [(0, 0.04)] + pts_r[1:-1] + [(L, 0)] + pts_l[1:-1][::-1] + [(0, -0.04)]
        fr = extrude(poly, 0.03, P['palme3']).r(-90, 0, 0)
        fr.grad(P['palme3'], P['palme2'], axis=0, lo=0, hi=L)
        fr.fn(lambda V, L=L: V + np.stack([0 * V[:, 0], 0.7 * np.sin(V[:, 0] / L * np.pi * 0.8) - (V[:, 0] / L) ** 2 * 1.4, 0 * V[:, 0]], 1))
        fr.V[:, 1] += np.abs(fr.V[:, 2]) * 0.35
        crown = crown + fr.r(0, -ang, rng.uniform(-8, 8)).t(*top)
    dates = M()
    for k in range(5): dates = dates + ico(0.08, 0, P['rot2']).t(top[0] + 0.25 * np.cos(k), top[1] - 0.35, 0.25 * np.sin(k))
    return trunk, crown + dates


def sway_wave(a, m, k=0.002, cyc=2):
    a.wave(m, lambda V: np.stack([k * np.maximum(V[:, 1], 0) ** 2, 0 * V[:, 0], 0 * V[:, 0]], 1),
           lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.4 * k * np.maximum(V[:, 1], 0) ** 2], 1), cyc=cyc, kind='wind')


@asset
def palme_gross():
    a = Asset('SG_PalmeGross', 'Dattelpalme', G, 'Hohe Dattelpalme mit Datteln, 8 m; die Wedel wiegen sich')
    t, c = palm(8.0, 0.05, 9, 1)
    sway_wave(a, t + c, 0.0018, 2)
    return a


@asset
def palme_klein():
    a = Asset('SG_PalmeKlein', 'Junge Palme', G, 'Junge, gebogene Palme, 4,5 m')
    t, c = palm(4.5, 0.12, 7, 2)
    sway_wave(a, t + c, 0.004, 2)
    return a


@asset
def palmengruppe():
    a = Asset('SG_Palmengruppe', 'Palmenhain', G, 'Drei Palmen mit Büschen am Fuß, 7 m')
    m = M()
    for i, (x, z, h, l, s) in enumerate([(0, 0, 7.0, 0.04, 3), (1.6, 0.8, 5.5, 0.1, 4), (-1.2, 1.0, 4.2, -0.12, 5)]):
        t, c = palm(h, l, 7, s); m = m + (t + c).r(0, i * 70, 0).t(x, 0, z)
    for i in range(4): m = m + ico(0.5, 1, P['palme']).s(1, 0.6, 1).jitter(0.06, i).t(np.cos(i * 1.6) * 1.2, 0.2, np.sin(i * 1.6) * 1.2)
    sway_wave(a, m, 0.0025, 2)
    return a


@asset
def oase():
    a = Asset('SG_Oase', 'Oasenteich', G, 'Unterirdischer Oasenteich mit Steinrand, 6 m; das Wasser schimmert, Lotusblüten treiben')
    rim = M()
    for k in range(14):
        ang = k / 14 * 2 * np.pi
        rim = rim + rock(0.45, 0, 0.6, 0.3, 500 + k, P['stein2'] if k % 2 else P['stein3']).t(np.cos(ang) * 3.0, 0, np.sin(ang) * 2.4)
    water = disc(2.9, 16, P['wasser'], 'water', 0.12).s(1, 1, 0.8) + disc(3.0, 16, '#1f6a7a', 'solid', 0.02).s(1, 1, 0.8)
    a.add(rim, water)
    a.part(box(0.8, 0.01, 0.2, '#bff4ff', 'water').t(-0.4, 0.14, 0.3), (-0.4, 0.14, 0.3), shimmer(1.2))
    for i in range(4):
        x, z = np.cos(i * 1.6) * 1.6, np.sin(i * 1.6) * 1.1
        pad = disc(0.3, 8, P['palme'], 'solid', 0.14).t(x, 0, z) + lathe([(0.02, 0), (0.12, 0.05), (0, 0.12)], 6, '#f3c6d8').t(x, 0.15, z)
        a.part(pad, (x, 0.14, z), Motion('starr', bob=0.015, bob_c=3, osc=10, osc_c=1, axis=(0, 1, 0), ph=i / 4))
    return a


@asset
def papyrus():
    a = Asset('SG_Papyrus', 'Papyrusstauden', G, 'Papyrus mit Doldenköpfen am Wasser, 2,2 m')
    m = M(); rng = np.random.default_rng(8)
    for k in range(9):
        h = rng.uniform(1.4, 2.2); x, z = rng.uniform(-0.4, 0.4, 2)
        st = cyl(0.025, h, 4, 0.015, P['palme']).r(rng.uniform(-8, 8), 0, rng.uniform(-8, 8)).t(x, 0, z)
        top = st.V[np.argmax(st.V[:, 1])]
        um = lathe([(0.0, 0), (0.1, 0.12), (0.09, 0.15), (0.0, 0.11)], 7, P['palme2']).jitter(0.01, k)
        m = m + st + um.t(*top)
    sway_wave(a, m, 0.05, 3)
    return a


@asset
def wuestenbusch():
    a = Asset('SG_Wuestenbusch', 'Dornbusch', G, 'Trockener Dornbusch mit kleinen Blüten, 1,2 m')
    m = M(); rng = np.random.default_rng(9)
    for k in range(9):
        ang = k * 40; L = rng.uniform(0.6, 1.0)
        m = m + tube([(0, 0, 0), (0.2 * L, 0.5 * L, 0), (0.55 * L, 0.9 * L, 0.1)], 0.03, 4, P['holz2'], r_end=0.008).r(0, ang, 0)
        for j in range(3): m = m + ico(0.05, 0, P['palme3'] if j % 2 else '#d07aa0').t(0.3 * L + j * 0.1, 0.6 * L + j * 0.12, 0.05).r(0, ang, 0)
    m = m + sand_heap(0.5, 0.12, 2)
    sway_wave(a, m, 0.05, 2)
    return a


@asset
def lotus():
    a = Asset('SG_Lotus', 'Lotusbecken', G, 'Steinbecken mit blauem Lotus, 1,6 m; die Blüten öffnen und schließen sich')
    m = lathe([(0.8, 0), (0.85, 0.3), (0.8, 0.45), (0.7, 0.45), (0.7, 0.2)], 10, P['kalk'], cap1=False) + disc(0.7, 10, P['wasser'], 'water', 0.35)
    m = m + glyph_band(1.2, 0.18, 4, 520, P['lapis']).t(0, 0.2, 0.83)
    a.add(m)
    for i in range(3):
        x, z = np.cos(i * 2.1) * 0.35, np.sin(i * 2.1) * 0.35
        fl = M()
        for k in range(6): fl = fl + extrude([(0, 0), (0.05, 0.1), (0, 0.18), (-0.05, 0.1)], 0.01, P['lapis'] if k % 2 else '#7aa0ff').r(-35, 0, 0).r(0, k * 60, 0)
        fl = fl + ico(0.03, 0, P['gold'], 'gold')
        a.part(fl.t(x, 0.38, z), (x, 0.38, z), pulse(0.15, 2, sy=0.6, ph=i / 3))
    return a


@asset
def zelt():
    a = Asset('SG_Zelt', 'Nomadenzelt', G, 'Langes Nomadenzelt aus gestreiften Tüchern, 4 m; die Eingangsplane weht')
    W, D, H = 4.0, 3.0, 2.2
    cloth = M()
    for sx in (-1, 1):
        pan = plane(W, 1.9, 6, 3, P['leinen']).r(90, 0, 0).r(0, 0, 0)
        pan.V[:, 2] = 0; pan.V[:, 1] += 0.95
        pan = pan.r(-sx * 52, 0, 0).t(0, 0, 0)
        pan.V[:, 2] *= sx * -1 if False else 1
        cloth = cloth + pan.r(0, 90 if sx > 0 else -90, 0)
    tent = lathe([(2.0, 0), (1.9, 0.9), (0.3, H)], 4, P['leinen'], phase=0.5, cap0=False).s(1.1, 1, 0.8).vary(0.05, 2)
    stripes = M()
    for k in range(4): stripes = stripes + lathe([(2.0 - k * 0.42, k * 0.48), (1.95 - k * 0.42, k * 0.48 + 0.12)], 4, P['rot'] if k % 2 else P['lapis'], phase=0.5, cap0=False, cap1=False).s(1.11, 1, 0.81)
    poles = cyl(0.05, H + 0.3, 5, col=P['holz2']) + tube([(0, H, 0), (2.4, 0, 1.6)], 0.015, 3, P['leinen2']) + tube([(0, H, 0), (-2.4, 0, -1.6)], 0.015, 3, P['leinen2'])
    rug = box(1.6, 0.03, 1.0, P['rot']).t(0, 0, 2.1) + box(1.4, 0.035, 0.8, P['gold'], 'gold').t(0, 0, 2.1)
    a.add(tent + stripes + poles + rug + box(1.0, 1.4, 0.05, P['schwarz']).t(0, 0, 1.18))
    flap = extrude([(0, 0), (0.7, 0), (0.1, 1.4)], 0.03, P['leinen2']).t(0, 0, 1.2)
    a.part(flap, (0, 0, 1.2), swing(12, 3, axis=(0, 1, 0)))
    return a


@asset
def lagerfeuer():
    a = Asset('SG_Lagerfeuer', 'Lagerfeuer', G, 'Lagerfeuer im Steinring mit Teekanne auf Gestell, 1,6 m; Flammen und Funken')
    m = M()
    for k in range(9): m = m + rock(0.2, 0, 0.7, 0.3, k + 20, P['stein3'] if k % 2 else P['fels3']).t(np.sin(k * 0.698) * 0.7, 0, np.cos(k * 0.698) * 0.7)
    for k in range(4): m = m + cyl(0.06, 0.9, 5, col=P['holz']).t(0, -0.45, 0).r(70, k * 90, 0).t(0, 0.15, 0)
    m = m + disc(0.45, 8, '#3a2a24', 'solid', 0.02) + ico(0.28, 0, P['glut'], 'warm').s(1, 0.3, 1).t(0, 0.06, 0)
    for sx in (-1, 1): m = m + cyl(0.03, 1.0, 4, col=P['gold2'], mat='gold').t(sx * 0.6, 0, 0)
    m = m + cyl(0.02, 1.2, 4, col=P['gold2'], mat='gold').r(0, 0, 90).t(0.6, 1.0, 0) + lathe([(0.1, 0), (0.14, 0.08), (0.12, 0.2), (0.05, 0.24)], 7, P['gold2'], 'gold').t(0, 0.65, 0)
    a.add(m)
    for i, (h, r, c) in enumerate([(1.0, 0.3, P['flamme2']), (0.7, 0.2, P['flamme'])]):
        a.part(lathe([(r, 0), (r * 0.8, h * 0.35), (0, h)], 5, c, 'warm', phase=i * 0.3).t(0, 0.08, 0), (0, 0.08, 0), flame(0.22, 24, ph=i * 0.4))
    a.part(ico(0.05, 1, '#e8e0d0', 'sand').t(0.05, 0.9, 0), (0.05, 0.9, 0), steam(0.7, 4, 1.8))
    a.part(ico(0.035, 0, P['glut'], 'warm').t(0, 0.6, 0.1), (0, 0.6, 0.1), sparks(1.4, 8))
    return a


@asset
def amphoren():
    a = Asset('SG_Amphoren', 'Amphoren', G, 'Gruppe aus Tonamphoren und Krügen, 1,3 m; eine umgekippte Amphore schaukelt')
    m = M()
    for i, (x, z, h, c) in enumerate([(0, 0, 1.2, P['rot']), (0.5, 0.2, 0.9, P['sand3']), (-0.45, 0.25, 0.8, P['rot2']), (0.2, -0.45, 0.6, P['kalk2'])]):
        amp = lathe([(0.0, 0), (0.12, 0.05), (0.28 * h, 0.35 * h), (0.25 * h, 0.7 * h), (0.09, 0.85 * h), (0.1, h)], 8, c, cap1=False).vary(0.05, i)
        amp = amp + lathe([(0.25 * h + 0.005, 0.45 * h), (0.25 * h + 0.005, 0.5 * h)], 8, P['basalt'], cap0=False, cap1=False)
        m = m + amp.t(x, 0, z)
    a.add(m + sand_heap(1.0, 0.15, 3))
    tip = lathe([(0.0, 0), (0.1, 0.05), (0.22, 0.3), (0.2, 0.55), (0.08, 0.7), (0.09, 0.8)], 8, P['rot'], cap1=False).r(0, 0, 85).t(0.9, 0.22, -0.3)
    a.part(tip, (0.5, 0.05, -0.3), swing(6, 3, axis=(1, 0, 0)))
    return a


@asset
def teppich():
    a = Asset('SG_Teppich', 'Rastplatz', G, 'Teppich mit Kissen, niedrigem Tisch und dampfender Teekanne, 2,6 m')
    m = box(2.4, 0.03, 1.6, P['rot']) + box(2.2, 0.035, 1.4, P['lapis']) + box(1.6, 0.04, 0.9, P['rot2'])
    for k in range(6): m = m + box(0.25, 0.045, 0.25, P['gold'], 'gold').t(-0.8 + k * 0.32, 0, 0)
    for i, (x, z, c) in enumerate([(-0.9, 0.5, P['tuerkis']), (0.9, 0.5, P['gold']), (-0.9, -0.5, P['rot']), (0.9, -0.5, P['lapis'])]):
        m = m + ico(0.25, 1, c, 'gold' if c == P['gold'] else 'solid').s(1.2, 0.45, 1.2).t(x, 0.12, z)
    m = m + lathe([(0.45, 0), (0.45, 0.3), (0.5, 0.32)], 10, P['gold2'], 'gold').t(0, 0, 0)
    m = m + lathe([(0.0, 0), (0.1, 0.02), (0.12, 0.12), (0.06, 0.2), (0.03, 0.24)], 7, P['gold'], 'gold').t(0.1, 0.32, 0) + cone(0.02, 0.12, 4, P['gold'], 'gold').r(0, 0, -60).t(0.2, 0.42, 0)
    for k in range(3): m = m + lathe([(0.03, 0), (0.04, 0.06)], 6, P['tuerkis'], cap1=False).t(-0.2 + k * 0.1, 0.32, 0.2)
    a.add(m)
    a.part(ico(0.04, 1, '#eee6d8', 'sand').t(0.28, 0.5, 0), (0.28, 0.5, 0), steam(0.6, 4, 1.8))
    return a


@asset
def kisten():
    a = Asset('SG_Kisten', 'Kisten und Säcke', G, 'Gestapelte Holzkisten und Getreidesäcke, 1,8 m; ein Tuch weht über der Ladung')
    m = box(1.0, 0.8, 0.8, P['holz']).vary(0.08, 2) + box(0.8, 0.6, 0.7, P['holz2']).t(0.95, 0, 0.1) + box(0.7, 0.55, 0.6, P['holz']).t(0.2, 0.8, 0).vary(0.08, 3)
    for k in range(3): m = m + box(1.02, 0.05, 0.82, P['holz2']).t(0, 0.1 + k * 0.3, 0)
    for i, (x, z) in enumerate([(-0.9, 0.2), (-0.75, -0.4), (-1.3, -0.1)]):
        m = m + ico(0.3, 1, P['leinen2']).s(1, 1.2, 1).jitter(0.03, i).t(x, 0.3, z) + cyl(0.06, 0.1, 5, col=P['leinen']).t(x, 0.62, z)
    a.add(m)
    cloth = plane(0.9, 0.7, 3, 3, P['tuerkis']).t(0.2, 1.38, 0)
    cloth.V[:, 1] -= (np.abs(cloth.V[:, 0] - 0.2) > 0.3) * 0.2
    a.wave(cloth, lambda V: np.stack([0 * V[:, 0], 0.05 * np.abs(V[:, 0] - 0.2) * np.sin(V[:, 2] * 6), 0 * V[:, 0]], 1),
           lambda V: np.stack([0 * V[:, 0], 0.05 * np.abs(V[:, 0] - 0.2) * np.cos(V[:, 2] * 6), 0 * V[:, 0]], 1), cyc=4, kind='fahne')
    return a


@asset
def brunnen():
    a = Asset('SG_Brunnen', 'Ziehbrunnen', G, 'Steinbrunnen mit Holzgestell und Eimer, 2,6 m; der Eimer pendelt am Seil')
    m = lathe([(0.9, 0), (0.95, 0.8), (0.85, 0.9), (0.7, 0.9)], 10, P['stein2'], cap1=False).vary(0.05, 2) + disc(0.7, 10, P['wasser'], 'water', 0.6)
    for sx in (-1, 1): m = m + box(0.15, 2.3, 0.15, P['holz2']).t(sx * 0.85, 0.5, 0)
    m = m + cyl(0.07, 1.9, 6, col=P['holz']).r(0, 0, 90).t(0.95, 2.4, 0) + glyph_band(1.4, 0.25, 4, 530, P['lapis']).t(0, 0.45, 0.92)
    a.add(m)
    bucket = cyl(0.008, 1.0, 3, col=P['leinen2']).t(0, -1.0, 0) + lathe([(0.12, -1.3), (0.15, -1.05)], 7, P['holz'], cap1=False)
    a.part(bucket.t(0, 2.35, 0), (0, 2.35, 0), swing(6, 2, axis=(1, 0, 0)))
    return a


@asset
def handkarren():
    a = Asset('SG_Handkarren', 'Handkarren', G, 'Zweirädriger Karren mit Säcken und Krügen, 2,4 m; ein Rad dreht sich langsam im Sand')
    m = box(1.4, 0.1, 1.0, P['holz']).t(0, 0.55, 0) + box(1.4, 0.35, 0.06, P['holz2']).t(0, 0.65, 0.5) + box(1.4, 0.35, 0.06, P['holz2']).t(0, 0.65, -0.5)
    m = m + tube([(0.7, 0.6, 0.35), (1.6, 0.4, 0.35)], 0.04, 4, P['holz2']) + tube([(0.7, 0.6, -0.35), (1.6, 0.4, -0.35)], 0.04, 4, P['holz2'])
    for i in range(3): m = m + ico(0.25, 1, P['leinen2']).s(1.1, 0.8, 1).t(-0.4 + i * 0.35, 0.85, 0.1 * (i % 2))
    m = m + lathe([(0.05, 0), (0.12, 0.15), (0.06, 0.35)], 7, P['rot']).t(0.45, 0.6, -0.25)
    wl = torus(0.5, 0.05, 12, 3, P['holz2']).r(90, 0, 0) + cyl(0.06, 0.12, 6, col=P['holz']).r(90, 0, 0).t(0, 0, -0.06)
    for k in range(6): wl = wl + box(0.04, 0.95, 0.04, P['holz'], center_y=True).r(0, 0, k * 30)
    a.add(m, wl.copy().t(0, 0.5, -0.58))
    a.part(wl.t(0, 0.5, 0.58), (0, 0.5, 0.58), spin(1, axis=(0, 0, 1)))
    return a


@asset
def marktstand():
    a = Asset('SG_Marktstand', 'Händlerstand', G, 'Händlerstand mit Stoffdach, Krügen und Gewürzschalen, 2,8 m; das Sonnendach weht')
    m = box(2.0, 0.9, 0.9, P['holz']).vary(0.08, 2) + box(2.1, 0.06, 1.0, P['holz2']).t(0, 0.9, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): m = m + cyl(0.05, 2.4, 5, col=P['holz2']).t(sx * 1.0, 0, sz * 0.5)
    for i, c in enumerate([P['rot'], P['gold'], P['palme2'], P['sand3'], P['rot2']]):
        m = m + lathe([(0.0, 0), (0.15, 0.03), (0.16, 0.08)], 7, P['holz2'], cap1=False).t(-0.7 + i * 0.35, 0.96, 0.1) + ico(0.12, 0, c, 'gold' if c == P['gold'] else 'solid').s(1, 0.5, 1).t(-0.7 + i * 0.35, 1.02, 0.1)
    for i in range(3): m = m + lathe([(0.05, 0), (0.1, 0.12), (0.05, 0.28)], 7, P['rot'] if i % 2 else P['tuerkis']).t(-0.5 + i * 0.5, 0.96, -0.25)
    a.add(m)
    roof = plane(2.3, 1.3, 6, 3, P['lapis']).t(0, 2.4, 0)
    for k in range(3): roof = roof + plane(2.3, 0.12, 6, 1, P['gold'], 'gold').t(0, 2.41, -0.5 + k * 0.5)
    a.wave(roof, lambda V: np.stack([0 * V[:, 0], 0.08 * np.sin(V[:, 0] * 2.5) * (0.6 + V[:, 2]), 0 * V[:, 0]], 1),
           lambda V: np.stack([0 * V[:, 0], 0.08 * np.cos(V[:, 0] * 2.5) * (0.6 + V[:, 2]), 0 * V[:, 0]], 1), cyc=3, kind='fahne')
    return a


@asset
def laterne():
    a = Asset('SG_Laterne', 'Messinglaterne', G, 'Pfahl mit durchbrochener Messinglaterne, 2,8 m; die Laterne pendelt, das Licht flackert')
    m = cyl(0.07, 2.8, 6, 0.05, P['holz2']) + box(0.7, 0.07, 0.07, P['holz2']).t(0.3, 2.7, 0) + rock(0.3, 0, 0.6, 0.3, 4, P['stein3'])
    a.add(m)
    lan = cyl(0.008, 0.25, 3, col=P['gold2'], mat='gold').t(0, -0.25, 0)
    lan = lan + lathe([(0.0, -0.25), (0.06, -0.28), (0.14, -0.38), (0.14, -0.62), (0.1, -0.68), (0.03, -0.72)], 8, P['gold2'], 'gold')
    for k in range(8): lan = lan + box(0.05, 0.05, 0.02, P['flamme'], 'warm').t(0, -0.5, 0.14).r(0, k * 45, 0)
    a.part(lan.t(0.6, 2.7, 0), (0.6, 2.7, 0), swing(7, 2, axis=(0, 0, 1)))
    return a


