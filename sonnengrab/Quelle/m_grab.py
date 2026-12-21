"""Gruppe 2: Grabkammer, Mumien und Rituale."""
from common import *
from reg import asset
from m_tempel import pharaoh_figure, banner_cloth, hang_wave
G = 'Grabkammer'


def mummy_body(L=1.8, col=None):
    c = col or P['leinen']
    m = lathe([(0.0, 0), (0.18, 0.05), (0.22, 0.4), (0.26, 0.95), (0.24, 1.35), (0.16, 1.5), (0.17, 1.65), (0.12, 1.78), (0, 1.82)], 8, c).s(1, L / 1.82, 0.8)
    for k in range(12):
        m = m + lathe([(0.2 + 0.05 * np.sin(k), 0), (0.2 + 0.05 * np.sin(k), 0.035)], 8, P['leinen2'], cap0=False, cap1=False).t(0, 0.15 + k * 0.13, 0).s(1.02, 1, 0.82).r(6 * ((k % 3) - 1), 0, 0)
    return m.vary(0.05, 2)


@asset
def sarkophag():
    a = Asset('SG_Sarkophag', 'Steinsarkophag', G, 'Steinsarkophag mit Hieroglyphen und Goldkante, 2,8 m; in den Fugen glimmt ein Fluch')
    m = box(2.7, 1.0, 1.3, P['basalt']).vary(0.05, 2) + box(2.9, 0.15, 1.5, P['stein3'])
    m = m + box(2.8, 0.3, 1.4, P['basalt']).t(0, 1.0, 0) + box(2.85, 0.06, 1.45, P['gold'], 'gold').t(0, 0.98, 0)
    m = m + glyph_band(2.4, 0.4, 6, 300, P['gold'], 'gold').t(0, 0.5, 0.66) + glyph_band(2.4, 0.4, 6, 310, P['gold'], 'gold').s(-1, 1, -1).t(0, 0.5, -0.66)
    for sx in (-1, 1): m = m + glyph(sx + 5, 0.45, 0.04, P['gold'], 'gold').r(0, 90 * sx, 0).t(sx * 1.36, 0.5, 0)
    a.add(m)
    seam = box(2.82, 0.04, 1.42, P['magie'], 'magic').t(0, 0.99, 0)
    a.part(seam, (0, 0.99, 0), pulse(0.012, 3, sy=6))
    return a


@asset
def goldsarg():
    a = Asset('SG_Goldsarg', 'Goldener Sarg', G, 'Aufrecht stehender, menschenförmiger Goldsarg, 2,3 m, mit gekreuzten Armen und Lapisstreifen; die Augen glimmen')
    g = P['gold']
    body = lathe([(0.3, 0), (0.36, 0.3), (0.42, 1.2), (0.38, 1.55), (0.3, 1.7), (0.32, 1.85), (0.26, 2.05), (0, 2.2)], 10, g, 'gold').s(1, 1, 0.6)
    for k in range(8): body = body + lathe([(0.4, 0), (0.4, 0.05)], 10, P['lapis'], cap0=False, cap1=False).s(1.0 - 0.02 * abs(k - 3), 1, 0.62).t(0, 0.3 + k * 0.12, 0)
    nemes = extrude([(-0.42, 1.35), (0.42, 1.35), (0.32, 1.95), (0, 2.15), (-0.32, 1.95)], 0.42, P['lapis']).t(0, 0, -0.04)
    for j in range(5): nemes = nemes + box(0.8 - j * 0.08, 0.04, 0.45, g, 'gold').t(0, 1.42 + j * 0.13, -0.04)
    face = ico(0.2, 1, P['gold3'], 'gold').s(1, 1.2, 0.6).t(0, 1.8, 0.18) + box(0.06, 0.16, 0.06, P['lapis']).t(0, 1.55, 0.26)
    arms = M()
    for sx in (-1, 1): arms = arms + tube([(sx * 0.36, 1.35, 0.1), (sx * 0.15, 1.15, 0.26), (-sx * 0.12, 1.28, 0.28)], 0.06, 5, g, 'gold')
    arms = arms + tube([(0.15, 1.05, 0.29), (0, 1.55, 0.3), (0.08, 1.62, 0.3)], 0.025, 4, g, 'gold') + tube([(-0.15, 1.05, 0.29), (0, 1.5, 0.3)], 0.025, 4, P['lapis'])
    wings = M()
    for sx in (-1, 1): wings = wings + extrude([(0, 0), (0.35, 0.15), (0.32, -0.35), (0, -0.2)], 0.02, P['tuerkis']).s(sx, 1, 1).t(0, 0.85, 0.24)
    stand = box(0.9, 0.12, 0.7, P['basalt'])
    a.add(stand + (body + nemes + face + arms + wings).t(0, 0.12, 0))
    eyes = box(0.06, 0.03, 0.02, P['magie'], 'magic').t(-0.07, 1.95, 0.3) + box(0.06, 0.03, 0.02, P['magie'], 'magic').t(0.07, 1.95, 0.3)
    a.part(eyes, (0, 1.95, 0.3), pulse(0.3, 2))
    return a


