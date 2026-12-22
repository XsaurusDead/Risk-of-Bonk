"""Angriffseffekte von Kheret, dem Skarabäuskönig: Scherenhieb, Eingraben, Giftsalve, Sandwirbel, Skarabäenschwarm, Sandregen, Totenruf."""
from fx_kern import *
from fx_gegner import lache, LEINEN, BRONZE

LAPIS = [(0, '#0a1838'), (0.45, '#1e4f9a'), (0.8, '#58c8ff'), (1, '#f4ffe8')]
KAEFER = [((0, '#0b2436'), (0.45, '#17607a'), (0.8, '#46d6c8'), (1, '#f2ffe0')), ((0, '#1a1040'), (0.45, '#3a3f9a'), (0.8, '#58c8ff'), (1, '#f4ffe8')), ((0, '#2a1a04'), (0.45, '#8a5a10'), (0.8, '#ffc648'), (1, '#fffbe2'))]


def schere(sx, st=GOLD, n=22):
    """Große Zangenhälfte (liegt in XZ, Gelenk im Ursprung, Spitze nach +Z und zur Mitte): gewölbter Querschnitt, Grat, sechs Zähne innen."""
    q = np.linspace(0, 1, n); a = np.radians(118 * q - 18); P = np.stack([sx * 0.62 * np.cos(a) * (1 - 0.12 * q), 0 * q, 0.62 + 0.72 * np.sin(a) - 0.40], 1); P -= P[0]; w = 0.135 * (1 - q) ** 0.7 + 0.004; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); s = np.stack([d[:, 2], 0 * q, -d[:, 0]], 1) * sx; pr = np.array([(-1, 0), (-0.55, 0.42), (0.0, 0.62), (0.45, 0.40), (1.0, 0.0), (0.45, -0.40), (-0.55, -0.42)]); I, J = np.meshgrid(np.arange(n), np.arange(7), indexing='ij'); V = P[I] + s[I] * (w[I] * pr[J, 0])[..., None] + np.array([0, 1, 0]) * (w[I] * pr[J, 1])[..., None]
    t = np.array([0.10, 0.45, 0.05, 0.40, 0.0, 0.85, 0.85])[J] + 0.18 * (np.sin(q[I] * 46) > 0.4) * (J == 1) + 0.10 * (1 - q[I]); m = Netz(V, gridF(n, 7, True), ramp(np.clip(t, 0, 1), st))
    for i in range(6): k = int(n * (0.30 + 0.105 * i)); e = P[k] - s[k] * w[k] * 0.8; m = m + zahn(0.13 - 0.012 * i, 0.036, 0.0, 6, 5, ((0, '#c07a1c'), (0.4, '#ffd76a'), (1, '#ffffff'))).q(s[k] + 0.35 * d[k] * 0 + [0, 1e-3, 0]).t(*e)   # Zähne (entlang -Y gebaut) zeigen nach innen
    return m


