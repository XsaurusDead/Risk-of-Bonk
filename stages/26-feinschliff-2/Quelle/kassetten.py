"""Bemalte Kassettendecke unter der Empore des Schlosses: Bildtafel mit vier Feldern (Sonne, Mondphasen, Sternkompass, Planeten), Holz- und Goldstreifen.
python3 kassetten.py <aus-Ordner>   -> Kassetten.webp (PC, 2048 breit), Kassetten_mobil.webp (Quest, 1536 breit)"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
N, BW, BH = 1024, 1.50, 2.06          # Pixel je Feld (vor dem Verkleinern ×2), Feld in Metern
SS = 2; M_ = N * SS
rng = np.random.default_rng(7)


def fbm(h, w, f, seed, ok=5):
    g = np.random.default_rng(seed); s = np.zeros((h, w), np.float32); a = 1; t = 0
    for i in range(ok):
        k = max(2, int(f * 2 ** i)); q = g.random((k + 1, k + 1)).astype(np.float32); q[-1] = q[0]; q[:, -1] = q[:, 0]; z = zoom(q, ((h + k) / (k + 1), (w + k) / (k + 1)), order=1, grid_mode=False)[:h, :w]; s += a * z; t += a; a *= .5
    return s / t


Y, X = np.mgrid[0:M_, 0:M_].astype(np.float32); x = ((X + .5) / M_ - .5) * BW; y = (.5 - (Y + .5) / M_) * BH; PX = BW / M_
w = np.arctan2(y, x); r = np.hypot(x, y)
ring = lambda rr, b, cx=0, cy=0: np.abs(np.hypot(x - cx, y - cy) - rr) - b
kreis = lambda cx, cy, rr: np.hypot(x - cx, y - cy) - rr


def strecke(ax, ay, bx, by, b):
    dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(x - ax - t * dx, y - ay - t * dy) - b


def stern(cx, cy, R, n, tief, dreh=np.pi / 2):
    """Stern mit n Zacken: Abstand und Seite der Zacke (für helle und dunkle Facetten)."""
    px, py = x - cx, y - cy; q = np.hypot(px, py); a = (np.arctan2(py, px) - dreh) % (2 * np.pi / n); s = a < np.pi / n; a = np.abs(np.where(a > np.pi / n, a - 2 * np.pi / n, a)); ux, uy = q * np.cos(a), q * np.sin(a)
    ax, ay = R, 0.0; bx, by = R * tief * np.cos(np.pi / n), R * tief * np.sin(np.pi / n); nx, ny = by - ay, -(bx - ax); l = np.hypot(nx, ny); return ((ux - ax) * nx + (uy - ay) * ny) / l, s


def mondsichel(cx, cy, R, versatz, dreh=0.0):
    c, s = np.cos(dreh), np.sin(dreh); return np.maximum(kreis(cx, cy, R), -kreis(cx + versatz * c, cy + versatz * s, R * 0.92))


def rahmen():
    a = np.maximum(np.abs(x) - (BW / 2 - .055), np.abs(y) - (BH / 2 - .055)); D = np.minimum(np.abs(a) - .0085, np.abs(a + .034) - .0035)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (BW / 2 - .055), sy * (BH / 2 - .055); q = np.hypot(x - cx, y - cy); ww = np.arctan2(np.abs(y - cy), np.abs(x - cx)); innen = a < 0
            D = np.where(innen, np.minimum(D, np.abs(q - .200) - .0055), D); D = np.where(innen, np.minimum(D, np.abs(q - .080) - .0045), D)
            z = np.pi / 2 / 9; f = np.abs((ww + z / 2) % z - z / 2) * q - .0085 * np.sin(np.clip((q - .092) / (.188 - .092), 0, .9999) * np.pi) ** .8; D = np.where(innen & (q > .092) & (q < .188), np.minimum(D, f), D)
            D = np.where(innen, np.minimum(D, q - .030), D)
    return D


def skala(R, n=72):
    """Gradkranz eines Astrolabiums."""
    D = np.minimum(ring(R, .0045), ring(R + .042, .0060)); z = 2 * np.pi / n; k = np.round(w / z); d = np.abs(w - k * z) * r; lang = (k % 6) == 0; D2 = np.where((r > R + .004) & (r < R + np.where(lang, .040, .022)), d - np.where(lang, .0042, .0022), 1); return np.minimum(D, D2)


def streusterne(seed, frei):
    g = np.random.default_rng(seed); D = np.full_like(x, 1.0); P = []
    for _ in range(400):
        px, py = g.uniform(-BW / 2 + .15, BW / 2 - .15), g.uniform(-BH / 2 + .15, BH / 2 - .15); R = g.choice([.036, .026, .017, .010], p=[.14, .22, .30, .34])
        if np.hypot(px, py) < frei + R + .03 or any(np.hypot(px - a, py - b) < R + c + .035 for a, b, c in P) or (abs(abs(py) - .735) < .115 + R and abs(px) < .47 + R) or min(np.hypot(abs(px) - BW / 2 + .055, abs(py) - BH / 2 + .055), 9) < .24 + R: continue
        P.append((px, py, R))
        if len(P) > 62: break
    for px, py, R in P:
        i0, i1 = int((.5 - (py + R * 1.2) / BH) * M_), int((.5 - (py - R * 1.2) / BH) * M_) + 1; j0, j1 = int((.5 + (px - R * 1.2) / BW) * M_), int((.5 + (px + R * 1.2) / BW) * M_) + 1; s = np.s_[max(i0, 0):i1, max(j0, 0):j1]
        if R <= .010: d = np.hypot(x[s] - px, y[s] - py) - R * .62
        else:
            n = 5 if R < .03 else 8; t = .42 if n == 5 else .36; dr = g.uniform(0, 6.28) if n == 5 else np.pi / 2; ux, uy = x[s] - px, y[s] - py; q = np.hypot(ux, uy); a = (np.arctan2(uy, ux) - dr) % (2 * np.pi / n); a = np.abs(np.where(a > np.pi / n, a - 2 * np.pi / n, a)); vx, vy = q * np.cos(a), q * np.sin(a); bx, by = R * t * np.cos(np.pi / n), R * t * np.sin(np.pi / n); nx, ny = by, -(bx - R); l = np.hypot(nx, ny); d = ((vx - R) * nx + vy * ny) / l
        D[s] = np.minimum(D[s], d)
    return D


def sonne():
    D = np.minimum(kreis(0, 0, .150), ring(.176, .0055)); hell = np.zeros_like(x)
    for k in range(32):
        a0 = k * np.pi / 16; u = x * np.cos(a0) + y * np.sin(a0); v = -x * np.sin(a0) + y * np.cos(a0); gerade = k % 2 == 0; L = .420 if k % 4 == 0 else .375 if gerade else .345; t = np.clip((u - .19) / (L - .19), 0, 1); v2 = v - (0 if gerade else .012 * np.sin(t * 9.4) * t); d = np.abs(v2) - (.0225 if gerade else .0150) * (1 - t) ** (.85 if gerade else .7); d = np.where((u > .19) & (u < L), d, 1); hell = np.where((d < 0) & gerade, np.where(v2 > 0, .22, -.20), hell); D = np.minimum(D, d)
    gr = np.full_like(x, 1.0)   # Spirale in der Scheibe, leicht vertieft
    a = (w % (2 * np.pi)) / (2 * np.pi); 
    for k in range(5): gr = np.minimum(gr, np.abs(r - (k + a) * .031) - .0036)
    hell = np.where((r < .143) & (gr < 0), -.55, hell); return np.minimum(D, skala(.470)), hell


def mondphasen():
    D = mondsichel(-.012, 0, .185, .085); hell = np.zeros_like(x); s, seite = stern(.075, .012, .078, 5, .42, np.pi / 2 + .3); D = np.minimum(D, s); hell = np.where(s < 0, np.where(seite, .18, -.18), hell); D = np.minimum(D, ring(.262, .0040))
    for k in range(8):
        a = np.pi / 2 - k * np.pi / 4; cx, cy = .352 * np.cos(a), .352 * np.sin(a); R = .052; rand = np.abs(kreis(cx, cy, R)) - .0032; ph = k / 8; u = (x - cx) / R; v = np.clip(1 - ((y - cy) / R) ** 2, 0, 1) ** .5; g = np.cos(ph * 2 * np.pi)
        voll = (u > g * v) if ph <= .5 else (u < -g * v); d = np.where(voll, kreis(cx, cy, R), 1) if 0 < k else np.full_like(x, 1.0); D = np.minimum(D, np.minimum(rand, d))
        a2 = a + np.pi / 8; q, sd = stern(.352 * np.cos(a2), .352 * np.sin(a2), .024, 4, .36, a2); D = np.minimum(D, q)
    return np.minimum(D, skala(.470)), hell


def kompass():
    hell = np.zeros_like(x); D = np.full_like(x, 1.0)
    for R, n, t, dr in ((.315, 8, .40, np.pi / 8), (.430, 4, .30, np.pi / 4), (.455, 4, .26, 0.0)):
        d, s = stern(0, 0, R, n, t, dr); hell = np.where(d < .006, np.where(d < 0, np.where(s, .24, -.26), -.9), hell); D = np.minimum(D, d)
    D = np.minimum(D, kreis(0, 0, .062)); hell = np.where(kreis(0, 0, .062) < 0, 0, hell); hell = np.where(np.abs(kreis(0, 0, .045)) < .004, -.6, hell); D2 = np.where(D > .012, ring(.338, .0042), 1); D3 = np.where(D > .012, np.abs(ring(.366, 0)) - .0028, 1); return np.minimum(np.minimum(D, np.minimum(D2, D3)), skala(.470)), hell


def planeten():
    hell = np.zeros_like(x); s, seite = stern(0, 0, .105, 12, .58, 0); D = np.minimum(s, kreis(0, 0, .058)); hell = np.where((s < 0) & (r > .058), np.where(seite, .2, -.2), hell); hell = np.where(np.abs(r - .044) < .0035, -.5, hell)
    for i, (R, a, pr, art) in enumerate(((.150, 1.1, .020, 0), (.212, 3.9, .029, 1), (.282, 5.5, .026, 2), (.352, 2.45, .046, 3), (.425, .35, .036, 4))):
        cx, cy = R * np.cos(a), R * np.sin(a); frei = np.hypot(x - cx, y - cy) > pr + .012; D = np.minimum(D, np.where(frei, ring(R, .0028), 1)); q = kreis(cx, cy, pr); D = np.minimum(D, q); u, v = (x - cx) / pr, (y - cy) / pr
        if art == 1: hell = np.where((q < 0) & (np.abs(np.sin(v * 5)) < .22), -.5, hell)
        if art == 3: hell = np.where((q < 0) & ((np.abs(v - .25) < .09) | (np.abs(v + .25) < .07)), -.5, hell)
        if art == 4: c, z = np.cos(.5), np.sin(.5); e = np.abs(np.hypot((u * c + v * z) / 1.85, (-u * z + v * c) / .52) - 1) * pr * .6 - .0035; D = np.minimum(D, e); hell = np.where((e < .003) & (e > 0) & (q < 0), -.7, hell)
        if art == 2: D = np.minimum(D, kreis(cx + pr * 1.7, cy + pr * .5, .008))
    return np.minimum(D, skala(.470)), hell


def beiwerk(i):
    """Kleine Zeichen über und unter dem Mittelbild."""
    D = np.full_like(x, 1.0); hell = np.zeros_like(x)
    for sy in (-1, 1):
        cy = sy * .735
        if (i + (sy > 0)) % 2: d, s = stern(0, cy, .098, 8, .40); D = np.minimum(D, d); hell = np.where(d < 0, np.where(s, .2, -.22), hell)
        else: D = np.minimum(D, mondsichel(-.010, cy, .080, .040, .25)); d, s = stern(.034, cy + .010, .030, 5, .42, 1.8); D = np.minimum(D, d)
        for sx in (-1, 1):
            t = np.clip((np.abs(x) - .13) / .26, 0, 1); yy = cy + .030 * np.sin(t * np.pi * 2) * sy; d = np.where((x * sx > .13) & (x * sx < .39), np.abs(y - yy) - .0060 * np.sin(np.clip(t, .02, .98) * np.pi) ** .6, 1); D = np.minimum(D, d); D = np.minimum(D, kreis(sx * .415, cy, .0115)); D = np.minimum(D, kreis(sx * .448, cy, .0065))
    return D, hell


def feld(i, bild):
    A, ha = bild(); B, hb = beiwerk(i); C = np.minimum(rahmen(), streusterne(40 + i, .56)); D = np.minimum(np.minimum(A, B), C); hell = np.where(A < 0, ha, np.where(B < 0, hb, 0)) + np.where((A >= 0) & (A < .006), np.minimum(ha, 0), 0)
    # Lasurblau: Pigmentwolken, Pinselzüge, dunkler Rand, feine Risse
    p = fbm(M_, M_, 5, 100 + i); q = fbm(M_, M_, 40, 200 + i, 4); st = gaussian_filter(np.random.default_rng(300 + i).random((M_, M_)).astype(np.float32), (1.2, 26)); st = (st - st.mean()) / st.std()
    v = np.clip(1.10 - .55 * (np.abs(x) / (BW / 2)) ** 3 - .45 * (np.abs(y) / (BH / 2)) ** 3 + .30 * np.exp(-(r / .55) ** 2), .3, 1.5); a = np.clip((p - .30) * 1.7, 0, 1)[..., None]
    blau = (np.array([.018, .042, .150]) * (1 - a) + np.array([.034, .120, .300]) * a) * v[..., None] * (1 + .16 * (q - .5) * 2 + .055 * st)[..., None]
    f1 = fbm(M_, M_, 9, 400 + i, 4); riss = np.exp(-(np.abs(f1 - .5) / .0035) ** 2) * np.clip((fbm(M_, M_, 4, 500 + i, 2) - .48) * 6, 0, 1); blau *= (1 - .45 * riss)[..., None]
    # Blattgold, erhaben: Höhe aus dem Abstand, Licht von links oben
    h = np.clip(-D / .0065, 0, 1); h = np.sin(h * np.pi / 2) + .10 * (q - .5) + np.where(hell < -.35, -.55, 0) * (D < 0); h = gaussian_filter(h, 1.6); gy, gx = np.gradient(h); l = np.clip((-gx * .72 - gy * .69) * -3.2, -1, 1)
    abr = np.clip((fbm(M_, M_, 22, 600 + i, 4) - .585) * 9, 0, 1) * .34; m = np.clip(.5 - D / (PX * 1.6), 0, 1)
    gold = np.array([.640, .400, .105]) * (1 + .34 * (p - .5) + .22 * (q - .5) + .78 * hell)[..., None]; gold = gold * (1 - .55 * np.clip(-l, 0, 1))[..., None] + np.array([.62, .50, .26]) * (np.clip(l, 0, 1) ** 1.3)[..., None]; gold = gold * (1 - abr[..., None]) + np.array([.200, .095, .040]) * abr[..., None]
    sch = gaussian_filter(np.roll(m, (7, 5), (0, 1)), 6); blau *= (1 - .55 * sch)[..., None]; blau += (gaussian_filter(m, 46) * .05)[..., None] * np.array([1., .7, .3])
    return blau * (1 - m[..., None]) + gold * m[..., None]


def streifen(b, h):
    """Eiche, längs gemasert, waagerecht wiederholbar."""
    X_, Y_ = np.meshgrid(np.arange(b) / b, np.arange(h) / h); g = np.random.default_rng(3); v = np.zeros((h, b), np.float32); wo = .05 * np.sin(2 * np.pi * (X_ + .2)) + .03 * np.sin(2 * np.pi * (3 * X_ + .5))
    for f, a in ((9, .5), (23, .3), (61, .2)): ph = g.uniform(0, 6.28, 3); v += a * np.sin(2 * np.pi * f * (Y_ + wo * (1 + .5 * np.sin(2 * np.pi * X_ + ph[0]))) + ph[1])
    n = g.random((h, b)).astype(np.float32); n = gaussian_filter(n, (.8, 30), mode='wrap'); n = (n - n.mean()) / n.std(); v = .5 + .22 * v + .16 * n; c0, c1, c2 = np.array([.070, .028, .012]), np.array([.235, .105, .042]), np.array([.420, .215, .092]); v = np.clip(v, 0, 1)[..., None]
    return np.where(v < .5, c0 + (c1 - c0) * v * 2, c1 + (c2 - c1) * (v * 2 - 1))


def goldstreifen(b, h):
    """Perlstab aus Gold, waagerecht wiederholbar."""
    X_, Y_ = np.meshgrid(np.arange(b), np.arange(h)); z = b / 48; u = ((X_ % z) / z - .5) * 2; v = (Y_ / h - .5) * 2; q = np.hypot(u * 1.05, v * 1.05); hh = np.sqrt(np.clip(1 - q ** 2, 0, 1)); l = np.clip(hh * .75 - u * .30 - v * .45, 0, 1.3); g = np.array([.60, .37, .095]) * (.28 + .95 * l)[..., None] + np.array([.75, .62, .36]) * (np.clip(l - .82, 0, 1) * 2.2)[..., None]; return np.where((q < 1)[..., None], g, np.array([.085, .042, .014]))


if __name__ == '__main__':
    aus = sys.argv[1]; F = [feld(i, b) for i, b in enumerate((sonne, mondphasen, kompass, planeten))]; T = np.concatenate([np.concatenate(F[:2], 1), np.concatenate(F[2:], 1)], 0); T = T.reshape(T.shape[0] // 2, 2, T.shape[1] // 2, 2, 3).mean((1, 3))
    T = np.concatenate([T, streifen(2048, 160), goldstreifen(2048, 32)], 0); T = np.clip(T, 0, 1); T = np.where(T <= .0031308, T * 12.92, 1.055 * T ** (1 / 2.4) - .055); im = Image.fromarray((T * 255 + .5).astype(np.uint8)); print(im.size)
    im.save(aus + '/Kassetten.webp', quality=90, method=6); im.resize((1536, 1680), Image.LANCZOS).save(aus + '/Kassetten_mobil.webp', quality=88, method=6)
