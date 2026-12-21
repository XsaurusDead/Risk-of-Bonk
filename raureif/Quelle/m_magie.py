"""Gruppe 5: Magie, Runen und Beute."""
from common import *
from asset import *
from reg import asset
G = 'Magie und Beute'


def rune_glyph(seed, s=0.3, th=0.05, col=None):
    """Einfache Runenzeichen aus Strichen (zufällig, aber fest je Seed)."""
    rng = np.random.default_rng(seed); out = M()
    out = out + box(th, s, th, col or P['rune'], 'rune', center_y=True)
    for k in range(rng.integers(1, 3)):
        ang = rng.choice([35, -35, 55, -55]); y = rng.uniform(-0.3, 0.3) * s
        out = out + box(th, s * 0.5, th, col or P['rune'], 'rune', center_y=True).r(0, 0, ang).t(np.sign(ang) * s * 0.12, y, 0)
    return out


@asset
def runenstein():
    a = Asset('RF_Runenstein', 'Runenstein', G, 'Menhir für den Steinkreis mit pulsierender Rune, 3,2 m', dur=6)
    m = lathe([(0.7, 0), (0.62, 1.2), (0.45, 2.7), (0.2, 3.2)], 5, P['fels'], phase=0.2).s(1, 1, 0.6).jitter(0.08, 3).vary(0.08, 2)
    m.grad(P['fels2'], P['fels3'], lo=0, hi=3.2)
    m.snow(0.55, P['schnee'], 'snow', 0.3)
    m = m + blob(0.9, 1, 0.25, 0.15, 3, P['schnee'], 'snow')
    a.add(m)
    g = rune_glyph(5, 0.7, 0.07).t(0, 1.8, 0.4) + rune_glyph(9, 0.4, 0.05).t(0, 1.1, 0.42)
    a.part(g, (0, 1.5, 0.4), pulse(0.06, 3), 'pulsieren')
    return a


@asset
def runenkreis():
    a = Asset('RF_Runenkreis', 'Runenkreis', G, 'Leuchtender Bodenkreis, Durchmesser 5 m. Die Ringe drehen gegenläufig', dur=12)
    base = disc(2.6, 24, P['stein3'], 'solid', 0.0).t(0, 0.01, 0) + torus(2.5, 0.08, 32, 3, P['stein']).s(1, 0.5, 1).t(0, 0.04, 0)
    a.add(base)
    r1 = torus(2.25, 0.035, 40, 3, P['rune'], 'rune').s(1, 0.3, 1)
    for k in range(12): r1 = r1 + rune_glyph(k + 20, 0.32, 0.04).r(-90, 0, 0).t(0, 0.0, 2.0).r(0, k * 30, 0)
    r2 = torus(1.4, 0.03, 30, 3, P['rune'], 'rune').s(1, 0.3, 1)
    for k in range(6): r2 = r2 + box(0.06, 0.02, 1.35, P['runeh'], 'rune').t(0, 0, 0.68).r(0, k * 60, 0)
    a.part(r1.t(0, 0.06, 0), (0, 0.06, 0), spin((0, 1, 0), 1), 'drehen')
    a.part(r2.t(0, 0.07, 0), (0, 0.07, 0), spin((0, 1, 0), -2), 'drehen')
    return a


@asset
def frostaltar():
    a = Asset('RF_Frostaltar', 'Frostaltar', G, 'Opferaltar mit schwebender Eiskugel, 2,4 m', dur=8)
    m = box(2.2, 0.3, 1.4, P['stein3']).vary(0.05) + box(1.8, 0.9, 1.0, P['stein']).t(0, 0.3, 0).vary(0.05, 2) + box(2.1, 0.2, 1.3, P['weiss']).t(0, 1.2, 0)
    for sx in (-1, 1):
        m = m + crystal(0.16, 1.1, 6, 0.4, 0.1, P['eis2'], 'ice').r(0, 0, sx * -15).t(sx * 0.95, 1.35, -0.3)
    m = m + rune_glyph(3, 0.45, 0.06).t(0, 0.75, 0.52) + box(1.2, 0.05, 0.05, P['gold'], 'gold').t(0, 1.05, 0.52)
    m.snow(0.75, P['schnee'], 'snow', 0.2)
    a.add(m)
    orb = ico(0.28, 1, P['eis2'], 'ice') + ico(0.16, 1, P['rune'], 'rune')
    a.part(orb.t(0, 2.0, 0), (0, 2.0, 0), combo(bob(0.12, 2), spin((0, 1, 0), 1)), 'schweben')
    return a