@fx
def scherenhieb():
    f = FX('scherenhieb', 'Scherenhieb', 'Scherenhieb des Skarabäuskönigs (Angriff 0): zwei goldene, gezähnte Zangen schnappen über dem Boden zu, Klingenspuren, Funken und Sandspritzer beim Schluss (area, Radius 1, vorn = +Z wie yaw des Bosses), dazu der Treffer (impact).'); ph = f.phase('area', 0.7); zu = 0.42
    w = lambda u: -52 * (1 - ein(u / zu)) + 5 * np.exp(-14 * max(0, u - zu)) * np.sin(70 * max(0, u - zu))
    for sx in (-1, 1):
        ph(schere(sx, BRONZE), 'core', lambda u, sx=sx: dict(t=(sx * 0.62, 0.34 + 0.02 * np.sin(8 * u), -0.72 + 0.10 * ease(u / zu)), r=(0, -sx * w(u), 0), s=E3 * 1.12 * pop(u, 0, 0.14, 0.70, 0.98)))
        for k in range(3): ph(bogen(0.92 - 0.18 * k, 1.16 - 0.20 * k, 0, 78, GOLD, 0.85 - 0.15 * k, 30, 5, k + 3, 0.8, 1.0).s(-sx, 1, -1), 'glow', lambda u, sx=sx, k=k: dict(t=(0, 0.34 + 0.05 * (k - 1), -0.62), r=(0, sx * (96 - 96 * ein((u - 0.02 * k) / zu)), 0), s=E3 * pop(u, 0.06, 0.2, zu + 0.03 * k, zu + 0.30)))
    ph(total([zunge(0.95, 0.06, GOLD, 1.0, j, 9, 5, 2, 0.03).r(0, 0, 45 * j) for j in range(8)]), 'glow', lambda u: dict(t=(0, 0.36, 0.30), r=(20, 0, 60 * u), s=E3 * out((u - zu) / 0.12) * (1 - ease((u - zu - 0.1) / 0.26)) * (u > zu))); ph(puff(0.42, GOLD, 0.8, 3, 16, 5), 'glow', lambda u: dict(t=(0, 0.36, 0.30), s=E3 * out((u - zu) / 0.12) * (1 - ease((u - zu - 0.08) / 0.3)) * (u > zu)))
    ph(sandwelle(0.55, 0.16, 0.16, 40, 5), 'core', woge(0.3, 1.1, 0.4, zu, zu + 0.12, zu + 0.18, 0.99, 0.16, t0=zu, z=0.28)); staubring(ph, 6, 0.75, 8, 0.24, 0.24, 0.45, zu, 1.0, y=0.08); g = rnd(6)
    for k in range(2): ph(funkenkranz(14, k + 5, 0.20, 0.018, GOLD, 0.8), 'glow', lambda u, k=k: (lambda v: dict(t=(0, 0.36 - 0.3 * v * v, 0.30), r=(0, 40 * k, 0), s=E3 * (0.05 + (0.95 - 0.25 * k) * out(v)) * (v > 0) * (1 - ein((v - 0.35) / 0.65))))((u - zu) / 0.55))
    for k in range(6): an = k * 1.047; ph(klotz(0.05, 1, k + 7, 9), 'core', wurf((0, 0.05, 0.3), (0.7 * np.cos(an), g.uniform(0.7, 1.2), 0.7 * np.sin(an)), 1.8, zu, 1.0, g.uniform(-700, 700, 3), boden=0.02))
    ph = f.phase('impact', 0.55); ph(puff(0.80, GOLD, 0.8, 5, 20, 6), 'glow', lambda u: dict(s=E3 * (0.2 + out(u / 0.18)) * (1 - ease((u - 0.14) / 0.42)), r=(0, 50 * u, 30 * u)))
    for k in range(2): ph(bogen(0.55, 0.95, -100, 100, GOLD, 0.95, 32, 6, k + 9, 0.7).r(0, 0, 38 - 76 * k), 'glow', lambda u, k=k: dict(r=(0, (60 - 120 * out(u / 0.4)) * (1 - 2 * k), 0), t=(0, 0, 0.25), s=E3 * (0.7 + 0.4 * out(u / 0.3)) * pop(u, 0, 0.12, 0.3, 0.8)))
    ph(total([zunge(1.25, 0.05, GOLD, 1.0, j + 9, 9, 3, 2, 0.02).r(0, 0, 60 * j + 15) for j in range(6)]), 'glow', lambda u: dict(r=(0, 30, 50 * u), s=E3 * (0.3 + 0.8 * out(u / 0.18)) * pop(u, 0, 0.08, 0.2, 0.65))); ph(welle(0.95, 0.20, GOLD, 0.9, 56, 6, 0), 'glow', lambda u: dict(r=(0, 0, 0), s=E3 * (0.1 + out(u / 0.5)) * (1 - ease((u - 0.3) / 0.45)))); funkenflug(ph, 3, 12, 1.25, 22, GOLD, 0.20, g=0.55, t1=0.95); brocken(ph, 6, 1.0, 23, 0.05, 1.0, 1.7, 0, 1, 1, boden=None, von=0.05); return f


def strudel(arme=5, n=40, r=1.0, windung=1.15):
    """Sandstrudel am Boden: aufgeworfene Spiralrippen, zur Mitte hin in einen dunklen Trichter fallend (deckend)."""
    R = 13; q = np.linspace(0, 1, R); ph = np.linspace(0, TAU, n * 2, endpoint=False); Q, P = np.meshgrid(q, ph, indexing='ij'); ph2 = arme * (P + windung * TAU * (1 - Q) ** 1.4 * 0.55); rip = 0.5 + 0.5 * np.sin(ph2); rip = 0.72 * rip ** 1.5 + 0.28 * (0.5 + 0.5 * np.sin(3 * ph2 + 1.0)); rand = np.clip((1 - Q) / 0.16, 0, 1); h = (0.012 + 0.055 * rip * np.clip(Q * 3, 0, 1) * rand + 0.05 * np.exp(-((Q - 0.86) / 0.09) ** 2) * (0.6 + 0.4 * rip)) * (Q < 0.999); t = np.clip(0.95 - 0.72 * Q ** 0.6 + 0.62 * (0.55 - rip) * np.clip(Q * 3, 0, 1), 0, 1); C = ramp(t, SAND); rk = np.clip((Q - 0.80) / 0.20, 0, 1)[..., None] ** 1.3; C = C * (1 - rk) + hexc('#b08a58') * rk; dk = np.clip(1 - Q / 0.26, 0, 1)[..., None] ** 1.3; C = C * (1 - dk) + hexc('#2a160a') * dk; rad = r * Q; return Netz(np.stack([rad * np.cos(P), h, rad * np.sin(P)], -1), gridF(R, n * 2, True)[:, ::-1], C)


