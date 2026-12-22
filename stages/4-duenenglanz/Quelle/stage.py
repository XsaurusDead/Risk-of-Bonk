"""Dünenglanz (Stage 4, Die versunkene Wüste): Vorsatz, Atlas und Einstellungen. Eigene Streifen: geschichteter Sandstein, Felsbänder,
Mauerwerk, Sandwellen, eingemeißelte Zeichen (tönbar), Zeichen in Gold auf Lapislazuli, bemalte Borte, Palmrinde, Leinen, Knochen, Fayence."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
import numpy as np
from textur import W, rausch, sm, hexc, verlauf
PFX = 'DG'; NAME = 'duenenglanz'; TITEL = 'Dünenglanz'; ZIEL = os.path.abspath(os.path.join(HIER, '..'))
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([('stein', 256, 1.6, 0.20), ('schicht', 256, 3.2, 0.40), ('mauer', 192, 3.2, 0.30), ('sand', 96, 1.6, 0.075), ('hiero', 128, 1.6, 0.10), ('gold', 128, 1.6, 0.10), ('borte', 96, 0.8, 0.0375),
    ('metall', 96, 0.8, 0.0375), ('eiche', 128, 1.6, 0.10), ('rinde', 128, 1.2, 0.075), ('samt', 128, 1.0, 0.0625), ('blatt', 96, 1.0, 0.046875), ('halm', 48, 1.0, 0.0234375), ('bluete', 48, 1.0, 0.0234375),
    ('papier', 64, 0.8, 0.025), ('leder', 32, 0.8, 0.0125), ('seil', 32, 0.25, 0.012), ('knochen', 48, 0.8, 0.01875), ('weiss', 16, 0.8, 0.00625), ('email', 32, 0.8, 0.0125)])
grund.einrichten(PFX, STREIFEN, extra={
    'sonne': dict(name=PFX + '_Sonne', emissive=(0.55, 0.14, 0.01), rough=0.35),          # Bernstein, Sonnenkristalle, Lichtscheiben
    'licht': dict(name=PFX + '_Licht', emissive=(0.95, 0.80, 0.46), rough=1.0),           # Lichtschacht, Sterne
    'himmel': dict(name=PFX + '_Himmel', emissive=(0.02, 0.04, 0.12), rough=0.85),       # gemalte Sternendecke: leuchtet im Spiel leicht in ihren Eckfarben
    'stern': dict(name=PFX + '_Stern', emissive=(0.95, 0.74, 0.36), rough=1.0),            # Goldsterne der Decke, funkeln im Spiel einzeln
    'strahl': dict(name=PFX + '_Strahl', emissive=(0.80, 0.56, 0.24), rough=1.0, double=True),   # durchscheinendes Licht im Lichtschacht
    'wasser': dict(name=PFX + '_Wasser', emissive=(0.02, 0.12, 0.13), rough=0.12)})
grund.ALIAS.update(moos='sand'); import asset; asset.STOFFE['flamme']['emissive'] = (0.80, 0.22, 0.015)   # satt orange: mit mehr Grün und Blau macht die Tonkurve des Spiels daraus Creme
import gltf
LEUCHT = {PFX + '_Flamme': [0.55, 0.42, 0.30, 1], PFX + '_Sonne': [0.60, 0.46, 0.32, 1]}   # Eckfarbe leuchtender Stoffe gedämpft, damit Licht von außen sie nicht ausbleicht
def _durchscheinend(alt):   # die Werkstatt kennt nur deckende Stoffe: hier bekommt „Strahl“ seine Deckung
    def material(g, name, *a, **k):
        i = alt(g, name, *a, **k)
        if name == PFX + '_Strahl': m = g.j['materials'][i]; m['alphaMode'] = 'BLEND'; m['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, 0.10]
        if name in LEUCHT: g.j['materials'][i]['pbrMetallicRoughness']['baseColorFactor'] = LEUCHT[name]
        return i
    return material
if not getattr(gltf.GLB.material, 'strahl', 0): gltf.GLB.material = _durchscheinend(gltf.GLB.material); gltf.GLB.material.strahl = 1
import textur; textur.STREIFEN.setdefault('moos', STREIFEN['sand']); textur.STREIFEN.setdefault('pilz', STREIFEN['bluete']); textur.STREIFEN.setdefault('erde', STREIFEN['sand']); textur.STREIFEN['runen'] = STREIFEN['hiero']
if os.path.basename(sys.argv[0]) == 'bauen.py' or os.environ.get('ENTZERREN'): import entzerren; entzerren.einhaengen()   # nur für die Bausteine: keine Schlieren auf runden Körpern


def _korn(h, s): return rausch(h, W, 3, 3, s, 2)


def stein(h, seed=900):
    """Behauener Sandstein: wolkige Flecken, Sandkorn, ausgewitterte Löcher, kurze schräge Meißelspuren, wenige Haarrisse. Hell und tönbar, ohne lange Streifen (sonst wirkt er wie Holz)."""
    schief = lambda A, k: np.stack([np.roll(z, int(k * i)) for i, z in enumerate(A)]); fl = rausch(h, W, 150, 84, seed + 2, 4); mi = rausch(h, W, 34, 26, seed, 3); lage = rausch(h, W, 260, 15, seed + 9, 2); k = _korn(h, seed + 3); po = sm(rausch(h, W, 9, 7, seed + 4), 1.7, 2.6); gp = sm(rausch(h, W, 26, 19, seed + 5, 2), 1.9, 2.8); me = sm(schief(rausch(h, W, 5, 30, seed + 8), 0.9), 1.5, 2.6)
    r = np.clip(muster._risse(h, 16, seed + 6, 0.8), 0, 1); licht = lambda a: np.clip(np.roll(np.roll(a, 2, 0), 1, 1) - a, 0, 1); t = 0.79 + 0.055 * fl + 0.036 * mi + 0.016 * lage + 0.034 * k - 0.17 * po - 0.15 * gp - 0.10 * me - 0.30 * r + 0.07 * licht(r) + 0.06 * licht(me) + 0.06 * licht(gp)
    return verlauf(t, [(0, '#6e5a48'), (0.35, '#b09a80'), (0.62, '#dccab0'), (0.82, '#f4e8d2'), (1, '#fffaf0')]), 0.4 * lage + 0.7 * fl + 0.9 * mi + 0.8 * k - 2.2 * po - 2.6 * gp - 1.7 * me - 2.6 * r


def schicht(h, seed=930):
    """Felsbänder: feste und weiche Lagen verschiedener Farbe, Kanten mit Schattenfuge, senkrechte Klüfte in den festen Lagen."""
    y = np.mgrid[0:h, 0:W][0].astype(float); g = np.random.default_rng(seed); yy = y + 5.5 * rausch(h, W, 260, 60, seed + 1, 2) + 1.6 * rausch(h, W, 34, 24, seed + 2, 2); kanten = np.r_[-40, np.cumsum(g.uniform(9, 34, 14))]; kanten = kanten / kanten[-1] * (h + 40); i = np.clip(np.searchsorted(kanten, yy.ravel()).reshape(yy.shape) - 1, 0, 13); a = yy - kanten[i]; b = kanten[i + 1] - yy
    farbe = np.array([hexc(c) for c in ['#e8c08a', '#d08c56', '#f2d6a6', '#c2703f', '#e2aa70', '#f6e2bc', '#b86238', '#dc9c62', '#eccb98', '#c87a48', '#f0d09c', '#d4925c', '#e6b880', '#bc6a3e']]); hart = g.uniform(0, 1, 14)[i]; F = farbe[i]
    fuge = np.exp(-a / 2.6) ; kopf = np.exp(-(b / 3.2)); fein = rausch(h, W, 500, 3.2, seed + 3, 2); k = _korn(h, seed + 4); x = np.mgrid[0:h, 0:W][1] + 60 * g.uniform(0, 40, 14)[i] + 9 * rausch(h, W, 12, 30, seed + 5); kl = sm(1 - np.abs(((x / 97.523) % 1) - 0.5) * 2, 0.955, 1.0) * (hart > 0.45) * (rausch(h, W, 60, 40, seed + 6) > -0.3)
    t = 1.0 + 0.055 * fein + 0.045 * k + 0.05 * rausch(h, W, 130, 40, seed + 7, 2) - 0.42 * fuge + 0.12 * kopf - 0.34 * kl; return np.clip(F * np.clip(t, 0.2, 1.25)[..., None], 0, 1), 2.4 * (hart - 0.5) - 3.4 * fuge + 0.8 * fein + 0.7 * k - 3.0 * kl


def mauer(h, seed=960):
    """Drei Lagen Quader mit gefasten Kanten und Fugen (Fernfassung und große Flächen)."""
    f0, h0 = stein(h, seed + 40); y, x = np.mgrid[0:h, 0:W].astype(float); g = np.random.default_rng(seed); H = np.zeros((h, W)); T = np.ones((h, W)); L = h / 3
    for r in range(3):
        n = 10; b = g.uniform(0.75, 1.25, n); xs = np.r_[0, np.cumsum(b)] / b.sum() * W + g.uniform(0, W)
        for a, e in zip(xs[:-1], xs[1:]):
            for o in (-W, 0):
                q = (x >= a + o) & (x < e + o) & (y >= r * L) & (y < (r + 1) * L); d = np.minimum(np.minimum(x - a - o, e + o - x), np.minimum(y - r * L, (r + 1) * L - y)); H[q] = (np.clip(d[q], 0, 8) / 8 - 1) * 5; T[q] = g.uniform(0.86, 1.08) * np.clip(0.42 + d[q] / 5.5, 0, 1) * (1 + 0.10 * np.exp(-((d[q] - 7) / 2.4) ** 2))
    return np.clip(f0 * T[..., None], 0, 1), h0 * 0.7 + H


def sand(h, seed=980):
    """Windrippeln längs U mit Gabelungen, feines Korn, einzelne helle Körner."""
    y, x = np.mgrid[0:h, 0:W].astype(float); w = (y + 5 * rausch(h, W, 90, 60, seed, 2) + 1.4 * rausch(h, W, 26, 20, seed + 1)) * 4 / h; s = w % 1; kamm = np.where(s < 0.68, s / 0.68, (1 - s) / 0.32); k = _korn(h, seed + 2); gl = sm(rausch(h, W, 1.4, 1.4, seed + 3), 2.4, 3.1); t = 0.74 + 0.15 * kamm + 0.045 * k + 0.12 * gl + 0.03 * rausch(h, W, 160, 60, seed + 4)
    return verlauf(t, [(0, '#8a6a44'), (0.5, '#d8b88a'), (0.8, '#f6e2bc'), (1, '#fff8e4')]), 2.6 * kamm + 0.7 * k


def _zeichen(h, seed, rand, n=22):
    """Zeichenfeld: Deckung 0..1 der Zeichen, dazu die Nummer des Feldes."""
    from PIL import Image, ImageDraw; import glyphen as G
    s = 3; B = Image.new('L', (W * s, h * s)); D = ImageDraw.Draw(B); fw = W / n; hh = h - 2 * rand
    for i, f in enumerate(G.felder(seed, n)):
        for nm, x0, y0, gr in f:
            x1, x2, _, _ = G.BREIT[nm]; gb = min(gr, 0.88 * fw / hh / (x2 - x1)); m = (x1 + x2) / 2; yo = y0 + (gr - gb) * 0.5 * (nm not in G.FLACH)
            for p, l in G.Z[nm]:
                for q, c in ((p, 255), (l, 0)):
                    if q is not None: D.polygon([(((i + 0.5) * fw + (a - m) * gb * hh) * s, (h - rand - (yo + b * gb) * hh) * s) for a, b in q], fill=c)
    return np.asarray(B.resize((W, h), Image.BOX), float) / 255


def _tief(d, r=1.6):
    from scipy.ndimage import gaussian_filter1d as gf; return gf(gf(d, r, axis=0, mode='nearest'), r, axis=1, mode='wrap')


def hiero(h, seed=990):
    """Eingemeißelte Zeichen in Sandstein, oben und unten eine Rille. Zeichengrund dunkel, tönbar."""
    f, hh = stein(h, seed + 20); z = _zeichen(h, 5, 13); y = np.mgrid[0:h, 0:W][0]; ri = np.maximum(np.exp(-((y - 6) / 1.7) ** 2), np.exp(-((y - (h - 7)) / 1.7) ** 2)); d = np.maximum(z, ri); w = _tief(d); sch = np.clip(np.roll(d, 3, 0) - 0, 0, 1) * d; licht = np.clip(np.roll(w, -2, 0) - w, -1, 1)
    c = f * (1 - 0.50 * d)[..., None] * (1 - 0.18 * sch)[..., None] * (1 + 0.9 * licht)[..., None]; return np.clip(c, 0, 1), hh * 0.5 - 8.5 * w


def goldband(h, seed=1000):
    """Goldene Zeichen und Leisten auf Lapislazuli, Felder mit Türkis und Karneol abgesetzt."""
    y, x = np.mgrid[0:h, 0:W].astype(float); g = np.random.default_rng(seed); z = _zeichen(h, 11, 24); L = verlauf(0.5 + 0.10 * rausch(h, W, 60, 30, seed, 3) + 0.05 * _korn(h, seed + 1), [(0, '#0e1c5e'), (0.5, '#1f3f9c'), (1, '#3f6cc8')]); py = sm(rausch(h, W, 4, 4, seed + 2), 2.0, 2.8)[..., None]; L = L * (1 - py) + hexc('#d8b860') * py
    e = np.minimum(y, h - 1 - y); leist = ((e >= 2) & (e < 8)) | ((e >= 17) & (e < 20)); perl = (e >= 9) & (e < 16); s = (x % 32) / 32; pf = np.array([hexc('#22b4a4'), hexc('#d8482e'), hexc('#22b4a4'), hexc('#f0e4c4')])[(x // 32).astype(int) % 4]; kante = np.minimum(s, 1 - s) < 0.07
    go = np.maximum(z, leist | (perl & kante)); G = verlauf(0.62 + 0.10 * rausch(h, W, 30, 8, seed + 3, 2) + 0.04 * _korn(h, seed + 4), [(0, '#8a5410'), (0.5, '#dfa032'), (0.8, '#ffd872'), (1, '#fff4c0')]); C = np.where((perl & ~kante)[..., None], pf, L); w = _tief(go, 1.2); licht = np.clip(np.roll(w, 2, 0) - np.roll(w, -2, 0), -1, 1)
    C = C * (1 - go[..., None]) + G * go[..., None]; return np.clip(C * (1 + 0.30 * licht)[..., None], 0, 1), 6 * w + 1.6 * (perl & ~kante)


def borte(h, seed=1010):
    """Bemalte Borte: Lotosblüten und Knospen im Wechsel, darunter Blockfries in Lapis, Türkis, Gold und Karneol."""
    from PIL import Image, ImageDraw; s = 3; B = Image.new('RGB', (W * s, h * s), '#f2e2bc'); D = ImageDraw.Draw(B); n = 16; fw = W / n; R = lambda P, c: D.polygon([(x * s, y * s) for x, y in P], fill=c); o = 6; u = h - 26
    for i in range(n * 4): R([(i * fw / 4 + 1.5, u + 6), ((i + 1) * fw / 4 - 1.5, u + 6), ((i + 1) * fw / 4 - 1.5, h - 5), (i * fw / 4 + 1.5, h - 5)], ['#1f449e', '#e2a83a', '#1fa898', '#c8442c'][i % 4])
    for y0, y1 in ((0, 4), (h - 4, h), (u, u + 5)): R([(0, y0), (W, y0), (W, y1), (0, y1)], '#d99a2e')
    bogen = lambda cx, w0, w1, y0, y1, c: R([(cx - w0, y1), (cx - w1, (y0 + y1) / 2 + 4), (cx, y0), (cx + w1, (y0 + y1) / 2 + 4), (cx + w0, y1)], c)
    for i in range(-1, n + 1):
        c = (i + 0.5) * fw; e = i * fw
        for a in np.linspace(-1, 1, 7): R([(c - 6, u), (c + a * 46 - 6, o + 8 + 14 * abs(a)), (c + a * 52, o + 2 + 12 * abs(a)), (c + a * 46 + 6, o + 8 + 14 * abs(a)), (c + 6, u)], '#1f449e' if abs(round(a * 3)) % 2 else '#1fa898')
        bogen(c, 5, 9, o + 4, u, '#f8f0dc'); bogen(e, 4, 11, o + 14, u, '#c8442c'); bogen(e, 2, 5, o + 26, u, '#f0c050')
    C = np.asarray(B.resize((W, h), Image.LANCZOS), float) / 255; a = 0.96 + 0.05 * rausch(h, W, 40, 20, seed, 2) + 0.03 * _korn(h, seed + 1); ab = sm(rausch(h, W, 16, 10, seed + 2, 2), 1.7, 2.4)[..., None]; C = C * (1 - ab * 0.6) + hexc('#e6cfa4') * ab * 0.6; g = C.mean(2); return np.clip(C * a[..., None], 0, 1), 2.0 * _tief(g, 0.8) + 0.4 * _korn(h, seed + 3) - 0.8 * ab[..., 0]


def palmrinde(h, seed=1020):
    """Palmstamm (U läuft den Stamm hinauf): Ringe abgefallener Wedel mit ausgefransten Kanten, senkrechte Fasern."""
    y, x = np.mgrid[0:h, 0:W].astype(float); n = 14; w = x + 7 * rausch(h, W, 60, 22, seed, 2) + 9 * np.abs(((y / h * 3) % 1) - 0.5); s = (w * n / W) % 1; ring = np.exp(-s / 0.09); kopf = np.exp(-(1 - s) / 0.16); faser = rausch(h, W, 90, 1.8, seed + 1, 2); k = _korn(h, seed + 2)
    t = 0.66 + 0.11 * faser + 0.04 * k - 0.40 * ring + 0.20 * kopf + 0.05 * rausch(h, W, 100, 40, seed + 3); return verlauf(t, [(0, '#3e2c1e'), (0.35, '#8a6a4a'), (0.65, '#ceac80'), (0.85, '#efd8b0'), (1, '#fff6e0')]), 1.3 * faser - 3.4 * ring + 2.0 * kopf


def leinen(h, seed=1040):
    """Grob gewebtes Leinen: Kette und Schuss über Kreuz, einzelne dicke Fäden."""
    y, x = np.mgrid[0:h, 0:W].astype(float); a = np.sin(x * TAU / 8) * np.sign(np.sin(y * TAU / 16)); f = rausch(h, W, 120, 1.4, seed); q = rausch(h, W, 1.4, 60, seed + 1); t = 0.80 + 0.055 * a + 0.04 * f + 0.04 * q + 0.035 * rausch(h, W, 90, 60, seed + 2, 2)
    return verlauf(t, [(0, '#8c7c68'), (0.5, '#d6c8b0'), (0.8, '#f6ecda'), (1, '#fffcf4')]), 1.3 * a + 0.6 * f + 0.6 * q


def wedel(h):
    """Palmfieder: feine Längsfalten, helle Mittelrippe, zur Spitze heller (acht je Wiederholung, Längsachse U)."""
    y, x = np.mgrid[0:h, 0:W].astype(float); u = (x % 256) / 256; v = (y - h / 2) / (h / 2); fa = 0.5 + 0.5 * np.cos(v * 9 * np.pi); n = rausch(h, W, 60, 4, 1060, 2); r = np.exp(-(v / 0.07) ** 2); t = 0.70 + 0.10 * fa + 0.04 * n + 0.16 * r + 0.16 * (u - 0.5) - 0.06 * sm(np.abs(v), 0.7, 1.0)
    return muster.grau(t, (1, 1, 0.94)), 1.3 * fa + 0.4 * n + 1.6 * r


def knochen(h, seed=1070):
    a = rausch(h, W, 120, 6, seed, 2); r = np.clip(muster._risse(h, 14, seed + 1, 0.6), 0, 1); p = sm(rausch(h, W, 5, 4, seed + 2), 2.0, 2.7); t = 0.80 + 0.05 * a + 0.03 * _korn(h, seed + 3) - 0.30 * r - 0.22 * p; return verlauf(t, [(0, '#7a644a'), (0.5, '#d2c09c'), (0.8, '#f6ecd4'), (1, '#fffcf2')]), 0.7 * a - 2.0 * r - 1.6 * p


def email(h, seed=1080):
    """Fayence: Glasur mit Haarrissen, tönbar."""
    r = np.clip(muster._risse(h, 26, seed, 0.45), 0, 1); a = rausch(h, W, 60, 20, seed + 1, 2); return muster.grau(0.90 + 0.05 * a - 0.22 * r), 0.3 * a - 1.0 * r


TAU = 2 * np.pi
def atlas():
    m = muster; holz = [(0, '#4e2c18'), (0.28, '#8a5530'), (0.52, '#b97d48'), (0.75, '#dca66c'), (1, '#f6d6a2')]
    return m.atlas(STREIFEN, {'stein': stein(256), 'schicht': schicht(256), 'mauer': mauer(192), 'sand': sand(96), 'hiero': hiero(128), 'gold': goldband(128), 'borte': borte(96), 'metall': m.metall(96), 'eiche': m.holz(128, 100, holz), 'rinde': palmrinde(128),
        'samt': leinen(128), 'blatt': wedel(96), 'halm': m.halm(48), 'bluete': m.bluete(48), 'papier': m.papier(64), 'leder': m.leder(32), 'seil': m.seil(32), 'knochen': knochen(48), 'weiss': m.weiss(16), 'email': email(32)})


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); os.makedirs(d, exist_ok=True); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
    print('Atlas fertig')
