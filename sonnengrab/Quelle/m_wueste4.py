"""Gruppe 6: Bauteile für den Ablauf von Ebene 4 (Halle, Einsturz, Portale, Fallen, Karawane, Gerippe)."""
from common import *
from reg import asset
from m_tempel import pharaoh_figure, banner_cloth, hang_wave
G = 'Pyramide und Tempel'


@asset
def hallensaeule():
    a = Asset('SG_Hallensaeule', 'Hallensäule', G, 'Riesige Papyrussäule der großen Halle (8 Stück im Ring r 15), 16 m hoch, Radius 1,3 m; das Skarabäus-Juwel im Schaft glimmt')
    m = lotus_column(14.5, 1.25, seed=21, cap=P['tuerkis'])
    for k in range(3): m = m + glyph_band(2.4, 0.9, 3, 700 + k * 5, P['lapis']).t(0, 4.0 + k * 2.6, 1.22).r(0, k * 120, 0)
    m = m + lathe([(1.18, 9.6), (1.18, 10.2)], 12, P['gold'], 'gold', cap0=False, cap1=False).s(1.01)
    a.add(m)
    gem = ico(0.3, 1, P['magie'], 'magic').s(1, 1.3, 0.5).t(0, 10.9, 1.2)
    a.part(gem, (0, 10.9, 1.2), pulse(0.15, 3))
    return a


@asset
def einsturzboden():
    a = Asset('SG_Einsturzboden', 'Einsturzboden', G, 'Runde Bodenplatte über dem Schacht der großen Halle, r 4,6 (passt in das Loch von SG_Pyramide). 12 Kacheln als eigene Teile, damit sie beim Einsturz einzeln fallen können; die Bruchlinien glimmen schon vorher')
    a.add(torus(4.6, 0.08, 28, 3, '#ff3a1a', 'hell').s(1, 0.3, 1).t(0, 0.02, 0))
    rng = np.random.default_rng(4)
    for k in range(12):
        a0, a1 = k / 12 * 2 * np.pi, (k + 1) / 12 * 2 * np.pi
        r0 = 0 if k % 3 else 1.6
        pts = [(np.cos(a0) * r0, np.sin(a0) * r0)] + [(np.cos(t) * 4.55, np.sin(t) * 4.55) for t in np.linspace(a0, a1, 3)] + ([(np.cos(a1) * r0, np.sin(a1) * r0)] if r0 else [])
        tile = extrude(pts, 0.25, P['kalk'] if k % 2 else P['stein2']).r(90, 0, 0).t(0, -0.08, 0)
        tile = tile + glyph(k, 0.6, 0.05, P['lapis']).r(-90, 0, 0).t(np.cos((a0 + a1) / 2) * 3.0, 0.06, np.sin((a0 + a1) / 2) * 3.0)
        cx, cz = np.cos((a0 + a1) / 2) * 2.5, np.sin((a0 + a1) / 2) * 2.5
        a.part(tile, (cx, 0, cz), Motion('starr', osc=0.6, osc_c=6, axis=(np.sin((a0 + a1) / 2), 0, -np.cos((a0 + a1) / 2)), ph=rng.uniform()))
    center = disc(1.6, 12, P['gold'], 'gold', 0.07) + glyph(4, 1.4, 0.08, P['rot2']).r(-90, 0, 0).t(0, 0.1, 0)
    a.part(center, (0, 0.05, 0), pulse(0.02, 4))
    return a