@fx
def eingraben():
    f = FX('eingraben', 'Eingraben', 'Eingraben und Hervorbrechen (Angriff 1): ein Sandstrudel mit Spiralrippen zieht sich zum Trichter zusammen, Sandfäden und Steine werden hineingezogen (area, Radius 1); beim Auftauchen sprengt eine Sandfontäne den Boden auf (impact).'); ph = f.phase('area', 1.4)
    ph(strudel(), 'core', lambda u: dict(r=(0, 620 * u ** 1.15, 0), t=(0, -0.012 - 0.03 * ein((u - 0.8) / 0.2), 0), s=np.array([1, 1.2, 1]) * (0.15 + 0.85 * out(u / 0.25)) * (1 - ein((u - 0.76) / 0.24))))
    for k in range(5): ph(band(0.95, 0.30, 0.16, 1.02, 0.075, SAND, 0.75, k * 1.257, 34, 5, 0.03, 0.3), 'staub', lambda u, k=k: dict(r=(0, 700 * u ** 1.1 + 30 * k, 0), s=np.array([1, 0.6 + 0.6 * np.sin(np.pi * u), 1]) * pop(u, 0.02 * k, 0.2 + 0.02 * k, 0.70, 0.98)))
    for k in range(3): ph(band(0.8, 0.12, 0.12, 0.92, 0.03, GOLD, 0.9, k * 2.09 + 0.5, 30, 4, 0.06), 'glow', lambda u, k=k: dict(r=(0, 860 * u, 0), s=E3 * pop(u, 0.05, 0.3, 0.65, 0.95)))
    g = rnd(3)
    for k in range(9): a0 = k * 2.4; s0 = 0.07 * k; ph(klotz(g.uniform(0.03, 0.06), 1, k + 60, 9), 'core', lambda u, a0=a0, s0=s0: (lambda v: dict(t=(np.cos(a0 + 7 * v ** 1.5) * (1 - ease(v)) * 0.95, 0.06 + 0.16 * np.sin(np.pi * v), np.sin(a0 + 7 * v ** 1.5) * (1 - ease(v)) * 0.95), r=(500 * v, 300 * v, 0), s=E3 * pop(v, 0, 0.15, 0.8, 1.0)))(np.clip((u - s0) / 0.36, 0, 1)))
    staubring(ph, 6, 0.95, 4, 0.22, 0.25, 0.38, 0.0, 0.9, start=0.85); ph(boden(0.45, GOLD, 24, 5, 0.6, 0.05), 'glow', lambda u: dict(s=E3 * pop(u, 0.1, 0.4, 0.7, 0.95) * (1 + 0.08 * np.sin(40 * u))))
    ph = f.phase('impact', 1.0)
    for k in range(9): an = k * 0.698; q = 0.15 if k < 3 else 0.42; L = 2.3 if k < 3 else 1.35 + 0.35 * (k % 3); ph(zunge(L, 0.30 if k < 3 else 0.22, SAND, 0.85, k + 3, 13, 5, 2, 0.08).r(4 + 14 * (k >= 3), 90 - np.degrees(an), 0).t(np.cos(an) * q, 0, np.sin(an) * q), 'staub', lambda u, k=k: dict(s=np.array([0.6 + 0.6 * out(u / 0.5), pop(u, 0.012 * k, 0.18 + 0.01 * k, 0.26, 0.88), 0.6 + 0.6 * out(u / 0.5)]), r=(0, 40 * u, 0)))
    ph(sandwelle(0.92, 0.46, 0.30, 60, 11), 'core', woge(0.18, 1.23, 0.5, 0, 0.12, 0.24, 0.80, 0.46)); ph(puff(0.95, GOLD, 0.65, 8, 20, 6), 'glow', lambda u: dict(t=(0, 0.35, 0), s=E3 * (0.2 + out(u / 0.12)) * (1 - ease((u - 0.1) / 0.28))))
    ph(risse(9, 14, 1.15, GOLD, 1.0, 0.07, 11), 'glow', lambda u: dict(s=E3 * out(u / 0.12) * (1 - ein((u - 0.45) / 0.45)))); brocken(ph, 13, 1.35, 15, 0.14, 2.9, 3.9, 0.0, 1.0, 2, von=0.3); staubring(ph, 8, 1.25, 17, 0.42, 0.75, 0.5, 0.03, 1.0, y=0.12); funkenflug(ph, 3, 13, 2.0, 18, GOLD, 0.13, up=2.2, g=0.6, t1=0.8); return f


