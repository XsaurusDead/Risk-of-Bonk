# beat.py: eigenes Klangstudio für moderne Stile. Alles selbst erzeugt, keine Samples.
import numpy as np, math, wave, zlib
from numba import njit
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; TAU = 2 * np.pi
N = lambda s: max(1, int(round(s * SR)))
T = lambda d: np.arange(N(d)) / SR
_NM = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
def m(s):
    """'f#3' -> Midi"""
    if not isinstance(s, str): return s
    p = _NM[s[0].lower()]; i = 1
    while i < len(s) and s[i] in '#b': p += 1 if s[i] == '#' else -1; i += 1
    return p + 12 * (int(s[i:]) + 1)
hz = lambda x: 440.0 * 2 ** ((m(x) - 69) / 12)
db = lambda x: 10 ** (x / 20)
SK = {'moll': [0, 2, 3, 5, 7, 8, 10], 'dur': [0, 2, 4, 5, 7, 9, 11], 'dor': [0, 2, 3, 5, 7, 9, 10], 'phr': [0, 1, 3, 5, 7, 8, 10], 'hm': [0, 2, 3, 5, 7, 8, 11], 'phd': [0, 1, 4, 5, 7, 8, 10], 'lyd': [0, 2, 4, 6, 7, 9, 11], 'mix': [0, 2, 4, 5, 7, 9, 10], 'pent': [0, 3, 5, 7, 10], 'hira': [0, 2, 3, 7, 8]}
def st(root, sk, i):
    """Stufe i (0..) der Skala über root (Midi)"""
    s = SK[sk]; return m(root) + s[i % len(s)] + 12 * (i // len(s))
def akk(root, sk, i, n=3, lage=0):
    a = [st(root, sk, i + 2 * k) for k in range(n)]
    for _ in range(lage): a = sorted(a[1:] + [a[0] + 12])
    for _ in range(-lage): a = sorted([a[-1] - 12] + a[:-1])
    return a

@njit(cache=True, fastmath=True)
def _saw(f, p, w):
    n = len(f); y = np.empty(n)
    for i in range(n):
        d = f[i] / 48000.0; v = 2 * p - 1
        if p < d: t = p / d; v -= t + t - t * t - 1
        elif p > 1 - d: t = (p - 1) / d; v -= t * t + t + t + 1
        if w > 0:
            q = p + w
            if q >= 1: q -= 1
            u = 2 * q - 1
            if q < d: t = q / d; u -= t + t - t * t - 1
            elif q > 1 - d: t = (q - 1) / d; u -= t * t + t + t + 1
            v = v - u
        y[i] = v; p += d
        if p >= 1: p -= 1
    return y
@njit(cache=True, fastmath=True)
def _svf(x, fc, q, art):
    n = len(x); y = np.empty(n); a = 0.0; b = 0.0
    for i in range(n):
        f = min(max(fc[i], 15.0), 21000.0); g = math.tan(math.pi * f / 48000.0); k = 1.0 / q[i]; h = 1.0 / (1.0 + g * (g + k)); v3 = x[i] - b; v1 = h * (a + g * v3); v2 = b + g * v1; a = 2 * v1 - a; b = 2 * v2 - b
        y[i] = v2 if art == 0 else (v1 * k if art == 1 else x[i] - k * v1 - v2)
    return y
def _arr(x, n): return np.full(n, float(x)) if np.isscalar(x) else np.asarray(x, float)[:n]
def saw(f, n, p=0.0, w=0.0): return _saw(_arr(f, n), p % 1.0, w)
def svf(x, fc, q=.8, art='lp'):
    A = {'lp': 0, 'bp': 1, 'hp': 2}[art]
    if x.ndim == 2: return np.stack([svf(c, fc, q, art) for c in x])
    n = len(x); return _svf(x, _arr(fc, n), _arr(q, n), A)
def lp(x, f, o=2): return sosfilt(butter(o, min(f, 23000), 'low', fs=SR, output='sos'), x, axis=-1)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=-1)
def bp(x, a, b, o=2): return hp(lp(x, b, o), a, o)
def nz(x): return x / (np.max(np.abs(x)) + 1e-12)
def kante(x, a=.001, b=.006):
    x = np.array(x, float); i, j = min(N(a), x.shape[-1] // 2), min(N(b), x.shape[-1] // 2); x[..., :i] *= .5 - .5 * np.cos(np.linspace(0, np.pi, i)); x[..., -j:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, j)); return x
def adsr(d, a=.005, h=.1, s=.7, r=.08):
    """d = Haltezeit; Länge d + 5r"""
    t = T(d + r * 5); e = np.where(t < a, t / a, s + (1 - s) * np.exp(-np.maximum(0, t - a) / h)); i = min(N(d), len(e) - 1); return np.where(t > d, e[i] * np.exp(-(t - d) / r), e)
def sat(x, k=2.0): return np.tanh(k * x) / np.tanh(k)
def st2(x, p=0.0):
    if x.ndim == 2: return x
    a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)]) * 1.4142 * .7071 * 1.4142 / 1.4142
