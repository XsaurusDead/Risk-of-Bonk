"""Gruppe 4: Lager und Expedition."""
from common import *
from asset import *
from reg import asset
G = 'Lager und Expedition'


def plank_box(w, h, d, col=None, seed=1):
    col = col or P['holz']
    m = box(w, h, d, col).vary(0.08, seed)
    for k in range(3):
        m = m + box(w + 0.02, 0.04, d + 0.02, P['holz2']).t(0, h * (0.15 + 0.35 * k), 0)
    return m


@asset
def zelt():
    a = Asset('RF_Zelt', 'Fellzelt', G, 'Expeditionszelt aus Fellen auf Stangen, 3,2 m. Eingangsplane weht', dur=6)
    R, H = 1.9, 2.9
    m = lathe([(R, 0), (R * 0.55, H * 0.55), (0.12, H)], 8, P['fell']).vary(0.08, 2).jitter(0.05, 3)
    m.grad(P['fell2'], P['fell'], lo=0, hi=H)
    for k in range(8):
        m = m + box(0.05, 0.05, 0.05, P['fell2'])  # Platzhalter für Nähte
        m = m + tube([(np.sin(k * 0.785) * R * 1.02, 0, np.cos(k * 0.785) * R * 1.02), (0, H + 0.5, 0)], 0.04, 4, P['holz2'], caps=False)
    m = m + extrude([(-0.55, 0), (0.55, 0), (0, 1.55)], 0.05, P['dunkel']).t(0, 0, R * 0.98).r(-10, 0, 0)
    m.snow(0.6, P['schnee'], 'snow', 0.3)
    m = m + blob(1.1, 1, 0.35, 0.15, 3, P['schnee'], 'snow').s(1.6, 1, 1.6)
    a.add(m)
    flap = extrude([(0, 0), (0.6, 0), (0.05, 1.6)], 0.03, P['fell2']).t(0.5, 0, 0).r(-10, 0, 0).t(0, 0, R * 1.0)
    a.part(flap, (0.5, 0, R), swing((0, 1, 0), 10, 3), 'wehen')
    return a


@asset
def lagerfeuer():
    a = Asset('RF_Lagerfeuer', 'Lagerfeuer', G, 'Heilendes Lagerfeuer mit Steinring, Flammen tanzen', dur=4)
    m = M()
    for k in range(9):
        m = m + rock(0.22, 0, 0.7, 0.3, k, P['fels'] if k % 2 else P['fels3']).t(np.sin(k * 0.698) * 0.75, 0, np.cos(k * 0.698) * 0.75)
    m.snow(0.6, P['schnee'], 'snow', 0.3)
    for k in range(5):
        m = m + cyl(0.07, 1.0, 5, col=P['holz']).t(0, -0.5, 0).r(72, k * 72, 0).t(0, 0.18, 0)
    m = m + disc(0.5, 8, '#3a2a24', 'solid', 0.02) + ico(0.3, 0, '#ff8a3c', 'warm').s(1, 0.35, 1).t(0, 0.08, 0)
    a.add(m)
    for i, (h, r, c, mat) in enumerate([(1.3, 0.38, P['flamme2'], 'warm'), (0.95, 0.26, P['flamme'], 'warm'), (0.6, 0.15, '#fff2c0', 'warm')]):
        fl = lathe([(r, 0), (r * 0.8, h * 0.35), (0, h)], 5, c, mat, phase=i * 0.3).t(0, 0.1, 0)
        a.part(fl, (0, 0.1, 0), combo(flicker(0.22, (5, 9, 14), i * 0.7, (0.85, 1.0, 0.85)), spin((0, 1, 0), 1 - 2 * (i % 2))), 'flackern')
    for i in range(3):
        sp = ico(0.04, 0, '#ffd27a', 'warm')
        a.part(sp.t(0.15 * (i - 1), 0.5, 0.1 * i), (0.15 * (i - 1), 0.5, 0.1 * i), lambda t, d, i=i: {'t': np.array([0.1 * np.sin(t * 3 + i), 1.4 * ((t / d * 2 + i / 3) % 1), 0]), 's': np.full(3, 1 - ((t / d * 2 + i / 3) % 1))}, 'funken')
    return a


