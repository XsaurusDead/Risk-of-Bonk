"""Gruppe 1: Große Pyramide und Tempel."""
from common import *
from reg import asset
from walkin import walkin_pyramid, corridor, hall_floor
G = 'Pyramide und Tempel'


def banner_cloth(W=1.2, H=3.2, col=None, emblem=None, seed=1):
    body = plane(W, H, 3, 10, col or P['lapis']).r(90, 0, 0).t(0, -H / 2, 0)
    body.V[:, 1] = np.where(body.V[:, 1] < -H + 0.5, body.V[:, 1] - (0.4 - np.abs(body.V[:, 0]) * 0.4 / (W / 2)) * (1 - (body.V[:, 1] + H) / 0.5), body.V[:, 1])
    back = body.copy().s(1, 1, -1).t(0, 0, -0.005)
    m = body + back + plane(W, 0.14, 3, 1, P['gold'], 'gold').r(90, 0, 0).t(0, -0.2, 0.01) + plane(W, 0.1, 3, 1, P['rot']).r(90, 0, 0).t(0, -0.36, 0.01)
    m = m + (emblem if emblem is not None else glyph(seed, 0.7, 0.05, P['gold'], 'gold')).t(0, -H * 0.5, 0.02)
    return m


def hang_wave(a, m, top_y, H, cyc=3):
    amp = lambda V: 0.12 * np.clip((top_y - V[:, 1]) / H, 0, 1)
    a.wave(m, lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], amp(V) * np.sin(V[:, 1] * 2.0 + V[:, 0] * 1.5)], 1),
           lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], amp(V) * np.cos(V[:, 1] * 2.0 + V[:, 0] * 1.5)], 1), cyc=cyc, kind='fahne')


