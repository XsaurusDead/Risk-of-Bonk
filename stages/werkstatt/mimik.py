"""Mimik für Gegner und Tiere: Blinzeln, Kiefer, Brauen und Mundwinkel über alle Clips, passend zu dem, was der Clip erzählt.
Der Gesichtsbaukasten der Runenmagier (antlitz.py) steht damit auch den Kreaturen der Stages offen: from mimik import kopf, brauen, augen."""
import os, sys, numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); _q = os.path.join(HIER, '..', '13-runenmagier', 'Quelle')
if _q not in sys.path: sys.path.append(_q)   # hinten anstellen: stage.py der eigenen Stage geht vor
from antlitz import kopf, brauen, augen, gitter, netz_aus, NASEN
TAU = 2 * np.pi; sin = np.sin
_s = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def huegel(p, a, b, w=.08): return _s((p - a) / w) * (1 - _s((p - b) / w))   # weich an bei a, weich aus bei b
def zwinkern(t, *z, d=.075): return np.clip(sum(np.exp(-((t - x) / d) ** 2) for x in z), 0, 1)   # t in Sekunden
SCHLAG = ('Attack', 'Sweep', 'Slam', 'Stomp', 'Throw', 'Pinch', 'Bite', 'Claw', 'Leap', 'Volley', 'Burrow', 'Whirl')
RUF = ('Roar', 'Howl', 'Cast', 'Breath', 'Swarm', 'Rise', 'Emerge')


def lider(w, farbe, auf=34.0, dick=1.07, breit=1.04, rand=None, ab=0.0, welche=None, saum=.050, kn=None):
    """Bewegliche Oberlider für Augen, die mit w.auge(...) gesetzt sind: eine Kugelschale, die um die Querachse des Auges klappt.
    farbe: Hautfarbe über dem Auge; auf: Höhenwinkel des Lidrands in Ruhe (klein = verschlafen, groß = weit offen); welche(p, r): nur diese Augen. Liefert die Liste für mimik(…, lider=…)."""
    from bau import flaeche, rohr, lin, S; from wteile import misch, maske; import sdfn as S3
    L = getattr(w, 'lidliste', []); w.lidliste = L; n0 = len(L); rand = rand or None
    for p in list(w.teile):
        if not p.get('auge') or p.get('hatlid') or (isinstance(p['kn'], str) and p['kn'].startswith('Auge') and 'lidmass' in w.__dict__): continue
        c0, r, b = p['auge']; form, platt, o, u = p['augform']
        if welche and not welche(c0, r): continue
        p['hatlid'] = True; name = f'Lid{len(L)}'; w.knochen(name, kn or p['kn'], tuple(c0)); ra, rb = r * form[0] * breit * dick, r * max(form[1], platt) * dick
        def schale(q, v, ra=ra, rb=rb, o=o, u=u, b=b, c0=c0):   # q quer, v vom Lidrand nach oben hinten
            z = (q * 2 - 1) * np.radians(84); a = np.clip(np.cos(z * 90 / 84), 0, 1) ** .8; e = np.radians(auf) * a + np.radians(-ab) * (1 - a); e = e + (np.radians(auf + 142) - e) * v; h = np.cos(z) * rb; return c0 + np.asarray(np.sin(z) * ra)[..., None] * o + (np.sin(e) * h)[..., None] * u + (np.cos(e) * h)[..., None] * b
        m = flaeche(schale, 20, 10, 'weiss', '#ffffff', dick=.045 * r, minu=12, minv=5, streu=0); c1 = lin(farbe); c2 = lin(rand) if rand else c1 * .16
        def mal(P, N, C, c0=c0, o=o, u=u, b=b, ra=ra, rb=rb): q = P - c0; x = np.clip(q @ o / ra, -1, 1); z = np.arcsin(x) * 90 / 84; a = np.clip(np.cos(z), 0, 1) ** .8; d = np.degrees(np.arctan2(q @ u, q @ b)) - auf * a + ab * (1 - a); C = np.tile(c1, (len(P), 1)) * (1 + .10 * S3.nz(P / r, 3.2, 7, 2))[:, None]; C = C * (1 - .30 * maske(np.abs(d - 46), 12, 2))[:, None]; return misch(C, c2, .55 * maske(d, 16, 1))
        w.teil(m, name, mal); q = np.linspace(.02, .98, 21); w.teil(rohr(schale(q, 0 * q), lambda t: saum * r * (.45 + .55 * np.sin(np.pi * np.clip(t, .02, .98)) ** .6), 6 / S.q, 'weiss', '#ffffff', streu=0), name, lambda P, N, C: np.tile(c2, (len(P), 1)))
        for d_ in w.teile[-2:]: d_['gesicht'] = True; d_['lupe'] = (c0, 1.4)
        L.append((name, o, auf + 26.0))
    return L[n0:]