def fuege(n, *l):
    y = np.zeros(n)
    for x, i in l: k = min(len(x), n - i); y[i:i + k] += x[:k]
    return y

class Kasten:
    """Instrumente. Rückgabe mono (n,) oder stereo (2,n), Spitze etwa 1"""
    def __init__(s, seed=1): s.r = np.random.default_rng(seed); s.c = {}
    def ns(s, n): return s.r.standard_normal(n)
    def _c(s, k, f):
        if k not in s.c: s.c[k] = f()
        return s.c[k]
    # ---------------- Schlagzeug
    def kick(s, art='trap', ton=None):
        def f():
            P = {'trap': (49, 190, .035, .30, 1.6, .5), 'house': (50, 230, .028, .20, 1.8, .35), 'phonk': (46, 210, .04, .28, 3.5, .8), 'dnb': (54, 260, .022, .13, 2.2, .7), 'hart': (52, 330, .05, .26, 9.0, .8), 'garage': (52, 200, .025, .15, 1.7, .4), 'weich': (48, 110, .04, .2, 1.1, .12), 'tek': (47, 260, .03, .24, 3.0, .5), 'riesig': (38, 150, .07, .75, 2.4, .6)}[art]
            f0, df, tf, ta, k, kl = P; f0 = hz(ton) if ton is not None else f0; d = ta * 5; t = T(d); fr = f0 + df * np.exp(-t / tf) + 900 * np.exp(-t / .0022); x = np.sin(TAU * np.cumsum(fr) / SR) * np.exp(-(t / ta) ** 1.25); x = sat(x, k); c = bp(s.ns(len(t)), 1800, 9000) * np.exp(-t / .004); x = x + kl * .5 * nz(c); return kante(nz(lp(x, 12000)), .0004, .02)
        return s._c(('k', art, ton), f)
    def snare(s, art='trap'):
        def f():
            P = {'trap': (185, .07, .16, 1500, 11000, .9), 'dnb': (205, .06, .12, 900, 12000, 1.0), 'garage': (220, .04, .09, 1400, 12000, .9), 'hart': (170, .08, .2, 700, 10000, 1.2), 'lofi': (190, .06, .1, 700, 5200, .8), 'gross': (150, .14, .42, 500, 9000, 1.1)}[art]
            f0, tb, tn, a, b, g = P; t = T(tn * 6); body = np.sin(TAU * np.cumsum(f0 * (1 + .8 * np.exp(-t / .012))) / SR) * np.exp(-t / tb) + .5 * np.sin(TAU * f0 * 1.52 * t) * np.exp(-t / (tb * .6)); no = nz(bp(s.ns(len(t)), a, b)) * (np.exp(-t / tn) * .75 + .6 * np.exp(-t / .008)); return kante(nz(sat(body * .8 + g * no, 1.6)), .0004, .02)
        return s._c(('s', art), f)
    def clap(s, art='a'):
        def f():
            t = T(.5); e = np.zeros(len(t))
            for i, d in enumerate((0, .010, .021, .034)): e += np.where(t >= d, np.exp(-np.maximum(0, t - d) / (.006 if i < 3 else (.11 if art == 'a' else .05))), 0) * (.8 if i < 3 else 1)
            return kante(nz(bp(s.ns(len(t)), 900, 7500 if art == 'a' else 4500) * e + .25 * hp(s.ns(len(t)), 6000) * e), .0003, .02)
        return s._c(('cl', art), f)
    def hat(s, tau=.035, hell=1.0):
        def f():
            t = T(tau * 7); x = sum(np.sign(np.sin(TAU * q * hell * t + i)) for i, q in enumerate((3527, 4793, 5411, 6157, 7393, 8219))) / 6; x = .55 * x + .7 * s.ns(len(t)) * .4; return kante(nz(hp(x, 7200, 3) * np.exp(-t / tau)), .0003, .004)
        return s._c(('h', tau, hell), f)
    def ohat(s, tau=.16): return s.hat(tau, .97)
    def crash(s, tau=.9):
        def f(): t = T(tau * 5); x = sum(np.sin(TAU * q * t + q) for q in s.r.uniform(2800, 12500, 34)) / 9 + s.ns(len(t)) * .8; x2 = sum(np.sin(TAU * q * t + q) for q in s.r.uniform(2800, 12500, 34)) / 9 + s.ns(len(t)) * .8; e = np.exp(-t / tau) * (1 - .6 * np.exp(-t / .004)); return kante(np.stack([nz(hp(x, 3000) * e), nz(hp(x2, 3000) * e)]), .001, .1)
        return s._c(('cr', tau), f)
    def ride(s, tau=.35):
        def f(): t = T(tau * 5); x = sum(np.sin(TAU * q * t + q) / (1 + i * .15) for i, q in enumerate((3130, 4170, 5230, 6340, 7710, 9120, 10400))); return kante(nz(hp(x + .3 * s.ns(len(t)), 3000) * (np.exp(-t / tau) + .8 * np.exp(-t / .01))), .0004, .02)
        return s._c(('ri', tau), f)
    def rim(s):
        def f(): t = T(.08); return kante(nz(np.sin(TAU * 1720 * t) * np.exp(-t / .006) + .6 * np.sin(TAU * 480 * t) * np.exp(-t / .012) + .4 * bp(s.ns(len(t)), 2000, 8000) * np.exp(-t / .003)), .0003, .01)
        return s._c('rim', f)
    def shaker(s, d=.09):
        def f(): t = T(d); return kante(nz(bp(s.ns(len(t)), 4500, 12000) * np.sin(np.pi * np.minimum(1, t / d)) ** 1.5), .002, .01)
        return s._c(('sh', d), f)
    def cow(s, n, d=.28):
        """Phonk-Glocke, gestimmt"""
        def f():
            fr = hz(n); t = T(d * 3); x = saw(fr, len(t), 0, .5) + .8 * saw(fr * 1.4805, len(t), .3, .5); x = bp(x, max(200, fr * .7), min(9000, fr * 6)); return kante(sat(nz(x) * (np.exp(-t / d) * .7 + .5 * np.exp(-t / .02)), 2.2), .0005, .02)
        return s._c(('cow', m(n), d), f)
    def tom(s, n, tau=.22):
        def f(): fr = hz(n); t = T(tau * 5); return kante(nz(sat(np.sin(TAU * np.cumsum(fr * (1 + .9 * np.exp(-t / .03))) / SR) * np.exp(-t / tau) + .12 * lp(s.ns(len(t)), 2500) * np.exp(-t / .03), 1.6)), .0005, .02)
        return s._c(('tom', m(n), tau), f)
    def taiko(s, n=40, tau=.5):
        def f(): fr = hz(n); t = T(tau * 5); x = np.sin(TAU * np.cumsum(fr * (1 + .5 * np.exp(-t / .045))) / SR) * np.exp(-t / tau) + .5 * np.sin(TAU * fr * 1.6 * t) * np.exp(-t / (tau * .3)) + .3 * np.sin(TAU * fr * 2.3 * t) * np.exp(-t / (tau * .2)); no = bp(s.ns(len(t)), 150, 2600) * np.exp(-t / .03); return kante(nz(sat(x + .5 * nz(no), 1.9)), .0006, .05)
        return s._c(('tk', n, tau), f)
    def log(s, n, d=.3):
        """Amapiano-Holzbass"""
        fr = hz(n); t = T(d + .35); e = np.minimum(1, t / .003) * np.where(t < d, np.exp(-t / .5), np.exp(-d / .5) * np.exp(-(t - d) / .05)); x = np.sin(TAU * np.cumsum(fr * (1 + .55 * np.exp(-t / .018))) / SR + 1.9 * np.exp(-t / .05) * np.sin(TAU * fr * 2 * t)); return kante(sat(x * e, 2.4), .0006, .02)
    # ---------------- Bass
    def b808(s, n, d, k=2.6, von=None, gl=.06):
        f1 = hz(n); t = T(d + .12); fr = np.full(len(t), f1) if von is None else f1 * (hz(von) / f1) ** np.exp(-t / gl); fr = fr * (1 + 1.6 * np.exp(-t / .012)); e = np.where(t < d, np.exp(-t / 1.3), np.exp(-d / 1.3) * np.exp(-(t - d) / .02)); x = np.sin(TAU * np.cumsum(fr) / SR) * e; return kante(lp(sat(x, k), 5200), .001, .02)
    def reese(s, n, d, hell=700, bew=.8, q=1.2, k=2.0, det=14):
        f = hz(n); L = N(d + .06); t = np.arange(L) / SR; x = sum(saw(f * 2 ** (c / 1200), L, s.r.random()) for c in (-det, -det / 3, det / 3, det)); fc = hell * (1 + bew * np.sin(TAU * .5 * t + 1) * .6 + .2 * np.sin(TAU * 1.3 * t)); y = np.stack([svf(x, fc, q), svf(x, fc * 1.08, q)]); y = sat(nz(hp(y, 90)), k) * .8 + .85 * np.sin(TAU * f * t); return kante(y * .6, .003, .03)
    def growl(s, n, d, rate=4, k=4.0, lo=250, hi=2600, form='sin', fmi=3.0):
        """Bass mit sprechendem Filter; rate = Schwingungen über die ganze Länge"""
        f = hz(n); L = N(d + .04); t = np.arange(L) / SR; u = t / d; w = {'sin': .5 - .5 * np.cos(TAU * rate * u), 'tri': np.abs(2 * ((rate * u) % 1) - 1), 'ab': 1 - (rate * u) % 1, 'auf': (rate * u) % 1}[form]; fc = lo * (hi / lo) ** w; mo = np.sin(TAU * f * t + fmi * w * np.sin(TAU * f * 2 * t) + .6 * fmi * np.sin(TAU * f * t * .5)); x = .6 * mo + .5 * saw(f, L) + .4 * saw(f * 1.006, L, .4); y = svf(x, fc, 2.6) + .5 * svf(x, fc * 2.4, 3.5, 'bp'); y = sat(nz(y), k); y = .75 * hp(y, 110) + .8 * np.sin(TAU * f * t); return kante(y * .62, .003, .02)
    def acid(s, n, d, off=500, umf=3200, q=7, ta=.12, akz=1.0, von=None):
        f = hz(n); L = N(d + .03); t = np.arange(L) / SR; fr = np.full(L, f) if von is None else f * (hz(von) / f) ** np.exp(-t / .03); x = saw(fr, L); y = svf(x, off + umf * akz * np.exp(-t / ta), q); return kante(sat(nz(y), 2.4) * np.where(t < d, 1, np.exp(-(t - d) / .01)), .002, .01)
    def orgel(s, n, d):
        """Garage-Orgelbass"""
        f = hz(n); t = T(d + .1); e = np.where(t < d, np.exp(-t / .5), np.exp(-d / .5) * np.exp(-(t - d) / .02)); x = np.sin(TAU * f * t) + .5 * np.sin(TAU * 2 * f * t + .8 * np.exp(-t / .04)) + .28 * np.sin(TAU * 3 * f * t) * np.exp(-t / .1) + .16 * np.sin(TAU * 5 * f * t) * np.exp(-t / .05); return kante(sat(nz(x) * e, 1.6), .002, .015)
    def sub(s, n, d, k=1.2): f = hz(n); t = T(d + .08); return kante(sat(np.sin(TAU * f * t) + .15 * np.sin(TAU * 2 * f * t), k) * np.where(t < d, 1, np.exp(-(t - d) / .02)), .008, .02)
    # ---------------- Flächen und Melodie
    def supersaw(s, noten, d, fc=5200, a=.01, r=.12, umf=0, ta=.25, det=16, q=.8, st7=7):
        L = N(d + r * 5); t = np.arange(L) / SR; l = np.zeros(L); rr = np.zeros(L)
        for n in (noten if hasattr(noten, '__len__') and not isinstance(noten, str) else [noten]):
            f = hz(n)
            for i in range(st7): c = (i / (st7 - 1) - .5) * 2 * det; x = saw(f * 2 ** (c / 1200), L, s.r.random()); p = .5 + .45 * ((i % 2) * 2 - 1) * (i / st7 + .2); l += x * (1 - p); rr += x * p
        e = adsr(d, a, .4, .85, r); e = np.pad(e, (0, max(0, L - len(e))))[:L]; f2 = fc + umf * np.exp(-t / ta); y = np.stack([svf(l, f2, q), svf(rr, f2, q)]); return kante(nz(hp(y, 140)) * e, .002, .03)
    def pluck(s, n, d=.25, fc=900, umf=5200, ta=.07, q=1.4, w=0.0, det=7):
        f = hz(n); L = N(d + .3); t = np.arange(L) / SR; x = np.stack([saw(f * 2 ** (det / 1200), L, .1, w) + saw(f, L, .5, w), saw(f * 2 ** (-det / 1200), L, .7, w) + saw(f, L, .2, w)]); return kante(nz(svf(x, fc + umf * np.exp(-t / ta), q)) * np.exp(-t / d), .001, .02)
    def pad(s, noten, d, fc=1500, a=.5, r=.6, bew=.3):
        L = N(d + r * 4); t = np.arange(L) / SR; y = np.zeros((2, L))
        for n in noten:
            f = hz(n)
            for i, c in enumerate((-11, -4, 5, 12)): x = saw(f * 2 ** ((c + 3 * np.sin(TAU * .3 * t + i)) / 1200), L, s.r.random()); y[i % 2] += x; y[1 - i % 2] += .35 * x
        e = adsr(d, a, 1, .95, r); e = np.pad(e, (0, max(0, L - len(e))))[:L]; return kante(nz(hp(svf(y, fc * (1 + bew * np.sin(TAU * .17 * t)), .7), 130)) * e, .01, .1)
    def chor(s, noten, d, vok='a', a=.25, r=.5):
        F = {'a': (700, 1150, 2700), 'o': (450, 800, 2600), 'u': (330, 720, 2400), 'e': (480, 1800, 2600)}[vok]; L = N(d + r * 4); t = np.arange(L) / SR; y = np.zeros((2, L))
        for n in noten:
            f = hz(n)
            for i in range(5): v = f * 2 ** ((s.r.uniform(-14, 14) + 14 * np.sin(TAU * s.r.uniform(4.6, 5.8) * t + s.r.uniform(0, 6)) * np.clip(t / .5, 0, 1)) / 1200); x = saw(v, L, s.r.random()); y[i % 2] += x; y[1 - i % 2] += .4 * x
        z = sum(g * np.stack([svf(c, np.full(L, fr), 6 + 2 * k, 'bp') for c in y]) for k, (fr, g) in enumerate(zip(F, (1, .7, .3)))) + .12 * lp(y, 500) + .02 * hp(s.ns(L), 4000); e = adsr(d, a, 1, .95, r); e = np.pad(e, (0, max(0, L - len(e))))[:L]; return kante(nz(z) * e, .01, .1)
    def glocke(s, n, d=1.2, ratio=3.5, idx=2.2, hell=1.0): f = hz(n); t = T(d * 4); x = np.sin(TAU * f * t + idx * np.exp(-t / (d * .35)) * np.sin(TAU * f * ratio * t)) + .3 * hell * np.sin(TAU * f * 2.005 * t) * np.exp(-t / (d * .4)); return kante(nz(x * np.exp(-t / d)), .0008, .05)
    def epiano(s, n, d=1.0, v=.8): f = hz(n); t = T(d + .5); e = np.where(t < d, np.exp(-t / 1.6), np.exp(-d / 1.6) * np.exp(-(t - d) / .09)); x = np.sin(TAU * f * t + 1.1 * v * np.exp(-t / .5) * np.sin(TAU * f * t)) + .22 * v * np.sin(TAU * f * 14 * t) * np.exp(-t / .03) + .2 * np.sin(TAU * 2 * f * t) * np.exp(-t / .6); w = .18 * np.sin(TAU * 4.6 * t); y = nz(x) * e; return kante(np.stack([y * (1 - w), y * (1 + w)]), .002, .03)
    def klavier(s, n, d=1.5, v=.8):
        f = hz(n); t = T(d + .6); y = np.zeros((2, len(t))); B = .00035
        for k in range(1, 18):
            fk = f * k * math.sqrt(1 + B * k * k)
            if fk > 15000: break
            a = math.exp(-k / (3 + 7 * v)) * abs(math.sin(math.pi * k / 8.1) + .15) / k ** .4; ta = 3.2 * (220 / f) ** .5 / (1 + .35 * k)
            for ch, dt in ((0, -.35), (1, .35)): y[ch] += a * np.sin(TAU * (fk + dt) * t + s.r.uniform(0, 6)) * (.7 * np.exp(-t / ta) + .3 * np.exp(-t / (ta * 3)))
        h = lp(s.ns(len(t)), 1800) * np.exp(-t / .006); e = np.where(t < d, 1, np.exp(-(t - d) / .12)); return kante(nz(y + .25 * nz(h)) * e, .0015, .05)
    def saite(s, n, d=1.2, hell=.5, dumpf=.9965):
        """gezupfte Saite (Laute, Gitarre)"""
        f = hz(n); L = N(d + .3); p = int(SR / f); b = lp(s.ns(p + 200), 1500 + 9000 * hell)[200:200 + p]; y = _ks(nz(b), L, dumpf - .002 * (f / 1000)); t = np.arange(L) / SR; return kante(nz(y) * np.where(t < d, 1, np.exp(-(t - d) / .06)), .0008, .04)
    def blech(s, noten, d, a=.08, k=2.5, hell=2600, r=.25):
        """Kino-Blech"""
        L = N(d + r * 5); t = np.arange(L) / SR; y = np.zeros((2, L)); e = adsr(d, a, .6, .75, r); e = np.pad(e, (0, max(0, L - len(e))))[:L]
        for n in noten:
            f = hz(n)
            for i, c in enumerate((-9, -3, 4, 10)): x = saw(f * 2 ** (c / 1200) * (1 + .012 * np.exp(-t / .05)), L, s.r.random()); y[i % 2] += x; y[1 - i % 2] += .5 * x
        return kante(sat(nz(svf(y, 180 + hell * e ** 1.6, 1.0)), k) * e, .003, .1)
    def streich(s, noten, d, a=.12, r=.25, hell=3800, kurz=False):
        L = N(d + r * 5); t = np.arange(L) / SR; y = np.zeros((2, L)); a = .012 if kurz else a
        for n in noten:
            f = hz(n)
            for i in range(6): v = f * 2 ** ((s.r.uniform(-10, 10) + 9 * np.sin(TAU * s.r.uniform(5, 6.2) * t + s.r.uniform(0, 6)) * np.clip(t / .3, 0, 1)) / 1200); x = saw(v, L, s.r.random()); y[i % 2] += x; y[1 - i % 2] += .4 * x
        e = adsr(d, a, .15 if kurz else .8, .35 if kurz else .9, .06 if kurz else r); e = np.pad(e, (0, max(0, L - len(e))))[:L]; return kante(nz(hp(lp(y, hell), 150)) * e, .003, .05)
    def lead(s, n, d, von=None, w=.5, fc=3600, vib=.35, gl=.04): f = hz(n); L = N(d + .15); t = np.arange(L) / SR; fr = (np.full(L, f) if von is None else f * (hz(von) / f) ** np.exp(-t / gl)) * 2 ** (vib * np.sin(TAU * 5.4 * t) * np.clip((t - .18) / .2, 0, 1) / 12); x = saw(fr, L, 0, w) + .5 * saw(fr * 1.004, L, .3); return kante(sat(nz(svf(x, fc, 1.1)), 1.4) * np.where(t < d, 1, np.exp(-(t - d) / .035)), .004, .02)
    def hoover(s, noten, d): L = N(d + .2); t = np.arange(L) / SR; b = 2 ** (-3 * np.exp(-t / .05) / 12); y = sum(np.stack([saw(hz(n) * b * 2 ** (c / 1200), L, s.r.random(), .4) + saw(hz(n) * .5 * b * 2 ** (-c / 1200), L, s.r.random()) for c in (-22, 19)]) for n in noten); return kante(sat(nz(svf(y, 5200, 1.0)), 1.8) * np.where(t < d, 1, np.exp(-(t - d) / .04)), .004, .03)
    # ---------------- Übergänge
    def steig(s, d, lo=300, hi=9000, ton=None):
        t = T(d); u = t / d; x = np.stack([svf(s.ns(len(t)), lo * (hi / lo) ** u, 1.6, 'bp') for _ in (0, 1)]); x = nz(x) * u ** 2
        if ton is not None: f = hz(ton) * 2 ** (u ** 1.5 * 1.0); x = x * .7 + .35 * np.stack([saw(f, len(t)), saw(f * 1.008, len(t), .4)]) * u ** 2.2 * .5
        return kante(x, .02, .006)
    def fall(s, d=1.2): t = T(d); u = t / d; return kante(nz(np.stack([svf(s.ns(len(t)), 7000 * (.03) ** u, 1.0, 'bp') for _ in (0, 1)])) * (1 - u) ** 2, .002, .05)
    def rueck(s, d=.8, tau=.35): x = s.crash(tau)[:, :N(d)][:, ::-1]; return kante(nz(x) * np.linspace(0, 1, x.shape[1]) ** 1.2, .02, .004)
    def wucht(s, d=2.2, f0=34, hart=2.2):
        t = T(d); x = np.sin(TAU * np.cumsum(f0 + 85 * np.exp(-t / .06)) / SR) * np.exp(-t / (d * .22)); no = np.stack([lp(s.ns(len(t)), 3500) for _ in (0, 1)]) * np.exp(-t / .09); no2 = np.stack([bp(s.ns(len(t)), 300, 6000) for _ in (0, 1)]) * np.exp(-t / .012); return kante(nz(sat(x + .35 * nz(no) + .3 * nz(no2), hart)), .0006, .2)