@asset
def pyramide():
    a = Asset('SG_Pyramide', 'Große Pyramide', G, 'Die große, begehbare Pyramide (Maße wie L.great in layout4.js): 60 m Grundseite, 40 m hoch, Tor 4,2 × 3,3 m auf +Z, Halle innen bis 26 m von der Mitte mit blauer Sternendecke, Loch für den Bodeneinsturz bei (0, -4), r 4,6, Schacht 16 m tief. Außen Goldspitze, Bänder, Horusauge, Portal mit Pharaonen, Obelisken, Bannern und Feuerschalen')
    S, H, door, hi = 60.0, 40.0, 4.2, 26.0
    door_h = 2 * H / 24; wall_h = 3.9; h = S / 2; slope = H / h
    outer, inner = walkin_pyramid(S, H, door, hi, wall_h, door_h, P['stein'], seed=3)
    m = outer + inner
    m = m + corridor(door, door_h, hi, h + 4.0)
    m = m + hall_floor(hi, (0, -4, 4.6), 2.0, 4)
    m = m + box(door + 0.4, 0.08, h + 4.0 - hi, P['stein2']).t(0, 0, (hi + h + 4.0) / 2)
    # Schacht unter dem Loch (wird sichtbar, wenn der Boden einbricht)
    shaft = lathe([(4.7, -16), (4.6, -0.05)], 16, P['fels2'], cap0=False, cap1=False).jitter(0.15, 5)
    shaft.F = shaft.F[:, ::-1]
    m = m + shaft.t(0, 0, -4) + rock(4.4, 1, 0.3, 0.3, 6, P['fels'], 'solid').t(0, -16.2, -4)
    # Bänder und Goldmantel außen
    sl = -np.degrees(np.arctan2(H, h)) + 90
    for k, (y, c, th) in enumerate([(9.0, P['rot'], 0.7), (9.9, P['gold'], 0.4), (15.0, P['lapis'], 0.8), (15.9, P['gold'], 0.35), (21.0, P['lapis'], 0.6)]):
        s_ = S * (1 - y / H)
        for f in range(4):
            m = m + box(s_ * 0.98, th, 0.14, c, 'gold' if c == P['gold'] else 'solid').r(sl, 0, 0).t(0, y, s_ / 2 + 0.06).r(0, f * 90, 0)
            if c == P['lapis']:
                gb = glyph_band(s_ * 0.85, th * 0.75, max(3, int(s_ / 2.4)), 200 + k * 10 + f, P['gold'], 'gold').r(sl, 0, 0)
                m = m + gb.t(0, y + 0.05, s_ / 2 + 0.16).r(0, f * 90, 0)
    m = m + lathe([(S * 0.7071 * 0.3 * 1.004, H * 0.7), (S * 0.7071 * 0.1 * 1.004, H * 0.9)], 4, P['gold2'], 'gold', phase=0.5, cap0=False, cap1=False)
    eye_y = 27.0; s_eye = S * (1 - eye_y / H)
    eye = torus(1.5, 0.22, 16, 4, P['lapis']).r(90, 0, 0).s(1.5, 0.75, 1) + disc(0.55, 10, P['lapis']).r(90, 0, 0) + box(0.3, 2.0, 0.2, P['lapis']).t(0.2, -2.0, 0)
    eye = eye + tube([(-0.6, -1.0, 0), (-1.2, -2.1, 0), (-0.6, -2.5, 0)], 0.16, 5, P['lapis']) + box(4.2, 0.3, 0.2, P['lapis']).t(0, 1.4, 0).r(0, 0, -5)
    m = m + eye.t(0, 0, 0.5).r(sl, 0, 0).t(0, eye_y, s_eye / 2 + 0.2)
    # Halle innen: Hieroglyphenband, Zierleiste
    for f in range(4):
        band = glyph_band(2 * hi - 2, 0.7, 22, 400 + f * 30, P['lapis']).t(0, 2.6, hi - 0.04).r(0, f * 90 + 180, 0)
        band.F = band.F  # liegt vor der Wand
        m = m + band.r(0, 0, 0) + box(2 * hi, 0.25, 0.1, P['gold'], 'gold').t(0, 3.4, -hi + 0.06).r(0, f * 90, 0)
    rng = np.random.default_rng(12); stars = M()
    for f in range(4):
        for k in range(26):
            yy = rng.uniform(wall_h + 1.0, wall_h + hi * slope * 0.8); half = hi - (yy - wall_h) / slope
            x = rng.uniform(-half * 0.9, half * 0.9); z = half - 0.25
            stars = stars + ico(0.18, 0, P['gold3'], 'sun').s(1, 1, 0.4).t(x, yy, z).r(0, f * 90, 0)
    m = m + stars
    a.add(m)
    # Portalbau vor dem Tor (hohl entlang des Gangs)
    z0, z1 = h - 2.0, h + 4.0; zc = (z0 + z1) / 2; D = z1 - z0
    gate = box(3.2, 9.5, D, P['kalk']).t(-(door / 2 + 1.6), 0, zc) + box(3.2, 9.5, D, P['kalk']).t(door / 2 + 1.6, 0, zc)
    gate = gate + box(door, 9.5 - door_h, D, P['kalk']).t(0, door_h, zc) + box(door + 7.0, 0.6, D + 0.4, P['gold'], 'gold').t(0, 9.5, zc)
    gate.vary(0.03, 3)
    gate = gate + arch_frame(door + 0.6, door_h + 0.5, 0.4, 0.5, P['gold2'], 'gold', 4).t(0, 0, z1 + 0.05) if False else gate
    gate = gate + box(door + 0.8, 0.5, 0.5, P['gold'], 'gold').t(0, door_h, z1 + 0.05)
    for sx in (-1, 1): gate = gate + box(0.4, door_h, 0.5, P['gold2'], 'gold').t(sx * (door / 2 + 0.2), 0, z1 + 0.05)
    gate = gate + glyph_band(door + 5.5, 0.7, 9, 11, P['lapis']).t(0, 8.2, z1 + 0.02)
    for sx in (-1, 1):
        gate = gate + lotus_column(8.5, 0.55, seed=4 + sx).t(sx * (door / 2 + 2.2), 0, z1 + 0.9)
        gate = gate + glyph_band(1.8, 0.55, 3, 30 + sx, P['rot']).r(0, 0, 90).t(sx * (door / 2 + 1.6), 5.5, z1 + 0.02)
        st = box(2.4, 1.3, 2.4, P['stein2']).t(sx * 8.2, 0, z1 + 2.5) + pharaoh_figure(6.0, gold=True).t(sx * 8.2, 1.3, z1 + 2.5)
        ob = lathe([(0.65, 0.5), (0.42, 10.0)], 4, P['kalk'], phase=0.5) + box(1.9, 0.5, 1.9, P['stein3']) + lathe([(0.42, 10.0), (0, 10.9)], 4, P['gold'], 'gold', phase=0.5)
        for j in range(7): ob = ob + glyph(j + sx * 7, 0.45, 0.04, P['lapis']).t(0, 1.6 + j * 1.15, 0.63 - j * 0.03)
        gate = gate + st + ob.t(sx * 6.0, 0, z1 + 11.0)
    wings = M()
    for sx in (-1, 1):
        for k in range(4): wings = wings + extrude([(0, 0), (3.0 - k * 0.4, 0.3 - k * 0.08), (2.8 - k * 0.4, 0.6 - k * 0.1), (0, 0.35)], 0.08, [P['gold'], P['lapis'], P['rot'], P['tuerkis']][k], 'gold' if k == 0 else 'solid').t(0.6, -k * 0.25, 0).s(sx, 1, 1)
    gate = gate + wings.t(0, 7.0, z1 + 0.1)
    ramp = box(door + 4, 0.35, 12, P['kalk2']).t(0, 0, z1 + 6.0)
    for i in range(12): ramp = ramp + box(door + 4.2, 0.06, 0.2, P['stein2']).t(0, 0.35, z1 + 0.5 + i)
    a.add(gate, ramp)
    # Bewegt: Goldspitze, Sonnenscheibe am Portal, Feuerschalen, Wandfackeln innen, Banner
    tip = lathe([(S * 0.7071 * 0.1, H * 0.9), (0, H)], 4, P['gold'], 'gold', phase=0.5) + ico(1.0, 1, P['sonne'], 'sun').t(0, H + 0.6, 0)
    a.part(tip, (0, H * 0.95, 0), pulse(0.05, 3))
    sun = disc(0.9, 16, P['sonne'], 'sun').r(90, 0, 0) + torus(0.95, 0.12, 16, 4, P['gold'], 'gold').r(90, 0, 0)
    for k in range(12): sun = sun + cone(0.12, 0.5, 3, P['gold'], 'gold').r(0, 0, -90).t(1.1, 0, 0).r(0, 0, k * 30)
    a.part(sun.t(0, 7.3, z1 + 0.25), (0, 7.3, z1 + 0.25), spin(1, axis=(0, 0, 1)))
    for sx in (-1, 1):
        x, z = sx * (door / 2 + 4.2), z1 + 5.5
        bowl = lathe([(0.1, 0), (0.5, 1.2), (0.9, 1.5), (1.0, 1.7)], 8, P['gold2'], 'gold', cap1=False) + lathe([(0.35, 0), (0.45, 0.1)], 8, P['basalt'])
        a.add(bowl.t(x, 0, z), disc(0.85, 8, P['glut'], 'warm', 1.6).t(x, 0, z))
        a.part(torch_flame(0, 0, 0, 3.2).t(x, 1.6, z), (x, 1.6, z), flame(0.16, 24, ph=0.3 * sx))
        a.part(ico(0.06, 0, P['glut'], 'warm').t(x, 2.4, z), (x, 2.4, z), sparks(2.2, 8, ph=0.5 + sx * 0.2))
        cl = banner_cloth(1.6, 4.4, P['lapis'], None, 30 + sx).t(sx * (door / 2 + 1.6), 9.2, z1 + 0.06)
        hang_wave(a, cl, 9.2, 4.4, cyc=3)
    for k in range(8):   # Wandfackeln in der Halle
        f = k // 2; off = -hi * 0.5 if k % 2 == 0 else hi * 0.5
        if f == 0 and abs(off) < door: continue
        loc = np.array([off, 2.2, hi - 0.35])
        R = rotmat(0, f * 90 + 180, 0); p = R @ loc
        a.add(box(0.2, 0.4, 0.3, P['gold2'], 'gold').rm(R).t(*(R @ np.array([off, 1.9, hi - 0.15]))))
        a.part(torch_flame(0, 0, 0, 1.3).t(*p), tuple(p), flame(0.18, 24, ph=k / 8))
    return a


