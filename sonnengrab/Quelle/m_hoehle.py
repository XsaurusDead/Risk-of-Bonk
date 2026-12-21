"""Gruppe 3: Höhle und Wüste (die gewaltige unterirdische Halle)."""
from common import *
from reg import asset
G = 'Höhle und Wüste'


def cave_rock(r, seed, sq=0.8, col=None, sub=1, a=0.24):
    m = rock(r, sub, sq, a, seed, col or P['fels'], 'solid')
    m.grad(P['fels2'], col or P['fels3'], lo=0, hi=r * sq * 1.6).vary(0.08, seed)
    m.where(lambda c, n: n[:, 1] > 0.7, P['sand2'])
    return m


def amber(n, seed, rmin=0.06, rmax=0.14, hmin=0.3, hmax=0.7, spread=0.3, col=None):
    rng = np.random.default_rng(seed); out = M()
    for i in range(n):
        r = rng.uniform(rmin, rmax); h = rng.uniform(hmin, hmax); ang = rng.uniform(0, 360); d = rng.uniform(0, spread) if i else 0
        c = crystal(r, h, 6, 0.3, 0.1, col or P['glut'], 'warm').r(rng.uniform(-25, 25), rng.uniform(0, 60), rng.uniform(-25, 25))
        out = out + c.t(np.sin(np.radians(ang)) * d, 0, np.cos(np.radians(ang)) * d)
    return out


@asset
def duene():
    a = Asset('SG_Duene', 'Sanddüne', G, 'Geschwungene Düne, 10 m lang, 2,2 m hoch; vom Kamm weht feiner Sand')
    m = blob(1.0, 2, 0.4, 0.06, 4, P['duene'], 'sand').s(5.2, 5.5, 2.6)
    m.V[:, 1] = np.maximum(m.V[:, 1], 0)
    m.V[:, 2] += np.maximum(m.V[:, 1], 0) ** 1.5 * 0.5
    m.grad(P['sand2'], P['duene'], lo=0, hi=1.6).vary(0.03, 2)
    a.add(m)
    top = m.V[np.argmax(m.V[:, 1])]
    for i in range(4):
        x = -3 + i * 2.0; y = float(np.interp(abs(x), [0, 5], [top[1], 0.2]))
        a.part(ico(0.08, 0, P['duene'], 'sand').t(x, y, 0.6), (x, y, 0.6), sparks(0.8, 6, ph=i / 4))
    return a


@asset
def sandhaufen():
    a = Asset('SG_Sandhaufen', 'Sandhaufen', G, 'Kegel aus herabgerieseltem Sand mit einem Krug darin, 2,4 m; Sand rieselt von oben nach')
    m = sand_heap(1.2, 0.9, 6) + lathe([(0.08, 0), (0.14, 0.1), (0.15, 0.3), (0.07, 0.42)], 7, P['rot']).r(60, 0, 20).t(0.7, 0.2, 0.3)
    a.add(m)
    for i in range(3): a.part(ico(0.04, 0, P['sand'], 'sand').t(0.05 * i, 2.4, 0), (0.05 * i, 2.4, 0), drip(1.5, 8, 0.7, ph=i / 3))
    return a


@asset
def sandfall():
    a = Asset('SG_Sandfall', 'Sandfall', G, 'Aus einem Deckenspalt fallender Sandstrom, 12 m hoch (Ursprung am Boden), mit Sandkegel und Staubwolken')
    H = 12.0
    m = sand_heap(2.2, 1.1, 8)
    m = m + rock(1.6, 1, 0.5, 0.3, 9, P['fels2']).s(1, -1, 1).t(0, H + 0.8, 0)
    col = lathe([(0.7, 1.0), (0.5, H * 0.5), (0.6, H)], 7, P['sand'], 'sand', cap0=False, cap1=False).jitter(0.08, 3)
    a.add(m, col)
    for i in range(8):
        y0 = H - (i / 8) * 1.5
        a.part(ico(0.16, 0, P['duene'], 'sand').s(1, 2.0, 1).t(np.sin(i * 1.7) * 0.25, y0, np.cos(i * 2.3) * 0.25), (np.sin(i * 1.7) * 0.25, y0, np.cos(i * 2.3) * 0.25), drip(H - 1.0, 6, 0.3, ph=i / 8))
    for i in range(3): a.part(ico(0.3, 1, P['duene'], 'sand').t(0.5 * np.cos(i * 2.1), 0.8, 0.5 * np.sin(i * 2.1)), (0.5 * np.cos(i * 2.1), 0.8, 0.5 * np.sin(i * 2.1)), steam(1.4, 4, 2.0, ph=i / 3))
    return a


