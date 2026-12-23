"""Die zehn Runenmagier und der Händler. Jede Funktion nimmt eine Farbwelt und baut die ganze Figur."""
from figur import *
import figbew as FB
from figur import glas


def hand(w, dl=(-.075, -.205, -.075), ax=(-.16, 1, -.03)): w.handR = w.P['Staff'].copy(); w.handL = w.P['Spell'] + V3(*dl) * [w.breit, 1, 1]; w.stabax = norm(V3(*ax)); w.handauf = (.10, 1, .16)
def haarmitte(a, b): A = lin(a) * .6 + lin(b) * .4; return A
def haarkranz(w, c, y=.02, l=.20, n=17, von=62, bis=298, r=.236, aus=.03, c2=None, dick=.034, kn='Head', lagen=2, kk=.012, name='haar', hoch=.10, gl=None):
    """Haar rund um den Hinterkopf, Locken in Lagen, dazu lose Einzelsträhnen."""
    H = w.H; g = haargruppe(w, name); c2 = c2 or farbe(c, .8); kn = [kn] * 4 if isinstance(kn, str) else list(kn); n = int(n * 1.25)
    for L_ in range(lagen + 1):
        for i in range(n):
            a = np.radians(von + (bis - von) * (i + .5 * (L_ % 2)) / (n - .5)); e = V3(np.sin(a), 0, np.cos(a)); l_ = l * (1.06 - .24 * L_) * (1 + .12 * np.sin(i * 2.4 + L_)); o = e * (r - .006 + .010 * L_); d = dick * (.86 - .10 * L_); t = tuple(np.cross(e, (0, 1, 0))); q = V3(*t) * .016 * np.sin(i * 1.9 + L_ * 2)
            L = [H(*(o * .88 + V3(0, y + hoch - .03 * L_, 0)), d * .45), H(*(o * .985 + V3(0, y + hoch * .45 - .02 * L_, 0)), d * .92), H(*(o * 1.01 + V3(0, y - l_ * .15, 0)), d), H(*(o * (1 + aus * 2) + q + V3(0, y - l_ * .58, 0)), d * .82), H(*(o * (1 + aus * (5 if i % 2 else 3)) - q + V3(0, y - l_, 0)), .0014)]
            g.locke(kn, L, c if (i + L_) % 3 else c2, flach=.62, seite=t, welle=.30, dreh=22 * np.sin(i * 1.3)); L_ == lagen and feine(g, kn, L, farbe(c, 1.10), 1, .15, .6, t)
    return g


def haarkappe(w, c, vorn=.10, n=15, scheitel=.0, r=.236, c2=None, name='haar', dick=.030, tief=.055):
    """Deckhaar: Locken vom Haaransatz über den Kopf zum Scheitel, Stirn bleibt frei."""
    H = w.H; g = haargruppe(w, name); c2 = c2 or farbe(c, .8); M_ = V3(0, .045, -.022); R = V3(.232, .222, .226) + .004; g.kappe(H(0, .055, -.050)[:3], (.222 * w.kk, .216 * w.kk, .205 * w.kk), c2); n = int(n * 1.5)
    c2 = haarmitte(c, c2)
    for i in range(0 if getattr(w, 'langes_haar', False) else 15):   # Hinterkopf: vom Scheitel über das lange Haar nach unten
        b_ = np.radians(118 + 124 * i / 14); e = V3(np.sin(b_), 0, np.cos(b_)); P_ = [H(*(M_ + (R + h) * V3(np.sin(th) * np.sin(b_ + .06 * np.sin(th * 3 + i)), np.cos(th), np.sin(th) * np.cos(b_ + .06 * np.sin(th * 3 + i)))), dick * f) for th, f, h in ((.12, .35, -.004), (.55, .95, .006), (1.05, 1.15, .012), (1.55, 1.05, .018), (1.98 + .10 * np.sin(i * 2.6), .06, .030))]; t_ = tuple(np.cross(e, (0, 1, 0))); g.locke('Head', P_, c if i % 3 else c2, flach=.48, seite=t_, welle=.14, dreh=12 * np.sin(i), wurzel=.84); i % 2 or feine(g, 'Head', P_, farbe(c, 1.1), 1, .15, .6, t_)
    for L_ in range(2):
        for i in range(n):
            a = np.radians(-122 + 244 * (i + .5 * L_) / (n - 1 + .5 * L_)); e = V3(np.sin(a), 0, np.cos(a)); ende = np.radians(np.interp(abs(np.degrees(a)), [0, 45, 80, 122], [40 + vorn * 100, 54, 84, 102]) + 2.5 * np.sin(i * 2.3) - 9 * L_); d = dick * (.92 - .14 * L_); P_ = []
            for t, f, h in ((1, .30, -.012), (.90, .72, -.001), (.68, 1.0, .006), (.42, 1.0, .010), (.18, .80, .010), (-.10, .28, -.006)): th = ende * t; b_ = a + .10 * np.sin(t * 5 + i * 1.1); P_.append(H(*(M_ + V3(scheitel, 0, 0) * (1 - t) + (R + h + .006 * L_) * V3(np.sin(th) * np.sin(b_), np.cos(th), np.sin(th) * np.cos(b_))), d * f))
            t_ = tuple(np.cross(e, (0, 1, 0))); g.locke('Head', P_, c if (i + L_) % 3 else c2, flach=.52, seite=t_, welle=.10, dreh=14 * np.sin(i * 2.1), wurzel=.80, spitze=1.0); (L_ and i % 2) or feine(g, 'Head', P_, farbe(c, 1.10), 1, .16, .6, t_)
    return g


def langhaar(w, c, l=.62, n=13, r=.226, breit=1.0, c2=None, kn=('Head', 'Haar1', 'Haar2'), y=.05, spitz=.25, von=78, bis=282):
    """Langes, leicht gewelltes Haar über den Rücken, federnd an zwei Knochen."""
    H = w.H; g = haargruppe(w, 'haar'); c2 = c2 or farbe(c, .8); n = int(n * 1.3); w.langes_haar = True; M_ = V3(0, .045, -.022); R = V3(.232, .222, .226) + .006; oben = lambda th, b, h: M_ + (R + h) * V3(np.sin(th) * np.sin(b), np.cos(th), np.sin(th) * np.cos(b))
    if 'Haar1' not in w.P: w.knochen('Haar1', 'Head', H(0, -.14, -.215)[:3], (150, 9, .8)); w.knochen('Haar2', 'Haar1', H(0, -.14 - l * .42, -.27)[:3], (110, 7, .8)); w.spitze['Haar2'] = V3(0, -l * .45, -.02) * w.kk
    K = [kn[0], kn[0], kn[1], kn[1], kn[2], kn[2]]
    for L_ in range(3):
        for i in range(n):
            a = np.radians(von + (bis - von) * (i + .5 * (L_ % 2)) / (n - .5)); e = V3(np.sin(a), 0, np.cos(a)); o = e * (r - .004 + .010 * L_); l_ = l * (1.03 - .15 * L_) * (1 + .08 * np.sin(i * 2.7 + L_)) * (1 - .22 * abs(np.sin(a)) ** 3); hin = maske(np.array([-e[2]]), -.2, .6)[0]; d = (.0400, .0300, .0245)[L_]; t = tuple(np.cross(e, (0, 1, 0))); q = V3(*t) * .012 * np.sin(i * 1.7 + 2 * L_)
            P_ = [H(*(o * .86 + V3(0, y + .12, -.01)), d * .45), H(*(o + V3(0, y, 0)), d), H(*(V3(o[0] * 1.02, y - l_ * .22, o[2] - .014 * hin) + q * .5), d * 1.10), H(*(V3(o[0] * 1.01 * breit, y - l_ * .46, o[2] - .040 * hin) - q), d * 1.05), H(*(V3(o[0] * (.98 - .1 * spitz) * breit, y - l_ * .70, o[2] - .058 * hin) + q), d * .85), H(*(V3(o[0] * (.92 - spitz) * breit, y - l_, o[2] - .066 * hin) - q * 1.4), .0014)]
            K_ = K
            if L_: P_ = [H(*oben(.16, a, .004), d * .40), H(*oben(.58, a + .05 * np.sin(i), .007 * L_), d * .85), H(*oben(1.05, a, .010 * L_), d)] + P_[1:]; K_ = ['Head'] * 3 + K
            g.locke(K_, P_, c if (i + L_) % 3 else c2, flach=(.40, .56, .62)[L_], n=(None, 18, 18)[L_], seite=t, welle=(.12, .24, .28)[L_], dreh=(8, 24, 30)[L_] * np.sin(i * 1.3 + L_), spitze=1.14); L_ and feine(g, K_, P_, farbe(c, 1.10), 1, .13, .7, t)
    return g


def ohrring(w, x, y, z, l=.05):
    for s in (1, -1): q = V3(*w.H(s * x, y, z)[:3]); w.teil(rohr([q, q - V3(0, l * .5, 0)], .0028, 5 / S.q, 'metall', w.p['MH']), 'Head'); w.edel('Head', q - V3(0, l * .95, 0), (0, 0, 1), (0, 1, 0), .013, .022, .010); w.edel('Head', q - V3(0, l * .95, 0), (0, 0, -1), (0, 1, 0), .013, .022, .010)


def _falten(w, P, C):
    q = (P - w.C0) / w.kk; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    for a in (.118, .140): C = misch(C, C * .72, .45 * maske(np.abs(y - a - .010 * np.cos(x * 22)), .005, .001) * maske(x, .12, .07) * maske(z, .1, .16))
    for d in (-.10, .06, .22): u = x - .162; v = y - .004 - u * d * 4; C = misch(C, C * .72, .50 * maske(np.abs(v), .0042, .001) * maske(u, .0, .008) * maske(u, .046, .028) * maske(z, .04, .1))
    return C


# ------------------------------------------------------------------ Gegenstände: Stabköpfe und Schwebendes
def sternenstab(w, s, ax):
    """Goldener Krummstab, darin schwebt ein leuchtender Stern."""
    p = w.p; x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); R = .125; c = s + ax * (R + .02); w.knochen('Stern', 'Staff', c); L = [s - ax * .02] + [c - ax * cos(a) * R + x * sin(a) * R for a in np.radians(np.linspace(8, 292, 25))]; e = L[-1]
    w.teil(rohr(spline(a3(L), 3), lambda t: .021 * (1 - .55 * t), 12 / S.q, 'metall', p['M']), 'Staff'); w.teil(rohr([c - ax * cos(a) * (R + .001) + x * sin(a) * (R + .001) + z * .018 * cos(a * 9) + (-ax * cos(a) + x * sin(a)) * .018 * sin(a * 9) for a in np.radians(np.linspace(10, 285, 120))], .0045, 5 / S.q, 'metall', p['MH']), 'Staff')
    w.teil(kugelteil(e, .026, p['M'], 12, 'metall'), 'Staff'); w.teil(dorn(c + ax * R, c + ax * (R + .11), .024, p['M'], p['MH'], n=8, seg=5, stoff='metall'), 'Staff'); [w.teil(blatt3(s, ax * .7 + x * sg, z, .10, .05, p['M'], p['MH'], 'spitz', 4, .25, .2, .08, 'metall'), 'Staff', rund=False) for sg in (1, -1)]
    A = np.stack([x, ax, z], 1); [w.teil(_stern3(.088, .034, 5, p['GH']).mat(A * [1, 1, k]).t(*c), 'Stern', glut=leucht(w), rund=False) for k in (1, -1)]
    w.teil(rohr([c + (x * cos(a) + z * sin(a) * .9 + ax * .25 * sin(a)) * .108 for a in np.linspace(0, TAU, 40)[:-1]], .0036, 5 / S.q, 'metall', p['MH'], geschlossen=True), 'Stern')


from figur import _stern3, _schulter
def bahnring(w, c, r, neig=(0, .25, 1), stern=True, kn='Bahn'):
    """Umlaufbahn mit kleinem Stern um den schwebenden Gegenstand."""
    p = w.p; b, o, u = achsen(neig); A = np.stack([o, u, b], 1); w.knochen(kn, 'Spell', c); w.teil(rohr([c + (o * cos(a) + b * sin(a) * .95 + u * .35 * sin(a)) * r for a in np.linspace(0, TAU, 48)[:-1]], .0034, 5 / S.q, 'metall', p['MH'], geschlossen=True), kn); q = c + o * r
    if stern: [w.teil(_stern3(.030, .012, 4, p['GH']).mat(A * [1, 1, k]).t(*q), kn, glut=leucht(w), rund=False) for k in (1, -1)]
    q = c - o * r; w.teil(kugelteil(q, .011, p['MH'], 8, 'metall'), kn)


