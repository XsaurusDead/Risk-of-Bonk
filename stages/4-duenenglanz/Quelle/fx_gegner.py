"""Angriffseffekte der Gegner von Dünenglanz: Mumie, Sandskorpion, Wüstenkobra, Schakal, Grabgeist, Grabwächter, Sandgolem, Schwarmskarabäus."""
from fx_kern import *

LEINEN = [(0, '#fff4d8'), (0.4, '#e6d3a6'), (0.75, '#b89a68'), (1, '#6e5433')]
BRONZE = [(0, '#fff2b8'), (0.3, '#ffc648'), (0.7, '#c07a1c'), (1, '#5c3208')]


def binde(L=0.9, w=0.05, n=16, seed=1, st=LEINEN):
    """Leinenbinde entlang +Y: Webkanten, Falten, Schmutzflecken, ausgefranstes Ende. Gewichte für eine Kette aus drei Gelenken."""
    g = rnd(seed); u = np.linspace(0, 1, n); q = np.array([-1, -0.72, 0, 0.72, 1.0]); U, Q = np.meshgrid(u, q, indexing='ij'); wid = w * (1 - 0.35 * U) * (1 + 0.10 * np.sin(U * 17 + seed)); fr = np.where(U > 0.95, 1 + 0.35 * g.uniform(-1, 1, U.shape), 1); dre = 0.9 * np.sin(U * 5 + seed) * U
    V = np.stack([Q * wid * np.cos(dre), U * L * fr, Q * wid * np.sin(dre) + 0.05 * L * np.sin(U * 9 + seed) * U], -1); t = np.clip(0.28 + 0.25 * np.abs(Q) + 0.14 * np.sin(U * 40) * 0.5 + 0.22 * g.uniform(-1, 1, U.shape) * U + 0.25 * U, 0, 1); W = np.stack([np.clip(1 - 2 * U, 0, 1), 1 - np.abs(2 * U - 1), np.clip(2 * U - 1, 0, 1)], -1).reshape(-1, 3)
    return Netz(V, gridF(n, 5), ramp(t, st)), W


@fx
def mumienhieb():
    f = FX('mumienhieb', 'Mumienhieb', 'Schlag der Mumie: fünf Leinenbinden peitschen durch die Luft und reißen, Grabstaub quillt, Skarabäensiegel-Splitter fliegen (impact; auch Grabstaub, wenn Mumien aufstehen).'); ph = f.phase('impact', 0.6)
    for k in range(5):   # Binden: Kette aus drei Gelenken, das Ende läuft dem Schlag nach
        m, W = binde(0.85 + 0.1 * (k % 3), 0.045 + 0.01 * (k % 2), 14, k + 1); tilt = -62 + 31 * k
        def gl(i, k=k, tilt=tilt):
            def fn(u):
                v = u - 0.05 * i; schw = -95 + 150 * out((v - 0.02 * k) / 0.42) + 16 * np.sin(12 * u - 1.4 * i) * (1 - u); return dict(t=(0.05 * np.sin(k * 2), -0.05 + 0.03 * k, 0.12), r=(schw * 0.55 + 10 * i * np.sin(9 * u + k), tilt * 0.4, tilt + schw * 0.35), s=np.array([1, 1.0, 1]) * ease(u / 0.10) * (1 - ease((u - 0.55 - 0.08 * i) / 0.33)))
            return fn
        ph.kette(m.r(-60, 0, 0), 'core', [gl(i) for i in range(3)], W)
    for k in range(3): ph(bogen(0.5, 0.86 - 0.1 * k, -75, 75, LEINEN, 0.42, 26, 5, k + 3, 0.8).r(0, 0, -34 + 30 * k), 'glow', lambda u, k=k: dict(r=(0, -80 + 120 * out((u - 0.03 * k) / 0.4), 0), t=(0, 0.02 * k, 0.15), s=E3 * pop(u, 0.02 * k, 0.12 + 0.02 * k, 0.28, 0.62)))
    staubring(ph, 6, 0.55, 5, 0.24, 0.30, 0.42, 0.04, 1.0, [(0, '#e2d3ac'), (0.5, '#bfa77c'), (1, '#8a7350')], y=-0.12); brocken(ph, 5, 0.75, 7, 0.035, 0.7, 1.6, 0.03, 0.95, 1, boden=None, von=0.08, st=LEINEN); funkenflug(ph, 1, 9, 0.7, 3, LEINEN, 0.16, t1=0.6); return f