@njit(cache=True)
def _ks(b, L, d):
    p = len(b); y = np.empty(L); buf = b.copy(); i = 0
    for k in range(L): v = buf[i]; j = i + 1 if i + 1 < p else 0; y[k] = v; buf[i] = d * .5 * (v + buf[j]); i = j
    return y
@njit(cache=True)
def _folger(p, a, r):
    y = np.empty(len(p)); e = 0.0
    for i in range(len(p)): e = p[i] + (e - p[i]) * (a if p[i] > e else r); y[i] = e
    return y
def hall(t60=1.8, damp=5500, pre=.012, seed=5, hell=1.0):
    r = np.random.default_rng(seed); n = N(t60 * 1.2 + pre); t = np.arange(n) / SR; out = []
    for c in (0, 1):
        x = r.standard_normal(n); y = np.zeros(n)
        for a, b, k in ((120, 500, 1.05), (500, 2000, 1.0), (2000, 6000, .62), (6000, 14000, .34)): y += bp(x, a, b) * np.exp(-6.91 * t / (t60 * k)) * (1 if b <= 2000 else (damp / 5500) * hell * (.8 if b <= 6000 else .5))
        y *= np.minimum(1, t / .025) ** .6
        for d in (.0113, .0171, .0231, .0297, .0411, .0533): y[N(d + c * .0019)] += 7 * r.choice((-1, 1)) * (1 - d * 12)
        out.append(np.concatenate([np.zeros(N(pre)), y])[:n])
    y = np.stack(out); return y / np.sqrt((y ** 2).sum(1, keepdims=True))