def linse(w, c, r=.088, neig=(0, .25, 1), zacken=True):
    """Schwebende Linse im goldenen Ring mit Umlaufstern."""
    p = w.p; b, o, u = achsen(neig); A = np.stack([o, u, b], 1); gl = lambda P, N, C: lin(p['G']) * np.clip(.15 + .75 * C.mean(1, keepdims=True), 0, 1)
    w.teil(dreh([(r * .84, -.012), (r * 1.10, -.014), (r * 1.20, -.004), (r * 1.20, .006), (r * 1.10, .015), (r * .84, .012)][::-1], 36, 'metall', p['M'], hart=40).r(90, 0, 0).mat(A).t(*c), 'Spell'); w.teil(kugelteil((0, 0, 0), (r * .88, r * .88, .030), p['GH'], 26).mat(A).t(*c), 'Spell', _linse(w, c, A, r), gl)
    for i in range(8): a = i * TAU / 8; e = o * cos(a) + u * sin(a); w.teil(kugelteil(c + e * r * 1.17, .011, p['MH'], 8, 'metall'), 'Spell') if i % 2 else w.teil(dorn(c + e * r * 1.14, c + e * r * 1.48, .016, p['M'], p['MH'], n=6, seg=3, stoff='metall'), 'Spell')
    bahnring(w, c, r * 1.62, neig)


def _linse(w, c, A, r):
    def f(P, N, C): q = (P - c) @ A; a = np.arctan2(q[:, 1], q[:, 0]); d = np.hypot(q[:, 0], q[:, 1]) / r; n = S3.nz(P * 1.0, 26, 4, 3); K = lin(w.p['G']) * (1 - d ** 2 * .6)[:, None] + lin(w.p['GH']) * (.9 * maske(np.abs(sin(a * 2 + d * 7 + n)), .35, .0) * maske(d, .95, .5) + maske(d, .28, .05))[:, None]; return np.clip(K, 0, 1)
    return f


def krallenstab(w, s, ax, n=3, c0='#3a1c1c', c1='#7a3a28', l=.24, r=.030, weit=.095, stoff='rinde'):
    """Geschwungene Krallen, die etwas umschließen; gibt die Mitte zurück."""
    p = w.p; x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); w.teil(dreh(spline([(.0, -.02), (.026, -.01), (.040, .02), (.030, .05), (.034, .07), (.0, .08)], 3)[::-1], 14, 'metall', p['M']).mat(np.stack([x, ax, z], 1)).t(*s), 'Staff')
    for i in range(n): a = i * TAU / n + .5; e = x * cos(a) + z * sin(a); L = [s + ax * .03, s + ax * .07 + e * weit * .75, s + ax * l * .55 + e * weit * 1.15, s + ax * l * .85 + e * weit * .85, s + ax * l * 1.05 + e * weit * .30]; w.teil(rohr(spline(a3(L), 5), lambda t: r * (1 - t) ** .75 * .72 + .003, 9 / S.q, stoff, c1), 'Staff', lambda P, N, C, s=s: C * rampe((c0, c1, c1, '#ffffff' if stoff == 'metall' else c1), np.clip((P - s) @ ax / (l * 1.05), 0, 1))); w.teil(dorn(L[2], L[2] + e * .055 + ax * .03, r * .55, c1, p['MH'], n=6, seg=3, stoff='metall'), 'Staff')
    return s + ax * l * .55


def flammen(w, c, kn, hoch=.17, r=.055, n=7, auf=(0, 1, 0), seed=0):
    """Flamme aus ineinander gedrehten Zungen, innen hell."""
    p = w.p; auf = norm(a3(auf)); x = norm(np.cross(auf, V3(.2, .1, 1))); z = np.cross(x, auf); g0, g1 = lin(p['G']), lin(p['GH']); aus = lin(p['L'])
    for i in range(n):
        a = i * 2.4 + seed; m = i == 0; e = x * cos(a) + z * sin(a); R = 0 if m else r * .62; l = hoch * (1.25 if m else .55 + .40 * ((i * 7) % 5) / 5); q = np.cross(auf, e); L = [c - auf * r * .55 + e * R * .3, c + e * R + auf * l * .22, c + e * R * 1.05 + q * r * .35 + auf * l * .55, c + e * R * .45 + q * r * .10 + auf * l]
        f = lambda P, N, C, l=l: C * 0 + np.where(np.clip((P - c) @ auf / l, 0, 1)[:, None] < .22, g1 + (g0 - g1) * np.clip((P - c) @ auf / l / .22 + .35, 0, 1)[:, None], g0 + (aus - g0) * np.clip(((P - c) @ auf / l - .22) / .55, 0, 1)[:, None]); w.teil(rohr(spline(a3(L), 5), lambda t: r * (.80 if m else .56) * np.sin(np.pi * min(1, t * .86 + .14)) ** .8 * (1 - .55 * t) + .001, 8 / S.q, 'weiss', '#ffffff', streu=0), kn, f, lambda P, N, C, f=f: np.clip(f(P, N, C) * .92, 0, 1))


def kristallstab(w, s, ax):
    p = w.p; x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); w.teil(dreh(spline([(.0, -.02), (.030, -.01), (.046, .03), (.034, .06), (.0, .07)], 3)[::-1], 8, 'metall', p['M']).mat(np.stack([x, ax, z], 1)).t(*s), 'Staff'); w.knochen('Stern', 'Staff', s + ax * .17)
    w.teil(kris(s + ax * .02, s + ax * .36, .058, 6, p['G'], '#ffffff', .52, .45), 'Staff', glut=leucht(w, .75), rund=False)
    for i in range(6): a = i * TAU / 6 + .3; e = x * cos(a) + z * sin(a); l = .22 if i % 2 else .16; w.teil(kris(s + ax * .035 + e * .022, s + ax * (.03 + l * .86) + e * l * .55, .027, 6, p['L'], '#ffffff', .5, .5), 'Staff', glut=leucht(w, .45), rund=False)
    [w.teil(_flocke(w, .058, .010).mat(np.stack([x, ax, z * k], 1)).t(*(s + ax * .17 + z * .085 * k)), 'Stern', glut=leucht(w, .5), rund=False) for k in (1, -1)]


def _flocke(w, r, d):
    m = None
    for i in range(6):
        a = i * TAU / 6; e = V3(cos(a), sin(a), 0); q = V3(-sin(a), cos(a), 0); T = [rohr([e * .0, e * r], .0042, 5 / S.q, 'metall', w.p['MH'])] + [rohr([e * r * .55, e * r * .85 + q * g_ * r * .28], .0034, 5 / S.q, 'metall', w.p['MH']) for g_ in (1, -1)]
        for t in T: m = t if m is None else m + t
    return m


def schwebkristall(w, c, r=.052, h=.21, splitter=5, schlank=1.0):
    """Schwebender Kristall mit kreisenden Splittern."""
    p = w.p; w.teil(kris(c - V3(0, h * .5, 0), c + V3(0, h * .5, 0), r, 6, p['G'], '#ffffff', .55, .02), 'Spell', glut=leucht(w, .85), rund=False); w.knochen('Bahn', 'Spell', c); [w.teil(reif(c + V3(0, y, 0), (0, 1, 0), r * q, .010, .006, p['MH'], 18), 'Spell') for y, q in ((-h * .10, .92), (h * .12, .93))]
    for i in range(splitter): a = i * TAU / splitter; q = c + V3(cos(a) * r * 2.0, .035 * sin(a * 2) , sin(a) * r * 2.0); l = .058 + .018 * (i % 2); w.teil(kris(q - V3(0, l / 2, 0), q + V3(0, l / 2, 0), .013, 5, p['M'] if i % 2 else p['G'], p['MH'] if i % 2 else '#ffffff', .5, .02), 'Bahn', glut=None if i % 2 else leucht(w, .8), rund=False)


# ------------------------------------------------------------------ Aldren
@wesen('Aldren', 'Aldren, der Sternenmagier', 'Magier')
def aldren(p=PAL['Saphir']):
    w = Magier('Aldren', 'Aldren, der Sternenmagier', p); hand(w); HA, HW = '#eab08a', '#eceaf0'
    koerper(w, taille=1.02, bauch=.62, rocklang=.22, muster='stern', hand=HA)
    g = kopf(w, HA, 1.0, nase='knolle', nr=.98, iris='#3f8fe8', mund=.012, braue=HW, bd=1.35, bw=8, bh=.010, wk=.50, offen=.95)
    g.malen.append(lambda P, C, N, g: _falten(w, P, C)); haarkranz(w, HW, y=-.015, l=.17, n=19, r=.225, dick=.036, hoch=.17); bart(w, HW, .50, 1.02, .42, n=21)
    spitzhut(w, y=.128, krempe=.175, hoch=.50, knick=(.13, .06, -.17), kipp=-11, band=p['B']); s, ax, q = schaft(w, oben=.80, unten=.84); sternenstab(w, s, ax); linse(w, w.P['Spell'])
    kopfschmuck(w); FB.bewegungen(w); return w


# ------------------------------------------------------------------ Kael
@wesen('Kael', 'Kael, der Glutrufer', 'Magier')
def kael(p=PAL['Glut']):
    w = Magier('Kael', 'Kael, der Glutrufer', p); hand(w); HA = '#a8543a'; H = lambda *a: w.H(*a)
    koerper(w, taille=1.08, brust=.0, rocklang=.34, rockweit=1.02, umhang=.30, muster='flamme', hand=farbe(HA, .8), stiefel='#4a2622')
    kopf(w, HA, 1.0, breit=1.04, kinn=1.1, nase='kraft', ohr=.62, iris='#ffb020', mund=.014, braue='#2a1414', bd=1.5, bw=-9, bh=.006, wk=.22, wange='#d8502a', lippe='#7a2c22', schatten='#5a2018', leucht=.8, muster=lambda q, C, N: misch(C, p['L'], .8 * maske(np.abs(np.abs(q[:, 0]) - .118 - .25 * (q[:, 1] + .07)), .0065, .004) * maske(np.abs(q[:, 1] + .062), .034, .026) * maske(q[:, 2], .08, .12)))
    haarkappe(w, '#2a1618', vorn=.08, dick=.028); haarkranz(w, '#2a1618', y=.0, l=.15, n=15, r=.226, dick=.032, von=78, bis=282, hoch=.14)
    # Flammenhaar
    g = w.g('lohe', 'fell', anteil=.8, vox=.009, k=.014, amp=.9, mass=.8, saum=.2); w.knochen('Haar1', 'Head', H(0, .24, -.03)[:3], (300, 14, 0)); w.knochen('Haar2', 'Haar1', H(0, .37, -.08)[:3], (190, 9, 0)); w.spitze['Haar2'] = V3(0, .17, -.08); r = np.random.default_rng(4)
    for j in range(5):
        for i in range(7):
            x = (i - 3) / 3 * (.150 - .012 * j); z = .135 - .085 * j; l = (.27 - .035 * abs(j - 1.5)) * (1 - .42 * abs(i - 3) / 3) * r.uniform(.82, 1.12); y0 = .045 + np.sqrt(max(0, 1 - (x / .245) ** 2 - ((z + .022) / .24) ** 2)) * .215; dx = x * 1.5 + r.uniform(-.03, .03)
            straehne(g, ['Head', 'Haar1', 'Haar2'], [H(x, y0 - .025, z, .036), H(x * 1.12 + r.uniform(-.01, .01), y0 + l * .34, z - .012, .040), H(dx * .92, y0 + l * .72, z - .060, .026), H(dx * .74, y0 + l * 1.05, z - .115, .004)], p['L'] if (i + j) % 2 else p['A'], .012, 1, .8)
    y1 = w.C0[1] + .20
    g.malen.append(lambda P, C, N, g: misch(misch(C, p['G'], .85 * maske(P[:, 1], y1 + .08, y1 + .26)), p['GH'], .8 * maske(P[:, 1], y1 + .20, y1 + .36))); g.glut = lambda P, N, C, g=None: lin(p['G']) * (.10 + .75 * maske(P[:, 1], y1, y1 + .26))[:, None] * np.clip(C.mean(1, keepdims=True) * 1.7, 0, 1)
    # Hörner mit Goldringen
    for s in (1, -1):
        L = [w.H(s * .185, .115, .020), w.H(s * .285, .160, .030), w.H(s * .355, .255, .030), w.H(s * .345, .365, .055), w.H(s * .285, .430, .085)]; h = w.g('horn', 'knochen', anteil=.8, vox=.009, k=.012, amp=1.0, mass=.7); h.kette('Head', [(*q, r_) for q, r_ in zip(L, (.062, .056, .044, .028, .005))], '#3a2020'); w.teil(reif(a3(L[1]), a3(L[2]) - a3(L[0]), .056, .030, .010, p['M'], 20), 'Head'); w.teil(reif(a3(L[2]) * .55 + a3(L[3]) * .45, a3(L[3]) - a3(L[2]), .040, .018, .008, p['M'], 18), 'Head')
    h.malen.append(lambda P, C, N, g: C * rampe(('#6a4038', '#a87a5a', '#f0d8a8', '#fff4d8'), np.clip((P[:, 1] - w.C0[1] - .12) / .30, 0, 1)) * 2.2); h.fein = lambda P, g: (.0045 * np.sin(np.linalg.norm(P - w.C0, axis=1) * 190), (1 + .16 * np.sin(np.linalg.norm(P - w.C0, axis=1) * 190))[:, None])
    # Kinnbart
    b = haargruppe(w, 'bart'); w.knochen('Bart', 'Kiefer', H(0, -.18, .14)[:3], (190, 11, .6)); w.spitze['Bart'] = V3(0, -.12, 0)
    for i in range(7): u = (i - 3) / 3; straehne(b, ['Kiefer', 'Bart'], [H(u * .060, -.158 + .012 * u * u, .165 - .02 * abs(u), .017), H(u * .046, -.215, .182 - .02 * abs(u), .018), H(u * .008, -.315 + .05 * abs(u), .165, .003)], '#2a1618' if i % 2 else '#3a1e1c', .006)
    for s in (1, -1): straehne(b, 'Head', [H(s * .010, -.076, .214, .010), H(s * .052, -.092, .198, .012), H(s * .088, -.132, .160, .004)], '#2a1618', .005)
    # Dorniger Schulterkranz
    for s in (1, -1):
        for j, (a, l) in enumerate(((20, .13), (48, .17), (78, .20), (108, .18), (138, .14))): t = np.radians(a); q = V3(s * (.16 + .125 * np.sin(t)) * w.breit, w.P['Arm1'][1] + .055, .13 * np.cos(t)); w.teil(dorn(q, q + V3(s * np.sin(t), .55, np.cos(t) * .8) * l, .036, '#3a1a1c', p['L'], (0, .05, 0), 6, 5, 'metall'), lambda P: _schulter(w, P), glut=lambda P, N, C: lin(p['G']) * maske(C[:, 0], .35, .9)[:, None] * .5)
    s, ax, q = schaft(w, oben=.80, unten=.84, c='#4a2a26'); c = krallenstab(w, s, ax, 3, '#2e1616', '#5a2a22'); w.knochen('Flamme', 'Staff', c); flammen(w, c - ax * .02, 'Flamme', .24, .060, 8, ax, 1); w.knochen('Flamme2', 'Spell', w.P['Spell'] - V3(0, .06, 0)); flammen(w, w.P['Spell'] - V3(0, .035, 0), 'Flamme2', .20, .072, 9); [w.teil(kugelteil(w.P['Spell'] + V3(cos(a) * .10, .06 + .05 * sin(a * 2), sin(a) * .10), .010, p['GH'], 7), 'Spell', glut=p['G']) for a in np.arange(5) * TAU / 5]
    kopfschmuck(w, .235, .02, -.10); FB.bewegungen(w); return w