@asset
def pyramide_klein():
    a = Asset('SG_PyramideKlein', 'Begehbare Pyramide', G, 'Begehbare Nebenpyramide für Relikt-, Schatz- und Gruftpyramiden: gebaut für S = 24 m (H = 0,62 · S = 14,9 m, Halle bis 9,4 m von der Mitte, Tür 3 × 2,5 m auf +Z); mit S/24 gleichmäßig skalieren. Innen Sternendecke und vier Fackeln, die Goldspitze glimmt')
    S = 24.0; H = 0.62 * S; door = 3.0; hi = S / 2 - 2.6; h = S / 2
    door_h = 2 * H / 12; wall_h = 2.9
    outer, inner = walkin_pyramid(S, H, door, hi, wall_h, door_h, P['stein'], seed=7)
    m = outer + inner + corridor(door, door_h, hi, h + 1.6) + hall_floor(hi, None, 1.6, 8)
    sl = -np.degrees(np.arctan2(H, h)) + 90
    for y, c in ((4.6, P['lapis']), (5.2, P['gold'])):
        s_ = S * (1 - y / H)
        for f in range(4): m = m + box(s_ * 0.98, 0.35, 0.12, c, 'gold' if c == P['gold'] else 'solid').r(sl, 0, 0).t(0, y, s_ / 2 + 0.05).r(0, f * 90, 0)
    for f in range(4):
        m = m + glyph_band(2 * hi - 1, 0.5, 9, 420 + f * 10, P['lapis']).t(0, 1.9, hi - 0.04).r(0, f * 90 + 180, 0)
    z1 = h + 1.6
    gate = box(1.0, 4.2, 2.4, P['kalk']).t(-(door / 2 + 0.5), 0, h + 0.4) + box(1.0, 4.2, 2.4, P['kalk']).t(door / 2 + 0.5, 0, h + 0.4)
    gate = gate + box(door, 4.2 - door_h, 2.4, P['kalk']).t(0, door_h, h + 0.4) + box(door + 2.4, 0.35, 2.6, P['gold'], 'gold').t(0, 4.2, h + 0.4)
    gate = gate + glyph_band(door + 1.6, 0.45, 5, 440, P['lapis']).t(0, 3.4, z1 + 0.02)
    a.add(m, gate.vary(0.03, 9))
    tip = lathe([(S * 0.7071 * 0.12, H * 0.88), (0, H)], 4, P['gold'], 'gold', phase=0.5)
    a.part(tip, (0, H * 0.94, 0), pulse(0.06, 3))
    for k in range(4):
        R = rotmat(0, k * 90 + 45, 0); p = R @ np.array([0, 1.8, hi - 0.3]) * np.array([1.2, 1, 1.2])
        p = np.array([np.sign(p[0]) * (hi - 0.4), 1.8, np.sign(p[2]) * (hi * 0.5)]) if k < 2 else np.array([np.sign(p[0]) * (hi * 0.5), 1.8, -(hi - 0.4)])
        a.part(torch_flame(0, 0, 0, 1.0).t(*p), tuple(p), flame(0.2, 24, ph=k / 4))
    return a


def pharaoh_figure(h=2.0, gold=False, seated=False):
    """Stehende Pharaonenfigur mit Nemes-Kopftuch, Doppelkrone angedeutet, Krummstab und Geißel vor der Brust."""
    k = h / 2.0; body = P['gold'] if gold else P['kalk']; mat = 'gold' if gold else 'solid'
    m = lathe([(0.32 * k, 0), (0.3 * k, 0.2 * k), (0.28 * k, 0.9 * k), (0.34 * k, 1.2 * k), (0.42 * k, 1.45 * k), (0.3 * k, 1.55 * k)], 8, body, mat)
    m = m + box(0.62 * k, 0.6 * k, 0.32 * k, body, mat).t(0, 0.95 * k, 0) + box(0.66 * k, 0.12 * k, 0.36 * k, P['lapis']).t(0, 0.95 * k, 0)
    head = lathe([(0.0, 1.55 * k), (0.17 * k, 1.58 * k), (0.19 * k, 1.78 * k), (0.12 * k, 1.9 * k), (0, 1.93 * k)], 8, body, mat)
    nemes = extrude([(-0.3 * k, 1.35 * k), (0.3 * k, 1.35 * k), (0.22 * k, 1.85 * k), (0, 1.97 * k), (-0.22 * k, 1.85 * k)], 0.24 * k, P['lapis']).t(0, 0, -0.03 * k)
    for j in range(4): nemes = nemes + box(0.62 * k, 0.03 * k, 0.26 * k, P['gold'], 'gold').t(0, (1.42 + j * 0.11) * k, -0.03 * k)
    beard = box(0.06 * k, 0.18 * k, 0.06 * k, P['basalt']).t(0, 1.5 * k, 0.15 * k)
    uraeus = cone(0.035 * k, 0.12 * k, 4, P['gold'], 'gold').t(0, 1.86 * k, 0.15 * k)
    arms = M()
    for sx in (-1, 1): arms = arms + tube([(sx * 0.33 * k, 1.38 * k, 0), (sx * 0.22 * k, 1.12 * k, 0.15 * k), (-sx * 0.05 * k, 1.25 * k, 0.2 * k)], 0.07 * k, 5, body, mat)
    crook = tube([(0.1 * k, 1.0 * k, 0.22 * k), (-0.02 * k, 1.5 * k, 0.24 * k), (0.06 * k, 1.6 * k, 0.24 * k), (0.12 * k, 1.55 * k, 0.24 * k)], 0.025 * k, 4, P['gold'], 'gold')
    flail = tube([(-0.1 * k, 1.0 * k, 0.22 * k), (0.02 * k, 1.5 * k, 0.24 * k)], 0.025 * k, 4, P['lapis'])
    for j in range(3): flail = flail + box(0.02 * k, 0.2 * k, 0.02 * k, P['gold'], 'gold').r(0, 0, 20 + j * 12).t(0.04 * k + j * 0.02 * k, 1.42 * k, 0.24 * k)
    return m + head + nemes + beard + uraeus + arms + crook + flail


@asset
def stufenpyramide():
    a = Asset('SG_Stufenpyramide', 'Stufenpyramide', G, 'Stufenpyramide mit Treppe und Feuerbecken auf der Spitze, 14 m Grundseite, 9 m hoch')
    m = step_pyramid(14, 8.4, 6, P['stein'], 5)
    for i in range(14):
        m = m + box(3.0, 0.3, 0.55, P['kalk2']).t(0, i * 0.6, 7.0 - i * 0.43)
    a.add(m)
    a.add(lathe([(0.6, 0), (1.0, 0.6), (1.1, 0.8)], 8, P['gold2'], 'gold', cap1=False).t(0, 8.4, 0), disc(1.0, 8, P['glut'], 'warm', 9.15))
    a.part(torch_flame(0, 0, 0, 4.0).t(0, 9.2, 0), (0, 9.2, 0), flame(0.18, 24))
    a.part(ico(0.08, 0, P['glut'], 'warm').t(0, 10.0, 0), (0, 10.0, 0), sparks(3.0, 8))
    return a


