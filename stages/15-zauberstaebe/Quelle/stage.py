"""Zauberstäbe und Anhänger: Vorsatz, Atlas und Stoffe. Der Atlas borgt seine Streifen aus den fertigen Atlanten der anderen Pakete.
Gebaut wird im achtfachen Maßstab entlang +y (Spitze y = 2.544, Griffende y = -0.736); der oberste Knoten jeder Datei dreht und
verkleinert auf die echte Größe (Spitze bei z = -0.318, Griffende bei z = +0.092)."""
import os, sys
QN = dict.fromkeys('Drachenhorn Wurzelholz Urholz Eisbruch Sternenholz Lehrling Jadekobra Elfenbein Mondweber Feuerschwinge Knochen Flutkrone'.split(), 1.7)   # Quest: diese Stäbe feiner unterteilen, sonst sehen Krallen, Ranken und Käfige geknickt aus
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', 'werkstatt'))
import grund, muster
PFX = 'ZS'; NAME = 'zauberstaebe'; TITEL = 'Zauberstäbe'; ZIEL = os.path.abspath(os.path.join(HIER, '..')); MASS = 1 / 8
_L = [('eiche', 128, 1.6), ('rinde', 128, 1.6), ('fahne', 128, .8), ('leder', 48, 0.8), ('seil', 32, 0.25), ('samt', 96, 1.0), ('metall', 96, 0.8), ('eisen', 64, 1.0), ('lack', 96, 1.0), ('zier', 128, 1.6), ('knochen', 96, 0.8), ('horn', 64, 0.8), ('schuppe', 96, 0.8),
    ('gefieder', 112, 1.1), ('kristall', 96, 1.0), ('eis', 160, 1.6), ('obsidian', 96, 1.6), ('lava', 96, 1.6), ('blatt', 96, 1.0), ('bluete', 64, 1.0), ('stein', 64, 1.2), ('moos', 48, 1.2), ('weiss', 16, 0.8)]
# Name, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern
STREIFEN = muster.belegen([(n, h, l, 0.012 if n == 'seil' else h * l / 2048) for n, h, l in _L]); assert sum(q[1] for q in _L) == 2048
grund.ALIAS.update(altholz='eiche', halm='blatt', pilz='bluete', papier='weiss', erde='moos', stroh='rinde', gold='metall', nuss='eiche', schnitz='eiche', seiten='weiss', stick='samt', email='weiss')
# leucht: alles, was glüht (das Spiel macht das Leuchten aus der Eckfarbe); licht: durchsichtige Flammen, Funken und Wasserbänder (UV = Laufweg 0..1, quer 0..1)
grund.einrichten(PFX, STREIFEN, {'leucht': dict(name='ZS_Leucht', tex=True, rough=0.22, emissive=(0.06, 0.06, 0.06)), 'licht': dict(name='ZS_Licht', rough=0.3, emissive=(0.25, 0.25, 0.25))})
import textur; textur.STREIFEN.setdefault('erde', STREIFEN['moos'])
QUELLE = {k: ('3-erzherz/EH', k) for k in ('eiche', 'leder', 'seil', 'samt', 'metall', 'eisen', 'lack', 'knochen', 'kristall', 'stein')}
QUELLE.update(rinde=('1-morgenhain/MH', 'rinde'), moos=('1-morgenhain/MH', 'moos'), bluete=('1-morgenhain/MH', 'bluete'), eis=('2-reifkrone/RK', 'eis'), blatt=('4-duenenglanz/DG', 'blatt'), horn=('5-glutthron/GT', 'horn'), schuppe=('5-glutthron/GT', 'schuppe'),
    obsidian=('5-glutthron/GT', 'obsidian'), lava=('5-glutthron/GT', 'lava'), gefieder=('0-wasser/WA', 'gefieder'))


ZIELHELL = dict(eiche=.62, altholz=.62, rinde=.70, horn=.72, metall=.86, eisen=.80, leder=.80, samt=.82, kristall=.74, schuppe=.74, obsidian=.62, gefieder=.86, knochen=.86, blatt=.80, bluete=.86, moos=.70, stein=.80)   # mittlere Helligkeit der Streifen: dunkle Hölzer aufhellen, die Farbe kommt aus den Eckfarben

FLACH = dict(metall=.42, eisen=.6, knochen=.7, lack=.35)   # Flecken in glatten Stoffen dämpfen


def _lage(pfad):
    """Streifentabelle eines anderen Pakets aus dessen stage.py lesen, ohne sie auszuführen."""
    import re; d, p = pfad.split('/'); t = open(os.path.join(ZIEL, '..', d, 'Quelle', 'stage.py'), encoding='utf8').read(); i = t.index('muster.belegen(['); return muster.belegen([(n, int(h), 0, 0) for n, h in re.findall(r"\('(\w+)', (\d+), [\d.]+, [\d.]+\)", t[i:t.index('])', i) + 2])])