@asset
def schlitten():
    a = Asset('RF_Schlitten', 'Lastschlitten', G, 'Beladener Schlitten mit Kufen, 2,8 m')
    m = M()
    for sz in (-0.55, 0.55):
        m = m + tube([(-1.3, 0.1, sz), (1.1, 0.05, sz), (1.45, 0.25, sz), (1.45, 0.55, sz), (1.3, 0.62, sz)], 0.04, 5, P['metall2'])
        for x in (-1.0, -0.2, 0.6):
            m = m + box(0.06, 0.4, 0.06, P['holz2']).t(x, 0.05, sz)
    m = m + box(2.5, 0.08, 1.3, P['holz']).t(-0.15, 0.45, 0).vary(0.08)
    for k in range(9): m = m + box(0.24, 0.02, 1.32, P['holz2']).t(-1.3 + k * 0.28, 0.53, 0)
    m = m + plank_box(0.8, 0.55, 0.7, seed=2).t(-0.75, 0.53, 0.2) + cyl(0.3, 0.9, 8, col=P['fell']).r(90, 0, 0).t(0.3, 0.83, -0.45).vary(0.08)
    m = m + tube([(0, 0.6, -0.65), (0.4, 1.1, 0), (0, 0.6, 0.65)], 0.02, 4, P['leder'])
    m.snow(0.7, P['schnee'], 'snow', 0.3)
    a.add(m)
    return a