# ------------------------------------------------------------------ Niva
@wesen('Niva', 'Niva, die Frostweberin', 'Magier')
def niva(p=PAL['Eisblau']):
    w = Magier('Niva', 'Niva, die Frostweberin', p); hand(w); HA, HW = '#f6d2c2', '#f0f0fa'; H = lambda *a: w.H(*a)
    koerper(w, taille=.88, brust=.72, rocklang=.22, rockweit=1.06, umhang=.20, muster='flocke', hand=farbe(p['D'], 1.1), stiefel='#4a4470')
    kopf(w, HA, .98, breit=.90, kinn=.70, nase='stups', ohr=1.0, iris='#4aa8e8', auge=1.06, offen=.86, mb=.80, mund=.021, braue='#c8c4dc', bd=.62, bw=9, bh=.012, wimpern=True, wk=.42, wange='#f07a88', lippe='#d8607a', hals=.070, lidc='#d8b0c8', schatten='#a06070')
    langhaar(w, HW, .74, c2='#c4c8e4'); g = haarkappe(w, HW, vorn=.06, c2='#d0d2ec')
    for s in (1, -1):   # Strähnen vor den Schultern
        for j in range(3): x = .196 + .016 * j; straehne(g, ['Head', 'Head', 'Head'], [H(s * .13, .20, .115 - .03 * j, .026), H(s * x, .06, .120 - .045 * j, .032), H(s * (x + .012), -.16, .130 - .045 * j, .031), H(s * (x - .015), -.42 + .05 * j, .165 - .05 * j, .005)], HW if j % 2 else '#d8daf0', .010, 1, .62)
    # Eiskrone
    w.teil(reif(H(0, .150, -.015)[:3], (0, 1, -.12), .222 * w.kk, .030, .010, p['M'], 40, 1.0), 'Head')
    for i in range(15): a = np.radians(-112 + 224 * i / 14); l = .20 * (1 - .52 * abs(i - 7) / 7) * (1 if i % 2 else .74); e = V3(np.sin(a), 0, np.cos(a)); q = V3(*H(*(e * .222 + V3(0, .158, -.02)))[:3]); w.teil(kris(q, q + (e * .26 + V3(0, 1, 0)) * l, .030 if i % 2 else .023, 6, p['G'], '#ffffff', .45, .8), 'Head', glut=leucht(w, .45), rund=False)
    w.edel('Head', H(0, .162, .222)[:3], (0, .1, 1), (0, 1, 0), .024, .034, .016); ohrring(w, .262, -.045, -.004)
    # Pelzkragen
    f = w.g('pelz', 'fell', anteil=.8, vox=.010, k=.012, amp=2.2, mass=.7, saum=.15); yk = w.P['Head'][1]
    for i in range(20): a = i * TAU / 20; e = V3(np.sin(a), 0, np.cos(a)); f.kette('Body', [(*(e * .115 + V3(0, yk + .012, 0)), .034), (*(e * [.185, 1, .165] + V3(0, yk - .015, 0)), .042), (*(e * [.225, 1, .205] + V3(0, yk - .055, 0)), .010)], '#f4f4fc' if i % 2 else '#d8dcf0', k=.012)
    s, ax, q = schaft(w, oben=.80, unten=.84, c='#4a4c8c'); kristallstab(w, s, ax); schwebkristall(w, w.P['Spell'])
    kopfschmuck(w, .232, .03, -.09); FB.bewegungen(w); return w


# ------------------------------------------------------------------ Sylva
@wesen('Sylva', 'Sylva, die Waldhüterin', 'Magier')
def sylva(p=PAL['Jade']):
    w = Magier('Sylva', 'Sylva, die Waldhüterin', p); hand(w); HA, HR = '#b4734a', '#7a3420'; H = lambda *a: w.H(*a)
    koerper(w, taille=.90, brust=.70, rocklang=.34, rockweit=1.0, umhang=.26, muster='blatt', hand=HA, stiefel='#6a4028')
    kopf(w, HA, .98, breit=.90, kinn=.70, nase='stups', nr=1.1, ohr=1.15, iris='#58c070', auge=1.05, offen=.86, mb=.80, mund=.022, braue='#5a2616', bd=.85, bw=7, bh=.010, wimpern=True, wk=.35, wange='#e06a4a', lippe='#a84a3a', hals=.072, schatten='#6a3422', muster=lambda q, C, N: misch(C, p['L'], .75 * maske(np.abs(np.linalg.norm(np.stack([np.abs(q[:, 0]) - .125, (q[:, 1] + .052) * 1.6], 1), axis=1) - .020), .0045, .002) * maske(q[:, 2], .06, .1)))
    haarkappe(w, HR, vorn=.13, scheitel=.04); haarkranz(w, HR, y=.0, l=.22, n=15, r=.230, von=80, bis=280, dick=.034, hoch=.14)
    g = haargruppe(w, 'haar'); w.knochen('Haar1', 'Head', H(.20, -.12, .10)[:3], (170, 10, .8)); w.knochen('Haar2', 'Haar1', H(.215, -.34, .155)[:3], (130, 8, .8)); w.spitze['Haar2'] = V3(0, -.22, 0)
    zopf(g, ['Head', 'Haar1', 'Haar1', 'Haar2', 'Haar2'], [H(.185, .06, .080)[:3], H(.222, -.08, .115)[:3], H(.225, -.24, .175)[:3], H(.205, -.42, .200)[:3], H(.190, -.56, .195)[:3]], .038, HR); q = V3(*H(.190, -.57, .195)[:3]); w.teil(reif(q, (0, 1, 0), .022, .030, .008, p['M'], 14), 'Haar2'); [g.kette('Haar2', [(*(q + V3(x * .3, -.01, z * .3)), .014), (*(q + V3(x, -.10, z)), .004)], HR, k=.006) for x, z in ((-.02, 0), (.02, .01), (0, .02), (0, -.02))]
    # Geweih mit Blättern
    h = w.g('horn', 'rinde', anteil=.7, vox=.009, k=.012, amp=.8, mass=.5)
    for s in (1, -1):
        L = [H(s * .115, .195, .01), H(s * .185, .300, .0), H(s * .285, .375, -.01), H(s * .335, .480, .01)]; h.kette('Head', [(*q, r_) for q, r_ in zip(L, (.036, .030, .024, .008))], '#8a5a34')
        for a, b, r_ in ((L[1], H(s * .150, .420, .03), .019), (L[2], H(s * .385, .395, .06), .018), (L[2], H(s * .270, .500, -.03), .016)): h.kette('Head', [(*a, r_), (*((a3(a) + a3(b)) / 2 + V3(s * .012, .01, .01)), r_ * .8), (*b, .005)], '#a87a48')
        for q, d, l in ((L[1], (s * .8, -.1, .6), .11), (L[2], (s * 1, .0, .3), .13), (L[2], (s * .3, .3, .9), .10), (L[0], (s * .9, -.2, .5), .12), (H(s * .335, .47, .01), (s * .6, .7, .3), .09), (H(s * .270, .49, -.03), (-s * .3, .8, .4), .08)): w.teil(blatt3(a3(q), d, (0, .6, .8), l, l * .55, p['D'], p['L'], 'spitz', 6, .25, .35, .05), 'Head', rund=False)
    h.malen.append(lambda P, C, N, g: misch(C, '#ecd8a4', .85 * maske(P[:, 1], w.C0[1] + .36, w.C0[1] + .48)))
    # Blätterkrone
    for L_, (y, l, n) in enumerate(((.150, .13, 15), (.165, .16, 11))):
        for i in range(n): a = np.radians(-125 + 250 * i / (n - 1)); e = V3(np.sin(a), 0, np.cos(a)); q = V3(*H(*(e * (.226 + .008 * L_) + V3(0, y - .02, -.02)))[:3]); w.teil(blatt3(q, e * .45 + V3(0, 1, 0), e, l * (1 - .3 * abs(np.sin(a / 2))), .072, p['D'], p['L'] if (i + L_) % 2 else p['A'], 'spitz', 6, .25, -.15, .05), 'Head', rund=False)
    w.edel('Head', H(0, .165, .235)[:3], (0, .15, 1), (0, 1, 0), .026, .040, .016); ohrring(w, .268, -.050, -.004)
    for s in (1, -1):   # Schulterblätter
        for j in range(9): a = np.radians(10 + 20 * j); q = V3(s * (.175 + .11 * np.sin(a)) * w.breit, w.P['Arm1'][1] + .075 - .012 * (j % 2), .13 * np.cos(a)); w.teil(blatt3(q, (s * np.sin(a), -.35, np.cos(a) * .8), (s * .4, 1, .3), .17 if j % 2 else .20, .10, p['D'], ('#e8942c' if j % 4 == 1 else p['L']) if j % 2 else p['A'], 'spitz', 7, .25, .5, .05), lambda P: _schulter(w, P), rund=False)
    s, ax, q = schaft(w, oben=.78, unten=.84, c='#7a5030', stoff='rinde', krumm=.010); c = krallenstab(w, s, ax, 4, '#5a3820', '#9a6a3a', .30, .034, .085); w.knochen('Stern', 'Staff', c); w.teil(kris(c - ax * .10, c + ax * .11, .050, 6, p['G'], '#ffffff', .55, .02), 'Stern', glut=leucht(w, .9), rund=False); x = norm(np.cross(ax, V3(0, 0, 1)))
    [w.teil(blatt3(s + ax * y, x * sg + ax * .5 + V3(0, 0, z), (0, .3, 1), l, l * .5, p['D'], p['L'], 'spitz', 6, .25, .3, .05), 'Staff', rund=False) for y, sg, z, l in ((.03, 1, .3, .13), (.02, -1, .2, .14), (.24, 1, -.2, .10), (.22, -1, .3, .09), (-.12, 1, .4, .09))]
    schwebkristall(w, w.P['Spell']); [w.teil(blatt3(w.P['Spell'] + V3(0, -.075, 0), (cos(a), .35, sin(a)), (0, 1, 0), .12, .055, p['D'], p['L'], 'spitz', 6, .25, -.3, .05), 'Spell', rund=False) for a in np.arange(5) * TAU / 5]
    kopfschmuck(w, .234, .04, -.09); FB.bewegungen(w); return w


