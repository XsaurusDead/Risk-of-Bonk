# schnitt.py: Schnittplatz. Zeitrampen mit echter Bewegungsunschärfe, Übergänge, Typo, Farbe. 1080x1920, 30 B/s
import cv2, numpy as np, os, glob, math, subprocess, sys, functools, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1); W, H, FPS = 1080, 1920, 30; HIER = os.path.dirname(os.path.abspath(__file__)); FILM = HIER + '/film/'
c01 = lambda x: 0. if x < 0 else 1. if x > 1 else float(x)
EASE = {'lin': lambda u: u, 's': lambda u: u * u * (3 - 2 * u), 'raus': lambda u: 1 - (1 - u) ** 3, 'rein': lambda u: u ** 3, 'expo': lambda u: 1 - 2 ** (-10 * u) if u < 1 else 1, 'expi': lambda u: 2 ** (10 * u - 10) if u > 0 else 0, 'halt': lambda u: 0}
def kf(t, pts, e='lin'):
    """Stützpunkte [(t, wert[, ease])]; ease gilt für das Stück bis zum nächsten Punkt"""
    if not isinstance(pts, (list, tuple)): return pts
    if t <= pts[0][0]: return pts[0][1]
    for a, b in zip(pts, pts[1:]):
        if t < b[0]: u = EASE[a[2] if len(a) > 2 else e]((t - a[0]) / (b[0] - a[0])); return a[1] + (b[1] - a[1]) * u
    return pts[-1][1]
_N = {}
def anzahl(n):
    if n not in _N: _N[n] = len(glob.glob(FILM + n + '_[0-9]*.jpg'))
    if not _N[n]: raise SystemExit('Szene fehlt: ' + n)
    return _N[n]