@asset
def pylon():
    a = Asset('SG_Pylon', 'Tempelpylon', G, 'Tortürme eines Tempels mit Durchgang (3 × 5 m), Flaggenmasten und wehenden Wimpeln, 14 m breit, 11 m hoch')
    m = M()
    for sx in (-1, 1):
        tw = box(5.2, 10, 3.2, P['kalk']).t(sx * 4.4, 0, 0).taper(0.82, 0, 10).vary(0.03, 2 + sx)
        tw.V[:, 0] += sx * 4.4 * 0  # Schräge schon durch taper um die eigene Mitte
        tw = tw + box(5.4, 0.5, 3.4, P['gold'], 'gold').t(sx * 4.4, 10.0, 0) + glyph_band(4.2, 0.7, 4, 20 + sx, P['lapis']).t(sx * 4.4, 6.5, 1.52)
        tw = tw + glyph_band(4.0, 0.6, 4, 40 + sx, P['rot']).t(sx * 4.4, 4.0, 1.56)
        m = m + tw
        for j in (-1, 1): m = m + cyl(0.12, 13, 6, 0.08, P['holz2']).t(sx * 4.4 + j * 1.4, 0, 1.75)
    m = m + box(3.6, 2.4, 3.0, P['kalk']).t(0, 5.6, 0) + box(3.6, 0.3, 3.2, P['gold'], 'gold').t(0, 8.0, 0)
    wings = M()
    for sx in (-1, 1): wings = wings + extrude([(0, 0), (1.6, 0.15), (1.5, 0.4), (0, 0.25)], 0.06, P['gold'], 'gold').s(sx, 1, 1)
    m = m + wings.t(0, 6.8, 1.52) + disc(0.3, 10, P['sonne'], 'sun').r(90, 0, 0).t(0, 6.95, 1.56)
    a.add(m)
    for sx in (-1, 1):
        for j, c in zip((-1, 1), (P['rot'], P['lapis'])):
            x0 = sx * 4.4 + j * 1.4
            pen = extrude([(0, 0), (1.6, 0.2), (0, 0.5)], 0.03, c).t(x0 + 0.1, 12.2, 1.75)
            a.wave(pen, lambda V, x0=x0: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.12 * (V[:, 0] - x0) * np.sin((V[:, 0] - x0) * 4)], 1),
                   lambda V, x0=x0: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.12 * (V[:, 0] - x0) * np.cos((V[:, 0] - x0) * 4)], 1), cyc=6, kind='fahne')
    return a


@asset
def obelisk():
    a = Asset('SG_Obelisk', 'Obelisk', G, 'Obelisk mit Hieroglyphen und leuchtender Goldspitze, 9 m')
    sh = lathe([(0.75, 0.6), (0.5, 8.2)], 4, P['stein'], phase=0.5).vary(0.03, 2)
    base = box(2.2, 0.35, 2.2, P['stein3']) + box(1.8, 0.3, 1.8, P['stein2']).t(0, 0.35, 0)
    gl = M()
    for f in range(4):
        for j in range(7): gl = gl + glyph(f * 10 + j, 0.42, 0.035, P['lapis']).t(0, 1.4 + j * 0.9, 0.7 - (1.4 + j * 0.9 - 0.6) * 0.25 / 7.6 * 1.0 + 0.02).r(0, f * 90 + 45, 0)
    a.add(sh + base + gl.r(0, 45, 0).r(0, -45, 0))
    tip = lathe([(0.5, 8.2), (0, 9.0)], 4, P['gold'], 'gold', phase=0.5)
    a.part(tip, (0, 8.4, 0), pulse(0.05, 3))
    return a


@asset
def sphinx():
    a = Asset('SG_Sphinx', 'Sphinx', G, 'Liegende Sphinx mit Nemes-Kopftuch auf Sockel, 12 m lang. Augen glühen')
    S = P['stein']
    base = box(6.0, 1.0, 12.5, P['stein3']).t(0, 0, -0.5).vary(0.04, 2) + glyph_band(11, 0.5, 9, 3, P['lapis']).r(0, 90, 0).t(3.02, 0.5, -0.5) + glyph_band(11, 0.5, 9, 14, P['lapis']).r(0, -90, 0).t(-3.02, 0.5, -0.5)
    body = ico(1.0, 1, S).s(2.2, 1.6, 4.4).t(0, 2.2, -2.2).jitter(0.08, 3)
    body = body + ico(1.0, 1, S).s(1.3, 1.0, 1.0).t(0, 1.5, -6.0)
    for sx in (-1, 1):
        body = body + box(1.1, 0.9, 4.2, S).t(sx * 1.6, 1.0, 2.4) + box(1.2, 0.5, 0.9, S).t(sx * 1.6, 1.0, 4.4)
        for j in range(4): body = body + box(0.18, 0.3, 0.25, P['stein2']).t(sx * 1.6 + (j - 1.5) * 0.26, 1.05, 4.9)
    tail = tube([(1.4, 1.2, -6.6), (2.4, 1.1, -5.0), (2.6, 1.1, -3.0)], 0.2, 5, S, r_end=0.08)
    head = lathe([(0.0, 3.6), (1.0, 3.7), (1.05, 4.6), (0.8, 5.3), (0, 5.5)], 8, S).s(1, 1, 0.9).t(0, 0, 1.6)
    nemes = extrude([(-1.7, 2.6), (1.7, 2.6), (1.2, 5.0), (0, 5.7), (-1.2, 5.0)], 1.6, P['kalk']).t(0, 0, 1.2)
    for j in range(6): nemes = nemes + box(3.0 - j * 0.3, 0.12, 1.65, P['lapis']).t(0, 2.9 + j * 0.42, 1.2)
    face = box(1.3, 1.5, 0.4, S).t(0, 3.5, 2.35) + box(0.25, 0.6, 0.3, P['stein2']).t(0, 2.8, 2.55) + cone(0.1, 0.35, 4, P['gold'], 'gold').t(0, 5.2, 2.2)
    a.add(base + body + tail + head + nemes + face)
    eyes = box(0.3, 0.12, 0.05, P['magie'], 'magic').t(-0.32, 4.15, 2.58) + box(0.3, 0.12, 0.05, P['magie'], 'magic').t(0.32, 4.15, 2.58)
    a.part(eyes, (0, 4.15, 2.58), pulse(0.25, 2, sy=0.2))
    return a