def dreh(w, clip, b, achse, grad):
    """Drehung um eine freie Achse je Zeitpunkt, zusätzlich zum Clip."""
    from wesen import qm
    c = w.clips[clip]; g = np.radians(np.broadcast_to(np.asarray(grad, float), c['t'].shape)) / 2; q = np.concatenate([np.sin(g)[:, None] * np.asarray(achse, float)[None], np.cos(g)[:, None]], 1); c['rot'][b] = qm(c['rot'].get(b, np.tile([0, 0, 0, 1.0], (len(g), 1))), q)


def mimik(w, zu=60.0, kiefer=16.0, lider=None, kn='Kiefer', winkel=.007, wild=1.0, blick=1.0, tot=1.0):
    """zu: Winkel, bei dem das Oberlid geschlossen ist; kiefer: größte Öffnung in Grad (0 = Kiefer bleibt in Ruhe); wild: wie stark die Brauen arbeiten; tot: wie weit die Lider im Tod zufallen."""
    li = [(b, (1.0, 0, 0), zu) for b in ('Lid1', 'Lid-1') if b in w.K and 'lidmass' in w.__dict__] + list(lider if lider is not None else getattr(w, 'lidliste', [])); br = [b for b in ('Braue1', 'Braue-1') if b in w.K]; mw = [b for b in ('Winkel1', 'Winkel-1') if b in w.K]; k = getattr(w, 'kk', 1.0); hat = kiefer and kn in w.K; au = [b for b in ('Auge1', 'Auge-1') if b in w.K and 'lidmass' in w.__dict__]
    for n, c in w.clips.items():
        t = c['t']; T = t[-1]; p = t / T; o = 0 * p; L = o; J = o; B = o; W = o; G = o
        if n == 'Death': L = tot * _s((p - .30) / .30); J = kiefer * (.75 * huegel(p, .02, .45) + .35 * _s((p - .5) / .3)); B = -.6 * _s(p / .2); W = -.6 * _s(p / .2)
        elif n in ('Hit', 'Stun', 'Stagger'): L = .72 * huegel(p, .02, .45, .12); J = .60 * kiefer * huegel(p, .04, .45, .15); B = 1.0 * huegel(p, .02, .55, .12); W = -.8 * huegel(p, .02, .55, .12)
        elif n.startswith(SCHLAG): L = -.10 * huegel(p, .08, .55) + .35 * huegel(p, .02, .10, .06); J = kiefer * huegel(p, .26, .52, .10); B = 1.0 * huegel(p, .05, .70); W = .7 * huegel(p, .20, .62)
        elif n.startswith(RUF): L = .25 * huegel(p, .22, .66); J = 1.25 * kiefer * huegel(p, .20, .68) * (1 + .10 * sin(t * 38)); B = .8 * huegel(p, .12, .75); W = .5 * huegel(p, .18, .72)
        elif n == 'Block': L = .30 * huegel(p, .05, .85); B = .9 * huegel(p, .05, .85); W = -.5 * huegel(p, .05, .85)
        elif n == 'Eating': L = .18 + .82 * zwinkern(t, T * .3, T * .78); J = .45 * kiefer * np.clip(sin(p * TAU * max(2, round(T * 2.2))), 0, 1)
        elif n == 'Idle': z_ = (T * .31, T * .31 + .27, T * .80) if T > 2 else (T * .45,); L = np.clip(zwinkern(t, *z_) + .05 * sin(p * TAU) ** 2, 0, 1); J = .10 * kiefer * (.5 - .5 * np.cos(p * TAU * 2)); B = -.22 * huegel(p, .52, .74, .08); W = .35 * huegel(p, .50, .78, .10); G = 13 * blick * (huegel(p, .34, .50, .02) - .8 * huegel(p, .60, .78, .02))
        else: L = zwinkern(t, T * .55) if T > .7 else o; J = .22 * kiefer * (.5 - .5 * np.cos(p * TAU * 2)); B = .35 + o; W = .15 + o   # Laufen, Springen, Fliegen
        for b, a, z in li: dreh(w, n, b, a, z * L)
        if hat: w.dazu(n, kn, lambda q, J=J: (J, 0 * q, 0 * q))
        for b in au: w.dazu(n, b, lambda q, G=G: (.15 * G, G, 0 * q))
        for b in br: s = 1 if b == 'Braue1' else -1; w.dazu(n, b, lambda q, B=B, s=s: (0 * q, 0 * q, s * 11 * wild * B)); w.schieb(n, b, lambda q, B=B: (0 * q, -.0080 * k * wild * B, 0 * q))
        for b in mw: s = 1 if b == 'Winkel1' else -1; w.schieb(n, b, lambda q, W=W, s=s: (s * winkel * k * W, 1.5 * winkel * k * W, -.5 * winkel * k * np.abs(W)))
    return w