@asset
def hoellenportal():
    a = Asset('SG_Hoellenportal', 'Rotes Portal', G, 'Rot glühendes Portal am Grund des Schachts (16 m unter der Halle), Durchmesser 7 m, liegt flach; der Strudel dreht sich, Glut steigt auf')
    rim = M()
    for k in range(12):
        ang = k / 12 * 2 * np.pi
        rim = rim + rock(0.8, 0, 0.6, 0.3, 800 + k, P['basalt']).t(np.cos(ang) * 3.6, 0, np.sin(ang) * 3.6)
    rim = rim + torus(3.4, 0.25, 24, 4, P['rot2']).s(1, 0.4, 1).t(0, 0.1, 0)
    a.add(rim)
    sw = disc(3.3, 24, '#5a0f0a', 'hell', 0.05)
    for k in range(4): sw = sw + torus(0.6 + k * 0.7, 0.1, 20, 3, P['flamme2'] if k % 2 else '#ff3a1a', 'hell', arc=260).r(0, k * 90, 0).t(0, 0.12, 0)
    a.part(sw, (0, 0, 0), spin(-2))
    for i in range(4): a.part(ico(0.1, 0, '#ff5a20', 'hell').t(np.cos(i * 1.6) * 1.5, 0.3, np.sin(i * 1.6) * 1.5), (np.cos(i * 1.6) * 1.5, 0.3, np.sin(i * 1.6) * 1.5), sparks(4.0, 6, ph=i / 4))
    return a


@asset
def ankunft():
    a = Asset('SG_Ankunft', 'Glühender Durchgang', G, 'Rot glühender Felsdurchgang aus der Mine (L.arrival), Öffnung 3 × 4 m auf +Z; Glut pulsiert in den Rissen')
    m = rock(3.4, 1, 1.0, 0.18, 9, P['fels'], 'solid').s(1.3, 1, 0.6).t(0, 0, -2.4)
    for sx in (-1, 1): m = m + rock(1.6, 1, 2.2, 0.15, 10 + sx, P['fels2'], 'solid').s(0.8, 1, 0.8).t(sx * 2.4, 0, 0)
    m = m + rock(2.4, 1, 0.5, 0.2, 12, P['fels2'], 'solid').t(0, 3.9, 0)
    m = m + box(3.0, 4.0, 0.4, '#1a0806').t(0, 0, -0.8)
    a.add(m.vary(0.08, 2))
    glow = M()
    for k in range(6):
        glow = glow + tube([(np.cos(k) * 1.6, 0.2 + k * 0.6, 0.9), (np.cos(k + 1) * 1.8, 0.8 + k * 0.6, 1.0), (np.cos(k + 2) * 1.5, 1.2 + k * 0.6, 0.95)], 0.07, 3, '#ff3a1a', 'hell', r_end=0.02)
    glow = glow + extrude([(-1.5, 0), (1.5, 0), (1.4, 3.8), (-1.4, 3.8)], 0.05, '#b01a0a', 'hell').t(0, 0, -0.6)
    a.part(glow, (0, 2.0, 0), pulse(0.03, 4))
    return a


@asset
def pfeilfalle():
    a = Asset('SG_Pfeilfalle', 'Pfeilwand', G, 'Wandstück des Eingangsgangs mit Pfeilschlitzen und Schlangenköpfen, 4 m (Vorderseite +Z); die Mäuler glimmen, kurz bevor sie schießen')
    m = box(4.0, 3.4, 0.6, P['kalk']).t(0, 0, -0.3).vary(0.03, 2) + glyph_band(3.6, 0.45, 6, 720, P['lapis']).t(0, 2.7, 0.01) + box(4.1, 0.2, 0.7, P['gold'], 'gold').t(0, 3.4, -0.3)
    heads = M()
    for k in range(3):
        x = -1.2 + k * 1.2
        m = m + ico(0.22, 0, P['gold2'], 'gold').s(1, 0.8, 1.3).t(x, 1.4, 0.15) + cone(0.08, 0.2, 4, P['gold2'], 'gold').r(90, 0, 0).t(x, 1.4, 0.35)
        heads = heads + disc(0.07, 6, '#ff3a1a', 'hell').r(90, 0, 0).t(x, 1.4, 0.56)
    a.add(m)
    a.part(heads, (0, 1.4, 0.56), Motion('starr', smin=0.4, smax=1.6, s_c=4))
    return a