@asset
def schwebekristall():
    a = Asset('RF_Schwebekristall', 'Schwebekristall', G, 'Über einem Sockel schwebender, kreisender Großkristall, 4 m', dur=8)
    ped = lathe([(1.0, 0), (1.0, 0.25), (0.7, 0.4), (0.6, 0.9), (0.85, 1.05)], 6, P['stein']).vary(0.05, 2)
    ped = ped + torus(0.75, 0.05, 12, 3, P['gold'], 'gold').t(0, 1.05, 0)
    a.add(snow_on(ped, 0.8))
    cr = crystal(0.5, 2.2, 6, 0.3, 0.3, P['eis2'], 'ice') + crystal(0.25, 2.0, 6, 0.3, 0.3, P['rune'], 'rune').t(0, 0.1, 0)
    a.part(cr.t(0, 1.7, 0), (0, 2.6, 0), combo(spin((0, 1, 0), 1), bob(0.15, 2)), 'schweben')
    sats = M()
    for k in range(3): sats = sats + crystal(0.1, 0.4, 5, 0.4, 0.4, P['eis2'], 'ice').t(0, -0.2, 1.1).r(0, k * 120, 0)
    a.part(sats.t(0, 2.6, 0), (0, 2.6, 0), spin((0, 1, 0), -2), 'kreisen')
    return a