def faust(w, g, kn, c, a, hin, r=.05, rs=.014, farbe='#ffffff', seite=1, finger=4, kralle=None, hell=None):
    """Hand, die einen Stab umgreift: Handteller, Finger mit Knöcheln, Daumen darüber. c Mitte des Stabs, a Stabrichtung (Zeigefinger oben), hin Richtung zum Unterarm, seite: Greifrichtung."""
    from wteile import dorn; from wesen import norm, V3
    c = V3(*c); a = norm(V3(*a)); u = V3(*hin); u = norm(u - a * (u @ a)); v = np.cross(a, u) * seite; ort = lambda th, q, h: c + (u * np.cos(np.radians(th)) + v * np.sin(np.radians(th))) * q + a * h; fr = .235 * r * 4 / max(finger, 3.4); ro = rs + fr * .92
    g.kette(kn, [(*(c + u * (rs + .50 * r) + a * r * .46), .50 * r), (*(c + u * (rs + .54 * r) - a * r * .44), .46 * r)], farbe, k=.20 * r); g.kette(kn, [(*(c + u * (rs + .40 * r) + v * r * .30 + a * r * .52), .36 * r), (*(c + u * (rs + .40 * r) + v * r * .30 - a * r * .50), .33 * r)], farbe, k=.22 * r)
    for i in range(finger):
        h = ((finger - 1) / 2 - i) * fr * 1.98; d = (1.0, 1.06, 1.0, .86)[min(i, 3)]; f = fr * d; L = [ort(t, q, h) for t, q in ((36, ro + .34 * r), (72, ro + .24 * r), (118, ro + .10 * r), (170, ro + .02 * r), (222, ro), (262, ro))]
        g.kette(kn, [(*L[0], f * .98), (*L[1], f * 1.12), (*L[2], f * .92), (*L[3], f * 1.03), (*L[4], f * .88), (*L[5], f * .74)], farbe, k=.06 * r)
        if kralle: w.teil(dorn(ort(258, ro + f * .55, h), ort(300, ro + f * 1.35, h), f * .60, *kralle, None, 7, 3, 'weiss', .8), kn)
    h = (finger - 1) / 2 * fr * 1.98 + fr * .55; L = [c + u * (rs + .52 * r) - v * r * .30 + a * r * .42, ort(-58, ro + .22 * r, h * .72), ort(-108, ro + .20 * r, h * .86), ort(-158, ro + .30 * r, h * .92), ort(-192, ro + .42 * r, h * .80)]
    g.kette(kn, [(*L[0], fr * 1.35), (*L[1], fr * 1.25), (*L[2], fr * 1.10), (*L[3], fr * 1.08), (*L[4], fr * .80)], farbe, k=.10 * r)
    return c + u * (rs + .95 * r)


