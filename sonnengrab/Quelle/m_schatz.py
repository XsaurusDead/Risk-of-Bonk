"""Gruppe 5: Schatz und Magie."""
from common import *
from reg import asset
from m_tempel import pharaoh_figure
G = 'Schatz und Magie'


def pedestal(h=1.0, w=0.8, col=None):
    return box(w * 1.2, 0.15, w * 1.2, P['stein3']) + box(w, h - 0.3, w, col or P['kalk']).t(0, 0.15, 0) + box(w * 1.15, 0.15, w * 1.15, P['gold'], 'gold').t(0, h - 0.15, 0)


@asset
def schatzhaufen():
    a = Asset('SG_Schatzhaufen', 'Pharaonenschatz', G, 'Haufen aus Gold, Edelsteinen, Kelchen und einer Maske, 2,4 m; die Edelsteine funkeln')
    m = lathe([(1.2, 0), (0.85, 0.3), (0.35, 0.6), (0, 0.66)], 9, P['gold'], 'gold').jitter(0.05, 2).vary(0.12, 3)
    rng = np.random.default_rng(5)
    for i in range(22):
        r = np.sqrt(rng.uniform(0, 1)) * 1.1; ang = rng.uniform(0, 6.28); y = 0.62 * (1 - (r / 1.2) ** 1.3) + 0.02
        m = m + cyl(0.08, 0.025, 7, col=P['gold3'], mat='gold').r(rng.uniform(-30, 30), 0, rng.uniform(-30, 30)).t(np.sin(ang) * r, y, np.cos(ang) * r)
    m = m + lathe([(0.12, 0), (0.04, 0.05), (0.03, 0.25), (0.15, 0.32), (0.17, 0.45)], 7, P['gold'], 'gold', cap1=False).r(0, 0, 25).t(0.5, 0.42, 0.15)
    m = m + box(0.5, 0.25, 0.32, P['holz']).r(0, 30, 10).t(-0.7, 0.15, -0.3) + box(0.52, 0.06, 0.34, P['gold'], 'gold').r(0, 30, 10).t(-0.7, 0.3, -0.3)
    mask = lathe([(0.0, 0), (0.16, 0.03), (0.18, 0.22), (0.12, 0.32), (0, 0.34)], 8, P['gold3'], 'gold').s(1, 1, 0.6) + extrude([(-0.24, 0.0), (0.24, 0.0), (0.18, 0.32), (0, 0.4), (-0.18, 0.32)], 0.12, P['lapis']).t(0, 0, -0.05)
    m = m + mask.r(-60, 0, 0).t(-0.2, 0.55, 0.4)
    a.add(m)
    gems = M()
    for i, (x, z, c, mat) in enumerate([(0.1, 0.4, P['tuerkis'], 'magic'), (-0.35, 0.2, P['rot'], 'warm'), (0.45, -0.35, P['lapis'], 'lapis'), (-0.1, -0.5, P['tuerkis2'], 'magic'), (0.6, 0.5, P['rot'], 'warm')]):
        y = 0.62 * (1 - (np.hypot(x, z) / 1.2) ** 1.3) + 0.08
        gems = gems + crystal(0.07, 0.2, 6, 0.4, 0.4, c, mat).t(x, y, z)
    a.part(gems, (0, 0.4, 0), pulse(0.05, 4))
    return a


