"""Texturstreifen der Kohlemine: Grubenholz, Altholz, Grubenfels, Kohle mit Muschelbruch, geschmiedetes Eisen, abgeplatzter Lack, Erz, Kristall, Knochen, Kohlengrus.
Alles rechnerisch erzeugt und in U nahtlos; jeder Streifen liefert (Farbe, Höhe). Die meisten Streifen sind hell und werden über die Eckfarben getönt."""
import numpy as np
from muster import W, rausch, sm, verlauf, xy, grau, _risse


def zellen(h, n, seed, warp=9, sy=1.0, sx=1.0, wf=60):
    """Voronoi mit verbogenen Kanten: (Abstand zur Kante, Nummer der Zelle, dx, dy zum Kern), in U nahtlos."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); x, y = xy(h); wx = (x + warp * rausch(h, W, wf, wf, seed + 6, 2)) * sx; wy = (y + warp * rausch(h, W, wf, wf, seed + 7, 2)) * sy
    K = np.stack([g.uniform(0, W, n) * sx, g.uniform(-0.12 * h, 1.12 * h, n) * sy], 1); A = np.concatenate([K + [o * sx, 0] for o in (-W, 0, W)]); d, i = cKDTree(A).query(np.stack([wx, wy], -1), k=2)
    return d[..., 1] - d[..., 0], i[..., 0] % n, wx - A[i[..., 0], 0], wy - A[i[..., 0], 1]


def grubenholz(h, seed, stops, ringe=10.5, rissig=0.5, beil=0.6, grau_=0.0, astloch=4):
    """Altes Stempelholz: feine, ruhige Maserung um Astlöcher, lange Trockenrisse, flache Beilspuren quer, Kohlestaub in Rissen und Senken."""
    x, y = xy(h); v = y / h; g = np.random.default_rng(seed + 9); warp = rausch(h, W, 620, 80, seed) * 0.15 + rausch(h, W, 230, 36, seed + 1) * 0.05; ast = np.zeros((h, W)); hof = np.zeros((h, W))
    for _ in range(astloch):
        cx, cy, s = g.uniform(0, W), g.uniform(h * 0.22, h * 0.78), g.uniform(9, 17); dx = (x - cx + W / 2) % W - W / 2; dy = y - cy; d = np.sqrt((dx / 2.4) ** 2 + dy ** 2); warp += np.sign(dy) * np.exp(-(d / (s * 2.5)) ** 2) * 0.17; ast = np.maximum(ast, np.exp(-(d / s) ** 4)); hof = np.maximum(hof, np.exp(-((d / s - 1.05) / 0.22) ** 2))
    k = (v + warp) * ringe * 2 * np.pi; ring = (0.5 + 0.5 * np.sin(k + 1.5 * np.sin(k * 0.5 + 0.6))) ** 1.7; fas = rausch(h, W, 170, 1.7, seed + 2); fein = rausch(h, W, 55, 1.0, seed + 3); fl = rausch(h, W, 380, 55, seed + 4, 2)
    lang = sm(rausch(h, W, 330, 2.1, seed + 5) + 0.35 * rausch(h, W, 1100, 26, seed + 6), 1.9 - 0.5 * rissig, 2.7 - 0.5 * rissig); licht = np.clip(np.roll(lang, 2, 0) - lang, 0, 1)   # Trockenrisse mit heller Unterkante
    wo = sm(rausch(h, W, 190, 60, seed + 12), 0.1, 1.3); q = rausch(h, W, 40, 130, seed + 7, 2) + 0.35 * rausch(h, W, 90, 24, seed + 13); hieb = np.tanh(1.8 * q) * wo; hk = np.clip(np.roll(hieb, 5, 1) - hieb, 0, 0.5) * beil; spl = sm(rausch(h, W, 46, 3.2, seed + 8), 2.0, 2.8)
    t = 0.53 + 0.085 * (ring - 0.45) + 0.034 * fas + 0.022 * fein + 0.050 * fl + 0.030 * hieb * beil + 0.12 * hk - 0.36 * lang + 0.16 * licht - 0.20 * ast - 0.07 * hof + 0.09 * spl
    C = verlauf(t, stops); weit = sum(np.roll(lang, i, 0) for i in range(-4, 5)) / 9
    st = np.clip(0.55 * weit + 0.30 * sm(rausch(h, W, 260, 46, seed + 14, 2), 0.5, 2.1) + 0.10 * sm(-fas, 0.6, 2.0), 0, 0.62)[..., None]; C = C * (1 - st) + np.array([0.105, 0.10, 0.112]) * st   # Kohlestaub
    if grau_: a = np.clip(0.5 + 0.35 * rausch(h, W, 260, 40, seed + 11, 2), 0, 1)[..., None] * grau_; m = C.mean(2, keepdims=True); C = C * (1 - a) + (m * np.array([1.02, 1.0, 0.95])) * a
    return C, 0.85 * ring + 0.65 * fas + 0.35 * fein + 1.3 * hieb * beil - 4.2 * lang - 1.6 * ast - 1.0 * hof + 0.8 * spl


def grubenfels(h, seed=520):
    """Gebrochener Grubenfels, hell und tönbar: schräge Bruchflächen mit eigener Neigung, Schichtfugen, Pickelspuren, zackige Risse mit heller Kante."""
    g = np.random.default_rng(seed); x, y = xy(h); m = int(W * h / 3000); e, i, dx, dy = zellen(h, m, seed, 8, 1.7); nei = g.normal(0, 1, (m, 2)); flach = nei[i, 0] * dx / 28 + nei[i, 1] * dy / 28; grat = 1 - sm(e, 0, 5); st = g.normal(0, 1, m)[i]
    n = rausch(h, W, 150, 100, seed, 3); k = rausch(h, W, 5, 4, seed + 1, 2); lage = sm(rausch(h, W, 520, 4.2, seed + 2), 1.7, 2.6); r = np.clip(_risse(h, int(W * h / 24000), seed + 3), 0, 1); li = np.clip(np.roll(np.roll(r, 2, 0), 1, 1) - r, 0, 1); po = sm(rausch(h, W, 8, 6, seed + 5), 2.1, 2.9); pick = np.zeros((h, W))
    for _ in range(26):   # Pickelspuren: kurze, schräge Kerben mit hellem Ende
        cx, cy, a, l = g.uniform(0, W), g.uniform(0, h), g.uniform(0.9, 2.0), g.uniform(16, 34); ddx = (x - cx + W / 2) % W - W / 2; ddy = y - cy; u = (ddx * np.cos(a) + ddy * np.sin(a)) / l; w = (-ddx * np.sin(a) + ddy * np.cos(a)) / (2.6 + 3.0 * np.clip(u + 0.5, 0, 1)); pick = np.maximum(pick, np.exp(-w ** 2) * sm(u, -0.55, -0.4) * (1 - sm(u, 0.4, 0.5)))
    t = 0.72 + 0.045 * n + 0.034 * k + 0.060 * np.clip(flach, -2, 2) + 0.050 * st + 0.070 * grat - 0.24 * lage - 0.40 * r + 0.13 * li - 0.12 * po + 0.16 * pick
    return verlauf(t, [(0, '#5e5a5c'), (0.35, '#9c9896'), (0.65, '#d4cfc8'), (0.85, '#efeae2'), (1, '#ffffff')]), 1.0 * n + 0.55 * k + 1.7 * np.clip(flach, -2, 2) + 0.6 * st + 0.5 * grat - 2.6 * lage - 3.0 * r - 1.4 * po - 2.6 * pick


def kohle(h, seed=560):
    """Glanzkohle: matte und spiegelnde Lagen, muscheliger Bruch, würfelige Klüfte (Schlechten)."""
    g = np.random.default_rng(seed + 77); x, y = xy(h); m = int(W * h / 1500); e, i, dx, dy = zellen(h, m, seed, 5, 1.25); nei = g.normal(0, 1, (m, 2)); flach = nei[i, 0] * dx / 16 + nei[i, 1] * dy / 16; ton = g.uniform(0, 1, m)[i]; kante = 1 - sm(e, 0, 3.2); R = np.hypot(dx + g.normal(0, 40, m)[i], dy + g.normal(0, 40, m)[i]); mus = np.sin(R * 0.55) * (ton > 0.55)
    lage = rausch(h, W, 700, 7, seed + 1, 2); k = rausch(h, W, 4, 3, seed + 2, 2); kl = sm(rausch(h, W, 3.0, 60, seed + 3), 2.0, 2.8); gl = sm(ton, 0.72, 0.95) * np.clip(0.6 + flach * 0.5, 0, 1.3)
    t = 0.40 + 0.07 * lage + 0.10 * np.clip(flach, -2, 2) + 0.05 * mus + 0.36 * gl + 0.30 * kante + 0.03 * k - 0.20 * kl
    return verlauf(t, [(0, '#3a3840'), (0.35, '#6e6c78'), (0.6, '#a4a4b2'), (0.82, '#d8dae6'), (1, '#ffffff')]), 2.6 * np.clip(flach, -2, 2) + 0.9 * mus + 1.6 * ton + 0.8 * kante + 0.5 * k - 1.6 * kl + 0.5 * lage


def eisen(h, seed=800):
    """Handgeschmiedetes Grubeneisen: Hammerdellen, Schürfspuren, Rostflecken mit Narben."""
    m = int(W * h / 330); e, i, dx, dy = zellen(h, m, seed, 3, wf=26); g = np.random.default_rng(seed + 77); q = g.uniform(-1, 1, m)[i]; r2 = np.clip(np.hypot(dx, dy) / 13, 0, 1.4); kr = rausch(h, W, 110, 1.3, seed + 1); ro = sm(rausch(h, W, 70, 40, seed + 2, 3), 0.75, 1.9); f = rausch(h, W, 4, 3.5, seed + 3, 2); na = sm(rausch(h, W, 7, 6, seed + 4), 1.4, 2.2) * ro
    t = 0.74 + 0.045 * q + 0.085 * r2 ** 2 + 0.03 * kr + 0.02 * f; C = grau(t, (1, 0.99, 0.98)); rost = verlauf(0.55 + 0.16 * f + 0.10 * kr - 0.25 * na, [(0, '#4a2414'), (0.4, '#8a4a26'), (0.7, '#c47a40'), (1, '#f0b070')])
    a = (ro * 0.72)[..., None]; return C * (1 - a) + rost * a, 2.4 * r2 ** 2 + 0.25 * kr + ro * (0.7 * f - 1.8 * na + 0.5)


def lack(h, seed=830):
    """Alter Maschinenlack, hell und tönbar: Abplatzer bis aufs dunkle Eisen, Laufnasen, Kratzer."""
    x, y = xy(h); b = rausch(h, W, 42, 30, seed, 4) + 0.35 * rausch(h, W, 9, 8, seed + 1, 2); ab = sm(b, 1.55, 1.75); rand = sm(b, 1.25, 1.55) * (1 - ab); kr = sm(rausch(h, W, 150, 1.2, seed + 2), 2.1, 2.7); fl = rausch(h, W, 200, 90, seed + 3, 3); f = rausch(h, W, 5, 5, seed + 4); roh = verlauf(0.4 + 0.14 * f, [(0, '#2c211e'), (0.5, '#5c4238'), (1, '#96705a')])
    C = grau(0.80 + 0.06 * fl + 0.02 * f + 0.14 * rand - 0.24 * kr, (1, 0.99, 0.97)); a = ab[..., None]; return C * (1 - a) + roh * a, 2.0 * (1 - ab) + 0.25 * f * (0.4 + ab) - 1.0 * kr + 0.2 * fl


def erz(h, seed=860):
    """Erzgestein: dunkler Grund, darin verzweigte Metalladern mit Körnern (warm), Mitte tönbar."""
    F, H = grubenfels(h, seed + 40); a = np.abs(rausch(h, W, 120, 46, seed, 3)); b = np.abs(rausch(h, W, 60, 28, seed + 1, 2)); ad = np.maximum(1 - sm(a, 0.02, 0.17), 0.7 * (1 - sm(b, 0.01, 0.09))) * sm(rausch(h, W, 200, 90, seed + 2, 2), -0.9, 0.3); e, i, dx, dy = zellen(h, int(W * h / 240), seed, 2); g = np.random.default_rng(seed + 77); n = i.max() + 1; fac = g.uniform(0, 1, n)[i]; hof = 1 - sm(a, 0.1, 0.5)
    gold = verlauf(0.30 + 0.60 * fac + 0.2 * (1 - sm(e, 0, 2.5)), [(0, '#8a4c1c'), (0.35, '#d08a34'), (0.7, '#ffd070'), (1, '#fff6cc')]); w = np.clip(ad, 0, 1)[..., None]; return F * (0.62 - 0.12 * hof[..., None]) * (1 - w) + gold * w, H * (1 - ad) + ad * (1.5 + 2.4 * fac)


def kristall(h, seed=880):
    """Inneres eines Kristalls: Schleier, Spaltflächen, feine Wachstumslinien längs (U läuft zur Spitze). Hell, tönbar."""
    s = rausch(h, W, 240, 30, seed, 3); g = np.random.default_rng(seed + 77); m = 260; e, i, dx, dy = zellen(h, m, seed, 6, 1.2, 0.5, 40); fac = g.uniform(-1, 1, m)[i]; ka = 1 - sm(e, 0, 1.4); li = rausch(h, W, 500, 1.6, seed + 1); sch = sm(rausch(h, W, 70, 12, seed + 2, 2), 0.9, 2.2)
    t = 0.66 + 0.09 * s + 0.13 * fac + 0.26 * ka * (fac > -0.5) + 0.035 * li + 0.18 * sch; return grau(t, (1, 1, 1)), 1.2 * fac + 0.6 * li + 0.8 * ka


def knochen(h, seed=820):
    fa = rausch(h, W, 190, 3.0, seed); fl = rausch(h, W, 170, 50, seed + 1, 2); p = sm(rausch(h, W, 9, 4, seed + 2), 1.8, 2.6); r = sm(rausch(h, W, 240, 2.0, seed + 3), 2.0, 2.8); t = 0.76 + 0.045 * fa + 0.07 * fl - 0.24 * p - 0.30 * r
    return verlauf(t, [(0, '#5e4a38'), (0.35, '#a89272'), (0.65, '#dccdae'), (0.85, '#f3e9d0'), (1, '#fffaea')]), 0.7 * fa + 0.4 * fl - 1.6 * p - 2.0 * r


def grus(h, seed=890):
    """Kohlengrus und Schotter: kantige Bröckchen."""
    g = np.random.default_rng(seed + 77); m = int(W * h / 90); e, i, dx, dy = zellen(h, m, seed, 2, wf=20); q = g.uniform(0, 1, m)[i]; n = rausch(h, W, 90, 30, seed + 1, 2); t = 0.44 + 0.34 * q + 0.06 * n + 0.05 * np.clip(dx + dy, -6, 6) / 6 - 0.34 * (1 - sm(e, 0, 2.2)); return grau(t, (1, 0.985, 0.97)), 2.6 * q + 2.0 * sm(e, 0, 3)


def chitin(h, seed=910):
    """Panzer: Längsrippen, Poren, Schrammen. Hell, tönbar."""
    x, y = xy(h); w = rausch(h, W, 160, 40, seed) * 6; ri = np.cos((y + w) * 2 * np.pi * 5 / h); po = sm(rausch(h, W, 6, 5, seed + 1), 1.8, 2.5); kr = sm(rausch(h, W, 60, 1.4, seed + 2), 2.2, 2.8); fl = rausch(h, W, 120, 60, seed + 3, 2); t = 0.70 + 0.05 * ri + 0.06 * fl - 0.16 * po + 0.14 * kr; return grau(t, (1, 0.99, 1)), 1.5 * ri - 1.4 * po + 0.6 * fl - 0.6 * kr