def zahm(w, b, f, clips=None):
    """Vorhandene Drehung eines Knochens abschwächen (f = Anteil), z. B. wenn ein neuer Kiefer kürzere Wege braucht."""
    for n, c in w.clips.items():
        if b in c['rot'] and (clips is None or n in clips): q = c['rot'][b]; q = np.where(q[:, 3:] < 0, -q, q); a = np.arccos(np.clip(q[:, 3], -1, 1)); s = np.sin(a); v = q[:, :3] / np.maximum(s, 1e-6)[:, None]; c['rot'][b] = np.concatenate([v * np.sin(a * f)[:, None], np.cos(a * f)[:, None]], 1)


def straehnen(w, L, farben, name='haar', flach=.5, **k):
    """Haarsträhnen: L = [(Knochen, [(x, y, z, r)…])…], Farben reihum."""
    from haar import haargruppe
    h = haargruppe(w, name)
    for i, (kn, P) in enumerate(L): h.locke(kn, P, farben[i % len(farben)], flach=flach, **k)
    return h


def _treffen(w, g, P, D, ab, n=34):
    """Punkte P entlang D (nach innen) bis auf Abstand ab vor die Haut von g schieben."""
    P = P.reshape(-1, 3).copy(); D = D.reshape(-1, 3)
    if not hasattr(g, 'Qa'): g.Qa = np.asarray(g.Q, np.float32)
    for _ in range(n): P += D * np.clip(g.f(P) - ab, -.03, .03)[:, None] * .85
    return P


def binde(w, g, h, breite, neig=(0, 0), von=0.0, bis=360.0, farbe='#e8d9b2', farbe2='#a68a5c', kn='Head', ab=.006, dick=.006, n=40, m=3, mitte=(0, 0, -.01), welle=.10, seed=0, zotteln=0.0, senkrecht=False, stoff='samt'):
    """Leinenbinde um den Kopf (nach mimik.kopf): schmiegt sich an die Haut. h Höhe, breite, ab, dick in Kopfeinheiten (Kopfradius ≈ .22); neig Neigung (x, z) in Grad; von/bis Winkel in Grad ab der Nase; senkrecht: als Riemen unter dem Kinn durch und über den Scheitel, Winkel ab dem Kinn, h nach vorn."""
    from bau import flaeche, lin, S; from wteile import misch, maske; import sdfn as S3
    k = w.kk; a, b = np.radians(neig); A = np.array([-np.sin(b), np.cos(b) * np.cos(a), np.sin(a)]); A /= np.linalg.norm(A); A = (lambda q: q / np.linalg.norm(q))(np.array([np.sin(b), np.sin(a), 1.0])) if senkrecht else A
    Z = np.array([0, -1.0, 0]) if senkrecht else np.array([0, 0, 1.0]); Z = Z - A * (Z @ A); Z /= np.linalg.norm(Z); X = np.cross(A, Z); C = w.C0 + np.asarray(mitte, float) * k; rng = np.random.default_rng(seed + 17); f = rng.uniform(0, TAU, 4)
    def fn(u, v):
        t = np.radians(von + (bis - von) * u); vv = (v - .5) * breite * (1 + welle * np.sin(t * 5 + f[0])) * (1 - .75 * zotteln * np.clip((u - .8) / .2, 0, 1)); y = h + vv + .006 * np.sin(t * 3 + f[1]); r = X * np.sin(t)[..., None] + Z * np.cos(t)[..., None]
        P = C + (A * y[..., None] + r * .42) * k; Q = _treffen(w, g, P, -r, np.ravel(ab * k * (1 + .5 * np.sin(t * 7 + f[2]) ** 2))); return Q.reshape(P.shape)
    q = flaeche(fn, int(n / S.q), m, stoff, '#ffffff', dick=dick * k)
    c1, c2 = lin(farbe), lin(farbe2)
    def mal(P, N, C_):
        y = ((P - C) @ A) / k - h; r = np.arctan2((P - C) @ X, (P - C) @ Z); s = .5 + .5 * S3.nz(P / k, 9, 3 + seed, 2); fa = .5 + .5 * np.sin(y * 620 + 3 * S3.nz(P / k, 12, 5, 1)); C_ = C_ * (c1 * (1 - .55 * s[:, None]) + c2 * .55 * s[:, None]) * (.86 + .16 * fa)[:, None]
        C_ = C_ * (1 - .42 * maske(np.abs(y), breite * .34, breite * .50))[:, None]; return misch(C_, '#7a5030', .40 * maske(S3.nz(P / k, 5, 11 + seed, 3), .25, .8))
    if senkrecht: kn = lambda P: (lambda t: {'Head': 1 - t, 'Kiefer': t})(maske((P[:, 1] - w.C0[1]) / k, -.07, -.15))   # Kinnriemen geht mit dem Kiefer mit
    w.teil(q, kn, mal); w.teile[-1]['eigen'] = max(60, int(n * m * 1.1)); return w.teile[-1]