@asset
def truhe():
    a = Asset('SG_Truhe', 'Grabtruhe', G, 'Bemalte Schatztruhe mit Goldbeschlägen, 1,2 m; Deckel als eigener Knoten (Drehpunkt hinten oben), er hebt sich einen Spalt, goldenes Licht dringt heraus')
    body = box(1.2, 0.6, 0.75, P['lapis']).vary(0.06, 2) + glyph_band(1.0, 0.25, 4, 600, P['gold'], 'gold').t(0, 0.3, 0.38)
    for sx in (-1, 1):
        for sz in (-1, 1): body = body + box(0.1, 0.62, 0.1, P['gold'], 'gold').t(sx * 0.56, 0, sz * 0.34)
    for sx in (-1, 1): body = body + box(0.08, 0.5, 0.78, P['gold2'], 'gold').t(sx * 0.62, 0.0, 0)
    body = body + box(1.1, 0.05, 0.65, P['flamme'], 'sun').t(0, 0.56, 0)
    a.add(body)
    lid = box(1.24, 0.2, 0.79, P['lapis']).t(0, 0.6, 0) + extrude([(-0.62, 0), (0.62, 0), (0.5, 0.18), (-0.5, 0.18)], 0.79, P['gold'], 'gold').t(0, 0.8, 0)
    lid = lid + ico(0.07, 0, P['tuerkis'], 'magic').t(0, 0.72, 0.41) + glyph(4, 0.2, 0.02, P['gold'], 'gold').t(0, 0.7, 0.4)
    a.part(lid, (0, 0.6, -0.375), Motion('starr', osc=6, osc_c=3, axis=(-1, 0, 0)))
    return a


@asset
def goldmaske():
    a = Asset('SG_Goldmaske', 'Goldene Totenmaske', G, 'Totenmaske des Pharaos auf einem Sockel unter einem Lichtkegel, 1,9 m; sie dreht sich langsam')
    a.add(pedestal(1.1, 0.7) + glyph_band(0.6, 0.2, 2, 610, P['lapis']).t(0, 0.6, 0.36))
    mask = lathe([(0.0, 0), (0.17, 0.03), (0.2, 0.25), (0.14, 0.38), (0, 0.4)], 8, P['gold3'], 'gold').s(1, 1, 0.7)
    nemes = extrude([(-0.32, -0.05), (0.32, -0.05), (0.25, 0.38), (0, 0.5), (-0.25, 0.38)], 0.24, P['gold'], 'gold').t(0, 0, -0.1)
    for j in range(7): nemes = nemes + box(0.62 - j * 0.05, 0.03, 0.25, P['lapis']).t(0, j * 0.06, -0.1)
    mask = mask + nemes + box(0.05, 0.14, 0.05, P['lapis']).t(0, -0.06, 0.12) + cone(0.03, 0.1, 4, P['gold'], 'gold').t(0, 0.4, 0.12)
    for sx in (-1, 1): mask = mask + box(0.07, 0.025, 0.02, P['basalt']).t(sx * 0.07, 0.24, 0.14)
    collar = torus(0.22, 0.06, 12, 3, P['tuerkis']).s(1, 0.4, 0.8).t(0, -0.08, 0)
    a.part((mask + collar).t(0, 1.25, 0), (0, 1.25, 0), Motion('starr', spin=1, bob=0.04, bob_c=3))
    return a


@asset
def insignien():
    a = Asset('SG_Insignien', 'Krummstab und Geißel', G, 'Gekreuzte Herrscherinsignien auf einem Ständer, 1,6 m; die Insignien glühen auf')
    a.add(box(0.8, 0.12, 0.5, P['basalt']) + box(0.1, 1.0, 0.1, P['gold2'], 'gold').t(0, 0.1, 0) + box(0.6, 0.08, 0.1, P['gold2'], 'gold').t(0, 1.0, 0))
    crook = tube([(0, 0, 0), (0, 1.0, 0), (0.1, 1.15, 0), (0.22, 1.1, 0), (0.22, 0.98, 0)], 0.035, 5, P['gold'], 'gold')
    for k in range(8): crook = crook + lathe([(0.04, 0), (0.04, 0.05)], 5, P['lapis'], cap0=False, cap1=False).t(0, 0.1 + k * 0.11, 0)
    flail = tube([(0, 0, 0), (0, 0.9, 0)], 0.035, 5, P['gold'], 'gold')
    for k in range(3): flail = flail + cyl(0.02, 0.35, 4, col=P['lapis']).r(0, 0, 160 + k * 15).t(0, 0.92, 0)
    m = crook.r(0, 0, 25).t(0.2, 0.55, 0.06) + flail.r(0, 0, -25).t(-0.2, 0.55, 0.06)
    a.part(m, (0, 1.0, 0.06), pulse(0.03, 3))
    return a