@asset
def sarkophag_offen():
    a = Asset('SG_SarkophagOffen', 'Offener Sarkophag', G, 'Geöffneter Sarkophag mit Mumie, der Deckel lehnt daneben; Grabstaub steigt auf')
    m = box(2.7, 1.0, 1.3, P['stein3']).vary(0.05, 2)
    inner = box(2.4, 0.1, 1.0, P['schwarz']).t(0, 0.92, 0)
    m = m + inner + glyph_band(2.3, 0.35, 5, 320, P['lapis']).t(0, 0.5, 0.66)
    lid = box(2.8, 0.3, 1.4, P['stein3']).r(0, 0, 72).t(1.75, 0.1, 0.4).vary(0.05, 3) + pharaoh_figure(1.6).s(1, 1, 0.2).r(-90, 0, 0).r(0, 0, 72).t(1.88, 0.15, 0.55)
    lid = lid.t(0.25, -lid.V[:, 1].min(), 0)
    mum = mummy_body(1.9).s(1, 1, 1).r(0, 0, -90).t(-0.95, 0.85, 0)
    a.add(m + lid + mum)
    sand_dust(a, 0, 1.1, 0, 3, 1.4, 3, 0.16, 11)
    return a


@asset
def mumie():
    a = Asset('SG_Mumie', 'Mumie auf der Bahre', G, 'Mumie auf einer Totenbahre in Löwengestalt, 2,4 m; ein loses Binden-Ende flattert')
    m = box(2.2, 0.12, 0.8, P['gold2'], 'gold').t(0, 0.8, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): m = m + box(0.12, 0.8, 0.12, P['gold2'], 'gold').t(sx * 0.95, 0, sz * 0.3)
    m = m + ico(0.22, 1, P['gold'], 'gold').s(1.3, 1, 0.9).t(1.15, 1.05, 0) + cone(0.06, 0.12, 4, P['gold'], 'gold').r(0, 0, -90).t(1.42, 1.08, 0)
    m = m + tube([(-1.05, 0.85, 0), (-1.3, 1.0, 0), (-1.35, 1.25, 0)], 0.05, 4, P['gold'], 'gold')
    m = m + mummy_body(1.85).r(0, 0, -90).t(-0.95, 1.12, 0)
    a.add(m)
    strip = plane(0.08, 0.7, 1, 6, P['leinen']).r(90, 0, 0).r(0, 90, 0).t(0, -0.35, 0).t(0.3, 1.1, 0.2)
    a.wave(strip, lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.08 * (1.1 - V[:, 1]) * np.sin(V[:, 1] * 9)], 1),
           lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.08 * (1.1 - V[:, 1]) * np.cos(V[:, 1] * 9)], 1), cyc=4, kind='fahne')
    return a


