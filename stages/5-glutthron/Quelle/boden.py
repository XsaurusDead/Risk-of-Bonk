"""Bodenbilder des Höllenschlunds (nahtlos kachelbar): Sechseckplatten mit Glutfugen, Fels für Kuppel und Unterbauten, Lava (Schollen, Rauschen).
  python3 boden.py  ->  Texturen/GT_Boden.jpg, GT_Boden_Relief.jpg, GT_Fels.jpg, GT_Lavafeld.jpg"""
import os, numpy as np
from PIL import Image
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Texturen')


def rausch(n, f, seed, okt=4, p=0.5):
    """Nahtloses Wertrauschen, f Zellen je Kachel."""
    g = np.random.default_rng(seed); o = np.zeros((n, n)); s = 0
    for k in range(okt):
        m = f * 2 ** k; G = g.uniform(-1, 1, (m, m)); t = np.arange(n) / n * m; i = t.astype(int); u = t - i; u = u * u * u * (u * (u * 6 - 15) + 10); j = (i + 1) % m; i %= m
        a = G[i][:, i] * (1 - u) + G[i][:, j] * u; b = G[j][:, i] * (1 - u) + G[j][:, j] * u; o += p ** k * (a * (1 - u[:, None]) + b * u[:, None]); s += p ** k
    return o / s


def zellen(P, n, wx=None, wy=None, seite=1.0):
    """Abstand zum nächsten und zweitnächsten Punkt, Nummer der Zelle (nahtlos). P in 0..1"""
    y, x = np.mgrid[0:n, 0:n] / n; x = x + (0 if wx is None else wx); y = y + (0 if wy is None else wy); F1 = np.full((n, n), 9.0); F2 = F1.copy(); I = np.zeros((n, n), int); D1 = np.zeros((n, n, 2)); kante = np.full((n, n), 9.0); Q = []
    for i, (px, py) in enumerate(P):
        dx = (x - px + 0.5) % 1 - 0.5; dy = ((y - py + 0.5) % 1 - 0.5) * seite; d = dx * dx + dy * dy; m = d < F1; F2 = np.where(m, F1, np.minimum(F2, d)); I = np.where(m, i, I); D1[m] = np.stack([dx, dy], -1)[m]; F1 = np.where(m, d, F1); Q.append((px, py))
    for i, (px, py) in enumerate(Q):   # genauer Abstand zur Zellkante
        dx = (x - px + 0.5) % 1 - 0.5; dy = ((y - py + 0.5) % 1 - 0.5) * seite
        ax, ay = D1[..., 0] - dx, D1[..., 1] - dy; l = np.hypot(ax, ay); ok = (I != i) & (l > 1e-6); mx, my = (D1[..., 0] + dx) / 2, (D1[..., 1] + dy) / 2; e = np.where(ok, np.abs(mx * ax + my * ay) / np.maximum(l, 1e-6), 9); kante = np.minimum(kante, e)
    return np.sqrt(F1), np.sqrt(F2), I, kante, D1