@asset
def koloss():
    a = Asset('SG_Kolossstatue', 'Pharaonenkoloss', G, 'Sitzender Pharao auf Thron, 11 m, flankiert von Feuerschalen; die Augen glimmen')
    S = P['kalk']
    m = box(5.0, 1.0, 5.5, P['stein3']).vary(0.04, 2) + box(4.2, 3.4, 4.4, P['stein']).t(0, 1.0, -0.4)
    m = m + glyph_band(4.0, 0.6, 5, 7, P['lapis']).t(0, 2.6, 1.82) + box(4.3, 0.2, 4.5, P['gold'], 'gold').t(0, 4.3, -0.4)
    # Beine und Körper
    for sx in (-1, 1):
        m = m + box(1.0, 3.2, 1.1, S).t(sx * 0.7, 1.0, 1.5) + box(1.0, 1.0, 3.0, S).t(sx * 0.7, 3.4, 0.4) + box(1.1, 0.4, 1.5, S).t(sx * 0.7, 1.0, 2.0)
    m = m + box(2.6, 3.4, 1.6, S).t(0, 4.4, -0.8).taper(1.15, 4.4, 7.8) + box(2.0, 0.6, 1.6, P['lapis']).t(0, 4.2, -0.4)
    for sx in (-1, 1): m = m + box(0.7, 2.6, 0.8, S).t(sx * 1.6, 4.8, -0.4).r(-12, 0, 0, about=np.array([0, 7, 0])) + box(0.75, 0.6, 2.2, S).t(sx * 1.4, 4.4, 0.6)
    head = lathe([(0.0, 7.6), (0.75, 7.7), (0.8, 8.6), (0.55, 9.2), (0, 9.3)], 8, S).t(0, 0, -0.6)
    nemes = extrude([(-1.4, 6.6), (1.4, 6.6), (1.0, 8.9), (0, 9.5), (-1.0, 8.9)], 1.2, P['lapis']).t(0, 0, -0.8)
    for j in range(5): nemes = nemes + box(2.4 - j * 0.3, 0.1, 1.25, P['gold'], 'gold').t(0, 6.9 + j * 0.45, -0.8)
    crown = lathe([(0.55, 9.1), (0.45, 10.2), (0.25, 10.8), (0.35, 11.0)], 8, P['weiss']).t(0, 0, -0.6) + cone(0.12, 0.5, 4, P['gold'], 'gold').t(0, 9.4, 0.2)
    beard = box(0.25, 0.8, 0.25, P['basalt']).t(0, 7.0, 0.2)
    a.add(m + head + nemes + crown + beard)
    eyes = box(0.25, 0.1, 0.05, P['magie'], 'magic').t(-0.28, 8.4, 0.15) + box(0.25, 0.1, 0.05, P['magie'], 'magic').t(0.28, 8.4, 0.15)
    a.part(eyes, (0, 8.4, 0.15), pulse(0.3, 2, sy=0.2))
    for sx in (-1, 1):
        x = sx * 3.2
        a.add(lathe([(0.25, 0), (0.2, 1.4), (0.7, 1.7), (0.75, 1.9)], 8, P['gold2'], 'gold', cap1=False).t(x, 0, 2.4), disc(0.7, 8, P['glut'], 'warm', 1.8).t(x, 0, 2.4))
        a.part(torch_flame(0, 0, 0, 2.6).t(x, 1.8, 2.4), (x, 1.8, 2.4), flame(0.16, 24, ph=0.2 * sx))
    return a


@asset
def saeule():
    a = Asset('SG_Saeule', 'Lotussäule', G, 'Bemalte Lotussäule mit Hieroglyphenband, 5,5 m; das Skarabäus-Juwel im Band glimmt')
    m = lotus_column(5.0, 0.55, seed=2)
    m = m + glyph_band(1.0, 0.35, 2, 5, P['lapis']).t(0, 2.6, 0.55)
    a.add(m)
    gem = ico(0.14, 0, P['magie'], 'magic').s(1, 1.2, 0.5).t(0, 3.4, 0.57)
    a.part(gem, (0, 3.4, 0.57), pulse(0.2, 3))
    return a


@asset
def saeule_bruch():
    a = Asset('SG_SaeuleBruch', 'Gestürzte Säule', G, 'Umgestürzte Lotussäule im Sand; aus der Bruchstelle rieselt Sand')
    stump = lathe([(0.6, 0), (0.55, 0.25), (0.5, 1.8), (0.38, 2.0), (0.2, 2.15)], 10, P['kalk']).jitter(0.05, 3) + lathe([(0.78, 0), (0.78, 0.18)], 10, P['stein2'])
    top = lotus_column(3.4, 0.5, seed=5).r(0, 0, 88).t(3.6, 0.5, 0.9).jitter(0.03, 4)
    m = stump + top + sand_heap(1.6, 0.45, 5).t(1.5, 0, 1.2)
    for i in range(4): m = m + rock(0.25, 0, 0.7, 0.3, i + 4, P['kalk2']).t(-0.8 + i * 0.4, 0, 1.4 - i * 0.2)
    a.add(m)
    for i in range(3):
        a.part(ico(0.045, 0, P['sand'], 'sand').t(0.12 * i, 2.05, 0.1), (0.12 * i, 2.05, 0.1), drip(1.8, 8, 0.6, ph=i / 3))
    return a


@asset
def tempelwand():
    a = Asset('SG_Tempelwand', 'Tempelwand', G, 'Wandstück 8 m mit bemaltem Relief und zwei Wandfackeln, 6 m hoch, Vorderseite +Z')
    L, H, D = 8.0, 6.0, 1.2
    m = box(L, H, D, P['kalk']).vary(0.03, 2) + box(L + 0.2, 0.5, D + 0.3, P['stein2']) + box(L + 0.3, 0.45, D + 0.3, P['gold'], 'gold').t(0, H, 0)
    m = m + box(L * 0.8, 3.2, 0.08, P['kalk2']).t(0, 1.2, D / 2)
    m = m + glyph_band(L * 0.75, 0.5, 9, 51, P['lapis']).t(0, 3.7, D / 2 + 0.06) + glyph_band(L * 0.75, 0.5, 9, 61, P['rot']).t(0, 2.0, D / 2 + 0.06)
    # zwei Figuren im Relief
    for sx in (-1, 1): m = m + pharaoh_figure(1.9).s(sx, 1, 0.25).t(sx * 2.6, 1.3, D / 2 + 0.05)
    m = m + box(L, 0.3, 0.15, P['tuerkis']).t(0, 5.2, D / 2 + 0.05)
    a.add(m)
    for sx in (-1, 1):
        x = sx * 1.0
        a.add(box(0.15, 0.4, 0.3, P['gold2'], 'gold').t(x, 3.0, D / 2 + 0.15) + lathe([(0.06, 0), (0.15, 0.3)], 6, P['gold2'], 'gold', cap1=False).t(x, 3.4, D / 2 + 0.35))
        a.part(torch_flame(0, 0, 0, 1.4).t(x, 3.7, D / 2 + 0.35), (x, 3.7, D / 2 + 0.35), flame(0.18, 24, ph=0.4 * sx))
    return a


@asset
def kolonnade():
    a = Asset('SG_Kolonnade', 'Säulengang', G, 'Vier Säulen mit Architrav, 12 m lang, 6 m hoch; Wimpel wehen zwischen den Säulen')
    m = M()
    for i in range(4):
        m = m + lotus_column(5.0, 0.5, seed=10 + i, cap=P['tuerkis'] if i % 2 else P['palme2']).t(-4.5 + i * 3.0, 0, 0)
    m = m + box(12.2, 0.8, 1.6, P['kalk']).t(0, 5.6, 0) + glyph_band(11.5, 0.5, 14, 70, P['lapis']).t(0, 6.0, 0.81) + box(12.4, 0.2, 1.8, P['gold'], 'gold').t(0, 6.4, 0)
    a.add(m)
    for i in range(3):
        x = -3.0 + i * 3.0
        cl = banner_cloth(0.9, 2.4, [P['rot'], P['lapis'], P['tuerkis']][i], glyph(80 + i, 0.5, 0.04, P['gold'], 'gold'), 80 + i).t(x, 5.6, 0.82)
        hang_wave(a, cl, 5.6, 2.4, cyc=3)
    return a