@fx
def giftsalve():
    f = FX('giftsalve', 'Giftsalve', 'Giftsalve (Angriff 2): Gift strudelt zwischen den Zangen zu einer brodelnden Kugel (cast), schwere Giftkugeln mit Doppelspirale und Schweif (flight), Spritzkrone, Lache und Giftschwaden (impact).'); ph = f.phase('cast', 0.7)
    ph(blase(0.30, GIFT, 3, 11, wab=0.12, kerne=8), 'core', lambda u: dict(s=E3 * (0.12 + 0.95 * ease(u / 0.8)) * (1 + 0.05 * np.sin(45 * u)) * (1 - ease((u - 0.93) / 0.07)), r=(160 * u, 260 * u, 0))); ph(schein(0.68, GIFT, 0.6, 12, 6), 'glow', lambda u: dict(s=E3 * (0.2 + 0.9 * ease(u / 0.85)) * (1 - ease((u - 0.92) / 0.08)), r=(0, 0, 220 * u)))
    for k in range(4): ph(band(1.0, 0.0, 0.92, 0.22, 0.05, GIFT, 0.95, k * 1.571, 32, 5).r(90, 0, 0), 'glow', lambda u, k=k: dict(r=(12 * np.sin(5 * u + k), 0, 520 * u), s=E3 * pop(u, 0.03 * k, 0.25, 0.75, 0.98) * (1.15 - 0.45 * u)))
    g = rnd(5)
    for k in range(9): d = g.normal(size=3); d /= np.linalg.norm(d); s0 = 0.065 * k; ph(tropfen(g.uniform(0.035, 0.06), GIFT, 1, 1.9).q(d), 'core', lambda u, d=d, s0=s0: (lambda v: dict(t=d * 0.95 * (1 - ease(v)), s=E3 * pop(v, 0, 0.2, 0.7, 1.0)))(np.clip((u - s0) / 0.38, 0, 1)))
    ph = f.phase('flight', 0.5, True); ph(blase(0.21, GIFT, 3, 17, (1, 1, 1.15), 0.12, 8), 'core', lambda u: dict(s=(1 + 0.09 * np.sin(TAU * 2 * u), 1 - 0.09 * np.sin(TAU * 2 * u), 1 + 0.06 * np.cos(TAU * 2 * u)), r=(0, 0, 360 * u))); ph(schein(0.46, GIFT, 0.42, 19), 'glow', lambda u: dict(r=(0, 0, -360 * u)))
    for k in range(2): ph(band(1.6, 1.15, 0.24, 0.05, 0.05, GIFT, 0.9, k * np.pi, 34, 5).r(90, 0, 0), 'glow', lambda u, k=k: dict(r=(0, 0, 720 * u), t=(0, 0, -0.06)))
    for k in range(4): ph(zunge(1.15 - 0.15 * (k % 2), 0.15, GIFT, 0.5, k + 21, 11, 5, 2, 0.10).r(90, 0, 0).t(0.09 * np.cos(k * 1.57), 0.09 * np.sin(k * 1.57), 0), 'glow', lambda u, k=k: dict(s=(1, 1, 1 + 0.16 * np.sin(TAU * (2 * u + k / 4)))))
    for k in range(7): o = (k * 0.618) % 1; ph(tropfen(0.055 - 0.004 * k, GIFT, 1, 2.0).r(90, 0, 0), 'core', lambda u, o=o, k=k: (lambda v: dict(t=(np.cos(k * 2.4) * (0.10 + 0.07 * v), np.sin(k * 2.4) * (0.10 + 0.07 * v) - 0.12 * v * v, 0.12 + 0.95 * v), s=E3 * ease(v / 0.12) * (1 - v) ** 0.8))(lauf(u, o)))
    ph = f.phase('impact', 1.0); ph(krone(0.36, 0.62, GIFT, 60, 8, 11, 25, 0.95), 'core', woge(0.3, 1.25, 0.24, 0, 0.12, 0.17, 0.52, 0.50, y=-0.02)); ph(lache(0.95, 16, GIFT, 50), 'core', lambda u: dict(s=np.array([1, 0.3 + 0.7 * out(u / 0.2), 1]) * (0.12 + 0.88 * feder(u / 0.5, 1.2, 4)) * (1 - ein((u - 0.62) / 0.38))))
    ph(boden(1.1, GIFT, 30, 5, 0.42, 0.05), 'glow', lambda u: dict(s=E3 * (0.2 + 0.85 * out(u / 0.2)) * (1 - ease((u - 0.6) / 0.4)))); ph(puff(0.62, GIFT, 0.6, 27, 18, 5), 'glow', lambda u: dict(t=(0, 0.15, 0), s=E3 * (0.2 + out(u / 0.15)) * (1 - ease((u - 0.12) / 0.33)))); ph(welle(1.0, 0.2, GIFT, 0.8, 56, 5, 0), 'glow', lambda u: dict(s=E3 * (0.1 + out(u / 0.35)) * (1 - ease((u - 0.25) / 0.3)))); g = rnd(9)
    for k in range(7): an = k * 2.4; R = 0.66 * np.sqrt((k + 0.5) / 7); s0 = 0.2 + 0.07 * k; ph(blase(g.uniform(0.05, 0.11), GIFT, 1, k, (1, 0.8, 1), 0.03, 1), 'core', lambda u, an=an, R=R, s0=s0: dict(t=(np.cos(an) * R, 0.02 + 0.03 * ease((u - s0) / 0.2), np.sin(an) * R), s=E3 * pop(u, s0, s0 + 0.17, s0 + 0.17, s0 + 0.21) * 1.15))
    for k in range(9): an = k * 0.698 + g.uniform(-0.3, 0.3); v = g.uniform(0.6, 1.25); ph(tropfen(g.uniform(0.035, 0.07), GIFT, 1, 1.9).r(180, 0, 0), 'core', wurf((0, 0.05, 0), (np.cos(an) * v, g.uniform(1.0, 1.9), np.sin(an) * v), 2.8, 0.0, 0.7, richt=True, streck=0.6, boden=0.0))
    for k in range(4): ph(wolke(0.30, [(0, '#d8f08a'), (0.6, '#8ab84a'), (1, '#4a7a2a')], 0.30, k + 60), 'dunst', lambda u, k=k: dict(t=(0.45 * np.cos(k * 1.57 + u), 0.14 + 0.6 * u, 0.45 * np.sin(k * 1.57 + u)), r=(0, 60 * u, 70 * u), s=E3 * (0.4 + 0.9 * u) * pop(u, 0.06, 0.3, 0.45, 1.0)))
    return f