@asset
def treibsand():
    a = Asset('SG_Treibsand', 'Treibsand', G, 'Kreisrunde Treibsandgrube, Durchmesser 5 m; der Sand strudelt nach innen')
    rim = lathe([(2.6, 0), (2.4, 0.15), (2.1, 0.05)], 14, P['sand2'], 'sand', cap0=False, cap1=False)
    a.add(rim, disc(2.15, 14, P['sand3'], 'sand', 0.0))
    sw = M()
    for k in range(5):
        arm = tube([(np.cos(t) * (2.0 - t * 0.28), 0.03, np.sin(t) * (2.0 - t * 0.28)) for t in np.linspace(0, 6.5, 14)], 0.06, 3, P['duene'] if k % 2 else P['sand'], 'sand', r_end=0.02, caps=False)
        sw = sw + arm.r(0, k * 72, 0)
    sw = sw + disc(0.35, 10, P['sand3'], 'sand', -0.05)
    a.part(sw, (0, 0, 0), spin(-2))
    return a


@asset
def fels_gross():
    a = Asset('SG_FelsGross', 'Höhlenfels', G, 'Großer Höhlenfels mit Sandkappe und Bernsteinkristallen, 4 m; die Kristalle glimmen')
    m = cave_rock(2.0, 401, 0.75) + cave_rock(1.0, 402, 0.85).t(1.7, 0, 0.6)
    a.add(m)
    a.part(amber(4, 7).t(-0.6, 1.9, 0.6), (-0.6, 1.9, 0.6), pulse(0.05, 3))
    return a


@asset
def fels_klein():
    a = Asset('SG_FelsKlein', 'Felsbrocken', G, 'Kleiner Felsbrocken, 1,2 m; ein Skarabäus krabbelt darüber')
    m = cave_rock(0.7, 411, 0.8) + sand_heap(0.6, 0.2, 2).t(0.5, 0, 0.4)
    a.add(m)
    sc = ico(0.05, 0, P['schwarz']).s(0.8, 0.5, 1.2) + ico(0.025, 0, P['tuerkis']).s(1, 0.5, 1).t(0, 0.025, 0)
    a.part(sc.t(0.62, 0.55, 0), (0, 0.55, 0), spin(2))
    return a


@asset
def tropfstein():
    a = Asset('SG_Tropfstein', 'Hängender Tropfstein', G, 'Großer Tropfstein von der Höhlendecke, 4 m, Ursprung oben; von der Spitze rieselt Sand')
    m = lathe([(1.0, 0), (0.75, -0.8), (0.4, -2.4), (0, -4.0)], 7, P['fels3']).jitter(0.06, 3).grad(P['fels2'], P['fels3'], lo=-4, hi=0)
    m = m + lathe([(0.35, 0), (0.2, -0.8), (0, -1.6)], 5, P['fels3']).t(0.8, 0, 0.3) + lathe([(0.3, 0), (0.15, -0.6), (0, -1.2)], 5, P['fels']).t(-0.7, 0, -0.4)
    m = m + rock(1.5, 1, 0.3, 0.2, 5, P['fels2'], flat_bottom=False).t(0, 0.15, 0)
    a.add(m)
    for i in range(2): a.part(ico(0.04, 0, P['sand'], 'sand').t(0, -4.05, 0), (0, -4.0, 0), drip(3.0, 6, 0.6, ph=i / 2))
    return a


@asset
def stalagmit():
    a = Asset('SG_Stalagmit', 'Stalagmiten', G, 'Gruppe aus Stalagmiten mit leuchtenden Glutpilzen am Fuß, 3 m')
    m = M()
    for i, (x, z, h, r) in enumerate([(0, 0, 3.0, 0.5), (0.8, 0.3, 1.7, 0.3), (-0.6, 0.5, 1.2, 0.25), (0.2, -0.7, 0.9, 0.2)]):
        m = m + lathe([(r, 0), (r * 0.8, h * 0.3), (r * 0.35, h * 0.75), (0, h)], 6, P['fels3']).jitter(0.04, i).grad(P['fels2'], P['sand2'], lo=0, hi=h).t(x, 0, z)
    m = m + sand_heap(1.1, 0.25, 4)
    a.add(m)
    caps = M()
    for i, (x, z) in enumerate([(0.45, 0.65), (-0.2, 0.75), (-0.8, -0.1)]):
        caps = caps + cyl(0.025, 0.12, 5, col=P['kalk']).t(x, 0.15, z) + lathe([(0.03, 0), (0.08, 0.02), (0, 0.06)], 6, P['glut'], 'warm').t(x, 0.27, z)
    a.part(caps, (0, 0.2, 0.4), pulse(0.08, 4))
    return a