@asset
def ankh():
    a = Asset('SG_Ankh', 'Schwebendes Ankh', G, 'Großes goldenes Ankh über einem Sockel, 2,6 m; es dreht sich und schwebt')
    a.add(pedestal(0.8, 0.8) + ring_glyphs())
    ank = torus(0.28, 0.07, 12, 5, P['gold'], 'gold').r(90, 0, 0).s(0.8, 1.15, 1).t(0, 0.4, 0) + box(0.13, 0.65, 0.13, P['gold'], 'gold').t(0, -0.6, 0) + box(0.75, 0.13, 0.13, P['gold'], 'gold').t(0, -0.02, 0)
    ank = ank + ico(0.08, 0, P['tuerkis'], 'magic').t(0, 0.08, 0.08)
    a.part(ank.t(0, 1.7, 0), (0, 1.7, 0), Motion('starr', spin=1, bob=0.1, bob_c=2))
    return a


def ring_glyphs(r=0.48, y=0.82):
    m = M()
    for k in range(6): m = m + glyph(k, 0.12, 0.012, P['tuerkis'], 'magic').r(-90, 0, 0).t(0, y, r).r(0, k * 60, 0)
    return m


@asset
def skarabaeus():
    a = Asset('SG_Skarabaeus', 'Skarabäus-Idol', G, 'Großer Skarabäus aus Lapis und Gold, der die Sonnenscheibe hält, 2,4 m; die Sonne dreht sich, die Flügel zittern')
    a.add(pedestal(0.9, 1.4))
    body = ico(0.6, 1, P['lapis']).s(1, 0.6, 1.3).t(0, 1.3, 0) + ico(0.3, 1, P['lapis2']).s(1.2, 0.6, 0.8).t(0, 1.25, 0.75)
    body = body + box(0.04, 0.1, 1.2, P['gold'], 'gold').t(0, 1.6, 0)
    for sx in (-1, 1):
        for k in range(3): body = body + tube([(sx * 0.4, 1.1, -0.3 + k * 0.35), (sx * 0.75, 1.05, -0.4 + k * 0.4), (sx * 0.8, 0.9, -0.45 + k * 0.45)], 0.04, 4, P['gold2'], 'gold')
    for sx in (-1, 1): body = body + tube([(sx * 0.15, 1.35, 0.95), (sx * 0.2, 1.6, 1.0), (sx * 0.1, 1.9, 0.9)], 0.05, 4, P['gold2'], 'gold')
    a.add(body)
    sun = ico(0.35, 1, P['sonne'], 'sun') + torus(0.38, 0.04, 12, 3, P['gold'], 'gold')
    a.part(sun.t(0, 2.15, 0.85), (0, 2.15, 0.85), spin(1, axis=(0, 0, 1)))
    for sx in (-1, 1):
        w = extrude([(0, 0), (0.8, 0.1), (0.7, -0.5), (0, -0.2)], 0.03, P['tuerkis']).r(0, 0, 0)
        w = w + extrude([(0.05, -0.05), (0.7, 0.05), (0.62, -0.38), (0.05, -0.18)], 0.035, P['gold'], 'gold').t(0, 0, 0.01)
        a.part(w.s(sx, 1, 1).r(-20, 0, 0).t(sx * 0.45, 1.55, -0.2), (sx * 0.45, 1.55, -0.2), swing(5, 12, axis=(0, 0, 1)))
    return a