@fx
def sandwirbel():
    f = FX('sandwirbel', 'Sandwirbel', 'Sandwirbel (Angriff 3): kreisender Sandsturm (area, Schleife, Radius 1, Höhe 2,5): gestreifte Sandbänder in drei Schichten, goldene Windfäden, mitgerissene Steine, Körner und Scherben, Sandkranz am Boden.'); ph = f.phase('area', 1.6, True)
    for k in range(5): ph(band(1.15, 2.15, 0.80, 1.0, 0.24, SAND, 0.52, k * 1.257, 46, 6, 0.08, 0.45, 4, 3), 'staub', lambda u, k=k: dict(r=(0, -360 * u, 0), s=(1 + 0.03 * np.sin(TAU * u + k), 1, 1 + 0.03 * np.sin(TAU * u + k))))
    for k in range(3): ph(band(1.3, 2.35, 0.52, 0.80, 0.20, STAUB, 0.36, k * 2.09 + 0.4, 40, 5, 0.05, 0.5, 4, 3), 'staub', lambda u, k=k: dict(r=(0, -720 * u, 0)))
    for k in range(4): ph(band(0.75, 1.5 + 0.2 * k, 0.94, 0.90, 0.022, GOLD, 0.85, k * 1.571, 36, 4, 0.12 + 0.18 * k, 0, 6, 4), 'glow', lambda u, k=k: dict(r=(0, -720 * u, 0)))
    ph(sandwelle(0.94, 0.15, 0.13, 60, 9), 'core', lambda u: dict(r=(0, -360 * u, 0), s=(1, 1 + 0.12 * np.sin(TAU * 2 * u), 1))); ph(boden(1.0, SAND, 40, 5, 0.30, 0.02), 'staub', lambda u: dict(r=(0, -360 * u, 0))); g = rnd(4)
    for k in range(12):   # Steine steigen auf der Spirale
        o = (k * 0.618) % 1; a0 = k * 2.4; m = klotz(g.uniform(0.025, 0.055), 1, k + 80, 9); dr = 360 * np.round(g.uniform(1, 3, 3)) * g.choice([-1, 1], 3); ph(m, 'core', lambda u, o=o, a0=a0, dr=dr: (lambda v: dict(t=(np.cos(a0 + TAU * 2 * v) * (0.92 - 0.25 * np.sin(np.pi * v)), 0.05 + 2.2 * v, np.sin(a0 + TAU * 2 * v) * (0.92 - 0.25 * np.sin(np.pi * v))), r=dr * v, s=E3 * np.clip(min(v * 8, (1 - v) * 6), 0, 1)))(lauf(u, o)))
    for k in range(5):   # Schwärme aus Körnern, je ein Gelenk
        K = total([klotz(g.uniform(0.008, 0.016), 0, j, 8).t(np.cos(b) * R, g.uniform(-0.25, 0.25), np.sin(b) * R) for j, (b, R) in enumerate(zip(g.uniform(0, TAU, 12), g.uniform(0.6, 1.02, 12)))]); o = k / 5; ph(K, 'core', lambda u, o=o, k=k: (lambda v: dict(t=(0, 0.2 + 1.9 * v, 0), r=(0, -360 * (2 * v) + 70 * k, 0), s=E3 * np.clip(min(v * 8, (1 - v) * 8), 0, 1)))(lauf(u, o)))
    for k in range(5): an = k * 1.257; ph(wolke(0.26, STAUB, 0.42, k + 90, lagen=2), 'dunst', lambda u, an=an, k=k: dict(t=(np.cos(an - TAU * u) * 0.92, 0.14, np.sin(an - TAU * u) * 0.92), r=(0, 360 * u - np.degrees(an), 0), s=E3 * (1 + 0.12 * np.sin(TAU * 2 * u + k))))
    return f


