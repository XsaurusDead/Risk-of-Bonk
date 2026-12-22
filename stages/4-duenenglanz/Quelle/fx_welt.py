"""Angriffseffekte der Umgebung: Warnkreis (Sandbann), Pfeilfalle, Reliktstrahl des Sonnensteins, Bodeneinsturz."""
from fx_kern import *

GLANZ = [(0, '#ffffff'), (0.3, '#fff3c2'), (0.7, '#ffcf5e'), (1, '#c97a14')]


def sonnenrad(r=0.42, n=16, st=GOLD, a=0.95):
    """Sonnenrad am Boden: Doppelring, lange und kurze Strahlen."""
    ms = [welle(r * 0.46, r * 0.10, st, a, 40, 4, 0.03, hoch=0.0), welle(r * 0.60, r * 0.05, st, a * 0.8, 40, 4, 0.03, hoch=0.0)]
    for i in range(n): L = r * (0.40 if i % 2 else 0.27); ms.append(zunge(L, r * 0.045, st, a, 5, 7, 3, 1, 0.0).r(90, 0, 0).t(0, 0.03, r * 0.63).r(0, 360 * i / n, 0))
    return total(ms)


@fx
def sandbann():
    f = FX('sandbann', 'Sandbann', 'Warnkreis für Flächenangriffe der Wüste (Radius 1, Schleife): Hieroglyphenring und Sonnenrad drehen gegeneinander, ein goldener Ring zieht sich zusammen, Sandkörner werden vom Rand eingesogen. Mit der Ansagezeit als life abspielen.'); ph = f.phase('area', 1.0, True)
    ph(boden(1.0, [(0, '#c97a14'), (0.7, '#ffb52e'), (1, '#ffe38a')], 48, 5, 0.20, 0.012, power=0.5, noise=0.0), 'glow'); ph(welle(1.0, 0.055, GOLD, 1.0, 72, 5, 0.025, hoch=0.02), 'glow'); ph(welle(0.70, 0.018, GOLD, 0.9, 56, 4, 0.025, hoch=0.0), 'glow')
    ph(zeichenring(['skarab', 'ankh', 'auge', 'feder', 'falke', 'was', 'skarab', 'ankh', 'auge', 'feder', 'falke', 'was'], 0.835, 0.20, GOLD, 0.03, 0.03, True, 1.0, 15), 'glow', lambda u: dict(r=(0, 60 * u, 0))); ph(sonnenrad(0.62), 'glow', lambda u: dict(r=(0, -45 * u, 0), s=E3 * (1 + 0.04 * np.sin(TAU * 2 * u))))
    ph(welle(1.0, 0.12, GOLD, 0.95, 64, 6, 0.035, hoch=0.03), 'glow', lambda u: dict(s=np.array([1, 1, 1]) * (1 - 0.93 * ease(u)) * (1 - ease((u - 0.92) / 0.08) * 0.999)))
    ph(total([zunge(0.17, 0.05, GOLD, 1.0, k, 6, 3, 1, 0).r(-90, 0, 0).t(0, 0.04, 1.0).r(0, 45 * k, 0) for k in range(8)]), 'glow', lambda u: dict(s=np.array([1, 1, 1]) * (1.0 - 0.05 * np.sin(TAU * 2 * u)), r=(0, 60 * u, 0))); g = rnd(3)
    for k in range(6):   # Sandkörner wirbeln zur Mitte (je Gelenk eine Gruppe)
        K = total([klotz(g.uniform(0.010, 0.018), 0, j, 8).t(np.cos(b), g.uniform(0, 0.10), np.sin(b)) for j, b in enumerate(np.arange(5) * 1.257 + 0.21 * k)]); o = k / 6; ph(K, 'core', lambda u, o=o: (lambda v: dict(t=(0, 0.02 + 0.10 * np.sin(np.pi * v), 0), r=(0, -160 * v, 0), s=np.array([1, 1, 1]) * (1.0 - 0.72 * v) * np.clip(min(v * 9, (1 - v) * 7), 0, 1)))(lauf(u, o)))
    return f