@asset
def felssaeule():
    a = Asset('SG_Felssaeule', 'Felssäule', G, 'Gewaltige natürliche Säule vom Boden bis zur Decke (L.columns), 32 m hoch, unten 6 m Radius, oben in die Decke ausgestellt; in der Höhe auf die Decke skalieren. Sand rieselt aus Rissen, Bernstein glimmt')
    prof = [(6.0, 0), (4.6, 2.5), (3.4, 8.0), (2.8, 14.0), (3.0, 19.0), (4.2, 25.0), (6.5, 30.0), (9.0, 32.0)]
    m = lathe(prof, 9, P['fels']).jitter(0.6, 4).grad(P['fels2'], P['fels3'], lo=0, hi=32).vary(0.08, 3)
    for k in range(6):
        m = m + lathe([(1.2, 0), (0.6, 4 + k), (0, 7 + k * 1.5)], 5, P['fels3']).jitter(0.2, k).t(np.cos(k * 1.1) * 4.2, 0, np.sin(k * 1.1) * 4.2)
    m = m + sand_heap(6.5, 1.2, 5)
    a.add(m)
    a.part(amber(4, 11, 0.15, 0.3, 0.6, 1.4).t(3.0, 11.0, 1.2), (3.0, 11.0, 1.2), pulse(0.05, 3))
    for i in range(3): a.part(ico(0.08, 0, P['sand'], 'sand').t(2.6, 20.0, 1.0 - i), (2.6, 20.0, 1.0 - i), drip(18.0, 3, 0.5, ph=i / 3))
    return a


@asset
def bernstein():
    a = Asset('SG_Bernstein', 'Bernsteinkristalle', G, 'Leuchtende Bernstein-Kristallgruppe aus dem Höhlenboden, 2 m; der Kern pulsiert warm')
    m = cave_rock(0.7, 431, 0.45) + amber(6, 21, 0.12, 0.22, 0.6, 1.4, 0.5, P['glut'])
    a.add(m)
    a.part(crystal(0.22, 1.9, 6, 0.3, 0.1, P['flamme'], 'sun'), (0, 0, 0), pulse(0.05, 4))
    return a


@asset
def lichtschacht():
    a = Asset('SG_Lichtschacht', 'Lichtschacht', G, 'Sonnenstrahl aus einem Deckenloch, 14 m hoch, 3 m breit (Ursprung am Boden); Staubflocken tanzen darin')
    H = 14.0
    beam = lathe([(1.6, 0), (1.1, H)], 10, '#ffe7a8', 'beam', cap0=False, cap1=False)
    floor = disc(1.7, 14, '#f3d796', 'beam', 0.02)
    a.add(beam, floor)
    ring = torus(1.3, 0.25, 12, 4, P['fels2']).t(0, H, 0)
    a.add(ring)
    for i in range(6):
        x, z = 0.7 * np.cos(i * 1.05), 0.7 * np.sin(i * 1.05)
        a.part(ico(0.05, 0, '#fff4d0', 'sun').t(x, 0.5 + i * 0.5, z), (x, 0.5 + i * 0.5, z), steam(6.0, 2, 1.0, ph=i / 6))
    return a


@asset
def felsbogen():
    a = Asset('SG_Felsbogen', 'Felsbogen', G, 'Vom Sand geschliffener Felsbogen, 8 m Spannweite; vom Scheitel rieselt Sand')
    pts = [(np.cos(t) * 4.0, np.sin(t) * 4.6, 0) for t in np.linspace(0, np.pi, 12)]
    m = tube(pts, 0.9, 7, P['fels3'], r_end=1.1).jitter(0.2, 3).grad(P['fels2'], P['sand2'], lo=0, hi=5).vary(0.08, 4)
    m = m + cave_rock(1.6, 441, 0.7).t(4.0, 0, 0) + cave_rock(1.5, 442, 0.7).t(-4.0, 0, 0)
    a.add(m)
    for i in range(2): a.part(ico(0.05, 0, P['sand'], 'sand').t(0.2 * i, 3.7, 0), (0.2 * i, 3.7, 0), drip(3.6, 6, 0.6, ph=i / 2))
    return a