# ------------------------------------------------------------------ Vesper
@wesen('Vesper', 'Vesper, die Mondhexe', 'Magier')
def vesper(p=PAL['Amethyst']):
    w = Magier('Vesper', 'Vesper, die Mondhexe', p); hand(w); HA, HR = '#9a5c3e', '#2e1c2e'; H = lambda *a: w.H(*a)
    koerper(w, taille=.88, brust=.74, rocklang=.24, rockweit=1.05, umhang=.22, muster='mond', hand=HA, stiefel='#4a2c4a')
    kopf(w, HA, .98, breit=.90, kinn=.70, nase='stups', nr=1.05, ohr=.95, iris='#c868e8', auge=1.06, offen=.86, mb=.80, mund=.021, braue='#22121e', bd=.75, bw=4, bh=.010, wimpern=True, wk=.30, wange='#d85a5a', lippe='#a83a5a', hals=.070, lidc=farbe(p['A'], .75), schatten='#5a2a24')
    haarkappe(w, HR, vorn=.24, c2='#442a48', scheitel=-.05); haarkranz(w, HR, y=-.0, l=.26, n=15, r=.230, von=76, bis=284, dick=.034, hoch=.14, c2='#442a48')
    g = haargruppe(w, 'haar'); w.knochen('Haar1', 'Head', H(-.20, -.12, .10)[:3], (170, 10, .8)); w.knochen('Haar2', 'Haar1', H(-.215, -.36, .150)[:3], (130, 8, .8)); w.spitze['Haar2'] = V3(0, -.24, 0)
    zopf(g, ['Head', 'Haar1', 'Haar1', 'Haar2', 'Haar2'], [H(-.185, .06, .080)[:3], H(-.222, -.08, .115)[:3], H(-.225, -.26, .170)[:3], H(-.205, -.46, .190)[:3], H(-.190, -.62, .180)[:3]], .038, HR, '#442a48'); q = V3(*H(-.190, -.63, .180)[:3]); w.teil(reif(q, (0, 1, 0), .022, .030, .008, p['M'], 14), 'Haar2'); [g.kette('Haar2', [(*(q + V3(x * .3, -.01, z * .3)), .014), (*(q + V3(x, -.10, z)), .004)], HR, k=.006) for x, z in ((-.02, 0), (.02, .01), (0, .02), (0, -.02))]
    ohrring(w, .258, -.045, -.004); spitzhut(w, y=.130, krempe=.205, hoch=.50, knick=(-.15, .02, -.15), kipp=-11, band=p['B'], spitz_anh=False)
    e = w.hutspitze - V3(0, .062, 0); [w.teil(platte(mond2d(.046, .45, 18), .012, .004, 'metall', p['MH']).r(0, 0, 20).t(*(e + V3(0, 0, z))), 'Hut2', rund=False) for z in (0,)]; [w.teil(_stern3(.024, .010, 4, p['GH']).mat(np.diag([1, 1, k])).t(*(e + V3(.012, .0, 0))), 'Hut2', glut=leucht(w), rund=False) for k in (1, -1)]
    for j, (a, l, c0, c1) in enumerate(((30, .30, p['B'], p['L']), (48, .27, p['A'], p['MH']), (66, .22, p['M'], p['MH']))): t = np.radians(a); w.teil(blatt3(w.hx(.195, .055, .10 - .04 * j), (np.sin(t), np.cos(t), -.35), (-.3, .2, 1), l, .080, c0, c1, 'lanze', 9, .2, .25, .04, 'halm', zick=.08), 'Head', rund=False)
    # Mieder mit Schnürung
    hy, T = w.P['Body'][1], w.P['Arm1'][1] - w.P['Body'][1]
    for j in range(4): y = hy + T * (.24 + .115 * j); z = .150 + .012 * j; [w.zier([(-s_ * .042, y, z), (0, y + .022, z + .016), (s_ * .042, y + .045, z + .002)], .0045, 'Body', p['MH']) for s_ in (1, -1)]
    s, ax, q = schaft(w, oben=.42, unten=.40, r=.020, c='#6a3a2a'); x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); w.teil(dreh(spline([(.0, -.01), (.026, .0), (.034, .03), (.022, .06), (.030, .10), (.018, .15), (0, .16)], 3)[::-1], 14, 'metall', p['B']).mat(np.stack([x, ax, z], 1)).t(*s), 'Staff'); w.knochen('Stern', 'Staff', s + ax * .20); [w.teil(_stern3(.085, .026, 4, p['GH']).mat(np.stack([x, ax, z * k], 1)).t(*(s + ax * .20)), 'Stern', glut=leucht(w), rund=False) for k in (1, -1)]; [w.teil(platte(mond2d(.075, .30, 20), .012, .004, 'metall', p['MH']).r(0, 0, 90).mat(np.stack([x, ax, z], 1)).t(*(s + ax * .20)), 'Staff', rund=False)]
    zauberbuch(w, w.P['Spell'] + V3(0, .02, 0)); kopfschmuck(w); FB.bewegungen(w); return w


def zauberbuch(w, c):
    """Aufgeschlagenes schwebendes Buch mit leuchtenden Runen, eine Seite blättert."""
    p = w.p; A = rotm_(38, 0, 0); w.knochen('Seite', 'Spell', c + A @ V3(0, .012, 0))
    for s in (1, -1):
        def f(u, v, y0, l, b_): x = v * b_; return np.stack([s * x, y0 + .040 * np.sin(np.clip(x / .13, 0, 1) * 2.4) * .55 + .012 * x / .13, (u - .5) * l], -1)
        for y0, l, b_, st, c_, d in ((-.012, .205, .152, 'leder', p['A'], .008), (.004, .190, .140, 'seiten', '#f6e8c4', .016)):
            m, g_, uv = tuch(lambda u, v: f(u, v, y0, l, b_), lambda u, v: {'Spell': 1 + 0 * u}, 6, 10, d, st)
            def mal(P, N, C, uv=uv, st=st, c_=c_):
                u, v = uv(P).T; C = C * lin(c_)
                if st == 'seiten': ob = ((P - c) @ A)[:, 1] > -9; C = misch(C, p['A'], .85 * maske(np.abs(((u * 9) % 1) - .5), .20, .12) * maske(u, .14, .18) * maske(1 - u, .14, .18) * maske(v, .12, .18) * maske(1 - v, .10 + .25 * (np.floor(u * 9) % 3 == 1), .16 + .25 * (np.floor(u * 9) % 3 == 1)) * (S3.nz(P, 130, 3, 1) > -.25)); return C
                return misch(C, p['M'], maske(np.minimum(np.minimum(u, 1 - u), 1 - v), .06, .04))
            m = m.mat(A).t(*c); w.teil(m, 'Spell', lambda P, N, C, mal=mal: mal((P - c) @ A, N, C), rund=False)
    m, g_, uv = tuch(lambda u, v: np.stack([v * .132, .030 * np.sin(v * 2.6), (u - .5) * .184], -1), lambda u, v: {'Seite': 1 + 0 * u}, 5, 8, .003, 'seiten'); w.teil(m.mat(A).t(*(c + A @ V3(0, .014, 0))), 'Seite', lambda P, N, C: C * lin('#fbf0d4'), rund=False)
    w.knochen('Bahn', 'Spell', c + V3(0, .15, 0)); w.teil(kris(c + V3(0, .095, 0), c + V3(0, .215, 0), .030, 6, p['G'], '#ffffff', .5, .02), 'Bahn', glut=leucht(w), rund=False); [w.teil(kris(c + V3(cos(a) * .07, .125 + .02 * sin(a * 3), sin(a) * .07), c + V3(cos(a) * .07, .175 + .02 * sin(a * 3), sin(a) * .07), .009, 4, p['M'], p['MH'], .5, .02), 'Bahn', rund=False) for a in np.arange(4) * TAU / 4]


# ------------------------------------------------------------------ Naia
@wesen('Naia', 'Naia, die Flutsängerin', 'Magier')
def naia(p=PAL['Smaragd']):
    w = Magier('Naia', 'Naia, die Flutsängerin', p); hand(w); HA, HR = '#4fb4ac', '#12465e'; H = lambda *a: w.H(*a)
    def schuppen(q, C, N): z = S3.zellen(q, 42, 5); a = np.abs(q[:, 0]); m = maske(a, .13, .19) * .55 + .35 * maske(q[:, 1], .10, .16); C = misch(C, '#a4f0d8', m * maske(z[:, 0], .30, .12)); return misch(C, '#e8fff4', .95 * sum(maske(np.linalg.norm(np.stack([a - x, q[:, 1] - y], 1), axis=1), .0085, .005) for x, y in ((.110, -.055), (.138, -.045), (.126, -.075), (.155, -.062))) * maske(q[:, 2], .04, .08))
    koerper(w, taille=.88, brust=.72, rocklang=.30, rockweit=1.02, umhang=.24, muster='welle', hand=HA, stiefel='#1e4a5a')
    kopf(w, HA, .98, breit=.90, kinn=.70, nase='stups', ohr=0, iris='#38d8c8', auge=1.08, offen=.86, mb=.80, mund=.021, braue='#0e3648', bd=.72, bw=6, bh=.010, wimpern=True, wk=.40, wange='#e87a9a', lippe='#c8587a', hals=.070, schatten='#1e5a68', muster=schuppen)
    langhaar(w, HR, .66, c2='#1c7480'); g = haarkappe(w, HR, vorn=.05, c2='#1c7480')
    for s in (1, -1):
        for j in range(3): x = .198 + .014 * j; straehne(g, 'Head', [H(s * .13, .20, .105 - .03 * j, .026), H(s * x, .05, .110 - .045 * j, .032), H(s * (x + .018), -.15, .120 - .045 * j, .030), H(s * (x + .004), -.34 + .04 * j, .150 - .05 * j, .005)], HR if j % 2 else '#1c7480', .010, 1, .62)
        flosse(w, 'Head', [H(s * .205, .055, -.030)[:3], H(s * .212, -.075, -.020)[:3]], [(s * .95, .62, -.45), (s * 1, .28, -.42), (s * 1, -.05, -.40), (s * .9, -.35, -.36)], (.20, .19, .16, .12), p['A'], p['L'])
        flosse(w, f'Elbow{s}', [w.P[f'Elbow{s}'] + V3(s * .055, .045, -.055), w.P[f'Elbow{s}'] * .6 + (w.handR if s < 0 else w.handL) * .4 + V3(s * .055, .02, -.055)], [(s * .75, .5, -.8), (s * .7, .2, -.9), (s * .6, -.1, -.8)], (.15, .14, .10), p['A'], p['L'])
    flosse(w, 'Head', [H(0, .195, .130)[:3], H(0, .265, .020)[:3], H(0, .235, -.110)[:3], H(0, .130, -.215)[:3]], [(0, 1, .30), (0, 1, .02), (0, .95, -.30), (0, .80, -.62), (0, .5, -.9), (0, .15, -1)], (.13, .20, .23, .21, .17, .11), p['A'], p['L'])
    # Diadem mit Perlen
    f = lambda a, y: H(np.sin(a) * .234, y + .020 * np.cos(a * 2), np.cos(a) * .222 - .012)[:3]; T = np.radians(np.linspace(-95, 95, 31)); w.zier([f(a, .118) for a in T], .0085, 'Head', p['M']); [w.teil(kugelteil(f(a, .128), .011, '#f4ecff', 9), 'Head') for a in T[2:-2:3]]; w.edel('Head', H(0, .140, .222)[:3], (0, .1, 1), (0, 1, 0), .028, .034, .016); [w.teil(blatt3(H(s * .03, .140, .216)[:3], (s * 1, .35, -.1), (0, .1, 1), .095, .036, p['M'], p['MH'], 'spitz', 4, .2, -.2, .10, 'metall'), 'Head', rund=False) for s in (1, -1)]
    s, ax, q = schaft(w, oben=.76, unten=.84, c='#1e4a66'); x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); w.knochen('Stern', 'Staff', s + ax * .10)
    w.teil(dreh(spline([(.0, -.02), (.030, -.01), (.040, .03), (.026, .06), (0, .07)], 3)[::-1], 14, 'metall', p['M']).mat(np.stack([x, ax, z], 1)).t(*s), 'Staff')
    for k, L in enumerate(([s, s + ax * .20, s + ax * .30], [s + ax * .03, s + ax * .07 + x * .070, s + ax * .13 + x * .105, s + ax * .25 + x * .100], [s + ax * .03, s + ax * .07 - x * .070, s + ax * .13 - x * .105, s + ax * .25 - x * .100])):
        w.teil(rohr(spline(a3(L), 4), lambda t: .020 - .004 * t, 10 / S.q, 'metall', p['M']), 'Staff'); e = a3(L[-1]); w.teil(kris(e - ax * .015, e + ax * (.15 if not k else .11), .026, 4, p['G'], '#ffffff', .30, .7), 'Staff', glut=leucht(w, .6), rund=False); [w.teil(dorn(e + ax * .01, e - ax * .035 + x * sg * .042, .012, p['M'], p['MH'], n=6, seg=3, stoff='metall'), 'Staff') for sg in (1, -1)]
    w.teil(kugelteil(s + ax * .10 + z * .028, (.026, .026, .020), '#f4ecff', 14), 'Staff'); perle(w, w.P['Spell'])
    kopfschmuck(w, .238, .02, -.12); FB.bewegungen(w); return w