@asset
def kanopen():
    a = Asset('SG_Kanopen', 'Kanopenkrüge', G, 'Vier Kanopenkrüge mit Götterköpfen in einem Kasten, 1,2 m; feine Seelenlichter steigen auf')
    m = box(1.2, 0.35, 0.5, P['holz2']).vary(0.08, 2) + box(1.25, 0.05, 0.55, P['gold'], 'gold').t(0, 0.35, 0)
    heads = [(P['kalk'], 'mensch'), (P['schwarz'], 'schakal'), (P['gold'], 'falke'), (P['rot'], 'pavian')]
    for i, (c, kind) in enumerate(heads):
        x = -0.42 + i * 0.28
        jar = lathe([(0.06, 0), (0.11, 0.05), (0.12, 0.3), (0.08, 0.42)], 8, P['kalk2']).t(x, 0.35, 0) + glyph(i + 3, 0.12, 0.012, P['lapis']).t(x, 0.55, 0.12)
        hd = ico(0.09, 0, c, 'gold' if c == P['gold'] else 'solid').s(1, 1.1, 1).t(x, 0.85, 0)
        if kind == 'schakal': hd = hd + cone(0.03, 0.12, 4, c).t(x - 0.04, 0.9, 0) + cone(0.03, 0.12, 4, c).t(x + 0.04, 0.9, 0)
        if kind == 'falke': hd = hd + cone(0.03, 0.08, 3, P['basalt']).r(90, 0, 0).t(x, 0.84, 0.08)
        m = m + jar + hd
    a.add(m)
    for i in range(3):
        a.part(ico(0.03, 0, P['magieh'], 'magic').t(-0.28 + i * 0.28, 0.95, 0), (-0.28 + i * 0.28, 0.95, 0), sparks(1.0, 6, ph=i / 3))
    return a


@asset
def grabtuer():
    a = Asset('SG_Siegeltuer', 'Versiegelte Grabtür', G, 'Mit Lehmsiegeln und Seilen verschlossene Tür in einer Felsnische, 3,2 m; das Siegel pulsiert')
    m = rock(2.2, 1, 1.2, 0.18, 4, P['fels'], 'solid').s(1, 1, 0.5).t(0, 0, -0.5)
    m = m + box(2.0, 2.8, 0.4, P['kalk']).t(0, 0, 0.3) + box(2.2, 0.3, 0.5, P['stein2']).t(0, 2.8, 0.3)
    m = m + box(1.4, 2.2, 0.1, P['stein3']).t(0, 0.2, 0.52) + glyph_band(1.2, 0.3, 3, 330, P['lapis']).t(0, 2.55, 0.52)
    for k in range(3): m = m + tube([(-0.7, 0.6 + k * 0.6, 0.6), (0, 0.5 + k * 0.6, 0.62), (0.7, 0.6 + k * 0.6, 0.6)], 0.03, 4, P['holz'])
    a.add(m)
    seal = disc(0.28, 10, P['rot2']).r(90, 0, 0) + torus(0.28, 0.04, 10, 3, P['rot']).r(90, 0, 0) + glyph(1, 0.3, 0.03, P['magie'], 'magic').t(0, 0, 0.02)
    a.part(seal.t(0, 1.3, 0.64), (0, 1.3, 0.64), pulse(0.08, 3))
    return a


@asset
def schrein():
    a = Asset('SG_Schrein', 'Goldschrein', G, 'Vergoldeter Schrein mit offenen Flügeltüren und Götterbild im Inneren, 2,4 m; im Inneren schwebt ein Lichtkern')
    g = P['gold']
    m = box(1.4, 0.2, 1.2, P['holz2']) + box(1.2, 1.6, 1.0, g, 'gold').t(0, 0.2, 0) + box(1.3, 0.3, 1.1, g, 'gold').t(0, 1.8, 0)
    m = m + extrude([(-0.65, 0), (0.65, 0), (0.6, 0.3), (-0.6, 0.3)], 1.1, P['gold2'], 'gold').t(0, 2.1, 0)
    m = m + box(0.9, 1.3, 0.05, P['schwarz']).t(0, 0.35, 0.5)
    for sx in (-1, 1):
        door = box(0.45, 1.3, 0.05, g, 'gold').t(sx * 0.225, 0, 0) + glyph(sx + 7, 0.35, 0.03, P['lapis']).t(sx * 0.225, 0.7, 0.04)
        m = m + door.r(0, sx * 110, 0).t(sx * 0.45, 0.35, 0.52)
    for k in range(8): m = m + cone(0.04, 0.12, 4, P['gold3'], 'gold').t(-0.55 + k * 0.157, 2.4, 0.55)
    m = m + pharaoh_figure(0.9, gold=True).t(0, 0.35, 0.1)
    a.add(m)
    a.part(ico(0.1, 1, P['magie'], 'magic').t(0, 1.5, 0.35), (0, 1.5, 0.35), Motion('starr', bob=0.06, bob_c=3, smin=0.85, smax=1.15, s_c=6))
    return a


