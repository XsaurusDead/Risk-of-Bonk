"""Weitere Texturstreifen für die Stage-Pakete: Rinde, Birke, Putz, Moos, Blatt, Halm, Blüte, Pilz, Stroh, Ziegel, Fels.
Alles rechnerisch erzeugt und in U nahtlos. Jeder Streifen liefert (Farbe, Höhe)."""
import numpy as np
from textur import W, rausch, lerp, hexc, sm, verlauf, holz, stein, samt, leder, metall, papier, seil, erde, linie


def xy(h): y, x = np.mgrid[0:h, 0:W].astype(float); return x, y
def grau(t, c=(1, 1, 1)): return np.repeat(np.clip(t, 0, 1)[..., None], 3, 2) * np.array(c)


def rinde(h, seed=400):
    """Tiefe, längs verlaufende Furchen (Faser entlang U), dazwischen Platten mit Querrissen."""
    x, y = xy(h); w = rausch(h, W, 300, 26, seed) * 9 + rausch(h, W, 90, 14, seed + 1) * 4
    f = np.full((h, W), 0.0)
    for k, (n, st) in enumerate(((7, 1.0), (13, 0.55))): p = (y + w * (1 + 0.4 * k)) * n / h; f = np.maximum(f, st * (1 - sm(np.abs((p % 1) - 0.5) * 2, 0.0, 0.42)))
    quer = sm(rausch(h, W, 15, 40, seed + 2), 1.35, 2.2) * 0.7; f = np.maximum(f, quer); faser = rausch(h, W, 90, 2.2, seed + 3); fl = rausch(h, W, 260, 60, seed + 4)
    t = 0.72 - 0.50 * f + 0.06 * faser + 0.07 * fl; return verlauf(t, [(0, '#3c322c'), (0.3, '#86786c'), (0.6, '#c9baa8'), (0.85, '#ecdfcc'), (1, '#fffaf0')]), -3.4 * f + 0.5 * faser + 0.4 * fl


def birke(h, seed=430):
    """Weiße Birkenrinde: dunkle Querstriche (quer zum Stamm = entlang V), papierdünne Risse."""
    st = sm(rausch(h, W, 7, 34, seed), 1.45, 2.2); gr = sm(rausch(h, W, 40, 46, seed + 1, 2), 1.7, 2.4); n = rausch(h, W, 120, 60, seed + 2, 2); f = rausch(h, W, 3, 30, seed + 3)
    t = 0.86 + 0.05 * n + 0.03 * f - 0.72 * np.maximum(st, gr); return verlauf(t, [(0, '#1e1a1e'), (0.3, '#6a5f5c'), (0.6, '#d8cec4'), (1, '#fffdf8')]), -1.2 * st - 1.8 * gr + 0.4 * f


def putz(h, seed=440):
    n = rausch(h, W, 90, 70, seed, 3); k = rausch(h, W, 7, 7, seed + 1, 2); t = 0.76 + 0.05 * n + 0.035 * k
    return verlauf(t, [(0, '#a8987e'), (0.5, '#e0d2b4'), (0.8, '#f8eed6'), (1, '#fffaec')]), 0.40 * n + 0.55 * k


def moos(h, seed=450):
    a = rausch(h, W, 11, 11, seed, 2); b = rausch(h, W, 46, 40, seed + 1, 2); c = sm(rausch(h, W, 4, 4, seed + 2), 0.8, 2.2); t = 0.68 + 0.075 * a + 0.06 * b + 0.16 * c
    return grau(t, (1, 1, 0.96)), 1.7 * a + 1.0 * b + 0.8 * c