def kgew(x):
    b = np.fft.rfft(x, axis=-1); f = np.fft.rfftfreq(x.shape[-1], 1 / SR); g = np.sqrt(1 + (10 ** .4 - 1) / (1 + (1500 / np.maximum(f, 1)) ** 4)) / np.sqrt(1 + (45 / np.maximum(f, 1)) ** 4); return np.fft.irfft(b * g, x.shape[-1], axis=-1)
def lufs(x):
    y = kgew(x); w = N(.4); h = N(.1); c = np.cumsum(np.pad((y ** 2).sum(0), (1, 0))); i = np.arange(0, max(1, len(c) - 1 - w), h); p = (c[np.minimum(i + w, len(c) - 1)] - c[i]) / w; p = p[p > 1e-7]
    if not len(p): return -99.
    p = p[p > p.mean() * .1]; return -.691 + 10 * np.log10(p.mean())
def grenze(x, thr):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = np.abs(x).max(0); p = maximum_filter1d(p, 2 * N(.0025) + 1); g = np.minimum(1, thr / np.maximum(p, 1e-9)); g = 1 - _folger(1 - g, 0.0, math.exp(-1 / (SR * .06))); g = uniform_filter1d(g, N(.0025)); y = x * g; return np.clip(y, -thr, thr)
ZIEL = {'modern': [(30, -9), (45, -3), (60, 0), (90, 1), (150, 0), (300, -2.5), (600, -4.5), (1200, -6.5), (2500, -8), (5000, -10.5), (9000, -13.5), (14000, -19)],
        'weich': [(30, -14), (60, -3), (90, 0), (150, 0), (300, -1.5), (600, -4), (1200, -7), (2500, -10.5), (5000, -15), (9000, -21), (14000, -30)],
        'kino': [(30, -6), (45, -2), (60, 0), (90, 0), (150, -1), (300, -2), (600, -4), (1200, -6), (2500, -8.5), (5000, -12), (9000, -16), (14000, -23)]}