def pfeil():
    """Pfeil entlang -Z (Spitze vorn): Schaft mit Maserung und Lederwicklung, gegossene Bronzespitze mit Grat und Widerhaken, drei geschlitzte Federn, Nocke."""
    z = np.linspace(0.40, -0.34, 9); m = rohr(np.stack([0 * z, 0 * z, z], 1), 0.0125, 7, [(0, '#5c3a1c'), (0.5, '#a8763e'), (1, '#c99a5a')], t=0.5 + 0.3 * np.sin(np.arange(9) * 2.3)); w = np.linspace(-0.27, -0.35, 9); m = m + rohr(np.stack([0 * w, 0 * w, w], 1), 0.0165 + 0.0022 * (np.arange(9) % 2), 7, [(0, '#b5482e'), (1, '#6a2014')], t=np.arange(9) % 2 * 1.0); w = np.linspace(0.13, 0.10, 4); m = m + rohr(np.stack([0 * w, 0 * w, w], 1), 0.0155, 7, [(0, '#1e6fa0'), (1, '#58c8e8')], t=[0, 1, 0, 1])
    B = [(0, '#fff6d0'), (0.35, '#ffc648'), (0.75, '#b06c18'), (1, '#4e2a08')]; q = np.array([(0, -0.52), (0.022, -0.46), (0.040, -0.40), (0.052, -0.355), (0.044, -0.352), (0.016, -0.372), (0.013, -0.335)]); L = []
    for k in range(4): a = k * np.pi / 2; b = a + np.pi / 4; n = len(q); V = np.vstack([np.c_[np.cos(a) * q[:, 0] * (1 if k % 2 == 0 else 0.42), np.sin(a) * q[:, 0] * (1 if k % 2 == 0 else 0.42), q[:, 1]], np.c_[np.cos(b) * q[:, 0] * 0.42, np.sin(b) * q[:, 0] * 0.42, q[:, 1]], np.c_[np.cos(a + np.pi / 2) * q[:, 0] * (0.42 if k % 2 == 0 else 1), np.sin(a + np.pi / 2) * q[:, 0] * (0.42 if k % 2 == 0 else 1), q[:, 1]]]); L.append(Netz(V, gridF(3, n), ramp(np.r_[np.full(n, 0.05 if k % 2 == 0 else 0.35), np.full(n, 0.70), np.full(n, 0.35 if k % 2 == 0 else 0.05)], B)))
    for k in range(3):
        u = np.linspace(0, 1, 9); h = 0.058 * np.sin(np.pi * np.clip(0.10 + 0.85 * u, 0, 1)) ** 0.55 * (1 - 0.18 * (np.arange(9) % 2)); y = np.linspace(0, 1, 4); U, Y = np.meshgrid(np.arange(9), y, indexing='ij'); V = np.stack([0.010 * np.sin(6 * Y) * Y, 0.011 + h[U] * Y, 0.17 + 0.20 * u[U] + 0.035 * Y], -1); c = ramp(np.clip(0.15 + 0.7 * Y + 0.2 * (U % 2), 0, 1), [(0, '#fff2d8'), (0.45, '#e06a3a'), (0.75, '#b5301c'), (1, '#3a0e0a')]); L.append(Netz(V, gridF(9, 4), c).r(0, 0, 120 * k))
    return m + total(L)