def schale(w, g, rand, loch, farbe, kn='Head', ab=.010, dick=.010, nu=96, nv=9, mal=None, stoff='metall', glut=None, eigen=420, mitte=(0, 0, -.01)):
    """Schale (Maske) auf dem Gesicht: rand und loch sind Linien aus (Länge, Breite) in Grad um die Kopfmitte, dazwischen schmiegt sich die Fläche an die Haut."""
    from bau import flaeche, S
    k = w.kk; C = w.C0 + np.asarray(mitte, float) * k
    def bahn(L):
        L = np.asarray(L, float); L = np.vstack([L, L[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; s /= s[-1]; return lambda u: np.stack([np.interp(u % 1.0, s, L[:, i]) for i in (0, 1)], -1)
    lo = np.asarray(loch, float); m0 = lo.mean(0); R_ = bahn(rand); L_ = bahn(loch); us = np.linspace(0, 1, 721)[:-1]; W = lambda q: np.arctan2(q[:, 1] - m0[1], q[:, 0] - m0[0])
    li = L_(us); wi = W(li); oi = np.argsort(wi)
    def ort(u, v): q = R_(u); a = W(q.reshape(-1, 2)).reshape(u.shape); p = np.stack([np.interp(a, wi[oi], li[oi, i], period=TAU) for i in (0, 1)], -1); return p + (q - p) * v[..., None]
    def fn(u, v):
        L = np.radians(ort(u % 1.0, v ** .85)); D = np.stack([np.sin(L[..., 0]) * np.cos(L[..., 1]), np.sin(L[..., 1]), np.cos(L[..., 0]) * np.cos(L[..., 1])], -1); return _treffen(w, g, C + D * .40 * k, -D, ab * k).reshape(D.shape)
    w.teil(flaeche(fn, int(nu / S.q), nv, stoff, farbe, dick=dick * k), kn, mal, glut=glut); w.teile[-1]['eigen'] = eigen
    linie = lambda L, h=ab + .5 * dick: [tuple(p) for p in (lambda D: _treffen(w, g, C + D * .40 * k, -D, h * k))((lambda q: np.stack([np.sin(q[:, 0]) * np.cos(q[:, 1]), np.sin(q[:, 1]), np.cos(q[:, 0]) * np.cos(q[:, 1])], -1))(np.radians(np.asarray(L, float))))]
    return w.teile[-1], linie


def kinn(w, ge):
    """Gewichte des Kinns (nach mimik.kopf): für Bärte und Riemen, die dem Kinn folgen. Liefert (Funktion für w.teil(…, kn=…), Funktion für gruppe.wfn)."""
    W, kn = ge.wfn(np.array([w.H(0, -.176, .125)]), np.ones((1, 1)), ['Head']); d = {b: float(W[0, j]) for j, b in enumerate(kn) if W[0, j] > 1e-3}
    return (lambda P: {b: np.full(len(P), v) for b, v in d.items()}), (lambda P, W, kn: (np.tile(list(d.values()), (len(P), 1)), list(d)))
