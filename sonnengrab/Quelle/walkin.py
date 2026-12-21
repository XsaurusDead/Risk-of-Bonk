"""Begehbare Pyramiden passend zu layout4.js: Tür auf der lokalen +Z-Seite, Halle innen mit senkrechter Wand bei hi,
darüber eine Innendecke parallel zur Außenfläche. Gang von der Außenkante zur Halle."""
from common import *


def face_poly(S, H, notch_w=0.0, notch_h=0.0):
    h = S / 2
    if notch_w > 0:
        return [(-h, 0), (-notch_w / 2, 0), (-notch_w / 2, notch_h), (notch_w / 2, notch_h), (notch_w / 2, 0), (h, 0), (0, H)]
    return [(-h, 0), (h, 0), (0, H)]


def pyramid_face(S, H, notch_w=0.0, notch_h=0.0, col=None, mat='solid', y0=0.0, inward=False, rows=24, block=3.0, seed=1, cols=None):
    """Seitenfläche (Vorderseite +Z) aus Steinlagen: Reihen von Quadern, unten mittig optional ein Durchlass."""
    h = S / 2; V, F, C = [], [], []
    rng = np.random.default_rng(seed)
    palette = cols or [col or P['stein'], P['stein2'], P['kalk2']]
    w = lambda y: h * (1 - y / H)
    for r in range(rows):
        ya, yb = r * H / rows, (r + 1) * H / rows
        wa, wb = w(ya), w(yb)
        spans = [(-1.0, 1.0)]
        if notch_w > 0 and yb <= notch_h + 1e-6:
            spans = [(-1.0, -notch_w / 2 / wa), (notch_w / 2 / wa, 1.0)]
        for t0, t1 in spans:
            n = max(1, int(round((t1 - t0) * wa / block)))
            for k in range(n):
                u0 = t0 + (t1 - t0) * k / n; u1 = t0 + (t1 - t0) * (k + 1) / n
                xa0, xa1 = u0 * wa, u1 * wa
                if notch_w > 0 and yb <= notch_h + 1e-6:
                    xb0 = -notch_w / 2 if abs(u0 * wa + notch_w / 2) < 1e-6 else u0 * wb
                    xb1 = notch_w / 2 if abs(u1 * wa - notch_w / 2) < 1e-6 else u1 * wb
                    xb0 = xa0 if abs(abs(xa0) - notch_w / 2) < 1e-6 else xb0; xb1 = xa1 if abs(abs(xa1) - notch_w / 2) < 1e-6 else xb1
                else:
                    xb0, xb1 = u0 * wb, u1 * wb
                i = len(V)
                V += [(xa0, ya, h - ya * h / H), (xa1, ya, h - ya * h / H), (xb1, yb, h - yb * h / H), (xb0, yb, h - yb * h / H)]
                F += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
                c = palette[rng.integers(len(palette))] if rng.random() < 0.35 else palette[0]
                C += [c, c]
    m = M(np.array(V) + [0, y0, 0], F, palette[0], mat)
    m.C = np.array([hexrgb(c) for c in C])
    m.vary(0.05, seed)
    if inward: m.F = m.F[:, ::-1]
    return m