@fx
def skorpionstich():
    f = FX('skorpionstich', 'Skorpionstich', 'Giftstich des Sandskorpions: der Stich blitzt auf, eine Giftkrone spritzt hoch, zähe Tropfen fliegen, ein Giftfaden kringelt sich (impact).'); ph = f.phase('impact', 0.5)
    ph(krone(0.17, 0.34, GIFT, 36, 6, 7, 2, 1.1), 'core', lambda u: dict(t=(0, -0.06 - 0.1 * ein(u), 0), r=(0, 30 * u, 0), s=np.array([0.35 + 0.8 * out(u / 0.45), pop(u, 0, 0.22, 0.34, 0.95), 0.35 + 0.8 * out(u / 0.45)]) * (1 - ease((u - 0.45) / 0.38))))
    ph(puff(0.42, GIFT, 0.75, 3, 16, 5), 'glow', lambda u: dict(s=E3 * (0.25 + 0.95 * out(u / 0.18)) * (1 - ease((u - 0.16) / 0.4)), r=(0, 70 * u, 40 * u)))
    for k in range(3): ph(total([zunge(0.62, 0.028, GIFT, 0.95, 3 * k + j, 8, 3, 2, 0.05).r(58 - 14 * j, 120 * k + 40 * j, 0) for j in range(3)]), 'glow', lambda u, k=k: dict(s=E3 * (0.4 + 0.8 * out(u / 0.2)) * pop(u, 0.0, 0.08, 0.16 + 0.05 * k, 0.55 + 0.1 * k)))
    g = rnd(4)
    for k in range(8): an = k * 0.785 + g.uniform(-0.3, 0.3); v = g.uniform(0.35, 0.8); ph(tropfen(g.uniform(0.020, 0.040), GIFT, 1, 1.9).r(180, 0, 0), 'core', wurf((0, 0, 0), (np.cos(an) * v, g.uniform(0.8, 1.5), np.sin(an) * v), 1.7, 0.02, 1.0, richt=True, streck=0.6, ab=0.4))
    ph(welle(0.55, 0.16, GIFT, 0.8, 56, 5, 0), 'glow', lambda u: dict(s=E3 * (0.1 + out(u / 0.5)) * (1 - ease((u - 0.3) / 0.45)))); funkenflug(ph, 1, 12, 0.7, 8, GIFT, 0.13, t1=0.7); return f


@fx
def kobragift():
    f = FX('kobragift', 'Kobragift', 'Gespuckter Giftklumpen der Wüstenkobra (Bogenflug, Projektil w4gift): Gift sammelt sich zwischen zwei Fängen (cast), wabernder Klumpen mit Tropfenschweif (flight), Spritzkrone und blubbernde Lache (impact).'); ph = f.phase('cast', 0.45)
    ph(blase(0.12, GIFT, 2, 4), 'core', lambda u: dict(s=E3 * (0.15 + 0.95 * ease(u / 0.75)) * (1 - ease((u - 0.86) / 0.14)) * (1 + 0.07 * np.sin(30 * u)), r=(120 * u, 240 * u, 0), t=(0, 0, -0.10 * ein((u - 0.6) / 0.4)))); ph(schein(0.32, GIFT, 0.6, 5), 'glow', lambda u: dict(s=E3 * (0.2 + 0.9 * ease(u / 0.8)) * (1 - ease((u - 0.85) / 0.15)), r=(0, 0, 200 * u)))
    for sx in (-1, 1): ph(zahn(0.24, 0.022, 0.35, 6, 7, ((0, '#6ea83a'), (0.25, '#e8f0c0'), (1, '#ffffff'))).t(sx * 0.075, 0.20, -0.05), 'core', lambda u, sx=sx: dict(t=(0, -0.06 * ease(u / 0.5), 0), s=E3 * pop(u, 0.02, 0.25, 0.8, 1.0)))
    for k in range(3): ph(band(0.85, 0.0, 0.42, 0.07, 0.022, GIFT, 0.9, k * 2.09, 26, 4).r(90, 0, 0), 'glow', lambda u, k=k: dict(r=(0, 0, 420 * u), s=E3 * pop(u, 0.03 * k, 0.25, 0.7, 0.98) * (1.15 - 0.4 * u)))
    g = rnd(2)
    for k in range(6): d = g.normal(size=3); d /= np.linalg.norm(d); s0 = 0.09 * k; ph(tropfen(0.028, GIFT, 1, 1.6).q(d), 'core', lambda u, d=d, s0=s0: dict(t=d * 0.36 * (1 - ease((u - s0) / 0.42)), s=E3 * pop(u, s0, s0 + 0.12, s0 + 0.3, s0 + 0.42)))
    ph = f.phase('flight', 0.5, True)
    ph(blase(0.17, GIFT, 3, 7, (1, 1, 1.12), 0.12, 7), 'core', lambda u: dict(s=(1 + 0.10 * np.sin(TAU * 2 * u), 1 - 0.10 * np.sin(TAU * 2 * u), 1 + 0.07 * np.cos(TAU * 2 * u)), r=(0, 0, 360 * u))); ph(schein(0.36, GIFT, 0.42, 9), 'glow', lambda u: dict(r=(0, 0, -360 * u)))
    for k in range(4): ph(zunge(0.62 - 0.08 * (k % 2), 0.10, GIFT, 0.6, k + 3, 10, 5, 2, 0.12).r(90, 0, 0).t(0.06 * np.cos(k * 1.57), 0.06 * np.sin(k * 1.57), 0.02), 'glow', lambda u, k=k: dict(r=(0, 0, 360 * u + 5 * k), s=(1, 1, 1 + 0.16 * np.sin(TAU * (2 * u + k / 4)))))
    for k in range(7): o = (k * 0.618) % 1; ph(tropfen(0.042 - 0.003 * k, GIFT, 1, 2.0).r(90, 0, 0), 'core', lambda u, o=o, k=k: (lambda v: dict(t=(np.cos(k * 2.4) * (0.07 + 0.05 * v), np.sin(k * 2.4) * (0.07 + 0.05 * v) - 0.10 * v * v, 0.10 + 0.62 * v), s=E3 * ease(v / 0.12) * (1 - v) ** 0.8))(lauf(u, o)))
    ph = f.phase('impact', 1.2)
    ph(krone(0.30, 0.50, GIFT, 54, 8, 9, 5, 0.9), 'core', woge(0.3, 1.25, 0.22, 0, 0.10, 0.14, 0.46, 0.40, y=-0.02))
    ph(lache(0.86, 6, GIFT), 'core', lambda u: dict(s=np.array([1, 0.3 + 0.7 * out(u / 0.2), 1]) * (0.12 + 0.88 * feder(u / 0.45, 1.2, 4)) * (1 - ein((u - 0.62) / 0.38)))); ph(boden(1.0, GIFT, 28, 5, 0.42, 0.045), 'glow', lambda u: dict(s=E3 * (0.2 + 0.85 * out(u / 0.2)) * (1 - ease((u - 0.6) / 0.4)))); g = rnd(7)
    for k in range(7): an = k * 2.4; R = 0.62 * np.sqrt((k + 0.5) / 7); s0 = 0.18 + 0.075 * k; q = g.uniform(0.05, 0.10); ph(blase(q, GIFT, 1, k, (1, 0.8, 1), 0.03, 1), 'core', lambda u, an=an, R=R, s0=s0: dict(t=(np.cos(an) * R, 0.02 + 0.03 * ease((u - s0) / 0.2), np.sin(an) * R), s=E3 * pop(u, s0, s0 + 0.17, s0 + 0.17, s0 + 0.21) * 1.15))
    for k in range(8): an = k * 0.785 + g.uniform(-0.3, 0.3); v = g.uniform(0.5, 1.1); ph(tropfen(g.uniform(0.03, 0.06), GIFT, 1, 1.9).r(180, 0, 0), 'core', wurf((0, 0.05, 0), (np.cos(an) * v, g.uniform(0.9, 1.7), np.sin(an) * v), 2.6, 0.01, 0.62, richt=True, streck=0.6, boden=0.0))
    for k in range(3): ph(wolke(0.26, [(0, '#d8f08a'), (0.6, '#8ab84a'), (1, '#4a7a2a')], 0.30, k + 40, lagen=3), 'dunst', lambda u, k=k: dict(t=(0.35 * np.cos(k * 2.1 + u), 0.12 + 0.55 * u, 0.35 * np.sin(k * 2.1 + u)), r=(0, 60 * u, 70 * u), s=E3 * (0.4 + 0.9 * u) * pop(u, 0.08, 0.3, 0.45, 1.0)))
    funkenflug(ph, 1, 12, 0.9, 11, GIFT, 0.14, t1=0.35); return f


