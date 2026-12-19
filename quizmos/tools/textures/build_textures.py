"""Procedural PBR textures for Quizmos (numpy + Pillow), written to quizmos/assets/tex/.

    python3 build_textures.py [name ...]

  moon_albedo.jpg / moon_normal.jpg / moon_rough.jpg   the moon island's ground (2048², planar mapped in the game)
  road_albedo.jpg / road_normal.jpg / road_rough.jpg   tileable metal road plates (512²)
  deck_albedo.jpg / deck_normal.jpg                    tileable hexagonal deck plating (512²)
  rock_albedo.jpg / rock_normal.jpg                    tileable asteroid rock (1024²)
  planet_earth.jpg planet_gas.jpg planet_ice.jpg planet_rock.jpg   equirectangular planet surfaces (2048×1024)
Everything is generated, so it is free to use (CC0).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "tex"))
SKY = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "sky"))
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------------------------ noise
def smoothstep(t):
    return t * t * (3 - 2 * t)


def value_noise(h, w, cells_y, cells_x, rng):
    """Tileable value noise: a random grid interpolated smoothly."""
    g = rng.random((cells_y, cells_x)).astype(np.float32)
    ys = np.linspace(0, cells_y, h, endpoint=False, dtype=np.float32)
    xs = np.linspace(0, cells_x, w, endpoint=False, dtype=np.float32)
    y0 = np.floor(ys).astype(int) % cells_y
    x0 = np.floor(xs).astype(int) % cells_x
    y1 = (y0 + 1) % cells_y
    x1 = (x0 + 1) % cells_x
    ty = smoothstep(ys - np.floor(ys))[:, None]
    tx = smoothstep(xs - np.floor(xs))[None, :]
    a = g[y0][:, x0]
    b = g[y0][:, x1]
    c = g[y1][:, x0]
    d = g[y1][:, x1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fbm(h, w, base_cells, octaves, rng, gain=0.5, lac=2.0, aspect=1.0):
    out = np.zeros((h, w), np.float32)
    amp, cy, cx, total = 1.0, base_cells, max(1, int(base_cells * aspect)), 0.0
    for _ in range(octaves):
        out += amp * value_noise(h, w, int(cy), int(cx), rng)
        total += amp
        amp *= gain
        cy *= lac
        cx *= lac
    return out / total


def ridged(h, w, base_cells, octaves, rng, aspect=1.0):
    out = np.zeros((h, w), np.float32)
    amp, cy, cx = 1.0, base_cells, max(1, int(base_cells * aspect))
    for _ in range(octaves):
        n = value_noise(h, w, int(cy), int(cx), rng)
        out += amp * (1 - np.abs(n * 2 - 1))
        amp *= 0.5
        cy *= 2
        cx *= 2
    return out / 1.9


def normal_map(height, strength=1.0, tile=True):
    """Tangent-space normal map (OpenGL convention, +Y up) from a height field in 0..1."""
    hgt = height.astype(np.float32)
    if tile:
        dx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) * 0.5
        dy = (np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) * 0.5
    else:
        dx = np.gradient(hgt, axis=1)
        dy = np.gradient(hgt, axis=0)
    nx = -dx * strength * hgt.shape[1]
    ny = dy * strength * hgt.shape[0]  # rows go down, V goes up
    nz = np.ones_like(hgt)
    n = np.stack([nx, ny, nz], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)


def save(name, arr, quality=85):
    path = os.path.join(OUT if not name.startswith("planet") else SKY, name)
    Image.fromarray(arr).save(path, quality=quality, subsampling=0 if "normal" in name else 2)
    print(f"  wrote {os.path.relpath(path, os.path.dirname(OUT))} ({os.path.getsize(path) // 1024} KB)")


def gray(a):
    return (a.clip(0, 1) * 255).astype(np.uint8)


def rgb(r, g, b):
    return np.stack([gray(r), gray(g), gray(b)], -1)


def craters(h, w, rng, count, rmin, rmax, depth=1.0, tile=False, seed_pts=None):
    """Adds bowl-shaped craters with a raised rim to a height field (returns field, darkening mask)."""
    field = np.zeros((h, w), np.float32)
    dark = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pts = seed_pts if seed_pts is not None else [(rng.random() * w, rng.random() * h, rmin * (rmax / rmin) ** (rng.random() ** 2.2)) for _ in range(count)]
    for cx, cy, r in pts:
        R = int(r * 1.6) + 2
        x0, x1 = int(cx) - R, int(cx) + R
        y0, y1 = int(cy) - R, int(cy) + R
        for ox in ([-w, 0, w] if tile else [0]):
            for oy in ([-h, 0, h] if tile else [0]):
                xa, xb = max(0, x0 + ox), min(w, x1 + ox)
                ya, yb = max(0, y0 + oy), min(h, y1 + oy)
                if xa >= xb or ya >= yb:
                    continue
                d = np.hypot(xx[ya:yb, xa:xb] - (cx + ox), yy[ya:yb, xa:xb] - (cy + oy)) / r
                bowl = np.where(d < 1, -(1 - d * d) ** 1.3, 0.0)
                rim = np.where((d >= 0.85) & (d < 1.45), np.exp(-((d - 1.05) / 0.17) ** 2) * 0.35, 0.0)
                k = r / rmax
                field[ya:yb, xa:xb] += (bowl + rim) * depth * (0.35 + 0.65 * k)
                dark[ya:yb, xa:xb] += np.where(d < 1, (1 - d) * 0.5, 0.0) * (0.4 + 0.6 * k)
    return field, dark


# ------------------------------------------------------------------ textures
def moon():
    rng = np.random.default_rng(7)
    S = 1536
    base = fbm(S, S, 6, 7, rng) - 0.5
    fine = ridged(S, S, 40, 4, rng) - 0.5
    cr, dark = craters(S, S, rng, 260, 6, 90, depth=1.0)
    cr2, dark2 = craters(S, S, rng, 1800, 2, 10, depth=0.5)
    height = base * 0.35 + fine * 0.08 + cr * 0.12 + cr2 * 0.05
    height = (height - height.min()) / (height.max() - height.min())
    # albedo: light grey regolith, darker crater floors, faint warm/cool patches
    tone = 0.6 + (base * 0.22) - (dark + dark2) * 0.16 + (fine - 0.5) * 0.06 + cr * 0.12
    patches = fbm(S, S, 3, 3, rng) - 0.5
    r = tone + patches * 0.02
    g = tone + patches * 0.01
    b = tone - patches * 0.02 + 0.01
    dust = value_noise(S, S, 512, 512, rng) - 0.5
    save("moon_albedo.jpg", rgb(r + dust * 0.03, g + dust * 0.03, b + dust * 0.03), 86)
    save("moon_normal.jpg", normal_map(height, 0.012), 90)
    save("moon_rough.jpg", gray(0.86 + (fine - 0.5) * 0.15 - dark * 0.05)[..., None].repeat(3, -1), 80)


def road():
    rng = np.random.default_rng(11)
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # two plates across the road width (U) with a seam, plates every 1/3 along V
    seam_u = np.exp(-((((xx * 2) % 1) - 0.5) ** 2) / 0.0006) + np.exp(-((xx % 1 - 0.0) ** 2) / 0.0006) + np.exp(-((xx % 1 - 1.0) ** 2) / 0.0006)
    seam_v = np.exp(-((((yy * 3) % 1) - 0.5) ** 2) / 0.0004)
    seams = (seam_u + seam_v).clip(0, 1)
    plate = fbm(S, S, 8, 4, rng) - 0.5
    brushed = value_noise(S, S, 4, 256, rng) - 0.5
    height = 0.6 - seams * 0.5 + plate * 0.08 + brushed * 0.04
    # rivets near the seams
    for u in (0.08, 0.42, 0.58, 0.92):
        for v in np.arange(1 / 6, 1, 1 / 3):
            d = np.hypot(xx - u, yy - v) * S
            height += np.where(d < 7, (1 - (d / 7) ** 2) * 0.25, 0)
    scratches = (ridged(S, S, 30, 2, rng) > 0.78).astype(np.float32) * (value_noise(S, S, 6, 6, rng) > 0.6)
    height -= scratches * 0.05
    height = height.clip(0, 1)
    tone = 0.55 + plate * 0.25 + brushed * 0.12 - seams * 0.3 + scratches * 0.25
    save("road_albedo.jpg", rgb(tone, tone * 1.02, tone * 1.08), 85)
    save("road_normal.jpg", normal_map(height, 0.02), 90)
    save("road_rough.jpg", gray(0.45 + plate * 0.3 + seams * 0.3 + scratches * 0.3)[..., None].repeat(3, -1), 80)


def deck():
    rng = np.random.default_rng(5)
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # pointy-top hexagons on a tileable lattice (6 columns, 7 rows; the cells are stretched a little)
    nx, ny = 6, 7
    best = np.full((S, S), 9.0, np.float32)
    for row in range(-1, ny + 1):
        for col in range(-1, nx + 1):
            cx = (col + (0.5 if row % 2 else 0.0)) / nx
            cy = row / ny
            u = np.abs(xx - cx) * nx
            v = np.abs(yy - cy) * ny
            best = np.minimum(best, np.maximum(2 * u, 1.5 * v + u))
    edge = smoothstep(((best - 0.78) / 0.12).clip(0, 1))
    plate = fbm(S, S, 10, 4, rng) - 0.5
    height = (1 - edge) * 0.7 + plate * 0.08
    tone = 0.52 - edge * 0.3 + plate * 0.18
    save("deck_albedo.jpg", rgb(tone * 1.03, tone, tone * 0.98), 85)
    save("deck_normal.jpg", normal_map(height, 0.018), 90)


def rock():
    rng = np.random.default_rng(3)
    S = 1024
    big = fbm(S, S, 5, 6, rng) - 0.5
    cracks = ridged(S, S, 12, 5, rng)
    pits, dark = craters(S, S, rng, 400, 3, 40, depth=0.6, tile=True)
    height = big * 0.5 + (1 - cracks) * 0.25 + pits * 0.2
    height = (height - height.min()) / (height.max() - height.min())
    tone = 0.42 + big * 0.3 - cracks * 0.15 - dark * 0.1
    save("rock_albedo.jpg", rgb(tone * 1.08, tone * 0.96, tone * 0.88), 84)
    save("rock_normal.jpg", normal_map(height, 0.02), 88)


def planet_earth():
    rng = np.random.default_rng(21)
    H, W = 1024, 2048
    yy = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    land = fbm(H, W, 4, 8, rng, aspect=2) + 0.25 * (ridged(H, W, 8, 5, rng, aspect=2) - 0.5)
    land -= 0.52
    sea = land < 0
    shelf = np.exp(land * 25).clip(0, 1) * sea
    # colours
    r = np.where(sea, 0.03 + shelf * 0.08, 0.18 + land * 1.2)
    g = np.where(sea, 0.13 + shelf * 0.22, 0.34 + land * 0.9)
    b = np.where(sea, 0.42 + shelf * 0.3, 0.14 + land * 0.4)
    mountains = (land > 0.12)
    r = np.where(mountains, 0.45 + land, r)
    g = np.where(mountains, 0.4 + land * 0.8, g)
    b = np.where(mountains, 0.34 + land * 0.6, b)
    desert = (np.abs(yy) < 0.35) & (land > 0.02) & (fbm(H, W, 3, 3, rng, aspect=2) > 0.55)
    r = np.where(desert, 0.72, r)
    g = np.where(desert, 0.6, g)
    b = np.where(desert, 0.36, b)
    ice = (np.abs(yy) > 0.84 - 0.25 * (fbm(H, W, 6, 4, rng, aspect=2) - 0.5)) | (mountains & (np.abs(yy) > 0.6))
    r, g, b = np.where(ice, 0.95, r), np.where(ice, 0.97, g), np.where(ice, 1.0, b)
    clouds = (fbm(H, W, 6, 6, rng, aspect=2) - 0.45).clip(0, 1) * 1.8
    clouds = clouds.clip(0, 1) * 0.85
    r, g, b = r + (1 - r) * clouds, g + (1 - g) * clouds, b + (1 - b) * clouds
    save("planet_earth.jpg", rgb(r, g, b), 86)


def planet_gas():
    rng = np.random.default_rng(23)
    H, W = 1024, 2048
    yy = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    turb = (fbm(H, W, 3, 6, rng, aspect=4) - 0.5) * 0.35
    bands = np.sin((yy + turb) * 22) * 0.5 + 0.5
    bands2 = np.sin((yy + turb * 0.6) * 7 + 1.3) * 0.5 + 0.5
    k = bands * 0.6 + bands2 * 0.4
    # a palette from cream to rust
    c1 = np.array([0.98, 0.9, 0.72]); c2 = np.array([0.86, 0.58, 0.3]); c3 = np.array([0.55, 0.3, 0.18])
    col = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        col[..., i] = np.where(k < 0.5, c1[i] + (c2[i] - c1[i]) * (k * 2), c2[i] + (c3[i] - c2[i]) * ((k - 0.5) * 2))
    swirl = ridged(H, W, 10, 4, rng, aspect=4) - 0.5
    col += swirl[..., None] * 0.08
    # the great storm
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    d = np.hypot((xx - 0.3) * 2.2, (yy + 0.25) * 1.0) / 0.14
    storm = np.exp(-d * d) * (0.6 + 0.4 * np.sin(d * 9 + turb * 20))
    col[..., 0] += storm * 0.25
    col[..., 1] -= storm * 0.12
    col[..., 2] -= storm * 0.2
    save("planet_gas.jpg", rgb(col[..., 0], col[..., 1], col[..., 2]), 86)


def planet_ice():
    rng = np.random.default_rng(29)
    H, W = 1024, 2048
    base = fbm(H, W, 5, 6, rng, aspect=2)
    cracks = ridged(H, W, 9, 5, rng, aspect=2)
    crack_lines = smoothstep(((cracks - 0.72) / 0.1).clip(0, 1))
    r = 0.78 + base * 0.15 - crack_lines * 0.3
    g = 0.86 + base * 0.1 - crack_lines * 0.25
    b = 0.97 - crack_lines * 0.12
    frost = (fbm(H, W, 30, 3, rng, aspect=2) - 0.5) * 0.06
    save("planet_ice.jpg", rgb(r + frost, g + frost, b + frost * 0.5), 86)


def planet_rock():
    rng = np.random.default_rng(31)
    H, W = 1024, 2048
    base = fbm(H, W, 5, 7, rng, aspect=2) - 0.5
    cr, dark = craters(H, W, rng, 500, 4, 70, depth=1.0, tile=True)
    tone = 0.5 + base * 0.3 + cr * 0.12 - dark * 0.15
    save("planet_rock.jpg", rgb(tone * 1.1, tone * 0.78, tone * 0.62), 86)


JOBS = {"moon": moon, "road": road, "deck": deck, "rock": rock, "planet_earth": planet_earth, "planet_gas": planet_gas, "planet_ice": planet_ice, "planet_rock": planet_rock}
if __name__ == "__main__":
    only = sys.argv[1:]
    for name, fn in JOBS.items():
        if only and name not in only:
            continue
        print("building", name)
        fn()
