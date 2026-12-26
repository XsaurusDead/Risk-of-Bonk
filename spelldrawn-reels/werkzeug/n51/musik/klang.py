# klang.py: eigene Geräusche für Zauber und Schnitt (alles erzeugt). Jede Funktion gibt stereo zurück, Spitze 1
from beat import *
from beat import _saw, _svf
_r = np.random.default_rng(2027)
ns = lambda n: _r.standard_normal(n)
def stn(n): return np.stack([ns(n), ns(n)])
def huel(t, a, d): return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
def raum(x, t60=1.2, nass=.35, damp=5000):
    I = hall(t60, damp, seed=int(t60 * 100)); x = st2(np.asarray(x, float)); y = np.pad(x, ((0, 0), (0, N(t60)))); w = np.stack([fftconvolve(y[c], I[c])[:y.shape[1]] for c in (0, 1)]); return kante(nz(y / np.abs(y).max() + nass * w / (np.abs(w).max() + 1e-9)), .0005, .08)
def wusch(d=.4, lo=350, hi=5200, ri=1, k=1.):
    """Luftzug, wandert von einer Seite zur anderen"""
    t = T(d); u = t / d; e = np.sin(np.pi * u ** .8) ** 2; f = lo * (hi / lo) ** np.sin(np.pi * u ** .9); x = svf(ns(len(t)), f, 1.6, 'bp') + .5 * svf(ns(len(t)), f * .5, 1.2, 'bp'); p = ri * (2 * u - 1) * .8; a = (p + 1) * np.pi / 4; return kante(nz(np.stack([x * np.cos(a), x * np.sin(a)]) * e), .003, .02)
def einschlag(d=1.8, tief=36, knack=1., schmutz=1.):
    t = T(d); s = np.sin(TAU * np.cumsum(tief + 120 * np.exp(-t / .035)) / SR) * np.exp(-t / (d * .2)); kn = np.stack([bp(ns(len(t)), 900, 9000) for _ in '12']) * np.exp(-t / .006); sch = np.stack([lp(ns(len(t)), 2600) for _ in '12']) * np.exp(-t / .16); return kante(nz(sat(s + .45 * schmutz * nz(sch) + .4 * knack * nz(kn), 2.0)), .0005, .15)
def explosion(d=2.6, k=1.):
    t = T(d); L = len(t); s = np.sin(TAU * np.cumsum(30 + 95 * np.exp(-t / .07)) / SR) * np.exp(-t / .5); r = np.stack([svf(ns(L), 120 + 5200 * np.exp(-t / .28), .8) for _ in '12']) * (np.exp(-t / .45) + .25 * np.exp(-t / 1.0)); kr = np.zeros((2, L))
    for _ in range(60): i = int(_r.random() ** 1.6 * (L - 2000)); n = int(_r.integers(80, 900)); kr[_r.integers(0, 2), i:i + n] += bp(ns(n + 400), 500, 6000)[400:] * np.exp(-np.arange(n) / (n / 4)) * _r.random() * np.exp(-i / SR / .8)
    return kante(nz(sat(s * 1.1 + .7 * nz(r) + .35 * nz(kr), 1.8)), .0008, .3)
def feuer(d=1.5, a=.1):
    t = T(d); L = len(t); e = np.minimum(1, t / a) * np.clip((d - t) / (d * .4), 0, 1) ** .7; fl = lp(np.abs(ns(L)), 9) ; fl = fl / fl.mean(); x = np.stack([lp(ns(L), 900) * 1.4 + .35 * bp(ns(L), 900, 5000) for _ in '12']) * (.6 + .5 * fl); kn = np.zeros((2, L))
    for _ in range(int(d * 26)): i = _r.integers(0, max(1, L - 700)); n = int(_r.integers(30, 400)); kn[_r.integers(0, 2), i:i + n] += ns(n) * np.exp(-np.arange(n) / (n / 5)) * _r.random() ** 2
    return kante(nz((nz(x) + .5 * nz(hp(kn, 1200))) * e), .01, .05)
def eis(d=.9, n=26):
    """Eis springt: viele kurze gläserne Töne und ein Knack"""
    L = N(d); x = np.zeros((2, L))
    for _ in range(n): i = int(_r.random() ** 2 * L * .7); f = _r.uniform(2200, 9500); l = N(_r.uniform(.03, .22)); l = min(l, L - i); t = np.arange(l) / SR; p = _r.random(); y = np.sin(TAU * f * t + 1.5 * np.sin(TAU * f * 1.41 * t)) * np.exp(-t / (l / SR / 4)) * _r.uniform(.2, 1); x[0, i:i + l] += y * (1 - p); x[1, i:i + l] += y * p
    t = np.arange(L) / SR; k = np.stack([bp(ns(L), 1800, 12000) for _ in '12']) * np.exp(-t / .018); return kante(nz(x * .6 + nz(k) + .4 * np.sin(TAU * 92 * t) * np.exp(-t / .05)), .0005, .05)