def flosse(w, kn, basis_, richt, laenge, c0, c1):
    """Flosse: Strahlen mit gespannter Haut dazwischen."""
    A = spline(a3(basis_), 6); n = len(richt); t = np.linspace(0, 1, n); P0 = np.stack([np.interp(t, np.linspace(0, 1, len(A)), A[:, j]) for j in range(3)], 1); D = norm(a3(richt)); L = np.array(laenge)
    def form(u, v): x = np.clip(v, 0, 1) * (n - 1); i = np.clip(x.astype(int), 0, n - 2); f = (x - i)[..., None]; q = P0[i] * (1 - f) + P0[i + 1] * f; d = D[i] * (1 - f) + D[i + 1] * f; l = (L[i][..., None] * (1 - f) + L[i + 1][..., None] * f) * (1 - .34 * np.sin(np.pi * f) ** 1.2); return q + d * l * u[..., None]
    m, g_, uv = tuch(form, lambda u, v: {kn: 1 + 0 * u}, 8, 6 * (n - 1), .006, 'blatt')
    def mal(P, N, C): u, v = uv(P).T; C = C * rampe((c0, c0, c1, '#e8fff4'), np.clip(u, 0, 1)); return misch(C, c0, .5 * maske(np.abs(((v * (n - 1)) * 3 % 1) - .5), .30, .48))
    w.teil(m, kn, mal, lambda P, N, C: lin(w.p['G']) * (.30 * maske(uv(P)[:, 0], .72, 1.0))[:, None], rund=False)
    for i in range(n): w.teil(rohr([P0[i] - D[i] * .015, P0[i] + D[i] * L[i] * .5, P0[i] + D[i] * L[i] * 1.04], lambda t: .0095 * (1 - .75 * t), 6 / S.q, 'halm', farbe(c0, .8)), kn)


def perle(w, c, r=.078):
    """Kugelspiegel aus Wasser mit Wellenringen."""
    p = w.p
    def mal(P, N, C): q = (P - c) / r; n = S3.nz(P, 13, 5, 3); k = maske(np.abs(np.sin(q[:, 1] * 6 + n * 2.6 + q[:, 0] * 2)), .42, .05); return np.clip(lin(p['G']) * (.35 + .4 * k)[:, None] + lin('#ffffff') * (.85 * maske(np.linalg.norm(q - norm(V3(-.4, .6, .7)), axis=1), .42, .15) + .22 * k)[:, None] + lin(p['A']) * .35, 0, 1)
    w.teil(kugelteil(c, r, '#ffffff', 26), 'Spell', mal, leucht(w, .55)); bahnring(w, c, r * 1.75, (0, .4, 1)); [w.teil(kugelteil(c + V3(cos(a) * r * 1.35, .045 * sin(a * 2), sin(a) * r * 1.35), .012 + .005 * (i % 2), '#ffffff', 9), 'Bahn', lambda P, N, C: C * lin(p['GH']), leucht(w, .4)) for i, a in enumerate(np.arange(6) * TAU / 6)]
    w.teil(dreh([(r * .62, -.006), (r * .92, -.004), (r * .95, .006), (r * .62, .004)][::-1], 26, 'metall', p['M']).t(*(c - V3(0, r * .78, 0))), 'Spell')


# ------------------------------------------------------------------ Brann
@wesen('Brann', 'Brann, der Runenschmied', 'Magier')
def brann(p=PAL['Bernstein']):
    w = Magier('Brann', 'Brann, der Runenschmied', p); hand(w, (-.085, -.19, -.06)); HA, HR = '#e09a70', '#d8601c'; H = lambda *a: w.H(*a)
    koerper(w, taille=1.12, bauch=.80, rocklang=.17, rockweit=1.10, umhang=.20, muster='rune', hand='#5a3424', aermel=1.05, zipfel=2)
    g = kopf(w, HA, 1.0, breit=1.08, kinn=1.15, nase='knolle', nr=1.12, iris='#4aa8a0', mund=.014, braue=HR, bd=1.75, bw=2, bh=.008, wk=.62, wange='#e05a40', offen=.95)
    haarkranz(w, HR, y=-.01, l=.15, n=17, r=.232, dick=.038, hoch=.15); b = bart(w, HR, .46, 1.10, .22, n=21, c2='#a83c10')
    for s in (1, -1):   # Bartzöpfe
        zopf(b, ['Bart', 'Bart2', 'Bart2'], [H(s * .085, -.24, .190)[:3], H(s * .092, -.38, .225)[:3], H(s * .088, -.52, .222)[:3]], .030, HR, '#f08a3c'); q = V3(*H(s * .088, -.53, .222)[:3]); w.teil(reif(q, (0, 1, 0), .022, .040, .009, p['M'], 14), 'Bart2'); b.kette('Bart2', [(*(q - V3(0, .01, 0)), .018), (*(q - V3(0, .08, 0)), .005)], HR, k=.006)
        zopf(haargruppe(w, 'haar'), 'Head', [H(s * .13, -.10, -.225)[:3], H(s * .15, -.26, -.262)[:3], H(s * .15, -.42, -.275)[:3]], .040, HR, '#a83c10')
    # Helm mit Hörnern und Schutzbrille
    M_ = w.C0 + V3(0, .055, -.012); w.teil(dreh(spline([(.256, .055), (.262, .080), (.252, .120), (.215, .185), (.140, .232), (.045, .252), (0, .254)], 3), 44, 'eisen', '#a8aec4').t(*M_), 'Head', lambda P, N, C: C * (1 + .10 * np.sign(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 6)))[:, None]); w.teil(reif(M_ + V3(0, .078, 0), (0, 1, 0), .264, .050, .016, p['M'], 48), 'Head'); [w.zier([M_ + V3(np.sin(a) * R, y, np.cos(a) * R) for R, y in ((.262, .10), (.226, .182), (.150, .236), (.02, .262))], .0125, 'Head', p['M']) for a in np.radians((0, 60, 120, 180, 240, 300))]; [w.teil(kugelteil(M_ + V3(np.sin(a) * .280, .078, np.cos(a) * .280), .0115, p['MH'], 8, 'metall'), 'Head') for a in np.radians(np.arange(0, 360, 20) + 10)]
    w.teil(kugelteil(M_ + V3(0, .262, 0), (.034, .026, .034), p['MH'], 14, 'metall'), 'Head')
    for s in (1, -1):
        L = [M_ + V3(s * .245, .115, 0), M_ + V3(s * .330, .150, .01), M_ + V3(s * .385, .235, .02), M_ + V3(s * .375, .335, .05)]; h = w.g('horn', 'knochen', anteil=.7, vox=.009, k=.012, amp=1, mass=.7); h.kette('Head', [(*q, r_) for q, r_ in zip(L, (.046, .040, .027, .005))], '#f0dcb0'); w.teil(reif(L[0] + V3(s * .02, .006, 0), L[1] - L[0], .050, .040, .012, p['M'], 20), 'Head')
        # Brille hochgeschoben auf dem Helmrand
        c = M_ + V3(s * .082, .092, .262); d = norm(V3(s * .22, .28, 1)); w.teil(reif(c, d, .058, .034, .012, p['M'], 26, vorn=(0, 1, 0)), 'Head'); A = np.stack(achsen(d)[1:] + achsen(d)[:1], 1); w.teil(kugelteil((0, 0, 0), (.054, .054, .018), '#ffffff', 18).mat(A).t(*(c + d * .006)), 'Head', glas(w, c + d * .006, .054), leucht(w, .30))
    w.teil(rohr([M_ + V3(x, .092 + .01 * (1 - (x / .03) ** 2), .282) for x in (-.032, -.015, 0, .015, .032)], .009, 7 / S.q, 'metall', p['MH']), 'Head'); h.malen.append(lambda P, C, N, g: misch(C, '#8a6a48', .6 * maske(np.abs(P[:, 0]), .34, .26))); h.fein = lambda P, g: (.0035 * np.sin(np.linalg.norm(P - M_, axis=1) * 170), (1 + .12 * np.sin(np.linalg.norm(P - M_, axis=1) * 170))[:, None])
    # Lederschürze mit Werkzeug
    hy = w.P['Body'][1]
    for s in (1, -1): a = np.radians(58) * s; q = V3(np.sin(a) * .300, w.gy - .055, np.cos(a) * .262 + .02); w.teil(quader(.085, .085, .050, 'leder', .014, None, '#7a4a2c').r(0, np.degrees(a), 0).t(*q), 'Body'); w.teil(quader(.090, .038, .056, 'leder', .012, None, '#5a3220').r(0, np.degrees(a), 0).t(*(q + V3(0, .030, 0))), 'Body'); w.teil(kugelteil(q + V3(np.sin(a), 0, np.cos(a)) * .034 + V3(0, .014, 0), .010, p['MH'], 8, 'metall'), 'Body')
    s, ax, q = schaft(w, oben=.60, unten=.56, r=.024, c='#6a3a24'); hammer(w, s, ax); trank(w, w.P['Spell']); kopfschmuck(w, .262, .055, -.07); FB.bewegungen(w); return w


def hammer(w, s, ax):
    """Schwerer Runenhammer: Stahlkopf mit Goldkanten, Kristall oben, leuchtende Runen."""
    p = w.p; x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); A = np.stack([x, ax, z], 1); c = s + ax * .075; w.knochen('Stern', 'Staff', c + ax * .17); X = lambda m, *q: m.mat(A).t(*(c + A @ (V3(*q) if q else V3(0, 0, 0))))
    w.teil(X(quader(.150, .150, .130, 'metall', .020, None, p['A'])), 'Staff')
    for sg in (1, -1):
        w.teil(X(dreh([(0, .0), (.070, .0), (.074, .012), (.074, .050), (.092, .066), (.096, .080), (.096, .128), (.088, .140), (0, .140)][::-1], 8, 'eisen', '#5a5870', hart=30, laengs=False).r(0, 22.5, -90 * sg), sg * .068, 0, 0), 'Staff', rund=False); [w.teil(X(reif((0, 0, 0), (1, 0, 0), r_, .016, .009, p['M'], 24, vorn=(0, 1, 0)), sg * y, 0, 0), 'Staff') for y, r_ in ((.092, .078), (.150, .096))]
        q = c + A @ V3(0, 0, sg * .068); w.edel('Staff', q, z * sg, ax, .036, .046, .018)
    w.teil(X(dreh([(0, 0), (.040, 0), (.046, .014), (.030, .034), (0, .036)][::-1], 12, 'metall', p['M']), 0, .075, 0), 'Staff'); w.teil(kris(c + ax * .10, c + ax * .25, .034, 6, p['G'], '#ffffff', .45, .7), 'Stern', glut=leucht(w, .85), rund=False)


def trank(w, c):
    """Bauchige Flasche mit leuchtendem Trank, Blasen und Korken."""
    p = w.p; c = c - V3(0, .035, 0); P_ = spline([(0, -.085), (.045, -.085), (.078, -.060), (.086, -.020), (.066, .030), (.032, .058), (.027, .095), (.036, .103)], 4); w.teil(dreh(P_[::-1], 30, 'weiss', '#ffffff', streu=0).t(*c), 'Spell', lambda P, N, C: np.clip(np.where((P[:, 1] < c[1] + .018 + .006 * np.sin(P[:, 0] * 60))[:, None], lin(p['G']) * .9 + .1, lin('#c8dce4') * .55 + lin(p['G']) * .12) + maske(np.abs(np.arctan2(P[:, 0] - c[0], P[:, 2] - c[2]) + .7), .16, .06)[:, None] * .45, 0, 1), lambda P, N, C: lin(p['G']) * (.65 * maske(P[:, 1], c[1] + .024, c[1] + .012) * (.75 + .3 * S3.nz(P, 24, 3, 2)))[:, None])
    w.teil(dreh([(0, .0), (.024, .0), (.030, .035), (0, .040)][::-1], 14, 'rinde', '#b8844c').t(*(c + V3(0, .098, 0))), 'Spell'); [w.teil(reif(c + V3(0, y, 0), (0, 1, 0), r_, .012, .006, p['M'], 22), 'Spell') for y, r_ in ((.070, .029), (-.052, .080))]; w.knochen('Bahn', 'Spell', c)
    for i, a in enumerate(np.arange(5) * TAU / 5): w.teil(kugelteil(c + V3(cos(a) * .115, .02 + .05 * sin(a * 2), sin(a) * .115), .010 + .004 * (i % 2), p['GH'], 8), 'Bahn', glut=leucht(w, .6))


# ------------------------------------------------------------------ Tierköpfe
def tieraugen(w, ax, ay, az, r, iris, lidc, **k): augen(w, w.H, w.kk, ax, ay, az, r, iris, lidc, **k)
def tierkopf(w, mitte, k=1.0, name='gesicht', art='fell', amp=.8, vox=.008):
    n0 = w.P['Head']; C0 = n0 + V3(*mitte) * k; w.H, w.kk, w.C0 = (lambda x, y, z, *r: (C0[0] + x * k, C0[1] + y * k, C0[2] + z * k, *[q * k for q in r])), k, C0
    for s in (1, -1): w.knochen(f'Braue{s}', 'Head', w.H(s * .09, .10, .16))
    w.knochen('Kiefer', 'Head', w.H(0, -.055, .05)); return w.g(name, art, anteil=1.5, vox=vox, k=.03, mass=.55, amp=amp, saum=.22)
