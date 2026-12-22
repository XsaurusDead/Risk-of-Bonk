"""Eigene Texturstreifen: Seerosenblatt, Fischhaut mit Schuppen, Flossen, Libellenflügel, Gefieder, Blütenblatt."""
import numpy as np
from textur import W, rausch, sm, hexc, lerp
from muster import xy, grau

TAU = 2 * np.pi


def schuppen(s, a, ns, na):
    """Dachziegelartige Schuppen. s = 0..1 vom Maul zum Schwanz, a = Umlauf 0..1. Liefert Höhe (0 Rand … 1 Mitte) und Saum (1 = freier Rand)."""
    X = np.asarray(s, float) * ns; Y = np.asarray(a, float) * na; h = np.zeros(np.broadcast(X, Y).shape); saum = np.zeros_like(h); frei = np.ones_like(h, bool); r0 = np.floor(X)
    for dr in (2, 1, 0):   # vordere Schuppen liegen oben
        r = r0 - dr; v = np.where(np.mod(r, 2) == 0, 0.0, 0.5); dy = (Y + v) - np.round(Y + v); dx = (X - r) / 1.75; d = np.sqrt(np.maximum(dx, 0) ** 2 + (dy / 0.56) ** 2); ja = frei & (d < 1.0)
        h = np.where(ja, 1 - d ** 2 * 0.55, h); saum = np.where(ja, sm(d, 0.72, 0.98), saum); frei &= ~ja
    return h, saum


def flecken(s, w, L, warp):
    """Farbflecken: L = [(s, Winkel 0 Rücken … ±1 Bauch, Halblänge, Halbbreite)]; w = -1..1."""
    f = np.zeros_like(s)
    for c, b, rs, rb in L: f = np.maximum(f, 1.25 - np.sqrt(((s - c) / rs) ** 2 + ((w - b) / rb) ** 2) + warp)
    return f


ART = {
    'koi_rot':   dict(grund=('#fffaf0', '#fff4e8', '#ffffff'), rot=[(0.09, 0.0, 0.11, 0.42), (0.36, 0.10, 0.17, 0.62), (0.63, -0.12, 0.13, 0.60), (0.87, 0.05, 0.10, 0.70)], rf=('#f0340c', '#ff6a1c'), ns=36, na=30, rand='#b85a3c'),
    'koi_gold':  dict(grund=('#f09a10', '#ffc62c', '#fff0a8'), ns=34, na=28, rand='#b86808', netz=1.0),
    'koi_weiss': dict(grund=('#fdfeff', '#ffffff', '#ffffff'), rot=[(0.085, 0.0, 0.065, 0.24)], rf=('#e8200c', '#ff4a20'), schwarz=[(0.27, 0.28, 0.055, 0.30), (0.42, -0.22, 0.08, 0.34), (0.60, 0.20, 0.07, 0.42), (0.76, -0.24, 0.05, 0.34), (0.92, 0.10, 0.04, 0.40), (0.50, 0.62, 0.03, 0.12), (0.33, -0.60, 0.025, 0.10)], ns=36, na=30, rand='#8a9ab4'),
    'fischlein': dict(grund=('#2a6a8c', '#c4dcea', '#ffffff'), ns=30, na=20, rand='#5a7e98', streif=('#38e0d0', 0.40, 0.05)),
    'eisfisch':  dict(grund=('#7cb6dc', '#d4ecf8', '#ffffff'), ns=40, na=30, rand='#6aa0cc', baender='#5c98cc', rosa=1.0),
    'hoehle':    dict(grund=('#d8b4c4', '#f4dcdc', '#fff0ec'), ns=26, na=22, rand='#b088a4', rosa=1.0, adern='#c4587c'),
}