def frost(d=1.2):
    """Frost wächst: knisterndes Anschwellen"""
    L = N(d); t = np.arange(L) / SR; x = np.zeros((2, L))
    for _ in range(int(d * 130)): i = int(_r.random() ** .7 * (L - 1500)); n = int(_r.integers(60, 900)); f = _r.uniform(3000, 11000); x[_r.integers(0, 2), i:i + n] += np.sin(TAU * f * np.arange(n) / SR) * np.exp(-np.arange(n) / (n / 5)) * _r.random() * (.2 + i / L)
    return kante(nz(nz(x) + .25 * nz(np.stack([hp(ns(L), 6000) for _ in '12'])) * (t / d) ** 2), .02, .02)
def donner(d=2.8, nah=1.):
    L = N(d); t = np.arange(L) / SR; r = lp(np.abs(ns(L)), 6); r = r / r.max(); x = np.stack([lp(ns(L), 260) for _ in '12']) * (r + .3) * np.exp(-t / 1.0); kn = np.stack([bp(ns(L), 400, 9500) for _ in '12']) * sum(np.where(t > q, np.exp(-np.maximum(0, t - q) / .03), 0) * g for q, g in ((0, 1), (.035, .7), (.08, .5), (.15, .25))); return kante(nz(sat(nz(x) * 1.0 + nah * .9 * nz(kn), 1.7)), .0004, .4)
def blitz(d=.35):
    L = N(d); t = np.arange(L) / SR; e = np.exp(-t / .07) * (.5 + .5 * np.sign(np.sin(TAU * 61 * t + 3 * np.sin(TAU * 17 * t)))); return kante(nz(np.stack([hp(ns(L), 1500) + 1.2 * saw(110 + 60 * ns(1)[0] * .2, L) for _ in '12']) * (e + .6 * np.exp(-t / .006))), .0003, .03)
def rune_zug(d=.7, f=880, auf=1.):
    """Zeichnen: feiner Schimmer, dessen Ton mit dem Strich steigt"""
    L = N(d); t = np.arange(L) / SR; u = t / d; fr = f * 2 ** (auf * .8 * u); x = np.zeros((2, L)); ph = TAU * np.cumsum(fr) / SR
    for k, g in ((1, .5), (1.5, .35), (2, .3), (3.01, .18), (4.02, .1)): w = np.sin(TAU * (5 + k) * t + k); x[0] += g * np.sin(k * ph) * (1 + .4 * w); x[1] += g * np.sin(k * ph + .5) * (1 - .4 * w)
    s = np.zeros((2, L))
    for _ in range(int(d * 60)): i = _r.integers(0, max(1, L - 2500)); n = 2400; q = fr[i] * _r.choice([2, 3, 4, 6]); s[_r.integers(0, 2), i:i + n] += np.sin(TAU * q * np.arange(n) / SR) * np.exp(-np.arange(n) / 500) * _r.random()
    return kante(nz((.5 * nz(x) + .5 * nz(s) + .12 * nz(np.stack([bp(ns(L), 3000, 9000) for _ in '12']))) * np.sin(np.pi * np.clip(u, 0, 1)) ** .5), .02, .04)
def rune_fest(f=659.3, d=1.0):
    """Rune rastet ein: Glockenakkord mit dumpfem Schlag"""
    t = T(d); x = np.zeros((2, len(t)))
    for i, k in enumerate((1, 1.5, 2, 3)): p = .2 + .2 * i; y = np.sin(TAU * f * k * t + 1.6 * np.exp(-t / .08) * np.sin(TAU * f * k * 2.76 * t)) * np.exp(-t / (.32 / k ** .4)); x[0] += y * (1 - p) / (i + 1) ** .6; x[1] += y * p / (i + 1) ** .6
    return raum(nz(x) * .8 + .8 * np.sin(TAU * np.cumsum(70 + 80 * np.exp(-t / .02)) / SR) * np.exp(-t / .07), 1.0, .25)