@asset
def totenbuch():
    a = Asset('SG_Totenbuch', 'Totenbuch', G, 'Papyrusrolle des Totenbuchs auf einem Lesepult, 1,4 m; ein Bogen blättert um')
    m = lathe([(0.3, 0), (0.25, 0.1), (0.08, 0.2), (0.06, 1.0), (0.18, 1.1)], 6, P['holz2']) + box(0.9, 0.05, 0.55, P['holz']).r(-20, 0, 0).t(0, 1.12, 0)
    pap = box(0.8, 0.02, 0.48, P['leinen']).r(-20, 0, 0).t(0, 1.16, 0.01)
    for k in range(3): pap = pap + glyph(k + 20, 0.12, 0.01, P['basalt']).r(-110, 0, 0).t(-0.25 + k * 0.25, 1.2, 0.03)
    for sx in (-1, 1): pap = pap + cyl(0.04, 0.5, 6, col=P['leinen2']).r(90, 0, 0).r(-20, 0, 0).t(sx * 0.42, 1.18, 0.24)
    a.add(m + pap)
    page = box(0.38, 0.01, 0.46, P['leinen']).t(0.19, 0, 0).r(-20, 0, 0).t(0, 1.19, 0.01)
    a.part(page, (0, 1.19, 0.01), Motion('blaettern', osc=90, osc_c=3, axis=(0, 0, 1)))
    return a


@asset
def papyrusregal():
    a = Asset('SG_Schriftrollen', 'Schriftrollen-Regal', G, 'Holzregal voller Papyrusrollen, 2 m; eine Rolle hängt aufgerollt herab und schwingt')
    m = M()
    for sx in (-1, 1): m = m + box(0.12, 2.0, 0.5, P['holz2']).t(sx * 0.9, 0, 0)
    for k in range(4): m = m + box(1.9, 0.06, 0.5, P['holz']).t(0, 0.3 + k * 0.5, 0)
    rng = np.random.default_rng(3)
    for k in range(4):
        for j in range(8):
            if rng.random() < 0.8: m = m + cyl(0.06, 0.45, 6, col=[P['leinen'], P['leinen2'], P['kalk2']][j % 3]).r(90, 0, 0).t(-0.75 + j * 0.21, 0.42 + k * 0.5, -0.22).t(0, rng.uniform(-0.02, 0.05), 0)
    a.add(m.vary(0.06, 3))
    roll = plane(0.35, 1.0, 1, 6, P['leinen']).r(90, 0, 0).t(0, -0.5, 0) + glyph(9, 0.2, 0.015, P['rot']).t(0, -0.4, 0.01) + glyph(12, 0.2, 0.015, P['lapis']).t(0, -0.75, 0.01)
    a.part(roll.t(0.4, 1.83, 0.27), (0.4, 1.83, 0.27), swing(5, 2, axis=(1, 0, 0)))
    return a


