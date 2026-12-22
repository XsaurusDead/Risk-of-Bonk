"""Gemeinsamer Textur-Atlas für alle Möbel im Magierschloss (2048 x 2048): Farbe und Relief (Normalmap).
Der Atlas besteht aus waagrechten Streifen, die in U nahtlos wiederholen. Alles rechnerisch erzeugt."""
import sys
import numpy as np
from PIL import Image

W = 2048
# Name -> (oberste Zeile, Höhe in Pixeln, Länge einer Wiederholung in Metern, Höhe des Streifens in Metern)
STREIFEN = {
    'eiche':  (0, 256, 1.6, 0.20), 'nuss':  (256, 256, 1.6, 0.20), 'stein': (512, 256, 1.6, 0.20), 'samt': (768, 256, 1.0, 0.125),
    'leder':  (1024, 128, 0.8, 0.05), 'metall': (1152, 128, 0.8, 0.05), 'papier': (1280, 128, 0.8, 0.05), 'seiten': (1408, 64, 0.32, 0.01),
    'gold':   (1472, 64, 1.0, 0.03125), 'schnitz': (1536, 128, 1.0, 0.0625), 'runen': (1664, 64, 1.0, 0.03125), 'stick': (1728, 64, 1.0, 0.03125),
    'blatt':  (1792, 128, 4.0, 1.0), 'email': (1920, 64, 0.8, 0.025), 'erde': (1984, 32, 0.8, 0.0125), 'seil': (2016, 32, 0.25, 0.012),
}
RNG = np.random.default_rng(7)


def rausch(h, w, su, sv, seed, okt=1):
    """Nahtloses Rauschen: weißes Rauschen im Frequenzraum weichgezeichnet. su, sv = Größe der Flecken in Pixeln (waagrecht, senkrecht)."""
    r = np.random.default_rng(seed); out = 0; a = 1.0
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.fftfreq(w)[None]
    for _ in range(okt):
        n = r.standard_normal((h, w)); g = np.exp(-2 * np.pi ** 2 * ((fx * su) ** 2 + (fy * sv) ** 2) * 0.25)
        f = np.real(np.fft.ifft2(np.fft.fft2(n) * g)); out = out + a * (f - f.mean()) / (f.std() + 1e-9); a *= 0.5; su, sv = su / 2, sv / 2
    return out / np.std(out)


def lerp(a, b, t): return a + (b - a) * t
def hexc(s): s = s.lstrip('#'); return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)]) / 255
def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def verlauf(t, stops):
    t = np.clip(t, 0, 1); out = np.zeros(t.shape + (3,)); xs = [s[0] for s in stops]; cs = np.array([hexc(s[1]) for s in stops])
    for k in range(3): out[..., k] = np.interp(t, xs, cs[:, k])
    return out


def holz(h, seed, stops, ringe=5.0, astloch=3):
    y, x = np.mgrid[0:h, 0:W].astype(float)
    v = y / h; u = x / W
    warp = rausch(h, W, 700, 90, seed) * 0.16 + rausch(h, W, 260, 40, seed + 1) * 0.05
    r = np.random.default_rng(seed + 9); ast = np.zeros((h, W))
    for _ in range(astloch):   # Astlöcher: die Maserung läuft um sie herum
        cx, cy = r.uniform(0, W), r.uniform(h * 0.25, h * 0.75); s = r.uniform(10, 17)
        dx = (x - cx + W / 2) % W - W / 2; dy = y - cy
        d = np.sqrt((dx / 2.6) ** 2 + dy ** 2)
        warp += np.sign(dy) * np.exp(-(d / (s * 2.6)) ** 2) * 0.16; ast = np.maximum(ast, np.exp(-(d / s) ** 4))
    k = (v + warp) * ringe * 2 * np.pi
    ring = 0.5 + 0.5 * np.sin(k + 1.4 * np.sin(k * 0.5)); ring = ring ** 1.6
    faser = rausch(h, W, 150, 1.6, seed + 2); fein = rausch(h, W, 60, 1.0, seed + 3)
    fleck = rausch(h, W, 420, 60, seed + 4)
    t = 0.54 + 0.20 * (ring - 0.45) + 0.055 * faser + 0.028 * fein + 0.075 * fleck
    risse = sm(rausch(h, W, 190, 2.2, seed + 5), 2.0, 2.9)
    t = t - 0.4 * risse - 0.42 * ast
    c = verlauf(t, stops)
    hoehe = 0.55 * ring + 0.22 * faser + 0.1 * fein - 1.6 * risse - 0.7 * ast
    return c, hoehe * 1.1