def fische(h, namen):
    """Je Fisch 512 Pixel lang (Maul links), v läuft einmal um den Körper: 0 und 1 Bauch, 0,5 Rücken."""
    y, x = np.mgrid[0:h, 0:512].astype(float); s = x / 511; a = (y + 0.5) / h; w = a * 2 - 1; q = np.abs(w); C, H = [], []
    for k, n in enumerate(namen):
        d = ART[n]; g = [hexc(c) for c in d['grund']]; r = lambda su, sv, sd: rausch(h, W, su, sv, 900 + 10 * k + sd)[:, :512]; t = q[..., None]; c = np.where(t < 0.45, lerp(g[0], g[1], sm(t, 0.0, 0.45)), lerp(g[1], g[2], sm(t, 0.45, 0.85))); warp = 0.20 * r(46, 34, 1) + 0.10 * r(18, 14, 2)
        kopf = 1 - sm(s, 0.185, 0.215); hs, saum = schuppen(s, a, d['ns'], d['na']); saum = saum * (1 - kopf) * (0.45 + 0.55 * (1 - sm(q, 0.7, 0.95))); hs = hs * (1 - kopf) + kopf * 0.7
        if 'streif' in d: sc, m, b = d['streif']; z = np.exp(-((q - m) / b) ** 2) * sm(s, 0.12, 0.3); c = c * (1 - 0.75 * z[..., None]) + hexc(sc) * 0.75 * z[..., None]
        if 'baender' in d: z = sm(np.sin(s * 46 + 1.2 * r(60, 40, 3)), 0.2, 0.9) * (1 - sm(q, 0.35, 0.75)) * 0.55; c = c * (1 - z[..., None]) + hexc(d['baender']) * z[..., None]
        if 'rot' in d: z = sm(flecken(s, w, d['rot'], warp), 0.18, 0.32); rc = lerp(hexc(d['rf'][0]), hexc(d['rf'][1]), np.clip(q * 1.2 + 0.12 * r(60, 40, 4), 0, 1)[..., None]); c = c * (1 - z[..., None]) + rc * z[..., None]
        if 'schwarz' in d: z = sm(flecken(s, w, d['schwarz'], warp * 1.25), 0.16, 0.30) * 0.94; c = c * (1 - z[..., None]) + hexc('#141a26') * z[..., None]
        if 'adern' in d: z = sm(1 - np.abs(r(40, 30, 5)) * 7, 0.2, 1.0) * 0.28 * (1 - kopf * 0.4); c = c * (1 - z[..., None]) + hexc(d['adern']) * z[..., None]
        if 'rosa' in d: z = np.exp(-((s - 0.19) / 0.035) ** 2) * sm(q, 0.2, 0.5) * (1 - sm(q, 0.8, 1.0)) * 0.55; c = c * (1 - z[..., None]) + hexc('#f07a90') * z[..., None]
        if d.get('netz'): c = c * (1 - 0.30 * saum[..., None] * (1 - sm(q, 0.3, 0.7))[..., None])
        rc = hexc(d['rand']); c = c * (1 - 0.34 * saum[..., None]) + c * rc * 0.34 * saum[..., None] * 1.1; c = c * (0.90 + 0.14 * hs[..., None]) + 0.05 * ((hs > 0.9) & (kopf < 0.1))[..., None]
        kiem = np.exp(-((s - (0.205 - 0.045 * (2 * np.clip(q, 0.15, 0.85) - 1) ** 2)) / 0.0055) ** 2) * sm(q, 0.12, 0.3) * (1 - sm(q, 0.86, 0.97)); c = c * (1 - 0.50 * kiem[..., None])   # Kiemendeckel
        sl = np.exp(-((q - 0.44) / 0.012) ** 2) * (1 - kopf) * 0.18 * (np.sin(s * d['ns'] * TAU) > -0.2); c = c * (1 - sl[..., None])   # Seitenlinie
        C.append(np.clip(c, 0, 1)); H.append(1.5 * hs - 1.6 * saum - 2.0 * kiem)
    return np.concatenate(C, 1), np.concatenate(H, 1)


def pad(h):
    """Seerosenblatt: u läuft einmal um das Blatt (seitlich nahtlos), v von der Mitte zum Rand; gegabelte Adern, helle Mitte, dunkler Saum."""
    y, x = np.mgrid[0:h, 0:W].astype(float); u = x / W; r = (y + 0.5) / h; n = 20; wob = 0.006 * np.sin(u * TAU * 7 + 5 * r); k = (u + wob) * n; d0 = np.abs(k - np.round(k)); ab = np.clip((r - 0.42) / 0.58, 0, 1) * 0.27
    d1 = np.minimum(np.abs(d0 - ab), d0 + 0 * r + 9 * (r > 0.44)); e2 = np.clip((r - 0.70) / 0.30, 0, 1) * 0.12; d2 = np.minimum(np.abs(d1 - e2), d1 + 9 * (r > 0.72)); breit = 0.030 + 0.10 * (1 - r) ** 2 + 0.05 * np.exp(-r / 0.10)
    ader = np.exp(-(d2 / breit) ** 2) * (1 - 0.35 * r); quer = sm(rausch(h, W, 9, 9, 720, 2), 0.9, 2.2) * 0.3; f = rausch(h, W, 90, 40, 721, 2); k_ = rausch(h, W, 8, 8, 722); mitte = np.exp(-(r / 0.13) ** 2)
    t = 0.70 + 0.045 * f + 0.02 * k_ + 0.22 * ader + 0.18 * mitte - 0.10 * sm(r, 0.80, 0.98) - 0.05 * quer; c = grau(t, (1, 1, 1)); c = c * lerp(np.array([1.0, 1.0, 1.0]), np.array([1.10, 1.02, 0.80]), (0.8 * ader + 0.4 * mitte)[..., None]); rot = sm(r, 0.90, 0.99)[..., None] * 0.55
    return np.clip(c * lerp(np.ones(3), np.array([1.35, 0.72, 0.62]), rot), 0, 1), -2.4 * ader + 0.6 * f + 0.5 * k_