def lache(r=0.9, seed=1, st=GIFT, n=44, y=0.0):
    """Zähe Lache mit gewölbtem Rand, Schlieren und Glanz (deckend)."""
    q = np.array([0, 0.3, 0.55, 0.74, 0.88, 0.96, 1.0]); hh = np.array([0.012, 0.012, 0.014, 0.020, 0.032, 0.022, 0.0]); ph = np.linspace(0, TAU, n, endpoint=False); w = 1 + wellig(ph, seed, 0.24, (2, 3, 5, 7)); I, P = np.meshgrid(np.arange(7), ph, indexing='ij'); rad = r * q[I] * (1 + (w[None] - 1) * q[I]) * 0.92; tt = np.array([0.66, 0.60, 0.70, 0.55, 0.28, 0.55, 0.95])[I] + 0.10 * np.sin(P * 3 + 9 * q[I]) * (q[I] < 0.8); tt = tt - 0.22 * np.clip(np.cos(P - 0.9), 0, 1) ** 3 * (I == 4) - 0.35 * np.exp(-((P - 4.1) / 0.35) ** 2) * (I == 2); return Netz(np.stack([rad * np.cos(P), y + hh[I], rad * np.sin(P)], -1), gridF(7, n, True)[:, ::-1], ramp(np.clip(tt, 0, 1), st).reshape(-1, 3))


def gebiss(oben=True, n=7, R=0.30, L=0.17, st=None):
    """Zahnbogen eines Raubtiers: vorn (−Z) lange Fänge, seitlich kürzere Reißzähne, goldener Kieferrand."""
    ms = []; w = np.radians(np.linspace(-78, 78, n))
    for i, a in enumerate(w): lang = L * (1.0 if i in (1, n - 2) else 0.72 if abs(i - (n - 1) / 2) < 1.1 else 0.55); ms.append(zahn(lang, 0.034 if i in (1, n - 2) else 0.024, 0.35, 6, 6).r(0, np.degrees(-a) + 180, 0).t(np.sin(a) * R * 0.75, 0, -np.cos(a) * R))
    k = np.radians(np.linspace(-92, 92, 18)); P = np.stack([np.sin(k) * R * 0.75, 0.012 + 0 * k, -np.cos(k) * R], 1); ms.append(rohr(P, 0.026 * np.sin(np.linspace(0.25, np.pi - 0.25, 18)) ** 0.5, 6, BRONZE, t=0.25 + 0.25 * np.sin(np.linspace(0, 30, 18)))); m = total(ms); return m if oben else m.s(1, -1, 1)