@fx
def pfeilfalle():
    f = FX('pfeilfalle', 'Pfeilfalle', 'Pfeil aus der Pfeilwand (flight nach -Z): Bronzespitze, Lederwicklung, geschlitzte Federn, dreht sich mit Windspirale; Einschlag mit zersplitterndem Schaft, Funken und Steinstaub (impact).'); ph = f.phase('flight', 0.4, True); ph(pfeil(), 'core', lambda u: dict(r=(1.6 * np.sin(TAU * 2 * u), 1.6 * np.cos(TAU * 2 * u), 360 * u)))
    for k in range(2): ph(band(1.5, 1.0, 0.03, 0.085, 0.016, GLANZ, 0.75, k * np.pi, 30, 4).r(90, 0, 0).t(0, 0, -0.35), 'glow', lambda u, k=k: dict(r=(0, 0, 720 * u)))
    for k in range(3): ph(zunge(1.05 - 0.15 * k, 0.022, GLANZ, 0.75, k + 2, 9, 3, 2, 0.02).r(90, 0, 0).t(0.05 * np.cos(k * 2.1), 0.05 * np.sin(k * 2.1), -0.05), 'glow', lambda u, k=k: dict(r=(0, 0, -360 * u), s=(1, 1, 1 + 0.2 * np.sin(TAU * (2 * u + k / 3)))))
    ph(puff(0.09, GOLD, 0.7, 4, 10, 3), 'glow', lambda u: dict(t=(0, 0, -0.44), s=E3 * (1 + 0.2 * np.sin(TAU * 2 * u))))
    ph = f.phase('impact', 0.4); ph(puff(0.30, GOLD, 0.8, 5, 16, 5), 'glow', lambda u: dict(s=E3 * (0.2 + out(u / 0.18)) * (1 - ease((u - 0.14) / 0.4)))); ph(total([zunge(0.42, 0.016, GLANZ, 1.0, j, 7, 3, 2, 0.02).r(60 + 20 * (j % 2), 51.4 * j, 0) for j in range(7)]), 'glow', lambda u: dict(r=(0, 0, 30 * u), s=E3 * (0.3 + 0.8 * out(u / 0.2)) * pop(u, 0, 0.08, 0.2, 0.7))); ph(welle(0.30, 0.08, GOLD, 0.8, 44, 5, 0), 'glow', lambda u: dict(r=(90, 0, 0), s=E3 * (0.1 + out(u / 0.45)) * (1 - ease((u - 0.3) / 0.45)))); g = rnd(41); H = [(0, '#5c3a1c'), (0.5, '#b07c40'), (1, '#ecc88a')]
    for k in range(7):   # Schaft zersplittert
        L = g.uniform(0.07, 0.16); q = np.linspace(0, 1, 5); m = rohr(np.stack([0.006 * np.sin(q * 5 + k), L * (q - 0.5), 0 * q], 1), 0.010 * np.sin(np.pi * np.clip(q * 0.9 + 0.05, 0, 1)) ** 0.5, 5, H, t=0.3 + 0.7 * q); d = g.normal(size=3); d[1] = abs(d[1]) + 0.3; d /= np.linalg.norm(d); ph(m, 'core', wurf((0, 0, 0), d * g.uniform(0.5, 0.95), 0.75, 0.0, 1.0, g.uniform(-900, 900, 3), auf=0.04))
    brocken(ph, 5, 0.45, 42, 0.028, 0.6, 1.0, 0, 1, 1, boden=None, von=0.03); staubring(ph, 4, 0.26, 43, 0.12, 0.12, 0.45, 0, 1.0, y=0.0); funkenflug(ph, 2, 9, 0.55, 44, GOLD, 0.20, g=0.45, t1=0.95); return f