def wurf(d=.5, el='feuer'):
    x = wusch(d, 250, 3800 if el != 'eis' else 8000); t = np.arange(x.shape[1]) / SR; y = np.sin(TAU * np.cumsum(180 + 420 * np.exp(-t / .09)) / SR) * np.exp(-t / .12); return kante(nz(x + .6 * y), .001, .03)
def schwert(f=2100, d=1.1):
    t = T(d); x = sum(np.stack([np.sin(TAU * f * q * t + i), np.sin(TAU * f * q * 1.002 * t + i)]) * np.exp(-t / (.35 / (1 + .3 * i))) / (1 + .5 * i) for i, q in enumerate((1, 1.47, 1.96, 2.71, 3.38, 4.12))); z = np.stack([hp(ns(len(t)), 5000) for _ in '12']) * np.exp(-t / .02); return kante(nz(nz(x) * .6 + .7 * nz(z)), .0006, .06)
def grollen(d=2.0, f0=48):
    """tiefes Brüllen"""
    t = T(d); u = t / d; L = len(t); e = np.sin(np.pi * u ** .6) ** .8; f = f0 * (1 + .9 * np.sin(np.pi * u ** .7)) * (1 + .03 * lp(ns(L), 25) / .05 * .3); x = saw(f, L) + saw(f * 1.013, L, .3) + .7 * saw(f * .5, L, .1); x = x * (1 + .8 * lp(np.sign(np.sin(TAU * 29 * t + 2 * np.sin(TAU * 3 * t))), 200)); y = sum(g * svf(x, fr * (1 + .35 * np.sin(np.pi * u)), 3.5, 'bp') for fr, g in ((330, 1), (720, .8), (1500, .4))) + .5 * lp(x, 160); a = .35 * bp(ns(L), 300, 3200) * (1 + np.sin(TAU * 31 * t)); return raum(sat(nz(nz(y) + .4 * nz(a)) * e, 2.8), 1.8, .35, 3500)
def leere(d=4., f=36.7):
    """Schwarzes Loch: Dröhnen, das sich selbst anzieht"""
    t = T(d); L = len(t); u = t / d; x = np.stack([sum(np.sin(TAU * f * k * t * (1 + dt) + 2.4 * np.sin(TAU * f * .5 * k * t)) / k for k in (1, 2, 3, 5)) for dt in (-.003, .003)]); l = np.stack([svf(ns(L), 200 * 14 ** u, 5, 'bp') for _ in '12']); puls = .7 + .3 * np.sin(TAU * np.cumsum(2 + 9 * u ** 2) / SR); return kante(nz(sat(nz(x), 1.8) * puls + .4 * nz(l) * u ** 1.5) * np.minimum(1, t / .3), .05, .03)
def ticken(f=2300, d=.06): t = T(d); return kante(nz(st2(np.sin(TAU * f * t) * np.exp(-t / .006) + .5 * np.sin(TAU * f * .37 * t) * np.exp(-t / .012) + .3 * ns(len(t)) * np.exp(-t / .002))), .0003, .01)
def band_halt(x, d=.7):
    """Band bremst ab: nimmt das Ende von x und zieht es bis zum Stillstand"""
    x = st2(x); n = N(d); u = np.arange(n) / n; pos = np.cumsum(1 - u) ; pos = pos / 1.0; pos = pos[pos < x.shape[1] - 2]; i = pos.astype(int); f = pos - i; return kante(x[:, i] * (1 - f) + x[:, i + 1] * f, .001, .05)
def fluegel(n=1, d=.55):
    x = np.zeros((2, N(d * n + .3)))
    for k in range(n): y = np.stack([svf(ns(N(d)), 160 + 900 * np.sin(np.pi * np.arange(N(d)) / N(d)) ** 3, .8) for _ in '12']) * np.sin(np.pi * np.arange(N(d)) / N(d)) ** 2; x[:, N(k * d):N(k * d) + y.shape[1]] += y
    return kante(nz(x), .01, .05)
def kraehe(f=1050, d=.3): t = T(d); u = t / d; fr = f * (1 + .25 * np.sin(np.pi * u) - .3 * u); L = len(t); x = saw(fr, L) * (1 + .9 * np.sign(np.sin(TAU * 74 * t))); y = svf(x, 1500, 3, 'bp') + .6 * svf(x, 2900, 4, 'bp') + .15 * ns(L); return raum(nz(y) * np.sin(np.pi * u) ** .5, 1.6, .3)
def stein(d=1.2):
    t = T(d); L = len(t); x = np.zeros((2, L))
    for _ in range(16): i = int(_r.random() ** 2 * L * .6); n = min(L - i, N(.16)); q = np.arange(n) / SR; x[_r.integers(0, 2), i:i + n] += (bp(ns(n + 300), 180, 1800)[300:] * np.exp(-q / .03) + np.sin(TAU * _r.uniform(90, 220) * q) * np.exp(-q / .04)) * _r.uniform(.3, 1)
    return kante(nz(nz(x) + .8 * np.sin(TAU * np.cumsum(45 + 70 * np.exp(-t / .03)) / SR) * np.exp(-t / .14)), .0005, .08)