def tierohr(w, g, s, fuss, spitze, r, c, innen, vorn, fed=(330, 15, 0)):
    """Ohr mit Muschel, eigener federnder Knochen."""
    a, b = a3(w.H(*fuss)[:3]), a3(w.H(*spitze)[:3]); kn = w.knochen(f'Ohr{s}', 'Head', a, fed); w.spitze[kn] = (b - a) * 1.0; k = w.kk; m = a * .55 + b * .45; t = tuple(norm(np.cross(b - a, a3(vorn)))); g.kette(kn, [(*a, r * k), (*m, r * .86 * k), (*b, .012 * k)], c, k=.02 * k, sy=.44, seite=t); o = norm(a3(vorn)) * r * k * .40; g.kette(kn, [(*(a + o + (b - a) * .10), r * .62 * k), (*(m + o * 1.05), r * .56 * k), (*(b * .86 + a * .14 + o * .55), .008 * k)], innen, k=.010 * k, sy=.36, seite=t, op=1); g.farbe[-1] = lin(innen); l2 = (b - a) @ (b - a); lat = a3(t); g.malen.append(lambda P, C, N, g_: (lambda q, y: misch(C, innen, maske(np.abs(q @ lat), .60 * r * k * np.clip(1.08 - y, 0, 1) ** .8, .48 * r * k * np.clip(1.08 - y, .01, 1) ** .8) * maske(N @ norm(a3(vorn)), .10, .35) * maske(y, .06, .16) * maske(y, .97, .85) * maske(np.linalg.norm(q - np.outer(y, b - a), axis=1), r * k * 1.5, r * k * 1.2)))(P - a, (P - a) @ (b - a) / l2)); return kn


# ------------------------------------------------------------------ Tiko
@wesen('Tiko', 'Tiko, der Glücksfuchs', 'Magier')
def tiko(p=PAL['Granat']):
    w = Magier('Tiko', 'Tiko, der Glücksfuchs', p); hand(w, (-.065, -.185, -.06)); F, FH, FD = '#ec6a1c', '#fff2dc', '#4a2018'
    koerper(w, taille=.92, rocklang=.17, rockweit=1.08, umhang=None, muster='fuchs', hand=FD, schulter=None, kragen=False, zipfel=2)
    g = tierkopf(w, (0, .235, .010), 1.0); H = w.H; E = lambda q, r, c, kn='Head', **o: g.ei(kn, H(*q), r, c, **o)
    E((0, .035, -.020), (.248, .218, .222), F, k=.05); E((0, -.040, .050), (.215, .150, .175), F, k=.05); [g.kette('Head', [H(s * .120, -.055, .080, .085), H(s * .225, -.075, .010, .055), H(s * .315, -.115, -.030, .006)], FH, k=.03) for s in (1, -1)]; [g.kette('Head', [H(s * .13, -.10, .070, .06), H(s * .20, -.140, .010, .042), H(s * .262, -.190, -.02, .005)], FH, k=.025) for s in (1, -1)]
    g.kette('Head', [H(0, .000, .150, .092), H(0, -.030, .225, .062), H(0, -.036, .285, .034)], F, k=.04, sy=.86); g.kette('Head', [H(s_ * .042, -.052, .185, .046) if 0 else H(0, -.060, .190, .060), H(0, -.056, .262, .036)], FH, k=.02, sx=1.25); g.kette('Kiefer', [H(0, -.112, .140, .055), H(0, -.098, .235, .026)], FH, k=.012, sx=1.2); g.kette('Head', [H(-.052, -.072, .215, .006), H(-.020, -.084, .262, .006), H(0, -.080, .280, .006), H(.020, -.084, .262, .006), H(.052, -.072, .215, .006)], FD, k=.008, op=1)
    [g.ei('Head', H(s * .098, .022, .198), (.056, .044, .045), F, (0, s * 20, 0), .018, 1) for s in (1, -1)]; [tierohr(w, g, s, (s * .150, .165, -.020), (s * .225, .470, -.035), .092, F, '#7a2a24', (s * .12, 0, 1)) for s in (1, -1)]
    w.teil(kugelteil(H(0, -.020, .315)[:3], (.030, .023, .022), '#241418', 16, 'leder'), 'Head', lambda P, N, C: misch(C, '#ffffff', .5 * maske(np.linalg.norm(P - a3(H(-.008, -.008, .334)[:3]), axis=1), .010, .004)))
    tieraugen(w, .098, .018, .152, .062, '#f0a81c', '#5a2414', dreh_=14, schraeg=9, wimpern=False, rand='#2a1010', offen=1.0, leucht=.5)
    for s in (1, -1): [w.teil(rohr(spline(a3([H(s * (.055 + .030 * j), .092 + .006 * np.sin(j * 1.2), .202 - .013 * j)[:3], H(s * (.075 + .031 * j), .112 - .002 * j * j, .196 - .016 * j)[:3], H(s * (.098 + .028 * j), .108 - .009 * j, .184 - .020 * j)[:3]]), 4), lambda t: .011 * np.sin(np.pi * min(1, t * .85 + .15)) + .001, 6 / S.q, 'halm', FH), f'Braue{s}') for j in range(4)]; [w.teil(rohr([H(s * .035, -.045 - .010 * j, .265)[:3], H(s * .13, -.040 - .026 * j, .250)[:3], H(s * .21, -.045 - .045 * j, .215)[:3]], lambda t: .0022 * (1 - .8 * t), 4, 'halm', '#fff8ec'), 'Head') for j in range(3)]
    def fuchs(P, C, N, g):
        q = (P - w.C0) / w.kk; x, y, z = q.T; a = np.abs(x); n = S3.nz(P, 9, 4, 3); C = misch(C, FH, .95 * maske(y + .02 * n, -.052, -.085) * maske(z, .02, .10)); C = misch(C, FD, .85 * maske(np.hypot((a - .108) / .078, (y - .020) / .058), 1.05, .85) * maske(z, .06, .12)); C = misch(C, FH, .9 * maske(np.abs(x) + .005 * n, .026 - .0, .016) * maske(y, .06, .10) * maske(y, .22, .16) * maske(z, .02, .08))
        for s in (1, -1): b, o = w.P[f'Ohr{s}'], w.spitze[f'Ohr{s}']; t = (P - b) @ o / (o @ o); C = misch(C, FD, .95 * maske(t + .06 * n, .62, .78) * maske(np.linalg.norm(P - b - np.outer(t, o), axis=1), .16, .12))
        return C
    g.malen.append(fuchs); w.fokus(H(0, 0, .18)[:3], .26, 1.6)
    # Halstuch mit Knoten und Glöckchen
    ha = w.g('schal', 'stoff', anteil=.8, k=.010, amp=1.2, saum=.03); ha.malen.append(lambda P, C, N, g: misch(C, p['MH'], .9 * maske(np.abs(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 13 + P[:, 1] * 30)), .16, .06))); yk = w.P['Head'][1]; [ha.kette('Body', [(np.sin(a) * R * 1.12, y + .02 * np.cos(a), np.cos(a) * R, r_) for a in np.linspace(0, TAU, 17)], c, k=.012) for R, y, r_, c in ((.150, yk + .010, .050, p['B']), (.185, yk - .045, .046, p['A']))]; w.knochen('Schal1', 'Body', (.10, yk - .06, -.16), (120, 8, .8)); w.knochen('Schal2', 'Schal1', (.15, yk - .24, -.24), (95, 7, .8)); w.spitze['Schal2'] = V3(.03, -.18, -.05)
    for x, l in ((.0, 1.0), (.10, .85)): bahn(w, lambda u, v, x=x, l=l: np.stack([.07 + x + (v - .5) * (.10 + .05 * u) + .02 * np.sin(u * 5), yk - .05 - u * .42 * l, -.165 - .13 * u - .022 * np.sin(u * 7 + x * 20)], -1), lambda u, v: {'Body': np.clip(1 - u / .12, 0, 1), 'Schal1': np.clip(u / .12, 0, 1) * np.clip(1 - (u - .42) / .2, 0, 1), 'Schal2': np.clip((u - .42) / .2, 0, 1)}, p['B'], .10, 16, 8, .010, r=.0055, innen=p['A'], muster=lambda u, v, C, P: misch(C, p['MH'], maske(np.abs(u - .80), .030, .018)))
    glocke(w, 'Body', (0, yk - .115, .228), .042); w.edel('Body', (0, yk - .045, .240), (0, .2, 1), (0, 1, 0), .026, .034, .016); w.edel('Head', H(0, .165, .172)[:3], (0, .55, .85), (0, 1, 0), .020, .036, .014)
    # Zwei Schwänze
    t = w.g('schwanz', 'fell', anteil=1.0, vox=.011, k=.03, amp=1.5, mass=.8, saum=.22)
    for s in (1, -1):
        P_ = [(s * .02, .45, -.15), (s * .16, .40, -.32), (s * .34, .46, -.42), (s * .50, .62, -.42), (s * .57, .82, -.36), (s * .55, .98, -.30)]; R = (.045, .085, .115, .115, .078, .010); kn = ['Tail'] + [w.knochen(f'Schw{s}{i}', 'Tail' if i == 0 else f'Schw{s}{i - 1}', P_[i + 1], (150 - 18 * i, 9 - i * .8, .25)) for i in range(4)]; w.spitze[f'Schw{s}3'] = V3(*P_[5]) - V3(*P_[4]); t.kette(kn, [(*q, r_) for q, r_ in zip(P_, R)], [F, F, F, FH, FH], k=.03)
        for j in range(4): a, b = V3(*P_[2 + (j > 1)]), V3(*P_[3 + (j > 1)]); d = norm(b - a); o = norm(np.cross(d, V3(0, 0, 1) if j % 2 else V3(1, .2, 0))) * (1 if j < 2 else -1); t.kette(kn[2 + (j > 1)], [(*(a + o * .06), .05), (*(b + o * .115), .036), (*(b + d * .09 + o * .13), .004)], F if j < 2 else FH, k=.02)
        w.teil(reif(V3(*P_[1]) * .5 + V3(*P_[2]) * .5, V3(*P_[2]) - V3(*P_[1]), .104, .034, .012, p['M'], 26), f'Schw{s}0')
    s, ax, q = schaft(w, oben=.62, unten=.58, c='#8a3a24'); x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); c = s + ax * .125; w.knochen('Stern', 'Staff', c); w.teil(rohr([c + (ax * cos(a) + x * sin(a)) * .110 for a in np.linspace(0, TAU, 45)[:-1]], .0165, 9 / S.q, 'metall', p['M'], geschlossen=True), 'Staff'); w.teil(rohr([c + (ax * cos(a) + x * sin(a)) * .110 + (z * cos(a * 14) + (ax * cos(a) + x * sin(a)) * sin(a * 14)) * .017 for a in np.linspace(0, TAU, 200)[:-1]], .0035, 4, 'seil', p['MH'], geschlossen=True), 'Staff'); w.teil(kris(c - ax * .075, c + ax * .080, .042, 4, p['G'], '#ffffff', .5, .02), 'Stern', glut=leucht(w), rund=False)
    for sg in (1, -1): e = c + x * sg * .118 - ax * .03; gl = w.knochen(f'Glocke{sg}', 'Staff', e, (60, 3.2, 1.2)); w.spitze[gl] = V3(0, -.10, 0); w.teil(rohr([e, e - V3(0, .045, 0)], .0035, 5 / S.q, 'seil', p['B']), gl); glocke(w, gl, e - V3(0, .068, 0), .030)
    schwebkristall(w, w.P['Spell'], .048, .18); kopfschmuck(w, .245, .06, -.06); FB.bewegungen(w); return w


def glocke(w, kn, p, r):
    p = a3(p); w.teil(dreh(spline([(0, r * 1.0), (r * .55, r * .90), (r * .82, r * .30), (r * .92, -.4 * r), (r * 1.20, -.85 * r), (r * 1.05, -.90 * r), (r * .7, -.6 * r), (0, -.5 * r)], 3)[::-1], 20, 'metall', w.p['MH']).t(*p), kn); w.teil(kugelteil(p - V3(0, r * .95, 0), r * .30, w.p['M'], 9, 'metall'), kn); w.teil(rohr([p + V3(cos(a) * r * .28, r * 1.18 + sin(a) * r * .28, 0) for a in np.linspace(0, TAU, 13)[:-1]], r * .10, 5, 'metall', w.p['M'], geschlossen=True), kn)