@asset
def treppe():
    a = Asset('SG_Treppe', 'Tempeltreppe', G, 'Breite Steintreppe mit Sphinx-Wangen, 6 m breit, 3 m hoch; Staub wirbelt über die Stufen')
    W, n, h, d = 6.0, 10, 0.3, 0.6
    m = M()
    for i in range(n):
        m = m + box(W, h * (i + 1), d, P['stein'] if i % 2 else P['kalk2']).t(0, 0, -i * d - d / 2).vary(0.03, i)
    for sx in (-1, 1):
        cheek = box(0.9, 0.4, n * d, P['stein3']).t(sx * (W / 2 + 0.45), 0, -n * d / 2)
        cheek.V[:, 1] += np.where(cheek.V[:, 1] > 0.1, -cheek.V[:, 2] * h / d, 0)
        m = m + cheek + box(0.9, 0.9, 1.2, P['stein2']).t(sx * (W / 2 + 0.45), 0, 0.2)
        m = m + ico(0.35, 0, P['stein']).s(0.8, 0.9, 1.6).t(sx * (W / 2 + 0.45), 1.2, 0.2) + box(0.5, 0.6, 0.4, P['stein']).t(sx * (W / 2 + 0.45), 1.3, 0.7)
    m.where(lambda c, n_: (n_[:, 1] > 0.8) & (c[:, 0] < 1.5) & (c[:, 0] > -2.5) & (c[:, 2] > -3), P['sand'])
    a.add(m)
    sand_dust(a, 0.5, 0.4, -0.8, 3, 0.9, 4, 0.14, 7)
    return a


@asset
def thron():
    a = Asset('SG_Thron', 'Pharaonenthron', G, 'Goldener Thron mit Löwenfüßen und Flügelsonne, 3,4 m; das Skarabäus-Juwel dreht sich langsam')
    g, g2 = P['gold'], P['gold2']
    m = box(3.2, 0.4, 2.6, P['stein3']) + box(2.6, 0.4, 2.2, P['stein2']).t(0, 0.4, 0)
    seat = box(1.6, 0.25, 1.2, g, 'gold').t(0, 1.3, 0.2) + box(1.5, 0.1, 1.1, P['rot']).t(0, 1.55, 0.2)
    for sx in (-1, 1):
        for sz in (-1, 1): seat = seat + box(0.18, 0.5, 0.18, g2, 'gold').t(sx * 0.65, 0.8, 0.2 + sz * 0.45) + ico(0.12, 0, g2, 'gold').s(1, 0.6, 1.4).t(sx * 0.65, 0.84, 0.25 + sz * 0.45)
        seat = seat + box(0.15, 0.6, 1.1, g, 'gold').t(sx * 0.78, 1.55, 0.2) + ico(0.13, 0, P['lapis']).t(sx * 0.78, 2.18, 0.7)
    back = box(1.6, 1.9, 0.18, g, 'gold').t(0, 1.55, -0.4) + box(1.3, 1.5, 0.05, P['lapis']).t(0, 1.75, -0.3)
    wings = M()
    for sx in (-1, 1):
        for k in range(3): wings = wings + extrude([(0, 0), (0.8 - k * 0.1, 0.1), (0.7 - k * 0.1, 0.25), (0, 0.15)], 0.04, [g, P['tuerkis'], P['rot']][k], 'gold' if k == 0 else 'solid').t(0.12, -k * 0.12, 0).s(sx, 1, 1)
    back = back + wings.t(0, 2.9, -0.28) + disc(0.13, 8, P['sonne'], 'sun').r(90, 0, 0).t(0, 2.95, -0.25)
    a.add(m + seat + back)
    gem = ico(0.18, 1, P['magie'], 'magic').s(1, 1.25, 0.8)
    a.part(gem.t(0, 2.3, -0.24), (0, 2.3, -0.24), spin(1, axis=(0, 1, 0)))
    return a


@asset
def altar():
    a = Asset('SG_Sonnenstein', 'Sonnenstein', G, 'Relikt der Reliktpyramiden (L.relics): Altar mit Sonnenkristall, schwebender Sonnenkugel und Strahlenkranz, 3,2 m. Die Ringe kreisen; aufgeladen schickt das Spiel einen Lichtstrahl durch die Pyramidenspitze')
    m = box(2.6, 0.3, 2.6, P['stein3']) + box(2.0, 1.0, 2.0, P['kalk']).t(0, 0.3, 0) + box(2.3, 0.15, 2.3, P['gold'], 'gold').t(0, 1.3, 0)
    for f in range(4): m = m + glyph_band(1.8, 0.4, 4, 90 + f, P['lapis']).t(0, 0.8, 1.01).r(0, f * 90, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): m = m + crystal(0.12, 0.7, 6, 0.4, 0.2, P['glut'], 'warm').t(sx * 0.95, 1.45, sz * 0.95)
    m = m + crystal(0.3, 1.0, 6, 0.35, 0.1, P['flamme'], 'sun').t(0, 1.45, 0)
    a.add(m)
    orb = ico(0.35, 1, P['sonne'], 'sun')
    a.part(orb.t(0, 3.0, 0), (0, 3.0, 0), Motion('starr', bob=0.12, bob_c=3, smin=0.95, smax=1.05, s_c=6))
    rays = M()
    for k in range(12): rays = rays + cone(0.06, 0.45, 3, P['gold3'], 'gold').r(0, 0, -90).t(0.55, 0, 0).r(0, 0, k * 30)
    a.part(rays.t(0, 3.0, 0), (0, 3.0, 0), spin(-1, axis=(0, 0, 1)))
    ring = torus(1.4, 0.04, 24, 3, P['sonne'], 'sun')
    for k in range(6): ring = ring + glyph(k, 0.25, 0.025, P['sonne'], 'sun').r(-90, 0, 0).t(0, 0, 1.4).r(0, k * 60, 0)
    a.part(ring.t(0, 1.9, 0), (0, 1.9, 0), spin(1))
    return a