@asset
def horusauge():
    a = Asset('SG_HorusAuge', 'Schwebendes Horusauge', G, 'Leuchtendes Udjat-Auge über einer Feuerschale, 2,4 m; es pulsiert und schwebt')
    a.add(lathe([(0.15, 0), (0.12, 0.6), (0.45, 0.75), (0.5, 0.85)], 8, P['gold2'], 'gold', cap1=False) + disc(0.45, 8, P['glut'], 'warm', 0.82))
    eye = torus(0.4, 0.05, 14, 3, P['magie'], 'magic').r(90, 0, 0).s(1.5, 0.7, 1) + disc(0.15, 10, P['magie'], 'magic').r(90, 0, 0)
    eye = eye + box(0.06, 0.45, 0.05, P['magie'], 'magic').t(0.05, -0.55, 0) + tube([(-0.2, -0.25, 0), (-0.4, -0.55, 0), (-0.2, -0.62, 0)], 0.04, 4, P['magie'], 'magic')
    eye = eye + box(0.7, 0.05, 0.05, P['magie'], 'magic').t(0, 0.38, 0).r(0, 0, -6)
    a.part(eye.t(0, 1.8, 0), (0, 1.8, 0), Motion('starr', bob=0.1, bob_c=2, smin=0.93, smax=1.07, s_c=4))
    return a


@asset
def schluessel():
    a = Asset('SG_Schluessel', 'Skarabäus-Schlüssel', G, 'Schlüssel zur Grabkammer mit Skarabäus-Griff, 0,9 m; er schwebt und dreht sich')
    k = ico(0.09, 1, P['lapis']).s(1, 1.3, 0.5).t(0, 0.62, 0) + torus(0.16, 0.025, 10, 3, P['gold'], 'gold').r(90, 0, 0).t(0, 0.62, 0)
    k = k + cyl(0.035, 0.5, 6, col=P['gold'], mat='gold').t(0, 0.05, 0) + box(0.16, 0.06, 0.04, P['gold'], 'gold').t(0.07, 0.08, 0) + box(0.12, 0.05, 0.04, P['gold'], 'gold').t(0.06, 0.18, 0)
    k = k + ico(0.04, 0, P['tuerkis'], 'magic').t(0, 0.66, 0.12)
    a.part(k.t(0, 0.4, 0), (0, 0.75, 0), Motion('starr', spin=2, bob=0.06, bob_c=3))
    return a


@asset
def salbgefaesse():
    a = Asset('SG_Salbgefaesse', 'Salbgefäße', G, 'Alabastergefäße mit Salben und Ölen auf einem Tablett, 0,6 m; ein Gefäß leuchtet heilend')
    m = box(0.9, 0.04, 0.5, P['gold2'], 'gold')
    for i, (x, z, h) in enumerate([(-0.3, 0, 0.32), (0, 0.1, 0.24), (0.28, -0.05, 0.36), (-0.05, -0.15, 0.16)]):
        m = m + lathe([(0.0, 0), (0.07, 0.02), (0.09, h * 0.6), (0.04, h * 0.85), (0.06, h)], 7, P['weiss'] if i % 2 else P['kalk']).t(x, 0.04, z)
    a.add(m)
    glow = lathe([(0.0, 0), (0.06, 0.02), (0.07, 0.1), (0.0, 0.12)], 7, P['magie'], 'magic').t(0.28, 0.32, -0.05)
    a.part(glow, (0.28, 0.36, -0.05), pulse(0.15, 3))
    a.part(ico(0.02, 0, P['magieh'], 'magic').t(0.28, 0.42, -0.05), (0.28, 0.42, -0.05), sparks(0.5, 6))
    return a