@asset
def eisspiegel():
    a = Asset('RF_Eisspiegel', 'Eisspiegel', G, 'Magischer Spiegel aus geschliffenem Eis, 2,6 m. Die Oberfläche schimmert', dur=6)
    fr = M()
    pts = [(np.sin(t) * 0.8, 1.45 + np.cos(t) * 1.1) for t in np.linspace(0, 2 * np.pi, 17)[:-1]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = np.hypot(x1 - x0, y1 - y0)
        fr = fr + box(L + 0.05, 0.14, 0.18, P['gold'], 'gold', center_y=True).r(0, 0, np.degrees(np.arctan2(y1 - y0, x1 - x0))).t((x0 + x1) / 2, (y0 + y1) / 2, 0)
    fr = fr + crystal(0.12, 0.6, 5, 0.4, 0.2, P['eis2'], 'ice').t(0, 2.55, 0)
    for sx in (-1, 1): fr = fr + tube([(sx * 0.5, 0, -0.3), (sx * 0.6, 0.6, -0.15), (sx * 0.75, 1.2, 0)], 0.06, 5, P['gold'], 'gold')
    fr = fr + box(1.4, 0.15, 0.7, P['stein3'])
    a.add(fr)
    glass = extrude(pts, 0.04, P['eis2'], 'ice')
    shine = extrude([(-0.5, 1.0), (-0.3, 1.0), (0.3, 2.0), (0.1, 2.0)], 0.02, '#ffffff', 'rune').t(0, 0, 0.03)
    a.add(glass)
    a.part(shine, (0, 1.45, 0), lambda t, d: {'t': np.array([1.2 * np.sin(2 * np.pi * t / d) * 0.5, 0, 0]), 's': np.array([1, 0.9, 1])}, 'schimmern')
    return a


@asset
def glocke():
    a = Asset('RF_Glocke', 'Eisglocke', G, 'Glocke aus Eis im Holzgestell, 3,4 m. Schwingt leise', dur=6)
    m = M()
    for sx in (-1, 1):
        m = m + box(0.25, 3.2, 0.25, P['holz2']).t(sx * 1.0, 0, 0).vary(0.08, sx + 2) + box(0.2, 1.4, 0.2, P['holz']).r(0, 0, sx * 30).t(sx * 1.25, 0, 0)
    m = m + box(2.6, 0.3, 0.35, P['holz']).t(0, 3.1, 0) + extrude([(-1.6, 0), (1.6, 0), (0, 0.8)], 1.0, P['holz3']).t(0, 3.4, 0)
    m.snow(0.6, P['schnee'], 'snow', 0.2)
    a.add(m)
    bell = lathe([(0.75, -1.4), (0.68, -1.25), (0.5, -0.9), (0.42, -0.35), (0.3, -0.1), (0, 0)], 10, P['eis2'], 'ice', cap0=False).vary(0.05, 2)
    bell = bell + lathe([(0.7, -1.38), (0.6, -1.3)], 10, P['eis3'], 'ice', cap0=False, cap1=False) + ico(0.14, 0, P['eistief'], 'ice').t(0, -1.25, 0) + box(0.15, 0.2, 0.15, P['metall2']).t(0, -0.05, 0)
    a.part(bell.t(0, 3.05, 0), (0, 3.05, 0), swing((0, 0, 1), 9, 2), 'schwingen')
    return a


@asset
def kronleuchter():
    a = Asset('RF_Kronleuchter', 'Eiskronleuchter', G, 'Hängender Kronleuchter aus Eiskristallen, Ursprung oben (Aufhängung), 2,8 m', dur=10)
    m = cyl(0.03, 1.2, 4, col=P['gold'], mat='gold').t(0, -1.2, 0)
    m = m + torus(1.0, 0.06, 16, 4, P['gold'], 'gold').t(0, -1.6, 0) + torus(0.55, 0.05, 12, 4, P['gold'], 'gold').t(0, -1.25, 0)
    for k in range(8):
        m = m + tube([(0, -1.2, 0), (0.5, -1.35, 0), (1.0, -1.6, 0)], 0.025, 4, P['gold'], 'gold').r(0, k * 45, 0)
        m = m + lathe([(0.06, 0), (0.05, -0.45), (0, -0.7)], 5, P['eis2'], 'ice').t(0, -1.63, 1.0).r(0, k * 45 + 22, 0)
        m = m + lathe([(0.04, 0), (0, -0.4)], 4, P['eis2'], 'ice').t(0, -1.28, 0.55).r(0, k * 45, 0)
    m = m + lathe([(0.2, 0), (0.12, -0.6), (0, -1.2)], 6, P['eis2'], 'ice').t(0, -1.6, 0)
    flames = M()
    for k in range(8):
        flames = flames + cyl(0.05, 0.12, 5, col='#ffffff').t(0, -1.55, 1.0).r(0, k * 45, 0) + lathe([(0.05, 0), (0, 0.18)], 5, P['frostflamme'], 'rune').t(0, -1.43, 1.0).r(0, k * 45, 0)
    a.part(m + flames, (0, 0, 0), swing((0, 1, 0), 6, 1), 'drehen')
    return a


@asset
def frostfackel():
    a = Asset('RF_Frostfackel', 'Frostfackel', G, 'Wandfackel mit eisblauer Flamme, Ursprung an der Wand (Vorderseite +Z)', dur=4)
    m = box(0.25, 0.4, 0.05, P['metall2']).t(0, -0.2, 0.02) + tube([(0, 0, 0.05), (0, 0.1, 0.25), (0, 0.35, 0.35)], 0.03, 4, P['metall2'])
    m = m + lathe([(0.06, 0.2), (0.12, 0.45), (0.14, 0.55)], 6, P['metall2'], cap1=False).t(0, 0, 0.36)
    m = m + disc(0.12, 6, '#25405a', 'solid', 0.5).t(0, 0, 0.36)
    a.add(m)
    for i, (h, r, c) in enumerate([(0.55, 0.13, P['rune']), (0.35, 0.07, P['runeh'])]):
        fl = lathe([(r, 0), (r * 0.8, h * 0.4), (0, h)], 5, c, 'rune', phase=i * 0.3)
        a.part(fl.t(0, 0.52, 0.36), (0, 0.52, 0.36), flicker(0.2, (6, 9, 15), i), 'flackern')
    return a


@asset
def kerzen():
    a = Asset('RF_Kerzen', 'Kerzengruppe', G, 'Kerzen mit Wachsfluss und Frostflammen auf einem Eisblock, 0,8 m', dur=4)
    m = box(0.8, 0.25, 0.5, P['eis3'], 'ice').jitter(0.03, 2)
    tips = []
    for i, (x, z, h) in enumerate([(-0.25, 0.05, 0.45), (0, -0.05, 0.6), (0.22, 0.08, 0.35), (0.1, 0.15, 0.25)]):
        m = m + cyl(0.05, h, 6, col='#f2ead8').t(x, 0.25, z) + lathe([(0.065, 0.02), (0.06, -0.08)], 6, '#e6dcc4', cap0=False).t(x, 0.25 + h, z)
        tips.append((x, 0.25 + h + 0.02, z))
    a.add(m)
    for i, (x, y, z) in enumerate(tips):
        fl = lathe([(0.03, 0), (0.025, 0.05), (0, 0.13)], 4, P['frostflamme'], 'rune').t(x, y, z)
        a.part(fl, (x, y, z), flicker(0.25, (7, 11, 16), i), 'flackern')
    return a


@asset
def truhe():
    a = Asset('RF_Truhe', 'Frosttruhe', G, 'Schatztruhe mit Eisbeschlägen, 1,2 m. Clip Idle: Runen glimmen; Deckel als eigener Knoten (Drehpunkt hinten oben)', dur=6)
    body = box(1.2, 0.6, 0.75, P['holz']).vary(0.08, 2)
    for sx in (-1, 0, 1): body = body + box(0.1, 0.62, 0.77, P['eis3'], 'ice').t(sx * 0.5, 0, 0)
    body = body + box(0.2, 0.25, 0.05, P['gold'], 'gold').t(0, 0.35, 0.39) + box(0.08, 0.1, 0.03, P['dunkel']).t(0, 0.4, 0.42)
    a.add(body)
    lid = cyl(0.375, 1.2, 8, col=P['holz3']).r(0, 0, 90).t(0.6, 0.6, 0).vary(0.08, 4)
    lid.V[:, 1] = np.maximum(lid.V[:, 1], 0.6)
    for sx in (-1, 0, 1): 
        band = cyl(0.385, 0.1, 8, col=P['eis3'], mat='ice').r(0, 0, 90).t(sx * 0.5 + 0.05, 0.6, 0); band.V[:, 1] = np.maximum(band.V[:, 1], 0.6); lid = lid + band
    lid = lid + crystal(0.07, 0.25, 5, 0.4, 0.3, P['rune'], 'rune').r(-90, 0, 0).t(0, 0.8, 0.35)
    lid = lid + blob(0.5, 1, 0.25, 0.1, 3, P['schnee'], 'snow').s(1.1, 1, 0.65).t(0, 0.93, 0)
    a.part(lid, (0, 0.6, -0.375), lambda t, d: {'r': quat_axis((1, 0, 0), -np.radians(2) * max(0, np.sin(2 * np.pi * t / d * 2)) ** 8)}, 'deckel', {'oeffnen': 'Drehung um X, bis -100 Grad'})
    return a


@asset
def schluessel():
    a = Asset('RF_Schluessel', 'Eisschlüssel', G, 'Großer Schlüssel aus Eis und Gold (Torschlüssel), 0,9 m. Dreht und schwebt', dur=6)
    k = torus(0.18, 0.04, 10, 4, P['gold'], 'gold').r(90, 0, 0).t(0, 0.62, 0)
    k = k + crystal(0.09, 0.25, 6, 0.4, 0.4, P['rune'], 'rune').r(90, 0, 0).t(0, 0.62, -0.12)
    k = k + cyl(0.035, 0.5, 6, col=P['eis2'], mat='ice').t(0, 0.0, 0) + box(0.16, 0.06, 0.04, P['eis2'], 'ice').t(0.07, 0.05, 0) + box(0.12, 0.05, 0.04, P['eis2'], 'ice').t(0.06, 0.15, 0)
    k = k + lathe([(0.05, 0.42), (0.08, 0.45), (0.05, 0.48)], 6, P['gold'], 'gold')
    a.part(k.t(0, 0.4, 0), (0, 0.75, 0), combo(spin((0, 1, 0), 1), bob(0.06, 2)), 'schweben')
    return a


@asset
def trank():
    a = Asset('RF_Trank', 'Frosttrank', G, 'Trankflasche mit leuchtendem Frostelixier, 0,35 m', dur=4)
    m = lathe([(0.06, 0), (0.1, 0.03), (0.11, 0.12), (0.06, 0.2), (0.035, 0.24), (0.035, 0.3)], 7, P['glas'], 'ice') + cyl(0.04, 0.05, 6, col=P['holz3']).t(0, 0.29, 0)
    a.add(m)
    liquid = lathe([(0.06, 0.01), (0.095, 0.04), (0.1, 0.11), (0.0, 0.12)], 7, P['rune'], 'rune')
    a.part(liquid, (0, 0.06, 0), pulse(0.05, 2), 'pulsieren')
    return a


@asset
def zauberbuch():
    a = Asset('RF_Zauberbuch', 'Zauberbuch auf Pult', G, 'Lesepult mit aufgeschlagenem Frostgrimoire, 1,5 m. Seiten blättern', dur=8)
    m = lathe([(0.35, 0), (0.3, 0.1), (0.1, 0.2), (0.08, 1.0), (0.2, 1.1)], 6, P['holz2']) + box(0.8, 0.06, 0.55, P['holz']).r(-20, 0, 0).t(0, 1.12, 0)
    m = m + box(0.7, 0.06, 0.48, P['stoff']).r(-20, 0, 0).t(0, 1.2, 0.02) + box(0.66, 0.04, 0.44, '#efe6cf').r(-20, 0, 0).t(0, 1.26, 0.02)
    m = m + rune_glyph(4, 0.12, 0.015).r(-110, 0, 0).t(-0.17, 1.32, 0.05) + rune_glyph(7, 0.12, 0.015).r(-110, 0, 0).t(0.17, 1.32, 0.05)
    a.add(m)
    page = box(0.31, 0.01, 0.42, '#f5eedc').t(0.155, 0, 0)
    a.part(page.r(-20, 0, 0).t(0, 1.3, 0.02), (0, 1.3, 0.02), lambda t, d: {'r': qmul(quat_axis((1, 0, 0), np.radians(-20)), qmul(quat_axis((0, 0, 1), np.pi * np.clip(((t / d * 2) % 1 - 0.3) / 0.4, 0, 1)), quat_axis((1, 0, 0), np.radians(20))))}, 'blaettern')
    motes = M()
    for k in range(4): motes = motes + ico(0.025, 0, P['runeh'], 'rune').t(np.sin(k * 1.6) * 0.2, 0.2 + k * 0.1, np.cos(k * 1.6) * 0.15)
    a.part(motes.t(0, 1.35, 0), (0, 1.35, 0), combo(spin((0, 1, 0), 2), bob(0.05, 4)), 'funkeln')
    return a


@asset
def herzkristall():
    a = Asset('RF_Herzkristall', 'Herzkristall', G, 'Pochendes Herz des Frostschlosses für die Bossarena, 5 m, mit kreisenden Splittern', dur=8)
    base = lathe([(2.0, 0), (2.0, 0.3), (1.6, 0.5), (1.4, 0.8)], 8, P['stein3']).vary(0.05, 2)
    for k in range(8): base = base + crystal(0.15, 0.9, 5, 0.4, 0.1, P['eis2'], 'ice').r(-25, 0, 0).t(0, 0.5, 1.55).r(0, k * 45, 0)
    a.add(base)
    heart = crystal(0.7, 2.8, 6, 0.35, 0.35, P['rune'], 'rune').t(0, 1.4, 0) + crystal(0.85, 2.2, 6, 0.3, 0.3, P['eis2'], 'ice').t(0, 1.6, 0).r(0, 30, 0)
    a.part(heart, (0, 2.6, 0), combo(lambda t, d: {'s': np.full(3, 1 + 0.06 * max(0, np.sin(2 * np.pi * 4 * t / d)) ** 6)}, spin((0, 1, 0), 1)), 'pochen')
    shards = M()
    for k in range(6):
        shards = shards + crystal(0.12, 0.5, 5, 0.4, 0.4, P['eis2'], 'ice').r(0, 0, 90).t(0, 0.3 * (k % 2), 1.9).r(0, k * 60, 0)
    a.part(shards.t(0, 2.6, 0), (0, 2.6, 0), spin((0, 1, 0), -1), 'kreisen')
    return a


@asset
def kette():
    a = Asset('RF_Kette', 'Hängende Kette', G, 'Kette mit Eiszapfen und Runenanhänger, Ursprung oben, 3 m. Pendelt', dur=6)
    ch = M()
    for i in range(12):
        ch = ch + torus(0.1, 0.025, 8, 3, P['metall2']).r(90 if i % 2 else 0, 90 * (i % 2), 0).t(0, -0.1 - i * 0.2, 0)
    ch = ch + crystal(0.12, 0.6, 6, 0.4, 0.4, P['rune'], 'rune').r(180, 0, 0).t(0, -2.55, 0)
    for i in (3, 6, 9): ch = ch + lathe([(0.03, 0), (0, -0.3)], 4, P['eis2'], 'ice').t(0.08, -0.1 - i * 0.2, 0)
    a.part(ch, (0, 0, 0), combo(swing((0, 0, 1), 7, 2), swing((1, 0, 0), 4, 1, 0.7)), 'pendeln')
    return a


@asset
def frostrad():
    a = Asset('RF_Frostrad', 'Frostrad', G, 'Großes Runenrad an der Mauer (Vorderseite +Z), 3,4 m. Dreht sich', dur=12)
    mount = box(0.8, 0.8, 0.4, P['stein3']).t(0, 1.4, -0.2)
    a.add(mount)
    w = torus(1.5, 0.12, 24, 4, P['gold'], 'gold').r(90, 0, 0) + torus(0.5, 0.1, 12, 4, P['gold'], 'gold').r(90, 0, 0)
    for k in range(6):
        w = w + box(0.1, 1.0, 0.08, P['gold'], 'gold').t(0, 0.5, 0).r(0, 0, k * 60)
        w = w + crystal(0.12, 0.45, 5, 0.4, 0.3, P['eis2'], 'ice').t(0, 1.6, 0).r(0, 0, k * 60 + 30)
        w = w + rune_glyph(30 + k, 0.25, 0.04).t(0, 1.05, 0.08).r(0, 0, k * 60 + 30)
    w = w + crystal(0.25, 0.6, 6, 0.4, 0.4, P['rune'], 'rune').r(90, 0, 0).t(0, 0, -0.3)
    a.part(w.t(0, 1.8, 0.1), (0, 1.8, 0.1), spin((0, 0, 1), 1), 'drehen')
    return a


@asset
def grabstein():
    a = Asset('RF_Grabstein', 'Grabstein', G, 'Verwitterter Grabstein mit Schnee und Eiskranz, 1,4 m')
    m = extrude([(-0.4, 0), (0.4, 0), (0.4, 0.9), (0.25, 1.15), (0, 1.22), (-0.25, 1.15), (-0.4, 0.9)], 0.22, P['fels3']).jitter(0.03, 2).vary(0.08)
    m = m + box(0.12, 0.45, 0.04, P['fels2']).t(0, 0.55, 0.12) + box(0.3, 0.1, 0.04, P['fels2']).t(0, 0.83, 0.12)
    m = m + rock(0.35, 0, 0.4, 0.2, 3, P['fels2']).s(1.4, 1, 1.2)
    m = m + torus(0.2, 0.05, 8, 3, P['eis2'], 'ice').r(90, 0, 0).t(0, 0.9, 0.16)
    m.snow(0.6, P['schnee'], 'snow', 0.3)
    a.add(m)
    return a


@asset
def sarkophag():
    a = Asset('RF_Sarkophag', 'Eissarkophag', G, 'Sarkophag eines Frostkönigs mit Eisdeckel und liegender Figur, 2,8 m')
    m = box(2.6, 0.8, 1.2, P['stein']).vary(0.05, 2) + box(2.8, 0.15, 1.4, P['stein3']) + box(2.7, 0.12, 1.3, P['weiss']).t(0, 0.8, 0)
    for k in range(4): m = m + rune_glyph(40 + k, 0.3, 0.04).t(-0.9 + k * 0.6, 0.4, 0.61)
    lid = box(2.5, 0.25, 1.1, P['eis'], 'ice').t(0, 0.92, 0).jitter(0.03, 4)
    fig = lathe([(0.0, 0), (0.25, 0.1), (0.3, 0.8), (0.22, 1.5), (0.12, 1.6)], 6, P['eis2'], 'ice').r(0, 0, -90).s(1, 0.4, 1).t(-0.9, 1.2, 0) + ico(0.16, 0, P['eis2'], 'ice').t(0.85, 1.25, 0)
    crown = M()
    for k in range(5): crown = crown + crystal(0.035, 0.18, 4, 0.5, 0.1, P['gold'], 'gold').r(0, 0, -90 + (k - 2) * 20).t(1.0, 1.25 + (k - 2) * 0.05, 0)
    m = m + lid + fig + crown
    m.snow(0.8, P['schnee'], 'snow', 0.2)
    a.add(m)
    return a


@asset
def schatzhaufen():
    a = Asset('RF_Schatzhaufen', 'Schatzhaufen', G, 'Goldmünzen, Edelsteine und ein Kelch im Eis, 1,6 m. Edelsteine funkeln', dur=6)
    m = lathe([(0.9, 0), (0.6, 0.25), (0.2, 0.42), (0, 0.45)], 8, P['gold'], 'gold').jitter(0.04, 2).vary(0.12, 3)
    rng = np.random.default_rng(5)
    for i in range(16):
        r = np.sqrt(rng.uniform(0, 1)) * 0.85; ang = rng.uniform(0, 6.28)
        y = 0.45 * (1 - (r / 0.9) ** 1.3) + 0.02
        m = m + cyl(0.07, 0.02, 7, col=P['gold'], mat='gold').r(rng.uniform(-30, 30), 0, rng.uniform(-30, 30)).t(np.sin(ang) * r, y, np.cos(ang) * r)
    m = m + lathe([(0.12, 0), (0.04, 0.05), (0.03, 0.25), (0.14, 0.32), (0.16, 0.45)], 7, P['gold'], 'gold', cap1=False).r(0, 0, 25).t(0.35, 0.3, 0.1)
    m = m + box(0.4, 0.15, 0.25, P['holz']).r(0, 30, 15).t(-0.55, 0.1, -0.2)
    a.add(m)
    gems = M()
    for i, (x, z, c) in enumerate([(0.1, 0.3, P['rune']), (-0.3, 0.2, P['violett']), (0.4, -0.3, P['rune']), (-0.1, -0.4, P['beere'])]):
        y = 0.45 * (1 - (np.hypot(x, z) / 0.9) ** 1.3) + 0.06
        gems = gems + crystal(0.06, 0.16, 6, 0.4, 0.4, c, 'rune' if c != P['violett'] else 'aurora').t(x, y, z)
    a.part(gems, (0, 0.3, 0), pulse(0.04, 3), 'funkeln')
    return a