@asset
def sonnenscheibe():
    a = Asset('SG_Sonnenscheibe', 'Geflügelte Sonne', G, 'Große geflügelte Sonnenscheibe für Wände und Tore, 6 m breit (Vorderseite +Z); die Scheibe dreht sich, die Flügel schlagen leicht')
    a.add(box(0.6, 0.6, 0.3, P['stein2']).t(0, -0.3, -0.25))
    disk = disc(0.8, 16, P['sonne'], 'sun').r(90, 0, 0) + torus(0.85, 0.1, 16, 4, P['gold'], 'gold').r(90, 0, 0)
    for k in range(16): disk = disk + box(0.06, 0.3, 0.04, P['gold3'], 'gold').t(0, 0.62, 0.03).r(0, 0, k * 22.5)
    a.part(disk, (0, 0, 0), spin(1, axis=(0, 0, 1)))
    for sx in (-1, 1):
        w = M()
        for k in range(4): w = w + extrude([(0, 0), (2.4 - k * 0.3, 0.25 - k * 0.04), (2.2 - k * 0.3, 0.55 - k * 0.06), (0, 0.32)], 0.06, [P['gold'], P['lapis'], P['tuerkis'], P['rot']][k], 'gold' if k == 0 else 'solid').t(0.85, -k * 0.24 + 0.1, 0)
        w = w + cone(0.12, 0.6, 4, P['gold'], 'gold').r(0, 0, 90).t(0.3, 0.9, 0.05)  # Uräusschlange
        a.part(w.s(sx, 1, 1), (sx * 0.85, 0, 0), swing(4, 3, axis=(0, 0, 1), ph=0.5 if sx > 0 else 0.0))
    return a


@asset
def banner():
    a = Asset('SG_Banner', 'Königsbanner', G, 'Hängendes Banner 1,4 × 3,6 m mit Horusauge und Goldsaum an einer Querstange')
    pole = cyl(0.06, 1.8, 6, col=P['gold'], mat='gold').r(0, 0, 90).t(0.9, 4.0, 0) + ico(0.12, 0, P['gold'], 'gold').t(-0.95, 4.0, 0) + ico(0.12, 0, P['gold'], 'gold').t(0.95, 4.0, 0)
    a.add(pole)
    eye = torus(0.24, 0.035, 10, 3, P['gold'], 'gold').r(90, 0, 0).s(1.4, 0.7, 1) + disc(0.09, 6, P['gold'], 'gold').r(90, 0, 0) + box(0.04, 0.3, 0.02, P['gold'], 'gold').t(0, -0.36, 0)
    cl = banner_cloth(1.4, 3.6, P['lapis'], eye).t(0, 3.95, 0)
    hang_wave(a, cl, 3.95, 3.6, cyc=3)
    return a


@asset
def wandrelief():
    a = Asset('SG_Wandrelief', 'Götterrelief', G, 'Bemalte Wandtafel mit Anubis und Ra, 4 × 3 m, Vorderseite +Z; die Augen der Götter glimmen')
    m = box(4.2, 3.2, 0.3, P['kalk']).t(0, 0, -0.15) + box(4.4, 0.2, 0.4, P['gold'], 'gold').t(0, 3.2, -0.15) + box(4.4, 0.2, 0.4, P['gold'], 'gold').t(0, -0.1, -0.15)
    jackal = ico(0.3, 0, P['schwarz']).s(1, 1.2, 0.2).t(-1.0, 2.1, 0.02) + cone(0.12, 0.45, 3, P['schwarz']).r(0, 0, -90).t(-0.75, 2.05, 0.02)
    jackal = jackal + cone(0.08, 0.3, 3, P['schwarz']).t(-1.05, 2.3, 0.02) + box(0.5, 1.1, 0.06, P['weiss']).t(-1.0, 0.7, 0.02) + box(0.55, 0.15, 0.07, P['gold'], 'gold').t(-1.0, 1.65, 0.02)
    ra = ico(0.28, 0, P['gold'], 'gold').s(1, 1.2, 0.2).t(1.0, 2.1, 0.02) + cone(0.08, 0.35, 3, P['gold'], 'gold').r(0, 0, 90).t(0.78, 2.0, 0.02)
    ra = ra + disc(0.3, 12, P['sonne'], 'sun').r(90, 0, 0).t(1.0, 2.7, 0.03) + box(0.5, 1.1, 0.06, P['weiss']).t(1.0, 0.7, 0.02) + box(0.55, 0.15, 0.07, P['lapis']).t(1.0, 1.65, 0.02)
    m = m + jackal + ra + glyph_band(3.6, 0.35, 8, 100, P['lapis']).t(0, 0.25, 0.03) + glyph_band(1.2, 0.3, 3, 110, P['rot']).r(0, 0, 90).t(0, 1.7, 0.03)
    a.add(m)
    eyes = box(0.08, 0.05, 0.03, P['magie'], 'magic').t(-0.95, 2.18, 0.06) + box(0.08, 0.05, 0.03, P['magie'], 'magic').t(0.95, 2.18, 0.06)
    a.part(eyes, (0, 2.18, 0.06), pulse(0.35, 2))
    return a


@asset
def anubis():
    a = Asset('SG_Anubis', 'Anubiswächter', G, 'Stehender Anubis mit Was-Zepter auf Sockel, 4,5 m; Augen glühen, das Zepter-Juwel pulsiert')
    k = 1.9; B = P['schwarz']
    m = box(1.4, 0.5, 1.4, P['stein3']) + box(1.1, 0.4, 1.1, P['gold'], 'gold').t(0, 0.5, 0)
    fig = lathe([(0.28 * k, 0), (0.26 * k, 0.9 * k), (0.32 * k, 1.2 * k), (0.4 * k, 1.42 * k), (0.25 * k, 1.55 * k)], 8, B)
    fig = fig + lathe([(0.3 * k, 0.15 * k), (0.34 * k, 0.75 * k)], 8, P['weiss'], cap0=False, cap1=False) + box(0.62 * k, 0.1 * k, 0.36 * k, P['gold'], 'gold').t(0, 0.78 * k, 0)
    fig = fig + lathe([(0.36 * k, 1.36 * k), (0.4 * k, 1.44 * k)], 8, P['lapis'], cap0=False, cap1=False).s(1.05)
    head = ico(0.17 * k, 0, B).s(1, 1, 1.2).t(0, 1.68 * k, 0) + lathe([(0.08 * k, 0), (0.05 * k, 0.2 * k), (0.02 * k, 0.3 * k)], 5, B).r(80, 0, 0).t(0, 1.64 * k, 0.12 * k)
    for sx in (-1, 1): head = head + cone(0.05 * k, 0.28 * k, 4, B).r(-10, 0, sx * -8).t(sx * 0.08 * k, 1.78 * k, -0.02 * k)
    head = head + extrude([(-0.2 * k, 1.5 * k), (0.2 * k, 1.5 * k), (0.15 * k, 1.75 * k), (-0.15 * k, 1.75 * k)], 0.2 * k, P['lapis']).t(0, 0, -0.08 * k)
    staff = cyl(0.03 * k, 2.0 * k, 5, col=P['gold2'], mat='gold').t(0.42 * k, 0, 0.18 * k) + box(0.12 * k, 0.05 * k, 0.05 * k, P['gold2'], 'gold').t(0.47 * k, 2.0 * k, 0.18 * k)
    arm = tube([(0.32 * k, 1.38 * k, 0), (0.38 * k, 1.1 * k, 0.12 * k), (0.42 * k, 1.15 * k, 0.18 * k)], 0.06 * k, 5, B)
    arm = arm + tube([(-0.32 * k, 1.38 * k, 0), (-0.35 * k, 1.0 * k, 0.05 * k)], 0.06 * k, 5, B) + glyph(1, 0.25 * k, 0.02 * k, P['gold'], 'gold').t(-0.35 * k, 0.9 * k, 0.07 * k)
    a.add(m + (fig + head + staff + arm).t(0, 0.9, 0))
    eyes = box(0.05 * k, 0.025 * k, 0.02 * k, P['magie'], 'magic').t(-0.07 * k, 1.72 * k + 0.9, 0.17 * k) + box(0.05 * k, 0.025 * k, 0.02 * k, P['magie'], 'magic').t(0.07 * k, 1.72 * k + 0.9, 0.17 * k)
    a.part(eyes, (0, 1.72 * k + 0.9, 0.17 * k), pulse(0.3, 2, sy=0.3))
    gem = ico(0.07 * k, 0, P['magie'], 'magic').t(0.47 * k, 2.08 * k + 0.9, 0.18 * k)
    a.part(gem, (0.47 * k, 2.08 * k + 0.9, 0.18 * k), pulse(0.25, 3))
    return a