@asset
def kelch():
    a = Asset('SG_Kelch', 'Lotuskelch', G, 'Goldener Lotuskelch mit leuchtendem Trank auf Sockel, 1,4 m')
    a.add(pedestal(1.0, 0.5))
    cup = lathe([(0.15, 0), (0.05, 0.04), (0.04, 0.2), (0.15, 0.3), (0.22, 0.45)], 8, P['gold'], 'gold', cap1=False)
    for k in range(8): cup = cup + extrude([(0, 0), (0.06, 0.1), (0, 0.2), (-0.06, 0.1)], 0.01, P['tuerkis']).r(-15, 0, 0).t(0, 0.25, 0.17).r(0, k * 45, 0)
    a.add(cup.t(0, 1.0, 0))
    a.part(disc(0.2, 8, P['magie'], 'magic', 0).t(0, 1.42, 0), (0, 1.42, 0), pulse(0.08, 4))
    a.part(ico(0.025, 0, P['magieh'], 'magic').t(0, 1.45, 0), (0, 1.45, 0), sparks(0.6, 6))
    return a


@asset
def schmuck():
    a = Asset('SG_Schmuck', 'Schmuckständer', G, 'Ständer mit Halskragen, Ketten und Armreifen, 1,7 m; die Ketten schaukeln');
    m = box(0.7, 0.1, 0.4, P['holz2']) + cyl(0.04, 1.5, 6, col=P['gold2'], mat='gold') + box(1.0, 0.06, 0.06, P['gold2'], 'gold').t(0, 1.5, 0)
    m = m + torus(0.25, 0.08, 14, 3, P['tuerkis']).s(1, 0.4, 0.8).t(0, 1.25, 0.05) + torus(0.25, 0.03, 14, 3, P['gold'], 'gold').s(1.1, 0.45, 0.85).t(0, 1.27, 0.05)
    for sx in (-1, 1): m = m + torus(0.08, 0.025, 8, 3, P['gold'], 'gold').t(sx * 0.25, 0.12, 0.05)
    a.add(m)
    for i, sx in enumerate((-1, 1)):
        ch = M()
        for k in range(6): ch = ch + ico(0.025, 0, [P['gold'], P['lapis'], P['rot']][k % 3], 'gold' if k % 3 == 0 else 'solid').t(0.12 * np.sin(k / 5 * np.pi), -0.05 - 0.4 * np.sin(k / 5 * np.pi) * 0.6, 0)
        ch = ch + crystal(0.04, 0.12, 6, 0.4, 0.4, P['tuerkis'], 'magic').r(180, 0, 0).t(0.06, -0.3, 0)
        a.part(ch.t(sx * 0.42, 1.5, 0), (sx * 0.42, 1.5, 0), swing(8, 2, axis=(1, 0, 0), ph=i * 0.5))
    return a


@asset
def bastet():
    a = Asset('SG_Bastet', 'Bastet-Statue', G, 'Sitzende Katze Bastet aus Basalt mit Goldschmuck, 1,8 m; die Augen glühen, der Schwanz zuckt')
    m = box(0.9, 0.3, 1.2, P['stein3']) + glyph_band(0.8, 0.2, 3, 620, P['gold'], 'gold').t(0, 0.15, 0.61)
    cat = ico(0.35, 1, P['basalt']).s(0.8, 1.4, 1.0).t(0, 0.8, -0.05) + ico(0.2, 1, P['basalt']).t(0, 1.4, 0.12)
    cat = cat + box(0.12, 0.5, 0.15, P['basalt']).t(-0.12, 0.3, 0.3) + box(0.12, 0.5, 0.15, P['basalt']).t(0.12, 0.3, 0.3)
    for sx in (-1, 1): cat = cat + cone(0.07, 0.18, 4, P['basalt']).r(0, 0, sx * -10).t(sx * 0.1, 1.52, 0.1)
    cat = cat + torus(0.18, 0.035, 12, 3, P['gold'], 'gold').t(0, 1.2, 0.05) + torus(0.03, 0.01, 6, 3, P['gold'], 'gold').r(0, 90, 0).t(0.17, 1.4, 0.12)
    a.add(m + cat.t(0, 0.3, 0))
    eyes = box(0.05, 0.03, 0.02, P['magie'], 'magic').t(-0.07, 1.73, 0.3) + box(0.05, 0.03, 0.02, P['magie'], 'magic').t(0.07, 1.73, 0.3)
    a.part(eyes, (0, 1.73, 0.3), pulse(0.3, 2))
    tail = tube([(0, 0, 0), (0.25, -0.05, 0.1), (0.35, 0.05, 0.35), (0.25, 0.1, 0.5)], 0.04, 4, P['basalt'], r_end=0.02)
    a.part(tail.t(0, 0.45, -0.35), (0, 0.45, -0.35), swing(12, 4, axis=(0, 1, 0)))
    return a