@functools.lru_cache(maxsize=60)
def roh(n, i): return cv2.imread(f'{FILM}{n}_{i:04d}.jpg')
_dis = None
@functools.lru_cache(maxsize=6)
def fluss(n, i):
    global _dis
    if _dis is None: _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    a, b = roh(n, i), roh(n, i + 1); k = 3; g = [cv2.cvtColor(cv2.resize(x, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (a, b)]; h, w = a.shape[:2]
    return tuple(cv2.resize(_dis.calc(p, q, None), (w, h)) * k for p, q in ((g[0], g[1]), (g[1], g[0])))
_GX = {}
def zwischen(n, i, u):
    """Zwischenbild über Bewegungsfluss"""
    a, b = roh(n, i), roh(n, i + 1); h, w = a.shape[:2]
    if (h, w) not in _GX: _GX[h, w] = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    X, Y = _GX[h, w]; v, r = fluss(n, i); A = cv2.remap(a, X - v[..., 0] * u, Y - v[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, X - r[..., 0] * (1 - u), Y - r[..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(A, 1 - u, B, u, 0)
def hole(n, f, df=0., blende=.55, flu=True):
    """Bild an Filmstelle f; df = Filmbilder je Ausgabebild (für Bewegungsunschärfe)"""
    mx = anzahl(n) - 1; f = max(0., min(mx, f)); df = abs(df)
    if df * blende > 1.05:
        k = min(7, int(df * blende) + 1); l = sorted({int(round(min(mx, max(0, f + (j / (k - 1) - .5) * df * blende)))) for j in range(k)}); s = np.zeros(roh(n, 0).shape, np.float32)
        for i in l: cv2.accumulate(roh(n, i), s)
        return (s / len(l)).astype(np.uint8)
    i = int(f); u = f - i
    if u < .08 or i >= mx: return roh(n, i)
    if u > .92: return roh(n, i + 1)
    return zwischen(n, i, u) if flu else cv2.addWeighted(roh(n, i), 1 - u, roh(n, i + 1), u, 0)
def lage(im, z=1., dx=0., dy=0., r=0., ox=.5, oy=.5, w=W, h=H, spiegel=False):
    """füllend in w x h legen, Zoom um (ox,oy), Verschiebung in Zielpixeln, Drehung in Grad"""
    ih, iw = im.shape[:2]; s = max(w / iw, h / ih) * z; a = math.radians(r); c, d = math.cos(a) * s, math.sin(a) * s; px, py = ox * iw, oy * ih; bx, by = (w - iw * s / z) / 2 + px * s / z, (h - ih * s / z) / 2 + py * s / z
    M = np.array([[c, -d, bx + dx - c * px + d * py], [d, c, by + dy - d * px - c * py]], np.float32)
    if spiegel: im = cv2.flip(im, 1)
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
def richtblur(im, l, winkel=0):
    if l < 3: return im
    k = max(3, int(l / 2) | 1); kl = cv2.resize(im, (W // 2, H // 2)) if im.shape[0] == H else im; K = np.zeros((k, k), np.float32); K[k // 2] = 1; K = cv2.warpAffine(K, cv2.getRotationMatrix2D((k / 2 - .5, k / 2 - .5), winkel, 1), (k, k)); K /= K.sum(); return cv2.resize(cv2.filter2D(kl, -1, K, borderType=cv2.BORDER_REFLECT), (im.shape[1], im.shape[0]))
def zoomblur(im, s, ox=.5, oy=.5, k=9):
    if s < .01: return im
    kl = cv2.resize(im, (W // 2, H // 2)); a = np.zeros(kl.shape, np.float32)
    for i in range(k): z = 1 + s * i / (k - 1); M = np.float32([[z, 0, (1 - z) * ox * W / 2], [0, z, (1 - z) * oy * H / 2]]); cv2.accumulate(cv2.warpAffine(kl, M, (W // 2, H // 2), borderMode=cv2.BORDER_REFLECT), a)
    b = cv2.resize((a / k).astype(np.uint8), (W, H)); q = min(1., s * 6); return cv2.addWeighted(b, q, im, 1 - q, 0) if q < 1 else b
def rgbsplit(im, d, dy=0):
    d = int(d); return im if not d and not dy else np.dstack([np.roll(im[..., 0], (dy, d), (0, 1)), im[..., 1], np.roll(im[..., 2], (-dy, -d), (0, 1))])
def glut(im, s=.35, ab=170, r=31):
    """weicher Schein der hellen Stellen"""
    k = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32); hell = np.clip((k.max(2) - ab) / (255 - ab), 0, 1)[..., None] * k; b = cv2.GaussianBlur(hell, (0, 0), r / 4) + .6 * cv2.GaussianBlur(hell, (0, 0), r); return cv2.add(im, np.clip(cv2.resize(b, (W, H)) * s, 0, 255).astype(np.uint8))
def _kurve(*p): x, y = zip(*p); return np.interp(np.arange(256), x, y)
LOOK = {  # je Kanal B, G, R + Sättigung
    'mild': (_kurve((0, 6), (70, 62), (170, 158), (255, 236)), _kurve((0, 2), (70, 60), (170, 158), (255, 240)), _kurve((0, 0), (70, 62), (170, 164), (255, 246)), .98),   # helle Szenen: Lichter abgesenkt
    'rein': (_kurve((0, 0), (64, 60), (190, 198), (255, 255)),) * 3 + (1.08,),
    'satt': (_kurve((0, 0), (60, 52), (190, 204), (255, 255)),) * 3 + (1.25,),
    'kalt': (_kurve((0, 14), (128, 142), (255, 255)), _kurve((0, 4), (128, 128), (255, 252)), _kurve((0, 0), (64, 50), (128, 112), (255, 240)), 1.05),
    'warm': (_kurve((0, 0), (128, 108), (255, 226)), _kurve((0, 0), (128, 126), (255, 248)), _kurve((0, 6), (128, 144), (255, 255)), 1.12),
    'kino': (_kurve((0, 20), (90, 88), (180, 160), (255, 232)), _kurve((0, 4), (64, 58), (190, 194), (255, 252)), _kurve((0, 0), (64, 50), (180, 196), (255, 255)), 1.08),
    'noir': (_kurve((0, 0), (70, 40), (180, 200), (255, 255)),) * 3 + (0.,),
    'halb': (_kurve((0, 0), (70, 50), (180, 200), (255, 255)),) * 3 + (.45,),
    'nacht': (_kurve((0, 10), (60, 74), (190, 214), (255, 255)), _kurve((0, 2), (60, 58), (190, 192), (255, 250)), _kurve((0, 6), (60, 54), (190, 186), (255, 250)), 1.18),
    'hell': (_kurve((0, 4), (50, 70), (128, 158), (200, 220), (255, 255)),) * 3 + (1.15,)}
def farbe(im, look, st=1.):
    if not look or st <= 0: return im
    b, g, r, s = LOOK[look]; o = cv2.LUT(im, np.dstack([b, g, r]).astype(np.uint8).reshape(1, 256, 3))
    if s != 1: gr = cv2.cvtColor(cv2.cvtColor(o, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); o = cv2.addWeighted(o, s, gr, 1 - s, 0)
    return o if st >= 1 else cv2.addWeighted(o, st, im, 1 - st, 0)
_rng = np.random.default_rng(9); _KORN = [np.repeat(cv2.resize(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None], 3, 2) for _ in range(5)]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32); _VIG = np.clip(1 - .55 * np.clip((((_xx / W - .5) / .72) ** 2 + ((_yy / H - .5) / .78) ** 2) - .32, 0, 1), 0, 1)[..., None]
def korn(im, i, k=3.0): return cv2.add(im, _KORN[i % 5] * k, dtype=cv2.CV_8U) if k else im
def vig(im, s=1.): return (im * (1 - s + s * _VIG)).astype(np.uint8) if s else im
# ---------------------------------------------------------------- Schrift
@functools.lru_cache(maxsize=400)
def _schrift(f, g): return ImageFont.truetype(f'{HIER}/ttf/{f}.ttf', g)
@functools.lru_cache(maxsize=600)
def textbild(text, fest=0, f='inter-tight-800', g=88, farb=(255, 255, 255), sp=0, zl=1.02, schatten=.78, weich=14, kontur=0, ausr='m', schein=None, umriss=0, uf=(0, 0, 0), kasten=None, betont=None, bf=(255, 222, 40)):
    """RGBA-Bild (vormultipliziert) einer Textzeile oder mehrerer; sp = Laufweite in Pixeln"""
    F = _schrift(f, g); Z = text.split('\n'); rand = 60 + umriss; a, de = F.getmetrics(); zh = int((a + de) * zl); br = lambda z: sum(F.getlength(c) for c in z) + sp * max(0, len(z) - 1) if sp else F.getlength(z); w = int(max(map(br, Z))) + 2 * rand; h = zh * len(Z) + 2 * rand; M = Image.new('L', (w, h), 0); D = ImageDraw.Draw(M)
    for i, z in enumerate(Z):
        x = {'m': (w - br(z)) / 2, 'l': rand, 'r': w - rand - br(z)}[ausr]; y = rand + i * zh
        if sp:
            for c in z: D.text((x, y), c, font=F, fill=255, stroke_width=kontur); x += F.getlength(c) + sp
        else: D.text((x, y), z, font=F, fill=255, stroke_width=kontur)
    A = np.asarray(M, np.float32) / 255; R = np.zeros((h, w, 4), np.float32); S = np.zeros((h, w), np.float32)
    if schatten: S = np.clip(cv2.GaussianBlur(np.roll(A, 3, 0), (0, 0), weich) * 1.5 + cv2.GaussianBlur(np.roll(A, 2, 0), (0, 0), 3) * .8, 0, 1) * schatten
    R[..., :3] = np.array(farb[::-1], np.float32) * A[..., None]; R[..., 3] = A + S * (1 - A)
    if betont:   # ein Wort farbig (nur einzeilig, ohne Laufweite)
        z = Z[0]; j = z.lower().find(betont.lower())
        if j >= 0: x0 = (w - br(z)) / 2 + br(z[:j]); x1 = x0 + br(z[j:j + len(betont)]); B = np.zeros((h, w, 1), np.float32); B[:, int(x0 - g * .02):int(x1 + g * .03)] = 1; R[..., :3] = R[..., :3] * (1 - B) + np.array(bf[::-1], np.float32) * A[..., None] * B
    if umriss:
        U = Image.new('L', (w, h), 0); Q = ImageDraw.Draw(U)
        for i, z in enumerate(Z):
            x = {'m': (w - br(z)) / 2, 'l': rand, 'r': w - rand - br(z)}[ausr]; y = rand + i * zh
            if sp:
                for c in z: Q.text((x, y), c, font=F, fill=255, stroke_width=umriss); x += F.getlength(c) + sp
            else: Q.text((x, y), z, font=F, fill=255, stroke_width=umriss)
        O = np.asarray(U, np.float32) / 255; Y = np.clip(cv2.GaussianBlur(np.roll(O, 5, 0), (0, 0), 7) * .55, 0, 1); a2 = O + Y * (1 - O); R[..., :3] = R[..., :3] + np.array(uf[::-1], np.float32) * (O * (1 - A))[..., None]; R[..., 3] = A + a2 * (1 - A)
    if kasten:   # (Farbe, Radius, Rand x, Rand y): Schild hinter dem Text
        kf_, ra, kx, ky = kasten; K = Image.new('L', (w, h), 0); Q = ImageDraw.Draw(K)
        for i, z in enumerate(Z):
            q = br(z); x = {'m': (w - q) / 2, 'l': rand, 'r': w - rand - q}[ausr]; y = rand + i * zh + (a + de) * .5; Q.rounded_rectangle((x - kx, y - g * .62 - ky, x + q + kx, y + g * .62 + ky), ra, fill=255)
        B = np.asarray(K, np.float32) / 255; Y = cv2.GaussianBlur(np.roll(B, 6, 0), (0, 0), 12) * .35; A_ = A[..., None]; R[..., :3] = np.array(farb[::-1], np.float32) * A_ + np.array(kf_[::-1], np.float32) * B[..., None] * (1 - A_); R[..., 3] = np.clip(A + np.maximum(B, Y) * (1 - A), 0, 1)
    if schein is not None: G = cv2.GaussianBlur(A, (0, 0), 16) * .9 + cv2.GaussianBlur(A, (0, 0), 42) * .8; R[..., :3] += np.array(schein[::-1], np.float32) * (G * (1 - A))[..., None]
    return R
def lege(im, R, x, y, alpha=1., s=1., maske=None, dreh=0.):
    """Textbild mit Mitte (x,y) auflegen; maske=(y0,y1) schneidet waagerecht"""
    if alpha <= .003: return im
    if abs(s - 1) > .002 or dreh: h, w = R.shape[:2]; nw, nh = max(2, int(w * s)), max(2, int(h * s)); R = cv2.resize(R, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    if dreh: h, w = R.shape[:2]; R = cv2.warpAffine(R, cv2.getRotationMatrix2D((w / 2, h / 2), dreh, 1), (w, h))
    h, w = R.shape[:2]; X, Y = int(round(x - w / 2)), int(round(y - h / 2)); x0, y0, x1, y1 = max(0, X), max(0, Y), min(im.shape[1], X + w), min(im.shape[0], Y + h)
    if maske: y0, y1 = max(y0, int(maske[0])), min(y1, int(maske[1]))
    if x1 <= x0 or y1 <= y0: return im
    q = R[y0 - Y:y1 - Y, x0 - X:x1 - X]; z = im[y0:y1, x0:x1].astype(np.float32); im[y0:y1, x0:x1] = np.clip(z * (1 - q[..., 3:] * alpha) + q[..., :3] * alpha, 0, 255).astype(np.uint8); return im
class Text:
    """art: 'auf' (schiebt aus Maske hoch), 'fade', 'pop', 'cut', 'weit' (Laufweite geht auf), 'wort' (Wörter einzeln auf zeiten), 'tipp'"""
    def __init__(s, text, t0, t1, y=960, x=540, art='auf', ein=.35, aus=.2, alpha=1., zeiten=None, dreh=0, **k): s.__dict__.update(text=text, t0=t0, t1=t1, x=x, y=y, art=art, ein=ein, aus=aus, al=alpha, zeiten=zeiten, dreh=dreh, k=k)
    def male(s, im, t):
        if not s.t0 <= t < s.t1: return im
        u = c01((t - s.t0) / s.ein) if s.ein else 1.; v = c01((s.t1 - t) / s.aus) if s.aus else 1.; a = s.al * EASE['s'](v); e = EASE['expo'](u)
        if s.art == 'cut': return lege(im, textbild(s.text, **s.k), s.x, s.y, a, dreh=s.dreh)
        if s.art == 'fade': return lege(im, textbild(s.text, **s.k), s.x, s.y, a * u, 1 + .02 * (t - s.t0), dreh=s.dreh)
        if s.art == 'pop': return lege(im, textbild(s.text, **s.k), s.x, s.y, a * c01(u * 3), 1.28 - .28 * e, dreh=s.dreh)
        if s.art == 'auf': R = textbild(s.text, **s.k); h = R.shape[0] - 60; return lege(im, R, s.x, s.y + (1 - e) * h * .8, a * c01(u * 2.2), maske=(s.y - h / 2 - 20, s.y + h / 2 + 10) if u < 1 else None)
        if s.art == 'weit': k = dict(s.k); k['sp'] = int(k.get('sp', 0) + 26 * EASE['raus'](u)); return lege(im, textbild(s.text, **k), s.x, s.y, a * u)
        if s.art == 'tipp': n = int(len(s.text) * u + .999); k = dict(s.k); F = _schrift(k.get('f', 'inter-tight-800'), k.get('g', 88)); g = F.getlength(s.text); n_ = F.getlength(s.text[:n]); return lege(im, textbild(s.text[:n], **k), s.x - g / 2 + n_ / 2, s.y, a) if n else im
        if s.art == 'wort':
            W_ = s.text.split(' '); k = dict(s.k); F = _schrift(k.get('f', 'inter-tight-800'), k.get('g', 88)); sp = F.getlength(' ') * 1.0; b = [F.getlength(w) for w in W_]; x = s.x - (sum(b) + sp * (len(W_) - 1)) / 2
            for i, w in enumerate(W_):
                z = s.zeiten[i] if s.zeiten else s.t0 + i * .12
                if t >= z: q = EASE['expo'](c01((t - z) / .22)); im = lege(im, textbild(w, **k), x + b[i] / 2, s.y + 14 * (1 - q), a * q, 1.12 - .12 * q)
                x += b[i] + sp
            return im
class Clip:
    """Stück Film von t0 bis t1. f: Stützpunkte [(t relativ, Filmbild, ease)], z/dx/dy/r ebenso; look; spiegel; blende"""
    def __init__(s, t0, t1, name, f=None, z=1., dx=0., dy=0., r=0., ox=.5, oy=.5, look=None, spiegel=False, blende=.55, flu=True, alpha=None, maske=None, fx=None):
        d = t1 - t0; n = anzahl(name); f = f if f is not None else (0, 1.); f = f if isinstance(f, list) else [(0, f[0]), (d, f[0] + f[1] * d * FPS)]; s.__dict__.update(t0=t0, t1=t1, name=name, f=f, z=z, dx=dx, dy=dy, r=r, ox=ox, oy=oy, look=look, sp=spiegel, bl=blende, flu=flu, alpha=alpha, maske=maske, fx=fx)
        if f[-1][1] > n + 1.5 or f[0][1] > n: print(f'  Achtung: {name} hat {n} Bilder, verlangt {f[-1][1]:.0f} bei {t0:.2f}')
    def bild(s, t, z=1., dx=0., dy=0., r=0., w=W, h=H):
        q = t - s.t0; a = kf(q, s.f); b = kf(q + 1 / FPS, s.f); im = hole(s.name, a, b - a, s.bl, s.flu); im = lage(im, kf(q, s.z) * z, kf(q, s.dx) + dx, kf(q, s.dy) + dy, kf(q, s.r) + r, s.ox, s.oy, w, h, s.sp); im = farbe(im, s.look)
        return s.fx(im, q) if s.fx else im
class Reel:
    def __init__(s, nr, dauer, look=None, korn=2.5, vig=.8, glut=0., hinter=(0, 0, 0)): s.nr = nr; s.d = dauer; s.clips = []; s.texte = []; s.sch = []; s.pu = []; s.ub = []; s.bl = []; s.rgb = []; s.nach = []; s.look = look; s.k = korn; s.v = vig; s.g = glut; s.hi = hinter
    def clip(s, *a, **k): s.clips.append(Clip(*a, **k)); return s
    def text(s, text, t0, t1, y=960, *a, **k): s.texte.append(Text(text, t0, t1, min(y, 1225), *a, **k)); return s
    def stoss(s, t, k=18, d=.35): s.sch.append((t, k, d)); return s               # Kamerastoß
    def punch(s, t, z=.07, d=.28): s.pu.append((t, z, d)); return s                # Zoomschlag
    def split(s, t, k=14, d=.18): s.rgb.append((t, k, d)); return s
    def blitz(s, t, k=.6, d=.14, f=(255, 255, 255)): s.bl.append((t, k, d, f)); return s
    def ueber(s, t, art='whip', d=.16, k=1.): s.ub.append((t, art, d, k)); return s  # Übergang um den Schnitt bei t
    def danach(s, f): s.nach.append(f); return s                                    # f(im, t) vor dem Text
    def ende(s, t0, text='SPELLDRAWN', unter='coming soon to Meta Quest', y=960, f='inter-tight-900', g=112, fu='inter-tight-600', gu=46, sp=-2, dunkel=.45, art='auf', farb=(255, 255, 255), **k):
        s.dun = (t0, dunkel); s.et = t0; s.n_vor = len(s.texte); s.text(text, t0, s.d + 1, y, art=art, f=f, g=g, sp=sp, farb=farb, aus=0, **k)
        if unter: s.text(unter, t0 + .18, s.d + 1, y + g * .5 + gu * 1.25, art='fade', f=fu, g=gu, aus=0, farb=farb)
        return s
    def grund(s, t):
        dx = dy = r = 0.; z = 1.
        for a, k, d in s.sch:
            if 0 <= t - a < d * 3: e = k * math.exp(-(t - a) / d * 2.2); q = (t - a) * 38; dx += e * math.sin(q * 1.0 + 1); dy += e * math.sin(q * 1.31 + 2.1); r += e * .035 * math.sin(q * .83)
        for a, k, d in s.pu:
            if 0 <= t - a < d * 4: z *= 1 + k * math.exp(-(t - a) / d * 2.5)
        if s.sch: z *= 1.02
        im = None
        for c in s.clips:
            if c.t0 <= t < c.t1 or (t >= s.d - 1e-6 and c.t1 >= s.d):
                b = c.bild(t, z, dx, dy, r)
                if c.alpha is None and c.maske is None: im = b
                else:
                    A = kf(t - c.t0, c.alpha) if c.alpha is not None else 1.; im = np.zeros_like(b) + np.uint8(s.hi[::-1]) if im is None else im
                    if c.maske is not None: M = np.clip(c.maske(t - c.t0), 0, 1)[..., None] * A; im = (im * (1 - M) + b * M).astype(np.uint8)
                    else: im = cv2.addWeighted(b, A, im, 1 - A, 0)
        return im if im is not None else np.full((H, W, 3), s.hi[::-1], np.uint8)
    def film(s, t):
        im = s.grund(t); i = int(round(t * FPS))
        for a, art, d, k in s.ub:
            q = (t - a) / d
            if -1 < q < 1:
                e = (1 - abs(q)) ** 2 * k
                if art in ('whip', 'whipl', 'hoch', 'runter'): v = art in ('hoch', 'runter'); sg = -1 if art in ('whip', 'hoch') else 1; o = int(sg * e * (H if v else W) * .55 * (1 if q < 0 else -1)); im = cv2.warpAffine(im, np.float32([[1, 0, 0 if v else o], [0, 1, o if v else 0]]), (W, H), borderMode=cv2.BORDER_REFLECT_101); im = richtblur(im, 260 * e, 90 if v else 0)
                elif art == 'zoom': im = zoomblur(im, .9 * e)
                elif art == 'dreh': im = lage(im, 1 + .5 * e, r=40 * e * (1 if q < 0 else -1)); im = zoomblur(im, .25 * e)
                elif art == 'schwarz': im = (im * (1 - (1 - abs(q)) ** .7 * k)).astype(np.uint8)
                elif art == 'glitch' and e > .05:
                    g = np.random.default_rng(i); im = im.copy()
                    for _ in range(9): y = g.integers(0, H - 60); h = g.integers(12, 170); im[y:y + h] = np.roll(im[y:y + h], int(g.normal(0, 90 * e)), 1)
                    im = rgbsplit(im, 26 * e)
        for a, k, d in s.rgb:
            if 0 <= t - a < d: im = rgbsplit(im, k * (1 - (t - a) / d) ** 1.5)
        if s.g: im = glut(im, s.g)
        im = farbe(im, s.look)
        for f in s.nach: im = f(im, t)
        for a, k, d, fb in s.bl:
            if 0 <= t - a < d * 3: im = cv2.addWeighted(im, 1, np.full_like(im, fb[::-1]), k * math.exp(-(t - a) / d * 1.6), 0)
        if s.v: im = vig(im, s.v)
        return im
    def schicht(s, im, t, pf='i'):
        im = np.array(im, copy=True); i = int(round(t * FPS)); V = s.fassung(pf); L = V['texte']; dun = V['dun']
        if dun and t >= dun[0]: im = (im * (1 - dun[1] * EASE['s'](c01((t - dun[0]) / .35)))).astype(np.uint8)
        for x in L: im = x.male(im, t)
        return korn(im, i, s.k)
    def nahtlos(s, t):   # YouTube: die letzten Bilder reissen in das erste Bild hinein, die Schleife laeuft ohne Bruch
        q = (t - (s.d - .1)) / .1; e = (1 - abs(q)) ** 2; im = s.film(0. if q >= 0 else t); o = int(-e * W * .5 * (1 if q < 0 else -1)); im = cv2.warpAffine(im, np.float32([[1, 0, o], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT_101); return richtblur(im, 240 * e, 0)
    def grundbild(s, t, pf): return s.nahtlos(t) if pf == 'y' and t > s.d - .2 else s.film(t)
    def bild(s, t, pf='i'): return s.schicht(s.grundbild(t, pf), t, pf)
    def fuer(s, pf, wort=None, plus=(), ende=None, stil=None): s.pf = {**getattr(s, 'pf', {}), pf: dict(wort=wort or {}, plus=plus, ende=ende, stil=stil or {})}; return s
    def fassung(s, pf):
        c = s.__dict__.setdefault('_fas', {})
        if pf in c: return c[pf]
        import plattform; c[pf] = plattform.mach(s, pf); return c[pf]
    def bogen(s, ziel, zeiten=None, sp=6, b=270, pf='i'):
        z = zeiten or [i * s.d / 23.999 for i in range(24)]; l = [cv2.resize(s.bild(min(s.d - .04, t), pf), (b, b * 16 // 9), interpolation=cv2.INTER_AREA) for t in z]
        for t, q in zip(z, l): cv2.putText(q, f'{t:.2f}', (6, b * 16 // 9 - 8), 0, .55, (0, 0, 0), 4); cv2.putText(q, f'{t:.2f}', (6, b * 16 // 9 - 8), 0, .55, (255, 255, 255), 1)
        while len(l) % sp: l.append(np.zeros_like(l[0]))
        cv2.imwrite(ziel, np.vstack([np.hstack(l[i:i + sp]) for i in range(0, len(l), sp)]), [1, 86])
    def schreibe(s, ziele, ton, crf=21):
        """ziele: {'i': pfad, 't': pfad, 'y': pfad}"""
        mr = min(7.0, 17.5 * 8 / (s.d + .1) - .3); n = int(round(s.d * FPS)); P = {}
        for pf, z in ziele.items(): P[pf] = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', ton, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'fast', '-crf', str(crf), '-maxrate', f'{mr:.2f}M', '-bufsize', f'{mr:.2f}M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-threads', '2', '-af', 'volume=-0.8dB', '-c:a', 'aac', '-b:a', '256k', '-t', f'{n / FPS:.4f}', '-movflags', '+faststart', z], stdin=subprocess.PIPE)
        for i in range(n):
            t = i / FPS; g = s.film(t)
            for pf, p in P.items(): p.stdin.write(s.schicht(s.grundbild(t, 'y') if pf == 'y' and t > s.d - .2 else g, t, pf).tobytes())
        for p in P.values(): p.stdin.close(); p.wait()