def blatt(h):
    """Acht Blätter nebeneinander (je 256 Pixel, Mittelrippe entlang U): Rippe, Seitennerven, hellere Spitze."""
    x, y = xy(h); u = (x % 256) / 256; v = (y - h / 2) / (h / 2); i = (x // 256).astype(int); nk = np.array([7, 9, 6, 10, 8, 7, 11, 5])[i]
    rippe = np.exp(-(v / 0.06) ** 2) * (1 - 0.5 * u); s = np.abs(((u * nk - np.abs(v) * 1.5) % 1) - 0.5) * 2; neben = sm(s, 0.80, 1.0) * (1 - 0.4 * np.abs(v)); feld = sm(s, 0.0, 0.8)
    n = rausch(h, W, 26, 20, 460, 2); t = 0.76 + 0.045 * n + 0.20 * rippe + 0.11 * neben - 0.07 * feld - 0.08 * sm(np.abs(v), 0.6, 1.0) + 0.14 * (u - 0.5)
    return grau(t, (1, 1, 0.95)), -1.6 * neben - 2.0 * rippe + 0.7 * feld


def halm(h):
    """Grashalm: feine Längsadern, helle Mittelrippe, dunkler Fuß; u läuft vom Fuß zur Spitze (je 256 Pixel ein Halm)."""
    x, y = xy(h); u = (x % 256) / 256; v = (y - h / 2) / (h / 2); ad = 0.5 + 0.5 * np.cos(v * 6 * np.pi); f = rausch(h, W, 80, 2, 470); t = 0.50 + 0.38 * u + 0.05 * ad + 0.03 * f + 0.14 * np.exp(-(v / 0.12) ** 2)
    return grau(t, (1, 1, 0.94)), 0.9 * ad + 0.3 * f - 1.2 * np.exp(-(v / 0.1) ** 2)


def bluete(h):
    """Blütenblatt: strahlige Adern, Verlauf vom satten Grund zur hellen Kante."""
    x, y = xy(h); u = (x % 256) / 256; v = (y - h / 2) / (h / 2); ad = 0.5 + 0.5 * np.cos(v * (5 + 3 * u) * np.pi); f = rausch(h, W, 50, 3, 480); t = 0.66 + 0.24 * u + 0.05 * ad * u + 0.03 * f - 0.08 * np.exp(-(v / 0.10) ** 2)
    return grau(t), 0.8 * ad


def pilz(h):
    n = rausch(h, W, 60, 30, 490, 2); f = rausch(h, W, 5, 5, 491); s = sm(rausch(h, W, 12, 12, 492), 1.7, 2.3); t = 0.80 + 0.05 * n + 0.02 * f - 0.10 * s; return grau(t, (1, 0.995, 0.98)), 0.4 * n + 0.3 * f - 0.8 * s


def lamelle(h):
    x, y = xy(h); s = 0.5 + 0.5 * np.cos(2 * np.pi * x / 16); f = rausch(h, W, 4, 60, 495); return grau(0.52 + 0.42 * s + 0.03 * f, (1, 0.97, 0.9)), 3.5 * s


def stroh(h):
    a = rausch(h, W, 120, 1.7, 500); b = rausch(h, W, 60, 4, 501); t = 0.62 + 0.14 * a + 0.10 * b; return verlauf(t, [(0, '#7a5320'), (0.4, '#c8953e'), (0.7, '#f0cc72'), (1, '#fff2b8')]), 1.9 * a + 0.8 * b


def ziegel(h):
    n = rausch(h, W, 70, 50, 510, 2); k = rausch(h, W, 6, 6, 511, 2); p = sm(rausch(h, W, 5, 5, 512), 1.9, 2.6); t = 0.76 + 0.08 * n + 0.05 * k - 0.24 * p; return grau(t, (1, 0.985, 0.97)), 0.8 * n + 0.8 * k - 1.8 * p


def _risse(h, n, seed, dick=1.0):
    """Kurze, zackige Risse mit Ästen, in U nahtlos: Deckung 0..1."""
    from PIL import Image, ImageDraw
    g = np.random.default_rng(seed); s = 2; B = Image.new('L', (W * s, h * s)); D = ImageDraw.Draw(B)
    def zug(x, y, a, l, d):
        while l > 0 and d > 0.4:
            st = g.uniform(5, 17); a2 = a + g.normal(0, 0.55); x1, y1 = x + np.cos(a2) * st, y + np.sin(a2) * st
            for o in (-W, 0, W): D.line([((x + o) * s, y * s), ((x1 + o) * s, y1 * s)], fill=int(min(255, 110 + 60 * d)), width=max(1, int(round(d * s * 0.8))))
            if g.random() < 0.16 and d > 0.8: zug(x1, y1, a + g.choice([-1, 1]) * g.uniform(0.6, 1.2), l * 0.4, d * 0.65)
            x, y = x1, y1; l -= st; d *= 0.965
    for _ in range(n): zug(g.uniform(0, W), g.uniform(-0.1, 1.1) * h, g.uniform(0, 6.283), g.uniform(45, 170), dick * g.uniform(1.0, 2.0))
    return np.asarray(B.resize((W, h), Image.BOX), float) / 255


def fels(h, seed=520):
    """Heller, tönbarer Fels: kleine Bruchflächen mit eigener Neigung, zackige Risse mit heller Kante, Körnung. Keine durchlaufenden Adern."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); x, y = xy(h); wx = x + 9 * rausch(h, W, 60, 60, seed + 6, 2); wy = y + 9 * rausch(h, W, 60, 60, seed + 7, 2); m = int(W * h / 2600); K = np.stack([g.uniform(0, W, m), g.uniform(-0.1 * h, 1.1 * h, m)], 1); A = np.concatenate([K + [o, 0] for o in (-W, 0, W)]); d, i = cKDTree(A).query(np.stack([wx, wy * 1.35], -1), k=2); i0 = i[..., 0] % m
    nei = g.normal(0, 1, (m, 2)); flach = nei[i0, 0] * (wx - A[i[..., 0], 0]) / 26 + nei[i0, 1] * (wy * 1.35 - A[i[..., 0], 1]) / 26; grat = 1 - sm(d[..., 1] - d[..., 0], 0.0, 5.0); stufe = g.normal(0, 1, m)[i0]
    n = rausch(h, W, 150, 110, seed, 3); k = rausch(h, W, 5, 5, seed + 1, 2); gr = rausch(h, W, 460, 170, seed + 2); r = np.clip(_risse(h, int(W * h / 21000), seed + 3), 0, 1); licht = np.clip(np.roll(np.roll(r, 2, 0), 1, 1) - r, 0, 1); po = sm(rausch(h, W, 8, 6, seed + 5), 2.2, 3.0)
    t = 0.74 + 0.045 * n + 0.035 * k + 0.035 * gr + 0.030 * np.clip(flach, -2, 2) + 0.022 * stufe + 0.05 * grat - 0.40 * r + 0.13 * licht - 0.10 * po
    return verlauf(t, [(0, '#6c6864'), (0.35, '#a8a49e'), (0.65, '#dad6ce'), (0.85, '#f1eee8'), (1, '#ffffff')]), 1.0 * n + 0.55 * k + 1.5 * np.clip(flach, -2, 2) + 0.5 * stufe + 0.5 * grat - 3.0 * r - 1.4 * po


def weiss(h): return np.ones((h, W, 3)), np.zeros((h, W))


def atlas(streifen, teile, tiefe=0.55):
    F = np.zeros((W, W, 3)); Nm = np.zeros((W, W, 3)); Nm[..., 2] = 1; oben = 0
    for k, (y0, h, _, _) in streifen.items():
        assert y0 == oben, (k, y0, oben); oben += h; c, hh = teile[k]; F[y0:y0 + h] = c; dx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) * 0.5; dy = np.gradient(hh, axis=0)
        n = np.stack([-dx * tiefe, dy * tiefe, np.ones_like(hh)], -1); Nm[y0:y0 + h] = n / np.linalg.norm(n, axis=-1, keepdims=True)
    assert oben <= W, oben
    return (np.clip(F, 0, 1) * 255 + 0.5).astype(np.uint8), ((Nm * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)


def belegen(liste):
    """[(Name, Höhe, Länge je Wiederholung in m, Höhe in m), ...] -> STREIFEN"""
    y, out = 0, {}
    for n, h, lu, hv in liste: out[n] = (y, h, lu, hv); y += h
    return out