@fx
def schakalbiss():
    f = FX('schakalbiss', 'Schakalbiss', 'Biss des Schakals: goldenes Geistergebiss schnappt zu, zwei Hiebsicheln, Funken und Sandfetzen (impact, vorn = -Z; auch der Biss der Kobra).'); ph = f.phase('impact', 0.45)
    for sy, ob in ((1, True), (-1, False)):
        ph(gebiss(ob), 'core', lambda u, sy=sy: dict(t=(0, sy * (0.02 + 0.30 * (1 - ein(u / 0.30)) * (u < 0.30) + 0.03 * np.sin(40 * u) * (u > 0.30) * (1 - u)), 0.12 - 0.05 * u), r=(sy * 34 * (1 - ein(u / 0.30)), 0, 0), s=E3 * 1.05 * pop(u, 0, 0.13, 0.55, 0.95)))
        ph(bogen(0.26, 0.46, -80, 80, GOLD, 0.8, 28, 5, 3 if ob else 4, 0.7).r(0, 0, 90), 'glow', lambda u, sy=sy: dict(t=(0.22 * sy, 0, 0.12), r=(sy * (70 - 110 * ein(u / 0.32)), 0, -sy * 14), s=E3 * pop(u, 0.02, 0.2, 0.42, 0.8)))
    ph(puff(0.36, GOLD, 0.8, 6, 16, 5), 'glow', lambda u: dict(t=(0, 0, -0.16), s=E3 * (0.2 + 1.0 * out((u - 0.28) / 0.2)) * (u > 0.28) * (1 - ease((u - 0.36) / 0.4)))); funkenflug(ph, 2, 11, 0.62, 5, GOLD, 0.15, t0=0.28, t1=1.0, g=0.35)
    g = rnd(5)
    for k in range(5): an = k * 1.257; ph(klotz(0.03, 1, k + 3, 9, st=SAND[::-1] if 0 else STEIN), 'core', wurf((0, 0, -0.16), (np.cos(an) * 0.5, g.uniform(0.5, 1.0), np.sin(an) * 0.5), 1.4, 0.28, 1.0, g.uniform(-700, 700, 3)))
    return f


def schaedel(r=0.13):
    """Totenschädel, Gesicht nach -Z (Oberteil) und Unterkiefer, je mit Zähnen; Augenhöhlen glühen."""
    V, F = kugel(3); x, y, z = V.T; P = V * np.array([0.80, 0.92, 1.04]); g = lambda c, w, d: d * np.exp(-(((V - np.array(c) / np.linalg.norm(c)) ** 2).sum(1)) / w ** 2); aug = g((0.38, 0.02, -0.90), 0.21, 1) + g((-0.38, 0.02, -0.90), 0.21, 1); nase = g((0, -0.30, -0.95), 0.12, 1); joch = g((0.68, -0.28, -0.66), 0.22, 1) + g((-0.68, -0.28, -0.66), 0.22, 1); braue = g((0.34, 0.34, -0.88), 0.20, 1) + g((-0.34, 0.34, -0.88), 0.20, 1); schl = g((0.86, 0.12, -0.45), 0.28, 1) + g((-0.86, 0.12, -0.45), 0.28, 1)
    rad = 1 - 0.30 * aug - 0.16 * nase + 0.13 * joch + 0.07 * braue - 0.10 * schl; P = P * rad[:, None]; u = np.clip((-0.42 - y) / 0.35, 0, 1); P[:, 1] = np.where(y < -0.42, -0.42 * 0.92 + (P[:, 1] + 0.42 * 0.92) * 0.42, P[:, 1]); P[:, 0] *= 1 - 0.26 * u * (z < 0); zz = (y < -0.42) & (z < -0.2); t = 0.36 - 0.52 * np.clip(y, -1, 1) * 0.5 + 0.55 * np.exp(-((aug - 0.42) / 0.16) ** 2) - 0.10 * braue + 0.25 * schl + 0.06 * rausch3(V, 4, 7) + 0.25 * zz * (np.sin(np.arctan2(x, -z) * 26) > 0.55); K = [(0, '#fff6dc'), (0.30, '#d8c8b8'), (0.62, '#8a6f94'), (1, '#2a1848')]; C = ramp(np.clip(t, 0, 1), K); a = np.clip(aug * 1.9 - 0.45, 0, 1)[:, None]; C = C * (1 - a) + ramp(np.clip((1 - aug) / 0.42, 0, 1), [(0, '#ffffff'), (0.30, '#d9a6ff'), (0.55, '#6a28d8'), (1, '#12062a')]) * a; n = np.clip(nase * 1.4, 0, 1)[:, None]; C = C * (1 - n) + hexc('#241046') * n; ob = Netz(P * r, F, C)
    w = np.radians(np.linspace(-118, 118, 17)); k = np.array([(-0.34, 0.02), (0.02, 0.06), (0.10, 0.0), (0.05, -0.13), (-0.10, -0.15)]); I, J = np.meshgrid(np.arange(17), np.arange(5), indexing='ij'); R = 0.56 + 0.6 * k[J, 0] * 0.5; auf = 0.46 * np.clip(np.abs(w[I]) - 1.15, 0, 1) ; V2 = np.stack([np.sin(w[I]) * R * 0.98, -0.60 + k[J, 1] * 1.15 + auf, -np.cos(w[I]) * R * 1.05 - 0.14], -1); t2 = np.array([0.5, 0.05, 0.1, 0.4, 0.8])[J] + 0.4 * (J == 1) * (np.sin(w[I] * 26) > 0.5); return ob, Netz(V2.reshape(-1, 3) * r, gridF(17, 5), ramp(np.clip(t2, 0, 1), K).reshape(-1, 3))