@fx
def kaeferschwarm():
    f = FX('kaeferschwarm', 'Skarabäenschwarm', 'Skarabäenschwarm (Angriff 4): eine Wolke schwirrender Käfer mit Fühlern, Beinen und Flügeln fliegt nach -Z (flight), landet und kreist krabbelnd über dem Ziel (area, Radius 1).'); ph = f.phase('flight', 0.8, True); g = rnd(3)
    for k in range(13):
        m, w = kaefer(0.115 * g.uniform(0.8, 1.25), 1, KAEFER[k % 3]); o = g.uniform(); p = g.uniform(-1, 1, 3) * [0.48, 0.40, 0.72]; n1, n2 = g.choice([1, 2], 2); fl = lambda u, o=o, p=p, n1=n1, n2=n2: dict(t=(p[0] + 0.13 * np.sin(TAU * (n1 * u + o)), p[1] + 0.10 * np.cos(TAU * (n2 * u + o)), p[2] + 0.08 * np.sin(TAU * (u + 2 * o))), r=(10 + 10 * np.sin(TAU * (n2 * u + o)), 16 * np.cos(TAU * (n1 * u + o)), -24 * np.cos(TAU * (n1 * u + o))))
        ph(m, 'core', fl); ph(w, 'glow', lambda u, fl=fl, k=k: dict(fl(u), s=(1, 0.75 + 0.45 * np.sin(TAU * 8 * u + k), 1)))
    for k in range(4): ph(zunge(1.7, 0.20, GEIST if k % 2 else LAPIS[::-1], 0.32, k + 5, 11, 5, 2, 0.12).r(90, 0, 0).t(0.25 * np.cos(k * 1.57), 0.25 * np.sin(k * 1.57), -0.3), 'glow', lambda u, k=k: dict(r=(0, 0, 12 * np.sin(TAU * (u + k / 4))), s=(1, 1, 1 + 0.12 * np.sin(TAU * (2 * u + k / 4)))))
    for k in range(3): ph(wolke(0.40, [(0, '#7a8a8c'), (1, '#2c4450')], 0.15, k + 8), 'dunst', lambda u, k=k: dict(t=(0.12 * np.cos(k * 2), 0.1 * np.sin(k * 2), 0.35 * (k - 1)), r=(0, 0, 360 * u * (1 - 2 * (k % 2)))))
    ph = f.phase('area', 1.6, True)
    for k in range(15):
        flug = k % 3 == 0; m, w = kaefer(0.105 * g.uniform(0.8, 1.25), 1, KAEFER[k % 3 if k % 4 else 2], fluegel=flug); o = k * 0.618 % 1; R = 0.25 + 0.68 * np.sqrt((k + 0.5) / 15); ri = 1 if k % 2 else -1; n = 2 if R < 0.55 else 1; h = 0.055 if not flug else 0.35 + 0.1 * (k % 4)
        fl = lambda u, o=o, R=R, ri=ri, n=n, h=h, flug=flug, k=k: (lambda a: dict(t=(np.cos(a) * R * (1 + 0.08 * np.sin(TAU * 3 * u + k)), h + (0.012 * abs(np.sin(TAU * 8 * u + k)) if not flug else 0.10 * np.sin(TAU * 2 * u + k)), np.sin(a) * R * (1 + 0.08 * np.sin(TAU * 3 * u + k))), r=(0, -np.degrees(a) + (180 if ri > 0 else 0) + 9 * np.sin(TAU * 6 * u + k), 0)))(TAU * (ri * n * u + o))
        ph(m, 'core', fl)
        if flug: ph(w, 'glow', lambda u, fl=fl, k=k: dict(fl(u), s=(1, 0.75 + 0.45 * np.sin(TAU * 14 * u + k), 1)))
    ph(boden(1.0, [(0, '#5aa8b8'), (0.6, '#1f5a74'), (1, '#0c2438')], 40, 6, 0.45, 0.015), 'staub', lambda u: dict(r=(0, 360 * u, 0))); ph(welle(1.0, 0.10, GEIST, 0.7, 56, 5, 0.02), 'glow', lambda u: dict(r=(0, -360 * u, 0), s=E3 * (1 + 0.02 * np.sin(TAU * 2 * u))))
    for k in range(3): ph(band(0.6, 0.35, 0.95, 0.45, 0.03, GEIST, 0.7, k * 2.09, 26, 4, 0.05), 'glow', lambda u, k=k: dict(r=(0, -360 * u, 0)))
    return f