@fx
def reliktstrahl():
    f = FX('reliktstrahl', 'Reliktstrahl', 'Aufgeladener Sonnenstein: Ladekreis am Altar mit drehendem Sonnenrad, Hieroglyphen und aufsteigenden Lichtperlen (area, Radius 1), dann die Lichtsäule entlang +Y (beam, Länge 1, mit at/to spannen): gleißender Kern, gegenläufige Spiralbänder, wandernde Zeichenringe.'); ph = f.phase('area', 2.0, True)
    ph(boden(1.0, GOLD, 48, 6, 0.42, 0.012), 'glow', lambda u: dict(s=E3 * (0.96 + 0.04 * np.sin(TAU * 2 * u)))); ph(welle(1.0, 0.06, GOLD, 1.0, 72, 5, 0.025, hoch=0.02), 'glow'); ph(sonnenrad(0.60, 24), 'glow', lambda u: dict(r=(0, 90 * u, 0))); ph(zeichenring(['sonne', 'ankh', 'skarab', 'falke', 'auge', 'djed', 'sonne', 'ankh', 'skarab', 'falke', 'auge', 'djed'], 0.83, 0.19, GOLD, 0.03, 0.03, True, 1.0, 15), 'glow', lambda u: dict(r=(0, -60 * u, 0)))
    for k in range(2): ph(welle(1.0, 0.10, GOLD, 0.85, 56, 5, 0.03, hoch=0.03), 'glow', lambda u, k=k: (lambda v: dict(s=np.array([1, 1, 1]) * (0.98 - 0.86 * v) * np.clip(min(v * 8, (1 - v) * 6), 0, 1)))(lauf(u, k / 2, 1)))
    for k in range(4): ph(band(0.8, 1.35, 0.92, 0.18, 0.035, GOLD, 0.85, k * 1.571, 36, 4, 0.03), 'glow', lambda u, k=k: dict(r=(0, 360 * u, 0), s=(1, 1 + 0.08 * np.sin(TAU * u + k), 1)))
    for k in range(4):   # Lichtperlen steigen gruppenweise
        K = total([funke(0.11, 0.018, GOLD).t(np.cos(b) * R, dy, np.sin(b) * R) for b, R, dy in zip(np.arange(6) * 1.047 + 0.5 * k, [0.85, 0.5, 0.72, 0.4, 0.9, 0.6], [0, 0.2, 0.08, 0.3, 0.14, 0.25])]); o = k / 4; ph(K, 'glow', lambda u, o=o, k=k: (lambda v: dict(t=(0, 0.05 + 1.2 * v, 0), r=(0, 120 * v, 0), s=np.array([1 - 0.55 * v, 1, 1 - 0.55 * v]) * np.clip(min(v * 7, (1 - v) * 4), 0, 1)))(lauf(u, o)))
    for k in range(8): ph(zunge(0.42, 0.07, GOLD, 0.7, k + 4, 9, 5, 2, 0.1), 'glow', lambda u, k=k: dict(t=(np.cos(k * 0.785) * 0.98, 0, np.sin(k * 0.785) * 0.98), s=np.array([1, 1 + 0.35 * np.sin(TAU * (2 * u + k * 0.382)), 1])))
    ph = f.phase('beam', 0.6, True)
    def saeule(r, st, a, n=16, m=7, wel=0.0, seed=1): y = np.linspace(0, 1, m); ph_ = np.linspace(0, TAU, n, endpoint=False); Y, P = np.meshgrid(y, ph_, indexing='ij'); R = r * (1 + wel * np.sin(3 * P + 9 * Y + seed)); return Netz(np.stack([R * np.cos(P), Y, R * np.sin(P)], -1), gridF(m, n, True), ramp(0.5 + 0.5 * np.sin(P * 4 + seed), st).reshape(-1, 3), (a * (0.62 + 0.38 * np.sin(P * 5 + Y * 8 + seed))).ravel())
    ph(saeule(0.038, [(0, '#ffffff'), (1, '#fff3c2')], 1.0, 12, 3), 'core', lambda u: dict(s=(1 + 0.12 * np.sin(TAU * 2 * u), 1, 1 + 0.12 * np.sin(TAU * 2 * u)))); ph(saeule(0.10, GOLD, 0.62, 16, 7, 0.08), 'glow', lambda u: dict(r=(0, 360 * u, 0))); ph(saeule(0.20, GOLD, 0.26, 20, 9, 0.12, 3), 'glow', lambda u: dict(r=(0, -360 * u, 0))); ph(saeule(0.30, GOLD, 0.12, 20, 7, 0.10, 5), 'glow', lambda u: dict(s=(1 + 0.05 * np.sin(TAU * u), 1, 1 + 0.05 * np.sin(TAU * u))))
    for k in range(3): ph(band(2.0, 1.0, 0.24, 0.22, 0.022, GLANZ, 0.95, k * 2.09, 60, 4, 0.0, 0, 30, 30), 'glow', lambda u, k=k: dict(r=(0, 720 * u, 0)))
    for k in range(2): ph(band(1.5, 1.0, 0.33, 0.30, 0.03, GOLD, 0.6, -k * np.pi, 44, 4, 0.0, 0, 20, 20).s(1, 1, -1), 'glow', lambda u, k=k: dict(r=(0, -360 * u, 0)))
    for k in range(4): o = k / 4; ph(welle(0.36, 0.10, GOLD, 0.95, 40, 5, 0, hoch=0.0), 'glow', lambda u, o=o: (lambda v: dict(t=(0, v, 0), s=np.array([1 - 0.2 * v, 1, 1 - 0.2 * v]) * np.clip(min(v * 12, (1 - v) * 12), 0, 1)))(lauf(u, o)))
    for k in range(3): o = k / 3; K = total([funke(0.07, 0.014, GLANZ).t(np.cos(b) * 0.27, dy, np.sin(b) * 0.27) for b, dy in zip(np.arange(5) * 1.257 + k, (0, 0.08, 0.03, 0.12, 0.06))]); ph(K, 'glow', lambda u, o=o, k=k: (lambda v: dict(t=(0, 0.86 * v, 0), r=(0, 180 * v, 0), s=E3 * np.clip(min(v * 9, (1 - v) * 9), 0, 1)))(lauf(u, o)))
    return f