@asset
def siegelstein():
    a = Asset('SG_Siegelstein', 'Sonnensiegel', G, 'Siegelstein mit kreisenden Goldringen und Sonnenkern, 3,6 m; verschließt ein Tor oder die Pyramide');
    m = box(1.6, 0.4, 1.6, P['stein3']) + lathe([(0.6, 0.4), (0.45, 2.6)], 4, P['kalk'], phase=0.5) + lathe([(0.45, 2.6), (0, 3.0)], 4, P['gold'], 'gold', phase=0.5)
    for f in range(4):
        for j in range(3): m = m + glyph(f * 3 + j + 30, 0.3, 0.03, P['tuerkis'], 'magic').t(0, 0.9 + j * 0.55, 0.55 - j * 0.04).r(0, f * 90 + 45, 0)
    a.add(m)
    r1 = torus(1.1, 0.06, 20, 4, P['gold'], 'gold')
    for k in range(6): r1 = r1 + glyph(k, 0.25, 0.025, P['gold'], 'gold').t(0, 0, 1.1).r(0, k * 60, 0)
    a.part(r1.r(15, 0, 0).t(0, 1.8, 0), (0, 1.8, 0), spin(1))
    a.part(ico(0.25, 1, P['sonne'], 'sun').t(0, 3.4, 0), (0, 3.4, 0), Motion('starr', bob=0.12, bob_c=2, smin=0.9, smax=1.1, s_c=4))
    return a


@asset
def portal():
    a = Asset('SG_Portal', 'Sonnenportal', G, 'Rückkehrportal aus zwei Obelisken und einem Ring mit Sandwirbel, Durchgang 3 m; erscheint nach dem Sieg')
    m = box(5.2, 0.4, 1.6, P['stein3']) + box(4.6, 0.3, 1.3, P['kalk']).t(0, 0.4, 0)
    for sx in (-1, 1):
        m = m + lathe([(0.35, 0.7), (0.25, 4.6)], 4, P['kalk'], phase=0.5).t(sx * 2.1, 0, 0) + lathe([(0.25, 4.6), (0, 5.1)], 4, P['gold'], 'gold', phase=0.5).t(sx * 2.1, 0, 0)
    ring = torus(1.6, 0.18, 24, 5, P['gold'], 'gold').r(90, 0, 0)
    for k in range(12): ring = ring + glyph(k, 0.3, 0.03, P['lapis']).t(0, 1.62, 0.18).r(0, 0, k * 30)
    m = m + ring.t(0, 2.3, 0)
    a.add(m)
    sw = M()
    for k in range(4): sw = sw + torus(0.35 + k * 0.32, 0.05, 18, 3, P['duene'] if k % 2 else P['magie'], 'sand' if k % 2 else 'magic', arc=260).r(90, 0, 0).r(0, 0, k * 90)
    sw = sw + disc(1.45, 18, P['sand3'], 'magic').r(90, 0, 0).t(0, 0, -0.02)
    a.part(sw.t(0, 2.3, 0), (0, 2.3, 0), spin(-2, axis=(0, 0, 1)))
    return a