def holz(d=.35, f=180): t = T(d); return kante(nz(st2(np.sin(TAU * f * t * (1 + .1 * np.exp(-t / .01))) * np.exp(-t / .035) + .5 * np.sin(TAU * f * 2.4 * t) * np.exp(-t / .02) + .5 * bp(ns(len(t)), 400, 5000) * np.exp(-t / .008))), .0004, .03)
def tor(d=1.8):
    """schwere Tür: Knarren und Rollen"""
    t = T(d); L = len(t); u = t / d; f = 62 + 34 * np.sin(np.pi * u) + 6 * np.sin(TAU * 3.1 * t); g = np.where((np.cumsum(f) / SR) % 1 < .1, 1., 0.); kn = bp(g * (1 + .4 * ns(L)), 300, 2400); r = lp(ns(L), 170); return raum((nz(kn) * .7 + nz(r)) * np.sin(np.pi * np.clip(u, 0, 1)) ** .6, 1.4, .3, 3000)
def glanz(f=1318.5, n=7, d=1.6, auf=True):
    """aufsteigende Glöckchen"""
    x = np.zeros((2, N(d))); sk = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
    for i in range(n): q = sk[i if auf else n - 1 - i]; t = T(d - i * .055); y = np.sin(TAU * f * 2 ** (q / 12) * t + .8 * np.exp(-t / .05) * np.sin(TAU * f * 2.01 * 2 ** (q / 12) * t)) * np.exp(-t / .28); p = .5 + .4 * math.sin(i * 2); k = N(i * .055); m_ = min(len(y), x.shape[1] - k); x[0, k:k + m_] += y[:m_] * (1 - p); x[1, k:k + m_] += y[:m_] * p
    return raum(x, 1.5, .3)
def herz(): t = T(.5); return kante(nz(st2(np.sin(TAU * np.cumsum(48 + 40 * np.exp(-t / .02)) / SR) * np.exp(-t / .07) + np.where(t > .17, .7 * np.sin(TAU * 52 * (t - .17)) * np.exp(-np.maximum(0, t - .17) / .06), 0))), .003, .05)
def wasser(d=1.2): L = N(d); t = np.arange(L) / SR; u = t / d; x = np.stack([svf(ns(L), 500 + 2600 * np.sin(np.pi * u) * (1 + .3 * np.sin(TAU * 7 * t + p)), 1.1, 'bp') for p in (0, 1.4)]); return kante(nz(x * np.sin(np.pi * u) ** 1.2), .02, .08)
def wind(d=4.): L = N(d); t = np.arange(L) / SR; x = np.stack([svf(ns(L), 420 + 260 * np.sin(TAU * .31 * t + p) + 120 * np.sin(TAU * .83 * t), 2.2, 'bp') for p in (0, 1.2)]); return kante(nz(x), .4, .5)
def regen(d=4.): L = N(d); x = np.stack([bp(ns(L), 900, 9000) * .5 for _ in '12']); k = np.zeros((2, L)); idx = _r.integers(0, L - 300, int(d * 260)); [k[_r.integers(0, 2)].__setitem__(slice(i, i + 160), k[0, i:i + 160] * 0 + ns(160) * np.exp(-np.arange(160) / 22) * _r.random()) for i in idx]; return kante(nz(nz(x) * .35 + nz(hp(k, 1500)) * .6), .3, .3)
def schritt(art='stein'): t = T(.18); return kante(nz(st2(bp(ns(len(t)), 150, 1200 if art == 'stein' else 700) * np.exp(-t / .02) + .7 * np.sin(TAU * 82 * t) * np.exp(-t / .025) + .25 * hp(ns(len(t)), 3000) * np.exp(-t / .006))), .001, .03)
def klick(f=1700): t = T(.05); return kante(nz(st2(np.sin(TAU * f * t) * np.exp(-t / .004) + .4 * hp(ns(len(t)), 4000) * np.exp(-t / .002))), .0003, .01)