def kanten(P, n, wx, wy, k=7):
    """Nur der Abstand zur Zellkante, für viele Punkte (Nachbarsuche statt aller Punkte je Bild)."""
    from scipy.spatial import cKDTree
    y, x = np.mgrid[0:n, 0:n] / n; X = np.stack([(x + wx) % 1, (y + wy) % 1], -1).reshape(-1, 2).astype(np.float32); R = np.concatenate([P + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); R = R[(np.abs(R - 0.5) < 0.9).all(1)]; out = np.empty(len(X), np.float32); T = cKDTree(R)
    for a in range(0, len(X), 1 << 20):
        q = X[a:a + (1 << 20)]; _, i = T.query(q, k, workers=-1); A = R[i[:, :1]]; B = R[i[:, 1:]]; d = B - A; m = (A + B) / 2 - q[:, None]; out[a:a + len(q)] = (np.abs((m * d).sum(-1)) / np.maximum(np.linalg.norm(d, axis=-1), 1e-6)).min(1)
    return out.reshape(n, n)


def relief(h, s): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s; n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def speichern(a, name, q=90, voll=False):   # voll: Farbe ohne Unterabtastung und mit feinem Korn gespeichert – in den dunklen Platten waren sonst die 8 × 8-Blöcke zu sehen
    if voll: a = a + np.random.default_rng(1).uniform(-1.6, 1.6, a.shape) / 255   # je Farbkanal, damit auch die Farbtöne keine Stufen bilden
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(ZIEL, name), quality=q, **(dict(subsampling=0, optimize=True) if voll else {}))
def misch(a, b, t): return a + (b - a) * t[..., None]
def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def boden(n=1024, zusatz=''):
    """Köpfe sechseckiger Säulen: 6 × 6 (Reihen versetzt), Fugen mit Schlacke. Alpha-Ersatz: die Glutfugen stecken als eigener Kanal im Reliefbild (B)."""
    g = np.random.default_rng(5); K = 6; P = [((i + 0.5 * (j % 2) + g.uniform(-0.05, 0.05)) / K, (j + g.uniform(-0.05, 0.05)) / K) for j in range(K) for i in range(K)]
    w1, w2 = rausch(n, 8, 1, 4) * 0.006, rausch(n, 8, 2, 4) * 0.006; F1, F2, I, e, D = zellen(P, n, w1, w2); r1, r2, r3 = rausch(n, 6, 3, 6, 0.6), rausch(n, 24, 4, 4), rausch(n, 96, 5, 3); ton = g.uniform(0.72, 1.12, len(P))[I]; kipp = (g.uniform(-1, 1, (len(P), 2))[I] * D).sum(-1) * 2.2
    br = 0.0075 + 0.004 * r2; fuge = stufe(br * 1.5, br * 0.5, e); fase = stufe(0.020, br, e)
    ab = stufe(0.30, 0.50, rausch(n, 10, 6, 3)) * stufe(0.05, 0.012, e); ringe = 0.5 + 0.5 * np.sin(F1 * 420 + 8 * r1)   # abgeplatzte Ecken, Wachstumsringe
    v1, v2 = w1 * 1.6 + rausch(n, 40, 61, 3) * 0.0035, w2 * 1.6 + rausch(n, 40, 62, 3) * 0.0035; gr = np.random.default_rng(21); er = kanten(gr.uniform(0, 1, (46, 2)), n, v1, v2); ef = kanten(gr.uniform(0, 1, (210, 2)), n, v1, v2)   # Risse: Kanten grober und feiner Bruchstücke, nur stellenweise offen
    offen = stufe(0.02, 0.30, rausch(n, 5, 30, 3)); riss = np.maximum(stufe(0.0030, 0.0008, er) * offen, stufe(0.0016, 0.0004, ef) * 0.55 * stufe(0.18, 0.42, rausch(n, 6, 31, 3)))
    r4, r5 = rausch(n, 200, 63, 2), rausch(n, 60, 64, 3); pore = stufe(0.42, 0.62, r4 * 0.6 + r5 * 0.6) * (1 - fuge)   # Körnung und Gasblasen des Basalts
    h = 0.55 + 0.05 * r1 + 0.03 * r2 + 0.015 * r3 + kipp * 0.35 + 0.012 * ringe * (0.5 + 0.5 * r1) - 0.42 * fuge - 0.10 * fase - 0.09 * ab - 0.13 * riss + 0.010 * r4 - 0.05 * pore
    c = misch(np.array([0.30, 0.265, 0.275]), np.array([0.46, 0.415, 0.41]), np.clip(0.5 + 0.8 * r1 + 0.3 * r2, 0, 1)) * ton[..., None]; c *= (1 + 0.13 * r3 + 0.10 * r4 + 0.08 * r5 + 0.05 * (ringe - 0.5) - 0.30 * pore)[..., None]; c = misch(c, c * 1.45, np.clip(fase - fuge, 0, 1) * (0.35 + 0.65 * np.clip(0.5 + r2, 0, 1))); c = misch(c, np.array([0.50, 0.44, 0.42]) * 0.9, ab * 0.5); c = misch(c, np.array([0.075, 0.055, 0.055]), np.clip(fuge + riss * 0.8, 0, 1)); c = misch(c, np.array([0.36, 0.34, 0.35]), stufe(0.25, 0.6, rausch(n, 5, 9, 5)) * 0.35 * (1 - fuge))
    N = relief(h, n / 1024 * 22); gl = np.clip(fuge * (0.45 + 0.9 * np.clip(0.5 + rausch(n, 9, 11, 3), 0, 1)) + riss * 0.9, 0, 1); hof = stufe(0.045, 0.0, e) * 0.28; speichern(c, f'GT_Boden{zusatz}.jpg', 96, True); speichern(np.stack([N[..., 0] * 0.5 + 0.5, N[..., 1] * 0.5 + 0.5, np.clip(gl + hof, 0, 1)], -1), f'GT_Boden_Relief{zusatz}.jpg', 92)


