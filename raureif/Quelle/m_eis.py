"""Gruppe 2: Eis und Gletscher."""
from common import *
from asset import *
from reg import asset
G = 'Eis und Gletscher'


def ice_rock(r, seed, sq=0.8, col=None, sub=1, a=0.25):
    m = rock(r, sub, sq, a, seed, col or P['eis3'], 'ice')
    m.grad(P['eistief'], col or P['eis'], lo=0, hi=r * sq * 1.6).vary(0.08, seed)
    return m


def cluster(n, seed, rmin, rmax, hmin, hmax, spread, col=P['eis2'], mat='ice', tilt=25, sides=6):
    rng = np.random.default_rng(seed); out = M()
    for i in range(n):
        r = rng.uniform(rmin, rmax); h = rng.uniform(hmin, hmax)
        a = rng.uniform(0, 360); d = rng.uniform(0, spread) if i else 0
        tz = rng.uniform(-tilt, tilt) if i else rng.uniform(-5, 5); tx = rng.uniform(-tilt, tilt) if i else 0
        c = crystal(r, h, sides, 0.3, 0.1, col, mat, phase=rng.uniform(0, 1)).r(tx, rng.uniform(0, 60), tz)
        out = out + c.t(np.sin(np.radians(a)) * d, 0, np.cos(np.radians(a)) * d)
    return out


@asset
def eisnadel():
    a = Asset('RF_Eisnadel', 'Eisnadel', G, 'Hohe, leicht geneigte Eisspitze aus dem Gletscher, 9 m')
    m = lathe([(1.3, 0), (1.15, 2.0), (0.8, 5.0), (0.35, 7.6), (0, 9.2)], 6).grad(P['eistief'], P['eis2'], lo=0, hi=9).vary(0.08, 1).jitter(0.12, 2).m('ice')
    m.bend(0.012, 1, 0)
    for k in range(3):
        m = m + crystal(0.35, 2.4 - k * 0.5, 6, 0.35, 0.1, P['eis2'], 'ice').r(0, 0, 25 + k * 15).r(0, k * 120, 0).t(np.sin(k * 2.1) * 0.9, 0, np.cos(k * 2.1) * 0.9)
    m = m + blob(1.6, 1, 0.3, 0.15, 3, P['schnee'], 'snow')
    snow_on(m, 0.75, 0.3)
    a.add(m)
    return a


@asset
def eisnadeln():
    a = Asset('RF_Eisnadeln', 'Nadelgruppe', G, 'Gruppe aus fünf Eisnadeln, 6 m')
    m = M()
    rng = np.random.default_rng(4)
    for i in range(5):
        h = rng.uniform(2.5, 6.0); r = h * 0.14
        sp = lathe([(r, 0), (r * 0.85, h * 0.3), (r * 0.4, h * 0.8), (0, h)], 5, P['eis'], 'ice').jitter(0.06, i).bend(rng.uniform(-0.02, 0.02), 1, 0)
        sp.grad(P['eis3'], P['eis2'], lo=0, hi=h).vary(0.08, i)
        ang = i * 72 + rng.uniform(-20, 20); d = 0 if i == 0 else rng.uniform(0.9, 1.6)
        m = m + sp.r(rng.uniform(-8, 8), 0, rng.uniform(-10, 10)).t(np.sin(np.radians(ang)) * d, 0, np.cos(np.radians(ang)) * d)
    m = m + blob(1.8, 1, 0.25, 0.15, 5, P['schnee'], 'snow')
    a.add(m)
    return a


@asset
def gletscherfels():
    a = Asset('RF_Gletscherfels', 'Gletscherblock', G, 'Großer Gletscherblock mit Schneedecke, 5 × 3,4 m')
    m = ice_rock(2.4, 3, 0.65).s(1.15, 1, 0.9)
    m = m + ice_rock(1.4, 4, 0.8).t(1.8, 0, 0.9)
    m = m + rock(1.2, 1, 0.6, 0.25, 6, P['fels'], 'solid').t(-1.9, 0, -0.6).vary(0.08, 2)
    snow_on(m, 0.55, 0.35)
    m = m + cluster(4, 7, 0.12, 0.22, 0.6, 1.3, 0.5).t(-0.6, 2.4, 0.5)
    a.add(m)
    return a


@asset
def eisfels():
    a = Asset('RF_Eisfels', 'Eisfels', G, 'Mittelgroßer Eisfels, 2,2 m')
    m = ice_rock(1.2, 11, 0.85) + ice_rock(0.6, 12, 0.9).t(0.9, 0, 0.5)
    snow_on(m, 0.6, 0.35)
    a.add(m)
    return a


