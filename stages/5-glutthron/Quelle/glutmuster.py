"""Texturstreifen des Höllenschlunds: Basaltsäule, Obsidian, Lava mit Kruste, erkaltete Stricklava, Glutader, geschmiedetes Eisen, Knochen, Horn, Schuppen, Asche.
Alles rechnerisch erzeugt und in U nahtlos; jeder Streifen liefert (Farbe, Höhe). Lava und Ader leuchten: im Stoff GT_Lava ist die Farbe zugleich das Leuchtbild."""
import numpy as np
from muster import W, rausch, sm, verlauf, xy, grau, _risse


def _zellen(h, n, seed, warp=9, sy=1.0, wf=60):
    """Voronoi mit verbogenen Kanten: (Abstand zur Kante, Nummer der Zelle, dx, dy zum Kern), in U nahtlos."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); x, y = xy(h); wx = x + warp * rausch(h, W, wf, wf, seed + 6, 2); wy = (y + warp * rausch(h, W, wf, wf, seed + 7, 2)) * sy
    K = np.stack([g.uniform(0, W, n), g.uniform(-0.12 * h, 1.12 * h, n) * sy], 1); A = np.concatenate([K + [o, 0] for o in (-W, 0, W)]); d, i = cKDTree(A).query(np.stack([wx, wy], -1), k=2); return d[..., 1] - d[..., 0], i[..., 0] % n, wx - A[i[..., 0], 0], wy - A[i[..., 0], 1]


def basalt(h, seed=700):
    """Basalt, U läuft an der Säule entlang: flache Meißelbänder quer dazu, Blasen, Haarrisse, helle Körner."""
    qu = rausch(h, W, 26, 320, seed, 2); st = np.tanh(2.2 * qu); wol = rausch(h, W, 210, 120, seed + 1, 3); k = rausch(h, W, 5, 5, seed + 2, 2); blase = sm(rausch(h, W, 8, 7, seed + 3), 1.75, 2.35); gr = sm(rausch(h, W, 13, 11, seed + 8), 1.9, 2.4); lang = rausch(h, W, 260, 5, seed + 9)
    r = np.clip(_risse(h, int(W * h / 24000), seed + 4, 0.9), 0, 1); li = np.clip(np.roll(np.roll(r, 2, 0), 1, 1) - r, 0, 1); korn = sm(rausch(h, W, 3, 3, seed + 5), 2.1, 2.9)
    t = 0.68 + 0.050 * wol + 0.032 * st + 0.045 * k + 0.02 * lang - 0.20 * blase - 0.10 * gr - 0.42 * r + 0.16 * li + 0.12 * korn
    return verlauf(t, [(0, '#5a5456'), (0.35, '#938c8c'), (0.65, '#cdc6c2'), (0.85, '#ece7e2'), (1, '#ffffff')]), 1.5 * st + 0.7 * wol + 0.75 * k - 2.6 * blase - 1.6 * gr - 3.2 * r


def obsidian(h, seed=720):
    """Vulkanglas: muschelige Brüche mit Wellenringen, feine Fließbänder."""
    e, i, dx, dy = _zellen(h, int(W * h / 9000), seed, 5); g = np.random.default_rng(seed); n = i.max() + 1; ox, oy = g.normal(0, 60, n), g.normal(0, 60, n); R = np.hypot(dx + ox[i], dy + oy[i]); wel = np.sin(R * 0.42) * np.exp(-R / 95); fl = rausch(h, W, 420, 9, seed + 1, 2); kante = 1 - sm(e, 0, 2.4)
    t = 0.72 + 0.05 * g.normal(0, 1, n)[i] + 0.05 * wel + 0.035 * fl + 0.22 * kante; return grau(t, (1, 0.985, 1)), 3.0 * wel + 2.4 * kante + 0.012 * (dx * ox[i] + dy * oy[i])


HEISS = [(0, '#120a0a'), (0.30, '#1d0f0d'), (0.42, '#4a0c04'), (0.56, '#b42404'), (0.70, '#ff5a0a'), (0.84, '#ffa428'), (0.95, '#ffdc70'), (1, '#fff4bc')]


def lava(h, seed=740):
    """Zähe Lava mit Kruste: dunkle, gerippte Schollen, dazwischen glühende Spalten, die zur Mitte heller werden."""
    e, i, dx, dy = _zellen(h, int(W * h / 7000), seed, 13); e2, _, _, _ = _zellen(h, int(W * h / 1500), seed + 20, 7); g = np.random.default_rng(seed); n = i.max() + 1; warm = g.uniform(-0.05, 0.12, n)[i]; ri = np.sin(np.hypot(dx * 1.0 + g.normal(0, 30, n)[i], dy + g.normal(0, 30, n)[i]) * 0.55); fl = rausch(h, W, 120, 60, seed + 2, 3)
    breit = np.clip(4.6 + 1.7 * rausch(h, W, 90, 50, seed + 3), 2.0, 8.0); s = np.exp(-(e / np.maximum(breit, 2.0)) ** 1.35); f = np.exp(-(e2 / 2.0) ** 1.2) * (0.42 + 0.25 * fl); hof = np.exp(-(e / 24) ** 1.1)
    t = 0.20 + warm + 0.045 * ri + 0.04 * fl + 0.82 * s + 0.26 * np.clip(f, 0, 1) + 0.24 * hof; return verlauf(t, HEISS), 2.6 * sm(e, 0, 9) + 0.9 * ri * sm(e, 4, 14) + 0.5 * fl - 1.6 * np.clip(f, 0, 1)


def kruste(h, seed=760):
    """Stricklava: gebogene Wülste, matt und grau, einfärbbar."""
    x, y = xy(h); w = rausch(h, W, 170, 60, seed) * 26 + rausch(h, W, 60, 30, seed + 1) * 7; ph = (x + 34 * np.cos(y / h * np.pi * 2.4 + rausch(h, W, 300, 200, seed + 2)) + w) * 2 * np.pi * 96 / W; s = np.sin(ph); wulst = np.abs(np.cos(ph / 2)) ** 0.6; k = rausch(h, W, 6, 6, seed + 3, 2); fl = rausch(h, W, 160, 90, seed + 4, 2); p = sm(rausch(h, W, 7, 6, seed + 5), 1.8, 2.5)
    t = 0.52 + 0.24 * wulst + 0.05 * k + 0.06 * fl - 0.16 * p; return verlauf(t, [(0, '#4e4848'), (0.4, '#96908c'), (0.7, '#d6cfc8'), (1, '#fffaf2')]), 3.6 * wulst + 0.7 * k - 1.4 * p


def ader(h, seed=780):
    """Glutader für schmale Bänder (V quer über das Band): Gesteinsrand, roter Hof, heller Kern mit wechselnder Breite."""
    x, y = xy(h); v = np.abs((y + 0.5) / h * 2 - 1); a = rausch(h, W, 60, 400, seed); b = rausch(h, W, 14, 300, seed + 1); z = rausch(h, W, 24, 10, seed + 2, 2); br = np.clip(0.30 + 0.09 * a + 0.05 * b, 0.12, 0.6); q = np.clip(1 - v / (br * 2.1) + 0.05 * z, 0, 1); t = 0.24 + 0.80 * q ** 0.8 + 0.02 * z; return verlauf(t, HEISS), -3.5 * q


def eisen(h, seed=800):
    """Handgeschmiedetes Eisen: Hammerdellen mit eigenen Flächen, Schürfspuren, Zunderflecken."""
    e, i, dx, dy = _zellen(h, int(W * h / 330), seed, 3, wf=26); g = np.random.default_rng(seed); n = i.max() + 1; m = g.uniform(-1, 1, n)[i]; r2 = np.clip(np.hypot(dx, dy) / 13, 0, 1.4); kr = rausch(h, W, 110, 1.3, seed + 1); zu = sm(rausch(h, W, 50, 34, seed + 2, 2), 0.9, 2.2); f = rausch(h, W, 4, 4, seed + 3)
    t = 0.74 + 0.045 * m + 0.085 * r2 ** 2 + 0.03 * kr - 0.17 * zu + 0.02 * f; return grau(t, (1, 0.985, 0.97)), 2.4 * r2 ** 2 + 0.25 * kr - 0.5 * zu + 0.35 * f * zu


def knochen(h, seed=820):
    x, y = xy(h); fa = rausch(h, W, 190, 3.0, seed); fl = rausch(h, W, 170, 50, seed + 1, 2); p = sm(rausch(h, W, 9, 4, seed + 2), 1.8, 2.6); r = sm(rausch(h, W, 240, 2.0, seed + 3), 2.0, 2.8); t = 0.76 + 0.045 * fa + 0.07 * fl - 0.24 * p - 0.30 * r
    return verlauf(t, [(0, '#6c5238'), (0.35, '#b89a70'), (0.65, '#e6d3ac'), (0.85, '#f8ecce'), (1, '#fffaea')]), 0.7 * fa + 0.4 * fl - 1.6 * p - 2.0 * r


def horn(h, seed=840):
    """Horn: Wachstumsringe quer, feine Längsfaser; U läuft zur Spitze."""
    x, y = xy(h); w = rausch(h, W, 90, 60, seed) * 5; s = ((x + w) * 72 / W) % 1; ring = np.where(s < 0.78, s / 0.78, (1 - s) / 0.22); fa = rausch(h, W, 120, 1.8, seed + 1); fl = rausch(h, W, 180, 50, seed + 2, 2); t = 0.60 + 0.22 * ring + 0.05 * fa + 0.06 * fl; return grau(t, (1, 0.97, 0.93)), 2.6 * ring + 0.5 * fa


def schuppe(h, seed=860):
    """Drachenschuppen in versetzten Reihen, Spitze nach +U; Kiel in der Mitte."""
    x, y = xy(h); bu, bv = W / 64, h / 3.0; best = np.full((h, W), 9.0); hoe = np.zeros((h, W)); num = np.zeros((h, W)); g = np.random.default_rng(seed); Z = g.uniform(-1, 1, (70, 6)); tief = np.full((h, W), -9.0)
    for r in range(-1, 5):
        for q in range(3):
            c = np.floor(x / bu) - 1 + q; cx = (c + 0.5) * bu + (0.5 * bu if r % 2 else 0); cy = r * bv * 0.5 + bv * 0.25; dx = (x - cx) / (bu * 0.98); dy = (y - cy) / (bv * 0.62); d = np.abs(dy) ** 1.7 + np.abs(dx) ** 2.0; innen = d < 1; z = dx * 1.2 + 0.5 - d * 0.55; nimm = innen & (z > tief); tief = np.where(nimm, z, tief); best = np.where(nimm, d, best); hoe = np.where(nimm, np.maximum(0, 1 - d) ** 0.5 + 0.8 * dx + 0.35 * np.exp(-(dy / 0.10) ** 2), hoe); num = np.where(nimm, Z[(c.astype(int) % 64), r + 1], num)
    ra = sm(best, 0.62, 1.0); f = rausch(h, W, 60, 4, seed + 1); t = 0.70 + 0.05 * num + 0.12 * np.clip(hoe, 0, 1.4) - 0.40 * ra + 0.03 * f; return grau(t, (1, 0.985, 0.97)), 3.4 * hoe - 1.8 * ra


def asche(h, seed=880):
    n = rausch(h, W, 60, 22, seed, 3); k = rausch(h, W, 3, 3, seed + 1); f = sm(rausch(h, W, 6, 5, seed + 2), 1.7, 2.4); t = 0.70 + 0.09 * n + 0.05 * k + 0.16 * f; return grau(t, (1, 0.985, 0.97)), 0.9 * n + 0.6 * k + 0.6 * f
