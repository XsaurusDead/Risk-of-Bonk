"""Grab: Särge, Mumien, Kanopen, Schrein, Totenbuch, Schriftrollen, Opfertisch, Weihrauch, Sonnenbarke, Uschebti, Seelenwaage.
Hier stehen auch die gemeinsamen Teile des Pakets: Mumienleib, Goldsarg, Tierköpfe, Schriftbogen, Papyrusrolle, Edelholz."""
from wueste import *
from scipy.interpolate import PchipInterpolator
G = 'Grabkammer'
HOLZ, HOLZ2, PAPYR, BINDE = '#c98a54', '#a8653a', '#ffeec4', ['#f4e6c8', '#e6d2ac', '#fbf0d8', '#dcc498']
LIEG = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)      # Kopf nach +x, Gesicht nach oben
fein_ = lambda: S.art in ('voll', 'pc')
_rohr = rohr
def rohr(pfad, *a, geschlossen=False, **k):
    """Wie teile.rohr; geschlossene Ringe bekommen den ersten Punkt noch einmal ans Ende, sonst bleibt eine Lücke."""
    P = np.asarray(pfad, float); return _rohr(np.vstack([P, P[:1]]) if geschlossen and not np.allclose(P[0], P[-1]) else P, *a, geschlossen=geschlossen, **k)