@asset
def hoodoo():
    a = Asset('SG_Felsnadel', 'Sandsteinnadel', G, 'Vom Wind geformte Sandsteinnadel mit balancierendem Deckstein, 6 m; Sandschleier wehen vorbei')
    m = lathe([(1.2, 0), (0.9, 1.0), (0.55, 2.5), (0.7, 3.5), (0.45, 4.6), (0.5, 5.0)], 7, P['stein3']).jitter(0.08, 2)
    m.grad(P['rot2'], P['stein'], lo=0, hi=5).vary(0.06, 3)
    m = m + rock(1.0, 1, 0.5, 0.2, 9, P['stein2']).t(0.1, 5.0, 0)
    a.add(m)
    for i in range(3): a.part(ico(0.1, 0, P['duene'], 'sand').t(-1.2, 1.0 + i * 1.2, 0), (-1.2, 1.0 + i * 1.2, 0), Motion('schimmern', slide=1.8, bob_c=3, axis=(1, 0, 0), ph=i / 3))
    return a


@asset
def geroell():
    a = Asset('SG_Geroell', 'Geröllhalde', G, 'Abgerutschtes Geröll, 3 m; ein Stein wackelt locker');
    m = M()
    rng = np.random.default_rng(4)
    for i in range(9):
        r = rng.uniform(0.2, 0.55); m = m + cave_rock(r, 450 + i, 0.8, sub=0).t(rng.uniform(-1.3, 1.3), 0, rng.uniform(-0.9, 0.9))
    m = m + sand_heap(1.5, 0.35, 6)
    a.add(m)
    a.part(cave_rock(0.3, 470, 0.9, sub=0).t(0.3, 0.5, 0.2), (0.3, 0.5, 0.2), Motion('starr', osc=6, osc_c=4, axis=(1, 0, 1)))
    return a


@asset
def steinbloecke():
    a = Asset('SG_Steinbloecke', 'Behauene Blöcke', G, 'Gestapelte, behauene Sandsteinblöcke einer Baustelle mit Seilrolle, 3 m; das Seil mit dem Haken pendelt')
    m = M()
    for i, (x, y, z, ry) in enumerate([(0, 0, 0, 0), (1.3, 0, 0.2, 8), (0.6, 0.9, 0.1, -5), (-1.2, 0, -0.4, 15)]):
        m = m + box(1.2, 0.9, 0.9, P['stein'] if i % 2 else P['stein2']).r(0, ry, 0).t(x, y, z).vary(0.05, i)
    m = m + cyl(0.08, 3.2, 5, col=P['holz2']).t(-1.8, 0, 0.6) + box(1.6, 0.1, 0.1, P['holz2']).t(-1.2, 3.1, 0.6) + torus(0.15, 0.04, 8, 3, P['holz']).t(-0.6, 3.05, 0.6)
    a.add(m)
    hook = cyl(0.012, 1.4, 3, col=P['leinen2']).t(0, -1.4, 0) + torus(0.08, 0.02, 6, 3, P['gold2'], 'gold').t(0, -1.45, 0)
    a.part(hook.t(-0.45, 3.0, 0.6), (-0.45, 3.0, 0.6), swing(9, 2, axis=(1, 0, 0)))
    return a


@asset
def glutpilze():
    a = Asset('SG_Glutpilze', 'Glutpilze', G, 'Warm leuchtende Höhlenpilze, 0,9 m; die Hüte atmen langsam')
    m = sand_heap(0.5, 0.15, 2)
    caps = M()
    for i, (x, z, h, r) in enumerate([(0, 0, 0.7, 0.24), (0.3, 0.2, 0.45, 0.16), (-0.25, 0.25, 0.35, 0.13), (0.1, -0.3, 0.55, 0.18)]):
        m = m + cyl(r * 0.25, h, 5, r * 0.2, P['kalk']).t(x, 0, z)
        caps = caps + lathe([(r * 0.3, 0), (r, 0.03), (r * 0.8, r * 0.5), (0, r * 0.7)], 7, P['glut'], 'warm').t(x, h, z)
        for k in range(3): caps = caps + ico(r * 0.1, 0, P['flamme'], 'sun').t(x + r * 0.5 * np.cos(k * 2.1), h + r * 0.4, z + r * 0.5 * np.sin(k * 2.1))
    a.add(m)
    a.part(caps, (0, 0.4, 0), pulse(0.05, 3))
    return a