@fx
def grabfluch():
    f = FX('grabfluch', 'Grabfluch', 'Fluchgeschoss des Grabgeists (gerade, Projektil w4fluch): violette Zeichen kreisen in die Knochenhand (cast), klappernder Totenschädel mit Geisterflammen (flight), Fluchring mit aufsteigenden Zeichen und Seelenfetzen (impact).'); ph = f.phase('cast', 0.55); ZN = ['auge', 'viper', 'ankh', 'feder', 'kobra', 'stern', 'skarab', 'was']
    ph(puff(0.34, FLUCH, 0.8, 3, 18, 5), 'glow', lambda u: dict(s=E3 * (0.15 + 0.95 * ease(u / 0.8)) * (1 - ease((u - 0.9) / 0.1)) * (1 + 0.06 * np.sin(40 * u)), r=(0, 0, 260 * u))); ph(blase(0.10, FLUCH, 2, 3, wab=0.16), 'core', lambda u: dict(s=E3 * ease((u - 0.1) / 0.6) * (1 - ease((u - 0.88) / 0.12)), r=(200 * u, 300 * u, 0)))
    for k in range(6): ph(zeichen(ZN[k], 0.13, FLUCH, 0.03, 1.0, 16), 'glow', lambda u, k=k: (lambda v: dict(t=(np.sin(k * 1.047 + 5.5 * u) * 0.46 * (1 - ease(v)), np.cos(k * 1.047 + 5.5 * u) * 0.46 * (1 - ease(v)), -0.05), r=(0, 40 * np.sin(6 * u + k), 0), s=E3 * pop(v, 0, 0.18, 0.72, 1.0)))(np.clip((u - 0.03 * k) / 0.75, 0, 1)))
    for k in range(3): ph(band(0.9, 0.0, 0.50, 0.06, 0.028, GEIST if k == 1 else FLUCH, 0.85, k * 2.09, 28, 4).r(90, 0, 0), 'glow', lambda u, k=k: dict(r=(0, 0, 380 * u), s=E3 * pop(u, 0.02 * k, 0.3, 0.75, 1.0) * (1.2 - 0.5 * u)))
    ph = f.phase('flight', 0.6, True); ob, un = schaedel(0.155); ph(ob, 'core', lambda u: dict(r=(6 * np.sin(TAU * u), 7 * np.cos(TAU * u), 5 * np.sin(TAU * 2 * u)), t=(0, 0.012 * np.sin(TAU * 2 * u), 0)))
    ph(un, 'core', lambda u: dict(r=(6 * np.sin(TAU * u) - 9 - 9 * np.sin(TAU * 3 * u), 7 * np.cos(TAU * u), 5 * np.sin(TAU * 2 * u)), t=(0, 0.012 * np.sin(TAU * 2 * u) - 0.012, 0)))
    ph(schein(0.40, FLUCH, 0.30, 5), 'glow', lambda u: dict(r=(0, 0, 360 * u), t=(0, 0, 0.10)))
    for k in range(7): st = GEIST if k % 3 == 0 else FLUCH; ph(zunge(0.98 - 0.12 * (k % 3), 0.085, [(0, '#b884ff'), (0.4, '#7d3cf0'), (1, '#2a0f78')] if k % 3 else GEIST, 0.62, k + 11, 12, 5, 2, 0.16).r(90, 0, 0).t(0.115 * np.cos(k * 0.898), 0.115 * np.sin(k * 0.898) + 0.02, 0.06), 'glow', lambda u, k=k: dict(r=(0, 0, 14 * np.sin(TAU * (u + k / 7))), s=(1, 1, 1 + 0.20 * np.sin(TAU * (2 * u + k / 7)))))
    for k in range(6): o = k / 6; ph(funke(0.10, 0.016, GEIST if k % 2 else FLUCH).r(90, 0, 0), 'glow', lambda u, o=o, k=k: (lambda v: dict(t=(np.cos(k * 2.4 + 3 * v) * (0.13 + 0.10 * v), np.sin(k * 2.4 + 3 * v) * (0.13 + 0.10 * v), 1.1 * v), s=E3 * ease(v / 0.1) * (1 - v)))(lauf(u, o)))
    ph = f.phase('impact', 0.6); ph(puff(0.62, FLUCH, 0.75, 7, 20, 6), 'glow', lambda u: dict(s=E3 * (0.2 + out(u / 0.2)) * (1 - ease((u - 0.18) / 0.4)), r=(0, 60 * u, 40 * u)))
    for k, (st, w) in enumerate(((FLUCH, 0.22), (GEIST, 0.12))): ph(welle(0.95, w, st, 0.95, 56, 6, 0), 'glow', lambda u, k=k: (lambda v: dict(r=(18 * (1 - 2 * k), 60 * v, 0), s=E3 * (0.1 + 0.95 * out(v)) * (1 - ease((v - 0.45) / 0.5)) * (v > 0)))((u - 0.06 * k) / 0.75))
    for k in range(6): an = k * 1.047; ph(zeichen(ZN[k + 2], 0.20, FLUCH if k % 2 else GEIST, 0.045, 1.0, 16).r(0, 90 - np.degrees(an), 0), 'glow', lambda u, an=an, k=k: dict(t=(np.cos(an) * (0.2 + 0.5 * out(u / 0.6)), -0.05 + 0.42 * out(u), np.sin(an) * (0.2 + 0.5 * out(u / 0.6))), s=E3 * pop(u, 0.02 * k, 0.2 + 0.02 * k, 0.55, 1.0)))
    for k in range(6): ph(zunge(0.62, 0.11, FLUCH, 0.6, k + 30, 11, 5, 2, 0.3).r(35 + 25 * (k % 2), 60 * k, 0), 'glow', lambda u, k=k: dict(r=(0, 70 * u, 0), s=E3 * pop(u, 0.0, 0.2, 0.32, 0.9) * (0.7 + 0.5 * u)))
    funkenflug(ph, 2, 10, 0.95, 9, FLUCH, 0.16, g=0.1); return f