def fels(n=1024):
    """Gebrochener Basalt: Farbe, Höhe im gleichen Bild (Helligkeit)."""
    g = np.random.default_rng(8); w1, w2 = rausch(n, 5, 41, 5) * 0.05, rausch(n, 5, 42, 5) * 0.05; P = g.uniform(0, 1, (44, 2)); F1, F2, I, e, D = zellen(P, n, w1, w2); r1, r2, r3 = rausch(n, 5, 43, 7, 0.62), rausch(n, 20, 44, 5, 0.6), rausch(n, 128, 45, 2); kipp = (g.uniform(-1, 1, (len(P), 2))[I] * D).sum(-1)
    h = 0.5 + 0.9 * kipp + 0.10 * r1 + 0.06 * r2 + 0.02 * r3 - 0.20 * stufe(0.012, 0.0, e); N = relief(h, 26); li = np.clip(N @ np.array([-0.42, 0.62, 0.66]), 0, 1); t = np.clip(0.5 + 0.7 * r1 + 0.25 * r2, 0, 1); c = misch(np.array([0.24, 0.205, 0.215]), np.array([0.44, 0.385, 0.385]), t) * (0.35 + 1.05 * li)[..., None] * g.uniform(0.82, 1.15, len(P))[I][..., None]; c *= (1 - 0.65 * stufe(0.010, 0.0, e))[..., None]; speichern(c, 'GT_Fels.jpg', 95, True)


def lava(n=1024):
    """R = Abstand zur Schollenkante (0 = Naht), G = weiches Rauschen, B = feine Haut (Stricklava)."""
    g = np.random.default_rng(12); K = 7; P = [((i + g.uniform(0.08, 0.92)) / K, (j + g.uniform(0.08, 0.92)) / K) for j in range(K) for i in range(K)]; w1, w2 = rausch(n, 6, 51, 5) * 0.035, rausch(n, 6, 52, 5) * 0.035; F1, F2, I, e, D = zellen(P, n, w1, w2)
    P2 = g.uniform(0, 1, (150, 2)); _, _, _, e2, _ = zellen(P2, n, w1 * 0.6, w2 * 0.6); r = np.clip(e / 0.055, 0, 1) ** 0.75; r = np.minimum(r, 0.42 + 0.58 * np.clip(e2 / 0.018, 0, 1) ** 0.7) * 0.94 + 0.03 * (1 + rausch(n, 40, 53, 3)); s = np.clip(0.5 + 0.9 * rausch(n, 4, 54, 5), 0, 1); str_ = np.abs(np.sin(F1 * 170 + 9 * rausch(n, 7, 55, 4))) ** 0.6; b = np.clip(0.25 + 0.5 * str_ + 0.35 * rausch(n, 30, 56, 4), 0, 1); speichern(np.stack([r, s, b], -1), 'GT_Lavafeld.jpg', 93)


if __name__ == '__main__':
    import sys; [{'boden': boden, 'fein': lambda: boden(2048, '_fein'), 'fels': fels, 'lava': lava}[k]() for k in (sys.argv[1:] or ('boden', 'fein', 'fels', 'lava'))]   # _fein: Fassung für den PC