# ------------------------------------------------------------------ Corvin
@wesen('Corvin', 'Corvin, der Rabengelehrte', 'Magier')
def corvin(p=PAL['Onyx']):
    w = Magier('Corvin', 'Corvin, der Rabengelehrte', p); hand(w); F, F2 = '#2c2838', '#4c3a6a'
    koerper(w, taille=.92, rocklang=.24, rockweit=1.04, umhang=.20, muster='feder', hand='#2a2430', schulter='mantel', stiefel='#3a2c3a')
    g = tierkopf(w, (0, .250, .005), 1.0, art='federn', amp=.6); H = w.H; g.ei('Head', H(0, .030, -.010), (.212, .212, .212), F, None, .05); g.ei('Head', H(0, -.060, .040), (.165, .140, .160), F, None, .05); g.kette(['Body', 'Head'], [(0, w.P['Head'][1] - .08, 0, .10), (0, w.P['Head'][1] + .06, 0, .115), (0, w.P['Head'][1] + .16, .0, .13)], F, k=.03)
    [g.ei('Head', H(s * .098, .020, .186), (.064, .054, .045), F, (0, s * 18, 0), .016, 1) for s in (1, -1)]
    # Schnabel
    b = w.g('schnabel', 'knochen', anteil=1.4, vox=.0065, k=.010, amp=.6, mass=.6, saum=.2); b.kette('Head', [H(0, -.005, .165, .058), H(0, -.020, .270, .045), H(0, -.058, .360, .027), H(0, -.112, .405, .006)], '#e8c890', sx=.92, k=.012); b.kette('Kiefer', [H(0, -.072, .165, .040), H(0, -.080, .270, .026), H(0, -.092, .345, .006)], '#c88a4c', sx=1.0, k=.006); [b.ei('Head', H(s * .034, .006, .250), (.010, .007, .016), '#5a3a24', (0, s * -10, 0), .004, 1) for s in (1, -1)]
    b.malen.append(lambda P, C, N, g: misch(misch(C, '#a8582c', .75 * maske((P[:, 2] - w.C0[2]), .33, .41)), '#5a3020', .7 * maske(np.abs(P[:, 1] - w.C0[1] + .064 + .07 * np.clip(P[:, 2] - w.C0[2] - .24, 0, 1)), .006, .002) * maske(P[:, 2] - w.C0[2], .2, .24)))
    tieraugen(w, .096, .022, .142, .064, '#b478f0', '#463a5c', dreh_=12, schraeg=5, rand='#14101c', leucht=.7, weiss='#f0ecf8')
    for s in (1, -1):   # Brille
        c = a3(H(s * .100, .022, .222)[:3]); d = norm(V3(s * .22, .02, 1)); w.teil(reif(c, d, .068, .014, .008, p['M'], 30, vorn=(0, 1, 0)), 'Head'); w.zier([c + V3(s * .066, .010, -.015), H(s * .205, .040, .130)[:3], H(s * .222, .045, .02)[:3]], .0050, 'Head', p['M'])
        for j in range(5): t = j / 4; w.teil(blatt3(a3(H(s * (.045 + .035 * j), .098 + .016 * np.sin(t * 3), .200 - .022 * j)[:3]), (s * 1, .55 + .15 * j, -.25), (0, .3, 1), .085, .040, F, p['L'], 'lanze', 5, .2, .1, .06, 'halm'), f'Braue{s}', rund=False)
    w.zier([a3(H(x, .030 + .014 * (1 - (x / .036) ** 2), .240)[:3]) for x in (-.036, -.018, 0, .018, .036)], .0060, 'Head', p['MH'])
    # Kapuze
    k = w.g('kapuze', 'stoff', anteil=.9, vox=.010, k=.02, amp=1.3); w.knochen('Hut1', 'Head', H(0, .24, -.10)[:3]); w.knochen('Hut2', 'Hut1', H(0, .30, -.24)[:3], (140, 7, .6)); w.spitze['Hut2'] = V3(0, -.05, -.14)
    k.ei('Head', H(0, .045, -.035), (.262, .262, .250), p['A'], None, .04); k.kette(['Head', 'Hut1', 'Hut2'], [H(0, .16, -.08, .19), H(0, .255, -.13, .125), H(0, .300, -.24, .065), H(0, .235, -.40, .008)], p['A'], k=.05); k.kette('Head', [H(0, -.08, -.10, .215), H(0, -.20, -.10, .175)], p['A'], k=.05); k.ei('Head', H(0, -.010, .145), (.208, .222, .235), p['D'], None, .012, 1); k.ei('Head', H(0, .020, -.02), (.222, .226, .222), p['D'], None, .008, 1); k.quader('Head', H(0, -.42, .05)[:3], (.4, .17, .4), .01, p['D'], None, .01, 1)
    L = [H(np.sin(a) * .222, -.005 + np.cos(a) * .238, .128 - .035 * np.cos(a) - .055 * abs(np.sin(a)))[:3] for a in np.radians(np.linspace(-128, 128, 41))]; w.teil(rohr((lambda Q, N: Q + N * .009)(*k.fertig().drauf(a3(L), .005, 8)), .0125, 7 / S.q, 'seil', p['M']), 'Head'); w.edel('Head', H(0, .262, .110)[:3], (0, .6, .8), (0, 1, 0), .022, .036, .016)
    r = np.random.default_rng(3)
    for s in (1, -1):   # Federn an Kapuze und Schultern
        for j in range(5): a = np.radians(20 + 26 * j); w.teil(blatt3(a3(H(s * .235, .060 - .045 * j, -.02 - .02 * j)[:3]), (s * np.cos(a * .5), .85 - .35 * j, -.45), (s * .4, .2, 1), .165 - .012 * j, .060, F, p['L'] if j % 2 else F2, 'lanze', 7, .2, .15, .05, 'halm', zick=.08), 'Head', rund=False)
        for L_ in range(3):
            for j in range(8): a = np.radians(6 + 24 * j + 10 * L_); q = V3(s * (.150 + (.105 + .020 * L_) * np.sin(a)) * w.breit, w.P['Arm1'][1] + .095 - .034 * L_, (.120 + .012 * L_) * np.cos(a)); w.teil(blatt3(q, (s * np.sin(a) * 1.0, -.30 + .22 * (2 - L_), np.cos(a) * .85), (s * .4, 1, .3), .17 + .02 * L_, .068, F, (p['L'], F2, '#5c5478')[(j + L_) % 3], 'lanze', 7, .22, .55, .05, 'halm', zick=.08), lambda P: _schulter(w, P), rund=False)
    g.malen.append(lambda P, C, N, g: misch(C, p['L'], .22 * maske(S3.nz(P, 5, 3, 3), .1, .8))); w.fokus(H(0, 0, .20)[:3], .26, 1.6)
    s, ax, q = schaft(w, oben=.72, unten=.84, c='#2e2636'); laterne(w, s, ax); schwebkristall(w, w.P['Spell']); kopfschmuck(w, .262, .075, -.05); FB.bewegungen(w); return w


def laterne(w, s, ax, h=.21, r=.070):
    """Laterne auf dem Stab: Glaszylinder mit Licht, Streben, Dach."""
    p = w.p; x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); A = np.stack([x, ax, z], 1); X = lambda m, y=0: m.mat(A).t(*(s + ax * y)); w.knochen('Stern', 'Staff', s + ax * (.045 + h / 2))
    w.teil(X(dreh(spline([(0, 0), (.030, 0), (.050, .018), (.092, .028), (.096, .044), (.080, .048), (0, .048)], 2)[::-1], 8, 'metall', p['M'], hart=30)), 'Staff', rund=False); w.teil(X(dreh([(0, 0), (r * .80, 0), (r * .92, h * .5), (r * .80, h), (0, h)][::-1], 18, 'weiss', '#ffffff', streu=0), .046), 'Staff', lambda P, N, C: np.clip(lin(p['G']) * (.55 + .5 * np.sin(np.clip(((P - s) @ ax - .046) / h, 0, 1) * np.pi))[:, None] + .25, 0, 1), leucht(w, .8))
    for i in range(6): a = i * TAU / 6; e = x * cos(a) + z * sin(a); w.teil(rohr([s + ax * .04 + e * .078, s + ax * (.046 + h * .5) + e * .088, s + ax * (.055 + h) + e * .078], .0075, 6 / S.q, 'metall', p['M']), 'Staff'); w.teil(dorn(s + ax * (.060 + h) + e * .092, s + ax * (.090 + h) + e * .125, .011, p['M'], p['MH'], n=5, seg=3, stoff='metall'), 'Staff')
    w.teil(X(dreh(spline([(0, .15), (.012, .13), (.026, .085), (.070, .045), (.108, .010), (.100, .0), (0, .0)], 3)[::-1], 6, 'metall', farbe(p['A'], .9), hart=30), .05 + h), 'Staff', rund=False); w.teil(kugelteil(s + ax * (.21 + h), .017, p['MH'], 10, 'metall'), 'Staff')
    [w.teil(_stern3(.034, .014, 4, '#ffffff').mat(np.stack([x, ax, z * k], 1)).t(*(s + ax * (.046 + h / 2) + z * k * .066)), 'Stern', glut=p['GH'], rund=False) for k in (1, -1)]


# ------------------------------------------------------------------ Orin
@wesen('Orin', 'Orin, der Sonnenpriester', 'Magier')
def orin(p=PAL['Elfenbein']):
    w = Magier('Orin', 'Orin, der Sonnenpriester', p); hand(w); F, F2 = '#3c3450', '#6a5a74'
    koerper(w, taille=1.0, rocklang=.30, rockweit=1.0, umhang=.26, muster='sonne', hand='#2e2838', schulter='mantel', stiefel='#5a3a2a')
    g = tierkopf(w, (0, .245, .000), 1.0, amp=.55); H = w.H; g.ei('Head', H(0, .035, -.015), (.200, .205, .205), F, None, .05); g.ei('Head', H(0, -.045, .045), (.165, .130, .160), F, None, .05); g.kette(['Body', 'Head'], [(0, w.P['Head'][1] - .08, 0, .10), (0, w.P['Head'][1] + .06, 0, .11), (0, w.P['Head'][1] + .15, .0, .13)], F, k=.03)
    g.kette('Head', [H(0, .000, .150, .080), H(0, -.032, .260, .056), H(0, -.050, .390, .040)], [F, F2], k=.030, sy=.92); g.kette('Kiefer', [H(0, -.110, .130, .052), H(0, -.106, .250, .036), H(0, -.092, .355, .022)], [F, F2], k=.008); g.kette('Head', [H(-.050, -.072, .220, .0060), H(-.030, -.084, .340, .0060), H(0, -.082, .400, .0060), H(.030, -.084, .340, .0060), H(.050, -.072, .220, .0060)], '#140e14', k=.006, op=1)
    [g.ei('Head', H(s * .092, .022, .180), (.054, .042, .045), F, (0, s * 20, 0), .018, 1) for s in (1, -1)]; [tierohr(w, g, s, (s * .105, .185, -.010), (s * .165, .520, -.030), .070, F, '#c88a5a', (s * .15, 0, 1)) for s in (1, -1)]
    w.teil(kugelteil(H(0, -.032, .426)[:3], (.030, .023, .019), '#0e0a10', 16, 'leder'), 'Head', lambda P, N, C: misch(C, '#ffffff', .5 * maske(np.linalg.norm(P - a3(H(-.009, -.018, .441)[:3]), axis=1), .010, .004)))
    tieraugen(w, .092, .018, .138, .058, '#40d8c8', '#3a3042', dreh_=14, schraeg=9, rand=p['M'], leucht=.7, weiss='#fff6e4')
    def gold(P, C, N, g):
        q = (P - w.C0) / w.kk; a = np.abs(q[:, 0]); y = q[:, 1]; z = q[:, 2]; vo = maske(z, .02, .08); d = np.hypot((a - .098) / .072, (y - .018) / .052); C = misch(C, p['M'], maske(np.abs(d - 1.0), .15, .09) * vo); C = misch(C, p['M'], maske(np.abs(y - .010 + .28 * (a - .165)), .0085, .005) * maske(a, .155, .165) * vo); C = misch(C, p['M'], maske(np.abs(a - .098 - .10 * (y + .035)), .0065, .0035) * maske(y, -.030, -.040) * maske(y, -.105, -.095) * vo); return misch(C, p['M'], .9 * maske(np.abs(q[:, 0]), .009, .005) * maske(y, .02, .04) * vo * maske(z, .37, .34))
    g.malen.append(gold); w.fokus(H(0, 0, .18)[:3], .26, 1.6)
    for s in (1, -1): b0 = w.P[f'Ohr{s}']; o = w.spitze[f'Ohr{s}']; w.teil(reif(b0 + o * .52, o, .052, .022, .009, p['M'], 20, .62), f'Ohr{s}'); w.zier([H(s * .035, .088, .196)[:3], H(s * .085, .104, .182)[:3], H(s * .140, .090, .145)[:3], H(s * .178, .060, .10)[:3]], .0085, f'Braue{s}', p['M'])
    # Kopftuch (Nemes) mit Streifen
    n = w.g('nemes', 'stoff', anteil=1.0, vox=.010, k=.016, amp=.8); n.ei('Head', H(0, .060, -.040), (.236, .226, .222), p['A'], None, .03); n.ei('Head', H(0, -.020, .150), (.182, .175, .235), p['A'], None, .012, 1); w.knochen('Haar1', 'Head', H(.21, -.10, .06)[:3], (240, 14, .5)); w.knochen('Haar2', 'Head', H(-.21, -.10, .06)[:3], (240, 14, .5)); [w.spitze.__setitem__(k_, V3(0, -.30, .03)) for k_ in ('Haar1', 'Haar2')]
    for s in (1, -1): K_ = 'Haar1' if s > 0 else 'Haar2'; n.kette(['Head', K_, K_], [H(s * .175, .120, .020, .060), H(s * .238, -.060, .040, .066), H(s * .215, -.260, .110, .060), H(s * .175, -.420, .160, .046)], p['A'], sx=1.0, sy=.50, seite=(1, 0, .55), k=.03); n.quader(K_, H(s * .175, -.50, .160)[:3], (.12, .065, .09), .004, p['A'], None, .006, 1); q = a3(H(s * .178, -.415, .155)[:3]); w.teil(reif(q, (s * -.12, 1, -.14), .056, .030, .010, p['M'], 24, .60, vorn=(.55 * -s, 0, 1)), K_)
    n.kette('Head', [H(0, -.05, -.20, .13), H(0, -.24, -.225, .075)], p['A'], sy=.6, k=.03)
    n.malen.append(lambda P, C, N, g: misch(C, p['B'], .95 * maske(np.abs((((P[:, 1] - w.C0[1]) * 15 + 2.6 * np.abs(P[:, 0] - w.C0[0])) % 1) - .5), .30, .22) * (1 - maske(P[:, 1] - w.C0[1], .20, .24)))); n.fein = lambda P, g: (.0040 * np.cos(((P[:, 1] - w.C0[1]) * 15 + 2.6 * np.abs(P[:, 0])) * TAU), np.ones((len(P), 1)))
    T = np.radians(np.linspace(-82, 82, 25)); L = a3([H(np.sin(a) * .212, .118 + .030 * np.cos(a), np.cos(a) * .200 - .012)[:3] for a in T]); w.teil(rohr((lambda Q, N: Q + N * .006)(*n.fertig().drauf(L, .005, 8)), .0150, 8 / S.q, 'metall', p['M']), 'Head')
    c = a3(H(0, .240, .175)[:3]); d = norm(V3(0, .28, 1)); A = np.stack(achsen(d)[1:] + achsen(d)[:1], 1); w.teil(dreh([(0, -.014), (.076, -.014), (.090, -.004), (.090, .008), (.076, .016), (0, .016)][::-1], 32, 'metall', p['M'], hart=40).r(90, 0, 0).mat(A).t(*c), 'Head'); w.teil(kugelteil((0, 0, 0), (.066, .066, .026), '#ffffff', 20).mat(A).t(*(c + d * .010)), 'Head', glas(w, c + d * .010, .066), leucht(w, .7)); [w.teil(blatt3(c + A @ V3(s * .06, -.05, 0), (s * 1, .85, -.05), d, .17, .050, p['M'], p['MH'], 'lanze', 7, .2, -.35, .08, 'metall'), 'Head', rund=False) for s in (1, -1)]
    s, ax, q = schaft(w, oben=.78, unten=.84, c='#2a3052'); sonnenstab(w, s, ax); linse(w, w.P['Spell']); kopfschmuck(w, .245, .02, -.13); FB.bewegungen(w); return w