@asset
def sandwirbel():
    a = Asset('SG_Sandwirbel', 'Sandteufel', G, 'Kleiner Wirbelsturm aus Sand, 4 m hoch; dreht sich und wandert leicht')
    a.add(disc(1.2, 12, P['sand2'], 'sand', 0.01))
    col = M()
    for k in range(6):
        y = k * 0.65; r = 0.35 + k * 0.22
        col = col + torus(r, 0.08 + k * 0.02, 10, 3, P['duene'] if k % 2 else P['sand'], 'sand', arc=280).r(0, k * 60, 0).t(0, y + 0.2, 0)
    a.part(col, (0, 0, 0), Motion('starr', spin=6, bob=0.15, bob_c=2))
    for i in range(3): a.part(ico(0.06, 0, P['duene'], 'sand').t(0.6, 0.3, 0).r(0, i * 120, 0), (0, 0.3, 0), steam(3.5, 3, 1.0, ph=i / 3))
    return a


@asset
def hoehlenwand():
    a = Asset('SG_Hoehlenwand', 'Höhlenwand', G, 'Steile Felswand der Halle, 10 m breit, 9 m hoch, Vorderseite +Z; Bernsteinadern glimmen im Fels')
    m = M()
    rng = np.random.default_rng(6)
    for i in range(7):
        x = -4.5 + i * 1.5; h = rng.uniform(7.0, 9.0)
        col = lathe([(1.1, 0), (1.0, h * 0.6), (0.8, h * 0.9), (0.4, h)], 6, P['fels'], phase=rng.uniform(0, 1)).s(1, 1, 0.8).jitter(0.18, i)
        m = m + col.grad(P['fels2'], P['fels3'], lo=0, hi=h).vary(0.08, i).t(x, 0, rng.uniform(-0.3, 0.2))
    m = m + box(10.4, 8.0, 1.6, P['hoehle']).t(0, 0, -1.0) + sand_heap(3.0, 0.8, 3).s(1.6, 1, 0.6).t(0, 0, 0.8)
    a.add(m)
    veins = M()
    for i in range(4):
        x = -3.5 + i * 2.3
        veins = veins + tube([(x, 1.5 + i * 0.6, 0.85), (x + 0.5, 2.6 + i * 0.5, 0.9), (x + 0.2, 3.8 + i * 0.4, 0.9)], 0.06, 4, P['glut'], 'warm', r_end=0.02) + amber(2, 30 + i, 0.06, 0.1, 0.2, 0.35, 0.1).r(80, 0, 0).t(x + 0.2, 3.8 + i * 0.4, 0.9)
    a.part(veins, (0, 3, 0.9), pulse(0.02, 3))
    return a


@asset
def tunnel():
    a = Asset('SG_Tunnel', 'Grabtunnel', G, 'Behauener Tunneleingang in den Fels, Durchgang 3 × 4 m, mit zwei Feuerschalen; Vorderseite +Z')
    m = rock(3.6, 1, 0.9, 0.18, 5, P['fels'], 'solid').s(1.3, 1, 0.5).t(0, 0, -2.6)
    m = m + box(1.2, 4.6, 1.4, P['stein']).t(-2.1, 0, 0.3) + box(1.2, 4.6, 1.4, P['stein']).t(2.1, 0, 0.3) + box(5.4, 1.0, 1.5, P['stein']).t(0, 4.2, 0.3)
    m = m + box(3.0, 4.2, 0.3, P['schwarz']).t(0, 0, -0.3) + glyph_band(4.6, 0.55, 6, 460, P['lapis']).t(0, 4.7, 1.06) + box(5.6, 0.2, 1.6, P['gold'], 'gold').t(0, 5.2, 0.3)
    a.add(m)
    for sx in (-1, 1):
        x = sx * 3.3
        a.add(lathe([(0.2, 0), (0.15, 1.0), (0.5, 1.2), (0.55, 1.35)], 8, P['gold2'], 'gold', cap1=False).t(x, 0, 1.0), disc(0.5, 8, P['glut'], 'warm', 1.3).t(x, 0, 1.0))
        a.part(torch_flame(0, 0, 0, 2.0).t(x, 1.35, 1.0), (x, 1.35, 1.0), flame(0.18, 24, ph=0.3 * sx))
    return a