def stein(h):
    n = rausch(h, W, 120, 90, 21, 3); f = rausch(h, W, 9, 8, 22, 2); gr = rausch(h, W, 420, 160, 23)
    ader = np.abs(rausch(h, W, 260, 90, 24, 2)); ader = 1 - sm(ader, 0.0, 0.055)
    pore = sm(rausch(h, W, 6, 5, 25), 1.9, 2.7)
    t = 0.60 + 0.10 * n + 0.05 * f + 0.07 * gr - 0.12 * ader - 0.2 * pore
    c = verlauf(t, [(0, '#7d7468'), (0.35, '#b3a893'), (0.6, '#d8cdb6'), (0.85, '#efe7d4'), (1, '#fbf6ea')])
    return c, 0.6 * n + 0.45 * f - 1.0 * ader - 1.6 * pore


def samt(h):
    y, x = np.mgrid[0:h, 0:W].astype(float)
    web = 0.5 * np.sin(x * 2 * np.pi / 8) * np.sin(y * 2 * np.pi / 8) + 0.25 * np.sin(x * 2 * np.pi / 4 + np.pi * (y // 4 % 2))
    n = rausch(h, W, 140, 90, 31, 2); f = rausch(h, W, 5, 14, 32)
    g = 0.83 + 0.055 * n + 0.028 * f + 0.05 * web
    return np.repeat(g[..., None], 3, 2) * np.array([1.0, 0.985, 0.975]), 0.35 * web + 0.35 * f + 0.15 * n


def leder(h):
    y, x = np.mgrid[0:h, 0:W].astype(float); r = np.random.default_rng(41); n = 2600
    P = np.stack([r.uniform(0, W, n), r.uniform(0, h, n)], 1); best = np.full((h, W), 9e9); zw = best.copy()
    from scipy.spatial import cKDTree
    Q = np.concatenate([P + [a * W, b * h] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    d, _ = cKDTree(Q).query(np.stack([x.ravel(), y.ravel()], 1), k=2); f1, f2 = d[:, 0].reshape(h, W), d[:, 1].reshape(h, W)
    narbe = sm(f2 - f1, 0, 3.2); m = rausch(h, W, 160, 60, 42, 2)
    g = 0.74 + 0.19 * narbe + 0.05 * m; abr = sm(m, 1.0, 2.4) * 0.09
    return np.repeat((g + abr)[..., None], 3, 2) * np.array([1.0, 0.975, 0.94]), 1.5 * narbe + 0.2 * m


def metall(h):
    d = rausch(h, W, 26, 22, 51); k = rausch(h, W, 90, 1.2, 52); m = rausch(h, W, 200, 70, 53); pat = sm(rausch(h, W, 60, 36, 54, 2), 1.0, 2.4)
    g = 0.84 + 0.05 * d + 0.03 * k + 0.055 * m - 0.17 * pat
    return np.repeat(g[..., None], 3, 2) * np.array([1.0, 0.995, 0.985]), 0.8 * d + 0.2 * k - 0.4 * pat


def papier(h):
    n = rausch(h, W, 170, 70, 61, 2); f = rausch(h, W, 14, 3, 62); al = sm(rausch(h, W, 120, 50, 63, 2), 1.2, 2.6)
    t = 0.7 + 0.08 * n + 0.04 * f - 0.22 * al
    return verlauf(t, [(0, '#b08a52'), (0.45, '#dcc08a'), (0.7, '#f3e3bd'), (1, '#fff8e2')]), 0.35 * n + 0.4 * f


def seiten(h):
    r = np.random.default_rng(71); z = np.repeat(r.uniform(0, 1, h // 2), 2)[:, None] + 0.35 * rausch(h, W, 160, 1.0, 72)
    return verlauf(0.35 + 0.5 * z, [(0, '#a98a58'), (0.5, '#dcc696'), (1, '#f7ebcb')]), 1.8 * z


# ---- Zierbänder: Abstandsfelder kleiner Muster, die sich in U wiederholen
def linie(px, py, pts, halb):
    d = np.full(px.shape, 9e9)
    for a, b in zip(pts[:-1], pts[1:]):
        ax, ay = a; bx, by = b; vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy + 1e-9
        t = np.clip(((px - ax) * vx + (py - ay) * vy) / L, 0, 1); d = np.minimum(d, np.hypot(px - ax - t * vx, py - ay - t * vy))
    return d - halb
def stern(px, py, n, r0, r1, dreh=0):
    a = np.arctan2(py, px) + dreh; r = np.hypot(px, py); s = np.pi / n; a = np.abs((a % (2 * s)) - s)   # a = 0 im Tal .. s an der Spitze
    p0 = np.array([r0 * np.cos(s), r0 * np.sin(s)]); p1 = np.array([r1, 0.0]); qx, qy = r * np.cos(a), r * np.sin(a)
    e = p0 - p1; nrm = np.array([e[1], -e[0]]) / np.hypot(*e); return (qx - p1[0]) * nrm[0] + (qy - p1[1]) * nrm[1]
def raute(px, py, a, b): return (np.abs(px) / a + np.abs(py) / b - 1) * min(a, b) * 0.75
def ranke(t, per, amp, ph=0): return [(per * s, amp * np.sin(2 * np.pi * s + ph)) for s in t]


def goldband(h):   # Goldranken und Sterne auf nachtblauem Email
    per = 256; y, x = np.mgrid[0:h, 0:W].astype(float); px = x % per; py = y - h / 2
    d = stern(px - 128, py, 8, 6, 19); d = np.minimum(d, np.hypot(px - 128, py) - 4)
    for c in (0, 256): d = np.minimum(d, raute(px - c, py, 13, 9)); d = np.maximum(d, -(raute(px - c, py, 7, 4.5)))
    for s in (-1, 1):
        tt = np.linspace(0, 1, 22); bog = [(128 + s * (26 + 72 * t), 13 * np.sin(np.pi * 1.6 * t) * (1 - 0.35 * t)) for t in tt]
        d = np.minimum(d, linie(px, py, bog, 2.0)); d = np.minimum(d, np.hypot(px - bog[-1][0], py - bog[-1][1]) - 4.5)
        d = np.minimum(d, linie(px, py, [(128 + s * (48 + 20 * t), 11 - 24 * t + 8 * t * t) for t in tt], 1.6))
    rand = np.abs(np.abs(py) - (h / 2 - 5)) - 2.4; d = np.minimum(d, rand)
    g = sm(-d, -0.8, 0.8); em = rausch(h, W, 90, 20, 81, 2)
    blau = verlauf(0.45 + 0.12 * em, [(0, '#162660'), (0.5, '#264a9a'), (1, '#4a7ed0')]); gold = verlauf(0.62 + 0.1 * rausch(h, W, 40, 12, 82) - 0.35 * (np.abs(py) / (h / 2)) * 0.5 + 0.25 * sm(-py, -h / 2, h / 2), [(0, '#8a5a14'), (0.5, '#e0a530'), (0.8, '#ffdd78'), (1, '#fff3bd')])
    c = lerp(blau, gold, g[..., None]); return c * (1 - 0.35 * (sm(d, 0, 5) < 1) * (d > 0) * (1 - sm(d, 0, 5)))[..., None], 5.0 * sm(-d, -2.0, 3.5)


def schnitzband(h, basis):   # geschnitzte Ranken in Holz
    per = 512; y, x = np.mgrid[0:h, 0:W].astype(float); px = x % per; py = y - h / 2; d = np.full((h, W), 9e9)
    tt = np.linspace(-0.05, 1.05, 60); d = np.minimum(d, linie(px, py, [(per * t, 26 * np.sin(2 * np.pi * t)) for t in tt], 4.2))
    for cx, s in ((128, 1), (384, -1)):   # Schnecken in den Bögen
        sp = [(cx + (26 - 21 * t) * np.cos(s * (2.2 + 8.2 * t)), -s * 8 + (26 - 21 * t) * np.sin(s * (2.2 + 8.2 * t))) for t in np.linspace(0, 1, 40)]
        d = np.minimum(d, linie(px, py, sp, 3.4)); d = np.minimum(d, np.hypot(px - cx, py + s * 8) - 7)
        for a, l in ((0.5, 40), (1.15, 44), (-0.3, 36), (2.4, 34)):   # Blätter
            bx, by = cx + s * 30 * np.cos(a), -s * 8 + s * 24 * np.sin(a)
            u_, v_ = np.cos(a) * s, np.sin(a) * s; qx = (px - bx) * u_ + (py - by) * v_; qy = -(px - bx) * v_ + (py - by) * u_
            d = np.minimum(d, np.where((qx > 0) & (qx < l), np.abs(qy) - 8.5 * np.sin(np.pi * np.clip(qx / l, 0, 1)) ** 0.7, 9e9))
    rand = np.abs(np.abs(py) - (h / 2 - 7)) - 3.4; d = np.minimum(d, rand); hoch = sm(-d, -2.5, 6.0)
    c = basis * lerp(0.52, 1.14, hoch)[..., None]; c = c * lerp(1.0, 0.72, (1 - sm(d, 0, 7)) * (d > 0))[..., None]
    return np.clip(c, 0, 1), 8.0 * hoch


def runenband(h):   # goldene Runen auf dunklem Grund
    per = 128; y, x = np.mgrid[0:h, 0:W].astype(float); r = np.random.default_rng(91); d = np.full((h, W), 9e9); pyv = y - h / 2
    pk = [(-14, -17), (0, -17), (14, -17), (-14, 0), (0, 0), (14, 0), (-14, 17), (0, 17), (14, 17)]
    for i in range(W // per):
        px = (x - (i + 0.5) * per); z = [pk[q] for q in r.permutation(9)[:4]]; m = (np.abs(px) < 60)
        dd = np.minimum(linie(px[m], pyv[m], z, 2.2), linie(px[m], pyv[m], [(-14 if i % 2 else 14, -18), (-14 if i % 2 else 14, 18)], 2.2)); d[m] = np.minimum(d[m], dd)
        q = np.hypot(x - i * per, pyv) - 2.6; d = np.minimum(d, q)
    d = np.minimum(d, np.abs(np.abs(pyv) - (h / 2 - 4)) - 1.6); g = sm(-d, -0.8, 0.8)
    grund = verlauf(0.4 + 0.12 * rausch(h, W, 70, 20, 92, 2), [(0, '#2c1c40'), (0.5, '#4e3468'), (1, '#7c5c98')])
    return lerp(grund, verlauf(np.full((h, W), 0.7), [(0, '#8a5a14'), (0.7, '#ffce62'), (1, '#ffffff')]), g[..., None]), -3.0 * sm(-d, -1.5, 2.5)


def stickband(h):   # gestickte Borte: Gold auf neutralem Stoff
    per = 128; y, x = np.mgrid[0:h, 0:W].astype(float); px = x % per - 64; py = y - h / 2
    d = stern(px, py, 8, 7, 20, np.pi / 8); q = (px + 64 + 64) % per - 64; d = np.minimum(d, raute(q, py, 12, 14)); d = np.maximum(d, -raute(q, py, 6, 7))
    d = np.minimum(d, np.abs(np.abs(py) - (h / 2 - 6)) - 3.5); g = sm(-d, -0.8, 0.8); faden = 0.5 + 0.5 * np.sin((x + y) * 2 * np.pi / 5.12)
    grund, hg = samt(256); grund, hg = grund[:h], hg[:h]
    return lerp(grund * 0.9, verlauf(0.45 + 0.4 * faden, [(0, '#a86e1c'), (0.6, '#efbb48'), (1, '#ffe796')]), g[..., None]), 0.6 * hg + 2.6 * g + 0.8 * g * faden


def blatt(h):   # vier Blätter nebeneinander (je 512 Pixel): Mittelrippe entlang U
    y, x = np.mgrid[0:h, 0:W].astype(float); u = (x % 512) / 512; v = (y - h / 2) / (h / 2); i = (x // 512).astype(int)
    rippe = np.exp(-(v / 0.05) ** 2) * (1 - 0.6 * u); nk = np.array([9, 12, 7, 15])[i]; s = np.abs(((u * nk - np.abs(v) * 1.6) % 1) - 0.5) * 2; neben = sm(s, 0.82, 1.0) * (1 - 0.3 * np.abs(v))
    n = rausch(h, W, 60, 40, 101, 2); rand = sm(np.abs(v), 0.55, 1.0)
    t = 0.56 + 0.12 * n + 0.32 * rippe + 0.17 * neben - 0.12 * rand - 0.12 * (1 - sm(u, 0, 0.3)) + 0.12 * u
    return np.repeat(np.clip(0.42 + 0.62 * t, 0, 1)[..., None], 3, 2), -1.8 * neben - 2.2 * rippe + 0.4 * n


def email(h):
    n = rausch(h, W, 120, 26, 111, 2); f = rausch(h, W, 2.2, 2.2, 112)
    c = verlauf(0.5 + 0.15 * n, [(0, '#1c3672'), (0.45, '#2c5cae'), (0.75, '#4486d4'), (1, '#86c0f4')]); st = sm(f, 3.1, 3.9)
    return lerp(c, hexc('#ffe9b0'), (st * 0.9)[..., None]), 0.15 * n


def erde(h):
    n = rausch(h, W, 14, 8, 121, 3); return verlauf(0.45 + 0.16 * n, [(0, '#1d130d'), (0.5, '#4a3322'), (1, '#8a6a48')]), 2.2 * n


def seil(h):
    y, x = np.mgrid[0:h, 0:W].astype(float); s = 0.5 + 0.5 * np.sin(2 * np.pi * (x / 32 + y / h)); f = rausch(h, W, 5, 2, 131)
    return verlauf(0.25 + 0.55 * s + 0.06 * f, [(0, '#a87c3a'), (0.5, '#e6c078'), (1, '#fff0c4')]), 4.0 * s


def bau():
    eiche = [(0, '#6a3a1c'), (0.28, '#a56a36'), (0.52, '#d0924e'), (0.75, '#e8b06a'), (1, '#fad29a')]
    nuss = [(0, '#472314'), (0.28, '#80482a'), (0.52, '#aa683c'), (0.75, '#c78652'), (1, '#e4ae78')]
    teile = {'eiche': holz(256, 100, eiche), 'nuss': holz(256, 200, nuss, 6.0), 'stein': stein(256), 'samt': samt(256), 'leder': leder(128), 'metall': metall(128),
             'papier': papier(128), 'seiten': seiten(64), 'gold': goldband(64), 'runen': runenband(64), 'stick': stickband(64), 'blatt': blatt(128), 'email': email(64), 'erde': erde(32), 'seil': seil(32)}
    b, hb = holz(128, 300, eiche, 2.5, 0); c, hh = schnitzband(128, b); teile['schnitz'] = (c, hh + 0.35 * hb)
    F = np.zeros((W, W, 3)); Nm = np.zeros((W, W, 3))
    for k, (y0, h, _, _) in STREIFEN.items():
        c, hh = teile[k]; F[y0:y0 + h] = c
        dx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) * 0.5; dy = np.gradient(hh, axis=0)
        n = np.stack([-dx * 0.55, dy * 0.55, np.ones_like(hh)], -1); Nm[y0:y0 + h] = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return (np.clip(F, 0, 1) * 255 + 0.5).astype(np.uint8), ((Nm * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    ziel = sys.argv[1] if len(sys.argv) > 1 else '../Texturen'
    f, n = bau(); Image.fromarray(f).save(f'{ziel}/MO_Farbe.png'); Image.fromarray(n).save(f'{ziel}/MO_Relief.png'); print('Atlas fertig')