def sonnenstab(w, s, ax):
    """Sonnenscheibe mit Strahlenkranz, der sich dreht."""
    p = w.p; x = norm(np.cross(ax, V3(0, 0, 1))); z = np.cross(x, ax); A = np.stack([x, ax, z], 1); c = s + ax * .135; w.knochen('Stern', 'Staff', c); R = .085; w.teil(dreh([(0, -.018), (R, -.018), (R * 1.18, -.006), (R * 1.18, .006), (R, .018), (0, .018)][::-1], 32, 'metall', p['M'], hart=40).r(90, 0, 0).mat(A).t(*c), 'Staff')
    for k in (1, -1): w.teil(kugelteil((0, 0, 0), (R * .86, R * .86, .016), p['B'], 22).mat(A).t(*(c + z * k * .014)), 'Staff'); w.teil(_stern3(R * .80, .020, 8, p['GH']).mat(A * [1, 1, k]).t(*(c + z * k * .022)), 'Staff', glut=leucht(w), rund=False)
    for i in range(12): a = i * TAU / 12; e = ax * cos(a) + x * sin(a); w.teil(blatt3(c + e * R * 1.08, e, z, .085 if i % 2 else .058, .040, p['M'], p['MH'], 'lanze', 4, .25, 0, .16, 'metall'), 'Stern', rund=False)
    [w.teil(blatt3(s, ax * .5 + x * sg, z, .12, .05, p['M'], p['MH'], 'lanze', 5, .25, -.3, .10, 'metall'), 'Staff', rund=False) for sg in (1, -1)]


# ------------------------------------------------------------------ Händler
@wesen('Haendler', 'Mirko, der fahrende Händler', 'NPC')
def haendler(p=dict(PAL['Amethyst'], A='#5e3a94', D='#2a1c4a', L='#e8a43c', B='#1e7a74', G='#ffd23a', GH='#fff2b0', K='#7a4a2c')):
    w = Magier('Haendler', 'Mirko, der fahrende Händler', p, alt=f'{ALT}/Aldren.json'); w.handR = w.P['Elbow-1'] + V3(-.045, -.195, .150); w.handL = w.P['Elbow1'] + V3(.050, .060, .240); w.stabax = norm(V3(.95, .25, .10)); w.handauf = (.10, 1, .16); HA, HR = '#e8a880', '#8a4a24'; H = lambda *a: w.H(*a)
    koerper(w, taille=1.10, bauch=.86, rocklang=.22, rockweit=1.0, umhang=None, muster='stern', hand=HA, zipfel=2, greif=False)
    g = kopf(w, HA, 1.0, breit=1.05, kinn=1.08, nase='knolle', nr=1.05, iris='#5a9a48', mund=.028, braue=HR, bd=1.30, bw=4, bh=.013, wk=.60, offen=1.0); g.malen.append(lambda P, C, N, g: _falten(w, P, C))
    haarkranz(w, HR, y=-.01, l=.15, n=19, r=.226, dick=.036, hoch=.17); b = haargruppe(w, 'bart'); w.knochen('Bart', 'Kiefer', H(0, -.18, .12)[:3], (190, 11, .6)); w.spitze['Bart'] = V3(0, -.10, 0)
    for s in (1, -1):   # gezwirbelter Schnurrbart
        for j in range(4): q = j * .008; straehne(b, 'Head', [H(s * .006, -.064 - q * .7, .228 - q * .4, .014), H(s * .048, -.080 - q, .216 - q * .3, .0190), H(s * .110, -.088 - q, .176, .0155), H(s * .168, -.055 - q * .6, .150, .0100), H(s * (.190 - q), -.008 - q, .150, .0035)], HR if j % 2 else '#a8602c', .006, 1, .85, (0, 1, 0))
    for i in range(9): u = (i - 4) / 4; straehne(b, ['Kiefer', 'Bart'], [H(u * .085, -.152 + .02 * u * u, .165 - .035 * abs(u), .020), H(u * .070, -.215, .180 - .03 * abs(u), .021), H(u * .020, -.300 + .06 * abs(u), .172, .004)], HR if i % 2 else '#a8602c', .007)
    spitzhut(w, y=.132, krempe=.150, hoch=.34, knick=(.22, -.06, -.10), kipp=-12, band=p['B']); [w.teil(blatt3(w.hx(-.200, .05, .10 - .04 * j), (-np.sin(np.radians(a)), np.cos(np.radians(a)), -.45), (.3, .2, 1), l, .085, c0, c1, 'lanze', 9, .2, .30, .04, 'halm', zick=.08), 'Head', rund=False) for j, (a, l, c0, c1) in enumerate(((18, .32, '#a8242c', '#ff9a4a'), (40, .26, p['B'], '#8ae0c8')))]
    # Rucksack mit Kartenrollen, Laterne und Topf
    hy, sy_ = w.P['Body'][1], w.P['Arm1'][1]; r = w.g('sack', 'leder', anteil=.7, amp=1.2, mass=1.1, k=.03, vox=.013); w.knochen('Sack', 'Body', (0, sy_ - .10, -.20), (420, 26, .25)); w.spitze['Sack'] = V3(0, -.2, -.12); r.kette('Sack', [(0, hy + .06, -.33, .150), (0, sy_ - .10, -.34, .165)], '#8a5a34', sx=1.35, sy=.85); r.ei('Sack', (0, sy_ + .02, -.34), (.235, .075, .160), '#6a3e24', None, .02); [r.ei('Sack', (s * .245, hy + .13, -.33), (.070, .105, .095), '#7a4a2c', None, .015) for s in (1, -1)]
    [w.teil(rohr(spline(a3([(s * .105, sy_ + .075, -.24), (s * .165, sy_ + .100, -.10), (s * .170, sy_ + .065, .08), (s * .175, sy_ - .12, .175), (s * .200, hy + .16, .12), (s * .215, hy + .10, -.12), (s * .17, hy + .10, -.24)]), 5), .013, 8 / S.q, 'leder', '#6a3e24', quer=[(-2, -.35), (2, -.35), (2, .35), (-2, .35)]), 'Body') for s in (1, -1)]; [w.teil(reif((s * .13, y, -.485), (0, 0, 1), .018, .010, .005, p['M'], 14, vorn=(0, 1, 0)), 'Sack') for s in (1, -1) for y in (sy_ - .03, sy_ - .19)]
    for i, (x, l, a, c) in enumerate(((-.14, .56, 16, '#f0dcae'), (-.05, .64, 5, '#e8cc94'), (.05, .52, -9, '#f4e6c4'))): d = norm(V3(-np.sin(np.radians(a)), 1, -.10)); q = V3(x, sy_ - .02, -.33 - .02 * (i % 2)); w.teil(rohr([q, q + d * l * .7], .032, 12 / S.q, 'papier', c), 'Sack'); w.teil(reif(q + d * l * .45, d, .033, .022, .004, ('#a8242c', p['B'], '#2f5cc0')[i], 14, stoff='samt'), 'Sack'); [w.teil(kugelteil(q + d * (l * .7 + .008), (.020, .012, .020), p['M'], 10, 'metall'), 'Sack')]
    w.teil(rohr([(-.27, sy_ + .02, -.33), (.27, sy_ + .02, -.33)], .058, 14 / S.q, 'samt', p['B']).t(0, .085, 0), 'Sack', lambda P, N, C: misch(C, p['L'], maske(np.abs((np.abs(P[:, 0]) * 9 % 1) - .5), .16, .10))); [w.teil(reif((x, sy_ + .105, -.33), (1, 0, 0), .060, .018, .006, '#6a3e24', 18, stoff='leder', wulst=False), 'Sack') for x in (-.15, .15)]
    gl = w.knochen('Laterne', 'Sack', (.34, sy_ - .06, -.33), (55, 3.0, 1.2)); w.spitze[gl] = V3(0, -.18, 0); w.teil(rohr([(.24, sy_ + .02, -.33), (.31, sy_ + .02, -.33), (.34, sy_ - .02, -.33), (.34, sy_ - .06, -.33)], .008, 6 / S.q, 'metall', '#6a5a4a'), 'Sack'); q = V3(.34, sy_ - .16, -.33); w.teil(dreh([(0, -.075), (.052, -.075), (.055, -.060), (.040, -.056), (0, -.056)][::-1], 14, 'metall', p['M']).t(*q), gl); w.teil(kugelteil(q, (.040, .055, .040), p['GH'], 16), gl, None, p['G']); w.teil(dreh([(0, .100), (.012, .095), (.020, .070), (.056, .052), (.050, .046), (0, .046)][::-1], 14, 'metall', p['M']).t(*q), gl); [w.teil(rohr([q + V3(cos(a) * .046, -.06, sin(a) * .046), q + V3(cos(a) * .050, 0, sin(a) * .050), q + V3(cos(a) * .046, .05, sin(a) * .046)], .004, 5, 'metall', p['M']), gl) for a in np.arange(4) * TAU / 4 + .4]
    # Geldbeutel, Schlüsselbund, Trankfläschchen am Gürtel
    b2 = w.g('sack'); q = V3(-.235, w.gy - .075, .165); b2.ei('Body', q, (.055, .060, .050), '#a86a34', None, .01); b2.ei('Body', q + V3(0, .062, 0), (.030, .020, .028), '#a86a34', None, .012); w.teil(reif(q + V3(0, .046, 0), (0, 1, 0), .026, .012, .006, p['MH'], 14, stoff='seil'), 'Body')
    for i, (x, c) in enumerate(((.205, '#ff5a6a'), (.262, '#5ae0a8'))): q = V3(x, w.gy - .060, .175 - .05 * i); w.teil(dreh(spline([(0, -.045), (.022, -.045), (.027, -.02), (.012, .015), (.010, .035), (0, .036)], 3)[::-1], 14, 'weiss', c).t(*q), 'Body', None, farbe(c, .5)); w.teil(kugelteil(q + V3(0, .040, 0), .012, '#a8784a', 8, 'rinde'), 'Body')
    muenze(w, 'Elbow1', w.handL + V3(-.01, .075, .035)); FB.haendler(w); return w


def muenze(w, kn, c):
    """Goldmünze, die über der offenen Hand schwebt und sich dreht."""
    w.knochen('Muenze', kn, c); [w.teil(m, 'Muenze', rund=False) for m in (dreh([(0, -.007), (.044, -.007), (.050, -.003), (.050, .003), (.044, .007), (0, .007)][::-1], 30, 'metall', w.p['MH'], hart=40).r(90, 0, 0).t(*c), _stern3(.030, .008, 5, w.p['MH']).t(*(c + V3(0, 0, .006))), _stern3(.030, .008, 5, w.p['MH']).mat(np.diag([1, 1, -1.])).t(*(c - V3(0, 0, .006))))]