class Stueck:
    def __init__(s, bpm, dauer, seed=1, t60=1.6, damp=5500, ziel='modern', lu=-13.0, schleife=False):
        s.bpm = bpm; s.b = 60 / bpm; s.d = dauer; s.n = N(dauer); s.K = Kasten(seed); s.r = np.random.default_rng(seed + 77); s.sp = {}; s.t60 = t60; s.damp = damp; s.ziel = ziel; s.lu = lu; s.schl = schleife; s.seed = seed; s.pump = []; s.auto = {}
    def spur(s, name, g=-12, p=0., h=0., e=0., sc=0., lo=None, hi=None, k=0, br=1.0):
        """g = Ziel-Lautheit der Spur in LUFS, p Lage, h Hall, e Echo, sc Pumpen 0..1, lo/hi Schnitt, k Sättigung, br Breite"""
        s.sp[name] = dict(x=np.zeros((2, s.n + N(6))), g=g, p=p, h=h, e=e, sc=sc, lo=lo, hi=hi, k=k, br=br); return s
    def setz(s, name, beat, x, v=1., p=None, sek=False):
        S_ = s.sp[name]; i = int(round((beat if sek else beat * s.b) * SR)); x = st2(np.asarray(x, float), S_['p'] if p is None else p) * v
        if i < 0: x = x[:, -i:]; i = 0
        k = min(x.shape[1], S_['x'].shape[1] - i)
        if k > 0: S_['x'][:, i:i + k] += x[:, :k]
    def muster(s, name, von, text, klang, schritt=.25, swing=0., mens=.0, mal=1, v=1.):
        """'x.o.' x=laut o=mittel -=leise; klang Feld oder f(i)"""
        text = text.replace(' ', '').replace('|', '')
        for w in range(mal):
            for i, c in enumerate(text):
                if c in '.': continue
                b = von + (w * len(text) + i) * schritt + (swing * schritt if i % 2 else 0) + (s.r.normal(0, mens) if mens else 0); x = klang(i) if callable(klang) else klang; s.setz(name, max(0, b), x, {'x': 1, 'o': .7, '-': .42, '\'': .2}[c] * v * (1 + s.r.uniform(-.05, .05)))
                if name.startswith('kick') and c in 'xo': s.pump.append(b * s.b)
    def melo(s, name, von, noten, f, v=1., schritt=.25):
        """noten: Liste (Ton|None|Liste, Länge in Schritten[, v])"""
        b = von
        for q in noten:
            if q[0] is not None: s.setz(name, b, f(q[0], q[1] * schritt * s.b), v * (q[2] if len(q) > 2 else 1))
            b += q[1] * schritt
        return b
    def fahrt(s, name, punkte, art='lp', q=.9): s.auto.setdefault(name, []).append((punkte, art, q))   # Filterfahrt: [(beat, Hz)]
    def laut(s, name, punkte): s.auto.setdefault(name, []).append((punkte, 'vol', 0))                  # Lautstärke: [(beat, dB)]
    def fertig(s, pfad=None, leise=False):
        n = s.n + N(6); t = np.arange(n) / SR; pu = np.zeros(n)
        for a in s.pump: i = int(a * SR); k = min(n - i, N(.42)); pu[i:i + k] = np.maximum(pu[i:i + k], np.exp(-(np.arange(k) / SR / .13) ** 1.6)) if k > 0 else 0
        pu = lp(pu, 180); dry = np.zeros((2, n)); wet = np.zeros((2, n)); ech = np.zeros((2, n)); info = []
        for name, S_ in s.sp.items():
            x = S_['x']
            if not np.any(x): continue
            l0 = lufs(x[:, :s.n]); x = x * db(S_['g'] - l0) if l0 > -90 else x
            for pk, art, q in s.auto.get(name, []):
                pb = np.array([a for a, _ in pk]) * s.b; w = np.array([b for _, b in pk], float)
                if art == 'vol': x = x * 10 ** (np.interp(t, pb, w) / 20)
                else: x = svf(x, np.exp(np.interp(t, pb, np.log(w))), q, art)
            if S_['lo']: x = hp(x, S_['lo'])
            if S_['hi']: x = lp(x, S_['hi'])
            if S_['k']: pk_ = np.max(np.abs(x)); x = sat(x / pk_, S_['k']) * pk_; x = x * db(S_['g'] - lufs(x[:, :s.n]))
            if S_['br'] != 1: M, D = x.mean(0), (x[0] - x[1]) / 2 * S_['br']; x = np.stack([M + D, M - D])
            x = x * (1 - S_['sc'] * pu); info.append(f"{name} {lufs(x[:, :s.n]):.0f}"); dry += x; wet += x * S_['h']; ech += x * S_['e']
        if np.any(ech):
            y = np.zeros_like(ech); D = N(.75 * s.b); z = hp(lp(ech, 4200), 300)
            for i in range(1, 7):
                k = D * i
                if k >= n: break
                y[i % 2][k:] += z.mean(0)[:n - k] * .55 ** i; y[1 - i % 2][k:] += .3 * z.mean(0)[:n - k] * .55 ** i
            dry += y; wet += y * .25
        if np.any(wet): I = hall(s.t60, s.damp, seed=s.seed); W = np.stack([fftconvolve(hp(wet[c], 160), I[c])[:n] for c in (0, 1)]); dry += W * .9
        x = hp(dry, 27, 2)
        if s.schl: x[:, :N(6)] += x[:, s.n:s.n + N(6)]; x = x[:, :s.n]
        else: x = x[:, :s.n].copy(); k = min(N(.35), s.n // 4); x[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
        # Klangbalance halb an die Zielkurve ziehen (höchstens 5 dB)
        L = x.shape[1]; P = (np.abs(np.fft.rfft(x, axis=1)) ** 2).sum(0); f = np.fft.rfftfreq(L, 1 / SR); mi = np.geomspace(32, 14000, 24); ist = np.array([10 * np.log10(P[(f > c / 1.16) & (f < c * 1.16)].sum() + 1e-9) for c in mi]); zf, zw = zip(*ZIEL[s.ziel]); so = np.interp(np.log(mi), np.log(zf), zw); d_ = so - ist; d_ -= np.median(d_); d_ = np.clip(d_ * .75, -8, 8); d_ = np.convolve(np.pad(d_, 1, 'edge'), [.25, .5, .25], 'valid'); g = 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(mi), d_) / 20); x = np.fft.irfft(np.fft.rfft(x, axis=1) * g, L, axis=1)
        x *= db(-15 - lufs(x)); e = _folger(np.sqrt(np.convolve((x ** 2).mean(0), np.ones(480) / 480, 'same')), math.exp(-1 / (SR * .015)), math.exp(-1 / (SR * .14))); th = db(-16); c = np.where(e > th, (th / np.maximum(e, 1e-9)) ** .35, 1); x *= c   # Leim
        for _ in range(3): x *= db(min(9, s.lu - lufs(x))); x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .4 * np.tanh((np.abs(x) - .6) / .4)), x); x = grenze(x, db(-1.2))
        if not s.schl: x = kante(x, .004, .02)
        if pfad: schreib(pfad, x)
        if not leise: print(f'{s.d:.2f} s {s.bpm} BPM | {" ".join(info)} | {lufs(x):.1f} LUFS Spitze {20 * np.log10(np.abs(x).max()):.1f}')
        return x
def schreib(p, x):
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T, -1, 1) * 32767).astype('<i2').tobytes())
def lies(p):
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).T / 32768.; return a if a.shape[0] == 2 else np.repeat(a, 2, 0)
