"""Baukasten der Prunk-Skins: Hüte, Kronen, Hörner, Rüstung, Schwingen, Räder am Rücken, Begleiter, Stabköpfe und Schwebendes.
Setzt auf den Runenmagiern auf (gleiches Skelett). Jedes Teil meldet seine Bewegung selbst an: w.takt = Liste von fn(clip)."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HIER, '..', '..', '13-runenmagier', 'Quelle'), os.path.join(HIER, '..', '..', 'werkstatt')]
import stage
from figur import *
from figur import _schulter, _motiv, _stern3
import k_magier as KM
from k_magier import haarkranz, haarkappe, langhaar, ohrring, flosse, bahnring, linse, krallenstab, zauberbuch, perle, trank, glocke, tierkopf, tieraugen, tierohr, schwebkristall, _flocke, _falten
D2 = np.radians; KRIS = kris
def flammen(w, *a, **k):
    """Flamme wie bei den Runenmagiern; p['F'] = Farbe der Spitzen."""
    L = w.p['L']; w.p['L'] = w.p.get('F', L); KM.flammen(w, *a, **k); w.p['L'] = L
def leucht(w, k=1.0): p = w.p; return lambda P, N, C: lin(p['G']) * np.clip((.14 + 1.15 * C.mean(1, keepdims=True) ** 1.15) * k, 0, 1.1)
def glas(w, c, r):
    """Zauberglas: dunkler Grund, darin drehende Schlieren, Funken, Randlicht und Glanzpunkte."""
    c = a3(c); p = w.p; tief = lin(p['G']) * .16 + lin(p['D']) * .30
    def mal(P, N, C):
        q = (P - c) / r; a = q[:, 1] * 2.4; x = np.stack([q[:, 0] * np.cos(a) - q[:, 2] * np.sin(a), q[:, 1] * 1.5, q[:, 0] * np.sin(a) + q[:, 2] * np.cos(a)], 1); n = S3.nz(x + 7.3, 1.25, 7, 4); K = tief + (lin(p['G']) * .95 - tief) * maske(np.abs(n), .30, .04)[:, None]; K = misch(K, p['GH'], .95 * maske(np.abs(n - .05), .085, .015)); K = misch(K, '#ffffff', maske(S3.zellen(q + 3.1, 3.6, 5)[:, 0], .13, .06)); K = misch(K, p['GH'], .55 * maske(q[:, 1], -.62, -.98))
        for s in (1, -1): K = misch(K, '#ffffff', .95 * maske(np.linalg.norm((q - norm(V3(-.42 * s, .62, .66 * s))) * [1, 1.35, 1], axis=1), .30, .20)); K = misch(K, '#ffffff', .8 * maske(np.linalg.norm(q - norm(V3(-.70 * s, .30, .60 * s)), axis=1), .11, .07))
        return np.clip(K, 0, 1)
    return mal
def kris(p, q, r, n=6, c0='#5aa8d8', c1='#e8ffff', *a, **k):
    """Kristall mit dunklem Fuß, heller Spitze und deutlich verschiedenen Schliffflächen."""
    m = KRIS(p, q, r, n, farbe(c0, .62) if isinstance(c0, str) else c0, c1, *a, **k); p, q = a3(p), a3(q); d = q - p; u = np.clip((m.P - p) @ d / (d @ d), 0, 1)[:, None]; f = .5 + .5 * np.sin(m.N @ V3(5.1, 2.3, 7.7) + 1)[:, None]; m.C = np.clip(m.C * (.60 + .75 * f) * (.55 + .75 * u) + lin(c1) * (.55 * np.clip(u - .72, 0, 1) / .28 + .22 * (f > .82)), 0, 1.4); return m
ei_ = lambda a: V3(np.sin(a), np.cos(a), 0)          # Richtung in der Ebene des Rückenrads
def kopfp(w, *q): return V3(*w.H(*q)[:3])


class Ort:
    """Eigenes Achsenkreuz: c Mitte, vorn (+z), oben (+y), gr Maßstab."""
    def __init__(o, c, vorn=(0, 0, 1), oben=(0, 1, 0), gr=1.0): z = norm(a3(vorn)); y = a3(oben); y = norm(y - z * (y @ z)); o.A = np.stack([np.cross(y, z), y, z], 1); o.c = a3(c); o.gr = gr
    def p(o, x, y, z, *r): return (*(o.c + o.A @ (V3(x, y, z) * o.gr)), *[q * o.gr for q in r])
    def v(o, *q): return V3(*o.p(*q)[:3])
    def d(o, x, y, z): return o.A @ V3(x, y, z)
    def kette(o, g, kn, L, c, k=.03, seite=(1, 0, 0), **e): g.kette(kn, [o.p(*q) for q in L], c, k=k * o.gr, seite=tuple(o.d(*seite)), **e)
    def ei(o, g, kn, p, r, c, dreh=None, k=.03, op=0): g.ei(kn, o.p(*p), tuple(q * o.gr for q in (r if np.ndim(r) else (r, r, r))), c, None, k * o.gr, op); g.Q[-1][17:26] = (o.A @ rotm_(*dreh) if dreh else o.A).ravel()
    def m(o, m, p=(0, 0, 0)): return m.s_(o.gr).mat(o.A).t(*o.v(*p))


# ------------------------------------------------------------------ Bewegung der Teile
KRAFT = dict(Idle=.35, Move=1.0, Attack=1.3, Jubel=1.25, Auftritt=1.4, Pose=1.1, Winken=.5, Reden=.35, Nicken=.3, Fallen=.2)
OFFEN = dict(Idle=.30, Move=.72, Attack=.95, Jubel=1.0, Auftritt=1.0, Pose=1.0, Winken=.45, Reden=.30, Nicken=.30, Fallen=.55)   # wie weit Schwingen offen stehen
SCHLEIFE = ('Idle', 'Move')
def dauer(w, c): return w.clips[c]['t'][-1]
def runden(w, c, je): return max(1, round(je * dauer(w, c)))
def dreher(w, kn, achse='z', je=.18, weg=True):
    """Knochen dreht sich gleichmäßig (je = Umdrehungen je Sekunde), Vorzeichen = Richtung; verlischt beim Umfallen."""
    i = 'xyz'.index(achse); s = 1 if je > 0 else -1
    w.takt.append(lambda c: w.dazu(c, kn, lambda p, m=runden(w, c, abs(je)): [360 * m * s * p if j == i else 0 * p for j in range(3)])); weg and w.zauber.append(kn)
def huepft(w, kn, hoch=.03, je=.36, ph=0.0, seit=0.0, weg=True): w.takt.append(lambda c: w.schieb(c, kn, lambda p, m=runden(w, c, je): (seit * sin(p * TAU * m + ph + 1), hoch * sin(p * TAU * m + ph), 0 * p))); weg and w.zauber.append(kn)
def pocht(w, kn, k=.08, je=1.1): w.takt.append(lambda c: w.dehn(c, kn, lambda p, m=runden(w, c, je): (1 + k * sin(p * TAU * m),) * 3))
def wiegt(w, kn, grad=(0, 0, 6), je=.36, ph=0.0): w.takt.append(lambda c: w.dazu(c, kn, lambda p, m=runden(w, c, je): [g * (.4 + .6 * KRAFT.get(c, 1)) * sin(p * TAU * m + ph) for g in grad]))
def oeffnung(w, c, p):
    """Öffnung der Schwingen über den Clip: in Ruhe halb gefaltet, bei großen Gesten weit."""
    o = OFFEN.get(c, .5); p = np.asarray(p, float)
    if c == 'Idle': return o + .55 * np.exp(-((p - .58) / .09) ** 2)
    if c == 'Attack': return .45 + .55 * np.sin(np.pi * np.clip(p * 1.05, 0, 1)) ** .6
    if c in ('Jubel', 'Auftritt', 'Pose'): return .30 + .70 * np.clip(np.minimum(p / .10, (1 - p) / .16), 0, 1)
    return o + 0 * p


# ------------------------------------------------------------------ Schwingen
def _gelenke(w, gr, hoch, tief=-.17, zurueck=1.0, kn='Fl'):
    """Drei Knochen je Seite; liefert die Punkte Wurzel, Ellbogen, Handgelenk, Spitze je Seite."""
    sy = w.P['Arm1'][1]; J = {}
    for s in (1, -1):
        A = [V3(s * .10 * w.breit, sy + .0, tief * w.breit), V3(s * (.10 * w.breit + .30 * gr), sy + (.20 + .10 * hoch) * gr, tief - .13 * gr * zurueck), V3(s * (.10 * w.breit + .66 * gr), sy + (.36 + .20 * hoch) * gr, tief - .19 * gr * zurueck), V3(s * (.10 * w.breit + 1.02 * gr), sy + (.30 + .30 * hoch) * gr, tief - .22 * gr * zurueck)]
        for i in range(3): w.knochen(f'{kn}{s}{i}', 'Body' if i == 0 else f'{kn}{s}{i - 1}', A[i])
        J[s] = A
    return J


def schlag(w, je=1.0, weit=24, falten=46, kn='Fl', kipp=0):
    """Flügelschlag: heben und senken, Unterarm und Hand laufen nach; in Ruhe nach hinten gefaltet."""
    def takt(c):
        k = KRAFT.get(c, 1); m = runden(w, c, je * (.32 if c in ('Idle', 'Reden', 'Nicken', 'Winken') else 1.7 if c == 'Move' else 1.25))
        for s in (1, -1):
            o = lambda p: 1 - oeffnung(w, c, p); a = lambda p, v: weit * (.25 + .75 * k) * np.sin(p * TAU * m - v)
            w.dazu(c, f'{kn}{s}0', lambda p: (kipp + 6 * k * np.cos(p * TAU * m), s * (falten * o(p) + 5 * np.cos(p * TAU * m)), s * (a(p, 0) * .8 - 10 * o(p))))
            w.dazu(c, f'{kn}{s}1', lambda p: (0 * p, s * 26 * o(p), s * (a(p, .8) * .55 + 24 * o(p)))); w.dazu(c, f'{kn}{s}2', lambda p: (0 * p, s * 20 * o(p), s * (a(p, 1.5) * .7 - 62 * o(p))))
    w.takt.append(takt)


def schwingen(w, stil='feder', gr=1.0, hoch=.5, farben=None, n=(9, 9, 5), je=1.0, lage=3, glut=0.0, breite=1.0, tief=-.17, weit=24):
    """Schwingen aus einzelnen Federn, Klingen, Kristallen, Flammen oder Blättern in drei Lagen."""
    p = w.p; c = farben or (p['A'], p['L'], p['B'], p['M'], p['MH']); J = _gelenke(w, gr, hoch, tief)
    def feder(q, d, l, b, kn, reihe, i):
        o = (0, .10, 1); dunkel, hell = (c[0], c[1]) if reihe == 0 else (c[2], c[1]) if reihe == 1 else (c[3], c[4])
        if stil == 'feder': w.teil(blatt3(q, d, o, l, b, dunkel, hell, 'lanze', 8, .15, .10, .025, 'halm', zick=.07), kn, None if reihe else lambda P, N, C: C, (lambda P, N, C, q=q, d=d, l=l: lin(p['G']) * (glut * maske((P - q) @ norm(d) / l, .55, 1.0))[:, None]) if glut and reihe == 0 else None, rund=False)
        elif stil == 'klinge': w.teil(blatt3(q, d, o, l, b * .72, c[3], c[4], 'lanze', 5, .30, .02, .05, 'metall'), kn, None, (lambda P, N, C, q=q, d=d: lin(p['G']) * (glut * maske(np.linalg.norm(np.cross(P - q, norm(d)), axis=1), .010, .003))[:, None]) if glut else None, rund=False)
        elif stil == 'kristall': w.teil(kris(q, q + norm(d) * l, b * .36, 5, dunkel, hell, .42, .45), kn, None, leucht(w, .55 if reihe else .30), rund=False)
        elif stil == 'flamme':
            z = np.cross(norm(d), V3(0, 0, 1)); g0, g1, aus = lin(p['G']), lin(p['GH']), lin(c[0]); L = [q, q + d * l * .35 + z * l * .05 * (-1) ** i, q + d * l * .70 - z * l * .05 * (-1) ** i, q + d * l * 1.05 + V3(0, .06 * l, 0)]
            def f(P, N, C, q=q, d=d, l=l): t = np.clip((P - q) @ norm(d) / l, 0, 1)[:, None]; return np.where(t < .35, g1 + (g0 - g1) * t / .35, g0 + (aus - g0) * (t - .35) / .65)
            w.teil(rohr(spline(a3(L), 4), lambda t: b * .55 * np.sin(np.pi * np.clip(t * .82 + .18, 0, 1)) ** 1.1 + .001, 7 / S.q, 'weiss', '#ffffff', quer=[(cos(a), .42 * sin(a)) for a in np.linspace(0, TAU, 8)[:-1]], up=(0, 0, 1), streu=0), kn, f, lambda P, N, C, f=f: f(P, N, C) * (.95 if reihe == 0 else .7), rund=False)
        elif stil == 'blatt': w.teil(blatt3(q, d, o, l * .86, b * 1.7, dunkel, hell, 'eiche' if i % 2 else 'spitz', 8, .20, .14, .025, 'blatt'), kn, None, (lambda P, N, C: C * glut) if glut else None, rund=False)
    for s in (1, -1):
        A = J[s]; X = lambda k, t: A[k] * (1 - t) + A[k + 1] * t; z = V3(0, 0, .012 * gr)
        w.teil(rohr(spline(a3(A), 5), lambda t: (.034 - .022 * t) * gr, 9 / S.q, 'metall' if stil in ('klinge', 'kristall') else 'fell' if 0 else 'leder', c[3] if stil in ('klinge', 'kristall') else c[2]), lambda P, A=A, s=s: _armgewicht(P, A, s))
        for r in range(lage):
            f = (1, .60, .34)[r]; dz = z * (r * 1.6)
            for i in range(n[0]): t = i / (n[0] - 1); a = D2(166 - 104 * t - 20 * hoch * t); d = norm(V3(s * np.sin(a), np.cos(a), -.16)); l = (.44 + .22 * np.sin(np.pi * (t * .72 + .10))) * gr * f; feder(X(2, .08 + .90 * t) + dz, d, l, .092 * gr * breite * (1.15 if r else 1), f'Fl{s}2', r, i)
            for i in range(n[1]): t = (i + .5) / n[1]; d = norm(V3(s * (.05 + .28 * t), -1, -.14)); feder(X(1, t) + dz, d, (.36 + .08 * t) * gr * f, .088 * gr * breite * (1.15 if r else 1), f'Fl{s}1', r, i)
            for i in range(n[2]): t = (i + .7) / n[2]; d = norm(V3(s * .06 * t, -1, -.10)); feder(X(0, t) + dz, d, (.26 + .10 * t) * gr * f, .084 * gr * breite * (1.15 if r else 1), f'Fl{s}0', r, i)
        q = A[2] + V3(0, .012, .045) * gr; w.edel(f'Fl{s}2', q, (0, .2, 1), (0, 1, 0), .024 * gr, .036 * gr, .018); w.edel(f'Fl{s}1', A[1] + V3(0, .01, .05) * gr, (0, .2, 1), (0, 1, 0), .018 * gr, .027 * gr, .014)
    schlag(w, je, weit); return J


def _armgewicht(P, A, s, kn='Fl'):
    L = [0, *np.cumsum([np.linalg.norm(A[i + 1] - A[i]) for i in range(3)])]
    d = np.stack([np.linalg.norm(P - A[i] - np.outer(np.clip((P - A[i]) @ norm(A[i + 1] - A[i]), 0, L[i + 1] - L[i]), norm(A[i + 1] - A[i])), axis=1) for i in range(3)], 1); g = np.exp(-d / .02); g /= g.sum(1, keepdims=True); return {f'{kn}{s}{i}': g[:, i] for i in range(3)}


def haeute(w, gr=1.0, hoch=.6, c0=None, c1=None, ader=None, finger=4, je=.9, krallen=True, glut=.5, tief=-.17, weit=26):
    """Lederschwingen: Arm, Finger, gespannte Haut mit Adern und gezacktem Rand."""
    p = w.p; c0 = c0 or p['D']; c1 = c1 or p['A']; ader = ader or p['G']; J = _gelenke(w, gr, hoch, tief); sy = w.P['Arm1'][1]
    for s in (1, -1):
        A = J[s]; W_ = A[2]; T = [W_ + V3(s * x, y, z) * gr for x, y, z in ((.58, .16, -.05), (.60, -.34, -.06), (.30, -.66, -.05), (-.08, -.80, -.03))] + [V3(s * .13, sy - .46 * gr, tief - .06)]; Bs = [W_] * 4 + [A[0] + V3(0, -.04, 0)]; n = len(T)
        def form(u, v, T=T, Bs=Bs, A=A):
            x = np.clip(v, 0, 1) * (n - 1); i = np.clip(x.astype(int), 0, n - 2); f = (x - i)[..., None]; b = a3(Bs)[i] * (1 - f) + a3(Bs)[i + 1] * f
            m = (i == n - 2)[..., None]; arm = np.where(f < .55, A[2] + (A[1] - A[2]) * f / .55, A[1] + (Bs[-1] - A[1]) * (f - .55) / .45); b = np.where(m, arm, b); e = a3(T)[i] * (1 - f) + a3(T)[i + 1] * f; h = .20 * np.sin(np.pi * f) ** .8; return b + (e - b) * (u[..., None] * (1 - h)) + V3(0, 0, -.10 * gr) * np.sin(np.pi * f) * np.sin(np.pi * np.clip(u, 0, 1))[..., None] * .7
        def gew(u, v): x = v * (n - 1); a = np.clip((x - 2.4) / 1.0, 0, 1); b = np.clip((x - 3.45) / .55, 0, 1); return {f'Fl{s}2': 1 - a, f'Fl{s}1': a * (1 - b), f'Fl{s}0': b}
        m, g_, uv = tuch(form, gew, 12, 9 * (n - 1), .010 * gr, 'leder')
        def mal(P, N, C, uv=uv): u, v = uv(P).T; f = np.abs(((v * (n - 1)) % 1) - .5) * 2; q = S3.nz(P, 8, 4, 3); C = C * rampe((c0, c1, c1, c0), np.clip(u + .15 * q, 0, 1)); z = maske(np.abs(np.sin(u * 13 + 5 * f + 2.5 * q)), .16, .03) * maske(u, .12, .3); return misch(C, farbe(c1, 1.7), .5 * z)
        def gl(P, N, C, uv=uv): u, v = uv(P).T; f = np.abs(((v * (n - 1)) % 1) - .5) * 2; q = S3.nz(P, 8, 4, 3); return lin(ader) * (glut * (maske(np.abs(np.sin(u * 13 + 5 * f + 2.5 * q)), .13, .02) * maske(u, .15, .4) + .8 * maske(u, .90, 1.0)))[:, None]
        w.teil(m, g_, mal, gl if glut else None, rund=False); w.teil(rohr(spline(a3(A[:3]), 6), lambda t: (.050 - .024 * t) * gr, 10 / S.q, 'leder', c0), lambda P, A=A, s=s: _armgewicht(P, A, s))
        for i, t in enumerate(T[:4]): w.teil(rohr(spline(a3([W_, (W_ + t) / 2 + V3(0, .035, 0) * gr * (1 if i < 2 else 0), t + (t - W_) * .035]), 6), lambda q: (.024 - .019 * q) * gr, 8 / S.q, 'leder', farbe(c0, 1.3)), f'Fl{s}2' if i < 3 else f'Fl{s}1')
        if krallen: w.teil(dorn(W_ - V3(0, .01, 0), W_ + V3(s * .02, .20, .07) * gr, .030 * gr, p['M'], p['MH'], (-s * .15, 0, .1), 7, 5, 'metall'), f'Fl{s}2'); w.teil(reif(W_, T[0] - W_, .032 * gr, .035 * gr, .010, p['M'], 14), f'Fl{s}2')
    schlag(w, je, weit); return J


def falter(w, gr=1.0, c0=None, c1=None, c2=None, muster='falter', glut=.8, je=2.2, zerfetzt=0.0, stoff='samt'):
    """Schmetterlingsflügel: großer Ober- und kleiner Unterflügel je Seite, Adern und Augenflecke leuchten."""
    p = w.p; c0, c1, c2 = c0 or p['D'], c1 or p['A'], c2 or p['L']; sy = w.P['Arm1'][1]
    for s in (1, -1):
        for k, (a0, a1, R, y, form) in enumerate(((2, 88, .98, .02, lambda t: (.60 + .40 * np.sin(np.pi * np.clip(t * .72 + .34, 0, 1)) ** 1.5) * (1 - .10 * np.cos(t * 26) ** 8)), (92, 158, .72, -.06, lambda t: (.72 + .28 * np.sin(np.pi * t)) * (1 + .42 * np.exp(-((t - .80) / .09) ** 2)) * (1 - .08 * np.cos(t * 20) ** 8)))):
            kn = w.knochen(f'Falt{s}{k}', 'Body', (s * .07, sy + y, -.18 * w.breit)); B_ = V3(s * .07, sy + y, -.18 * w.breit - .010 * k)
            def fo(u, v, s=s, a0=a0, a1=a1, R=R, form=form, B_=B_): a = D2(a0 + (a1 - a0) * v); r = u * R * gr * form(v); return np.stack([B_[0] + s * np.sin(a) * r, B_[1] + np.cos(a) * r, B_[2] - .18 * r + .05 * np.sin(u * 3) * np.sin(v * 3.1)], -1)
            m, g_, uv = tuch(fo, lambda u, v, kn=kn: {kn: 1 + 0 * u}, 18, 26, .007, stoff)
            def bild(P, uv=uv, k=k, fo=fo):
                u, v = uv(P).T; ad = maske(np.abs(np.sin((v * (7 if k == 0 else 5) + .16 * np.sin(u * 5)) * np.pi)), .10, .02) * maske(u, .06, .12) * maske(u, .80, .72); rand = maske(u + .02 * np.sin(v * 60), .80, .86); punkte = maske(np.hypot((u - .90) * 1.0, (((v * 11) % 1) - .5) * .16), .034, .022); au = np.hypot((u - .60), (v - (.62 if k == 0 else .5)) * .72); return u, v, ad, rand, punkte, au
            def mal(P, N, C, bild=bild): u, v, ad, rand, pk, au = bild(P); C = C * rampe((c2, c1, c1, c0), np.clip(u * 1.15, 0, 1)); C = misch(C, c0, .75 * ad); C = misch(C, c0, rand); C = misch(C, p['GH'], pk); C = misch(C, c0, maske(au, .150, .135)); C = misch(C, p['GH'], maske(au, .120, .105)); return misch(C, p['B'], maske(au, .070, .055))
            def gl(P, N, C, bild=bild): u, v, ad, rand, pk, au = bild(P); return lin(p['G']) * (glut * np.clip(.16 * maske(u, .8, .2) + .55 * ad + pk + .8 * maske(au, .120, .105) * maske(au, .055, .070), 0, 1))[:, None]
            w.teil(m, kn, mal, gl, rund=False); t = np.linspace(0, 1, 49); w.teil(rohr(fo(0 * t + 1, t), .0065 * gr, 6 / S.q, 'metall', p['MH']), kn); w.teil(rohr(fo(t[::3], 0 * t[::3]), lambda q: .012 * (1 - .6 * q) * gr, 6 / S.q, 'metall', p['M']), kn)
    def takt(c):
        k = KRAFT.get(c, 1); m = runden(w, c, je * (.45 if c in ('Idle', 'Reden', 'Nicken', 'Winken') else 1.4))
        for s in (1, -1):
            for i in range(2): w.dazu(c, f'Falt{s}{i}', lambda p, i=i: (0 * p, s * (22 + (14 + 16 * k) * np.sin(p * TAU * m - .5 * i) - 18 * (oeffnung(w, c, p) - .3)), s * 4 * np.sin(p * TAU * m - .9)))
    w.takt.append(takt)


# ------------------------------------------------------------------ Räder und Bilder am Rücken
def radort(w, y=.12, z=-.34, kn='Rad', eltern='Body'): c = V3(0, w.P['Arm1'][1] + y, z * w.breit); w.knochen(kn, eltern, c); return c
def ringel(w, kn, c, R, r, stoff='metall', f=None, glut=None, n=72, **k): w.teil(rohr([c + ei_(a) * R for a in np.linspace(0, TAU, n + 1)[:-1]], r, 8 / S.q, stoff, f or w.p['M'], geschlossen=True, **k), kn, None, glut)
def leuchtring(w, kn, c, R, r): ringel(w, kn, c, R, r, 'weiss', w.p['GH'], leucht(w, .95))


def uhrrad(w, R=.50):
    """Große schwebende Uhr: Zahnkranz, Ziffern aus Licht, drei Zeiger, dahinter ineinander greifende Räder."""
    p = w.p; c = radort(w); ringel(w, 'Rad', c, R, .022); ringel(w, 'Rad', c, R * .84, .008, f=p['MH']); leuchtring(w, 'Rad', c, R * .92, .009)
    for i in range(36): e = ei_(i * TAU / 36); w.teil(quader(.034, .046, .034, 'metall', .006, None, p['M']).mat(np.stack([np.cross(e, V3(0, 0, 1)), e, V3(0, 0, 1)], 1)).t(*(c + e * (R + .026))), 'Rad', rund=False)
    F = w.knochen('Zifferblatt', 'Body', c + V3(0, 0, .02))
    for i in range(12): e = ei_(i * TAU / 12); q = c + e * R * .70 + V3(0, 0, .02); A = np.stack([np.cross(e, V3(0, 0, 1)), e, V3(0, 0, 1)], 1); w.teil(platte(raute2d(.022 if i % 3 else .034, .044 if i % 3 else .072), .014, .004, 'weiss', p['GH']).mat(A).t(*q), F, None, leucht(w, 1.0), rund=False)
    for nm, l, b, je in (('Zeiger1', .30, .030, .06), ('Zeiger2', .42, .022, .36), ('Zeiger3', .46, .010, .72)): kn = w.knochen(nm, 'Body', c); w.teil(blatt3(c + V3(0, -.05, .045 + .012 * len(nm[6:])), (0, 1, 0), (0, 0, 1), l * R / .5, b * 2, p['MH'], '#ffffff', 'lanze', 5, .25, 0, .05, 'metall'), kn, rund=False); dreher(w, kn, 'z', -je)
    w.teil(kugelteil(c + V3(0, 0, .05), (.040, .040, .022), p['MH'], 16, 'metall'), F); dreher(w, 'Rad', 'z', .05)
    for i, (x, y, r, z) in enumerate(((.38, .36, .17, -.05), (-.42, .28, .13, -.06), (-.30, -.42, .16, -.05), (.44, -.30, .12, -.06))): zahnrad(w, w.knochen(f'Zahn{i}', 'Body', c + V3(x, y, z)), c + V3(x, y, z), r); dreher(w, f'Zahn{i}', 'z', (.22 if i % 2 else -.17))


def zahnrad(w, kn, c, r, achse=(0, 0, 1), zaehne=None, f=None, d=.026):
    p = w.p; o = Ort(c, achse, (0, 1, 0) if abs(achse[1]) < .9 else (0, 0, 1)); n = zaehne or max(8, int(r * 90)); ring_ = [ei_(a) * q for i in range(n) for a, q in ((TAU * (i - .28) / n, r * .86), (TAU * (i - .17) / n, r), (TAU * (i + .17) / n, r), (TAU * (i + .28) / n, r * .86))]; w.teil(o.m(platte(np.array(ring_)[::-1, :2], d, .004, 'metall', f or p['M'])), kn, lambda P, N, C: C * np.where(np.abs(np.linalg.norm(P - c, axis=1) / r - .62)[:, None] < .10, .55, 1), rund=False); w.teil(o.m(reif((0, 0, 0), (0, 0, 1), r * .24, d * 1.7, .012, p['MH'], 18, vorn=(0, 1, 0))), kn)
    for i in range(5): e = ei_(i * TAU / 5); w.teil(o.m(kugelteil(tuple(e * r * .62 + V3(0, 0, d * .5)), (.012, .012, .008), p['MH'], 8, 'metall')), kn)


def sonnenrad(w, R=.44, strahlen=16, gesicht=False, finster=False, y=.16, lang=.26):
    """Sonnenscheibe (oder schwarze Sonne) mit züngelnden Strahlen aus Gold und Licht."""
    p = w.p; c = radort(w, y, z=-.41 if finster else -.34); ringel(w, 'Rad', c, R, .020); ringel(w, 'Rad', c, R * .88, .007, f=p['MH']); K_ = w.knochen('Korona', 'Body', c)
    if finster: w.teil(kugelteil((0, 0, 0), (R * .80, R * .80, .030), '#0a0610', 34).t(*(c - V3(0, 0, .01))), K_, lambda P, N, C: misch(C, p['G'], maske(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) / R, .70, .79)), lambda P, N, C: lin(p['G']) * maske(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) / R, .66, .79)[:, None])
    else: leuchtring(w, 'Rad', c, R * .76, .010)
    for i in range(strahlen):
        a = i * TAU / strahlen; e = ei_(a); q = np.cross(e, V3(0, 0, 1)); l = lang * (1.0 if i % 2 == 0 else .62)
        w.teil(blatt3(c + e * R, e, (0, 0, 1), l, .080 if i % 2 == 0 else .050, p['M'], p['MH'], 'lanze', 7, .25, 0, .05, 'metall'), 'Rad', rund=False)
        w.teil(rohr(spline(a3([c + e * R * 1.0, c + e * (R + l * .35) + q * .022, c + e * (R + l * .7) - q * .022, c + e * (R + l * 1.12)]), 4), lambda t: .016 * np.sin(np.pi * np.clip(t * .8 + .2, 0, 1)) + .001, 6 / S.q, 'weiss', p['GH']).mat(rotm_(0, 0, 0)).t(0, 0, .022), K_, None, leucht(w, .9)) if i % 2 == 0 else None
    dreher(w, 'Rad', 'z', .06); dreher(w, K_, 'z', -.09); return c


def mondrad(w, R=.52, dicke=.42, dreh_=-28, sterne=5, y=.14, f=None):
    """Riesige Mondsichel mit Kratern, darin hängende Sterne."""
    p = w.p; c = radort(w, y); m = platte(mond2d(R, dicke, 40), .055, .016, 'metall', f or p['MH'], woelb=0.0).r(0, 0, dreh_).t(*c)
    def mal(P, N, C): q = P - c; n = S3.zellen(P, 11, 5)[:, 0]; k = maske(n, .30, .16); return misch(C * (1 + .12 * S3.nz(P, 9, 3, 3))[:, None], p['M'], .5 * k)
    w.teil(m, 'Rad', mal, lambda P, N, C: lin(p['G']) * (.12 + .35 * maske(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) / R, .80, 1.0))[:, None]); wiegt(w, 'Rad', (0, 0, 7), .18); w.zauber.append('Rad')
    for i in range(sterne): x = (i - (sterne - 1) / 2) * .16; q = c + V3(x, R * .55 - abs(x) * .55, .03); l = .16 + .10 * ((i * 2) % 3) / 2; kn = w.knochen(f'Haeng{i}', 'Rad', q, (45, 2.6, 1.4)); w.spitze[kn] = V3(0, -l, 0); w.teil(rohr([q, q - V3(0, l, 0)], .0030, 4, 'seil', p['MH']), kn); [w.teil(_stern3(.040 + .010 * (i % 2), .016, 5, p['GH']).mat(np.diag([1, 1, k])).t(*(q - V3(0, l + .03, 0))), kn, None, leucht(w), rund=False) for k in (1, -1)]
    return c


def flockenrad(w, R=.60, y=.12):
    """Schneekristall aus Eis, sechs Arme mit Seitenästen."""
    p = w.p; c = radort(w, y); leuchtring(w, 'Rad', c, R * .30, .010)
    for i in range(6):
        e = ei_(i * TAU / 6); q = np.cross(e, V3(0, 0, 1)); w.teil(kris(c + e * .04, c + e * R, .034, 6, p['A'], '#ffffff', .30, .8), 'Rad', None, leucht(w, .45), rund=False)
        for t, l in ((.34, .16), (.56, .20), (.78, .12)):
            for g_ in (1, -1): a = c + e * R * t; w.teil(kris(a, a + (e * .62 + q * g_ * .78) * l * R / .6, .019, 5, p['L'], '#ffffff', .35, .7), 'Rad', None, leucht(w, .55), rund=False)
        w.edel('Rad', c + e * R * .30 + V3(0, 0, .03), (0, 0, 1), e, .022, .034, .016)
    dreher(w, 'Rad', 'z', .07); return c


def lotusrad(w, R=.52, lagen=3, n=11, y=.10, blatt='oval', c0=None, c1=None):
    """Blütenrad: drei gegenläufige Lagen Blütenblätter mit leuchtenden Spitzen."""
    p = w.p; c = radort(w, y); c0, c1 = c0 or p['A'], c1 or p['L']
    for L_ in range(lagen):
        kn = w.knochen(f'Lotus{L_}', 'Body', c + V3(0, 0, .02 * L_)); r = R * (1 - .24 * L_)
        for i in range(n): e = ei_((i + .5 * (L_ % 2)) * TAU / n); w.teil(blatt3(c + e * r * .30 + V3(0, 0, .03 * L_), e + V3(0, 0, .10 + .12 * L_), (0, 0, 1), r * .74, r * .36, c0, c1, blatt, 8, .18, -.10, .03, 'bluete'), kn, None, lambda P, N, C, r=r: lin(p['G']) * (.55 * maske(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) / r, .82, 1.04))[:, None], rund=False)
        dreher(w, kn, 'z', .05 * (-1) ** L_)
    ringel(w, 'Rad', c + V3(0, 0, .06), R * .26, .016); w.zauber.append('Rad'); return c


def muschelrad(w, R=.62, y=-.10):
    """Jakobsmuschel als Thronlehne: Rippen, Perlen am Rand."""
    p = w.p; c = radort(w, y, -.26); n = 13
    def fo(u, v): a = D2(-100 + 200 * v); k = np.abs(np.sin(v * n * np.pi)); r = R * u * (1 - .10 * np.abs(a / 1.75) ** 2) * (1 + .05 * k * u); return np.stack([c[0] + np.sin(a) * r * 1.08, c[1] + np.cos(a) * r - .05, c[2] - .10 + .22 * u ** 2.2 + .030 * k * u], -1)
    m, g_, uv = tuch(fo, lambda u, v: {'Rad': 1 + 0 * u}, 14, n * 4, .016, 'weiss')
    def mal(P, N, C): u, v = uv(P).T; k = np.abs(np.sin(v * n * np.pi)); return misch(C * rampe((p['L'], '#fff4e8', p['L'], p['A']), np.clip(u, 0, 1)) * (.72 + .30 * k)[:, None], p['MH'], maske(u, .94, .975))
    w.teil(m, 'Rad', mal, lambda P, N, C: lin(p['G']) * (.35 * maske(uv(P)[:, 0], .55, 1.0))[:, None], rund=False)
    for i in range(n + 1): q = fo(np.array([1.02]), np.array([i / n]))[0]; w.teil(kugelteil(q, .030 if i % 2 else .022, '#fff6ff', 12), 'Rad', None, leucht(w, .28))
    wiegt(w, 'Rad', (2.5, 0, 0), .2); return c


def torrad(w, y=-.06, r='#d8301c'):
    """Torii mit Seil, Papierstreifen und zwei Glocken."""
    p = w.p; c = radort(w, y, -.36); B_ = lambda m, *q: w.teil(m.t(*(c + V3(*(q or (0, 0, 0))))), 'Rad')
    for s in (1, -1): B_(rohr([(s * .50, -.62, 0), (s * .43, .52, 0)], .036, 14 / S.q, 'eiche', r)); B_(reif((s * .50, -.60, 0), (0, 1, 0), .042, .06, .012, p['D'], 16))
    f = lambda x, h: h + .085 * np.abs(x / .70) ** 2.2
    for h, d, b, c_ in ((.62, .052, .075, p['D']), (.545, .034, .060, r)): B_(rohr([(x, f(x, h), 0) for x in np.linspace(-.70, .70, 21)], 1.0, 4, 'eiche', c_, quer=[(-d / 2, -b / 2), (d / 2, -b / 2), (d / 2, b / 2), (-d / 2, b / 2)][::-1], up=(0, 0, 1)))
    B_(quader(1.04, .052, .044, 'eiche', .006, None, r), 0, .34, 0); B_(quader(.13, .16, .050, 'eiche', .008, None, p['M']), 0, .44, 0); w.edel('Rad', c + V3(0, .44, .03), (0, 0, 1), (0, 1, 0), .026, .040, .016)
    w.teil(rohr([c + V3(x, .28 - .07 * (1 - (x / .42) ** 2), .05) for x in np.linspace(-.42, .42, 21)], .020, 8 / S.q, 'seil', '#f4e6c0'), 'Rad')
    for i in range(4): x = -.27 + .18 * i; q = c + V3(x, .28 - .07 * (1 - (x / .42) ** 2), .055); kn = w.knochen(f'Haeng{i}', 'Rad', q, (50, 3, 1.2)); w.spitze[kn] = V3(0, -.16, 0); [w.teil(quader(.050, .052, .004, 'papier', .001, None, '#fffaf0').t(*(q - V3((-1) ** j * .014, .045 + .046 * j, 0))), kn, rund=False) for j in range(3)]
    for s in (1, -1): q = c + V3(s * .58, .60, 0); kn = w.knochen(f'Gl{s}', 'Rad', q, (55, 2.8, 1.3)); w.spitze[kn] = V3(0, -.14, 0); w.teil(rohr([q, q - V3(0, .06, 0)], .005, 5, 'seil', p['MH']), kn); glocke(w, kn, q - V3(0, .10, 0), .044)
    return c


def spinnenbeine(w, c0=None, c1=None, gr=1.0):
    """Acht gegliederte Beine aus dem Rücken, die sich einzeln heben."""
    p = w.p; c0, c1 = c0 or p['D'], c1 or p['L']; sy = w.P['Arm1'][1]; g = w.g('spinne', 'chitin', anteil=1.0, vox=.009, k=.012, amp=1.2, mass=.6); g.ei('Body', (0, sy - .12, -.24), (.12, .20, .10), c0, None, .03)
    for s in (1, -1):
        for i, (a, l) in enumerate(((58, 1.0), (30, 1.08), (2, 1.0), (-28, .86))):
            a = D2(a); w0 = V3(s * .08, sy - .06 - .06 * i, -.26); k1 = w0 + V3(s * np.cos(a) * .42, np.sin(a) * .42 + .14, -.16) * l * gr; k2 = k1 + V3(s * np.cos(a * .6) * .34, np.sin(a) * .20 - .10, .10) * l * gr; e = k2 + V3(s * .10, -.40, .20) * l * gr; A, B_ = w.knochen(f'Sp{s}{i}a', 'Body', w0), w.knochen(f'Sp{s}{i}b', f'Sp{s}{i}a', k1)
            g.kette([A, A, B_, B_], [(*w0, .032), (*((w0 + k1) / 2), .038), (*k1, .026), (*k2, .022), (*e, .004)], [c0, c0, c0, c1]); [w.teil(kugelteil(q, r, p['M'], 10, 'metall'), kn) for q, r, kn in ((k1, .032, B_), (k2, .026, B_))]
            m = k1 * .5 + w0 * .5; w.teil(dorn(m, m + V3(0, .10, -.05), .012, c0, p['G'], n=5, seg=3), A, None, leucht(w, .3)); ph = i * 1.7 + (0 if s > 0 else 2.3)
            w.takt.append(lambda c, A=A, B_=B_, s=s, ph=ph: (w.dazu(c, A, lambda p: (4 * sin(p * TAU * runden(w, c, .7) + ph), 0 * p, s * (4 + 9 * KRAFT.get(c, 1)) * sin(p * TAU * runden(w, c, .7) + ph))), w.dazu(c, B_, lambda p: (0 * p, 0 * p, s * (5 + 11 * KRAFT.get(c, 1)) * sin(p * TAU * runden(w, c, .7) + ph - 1)))))
    g.glut = lambda P, C, N, g=None: lin(p['G']) * (.55 * maske(np.abs(np.sin(P[:, 1] * 34 + P[:, 0] * 20)), .12, .02))[:, None]


def netz(w, R=.60, y=.12):
    p = w.p; c = radort(w, y, -.36); n = 12
    for i in range(n): e = ei_((i + .3 * (i % 2)) * TAU / n); w.teil(rohr([c, c + e * R * (1 + .10 * (i % 3))], .0055, 5, 'seil', '#f0e8ff'), 'Rad', None, leucht(w, .5))
    for r in (.18, .32, .47, .63, .80): w.teil(rohr([c + ei_((i / 2 + .3 * ((i // 2) % 2)) * TAU / n) * R * r * (1 if i % 2 == 0 else .90) + V3(0, 0, .004) for i in range(2 * n)], .0042, 5, 'seil', '#f0e8ff', geschlossen=True), 'Rad', None, leucht(w, .45))
    for i in range(9): a = i * 2.4; w.teil(kugelteil(c + ei_(a) * R * (.3 + .06 * i), .012, p['GH'], 8), 'Rad', None, leucht(w))
    wiegt(w, 'Rad', (0, 0, 5), .15); w.zauber.append('Rad')


def armillar(w, R=.66, n=3, y=1.02, dick=.012, sterne=True):
    """Große Ringe, die um die ganze Figur kreisen, mit Planeten: hinten hoch wie ein Schein, vorn tief, damit das Gesicht frei bleibt."""
    p = w.p; c = V3(0, y, 0)
    for i in range(n):
        a = w.knochen(f'Bogen{i}', 'Body', c); kn = w.knochen(f'Bogen{i}r', a, c); r = R * (1 + .10 * i); A = rotm_((-64, -74, -58)[i], 0, (24, -30, 78)[i]); w.teil(rohr([c + A @ (ei_(t) * r) for t in np.linspace(0, TAU, 97)[:-1]], dick * (1 - .2 * i), 7 / S.q, 'metall', p['M'] if i % 2 else p['MH'], geschlossen=True), kn, None, lambda P, N, C: lin(p['G']) * .16 + 0 * C)
        for j in range(24): t = j * TAU / 24; q = c + A @ (ei_(t) * (r + .010)); w.teil(kugelteil(q, .0085, p['MH'], 6, 'metall'), kn) if j % 6 else None
        if sterne: q = c + A @ (ei_(.9 + i * 2) * r); planet(w, kn, q, (.062, .046, .054)[i], i)
        ax = 'y'; w.takt.append(lambda c_, kn=kn, i=i, A=A: _umachse(w, c_, kn, A @ V3(0, 0, 1), runden(w, c_, (.16, .22, .12)[i]) * (-1) ** i)); w.zauber.append(a); wiegt(w, a, (5, 0, 5), .16, i)


def _umachse(w, c, kn, achse, m):
    cl = w.clips[c]; t = cl['t'] / cl['t'][-1] * TAU * m / 2; a = norm(a3(achse)); q = np.concatenate([np.sin(t)[:, None] * a, np.cos(t)[:, None]], 1); cl['rot'][kn] = qm(cl['rot'].get(kn, np.tile([0, 0, 0, 1.0], (len(t), 1))), q)


def planet(w, kn, c, r, art=0, ringe=None):
    p = w.p; F = ((p['A'], p['L'], p['GH']), (p['B'], p['MH'], '#ffffff'), (p['D'], p['G'], p['L']))[art % 3]; w.teil(kugelteil(c, r, '#ffffff', 20), kn, lambda P, N, C: C * rampe(F + F[:1], np.clip(.5 + .5 * np.sin((P[:, 1] - c[1]) / r * 5 + 1.6 * S3.nz(P / r, 1.3, 3, 3)), 0, 1)), lambda P, N, C: C * .35)
    if ringe if ringe is not None else art % 2 == 0: A = rotm_(68, 0, 18); w.teil(rohr([c + A @ (ei_(t) * r * 1.65) for t in np.linspace(0, TAU, 41)[:-1]], 1.0, 4, 'metall', p['MH'], quer=[(-r * .26, -.002), (r * .26, -.002), (r * .26, .002), (-r * .26, .002)], up=tuple(A @ V3(0, 0, 1)), geschlossen=True), kn, None, leucht(w, .25))


def baender(w, c0=None, c1=None, breit=.13, lang=1.15, hoch=.55):
    """Schwebendes Seidenband: Bogen hinter dem Kopf, beide Enden wehen weit nach unten."""
    p = w.p; c0, c1 = c0 or p['L'], c1 or p['A']; sy = w.P['Arm1'][1]; hy = w.P['Body'][1]; kn0 = w.knochen('Band', 'Body', (0, sy + .1, -.25)); huepft(w, 'Band', .025, .3, weg=False)
    for s in (1, -1):
        L = spline(a3([(0, sy + hoch + .30, -.34), (s * .34, sy + hoch + .16, -.36), (s * .56, sy + .22, -.26), (s * .62, sy - .10, -.04), (s * .66, hy + .06, -.16), (s * .78, hy - .20 * lang, -.34), (s * .98, hy - .42 * lang, -.44)]), 6); n = len(L); K = ['Band']
        for i in range(4): j = int(n * (.42 + .15 * i)); K.append(w.knochen(f'Band{s}{i}', K[-1], L[j], (70 - 8 * i, 4.6, .35))); 
        w.spitze[K[-1]] = L[-1] - L[int(n * .87)]; idx = np.r_[0, [int(n * (.42 + .15 * i)) for i in range(4)]] / n
        def fo(u, v, L=L, s=s): x = np.clip(u, 0, 1) * (n - 1); i = np.clip(x.astype(int), 0, n - 2); f = (x - i)[..., None]; q = L[i] * (1 - f) + L[i + 1] * f; b = breit * (.55 + .45 * np.sin(np.pi * np.clip(u * .9 + .08, 0, 1))) * (1 - .35 * u ** 6); dr = 1.0 + 1.2 * np.sin(u * 4.5); o = np.stack([s * np.cos(dr) * .5, np.sin(dr) * .5 + .2, np.cos(dr * .7)], -1); return q + norm(o) * ((v - .5) * b)[..., None]
        def ge(u, v, K=K, idx=idx): i = np.clip(np.searchsorted(idx, u, 'right') - 1, 0, 4); nx = np.minimum(i + 1, 4); a = np.where(i < 4, np.clip((u - idx[i]) / np.maximum(idx[nx] - idx[i], 1e-6), 0, 1), 0) ** 2 * .9; return {k: (i == j) * (1 - a) + (nx == j) * (i < 4) * a + (i == 4) * (j == 4) * 0 for j, k in enumerate(K)}
        bahn(w, fo, ge, c0, .10, 40, 7, .006, r=.0045, innen=c1, muster=lambda u, v, C, P: misch(C, p['MH'], _motiv(w.mu, ((u * 22) % 1 - .5) * .08, (v - .5) * breit, .020)))


def schweif(w, L, r, c0, c1, kn='Schw', eltern='Body', art='schuppen', stachel=True, feder=(120, 7, .3), spitze_=None, name='schweif', quaste=None):
    """Schwanz entlang der Punkte L mit nachschwingenden Knochen."""
    p = w.p; g = w.g(name, art, anteil=.8, vox=.010, k=.02, amp=1.0, mass=.7); P = a3(L); n = len(P); K = [eltern]
    for i in range(1, n - 1): K.append(w.knochen(f'{kn}{i}', K[-1] if i > 1 else eltern, P[i], (feder[0] - 14 * i, feder[1] - .6 * i, feder[2])))
    w.spitze[K[-1]] = P[-1] - P[-2]; Q = spline(P, 4); t = np.linspace(0, 1, len(Q)); g.kette([K[min(n - 2, int(x * (n - 1)))] for x in t[:-1]], [(*q, r * (1 - x) ** .7 + .008) for q, x in zip(Q, t)], [lin(c0) * (1 - x) + lin(c1) * x for x in t[:-1]])
    if stachel:
        for i in range(1, len(Q) - 1): w.teil(dorn(Q[i] + V3(0, r * (1 - t[i]) ** .7 * .5, 0), Q[i] + V3(0, r * (1 - t[i]) ** .7 + .07 * (1 - .5 * t[i]), -.03), .018 * (1 - .4 * t[i]), p['M'], p['MH'], n=5, seg=3, stoff='knochen'), K[min(n - 2, int(t[i] * (n - 1)))])
    if quaste: quaste(K[-1], P[-1], norm(P[-1] - P[-2]))
    ph = 0; [w.takt.append(lambda c, k=k, i=i: w.dazu(c, k, lambda p, m=runden(w, c, .5): (3 * sin(p * TAU * m - i * .7), (7 + 3 * i) * sin(p * TAU * m - i * .8), 0 * p))) for i, k in enumerate(K[1:])]; return K, P


def schlange(w, L=None, r=.075, c0=None, c1=None, kopf_=None, mähne=True, gr=.24, blick=(.05, -.05, 1), n=11, schuppen=True, beine=True):
    """Langer Drache oder Schlange, der sich um die Figur windet; der Leib wellt sich, der Kopf wacht über der linken Schulter."""
    p = w.p; c0, c1 = c0 or p['A'], c1 or p['L']; sy = w.P['Arm1'][1]
    L = L or [(.36, .10, .40), (.02, .20, .54), (-.42, .30, .42), (-.66, .40, .02), (-.44, .52, -.40), (.04, .66, -.56), (.52, .84, -.40), (.68, 1.06, -.12), (.56, sy + .22, -.34), (.30, sy + .50, -.44), (.40, sy + .74, -.26), (.52, sy + .74, .02)]
    Q = spline(a3(L), 5); t = np.linspace(0, 1, len(Q)); R = r * (np.clip(t * 5, .10, 1) ** .7) * np.where(t > .9, 1 - 1.5 * (t - .9), 1); w.knochen('Schl', 'Root', (0, 0, 0)); K = [w.knochen(f'Schl{i}', 'Schl', Q[int((i + .5) / n * (len(Q) - 1))]) for i in range(n)]; g = w.g('schlange', 'schuppen' if schuppen else 'haut', anteil=1.5, vox=.010, k=.02, amp=1.1, mass=.62)
    g.kette([K[min(n - 1, int(x * n))] for x in t[:-1]], [(*q, x) for q, x in zip(Q, R)], c0); T = norm(np.gradient(Q, axis=0)); up = np.tile(V3(0, 1, 0), (len(Q), 1)); up = norm(up - T * (up * T).sum(1, keepdims=True)); aus = norm(Q * [1, 0, 1]); up = norm(up * .8 + aus * .3)
    from scipy.spatial import cKDTree; baum = cKDTree(Q); g.malen.append(lambda P, C, N, g_: (lambda j: misch(C, c1, .9 * maske(((P - Q[j]) * up[j]).sum(1) / R[j], -.25, -.62)))(baum.query(P)[1]))
    for i in range(3, len(Q) - 2, 1 if mähne else 2):
        k = K[min(n - 1, int(t[i] * n))]
        if mähne: w.teil(blatt3(Q[i] + up[i] * R[i] * .70, up[i] * 1.0 - T[i] * (.55 + .25 * (i % 2)), np.cross(T[i], up[i]), R[i] * (2.5 if i % 2 else 1.9), R[i] * 1.25, p['M'], p['G'] if i % 2 else p['MH'], 'lanze', 5, .2, .1, .06, 'halm'), k, None, (lambda P, N, C: C * .35) if i % 2 else None, rund=False)
        else: w.teil(dorn(Q[i] + up[i] * R[i] * .7, Q[i] + up[i] * R[i] * 1.6 - T[i] * R[i] * .5, R[i] * .22, p['M'], p['MH'], n=5, seg=3, stoff='knochen'), k)
    if beine:
        for x in (.30, .62):
            i = int(x * (len(Q) - 1)); k = K[min(n - 1, int(t[i] * n))]; se = np.cross(T[i], up[i])
            for s in (1, -1): q = Q[i] + se * s * R[i] * .7 - up[i] * R[i] * .4; e = q + se * s * R[i] * 1.1 - up[i] * R[i] * .5 - T[i] * R[i] * .8; f = e - up[i] * R[i] * 1.2 + T[i] * R[i] * 1.0; g.kette(k, [(*q, R[i] * .55), (*e, R[i] * .34), (*f, R[i] * .26)], c0, k=.03); [w.teil(dorn(f, f + T[i] * R[i] * .9 - up[i] * R[i] * .25 + se * z * R[i] * .5, R[i] * .15, p['M'], p['MH'], n=5, seg=3, stoff='knochen'), k) for z in (-1, 0, 1)]
    o = Ort(Q[-1], blick, (0, 1, 0), gr); (kopf_ or drachenkopf)(w, g, K[-1], o, c0, c1)
    def takt(c):
        m = runden(w, c, .45); k = .6 + .4 * KRAFT.get(c, 1)
        for i, b in enumerate(K): w.schieb(c, b, lambda p, i=i: (.030 * k * sin(p * TAU * m - i * .9 + 1), .040 * k * sin(p * TAU * m - i * .9), .030 * k * cos(p * TAU * m - i * .9)))
        w.dazu(c, K[-1], lambda p: (5 * sin(p * TAU * m + 1), 9 * sin(p * TAU * m), 4 * sin(p * TAU * m - 1))); w.dazu(c, 'Schl', lambda p: (0 * p, 5 * sin(p * TAU * m), 0 * p))
    w.takt.append(takt); w.zauber.append('Schl'); return K


# ------------------------------------------------------------------ Köpfe und kleine Wesen
def auge_(w, kn, o, x, y, z, r, c=None): w.teil(kugelteil(o.v(x, y, z), r * o.gr, c or w.p['GH'], 10), kn, lambda P, N, C, q=o.v(x, y, z): misch(C, '#120810', maske(np.abs((P - q) @ o.A[:, 0]) / (r * o.gr), .26, .12) * maske((P - q) @ o.A[:, 2], 0, r * o.gr * .4)), leucht(w, .9))


def drachenkopf(w, g, kn, o, c0, c1, horn=None, maul=1.0):
    p = w.p; h0, h1 = horn or (p['M'], p['MH'])
    o.kette(g, kn, [(0, 0, -.25, .30), (0, .04, .10, .32), (0, .00, .48, .20), (0, -.04, .82, .155)], c0, k=.06); o.kette(g, kn, [(0, -.20, .05, .17), (0, -.27 - .06 * maul, .45, .12), (0, -.25 - .10 * maul, .76, .075)], c1, k=.04); o.ei(g, kn, (0, .04, .88), (.15, .10, .10), c0, k=.05); [o.ei(g, kn, (s * .07, .10, .95), (.035, .025, .04), '#20101c', k=.02, op=1) for s in (1, -1)]
    for s in (1, -1):
        o.kette(g, kn, [(s * .14, .24, .44, .055), (s * .24, .30, .20, .075), (s * .30, .30, -.10, .04)], c0, k=.03); auge_(w, kn, o, s * .205, .165, .34, .070)
        w.teil(rohr(spline(a3([o.v(s * .15, .24, .0), o.v(s * .24, .52, -.22), o.v(s * .30, .66, -.60), o.v(s * .24, .92, -.92)]), 5), lambda t: .085 * o.gr * (1 - t) ** .7 + .002, 8 / S.q, 'knochen', h0), kn, lambda P, N, C: misch(C, h1, maske(np.linalg.norm(P - o.c, axis=1) / o.gr, .5, 1.1))); w.teil(dorn(o.v(s * .28, .02, .0), o.v(s * .55, .10, -.38), .055 * o.gr, h0, h1, n=6, seg=3, stoff='knochen'), kn); w.teil(dorn(o.v(s * .22, -.18, .0), o.v(s * .42, -.24, -.36), .045 * o.gr, h0, h1, n=6, seg=3, stoff='knochen'), kn)
        for j in range(4): z = .42 + .14 * j; w.teil(dorn(o.v(s * (.165 - .03 * j), -.08, z), o.v(s * (.155 - .03 * j), -.20, z + .01), .024 * o.gr, '#fff8e8', '#ffffff', n=5, seg=2, stoff='knochen'), kn)
        w.teil(rohr(spline(a3([o.v(s * .10, -.02, .86), o.v(s * .34, .06, .98), o.v(s * .52, -.10, .70), o.v(s * .74, .04, .42)]), 5), lambda t: .018 * o.gr * (1 - .8 * t), 5, 'halm', p['MH']), kn)
        for j in range(5): w.teil(blatt3(o.v(s * (.10 + .05 * j), .26 - .11 * j, -.18), o.d(s * (.35 + .18 * j), .55 - .30 * j, -.9), o.d(s, .4, .3), .46 * o.gr, .13 * o.gr, p['B'], p['G'], 'lanze', 6, .2, .1, .04, 'halm'), kn, None, lambda P, N, C: C * .25, rund=False)


def schlangenkopf(w, g, kn, o, c0, c1):
    """Kobra: breite Haube, Giftzähne, gespaltene Zunge."""
    p = w.p; o.ei(g, kn, (0, -.35, -.20), (.58, .62, .10), c0, (10, 0, 0), k=.10); o.kette(g, kn, [(0, .0, -.18, .22), (0, .06, .12, .24), (0, .0, .44, .16)], c0, k=.06); o.kette(g, kn, [(0, -.14, .0, .13), (0, -.20, .36, .09)], c1, k=.03)
    for s in (1, -1): auge_(w, kn, o, s * .16, .12, .24, .055); w.teil(dorn(o.v(s * .07, -.05, .46), o.v(s * .065, -.24, .47), .022 * o.gr, '#ffffff', '#fff8e0', n=5, seg=2, stoff='knochen'), kn); w.teil(rohr([o.v(0, -.14, .46), o.v(0, -.16, .66), o.v(s * .07, -.13, .80)], .012 * o.gr, 4, 'weiss', '#e8305a'), kn)
    w.teil(platte(raute2d(.13, .19), .02, .006, 'weiss', p['GH']).s_(o.gr).mat(o.A).t(*o.v(0, -.32, -.08)), kn, None, leucht(w, .8), rund=False)


def schaedel(w, g, kn, o, c='#f4ead4', glut=True, kiefer=True):
    p = w.p; o.ei(g, kn, (0, .12, -.05), (.42, .40, .46), c, k=.05); o.kette(g, kn, [(-.20, -.10, .25, .12), (.20, -.10, .25, .12)], c, k=.05); o.ei(g, kn, (0, -.20, .22), (.21, .16, .20), c, k=.05)
    [o.ei(g, kn, (s * .165, .06, .40), (.125, .115, .16), '#1a0e18', (0, 0, s * 12), k=.02, op=1) for s in (1, -1)]; o.ei(g, kn, (0, -.10, .46), (.050, .075, .09), '#1a0e18', k=.02, op=1); [w.teil(o.m(quader(.055, .085, .05, 'knochen', .012, None, '#fffaf0'), ((i - 2.5) * .062, -.33, .34 - .02 * abs(i - 2.5))), kn) for i in range(6)]
    if kiefer: o.kette(g, kn, [(-.24, -.26, .0, .06), (-.14, -.47, .26, .07), (.14, -.47, .26, .07), (.24, -.26, .0, .06)], c, k=.04)
    if glut: [w.teil(kugelteil(o.v(s * .165, .05, .29), .070 * o.gr, p['GH'], 10), kn, None, leucht(w)) for s in (1, -1)]


def vogel(w, kn, o, c0, c1, c2='#e8c060', eule=False, schopf=False, je=2.4):
    """Kleiner Vogel (Blick +z) mit zwei schlagenden Flügeln."""
    g = w.g('tierchen', 'federn', anteil=.8, vox=.0085, k=.015, amp=.7, mass=.3); o.kette(g, kn, [(0, -.05, -.38, .16), (0, 0, .05, .30), (0, .14, .36, .20)], c0, k=.10); o.ei(g, kn, (0, .30, .50), (.24, .23, .24), c0, k=.08); o.ei(g, kn, (0, -.08, .18), (.24, .24, .26), c1, k=.06)
    if eule: [o.ei(g, kn, (s * .11, .32, .66), (.13, .14, .07), c1, k=.02) for s in (1, -1)]
    for s in (1, -1): auge_(w, kn, o, s * (.11 if eule else .17), .35, .70 if eule else .60, .062 if eule else .045)
    w.teil(dorn(o.v(0, .26, .66), o.v(0, .16 if not eule else .14, .98 if not eule else .84), .075 * o.gr, c2, farbe(c2, .5), n=6, seg=3, stoff='knochen'), kn); [w.teil(blatt3(o.v((i - 2) * .05, -.05, -.42), o.d((i - 2) * .22, -.05, -1), o.d(0, 1, 0), .62 * o.gr, .15 * o.gr, c0, c1, 'lanze', 5, .15, .1, .05, 'halm'), kn, rund=False) for i in range(5)]
    if schopf: [w.teil(blatt3(o.v(0, .46, .46 - .05 * i), o.d(0, 1, -.4 - .4 * i), o.d(1, 0, 0), .34 * o.gr, .10 * o.gr, c2, w.p['G'], 'lanze', 4, .15, .2, .05, 'halm'), kn, None, leucht(w, .4), rund=False) for i in range(3)]
    for s in (1, -1):
        b = w.knochen(f'{kn}F{s}', kn, o.v(s * .20, .10, .10)); w.takt.append(lambda c, b=b, s=s: w.dazu(c, b, lambda p, m=runden(w, c, je): tuple(o.A[:, 2] * 0) if 0 else (0 * p, 0 * p, s * (38 * sin(p * TAU * m) + 6))))
        for i in range(7): t = i / 6; w.teil(blatt3(o.v(s * (.18 + .62 * t), .12 + .10 * t, .14 - .10 * t), o.d(s * (.25 + .85 * t), .05, -1 + .75 * t), o.d(0, 1, 0), (.62 + .10 * t) * o.gr, .22 * o.gr, c0, c1 if i % 2 else farbe(c0, 1.4), 'lanze', 5, .15, .1, .05, 'halm'), b, rund=False)
        w.teil(rohr([o.v(s * .16, .12, .16), o.v(s * .50, .20, .16), o.v(s * .84, .24, .04)], lambda t: (.075 - .045 * t) * o.gr, 6, 'halm', c0), b)


def fledermaus(w, kn, o, c0, c1, je=3.0):
    g = w.g('tierchen', 'fell', anteil=.8, vox=.0085, k=.015, amp=.7, mass=.3); o.ei(g, kn, (0, 0, 0), (.28, .30, .26), c0, k=.05); [o.kette(g, kn, [(s * .13, .20, .02, .10), (s * .20, .48, .0, .015)], c0, k=.04) for s in (1, -1)]; [auge_(w, kn, o, s * .11, .04, .24, .055) for s in (1, -1)]; [w.teil(dorn(o.v(s * .06, -.10, .25), o.v(s * .055, -.22, .27), .022 * o.gr, '#ffffff', '#ffffff', n=4, seg=2, stoff='knochen'), kn) for s in (1, -1)]
    for s in (1, -1):
        b = w.knochen(f'{kn}F{s}', kn, o.v(s * .20, .06, 0)); T = [o.v(s * x, y, -.05) for x, y in ((1.25, .42), (1.10, -.18), (.68, -.34), (.22, -.26))]; W_ = o.v(s * .62, .36, 0); Bs = [W_, W_, W_, o.v(s * .18, .10, 0)]
        def fo(u, v, T=T, Bs=Bs): x = np.clip(v, 0, 1) * 3; i = np.clip(x.astype(int), 0, 2); f = (x - i)[..., None]; a = a3(Bs)[i] * (1 - f) + a3(Bs)[i + 1] * f; e = a3(T)[i] * (1 - f) + a3(T)[i + 1] * f; return a + (e - a) * (u[..., None] * (1 - .24 * np.sin(np.pi * f)))
        m, _, uv = tuch(fo, lambda u, v, b=b: {b: 1 + 0 * u}, 5, 12, .006, 'leder'); w.teil(m, b, lambda P, N, C, uv=uv: C * rampe((c0, c1), uv(P)[:, 0]), None, rund=False); w.teil(rohr([o.v(s * .16, .06, 0), W_, T[0]], lambda t: (.05 - .03 * t) * o.gr, 5, 'leder', c0), b); w.takt.append(lambda c, b=b, s=s: w.dazu(c, b, lambda p, m=runden(w, c, je): (0 * p, 0 * p, s * 42 * sin(p * TAU * m))))


def qualle(w, kn, o, c0, c1, n=7):
    """Leuchtende Qualle: pulsierende Glocke, Fangarme mit Wellen."""
    p = w.p; H_ = w.knochen(f'{kn}G', kn, o.c); w.teil(o.m(dreh(spline([(0, .42), (.24, .38), (.42, .22), (.50, .0), (.46, -.08), (.40, -.03), (.34, .10), (.16, .24), (0, .27)], 3), 22, 'weiss', '#ffffff', mod=None)), H_, lambda P, N, C: C * rampe((c1, c0, '#ffffff'), np.clip(((P - o.c) @ o.A[:, 1]) / o.gr / .42, 0, 1)), lambda P, N, C: C * .60); pocht(w, H_, .10, 1.0)
    for i in range(n): a = i * TAU / n; r = .30 if i % 2 else .16; L = [o.v(cos(a) * r, .02, sin(a) * r), o.v(cos(a) * r * 1.2, -.32, sin(a) * r * 1.2), o.v(cos(a + .5) * r * .9, -.70, sin(a + .5) * r * .9), o.v(cos(a + .2) * r * 1.3, -1.10 - .2 * (i % 2), sin(a + .2) * r * 1.3)]; w.teil(rohr(spline(a3(L), 4), lambda t, i=i: (.045 if i % 2 else .028) * o.gr * (1 - .8 * t), 5, 'weiss', c1), kn if 0 else f'{kn}T', None, leucht(w, .55)) if f'{kn}T' in w.P or w.knochen(f'{kn}T', kn, o.c) else None
    wiegt(w, f'{kn}T', (9, 0, 9), .55)


def koi(w, kn, o, c0='#fff4ec', c1='#ff6a4a'):
    g = w.g('koi', 'schuppen', anteil=.6, vox=.009, k=.02, amp=.6, mass=.3); S1 = w.knochen(f'{kn}S', kn, o.v(0, 0, -.15)); o.kette(g, [kn, kn, S1, S1], [(0, 0, .55, .12), (0, .02, .28, .22), (0, .02, -.10, .20), (0, 0, -.45, .10), (0, 0, -.62, .05)], c0, sx=.75, k=.05)
    c_, A_ = o.c, o.A; g.malen.append(lambda P, C, N, g_: misch(C, c1, maske(S3.nz(P, 9, 6, 2), .05, .22) * maske(np.linalg.norm(P - c_, axis=1), o.gr * 1.2, o.gr) * maske((P - c_) @ A_[:, 1] / o.gr, -.06, .04))); [auge_(w, kn, o, s * .115, .06, .48, .036) for s in (1, -1)]
    for d, l, b, q, k in (((0, .5, -1), .60, .34, (0, .0, -.55), S1), ((0, -.5, -1), .56, .32, (0, .0, -.55), S1), ((0, 1, -.6), .34, .40, (0, .16, .08), kn), ((1, -.4, -.4), .36, .24, (.12, -.08, .26), kn), ((-1, -.4, -.4), .36, .24, (-.12, -.08, .26), kn)): w.teil(blatt3(o.v(*q), o.d(*d), o.d(1, 0, 0) if d[0] == 0 else o.d(0, 1, 0), l * o.gr, b * o.gr, c1, '#ffffff', 'oval', 6, .1, .2, .03, 'bluete'), k, None, lambda P, N, C: C * .15, rund=False)
    w.takt.append(lambda c: w.dazu(c, S1, lambda p, m=runden(w, c, 1.3): (0 * p, 22 * sin(p * TAU * m), 0 * p)))


def geistchen(w, kn, o, c0=None):
    """Kleines Gespenst mit großen Augen."""
    p = w.p; w.teil(o.m(dreh(spline([(0, .50), (.26, .42), (.38, .16), (.36, -.20), (.44, -.52), (.36, -.44), (0, -.30)], 3), 20, 'weiss', c0 or '#ffffff', mod=None)), kn, None, lambda P, N, C: C * .42); [w.teil(kugelteil(o.v(s * .13, .16, .34), (.055 * o.gr, .085 * o.gr, .03 * o.gr), '#1a1028', 10), kn) for s in (1, -1)]; w.teil(kugelteil(o.v(0, -.02, .37), (.05 * o.gr, .06 * o.gr, .02 * o.gr), '#1a1028', 9), kn); [w.teil(kugelteil(o.v(s * .40, .0, .12), (.10 * o.gr, .07 * o.gr, .07 * o.gr), c0 or '#ffffff', 9), kn, None, lambda P, N, C: C * .42) for s in (1, -1)]


def kuerbis(w, kn, o, gesicht=True, c='#f07a1c', stiel=True, boese=True):
    p = w.p; q0 = o.c
    def fo(u, v): a = u * TAU; b = np.pi * v; k = 1 - .13 * np.abs(np.cos(a * 4.5)) ** 4 if 0 else 1 - .12 * np.abs(np.cos(a * 5)) ** 5; r = .5 * np.sin(b) ** .8 * k; return np.stack([np.sin(a) * r, .40 * np.cos(b) * (1 - .25 * np.exp(-(np.sin(b) / .35) ** 2)), np.cos(a) * r], -1)
    m = o.m(flaeche(fo, 60, 20, 'leder', '#ffffff', minu=30, minv=10, streu=.02, dick=0))
    def ge(P): l = (P - q0) @ o.A / o.gr; x, y, z = l.T; ax = np.abs(x); au = maske(np.maximum(np.abs(y - .10 - (.28 * (ax - .16) if boese else 0)) / .085, np.abs(ax - .17) / .10) + (.4 * maske(y, .10, .18) if not boese else 0), 1.05, .92); mu = maske(np.abs(y + .13 - .9 * x * x + .035 * np.sign(np.sin(x * 52))), .052, .040) * maske(ax, .30, .27); na = maske(np.maximum(np.abs(y + .01) / .035, ax / .035), 1.05, .9); return np.clip(au + mu + na, 0, 1) * maske(z, .05, .12) * gesicht
    w.teil(m, kn, lambda P, N, C: misch(C * lin(c) * (.62 + .50 * maske(np.abs(np.cos(np.arctan2(*(((P - q0) @ o.A)[:, [0, 2]].T)) * 5)), 1.0, .7))[:, None], p['GH'], ge(P)), lambda P, N, C: lin(p['G']) * ge(P)[:, None] * 1.0)
    if stiel: w.teil(rohr(spline(a3([o.v(0, .30, 0), o.v(.02, .46, .0), o.v(.10, .60, .03)]), 4), lambda t: (.075 - .025 * t) * o.gr, 6, 'rinde', '#4a7a2c'), kn); w.teil(blatt3(o.v(0, .40, 0), o.d(-1, .3, .4), o.d(0, 1, 0), .34 * o.gr, .24 * o.gr, '#2f7a34', '#a8d850', 'eiche', 6), kn, rund=False)


def skarabaeus(w, kn, o, c0=None, c1=None, je=5.0):
    p = w.p; c0, c1 = c0 or p['A'], c1 or p['L']; w.teil(o.m(kugelteil((0, 0, -.08), (.30, .20, .42), '#ffffff', 16, 'metall')), kn, lambda P, N, C: (lambda l: misch(misch(C * lin(c0) * 1.2, c1, .6 * maske(np.abs(np.sin(l[:, 0] * 20)), .3, .05)), p['M'], maske(np.abs(l[:, 0]), .022, .012)))((P - o.c) @ o.A / o.gr)); w.teil(o.m(kugelteil((0, .0, .36), (.20, .13, .14), p['M'], 12, 'metall')), kn); w.teil(o.m(reif((0, 0, .24), (0, 0, 1), .23, .05, .03, p['MH'], 16, vorn=(0, 1, 0))), kn); [auge_(w, kn, o, s * .10, .06, .46, .04) for s in (1, -1)]
    for s in (1, -1): b = w.knochen(f'{kn}F{s}', kn, o.v(s * .10, .14, .10)); w.teil(blatt3(o.v(s * .10, .16, .10), o.d(s * .9, .35, -.45), o.d(0, 1, 0), .80 * o.gr, .34 * o.gr, p['GH'], p['L'], 'oval', 6, .06, .05, .02, 'bluete'), b, None, leucht(w, .45), rund=False); w.takt.append(lambda c, b=b, s=s: w.dazu(c, b, lambda p, m=runden(w, c, je): (0 * p, 0 * p, s * 24 * sin(p * TAU * m)))); [w.teil(rohr([o.v(s * .22, -.10, z), o.v(s * .42, -.10, z + .06), o.v(s * .48, -.26, z + .10)], .022 * o.gr, 4, 'metall', p['M']), kn) for z in (-.25, 0, .22)]


def _vorn(c): x = np.clip((c + .45) / .95, 0, 1); return x * x * (3 - 2 * x)
def gaeste(w, n, bauen, R=.78, y=1.25, gr=.16, je=.13, hoch=.07, kippt=0.0, versatz=0.0, blick='flug', yy=None, vor=1.0):
    """n Begleiter, die um die Figur kreisen. bauen(kn, Ort) baut einen; blick: 'flug' = in Flugrichtung, 'aus' = nach außen, 'vorn'."""
    s_ = 1 if je > 0 else -1   # vorn fliegen alle höchstens auf Brusthöhe (vor), damit das Gesicht frei bleibt
    for i in range(n):
        a = i * TAU / n + versatz; h = yy[i] if yy else y; P_ = w.knochen(f'Gast{i}', 'Root', (0, h, 0)); c = V3(np.sin(a) * R, h, np.cos(a) * R); kn = w.knochen(f'Gast{i}k', P_, c); s = 1 if je > 0 else -1; t = V3(np.cos(a), 0, -np.sin(a)) * s; bauen(kn, Ort(c, t if blick == 'flug' else norm(V3(np.sin(a), 0, np.cos(a))) if blick == 'aus' else (0, 0, 1), (0, 1, 0), gr)) if bauen.__code__.co_argcount == 2 else bauen(kn, Ort(c, t if blick == 'flug' else norm(V3(np.sin(a), 0, np.cos(a))) if blick == 'aus' else (0, 0, 1), (0, 1, 0), gr), i)
        dreher(w, P_, 'y', je); w.takt.append(lambda c, kn=kn, a=a, h=h, i=i: w.schieb(c, kn, lambda p, m=runden(w, c, abs(je)), n=runden(w, c, .42): (0 * p, hoch * sin(p * TAU * n + i * 2.1) - max(0, h - vor) * _vorn(np.cos(a + s_ * TAU * m * p)) - 0 * p, 0 * p)))


def sitzt(w, kn, eltern, c, vorn=(0, 0, 1), gr=.2, je=.4): w.knochen(kn, eltern, c); wiegt(w, kn, (3, 4, 3), je); return Ort(c, vorn, (0, 1, 0), gr)