@fx
def sandregen():
    f = FX('sandregen', 'Sandregen', 'Phase 2 (66 %): Sand und Brocken fallen von der Höhlendecke. Warnkreis mit Zeichen, rieselndem Sand und sich schließendem Ring (area, Radius 1), brechender Sandsteinblock mit Sandfahne (flight, nach -Z, im Spiel nach unten), Aufprall mit Sandwelle und Trümmern (impact).'); ph = f.phase('area', 1.2, True)
    ph(boden(1.0, SAND, 44, 5, 0.30, 0.015, power=0.6), 'staub'); ph(welle(1.0, 0.065, GOLD, 1.0, 64, 5, 0.03, hoch=0.02), 'glow'); ph(welle(1.0, 0.12, GOLD, 0.9, 56, 5, 0.035, hoch=0.02), 'glow', lambda u: dict(s=np.array([1, 1, 1]) * (1 - 0.94 * ease(u)))); ph(zeichenring(['falke', 'auge', 'kobra', 'skarab', 'falke', 'auge', 'kobra', 'skarab'], 0.78, 0.22, GOLD, 0.03, 0.03, True, 0.8, 20), 'glow', lambda u: dict(r=(0, 45 * u, 0)))
    ph(total([zunge(0.26, 0.05, GOLD, 0.95, k, 7, 3, 1, 0).r(90, 0, 0).t(0, 0.04, -0.62).r(0, 45 * k + 22, 0) for k in range(8)]), 'glow', lambda u: dict(r=(0, -45 * u, 0), s=E3 * (1 + 0.06 * np.sin(TAU * 2 * u)))); g = rnd(6)
    for k in range(9): R, an, o = 0.85 * np.sqrt((k + 0.5) / 9), k * 2.4, (k * 0.618) % 1; ph(zunge(0.75, 0.020, SAND, 0.95, k, 7, 3, 2, 0.02) + total([klotz(0.014, 0, k + j, 8).t(0.03 * np.cos(j * 2.4), 0.12 * j, 0.03 * np.sin(j * 2.4)) for j in range(4)]), 'staub', lambda u, R=R, an=an, o=o: (lambda v: dict(t=(np.cos(an) * R, 1.7 * (1 - v ** 1.6), np.sin(an) * R), s=np.array([1, min(1, (1 - v) * 3), 1]) * np.clip(min(v * 7, (1 - v) * 12), 0, 1)))(lauf(u, o)))
    ph = f.phase('flight', 0.5, True); ph(klotz(0.40, 3, 9, 14, 11, GOLD), 'core', lambda u: dict(r=(360 * u, 0, 0)))
    for k in range(6): o = k / 6; ph(klotz(0.065 + 0.012 * (k % 3), 1, k + 33, 9), 'core', lambda u, o=o, k=k: (lambda v: dict(t=(np.cos(k * 2.4) * (0.32 + 0.10 * v), np.sin(k * 2.4) * (0.32 + 0.10 * v), 1.7 * v), r=(720 * v, 360 * v, 0), s=E3 * np.clip(min(v * 8, (1 - v) * 3), 0, 1)))(lauf(u, o)))
    for k in range(6): ph(zunge(2.7 - 0.35 * (k % 3), 0.34, SAND, 0.62, k + 7, 13, 5, 2, 0.07).r(90, 0, 0).t(0.22 * np.cos(k * 1.047), 0.22 * np.sin(k * 1.047), -0.1), 'staub', lambda u, k=k: dict(r=(0, 0, 10 * np.sin(TAU * (u + k / 6))), s=(1, 1, 1 + 0.10 * np.sin(TAU * (2 * u + k / 6)))))
    for k in range(3): ph(band(1.2, 1.7, 0.42, 0.20, 0.05, GOLD, 0.8, k * 2.09, 30, 4).r(90, 0, 0), 'glow', lambda u, k=k: dict(r=(0, 0, 360 * u), t=(0, 0, -0.25)))
    ph = f.phase('impact', 0.8); ph(sandwelle(0.92, 0.42, 0.28, 56, 31), 'core', woge(0.15, 1.13, 0.5, 0, 0.12, 0.24, 0.80, 0.42)); ph(welle(1.0, 0.24, GOLD, 0.9, 56, 6), 'glow', lambda u: dict(s=E3 * (0.1 + 0.95 * out(u / 0.35)) * (1 - ease((u - 0.28) / 0.28)))); ph(puff(0.8, GOLD, 0.6, 33, 18, 5), 'glow', lambda u: dict(t=(0, 0.15, 0), s=E3 * (0.2 + out(u / 0.12)) * (1 - ease((u - 0.1) / 0.28)))); ph(risse(9, 34, 1.0, GOLD, 1.0, 0.055, 11), 'glow', lambda u: dict(s=E3 * out(u / 0.12) * (1 - ein((u - 0.5) / 0.45))))
    for k in range(5): an = k * 1.257; ph(zunge(1.25, 0.20, SAND, 0.8, k + 35, 11, 5, 2, 0.1).r(18 + 14 * (k % 2), 90 - np.degrees(an), 0).t(np.cos(an) * 0.2, 0, np.sin(an) * 0.2), 'staub', lambda u, k=k: dict(s=np.array([1, pop(u, 0.01 * k, 0.16, 0.24, 0.82), 1]) * [0.7 + 0.5 * u, 1, 0.7 + 0.5 * u]))
    brocken(ph, 11, 1.2, 36, 0.13, 1.7, 2.7, 0, 1.0, 2, von=0.2); staubring(ph, 8, 1.1, 37, 0.36, 0.5, 0.5, 0.02, 1.0); funkenflug(ph, 2, 10, 1.3, 38, SAND, 0.15, g=0.7); return f


def mumienhand(sx=1):
    """Bandagierte Hand mit Unterarm (Fuß bei y = 0, Höhe etwa 0,62): Netz Arm samt Handfläche und Daumen, Netz Finger mit Angelpunkt an den Knöcheln."""
    def gewickelt(P, R, n, seed, ganz=1.0):
        m = len(P); q = np.linspace(0, 1, m); w = rohr(P, np.asarray(R) * (1 + 0.07 * np.sin(q * 40 * ganz + seed)), n, LEINEN, t=np.clip(0.30 + 0.32 * np.sin(q * 40 * ganz + seed), 0, 1)); return w
    y = np.linspace(-0.10, 0.36, 15); arm = gewickelt(np.stack([0.02 * np.sin(y * 9), y, 0 * y], 1), np.interp(y, [-0.1, 0.1, 0.24, 0.30, 0.36], [0.062, 0.052, 0.045, 0.062, 0.058]), 8, 1); arm.V[:, 2] *= np.where(arm.V[:, 1] > 0.25, 0.62, 1); k = np.clip(1 - arm.V[:, 1] / 0.22, 0, 1)[:, None] ** 1.5 * 0.75; arm.C = arm.C * (1 - k) + ramp(np.clip(0.3 + 0 * k[:, 0], 0, 1), FLUCH) * k
    dau = gewickelt(np.array([(sx * 0.045, 0.26, 0), (sx * 0.10, 0.31, 0.015), (sx * 0.125, 0.37, 0.035), (sx * 0.12, 0.42, 0.055)]), [0.026, 0.024, 0.020, 0.008], 6, 2, 0.4); F = []
    for i in range(4): x = sx * (0.045 - 0.030 * i); L = (0.17, 0.20, 0.185, 0.15)[i]; q = np.linspace(0, 1, 7); an = 0.55 * q; P = np.stack([x * (1 + 0.55 * q), L * q * np.cos(an * 0.8), 0.02 + L * q * np.sin(an) * 0.9], 1); F.append(gewickelt(P, np.interp(q, [0, 0.45, 0.8, 1], [0.021, 0.019, 0.016, 0.004]), 6, i, 0.5))
    return arm + dau, total(F)