@asset
def eisbrocken():
    a = Asset('RF_Eisbrocken', 'Eisbrocken', G, 'Kleine Eisbrocken als Streugut, 1,3 m Fläche')
    m = M()
    for i, (x, z, r) in enumerate([(0, 0, 0.45), (0.6, 0.3, 0.28), (-0.4, 0.45, 0.22), (0.2, -0.5, 0.25)]):
        m = m + ice_rock(r, 20 + i, 0.8, sub=0).t(x, 0, z)
    snow_on(m, 0.65, 0.3)
    a.add(m)
    return a


@asset
def kristallgross():
    a = Asset('RF_KristallGross', 'Großer Kristallstock', G, 'Leuchtender Kristallstock, 3,8 m. Der Kern pulsiert', dur=8)
    m = cluster(7, 31, 0.25, 0.45, 1.6, 3.2, 0.9, P['eis2'], 'ice', 30)
    m = m + rock(1.0, 1, 0.45, 0.25, 33, P['fels2'], 'solid').vary(0.1, 1)
    snow_on(m, 0.85, 0.2)
    a.add(m)
    core = crystal(0.32, 3.6, 6, 0.3, 0.1, P['rune'], 'rune')
    a.part(core, (0, 0, 0), pulse(0.04, 4, base=1.0), 'pulsieren')
    return a


@asset
def kristallmittel():
    a = Asset('RF_KristallMittel', 'Kristallgruppe', G, 'Kristallgruppe 1,8 m, Leuchtkristall in der Mitte', dur=8)
    m = cluster(5, 41, 0.14, 0.25, 0.8, 1.5, 0.45, P['eis2'], 'ice', 32)
    m = m + rock(0.55, 1, 0.45, 0.25, 43, P['fels2'], 'solid')
    snow_on(m, 0.85, 0.2)
    a.add(m)
    a.part(crystal(0.18, 1.8, 6, 0.3, 0.1, P['rune'], 'rune'), (0, 0, 0), pulse(0.05, 4, 1.0), 'pulsieren')
    return a


@asset
def kristallklein():
    a = Asset('RF_KristallKlein', 'Kristallsplitter', G, 'Kleine Leuchtkristalle am Boden, 0,8 m')
    m = cluster(5, 51, 0.06, 0.12, 0.3, 0.8, 0.3, P['rune'], 'rune', 35) + rock(0.3, 0, 0.5, 0.25, 53, P['fels2'], 'solid')
    a.add(m)
    return a


@asset
def eiszapfen():
    a = Asset('RF_Eiszapfen', 'Eiszapfen', G, 'Großer hängender Eiszapfen, 3 m. Ursprung oben (Decke)', dur=6)
    m = lathe([(0.45, 0), (0.38, -0.6), (0.22, -1.8), (0, -3.0)], 6, P['eis2'], 'ice').jitter(0.04, 3).grad(P['eis3'], P['eis2'], lo=-3, hi=0)
    m = m + lathe([(0.2, 0), (0.12, -0.6), (0, -1.3)], 5, P['eis2'], 'ice').t(0.4, 0, 0.1) + lathe([(0.15, 0), (0.1, -0.4), (0, -0.9)], 5, P['eis2'], 'ice').t(-0.35, 0, -0.15)
    m = m + blob(0.6, 1, 0.3, 0.1, 3, P['schnee'], 'snow').t(0, 0.05, 0)
    a.add(m)
    drop = ico(0.05, 0, P['eis2'], 'ice').t(0, -3.08, 0)
    a.part(drop, (0, -3.0, 0), lambda t, d: {'t': np.array([0, -1.2 * ((t / d * 3) % 1) ** 2, 0]), 's': np.full(3, 1 - ((t / d * 3) % 1) ** 4)}, 'tropfen')
    return a


@asset
def zapfenreihe():
    a = Asset('RF_Zapfenreihe', 'Zapfenreihe', G, 'Reihe hängender Eiszapfen für Dachkanten und Höhlendecken, 3 m lang')
    lens = [0.6, 1.1, 0.4, 0.8, 1.4, 0.5, 0.9, 0.3, 0.7, 1.2, 0.45]
    m = icicles(np.linspace(-1.4, 1.4, len(lens)), 0, lens, 0.09, 5)
    m = m + box(3.1, 0.18, 0.3, P['schnee'], 'snow').t(0, -0.06, 0).jitter(0.03, 2)
    a.add(m)
    return a