@asset
def kamel():
    a = Asset('SG_Kamel', 'Rastendes Kamel', G, 'Liegendes Lastkamel mit Satteltaschen für die Karawane, 2,6 m lang; es kaut und wiegt den Kopf')
    C1, C2 = '#c9a26a', '#a8814e'
    m = ico(0.6, 1, C1).s(1.0, 0.7, 1.6).t(0, 0.55, 0) + ico(0.35, 1, C2).s(1, 0.9, 1).t(0, 1.05, -0.1)
    for sx in (-1, 1):
        m = m + box(0.25, 0.25, 1.0, C2).t(sx * 0.45, 0, 0.4) + box(0.25, 0.25, 0.8, C2).t(sx * 0.45, 0, -0.6)
        m = m + box(0.35, 0.5, 0.6, P['rot'] if sx > 0 else P['lapis']).t(sx * 0.6, 0.6, -0.1) + box(0.37, 0.08, 0.62, P['gold'], 'gold').t(sx * 0.6, 0.95, -0.1)
    m = m + box(0.9, 0.08, 1.0, P['rot2']).t(0, 1.25, -0.1) + tube([(0, 0.6, -0.9), (0, 0.45, -1.2), (0.05, 0.3, -1.3)], 0.05, 4, C2, r_end=0.02)
    a.add(m.vary(0.05, 3))
    neck = tube([(0, 0.8, 0.85), (0, 1.25, 1.15), (0, 1.55, 1.3)], 0.17, 6, C1, r_end=0.12)
    neck = neck + ico(0.18, 1, C1).s(0.9, 0.8, 1.5).t(0, 1.6, 1.5) + ico(0.04, 0, P['schwarz']).t(0.12, 1.67, 1.45) + ico(0.04, 0, P['schwarz']).t(-0.12, 1.67, 1.45)
    neck = neck + cone(0.04, 0.1, 4, C2).t(0.1, 1.72, 1.35) + cone(0.04, 0.1, 4, C2).t(-0.1, 1.72, 1.35) + torus(0.15, 0.025, 8, 3, P['tuerkis']).r(60, 0, 0).t(0, 1.3, 1.12)
    a.part(neck, (0, 0.8, 0.85), Motion('starr', osc=6, osc_c=2, axis=(1, 0, 0), bob=0.0, smin=1, smax=1))
    return a


@asset
def riesengerippe():
    a = Asset('SG_Riesengerippe', 'Gerippe des Sandwurms', G, 'Halb im Sand liegendes Skelett eines riesigen Sandwurms mit Kiefer, 16 m lang; Sand rieselt aus den Rippen')
    m = M()
    spine = [(x, 0.8 + 0.6 * np.sin(x * 0.35), 0.8 * np.sin(x * 0.25)) for x in np.linspace(-7, 7, 14)]
    m = m + tube(spine, 0.45, 6, P['kalk2'], r_end=0.25)
    for i in range(11):
        x, y, z = spine[i + 1]
        for sz in (-1, 1):
            rib = tube([(x, y, z), (x + 0.1, y + 1.6, z + sz * 1.0), (x + 0.2, y + 2.4, z + sz * 2.2), (x + 0.3, y + 1.6, z + sz * 3.2), (x + 0.3, -0.2, z + sz * 3.4)], 0.2, 5, P['kalk'], r_end=0.08)
            m = m + rib.s(1, 1 - abs(i - 5) * 0.06, 1 - abs(i - 5) * 0.05)
    skull = ico(1.6, 1, P['kalk']).s(1.3, 0.9, 1.1).t(-8.2, 1.4, -0.2) + torus(1.2, 0.35, 12, 4, P['kalk2']).r(0, 0, 90).t(-9.5, 1.2, -0.2)
    for k in range(10): skull = skull + cone(0.18, 0.8, 4, P['weiss']).r(0, 0, 90 + (k % 2) * 180).t(-9.8, 1.2 + np.sin(k / 10 * 6.28) * 1.1, -0.2 + np.cos(k / 10 * 6.28) * 1.1)
    m = m + skull
    m.vary(0.06, 3)
    m = m + sand_heap(5.5, 1.0, 9).s(2.0, 1, 1.0)
    a.add(m)
    for i in range(3):
        x, y, z = spine[3 + i * 3]
        a.part(ico(0.06, 0, P['sand'], 'sand').t(x, y + 2.3, z + 2.2), (x, y + 2.3, z + 2.2), drip(2.5, 6, 0.6, ph=i / 3))
    return a