@fx
def totenruf():
    f = FX('totenruf', 'Totenruf', 'Phase 3 (33 %, „Kheret ruft die Toten!“): ein Kreis violetter Hieroglyphen bricht auf, bandagierte Mumienhände stoßen aus dem Boden und greifen, Geisterflammen und Seelenfäden steigen, ein Ankh schwebt empor (area, Radius 1, einmalig).'); ph = f.phase('area', 1.8); ZN = ['ankh', 'auge', 'viper', 'skarab', 'feder', 'kobra', 'was', 'falke', 'djed', 'stern']
    ph(welle(1.0, 0.10, FLUCH, 1.0, 64, 5), 'glow', lambda u: dict(s=E3 * (0.25 + 0.75 * out(u / 0.22)) * (1 - ease((u - 0.86) / 0.14)), r=(0, 60 * u, 0))); ph(welle(0.62, 0.05, GEIST, 0.95, 48, 4), 'glow', lambda u: dict(s=E3 * (0.2 + 0.8 * out(u / 0.26)) * (1 - ease((u - 0.84) / 0.14)), r=(0, -60 * u, 0)))
    ph(zeichenring(ZN, 0.81, 0.20, FLUCH, 0.03, 0.035, True, 1.0, 16), 'glow', lambda u: dict(r=(0, 80 * out(u), 0), s=E3 * ease((u - 0.04) / 0.2) * (1 - ease((u - 0.86) / 0.13)))); ph(boden(1.0, FLUCH, 40, 6, 0.55), 'glow', lambda u: dict(s=E3 * pop(u, 0, 0.2, 0.75, 1.0))); ph(risse(8, 6, 0.95, FLUCH, 1.0, 0.045, 11), 'glow', lambda u: dict(s=E3 * out((u - 0.05) / 0.2) * (1 - ease((u - 0.82) / 0.18))))
    g = rnd(8)
    for k in range(6):
        an = k * 1.047 + 0.3; R = 0.52 + 0.16 * (k % 2); s0 = 0.12 + 0.045 * k; hand, fing = mumienhand(1 if k % 2 else -1); gr = g.uniform(1.25, 1.55); p = lambda u, an=an, R=R, s0=s0, k=k: dict(t=(np.cos(an) * R, -0.95 * (1 - feder((u - s0) / 0.42, 0.9, 5)) - 0.98 * ein((u - 0.78) / 0.2), np.sin(an) * R), r=(13 * np.sin(9 * u + k), np.degrees(-an) - 90 + 20 * np.sin(5 * u + k), 9 * np.cos(8 * u + 2 * k)), s=E3 * gr if u > s0 * 0.8 else E3 * 0)
        ph(hand, 'core', p)
        def finger(u, p=p, k=k, gr=gr):
            d = p(u); q = quat_euler(*d['r']); kr = 34 + 34 * np.sin(13 * u + 1.3 * k); x, y, z, w = q; o = np.array([2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)]) * 0.345 * gr; return dict(t=np.array(d['t']) + o, q=qmul(q, quat_euler(kr, 0, 0)), s=d['s'])
        ph(fing, 'core', finger); ph(sandwelle(0.13, 0.09, 0.07, 18, k + 3), 'core', lambda u, an=an, R=R, s0=s0: dict(t=(np.cos(an) * R, -0.005, np.sin(an) * R), s=E3 * out((u - s0) / 0.12) * (1 - ease((u - 0.82) / 0.16)) * (u > s0)))
    for k in range(9): an = k * 0.698; ph(zunge(0.72 + 0.2 * (k % 3), 0.12, FLUCH if k % 3 else GEIST, 0.62, k + 50, 11, 5, 2, 0.18), 'glow', lambda u, an=an, k=k: dict(t=(np.cos(an) * 0.96, 0, np.sin(an) * 0.96), r=(0, 160 * u, 0), s=np.array([1, 1 + 0.2 * np.sin(30 * u + k), 1]) * pop(u, 0.06 + 0.012 * k, 0.28, 0.66, 0.97)))
    for k in range(4): ph(band(1.1, 2.1, 0.85, 0.28, 0.06, GEIST if k % 2 else FLUCH, 0.8, k * 1.571, 40, 5), 'glow', lambda u, k=k: dict(r=(0, 260 * u, 0), s=np.array([1, 1, 1]) * [1, ease((u - 0.15 - 0.03 * k) / 0.45), 1] * (1 - 0.0 * u) * (1 - ease((u - 0.72) / 0.26))))
    ank = zeichen('ankh', 0.62, FLUCH, 0.07, 1.0, 30); ph(ank.a(0.7) + ank.t(0, 0, 0.05).a(0.4), 'glow', lambda u: dict(t=(0, 0.35 + 1.25 * ease((u - 0.25) / 0.6), 0), r=(0, 380 * u, 0), s=E3 * pop(u, 0.22, 0.42, 0.78, 0.98)))
    for k in range(10): an, o, R = k * 2.4, 0.08 + 0.05 * k, 0.3 + 0.55 * ((k * 7) % 10) / 10; ph(funke(0.16, 0.02, GEIST if k % 2 else FLUCH), 'glow', lambda u, an=an, o=o, R=R: (lambda v: dict(t=(np.cos(an + 2 * v) * R, 0.05 + 1.6 * v, np.sin(an + 2 * v) * R), s=E3 * pop(v, 0, 0.15, 0.5, 1.0)))(np.clip((u - o) / 0.45, 0, 1)))
    return f