@asset
def horus():
    a = Asset('SG_Horus', 'Falkenstatue', G, 'Horusfalke mit Doppelkrone auf Säulenstumpf, 3,6 m; die Schwingen heben sich leicht')
    m = lathe([(0.6, 0), (0.55, 1.6), (0.7, 1.8)], 8, P['kalk']) + glyph_band(1.0, 0.3, 2, 120, P['lapis']).t(0, 0.9, 0.56)
    body = ico(0.45, 1, P['gold'], 'gold').s(0.9, 1.3, 1.1).t(0, 2.5, 0) + ico(0.26, 1, P['gold'], 'gold').t(0, 3.2, 0.15)
    body = body + cone(0.08, 0.22, 4, P['basalt']).r(110, 0, 0).t(0, 3.18, 0.38) + extrude([(-0.15, 0), (0.15, 0), (0, -0.5)], 0.25, P['lapis']).t(0, 2.0, -0.35)
    crown = lathe([(0.2, 3.38), (0.16, 3.7), (0.1, 3.9), (0.14, 3.95)], 8, P['weiss']) + lathe([(0.24, 3.36), (0.24, 3.52)], 8, P['rot'], cap0=False)
    for sx in (-1, 1): body = body + box(0.05, 0.04, 0.03, P['basalt']).t(sx * 0.12, 3.25, 0.32)
    a.add(m + body + crown)
    for sx in (-1, 1):
        w = M()
        for k in range(4): w = w + extrude([(0, 0), (0.25, -0.9 + k * 0.15), (0.1, -1.0 + k * 0.15)], 0.05, [P['gold'], P['lapis'], P['tuerkis'], P['gold2']][k], 'gold' if k % 3 == 0 else 'solid').t(0.05 * k, 0, -0.05 * k)
        a.part(w.s(sx, 1, 1).t(sx * 0.35, 2.85, -0.05), (sx * 0.35, 2.85, -0.05), swing(8, 2, axis=(0, 0, 1), ph=0.5 if sx > 0 else 0))
    return a


@asset
def tor():
    a = Asset('SG_Grabtor', 'Grabtor', G, 'Großes Steintor zur Grabkammer mit Siegelring, Durchgang 3 × 4 m; die Runen im Siegel kreisen')
    m = box(1.6, 5.2, 1.6, P['kalk']).t(-2.3, 0, 0) + box(1.6, 5.2, 1.6, P['kalk']).t(2.3, 0, 0) + box(6.4, 1.2, 1.8, P['kalk']).t(0, 4.6, 0)
    m = m + box(6.6, 0.2, 2.0, P['gold'], 'gold').t(0, 5.8, 0) + glyph_band(5.6, 0.6, 7, 130, P['lapis']).t(0, 5.2, 0.92)
    for sx in (-1, 1): m = m + glyph_band(1.0, 0.45, 2, 140 + sx, P['rot']).r(0, 0, 90).t(sx * 2.3, 2.4, 0.82)
    doors = box(1.48, 4.0, 0.3, P['stein3']).t(-0.76, 0, 0.2) + box(1.48, 4.0, 0.3, P['stein3']).t(0.76, 0, 0.2)
    doors = doors + glyph(4, 0.6, 0.05, P['gold'], 'gold').t(-0.76, 2.0, 0.37) + glyph(1, 0.6, 0.05, P['gold'], 'gold').t(0.76, 2.0, 0.37)
    m = m + doors.vary(0.05, 3)
    a.add(m)
    seal = torus(0.6, 0.06, 16, 3, P['magie'], 'magic').r(90, 0, 0)
    for k in range(6): seal = seal + glyph(k, 0.25, 0.025, P['magie'], 'magic').t(0, 0.6, 0.02).r(0, 0, k * 60)
    a.part(seal.t(0, 2.4, 0.42), (0, 2.4, 0.42), spin(1, axis=(0, 0, 1)))
    return a


@asset
def widdersphinx():
    a = Asset('SG_Widdersphinx', 'Widdersphinx', G, 'Kleine Widdersphinx für Prozessionsalleen, 3,6 m lang; die Sonnenscheibe zwischen den Hörnern glimmt')
    S = P['kalk']
    m = box(1.6, 0.6, 3.8, P['stein3']).t(0, 0, -0.3) + ico(0.5, 1, S).s(1.4, 1.1, 2.6).t(0, 1.2, -0.6)
    for sx in (-1, 1): m = m + box(0.4, 0.5, 1.4, S).t(sx * 0.45, 0.6, 0.6)
    head = ico(0.35, 1, S).s(1, 1.1, 1.3).t(0, 1.9, 0.7)
    for sx in (-1, 1): head = head + torus(0.18, 0.06, 10, 4, P['stein2'], arc=300).r(0, 90, 0).t(sx * 0.33, 1.95, 0.6)
    nemes = extrude([(-0.5, 1.2), (0.5, 1.2), (0.35, 2.0), (-0.35, 2.0)], 0.4, P['lapis']).t(0, 0, 0.45)
    a.add(m + head + nemes)
    sun = disc(0.22, 10, P['sonne'], 'sun').r(90, 0, 0) + torus(0.24, 0.03, 10, 3, P['gold'], 'gold').r(90, 0, 0)
    a.part(sun.t(0, 2.5, 0.55), (0, 2.5, 0.55), pulse(0.08, 3))
    return a