@asset
def tropfeis():
    a = Asset('RF_Tropfeis', 'Eisstalagmit', G, 'Eis-Stalagmiten vom Höhlenboden, 2,6 m')
    m = M()
    for i, (x, z, h, r) in enumerate([(0, 0, 2.6, 0.38), (0.6, 0.3, 1.4, 0.22), (-0.45, 0.4, 1.0, 0.18), (0.2, -0.5, 0.7, 0.14)]):
        m = m + lathe([(r, 0), (r * 0.8, h * 0.3), (r * 0.35, h * 0.75), (0, h)], 6, P['eis'], 'ice').jitter(0.03, i).grad(P['eis3'], P['eis2'], lo=0, hi=h).t(x, 0, z)
    m = m + blob(0.9, 1, 0.2, 0.15, 3, P['eis3'], 'ice')
    a.add(m)
    return a


@asset
def eisscholle():
    a = Asset('RF_Eisscholle', 'Eisscholle', G, 'Treibende Eisscholle für den See, 3,4 m. Schaukelt sanft', dur=8)
    poly = [(np.cos(t) * (1.7 + 0.3 * np.sin(t * 3)), np.sin(t) * (1.4 + 0.25 * np.cos(t * 2))) for t in np.linspace(0, 2 * np.pi, 11)[:-1]]
    m = extrude(poly, 0.45, P['eis3'], 'ice').r(90, 0, 0).t(0, 0.2, 0).jitter(0.05, 3)
    m.grad(P['eistief'], P['eis2'], lo=-0.25, hi=0.2)
    m = m + blob(1.2, 1, 0.18, 0.15, 4, P['schnee'], 'snow').s(1.1, 1, 0.9).t(0.2, 0.18, 0.1)
    m = m + cluster(2, 7, 0.1, 0.16, 0.4, 0.7, 0.3).t(-0.8, 0.2, -0.3)
    a.part(m, (0, 0, 0), combo(swing((1, 0, 0), 2.5, 1), swing((0, 0, 1), 2, 2, 1.0), bob(0.05, 2)), 'schaukeln')
    return a


@asset
def duenneis():
    a = Asset('RF_Duenneis', 'Dünnes Eis', G, 'Rissige Eisplatte, 4 m. Für Stellen, an denen das Eis bricht')
    m = M()
    rng = np.random.default_rng(9)
    cx = [(np.cos(t) * r, np.sin(t) * r) for t, r in zip(np.linspace(0, 2 * np.pi, 8)[:-1], rng.uniform(1.6, 2.0, 7))]
    for i in range(7):
        p0 = cx[i]; p1 = cx[(i + 1) % 7]
        shard = extrude([(0, 0), p0, p1], 0.08, P['eis'] if i % 2 else P['eis3'], 'ice').r(90, 0, 0)
        m = m + shard.s(0.96).t(rng.uniform(-0.04, 0.04), rng.uniform(-0.03, 0.02), rng.uniform(-0.04, 0.04))
    m = m + disc(1.95, 14, P['eistief'], 'rune', -0.05)
    a.add(m)
    return a


@asset
def schneewehe():
    a = Asset('RF_Schneewehe', 'Schneewehe', G, 'Langgezogene Schneewehe, 5 m')
    m = blob(1.0, 2, 0.35, 0.12, 5, P['schnee'], 'snow').s(2.6, 1.3, 1.1)
    m.V[:, 1] = np.maximum(m.V[:, 1], 0); m.V[:, 2] += np.maximum(m.V[:, 1], 0) * 0.6
    m.grad(P['schnee2'], P['schnee'], lo=0, hi=0.4).vary(0.03, 2)
    a.add(m)
    return a


@asset
def schneehaufen():
    a = Asset('RF_Schneehaufen', 'Schneehaufen', G, 'Runder Schneehaufen mit Klumpen, 2 m')
    m = blob(1.0, 1, 0.5, 0.15, 6, P['schnee'], 'snow') + blob(0.5, 1, 0.6, 0.15, 7, P['schnee'], 'snow').t(0.7, 0, 0.4) + blob(0.35, 1, 0.7, 0.2, 8, P['schnee'], 'snow').t(-0.6, 0, 0.5)
    m.V[:, 1] = np.maximum(m.V[:, 1], 0)
    m.grad(P['schnee2'], P['schnee'], lo=0, hi=0.4)
    a.add(m)
    return a