@asset
def kiste():
    a = Asset('RF_Kiste', 'Vorratskiste', G, 'Verschneite Holzkiste mit Eisenbeschlägen, 1 m')
    m = plank_box(1.0, 0.8, 0.8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m = m + box(0.1, 0.82, 0.1, P['metall2']).t(sx * 0.48, 0, sz * 0.38)
    m = m + blob(0.5, 1, 0.3, 0.12, 4, P['schnee'], 'snow').s(1.0, 1, 0.8).t(0, 0.8, 0)
    a.add(m)
    return a


@asset
def fass():
    a = Asset('RF_Fass', 'Fass', G, 'Holzfass mit Schneehaube und Eiszapfen, 1,1 m')
    m = lathe([(0.38, 0), (0.46, 0.5), (0.38, 1.0)], 10, P['holz']).vary(0.08, 3)
    for y in (0.15, 0.85): m = m + lathe([(0.42, y - 0.04), (0.42, y + 0.04)], 10, P['metall2'], cap0=False, cap1=False).s(1.02)
    m = m + blob(0.4, 1, 0.35, 0.12, 5, P['schnee'], 'snow').t(0, 1.0, 0)
    m = m + icicles([-0.2, 0.15], 0.95, [0.2, 0.3], 0.03, 4).t(0, 0, 0.36)
    a.add(m)
    return a


@asset
def laterne():
    a = Asset('RF_Laterne', 'Weglaterne', G, 'Pfahl mit hängender Frostlaterne für den Hauptweg, 3 m. Laterne pendelt', dur=6)
    m = cyl(0.08, 3.0, 6, 0.06, P['holz2']) + box(0.8, 0.08, 0.08, P['holz2']).t(0.35, 2.85, 0) + box(0.08, 0.5, 0.06, P['holz2']).r(0, 0, -45).t(0.12, 2.45, 0)
    m = m + rock(0.3, 0, 0.6, 0.3, 4, P['fels3']) + blob(0.35, 1, 0.4, 0.12, 3, P['schnee'], 'snow').t(0.3, 2.93, 0).s(1, 1, 0.5)
    a.add(m)
    lan = cyl(0.01, 0.3, 4, col=P['metall2']).t(0, -0.3, 0)
    lan = lan + lathe([(0.04, -0.3), (0.15, -0.36), (0.16, -0.42), (0.13, -0.45)], 6, P['metall2'])
    lan = lan + lathe([(0.12, -0.45), (0.13, -0.75)], 6, P['frostflamme'], 'rune', cap0=False)
    for k in range(6): lan = lan + box(0.025, 0.32, 0.025, P['metall2']).t(0, -0.77, 0.13).r(0, k * 60, 0)
    lan = lan + lathe([(0.15, -0.75), (0.16, -0.82), (0.05, -0.85)], 6, P['metall2'])
    a.part(lan.t(0.68, 2.85, 0), (0.68, 2.85, 0), combo(swing((0, 0, 1), 6, 2), swing((1, 0, 0), 4, 3, 0.5)), 'pendeln')
    return a


@asset
def wegweiser():
    a = Asset('RF_Wegweiser', 'Wegweiser', G, 'Verschneiter Wegweiser mit drei Brettern, 2,4 m')
    m = cyl(0.08, 2.4, 6, col=P['holz2']).jitter(0.01, 2)
    for i, (y, ang) in enumerate([(2.0, 20), (1.65, 160), (1.3, 70)]):
        sign = extrude([(-0.1, -0.12), (0.7, -0.12), (0.85, 0), (0.7, 0.12), (-0.1, 0.12)], 0.05, P['holz3'] if i % 2 else P['holz']).t(0, y, 0.1).r(0, ang, 0)
        m = m + sign
    m = m + blob(0.15, 1, 0.6, 0.1, 3, P['schnee'], 'snow').t(0, 2.4, 0) + rock(0.25, 0, 0.6, 0.3, 5, P['fels3'])
    m.snow(0.7, P['schnee'], 'snow', 0.2)
    a.add(m)
    return a


@asset
def holzstapel():
    a = Asset('RF_Holzstapel', 'Holzstapel', G, 'Gestapeltes Feuerholz unter Schnee, 1,8 m')
    m = M()
    for row in range(4):
        for k in range(5 - row):
            lg = cyl(0.15, 1.5, 6, col=P['holz'] if (k + row) % 2 else P['holz3']).r(90, 0, 0).t(-0.6 + k * 0.31 + row * 0.155, 0.15 + row * 0.27, -0.75).vary(0.1, k + row)
            m = m + lg + disc(0.15, 6, P['holz3'], 'solid').r(90, 0, 0).t(-0.6 + k * 0.31 + row * 0.155, 0.15 + row * 0.27, 0.751)
    m = m + blob(0.6, 1, 0.3, 0.12, 4, P['schnee'], 'snow').s(1.2, 1, 1.4).t(0, 1.05, 0)
    a.add(m)
    return a


@asset
def kochtopf():
    a = Asset('RF_Kochtopf', 'Kochstelle', G, 'Dreibein mit dampfendem Kessel über Glut, 1,6 m', dur=6)
    m = M()
    for k in range(3):
        m = m + tube([(np.sin(k * 2.09) * 0.7, 0, np.cos(k * 2.09) * 0.7), (0, 1.6, 0)], 0.04, 4, P['holz2'])
    m = m + cyl(0.01, 0.5, 4, col=P['metall2']).t(0, 1.1, 0)
    pot = lathe([(0.15, 0.55), (0.32, 0.62), (0.36, 0.8), (0.3, 1.0), (0.33, 1.05)], 8, P['metall2'], cap1=False) + disc(0.3, 8, '#7a5634', 'solid', 0.98)
    m = m + pot + torus(0.33, 0.02, 10, 3, P['metall']).r(0, 0, 90).t(0, 1.08, 0).s(1, 0.4, 1)
    m = m + disc(0.45, 8, '#3a2a24', 'solid', 0.02) + ico(0.25, 0, '#ff8a3c', 'warm').s(1, 0.3, 1).t(0, 0.05, 0)
    for k in range(4): m = m + cyl(0.05, 0.6, 5, col=P['holz']).r(70, k * 90, 0).t(0, 0.08, 0)
    a.add(m)
    for i in range(3):
        puff = ico(0.12 + 0.03 * i, 1, '#eef6fb', 'snow')
        a.part(puff.t(0, 1.1, 0), (0, 1.1, 0), lambda t, d, i=i: {'t': np.array([0.08 * np.sin(t * 2 + i), 0.9 * ((t / d * 2 + i / 3) % 1), 0]), 's': np.full(3, 0.05 + 1.6 * np.sin(np.pi * ((t / d * 2 + i / 3) % 1)))}, 'dampf')
    return a


@asset
def schlafplatz():
    a = Asset('RF_Schlafplatz', 'Fellschlafplatz', G, 'Fellrollen und Decken am Lager, 2,2 m')
    m = box(2.0, 0.12, 1.0, P['fell']).jitter(0.03, 2).vary(0.08)
    m = m + cyl(0.25, 1.0, 8, col=P['fell2']).r(90, 0, 0).t(-0.7, 0.3, -0.5).vary(0.08) + cyl(0.2, 0.9, 8, col=P['rot']).r(0, 0, 90).t(0.9, 0.28, 0.2).vary(0.08)
    m = m + box(0.6, 0.2, 0.4, P['stoff2']).t(0.6, 0.12, -0.25).jitter(0.04, 3)
    m.snow(0.85, P['schnee2'], 'snow', 0.4)
    a.add(m)
    return a


@asset
def eisangel():
    a = Asset('RF_Eisangel', 'Eisloch mit Angel', G, 'Angelloch im Seeeis mit Rute und wippender Schnur, 2 m', dur=6)
    m = disc(1.0, 10, P['eis3'], 'ice', 0.02) + lathe([(0.45, 0), (0.42, 0.06), (0.38, 0.03)], 8, P['eis2'], 'ice', cap0=False) + disc(0.38, 8, '#2a5f86', 'rune', 0.01)
    m = m + box(0.3, 0.2, 0.3, P['holz']).t(0.7, 0, 0.4)  # Hocker
    m = m + plank_box(0.4, 0.3, 0.3, seed=4).t(-0.75, 0, 0.3)
    a.add(m)
    rod = cyl(0.025, 2.0, 5, 0.01, P['holz2']).r(0, 0, 65).t(0.75, 0.25, 0.4) + cyl(0.004, 1.0, 3, col='#e8e8e8').t(-1.07, -0.1, 0.4)
    a.part(rod, (0.75, 0.25, 0.4), swing((0, 0, 1), 3, 3), 'wippen')
    return a


@asset
def waffenstaender():
    a = Asset('RF_Waffenstaender', 'Speerständer', G, 'Ständer mit Speeren und Schild der Expedition, 2,2 m')
    m = box(1.6, 0.12, 0.5, P['holz2']) + box(1.6, 0.1, 0.1, P['holz']).t(0, 1.2, 0)
    for sx in (-1, 1): m = m + box(0.1, 1.3, 0.1, P['holz']).t(sx * 0.75, 0, 0)
    for k in range(4):
        sp = cyl(0.03, 2.1, 5, col=P['holz']).t(-0.55 + k * 0.36, 0.1, 0) + cone(0.06, 0.25, 4, P['metall']).t(-0.55 + k * 0.36, 2.2, 0)
        m = m + sp.r(0, 0, (k - 1.5) * 3)
    sh = lathe([(0.45, 0), (0.45, 0.06), (0.1, 0.1)], 10, P['rot']).r(80, 0, 0).t(0.35, 0.75, 0.25) + ico(0.08, 0, P['metall'], 'solid').t(0.35, 0.75, 0.33)
    m = m + sh
    m.snow(0.75, P['schnee'], 'snow', 0.2)
    a.add(m)
    return a


@asset
def mammutschaedel():
    a = Asset('RF_Mammutschaedel', 'Mammutschädel', G, 'Halb im Schnee steckender Mammutschädel mit Stoßzähnen, 3,5 m')
    sk = ico(0.8, 1, P['knochen']).s(1, 0.9, 1.2).jitter(0.06, 2).t(0, 0.6, 0)
    sk = sk + ico(0.45, 1, P['knochen2']).s(1, 0.9, 1.3).t(0, 0.35, 0.8)
    for sx in (-1, 1):
        sk = sk + tube(catmull_pts([(sx * 0.35, 0.35, 0.9), (sx * 0.6, 0.1, 1.7), (sx * 0.7, 0.4, 2.4), (sx * 0.45, 1.0, 2.6)]), 0.14, 6, P['knochen'], r_end=0.03)
        sk = sk + sphere(0.15, 6, 3, P['dunkel']).t(sx * 0.42, 0.85, 0.55)
    sk.vary(0.06, 3)
    sk = sk + blob(1.4, 1, 0.25, 0.15, 3, P['schnee'], 'snow').t(0, 0.05, 0) + blob(0.5, 1, 0.4, 0.1, 4, P['schnee'], 'snow').t(0, 1.3, -0.1)
    a.add(sk)
    return a


def catmull_pts(pts, k=4):
    from m_wald import catmull
    return catmull(pts, k)


@asset
def riesenrippen():
    a = Asset('RF_Riesenrippen', 'Riesenrippen', G, 'Brustkorb eines gefallenen Frostriesen, 9 m lang, begehbar')
    m = M()
    spine = [(x, 0.6 + 0.25 * np.sin(x * 0.6), 0) for x in np.linspace(-4.5, 4.5, 10)]
    m = m + tube(spine, 0.32, 6, P['knochen2'], r_end=0.2)
    for i in range(7):
        x = -3.0 + i * 1.0; s_ = 1 - abs(i - 3) * 0.1
        for sz in (-1, 1):
            rib = tube(catmull_pts([(x, 0.7, 0), (x + 0.1, 2.6 * s_, sz * 1.4 * s_), (x + 0.25, 3.3 * s_, sz * 2.6 * s_), (x + 0.3, 2.2 * s_, sz * 3.3 * s_), (x + 0.3, 0.2, sz * 3.2 * s_)]), 0.16, 5, P['knochen'], r_end=0.07)
            m = m + rib
    m.vary(0.06, 2)
    m.snow(0.65, P['schnee'], 'snow', 0.3)
    m = m + blob(1, 1, 0.2, 0.15, 5, P['schnee'], 'snow').s(5, 1, 2.6)
    m = m + icicles(np.linspace(-2.5, 2.5, 6), 3.0, [0.3, 0.5, 0.4, 0.6, 0.3, 0.45], 0.05, 4).t(0, 0, 2.0)
    a.add(m)
    return a


@asset
def riesenschaedel():
    a = Asset('RF_Riesenschaedel', 'Riesenschädel', G, 'Gehörnter Schädel des Frostriesen, 3,2 m. Augenhöhlen glimmen', dur=8)
    sk = ico(1.3, 1, P['knochen']).s(1, 1.05, 1.1).jitter(0.08, 3).t(0, 1.2, 0)
    jaw = box(1.7, 0.5, 1.4, P['knochen2']).t(0, 0.1, 0.6).jitter(0.08, 4)
    for k in range(6): jaw = jaw + cone(0.09, 0.35, 4, P['knochen']).t(-0.62 + k * 0.25, 0.55, 1.25)
    for sx in (-1, 1):
        sk = sk + tube(catmull_pts([(sx * 0.9, 1.9, 0), (sx * 1.8, 2.3, -0.2), (sx * 2.2, 3.1, -0.6), (sx * 1.9, 3.6, -0.4)]), 0.25, 6, P['knochen2'], r_end=0.04)
    sk = sk + sphere(0.28, 6, 3, P['dunkel']).t(-0.45, 1.45, 1.15) + sphere(0.28, 6, 3, P['dunkel']).t(0.45, 1.45, 1.15)
    sk = sk + cone(0.2, 0.3, 3, P['dunkel']).r(-70, 0, 0).t(0, 1.0, 1.35)
    m = sk + jaw
    m.vary(0.06, 2)
    m.snow(0.6, P['schnee'], 'snow', 0.3)
    m = m + blob(1.8, 1, 0.22, 0.15, 6, P['schnee'], 'snow')
    a.add(m)
    eyes = ico(0.12, 0, P['rune'], 'rune').t(-0.45, 1.45, 1.3) + ico(0.12, 0, P['rune'], 'rune').t(0.45, 1.45, 1.3)
    a.part(eyes, (0, 1.45, 1.3), pulse(0.25, 2), 'pulsieren')
    return a


@asset
def eisgrab():
    a = Asset('RF_Eisgrab', 'Eingefrorener Abenteurer', G, 'Eisblock mit eingefrorenem Krieger, 2,4 m')
    blk = box(1.4, 2.3, 1.0, P['eis'], 'ice').jitter(0.1, 3).vary(0.08, 2)
    blk.grad(P['eis3'], P['eis2'], lo=0, hi=2.3)
    body = lathe([(0.25, 0.2), (0.3, 0.9), (0.28, 1.4), (0.15, 1.5)], 6, P['dunkel']) + ico(0.17, 0, P['dunkel']).t(0, 1.65, 0)
    body = body + tube([(0.3, 1.35, 0), (0.55, 1.7, 0.1), (0.6, 2.0, 0.15)], 0.07, 4, P['dunkel']) + box(0.06, 0.9, 0.03, P['metall2']).t(0.62, 1.7, 0.15)
    a.add(body.t(0, 0, 0.62), blk.t(0, 0, 0))
    a.static.T[a.static.T == 'ice'] = 'ice'
    a.add(blob(0.9, 1, 0.3, 0.1, 4, P['schnee'], 'snow').s(1, 1, 0.8).t(0, 2.3, 0), blob(1.2, 1, 0.25, 0.15, 5, P['schnee'], 'snow'))
    return a


@asset
def steinmann():
    a = Asset('RF_Steinmann', 'Steinmann', G, 'Aufgeschichteter Wegstein mit Runenmarke, 1,7 m')
    m = M(); y = 0
    for i, r in enumerate([0.55, 0.45, 0.4, 0.3, 0.22]):
        st = rock(r, 0, 0.55, 0.2, 400 + i, P['fels3'] if i % 2 else P['fels']).t(0.05 * np.sin(i * 2), y, 0.05 * np.cos(i * 3))
        m = m + st; y += r * 0.55 * 1.1
    m = m + box(0.18, 0.18, 0.03, P['rune'], 'rune').t(0, 0.65, 0.42)
    m.snow(0.6, P['schnee'], 'snow', 0.3)
    a.add(m)
    return a


@asset
def zaun():
    a = Asset('RF_Zaun', 'Lagerzaun', G, 'Pfahlzaun mit Querlatten, 3 m Raster, verschneit')
    m = M()
    for x in (-1.5, 0, 1.5):
        m = m + cyl(0.09, 1.4, 6, col=P['holz2']).t(x, 0, 0) + cone(0.09, 0.2, 6, P['holz2']).t(x, 1.4, 0)
    for y in (0.45, 1.0):
        m = m + box(3.1, 0.1, 0.06, P['holz']).t(0, y, 0.08).r(0, 0, 1.5 if y < 0.5 else -1).vary(0.08, int(y * 10))
    m.snow(0.6, P['schnee'], 'snow', 0.2)
    m = m + icicles([-0.8, -0.3, 0.4, 0.9], 0.98, [0.15, 0.22, 0.12, 0.2], 0.025, 4).t(0, 0, 0.12)
    a.add(m)
    return a