@asset
def sonnenkreis():
    a = Asset('SG_Sonnenkreis', 'Sonnenkreis', G, 'Leuchtendes Bodenmosaik, Durchmesser 5 m; die Ringe drehen sich gegenläufig')
    base = disc(2.6, 24, P['stein3'], 'solid', 0.01) + torus(2.5, 0.08, 32, 3, P['gold'], 'gold').s(1, 0.5, 1).t(0, 0.04, 0)
    a.add(base)
    r1 = torus(2.2, 0.04, 36, 3, P['sonne'], 'sun').s(1, 0.3, 1)
    for k in range(12): r1 = r1 + glyph(k, 0.4, 0.04, P['sonne'], 'sun').r(-90, 0, 0).t(0, 0, 1.9).r(0, k * 30, 0)
    r2 = torus(1.2, 0.03, 28, 3, P['magie'], 'magic').s(1, 0.3, 1)
    for k in range(8): r2 = r2 + box(0.06, 0.02, 1.1, P['gold'], 'gold').t(0, 0, 0.55).r(0, k * 45, 0)
    r2 = r2 + disc(0.35, 12, P['sonne'], 'sun', 0.01)
    a.part(r1.t(0, 0.05, 0), (0, 0.05, 0), spin(1))
    a.part(r2.t(0, 0.06, 0), (0, 0.06, 0), spin(-2))
    return a


@asset
def sternkarte():
    a = Asset('SG_Sternkarte', 'Sternenuhr', G, 'Astronomische Scheibe mit Tierkreis-Figuren an der Wand, Durchmesser 3 m (Vorderseite +Z); sie dreht sich langsam')
    a.add(box(0.8, 0.8, 0.3, P['stein2']).t(0, 1.2, -0.2))
    d = disc(1.5, 24, P['lapis2']).r(90, 0, 0) + torus(1.5, 0.08, 24, 4, P['gold'], 'gold').r(90, 0, 0) + torus(0.9, 0.03, 18, 3, P['gold'], 'gold').r(90, 0, 0)
    rng = np.random.default_rng(3)
    for k in range(30):
        r = rng.uniform(0.3, 1.4); ang = rng.uniform(0, 6.28)
        d = d + ico(0.025, 0, P['gold3'], 'sun').t(np.cos(ang) * r, np.sin(ang) * r, 0.03)
    for k in range(12): d = d + glyph(k + 40, 0.22, 0.02, P['gold'], 'gold').t(0, 1.2, 0.03).r(0, 0, k * 30)
    d = d + disc(0.25, 12, P['sonne'], 'sun').r(90, 0, 0).t(0, 0, 0.04)
    a.part(d.t(0, 1.6, 0), (0, 1.6, 0), spin(1, axis=(0, 0, 1)))
    return a


@asset
def gong():
    a = Asset('SG_Gong', 'Tempelgong', G, 'Bronzegong in einem Rahmen mit Schakalköpfen, 2,6 m; der Gong schwingt nach');
    m = M()
    for sx in (-1, 1): m = m + box(0.18, 2.4, 0.18, P['holz2']).t(sx * 0.9, 0, 0) + ico(0.15, 0, P['schwarz']).s(1, 1, 1.4).t(sx * 0.9, 2.5, 0.05) + cone(0.04, 0.14, 3, P['schwarz']).t(sx * 0.9 + 0.04, 2.6, 0)
    m = m + box(2.0, 0.15, 0.2, P['holz']).t(0, 2.3, 0) + box(1.0, 0.1, 0.6, P['stein3'])
    a.add(m)
    g = cyl(0.65, 0.06, 16, col=P['gold2'], mat='gold').r(90, 0, 0).t(0, 0, -0.03) + torus(0.6, 0.04, 16, 3, P['gold'], 'gold').r(90, 0, 0) + disc(0.18, 10, P['gold3'], 'gold').r(90, 0, 0).t(0, 0, 0.035)
    g = g + cyl(0.01, 0.4, 3, col=P['leinen2']).t(-0.4, 0.6, 0) + cyl(0.01, 0.4, 3, col=P['leinen2']).t(0.4, 0.6, 0)
    a.part(g.t(0, 1.3, 0), (0, 2.3, 0), swing(4, 3, axis=(1, 0, 0)))
    return a