def bluete(h):
    """Blütenblatt der Seerose: feine Längsadern, satter Grund, helle Spitze (je 256 Pixel eines, v quer)."""
    x, y = xy(h); u = (x % 256) / 256; v = (y - h / 2) / (h / 2); ad = 0.5 + 0.5 * np.cos(v * (4 + 5 * u) * TAU * 0.8); ad2 = 0.5 + 0.5 * np.cos(v * (9 + 9 * u) * TAU * 0.8 + 1); f = rausch(h, W, 60, 3, 480); t = 0.86 + 0.09 * u + 0.05 * ad ** 3 + 0.02 * ad2 + 0.018 * f - 0.05 * np.exp(-(v / 0.10) ** 2); return grau(t), 0.9 * ad + 0.4 * ad2


def flosse(h):
    """Flosse: 64 Strahlen über die Länge, v von der Wurzel zum Saum; die Strahlen gabeln sich, dazwischen dünne Haut."""
    x, y = np.mgrid[0:h, 0:W][::-1].astype(float); r = (y + 0.5) / h; k = (x / 32 + 0.10 * np.sin(x / W * TAU * 9 + 4 * r)) % 1 - 0.5; g = np.clip((r - 0.35) / 0.65, 0, 1) * 0.22; d = np.abs(np.abs(k) - g); st = np.exp(-(d / (0.10 - 0.04 * r)) ** 2); gl = 0.5 + 0.5 * np.cos(r * TAU * 11); f = rausch(h, W, 24, 10, 730)
    t = 0.80 + 0.19 * st * (0.85 + 0.15 * gl) + 0.03 * f + 0.05 * r - 0.10 * sm(r, 0.93, 1.0); return grau(t), 1.5 * st


def fluegel(h):
    """Libellenflügel (je 256 Pixel, u von der Wurzel zur Spitze): Netz aus Adern, dunkles Flügelmal, schillernde Felder."""
    x, y = np.mgrid[0:h, 0:W][::-1].astype(float); u = (x % 256) / 256; v = (y + 0.5) / h; i = x // 256; lx = u * 26; ly = v * 6 + 0.35 * np.sin(u * 9 + i); q = np.abs((lx + 0.5 * (np.floor(ly) % 2) + 0.25 * np.sin(ly * 2.1)) % 1 - 0.5) * 2; p = np.abs(ly % 1 - 0.5) * 2
    ader = np.maximum(sm(q, 0.74, 0.96) * 0.75, sm(p, 0.74, 0.98)); ader = np.maximum(ader, sm(v, 0.88, 0.95)); mal = sm(u, 0.80, 0.82) * (1 - sm(u, 0.90, 0.92)) * sm(v, 0.78, 0.82); feld = np.stack([0.80 + 0.16 * np.sin(u * 7 + 0.8 * i), 0.90 + 0.08 * np.sin(u * 9 + 2 + v * 4), 0.95 + 0.05 * np.sin(v * 6 + 1)], -1)
    c = feld * (1 - 0.72 * ader[..., None]) + np.array([0.10, 0.16, 0.20]) * 0.72 * ader[..., None]; c = c * (1 - 0.85 * mal[..., None]) + np.array([0.12, 0.08, 0.10]) * 0.85 * mal[..., None]; return np.clip(c, 0, 1), 1.0 * ader


def gefieder(h):
    """Deckfedern: überlappende Schuppen mit Schaft und Fahne, hell genug zum Einfärben. u nach hinten."""
    y, x = np.mgrid[0:h, 0:W].astype(float); ns = 44; na = 4; s = x / W; a = y / h; hs, saum = schuppen(s, a, ns, na); X = s * ns; best = None; Y = a * na; r = np.floor(X); v = np.where(np.mod(r, 2) == 0, 0.0, 0.5); dy = (Y + v) - np.round(Y + v); schaft = np.exp(-(dy / 0.03) ** 2); fahne = 0.5 + 0.5 * np.cos((np.abs(dy) * 34 - (X % 1) * 9)); f = rausch(h, W, 30, 12, 740, 2)
    t = 0.80 + 0.13 * hs - 0.13 * saum ** 2 + 0.05 * fahne + 0.05 * schaft + 0.025 * f; return grau(np.clip(t, 0, 1)), 1.6 * hs - 1.8 * saum + 0.35 * fahne