@asset
def eisklippe():
    a = Asset('RF_Eisklippe', 'Eisklippe', G, 'Steile Gletscherwand, 8 m breit, 7 m hoch, Vorderseite +Z')
    m = M()
    rng = np.random.default_rng(12)
    for i in range(7):
        x = -3.6 + i * 1.2; h = rng.uniform(5.5, 7.2); w = rng.uniform(1.3, 1.7)
        col = lathe([(w * 0.7, 0), (w * 0.65, h * 0.6), (w * 0.5, h * 0.92), (0.2, h)], 5, P['eis3'], 'ice', phase=rng.uniform(0, 1)).s(1, 1, 0.8).jitter(0.12, i)
        col.grad(P['eistief'], P['eis'], lo=0, hi=h).vary(0.08, i)
        m = m + col.t(x, 0, rng.uniform(-0.4, 0.2))
    m = m + box(8.4, 6.0, 1.6, P['eistief'], 'ice').t(0, 0, -1.0)
    m = m + blob(1, 1, 0.25, 0.1, 3, P['schnee'], 'snow').s(4.6, 1, 1.4).t(0, 6.3, -0.4)
    snow_on(m, 0.7, 0.3)
    m = m + icicles(np.linspace(-3.5, 3.5, 12), 5.6, 0.3 + 0.6 * rng.random(12), 0.08, 5).t(0, 0, 0.7)
    a.add(m)
    return a


@asset
def hoehleneingang():
    a = Asset('RF_Hoehle', 'Eishöhlen-Eingang', G, 'Höhlenmaul aus Eis, Durchgang 4 × 3,5 m, mit hängenden Zapfen', dur=6)
    m = M()
    rng = np.random.default_rng(14)
    n = 11
    for i in range(n):
        t = i / (n - 1) * np.pi; x = np.cos(t) * 3.0; y = np.sin(t) * 3.6
        blk = ice_rock(rng.uniform(1.0, 1.4), 60 + i, 0.9).t(x, y - (0.3 if i not in (0, n - 1) else 0), rng.uniform(-0.4, 0.4))
        m = m + blk
    m = m + rock(1.8, 1, 0.7, 0.25, 70, P['fels'], 'solid').t(-3.6, 0, -0.8) + rock(1.6, 1, 0.8, 0.25, 71, P['fels2'], 'solid').t(3.6, 0, -0.7)
    snow_on(m, 0.6, 0.35)
    ic = M()
    for i in range(9):
        x = -2.0 + i * 0.5; y = np.sqrt(max(0, 1 - (x / 3.0) ** 2)) * 3.6 - 0.75
        ic = ic + lathe([(0.12, 0), (0.08, -0.4), (0, -0.5 - 0.5 * ((i * 7) % 3))], 5, P['eis2'], 'ice').t(x, y, 0.6)
    a.add(m, ic)
    glow = M()
    for i in range(4):
        glow = glow + crystal(0.12, 0.5 + 0.2 * i, 5, 0.4, 0.2, P['rune'], 'rune').r(0, 0, (i - 1.5) * 18).t(-1.9 + i * 1.3, 0, -0.8 - 0.3 * (i % 2))
    a.part(glow, (0, 0, -0.8), pulse(0.06, 3), 'pulsieren')
    return a


@asset
def geysir():
    a = Asset('RF_Geysir', 'Eisgeysir', G, 'Frostgeysir mit Eiskrater; schießt alle 8 s eine Fontäne aus Eisnebel (Schaden und Verlangsamung im Spiel)', dur=8)
    crater = lathe([(1.5, 0), (1.3, 0.35), (0.7, 0.6), (0.45, 0.5), (0.4, 0.1)], 9, P['eis3'], 'ice', cap1=False).jitter(0.06, 2).grad(P['eistief'], P['eis2'], lo=0, hi=0.6)
    crater = crater + disc(0.45, 9, P['rune'], 'rune', 0.3)
    for k in range(7):
        crater = crater + crystal(0.12, 0.5 + 0.3 * (k % 3), 5, 0.4, 0.1, P['eis2'], 'ice').r(0, 0, 28).t(0, 0.3, 1.0).r(0, k * 51, 0)
    snow_on(crater, 0.75, 0.3)
    a.add(crater)
    jet = M()
    for i in range(6):
        jet = jet + ico(0.35 + 0.12 * i, 1, P['eis2'] if i % 2 else P['schnee'], 'ice').s(1, 1.4, 1).t(np.sin(i * 1.7) * 0.15 * i, 0.6 + i * 0.85, np.cos(i * 2.3) * 0.15 * i)
    jet = jet + lathe([(0.35, 0.4), (0.25, 2.5), (0.1, 5.0)], 6, P['runeh'], 'rune', cap0=False)
    def burst(t, d):
        u = t / d
        k = np.clip((u - 0.55) / 0.1, 0, 1) if u < 0.65 else np.clip(1 - (u - 0.75) / 0.25, 0, 1)
        k = 0.02 + 0.98 * (k if u >= 0.55 else 0)
        wob = 1 + 0.05 * np.sin(u * 2 * np.pi * 12)
        return {'s': np.array([k * wob, max(0.02, k), k * wob])}
    a.part(jet, (0, 0.4, 0), burst, 'fontaene')
    return a