@fx
def chepesch():
    f = FX('chepesch', 'Chepesch-Hieb', 'Sichelschwert des Grabwächters: senkrechter Hieb mit goldener Klingenspur (cast, vorn = -Z), Rundhieb (area, Radius 1, vorn = -Z) mit mitlaufenden Funken und Zeichen, Funkenschlag mit Kerbe (impact).'); ph = f.phase('cast', 0.45)
    for k in range(4): R = 1.28 - 0.15 * k; ph(bogen(R - 0.34 + 0.05 * k, R, -85, 85, GOLD if k < 3 else BRONZE, 0.95 - 0.14 * k, 38, 7 if k == 0 else 5, k + 2, 0.75, 1.1).r(0, 0, 90), 'glow', lambda u, k=k: dict(t=(0.03 * (k - 1.5), -0.15, 0.55), r=(95 - 165 * out((u - 0.025 * k) / 0.55), 0, 5 * (k - 1.5)), s=np.array([1, 1, 1]) * pop(u, 0.02 * k, 0.12 + 0.02 * k, 0.36, 0.95)))
    q = np.radians(np.linspace(-60, 82, 22)); K = np.stack([0 * q, np.sin(q) * 1.22, -np.cos(q) * 1.22], 1); ph(rohr(K, 0.028 * np.sin(np.linspace(0.08, np.pi * 0.96, 22)) ** 0.7, 5, [(0, '#ffb52e'), (0.6, '#fff2c0'), (1, '#ffffff')], schatten=False), 'core', lambda u: dict(t=(0, -0.15, 0.55), r=(95 - 165 * out(u / 0.5), 0, 0), s=np.array([1, 1, 1]) * pop(u, 0, 0.1, 0.3, 0.6)))
    g = rnd(3)
    for k in range(9): a0 = np.radians(70 - 15 * k); s0 = 0.05 + 0.04 * k; ph(funke(0.16, 0.013, GOLD), 'glow', wurf((g.uniform(-.05, .05), np.sin(a0) * 1.15 - 0.15, 0.55 - np.cos(a0) * 1.15), (g.uniform(-.35, .35), -0.5 * np.cos(a0), -0.45 * np.sin(a0) - 0.3), 0.35, s0, min(1, s0 + 0.55), richt=True, streck=0.5, ab=0.6))
    ph = f.phase('area', 0.55)
    for k in range(4): R = 1.0 - 0.09 * k; ph(bogen(R - 0.26 + 0.03 * k, R, -170 + 14 * k, 0, GOLD if k < 3 else BRONZE, 0.95 - 0.13 * k, 44, 7 if k == 0 else 5, k + 20, 0.8, 1.2, 0.02 * (k - 1.5), 0.05), 'glow', lambda u, k=k: dict(r=(3 * (k - 1.5), 150 - 330 * out((u - 0.02 * k) / 0.72), 0), t=(0, 0.02 * np.sin(6 * u + k), 0), s=np.array([1, 1, 1]) * (0.72 + 0.28 * out(u / 0.4)) * pop(u, 0, 0.1, 0.6, 1.0)))
    q = np.radians(np.linspace(-105, 0, 24)); K = np.stack([np.sin(q) * 0.985, 0 * q, -np.cos(q) * 0.985], 1); ph(rohr(K, 0.020 * np.sin(np.linspace(0.05, np.pi * 0.94, 24)) ** 0.7, 5, [(0, '#ffb52e'), (0.6, '#fff2c0'), (1, '#ffffff')], schatten=False), 'core', lambda u: dict(r=(-4.5, 150 - 330 * out(u / 0.72), 0), s=np.array([1, 1, 1]) * (0.72 + 0.28 * out(u / 0.4)) * pop(u, 0, 0.1, 0.45, 0.8)))
    for k in range(12): w = 150 - 330 * out((k + 0.5) / 12); a0 = -np.radians(w); s0 = 0.72 * (k + 0.5) / 12; ph(funke(0.13, 0.011, GOLD), 'glow', wurf((np.sin(a0) * 0.92, 0, -np.cos(a0) * 0.92), (np.cos(a0) * 0.5 + np.sin(a0) * 0.2, g.uniform(0.0, 0.35), np.sin(a0) * 0.5 - np.cos(a0) * 0.2), 0.4, s0, min(1.0, s0 + 0.5), richt=True, streck=0.5, ab=0.6))
    for k in range(5): a0 = k * 1.257; ph(wolke(0.15, STAUB, 0.4, k + 70, lagen=2), 'dunst', lambda u, a0=a0: (lambda v: dict(t=(np.sin(a0) * (0.8 + 0.2 * v), -0.75 + 0.25 * v, -np.cos(a0) * (0.8 + 0.2 * v)), r=(0, 0, 90 * v), s=E3 * (0.4 + v) * pop(v, 0, 0.15, 0.4, 1.0)))(np.clip((u - 0.1) / 0.9, 0, 1)))
    ph = f.phase('impact', 0.45); ph(puff(0.46, GOLD, 0.85, 4, 18, 5), 'glow', lambda u: dict(s=E3 * (0.2 + 0.95 * out(u / 0.18)) * (1 - ease((u - 0.15) / 0.4)), r=(0, 50 * u, 30 * u)))
    for k in range(2): ph(total([zunge(0.85, 0.030, GOLD, 1.0, j + 4 * k, 8, 3, 2, 0.02).r(0, 0, 45 + 90 * j + 12 * k) for j in range(4)]), 'glow', lambda u, k=k: dict(r=(0, 90 * k, 40 * u), s=E3 * (0.3 + 0.9 * out(u / 0.2)) * pop(u, 0, 0.1, 0.2, 0.7)))
    ph(welle(0.62, 0.14, GOLD, 0.85, 56, 5, 0), 'glow', lambda u: dict(r=(90, 0, 0), s=E3 * (0.1 + out(u / 0.5)) * (1 - ease((u - 0.25) / 0.45)))); funkenflug(ph, 3, 11, 0.95, 12, GOLD, 0.20, g=0.55, t1=0.95); brocken(ph, 5, 0.8, 14, 0.035, 0.9, 1.6, 0.0, 1.0, 1, boden=None, von=0.05, st=BRONZE[::-1] if 0 else STEIN); return f