@fx
def einsturz(platt=13, ecken=8, takt=10, staub=5, glut=3):
    f = FX('einsturz', 'Bodeneinsturz', 'Der Hallenboden bricht ein (Radius 1 = Lochrand, im Spiel 4,6): Risse laufen aus, die Bodenplatten kippen von der Mitte her weg und stürzen, Staub schießt hoch, rote Glut von unten, Funken steigen (impact, 2 s).'); ph = f.phase('impact', 2.0, fps=takt); g = rnd(5)
    ph(risse(13, 7, 1.12, GLUT, 1.0, 0.035, 14, y=0.012), 'glow', lambda u: dict(s=E3 * out(u / 0.10) * (1 - ein((u - 0.22) / 0.14)) if u < 0.36 else E3 * 0))
    for i, (m, c) in enumerate(platten(platt, 5, 1.0, 0.09, ecken)):
        R = np.linalg.norm(c); s0 = 0.05 + 0.24 * R + g.uniform(0, 0.05); ax = np.cross([0, 1, 0], c / max(R, 1e-6)) * g.uniform(0.6, 1.2) + g.uniform(-0.3, 0.3, 3) * [1, 0.6, 1]
        ph(m, 'core', lambda u, c=c, s0=s0, ax=ax, R=R: (lambda v: dict(t=c * (1 - 0.22 * ease(v * 1.4)) + [0, (0.012 * np.sin(90 * u + 9 * R) if v <= 0 and u > 0.03 else 0) - 3.4 * v ** 2.0 - 0.10 * ease(v * 7), 0], r=ax * -(150 * v ** 1.2 + 12 * ease(v * 6)), s=E3 * (1 - ease((v - 0.86) / 0.14))))(np.clip((u - s0) / 0.60, 0, 1)))
    for k in range(9): an = k * 2.4; R = 0.95 * np.sqrt((k + 0.5) / 9); s0 = 0.08 + 0.2 * R; ph(klotz(g.uniform(0.035, 0.085), 1, k + 50, 9), 'core', lambda u, an=an, R=R, s0=s0, h=g.uniform(0.1, 0.35), d=g.uniform(-900, 900, 3): (lambda v: dict(t=(np.cos(an) * R, 1.6 * h * v * 4 * (0.35 - v) * (v < 0.35) - (3.6 * max(0, v - 0.33) ** 1.7), np.sin(an) * R), r=d * v, s=E3 * pop(v, 0, 0.05, 0.85, 1.0)))(np.clip((u - s0) / 0.65, 0, 1)))
    ph(boden(1.05, GLUT, 48, 7, 0.9, -1.9), 'glow', lambda u: dict(s=E3 * ease((u - 0.12) / 0.4) * (1 - ease((u - 0.88) / 0.12)) * (1 + 0.03 * np.sin(50 * u))))
    for k in range(7): an = k * 0.898; ph(zunge(1.7 + 0.3 * (k % 3), 0.30, GLUT, 0.45, k + 5, 12, 5, 2, 0.12).t(0, -1.9, 0), 'glow', lambda u, an=an, k=k: dict(t=(np.cos(an) * 0.55, 0, np.sin(an) * 0.55), r=(0, 0, 0), s=np.array([1, 1, 1]) * pop(u, 0.2 + 0.02 * k, 0.45, 0.72, 0.98)))
    for k in range(4): K = total([funke(0.09, 0.012, GLUT).t(np.cos(b) * R, dy, np.sin(b) * R) for b, R, dy in zip(g.uniform(0, TAU, 9), g.uniform(0.15, 0.95, 9), g.uniform(0, 0.8, 9))]); s0 = 0.22 + 0.10 * k; ph(K, 'glow', lambda u, s0=s0, k=k: (lambda v: dict(t=(0, -1.7 + 2.5 * v, 0), r=(0, 70 * v, 0), s=np.array([1, 1, 1]) * pop(v, 0, 0.12, 0.65, 1.0)))(np.clip((u - s0) / 0.5, 0, 1)))
    staubring(ph, staub, 1.08, 41, 0.36, 0.55, 0.5, 0.10, 0.95, [(0, '#efdcb8'), (0.5, '#cbb08a'), (1, '#8e7352')], y=0.08, start=0.75); staubring(ph, glut, 0.45, 47, 0.46, 1.05, 0.46, 0.22, 1.0, [(0, '#f0cfa0'), (0.5, '#c08a5c'), (1, '#7a3a20')], y=-0.3); ph(sandwelle(1.04, 0.10, 0.12, 60, 12), 'core', woge(0.96, 1.02, 0.5, 0.06, 0.3, 0.62, 0.96, 0.10, dreh=0)); return f