def walkin_pyramid(S, H, door, hi, wall_h, door_h, col=None, seed=1):
    """Außenhülle, Innenhalle, Gang und Boden. Liefert (aussen, innen) als Meshes."""
    c = col or P['stein']
    h = S / 2; slope = H / h
    outer = M()
    for f in range(4):
        fc = pyramid_face(S, H, door if f == 0 else 0, door_h if f == 0 else 0, c, rows=int(round(H / (door_h / 2))), block=S / 18, seed=seed + f).r(0, f * 90, 0)
        outer = outer + fc
    # Innenhalle: senkrechte Wand bis wall_h bei hi, darüber Decke parallel zur Außenfläche
    inner = M()
    off = (h - hi) * slope - wall_h            # senkrechter Abstand Außenfläche -> Innendecke
    Hi = H - off                                # Spitze innen
    Si = 2 * (hi + wall_h / slope) if False else 2 * hi
    for f in range(4):
        wall = plane(2 * hi, wall_h, 8, 1, P['kalk2']).r(90, 0, 0).t(0, wall_h / 2, 0)
        wall.V[:, 1] = np.where(wall.V[:, 1] > wall_h / 2, wall_h, 0)
        if f == 0:  # Türloch in der Vorderwand
            keep = np.abs(wall.centers()[:, 0]) > door / 2 + 0.01
            wall = cut_door(2 * hi, wall_h, door, door_h)
        wall = wall.t(0, 0, hi).s(1, 1, 1)
        wall.F = wall.F[:, ::-1]                # nach innen zeigen
        inner = inner + wall.r(0, f * 90, 0)
        ceil = pyramid_face(2 * hi, (hi) * slope, 0, 0, P['lapis2'], 'solid', y0=wall_h, inward=True, rows=10, block=hi / 4, seed=seed + 10 + f, cols=[P['lapis2'], P['lapis2'], P['lapis']]).r(0, f * 90, 0)
        inner = inner + ceil
    return outer, inner


def cut_door(W, Hh, door, door_h):
    """Wand (Breite W, Höhe Hh, Ebene z = 0, Vorderseite +Z) mit Türöffnung unten mittig."""
    poly = [(-W / 2, 0), (-door / 2, 0), (-door / 2, door_h), (door / 2, door_h), (door / 2, 0), (W / 2, 0), (W / 2, Hh), (-W / 2, Hh)]
    m = extrude(poly, 0.001, P['kalk2'], 'solid', center=True)
    keep = m.normals()[:, 2] > 0.5
    m.F = m.F[keep]; m.C = m.C[keep]; m.T = m.T[keep]; m.B = m.B[keep]
    return m


def corridor(door, door_h, z0, z1, col=None):
    """Gang von z0 (innen) nach z1 (außen), Flächen nach innen."""
    c = col or P['kalk2']; L = z1 - z0; zc = (z0 + z1) / 2
    m = M()
    for sx in (-1, 1):
        w = plane(L, door_h, 2, 1, c).r(90, 0, 0).r(0, 90, 0).t(sx * door / 2, door_h / 2, zc)
        w.V[:, 1] = np.where(w.V[:, 1] > door_h / 2, door_h, 0)
        if sx > 0: w.F = w.F[:, ::-1]
        m = m + w
    roof = plane(door, L, 1, 2, c).t(0, door_h, zc); roof.F = roof.F[:, ::-1]
    m = m + roof + plane(door, L, 1, 2, P['stein2']).t(0, 0.01, zc)
    return m


def hall_floor(hi, hole=None, tile=2.0, seed=1):
    """Fliesenboden der Halle (flache Quadrate); hole = (x, z, r) wird ausgespart und mit Goldring gefasst."""
    m = M(); n = int(round(2 * hi / tile)); tile = 2 * hi / n
    for i in range(n):
        for j in range(n):
            x = -hi + (i + 0.5) * tile; z = -hi + (j + 0.5) * tile
            if hole and np.hypot(x - hole[0], z - hole[1]) < hole[2] + tile * 0.75: continue
            c = P['kalk'] if (i + j) % 2 else P['stein2']
            m = m + plane(tile, tile, 1, 1, c).t(x, 0.04, z)
    if hole:
        ring = torus(hole[2] + 0.35, 0.22, 24, 4, P['gold'], 'gold').s(1, 0.4, 1).t(hole[0], 0.06, hole[1])
        fill = lathe([(hole[2], 0.04), (hole[2] + tile * 1.6, 0.04)], 24, P['stein'], cap0=False, cap1=False)
        fill.F = fill.F[:, ::-1] if fill.normals()[:, 1].mean() < 0 else fill.F
        m = m + ring + fill.t(hole[0], 0, hole[1])
    return m.vary(0.04, seed)