@fx
def golemfaust():
    f = FX('golemfaust', 'Golemfaust', 'Faustschlag des Sandgolems: der Boden reißt auf, Sandsteinbrocken und Sandwelle spritzen weg, Staub quillt (impact).'); ph = f.phase('impact', 0.8)
    ph(puff(0.75, GOLD, 0.6, 3, 18, 5), 'glow', lambda u: dict(s=E3 * (0.2 + out(u / 0.12)) * (1 - ease((u - 0.10) / 0.28)))); ph(sandwelle(0.72, 0.30, 0.26, 48, 3), 'core', woge(0.25, 1.25, 0.5, 0, 0.16, 0.28, 0.85, 0.30, y=-0.42))
    ph(risse(8, 4, 1.0, GOLD, 1.0, 0.06, 10), 'glow', lambda u: dict(t=(0, -0.44, 0), s=np.array([1, 1, 1]) * out(u / 0.14) * (1 - ein((u - 0.45) / 0.5)))); brocken(ph, 9, 1.15, 5, 0.13, 1.5, 2.5, 0.0, 1.0, 2, y=-0.2, boden=-0.42, von=0.2); staubring(ph, 7, 0.95, 9, 0.32, 0.55, 0.5, 0.02, 1.0, y=-0.25)
    for k in range(6): an = k * 1.047; ph(zunge(0.95, 0.13, SAND, 0.75, k + 3, 10, 5, 2, 0.10).r(38 + 14 * (k % 2), 90 - np.degrees(an), 0).t(0, -0.4, 0), 'staub', lambda u, k=k: dict(s=np.array([1, 1, 1]) * pop(u, 0.01 * k, 0.16, 0.24, 0.78) * (0.8 + 0.4 * u), t=(0, 0.4 * (pop(u, 0.01 * k, 0.16, 0.24, 0.78) * (0.8 + 0.4 * u) - 1) , 0)))
    funkenflug(ph, 2, 9, 1.2, 6, SAND, 0.15, g=0.8, y=-0.25); return f