@asset
def opfertisch():
    a = Asset('SG_Opfertisch', 'Opfertisch', G, 'Opfertisch mit Brot, Früchten, Lotus und Räucherschale, 1,6 m; Weihrauch steigt auf')
    m = box(1.6, 0.12, 0.8, P['kalk']).t(0, 0.8, 0) + box(1.4, 0.8, 0.6, P['stein2']) + glyph_band(1.2, 0.3, 4, 340, P['lapis']).t(0, 0.4, 0.31)
    m = m + lathe([(0.0, 0), (0.2, 0.02), (0.25, 0.08)], 8, P['gold2'], 'gold', cap1=False).t(-0.45, 0.92, 0)
    for i in range(5): m = m + ico(0.07, 0, [P['rot'], P['palme2'], P['gold'], P['rot2'], P['sand2']][i]).t(-0.5 + (i % 3) * 0.08, 1.0 + (i // 3) * 0.06, (i - 2) * 0.05)
    m = m + ico(0.14, 0, P['sand3']).s(1.3, 0.6, 0.8).t(0.1, 0.98, 0.1) + cyl(0.05, 0.4, 6, col=P['palme']).t(0.45, 0.92, -0.15)
    m = m + lathe([(0.02, 0), (0.12, 0.15), (0, 0.18)], 6, P['weiss']).t(0.45, 1.32, -0.15)
    m = m + lathe([(0.08, 0), (0.12, 0.08), (0.14, 0.15)], 8, P['gold2'], 'gold', cap1=False).t(0.45, 0.92, 0.2)
    a.add(m)
    for i in range(3): a.part(ico(0.06, 1, '#d8d0c0', 'sand').t(0.45, 1.1, 0.2), (0.45, 1.1, 0.2), steam(1.2, 4, 2.2, ph=i / 3))
    return a


@asset
def weihrauch():
    a = Asset('SG_Weihrauch', 'Räucherständer', G, 'Hoher Räucherständer aus Bronze, 1,8 m; Rauchschwaden kräuseln sich')
    m = lathe([(0.25, 0), (0.22, 0.08), (0.06, 0.2), (0.05, 1.4), (0.12, 1.5), (0.22, 1.65), (0.24, 1.75)], 8, P['gold2'], 'gold', cap1=False)
    m = m + disc(0.2, 8, P['glut'], 'warm', 1.62)
    for k in range(3): m = m + tube([(0.05 * np.cos(k * 2.1), 0.2, 0.05 * np.sin(k * 2.1)), (0.35 * np.cos(k * 2.1), 0.02, 0.35 * np.sin(k * 2.1))], 0.03, 4, P['gold2'], 'gold')
    a.add(m)
    for i in range(4): a.part(ico(0.08, 1, '#d6cec2', 'sand').t(0, 1.75, 0), (0, 1.75, 0), steam(1.8, 4, 2.6, ph=i / 4))
    return a


@asset
def barke():
    a = Asset('SG_Sonnenbarke', 'Sonnenbarke', G, 'Heilige Barke auf einem Gestell mit Schrein und Sonnenscheibe, 5 m lang; die Barke wiegt sich leicht')
    a.add(box(3.6, 0.9, 0.8, P['stein3']) + box(3.8, 0.12, 1.0, P['gold'], 'gold').t(0, 0.9, 0))
    hull = lathe([(0.0, -2.5), (0.35, -2.0), (0.55, -0.8), (0.6, 0.6), (0.4, 2.0), (0, 2.6)], 8, P['holz']).r(90, 0, 0).s(1, 0.55, 1).r(0, 90, 0)
    hull.V[:, 1] = np.minimum(hull.V[:, 1], 0.25) + np.abs(hull.V[:, 0]) ** 2 * 0.06
    hull = hull + tube([(2.5, 0.2, 0), (2.8, 0.8, 0), (2.6, 1.2, 0)], 0.08, 5, P['gold'], 'gold') + tube([(-2.5, 0.2, 0), (-2.8, 0.8, 0), (-2.6, 1.3, 0)], 0.08, 5, P['gold'], 'gold')
    hull = hull + box(1.2, 0.8, 0.6, P['gold'], 'gold').t(0, 0.25, 0) + box(1.3, 0.12, 0.7, P['lapis']).t(0, 1.05, 0) + disc(0.35, 10, P['sonne'], 'sun').r(90, 0, 0).t(0, 1.55, 0.05)
    hull = hull + torus(0.37, 0.04, 10, 3, P['gold'], 'gold').r(90, 0, 0).t(0, 1.55, 0.05) + glyph_band(4.0, 0.25, 8, 350, P['gold'], 'gold').t(0, 0.0, 0.33)
    for sx in (-1, 1): hull = hull + cyl(0.03, 1.6, 4, col=P['holz2']).r(0, 0, 70 * sx).t(sx * 1.3, 0.3, 0.25)
    a.part(hull.t(0, 1.2, 0), (0, 1.0, 0), Motion('starr', osc=3, osc_c=2, axis=(1, 0, 0), bob=0.04, bob_c=4))
    return a


@asset
def uschebti():
    a = Asset('SG_Uschebti', 'Uschebti-Kasten', G, 'Bemalter Kasten mit kleinen Dienerfiguren, 0,8 m; die Figuren erwachen kurz und wippen')
    m = box(0.8, 0.3, 0.5, P['tuerkis']).vary(0.06, 2) + box(0.85, 0.05, 0.55, P['gold'], 'gold').t(0, 0.3, 0) + glyph_band(0.7, 0.15, 4, 360, P['gold'], 'gold').t(0, 0.15, 0.26)
    a.add(m)
    for i in range(6):
        x, z = -0.27 + (i % 3) * 0.27, -0.1 + (i // 3) * 0.2
        fig = lathe([(0.04, 0), (0.05, 0.1), (0.045, 0.2), (0.035, 0.24), (0, 0.27)], 6, P['tuerkis2']).t(x, 0.35, z) + box(0.09, 0.05, 0.04, P['lapis']).t(x, 0.55, z)
        a.part(fig, (x, 0.35, z), Motion('starr', bob=0.02, bob_c=6, osc=8, osc_c=3, axis=(0, 1, 0), ph=i / 6))
    return a


@asset
def waage():
    a = Asset('SG_Seelenwaage', 'Seelenwaage', G, 'Waage des Totengerichts mit Herz und Feder, 2,4 m; der Balken schwingt');
    m = box(0.8, 0.15, 0.8, P['basalt']) + lathe([(0.08, 0.15), (0.06, 2.0)], 6, P['gold2'], 'gold') + ico(0.12, 0, P['gold'], 'gold').t(0, 2.05, 0)
    m = m + ico(0.18, 0, P['schwarz']).s(1, 1, 1.4).t(0, 2.25, 0.05) + cone(0.05, 0.15, 3, P['schwarz']).t(0, 2.35, 0)  # Anubiskopf auf dem Mast
    a.add(m)
    beam = box(1.8, 0.06, 0.06, P['gold'], 'gold')
    for sx in (-1, 1):
        for k in range(3): beam = beam + cyl(0.006, 0.6, 3, col=P['gold2'], mat='gold').r(0, 0, (k - 1) * 12).t(sx * 0.85, -0.6, (k - 1) * 0.06)
        beam = beam + lathe([(0.0, 0), (0.22, 0.05), (0.25, 0.08)], 8, P['gold'], 'gold', cap1=False).t(sx * 0.85, -0.65, 0)
    beam = beam + ico(0.08, 0, P['rot']).t(-0.85, -0.55, 0) + extrude([(0, 0), (0.04, 0.2), (0, 0.32), (-0.04, 0.2)], 0.01, P['weiss']).t(0.85, -0.58, 0)
    a.part(beam.t(0, 1.95, 0), (0, 1.95, 0), swing(7, 2, axis=(0, 0, 1)))
    return a


@asset
def wandfackel():
    a = Asset('SG_Wandfackel', 'Wandfackel', G, 'Wandfackel in einer Bronzehalterung, Ursprung an der Wand (Vorderseite +Z)')
    m = box(0.25, 0.45, 0.05, P['gold2'], 'gold').t(0, -0.22, 0.02) + tube([(0, 0, 0.05), (0, 0.1, 0.25), (0, 0.3, 0.32)], 0.03, 4, P['gold2'], 'gold')
    m = m + lathe([(0.04, 0.1), (0.1, 0.4), (0.12, 0.48)], 6, P['holz2'], cap1=False).t(0, 0, 0.32) + disc(0.11, 6, P['glut'], 'warm', 0.46).t(0, 0, 0.32)
    a.add(m)
    a.part(torch_flame(0, 0.48, 0.32, 1.0), (0, 0.48, 0.32), flame(0.2, 24))
    a.part(ico(0.025, 0, P['glut'], 'warm').t(0, 0.8, 0.32), (0, 0.8, 0.32), sparks(1.0, 8))
    return a


@asset
def kohlebecken():
    a = Asset('SG_Feuerschale', 'Feuerschale', G, 'Große Feuerschale auf Dreifuß, 1,6 m; Flammen tanzen, Funken steigen')
    m = lathe([(0.15, 0.9), (0.6, 1.2), (0.75, 1.4), (0.8, 1.5)], 8, P['gold2'], 'gold', cap1=False) + disc(0.72, 8, P['glut'], 'warm', 1.38)
    for k in range(3): m = m + tube([(0.1 * np.cos(k * 2.09), 1.0, 0.1 * np.sin(k * 2.09)), (0.55 * np.cos(k * 2.09), 0.4, 0.55 * np.sin(k * 2.09)), (0.6 * np.cos(k * 2.09), 0, 0.6 * np.sin(k * 2.09))], 0.05, 4, P['gold2'], 'gold')
    for k in range(6): m = m + glyph(k, 0.15, 0.015, P['lapis']).t(0, 1.3, 0.68).r(0, k * 60, 0)
    a.add(m)
    a.part(torch_flame(0, 1.4, 0, 3.0), (0, 1.4, 0), flame(0.18, 24))
    a.part(torch_flame(0.25, 1.4, 0.1, 1.8), (0.25, 1.4, 0.1), flame(0.22, 36, ph=0.4))
    for i in range(2): a.part(ico(0.04, 0, P['glut'], 'warm').t(0, 2.2, 0), (0, 2.2, 0), sparks(1.6, 8, ph=i / 2))
    return a


@asset
def oellampe():
    a = Asset('SG_Oellampe', 'Öllampen', G, 'Drei Öllampen aus Ton auf einem Steinpodest, 0,6 m; die Flämmchen flackern')
    m = box(0.8, 0.25, 0.4, P['stein2'])
    for i in range(3):
        x = -0.25 + i * 0.25
        m = m + lathe([(0.0, 0), (0.08, 0.02), (0.09, 0.06), (0.05, 0.08)], 8, P['rot']).s(1, 1, 0.7).t(x, 0.25, 0) + cone(0.03, 0.05, 4, P['rot']).r(0, 0, -90).t(x + 0.09, 0.29, 0)
    a.add(m)
    for i in range(3):
        x = -0.25 + i * 0.25 + 0.12
        a.part(torch_flame(x, 0.31, 0, 0.32), (x, 0.31, 0), flame(0.25, 36, ph=i / 3))
    return a


@asset
def knochenhaufen():
    a = Asset('SG_Knochen', 'Knochen mit Skarabäen', G, 'Haufen alter Knochen und ein Schädel im Sand, 1,4 m; Skarabäen krabbeln im Kreis')
    m = sand_heap(0.8, 0.25, 3)
    rng = np.random.default_rng(5)
    for i in range(7):
        b = cyl(0.03, rng.uniform(0.3, 0.55), 5, col=P['kalk2']).r(90, rng.uniform(0, 180), 0).t(rng.uniform(-0.4, 0.4), 0.2, rng.uniform(-0.4, 0.4))
        m = m + b + ico(0.045, 0, P['kalk2']).t(*(b.V.max(0) - [0.02, 0.02, 0.02]))
    m = m + ico(0.15, 1, P['kalk']).s(1, 1, 1.2).t(0.1, 0.32, 0.1) + ico(0.035, 0, P['schwarz']).t(0.05, 0.36, 0.25) + ico(0.035, 0, P['schwarz']).t(0.15, 0.36, 0.25)
    a.add(m)
    for i in range(3):
        sc = ico(0.04, 0, P['schwarz']).s(0.8, 0.5, 1.2) + ico(0.02, 0, P['tuerkis']).s(1, 0.5, 1).t(0, 0.02, 0)
        a.part(sc.t(0.55, 0.06, 0).r(0, i * 120, 0), (0, 0.06, 0), spin(2 if i % 2 else -2, ph=i / 3))
    return a


@asset
def druckplatte():
    a = Asset('SG_Druckplatte', 'Druckplatte', G, 'Bodenplatte einer Falle mit eingelassenem Auge, 1,4 m; die Rillen glimmen warnend')
    m = box(1.4, 0.12, 1.4, P['stein3']).t(0, -0.05, 0).vary(0.05, 2)
    m = m + box(1.1, 0.1, 1.1, P['stein2']).t(0, 0.0, 0) + glyph(0, 0.6, 0.04, P['basalt']).r(-90, 0, 0).t(0, 0.11, 0)
    a.add(m)
    grooves = M()
    for k in range(4): grooves = grooves + box(1.18, 0.02, 0.04, P['glut'], 'warm').t(0, 0.06, 0.57).r(0, k * 90, 0)
    a.part(grooves, (0, 0.06, 0), pulse(0.01, 4, sy=8))
    return a


@asset
def speerfalle():
    a = Asset('SG_Speerfalle', 'Speerfalle', G, 'Bodenfalle aus Bronzespeeren, 2 × 2 m; die Spitzen stoßen in Abständen hervor')
    m = box(2.0, 0.15, 2.0, P['stein3']).t(0, -0.1, 0)
    for i in range(5):
        for j in range(5): m = m + box(0.18, 0.04, 0.18, P['basalt']).t(-0.8 + i * 0.4, 0.02, -0.8 + j * 0.4)
    a.add(m)
    sp = M()
    for i in range(5):
        for j in range(5): sp = sp + lathe([(0.04, 0), (0.03, 0.5), (0.06, 0.55), (0, 0.85)], 4, P['gold2'], 'gold').t(-0.8 + i * 0.4, -0.5, -0.8 + j * 0.4)
    a.part(sp, (0, 0, 0), Motion('starr', bob=0.45, bob_c=4))
    return a
