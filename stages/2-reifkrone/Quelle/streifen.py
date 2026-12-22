"""Texturstreifen der Reifkrone: behauener Eisstein, klares Eis mit inneren Rissen, Schnee, Fell, Knochen, Winterholz.
Alles rechnerisch erzeugt und in U nahtlos; jeder Streifen liefert (Farbe, Höhe) wie in werkstatt/muster.py."""
import numpy as np
from muster import *
from muster import _risse
from textur import W, rausch, sm, verlauf


def _zellen(h, seed, flaeche, streck=1.35, warp=9):
    """Unregelmäßige Felder (nahtlos in U): Feldnummer, Lage im Feld, Abstand zur Grenze."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); x, y = xy(h); wx = x + warp * rausch(h, W, 60, 60, seed + 6, 2); wy = y + warp * rausch(h, W, 60, 60, seed + 7, 2); m = max(4, int(W * h / flaeche)); K = np.stack([g.uniform(0, W, m), g.uniform(-0.1 * h, 1.1 * h, m)], 1)
    A = np.concatenate([K + [o, 0] for o in (-W, 0, W)]); d, i = cKDTree(A * [1, streck]).query(np.stack([wx, wy * streck], -1), k=2); j = i[..., 0]; return j % m, wx - A[j, 0], wy - A[j, 1], d[..., 1] - d[..., 0], g, m


def eisstein(h, seed=610):
    """Behauener Eisstein: Meißelbahnen in wechselnder Richtung, milchige Adern, feine Haarrisse mit Reif, funkelnde Körner."""
    i, dx, dy, rand, g, m = _zellen(h, seed, 5200, 1.2, 14); w = g.uniform(-0.55, 0.55, m) + np.where(g.random(m) < 0.35, np.pi / 2, 0); ph = g.uniform(0, 7, m); l = g.uniform(9, 14, m)
    q = -np.sin(w)[i] * dx + np.cos(w)[i] * dy; s = np.cos(w)[i] * dx + np.sin(w)[i] * dy; n2 = rausch(h, W, 34, 26, seed + 1, 2); z = (q + 2.2 * n2) / l[i] + ph[i]; bahn = np.abs((z % 1) - 0.5) * 2; hieb = 1 - bahn ** 2; schlag = 0.5 + 0.5 * np.sin(s / 7.0 + ph[i] * 9 + 1.5 * n2)
    grob = rausch(h, W, 150, 110, seed + 2, 3); korn = rausch(h, W, 3.2, 3.2, seed + 3); fein = rausch(h, W, 9, 8, seed + 4, 2); ad = np.exp(-(rausch(h, W, 260, 70, seed + 5, 3) / 0.10) ** 2) * sm(rausch(h, W, 90, 60, seed + 8), -0.4, 1.2); r = np.clip(_risse(h, int(W * h / 30000), seed + 9, 0.8), 0, 1); licht = np.clip(np.roll(np.roll(r, 2, 0), 1, 1) - r, 0, 1); gl = sm(rausch(h, W, 1.6, 1.6, seed + 10), 3.0, 3.8); stufe = g.normal(0, 1, m)[i]
    t = 0.72 + 0.045 * grob + 0.030 * fein + 0.020 * korn + 0.055 * (hieb - 0.6) + 0.02 * schlag * hieb + 0.018 * stufe + 0.13 * ad - 0.30 * r + 0.20 * licht + 0.22 * gl
    return verlauf(t, [(0, '#66758e'), (0.35, '#9fafc6'), (0.62, '#cfdbea'), (0.84, '#ecf3fb'), (1, '#ffffff')]), 1.5 * hieb + 0.45 * schlag * hieb + 0.9 * grob + 0.5 * fein + 0.25 * korn + 0.5 * stufe - 2.4 * r + 0.4 * ad


def eis(h, seed=640):
    """Klares Eis: Tiefe in Blau, innere Bruchflächen als weiche, einseitig auslaufende Schleier, helle Rissgrate, Luftblasen."""
    from PIL import Image, ImageDraw, ImageFilter
    tief = rausch(h, W, 240, 90, seed, 3); mitt = rausch(h, W, 60, 26, seed + 1, 2); g = np.random.default_rng(seed + 2); s = 2; F = np.zeros((h, W))
    for k in range(3):   # Schleier: Vielecke mit einer harten Kante
        B = Image.new('L', (W * s, h * s)); D = ImageDraw.Draw(B)
        for _ in range(int(W * h / 26000)):
            cx, cy = g.uniform(0, W), g.uniform(0, h); a = g.uniform(-0.6, 0.6) + (np.pi / 2 if g.random() < 0.3 else 0); L, br = g.uniform(50, 170), g.uniform(14, 48); n = 9; u = np.linspace(-0.5, 0.5, n); ob = np.c_[u * L, g.normal(0, 2.0, n)]; un = np.c_[u[::-1] * L * 0.8 + g.uniform(-10, 10), br * (1 - (2 * u) ** 2) + g.normal(0, 2, n)]
            P = np.vstack([ob, un]) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + [cx, cy]; f = int(g.uniform(60, 150))
            for o in (-W, 0, W): D.polygon([((p[0] + o) * s, p[1] * s) for p in P], fill=f)
        A = np.asarray(B.resize((W, h), Image.BOX), float) / 255; V = np.asarray(Image.fromarray((np.concatenate([A, A, A], 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(7)), float)[:, W:2 * W] / 255; F = np.maximum(F, 0.28 * A + 0.75 * np.clip(A - V, 0, 1) + 0.25 * V)
    r = np.clip(_risse(h, int(W * h / 17000), seed + 3, 0.75), 0, 1); r2 = np.clip(_risse(h, int(W * h / 60000), seed + 4, 1.5), 0, 1); bl = np.zeros((h, W))
    for _ in range(int(W * h / 1500)):
        cx, cy, q = g.uniform(0, W), g.uniform(3, h - 3), g.uniform(0.8, 3.0); X = np.arange(int(cx - 5), int(cx + 6)); Y = np.arange(max(0, int(cy - 5)), min(h, int(cy + 6)))[:, None]; d = np.hypot(X - cx, Y - cy) / q; ix = np.ix_(Y[:, 0], X % W); bl[ix] = np.maximum(bl[ix], np.exp(-((d - 0.8) / 0.35) ** 2) * 0.8 + 0.35 * (d < 0.5))
    t = 0.50 + 0.085 * tief + 0.04 * mitt + 0.42 * F + 0.34 * r + 0.55 * r2 + 0.22 * bl
    return verlauf(t, [(0, '#2a6c9e'), (0.25, '#58a4cc'), (0.5, '#93cfe8'), (0.75, '#cdf0fb'), (1, '#ffffff')]), 0.55 * tief + 0.8 * mitt + 0.4 * F - 1.3 * r - 2.0 * r2 + 0.4 * bl


def schnee(h, seed=670):
    """Lockerer Schnee: weiche Dünen, feine Körnung, einzelne Kristalle, die Licht fangen."""
    a = rausch(h, W, 90, 60, seed, 2); b = rausch(h, W, 14, 12, seed + 1, 2); k = rausch(h, W, 3.0, 3.0, seed + 2); gl = sm(rausch(h, W, 1.7, 1.7, seed + 3), 2.7, 3.6); d = sm(-b, 0.6, 2.2)
    t = 0.80 + 0.045 * a + 0.045 * b + 0.030 * k - 0.05 * d + 0.25 * gl; return verlauf(t, [(0, '#8fb0d8'), (0.45, '#c2d8f0'), (0.75, '#e8f2fc'), (0.9, '#fafdff'), (1, '#ffffff')]), 1.6 * a + 1.5 * b + 0.8 * k


def fell(h, seed=700):
    """Langes Winterfell, Strich entlang U: Strähnen mit hellen Spitzen, dazwischen dunkle Tiefe."""
    w = rausch(h, W, 160, 40, seed) * 7; x, y = xy(h); a = rausch(h, W, 70, 2.6, seed + 1); b = rausch(h, W, 46, 5.5, seed + 2); f = rausch(h, W, 120, 1.4, seed + 3); s = 0.5 + 0.5 * np.sin((y + w) * 2 * np.pi / (h / max(1, round(h / 13))) + 2.2 * rausch(h, W, 60, 16, seed + 4))
    t = 0.66 + 0.10 * a + 0.08 * b + 0.05 * f + 0.12 * (s - 0.5); return grau(t, (1, 0.985, 0.965)), 1.2 * a + 1.3 * b + 1.3 * s


def knochen(h, seed=720):
    """Alter Knochen: Längsfasern, Poren, wenige lange Risse, vom Frost gebleicht."""
    f = rausch(h, W, 180, 3.0, seed); g_ = rausch(h, W, 120, 60, seed + 1, 3); p = sm(rausch(h, W, 6, 3.4, seed + 2), 1.9, 2.7); r = sm(rausch(h, W, 240, 2.6, seed + 3), 2.3, 3.0)
    t = 0.77 + 0.05 * g_ + 0.03 * f - 0.18 * p - 0.42 * r; return verlauf(t, [(0, '#7d6a58'), (0.4, '#c4b196'), (0.7, '#ebdfc8'), (1, '#fffbf0')]), 0.5 * f + 0.6 * g_ - 1.6 * p - 2.6 * r