def zier(h, W=2048, f=4):
    """Graviertes Zierband (hellgrau, wird eingefärbt): Ranken mit Sternen zwischen zwei Randstegen. Gibt Farbe und Höhe zurück."""
    import numpy as np; from PIL import Image, ImageDraw, ImageFilter
    n = 16; c = W // n * f; H = h * f; B = Image.new('L', (c * n, H), 0); d = ImageDraw.Draw(B); lin = lambda P, w: d.line([tuple(p) for p in P], fill=255, width=int(w * f), joint='curve')
    for y in (.055, .115, .885, .945): lin([(0, y * H), (c * n, y * H)], 1.8)
    for i in range(-1, n + 1):
        x0 = i * c; s = 1 if i % 2 == 0 else -1; q = np.linspace(0, 1, 60)
        lin([(x0 + u * c, H * (.5 + .20 * s * np.sin(u * np.pi))) for u in q], 3.2)                                        # Hauptranke
        for k in (0, 1):                                                                                                   # Schnecken
            a = np.linspace(0, 4.6 * np.pi / 2, 50); r = c * .235 * (1 - a / a[-1] * .84); sg = s if k == 0 else -s; cx, cy = x0 + c * (.30 + .42 * k), H * (.5 - .055 * sg); lin([(cx + np.cos(t) * e * (1 if k == 0 else -1), cy - sg * np.sin(t) * e) for t, e in zip(a, r)], 2.6)
            for t in (.6, 1.5, 2.3): e = c * .235 * (1 - t / a[-1] * .84); px, py = cx + np.cos(t) * e * (1 if k == 0 else -1), cy - sg * np.sin(t) * e; w = t * 1.1 + k; d.ellipse([px - 5 * f, py - 3 * f, px + 5 * f, py + 3 * f], fill=255)
        for r, m in ((.115, 8), (.05, 0)):                                                                                 # Stern auf der Naht
            if m: P = [(x0 + np.sin(j * np.pi / m) * c * (r if j % 2 == 0 else r * .42), H * .5 - np.cos(j * np.pi / m) * c * (r if j % 2 == 0 else r * .42)) for j in range(2 * m)]; d.polygon(P, fill=255)
            else: d.ellipse([x0 - c * r * .6, H * .5 - c * r * .6, x0 + c * r * .6, H * .5 + c * r * .6], fill=0)
        for u in np.arange(12) / 12: px = x0 + u * c; [d.ellipse([px - 2.4 * f, y * H - 2.4 * f, px + 2.4 * f, y * H + 2.4 * f], fill=255) for y in (.085, .915)]
    T = np.asarray(B.filter(ImageFilter.GaussianBlur(f * .7)).resize((W, h), Image.LANCZOS), float) / 255; b = np.asarray(B.filter(ImageFilter.GaussianBlur(f * 3.0)).resize((W, h), Image.LANCZOS), float) / 255
    F = .93 - .52 * T - .10 * b; return np.clip(F[..., None] * np.array([1, .985, .96]), 0, 1), -T


def fahne(h):
    """Federfahne: schräge Äste vom Kiel (Streifenmitte) nach außen, jeder mit eigenem Ton, dazwischen feine Rillen."""
    import numpy as np; g = np.random.default_rng(3); n = 224; x = np.arange(2048) / 2048; v = np.abs((np.arange(h) + .5) / h - .5) * 2; ph = (x[None] - .050 * v[:, None] ** .8) * n; ast = np.floor(ph).astype(int) % n; r = ph - np.floor(ph); ton = g.uniform(.88, 1.08, n); grob = np.repeat(g.uniform(.90, 1.0, n // 8), 8); hoch = np.sin(np.pi * r) ** .6; f = ton[ast] * grob[ast] * (.72 + .34 * hoch) * (.93 + .07 * v[:, None]); f = np.repeat(np.clip(f, 0, 1)[..., None], 3, -1); return f, hoch * (.7 + .3 * ton[ast])


def atlas():
    import numpy as np; from PIL import Image; W = 2048; F = np.full((W, W, 3), 255, np.uint8); N = np.zeros((W, W, 3), np.uint8); N[:] = (128, 128, 255); cache = {}
    for n, (y, h, _, _) in STREIFEN.items():
        if n not in QUELLE: continue
        p, q = QUELLE[n]
        if p not in cache: d, v = p.split('/'); cache[p] = _lage(p), *[np.asarray(Image.open(os.path.join(ZIEL, '..', d, 'Texturen', f'{v}_{k}.png')).convert('RGB').resize((W, W), Image.LANCZOS)) for k in ('Farbe', 'Relief')]
        L, f, r = cache[p]; y0, h0 = L[q][:2]
        if h0 < h: raise SystemExit(f'{n}: Streifen {q} ist nur {h0} hoch')
        o = y0 + (h0 - h) // 2 if n not in ('blatt', 'bluete', 'gefieder') else y0; s = f[o:o + h].astype(float); z = ZIELHELL.get(n); s = np.clip(255 * (s / 255) ** (np.log(z) / np.log(s.mean() / 255)), 0, 255) if z else s; s = s.mean((0, 1)) + (s - s.mean((0, 1))) * FLACH.get(n, 1); F[y:y + h] = np.clip(s, 0, 255).astype(np.uint8); N[y:y + h] = r[o:o + h]
    y, h = STREIFEN['zier'][:2]; f, z = zier(h); F[y:y + h] = (f * 255).astype(np.uint8); gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * 1.5; gy = np.gradient(z, axis=0) * 2 * 1.5; n = np.stack([-gx, gy, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); N[y:y + h] = ((n * .5 + .5) * 255).astype(np.uint8)
    y, h = STREIFEN['fahne'][:2]; f, z = fahne(h); F[y:y + h] = (f * 255).astype(np.uint8); gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * 1.2; gy = np.gradient(z, axis=0) * 2 * 1.2; n = np.stack([-gx, gy, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); N[y:y + h] = ((n * .5 + .5) * 255).astype(np.uint8)
    return F, N


if __name__ == '__main__':
    from PIL import Image; f, n = atlas(); d = os.path.join(ZIEL, 'Texturen'); os.makedirs(d, exist_ok=True); Image.fromarray(f).save(f'{d}/{PFX}_Farbe.png'); Image.fromarray(n).save(f'{d}/{PFX}_Relief.png')
    for k in ('Farbe', 'Relief'): Image.open(f'{d}/{PFX}_{k}.png').save(f'{d}/{PFX}_{k}.jpg', quality=90, subsampling=0)
    print('Atlas fertig')