@asset
def quelle():
    a = Asset('RF_Quelle', 'Heiße Quelle', G, 'Dampfende Thermalquelle (heilt im Spiel), Becken 3,6 m', dur=6)
    rim = M()
    rng = np.random.default_rng(16)
    for k in range(11):
        ang = k / 11 * 2 * np.pi
        rim = rim + rock(rng.uniform(0.35, 0.55), 0, 0.6, 0.3, 80 + k, P['fels'] if k % 2 else P['fels3'], 'solid').t(np.sin(ang) * 1.7, 0, np.cos(ang) * 1.7)
    snow_on(rim, 0.6, 0.35)
    water = disc(1.65, 12, '#5fd1d6', 'rune', 0.18) + disc(1.75, 12, '#2f7f95', 'solid', 0.05)
    a.add(rim, water)
    for i in range(3):
        puff = ico(0.45, 1, '#eaf6fb', 'snow').s(1, 0.7, 1)
        x, z = [(0.3, 0.2), (-0.6, -0.3), (0.5, -0.6)][i]
        a.part(puff.t(x, 0.4, z), (x, 0.4, z), lambda t, d, i=i: {'t': np.array([0, 1.6 * ((t / d * 2 + i / 3) % 1), 0]), 's': np.full(3, 0.05 + 1.2 * np.sin(np.pi * ((t / d * 2 + i / 3) % 1)))}, 'dampf')
    return a


@asset
def eisbogen():
    a = Asset('RF_Eisbogen', 'Natürlicher Eisbogen', G, 'Vom Wind geformter Eisbogen, 7 m Spannweite')
    pts = [(np.cos(t) * 3.5, np.sin(t) * 4.2, 0) for t in np.linspace(0, np.pi, 12)]
    m = tube(pts, 0.75, 7, P['eis'], 'ice', r_end=0.95).jitter(0.15, 3)
    m.grad(P['eis3'], P['eis2'], lo=0, hi=4.5).vary(0.08, 4)
    m = m + ice_rock(1.4, 90, 0.7).t(3.5, 0, 0) + ice_rock(1.3, 91, 0.7).t(-3.5, 0, 0)
    snow_on(m, 0.6, 0.3)
    m = m + icicles(np.linspace(-1.6, 1.6, 7), 3.6, [0.3, 0.6, 0.9, 1.1, 0.8, 0.5, 0.3], 0.08, 5)
    a.add(m)
    return a


@asset
def eisader():
    a = Asset('RF_Eisader', 'Felsen mit Eisader', G, 'Dunkler Fels, von leuchtenden Eisadern durchzogen, 2,6 m', dur=8)
    m = rock(1.5, 1, 0.75, 0.25, 101, P['fels2'], 'solid').vary(0.1, 3)
    snow_on(m, 0.65, 0.3)
    a.add(m)
    veins = M()
    rng = np.random.default_rng(7)
    for k in range(7):
        ang = k * 51 + 20; el = rng.uniform(15, 55)
        d = np.array([np.sin(np.radians(ang)) * np.cos(np.radians(el)), np.sin(np.radians(el)), np.cos(np.radians(ang)) * np.cos(np.radians(el))])
        # Oberfläche des Felsens in Richtung d suchen
        V = m.V; proj = V @ d; p = V[np.argmax(proj)] * 0.85
        c = crystal(rng.uniform(0.07, 0.13), rng.uniform(0.4, 0.9), 5, 0.4, 0.2, P['rune'], 'rune')
        yaw = np.degrees(np.arctan2(d[0], d[2])); pitch = 90 - el
        veins = veins + c.r(pitch, 0, 0).r(0, yaw, 0).t(*p)
    a.part(veins, (0, 0, 0), pulse(0.02, 4), 'pulsieren')
    return a