def brett(x0, x1, y0, y1, z0, z1, c=HOLZ, f=0.008, stoff='eiche', g=0.0, seed=1, **k):
    """Brett von Ecke zu Ecke, Maserung längs."""
    return quader(x1 - x0, y1 - y0, z1 - z0, stoff, f if S.art == 'voll' else f * (S.art == 'pc'), None, c, g=g, tl=0.12, bs=1, **k).t((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
def knauf(p, r=0.012, c=GOLD): return kugel(r, seg(10, 5, 4), 'metall', c, 1.0).t(*p)
def ringe(pts, d=0.01, c=GOLD): return rohr(pts, d, seg(8, 5, 3), *lack(c)[:1], c, lack(c)[1], geschlossen=True)
def fuss(sx, sz, h, seed=1, c=NACHTS, gold=True):
    """Getreppte Steinplatte mit Goldkante."""
    m = block(sx, h * 0.62, sz, seed, c, 0.018, 4, ohne='-y', g=0.1).t(0, h * 0.31, 0) + block(sx * 0.94, h * 0.40, sz * (1 - 0.06 * sx / sz), seed + 1, c, 0.012, 2, ohne='-y', g=0.1).t(0, h * 0.80, 0)
    return m + (block(sx * 0.965, h * 0.12, sz * (1 - 0.035 * sx / sz), seed + 2, GOLD, 0.006, 0, 'metall', ohne='-y', g=1.0, rau=0).t(0, h * 0.64, 0) if gold and fein_() else M())


def sockel8(h, r0, r1, seed=1, c=NACHTS, n=8, zeichen_=True):
    """Achteckiger Sockel: getreppter Fuß, goldene Bänder und Kanten, umlaufender Fries auf den Flächen, Zeichen darüber; Oberkante h."""
    dr = 180 / n; m = staender(h, r0, r1, seed, c, n, False)
    if fern(): return m
    k = n / max(S.q, 1e-6); rf = lambda q: np.interp(q, [.16, .80], [r0 * .88, r1 * .74])
    for y, q, b in ((.107, r0 * 1.02, .026), (.80, r1 * .75, .028), (.96, r1, .022)): m = m + dreh([(q, h * (y - b)), (q + .014, h * (y - b * .6)), (q + .014, h * (y + b * .6)), (q, h * (y + b))] if S.art != 'q' else [(q + .012, h * (y - b)), (q + .012, h * (y + b))], k, 'metall', GOLD, 1.0, hart=20, laengs=False).r(0, dr, 0)
    hf = min(.20, rf(.42) * .62 / h); y0, y1 = .40 - hf / 2, .40 + hf / 2; m = m + friesring(rf(y0) + .007, h * .40, h * hf, 'gold', n, rf(y1) + .007).r(0, dr, 0)
    if fein_():
        for i in range(n): w = np.radians(dr + i * 360 / n); m = m + rohr([(np.sin(w) * rf(q) * 1.004, h * q, np.cos(w) * rf(q) * 1.004) for q in (.16, .795)], .0085 * max(1, r0 / .3), seg(8, 4, 3), 'metall', GOLD, 1.0, zu=False)
        ap = np.cos(np.pi / n); gr = min(h * .20, rf(.62) * .55); nei = np.degrees(np.arctan2((rf(.16) - rf(.80)) * ap, .64 * h))
        if zeichen_: m = m + sum((zeichen(['ankh', 'auge', 'djed', 'falke', 'sonne', 'kobra', 'skarab', 'was'][(i + seed) % 8], gr * (.8 if (i + seed) % 8 in (1, 3, 6) else 1), .010, [GOLD, TUERKIS][i % 2], *(('metall', 1.0) if i % 2 == 0 else ('email', .3))).r(-nei, 0, 0).t(0, h * (.42 + hf / 2) + .01 * h, rf(.42 + hf / 2) * ap + .001).r(0, i * 360 / n, 0) for i in range(n)), M())
    return m
def pharao_(h=1.0, **k):
    """Pharaonenkopf mit geschlossenem Scheitel."""
    c, c2 = k.get('tuch') or (GOLD, LAPIS); st, gg = lack(c); m = pharao_offen(h, **k)
    if k.get('kragen', True) and nah(): hc = k.get('haut', GOLD); m = m + dreh([(.17, -.01), (.142, .06), (.130, .16), (.128, .32)], seg(24, 9, 5), *lack(hc)[:1], hc, lack(hc)[1], laengs=False).t(0, 0, .02).s_(h)
    if fein_(): return m + dreh([(.108, .918), (.075, .938), (0, .946)], seg(20, 8, 5), st, c, gg, laengs=False).t(0, 0, .02).s_(h)
    return m + dreh([(.30, .14), (.29, .48), (.24, .78), (0, .93)], 7 / max(S.q, 1e-6), 'email', c2, .3, laengs=False).s_(1.12, 1, .80).t(0, 0, -.05).s_(h)   # Quest und Ferne: das Tuch als geschlossene Form


_gefaess = gefaess
def gefaess(prof, c=KARNEOL, n=28, baender=(), stoff='email', g=0.35, henkel=None, rille=0.0, ecken=()):
    """Wie wueste.gefaess, aber innen geschlossen (kein Durchblick), und Schriftbänder folgen in Teilringen der Wölbung, Ecke auf Ecke mit dem Gefäß."""
    x, y = prof[-1][:2]; P = list(prof) + ([(0, y - min(.3 * x, .02))] if x > 1e-6 else []); m = _gefaess(P, c, n, [b for b in baender if b[2] not in STREIFEN], stoff, g, henkel, rille, ecken)
    if fern(): return m
    Q = np.asarray(prof, float)[:, :2]; i = int(np.argmax(Q[:, 1])) + 1; fe = spline(Q[:i], 6); R = lambda y: float(np.interp(y, fe[:, 1], fe[:, 0])); k = je(voll=4, pc=2, q=2); nr = je(voll=n, pc=max(8, n // 3), q=6); auf = .003 + .012 * R(np.mean([b[0] for b in baender] or [0])) * (S.art != 'voll')
    for yb, h, f in [b for b in baender if b[2] in STREIFEN]:
        for q in range(k): o, u = yb + h / 2 - h * q / k, yb + h / 2 - h * (q + 1) / k; m = m + friesring(R(u) + auf, (o + u) / 2, h / k, f, nr, R(o) + auf, v0=q / k, v1=(q + 1) / k, wdh=max(1, round(TAU * R(yb) * STREIFEN[f][3] / h / STREIFEN[f][2] * 4)) / 4).r(0, 90, 0)
    return m


# ------------------------------------------------------------------ Mumienleib
_T = [0, .02, .07, .13, .30, .50, .62, .80, .90, 1.0]
_A, _B = PchipInterpolator(_T, [.03, .11, .125, .115, .125, .17, .165, .225, .185, .085]), PchipInterpolator(_T, [.04, .15, .165, .115, .105, .125, .125, .155, .135, .075])
def mumienleib(L=1.62, seed=1, d=1.0, maske=0.56, amulett=True):
    """Gewickelter Leib, liegt auf y = 0 längs x (Füße bei x = 0, Hals bei x = L), jede Binde einzeln. maske = Höhe der Goldmaske."""
    g = rng(seed)
    def ob(t, th, h): t, th, h = np.broadcast_arrays(np.asarray(t, float), th, h); a, b = _A(np.clip(t, 0, 1)) * d, _B(np.clip(t, 0, 1)) * d; return np.stack([t * L, b + (b + h) * np.sin(th), (a + h) * np.cos(th)], -1)
    aus = lambda p: np.c_[0 * p[:, 0], p[:, 1] - 0.11, p[:, 2]]; w = np.linspace(0, TAU, int(je(voll=41, pc=13, q=8, pcf=6, qf=5))); out = M()
    if S.art in ('voll', 'pc'):
        t = np.linspace(0, 1, je(voll=28, pc=10)); out = _netz_(ob(t[:, None], w[None], 0 * w[None]), 'samt', BINDE[3], 0, aus=aus)
        n = je(voll=46, pc=20); v, hh = (np.array([0, .06, .55, .95, 1.0]), np.array([.001, .0095, .0085, .006, .001])) if S.art == 'voll' else (np.array([0, 1.0]), np.array([.012, .004]))
        for i in range(n):
            t0 = .03 + .95 * (i + .5) / n; kip = .016 * np.sin(i * .55 + seed) + g.uniform(-1, 1) * .004; ph = .13 * i + seed; br = (1.95 if S.art == 'voll' else 1.5) / n; T = t0 + kip * np.sin(w[:, None] + ph) + (v[None] - .5) * br
            out = out + _netz_(ob(T, w[:, None], hh[None] * (1 + .25 * np.sin(2 * w[:, None] + ph)) + g.uniform(0, .0025)), 'samt', BINDE[int(g.integers(4))], 0, aus=aus)
    else:
        n = je(q=9, pcf=5, qf=3)
        for i in range(n): T = np.array([i, i + 1]) / n; out = out + _netz_(ob(T[None], w[:, None], np.array([.018, 0])[None]), 'samt', BINDE[i % 3], 0, aus=aus)
    y = lambda t: float(2 * _B(t) * d)
    if nah():   # gekreuzte Arme unter den Binden, Goldbänder, Skarabäus auf der Brust
        for s in (-1, 1): out = out + rohr([(L * .86, y(.86) * .72, s * .19 * d), (L * .73, y(.73) * .82, s * .175 * d), (L * .74, y(.74) + .015, s * .06 * d), (L * .81, y(.81) + .012, -s * .075 * d)], lambda t: .050 * d - .012 * t, seg(12, 6, 4), 'samt', BINDE[0])
        for t0, c in ((.17, LAPIS), (.40, GOLD), (.60, TUERKIS)): T = t0 + np.array([-.014, -.010, .010, .014] if S.art == 'voll' else [-.012, .012]); st, gg = lack(c); out = out + _netz_(ob(T[None], w[:, None], (np.array([0, .024, .024, 0]) if S.art == 'voll' else np.array([.024, .024]))[None]), st, c, gg, aus=aus)
        if amulett: out = out + skarabaeus(.17, LAPIS, GOLD, S.art == 'voll').mat(LIEG).t(L * .655, y(.655) + .012, 0)
        if S.art == 'voll': out = out + sum((zeichen(q, .11, .006, GOLD).r(-90, 0, 0).r(0, -90, 0).t(L * tt, y(tt) + .016, 0) for tt, q in ((.215, 'djed'), (.30, 'ankh'), (.47, 'auge'))), M())
    if maske: out = out + pharao_(maske, tri=(9000, 520, 130, 50, 30), kragen=nah()).mat(LIEG).t(L * .965, .150 * d, 0)
    return out
from wueste import _netz as _netz_


# ------------------------------------------------------------------ Goldsarg in Menschengestalt
def sarg(H=2.2, seed=1, tri=(16000, 1300, 330, 70, 45)):
    """Menschenförmiger Goldsarg, steht auf y = 0, schaut nach +z, Höhe H. Ergibt (Körper, leuchtende Augen, Augenmitte)."""
    k = H / 2.2; HK = 1.52; W = PchipInterpolator([0, .04, .10, .30, .60, .82, .93, 1], [.25, .29, .285, .285, .36, .415, .39, .26]); D_ = PchipInterpolator([0, .035, .075, .13, .35, .62, .85, 1], [.31, .355, .345, .20, .185, .235, .27, .20]); ZB = -.16
    def ob(t, th, h=0.0): c, s = np.cos(th), np.sin(th); return np.stack([np.sign(c) * np.abs(c) ** .82 * (W(t) + h), t * HK + 0 * th, ZB + (D_(t) - ZB) * np.abs(s) ** .80 + h * np.abs(s)], -1)
    aus = lambda p: np.c_[p[:, 0], 0 * p[:, 0], p[:, 2] + .16]; out = M(); n = je(voll=24, pc=12, q=6, pcf=4, qf=3); w = np.linspace(0, np.pi, int(je(voll=41, pc=13, q=7, pcf=6, qf=5))); v = np.linspace(0, 1, 4 if S.art == 'voll' else 2); bu = np.sin(np.pi * v) ** .6 * .007 * (S.art == 'voll')
    muster_ = [GOLD, LAPIS, GOLD, TUERKIS]
    for i in range(n): T = (i + v) / n; c = GOLD if i in (0, 1) or T[0] > .60 else muster_[i % 4]; st, gg = lack(c); out = out + _netz_(ob(T[None], w[:, None], bu[None]), st, c, gg, aus=aus)
    out = out + feld4((.26, 0, ZB), (-.26, 0, ZB), (-.36, HK, ZB), (.36, HK, ZB), 'metall', GOLD2, .3, 1, 1.0) if nah() else out
    if S.art == 'voll':   # Federkleid: überlappende Schuppen auf dem Unterleib
        for r_ in range(15):
            t = .135 + r_ * .031; m_ = 13
            for j in range(m_ + r_ % 2):
                th = np.pi * (j + (.5 if r_ % 2 == 0 else 0)) / m_
                if not .10 < th < np.pi - .10 or abs(th - np.pi / 2) < .17: continue
                p = ob(np.array(t), np.array(th), .006); dt = ob(np.array(t), np.array(th + .02)) - ob(np.array(t), np.array(th - .02)); yaw = np.degrees(np.arctan2(dt[2], -dt[0])); c = [LAPIS, TUERKIS, GOLD, KARNEOL][(r_ + j) % 4]; b = .040; st, gg = lack(c)
                out = out + platte(np.array([(-b, .035), (-b, -.012), (-b * .6, -.038), (0, -.050), (b * .6, -.038), (b, -.012), (b, .035)]) * .92, .010, .004, st, c, gg, unten=False).r(4, 0, 0).r(0, yaw, 0).t(*p)
    if fein_():   # Schriftband in der Mitte, Flügel, Arme mit Krummstab und Geißel
        T = np.linspace(.10, .60, je(voll=24, pc=6)); x = np.array([-.068, 0, .068]); z = lambda t: float(ob(np.array(t), np.array(np.pi / 2), .012)[2]); out = out + _netz_(np.array([[(a, t * HK, z(t) - abs(a) * .10) for a in x] for t in T]), 'metall', '#ffd880', 1.0)
        out = out + sum((rohr([(s * .070, t * HK, z(t) - .004) for t in T], .008, seg(6, 4, 3), 'email', LAPIS, .3, zu=False) for s in (-1, 1)), M())
        for i, q in enumerate(('ankh', 'falke', 'sonne', 'schilf2', 'auge', 'djed', 'krug')): t = .13 + .064 * i; out = out + zeichen(q, .080 if q not in ('auge', 'falke') else .066, .008, LAPIS if i % 2 == 0 else KARNEOL, 'email', .3).r(-2, 0, 0).t(0, t * HK, z(t + .025) + .002)
        for s in (-1, 1): f = fluegel(.36, .30, .026, 3, 8, (LAPIS, TUERKIS, KARNEOL), 14, 46); f = f.biege(lambda P: np.c_[P[:, 0], P[:, 1], P[:, 2] - .55 * np.abs(P[:, 0]) ** 2]); out = out + (f if s > 0 else f.sx()).t(s * .055, .665 * HK, z(.665) - .004)
        out = out + skarabaeus(.13, LAPIS, GOLD, S.art == 'voll').t(0, .665 * HK, z(.665) + .012)
        for s in (-1, 1):
            o = .040 if s > 0 else 0; out = out + rohr(spline([(s * .37, .90 * HK, .02), (s * .36, .795 * HK, .13), (s * .20, .765 * HK, z(.77) + .01 + o), (-s * .02, .800 * HK, z(.80) + .030 + o), (-s * .115, .835 * HK, z(.83) + .030 + o)], je(voll=5, pc=2)), lambda t: .056 - .016 * t, seg(14, 6, 4), 'metall', GOLD, 1.0) + kugel(.046, seg(12, 6, 4), 'metall', GOLD, 1.0).t(-s * .125, .845 * HK, z(.83) + .035 + o); out = out + sum((dreh([(.053, -.012), (.060, 0), (.053, .012)], seg(14, 7, 5), 'email', q, .3).r(0, 0, 90).r(0, s * 10, s * -8).t(s * (.21 + .035 * j), (.767 - .001 * j) * HK, z(.77) + .008 + o) for j, q in enumerate((LAPIS, TUERKIS))), M()) if S.art == 'voll' else out
        zo = z(.84) + .075; kr = spline([(.13, 1.10, zo), (.125, 1.42, zo - .01), (.135, 1.52, zo), (.19, 1.555, zo), (.225, 1.51, zo), (.20, 1.465, zo)], je(voll=6, pc=2)); out = out + rohr(kr, .014, seg(9, 5, 3), 'metall', GOLD, 1.0) + sum((dreh([(.0145, 0), (.019, .008), (.019, .022), (.0145, .03)], seg(9, 5, 3), 'email', LAPIS, .3).t(.13 - .005 * q, 1.12 + .05 * q, zo - .0005 * q) for q in range(6 if S.art == 'voll' else 3)), M())
        out = out + rohr([(-.13, 1.10, zo), (-.125, 1.50, zo)], .014, seg(9, 5, 3), 'metall', GOLD, 1.0) + sum((rohr(spline([(-.125, 1.50, zo), (-.17 - .02 * q, 1.47, zo + .01), (-.20 - .03 * q, 1.30, zo - .01)], 3), .009, seg(6, 4, 3), 'email', [LAPIS, TUERKIS, KARNEOL][q], .3) for q in range(3)), M())
        out = out + halskragen(.15, .425, .27).t(0, 1.63, .045)
    q = np.linspace(0, 1, je(voll=7, pc=4, q=2, pcf=2, qf=2)); ww = np.linspace(0, TAU, len(w) * 2 - 1); out = out + _netz_(np.stack([np.stack([np.cos(ww) * (.27 - .13 * t ** .6), 0 * ww + HK - .02 + .20 * t, .02 + np.sin(ww) * (.19 - .06 * t ** .6)], -1) for t in q]), 'metall', GOLD, 1.0, aus=lambda p: np.c_[p[:, 0], 0 * p[:, 0] + .1, p[:, 2]])
    kp = .82; yk = 2.2 - .925 * kp; out = out + pharao_(kp, tri=tri, kragen=False).t(0, yk, .02); am = A(0, yk + .622 * kp, .02 + .292 * kp); au = sum((kugel(.026, seg(12, 7, 5), 'weiss', '#9cfff0').s_(1.25, .62, .45).t(s * .085 * kp, 0, 0) for s in (-1, 1)), M()).stoff('aqua').t(*am)
    return out.s_(k), au.s_(k), am * k


# ------------------------------------------------------------------ Tierköpfe (Hals bei y = 0, Höhe rund 1, schauen nach +z)
def tierkopf(art='schakal', c=None, tuch=LAPIS, tri=(7000, 320, 90, 36, 24), vox=0.026, streif=True):
    g = gruppe(0.06); B = {'schakal': '#33365c', 'falke': '#a06a3c', 'pavian': '#7a86a8', 'loewe': GOLD, 'katze': '#2c2f52'}[art] if c is None else c
    if art == 'schakal':
        g.ei('k', (0, .46, .0), (.205, .20, .23), B); g.kette('k', [(0, .43, .14, .13), (0, .375, .40, .075), (0, .365, .50, .058)], B, k=.05); g.ei('k', (0, .385, .555), (.036, .028, .026), GOLD, k=.012)
        for s in (-1, 1): g.kette('k', [(s * .115, .60, -.03, .075), (s * .145, .80, -.04, .055), (s * .160, 1.0, -.035, .014)], B, k=.03, sy=.55); g.ei('k', (s * .105, .50, .185), (.045, .026, .03), GOLD, k=.012); g.kette('k', [(s * .10, .555, .17, .022), (s * .17, .53, .09, .018)], B, k=.02)
    elif art == 'falke':
        g.ei('k', (0, .54, .0), (.235, .245, .25), B); g.kette('k', [(0, .52, .20, .085), (0, .465, .335, .058), (0, .375, .365, .018)], GOLD2, k=.022)
        for s in (-1, 1): g.ei('k', (s * .165, .565, .155), (.050, .055, .045), GOLD, k=.014); g.ei('k', (s * .183, .565, .185), (.026, .032, .026), NACHTS, k=.006); g.kette('k', [(s * .19, .50, .13, .024), (s * .20, .38, .10, .014)], NACHTS, k=.012)
    elif art == 'pavian':
        g.ei('k', (0, .42, -.05), (.30, .30, .26), B); g.ei('k', (0, .60, .04), (.21, .19, .20), B); g.kette('k', [(0, .53, .14, .13), (0, .48, .36, .098)], '#c88a80', k=.05); g.kette('k', [(-.12, .655, .20, .035), (.12, .655, .20, .035)], B, k=.03)
        for s in (-1, 1): g.ei('k', (s * .075, .605, .225), (.033, .026, .024), GOLD, k=.012); g.ei('k', (s * .035, .505, .45), (.016, .014, .016), NACHTS, k=.01); g.ei('k', (s * .20, .60, .02), (.03, .06, .05), '#c88a80', k=.02)
    elif art == 'loewe':
        [g.kette('k', [(np.cos(w) * .20, .47 + np.sin(w) * .20, -.02, .10), (np.cos(w) * .31, .47 + np.sin(w) * .33, -.05, .075), (np.cos(w) * .36, .44 + np.sin(w) * .41, -.10, .028)], GOLD2, k=.028) for w in np.radians(np.arange(-60, 241, 25))]; g.kette('k', [(0, .45, -.10, .27), (0, .30, -.30, .22)], GOLD2, k=.05); g.ei('k', (0, .50, .06), (.235, .235, .22), B); g.ei('k', (0, .42, .24), (.13, .095, .13), B, k=.05); g.ei('k', (0, .48, .355), (.052, .032, .03), NACHTS, k=.014); g.kette('k', [(0, .56, .24, .045), (0, .49, .34, .036)], B, k=.03); g.kette('k', [(0, .36, .16, .11), (0, .20, .10, .13)], B, k=.06)
        for s in (-1, 1): g.ei('k', (s * .20, .73, .0), (.075, .085, .045), B, k=.03); g.ei('k', (s * .105, .555, .225), (.040, .026, .028), NACHTS, k=.012); g.ei('k', (s * .06, .405, .335), (.055, .042, .04), B, k=.03)
    if art != 'loewe':
        g.kette('k', [(0, -.02, -.02, .20), (0, .34, -.03, .20)], B, k=.06)
        if tuch:
            for s in (-1, 1): g.kette('k', [(s * .17, .52, -.08, .10), (s * .205, .30, .05, .095), (s * .185, .02, .13, .085)], tuch, k=.03)
            g.ei('k', (0, .42, -.13), (.25, .30, .17), tuch, k=.04)
    email = (tuch, B) if tuch else (B,); rille = (lambda P: .010 * np.sign(np.sin(P[:, 1] * 62)) * (P[:, 1] < .46) * (np.abs(P[:, 0]) > .10)) if S.art == 'voll' and tuch and streif else None
    m = bildwerk(g, (-.46, -.06, -.40), (.46, 1.08, .66), vox, tri, patina=0, skal=.5, email=email)
    return m


# ------------------------------------------------------------------ Papyrus
def rolle(l=.42, r=.045, seed=1, c=PAPYR, band=KARNEOL, stab=False):
    """Papyrusrolle längs z (Mitte im Ursprung): Windungen am Ende sichtbar, Schnur mit Lehmsiegel."""
    n = je(voll=24, pc=7, q=6, pcf=4, qf=4); m = M(); w = 2 * np.pi * 2.6
    if S.art == 'voll':
        t = np.linspace(0, 1, 40); a = t * w; R = r * (.45 + .55 * t); Q = np.stack([np.cos(a) * R, np.sin(a) * R], 1); PP = np.stack([np.c_[Q, np.full(40, z)] for z in np.r_[-l / 2, l / 2 - .012, l / 2]], 1); m = _netz_(PP, 'papier', c, 0, np.repeat((.62 + .42 * t ** 2)[:, None], 3, 1), aus=lambda p: np.c_[p[:, :2], 0 * p[:, 2]]); m = m + M(m.P, -m.N, m.U, m.C * .75, m.G, m.F[:, ::-1])
    else: m = dreh([(r * .55, -l / 2 + .012), (r, -l / 2), (r, l / 2), (r * .55, l / 2 - .012)] if S.art == 'pc' else [(0, -l / 2), (r, -l / 2), (r, l / 2), (0, l / 2)], n / max(S.q, 1e-6), 'papier', c, laengs=False).r(90, 0, 0)
    if nah(): m = m + sum((dreh([(r + .001, z - .011), (r + .006, z), (r + .001, z + .011)] if S.art == 'voll' else [(r + .004, z - .012), (r + .004, z + .012)], n / max(S.q, 1e-6), *lack(band)[:1], band, lack(band)[1], laengs=False) for z in ((-l * .16, l * .16) if S.art == 'voll' else (l * .16,))), M()).r(90, 0, 0)
    if S.art == 'voll': m = m + dreh([(0, .009), (.010, .007), (.013, 0)], 12, 'stein', '#b85a3a').t(0, r, l * .16)
    if stab: m = m + rohr([(0, 0, -l / 2 - .05), (0, 0, l / 2 + .05)], r * .30, seg(10, 5, 4), 'eiche', HOLZ2) + sum((kugel(r * .52, seg(14, 6, 5), 'metall', GOLD, 1.0).t(0, 0, s * (l / 2 + .055)) for s in (-1, 1)), M())
    return m
def schriftbogen(w, h, seed=1, zeilen=6, vign=True, c=PAPYR, woelb=0.0, rand=True, nx=None, spalten=False):
    """Beschriebener Papyrus (xy, Mitte im Ursprung, +z): Tuschezeichen, farbige Zierleisten, Vignette. woelb: Seitenwölbung wie im Buch."""
    zz = lambda x: woelb * np.sin(np.clip(x / w + .5, 0, 1) * np.pi) ** .8; nx = nx or (je(voll=14, pc=5, q=2) if woelb else je(voll=4, pc=1, q=1)); x = np.linspace(-w / 2, w / 2, nx + 1); y = np.linspace(-h / 2, h / 2, je(voll=6, pc=2, q=1) + 1); r = rng(seed); f = (.004 if S.art == 'voll' else 0)
    m = _netz_(np.array([[(a + f * np.sin(b * 60) * (abs(a) > w * .49), b, zz(a)) for b in y] for a in x]), 'papier', c, 0); T = M(); e = je(voll=.0012, pc=.002, q=.004)
    if rand and nah(): T = T + sum((lochplatte(recht2d(w * .92, h * .022), [], e, *lack(q)[:1], q, g=.2).t(0, s * h * .455, 0) for s, q in ((-1, LAPIS), (1, KARNEOL))), M())
    if fein_():
        y0 = h * .42; hz_ = h * .84 / zeilen; namen = [k for k in Z.REIHE]
        for i in range(zeilen):
            if vign and i < 2: continue
            n = int(w * .86 / (hz_ * .86)); n = max(1, n if S.art == 'voll' else min(n, max(3, n // 2)))
            for j in range(n):
                q = namen[int(r.integers(len(namen)))]; b = Z.BREIT[q]; gr = min(hz_ * .76, w * .80 / n / (b[1] - b[0])); xx = -w * .43 + (j + .5) * w * .86 / n; T = T + sum((lochplatte(p, [] if l is None else [l], e, 'weiss', '#6a2418' if i % 3 == 0 and j == 0 else '#2a2230') for p, l in umrisse(q, gr, .012 if S.art == 'voll' else .035)), M()).t(xx, y0 - (i + 1) * hz_ + hz_ * .12, 0)
        if vign: hv = hz_ * 1.8; T = T + sum((figur(k, hv * .82, .003, None, False, gabe=None).t(xx, y0 - 2 * hz_ + hv * .06, 0) for k, xx in ((('schakal', -w * .26), ('mensch', w * .02), ('falke', w * .28)) if S.art == 'voll' else (('schakal', -w * .22), ('falke', w * .22)))), M()).s_(1, 1, .4)
    elif S.art == 'q': T = T + sum((lochplatte(recht2d(w * .78, h * .035), [], e, 'weiss', '#4a3630').t(0, h * (.26 - .16 * i), 0) for i in range(4)), M())
    if len(T.P) and woelb: T = T.kopie(); T.P[:, 2] += zz(T.P[:, 0])
    return m + T


# ------------------------------------------------------------------ Särge
@modell('Sarkophag', 'Steinsarkophag', G, 'SG_Sarkophag', stufen=2, ao=0.35, note='Eingemeißelte Zeichen, Goldbänder und Flügelsonne auf dem Deckel; im Spalt pulsiert ein Fluch')
def sarkophag(a):
    a += fuss(2.89, 1.52, 0.17, 700); a += block(2.56, 0.68, 1.22, 703, HELLS, 0.02, 5, ohne='-y +y').t(0, 0.50, 0)
    for s in (-1, 1):
        r_ = 0 if s > 0 else 180
        a += (inschrift(2.20, 0.30, 710 + s, None, HELLS, LAPIS, 0.018).t(0, 0.60, 0.628) + (fries(2.20, 0.13, 'gold').t(0, 0.315, 0.616) if nah() else M()) + (sum((zier(2.24, 0.028, 0.035, GOLD).t(0, y, 0.622) for y in (0.43, 0.77, 0.235)), M()) if nah() else M())).r(0, r_, 0)
        q = inschrift(0.86, 0.30, 716 + s, None, HELLS, KARNEOL, 0.018).t(0, 0.60, 1.288) + (fries(0.86, 0.13, 'gold').t(0, 0.315, 1.286) if nah() else M()); a += q.r(0, s * 90, 0)
        for z in (-1, 1): a += rohr([(s * 1.235, 0.17, z * 0.565), (s * 1.235, 0.84, z * 0.565)], 0.062, seg(16, 7, 4), 'stein', OCKER, zu=False) if nah() else M(); a += sum((dreh([(0.062, y), (0.071, y + 0.012), (0.071, y + 0.03), (0.062, y + 0.042)], seg(16, 7, 5), *lack(c)[:1], c, lack(c)[1], laengs=False).t(s * 1.235, 0, z * 0.565) for y, c in ((0.20, GOLD), (0.245, LAPIS), (0.74, LAPIS), (0.785, GOLD))), M()) if fein_() else M()
    a += kranz(2.62, 1.26, 0.13, 0.055, deckel=False, blatt=0.07, rundstab=False).t(0, 0.84, 0)
    if nah(): a.teil(block(2.70, 0.035, 1.34, 1, '#7ffff0', 0, 0, 'weiss', ohne='-y +y', rau=0, streu=0).stoff('aqua').t(0, 0.985, 0), (0, 0.985, 0), pulst(0.012, 3, 6))
    D = block(2.84, 0.10, 1.48, 720, LAPIS, 0.02, 0, 'email', g=0.35, lf=True, fein=.6).t(0, 1.052, 0); n = je(voll=26, pc=8, q=4, pcf=3, qf=2); w = np.linspace(-1, 1, n + 1); prof = np.c_[w * 0.66, 1.10 + 0.105 * (1 - np.abs(w) ** 2.6)]; x = np.linspace(-1.34, 1.34, je(voll=20, pc=4, q=2)); D = D + _netz_(np.array([[(q, y, z) for z, y in prof] for q in x]), 'email', LAPIS, 0.35, aus=(0, 1, 0)) + sum((lochplatte(np.vstack([prof[:, :] * [1, 1]]), [], 0, 'email', LAPIS, g=0.35).r(0, s * 90, 0).t(s * 1.34, 0, 0) for s in (-1, 1)), M())
    yz = lambda z: 1.10 + 0.105 * (1 - np.abs(z / 0.66) ** 2.6)
    for x0 in (-1.02, 0, 1.02):   # Goldbänder mit Steinen
        q = np.array([[(x0 + dx, y + h, z * 1.004) for z, y in prof] for dx, h in ((-0.10, 0), (-0.085, 0.020), (0.085, 0.020), (0.10, 0))]) if S.art != 'q' else np.array([[(x0 + dx, y + 0.02, z * 1.01) for z, y in prof] for dx in (-0.10, 0.10)]); D = D + _netz_(q, 'metall', GOLD, 1.0, aus=(0, 1, 0)) + sum((block(0.20, 0.13, 0.022, 3, GOLD, 0.006, 0, 'metall', g=1.0, rau=0).t(x0, 1.05, s * 0.748) for s in (-1, 1)), M())
        if fein_(): D = D + sum((edelstein(0.038, c).r(-90 + 24 * z, 0, 0).t(x0, float(yz(z)) + 0.016, z) for z, c in ((-0.42, TUERKIS), (0, KARNEOL), (0.42, TUERKIS))), M()) + sum((edelstein(0.032, KARNEOL).r(0, 0 if s > 0 else 180, 0).t(x0, 1.05, s * 0.758) for s in (-1, 1)), M())
    if nah():
        for s in (-1, 1):   # geflügelte Skarabäen auf den Deckelfeldern
            f = fluegel(0.52, 0.42, 0.024, 3, 10, (TUERKIS, GOLD, KARNEOL), 10, 50); q = skarabaeus(0.36, TUERKIS, GOLD, S.art == 'voll') + (f.t(0.06, 0.02, 0) + f.sx().t(-0.06, 0.02, 0) if fein_() else M()); q = q.r(-90, 0, 0).r(0, 90, 0).kopie(); q.P[:, 1] += yz(np.clip(q.P[:, 2], -0.6, 0.6)) + 0.004; D = D + q.t(s * 0.51, 0, 0)
        D = D + sum((fries(2.6, 0.075, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, 1.052, s * 0.744) for s in (-1, 1)), M())
    a += D


@modell('Goldsarg', 'Goldener Sarg', G, 'SG_Goldsarg', stufen=2, ao=0.3, note='Pharao mit Krummstab und Geißel, Federkleid aus Email; die Augen glimmen')
def goldsarg(a):
    a += fuss(0.868, 0.648, 0.12, 730); k, au, m = sarg(2.20); a += k.t(0, 0.12, 0); a.teil(au.t(0, 0.12, 0), m + [0, 0.12, 0], pulst(0.10, 2))


@modell('SarkophagOffen', 'Offener Sarkophag', G, 'SG_SarkophagOffen', stufen=2, ao=0.4, note='Mumie mit Goldmaske im offenen Kasten, daneben lehnt der Innensarg; Grabstaub steigt auf')
def sarkophag_offen(a):
    a += fuss(2.73, 1.52, 0.17, 740); w, d, h0, h1 = 2.56, 1.24, 0.17, 0.96; t = 0.15
    for s in (-1, 1): a += block(w, h1 - h0, t, 742 + s, HELLS, 0.022, 5, ohne='-y', fein=.8).t(0, (h0 + h1) / 2, s * (d - t) / 2) + block(t, h1 - h0, d - 2 * t + 0.01, 745 + s, HELLS, 0.022, 3, ohne='-y', fein=.8).t(s * (w - t) / 2, (h0 + h1) / 2 - 0.004, 0)
    a += feld4((-w / 2 + t, 0.42, d / 2 - t), (w / 2 - t, 0.42, d / 2 - t), (w / 2 - t, 0.42, -d / 2 + t), (-w / 2 + t, 0.42, -d / 2 + t), 'samt', '#a04038', je(voll=0.3, pc=1, q=1)) + (kissen(0.52, 0.62, 0.16, 'samt', KARNEOL, je(voll=22, pc=7), naht=GOLD if S.art == 'voll' else None).r(-90, 0, 0).t(0.86, 0.50, 0) if fein_() else M())
    for s in (-1, 1): a += (inschrift(2.20, 0.30, 750 + s, None, HELLS, LAPIS, 0.018).t(0, 0.62, d / 2 + 0.018) + (fries(2.20, 0.13, 'gold').t(0, 0.325, d / 2 + 0.008) + sum((zier(2.24, 0.028, 0.03, GOLD).t(0, y, d / 2 + 0.014) for y in (0.44, 0.79, 0.245)), M()) if nah() else M())).r(0, 0 if s > 0 else 180, 0); a += (inschrift(0.86, 0.30, 756 + s, None, HELLS, KARNEOL, 0.018).t(0, 0.62, w / 2 + 0.018)).r(0, s * 90, 0)
    if nah(): a += sum((fries(l, 0.10, 'gold').r(-90, 0, 0).r(0, r_, 0).t(x, h1 + 0.004, z) for l, r_, x, z in ((w - 0.06, 0, 0, d / 2 - t / 2), (w - 0.06, 180, 0, -d / 2 + t / 2), (d - 2 * t, 90, w / 2 - t / 2, 0), (d - 2 * t, -90, -w / 2 + t / 2, 0))), M())
    a += mumienleib(1.60, 3, 1.05, 0.54).t(-1.10, 0.62, 0) + sum((block(0.12, 0.20, 0.50, 760 + i, HOLZ2, 0.01, 0, 'eiche').t(-0.80 + 0.62 * i, 0.52, 0) for i in range(2 if nah() else 0)), M())
    k, au, m = sarg(2.56, 2, (10000, 800, 220, 50, 30)); L = lambda q: q.r(-5, 0, 0).r(0, -9, 0).t(1.90, 0.085, 0.06); a += L(k) + block(0.90, 0.10, 0.70, 764, NACHTS, 0.02, 4, ohne='-y', g=0.1).t(1.90, 0.05, 0.04) + L(au)
    for i, p in enumerate(((-0.22, 1.1, 0), (0.06, 1.1, -0.28), (-0.21, 1.1, 0.26))[: 3 if nah() else 0]): a.teil(kugel(0.07, seg(10, 6, 4), 'weiss', SANDH, sy=0.7).t(*p), p, Motion('dampf', bob=0.70, bob_c=3, smax=1.6, ph=i / 3))
    a += sum((brocken_(s_, 770 + i, HELLS).t(x, s_ * .45, z) for i, (x, z, s_) in enumerate(((1.45, 0.62, .07), (1.62, 0.50, .05), (-1.05, 0.79, .05)))), M()) if fein_() else M()


def loewenkopf(s=0.4, tri=(7000, 260, 80, 30, 20)): return tierkopf('loewe', tuch=None, tri=tri).s_(s)


@modell('Mumie', 'Mumie auf der Bahre', G, 'SG_Mumie', stufen=2, ao=0.3, misch=.7, note='Löwenbahre aus Gold, jede Binde einzeln gewickelt; das Bahrtuch weht')
def mumie(a):
    y = 0.74
    for s in (-1, 1):
        L = spline([(-1.12, y - .02, s * .40), (-0.60, y + .02, s * .40), (0.2, y - .015, s * .40), (0.80, y + .03, s * .40), (1.10, y + .13, s * .40), (1.24, y + .20, s * .40)], je(voll=8, pc=3, q=1)); a += rohr(L, lambda t: .058 + .022 * np.clip(t * 4 - 3, 0, 1), seg(16, 7, 4), 'metall', GOLD, 1.0)
        a += loewenkopf(.40).r(0, 90, 0).t(1.27, y + .02, s * .40)
        a += rohr(spline([(-1.10, y - .02, s * .40), (-1.26, y + .04, s * .40), (-1.34, y + .20, s * .40), (-1.28, y + .36, s * .40), (-1.36, y + .44, s * .40)], je(voll=6, pc=3, q=1)), lambda t: .040 - .010 * t, seg(12, 6, 4), 'metall', GOLD, 1.0) + (kugel(.055, seg(14, 6, 5), 'metall', GOLD2, 1.0, sy=1.3).t(-1.37, y + .45, s * .40) if nah() else M())
        for x, vor in ((.96, 1), (-.98, -1)): a += rohr(spline([(x, y + .02, s * .40), (x + .03, .46, s * .415), (x - .05 * vor, .27, s * .41), (x, .06, s * .41)], je(voll=6, pc=2, q=1)), lambda t: np.interp(t, [0, .35, .6, 1], [.095, .075, .048, .055]), seg(14, 6, 4), 'metall', GOLD, 1.0); a += tatze(.12, .075, GOLD).r(0, 90, 0).t(x + .03, 0, s * .41) if nah() else M(); a += dreh([(0, 0), (.075, 0), (.075, .03), (0, .03)], seg(14, 7, 5), 'metall', GOLD2, 1.0).t(x + .02, 0, s * .41) if S.art == 'voll' else M()
    a += brett(-1.10, 1.14, y - .04, y + .03, -.36, .36, NACHT, .012, 'email', .3); a += sum((fries(2.16, .085, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, y - .01, s * .465) for s in (-1, 1)), M()) if nah() else M(); a += sum((rohr([(x, y - .03, -.40), (x, y - .03, .40)], .024, seg(8, 5, 3), 'metall', GOLD2, 1.0) for x in (-.8, 0, .8)), M()) if fein_() else M()
    a += kissen(2.10, .66, .11, 'samt', '#c84a3c', je(voll=30, pc=9, q=4), naht=GOLD if S.art == 'voll' else None).r(-90, 0, 0).t(0, y + .055, 0) if nah() else M(); a += mumienleib(1.60, 5, 1.0, .53).t(-.96, y + .085, 0)
    from m_tempel import fahne
    if S.art != 'qf': fahne(a, .34, .56, (.10, y + .10, .487), LAPIS, 'ankh', 3, stange=False); a += _netz_(np.array([[(.10 + x, yy, zz) for yy, zz in ((y + .31, .10), (y + .27, .20), (y + .13, .34), (y + .105, .478))] for x in (-.17, 0, .17)]), 'samt', LAPIS, 0, aus=(0, 1, .4)) if nah() else M()


@modell('Kanopen', 'Kanopenkrüge', G, 'SG_Kanopen', stufen=2, ao=0.25, note='Vier Krüge der Horussöhne auf einem Goldschlitten; Seelenlichter steigen auf')
def kanopen(a):
    a += brett(-.62, .62, .035, .115, -.172, .172, HOLZ2, .01) + sum((brett(-.64, .64, 0, .045, s * .15 - .02, s * .15 + .02, GOLD, .008, 'metall', 1.0) for s in (-1, 1)), M()); a += sum((fries(1.20, .062, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, .078, s * .176) for s in (-1, 1)), M()) if nah() else M(); a += brett(-.63, .63, .115, .130, -.180, .180, GOLD, .005, 'metall', 1.0)
    for i, (art, c, b) in enumerate((('mensch', CREME_, LAPIS), ('schakal', '#f0dcb4', KARNEOL), ('falke', CREME_, TUERKIS), ('pavian', '#f0dcb4', LAPIS))):
        x = -.465 + .31 * i; m = gefaess([(0, 0), (.080, 0), (.092, .012), (.122, .10), (.146, .26), (.138, .37), (.100, .435), (.094, .455), (.080, .455)], c, je(voll=40, pc=30, q=30), ((.395, .035, GOLD), (.055, .030, b), (.27, .105, 'gold')), 'knochen', .15, ecken=(1, 7)); a += m.t(x, .13, 0)
        a += (pharao_(.42, haut='#c88a58', tuch=(LAPIS, GOLD), kragen=False, schlange=S.art == 'voll', streifen=6, tri=(6000, 330, 90, 40, 24), vox=.02).t(x, .575, 0) + (dreh(spline([(.096, .592), (.088, .618), (.058, .640), (.046, .665), (.044, .72)], 2), seg(24, 9, 5), 'email', LAPIS, .3, laengs=False).t(x, 0, .004) if nah() else M()) if art == 'mensch' else tierkopf(art, tri=(7000, 330, 90, 36, 24)).s_(.44 if art == 'schakal' else .46).t(x, .588, -.024)); a += dreh([(.092, .575), (.112, .582), (.112, .598), (.092, .606)], seg(28, 10, 6), 'metall', GOLD, 1.0).t(x, 0, 0) if nah() else M()
        if S.art == 'voll': a += zeichen(['djed', 'was', 'ankh', 'auge'][i], .085, .006, GOLD).t(x, .155, .118)
    for i in range(3 if nah() else 0): p = (-.28 + .28 * i, .95, 0); a.teil(kristall(.016, .045, 6, 'aqua', '#b8fff4').t(*p), p, Motion('funken', bob=.50, bob_c=6, smax=1.0, ph=i / 3))


@modell('Schrein', 'Goldschrein', G, 'SG_Schrein', stufen=2, ao=0.35, misch=1.0, note='Vier Lotossäulen, Uräenfries und geflügelte Sonne; innen schwebt das Ankh')
def schrein(a):
    a += fuss(1.40, 1.29, .16, 780); a += block(1.24, .10, 1.14, 783, HELLS, .015, 3, ohne='-y').t(0, .20, 0); a += sum((fries(1.18, .075, 'gold').t(0, .20, .575).r(0, 90 * i, 0) if i % 2 == 0 else fries(1.08, .075, 'gold').t(0, .20, .625).r(0, 90 * i, 0) for i in range(4)), M()) if nah() else M()
    for sx in (-1, 1):
        for sz in (-1, 1): q = saeule(1.72, .070, 3, 'lotus', 28, 6, HELLS, deck=False) if nah() else dreh([(.07, 0), (.06, 1.4), (.09, 1.72)], seg(5, 5, 5), 'stein', ST); a += q.t(sx * .52, .25, sz * .47)
    a += (quader(1.12, .96, .04, 'metall', 0, None, GOLD, g=1.0, tl=9).t(0, 1.48, -.48) if S.art == 'q' else brett(-.56, .56, 1.0, 1.96, -.50, -.46, GOLD, .008, 'metall', 1.0)) if nah() else M()   # Rückwand mit Göttin
    if fein_(): f = figur('mensch', .80, .03, 'sonne', stab=False, rock=CREME_); a += f.t(-.30, 1.05, -.455) + f.sx().t(.30, 1.05, -.455)
    a += fries(1.0, .16, 'borte').t(0, 1.88, -.455) if nah() else M(); a += block(1.24, .14, 1.14, 786, GOLD, .012, 0, 'metall', ohne='', g=1.0, rau=0, lf=True).t(0, 2.03, 0) + kranz(1.22, 1.12, .20, .075, blatt=.075).t(0, 2.09, 0)
    a += sum((fries(1.20, .10, 'gold').t(0, 2.03, .574).r(0, 90 * i, 0) if i % 2 == 0 else fries(1.10, .10, 'gold').t(0, 2.03, .624).r(0, 90 * i, 0) for i in range(4)), M()) if nah() else M()
    fe, so, fl, fr = fluegelsonne(1.05, .24, .03, schlangen=False, n=9); a += (fe + so + fl + fr).t(0, 2.205, .635) if nah() else M()
    a += sum((uraeus(.215).t(-.54 + 1.08 * i / (je(voll=9, pc=5, q=3) - 1), 2.285, .56) for i in range(je(voll=9, pc=5, q=3, pcf=0, qf=0))), M())
    a += (sockel8(.78, .27, .22, 4, NACHTS, 8)).t(0, .25, 0); K = ankh(.52, .055, GOLD, TUERKIS).t(0, 1.18, 0) + (dreh([(0, 0), (.05, 0), (.03, .03), (0, .035)], seg(16, 7, 5), 'metall', GOLD, 1.0).t(0, 1.13, 0) if fein_() else M()); a.teil(K, (0, 1.45, 0), Motion('starr', spin=1, bob=.05, bob_c=3))
    if fein_(): a.teil(sum((kristall(.012, .036, 6, 'aqua', '#b8fff4').t(np.cos(w) * .26, 1.42 + .10 * np.sin(2 * w), np.sin(w) * .26) for w in np.linspace(0, TAU, 9)[:-1]), M()), (0, 1.42, 0), dreht(-2))


@modell('Totenbuch', 'Totenbuch', G, 'SG_Totenbuch', stufen=2, ao=0.25, note='Aufgeschlagenes Buch mit Tuschezeichen und Totengericht; eine Seite blättert um')
def totenbuch(a):
    a += sockel8(1.02, .37, .36, 5, NACHTS, 8); a += block(.84, .035, .80, 790, HOLZ, .008, 0, 'eiche').t(0, 1.037, 0) if fein_() else M()
    q = M()
    for s in (-1, 1): q = q + brett(*sorted((s * .012, s * .445)), 1.055, 1.082, -.315, .315, LAPIS, .010, 'leder'); q = q + (brett(*sorted((s * .02, s * .425)), 1.082, 1.128, -.295, .295, '#fff2d4', .004, 'papier') if S.art != 'voll' else sum((flaeche(lambda u, v, j=j: np.stack([s * (.012 + (.415 - .003 * j) * u), 1.084 + .010 * j + .030 * np.sin(np.clip(u * 1.02, 0, 1) * np.pi) ** .7, (v - .5) * .59], -1), 16, 2, 'papier', ['#fff2d4', '#f0dcae'][j % 2], beid=False, streu=.02) for j in range(5)), M()))
    if fein_(): q = q + sum((zier(l, .030, .012, GOLD).r(0, r_, 0).t(x, 1.084, z) for l, r_, x, z in ((.10, 0, .39, .30), (.10, 0, -.39, .30), (.10, 0, .39, -.30), (.10, 0, -.39, -.30), (.10, 90, .43, .27), (.10, 90, -.43, .27), (.10, 90, .43, -.27), (.10, 90, -.43, -.27))), M()) + rohr([(0, 1.066, -.32), (0, 1.066, .32)], .022, seg(12, 6, 4), 'leder', LAPIS)
    h = {'voll': .003, 'pc': .008, 'q': .012}.get(S.art, .01); yo = 1.125 if S.art == 'voll' else 1.129
    for s in (-1, 1): b = schriftbogen(.40, .56, 60 + s, 8, s < 0, woelb=.030 if S.art == 'voll' else 0); q = q + b.r(-90, 0, 0).t(s * .218, yo + h, 0)
    a += q + (platte(np.array([(-.014, 0), (.014, 0), (.014, -.36), (0, -.33), (-.014, -.36)]), .003, 0, 'samt', KARNEOL).r(-78, 0, 0).t(.06, 1.150, .10) if fein_() else M())
    y0 = 1.142; n_ = .001; se = flaeche(lambda u, v: np.stack([.40 * u, y0 + .045 * np.sin(u * np.pi) ** .8 * (1 - .3 * u), (v - .5) * .57], -1), je(voll=14, pc=5, q=2) / max(S.q, 1e-6), 1, 'papier', PAPYR) if nah() else M(); se = se + schriftbogen(.36, .53, 63, 8, False, nx=je(voll=12, pc=5, q=2)).r(-90, 0, 0).t(.205, 0, 0).biege(lambda P: P + np.c_[0 * P[:, 0], y0 + je(voll=.0025, pc=.006, q=.01) + .045 * np.clip(np.sin(np.clip(P[:, 0] / .40, 0, 1) * np.pi), 0, 1) ** .8 * (1 - .3 * P[:, 0] / .40), 0 * P[:, 0]]) if nah() else se; a.teil(se, (0, y0, .0), Motion('blaettern', osc=82, osc_c=3, axis=(0, 0, 1))) if nah() else None
    a += skarabaeus(.12, TUERKIS).r(-90, 0, 0).t(0, 1.055, .37) if fein_() else M()


@modell('Schriftrollen', 'Schriftrollen-Regal', G, 'SG_Schriftrollen', stufen=2, ao=0.35, misch=.7, note='Zedernregal mit Rollen und Krügen, eine Rolle hängt beschrieben herab und schwingt')
def schriftrollen(a):
    r = rng(12); W_ = .955
    for s in (-1, 1):
        for z in (-.215, .215): a += brett(s * (W_ - .045) - .042, s * (W_ - .045) + .042, 0, 1.97, z - .035, z + .035, HOLZ2, .009); a += sum((dreh([(.0, y), (.05, y), (.06, y + .02), (.05, y + .04), (0, y + .04)], 4 / max(S.q, 1e-6), 'metall', GOLD, 1.0, hart=10).r(0, 45, 0).t(s * (W_ - .045), 0, z) for y in (.02, 1.93)), M()) if fein_() else M()
        a += brett(s * (W_ - .045) - .014, s * (W_ - .045) + .014, .10, 1.92, -.19, .19, HOLZ, .006)
    Y = (.14, .78, 1.40); a += sum((brett(-W_ + .06, W_ - .06, y - .028, y + .028, -.235, .235, HOLZ, .008) for y in Y), M()) + brett(-W_, W_, 1.90, 1.965, -.25, .25, HOLZ2, .012) + brett(-W_ + .06, W_ - .06, .14, 1.90, -.235, -.215, HOLZ2, .004)
    a += sum((fries(2 * W_ - .20, .052, 'gold').t(0, y, .2385) for y in Y), M()) + (fries(2 * W_ - .06, .060, 'gold').t(0, 1.932, .2525)) if nah() else M()
    lang = je(voll=.42, pc=.42, q=.40)
    for f, y in enumerate(Y):   # liegende Rollen gestapelt
        yb = y + .028; x = -W_ + .13; 
        while x < W_ - .13 and nah():
            typ = r.random()
            if typ < .20 or (f == 0 and x > .55): c = [KARNEOL, TUERKIS, LAPIS][int(r.integers(3))]; h = .34; a += gefaess([(0, 0), (.05, 0), (.06, .01), (.085, .12), (.075, .22), (.045, .28), (.055, .33), (.045, .335)], c, je(voll=28, pc=24, q=24), ((.17, .05, 'gold'), (.27, .02, GOLD))).t(x + .06, yb, .02) + (sum((rolle(.38, .020, 5).r(90 + r.uniform(-7, 7), 0, r.uniform(-7, 7)).t(x + .06 + .022 * q, yb + .38, .02) for q in (-1, 0, 1)), M()) if fein_() and f < 2 else M()); x += .21; continue
            k = int(r.integers(2, 4)); R = r.uniform(.044, .056); k = min(k, int((W_ - .13 - x) / (2 * R)) - 1)
            if k < 0: break
            for lage in range(je(voll=3, pc=2, q=1)):
                for j in range(k + 1 - lage if k + 1 - lage > 0 else 0): a += rolle(lang * r.uniform(.92, 1.0), R * .985, int(r.integers(99)), ['#ffeec4', '#f0d8a4', '#fff6dc', '#e6c890'][int(r.integers(4))], [KARNEOL, LAPIS, TUERKIS, KARNEOL][int(r.integers(4))]).t(x + R + (j + lage / 2) * 2 * R, yb + R + lage * R * 1.74, r.uniform(-.01, .03))
            x += 2 * R * (k + 1) + .03
    if fern():
        for y in Y: a += brett(-W_ + .1, W_ - .1, y + .03, y + .30, -.2, .18, '#f0dcb0', 0, 'papier')
    b = schriftbogen(.34, .92, 71, 11, True).t(0, -.50, 0); P = b; P = P + M(P.P - P.N * .001, -P.N, P.U, P.C * .8, P.G, P.F[:, ::-1]) if S.art == 'voll' else P; ho = rolle(.40, .032, 7, stab=False).r(0, 90, 0); hu = rolle(.36, .034, 8).r(0, 90, 0).t(0, -.97, .012); st = rohr([(-.24, 0, 0), (.24, 0, 0)], .011, seg(8, 5, 3), 'eiche', HOLZ2) + sum((knauf((s * .245, 0, 0), .020) for s in (-1, 1)), M()); a.teil((P + ho + hu + st).t(.40, 1.83, .272), (.40, 1.83, .272), pendelt(4.5, 2, (1, 0, 0)))


@modell('Opfertisch', 'Opfertisch', G, 'SG_Opfertisch', stufen=2, ao=0.13, misch=.8, note='Brote, Früchte, Lotos und Weinkrug; Weihrauch steigt aus der Schale')
def opfertisch(a):
    for sx in (-1, 1):
        for sz in (-1, 1): a += dreh([(0, 0), (.075, 0), (.085, .03), (.060, .06), (.052, .20), (.062, .55), (.080, .70), (.095, .76), (0, .76)], seg(18, 8, 4), 'stein', NACHTS, .12, laengs=False).t(sx * .62, 0, sz * .28); a += sum((dreh([(q, y), (q + .008, y + .012), (q, y + .024)], seg(18, 8, 5), 'metall', GOLD, 1.0, laengs=False).t(sx * .62, 0, sz * .28) for y, q in ((.06, .060), (.60, .068))), M()) if nah() else M()
    a += sum((rohr([(-.62, .24, s * .28), (.62, .24, s * .28)], .024, seg(10, 5, 3), 'metall', GOLD2, 1.0) for s in (-1, 1)), M()) + sum((rohr([(s * .62, .24, -.28), (s * .62, .24, .28)], .020, seg(10, 5, 3), 'metall', GOLD2, 1.0) for s in (-1, 1)), M()) if nah() else M()
    a += block(1.52, .10, .78, 800, LAPIS, .010, 0, 'email', g=.3, lf=False).t(0, .80, 0) + block(1.60, .055, .85, 801, HELLS, .014, 5).t(0, .872, 0); a += sum((fries(1.50, .085, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, .80, s * .394) + fries(.76, .085, 'gold').r(0, s * 90, 0).t(s * .764, .80, 0) for s in (-1, 1)), M()) if nah() else M(); y = .90
    a += (rohr(np.array([(sx * .74, y, sz * .37) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), .008, seg(6, 4, 3), 'metall', GOLD, 1.0, geschlossen=True) if S.art == 'voll' else M())
    a += gefaess([(0, 0), (.055, 0), (.065, .012), (.115, .16), (.125, .28), (.085, .40), (.046, .46), (.042, .53), (.066, .575), (.052, .58)], KARNEOL, je(voll=40, pc=33, q=30), ((.24, .085, 'gold'), (.40, .025, GOLD), (.06, .02, GOLD), (.535, .02, GOLD)), henkel=[([(.045, .52), (.12, .53), (.155, .44), (.112, .32)], .012)]).t(-.55, y, -.06)
    # Obstschale
    B = gefaess([(0, 0), (.09, 0), (.10, .012), (.055, .035), (.10, .075), (.20, .115), (.235, .145), (.215, .143), (.10, .100)], GOLD, je(voll=44, pc=36, q=27), stoff='metall', g=1.0, ecken=(1, 6)); g = rng(5); O = M(); F_ = ['#d8442e', '#f08a2e', '#8a3a70', '#b8c840', '#e8622e', '#6a2a60']
    for i in range(je(voll=13, pc=8, q=5, pcf=3, qf=2)): w = i * 2.4; q = 0 if i == 0 else .062 + .075 * (i > 5); O = O + (kugel(.052 * g.uniform(.85, 1.1), seg(16, 7, 5), 'weiss', F_[i % 6], sy=g.uniform(.86, 1.05)) + (rohr([(0, .045, 0), (.006, .066, 0)], .004, 5, 'eiche', '#6a4a2a') if S.art == 'voll' else M())).r(g.uniform(-30, 30), 0, g.uniform(-30, 30)).t(np.cos(w) * q, .215 if i == 0 else .165 - .02 * (i > 5), np.sin(w) * q)
    if fein_(): O = O + sum((kugel(.018, seg(9, 5, 4), 'weiss', '#6a3a90').t(.17 + .025 * np.cos(i * 2.4) * (1 - i / 18), .13 - .012 * i, .10 + .025 * np.sin(i * 2.4) * (1 - i / 18)) for i in range(je(voll=17, pc=8))), M())
    a += (B + O).t(-.17, y, .10)
    # Brote
    for i, (x, z, w) in enumerate(((.12, -.20, 20), (.30, -.17, -12), (.21, -.18, 4))): m = kugel(1, seg(26, 9, 6), 'weiss', ['#d89a50', '#c8843c', '#e0a860'][i]).s_(.115, .052, .070).r(0, w, 0).t(x, y + .045 + .075 * (i == 2), z); m.C = m.C * (.75 + .35 * np.clip(m.N[:, 1:2], -.2, 1)); a += m + (sum((rohr([(-.028, .046, q * .035 - .03), (0, .053, q * .035), (.028, .046, q * .035 + .03)], .006, 5, 'weiss', '#f6dca4').r(0, 90, 0).r(0, w, 0).t(x, y + .045 + .075 * (i == 2), z) for q in (-1.4, 0, 1.4)), M()) if S.art == 'voll' else M())
    a += gefaess([(0, 0), (.040, 0), (.046, .01), (.066, .06), (.058, .11), (.034, .145), (.046, .165), (.038, .163)], LAPIS, je(voll=30, pc=24, q=24), ((.072, .034, GOLD),), ecken=(1,)).t(.585, y, -.17) if nah() else M()
    # Räucherschale und Lotosblüten
    a += gefaess([(0, 0), (.055, 0), (.060, .01), (.022, .035), (.022, .07), (.075, .11), (.092, .155), (.082, .155), (.04, .125)], GOLD, je(voll=32, pc=30, q=24), ((.052, .014, LAPIS),), 'metall', 1.0, ecken=(1, 6)).t(.45, y, .20) + (sum((brocken_(.018, 30 + i, '#ff8a30').stoff('gluehen').t(.45 + .035 * np.cos(i * 2.2), y + .150, .20 + .035 * np.sin(i * 2.2)) for i in range(5)), M()) if fein_() else M())
    for i, (x, z, w, r_) in enumerate(((.60, -.18, 25, 1.0), (.50, -.26, -18, .8), (.68, -.05, 50, .85))[: je(voll=3, pc=3, q=2, pcf=1, qf=1)]): a += lotosbluete(.105 * r_, ['#ff8cc0', '#7c9cff', '#ffc0d8'][i]).r(24 * np.cos(np.radians(w * 2)), 0, -24 * np.sin(np.radians(w * 2))).t(x, y + .27 + .035 * (i % 2), z) + rohr(spline([(.585, y + .13, -.17), ((x + .585) / 2, y + .20, (z - .17) / 2), (x, y + .27 + .035 * (i % 2), z)], 3), .009, seg(8, 4, 3), 'halm', '#6aa050')
    for i in range(3 if nah() else 0): a.teil(kugel(.05, seg(10, 6, 4), 'weiss', '#e8dcc8', sy=.8).t(.45, 1.10, .20), (.45, 1.10, .20), Motion('dampf', bob=.60, bob_c=4, smax=2.2, ph=i / 3))


def lotosbluete(r=.1, c='#f4b8d0', lagen=3, mitte=True, mat=None, offen=1.0):
    """Seerose mit gewölbten Blütenblättern in Lagen, Boden im Ursprung, öffnet sich nach +y, Radius r."""
    out = M(); n = je(voll=9, pc=7, q=6, pcf=5, qf=4); nl = je(voll=lagen, pc=min(lagen, 2), q=min(lagen, 2), pcf=1, qf=1)
    for k in range(nl):
        kipp = np.radians((18 + 26 * k) / offen); L = r * (1.05 - .12 * k); T = np.linspace(0, 1, je(voll=11, pc=5, q=3, pcf=3, qf=3)); b = r * .36 * np.sin(np.pi * np.clip(T * .93 + .07, 0, 1)) ** .75 * (1 - T ** 6)
        for i in range(n):
            y = L * (np.sin(kipp) * T + .30 * T ** 2.2); x = L * (np.cos(kipp) * T - .10 * T ** 3) + r * .04; q = (-1, -.5, 0, .5, 1) if S.art == 'voll' else (-1, 0, 1) if fein_() else (-1, 1); PP = np.array([[(X, Y + .20 * B * s * s, B * s) for s in q] for X, Y, B in zip(x, y, b)]); m = _netz_(PP, 'weiss', c, 0, aus=(-.7, .7, 0)); tt = np.repeat(T, len(q))[:, None]; hf_ = lin('#fff6ec') * (.92 if c != '#5aa86a' else .5); m.C = np.clip(misch(np.tile(hf_ * .9 + m.C[0] * .1, (len(tt), 1)), m.C * 1.12, np.clip(tt[:, 0] * 1.25, 0, 1)) * (.88 + .20 * np.abs(np.tile(np.asarray(q, float), len(T))))[:, None], 0, 1); m = m + M(m.P, -m.N, m.U, m.C * .92, m.G, m.F[:, ::-1]) if nah() and k == 0 or S.art == 'voll' else m; out = out + (m.stoff(mat) if mat else m).r(0, 360 * (i + .5 * k) / n, 0)
    if mitte and nah(): out = out + dreh([(0, r * .30), (r * .14, r * .30), (r * .10, r * .05)], seg(14, 6, 5), 'weiss', '#f6d060') + (sum((rohr([(np.cos(w) * r * .12, r * .2, np.sin(w) * r * .12), (np.cos(w) * r * .24, r * .46, np.sin(w) * r * .24)], r * .016, 4, 'weiss', '#ffcc48') for w in np.linspace(0, TAU, 13)[:-1]), M()) if S.art == 'voll' else M())
    return out


@modell('Weihrauch', 'Räucherständer', G, 'SG_Weihrauch', stufen=2, ao=0.3, misch=1.2, note='Krug auf dem Ständer, glimmende Stäbchen, kräuselnder Rauch')
def weihrauch(a):
    a += sockel8(.82, .195, .155, 7, NACHTS, 8); a += dreh([(.10, .82), (.115, .83), (.115, .85), (.09, .86)], seg(24, 9, 6), 'metall', GOLD, 1.0) if nah() else M()
    a += gefaess([(0, 0), (.070, 0), (.080, .012), (.150, .16), (.168, .27), (.130, .37), (.070, .43), (.066, .47), (.105, .505), (.092, .51), (.05, .47)], '#c8603c', je(voll=44, pc=33, q=27), ((.225, .10, 'gold'), (.37, .025, GOLD), (.06, .022, LAPIS), (.45, .022, GOLD)), henkel=[([(.072, .47), (.20, .485), (.235, .40), (.150, .30)], .014)]).t(0, .84, 0)
    a += (sum((brocken_(.028, 50 + i, ['#ff8a30', '#4a2a20', '#ff5a18'][i % 3]).stoff('gluehen' if i % 3 != 1 else 'atlas').t(.045 * np.cos(i * 2.1), 1.335, .045 * np.sin(i * 2.1)) for i in range(6)), M()) if fein_() else M())
    for i in range(je(voll=5, pc=4, q=3, pcf=2, qf=2)): w = i * 2.51 + .5; o = (.095 * np.cos(w), 1.84 - .05 * (i % 3), .095 * np.sin(w)); a += rohr([(.02 * np.cos(w), 1.30, .02 * np.sin(w)), o], .0065, seg(7, 4, 3), 'eiche', '#b04838') + rohr([o, (o[0] * 1.03, o[1] + .03, o[2] * 1.03)], .009, seg(7, 4, 3), 'weiss', '#ff9040').stoff('gluehen')
    for i in range(4 if nah() else 0): a.teil(kugel(.045, seg(10, 6, 4), 'weiss', '#e8dcc8', sy=.8).t(0, 1.75, 0), (0, 1.75, 0), Motion('dampf', bob=.90, bob_c=4, smax=2.6, ph=i / 4))


@modell('Sonnenbarke', 'Sonnenbarke', G, 'SG_Sonnenbarke', stufen=2, ao=0.4, misch=1.0, note='Prozessionsbarke mit Schrein, Rudern und Sonnenscheibe; sie wiegt sich auf zwei Ständern')
def sonnenbarke(a):
    for s in (-1, 1): a += sockel8(.98, .36, .27, 8 + s, NACHTS, 8).t(s * 1.18, 0, 0) + brett(s * 1.18 - .24, s * 1.18 + .24, .97, 1.05, -.21, .21, GOLD, .01, 'metall', 1.0) + (sum((brett(s * 1.18 - .20, s * 1.18 + .20, 1.05, 1.20, q * .17 - .035, q * .17 + .035, LAPIS, .01, 'email', .3) for q in (-1, 1)), M()) if nah() else brett(s * 1.18 - .20, s * 1.18 + .20, 1.05, 1.21, -.18, .18, LAPIS, 0, 'email', .3))
    m = M(); nu = je(voll=56, pc=14, q=8, pcf=6, qf=5); u = np.linspace(-1, 1, nu + 1); X = 2.42 * u; kiel = lambda u: 1.12 + .62 * np.abs(u) ** 3.0; bord = lambda u: 1.66 + .34 * np.abs(u) ** 2.4; br = lambda u: .54 * np.sqrt(np.clip(1 - np.abs(u) ** 2.6, 0, 1)) + .035
    nl = je(voll=8, pc=4, q=2, pcf=1, qf=1); cs = [HOLZ, GOLD, '#d89a60', '#c98a54']; v0 = lambda t: np.sin(t * np.pi / 2)
    for s in (-1, 1):   # Planken
        for j in range(nl):
            T = np.array([j, j + .06, j + .94, j + 1]) / nl if S.art == 'voll' else np.array([j, j + 1]) / nl; o = np.array([0, .010, .012, 0]) if S.art == 'voll' else np.zeros(2); c = GOLD if j == nl - 1 and nah() else (LAPIS if j == nl - 2 and nl > 2 else HOLZ if j % 2 else '#d89a60'); st = 'metall' if c == GOLD else 'email' if c == LAPIS else 'eiche'
            PP = np.array([[(x, kiel(q) + (bord(q) - kiel(q)) * (1 - np.cos(t * np.pi / 2)) ** .9, s * (br(q) * v0(t) + e)) for t, e in zip(T, o)] for x, q in zip(X, u)]); m = m + _netz_(PP, st, c, {'metall': 1.0, 'email': .3}.get(st, 0), aus=(0, -.3, s))
        L = np.stack([X, bord(u) + .012, s * (br(u) + .012)], 1); m = m + rohr(L, .026, seg(10, 5, 3), 'metall', GOLD, 1.0)
        if fein_(): m = m + sum((zeichen(q, .13, .006, GOLD).r(0, 0 if s > 0 else 180, 0).r(-s * 8, 0, 0).t(x, 1.545 + .34 * abs(x / 2.36) ** 2.4 - .06, s * (float(br(x / 2.36)) + .004)) for q, x in zip(('auge', 'ankh', 'skarab', 'falke', 'djed', 'ankh', 'auge') if S.art == 'voll' else ('auge', 'skarab', 'auge'), (-1.35, -.9, -.45, 0, .45, .9, 1.35) if S.art == 'voll' else (-1.1, 0, 1.1))), M())
    m = m + _netz_(np.array([[(x, bord(q) - .07, s * br(q)) for s in (-1, 1)] for x, q in zip(X, u)]), 'eiche', HOLZ, 0, aus=(0, 1, 0))
    if S.art == 'voll': m = m + sum((rohr([(x, bord(x / 2.36) - .065, -br(x / 2.36)), (x, bord(x / 2.36) - .065, br(x / 2.36))], .012, 5, 'eiche', HOLZ2, zu=False) for x in np.linspace(-2.0, 2.0, 21)), M())
    for s in (-1, 1):   # hochgezogene Steven mit Papyrusdolden
        P = spline([(s * 2.32, 1.90, 0), (s * 2.58, 2.10, 0), (s * 2.70, 2.36, 0), (s * 2.63, 2.58, 0)] if s < 0 else [(2.32, 1.90, 0), (2.58, 2.12, 0), (2.70, 2.42, 0), (2.66, 2.66, 0)], je(voll=8, pc=3, q=1)); m = m + rohr(P, lambda t: .085 - .030 * t, seg(16, 7, 4), 'eiche', '#d89a60'); d_ = norm((P[-1] - P[-2])[None])[0]; w = np.degrees(np.arctan2(-d_[0], d_[1])); m = m + (kapitell(.075, .20).r(0, 0, w).t(*P[-1]) if nah() else dreh([(.05, 0), (.11, .2), (0, .2)], 5, 'metall', GOLD, 1.0).r(0, 0, w).t(*P[-1]))
        if nah(): m = m + sum((dreh([(.082 - .03 * t + .002, -.02), (.096 - .03 * t, 0), (.082 - .03 * t + .002, .02)], seg(16, 7, 4), *lack(c)[:1], c, lack(c)[1]).r(0, 0, np.degrees(np.arctan2(-(P[min(i + 1, len(P) - 1)] - P[i])[0], (P[min(i + 1, len(P) - 1)] - P[i])[1]))).t(*P[i]) for t, c in ((.3, LAPIS), (.45, GOLD), (.8, LAPIS), (.9, GOLD)) for i in [min(len(P) - 2, int(t * (len(P) - 1)))]), M())
    # Schrein mit Sonnenscheibe
    for sx in (-1, 1):
        for sz in (-1, 1): m = m + (saeule(.78, .040, 3, 'lotus', 18, 6, HELLS, deck=False) if nah() else dreh([(.04, 0), (.05, .78)], 5, 'stein', ST)).t(sx * .50, 1.60, sz * .25)
    m = m + block(1.24, .07, .70, 812, LAPIS, .008, 0, 'email', g=.3).t(0, 2.40, 0) + kranz(1.18, .64, .13, .05, blatt=.06, rundstab=False).t(0, 2.435, 0) + (sum((fries(1.20, .055, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, 2.40, s * .354) for s in (-1, 1)), M()) if nah() else M())
    r = .245; ys = 2.84; so = sum((dreh(spline([(0, .040), (r * .6, .034), (r * .95, .012), (r * .95, 0)], 3), seg(36, 14, 8), 'weiss', '#ffb448', hart=120).r(90, 0, 0).r(0, q, 0) for q in (0, 180)), M()).stoff('sonne') + dreh([(r * .93, -.03), (r * 1.10, -.022), (r * 1.10, .022), (r * .93, .03)], seg(40, 14, 8), 'metall', GOLD, 1.0, hart=30).r(90, 0, 0); m = m + so.t(0, ys, 0) + dreh([(.09, 2.55), (.05, 2.60), (.05, 2.64)], seg(14, 7, 4), 'metall', GOLD, 1.0).t(0, 0, 0)
    f = fluegel(.46, .24, .02, 3, 8); m = m + (f.t(.27, ys - .06, 0) + f.sx().t(-.27, ys - .06, 0) + (f.r(0, 180, 0).t(-.27, ys - .06, 0) + f.sx().r(0, 180, 0).t(.27, ys - .06, 0) if fein_() else M()) if nah() else M())
    m = m + (ankh(.52, .05).t(0, 1.68, 0) if nah() else M())
    if nah():
        for s in (-1, 1): m = m + (tierkopf('falke', tri=(4000, 240, 80, 30, 20)).s_(.30).r(0, s * 90, 0).t(s * 1.62, 2.02, 0) + dreh(spline([(.105, 0), (.085, .10), (.075, .20)], 3), seg(18, 8, 5), 'email', LAPIS, .3).t(s * 1.62, 1.84, 0) + dreh([(.0, 0), (.13, 0), (.13, .05), (0, .05)], seg(18, 8, 5), 'metall', GOLD, 1.0).t(s * 1.62, 1.80, 0))
        for s in (-1, 1):   # Steuerruder
            for z in (-1, 1): m = m + (rohr([(s * 1.05, 2.12, z * .50), (s * 1.62, 1.24, z * .585)], .017, seg(8, 5, 3), 'eiche', HOLZ2) + platte(np.array([(-.03, 0), (.03, 0), (.075, -.20), (.05, -.36), (0, -.40), (-.05, -.36), (-.075, -.20)]), .016, .005 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).r(0, 0, s * 33).t(s * 1.60, 1.27, z * .585 - .008) if S.art == 'voll' or s > 0 else M())
    a.teil(m, (0, 1.0, 0), Motion('starr', osc=2.7, osc_c=2, axis=(1, 0, 0), bob=.036, bob_c=4))


@modell('Uschebti', 'Uschebti-Kasten', G, 'SG_Uschebti', ao=0.2, misch=.8, note='Sechs Dienerfiguren aus Fayence auf bemaltem Kasten; sie wippen und drehen sich')
def uschebti(a):
    a += brett(-.45, .45, 0, .05, -.265, .265, GOLD, .01, 'metall', 1.0) + block(.86, .245, .49, 820, HOLZ, .008, 0, 'eiche').t(0, .170, 0) + brett(-.455, .455, .290, .335, -.27, .27, GOLD, .01, 'metall', 1.0) + brett(-.42, .42, .33, .350, -.235, .235, LAPIS, .004, 'email', .3)
    for s in (-1, 1): a += (inschrift(.80, .125, 822 + s, None, HELLS, LAPIS, .010) if S.art == 'voll' else fries(.80, .125, 'gold')).r(0, 0 if s > 0 else 180, 0).t(0, .195, s * .258) + fries(.80, .058, 'borte').r(0, 0 if s > 0 else 180, 0).t(0, .088, s * .254) + fries(.44, .125, 'gold').r(0, s * 90, 0).t(s * .433, .185, 0)
    fig = M(); c = '#30b8ac'; L = [(0, 0), (.036, 0), (.040, .012), (.034, .03), (.038, .08), (.046, .115), (.040, .140), (.020, .152), (0, .155)]
    fig = dreh(spline(L, je(voll=4, pc=2, q=1), (1,)), seg(24, 9, 6), 'email', c, .35).s_(1, 1, .72) + pharao_(.125, haut=c, tuch=(LAPIS, c), kragen=False, schlange=False, streifen=4, bart=S.art != 'q', tri=(1500, 150, 50, 30, 20), vox=.035).t(0, .134, .002)
    if fein_(): fig = fig + sum((rohr([(s * .042, .128, .004), (s * .030, .108, .030), (-s * .016, .116, .036)], .0095, seg(8, 5, 3), 'email', c, .35) for s in (-1, 1)), M()) + sum((dreh([(.0365 + .002 * q, 0), (.0385 + .002 * q, .004), (.0365 + .002 * q, .008)], seg(24, 9, 6), 'email', NACHTS, .3).s_(1, 1, .74).t(0, .026 + .016 * q, 0) for q in range(je(voll=4, pc=2))), M())
    if S.art == 'voll': fig = fig + zeichen('ankh', .04, .003, GOLD).t(0, .040, .0275)
    for i in range(6): p = (-.27 + (i % 3) * .27, .35, -.1 + (i // 3) * .2); a.teil(fig.t(*p), p, Motion('starr', bob=.018, bob_c=6, osc=7.3, osc_c=3, axis=(0, 1, 0), ph=i / 6))


@modell('Seelenwaage', 'Seelenwaage', G, 'SG_Seelenwaage', ao=0.3, misch=1.0, note='Herz gegen Feder, Anubiskopf auf dem Mast; der Balken schwingt mit Schalen an Ketten')
def seelenwaage(a):
    a += sockel8(.52, .30, .20, 9, NACHTS, 8); a += dreh(spline([(.06, .52), (.075, .55), (.045, .60), (.038, 1.2), (.036, 1.86), (.055, 1.90), (.055, 1.98), (.03, 2.02)], je(voll=4, pc=2, q=1), (1, 2)), seg(24, 9, 5), 'metall', GOLD, 1.0); a += sum((dreh([(.040, y), (.056, y + .012), (.056, y + .026), (.040, y + .038)], seg(20, 8, 5), *lack(c)[:1], c, lack(c)[1], hart=30).t(0, 0, 0) for y, c in ((.80, LAPIS), (.84, KARNEOL), (1.30, LAPIS), (1.70, TUERKIS), (1.74, LAPIS))), M()) if nah() else M()
    a += tierkopf('schakal', tri=(8000, 420, 130)).s_(.34).t(0, 2.015, 0); a += zeichen('auge', .20, .012, GOLD).t(0, 1.10, .036) if fein_() else M()
    B = rohr(spline([(-.96, .03, 0), (-.5, .035, 0), (0, .0, 0), (.5, .035, 0), (.96, .03, 0)], je(voll=5, pc=3, q=1)), lambda t: .024 + .014 * np.sin(np.pi * t), seg(14, 7, 4), 'metall', GOLD, 1.0) + dreh([(0, -.05), (.05, -.05), (.06, 0), (.05, .05), (0, .05)], seg(20, 8, 5), 'email', LAPIS, .3).r(90, 0, 0) + edelstein(.032, KARNEOL).t(0, 0, .05)
    for s in (-1, 1):
        B = B + kugel(.036, seg(16, 7, 5), 'metall', GOLD, 1.0).t(s * .965, .03, 0) + rohr([(s * .92 + .022 * np.cos(w), .0 + .022 * np.sin(w), 0) for w in np.linspace(0, TAU, je(voll=17, pc=8, q=5))[:-1]], .006, seg(6, 4, 3), 'metall', GOLD2, 1.0, geschlossen=True) if S.art != 'q' else B
        for k in range(3):
            w = k * TAU / 3 + .5; p0, p1 = A(s * .92, -.02, 0), A(s * .92 + .19 * np.cos(w), -.62, .19 * np.sin(w))
            if S.art == 'voll':
                n = 22
                for i in range(n): q = p0 + (p1 - p0) * (i + .5) / n; B = B + rohr([(.0065 * np.cos(e), .0175 * np.sin(e), 0) for e in np.linspace(0, TAU, 9)[:-1]], .0025, 4, 'metall', GOLD, 1.0, geschlossen=True).r(0, 90 * (i % 2) + np.degrees(w), 0).t(*q)
            else: B = B + rohr([p0, p1], .005, seg(5, 3, 3), 'metall', GOLD2, 1.0, zu=False)
        B = B + gefaess([(0, 0), (.06, .004), (.15, .030), (.205, .062), (.195, .064), (.14, .040), (.05, .014)], GOLD, je(voll=44, pc=36, q=27), stoff='metall', g=1.0).t(s * .92, -.68, 0) + (kugel(.018, seg(10, 5, 4), 'metall', GOLD, 1.0).t(s * .92, -.695, 0) if fein_() else M())
    g = gruppe(.02); g.ei('h', (-.022, .05, 0), (.045, .05, .036), KARNEOL); g.ei('h', (.024, .05, 0), (.045, .05, .036), KARNEOL); g.kette('h', [(0, .03, 0, .05), (0, -.03, 0, .016)], KARNEOL, k=.03); g.kette('h', [(.0, .085, 0, .020), (.02, .13, 0, .016)], '#a03028', k=.012); g.kette('h', [(.02, .09, 0, .016), (.055, .115, 0, .012)], '#a03028', k=.012)
    B = B + bildwerk(g, (-.09, -.06, -.06), (.09, .15, .06), .0055, (3000, 220, 70, 30, 20), patina=0, email=(KARNEOL, '#a03028'), kein_unten=False).t(-.92, -.60, 0)
    fd = feder(.34, .085, .006, '#f8f4ea', TUERKIS).r(0, 0, 90); fd = fd + (sum((rohr([(.03 + .02 * i, 0, .010), (.055 + .02 * i, s * .030, .009)], .0012, 3, 'weiss', '#e8e0d0') for i in range(13) for s in (-1, 1)), M()).r(0, 0, 90) if S.art == 'voll' else M()); B = B + (fd + fd.r(0, 180, 0).t(0, 0, .004)).r(-10, 25, -14).t(.88, -.655, .02)
    a.teil(B.t(0, 1.95, 0), (0, 1.95, 0), pendelt(6.4, 2, (0, 0, 1)))
