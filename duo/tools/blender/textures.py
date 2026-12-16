"""Procedural, tileable textures for the maps (numpy + Pillow, no downloads).

Every texture is a *detail* texture: mostly light/neutral so a material's colour tints it
(glTF multiplies baseColorFactor with the texture). Each one comes with a normal map.
Files go to duo/assets/tex/<name>.jpg and <name>_n.jpg and are only rebuilt when missing.

    from textures import ensure
    path_albedo, path_normal = ensure('wood_planks')
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'assets', 'tex'))
N = 512
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- noise helpers (all tileable)
def value_noise(n, cells, seed=0):
    """Smooth periodic value noise in [0,1]."""
    r = np.random.default_rng(seed)
    g = r.random((cells, cells))
    x = np.linspace(0, cells, n, endpoint=False)
    xi = np.floor(x).astype(int)
    xf = x - xi
    xf = xf * xf * (3 - 2 * xf)
    x0, x1 = xi % cells, (xi + 1) % cells
    a = g[np.ix_(x0, x0)]
    b = g[np.ix_(x0, x1)]
    c = g[np.ix_(x1, x0)]
    d = g[np.ix_(x1, x1)]
    fy = xf[:, None]
    fx = xf[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, base=4, octaves=5, seed=0, gain=0.5):
    out = np.zeros((n, n))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cells = base * (2 ** o)
        if cells > n:
            break
        out += value_noise(n, cells, seed + o * 13) * amp
        tot += amp
        amp *= gain
    return out / tot


def voronoi(n, cells, seed=0):
    """Periodic Voronoi: (F1 distance, F2-F1 edge, cell id)."""
    r = np.random.default_rng(seed)
    jitter = r.random((cells, cells, 2))
    ys, xs = np.mgrid[0:n, 0:n] / n * cells
    f1 = np.full((n, n), 9.0)
    f2 = np.full((n, n), 9.0)
    cid = np.zeros((n, n))
    cy, cx = np.floor(ys).astype(int), np.floor(xs).astype(int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gy, gx = cy + dy, cx + dx
            j = jitter[gy % cells, gx % cells]
            py, px = gy + j[..., 0], gx + j[..., 1]
            d = np.hypot(ys - py, xs - px)
            idv = ((gy % cells) * cells + (gx % cells)) / (cells * cells)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            cid = np.where(closer, idv, cid)
            f1 = np.where(closer, d, f1)
    return f1, f2 - f1, cid


def normal_from_height(h, strength=4.0):
    gy, gx = np.gradient(np.pad(h, 1, mode='wrap'))
    gx, gy = gx[1:-1, 1:-1], gy[1:-1, 1:-1]
    nx, ny = -gx * strength * h.shape[0] / 64, gy * strength * h.shape[0] / 64
    nz = np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([(nx / l) * 0.5 + 0.5, (ny / l) * 0.5 + 0.5, (nz / l) * 0.5 + 0.5], -1)


def tint(gray, rgb):
    return np.clip(gray[..., None] * np.array(rgb)[None, None, :], 0, 1)


# ---------------------------------------------------------------- the textures
def t_wood_planks():
    h = np.zeros((N, N))
    rows = 6
    alb = np.zeros((N, N, 3))
    ys, xs = np.mgrid[0:N, 0:N] / N
    grain = fbm(N, 2, 5, 1)
    for r in range(rows):
        sel = (ys >= r / rows) & (ys < (r + 1) / rows)
        off = rng.random()
        lines = np.sin((xs * 3 + grain * 2.5 + off * 5) * 40 + np.sin(ys * 90 + off * 9) * 0.6) * 0.5 + 0.5
        tone = 0.82 + rng.random() * 0.16
        v = tone * (0.86 + lines * 0.14) * (0.92 + fbm(N, 8, 3, 30 + r) * 0.08)
        alb[sel] = tint(v, (1, 0.97, 0.93))[sel]
        h[sel] = (0.7 + lines * 0.3)[sel]
    # board joints (rows) and staggered butt joints
    gap = (np.abs((ys * rows) % 1) < 0.012) | (np.abs((ys * rows) % 1) > 0.988)
    for r in range(rows):
        xj = (r * 0.37) % 1
        sel = (ys >= r / rows) & (ys < (r + 1) / rows) & (np.abs(xs - xj) < 0.004)
        gap |= sel
    alb[gap] *= 0.45
    h[gap] = 0
    return alb, h, 3.0


def t_wood_grain():
    ys, xs = np.mgrid[0:N, 0:N] / N
    g = fbm(N, 2, 5, 3)
    rings = np.sin((ys + g * 0.7) * 60) * 0.5 + 0.5
    v = 0.8 + rings * 0.14 + fbm(N, 16, 3, 4) * 0.06
    return tint(v, (1, 0.96, 0.9)), rings * 0.5, 1.6


def t_tiles(n=8, grout=0.035, bevel=0.06):
    ys, xs = np.mgrid[0:N, 0:N] / N * n
    fx, fy = xs % 1, ys % 1
    edge = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    tile_id = (np.floor(xs) * 7 + np.floor(ys) * 13) % 5 / 5
    h = np.clip(edge / bevel, 0, 1)
    h[edge < grout / 2] = 0
    v = 0.9 + tile_id * 0.06 + fbm(N, 16, 3, 5) * 0.05
    v = np.where(edge < grout / 2, 0.55, v)
    return tint(v, (1, 1, 1)), h, 2.5


def t_tiles_large():
    return t_tiles(4, 0.02, 0.04)


def t_checker():
    ys, xs = np.mgrid[0:N, 0:N] / N * 8
    c = ((np.floor(xs) + np.floor(ys)) % 2)
    v = 0.25 + c * 0.7 + fbm(N, 16, 3, 6) * 0.05
    fx, fy = xs % 1, ys % 1
    edge = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    h = np.clip(edge / 0.03, 0, 1)
    return tint(v, (1, 1, 1)), h, 1.5


def t_brick():
    rows = 8
    ys, xs = np.mgrid[0:N, 0:N] / N
    yr = ys * rows
    row = np.floor(yr)
    xr = xs * 4 + (row % 2) * 0.5
    fx, fy = xr % 1, yr % 1
    mortar = (fy < 0.07) | (fx < 0.035)
    bid = (np.floor(xr) * 17 + row * 31) % 11 / 11
    v = 0.75 + bid * 0.2 + fbm(N, 16, 4, 8) * 0.12
    v = np.where(mortar, 0.92, v)
    alb = tint(v, (1, 1, 1))
    alb[~mortar] *= np.array([1.0, 0.93, 0.9])
    h = np.where(mortar, 0.0, 0.8 + fbm(N, 32, 3, 9) * 0.2)
    return alb, h, 4.0


def t_stone():
    f1, edge, cid = voronoi(N, 7, 11)
    h = np.clip(edge * 4, 0, 1) * (0.8 + fbm(N, 16, 4, 12) * 0.2)
    v = 0.72 + cid * 0.22 + fbm(N, 32, 3, 13) * 0.1
    v = np.where(edge < 0.04, 0.5, v)
    return tint(v, (1, 1, 1)), h, 4.0


def t_cobble():
    f1, edge, cid = voronoi(N, 12, 21)
    h = np.clip(edge * 6, 0, 1) ** 0.6
    v = 0.65 + cid * 0.25 + fbm(N, 32, 3, 22) * 0.1
    v = np.where(edge < 0.05, 0.4, v)
    return tint(v, (1, 1, 1)), h, 5.0


def t_plaster():
    h = fbm(N, 8, 6, 31)
    v = 0.9 + h * 0.1
    return tint(v, (1, 1, 1)), h * 0.6, 1.2


def t_concrete():
    h = fbm(N, 6, 6, 41)
    pits = (value_noise(N, 64, 42) > 0.93).astype(float)
    v = 0.82 + h * 0.14 - pits * 0.15
    return tint(v, (1, 1, 1)), h * 0.5 - pits * 0.3, 1.5


def t_metal():
    ys, xs = np.mgrid[0:N, 0:N] / N
    streak = fbm(N, 64, 2, 51)[:, :1].repeat(N, 1) * 0.5 + fbm(N, 4, 3, 52) * 0.5
    v = 0.86 + streak * 0.12
    return tint(v, (1, 1, 1)), streak * 0.15, 0.6


def t_diamond_plate():
    ys, xs = np.mgrid[0:N, 0:N] / N * 10
    fx, fy = xs % 1, ys % 1
    a = np.abs((fx - 0.25) + (fy - 0.25))
    b = np.abs((fx - 0.75) - (fy - 0.75))
    bump = np.maximum(np.clip(1 - np.hypot(fx - 0.25, fy - 0.25) * 5, 0, 1) * (a < 0.16), np.clip(1 - np.hypot(fx - 0.75, fy - 0.75) * 5, 0, 1) * (b < 0.16))
    v = 0.84 + fbm(N, 8, 3, 53) * 0.12 + bump * 0.06
    return tint(v, (1, 1, 1)), bump, 3.0


def t_fabric():
    ys, xs = np.mgrid[0:N, 0:N] / N * 96
    w = (np.sin(xs * np.pi) ** 2) * ((np.floor(ys) % 2) * 0.5 + 0.5) + (np.sin(ys * np.pi) ** 2) * ((np.floor(xs) % 2) * 0.5 + 0.5)
    v = 0.8 + w * 0.12 + fbm(N, 8, 3, 61) * 0.08
    return tint(v, (1, 1, 1)), w * 0.5, 1.4


def t_carpet():
    h = value_noise(N, 256, 62) * 0.6 + fbm(N, 16, 3, 63) * 0.4
    v = 0.82 + h * 0.18
    return tint(v, (1, 1, 1)), h, 1.0


def t_grass():
    blades = value_noise(N, 128, 71) ** 3
    h = fbm(N, 8, 5, 72) * 0.5 + blades * 0.8
    v = 0.7 + h * 0.3
    alb = tint(v, (1, 1, 1))
    alb[..., 0] *= 0.92 + fbm(N, 4, 3, 73) * 0.1
    return alb, h, 2.5


def t_sand():
    h = fbm(N, 16, 5, 81) * 0.5 + value_noise(N, 256, 82) * 0.5
    ys, xs = np.mgrid[0:N, 0:N] / N
    ripples = np.sin((ys + fbm(N, 2, 3, 83) * 0.3) * 30 * np.pi) * 0.5 + 0.5
    v = 0.86 + h * 0.1 + ripples * 0.04
    return tint(v, (1, 1, 1)), h * 0.4 + ripples * 0.3, 1.5


def t_dirt():
    h = fbm(N, 8, 6, 91)
    stones = (value_noise(N, 48, 92) > 0.82).astype(float) * value_noise(N, 48, 93)
    v = 0.72 + h * 0.2 + stones * 0.1
    return tint(v, (1, 1, 1)), h * 0.6 + stones, 3.0


def t_snow():
    h = fbm(N, 8, 6, 101)
    sparkle = (value_noise(N, 256, 102) > 0.97).astype(float)
    v = 0.94 + h * 0.05 + sparkle * 0.05
    return tint(v, (1, 1, 1)), h * 0.5, 1.0


def t_bread_crust():
    f1, edge, cid = voronoi(N, 10, 111)
    h = fbm(N, 8, 5, 112) * 0.6 + np.clip(edge * 3, 0, 1) * 0.4
    v = 0.78 + h * 0.22 - (edge < 0.04) * 0.12
    return tint(v, (1, 1, 1)), h, 3.0


def t_bread_crumb():
    holes = value_noise(N, 64, 121)
    holes2 = value_noise(N, 128, 122)
    h = 1 - np.clip((holes - 0.62) * 6, 0, 1) - np.clip((holes2 - 0.7) * 5, 0, 1) * 0.6
    v = 0.9 + h * 0.1 - (1 - h) * 0.25
    return tint(v, (1, 1, 1)), h, 3.0


def t_lettuce():
    ys, xs = np.mgrid[0:N, 0:N] / N
    veins = np.abs(np.sin((xs + fbm(N, 4, 3, 131) * 0.4) * 14 * np.pi))
    v = 0.78 + (1 - veins) * 0.12 + fbm(N, 16, 3, 132) * 0.1
    h = fbm(N, 6, 5, 133) * 0.7 + (veins < 0.08) * 0.3
    return tint(v, (1, 1, 1)), h, 3.0


def t_cheese():
    h = fbm(N, 8, 4, 141) * 0.3 + 0.7
    v = 0.92 + fbm(N, 16, 3, 142) * 0.08
    return tint(v, (1, 1, 1)), h, 0.8


def t_paper():
    h = fbm(N, 16, 6, 151)
    v = 0.94 + h * 0.06
    return tint(v, (1, 1, 1)), h * 0.3, 0.8


def t_cardboard():
    ys, xs = np.mgrid[0:N, 0:N] / N
    flutes = np.sin(xs * 160 * np.pi) * 0.5 + 0.5
    fib = fbm(N, 32, 4, 161)
    v = 0.84 + fib * 0.12 + flutes * 0.03
    return tint(v, (1, 1, 1)), flutes * 0.25 + fib * 0.3, 1.2


def t_marble():
    ys, xs = np.mgrid[0:N, 0:N] / N
    t = fbm(N, 3, 6, 171)
    veins = np.abs(np.sin((xs + ys + t * 2.2) * 5 * np.pi)) ** 0.25
    v = 0.78 + veins * 0.22
    return tint(v, (1, 1, 1)), veins * 0.1, 0.4


def t_leather():
    f1, edge, cid = voronoi(N, 40, 181)
    h = np.clip(edge * 8, 0, 1) * 0.7 + fbm(N, 8, 3, 182) * 0.3
    v = 0.82 + h * 0.15
    return tint(v, (1, 1, 1)), h, 2.0


def t_bark():
    ys, xs = np.mgrid[0:N, 0:N] / N
    g = fbm(N, 4, 5, 191)
    ridges = np.abs(np.sin((xs + g * 0.3) * 12 * np.pi)) ** 0.5
    v = 0.62 + ridges * 0.3 + fbm(N, 32, 3, 192) * 0.08
    return tint(v, (1, 1, 1)), ridges, 5.0


def t_leaves():
    f1, edge, cid = voronoi(N, 18, 201)
    h = np.clip(1 - f1 * 1.6, 0, 1)
    v = 0.62 + cid * 0.3 + h * 0.08
    return tint(v, (1, 1, 1)), h, 3.0


def t_roof():
    rows = 10
    ys, xs = np.mgrid[0:N, 0:N] / N
    yr = ys * rows
    row = np.floor(yr)
    xr = xs * 6 + (row % 2) * 0.5
    fx, fy = xr % 1, yr % 1
    shape = 1 - (np.hypot(fx - 0.5, np.maximum(0, fy - 0.45) * 1.2) * 1.6)
    h = np.clip(fy * 0.7 + shape * 0.3, 0, 1)
    v = 0.75 + ((np.floor(xr) * 13 + row * 7) % 5) / 5 * 0.15 + fbm(N, 16, 3, 211) * 0.1
    v = np.where(fx < 0.03, 0.5, v)
    return tint(v, (1, 1, 1)), h, 3.0


def t_damask():
    """Goth wallpaper: an ornament repeat."""
    ys, xs = np.mgrid[0:N, 0:N] / N * 4
    fx, fy = xs % 1 - 0.5, ys % 1 - 0.5
    r = np.hypot(fx, fy * 0.8)
    a = np.arctan2(fy, fx)
    petal = (np.abs(np.sin(a * 4)) * 0.18 + 0.12 > r) & (r > 0.06)
    curl = np.abs(np.sin(r * 40 + a * 2)) < 0.15
    orn = petal | (curl & (r < 0.42) & (r > 0.3))
    stripe = (np.abs(fx) > 0.48)
    v = 0.78 + orn * 0.18 + stripe * 0.06 + fbm(N, 16, 2, 221) * 0.03
    return tint(v, (1, 1, 1)), orn * 0.4, 1.0


def t_rust():
    h = fbm(N, 6, 6, 231)
    spots = np.clip((fbm(N, 4, 5, 232) - 0.5) * 4, 0, 1)
    v = 0.8 + h * 0.15
    alb = tint(v, (1, 1, 1))
    alb = alb * (1 - spots[..., None]) + spots[..., None] * np.array([0.62, 0.36, 0.2]) * (0.8 + h[..., None] * 0.3)
    return alb, h * 0.5 + spots * 0.3, 2.0


def t_water():
    h = fbm(N, 4, 5, 241)
    ys, xs = np.mgrid[0:N, 0:N] / N
    caust = np.abs(np.sin((xs + h * 0.5) * 20) * np.sin((ys + h * 0.5) * 20))
    v = 0.85 + caust * 0.15
    return tint(v, (1, 1, 1)), h * 0.6, 1.5


def t_noise():
    h = fbm(N, 8, 5, 251)
    return tint(0.85 + h * 0.15, (1, 1, 1)), h * 0.3, 0.8


def t_plastic():
    h = value_noise(N, 128, 261) * 0.3
    return tint(0.95 + h * 0.05, (1, 1, 1)), h, 0.3


def t_meat():
    h = fbm(N, 8, 5, 271)
    marb = np.clip((fbm(N, 6, 5, 272) - 0.55) * 5, 0, 1)
    v = 0.8 + h * 0.15 + marb * 0.25
    return tint(v, (1, 1, 1)), h * 0.5, 1.2


def t_seeds():
    f1, edge, cid = voronoi(N, 16, 281)
    seed = np.clip(1 - f1 * 3, 0, 1)
    v = 0.85 + seed * 0.15 - (edge < 0.03) * 0.1
    return tint(v, (1, 1, 1)), seed, 2.0


def t_stars():
    """Night sky / magic: dark with sparkles (use with emissive)."""
    s = (value_noise(N, 256, 291) > 0.985).astype(float) + (value_noise(N, 128, 292) > 0.992).astype(float)
    neb = fbm(N, 3, 5, 293)
    v = np.clip(0.1 + neb * 0.25 + s, 0, 1)
    return tint(v, (1, 1, 1)), s * 0.1, 0.1


def t_circuit():
    """Printed circuit board traces."""
    r = np.random.default_rng(301)
    img = np.zeros((N, N))
    for _ in range(220):
        x, y = r.integers(0, N, 2)
        horiz = r.random() < 0.5
        length = r.integers(20, 160)
        w = r.integers(2, 5)
        if horiz:
            img[y:y + w, x:x + length] = 1
        else:
            img[y:y + length, x:x + w] = 1
        img[max(0, y - 4):y + 5, max(0, x - 4):x + 5] = 1
    img = np.roll(img, 0)
    v = 0.6 + img * 0.4
    return tint(v, (1, 1, 1)), img * 0.6, 2.0


def t_ice():
    f1, edge, cid = voronoi(N, 6, 311)
    cracks = (edge < 0.02).astype(float)
    v = 0.9 + fbm(N, 8, 4, 312) * 0.1 - cracks * 0.15
    return tint(v, (1, 1, 1)), fbm(N, 8, 4, 313) * 0.3 - cracks * 0.3, 1.5


TEXTURES = {k[2:]: v for k, v in globals().items() if k.startswith('t_') and callable(v)}


def ensure(name):
    """Make sure <name>.jpg and <name>_n.jpg exist; return their paths."""
    os.makedirs(OUT, exist_ok=True)
    a = os.path.join(OUT, name + '.jpg')
    n = os.path.join(OUT, name + '_n.jpg')
    if not (os.path.exists(a) and os.path.exists(n)):
        alb, h, strength = TEXTURES[name]()
        Image.fromarray((np.clip(alb, 0, 1) * 255).astype(np.uint8)).save(a, quality=88)
        Image.fromarray((normal_from_height(h, strength) * 255).astype(np.uint8)).save(n, quality=92)
    return a, n


if __name__ == '__main__':
    import sys
    names = sys.argv[1:] or list(TEXTURES)
    for k in names:
        print(k, ensure(k))