@fx
def golemstampf():
    f = FX('golemstampf', 'Sandstampfen', 'Stampfen des Sandgolems: Sandwelle rollt nach außen, der Boden reißt glühend auf, Sandsteinzacken brechen im Doppelring hervor (area, Radius 1), dazu Staubwalze und Geröll (impact).'); ph = f.phase('area', 1.2)
    ph(sandwelle(0.86, 0.17, 0.15, 60, 7), 'core', woge(0.08, 1.06, 0.42, 0, 0.08, 0.30, 0.66, 0.17)); ph(welle(1.0, 0.24, GOLD, 0.95, 64, 6), 'glow', lambda u: dict(s=E3 * (0.08 + 0.94 * out(u / 0.40)) * (1 - ease((u - 0.34) / 0.25))))
    ph(risse(10, 8, 0.96, GOLD, 1.0, 0.045, 12), 'glow', lambda u: dict(t=(0, -0.05 * ease((u - 0.72) / 0.28), 0), s=np.array([1, 1, 1]) * out(u / 0.25))); ph(risse(10, 8, 0.96, GOLD, 1, 0.022, 12, dunkel=True, y=0.012), 'core', lambda u: dict(t=(0, -0.05 * ease((u - 0.80) / 0.2), 0), s=np.array([1, 1, 1]) * out(u / 0.25)))
    ph(boden(0.98, GOLD, 40, 6, 0.38), 'glow', lambda u: dict(s=E3 * pop(u, 0, 0.16, 0.35, 0.95))); g = rnd(9)
    for i, (n, R, h0) in enumerate(((7, 0.48, 0.30), (13, 0.86, 0.42))):
        for k in range(n): an = TAU * (k + g.uniform(-0.25, 0.25)) / n; h = h0 * g.uniform(0.75, 1.25); s0 = 0.03 + 0.20 * R + g.uniform(0, 0.03); r0 = R + g.uniform(-0.05, 0.05); ph(zacke(h, h * 0.24, i * 20 + k, 8, 7, GOLD).r(0, g.uniform(0, 360), 0).r(np.degrees(np.sin(an)) * 0.42, 0, -np.degrees(np.cos(an)) * 0.42), 'core', lambda u, an=an, r0=r0, h=h, s0=s0: dict(t=(np.cos(an) * r0, -0.03 - h * 1.25 * (1 - feder((u - s0) / 0.30, 1.0, 5)) - h * 1.3 * ein((u - 0.76) / 0.24), np.sin(an) * r0)))
    brocken(ph, 9, 0.85, 10, 0.045, 0.75, 1.5, 0.04, 0.85, 1, von=0.35, boden=0.0); funkenflug(ph, 1, 14, 1.0, 4, GOLD, 0.11, g=0.4, t1=0.5)
    ph = f.phase('impact', 0.7); staubring(ph, 9, 1.08, 21, 0.25, 0.34, 0.42, 0.0, 1.0, y=0.08); staubring(ph, 3, 0.35, 23, 0.26, 0.70, 0.36, 0.05, 1.0, y=0.12); brocken(ph, 6, 1.1, 24, 0.07, 1.1, 2.2, 0, 1.0, 1); funkenflug(ph, 1, 10, 1.2, 25, SAND, 0.14, g=0.6); return f


@fx
def kaeferbiss():
    f = FX('kaeferbiss', 'Käferbiss', 'Biss eines Schwarmskarabäus: zwei gezähnte Zangen schnappen zu, türkise Funken (impact, klein).'); ph = f.phase('impact', 0.35)
    for sx in (-1, 1):
        q = np.radians(np.linspace(0, 118, 9)); P = np.stack([sx * 0.13 * np.sin(q), 0 * q, 0.02 - 0.16 * (1 - np.cos(q))], 1); m = rohr(P, 0.026 * (1 - np.linspace(0, 1, 9)) ** 0.6 + 0.002, 6, [(0, '#0f4e66'), (0.4, '#1f9aa8'), (0.8, '#7af0dc'), (1, '#f4fffb')], t=np.linspace(0, 1, 9))
        for i in (3, 5): m = m + zahn(0.045, 0.011, 0, 5, 4, tuple(GEIST[::-1])).r(0, 0, sx * -90 + 180).t(*P[i])
        ph(m, 'core', lambda u, sx=sx: dict(r=(0, sx * (-46 + 58 * ein(u / 0.32)) * (1 if u < 0.32 else 1 + 0.1 * np.sin(60 * u)), 0), s=E3 * pop(u, 0, 0.12, 0.5, 0.95)))
    ph(puff(0.18, GEIST, 0.5, 2, 14, 4), 'glow', lambda u: dict(t=(0, 0, -0.12), s=E3 * (0.2 + out((u - 0.25) / 0.2)) * (u > 0.22) * (1 - ease((u - 0.34) / 0.45)))); ph(welle(0.28, 0.07, GEIST, 0.8, 40, 4, 0), 'glow', lambda u: dict(t=(0, 0, -0.1), s=E3 * out((u - 0.25) / 0.4) * (1 - ease((u - 0.45) / 0.45)))); funkenflug(ph, 2, 8, 0.34, 6, GEIST, 0.16, g=0.4, t0=0.25, t1=1.0); return f
